"""The windmill (scenes/greymantle/windmill/windmill.mason.yaml): a slender
stone tower mill on a low octagonal storage base on one plot, its cap,
sails and works, the bake oven corner in the base and the cool cellar
under it. y 0 the walking level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_windmill.py
"""
import os
import re
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WM = os.path.join(ROOT, 'scenes', 'greymantle', 'windmill')
sys.path.insert(0, ROOT)

from blockrender.light import block_light               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.mill import octagon              # noqa: E402
from blockrender.walk import Walker                     # noqa: E402

AXIS = (7, 7)                 # ESTIMATE: the middle of the usable 12 x 12
FLOORS = (1, 7, 13, 19)       # COUNT: the store, milling, bin and cap floors (Y 94, 100, 106, 112)
HUB = 21                      # ESTIMATE: the windshaft and hub (Y 114)
LOWEST_TIP = 15               # COUNT: the lowest sail tip, Y 108
CELLAR = -3                   # ESTIMATE: the cellar's walking row (Y 90), 3 rows under the base's floor
STAIRS = ((4, 0, 5), (4, -1, 6), (4, -2, 7), (4, -3, 8))   # ESTIMATE: the flight down the left wall
OVEN = {(10, 1, 9): 'smoker', (9, 1, 10): 'furnace'}       # ESTIMATE: the bake oven corner, back right
CHIMNEY = (11, 9)             # ESTIMATE: the stack on the base's back-right wall, Y 97..101
LIGHT_MIN = 8                 # ESTIMATE: the darkest walkable cell in the base and the cellar
OPEN_GRASS = 73               # COUNT: usable cells (of 144) with nothing on them below the sails
BLOCKS = {                    # COUNT: the 3D files' blocks, weathered bricks counted as bricks
    'barrel': 23, 'chain': 21, 'chest': 4, 'chiseled_stone_bricks': 2, 'cobblestone': 188, 'cobblestone_stairs': 2,
    'composter': 1, 'dark_oak_door': 4, 'dark_oak_log': 41, 'dark_oak_planks': 57, 'deepslate_tile_slab': 7,
    'deepslate_tile_stairs': 85, 'deepslate_tiles': 11, 'dirt': 561, 'furnace': 1, 'glass_pane': 22,
    'grass_block': 75, 'gravel': 112, 'grindstone': 1, 'hay_block': 8, 'hopper': 4, 'ladder': 18, 'lantern': 9,
    'packed_ice': 5, 'polished_andesite': 12, 'smoker': 1, 'smooth_stone': 1, 'smooth_stone_slab': 1,
    'spruce_fence': 36, 'spruce_log': 24, 'spruce_planks': 17, 'spruce_trapdoor': 6, 'stone_brick_stairs': 23,
    'stone_brick_wall': 1, 'stone_bricks': 293, 'white_wool': 40}


