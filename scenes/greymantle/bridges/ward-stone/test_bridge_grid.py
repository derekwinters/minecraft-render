"""Post grid checks on the approved ward stone bridge (USER: "posts on the bridge to align
on the divisible by 5 coordinates and the lights to be on posts divisible by 10"; "The
old bridge design was approved"):

- with grid off the bridge is block-for-block the approved build;
- with grid on, the only changes from the approved build are the posts (the gatepost
  stack, the lanterns) on 5-lines, nothing moves and the length is unchanged;
- every 5-line on the bridge has a post on both faces, posts only on 5-lines, the
  grid's lanterns only on 10-lines;
- at the bridge head the path's border marks and the bridge's posts share lines.
The rejected deepslate-posts parapet is checked as an option only.

    python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_grid.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')))

import bridge as B                    # noqa: E402
import bridge_grid as M               # noqa: E402
import post_grid as G                 # noqa: E402

Z0 = 18
CASES = [((B.SHORT_SPAN,), 106, 'flat'), ((B.SHORT_SPAN,), 101, 'flat'),
         (B.LONG_ARCHES, 106, 'flat'), (B.LONG_ARCHES, 93, 'stepped'),
         ((B.SHORT_SPAN,), -37, 'stepped'), (B.LONG_ARCHES, 100, 'flat')]


def lanterns(w):
    return {p for p, b in w.items() if b.name == 'lantern'}


def blocks(w):
    return {p: (b.name, tuple(sorted(b.props.items()))) for p, b in w.items()}


class GridOnApproved(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built = []
        for a, x0, d in CASES:
            w0, i0 = B.build(a, origin=(x0, 0, Z0), deck=d)
            w1, i1 = B.build(a, origin=(x0, 0, Z0), deck=d, grid=True)
            cls.built.append((a, x0, d, w0, i0, w1, i1))

    def test_default_is_approved(self):
        self.assertFalse(B.GRID)
        self.assertEqual(B.PARAPET, 'crenel')
        w, info = B.build((B.SHORT_SPAN,))
        self.assertEqual(info['grid_posts'], [])
        self.assertEqual(info['wing'], (-B.APPROACH, B.SHORT_SPAN + B.APPROACH - 1))
        w2, _ = B.build((B.SHORT_SPAN,), grid=False)
        self.assertEqual(blocks(w), blocks(w2))

    def test_same_length_and_gateposts(self):
        for a, x0, d, w0, i0, w1, i1 in self.built:
            self.assertEqual(i0['wing'], i1['wing'])
            self.assertEqual(i0['posts'], i1['posts'])          # gateposts and refuge posts

    def test_only_posts_change(self):
        """Every changed cell is on a 5-line in a parapet row (the face row, or a refuge
        bay's outer row), from the walking level up, and holds a gatepost block or its
        lantern; every approved lantern is still there."""
        allowed = set(G.GATEPOST) | {G.LIGHT}
        for a, x0, d, w0, i0, w1, i1 in self.built:
            b0, b1 = blocks(w0), blocks(w1)
            changed = {p for p in set(b0) | set(b1) if b0.get(p) != b1.get(p)}
            self.assertTrue(changed, (a, x0))
            for (x, y, z) in changed:
                self.assertEqual(x % 5, 0, (a, x0, d, x, y, z))
                lz = z - Z0
                self.assertIn(lz, (-1, 0, B.DECK_W - 1, B.DECK_W), (a, x0, d, x, y, z))
                self.assertGreaterEqual(y, i1['walk'][x - x0])
                if (x, y, z) in b1:
                    self.assertIn(b1[(x, y, z)][0], allowed, (x, y, z))
            self.assertTrue(lanterns(w0) <= lanterns(w1))

    def test_every_five_line_has_two_posts(self):
        for a, x0, d, w0, i0, w1, i1 in self.built:
            xa, xb = i1['wing']
            lines = [x for x in range(xa, xb + 1) if (x + x0) % 5 == 0]
            got = sorted(p[0] for p in i1['grid_posts'])
            self.assertEqual(got, sorted(lines * 2), (a, x0, d))
            for (x, z, y, lit) in i1['grid_posts']:
                self.assertEqual((x + x0) % 5, 0)

    def test_posts_are_the_gatepost(self):
        for a, x0, d, w0, i0, w1, i1 in self.built:
            pm = {(p0 + p1) // 2 for p0, p1 in i1['piers']}
            for (x, z, y, lit) in i1['grid_posts']:
                if x in pm:
                    continue                     # the approved refuge post stands there
                wx, wz = x + x0, z + Z0
                got = [w1.get(wx, y + dy, wz).name for dy in range(G.GATEPOST_H)]
                self.assertEqual(got, list(G.GATEPOST), (a, x0, wx, wz))
                top = w1.get(wx, y + G.GATEPOST_H, wz)
                self.assertEqual(top is not None and top.name, G.LIGHT if lit else False)

    def test_grid_lanterns_only_on_tens(self):
        """The lanterns the grid adds are all on x ending in 0, one face per line by the
        tens digit; every 10-line on the bridge has at least one lantern."""
        for a, x0, d, w0, i0, w1, i1 in self.built:
            added = lanterns(w1) - lanterns(w0)
            for (x, y, z) in added:
                self.assertEqual(x % 10, 0, (a, x0, x))
                side = -1 if z - Z0 <= 0 else 1
                self.assertEqual(G.light_side(x), side, (x, z))
            xa, xb = i1['wing']
            lit = {x for (x, y, z) in lanterns(w1)}
            for x in range(xa + x0, xb + x0 + 1):
                if x % 10 == 0:
                    self.assertIn(x, lit, (a, x0, x))

    def test_both_lights_option(self):
        w, info = B.build((B.SHORT_SPAN,), origin=(106, 0, Z0), grid=True, grid_lights='both')
        self.assertEqual(sorted(lanterns(w)), sorted(
            (x, B.DECK_TOP + B.END_POST_H, z) for x in (100, 110, 120) for z in (Z0, Z0 + 4)))

    def test_placement_rule(self):
        x0 = B.grid_origin((B.SHORT_SPAN,), 100)
        self.assertEqual(x0, 106)
        _, info = B.build((B.SHORT_SPAN,), origin=(x0, 0, Z0), grid=True)
        xa, xb = (x + x0 for x in info['wing'])
        self.assertEqual((xa % 10, xb % 10, xb - xa + 1), (0, 0, 21))
        x0 = B.grid_origin(B.LONG_ARCHES, 100)
        self.assertEqual(x0, 106)
        _, info = B.build(B.LONG_ARCHES, origin=(x0, 0, Z0), grid=True)
        xa, xb = (x + x0 for x in info['wing'])
        self.assertEqual((xa, xb, xb - xa + 1), (100, 146, 47))   # one end off the grid
        x0 = B.grid_origin(B.LONG_ARCHES, 100, end='east')
        self.assertEqual((x0 + info['wing'][1]) % 10, 0)

    def test_scene_placement(self):
        self.assertEqual(M.BRIDGE_X0, 106)
        self.assertEqual(M.LONG_X0, 106)

    def test_exports_vanilla(self):
        from blockrender.states import Mapper
        for a, x0, d, w0, i0, w1, i1 in self.built[:3]:
            m = Mapper(w1)
            for pos, b in w1.items():
                self.assertIsNotNone(m.state(pos), (pos, b.name))
            self.assertFalse(m.unmapped)


class DeepslateOption(unittest.TestCase):
    """The rejected post-and-wall parapet, kept as an option: posts on the 5s, lanterns
    on the 10s, its deck run-on confined to it."""

    def test_option(self):
        for a, x0 in (((B.SHORT_SPAN,), 101), (B.LONG_ARCHES, 106)):
            w, info = B.build(a, origin=(x0, 0, Z0), parapet='deepslate_posts')
            xa, xb = info['wing']
            self.assertEqual(((xa + x0) % 5, (xb + x0) % 5), (0, 0))
            for (x, z, y, lit) in info['grid_posts']:
                self.assertEqual((x + x0) % 5, 0)
                self.assertEqual(w.get(x + x0, y, z + Z0).name, G.DEEPSLATE_POST)
            for (x, y, z) in lanterns(w):
                self.assertEqual(x % 10, 0)

    def test_grid_needs_crenel(self):
        with self.assertRaises(ValueError):
            B.build((B.SHORT_SPAN,), parapet='deepslate_posts', grid=True)
        with self.assertRaises(ValueError):
            B.build((B.SHORT_SPAN,), parapet='posts')


class BridgeHead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.binfo, cls.pinfo, cls.lay = M.build_head()

    def test_approved_bridge(self):
        self.assertEqual(self.binfo['style'], 'crenel')
        self.assertTrue(self.binfo['grid'])
        xa, xb = (x + self.binfo['gx'] for x in self.binfo['wing'])
        self.assertEqual((xa, xb), (100, 120))

    def test_lanterns_on_tens(self):
        ls = lanterns(self.w)
        self.assertGreaterEqual(len(ls), 8)
        for (x, y, z) in ls:
            self.assertEqual(x % 10, 0, (x, y, z))

    def test_marks_and_posts_share_lines(self):
        gx = self.binfo['gx']
        posts = {p[0] + gx for p in self.binfo['grid_posts']}
        straight = {x for (x, z) in self.pinfo['marks'] if z != M.PATH_ZC and x >= M.WEST_BEND}
        self.assertTrue(all(x % 5 == 0 for x in posts | straight))
        want = [x for x in range(M.WEST_BEND, M.EAST_END + 1, 5) if x not in posts]
        self.assertEqual(sorted(straight), want)
        # the path's border rows meet the bridge's kerb rows, in the kerb's block
        for x in (self.binfo['wing'][0] + gx - 1, self.binfo['wing'][1] + gx + 1):
            for z in (M.PATH_ZC - 1, M.PATH_ZC + 1):
                self.assertIn(self.w.get(x, B.DECK_TOP - 1, z).name, (G.BORDER, G.MARK))
                self.assertEqual(self.w.get(x + (1 if x < gx else -1), B.DECK_TOP - 1, z).name,
                                 'polished_andesite')

    def test_path_posts_are_the_gatepost(self):
        for (x, z) in self.pinfo['posts']:
            h = M.head_height(x, z)
            got = [self.w.get(x, h + dy, z).name for dy in range(G.GATEPOST_H + 1)]
            self.assertEqual(got, list(G.GATEPOST) + [G.LIGHT])

    def test_nothing_raised_beside_path(self):
        for (x, z) in self.lay.curb_cells() - self.pinfo['posts']:
            h = M.head_height(x, z)
            for y in range(h, h + 4):
                self.assertIsNone(self.w.get(x, y, z), (x, y, z))

    def test_exports_vanilla(self):
        from blockrender.states import Mapper
        m = Mapper(self.w)
        for pos, b in self.w.items():
            self.assertIsNotNone(m.state(pos), (pos, b.name))
        self.assertFalse(m.unmapped)


if __name__ == '__main__':
    unittest.main()
