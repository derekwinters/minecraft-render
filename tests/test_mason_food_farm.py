"""The food farm (scenes/greymantle/food_farm.mason.yaml): a yard on three
plots, fifteen crop plots in pairs either side of water channels, dirt-path
walks, a fenced front with a gate, the berry bed and the service bay on the
back; its frame the strip's own, y 0 the walking level. Ward 1 stamps it on
plots (1, 3) to (3, 3).

    python -m pytest -q tests/test_mason_food_farm.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

PLOT_W, PLOT_L = 2, 8          # COUNT: each crop plot 2 wide, 8 deep
PLOT_Z = (4, 11)               # COUNT: the plots' rows
GATE_X = (23, 24)              # COUNT: the gate pair on the front fence
FENCE_Z = 1                    # COUNT: the front fence a block in from the edge


class MasonFoodFarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'food_farm.mason.yaml'))

    def test_the_strip(self):
        p = self.b.plots
        self.assertEqual((p.wide, p.deep), (PLOT_W, PLOT_L))
        self.assertEqual(len(p.crops), 16)                         # 15 crops and a walk
        self.assertEqual(p.crops.count('path'), 1)
        self.assertEqual((self.b.site.width, self.b.site.depth), (48, 16))
        self.assertEqual({z for cs in p.cells.values() for _, z in cs}, set(range(PLOT_Z[0], PLOT_Z[1] + 1)))

    def test_the_walks_and_channels(self):
        w = self.b.world
        self.assertEqual(w.get(10, -1, 2).name, 'dirt_path')     # the front walk
        self.assertEqual(w.get(2, -1, 6).name, 'water')          # the channel down the west edge
        self.assertEqual(w.get(43, -1, 6).name, 'water')         # and beside the bamboo

    def test_the_beds(self):
        w = self.b.world
        self.assertEqual(w.get(44, 0, 6).name, 'bamboo')
        self.assertEqual(w.get(39, 0, 5).name, 'jungle_log')     # the cocoa on jungle posts
        self.assertEqual(w.get(39, 0, 4).name, 'cocoa')
        self.assertEqual(w.get(36, 0, 12).name, 'sweet_berry_bush')
        self.assertEqual({w.get(x, 0, 13).name for x in (3, 6, 7, 8)}, {'composter', 'chest', 'barrel', 'crafting_table'})
        flowers = {w.get(x, 0, z).name for x in (30, 31) for z in range(4, 12)}
        self.assertGreaterEqual(len(flowers), 8)                 # the dye flowers, eight kinds

    def test_the_fence_and_gate(self):
        y, w = self.b.yard, self.b.world
        self.assertEqual(sorted(x for x, _ in y.gap), list(GATE_X))
        self.assertEqual(w.get(GATE_X[0], 0, FENCE_Z).name, 'oak_fence_gate')
        self.assertEqual(w.get(22, 2, 1).name, 'lantern')        # on the gate posts


if __name__ == '__main__':
    unittest.main()
