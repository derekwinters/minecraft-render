"""Ward stone bridge on the 5/10 post grid: the approved crenellated bridge with
build(..., grid=True), and the bridge head where the path (scenes/greymantle/path,
edging G 'matched') meets it, in one world frame.

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_grid.py

    out/ward_bridge_grid_short_iso.png    short span on the grid, from downstream left
    out/ward_bridge_grid_short_front.png  short span, north elevation, in-game x and y
    out/ward_bridge_grid_long_iso.png     long span on the grid (refuges unchanged)
    out/ward_bridge_grid_long_front.png   long span, north elevation, in-game x and y
    out/ward_bridge_head_iso.png          the path meeting the short span (bridge head)
    out/ward_bridge_head_plan.png         the same from above, in-game x and z rulers,
                                          5-lines grey and 10-lines gold

USER (Derek, Dec 2026): "Greymantle bridge. I want to make a bridge and path that have the
same style. I also want the posts on the bridge to align on the divisible by 5
coordinates and the lights to be on posts divisible by 10 coordinates. I don't want
fences on the side of the path because we couldn't jump over it. But we could use a
similar material like stone at ground level to keep the pattern and style consistent."
USER (Derek): "The old bridge design was approved": so this is the approved bridge,
unchanged in length, materials, gateposts and refuges, plus the grid's posts.

The grid and the post are in scenes/greymantle/post_grid.py; the bridge's dimensions are
bridge.py's constants. Every coordinate here is a world (in-game) coordinate: x east
along the bridge, z south, y up (the bridge's own y is in-game y).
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
NEAR_X = 100        # ESTIMATE (placement): place each span from world x 100 on
BRIDGE_X0 = B.grid_origin((B.SHORT_SPAN,), NEAR_X)   # COUNT: 106; the rule (grid_origin):
                    # x0 ends in 6, so the short span's wing ends x0 - 6 and x0 + 14 (21
                    # long) are both on 10-lines: 100 and 120, both gateposts on the grid
LONG_X0 = B.grid_origin(B.LONG_ARCHES, NEAR_X)       # COUNT: 106; the long span (47 long)
                    # cannot have both ends on the grid: west end 100 (a 10-line), east end
                    # 146, one block past the 145 post
BRIDGE_Z0 = 18      # ESTIMATE (placement): world z of the north (-z) face; the walk is
                    # z 19..21, its centreline z 20
PATH_ZC = BRIDGE_Z0 + B.DECK_W // 2   # COUNT: the path's centreline = the bridge walk's
WEST_BEND = 70      # ESTIMATE (layout): the west path's 45-degree bend onto the bridge line
WEST_START = (62, PATH_ZC - 8)        # ESTIMATE (layout): where the shown west path begins
EAST_END = 140      # ESTIMATE (layout): the east path runs on to x 140
EXT_W, EXT_E = 46, 18   # view only: bank shown beyond the bridge's own terrain, west / east

# ------------------------------------------------------------------ view
LABEL_SIZE = 26     # view only: label font px (as bridge_concept.py)
ISO_YAW, ISO_PITCH = 22, 26   # view only: the approved renders' view
SC_SHORT, SC_SHORT_FRONT = 44, 44   # view only: px per block, short span
SC_LONG, SC_LONG_FRONT = 30, 32     # view only: px per block, long span
SC_HEAD, SC_PLAN = 30, 30     # view only: px per block, the bridge head views
HEAD_CLIP = {'x': (64, 140), 'z': (PATH_ZC - 10, PATH_ZC + 10)}   # view only
HEAD_ISO_CLIP = dict(HEAD_CLIP, y=(B.WATER_SURFACE - 1, None))    # view only: the iso
                                                                   # without the deep ground
GOLD, GREY_LINE = (196, 150, 40), (120, 120, 120)                  # view only: guide colours
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
D = B.DECK_TOP


def _grid(arches, x0):
    return B.build(arches, origin=(x0, 0, BRIDGE_Z0), grid=True)


def _wx(info, x):
    return info['gx'] + x


def _pt(info, x, y, z):
    """Label point from bridge-local (x, y, z) to world."""
    return (_wx(info, x), y, BRIDGE_Z0 + z)


def _lines(info, z, lit=None):
    """World x of the grid posts on face row z (lit: only lit / unlit ones)."""
    return sorted(_wx(info, p[0]) for p in info['grid_posts']
                  if p[1] == z and (lit is None or p[3] == lit))


def _guides(info, y, z):
    """Dashed marks over the posts: x ending in 5 grey, 0 gold."""
    xa, xb = info['wing']
    return [((x + 0.5, y, z), (x + 0.5, y + 1.3, z), GOLD if x % 10 == 0 else GREY_LINE)
            for x in range(_wx(info, xa), _wx(info, xb) + 1) if x % 5 == 0]


def short_views():
    w, info = _grid((B.SHORT_SPAN,), BRIDGE_X0)
    xa, xb = info['wing']
    s0, s1 = info['spans'][0]
    plain = [p for p in info['grid_posts'] if p[1] == 0 and not p[3]]
    lit_s = next(p for p in info['grid_posts'] if p[3] and p[0] not in (xa, xb))
    labs = [
        L(f'Bank-end gatepost on x = {_wx(info, xa)} (a 10-line): as approved, lit both sides',
          _pt(info, xa + 0.5, D + 3.5, 0.5), 'left'),
        L(f'Grid post on x = {_wx(info, plain[0][0])}: the gatepost without its lantern',
          _pt(info, plain[0][0] + 0.5, D + 2.5, 0), 'left'),
        L('Crenellated parapet, diorite slab coping: as approved',
          _pt(info, plain[0][0] + 2.5, D + 1.5, 0), 'left'),
        L(f'x = {_wx(info, lit_s[0])}: lantern on the south face (odd tens, the path\'s rule)',
          _pt(info, lit_s[0] + 0.5, D + 3.5, lit_s[1] + 0.5), 'right'),
        L(f'Bank-end gatepost on x = {_wx(info, xb)}', _pt(info, xb + 0.5, D + 3.5, B.DECK_W - 0.5), 'right'),
        L('Arch, ring, keystone, cornice, abutments: as approved', _pt(info, s1 + 0.5, B.SPRING + 2.5, 0), 'right'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_grid_short_iso.png',
           labels=labs, scale=SC_SHORT, style=style,
           title='Ward stone bridge, short span, on the 5/10 post grid',
           note=f'The approved bridge placed with its first clear column on world x {BRIDGE_X0}: ends on x = {_wx(info, xa)} and '
                f'{_wx(info, xb)}. Posts on x = {", ".join(map(str, _lines(info, 0)))} on both faces; '
                'lanterns only on the x ending in 0. 21 long, as approved.')
    flabs = [
        L('Gateposts on the 10-lines at both ends', _pt(info, xa + 0.5, D + 3.5, 0), 'left'),
        L(f'Posts on x = {", ".join(map(str, _lines(info, 0, False)))}: no lantern',
          _pt(info, plain[0][0] + 0.5, D + 2.5, 0), 'left'),
        L(f'Behind: the south face\'s lantern on x = {_wx(info, lit_s[0])}',
          _pt(info, lit_s[0] + 0.5, D + 3.5, 0), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/ward_bridge_grid_short_front.png', labels=flabs, scale=SC_SHORT_FRONT,
           style=style, ruler=True, ruler_every=5, ruler_major=10, clip={'z': (BRIDGE_Z0 - 1, None)},
           guides=_guides(info, D + 4.3, BRIDGE_Z0 - 1),
           title='Short span on the grid: north elevation, in-game x and y',
           note='Ruler numbers are in-game x and y. Dashed over the posts: every x ending in 5 (grey) and 0 (gold).')


def long_views():
    w, info = _grid(B.LONG_ARCHES, LONG_X0)
    xa, xb = info['wing']
    (p0, p1), (q0, q1) = info['piers']
    north = [p for p in info['grid_posts'] if p[1] <= 0]
    near_end = next(p for p in north if p[0] == xb - 1)
    corner = next(p for p in north if p[0] in (p0, p1) and p[1] < 0)
    labs = [
        L(f'West end x = {_wx(info, xa)}: the gatepost is on a 10-line',
          _pt(info, xa + 0.5, D + 3.5, 0.5), 'left'),
        L(f'Refuge over the pier: as approved; its lantern post stays on x = {_wx(info, (p0 + p1) // 2)}',
          _pt(info, (p0 + p1) / 2 + 0.5, D + 2.5, -0.5), 'left'),
        L(f'Grid post on x = {_wx(info, corner[0])} at the refuge\'s corner',
          _pt(info, corner[0] + 0.5, D + 1, corner[1] - 0.5), 'left'),
        L(f'Refuge lantern post on x = {_wx(info, (q0 + q1) // 2)}: also the 10-line\'s post',
          _pt(info, (q0 + q1) / 2 + 0.5, D + 2.5, -0.5), 'right'),
        L(f'East end x = {_wx(info, xb)}: off the grid (47 long), beside the x = {_wx(info, near_end[0])} post',
          _pt(info, xb + 0.5, D + 3.5, 0.5), 'right'),
        L('Crenellated parapet, cornice, arches, piers: as approved',
          _pt(info, xb - 7.5, D - 0.5, -1), 'right'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_grid_long_iso.png',
           labels=labs, scale=SC_LONG, style=style,
           title='Ward stone bridge, long span, on the 5/10 post grid',
           note=f'The approved bridge placed with its first clear column on world x {LONG_X0}: x = {_wx(info, xa)} to {_wx(info, xb)}, '
                '47 long as approved. Posts on every x ending in 0 or 5, both faces; lanterns on the x ending in 0, '
                'one face per line (north on even tens, south on odd).')
    nl = _lines(info, 0, True)
    flabs = [
        L(f'North-face lanterns: x = {", ".join(map(str, nl))} (gateposts and even tens)',
          _pt(info, nl[1] - info['gx'] + 0.5, D + 3.5, 0), 'left'),
        L(f'Approved refuge lanterns x = {_wx(info, (p0 + p1) // 2)} and {_wx(info, (q0 + q1) // 2)}: '
          f'{_wx(info, (p0 + p1) // 2)} is off the 10s', _pt(info, (p0 + p1) / 2 + 0.5, D + 2.5, -1), 'left'),
        L(f'Gatepost x = {_wx(info, xb)}, next to the x = {_wx(info, near_end[0])} post',
          _pt(info, xb + 0.5, D + 3.5, 0), 'right'),
        L('Plain posts on the 5s and on the south 10s', _pt(info, near_end[0] - 10 + 0.5, D + 2.5, 0), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/ward_bridge_grid_long_front.png', labels=flabs, scale=SC_LONG_FRONT,
           style=style, ruler=True, ruler_every=5, ruler_major=10, clip={'z': (BRIDGE_Z0 - B.NOSE, None)},
           guides=_guides(info, D + 4.3, BRIDGE_Z0 - B.NOSE),
           title='Long span on the grid: north elevation, in-game x and y',
           note='Ruler numbers are in-game x and y. Dashed over the posts: every x ending in 5 (grey) and 0 (gold). '
                'The refuges and the end gateposts are the approved ones, unmoved.')


# ------------------------------------------------------------------ the bridge head
def head_height(x, z):
    """Walking level of the banks either side of the short span's river (world x)."""
    lx = x - BRIDGE_X0
    if 0 <= lx < B.SHORT_SPAN:
        return B.WATER_SURFACE
    d = -1 - lx if lx < 0 else lx - B.SHORT_SPAN
    return B.bank_top(d) + 1


