"""Tavern: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward): a
drinking and lodging house on flat ground. A grey stone ground storey (the
taproom, the bar and the hearth) over a stone cellar full of barrels, and a
jettied timber-and-plaster upper storey of guest rooms off a corridor, under a
steep deepslate-tile gable roof with a stone chimney on the west gable.
Looking at the front: x runs left -> right along the front, y is up, z runs
INTO the building (z = 0 is the stone front face plane; the upper storey
juts out one block in front of it, to z = -1).

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json) through its Roles resolver and the castlekit Canvas / parts.
Build-specific roles (plaster, frame, counter, ...) are role overrides here;
nothing in castlekit changes.

The building (x 0..16, z 0..10 stone; the upper storey z -1..11):
    cellar     y 58..62 (floor blocks y 58, walking y 59, 4 clear rows under the
               taproom floor): barrel racks round the walls and a double rack
               down the middle, chests, lanterns hung from the ceiling
    ground     y 63..68: spruce floor y 63, walking y 64; cobblestone plinth,
               stone-brick walls (weathered as the style), a polished-diorite
               band at y 68. Taproom with three tables and benches, a hearth in
               the west wall, the bar counter (x 11) with stools, and behind it
               the back bar: barrels, brewing stands, cauldron, chest, kitchen
    jetty      y 69: the upper floor, its dark-oak sill beams jutting one block
               out over the front and the back on dark-oak corbels
    upper      y 70..73: timber frame (dark-oak posts, sill and plate) with
               calcite plaster infill; three guest rooms at the front and two
               at the back off a corridor, the stair hall at the back-west
    roof       45-degree deepslate-tile gable, ridge along x at y 81, eaves at the
               plate (y 74) one block out past the jetty; plastered gables
    chimney    3 wide outside the west wall, up from the hearth to y 82, a
               campfire between two slabs on top (y 83)
The stairs: one straight spruce flight along the back wall (z 8..9) rises
west from the taproom (x 8) to the upper floor (top tread x 3, landing x 2);
the cellar flight (stone-brick stairs) runs down east UNDER it from the same
landing cell x 2 (a scissor stair), so the two share one 2-wide strip.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
The issue gave no measurements: every size here is an ESTIMATE.
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, parts, Canvas           # noqa: E402

# ---------------------------------------------------------------- the site
GROUND = 64             # ESTIMATE: walking level outside and in the taproom (grass at y 63); parameter
SOIL_DEPTH = 7          # ESTIMATE: dirt rows under the grass (y 56..62), deeper than the cellar floor
SITE_X0, SITE_X1 = -7, 23    # ESTIMATE: context ground x range (31 wide)
SITE_Z0, SITE_Z1 = -10, 17   # ESTIMATE: context ground z range (front yard 10 deep, back yard 6)

# ---------------------------------------------------------------- footprint
X0, X1 = 0, 16          # ESTIMATE: stone storey x range (17 wide, walls 1 thick)
Z0, Z1 = 0, 10          # ESTIMATE: stone storey z range (11 deep)
JETTY = 1               # ESTIMATE: the upper storey juts this far out over the front and the back

# ---------------------------------------------------------------- heights (walking levels)
CELLAR_ROWS = 4         # ESTIMATE: clear rows in the cellar (y 59..62)
F_CELLAR = GROUND - CELLAR_ROWS - 1     # COUNT: cellar walking level = 59 (floor blocks y 58)
STONE_ROWS = 5          # ESTIMATE: stone storey rows y 64..68 (5 clear under the upper floor)
F_UPPER = GROUND + STONE_ROWS + 1       # COUNT: upper floor walking level = 70 (floor / jetty y 69)
UPPER_ROWS = 4          # ESTIMATE: upper storey wall rows y 70..73
PLATE_Y = F_UPPER + UPPER_ROWS          # COUNT: wall plate and ceiling y 74
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of the stone storey
BAND_Y = GROUND + STONE_ROWS - 1        # COUNT: polished-diorite band y 68, the top stone row
ROOF_OVERHANG = 1       # ESTIMATE: eaves one block past the jetty
EAVE_Z0 = Z0 - JETTY - ROOF_OVERHANG    # COUNT: front eave row z = -2
EAVE_Z1 = Z1 + JETTY + ROOF_OVERHANG    # COUNT: back eave row z = 12
RIDGE_Z = (EAVE_Z0 + EAVE_Z1) // 2      # COUNT: ridge row z = 5
RIDGE_Y = PLATE_Y + (RIDGE_Z - EAVE_Z0)   # COUNT: 45-degree roof, ridge y = 81
VERGE = 1               # ESTIMATE: roof runs one block past each gable

# ---------------------------------------------------------------- frame and openings
POSTS_X = (0, 6, 11, 16)     # ESTIMATE: upper-storey posts on the front and back (the room partitions)
POSTS_Z = (-1, 4, 7, 11)     # ESTIMATE: upper-storey posts on the gable walls
DOOR_X = 5              # ESTIMATE: front door (taproom)
BACK_DOOR_X = 13        # ESTIMATE: back door (kitchen, behind the bar)
WIN_H = 2               # ESTIMATE: window height, both storeys
WIN_FRONT = (2, 3, 8, 9, 13, 14)        # ESTIMATE: ground-floor front window columns
WIN_BACK = (9, 10)                      # ESTIMATE: ground-floor back window columns
WIN_WEST = (2, 8)                       # ESTIMATE: ground-floor west windows (z)
WIN_EAST = (4, 8)                       # ESTIMATE: ground-floor east windows (z)
UP_WIN_FRONT = (3, 8, 9, 13, 14)        # ESTIMATE: upper front windows (x), one or two per room
UP_WIN_BACK = (4, 5, 10, 14)            # ESTIMATE: upper back windows (x): stair hall, rooms D and E
UP_WIN_WEST = (1, 2, 9)                 # ESTIMATE: upper west windows (z): room A, stair hall
UP_WIN_EAST = (1, 2, 5, 6, 9)           # ESTIMATE: upper east windows (z): room C, corridor end, room E

# ---------------------------------------------------------------- hearth and chimney
HEARTH_Z = 5            # ESTIMATE: firebox in the west wall, middle of the taproom side
CHIMNEY_X = X0 - 1      # COUNT: the stack stands against the west wall outside, x = -1
CHIMNEY_Z = (HEARTH_Z - 1, HEARTH_Z + 1)   # COUNT: 3 wide, z 4..6
CHIMNEY_TOP = RIDGE_Y + 1               # COUNT: last stack row y 82, one above the ridge; campfire y 83

# ---------------------------------------------------------------- the bar
BAR_X = 11              # ESTIMATE: counter line
BAR_Z = (1, 6)          # ESTIMATE: counter z 1..6 (6 long); the gap at z 7 leads behind the bar
STOOL_Z = (2, 5)        # ESTIMATE: bar stools at x 10, z 2..5
BACKBAR_X = 15          # COUNT: the back bar along the east wall inside

# ---------------------------------------------------------------- taproom tables (x, z0, z1): table cells, benches both sides along x
TABLES = ((3, 2, 3), (7, 2, 3), (4, 5, 6))   # ESTIMATE

# ---------------------------------------------------------------- the stairs (scissor: up flight over the cellar flight)
STAIR_Z = (8, 9)        # ESTIMATE: 2-wide stair strip along the back wall
UP_X = 8                # ESTIMATE: first tread of the up flight (block y 64); it rises toward -x
UP_TREADS = F_UPPER - GROUND             # COUNT: 6 treads, x 8..3, rise 1 per block
LANDING_X = UP_X - UP_TREADS             # COUNT: upper landing x = 2 (also the top of the cellar flight)
CELLAR_TREADS = GROUND - F_CELLAR - 1    # COUNT: 4 treads, x 3..6, block y 62..59, then the cellar floor at x 7
HEADROOM = 3            # ESTIMATE: clear rows over every tread (2 to walk, 1 more to step up)

# ---------------------------------------------------------------- upper floor plan
FRONT_ROOM_Z = (Z0 - JETTY + 1, 3)       # COUNT/ESTIMATE: front rooms z 0..3 (4 deep)
CORRIDOR_Z = (5, 6)     # ESTIMATE: corridor along x (2 wide); partition walls at z 4 and z 7
FRONT_WALL_Z, BACK_WALL_Z = 4, 7         # COUNT: corridor partition lines
FRONT_ROOMS = ((1, 5), (7, 10), (12, 15))   # ESTIMATE: rooms A, B, C (x ranges); partitions x 6, x 11
BACK_ROOMS = ((9, 11), (13, 15))         # ESTIMATE: rooms D, E (x ranges, z 8..10); partitions x 8, x 12
FRONT_DOORS = (3, 8, 13)                 # ESTIMATE: room doors in the z 4 partition
BACK_DOORS = (10, 14)                    # ESTIMATE: room doors in the z 7 partition
HALL_X = (1, 7)         # COUNT: stair hall at the back-west, x 1..7, z 7..10 (no partition at z 7)

# ---------------------------------------------------------------- entrance
SIGN_X = 7              # ESTIMATE: hanging sign on a fence arm right of the door
SIGN_Y = GROUND + 2     # ESTIMATE: sign block y 66 (arm y 67): head height clear under it
PATH_X = (4, 6)         # ESTIMATE: 3-wide dirt path from the front of the site to the door
LIGHTS_MAX = 24         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: interior x 1..15
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: ground / cellar interior z 1..9
UP_Z = (Z0 - JETTY, Z1 + JETTY)          # COUNT: upper storey walls z -1 and 11


def roof_y(z):
    """Roof row height over row z (eaves at the plate, 45 degrees to the ridge)."""
    return RIDGE_Y - abs(z - RIDGE_Z)


def up_flight():
    """[(x, y, z)] of the up-flight treads (both z), lowest first: block y
    GROUND .. F_UPPER-1, rising toward -x."""
    return [(UP_X - k, GROUND + k, z) for k in range(UP_TREADS) for z in STAIR_Z]


def cellar_flight():
    """[(x, y, z)] of the cellar-flight treads (both z), highest first: block
    y GROUND-2 .. F_CELLAR, going down toward +x from the landing x."""
    return [(LANDING_X + 1 + k, GROUND - 2 - k, z) for k in range(CELLAR_TREADS) for z in STAIR_Z]


def stair_clear():
    """Cells that must stay empty: HEADROOM rows over every tread."""
    keep = set()
    for x, y, z in up_flight() + cellar_flight():
        for dy in range(1, HEADROOM + 1):
            keep.add((x, y + dy, z))
    return keep


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'soil': 'dirt',
        'floor_boards': 'spruce_planks', 'ceiling': 'spruce_planks', 'partition': 'calcite',
        'cellar_floor': 'smooth_stone', 'frame': 'dark_oak_log', 'plaster': 'calcite',
        'corbel': 'dark_oak_stairs', 'counter': 'stripped_spruce_log', 'table': 'dark_oak_slab',
        'bench': 'dark_oak_stairs',
        'tread': 'spruce_stairs', 'cellar_tread': 'stone_brick_stairs', 'stringer': 'spruce_planks',
        'rack': 'spruce_slab', 'rack_post': 'spruce_fence', 'room_door': 'spruce_door',
        'sign': 'spruce_hanging_sign', 'arm': 'spruce_fence', 'railing': 'spruce_fence',
        'barrel': 'barrel', 'chest': 'chest', 'brewing': 'brewing_stand', 'cauldron': 'cauldron',
        'smoker': 'smoker', 'furnace': 'furnace', 'crafting': 'crafting_table', 'cake': 'cake',
        'candle': 'candle', 'fire': 'campfire', 'hearth': 'deepslate_bricks',
        'bed_a': 'red_bed', 'bed_b': 'blue_bed', 'bed_c': 'green_bed', 'bed_d': 'white_bed',
    })
    w = World()
    c = Canvas(w, roles=R)

    terrain(c)
    cellar(c)
    ground_storey(c)
    upper_storey(c)
    roof(c)
    chimney(c)
    stairs(c)
    taproom(c)
    bar(c)
    guest_rooms(c)
    entrance(c)
    st.weather(w)

    walk, seen = walk_check(w)
    info = dict(walk=walk, seen=seen, count=len(w.blocks), up=up_flight(), down=cellar_flight())
    return w, info


def terrain(c):
    """Flat grass with dirt below; the cellar is dug out of it."""
    for x in range(SITE_X0, SITE_X1 + 1):
        for z in range(SITE_Z0, SITE_Z1 + 1):
            c.put(x, GROUND - 1, z, 'pad')
            for y in range(GROUND - 1 - SOIL_DEPTH, GROUND - 1):
                c.put(x, y, z, 'soil')
    for x, z, s in ((-4, 14, 1), (20, 15, 2), (21, -7, 3)):
        parts.tree(c, x, GROUND, z, seed=s)


def cellar(c):
    """Stone cellar under the whole stone storey: walls y 58..63, smooth-stone
    floor y 58, dark-oak beams under the taproom floor, barrel racks."""
    c.clear(X0, F_CELLAR - 1, Z0, X1, GROUND - 1, Z1)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            edge = x in (X0, X1) or z in (Z0, Z1)
            if edge:
                for y in range(F_CELLAR - 1, GROUND):
                    c.put(x, y, z, 'base' if y in (F_CELLAR - 1, GROUND - 1) else 'wall')
            else:
                c.put(x, F_CELLAR - 1, z, 'cellar_floor')
    # beams under the taproom floor (axis z), clear of the cellar flight
    keep = stair_clear()
    for bx in (4, 8, 12):
        for z in range(INSIDE_Z[0], INSIDE_Z[1] + 1):
            if (bx, GROUND - 2, z) not in keep and not (bx < LANDING_X + CELLAR_TREADS + 2 and z in STAIR_Z):
                c.put(bx, GROUND - 2, z, 'beam', axis='z')
    # barrel racks: 2 barrels high with a spruce-slab shelf on top (y 61)
    racks = set()
    racks |= {(1, z) for z in range(1, 7)}                 # west wall, short of the stair foot
    racks |= {(x, 1) for x in range(2, 15)}                # front wall
    racks |= {(15, z) for z in range(1, 8)}                # east wall
    racks |= {(x, 9) for x in range(9, 15)}                # back wall, east of the stair foot
    racks |= {(x, z) for x in range(4, 13) for z in (4, 5)}   # double rack down the middle
    for x, z in racks:
        c.put(x, F_CELLAR, z, 'barrel', facing='+y')
        c.put(x, F_CELLAR + 1, z, 'barrel', facing='+y')
        c.put(x, F_CELLAR + 2, z, 'rack', half='bottom')
    for z in (8, 9):                                       # chests by the east wall
        c.put(15, F_CELLAR, z, 'chest', facing='-x')
    for x, z in ((6, 2), (10, 7)):                         # hung from the taproom floor
        c.put(x, GROUND - 2, z, 'lantern', hanging=True)


def ground_storey(c):
    """Stone walls y 64..68, spruce floor y 63, the jetty / upper floor y 69."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(GROUND, GROUND + STONE_ROWS):
                    role = 'base' if y < GROUND + PLINTH_ROWS else 'accent_a' if y == BAND_Y else 'wall'
                    c.put(x, y, z, role)
            else:
                c.put(x, GROUND - 1, z, 'floor_boards')
    # windows (glass panes, WIN_H high from y 65)
    for y in range(GROUND + 1, GROUND + 1 + WIN_H):
        for x in WIN_FRONT:
            c.put(x, y, Z0, 'glass', axis='x')
        for x in WIN_BACK:
            c.put(x, y, Z1, 'glass', axis='x')
        for z in WIN_WEST:
            c.put(X0, y, z, 'glass', axis='z')
        for z in WIN_EAST:
            c.put(X1, y, z, 'glass', axis='z')
    # doors with a chiseled block over them
    c.door(DOOR_X, GROUND, Z0, facing='-z', hinge='left')
    c.put(DOOR_X, GROUND + 2, Z0, 'feature')
    c.door(BACK_DOOR_X, GROUND, Z1, facing='+z', hinge='right')
    c.put(BACK_DOOR_X, GROUND + 2, Z1, 'feature')
    # upper floor / jetty y 69: sill beams round the edge, boards inside
    y = F_UPPER - 1
    for x in range(X0, X1 + 1):
        for z in range(UP_Z[0], UP_Z[1] + 1):
            if z in UP_Z:
                c.put(x, y, z, 'frame', axis='x')
            elif x in (X0, X1):
                c.put(x, y, z, 'frame', axis='z')
            else:
                c.put(x, y, z, 'floor_boards')
    # corbels under the jetty at the posts (upside-down stairs, back to the wall)
    for x in POSTS_X:
        c.put(x, y - 1, UP_Z[0], 'corbel', facing='+z', half='top')
        c.put(x, y - 1, UP_Z[1], 'corbel', facing='-z', half='top')


