"""Lighthouse on a sea-cliff headland: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward): a
tapering octagonal stone tower on a headland that juts out of a 7-high sea
cliff, a keeper's cottage against its east side and a path from the land.
Looking from the sea at the cliff: x runs left -> right along the cliff,
y is up, z runs INTO the land (z = 0 is the main cliff-face plane, negative z
is the sea side; the headland sticks out to z = HEAD_Z0).

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json) through its Roles resolver and the castlekit Canvas / parts.
Build-specific roles (rock, newel, lamp, deck, ...) are role overrides here;
nothing in castlekit changes.

The tower:
    stage 1  octagon 11 wide (chamfer 3), y 70..79: store room (F70) and
             keeper's room (F75), cobblestone plinth, polished-diorite band
    ledge    stone-brick stairs round the setback at y 80
    stage 2  octagon 9 wide (chamfer 2), y 80..88: oil store (F80) and watch
             room (F85), deepslate-brick band at the watch-room floor
    gallery  octagon 15 wide (chamfer 5) polished-diorite deck at y 89 on
             two rows of deepslate-brick corbels, stone-brick wall railing
    lantern  octagon 7 wide (chamfer 1) of glass panes (polished-deepslate
             mullions on the diagonals), y 90..93, sea-lantern lamp on the newel
    roof     stepped octagonal deepslate-tile cap y 94..98, finial y 99
The stair is a newel stair: a 3 x 3 well round a solid centre column that
runs the full height; edges are treads, corners are landings, rise 4 per
turn (3 clear rows over every tread). It passes every floor (the well is
open at each floor) and ends on the lantern-room floor beside the lamp, which
stands on top of the newel. A door in the lantern glass opens onto the gallery.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
"""
import os
import sys
import zlib
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, Canvas, parts           # noqa: E402

# ---------------------------------------------------------------- the site
CLIFF_HEIGHT = 7        # ESTIMATE: as the cliff dock's cliff (USER there: "7 blocks high off the water")
WATER_SURFACE = 63      # ESTIMATE: parameter, vanilla sea level (top water blocks at y = 62)
TOP = WATER_SURFACE + CLIFF_HEIGHT   # COUNT: clifftop walking level = 70 (grass at y 69)
WATER_DEPTH = 3         # ESTIMATE: water blocks deep
SEABED = WATER_SURFACE - WATER_DEPTH - 1   # COUNT: y of the gravel bed = 59
LAND_X0, LAND_X1 = -18, 28   # ESTIMATE: context x range (47 wide, one structure tile)
LAND_DEPTH = 14         # ESTIMATE: land behind the cliff face, z 0 .. LAND_DEPTH-1
WATER_REACH = 26        # ESTIMATE: sea in front of the main face, z -WATER_REACH .. -1
HEAD_X0, HEAD_X1 = -9, 16    # ESTIMATE: headland x range
HEAD_Z0 = -16           # ESTIMATE: headland front face z (sticks out 16 from the main face)
HEAD_CHAMFER = 4        # ESTIMATE: headland's front corners cut back
FACE_RECESS = 0.12      # ESTIMATE: share of rock-face cells recessed one block (texture)
SEED = 11               # ESTIMATE: rock texture seed

# ---------------------------------------------------------------- tower plan
TX, TZ = 0, -9          # ESTIMATE: tower centre cell (front of the base 2 back from the headland edge)
BASE_W, BASE_CH = 11, 3      # ESTIMATE: stage 1 octagon width / chamfer
SHAFT_W, SHAFT_CH = 9, 2     # ESTIMATE: stage 2 octagon width / chamfer (the taper)
SKIRT_W, SKIRT_CH = 13, 4    # ESTIMATE: plinth skirt of cobblestone stairs round the base
GALLERY_W, GALLERY_CH = 15, 5   # ESTIMATE: gallery deck octagon (2-3 wide walk round the lantern)
CORBEL_W, CORBEL_CH = 13, 4     # ESTIMATE: outer corbel row under the deck
LANTERN_W, LANTERN_CH = 7, 1    # ESTIMATE: lantern glass octagon (~7 at the top, as briefed)
ROOF_STAGES = ((9, 2), (7, 2), (5, 1), (3, 0), (1, 0))   # ESTIMATE: roof octagons, one row each

