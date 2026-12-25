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
    out/arch_bridge_wallbody_narrow_short_iso.png   the 5-across option (parapet_out=0): short span
    out/arch_bridge_wallbody_narrow_long_iso.png    the 5-across option: long span
    out/arch_bridge_wallbody_width_compare.png      cross-sections through the lantern post 110
                                              and the crown 115: 7 across (left) and 5 across
                                              (right), z ruler
    out/arch_bridge_wallbody_flush_short_iso.png    the 5-wide-throughout option
                                              (parapet_out='flush'): short span
    out/arch_bridge_wallbody_flush_long_iso.png     the 5-wide-throughout option: long span
    out/arch_bridge_wallbody_flush_section.png      its cross-sections through the lantern
                                              post 110 (left) and the crown 115 (right), z ruler
    out/arch_bridge_wallbody_endpier_short_iso.png  the 2x2 bank-end posts (end_post='2x2'):
                                              short span
    out/arch_bridge_wallbody_endpier_long_iso.png   the 2x2 bank-end posts: long span
    out/arch_bridge_wallbody_endpier_closeup.png    the 2x2 bank-end posts: the west end close up
    out/arch_bridge_wallbody20_short_iso.png  the 20-block bay option (bay=20), 5 wide throughout:
                                              short span
    out/arch_bridge_wallbody20_long_iso.png   the 20-block bay option: long span
    out/arch_bridge_wallbody20_front.png      the 20-block bay option: long span front elevation,
                                              in-game X ruler
    out/arch_bridge_wallbody_10_vs_20.png     long span front elevations, 5 wide throughout:
                                              10-block bays (top) above 20-block bays (bottom),
                                              on the same world x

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

The other reading of "5 blocks wide instead of 7": the width across the top.
The option build(..., body='wall', parapet_out=0) (K.PARAPET_OUT_NARROW)
puts the rail and posts back on the deck faces (z = 0 and z = 4, the same
stacks), so the bridge is 5 across parapet to parapet with the plain
bridge's 3-wide walk (andesite kerbs, stone-brick paving); the corbel course
of upside-down stone-brick stairs stays on z = -1 and z = 5 one row under
the parapet (walk - 1, the plain bridge's cornice row) as the wall's corbel,
with a full stone brick under every lantern post and on top of every
buttress; the crown keystones stay flush in the face. Buttresses, plinth,
arches (7 clear), bays, ends and colours as the default 7 across.

Then Derek: "The whole bridge. I like the fences on the edge but I want to
see it only 5 total blocks wide." The option build(..., body='wall',
parapet_out='flush') (K.PARAPET_OUT_FLUSH): rail and posts (the same
stacks) on the deck faces z = 0 and z = 4, walk 3, and nothing outside
z 0..4 from the arch crown row up: no corbel course, no cornice. Below it
the wall's features stay: the buttresses (their columns rise to the row
under the crown row and meet the deck face under their lantern posts), the
cutwaters, the plinth and the footings.

"Also try a different version with the 7 wide top still, but a 2x2 post on
the ground connection sides." The option build(..., body='wall',
end_post='2x2') (K.END_POST_2X2) on the default 7 across: each bank-end
lantern post becomes a 2x2 gate pier on each corner of each end (the end
column on the 0-line and the next one inward, by z -1 and 0 downstream, z 4
and 5 upstream): two rows of stone bricks from rail level, stone-brick slab
caps, and on the outer 0-line corner a stone-brick wall and a lantern level
with the lantern posts'; it stands on the parapet row and the deck's face row
where they meet the level bank, and the rail runs into it.

Then Derek: "What if the arches of the bridge were 20 long instead of 10? Keep
the buttress on each 20, keep the posts on each 10." The option build(...,
body='wall', bay=20) (K.WALL_BODY_BAY_20), shown 5 wide throughout
(parapet_out='flush', Derek's latest): piers and their buttresses on the
world x that are multiples of 20, one 17-clear arch between each pair centred
on the odd 10-line; lantern posts still on every 0-line (on the 20s over the
buttresses, on the odd 10s over the crown keystones), block posts on the 5s.
A 17-wide two-centred arch would not fit under the deck, so the deck keeps
its height (walk y=71) and the arches are four-centred (Tudor) pointed arches
springing at the waterline, rise 6, diorite rings, chiseled keystones,
deepslate springers. The abutments keep the 10-block bay's rule (12 long, the
abutment buttress the first 20-line in from each end), so the bank ends land
on the odd 10-lines: short 90..130 (one arch on 110), long 90..170 (three
arches on 110, 130, 150).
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
NARROW_OUT = K.PARAPET_OUT_NARROW   # USER (Derek): a version 5 wide across instead of 7
SC_SECTION = 30          # ESTIMATE (view only): px per block, the width comparison's sections
SECTION_X = (110, 115)   # COUNT (the grid): sections through a lantern post on its abutment
                         # buttress (110) and an arch crown under a block post (115)