def upper_storey(c):
    """Timber-framed walls y 70..73 (posts, plaster infill), plate and
    ceiling y 74, the partitions, doors and windows."""
    zf, zb = UP_Z
    for y in range(F_UPPER, PLATE_Y):
        for x in range(X0, X1 + 1):
            for z in (zf, zb):
                c.put(x, y, z, 'frame' if x in POSTS_X else 'plaster')
        for z in range(zf + 1, zb):
            for x in (X0, X1):
                c.put(x, y, z, 'frame' if z in POSTS_Z else 'plaster')
    for x in range(X0, X1 + 1):                          # plate
        for z in (zf, zb):
            c.put(x, PLATE_Y, z, 'frame', axis='x')
    for z in range(zf + 1, zb):
        for x in (X0, X1):
            c.put(x, PLATE_Y, z, 'frame', axis='z')
        for x in range(X0 + 1, X1):
            c.put(x, PLATE_Y, z, 'ceiling')
    # partitions (calcite plaster, as the outer infill)
    for y in range(F_UPPER, PLATE_Y):
        for x in range(X0 + 1, X1):
            c.put(x, y, FRONT_WALL_Z, 'partition')
            if x >= BACK_ROOMS[0][0] - 1:
                c.put(x, y, BACK_WALL_Z, 'partition')
        for x in (FRONT_ROOMS[0][1] + 1, FRONT_ROOMS[1][1] + 1):
            for z in range(zf + 1, FRONT_WALL_Z):
                c.put(x, y, z, 'partition')
        for x in (BACK_ROOMS[0][0] - 1, BACK_ROOMS[1][0] - 1):
            for z in range(BACK_WALL_Z + 1, zb):
                c.put(x, y, z, 'partition')
    for x in FRONT_DOORS:
        c.door(x, F_UPPER, FRONT_WALL_Z, role='room_door', facing='-z', hinge='left')
    for x in BACK_DOORS:
        c.door(x, F_UPPER, BACK_WALL_Z, role='room_door', facing='+z', hinge='left')
    # windows
    for y in range(F_UPPER + 1, F_UPPER + 1 + WIN_H):
        for x in UP_WIN_FRONT:
            c.put(x, y, zf, 'glass', axis='x')
        for x in UP_WIN_BACK:
            c.put(x, y, zb, 'glass', axis='x')
        for z in UP_WIN_WEST:
            c.put(X0, y, z, 'glass', axis='z')
        for z in UP_WIN_EAST:
            c.put(X1, y, z, 'glass', axis='z')
    # railing round the stairwell opening on the upper floor
    for x in range(LANDING_X + 2, UP_X):
        c.put(x, F_UPPER, BACK_WALL_Z, 'railing')
    # corridor lanterns, hung from the ceiling
    for x in (4, 12):
        c.put(x, PLATE_Y - 1, CORRIDOR_Z[0], 'lantern', hanging=True)