# ---------------------------------------------------------------- tower heights (walking levels)
STOREY_RISE = 5         # ESTIMATE: floor to floor (4 clear rows under each 1-row floor)
F_STORE = TOP                          # COUNT: entry / store room = 70
F_KEEPER = F_STORE + STOREY_RISE       # COUNT: keeper's room = 75
F_OIL = F_KEEPER + STOREY_RISE         # COUNT: oil store, first floor of stage 2 = 80
F_WATCH = F_OIL + STOREY_RISE          # COUNT: watch room = 85
F_LANTERN = F_WATCH + STOREY_RISE      # COUNT: lantern room and gallery = 90
FLOORS = (F_STORE, F_KEEPER, F_OIL, F_WATCH, F_LANTERN)
PLINTH_ROWS = 2         # ESTIMATE: cobblestone rows at the foot of stage 1
BAND_1 = F_OIL - 1      # COUNT: polished-diorite band = 79, the top row of stage 1
LEDGE_Y = F_OIL         # COUNT: setback ledge stairs = 80
BAND_2 = F_WATCH - 1    # COUNT: deepslate-brick band = 84, at the watch-room floor
CORBEL_ROWS = 2         # ESTIMATE: corbel rows under the gallery deck (y 87, 88)
DECK_Y = F_LANTERN - 1  # COUNT: gallery deck and lantern floor blocks = 89
LANTERN_ROWS = 4        # ESTIMATE: glass rows y 90..93
ROOF_Y = F_LANTERN + LANTERN_ROWS   # COUNT: first roof row = 94
LAMP_ROWS = 2           # ESTIMATE: sea lanterns stacked on the pedestal (y 91, 92)
FINIAL_Y = ROOF_Y + len(ROOF_STAGES)  # COUNT: finial block = 99, its top 30 above the clifftop
STAIR_RISE_PER_TURN = 4      # COUNT: 3 x 3 newel stair, 4 treads + 4 corner landings per turn
STAIR_START = (1, 1)    # ESTIMATE: corner of the well (relative to the centre) the stair starts at;
                        # 5 full turns later it arrives on the same corner at the lantern floor
SLIT_H = 2              # ESTIMATE: slit windows, 1 wide x 2 high, one per tread on its side's face
WATCH_WIN = (3, 2)      # ESTIMATE: watch-room windows on the four flats, width x height
DOOR_SIDE = '+z'        # ESTIMATE: tower door and gallery door face the land

# ---------------------------------------------------------------- keeper's cottage (east of the tower)
COT_X0, COT_X1 = 5, 13  # ESTIMATE: footprint x (9 long; west wall merges with the tower's east flat)
COT_Z0, COT_Z1 = TZ - 3, TZ + 3   # ESTIMATE: footprint z (7 deep)
COT_STONE_ROWS = 3      # ESTIMATE: cobblestone course + 2 stone-brick rows (y 70..72)
COT_RIDGE = TOP + COT_STONE_ROWS + 4   # COUNT: ridge y = 77 (eaves y 73, 4 rows of roof)
COT_DOOR_X = 9          # ESTIMATE: cottage door in the land-side wall
PATH_W = 2              # ESTIMATE: dirt path width
PATH_X = (0, 1)         # ESTIMATE: path from the land straight to the tower door
PATH_Z1 = LAND_DEPTH - 1     # COUNT: the path runs back to the end of the land


def _hash(*a, salt=''):
    return (zlib.crc32(f'{a}{salt}{SEED}'.encode()) % 10000) / 10000.0


