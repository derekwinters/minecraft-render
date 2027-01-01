"""Palespire mill and granary: a tall, slender square stone windmill tower with
four sails on its front, joined to a granary hall with a grain loft, a bake
oven corner and a cool storage cellar under it.

    python -m blockrender scenes/palespire/mill/mill.py

    out/palespire_mill_iso.png              from the front-left, labelled
    out/palespire_mill_iso_back.png         from the back-right
    out/palespire_mill_front.png            front elevation with block rulers
    out/palespire_mill_plan_cellar.png      plan cut through the cellar (y -3)
    out/palespire_mill_plan_ground.png      plan cut through the ground floor (y 2)
    out/palespire_mill_plan_loft.png        plan cut through the grain loft and the stone floor (y 7)
    out/palespire_mill_plan_bin.png         plan cut through the tower's bin floor (y 12)
    out/palespire_mill_plan_sack.png        plan cut through the tower's sack floor (y 17)
    out/palespire_mill_plan_cap.png         plan cut through the tower's cap floor (y 22)
    out/palespire_mill_section.png          section through the tower and the hall (z >= 4)
    out/palespire_mill_cutaway_<floor>.png  each floor cut away above it (cellar, ground, loft, bin, sack, cap)
    out/palespire_mill_3d/                  litematic, nbt, mcstructure, Bedrock mcpack, 3D viewer, placement note

The granary hall is a Mason file (granary.mason.yaml, the workshop hall
words), stamped here with its front-left corner at x 0, z 0; the windmill
tower stands against its left wall (negative x). The tower, the sails, the
cellar, the stairs and ladders, the fittings and the lights are built here
(Mason has no words yet for a cellar, a stair between floors, a ladder, a
square tower's floors or sails). Coordinates as CLAUDE.md: x across the
front, y up, z into the build; y 0 is the floor course (the walking surface
inside y 1, the grass y -1).

Sources: USER = stated by the user, ESTIMATE = proposed here.
USER: something for food processing or storage in Palespire; good lighting
(every room lit), clear walking paths (doors, stairs and ladders between every
level, 2 high), rooms that aren't crowded. The mill-and-granary design and
every size below are proposals (ESTIMATE).
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.mason.stamp import stamp                       # noqa: E402

HALL = os.path.join(HERE, 'granary.mason.yaml')
HALL_SITE_CORNER = (2, 2)    # the hall's front-left corner in its Mason site (granary.mason.yaml `at:`)
HALL_WIDE, HALL_DEEP = 11, 9   # ESTIMATE: set in the Mason file (x 0-10, z 0-8)
HALL_CEILING = 5             # USER (workshops): the ceiling on row 5, here the grain loft's floor (walking y 6)
HALL_RIDGE = 11              # the hall's ridge row (Mason's 45-degree roof on an 11-wide hall)
FRONT_DOOR_X = 5             # the pointed front door (granary.mason.yaml)
BACK_DOOR_X = 6              # the back door to the fields (granary.mason.yaml, back at 4)

# ---- the windmill tower (ESTIMATE): a square stone tower against the hall's left wall
TOWER_X = (-8, -2)           # ESTIMATE: the tower's walls, 7 wide (x -8 to -2), 1 thick
TOWER_Z = (1, 7)             # ESTIMATE: 7 deep, 1 back from the hall's front
PILASTER = 2                 # ESTIMATE: a 2 x 2 stone brick pilaster on each corner, 1 proud of both faces
#                              (footprint x -9 to -1, z 0 to 8, the hall's depth)
TOWER_FLOORS = (0, 5, 10, 15, 20)   # ESTIMATE: floor blocks; walking surfaces y 1, 6, 11, 16, 21
TOWER_TOP = 26               # ESTIMATE: walls to y 26, the cap room 6 rows tall for the windshaft
CORBEL_Y = 26                # ESTIMATE: a corbel table of upside-down stone brick stairs under the eave band
CAP_OVER = 1                 # ESTIMATE: the cap's eave band 1 out from the pilasters (11 x 11)
CAP_Y = 27                   # ESTIMATE: the deepslate brick eave band; the pyramid cap rises from it to y 32
FINIAL = 2                   # ESTIMATE: a deepslate brick wall post and a chain over the cap's tip (to y 34)
TOWER_DOOR_Z = 4             # ESTIMATE: a spruce door in the tower's left face, under a stone brick lintel
HALL_DOOR_Z = 4              # ESTIMATE: the passage from the hall's ground floor into the tower (x -2 to 0)
LADDER = (-3, 6)             # ESTIMATE: the ladder up the tower's back-right inside corner, on the back wall,
#                              through a hole in each floor, from y 1 to the cap floor (y 21)
SLITS = {                    # ESTIMATE: open 1 x 2 slits with a stone brick lintel (Palespire windows are open):
    'left': (1, 2, 3, 4),    #   face -> the floors (counted from 0) that have one in the face's middle
    'back': (0, 1, 2, 3, 4),
    'front': (1, 2, 3),      #   (not the meal floor, which would look straight through the back slit; the cap floor's front has the windshaft)
    'right': (2, 3, 4),      #   (over the hall's roof)
}
BANDS = (10, 20)             # ESTIMATE: stone brick string courses between the pilasters at these rows
MOSS = 0.08                  # ESTIMATE (look): mossy stone bricks in the tower's stone, rows 1-2 only
SEED = 397

# ---- the mill works (ESTIMATE)
SHAFT = (-5, 4)              # the tower's middle column: the upright shaft from the millstone to the windshaft
MILL_FLOOR = 1               # the stone floor (walking y 6): the millstone (a grindstone) on a smooth stone bed
WINDSHAFT_Y = 24             # ESTIMATE: the windshaft through the front wall at y 24, out to the hub on z -3
BRAKE_WHEEL_Z = 2            # ESTIMATE: a 3 x 3 spruce brake wheel on the windshaft, y 23-25
SAIL_Z = -3                  # ESTIMATE: the sails' plane, 2 in front of the cap's eave (which reaches z -1), so the
#                              sails' whole sweep clears the cap by a block of air (on z -1 they ran through it)
SAIL_CLEAR = 1               # ESTIMATE: the least air between the sails' sweep and any roof, the cap or the ground
SAIL_ARM = 8                 # ESTIMATE: each stock 8 long (the sails sweep y 16 to 32)
SAIL_FROM, SAIL_WIDE = 3, 2  # ESTIMATE: white wool sail cloth 2 wide from 3 out to the tip, trailing each stock

# ---- the granary hall's fittings (ESTIMATE): places from the hall's front-left corner
LOFT_STAIR = (2, 7)          # ESTIMATE: spruce stairs along the back wall from x 2 (y 1) to x 6 (y 5), up to the loft
CELLAR_STAIR = (9, 2)        # ESTIMATE: stone brick stairs along the right wall from z 2 (y 0) down to z 6 (y -4)
CELLAR_FLOOR = -5            # ESTIMATE: cellar floor blocks at y -5 (walking y -4), 4 rows of air under the hall floor
OVEN = ((8, 7), (9, 7))      # ESTIMATE: the bake oven in the back-right corner: a smoker and a furnace under a hood
CHIMNEY_TOP = 10             # ESTIMATE: the oven's stone brick chimney through the loft and the roof, to y 10
HOIST_Y = 10                 # ESTIMATE: the hoist beam out of the front gable over the loft's loading door
LOFT_DOOR = (5, 6)           # ESTIMATE: the loft's loading door in the front gable, y 6-7

# ---- lights (ESTIMATE): every room lit, two to four lanterns a room hanging from the ceiling (each from a block above),
#      torches on the cap floor's walls and either side of the front door
LIGHTS = (
    (3, 4, 2), (3, 4, 6), (7, 4, 2), (7, 4, 6),     # hall ground floor, hanging from the loft floor
    (3, -1, 2), (3, -1, 6), (7, -1, 2), (7, -1, 6),   # cellar, hanging from the hall floor
    (3, 8, 2), (3, 8, 6), (7, 8, 2), (7, 8, 6),     # grain loft, hanging from the roof, 2 clear under them
) + tuple(l for f in TOWER_FLOORS[:-1] for l in ((-7, f + 4, 3), (-3, f + 4, 5)))   # tower floors 1-4
CAP_TORCHES = ((-7, 23, 4, '-x'), (-3, 23, 3, '+x'), (-5, 23, 6, '+z'))   # ESTIMATE: torches on the cap floor's walls
LIGHT_MIN = 8                # ESTIMATE: the darkest walkable cell inside must have at least this block light

# ---- the ground and placement (ESTIMATE: no site given yet)
GROUND_MARGIN = 3            # ESTIMATE (view only): grass round the build
GROUND_DEEP = 6              # ESTIMATE (view only): dirt under the grass to y -6, round the cellar
GROUND_Y = 64                # ESTIMATE: the hall's floor course at Y 64
EXPORT_OFFSET = (0, GROUND_Y, 0)

# ---- views (ESTIMATE, view only)
LABEL_SIZE = 24
ISO_YAW, ISO_PITCH = 38, 28
SCALE_ISO = 30
SCALE_ELEV = 34
SCALE_PLAN = 48
SCALE_CUT = 46
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=0.25, sky_full=14, sky_span=4)
CUT_ROWS = 2                 # the cutaways keep each floor's walls 2 rows up
CUT_YAW, CUT_PITCH = 36, 55   # looking well down into the rooms
cut_style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
OUT = 'out'
NAME = 'palespire_mill'


def cam(view='front-left', yaw=ISO_YAW, pitch=ISO_PITCH):
    return iso(view, yaw=yaw, pitch=pitch)


def walls_of(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def tower(w):
    """The windmill tower: walls, corner pilasters, floors, slits, doors, ladder,
    corbel table, the pyramid cap and its finial."""
    rng = random.Random(SEED)
    x0, x1 = TOWER_X
    z0, z1 = TOWER_Z
    for (x, z) in walls_of(x0, x1, z0, z1):
        w.put(x, 0, z, 'stone_bricks')
        for y in range(1, TOWER_TOP + 1):
            w.put(x, y, z, 'mossy_stone_bricks' if y <= 2 and rng.random() < MOSS else 'stone')
    p = PILASTER
    for cx in (x0 - 1, x1 + 1 - p + 1):             # pilaster columns: x -9..-8 and -2..-1
        for cz in (z0 - 1, z1 + 1 - p + 1):         # z 0..1 and 7..8
            w.fill(cx, 0, cz, cx + p - 1, TOWER_TOP, cz + p - 1, 'stone_bricks')
    w.fill(x1 + 1, 0, z0 + 1, x1 + 1, HALL_CEILING, z1 - 1, 'stone')   # between the right pilasters, against the hall
    for y in BANDS:                                  # string courses between the pilasters
        for (x, z) in walls_of(x0, x1, z0, z1):
            if (x0 < x < x1) or (z0 < z < z1):
                if not (x == x1 and y <= HALL_RIDGE - 4):
                    w.put(x, y, z, 'stone_bricks')
    for f in TOWER_FLOORS:                           # spruce floors inside, the stone floor smooth stone
        blk = 'smooth_stone' if f == TOWER_FLOORS[MILL_FLOOR] else 'spruce_planks'
        w.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, blk)
    # slits: 1 x 2, open, a stone brick lintel over them, in each face's middle
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    faces = {'left': (x0, None), 'right': (x1, None), 'front': (None, z0), 'back': (None, z1)}
    for face, floors in SLITS.items():
        fx, fz = faces[face]
        for i in floors:
            y = TOWER_FLOORS[i] + 2
            x, z = (fx, mz) if fx is not None else (mx, fz)
            w.remove(x, y, z)
            w.remove(x, y + 1, z)
            w.put(x, y + 2, z, 'stone_bricks')
    # the tower's own door, in its left face; the passage from the hall
    w.remove(x0, 1, TOWER_DOOR_Z)
    w.remove(x0, 2, TOWER_DOOR_Z)
    w.door(x0, 1, TOWER_DOOR_Z, 'spruce_door', facing='-x', hinge='left')
    w.put(x0, 3, TOWER_DOOR_Z, 'stone_bricks')
    w.put(x0 - 1, 0, TOWER_DOOR_Z, 'stone_brick_stairs', facing='+x')        # a step up to it
    for x in range(x1, 1):                           # x -2, -1 and the hall's wall x 0
        w.remove(x, 1, HALL_DOOR_Z)
        w.remove(x, 2, HALL_DOOR_Z)
        w.put(x, 3, HALL_DOOR_Z, 'stone_bricks')
        if x > x1:
            w.put(x, 0, HALL_DOOR_Z, 'stone_bricks')
    # the ladder, through every floor to the cap floor
    lx, lz = LADDER
    for y in range(1, TOWER_FLOORS[-1] + 1):
        w.remove(lx, y, lz)
        w.put(lx, y, lz, 'ladder', wall='+z')
    # corbel table and the deepslate brick eave band, then the pyramid cap
    for x in range(x0 + 1, x1, 2):                    # corbels under the band, every other block, on all four faces
        w.put(x, CORBEL_Y, z0 - 1, 'stone_brick_stairs', facing='+z', half='top')
        w.put(x, CORBEL_Y, z1 + 1, 'stone_brick_stairs', facing='-z', half='top')
    for z in range(z0 + 1, z1, 2):
        w.put(x0 - 1, CORBEL_Y, z, 'stone_brick_stairs', facing='+x', half='top')
        w.put(x1 + 1, CORBEL_Y, z, 'stone_brick_stairs', facing='-x', half='top')
    o = CAP_OVER
    bx0, bx1, bz0, bz1 = x0 - 1 - o, x1 + 1 + o, z0 - 1 - o, z1 + 1 + o
    w.fill(bx0 + 1, CAP_Y, bz0 + 1, bx1 - 1, CAP_Y, bz1 - 1, 'deepslate_bricks')   # the band and the cap room's lid rim
    w.clear(x0 + 1, CAP_Y, z0 + 1, x1 - 1, CAP_Y, z1 - 1)                          # open up into the cap
    i = 0
    while bx0 + i <= bx1 - i:
        y = CAP_Y + i
        a0, a1, c0, c1 = bx0 + i, bx1 - i, bz0 + i, bz1 - i
        if a0 == a1:
            w.put(a0, y, c0, 'deepslate_bricks')
            for k in range(FINIAL):
                w.put(a0, y + 1 + k, c0, 'deepslate_brick_wall' if k < FINIAL - 1 else 'chain')
            top = y + FINIAL
            break
        for x in range(a0, a1 + 1):
            w.put(x, y, c0, 'deepslate_brick_stairs', facing='+z')
            w.put(x, y, c1, 'deepslate_brick_stairs', facing='-z')
        for z in range(c0 + 1, c1):
            w.put(a0, y, z, 'deepslate_brick_stairs', facing='+x')
            w.put(a1, y, z, 'deepslate_brick_stairs', facing='-x')
        i += 1
    return top


def mill_works(w):
    """The millstone on the stone floor, the upright shaft, the windshaft and
    its brake wheel, the hub and the four sails -> {name: point}."""
    sx, sz = SHAFT
    fy = TOWER_FLOORS[MILL_FLOOR] + 1
    for dx in (-1, 0, 1):                            # the millstone's bed: smooth stone slabs round it
        for dz in (-1, 0, 1):
            if dx or dz:
                w.put(sx + dx, fy, sz + dz, 'smooth_stone_slab', type='bottom')
    w.put(sx, fy, sz, 'grindstone', axis='z')        # the millstone stand-in
    for y in range(fy + 1, WINDSHAFT_Y + 1):
        w.put(sx, y, sz, 'stripped_spruce_log', axis='y')
    for z in range(SAIL_Z, sz):
        w.put(sx, WINDSHAFT_Y, z, 'stripped_spruce_log', axis='z')
    w.put(sx, WINDSHAFT_Y, SAIL_Z, 'spruce_planks')   # the hub
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                w.put(sx + dx, WINDSHAFT_Y + dy, BRAKE_WHEEL_Z, 'spruce_planks')
    hub = (sx, WINDSHAFT_Y)
    tips = {}
    for (ax, ay), (px, py), name in (((1, 0), (0, -1), 'right'), ((0, -1), (-1, 0), 'down'),
                                     ((-1, 0), (0, 1), 'left'), ((0, 1), (1, 0), 'up')):
        for k in range(1, SAIL_ARM + 1):
            x, y = hub[0] + ax * k, hub[1] + ay * k
            w.put(x, y, SAIL_Z, 'stripped_spruce_log', axis='x' if ax else 'y')
            if k >= SAIL_FROM:
                for s in range(1, SAIL_WIDE + 1):
                    w.put(x + px * s, y + py * s, SAIL_Z, 'white_wool')
        tips[name] = (hub[0] + ax * SAIL_ARM + 0.5, hub[1] + ay * SAIL_ARM + 0.5, SAIL_Z)
    return tips


def cellar(w):
    """The cool storage cellar under the hall, x 0-10, z 0-8: stone brick walls and floor."""
    f = CELLAR_FLOOR
    w.fill(0, f, 0, HALL_WIDE - 1, f, HALL_DEEP - 1, 'stone_bricks')
    for (x, z) in walls_of(0, HALL_WIDE - 1, 0, HALL_DEEP - 1):
        for y in range(f + 1, 0):
            w.put(x, y, z, 'stone_bricks')
    w.clear(1, f + 1, 1, HALL_WIDE - 2, -1, HALL_DEEP - 2)


def stairs(w):
    """The loft stair (spruce, along the back wall, rising to +x) and the cellar
    stair (stone bricks, along the right wall, falling to +z), their holes and rails."""
    sx, sz = LOFT_STAIR
    for k in range(HALL_CEILING):                    # x 2..6 at y 1..5
        w.put(sx + k, 1 + k, sz, 'spruce_stairs', facing='+x')
    for k in (1, 2, 3):                              # headroom over the 2nd to 4th steps: a hole in the loft floor
        w.remove(sx + k, HALL_CEILING, sz)
    for x, z in ((sx, sz), (sx + 1, sz - 1), (sx + 2, sz - 1), (sx + 3, sz - 1)):
        w.put(x, HALL_CEILING + 1, z, 'spruce_fence')   # the loft's rail round the hole
    cx, cz = CELLAR_STAIR
    for k in range(-CELLAR_FLOOR):                   # z 2..6 at y 0..-4
        w.remove(cx, -k, cz + k)
        w.put(cx, -k, cz + k, 'stone_brick_stairs', facing='-z')
    for k in (1, 2, 3):                              # headroom over the 2nd to 4th steps: a hole in the hall floor
        w.remove(cx, 0, cz + k)
    for x, z in ((cx - 1, cz + 1), (cx - 1, cz + 2), (cx - 1, cz + 3), (cx, cz + 4)):
        w.put(x, 1, z, 'spruce_fence')               # the hall's rail round the hole


def fittings(w):
    """The hall's bake oven corner, the farmer's composter, the stores, the grain
    loft's hay and the loading door, the cellar's barrels, chests and ice, and
    the tower floors' sacks and bins."""
    # bake oven corner: a smoker and a furnace under a stone brick hood, the chimney through the loft and roof
    (ax, az), (bx, bz) = OVEN
    w.put(ax, 1, az, 'smoker', facing='-z', lit=True)
    w.put(bx, 1, bz, 'furnace', facing='-z', lit=True)
    w.fill(ax, 2, az, bx, 4, bz, 'stone_bricks')
    for y in range(HALL_CEILING, CHIMNEY_TOP + 1):
        w.put(bx, y, bz, 'stone_bricks')
    w.put(bx, CHIMNEY_TOP + 1, bz, 'stone_brick_wall')
    # the farmer's composter and the bakers' stores by the front door
    w.put(2, 1, 1, 'composter')
    for x, y, z in ((1, 1, 1), (1, 1, 2), (1, 2, 1)):
        w.put(x, y, z, 'barrel', facing='up')
    w.put(1, 1, 5, 'crafting_table')
    w.put(7, 1, 1, 'hay_block', axis='y')
    # grain loft: hay bales along the low eaves, barrels, the loading door and hoist
    ly = HALL_CEILING + 1
    for z in range(1, HALL_DEEP - 1):
        w.put(1, ly, z, 'hay_block', axis='z')
    for z in range(1, HALL_DEEP - 2):
        w.put(HALL_WIDE - 2, ly, z, 'hay_block', axis='z')
    for x, z in ((2, 1), (2, 2), (8, 6)):
        w.put(x, ly, z, 'barrel', facing='up')
    dx, dy = LOFT_DOOR
    w.remove(dx, dy, 0)
    w.remove(dx, dy + 1, 0)
    w.door(dx, dy, 0, 'spruce_door', facing='-z', hinge='left')
    w.put(dx, dy + 2, 0, 'stone_bricks')
    for z in (-1, -2):
        w.put(dx, HOIST_Y, z, 'spruce_log', axis='z')
    w.put(dx, HOIST_Y - 1, -2, 'chain')
    w.put(dx, HOIST_Y - 2, -2, 'chain')
    w.put(dx, HOIST_Y - 3, -2, 'hay_block', axis='y')
    w.remove(dx, dy + 1, HALL_DEEP - 1)              # a slit in the back gable
    w.remove(dx, dy + 2, HALL_DEEP - 1)
    w.put(dx, dy + 3, HALL_DEEP - 1, 'stone_bricks')
    # cellar: cool store on packed ice at the front, barrels along the back, chests along the left
    f = CELLAR_FLOOR
    for x in range(1, 5):
        w.put(x, f, 1, 'packed_ice')
    for x in range(1, 4):
        w.put(x, f + 1, 1, 'barrel', facing='up')
    w.put(1, f + 2, 1, 'barrel', facing='up')
    for x in range(2, 7):
        w.put(x, f + 1, HALL_DEEP - 2, 'barrel', facing='up')
    for x in (2, 3):
        w.put(x, f + 2, HALL_DEEP - 2, 'barrel', facing='up')
    for z in range(3, 6):
        w.put(1, f + 1, z, 'chest', facing='+x')
    # tower floors: sacks (barrels) on the meal floor, grain bins (hay, barrels) on the bin floor, chests on the sack floor
    for x, y, z in ((-7, 1, 2), (-6, 1, 2), (-7, 2, 2), (-7, 1, 6)):
        w.put(x, y, z, 'barrel', facing='up')
    w.put(-4, 1, 2, 'chest', facing='+z')
    w.put(-7, 6, 6, 'barrel', facing='up')
    for x, y, z in ((-7, 11, 6), (-6, 11, 6), (-7, 12, 6)):
        w.put(x, y, z, 'hay_block', axis='y')
    w.put(-4, 11, 2, 'barrel', facing='up')
    for x in (-6, -5):
        w.put(x, 16, 6, 'chest', facing='-z')
    w.put(-4, 16, 2, 'barrel', facing='up')