SECTION_Z = (-4, 8)      # ESTIMATE (view only): z kept in each section, 3 past the buttresses
SECTION_DZ = 16          # ESTIMATE (view only): z offset of the 5-across sections (a drawing gap)
SECTION_DY = 14          # ESTIMATE (view only): rows between the 110 (top) and 115 (bottom) rows
FLUSH = K.PARAPET_OUT_FLUSH   # USER (Derek): the whole bridge 5 wide, fences on the edge
END_PIER = K.END_POST_2X2     # USER (Derek): 2x2 posts at the bank ends
SC_CLOSE = 80            # ESTIMATE (view only): px per block, the 2x2 end-post close-up
CLOSE_X = (-3, 11)       # ESTIMATE (view only): world x kept in the close-up, from the west bank
                         # end (3 columns of bank beyond it, past the lantern post on 110)
CLOSE_Z = (-4, 8)        # ESTIMATE (view only): z kept in the close-up, 3 past the 2x2 posts
CLOSE_DY = 4             # ESTIMATE (view only): rows kept below the walk in the close-up
FLUSH_SECTION_DZ = 14    # ESTIMATE (view only): z offset of the 115 section beside the 110 one


def at(info, x, y, z):
    return (x + info['ox'], y, z)


def loc(info, wx):
    return wx - info['ox']


def course_y(info, x):
    """Corbel course row of local column x (walk - 2; 5 across: walk - 1)."""
    return info['walk'][x] - info['course_dy']


def face_z(info):
    """Downstream plane of the rail and posts: -1 corbelled out, 0 on the deck face (5 across)."""
    return info['faces'][0]


def buttress_wx(info, kind=None):
    return [x + info['ox'] for x, k in info['buttresses'] if kind in (None, k)]


def keystone_wx(info):
    return sorted(x + info['ox'] for (x, z), v in info['corbel_course'].items()
                  if v == 'keystone' and z == OUT_Z)


def post_top(info, x):
    return G.para_y(info, x) + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 0.4


def lantern_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, post_top(info, x), face_z(info)), side)


def block_lab(info, wx, text, side):
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, G.para_y(info, x) + 0.5, face_z(info)), side)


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
    narrow()
    twenty()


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



# ---------------------------------------------------------------- 5 across (parapet_out=0)
PN = f'{P}_narrow'


def across(info):
    """(z0, z1) of the parapet line, parapet to parapet, and the walk's width."""
    z0, z1 = info['faces']
    return z0, z1, z1 - z0 + 1, z1 - z0 - 1


def narrow_note(info, w):
    z0, z1, top, walk = across(info)
    n = len(info['openings'])
    return (f'5 across (option, Derek: "5 blocks wide instead of 7"; body=\'wall\', parapet_out=0): rail and posts '
            f'on the deck faces z = {z0} and z = {z1}, {top} across parapet to parapet, walk {walk} (kerbs, paving); '
            f'the corbel course of upside-down stone-brick stairs on z = -1 and z = {K.DECK_W} one row under the '
            'parapet, a full brick under every lantern post and on every buttress.\n'
            f'{n} pointed arch{"es" if n > 1 else ""} {info["opening"]} clear on {K.WALL_BODY_BAY}-block bays, '
            f'buttresses x = {", ".join(map(str, buttress_wx(info)))}, keystones flush; bank ends '
            f'{info["xa"] + info["ox"]} and {info["xb"] + info["ox"]} ({info["length"]} long, walk y={info["walk0"]}); '
            f'{len(w.blocks)} blocks with terrain; sizes ESTIMATE')


