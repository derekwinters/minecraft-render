"""The food farm written in Mason (scenes/greymantle/food_farm.mason): the
Python food farm (food_farm.py), which is not changed.

Shared blocks, the Python's context (curtain and towers) left out, the
Python's ground layer y 0 as Mason's y -1: above the ground 304 of 633
cells (0.48) hold a block in both, 275 the same block (the bamboo plot
stands 2 left of the Python's, the berry bed, service bay, lantern posts
and cocoa posts are not written); in the ground layer 416 of 640 cells
the same block (Mason's walks are gravel, the Python's dirt path).

    python -m pytest -q tests/test_mason_food_farm.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import food_farm as F                                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

NAMES = {'beetroots': 'beetroots', 'pumpkin': 'pumpkin_stem', 'melon': 'melon_stem', 'flowers': 'poppy',
         'mushrooms': 'red_mushroom'}


class MasonFoodFarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'food_farm.mason'))
        cls.py, cls.info = F.build()

    def test_the_strip(self):
        p = self.b.plots
        self.assertEqual((p.wide, p.deep), (F.PLOT_W, F.PLOT_L))
        self.assertEqual([NAMES.get(c, c) for c in F.PLOTS], p.crops)
        mine = {i: (min(c[0] for c in cs), max(c[0] for c in cs)) for i, cs in p.cells.items()}
        python = list(F.plot_boxes().values())
        self.assertEqual([mine[i] for i in range(14)], python[:14])           # all but the last, cell for cell
        self.assertEqual({z for cs in p.cells.values() for _, z in cs}, set(range(F.PLOT_Z[0], F.PLOT_Z[1] + 1)))
        water = {(x, z) for x, z in self.info['water']}
        self.assertGreater(len(water & set(p.water)) / len(water), 0.75)   # less the Python's first and last channels

    def test_the_crops_and_their_ground(self):
        w, py = self.b.world, self.py
        for i, crop in enumerate(F.PLOTS[:14]):
            if crop == 'flowers':                                           # a mix of eight in the Python
                continue
            x, z = self.b.plots.cells[i][0]
            self.assertEqual(w.get(x, -1, z).name, py.get(x, 0, z).name, crop)    # the ground under it
            self.assertEqual(getattr(w.get(x, 0, z), 'name', None), getattr(py.get(x, 1, z), 'name', None), crop)

    def test_the_fence_and_gate(self):
        y = self.b.yard
        self.assertEqual(sorted(x for x, _ in y.gap), list(F.GATE_X))
        self.assertEqual({z for _, z in y.ring if _ > F.FENCE_X}, {F.FENCE_Z})
        self.assertEqual(self.b.world.get(F.GATE_X[0], 0, F.FENCE_Z).name, 'oak_fence_gate')


if __name__ == '__main__':
    unittest.main()
