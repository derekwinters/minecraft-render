"""Golem vaults, variant U: model "one room" (house_U(n, cells=1)) for house 1
(Ores, Copper & Redstone). USER: "I would have one large room, not smaller
rooms, behind the iron doors. Inside would be room with all the chests around
the outside and maybe the inside could have a second ring if I needed it."

Same full-plot cellar as the cell models (1-thick perimeter ring, walking level
g-6, 4 clear rows, 2-thick slabs, the drop room above with deposit barrels and
house 1's furnace bank). Behind ONE iron door is one open room:

    outer ring   24 double chests round the walls (16 sheet slots in bay
                 order + 8 extra), 1 copper input chest + 1 golem per bay,
                 each copper chest beside its own bay's chests.
    inner ring   (if needed) 2 freestanding spines of back-to-back double
                 chests in the middle: +16 double chests.

    python -m blockrender scenes/modular-castle/golem_oneroom.py

Writes out/golem_oneroom_plan.png (2 panels at one scale: outer ring only /
with the inner ring) and out/golem_oneroom_iso.png (cutaway iso with the inner
ring, ceiling off).
"""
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
PANELS = (False, True)   # USER brief: outer ring only (left), with the inner ring (right)
PLAN_SCALE = GH.PLAN_SCALE   # px per block, as the other cellar plans
ISO_SCALE = 62           # px per block, cutaway iso
ISO_CAM = dict(view='front-left', pitch=52)
ISO_CUT_UP = 2           # walls cut 2 rows over the cellar floor (chest + the air row over it)
STACKS_CHEST = 54        # a double chest holds 54 stacks
STACKS_BARREL = 27       # a barrel holds 27 stacks
SHELF = 8                # the drop room's manual shelf (golem_house U_SHELF_*)
BAY_COLORS = {1: (196, 106, 63), 2: (52, 120, 178), 3: (64, 150, 90), 4: (150, 84, 170)}
#                          plan colours per bay (copper chest, golem, bay outline)
OUT = 'out/golem_oneroom'
TMP = 'out/_tiles'
MARGIN = 40
GAP = 40
HEAD_FONT, SUB_FONT, TITLE_FONT, NOTE_FONT = 34, 25, 44, 24


def counts(info):
    return dict(chests=info['slots'], outer=info['slots'] - info['inner'], inner=info['inner'],
                stacks=info['slots'] * STACKS_CHEST, per_golem=[cl['targets'] for cl in info['cells']],
                col_hoppers=info['col_hoppers'], forge=info['hoppers'] - info['col_hoppers'])


def heading(inner, info):
    k = counts(info)
    if not inner:
        head = f"Outer ring only: {k['chests']} double chests, 4 golems, 1 iron door"
        lines = [f"{k['outer']} round the walls = 16 sheet slots (bays 1-4 in order) + 8 extra; "
                 f"{k['stacks']:,} stacks golem-sorted",
                 f"Per bay (sheet + extra beside it): {' / '.join(map(str, k['per_golem']))}"]
    else:
        head = (f"With the inner ring (if needed): {k['chests']} double chests, 4 golems, "
                f"1 iron door")
        lines = [f"{k['outer']} outer + {k['inner']} inner (2 back-to-back spines); "
                 f"{k['stacks']:,} stacks golem-sorted",
                 "Walkways 2 wide between the rings and between the spines"]
    lines.append(f"Manual: the {SHELF}-barrel shelf upstairs ({SHELF * STACKS_BARREL} stacks). "
                 f"{k['col_hoppers']} column hoppers (+{k['forge']} forge, house 1 only)")
    return head, lines


# ---------------------------------------------------------------- plan panel
def dim(d, a, b, txt, col=(30, 30, 34, 255)):
    """Dimension arrow between pixel points a and b with a text tag."""
    d.line([a, b], fill=col, width=3)
    import math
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