# ---------------------------------------------------------------- footprints
def octagon(w, ch, cx=TX, cz=TZ):
    """Cells of a w-wide (odd) octagon centred on (cx, cz), corners cut by ch."""
    h = w // 2
    out = set()
    for dx in range(w):
        for dz in range(w):
            if min(dx, w - 1 - dx) + min(dz, w - 1 - dz) >= ch:
                out.add((cx - h + dx, cz - h + dz))
    return out


N8 = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]


def ring8(cells):
    """Wall cells of a footprint: every cell with an 8-neighbour outside it
    (on the diagonals this gives a closed, 4-connected staircase)."""
    s = set(cells)
    return {(x, z) for x, z in s if any((x + dx, z + dz) not in s for dx, dz in N8)}


def to_centre(x, z, cx=TX, cz=TZ):
    """Facing toward the centre (dominant axis), for stairs round an octagon."""
    dx, dz = cx - x, cz - z
    if abs(dx) >= abs(dz):
        return '+x' if dx > 0 else '-x'
    return '+z' if dz > 0 else '-z'


BASE = octagon(BASE_W, BASE_CH)
SHAFT = octagon(SHAFT_W, SHAFT_CH)
BASE_WALL, SHAFT_WALL = ring8(BASE), ring8(SHAFT)
BASE_IN, SHAFT_IN = BASE - BASE_WALL, SHAFT - SHAFT_WALL
LANTERN = octagon(LANTERN_W, LANTERN_CH)
LANTERN_RING = ring8(LANTERN)
LANTERN_IN = LANTERN - LANTERN_RING
WELL = {(TX + dx, TZ + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
NEWEL = (TX, TZ)

# well cells in walking order (anticlockwise seen from above, x right, z up the page)
LOOP = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def helix():
    """The newel stair: [(x, y, z, kind, facing)] from the store floor to the
    lantern floor. kind 'tread' (a stair block facing the way up) or 'landing'
    (a full block on a corner, flush with the tread before it)."""
    i = LOOP.index(STAIR_START)
    level, out = F_STORE, []
    while level < F_LANTERN:
        i = (i + 1) % 8
        dx, dz = LOOP[i]
        if dx and dz:                       # corner: landing at the current level
            out.append((TX + dx, level - 1, TZ + dz, 'landing', None))
        else:                               # edge: tread, travel toward the next cell
            nx, nz = LOOP[(i + 1) % 8]
            f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - dx, nz - dz)]
            out.append((TX + dx, level, TZ + dz, 'tread', f))
            level += 1
    # the corner after the last tread is the arrival landing on the lantern floor
    i = (i + 1) % 8
    dx, dz = LOOP[i]
    out.append((TX + dx, level - 1, TZ + dz, 'landing', None))
    return out


def stair_clear():
    """Cells that must stay empty: 3 rows over every helix block."""
    keep = set()
    for x, y, z, _, _ in helix():
        for dy in range(1, STAIR_RISE_PER_TURN):
            keep.add((x, y + dy, z))
    return keep


def wall_at(y):
    """(wall cells, interior cells, half width) of the tower stage at row y."""
    if y < F_OIL:
        return BASE_WALL, BASE_IN, BASE_W // 2
    return SHAFT_WALL, SHAFT_IN, SHAFT_W // 2