def lights(w):
    for x, y, z in LIGHTS:
        w.put(x, y, z, 'lantern', hanging=True)
    for x, y, z, side in CAP_TORCHES:
        w.put(x, y, z, 'torch', wall=side)
    for x in (FRONT_DOOR_X - 2, FRONT_DOOR_X + 2):   # a torch either side of the front door, on the wall
        w.put(x, 3, -1, 'torch', wall='+z')


def build():
    """The mill and granary, no ground -> (World, {name: point})."""
    w = World()
    cellar(w)
    hx, hz = HALL_SITE_CORNER
    stamp(w, HALL, at=(-hx, 0, -hz))
    top = tower(w)
    tips = mill_works(w)
    stairs(w)
    fittings(w)
    lights(w)
    tips['top'] = top
    return w, tips


def with_ground(w):
    """A copy of the build on a patch of grass over dirt, a dirt path to each door."""
    g = World()
    (x0, _, z0), (x1, _, z1) = w.bounds()
    x0, z0 = min(x0, -10), min(z0, -1)
    for x in range(x0 - GROUND_MARGIN, x1 + GROUND_MARGIN + 1):
        for z in range(z0 - GROUND_MARGIN, z1 + GROUND_MARGIN + 1):
            for y in range(-GROUND_DEEP, 0):
                in_cellar = 0 < x < HALL_WIDE - 1 and 0 < z < HALL_DEEP - 1 and y > CELLAR_FLOOR
                if (x, y, z) not in w and not in_cellar:
                    g.put(x, y, z, 'grass_block' if y == -1 else 'dirt')
    for z in range(z0 - GROUND_MARGIN, -1):          # the path to the front door
        for x in range(FRONT_DOOR_X - 1, FRONT_DOOR_X + 2):
            g.put(x, -1, z, 'dirt_path')
    for x in range(x0 - GROUND_MARGIN, TOWER_X[0] - 1):   # the path to the tower's door
        g.put(x, -1, TOWER_DOOR_Z, 'dirt_path')
    for z in range(HALL_DEEP + 1, z1 + GROUND_MARGIN + 1):   # the path from the back door
        g.put(BACK_DOOR_X, -1, z, 'dirt_path')
    for (x, y, z), blk in w.blocks.items():
        g.put(x, y, z, blk.name, **blk.props)
    return g