def plan_overlay(info, col):
    from golem_house import _slot_box
    C = CELLAR
    f_code = font(17)

    def draw(d, to_px, scale):
        for cl in info['cells']:
            bc = BAY_COLORS[cl['bay']]
            for s in cl['slots']:
                _slot_box(d, to_px, C + 1, s, col if s['kind'] == 'sheet' else bc, f_code)
                if s['kind'] == 'sheet':                         # bay colour bar on the box
                    us = [u for u, _ in s['cells']]
                    vs = [v for _, v in s['cells']]
                    a = to_px((min(us), C + 1, max(vs) + 1))
                    b = to_px((max(us) + 1, C + 1, min(vs)))
                    x0, y0 = min(a[0], b[0]) + 3, max(a[1], b[1]) - 11
                    d.rectangle([x0, y0, max(a[0], b[0]) - 3, y0 + 8], fill=bc + (255,))
            u, _, v = cl['cu']                                    # copper chest under column
            p = to_px((u + .5, C + 1, v + .5))
            r = scale * .4
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255, 200),
                      outline=bc + (255,), width=6)
            t = f"H{cl['bay']}"
            tw = d.textlength(t, font=font(22))
            d.text((p[0] - tw / 2, p[1] - 13), t, font=font(22), fill=bc + (255,))
            gu, _, gv = cl['golem']                               # golem tag
            p = to_px((gu + .5, C + 1, gv + .5))
            t = f"G{cl['bay']}"
            tw = d.textlength(t, font=font(18))
            d.rounded_rectangle([p[0] - tw / 2 - 6, p[1] + 16, p[0] + tw / 2 + 6, p[1] + 42], 5,
                                fill=bc + (240,), outline=(255, 255, 255, 255), width=2)
            d.text((p[0] - tw / 2, p[1] + 18), t, font=font(18), fill=(255, 255, 255, 255))
        for s in info['island']:
            _slot_box(d, to_px, C + 1, s, (120, 118, 112), f_code)
        for t in info['stair']:                                   # tread heights
            p = to_px((t[0] + .5, t[1] + 1, t[2] + .5))
            txt = f'g{t[1] + 1 - G:+d}'
            tw = d.textlength(txt, font=font(16))
            d.rounded_rectangle([p[0] - tw / 2 - 4, p[1] - 12, p[0] + tw / 2 + 4, p[1] + 12], 4,
                                fill=(30, 30, 34, 220))
            d.text((p[0] - tw / 2, p[1] - 10), txt, font=font(16), fill=(255, 255, 255, 255))
        P = lambda u, v: to_px((u, C + 1, v))                      # noqa: E731
        if info['island']:                                        # walkway widths
            dim(d, P(2, 6.5), P(4, 6.5), '2')
            dim(d, P(12, 6.5), P(14, 6.5), '2')
            dim(d, P(9.5, 2), P(9.5, 4), '2')
            dim(d, P(5.5, 10), P(5.5, 12), '2')
            dim(d, P(9.5, 6), P(9.5, 8), '2')
            dim(d, P(9.5, 10), P(9.5, 14), '4')
        else:
            dim(d, P(2, 5.5), P(14, 5.5), '12 open')
            dim(d, P(9.5, 2), P(9.5, 14), '12 open')
    return draw


