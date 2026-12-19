"""Ward stone bridge, matched to the path: the post-and-wall parapet on the world's
5/10 grid (bridge.build(..., parapet='posts')), and the bridge head where the path
(scenes/greymantle/path, edging G 'matched') meets it, in one world frame.

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_matched.py

    out/ward_bridge_matched_short_iso.png  short span, matched parapet, from downstream left
    out/ward_bridge_matched_long_iso.png   long span, matched parapet (refuges on the grid)
    out/ward_bridge_matched_long_front.png long span, front elevation, world x ruler
    out/ward_bridge_head_iso.png           the path meeting the short span (bridge head)
    out/ward_bridge_head_plan.png          the same from above, world rulers, 5- and
                                           10-lines dashed

USER (Derek, Dec 2026): "Greymantle bridge. I want to make a bridge and path that have the
same style. I also want the posts on the bridge to align on the divisible by 5
coordinates and the lights to be on posts divisible by 10 coordinates. I don't want
fences on the side of the path because we couldn't jump over it. But we could use a
similar material like stone at ground level to keep the pattern and style consistent."

The grid and the post are in scenes/greymantle/post_grid.py; the bridge's other
dimensions are bridge.py's constants. Every coordinate here is a world (in-game)
coordinate: x east along the bridge, z south, y up (the bridge's own y is in-game y).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.dirname(os.path.dirname(HERE))              # scenes/greymantle
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GREY, 'path'))

import bridge as B                                         # noqa: E402
import path_kit as K                                       # noqa: E402
import post_grid as G                                      # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from castlekit import Canvas                               # noqa: E402

OUT = 'out'

# ------------------------------------------------------------------ placement
BRIDGE_X0 = 106     # ESTIMATE (placement): world x of the first clear column (bridge x 0).
                    # The rule: the deck runs from the 5-line at or before the west wing end
                    # to the one at or after the east wing end; x0 ending in 6 puts the short
                    # span's wing ends (x0 - 6, x0 + 14) on 10-lines, so both ends are lit
BRIDGE_Z0 = 18      # ESTIMATE (placement): world z of the north (-z) face; the walk is
                    # z 19..21, its centreline z 20
LONG_X0 = 106       # ESTIMATE (placement): the long span's x0 (wing ends 100 and 146; the deck
                    # runs on 4 to x 150)
PATH_ZC = BRIDGE_Z0 + B.DECK_W // 2   # COUNT: the path's centreline = the bridge walk's
WEST_BEND = 70      # ESTIMATE (layout): the west path's 45-degree bend onto the bridge line
WEST_START = (62, PATH_ZC - 8)        # ESTIMATE (layout): where the shown west path begins
EAST_END = 140      # ESTIMATE (layout): the east path runs on to x 140
EXT_W, EXT_E = 46, 18   # view only: bank shown beyond the bridge's own terrain, west / east

# ------------------------------------------------------------------ view
LABEL_SIZE = 26     # view only: label font px
ISO_YAW, ISO_PITCH = 22, 30   # view only
SC_SHORT, SC_LONG, SC_FRONT = 40, 28, 30   # view only: px per block
SC_HEAD, SC_PLAN = 30, 30     # view only: px per block, the bridge head views
HEAD_CLIP = {'x': (64, 140), 'z': (PATH_ZC - 10, PATH_ZC + 10)}   # view only
HEAD_ISO_CLIP = dict(HEAD_CLIP, y=(B.WATER_SURFACE - 1, None))    # view only: the iso
                                                                   # without the deep ground
GOLD, GREY_LINE = (196, 150, 40), (120, 120, 120)                  # view only: guide colours
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)


def _matched(arches, x0):
    return B.build(arches, origin=(x0, 0, BRIDGE_Z0), parapet='posts')


def _wx(info, x):
    return info['gx'] + x


def _pt(info, x, y, z):
    """Label point from bridge-local (x, y, z) to world."""
    return (_wx(info, x), y, BRIDGE_Z0 + z)


def _post_labels(info, front_only=False):
    """Labels on the first plain post, the first single light and an end pair."""
    grid = info['grid_posts']
    xa, xb = info['wing']
    D = B.DECK_TOP
    plain = next(p for p in grid if not p[3] and p[1] == 0)
    single = next((p for p in grid if p[3] and p[0] not in (xa, xb) and (not front_only or p[1] <= 0)), None)
    labs = [
        L(f'Post on x = {_wx(info, plain[0])} (ends in 0 or 5): deepslate bricks, diorite slab cap',
          _pt(info, plain[0] + 0.5, D + G.POST_H + 0.5, plain[1]), 'left'),
        L(f'Bridge end on x = {_wx(info, xa)}, a 10-line: lantern posts both sides',
          _pt(info, xa + 0.5, G.lantern_y(D) + 0.5, 0), 'left'),
        L('Low wall, diorite slab coping: 1.5 high, a drop guard you cannot jump',
          _pt(info, plain[0] + 2.5, D + 1.5, 0), 'left'),
    ]
    if single:
        side = 'north (-z)' if G.light_side(_wx(info, single[0])) < 0 else 'south (+z)'
        labs.append(L(f'Lantern on x = {_wx(info, single[0])}: one side per 10-line, here {side}',
                      _pt(info, single[0] + 0.5, G.lantern_y(single[2]) + 0.5, single[1] + 0.5), 'right'))
    return labs


def short_views():
    w, info = _matched((B.SHORT_SPAN,), BRIDGE_X0)
    xa, xb = info['wing']
    labs = _post_labels(info) + [
        L(f'Bridge end on x = {_wx(info, xb)}: both sides lit', _pt(info, xb + 0.5, G.lantern_y(B.DECK_TOP) + 0.5, B.DECK_W), 'right'),
        L('Arch, abutments, cornice: as the crenellated bridge', _pt(info, 4.5, B.SPRING + 3, 0), 'right'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_matched_short_iso.png',
           labels=labs, scale=SC_SHORT, style=style,
           title='Ward stone bridge, matched parapet: short span on the 5/10 grid',
           note=f'Placed with bridge x 0 at world x {BRIDGE_X0}: posts on x = {", ".join(str(_wx(info, p[0])) for p in info["grid_posts"] if p[1] == 0)}; '
                'lanterns on the 10s only. Same arch, deck and abutments as the crenellated default.')


def long_views():
    w, info = _matched(B.LONG_ARCHES, LONG_X0)
    xa, xb = info['wing']
    (p0, p1) = info['piers'][0]
    refuge = [p for p in info['grid_posts'] if p[1] < 0]
    labs = _post_labels(info) + [
        L(f'Deck runs on {xb - (info["span"] + B.APPROACH - 1)} blocks to the next 5-line (x = {_wx(info, xb)})',
          _pt(info, xb + 0.5, B.DECK_TOP, 2.5), 'right'),
        L('Refuge over each pier keeps its bay; grid posts on its outer row',
          _pt(info, refuge[0][0] + 0.5, B.DECK_TOP + G.POST_H + 0.5, refuge[0][1]), 'left'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_matched_long_iso.png',
           labels=labs, scale=SC_LONG, style=style,
           title='Ward stone bridge, matched parapet: long span on the 5/10 grid',
           note=f'Placed with bridge x 0 at world x {LONG_X0}. The piers are not moved to the grid: posts follow the world, '
                'and a refuge gets a post (or a lantern) only where a 5-line (10-line) crosses it.')
    north = sorted(_wx(info, p[0]) for p in info['grid_posts'] if p[3] and p[1] <= 0)
    south = sorted(_wx(info, p[0]) for p in info['grid_posts'] if p[3] and p[1] >= B.DECK_W - 1)
    plain = [p for p in info['grid_posts'] if not p[3] and p[1] == 0][0]
    flabs = [
        L(f'Lanterns only on x ending in 0: north face {", ".join(map(str, north))}; '
          f'south face (behind) {", ".join(map(str, south))}',
          (north[1] + 0.5, G.lantern_y(B.DECK_TOP) + 0.5, BRIDGE_Z0), 'right'),
        L('Plain posts on the other 5-lines', _pt(info, plain[0] + 0.5, B.DECK_TOP + G.POST_H + 0.5, 0), 'left'),
    ]
    render(w, ortho('front'), f'{OUT}/ward_bridge_matched_long_front.png', labels=flabs, scale=SC_FRONT,
           style=style, ruler=True, ruler_every=5, ruler_major=10,
           guides=[((x + 0.5, G.lantern_y(B.DECK_TOP) + 1.2, BRIDGE_Z0 - 3), (x + 0.5, G.lantern_y(B.DECK_TOP) + 2.5, BRIDGE_Z0 - 3),
                    GOLD if x % 10 == 0 else GREY_LINE)
                   for x in range(_wx(info, xa), _wx(info, xb) + 1, 5)],
           title='Long span, matched parapet: front (north) elevation, world x and y',
           note='Ruler numbers are in-game x and y. Dashed over the posts: every x ending in 5 (grey) and 0 (gold), '
                'centred on the post blocks.')


# ------------------------------------------------------------------ the bridge head
def head_height(x, z):
    """Walking level of the banks either side of the short span's river (world x)."""
    lx = x - BRIDGE_X0
    if 0 <= lx < B.SHORT_SPAN:
        return B.WATER_SURFACE
    d = -1 - lx if lx < 0 else lx - B.SHORT_SPAN
    return B.bank_top(d) + 1