def roof(c):
    """45-degree deepslate-tile gable, ridge along x; plastered gable ends
    with a centre post; the chimney stack keeps its cells."""
    for z in range(EAVE_Z0, EAVE_Z1 + 1):
        y = roof_y(z)
        f = '+z' if z < RIDGE_Z else '-z' if z > RIDGE_Z else None
        for x in range(X0 - VERGE, X1 + VERGE + 1):
            if x == CHIMNEY_X and CHIMNEY_Z[0] <= z <= CHIMNEY_Z[1]:
                continue
            if f is None:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing=f)
    for x in (X0, X1):                                    # gable ends
        for z in range(UP_Z[0] + 1, UP_Z[1]):
            for y in range(PLATE_Y + 1, roof_y(z)):
                c.put(x, y, z, 'frame' if z == RIDGE_Z else 'plaster', **({'axis': 'y'} if z == RIDGE_Z else {}))
    for y in (PLATE_Y + 3, PLATE_Y + 4):                  # small window in the east gable
        for z in (RIDGE_Z - 1, RIDGE_Z + 1):
            c.put(X1, y, z, 'glass', axis='z')


def chimney(c):
    """Stack outside the west wall from the ground to y 82, the firebox in
    the wall at the hearth, a campfire between slabs on top."""
    z0, z1 = CHIMNEY_Z
    for y in range(GROUND - 1, CHIMNEY_TOP + 1):
        for z in range(z0, z1 + 1):
            c.put(CHIMNEY_X, y, z, 'base' if y < GROUND + PLINTH_ROWS else 'wall')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, z0, 'trim_slab')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, z1, 'trim_slab')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, HEARTH_Z, 'fire', facing='+x')
    # firebox: the west wall opened 1 x 2 at the hearth, deepslate-brick back and jambs
    c.put(X0, GROUND, HEARTH_Z, 'fire', facing='+x')
    c.remove(X0, GROUND + 1, HEARTH_Z)
    for z in (HEARTH_Z - 1, HEARTH_Z + 1):
        for y in (GROUND, GROUND + 1):
            c.put(X0, y, z, 'hearth')
    c.put(X0, GROUND + 2, HEARTH_Z, 'hearth')
    for z in (HEARTH_Z - 1, HEARTH_Z, HEARTH_Z + 1):
        c.put(X0 + 1, GROUND - 1, z, 'hearth')                       # hearthstone
        c.put(X0 + 1, GROUND + 2, z, 'trim_stairs', facing='-x', half='top')   # mantel