def plan_labels(inner, info):
    C = CELLAR
    c1, c2, c3, c4 = info['cells']
    top = lambda p, **k: c(p, dy=1, **k)                          # noqa: E731
    t2 = info['stair'][2]
    labels = [
        L('Vestibule: stair from the drop room (5 treads, tags = step tops), bottom cell',
          c(info['vest_bottom'], dy=.5, dx=.3), 'left'),
        L('Iron door + blackstone buttons: the only way in', top(info['door']['door']), 'left'),
        L('H1 = copper chest, bay 1.1, in the vestibule wall (forge output too)', top(c1['cu'], dx=.1),
          'left'),
        L('1.1.5: copper ingots from the forge (extra, seeded)',
          (1.5, C + 1, 7), 'left'),
        L('Perimeter wall ring, plot edge rows 0 and 15 (item frames on its band)',
          (.5, C + 1, 5.2), 'left'),
        L('H2 + golem G2 (bay 1.2), copper chest under 3 open hoppers', top(c2['cu'], dx=.1),
          'left'),
        L('Front: the lane is overhead (yard rows v 0..1)', (7.5, C + 1, .5), 'left'),
        L('Bay 1.4 (back-right corner): H4 + golem G4', top(c4['cu'], dx=.9), 'right'),
        L('Landing in the drop room (g), above chest 1.4.6', (7.5, C + 1, 14.5), 'right'),
        L('Bay 1.3 (front-right corner): H3 + golem G3', top(c3['cu'], dx=.9), 'right'),
    ]
    if inner:
        isl = info['island']
        labels += [
            L('Inner ring (if needed): 2 spines, back to back, every chest faces out',
              (isl[2]['cells'][1][0] + .5, C + 1, isl[2]['cells'][1][1] + .5), 'right'),
            L('Aisle between the spines, 2 wide', (11.5, C + 1, 7), 'right'),
            L('Item frame flat on the floor in front of each inner chest',
              (isl[15]['frame_at'][0] + .5, C, isl[15]['frame_at'][1] + .5), 'right'),
        ]
    else:
        labels += [L('Open floor: golems and you walk anywhere', (11.5, C + 1, 8), 'right')]
    return labels


def plan_panel(inner):
    from storage_vault import _hex
    w, info = house_U(HOUSE, cells=1, inner=inner)
    treads = set(info['stair'])
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if p[1] <= CELLAR or p in treads}
    path = f'{TMP}/oneroom_plan_{int(inner)}.png'
    render(pw, ortho('top'), path, labels=plan_labels(inner, info), style=GH.STYLE,
           scale=PLAN_SCALE, overlay=plan_overlay(info, _hex(ISLE[HOUSE]['color'])))
    return path, info


# ---------------------------------------------------------------- iso
def iso_world(w, info):
    """The cellar, ceiling off: everything up to ISO_CUT_UP rows over the cellar
    floor, the frame band with its item frames, the hopper columns (and the
    deposit barrels over them), the stair; front and left ring cut to the floor."""
    treads = set(info['stair'])
    keep = treads | {p for cl in info['cells'] for p in cl['col'] if p[1] <= G - 3}
    band = {'item_frame', GH.BUTTON, 'iron_door', 'copper_golem'}
    out = World()
    for (u, y, v), b in w.blocks.items():
        if not ((u, y, v) in keep or CELLAR - 2 <= y <= CELLAR + ISO_CUT_UP - 1 or
                (y == CELLAR + GH.BAND_UP and b.name in band)):
            continue
        if (v == GH.U_RING[0] or u == GH.U_RING[0]) and y >= CELLAR:
            continue
        out.blocks[(u, y, v)] = b
    return out


def iso_labels(info):
    C = CELLAR
    c1, c2, c3, c4 = info['cells']
    isl = info['island']
    return [
        L('Stair down from the drop room (vestibule)', c(info['stair'][3], dy=1), 'left'),
        L('Iron door + blackstone buttons', c(info['door']['door'], dy=1.6), 'left'),
        L('Bay 1.1 copper chest + column in the vestibule wall', c(c1['col'][-1], dy=.5),
          'left'),
        L('Outer ring: 24 double chests, air above, frame band on the wall', (1.5, C + .9, 9),
          'left'),
        L('Bay 1.2 copper chest under its hopper column', c(c2['col'][-1], dy=.5), 'left'),
        L('Copper golem, one per bay (4 share the room)', c(c2['golem'], dy=1), 'left'),
        L('Bay 1.4 copper chest + column', c(c4['col'][-1], dy=.5), 'right'),
        L('Inner ring (if needed): 2 spines back to back, 16 double chests',
          c((isl[11]['cells'][1][0], C, isl[11]['cells'][1][1]), dy=.9), 'right'),
        L('Aisle between the spines, 2 wide', (7, C, 7), 'right'),
        L('Bay 1.3 copper chest + column', c(c3['col'][-1], dy=.5), 'right'),
        L('Walkway between the rings, 2 wide', (13, C, 5.5), 'right'),
    ]


