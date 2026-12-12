"""Golem vaults, variant U: model "one room" (house_U(n, cells=1)) for house 1
(Ores, Copper & Redstone). USER: "I would have one large room, not smaller
rooms, behind the iron doors. Inside would be room with all the chests around
the outside and maybe the inside could have a second ring if I needed it."
USER (2nd round): "I don't want the chests to overlap in the corners. I may
even want blocks in between columns of chests. With the golems I can have the
chests 2 high, or 3 high if I have a stair drop to the bottom and the block in
between columns is not a stair."

Same full-plot cellar as the cell models (1-thick perimeter ring, walking level
g-6, 4 clear rows, 2-thick slabs, the drop room above with deposit barrels and
house 1's furnace bank). Behind ONE iron door is one open room. Each wall holds
one bay's straight run of double-chest columns, stopped short of the corners by
L-pillars. Columns are 2 high, or 3 high over a 1-row sunken strip; with or
without a spacer pillar between columns. Optional inner ring: 1 spine, 2 high.

    python -m blockrender scenes/modular-castle/golem_oneroom.py

Writes out/golem_oneroom_plan.png (4 panels at one scale: 2 / 3 high x no
spacer / spacer), out/golem_oneroom_iso.png (cutaway, 3 high with spacers and
the inner ring) and out/golem_oneroom_section.png (section through the front
wall: 2 high vs 3 high).
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import golem_house as GH                              # noqa: E402
from golem_house import CELLAR, G, house_U, ISLE, c   # noqa: E402
from blockrender import World, render, iso, ortho, L  # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

HOUSE = 1                # USER brief: house 1 (Ores, Copper & Redstone)
PANELS = ((2, False, False), (2, True, False), (3, False, False), (3, True, True))
#                          (chests high, spacer, inner ring drawn): USER options; the inner ring
#                          (if needed) is drawn on the recommended panel only
PLAN_SCALE = GH.PLAN_SCALE   # px per block, as the other cellar plans
ISO_SCALE = 62           # px per block, cutaway iso
ISO_CAM = dict(view='front-left', pitch=50)
ISO_CUT_UP = 3           # walls cut 3 rows over the floor: up to the frame band (g-4)
SEC_SCALE = 70           # px per block, section
SEC_U = (7, 8)           # section slice: the front-wall column at u 7..8 (both layouts)
SEC_V = (0, 5)           #   from the ring (v 0) to 5 rows into the room
SEC_GAP = 9              # the 3-high slice is drawn this many blocks to the right
STACKS_CHEST = 54        # a double chest holds 54 stacks
STACKS_BARREL = 27       # a barrel holds 27 stacks
SHELF = 8                # the drop room's manual shelf (golem_house U_SHELF_*)
GOLEM_LIMIT = 10         # RESEARCH: a golem checks about 10 chests per trip
BAY_COLORS = {1: (196, 106, 63), 2: (52, 120, 178), 3: (64, 150, 90), 4: (150, 84, 170)}
STRIP_TINT = (70, 140, 210, 80)
OUT = 'out/golem_oneroom'
TMP = 'out/_tiles'
MARGIN = 40
GAP = 40
HEAD_FONT, SUB_FONT, TITLE_FONT, NOTE_FONT = 34, 25, 44, 24
GREY = (120, 118, 112)
U1_END_U = GH.U1_SPINE_U[1]   # the spine's right end (inner-ring label)


def name(high, spacer):
    return f"{high} high, {'spacer pillars' if spacer else 'no spacer'}"


def counts(info):
    u = info['u1']
    per = [cl['targets'] for cl in info['cells']]
    outer = info['slots'] - info['inner']
    return dict(outer=outer, inner=info['inner'], per=per, cols=len(u['columns']),
                stacks=outer * STACKS_CHEST, col_hoppers=info['col_hoppers'],
                forge=info['hoppers'] - info['col_hoppers'],
                frames=info['frames'])


def heading(high, spacer, inner, info, info_in):
    k, ki = counts(info), counts(info_in)
    over = [p for p in k['per'] if p > GOLEM_LIMIT]
    head = f"{name(high, spacer).capitalize()}: {k['outer']} double chests round the walls"
    lines = [f"{k['cols']} columns x {high}; per bay 1.1 / 1.2 / 1.3 / 1.4 (one wall each): "
             f"{' / '.join(map(str, k['per']))}; {k['stacks']:,} stacks golem-sorted",
             f"Inner ring if needed: +{ki['inner']} (2 high) = {k['outer'] + ki['inner']} "
             f"double chests, {(k['outer'] + ki['inner']) * STACKS_CHEST:,} stacks"
             + ('  (drawn)' if inner else ''),
             (f"Over the ~{GOLEM_LIMIT}-chest golem limit on {len(over)} walls ({max(over)} "
              f"chests)" if over else f"Every bay within the ~{GOLEM_LIMIT}-chest golem limit")
             + (". Sunken strip (blue) at g-7" if high == 3 else ". Flat floor, no strip")]
    return head, lines


# ---------------------------------------------------------------- plan panel
def dim(d, a, b, txt, col=(30, 30, 34, 255)):
    """Dimension arrow between pixel points a and b with a text tag."""
    d.line([a, b], fill=col, width=3)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for p, s in ((a, 1), (b, -1)):
        for da in (.45, -.45):
            q = (p[0] + s * 14 * math.cos(ang + da), p[1] + s * 14 * math.sin(ang + da))
            d.line([p, q], fill=col, width=3)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    f = font(17)
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([mx - tw / 2 - 5, my - 12, mx + tw / 2 + 5, my + 12], 5,
                        fill=(255, 255, 255, 235), outline=col, width=2)
    d.text((mx - tw / 2, my - 10), txt, font=f, fill=col)


def column_box(d, to_px, y, col, colour, rec_into=None):
    """A box over one column's footprint listing its chests, top chest first."""
    us = [u for u, _ in col['cells']]
    vs = [v for _, v in col['cells']]
    a = to_px((min(us), y, max(vs) + 1))
    b = to_px((max(us) + 1, y, min(vs)))
    x0, y0, x1, y1 = min(a[0], b[0]) + 3, min(a[1], b[1]) + 3, max(a[0], b[0]) - 3, \
        max(a[1], b[1]) - 3
    chests = [col['chests'][k] for k in sorted(col['chests'], reverse=True)]
    sheet = any(s['kind'] == 'sheet' for s in chests)
    d.rounded_rectangle([x0, y0, x1, y1], 6,
                        fill=(255, 255, 255, 230) if sheet else (240, 238, 232, 220),
                        outline=colour + (255,), width=3)
    fc, fs = font(15), font(13, bold=False)
    wide = (x1 - x0) > (y1 - y0)
    ty = y0 + (13 if rec_into == (0, 1) else 4)               # below a bay bar on top
    x0t = x0 + (10 if rec_into == (-1, 0) else 0)             # right of a bay bar on the left
    for s in chests:
        ink = (30, 30, 34, 255) if s['kind'] == 'sheet' else (110, 108, 104, 255)
        code = s['code']
        d.text((x0t + 5, ty), code, font=fc, fill=colour + (255,) if s['kind'] != 'inner' else ink)
        cw = d.textlength(code + ' ', font=fc)
        short = s['short']
        if wide:
            room = x1 - x0t - 10 - cw
            while short and d.textlength(short, font=fs) > room:
                short = short[:-1]
            d.text((x0t + 5 + cw, ty + 2), short, font=fs, fill=ink)
            ty += 18
        else:
            room = x1 - x0t - 10
            while short and d.textlength(short, font=fs) > room:
                short = short[:-1]
            d.text((x0t + 5, ty + 17), short, font=fs, fill=ink)
            ty += 36
    if rec_into is not None:                                       # bay bar on the room side
        du, dv = rec_into
        if du:
            xa = x1 - 9 if du > 0 else x0
            d.rectangle([xa, y0, xa + 9, y1], fill=colour + (255,))
        else:
            ya = y0 if dv > 0 else y1 - 9                          # +v is up the screen
            d.rectangle([x0, ya, x1, ya + 9], fill=colour + (255,))


