"""The path written in Mason (scenes/greymantle/path/path.mason): the
showcase layout of the Python path (path/path.py, finished stage), which
is not changed.

Mason's site is the showcase moved 20 along and 20 back. Shared blocks on
the path's cells (the ground's grass left out): of the Python's 618 path
cells Mason lays 598, each at the Python's walking level (Mason 628 in
all: its gate stairs are 5 wide, the Python's 4, and the Python's landing
pad is not written); of every block on those cells from the ground up,
811 of 995 (0.82) are in both, 417 the same block (the Python's walk is a
random mix of five stones, Mason's one). Lantern posts: 21 of the
Python's 23, every one of Mason's among them (the landing's two are not
written). Not written: the landing pad, the chevron walk, the inlays, the
mound beyond the path, the gate stub, the river and the bridge.

    python -m pytest -q tests/test_mason_path.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'path')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import path as P                                         # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

OX = OZ = 20                                             # the showcase moved 20 along and 20 back


class MasonPath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'path.mason'))
        _, _, cls.info = P.build('finished')
        cls.py = {(x + OX, z + OZ) for x, z in cls.info['cells']}

    def test_the_cells(self):
        mine = set(self.b.paths.heights)
        self.assertGreater(len(mine & self.py) / len(self.py), 0.95)
        self.assertGreater(len(mine & self.py) / len(mine), 0.95)

    def test_the_levels(self):
        hs = self.b.paths.heights
        for c in set(hs) & self.py:
            self.assertEqual(hs[c], P.height(c[0] - OX, c[1] - OZ), c)

    def test_the_stairs_and_half_steps(self):
        steps = self.b.paths.steps
        self.assertTrue({(x + OX, z + OZ) for x, z in P.stair_cells()} <= {c for c, k in steps.items() if k == 'stair'})
        py_slabs = {(x + OX, z + OZ) for x, z in self.info['slabs']}
        mine = {c for c, k in steps.items() if k == 'slab'}
        self.assertEqual(mine & py_slabs, py_slabs)

    def test_the_posts(self):
        py = {(x + OX, z + OZ) for x, z in self.info['posts']}
        mine = set(self.b.paths.lanterns)
        self.assertTrue(mine <= py)
        self.assertGreaterEqual(len(mine), len(py) - 2)


if __name__ == '__main__':
    unittest.main()
