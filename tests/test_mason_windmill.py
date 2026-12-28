"""The windmill's body written in Mason (scenes/greymantle/windmill/windmill.mason):
it keeps the form of the Python windmill's body (windmill_kit.py, its
sizes the constants at its top), which is not changed. Both are in the
plot's frame; Mason's y 0 is the Python's walking level GROUND (Y 93).

    python -m pytest -q tests/test_mason_windmill.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WM = os.path.join(ROOT, 'scenes', 'greymantle', 'windmill')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, WM)

import windmill_kit as K                                # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.plan import cells                # noqa: E402

G = K.GROUND


class MasonWindmill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(WM, 'windmill.mason'))

    def test_the_tiers_are_the_pythons_octagons(self):
        x = self.b.box
        self.assertEqual(set(cells(x)), K.base_oct())                      # 9 round: R_BASE, BASE_CHAMFER
        self.assertEqual(set(cells(x.storey_box(1))), K.oct_(K.R_LOW))     # 7 round: R_LOW, CHAMFER
        self.assertEqual(set(cells(x.storey_box(2))), K.oct_(K.R_HIGH))    # 5 round: R_HIGH

    def test_the_levels(self):
        x = self.b.box
        self.assertEqual([x.storey_base(i) + G for i in range(3)], [K.F0, K.F1, K.F2])
        self.assertEqual(x.top + G, K.CURB)                                # the deck on the curb, Y 111
        cap = self.b.others['cap']
        self.assertEqual(cap.box.base + G, K.F3)
        self.assertEqual(cap.box.top + G, K.CAP_WALL_TOP)
        self.assertEqual(cap.roof.ridge_y + G, K.RIDGE)
        self.assertEqual(self.b.door.cells[0][0], K.FRONT_DOOR[0])

    def test_cells_in_common(self):
        import mason_compare as M                     # scenes/greymantle: the comparison's Python world
        a = {k for k in M.windmill(sails=False).blocks if k[1] >= 0}
        b = {k for k in self.b.world.blocks if k[1] >= 0}
        self.assertGreater(len(a & b) / len(a | b), 0.65)


if __name__ == '__main__':
    unittest.main()
