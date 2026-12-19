"""Path checks: the path is 5 wide (USER) with a 3-wide walk (USER) and one edge row each
side, on straights at any heading; every row is flush (no curb, no height change across
the path, half steps right across it); there are no fences or walls; light posts stand
only on edge rows, on world lines ending in 0 (USER), and never on the walk; every stage
lays the same cells; junctions keep each walk open; the landing takes the 4-wide stairs
(USER) onto walk; the path lines up row for row with the ward stone bridge's deck and the
bridge itself is built by its own, unchanged builder; every block exports.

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

_CACHE = {}


def built(stage):
    if stage not in _CACHE:
        _CACHE[stage] = S.build(stage)
    return _CACHE[stage]


class Rules(unittest.TestCase):
    def test_widths(self):
        self.assertEqual((K.WIDTH, K.WALK_W, K.EDGE_W), (5, 3, 1))
        self.assertEqual(S.B.DECK_W, K.WIDTH)            # the bridge deck's width
        self.assertEqual(S.B.WALK_W, K.WALK_W)

    def test_straight_rows(self):
        for wp in ([(0, 0), (12, 0)], [(0, 0), (0, -12)]):
            lay = K.Layout(paths=[K.Path('t', wp)])
            edge, walk = lay.edge_cells(), lay.walk_cells()
            axis = 0 if wp[1][0] else 1
            for v in range(1, 12):
                row = sorted(c for c in lay.cells() if c[axis] == v * (1 if axis == 0 else -1))
                self.assertEqual(len(row), 5)
                kinds = ['e' if c in edge else 'w' for c in row]
                self.assertEqual(kinds, ['e', 'w', 'w', 'w', 'e'])
                ker = ['k' if c in lay.kerb_cells() else '.' for c in row if c in walk]
                self.assertEqual(ker, ['k', '.', 'k'])

    def test_diagonal_walk_is_closed(self):
        """A 45-degree run: every walk cell's 4 neighbours are path (walk or edge), so
        the edge row is unbroken."""
        lay = K.Layout(paths=[K.Path('t', [(0, 0), (12, 12)], open_end=False)])
        cells = lay.cells()
        for (x, z) in lay.walk_cells():
            if 1 < x < 11 and 1 < z < 11:
                for a, b in K.DIRS:
                    self.assertIn((x + a, z + b), cells, (x, z))

    def test_centreline_four_connected(self):
        for p in S.layout().paths:
            for a, b in zip(p.cells, p.cells[1:]):
                self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1, p.name)

    def test_showcase_straights(self):
        lay = S.layout()
        edge, walk = lay.edge_cells(), lay.walk_cells()
        for x in range(-11, -1):               # the crossing's west branch
            self.assertEqual([(x, z) in edge for z in range(13, 20)],
                             [False, True, False, False, False, True, False])
            self.assertEqual(sum((x, z) in walk for z in range(13, 20)), 3)
        for x in list(range(9, 14)) + list(range(26, 30)) + list(range(35, S.PATH_END_X + 1)):
            col = [z for z in range(-6, 3) if (x, z) in lay.cells()]
            self.assertEqual(col, list(range(S.RUN_Z - 2, S.RUN_Z + 3)), x)


class Flush(unittest.TestCase):
    def test_no_height_change_across(self):
        """Across every straight section of the showcase all five cells stand at the
        same level, slab or no slab."""
        for stage in S.STAGE_NAMES:
            w, lay, info = built(stage)
            for p in lay.paths:
                for (x, z), (dx, dz) in zip(p.cells, p.steps):
                    px, pz = -dz, dx
                    row = [(x + k * px, z + k * pz) for k in range(-2, 3)]
                    if not all(c in info['cells'] for c in row):
                        continue
                    lv = {S.height(*c) + (0.5 if c in info['slabs'] else 0) for c in row}
                    self.assertEqual(len(lv), 1, (stage, p.name, (x, z), lv))

    def test_surface_on_ground(self):
        """Every path block's top is the walking level (nothing raised but slabs/posts)."""
        w, lay, info = built('finished')
        for (x, z) in info['cells']:
            h = S.height(x, z)
            self.assertIsNotNone(w.get(x, h - 1, z))
            above = w.get(x, h, z)
            if (x, z) in info['posts']:
                self.assertEqual(above.name, K.POST[0])
            elif (x, z) in info['slabs']:
                self.assertTrue(above.name.endswith('_slab'))
                self.assertEqual(above.props.get('half'), 'bottom')
            else:
                self.assertIsNone(above, (x, z))

    def test_no_fences_or_walls(self):
        w, lay, info = built('finished')
        for (x, z) in info['cells']:
            h = S.height(x, z)
            for y in range(h - 1, h + K.POST_H + 1):
                b = w.get(x, y, z)
                if b is not None:
                    self.assertNotIn('fence', b.name)
                    self.assertFalse(b.name.endswith('_wall'), b.name)

    def test_no_curb_outside(self):
        """Nothing stands on the ground next to the path."""
        w, lay, info = built('finished')
        cells = info['cells'] | lay.fixed
        ring = {(x + a, z + b) for (x, z) in info['cells'] for a in (-1, 0, 1)
                for b in (-1, 0, 1)} - cells
        for (x, z) in ring:
            if S.BRIDGE_X0 - S.B.APPROACH - 1 <= x <= S.BRIDGE_XB + 1:
                continue                       # the bridge's own masonry
            self.assertIsNone(w.get(x, S.height(x, z), z), (x, z))

    def test_slope_rule(self):
        lay = S.layout()
        cells = lay.cells()
        for (x, z) in cells:
            for a, b in K.DIRS:
                n = (x + a, z + b)
                if n in cells:
                    self.assertLessEqual(abs(S.height(*n) - S.height(x, z)), 1)


