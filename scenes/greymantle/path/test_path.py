"""Path checks: the path is 5 wide (USER) with a 3-wide walk (USER) and one edge row each
side, on straights at any heading; every row is flush (no curb, no height change across
the path, half steps right across it); there are no fences or railings (the only wall
blocks are the lone post shafts); light posts stand only on edge rows, on world lines
ending in 0 (USER), a pair across the path as on the bridge, and never on the walk; every
stage lays the same cells (USER: 1 dirt path only and 2 cobblestone only, each with a
torch standing on the ground on every future post spot; 3 the full build with the
lantern posts), and no stage has a fence; junctions keep each walk open; the landing
takes the 4-wide stairs (USER) onto walk; the finished walk is the randomised chevron the user picked (no
straight lines: never 3 of one block or 4 of one look in a row, with the chevron bias
still there), its edge rows the bridge's stone bricks with chiseled inlays on the 5s; its
post is the bridge's lantern post; the path lines up row for row with the chosen final
bridge deck (PR 114) at the same level and carries its 0-line lantern rhythm on, and the
bridge itself is built by its own, unchanged builder in grid mode; every block exports.

    python -m unittest scenes/greymantle/path/test_path.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))

import path as S          # noqa: E402
import path_kit as K      # noqa: E402

_CACHE = {}
BRICKS = {n for n, _ in S.A.WEATHER}    # the bridge's weathered stone-brick mix


def family(name):
    """A block name with the bridge's weathering folded back to stone bricks."""
    return 'stone_bricks' if name in BRICKS else name


def built(stage):
    if stage not in _CACHE:
        _CACHE[stage] = S.build(stage)
    return _CACHE[stage]


class Rules(unittest.TestCase):
    def test_widths(self):
        self.assertEqual((K.WIDTH, K.WALK_W, K.EDGE_W), (5, 3, 1))
        self.assertEqual(S.A.DECK_W, K.WIDTH)            # the stone arch deck's width
        self.assertEqual(S.A.WALK_W, K.WALK_W)

    def test_straight_rows(self):
        for wp in ([(0, 0), (12, 0)], [(0, 0), (0, -12)]):
            lay = K.Layout(paths=[K.Path('t', wp)])
            edge, walk = lay.edge_cells(), lay.walk_cells()
            axis = 0 if wp[1][0] else 1
            for v in range(1, 12):
                row = sorted(c for c in lay.cells() if c[axis] == v * (1 if axis == 0 else -1))
                self.assertEqual(len(row), 5)
                kinds = ['e' if c in edge else 'w' for c in row]
                self.assertEqual(kinds, ['e', 'w', 'w', 'w', 'e'])
                ker = ['k' if c in lay.kerb_cells() else '.' for c in row if c in walk]
                self.assertEqual(ker, ['k', '.', 'k'])

    def test_diagonal_walk_is_closed(self):
        """A 45-degree run: every walk cell's 4 neighbours are path (walk or edge), so
        the edge row is unbroken."""
        lay = K.Layout(paths=[K.Path('t', [(0, 0), (12, 12)], open_end=False)])
        cells = lay.cells()
        for (x, z) in lay.walk_cells():
            if 1 < x < 11 and 1 < z < 11:
                for a, b in K.DIRS:
                    self.assertIn((x + a, z + b), cells, (x, z))

    def test_centreline_four_connected(self):
        for p in S.layout().paths:
            for a, b in zip(p.cells, p.cells[1:]):
                self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1, p.name)

    def test_showcase_straights(self):
        lay = S.layout()
        edge, walk = lay.edge_cells(), lay.walk_cells()
        for x in range(-11, -1):               # the crossing's west branch
            self.assertEqual([(x, z) in edge for z in range(13, 20)],
                             [False, True, False, False, False, True, False])
            self.assertEqual(sum((x, z) in walk for z in range(13, 20)), 3)
        for x in list(range(9, 14)) + list(range(26, 30)) + list(range(35, S.PATH_END_X + 1)):
            col = [z for z in range(-6, 3) if (x, z) in lay.cells()]
            self.assertEqual(col, list(range(S.RUN_Z - 2, S.RUN_Z + 3)), x)


