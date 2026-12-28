"""The lighthouse written in Mason (scenes/greymantle/lighthouse/lighthouse.mason):
it keeps the form of the Python lighthouse (lighthouse_kit.py, its sizes
the constants at its top), which is not changed. Mason's site is the
Python's x + 8, z + 15, its y 0 the clifftop's walking level TOP.

Shared blocks from the walking level up: 677 of 881 cells (0.77) hold a
block in both, 384 the same block (360 before Greymantle 74 put each
face's windows at the Python's slit rows; 676 of 911, 339 the same, before step
119's lantern cap a row a ring; 623 of 945, 0.66, and 288 the same
before step 117 put the cottage's eaves above its walls).

    python -m pytest -q tests/test_mason_lighthouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LH = os.path.join(ROOT, 'scenes', 'greymantle', 'lighthouse')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, LH)

import lighthouse_kit as K                              # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

DX, DZ, G = 8, 15, K.TOP


class MasonLighthouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(LH, 'lighthouse.mason'))

    def test_the_tower_heights(self):
        x = self.b.box
        self.assertEqual(x.shape, 'round')
        self.assertEqual((x.x0 + x.width // 2 - DX, x.z0 + x.depth // 2 - DZ), (K.TX, K.TZ))
        self.assertEqual(x.storey_base(3) + G, K.SETBACK_Y)                 # the shaft from y 85
        self.assertEqual(x.top + G, K.SILL_Y)                               # the sill row y 99
        lan = self.b.others['lantern']
        self.assertEqual(lan.box.base + G, K.F_LANTERN)                    # the glass from y 100
        self.assertEqual(lan.box.top + G, K.ROOF_Y - 1)                    # to y 103

    def test_the_round_rows(self):
        from blockrender.mason.plan import cells
        a = cells(self.b.box)                                             # stage 1: 7 round, BASE_W 7, BASE_CH 2
        self.assertEqual([sum(1 for c in a if c[1] == z) for z in sorted({z for _, z in a})],
                         [3, 5, 7, 7, 7, 5, 3])
        shift = lambda cs: {(x + DX, z + DZ) for x, z in cs}
        self.assertEqual(set(a), shift(K.BASE))                           # the Python's octagon, cell for cell
        self.assertEqual(set(cells(self.b.box.storey_box(3))), shift(K.SHAFT))
        self.assertEqual(set(cells(self.b.others['lantern'].box)), shift(K.LANTERN))

    def test_the_stair_reaches_the_lantern(self):
        s = self.b.stairs
        self.assertIn('winding', s.way)
        top = max(y for _, y, _ in s.cells)
        self.assertGreaterEqual(top + 1 + G, K.SILL_Y)

    def test_cells_in_common(self):
        import mason_compare as M                     # scenes/greymantle: the comparison's Python world
        a = {k for k in M.lighthouse().blocks if k[1] >= 0}
        b = {k for k in self.b.world.blocks if k[1] >= 0}
        self.assertGreater(len(a & b) / len(a | b), 0.6)


if __name__ == '__main__':
    unittest.main()
