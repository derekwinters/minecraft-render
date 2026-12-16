"""Lighthouse on a sea-cliff headland: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward): a
tall, skinny round stone tower on a headland that juts out of a 7-high sea
cliff, a small keeper's cottage against its east side and a path from the
land. Looking from the sea at the cliff: x runs left -> right along the cliff,
y is up, z runs INTO the land (z = 0 is the main cliff-face plane, negative z
is the sea side; the headland sticks out to z = HEAD_Z0).

The user asked for "a lot thinner of a structure. Tall skinny tower": the
shaft is 7 wide at the base and 5 wide above the setback, 38 tall.

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json) through its Roles resolver and the castlekit Canvas / parts.
Build-specific roles (rock, newel, lamp, deck, ...) are role overrides here;
nothing in castlekit changes.

Every footprint is a Minecraft "circle": an odd-width square with its corners
cut (octagon(w, ch)); walls are the cells with a side neighbour outside, so
they are 1 thick and meet corner to corner on the diagonals.

The tower:
    skirt    9-wide circle of cobblestone stairs round the foot, y 70
    stage 1  7 wide (rows 3-5-7-7-7-5-3), y 70..84: store room (F70),
             keeper's room (F75), watch room (F80); cobblestone plinth,
             deepslate-brick band at the watch-room floor, diorite band on top
    ledge    stone-brick stairs round the setback at y 85
    stage 2  5 wide (rows 3-5-5-5-3), y 85..98: only the stair inside;
             a diorite band at y 92
    gallery  9-wide circle, polished-diorite deck at y 99 on two rows of
             deepslate-brick corbels (y 97, 98), stone-brick wall railing at y 100
    lantern  5-wide circle of glass panes, y 100..103, sea-lantern lamp on
             the newel
    roof     slim stepped deepslate-tile cap 5, 3, 1 wide, y 104..106;
             finial y 107, top y 108 (38 above the clifftop)
The climb: a newel stair in a 3 x 3 well round a solid centre column. In
stage 1 the 12 cells round the well are the rooms; in stage 2 the well is the
whole inside. Edges are treads, corners are landings, rise 4 per turn, 3 clear
rows over every tread. Six full turns bring it to a landing at y 94 (walking
level) on the corner it started from; from there a 6-rung ladder against the
sea-side wall climbs through a hatch into the lantern room. A door in the
lantern glass opens onto the gallery.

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
WATER_DEPTH = 2         # ESTIMATE: water blocks deep (2 keeps the export box 48 high: one structure tile)
SEABED = WATER_SURFACE - WATER_DEPTH - 1   # COUNT: y of the gravel bed = 60
LAND_X0, LAND_X1 = -16, 22   # ESTIMATE: context x range (39 wide)
LAND_DEPTH = 14         # ESTIMATE: land behind the cliff face, z 0 .. LAND_DEPTH-1
WATER_REACH = 21        # ESTIMATE: sea in front of the main face, z -WATER_REACH .. -1
HEAD_X0, HEAD_X1 = -8, 12    # ESTIMATE: headland x range (shrunk to suit the thin tower)
HEAD_Z0 = -13           # ESTIMATE: headland front face z (sticks out 13 from the main face)
HEAD_CHAMFER = 3        # ESTIMATE: headland's front corners cut back
FACE_RECESS = 0.12      # ESTIMATE: share of rock-face cells recessed one block (texture)
SEED = 11               # ESTIMATE: rock texture seed

# ---------------------------------------------------------------- tower plan
# Widths: ESTIMATE, the user asked for a much thinner, tall skinny tower.
TX, TZ = 0, -7          # ESTIMATE: tower centre cell (front of the shaft 3 back from the headland edge)
BASE_W, BASE_CH = 7, 2       # ESTIMATE: stage 1 circle width / corner cut (rows 3-5-7-7-7-5-3)
SHAFT_W, SHAFT_CH = 5, 1     # ESTIMATE: stage 2 circle width / corner cut (rows 3-5-5-5-3): the taper
SKIRT_W, SKIRT_CH = 9, 3     # ESTIMATE: plinth skirt of cobblestone stairs round the base
GALLERY_W, GALLERY_CH = 9, 2    # ESTIMATE: gallery deck (2 wider than the shaft each side; 1-wide walk)
CORBEL_W, CORBEL_CH = 7, 2      # ESTIMATE: inner corbel row under the deck (the stage 1 circle)
LANTERN_W, LANTERN_CH = 5, 1    # ESTIMATE: lantern glass circle (3 x 3 inside), as the shaft
ROOF_STAGES = ((5, 1), (3, 0), (1, 0))   # ESTIMATE: slim cap, roof circles one row each, no overhang

# ---------------------------------------------------------------- tower heights (walking levels)
STOREY_RISE = 5         # ESTIMATE: floor to floor in stage 1 (4 clear rows under each 1-row floor)
F_STORE = TOP                          # COUNT: entry / store room = 70
F_KEEPER = F_STORE + STOREY_RISE       # COUNT: keeper's room = 75
F_WATCH = F_KEEPER + STOREY_RISE       # COUNT: watch room = 80
SETBACK_Y = F_WATCH + STOREY_RISE      # COUNT: first row of stage 2 = 85 (its wall is the watch-room ceiling)
SHAFT_ROWS = 14         # ESTIMATE: stage 2 rows, y 85..98 (sets the height)
DECK_Y = SETBACK_Y + SHAFT_ROWS        # COUNT: gallery deck and lantern floor blocks = 99
F_LANTERN = DECK_Y + 1                 # COUNT: lantern room and gallery walking level = 100
FLOORS = (F_STORE, F_KEEPER, F_WATCH, F_LANTERN)
PLINTH_ROWS = 2         # ESTIMATE: cobblestone rows at the foot of stage 1
BAND_1 = F_WATCH - 1    # COUNT: deepslate-brick band = 79, at the watch-room floor
BAND_2 = SETBACK_Y - 1  # COUNT: polished-diorite band = 84, the top row of stage 1
BAND_3 = 92             # ESTIMATE: polished-diorite band half way up stage 2
LEDGE_Y = SETBACK_Y     # COUNT: setback ledge stairs = 85
CORBEL_ROWS = 2         # ESTIMATE: corbel rows under the gallery deck (y 97, 98)
LANTERN_ROWS = 4        # ESTIMATE: glass rows y 100..103
ROOF_Y = F_LANTERN + LANTERN_ROWS   # COUNT: first roof row = 104
LAMP_ROWS = 2           # ESTIMATE: sea lanterns stacked on the pedestal (y 101, 102), chain above
FINIAL_Y = ROOF_Y + len(ROOF_STAGES)  # COUNT: finial block = 107, its top 38 above the clifftop
STAIR_RISE_PER_TURN = 4      # COUNT: 3 x 3 newel stair, 4 treads + 4 corner landings per turn
STAIR_TURNS = 6         # ESTIMATE: full turns of the stair: 24 treads, top landing walking y 94
STAIR_TOP = F_STORE + STAIR_TURNS * STAIR_RISE_PER_TURN   # COUNT: walking level of the top landing = 94
STAIR_START = (-1, -1)  # ESTIMATE: corner of the well (relative to the centre) the stair starts and
                        # ends on; the ladder is in the edge cell after it, against the sea-side wall
SLIT_H = 2              # ESTIMATE: slit windows, 1 wide x 2 high, one per tread on its side's face
WATCH_WIN = (1, 2)      # ESTIMATE: watch-room windows on the four flats, width x height
DOOR_SIDE = '+z'        # ESTIMATE: tower door and gallery door face the land

# ---------------------------------------------------------------- keeper's cottage (east of the tower)
COT_X0, COT_X1 = 3, 9   # ESTIMATE: footprint x (7 long; west wall merges with the tower's east flat)
COT_Z0, COT_Z1 = TZ - 2, TZ + 2   # ESTIMATE: footprint z (5 deep)
COT_STONE_ROWS = 3      # ESTIMATE: cobblestone course + 2 stone-brick rows (y 70..72)
COT_RIDGE = TOP + COT_STONE_ROWS + (COT_Z1 - COT_Z0) // 2 + 1   # COUNT: ridge y = 76 (eaves y 73)
COT_DOOR_X = 6          # ESTIMATE: cottage door in the land-side wall
PATH_W = 2              # ESTIMATE: dirt path width
PATH_X = (0, 1)         # ESTIMATE: path from the land straight to the tower door
PATH_Z1 = LAND_DEPTH - 1     # COUNT: the path runs back to the end of the land


def _hash(*a, salt=''):
    return (zlib.crc32(f'{a}{salt}{SEED}'.encode()) % 10000) / 10000.0


# ---------------------------------------------------------------- footprints
def octagon(w, ch, cx=TX, cz=TZ):
    """Cells of a w-wide (odd) circle / octagon centred on (cx, cz), corners cut by ch."""
    h = w // 2
    out = set()
    for dx in range(w):
        for dz in range(w):
            if min(dx, w - 1 - dx) + min(dz, w - 1 - dz) >= ch:
                out.add((cx - h + dx, cz - h + dz))
    return out


N4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def ring4(cells):
    """Wall cells of a footprint: every cell with a side neighbour outside it
    (1 thick; on the diagonals the cells meet corner to corner, as a
    Minecraft circle)."""
    s = set(cells)
    return {(x, z) for x, z in s if any((x + dx, z + dz) not in s for dx, dz in N4)}


def to_centre(x, z, cx=TX, cz=TZ):
    """Facing toward the centre (dominant axis), for stairs round a circle."""
    dx, dz = cx - x, cz - z
    if abs(dx) >= abs(dz):
        return '+x' if dx > 0 else '-x'
    return '+z' if dz > 0 else '-z'


BASE = octagon(BASE_W, BASE_CH)
SHAFT = octagon(SHAFT_W, SHAFT_CH)
BASE_WALL, SHAFT_WALL = ring4(BASE), ring4(SHAFT)
BASE_IN, SHAFT_IN = BASE - BASE_WALL, SHAFT - SHAFT_WALL
LANTERN = octagon(LANTERN_W, LANTERN_CH)
LANTERN_RING = ring4(LANTERN)
LANTERN_IN = LANTERN - LANTERN_RING
GALLERY = octagon(GALLERY_W, GALLERY_CH)
RAIL = ring4(GALLERY)
WELL = {(TX + dx, TZ + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
NEWEL = (TX, TZ)
ROOM = BASE_IN - WELL            # the 12 room cells round the well in stage 1 (= the stage 2 wall)

# well cells in walking order (anticlockwise seen from above, x right, z up the page)
LOOP = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
_L = LOOP[(LOOP.index(STAIR_START) + 1) % 8]
LADDER = (TX + _L[0], TZ + _L[1])                     # COUNT: ladder / hatch cell (edge after the start corner)
LADDER_WALL = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[_L]   # COUNT: wall it hangs on
LADDER_Y = range(STAIR_TOP, DECK_Y + 1)               # COUNT: rungs y 94..99 (the top rung in the hatch)


def helix():
    """The newel stair: [(x, y, z, kind, facing)] from the store floor to the
    top landing. kind 'tread' (a stair block facing the way up) or 'landing'
    (a full block on a corner, flush with the tread before it)."""
    i = LOOP.index(STAIR_START)
    level, out = F_STORE, []
    while level < STAIR_TOP:
        i = (i + 1) % 8
        dx, dz = LOOP[i]
        if dx and dz:                       # corner: landing at the current level
            out.append((TX + dx, level - 1, TZ + dz, 'landing', None))
        else:                               # edge: tread, travel toward the next cell
            nx, nz = LOOP[(i + 1) % 8]
            f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - dx, nz - dz)]
            out.append((TX + dx, level, TZ + dz, 'tread', f))
            level += 1
    # the corner after the last tread is the top landing, below the ladder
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
    if y < SETBACK_Y:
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


def T(dx, dz):
    """Cell relative to the tower centre."""
    return TX + dx, TZ + dz


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'rock': 'stone', 'rock_b': 'andesite', 'rock_c': 'cobblestone',
        'soil': 'dirt', 'bed': 'gravel',
        'tread': 'polished_andesite_stairs', 'landing': 'polished_andesite', 'newel': 'deepslate_bricks',
        'room_floor': 'spruce_planks', 'store_floor': 'smooth_stone', 'ladder': 'ladder',
        'deck': 'polished_diorite', 'deck_rail': 'stone_brick_wall',
        'corbel': 'deepslate_brick_stairs',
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
    for y in range(TOP, SETBACK_Y):                      # stage 1, y 70..84
        role = 'base' if y < TOP + PLINTH_ROWS else 'accent_b' if y == BAND_1 \
            else 'accent_a' if y == BAND_2 else 'wall'
        for x, z in BASE_WALL:
            c.put(x, y, z, role)
    gx, gz = face_cell(DOOR_SIDE, TOP)
    for x, z in octagon(SKIRT_W, SKIRT_CH) - BASE:       # plinth skirt (not at the door or cottage)
        if x == gx and z > gz or (COT_X0 <= x <= COT_X1 and COT_Z0 <= z <= COT_Z1):
            continue
        c.put(x, TOP, z, 'base_stairs', facing=to_centre(x, z))
    for x, z in BASE - SHAFT:                            # setback ledge
        c.put(x, LEDGE_Y, z, 'trim_stairs', facing=to_centre(x, z))
    for y in range(SETBACK_Y, DECK_Y):                   # stage 2, y 85..97
        role = 'accent_a' if y == BAND_3 else 'wall'
        for x, z in SHAFT_WALL:
            c.put(x, y, z, role)
    # gallery corbels (two rows) and deck
    y1, y2 = DECK_Y - 2, DECK_Y - 1
    for x, z in BASE - SHAFT:
        c.put(x, y1, z, 'corbel', facing=to_centre(x, z), half='top')
        c.put(x, y2, z, 'accent_b')
    for x, z in GALLERY - octagon(CORBEL_W, CORBEL_CH):
        c.put(x, y2, z, 'corbel', facing=to_centre(x, z), half='top')
    for x, z in GALLERY:
        c.put(x, DECK_Y, z, 'deck')
    for x, z in RAIL:                                    # railing
        c.put(x, F_LANTERN, z, 'deck_rail')

    # ---- floors (the well stays open: every well cell is stair or headroom) --
    for x, z in BASE_IN:
        c.put(x, F_STORE - 1, z, 'store_floor')
    for F in (F_KEEPER, F_WATCH):
        for x, z in ROOM:
            c.put(x, F - 1, z, 'room_floor')
    for x, z in LANTERN_IN:
        if (x, z) not in (NEWEL, LADDER):
            c.put(x, DECK_Y, z, 'lantern_floor')

    # ---- newel stair and ladder -----------------------------------------------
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
    for y in LADDER_Y:
        c.put(LADDER[0], y, LADDER[1], 'ladder', wall=LADDER_WALL)

    # ---- lantern room ------------------------------------------------------
    for x, z in LANTERN_RING:
        for y in range(F_LANTERN, ROOF_Y):
            c.put(x, y, z, 'glass')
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
            for y in range(F_WATCH + 1, F_WATCH + 1 + wh):
                c.put(x, y, z, 'glass')
    slits = slit_windows(c, hx)

    cottage(c)
    furnish(c)
    path(c)
    st.weather(w)

    walk, seen = walk_check(w)
    info = dict(helix=hx, slits=slits, walk=walk, seen=seen, count=len(w.blocks))
    return w, info


def roof(c):
    """Stepped cap: one row per stage, edge cells stairs rising to the
    centre, the inside solid; finial on top."""
    y = ROOF_Y
    for wdt, ch in ROOF_STAGES:
        cells = octagon(wdt, ch)
        edge = ring4(cells) if wdt > 1 else set()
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
    stair. Skipped where it would cut a band, the ledge, a door, the
    watch-room windows or a face covered by the cottage."""
    side_of = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
    no_rows = {BAND_1, BAND_2, BAND_3, LEDGE_Y, DECK_Y - 2, DECK_Y - 1}
    no_rows |= set(range(TOP, TOP + PLINTH_ROWS)) | set(range(F_WATCH + 1, F_WATCH + 1 + WATCH_WIN[1]))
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
                    or COT_X0 <= fx + dx <= COT_X1 + 1 and COT_Z0 - 1 <= fz + dz <= COT_Z1 + 1 \
                    and r < COT_RIDGE + 1:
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
    for x, z, h in ((-10, -9, 2), (-7, -14, 1), (3, -15, 2), (10, -14, 1), (14, -7, 2), (14, -3, 1)):
        for y in range(WATER_SURFACE - 1 - h + 1, WATER_SURFACE):
            c.put(x, y, z, 'boulder' if (x + y) % 2 else 'rock_b')
    for x, z, s in ((-11, 6, 1), (-5, 10, 2), (15, 7, 3), (19, 2, 4), (-14, 1, 5)):
        parts.tree(c, x, TOP, z, seed=s)


