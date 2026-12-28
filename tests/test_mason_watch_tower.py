"""The watch tower, written in Mason (scenes/greymantle/watch-tower/watch_tower.mason.yaml,
its .mason twin built). It replaced the Python watch_tower.py; the numbers here are
that script's constants, which the file's comments name.

When it was switched, 99.6% of the Python's blocks from the ground row up were in
place in the Mason build (jaccard 0.996), 96.0% of them the same block family.

    python -m pytest -q tests/test_mason_watch_tower.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'watch-tower')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

TX0, TX1 = 7, 13            # TOWER_X0, TOWER_W 7: the tower x and z 7..13
MID = 10                    # the tower's middle column, the door's
FLOORS = (0, 7, 14)         # STOREY_H 7: each storey's walking level
SLIT_COLS = {0: (3,), 1: (2, 4), 2: (2, 4)}   # the arrow slits' columns from each face's corner
SLIT_UP, SLIT_H = 1, 3
BATTER, BATTER_ROWS = 1, 2  # the battered foot: a block out, 2 rows
DECK_Y = 21                 # the lookout deck's walking level
OVERHANG = 1                # the platform corbelled out a block all round
YARD_WALL_H = 3
GATE_X = (9, 11)
SHED = (1, 4, 12, 14)       # x0, x1, z0, z1
SHED_FRONT_H = 3
ROOF_Y, ROOF_RINGS = 26, 4  # the lookout's pyramid
WELL = (2, 2)               # the well's 3 x 3 head from here, WELL_DEPTH 3 of water
TROUGH = ((1, 9), (1, 10))


class MasonWatchTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'watch_tower.mason'))
        cls.y = compile_file(os.path.join(KIT, 'watch_tower.mason.yaml'))

    def name(self, x, y, z):
        blk = self.b.world.get(x, y, z)
        return blk and blk.name

    def test_the_twins_build_the_same(self):
        a = {p: (k.name, k.props) for p, k in self.b.world.items()}
        self.assertEqual(a, {p: (k.name, k.props) for p, k in self.y.world.items()})

    def test_the_shaft(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (TX0, TX1, TX0, TX1))
        self.assertEqual(tuple(x.storey_base(i) for i in range(3)), FLOORS)
        self.assertEqual(self.b.theme, 'greymantle')

    def test_the_door_and_slits(self):
        b, x = self.b, self.b.box
        self.assertEqual(b.door.at['front'][0], MID)
        self.assertEqual(self.name(MID - 1, 0, TX0), 'polished_diorite')       # the jambs
        self.assertEqual(self.name(MID, 2, TX0), 'chiseled_stone_bricks')      # the head
        for i, cols in SLIT_COLS.items():
            y = FLOORS[i] + SLIT_UP
            front = sorted(c[0] - x.x0 for c in b.windows.cells if c[2] == x.z0 and c[1] == y)
            side = sorted(c[2] - x.z0 for c in b.windows.cells if c[0] == x.x0 and c[1] == y)
            self.assertEqual(side, list(cols))
            self.assertEqual(front, [] if i == 0 else list(cols))
            self.assertIsNone(self.name(x.x0, y + SLIT_H - 1, x.z0 + cols[0]))

    def test_the_battered_foot_and_bands(self):
        lo, hi = TX0 - BATTER, TX1 + BATTER
        self.assertEqual(self.name(lo, 0, MID + 2).removeprefix('mossy_'), 'cobblestone')
        self.assertEqual(self.name(lo, BATTER_ROWS - 1, MID + 2), 'cobblestone_stairs')
        self.assertIsNone(self.name(lo, BATTER_ROWS, MID + 2))
        for y in (6, 13):                                    # the band in the top row of the lower storeys
            self.assertEqual(self.name(TX0, y, MID + 1), 'deepslate_bricks')
        self.assertNotEqual(self.name(TX0, 20, MID + 1), 'deepslate_bricks')   # none under the deck

    def test_the_ladder_through_every_floor_to_the_deck(self):
        cells = sorted(p for p, k in self.b.world.items() if k.name == 'ladder')
        self.assertEqual({(x, z) for x, _, z in cells}, {(TX1 - 1, TX1 - 1)})   # back right
        self.assertEqual([y for _, y, _ in cells], list(range(DECK_Y)))

    def test_the_rooms(self):
        w = self.b.world
        names = lambda lo, hi: {k.name for (x, y, z), k in w.items()       # noqa: E731
                                if lo <= y < hi and TX0 < x < TX1 and TX0 < z < TX1}
        self.assertTrue({'red_bed', 'chest'} <= names(7, 14))                   # the bunk room
        self.assertTrue({'anvil', 'grindstone', 'fletching_table'} <= names(14, 21))   # the armoury
        self.assertEqual(sum(k.name == 'red_bed' for _, k in w.items()) // 2, 3)

    def test_the_lookout(self):
        self.assertEqual(self.name(MID, 25, MID), 'bell')
        self.assertEqual(self.name(TX0 - 1, DECK_Y + 2, TX0 - 1), 'hay_block')   # the brazier, front left
        self.assertEqual(self.name(TX0 - 1, DECK_Y + 3, TX0 - 1), 'campfire')
        lo, hi = TX0 - OVERHANG, TX1 + OVERHANG
        self.assertEqual(self.name(lo, DECK_Y - 2, MID), 'deepslate_brick_stairs')   # the corbels
        for r in range(ROOF_RINGS):
            self.assertIn(self.name(TX0 + r, ROOF_Y + r, MID), ('deepslate_tile_stairs', 'deepslate_tiles'))
        self.assertEqual(self.name(MID, ROOF_Y + ROOF_RINGS - 1, MID), 'deepslate_tiles')   # its point, a block
        self.assertEqual(self.name(MID, ROOF_Y + ROOF_RINGS, MID), 'spruce_fence')          # the finial on it

    def test_the_yard(self):
        y = self.b.yard
        self.assertEqual((y.fence, y.tall), ('wall', YARD_WALL_H))
        self.assertEqual([x for x, _ in y.gap], list(range(GATE_X[0], GATE_X[1] + 1)))
        self.assertEqual({self.name(x, 0, 0) for x in range(GATE_X[0], GATE_X[1] + 1)}, {'spruce_fence_gate'})
        self.assertEqual(self.name(GATE_X[0] - 1, 3, 0), 'deepslate_bricks')      # the gate posts, 4 tall
        self.assertEqual(self.name(MID, 4, 0), 'dark_oak_log')                    # the lintel

    def test_the_well_trough_and_shed(self):
        wx, wz = WELL
        self.assertEqual([self.name(wx + 1, y, wz + 1) for y in (-3, -2, -1)], ['water'] * 3)
        self.assertEqual(self.name(wx, 0, wz).removeprefix('mossy_'), 'cobblestone')
        self.assertEqual({self.name(x, 0, z) for x, z in TROUGH}, {'water_cauldron'})
        x0, x1, z0, z1 = SHED
        self.assertEqual(self.b.others['shed'].box.open, ('front', 'back', 'left', 'right'))
        self.assertEqual({self.name(x0, y, z0) for y in range(SHED_FRONT_H)}, {'dark_oak_log'})


if __name__ == '__main__':
    unittest.main()
