"""Tavern: the build itself (constants + build()), on ONE plot.

A standalone module in the greymantle style (NOT part of the castle ward): a
drinking and lodging house on ONE whole 16 x 16 plot. Everything above grade
stands on the usable 12 x 12 inside the 2-block gravel lane, with a small
lawn left on the plot: a front lawn (z 2..4) with the path and the lantern
posts, and a 1-wide grass strip down each side and along the back.

A grey stone ground storey (the taproom, the bar and the hearth) over a
stone cellar of barrels, and a timber-and-plaster upper storey of guest rooms
off a corridor, jettied one block out over the front, under a steep
deepslate-tile gable roof with a stone chimney on the west gable.
Looking at the front: x runs left -> right along the front, y is up, z runs
INTO the building (the stone front face is at z = 5; the upper storey juts
out one block in front of it, to z = 4).

The PLOT FRAME: x 0..15, z 0..15 from the plot's north-west corner, x east,
y world Y, z south: the front door faces north onto the lane.

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json) through its Roles resolver and the castlekit Canvas / parts.
Build-specific roles (plaster, frame, counter, ...) are role overrides here;
nothing in castlekit changes.

The building (stone x 3..12, z 5..12; the upper storey z 4..12):
    cellar     Y 87..92 (floor blocks Y 87, walking Y 88, 4 clear rows under the
               taproom floor), under the stone storey only: barrel racks round
               the walls and down the middle, chests, lanterns hung from the
               taproom floor
    ground     Y 93..97: spruce floor Y 92, walking Y 93; cobblestone plinth,
               stone-brick walls (weathered as the style), a polished-diorite
               band at Y 97. Taproom with two tables and benches, a hearth in
               the west wall, the bar counter (x 9) with stools, and behind it
               the back bar along the east wall: barrels, a brewing stand, a
               cauldron, a smoker
    jetty      Y 98: the upper floor, its dark-oak sill beam jutting one block
               out over the front on dark-oak corbels
    upper      Y 99..102: timber frame (dark-oak posts, sill and plate) with
               calcite plaster infill; three guest rooms at the front off a
               corridor at the back, the stairwell along the back wall
    roof       45-degree deepslate-tile gable, ridge along x at Y 108, eaves at
               the plate (Y 103) one block out past the jetty and the back wall
               (z 3 and z 13), one block of verge past each gable (x 2, x 13)
    chimney    3 wide outside the west wall (x 2), up from the hearth to Y 109,
               a campfire between two slabs on top (Y 110)
The stairs: one straight spruce flight along the back wall (z 11) rises west
from the taproom (x 10) to the upper floor (top tread x 5, landing x 4); the
cellar flight (stone-brick stairs) runs down east UNDER it from the same
landing cell x 4 (a scissor stair), so the two share one 1-wide strip.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
The plot rules (one 16 x 16 plot, the 2-block lane border, the walking level
Y 93) and "one plot, with a small amount of lawn" are the user's (USER);
every other size is an ESTIMATE.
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

NAME = 'tavern'

# ---------------------------------------------------------------- the plot
PLOT = 16               # USER: the tavern fits on ONE plot, 16 x 16 (one chunk), as every plot module
BORDER = 2              # USER: the 2-block lane border round every plot (gravel lane on the pad)
GROUND = 93             # USER: walking level Y 93 on the plot pad (grass / gravel Y 92), as every plot module
LANE_CLEAR = 4          # ESTIMATE: nothing over the lane below GROUND + 4 (here nothing over it at all)
SITE_X, SITE_Z = PLOT, PLOT                  # USER: one whole plot, 16 x 16
USABLE_X = (BORDER, SITE_X - 1 - BORDER)     # USER: usable x 2..13 (12)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)     # USER: usable z 2..13 (12)
SITE_X0, SITE_X1 = 0, SITE_X - 1             # COUNT: the plot's x range 0..15 (the context ground)
SITE_Z0, SITE_Z1 = 0, SITE_Z - 1             # COUNT: the plot's z range 0..15
LAWN_MIN = 0.15         # USER ("a small amount of lawn"), share ESTIMATE: at least 15 % of the usable cells stay open grass

# ---------------------------------------------------------------- footprint
X0, X1 = 3, 12          # ESTIMATE: stone storey x range (10 wide): the chimney (x 2) and the verges (x 2, x 13) on the usable edge
Z0, Z1 = 5, 12          # ESTIMATE: stone storey z range (8 deep): front lawn z 2..4, back wall flush under the eaves (z 13)
JETTY = 1               # ESTIMATE: the upper storey juts this far out over the FRONT (the back wall is flush)

# ---------------------------------------------------------------- heights (walking levels)
CELLAR_ROWS = 4         # ESTIMATE: clear rows in the cellar (Y 88..91)
F_CELLAR = GROUND - CELLAR_ROWS - 1     # COUNT: cellar walking level = 88 (floor blocks Y 87)
STONE_ROWS = 5          # ESTIMATE: stone storey rows Y 93..97 (5 clear under the upper floor)
F_UPPER = GROUND + STONE_ROWS + 1       # COUNT: upper floor walking level = 99 (floor / jetty Y 98)
UPPER_ROWS = 4          # ESTIMATE: upper storey wall rows Y 99..102
PLATE_Y = F_UPPER + UPPER_ROWS          # COUNT: wall plate and ceiling Y 103
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of the stone storey
BAND_Y = GROUND + STONE_ROWS - 1        # COUNT: polished-diorite band Y 97, the top stone row
ROOF_OVERHANG = 1       # ESTIMATE: eaves one block past the jetty and the back wall
EAVE_Z0 = Z0 - JETTY - ROOF_OVERHANG    # COUNT: front eave row z = 3
EAVE_Z1 = Z1 + ROOF_OVERHANG            # COUNT: back eave row z = 13
RIDGE_Z = (EAVE_Z0 + EAVE_Z1) // 2      # COUNT: ridge row z = 8
RIDGE_Y = PLATE_Y + (RIDGE_Z - EAVE_Z0)   # COUNT: 45-degree roof, ridge Y = 108
VERGE = 1               # ESTIMATE: roof runs one block past each gable (x 2 and x 13)

# ---------------------------------------------------------------- frame and openings
POSTS_X = (3, 6, 9, 12)      # ESTIMATE: upper-storey posts on the front and back (the room partitions)
POSTS_Z = (4, 9, 12)         # ESTIMATE: upper-storey posts on the gable walls
DOOR_X = 7              # ESTIMATE: front door (taproom)
WIN_H = 2               # ESTIMATE: window height, both storeys
WIN_FRONT = (4, 5, 10, 11)              # ESTIMATE: ground-floor front window columns (taproom, bar)
WIN_BACK = (9, 10)                      # ESTIMATE: ground-floor back window columns (over the low treads)
WIN_WEST = (6,)                         # ESTIMATE: ground-floor west window (z), by the front table
WIN_EAST = (10,)                        # ESTIMATE: ground-floor east window (z), past the back bar
UP_WIN_FRONT = (4, 5, 7, 8, 10, 11)     # ESTIMATE: upper front windows (x): one 2-wide bay per room
UP_WIN_BACK = (10, 11)                  # ESTIMATE: upper back windows (x): the corridor's east end
UP_WIN_WEST = (6, 7)                    # ESTIMATE: upper west windows (z): room A
UP_WIN_EAST = (6, 7, 10)                # ESTIMATE: upper east windows (z): room C, corridor end

# ---------------------------------------------------------------- hearth and chimney
HEARTH_Z = 9            # ESTIMATE: firebox in the west wall, the back of the taproom side
CHIMNEY_X = X0 - 1      # COUNT: the stack stands against the west wall outside, x = 2 (the usable edge)
CHIMNEY_Z = (HEARTH_Z - 1, HEARTH_Z + 1)   # COUNT: 3 wide, z 8..10
CHIMNEY_TOP = RIDGE_Y + 1               # COUNT: last stack row Y 109, one above the ridge; campfire Y 110

# ---------------------------------------------------------------- the bar
BAR_X = 9               # ESTIMATE: counter line
BAR_Z = (6, 8)          # ESTIMATE: counter z 6..8 (3 long); the gap at z 9 leads behind the bar
STOOL_Z = (6, 7)        # ESTIMATE: bar stools at x 8, z 6..7
BACKBAR_X = X1 - 1      # COUNT: the back bar along the east wall inside, x 11
BACKBAR_Z = (6, 9)      # ESTIMATE: back bar z 6..9: barrels, brewing stand, cauldron, smoker

# ---------------------------------------------------------------- taproom tables (x, z0, z1): table cells, benches both sides along x
TABLES = ((5, 6, 7), (6, 9, 9))   # ESTIMATE: a long table by the front window, a short one by the hearth

# ---------------------------------------------------------------- the stairs (scissor: up flight over the cellar flight)
STAIR_Z = (11,)         # ESTIMATE: 1-wide stair strip along the back wall
UP_X = 10               # ESTIMATE: first tread of the up flight (block Y 93); it rises toward -x
UP_TREADS = F_UPPER - GROUND             # COUNT: 6 treads, x 10..5, rise 1 per block
LANDING_X = UP_X - UP_TREADS             # COUNT: upper landing x = 4 (also the top of the cellar flight)
CELLAR_TREADS = GROUND - F_CELLAR - 1    # COUNT: 4 treads, x 5..8, block Y 91..88, then the cellar floor at x 9
HEADROOM = 3            # ESTIMATE: clear rows over every tread (2 to walk, 1 more to step up)

# ---------------------------------------------------------------- upper floor plan
FRONT_ROOM_Z = (Z0 - JETTY + 1, 8)       # COUNT/ESTIMATE: front rooms z 5..8 (4 deep)
FRONT_WALL_Z = FRONT_ROOM_Z[1] + 1       # COUNT: the corridor partition z 9
CORRIDOR_Z = (10, 10)   # ESTIMATE: corridor along x (1 wide) between the rooms and the stairwell
FRONT_ROOMS = ((4, 5), (7, 8), (10, 11))  # ESTIMATE: rooms A, B, C (x ranges); partitions x 6, x 9
FRONT_DOORS = (5, 8, 10)                 # ESTIMATE: room doors in the z 9 partition

# ---------------------------------------------------------------- entrance
SIGN_X = 8              # ESTIMATE: hanging sign on a fence arm just right of the door, over the path
SIGN_Y = GROUND + 2     # ESTIMATE: sign block Y 95 (arm Y 96): head height clear under it
PATH_X = (6, 8)         # ESTIMATE: 3-wide dirt path from the lane to the door, across the front lawn
POSTS_LAMP = ((5, 2), (9, 2))            # ESTIMATE: lantern posts either side of the path at the lane edge
LIGHTS_MAX = 16         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: interior x 4..11
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: ground / cellar interior z 6..11
UP_Z = (Z0 - JETTY, Z1)                  # COUNT: upper storey walls z 4 and 12
START = (DOOR_X, GROUND, 1)              # COUNT: on the gravel lane in front of the path


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def roof_y(z):
    """Roof row height over row z (eaves at the plate, 45 degrees to the ridge)."""
    return RIDGE_Y - abs(z - RIDGE_Z)


def up_flight():
    """[(x, y, z)] of the up-flight treads, lowest first: block y
    GROUND .. F_UPPER-1, rising toward -x."""
    return [(UP_X - k, GROUND + k, z) for k in range(UP_TREADS) for z in STAIR_Z]


def cellar_flight():
    """[(x, y, z)] of the cellar-flight treads, highest first: block y
    GROUND-2 .. F_CELLAR, going down toward +x from the landing x."""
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
        'pad': 'grass_block', 'lane': 'gravel',
        'floor_boards': 'spruce_planks', 'ceiling': 'spruce_planks', 'partition': 'calcite',
        'cellar_floor': 'smooth_stone', 'frame': 'dark_oak_log', 'plaster': 'calcite',
        'corbel': 'dark_oak_stairs', 'counter': 'stripped_spruce_log', 'table': 'dark_oak_slab',
        'bench': 'dark_oak_stairs',
        'tread': 'spruce_stairs', 'cellar_tread': 'stone_brick_stairs', 'stringer': 'spruce_planks',
        'rack': 'spruce_slab', 'rack_post': 'spruce_fence', 'room_door': 'spruce_door',
        'sign': 'spruce_hanging_sign', 'arm': 'spruce_fence', 'railing': 'spruce_fence',
        'barrel': 'barrel', 'chest': 'chest', 'brewing': 'brewing_stand', 'cauldron': 'cauldron',
        'smoker': 'smoker', 'cake': 'cake',
        'candle': 'candle', 'fire': 'campfire', 'hearth': 'deepslate_bricks',
        'bed_a': 'red_bed', 'bed_b': 'blue_bed', 'bed_c': 'green_bed',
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
    info = dict(walk=walk, seen=seen, count=len(w.blocks), up=up_flight(), down=cellar_flight(),
                lawn=lawn_cells(w))
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 12 x 12, the gravel lane in
    the 2-block border; the cellar is dug out under the stone storey."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def cellar(c):
    """Stone cellar under the stone storey only: walls Y 87..92, smooth-stone
    floor Y 87, dark-oak beams under the taproom floor, barrel racks."""
    c.clear(X0, F_CELLAR - 1, Z0, X1, GROUND - 1, Z1)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            edge = x in (X0, X1) or z in (Z0, Z1)
            if edge:
                for y in range(F_CELLAR - 1, GROUND):
                    c.put(x, y, z, 'base' if y in (F_CELLAR - 1, GROUND - 1) else 'wall')
            else:
                c.put(x, F_CELLAR - 1, z, 'cellar_floor')
    # beams under the taproom floor (axis z), clear of the stair strip
    for bx in (6, 9):
        for z in range(INSIDE_Z[0], INSIDE_Z[1] + 1):
            if z not in STAIR_Z:
                c.put(bx, GROUND - 2, z, 'beam', axis='z')
    # barrel racks: 2 barrels high with a spruce-slab shelf on top (Y 90)
    for x, z in cellar_racks():
        c.put(x, F_CELLAR, z, 'barrel', facing='+y')
        c.put(x, F_CELLAR + 1, z, 'barrel', facing='+y')
        c.put(x, F_CELLAR + 2, z, 'rack', half='bottom')
    for z in (10, 11):                                     # chests by the east wall, at the stair foot
        c.put(INSIDE_X[1], F_CELLAR, z, 'chest', facing='-x')
    for x, z in ((5, 7), (10, 10)):                        # hung from the taproom floor
        c.put(x, GROUND - 2, z, 'lantern', hanging=True)


def cellar_racks():
    """(x, z) of the cellar's barrel racks."""
    ix0, ix1 = INSIDE_X
    iz0 = INSIDE_Z[0]
    racks = set()
    racks |= {(ix0, z) for z in range(iz0, 10)}            # west wall, short of the space under the landing
    racks |= {(x, iz0) for x in range(ix0 + 1, ix1)}       # front wall
    racks |= {(ix1, z) for z in range(iz0, 10)}            # east wall, short of the chests
    racks |= {(x, 8) for x in range(6, 10)}                # a rack down the middle, aisles z 7 and z 9..10
    return racks