def narrow():
    """The 5-across option: short and long iso, and the width comparison."""
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    kw = dict(grid=True, west_x=WEST_X, body='wall', parapet_out=NARROW_OUT)

    # --- short span
    w, info = K.build(K.short(body='wall'), **kw)
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X + 10, WEST_X + 20] and across(info)[2:] == (5, 3), (ab, across(info))
    fz, e = face_z(info), info['xb'] + info['ox']
    crown = (info['bays'][0][0] + info['bays'][0][1]) // 2 + info['ox']
    render(w, fl, f'{OUT}/{PN}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span with the castle wall\'s body, 5 across: the parapet on the deck faces',
           note=narrow_note(info, w),
           labels=[
               L(f'Bank-end lantern post {WEST_X}', at(info, info['xa'] + 0.5, post_top(info, info['xa']), fz),
                 'left'),
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} on the deck face, over its buttress', 'left'),
               course_lab(info, ab[0], 'Full brick: buttress joined under the post', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}: 2 steps', 'left'),
               ring_lab(info, 0, f'Arch {K.WALL_BODY_OPENING} clear: diorite ring, deepslate springers',
                        'left'),
               L('5 across (parapet to parapet), walk 3',
                 at(info, loc(info, crown + 3) + 0.5, info['walk0'] + 0.1, K.DECK_W / 2), 'right'),
               block_lab(info, crown, f'Block post {crown} over the flush keystone', 'right'),
               course_lab(info, crown + 2, 'Corbel course: upside-down stairs, 1 out, under the parapet',
                          'right'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} over its buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               plinth_lab(info, info['span'] + 3, 'Battered cobble plinth, 1 out', 'right'),
               L(f'Bank-end lantern post {e}', at(info, info['xb'] + 0.5, post_top(info, info['xb']), fz),
                 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall'), **kw)
    assert buttress_wx(info) == [110, 120, 130, 140, 150, 160], buttress_wx(info)
    p0 = info['piers'][0]
    render(w, fl, f'{OUT}/{PN}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span with the castle wall\'s body, 5 across: every lantern post over a buttress',
           note=narrow_note(info, w),
           labels=[
               lantern_lab(info, 110, 'Lantern post 110 over its abutment buttress', 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110', 'left'),
               lantern_lab(info, 120, 'Lantern post 120 over its pier buttress', 'left'),
               ring_lab(info, 0, 'Arches 7 clear: diorite ring, deepslate springers', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 10)', 'left', dy=-3),
               L('Pier footing as the wall\'s plinth',
                 at(info, p0[0] - 0.5, K.FOOTING_TOP + 0.6, -0.5), 'left'),
               L('5 across (parapet to parapet), walk 3',
                 at(info, loc(info, 138) + 0.5, info['walk0'] + 0.1, K.DECK_W / 2), 'right'),
               course_lab(info, 143, 'Corbel course one row under the parapet', 'right'),
               lantern_lab(info, 150, 'Lantern post 150 over its pier buttress', 'right'),
               buttress_lab(info, 150, 'Pier buttress 150', 'right', dy=-1.5),
               lantern_lab(info, 160, 'Lantern post 160 over its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), face_z(info)),
                 'right'),
           ])

    width_compare()
    flush()
    endpier()


def width_compare():
    """Cross-sections of the short span, looking west from +x, through the lantern post 110
    (top row) and the crown 115 (bottom row): 7 across (left), 5 across (right), z ruler."""
    w7, i7 = K.build(K.short(body='wall'), grid=True, west_x=WEST_X, body='wall')
    w5, i5 = K.build(K.short(body='wall'), grid=True, west_x=WEST_X, body='wall', parapet_out=NARROW_OUT)
    z0, z1 = SECTION_Z
    sx0, sx1 = SECTION_X
    w = World()
    for src, dz in ((w7, 0), (w5, SECTION_DZ)):
        for (x, y, z), b in src.blocks.items():
            if z0 <= z <= z1 and x in SECTION_X:
                dy = SECTION_DY if x == sx0 else 0
                w.blocks[(sx0, y + dy, z + dz)] = b
    zl = lambda z: (str(z) if z0 <= z <= z1 else str(z - SECTION_DZ)   # noqa: E731
                    if z0 <= z - SECTION_DZ <= z1 else '')
    walk = i7['walk0']

    def pt(info, z, y, dz, top):
        return (sx0 + 0.5, y + (SECTION_DY if top else 0), z + dz)

    a7, a5 = across(i7), across(i5)
    labs = []
    for info, dz, (fa, fb, top, wk), side in ((i7, 0, a7, 'left'), (i5, SECTION_DZ, a5, 'right')):
        name = f'{top} across'
        labs += [
            L(f'{name} (parapet to parapet), walk {wk}: rail and posts on z = {fa} and z = {fb}',
              pt(info, (fa + fb + 1) / 2, walk + 0.1, dz, True), side),
            L(f'{name}: lantern post 110 (z = {fa})',
              pt(info, fa + 0.5, post_top(info, loc(info, sx0)), dz, True), side),
            L(f'{name}: full brick at y={course_y(info, loc(info, sx0))} joins buttress and post',
              pt(info, -0.5, course_y(info, loc(info, sx0)) + 0.5, dz, True), side),
            L(f'{name}: buttress 110, 2 steps (z = -1, -2)',
              pt(info, -1.5, course_y(info, loc(info, sx0)) - 4.5, dz, True), side),
            L(f'{name}: block post 115 (z = {fa})',
              pt(info, fa + 0.5, G.para_y(info, loc(info, sx1)) + 0.5, dz, False), side),
            L(f'{name}: corbel stair at y={course_y(info, loc(info, sx1))}'
              + (', parapet row on it' if info['parapet_out'] else ', the cornice under the rail'),
              pt(info, -0.5, course_y(info, loc(info, sx1)) + 0.5, dz, False), side),
            L(f'{name}: crown keystone' + (' projects into the course' if info['parapet_out'] else ' flush'),
              pt(info, (-0.5 if info['parapet_out'] else 0.5), walk - 2 + 0.5, dz, False), side),
        ]
    render(w, ortho('right'), f'{OUT}/{P}_width_compare.png', style=style, scale=SC_SECTION,
           ruler=True, grid=True, ruler_hfmt=zl, ruler_htitle='z across the deck (z = 0: downstream face)',
           ruler_vfmt=lambda y: f'y{y - SECTION_DY}' if y >= walk - 12 + SECTION_DY else f'y{y}',
           ruler_vtitle='in-game Y',
           title='Across the deck: 7 across (default, left) and 5 across (option, right)',
           note=(f'Cross-sections of the short span looking west (downstream face on the left): top row through the '
                 f'lantern post {sx0} on its abutment buttress, bottom row through the arch crown and block post {sx1}.\n'
                 f'7 across: parapet corbelled 1 out (rail and posts on z = -1 and z = {K.DECK_W}, parapet row at y={walk - 1}, '
                 f'corbel stairs at y={walk - 2}), walk 5 (z 0..4). 5 across: rail and posts on the deck faces '
                 f'(z = 0 and z = {K.DECK_W - 1}), corbel stairs at y={walk - 1} on z = -1 and z = {K.DECK_W}, walk 3 '
                 '(z 1..3). Buttresses, arch and plinth the same. Gaps between the four sections are drawing gaps only'),
           labels=labs)



# ---------------------------------------------------------------- 5 wide throughout (parapet_out='flush')
PF = f'{P}_flush'


def flush_note(info, w):
    z0, z1, top, walk = across(info)
    n = len(info['openings'])
    return (f'5 wide throughout (option, Derek: "the whole bridge ... only 5 total blocks wide"; body=\'wall\', '
            f'parapet_out=\'flush\'): rail and posts on the deck faces z = {z0} and z = {z1}, walk {walk}, and '
            'nothing outside z 0..4 from the arch crown row up (no corbel course, no cornice).\n'
            'Below it the wall\'s features: buttresses x = '
            f'{", ".join(map(str, buttress_wx(info)))} (their columns meet the deck face under the lantern posts), '
            f'cutwaters, plinth, footings; {n} pointed arch{"es" if n > 1 else ""} {info["opening"]} clear, bank '
            f'ends {info["xa"] + info["ox"]} and {info["xb"] + info["ox"]} ({info["length"]} long, walk '
            f'y={info["walk0"]}); {len(w.blocks)} blocks with terrain; sizes ESTIMATE')


def col_top_lab(info, wx, text, side):
    """The top brick of the buttress column on x = wx (flush: the row under the crown row)."""
    x = loc(info, wx)
    return L(text, at(info, x + 0.5, course_y(info, x) - 0.5, OUT_Z), side)


def flush():
    """The 5-wide-throughout option: short and long iso, and its cross-sections."""
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    kw = dict(grid=True, west_x=WEST_X, body='wall', parapet_out=FLUSH)

    # --- short span
    w, info = K.build(K.short(body='wall'), **kw)
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X + 10, WEST_X + 20] and across(info)[2:] == (5, 3), (ab, across(info))
    fz, e = face_z(info), info['xb'] + info['ox']
    crown = (info['bays'][0][0] + info['bays'][0][1]) // 2 + info['ox']
    render(w, fl, f'{OUT}/{PF}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span with the castle wall\'s body, 5 wide throughout: fences on the deck edge',
           note=flush_note(info, w),
           labels=[
               L(f'Bank-end lantern post {WEST_X}', at(info, info['xa'] + 0.5, post_top(info, info['xa']), fz),
                 'left'),
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} on the deck edge (z = 0)', 'left'),
               col_top_lab(info, ab[0], 'Buttress column meets the deck face under the post', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}: 2 steps', 'left', dy=-1),
               ring_lab(info, 0, f'Arch {K.WALL_BODY_OPENING} clear: diorite ring, deepslate springers',
                        'left'),
               L('5 wide (z 0..4), walk 3',
                 at(info, loc(info, crown + 3) + 0.5, info['walk0'] + 0.1, K.DECK_W / 2), 'right'),
               block_lab(info, crown, f'Block post {crown} over the flush keystone', 'right'),
               L('Flush face: no corbel course or cornice',
                 at(info, loc(info, crown + 2) + 0.5, info['walk0'] - 1.5, 0), 'right'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} over its buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               plinth_lab(info, info['span'] + 3, 'Battered cobble plinth, 1 out', 'right'),
               L(f'Bank-end lantern post {e}', at(info, info['xb'] + 0.5, post_top(info, info['xb']), fz),
                 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall'), **kw)
    assert buttress_wx(info) == [110, 120, 130, 140, 150, 160], buttress_wx(info)
    p0 = info['piers'][0]
    render(w, fl, f'{OUT}/{PF}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span with the castle wall\'s body, 5 wide throughout: every lantern post over a buttress',
           note=flush_note(info, w),
           labels=[
               lantern_lab(info, 110, 'Lantern post 110 over its abutment buttress', 'left'),
               buttress_lab(info, 110, 'Abutment buttress 110', 'left'),
               lantern_lab(info, 120, 'Lantern post 120 over its pier buttress', 'left'),
               ring_lab(info, 0, 'Arches 7 clear: diorite ring, deepslate springers', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 10)', 'left', dy=-3),
               L('Pier footing as the wall\'s plinth',
                 at(info, p0[0] - 0.5, K.FOOTING_TOP + 0.6, -0.5), 'left'),
               L('5 wide (z 0..4), walk 3',
                 at(info, loc(info, 138) + 0.5, info['walk0'] + 0.1, K.DECK_W / 2), 'right'),
               L('Flush face: no corbel course',
                 at(info, loc(info, 143) + 0.5, info['walk0'] - 1.5, 0), 'right'),
               lantern_lab(info, 150, 'Lantern post 150 over its pier buttress', 'right'),
               buttress_lab(info, 150, 'Pier buttress 150', 'right', dy=-1.5),
               lantern_lab(info, 160, 'Lantern post 160 over its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), face_z(info)),
                 'right'),
           ])

    flush_section()


def flush_section():
    """Cross-sections of the 5-wide-throughout short span looking west from +x: through the
    lantern post 110 on its buttress (left) and the crown 115 under its block post (right)."""
    w5, info = K.build(K.short(body='wall'), grid=True, west_x=WEST_X, body='wall', parapet_out=FLUSH)
    z0, z1 = SECTION_Z
    sx0, sx1 = SECTION_X
    dz = FLUSH_SECTION_DZ
    w = World()
    for (x, y, z), b in w5.blocks.items():
        if z0 <= z <= z1 and x in SECTION_X:
            w.blocks[(sx0, y, z + (dz if x == sx1 else 0))] = b
    zl = lambda z: (str(z) if z0 <= z <= z1 else str(z - dz)   # noqa: E731
                    if z0 <= z - dz <= z1 else '')
    walk = info['walk0']
    fa, fb, top, wk = across(info)
    x0, x1 = loc(info, sx0), loc(info, sx1)
    pt = lambda z, y, right=False: (sx0 + 0.5, y, z + (dz if right else 0))   # noqa: E731
    labs = [
        L(f'Lantern post {sx0} on the deck edge (z = {fa})', pt(fa + 0.5, post_top(info, x0)), 'left'),
        L(f'Rail and posts on z = {fa} and z = {fb}: {top} wide, walk {wk}', pt((fa + fb + 1) / 2, walk + 0.1),
          'left'),
        L('Nothing outside z 0..4 from the crown row up', pt(-0.5, walk - 1.5), 'left'),
        L(f'Buttress {sx0}: column to y={course_y(info, x0) - 1}, meets the face under the post',
          pt(-0.5, course_y(info, x0) - 0.5), 'left'),
        L(f'Buttress {sx0}: lower step (z = -2), deepslate cap', pt(-1.5, course_y(info, x0) - 4.5), 'left'),
        L(f'Block post {sx1} on the deck edge (z = {fa})', pt(fa + 0.5, G.para_y(info, x1) + 0.5, True),
          'right'),
        L(f'Crown keystone flush in the face (y={walk - 2})', pt(0.5, walk - 1.5, True), 'right'),
        L('Upstream face flush too (z = 4)', pt(fb + 0.5, walk - 1.5, True), 'right'),
    ]
    render(w, ortho('right'), f'{OUT}/{PF}_section.png', style=style, scale=SC_SECTION,
           ruler=True, grid=True, ruler_hfmt=zl, ruler_htitle='z across the deck (z = 0: downstream face)',
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           title='5 wide throughout: cross-sections through the lantern post 110 and the crown 115',
           note=(f'The short span with parapet_out=\'flush\', looking west (downstream face on the left): left through '
                 f'the lantern post {sx0} on its abutment buttresses, right through the arch crown and block post {sx1}.\n'
                 f'Rail and posts on the deck faces (z = {fa} and z = {fb}), walk {wk} (z 1..3), and nothing outside '
                 f'z 0..4 from the crown row (y={walk - 2}) up; the buttresses stop at y={walk - 3} under it. '
                 'The gap between the two sections is a drawing gap only'),
           labels=labs)


# ---------------------------------------------------------------- 2x2 bank-end posts (end_post='2x2')
PE = f'{P}_endpier'


def pier_top(info, x):
    return info['walk'][x] + K.END_PIER_BODY + 0.5


def endpier_note(info, w):
    ox, xa, xb = info['ox'], info['xa'], info['xb']
    n = len(info['openings'])
    return ('2x2 bank-end posts (option, Derek: "the 7 wide top still, but a 2x2 post on the ground connection sides"; '
            'body=\'wall\', end_post=\'2x2\'): on each corner of each end a 2x2 pier, '
            f'x = {xa + ox}..{xa + ox + 1} and {xb + ox - 1}..{xb + ox} by z = -1..0 and z = {K.DECK_W - 1}..{K.DECK_W}: '
            f'{K.END_PIER_BODY} rows of stone bricks from rail level, stone-brick slab caps, a stone-brick wall and a '
            'lantern on the outer corner (level with the lantern posts\'); the rail runs into it.\n'
            f'Otherwise the default wall body, 7 across: {n} pointed arch{"es" if n > 1 else ""} {info["opening"]} '
            f'clear, buttresses x = {", ".join(map(str, buttress_wx(info)))} under the lantern posts, ends '
            f'{xa + ox} and {xb + ox} ({info["length"]} long, walk y={info["walk0"]}); {len(w.blocks)} blocks with '
            'terrain; sizes ESTIMATE')


def endpier():
    """The 2x2 bank-end posts: short and long iso, and a close-up of the west end."""
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    kw = dict(grid=True, west_x=WEST_X, body='wall', end_post=END_PIER)

    # --- short span
    w, info = K.build(K.short(body='wall'), **kw)
    ab = buttress_wx(info, 'abutment')
    xa, xb = info['xa'], info['xb']
    e = xb + info['ox']
    ks = keystone_wx(info)
    render(w, fl, f'{OUT}/{PE}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span with the castle wall\'s body, 7 across, 2x2 posts at the bank ends',
           note=endpier_note(info, w),
           labels=[
               L(f'2x2 end post {WEST_X}..{WEST_X + 1}: lantern on its outer corner',
                 at(info, xa + 0.5, post_top(info, xa), OUT_Z), 'left'),
               L('2x2 end post, upstream corner', at(info, xa + 1, pier_top(info, xa), K.DECK_W + 0.5), 'left'),
               L('Rail runs into the 2x2 post', at(info, xa + 2.5, info['walk'][xa + 2] + 0.5, OUT_Z), 'left'),
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} on its abutment buttress', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}', 'left'),
               block_lab(info, ks[0], f'Block post {ks[0]} on the keystone', 'right'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} on its abutment buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               L(f'2x2 end post {e - 1}..{e}', at(info, xb + 0.5, post_top(info, xb), OUT_Z), 'right'),
               L('Walk narrows to 3 between the end posts',
                 at(info, xb - 0.5, info['walk'][xb] + 0.05, K.DECK_W / 2), 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall'), **kw)
    xa, xb = info['xa'], info['xb']
    render(w, fl, f'{OUT}/{PE}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span with the castle wall\'s body, 7 across, 2x2 posts at the bank ends',
           note=endpier_note(info, w),
           labels=[
               L(f'2x2 end post {WEST_X}..{WEST_X + 1}', at(info, xa + 0.5, post_top(info, xa), OUT_Z), 'left'),
               lantern_lab(info, 110, 'Lantern post 110 on its abutment buttress', 'left'),
               lantern_lab(info, 120, 'Lantern post 120 on its pier buttress', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 10)', 'left', dy=-1.5),
               block_lab(info, 135, 'Block post 135 on the keystone', 'right'),
               lantern_lab(info, 160, 'Lantern post 160 on its abutment buttress', 'right'),
               L('2x2 end post 169..170', at(info, xb + 0.5, post_top(info, xb), OUT_Z), 'right'),
               L('2x2 end post, upstream corner', at(info, xb, pier_top(info, xb), K.DECK_W + 0.5), 'right'),
           ])

    # --- close-up of the west end
    w, info = K.build(K.short(body='wall'), **kw)
    xa = info['xa']
    y = info['walk'][xa]
    cx = (WEST_X + CLOSE_X[0], WEST_X + CLOSE_X[1])
    render(w, fl, f'{OUT}/{PE}_closeup.png', style=style, scale=SC_CLOSE,
           clip={'x': cx, 'z': CLOSE_Z, 'y': (y - CLOSE_DY, None)}, light_world=w,
           title=f'The 2x2 bank-end posts, west end ({WEST_X}) close up',
           note=('Each corner of each bank end: a 2x2 pier on the end column (on the 0-line) and the next one inward, '
                 f'by the two outer z columns of its side\n(z -1, 0 downstream; z {K.DECK_W - 1}, {K.DECK_W} upstream). '
                 f'{K.END_PIER_BODY} rows of weathered stone bricks from rail level (one row above the rail\'s top), '
                 'bottom stone-brick slab caps,\na stone-brick wall and a lantern on the outer corner over the '
                 'parapet line, level with the lantern posts\' lanterns.\n'
                 'It stands on the parapet row and the deck\'s face row where they meet the level bank; the rail '
                 'runs into its inner face;\nthe walk narrows to 3 between the piers. '
                 f'Shown: x = {cx[0]}..{cx[1]}, z = {CLOSE_Z[0]}..{CLOSE_Z[1]}, from y={y - CLOSE_DY} up'),
           labels=[
               L('Lantern on a stone-brick wall, outer corner (0-line)',
                 at(info, xa + 0.5, y + 3.4, OUT_Z), 'left'),
               L('Stone-brick slab caps', at(info, xa + 1.5, y + K.END_PIER_BODY + 0.5, OUT_Z), 'left'),
               L(f'{K.END_PIER_BODY} rows of stone bricks from rail level',
                 at(info, xa + 0.5, y + 0.5, OUT_Z - 0.01), 'left'),
               L('Parapet row on the level bank', at(info, xa + 1.5, y - 0.5, OUT_Z), 'left'),
               lantern_lab(info, WEST_X + 10, f'Lantern post {WEST_X + 10} (same lantern height)', 'right'),
               L(f'2x2 post upstream: z = {K.DECK_W - 1}..{K.DECK_W}',
                 at(info, xa + 1, y + K.END_PIER_BODY + 0.5, K.DECK_W), 'left'),
               L('Rail joins the post', at(info, xa + 2.5, y + 0.5, OUT_Z), 'right'),
               L('Path in line with the walk, 3 between the posts', at(info, xa - 0.5, y + 0.05, K.DECK_W / 2),
                 'left'),
               L(f'Block post {WEST_X + 5}', at(info, xa + 5.5, y + 0.5, OUT_Z), 'right'),
           ])


# ---------------------------------------------------------------- 20-block bays (bay=20)
P20 = f'{P}20'
BAY20 = K.WALL_BODY_BAY_20   # USER (Derek): arches 20 long, buttress on each 20, posts on each 10
WEST_X_20 = K.WALL_BODY_WEST_X_20   # ESTIMATE (K.WALL_BODY_WEST_X_20): west bank-end post of the 20-block bay
VS20_DY = 20             # ESTIMATE (view only): rows between the stacked bridges of the 10 vs 20 sheet


def keystone_lab(info, k, text, side):
    """The chiseled crown keystone of opening k on the downstream face."""
    b0, b1 = info['bays'][k]
    x = (b0 + b1) // 2
    return L(text, at(info, x + 0.5, info['springs'][k] + info['rises'][k] + 0.5, 0), side)


def twenty_note(info, w):
    ox = info['ox']
    n = len(info['openings'])
    crowns = [(b0 + b1) // 2 + ox for b0, b1 in info['bays']]
    return (f'20-block bays (option, Derek: "arches 20 long ... keep the buttress on each 20, keep the posts on each 10"; '
            f'body=\'wall\', bay={info["bay"]}), 5 wide throughout (parapet_out=\'flush\'): buttresses x = '
            f'{", ".join(map(str, buttress_wx(info)))} under their lantern posts; lantern posts over the crown keystones '
            f'x = {", ".join(map(str, crowns))}; block posts on the 5s.\n'
            f'{n} four-centred (Tudor) pointed arch{"es" if n > 1 else ""} {info["opening"]} clear between '
            f'{info["pier_t"]}-thick piers, springing y={info["springs"][0]} (the waterline), rise {info["rises"][0]}, '
            f'keystone y={info["springs"][0] + info["rises"][0]}; bank ends {info["xa"] + ox} and {info["xb"] + ox} '
            f'({info["length"]} long, walk y={info["walk0"]} as the 10-block bay); {len(w.blocks)} blocks with '
            'terrain; sizes ESTIMATE')


def twenty():
    """The 20-block bay option (5 wide throughout): short and long iso, long front, 10 vs 20."""
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    kw = dict(grid=True, west_x=WEST_X_20, body='wall', parapet_out=FLUSH, bay=BAY20)

    # --- short span
    w, info = K.build(K.short(body='wall', bay=BAY20), **kw)
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X_20 + 10, WEST_X_20 + 30], ab
    fz, xa, xb = face_z(info), info['xa'], info['xb']
    s0, e = xa + info['ox'], xb + info['ox']
    crown = (info['bays'][0][0] + info['bays'][0][1]) // 2 + info['ox']
    render(w, fl, f'{OUT}/{P20}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span on 20-block bays, 5 wide throughout: one Tudor arch between buttresses on the 20s',
           note=twenty_note(info, w),
           labels=[
               L(f'Bank-end lantern post {s0}', at(info, xa + 0.5, post_top(info, xa), fz), 'left'),
               lantern_lab(info, ab[0], f'Lantern post {ab[0]} over its abutment buttress', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]} (on a 20-line)', 'left', dy=-1),
               ring_lab(info, 0, f'Arch {info["opening"]} clear, four-centred: diorite ring, deepslate springers',
                        'left'),
               lantern_lab(info, crown, f'Lantern post {crown} over the crown', 'right'),
               block_lab(info, crown + 5, f'Block post {crown + 5} over the haunch', 'right'),
               keystone_lab(info, 0, f'Chiseled keystone {crown}, y={info["springs"][0] + info["rises"][0]}',
                            'left'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} over its abutment buttress', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=1.5),
               plinth_lab(info, info['span'] + 3, 'Battered cobble plinth, 1 out', 'right'),
               L(f'Bank-end lantern post {e}', at(info, xb + 0.5, post_top(info, xb), fz), 'right'),
           ])

    # --- long span
    w, info = K.build(K.long(body='wall', bay=BAY20), **kw)
    assert buttress_wx(info) == [100, 120, 140, 160] and WEST_X_20 == 90, buttress_wx(info)
    render(w, fl, f'{OUT}/{P20}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span on 20-block bays, 5 wide throughout: buttresses on the 20s, posts on every 10',
           note=twenty_note(info, w),
           labels=[
               L('Bank-end lantern post 90', at(info, info['xa'] + 0.5, post_top(info, info['xa']), face_z(info)),
                 'left'),
               lantern_lab(info, 100, 'Lantern post 100 over its abutment buttress', 'left'),
               buttress_lab(info, 100, 'Abutment buttress 100', 'left', dy=-1),
               lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               buttress_lab(info, 120, 'Pier buttress 120 (piers every 20)', 'left', dy=-3),
               ring_lab(info, 0, 'Arches 17 clear, four-centred: diorite ring, deepslate springers', 'left'),
               keystone_lab(info, 1, 'Chiseled keystone 130 under its lantern post', 'right'),
               block_lab(info, 145, 'Block post 145 over the haunch', 'right'),
               lantern_lab(info, 140, 'Lantern post 140 over its pier buttress', 'right'),
               buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-3),
               lantern_lab(info, 160, 'Lantern post 160 over its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), face_z(info)),
                 'right'),
           ])

    # --- long span front elevation, in-game X
    y_top = info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1
    sp, rs = info['springs'][2], info['rises'][2]
    render(w, ortho('front'), f'{OUT}/{P20}_front.png', style=style, scale=SC_FRONT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=G.guides(info, y_top, z=FRONT_CLIP_Z,
                           gaps=[(K.BED, K.WATER_SURFACE - G.GUIDE_GAP),
                                 (y_top + G.GUIDE_GAP, y_top + G.GUIDE_LIFT)]),
           title='Long span on 20-block bays, 5 wide throughout: front elevation, in-game X and Y',
           note=('Dashed (below the water and above the lanterns): world x ending in 0 (gold: lantern posts) and in 5 '
                 '(blue: block posts). Buttresses on 100, 120, 140, 160 (every 20) under their lantern posts; '
                 'arches centred on 110, 130, 150 under the other lantern posts.\n' + twenty_note(info, w)),
           labels=[
               L('Bank-end lantern post 90', at(info, info['xa'] + 0.5, post_top(info, info['xa']), face_z(info)),
                 'left'),
               buttress_lab(info, 100, 'Abutment buttress 100 under its lantern post', 'left'),
               lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               buttress_lab(info, 120, 'Pier 119..121, buttress 120 under its lantern post', 'left', dy=-2),
               L('Water surface y=63', at(info, info['bays'][1][0] + 4.5, K.WATER_SURFACE, FRONT_CLIP_Z),
                 'left'),
               block_lab(info, 135, 'Block post 135 over the haunch', 'right'),
               L(f'Springing y={sp} (waterline), keystone y={sp + rs}: four-centred, rise {rs}',
                 at(info, info['bays'][2][1] + 0.5, sp + 0.5, 0), 'right'),
               buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-2),
               lantern_lab(info, 150, 'Lantern post 150 over the crown', 'right'),
               buttress_lab(info, 160, 'Abutment buttress 160 under its lantern post', 'right', dy=0.5),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), face_z(info)),
                 'right'),
           ])

    vs_twenty(w, info)


