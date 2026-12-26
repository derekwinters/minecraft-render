"""The watch tower written in Mason (scenes/greymantle/watch-tower/watch_tower.mason):
it keeps the form of the Python watch tower (watch_tower.py), which is not changed.

Shared blocks from the ground up: 1199 of 1323 cells (0.91) hold a block
in both, 743 the same block (1116 cells, 676 the same, before step 118's
crenellated yard wall under its coping; 1081 cells, 641 the same, before step 115's
solid pyramid; 976 cells, 465 the same, before Greymantle 67
stood it on floors 2 thick and its deck at the Python's level; 944 before
step 111's polished diorite coping on the lookout's parapet).

    python -m pytest -q tests/test_mason_watch_tower.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'watch-tower')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import watch_tower as K                                  # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonWatchTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'watch_tower.mason'))

    def test_the_shaft(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.TX0, K.TX1, K.TZ0, K.TZ1))
        self.assertEqual(x.storeys, K.STOREYS)
        self.assertEqual(tuple(x.storey_base(i) for i in range(K.STOREYS)), K.FLOORS)   # walking at 0, 7, 14
        self.assertEqual(self.b.theme, 'greymantle')
        self.assertTrue(x.weathered)

    def test_the_door_and_slits(self):
        b, x = self.b, self.b.box
        self.assertEqual(b.door.at['front'][0], K.MID)
        self.assertEqual(b.windows.block, 'open')
        for i, cols in K.SLIT_COLS.items():
            y = K.FLOORS[i] + K.SLIT_UP
            front = sorted(c[0] - x.x0 for c in b.windows.cells if c[2] == x.z0 and c[1] == y)
            side = sorted(c[2] - x.z0 for c in b.windows.cells if c[0] == x.x0 and c[1] == y)
            self.assertEqual(side, list(cols))
            self.assertEqual(front, [] if i == 0 else list(cols))      # none over the door
            self.assertIsNone(b.world.get(x.x0, y + K.SLIT_H - 1, x.z0 + cols[0]))   # 3 tall, open

    def test_the_battered_foot(self):
        w, py = self.b.world, K.build(context=False)[0]
        lo, hi, zlo, zhi = K.TX0 - K.BATTER, K.TX1 + K.BATTER, K.TZ0 - K.BATTER, K.TZ1 + K.BATTER
        ring = [(x, z) for x in range(lo, hi + 1) for z in range(zlo, zhi + 1) if x in (lo, hi) or z in (zlo, zhi)]
        for y in range(K.BATTER_ROWS):                   # a cobblestone row, then its stairs; none at the door
            mine = {c: w.get(c[0], y, c[1]) and w.get(c[0], y, c[1]).name for c in ring}
            python = {c: py.get(c[0], y, c[1]) and py.get(c[0], y, c[1]).name for c in ring}
            self.assertEqual(mine, python)

    def test_the_deck(self):
        r = self.b.roof
        self.assertTrue(r.parapet and r.crenellated)
        self.assertEqual(r.ridge_y, K.DECK_Y - 1)                    # the slabs under the Python's walking level

    def test_the_platform_corbelled_out(self):
        w, py = self.b.world, K.build(context=False)[0]
        lo, hi = K.TX0 - K.OVERHANG, K.TX1 + K.OVERHANG                     # the 9 x 9 platform
        edge = [(x, z) for x in range(lo, hi + 1) for z in range(lo, hi + 1) if x in (lo, hi) or z in (lo, hi)]
        for dy in (2, 1):                                                   # the corbels, then the deck's edge
            mine = {(x, z): (w.get(x, K.DECK_Y - dy, z).name, w.get(x, K.DECK_Y - dy, z).props) for x, z in edge}
            python = {(x, z): (py.get(x, K.DECK_Y - dy, z).name, py.get(x, K.DECK_Y - dy, z).props) for x, z in edge}
            self.assertEqual(mine, python)                                  # the same rows: the deck on its 2-thick slab
        parapet = lambda wd, y: {(x, z) for x, z in edge if wd.get(x, y, z)}   # noqa: E731
        self.assertEqual(parapet(w, K.DECK_Y), parapet(py, K.DECK_Y))         # on the edge ring

    def test_the_walled_yard_gate_and_path(self):
        b, y = self.b, self.b.yard
        self.assertEqual((y.lane, y.fence, y.tall), (0, 'wall', K.YARD_WALL_H))
        self.assertEqual([x for x, _ in y.gap], list(range(K.GATE_X[0], K.GATE_X[1] + 1)))
        self.assertEqual({b.world.get(x, 0, z).name for x, z in y.gap}, {'spruce_fence_gate'})   # the timber gate
        self.assertEqual(b.world.get(0, 0, 5).name.removeprefix('mossy_'), 'cobblestone')        # the wall's cobble row
        self.assertEqual(sorted({z for _, z in y.paths}), list(range(0, K.TZ0)))

    def test_the_yard_walls_merlons_and_coping(self):
        w, py = self.b.world, K.build(context=False)[0]
        top = lambda wd: {(x, y, z): wd.get(x, y, z).name.removeprefix('mossy_').removeprefix('cracked_')   # noqa: E731
                          for x in range(16) for z in (0, 15) for y in (K.YARD_WALL_H, K.YARD_WALL_H + 1)
                          if wd.get(x, y, z) and 0 < x < 15 and not K.GATE_X[0] - 1 <= x <= K.GATE_X[1] + 1}
        self.assertEqual(top(w), top(py))                  # merlons and coping cell for cell, but the gate's and corners' posts

    def test_the_shed_open_on_posts(self):
        o, w = self.b.others['shed'], self.b.world
        x0, x1, z0, z1 = K.SHED
        x = o.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1, x.open), (x0, x1, z0, z1, ('front', 'back', 'left', 'right')))
        for px in (x0, x1):
            self.assertEqual({w.get(px, y, z0).name for y in range(K.SHED_FRONT_H)}, {'dark_oak_log'})   # front posts
            self.assertEqual({w.get(px, y, z1).name for y in range(K.SHED_FRONT_H + 2)}, {'dark_oak_log'})   # back posts, to the roof
        h = K.SHED_FRONT_H
        for i, z in enumerate(range(z1, z0 - 1, -1)):                        # the roof: a row down a block
            self.assertEqual(w.get(x0 + 1, h + 2 - i, z).name, 'spruce_stairs')
        self.assertEqual(w.get(x0 + 1, -1, z0 + 1).name, 'grass_block')     # on the yard, no floor
        self.assertEqual(w.get(x0 + 1, h + 1, z1).name, 'dark_oak_log')      # the plate under the high edge, y 4
        self.assertIsNone(w.get(x0 + 1, h - 1, z1))
        py = K.build(context=False)[0]
        stairs = lambda wd: {p for p, blk in wd.items() if blk.name == 'spruce_stairs' and p[0] <= 6 and p[2] >= 11}   # noqa: E731
        self.assertEqual(stairs(w), stairs(py))                                # the roof, a block past the right side


    def test_the_lookout_roof_on_posts(self):
        o, w = self.b.others['lookout'], self.b.world
        x = o.box
        self.assertTrue(o.on_roof)
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.TX0, K.TX1, K.TZ0, K.TZ1))   # ROOF_W, on the shaft
        py = K.build(context=False)[0]
        for px in (x.x0, x.x1):
            for pz in (x.z0, x.z1):
                self.assertEqual([w.get(px, y, pz).name for y in range(K.DECK_Y, K.ROOF_Y)],
                                 [py.get(px, y, pz).name for y in range(K.DECK_Y, K.ROOF_Y)])   # the posts, y 21..25
        self.assertIsNone(w.get(K.MID, K.ROOF_Y - 1, x.z0))                   # no beam under the eaves
        for r in range(K.ROOF_RINGS):                                          # the pyramid, a ring a row
            self.assertEqual(w.get(x.x0 + r, K.ROOF_Y + r, K.MID).name.removesuffix('_slab').removesuffix('_stairs'),
                             'deepslate_tile')


if __name__ == '__main__':
    unittest.main()
