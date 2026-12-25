"""Butcher: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward): the
job site of a butcher villager, whose workstation is the smoker. It fits on
ONE 16 x 16 plot, the standard ward plot (one chunk; the user's Realm runs a
4-chunk simulation distance): everything above grade stands on the plot's
usable 12 x 12 (x, z 2..13) inside the 2-block gravel lane border.

  * The SHOP, at the front-west: a stone-brick house 7 x 7 under a 45-degree
    deepslate-tile gable whose gable end faces the street (ridge along z), a
    stone-flagged ground storey and a dark-oak loft. The shop front: an open
    window with a dark-oak stall board outside under a tiled pentice, sides of
    meat hung on chains over the board, a hanging sign; a dark-oak hoist beam
    out of the gable apex with a carcass on its chain. Inside: the cutting
    bench with meat hung over it, two chopping blocks with cleavers in them,
    cleavers and a knife in frames on the wall, the stair to the loft along
    the back wall and the stair down to the cold store along the west wall.
  * The LOFT: the butcher's bed (the only bed), a chest, barrels, a lantern
    from the ridge, gable windows front and back.
  * The COLD STORE: a cellar under the shop (walking level Y 89): a wall of
    packed ice, a blue-ice floor under two sides of meat on chains, barrels
    and chests, a soul lantern.
  * The SMOKEHOUSE, at the front-east: a taller rubble-stone room 5 x 7 under
    a hipped tile roof, sharing the shop's east wall. The SMOKER (the
    butcher's job block, the only one in the build) is raised on its hopper
    feed as the kitchen house's (input chest on a hopper pointing down into
    its top, fuel chest on a hopper into its side, a hopper under it emptying
    into an output chest). A campfire burns in a firebox in the east wall
    under a stone hood, on a hay bale so its smoke climbs the whole flue, and
    the flue rises in a chimney breast outside the wall to a stack above the
    roofs. Two dark-oak curing racks cross the room with sides of meat on
    chains in the smoke.
  * The BACK YARD behind both, walled, with a double gate onto the back lane
    (the way to the animal pens; the tie-in is thematic only): a woodpile of
    spruce logs (the fuel), a chopping block, hay, a stone water trough, a
    lantern on the gate wall.

The PLOT FRAME: x, z 0..15 from the plot's north-west corner. Looking at the
front: x runs left -> right along the front (east in game), y is up (world Y:
walking level 93 on the pad, grass at Y 92), z runs INTO the plot (south in
game): the shop door faces north onto the front lane.

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json, the 'light' colourway: polished-diorite accents, the
apothecary next door being dark) through its Roles resolver and the castlekit
Canvas / parts. Build-specific roles (the rubble mix, the ice, the meat, the
smoker feed, ...) are role overrides here; nothing in castlekit changes.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
    CHOSEN    a design decision for this module (no user number given)
The plot, its border, the usable 12 x 12 and the walking level Y 93 are the
user's plot rules (USER); the door to the north and the plot frame are the
brief's. Every other size is an ESTIMATE or CHOSEN.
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
from castlekit import Style, parts, Canvas           # noqa: E402

# ---------------------------------------------------------------- the plot
PLOT = 16               # USER: one 16 x 16 plot (one chunk), the standard ward plot
BORDER = 2              # USER: the 2-block lane border round every plot (gravel lane on the pad)
USABLE = (BORDER, PLOT - 1 - BORDER)    # USER: usable x, z 2..13 (12 x 12): everything above grade stays inside
GROUND = 93             # USER: walking level Y 93 on the plot pad (grass Y 92), as every plot module
SITE_X0, SITE_X1 = 0, PLOT - 1          # COUNT: ground drawn in the renders (x, z 0..15)
SITE_Z0, SITE_Z1 = 0, PLOT - 1          # COUNT

# ---------------------------------------------------------------- the shop (front-gabled, with a loft)
X0, X1 = 2, 8           # CHOSEN: shop x range (7 wide, walls 1 thick); x 8 is the wall shared with the smokehouse
Z0, Z1 = 3, 9           # CHOSEN: shop and smokehouse z range (7 deep); z 2 in front is the stall board and pentice
SHOP_ROWS = 4           # ESTIMATE: shop rows y 93..96 (4 clear under the loft floor)
F_LOFT = GROUND + SHOP_ROWS + 1         # COUNT: loft walking level 98 (floor y 97)
LOFT_ROWS = 2           # ESTIMATE: loft knee walls y 98..99
PLATE_Y = F_LOFT + LOFT_ROWS            # COUNT: roof springs at y 100 (eaves)
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of every wall
RIDGE_X = (X0 + X1) // 2                # COUNT: ridge over x 5 (odd width: one ridge row)
RIDGE_Y = PLATE_Y + (RIDGE_X - X0)      # COUNT: 45-degree gable, ridge y 103
VERGE = 1               # ESTIMATE: the gable roof runs one block past the front and back gables (z 2..10)
ROOF_Z = (Z0 - VERGE, Z1 + VERGE)       # COUNT: z 2..10

# ---------------------------------------------------------------- the smokehouse (hipped, taller room)
HX0, HX1 = X1, 12       # CHOSEN: smokehouse x 8..12 (5 wide, the shop's east wall shared); x 13 is the chimney breast
SMOKE_TOP = PLATE_Y - 1                 # COUNT: smokehouse walls y 93..99, one open room to the roof
HIP_RINGS = 2           # COUNT: rings of the hip (5 wide: the ridge ring 2 over x 10, z 5..7)
HIP_TOP = PLATE_Y + HIP_RINGS           # COUNT: hip ridge y 102

# the smoker on its hopper feed (the kitchen house's raised smoker), against the shared wall
SMOKER = (9, GROUND + 1, 5)             # CHOSEN: the smoker raised one, its face to +x (into the room)
OUT_CHEST = (9, GROUND, 4)              # COUNT: output chest, filled by the hopper under the smoker
FUEL = (9, GROUND + 1, 6)               # COUNT: fuel hopper into the smoker's side; fuel chest on it, a plinth under it
# the hearth: a campfire in a firebox in the east wall, under a stone hood, its flue in a breast outside
FIRE = (12, GROUND, 7)  # CHOSEN: campfire in the east wall's firebox (on a hay bale at y 92: a signal fire)
HOOD_Y = GROUND + 2     # ESTIMATE: hood of upside-down stairs at y 95 over the firebox mouth (x 11, z 6..8)
STACK = (11, 13, 6, 8)  # COUNT: 3 x 3 stack round the flue (12, 7) above the roof; the breast x 13 below it
CHIM_TOP = RIDGE_Y + 1  # COUNT: chimney top y 104, one above the shop's ridge
SMOKE_PUFFS = 3         # ESTIMATE (view only): render-only smoke puffs over the chimney top: subtle
# curing racks: dark-oak beams across the room at y 98 (ends in the walls), meat on chains under them
RACK_Y = GROUND + 5     # ESTIMATE: rack beams y 98, chains y 97, meat y 96 (3 clear rows under it)
RACKS = ((5, (10, 11)), (8, (9, 10)))   # CHOSEN: (z of the beam, x of each side of meat)
BACK_DOOR = (10, Z1)    # CHOSEN: smokehouse back door into the yard
SMOKE_DOOR = (X1, 7)    # CHOSEN: open doorway shop -> smokehouse through the shared wall
SLIT = (10, Z0)         # CHOSEN: barred slit (louvre) in the smokehouse front, y 95..96

# ---------------------------------------------------------------- shop front
DOOR_X = 3              # CHOSEN: shop door in the front wall (z 3)
WIN_X = (5, 7)          # CHOSEN: the open shop window x 5..7, y 94..95, over a stone sill
WIN_ROWS = (GROUND + 1, GROUND + 2)     # ESTIMATE
PENTICE_Y = GROUND + 3  # ESTIMATE: pentice (tile slabs) y 96 over x 2..8 at z 2, on stone brackets at its ends
SIGN_X = 4              # CHOSEN: hanging sign under the pentice between the door and the window
FRONT_MEAT = (5, 7)     # CHOSEN: sides of meat on chains over the ends of the stall board (y 94)
HOIST = (RIDGE_X, RIDGE_Y - 1)          # COUNT: hoist beam (5, 102) through the gable, out to z 2
HOIST_DROP = 1          # ESTIMATE: chain row under the hoist beam (y 101), the carcass at y 100 (over the loft window)
WEST_WIN_Z = 6          # CHOSEN: a ground-floor window in the west wall over the cellar stair

# ---------------------------------------------------------------- shop interior (x 3..7, z 4..8)
BENCH = ((5, 6), 5)     # CHOSEN: cutting bench x 5..6 at z 5 (dark-oak slab top), meat hung over it
CHOP = ((5, 7), (6, 7))  # CHOSEN: two chopping blocks, a cleaver (axe) in each
CLEAVERS = ((4, 'axe'), (5, 'axe'), (6, 'sword'))   # CHOSEN: (z, item) frames on the east wall at y 95
UP_X = 7                # CHOSEN: first tread of the loft stair (block y 93) along the back wall z 8, rising to -x
UP_Z = Z1 - 1           # COUNT: stair strip z 8
UP_TREADS = F_LOFT - GROUND             # COUNT: 5 treads, x 7..3, block y 93..97
HEADROOM = 3            # ESTIMATE: clear rows over every tread
RAILING_X = 4           # COUNT: railing on x 4 beside the cellar stair (z 5..7)

# ---------------------------------------------------------------- the cold store (cellar under the shop)
F_CELLAR = 89           # ESTIMATE: cellar walking level Y 89 (floor y 88), 3 clear rows to the shop floor (y 92)
CELLAR_ROWS = GROUND - 1 - F_CELLAR     # COUNT: 3 rows y 89..91
DOWN_X = 3              # CHOSEN: cellar stair along the west wall, from inside the door going +z
DOWN_Z0 = 5             # CHOSEN: first tread z 5 (block y 91), then z 6 (90), z 7 (89), landing z 8
DOWN_TREADS = GROUND - 1 - F_CELLAR     # COUNT: 3 treads
ICE_X = 7               # CHOSEN: wall of packed ice along x 7, z 4..7, y 89..91
COLD_MEAT = ((5, 5), (6, 6))            # CHOSEN: sides of meat on chains in the cold store (y 90), blue ice under
LIGHTS_MAX = 10         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle

# ---------------------------------------------------------------- the back yard
YARD_Z = (Z1 + 1, USABLE[1])            # COUNT: yard z 10..13 (walls on x 2, x 13 and z 13)
YARD_WALL_ROWS = 2      # ESTIMATE: a cobblestone row with a stone-brick wall coping
GATE_X = (6, 7)         # CHOSEN: double spruce gate in the back wall (z 13) onto the back lane
WOODPILE = (3, (10, 12), 2)             # CHOSEN: spruce logs along the west wall: x, z range, rows
YARD_CHOP = (5, 10)     # CHOSEN: chopping block in the yard
HAY = ((12, GROUND, 10), (11, GROUND, 10), (12, GROUND + 1, 10))   # CHOSEN: hay bales (fodder)
TROUGH = ((11, 12), 12)                 # CHOSEN: stone water trough x 11..12 at z 12, slab rim
GATE_LAMP = (8, GROUND + YARD_WALL_ROWS, Z1 + 4)   # COUNT: lantern on the wall top beside the gate (8, 95, 13)

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: shop interior x 3..7
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: shop interior z 4..8
SMOKE_X = (HX0 + 1, HX1 - 1)             # COUNT: smokehouse interior x 9..11


# ---------------------------------------------------------------- geometry
def roof_y(x):
    """Height of the gable roof's tile over column x (45 degrees, ridge x 5)."""
    return PLATE_Y + min(x - X0, X1 - x)


