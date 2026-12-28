"""The stable (scenes/greymantle/stable/stable.mason.yaml): a 12 x 5 stone
range of three stalls open at the front on spruce posts, a hay loft under
a low slate gable, and its paddock, in the module's own frame (16 x 32),
y 0 the walking level; ward 1 stamps it on plots (0, 0) + (1, 0), mirrored
and turned a quarter turn.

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

from blockrender.mason import compile_file              # noqa: E402

RANGE = (2, 13, 23, 27)        # COUNT: the range x 2..13, z 23..27 (the module's back edge)
WALL_H = 4                     # COUNT: walls y 0..4
LOFT = 3                       # COUNT: the loft floor at y 3
RIDGE = 7                      # COUNT: the ridge row
POSTS = [4, 7, 10]             # COUNT: the spruce posts between the stalls
GATE = [(9, 2), (10, 2)]       # COUNT: the paddock gate pair on the front fence


class MasonStable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'stable', 'stable.mason.yaml'))

    def test_the_range(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), RANGE)
        self.assertEqual(x.top, WALL_H)
        self.assertEqual(x.storey_base(1) - 1, LOFT)
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 32))
        self.assertTrue(x.weathered)

    def test_the_open_front_on_spruce_posts(self):
        w, x = self.b.world, self.b.box
        self.assertEqual(x.open, ('front',))
        self.assertEqual([px for px in range(x.x0 + 1, x.x1)
                          if w.get(px, 0, x.z0) and w.get(px, 0, x.z0).name == 'spruce_log'], POSTS)
        self.assertEqual({w.get(px, 2, x.z0).name for px in range(x.x0 + 1, x.x1)}, {'spruce_log'})   # the lintel

    def test_the_stalls(self):
        w, x0, z0 = self.b.world, RANGE[0], RANGE[2]
        for sx in (3, 6, 9):                                   # a gate pair, hay and water in each stall
            self.assertEqual({w.get(x0 + sx + i, 0, z0).name for i in (0, 1)}, {'spruce_fence_gate'})
            self.assertEqual(w.get(x0 + sx, 0, z0 + 3).name, 'hay_block')
            self.assertEqual(w.get(x0 + sx + 1, 0, z0 + 3).name, 'water_cauldron')   # the game's filled cauldron
        self.assertEqual(w.get(x0 + 1, 0, z0 + 3).name, 'chest')   # the tack corner
        self.assertEqual(sum(blk.name == 'horse' for _, blk in w.items()), 5)

    def test_the_low_gable(self):
        r, w, x = self.b.roof, self.b.world, self.b.box
        self.assertEqual(r.ridge_y, RIDGE)
        self.assertEqual(w.get(x.x0 + 3, x.top, x.z0 - 1).name, 'deepslate_tile_stairs')   # the front eave
        self.assertEqual(w.get(x.x0, RIDGE, x.z0 + 2).name, 'deepslate_tiles')          # the ridge, full blocks

    def test_the_paddock(self):
        y, w = self.b.yard, self.b.world
        self.assertEqual(sorted(y.gap), GATE)
        self.assertEqual(y.fence_block, 'oak_fence')
        self.assertEqual(max(z for px, z in set(y.ring) | set(y.gap) if px == 2), RANGE[2] - 1)   # the west side, to the range
        self.assertEqual(w.get(RANGE[0] + 3, 0, RANGE[2] - 20).name, 'hay_block')        # the hay rack
        self.assertEqual(w.get(0, -1, 0).name, 'gravel')                                  # the ward's lane, front and left
        self.assertEqual(w.get(15, -1, 31).name, 'grass_block')                           # not at the right and back


if __name__ == '__main__':
    unittest.main()