def cottage(c):
    """Keeper's cottage: stone walls, deepslate-tile gable roof (ridge along x)
    butting the tower's east flat, door to the land, inner door into the tower."""
    x0, x1, z0, z1 = COT_X0, COT_X1, COT_Z0, COT_Z1
    zm = TZ
    tower = BASE

    def free(x, y, z, role, **p):
        if (x, z) in tower and y < SETBACK_Y:
            return
        c.put(x, y, z, role, **p)

    for x in range(x0, x1 + 1):                          # floor
        for z in range(z0, z1 + 1):
            free(x, TOP - 1, z, 'cot_floor')
    for x in range(x0, x1 + 1):                          # walls
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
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
    for y in range(TOP, COT_RIDGE + 2):
        c.put(x1, y, zm, 'wall' if y > TOP else 'base')
    c.put(x1, COT_RIDGE + 2, zm, 'trim_slab')
    # doors and windows
    c.door(COT_DOOR_X, TOP, z1, facing='+z', hinge='left')
    c.put(COT_DOOR_X, TOP + 2, z1, 'feature')
    c.put(x0, TOP - 1, zm, 'cot_floor')                  # sill
    c.door(x0, TOP, zm, facing='+x', hinge='left')       # into the tower (through its east flat)
    for x in (x0 + 2, x1 - 1):
        for z in (z0, z1):
            if not (z == z1 and abs(x - COT_DOOR_X) < 1):
                c.put(x, TOP + 1, z, 'glass', axis='x')
    # inside (x x0+1 .. x1-1, z z0+1 .. z1-1); the row in front of the inner door stays clear
    c.put(x1 - 1, TOP, zm, 'smoker', facing='-x')
    c.put(x0 + 1, TOP, z0 + 1, 'crafting')
    c.put(x0 + 2, TOP, z0 + 1, 'barrel', facing='+y')
    c.put(x0 + 3, TOP, z0 + 1, 'chest', facing='+z')
    c.put(x0 + 4, TOP, z0 + 1, 'chest', facing='+z')
    c.put(x0 + 1, TOP, z1 - 1, 'table', half='top')
    c.put(x0 + 2, TOP, z1 - 1, 'chair', facing='+x')
    c.put(x0 + 1, TOP + 1, z1 - 1, 'lantern')
    # a lantern post by the door
    parts.lantern_post(c, COT_DOOR_X + 2, TOP, z1 + 1, h=2, post='timber_fence')


