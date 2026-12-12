"""Enchanting bell tower, option I = H with diorite accents on levels 1-3 and a
worker's room on level 1.

Derek on H (USER): "Every larger building having a small room for the worker
isn't a bad idea. Then I can grab a bed anywhere when I need to." / "A potion
room in here would be good too." / "Use a little more color still like
diorite. The single style brick lower levels is awkward now."
(Earlier: limited glass except level 4, levels 1-3 fewer accents. So I adds
polished diorite on levels 1-3 but still no purple glass or amethyst there,
and the windows stay small.)

I keeps H's section (floors y 0-1, 6-7, 12-13, 18-19, ladder x 10 z 13), level 4
(enchanting room, 15 shelves), E's roof and the bell chamber exactly. New:
  * Exterior levels 1-3, in the castle's light colourway (kit.tower_house):
    diorite quoins on the 8 octagon vertices in alternating 2-row long / short
    stones (long = along the flat face, short = along the chamfer), a diorite
    string course at each floor band (y 7 and 13, like level 4's y 19), a diorite
    sill and head on every small window, diorite door jambs with a chiseled
    keystone, and diorite-wall lantern posts at the door.
  * Rooms: level 1 entrance + worker's room (bed, chest, desk, crafting table,
    barrels, rug, lantern), level 2 potion room (H's alchemy room), level 3
    scriptorium (H's, with a second desk instead of the cartography table).
All I-specific sizes and positions are PROPOSALS (ESTIMATE) unless marked USER.

Run: python -m blockrender scenes/modular-castle/enchant_tower_i.py
Writes out/enchant_tower_optI_iso.png, _cutaway.png, _floors.png,
out/enchant_tower_H_vs_I.png and the option I section of
scenes/modular-castle/enchant_tower_options.md.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enchant_tower as ET                               # noqa: E402
import enchant_tower_f as F                              # noqa: E402
import enchant_tower_g as G                              # noqa: E402
import enchant_tower_h as H                              # noqa: E402
import kit as K                                          # noqa: E402
from enchant_tower import (X0, X1, Z0, Z1, XM, ZM, CELL, GROUND, HEADROOM, EDGE, INNER,  # noqa: E402
                           VERTS, CHAMFER, LADDER, DIO, AMETHYST, PGLASS, PPANE, floor_y,
                           walk_y)
from enchant_tower_f import ENCH, EY, CEIL, TOP, TABLE  # noqa: E402
from enchant_tower_h import BAND_Y, WIN_H, WIN_ABOVE_WALK, WINDOW, FACE_WINDOWS, ACCESS  # noqa: E402
from blockrender import L, ortho, iso, render            # noqa: E402
from blockrender.render import BG, INK, font             # noqa: E402

OUT = 'out'

# ---------------------------------------------------------------- dimensions
STOREYS = ("Level 1: entrance + worker's room",      # USER idea (small room for the worker)
           'Level 2: potion room',                    # USER idea (alchemy room, H)
           'Level 3: scriptorium',                    # H
           'Level 4: enchanting room')                # USER
CAM = G.CAM
ISO_SCALE = 26                  # iso px per block (render setting)
CUT_SCALE = 42                  # cutaway px per block (render setting)
PLAN_SCALE = 62                 # floor-plan px per block (render setting)
PLAN_MARGIN, PLAN_GAP, PLAN_HEAD = 50, 40, 90

QUOIN_ROWS = K.QUOIN_ROWS       # rows per quoin stone before long / short swap (kit: 2)
QUOIN_Y0 = GROUND + 3           # first quoin row, just above the cobblestone base course
BANDS = [floor_y(k) + 1 for k in range(1, ENCH)]      # string courses y 7, 13 (ESTIMATE)
KEYSTONE = 'chiseled_stone_bricks'                    # door head (USER: simple stone)
JAMB = DIO

# ---- level 1: worker's room (all ESTIMATE; inner floor x 2-12 at z 5-11, x 3-11 at
# z 4 and 12, x 4-10 at z 3 and 13; door x 7, z 2; ladder x 10, z 13)
BED_HEAD = (2, 10)              # head against the left wall, foot toward the room
BED_FOOT = (3, 10)
BED_FACING = '-x'               # direction the head points
BED_BARREL = (2, 9)             # bedside table with a candle
BED_CHEST = (2, 11)             # chest on the other side
CRAFT = (12, 9)                 # crafting table on the right wall
DESK = (12, 10)                  # small desk (dark oak slab) + chair
CHAIR = (11, 10)
L1_BARRELS = [(12, 8), (12, 11)]
RUG = [(x, z) for x in range(6, 9) for z in range(6, 9)]          # 3 x 3 red centre
RUG_BORDER = [(x, z) for x in range(5, 10) for z in range(5, 10) if (x, z) not in RUG]
LANTERN_AT = (XM, ZM)

# ---- level 3: second desk instead of H's cartography table
DESK3 = H.CARTO                 # (12, 9): same cell


# ---------------------------------------------------------------- exterior
def _quoin_cells(v):
    """(long, short) neighbour of vertex v: long runs along the flat face, short
    along the chamfer."""
    on_z = v[1] in (Z0, Z1)
    near = [(v[0] + dx, v[1] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)
            if (dx or dz) and (v[0] + dx, v[1] + dz) in EDGE]
    long_ = [c for c in near if (c[1] == v[1] if on_z else c[0] == v[0])]
    short = [c for c in near if c not in long_]
    assert len(long_) == 1 and len(short) == 1, (v, near)
    return long_[0], short[0]


def facade(w):
    """H's facade, then the diorite accents on levels 1-3."""
    H.facade(w)
    top = BAND_Y - 1
    # string courses at the floor bands of levels 2 and 3 (level 4's is H's)
    for y in BANDS:
        for x, z in EDGE:
            w.put(x, y, z, DIO)
    # quoins: 2-row alternating long / short stones on the 8 vertices
    for v in VERTS:
        lng, sht = _quoin_cells(v)
        for y in range(QUOIN_Y0, top + 1):
            if y in BANDS:
                continue
            k = ((y - QUOIN_Y0) // QUOIN_ROWS) % 2
            for c in (v, lng if k == 0 else sht):
                w.put(c[0], y, c[1], DIO)
    # window surrounds: sill under, head over every small window
    for k in range(ENCH):
        y0 = walk_y(k) + WIN_ABOVE_WALK
        for face, c in FACE_WINDOWS.items():
            if k == 0 and face == 'front':
                continue
            w.put(c[0], y0 - 1, c[1], DIO)
            w.put(c[0], y0 + WIN_H, c[1], DIO)
    # door: diorite jambs, chiseled keystone, diorite-wall lantern posts
    g = walk_y(0)
    for y in range(g, g + 3):
        w.put(XM - 1, y, Z0, JAMB)
        w.put(XM + 1, y, Z0, JAMB)
    w.put(XM, ET.DOOR_HEAD, Z0, KEYSTONE)
    for sx in (-2, 2):
        w.put(XM + sx, g + 1, Z0 - 1, 'diorite_wall')
        w.put(XM + sx, g, Z0 - 1, 'diorite_wall')


# ---------------------------------------------------------------- rooms
def _at(c, y):
    return c[0], y, c[1]


def rooms(w):
    H.rooms(w)                                   # H's three rooms, then rework 1 and 3
    g0, g2 = walk_y(0), walk_y(2)
    keep = (LADDER, LANTERN_AT)
    for (x, y, z), b in list(w.items()):         # empty level 1 of the armoury
        if g0 <= y < g0 + HEADROOM and (x, z) in INNER and (x, z) not in keep:
            w.remove(x, y, z)
    for c in RUG_BORDER:
        w.put(*_at(c, g0), 'blue_carpet')
    for c in RUG:
        w.put(*_at(c, g0), 'red_carpet')
    w.put(*_at(BED_HEAD, g0), 'bed', facing=BED_FACING, part='head')
    w.put(*_at(BED_FOOT, g0), 'bed', facing=BED_FACING)
    w.put(*_at(BED_BARREL, g0), 'barrel')
    w.put(BED_BARREL[0], g0 + 1, BED_BARREL[1], 'candle')
    w.put(*_at(BED_CHEST, g0), 'chest', facing='+x')
    w.put(*_at(CRAFT, g0), 'crafting_table')
    w.put(*_at(DESK, g0), 'dark_oak_slab', half='top')
    w.put(DESK[0], g0 + 1, DESK[1], 'candle')
    w.put(*_at(CHAIR, g0), 'spruce_stairs', facing='-x')
    for c in L1_BARRELS:
        w.put(*_at(c, g0), 'barrel')
    # level 3: the cartography table becomes a second desk with a chair
    assert w.get(*_at(DESK3, g2)).name == 'cartography_table'
    w.put(*_at(DESK3, g2), 'dark_oak_slab', half='top')
    w.put(DESK3[0] - 1, g2, DESK3[1], 'spruce_stairs', facing='-x')
    w.put(DESK3[0], g2 + 1, DESK3[1], 'candle')


# ---------------------------------------------------------------- build / checks
def build():
    w, info = F.build(roof=G.roof, facade=facade, rooms=rooms)
    info['option'] = 'I'
    check(w)
    return w, info


def check(w):
    lx, lz = LADDER
    for y in range(walk_y(0), EY + 1):
        assert w.get(lx, y, lz).name == 'ladder', f'ladder broken at y {y}'
    for k in range(ENCH + 1):
        for dy in (0, 1):
            assert w.get(ACCESS[0], walk_y(k) + dy, ACCESS[1]) is None, \
                f'ladder access blocked on level {k + 1}'
    for dy in (0, 1):                              # door path: the cell inside the door
        assert w.get(XM, walk_y(0) + dy, Z0 + 1) is None
    banned = {AMETHYST, ET.CLUSTER, PGLASS, PPANE}
    for (x, y, z), b in w.items():
        if (x, z) not in INNER and GROUND <= y < floor_y(ENCH) + 1:
            assert b.name not in banned, f'{b.name} below level 4 at {(x, y, z)}'
    assert ET.check_enchanting(w, TABLE) == ET.SHELVES


def i_counts(w):
    return H.h_counts(w)


# ---------------------------------------------------------------- labels
def iso_labels(info):
    sb = info['spire_base']
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    return [
        L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right'),
        L("Octagonal deepslate-tile spire (E's)", (XM + 0.5, sb + 9, Z0 + 4), 'left'),
        L('Purple glass lucarnes (bell chamber behind)',
          (XM + 0.5, info['lucarne'] + 1.5, Z0 + 1), 'right'),
        L('Polished diorite corbel cornice', (X0 + 0.5, TOP + 0.6, Z0 + 3), 'left'),
        L('Amethyst post caps', (X1 - CHAMFER + 0.5, TOP + 0.5, Z0 - 1), 'right'),
        L('Level 4 enchanting room: full-height purple glass', (XM + 2, EY + 2.5, Z0), 'right'),
        L('Polished diorite posts (level 4)', (F.VX + 0.5, EY + 3, Z0), 'left'),
        L('Diorite string course: base of level 4', (X0, BAND_Y + 0.5, Z0 + CHAMFER + 1.5),
          'left'),
        L('Diorite string course: floor 3', (X0, BANDS[1] + 0.5, ZM + 1.5), 'left'),
        L('Diorite string course: floor 2', (X1 - CHAMFER + 0.5, BANDS[0] + 0.5, Z0), 'right'),
        L('Diorite quoins, alternating long / short', (F.VX, g2 + 3.5, Z0), 'left'),
        L('Diorite sill + head on each small window', (XM + 0.5, g1 + 3.5, Z0), 'right'),
        L('Door: diorite jambs, chiseled keystone', (XM + 1.5, g0 + 1, Z0), 'right'),
        L('Stone bricks, cracked + mossy (levels 1-3)', (X0, g1 + 1.5, ZM - 2.5), 'left'),
        L('Cobblestone base course', (X0, GROUND + 2.5, Z0 + 4.5), 'left'),
        L('Cobblestone plinth (16 x 16)', (CELL - 1, GROUND + 1.5, 2), 'right'),
    ]


def cut_labels(info):
    tx, ty, tz = TABLE
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    return [
        L(f'{STOREYS[3]} (5 rows headroom)', (X0 + 1.5, EY + 3.5, ZM + 1), 'left'),
        L('Diorite string course (transition)', (X0 + 0.5, BAND_Y + 0.5, ZM + 3), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(3) + 1, ZM), 'left'),
        L(STOREYS[2], (X0 + 2.5, g2, ZM + 1), 'left'),
        L('Sugar cane planter under the window', (2.5, g2 + 1, ZM + 1.5), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(2) + 1, ZM), 'left'),
        L(STOREYS[1], (X0 + 2.5, g1, ZM + 1), 'left'),
        L('Nether wart in soul sand (back wall)', (4.5, g1 + 1.3, 13.5), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(1) + 1, ZM), 'left'),
        L(STOREYS[0], (X0 + 2.5, g0, ZM + 1), 'left'),
        L('Bed (head to the wall), chest, bedside barrel', (BED_FOOT[0] + 0.5, g0 + 0.6, 10.5),
          'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        L('Purple glass blocks, full height', (XM - 1.5, EY + 3, Z1), 'right'),
        L('Enchanting table, 15 bookshelves', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Ladder x 10 z 13, all floors', (LADDER[0] + 0.5, g2 + 1.5, LADDER[1] + 0.9),
          'right'),
        L('Bookshelves + chests (back wall)', (6.5, g2 + 1.5, Z1 - 1), 'left'),
        L('Lecterns', (8.5, g2 + 0.9, 10.5), 'right'),
        L('Second desk + chair, desks', (12.5, g2 + 1, 9.5), 'right'),
        L('Potion shelves', (8.5, g1 + 1.3, Z1 - 0.5), 'left'),
        L('Brewing stands on a counter', (12.5, g1 + 1.5, 11.5), 'right'),
        L('Cauldron with water', (11.5, g1 + 0.8, 12.5), 'right'),
        L('Rug (red + blue carpet)', (7.5, g0 + 0.1, 6.5), 'left'),
        L('Desk + crafting table, barrels', (12.5, g0 + 1, 9.5), 'right'),
        L('Small glass-pane window, diorite sill + head', (X0 + 0.5, g1 + 2, ZM + 0.5), 'left'),
    ]


