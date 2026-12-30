"""Tests for Mason's rail on a wall run's parapet, with block and lantern
posts (blockrender/mason/wallrun.py, `walk: parapet, rail on the parapet,
posts every 5, lantern posts every 10, starting 2 from the left`): step 110.

    python -m pytest -q tests/test_mason_wall_rail.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
PLAIN = lambda b: b.name.removeprefix('cracked_').removeprefix('mossy_')   # noqa: E731


class Step110WallRail(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step110_wall_rail_and_lantern_posts.mason.yaml'))
        self.x, self.w, self.k = self.b.box, self.b.world, self.b.walk

    def test_as_read(self):
        k = self.k
        self.assertEqual((k.top_rail, k.posts, k.lanterns, k.start, k.crenellated), ('wall', 5, 10, 2, False))

    def test_the_rail_and_its_posts(self):
        x, w = self.x, self.w
        z, y = x.z0 - 1, x.height + 1                   # on the corbelled parapet's top
        towers = {c for tb, _ in self.b.towers for c in range(tb.x0, tb.x1 + 1)}
        for cx in range(x.x0, x.x1 + 1):
            if cx in towers:
                continue
            along = cx - x.x0 - 2
            got = [PLAIN(w.get(cx, y + d, z)) if w.get(cx, y + d, z) else None for d in range(4)]
            if along % 10 == 0:
                self.assertEqual(got, ['stone_bricks', 'stone_brick_wall', 'stone_brick_wall', 'lantern'], cx)
            elif along % 5 == 0:
                self.assertEqual(got, ['stone_bricks', None, None, None], cx)
            else:
                self.assertEqual(got, ['stone_brick_wall', None, None, None], cx)

    def test_the_towers_decks_stone(self):
        tb = self.b.towers[0][0]
        self.assertEqual(PLAIN(self.w.get(tb.x0 + 2, tb.top, tb.z0 + 2)), 'stone_bricks')


class RailWording(unittest.TestCase):
    RUN = 'site: 2x1 chunks\nwall run: 24 long, 4 thick, 6 tall\nwalk: '

    def test_spellings(self):
        k = compile_text(self.RUN + 'parapet, spruce fence rail on the parapet').walk
        self.assertEqual(k.top_rail, 'spruce_fence')
        k = compile_text(self.RUN + 'parapet, a rail along the parapet, lantern posts every 8').walk
        self.assertEqual((k.top_rail, k.lanterns), ('wall', 8))

    def test_mistakes(self):
        for rest, says in (('crenellated, rail on the parapet', 'in place of merlons'),
                           ('rail on the parapet', 'stands on the parapet'),
                           ('parapet, posts every 5', 'the rail on the parapet'),
                           ('parapet, rail on the parapet, posts every 1', 'at least 2'),
                           ('parapet, rail on the parapet, starting 2 from the left', 'is for posts')):
            with self.assertRaises(MasonError, msg=rest) as e:
                compile_text(self.RUN + rest)
            self.assertIn(says, str(e.exception))


if __name__ == '__main__':
    unittest.main()
