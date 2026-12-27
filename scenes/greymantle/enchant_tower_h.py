"""Enchanting bell tower, option H = G with a plain stone body on levels 1-3.

The user on G (USER): "Limited glass except level 4. Keep [levels] 1-3 less
accents, like just the base blocks." They also asked what to put on the first
three floors so they don't feel empty.

H keeps G's section (four storeys, floors y 0-1, 6-7, 12-13, 18-19, the
15-shelf enchanting room on level 4, the ladder at x 10, z 13), E's roof built
by the same code (enchant_tower.roof via enchant_tower_g.roof) and G's bell
chamber in the spire. What changes:
  * Levels 1-3 (y 0-17) are plain castle body: stone bricks weathered with
    cracked / mossy (kit.weather), a cobblestone base course, no diorite posts
    or string courses, no amethyst, no purple glass. One small 1 x 2 window
    (plain glass pane) per flat face per storey, none on the chamfers; the
    front face of level 1 has the door instead, in a chiseled-stone surround.
    The plinth coping is cobblestone instead of diorite.
  * Level 4 (enchanting room, y 18-25) keeps the full treatment: a diorite
    string course at its floor (y 19, the transition), the 12 diorite posts,
    full-height purple glass blocks in every bay, the diorite top course, then
    E's amethyst caps, corbel cornice and spire.
  * The three lower storeys are furnished: armoury (level 1), alchemy room
    (level 2), scriptorium (level 3).
All H-specific sizes and positions are PROPOSALS (ESTIMATE) unless marked USER.

Run: python -m blockrender scenes/greymantle/enchant_tower_h.py
Writes out/enchant_tower_optH_iso.png, _cutaway.png, _floors.png,
out/enchant_tower_G_vs_H.png and the option H section of
scenes/greymantle/enchant_tower_options.md.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enchant_tower as ET                               # noqa: E402
import enchant_tower_f as F                              # noqa: E402
import enchant_tower_g as G                              # noqa: E402
import kit as K                                          # noqa: E402
from enchant_tower import (X0, X1, Z0, Z1, XM, ZM, CELL, GROUND, HEADROOM,  # noqa: E402
                           EDGE, INNER, POSTS, POST_SET, LADDER, DIO, AMETHYST, PGLASS,
                           PPANE, floor_y, walk_y, pane_axis)
from enchant_tower_f import STOREYS as F_STOREYS, ENCH, EY, CEIL, TOP, TABLE, counts  # noqa: E402,F401
from blockrender import L, iso, ortho, render            # noqa: E402
from blockrender.render import BG, INK, font             # noqa: E402

OUT = 'out'

# ---------------------------------------------------------------- dimensions
# Section, roof, bell chamber: option G (USER: room on level 4, E's roof).
STOREYS = ('Level 1: entrance + armoury',
           'Level 2: alchemy room',
           'Level 3: scriptorium',
           'Level 4: enchanting room')        # room names: USER ideas, layout ESTIMATE
WIN_H = 2                       # lower windows: 1 wide x 2 tall (USER: "small windows")
WIN_ABOVE_WALK = 1              # window bottom row above the walk level (ESTIMATE)
WINDOW = 'glass_pane'           # plain glass pane (USER default; purple only if better)
BAND_Y = floor_y(ENCH) + 1      # diorite string course at the base of level 4 (y 19)
POST_Y0 = BAND_Y + 1            # level-4 posts stand on the string course (y 20)
FRAME = 'chiseled_stone_bricks'  # door surround (USER: simple stone / chiseled stone)
CAM = G.CAM                     # standard 45 degree camera, as E and G (render setting)
ISO_SCALE = 26                  # iso px per block (render setting)
CUT_SCALE = 42                  # cutaway px per block (render setting)
PLAN_SCALE = 64                 # floor plans px per block (render setting)
PLAN_MARGIN, PLAN_GAP, PLAN_HEAD = 50, 40, 90   # floor-plan sheet layout (render setting)

# the four flat faces: window cell (centre of the face)
FACE_WINDOWS = {'front': (XM, Z0), 'back': (XM, Z1), 'left': (X0, ZM), 'right': (X1, ZM)}
ACCESS = (LADDER[0], LADDER[1] - 1)          # cell in front of the ladder, kept clear


# ---------------------------------------------------------------- exterior
def facade(w):
    """Plain stone levels 1-3, full diorite / purple glass treatment on level 4."""
    # plinth coping: plain cobblestone (G has diorite)
    for x in range(CELL):
        for z in range(CELL):
            if x in (0, CELL - 1) or z in (0, CELL - 1):
                w.put(x, GROUND + 1, z, K.BASE)
    # cobblestone base course (= ground-floor sill); the rest is body (weathered later)
    for x, z in EDGE:
        w.put(x, GROUND + 2, z, K.BASE)
    # small windows: one per flat face per storey, none on the chamfers
    for k in range(ENCH):
        y0 = walk_y(k) + WIN_ABOVE_WALK
        for face, c in FACE_WINDOWS.items():
            if k == 0 and face == 'front':
                continue                          # the door is on this face
            for y in range(y0, y0 + WIN_H):
                w.put(c[0], y, c[1], WINDOW, axis=pane_axis(c))
    # door: dark oak, chiseled stone jambs and head, cobble-wall lantern posts
    g = walk_y(0)
    w.clear(XM, g, Z0, XM, g + 1, Z0)
    w.door(XM, g, Z0, K.DOOR, facing='-z')
    for y in range(g, g + 3):
        w.put(XM - 1, y, Z0, FRAME)
        w.put(XM + 1, y, Z0, FRAME)
    w.put(XM, ET.DOOR_HEAD, Z0, FRAME)
    for sx in (-2, 2):
        w.put(XM + sx, g + 2, Z0 - 1, 'lantern')
        w.put(XM + sx, g + 1, Z0 - 1, 'cobblestone_wall')
        w.put(XM + sx, g, Z0 - 1, 'cobblestone_wall')
    # ---- level 4: string course, posts, full-height purple glass blocks, top course
    for x, z in EDGE:
        w.put(x, BAND_Y, z, DIO)
        w.put(x, TOP, z, DIO)
    for c in EDGE:
        if c not in POST_SET:
            for y in range(EY, CEIL):
                w.put(c[0], y, c[1], PGLASS)
    for c in POSTS:
        w.fill(c[0], POST_Y0, c[1], c[0], TOP, c[1], DIO)
    # amethyst caps + corbel cornice come with E's roof (G.roof -> ET.roof)


# ---------------------------------------------------------------- lower rooms
# Furniture positions (all ESTIMATE). Inner floor: x 2-12 at z 5-11, x 3-11 at
# z 4 and 12, x 4-10 at z 3 and 13. Door at x 7, z 2; ladder x 10, z 13.
ARMOUR_STANDS = [(5, 13), (6, 13), (7, 13)]             # back wall, facing the room
RACK = [(8, 'sword', 'shield'), (9, 'axe', 'bow')]      # back wall, x: frame items (low, high)
L1_BARRELS = [(2, 5), (2, 6), (2, 10), (2, 11)]
ANVIL, GRINDSTONE, SMITHING = (12, 9), (12, 10), (12, 11)
L1_CHEST = (11, 12)
BREW = [(12, 9), (12, 11)]                              # brewing stands on a counter
COUNTER = [(12, 9), (12, 10), (12, 11)]
CAULDRON = (11, 12)
WART = [(4, 13), (5, 13), (6, 13)]                      # soul sand planter, back wall
POTION_SHELF = [7, 8, 9]                                # back wall x, two shelves
L2_BARRELS = [(2, 9, 0), (2, 10, 0), (2, 9, 1), (3, 12, 0)]
CANE_SAND = [(2, ZM - 1), (2, ZM + 1)]                  # flush in the floor, under the
CANE_WATER = (2, ZM)                                    # left window, water between
L3_SHELVES = [5, 6, 7]                                  # back wall x, 2 high
L3_CHESTS = [8, 9]                                      # back wall x
LECTERNS = [(6, 10), (8, 10)]
CARTO = (12, 9)
DESK_R = [(12, 10), (12, 11)]                           # dark oak slab desks + chairs
DESK_L = [(3, 11), (3, 12)]


def rooms(w):
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    # ---- level 1: entrance + armoury
    for x, z in ARMOUR_STANDS:
        w.put(x, g0, z, 'armor_stand', facing='-z', armor='chain' if x == 6 else 'iron')
    for x, lo, hi in RACK:                        # weapons rack: fence rail + item frames
        w.put(x, g0, Z1 - 1, 'spruce_fence')
        w.put(x, g0 + 1, Z1 - 1, 'item_frame', wall='+z', item=lo)
        w.put(x, g0 + 2, Z1 - 1, 'item_frame', wall='+z', item=hi)
    w.put(*_at(ANVIL, g0), 'anvil', axis='z')
    w.put(*_at(GRINDSTONE, g0), 'grindstone', axis='x')
    w.put(*_at(SMITHING, g0), 'smithing_table')
    w.put(*_at(L1_CHEST, g0), 'chest', facing='-z')
    for c in L1_BARRELS:
        w.put(*_at(c, g0), 'barrel')
    w.put(XM, g0 + HEADROOM - 1, ZM, 'lantern', hanging=True)
    # ---- level 2: alchemy room
    for c in COUNTER:
        w.put(*_at(c, g1), 'spruce_slab', half='top')
    for c in BREW:
        w.put(*_at(c, g1 + 1), 'brewing_stand')
    w.put(COUNTER[1][0], g1 + 1, COUNTER[1][1], 'potion_bottles', axis='z')
    w.put(*_at(CAULDRON, g1), 'cauldron', level=3)
    for c in WART:
        w.put(*_at(c, g1), 'soul_sand')
        w.put(*_at(c, g1 + 1), 'nether_wart')
    for x in POTION_SHELF:                        # two shelves of potions on the back wall
        w.put(x, g1, Z1 - 1, 'spruce_slab', half='top')
        w.put(x, g1 + 1, Z1 - 1, 'potion_bottles', axis='x')
        w.put(x, g1 + 2, Z1 - 1, 'spruce_slab', half='top')
        w.put(x, g1 + 3, Z1 - 1, 'potion_bottles', axis='x', count=2)
    for x, z, dy in L2_BARRELS:
        w.put(x, g1 + dy, z, 'barrel')
    w.put(XM, g1 + HEADROOM - 1, ZM, 'lantern', hanging=True)
    # ---- level 3: scriptorium
    for c in CANE_SAND:                           # sugar cane planter, flush in the floor
        w.put(c[0], g2 - 1, c[1], 'sand')
        w.put(c[0], g2, c[1], 'sugar_cane')
        w.put(c[0], g2 + 1, c[1], 'sugar_cane')
    w.put(CANE_WATER[0], g2 - 1, CANE_WATER[1], 'water')
    for x in L3_SHELVES:
        w.put(x, g2, Z1 - 1, 'bookshelf')
        w.put(x, g2 + 1, Z1 - 1, 'bookshelf')
    for x in L3_CHESTS:
        w.put(x, g2, Z1 - 1, 'chest', facing='-z')
    for c in LECTERNS:
        w.put(*_at(c, g2), 'lectern')
    w.put(*_at(CARTO, g2), 'cartography_table')
    for c in DESK_R:
        w.put(*_at(c, g2), 'dark_oak_slab', half='top')
        w.put(c[0] - 1, g2, c[1], 'spruce_stairs', facing='-x')
    for c in DESK_L:
        w.put(*_at(c, g2), 'dark_oak_slab', half='top')
        w.put(c[0] + 1, g2, c[1], 'spruce_stairs', facing='+x')
    w.put(DESK_R[1][0], g2 + 1, DESK_R[1][1], 'candle')
    w.put(DESK_L[0][0], g2 + 1, DESK_L[0][1], 'candle')
    w.put(XM, g2 + HEADROOM - 1, ZM, 'lantern', hanging=True)


def _at(c, y):
    return c[0], y, c[1]


# ---------------------------------------------------------------- build / checks
def build():
    w, info = F.build(roof=G.roof, facade=facade, rooms=rooms)
    info['option'] = 'H'
    check(w)
    return w, info


def check(w):
    """Ladder route clear, the lower storeys plain outside, all placed in the tower."""
    lx, lz = LADDER
    for y in range(walk_y(0), EY + 1):
        assert w.get(lx, y, lz).name == 'ladder', f'ladder broken at y {y}'
    for k in range(ENCH + 1):
        for dy in (0, 1):
            assert w.get(ACCESS[0], walk_y(k) + dy, ACCESS[1]) is None, \
                f'ladder access blocked on level {k + 1}'
    accents = set(F.DIORITE) | {AMETHYST, ET.CLUSTER, PGLASS, PPANE}
    for (x, y, z), b in w.items():
        if (x, z) not in INNER and GROUND <= y < floor_y(ENCH) + 1:
            assert b.name not in accents, f'accent {b.name} on the plain body at {(x, y, z)}'
    assert ET.check_enchanting(w, TABLE) == ET.SHELVES


# ---------------------------------------------------------------- counts
STONE = ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks')


def h_counts(w):
    c = counts(w)
    c['stone'] = sum(c['c'][n] for n in STONE)
    ext = K.count(w, keep=lambda x, y, z: (x, z) not in INNER)
    c['dio_ext'] = sum(ext[n] for n in F.DIORITE)
    c['dio_int'] = c['diorite'] - c['dio_ext']
    c['windows'] = sum(1 for p, b in w.items() if b.name == WINDOW) // WIN_H
    return c


# ---------------------------------------------------------------- labels
def iso_labels(info):
    sb = info['spire_base']
    return [
        L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right'),
        L("Octagonal deepslate-tile spire (E's)", (XM + 0.5, sb + 9, Z0 + 4), 'left'),
        L('Purple glass lucarnes (bell chamber behind)', (XM + 0.5, info['lucarne'] + 1.5,
                                                          Z0 + 1), 'right'),
        L('Polished diorite corbel cornice', (X0 + 0.5, TOP + 0.6, Z0 + 3), 'left'),
        L('Amethyst post caps', (X1 - ET.CHAMFER + 0.5, TOP + 0.5, Z0 - 1), 'right'),
        L('Level 4 enchanting room: full-height purple glass blocks', (XM + 2, EY + 2.5, Z0),
          'right'),
        L('Polished diorite posts (level 4 only)', (F.VX + 0.5, EY + 3, Z0), 'left'),
        L('Diorite string course: base of level 4', (X0, BAND_Y + 0.5, Z0 + ET.CHAMFER + 1.5),
          'left'),
        L('Plain stone bricks + cracked + mossy (levels 1-3)',
          (X0, walk_y(2) + 1.5, ZM - 2.5), 'left'),
        L('One 1 x 2 glass-pane window per face per storey',
          (XM + 0.5, walk_y(1) + 2, Z0), 'right'),
        L('Door: chiseled stone surround', (XM + 0.5, walk_y(0) + 1, Z0), 'right'),
        L('Cobblestone base course', (X0, GROUND + 2.5, Z0 + 4.5), 'left'),
        L('Cobblestone plinth (16 x 16)', (CELL - 1, GROUND + 1.5, 2), 'right'),
    ]


def cut_labels(info):
    tx, ty, tz = TABLE
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    return [
        # left column: rooms, floors and the items by the left wall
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
        L('3 armour stands (back wall)', (5.5, g0 + 1.5, 13.5), 'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        # right column
        L('Purple glass blocks, full height', (XM - 1.5, EY + 3, Z1), 'right'),
        L('Enchanting table, 15 bookshelves', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Ladder x 10 z 13, all floors', (LADDER[0] + 0.5, walk_y(2) + 1.5, LADDER[1] + 0.9),
          'right'),
        L('Bookshelves + chests (back wall)', (6.5, g2 + 1.5, Z1 - 1), 'left'),
        L('Lecterns', (8.5, g2 + 0.9, 10.5), 'right'),
        L('Cartography table, desks', (12.5, g2 + 1, 9.5), 'right'),
        L('Potion shelves', (8.5, g1 + 1.3, Z1 - 0.5), 'left'),
        L('Brewing stands on a counter', (12.5, g1 + 1.5, 11.5), 'right'),
        L('Cauldron with water', (11.5, g1 + 0.8, 12.5), 'right'),
        L('Small glass-pane window', (X0 + 0.5, g1 + 2, ZM + 0.5), 'left'),
        L('Weapons rack: fence + item frames', (8.5, g0 + 1.5, Z1 - 0.9), 'right'),
        L('Anvil, grindstone, smithing table', (12.5, g0 + 1, 10.5), 'right'),
    ]


def plan_labels(k):
    g = walk_y(k)
    if k == 0:
        return [L('Door', (XM + 0.5, g, Z0 + 0.5), 'left'),
                L('Barrels', (X0 + 1.5, g + 1, 5.5), 'left'),
                L('Barrels', (X0 + 1.5, g + 1, 10.5), 'left'),
                L('3 armour stands', (5.5, g + 1, 13.5), 'left'),
                L('Weapons rack (item frames)', (8.5, g + 1, Z1 - 0.5), 'right'),
                L('Ladder', (LADDER[0] + 0.5, g + 1, LADDER[1] + 0.5), 'right'),
                L('Chest', (L1_CHEST[0] + 0.5, g + 1, L1_CHEST[1] + 0.5), 'right'),
                L('Smithing table', (12.5, g + 1, 11.5), 'right'),
                L('Grindstone', (12.5, g + 1, 10.5), 'right'),
                L('Anvil', (12.5, g + 1, 9.5), 'right'),
                L('Window (x 3)', (X1 + 0.5, g + 2, ZM + 0.5), 'right')]
    if k == 1:
        return [L('Barrels', (2.5, g + 2, 9.5), 'left'),
                L('Barrel', (3.5, g + 1, 12.5), 'left'),
                L('Nether wart (soul sand)', (5.5, g + 2, 13.5), 'left'),
                L('Potion shelves', (8.5, g + 1, 13.85), 'left'),
                L('Ladder', (LADDER[0] + 0.5, g + 1, LADDER[1] + 0.5), 'right'),
                L('Cauldron (water)', (11.5, g + 1, 12.5), 'right'),
                L('Brewing stand', (12.5, g + 2, 11.5), 'right'),
                L('Brewing stand', (12.5, g + 2, 9.5), 'right'),
                L('Window (x 4)', (X1 + 0.5, g + 2, ZM + 0.5), 'right')]
    if k == 2:
        return [L('Sugar cane + water', (2.5, g + 1, ZM + 0.5), 'left'),
                L('Desk + chair', (3.5, g + 1, 12.5), 'left'),
                L('Bookshelves', (6.5, g + 1, 13.5), 'left'),
                L('Lectern', (6.5, g + 1, 10.5), 'left'),
                L('Chests', (8.5, g + 1, 13.5), 'right'),
                L('Ladder', (LADDER[0] + 0.5, g + 1, LADDER[1] + 0.5), 'right'),
                L('Lectern', (8.5, g + 1, 10.5), 'right'),
                L('Desks + chairs', (12.5, g + 1, 10.5), 'right'),
                L('Cartography table', (12.5, g + 1, 9.5), 'right')]
    tx, ty, tz = TABLE
    return [L('Bookshelves (15)', (tx - 1.5, ty + 2, tz + 0.5), 'left'),
            L('Chests', (X0 + 2.5, ty + 1, tz + 4.5), 'left'),
            L('Entrance gap', (tx + 0.5, ty, tz - 1.5), 'left'),
            L('Enchanting table', (tx + 0.5, ty + 1, tz + 0.5), 'right'),
            L('Lectern', (tx + 0.5, ty + 1, tz + 4.5), 'right'),
            L('Ladder', (LADDER[0] + 0.5, ty + 1, LADDER[1] + 0.5), 'right'),
            L('Purple glass blocks', (X1 + 0.5, ty + 2, ZM + 2.5), 'right')]


# ---------------------------------------------------------------- floor-plan sheet
def floors_sheet(w, path):
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for k in range(len(STOREYS)):
        p = f'{OUT}/_tiles/enchant_h_plan_{k}.png'
        top = walk_y(k) + 1
        render(w, ortho('top'), p, labels=plan_labels(k), scale=PLAN_SCALE,
               clip={'x': (X0, X1), 'z': (Z0, Z1), 'y': (floor_y(k), top)})
        t = Image.open(p).convert('RGB')
        bb = ImageChops.difference(t, Image.new('RGB', t.size, BG)).getbbox()
        tiles.append(t.crop((max(bb[0] - 20, 0), max(bb[1] - 20, 0),
                             min(bb[2] + 20, t.width), min(bb[3] + 20, t.height))))
    th = max(t.height for t in tiles)
    W = 2 * PLAN_MARGIN + sum(t.width for t in tiles) + PLAN_GAP * (len(tiles) - 1)
    H = PLAN_MARGIN + 80 + PLAN_HEAD + th + PLAN_MARGIN
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((PLAN_MARGIN, PLAN_MARGIN), 'Enchanting bell tower, option H: floor plans '
           '(each cut just above its floor; front / door at the bottom)', font=font(44),
           fill=INK)
    x = PLAN_MARGIN
    for k, t in enumerate(tiles):
        y = PLAN_MARGIN + 80
        d.rounded_rectangle((x - 8, y - 8, x + t.width + 8, H - PLAN_MARGIN + 8), 16,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 16, y + 6), STOREYS[k], font=font(34), fill=INK)
        d.text((x + 16, y + 50), f'walk level y {walk_y(k)}, floor y {floor_y(k)}-'
               f'{floor_y(k) + 1}', font=font(26, bold=False), fill=INK)
        im.paste(t, (x, y + PLAN_HEAD))
        x += t.width + PLAN_GAP
    im.save(path)
    print(f'wrote {path}  {W}x{H}')


# ---------------------------------------------------------------- notes
MD_MARKER = '<!-- option H (generated by enchant_tower_h.py) -->'


def md_section(w, info, cg, ch):
    tx, ty, tz = TABLE
    contents = (
        'door in a chiseled-stone surround, 3 armour stands on the back wall (2 iron, '
        '1 chain), weapons rack (2 spruce fences + 4 item frames: sword, axe, shield, bow), '
        'anvil, grindstone, smithing table, chest, 4 barrels, lantern',
        '2 brewing stands on a spruce-slab counter with potions, cauldron with water, '
        'nether wart in a 3-block soul sand planter on the back wall, two potion shelves '
        '(3 spruce slabs each) on the back wall, 4 barrels, lantern',
        'sugar cane planter flush in the floor under the left window (2 sand + 1 water), '
        '6 bookshelves (3 wide, 2 high), 2 chests, 2 lecterns, cartography table, '
        '2 desks of 2 dark oak slabs with spruce-stair chairs and candles, lantern',
        'as G: enchanting table, 15 shelves (asserted), lectern, 2 chests, 5 lanterns')
    st = '\n'.join(
        f'| {STOREYS[k]} | {floor_y(k)}-{floor_y(k) + 1} | {walk_y(k)} | {ct} |'
        for k, ct in enumerate(contents))

    def row(name, key):
        return f"| {name} | {ch[key]} | {cg[key]} | {ch[key] - cg[key]:+d} |"
    return f"""{MD_MARKER}
