"""Golem vaults, variant U: the two cell models of the full-plot cellar side by
side, for house 1 (Ores, Copper & Redstone). Both use the same cellar at g-6
inside the 1-thick perimeter ring, the same 2-wide corridor and stair, and the
same drop room above (golem_house.house_U(n, cells=...)):

    4 x 6   4 cells, one per bay, 6 double chests each (4 sheet slots + 2
            extra), everything golem-sorted (the current U).
    2 x 8   2 cells, A = bays 1 + 2, B = bays 3 + 4, 8 double chests each (6 in
            2.B and 3.B, the old stair bays), overflow in barrel walls inside
            the cells (manual), as the storage quarter's cells.

    python -m blockrender scenes/modular-castle/golem_cells_compare.py

Writes out/golem_cells_compare_plan.png (both cellar plans at one scale) and
out/golem_cells_compare_iso.png (both cellars as cutaway isos, ceiling off,
one camera). Each panel is rendered on its own at the same scale and camera;
Pillow puts them side by side under a heading with the counts.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import golem_house as GH                              # noqa: E402
from golem_house import CELLAR, G, house_U, ISLE, c   # noqa: E402
from golem_house import U2_BARREL_UP as U2_UP          # noqa: E402
from blockrender import World, render, iso, ortho, L  # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

HOUSE = 1                # USER brief: compare for house 1 (Ores, Copper & Redstone)
MODELS = (4, 2)          # USER brief: model 4 x 6 (left panel), model 2 x 8 (right panel)
PLAN_SCALE = GH.PLAN_SCALE   # px per block, plans (as golem_U_cellar_plan)
ISO_SCALE = 50           # px per block, cutaway isos
ISO_CAM = dict(view='front-left', pitch=55)   # one camera for both isos
ISO_CUT_UP = 2           # walls cut 2 rows over the cellar floor (chest + the air row over it)
STACKS_CHEST = 54        # a double chest holds 54 stacks
STACKS_BARREL = 27       # a barrel holds 27 stacks
SHELF = 8                # the drop room's manual shelf (both models; golem_house U_SHELF_*)
OUT = 'out/golem_cells_compare'
TMP = 'out/_tiles'
MARGIN = 40
GAP = 40
HEAD_FONT, SUB_FONT, TITLE_FONT, NOTE_FONT = 34, 25, 44, 24


def model_name(cells):
    return '4 x 6' if cells == 4 else '2 x 8'


def counts(info):
    """The per-house numbers for a panel heading (house 1 adds its forge)."""
    forge_h = info['hoppers'] - info['col_hoppers']
    return dict(cells=len(info['cells']), chests=info['slots'],
                golem_stacks=info['slots'] * STACKS_CHEST, overflow=info['overflow'],
                manual_stacks=(info['overflow'] + SHELF) * STACKS_BARREL,
                doors=info['iron_doors'], buttons=info['buttons'],
                col_hoppers=info['col_hoppers'], forge_hoppers=forge_h,
                per_golem=sorted({cl['targets'] for cl in info['cells']}))


def heading(cells, info):
    k = counts(info)
    if cells == 4:
        head = (f"Model 4 x 6 (current U): {k['cells']} cells / {k['cells']} golems, "
                f"one per bay")
        lines = [f"{k['chests']} double chests, all golem-sorted (16 sheet + 8 extra): "
                 f"{k['golem_stacks']:,} stacks; 6 per golem",
                 f"Barrels in the cellar: none; manual = the {SHELF}-barrel shelf upstairs "
                 f"({SHELF * STACKS_BARREL} stacks)"]
    else:
        head = (f"Model 2 x 8: {k['cells']} cells / {k['cells']} golems "
                f"(A = bays 1+2, B = bays 3+4)")
        lines = [f"{k['chests']} double chests, all golem-sorted (16 sheet): "
                 f"{k['golem_stacks']:,} stacks; 8 per golem",
                 f"{k['overflow']} overflow barrels in the cells + {SHELF} shelf upstairs: "
                 f"{k['manual_stacks']:,} stacks manual"]
    lines.append(f"{k['doors']} iron doors / {k['buttons']} blackstone buttons; "
                 f"{k['col_hoppers']} column hoppers (+{k['forge_hoppers']} forge, house 1 only)")
    return head, lines


# ---------------------------------------------------------------- plan panel
def plan_overlay(info, col):
    from golem_house import _slot_box
    C = CELLAR
    f_code, f_cell = font(17), font(17)

    def draw(d, to_px, scale):
        for cl in info['cells']:
            a = to_px((cl['u0'], C + 1, cl['v1'] + 1))
            b = to_px((cl['u1'] + 1, C + 1, cl['v0']))
            d.rectangle([a, b], outline=col + (255,), width=5)
            for s in cl['slots']:
                _slot_box(d, to_px, C + 1, s, col, f_code)
            if info['model'] == 4:
                cx, cy = to_px((cl['umid'] + .5 + (.5 if cl['side'] == 0 else -.5), C + 1,
                                cl['cu_v'] + (-1.5 if cl['fb'] == 0 else 1.5) + .5))
                lines = [f"Cell {cl['name']}", cl['title'], '6 double chests']
            else:
                cx, cy = to_px((cl['umid'] + .5, C + 1, 10.5))
                lines = [f"Cell {cl['name']}", f"bays {cl['codes']}",
                         f"{cl['targets']} double chests"]
            bw = max(d.textlength(t, font=f_cell) for t in lines) + 16
            bh = 8 + 21 * len(lines)
            d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 6,
                                fill=col + (235,), outline=(255, 255, 255, 255), width=2)
            for i, t in enumerate(lines):
                d.text((cx - bw / 2 + 8, cy - bh / 2 + 4 + 21 * i), t, font=f_cell,
                       fill=(255, 255, 255, 255))
            u, _, v = cl['cu']                                    # hopper column marker
            p = to_px((u + .5, C + 1, v + .5))
            r = scale * .36
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=(30, 30, 34, 255),
                      width=4)
            d.text((p[0] - 7, p[1] - 12), 'H', font=font(20), fill=(30, 30, 34, 255))
        for t in info['stair']:                                   # tread heights
            p = to_px((t[0] + .5, t[1] + 1, t[2] + .5))
            txt = f'g{t[1] + 1 - G:+d}'
            tw = d.textlength(txt, font=font(16))
            d.rounded_rectangle([p[0] - tw / 2 - 4, p[1] - 12, p[0] + tw / 2 + 4, p[1] + 12], 4,
                                fill=(30, 30, 34, 220))
            d.text((p[0] - tw / 2, p[1] - 10), txt, font=font(16), fill=(255, 255, 255, 255))
    return draw


def plan_labels(cells, info):
    C = CELLAR
    cl = info['cells']
    t2 = info['stair'][1]
    top = lambda p: c(p, dy=1)                                    # noqa: E731
    if cells == 4:
        c1, c2, c3, c4 = cl
        s25 = next(s for s in c2['slots'] if s['sec'] == 5)
        return [
            L('Perimeter wall ring, plot edge rows 0 and 15', (.5, C + 1, 10.5), 'left'),
            L('Iron door + blackstone buttons (cell 1.1)', top(c1['door']['door']), 'left'),
            L('H = copper input chest under its hopper column', top(c1['cu']), 'left'),
            L('Copper golem (one per cell)', top(c2['golem']), 'left'),
            L('Partition, 2 thick, front / back cells', (3.5, C + 1, 8), 'left'),
            L('Extra chests sec 5, 6: golem-sorted overflow',
              (s25['cells'][0][0] + .5, C + 1, s25['cells'][0][1] + 1), 'left'),
            L('Corridor, 2 wide (u 7..8)', (8.5, C + 1, 5.5), 'right'),
            L('Stair: 5 treads (tags = step tops)', (t2[0] + .85, t2[1] + 1, t2[2] + .5),
              'right'),
            L('H = copper chest + column (cell 1.3)', top(c3['cu']), 'right'),
            L('Iron door (cell 1.4), under the stair top', top(c4['door']['door']), 'right'),
            L('Cell wall, 1 thick', (9.5, C + 1, 7.5), 'right'),
        ]
    A, B = cl
    bar = lambda cell, i: (cell['barrel_cells'][i][0] + .5, C + U2_UP,   # noqa: E731
                           cell['barrel_cells'][i][1] + .5)
    return [
        L('Perimeter wall ring, plot edge rows 0 and 15', (.5, C + 1, 10.5), 'left'),
        L('Barrel wall, 2 high: manual overflow', bar(A, 1), 'left'),
        L('Iron door + blackstone buttons (cell 1.A)', top(A['door']['door']), 'left'),
        L('H = copper input chest under its hopper column', top(A['cu']), 'left'),
        L('Copper golem (one per cell)', top(A['golem']), 'left'),
        L('No partition: one cell per side, 5 x 14 (aisle end free)', (3.5, C + 1, 13.5),
          'left'),
        L('Back barrel wall, 2 high (manual)', bar(A, -5), 'left'),
        L('Corridor, 2 wide (u 7..8)', (8.5, C + 1, 5.5), 'right'),
        L('Stair: 5 treads (tags = step tops)', (t2[0] + .85, t2[1] + 1, t2[2] + .5), 'right'),
        L('Back barrel wall, 2 high (manual)', bar(B, -3), 'right'),
        L('Floor line: bay 1.3 | bay 1.4', (12.5, C, 9.2), 'right'),
        L('H = copper chest + column (cell 1.B)', top(B['cu']), 'right'),
        L('Iron door + buttons (cell 1.B)', top(B['door']['door']), 'right'),
    ]


def plan_panel(cells):
    from storage_vault import _hex
    w, info = house_U(HOUSE, cells=cells)
    treads = set(info['stair'])
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if p[1] <= CELLAR or p in treads}
    path = f'{TMP}/cells_plan_{cells}.png'
    render(pw, ortho('top'), path, labels=plan_labels(cells, info), style=GH.STYLE,
           scale=PLAN_SCALE, overlay=plan_overlay(info, _hex(ISLE[HOUSE]['color'])))
    return path, info


# ---------------------------------------------------------------- iso panel
def iso_world(w, info):
    """The cellar only, ceiling off: the floor slab and everything up to
    ISO_CUT_UP rows over the cellar floor (walls cut there, doors whole), the
    frame band with its item frames, the hopper columns and the stair treads;
    the front and left ring rows cut down to the floor so the cells show from
    the front-left."""
    treads = set(info['stair'])
    keep = treads | {p for cl in info['cells'] for p in cl['col'] if p[1] <= G - 3}
    band = {'item_frame', GH.BUTTON, 'iron_door'}
    out = World()
    for (u, y, v), b in w.blocks.items():
        if not ((u, y, v) in keep or CELLAR - 2 <= y <= CELLAR + ISO_CUT_UP - 1 or
                (y == CELLAR + GH.BAND_UP and b.name in band)):
            continue
        if (v == GH.U_RING[0] or u == GH.U_RING[0]) and y >= CELLAR:
            continue
        out.blocks[(u, y, v)] = b
    return out


def iso_labels(cells, info):
    C = CELLAR
    cl = info['cells']
    if cells == 4:
        c1, c2, c3, c4 = cl
        return [
            L('Cell 1.1: 6 double chests, 1 golem', (3, C + .5, 1.5), 'left'),
            L('Cell 1.2: 6 double chests', c(c2['golem'], dy=1.2), 'left'),
            L('Hopper column down to the copper chest (H)', c(c1['col'][2], dy=1), 'left'),
            L('Iron door, cell 1.1', c(c1['door']['door'], dx=1, dy=.5), 'left'),
            L('Stair up to the drop room', c(info['stair'][2], dy=1), 'right'),
            L('Cell 1.4: 6 double chests', c(c4['golem'], dy=1.2), 'right'),
            L('Cell 1.3: 6 double chests', c(c3['golem'], dy=1.2), 'right'),
        ]
    A, B = cl
    bar = lambda cell, i, dy=0: (cell['barrel_cells'][i][0] + .5, C + U2_UP + dy,   # noqa: E731
                                 cell['barrel_cells'][i][1] + .5)
    return [
        L('Cell 1.A (bays 1.1 + 1.2): 8 double chests, 1 golem', c(A['golem'], dy=1.2), 'left'),
        L('Barrel walls, 2 high: manual overflow', bar(A, 1),
          'left'),
        L('Hopper column down to the copper chest (H)', c(A['col'][2], dy=1), 'left'),
        L('Iron door, cell 1.A', c(A['door']['door'], dx=1, dy=.5), 'left'),
        L('Stair up to the drop room', c(info['stair'][2], dy=1), 'right'),
        L('Back barrel wall (manual)', bar(B, -4), 'right'),
        L('Cell 1.B (bays 1.3 + 1.4): 8 double chests', c(B['golem'], dy=1.2), 'right'),
    ]


def iso_panel(cells):
    w, info = house_U(HOUSE, cells=cells)
    path = f'{TMP}/cells_iso_{cells}.png'
    render(iso_world(w, info), iso(**ISO_CAM), path, labels=iso_labels(cells, info),
           style=GH.STYLE, scale=ISO_SCALE)
    return path, info


# ---------------------------------------------------------------- sheet
def sheet(panels, path, title, note):
    ims = [(Image.open(p).convert('RGB'), heading(cells, info)) for cells, (p, info) in
           zip(MODELS, panels)]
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
    sheet([plan_panel(m) for m in MODELS], f'{OUT}_plan.png',
          f'Variant U, house {HOUSE} ({name}): two cell models for the full-plot cellar at g-6 '
          '(plans at one scale, front at the bottom)',
          'Both: the cellar fills the 16 x 16 plot inside a 1-thick ring; 2-wide corridor '
          '(u 7..8) with the stair; copper input chest (H) in the cell wall under a 5-hopper '
          'column from its deposit barrel; iron doors with blackstone buttons.\nEvery golem '
          'chest has air above it and an item frame on the band at g-4. Barrels: never on a '
          'chest; golems ignore them. Slot boxes sit on the chests they name; grey boxes = extra '
          'chests (no sheet item yet).')
    sheet([iso_panel(m) for m in MODELS], f'{OUT}_iso.png',
          f'Variant U, house {HOUSE} ({name}): the two cell models as cutaway isos (ceiling off, '
          'front and left ring cut to the floor, same camera)',
          'Left: 4 cells of 6, all golem-sorted. Right: 2 cells of 8 plus barrel walls for '
          'manual overflow. Same ring, corridor, stair, copper chests and doors concept.')


if __name__ == '__main__':
    main()