def stairs(c):
    """Up flight (spruce) along the back wall with plank stringers under its
    low end; the cellar flight (stone brick) under it on a cobblestone fill;
    the floor cut away over both; a railing round the taproom opening."""
    keep = stair_clear()
    for x, y, z in up_flight():
        c.put(x, y, z, 'tread', facing='-x', half='bottom')
        for yy in range(GROUND, y):                     # closed under its low end
            if (x, yy, z) not in keep and c.get(x, GROUND - 1, z) is not None:
                c.put(x, yy, z, 'stringer')
    for x, y, z in cellar_flight():
        c.put(x, y, z, 'cellar_tread', facing='-x', half='bottom')
        for yy in range(F_CELLAR, y):
            c.put(x, yy, z, 'base')
    for p in keep:
        c.remove(*p)
    for x, y, z in up_flight():                         # stringers only where the floor stays
        if c.get(x, GROUND - 1, z) is None:
            for yy in range(GROUND, y):
                c.remove(x, yy, z)
    for x in range(LANDING_X + 1, LANDING_X + CELLAR_TREADS + 1):   # railing on the taproom side
        if c.get(x, GROUND - 1, STAIR_Z[0]) is None:
            c.put(x, GROUND, STAIR_Z[0] - 1, 'railing')


def taproom(c):
    """Tables with benches, candles on them, lanterns from the ceiling."""
    y = GROUND
    for x, z0, z1 in TABLES:
        for z in range(z0, z1 + 1):
            c.put(x, y, z, 'table', half='top')
            c.put(x - 1, y, z, 'bench', facing='-x')
            c.put(x + 1, y, z, 'bench', facing='+x')
        c.put(x, y + 1, z0, 'candle')
    for x, z in ((3, 3), (7, 3), (4, 6), (13, 4)):
        c.put(x, F_UPPER - 2, z, 'lantern', hanging=True)


