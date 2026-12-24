"""Stone arch bridge on the world grid with the castle wall's parapet.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_grid.py

    out/arch_bridge_grid_short_iso.png          short span, flat deck, from downstream left
    out/arch_bridge_grid_long_iso.png           long span, flat deck, from downstream left
    out/arch_bridge_grid_short_front.png        short span, front elevation, in-game X and Y
    out/arch_bridge_grid_long_stepped_iso.png   long span, stepped deck: the rail steps between posts
    out/arch_bridge_grid_vs_wall.png            front elevation: the short span under a run of the
                                                wall's proposed parapet, posts on the same x

The approved bridge (pointed arches, fence parapet) built with
build(..., grid=True, west_x=GRID_WEST_X): the west bank-end post on world
x = 100 and, between the bank ends, the castle wall's parapet (the curtain's
wall_rail proposal): the stone-brick wall rail, a block post (one stone
brick in the rail, level with its top) on both faces at every world x ending in 5 and a
lantern post (stone brick, two stone-brick walls, a lantern) at every one
ending in 0. The bank-end posts are lantern posts too (Derek: no
diorite-capped posts at the bank ends). Every other block is as approved.
The World is in world x; info keeps the bridge's local x, so labels go
through at() (world x = local x + info['ox']).

The vs_wall sheet's wall is a stand-in built here from the wall proposal's
block stacks (not from its code): a short run of the buttressed curtain with
the corbelled parapet, the rail and posts, buttresses under the lantern posts
joined to them (a full stone brick for the corbel stair under each post).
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
GOLD = (196, 150, 40)    # ESTIMATE (view only): guide colour, world x ending in 0 (lantern posts)
BLUE_LINE = (110, 135, 175)   # ESTIMATE (view only): guide colour, world x ending in 5 (block posts)
GUIDE_GAP = 0.4          # ESTIMATE (view only): gap between the deck / post tops and a guide
GUIDE_LIFT = 1.2         # ESTIMATE (view only): guides run this far above the lanterns (clear of the title)

# The wall stand-in for the vs_wall sheet (the curtain's buttressed_wallrail proposal)
WALL_X = (WEST_X + 1, WEST_X + 24)   # ESTIMATE (view only): the wall run shown, x 101..124, so its
                         # posts fall on the bridge's (105, 110, 115, 120)
WALL_WALK = 6            # USER (the greymantle wall standard, buildings/curtain.json): walk at g + 6
WALL_THICK = 4           # USER (the greymantle wall standard): 4 thick
WALL_RAIL_ROW = 3        # USER (the greymantle wall standard): inner railing on row 3
BUTTRESS = (WALL_WALK - 1, 2)   # USER (Derek chose 'buttressed'): steps [5, 2], the first solid up
                         # to the corbel under the corbelled parapet
WALL_POST = dict(block_up=1, body_up=1, top_n=2)   # USER via the wall (PR 129; Derek: posts on the 5s
                         # one block, level with the rail): block post one brick at walk + 1 in the rail
                         # line, nothing above; lantern post bricks to walk + 1 (the block post's
                         # body), walls at walk + 2 and walk + 3, lantern at walk + 4
WALL_POST_JOIN = True    # USER via the wall (PR 129, Derek: "the stair under the posts above the buttress
                         # should be a block"): the corbel under each lantern post a full stone brick
WALL_DZ = 2              # ESTIMATE (view only): the wall run set 2 rows back, so its buttresses
                         # stay behind the elevation's cut (z >= FRONT_CLIP_Z)
WALL_LIFT = 3            # ESTIMATE (view only): empty rows between the bridge's lanterns and the wall's foot
yfmt = lambda y: f'y{y}'                                 # design y == in-game y   # noqa: E731

BLOCK_DESC = 'one stone brick in the rail'
LANTERN_DESC = 'stone brick, two stone-brick walls, lantern'


def at(info, x, y, z):
    """A point at local x (fractional ok) -> world x."""
    return (x + info['ox'], y, z)


def wx_local(info, wx):
    return wx - info['ox']


def para_y(info, x):
    """Parapet (rail) level of local column x."""
    return max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])


def lit(info):
    return [wx for _, wx, l in info['grid_posts'] if l]


def blocks(info):
    return [wx for _, wx, l in info['grid_posts'] if not l]


def lantern_label(info, wx, side, z=0, text=None):
    x = wx_local(info, wx)
    assert wx in lit(info), wx
    return L(text or f'Lantern post on x = {wx}: {LANTERN_DESC}',
             at(info, x + 0.5, para_y(info, x) + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 0.4, z), side)


def block_label(info, wx, side, z=0, text=None):
    x = wx_local(info, wx)
    assert wx in blocks(info), wx
    return L(text or f'Block post on x = {wx}: {BLOCK_DESC}',
             at(info, x + 0.5, para_y(info, x) + K.BLOCK_POST_BODY - 0.3, z), side)


def rail_label(info, wx, side, z=0):
    x = wx_local(info, wx)
    assert x not in info['posts'], wx
    return L(f'x = {wx}: stone-brick wall rail (top 1 above the walk)',
             at(info, x + 0.5, para_y(info, x) + 0.6, z), side)


def end_label(info, end, side, z=0.5):
    x = info['xa'] if end == 'west' else info['xb']
    wx = x + info['ox']
    lamp = 'lantern post' + ('' if wx % K.LIGHT_GRID == 0 else ' (not on a 0: pending Derek)')
    return L(f'{end.capitalize()} bank-end post on x = {wx}: {lamp}',
             at(info, x + 0.5, info['walk'][x] + K.END_POST_H + 0.4, z), side)


def sub(info, w):
    ox = info['ox']
    deck = (f'stepped deck, crown +{info["crown"]}' if info['stepped']
            else f'flat deck, walking level y={info["walk0"]}')
    return (f'The castle wall\'s parapet (wall-rail proposal): lantern posts on x = '
            f'{", ".join(map(str, lit(info)))} ({LANTERN_DESC}), block posts on x = '
            f'{", ".join(map(str, blocks(info)))} ({BLOCK_DESC}), both faces; stone-brick wall '
            f'rail between.\nBank-end posts on x = {info["xa"] + ox} and {info["xb"] + ox}: lantern posts '
            f'(east position pending Derek); everything else as approved: pointed arches, {deck}; '
            f'{info["length"]} long; {len(w.blocks)} blocks with terrain; sizes ESTIMATE, post '
            'stacks as the wall')


def guides(info, y_top, x_range=None, z=FRONT_CLIP_Z, gaps=()):
    """Dashed vertical lines through every world-x column ending in 0 (gold:
    lantern posts) or 5 (blue: block posts) between the bank-end posts, in
    pieces that leave the posts clear: from the bed up to below the deck, from
    above the lanterns up GUIDE_LIFT, and any extra (y0, y1) spans in gaps."""
    ox, out = info['ox'], []
    for x in range(info['xa'] + 1, info['xb']):
        wx = x + ox
        if wx % RULER_STEP or (x_range and not x_range[0] <= wx <= x_range[1]):
            continue
        col = GOLD if wx % K.POST_GRID == 0 else BLUE_LINE
        deck = info['walk'][x] - 1                       # paving row
        spans = [(K.BED, deck - GUIDE_GAP), (y_top + GUIDE_GAP, y_top + GUIDE_LIFT)]
        for y0, y1 in list(gaps) or spans:
            out.append(((wx + 0.5, y0, z), (wx + 0.5, y1, z), col))
    return out


def weathered(w, x, y, z):
    K._wall(w, x, y, z)


def wall_standin(w, x0, x1, g):
    """A run of the buttressed curtain with the wall-rail parapet, field face on
    z = 0 toward the viewer (the bridge's frame): body WALL_THICK rows deep
    to the walk, cobble foot, corbelled parapet (upside-down stairs at walk - 1
    on z = -1, the parapet row at walk on z = -1), the stone-brick wall rail
    at walk + 1, block posts on world x ending in 5, lantern posts on 0,
    stepped buttresses under the lantern posts (not on the run's end
    columns), each joined to its post by a full stone brick for the corbel
    (WALL_POST_JOIN), a cobble plinth with a stair cap elsewhere; the inner railing."""
    walk = g + WALL_WALK
    lantern_x = [x for x in range(x0 + 1, x1) if x % K.POST_GRID == 0]
    for x in range(x0, x1 + 1):
        for z in range(WALL_THICK):
            for y in range(g, walk):
                weathered(w, x, y, z)
        w.put(x, g, 0, 'cobblestone')
        w.put(x, walk, WALL_RAIL_ROW, 'stone_brick_wall')          # inner railing
        if WALL_POST_JOIN and x in lantern_x:                      # corbel joined to the post
            weathered(w, x, walk - 1, -1)
        else:
            w.put(x, walk - 1, -1, 'stone_brick_stairs', facing='+z', half='top')   # corbel
        weathered(w, x, walk, -1)                                  # parapet row
        if x % K.POST_GRID == 0:
            for y in range(walk, walk + WALL_POST['body_up'] + 1):
                weathered(w, x, y, -1)
            for k in range(1, WALL_POST['top_n'] + 1):
                w.put(x, walk + WALL_POST['body_up'] + k, -1, 'stone_brick_wall')
            w.put(x, walk + WALL_POST['body_up'] + WALL_POST['top_n'] + 1, -1, 'lantern')
        elif x % K.BLOCK_POST_GRID == 0:
            for y in range(walk, walk + WALL_POST['block_up'] + 1):
                weathered(w, x, y, -1)                     # one brick in the rail line, no cap
        else:
            w.put(x, walk + 1, -1, 'stone_brick_wall')
        if x in lantern_x:                                         # stepped buttress
            for k, h in enumerate(BUTTRESS):
                z = -(k + 1)
                for i in range(h):
                    if i == 0 and h > 1:
                        w.put(x, g + i, z, 'cobblestone')
                    elif i == h - 1 and k > 0:
                        w.put(x, g + i, z, 'stone_brick_stairs', facing='+z')
                    else:
                        weathered(w, x, g + i, z)
        elif x0 < x < x1:                                          # plinth
            w.put(x, g, -1, 'cobblestone')
            w.put(x, g + 1, -1, 'cobblestone_stairs', facing='+z')
    return walk


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    W = K.DECK_W

    # --- short span, flat deck
    w, info = K.build(K.short(), grid=True, west_x=WEST_X)
    b0, b1 = info['bays'][0]
    render(w, fl, f'{OUT}/{P}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span on the world grid: the castle wall\'s rail and posts',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               block_label(info, WEST_X + 5, 'left'),
               lantern_label(info, WEST_X + 10, 'left'),
               rail_label(info, WEST_X + 13, 'right'),
               lantern_label(info, WEST_X + 20, 'right', z=W - 0.5,
                             text=f'Upstream face: the same posts (x = {WEST_X + 20} shown)'),
               block_label(info, WEST_X + 15, 'right'),
               lantern_label(info, WEST_X + 20, 'right'),
               end_label(info, 'east', 'right'),
           ])

    # --- short span, front elevation with the in-game rulers
    y_top = info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1          # top of the lantern posts' lanterns
    render(w, ortho('front'), f'{OUT}/{P}_short_front.png', style=style, scale=SC_SHORT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=guides(info, y_top),
           title='Short span on the grid: front elevation, in-game X and Y',
           note=('Dashed: world x ending in 0 (gold: lantern posts) and in 5 (blue: block posts), '
                 'stopped short of the parapet.\n' + sub(info, w)),
           labels=[
               L(f'West bank-end post on x = {WEST_X}: lantern post', at(info, info['xa'] + 0.5,
                 info['walk0'] + K.END_POST_H + 0.4, 0), 'left'),
               block_label(info, WEST_X + 5, 'left',
                           text=f'Block post on x = {WEST_X + 5}: one stone brick, level with the rail top'),
               lantern_label(info, WEST_X + 10, 'left',
                             text=f'Lantern post on x = {WEST_X + 10}: '
                                  'lantern at walk + 3, as the bank-end posts\''),
               block_label(info, WEST_X + 15, 'right', text=f'Block post on x = {WEST_X + 15}'),
               lantern_label(info, WEST_X + 20, 'right', text=f'Lantern post on x = {WEST_X + 20}'),
               L(f'East bank-end post on x = {info["xb"] + info["ox"]}: lantern post (position pending Derek)',
                 at(info, info['xb'] + 0.5, info['walk0'] + K.END_POST_H + 0.4, 0), 'right'),
               L(f'Water surface y={K.WATER_SURFACE}',
                 at(info, (b0 + b1) / 2 + 0.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'right'),
           ])

    # --- the bridge under a run of the wall's proposed parapet, posts on the same x
    vs_wall(w, info, y_top)

    # --- long span, flat deck
    w, info = K.build(K.long(), grid=True, west_x=WEST_X)
    k = len(info['bays']) // 2
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span on the world grid: the castle wall\'s rail and posts',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               block_label(info, WEST_X + 5, 'left'),
               lantern_label(info, WEST_X + 10, 'left'),
               L(f'Pointed arches {", ".join(map(str, info["openings"]))} clear on '
                 f'{len(info["piers"])} piers: as approved',
                 at(info, info['bays'][k][0] + 3.5, info['springs'][k] + info['rises'][k] + 0.5, 0),
                 'right'),
               block_label(info, WEST_X + 45, 'right',
                           text=f'A block post on every x ending in 5 (x = {WEST_X + 45} shown)'),
               lantern_label(info, WEST_X + 50, 'right',
                             text=f'A lantern post on every x ending in 0 (x = {WEST_X + 50} shown)'),
               end_label(info, 'east', 'right'),
           ])

    # --- long span, stepped deck: the rail steps where the old step posts were
    w, info = K.build(K.long(), stepped=True, grid=True, west_x=WEST_X)
    s0 = info['steps'][0]
    s_last = info['steps'][-1]
    render(w, fl, f'{OUT}/{P}_long_stepped_iso.png', style=style, scale=SC_LONG,
           title='Long span, stepped deck, on the world grid: rail and posts step with the deck',
           note=sub(info, w),
           labels=[
               end_label(info, 'west', 'left'),
               L(f'Slab step on x = {s0 + info["ox"]}: no post, the rail steps up on a stone-brick block',
                 at(info, s0 + 0.5, info['walk'][s0 + 1] + 0.6, 0), 'left'),
               block_label(info, WEST_X + 5, 'left'),
               lantern_label(info, WEST_X + 10, 'left'),
               L(f'Slab steps over the piers, crown +{info["crown"]}: rail steps with the deck',
                 at(info, info['piers'][1][0] + 0.5, info['walk'][info['piers'][1][0] + 1] + 0.6, 0),
                 'right'),
               lantern_label(info, WEST_X + 50, 'right',
                             text=f'Posts stand on the rail level beside each step (x = {WEST_X + 50} shown)'),
               L(f'Slab step on x = {s_last + info["ox"]}: rail steps down',
                 at(info, s_last + 0.5, info['walk'][s_last - 1] + 0.6, 0), 'right'),
               end_label(info, 'east', 'right'),
           ])


def vs_wall(bridge, info, y_top):
    """Front elevation: the short span with, lifted above it on the same world
    x, a run of the wall's proposed parapet (a stand-in from its stacks)."""
    w, wall = World(), World()
    w.blocks.update(bridge.blocks)
    g = y_top + WALL_LIFT
    walk = wall_standin(wall, *WALL_X, g)
    for (x, y, z), b in wall.blocks.items():
        w.blocks[(x, y, z + WALL_DZ)] = b
    d = WALL_DZ - 1                                  # the wall's parapet plane
    wall_top = walk + WALL_POST['body_up'] + WALL_POST['top_n'] + 2   # lantern top
    deck = info['walk0'] - 1
    gl = guides(info, y_top, gaps=[(K.BED, deck - GUIDE_GAP),
                                   (y_top + GUIDE_GAP, g - GUIDE_GAP),
                                   (wall_top + GUIDE_GAP, wall_top + GUIDE_LIFT)])
    ax, bx = WALL_X
    render(w, ortho('front'), f'{OUT}/{P}_vs_wall.png', style=style, scale=SC_SHORT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=lambda y: '', ruler_vtitle=' ',
           ruler_hfmt=lambda x: str(x) if x % RULER_STEP == 0 else '',
           ruler_htitle='in-game X', ruler_major=K.POST_GRID, guides=gl,
           title='One design: the bridge parapet under the wall\'s proposed parapet, same posts on the same x',
           note=(f'Top: a run of the castle wall (x = {ax}..{bx}), the buttressed curtain with the '
                 'wall-rail proposal (stand-in built from its block stacks), lifted above the bridge '
                 'for comparison.\nBottom: the short span on the grid. Both: stone-brick wall rail; '
                 f'block posts on the 5s ({BLOCK_DESC}); lantern posts on the 0s ({LANTERN_DESC}), '
                 'the same stacks above each rail. Dashed: gold on the 0s, blue on the 5s'),
           labels=[
               L('Wall: stone-brick wall rail on the corbelled parapet',
                 (WEST_X + 12.5, walk + 1.6, d), 'left'),
               L(f'Wall block post on x = {WEST_X + 5}: {BLOCK_DESC}',
                 (WEST_X + 5.5, walk + WALL_POST['block_up'] + 0.7, d), 'left'),
               L(f'Wall lantern post on x = {WEST_X + 10}: {LANTERN_DESC}',
                 (WEST_X + 10.5, walk + WALL_POST['body_up'] + WALL_POST['top_n'] + 1.4, d), 'left'),
               L(f'Wall buttress joined to the lantern post on x = {WEST_X + 20}',
                 (WEST_X + 20.5, g + 2.5, d), 'right'),
               L(f'Wall block post on x = {WEST_X + 15}', (WEST_X + 15.5,
                 walk + WALL_POST['block_up'] + 0.7, d), 'right'),
               block_label(info, WEST_X + 5, 'left', text=f'Bridge block post on x = {WEST_X + 5}'),
               lantern_label(info, WEST_X + 10, 'left',
                             text=f'Bridge lantern post on x = {WEST_X + 10}'),
               rail_label(info, WEST_X + 13, 'right'),
               lantern_label(info, WEST_X + 20, 'right',
                             text=f'Bridge lantern post on x = {WEST_X + 20}'),
               L(f'Bank-end posts on x = {WEST_X} and {info["xb"] + info["ox"]}: lantern posts',
                 at(info, info['xb'] + 0.5, info['walk0'] + K.END_POST_H + 0.4, 0), 'right'),
           ])


if __name__ == '__main__':
    main()