def head_layout(width=3):
    xa = BRIDGE_X0 - B.APPROACH
    xb = BRIDGE_X0 + B.SHORT_SPAN + B.APPROACH - 1
    west = K.Path('west', [WEST_START, (WEST_BEND, PATH_ZC), (xa - 1, PATH_ZC)],
                  open_start=True, open_end=False, width=width)
    east = K.Path('east', [(xb + 1, PATH_ZC), (EAST_END, PATH_ZC)], width=width)
    deck = {(x, z) for x in range(xa, xb + 1) for z in range(BRIDGE_Z0, BRIDGE_Z0 + B.DECK_W)}
    return K.Layout(paths=[west, east], fixed=deck, width=width), (xa, xb)


def build_head(width=3):
    """The approved short span on the grid and the path (edging G) both ways, in one
    world. Returns (world, bridge info, path info, layout)."""
    _, R = B.roles()
    w = World()
    c = Canvas(w, origin=(BRIDGE_X0, 0, BRIDGE_Z0), roles=R)
    B.terrain(c, B.SHORT_SPAN, ext=(EXT_W, EXT_E))
    _, binfo = B.build((B.SHORT_SPAN,), origin=(BRIDGE_X0, 0, BRIDGE_Z0), world=w,
                       grid=True, terrain_on=False)
    lay, _ = head_layout(width)
    pinfo = K.build(w, lay, 'finished', head_height, edging='matched')
    return w, binfo, pinfo, lay


