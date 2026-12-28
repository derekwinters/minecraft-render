"""The gatehouse written in Mason (scenes/greymantle/gatehouse.mason): it
keeps the form of the Python twin-tower gatehouse with its curtain stubs,
which is not changed. Its towers stand 2 out at the front and flush at
the sides as the Python's: the share of the Python's cells went from 983
of 1535 (0.64, 510 the same block) to 1108 of 1432 (0.77, 606 the same),
with step 111's polished diorite coping on the curtain stubs' walks to
1116 of 1436 (0.78, 612 the same), and with step 112's parapet and tower
tops on polished diorite corbels to 1266 of 1410 (0.90, 752 the same),
and with step 116's merlons on the stubs' even blocks to 1268 of 1406
(0.90, 758 the same), and with step 126's hip roof on the deck to 1340 of
1406 (0.95, 814 the same).

    python -m pytest -q tests/test_mason_gatehouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import mason_compare as C                               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


def filled(w):
    return {k for k, v in w.items() if k[1] >= 0}


class MasonGatehouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'gatehouse.mason'))
        cls.py = C.gatehouse()

    def test_the_body(self):
        x, (sx, sz) = self.b.box, C.GATEHOUSE_SHIFT
        self.assertEqual((x.x0 + sx, x.x1 + sx, x.z0 + sz, x.z1 + sz), (58, 69, 21, 27))
        self.assertEqual(x.storeys, 2)

    def test_the_passage_in_the_python_place(self):
        b, sx = self.b, C.GATEHOUSE_SHIFT[0]
        self.assertEqual(sorted({c[0] + sx for c in b.passage.cells}), [62, 63, 64, 65])
        self.assertTrue(b.passage.arched and b.passage.portcullis)
        x = b.box
        for xx in range(x.x0 + 4, x.x0 + 8):                               # open through, front to back
            for z in range(x.z0, x.z1 + 1):
                self.assertIsNone(b.world.get(xx, 1, z))

    def test_the_towers_and_stubs(self):
        t = self.b.tower
        self.assertEqual(t.places, ('front left', 'front right'))
        self.assertEqual((t.wide, t.storeys), (3, 3))                       # a storey over the body
        self.assertEqual((t.out_of('front'), t.out_of('left'), t.out_of('right')), (2, 0, 0))
        x, (sx, sz) = self.b.box, C.GATEHOUSE_SHIFT
        self.assertEqual([(cx + sx, cz + sz) for cx, cz in (t.corner(x, p) for p in t.places)],
                         [(58, 19), (67, 19)])                               # flush with the body's sides
        self.assertEqual(sorted(self.b.others), ['left curtain', 'right curtain'])

    def test_much_of_the_python_gatehouse(self):
        a, b = filled(self.py), filled(self.b.world)
        self.assertGreater(len(a & b) / len(a | b), 0.88)

    def test_the_machicolations(self):
        b, w, x = self.b, self.b.world, self.b.box
        self.assertEqual((b.roof.parapet_corbels, b.tower.top_corbels), ('polished_diorite', 'polished_diorite'))
        for c in ((x.x0 - 1, x.top, x.z1 + 1), (x.x0 + 5, x.top, x.z0 - 1)):   # the body's, behind and between the towers
            self.assertEqual(w.get(*c).name, self.py.get(*c).name, c)
        tb = b.tower.boxes[0]
        for y in range(tb.top, tb.top + 3):                                   # a tower's corner: corbel, parapet, merlon
            c = (tb.x0 - 1, y, tb.z0 - 1)
            self.assertEqual(w.get(*c).name.removeprefix('cracked_').removeprefix('mossy_'),
                             self.py.get(*c).name.removeprefix('cracked_').removeprefix('mossy_'), c)