def plan_labels(k):
    g = walk_y(k)
    if k == 0:
        return [L('Door', (XM + 0.5, g, Z0 + 0.5), 'left'),
                L('Bed', (BED_HEAD[0] + 1, g + 1, BED_HEAD[1] + 0.5), 'left'),
                L('Chest', (BED_CHEST[0] + 0.5, g + 1, BED_CHEST[1] + 0.5), 'left'),
                L('Bedside barrel + candle', (BED_BARREL[0] + 0.5, g + 1, BED_BARREL[1] + 0.5),
                  'left'),
                L('Rug', (RUG[0][0] + 0.5, g, RUG[0][1] + 0.5), 'left'),
                L('Ladder', (LADDER[0] + 0.5, g + 1, LADDER[1] + 0.5), 'right'),
                L('Barrel', (L1_BARRELS[1][0] + 0.5, g + 1, L1_BARRELS[1][1] + 0.5), 'right'),
                L('Chair + desk', (DESK[0] + 0.5, g + 1, DESK[1] + 0.5), 'right'),
                L('Crafting table', (CRAFT[0] + 0.5, g + 1, CRAFT[1] + 0.5), 'right'),
                L('Barrel', (L1_BARRELS[0][0] + 0.5, g + 1, L1_BARRELS[0][1] + 0.5), 'right'),
                L('Window (x 3)', (X1 + 0.5, g + 2, ZM + 0.5), 'right')]
    out = H.plan_labels(k)
    if k == 2:
        out = [lab for lab in out if lab.text != 'Cartography table']
        out.append(L('Second desk + chair', (12.5, g + 1, 9.5), 'right'))
    return out


