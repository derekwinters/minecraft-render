"""The 20-block bay wall-body bridge with Derek's arch (option: build(..., bay=20, arch20='derek')).

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_wallbody20_derek.py

    out/arch_bridge_wallbody20_derek_long_iso.png    long span, 5 wide throughout, from downstream left
    out/arch_bridge_wallbody20_derek_front.png       long span front elevation, in-game X and Y
    out/arch_bridge_wallbody20_derek_closeup.png     the west arch (102..118) close up, columns
                                                     1-17 numbered across the opening
    out/arch_bridge_wallbody20_tudor_vs_derek.png    long span front elevations: the four-centred
                                                     (Tudor) arches (top) above Derek's arch (bottom)

Derek, on the study arch (arch_runs.py): "arch is good". The wall-body bridge on
20-block bays (body='wall', bay=20, parapet_out='flush': buttresses and piers on the
20s, lantern posts on every 0-line, block posts on the 5s, the 5-wide flush deck)
with each 17-wide opening built from the study's column profile (K.DEREK_*, which
arch_runs.py builds the study from too) instead of the four-centred arch: over the
springing line S, column 1 the deepslate-brick jamb stair at S / S+0.5, 2 an
upside-down stair at S+3 / S+3.5, 3 at S+4 / S+4.5, 4-5 top slabs at S+4.5, 6-7
blocks at S+5, 8-10 top slabs at S+5.5 under the keystone row S+6 (chiseled above
9), 11-17 mirrored; diorite faces, stone brick between.

The fit: the keystone row goes where the Tudor keystone is (y=69, walk - 2, right
under the deck face row y=70), which puts S on y=63, the waterline, where the Tudor
arches spring too: the deck (walk y=71), spandrel, piers, cutwaters and footings are
unchanged. The jamb stairs sit on the piers' footing-ledge row (y=63) in the
opening's end columns, between the faces; the ledge stays outside them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                     # noqa: E402
import arch_bridge_grid as G                             # noqa: E402
import arch_bridge_wall_body as WB                       # noqa: E402
from arch_bridge import OUT, ISO_YAW, ISO_PITCH, SC_LONG, style   # noqa: E402
from blockrender import World, render, iso, ortho, L     # noqa: E402

P = 'arch_bridge_wallbody20_derek'
P_VS = 'arch_bridge_wallbody20_tudor_vs_derek'
BAY20 = K.WALL_BODY_BAY_20   # USER (Derek): arches 20 long, buttress on each 20, posts on each 10
WEST_X_20 = K.WALL_BODY_WEST_X_20   # ESTIMATE (K.WALL_BODY_WEST_X_20): west bank-end post, 90
ARCH20 = K.ARCH_20_DEREK     # USER (Derek: "arch is good"): the study arch in every opening
FLUSH = K.PARAPET_OUT_FLUSH  # USER (Derek): the whole bridge 5 wide, fences on the edge
FRONT_CLIP_Z = WB.FRONT_CLIP_Z   # ESTIMATE (view only): front elevations cut 2 in front of the face
SC_FRONT = SC_LONG           # ESTIMATE (view only): px per block, long span front elevation
SC_CLOSE = 56                # ESTIMATE (view only): px per block, the close-up
CLOSE_X = (97, 123)          # ESTIMATE (view only): world x kept in the close-up: the west arch
                             # (102..118) and its buttresses on 100 and 120, 3 past each
CLOSE_Y0 = K.BED             # ESTIMATE (view only): the close-up from the bed up
SC_VS = WB.SC_VS             # ESTIMATE (view only): px per block, the comparison sheet
VS_DY = WB.VS20_DY           # ESTIMATE (view only): rows between the stacked bridges of the sheet
KW = dict(grid=True, west_x=WEST_X_20, body='wall', parapet_out=FLUSH, bay=BAY20)

at, loc, face_z, buttress_wx, post_top = WB.at, WB.loc, WB.face_z, WB.buttress_wx, WB.post_top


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
    return at(info, (b0 + b1) // 2 + 0.5, info['springs'][k] + K.DEREK_KEYSTONE + 0.5, z)


def note(info, w):
    ox = info['ox']
    n = len(info['openings'])
    sp = info['springs'][0]
    crowns = [(b0 + b1) // 2 + ox for b0, b1 in info['bays']]
    return (f'20-block bays (body=\'wall\', bay={info["bay"]}), 5 wide throughout (parapet_out=\'flush\'), with '
            f'Derek\'s arch (arch20=\'derek\'): buttresses x = {", ".join(map(str, buttress_wx(info)))} under their '
            f'lantern posts, lantern posts over the crown keystones x = {", ".join(map(str, crowns))}, block posts on '
            f'the 5s.\n{n} arch{"es" if n > 1 else ""} {info["opening"]} clear, the study\'s columns: 1 jamb stair '
            f'(deepslate) {sp}/{sp + 0.5}, 2 stair {sp + 3}/{sp + 3.5}, 3 stair {sp + 4}/{sp + 4.5}, 4\u20135 slab '
            f'{sp + 4.5}, 6\u20137 block {sp + 5}, 8\u201310 slab {sp + 5.5}, keystone y={sp + K.DEREK_KEYSTONE}, '
            f'11\u201317 mirrored; springing y={sp} (the waterline, as the Tudor arches), deck unchanged (walk '
            f'y={info["walk0"]}); ends {info["xa"] + ox}..{info["xb"] + ox} ({info["length"]} long); '
            f'{len(w.blocks)} blocks with terrain; sizes ESTIMATE')


def long_iso(w, info):
    fz = face_z(info)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_long_iso.png', style=style,
           scale=SC_LONG,
           title='Long span on 20-block bays, 5 wide throughout, with Derek\'s arch',
           note=note(info, w),
           labels=[
               WB.lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               WB.lantern_lab(info, 100, 'Lantern post 100 over its abutment buttress', 'left'),
               L('Bank-end lantern post 90', at(info, info['xa'] + 0.5, post_top(info, info['xa']), fz), 'left'),
               L('Columns 2 and 3: stairs', col_pt(info, 0, 3), 'left'),
               WB.buttress_lab(info, 120, 'Pier buttress 120 (piers every 20)', 'left', dy=-3),
               WB.buttress_lab(info, 100, 'Abutment buttress 100', 'left', dy=-1),
               L('Column 1: deepslate jamb stair', col_pt(info, 0, 1), 'left'),
               L('Derek\'s runs: 8\u201310 slab, 6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab',
                 col_pt(info, 1, 12), 'right'),
               L('Chiseled keystone 130 under its lantern post', key_pt(info, 1), 'right'),
               WB.block_lab(info, 145, 'Block post 145', 'right'),
               WB.lantern_lab(info, 140, 'Lantern post 140 over its pier buttress', 'right'),
               WB.buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-3),
               WB.lantern_lab(info, 160, 'Lantern post 160 over its abutment buttress', 'right'),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), fz), 'right'),
           ])


def front(w, info):
    fz = face_z(info)
    y_top = info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1
    sp = info['springs'][2]
    render(w, ortho('front'), f'{OUT}/{P}_front.png', style=style, scale=SC_FRONT,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=WB.yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=K.POST_GRID,
           guides=G.guides(info, y_top, z=FRONT_CLIP_Z,
                           gaps=[(K.BED, K.WATER_SURFACE - G.GUIDE_GAP),
                                 (y_top + G.GUIDE_GAP, y_top + G.GUIDE_LIFT)]),
           title='Long span on 20-block bays with Derek\'s arch: front elevation, in-game X and Y',
           note=('Dashed (below the water and above the lanterns): world x ending in 0 (gold: lantern posts) and in 5 '
                 '(blue: block posts). Buttresses on 100, 120, 140, 160 (every 20) under their lantern posts; '
                 'arches centred on 110, 130, 150 under the other lantern posts.\n' + note(info, w)),
           labels=[
               L('Bank-end lantern post 90', at(info, info['xa'] + 0.5, post_top(info, info['xa']), fz), 'left'),
               WB.lantern_lab(info, 110, 'Lantern post 110 over the crown', 'left'),
               L('Columns 2 and 3: stairs', col_pt(info, 0, 2), 'left'),
               WB.buttress_lab(info, 100, 'Abutment buttress 100 under its lantern post', 'left'),
               L('Column 1: deepslate jamb stair on the springing line', col_pt(info, 0, 1), 'left'),
               WB.buttress_lab(info, 120, 'Pier 119..121, buttress 120 under its lantern post', 'left', dy=-3.2),
               L('Water surface y=63', at(info, info['bays'][1][0] + 4.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'left'),
               WB.block_lab(info, 135, 'Block post 135', 'right'),
               L('Chiseled keystone 130, y=69', key_pt(info, 1), 'right'),
               WB.lantern_lab(info, 150, 'Lantern post 150 over the crown', 'right'),
               lab_runs(info, 2),
               WB.buttress_lab(info, 160, 'Abutment buttress 160 under its lantern post', 'right', dy=0.5),
               L(f'Springing y={sp} (the waterline), as the Tudor arches',
                 at(info, info['bays'][2][1] + 0.5, sp + 0.25, 0), 'right'),
               WB.buttress_lab(info, 140, 'Pier buttress 140', 'right', dy=-3.4),
               L('Bank-end lantern post 170', at(info, info['xb'] + 0.5, post_top(info, info['xb']), fz), 'right'),
           ])


def lab_runs(info, k):
    return L('Derek\'s runs: 8\u201310 slab, 6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab',
             col_pt(info, k, 12), 'right')


def closeup(w, info):
    """The west arch close up: every column labelled, buttresses and posts."""
    fz = face_z(info)
    b0 = info['bays'][0][0]
    ox = info['ox']
    sp = info['springs'][0]
    col = lambda wx: wx - ox - b0 + 1                   # noqa: E731
    y_top = info['walk0'] + K.LANTERN_POST_BODY + K.LANTERN_POST_TOP_N + 1
    render(w, ortho('front'), f'{OUT}/{P}_closeup.png', style=style, scale=SC_CLOSE,
           ruler=True, grid=True, clip={'x': CLOSE_X, 'z': (FRONT_CLIP_Z, None), 'y': (CLOSE_Y0, None)},
           ruler_vfmt=WB.yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: (f'{col(x)}' if 1 <= col(x) <= K.DEREK_WIDTH else
                                 str(x) if x % G.RULER_STEP == 0 else ''),
           ruler_major=K.POST_GRID,
           ruler_htitle='column 1\u201317 across the opening (world x 102..118); in-game X outside it',
           guides=G.guides(info, y_top, x_range=CLOSE_X, z=FRONT_CLIP_Z,
                           gaps=[(K.BED, K.WATER_SURFACE - G.GUIDE_GAP),
                                 (y_top + G.GUIDE_GAP, y_top + G.GUIDE_LIFT)]),
           title='Derek\'s arch on the 20-block bay: the west arch close up',
           note=('Front elevation of the arch 102..118 between the abutment buttress 100 and the pier buttress 120. '
                 f'Over the springing line y={sp}: column 1 jamb stair {sp}/{sp + 0.5} (deepslate brick on the faces), '
                 f'2 stair {sp + 3}/{sp + 3.5}, 3 stair {sp + 4}/{sp + 4.5}, 4\u20135 top slab {sp + 4.5}, 6\u20137 block '
                 f'{sp + 5}, 8\u201310 top slab {sp + 5.5}, keystone y={sp + K.DEREK_KEYSTONE} above 9, 11\u201317 '
                 'mirrored. Polished diorite faces, stone brick between; deck face y=70, walk y=71, unchanged.'),
           labels=[
               WB.lantern_lab(info, 100, 'Lantern post 100 over its abutment buttress', 'left'),
               WB.block_lab(info, 105, 'Block post 105', 'left'),
               WB.buttress_lab(info, 100, 'Abutment buttress 100', 'left', dy=-1),
               L('Column 3: stair', col_pt(info, 0, 3), 'left'),
               L('Column 2: stair', col_pt(info, 0, 2), 'left'),
               L('4\u20135: top slabs', col_pt(info, 0, 4), 'left'),
               L(f'Column 1: deepslate jamb stair, on the springing line y={sp}', col_pt(info, 0, 1), 'left'),
               L('Water surface y=63', at(info, b0 + 3.5, K.WATER_SURFACE, FRONT_CLIP_Z), 'left'),
               WB.lantern_lab(info, 110, 'Lantern post 110 over the crown', 'right'),
               L('Chiseled keystone, y=69, above column 9', key_pt(info, 0), 'right'),
               L('8\u201310: top slabs (Derek)', col_pt(info, 0, 10), 'right'),
               L('11\u201312: blocks (Derek)', col_pt(info, 0, 12), 'right'),
               L('13\u201314: top slabs (Derek)', col_pt(info, 0, 14), 'right'),
               L('Columns 15 and 16: stairs', col_pt(info, 0, 16), 'right'),
               L('Column 17: jamb stair', col_pt(info, 0, 17), 'right'),
               WB.block_lab(info, 115, 'Block post 115', 'right'),
               WB.lantern_lab(info, 120, 'Lantern post 120 over its pier buttress', 'right'),
               WB.buttress_lab(info, 120, 'Pier 119..121, buttress 120', 'right', dy=-2),
           ])


def vs(wd, idr):
    """Long span front elevations: Tudor (top) above Derek's arch (bottom), same world x."""
    wt, it = K.build(K.long(body='wall', bay=BAY20), **KW)
    w = World()
    w.blocks.update(wd.blocks)
    for (x, y, z), b in wt.blocks.items():
        w.blocks[(x, y + VS_DY, z)] = b
    gl = []
    for info, dy in ((idr, 0), (it, VS_DY)):
        for x in range(info['xa'] + 1, info['xb']):
            wx = x + info['ox']
            if wx % G.RULER_STEP == 0:
                c = G.GOLD if wx % K.POST_GRID == 0 else G.BLUE_LINE
                gl.append(((wx + 0.5, K.BED + dy, FRONT_CLIP_Z),
                           (wx + 0.5, K.WATER_SURFACE - 0.2 + dy, FRONT_CLIP_Z), c))
    up = lambda pt: (pt[0], pt[1] + VS_DY, pt[2])       # noqa: E731
    render(w, ortho('front'), f'{OUT}/{P_VS}.png', style=style, scale=SC_VS,
           ruler=True, grid=True, clip={'z': (FRONT_CLIP_Z, None)},
           ruler_vfmt=lambda y: '', ruler_vtitle=' ',
           ruler_hfmt=lambda x: str(x) if x % G.RULER_STEP == 0 else '',
           ruler_htitle='in-game X', ruler_major=K.POST_GRID, guides=gl,
           title='20-block bays, 5 wide throughout: four-centred arches (top) and Derek\'s arch (bottom), same world x',
           note=(f'Top: the four-centred (Tudor) arches (default, arch20=\'four-centred\'), {it["opening"]} clear, '
                 f'springing y={it["springs"][0]}, keystone y={it["springs"][0] + it["rises"][0]}.\n'
                 f'Bottom: Derek\'s arch (arch20=\'derek\'), the study\'s columns, springing y={idr["springs"][0]}, '
                 f'keystone y={idr["springs"][0] + K.DEREK_KEYSTONE}. Same deck, buttresses, piers and posts; '
                 'stacking gap is a drawing gap only'),
           labels=[
               L('Tudor: four-centred, haunch arcs from the waterline',
                 up(at(it, it['bays'][0][0] + 1.5, it['springs'][0] + it['profiles'][0][1] + 0.5, 0)), 'left'),
               L('Tudor: keystone 130', up(at(it, (it['bays'][1][0] + it['bays'][1][1]) // 2 + 0.5,
                                              it['springs'][1] + it['rises'][1] + 0.5, 0)), 'right'),
               L('Both: pier and buttress on 120', up(at(it, loc(it, 120) + 0.5, K.FOOTING_TOP + 2.5, -1)), 'left'),
               L('Derek: jamb stair, stairs 2 and 3', col_pt(idr, 0, 2), 'left'),
               L('Derek: abutment buttress 100', at(idr, loc(idr, 100) + 0.5,
                                                    WB.course_y(idr, loc(idr, 100)) - 2.5, -1), 'left'),
               L('Derek: runs 8\u201310 slab, 6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab',
                 col_pt(idr, 2, 12), 'right'),
               L('Derek: keystone 130 under its lantern post', key_pt(idr, 1), 'right'),
               L('Derek: block post 145', at(idr, loc(idr, 145) + 0.5, G.para_y(idr, loc(idr, 145)) + 0.5, 0),
                 'right'),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = K.build(K.long(body='wall', bay=BAY20), arch20=ARCH20, **KW)
    assert buttress_wx(info) == [100, 120, 140, 160] and WEST_X_20 == 90, buttress_wx(info)
    assert info['springs'] == [K.WATER_SURFACE] * 3, info['springs']
    long_iso(w, info)
    front(w, info)
    closeup(w, info)
    vs(w, info)


if __name__ == '__main__':
    main()
