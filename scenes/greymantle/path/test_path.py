"""Path checks: straight runs are exactly the width, 3 (USER) or 5 (USER, an option); a
45-degree run is rows of width + 1 shifted one block a row; the centreline is 4-connected
and the path has no holes; every stage and every edging lays the same cells at each width
(the upgrade is a block swap); the landing exit is flush with the stairs, a post in line
with the odd column; line posts stand on world lines ending in 0; the surface mix is fixed
by world position; posts and curbs stay off the path; slopes rise at most 1 per 2 along;
a 5-wide path tapers to the 3-wide bridge; every block exports to a vanilla block.

    python -m unittest scenes/greymantle/path/test_path.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))

import path as S
import post_grid as G      # noqa: E402
import path_kit as K      # noqa: E402


class Rules(unittest.TestCase):
    def test_straight_is_three_wide(self):
        cells = K.brush(K.centreline([(0, 0), (10, 0)]))
        for x in range(11):
            self.assertEqual(sorted(z for (cx, z) in cells if cx == x), [-1, 0, 1])

    def test_straight_is_five_wide(self):
        cells = K.brush(K.centreline([(0, 0), (10, 0)]), half=2)
        for x in range(11):
            self.assertEqual(sorted(z for (cx, z) in cells if cx == x), [-2, -1, 0, 1, 2])

    def test_diagonal_rows_of_six_at_five_wide(self):
        cells = K.brush(K.centreline([(0, 0), (12, 12)]), half=2)
        for z in range(3, 10):
            row = sorted(x for (x, cz) in cells if cz == z)
            self.assertEqual(row, list(range(row[0], row[0] + 6)), z)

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
        for width in K.WIDTHS:
            lay = S.layout(width)
            cells = set(lay.path_cells()) | lay.pad_cells()
            for (x, z) in cells:
                for dx, dz in K.DIRS:
                    n = (x + dx, z + dz)
                    if n in cells:
                        continue
                    around = [(n[0] + a, n[1] + b) for a, b in K.DIRS]
                    self.assertFalse(all(c in cells for c in around), (width, n))


class Texture(unittest.TestCase):
    def test_mix_weights_sum_to_one(self):
        for k, mix in K.MIXES.items():
            self.assertAlmostEqual(sum(w for _, w in mix), 1.0, msg=k)

    def test_deterministic_by_position(self):
        a = [K.pick('finished', x, z) for x in range(-20, 20) for z in range(-20, 20)]
        b = [K.pick('finished', x, z) for x in range(-20, 20) for z in range(-20, 20)]
        self.assertEqual(a, b)
        # a cell's block does not depend on the layout it is laid in
        _, _, i3 = S.build('finished', width=3)
        _, _, i5 = S.build('finished', width=5)
        mixed = {c for c in set(i3['surface']) & set(i5['surface'])
                 if c not in i3['pad'] and c not in i5['pad'] and c not in S.layout().junctions}
        self.assertGreater(len(mixed), 100)
        for c in mixed:
            self.assertEqual(i3['surface'][c], i5['surface'][c], c)
            self.assertEqual(i3['surface'][c], K.pick('finished', *c), c)

    def test_mix_close_to_weights(self):
        n = 40000
        got = {}
        for i in range(n):
            b = K.pick('finished', i % 200 - 100, i // 200 - 100)
            got[b] = got.get(b, 0) + 1
        for b, w in K.MIXES['finished']:
            self.assertAlmostEqual(got[b] / n, w, delta=0.015, msg=b)

    def test_finished_is_a_mix(self):
        _, _, info = S.build('finished')
        blocks = set(info['surface'].values())
        for b, _ in K.MIXES['finished']:
            self.assertIn(b, blocks)


class Posts(unittest.TestCase):
    """USER: a light post where the along-travel world coordinate is a multiple of 10."""

    def test_line_posts_on_tens(self):
        for width in K.WIDTHS:
            lay = S.layout(width)
            posts = lay.post_cells()
            fixed = set(lay.pad_posts)
            for jc, kind in lay.junctions.items():
                fixed |= set(lay.junction_posts(jc, kind))
            line = posts - fixed
            self.assertGreaterEqual(len(line), 5, width)
            for (x, z) in line:
                self.assertTrue(x % 10 == 0 or z % 10 == 0, (width, x, z))

    def test_expected_lines(self):
        h = {3: 1, 5: 2}
        for width in K.WIDTHS:
            posts = S.layout(width).post_cells()
            r = S.RUN_Z
            # east run: x 10 odd tens -> +z side, x 20 even -> -z side
            self.assertIn((10, r + h[width] + 1), posts, width)
            self.assertIn((20, r - h[width] - 1), posts, width)
            # main run heading -z: z 10, odd tens -> +x side
            self.assertIn((S.PATH_X + h[width] + 1, 10), posts, width)
            # west branch x -10: odd tens -> +z side
            self.assertIn((-10, S.CROSS[1] + h[width] + 1), posts, width)

    def test_none_near_junctions(self):
        for width in K.WIDTHS:
            lay = S.layout(width)
            fixed = set(lay.pad_posts)
            for jc, kind in lay.junctions.items():
                fixed |= set(lay.junction_posts(jc, kind))
            for c in lay.post_cells() - fixed:
                for j in lay.junctions:
                    self.assertGreater(max(abs(c[0] - j[0]), abs(c[1] - j[1])), lay.half + 2)

    def test_pairs(self):
        old = K.POST_PAIRS
        try:
            K.POST_PAIRS = True
            posts = S.layout().post_cells()
            r = S.RUN_Z
            self.assertIn((10, r + 2), posts)
            self.assertIn((10, r - 2), posts)
        finally:
            K.POST_PAIRS = old


class FiveWide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lay = S.layout(5)
        cls.cells = set(cls.lay.path_cells())

    def test_straights_five_wide(self):
        for z in (S.CROSS[1] - 5, S.CROSS[1] - 7, 8):          # the main run
            row = sorted(x for (x, cz) in self.cells if cz == z and abs(x - S.PATH_X) < 8)
            self.assertEqual(row, list(range(S.PATH_X - 2, S.PATH_X + 3)), z)
        for x in (12, 28, 36):                                 # the east run
            col = sorted(z for (cx, z) in self.cells if cx == x and abs(z - S.RUN_Z) < 6)
            self.assertEqual(col, list(range(S.RUN_Z - 2, S.RUN_Z + 3)), x)

    def test_junction_square_five(self):
        cx, cz = S.CROSS
        for i in range(-2, 3):
            for k in range(-2, 3):
                self.assertIn((cx + i, cz + k), self.cells)

    def test_taper_to_bridge(self):
        for x in range(S.PATH_END_X - S.TAPER_LEN + 1, S.PATH_END_X + 1):
            col = sorted(z for (cx, z) in self.cells if cx == x and abs(z - S.RUN_Z) < 6)
            self.assertEqual(col, [S.RUN_Z - 1, S.RUN_Z, S.RUN_Z + 1], x)

    def test_landing(self):
        x0, x1, z0, z1 = self.lay.pad
        self.assertEqual(x1 - x0 + 1, 7)
        exit_cols = sorted(x for (x, z) in self.cells if z == S.LANDING_Z0 - 1 and abs(x - S.PATH_X) < 6)
        stairs = set(range(S.GATE_X0, S.GATE_X0 + S.STAIR_W))
        self.assertEqual(len(exit_cols), 5)
        self.assertTrue(stairs < set(exit_cols))
        self.assertEqual((exit_cols[0] - x0, x1 - exit_cols[-1]), (1, 1))    # centred
        self.assertTrue(stairs <= set(range(x0, x1 + 1)))


class Stages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built = {s: S.build(s) for s in S.STAGE_NAMES}
        cls.built5 = {s: S.build(s, width=5) for s in S.STAGE_NAMES}

    def test_same_cells_every_stage(self):
        for built in (self.built, self.built5):
            cells = [set(info['cells']) | info['pad'] for _, _, info in built.values()]
            self.assertTrue(all(c == cells[0] for c in cells))
        for s, (w, _, info) in list(self.built.items()) + list(self.built5.items()):
            for (x, z) in info['cells']:
                b = w.get(x, S.height(x, z) - 1, z)
                self.assertIsNotNone(b, (s, x, z))
                self.assertNotEqual(b.name, 'grass_block', (s, x, z))

    def test_landing_exit(self):
        _, lay, info = self.built['finished']
        exit_cols = sorted(x for (x, z) in info['cells'] if z == S.LANDING_Z0 - 1 and abs(x - S.PATH_X) < 6)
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
        for s, (w, _, _) in list(self.built.items()) + [('5' + k, v) for k, v in self.built5.items()]:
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
        cls.built5 = {k: S.build('finished', edging=k, width=5)
                      for k in ('slab', 'none', 'border', 'matched')}

    def test_path_cells_identical_five_wide(self):
        ref = self.built5['slab'][2]
        for k, (w, _, info) in self.built5.items():
            self.assertEqual(set(info['cells']) | info['pad'], set(ref['cells']) | ref['pad'], k)
            if K.EDGINGS[k].get('posts') != 'grid':
                self.assertEqual(info['posts'], ref['posts'], k)
        # the same cells as the 3-wide path is not expected; the same at each width is
        ref3 = self.built['slab'][2]
        self.assertTrue(set(ref3['cells']) < set(ref['cells']) | ref['pad'])

    def test_border_is_deepslate_mix(self):
        for built in (self.built, self.built5):
            w, _, info = built['border']
            names = {info['surface'][c] for c in info['border'] if c in info['surface']}
            self.assertTrue(names <= {b for b, _ in K.MIXES['deepslate']} | {'chiseled_stone_bricks'})
            self.assertGreaterEqual(len(names), 3)

    def test_default_is_slab(self):
        self.assertEqual(K.STAGES['finished']['edging'], 'slab')

    def test_path_cells_identical(self):
        w0, _, ref = self.built['slab']
        walk0 = set(ref['cells']) | ref['pad']
        for k, (w, _, info) in self.built.items():
            self.assertEqual(set(info['cells']) | info['pad'], walk0, k)
            if K.EDGINGS[k].get('posts') != 'grid':   # G: the 10-line posts only
                self.assertEqual(info['posts'], ref['posts'], k)
            for (x, z) in walk0:
                h = S.height(x, z)
                b = w.get(x, h - 1, z)
                self.assertIsNotNone(b, (k, x, z))
                self.assertEqual(b.name, info['surface'][(x, z)], (k, x, z))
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


class Matched(unittest.TestCase):
    """Edging G (USER): the approved bridge's post grid at ground level. A polished
    diorite mark in the flush polished andesite border on every world line ending in 0
    or 5, lantern posts (the bridge's gatepost) only on the lines ending in 0, and
    nothing above the walking level beside the path but those posts."""

    @classmethod
    def setUpClass(cls):
        cls.built = {wd: S.build('finished', edging='matched', width=wd) for wd in K.WIDTHS}

    def test_marks_on_fives(self):
        for wd, (w, lay, info) in self.built.items():
            self.assertGreaterEqual(len(info['marks']), 20, wd)
            self.assertTrue(info['marks'] <= info['border'], wd)
            for (x, z) in info['marks']:
                self.assertTrue(x % 5 == 0 or z % 5 == 0, (wd, x, z))
                self.assertEqual(w.get(x, S.height(x, z) - 1, z).name, G.MARK)
            # every other border cell is the plain border block (or a junction centre)
            for c in info['border'] - info['marks']:
                self.assertIn(info['surface'][c], (G.BORDER, 'chiseled_stone_bricks'), (wd, c))

    def test_marks_on_every_five_of_a_straight(self):
        w, lay, info = self.built[3]
        r = S.RUN_Z                                   # the east run, x 26..38 straight
        for x in range(26, 39):
            for z in (r - 1, r + 1):
                self.assertEqual((x, z) in info['marks'], x % 5 == 0, (x, z))

    def test_lanterns_only_on_tens(self):
        for wd, (w, lay, info) in self.built.items():
            self.assertGreaterEqual(len(info['posts']), 6, wd)
            for (x, z) in info['posts']:
                self.assertTrue(x % 10 == 0 or z % 10 == 0, (wd, x, z))
            lanterns = [p for p, b in w.items() if b.name == 'lantern']
            self.assertEqual(len(lanterns), len(info['posts']), wd)
            for (x, y, z) in lanterns:
                self.assertIn((x, z), info['posts'])
                self.assertEqual(y, G.lantern_y(S.height(x, z)))

    def test_posts_are_the_bridge_post(self):
        w, lay, info = self.built[3]
        for (x, z) in info['posts']:
            h = S.height(x, z)
            got = [(dy, w.get(x, h + dy, z).name) for dy in range(G.GATEPOST_H + 1)]
            self.assertEqual(got, [(dy, b) for dy, b, _ in G.stack(True)])

    def test_materials_are_the_approved_bridges(self):
        self.assertEqual(G.BORDER, 'polished_andesite')          # the deck kerb
        self.assertEqual(G.MARK, 'polished_diorite')             # the gatepost's cap
        self.assertEqual(G.GATEPOST, ('cobblestone', 'stone_bricks', 'polished_diorite'))
        for wd, (w, lay, info) in self.built.items():
            names = {b.name for b in w.blocks.values()}
            self.assertFalse({'deepslate_bricks', 'deepslate_brick_wall'} & names, wd)

    def test_post_sides_alternate(self):
        w, lay, info = self.built[3]
        r = S.RUN_Z
        self.assertIn((10, r + 2), info['posts'])     # x 10: odd tens, +z side
        self.assertIn((20, r - 2), info['posts'])     # x 20: even tens, -z side

    def test_nothing_raised_beside_path(self):
        for wd, (w, lay, info) in self.built.items():
            walk = set(info['cells']) | info['pad']
            self.assertFalse(info['curbs'], wd)       # nothing laid outside the path
            for (x, z) in lay.curb_cells() - info['posts']:
                h = S.height(x, z)
                for y in range(h, h + 4):
                    self.assertIsNone(w.get(x, y, z), (wd, x, y, z))
            for (x, z) in walk:                       # flush: only the climbs' stairs
                top = w.get(x, S.height(x, z), z)
                if (x, z) not in info['risers']:
                    self.assertIsNone(top, (wd, x, z))


if __name__ == '__main__':
    unittest.main()