# ---------------------------------------------------------------- checks
ROOMS = {   # name -> a walkable point (x, floor top, z) in it
    'outside': (FRONT_DOOR_X, 0, -3),
    'hall': (5, 1, 4),
    'cellar': (5, -4, 4),
    'loft': (5, 6, 4),
    'tower meal floor': (-5, 1, 4),
    'tower stone floor': (-7, 6, 4),
    'tower bin floor': (-5, 11, 3),
    'tower sack floor': (-5, 16, 3),
    'tower cap floor': (-5, 21, 3),
    'outside tower door': (TOWER_X[0] - 3, 0, TOWER_DOOR_Z),
    'outside back door': (BACK_DOOR_X, 0, HALL_DEEP + 2),
}


def roof_check(w):
    """Keep the windmill out of the roofs -> (reports, problems).

    The roofs are the hall's deepslate brick gable and the tower's deepslate brick
    cap, each built on its own; the mill works (shafts, hub, sails) on their own.
    Every roof cell must still be roof in the whole build (save the oven chimney
    and the hall's eave where it dies into the tower's wall); nothing but the
    chimney and the finial may stand above a roof; no block of the mill works may
    sit in or against a roof; and the circle the sails sweep as they turn must
    keep SAIL_CLEAR of air from every other block (roofs, cap, ground)."""
    import math
    hall = World()
    hx, hz = HALL_SITE_CORNER
    stamp(hall, HALL, at=(-hx, 0, -hz))
    shell = World()
    tower(shell)
    works_w = World()
    mill_works(works_w)
    roof = {c for part in (hall, shell) for c, b in part.blocks.items() if b.name.startswith('deepslate_brick')}
    works = set(works_w.blocks)
    ox, oz = OVEN[1]
    tx0, tx1 = TOWER_X[0] - 1, TOWER_X[1] + 1       # the tower's footprint with its pilasters
    tz0, tz1 = TOWER_Z[0] - 1, TOWER_Z[1] + 1

    def allowed(c, name):
        x, y, z = c
        return ((x, z) == (ox, oz) and name.startswith('stone_brick')) or \
            (tx0 <= x <= tx1 and tz0 <= z <= tz1 and y <= HALL_RIDGE)

    problems, report = [], []
    broken = [(c, w.get(*c).name if w.get(*c) else 'air') for c in sorted(roof)
              if not (w.get(*c) and w.get(*c).name.startswith('deepslate_brick'))
              and not allowed(c, w.get(*c).name if w.get(*c) else '')]
    top = {}
    for (x, y, z) in roof:
        top[(x, z)] = max(top.get((x, z), y), y)
    above = [(c, b.name) for c, b in w.blocks.items()
             if (c[0], c[2]) in top and c[1] > top[(c[0], c[2])] and c not in roof
             and b.name not in ('deepslate_brick_wall', 'chain')
             and not ((c[0], c[2]) == (ox, oz) and b.name.startswith('stone_brick'))
             and not (tx0 <= c[0] <= tx1 and tz0 <= c[2] <= tz1 and top[(c[0], c[2])] <= HALL_RIDGE + 1)]
    touching = sorted({c for (x, y, z) in works for c in ((x, y, z), (x + 1, y, z), (x - 1, y, z), (x, y + 1, z),
                                                          (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)) if c in roof})
    hub = (SHAFT[0] + 0.5, WINDSHAFT_Y + 0.5)
    sail = [c for c in works if c[2] == SAIL_Z]
    radius = max(math.hypot(x + dx - hub[0], y + dy - hub[1]) for (x, y, _) in sail for dx in (0, 1) for dy in (0, 1))

    def gap(x, y):                                   # the in-plane distance from the hub to the block's square
        return math.hypot(min(max(hub[0], x), x + 1) - hub[0], min(max(hub[1], y), y + 1) - hub[1])
    g = with_ground(w)
    swept = sorted((c, b.name) for c, b in g.blocks.items() if c not in works
                   and abs(c[2] - SAIL_Z) <= SAIL_CLEAR and gap(c[0], c[1]) < radius + SAIL_CLEAR)
    ground_gap = hub[1] - radius                     # the grass top is y 0
    report.append(f'sail sweep: radius {radius:.2f} round the hub (x {hub[0]}, y {hub[1]}) on z {SAIL_Z}, '
                  f'{ground_gap:.2f} over the ground, {len(swept)} blocks within {SAIL_CLEAR} of it')
    report.append(f'roofs: {len(broken)} roof cells broken, {len(above)} blocks above a roof, '
                  f'{len(touching)} roof cells in or against the mill works')
    for what, found in (('roof cells taken by another block', broken), ('blocks standing above a roof', above),
                        ('roof cells in or against the mill works', touching),
                        ('blocks inside the sails\' sweep', swept)):
        if found:
            problems.append(f'{len(found)} {what}: {found[:6]}')
    if ground_gap < SAIL_CLEAR:
        problems.append(f'the sails sweep {ground_gap:.2f} over the ground, under {SAIL_CLEAR}')
    return report, problems


