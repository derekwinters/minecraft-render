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
Build-specific roles (rock, newel, lamp, ...) are role overrides here;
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
    sill     deepslate-brick row at y 99 under the glass (the lantern floor
             inside): the shaft runs straight up into the lantern, no gallery
    lantern  5-wide circle of glass panes, y 100..103, sea-lantern lamp on
             the newel, which rises through the stairwell opening; nothing
             outside the glass (no walkway, no railing)
    roof     slim stepped deepslate-tile cap 5, 3, 1 wide, y 104..106;
             finial y 107, top y 108 (38 above the clifftop)
The climb: a newel stair in a 3 x 3 well round a solid centre column. In
stage 1 the 12 cells round the well are the rooms; in stage 2 the well is the
whole inside. Edges are treads, corners are landings, rise 4 per turn, 3 clear
rows over every tread. Every flat section (the corner landings and the top
landing) is a top-half polished-andesite slab, not a full block (user: "Use
slabs instead of blocks for the flat sections of stairs so it doesn't feel as
cramped"): the walking level is the same, the underside is half a block
thinner, so there are 3.5 clear rows under every landing. Seven and a half turns (30 treads) carry it all the way
up through the lantern floor: the last turn arrives through a stairwell opening
in the 3 x 3 lantern room, onto a landing at the lantern floor (walking y 100).
The newel keeps rising through that opening as the lamp's column, so the lamp
stands beside the stair, not over it. The climb ends in the lantern room (the
user asked for no outward ring: no gallery walkway, no door in the glass).

Round-outline variant: build('round') keeps all of the above inside the
walls and swaps the exterior (the Outline object, ROUND_* constants): true
circles with a 3-block flat on every face, 9 wide (3-7-7-9-9-9-7-7-3) to 7
wide (3-5-7-7-7-5-3), walls filled solid 2 thick, a 7-wide glass lantern
flush with the shaft, a 7-5-3 cap; openings pass through the whole wall.
build() with no argument is the base design, unchanged.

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
LANTERN_W, LANTERN_CH = 5, 1    # ESTIMATE: lantern glass circle (3 x 3 inside), as the shaft
ROOF_STAGES = ((5, 1), (3, 0), (1, 0))   # ESTIMATE: slim cap, roof circles one row each, no overhang

# ---------------------------------------------------------------- tower heights (walking levels)
STOREY_RISE = 5         # ESTIMATE: floor to floor in stage 1 (4 clear rows under each 1-row floor)
F_STORE = TOP                          # COUNT: entry / store room = 70
F_KEEPER = F_STORE + STOREY_RISE       # COUNT: keeper's room = 75
F_WATCH = F_KEEPER + STOREY_RISE       # COUNT: watch room = 80
SETBACK_Y = F_WATCH + STOREY_RISE      # COUNT: first row of stage 2 = 85 (its wall is the watch-room ceiling)
SHAFT_ROWS = 14         # ESTIMATE: stage 2 rows, y 85..98 (sets the height)
SILL_Y = SETBACK_Y + SHAFT_ROWS        # COUNT: deepslate-brick sill under the glass, lantern floor inside = 99
F_LANTERN = SILL_Y + 1                 # COUNT: lantern room walking level = 100
FLOORS = (F_STORE, F_KEEPER, F_WATCH, F_LANTERN)
PLINTH_ROWS = 2         # ESTIMATE: cobblestone rows at the foot of stage 1
BAND_1 = F_WATCH - 1    # COUNT: deepslate-brick band = 79, at the watch-room floor
BAND_2 = SETBACK_Y - 1  # COUNT: polished-diorite band = 84, the top row of stage 1
BAND_3 = 92             # ESTIMATE: polished-diorite band half way up stage 2
LEDGE_Y = SETBACK_Y     # COUNT: setback ledge stairs = 85
LANTERN_ROWS = 4        # ESTIMATE: glass rows y 100..103
ROOF_Y = F_LANTERN + LANTERN_ROWS   # COUNT: first roof row = 104
LAMP_ROWS = 2           # ESTIMATE: sea lanterns stacked on the pedestal on the newel top (y 101, 102), chain above
FINIAL_Y = ROOF_Y + len(ROOF_STAGES)  # COUNT: finial block = 107, its top 38 above the clifftop
STAIR_RISE_PER_TURN = 4      # COUNT: 3 x 3 newel stair, 4 treads + 4 corner landings per turn
LANDING_HALF = 'top'    # USER: flat sections of the stair are slabs ("so it doesn't feel as cramped"); upper half keeps the walk level
STAIR_TOP = F_LANTERN   # COUNT: the stair runs all the way up: its top landing is the lantern floor, walking y 100
STAIR_TREADS = STAIR_TOP - F_STORE   # COUNT: 30 treads, 7.5 turns
STAIR_START = (-1, -1)  # ESTIMATE: corner of the well (relative to the centre) the stair starts on
SLIT_H = 2              # ESTIMATE: slit windows, 1 wide x 2 high, one per tread on its side's face
WATCH_WIN = (1, 2)      # ESTIMATE: watch-room windows on the four flats, width x height
DOOR_SIDE = '+z'        # ESTIMATE: tower door faces the land

# ---------------------------------------------------------------- keeper's cottage (east of the tower)
COT_X0, COT_X1 = 3, 9   # ESTIMATE: footprint x (7 long; west wall merges with the tower's east flat)
COT_Z0, COT_Z1 = TZ - 2, TZ + 2   # ESTIMATE: footprint z (5 deep)
COT_STONE_ROWS = 3      # ESTIMATE: cobblestone course + 2 stone-brick rows (y 70..72)
COT_RIDGE = TOP + COT_STONE_ROWS + (COT_Z1 - COT_Z0) // 2 + 1   # COUNT: ridge y = 76 (eaves y 73)
COT_DOOR_X = 6          # ESTIMATE: cottage door in the land-side wall
PATH_W = 2              # ESTIMATE: dirt path width
PATH_X = (0, 1)         # ESTIMATE: path from the land straight to the tower door
PATH_Z1 = LAND_DEPTH - 1     # COUNT: the path runs back to the end of the land

# ---------------------------------------------------------------- round-outline variant (exterior only)
# The user asked for "a second design that makes the exterior more circular.
# Interior can be the same but maybe have 3 blocks on the outer walls to make
# it more circular in appearance". Each footprint is given by its row widths
# (top row to bottom row, symmetric both ways), every cardinal face a 3-block
# flat (USER), the steps between them ESTIMATE. The walls are filled solid
# from the outer circle to the same interior as the base design, so they are
# 2 thick and every cell meets its neighbours edge to edge.
ROUND_BASE_ROWS = (3, 7, 7, 9, 9, 9, 7, 7, 3)            # ESTIMATE: stage 1, 9 wide round round the 5 x 5 rooms
ROUND_SHAFT_ROWS = (3, 5, 7, 7, 7, 5, 3)                 # ESTIMATE: stage 2, 7 wide round round the 3 x 3 well
ROUND_SKIRT_ROWS = (3, 7, 9, 9, 11, 11, 11, 9, 9, 7, 3)  # ESTIMATE: plinth skirt, 11 wide round
ROUND_LANTERN_ROWS = ROUND_SHAFT_ROWS                    # ESTIMATE: lantern 7 wide, flush with the shaft
ROUND_MULLIONS = False  # ESTIMATE: all glass, as the base; deepslate-brick mullions on the 4 diagonals were tried and read as a closed room
ROUND_ROOF_ROWS = ((3, 5, 7, 7, 7, 5, 3), (3, 5, 5, 5, 3), (3, 3, 3))   # ESTIMATE: cap 7, 5, 3 wide, top y 108 as the base
ROUND_COT_X0, ROUND_COT_X1 = 4, 10   # ESTIMATE: cottage moved 1 east to meet the 9-wide base's east flat (7 long)
ROUND_COT_DOOR_X = 7    # COUNT: cottage door in the middle of its land-side wall, as the base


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


N8 = N4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def ring8(cells):
    """Wall cells of a footprint, joined edge to edge: every cell with any of
    its 8 neighbours outside it (on the diagonals the ring steps, 2 cells)."""
    s = set(cells)
    return {(x, z) for x, z in s if any((x + dx, z + dz) not in s for dx, dz in N8)}


def circle(rows, cx=TX, cz=TZ):
    """Cells of a round footprint from its row widths (odd, top to bottom),
    centred on (cx, cz). The rows must be symmetric both ways (a true circle:
    the columns have the same widths as the rows)."""
    n = len(rows)
    h = n // 2
    out = {(cx - w // 2 + i, cz - h + r) for r, w in enumerate(rows) for i in range(w)}
    assert {(cx + (z - cz), cz + (x - cx)) for x, z in out} == out, f'not a circle: {rows}'
    return out


def profile(cells):
    """Row widths of a footprint, top row (smallest z) first."""
    zs = sorted({z for _, z in cells})
    return tuple(sum(1 for _, z in cells if z == r) for r in zs)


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
WELL = {(TX + dx, TZ + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
NEWEL = (TX, TZ)
ROOM = BASE_IN - WELL            # the 12 room cells round the well in stage 1 (= the stage 2 wall)


class Outline:
    """The tower's exterior plan: every footprint that differs between the
    base design and the round-outline variant. The inside (the well, the
    rooms, the stair, the lamp) is the same for both, so each stage's
    interior must be the base design's.

    base, shaft    stage 1 and stage 2 footprints (outer outline)
    base_in, shaft_in   their interiors (the walls are the rest, solid)
    skirt          plinth-skirt cells (outside base)
    lantern, lantern_in the lantern footprint and its inside; the ring
                   between is glass, except the mullion cells
    roof           footprint of each roof row, bottom up
    cot_x, cot_door_x   the cottage's x range and door x
    """

    def __init__(self, name, base, base_in, shaft, shaft_in, skirt, lantern, lantern_in, roof,
                 mullions=(), cot_x=(COT_X0, COT_X1), cot_door_x=COT_DOOR_X):
        assert base_in == BASE_IN and shaft_in <= base_in and WELL <= shaft_in, 'the interior must be the base design\'s'
        self.name = name
        self.base, self.base_in, self.base_wall = base, base_in, base - base_in
        self.shaft, self.shaft_in, self.shaft_wall = shaft, shaft_in, shaft - shaft_in
        self.skirt = skirt
        self.lantern, self.lantern_in, self.lantern_ring = lantern, lantern_in, lantern - lantern_in
        self.mullions = set(mullions)
        self.roof = list(roof)
        self.cot_x0, self.cot_x1 = cot_x
        self.cot_door_x = cot_door_x
        self.base_w = max(x for x, _ in base) - min(x for x, _ in base) + 1
        self.shaft_w = max(x for x, _ in shaft) - min(x for x, _ in shaft) + 1
        self.lantern_w = max(x for x, _ in lantern) - min(x for x, _ in lantern) + 1


BASE_OUTLINE = Outline(
    'base', BASE, BASE_IN, SHAFT, SHAFT_IN, octagon(SKIRT_W, SKIRT_CH) - BASE, LANTERN, LANTERN_IN,
    [octagon(wdt, ch) for wdt, ch in ROOF_STAGES])


def _round_outline():
    lantern = circle(ROUND_LANTERN_ROWS)
    ring = ring8(lantern)
    h = len(ROUND_LANTERN_ROWS) // 2
    # mullions: the outermost diagonal cell of each quarter of the lantern ring
    mull = {max((c for c in ring if (c[0] - TX) * sx > 0 and (c[1] - TZ) * sz > 0),
                key=lambda c: abs(c[0] - TX) + abs(c[1] - TZ) - abs(abs(c[0] - TX) - abs(c[1] - TZ)))
            for sx in (-1, 1) for sz in (-1, 1)}
    assert all(abs(x - TX) == abs(z - TZ) < h for x, z in mull), mull
    base = circle(ROUND_BASE_ROWS)
    return Outline(
        'round', base, BASE_IN, circle(ROUND_SHAFT_ROWS), WELL, circle(ROUND_SKIRT_ROWS) - base,
        lantern, lantern - ring, [circle(r) for r in ROUND_ROOF_ROWS], mullions=mull if ROUND_MULLIONS else (),
        cot_x=(ROUND_COT_X0, ROUND_COT_X1), cot_door_x=ROUND_COT_DOOR_X)


ROUND_OUTLINE = _round_outline()
OUTLINES = {'base': BASE_OUTLINE, 'round': ROUND_OUTLINE}

# well cells in walking order (anticlockwise seen from above, x right, z up the page)
LOOP = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def helix():
    """The newel stair: [(x, y, z, kind, facing)] from the store floor to the
    top landing in the lantern floor. kind 'tread' (a stair block facing the way up) or 'landing'
    (a top-half slab on a corner, its walking surface flush with the tread before it)."""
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
    # the corner after the last tread is the top landing, in the lantern floor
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


def wall_at(y, o=None):
    """(wall cells, interior cells, half width) of the tower stage at row y."""
    o = o or BASE_OUTLINE
    if y < SETBACK_Y:
        return o.base_wall, o.base_in, o.base_w // 2
    return o.shaft_wall, o.shaft_in, o.shaft_w // 2


FACE_DIR = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def face_cell(side, y, along=0, o=None):
    """Outer wall cell on the flat face `side` at row y, `along` cells off its centre."""
    _, _, h = wall_at(y, o)
    dx, dz = FACE_DIR[side]
    if dx:
        return TX + dx * h, TZ + along
    return TX + along, TZ + dz * h


def through(side, y, along=0, o=None):
    """The wall cells an opening on face `side` at row y passes through,
    outer face first, inward up to the interior (1 for the base design's
    1-thick walls, 2 for the round variant's)."""
    wall, _, _ = wall_at(y, o)
    dx, dz = FACE_DIR[side]
    x, z = face_cell(side, y, along, o)
    out = []
    while (x, z) in wall:
        out.append((x, z))
        x, z = x - dx, z - dz
    return out


def T(dx, dz):
    """Cell relative to the tower centre."""
    return TX + dx, TZ + dz


# ---------------------------------------------------------------- build
def build(outline='base'):
    """Returns (World, info). `outline` is 'base' (the default design) or
    'round' (the round-outline variant: same inside, round 2-thick walls)."""
    o = OUTLINES[outline] if isinstance(outline, str) else outline
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'rock': 'stone', 'rock_b': 'andesite', 'rock_c': 'cobblestone',
        'soil': 'dirt', 'bed': 'gravel',
        'tread': 'polished_andesite_stairs', 'landing': 'polished_andesite_slab', 'newel': 'deepslate_bricks',
        'room_floor': 'spruce_planks', 'store_floor': 'smooth_stone',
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
        for x, z in o.base_wall:
            c.put(x, y, z, role)
    gx, gz = face_cell(DOOR_SIDE, TOP, o=o)
    for x, z in o.skirt:                                 # plinth skirt (not at the door or cottage)
        if x == gx and z > gz or (o.cot_x0 <= x <= o.cot_x1 and COT_Z0 <= z <= COT_Z1):
            continue
        c.put(x, TOP, z, 'base_stairs', facing=to_centre(x, z))
    for x, z in o.base - o.shaft:                        # setback ledge
        c.put(x, LEDGE_Y, z, 'trim_stairs', facing=to_centre(x, z))
    for y in range(SETBACK_Y, SILL_Y + 1):               # stage 2, y 85..98, and the sill y 99
        role = 'accent_b' if y == SILL_Y else 'accent_a' if y == BAND_3 else 'wall'
        for x, z in o.shaft_wall:
            c.put(x, y, z, role)

    # ---- floors (the well stays open: every well cell is stair or headroom) --
    for x, z in o.base_in:
        c.put(x, F_STORE - 1, z, 'store_floor')
    for F in (F_KEEPER, F_WATCH):
        for x, z in ROOM:
            c.put(x, F - 1, z, 'room_floor')
    for x, z in o.lantern_in:                            # the stair's headroom cuts the opening
        if (x, z) != NEWEL:
            c.put(x, SILL_Y, z, 'lantern_floor')

    # ---- newel stair -----------------------------------------------------------
    for y in range(F_STORE, SILL_Y + 1):
        c.put(TX, y, TZ, 'newel')
    hx = helix()
    for x, y, z, kind, f in hx:
        if kind == 'tread':
            c.put(x, y, z, 'tread', facing=f, half='bottom')
        else:
            c.put(x, y, z, 'landing', half=LANDING_HALF)   # upper slab: walk level as a full block, thinner underneath
    for p in keep:                                       # nothing in the headroom
        c.remove(*p)

    # ---- lantern room ------------------------------------------------------
    for x, z in o.lantern_ring:                          # glass, deepslate-brick mullions (round variant)
        for y in range(F_LANTERN, ROOF_Y):
            c.put(x, y, z, 'accent_b' if (x, z) in o.mullions else 'glass')
    c.put(TX, F_LANTERN, TZ, 'pedestal')
    for k in range(LAMP_ROWS):
        c.put(TX, F_LANTERN + 1 + k, TZ, 'lamp')
    for y in range(F_LANTERN + 1 + LAMP_ROWS, ROOF_Y):
        c.put(TX, y, TZ, 'chain')
    roof(c, o)

    # ---- openings (through the whole wall: glass or door in the outer cell) --
    openings = []
    door = through(DOOR_SIDE, TOP, o=o)
    gx, gz = door[0]
    for x, z in door:
        c.put(x, TOP - 1, z, 'store_floor')                   # door sill
    c.door(gx, TOP, gz, facing=DOOR_SIDE, hinge='left')       # tower door
    for x, z in door[1:]:                                     # passage through a thick wall
        for y in (TOP, TOP + 1):
            c.remove(x, y, z)
    c.put(gx, TOP + 2, gz, 'feature')
    openings.append(('door', DOOR_SIDE, TOP, 2, door))
    # watch-room windows on the four flats
    ww, wh = WATCH_WIN
    for side in FACE_DIR:
        for a in range(-(ww // 2), ww // 2 + 1):
            cells = through(side, F_WATCH, a, o)
            for y in range(F_WATCH + 1, F_WATCH + 1 + wh):
                glaze(c, cells, y)
            openings.append(('window', side, F_WATCH + 1, wh, cells))
    slits = slit_windows(c, hx, o)
    openings += [('slit', side, y, SLIT_H, cells) for side, y, cells in slits]

    openings.append(cottage(c, o))
    furnish(c)
    path(c, o)
    st.weather(w)

    walk, seen = walk_check(w, o)
    info = dict(helix=hx, slits=[s[:2] for s in slits], walk=walk, seen=seen, count=len(w.blocks),
                outline=o, openings=openings)
    return w, info


def glaze(c, cells, y):
    """Glass in the outer cell of an opening at row y, the rest of the wall
    depth cleared (a deep reveal in the round variant's 2-thick wall)."""
    c.put(cells[0][0], y, cells[0][1], 'glass')
    for x, z in cells[1:]:
        c.remove(x, y, z)


def roof(c, o=None):
    """Stepped cap: one row per stage, edge cells stairs rising to the
    centre, the inside solid; finial on top."""
    o = o or BASE_OUTLINE
    y = ROOF_Y
    for cells in o.roof:
        wdt = max(x for x, _ in cells) - min(x for x, _ in cells) + 1
        edge = ring4(cells) if wdt > 1 else set()
        for x, z in cells:
            if (x, z) in edge and wdt > 3 or (wdt == 3 and (x, z) != (TX, TZ)):
                c.put(x, y, z, 'roof_stairs', facing=to_centre(x, z))
            else:
                c.put(x, y, z, 'roof')
        y += 1
    c.put(TX, y, TZ, 'finial')


def slit_windows(c, hx, o=None):
    """A 1 x SLIT_H glass slit on the flat face behind every tread, at the
    height of the player on it: the slits climb round the tower with the
    stair. Skipped where it would cut a band, the ledge, a door, the
    watch-room windows or a face covered by the cottage. Returns
    [(side, first row, wall cells it passes through)]."""
    o = o or BASE_OUTLINE
    side_of = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
    no_rows = {BAND_1, BAND_2, BAND_3, LEDGE_Y}
    no_rows |= set(range(TOP, TOP + PLINTH_ROWS)) | set(range(F_WATCH + 1, F_WATCH + 1 + WATCH_WIN[1]))
    out = []
    for x, y, z, kind, _ in hx:
        if kind != 'tread':
            continue
        side = side_of[(x - TX, z - TZ)]
        rows = range(y + 1, y + 1 + SLIT_H)
        if any(r in no_rows or r >= SILL_Y for r in rows):
            continue
        if wall_at(rows[0], o)[2] != wall_at(rows[-1], o)[2]:
            continue
        depth = through(side, rows[0], o=o)
        ok = True
        for r in rows:
            for fx, fz in depth:
                b = c.get(fx, r, fz)
                if b is None or b.name.endswith('_door'):
                    ok = False
            fx, fz = depth[0]
            dx, dz = FACE_DIR[side]
            if c.get(fx + dx, r, fz + dz) is not None \
                    or o.cot_x0 <= fx + dx <= o.cot_x1 + 1 and COT_Z0 - 1 <= fz + dz <= COT_Z1 + 1 \
                    and r < COT_RIDGE + 1:
                ok = False
        if not ok:
            continue
        for r in rows:
            glaze(c, depth, r)
        out.append((side, rows[0], depth))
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


def cottage(c, o=None):
    """Keeper's cottage: stone walls, deepslate-tile gable roof (ridge along x)
    butting the tower's east flat, door to the land, inner door into the tower
    (through the whole wall). Returns the inner door as an opening."""
    o = o or BASE_OUTLINE
    x0, x1, z0, z1 = o.cot_x0, o.cot_x1, COT_Z0, COT_Z1
    zm = TZ
    tower = o.base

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
    dx_ = o.cot_door_x
    c.door(dx_, TOP, z1, facing='+z', hinge='left')
    c.put(dx_, TOP + 2, z1, 'feature')
    c.put(x0, TOP - 1, zm, 'cot_floor')                  # sill
    c.door(x0, TOP, zm, facing='+x', hinge='left')       # into the tower (through its east flat)
    inner = through('+x', TOP, o=o)
    assert inner[0] == (x0, zm), (inner, x0)
    for x, z in inner[1:]:                               # passage through a thick wall
        c.put(x, TOP - 1, z, 'store_floor')
        for y in (TOP, TOP + 1):
            c.remove(x, y, z)
    for x in (x0 + 2, x1 - 1):
        for z in (z0, z1):
            if not (z == z1 and abs(x - dx_) < 1):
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
    parts.lantern_post(c, dx_ + 2, TOP, z1 + 1, h=2, post='timber_fence')
    return ('cottage door', '+x', TOP, 2, inner)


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


def path(c, o=None):
    """Dirt path from the land to the tower door, branch to the cottage door,
    lantern post at the tower door."""
    o = o or BASE_OUTLINE
    gx, gz = face_cell(DOOR_SIDE, TOP, o=o)
    cells = set()
    for x in PATH_X:
        for z in range(gz + 1, PATH_Z1 + 1):
            cells.add((x, z))
    for x in range(PATH_X[1] + 1, o.cot_door_x + 2):
        for z in (gz + 1, gz + 2):
            cells.add((x, z))
    for z in range(COT_Z1 + 1, gz + 1):
        for x in (o.cot_door_x - 1, o.cot_door_x, o.cot_door_x + 1):
            cells.add((x, z))
    for x, z in cells:
        if c.is_role(x, TOP - 1, z, 'pad') and c.get(x, TOP, z) is None:
            c.put(x, TOP - 1, z, 'path')
    parts.lantern_post(c, PATH_X[0] - 1, TOP, gz + 1, h=2, post='timber_fence')


# ---------------------------------------------------------------- checks
PASSABLE = ('_door',)


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def walk_check(w, o=None):
    """Walk from the path outside the tower door up the stair into the
    lantern room, as a player without jumping: 2 clear rows at every step
    (3 at the cell a step up starts from), a step up of one only onto a stair
    block, a step down of at most one. Returns (route [(x, level, z)],
    every position reached) or raises AssertionError."""
    o = o or BASE_OUTLINE
    gx, gz = face_cell(DOOR_SIDE, TOP, o=o)
    dx, dz = FACE_DIR[DOOR_SIDE]
    start = (gx + dx, TOP, gz + dz)
    walk = o.lantern_in - {NEWEL}

    def ok(x, L, z):
        under = w.get(x, L - 1, z)
        on_floor = under is not None and not under.name.endswith(PASSABLE) and under.name != 'water'
        return on_floor and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand at the door step {start}'
    prev = {start: None}
    q = deque([start])
    goal = None
    while q:
        p = q.popleft()
        x, L, z = p
        if L == F_LANTERN and (x, z) in walk and goal is None:
            goal = p
        nxt = []
        for ddx, ddz in N4:
            nx, nz = x + ddx, z + ddz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    up_stair = b is not None and b.name.endswith('_stairs')
                    if not up_stair or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                nxt.append((nx, nL, nz))
        for n in nxt:
            if n not in prev and ok(*n):
                prev[n] = p
                q.append(n)
    assert goal is not None, 'no route from the tower door to the lantern room'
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
        else:
            assert b.name.endswith('_slab') and b.props.get('half') == LANDING_HALF, (x, y, z, b)
        for dy in range(1, STAIR_RISE_PER_TURN):
            assert w.get(x, y + dy, z) is None, f'headroom over {(x, y, z)}'
    return sum(1 for h in hx if h[3] == 'tread')


if __name__ == '__main__':
    w, info = build(sys.argv[1] if len(sys.argv) > 1 else 'base')
    print(len(w.blocks), 'blocks;', check_helix(w), 'treads;', len(info['walk']), 'steps door -> lantern room;',
          len(info['slits']), 'slits')
