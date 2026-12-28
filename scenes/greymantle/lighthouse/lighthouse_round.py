"""Lighthouse, round-outline variant: renders.

    python -m blockrender scenes/greymantle/lighthouse/lighthouse_round.py

The same lighthouse (inside, stair, rooms, lamp, cottage, headland) with a
rounder exterior: every footprint is a circle with a 3-block flat on each
cardinal face and the walls filled solid (2 thick) to the base design's
interior. Built by lighthouse_kit.build('round').

    out/lighthouse_round_iso_sea.png         iso from the sea (front-left)
    out/lighthouse_round_iso_land.png        iso from the land (back-right)
    out/lighthouse_round_front.png           front elevation from the sea, in-game Y
    out/lighthouse_round_plan_entry.png      plan at the entry level: the 9-wide round base, skirt, cottage
    out/lighthouse_round_plan_keeper.png     plan at the keeper's room: 2-thick round wall round the rooms
    out/lighthouse_round_plan_shaft.png      plan in the upper shaft: 7-wide round over the ledge and skirt
    out/lighthouse_round_plan_lantern.png    plan at the lantern room: round glass ring, lamp, extra floor cells
    out/lighthouse_round_cutaway_tower.png   the tower with a quarter cut away: stair, rooms, thick walls
    out/lighthouse_round_compare.png         base design and round variant side by side
                                             (left out with --no-compare, as the docs site renders it)

Tiles for the comparison sheet go to out/_lighthouse_round/.
All dimensions are the named constants in lighthouse_kit.py (ROUND_* for the outline).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

OUT = 'out'
TILES = 'out/_lighthouse_round'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_ROOM, SC_CUT = 32, 30, 50, 90, 42   # ESTIMATE (view only): px per block
SC_TILE = 22             # ESTIMATE (view only): px per block in the comparison tiles
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build('round')
O = K.ROUND_OUTLINE
TX, TZ, TOP, WS = K.TX, K.TZ, K.TOP, K.WATER_SURFACE
FS, FK, FW, FL = K.FLOORS
hx = info['helix']
RB, RS = O.base_w // 2, O.shaft_w // 2             # stage radii: 4, 3
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
HEIGHT = K.FINIAL_Y + 1 - TOP
prof = lambda cells: '-'.join(map(str, K.profile(cells)))   # noqa: E731
sub = (f'{info["count"]} blocks; round outline: stage 1 {O.base_w} wide (rows {prof(O.base)}), '
       f'stage 2 {O.shaft_w} wide (rows {prof(O.shaft)}), lantern {O.lantern_w} wide, walls 2 thick; '
       f'top y={K.FINIAL_Y + 1} ({HEIGHT} above the clifftop); all sizes ESTIMATE')
DOOR = K.face_cell(K.DOOR_SIDE, TOP, o=O)
CZ = (K.COT_Z0 + K.COT_Z1) // 2
CX0, CX1 = O.cot_x0, O.cot_x1
first = next(h for h in hx if h[3] == 'tread')
arrive, last = hx[-1], hx[-2]


def quadrant_cut(world, y_min, x_max=TX - 1):
    """The world with the tower's front-left quadrant (x <= x_max, z < TZ,
    from y_min up) taken away."""
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items()
                  if not (p[0] <= x_max and p[2] < TZ and p[1] >= y_min)}
    return out


def at(level):
    return next(h for h in hx if h[1] + 1 == level)


def views():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-13, 19), 'z': (-18, 13)}
    render(w, iso('front-left', yaw=35), f'{OUT}/lighthouse_round_iso_sea.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the sea', note=sub,
           labels=[
               L(f'Stepped round cap {"-".join(str(len(r)) for r in K.ROUND_ROOF_ROWS)} wide, finial (top y={K.FINIAL_Y + 1})',
                 (TX - 1, K.ROOF_Y + 1.5, TZ - 1), 'left'),
               L(f'Lantern {O.lantern_w} wide, flush with the shaft: a round ring of glass panes',
                 (TX - 2, FL + 2, TZ - 2), 'left'),
               L('Deepslate-brick sill', (TX - 3, K.SILL_Y + 0.5, TZ + 0.5), 'left'),
               L(f'Upper shaft {O.shaft_w} wide round: 3-block flat on each face', (TX - 3, 89, TZ + 0.5), 'left'),
               L('Polished-diorite band', (TX - 3, K.BAND_3 + 0.5, TZ + 0.5), 'left'),
               L(f'Setback {O.base_w} to {O.shaft_w} wide, stair ledge', (TX - 3.5, K.LEDGE_Y + 0.5, TZ - 2), 'left'),
               L('Watch-room window, deep reveal', (TX + 0.5, FW + 2, TZ - RB), 'left'),
               L('Deepslate-brick band at the watch-room floor', (TX - 4, K.BAND_1 + 0.5, TZ + 0.5), 'left'),
               L('Slit windows through the 2-thick wall', (TX + 0.5, 76, TZ - RB), 'left'),
               L(f'Lower shaft {O.base_w} wide round: plinth and 11-wide skirt', (TX - 4, TOP + 1, TZ - 1), 'left'),
               L("Keeper's cottage: slate roof, chimney", (CX1, K.COT_RIDGE, CZ), 'right'),
               L(f'Headland, cliff {K.CLIFF_HEIGHT} high', (8, TOP - 3, K.HEAD_Z0), 'right'),
               L(f'Sea, water surface y={WS}', (15, WS, -14), 'right'),
           ])
    render(w, iso('back-right', yaw=35), f'{OUT}/lighthouse_round_iso_land.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the land', note=sub,
           labels=[
               L('Finial', (TX + 1, K.FINIAL_Y + 0.5, TZ + 1), 'right'),
               L('Lantern: round ring of glass panes, no door',
                 (TX + 1.5, FL + 2.5, TZ + 2.5), 'right'),
               L('Sill under the glass', (TX + 0.5, K.SILL_Y + 0.5, TZ + RS + 1), 'right'),
               L('Slit windows on every face', (TX + 0.5, 90, TZ + RS + 1), 'right'),
               L('Watch room', (TX + 0.5, FW + 2, TZ + RB + 1), 'right'),
               L("Keeper's room", (TX + 2.5, FK + 2, TZ + 3), 'right'),
               L('Tower door through the 2-thick wall', (DOOR[0] + 0.5, TOP + 1, DOOR[1] + 1), 'right'),
               L("Keeper's cottage door", (O.cot_door_x + 0.5, TOP + 1, K.COT_Z1 + 1), 'left'),
               L('Chimney over the smoker hearth', (CX1 + 0.5, K.COT_RIDGE + 2, CZ + 0.5), 'left'),
               L('Dirt path from the land', (K.PATH_X[0] + 1, TOP, 8), 'right'),
               L('Lantern post at the door', (K.PATH_X[0] - 0.5, TOP + 2, DOOR[1] + 1.5), 'right'),
           ])
    render(w, ortho('front'), f'{OUT}/lighthouse_round_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'x': (-13, 19)},
           title='Lighthouse: front elevation from the sea', note=sub,
           labels=[
               L(f'Finial y={K.FINIAL_Y}', (TX + 0.5, K.FINIAL_Y + 0.5, TZ - 1), 'left'),
               L(f'Roof y {K.ROOF_Y}..{K.FINIAL_Y - 1}', (TX - 2, K.ROOF_Y + 0.5, TZ - 3), 'left'),
               L(f'Lantern y {FL}..{K.ROOF_Y - 1}: glass panes, lamp on the newel', (TX - 1.5, FL + 2, TZ - 3), 'left'),
               L(f'Sill y={K.SILL_Y}, lantern floor level inside', (TX - 3, K.SILL_Y + 0.5, TZ), 'left'),
               L(f'Band y={K.BAND_3}', (TX - 3, K.BAND_3 + 0.5, TZ), 'left'),
               L(f'Setback ledge y={K.LEDGE_Y}', (TX - 4, K.LEDGE_Y + 0.5, TZ), 'left'),
               L(f'Watch room floor y={FW}, band y={K.BAND_1}', (TX - 4, K.BAND_1 + 0.5, TZ), 'left'),
               L(f"Keeper's room floor y={FK}", (TX - 4, FK + 0.5, TZ), 'left'),
               L(f'Store room floor y={FS} (clifftop)', (TX - 5, TOP + 0.5, TZ), 'left'),
               L(f'Stage 2: {O.shaft_w} wide round, y {K.SETBACK_Y}..{K.SILL_Y - 1}', (TX + 4, 92, TZ), 'right'),
               L(f'Stage 1: {O.base_w} wide round, y {TOP}..{K.SETBACK_Y - 1}', (TX + 5, FK + 3, TZ), 'right'),
               L(f"Keeper's cottage, ridge y={K.COT_RIDGE}", (CX1 - 1, K.COT_RIDGE - 0.5, K.COT_Z0 - 1), 'right'),
               L(f'Cliff {K.CLIFF_HEIGHT} high: water y={WS} to clifftop y={TOP}', (15, TOP - 3, 0), 'right'),
           ])
    # --- plans -----------------------------------------------------------------
    clip_plan = {'x': (-9, 13), 'z': (-14, 2)}
    fr = K.face_cell('-z', TOP, o=O)
    render(w, ortho('top'), f'{OUT}/lighthouse_round_plan_entry.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_plan, y=(None, TOP + 1)), ruler_vfmt=zfmt,
           title=f'Lighthouse, entry level plan (cut at y={TOP + 2}): rows {prof(O.base)}, skirt rows {prof(O.base | O.skirt)}',
           note=sub,
           labels=[
               L('3-block flat on each face (here the sea face)', (fr[0] + 0.5, TOP + 2, fr[1] + 0.5), 'left'),
               L('Wall 2 thick, filled solid to the rooms', (TX - RB + 0.5, TOP + 2, TZ + 1.5), 'left'),
               L('Diagonal steps 2-1-1-2: no corner-only joins', (TX - 3 + 0.5, TOP + 2, TZ - 2.5), 'left'),
               L('Tower door, passage through the wall', (DOOR[0] + 0.5, TOP, DOOR[1] + 0.5), 'left'),
               L(f'Stair starts here: first tread y={first[1]}', (first[0] + 0.5, first[1] + 1, first[2] + 0.5), 'right'),
               L('Cobblestone skirt, 11 wide round', (TX - 5 + 0.5, TOP + 1, TZ + 0.5), 'left'),
               L('Barrels and chests: the store', (TX - 2 + 0.5, TOP + 2, TZ - 0.5), 'left'),
               L('Door from the cottage, through the wall', (CX0 + 0.5, TOP, CZ + 0.5), 'right'),
               L('Smoker hearth under the chimney', (CX1 - 0.5, TOP + 1, CZ + 0.5), 'right'),
               L('Chests, barrel, crafting table', (CX0 + 3.5, TOP + 1, K.COT_Z0 + 1.5), 'right'),
               L('Table and chair', (CX0 + 1.5, TOP + 1, K.COT_Z1 - 0.5), 'right'),
               L('Cottage door', (O.cot_door_x + 0.5, TOP, K.COT_Z1 + 0.5), 'right'),
               L('Path to the land', (K.PATH_X[1] + 0.5, TOP, 1), 'right'),
           ])
    t = at(FK)
    clip_room = {'x': (TX - RB - 1, TX + RB + 1), 'z': (TZ - RB - 1, TZ + RB + 1)}
    render(w, ortho('top'), f'{OUT}/lighthouse_round_plan_keeper.png', scale=SC_ROOM, ruler=True, grid=True,
           style=style, clip=dict(clip_room, y=(None, FK + 1)), ruler_vfmt=zfmt,
           title=f"Lighthouse, keeper's room plan (cut at y={FK + 2})", note=sub,
           labels=[
               L('Bed', (TX - 2 + 0.5, FK + 1, TZ + 1.5), 'left'),
               L('Chest', (TX - 2 + 0.5, FK + 1, TZ - 0.5), 'left'),
               L('Barrel', (TX - 1 + 0.5, FK + 1, TZ - 1.5), 'left'),
               L('Round wall, 2 thick, 3-block flat on each face', (TX - 3 + 0.5, FK + 2, TZ - 2.5), 'left'),
               L('Open stair well', (TX - 0.5, FK, TZ + 0.5), 'left'),
               L(f'Step off the stair here (walking y={FK})', (t[0] + 0.5, t[1] + 1, t[2] + 0.5), 'right'),
               L('Newel', (TX + 0.5, FK + 1, TZ + 0.5), 'right'),
               L('Table with lantern, chair', (TX - 0.5, FK + 1.5, TZ + 2.5), 'left'),
               L('Bookshelves', (TX + 2.5, FK + 1, TZ + 1.5), 'right'),
               L(f'Spruce floor y={FK - 1}', (TX + 1.5, FK, TZ - 1.5), 'right'),
               L('Cottage roof', (CX0 + 0.5, K.COT_RIDGE - 1, CZ + 3.5), 'right'),
           ])
    ys = 90
    render(w, ortho('top'), f'{OUT}/lighthouse_round_plan_shaft.png', scale=SC_ROOM, ruler=True, grid=True,
           style=style, clip={'x': (TX - RB - 2, TX + RB + 2), 'z': (TZ - RB - 2, TZ + RB + 2), 'y': (None, ys)},
           ruler_vfmt=zfmt,
           title=f'Lighthouse, plan in the upper shaft (cut at y={ys + 1}): the three nested circles', note=sub,
           labels=[
               L(f'Upper shaft {O.shaft_w} wide, rows {prof(O.shaft)}, wall 2 thick', (TX - RS + 0.5, ys + 1, TZ - 0.5), 'left'),
               L('3 x 3 stair well: treads, slab landings, newel', (TX - 0.5, ys, TZ + 1.5), 'left'),
               L(f'Setback ledge (stone-brick stairs), {O.base_w} wide, rows {prof(O.base)}',
                 (TX - RB + 0.5, K.LEDGE_Y + 1, TZ + 1.5), 'left'),
               L(f'Plinth skirt, rows {prof(O.base | O.skirt)}', (TX + 1.5, TOP + 1, TZ + RB + 1.5), 'right'),
               L('3-block flat', (TX + RS + 0.5, ys + 1, TZ + 0.5), 'right'),
               L("Keeper's cottage roof", (CX0 + 1.5, K.COT_RIDGE, CZ - 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/lighthouse_round_plan_lantern.png', scale=SC_ROOM, ruler=True, grid=True,
           style=style, clip={'x': (TX - RS - 1, TX + RS + 1), 'z': (TZ - RS - 1, TZ + RS + 1), 'y': (None, FL + 1)},
           ruler_vfmt=zfmt,
           title=f'Lighthouse, lantern room plan (cut at y={FL + 2})', note=sub,
           labels=[
               L('Lamp on the newel top', (TX + 0.5, FL + 2, TZ + 0.5), 'left'),
               L('Stairwell opening: the last turn below', (TX - 0.5, K.SILL_Y - 1, TZ - 0.5), 'left'),
               L('Glass panes, stepping round the diagonals', (TX - 2.5, FL + 2, TZ + 1.5), 'left'),
               L(f'Top slab landing, walking y={FL}', (arrive[0] + 0.5, arrive[1] + 1, arrive[2] + 0.5), 'right'),
               L(f'Last tread y={last[1]}', (last[0] + 0.5, last[1] + 1, last[2] + 0.5), 'right'),
               L('Extra floor cell on each flat (4): the wider lantern', (TX + 0.5, FL, TZ + 2.5), 'right'),
           ])
    # --- cutaway ---------------------------------------------------------------
    wq = quadrant_cut(w, TOP)
    render(wq, iso('front-left', yaw=40, pitch=26), f'{OUT}/lighthouse_round_cutaway_tower.png', scale=SC_CUT,
           style=style, clip={'z': (TZ - RB - 1, TZ + RB + 1), 'x': (TX - RB - 1, TX + RB + 1), 'y': (TOP - 2, None)},
           title='Lighthouse, front-left quarter cut away: the newel stair and rooms inside 2-thick walls', note=sub,
           labels=[
               L('Lamp on top of the newel', (TX + 0.5, FL + 2, TZ), 'right'),
               L(f'Last turn of the stair, up into the lantern room (walking y={FL})',
                 (hx[-6][0] + 0.5, hx[-6][1] + 1, hx[-6][2] + 0.5), 'right'),
               L('Upper shaft: 2-thick round wall round the 3 x 3 stair', (TX - RS, 90, TZ + 0.5), 'left'),
               L('Watch room: lectern, map table, chest', (TX - 2, FW + 1, TZ + 1), 'left'),
               L("Keeper's room: bed, chest, bookshelves", (TX - 2, FK + 1, TZ + 0.5), 'left'),
               L('Store room: barrels and chests', (TX - 2, FS + 1.5, TZ + 1), 'left'),
               L('Lower wall 2 thick (cut)', (TX - RB, 77, TZ), 'left'),
               L('Newel stair, slab landings on the corners', (TX + 1, 77, TZ), 'right'),
               L(f'First tread y={first[1]}', (first[0] + 0.5, first[1] + 0.5, first[2] + 0.5), 'right'),
               L('Lantern glass on the sill', (TX + 1.5, FL + 1, TZ - 3), 'right'),
           ])


def compare():
    """Base design and round variant, same camera and scale, side by side:
    from the sea, and the entry-level plan."""
    os.makedirs(TILES, exist_ok=True)
    wb, _ = K.build('base')
    cols = [('Base: 7 to 5 wide, walls 1 thick', wb),
            (f'Round: {O.base_w} to {O.shaft_w} wide, 3-block flats, walls 2 thick', w)]
    rows = [('iso', iso('front-left', yaw=35), {'x': (-9, 13), 'z': (-15, 4), 'y': (TOP - 2, None)}),
            ('plan', ortho('top'), {'x': (-7, 12), 'z': (-13, -1), 'y': (None, TOP + 1)})]
    grid = []
    for rname, cam, clip in rows:
        line = []
        for i, (title, world) in enumerate(cols):
            p = f'{TILES}/{rname}_{i}.png'
            render(world, cam, p, scale=SC_TILE if rname == 'iso' else 40, clip=clip, style=style)
            line.append((Image.open(p).convert('RGB'), title))
        grid.append(line)
    gap, margin, title_h, head_h = 40, 40, 60, 90
    tw = max(im.width for line in grid for im, _ in line)
    rh = [max(im.height for im, _ in line) + title_h for line in grid]
    W = 2 * margin + 2 * tw + gap
    H = 2 * margin + head_h + sum(rh) + gap * (len(rh) - 1)
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Lighthouse: base design vs round outline (same scale; inside identical)',
           font=font(44), fill=INK)
    y = margin + head_h
    for line, h in zip(grid, rh):
        for c, (im, title) in enumerate(line):
            x = margin + c * (tw + gap)
            d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + h + 6), 14, fill=BG, outline=(200, 196, 188), width=2)
            d.text((x + 14, y + 10), title, font=font(34), fill=INK)
            sheet.paste(im, (x + (tw - im.width) // 2, y + h - im.height))
        y += h + gap
    sheet.save(f'{OUT}/lighthouse_round_compare.png')
    print(f'wrote {OUT}/lighthouse_round_compare.png  {W}x{H}')


if __name__ == '__main__':
    views()
    if '--no-compare' not in sys.argv[1:]:
        compare()
