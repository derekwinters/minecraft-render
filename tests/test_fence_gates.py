"""Fences join a fence gate only along the gate's own line, as in the game and as the
exported blockstates do (blockrender/states.py fence_side).

    python -m unittest tests.test_fence_gates
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World                                     # noqa: E402
from blockrender.shapes import _connects                          # noqa: E402
from blockrender.states import Mapper                             # noqa: E402


class TestFenceGates(unittest.TestCase):
    def test_gate_joins_in_line_only(self):
        w = World()
        w.put(1, 0, 1, 'oak_fence_gate', facing='+z')   # runs along x
        for (x, z) in ((0, 1), (2, 1), (1, 0), (1, 2)):
            w.put(x, 0, z, 'oak_fence')
        self.assertTrue(_connects(w, (0, 0, 1), '+x', ('fence', 'fence_gate')))
        self.assertTrue(_connects(w, (2, 0, 1), '-x', ('fence', 'fence_gate')))
        self.assertFalse(_connects(w, (1, 0, 0), '+z', ('fence', 'fence_gate')))
        self.assertFalse(_connects(w, (1, 0, 2), '-z', ('fence', 'fence_gate')))

    def test_render_matches_export(self):
        w = World()
        w.put(1, 0, 1, 'oak_fence_gate', facing='+x')   # runs along z
        for (x, z) in ((0, 1), (2, 1), (1, 0), (1, 2)):
            w.put(x, 0, z, 'oak_fence')
        m = Mapper(w)
        for pos, d in (((0, 0, 1), '+x'), ((1, 0, 0), '+z'), ((1, 0, 2), '-z')):
            self.assertEqual(_connects(w, pos, d, ('fence', 'fence_gate')),
                             m.fence_side(pos, d, 'oak_fence'), (pos, d))


if __name__ == '__main__':
    unittest.main()