def furnish(c):
    """Rooms on the 12 cells round the well: store (barrels, chests), keeper's
    room (bed, chest, table, bookshelves), watch room (lectern, map table,
    chest). The cells where the stair meets each floor stay clear."""
    # store room F70: door cell (0, 2) and cottage-door cell (2, 0) clear
    y = F_STORE
    for dz in (-1, 0, 1):
        x, z = T(-2, dz)
        c.put(x, y, z, 'barrel', facing='+y')
        c.put(x, y + 1, z, 'barrel', facing='+y')
    for dx in (-1, 0):
        x, z = T(dx, -2)
        c.put(x, y, z, 'chest', facing='+z')
    for dx, dz in ((1, -2), (2, -1), (2, 1), (-1, 2)):
        x, z = T(dx, dz)
        c.put(x, y, z, 'barrel', facing='+y')
    x, z = T(1, 2)
    c.put(x, F_KEEPER - 2, z, 'lantern', hanging=True)
    # keeper's room F75: the stair arrives at (0, -1) / (1, -1); (0, -2), (1, -2), (2, -1) clear
    y = F_KEEPER
    fx, fz = T(-2, 1)
    c.world.bed(fx, y, fz, c.R('bedding_bed'), facing='-z')
    x, z = T(-2, -1)
    c.put(x, y, z, 'chest', facing='+x')
    x, z = T(-1, 2)
    c.put(x, y, z, 'table', half='top')
    c.put(x, y + 1, z, 'lantern')
    x, z = T(0, 2)
    c.put(x, y, z, 'chair', facing='+z')
    for dx, dz in ((1, 2), (2, 1)):
        x, z = T(dx, dz)
        c.put(x, y, z, 'bookshelf')
    x, z = T(-1, -2)
    c.put(x, y, z, 'barrel', facing='+y')
    # watch room F80: the stair arrives at (1, 0) / (1, 1); (2, 0), (2, 1), (1, 2) clear
    y = F_WATCH
    x, z = T(0, -2)
    c.put(x, y, z, 'lectern', facing='+z')
    x, z = T(-2, 0)
    c.put(x, y, z, 'map_table')
    x, z = T(-2, 1)
    c.put(x, y, z, 'chest', facing='+x')
    x, z = T(-1, 2)
    c.put(x, y, z, 'chair', facing='+z')