def plan_overlay(info, inner):
    C = CELLAR
    u1 = info['u1']
    into = {r['bay']: r['into'] for r in u1['runs']}

    def draw(d, to_px, scale):
        for (u, v) in u1['strip']:                                 # sunken strip tint
            a, b = to_px((u, C + 1, v + 1)), to_px((u + 1, C + 1, v))
            d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])],
                        fill=STRIP_TINT)
        for (u, v), f in u1['steps'].items():
            p = to_px((u + .5, C + 1, v + .5))
            t = 'stair'
            tw = d.textlength(t, font=font(15))
            d.rounded_rectangle([p[0] - tw / 2 - 4, p[1] - 11, p[0] + tw / 2 + 4, p[1] + 11], 4,
                                fill=(30, 60, 110, 230))
            d.text((p[0] - tw / 2, p[1] - 9), t, font=font(15), fill=(255, 255, 255, 255))
        for col in u1['columns']:
            column_box(d, to_px, C + 1, col, BAY_COLORS[col['bay']], into[col['bay']])
        if inner:
            for col in u1['inner_cols']:
                column_box(d, to_px, C + 1, col, GREY)
        for cl in info['cells']:
            bc = BAY_COLORS[cl['bay']]
            u, _, v = cl['cu']                                    # copper chest under column
            p = to_px((u + .5, C + 1, v + .5))
            r = scale * .4
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255, 220),
                      outline=bc + (255,), width=6)
            t = f"H{cl['bay']}"
            tw = d.textlength(t, font=font(22))
            d.text((p[0] - tw / 2, p[1] - 13), t, font=font(22), fill=bc + (255,))
            gu, _, gv = cl['golem']                               # golem tag
            p = to_px((gu + .5, C + 1, gv + .5))
            t = f"G{cl['bay']}"
            tw = d.textlength(t, font=font(18))
            d.rounded_rectangle([p[0] - tw / 2 - 6, p[1] + 14, p[0] + tw / 2 + 6, p[1] + 40], 5,
                                fill=bc + (240,), outline=(255, 255, 255, 255), width=2)
            d.text((p[0] - tw / 2, p[1] + 16), t, font=font(18), fill=(255, 255, 255, 255))
        for t in info['stair']:                                   # tread heights
            p = to_px((t[0] + .5, t[1] + 1, t[2] + .5))
            txt = f'g{t[1] + 1 - G:+d}'
            tw = d.textlength(txt, font=font(16))
            d.rounded_rectangle([p[0] - tw / 2 - 4, p[1] - 12, p[0] + tw / 2 + 4, p[1] + 12], 4,
                                fill=(30, 30, 34, 220))
            d.text((p[0] - tw / 2, p[1] - 10), txt, font=font(16), fill=(255, 255, 255, 255))
        P = lambda u, v: to_px((u, C + 1, v))                      # noqa: E731
        if inner:                                                  # walkway widths
            dim(d, P(3, 7.5), P(5, 7.5), '2')
            dim(d, P(8.5, 9), P(8.5, 13), '4')
        else:
            dim(d, P(3, 7.5), P(13, 7.5), '10 open' if u1['high'] == 3 else '12 open')
    return draw