def bar(c):
    """Counter (stripped spruce logs) with stools; behind it the back bar:
    barrels, brewing stands, cauldron, chest; the kitchen by the back door."""
    y = GROUND
    for z in range(BAR_Z[0], BAR_Z[1] + 1):
        c.put(BAR_X, y, z, 'counter', axis='z')
    for z in range(STOOL_Z[0], STOOL_Z[1] + 1):
        c.put(BAR_X - 1, y, z, 'bench', facing='-x')
    c.put(BAR_X, y + 1, 3, 'cake')
    c.put(BAR_X, y + 1, 5, 'brewing')
    x = BACKBAR_X
    for z in (1, 2, 6, 7):
        c.put(x, y, z, 'barrel', facing='+y')
        c.put(x, y + 1, z, 'barrel', facing='+y')
    c.put(x, y, 3, 'brewing')
    c.put(x, y, 4, 'cauldron', level=3)
    c.put(x, y, 5, 'brewing')
    c.put(x, y, 8, 'chest', facing='-x')
    c.put(x, y, 9, 'smoker', facing='-x')
    c.put(14, y, 9, 'furnace', facing='-z')
    c.put(12, y, 9, 'crafting')
    c.put(12, y, 1, 'barrel', facing='+y')


def guest_rooms(c):
    """A bed, a chest and a candle in each of the five rooms."""
    y = F_UPPER
    zf = FRONT_ROOM_Z[0]
    beds = ('bed_a', 'bed_b', 'bed_c', 'bed_d', 'bed_a')
    rooms = room_cells()
    for i, (x0, x1) in enumerate(FRONT_ROOMS):
        bx = x0 if i != 2 else x1                     # bed against an outer or partition wall
        c.world.bed(bx, y, zf + 1, c.R(beds[i]), facing='-z')
        cx = bx + 1 if bx == x0 else bx - 1
        c.put(cx, y, zf, 'chest', facing='+z')
        c.put(cx, y + 1, zf, 'candle')
    zb = UP_Z[1] - 1
    for i, (x0, x1) in enumerate(BACK_ROOMS):
        bx = x1
        c.world.bed(bx, y, zb - 1, c.R(beds[3 + i]), facing='+z')
        c.put(x0, y, zb, 'chest', facing='-z')
        c.put(x0, y + 1, zb, 'candle')
    return rooms


