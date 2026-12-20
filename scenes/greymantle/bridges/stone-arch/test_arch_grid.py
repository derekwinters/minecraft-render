"""Stone arch bridge world-grid checks.

Grid off: every arch / span / parapet / stepped / dry build is the approved
one block for block (digests taken before the grid option existed). Grid on
(chosen pointed arches, fence parapet; short and long; flat and stepped;
several west_x, all ending in 0): the west bank-end post is on west_x; a
post on both faces at every world x ending in 0 between the bank-end posts
and nowhere else (just the rail on the 5s); every grid post is lit; each
LIT_POSTS style builds its body, top piece and lantern; a bad lit_post is
rejected; every block outside the parapet rows is the grid-off build moved
by the offset. Fence materials: each FENCE_MATERIALS block builds the rail
and 2-high wall posts (lanterns on the 0s); a bad name, or a non-default
material without the grid, is rejected; the default is unchanged.

    python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_grid.py
"""
import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                 # noqa: E402

# sha256 (first 16 hex) of the approved builds, taken before the grid option existed:
# (arch, span, parapet, stepped, dry)
APPROVED = {
    ('round', 'short', 'fence', False, False): '1c129ec2a3c5fbc7',
    ('round', 'short', 'fence', False, True): '7d20ed91f41b3006',
    ('round', 'short', 'fence', True, False): 'ac337906a12df8d1',
    ('round', 'short', 'fence', True, True): '89be60f6250993da',
    ('round', 'short', 'posts', False, False): '8a38188722d3e269',
    ('round', 'short', 'posts', False, True): '3c00c52613f2d429',
    ('round', 'short', 'posts', True, False): '4cafd3121b7969fb',
    ('round', 'short', 'posts', True, True): 'e89dea5fbbc4c448',
    ('round', 'short', 'solid', False, False): '13508c48930de835',
    ('round', 'short', 'solid', False, True): 'f208a27d3d5b73d8',
    ('round', 'short', 'solid', True, False): 'e45d72d567f4c2fe',
    ('round', 'short', 'solid', True, True): '0d0bef491bd5b25f',
    ('round', 'long', 'fence', False, False): '96497a87dd7bccbd',
    ('round', 'long', 'fence', False, True): '6b36d9bd2ed552ec',
    ('round', 'long', 'fence', True, False): '0e295c4445903969',
    ('round', 'long', 'fence', True, True): '2723a4e98eabd32f',
    ('round', 'long', 'posts', False, False): 'e262961302d6a3ed',
    ('round', 'long', 'posts', False, True): '3e8f232fe56ff672',
    ('round', 'long', 'posts', True, False): '2da096fba3d52583',
    ('round', 'long', 'posts', True, True): '2dc457f3a226d599',
    ('round', 'long', 'solid', False, False): 'c30616440a1e6380',
    ('round', 'long', 'solid', False, True): 'a96c59e9b42ad6fa',
    ('round', 'long', 'solid', True, False): '87cd7456991cbdf0',
    ('round', 'long', 'solid', True, True): '18d6cb39b5ecd1a8',
    ('segmental', 'short', 'fence', False, False): '0c29785e3e06e8bf',
    ('segmental', 'short', 'fence', False, True): '00139c70285e4067',
    ('segmental', 'short', 'fence', True, False): '96153995a7781703',
    ('segmental', 'short', 'fence', True, True): 'f87155e1bdbbe0b3',
    ('segmental', 'short', 'posts', False, False): '0dcdefa4f7337903',
    ('segmental', 'short', 'posts', False, True): '9f81e094369dff65',
    ('segmental', 'short', 'posts', True, False): '2fca732ca14975f3',
    ('segmental', 'short', 'posts', True, True): 'a8703deb8d073b48',
    ('segmental', 'short', 'solid', False, False): 'eab899c3a6d7b154',
    ('segmental', 'short', 'solid', False, True): '6bf49b8c8e163efd',
    ('segmental', 'short', 'solid', True, False): '81341becbd33e206',
    ('segmental', 'short', 'solid', True, True): '8cb4485b9d19d420',
    ('segmental', 'long', 'fence', False, False): '94a434c1a56ba5e1',
    ('segmental', 'long', 'fence', False, True): 'f3e81db67e610e01',
    ('segmental', 'long', 'fence', True, False): 'de31f22bdf3d3721',
    ('segmental', 'long', 'fence', True, True): '19fbbbece563e830',
    ('segmental', 'long', 'posts', False, False): 'ad569fa9eb9243e3',
    ('segmental', 'long', 'posts', False, True): 'bc0640c05be8213c',
    ('segmental', 'long', 'posts', True, False): '8571771db7b516e8',
    ('segmental', 'long', 'posts', True, True): 'f32c841eebfe30c6',
    ('segmental', 'long', 'solid', False, False): '9217460a7cd47c04',
    ('segmental', 'long', 'solid', False, True): '3ec97a51f7a91269',
    ('segmental', 'long', 'solid', True, False): 'a6a994671fbeb763',
    ('segmental', 'long', 'solid', True, True): 'fc0715dbfee759bf',
    ('pointed', 'short', 'fence', False, False): '3c0f4725d0d2d419',
    ('pointed', 'short', 'fence', False, True): 'e307bddb3e25708a',
    ('pointed', 'short', 'fence', True, False): 'd9f578938a79edf9',
    ('pointed', 'short', 'fence', True, True): '16c82a4cf9d43e3f',
    ('pointed', 'short', 'posts', False, False): 'f8f1568cc6e99081',
    ('pointed', 'short', 'posts', False, True): 'f5b00bf255d36715',
    ('pointed', 'short', 'posts', True, False): '80c9e7c363921cf4',
    ('pointed', 'short', 'posts', True, True): 'a568ac330a99475e',
    ('pointed', 'short', 'solid', False, False): '496b2ca4ddb5886d',
    ('pointed', 'short', 'solid', False, True): '4211118e13809156',
    ('pointed', 'short', 'solid', True, False): '43e2062ca5e3beef',
    ('pointed', 'short', 'solid', True, True): '6f3c8beab0899481',
    ('pointed', 'long', 'fence', False, False): '53d658bbb2bf380f',
    ('pointed', 'long', 'fence', False, True): '1258b7e2636eaf9d',
    ('pointed', 'long', 'fence', True, False): '97217df3cb35d700',
    ('pointed', 'long', 'fence', True, True): 'fbc946b8704925ec',
    ('pointed', 'long', 'posts', False, False): '74ebf945a68d02fa',
    ('pointed', 'long', 'posts', False, True): '496870461c353f4c',
    ('pointed', 'long', 'posts', True, False): 'ed18eadcfef5460f',
    ('pointed', 'long', 'posts', True, True): '41210cddc8f8503f',
    ('pointed', 'long', 'solid', False, False): '4a8ddd8a3ec4a033',
    ('pointed', 'long', 'solid', False, True): '17a64f38e5d7a610',
    ('pointed', 'long', 'solid', True, False): '8928e5ed3fa289f6',
    ('pointed', 'long', 'solid', True, True): 'd03b456994d07d0d',
    ('lintel', 'short', 'fence', False, False): '8ef713b2fcaa6dfc',
    ('lintel', 'short', 'fence', False, True): 'a844f485c76c907c',
    ('lintel', 'short', 'fence', True, False): 'ab141dc2555b89b8',
    ('lintel', 'short', 'fence', True, True): '5c09441cd8b9438c',
    ('lintel', 'short', 'posts', False, False): '751de07f9317e270',
    ('lintel', 'short', 'posts', False, True): '2e8eaa63e6f9c798',
    ('lintel', 'short', 'posts', True, False): '1689c32f5dad6361',
    ('lintel', 'short', 'posts', True, True): '76e0fe72c1f2f6e4',
    ('lintel', 'short', 'solid', False, False): 'dbd3adedcb6ad5c2',
    ('lintel', 'short', 'solid', False, True): 'e5990b5f61e72064',
    ('lintel', 'short', 'solid', True, False): '4c31102809f9ab8e',
    ('lintel', 'short', 'solid', True, True): '5cf8fc91b92043ad',
    ('lintel', 'long', 'fence', False, False): '3c9ec782aed0714a',
    ('lintel', 'long', 'fence', False, True): '20becfe4908e8690',
    ('lintel', 'long', 'fence', True, False): 'd027b8be94d0ee7e',
    ('lintel', 'long', 'fence', True, True): '1f4d34df008a879b',
    ('lintel', 'long', 'posts', False, False): '5955fc25ee81e0f3',
    ('lintel', 'long', 'posts', False, True): '07ec5b5502b51096',
    ('lintel', 'long', 'posts', True, False): 'deb683b27f630931',
    ('lintel', 'long', 'posts', True, True): '1b44a27e7115b764',
    ('lintel', 'long', 'solid', False, False): 'ec6fd9dda22c814c',
    ('lintel', 'long', 'solid', False, True): 'b6e733175fe17742',
    ('lintel', 'long', 'solid', True, False): '3a5fad98c069d765',
    ('lintel', 'long', 'solid', True, True): '312541dc961e4d39',
}