def free_v(info, wall_u, pref):
    """A row v (plan) where a leader line running sideways from the room past
    the chest row at u = wall_u crosses no column box: the middle of a pillar
    cell, or the seam between two boxes. The one nearest pref."""
    box = {}
    for k, col in enumerate(info['u1']['columns']):
        for u, v in col['cells']:
            if u == wall_u:
                box[v] = k
    cand = [v + .5 for v in range(1, 15) if v not in box]
    cand += [float(v) for v in range(2, 15) if box.get(v, -1) != box.get(v - 1, -1)]
    return min(cand, key=lambda v: (abs(v - pref), v))


def plan_labels(high, spacer, inner, info):
    C = CELLAR
    u1 = info['u1']
    c1, c2, c3, c4 = info['cells']
    top = lambda p, **k: c(p, dy=1, **k)                          # noqa: E731
    right = next(r for r in u1['runs'] if r['bay'] == 3)
    R = lambda pref: free_v(info, 14, pref)                        # noqa: E731
    Lf = lambda pref: free_v(info, 1, pref)                        # noqa: E731
    labels = [
        L('Vestibule stair from the drop room (tags = step tops)',
          c(info['stair'][1], dy=1, dz=.88), 'left'),
        L('Iron door + blackstone buttons: the only way in', top(info['door']['door']), 'left'),
        L('H1: bay 1.1 copper chest in the vestibule wall (+ forge output)',
          top(c1['cu'], dx=.1), 'left'),
        L('End pillar: the run stops before the door landing', (1.5, C + 1, 11.5), 'left'),
        L('Bay 1.1 = left wall (H1, golem G1)', (.5, C + 1, Lf(5.6)), 'left'),
        L('Corner L-pillar: no chest in or round a corner', (1.5, C + 1, 1.5), 'left'),
        L('Bay 1.2 = front wall; H2 + G2 in front of it',
          (c2['cu'][0] + .2, C + 1, Lf(3.2)), 'left'),
        L('Bay 1.4 = back wall; H4 + G4', (c4['cu'][0] + .5, C + 1, R(12.6)), 'right'),
        L('Bay 1.3 = right wall; H3 + G3', (c3['cu'][0] + .9, C + 1, R(6.6)), 'right'),
    ]
    if spacer:
        sp = right['spacers'][1]
        labels.append(L('Spacer pillar between columns (full block, never a stair)',
                        (sp[0] + .5, C + 1, sp[1] + .5), 'right'))
    else:
        labels.append(L('No spacer: columns side by side', (14.9, C + 1, R(9)), 'right'))
    if high == 3:
        labels += [
            L('Sunken strip, 1 row down (walk g-7), in front of every run',
              (13.5, C - 1, R(2.4)), 'right'),
            L('Stair down into the strip at each end', (2.85, C, 11.5), 'left'),
        ]
    else:
        labels.append(L('Flat floor: the golem reaches both chests from g-6',
                        (12.5, C + 1, R(3.4)), 'right'))
    if inner:
        labels.append(L('Inner ring (if needed): 1 spine, 2 high both sides',
                        (GH.U1_SPINE_U[0] + .05, C + 1, Lf(8.5)), 'left'))
    return labels


