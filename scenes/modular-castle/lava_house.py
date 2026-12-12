"""Modular castle: the lava house (the castle's lava supply), one 16 x 16 cell.

Bedrock Edition infinite lava: a lava SOURCE sits on a solid block, pointed
dripstone hangs from the underside of that block, and an empty cauldron
under the tip slowly fills with lava. The sources are never used up.

The house is two storeys of the 6-row standard (kit.py / catalog.md):
    ground floor (walks at g)       cauldron hall: 36 cauldrons in two 2-wide
                                    rows running front to back (x 4..5, x 10..11)
    upper storey (walks at g + 6)   lava cistern: two 2 x 9 lava pools on the
                                    dripstone root blocks, railed walkway between
Per cauldron column (x, z), y relative to g:
    y 6     lava source          (upper storey, open pool)
    y 5     dripstone block      (root block; the upper slab row)
    y 4     pointed dripstone    ONE, hanging, in the lower slab row (it is the tip)
    y 1..3  air
    y 0     cauldron

Furnaces and blast furnaces are NOT in this module: they live by the storage
vault (USER).

Builder: lava_house(w, cx0, cz0, g, p) like the kit.py builders (cell
origin, walking level, colourway). Style "lava house": accent A on a 2-row
band at the lava floor (y 4..5) and on the jambs of the upper windows;
accent B on a 1-row eaves course (y 11) and the door jambs.

Design decided with the user's thread; every size is ESTIMATE (proposal)
unless marked USER or AGREED.

    python -m blockrender scenes/modular-castle/lava_house.py

Writes out/lava_house_<view>.png: iso, cut, section, long, plan_ground,
plan_upper, plans.
"""
import os
import sys
from collections import Counter, deque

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
ROWS = [(4, 5), (10, 11)]   # USER: two 2-wide cauldron rows, west x 4..5 and east x 10..11 ...
ROW_Z = (3, 11)             # USER: ... running front to back, z 3..11 (9 long; 2 x 9 = 18 columns per row,
                            #   36 in all: the geometry wins over the "18" in the request)
AISLE_W = (3, 3)            # USER: west aisle along the west wall
AISLE_C = (6, 9)            # USER: central aisle, 4 wide, from the door at x 7..8
AISLE_E = (12, 12)          # USER: east aisle along the east wall
BACK_Z = IN_Z1              # USER: back zone z 12 (here the ground-floor cross corridor)
CAULDRON_Y = 0              # USER: cauldron on the ground floor
DRIP_Y = 4                  # USER: ONE pointed dripstone, hanging, in the lower slab row
ROOT_Y = 5                  # USER: dripstone block (upper slab row)
LAVA_Y = 6                  # USER: lava source, upper storey
DRIP_REACH = 10             # Bedrock rule: cauldron at most 10 blocks below the tip
FILLED = {(x, z) for x in (4, 5, 10, 11) for z in range(3, 12) if (2 * x + 3 * z) % 4 < 2}
# ^ ESTIMATE: which cauldrons are drawn already full (they fill at random)

# ---------------------------------------------------------------- door and windows
DOOR_X = (7, 8)             # AGREED (seam/door rule): front door at local 7..8 ...
DOOR_H = 3                  # ... 3 high (iron door 2 + iron-bar transom)
DOOR_LINTEL = DOOR_H        # chiseled lintel at y 3
GROUND_WIN_Z = (4, 10)      # ESTIMATE: ground windows in both side walls (over the outer aisles)
GROUND_WIN_Y = (1, 2)       # AGREED: floor + 1, floor + 2
UP_WIN_Y = (UPPER + 1, UPPER + 2)          # AGREED: y 7..8, lintel y 9
UP_WIN_FB = (7, 8)          # ESTIMATE: front and back upper windows, x 7..8 (over the walkway)
UP_WIN_SIDE = [(4, 5), (9, 10)]  # ESTIMATE: two 2-wide side windows per side wall, over the pools

