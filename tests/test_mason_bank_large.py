"""The large bank written in Mason (scenes/greymantle/bank/bank_large.mason):
the form of the Python large bank (bank/bank_large_kit.py), which is not
changed.

Shared blocks in the plot frame from the walking level up (Mason's y 0 is
the Python's GROUND, Y 93): 5378 of 6228 cells (0.86) hold a block in
both, 3549 the same block (3397 the same before Greymantle 74 put its
barred windows between the columns, its slits in the towers and their
trim where the Python's are; 5378 of 6218, 3399 the same, before the ladder
moved out of the back-left tower into the hall; 4838 of 5966 cells, 3118
the same, before step 115's solid towers; 2795 before step 107's quoins, 2966 before step
108's column ends, cornice and entablature band; 4752 cells and 3032 the
same before step 111's stone brick copings on the parapets and merlons). Its body,
attic, four towers (2 out at the front, 1 at the sides and back), six
columns with their entablature and the towers' quoins every other row land
cell for cell; not written: the column bases, capitals and cornice, the
slits and barred windows, the buttresses on the back and the rooms.
The Python's back-left tower is hollow from the ground floor to the vault
floor round its spiral stair (solid above), the other three solid but
for their rooms; all four stay solid here: a box has one tower line, and
the back-left one hollow (to its top, a floor at each storey, as Mason
builds it) shares fewer, 5282 of 6126 cells (0.86), 3343 the same.

    python -m pytest -q tests/test_mason_bank_large.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'bank')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import bank_large_kit as K                               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND


class MasonBankLarge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'bank_large.mason'))
        cls.py, _ = K.build()

    def test_the_body_and_attic(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X1, K.Z0, K.Z1))
        attic = x.storey_box(3)
        self.assertEqual((attic.x0, attic.x1, attic.z0, attic.z1), (*K.ATTIC_X, K.Z0, K.Z1))
        self.assertEqual([x.storey_base(i) + G for i in range(1, 4)], [K.F1, K.F2, K.F3])
        self.assertEqual(x.top + G, K.ATTIC_ROOF - 1)

    def test_the_towers(self):
        mine = sorted((t.x0, t.x1, t.z0, t.z1) for t in self.b.tower.boxes)
        self.assertEqual(mine, sorted(K.tower_box(k) for k in K.TOWERS))
        self.assertEqual(self.b.tower.boxes[0].top + G, K.TOWER_TOP)

    def test_the_colonnade(self):
        self.assertEqual([x for x, _ in self.b.patio.posts], list(K.COLUMNS))
        self.assertEqual({z for _, z in self.b.patio.posts}, {K.COL_Z})
        self.assertEqual(self.b.patio.roof_y[0] + G, K.ENTABLATURE_Y)
        for x in K.COLUMNS:
            self.assertEqual(self.b.world.get(x, 5, K.COL_Z).name, self.py.get(x, G + 5, K.COL_Z).name)

    def test_shared_cells(self):
        a = {(x, y - G, z) for (x, y, z), v in self.py.items() if y >= G}
        m = {k for k, v in self.b.world.items() if k[1] >= 0}
        self.assertGreater(len(a & m) / len(a | m), 0.75)


if __name__ == '__main__':
    unittest.main()