def head_layout(width=3):
    xa, xb = B.run_on(B.SHORT_SPAN, BRIDGE_X0)
    xa, xb = BRIDGE_X0 - B.APPROACH - xa, BRIDGE_X0 + B.SHORT_SPAN + B.APPROACH - 1 + xb
    west = K.Path('west', [WEST_START, (WEST_BEND, PATH_ZC), (xa - 1, PATH_ZC)],
                  open_start=True, open_end=False, width=width)
    east = K.Path('east', [(xb + 1, PATH_ZC), (EAST_END, PATH_ZC)], width=width)
    deck = {(x, z) for x in range(xa, xb + 1) for z in range(BRIDGE_Z0, BRIDGE_Z0 + B.DECK_W)}
    return K.Layout(paths=[west, east], fixed=deck, width=width), (xa, xb)


def build_head(width=3):
    """The short span with the matched parapet and the path (edging G) both ways, in one
    world. Returns (world, bridge info, path info, layout)."""
    _, R = B.roles()
    w = World()
    c = Canvas(w, origin=(BRIDGE_X0, 0, BRIDGE_Z0), roles=R)
    B.terrain(c, B.SHORT_SPAN, ext=(EXT_W, EXT_E))
    _, binfo = B.build((B.SHORT_SPAN,), origin=(BRIDGE_X0, 0, BRIDGE_Z0), world=w,
                       parapet='posts', terrain_on=False)
    lay, _ = head_layout(width)
    pinfo = K.build(w, lay, 'finished', head_height, edging='matched')
    return w, binfo, pinfo, lay


