"""The stone arch bridge: castle-wall body on 20-block bays with the drawn arch, 5 wide throughout.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge.py

    out/arch_bridge_long_iso.png    long span, 5 wide throughout, from downstream left
    out/arch_bridge_front.png       long span front elevation, in-game X and Y
    out/arch_bridge_closeup.png     the west arch (102..118) close up, columns 1-17
                                    numbered across the opening

The bridge is arch_kit.build(..., body='wall', bay=20, parapet_out='flush',
arch20='drawn') in grid mode: buttresses and 3-thick piers on the world x that are
multiples of 20, lantern posts on every 0-line (over the buttresses and over the
crown keystones), block posts on the 5s, the deck 5 wide throughout (rail and posts
on the deck faces, walk 3). Each 17-clear opening is the drawn arch (K.DRAWN_*):
over the springing line S, column 1 the deepslate-brick jamb stair at S / S+0.5,
2 an upside-down stair at S+3 / S+3.5, 3 at S+4 / S+4.5, 4-5 top slabs at S+4.5,
6-7 blocks at S+5, 8-10 top slabs at S+5.5 under the keystone row S+6 (chiseled
above 9), 11-17 mirrored; polished diorite faces, stone brick between.

The keystone row sits right under the deck face row (y=69, walk - 2), which puts S
on y=63, the waterline. Every dimension is a named constant in arch_kit.py (USER /
COUNT / ESTIMATE tags there); the view constants below are ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                           # noqa: E402
from blockrender import render, iso, ortho, L, Style           # noqa: E402

OUT = 'out'
P = 'arch_bridge'
BAY20 = K.WALL_BODY_BAY_20   # USER: arches 20 long, a buttress on each 20, posts on each 10
WEST_X_20 = K.WALL_BODY_WEST_X_20   # ESTIMATE (K.WALL_BODY_WEST_X_20): west bank-end post, 90
ARCH20 = K.ARCH_20_DRAWN     # USER: the drawn arch in every opening
FLUSH = K.PARAPET_OUT_FLUSH  # USER: the whole bridge 5 wide, fences on the edge
LABEL_SIZE = 26              # ESTIMATE (view only): label font px
ISO_YAW = 24                 # ESTIMATE (view only): turn the iso toward the front face
ISO_PITCH = 28               # ESTIMATE (view only): a little flatter than isometric, to see under the deck
SC_LONG = 28                 # ESTIMATE (view only): px per block, long span iso
SC_FRONT = SC_LONG           # ESTIMATE (view only): px per block, long span front elevation
SC_CLOSE = 56                # ESTIMATE (view only): px per block, the close-up
FRONT_CLIP_Z = -2            # ESTIMATE (view only): front elevations cut the bank 2 blocks in front
OUT_Z = -1                   # COUNT (the buttresses' front plane): buttress labels sit on it
CLOSE_X = (97, 123)          # ESTIMATE (view only): world x kept in the close-up: the west arch
                             # (102..118) and its buttresses on 100 and 120, 3 past each
CLOSE_Y0 = K.BED             # ESTIMATE (view only): the close-up from the bed up
RULER_STEP = 5               # ESTIMATE (view only): front elevations number every world x ending in 0 or 5
GOLD = (196, 150, 40)        # ESTIMATE (view only): guide colour, world x ending in 0 (lantern posts)
BLUE_LINE = (110, 135, 175)  # ESTIMATE (view only): guide colour, world x ending in 5 (block posts)
GUIDE_GAP = 0.4              # ESTIMATE (view only): gap between the deck / post tops and a guide
GUIDE_LIFT = 1.2             # ESTIMATE (view only): guides run this far above the lanterns
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, glow=0.40)
KW = dict(grid=True, west_x=WEST_X_20, body='wall', parapet_out=FLUSH, bay=BAY20)
RUNS = '8\u201310 slab, 6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab'

yfmt = lambda y: f'y{y}'                                       # design y == in-game y   # noqa: E731


def at(info, x, y, z):
    """A point at local x (fractional ok) -> world x."""
    return (x + info['ox'], y, z)


def loc(info, wx):
    return wx - info['ox']


def para_y(info, x):
    """Parapet (rail) level of local column x."""
    return max(info['walk'][n] for n in (x - 1, x, x + 1) if n in info['walk'])


def course_y(info, x):
    """Corbel course row of local column x."""
    return info['walk'][x] - info['course_dy']


def face_z(info):
    """Downstream plane of the rail and posts (the deck face, 5 wide throughout)."""
    return info['faces'][0]


def buttress_wx(info):
    return [x + info['ox'] for x, _ in info['buttresses']]


def post_top(info, x):
    return para_y(info, x) + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 0.4


def lantern_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, post_top(info, x), face_z(info)), side)


def block_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, para_y(info, x) + 0.5, face_z(info)), side)


def buttress_lab(info, wx, text, side, dy=0):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, course_y(info, x) - 2.5 + dy, OUT_Z), side)


def end_lab(info, x, text, side):
    return L(text, at(info, x + 0.5, post_top(info, x), face_z(info)), side)


def guides(info, y_top, x_range=None, z=FRONT_CLIP_Z):
    """Dashed vertical lines through every world-x column ending in 0 (gold: lantern
    posts) or 5 (blue: block posts) between the bank-end posts: from the bed to just
    under the water, and from above the lanterns up GUIDE_LIFT."""
    ox, out = info['ox'], []
    for x in range(info['xa'] + 1, info['xb']):
        wx = x + ox
        if wx % RULER_STEP or (x_range and not x_range[0] <= wx <= x_range[1]):
            continue
        col = GOLD if wx % K.POST_GRID == 0 else BLUE_LINE
        for y0, y1 in ((K.BED, K.WATER_SURFACE - GUIDE_GAP), (y_top + GUIDE_GAP, y_top + GUIDE_LIFT)):
            out.append(((wx + 0.5, y0, z), (wx + 0.5, y1, z), col))
    return out


def col_x(info, k, col):
    """Local x of column col (1..17) of opening k."""
    return info['bays'][k][0] + col - 1


def col_pt(info, k, col, z=0):
    """A point inside the soffit piece of column col of opening k on face z: a quarter
    block over its underside (a stair: in its low, outer half), so it sits in the piece."""
    a, b = info['soffits'][k][col - 1]
    dx = 0.5 if a == b else 0.25 if a < b else 0.75
    return at(info, col_x(info, k, col) + dx, min(a, b) + 0.25, z)


def key_pt(info, k, z=0):
    b0, b1 = info['bays'][k]
    return at(info, (b0 + b1) // 2 + 0.5, info['springs'][k] + K.DRAWN_KEYSTONE + 0.5, z)


def y_top(info):
    return info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1


def note(info, w):
    ox = info['ox']
    n = len(info['openings'])
    sp = info['springs'][0]
    crowns = [(b0 + b1) // 2 + ox for b0, b1 in info['bays']]
    return (f'Castle-wall body on {info["bay"]}-block bays, 5 wide throughout: buttresses x = '
            f'{", ".join(map(str, buttress_wx(info)))} under their lantern posts, lantern posts over the crown '
            f'keystones x = {", ".join(map(str, crowns))}, block posts on the 5s.\n'
            f'{n} arch{"es" if n > 1 else ""} {info["opening"]} clear, columns: 1 jamb stair (deepslate) '
            f'{sp}/{sp + 0.5}, 2 stair {sp + 3}/{sp + 3.5}, 3 stair {sp + 4}/{sp + 4.5}, 4\u20135 slab {sp + 4.5}, '
            f'6\u20137 block {sp + 5}, 8\u201310 slab {sp + 5.5}, keystone y={sp + K.DRAWN_KEYSTONE}, 11\u201317 '
            f'mirrored; springing y={sp} (the waterline), walk y={info["walk0"]}; ends '
            f'{info["xa"] + ox}..{info["xb"] + ox} ({info["length"]} long); {len(w.blocks)} blocks with terrain; '
            'sizes ESTIMATE')


def long_iso(w, info):
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_long_iso.png', style=style,
           scale=SC_LONG,
           title='Stone arch bridge: long span on 20-block bays, 5 wide throughout',
           note=note(info, w),
           labels=[
               lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               lantern_lab(info, 100, 'Lantern post 100 over its abutment buttress', 'left'),
               end_lab(info, info['xa'], 'Bank-end lantern post 90', 'left'),
               L('Columns 2 and 3: stairs', col_pt(info, 0, 3), 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 20)', 'left', dy=-3),
               buttress_lab(info, 100, 'Abutment buttress 100', 'left', dy=-1),
               L('Column 1: deepslate jamb stair', col_pt(info, 0, 1), 'left'),
               L(f'Arch runs: {RUNS}', col_pt(info, 1, 12), 'right'),
               L('Chiseled keystone 130 under its lantern post', key_pt(info, 1), 'right'),
               block_lab(info, 145, 'Block post 145', 'right'),
               lantern_lab(info, 140, 'Lantern post 140 over its pier buttress', 'right'),
               buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-3),
               lantern_lab(info, 160, 'Lantern post 160 over its abutment buttress', 'right'),
               end_lab(info, info['xb'], 'Bank-end lantern post 170', 'right'),
           ])


def front(w, info):
    sp = info['springs'][2]
    render(w, ortho('front'), f'{OUT}/{P}_front.png', style=style, scale=SC_FRONT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=guides(info, y_top(info)),
           title='Stone arch bridge: long span front elevation, in-game X and Y',
           note=('Dashed (below the water and above the lanterns): world x ending in 0 (gold: lantern posts) and in 5 '
                 '(blue: block posts). Buttresses on 100, 120, 140, 160 (every 20) under their lantern posts; '
                 'arches centred on 110, 130, 150 under the other lantern posts.\n' + note(info, w)),
           labels=[
               end_lab(info, info['xa'], 'Bank-end lantern post 90', 'left'),
               lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               L('Columns 2 and 3: stairs', col_pt(info, 0, 2), 'left'),
               buttress_lab(info, 100, 'Abutment buttress 100 under its lantern post', 'left'),
               L('Column 1: deepslate jamb stair on the springing line', col_pt(info, 0, 1), 'left'),
               buttress_lab(info, 120, 'Pier 119..121, buttress 120 under its lantern post', 'left', dy=-3.2),
               L('Water surface y=63', at(info, info['bays'][1][0] + 4.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'left'),
               block_lab(info, 135, 'Block post 135', 'right'),
               L('Chiseled keystone 130, y=69', key_pt(info, 1), 'right'),
               lantern_lab(info, 150, 'Lantern post 150 over the crown', 'right'),
               L(f'Arch runs: {RUNS}', col_pt(info, 2, 12), 'right'),
               buttress_lab(info, 160, 'Abutment buttress 160 under its lantern post', 'right', dy=0.5),
               L(f'Springing y={sp} (the waterline)', at(info, info['bays'][2][1] + 0.5, sp + 0.25, 0), 'right'),
               buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-3.4),
               end_lab(info, info['xb'], 'Bank-end lantern post 170', 'right'),
           ])


def closeup(w, info):
    """The west arch close up: every column labelled, buttresses and posts."""
    b0 = info['bays'][0][0]
    ox = info['ox']
    sp = info['springs'][0]
    col = lambda wx: wx - ox - b0 + 1                   # noqa: E731
    render(w, ortho('front'), f'{OUT}/{P}_closeup.png', style=style, scale=SC_CLOSE,
           ruler=True, grid=True, clip={'x': CLOSE_X, 'z': (FRONT_CLIP_Z, None), 'y': (CLOSE_Y0, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: (f'{col(x)}' if 1 <= col(x) <= K.DRAWN_WIDTH else
                                 str(x) if x % RULER_STEP == 0 else ''),
           ruler_major=K.POST_GRID,
           ruler_htitle='column 1\u201317 across the opening (world x 102..118); in-game X outside it',
           guides=guides(info, y_top(info), x_range=CLOSE_X),
           title='Stone arch bridge: the west arch close up',
           note=('Front elevation of the arch 102..118 between the abutment buttress 100 and the pier buttress 120. '
                 f'Over the springing line y={sp}: column 1 jamb stair {sp}/{sp + 0.5} (deepslate brick on the faces), '
                 f'2 stair {sp + 3}/{sp + 3.5}, 3 stair {sp + 4}/{sp + 4.5}, 4\u20135 top slab {sp + 4.5}, 6\u20137 block '
                 f'{sp + 5}, 8\u201310 top slab {sp + 5.5}, keystone y={sp + K.DRAWN_KEYSTONE} above 9, 11\u201317 '
                 'mirrored. Polished diorite faces, stone brick between; deck face y=70, walk y=71.'),
           labels=[
               lantern_lab(info, 100, 'Lantern post 100 over its abutment buttress', 'left'),
               block_lab(info, 105, 'Block post 105', 'left'),
               buttress_lab(info, 100, 'Abutment buttress 100', 'left', dy=-1),
               L('Column 3: stair', col_pt(info, 0, 3), 'left'),
               L('Column 2: stair', col_pt(info, 0, 2), 'left'),
               L('4\u20135: top slabs', col_pt(info, 0, 4), 'left'),
               L(f'Column 1: deepslate jamb stair, on the springing line y={sp}', col_pt(info, 0, 1), 'left'),
               L('Water surface y=63', at(info, b0 + 3.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'left'),
               lantern_lab(info, 110, 'Lantern post 110 over the crown', 'right'),
               L('Chiseled keystone, y=69, above column 9', key_pt(info, 0), 'right'),
               L('8\u201310: top slabs', col_pt(info, 0, 10), 'right'),
               L('11\u201312: blocks', col_pt(info, 0, 12), 'right'),
               L('13\u201314: top slabs', col_pt(info, 0, 14), 'right'),
               L('Columns 15 and 16: stairs', col_pt(info, 0, 16), 'right'),
               L('Column 17: jamb stair', col_pt(info, 0, 17), 'right'),
               block_lab(info, 115, 'Block post 115', 'right'),
               lantern_lab(info, 120, 'Lantern post 120 over its pier buttress', 'right'),
               buttress_lab(info, 120, 'Pier 119..121, buttress 120', 'right', dy=-2),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = K.build(K.long(body='wall', bay=BAY20), arch20=ARCH20, **KW)
    assert buttress_wx(info) == [100, 120, 140, 160] and WEST_X_20 == 90, buttress_wx(info)
    assert info['springs'] == [K.WATER_SURFACE] * 3, info['springs']
    assert info['faces'][0] == 0, info['faces']                # 5 wide throughout: posts on the deck face
    long_iso(w, info)
    front(w, info)
    closeup(w, info)


if __name__ == '__main__':
    main()