def plan_panel(high, spacer, inner):
    from storage_vault import _hex                                 # noqa: F401
    w, info = house_U(HOUSE, cells=1, inner=inner, high=high, spacer=spacer)
    treads = set(info['stair'])
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if p[1] <= CELLAR or p in treads}
    path = f'{TMP}/oneroom_plan_{high}{int(spacer)}{int(inner)}.png'
    render(pw, ortho('top'), path, labels=plan_labels(high, spacer, inner, info), style=GH.STYLE,
           scale=PLAN_SCALE, overlay=plan_overlay(info, inner))
    _, info_in = house_U(HOUSE, cells=1, inner=True, high=high, spacer=spacer)
    return path, info, info_in


# ---------------------------------------------------------------- iso
def iso_world(w, info):
    """The cellar, ceiling off: everything up to ISO_CUT_UP rows over the cellar
    floor (and the lowered slab below), the frame band's item frames, the hopper
    columns, the stair; front and left ring cut down to the lowered slab."""
    C = CELLAR
    treads = set(info['stair'])
    keep = treads | {p for cl in info['cells'] for p in cl['col'] if p[1] <= G - 3}
    band = {'item_frame', GH.BUTTON, 'iron_door', 'copper_golem', 'chest'}
    out = World()
    for (u, y, v), b in w.blocks.items():
        if y < C - 3:
            continue
        if not ((u, y, v) in keep or y <= C + ISO_CUT_UP - 1 or
                (y <= C + GH.BAND_UP and b.name in band)):
            continue
        if (v == GH.U_RING[0] or u == GH.U_RING[0]) and y >= C - 2:
            continue
        if b.name == 'item_frame' and y == C + GH.BAND_UP and \
                ((u == 1 and b.get('facing') == '-x') or (v == 1 and b.get('facing') == '-z')):
            continue                                              # its band wall is cut away
        out.blocks[(u, y, v)] = b
    return out