class Posts(unittest.TestCase):
    def test_posts_only_on_edge(self):
        w, lay, info = built('finished')
        self.assertTrue(info['posts'])
        self.assertLessEqual(info['posts'], info['edge'])
        self.assertFalse(info['posts'] & info['walk'])

    def test_post_design(self):
        w, lay, info = built('finished')
        for (x, z) in info['posts']:
            h = S.height(x, z)
            got = [w.get(x, h + i, z).name for i in range(K.POST_H + 1)]
            self.assertEqual(got, list(K.POST) + [K.LIGHT])

    def test_line_posts_on_tens(self):
        lay = S.layout()
        special = set(lay.pad_posts)
        for jc, kind in lay.junctions.items():
            special |= set(lay.junction_posts(jc, kind))
        for (x, z) in lay.post_cells() - special:
            self.assertTrue(x % 10 == 0 or z % 10 == 0, (x, z))

    def test_expected_line_posts(self):
        posts = S.layout().post_cells()
        for c in [(10, 0), (20, -4), (-10, 18), (10, 18), (4, 10)]:
            self.assertIn(c, posts)
        self.assertNotIn((40, 0), posts)      # within 2 of the bridge's gatepost
        self.assertNotIn((40, -4), posts)

    def test_junction_posts(self):
        posts = S.layout().post_cells()
        cx, cz = S.CROSS
        for c in [(cx - 2, cz - 2), (cx + 2, cz - 2), (cx - 2, cz + 2), (cx + 2, cz + 2)]:
            self.assertIn(c, posts)
        tx, tz = S.TEE
        for c in [(tx - 2, tz + 2), (tx + 2, tz + 2), (tx, tz - 2)]:
            self.assertIn(c, posts)

    def test_no_posts_before_finished(self):
        for stage in ('dirt', 'paved'):
            self.assertFalse(built(stage)[2]['posts'])