def up_flight():
    """[(x, y, z, facing)] of the loft stair, lowest first: block y GROUND ..
    F_LOFT - 1 along z 8, rising toward -x."""
    return [(UP_X - k, GROUND + k, UP_Z, '-x') for k in range(UP_TREADS)]


def down_flight():
    """[(x, y, z, facing)] of the cellar stair, highest first: block y
    GROUND - 2 .. F_CELLAR along x 3, going down toward +z (each tread faces
    -z, the way up)."""
    return [(DOWN_X, GROUND - 2 - k, DOWN_Z0 + k, '-z') for k in range(DOWN_TREADS)]


CELLAR_LANDING = (DOWN_X, F_CELLAR, DOWN_Z0 + DOWN_TREADS)   # COUNT: (3, 89, 8)


def stair_clear():
    """Cells that must stay empty: HEADROOM rows over every tread of both stairs."""
    return {(x, y + dy, z) for x, y, z, _ in up_flight() + down_flight() for dy in range(1, HEADROOM + 1)}


def hip_cells():
    """[(x, z, k)] of the smokehouse's hipped roof, k = ring from the eaves (0) in."""
    return [(x, z, min(x - HX0, HX1 - x, z - Z0, Z1 - z))
            for x in range(HX0, HX1 + 1) for z in range(Z0, Z1 + 1)]


