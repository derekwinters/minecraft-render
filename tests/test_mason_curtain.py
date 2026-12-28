"""The curtain wall written in Mason (scenes/greymantle/curtain.mason): it
keeps the ring of the Python curtain (castlekit, ward 1, the "buttressed"
field face), which is not changed.

Shared blocks from the walking level up: 8794 of 9521 cells (0.92) hold a
block in both, 5122 the same block (8741 of 9574 cells, 4986 the same,
before step 116 stood the walk's merlons on the site's even blocks; 4652 before its towers' floors and
decks were said in stone bricks, step 110, as the Python's; 8544 of 9487
cells and 4842 the same before step 111's copings: polished diorite on the
walk, polished diorite or deepslate brick on the corner towers' merlons,
stone brick on the seam towers').

    python -m pytest -q tests/test_mason_curtain.py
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


class MasonCurtain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'curtain.mason'))
        cls.py = C.curtain()

    def test_the_ring(self):
        x, r = self.b.box, self.b.run
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (22, 89, 22, 89))      # the ward's ring
        self.assertTrue(r.ring)
        self.assertEqual((r.thick, r.height), (4, 6))

    def test_the_walk_and_towers(self):
        b = self.b
        self.assertTrue(b.walk.crenellated and b.walk.corbel and b.walk.rail)
        self.assertEqual(len(b.towers), 7)                                 # four corners, three seams
        corners = sorted((t.x0, t.z0) for t, _ in b.towers if t.width == 8)
        self.assertEqual(corners, [(20, 20), (20, 84), (84, 20), (84, 84)])

    def test_the_gate_passage_where_the_gatehouse_goes(self):
        p = self.b.passage
        self.assertEqual(sorted({c[0] for c in p.cells}), [62, 63, 64, 65])

    def test_most_of_the_python_ring(self):
        a, b = filled(self.py), filled(self.b.world)
        self.assertGreater(len(a & b) / len(a | b), 0.8)
