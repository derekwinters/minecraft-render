"""Stone arch bridge with the castle wall's body (option: build(..., body='wall')).

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_wall_body.py

    out/arch_bridge_wallbody_short_iso.png    short span, from downstream left
    out/arch_bridge_wallbody_long_iso.png     long span, from downstream left
    out/arch_bridge_wallbody_front.png        long span, front elevation, in-game X ruler
    out/arch_bridge_wallbody_vs_current.png   front elevations: a run of the wall (top), the
                                              wall-body bridge (middle), the current grid
                                              bridge (bottom), on the same world x
    out/arch_bridge_wallbody5_short_iso.png   the 5-wide option (opening=5): short span
    out/arch_bridge_wallbody5_long_iso.png    the 5-wide option: long span
    out/arch_bridge_wallbody5_front.png       the 5-wide option: long span front elevation
    out/arch_bridge_wallbody_7_vs_5.png       long span front elevations, 7-wide (top) above
                                              5-wide (bottom), on the same world x

Derek: "I'm curious if a bridge could look more like the castle walls. Not
exactly a match just with an arch cut out, but the same general design and
style with the buttress design or something. I do like the extra colors on
the bridge still." Then: "The bridge columns should align with the buttress
on the bridge." The grid bridge (pointed arches, the wall's rail and posts,
west bank-end post on x = 100) built with body='wall' on its own bay layout
(K.WALL_BODY_*): 10-block bays, 7-clear arches between 3-thick piers centred
on the world x ending in 0, so every lantern post stands on a stepped
buttress (2 steps, deepslate-brick caps; the pier middles, and the abutment
faces under the lantern posts nearest the banks), joined to it by a full
stone brick in the corbel course, and every block post on the 5s stands on
an arch's projecting keystone; bank ends on 0-lines (short 100..130, long
100..170). The parapet is corbelled 1 out on upside-down stone-brick stairs
with the rail and posts on the corbelled line; upstream the cutwaters rise
to the course; a battered cobblestone plinth runs on the abutments level
with the piers' footings. Diorite rings, chiseled keystones, deepslate
springers and cutwater caps, andesite kerbs as approved. Every size is a
named constant in arch_kit.py (BODY, the constants after it and the
WALL_BODY_* layout); the current bridge is unchanged (body='plain', the
default).

Then Derek: "I'd like to see a version that is 5 blocks wide instead of 7."
The option build(..., body='wall', opening=5) keeps the 10-block bays, so
the lantern posts still stand on the buttresses: 5-clear pointed arches
(same ratio, crown at the same height, springing one row higher) centred on
the 5-lines, between 5-thick piers centred on the 0-lines (the cutwater nose
tapers, its corners footed); the abutments are 13 long (one more than the
7-wide's) so the bank ends stay on 100..130 and 100..170. The 7-wide stays
the default.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                     # noqa: E402
import arch_bridge_grid as G                             # noqa: E402
from arch_bridge import (OUT, ISO_YAW, ISO_PITCH, SC_SHORT, SC_LONG,   # noqa: E402
                         style)
from blockrender import World, render, iso, ortho, L     # noqa: E402

P = 'arch_bridge_wallbody'
WEST_X = K.GRID_WEST_X   # ESTIMATE (K.GRID_WEST_X): in-game x of the west bank-end post
FRONT_CLIP_Z = -2        # ESTIMATE (view only): front elevations cut the bank 2 blocks in front,
                         # in line with the buttresses' outer step
SC_FRONT = SC_LONG       # ESTIMATE (view only): px per block, long span front elevation
SC_VS = 24               # ESTIMATE (view only): px per block, the comparison sheet
VS_DY = 22               # ESTIMATE (view only): rows between the stacked bridges of the sheet
VS_WALL_LIFT = 4         # ESTIMATE (view only): empty rows between the upper bridge's lanterns
                         # and the wall run's foot
yfmt = lambda y: f'y{y}'                                 # design y == in-game y   # noqa: E731

OUT_Z = -1               # COUNT (K.PARAPET_OUT): the corbelled parapet's plane, downstream


def at(info, x, y, z):
    return (x + info['ox'], y, z)


def loc(info, wx):
    return wx - info['ox']


def course_y(info, x):
    """Corbel course row of local column x (walk - 2)."""
    return info['walk'][x] - 2


def buttress_wx(info, kind=None):
    return [x + info['ox'] for x, k in info['buttresses'] if kind in (None, k)]


def keystone_wx(info):
    return sorted(x + info['ox'] for (x, z), v in info['corbel_course'].items()
                  if v == 'keystone' and z == OUT_Z)


def post_top(info, x):
    return G.para_y(info, x) + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 0.4


def lantern_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, post_top(info, x), OUT_Z), side)


def block_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, G.para_y(info, x) + 0.5, OUT_Z), side)


def buttress_lab(info, wx, text, side, dy=0):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, course_y(info, x) - 2.5 + dy, OUT_Z), side)


def course_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, course_y(info, x) + 0.5, OUT_Z), side)


def ring_lab(info, k, text, side):
    """A diorite voussoir of opening k on the downstream face (the second column)."""
    b0, _ = info['bays'][k]
    x = b0 + 1
    y = info['springs'][k] + info['profiles'][k][1]
    return L(text, at(info, x + 0.5, y + 0.5, 0), side)


def plinth_lab(info, x, text, side):
    """The abutment plinth's stair at local x."""
    d = -1 - x if x < 0 else x - info['span']
    bank = min(K.WATER_SURFACE - 1 + d, info['walk0'] - 1)
    return L(text, at(info, x + 0.5, bank + 1.5, OUT_Z), side)