def head_views():
    w, binfo, pinfo, lay = build_head()
    D = B.DECK_TOP
    zc = PATH_ZC
    xa, xb = (_wx(binfo, x) for x in binfo['wing'])
    ppost = sorted(pinfo['posts'])
    p90 = next(p for p in ppost if p[0] == 90)
    p80 = next(p for p in ppost if p[0] == 80)
    labs = [
        L('Path lantern post, x = 80 (even tens: north side)', (p80[0] + 0.5, G.lantern_y(D) + 0.5, p80[1] + 0.5), 'left'),
        L('Path lantern post, x = 90 (odd tens: south side)', (p90[0] + 0.5, G.lantern_y(D) + 0.5, p90[1] + 0.5), 'left'),
        L('Deepslate brick marks in the border on x = 85, 90, 95 ...', (95.5, D, zc - 0.5), 'left'),
        L('The same post on the bridge: x = 105 plain, x = 110 lit (south)', (110.5, G.lantern_y(D) + 0.5, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L(f'Bridge head x = {xa}: a 10-line, lantern posts both sides', (xa + 0.5, G.lantern_y(D) + 0.5, BRIDGE_Z0 + 0.5), 'left'),
        L('Polished andesite border = the deck\'s kerb, one line across', (xa - 2.5, D, zc + 1.5), 'right'),
        L(f'Far bridge end x = {xb}, then the path on: x = 130 lantern (south)', (xb + 0.5, G.lantern_y(D) + 0.5, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L('Nothing raised beside the path: flush border only', (75.5, D, zc - 1.5), 'left'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_head_iso.png', labels=labs,
           clip=HEAD_ISO_CLIP, scale=SC_HEAD, style=style,
           title='Bridge head: the path (edging G) meets the matched ward stone bridge',
           note='One world frame. Posts on every x ending in 0 or 5 (flush marks on the path, posts on the bridge); '
                'lanterns on the x ending in 0, one side per line by the tens digit, both sides at a bridge end.')
    guides = []
    z0, z1 = HEAD_CLIP['z']
    for x in range(HEAD_CLIP['x'][0], HEAD_CLIP['x'][1] + 1):
        if x % 5 == 0:
            guides.append(((x + 0.5, D + 6, z0), (x + 0.5, D + 6, z1 + 1), GOLD if x % 10 == 0 else GREY_LINE))
    plabs = [
        L('Path lanterns: x = 70 S, 80 N, 90 S', (90.5, D + 4, p90[1] + 0.5), 'left'),
        L('Bridge: lanterns x = 100 both, 110 S, 120 both', (110.5, D + 4, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L('Path on: x = 130 S, 140 N', (130.5, D + 4, zc + 2.5), 'right'),
        L('Border marks and bridge posts on every 5-line (dashed)', (85.5, D, zc - 0.5), 'left'),
        L('45° run: lines measured on x, as the light posts', (66.5, D, zc - 5.5), 'left'),
    ]
    render(w, ortho('top'), f'{OUT}/ward_bridge_head_plan.png', labels=plabs, clip=HEAD_CLIP, scale=SC_PLAN,
           style=style, ruler=True, grid=True, ruler_every=5, ruler_major=10, guides=guides,
           compass={'+x': 'E', '-x': 'W', '-z': 'N', '+z': 'S'},
           title='Bridge head from above: world coordinates, 5-lines grey, 10-lines gold',
           note='Ruler numbers are in-game x and z. Every lantern sits on a gold line, every post and border mark on a grey or gold one.')


def main():
    short_views()
    long_views()
    head_views()


if __name__ == '__main__':
    main()