def to_centre(x, z):
    """Facing up the hip toward its ridge (the dominant direction)."""
    cx, cz = (HX0 + HX1) / 2, (Z0 + Z1) / 2
    k = min(x - HX0, HX1 - x, z - Z0, Z1 - z)
    if min(x - HX0, HX1 - x) == k:
        return '+x' if x < cx else '-x'
    return '+z' if z < cz else '-z'


def in_stack(x, z):
    return STACK[0] <= x <= STACK[1] and STACK[2] <= z <= STACK[3]


FLUE = (FIRE[0], FIRE[2])               # COUNT: the flue column (12, 7)


def _hash(*a):
    return zlib.crc32(repr(a).encode()) % 100


# ---------------------------------------------------------------- build
def build(context=True):
    """Returns (World, info). context is accepted for symmetry with the
    other plot modules (nothing is drawn outside the plot either way)."""
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'rubble': 'cobblestone', 'rubble_stone': 'stone', 'rubble_andesite': 'andesite',
        'rubble_moss': 'mossy_stone_bricks',
        'shop_floor': 'smooth_stone', 'loft_floor': 'dark_oak_planks', 'smoke_floor': 'stone_bricks',
        'cellar_floor': 'stone_bricks', 'cellar_wall': 'cobblestone',
        'lintel': 'dark_oak_log', 'beam': 'dark_oak_log', 'board': 'dark_oak_slab', 'cut_bench': 'dark_oak_slab',
        'tread': 'dark_oak_stairs', 'cellar_tread': 'stone_brick_stairs', 'stringer': 'dark_oak_planks',
        'railing': 'spruce_fence', 'roof_slab': 'deepslate_tile_slab',
        'chop': 'stripped_oak_log', 'meat': 'nether_wart_block', 'hook': 'chain',
        'frame_item': 'item_frame', 'sign': 'spruce_hanging_sign',
        'smoker': 'smoker', 'hopper': 'hopper', 'chest': 'chest', 'barrel': 'barrel',
        'fire': 'campfire', 'ice': 'packed_ice', 'blue_ice': 'blue_ice',
        'soul_lantern': 'soul_lantern', 'butcher_bed': 'red_bed',
        'yard_gate': 'spruce_fence_gate', 'woodpile': 'spruce_log', 'trough': 'stone_bricks',
        'trough_rim': 'stone_brick_slab',
    })
    w = World()
    c = Canvas(w, roles=R)

    terrain(c)
    cellar(c)
    shop_walls(c)
    smokehouse_walls(c)
    gable_roof(c)
    hip_roof(c)
    chimney(c)
    shop_front(c)
    stairs(c)
    shop(c)
    loft(c)
    cold_store(c)
    smokehouse(c)
    yard(c)
    st.weather(w)

    walk, seen = walk_check(w)
    info = dict(walk=walk, seen=seen, count=len(w.blocks), up=up_flight(), down=down_flight())
    return w, info