def checks(w):
    """Walk between the rooms (the tower's floors by ladder) and measure the light
    on every walkable cell inside, and keep the windmill out of the roofs
    (roof_check) -> (reports, problems)."""
    from blockrender.walk import Walker
    from blockrender.light import block_light
    g = with_ground(w)
    box = ((-14, -6, -8), (16, 34, 16))
    wk = Walker(g, box=box)
    problems, report = [], []
    for name in ('hall', 'cellar', 'loft', 'tower meal floor', 'outside tower door', 'outside back door'):
        ok = wk.connected(ROOMS['outside'], ROOMS[name])
        report.append(f'walk outside -> {name}: {"ok" if ok else "NO"}')
        if not ok:
            problems.append(f'no walk from outside to the {name}')
    lx, lz = LADDER
    for i, f in enumerate(TOWER_FLOORS[1:], 1):      # each upper floor: walkable to the ladder's top, the ladder whole
        name = list(ROOMS)[4 + i]
        ladder_ok = all(w.get(lx, y, lz) is not None and w.get(lx, y, lz).name == 'ladder'
                        for y in range(1, f + 1))
        side = (lx, f + 1, lz - 1)                   # the floor cell beside the ladder, where the climber steps off
        top = f == TOWER_FLOORS[-1]
        head_ok = (not top or (w.get(lx, f + 1, lz) is None and w.get(lx, f + 2, lz) is None)) and \
            w.get(*side) is None and w.get(side[0], f + 2, side[2]) is None
        ok = ladder_ok and head_ok and wk.connected(side, ROOMS[name])
        report.append(f'ladder to {name} (y {f + 1}): {"ok" if ok else "NO"}')
        if not ok:
            problems.append(f'the ladder to the {name} is broken')
    lit = block_light(w, box=box)
    dark = []
    inside = []                                      # every cell at feet level over a floor inside the walls
    for x in range(1, HALL_WIDE - 1):
        for z in range(1, HALL_DEEP - 1):
            for y in (CELLAR_FLOOR + 1, 1, HALL_CEILING + 1):
                inside.append((x, y, z))
    for x in range(TOWER_X[0] + 1, TOWER_X[1]):
        for z in range(TOWER_Z[0] + 1, TOWER_Z[1]):
            for f in TOWER_FLOORS:
                inside.append((x, f + 1, z))
    for c in inside:
        b = w.get(*c)
        below = w.get(c[0], c[1] - 1, c[2])
        if b is None and below is not None and below.name not in ('ladder',):
            lv = lit.get(c, 0)
            if lv < LIGHT_MIN:
                dark.append((c, lv))
    report.append(f'darkest walkable cell inside: {min((lit.get(c, 0) for c in inside if w.get(*c) is None), default=0)}'
                  f' ({len(dark)} cells under {LIGHT_MIN})')
    if dark:
        problems.append(f'{len(dark)} cells under light {LIGHT_MIN}: {dark[:6]}')
    roof_report, roof_problems = roof_check(w)
    return report + roof_report, problems + roof_problems


