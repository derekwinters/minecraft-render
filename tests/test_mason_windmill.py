"""The windmill (scenes/greymantle/windmill/windmill.mason.yaml): a slender
stone tower mill on a low octagonal storage base on one plot, its cap,
sails and works. y 0 the walking level (Y 93), the plot frame.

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

from blockrender.mason import compile_file              # noqa: E402

AXIS = (7, 7)                 # ESTIMATE: the middle of the usable 12 x 12
FLOORS = (1, 7, 13, 19)       # COUNT: the store, milling, bin and cap floors (Y 94, 100, 106, 112)
HUB = 21                      # ESTIMATE: the windshaft and hub (Y 114)
LOWEST_TIP = 15               # COUNT: the lowest sail tip, Y 108
BLOCKS = {                    # COUNT: the 3D files' blocks, weathered bricks counted as bricks
    'barrel': 15, 'chain': 21, 'chest': 4, 'chiseled_stone_bricks': 2, 'cobblestone': 86, 'cobblestone_stairs': 2,
    'dark_oak_door': 4, 'dark_oak_log': 41, 'dark_oak_planks': 57, 'deepslate_tile_slab': 7,
    'deepslate_tile_stairs': 86, 'deepslate_tiles': 11, 'glass_pane': 22, 'grass_block': 144, 'gravel': 112,
    'grindstone': 1, 'hay_block': 8, 'hopper': 4, 'ladder': 18, 'lantern': 4, 'polished_andesite': 12,
    'smooth_stone': 1, 'smooth_stone_slab': 1, 'spruce_fence': 32, 'spruce_log': 24, 'spruce_planks': 17,
    'spruce_trapdoor': 6, 'stone_brick_stairs': 16, 'stone_bricks': 241, 'white_wool': 40}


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
        lows = [y for (_, y, z), v in self.w.items() if v.name in ('spruce_log', 'white_wool', 'spruce_fence')]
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


if __name__ == '__main__':
    unittest.main()
