"""Stone arch bridge world-grid checks.

Grid off: every arch / span / parapet / stepped / dry build is the approved
one block for block (digests taken before the grid option existed). Grid on
(chosen pointed arches, fence parapet; short and long; flat and stepped;
several west_x, all ending in 0): the castle wall's parapet (the curtain's
wall_rail proposal). The west bank-end post is on west_x; on both faces a
lantern post exactly on every world x ending in 0 and a block post exactly on
every one ending in 5 between the bank-end posts, the stone-brick wall rail
everywhere else with nothing above it; each post is the wall's stack
measured from the rail level (block post: one stone brick in the rail,
level with its top, nothing above; lantern post: a stone brick, two stone-brick walls, a lantern, the
lantern level with the bank-end posts'); the bank-end posts are the same
lantern-post stack (The user: no diorite-capped posts at the bank ends), so no
diorite or cobblestone anywhere in the parapet rows; every block
outside the parapet rows is the grid-off build moved by the offset (plus
the LANTERN_CORBEL corbels when that is on). The vs_wall sheet's stand-in
wall has the wall's lantern post and buttresses joined to it.
The wall body (body='wall'): WallBody (7-wide, the default), WallBody5 (the
5-wide option, opening=5), WallBodyNarrow (5 across parapet to parapet,
parapet_out=0), WallBodyPinned (7-wide, 5-wide, 5-across and plain grid digests),
WallBodyFlush (5 wide throughout, parapet_out='flush'), WallBodyEndPier (2x2
bank-end posts, end_post='2x2'), WallBody20 (20-block bays, bay=20) and
WallBody20Chosen (20-block bays with the chosen arch, arch20='chosen').

    python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_grid.py
"""
import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                 # noqa: E402
from blockrender import World                        # noqa: E402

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


BRICKS = set(dict(K.WEATHER))                       # the weathered stone-brick mix