# ---------------------------------------------------------------- inside
STAIR_X = 8                 # ESTIMATE: 1-wide straight stair in the central aisle, east half
STAIR_Z0 = 6                # first tread z 6; 6 rises climbing +z (back), top tread z 11 ...
STAIR_RISES = K.STOREY      # ... 6 rises from y 0 to y 6, arriving on the back landing z 12
LANDING_X = (7, 8)          # ESTIMATE: back landing, upper storey, x 7..8 at z 12
STAIR_CORE = 'dripstone_block'   # ESTIMATE: solid core under the treads (dripstone lining)
LANTERNS_GROUND = [(7, 3, 4), (7, 3, 10)]  # hanging under the slab, over the west half of the aisle
LANTERNS_UPPER = [(7, 9, 4), (7, 9, 11)]   # hanging under the roof deck, over the walkway
VENT = ((7, 8), 11)         # ESTIMATE: heat vent 2 x 1 at x 7..8, z 11 (back)
VENT_TOP = 18               # ESTIMATE: stack body to y 18, slab cap y 19

# upper storey: stone-brick-wall railings on y 6 (USER), corner posts of dripstone
CORNER_POSTS = [(IN_X0, IN_Z0), (IN_X1, IN_Z0), (IN_X0, IN_Z1), (IN_X1, IN_Z1)]
CORNER_STALAG_H = 2         # ESTIMATE: 2-high stalagmite on each corner post (free corners)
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
SECTION_SCALE = 72          # px per block on the sections (more than one label per row)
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
    # ---- lava columns: cauldron, air, ONE pointed dripstone, root block, source
    columns = []
    for rx0, rx1 in ROWS:
        for x in range(rx0, rx1 + 1):
            for z in range(ROW_Z[0], ROW_Z[1] + 1):
                put(x, CAULDRON_Y, z, 'lava_cauldron' if (x, z) in FILLED else 'cauldron')
                put(x, DRIP_Y, z, 'pointed_dripstone', direction='down')
                put(x, ROOT_Y, z, 'dripstone_block')
                put(x, LAVA_Y, z, 'lava')
                columns.append((x, z))
    # ---- stair in the central aisle: 1 wide at x 8, 6 rises climbing to the back
    stair = []
    for k in range(STAIR_RISES):
        z = STAIR_Z0 + k
        if k:
            fill(STAIR_X, 0, z, STAIR_X, k - 1, z, STAIR_CORE)
        put(STAIR_X, k, z, K.TRIM_STAIRS, facing='+z')
        stair.append((STAIR_X, k, z))
        for y in (k + 1, k + 2):                       # headroom: 2 clear over each tread
            if y in (UPPER - 2, UPPER - 1) and w.get(*P(STAIR_X, y, z)) is not None:
                w.remove(*P(STAIR_X, y, z))
    for k in range(STAIR_RISES):                       # 2-thick or open, never a shelf
        z = STAIR_Z0 + k
        have = [y for y in (UPPER - 2, UPPER - 1) if w.get(*P(STAIR_X, y, z)) is not None]
        if len(have) == 1 and w.get(*P(STAIR_X, have[0], z)).name != K.TRIM_STAIRS:
            w.remove(*P(STAIR_X, have[0], z))
    hole = [STAIR_Z0 + k for k in range(STAIR_RISES)
            if w.get(*P(STAIR_X, UPPER - 1, STAIR_Z0 + k)) is None]
    # ---- upper-storey railings (stone-brick wall, y 6) and dripstone corner posts
    rails = set()
    for x in (AISLE_C[0], AISLE_C[1], IN_X0, IN_X1):   # inner sides + outer strips
        for z in range(ROW_Z[0], ROW_Z[1] + 1):
            rails.add((x, z))
    for x in list(range(IN_X0, AISLE_C[0] + 1)) + list(range(AISLE_C[1], IN_X1 + 1)):
        rails.add((x, BACK_Z))                         # back ends of the pools
    for z in hole:                                     # stairwell side, where headroom allows
        k = z - STAIR_Z0
        if k + 2 < UPPER:
            rails.add((STAIR_X, z))
    rails -= set(CORNER_POSTS)
    for x, z in rails:
        put(x, UPPER, z, K.TRIM_WALL)
    for x, z in CORNER_POSTS:
        put(x, UPPER, z, 'dripstone_block')
        for k in range(CORNER_STALAG_H):
            put(x, UPPER + 1 + k, z, 'pointed_dripstone', direction='up')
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
        for wz0, wz1 in UP_WIN_SIDE:
            for z in range(wz0, wz1 + 1):
                for y in UP_WIN_Y:
                    put(xs, y, z, K.BARS, axis='z')
                put(xs, UP_WIN_Y[1] + 1, z, K.FEATURE)
            for y in UP_WIN_Y:                           # A: jambs
                put(xs, y, wz0 - 1, a['full'])
                put(xs, y, wz1 + 1, a['full'])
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
    return dict(P=P, columns=columns, rails=sorted(rails), hole=(min(hole), max(hole)),
                roof_top=S_roof_top, stair=stair)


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
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def check(w, info):
    """Mechanics, access and fire-safety checks; returns report lines."""
    P = info['P']
    out = []

    def name(x, y, z):
        bl = w.get(*P(x, y, z))
        return bl.name if bl else None

    # 1. column stack: lava above the root, one hanging dripstone, cauldron within reach
    bad = []
    for x, z in info['columns']:
        drips = [y for y in range(CAULDRON_Y + 1, ROOT_Y) if name(x, y, z) == 'pointed_dripstone']
        air = [y for y in range(CAULDRON_Y + 1, DRIP_Y) if name(x, y, z) is None]
        ok = (name(x, LAVA_Y, z) == 'lava' and LAVA_Y == ROOT_Y + 1 and
              name(x, ROOT_Y, z) == 'dripstone_block' and drips == [DRIP_Y] and
              DRIP_Y == ROOT_Y - 1 and len(air) == DRIP_Y - CAULDRON_Y - 1 and
              name(x, CAULDRON_Y, z) in ('cauldron', 'lava_cauldron') and
              1 <= DRIP_Y - CAULDRON_Y <= DRIP_REACH)
        if not ok:
            bad.append((x, z))
    out.append(f'columns: {len(info["columns"])}, bad {bad}; one pointed dripstone each, '
               f'tip y {DRIP_Y} -> cauldron y {CAULDRON_Y}: {DRIP_Y - CAULDRON_Y} blocks '
               f'(limit {DRIP_REACH})')
    # 2. every lava source walled in (no air beside or below it)
    leaks = [(x, z) for x, z in info['columns']
             if name(x, LAVA_Y - 1, z) is None or
             any(name(x + dx, LAVA_Y, z + dz) is None for dx, dz in NB4)]
    out.append(f'lava sources with an open side or bottom: {len(leaks)} {leaks[:5]}')
    # 3. every cauldron touches a ground-floor aisle cell; aisle cells all reachable from the door
    def walk0(x, z):
        return (IN_X0 <= x <= IN_X1 and IN_Z0 <= z <= IN_Z1 and name(x, 0, z) is None
                and name(x, 1, z) is None)
    seen, todo = set(), deque([(DOOR_X[0], IN_Z0)])
    while todo:
        c = todo.popleft()
        if c in seen or not walk0(*c):
            continue
        seen.add(c)
        todo.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
    lonely = [(x, z) for x, z in info['columns']
              if not any((x + dx, z + dz) in seen for dx, dz in NB4)]
    out.append(f'ground: {len(seen)} walkable cells reachable from the door; '
               f'cauldrons not touching a reachable aisle: {len(lonely)} {lonely}')
    # 4. upper storey: walkable cells reachable from the stair top, none beside lava
    def walk6(x, z):
        return (IN_X0 <= x <= IN_X1 and IN_Z0 <= z <= IN_Z1 and name(x, UPPER, z) is None
                and name(x, UPPER + 1, z) is None and name(x, UPPER - 1, z) is not None)
    sx, sy, sz = info['stair'][-1]
    seen6, todo = set(), deque([(sx, sz + 1)])
    while todo:
        c = todo.popleft()
        if c in seen6 or not walk6(*c):
            continue
        seen6.add(c)
        todo.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
    hot = [c for c in seen6 if any(name(c[0] + dx, LAVA_Y, c[1] + dz) == 'lava' for dx, dz in NB4)]
    out.append(f'upper: {len(seen6)} walkable cells reachable from the stair top; '
               f'next to lava without a railing: {len(hot)} {hot}')
    # 5. fire
    lava = [p for p, bl in w.items() if bl.name in ('lava', 'lava_cauldron')]
    flam = []
    for p, bl in w.items():
        if any(f in bl.name for f in FLAMMABLE):
            if any(max(abs(p[i] - q[i]) for i in range(3)) <= FIRE_RANGE for q in lava):
                flam.append((p, bl.name))
    out.append(f'flammable within {FIRE_RANGE} of lava: {len(flam)} {flam[:5]}')
    anyflam = sorted({bl.name for _, bl in w.items() if any(f in bl.name for f in FLAMMABLE)})
    out.append(f'flammable blocks anywhere: {anyflam or "none"}')
    info['walk_ground'], info['walk_upper'] = seen, seen6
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
        L('Diorite band at the lava floor, y 4..5', P(BLD_X0, 4.5, 7.5), 'left'),
        L('Upper windows over the pools: iron bars, diorite jambs',
          P(BLD_X0, 7.8, 4.5), 'left'),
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
    clip = {'x': (ROWS[0][0], None), 'z': (None, BLD_Z1 - 1), 'y': (None, UPPER + 3)}
    x0 = ROWS[0][0]
    labels = [
        L('West lava pool, 2 x 9 sources (y 6)', P(x0, 6.5, 4.5), 'right'),
        L('Dripstone root block (y 5)', P(x0, 5.5, 5.5), 'right'),
        L('ONE pointed dripstone per column (y 4)', P(x0 + .5, 4.3, 6.5), 'right'),
        L('Air y 1..3', P(x0, 2, 5.5), 'right'),
        L('Cauldron (y 0), fills with lava', P(x0 + .5, 0.8, 4.5), 'right'),
        L('Cut through the west row at x 4 (9 long)', P(x0, 0.5, 8.5), 'right'),
        L('Railing x 6 (stone-brick wall, y 6)', P(6.5, 6.8, 4.5), 'right'),
        L('East lava pool, 2 x 9', P(10.5, 6.6, 6.5), 'left'),
        L('Railing x 9', P(9.5, 6.8, 10.5), 'left'),
        L('Back landing x 7..8, railed both sides', P(7.5, 6, 12.5), 'left'),
        L('Corner post: dripstone + stalagmites', P(12.5, 7.5, 12.5), 'left'),
        L('Stair core (dripstone) under the top tread', P(8.5, 2.5, 12), 'left'),
        L('Back corridor, ground floor (z 12)', P(10.5, 0, 12.5), 'left'),
    ]
    render(w, iso('back-left', pitch=CUT_PITCH), f'{OUT}_cut.png', clip=clip, labels=labels,
           style=STYLE,
           title='Lava house: cutaway from the back-left (west wall, west aisle, back wall '
                 'and roof removed)',
           note='Per column: lava source y 6 / dripstone block y 5 / ONE pointed dripstone y 4 / '
                'air y 1..3 / cauldron y 0.  36 columns (2 x 9 per row) in two rows, x 4..5 and x 10..11, '
                'z 3..11.')