class Flush(unittest.TestCase):
    def test_no_height_change_across(self):
        """Across every straight section of the showcase all five cells stand at the
        same level, slab or no slab."""
        for stage in S.STAGE_NAMES:
            w, lay, info = built(stage)
            for p in lay.paths:
                for (x, z), (dx, dz) in zip(p.cells, p.steps):
                    px, pz = -dz, dx
                    row = [(x + k * px, z + k * pz) for k in range(-2, 3)]
                    if not all(c in info['cells'] for c in row):
                        continue
                    lv = {S.height(*c) + (0.5 if c in info['slabs'] else 0) for c in row}
                    self.assertEqual(len(lv), 1, (stage, p.name, (x, z), lv))

    def test_surface_on_ground(self):
        """Every path block's top is the walking level (nothing raised but slabs/posts)."""
        w, lay, info = built('finished')
        for (x, z) in info['cells']:
            h = S.height(x, z)
            self.assertIsNotNone(w.get(x, h - 1, z))
            above = w.get(x, h, z)
            if (x, z) in info['posts']:
                self.assertEqual(family(above.name), K.POST[0])
            elif (x, z) in info['slabs']:
                self.assertTrue(above.name.endswith('_slab'))
                self.assertEqual(above.props.get('half'), 'bottom')
            else:
                self.assertIsNone(above, (x, z))

    def test_no_fences_or_railings(self):
        """No fence anywhere on the path, in any stage; the only wall blocks are the post
        shafts (two blocks, walking level + 1 and + 2, on a post cell, under the lantern),
        and no two posts touch, so no wall block can join another into a railing (the
        bridge's wall rail and block posts are its railing and stay on the bridge)."""
        for stage in K.STAGES:
            self._no_fences(*built(stage))

    def _no_fences(self, w, lay, info):
        for (x, z) in info['cells']:
            h = S.height(x, z)
            for y in range(h - 1, h + K.POST_H + 1):
                b = w.get(x, y, z)
                if b is not None:
                    self.assertNotIn('fence', b.name)
                    if b.name.endswith('_wall'):
                        self.assertIn((x, z), info['posts'])
                        self.assertIn(y - h, range(S.A.LANTERN_POST_BODY, K.POST_H))
                        self.assertEqual(w.get(x, h + K.POST_H, z).name, K.LIGHT)
        for a in info['posts']:
            for b in info['posts']:
                if a != b:
                    self.assertGreater(K._cheb(a, b), 1, (a, b))

    def test_no_curb_outside(self):
        """Nothing stands on the ground next to the path."""
        w, lay, info = built('finished')
        cells = info['cells'] | lay.fixed
        ring = {(x + a, z + b) for (x, z) in info['cells'] for a in (-1, 0, 1)
                for b in (-1, 0, 1)} - cells
        for (x, z) in ring:
            if S.BRIDGE_XA - 1 <= x <= S.BRIDGE_XB + 1:
                continue                       # the bridge's own masonry
            self.assertIsNone(w.get(x, S.height(x, z), z), (x, z))

    def test_slope_rule(self):
        lay = S.layout()
        cells = lay.cells()
        for (x, z) in cells:
            for a, b in K.DIRS:
                n = (x + a, z + b)
                if n in cells:
                    self.assertLessEqual(abs(S.height(*n) - S.height(x, z)), 1)