def in_plot(x, z):
    return 0 <= x < PLOT and 0 <= z < PLOT


def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def terrain(c):
    """The plot's pad layer (y GROUND - 1): grass on the usable 12 x 12, the
    gravel lane in the 2-block border; a dirt path from the lane to the shop
    door."""
    for x in range(PLOT):
        for z in range(PLOT):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')
    for z in range(USABLE[0], Z0):
        c.put(DOOR_X, GROUND - 1, z, 'path')


def cellar(c):
    """The cold store's shell under the shop: cobblestone walls y 88..91 on
    the shop's wall line, a stone-brick floor y 88."""
    fy = F_CELLAR - 1
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(fy, GROUND - 1):
                    c.put(x, y, z, 'cellar_wall')
            else:
                c.put(x, fy, z, 'cellar_floor')


def _wall(c, x, z, y0, y1, mix=None):
    """A wall column: foundation course at y GROUND - 1, the plinth, then the
    wall (or the rubble mix)."""
    c.put(x, GROUND - 1, z, 'base')
    for y in range(y0, y1 + 1):
        if y < GROUND + PLINTH_ROWS:
            role = 'base'
        elif mix:
            role = mix[_hash(x, y, z) % len(mix)]
        else:
            role = 'wall'
        c.put(x, y, z, role)


