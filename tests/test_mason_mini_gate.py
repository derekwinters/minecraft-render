"""The mini gate written in Mason (scenes/greymantle/mini-gate/mini_gate.mason):
it keeps form A of the Python mini gate (mini_gate_kit.py), which is not
changed.

Shared blocks from the walking level up: 931 of 993 cells (0.94) hold a
block in both, 518 the same block (925 of 991 and 512 before step 111's
stone brick coping on the tower's merlons; before step 110: 799 of 1049, 0.76, 424
the same; step 110 gave it the stone wall rail and lantern posts, its
tower's merlons on a stone deck, and its stretch a block longer, x 2..29
as the Python's, which puts the tower and passage on the Python's
columns).

    python -m pytest -q tests/test_mason_mini_gate.py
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


class MasonMiniGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'mini-gate', 'mini_gate.mason'))
        cls.py = C.mini_gate()

    def test_the_stretch(self):
        x, (sx, sz) = self.b.box, C.MINI_GATE_SHIFT
        self.assertEqual((x.x0 - sx, x.x1 - sx, x.z0 - sz), (-14, 13, 0))   # the kit's local frame, x 2..29
        self.assertEqual((self.b.run.thick, self.b.run.height), (4, 6))

    def test_the_seam_tower_opened(self):
        b, sx, sz = self.b, C.MINI_GATE_SHIFT[0], C.MINI_GATE_SHIFT[1]
        (t, tw), = b.towers
        self.assertEqual((t.x0 - sx, t.x1 - sx, t.z0 - sz), (-2, 1, -2))   # where the Python's blocks stand
        self.assertEqual(tw.out_by, 2)
        self.assertEqual(sorted({c[0] - sx for c in b.passage.cells}), [-1, 0])
        self.assertTrue(b.passage.portcullis)

    def test_most_of_the_python_gate(self):
        a, b = filled(self.py), filled(self.b.world)
        self.assertGreater(len(a & b) / len(a | b), 0.9)

    def test_the_wall_rail_and_lantern_posts(self):
        w, sx = self.b.world, C.MINI_GATE_SHIFT[0]
        walk = self.b.walk
        self.assertEqual((walk.top_rail, walk.posts, walk.lanterns, walk.start), ('wall', 5, 10, 1))
        z = self.b.box.z0 - 1                           # the corbelled parapet's row
        for x in (3, 23):                               # a lantern post: a block, two walls, the lantern
            plain = lambda b: b.name.removeprefix('mossy_').removeprefix('cracked_')   # noqa: E731
            self.assertEqual([plain(w.get(x, y, z)) for y in range(7, 11)],
                             [plain(self.py.get(x, y, z)) for y in range(7, 11)])
        self.assertEqual(w.get(5, 7, z).name, 'stone_brick_wall')
        self.assertEqual(w.get(8, 7, z).name.removeprefix('mossy_').removeprefix('cracked_'),
                         self.py.get(8, 7, z).name.removeprefix('mossy_').removeprefix('cracked_'))