WESTS = (100, 0, -40, 1230, 20, -10)
SPANS = {'short': K.short(), 'long': K.long()}
W = K.DECK_W


def digest(w):
    h = hashlib.sha256()
    for p in sorted(w.blocks):
        b = w.blocks[p]
        h.update(repr((p, b.name, sorted(b.props.items()))).encode())
    return h.hexdigest()[:16]


def parapet_cell(info, x, y, z):
    """Local cell in the parapet rows: a face row, at or above the walk."""
    return z in (0, W - 1) and x in info['walk'] and y >= info['walk'][x]


class GridOffIsApproved(unittest.TestCase):
    def test_pinned_digests(self):
        self.assertEqual(len(APPROVED), 96)
        for (arch, span, pp, stepped, dry), want in APPROVED.items():
            with self.subTest(arch=arch, span=span, parapet=pp, stepped=stepped, dry=dry):
                ops = K.short(arch) if span == 'short' else K.long(arch)
                w, info = K.build(ops, arch=arch, parapet=pp, stepped=stepped, dry=dry)
                self.assertEqual(digest(w), want)
                self.assertEqual(info['grid_posts'], [])

    def test_grid_needs_the_fence(self):
        for pp in ('posts', 'solid'):
            with self.assertRaises(ValueError):
                K.build(K.short(), parapet=pp, grid=True)
        for bad in (103, 105, 95):                       # the west post must be on a 0
            with self.assertRaises(ValueError):
                K.grid_origin(K.short(), west_x=bad)