def iso_labels(info):
    C = CELLAR
    u1 = info['u1']
    c1, c2, c3, c4 = info['cells']
    right = next(r for r in u1['runs'] if r['bay'] == 3)
    back = next(r for r in u1['runs'] if r['bay'] == 4)
    col = right['cols'][1]
    return [
        L('Stair down from the drop room (vestibule)', c(info['stair'][3], dy=1), 'left'),
        L('Iron door + blackstone buttons', c(info['door']['door'], dy=1.6), 'left'),
        L('H1: bay 1.1 copper chest + column in the vestibule wall', c(c1['col'][-1], dy=.5),
          'left'),
        L('Stair into the sunken strip (end of the back run)',
          c((7, C - 1, 13), dy=.6), 'left'),
        L('Bay 1.1 (left wall): chests 3 high, backs seen through the cut',
          (1, C - .5, 6.5), 'left'),
        L('H2 + golem G2 (bay 1.2)', c(c2['col'][-1], dy=.5), 'left'),
        L('Corner L-pillar', c((1, C, 1), dy=.9, dx=.9), 'left'),
        L('Bay 1.4 (back wall): 2 columns x 3', c((back['cols'][1][0][0], C + 1, 14), dy=.9),
          'right'),
        L('H4 + golem G4', c(c4['col'][-1], dy=.5), 'right'),
        L('Inner ring (if needed): 1 spine, 2 high both sides',
          c((u1['inner_cols'][0]['cells'][0][0], C + 2, 6), dy=.9), 'right'),
        L('Spacer pillar (full block, not a stair)',
          c((right['spacers'][0][0], C + 1, right['spacers'][0][1]), dx=0, dy=.6), 'right'),
        L('Item frames on the band (2 per column)',
          (col[0][0], C + GH.BAND_UP + .5, col[0][1] + 1), 'right'),
        L('Sunken strip (g-7): golem reaches the bottom 2', c((13, C - 1, 4), dy=.1), 'right'),
        L('H3 + golem G3 (bay 1.3)', c(c3['col'][-1], dy=.5), 'right'),
    ]


def iso_view():
    w, info = house_U(HOUSE, cells=1, inner=True, high=3, spacer=True)
    k = counts(info)
    render(iso_world(w, info), iso(**ISO_CAM), f'{OUT}_iso.png', labels=iso_labels(info),
           style=GH.STYLE, scale=ISO_SCALE,
           title=f'Variant U, house {HOUSE} ({ISLE[HOUSE]["name"]}): one room, chests 3 high '
                 'with spacer pillars and the inner ring (ceiling off, walls cut at the '
                 'frame band, front and left ring cut away)',
           note=f'{k["outer"]} double chests round the walls (11 columns x 3) + {k["inner"]} '
                f'in the inner ring (2 high), 4 copper chests (one per bay, under its hopper '
                f'column), 4 golems, 1 iron door.\nEach wall is one bay; corners are solid '
                f'pillars. The bottom chest sits one row down, over the sunken strip (g-7) in '
                f'front of the run.')


