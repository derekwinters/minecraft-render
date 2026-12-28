"""The apothecary written in Mason (scenes/greymantle/apothecary/apothecary.mason):
it keeps the form of the Python apothecary (apothecary_kit.py, its sizes
the constants at its top), which is not changed. Both are in the plot's
frame; Mason's y 0 is the Python's walking level Y 93.

Shared blocks from the walking level up: 402 of 623 cells (0.65) hold a
block in both, 135 the same block (132 before Greymantle 74 put its
windows at the Python's blocks, 2 tall; 384 cells, 129 the same, before step
115's solid hip roof).

    python -m pytest -q tests/test_mason_apothecary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APO = os.path.join(ROOT, 'scenes', 'greymantle', 'apothecary')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, APO)

import apothecary_kit as K                              # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND                                            # Y 93: Mason's y 0


class MasonApothecary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(APO, 'apothecary.mason'))

    def test_the_range(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X1, K.Z0, K.Z1))
        self.assertEqual(x.top + G, K.CEIL_Y - 1)                          # RANGE_ROWS: walls to y 97
        self.assertEqual(self.b.roof.ridge_y + G, int(K.RIDGE_TOP))          # the ridge at y 100
        self.assertEqual(self.b.door.cells[0][0], K.DOOR_X)

    def test_the_kiln_drum_where_the_pythons_stands(self):
        k = self.b.others['kiln'].box
        self.assertEqual(k.shape, 'round')
        kw = self.b.others['kiln'].world
        cells = {(x, z) for (x, y, z), blk in kw.items() if y == 2 and blk.name != 'ladder'}
        self.assertEqual(cells, set(K.ring(K.DRUM)))                       # the drum's wall ring, the Python's
        self.assertEqual(k.top + G, K.DRUM_TOP)
        self.assertEqual(k.storey_base(1) + G, K.F_DRY)
        w = self.b.world
        self.assertEqual(w.get(8, 0, 7).name, 'dark_oak_door')               # KILN_DOOR, through the shared wall

    def test_cells_in_common(self):
        import mason_compare as M                     # scenes/greymantle: the comparison's Python world
        a = {k for k in M.apothecary().blocks if k[1] >= 0}
        b = {k for k in self.b.world.blocks if k[1] >= 0}
        self.assertGreater(len(a & b) / len(a | b), 0.6)


if __name__ == '__main__':
    unittest.main()
