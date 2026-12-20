"""Stone arch bridge on the world grid: the chosen design placed in game.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_grid.py

    out/arch_bridge_grid_short_iso.png          short span, flat deck, from downstream left
    out/arch_bridge_grid_long_iso.png           long span, flat deck, from downstream left
    out/arch_bridge_grid_short_front.png        short span, front elevation, in-game X and Y
    out/arch_bridge_grid_long_stepped_iso.png   long span, stepped deck: the rail steps between posts
    out/arch_bridge_grid_lit_posts.png          close-ups: the four lit-post styles (K.LIT_POSTS)
    out/arch_bridge_grid_fence_materials.png    close-ups: rail and posts in each K.FENCE_MATERIALS block
    out/arch_bridge_grid_fence_deepslate_iso.png  short span with a deepslate-brick rail and posts

The approved bridge (pointed arches, fence parapet) built with
build(..., grid=True, west_x=GRID_WEST_X): the west bank-end post on world
x = 100, a lit fence post on both faces at every world x ending in 0
(POST_GRID = 10) between the bank-end posts, and only the approved rail on the
5s and everywhere else. Each post is in the K.LIT_POST style (stone brick with
a stone-brick wall post by default), the lantern on its top piece. Every other
block is as approved. The World is in world x; info keeps the bridge's local
x, so labels go through at() (world x = local x + info['ox']).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                     # noqa: E402
from arch_bridge import (OUT, ISO_YAW, ISO_PITCH, SC_SHORT, SC_LONG,   # noqa: E402
                         style)
from blockrender import World, render, iso, ortho, L     # noqa: E402

P = 'arch_bridge_grid'
WEST_X = K.GRID_WEST_X   # ESTIMATE (K.GRID_WEST_X): in-game x of the west bank-end post
FRONT_CLIP_Z = -1        # ESTIMATE (view only): front elevation cuts the bank 1 block in front
RULER_STEP = 5           # ESTIMATE (view only): front elevation numbers every world x ending in 0 or 5
GOLD = (196, 150, 40)    # ESTIMATE (view only): guide colour, world x ending in 0 (the posts)
GREY_LINE = (170, 170, 170)   # ESTIMATE (view only): faint guide colour, world x ending in 5 (rail only)
GUIDE_GAP = 0.4          # ESTIMATE (view only): gap between the deck / lantern tops and a guide
GUIDE_LIFT = 1.2         # ESTIMATE (view only): guides run this far above the lanterns (clear of the title)
SC_LIT = 40              # ESTIMATE (view only): px per block, lit-post close-ups
LIT_WIN = 5              # ESTIMATE (view only): each close-up shows world x 110 +/- 5 (rail on 105 and 115)
LIT_GAP = 4              # ESTIMATE (view only): empty columns between the two close-ups of a row
LIT_LEVEL = 3            # ESTIMATE (view only): the right close-up of a row sits this much lower, so the row reads level
LIT_ROW_DY = 10          # ESTIMATE (view only): rows between the top and bottom pair of close-ups
LIT_CUT = 3              # ESTIMATE (view only): close-ups cut this many rows below the walk
LIT_PITCH = 30           # ESTIMATE (view only): close-up pitch
LIT_ORDER = ('stone', 'stone_diorite_top', 'diorite_wall', 'diorite_block')   # 2x2: top row, then bottom
LIT_NAME = {             # label text per K.LIT_POSTS style
    'stone': 'Stone brick + stone-brick wall post',
    'stone_diorite_top': 'Stone brick + diorite wall post',
    'diorite_wall': 'Diorite wall post, both parts',
    'diorite_block': 'Polished diorite block + diorite wall post',
}
FENCE_ORDER = ('stone_brick', 'deepslate_brick', 'polished_deepslate', 'cobbled_deepslate',
               'deepslate_tile', 'tuff_brick', 'polished_blackstone_brick', 'andesite', 'diorite')
FENCE_COLS = 2           # ESTIMATE (view only): fence-material close-ups 2 across (labels left and right), 5 rows
FENCE_SHOW = 'deepslate_brick'   # ESTIMATE (view only): the material shown on the whole short span
FENCE_NAME = {           # label text per K.FENCE_MATERIALS name
    'stone_brick': 'Stone brick wall',
    'deepslate_brick': 'Deepslate brick wall',
    'polished_deepslate': 'Polished deepslate wall',
    'cobbled_deepslate': 'Cobbled deepslate wall',
    'deepslate_tile': 'Deepslate tile wall',
    'diorite': 'Diorite wall',
    'tuff_brick': 'Tuff brick wall',
    'polished_blackstone_brick': 'Polished blackstone brick wall',
    'andesite': 'Andesite wall',
}
yfmt = lambda y: f'y{y}'                                 # design y == in-game y   # noqa: E731


def at(info, x, y, z):
    """A point at local x (fractional ok) -> world x."""
    return (x + info['ox'], y, z)


def wx_local(info, wx):
    return wx - info['ox']


def para_y(info, x):
    """Parapet (rail) level of local column x."""
    return max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])


def custom_fence(info):
    return info['fence_material'] != 'stone_brick'


def post_desc(info):
    """How a grid post is built, for labels and notes."""
    if custom_fence(info):
        return f'{FENCE_NAME[info["fence_material"]].lower()} post, {K.FENCE_POST_H} high'
    return LIT_NAME[info['lit_post']].lower()


def rail_desc(info):
    if custom_fence(info):
        return f'{FENCE_NAME[info["fence_material"]].lower()} rail'
    return 'approved stone-brick wall rail'


def post_label(info, wx, side, z=0, text=None):
    x = wx_local(info, wx)
    assert x in info['posts'], wx
    return L(text or f'Post on x = {wx}: {post_desc(info)}, lantern',
             at(info, x + 0.5, para_y(info, x) + 2.4, z), side)


def rail_label(info, wx, side, z=0):
    x = wx_local(info, wx)
    assert x not in info['posts'], wx
    return L(f'x = {wx}: no post, just the {rail_desc(info)}',
             at(info, x + 0.5, para_y(info, x) + 0.6, z), side)


def end_label(info, end, side, z=0.5):
    x = info['xa'] if end == 'west' else info['xb']
    wx = x + info['ox']
    lamp = 'lantern as approved' + ('' if wx % K.LIGHT_GRID == 0 else ' (not on a 0: pending Derek)')
    return L(f'{end.capitalize()} bank-end post on x = {wx}: {lamp}',
             at(info, x + 0.5, info['walk'][x] + K.END_POST_H + 0.4, z), side)


def sub(info, w):
    ox = info['ox']
    posts = [wx for _, wx, _ in info['grid_posts']]
    deck = (f'stepped deck, crown +{info["crown"]}' if info['stepped']
            else f'flat deck, walking level y={info["walk0"]}')
    return (f'Bank-end posts on world x = {info["xa"] + ox} and {info["xb"] + ox} (as approved, '
            f'lanterns kept); a post with a lantern on both faces only at x ending in 0 between '
            f'them (x = {", ".join(map(str, posts))}), none on the 5s; post style '
            f'{post_desc(info)} ({"FENCE_MATERIAL" if custom_fence(info) else "LIT_POST"}).\n'
            f'{"Rail: " + rail_desc(info) + "; everything else" if custom_fence(info) else "Everything else"}'
            f' as approved: pointed arches, '
            f'{"" if custom_fence(info) else "stone-brick wall rail, "}{deck}; {info["length"]} long; '
            f'{len(w.blocks)} blocks with terrain; all dimensions ESTIMATE')


def guides(info, y_top):
    """Dashed vertical lines through every world-x column ending in 0 (gold: the
    posts) or 5 (faint grey: rail only) between the bank-end posts, in two pieces
    that leave the parapet clear: from the bed up to below the deck, and from
    above the lanterns up GUIDE_LIFT."""
    ox, out = info['ox'], []
    for x in range(info['xa'] + 1, info['xb']):
        wx = x + ox
        if wx % RULER_STEP:
            continue
        col = GOLD if wx % K.POST_GRID == 0 else GREY_LINE
        deck = info['walk'][x] - 1                       # paving row
        out.append(((wx + 0.5, K.BED, FRONT_CLIP_Z), (wx + 0.5, deck - GUIDE_GAP, FRONT_CLIP_Z), col))
        out.append(((wx + 0.5, y_top + GUIDE_GAP, FRONT_CLIP_Z),
                    (wx + 0.5, y_top + GUIDE_LIFT, FRONT_CLIP_Z), col))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    W = K.DECK_W

    # --- short span, flat deck
    w, info = K.build(K.short(), grid=True, west_x=WEST_X)
    b0, b1 = info['bays'][0]
    render(w, fl, f'{OUT}/{P}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span on the world grid: posts with lanterns only on the 0s',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               rail_label(info, WEST_X + 5, 'left'),
               post_label(info, WEST_X + 10, 'left'),
               rail_label(info, WEST_X + 15, 'right'),
               post_label(info, WEST_X + 20, 'right', z=W - 0.5,
                          text=f'Upstream face: the same posts (x = {WEST_X + 20} shown)'),
               post_label(info, WEST_X + 20, 'right'),
               end_label(info, 'east', 'right'),
           ])

    # --- short span, front elevation with the in-game rulers
    y_top = info['walk0'] + K.END_POST_H + 1                 # top of the lanterns
    render(w, ortho('front'), f'{OUT}/{P}_short_front.png', style=style, scale=SC_SHORT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=guides(info, y_top),
           title='Short span on the grid: front elevation, in-game X and Y',
           note=('Dashed: world x ending in 0 (gold: the posts, each with a lantern) and in 5 '
                 '(faint grey: rail only, no post), stopped short of the parapet.\n' + sub(info, w)),
           labels=[
               L(f'West bank-end post on x = {WEST_X}', at(info, info['xa'] + 0.5,
                 info['walk0'] + K.END_POST_H + 0.4, 0), 'left'),
               L(f'x = {WEST_X + 5}: rail only',
                 at(info, wx_local(info, WEST_X + 5) + 0.5, info['walk0'] + 0.6, 0), 'left'),
               post_label(info, WEST_X + 10, 'left', text=f'Post on x = {WEST_X + 10}: lantern'),
               L(f'x = {WEST_X + 15}: rail only',
                 at(info, wx_local(info, WEST_X + 15) + 0.5, info['walk0'] + 0.6, 0), 'right'),
               post_label(info, WEST_X + 20, 'right', text=f'Post on x = {WEST_X + 20}: lantern'),
               L(f'East bank-end post on x = {info["xb"] + info["ox"]} (pending Derek)',
                 at(info, info['xb'] + 0.5, info['walk0'] + K.END_POST_H + 0.4, 0), 'right'),
               L(f'Water surface y={K.WATER_SURFACE}',
                 at(info, (b0 + b1) / 2 + 0.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'right'),
           ])

    # --- long span, flat deck
    w, info = K.build(K.long(), grid=True, west_x=WEST_X)
    k = len(info['bays']) // 2
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span on the world grid: posts with lanterns only on the 0s',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               rail_label(info, WEST_X + 5, 'left'),
               post_label(info, WEST_X + 10, 'left'),
               L(f'Pointed arches {", ".join(map(str, info["openings"]))} clear on '
                 f'{len(info["piers"])} piers: as approved',
                 at(info, info['bays'][k][0] + 3.5, info['springs'][k] + info['rises'][k] + 0.5, 0),
                 'right'),
               post_label(info, WEST_X + 50, 'right',
                          text=f'A post with a lantern on every x ending in 0 (x = {WEST_X + 50} shown)'),
               end_label(info, 'east', 'right'),
           ])

    # --- long span, stepped deck: the rail steps where the old step posts were
    w, info = K.build(K.long(), stepped=True, grid=True, west_x=WEST_X)
    s0 = info['steps'][0]
    s_last = info['steps'][-1]
    render(w, fl, f'{OUT}/{P}_long_stepped_iso.png', style=style, scale=SC_LONG,
           title='Long span, stepped deck, on the world grid: the rail steps between posts',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               L(f'Slab step on x = {s0 + info["ox"]}: no post, the rail steps up on a stone-brick block',
                 at(info, s0 + 0.5, info['walk'][s0 + 1] + 0.6, 0), 'left'),
               post_label(info, WEST_X + 10, 'left'),
               L(f'Slab steps over the piers, crown +{info["crown"]}: rail steps with the deck',
                 at(info, info['piers'][1][0] + 0.5, info['walk'][info['piers'][1][0] + 1] + 0.6, 0),
                 'right'),
               post_label(info, WEST_X + 50, 'right',
                          text=f'A post with a lantern on every x ending in 0 (x = {WEST_X + 50} shown)'),
               L(f'Slab step on x = {s_last + info["ox"]}: rail steps down',
                 at(info, s_last + 0.5, info['walk'][s_last - 1] + 0.6, 0), 'right'),
               end_label(info, 'east', 'right'),
           ])

    # --- lit-post close-ups: the short span once per K.LIT_POSTS style, each cut to
    # world x 105..115 around the post on 110 and set out 2x2 (A B over C D)
    pw, lab = World(), []
    cx = WEST_X + 10                                     # the post shown in every close-up
    for k, name in enumerate(LIT_ORDER):
        w, info = K.build(K.short(), grid=True, west_x=WEST_X, lit_post=name)
        yw = info['walk0']
        col, row = k % 2, k // 2
        dx = col * (2 * LIT_WIN + 1 + LIT_GAP)
        dy = -col * LIT_LEVEL - row * LIT_ROW_DY
        for (x, y, z), b in w.blocks.items():
            if abs(x - cx) <= LIT_WIN and 0 <= z <= W - 1 and y >= yw - LIT_CUT:
                pw.blocks[(x + dx, y + dy, z)] = b
        dflt = ' (default)' if name == K.LIT_POST else ''
        y = para_y(info, wx_local(info, cx))
        lab.append(L(f'{chr(65 + k)}. {LIT_NAME[name]}{dflt}',
                     (cx + dx + 0.5, y + dy + 1.5, 0), 'left' if col == 0 else 'right'))
    render(pw, iso('front-left', yaw=ISO_YAW, pitch=LIT_PITCH), f'{OUT}/{P}_lit_posts.png',
           style=style, scale=SC_LIT,
           title='Grid post styles: the post on x = 110, lantern on top (LIT_POST)',
           note=(f'Short span on the grid (west bank-end post on x = {WEST_X}), each copy cut to '
                 f'x = {cx - LIT_WIN}..{cx + LIT_WIN} and {LIT_CUT} rows below the walk: posts only '
                 f'on the 0s, just the rail on {cx - 5} and {cx + 5}. Body at rail level, top piece, '
                 'lantern; A is the default, pending Derek\'s pick. All dimensions ESTIMATE'),
           labels=lab)

    fence_materials(W)


def fence_materials(W):
    """Rail and posts in each K.FENCE_MATERIALS block: close-ups like the
    lit-post sheet, FENCE_COLS across; then one whole short span in
    FENCE_SHOW."""
    pw, lab = World(), []
    cx = WEST_X + 10                                     # the post shown in every close-up
    for k, name in enumerate(FENCE_ORDER):
        w, info = K.build(K.short(), grid=True, west_x=WEST_X, fence_material=name)
        yw = info['walk0']
        col, row = k % FENCE_COLS, k // FENCE_COLS
        dx = col * (2 * LIT_WIN + 1 + LIT_GAP)
        dy = -col * LIT_LEVEL - row * LIT_ROW_DY
        for (x, y, z), b in w.blocks.items():
            if abs(x - cx) <= LIT_WIN and 0 <= z <= W - 1 and y >= yw - LIT_CUT:
                pw.blocks[(x + dx, y + dy, z)] = b
        cur = (' (current: stone-brick rail, lit post as LIT_POST)'
               if name == 'stone_brick' else f', {K.FENCE_POST_H}-high posts')
        y = para_y(info, wx_local(info, cx))
        lab.append(L(f'{k + 1}. {FENCE_NAME[name]}{cur}',
                     (cx + dx + 0.5, y + dy + 1.5, 0), 'left' if col == 0 else 'right'))
    render(pw, iso('front-left', yaw=ISO_YAW, pitch=LIT_PITCH), f'{OUT}/{P}_fence_materials.png',
           style=style, scale=SC_LIT,
           title='Fence materials: rail and post in one wall block (FENCE_MATERIAL)',
           note=(f'Short span on the grid (west bank-end post on x = {WEST_X}), each copy cut to '
                 f'x = {cx - LIT_WIN}..{cx + LIT_WIN} and {LIT_CUT} rows below the walk: the post '
                 f'on {cx} ({K.FENCE_POST_H} walls of the rail\'s block, lantern on top, no full '
                 f'block), just the rail on {cx - 5} and {cx + 5}. 1 is the current fence; '
                 'pending Derek\'s pick. All dimensions ESTIMATE'),
           labels=lab)

    # --- one whole short span in FENCE_SHOW
    w, info = K.build(K.short(), grid=True, west_x=WEST_X, fence_material=FENCE_SHOW)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_fence_deepslate_iso.png',
           style=style, scale=SC_SHORT,
           title=f'Short span on the world grid: {FENCE_NAME[FENCE_SHOW].lower()} rail and posts',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               rail_label(info, WEST_X + 5, 'left'),
               post_label(info, WEST_X + 10, 'left'),
               rail_label(info, WEST_X + 15, 'right'),
               post_label(info, WEST_X + 20, 'right', z=W - 0.5,
                          text=f'Upstream face: the same posts (x = {WEST_X + 20} shown)'),
               post_label(info, WEST_X + 20, 'right'),
               end_label(info, 'east', 'right'),
           ])


if __name__ == '__main__':
    main()