class MasonWindmill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(WM, 'windmill.mason.yaml'))
        cls.w = cls.b.world

    def name(self, x, y, z):
        got = self.w.get(x, y, z)
        return re.sub(r'^(cracked_|mossy_)', '', got.name) if got else None   # weathered: the same block

    def test_every_block(self):
        got = Counter(re.sub(r'^(cracked_|mossy_)', '', v.name) for _, v in self.w.items())
        self.assertEqual(dict(got), BLOCKS)

    def test_the_base_and_its_skirt(self):
        x, z = AXIS
        self.assertEqual({self.name(x - 4, y, z) for y in range(0, 4)} - {None}, {'cobblestone', 'glass_pane'})
        self.assertEqual(self.name(x - 4, 4, z), 'deepslate_tile_stairs')
        self.assertEqual(self.name(x - 3, 4, z - 3), 'deepslate_tiles')    # a full tile closes the hip
        self.assertIsNone(self.name(x - 4, 0, z - 4))                      # outside the chamfer
        self.assertEqual(self.name(x, 0, z), 'stone_bricks')               # its floor, a step up

    def test_the_tower_steps_in(self):
        x, z = AXIS
        self.assertEqual(self.name(x - 3, 6, z - 1), 'stone_bricks')       # 7 across
        self.assertEqual(self.name(x - 3, 11, z - 1), 'stone_brick_stairs')   # the course
        self.assertEqual(self.name(x - 2, 12, z - 1), 'stone_bricks')      # 5 across
        self.assertEqual([self.name(x - 2, y, z - 1) for y in (17, 18)], ['polished_andesite', 'dark_oak_planks'])

    def test_the_sails(self):
        lows = [y for (_, y, z), v in self.w.items() if v.name in ('spruce_log', 'white_wool', 'spruce_fence')
                and z < 5]                                          # the sails' planes, not the cellar stairs' rail
        self.assertEqual(min(lows), LOWEST_TIP)
        self.assertEqual(self.name(AXIS[0], HUB, 3), 'dark_oak_log')
        self.assertEqual(self.name(AXIS[0] + 3, HUB - 1, 4), 'white_wool')   # the east stock's cloth below it

    def test_the_works(self):
        x, z = AXIS
        self.assertEqual({self.name(x, y, z) for y in range(FLOORS[1], HUB)}, {'dark_oak_log'})   # the upright shaft
        self.assertEqual([self.name(x, FLOORS[1], z - 1), self.name(x, FLOORS[1] + 1, z - 1)],
                         ['smooth_stone', 'smooth_stone_slab'])
        self.assertEqual({self.name(x, y, z - 1) for y in range(FLOORS[1] + 2, FLOORS[2])}, {'hopper'})
        self.assertEqual({self.name(x - 1, y, z - 1) for y in range(FLOORS[0] + 1, 23)}, {'chain'})

    def test_the_ladders_climb_every_floor(self):
        for (x, z), lo, hi in (((7, 9), 1, 7), ((8, 8), 7, 13), ((6, 8), 13, 19)):
            self.assertEqual({self.name(x, y, z) for y in range(lo, hi)}, {'ladder'})

    def test_the_footprint_stays(self):
        covered = {(x, z) for (x, y, z), _ in self.w.items() if 0 <= y < LOWEST_TIP and 2 <= x <= 13 and 2 <= z <= 13}
        self.assertEqual(144 - len(covered), OPEN_GRASS)

    def test_the_cellar(self):
        x, z = AXIS
        self.assertEqual(self.name(x, CELLAR - 1, z), 'stone_bricks')     # its floor
        self.assertEqual(self.name(x - 4, CELLAR, z), 'cobblestone')      # its walls under the base's
        self.assertEqual({self.name(x, y, z) for y in range(CELLAR, 0)}, {None})   # 3 clear rows
        self.assertEqual([self.name(px, CELLAR, 4) for px in range(5, 10)], ['packed_ice'] * 5)
        self.assertEqual([self.name(px, CELLAR + 1, 4) for px in range(5, 10)], ['barrel'] * 5)   # on the ice

    def test_the_stairs_down(self):
        for (x, y, z) in STAIRS:
            got = self.w.get(x, y, z)
            self.assertEqual((got.name, got.get('facing')), ('stone_brick_stairs', '-z'))
        self.assertEqual([self.name(5, 1, z) for z in (6, 7, 8)], ['spruce_fence'] * 3)   # railed
        self.assertEqual(self.name(4, 1, 9), 'spruce_fence')           # across the far end
        self.assertIsNone(self.name(5, 1, 5))                          # stepped off toward the room

    def test_walkable(self):
        wk = Walker(self.w, box=((0, -6, 0), (15, 8, 15)))
        lane = (7, 0, 1)
        for p in ((7, 1, 8), (10, 1, 7), (9, 1, 9), (7, CELLAR, 7), (4, CELLAR, 9), (7, CELLAR, 5), (9, CELLAR, 8)):
            self.assertTrue(wk.connected(lane, p), p)                  # no jumps, 2 clear overhead

    def test_the_oven_corner(self):
        for (x, y, z), what in OVEN.items():
            got = self.w.get(x, y, z)
            self.assertEqual((got.name, got.get('lit')), (what, True))
            self.assertEqual({self.name(x, yy, z) for yy in (2, 3, 4)}, {'stone_bricks'})   # the hood
        self.assertEqual(self.name(10, 1, 8), 'composter')
        cx, cz = CHIMNEY
        self.assertEqual({self.name(cx, y, cz) for y in range(4, 9)}, {'stone_bricks'})
        self.assertEqual(self.name(cx, 9, cz), 'stone_brick_wall')

    def test_every_room_lit(self):
        lit = block_light(self.w, box=((0, -6, 0), (15, 8, 15)))
        x, z = AXIS
        for y in (CELLAR, 1):
            for dx, dz in octagon(3, 2):
                c = (x + dx, y, z + dz)
                if self.w.get(*c) is None and self.w.get(c[0], y - 1, c[2]) is not None:
                    self.assertGreaterEqual(lit.get(c, 0), LIGHT_MIN, c)


if __name__ == '__main__':
    unittest.main()
