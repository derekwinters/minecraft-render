"""The dormer cottage as the farmhouse KIT design: the two approved exteriors (USER, Derek:
"Original and white are awesome I like both ... I approve both designs for the kit we're
building") with the settled interior program inside them.

    base  "Farmhouse cottage, spruce": the original spruce board-and-batten cottage
          (cottage_palettes.OPTIONS['base'], oak fence porch posts)
    a     "Farmhouse cottage, white pale oak": the white farmhouse
          (cottage_palettes.OPTIONS['a'])

Both share one plan; only the materials differ (EXTERIOR from the approved palette,
INTERIOR from INTERIORS below). The exterior is exterior_studies.design1 exactly as
approved: house 8 x 6 (x 4..11, z 6..11), full-width front porch 8 x 2 (z 4..5),
1.5 storeys with two dormers, on the single 16 x 16 farmhouse plot with its grass ring.
The interior only adds blocks inside the walls, opens the knee wall behind each dormer
window (hidden from outside) and digs the basement under the plot.

The settled requirements (USER, Dec 2026) and how they are met:
  * all storage in a BASEMENT reached by real stairs, no ladders: the current farmhouse's
    whole program (two copper-golem sorter cells with 7 labelled chests each, seed store,
    tool store and tool racks, compost bay, feed store) in a 8 x 10 cellar under the house,
    the porch and the grass ring (x 3..10, z 3..12 inside), reached by a straight cellar
    stair of 7 steps;
  * main level decorative and functional: kitchen run (sink, smoker, furnace, crafting
    table), the hearth in the existing chimney, a dining table with three chairs;
  * three beds upstairs in the half storey, under the dormers, reached by a straight
    stair of 5 steps;
  * welcoming, not industrial: wood floors and furniture, brick or mud-brick hearth and
    cellar walls, no slate, deepslate or cobble.

The two stairs share the back row (z 10): the main stair climbs east along the back wall,
from beside the dining table to the upper landing in the south-east corner (x 10, z 10);
the cellar stair starts under that landing, past the main stair's tall end, and runs down
toward the front along the east wall (x 10) into the basement hall under the porch.

Frame: the plot's (exterior_kit / ranch_kit): x 0..15 west -> east, z 0..15 north (front,
-z) -> south, y 0 = the yard's walking level (grass top; grass blocks at y -1). Inclusive
ranges throughout.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import exterior_kit as X                                 # noqa: E402
import exterior_studies as S                             # noqa: E402
import cottage_palettes as CP                            # noqa: E402
import ranch_kit as K                                    # noqa: E402
from castlekit import parts as P                         # noqa: E402

# ---------------------------------------------------------------- the two kit designs
DESIGNS = {                  # USER (approved): palette key in cottage_palettes.OPTIONS
    'base': dict(slug='spruce', name='Farmhouse cottage, spruce',
                 short='Spruce cottage'),
    'a': dict(slug='white-pale-oak', name='Farmhouse cottage, white pale oak',
              short='White pale-oak cottage'),
}

# ---------------------------------------------------------------- vertical frame
F = X.FLOOR                  # ESTIMATE (approved exterior): main level y 1, one step above the yard
UP = S.D1_GIRT_Y + 1         # PROPOSAL: upper floor walking level y 6: the loft floor is one board
                             # (y 5) on the girt line, so the main level keeps 4 clear rows (y 1..4)
                             # and the approved half-storey side windows (y 6..7) stay at sill height.
                             # (A 2-thick floor would leave 3 clear rows downstairs; see README)
B = -6                       # PROPOSAL: basement walking level y -6: 4 clear rows (y -6..-3), a
                             # plank ceiling at y -2 under the yard's own ground (y -1, grass
                             # left in place), floor y -7 on a slab y -8
HEADROOM = K.HEADROOM        # USER (settled, ranch_kit): 3 clear rows over every step

# ---------------------------------------------------------------- the house (from the approved exterior)
BODY = S.D1_BODY             # USER (approved): walls x 4..11, z 6..11
INNER = (BODY[0] + 1, BODY[1] - 1, BODY[2] + 1, BODY[3] - 1)   # DERIVED: x 5..10, z 7..10 (6 x 4)
CHIMNEY = S.D1_CHIMNEY       # USER (approved): stack at (9, 9), from the main floor up
DORMER_ALCOVES = [(dx + 1, BODY[2]) for dx in S.D1_DORMERS]    # DERIVED: knee wall opened behind
                             # each dormer window: (5, 6) and (10, 6), y 6..7 (hidden from outside)
FRONT_DOOR = (S.D1_DOOR_X, BODY[2])        # USER (approved): (8, 6)
BACK_DOOR = (S.D1_BACK_DOOR_X, BODY[3])    # USER (approved): (8, 11)

# ---------------------------------------------------------------- stairs
STAIR_ROW = INNER[3]         # PROPOSAL: the main stair climbs east along the back row z 10
UP_X0 = INNER[0]             # PROPOSAL: its lowest tread at x 5; 5 treads (y 1..5) to x 9,
                             # upper landing (10, 10) at y 6
UP_FOOT = (INNER[0], STAIR_ROW - 1)   # PROPOSAL: foot landing beside the first tread, (5, 9)
CELLAR_X = INNER[1]          # PROPOSAL: the cellar stair runs down the east column x 10
CELLAR_TOP_Z = STAIR_ROW     # PROPOSAL: top tread (10, 10) flush with the main floor (y 0), under
                             # the upper landing; 7 treads down toward the front to (10, 4) at y -6
CELLAR_TOP_LANDING = (CELLAR_X - 1, STAIR_ROW)   # PROPOSAL: step onto it from (9, 10), under the
                             # main stair's tall end (4 clear rows)

# ---------------------------------------------------------------- main level (all PROPOSAL)
KITCHEN = [(5, 7, 'cauldron', dict(level=3, fill='water')),     # sink under the front window
           (6, 7, 'smoker', dict(facing='+z', lit=True)),
           (7, 7, 'furnace', dict(facing='+z', lit=True)),
           (6, 10, 'crafting_table', {})]                        # tucked under the 2nd stair tread
TABLE = [(6, 8), (6, 9)]     # PROPOSAL: dining table (top slabs), a candle and a cake on it
CHAIRS = [(5, 8, '-x'), (7, 8, '+x'), (7, 9, '+x')]   # PROPOSAL: chairs (stairs, back to facing)
HALL_X = S.D1_DOOR_X         # DERIVED: the front and back doors line up: a runner down x 8
WELL_RAIL = [(9, 7)]         # PROPOSAL: fence between the hall and the cellar well (z 8 and z 9 are
                             # the chimney breast and the hearth)
HEARTH_BREAST = (9, 8)       # PROPOSAL: brick breast in front of the stack, main level only
MAIN_LAMPS = [(6, 8), (8, 7)]            # PROPOSAL: lanterns hung from the loft floor (y 4)

# ---------------------------------------------------------------- upper floor (all PROPOSAL)
BEDS = [(6, 7, '-x'), (7, 7, '+x'), (9, 7, '+x')]   # foot cell, pillow direction: three beds end
                             # to end along the front wall, heads under the two dormers
UP_RAIL = [(6, 9), (7, 9), (8, 9)]       # fence along the open stair well (z 10)
UP_SHELF = (5, 10)           # bookshelf closing the well's west end
UP_TABLE = (5, 9)            # bedside table with a candle
UP_LAMPS = [(7, 8), (10, 9)]             # lanterns hung under the roof (y 9)

# ---------------------------------------------------------------- basement (all PROPOSAL)
CELLAR = (2, 11, 2, 13)      # PROPOSAL: outer walls x 2..11, z 2..13: inside x 3..10, z 3..12
                             # (8 x 10), under the house, the porch and the front and back grass
                             # ring; the east wall is under the house's east wall. Inside the
                             # plot's usable 12 x 12 (x, z 2..13): the lanes are untouched
PARTITION_Z = 7              # PROPOSAL: wall closing the two sorter cells (z 8..12) from the hall
CELL_DIVIDER_X = 6           # PROPOSAL: 1-thick wall between the cells (3 x 5 inside each)
SORTER = [                   # PROPOSAL: the current farmhouse's two sorter cells and their items
    dict(id='crops', title='Crops and seeds', door=3, button=4, copper=5, golem=(4, 10),
         chests=[(3, 12, '-z', 'wheat'), (4, 12, '-z', 'carrot'), (5, 12, '-z', 'potato'),
                 (3, 11, '+x', 'beetroot'), (3, 10, '+x', 'wheat_seeds'),
                 (3, 9, '+x', 'beetroot_seeds'), (5, 11, '-x', 'pumpkin_seeds')]),
    dict(id='animal', title='Animal products', door=9, button=8, copper=7, golem=(8, 10),
         chests=[(7, 12, '-z', 'egg'), (8, 12, '-z', 'feather'), (9, 12, '-z', 'leather'),
                 (9, 11, '-x', 'wool_white'), (9, 10, '-x', 'raw_meat'),
                 (9, 9, '-x', 'raw_chicken'), (7, 11, '+x', 'paper')]),
]
SEED_STORE = dict(           # PROPOSAL: seed chests on the hall's west wall, seed barrels in the
    chests=[(3, 4, '+x', 'wheat_seeds'), (3, 5, '+x', 'beetroot_seeds')],   # front corner
    barrels=[(3, 3, 'pumpkin_seeds'), (4, 3, 'potato')])
TOOL_STORE = dict(chest=(5, 3, '+z', 'shears'),     # PROPOSAL: tool chest and racks (item frames)
                  racks=[(3, ('axe', 'shovel')), (4, ('pickaxe', 'shovel')),
                         (5, ('axe', 'hoe')), (7, ('hoe', 'pickaxe'))])
COMPOST = dict(columns=(6, 8), chest=7, z=3)   # PROPOSAL: barrel > hopper > composter > hopper
                                               # into the bone meal chest, front wall
FEED = dict(barrels=(9, 4, ('wheat', 'bone_meal')), hay=(9, 5, 2))   # PROPOSAL: two stacked barrels,
                                               # a 2-high hay stack, beside the foot of the stair
CELLAR_LAMPS = [(5, 5), (8, 5)]                # PROPOSAL: hall lanterns (each cell has one too)
BUTTON = K.BUTTON

# ---------------------------------------------------------------- interior materials per design
INTERIORS = {
    # PROPOSAL: warm oak floors and dark-oak furniture against the spruce walls, spruce stairs,
    # red rugs; brick hearth (its chimney); mud-brick cellar (its plinth) with spruce boards
    'base': dict(floor='oak_planks', subfloor='spruce_planks', loft='oak_planks',
                 chair='dark_oak_stairs', table='dark_oak_slab', rail='oak_fence',
                 tread='spruce_stairs', carpet='red_carpet',
                 beds=('red_bed', 'blue_bed', 'red_bed'), hearth='bricks',
                 cellar_wall='mud_bricks', cellar_base='packed_mud', cellar_floor='spruce_planks',
                 cellar_slab='packed_mud', cellar_ceiling='spruce_planks', fill='mud_bricks',
                 summary='Oak floors, dark-oak table and chairs, spruce stairs, red rugs, red and '
                         'blue beds; mud-brick cellar with spruce floor and ceiling'),
    # PROPOSAL: spruce floors (its spruce porch deck), pale-oak furniture and rails, dark-oak
    # stairs (its roof and door), green rugs (its green shutters), white and green beds;
    # red-brick hearth and cellar (its plinth and chimney) with pale-oak ceiling
    'a': dict(floor='spruce_planks', subfloor='spruce_planks', loft='spruce_planks',
              chair='pale_oak_stairs', table='pale_oak_slab', rail='pale_oak_fence',
              tread='dark_oak_stairs', carpet='green_carpet',
              beds=('white_bed', 'green_bed', 'white_bed'), hearth='bricks',
              cellar_wall='bricks', cellar_base='bricks', cellar_floor='spruce_planks',
              cellar_slab='bricks', cellar_ceiling='pale_oak_planks', fill='bricks',
              summary='Spruce floors, pale-oak table, chairs and rails, dark-oak stairs, green '
                      'rugs, white and green beds; red-brick cellar with spruce floor and '
                      'pale-oak ceiling'),
}
STORE_BLOCKS = K.STORE_BLOCKS
FRAME_WALL = K.FRAME_WALL


# ---------------------------------------------------------------- treads
def up_treads():
    """Main stair, lowest first: (x, y, z), climbing +x from F to UP along the back row."""
    return [(UP_X0 + k, F + k, STAIR_ROW) for k in range(UP - F)]


def cellar_treads():
    """Cellar stair, lowest first (climbing +z): from the basement (B) up to the main
    floor (top tread at y 0, flush with it, at (10, 10))."""
    n = 0 - B + 1
    return [(CELLAR_X, B + k, CELLAR_TOP_Z - (n - 1) + k) for k in range(n)]


def up_landing():
    x, y, z = up_treads()[-1]
    return (x + 1, z)


def cellar_foot():
    x, y, z = cellar_treads()[0]
    return (x, z - 1)


# ---------------------------------------------------------------- the design
def shell_builder(key):
    """The approved exterior alone (what cottage_palettes renders)."""
    return CP.builder(key)


def builder(key):
    """Exterior (approved) + interior + basement, for exterior_kit.assemble."""
    name, pal, cap = CP.OPTIONS[key]
    I = INTERIORS[key]

    def b(c):
        info = S.design1(c, pal, title=DESIGNS[key]['name'], materials=cap[0])
        info.update(interior(c, info, I))
        info.update(key=key, palette=pal, interior=I, design=DESIGNS[key])
        return info
    return b


def assemble(key, wd=None):
    return X.assemble(builder(key), wd)


def interior(c, info, I):
    x0, x1, z0, z1 = INNER
    M = info['M']
    # ---- basement first (it digs under the floor), then the floors and stairs
    cel = basement(c, I)
    # main floor (y 0) and its subfloor (y -1) inside the walls
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, 0, z, I['floor'])
            c.put(x, -1, z, I['subfloor'])
    # loft floor: one board on the girt line (y 5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) != CHIMNEY:
                c.put(x, UP - 1, z, I['loft'])
    # dormer alcoves: open the knee wall behind each dormer window
    for ax, az in DORMER_ALCOVES:
        for y in range(UP, S.D1_WALL_TOP + 1):
            c.remove(ax, y, az)
    # ---- the main stair: 5 treads along the back row, open underneath (the back door
    # passes under its 4th tread), HEADROOM clear over each (holes in the loft floor)
    ut = up_treads()
    for x, y, z in ut:
        c.put(x, y, z, I['tread'], facing='+x')
        c.clear(x, y + 1, z, x, y + HEADROOM, z)
    # ---- the cellar stair: 7 treads down the east column, solid under each, HEADROOM
    # clear over each (the open well in the main floor, through the ceiling under the porch)
    ct = cellar_treads()
    for x, y, z in ct:
        if y > B:
            c.fill(x, B, z, x, y - 1, z, I['fill'])
        c.put(x, y, z, I['tread'], facing='+z')
        c.clear(x, y + 1, z, x, y + HEADROOM, z)
    # ---- hearth: breast in front of the stack, a campfire in its base, the opening over it
    hx, hz = CHIMNEY
    bx, bz = HEARTH_BREAST
    for y in range(F, UP - 1):
        c.put(bx, y, bz, I['hearth'])
    c.put(hx, F, hz, 'campfire', lit=True, facing='-x')
    c.remove(hx, F + 1, hz)
    # ---- rails
    for x, z in WELL_RAIL:
        c.put(x, F, z, I['rail'])
    # ---- kitchen, dining, hall runner, lights
    for x, z, blk, kw in KITCHEN:
        c.put(x, F, z, blk, **kw)
    for x, z in TABLE:
        c.put(x, F, z, I['table'], half='top')
    c.put(TABLE[0][0], F + 1, TABLE[0][1], 'candle', lit=True)
    c.put(TABLE[1][0], F + 1, TABLE[1][1], 'cake')
    for x, z, f in CHAIRS:
        c.put(x, F, z, I['chair'], facing=f)
    for z in range(z0, z1 + 1):
        c.put(HALL_X, F, z, I['carpet'])
    for x, z in MAIN_LAMPS:
        c.put(x, UP - 2, z, 'lantern', hanging=True)
    # ---- upstairs: three beds, rails round the well, a bedside table, lights, flowers
    beds = []
    for (x, z, f), blk in zip(BEDS, I['beds']):
        P.bed(c, x, UP, z, blk, f)
        beds.append((x, z, blk, f))
    for x, z in UP_RAIL:
        c.put(x, UP, z, I['rail'])
    c.put(UP_SHELF[0], UP, UP_SHELF[1], 'bookshelf')
    tx, tz = UP_TABLE
    c.put(tx, UP, tz, I['table'], half='top')
    c.put(tx, UP + 1, tz, 'candle', lit=True)
    for x in range(x0, x1 + 1):
        c.put(x, UP, z0 + 1, I['carpet'])
    for ax, az in DORMER_ALCOVES:
        c.put(ax, UP, az, 'flower_pot', plant='red_tulip' if ax < 8 else 'cornflower')
    for x, z in UP_LAMPS:
        c.put(x, info['tops'][(x, z)] - 1, z, 'lantern', hanging=True)
    return dict(up=UP, B=B, inner=INNER, up_treads=ut, up_landing=up_landing(),
                up_foot=UP_FOOT, treads=ct, landing=CELLAR_TOP_LANDING, foot=cellar_foot(),
                beds=beds, hearth=CHIMNEY, kitchen=KITCHEN, cellar=cel,
                front_door=FRONT_DOOR, back_door=BACK_DOOR)


def basement(c, I):
    """The cellar under CELLAR with the whole storage program. Returns info."""
    x0, x1, z0, z1 = CELLAR
    c.clear(x0, B - 2, z0, x1, -2, z1)                  # dig (the yard's ground y -1 stays)
    for y in range(B - 2, -1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    c.put(x, y, z, I['cellar_base'] if y == B else I['cellar_wall'])
    c.fill(x0 + 1, B - 2, z0 + 1, x1 - 1, B - 2, z1 - 1, I['cellar_slab'])
    c.fill(x0 + 1, B - 1, z0 + 1, x1 - 1, B - 1, z1 - 1, I['cellar_floor'])
    c.fill(x0 + 1, -2, z0 + 1, x1 - 1, -2, z1 - 1, I['cellar_ceiling'])

    def wall(x, z):
        for y in range(B, -2):
            c.put(x, y, z, I['cellar_base'] if y == B else I['cellar_wall'])

    def frame(x, y, z, w, item):
        c.put(x, y, z, 'item_frame', wall=w, item=item)

    for x in range(x0 + 1, CELLAR_X):                   # partition x 3..9 (the stair is x 10)
        wall(x, PARTITION_Z)
    for z in range(PARTITION_Z + 1, z1):
        wall(CELL_DIVIDER_X, z)
    for z in range(CELLAR_TOP_Z + 1, z1):               # solid behind the top of the flight
        wall(CELLAR_X, z)
    hall = '-z'
    cells = []
    for cell in SORTER:
        cx, dx, bx = cell['copper'], cell['door'], cell['button']
        c.put(cx, B, PARTITION_Z, 'copper_chest', facing=hall)
        c.put(cx, B + 1, PARTITION_Z, 'glass')
        frame(cx, B + 2, PARTITION_Z - 1, '+z', 'paper')
        for half, dy in (('lower', 0), ('upper', 1)):
            c.put(dx, B + dy, PARTITION_Z, 'iron_door', facing=hall, hinge='left', open=False,
                  half=half)
        c.put(bx, B + 1, PARTITION_Z - 1, BUTTON, facing='-z')
        c.put(bx, B + 1, PARTITION_Z + 1, BUTTON, facing='+z')
        gx, gz = cell['golem']
        c.put(gx, B, gz, 'copper_golem', facing='-z')
        c.put(gx, B + 3, gz, 'lantern', hanging=True)
        for x, z, f, item in cell['chests']:
            c.put(x, B, z, 'chest', facing=f)
            frame(x, B + 1, z, FRAME_WALL[f], item)
        cells.append(cell)
    store = []
    for x, z, f, item in SEED_STORE['chests']:
        c.put(x, B, z, 'chest', facing=f)
        frame(x, B + 1, z, FRAME_WALL[f], item)
        store.append((x, z, 'seed', item))
    for x, z, item in SEED_STORE['barrels']:
        c.put(x, B, z, 'barrel')
        frame(x, B + 1, z, '-y', item)
        store.append((x, z, 'seed', item))
    tx, tz, tf, titem = TOOL_STORE['chest']
    c.put(tx, B, tz, 'chest', facing=tf)
    frame(tx, B + 1, tz, FRAME_WALL[tf], titem)
    store.append((tx, tz, 'tool', titem))
    for x, (lo, hi) in TOOL_STORE['racks']:
        frame(x, B + 2, z0 + 1, '-z', lo)
        frame(x, B + 3, z0 + 1, '-z', hi)
    bz, bx = COMPOST['z'], COMPOST['chest']
    for cx in COMPOST['columns']:
        c.put(cx, B + 3, bz, 'barrel')
        c.put(cx, B + 2, bz, 'hopper', facing='down')
        c.put(cx, B + 1, bz, 'composter', level=3, fill='compost')
        c.put(cx, B, bz, 'hopper', facing='+x' if cx < bx else '-x')
    c.put(bx, B, bz, 'chest', facing='+z')
    frame(bx, B + 1, bz, '-z', 'bone_meal')
    fx, fz, items = FEED['barrels']
    for k, item in enumerate(items):
        c.put(fx, B + k, fz, 'barrel')
    frame(fx, B + len(items), fz, '-y', items[-1])
    store.append((fx, fz, 'feed', '+'.join(items)))
    hx, hz, hh = FEED['hay']
    for k in range(hh):
        c.put(hx, B + k, hz, 'hay_block', axis='y')
    for x, z in CELLAR_LAMPS:
        c.put(x, B + 3, z, 'lantern', hanging=True)
    return dict(cells=cells, store=store, box=CELLAR)


# ---------------------------------------------------------------- the exterior zone (tests, docs)
def interior_zone(tops):
    """Positions the interior may change: inside the walls from the subfloor (y -1) up to
    just under the roof, the two dormer alcoves, and everything below the yard's ground
    (y <= -2). Everything else must match the approved exterior block for block."""
    x0, x1, z0, z1 = INNER
    zone = set()
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(-1, tops[(x, z)]):
                zone.add((x, y, z))
    for ax, az in DORMER_ALCOVES:
        for y in range(UP, S.D1_WALL_TOP + 1):
            zone.add((ax, y, az))
    for x, y, z in cellar_treads():                     # the stair's headroom under the front
        for yy in range(y + 1, y + HEADROOM + 1):       # wall's plinth (y -1, out of sight)
            if yy == -1:
                zone.add((x, yy, z))
    return zone
