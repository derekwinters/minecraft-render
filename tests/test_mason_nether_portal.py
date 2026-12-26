"""The Nether portal hall written in Mason (scenes/greymantle/nether-portal/
nether_portal.mason): it keeps the form of the Python hall
(nether_portal_kit.py), which is not changed. Both are in the plot's own
frame, y 0 the main floor's walking level.

Shared blocks from the walking level up: 490 of 636 cells (0.77) hold a
block in both, 258 the same block (248 before Greymantle 74 put its
windows at the Python's blocks, 2 up).

    python -m pytest -q tests/test_mason_nether_portal.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'nether-portal')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import nether_portal_kit as K                           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonNetherPortal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'nether_portal.mason'))

    def test_the_hall(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.HX0, K.HX1, K.HZ0, K.HZ1))
        self.assertEqual(x.top, K.ROOF_Y)            # the walls and the plate under the first roof row
        self.assertEqual(x.corners, 'polished_diorite')

    def test_the_bay_a_cross_wing(self):
        wb = self.b.wing.box
        self.assertTrue(self.b.wing.cross)
        self.assertEqual((wb.x0, wb.x1, wb.z0, wb.z1), (K.BX0, K.BX1, K.BZ0, K.BZ1))
        self.assertEqual(wb.top, K.BAY_ROOF_Y)

    def test_the_roofs(self):
        b, w = self.b, self.b.world
        self.assertEqual((b.roof.ridge_along, b.roof.ridge_y, b.roof.steep), ('x', K.RIDGE_Y, False))
        self.assertEqual(b.wing.roof_y, K.BAY_RIDGE_Y)
        for z in range(K.HZ0 - K.OVERHANG, K.HZ1 + K.OVERHANG + 1):    # the hall's roof row by row, but over the bay
            if not (K.in_bay(K.HX0, z) and z >= K.BZ0):
                self.assertIsNotNone(w.get(K.HX0, K.hall_roof_y(z), z))
        self.assertIsNone(w.get(K.MID, K.hall_roof_y(K.HZ1 + 1), K.HZ1 + 1))
        for xx in range(K.BX0 - K.OVERHANG, K.BX1 + K.OVERHANG + 1):   # the bay's, from the shared wall back
            self.assertIn('deepslate_tile', w.get(xx, K.bay_roof_y(xx), K.BZ0).name)
            self.assertIn('deepslate_tile', w.get(xx, K.bay_roof_y(xx), K.BZ1 + K.OVERHANG).name)
            self.assertIsNone(w.get(xx, K.bay_roof_y(xx), K.BZ0 - 1))

    def test_the_door_and_vault(self):
        b = self.b
        self.assertEqual(b.door.at['front'][0], K.MID)
        self.assertTrue(b.box.cellar_whole)
        self.assertEqual(b.box.cellar, K.VAULT_DEPTH - 2)               # 4 clear rows


if __name__ == '__main__':
    unittest.main()