def iso_view():
    w, info = house_U(HOUSE, cells=1, inner=True)
    k = counts(info)
    render(iso_world(w, info), iso(**ISO_CAM), f'{OUT}_iso.png', labels=iso_labels(info),
           style=GH.STYLE, scale=ISO_SCALE,
           title=f'Variant U, house {HOUSE} ({ISLE[HOUSE]["name"]}): model one room with the '
                 'inner ring, cellar at g-6 (ceiling off, walls cut 2 high, front and left '
                 'ring cut to the floor)',
           note=f'{k["chests"]} double chests ({k["outer"]} outer ring + {k["inner"]} inner '
                f'ring), 4 copper input chests (one per bay, under its hopper column), 4 golems, '
                f'1 iron door.\nEvery chest has air above it. Outer ring: item frames on the band '
                f'in the wall; inner ring: item frames flat on the floor in front.')


# ---------------------------------------------------------------- sheet
def sheet(panels, path, title, note):
    ims = [(Image.open(p).convert('RGB'), heading(inner, info)) for inner, (p, info) in
           zip(PANELS, panels)]
    fh, fs, ft, fn = font(HEAD_FONT), font(SUB_FONT, bold=False), font(TITLE_FONT), \
        font(NOTE_FONT, bold=False)
    head_h = 24 + HEAD_FONT + 14 + len(ims[0][1][1]) * (SUB_FONT + 12) + 16
    title_h = TITLE_FONT + 30
    note_lines = note.split('\n')
    note_h = len(note_lines) * (NOTE_FONT + 10) + 20
    W = 2 * MARGIN + sum(im.width for im, _ in ims) + GAP * (len(ims) - 1)
    H = 2 * MARGIN + title_h + head_h + max(im.height for im, _ in ims) + note_h
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((MARGIN, MARGIN), title, font=ft, fill=INK)
    x = MARGIN
    for im, (head, lines) in ims:
        y = MARGIN + title_h
        d.rounded_rectangle((x, y, x + im.width, y + head_h + im.height), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        d.text((x + 24, y + 20), head, font=fh, fill=INK)
        for i, t in enumerate(lines):
            d.text((x + 24, y + 24 + HEAD_FONT + 14 + i * (SUB_FONT + 12)), t, font=fs,
                   fill=(60, 60, 68))
        out.paste(im, (x, y + head_h))
        x += im.width + GAP
    for i, t in enumerate(note_lines):
        d.text((MARGIN, H - MARGIN - note_h + 10 + i * (NOTE_FONT + 10)), t, font=fn,
               fill=(70, 70, 78))
    out.save(path)
    print(f'wrote {path}  {W}x{H}')


def main():
    os.makedirs(TMP, exist_ok=True)
    name = ISLE[HOUSE]['name']
    panels = [plan_panel(i) for i in PANELS]
    for inner, (_, info) in zip(PANELS, panels):
        print('inner' if inner else 'outer', counts(info))
    sheet(panels, f'{OUT}_plan.png',
          f'Variant U, house {HOUSE} ({name}): model one room, cellar plan at g-6 (same scale, '
          'front at the bottom)',
          'One room fills the 16 x 16 plot inside the 1-thick ring, behind one iron door from a '
          'small stair vestibule (back left). Bays in order round the ring from the door: 1.1 '
          'back left, 1.2 front left, 1.3 front right, 1.4 back right; coloured bar = bay, grey '
          'boxes = extra chests (no sheet item yet).\nH1-H4 = copper input chest of each bay under '
          'its 5-hopper column from a deposit barrel in the drop room; G1-G4 = the 4 golems, which '
          'share the room. Every chest has air above it. Numbers in boxes = walkway widths.')
    iso_view()


if __name__ == '__main__':
    main()