def room_cells():
    """{name: set of (x, z) floor cells} of the five guest rooms."""
    out = {}
    for name, (x0, x1) in zip('ABC', FRONT_ROOMS):
        out[name] = {(x, z) for x in range(x0, x1 + 1) for z in range(FRONT_ROOM_Z[0], FRONT_ROOM_Z[1] + 1)}
    for name, (x0, x1) in zip('DE', BACK_ROOMS):
        out[name] = {(x, z) for x in range(x0, x1 + 1) for z in range(BACK_WALL_Z + 1, UP_Z[1])}
    return out


def entrance(c):
    """Dirt path to the door, a lantern hung under the jetty over the door,
    the hanging sign on a fence arm, lantern posts at the path."""
    for x in range(PATH_X[0], PATH_X[1] + 1):
        for z in range(SITE_Z0, Z0):
            c.put(x, GROUND - 1, z, 'path')
    for z in range(Z1 + 1, SITE_Z1 + 1):                 # back path from the kitchen door
        c.put(BACK_DOOR_X, GROUND - 1, z, 'path')
    c.put(DOOR_X, F_UPPER - 2, UP_Z[0], 'lantern', hanging=True)
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 1, 'arm')
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 2, 'arm')
    c.put(SIGN_X, SIGN_Y, Z0 - 2, 'sign', facing='-x')
    for x in (PATH_X[0] - 1, PATH_X[1] + 1):
        parts.lantern_post(c, x, GROUND, Z0 - 5, h=2, post='timber_fence')