# ---------------------------------------------------------------- floor-plan sheet
def floors_sheet(w, path):
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for k in range(len(STOREYS)):
        p = f'{OUT}/_tiles/enchant_i_plan_{k}.png'
        render(w, ortho('top'), p, labels=plan_labels(k), scale=PLAN_SCALE,
               clip={'x': (X0, X1), 'z': (Z0, Z1), 'y': (floor_y(k), walk_y(k) + 1)})
        t = Image.open(p).convert('RGB')
        bb = ImageChops.difference(t, Image.new('RGB', t.size, BG)).getbbox()
        tiles.append(t.crop((max(bb[0] - 20, 0), max(bb[1] - 20, 0),
                             min(bb[2] + 20, t.width), min(bb[3] + 20, t.height))))
    cols = 2
    tw = max(t.width for t in tiles)
    th = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    head = 80
    cell_h = PLAN_HEAD + th
    W = 2 * PLAN_MARGIN + cols * tw + PLAN_GAP * (cols - 1)
    Ht = PLAN_MARGIN + head + rows * cell_h + PLAN_GAP * (rows - 1) + PLAN_MARGIN
    im = Image.new('RGB', (W, Ht), BG)
    d = ImageDraw.Draw(im)
    d.text((PLAN_MARGIN, PLAN_MARGIN), 'Enchanting bell tower, option I: floor plans '
           '(each cut just above its floor; front / door at the bottom)', font=font(44),
           fill=INK)
    for k, t in enumerate(tiles):
        x = PLAN_MARGIN + (k % cols) * (tw + PLAN_GAP)
        y = PLAN_MARGIN + head + (k // cols) * (cell_h + PLAN_GAP)
        d.rounded_rectangle((x - 8, y - 8, x + tw + 8, y + cell_h + 8), 16, fill=BG,
                            outline=(200, 196, 188), width=2)
        d.text((x + 16, y + 6), STOREYS[k], font=font(34), fill=INK)
        d.text((x + 16, y + 50), f'walk level y {walk_y(k)}, floor y {floor_y(k)}-'
               f'{floor_y(k) + 1}', font=font(26, bold=False), fill=INK)
        im.paste(t, (x + (tw - t.width) // 2, y + PLAN_HEAD))
    im.save(path)
    print(f'wrote {path}  {W}x{Ht}')


# ---------------------------------------------------------------- notes
MD_MARKER = '<!-- option I (generated by enchant_tower_i.py) -->'


def md_section(w, info, ch, ci):
    tx, ty, tz = TABLE
    contents = (
        'door with diorite jambs and a chiseled keystone; bed (head to the left wall), '
        'bedside barrel with a candle, chest, small desk (dark oak slab, spruce-stair chair, '
        'candle), crafting table, 2 barrels, 5 x 5 rug (3 x 3 red centre, blue border), lantern; '
        'the door path and the ladder cell stay clear',
        "H's alchemy room: 2 brewing stands on a spruce-slab counter, cauldron with water, "
        'nether wart in a 3-block soul sand planter, two potion shelves, 4 barrels, lantern',
        "H's scriptorium: sugar cane planter, 6 bookshelves, 2 chests, 2 lecterns, 3 desks "
        '(the third replaces the cartography table) with chairs and candles, lantern',
        'unchanged: enchanting table, 15 shelves (asserted), lectern, 2 chests, 5 lanterns')
    st = '\n'.join(f'| {STOREYS[k]} | {floor_y(k)}-{floor_y(k) + 1} | {walk_y(k)} | {c} |'
                   for k, c in enumerate(contents))

    def row(name, key):
        return f"| {name} | {ci[key]} | {ch[key]} | {ci[key] - ch[key]:+d} |"
    return f"""{MD_MARKER}
## Option I: H with diorite accents and a worker's room

Derek on H (USER): "Every larger building having a small room for the worker
isn't a bad idea. Then I can grab a bed anywhere when I need to." "A potion
room in here would be good too." "Use a little more color still like diorite.
The single style brick lower levels is awkward now."
Scene: `enchant_tower_i.py`. Renders: `enchant_tower_optI_iso.png`,
`enchant_tower_optI_cutaway.png`, `enchant_tower_optI_floors.png`,
`enchant_tower_H_vs_I.png`.

Level 4, the roof and the bell chamber are H's, block for block.

### Exterior accents on levels 1-3 (the castle's light colourway)

- **Quoins:** polished diorite on the 8 octagon vertices from y {QUOIN_Y0} up to the
  level-4 band, alternating 2-row stones as on the tall tower house: a long
  stone runs along the flat face, a short stone along the chamfer.
- **String courses:** a diorite ring at y {BANDS[0]} and y {BANDS[1]} (top row of the
  floors under levels 3 and 4), matching level 4's course at y {BAND_Y}.
- **Windows:** still 1 x {WIN_H} plain glass panes, now with a diorite sill and head
  ({ci['windows']} windows).
- **Door:** diorite jambs, a chiseled stone keystone, diorite-wall lantern posts.
- **Still absent below level 4:** purple glass and amethyst (asserted in code).
  The cobblestone base course and plinth stay; the body is weathered stone brick.

### Storeys and rooms (furniture positions are proposals)

| Storey | Floor rows | Walk level | Contents |
|---|---|---|---|
{st}

Level 1 is the entrance and the worker's room: bed at x {BED_HEAD[0]}-{BED_FOOT[0]}, z {BED_HEAD[1]}. The
ladder (x {LADDER[0]}, z {LADDER[1]}) and the cell in front of it (x {ACCESS[0]}, z {ACCESS[1]}) are clear
on every level, as is the cell inside the door (asserted). Enchanting table at
x {tx}, y {ty}, z {tz}; `check_enchanting()` counts **{info['shelves']} valid shelves** (asserted).

### Key block counts (whole module, terrain excluded)

| Block | I | H | I - H |
|---|---|---|---|
| Polished diorite (+ stairs, wall) | {ci['diorite']} | {ch['diorite']} | {ci['diorite'] - ch['diorite']:+d} |
| of which outside (walls, quoins, bands, cornice) | {ci['dio_ext']} | {ch['dio_ext']} | {ci['dio_ext'] - ch['dio_ext']:+d} |
| of which inside (floor checkerboard) | {ci['dio_int']} | {ch['dio_int']} | {ci['dio_int'] - ch['dio_int']:+d} |
| Purple glass (panes + blocks) | {ci['glass']} ({ci['pane']} + {ci['block']}) | {ch['glass']} ({ch['pane']} + {ch['block']}) | {ci['glass'] - ch['glass']:+d} |
{row('Amethyst blocks', 'amethyst')}
{row('Stone bricks (+ cracked, mossy)', 'stone')}
| Plain glass panes (windows) | {ci['c']['glass_pane']} | {ch['c']['glass_pane']} | {ci['c']['glass_pane'] - ch['c']['glass_pane']:+d} |
| **Total blocks** | **{ci['total']:,}** | **{ch['total']:,}** | {ci['total'] - ch['total']:+,d} |

Purple glass and amethyst are exactly H's (level 4 and the roof only).
"""


# ---------------------------------------------------------------- main
def main():
    w, info = build()
    wh, _ = H.build()
    ch, ci = i_counts(wh), i_counts(w)
    title = 'Enchanting bell tower, option I (diorite-trimmed stone body, worker room)'
    render(w, CAM, f'{OUT}/enchant_tower_optI_iso.png', labels=iso_labels(info),
           scale=ISO_SCALE, title=f'{title}: levels 1-3 diorite accents, level 4 enchanting room')
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/enchant_tower_optI_cutaway.png', labels=cut_labels(info),
           clip={'z': (ZM, None), 'y': (None, TOP)}, scale=CUT_SCALE,
           title=f'{title}: cutaway (front half removed)')
    floors_sheet(w, f'{OUT}/enchant_tower_optI_floors.png')
    F.pair_sheet(wh, w, ch, ci, key='I', cam=CAM, left='H',
                 title='Enchanting bell tower: option H vs option I',
                 heads=[(ET.OPTIONS['H']['title'],
                         ['Plain stone levels 1-3, glass + posts on level 4',
                          f"Diorite {ch['diorite']}  Purple glass {ch['glass']}  "
                          f"Amethyst {ch['amethyst']}"]),
                        (ET.OPTIONS['I']['title'],
                         ['Diorite quoins, bands, window surrounds on levels 1-3',
                          f"Diorite {ci['diorite']}  Purple glass {ci['glass']}  "
                          f"Amethyst {ci['amethyst']}"])])
    F.update_md(md_section(w, info, ch, ci), MD_MARKER, 'I')
    print(f"I: shelves {info['shelves']}, windows {ci['windows']}, diorite {ci['diorite']} "
          f"(ext {ci['dio_ext']}, int {ci['dio_int']}), glass {ci['glass']}, amethyst "
          f"{ci['amethyst']}, stone {ci['stone']}, total {ci['total']}; H diorite "
          f"{ch['diorite']} stone {ch['stone']} total {ch['total']}")


if __name__ == '__main__':
    main()
