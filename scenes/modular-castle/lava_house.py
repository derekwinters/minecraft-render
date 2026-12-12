"""Modular castle: the lava house (the castle's lava supply), one 16 x 16 cell.

Bedrock Edition infinite lava: a lava SOURCE sits on a solid block, pointed
dripstone hangs from the underside of that block, and an empty cauldron
under the tip slowly fills with lava. The sources are never used up.

The house is two storeys of the 6-row standard (kit.py / catalog.md):
    ground floor (walks at g)       cauldron hall: 18 cauldrons in two 3x3 banks
    upper storey (walks at g + 6)   lava cistern + smelting floor: two 3x3 lava
                                    pools sitting on the dripstone root blocks,
                                    furnace bank against the front wall
Per cauldron column (x, z), y relative to g:
    y 6  lava source          (upper storey, open pool)
    y 5  dripstone block      (root block; the upper slab row)
    y 4  pointed dripstone    base   (in the lower slab row)
    y 3  pointed dripstone    frustum
    y 2  pointed dripstone    tip
    y 1  air
    y 0  cauldron

Builder: lava_house(w, cx0, cz0, g, p) like the kit.py builders (cell
origin, walking level, colourway). Style "lava house": accent A on a 2-row
band at the lava floor (y 4..5) and on the jambs of the upper windows;
accent B on a 1-row eaves course (y 11) and the door jambs.

Design decided with the user's thread; every size is ESTIMATE (proposal)
unless marked USER or AGREED.

    python -m blockrender scenes/modular-castle/lava_house.py

Writes out/lava_house_<view>.png: iso, cut, section, plan_ground,
plan_upper, plans.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                                         # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402

# ---------------------------------------------------------------- plot and shell
CELL = 16                   # USER: modules sit on 16 x 16 cells
YARD = 2                    # AGREED (connections doc): 2-row foundation margin = the yard ring
BLD_X0, BLD_X1 = 2, 13      # ESTIMATE (decided): building 12 x 12, 1-thick walls
BLD_Z0, BLD_Z1 = 2, 13
IN_X0, IN_X1 = BLD_X0 + 1, BLD_X1 - 1      # interior 3..12
IN_Z0, IN_Z1 = BLD_Z0 + 1, BLD_Z1 - 1
STOREYS = 2                 # ESTIMATE (decided): ground + upper
WALL_TOP = K.STOREY * STOREYS - 1          # AGREED standard: walls y 0..11
UPPER = K.STOREY            # AGREED standard: upper storey walks at y 6, slab y 4..5
ROOF_DECK = (WALL_TOP - 1, WALL_TOP)       # 2-thick roof deck y 10..11 (USER: floors 2 thick)
ROOF_Y = WALL_TOP + 1       # hipped slate roof from y 12, as the gatehouse
ROOF_OVERHANG = 0           # ESTIMATE: flush, as the gatehouse (keeps the eaves course visible)

# ---------------------------------------------------------------- lava columns
BANKS = [(3, 5), (10, 12)]  # ESTIMATE (decided): x ranges of the west and east banks
BANK_Z = (6, 8)             # ESTIMATE (decided): z range of both banks (3x3 each)
AISLE = (6, 9)              # central aisle, door to back
CAULDRON_Y = 0              # cauldron on the ground floor
DRIP_Y = (2, 4)             # pointed dripstone, tip y 2 .. base y 4 (3 long)
ROOT_Y = 5                  # dripstone block (upper slab row)
LAVA_Y = 6                  # lava source, upper storey
FILLED = {(3, 6), (4, 7), (5, 8), (3, 8), (10, 6), (11, 7), (12, 6), (12, 8), (10, 8)}
# ^ ESTIMATE: which cauldrons are drawn already full (they fill at random)

# ---------------------------------------------------------------- door and windows
DOOR_X = (7, 8)             # AGREED (seam/door rule): front door at local 7..8 ...
DOOR_H = 3                  # ... 3 high (iron door 2 + iron-bar transom)
DOOR_LINTEL = DOOR_H        # chiseled lintel at y 3
GROUND_WIN_Z = (4, 10)      # ESTIMATE: ground windows in both side walls
GROUND_WIN_Y = (1, 2)       # AGREED: floor + 1, floor + 2
UP_WIN_Y = (UPPER + 1, UPPER + 2)          # AGREED: y 7..8, lintel y 9
UP_WIN_FB = (7, 8)          # ESTIMATE: front and back upper windows, x 7..8
UP_WIN_SIDE = BANK_Z        # ESTIMATE: side upper windows z 6..8, right over the pools

# ---------------------------------------------------------------- inside
STAIR_Z = IN_Z1             # ESTIMATE: 1-wide straight stair along the back wall
STAIR_X0 = 4                # first tread; 6 rises climbing +x, arrive at x 10
STAIR_RISES = K.STOREY      # 6 rises from y 0 to y 6
FURNACES = (3, 6)           # ESTIMATE: furnaces x 3..6 against the front wall (upper)
BLASTS = (9, 12)            # ESTIMATE: blast furnaces x 9..12
LANTERNS_GROUND = [(7, 3, 4), (8, 3, 10)]  # hanging under the slab
LANTERNS_UPPER = [(7, 9, 4), (8, 9, 10)]   # hanging under the roof deck
VENT = ((7, 8), 11)         # ESTIMATE: heat vent 2 x 1 at x 7..8, z 11 (back)
VENT_TOP = 18               # ESTIMATE: stack body to y 18, slab cap y 19

# dripstone "tons of it": bench / wainscot cells (x, z) inside the ground-floor walls
BENCH_H = 2                 # ESTIMATE: y 0..1
BENCH = ([(x, 3) for x in (3, 4, 5, 10, 11, 12)] +
         [(3, z) for z in (4, 5, 9, 10, 11, 12)] +
         [(12, z) for z in (4, 5, 9, 10, 11, 12)] +
         [(x, 12) for x in (10, 11)])
STALAG_IN = [((3, 3), 2, 2), ((12, 3), 2, 2), ((3, 12), 2, 1), ((12, 12), 2, 2),
             ((3, 12), UPPER, 2), ((4, 12), UPPER, 1), ((12, 12), UPPER, 2),
             ((12, 11), UPPER, 1)]          # ((x, z), y of the foot, height)
STALAG_YARD = [((0, 0), 2), ((1, 0), 1), ((0, 1), 1),
               ((15, 0), 1), ((14, 0), 2), ((15, 1), 1), ((14, 1), 1),
               ((0, 15), 2), ((0, 14), 1), ((1, 15), 1),
               ((15, 15), 1), ((14, 15), 2), ((15, 14), 2)]
LANTERN_POSTS = [(6, 1), (9, 1), (1, 7), (14, 7)]   # stone-brick-wall posts, 2 high
PATH_X = DOOR_X             # cobblestone path from the plot edge to the door

FLAMMABLE = ('planks', 'log', 'wool', 'hay', 'fence', 'leaves', 'barrel', 'banner',
             'oak', 'spruce', 'wheat', 'sunflower', 'campfire')
FIRE_RANGE = 3              # no flammable block within this many blocks of lava

# ---------------------------------------------------------------- render
G = 0                       # scene placement only: walking level
CX0, CZ0 = 0, 0             # scene placement only: cell origin
OUT = 'out/lava_house'
STYLE = Style(label_size=22)
PLAN_SCALE = 90             # px per block on both plans
SECTION_SCALE = 72          # px per block on the section (more than one label per row)
CUT_PITCH = 26              # cutaway camera pitch (degrees)


# ================================================================ builder
def lava_house(w, cx0, cz0, g, p):
    """Lava house on the cell at (cx0, cz0), ground floor walking at g,
    colourway p (kit.PALETTES). Returns an info dict of key points."""
    a, b = p['a'], p['b']

    def P(x, y, z):
        return (cx0 + x, g + y, cz0 + z)

    def put(x, y, z, name, **kw):
        w.put(*P(x, y, z), name, **kw)

    def fill(x0, y0, z0, x1, y1, z1, name, **kw):
        w.fill(*P(x0, y0, z0), *P(x1, y1, z1), name, **kw)

    # ---- yard ring and ground
    fill(0, -3, 0, CELL - 1, -3, CELL - 1, 'dirt')
    fill(0, -2, 0, CELL - 1, -2, CELL - 1, 'dirt')
    fill(0, -1, 0, CELL - 1, -1, CELL - 1, 'gravel')
    for z in range(0, BLD_Z0):
        for x in PATH_X:
            put(x, -1, z, K.BASE)
    # ---- shell: walls y 0..11, cobble footing, 2-thick slabs
    w.hollow(*P(BLD_X0, 0, BLD_Z0), *P(BLD_X1, WALL_TOP, BLD_Z1), K.BODY)
    w.clear(*P(IN_X0, 0, IN_Z0), *P(IN_X1, WALL_TOP, IN_Z1))
    for x, z in K.perimeter(BLD_X0, BLD_X1, BLD_Z0, BLD_Z1):
        fill(x, -2, z, x, -1, z, K.BASE)
    fill(IN_X0, -2, IN_Z0, IN_X1, -2, IN_Z1, K.BASE)               # ground slab
    fill(IN_X0, -1, IN_Z0, IN_X1, -1, IN_Z1, K.BODY)
    fill(IN_X0, UPPER - 2, IN_Z0, IN_X1, UPPER - 2, IN_Z1, K.BODY)  # upper slab, lower row
    fill(IN_X0, UPPER - 1, IN_Z0, IN_X1, UPPER - 1, IN_Z1, 'dripstone_block')  # floor finish
    for y in ROOF_DECK:
        fill(IN_X0, y, IN_Z0, IN_X1, y, IN_Z1, K.BODY)
    # ---- accents (style "lava house") and base course
    K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g, K.BASE)
    for y in (UPPER - 2, UPPER - 1):                   # A: 2-row band at the lava floor
        K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g + y, a['full'])
    K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g + WALL_TOP,
           b['full'])                                  # B: eaves course
    # ---- lava columns: cauldron, gap, 3 pointed dripstone, root block, source
    columns = []
    for bx0, bx1 in BANKS:
        for x in range(bx0, bx1 + 1):
            for z in range(BANK_Z[0], BANK_Z[1] + 1):
                put(x, CAULDRON_Y, z, 'lava_cauldron' if (x, z) in FILLED else 'cauldron')
                for y in range(DRIP_Y[0], DRIP_Y[1] + 1):
                    put(x, y, z, 'pointed_dripstone', direction='down')
                put(x, ROOT_Y, z, 'dripstone_block')
                put(x, LAVA_Y, z, 'lava')
                columns.append((x, z))
    # ---- pool railings (stone-brick wall) on the inner sides of each pool
    rails = []
    for (bx0, bx1), rx in zip(BANKS, (BANKS[0][1] + 1, BANKS[1][0] - 1)):
        lo, hi = min(bx0, rx), max(bx1, rx)
        for z in range(BANK_Z[0] - 1, BANK_Z[1] + 2):
            rails.append((rx, z))
        for x in range(lo, hi + 1):
            rails += [(x, BANK_Z[0] - 1), (x, BANK_Z[1] + 1)]
    for x, z in set(rails):
        put(x, UPPER, z, K.TRIM_WALL)
    # ---- dripstone bench / wainscot, low under the ground windows
    for x, z in BENCH:
        h = BENCH_H
        if (x in (IN_X0, IN_X1) and z in GROUND_WIN_Z):
            h = 1
        fill(x, 0, z, x, h - 1, z, 'dripstone_block')
    for (x, z), y0, h in STALAG_IN:
        for k in range(h):
            put(x, y0 + k, z, 'pointed_dripstone', direction='up')
    # ---- stair along the back wall: 6 rises, x 4..9 at z 12, arriving at x 10
    sz = STAIR_Z
    for k in range(STAIR_RISES):
        x = STAIR_X0 + k
        if k:
            fill(x, 0, sz, x, k - 1, sz, K.BODY)
        put(x, k, sz, K.TRIM_STAIRS, facing='+x')
        for y in (k + 1, k + 2):                       # headroom: 2 clear over each tread
            bl = w.get(*P(x, y, sz))
            if bl is not None and y in (UPPER - 2, UPPER - 1):
                w.remove(*P(x, y, sz))
    for x in range(STAIR_X0, STAIR_X0 + STAIR_RISES):  # 2-thick or open, never a shelf
        have = [y for y in (UPPER - 2, UPPER - 1) if w.get(*P(x, y, sz)) is not None]
        if len(have) == 1 and w.get(*P(x, have[0], sz)).name != K.TRIM_STAIRS:
            w.remove(*P(x, have[0], sz))
    hole = [x for x in range(STAIR_X0, STAIR_X0 + STAIR_RISES)
            if w.get(*P(x, UPPER - 1, sz)) is None]
    hx0, hx1 = min(hole), max(hole)
    for x in range(hx0 - 1, hx1 + 1):                  # upper-side railing
        put(x, UPPER, sz - 1, K.TRIM_WALL)
    put(hx0 - 1, UPPER, sz, K.TRIM_WALL)
    # ---- furnace bank against the front wall, upper storey
    for x in range(FURNACES[0], FURNACES[1] + 1):
        put(x, UPPER, IN_Z0, 'furnace', facing='+z')
    for x in range(BLASTS[0], BLASTS[1] + 1):
        put(x, UPPER, IN_Z0, 'blast_furnace', facing='+z')
    for x, y, z in LANTERNS_GROUND + LANTERNS_UPPER:
        put(x, y, z, 'lantern', hanging=True)
    # ---- front door: iron door, iron-bar transom, chiseled lintel, B jambs
    zf = BLD_Z0
    for y in range(0, DOOR_H):
        put(DOOR_X[0] - 1, y, zf, b['full'])
        put(DOOR_X[1] + 1, y, zf, b['full'])
    for x in DOOR_X:
        w.remove(*P(x, 0, zf)); w.remove(*P(x, 1, zf))
        put(x, DOOR_H - 1, zf, K.BARS)
        put(x, DOOR_LINTEL, zf, K.FEATURE)
    w.door(*P(DOOR_X[0], 0, zf), 'iron_door', facing='-z', hinge='left')
    w.door(*P(DOOR_X[1], 0, zf), 'iron_door', facing='-z', hinge='right')
    # ---- windows: iron bars everywhere (lava glow shows through)
    for xs in (BLD_X0, BLD_X1):
        for z in GROUND_WIN_Z:
            for y in GROUND_WIN_Y:
                put(xs, y, z, K.BARS, axis='z')
        for z in range(UP_WIN_SIDE[0], UP_WIN_SIDE[1] + 1):
            for y in UP_WIN_Y:
                put(xs, y, z, K.BARS, axis='z')
            put(xs, UP_WIN_Y[1] + 1, z, K.FEATURE)
        for y in UP_WIN_Y:                               # A: jambs
            put(xs, y, UP_WIN_SIDE[0] - 1, a['full'])
            put(xs, y, UP_WIN_SIDE[1] + 1, a['full'])
    for zs in (BLD_Z0, BLD_Z1):
        for x in range(UP_WIN_FB[0], UP_WIN_FB[1] + 1):
            for y in UP_WIN_Y:
                put(x, y, zs, K.BARS)
            put(x, UP_WIN_Y[1] + 1, zs, K.FEATURE)
        for y in UP_WIN_Y:
            put(UP_WIN_FB[0] - 1, y, zs, a['full'])
            put(UP_WIN_FB[1] + 1, y, zs, a['full'])
    # ---- hipped slate roof and the heat vent at the back
    S_roof_top = _hipped(w, P, BLD_X0, BLD_X1, BLD_Z0, BLD_Z1, ROOF_Y, ROOF_OVERHANG)
    (vx0, vx1), vz = VENT
    for x in (vx0, vx1):
        for y in ROOF_DECK:
            w.remove(*P(x, y, vz))
        put(x, ROOF_DECK[0], vz, K.BARS)                 # ceiling grate over the vent
        fill(x, ROOF_DECK[1], vz, x, VENT_TOP - 1, vz, K.BODY)
        w.remove(*P(x, ROOF_DECK[1], vz))
        put(x, VENT_TOP + 1, vz, K.TRIM_SLAB)
    # ---- yard: stalagmite clusters on dripstone patches, lantern posts
    for (x, z), h in STALAG_YARD:
        put(x, -1, z, 'dripstone_block')
        for k in range(h):
            put(x, k, z, 'pointed_dripstone', direction='up')
    for x, z in LANTERN_POSTS:
        fill(x, 0, z, x, 1, z, K.TRIM_WALL)
        put(x, 2, z, 'lantern')
    K.weather(w)
    return dict(P=P, columns=columns, rails=rails, hole=(hx0, hx1), roof_top=S_roof_top,
                stair=[(STAIR_X0 + k, k, sz) for k in range(STAIR_RISES)])


def _hipped(w, P, x0, x1, z0, z1, y, over):
    """Hipped (here square: pyramid) slate roof, as the gatehouse's."""
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    yy = y
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    w.put(*P(x, yy, z), K.SLATE)
            break
        for x in range(x0, x1 + 1):
            w.put(*P(x, yy, z0), K.ROOF, facing='+z')
            w.put(*P(x, yy, z1), K.ROOF, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(*P(x0, yy, z), K.ROOF, facing='+x')
            w.put(*P(x1, yy, z), K.ROOF, facing='-x')
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        yy += 1
    return yy


# ================================================================ checks
def check(w, info):
    """Mechanics and fire-safety checks; returns report lines."""
    P = info['P']
    out = []
    for x, z in info['columns']:
        stack = [w.get(*P(x, y, z)) for y in range(CAULDRON_Y, LAVA_Y + 1)]
        names = [s.name if s else None for s in stack]
        ok = (names[0] in ('cauldron', 'lava_cauldron') and names[1] is None and
              names[2:5] == ['pointed_dripstone'] * 3 and names[5] == 'dripstone_block'
              and names[6] == 'lava')
        if not ok:
            out.append(f'BAD column {(x, z)}: {names}')
    lava = [p for p, bl in w.items() if bl.name in ('lava', 'lava_cauldron')]
    bad = []
    for p, bl in w.items():
        if any(f in bl.name for f in FLAMMABLE):
            if any(max(abs(p[i] - q[i]) for i in range(3)) <= FIRE_RANGE for q in lava):
                bad.append((p, bl.name))
    out.append(f'columns ok: {len(info["columns"])}; flammable within {FIRE_RANGE} of lava: '
               f'{len(bad)} {bad[:5]}')
    anyflam = sorted({bl.name for _, bl in w.items() if any(f in bl.name for f in FLAMMABLE)})
    out.append(f'flammable blocks anywhere: {anyflam or "none"}')
    return out


def counts(w):
    c = Counter()
    for (x, y, z), bl in w.items():
        if bl.name.endswith('_door') and bl.get('half') == 'upper':
            continue
        c[bl.name] += 1
    return c


# ================================================================ views
def build():
    w = World()
    info = lava_house(w, CX0, CZ0, G, K.PALETTES['light'])
    return w, info


def view_iso(w, info):
    P = info['P']
    labels = [
        L('Iron door, iron-bar transom, chiseled lintel', P(8, 1.2, BLD_Z0), 'right'),
        L('Door jambs (deepslate bricks)', P(9.5, 2.5, BLD_Z0), 'right'),
        L('Lanterns on stone-brick-wall posts', P(9.5, 2.3, 1.5), 'right'),
        L('Diorite band at the lava floor, y 4..5', P(BLD_X0, 4.5, 4.5), 'left'),
        L('Upper windows: iron bars, diorite jambs', P(BLD_X0, 7.5, 7.5), 'left'),
        L('Ground windows: iron bars', P(BLD_X0, 1.5, 4.5), 'left'),
        L('Deepslate-brick eaves course, y 11', P(11.5, 11.5, BLD_Z0), 'right'),
        L('Hipped deepslate-tile roof', P(10.5, 14.5, 4), 'right'),
        L('Heat vent stack over a ceiling grate', P(8, VENT_TOP - 1, VENT[1]), 'right'),
        L('Yard stalagmites on dripstone', P(0.5, 1.2, 0.5), 'left'),
        L('Cobblestone base course', P(BLD_X0, 0.5, 11.5), 'left'),
        L('Gravel yard: nothing flammable', P(14.5, 0, 3.5), 'right'),
    ]
    render(w, iso('front-left'), f'{OUT}_iso.png', labels=labels, style=STYLE,
           title='Lava house (castle lava supply): exterior, 16 x 16 cell, colourway light',
           note='Building 12 x 12 in a 2-row yard ring; 2 storeys of the 6-row standard. '
                'No wood or other flammable block anywhere on the plot.')


def view_cut(w, info):
    P = info['P']
    clip = {'x': (BLD_X0 + 1, None), 'z': (None, BLD_Z1 - 1), 'y': (None, UPPER + 3)}
    labels = [
        L('Lava source pool, 3x3 (upper storey, y 6)', P(IN_X0, 6.5, 7.5), 'right'),
        L('Dripstone root block (y 5)', P(IN_X0, 5.5, 8.5), 'right'),
        L('Pointed dripstone, 3 long (y 2..4)', P(IN_X0 + .5, 3.2, 8.5), 'right'),
        L('Cauldron (y 0), fills with lava', P(IN_X0 + .5, 0.8, 6.5), 'right'),
        L('Furnace bank (lava buckets = fuel)', P(5, 6.6, IN_Z0 + 1), 'right'),
        L('Blast furnaces', P(10.5, 6.6, IN_Z0 + 1), 'right'),
        L('Railing round each pool (stone-brick wall)', P(6.5, 6.8, 9.5), 'left'),
        L('Stair opening + railing', P(7.5, 6.8, STAIR_Z - .5), 'left'),
        L('Stair, 6 rises, along the back wall', P(6.5, 2.5, STAIR_Z + 1), 'left'),
        L('2-block slab: stone bricks + dripstone floor', P(IN_X0, 4.5, 10.5), 'left'),
        L('Dripstone bench (wainscot)', P(IN_X0, 1, 10.5), 'left'),
        L('Stalagmites', P(IN_X0 + .5, 7, STAIR_Z + .5), 'left'),
    ]
    render(w, iso('back-left', pitch=CUT_PITCH), f'{OUT}_cut.png', clip=clip, labels=labels,
           style=STYLE,
           title='Lava house: cutaway from the back-left (west and back walls and roof removed)',
           note='Per column: lava source y 6 / dripstone block y 5 / pointed dripstone y 4..2 / '
                'air y 1 / cauldron y 0.  18 columns in two 3x3 banks.')


def view_section(w, info):
    P = info['P']
    zc = BANK_Z[0] + 1
    x = BANKS[1][0] + 1
    labels = [
        L('Roof deck, y 10..11', P(5.5, 10.5, zc), 'left'),
        L('Upper window, iron bars (back wall)', P(8, 8, zc), 'left'),
        L('Lava source (y 6)', P(x + .5, 6.5, zc), 'right'),
        L('Railing round each pool', P(6.5, 6.6, zc), 'left'),
        L('Dripstone block, the root (y 5)', P(x + .5, 5.5, zc), 'right'),
        L('Upper floor: 2-block slab, y 4..5', P(7.5, 4.5, zc), 'left'),
        L('Diorite band y 4..5', P(BLD_X0 + .5, 5.5, zc), 'left'),
        L('Pointed dripstone base (y 4, in the slab row)', P(x + .5, 4.5, zc), 'right'),
        L('Pointed dripstone frustum (y 3)', P(x + .5, 3.5, zc), 'right'),
        L('Pointed dripstone tip (y 2)', P(x + .5, 2.3, zc), 'right'),
        L('Air gap (y 1)', P(x + .5, 1.5, zc), 'right'),
        L('Cauldron (y 0)', P(x + .5, 0.6, zc), 'right'),
        L('Same column, west bank', P(4.5, 3.2, zc), 'left'),
        L('Ground slab, y -2..-1', P(7.5, -1, zc), 'left'),
    ]
    render(w, ortho('front'), f'{OUT}_section.png', clip={'z': (zc, None)}, ruler=True,
           grid=True, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Lava house: section at z = {zc} through both cauldron banks, looking back')


GROUND_LABELS = [   # (text, (x, y, z), side)
    ('Iron door (front, x 7..8)', (7.5, 1, 2.5), 'right'),
    ('West cauldron bank, 9 cauldrons', (4.5, 1, 7.5), 'left'),
    ('East cauldron bank, 9 cauldrons', (11.5, 1, 7.5), 'right'),
    ('Central aisle, 4 wide', (7.5, 0, 9.5), 'right'),
    ('Dripstone bench (wainscot)', (3.5, 2, 4.5), 'left'),
    ('Bench corner (stalagmites on top)', (12.5, 2, 3.5), 'right'),
    ('Stair up, 6 rises', (4.5, 1, 12.5), 'left'),
    ('Ground window, iron bars', (2.5, 2, 10.5), 'left'),
    ('Cobblestone path', (7.5, 0, 0.5), 'right'),
    ('Lantern post', (6.5, 2, 1.5), 'left'),
    ('Yard stalagmites', (0.5, 1, 0.5), 'left'),
    ('Gravel yard ring, 2 wide', (14.5, 0, 10.5), 'right'),
]
UPPER_LABELS = [
    ('West lava pool, 9 sources', (4.5, 7, 7.5), 'left'),
    ('East lava pool, 9 sources', (11.5, 7, 7.5), 'right'),
    ('Railing (stone-brick wall)', (6.5, 7, 9.5), 'left'),
    ('Walkway, 2 wide', (8.2, 6, 5.5), 'right'),
    ('Furnaces (4)', (4.5, 7, 3.5), 'left'),
    ('Blast furnaces (4)', (10.5, 7, 3.5), 'right'),
    ('Stair opening (railed), treads below', (6.5, 5, 12.5), 'left'),
    ('Stair arrives', (10.5, 6, 12.5), 'right'),
    ('Back passage', (5.5, 6, 10.5), 'left'),
    ('Upper window, iron bars', (7.5, 8, 2.5), 'right'),
    ('Dripstone floor', (11.5, 6, 10.5), 'right'),
    ('Stalagmites', (12.5, 7, 11.5), 'right'),
]


def plans(w, info):
    P = info['P']
    paths = []
    for name, F, cut, crop, labs, cap in (
            ('ground', 0, 1, (0, CELL - 1), GROUND_LABELS,
             'Ground floor: cauldron hall (walks at g)'),
            ('upper', UPPER, 1, (BLD_X0, BLD_X1), UPPER_LABELS,
             'Upper storey: lava cistern + smelting (walks at g + 6)')):
        lo, hi = crop
        clip = {'x': (CX0 + lo, CX0 + hi), 'z': (CZ0 + lo, CZ0 + hi),
                'y': (G - 2 if F else G + F - 2, G + F + cut)}   # upper: treads show in the opening
        labels = [L(t, P(*pt), s) for t, pt, s in labs]
        p = f'{OUT}_plan_{name}.png'
        render(w, ortho('top'), p, clip=clip, ruler=True, grid=True, labels=labels,
               style=STYLE, scale=PLAN_SCALE,
               title=f'Plan: {cap}, cut at floor +{cut}; front at the bottom')
        paths.append((p, cap))
    return paths


def sheet(paths, panel_h=1500, gap=30):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    f = panel_h / max(im.height for im in ims)
    ims = [im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS) for im in ims]
    W = sum(im.width for im in ims) + gap * (len(ims) + 1)
    H = max(im.height for im in ims) + 2 * gap + 70
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Lava house: floor plans (1 square = 1 block, front at the bottom)',
           font=font(40), fill=INK)
    x = gap
    for im in ims:
        out.paste(im, (x, gap + 70))
        x += im.width + gap
    p = f'{OUT}_plans.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def main():
    w, info = build()
    print('\n'.join(check(w, info)))
    c = counts(w)
    for k in sorted(c):
        print(f'  {k:32s} {c[k]}')
    view_iso(w, info)
    view_cut(w, info)
    view_section(w, info)
    sheet(plans(w, info))


if __name__ == '__main__':
    main()