class Posts(unittest.TestCase):
    def test_posts_only_on_edge(self):
        w, lay, info = built('finished')
        self.assertTrue(info['posts'])
        self.assertLessEqual(info['posts'], info['edge'])
        self.assertFalse(info['posts'] & info['walk'])

    def test_post_design(self):
        """Every path post, the junction and landing posts too, is exactly what the
        bridge's own lantern-post builder lays on that cell."""
        w, lay, info = built('finished')
        for (x, z) in info['posts']:
            h = S.height(x, z)
            ref = S.World()
            S.A._lantern_post(ref, x, h, z)
            got = [(w.get(x, h + i, z).name, w.get(x, h + i, z).props) for i in range(K.POST_H + 1)]
            want = [(ref.get(x, h + i, z).name, ref.get(x, h + i, z).props) for i in range(K.POST_H + 1)]
            self.assertEqual(got, want, (x, z))
            self.assertEqual([family(n) for n, _ in got], list(K.POST) + [K.LIGHT])
            self.assertIsNone(w.get(x, h + K.POST_H + 1, z))

    def test_line_posts_on_tens(self):
        lay = S.layout()
        special = set(lay.pad_posts)
        for jc, kind in lay.junctions.items():
            special |= set(lay.junction_posts(jc, kind))
        for (x, z) in lay.post_cells() - special:
            self.assertTrue(x % 10 == 0 or z % 10 == 0, (x, z))

    def test_expected_line_posts(self):
        posts = S.layout().post_cells()
        for c in [(10, 0), (10, -4), (20, -4), (20, 0), (-10, 14), (-10, 18), (10, 14),
                  (10, 18), (0, 10), (4, 10), (40, -4), (40, 0), (100, -4), (100, 0)]:
            self.assertIn(c, posts)              # pairs, as the bridge's lantern posts
        for x in (S.BRIDGE_XA, S.BRIDGE_XB):     # the bridge's bank-end posts' lines
            self.assertNotIn((x, 0), posts)
            self.assertNotIn((x, -4), posts)

    def test_pairs_follow_the_bridge(self):
        """The bridge has a lantern post on both faces at every x ending in 0; the path
        defaults to a pair on every line too."""
        self.assertTrue(K.POST_PAIRS)
        b, binfo = S.bridge_world()
        lit = [wx for _, wx, l in binfo['grid_posts'] if l]
        self.assertEqual(lit, [S.BRIDGE_LANTERN_X, S.BRIDGE_LANTERN_X + 10, S.BRIDGE_LANTERN_X + 20])
        w = built('finished')[0]
        for wx in lit:
            for z in (S.DECK_Z0, S.DECK_Z0 + S.A.DECK_W - 1):
                self.assertEqual(w.get(wx, K.POST_H, z).name, K.LIGHT, (wx, z))

    def test_junction_posts(self):
        posts = S.layout().post_cells()
        cx, cz = S.CROSS
        for c in [(cx - 2, cz - 2), (cx + 2, cz - 2), (cx - 2, cz + 2), (cx + 2, cz + 2)]:
            self.assertIn(c, posts)
        tx, tz = S.TEE
        for c in [(tx - 2, tz + 2), (tx + 2, tz + 2), (tx, tz - 2)]:
            self.assertIn(c, posts)

    def test_lights_per_stage(self):
        """Stages 1 and 2 are lit by torches only, each standing straight on its path cell
        (nothing under it but the path block) on a future post spot; no posts before
        stage 3; stage 3 has the lantern posts and no torches."""
        posts = built('finished')[2]['posts']
        self.assertTrue(posts)
        for stage, ground in (('dirt', 'dirt_path'), ('paved', 'cobblestone')):
            w, lay, info = built(stage)
            self.assertFalse(info['posts'], stage)
            self.assertEqual(info['torches'], posts, stage)
            self.assertEqual({c for c, b in ((p[::2], b) for p, b in w.items())
                              if b.name == K.TORCH}, posts, stage)
            self.assertFalse(any(b.name in (K.LIGHT, K.POST[0], K.POST[-1])
                                 for p, b in w.items() if p[::2] in info['cells']), stage)
            for (x, z) in info['torches']:
                h = S.height(x, z)
                self.assertIn((x, z), info['edge'])
                self.assertEqual(w.get(x, h - 1, z).name, ground, (stage, x, z))
                self.assertEqual(w.get(x, h, z).name, K.TORCH, (stage, x, z))
                self.assertIsNone(w.get(x, h + 1, z))
        w, lay, info = built('finished')
        self.assertFalse(info['torches'])
        self.assertFalse(any(b.name == K.TORCH for _, b in w.items()))

    def test_posts_are_the_lantern_posts(self):
        """Stage 3's posts: the bridge's lantern post on every post spot."""
        w, lay, info = built('finished')
        self.assertEqual(info['posts'], lay.post_cells())
        for (x, z) in info['posts']:
            h = S.height(x, z)
            self.assertEqual([family(w.get(x, h + i, z).name) for i in range(K.POST_H)],
                             list(K.POST), (x, z))
            self.assertEqual(w.get(x, h + K.POST_H, z).name, K.LIGHT)