class FenceOnGrid(unittest.TestCase):
    def cases(self):
        for span, ops in SPANS.items():
            for stepped in (False, True):
                for west in WESTS:
                    yield span, ops, stepped, west

    def test_posts_and_lanterns(self):
        self.assertEqual(K.POST_GRID, 10)
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west)
                self.assertEqual(info['lit_post'], K.LIT_POST)
                self.check_posts(w, info, K.LIT_POST, west)

    def test_world_x_of_the_posts(self):
        """West bank-end post on 100: posts only on the 0s."""
        for ops, want in ((K.short(), [110, 120]), (K.long(), [110, 120, 130, 140, 150, 160])):
            w, info = K.build(ops, grid=True, west_x=100)
            self.assertEqual([wx for _, wx, _ in info['grid_posts']], want)
            self.assertTrue(all(lit for _, _, lit in info['grid_posts']))

    def test_every_lit_post_style(self):
        self.assertEqual(sorted(K.LIT_POSTS),
                         ['diorite_block', 'diorite_wall', 'stone', 'stone_diorite_top'])
        self.assertEqual(K.LIT_POST, 'stone')
        for name in K.LIT_POSTS:
            for span, ops in SPANS.items():
                for stepped in (False, True):
                    with self.subTest(style=name, span=span, stepped=stepped):
                        w, info = K.build(ops, stepped=stepped, grid=True, lit_post=name)
                        self.assertEqual(info['lit_post'], name)
                        self.check_posts(w, info, name, K.GRID_WEST_X)

    def test_bad_lit_post(self):
        for bad in ('polished_diorite', 'diorite', '', None):
            with self.assertRaises(ValueError):
                K.build(K.short(), grid=True, lit_post=bad)

    def check_posts(self, w, info, style, west):
        """Posts, lanterns and the lit-post stack of one grid build."""
        body, top = K.LIT_POSTS[style]
        ox, xa, xb = info['ox'], info['xa'], info['xb']
        self.assertEqual(xa + ox, west)
        self.assertEqual(xb + ox, west + info['length'] - 1)
        want = [x for x in range(xa + 1, xb) if (x + ox) % 10 == 0]
        self.assertEqual([p[0] for p in info['grid_posts']], want)
        for x, wx, lit in info['grid_posts']:
            self.assertEqual(wx, x + ox)
            self.assertTrue(lit)
        para = {x: max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])
                for x in range(xa + 1, xb)}
        for z in (0, W - 1):
            for x in range(xa + 1, xb):
                y, wx = para[x], x + ox
                here = w.blocks[(wx, y, z)].name
                above = w.get(wx, y + 1, z)
                if wx % 10:                              # the 5s and between: rail only
                    self.assertEqual(here, K.PALETTE['rail'])
                    self.assertIsNone(above)
                else:                                    # post: body, top piece, lantern
                    if body == 'stone_bricks':
                        self.assertIn(here, dict(K.WEATHER))
                    else:
                        self.assertEqual(here, body)
                    self.assertEqual(above.name, top)
                    self.assertEqual(w.blocks[(wx, y + 2, z)].name, K.PALETTE['light'])
                    self.assertIsNone(w.get(wx, y + 3, z))
        lanterns = sorted((x, z) for (x, y, z), b in w.blocks.items()
                          if b.name == K.PALETTE['light'])
        post_x = [wx for _, wx, _ in info['grid_posts']]
        want = sorted((x, z) for x in [xa + ox, xb + ox] + post_x for z in (0, W - 1))
        self.assertEqual(lanterns, want)

    def test_only_the_parapet_changes(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w0, i0 = K.build(ops, stepped=stepped)
                w1, i1 = K.build(ops, stepped=stepped, grid=True, west_x=west)
                ox = i1['ox']
                a = {p: b for p, b in w0.blocks.items() if not parapet_cell(i0, *p)}
                b = {(x - ox, y, z): v for (x, y, z), v in w1.blocks.items()
                     if not parapet_cell(i1, x - ox, y, z)}
                self.assertEqual(a.keys(), b.keys())
                for p in a:
                    self.assertEqual((a[p].name, a[p].props), (b[p].name, b[p].props), p)
                for z in (0, W - 1):                             # bank-end posts as approved
                    for x in (i0['xa'], i0['xb']):
                        for y in range(i0['walk'][x], i0['walk'][x] + K.END_POST_H + 1):
                            self.assertEqual(w0.blocks[(x, y, z)].name,
                                             w1.blocks[(x + ox, y, z)].name)


class FenceMaterials(unittest.TestCase):
    def test_table(self):
        self.assertEqual(K.FENCE_MATERIAL, 'stone_brick')
        self.assertEqual(K.FENCE_MATERIALS['stone_brick'], K.PALETTE['rail'])
        self.assertEqual(len(K.FENCE_MATERIALS), 9)
        from blockrender.palette import material
        for name, wall in K.FENCE_MATERIALS.items():
            with self.subTest(name=name):
                self.assertTrue(wall.endswith('_wall'))
                self.assertEqual(material(wall).shape, 'wall')

    def test_default_unchanged(self):
        for span, ops in SPANS.items():
            for stepped in (False, True):
                with self.subTest(span=span, stepped=stepped):
                    a, _ = K.build(ops, stepped=stepped, grid=True)
                    b, i = K.build(ops, stepped=stepped, grid=True, fence_material='stone_brick')
                    self.assertEqual(digest(a), digest(b))
                    self.assertEqual(i['lit_post'], K.LIT_POST)
        w, _ = K.build(K.short(), fence_material='stone_brick')
        self.assertEqual(digest(w), APPROVED[('pointed', 'short', 'fence', False, False)])

    def test_bad_values(self):
        for bad in ('stone_brick_wall', 'deepslate', 'polished_diorite', '', None):
            with self.assertRaises(ValueError):
                K.build(K.short(), grid=True, fence_material=bad)
        with self.assertRaises(ValueError):                  # other materials need the grid
            K.build(K.short(), fence_material='diorite')

    def test_rail_and_posts(self):
        for name, wall in K.FENCE_MATERIALS.items():
            if name == 'stone_brick':
                continue
            for span, ops in SPANS.items():
                for stepped in (False, True):
                    with self.subTest(name=name, span=span, stepped=stepped):
                        w, info = K.build(ops, stepped=stepped, grid=True, fence_material=name)
                        self.check(w, info, wall)

    def check(self, w, info, wall):
        ox, xa, xb = info['ox'], info['xa'], info['xb']
        self.assertNotEqual(info['fence_material'], 'stone_brick')
        self.assertIsNone(info['lit_post'])
        para = {x: max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])
                for x in range(xa + 1, xb)}
        for z in (0, W - 1):
            for x in range(xa + 1, xb):
                y, wx = para[x], x + ox
                if wx % 10:                              # rail only
                    self.assertEqual(w.blocks[(wx, y, z)].name, wall)
                    self.assertIsNone(w.get(wx, y + 1, z))
                else:                                    # 2-high wall post, lantern
                    for k in range(K.FENCE_POST_H):
                        self.assertEqual(w.blocks[(wx, y + k, z)].name, wall)
                    self.assertEqual(w.blocks[(wx, y + K.FENCE_POST_H, z)].name, K.PALETTE['light'])
                    self.assertIsNone(w.get(wx, y + K.FENCE_POST_H + 1, z))
        lanterns = sorted((x, z) for (x, y, z), b in w.blocks.items()
                          if b.name == K.PALETTE['light'])
        posts = [wx for _, wx, _ in info['grid_posts']]
        self.assertTrue(posts and all(p % 10 == 0 for p in posts))
        want = sorted((x, z) for x in [xa + ox, xb + ox] + posts for z in (0, W - 1))
        self.assertEqual(lanterns, want)
        w0, i0 = K.build(info['openings'], stepped=info['stepped'], grid=True)
        for z in (0, W - 1):                             # bank-end posts as approved
            for x in (xa, xb):
                for y in range(info['walk'][x], info['walk'][x] + K.END_POST_H + 1):
                    self.assertEqual(w.blocks[(x + ox, y, z)].name, w0.blocks[(x + ox, y, z)].name)
        a = {p: (b.name, b.props) for p, b in w0.blocks.items()
             if not parapet_cell(i0, p[0] - ox, p[1], p[2])}
        b = {p: (v.name, v.props) for p, v in w.blocks.items()
             if not parapet_cell(info, p[0] - ox, p[1], p[2])}
        self.assertEqual(a, b)                           # only the parapet rows change


if __name__ == '__main__':
    unittest.main()