## Option H: plain stone body, glowing crown (G with levels 1-3 plain)

The user on G (USER): "Limited glass except level 4. Keep 1-3 less accents, like
just the base blocks." They also asked what to put on the first three floors.
Scene: `enchant_tower_h.py` (`enchant_tower.build('H')` delegates to it).
Renders: `enchant_tower_optH_iso.png`, `enchant_tower_optH_cutaway.png`,
`enchant_tower_optH_floors.png`, `enchant_tower_G_vs_H.png`.

H reads as a plain stone tower with a glowing purple crown under the spire.

- **Levels 1-3 (y {GROUND}-{floor_y(ENCH) - 1}): plain castle body.** Stone bricks weathered
  with cracked and mossy (the kit's standard body mix), a cobblestone base
  course (y {GROUND + 2}) and a cobblestone plinth coping (G's was diorite). No diorite
  posts, string courses or quoins, no amethyst, no purple glass (asserted in code).
- **Small windows only:** one 1 x {WIN_H} plain glass-pane window per flat face per
  storey (rows walk + {WIN_ABOVE_WALK} to walk + {WIN_ABOVE_WALK + WIN_H - 1}), none on the chamfers. Level 1 has 3
  (the front face has the door), levels 2 and 3 have 4 each: **{ch['windows']} windows,
  {ch['windows'] * WIN_H} glass panes**.
- **Door:** dark oak, chiseled stone bricks for both jambs and the head (no
  amethyst keystone); the two lanterns by the steps stand on cobblestone walls.
- **Level 4 (y {floor_y(ENCH)}-{TOP}): full treatment, as G.** A polished diorite string
  course at y {BAND_Y} (the transition), the 12 diorite posts from y {POST_Y0} to the top
  course, full-height purple glass blocks in every bay (y {EY}-{CEIL - 1}), the diorite
  top course (y {TOP}).
- **Roof and bell: exactly G** (E's roof by the same code, amethyst caps,
  corbel cornice, spire, lucarnes, finial; bell chamber y {G.CH_Y0}-{G.CH_Y1}, bell at y {G.BELL[1]}).
- **Section unchanged:** floors y 0-1, 6-7, 12-13, 18-19 (2 thick), enchanting
  room walk level y {EY} with 5 rows headroom, ceiling y {CEIL}. Ladder at x {LADDER[0]}, z {LADDER[1]}
  through every floor; the cell in front of it (x {ACCESS[0]}, z {ACCESS[1]}) is kept clear on
  every level (asserted).

### Storeys and rooms (furniture positions are proposals)

| Storey | Floor rows | Walk level | Contents |
|---|---|---|---|
{st}

Enchanting table at x {tx}, y {ty}, z {tz}; `check_enchanting()` counts **{info['shelves']} valid
shelves** (asserted). Potions on the shelves and counter are decoration (in
game: item frames, or skip them; potions cannot be placed). The sugar cane
sits on sand set into the floor beside a water block under the left window; the
nether wart planter is a row of soul sand on the floor.

### Key block counts (whole module, terrain excluded)

| Block | H | G | H - G |
|---|---|---|---|
| Polished diorite (+ stairs, wall) | {ch['diorite']} | {cg['diorite']} | {ch['diorite'] - cg['diorite']:+d} |
| of which outside (walls, cornice) | {ch['dio_ext']} | {cg['dio_ext']} | {ch['dio_ext'] - cg['dio_ext']:+d} |
| of which inside (floor checkerboard) | {ch['dio_int']} | {cg['dio_int']} | {ch['dio_int'] - cg['dio_int']:+d} |
| Purple glass (panes + blocks) | {ch['glass']} ({ch['pane']} + {ch['block']}) | {cg['glass']} ({cg['pane']} + {cg['block']}) | {ch['glass'] - cg['glass']:+d} |
| Plain glass panes (windows) | {ch['c']['glass_pane']} | {cg['c']['glass_pane']} | {ch['c']['glass_pane'] - cg['c']['glass_pane']:+d} |
{row('Amethyst blocks', 'amethyst')}
{row('Stone bricks (+ cracked, mossy)', 'stone')}
{row('Bookshelves', 'bookshelf')}
| **Total blocks** | **{ch['total']:,}** | **{cg['total']:,}** | {ch['total'] - cg['total']:+,d} |

The remaining amethyst is level 4 and the roof only (post caps, finial, the
enchanting-room ring corners and floor inlay). The spire is modelled solid, as in E and G.
"""


# ---------------------------------------------------------------- main
def main():
    w, info = build()
    wg, _ = G.build()
    cg, ch = h_counts(wg), h_counts(w)
    title = 'Enchanting bell tower, option H (plain stone body, glass crown)'
    render(w, CAM, f'{OUT}/enchant_tower_optH_iso.png', labels=iso_labels(info), scale=ISO_SCALE,
           title=f'{title}: levels 1-3 plain, level 4 enchanting room')
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/enchant_tower_optH_cutaway.png', labels=cut_labels(info),
           clip={'z': (ZM, None), 'y': (None, TOP)}, scale=CUT_SCALE,
           title=f'{title}: cutaway (front half removed)')
    floors_sheet(w, f'{OUT}/enchant_tower_optH_floors.png')
    F.pair_sheet(wg, w, cg, ch, key='H', cam=CAM, left='G',
                 title='Enchanting bell tower: option G vs option H (plain lower storeys)',
                 heads=[(ET.OPTIONS['G']['title'],
                         ['Purple glass and diorite posts on every storey',
                          'Lower storeys: 3-row purple glass in every bay',
                          f"Diorite {cg['diorite']}  Purple glass {cg['glass']}  "
                          f"Amethyst {cg['amethyst']}"]),
                        (ET.OPTIONS['H']['title'],
                         ['Plain stone levels 1-3, glass + posts on level 4 only',
                          f"Lower storeys: {ch['windows']} small glass-pane windows",
                          f"Diorite {ch['diorite']}  Purple glass {ch['glass']}  "
                          f"Amethyst {ch['amethyst']}"])])
    F.update_md(md_section(w, info, cg, ch), MD_MARKER, 'H')
    print(f"H: shelves {info['shelves']}, windows {ch['windows']}, diorite {ch['diorite']} "
          f"(ext {ch['dio_ext']}, int {ch['dio_int']}), glass {ch['glass']} ({ch['pane']} + "
          f"{ch['block']}), amethyst {ch['amethyst']}, stone {ch['stone']}, "
          f"total {ch['total']}; G diorite {cg['diorite']} glass {cg['glass']} amethyst "
          f"{cg['amethyst']} stone {cg['stone']} total {cg['total']}")


if __name__ == '__main__':
    main()