def view_section(w, info):
    P = info['P']
    zc = 9                   # through the stairwell as well as both rows
    x = ROWS[1][0]
    labels = [
        L('Roof deck, y 10..11', P(5.5, 10.5, zc), 'left'),
        L('Railing on the outer strip (x 3)', P(IN_X0 + .5, 6.7, zc), 'left'),
        L('Railing, inner side (x 6)', P(AISLE_C[0] + .5, 6.4, zc), 'left'),
        L('Upper walkway (x 7)', P(7.5, 6.1, zc), 'left'),
        L('Stairwell railing over the opening (x 8)', P(8.5, 6.8, zc), 'left'),
        L('Diorite band y 4..5', P(BLD_X1 + .5, 4.2, zc), 'right'),
        L('Stair (x 8): tread y 3 on a dripstone core', P(STAIR_X + .5, 2.5, zc), 'left'),
        L('Slab opening over the stair', P(STAIR_X + .5, 4.5, zc), 'left'),
        L('Central aisle x 6..9', P(6.5, 0.3, zc), 'left'),
        L('Ground slab, y -2..-1', P(4.5, -1, zc), 'left'),
        L('Lava source (y 6)', P(x + .5, 6.5, zc), 'right'),
        L('Dripstone block, the root (y 5)', P(x + .5, 5.5, zc), 'right'),
        L('Pointed dripstone, one, hanging (y 4)', P(x + .5, 4.4, zc), 'right'),
        L('Air y 1..3 (3 blocks; limit 10 below the tip)', P(x + .5, 2, zc), 'right'),
        L('Cauldron (y 0)', P(x + .5, 0.6, zc), 'right'),
        L('East aisle x 12', P(IN_X1 + .5, 0.3, zc), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}_section.png', clip={'z': (zc, None)}, ruler=True,
           grid=True, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Lava house: cross-section at z = {zc} through both cauldron rows, looking back')


def view_long(w, info):
    P = info['P']
    xc = ROWS[1][0]
    labels = [
        L('Front wall, z 2', P(xc, 8.5, BLD_Z0 + .5), 'left'),
        L('Lava pool, 9 sources in a row (y 6)', P(xc, 6.5, 4.5), 'left'),
        L('Dripstone root blocks (y 5)', P(xc, 5.5, 5.5), 'left'),
        L('Pointed dripstone, one per column (y 4)', P(xc, 4.4, 6.5), 'left'),
        L('Cauldrons, 9 in the row (y 0)', P(xc, 0.6, 4.5), 'left'),
        L('Railing at the back end (z 12)', P(xc, 6.6, 12.5), 'right'),
        L('Stair behind (x 8), climbing to the back', P(xc, 2.5, 9.5), 'right'),
        L('Back corridor (z 12)', P(xc, 0.5, 12.5), 'right'),
        L('Back wall, z 13', P(xc, 8.5, BLD_Z1 + .5), 'right'),
    ]
    render(w, ortho('right'), f'{OUT}_long.png', clip={'x': (None, xc)}, ruler=True,
           grid=True, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Lava house: long section at x = {xc} along the east row, looking west '
                 '(front at the left)')


GROUND_LABELS = [   # (text, (x, y, z), side)
    ('Iron door (front, x 7..8)', (7.5, 1, 2.5), 'right'),
    ('West row, 2 x 9 cauldrons', (4.5, 1, 6.5), 'left'),
    ('East row, 2 x 9 cauldrons', (11.5, 1, 6.5), 'right'),
    ('West aisle x 3', (3.5, 0, 8.5), 'left'),
    ('East aisle x 12', (12.5, 0, 8.5), 'right'),
    ('Central aisle x 6..7', (6.5, 0, 9.5), 'left'),
    ('Stair up, 6 rises: treads z 6..11 on a dripstone core', (8.5, 2, 9.5), 'right'),
    ('Aisle x 9', (9.5, 0, 9.5), 'right'),
    ('Back corridor z 12 joins the aisles', (5.5, 0, 12.5), 'left'),
    ('Ground window, iron bars', (2.5, 2, 10.5), 'left'),
    ('Cobblestone path', (7.5, 0, 0.5), 'right'),
    ('Lantern post', (6.5, 2, 1.5), 'left'),
    ('Yard stalagmites', (0.5, 1, 0.5), 'left'),
    ('Gravel yard ring, 2 wide', (14.5, 0, 12.5), 'right'),
]
UPPER_LABELS = [
    ('West lava pool, 2 x 9 sources', (4.5, 7, 6.5), 'left'),
    ('East lava pool, 2 x 9 sources', (11.5, 7, 6.5), 'right'),
    ('Railing, inner side (x 6 / x 9)', (6.5, 7, 8.5), 'left'),
    ('Railing on the outer strip (x 3 / x 12)', (3.5, 7, 9.5), 'left'),
    ('Walkway x 7..8', (7.5, 6, 4.5), 'left'),
    ('Stairwell, railed; treads below', (8.5, 5, 9.5), 'right'),
    ('Stair top (z 11)', (8.5, 6, 11.5), 'right'),
    ('Back landing x 7..8', (7.5, 6, 12.5), 'left'),
    ('Railing at the pool ends (z 12)', (10.5, 7, 12.5), 'right'),
    ('Corner post: dripstone + stalagmite', (12.5, 8, 3.5), 'right'),
    ('Upper window, iron bars', (7.5, 8, 2.5), 'right'),
    ('Dripstone floor', (7.5, 6, 7.5), 'left'),
]


def plans(w, info):
    P = info['P']
    paths = []
    for name, F, cut, crop, labs, cap in (
            ('ground', 0, 1, (0, CELL - 1), GROUND_LABELS,
             'Ground floor: cauldron hall (walks at g)'),
            ('upper', UPPER, 2, (BLD_X0, BLD_X1), UPPER_LABELS,
             'Upper storey: lava cistern (walks at g + 6)')):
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
    print(f'stair treads {info["stair"]}; slab opening at x {STAIR_X}, z {info["hole"]}')
    c = counts(w)
    for k in sorted(c):
        print(f'  {k:32s} {c[k]}')
    view_iso(w, info)
    view_cut(w, info)
    view_section(w, info)
    view_long(w, info)
    sheet(plans(w, info))


if __name__ == '__main__':
    main()