# ---------------------------------------------------------------- section
def section_world():
    """2 slices u 7..8, v 0..5 through the front wall's middle column: 2 high
    (left) and 3 high (right, shifted SEC_GAP), both with spacers, plus golems."""
    C = CELLAR
    out = World()
    infos = {}
    for k, high in enumerate((2, 3)):
        w, info = house_U(HOUSE, cells=1, inner=False, high=high, spacer=True)
        infos[high] = info
        dz = k * SEC_GAP
        for (u, y, v), b in w.blocks.items():
            if SEC_U[0] <= u <= SEC_U[1] and SEC_V[0] <= v <= SEC_V[1] and C - 3 <= y <= G - 1:
                if b.name == 'copper_golem':
                    continue
                out.blocks[(u, y, v + dz)] = b
        out.put(SEC_U[1], C, 3 + dz, 'copper_golem', facing='-z')
        if high == 3:
            out.put(SEC_U[1], C - 1, 2 + dz, 'copper_golem', facing='-z')
    return out, infos


def section_overlay(d, to_px, scale):
    C = CELLAR
    U = SEC_U[1] + 1
    col = {2: (64, 150, 90, 255), 3: (52, 120, 178, 255)}
    reach = [(0, C, 3, (C, C + 1), col[2]),
             (SEC_GAP, C - 1, 2, (C - 1, C), col[3]), (SEC_GAP, C, 3, (C, C + 1), col[2])]
    for dz, gy, gv, rows, cc in reach:                             # golem -> the chests it reaches
        g = to_px((U, gy + .75, gv + dz + .5))
        for y in rows:
            t = to_px((U, y + .5, 1 + dz + .5))
            d.line([g, t], fill=cc, width=5)
            d.ellipse([t[0] - 8, t[1] - 8, t[0] + 8, t[1] + 8], fill=cc)
    for dz in (0, SEC_GAP):                                         # row tags at the ring
        for y in range(C - (3 if dz else 2), G):
            t = f'g{y - G:+d}'
            f = font(17)
            tw = d.textlength(t, font=f)
            if dz:                                                  # 3 high: left of its ring
                p = to_px((U, y + .5, dz - .1))
                d.text((p[0] - tw - 8, p[1] - 10), t, font=f, fill=(60, 60, 68, 255))
            else:                                                   # 2 high: right of the slice
                p = to_px((U, y + .5, SEC_V[1] + 1.1))
                d.text((p[0] + 8, p[1] - 10), t, font=f, fill=(60, 60, 68, 255))


def section_view():
    C = CELLAR
    w, infos = section_world()
    U = SEC_U[1] + 1
    z3 = SEC_GAP
    labels = [
        L('Ceiling slab g-2, g-1 (the drop room floor): never on a chest', (U, G - 1.5, 4.5),
          'left'),
        L('Band g-4 with the item frames (air over the top chest)', (U, C + 2.5, 1.5), 'left'),
        L('2 high: chests g-6, g-5', (U, C + 1, 1.5), 'left'),
        L('Golem on the floor (g-6) reaches both', (U, C + .5, 3.5), 'left'),
        L('Floor slab g-8, g-7 (2 thick)', (U, C - 1.5, 4.5), 'left'),
        L('Perimeter ring (plot edge row v 0), cornice g-3', (U, C + 3.5, .5), 'left'),
        L('3 high: chests g-7, g-6, g-5; top chest still has air over it', (U, C + 1.5, 1.5 + z3),
          'right'),
        L('Golem on the floor (g-6): top 2 chests', (U, C + .5, 3.6 + z3), 'right'),
        L('Golem in the sunken strip (g-7): bottom 2 chests', (U, C - .4, 2.5 + z3), 'right'),
        L('Bottom chest: item frame on the riser opposite', (U, C - .5, 3 + z3), 'right'),
        L('Slab stepped down under the strip and chests: g-9, g-8', (U, C - 2.5, 1.5 + z3),
          'right'),
        L('Ring goes down to g-9', (U, C - 2.85, .3 + z3), 'right'),
    ]
    render(w, ortho('right'), f'{OUT}_section.png', labels=labels, style=GH.STYLE,
           scale=SEC_SCALE, overlay=section_overlay,
           title=f'Variant U, house {HOUSE}: section through the front wall (column u 7..8), '
                 '2 high (left) vs 3 high over the sunken strip (right)',
           note='Lines = what each golem reaches (USER: 2 high from the floor; 3 high with a '
                'step down in front). Spacer pillars sit beside this column (not in the cut).\n'
                'Both: walk g-6, 4 clear rows g-6..g-3, ceiling slab g-2..g-1; top chest at g-5, '
                'frame band g-4, cornice g-3. 3 high only: the strip floor is g-8 (walk g-7).')