def ground_storey(c):
    """Stone walls Y 93..97, spruce floor Y 92, the jetty / upper floor Y 98."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(GROUND, GROUND + STONE_ROWS):
                    role = 'base' if y < GROUND + PLINTH_ROWS else 'accent_a' if y == BAND_Y else 'wall'
                    c.put(x, y, z, role)
            else:
                c.put(x, GROUND - 1, z, 'floor_boards')
    # windows (glass panes, WIN_H high from Y 94)
    for y in range(GROUND + 1, GROUND + 1 + WIN_H):
        for x in WIN_FRONT:
            c.put(x, y, Z0, 'glass', axis='x')
        for x in WIN_BACK:
            c.put(x, y, Z1, 'glass', axis='x')
        for z in WIN_WEST:
            c.put(X0, y, z, 'glass', axis='z')
        for z in WIN_EAST:
            c.put(X1, y, z, 'glass', axis='z')
    # the front door with a chiseled block over it
    c.door(DOOR_X, GROUND, Z0, facing='-z', hinge='left')
    c.put(DOOR_X, GROUND + 2, Z0, 'feature')
    # upper floor / jetty Y 98: sill beams round the edge, boards inside
    y = F_UPPER - 1
    for x in range(X0, X1 + 1):
        for z in range(UP_Z[0], UP_Z[1] + 1):
            if z in UP_Z:
                c.put(x, y, z, 'frame', axis='x')
            elif x in (X0, X1):
                c.put(x, y, z, 'frame', axis='z')
            else:
                c.put(x, y, z, 'floor_boards')
    # corbels under the front jetty at the posts (upside-down stairs, back to the wall)
    for x in POSTS_X:
        c.put(x, y - 1, UP_Z[0], 'corbel', facing='+z', half='top')


def upper_storey(c):
    """Timber-framed walls Y 99..102 (posts, plaster infill), plate and
    ceiling Y 103, the partitions, doors and windows."""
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
        for (_, xa), (xb, _) in zip(FRONT_ROOMS, FRONT_ROOMS[1:]):
            for x in range(xa + 1, xb):
                for z in range(zf + 1, FRONT_WALL_Z):
                    c.put(x, y, z, 'partition')
    for x in FRONT_DOORS:
        c.door(x, F_UPPER, FRONT_WALL_Z, role='room_door', facing='-z', hinge='left')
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
    # the corridor lantern, hung from the ceiling
    c.put(7, PLATE_Y - 1, CORRIDOR_Z[0], 'lantern', hanging=True)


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
    top = roof_y(RIDGE_Z - 1)                             # small window in the east gable, either side of the post
    for y in (top - 2, top - 1):
        for z in (RIDGE_Z - 1, RIDGE_Z + 1):
            c.put(X1, y, z, 'glass', axis='z')


def chimney(c):
    """Stack outside the west wall from the pad to Y 109, the firebox in the
    wall at the hearth, a campfire between slabs on top."""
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
    for x, z in ((5, 7), (7, 8)):
        c.put(x, F_UPPER - 2, z, 'lantern', hanging=True)


def bar(c):
    """Counter (stripped spruce logs) with stools; behind it the back bar:
    barrels, a brewing stand, a cauldron, a smoker, a chest."""
    y = GROUND
    for z in range(BAR_Z[0], BAR_Z[1] + 1):
        c.put(BAR_X, y, z, 'counter', axis='z')
    for z in range(STOOL_Z[0], STOOL_Z[1] + 1):
        c.put(BAR_X - 1, y, z, 'bench', facing='-x')
    c.put(BAR_X, y + 1, 7, 'cake')
    c.put(BAR_X, y + 1, 6, 'brewing')
    x = BACKBAR_X
    c.put(x, y, 6, 'barrel', facing='+y')
    c.put(x, y + 1, 6, 'barrel', facing='+y')
    c.put(x, y, 7, 'brewing')
    c.put(x, y, 8, 'cauldron', level=3)
    c.put(x, y, 9, 'smoker', facing='-x')
    c.put(BAR_X + 1, y, BAR_Z[0], 'chest', facing='+z')
    c.put(10, F_UPPER - 2, 7, 'lantern', hanging=True)


def guest_rooms(c):
    """A bed, a chest and a candle in each of the three rooms."""
    y = F_UPPER
    zf = FRONT_ROOM_Z[0]
    beds = ('bed_a', 'bed_b', 'bed_c')
    for i, (x0, x1) in enumerate(FRONT_ROOMS):
        bx = x0 if i != 2 else x1                     # bed against an outer or partition wall
        c.world.bed(bx, y, zf + 1, c.R(beds[i]), facing='-z')
        cx = bx + 1 if bx == x0 else bx - 1
        c.put(cx, y, zf, 'chest', facing='+z')
        c.put(cx, y + 1, zf, 'candle')
    return room_cells()


def room_cells():
    """{name: set of (x, z) floor cells} of the guest rooms."""
    return {name: {(x, z) for x in range(x0, x1 + 1) for z in range(FRONT_ROOM_Z[0], FRONT_ROOM_Z[1] + 1)}
            for name, (x0, x1) in zip('ABC', FRONT_ROOMS)}


def entrance(c):
    """Dirt path across the front lawn to the door, a lantern hung under the
    jetty over the door, the hanging sign on a fence arm, lantern posts at
    the lane edge."""
    for x in range(PATH_X[0], PATH_X[1] + 1):
        for z in range(USABLE_Z[0], Z0):
            c.put(x, GROUND - 1, z, 'path')
    c.put(DOOR_X, F_UPPER - 2, UP_Z[0], 'lantern', hanging=True)
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 1, 'arm')
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 2, 'arm')
    c.put(SIGN_X, SIGN_Y, Z0 - 2, 'sign', facing='-x')
    for x, z in POSTS_LAMP:
        parts.lantern_post(c, x, GROUND, z, h=2, post='timber_fence')


def lawn_cells(w):
    """(x, z) of the usable cells left as open lawn: grass on the pad and
    nothing standing on it up to head height (GROUND .. GROUND + 2)."""
    out = set()
    for x in range(USABLE_X[0], USABLE_X[1] + 1):
        for z in range(USABLE_Z[0], USABLE_Z[1] + 1):
            pad = w.get(x, GROUND - 1, z)
            if pad is not None and pad.name == 'grass_block' and \
                    all(w.get(x, y, z) is None for y in range(GROUND, GROUND + 3)):
                out.add((x, z))
    return out


# ---------------------------------------------------------------- checks
PASSABLE = ('_door',)
NO_STAND = ('stripped_spruce_log', 'barrel', 'chest', 'cauldron', 'brewing_stand', 'cake', 'candle',
            'campfire', 'smoker')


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
    """Walk from the gravel lane in front of the path as a player without
    jumping: 2 clear rows at every step (3 where a step up starts), a step up
    of one only onto a stair block, a step down of at most one; doors are
    passable. Returns (route lane -> every guest room, the cellar and behind
    the bar as {name: route}, every position reached) or raises
    AssertionError."""
    start = START
    furniture = furniture_cells()

    def ok(x, L, z):
        if not in_plot(x, z):
            return False
        under = w.get(x, L - 1, z)
        on_floor = under is not None and not under.name.endswith(PASSABLE) \
            and not under.name.endswith(('_fence', '_wall', 'lantern', '_sign')) \
            and under.name not in NO_STAND and (x, L - 1, z) not in furniture
        return on_floor and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand on the lane at {start}'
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
        goal = next((p for p in prev if p[1] == level and (p[0], p[2]) in goal_cells), None)   # BFS order: nearest
        assert goal is not None, f'no route from the lane to {sorted(goal_cells)[:3]}.. at {level}'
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
          {k: len(v) for k, v in info['walk'].items()}, 'steps from the lane;',
          len(info['lawn']), 'open lawn cells')