class Stages(unittest.TestCase):
    def test_same_cells_every_stage(self):
        ref = built('finished')[2]
        for stage in ('dirt', 'paved'):
            info = built(stage)[2]
            self.assertEqual(info['cells'], ref['cells'])
            self.assertEqual(info['edge'], ref['edge'])

    def test_three_stages(self):
        self.assertEqual(list(K.STAGES), ['dirt', 'paved', 'finished'])
        self.assertEqual(S.STAGE_NAMES, list(K.STAGES))

    def test_stage_materials(self):
        """USER: stage 1 is dirt path only, stage 2 cobblestone only, on every cell (walk
        and edge rows, on the ground and in the half steps); no inlays or chiseled centres
        before stage 3."""
        for stage, block, slab in (('dirt', 'dirt_path', None),
                                   ('paved', 'cobblestone', 'cobblestone_slab')):
            w, lay, info = built(stage)
            self.assertEqual(set(info['surface'].values()), {block}, stage)
            on_path = {w.get(x, S.height(x, z) - 1, z).name for (x, z) in info['cells']}
            self.assertEqual(on_path, {block}, stage)
            self.assertFalse(info['inlays'])
            if slab:
                self.assertTrue(info['slabs'])
                self.assertEqual(set(info['slabs'].values()), {slab})
            else:
                self.assertFalse(info['slabs'])

    def test_same_cells_every_edge_option(self):
        ref = S.layout().cells()
        for key in K.EDGES:
            w = S.World()
            info = K.build(w, S.layout(), 'finished', S.height, edge=key)
            self.assertEqual(info['cells'], ref)
            self.assertEqual({info['surface'][c] for c in info['edge'] - info['inlays']},
                             {K.EDGES[key]['block']})

    def test_finished_matches_bridge(self):
        """The finished path's edge rows are the bridge deck's face-row stone bricks (the row
        its posts stand on) with chiseled inlays (its keystone block); every walk block is
        one of the walk mix, all of them blocks the bridge uses or plain andesite."""
        info = built('finished')[2]
        R = S.A.PALETTE
        F = K.STAGES['finished']
        self.assertEqual(F['edge'], R['wall'])
        self.assertEqual(K.EDGES[K.EDGE]['block'], R['wall'])
        self.assertEqual({info['surface'][c] for c in info['edge'] - info['inlays']}, {R['wall']})
        self.assertEqual({info['surface'][c] for c in info['inlays']}, {R['feature']})
        self.assertEqual(F['inlay'], R['feature'])
        self.assertEqual(F['junction_centre'], R['feature'])
        self.assertNotIn('polished_diorite', set(info['surface'].values()))
        mix = {n for m in K.WALK_MIX.values() for n, _ in m}
        bridge = set(R.values()) | {n for n, _ in S.A.WEATHER}
        self.assertLessEqual(mix - bridge, {'andesite'})
        for c in info['walk']:
            self.assertIn(info['surface'][c], mix | {R['feature']}, c)
        for key, E in K.EDGES.items():           # every edge option is a bridge block
            used = bridge | {'deepslate_bricks'}
            self.assertIn(E['block'], used, key)

    def test_post_is_the_bridge_lantern_post(self):
        """The path's post is block for block the bridge's grid lantern post (a stone
        brick, two stone-brick walls, a lantern), as the bridge lays it in the showcase."""
        R = S.A.PALETTE
        self.assertEqual(K.POST, (R['wall'],) * S.A.LANTERN_POST_BODY
                         + (R[S.A.LANTERN_POST_TOP],) * S.A.LANTERN_POST_TOP_N)
        self.assertEqual(K.POST, ('stone_bricks',) + ('stone_brick_wall',) * 2)
        self.assertEqual(K.LIGHT, R['light'])
        self.assertEqual(K.POST_H, 3)           # lantern at walking level + 3
        w = built('finished')[0]
        for wx in (S.BRIDGE_LANTERN_X, S.BRIDGE_LANTERN_X + 10):
            for z in (S.DECK_Z0, S.DECK_Z0 + S.A.DECK_W - 1):
                got = [family(w.get(wx, i, z).name) for i in range(K.POST_H + 1)]
                self.assertEqual(got, list(K.POST) + [K.LIGHT], (wx, z))
                self.assertEqual(family(w.get(wx, -1, z).name), K.STAGES['finished']['edge'])


class Junctions(unittest.TestCase):
    def test_walk_open_through_crossing(self):
        lay = S.layout()
        walk = lay.walk_cells()
        cx, cz = S.CROSS
        for k in range(-4, 5):
            for o in (-1, 0, 1):
                self.assertIn((cx + o, cz + k), walk)
                self.assertIn((cx + k, cz + o), walk)

    def test_tee_mouth_open(self):
        lay = S.layout()
        walk = lay.walk_cells()
        tx, tz = S.TEE
        for o in (-1, 0, 1):
            for z in range(tz - 1, tz + 5):
                self.assertIn((tx + o, z), walk)
        self.assertIn((tx, tz - 2), lay.edge_cells())   # the far edge row carries on