# ---------------------------------------------------------------- pictures
def main():
    w, t = build()
    report, problems = checks(w)
    for line in report:
        print(line)
    if problems:
        raise SystemExit('mill checks failed: ' + '; '.join(problems))
    g = with_ground(w)
    tx0, tx1 = TOWER_X
    cap_tip = t['top']
    note = (f'Windmill tower {tx1 - tx0 + 1} x {TOWER_Z[1] - TOWER_Z[0] + 1} (9 x 9 with its pilasters), five floors, walls to y '
            f'{TOWER_TOP}, deepslate brick cap to y {cap_tip}; sails {2 * SAIL_ARM + 1} across. Granary hall '
            f'{HALL_WIDE} x {HALL_DEEP}, ridge y {HALL_RIDGE}, a grain loft under the roof and a cellar 4 rows high under it. '
            f'Every size is a proposal (ESTIMATE).')
    hub = (SHAFT[0] + 0.5, WINDSHAFT_Y + 0.5, SAIL_Z)
    render(g, cam(), f'{OUT}/{NAME}_iso.png', title='Palespire mill and granary, from the front-left', note=note,
           scale=SCALE_ISO, style=style, refine=True, labels=[
               L('Cap: deepslate brick pyramid, chain finial', (tx0 + 1, CAP_Y + 2, TOWER_Z[0] - 1)),
               L('Sails: spruce stocks, white wool cloth', t['left']),
               L('Windshaft and hub', hub),
               L('Windmill tower: stone, stone brick pilasters', (tx0 - 1, 15, 3)),
               L('Open slits with stone brick lintels', (tx0, 13, TOWER_Z[0] + 3.5)),
               L('Tower door: up the ladder to five floors', (tx0, 1.5, TOWER_DOOR_Z + 0.5)),
               L('Granary hall: deepslate brick gable to the street', (8.5, 8, 0)),
               L('Hoist beam and chain over the loft door', (LOFT_DOOR[0] + 0.5, HOIST_Y + 0.5, -2)),
               L('Loft loading door', (LOFT_DOOR[0] + 0.5, LOFT_DOOR[1] + 1, 0)),
               L('Oven chimney', (OVEN[1][0] + 0.5, CHIMNEY_TOP + 1, OVEN[1][1] + 0.5)),
               L('Pointed front door, a torch each side', (FRONT_DOOR_X + 0.5, 2.5, 0)),
           ])
    render(g, cam('back-right'), f'{OUT}/{NAME}_iso_back.png',
           title='Palespire mill and granary, from the back-right', note=note, scale=SCALE_ISO, style=style, refine=True,
           labels=[
               L('Sails, on the tower\'s front', t['up']),
               L('Deepslate brick eave band and pyramid cap', (tx0 + 3.5, CAP_Y + 0.5, TOWER_Z[1] + 2.5)),
               L('Back door to the fields', (BACK_DOOR_X + 0.5, 1.5, HALL_DEEP)),
               L('Oven chimney', (OVEN[1][0] + 0.5, CHIMNEY_TOP, OVEN[1][1] + 1)),
               L('Side lancets', (HALL_WIDE, 3, 2.5)),
               L('Slit in the back gable: air for the loft', (LOFT_DOOR[0] + 0.5, 7.5, HALL_DEEP)),
               L('String courses: stone bricks', (tx0 + 3.5, BANDS[1] + 0.5, TOWER_Z[1] + 1)),
           ])
    render(g, ortho('front'), f'{OUT}/{NAME}_front.png', title='Palespire mill and granary: front elevation',
           note=note, scale=SCALE_ELEV, ruler=True, ruler_every=1, style=style, refine=True, labels=[
               L(f'Cap tip: y {cap_tip}', (SHAFT[0] + 0.5, cap_tip + 0.5, 4)),
               L(f'Eave band: y {CAP_Y}', (tx0 - 1.5, CAP_Y + 0.5, -1)),
               L(f'Windshaft: y {WINDSHAFT_Y}', hub),
               L(f'Sails: {SAIL_ARM} long, y {WINDSHAFT_Y - SAIL_ARM} to {WINDSHAFT_Y + SAIL_ARM}', t['down']),
               L(f'Hall ridge: y {HALL_RIDGE}', (5.5, HALL_RIDGE + 0.5, -1)),
               L(f'Hall walls: to y {HALL_CEILING}', (HALL_WIDE + 0.5, HALL_CEILING + 0.5, -1)),
               L('Grass: y -1 (the floor course y 0)', (HALL_WIDE + 3.5, -0.5, -5)),
           ])

    # plans, one per floor
    tower_lab = lambda y, text: L(text, (TOWER_X[0] + 3.5, y, TOWER_Z[0] + 3.5))  # noqa: E731
    lx, lz = LADDER
    plans = [
        ('cellar', CELLAR_FLOOR + 2, 'the cellar', [
            L('Cool store: barrels on packed ice', (2.5, -3, 1.5)),
            L('Chests along the left wall', (1.5, -3, 4.5)),
            L('Barrels along the back wall', (4.5, -3, 7.5)),
            L('Stair up to the hall (stone bricks)', (9.5, -3, 4.5)),
            L('Four lanterns hang from the hall floor, over the cut', (3.5, -3, 3.5)),
            L('Stone brick walls and floor, 4 rows of air', (HALL_WIDE - 0.5, -3, 0.5)),
        ]),
        ('ground', 2, 'the ground floor', [
            L('Bake oven: smoker and furnace under a hood', (8.5, 2, 7.5)),
            L('Cellar stair, railed', (9.5, 2, 3.5)),
            L('Front door', (FRONT_DOOR_X + 0.5, 2, 0.5)),
            L('Composter: the farmer\'s job block', (2.5, 2, 1.5)),
            L('Loft stair (spruce) along the back wall', (3.5, 2, 7.5)),
            L('Back door', (BACK_DOOR_X + 0.5, 2, HALL_DEEP - 0.5)),
            L('Passage into the tower', (-1.5, 2, HALL_DOOR_Z + 0.5)),
            L('Meal floor: flour sacks (barrels), a chest', (-6.5, 2, 2.5)),
            L('Tower door', (TOWER_X[0] + 0.5, 2, TOWER_DOOR_Z + 0.5)),
            L('Ladder up the tower', (lx + 0.5, 2, lz + 0.5)),
        ]),
        ('loft', HALL_CEILING + 1, 'the grain loft and the stone floor', [
            L('Hay bales along the low eaves', (1.5, 6.5, 4.5)),
            L('Barrels of grain', (2.5, 6.5, 1.5)),
            L('Loading door (front gable)', (LOFT_DOOR[0] + 0.5, 6.5, 0.5)),
            L('Stair down, railed hole', (5.5, 6.5, 7.5)),
            L('Oven chimney', (OVEN[1][0] + 0.5, 6.5, OVEN[1][1] + 0.5)),
            L('Millstone: grindstone on a smooth stone bed', (SHAFT[0] + 0.5, 6.5, SHAFT[1] + 0.5)),
            L('Ladder', (lx + 0.5, 6.5, lz + 0.5)),
        ]),
        ('bin', TOWER_FLOORS[2] + 2, 'the tower\'s bin floor', [
            L('Grain bins: hay bales and a barrel', (-6.5, 12, 6.5)),
            tower_lab(12, 'Upright shaft from the millstone'),
            L('Ladder', (lx + 0.5, 12, lz + 0.5)),
        ]),
        ('sack', TOWER_FLOORS[3] + 2, 'the tower\'s sack floor', [
            L('Chests and a barrel for sacks', (-5.5, 17, 6.5)),
            tower_lab(17, 'Upright shaft'),
            L('Ladder', (lx + 0.5, 17, lz + 0.5)),
        ]),
        ('cap', WINDSHAFT_Y + 1, 'the tower\'s cap floor', [
            L('Windshaft out to the sails', (SHAFT[0] + 0.5, 25, 0.5)),
            L('Brake wheel: spruce planks', (SHAFT[0] - 0.5, 25, BRAKE_WHEEL_Z + 0.5)),
            L('Ladder top', (lx + 0.5, 25, lz + 0.5)),
        ]),
    ]
    for key, cy, what, labels in plans:
        clip = {'y': (None, cy)}
        if key in ('bin', 'sack', 'cap'):
            clip = {'y': (cy - (5 if key == 'cap' else 4), cy), 'x': (TOWER_X[0] - 3, TOWER_X[1] + 3), 'z': (0, TOWER_Z[1] + 1)}
        elif key == 'cellar':
            clip = {'y': (None, cy)}
        render(w, ortho('top'), f'{OUT}/{NAME}_plan_{key}.png', clip=clip,
               title=f'Palespire mill and granary: plan cut at y {cy}, {what}', note=note if key == 'ground' else None,
               scale=SCALE_PLAN, ruler=True, style=cut_style, refine=True, labels=labels)

    sz = SHAFT[1]
    render(g, ortho('front'), f'{OUT}/{NAME}_section.png', clip={'z': (sz, None)},
           title=f'Palespire mill and granary: section through the tower and the hall (z >= {sz})', note=note,
           scale=SCALE_ELEV, ruler=True, style=cut_style, refine=True, labels=[
               L('Cap room: the windshaft meets the upright shaft', (SHAFT[0] + 0.5, WINDSHAFT_Y + 0.5, sz)),
               L('Sack floor (y 16)', (TOWER_X[0] + 1.5, 16.5, sz)),
               L('Bin floor (y 11)', (TOWER_X[0] + 1.5, 11.5, sz)),
               L('Stone floor: the millstone (y 6)', (SHAFT[0] + 0.5, 6.5, sz)),
               L('Meal floor (y 1), passage to the hall', (-1.5, 1.5, sz)),
               L('Ladder through every floor', (LADDER[0] + 0.5, 13.5, LADDER[1])),
               L('Grain loft under the roof (y 6)', (5.5, 7.5, sz)),
               L('Loft stair along the back wall', (4.5, 3.5, 7.5)),
               L('Hall ground floor (y 1)', (7.5, 1.5, sz)),
               L('Cellar stair', (9.5, -2, sz)),
               L('Cellar: 4 rows of air (y -4)', (5.5, -2.5, sz)),
           ])

    cuts = [
        ('cellar', (CELLAR_FLOOR, CELLAR_FLOOR + 2), {'x': (-1, HALL_WIDE), 'z': (-1, HALL_DEEP)}, 'the cellar', [
            L('Cool store: barrels on packed ice', (2.5, -3.5, 1.5)),
            L('Chests along the left wall', (1.5, -3.5, 4.5)),
            L('Barrels along the back wall', (4.5, -3, 7.5)),
            L('Stair up to the hall', (9.5, -3.5, 5.5)),
        ]),
        ('ground', (0, CUT_ROWS), {}, 'the ground floor', [
            L('Bake oven: smoker and furnace', (8.5, 1.5, 7)),
            L('Cellar stair, railed: down to the cellar', (9.5, 1, 3.5)),
            L('Loft stair', (3.5, 2.5, 7.5)),
            L('Composter: farmer\'s job block', (2.5, 1.5, 1.5)),
            L('Flour barrels', (1.5, 2.5, 1.5)),
            L('Passage into the tower', (-0.5, 2, HALL_DOOR_Z + 0.5)),
            L('Meal floor: sacks (barrels), a chest', (-6.5, 2, 2.5)),
            L('Ladder up the tower', (lx + 0.5, 2.5, lz + 0.5)),
            L('Tower door', (TOWER_X[0], 1.5, TOWER_DOOR_Z + 0.5)),
        ]),
        ('loft', (HALL_CEILING, HALL_CEILING + 1), {}, 'the grain loft and the stone floor', [
            L('Hay bales along the low eaves', (HALL_WIDE - 1.5, 6.5, 3.5)),
            L('Barrels of grain', (2.5, 6.5, 1.5)),
            L('Loading door', (LOFT_DOOR[0] + 0.5, 6.5, 0.5)),
            L('Rail round the stair hole', (5.5, 6.5, 6.5)),
            L('Oven chimney', (OVEN[1][0] + 0.5, 6.5, OVEN[1][1] + 0.5)),
            L('Millstone: grindstone on a smooth stone bed', (SHAFT[0] + 0.5, 6.8, SHAFT[1] + 0.5)),
            L('Upright shaft', (SHAFT[0] + 0.5, 6.8, SHAFT[1] + 0.5)),
            L('Ladder', (lx + 0.5, 6.5, lz + 0.5)),
        ]),
        ('bin', (TOWER_FLOORS[2], TOWER_FLOORS[2] + CUT_ROWS), {'x': (TOWER_X[0] - 2, TOWER_X[1] + 2), 'z': (0, TOWER_Z[1] + 1)},
         'the tower\'s bin floor', [
             L('Grain bins: hay bales', (-6.5, 12.5, 6.5)),
             L('Barrel of grain', (-3.5, 12, 2.5)),
             L('Upright shaft', (SHAFT[0] + 0.5, 12.5, SHAFT[1] + 0.5)),
             L('Ladder', (lx + 0.5, 12.5, lz + 0.5)),
         ]),
        ('sack', (TOWER_FLOORS[3], TOWER_FLOORS[3] + CUT_ROWS), {'x': (TOWER_X[0] - 2, TOWER_X[1] + 2), 'z': (0, TOWER_Z[1] + 1)},
         'the tower\'s sack floor', [
             L('Chests for sacks', (-5, 16.5, 6.5)),
             L('Barrel', (-3.5, 17, 2.5)),
             L('Upright shaft', (SHAFT[0] + 0.5, 17.5, SHAFT[1] + 0.5)),
             L('Ladder', (lx + 0.5, 17.5, lz + 0.5)),
         ]),
        ('cap', (TOWER_FLOORS[4], WINDSHAFT_Y + 1), {'x': (TOWER_X[0] + 1, TOWER_X[1] + 2), 'z': (BRAKE_WHEEL_Z, TOWER_Z[1] + 1)},
         'the tower\'s cap floor', [
             L('Windshaft, out through the front wall to the sails', (SHAFT[0] + 0.5, WINDSHAFT_Y + 1, BRAKE_WHEEL_Z + 1.5)),
             L('Brake wheel: spruce planks', (SHAFT[0] - 0.5, WINDSHAFT_Y - 0.5, BRAKE_WHEEL_Z)),
             L('Upright shaft down to the millstone', (SHAFT[0] + 0.5, 22, SHAFT[1] + 0.5)),
             L('Ladder top', (lx + 0.5, 21.5, lz + 0.5)),
         ]),
    ]
    for key, (y0, y1), extra, what, labels in cuts:
        clip = {'y': (y0, y1), **extra}
        render(w, cam(yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/{NAME}_cutaway_{key}.png', clip=clip,
               title=f'Palespire mill and granary: {what}, cut away above y {y1}', scale=SCALE_CUT, style=cut_style,
               refine=True, labels=labels)

    from blockrender.export import export, Placement
    export(w, f'{OUT}/{NAME}_3d/{NAME}', formats=('litematic', 'nbt', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name=NAME, title='Palespire mill and granary',
           note=('The Palespire mill and granary: a 9 x 9 stone windmill tower (five floors by ladder, a grindstone '
                 'millstone, a deepslate brick cap to y 34 and four sails on its front) against an 11 x 9 granary hall '
                 '(bake oven corner, composter, a grain loft under the roof by a spruce stair) with a cool storage '
                 'cellar 4 rows high under it by a stone brick stair. Sizes are proposals (ESTIMATE). No site is given '
                 'yet: x and z are the hall\'s own frame (its front-left corner at X 0, Z 0, the tower at negative X) '
                 'and its floor course is at Y 64; the cellar goes 5 rows down (dig it out before pasting). '
                 'The front faces north.'))


if __name__ == '__main__':
    main()
