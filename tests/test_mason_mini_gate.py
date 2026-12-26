"""The mini gate written in Mason (scenes/greymantle/mini-gate/mini_gate.mason):
it keeps form A of the Python mini gate (mini_gate_kit.py), which is not
changed.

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
        self.assertEqual((x.x0 - sx, x.x1 - sx, x.z0 - sz), (-14, 12, 0))   # the kit's local frame
        self.assertEqual((self.b.run.thick, self.b.run.height), (4, 6))

    def test_the_seam_tower_opened(self):
        b, sx, sz = self.b, C.MINI_GATE_SHIFT[0], C.MINI_GATE_SHIFT[1]
        (t, tw), = b.towers
        self.assertEqual((t.x0 - sx, t.x1 - sx, t.z0 - sz), (-3, 0, -2))
        self.assertEqual(tw.out_by, 2)
        self.assertEqual(sorted({c[0] - sx for c in b.passage.cells}), [-2, -1])
        self.assertTrue(b.passage.portcullis)

    def test_most_of_the_python_gate(self):
        a, b = filled(self.py), filled(self.b.world)
        self.assertGreater(len(a & b) / len(a | b), 0.7)