def path(c):
    """Dirt path from the land to the tower door, branch to the cottage door,
    lantern post at the tower door."""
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
PASSABLE = ('_door', 'ladder')


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def _ladder(w, x, y, z):
    b = w.get(x, y, z)
    return b is not None and b.name == 'ladder'


def walk_check(w):
    """Walk and climb from the path outside the tower door to the gallery
    deck, as a player without jumping: 2 clear rows at every step, a step up
    of one only onto a stair block or off a ladder, a step down of at most
    one, up and down a ladder rung by rung. Returns (route [(x, level, z)],
    every position reached) or raises AssertionError."""
    gx, gz = face_cell(DOOR_SIDE, TOP)
    dx, dz = FACE_DIR[DOOR_SIDE]
    start = (gx + dx, TOP, gz + dz)
    walk = GALLERY - LANTERN - RAIL

    def ok(x, L, z):
        under = w.get(x, L - 1, z)
        on_floor = under is not None and not under.name.endswith(PASSABLE) and under.name != 'water'
        return (on_floor or _ladder(w, x, L, z)) and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand at the door step {start}'
    prev = {start: None}
    q = deque([start])
    goal = None
    while q:
        p = q.popleft()
        x, L, z = p
        if L == F_LANTERN and (x, z) in walk and goal is None:
            goal = p
        climbing = _ladder(w, x, L, z)
        nxt = []
        if climbing:
            nxt += [(x, L + 1, z), (x, L - 1, z)]
        for ddx, ddz in N4:
            nx, nz = x + ddx, z + ddz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    up_stair = b is not None and b.name.endswith('_stairs')
                    if not (up_stair or climbing) or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                nxt.append((nx, nL, nz))
        for n in nxt:
            if n not in prev and ok(*n):
                prev[n] = p
                q.append(n)
    assert goal is not None, 'no route from the tower door to the gallery'
    route = []
    g = goal
    while g:
        route.append(g)
        g = prev[g]
    return route[::-1], set(prev)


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