def vs_twenty(w20, i20):
    """Long span front elevations, 5 wide throughout: 10-block bays (top) above 20-block bays
    (bottom), on the same world x."""
    w10, i10 = K.build(K.long(body='wall'), grid=True, west_x=WEST_X, body='wall', parapet_out=FLUSH)
    w = World()
    w.blocks.update(w20.blocks)
    for (x, y, z), b in w10.blocks.items():
        w.blocks[(x, y + VS20_DY, z)] = b
    gl = []
    for info, dy in ((i20, 0), (i10, VS20_DY)):
        for x in range(info['xa'] + 1, info['xb']):
            wx = x + info['ox']
            if wx % G.RULER_STEP == 0:
                col = G.GOLD if wx % K.POST_GRID == 0 else G.BLUE_LINE
                gl.append(((wx + 0.5, K.BED + dy, FRONT_CLIP_Z),
                           (wx + 0.5, K.WATER_SURFACE - 0.2 + dy, FRONT_CLIP_Z), col))
    up = lambda pt: (pt[0], pt[1] + VS20_DY, pt[2])       # noqa: E731
    render(w, ortho('front'), f'{OUT}/{P}_10_vs_20.png', style=style, scale=SC_VS,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=lambda y: '', ruler_vtitle=' ',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X', ruler_major=K.POST_GRID, guides=gl,
           title='The wall-body bridge, 5 wide throughout: 10-block bays (top) and 20-block bays (bottom), same world x',
           note=(f'Top: 10-block bays (default): five pointed arches {i10["opening"]} clear (ratio 0.8, springing '
                 f'y={i10["springs"][0]}, rise {i10["rises"][0]}), buttresses under every lantern post 110..160, '
                 f'ends {i10["xa"] + i10["ox"]}..{i10["xb"] + i10["ox"]} ({i10["length"]} long).\n'
                 f'Bottom: 20-block bays (option, Derek): three four-centred arches {i20["opening"]} clear (springing '
                 f'y={i20["springs"][0]}, rise {i20["rises"][0]}, same deck), buttresses on 100, 120, 140, 160, '
                 f'lantern posts on every 0-line, ends {i20["xa"] + i20["ox"]}..{i20["xb"] + i20["ox"]} '
                 f'({i20["length"]} long). Stacking gap is a drawing gap only'),
           labels=[
               L('10-block bays: pier and buttress on every 0-line',
                 up(at(i10, loc(i10, 130) + 0.5, K.FOOTING_TOP + 2.5, -1)), 'left'),
               L(f'10-block bays: arch {i10["opening"]} clear, pointed',
                 up(at(i10, i10['bays'][0][1] + 0.5, i10['springs'][0] + 0.5, 0)), 'left'),
               L('10-block bays: block post on the keystone (145)',
                 up(at(i10, loc(i10, 145) + 0.5, G.para_y(i10, loc(i10, 145)) + 0.5, 0)), 'right'),
               L('10-block bays: lantern post over its buttress (150)',
                 up(at(i10, loc(i10, 150) + 0.5, post_top(i10, loc(i10, 150)), 0)), 'right'),
               L('20-block bays: abutment buttress 100',
                 at(i20, loc(i20, 100) + 0.5, course_y(i20, loc(i20, 100)) - 2.5, -1), 'left'),
               L(f'20-block bays: arch {i20["opening"]} clear, four-centred',
                 at(i20, i20['bays'][0][0] + 1.5, i20['springs'][0] + i20['profiles'][0][1] + 0.5, 0), 'left'),
               L('20-block bays: pier and buttress on 120',
                 at(i20, loc(i20, 120) + 0.5, K.FOOTING_TOP + 2.5, -1), 'left'),
               L('20-block bays: lantern post over the crown keystone (150)',
                 at(i20, loc(i20, 150) + 0.5, post_top(i20, loc(i20, 150)), 0), 'right'),
               L('20-block bays: block post over the haunch (145)',
                 at(i20, loc(i20, 145) + 0.5, G.para_y(i20, loc(i20, 145)) + 0.5, 0), 'right'),
               L('20-block bays: pier buttress 140',
                 at(i20, loc(i20, 140) + 0.5, course_y(i20, loc(i20, 140)) - 2.5, -1), 'right'),
           ])


if __name__ == '__main__':
    main()