def head_views():
    w, binfo, pinfo, lay = build_head()
    zc = PATH_ZC
    xa, xb = (_wx(binfo, x) for x in binfo['wing'])
    ppost = sorted(pinfo['posts'])
    p90 = next(p for p in ppost if p[0] == 90)
    p80 = next(p for p in ppost if p[0] == 80)
    LY = G.lantern_y(D) + 0.5
    labs = [
        L('Path lantern post x = 80 (even tens: north): the bridge\'s gatepost', (p80[0] + 0.5, LY, p80[1] + 0.5), 'left'),
        L('Path lantern post x = 90 (odd tens: south)', (p90[0] + 0.5, LY, p90[1] + 0.5), 'left'),
        L('Polished diorite marks in the border on x = 75, 85, 95 ...', (85.5, D, zc + 1.5), 'left'),
        L(f'Bridge head x = {xa}: the approved gatepost, on a 10-line', (xa + 0.5, D + 1.5, BRIDGE_Z0), 'left'),
        L('Grid posts in the crenellated parapet: x = 105, 110, 115', (105.5, D + 2.5, BRIDGE_Z0 + 0.5), 'right'),
        L('x = 110 lit on the south face (odd tens)', (110.5, LY, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L('Polished andesite border = the deck\'s kerb, one line across', (xa - 2.5, D, zc + 1.5), 'right'),
        L(f'Far end x = {xb}, then the path on: x = 130 lantern (south)', (xb + 0.5, LY, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L('Nothing raised beside the path: flush border only', (75.5, D, zc - 1.5), 'left'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_head_iso.png', labels=labs,
           clip=HEAD_ISO_CLIP, scale=SC_HEAD, style=style,
           title='Bridge head: the path (edging G) meets the approved ward stone bridge on the 5/10 grid',
           note='One world frame. On every x ending in 0 or 5 a gatepost on the bridge and a flush diorite mark on the path; '
                'lanterns on the x ending in 0, one side per line by the tens digit (both at a bridge end).')
    guides = []
    z0, z1 = HEAD_CLIP['z']
    for x in range(HEAD_CLIP['x'][0], HEAD_CLIP['x'][1] + 1):
        if x % 5 == 0:
            guides.append(((x + 0.5, D + 6, z0), (x + 0.5, D + 6, z1 + 1), GOLD if x % 10 == 0 else GREY_LINE))
    plabs = [
        L('Path lanterns: x = 70 S, 80 N, 90 S', (90.5, D + 4, p90[1] + 0.5), 'left'),
        L('Bridge: gateposts x = 100 and 120 lit both sides, x = 110 lit S', (110.5, D + 4, BRIDGE_Z0 + B.DECK_W - 0.5), 'right'),
        L('Grid posts on x = 105, 110, 115 in both parapets', (115.5, D + 3, BRIDGE_Z0 + 0.5), 'right'),
        L('Path on: x = 130 S, 140 N', (130.5, D + 4, zc + 2.5), 'right'),
        L('Diorite border marks on every 5-line (dashed)', (85.5, D, zc - 0.5), 'left'),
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