class Stages(unittest.TestCase):
    def test_same_cells_every_stage(self):
        ref = built('finished')[2]
        for stage in ('dirt', 'paved'):
            info = built(stage)[2]
            self.assertEqual(info['cells'], ref['cells'])
            self.assertEqual(info['edge'], ref['edge'])

    def test_same_cells_every_edge_option(self):
        ref = S.layout().cells()
        for key in K.EDGES:
            w = S.World()
            info = K.build(w, S.layout(), 'finished', S.height, edge=key)
            self.assertEqual(info['cells'], ref)
            self.assertEqual({info['surface'][c] for c in info['edge']}, {K.EDGES[key]['block']})

    def test_finished_matches_bridge(self):
        info = built('finished')[2]
        _, R = S.B.roles()
        self.assertEqual(K.STAGES['finished']['kerb'], R('deck_kerb'))
        self.assertEqual(K.STAGES['finished']['centre'], R('pave'))
        self.assertEqual(K.STAGES['finished']['edge'], R('accent_a'))
        self.assertEqual(K.POST, (R('base'), R('wall'), R('accent_a')))
        self.assertEqual(K.POST_H, S.B.END_POST_H)
        self.assertEqual({info['surface'][c] for c in info['kerb']}, {'polished_andesite'})


class Junctions(unittest.TestCase):
    def test_walk_open_through_crossing(self):
        lay = S.layout()
        walk = lay.walk_cells()
        cx, cz = S.CROSS
        for k in range(-4, 5):
            for o in (-1, 0, 1):
                self.assertIn((cx + o, cz + k), walk)
                self.assertIn((cx + k, cz + o), walk)

    def test_tee_mouth_open(self):
        lay = S.layout()
        walk = lay.walk_cells()
        tx, tz = S.TEE
        for o in (-1, 0, 1):
            for z in range(tz - 1, tz + 5):
                self.assertIn((tx + o, z), walk)
        self.assertIn((tx, tz - 2), lay.edge_cells())   # the far edge row carries on


class Landing(unittest.TestCase):
    def test_stairs_land_on_walk(self):
        lay = S.layout()
        walk = lay.walk_cells()
        for x in range(S.GATE_X0, S.GATE_X0 + S.STAIR_W):
            self.assertIn((x, S.LANDING_Z1), walk)
        x0, x1, z0, z1 = lay.pad
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (K.WIDTH + 2, S.LANDING_D))

    def test_path_leaves_pad(self):
        lay = S.layout()
        edge, walk = lay.edge_cells(), lay.walk_cells()
        z = S.LANDING_Z0 - 1
        self.assertEqual([(x, z) in edge for x in range(S.PATH_X - 2, S.PATH_X + 3)],
                         [True, False, False, False, True])
        self.assertEqual([(x, S.LANDING_Z0) in walk for x in range(S.PATH_X - 2, S.PATH_X + 3)],
                         [False, True, True, True, False])


class BridgeHead(unittest.TestCase):
    def test_rows_line_up_with_deck(self):
        """The path's last column covers exactly the deck's five rows: edge rows on the
        parapet rows, the walk on the deck walk."""
        lay = S.layout()
        x = S.PATH_END_X
        col = sorted(z for (cx, z) in lay.cells() if cx == x)
        self.assertEqual(col, list(range(S.DECK_Z0, S.DECK_Z0 + S.B.DECK_W)))
        self.assertEqual({z for z in col if (x, z) in lay.edge_cells()},
                         {S.DECK_Z0, S.DECK_Z0 + S.B.DECK_W - 1})

    def test_bridge_unchanged(self):
        """The showcase's bridge blocks are exactly what bridge.build_bridge lays."""
        w, lay, info = built('finished')
        ref = S.World()
        _, R = S.B.roles()
        S.river_and_bridge(ref)
        cells = info['cells']
        for (x, y, z), b in ref.items():
            if (x, z) in cells or b.name in ('water', 'gravel'):
                continue
            got = w.get(x, y, z)
            self.assertIsNotNone(got, (x, y, z))
            self.assertEqual(got.name, b.name, (x, y, z))


class Export(unittest.TestCase):
    def test_every_block_exports(self):
        from blockrender.states import Mapper
        for stage in S.STAGE_NAMES:
            w = built(stage)[0]
            m = Mapper(w)
            for pos, b in w.items():
                self.assertIsNotNone(m.state(pos), (stage, pos, b.name))
            self.assertFalse(m.unmapped, stage)


if __name__ == '__main__':
    unittest.main()