class WallParapetOnGrid(unittest.TestCase):
    def cases(self):
        for span, ops in SPANS.items():
            for stepped in (False, True):
                for west in WESTS:
                    yield span, ops, stepped, west

    def test_constants(self):
        self.assertEqual((K.POST_GRID, K.BLOCK_POST_GRID, K.LIGHT_GRID), (10, 5, 10))
        self.assertEqual((K.BLOCK_POST_BODY, K.LANTERN_POST_BODY, K.LANTERN_POST_TOP_N), (1, 1, 2))
        self.assertIsNone(K.BLOCK_POST_CAP)            # The user: posts on the 5s one block
        self.assertEqual(K.PALETTE[K.LANTERN_POST_TOP], 'stone_brick_wall')
        self.assertEqual(K.PALETTE['rail'], 'stone_brick_wall')
        self.assertEqual(K.GRID_END_POST, 'lantern')   # The user: no diorite-capped bank-end posts

    def test_world_x_of_the_posts(self):
        """West bank-end post on 100: lantern posts on the 0s, block posts on the 5s."""
        for ops, lit, blk, east in ((K.short(), [110, 120], [105, 115], 123),
                                    (K.long(), [110, 120, 130, 140, 150, 160],
                                     [105, 115, 125, 135, 145, 155], 163)):
            w, info = K.build(ops, grid=True, west_x=100)
            self.assertEqual(info['xb'] + info['ox'], east)
            self.assertEqual([wx for _, wx, l in info['grid_posts'] if l], lit)
            self.assertEqual([wx for _, wx, l in info['grid_posts'] if not l], blk)

    def test_posts_and_stacks(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west)
                self.check(w, info, west)

    def check(self, w, info, west):
        ox, xa, xb = info['ox'], info['xa'], info['xb']
        self.assertEqual(xa + ox, west)
        self.assertEqual(xb + ox, west + info['length'] - 1)
        want = [x for x in range(xa + 1, xb) if (x + ox) % 5 == 0]
        self.assertEqual([p[0] for p in info['grid_posts']], want)
        for x, wx, lit in info['grid_posts']:
            self.assertEqual(wx, x + ox)
            self.assertEqual(lit, wx % 10 == 0)
        walk = info['walk']
        para = {x: max(walk[n] for n in (x - 1, x, x + 1) if n in walk) for x in range(xa + 1, xb)}
        for z in (0, W - 1):
            for x in range(xa + 1, xb):
                y, wx = para[x], x + ox
                for yy in range(walk[x], y):             # beside a step: wall under the rail
                    self.assertIn(w.blocks[(wx, yy, z)].name, BRICKS)
                col = lambda k: w.get(wx, y + k, z)      # noqa: E731
                if wx % 5:                               # rail only, nothing above
                    self.assertEqual(col(0).name, 'stone_brick_wall')
                    self.assertIsNone(col(1))
                elif wx % 10:                            # block post: one brick, nothing above
                    self.assertIn(col(0).name, BRICKS)
                    self.assertIsNone(col(1))
                else:                                    # lantern post: brick, 2 walls, lantern
                    self.assertIn(col(0).name, BRICKS)
                    self.assertEqual(col(1).name, 'stone_brick_wall')
                    self.assertEqual(col(2).name, 'stone_brick_wall')
                    self.assertEqual(col(3).name, 'lantern')
                    self.assertIsNone(col(4))
                    if not info['stepped']:              # level with the bank-end lanterns
                        self.assertEqual(y + 3, walk[xa] + K.END_POST_H)
                self.assertIn(w.blocks[(wx, walk[x] - 1, z)].name, BRICKS)   # deck face row
        for z in (0, W - 1):                             # bank-end posts: the lantern-post stack
            for x in (xa, xb):
                y, wx = walk[x], x + ox
                self.assertIn(w.blocks[(wx, y, z)].name, BRICKS)
                self.assertEqual([getattr(w.get(wx, y + k, z), 'name', None) for k in (1, 2, 3, 4)],
                                 ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
                self.assertEqual(y + 3, walk[x] + K.END_POST_H)
        lanterns = sorted((x, z) for (x, y, z), b in w.blocks.items() if b.name == 'lantern')
        lit = [wx for _, wx, l in info['grid_posts'] if l]
        self.assertEqual(lanterns, sorted((x, z) for x in [xa + ox, xb + ox] + lit
                                          for z in (0, W - 1)))
        for (x, y, z), b in w.blocks.items():            # no diorite or cobblestone in the parapet
            if parapet_cell(info, x - ox, y, z):
                self.assertNotIn('diorite', b.name, (x, y, z))
                self.assertNotIn('cobblestone', b.name, (x, y, z))

    def test_only_the_parapet_changes(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w0, i0 = K.build(ops, stepped=stepped)
                w1, i1 = K.build(ops, stepped=stepped, grid=True, west_x=west)
                ox = i1['ox']
                corb = set(i1['corbels'])
                self.assertEqual(bool(corb), K.LANTERN_CORBEL)
                a = {p: b for p, b in w0.blocks.items() if not parapet_cell(i0, *p)}
                b = {(x - ox, y, z): v for (x, y, z), v in w1.blocks.items()
                     if not parapet_cell(i1, x - ox, y, z) and (x - ox, y, z) not in corb}
                self.assertEqual(a.keys(), b.keys())
                for p in a:
                    self.assertEqual((a[p].name, a[p].props), (b[p].name, b[p].props), p)
                for z in (0, W - 1):                             # bank-end posts: approved -> lantern post
                    for x in (i0['xa'], i0['xb']):
                        y = i0['walk'][x]
                        self.assertEqual([w0.blocks[(x, y + k, z)].name for k in range(4)],
                                         ['cobblestone', 'stone_brick_wall', 'polished_diorite',
                                          'lantern'])
                        self.assertIn(w1.blocks[(x + ox, y, z)].name, BRICKS)
                        self.assertEqual([w1.blocks[(x + ox, y + k, z)].name for k in (1, 2, 3)],
                                         ['stone_brick_wall', 'stone_brick_wall', 'lantern'])

    def test_lantern_corbels(self):
        """The LANTERN_CORBEL option: an upside-down stone-brick stair under the
        cornice below each lantern post, on both outer faces."""
        old = K.LANTERN_CORBEL
        try:
            K.LANTERN_CORBEL = True
            for span, ops in SPANS.items():
                for stepped in (False, True):
                    with self.subTest(span=span, stepped=stepped):
                        w, info = K.build(ops, stepped=stepped, grid=True)
                        ox, walk = info['ox'], info['walk']
                        lit = [x for x, _, l in info['grid_posts'] if l]
                        want = sorted((x, walk[x] - 2, zc) for x in lit for zc in (-1, W))
                        self.assertEqual(info['corbels'], want)
                        for x, y, z in want:
                            b = w.blocks[(x + ox, y, z)]
                            self.assertEqual((b.name, b.props.get('half')),
                                             ('stone_brick_stairs', 'top'))
        finally:
            K.LANTERN_CORBEL = old



class WallStandIn(unittest.TestCase):
    def test_lantern_post_and_joined_buttress(self):
        """The vs_wall stand-in follows the wall: lantern post stone bricks at
        walk and walk + 1, walls at walk + 2 and walk + 3, lantern at walk + 4;
        block posts one stone brick at walk + 1 (the rail line), nothing above; under each lantern post a full stone brick at the
        corbel row (walk - 1) joining the solid buttress below; stairs elsewhere."""
        import arch_bridge_grid as G
        w = K.World()
        x0, x1 = G.WALL_X
        g = 0
        walk = G.wall_standin(w, x0, x1, g)
        name = lambda x, y, z: getattr(w.get(x, y, z), 'name', None)   # noqa: E731
        lit = [x for x in range(x0 + 1, x1) if x % 10 == 0]
        self.assertEqual(lit, [110, 120])
        for x in lit:
            for y in (walk, walk + 1):
                self.assertIn(name(x, y, -1), BRICKS)
            self.assertEqual([name(x, walk + k, -1) for k in (2, 3, 4, 5)],
                             ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
            for y in range(g + 1, walk):                 # one continuous column to the post
                self.assertIn(name(x, y, -1), BRICKS, (x, y))
        for x in (105, 115):
            self.assertIn(name(x, walk + 1, -1), BRICKS)
            self.assertIsNone(name(x, walk + 2, -1))
        for x in range(x0, x1 + 1):
            if x not in lit:
                self.assertEqual(name(x, walk - 1, -1), 'stone_brick_stairs', x)


WALL_SPANS = {'short': K.short(body='wall'), 'long': K.long(body='wall')}
WALL_SPANS_5 = {'short': K.short(body='wall', opening=5), 'long': K.long(body='wall', opening=5)}

# sha256 (first 16 hex) of the 7-wide wall-body builds, taken before the 5-wide option existed:
# (span, stepped, west_x)
WALL_BODY_7 = {
    ('short', False, 100): '7186c7a90fed8876',
    ('short', False, 0): '949977dee57462ce',
    ('short', False, -40): '182de23cf0e96d62',
    ('short', False, 20): 'c34e2c568fcf0ab6',
    ('short', True, 100): 'd795e8bf74bdddb7',
    ('short', True, 0): '6feadd312c05ffec',
    ('short', True, -40): '6aeb480c39687f4d',
    ('short', True, 20): '8500f74bba759dee',
    ('long', False, 100): '699d4f4c971f7f71',
    ('long', False, 0): '7be807fc177d81e7',
    ('long', False, -40): 'ba7e3fedd9e5cc0d',
    ('long', False, 20): '23c1d118238d9e5b',
    ('long', True, 100): '27d4841480a650ba',
    ('long', True, 0): '3a50bbfaa2949329',
    ('long', True, -40): '9029b8081e730dfa',
    ('long', True, 20): 'c036ce70bdee19eb',
}
# sha256 (first 16 hex) of the 5-wide (opening=5) wall-body builds, taken before the 5-across
# option (parapet_out) existed: (span, stepped, west_x)
WALL_BODY_5 = {
    ('short', False, 100): '97a32622878f0a95',
    ('short', False, 0): '5d85c67273fef3de',
    ('short', False, -40): '284d1660e8f96a0d',
    ('short', False, 20): '677520960be29111',
    ('short', True, 100): 'f11503d551077a25',
    ('short', True, 0): '2c594f69db91b8d7',
    ('short', True, -40): '7cb211fe22303594',
    ('short', True, 20): '7c31ba40083e228a',
    ('long', False, 100): '8d361473515f9c31',
    ('long', False, 0): '7b28ca3361c90ee6',
    ('long', False, -40): '206444a2552bbe6e',
    ('long', False, 20): '86c36b15d00cc016',
    ('long', True, 100): 'c9a83bc03a585b9c',
    ('long', True, 0): '6becad3a5f179014',
    ('long', True, -40): 'fa6649d7e9c35122',
    ('long', True, 20): '5d0b195d99f3c9e7',
}
# the 5-across (parapet_out=0) wall-body builds, taken before the flush and 2x2 end-post
# options existed: (opening, span, stepped, west_x)
WALL_BODY_NARROW = {
    (7, 'short', False, 100): '5d911a527f7cebe6',
    (7, 'short', False, 0): 'd260fe3b22f070b6',
    (7, 'short', False, -40): 'aaa1c60a63835c81',
    (7, 'short', False, 20): '9e0e0094c7a841e2',
    (7, 'short', True, 100): 'fc2a9df6e555fcdc',
    (7, 'short', True, 0): '752ca9b49ad16d98',
    (7, 'short', True, -40): 'd62d7850fb29c5b3',
    (7, 'short', True, 20): 'db38a87d6cb8711a',
    (7, 'long', False, 100): 'b950540136ba1dce',
    (7, 'long', False, 0): '35c0010040ef0aeb',
    (7, 'long', False, -40): '99680c9223df9186',
    (7, 'long', False, 20): 'eb096060674bd2c4',
    (7, 'long', True, 100): 'ecc3fb303f4ed67f',
    (7, 'long', True, 0): 'b3494d8e14d080ff',
    (7, 'long', True, -40): '9f74559604e35967',
    (7, 'long', True, 20): '13a13a143901745f',
    (5, 'short', False, 100): 'cef8b6de9cafafba',
    (5, 'short', False, 0): '6d6fdb2b6dc7595a',
    (5, 'short', False, -40): '4f1cf662953ac4ae',
    (5, 'short', False, 20): 'c071d9563c6ac9d3',
    (5, 'short', True, 100): '3a116b988a4b422b',
    (5, 'short', True, 0): 'd6d243c58fceb9fb',
    (5, 'short', True, -40): '261340c5322b2789',
    (5, 'short', True, 20): '96c007d89271f7f6',
    (5, 'long', False, 100): 'a2b86c7ad2f21f8e',
    (5, 'long', False, 0): 'b8f51dba419607dd',
    (5, 'long', False, -40): 'f20a6669d4fc0578',
    (5, 'long', False, 20): '32b22d4aabcdcee0',
    (5, 'long', True, 100): '18acb2428ef992ac',
    (5, 'long', True, 0): 'af5d6e702cd51621',
    (5, 'long', True, -40): '9280f411659a0793',
    (5, 'long', True, 20): '4705355d36557fec',
}
# the grid builds with body 'plain' (flat and stepped), taken at the same time
GRID_PLAIN = {
    ('short', False): '394d620c5d662547', ('short', True): '04c6843337540f31',
    ('long', False): '5ebb1ee8c9da6092', ('long', True): '88b26a36ff61492c',
}


class WallBody(unittest.TestCase):
    """body='wall' (the castle wall's body) on its own bay layout (The user: the
    columns align with the buttresses): a buttress column under every lantern
    post between the bank ends on both faces and a lantern post on every
    buttress, pier middles and bank ends on 0-lines, buttresses joined to the
    parapet and posts by a full brick in the corbel course, no buttress in an
    arch opening, the bridge's colours kept, the rail and post stacks on the
    corbelled line unchanged; body='plain' is the approved build (the digests
    above, and the grid builds' equality)."""

    def cases(self):
        for span, ops in WALL_SPANS.items():
            for stepped in (False, True):
                for west in (100, 0, -40, 20):
                    yield span, ops, stepped, west

    def test_bad_body(self):
        for bad in ('Wall', 'castle', None, ''):
            with self.assertRaises(ValueError):
                K.build(K.short(), grid=True, body=bad)
        for kw in (dict(grid=False), dict(grid=True, arch='round'), dict(grid=True, dry=True)):
            with self.assertRaises(ValueError):
                ops = K.short(kw.get('arch', 'pointed'), body='wall')
                K.build(ops, body='wall', **kw)

    def test_misaligned_openings(self):
        """The approved openings (and other off-grid ones) leave lantern posts without
        buttresses or buttresses off the posts: refused for body 'wall'."""
        for ops in (K.short(), K.long(), (6,), (5, 5), (7, 7, 8), (6, 7, 7, 7, 7)):
            with self.subTest(ops=ops), self.assertRaises(ValueError):
                K.build(ops, grid=True, body='wall')

    def test_layout_constants(self):
        self.assertEqual(K.WALL_BODY_BAY, 10)
        self.assertEqual(K.WALL_BODY_OPENING + K.PIER_T, K.WALL_BODY_BAY)
        self.assertEqual(K.short(body='wall'), (7,))
        self.assertEqual(K.long(body='wall'), (7, 7, 7, 7, 7))
        self.assertEqual(K.short(), K.ARCH_STYLES['pointed']['short'])   # plain unchanged
        self.assertEqual(K.long(), K.ARCH_STYLES['pointed']['long'])

    def test_plain_is_the_default(self):
        self.assertEqual(K.BODY, 'plain')
        for span, ops in SPANS.items():
            w0, _ = K.build(ops, grid=True)
            w1, i1 = K.build(ops, grid=True, body='plain')
            self.assertEqual(digest(w0), digest(w1))
            self.assertEqual(i1['buttresses'], [])

    def test_buttress_positions(self):
        """West end on 100: short span, one arch 112..118, buttresses on the abutments
        under 110 and 120, east end 130; long span, piers centred on 120..150, abutment
        buttresses under 110 and 160, east end 170."""
        for ops, want, bays, east in (
                (WALL_SPANS['short'], [(110, 'abutment'), (120, 'abutment')], [(112, 118)], 130),
                (WALL_SPANS['long'], [(110, 'abutment'), (120, 'pier'), (130, 'pier'),
                                      (140, 'pier'), (150, 'pier'), (160, 'abutment')],
                 [(112, 118), (122, 128), (132, 138), (142, 148), (152, 158)], 170)):
            for stepped in (False, True):
                w, info = K.build(ops, grid=True, west_x=100, body='wall', stepped=stepped)
                ox = info['ox']
                self.assertEqual([(x + ox, k) for x, k in info['buttresses']], want)
                self.assertEqual([(b0 + ox, b1 + ox) for b0, b1 in info['bays']], bays)
                self.assertEqual((info['xa'] + ox, info['xb'] + ox), (100, east))
                self.assertEqual([wx for _, wx, l in info['grid_posts'] if l],
                                 [x for x, _ in want])
                self.assertEqual(sorted(x + ox for (x, z), v in info['corbel_course'].items()
                                        if v == 'keystone' and z == -1),
                                 [(b0 + b1) // 2 + ox for b0, b1 in info['bays']])

    def test_wall_body(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall')
                self.check(w, info)

    def check(self, w, info):
        ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
        nm = lambda x, y, z: getattr(w.get(x + ox, y, z), 'name', None)   # noqa: E731
        self.assertEqual(info['faces'], (-1, W))
        piers = {(p0 + p1) // 2 for p0, p1 in info['piers']}
        self.assertEqual((xa + ox) % 10, 0)              # bank ends on 0-lines
        self.assertEqual((xb + ox) % 10, 0)
        for pm in piers:                                 # pier middles on 0-lines
            self.assertEqual((pm + ox) % 10, 0)
        lit = sorted(x for x, _, l in info['grid_posts'] if l)
        self.assertEqual(sorted(x for x, _ in info['buttresses']), lit)   # columns aligned
        for x in lit:                                    # a column under every lantern post, both faces
            for z in (-1, W):
                for y in range(K.CUTWATER_TOP + 1, walk[x] - 1):
                    self.assertIn(nm(x, y, z), BRICKS, (x + ox, y, z))
        for x, kind in info['buttresses']:
            self.assertEqual(kind == 'pier', x in piers)
            self.assertEqual((x + ox) % 10, 0)           # under a lantern post
            if kind == 'abutment':                       # over an abutment
                self.assertTrue(x < 0 or x >= info['span'])
            top = walk[x] - 2
            sides = ((-1, -2),) if kind == 'pier' else ((-1, -2), (W, W + 1))
            for z1, z2 in sides:
                self.assertIn(nm(x, top, z1), BRICKS)    # the join in the corbel course
                y = top - 1
                while nm(x, y, z1) in BRICKS:            # one continuous column down to its base
                    y -= 1
                self.assertEqual(nm(x, y, z1), 'cobblestone', (x, y, z1))
                d = -1 - x if x < 0 else x - info['span']
                base = (K.FOOTING_TOP - 1 if kind == 'pier'
                        else min(K.WATER_SURFACE - 1 + d, info['walk0'] - 1))
                self.assertEqual(y, base, (x, z1))       # pier: the footing's top; abutment: the bank
                caps = [yy for yy in range(K.BED, top) if nm(x, yy, z2) == 'deepslate_brick_stairs']
                self.assertEqual(len(caps), 1, (x, z2))  # the lower step's cap
                self.assertLessEqual(caps[0], walk[x] - K.BUTTRESS_CLEAR)
                post = (x + ox) % 5 == 0
                if post:                                 # joined to the post above: no stair between
                    self.assertIn(nm(x, walk[x] - 1, z1), BRICKS)
                    self.assertIn(nm(x, G_para(info, x), z1), BRICKS)
            if kind == 'pier':                           # upstream the cutwater rises to the course
                for y in range(K.CUTWATER_TOP + 1, top + 1):
                    self.assertIn(nm(x, y, W), BRICKS, (x, y))
        # no buttress or corbel in an opening: every open cell of every arch (above the piers'
        # footing ledge, as approved) stays air or water, 3 rows out from both faces
        for (b0, b1), spring, prof in zip(info['bays'], info['springs'], info['profiles']):
            for i, h in enumerate(prof):
                x = b0 + i
                self.assertNotIn(x, [bx for bx, _ in info['buttresses']])
                for y in range(K.FOOTING_TOP + 1, spring + h - 1):   # above the footing ledge
                    for z in range(-3, W + 3):
                        self.assertIn(nm(x, y, z), (None, 'water'), (x + ox, y, z))
            ring = [nm(x, spring + h, 0) for x, h in zip(range(b0, b1 + 1), prof)]
            self.assertIn('polished_diorite', ring)      # the diorite ring and keystones kept
            self.assertEqual(ring.count('chiseled_stone_bricks'), 2 - (b1 - b0 + 1) % 2)
            self.assertEqual(((b0 + b1) // 2 + ox) % 10, 5)   # crown (block post) on a 5-line
        # the corbel course: a stair everywhere but joins (bricks) and keystones (chiseled)
        lit = [x for x, _, l in info['grid_posts'] if l]
        joins = set(info['joins'])
        self.assertTrue(set(lit) | {xa, xb} | {x for x, _ in info['buttresses']} <= joins)
        for z, zf in ((-1, 0), (W, W - 1)):
            for x in range(xa, xb + 1):
                y = walk[x] - 2
                kind = info['corbel_course'][(x, z)]
                if nm(x, y, zf) == 'chiseled_stone_bricks':
                    self.assertEqual((kind, nm(x, y, z)), ('keystone', 'chiseled_stone_bricks'))
                elif x in joins:
                    self.assertEqual(kind, 'join')
                    self.assertIn(nm(x, y, z), BRICKS)
                else:
                    self.assertEqual(kind, 'stair')
                    b = w.get(x + ox, y, z)
                    self.assertEqual((b.name, b.props.get('half')), ('stone_brick_stairs', 'top'))
                self.assertIn(nm(x, walk[x] - 1, z), BRICKS)   # the parapet row, 1 out
        # rail and posts: the grid stacks, on the corbelled line; nothing left on the old face
        for z, zold in ((-1, 0), (W, W - 1)):
            for x in range(xa + 1, xb):
                y, wx = G_para(info, x), x + ox
                col = [nm(x, y + k, z) for k in range(5)]
                if wx % 5:
                    self.assertEqual(col[:2], ['stone_brick_wall', None])
                elif wx % 10:
                    self.assertIn(col[0], BRICKS)
                    self.assertIsNone(col[1])
                else:
                    self.assertIn(col[0], BRICKS)
                    self.assertEqual(col[1:], ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
                self.assertIsNone(nm(x, max(y, walk[x]), zold))
            for x in (xa, xb):
                y = walk[x]
                self.assertIn(nm(x, y, z), BRICKS)
                self.assertEqual([nm(x, y + k, z) for k in (1, 2, 3, 4)],
                                 ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
        # the bridge's colours: deepslate springers and cutwater caps, andesite kerbs
        names = {b.name for b in w.blocks.values()}
        for n in ('deepslate_brick_stairs', 'polished_diorite_stairs', 'polished_andesite',
                  'cobblestone_stairs'):
            self.assertIn(n, names)


class WallBodyPinned(unittest.TestCase):
    """The 7-wide wall body (the default opening) and the plain grid builds are
    block for block what they were before the 5-wide option existed."""

    def test_seven_wide_digests(self):
        self.assertEqual(K.WALL_BODY_OPENING, 7)
        for (span, stepped, west), want in WALL_BODY_7.items():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(WALL_SPANS[span], stepped=stepped, grid=True, west_x=west, body='wall')
                self.assertEqual(digest(w), want)
                w2, _ = K.build(WALL_SPANS[span], stepped=stepped, grid=True, west_x=west, body='wall',
                                opening=7)
                self.assertEqual(digest(w2), want)
                self.assertEqual((info['opening'], info['pier_t']), (7, 3))

    def test_five_wide_digests(self):
        for (span, stepped, west), want in WALL_BODY_5.items():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, _ = K.build(WALL_SPANS_5[span], stepped=stepped, grid=True, west_x=west, body='wall',
                               opening=5)
                self.assertEqual(digest(w), want)
                w2, _ = K.build(WALL_SPANS_5[span], stepped=stepped, grid=True, west_x=west, body='wall',
                                opening=5, parapet_out=1)
                self.assertEqual(digest(w2), want)

    def test_default_parapet_out(self):
        self.assertEqual((K.PARAPET_OUT, K.PARAPET_OUTS), (1, (1, 0, 'flush')))
        self.assertEqual((K.END_POST, K.END_POSTS), ('lantern', ('lantern', '2x2')))
        for (span, stepped, west), want in WALL_BODY_7.items():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(WALL_SPANS[span], stepped=stepped, grid=True, west_x=west, body='wall',
                                  parapet_out=1)
                self.assertEqual(digest(w), want)
                self.assertEqual((info['parapet_out'], info['course_dy']), (1, 2))

    def test_narrow_digests(self):
        for (opening, span, stepped, west), want in WALL_BODY_NARROW.items():
            spans = WALL_SPANS if opening == 7 else WALL_SPANS_5
            with self.subTest(opening=opening, span=span, stepped=stepped, west=west):
                w, _ = K.build(spans[span], stepped=stepped, grid=True, west_x=west, body='wall',
                               opening=opening, parapet_out=0)
                self.assertEqual(digest(w), want)
                w2, _ = K.build(spans[span], stepped=stepped, grid=True, west_x=west, body='wall',
                                opening=opening, parapet_out=0, end_post='lantern')
                self.assertEqual(digest(w2), want)

    def test_plain_grid_digests(self):
        for (span, stepped), want in GRID_PLAIN.items():
            with self.subTest(span=span, stepped=stepped):
                w, _ = K.build(SPANS[span], stepped=stepped, grid=True)
                self.assertEqual(digest(w), want)


class WallBody5(WallBody):
    """The 5-wide option (The user: "a version that is 5 blocks wide instead of 7"):
    build(..., body='wall', opening=5) on the same 10-block bays: arches 5 clear
    centred on the 5-lines, piers 5 thick centred on the 0-lines, a buttress under
    every lantern post and a post on every buttress, ends on the same 0-lines (100
    and 130 or 170); everything WallBody.check asserts for the 7-wide holds."""

    def cases(self):
        for span, ops in WALL_SPANS_5.items():
            for stepped in (False, True):
                for west in (100, 0, -40, 20):
                    yield span, ops, stepped, west

    def test_wall_body(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall', opening=5)
                self.check(w, info)
                self.check5(w, info)

    def check5(self, w, info):
        ox = info['ox']
        self.assertEqual((info['opening'], info['pier_t']), (5, 5))
        for b0, b1 in info['bays']:                      # 5 clear, centred on a 5-line
            self.assertEqual(b1 - b0 + 1, 5)
            self.assertEqual((b0 + 2 + ox) % 10, 5)
        for p0, p1 in info['piers']:                     # 5 thick, centred on a 0-line
            self.assertEqual(p1 - p0 + 1, 5)
            self.assertEqual((p0 + 2 + ox) % 10, 0)
        self.assertEqual(len(info['openings']), len(info['bays']))
        for (b0, b1), (p0, _) in zip(info['bays'], info['piers']):
            self.assertEqual(p0, b1 + 1)                 # bays and piers alternate, no gaps
        # the crown reaches the 7-wide's row under a flat deck: the arch springs higher
        for spring, rise, x in zip(info['springs'], info['rises'], (b0 for b0, _ in info['bays'])):
            self.assertEqual(spring + rise, info['walk'][x] - 2 - K.ARCH_STYLES['pointed']['crown'] + 1)

    def test_layout_constants(self):
        self.assertEqual(K.WALL_BODY_OPENINGS, (7, 5))
        self.assertEqual(K.WALL_BODY_OPENING, 7)                    # the 7-wide stays the default
        self.assertEqual(K.WALL_BODY_OPENING_5 + K.WALL_BODY_PIER_5, K.WALL_BODY_BAY)
        self.assertEqual((K.WALL_BODY_PIER_5, K.WALL_BODY_ABUT_5), (5, 13))
        self.assertEqual(K.short(body='wall', opening=5), (5,))
        self.assertEqual(K.long(body='wall', opening=5), (5, 5, 5, 5, 5))
        self.assertEqual(K.short(body='wall'), (7,))

    def test_bad_opening(self):
        for bad in (6, 3, 9, None, '5'):
            with self.subTest(opening=bad), self.assertRaises(ValueError):
                K.build((5,), grid=True, body='wall', opening=bad)
        with self.assertRaises(ValueError):                         # opening needs body 'wall'
            K.build(K.short(), grid=True, opening=5)

    def test_misaligned_openings(self):
        """Openings that do not match the chosen layout are refused."""
        for ops in ((7,), (7, 7, 7, 7, 7), (5, 7), (5, 5, 6), (6,)):
            with self.subTest(ops=ops), self.assertRaises(ValueError):
                K.build(ops, grid=True, body='wall', opening=5)
        with self.assertRaises(ValueError):
            K.build((5,), grid=True, body='wall')               # 5-clear on the 7-wide's 3-thick piers

    def test_buttress_positions(self):
        """West end on 100: short span, one arch 113..117, buttresses under 110 and 120,
        east end 130; long span, piers 118..122 .. 148..152, buttresses 110..160, east 170."""
        for ops, want, bays, piers, east in (
                (WALL_SPANS_5['short'], [(110, 'abutment'), (120, 'abutment')], [(113, 117)], [], 130),
                (WALL_SPANS_5['long'], [(110, 'abutment'), (120, 'pier'), (130, 'pier'),
                                        (140, 'pier'), (150, 'pier'), (160, 'abutment')],
                 [(113, 117), (123, 127), (133, 137), (143, 147), (153, 157)],
                 [(118, 122), (128, 132), (138, 142), (148, 152)], 170)):
            for stepped in (False, True):
                w, info = K.build(ops, grid=True, west_x=100, body='wall', stepped=stepped, opening=5)
                ox = info['ox']
                self.assertEqual([(x + ox, k) for x, k in info['buttresses']], want)
                self.assertEqual([(b0 + ox, b1 + ox) for b0, b1 in info['bays']], bays)
                self.assertEqual([(p0 + ox, p1 + ox) for p0, p1 in info['piers']], piers)
                self.assertEqual((info['xa'] + ox, info['xb'] + ox), (100, east))
                self.assertEqual([wx for _, wx, l in info['grid_posts'] if l], [x for x, _ in want])
                self.assertEqual(sorted(x + ox for (x, z), v in info['corbel_course'].items()
                                        if v == 'keystone' and z == -1),
                                 [(b0 + b1) // 2 + ox for b0, b1 in info['bays']])


TERRAIN = (None, 'grass_block', 'dirt', 'stone', 'dirt_path')   # the banks where the deck meets them


class WallBodyNarrow(unittest.TestCase):
    """5 across (The user: "a version that is 5 blocks wide instead of 7", the overall
    width): build(..., body='wall', parapet_out=0): rail and posts (the same stacks) on
    the deck faces z = 0 and z = W - 1, 5 across parapet to parapet, a 3-wide walk with
    kerbs and paving; the corbel course (upside-down stairs, joins under the lantern
    posts and on the buttresses) on z = -1 and z = W one row under the parapet, and
    nothing else at or above that row outside z 0..W-1; buttresses still under every
    lantern post and nowhere else; 7-wide arches by default, 5-wide with opening=5."""

    def cases(self):
        for opening, spans in ((7, WALL_SPANS), (5, WALL_SPANS_5)):
            for span, ops in spans.items():
                for stepped in (False, True):
                    for west in (100, 0, -40, 20):
                        yield opening, span, ops, stepped, west

    def test_constants(self):
        self.assertEqual(K.PARAPET_OUT_NARROW, 0)
        self.assertIn(K.PARAPET_OUT_NARROW, K.PARAPET_OUTS)

    def test_bad_parapet_out(self):
        for bad in (2, -1, None, '0', True):
            if bad is True:                              # True == 1: the default, allowed
                continue
            with self.subTest(parapet_out=bad), self.assertRaises(ValueError):
                K.build(K.short(body='wall'), grid=True, body='wall', parapet_out=bad)
        with self.assertRaises(ValueError):              # parapet_out needs body 'wall'
            K.build(K.short(), grid=True, parapet_out=0)

    def test_narrow(self):
        for opening, span, ops, stepped, west in self.cases():
            with self.subTest(opening=opening, span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall',
                                  opening=opening, parapet_out=0)
                wide, wi = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall',
                                   opening=opening)
                self.check(w, info, wi)

    def check(self, w, info, wi):
        ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
        nm = lambda x, y, z: getattr(w.get(x + ox, y, z), 'name', None)   # noqa: E731
        self.assertEqual((info['parapet_out'], info['course_dy']), (0, 1))
        self.assertEqual(info['faces'], (0, W - 1))
        z0, z1 = info['faces']
        self.assertEqual(z1 - z0 + 1, 5)                 # 5 across, parapet to parapet
        # alignment unchanged: the same buttresses, lantern posts, bays and ends as 7 across
        for k in ('buttresses', 'grid_posts', 'bays', 'piers', 'xa', 'xb', 'ox', 'walk0'):
            self.assertEqual(info[k], wi[k], k)
        lit = sorted(x for x, _, l in info['grid_posts'] if l)
        self.assertEqual(sorted(x for x, _ in info['buttresses']), lit)
        joins = set(info['joins'])
        self.assertTrue(set(lit) | {xa, xb} <= joins)
        cy = {x: walk[x] - 1 for x in walk}              # the corbel course row, under the parapet
        for x in range(xa, xb + 1):
            # the walk: 3 wide, kerbs and paving between the face rows (or slab steps on them)
            row = [nm(x, walk[x] - 1, z) for z in range(W)]
            self.assertIn(row[0], BRICKS)
            self.assertIn(row[-1], BRICKS)
            self.assertEqual(row[1:-1], ['polished_andesite', 'stone_bricks', 'polished_andesite'])
            for z in (-1, W):                            # the corbel course: stairs and joins only
                b = w.get(x + ox, cy[x], z)
                kind = info['corbel_course'][(x, z)]
                if x in joins:
                    self.assertEqual(kind, 'join')
                    self.assertIn(b.name, BRICKS)
                else:
                    self.assertEqual(kind, 'stair', (x + ox, z))
                    self.assertEqual((b.name, b.props.get('half')), ('stone_brick_stairs', 'top'))
            # nothing above the corbel row outside the deck, nothing at all beyond z -1..W at it
            for y in range(cy[x], cy[x] + 8):
                for z in range(-4, W + 4):
                    if 0 <= z <= W - 1 or (y == cy[x] and z in (-1, W)):
                        continue
                    self.assertIn(nm(x, y, z), TERRAIN, (x + ox, y, z))
        self.assertNotIn('keystone', set(info['corbel_course'].values()))   # keystones flush
        # rail and posts: the grid stacks on the deck faces
        for z in (z0, z1):
            for x in range(xa + 1, xb):
                y, wx = G_para(info, x), x + ox
                col = [nm(x, y + k, z) for k in range(5)]
                if wx % 5:
                    self.assertEqual(col[:2], ['stone_brick_wall', None])
                elif wx % 10:
                    self.assertIn(col[0], BRICKS)
                    self.assertIsNone(col[1])
                else:
                    self.assertIn(col[0], BRICKS)
                    self.assertEqual(col[1:], ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
            for x in (xa, xb):
                y = walk[x]
                self.assertIn(nm(x, y, z), BRICKS)
                self.assertEqual([nm(x, y + k, z) for k in (1, 2, 3, 4)],
                                 ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
        # every buttress column rises to its join in the course, one row higher than 7 across
        for x, kind in info['buttresses']:
            sides = (-1,) if kind == 'pier' else (-1, W)
            for z in sides:
                for y in range(K.CUTWATER_TOP + 1, cy[x] + 1):
                    self.assertIn(nm(x, y, z), BRICKS, (x + ox, y, z))
            if kind == 'pier':                           # upstream the cutwater rises to the course
                for y in range(K.CUTWATER_TOP + 1, cy[x] + 1):
                    self.assertIn(nm(x, y, W), BRICKS, (x + ox, y))


def post_stacks(test, nm, info, faces):
    """The grid stacks on the parapet planes `faces`, and the bank-end lantern posts."""
    ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
    for z in faces:
        for x in range(xa + 1, xb):
            y, wx = G_para(info, x), x + ox
            col = [nm(x, y + k, z) for k in range(5)]
            if wx % 5:
                test.assertEqual(col[:2], ['stone_brick_wall', None])
            elif wx % 10:
                test.assertIn(col[0], BRICKS)
                test.assertIsNone(col[1])
            else:
                test.assertIn(col[0], BRICKS)
                test.assertEqual(col[1:], ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])
        for x in (xa, xb):
            y = walk[x]
            test.assertIn(nm(x, y, z), BRICKS)
            test.assertEqual([nm(x, y + k, z) for k in (1, 2, 3, 4)],
                             ['stone_brick_wall', 'stone_brick_wall', 'lantern', None])


class WallBodyFlush(unittest.TestCase):
    """5 wide throughout (The user: "The whole bridge. I like the fences on the edge but I
    want to see it only 5 total blocks wide"): build(..., body='wall', parapet_out='flush'):
    rail and posts (the same stacks) on the deck faces z = 0 and z = W - 1, a 3-wide walk,
    and nothing but terrain outside z 0..W-1 from the arch crown row (walk - 2) up (no
    corbel course, no cornice); the buttresses (same columns as the default) rise on z = -1
    (and z = W over the abutments) to walk - 3 and meet the deck face under their lantern
    posts; the cutwaters' middles likewise; alignment as the default."""

    def cases(self):
        for opening, spans in ((7, WALL_SPANS), (5, WALL_SPANS_5)):
            for span, ops in spans.items():
                for stepped in (False, True):
                    for west in (100, 0, -40, 20):
                        yield opening, span, ops, stepped, west

    def test_constants(self):
        self.assertEqual(K.PARAPET_OUT_FLUSH, 'flush')
        self.assertIn(K.PARAPET_OUT_FLUSH, K.PARAPET_OUTS)
        self.assertEqual(K.FLUSH_TOP_DY, 2)

    def test_needs_wall_body(self):
        with self.assertRaises(ValueError):
            K.build(K.short(), grid=True, parapet_out='flush')
        for bad in ('Flush', 'flat', -1):
            with self.subTest(parapet_out=bad), self.assertRaises(ValueError):
                K.build(K.short(body='wall'), grid=True, body='wall', parapet_out=bad)

    def test_flush(self):
        for opening, span, ops, stepped, west in self.cases():
            with self.subTest(opening=opening, span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall',
                                  opening=opening, parapet_out='flush')
                wide, wi = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall',
                                   opening=opening)
                self.check(w, info, wi)

    def check(self, w, info, wi):
        ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
        nm = lambda x, y, z: getattr(w.get(x + ox, y, z), 'name', None)   # noqa: E731
        self.assertEqual(info['parapet_out'], 'flush')
        self.assertEqual(info['faces'], (0, W - 1))
        self.assertEqual(info['corbel_course'], {})
        z0, z1 = info['faces']
        self.assertEqual((z1 - z0 + 1, z1 - z0 - 1), (5, 3))   # 5 wide, walk 3
        for k in ('buttresses', 'grid_posts', 'bays', 'piers', 'xa', 'xb', 'ox', 'walk0', 'springs'):
            self.assertEqual(info[k], wi[k], k)          # alignment as the default
        # nothing but terrain outside z 0..W-1 from the crown row up, over the whole bridge and past it
        for (x, y, z), b in w.blocks.items():
            lx = x - ox
            if z < 0 or z >= W:
                lev = walk.get(lx, walk[xa] if lx < xa else walk[xb])
                if y >= lev - 2:
                    self.assertIn(b.name, TERRAIN, (x, y, z))
        for x in range(xa, xb + 1):
            row = [nm(x, walk[x] - 1, z) for z in range(W)]   # the walk row: 3 wide between face rows
            self.assertIn(row[0], BRICKS)
            self.assertIn(row[-1], BRICKS)
            self.assertEqual(row[1:-1], ['polished_andesite', 'stone_bricks', 'polished_andesite'])
            for z in (z0, z1):                           # the faces flush: masonry, no stairs, at the top
                self.assertIn(nm(x, walk[x] - 2, z), BRICKS | {'chiseled_stone_bricks', 'polished_diorite'})
        post_stacks(self, nm, info, (z0, z1))
        for zold in (-1, W):                             # nothing on the corbelled line
            for x in range(xa, xb + 1):
                self.assertIsNone(nm(x, walk[x], zold))
        lit = sorted(x for x, _, l in info['grid_posts'] if l)
        self.assertEqual(sorted(x for x, _ in info['buttresses']), lit)
        for x, kind in info['buttresses']:               # the column meets the face under its post
            sides = (-1,) if kind == 'pier' else (-1, W)
            for z in sides:
                for y in range(K.CUTWATER_TOP + 1, walk[x] - 2):
                    self.assertIn(nm(x, y, z), BRICKS, (x + ox, y, z))
                self.assertIn(nm(x, walk[x] - 3, z), BRICKS)
                self.assertNotIn(nm(x, walk[x] - 2, z), BRICKS)
                zf = 0 if z < 0 else W - 1               # face above it, post on top
                self.assertIn(nm(x, walk[x] - 2, zf), BRICKS)
                self.assertIn(nm(x, walk[x] - 1, zf), BRICKS)
                self.assertIn(nm(x, G_para(info, x), zf), BRICKS)
                self.assertEqual(nm(x, G_para(info, x) + 3, zf), 'lantern')
            if kind == 'pier':                           # upstream the cutwater rises to walk - 3
                for y in range(K.CUTWATER_TOP + 1, walk[x] - 2):
                    self.assertIn(nm(x, y, W), BRICKS, (x + ox, y))
        names = {b.name for b in w.blocks.values()}      # the bridge's colours kept
        for n in ('deepslate_brick_stairs', 'polished_diorite_stairs', 'polished_andesite',
                  'cobblestone_stairs', 'chiseled_stone_bricks'):
            self.assertIn(n, names)


class WallBodyEndPier(unittest.TestCase):
    """2x2 bank-end posts (The user: "the 7 wide top still, but a 2x2 post on the ground
    connection sides"): build(..., body='wall', end_post='2x2') on the default 7 across:
    on each corner of each bank end a 2x2 pier (the end column on the 0-line and the next
    one inward, by z -1, 0 downstream and z W - 1, W upstream): END_PIER_BODY rows of stone
    bricks from rail level, a bottom stone-brick slab cap on three cells, a stone-brick wall
    and a lantern on the outer corner (on the 0-line, the parapet line), the lantern level
    with the lantern posts'; the rail runs into its inner face; every other block is the
    default wall body's."""

    def cases(self):
        for span, ops in WALL_SPANS.items():
            for stepped in (False, True):
                for west in (100, 0, -40, 20):
                    yield span, ops, stepped, west

    def test_constants(self):
        self.assertEqual((K.END_POST_2X2, K.END_PIER_W, K.END_PIER_BODY), ('2x2', 2, 2))
        self.assertEqual(K.END_PIER_LANTERN, 'outer')

    def test_bad_end_post(self):
        for bad in ('2X2', '3x3', None, 2):
            with self.subTest(end_post=bad), self.assertRaises(ValueError):
                K.build(K.short(body='wall'), grid=True, body='wall', end_post=bad)
        for kw in (dict(), dict(parapet_out=0), dict(parapet_out='flush')):   # 7 across, wall body only
            with self.subTest(**kw), self.assertRaises(ValueError):
                ops = K.short(body='wall') if kw else K.short()
                K.build(ops, grid=True, body='wall' if kw else 'plain', end_post='2x2', **kw)

    def test_end_piers(self):
        for span, ops, stepped, west in self.cases():
            with self.subTest(span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall', end_post='2x2')
                d, di = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall')
                self.check(w, info, d, di)

    def check(self, w, info, d, di):
        ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
        nm = lambda x, y, z: getattr(w.get(x + ox, y, z), 'name', None)   # noqa: E731
        self.assertEqual(info['end_post'], '2x2')
        for k in ('buttresses', 'grid_posts', 'bays', 'piers', 'xa', 'xb', 'joins', 'corbel_course', 'faces'):
            self.assertEqual(info[k], di[k], k)
        want = {(xa, -1): [(xa, -1), (xa, 0), (xa + 1, -1), (xa + 1, 0)],
                (xa, W): [(xa, W - 1), (xa, W), (xa + 1, W - 1), (xa + 1, W)],
                (xb, -1): [(xb - 1, -1), (xb - 1, 0), (xb, -1), (xb, 0)],
                (xb, W): [(xb - 1, W - 1), (xb - 1, W), (xb, W - 1), (xb, W)]}
        self.assertEqual({c: sorted(v) for c, v in info['end_piers'].items()},
                         {c: sorted(v) for c, v in want.items()})
        self.assertEqual(((xa + ox) % 10, (xb + ox) % 10), (0, 0))   # the outer corners on 0-lines
        changed = set()
        for corner, cells in want.items():
            y = walk[corner[0]]
            for (x, z) in cells:
                self.assertEqual(walk[x], y)
                for k in range(K.END_PIER_BODY):
                    self.assertIn(nm(x, y + k, z), BRICKS, (x + ox, y + k, z))
                top = y + K.END_PIER_BODY
                if (x, z) == corner:                     # wall + lantern, level with the lantern posts'
                    self.assertEqual([nm(x, top + k, z) for k in range(3)],
                                     ['stone_brick_wall', 'lantern', None])
                    self.assertEqual(top + 1, y + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N)
                else:
                    b = w.get(x + ox, top, z)
                    self.assertEqual((b.name, b.props.get('half')), ('stone_brick_slab', 'bottom'))
                    self.assertIsNone(nm(x, top + 1, z))
                changed |= {(x + ox, y + k, z) for k in range(K.END_PIER_BODY + 2)}
                self.assertIn(nm(x, y - 1, z), BRICKS)   # stands on the parapet / face row
            # the rail runs into its inner face (the next column inward along x)
            xi = corner[0] + (2 if corner[0] == xa else -2)
            self.assertEqual(nm(xi, G_para(info, xi), corner[1]), 'stone_brick_wall')
        lanterns = sorted((x - ox, z) for (x, y, z), b in w.blocks.items() if b.name == 'lantern')
        dl = sorted((x - ox, z) for (x, y, z), b in d.blocks.items() if b.name == 'lantern')
        self.assertEqual(lanterns, dl)                   # one lantern per pier, where the end posts' were
        # every other block is the default wall body's
        keys = set(w.blocks) | set(d.blocks)
        for p in keys - changed:
            a, b = w.blocks.get(p), d.blocks.get(p)
            self.assertEqual((getattr(a, 'name', None), sorted(getattr(a, 'props', {}).items())),
                             (getattr(b, 'name', None), sorted(getattr(b, 'props', {}).items())), p)
        self.assertTrue(any(w.blocks.get(p) != d.blocks.get(p) for p in changed))


WALL_SPANS_20 = {'short': K.short(body='wall', bay=20), 'long': K.long(body='wall', bay=20)}


class WallBody20(unittest.TestCase):
    """20-block bays (The user: "What if the arches of the bridge were 20 long instead of 10?
    Keep the buttress on each 20, keep the posts on each 10."): build(..., body='wall',
    bay=20): piers and buttresses exactly on the world x that are multiples of 20 (both
    faces over the abutments, downstream on the piers) and nowhere else; 17-clear arches
    centred on the odd 10-lines; lantern posts on every 0-line, block posts on the 5s;
    no buttress in an opening; the four-centred arch fits under the same deck with its
    ring and keystone; ends on 0-lines; flush (the rendered one), 7 across and 5 across;
    flat and stepped; short and long."""

    def cases(self):
        for parapet_out in ('flush', 1, 0):
            for span, ops in WALL_SPANS_20.items():
                for stepped in (False, True):
                    for west in (90, 10, -30, 1250):
                        yield parapet_out, span, ops, stepped, west

    def test_constants(self):
        self.assertEqual((K.WALL_BODY_BAY_20, K.WALL_BODY_BAYS), (20, (10, 20)))
        self.assertEqual(K.WALL_BODY_OPENING_20, 17)
        self.assertEqual((K.WALL_BODY_ABUT_20, K.WALL_BODY_WEST_X_20), (12, 90))
        self.assertEqual(K.short(body='wall', bay=20), (17,))
        self.assertEqual(K.long(body='wall', bay=20), (17, 17, 17))
        self.assertEqual(K.ARCH_20_RISE, 6)
        self.assertEqual(K.four_centred(17, 6), [2, 3, 3, 4, 4, 5, 5, 5, 6, 5, 5, 5, 4, 4, 3, 3, 2])
        # defaults unchanged: the 10-block bay, 7 clear, west end on 100
        self.assertEqual((K.WALL_BODY_BAY, K.short(body='wall'), K.long(body='wall')),
                         (10, (7,), (7, 7, 7, 7, 7)))
        _, info = K.build(K.short(body='wall'), grid=True, body='wall')
        self.assertEqual((info['bay'], info['opening'], info['xa'] + info['ox']), (10, 7, 100))
        _, info = K.build(K.short(body='wall', bay=20), grid=True, body='wall', bay=20)
        self.assertEqual((info['bay'], info['opening'], info['xa'] + info['ox']), (20, 17, 90))
        self.assertEqual(info['arch_profile'], 'four-centred')

    def test_bad_bay(self):
        for bad in (15, 30, 0, None, '20', True):
            with self.subTest(bay=bad), self.assertRaises(ValueError):
                K.build((17,), grid=True, body='wall', bay=bad)
        with self.assertRaises(ValueError):                  # bay needs body 'wall'
            K.build(K.short(), grid=True, bay=20)
        for op in (7, 5, 15):                                # the 20-block bay is 17 clear
            with self.subTest(opening=op), self.assertRaises(ValueError):
                K.build((17,), grid=True, body='wall', bay=20, opening=op)

    def test_misaligned(self):
        """Ends off the odd 10-lines, or the 10-bay openings on the 20-bay, are refused."""
        for west in (100, 80, 0):                           # arch on a 20-line: buttresses off the 20s
            with self.subTest(west=west), self.assertRaises(ValueError):
                K.build(WALL_SPANS_20['short'], grid=True, west_x=west, body='wall', bay=20)
        for ops in ((7,), (17, 7), (16,), (18, 17)):
            with self.subTest(ops=ops), self.assertRaises(ValueError):
                K.build(ops, grid=True, west_x=90, body='wall', bay=20)
        _, info = K.build((17, 17), grid=True, west_x=90, body='wall', bay=20)   # any count of 17s fits
        self.assertEqual([x + info['ox'] for x, _ in info['buttresses']], [100, 120, 140])

    def test_layout(self):
        """West end on 90: short span one arch 102..118 on 110, buttresses 100 and 120,
        ends 90..130; long span arches on 110, 130, 150, piers 119..121 and 139..141,
        buttresses 100..160 every 20, ends 90..170."""
        for ops, bays, piers, butt, east in (
                (WALL_SPANS_20['short'], [(102, 118)], [], [(100, 'abutment'), (120, 'abutment')], 130),
                (WALL_SPANS_20['long'], [(102, 118), (122, 138), (142, 158)], [(119, 121), (139, 141)],
                 [(100, 'abutment'), (120, 'pier'), (140, 'pier'), (160, 'abutment')], 170)):
            for stepped in (False, True):
                for po in ('flush', 1):
                    _, info = K.build(ops, grid=True, body='wall', bay=20, stepped=stepped, parapet_out=po)
                    ox = info['ox']
                    self.assertEqual([(b0 + ox, b1 + ox) for b0, b1 in info['bays']], bays)
                    self.assertEqual([(p0 + ox, p1 + ox) for p0, p1 in info['piers']], piers)
                    self.assertEqual([(x + ox, k) for x, k in info['buttresses']], butt)
                    self.assertEqual((info['xa'] + ox, info['xb'] + ox), (90, east))

    def test_twenty(self):
        for parapet_out, span, ops, stepped, west in self.cases():
            with self.subTest(parapet_out=parapet_out, span=span, stepped=stepped, west=west):
                w, info = K.build(ops, stepped=stepped, grid=True, west_x=west, body='wall', bay=20,
                                  parapet_out=parapet_out)
                self.check(w, info)

    def check(self, w, info):
        ox, xa, xb, walk = info['ox'], info['xa'], info['xb'], info['walk']
        nm = lambda x, y, z: getattr(w.get(x + ox, y, z), 'name', None)   # noqa: E731
        self.assertEqual((info['bay'], info['opening'], info['pier_t']), (20, 17, 3))
        self.assertEqual(((xa + ox) % 10, (xb + ox) % 10), (0, 0))          # ends on 0-lines
        bays, piers = info['bays'], info['piers']
        # piers centred on the 20s; arches 17 clear centred on the odd 10s, alternating with them
        for p0, p1 in piers:
            self.assertEqual(p1 - p0 + 1, 3)
            self.assertEqual((p0 + 1 + ox) % 20, 0)
        for b0, b1 in bays:
            self.assertEqual(b1 - b0 + 1, 17)
            self.assertEqual(((b0 + b1) // 2 + ox) % 20, 10)
        for (b0, b1), (p0, _) in zip(bays, piers):
            self.assertEqual(p0, b1 + 1)
        # buttresses exactly on the 20s strictly inside the ends, and nowhere else
        want = [x for x in range(xa + 1, xb) if (x + ox) % 20 == 0]
        self.assertEqual(sorted(x for x, _ in info['buttresses']), want)
        open_x = {x for b0, b1 in bays for x in range(b0, b1 + 1)}
        self.assertFalse(open_x & set(want))                # no buttress in an opening
        # posts: lantern posts on every 0-line, block posts on the other 5s
        self.assertEqual([wx for _, wx, _ in info['grid_posts']],
                         [x + ox for x in range(xa + 1, xb) if (x + ox) % 5 == 0])
        self.assertEqual([wx for _, wx, lit in info['grid_posts'] if lit],
                         [x + ox for x in range(xa + 1, xb) if (x + ox) % 10 == 0])
        post_stacks(self, nm, info, info['faces'])
        # the buttress columns on both faces: only on the 20s (piers: downstream; upstream the cutwater)
        flush = info['parapet_out'] == 'flush'
        top = {x: walk[x] - info['course_dy'] for x in walk}
        ab = sorted(x for x, k in info['buttresses'] if k == 'abutment')
        pi = sorted(x for x, k in info['buttresses'] if k == 'pier')
        y = K.CUTWATER_TOP + 1                              # a column row above the caps and the plinth
        for z in (-1, W):                                   # upstream: abutment buttresses and cutwater middles
            cols = [x for x in range(xa, xb + 1) if nm(x, y, z) in BRICKS]
            self.assertEqual(cols, sorted(ab + pi), z)
            self.assertTrue(all((x + ox) % 20 == 0 for x in cols))
        for x, kind in info['buttresses']:                  # each column rises to its post
            for z in ((-1,) if kind == 'pier' else (-1, W)):
                for y in range(K.CUTWATER_TOP + 1, top[x]):
                    self.assertIn(nm(x, y, z), BRICKS, (x + ox, y, z))
            self.assertEqual(nm(x, G_para(info, x) + 3, info['faces'][0]), 'lantern')
        # the arches: four-centred, fit under the deck, ring and keystone on both faces
        for (b0, b1), spring, rise, prof in zip(bays, info['springs'], info['rises'], info['profiles']):
            self.assertEqual(prof, K.four_centred(17, K.ARCH_20_RISE))
            crown_top = walk[b0] - 2 - K.ARCH_STYLES['pointed']['crown']
            self.assertEqual(spring + rise - 1, crown_top)  # top open row under the crown course
            self.assertGreaterEqual(spring, K.WATER_SURFACE)
            mid = (b0 + b1) // 2
            for z in (0, W - 1):
                self.assertEqual(nm(mid, spring + rise, z), 'chiseled_stone_bricks')
                self.assertLess(spring + rise, walk[mid] - 1)   # keystone under the deck face row
                for i, x in enumerate(range(b0, b1 + 1)):
                    if x != mid:
                        self.assertEqual(nm(x, spring + prof[i], z), 'polished_diorite')
                    for y in range(spring + 1, spring + prof[i] - 1):   # open (the row under the ring
                        self.assertIsNone(nm(x, y, z), (x + ox, y, z))   # holds its stairs; the bottom
                                                                         # row the pier footing's ledge)
                for y in range(spring + 1, spring + rise - 1):           # open under the keystone (its
                                                                         # diorite stairs one row under)
                    self.assertIsNone(nm(mid, y, z), (mid + ox, y, z))
                self.assertEqual(nm(b0, spring + prof[0] - 1, z), 'deepslate_brick_stairs')   # springers
                self.assertEqual(nm(b1, spring + prof[-1] - 1, z), 'deepslate_brick_stairs')
            self.assertEqual(nm(mid, G_para(info, mid) + 3, info['faces'][0]), 'lantern')   # over the crown
        if flush:
            self.assertEqual(info['corbel_course'], {})
        names = {b.name for b in w.blocks.values()}         # the bridge's colours kept
        for n in ('deepslate_brick_stairs', 'polished_diorite_stairs', 'polished_andesite',
                  'cobblestone_stairs', 'chiseled_stone_bricks'):
            self.assertIn(n, names)


# sha256 (first 16 hex) of the 20-block bay builds (four-centred arches, west end on 90), taken
# before the arch20 option existed: (parapet_out, span, stepped)
WALL_BODY_20 = {
    ('flush', 'short', False): '593a2131fcfacc3d',
    ('flush', 'short', True): '6f50db467bbf85ba',
    ('flush', 'long', False): '4bb32592b9adecd2',
    ('flush', 'long', True): '8355d94d1c711111',
    (1, 'short', False): '1b50ee4996dfa7f0',
    (1, 'short', True): '4b9b66e057e54f63',
    (1, 'long', False): '6786f0d80f2ac557',
    (1, 'long', True): '517f577f0b72db21',
    (0, 'short', False): '64003f53c101c9af',
    (0, 'short', True): 'de8a5b084dbe8c5e',
    (0, 'long', False): 'e1124dbad857a49c',
    (0, 'long', True): 'de39e0cb1dd700f0',
}
# the chosen arch (the study, arch_runs.py), columns 1..17: soffit underside (left, right) over
# the springing line, as in the spec (arch_17_final.txt, study S = 63)
CHOSEN_SPEC = [(0, 0.5), (3, 3.5), (4, 4.5), (4.5, 4.5), (4.5, 4.5), (5, 5), (5, 5),
              (5.5, 5.5), (5.5, 5.5), (5.5, 5.5), (5, 5), (5, 5), (4.5, 4.5), (4.5, 4.5),
              (4.5, 4), (3.5, 3), (0.5, 0)]


def norm(b):
    """A block as (name, props), the weathered stone-brick mix as one name."""
    if b is None:
        return None
    return ('wall' if b.name in BRICKS else b.name, tuple(sorted(b.props.items())))


class WallBody20Chosen(unittest.TestCase):
    """the chosen arch on the 20-block bays (The user, on the study arch: "arch is good"):
    build(..., body='wall', bay=20, arch20='chosen'). Each 17-wide opening is the study's
    column profile exactly (block for block over its springing line, the weathered mix as one),
    mirrored, springing on the waterline with the keystone row where the Tudor keystone is
    (under the deck face row); piers, buttresses, posts, deck and every block outside the
    openings as the four-centred build; the four-centred build (the default) unchanged."""

    def cases(self):
        for parapet_out in ('flush', 1, 0):
            for span, ops in WALL_SPANS_20.items():
                for stepped in (False, True):
                    for west in (90, 10, -30):
                        yield parapet_out, span, ops, stepped, west

    def test_tudor_digests_unchanged(self):
        for (po, span, stepped), want in WALL_BODY_20.items():
            with self.subTest(parapet_out=po, span=span, stepped=stepped):
                kw = dict(grid=True, body='wall', bay=20, parapet_out=po, stepped=stepped)
                w, info = K.build(WALL_SPANS_20[span], **kw)
                self.assertEqual(digest(w), want)
                self.assertEqual(info['arch_profile'], 'four-centred')
                w2, _ = K.build(WALL_SPANS_20[span], arch20='four-centred', **kw)
                self.assertEqual(digest(w2), want)

    def test_profile_constant(self):
        self.assertEqual(K.ARCH_20S, ('four-centred', 'chosen'))
        self.assertEqual(K.CHOSEN_WIDTH, 17)
        got = [(a - 63, b - 63) for (a, b), _ in K.chosen_soffits(63)]
        self.assertEqual(got, CHOSEN_SPEC)
        self.assertEqual(K.CHOSEN_KEYSTONE, 6)
        import arch_runs as R                               # the study reads the same constant
        self.assertIs(R.COLUMNS, K.CHOSEN_RUNS)
        self.assertEqual([b for b, _ in R.soffits()], [(a + R.SPRING, b + R.SPRING) for a, b in CHOSEN_SPEC])

    def test_bad_arch20(self):
        for bad in ('tudor', None, 'the user', 1):
            with self.subTest(arch20=bad), self.assertRaises(ValueError):
                K.build(WALL_SPANS_20['short'], grid=True, body='wall', bay=20, arch20=bad)
        with self.assertRaises(ValueError):                 # needs the 20-block bay
            K.build(K.short(body='wall'), grid=True, body='wall', arch20='chosen')
        with self.assertRaises(ValueError):                 # needs the wall body
            K.build(K.short(), arch20='chosen')

    def test_chosen(self):
        import arch_runs as R
        sw = World()
        study = R.runs_piece(sw, 0)                         # the study arch, x0 = 0, S = R.SPRING
        for parapet_out, span, ops, stepped, west in self.cases():
            with self.subTest(parapet_out=parapet_out, span=span, stepped=stepped, west=west):
                kw = dict(stepped=stepped, grid=True, west_x=west, body='wall', bay=20,
                          parapet_out=parapet_out)
                w, info = K.build(ops, arch20='chosen', **kw)
                wt, it = K.build(ops, **kw)
                self.check(w, info, wt, it, sw, study)

    def check(self, w, info, wt, it, sw, study):
        ox, walk = info['ox'], info['walk']
        bays = info['bays']
        self.assertEqual(info['arch_profile'], 'chosen')
        self.assertEqual(len(bays), {1: 1, 3: 3}[len(info['openings'])])
        self.assertEqual([b1 - b0 + 1 for b0, b1 in bays], [17] * len(bays))
        # the layout, piers, buttresses and posts are the four-centred build's
        for key in ('bays', 'piers', 'buttresses', 'grid_posts', 'xa', 'xb', 'walk', 'faces', 'ox'):
            self.assertEqual(info[key], it[key], key)
        for p0, p1 in info['piers']:
            self.assertEqual((p0 + 1 + ox) % 20, 0)
        self.assertTrue(all((x + ox) % 20 == 0 for x, _ in info['buttresses']))
        for (b0, b1), spring, sof in zip(bays, info['springs'], info['soffits']):
            mid = (b0 + b1) // 2
            crown_top = walk[b0] - 2 - K.ARCH_STYLES['pointed']['crown']
            self.assertEqual(spring + K.CHOSEN_KEYSTONE, crown_top + 1)     # keystone row = the Tudor one
            self.assertEqual(spring, it['springs'][bays.index((b0, b1))])  # same springing line
            self.assertGreaterEqual(spring, K.WATER_SURFACE)
            self.assertEqual([(a - spring, b - spring) for a, b in sof], CHOSEN_SPEC)
            self.assertEqual(sof, [(b, a) for a, b in sof[::-1]])          # mirrored about 9
            for z in (0, W - 1):
                self.assertEqual(w.get(mid + ox, spring + 6, z).name, 'chiseled_stone_bricks')
                self.assertIn(w.get(mid + ox, spring + 7, z).name, BRICKS)  # deck face row over it
                self.assertEqual(spring + 7, walk[mid] - 1)
                for x in (b0, b1):
                    self.assertEqual(w.get(x + ox, spring, z).name, 'deepslate_brick_stairs')
            # block for block the study over its springing line (columns, jamb ring, keystone row;
            # below the deck rows, which on a stepped deck drop a row over each step cell)
            for x in range(b0 - 1, b1 + 2):
                for y in range(spring, min(spring + K.CHOSEN_KEYSTONE + 1, walk[x] - 1)):
                    for z in range(W):
                        want = norm(sw.get(x - b0, y - spring + R_SPRING(), z))
                        self.assertEqual(norm(w.get(x + ox, y, z)), want, (x + ox, y, z))
        # every block away from the openings is the four-centred build's
        spans = [(b0 - 1, b1 + 1, sp, sp + K.CHOSEN_KEYSTONE) for (b0, b1), sp in zip(bays, info['springs'])]
        keys = set(w.blocks) | set(wt.blocks)
        for (x, y, z) in keys:
            if any(x0 <= x - ox <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in spans):
                continue
            a, b = w.blocks.get((x, y, z)), wt.blocks.get((x, y, z))
            self.assertEqual((a.name, a.props) if a else None, (b.name, b.props) if b else None, (x, y, z))


def R_SPRING():
    import arch_runs as R
    return R.SPRING


def G_para(info, x):
    walk = info['walk']
    return max(walk[n] for n in (x - 1, x, x + 1) if n in walk)


if __name__ == '__main__':
    unittest.main()
