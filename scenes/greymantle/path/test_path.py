"""Path checks: straight runs are exactly 3 wide (USER); a 45-degree run is rows of 4
shifted one block a row; the centreline is 4-connected and the path has no holes; every
stage lays the same cells (the upgrade is a block swap); the landing exit is flush with
three of the four stair columns and a post stands in line with the fourth; posts and
curbs stay off the path; slopes rise at most 1 per 2 along; every block exports to a
vanilla block.

    python -m unittest scenes/greymantle/path/test_path.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))

import path as S          # noqa: E402
import path_kit as K      # noqa: E402


class Rules(unittest.TestCase):
    def test_straight_is_three_wide(self):
        cells = K.brush(K.centreline([(0, 0), (10, 0)]))
        for x in range(11):
            self.assertEqual(sorted(z for (cx, z) in cells if cx == x), [-1, 0, 1])

    def test_diagonal_rows_of_four(self):
        cells = K.brush(K.centreline([(0, 0), (12, 12)]))
        for z in range(2, 11):
            row = sorted(x for (x, cz) in cells if cz == z)
            self.assertEqual(len(row), 4, (z, row))
            self.assertEqual(row, list(range(row[0], row[0] + 4)))

    def test_centreline_four_connected(self):
        for p in S.layout().paths:
            for a, b in zip(p.cells, p.cells[1:]):
                self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1, p.name)

    def test_square_corner_filled(self):
        p = K.Path('t', [(0, 0), (6, 0), (6, 6)])
        cells = p.brushed()
        for c in [(7, -1), (7, 0), (7, 1), (5, -1), (6, -1)]:
            self.assertIn(c, cells)

    def test_no_holes(self):
        lay = S.layout()
        cells = set(lay.path_cells()) | lay.pad_cells()
        for (x, z) in cells:
            for dx, dz in K.DIRS:
                n = (x + dx, z + dz)
                if n in cells:
                    continue
                around = [(n[0] + a, n[1] + b) for a, b in K.DIRS]
                self.assertFalse(all(c in cells for c in around), f'hole at {n}')


class Stages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built = {s: S.build(s) for s in S.STAGE_NAMES}

    def test_same_cells_every_stage(self):
        cells = [set(info['cells']) | info['pad'] for _, _, info in self.built.values()]
        self.assertTrue(all(c == cells[0] for c in cells))
        for s, (w, _, info) in self.built.items():
            for (x, z) in info['cells']:
                b = w.get(x, S.height(x, z) - 1, z)
                self.assertIsNotNone(b, (s, x, z))
                self.assertNotEqual(b.name, 'grass_block', (s, x, z))

    def test_landing_exit(self):
        _, lay, info = self.built['finished']
        exit_cols = sorted(x for (x, z) in info['cells'] if z == S.LANDING_Z0 - 1)
        stairs = range(S.GATE_X0, S.GATE_X0 + S.STAIR_W)
        self.assertEqual(len(exit_cols), K.WIDTH)
        self.assertTrue(set(exit_cols) < set(stairs))
        leftover = (set(stairs) - set(exit_cols)).pop()
        self.assertIn((leftover, S.LANDING_Z0 - 1), info['posts'])

    def test_posts_and_curbs_off_path(self):
        _, lay, info = self.built['finished']
        walk = set(info['cells']) | info['pad']
        self.assertFalse(info['posts'] & walk)
        self.assertFalse(info['curbs'] & walk)
        self.assertGreaterEqual(len(info['posts']), 10)

    def test_slope_rule(self):
        _, lay, info = self.built['finished']
        for p in lay.paths:
            hs = [S.height(*c) for c in p.cells]
            for i in range(len(hs) - 1):
                self.assertLessEqual(abs(hs[i + 1] - hs[i]), 1)
                if i + 2 < len(hs):
                    self.assertLessEqual(abs(hs[i + 2] - hs[i]), 1, (p.name, i))
        self.assertTrue(info['risers'])

    def test_exports_vanilla(self):
        from blockrender.states import Mapper
        for s, (w, _, _) in self.built.items():
            m = Mapper(w)
            for pos, b in w.items():
                self.assertIsNotNone(m.state(pos), (s, pos, b.name))
            self.assertFalse(m.unmapped, s)

    def test_lantern_stands_on_post(self):
        w, _, info = self.built['finished']
        for (x, z) in info['posts']:
            h = S.height(x, z)
            self.assertEqual(w.get(x, h + K.POST_H, z).name, 'lantern')
            self.assertEqual(w.get(x, h, z).name, K.STAGES['finished']['post'])



class Edgings(unittest.TestCase):
    """Every edging option lays the same path cells as the default and puts nothing on
    the path: the walking width stays 3 and the posts do not move."""

    @classmethod
    def setUpClass(cls):
        cls.built = {k: S.build('finished', edging=k) for k in K.EDGINGS}

    def test_default_is_slab(self):
        self.assertEqual(K.STAGES['finished']['edging'], 'slab')

    def test_path_cells_identical(self):
        w0, _, ref = self.built['slab']
        walk0 = set(ref['cells']) | ref['pad']
        for k, (w, _, info) in self.built.items():
            self.assertEqual(set(info['cells']) | info['pad'], walk0, k)
            self.assertEqual(info['posts'], ref['posts'], k)
            for (x, z) in walk0:
                h = S.height(x, z)
                b = w.get(x, h - 1, z)
                self.assertIsNotNone(b, (k, x, z))
                self.assertNotIn(b.name, ('grass_block', 'gravel'), (k, x, z))
                # nothing on the walking level except the stage's own risers
                top = w.get(x, h, z)
                if (x, z) in info['risers']:
                    self.assertTrue(top.name.endswith(('_stairs', '_slab')), (k, x, z))
                else:
                    self.assertIsNone(top, (k, x, z))

    def test_edging_stays_off_path(self):
        for k, (w, lay, info) in self.built.items():
            walk = set(info['cells']) | info['pad']
            self.assertFalse(info['curbs'] & walk, k)
            self.assertFalse(info['curbs'] & info['posts'], k)
            self.assertTrue(info['curbs'] <= lay.curb_cells(), k)
            self.assertTrue(info['border'] <= walk, k)

    def test_straight_still_three_wide(self):
        for k, (w, _, info) in self.built.items():
            z = S.CROSS[1] - 6                         # a straight row of the main run
            row = sorted(x for (x, cz) in info['cells'] if cz == z and abs(x - S.PATH_X) < 6)
            self.assertEqual(len(row), K.WIDTH, k)
            for x in (row[0] - 1, row[-1] + 1):       # the cells either side are not walkable
                self.assertNotIn((x, z), info['cells'], k)

    def test_exports_vanilla(self):
        from blockrender.states import Mapper
        for k, (w, _, _) in self.built.items():
            m = Mapper(w)
            for pos, b in w.items():
                self.assertIsNotNone(m.state(pos), (k, pos, b.name))
            self.assertFalse(m.unmapped, k)


if __name__ == '__main__':
    unittest.main()