def shop_walls(c):
    """Stone-brick walls y 93..99 (ground storey and loft knee walls) on a
    cobblestone plinth, the gable triangles front and back, a polished-diorite
    band at the loft floor, smooth-stone floor y 92 and dark-oak loft floor
    y 97; the door, windows and the doorway into the smokehouse."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                _wall(c, x, z, GROUND, PLATE_Y - 1)
                c.put(x, F_LOFT - 1, z, 'accent_a')            # band at the loft floor
            else:
                c.put(x, GROUND - 1, z, 'shop_floor')
                c.put(x, F_LOFT - 1, z, 'loft_floor')
    for z in (Z0, Z1):                                        # gable triangles
        for x in range(X0 + 1, X1):
            for y in range(PLATE_Y, roof_y(x)):
                c.put(x, y, z, 'wall')
    # the front: a dark-oak bressummer over the door and the shop window, the open window over a stone sill
    for x in range(X0 + 1, X1):
        c.put(x, GROUND + SHOP_ROWS - 1, Z0, 'lintel', axis='x')
    for x in range(WIN_X[0], WIN_X[1] + 1):
        for y in WIN_ROWS:
            c.remove(x, y, Z0)
    c.door(DOOR_X, GROUND, Z0, facing='-z', hinge='left')
    for z, y in ((WEST_WIN_Z, WIN_ROWS[0]), (WEST_WIN_Z, WIN_ROWS[1])):
        c.put(X0, y, z, 'glass', axis='z')
    for z in (Z0, Z1):                                        # loft gable windows
        for y in (F_LOFT, F_LOFT + 1):
            c.put(RIDGE_X, y, z, 'glass', axis='x')
    sx, sz = SMOKE_DOOR                                       # doorway into the smokehouse
    for y in (GROUND, GROUND + 1):
        c.remove(sx, y, sz)
    c.put(sx, GROUND + 2, sz, 'lintel', axis='z')


RUBBLE = ('rubble', 'rubble', 'rubble_stone', 'rubble_andesite', 'rubble_moss', 'wall')


def smokehouse_walls(c):
    """Rubble-stone walls y 93..99 (one tall room) with stone-brick corners
    and a sooty deepslate-brick band at the top; stone-brick floor y 92; the barred
    slit in the front and the back door."""
    for x in range(HX0 + 1, HX1 + 1):
        for z in range(Z0, Z1 + 1):
            if x == HX1 or z in (Z0, Z1):
                corner = x == HX1 and z in (Z0, Z1)
                _wall(c, x, z, GROUND, SMOKE_TOP, mix=None if corner else RUBBLE)
                c.put(x, SMOKE_TOP, z, 'accent_b')
            else:
                c.put(x, GROUND - 1, z, 'smoke_floor')
    sx, sz = SLIT
    for y in (GROUND + 2, GROUND + 3):
        c.put(sx, y, sz, 'bars')
    bx, bz = BACK_DOOR
    c.door(bx, GROUND, bz, facing='+z', hinge='right')
    c.put(bx, GROUND + 2, bz, 'lintel', axis='x')


def gable_roof(c):
    """The shop's 45-degree deepslate-tile gable, ridge along z over x 5,
    one block past the front and back gables (z 2..10): stairs up each slope,
    full tiles along the ridge; the dark-oak hoist beam through the front
    gable apex with a carcass on its chain."""
    for x in range(X0, X1 + 1):
        y = roof_y(x)
        for z in range(ROOF_Z[0], ROOF_Z[1] + 1):
            if x == RIDGE_X:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing='+x' if x < RIDGE_X else '-x')
    hx, hy = HOIST
    for z in (ROOF_Z[0], Z0):
        c.put(hx, hy, z, 'beam', axis='z')
    for k in range(1, HOIST_DROP + 1):
        c.put(hx, hy - k, ROOF_Z[0], 'hook')
    c.put(hx, hy - HOIST_DROP - 1, ROOF_Z[0], 'meat')


def hip_roof(c):
    """The smokehouse's hipped deepslate-tile roof, 45 degrees from the eaves
    (y 100) to a short ridge (y 102) over x 10, z 5..7; x 8 is the shop roof's
    eave (the valley between them, closed by a row of full tiles at x 9) and the
    stack takes its corner."""
    for z in range(Z0 + 1, Z1):                               # the valley against the shop roof: closed
        c.put(HX0 + 1, PLATE_Y, z, 'roof')
    for x, z, k in hip_cells():
        if x == HX0:
            continue                                          # the shop's eave stair is there
        y = PLATE_Y + k
        if in_stack(x, z) and (x != STACK[0] or z == FLUE[1]):
            continue                                          # the chimney stack
        if k == HIP_RINGS:
            c.put(x, y, z, 'roof')
        else:
            c.put(x, y, z, 'roof_stairs', facing=to_centre(x, z))


def chimney(c):
    """The hearth's chimney: a breast on x 13 (z 6..8) outside the east wall
    from the foundation, the flue (12, 7) open from the firebox to the top,
    closed on the room side above the hood by a stone column, a 3 x 3 stack
    above the roofs to y 104 with a deepslate-brick top band; the stone hood
    of upside-down stairs over the firebox mouth."""
    x0, x1, z0, z1 = STACK
    fx, fz = FLUE
    for z in range(z0, z1 + 1):                               # the breast (x 13), y 92..top
        c.put(x1, GROUND - 1, z, 'base')
        for y in range(GROUND, CHIM_TOP + 1):
            c.put(x1, y, z, 'base' if y < GROUND + PLINTH_ROWS else 'wall')
    for z in (z0, z1):                                        # the east wall goes on up as the stack
        for y in range(SMOKE_TOP + 1, CHIM_TOP + 1):
            c.put(fx, y, z, 'wall')
    for y in range(HOOD_Y + 1, CHIM_TOP + 1):                 # the flue's room side above the hood
        c.put(x0, y, fz, 'wall')
    for z in (z0, z1):                                        # the stack's west side over the hip
        for y in range(PLATE_Y + 2, CHIM_TOP + 1):
            c.put(x0, y, z, 'wall')
    for y in range(GROUND + 1, CHIM_TOP + 1):                 # the flue, open to the sky
        c.remove(fx, y, fz)
    for x in range(x0, x1 + 1):                               # top band
        for z in range(z0, z1 + 1):
            if (x, z) != FLUE:
                c.put(x, CHIM_TOP, z, 'accent_b')
    for z in range(z0, z1 + 1):                               # the hood
        c.put(x0, HOOD_Y, z, 'trim_stairs', facing='+x', half='top')
        if z != fz:
            c.put(x0, HOOD_Y + 1, z, 'wall')
    c.put(fx, GROUND - 1, fz, 'hay')                          # signal fire: the smoke climbs the whole flue
    c.put(fx, GROUND, fz, 'fire', facing='-x', lit=True)


def shop_front(c):
    """The pentice (deepslate-tile slabs) over the whole shop front at y 96
    on stone brackets; the dark-oak stall board under the open window with a
    joint of meat in a frame on it; sides of meat on chains over its ends;
    the hanging sign."""
    z = Z0 - 1
    for x in range(X0, X1 + 1):
        c.put(x, PENTICE_Y, z, 'roof_slab', half='bottom')
    for x in (X0, X1):
        c.put(x, PENTICE_Y - 1, z, 'trim_stairs', facing='+z', half='top')
    for x in range(WIN_X[0], WIN_X[1] + 1):
        c.put(x, GROUND, z, 'board', half='top')
    for x in FRONT_MEAT:
        c.put(x, PENTICE_Y - 1, z, 'hook')
        c.put(x, PENTICE_Y - 2, z, 'meat')
    mid = (WIN_X[0] + WIN_X[1]) // 2
    c.put(mid, GROUND + 1, z, 'frame_item', wall='-y', item='raw_meat')
    c.put(SIGN_X, PENTICE_Y - 1, z, 'sign', facing='-z')


def stairs(c):
    """The loft stair (dark oak) along the back wall, barrels and planks
    under its higher treads; the cellar stair (stone brick) along the west
    wall from just inside the door, on a cobblestone fill, a spruce railing
    beside it; the floors cut away over both."""
    keep = stair_clear()
    for p in keep:
        c.remove(*p)
    for x, y, z, f in up_flight():
        c.put(x, y, z, 'tread', facing=f, half='bottom')
        for yy in range(GROUND, y):
            c.put(x, yy, z, 'barrel' if yy < GROUND + 2 else 'stringer', **({'facing': '+y'} if yy < GROUND + 2 else {}))
    for x, y, z, f in down_flight():
        c.put(x, y, z, 'cellar_tread', facing=f, half='bottom')
        for yy in range(F_CELLAR, y):
            c.put(x, yy, z, 'cellar_wall')
    for x, y, z, _ in down_flight():
        c.put(RAILING_X, GROUND, z, 'railing')


def frame(c, x, y, z, wall, item):
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def shop(c):
    """The cutting bench (dark-oak slab top) with two sides of meat on chains
    over it and a chicken in a frame on it; two chopping blocks (stripped oak)
    with a cleaver in each; cleavers and a knife in frames on the east wall;
    a lantern from the loft floor."""
    (bx0, bx1), bz = BENCH
    for x in range(bx0, bx1 + 1):
        c.put(x, GROUND, bz, 'cut_bench', half='top')
        c.put(x, GROUND + SHOP_ROWS - 1, bz, 'hook')
        c.put(x, GROUND + SHOP_ROWS - 2, bz, 'meat')
    frame(c, bx1, GROUND + 1, bz, '-y', 'raw_chicken')
    for x, z in CHOP:
        c.put(x, GROUND, z, 'chop', axis='y')
        frame(c, x, GROUND + 1, z, '-y', 'axe')
    for z, item in CLEAVERS:
        frame(c, X1 - 1, GROUND + 2, z, '+x', item)
    c.put(6, GROUND + SHOP_ROWS - 1, 6, 'lantern', hanging=True)


def loft(c):
    """The butcher's loft: the bed (the only one) along the east knee wall,
    its head to the front gable; a chest and a barrel; a spruce railing and a
    chest round the stair opening; a lantern hung from the ridge."""
    y = F_LOFT
    c.world.bed(X1 - 1, y, INSIDE_Z[0] + 1, c.R('butcher_bed'), facing='-z')
    c.put(INSIDE_X[0], y, INSIDE_Z[0], 'chest', facing='+z')
    c.put(INSIDE_X[0] + 1, y, INSIDE_Z[0], 'barrel', facing='+y')
    for x in range(INSIDE_X[0] + 1, UP_X):
        c.put(x, y, UP_Z - 1, 'railing')
    c.put(UP_X, y, UP_Z, 'chest', facing='-x')
    c.put(RIDGE_X, RIDGE_Y - 1, 6, 'lantern', hanging=True)


BED = ((X1 - 1, INSIDE_Z[0] + 1), (X1 - 1, INSIDE_Z[0]))   # COUNT: bed foot (7, 5), head (7, 4) at y 98


def cold_store(c):
    """The cellar: a wall of packed ice along x 7, a blue-ice floor under two
    sides of meat on chains from the shop floor, barrels along the back wall,
    chests in the nook beside the stair and in the back corner, a soul
    lantern."""
    for z in range(INSIDE_Z[0], INSIDE_Z[1]):
        for y in range(F_CELLAR, GROUND - 1):
            c.put(ICE_X, y, z, 'ice')
    for x, z in COLD_MEAT:
        c.put(x, F_CELLAR - 1, z, 'blue_ice')
        c.put(x, GROUND - 2, z, 'hook')
        c.put(x, GROUND - 3, z, 'meat')
    for x in (5, 6):
        c.put(x, F_CELLAR, INSIDE_Z[1], 'barrel', facing='+y')
    c.put(5, F_CELLAR + 1, INSIDE_Z[1], 'barrel', facing='+y')
    c.put(ICE_X, F_CELLAR, INSIDE_Z[1], 'chest', facing='-x')
    c.put(DOWN_X, F_CELLAR, INSIDE_Z[0], 'chest', facing='+x')
    c.put(4, GROUND - 2, 6, 'soul_lantern', hanging=True)


def smokehouse(c):
    """The smoker on its hopper feed against the shared wall: output chest,
    a hopper under the smoker pointing into it, the smoker (lit, face into
    the room), a hopper pointing DOWN into its top with the input chest on
    it, a fuel hopper into its side with the fuel chest on it and a stone
    plinth under it. Two curing racks of dark-oak beams across the room with
    sides of meat on chains."""
    sx, sy, sz = SMOKER
    c.put(*OUT_CHEST, 'chest', facing='+x')
    c.put(sx, sy - 1, sz, 'hopper', facing='-z')              # pulls the cooked food out, into the output chest
    c.put(sx, sy, sz, 'smoker', facing='+x', lit=True)
    c.put(sx, sy + 1, sz, 'hopper', facing='down')            # raw food into the top (input slot)
    c.put(sx, sy + 2, sz, 'chest', facing='+x')
    fx, fy, fz = FUEL
    c.put(fx, fy, fz, 'hopper', facing='-z')                  # fuel into the side
    c.put(fx, fy + 1, fz, 'chest', facing='+x')
    c.put(fx, fy - 1, fz, 'wall')                             # plinth (not a hopper)
    for z, xs in RACKS:
        for x in range(HX0, HX1 + 1):
            c.put(x, RACK_Y, z, 'beam', axis='x')
        for x in xs:
            c.put(x, RACK_Y - 1, z, 'hook')
            c.put(x, RACK_Y - 2, z, 'meat')


def yard_wall_cells():
    """(x, z) of the yard's low wall: x 2 and x 13 (z 10..13) and the back on
    z 13, the gate left out."""
    za, zb = YARD_Z
    out = [(USABLE[0], z) for z in range(za, zb + 1)] + [(USABLE[1], z) for z in range(za, zb + 1)]
    out += [(x, zb) for x in range(USABLE[0] + 1, USABLE[1]) if x not in GATE_X]
    return out


def yard(c):
    """The walled back yard: the double spruce gate onto the back lane, a
    woodpile of spruce logs along the west wall, a chopping block with a
    cleaver, hay bales by the chimney breast, a stone water trough in the
    back corner, a lantern on the wall beside the gate, a dirt path from the
    smokehouse door to the gate."""
    g = GROUND - 1
    roles = ('base', 'rail')
    for x, z in yard_wall_cells():
        for k in range(YARD_WALL_ROWS):
            c.put(x, GROUND + k, z, roles[k])
    for x in GATE_X:
        c.put(x, GROUND, YARD_Z[1], 'yard_gate', facing='+z')
    bx, bz = BACK_DOOR
    for p in ((bx, bz + 1), (bx, bz + 2), (bx - 1, bz + 2), (bx - 2, bz + 2), (bx - 3, bz + 2),
              (GATE_X[0], bz + 3), (GATE_X[1], bz + 3)):
        c.put(p[0], g, p[1], 'path')
    wx, (wz0, wz1), rows = WOODPILE
    for z in range(wz0, wz1 + 1):
        for k in range(rows):
            c.put(wx, GROUND + k, z, 'woodpile', axis='z')
    x, z = YARD_CHOP
    c.put(x, GROUND, z, 'chop', axis='y')
    frame(c, x, GROUND + 1, z, '-y', 'axe')
    for p in HAY:
        c.put(*p, 'hay')
    (tx0, tx1), tz = TROUGH
    for x in range(tx0, tx1 + 1):
        c.put(x, g, tz, 'trough')
        c.put(x, GROUND, tz, 'water')
        c.put(x, GROUND, tz - 1, 'trough_rim', half='bottom')
    c.put(tx0 - 1, GROUND, tz, 'trough_rim', half='bottom')
    c.put(*GATE_LAMP, 'lantern')


def grass_cells(w):
    """(x, z) of the usable area where the grass shows: a grass block on the
    pad row with nothing on it."""
    out = set()
    for x in range(USABLE[0], USABLE[1] + 1):
        for z in range(USABLE[0], USABLE[1] + 1):
            b = w.get(x, GROUND - 1, z)
            if b is not None and b.name == 'grass_block' and w.get(x, GROUND, z) is None:
                out.add((x, z))
    return out


# ---------------------------------------------------------------- checks
PASSABLE = ('_door', 'item_frame', 'fence_gate')
NO_STAND = ('barrel', 'chest', 'cauldron', 'candle', 'campfire', 'smoker', 'hopper', 'water', 'chain',
            'stripped_oak_log', 'hay_block', 'nether_wart_block')
# villager job blocks: the smoker must be the only one (barrels, the fisherman's, are allowed: storage)
JOB_BLOCKS = ('smoker', 'blast_furnace', 'brewing_stand', 'cartography_table', 'cauldron', 'composter',
              'fletching_table', 'grindstone', 'lectern', 'loom', 'smithing_table', 'stonecutter')


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def _floor(b):
    """Can a player stand on top of block b (a full surface at the top of its cell)?"""
    if b is None or b.name.endswith(PASSABLE) or b.name in NO_STAND:
        return False
    if b.name.endswith(('_fence', '_wall', 'lantern', '_sign', '_bed', '_pane', 'iron_bars')):
        return False
    if b.name.endswith(('_slab', '_trapdoor')):
        return b.get('half') == 'top' and not b.get('open')
    return True


START = (DOOR_X, GROUND, 0)   # COUNT: where the walk checks start: on the lane in front of the door


def walk_check(w):
    """Walk from the lane in front of the shop door as a player without jumping:
    2 clear rows at every step (3 where a step up starts), a step up of one
    only onto a stair block, a step down of at most one; doors and gates are
    passable. Returns ({name: route from the lane}, every position reached)
    or raises AssertionError."""
    start = START

    def ok(x, L, z):
        if not in_plot(x, z):
            return False
        return _floor(w.get(x, L - 1, z)) and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand on the lane {start}'
    prev = {start: None}
    q = deque([start])
    while q:
        x, L, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    if b is None or not b.name.endswith('_stairs') or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                n = (nx, nL, nz)
                if n not in prev and ok(*n):
                    prev[n] = (x, L, z)
                    q.append(n)

    def route_to(goal_cells, level):
        goal = next((p for p in prev if p[1] == level and (p[0], p[2]) in goal_cells), None)
        assert goal is not None, f'no route from the lane to {sorted(goal_cells)[:3]}.. at {level}'
        out, g = [], goal
        while g:
            out.append(g)
            g = prev[g]
        return out[::-1]

    sx, sy, sz = SMOKER
    (bx, bz), _ = BED
    routes = {
        'behind the shop window': route_to({(x, Z0 + 1) for x in range(WIN_X[0], WIN_X[1] + 1)}, GROUND),
        'the smoker': route_to({(sx + 1, sz)}, GROUND),
        'the hearth': route_to({(STACK[0], FLUE[1])}, GROUND),
        'the bed': route_to({(bx - 1, bz), (bx - 1, bz - 1)}, F_LOFT),
        'the cold store': route_to({(5, INSIDE_Z[0]), (4, 6)}, F_CELLAR),
        'the yard': route_to({(YARD_CHOP[0] + 1, YARD_CHOP[1])}, GROUND),
        'out of the back gate': route_to({(GATE_X[0], YARD_Z[1] + 1)}, GROUND),
    }
    return routes, set(prev)


DIRV = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1), 'down': (0, -1, 0)}


def check_smoker(w):
    """Hopper rules (Java and Bedrock): a hopper pulls from the container
    above it and pushes toward its spout. Into a smoker: from the top =
    input slot, from a side = fuel slot; a hopper under the smoker pulls the
    output. Returns {'input': bool, 'output': bool, 'fuel': bool}."""
    s = SMOKER
    b = w.get

    def at(p, d=(0, 0, 0)):
        return b(p[0] + d[0], p[1] + d[1], p[2] + d[2])
    up, down = (s[0], s[1] + 1, s[2]), (s[0], s[1] - 1, s[2])
    h = at(up)
    out = {'input': bool(h and h.name == 'hopper' and h.get('facing') == 'down' and
                         at(up, (0, 1, 0)) is not None and at(up, (0, 1, 0)).name == 'chest')}
    h = at(down)
    ok = False
    if h and h.name == 'hopper':
        d = DIRV[h.get('facing')]
        tgt = at(down, d)
        ok = d[1] == 0 and tgt is not None and tgt.name == 'chest'
    out['output'] = ok
    fuel = False
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (s[0] + dx, s[1], s[2] + dz)
        h = at(q)
        if h and h.name == 'hopper':
            d = DIRV[h.get('facing')]
            if (q[0] + d[0], q[1] + d[1], q[2] + d[2]) == s:
                top, under = at(q, (0, 1, 0)), at(q, (0, -1, 0))
                fuel = top is not None and top.name == 'chest' and (under is None or under.name != 'hopper')
    out['fuel'] = fuel
    return out


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', check_smoker(w), {k: len(v) for k, v in info['walk'].items()},
          'steps from the lane;', len(grass_cells(w)), 'grass cells')
