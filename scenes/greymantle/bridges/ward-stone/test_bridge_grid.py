"""Ward stone bridge world-grid checks: with grid off the build is the
approved one block for block (pinned digests, both spans, flat and stepped,
over water and dry, no surface posts); the short span on the grid keeps its
gateposts (both lit), has a surface post on both faces at every world x
divisible by POST_GRID between them, lanterns exactly on multiples of
LIGHT_GRID, and differs from the plain build (after the origin shift) only in
the surface-post columns of the parapet line;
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


def lanterns(w):
    return sorted(p for p, b in w.blocks.items() if b.name == 'lantern')


class ShortSpanOnGrid(unittest.TestCase):
    WESTS = (0, 100, -40, 1230)

    def test_gateposts_unchanged(self):
        for deck in ('flat', 'stepped'):
            for west in self.WESTS:
                with self.subTest(deck=deck, west=west):
                    origin = B.grid_origin(SHORT, west)
                    w, info = B.build(SHORT, origin=origin, grid=True, deck=deck)
                    posts = info['posts']
                    self.assertEqual(len(posts), 4)            # two gateposts per face
                    self.assertEqual(sorted({p[3] for p in posts}), [west, west + 20])
                    for x, z, rows, wx, lit in posts:
                        self.assertTrue(lit, 'both short-span gateposts are lit')
                        top = info['walk'][x] + rows
                        self.assertEqual(w.blocks[(wx, top, z)].name, 'lantern')

    def test_surface_posts_on_every_five(self):
        for deck in ('flat', 'stepped'):
            for west in self.WESTS:
                with self.subTest(deck=deck, west=west):
                    origin = B.grid_origin(SHORT, west)
                    w, info = B.build(SHORT, origin=origin, grid=True, deck=deck)
                    sp = info['surface_posts']
                    want = [west + 5, west + 10, west + 15]
                    for z in (0, B.DECK_W - 1):
                        self.assertEqual(sorted(p[3] for p in sp if p[1] == z), want)
                    self.assertEqual(len(sp), 6)
                    self.assertEqual([p[0] for p in sp[::2]],
                                     B.surface_post_columns(SHORT, origin))
                    for x, z, rows, wx, lit in sp:
                        self.assertEqual(rows, B.SURFACE_POST_H)
                        self.assertEqual(lit, wx % B.LIGHT_GRID == 0)
                        y = info['walk'][x]
                        col = [w.blocks[(wx, y + k, z)].name for k in range(rows)]
                        self.assertEqual(col, [B.roles()[1](r) for r in
                                               ['base'] + ['wall'] * (rows - 2) + ['accent_a']])
                        top = w.blocks.get((wx, y + rows, z))
                        if lit:
                            self.assertEqual(top.name, 'lantern')
                        else:
                            self.assertIsNone(top)

    def test_lanterns_only_on_tens(self):
        for deck in ('flat', 'stepped'):
            for west in self.WESTS:
                with self.subTest(deck=deck, west=west):
                    w, info = B.build(SHORT, origin=B.grid_origin(SHORT, west), grid=True,
                                      deck=deck)
                    got = lanterns(w)
                    self.assertEqual(sorted({p[0] for p in got}), [west, west + 10, west + 20])
                    self.assertEqual(sorted({p[2] for p in got}), [0, B.DECK_W - 1])
                    self.assertEqual(len(got), 6)

    def test_changes_only_in_surface_post_columns(self):
        for deck in ('flat', 'stepped'):
            for west in self.WESTS:
                with self.subTest(deck=deck, west=west):
                    origin = B.grid_origin(SHORT, west)
                    plain, pinfo = B.build(SHORT, deck=deck)
                    grid, info = B.build(SHORT, origin=origin, grid=True, deck=deck)
                    a, b = snapshot(plain), snapshot(grid, origin[0])
                    changed = {p for p in set(a) | set(b) if a.get(p) != b.get(p)}
                    self.assertTrue(changed)
                    cols = {p[0] for p in info['surface_posts']}
                    for (x, y, z) in changed:
                        self.assertIn(x, cols)
                        self.assertIn(z, (0, B.DECK_W - 1))
                        self.assertGreaterEqual(y, info['walk'][x])
                        self.assertLessEqual(y, info['walk'][x] + B.SURFACE_POST_H)
                    for k in ('span', 'spans', 'wing', 'walk', 'profiles', 'rises'):
                        self.assertEqual(info[k], pinfo[k], k)
                    self.assertEqual([p[:3] for p in info['posts']],
                                     [p[:3] for p in pinfo['posts']])
                    self.assertEqual(pinfo['surface_posts'], [])

    def test_odd_five_west_unlit_gateposts(self):
        w, info = B.build(SHORT, origin=B.grid_origin(SHORT, 105), grid=True)
        self.assertTrue(all(p[3] % 5 == 0 and not p[4] for p in info['posts']))
        self.assertEqual(sorted({p[3] for p in info['surface_posts']}), [110, 115, 120])
        self.assertEqual(sorted({p[0] for p in lanterns(w)}), [110, 120])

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
    def test_refuge_surface_posts_ready(self):
        """build() refuses the long span, but the surface-post code already handles
        it: a 5-line over a pier refuge puts the post on the refuge's outer line."""
        from blockrender import World
        from castlekit import Canvas
        origin = B.grid_origin(B.LONG_ARCHES, 100)
        c = Canvas(World(), origin=origin, roles=B.roles()[1])
        info = B.build_bridge(c, B.LONG_ARCHES, light_grid=B.LIGHT_GRID, post_grid=B.POST_GRID)
        refuge = {x for (p0, p1) in info['piers'] for x in range(p0, p1 + 1)}
        sp = info['surface_posts']
        self.assertEqual(sorted({p[3] for p in sp}), list(range(105, 146, 5)))
        for x, z, rows, wx, lit in sp:
            want = (-1, B.DECK_W) if x in refuge else (0, B.DECK_W - 1)
            self.assertIn(z, want)
        self.assertEqual(sorted({p[3] for p in sp if p[0] in refuge}), [115, 130])

    def test_raises(self):
        for west in (0, 100, 110):
            with self.subTest(west=west):
                with self.assertRaises(ValueError) as cm:
                    B.build(B.LONG_ARCHES, origin=B.grid_origin(B.LONG_ARCHES, west), grid=True)
                self.assertIn('off the 5-block world grid', str(cm.exception))
                self.assertIn(str(west + 16), str(cm.exception))


if __name__ == '__main__':
    unittest.main()
