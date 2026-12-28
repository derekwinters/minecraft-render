"""The butcher (scenes/greymantle/butcher/butcher.mason.yaml): a 7 x 7
front-gabled stone shop with a loft and a cold store, a 5 x 7 rubble
smokehouse beside it with the fed smoker and a deep chimney, and a walled
back yard, on one 16 x 16 plot; y 0 the walking level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_butcher.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

SHOP = (2, 8, 3, 9)           # ESTIMATE: the shop x 2..8, z 3..9
SMOKEHOUSE = (8, 12, 3, 9)    # ESTIMATE: the smokehouse x 8..12, sharing the shop's east wall
GATE = [(6, 13), (7, 13)]     # ESTIMATE: the back gate


class MasonButcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'butcher', 'butcher.mason.yaml'))
        cls.names = [blk.name for _, blk in cls.b.world.items()]

    def test_the_two_masses(self):
        x, s = self.b.box, self.b.others['smokehouse'].box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), SHOP)
        self.assertEqual((s.x0, s.x1, s.z0, s.z1), SMOKEHOUSE)
        self.assertGreater(s.top, x.top - 2)
        self.assertEqual(self.b.others['smokehouse'].roof.style, 'hip')
        self.assertEqual(self.b.roof.ridge_along, 'z')                    # the shop's gable to the street

    def test_one_smoker_fed(self):
        self.assertEqual(self.names.count('smoker'), 1)
        self.assertEqual(self.names.count('hopper'), 3)

    def test_the_one_bed(self):
        self.assertEqual(self.names.count('red_bed'), 2)

    def test_the_cold_store(self):
        w = self.b.world
        self.assertEqual(self.names.count('packed_ice'), 12)
        self.assertEqual(self.names.count('blue_ice'), 2)
        steps = sorted(p for p, blk in w.items() if blk.name == 'stone_brick_stairs' and p[1] < 0)
        self.assertEqual({p[0] for p in steps}, {3})                       # along the west wall
        self.assertEqual(len(steps), 4)

    def test_meat_on_chains(self):
        self.assertEqual(self.names.count('nether_wart_block'), self.names.count('chain'))
        self.assertGreaterEqual(self.names.count('nether_wart_block'), 10)

    def test_the_shop_front(self):
        w = self.b.world
        self.assertEqual({w.get(x, 3, 2).name for x in range(2, 9)}, {'deepslate_tile_slab'})   # the pentice
        self.assertEqual({w.get(x, 3, 3).name for x in range(3, 8)}, {'dark_oak_log'})          # the lintel
        self.assertEqual(len(self.b.set_blocks), 1)                                              # the hoist beam

    def test_the_hearth_and_the_yard(self):
        w = self.b.world
        self.assertEqual(w.get(12, 0, 7).name, 'campfire')
        self.assertEqual(w.get(12, -1, 7).name, 'hay_block')
        self.assertEqual(sorted(self.b.yard.gap), GATE)


if __name__ == '__main__':
    unittest.main()
