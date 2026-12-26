"""The stable written in Mason (scenes/greymantle/stable/stable.mason): it
keeps the form of the Python stable (castlekit/forms/stable_paddock.py, as
the v10 ward builds it), which is not changed.

Shared blocks from the walking level up: 392 of 462 cells (0.85) hold a
block in both, 318 the same block (279 cells, 0.60, and 205 the same
before step 130's two shade oaks in the paddock; 204 the same before
Greymantle 74 put its back windows over the stalls' first blocks).

    python -m pytest -q tests/test_mason_stable.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, STYLE)

from castlekit import Ward                               # noqa: E402
from castlekit.canvas import Canvas                      # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402


class MasonStable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'stable', 'stable.mason'))
        wd = Ward('v10_ward')
        s = wd.building('stable')
        cls.m, cls.py = s.m, World()
        cls.info = s.form.build(Canvas(cls.py, (0, 0, 0), 0, s.roles), s.m, wd.style.p)

    def test_the_range(self):
        x, (x0, x1, z0, z1) = self.b.box, self.info['box']
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (x0, x1, z0, z1))
        self.assertEqual(x.top, self.m['wall_h'])                              # walls y 0..4
        self.assertEqual(x.storey_base(1) - 1, self.info['loft'])              # the loft floor
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 32))
        self.assertTrue(x.weathered)

    def test_the_open_front_on_spruce_posts(self):
        w, x = self.b.world, self.b.box
        self.assertEqual(x.open, ('front',))
        posts = [px for px in range(x.x0 + 1, x.x1) if w.get(px, 0, x.z0)]
        python = [px for px in range(x.x0 + 1, x.x1) if self.py.get(px, 0, x.z0).name == 'spruce_log']
        self.assertEqual(posts, python)                                         # x 4, 7, 10
        for px in posts:
            self.assertEqual({w.get(px, y, x.z0).name for y in range(0, x.top + 1)}, {'spruce_log'})
        self.assertEqual({w.get(px, 2, x.z0).name for px in range(x.x0 + 1, x.x1)}, {'spruce_log'})   # the lintel
        self.assertIsNone(w.get(x.x0 + 3, 1, x.z0))                             # open under it

    def test_the_low_gable(self):
        r, w, x = self.b.roof, self.b.world, self.b.box
        self.assertEqual(r.ridge_y, self.info['ridge'] - 1)                      # the ridge row, y 7
        self.assertEqual(w.get(x.x0 + 3, x.top, x.z0 - 1).name, 'deepslate_tile_stairs')   # the front eave
        self.assertEqual(self.py.get(x.x0 + 3, x.top, x.z0 - 1).name, 'deepslate_tile_stairs')
        tiles = lambda wd: {p for p, blk in wd.items() if blk.name.startswith('deepslate_tile')}   # noqa: E731
        self.assertEqual(tiles(w), tiles(self.py))                             # flush at the back and the verges

    def test_the_paddock_fence(self):
        y = self.b.yard
        fx0, _, fz0, fz1 = self.info['fence']
        python = {(px, pz) for px in range(16) for pz in range(32)
                  if (b := self.py.get(px, 0, pz)) and b.name in ('oak_fence', 'oak_fence_gate')}
        mine = set(y.ring) | set(y.gap)
        self.assertEqual({c for c in mine if c[0] == fx0}, {c for c in python if c[0] == fx0})   # the west side, to the range
        self.assertEqual(max(z for px, z in mine if px == fx0), fz1)
        self.assertEqual({z for _, z in mine if _ != fx0}, {fz0})               # the front, z 2
        self.assertEqual(y.fence_block, 'oak_fence')
        gates = sorted((px, pz) for px, pz in python if self.py.get(px, 0, pz).name == 'oak_fence_gate')
        self.assertEqual(y.gap, gates)                                          # the pair at x 9..10

    def test_no_lane(self):
        w = self.b.world
        ground = {w.get(x, -1, z).name for x in range(16) for z in range(32) if (x, z) not in set(self.b.yard.paths)}
        self.assertNotIn('gravel', ground)                                       # the Python stable has none
        self.assertEqual(w.get(0, -1, 0).name, 'grass_block')


if __name__ == '__main__':
    unittest.main()