def pier_note(info):
    """The 5-wide option's extra facts (empty for the 7-wide, so its notes are unchanged)."""
    if info['opening'] == K.WALL_BODY_OPENING:
        return ''
    return (f' (option, Derek: 5 wide instead of 7), piers {info["pier_t"]} thick, springing '
            f'y={info["springs"][0]}, rise {info["rises"][0]}, crown as the 7-wide')


def sub(info, w):
    ox = info['ox']
    n = len(info['openings'])
    return (f'Castle-wall body (body=\'wall\'): a lantern post on every buttress and a buttress under every '
            f'lantern post, x = {", ".join(map(str, buttress_wx(info)))} (2 steps, deepslate-brick caps), '
            'each joined to its post by a full stone brick in the corbel course; parapet corbelled 1 out '
            'on upside-down stone-brick stairs, rail and posts on the corbelled line.\n'
            f'{n} pointed arch{"es" if n > 1 else ""} {info["opening"]} clear on {K.WALL_BODY_BAY}-block '
            f'bays{pier_note(info)}; block posts on the 5s on the keystones ({", ".join(map(str, keystone_wx(info)))}); '
            f'bank ends {info["xa"] + ox} and {info["xb"] + ox} ({info["length"]} long, walk '
            f'y={info["walk0"]} as approved); {len(w.blocks)} blocks with terrain; sizes ESTIMATE')


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)

    # --- short span
    w, info = K.build(K.short(body='wall'), grid=True, west_x=WEST_X, body='wall')
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X + 10, WEST_X + 20], ab
    ks = keystone_wx(info)
    e = info['xb'] + info['ox']
    render(w, fl, f'{OUT}/{P}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span with the castle wall\'s body: a buttress under each lantern post',
           note=sub(info, w),
           labels=[
               L(f'Bank-end lantern post {WEST_X}', at(info, info['xa'] + 0.5, post_top(info, info['xa']), OUT_Z),
                 'left'),
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} on its abutment buttress', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}: 2 steps, joined to the post', 'left'),
               ring_lab(info, 0, f'Arch {K.WALL_BODY_OPENING} clear: diorite ring, deepslate springers',
                        'left'),
               block_lab(info, ks[0], f'Block post {ks[0]} on the keystone', 'right'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} on its abutment buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               plinth_lab(info, info['span'] + 3, 'Battered cobble plinth, 1 out', 'right'),
               L(f'Bank-end lantern post {e}', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall'), grid=True, west_x=WEST_X, body='wall')
    bw = buttress_wx(info)
    assert bw == [110, 120, 130, 140, 150, 160] and WEST_X == 100, bw
    p0 = info['piers'][0]
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span with the castle wall\'s body: every lantern post on a buttress',
           note=sub(info, w),
           labels=[
               lantern_lab(info, 110, 'Lantern post 110 on its abutment buttress', 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110', 'left'),
               lantern_lab(info, 120, 'Lantern post 120 on its pier buttress', 'left'),
               ring_lab(info, 0, 'Arches 7 clear: diorite ring, deepslate springers', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 10)', 'left', dy=-1.5),
               L('Pier footing as the wall\'s plinth',
                 at(info, p0[0] - 0.5, K.FOOTING_TOP + 0.6, -0.5), 'left'),
               block_lab(info, 135, 'Block post 135 on the keystone', 'right'),
               lantern_lab(info, 150, 'Lantern post 150 on its pier buttress', 'right'),
               buttress_lab(info, 150, 'Pier buttress 150', 'right', dy=-1.5),
               lantern_lab(info, 160, 'Lantern post 160 on its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    # --- long span front elevation, in-game X
    y_top = info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1
    render(w, ortho('front'), f'{OUT}/{P}_front.png', style=style, scale=SC_FRONT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=G.guides(info, y_top, z=FRONT_CLIP_Z,
                           gaps=[(K.BED, K.WATER_SURFACE - G.GUIDE_GAP),
                                 (y_top + G.GUIDE_GAP, y_top + G.GUIDE_LIFT)]),
           title='Long span with the castle wall\'s body: front elevation, in-game X and Y',
           note=('Dashed (below the water and above the lanterns): world x ending in 0 (gold: lantern posts) and in 5 (blue: block posts). '
                 'Buttresses on 110..160, every 10, each under a lantern post; block posts on the keystones.\n'
                 + sub(info, w)),
           labels=[
               L('Bank-end lantern post 100', at(info, info['xa'] + 0.5, post_top(info, info['xa']), OUT_Z),
                 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110 under its lantern post', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 under its lantern post', 'left', dy=-2),
               block_lab(info, 125, 'Block post 125 on the keystone', 'left'),
               L('Water surface y=63', at(info, info['bays'][1][0] + 3.5, K.WATER_SURFACE, FRONT_CLIP_Z),
                 'left'),
               buttress_lab(info, 140, 'Pier buttresses 130, 140, 150', 'right', dy=-2),
               lantern_lab(info, 150, 'Lantern post 150 on its pier buttress', 'right'),
               buttress_lab(info, 160, 'Abutment buttress 160 under its lantern post', 'right',
                            dy=0.5),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    vs_current(w, info, y_top)
    five(w, info, y_top)


def five(w7, i7, y_top):
    """The 5-wide option (Derek): short and long iso, long front, and 7 vs 5."""
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    o5 = K.WALL_BODY_OPENING_5
    P5 = f'{P}5'

    # --- short span
    w, info = K.build(K.short(body='wall', opening=o5), grid=True, west_x=WEST_X, body='wall',
                      opening=o5)
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X + 10, WEST_X + 20], ab
    ks = keystone_wx(info)
    e = info['xb'] + info['ox']
    render(w, fl, f'{OUT}/{P5}_short_iso.png', style=style, scale=SC_SHORT,
           title=f'Short span, {o5}-wide arch option: a buttress under each lantern post',
           note=sub(info, w),
           labels=[
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} on its abutment buttress', 'left'),
               L(f'Bank-end lantern post {WEST_X}', at(info, info['xa'] + 0.5, post_top(info, info['xa']), OUT_Z),
                 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}: 2 steps, joined to the post', 'left'),
               ring_lab(info, 0, f'Arch {o5} clear (113..117): diorite ring, springs one row higher',
                        'left'),
               block_lab(info, ks[0], f'Block post {ks[0]} on the keystone', 'right'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} on its abutment buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               plinth_lab(info, info['span'] + 7, 'Battered cobble plinth, 1 out', 'right'),
               L(f'Bank-end lantern post {e}', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall', opening=o5), grid=True, west_x=WEST_X, body='wall',
                      opening=o5)
    assert buttress_wx(info) == [110, 120, 130, 140, 150, 160], buttress_wx(info)
    p0 = info['piers'][0]
    render(w, fl, f'{OUT}/{P5}_long_iso.png', style=style, scale=SC_LONG,
           title=f'Long span, {o5}-wide arch option: 5-thick piers, every lantern post on a buttress',
           note=sub(info, w),
           labels=[
               lantern_lab(info, 110, 'Lantern post 110 on its abutment buttress', 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110', 'left'),
               lantern_lab(info, 120, 'Lantern post 120 on its pier buttress', 'left'),
               ring_lab(info, 0, f'Arches {o5} clear: diorite ring, deepslate springers', 'left'),
               buttress_lab(info, 120, f'Pier 118..122 ({info["pier_t"]} thick), buttress 120', 'left',
                            dy=-1.5),
               L('Pier footing as the wall\'s plinth',
                 at(info, p0[0] - 0.5, K.FOOTING_TOP + 0.6, -0.5), 'left'),
               block_lab(info, 135, 'Block post 135 on the keystone', 'right'),
               lantern_lab(info, 150, 'Lantern post 150 on its pier buttress', 'right'),
               buttress_lab(info, 150, 'Pier buttress 150', 'right', dy=-1.5),
               lantern_lab(info, 160, 'Lantern post 160 on its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    # --- long span front elevation, in-game X
    render(w, ortho('front'), f'{OUT}/{P5}_front.png', style=style, scale=SC_FRONT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=G.guides(info, y_top, z=FRONT_CLIP_Z,
                           gaps=[(K.BED, K.WATER_SURFACE - G.GUIDE_GAP),
                                 (y_top + G.GUIDE_GAP, y_top + G.GUIDE_LIFT)]),
           title=f'Long span, {o5}-wide arch option: front elevation, in-game X and Y',
           note=('Dashed (below the water and above the lanterns): world x ending in 0 (gold: lantern posts) and in 5 (blue: block posts). '
                 f'Piers {info["pier_t"]} thick centred on 120..150; arches {o5} clear centred on 115..155.\n'
                 + sub(info, w)),
           labels=[
               L('Bank-end lantern post 100', at(info, info['xa'] + 0.5, post_top(info, info['xa']), OUT_Z),
                 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110 under its lantern post', 'left'),
               buttress_lab(info, 120, 'Pier 118..122, buttress 120 under its lantern post', 'left', dy=-2),
               block_lab(info, 125, 'Block post 125 on the keystone', 'left'),
               L('Water surface y=63', at(info, info['bays'][1][0] + 2.5, K.WATER_SURFACE, FRONT_CLIP_Z),
                 'left'),
               L(f'Springing y={info["springs"][2]}, keystone y={info["springs"][2] + info["rises"][2]} (as the 7-wide)',
                 at(info, info['bays'][2][1] + 0.5, info['springs'][2] + 0.5, 0), 'right'),
               buttress_lab(info, 140, 'Pier buttresses 130, 140, 150', 'right', dy=-2),
               L('Lantern post 150 on its pier buttress',          # on its shaft: clear of the 170 leader
                 at(info, loc(info, 150) + 0.5, G.para_y(info, loc(info, 150)) + 1.5, OUT_Z), 'right'),
               buttress_lab(info, 160, 'Abutment buttress 160 under its lantern post', 'right',
                            dy=0.5),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), OUT_Z),
                 'right'),
           ])

    vs_five(w7, i7, w, info)


def vs_five(w7, i7, w5, i5):
    """Long span front elevations: the 7-wide (top) above the 5-wide (bottom), same world x."""
    w = World()
    w.blocks.update(w5.blocks)
    for (x, y, z), b in w7.blocks.items():
        w.blocks[(x, y + VS_DY, z)] = b
    gl = []
    for x in range(i5['xa'] + 1, i5['xb']):
        wx = x + i5['ox']
        if wx % G.RULER_STEP == 0:
            col = G.GOLD if wx % K.POST_GRID == 0 else G.BLUE_LINE
            for dy in (0, VS_DY):
                gl.append(((wx + 0.5, K.BED + dy, FRONT_CLIP_Z),
                           (wx + 0.5, K.WATER_SURFACE - 0.2 + dy, FRONT_CLIP_Z), col))
    up = lambda pt: (pt[0], pt[1] + VS_DY, pt[2])        # noqa: E731

    def arch_lab(info, k, text, side, lift=False):
        b0, b1 = info['bays'][k]
        x = b1 + 0.5
        y = info['springs'][k] + 0.5
        pt = at(info, x, y, 0)
        return L(text, up(pt) if lift else pt, side)

    o7, o5 = i7['opening'], i5['opening']
    render(w, ortho('front'), f'{OUT}/{P}_7_vs_5.png', style=style, scale=SC_VS,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=lambda y: '', ruler_vtitle=' ',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X', ruler_major=K.POST_GRID, guides=gl,
           title=f'The wall-body bridge, {o7}-wide arches (top) and {o5}-wide arches (bottom), on the same world x',
           note=(f'Top: {o7}-wide (default): arches {o7} clear between {i7["pier_t"]}-thick piers, springing '
                 f'y={i7["springs"][0]}, rise {i7["rises"][0]}, abutments {K.WALL_BODY_ABUT} long.\n'
                 f'Bottom: {o5}-wide (option, Derek): arches {o5} clear between {i5["pier_t"]}-thick piers, springing '
                 f'y={i5["springs"][0]}, rise {i5["rises"][0]} (same crown), abutments {K.WALL_BODY_ABUT_5} long. '
                 'Both: 10-block bays, piers and buttresses on 120..150, block posts on the keystones on the 5s, '
                 'ends 100..170. Stacking gap is a drawing gap only'),
           labels=[
               L(f'{o7}-wide: piers {i7["pier_t"]} thick on the 0-lines',
                 up(at(i7, loc(i7, 120) + 0.5, K.FOOTING_TOP + 2.5, 0)), 'left'),
               arch_lab(i7, 0, f'{o7}-wide: arch {o7} clear, springing y={i7["springs"][0]}', 'left', lift=True),
               L(f'{o7}-wide: lantern post on its buttress (150)',
                 up(at(i7, loc(i7, 150) + 0.5, post_top(i7, loc(i7, 150)), OUT_Z)), 'right'),
               L(f'{o7}-wide: block post on the keystone (145)',
                 up(at(i7, loc(i7, 145) + 0.5, G.para_y(i7, loc(i7, 145)) + 0.5, OUT_Z)), 'right'),
               arch_lab(i5, 0, f'{o5}-wide: arch {o5} clear, springing y={i5["springs"][0]}', 'left'),
               L(f'{o5}-wide: piers {i5["pier_t"]} thick on the 0-lines',
                 at(i5, loc(i5, 120) + 0.5, K.FOOTING_TOP + 1.5, 0), 'left'),
               L(f'{o5}-wide: lantern post on its buttress (150)',
                 at(i5, loc(i5, 150) + 0.5, post_top(i5, loc(i5, 150)), OUT_Z), 'right'),
               L(f'{o5}-wide: block post on the keystone (145)',
                 at(i5, loc(i5, 145) + 0.5, G.para_y(i5, loc(i5, 145)) + 0.5, OUT_Z), 'right'),
           ])


def vs_current(wall_body, info, y_top):
    """Front elevation: a run of the wall (stand-in, top), the wall-body bridge
    (middle) and the current grid bridge (bottom), on the same world x."""
    cur, ci = K.build(K.long(), grid=True, west_x=WEST_X)
    w = World()
    w.blocks.update(cur.blocks)
    for (x, y, z), b in wall_body.blocks.items():
        w.blocks[(x, y + VS_DY, z)] = b
    g = y_top + VS_DY + VS_WALL_LIFT
    run = World()
    walk = G.wall_standin(run, *G.WALL_X, g)
    w.blocks.update(run.blocks)
    ax, bx = G.WALL_X
    gl = []
    for x in range(info['xa'] + 1, info['xb']):
        wx = x + info['ox']
        if wx % G.RULER_STEP == 0:
            col = G.GOLD if wx % K.POST_GRID == 0 else G.BLUE_LINE
            gl.append(((wx + 0.5, K.BED, FRONT_CLIP_Z), (wx + 0.5, K.WATER_SURFACE - 0.2, FRONT_CLIP_Z), col))
    up = lambda pt: (pt[0], pt[1] + VS_DY, pt[2])        # noqa: E731
    render(w, ortho('front'), f'{OUT}/{P}_vs_current.png', style=style, scale=SC_VS,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=lambda y: '', ruler_vtitle=' ',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X', ruler_major=K.POST_GRID, guides=gl,
           title='The wall, the wall-body bridge and the current bridge on the same world x',
           note=(f'Top: a run of the castle wall (x = {ax}..{bx}; stand-in from its block stacks: '
                 'buttressed curtain, corbelled parapet, buttresses joined to the lantern posts).\n'
                 'Middle: the long span with the castle wall\'s body (body=\'wall\', 10-block bays, ends 100..170). '
                 'Bottom: the current grid bridge (body=\'plain\', unchanged, ends 100..163). '
                 'Stacking gaps are drawing gaps only'),
           labels=[
               L(f'Wall: buttress joined to the lantern post on x = {WEST_X + 20}',
                 (WEST_X + 20.5, g + 2.5, -1), 'left'),
               L('Wall: parapet corbelled 1 out, rail and posts on it',
                 (WEST_X + 13.5, walk - 0.5, -1), 'left'),
               L('Wall body: a buttress under every lantern post, every 10, as on the wall',
                 up(at(info, loc(info, 120) + 0.5, course_y(info, loc(info, 120)) - 2.5, -1)), 'left'),
               L('Wall body: abutment buttress under the lantern post on x = 160',
                 up(at(info, loc(info, 160) + 0.5, course_y(info, loc(info, 160)) - 1.5, -1)), 'right'),
               L('Wall body: block posts on the 5s on the keystones',
                 up(at(info, loc(info, 135) + 0.5, course_y(info, loc(info, 135)) + 0.5, -1)), 'right'),
               L('Current: flat face, cornice of upside-down stairs, rail on the face',
                 at(ci, loc(ci, 134) + 0.5, ci['walk0'] - 0.5, -1), 'right'),
               L('Current: plain piers, footing 1 out', at(ci, loc(ci, 126) + 0.5, K.FOOTING_TOP + 2.5, 0),
                 'left'),
           ])


if __name__ == '__main__':
    main()