class Landing(unittest.TestCase):
    def test_stairs_land_on_walk(self):
        lay = S.layout()
        walk = lay.walk_cells()
        for x in range(S.GATE_X0, S.GATE_X0 + S.STAIR_W):
            self.assertIn((x, S.LANDING_Z1), walk)
        x0, x1, z0, z1 = lay.pad
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (K.WIDTH + 2, S.LANDING_D))

    def test_path_leaves_pad(self):
        lay = S.layout()
        edge, walk = lay.edge_cells(), lay.walk_cells()
        z = S.LANDING_Z0 - 1
        self.assertEqual([(x, z) in edge for x in range(S.PATH_X - 2, S.PATH_X + 3)],
                         [True, False, False, False, True])
        self.assertEqual([(x, S.LANDING_Z0) in walk for x in range(S.PATH_X - 2, S.PATH_X + 3)],
                         [False, True, True, True, False])


class BridgeHead(unittest.TestCase):
    def test_rows_line_up_with_deck(self):
        """The path's last column covers exactly the deck's five rows: edge rows on the
        parapet rows, the walk on the deck walk."""
        lay = S.layout()
        x = S.PATH_END_X
        col = sorted(z for (cx, z) in lay.cells() if cx == x)
        self.assertEqual(col, list(range(S.DECK_Z0, S.DECK_Z0 + S.A.DECK_W)))
        self.assertEqual({z for z in col if (x, z) in lay.edge_cells()},
                         {S.DECK_Z0, S.DECK_Z0 + S.A.DECK_W - 1})

    def test_meets_deck_level(self):
        """The path's last column, both ends, is at the deck's walking level, and the
        deck's surface (both edge rows, kerbs, paving) is the path's rows' blocks below."""
        w, lay, info = built('finished')
        for x in (S.PATH_END_X, S.BRIDGE_XB + 1):
            for z in range(S.DECK_Z0, S.DECK_Z0 + S.A.DECK_W):
                self.assertEqual(S.height(x, z), 0, (x, z))
        R = S.A.PALETTE
        got = [w.get(S.BRIDGE_XA + 2, -1, z).name for z in range(S.DECK_Z0 + 1, S.DECK_Z0 + 4)]
        self.assertEqual(got, [R['kerb'], R['pave'], R['kerb']])

    def test_bridge_unchanged(self):
        """The showcase's bridge is the final bridge (PR 114: castle-wall body, 20-block
        bays, flush 5-wide parapet, the chosen arch) exactly as arch_kit.build lays it in grid
        mode with its west bank-end post on an odd 10-line, moved into place: every block
        but the approach lane the path paves over."""
        w, lay, info = built('finished')
        self.assertEqual(S.BRIDGE_KW, dict(body='wall', bay=20, parapet_out='flush', arch20='chosen'))
        b, binfo = S.bridge_world()
        self.assertEqual((binfo['body'], binfo['bay'], binfo['parapet_out'], binfo['arch_profile'],
                          binfo['grid']), ('wall', 20, 'flush', 'chosen', True))
        self.assertEqual(S.BRIDGE_XA % 20, 10)      # bank ends on odd 10s, buttresses on the 20s
        self.assertEqual((binfo['xa'] + binfo['ox'], binfo['xb'] + binfo['ox']),
                         (S.BRIDGE_XA, S.BRIDGE_XB))
        self.assertEqual(binfo['walk0'] + S.BRIDGE_Y0, 0)   # its walk level on the path's
        ref, _ = S.A.build(S.A.short(body='wall', bay=20), grid=True, west_x=S.BRIDGE_WEST_X,
                           body='wall', bay=20, parapet_out='flush', arch20='chosen')
        self.assertEqual({p: (k.name, k.props) for p, k in b.items()},
                         {p: (k.name, k.props) for p, k in ref.items()})
        cells = info['cells']
        n = 0
        for pos, blk in b.items():
            x, y, z = S.to_showcase(*pos)
            if (x, z) in cells:
                continue                       # the approach lane the path paves over
            got = w.get(x, y, z)
            self.assertIsNotNone(got, (x, y, z))
            self.assertEqual((got.name, got.props), (blk.name, blk.props), (x, y, z))
            n += 1
        self.assertGreater(n, 1000)