# ---------------------------------------------------------------- checks
PASSABLE = ('_door',)
NO_STAND = ('stripped_spruce_log', 'barrel', 'chest', 'cauldron', 'brewing_stand', 'cake', 'candle',
            'campfire', 'crafting_table', 'furnace', 'smoker')


def furniture_cells():
    """(x, y, z) of the taproom tables, benches and bar stools: not floor
    (a player could hop onto them, but no route should need to)."""
    out = set()
    for x, z0, z1 in TABLES:
        for z in range(z0, z1 + 1):
            out |= {(x - 1, GROUND, z), (x, GROUND, z), (x + 1, GROUND, z)}
    out |= {(BAR_X - 1, GROUND, z) for z in range(STOOL_Z[0], STOOL_Z[1] + 1)}
    return out


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def walk_check(w):
    """Walk from the path outside the front door as a player without jumping:
    2 clear rows at every step (3 where a step up starts), a step up of one
    only onto a stair block, a step down of at most one; doors are passable.
    Returns (route door -> every guest room and the cellar as {name: route},
    every position reached) or raises AssertionError."""
    start = (DOOR_X, GROUND, Z0 - 1)
    furniture = furniture_cells()

    def ok(x, L, z):
        if not (SITE_X0 <= x <= SITE_X1 and SITE_Z0 <= z <= SITE_Z1):
            return False
        under = w.get(x, L - 1, z)
        on_floor = under is not None and not under.name.endswith(PASSABLE) \
            and not under.name.endswith(('_fence', '_wall', 'lantern', '_sign')) \
            and under.name not in NO_STAND and (x, L - 1, z) not in furniture
        return on_floor and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand at the door step {start}'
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
        assert goal is not None, f'no route from the front door to {sorted(goal_cells)[:3]}.. at {level}'
        out, g = [], goal
        while g:
            out.append(g)
            g = prev[g]
        return out[::-1]

    routes = {name: route_to(cells, F_UPPER) for name, cells in room_cells().items()}
    cellar_cells = {(x, z) for x in range(INSIDE_X[0], INSIDE_X[1] + 1)
                    for z in range(INSIDE_Z[0], INSIDE_Z[1] + 1)}
    routes['cellar'] = route_to(cellar_cells, F_CELLAR)
    routes['behind the bar'] = route_to({(x, z) for x in range(BAR_X + 1, BACKBAR_X)
                                         for z in range(BAR_Z[0], BAR_Z[1] + 1)}, GROUND)
    return routes, set(prev)


