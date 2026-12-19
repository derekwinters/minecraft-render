"""Matched parapet checks (USER: "posts on the bridge to align on the divisible by 5
coordinates and the lights to be on posts divisible by 10"): every post on a world x
ending in 0 or 5 and every such line has a post on both faces; lanterns only on x ending
in 0; both deck ends on a 5-line; the crenellated default is unchanged; and at the
bridge head the path's border marks and the bridge's posts share the same lines.

    python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_matched.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')))

import bridge as B                    # noqa: E402
import bridge_matched as M            # noqa: E402
import post_grid as G                 # noqa: E402

CASES = [((B.SHORT_SPAN,), 106, 'flat'), ((B.SHORT_SPAN,), 101, 'flat'),
         (B.LONG_ARCHES, 106, 'flat'), (B.LONG_ARCHES, 93, 'stepped'),
         ((B.SHORT_SPAN,), -37, 'stepped')]


def lanterns(w):
    return [p for p, b in w.items() if b.name == 'lantern']


class MatchedParapet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built = [(a, x0, d, *B.build(a, origin=(x0, 0, 18), deck=d, parapet='posts'))
                     for a, x0, d in CASES]

    def test_posts_on_fives(self):
        for a, x0, d, w, info in self.built:
            for (x, z, y, lit) in info['grid_posts']:
                wx = x + x0
                self.assertEqual(wx % 5, 0, (a, x0, d, wx))
                self.assertEqual(w.get(wx, y, z + 18).name, G.POST)
                top = w.get(wx, y + G.POST_H, z + 18).name
                self.assertEqual(top, G.LIGHT_SEAT if lit else G.CAP)

    def test_every_five_line_has_two_posts(self):
        for a, x0, d, w, info in self.built:
            xa, xb = info['wing']
            self.assertEqual((xa + x0) % 5, 0)
            self.assertEqual((xb + x0) % 5, 0)
            self.assertLessEqual(-B.APPROACH - xa, 4)
            lines = [x for x in range(xa, xb + 1) if (x + x0) % 5 == 0]
            got = sorted(p[0] for p in info['grid_posts'])
            self.assertEqual(got, sorted(lines * 2), (a, x0, d))

    def test_lanterns_only_on_tens(self):
        for a, x0, d, w, info in self.built:
            ls = lanterns(w)
            self.assertEqual(len(ls), sum(p[3] for p in info['grid_posts']))
            for (x, y, z) in ls:
                self.assertEqual(x % 10, 0, (a, x0, d, x))
            xa, xb = info['wing']
            for (x, z, y, lit) in info['grid_posts']:
                wx = x + x0
                if wx % 10:
                    self.assertFalse(lit)
                elif x in (xa, xb):
                    self.assertTrue(lit)                 # a bridge end on a 10-line: both
                else:                                    # one side, by the tens digit
                    side = -1 if z <= 0 else 1
                    self.assertEqual(lit, G.light_side(wx) == side, (wx, z))

    def test_every_ten_line_lit(self):
        for a, x0, d, w, info in self.built:
            xa, xb = info['wing']
            lit = {p[0] + x0 for p in info['grid_posts'] if p[3]}
            tens = {x + x0 for x in range(xa, xb + 1) if (x + x0) % 10 == 0}
            self.assertEqual(lit, tens)

    def test_default_unchanged(self):
        w, info = B.build((B.SHORT_SPAN,))
        self.assertEqual(info['style'], 'crenel')
        self.assertEqual(info['grid_posts'], [])
        self.assertEqual(info['wing'], (-B.APPROACH, B.SHORT_SPAN + B.APPROACH - 1))


class BridgeHead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.binfo, cls.pinfo, cls.lay = M.build_head()

    def test_lanterns_on_tens(self):
        ls = lanterns(self.w)
        self.assertGreaterEqual(len(ls), 10)
        for (x, y, z) in ls:
            self.assertEqual(x % 10, 0, (x, y, z))

    def test_marks_and_posts_share_lines(self):
        gx = self.binfo['gx']
        posts = {p[0] + gx for p in self.binfo['grid_posts']}
        straight = {x for (x, z) in self.pinfo['marks'] if z != M.PATH_ZC and x >= M.WEST_BEND}
        self.assertTrue(all(x % 5 == 0 for x in posts | straight))
        # off the bridge, a mark on every 5-line of the straight path, and none elsewhere
        want = [x for x in range(M.WEST_BEND, M.EAST_END + 1, 5) if x not in posts]
        self.assertEqual(sorted(straight), want)
        # the path's border rows are the bridge's kerb rows, in the kerb's block
        for x in (self.binfo['wing'][0] + gx - 1, self.binfo['wing'][1] + gx + 1):
            for z in (M.PATH_ZC - 1, M.PATH_ZC + 1):
                self.assertIn(self.w.get(x, B.DECK_TOP - 1, z).name, (G.BORDER, G.MARK))
                self.assertEqual(self.w.get(x + (1 if x < gx else -1), B.DECK_TOP - 1, z).name,
                                 'polished_andesite')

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