class Walk(unittest.TestCase):
    """The finished walk: the user's chevron, more random, with no straight lines."""

    def test_no_straight_lines(self):
        """Nowhere on the walk are 3 of one block, or 4 of one look, in a row along x or z
        (so no kerb rows, no centre stripe, no cross bands)."""
        info = built('finished')[2]
        self.assertEqual(K.runs(info['surface'], info['walk']), [])
        self.assertEqual(K.RULES, ((K._same, 3), (K.look, 4)))

    def test_no_straight_lines_anywhere(self):
        """The same on long test runs at every heading, and through a bend."""
        for wp in ([(0, 0), (60, 0)], [(0, 0), (0, -60)], [(0, 0), (30, 30)],
                   [(0, 0), (20, 0), (20, 20)]):
            lay = K.Layout(paths=[K.Path('t', wp)])
            w = S.World()
            info = K.build(w, lay, 'finished', lambda x, z: 0)
            self.assertEqual(K.runs(info['surface'], info['walk']), [], wp)
            self.assertGreaterEqual(len({info['surface'][c] for c in info['walk']}), 5, wp)

    def test_chevron_shows(self):
        """The chevron bias survives the mix: dark-band cells are mostly smooth andesite,
        light-band cells mostly brick, and the bands alternate every CHEVRON_BAND along a
        straight run, less one per block out from the centre line (Vs)."""
        info = built('finished')[2]
        share = {}
        for b in ('dark', 'light'):
            cs = [c for c, v in info['bands'].items() if v == b]
            self.assertGreater(len(cs), 100)
            share[b] = sum(K.look(info['surface'][c]) == 'smooth' for c in cs) / len(cs)
        self.assertGreater(share['dark'], 0.55)
        self.assertLess(share['light'], 0.3)
        lay = K.Layout(paths=[K.Path('t', [(0, 0), (12, 0)])])
        bands = lay.bands()
        for x in range(1, 10):
            self.assertEqual(bands[(x, 0)], ('dark', 'light')[(x // K.CHEVRON_BAND) % 2])
            self.assertEqual(bands[(x, 1)], bands[(x, -1)])          # symmetric about the line
            self.assertEqual(bands[(x + 1, 1)], bands[(x, 0)])       # one behind per block out

    def test_deterministic(self):
        a = K.build(S.World(), S.layout(), 'finished', S.height)['surface']
        self.assertEqual(a, built('finished')[2]['surface'])

    def test_walk_slabs_match(self):
        """A half step on a walk cell is its own block's slab."""
        info = built('finished')[2]
        n = 0
        for c, slab in info['slabs'].items():
            if c in info['walk'] and info['roles'][c] in ('kerb', 'centre'):
                self.assertEqual(slab, K.SLAB_FOR[info['surface'][c]], c)
                n += 1
        self.assertGreater(n, 5)

    def test_inlays(self):
        """Chiseled inlays, flush, on both edge rows where a run crosses a line ending in 5."""
        w, lay, info = built('finished')
        for c in [(-5, 14), (-5, 18), (0, 5), (4, 5), (15, -4), (15, 0), (25, -4), (25, 0),
                  (30, 5), (34, 5), (45, -4), (45, 0), (95, -4), (95, 0)]:
            self.assertIn(c, info['inlays'])
        self.assertLessEqual(info['inlays'], info['edge'])
        self.assertFalse(info['inlays'] & info['posts'])
        for (x, z) in info['inlays']:
            self.assertTrue(x % 10 == 5 or z % 10 == 5, (x, z))
            self.assertEqual(w.get(x, S.height(x, z) - 1, z).name, 'chiseled_stone_bricks')
        self.assertFalse(built('paved')[2]['inlays'])

    def test_junction_centres_chiseled(self):
        info = built('finished')[2]
        for c in (S.CROSS, S.TEE):
            self.assertEqual(info['surface'][c], 'chiseled_stone_bricks')


class Export(unittest.TestCase):
    def test_every_block_exports(self):
        from blockrender.states import Mapper
        for stage in K.STAGES:
            w = built(stage)[0]
            m = Mapper(w)
            for pos, b in w.items():
                self.assertIsNotNone(m.state(pos), (stage, pos, b.name))
            self.assertFalse(m.unmapped, stage)


if __name__ == '__main__':
    unittest.main()
