"""Stone arch bridge with the castle wall's body (option: build(..., body='wall')).

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_wall_body.py

    out/arch_bridge_wallbody_short_iso.png    short span, from downstream left
    out/arch_bridge_wallbody_long_iso.png     long span, from downstream left
    out/arch_bridge_wallbody_front.png        long span, front elevation, in-game X ruler
    out/arch_bridge_wallbody_vs_current.png   front elevations: a run of the wall (top), the
                                              wall-body bridge (middle), the current grid
                                              bridge (bottom), on the same world x

Derek: "I'm curious if a bridge could look more like the castle walls. Not
exactly a match just with an arch cut out, but the same general design and
style with the buttress design or something. I do like the extra colors on
the bridge still." The approved grid bridge (pointed arches, the wall's rail
and posts, west bank-end post on x = 100) built with body='wall': the
parapet corbelled 1 out on upside-down stone-brick stairs with the rail and
posts on the corbelled line, stepped buttresses (2 steps, deepslate-brick
caps) on the pier middles and under the grid posts over the abutments, each
joined to the parapet by a full stone brick in the corbel course, the
upstream cutwaters rising to the course, a battered cobblestone plinth on the
abutments level with the piers' footings, the crown keystones projecting into
the course. Diorite rings, chiseled keystones, deepslate springers and
cutwater caps, andesite kerbs as approved. Every size is a named constant in
arch_kit.py (BODY and the constants after it); the current bridge is
unchanged (body='plain', the default).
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


def sub(info, w):
    ox = info['ox']
    return (f'Castle-wall body (body=\'wall\'): buttresses on x = '
            f'{", ".join(map(str, buttress_wx(info)))} (2 steps, deepslate-brick caps), each joined '
            'to the parapet by a full stone brick in the corbel course; parapet corbelled 1 out on '
            'upside-down stone-brick stairs, rail and posts on the corbelled line.\n'
            f'Lantern posts on the 0s, block posts on the 5s, bank ends {info["xa"] + ox} and '
            f'{info["xb"] + ox}; keystones project into the course ({", ".join(map(str, keystone_wx(info)))}); '
            f'pointed arches, deck and length as approved ({info["length"]} long, walk y={info["walk0"]}); '
            f'{len(w.blocks)} blocks with terrain; sizes ESTIMATE')


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)

    # --- short span
    w, info = K.build(K.short(), grid=True, west_x=WEST_X, body='wall')
    ab = buttress_wx(info, 'abutment')
    assert ab == [WEST_X + 5, WEST_X + 20], ab
    ks = keystone_wx(info)
    render(w, fl, f'{OUT}/{P}_short_iso.png', style=style, scale=SC_SHORT,
           title='Short span with the castle wall\'s body: buttresses, corbelled parapet, plinth',
           note=sub(info, w),
           labels=[
               lantern_lab(info, WEST_X + 10, f'Lantern post {WEST_X + 10}: over the arch, no buttress', 'left'),
               block_lab(info, ab[0], f'Block post {ab[0]}', 'left'),
               buttress_lab(info, ab[0], f'Buttress {ab[0]}: 2 steps, joined to the post', 'left'),
               ring_lab(info, 0, 'Diorite ring, deepslate springers kept', 'left'),
               course_lab(info, ks[0], f'Keystones {ks[0]}, {ks[1]} project into the course', 'left'),
               lantern_lab(info, ab[1], f'Lantern post {ab[1]} joined to its buttress', 'right'),
               course_lab(info, WEST_X + 14, 'Parapet corbelled 1 out on stairs', 'right'),
               buttress_lab(info, ab[1], f'Buttress {ab[1]}', 'right', dy=0.5),
               plinth_lab(info, info['span'] + 1, 'Battered cobble plinth, 1 out',
                          'right'),
           ])

    # --- long span
    w, info = K.build(K.long(), grid=True, west_x=WEST_X, body='wall')
    bw = buttress_wx(info)
    assert bw == [105, 115, 126, 137, 148, 160] and WEST_X == 100, bw
    p0 = info['piers'][0]
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title='Long span with the castle wall\'s body: buttresses on the piers and under the posts',
           note=sub(info, w),
           labels=[
               block_lab(info, 105, 'Buttress 105 joined to the block post', 'left'),
               lantern_lab(info, 110, 'Lantern post 110 on the keystones', 'left'),
               ring_lab(info, 0, 'Diorite ring, deepslate springers kept', 'left'),
               buttress_lab(info, 115, 'Pier buttress 115 under the block post', 'left', dy=-1.5),
               L('Pier footing as the wall\'s plinth',
                 at(info, p0[0] - 0.5, K.FOOTING_TOP + 0.6, -0.5), 'left'),
               lantern_lab(info, 130, 'Lantern post 130: over an arch, no buttress', 'right'),
               course_lab(info, 145, 'Parapet corbelled 1 out on stairs', 'right'),
               buttress_lab(info, 137, 'Pier buttress 137 (piers every 11)',
                            'right', dy=-1.5),
               lantern_lab(info, 160, 'Lantern post 160 joined to its buttress', 'right'),
               plinth_lab(info, -2, 'Abutment plinth, level with the footings', 'left'),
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
                 'Buttresses on 105, 115, 126, 137, 148, 160.\n' + sub(info, w)),
           labels=[
               buttress_lab(info, 105, 'Buttress 105 (block post)', 'left'),
               lantern_lab(info, 110, 'Lantern post 110 on the keystones', 'left'),
               buttress_lab(info, 115, 'Pier buttress 115 (block post)', 'left', dy=-2),
               L('Water surface y=63', at(info, info['bays'][1][0] + 3.5, K.WATER_SURFACE, FRONT_CLIP_Z),
                 'left'),
               buttress_lab(info, 148, 'Pier buttresses 126, 137, 148', 'right', dy=-2),
               lantern_lab(info, 150, 'Lantern post 150: a brick in the course',
                           'right'),
               buttress_lab(info, 160, 'Buttress 160 joined to the lantern post', 'right',
                            dy=0.5),
           ])

    vs_current(w, info, y_top)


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
                 'Middle: the long span with the castle wall\'s body (body=\'wall\'). Bottom: the current '
                 'grid bridge (body=\'plain\', unchanged). Stacking gaps are drawing gaps only'),
           labels=[
               L(f'Wall: buttress joined to the lantern post on x = {WEST_X + 20}',
                 (WEST_X + 20.5, g + 2.5, -1), 'left'),
               L('Wall: parapet corbelled 1 out, rail and posts on it',
                 (WEST_X + 13.5, walk - 0.5, -1), 'left'),
               L('Wall body: buttresses on the piers and under the posts, corbelled parapet',
                 up(at(info, loc(info, 115) + 0.5, course_y(info, loc(info, 115)) - 2.5, -1)), 'left'),
               L('Wall body: buttress joined to the lantern post on x = 160',
                 up(at(info, loc(info, 160) + 0.5, course_y(info, loc(info, 160)) - 1.5, -1)), 'right'),
               L('Wall body: keystones project into the corbel course',
                 up(at(info, loc(info, 132) + 0.5, course_y(info, loc(info, 132)) + 0.5, -1)), 'right'),
               L('Current: flat face, cornice of upside-down stairs, rail on the face',
                 at(ci, loc(ci, 134) + 0.5, ci['walk0'] - 0.5, -1), 'right'),
               L('Current: plain piers, footing 1 out', at(ci, loc(ci, 126) + 0.5, K.FOOTING_TOP + 2.5, 0),
                 'left'),
           ])


if __name__ == '__main__':
    main()
