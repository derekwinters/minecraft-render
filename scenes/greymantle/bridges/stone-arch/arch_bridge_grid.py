"""Stone arch bridge on the world grid: the chosen design placed in game.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_grid.py

    out/arch_bridge_grid_short_iso.png          short span, flat deck, from downstream left
    out/arch_bridge_grid_long_iso.png           long span, flat deck, from downstream left
    out/arch_bridge_grid_short_front.png        short span, front elevation, in-game X and Y
    out/arch_bridge_grid_long_stepped_iso.png   long span, stepped deck: the rail steps between posts
    out/arch_bridge_grid_lit_posts.png          close-up: the two lit-post options (LIT_POST_TOP)

The approved bridge (pointed arches, fence parapet) built with
build(..., grid=True, west_x=GRID_WEST_X): the west bank-end post on world
x = 100, a fence post on both faces at every world x divisible by POST_GRID
between the bank-end posts, a lantern only on those divisible by LIGHT_GRID,
standing on a thin wall post (K.LIT_POST_TOP, stone-brick wall by default).
Every other block is as approved. The World is in world x; info keeps the
bridge's local x, so labels go through at() (world x = local x + info['ox']).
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
GOLD = (196, 150, 40)    # ESTIMATE (view only): guide colour, world x ending in 0 (lit posts)
GREY_LINE = (120, 120, 120)   # ESTIMATE (view only): guide colour, world x ending in 5
GUIDE_GAP = 0.4          # ESTIMATE (view only): gap between the deck / lantern tops and a guide
GUIDE_LIFT = 1.2         # ESTIMATE (view only): guides run this far above the lanterns (clear of the title)
SC_LIT = 40              # ESTIMATE (view only): px per block, lit-post close-up
LIT_DZ = 9               # ESTIMATE (view only): rows between the two decks of the lit-post close-up
LIT_CUT = 3              # ESTIMATE (view only): close-up cut this many rows below the walk
LIT_PITCH = 30           # ESTIMATE (view only): close-up pitch, enough to separate the two decks
TOP_NAME = {'stone_brick_wall': 'stone-brick wall post', 'diorite_wall': 'diorite wall post'}
yfmt = lambda y: f'y{y}'                                 # design y == in-game y   # noqa: E731


def at(info, x, y, z):
    """A point at local x (fractional ok) -> world x."""
    return (x + info['ox'], y, z)


def wx_local(info, wx):
    return wx - info['ox']


def post_top(info, x):
    """Local x of a grid post -> (y of its lantern centre or slab cap, lit)."""
    lit = (x + info['ox']) % K.LIGHT_GRID == 0
    y = max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])   # parapet level
    return (y + 2.4 if lit else y + 1.3), lit


def lit_label(info, wx, side, z=0, text=None):
    x = wx_local(info, wx)
    y, lit = post_top(info, x)
    assert lit, wx
    top = TOP_NAME[info['lit_top']]
    return L(text or f'Lit post on x = {wx}: stone brick, {top}, lantern',
             at(info, x + 0.5, y, z), side)


def unlit_label(info, wx, side, z=0, text=None):
    x = wx_local(info, wx)
    y, lit = post_top(info, x)
    assert not lit, wx
    return L(text or f'Post on x = {wx}: stone brick, diorite slab cap, no lantern',
             at(info, x + 0.5, y, z), side)


def end_label(info, end, side, z=0.5):
    x = info['xa'] if end == 'west' else info['xb']
    wx = x + info['ox']
    lamp = 'lantern as approved' + ('' if wx % K.LIGHT_GRID == 0 else ' (not on a 0: pending Derek)')
    return L(f'{end.capitalize()} bank-end post on x = {wx}: {lamp}',
             at(info, x + 0.5, info['walk'][x] + K.END_POST_H + 0.4, z), side)


def sub(info, w):
    ox = info['ox']
    posts = [wx for _, wx, _ in info['grid_posts']]
    lit = [wx for _, wx, l in info['grid_posts'] if l]
    deck = (f'stepped deck, crown +{info["crown"]}' if info['stepped']
            else f'flat deck, walking level y={info["walk0"]}')
    return (f'Bank-end posts on world x = {info["xa"] + ox} and {info["xb"] + ox} (as approved, '
            f'lanterns kept); fence posts on both faces at every x divisible by {K.POST_GRID} '
            f'between them (x = {", ".join(map(str, posts))}); lanterns only on x ending in 0 '
            f'(x = {", ".join(map(str, lit))}) on a {TOP_NAME[info["lit_top"]]}.\nEverything else as approved: pointed arches, '
            f'stone-brick wall rail, {deck}; {info["length"]} long; {len(w.blocks)} blocks with '
            'terrain; all dimensions ESTIMATE')


def guides(info, y_top):
    """Dashed vertical lines through every world-x column ending in 5 (grey) or 0
    (gold) between the bank-end posts, in two pieces that leave the posts clear:
    from the bed up to below the deck, and from above the lanterns up GUIDE_LIFT."""
    ox, out = info['ox'], []
    for x in range(info['xa'], info['xb'] + 1):
        wx = x + ox
        if wx % K.POST_GRID:
            continue
        col = GOLD if wx % K.LIGHT_GRID == 0 else GREY_LINE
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
           title='Short span on the world grid: posts on the 5s, lanterns on the 0s',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               unlit_label(info, WEST_X + 5, 'left'),
               L('Rail between posts: stone-brick wall, as approved',
                 at(info, wx_local(info, WEST_X + 7) + 0.5, info['walk0'] + 0.6, 0), 'left'),
               lit_label(info, WEST_X + 10, 'right'),
               unlit_label(info, WEST_X + 15, 'right', z=W - 0.5,
                           text=f'Upstream face: the same posts (x = {WEST_X + 15} shown)'),
               lit_label(info, WEST_X + 20, 'right'),
               end_label(info, 'east', 'right'),
           ])

    # --- short span, front elevation with the in-game rulers
    y_top = info['walk0'] + K.END_POST_H + 1                 # top of the lanterns
    render(w, ortho('front'), f'{OUT}/{P}_short_front.png', style=style, scale=SC_SHORT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % K.POST_GRID == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.LIGHT_GRID,
           guides=guides(info, y_top),
           title='Short span on the grid: front elevation, in-game X and Y',
           note=('Dashed: world x ending in 0 (gold: posts with lanterns) and in 5 (grey: posts '
                 'without), stopped short of the posts.\n' + sub(info, w)),
           labels=[
               L(f'West bank-end post on x = {WEST_X}', at(info, info['xa'] + 0.5,
                 info['walk0'] + K.END_POST_H + 0.4, 0), 'left'),
               unlit_label(info, WEST_X + 5, 'left', text=f'Post on x = {WEST_X + 5}: no lantern'),
               lit_label(info, WEST_X + 10, 'left', text=f'Post on x = {WEST_X + 10}: lantern'),
               unlit_label(info, WEST_X + 15, 'right', text=f'Post on x = {WEST_X + 15}: no lantern'),
               lit_label(info, WEST_X + 20, 'right', text=f'Post on x = {WEST_X + 20}: lantern'),
               L(f'East bank-end post on x = {info["xb"] + info["ox"]} (pending Derek)',
                 at(info, info['xb'] + 0.5, info['walk0'] + K.END_POST_H + 0.4, 0), 'right'),
               L(f'Water surface y={K.WATER_SURFACE}',
                 at(info, (b0 + b1) / 2 + 0.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'right'),
           ])

    # --- long span, flat deck
    w, info = K.build(K.long(), grid=True, west_x=WEST_X)
    k = len(info['bays']) // 2
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span on the world grid: posts on the 5s, lanterns on the 0s',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               unlit_label(info, WEST_X + 5, 'left'),
               L('Rail between posts: stone-brick wall, as approved',
                 at(info, wx_local(info, WEST_X + 7) + 0.5, info['walk0'] + 0.6, 0), 'left'),
               lit_label(info, WEST_X + 10, 'left'),
               L(f'Pointed arches {", ".join(map(str, info["openings"]))} clear on '
                 f'{len(info["piers"])} piers: as approved',
                 at(info, info['bays'][k][0] + 3.5, info['springs'][k] + info['rises'][k] + 0.5, 0),
                 'right'),
               lit_label(info, WEST_X + 50, 'right',
                         text=f'Lanterns on every post ending in 0 (x = {WEST_X + 50} shown)'),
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
               unlit_label(info, WEST_X + 5, 'left'),
               L(f'Slab step on x = {s0 + info["ox"]}: no post, the rail steps up on a stone-brick block',
                 at(info, s0 + 0.5, info['walk'][s0 + 1] + 0.6, 0), 'left'),
               lit_label(info, WEST_X + 10, 'left'),
               L(f'Slab steps over the piers, crown +{info["crown"]}: rail steps with the deck',
                 at(info, info['piers'][1][0] + 0.5, info['walk'][info['piers'][1][0] + 1] + 0.6, 0),
                 'right'),
               lit_label(info, WEST_X + 50, 'right',
                         text=f'Lanterns on every post ending in 0 (x = {WEST_X + 50} shown)'),
               L(f'Slab step on x = {s_last + info["ox"]}: rail steps down',
                 at(info, s_last + 0.5, info['walk'][s_last - 1] + 0.6, 0), 'right'),
               end_label(info, 'east', 'right'),
           ])

    # --- lit-post close-up: the short span twice, terrain trimmed off; the two options
    pw, lab = World(), []
    order = ('stone_brick_wall', 'diorite_wall')         # front, back
    for k, top in enumerate(order):
        w, info = K.build(K.short(), grid=True, west_x=WEST_X, lit_top=top)
        dz, ox = k * LIT_DZ, info['ox']
        for (x, y, z), b in w.blocks.items():
            if -1 <= z <= W and info['xa'] - 1 <= x - ox <= info['xb'] + 1:
                pw.blocks[(x, y, z + dz)] = b
        x10 = wx_local(info, WEST_X + 10)
        y10 = post_top(info, x10)[0] - 2.4               # rail level of the lit post
        x15 = wx_local(info, WEST_X + 15)
        dflt = ' (default)' if top == K.LIT_POST_TOP else ''
        lab.append(L(f'{TOP_NAME[top].capitalize()}{dflt} under the lantern, x = {WEST_X + 10}',
                     at(info, x10 + 0.5, y10 + 1.5, dz), 'left'))
        lab.append(L(f'Lit post on x = {WEST_X + 20}: stone brick, {TOP_NAME[top]}, lantern',
                     at(info, wx_local(info, WEST_X + 20) + 0.5, y10 + 1.5, dz), 'right'))
        if k == 0:
            lab.append(L(f'Unlit post on x = {WEST_X + 15}: stone brick, diorite slab cap',
                         at(info, x15 + 0.5, y10 + 1.3, dz), 'right'))
    yw = info['walk0']
    render(pw, iso('front-left', yaw=ISO_YAW, pitch=LIT_PITCH), f'{OUT}/{P}_lit_posts.png',
           style=style, scale=SC_LIT, clip={'y': (yw - LIT_CUT, None)},
           title='Lit grid posts: stone-brick wall post (front) or diorite wall post (back)',
           note=(f'Short span on the grid, west bank-end post on x = {WEST_X}; bridge cut '
                 f'{LIT_CUT} rows below the walk, banks left off. Each lantern stands on a thin '
                 'wall post over the stone-brick post body (no full block); unlit posts keep the '
                 'diorite slab cap. LIT_POST_TOP picks the option; all dimensions ESTIMATE'),
           labels=lab)


if __name__ == '__main__':
    main()
