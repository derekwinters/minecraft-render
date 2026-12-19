"""Ward stone bridge world-grid checks: with grid off the build is the
approved one block for block (pinned digests, both spans, flat and stepped,
over water and dry); the short span on the grid has every post on a world x
divisible by POST_GRID, a lantern only on posts divisible by LIGHT_GRID, both
gateposts lit, and differs from the plain build only by the origin shift;
grid_origin puts the west gatepost on the asked x; the long span with the
current LONG_ARCHES is reported off the grid.

    python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_grid.py
"""
import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                   # noqa: E402

SHORT = (B.SHORT_SPAN,)

# sha256 (first 16 hex) of the approved builds, taken before the grid option existed
APPROVED = {
    (SHORT, 'flat', False): '6d0523cacd4447c1',
    (SHORT, 'flat', True): '50cac2e151be6a61',
    (SHORT, 'stepped', False): 'c7417f4e8c2f0edf',
    (SHORT, 'stepped', True): '96686b90cd58dbdd',
    ((9, 11, 9), 'flat', False): 'a34251e90a538f6d',
    ((9, 11, 9), 'flat', True): '818cc46d64db3efa',
    ((9, 11, 9), 'stepped', False): '81027fb39214d772',
    ((9, 11, 9), 'stepped', True): 'f52962812fd3b2c6',
}


def digest(w):
    h = hashlib.sha256()
    for p in sorted(w.blocks):
        b = w.blocks[p]
        h.update(repr((p, b.name, sorted(b.props.items()))).encode())
    return h.hexdigest()[:16]


def snapshot(w, dx=0):
    return {(x - dx, y, z): (b.name, tuple(sorted(b.props.items())))
            for (x, y, z), b in w.blocks.items()}


class GridOffIsApproved(unittest.TestCase):
    def test_pinned_digests(self):
        self.assertEqual(B.LONG_ARCHES, (9, 11, 9))
        for (arches, deck, dry), want in APPROVED.items():
            with self.subTest(arches=arches, deck=deck, dry=dry):
                w, info = B.build(arches, deck=deck, dry=dry)
                self.assertEqual(digest(w), want)
                self.assertTrue(all(p[4] for p in info['posts']), 'every post lit with grid off')


class ShortSpanOnGrid(unittest.TestCase):
    def test_posts_and_lanterns(self):
        for deck in ('flat', 'stepped'):
            for west in (0, 100, -40, 1230):
                with self.subTest(deck=deck, west=west):
                    origin = B.grid_origin(SHORT, west)
                    w, info = B.build(SHORT, origin=origin, grid=True, deck=deck)
                    posts = info['posts']
                    self.assertEqual(len(posts), 4)            # two gateposts per face
                    for x, z, rows, wx, lit in posts:
                        self.assertEqual(wx % B.POST_GRID, 0)
                        self.assertEqual(lit, wx % B.LIGHT_GRID == 0)
                        self.assertTrue(lit, 'both short-span gateposts are lit')
                        top = info['walk'][x] + rows
                        self.assertEqual(w.blocks[(wx, top, z)].name, 'lantern')
                    self.assertEqual(sorted({p[3] for p in posts}), [west, west + 20])
                    lanterns = [p for p, b in w.blocks.items() if b.name == 'lantern']
                    self.assertEqual(len(lanterns), 4)
                    for (lx, _, _) in lanterns:
                        self.assertEqual(lx % B.LIGHT_GRID, 0)

    def test_only_the_origin_shift(self):
        for deck in ('flat', 'stepped'):
            with self.subTest(deck=deck):
                origin = B.grid_origin(SHORT, 100)
                plain, _ = B.build(SHORT, deck=deck)
                grid, _ = B.build(SHORT, origin=origin, grid=True, deck=deck)
                self.assertEqual(snapshot(grid, origin[0]), snapshot(plain))

    def test_odd_five_west_is_on_grid_but_unlit(self):
        w, info = B.build(SHORT, origin=B.grid_origin(SHORT, 105), grid=True)
        self.assertTrue(all(p[3] % 5 == 0 and not p[4] for p in info['posts']))
        self.assertFalse(any(b.name == 'lantern' for b in w.blocks.values()))

    def test_off_grid_west_raises(self):
        with self.assertRaises(ValueError):
            B.build(SHORT, origin=B.grid_origin(SHORT, 103), grid=True)


class GridOrigin(unittest.TestCase):
    def test_math(self):
        for west in (0, 10, 100, 105, -30, 2000):
            for arches in (SHORT, B.LONG_ARCHES):
                with self.subTest(west=west, arches=arches):
                    o = B.grid_origin(arches, west)
                    self.assertEqual(o, (west + B.APPROACH, 0, 0))
                    self.assertEqual(B.post_world_xs(arches, o)[0], west)
        self.assertEqual(B.post_world_xs(SHORT, B.grid_origin(SHORT, 100)), [100, 120])
        self.assertEqual(B.post_columns(B.LONG_ARCHES), [-6, 10, 24, 40])

    def test_columns_match_build(self):
        for arches in (SHORT, B.LONG_ARCHES):
            _, info = B.build(arches)
            self.assertEqual(sorted({p[0] for p in info['posts']}), B.post_columns(arches))


class LongSpanOffGrid(unittest.TestCase):
    def test_raises(self):
        for west in (0, 100, 110):
            with self.subTest(west=west):
                with self.assertRaises(ValueError) as cm:
                    B.build(B.LONG_ARCHES, origin=B.grid_origin(B.LONG_ARCHES, west), grid=True)
                self.assertIn('off the 5-block world grid', str(cm.exception))
                self.assertIn(str(west + 16), str(cm.exception))


if __name__ == '__main__':
    unittest.main()