FACE_DIR = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def face_cell(side, y, along=0):
    """Wall cell on the flat face `side` at row y, `along` cells off its centre."""
    _, _, h = wall_at(y)
    dx, dz = FACE_DIR[side]
    if dx:
        return TX + dx * h, TZ + along
    return TX + along, TZ + dz * h


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'rock': 'stone', 'rock_b': 'andesite', 'rock_c': 'cobblestone',
        'soil': 'dirt', 'bed': 'gravel',
        'tread': 'polished_andesite_stairs', 'landing': 'polished_andesite', 'newel': 'deepslate_bricks',
        'room_floor': 'spruce_planks', 'store_floor': 'smooth_stone',
        'deck': 'polished_diorite', 'deck_rail': 'stone_brick_wall',
        'corbel': 'deepslate_brick_stairs', 'mullion': 'polished_deepslate',
        'lantern_floor': 'polished_deepslate', 'pedestal': 'polished_diorite',
        'lamp': 'sea_lantern', 'finial': 'deepslate_brick_wall', 'chain': 'chain',
        'barrel': 'barrel', 'chest': 'chest', 'bedding_bed': 'red_bed', 'bookshelf': 'bookshelf',
        'lectern': 'lectern', 'map_table': 'cartography_table', 'smoker': 'smoker',
        'crafting': 'crafting_table', 'table': 'spruce_slab', 'chair': 'spruce_stairs',
        'cot_floor': 'spruce_planks', 'boulder': 'cobblestone',
    })
    w = World()
    c = Canvas(w, roles=R)
    keep = stair_clear()

    terrain(c)

    # ---- tower shell -------------------------------------------------------
    for y in range(TOP, F_OIL):                          # stage 1, y 70..79
        role = 'base' if y < TOP + PLINTH_ROWS else 'accent_a' if y == BAND_1 else 'wall'
        for x, z in BASE_WALL:
            c.put(x, y, z, role)
    gx, gz = face_cell(DOOR_SIDE, TOP)
    for x, z in octagon(SKIRT_W, SKIRT_CH) - BASE:       # plinth skirt (not at the door or cottage)
        if abs(x - gx) <= 0 and z > gz or (COT_X0 <= x <= COT_X1 and COT_Z0 <= z <= COT_Z1):
            continue
        c.put(x, TOP, z, 'base_stairs', facing=to_centre(x, z))
    for x, z in BASE - SHAFT:                            # setback ledge
        c.put(x, LEDGE_Y, z, 'trim_stairs', facing=to_centre(x, z))
    for y in range(F_OIL, DECK_Y):                       # stage 2, y 80..88
        role = 'accent_b' if y == BAND_2 else 'wall'
        for x, z in SHAFT_WALL:
            c.put(x, y, z, role)
    # gallery corbels (two rows) and deck
    y1, y2 = DECK_Y - 2, DECK_Y - 1
    for x, z in BASE - SHAFT:
        c.put(x, y1, z, 'corbel', facing=to_centre(x, z), half='top')
        c.put(x, y2, z, 'accent_b')
    for x, z in octagon(CORBEL_W, CORBEL_CH) - BASE:
        c.put(x, y2, z, 'corbel', facing=to_centre(x, z), half='top')
    gallery = octagon(GALLERY_W, GALLERY_CH)
    for x, z in gallery:
        c.put(x, DECK_Y, z, 'deck')
    for x, z in ring8(gallery):      # railing
        c.put(x, F_LANTERN, z, 'deck_rail')

    # ---- floors (the well stays open: every well cell is stair or headroom) --
    for x, z in BASE_IN:
        c.put(x, F_STORE - 1, z, 'store_floor')
    for F, cells, role in ((F_KEEPER, BASE_IN, 'room_floor'), (F_OIL, BASE_IN, 'room_floor'),
                           (F_WATCH, SHAFT_IN, 'room_floor')):
        for x, z in cells - WELL:
            c.put(x, F - 1, z, role)
    for x, z in LANTERN_IN | WELL:
        if (x, DECK_Y, z) not in keep:
            c.put(x, DECK_Y, z, 'lantern_floor')

    # ---- newel stair -------------------------------------------------------
    for y in range(F_STORE, DECK_Y + 1):
        c.put(TX, y, TZ, 'newel')
    hx = helix()
    for x, y, z, kind, f in hx:
        if kind == 'tread':
            c.put(x, y, z, 'tread', facing=f, half='bottom')
        else:
            c.put(x, y, z, 'landing')
    for p in keep:                                       # nothing in the headroom
        c.remove(*p)

    # ---- lantern room ------------------------------------------------------
    for x, z in LANTERN_RING:
        diag = (x - TX) and (z - TZ) and abs(x - TX) == abs(z - TZ)
        for y in range(F_LANTERN, ROOF_Y):
            c.put(x, y, z, 'mullion' if diag else 'glass')
    c.put(TX, F_LANTERN, TZ, 'pedestal')
    for k in range(LAMP_ROWS):
        c.put(TX, F_LANTERN + 1 + k, TZ, 'lamp')
    for y in range(F_LANTERN + 1 + LAMP_ROWS, ROOF_Y):
        c.put(TX, y, TZ, 'chain')
    roof(c)

    # ---- openings ----------------------------------------------------------
    gx, gz = face_cell(DOOR_SIDE, TOP)
    c.put(gx, TOP - 1, gz, 'store_floor')                     # door sill
    c.door(gx, TOP, gz, facing=DOOR_SIDE, hinge='left')       # tower door
    c.put(gx, TOP + 2, gz, 'feature')
    lz = TZ + LANTERN_W // 2
    c.door(TX, F_LANTERN, lz, facing=DOOR_SIDE, hinge='left')  # gallery door in the glass
    # watch-room windows on the four flats
    ww, wh = WATCH_WIN
    for side in FACE_DIR:
        for a in range(-(ww // 2), ww // 2 + 1):
            x, z = face_cell(side, F_WATCH, a)
            for y in range(F_WATCH, F_WATCH + wh):
                c.put(x, y, z, 'glass')
    slits = slit_windows(c, hx)

    cottage(c)
    furnish(c)
    path(c)
    st.weather(w)

    walk = walk_check(w)
    info = dict(helix=hx, slits=slits, walk=walk, count=len(w.blocks))
    return w, info


def roof(c):
    """Stepped octagonal cap: one row per stage, edge cells stairs rising to
    the centre, the inside solid; finial on top."""
    y = ROOF_Y
    for wdt, ch in ROOF_STAGES:
        cells = octagon(wdt, ch)
        edge = ring8(cells) if wdt > 1 else set()
        for x, z in cells:
            if (x, z) in edge and wdt > 3 or (wdt == 3 and (x, z) != (TX, TZ)):
                c.put(x, y, z, 'roof_stairs', facing=to_centre(x, z))
            else:
                c.put(x, y, z, 'roof')
        y += 1
    c.put(TX, y, TZ, 'finial')


def slit_windows(c, hx):
    """A 1 x SLIT_H glass slit on the flat face behind every tread, at the
    height of the player on it: the slits climb round the tower with the
    stair. Skipped where it would cut a band, a floor line, a door, the
    watch-room windows or a face covered by the cottage."""
    side_of = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
    no_rows = {BAND_1, BAND_2, LEDGE_Y, DECK_Y - 2, DECK_Y - 1}
    no_rows |= set(range(TOP, TOP + PLINTH_ROWS)) | set(range(F_WATCH, F_WATCH + WATCH_WIN[1]))
    out = []
    for x, y, z, kind, _ in hx:
        if kind != 'tread':
            continue
        side = side_of[(x - TX, z - TZ)]
        rows = range(y + 1, y + 1 + SLIT_H)
        if any(r in no_rows or r >= DECK_Y for r in rows):
            continue
        if wall_at(rows[0])[2] != wall_at(rows[-1])[2]:
            continue
        cells = [face_cell(side, r) + (r,) for r in rows]
        ok = True
        for fx, fz, r in cells:
            b = c.get(fx, r, fz)
            dx, dz = FACE_DIR[side]
            if b is None or b.name.endswith('_door') or c.get(fx + dx, r, fz + dz) is not None \
                    or COT_X0 <= fx + dx <= COT_X1 + 1 and COT_Z0 <= fz + dz <= COT_Z1 and r < COT_RIDGE + 1:
                ok = False
        if not ok:
            continue
        for fx, fz, r in cells:
            c.put(fx, r, fz, 'glass')
        out.append((side, rows[0]))
    return out


def terrain(c):
    """Main cliff and land, the headland, the sea and a few boulders."""
    land = {(x, z) for x in range(LAND_X0, LAND_X1 + 1) for z in range(0, LAND_DEPTH)}
    head = set()
    for x in range(HEAD_X0, HEAD_X1 + 1):
        for z in range(HEAD_Z0, 0):
            if min(x - HEAD_X0, HEAD_X1 - x) + (z - HEAD_Z0) >= HEAD_CHAMFER:
                head.add((x, z))
    ground = land | head
    for x, z in ground:
        for y in range(SEABED, TOP):
            if y == TOP - 1:
                c.put(x, y, z, 'pad')
            elif y >= TOP - 2:
                c.put(x, y, z, 'soil')
            else:
                r = _hash(x, y, z)
                c.put(x, y, z, 'rock' if r < .66 else 'rock_b' if r < .86 else 'rock_c')
    for x in range(LAND_X0, LAND_X1 + 1):
        for z in range(-WATER_REACH, 0):
            if (x, z) in head:
                continue
            c.put(x, SEABED, z, 'bed')
            for y in range(SEABED + 1, WATER_SURFACE):
                c.put(x, y, z, 'water')
    # rock-face texture: recess a few face cells one block
    for x, z in ground:
        if all((x + dx, z + dz) in ground for dx, dz in ((1, 0), (-1, 0), (0, -1))):
            continue
        if z >= 0 and (x, z - 1) in ground and (x - 1, z) in ground and (x + 1, z) in ground:
            continue
        for y in range(WATER_SURFACE + 1, TOP - 3):
            if _hash(x, y, z, salt='face') < FACE_RECESS:
                c.remove(x, y, z)
    # boulders at the headland foot (tops at the water surface)
    for x, z, h in ((-11, -12, 2), (-8, -17, 1), (4, -18, 2), (12, -17, 1), (18, -9, 2), (17, -4, 1)):
        for y in range(WATER_SURFACE - 1 - h + 1, WATER_SURFACE):
            c.put(x, y, z, 'boulder' if (x + y) % 2 else 'rock_b')
    for x, z, s in ((-13, 6, 1), (-6, 10, 2), (19, 7, 3), (25, 2, 4), (-16, 1, 5)):
        parts.tree(c, x, TOP, z, seed=s)


def cottage(c):
    """Keeper's cottage: stone walls, deepslate-tile gable roof (ridge along x)
    butting the tower's east flat, door to the land, inner door into the tower."""
    x0, x1, z0, z1 = COT_X0, COT_X1, COT_Z0, COT_Z1
    zm = TZ
    tower = BASE

    def free(x, y, z, role, **p):
        if (x, z) in tower and y < F_OIL:
            return
        c.put(x, y, z, role, **p)

    for x in range(x0, x1 + 1):                          # floor
        for z in range(z0, z1 + 1):
            free(x, TOP - 1, z, 'cot_floor')
    for x, z in parts.perimeter(x0, x1, z0, z1):
        for r in range(COT_STONE_ROWS):
            free(x, TOP + r, z, 'base' if r == 0 else 'wall')
    rows = []
    for z in range(z0 - 1, z1 + 2):
        f = '+z' if z < zm else '-z' if z > zm else None
        rows.append((z, COT_RIDGE - abs(z - zm), f))
    for z, y, f in rows:
        for x in range(x0, x1 + 2):
            if f is None:
                free(x, y, z, 'roof')
            else:
                free(x, y, z, 'roof_stairs', facing=f)
    wall_top = TOP + COT_STONE_ROWS
    for x in (x0, x1):                                   # gable ends
        for z, y, _ in rows:
            if z0 <= z <= z1:
                for yy in range(wall_top, y):
                    free(x, yy, z, 'wall')
    # chimney in the east gable, smoker hearth below it
    for y in range(TOP, COT_RIDGE + 3):
        c.put(x1, y, zm, 'wall' if y > TOP else 'base')
    c.put(x1, COT_RIDGE + 3, zm, 'trim_slab')
    # doors and windows
    c.door(COT_DOOR_X, TOP, z1, facing='+z', hinge='left')
    c.put(COT_DOOR_X, TOP + 2, z1, 'feature')
    c.put(x0, TOP - 1, zm, 'cot_floor')                  # sill
    c.door(x0, TOP, zm, facing='+x', hinge='left')       # into the tower (through its east flat)
    for x in (7, 11):
        for z in (z0, z1):
            if not (z == z1 and x == COT_DOOR_X):
                c.put(x, TOP + 1, z, 'glass', axis='x')
    for z in (zm - 2, zm + 2):
        c.put(x1, TOP + 1, z, 'glass', axis='z')
    # inside
    c.put(x1 - 1, TOP, zm, 'smoker', facing='-x')
    c.put(7, TOP, z0 + 1, 'crafting')
    c.put(8, TOP, z0 + 1, 'barrel', facing='+y')
    c.put(10, TOP, z0 + 1, 'chest', facing='+z')
    c.put(11, TOP, z0 + 1, 'chest', facing='+z')
    c.put(12, TOP, z0 + 1, 'barrel', facing='+y')
    c.put(10, TOP, z1 - 1, 'table', half='top')
    c.put(11, TOP, z1 - 1, 'chair', facing='+x')
    c.put(10, TOP + 1, z1 - 1, 'lantern')
    # a lantern post by the door
    parts.lantern_post(c, COT_DOOR_X + 2, TOP, z1 + 1, h=2, post='timber_fence')


def furnish(c):
    """Rooms: store (barrels, chests), keeper's room (bed, chest, table,
    bookshelves), oil store (barrels), watch room (lectern, map table, chest)."""
    T = lambda dx, dz: (TX + dx, TZ + dz)        # noqa: E731
    # store room F70
    y = F_STORE
    for dz in (-1, 0, 1):
        x, z = T(-4, dz)
        c.put(x, y, z, 'barrel', facing='+y')
        c.put(x, y + 1, z, 'barrel', facing='+y')
    for dx in (-1, 0):
        x, z = T(dx, -4)
        c.put(x, y, z, 'chest', facing='+z')
    for dx, dz in ((-3, -2), (-3, 2), (-2, 3), (2, -3), (3, -2)):
        x, z = T(dx, dz)
        c.put(x, y, z, 'barrel', facing='+y')
    x, z = T(2, 2)
    c.put(x, F_KEEPER - 2, z, 'lantern', hanging=True)
    # keeper's room F75
    y = F_KEEPER
    fx, fz = T(-3, -1)
    c.world.bed(fx, y, fz, c.R('bedding_bed'), facing='-z')
    x, z = T(-4, 1)
    c.put(x, y, z, 'chest', facing='+x')
    for dx, dz in ((3, -2), (3, 2)):
        x, z = T(dx, dz)
        c.put(x, y, z, 'bookshelf')
    x, z = T(2, -3)
    c.put(x, y, z, 'table', half='top')
    c.put(x, y + 1, z, 'lantern')
    x, z = T(3, -1)
    c.put(x, y, z, 'chair', facing='+x')
    x, z = T(-2, 3)
    c.put(x, y, z, 'barrel', facing='+y')
    # oil store F80
    y = F_OIL
    for dx, dz in ((-3, -1), (-3, 0), (-3, 1), (3, -1), (3, 0), (3, 1), (-1, -3), (1, -3)):
        x, z = T(dx, dz)
        c.put(x, y, z, 'barrel', facing='+y')
    for dx, dz in ((-3, 0), (3, 0)):
        x, z = T(dx, dz)
        c.put(x, y + 1, z, 'barrel', facing='+y')
    # watch room F85
    y = F_WATCH
    x, z = T(0, -3)
    c.put(x, y, z, 'lectern', facing='+z')
    x, z = T(-3, 0)
    c.put(x, y, z, 'map_table')
    x, z = T(3, 0)
    c.put(x, y, z, 'chest', facing='-x')
    x, z = T(2, 2)
    c.put(x, y, z, 'chair', facing='+z')


def path(c):
    """Dirt path from the land to the tower door, branch to the cottage door,
    lantern posts at the tower door."""
    gx, gz = face_cell(DOOR_SIDE, TOP)
    cells = set()
    for x in PATH_X:
        for z in range(gz + 1, PATH_Z1 + 1):
            cells.add((x, z))
    for x in range(PATH_X[1] + 1, COT_DOOR_X + 2):
        for z in (gz + 1, gz + 2):
            cells.add((x, z))
    for z in range(COT_Z1 + 1, gz + 1):
        for x in (COT_DOOR_X - 1, COT_DOOR_X, COT_DOOR_X + 1):
            cells.add((x, z))
    for x, z in cells:
        if c.is_role(x, TOP - 1, z, 'pad') and c.get(x, TOP, z) is None:
            c.put(x, TOP - 1, z, 'path')
    parts.lantern_post(c, PATH_X[0] - 1, TOP, gz + 1, h=2, post='timber_fence')


# ---------------------------------------------------------------- checks
PASSABLE_SUFFIX = ('_door',)


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE_SUFFIX)


def walk_check(w):
    """Walk from the path outside the tower door to the gallery deck, as a
    player without jumping: 2 clear rows at every step, a step up of one only
    onto a stair block, a step down of at most one. Returns the route
    [(x, level, z)] or raises AssertionError."""
    gx, gz = face_cell(DOOR_SIDE, TOP)
    dx, dz = FACE_DIR[DOOR_SIDE]
    start = (gx + dx, TOP, gz + dz)
    gallery = octagon(GALLERY_W, GALLERY_CH) - LANTERN - ring8(octagon(GALLERY_W, GALLERY_CH))

    def stand(x, L, z):
        under = w.get(x, L - 1, z)
        return under is not None and not under.name.endswith(PASSABLE_SUFFIX) and under.name != 'water' \
            and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert stand(*start), f'cannot stand at the door step {start}'
    prev = {start: None}
    q = deque([start])
    goal = None
    while q:
        p = q.popleft()
        x, L, z = p
        if L == F_LANTERN and (x, z) in gallery:
            goal = p
            break
        for ddx, ddz in FACE_DIR.values():
            nx, nz = x + ddx, z + ddz
            for nL in (L, L + 1, L - 1):
                if (nx, nL, nz) in prev or not stand(nx, nL, nz):
                    continue
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    if not b.name.endswith('_stairs') or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                prev[(nx, nL, nz)] = p
                q.append((nx, nL, nz))
                break
    assert goal is not None, 'no walking route from the tower door to the gallery'
    route = []
    while goal:
        route.append(goal)
        goal = prev[goal]
    return route[::-1]


def check_helix(w):
    """Every tread a stair facing the way up and rising one from the tread
    before (landings between), 3 clear rows over every helix block."""
    hx = helix()
    last = None
    for x, y, z, kind, f in hx:
        b = w.get(x, y, z)
        assert b is not None, (x, y, z)
        if kind == 'tread':
            assert b.name.endswith('_stairs') and b.props.get('facing') == f, (x, y, z, b)
            if last is not None:
                assert y == last + 1, (x, y, z, last)
            last = y
        for dy in range(1, STAIR_RISE_PER_TURN):
            assert w.get(x, y + dy, z) is None, f'headroom over {(x, y, z)}'
    return sum(1 for h in hx if h[3] == 'tread')


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', check_helix(w), 'treads;', len(info['walk']), 'steps door -> gallery;',
          len(info['slits']), 'slits')