# ---------------------------------------------------------------- sheet
def sheet(panels, path, title, note):
    tiles = [(Image.open(p).convert('RGB'), heading(h, s, i, info, info_in))
             for (h, s, i), (p, info, info_in) in zip(PANELS, panels)]
    fh, fs, ft, fn = font(HEAD_FONT), font(SUB_FONT, bold=False), font(TITLE_FONT), \
        font(NOTE_FONT, bold=False)
    head_h = 24 + HEAD_FONT + 14 + max(len(t[1][1]) for t in tiles) * (SUB_FONT + 12) + 16
    title_h = TITLE_FONT + 30
    note_lines = note.split('\n')
    note_h = len(note_lines) * (NOTE_FONT + 10) + 20
    tw = max(im.width for im, _ in tiles)
    th = max(im.height for im, _ in tiles)
    W = 2 * MARGIN + 2 * tw + GAP
    H = 2 * MARGIN + title_h + 2 * (head_h + th) + GAP + note_h
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((MARGIN, MARGIN), title, font=ft, fill=INK)
    for k, (im, (head, lines)) in enumerate(tiles):
        x = MARGIN + (k % 2) * (tw + GAP)
        y = MARGIN + title_h + (k // 2) * (head_h + th + GAP)
        d.rounded_rectangle((x, y, x + tw, y + head_h + th), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        d.text((x + 24, y + 20), head, font=fh, fill=INK)
        for i, t in enumerate(lines):
            d.text((x + 24, y + 24 + HEAD_FONT + 14 + i * (SUB_FONT + 12)), t, font=fs,
                   fill=(60, 60, 68))
        out.paste(im, (x + (tw - im.width) // 2, y + head_h))
    for i, t in enumerate(note_lines):
        d.text((MARGIN, H - MARGIN - note_h + 10 + i * (NOTE_FONT + 10)), t, font=fn,
               fill=(70, 70, 78))
    out.save(path)
    print(f'wrote {path}  {W}x{H}')


def main():
    os.makedirs(TMP, exist_ok=True)
    nm = ISLE[HOUSE]['name']
    panels = [plan_panel(*p) for p in PANELS]
    for p, (_, info, info_in) in zip(PANELS, panels):
        print(p, counts(info), 'inner', counts(info_in)['inner'])
    sheet(panels, f'{OUT}_plan.png',
          f'Variant U, house {HOUSE} ({nm}): model one room, cellar plan at g-6 (same scale, '
          'front at the bottom): 2 or 3 high, with or without spacer pillars',
          'One room fills the 16 x 16 plot inside the 1-thick ring, behind one iron door from a '
          'small stair vestibule (back left). One bay per wall, from the door: 1.1 left, 1.2 '
          'front, 1.3 right, 1.4 back; every corner is a solid L-pillar, so no chest sits in or '
          'wraps a corner.\nEach box is one column of double chests, codes listed top chest '
          'first; coloured bar = bay, on the room side; grey boxes = extra chests only. '
          'Sheet slots fill the 2 floor-level rows of the 2 columns nearest the copper chest.\n'
          'H1-H4 = copper input chest of each bay under its 5-hopper column from a deposit '
          'barrel in the drop room; G1-G4 = the 4 golems. Blue = sunken strip (3 high only). '
          'Numbers in boxes = walkway widths.')
    iso_view()
    section_view()


if __name__ == '__main__':
    main()
