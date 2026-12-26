"""The gate court written in Mason (scenes/greymantle/gate_court.mason): its
fountain variant (castlekit/forms/court_gate.py with
buildings/gate_court.json), which is not changed.

Shared blocks in the plot's frame, the ground left out but the basin's
floor: of the Python court's 60 blocks, 53 are where Mason has one too
(Mason 54 in all; 0.87 of the two together), 45 the same block. Its
lantern posts, basin and store patches land cell for cell; not written:
the hitching rail (3 fences), the stores' stacks 2 high in the Python's
own pattern (Mason's go in turn), the basin's stone floor and weathering.

    python -m pytest -q tests/test_mason_gate_court.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

from castlekit import Ward                               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonGateCourt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'gate_court.mason'))
        wd = Ward('v10_ward')
        w, own, _, blds = wd.build(ids=['court'])
        cls.m = blds['court'].m
        xs, ys, zs = zip(*own['court'])
        fx0, _, fz0, _ = cls.m['fountain']                 # the plot frame from the basin's corner
        ox, oz = min(x for x, y, z in own['court'] if w.blocks[(x, y, z)].name == 'water') - fx0 - 1, \
            min(z for x, y, z in own['court'] if w.blocks[(x, y, z)].name == 'water') - fz0 - 1
        oy = min(ys) + 1
        cls.py = {(x - ox, y - oy, z - oz): w.blocks[(x, y, z)].name for x, y, z in own['court']}

    def test_the_posts(self):
        posts = next(t for t in self.b.yard_things if hasattr(t, 'xs'))
        self.assertEqual(sorted(posts.cells), sorted(tuple(p) for p in self.m['posts']))
        for x, z in posts.cells:
            self.assertEqual(self.py[(x, 2, z)], 'lantern')

    def test_the_fountain(self):
        f = next(t for t in self.b.yard_things if hasattr(t, 'water'))
        self.assertEqual((f.x, f.x + f.wide - 1, f.z, f.z + f.deep - 1), tuple(self.m['fountain']))
        self.assertEqual({(x, z) for (x, y, z), n in self.py.items() if n == 'water'}, set(f.water))
        self.assertEqual(self.b.world.get(f.x, 1, f.z).name, 'polished_diorite_slab')

    def test_the_stores(self):
        stores = [t for t in self.b.yard_things if hasattr(t, 'blocks')]
        self.assertEqual([(s.x, s.z) for s in stores], [tuple(s[:2]) for s in self.m['stores']])
        python = {(x, z) for (x, y, z), n in self.py.items() if n in ('barrel', 'hay_block') and y == 0}
        mine = {c for s in stores for c in s.cells}
        self.assertTrue(python <= mine)

    def test_shared_cells(self):
        m = {k for k, v in self.b.world.items() if k[1] >= 0 or (k[1] == -1 and k in self.py)}
        self.assertGreater(len(m & set(self.py)) / len(m | set(self.py)), 0.8)


if __name__ == '__main__':
    unittest.main()
