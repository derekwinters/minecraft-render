"""Food farm: layout assertions, hydration, plot count, and a chunk-aligned export."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import food_farm as F                            # noqa: E402
import food_farm_export as FE                    # noqa: E402


class TestFoodFarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.info = F.build()
        cls.farm = F.farm_only(cls.w, cls.info['ctx'])

    def test_16_plots_16_cells_each(self):
        self.assertEqual(len(self.info['cells']), 16)
        self.assertTrue(all(len(c) == 16 for c in self.info['cells'].values()))

    def test_all_plots_hydrated(self):
        for cs in self.info['cells'].values():
            for x, z in cs:
                d = min(max(abs(x - wx), abs(z - wz)) for wx, wz in self.info['water'])
                self.assertLessEqual(d, F.HYDRATE)

    def test_footprint_and_notch(self):
        xs = [p[0] for p in self.farm.blocks]
        zs = [p[2] for p in self.farm.blocks]
        self.assertLessEqual(max(xs), F.FARM_W - 1 - F.CURTAIN_T)
        self.assertLessEqual(max(zs), F.FARM_D - 1 - F.CURTAIN_T)
        for x in range(F.NOTCH[0], F.NOTCH[1] + 1):
            for z in range(F.NOTCH[2], F.NOTCH[3] + 1):
                self.assertTrue(all((x, y, z) not in self.farm.blocks for y in range(12)))

    def test_export_corner(self):
        with tempfile.TemporaryDirectory() as d:
            res, _ = FE.export_all(d)
            self.assertEqual(tuple(res['model'].min), F.PASTE)
            self.assertEqual(len(res['model'].states), len(self.farm))
            self.assertFalse(res['model'].unmapped)


if __name__ == '__main__':
    unittest.main()