def check_flights(w):
    """Every tread a stair facing the way up (-x), each one a rise of one
    from the last, HEADROOM clear rows over every tread. Returns the number
    of treads on each flight (up, cellar)."""
    for flight in (up_flight(), cellar_flight()):
        for x, y, z in flight:
            b = w.get(x, y, z)
            assert b is not None and b.name.endswith('_stairs') and b.get('facing') == '-x', (x, y, z, b)
            for dy in range(1, HEADROOM + 1):
                assert w.get(x, y + dy, z) is None, f'headroom over {(x, y, z)}: {w.get(x, y + dy, z)}'
    ups = sorted({(x, y) for x, y, _ in up_flight()}, key=lambda p: p[1])
    downs = sorted({(x, y) for x, y, _ in cellar_flight()}, key=lambda p: -p[1])
    for (xa, ya), (xb, yb) in zip(ups, ups[1:]):
        assert (xa - xb, yb - ya) == (1, 1), (xa, ya, xb, yb)
    for (xa, ya), (xb, yb) in zip(downs, downs[1:]):
        assert (xb - xa, ya - yb) == (1, 1), (xa, ya, xb, yb)
    return len(ups), len(downs)


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', check_flights(w), 'treads (up, cellar);',
          {k: len(v) for k, v in info['walk'].items()}, 'steps from the door')
