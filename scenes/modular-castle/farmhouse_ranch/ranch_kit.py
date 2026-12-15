"""Shared kit for the farmhouse concepts (farmhouse_ranch/concept_a.py and concept_b.py,
the two ranches, and concept_c.py, a story-and-a-half that adds an upper floor and an
inside stair on top of this kit): ALTERNATIVES to the current farmhouse (castlekit form
farmhouse_keeper), which they do not change. All sit on the farmhouse's own standalone plot
(wards/farmhouse_plot.json: one 16 x 16 chunk, 2-block lane border, usable 12 x 12).

Frame: the plot's own, as the farmhouse form: x 0..15 across the front (west -> east),
z 0..15 into the plot (front = -z = north, the door side), y 0 = the plot's walking
level (world Y 93, the grass top at y -1).

What the concepts share (the settled brief):
  * a main level one step above the yard (FLOOR = 1), walls 4 rows clear;
  * ALL storage in a basement under the whole 12 x 12 usable area, reached by a real
    straight stair (no ladders): two copper-golem sorting cells (crops and seeds,
    animal products), the seed and tool store, the compost bay and the feed store,
    the same program as the current farmhouse's basement;
  * three beds, a kitchen, a hearth and living space (C puts the beds upstairs).

Every block here is a literal block id (the concepts pass their own material sets);
the drawing goes through a castlekit Canvas so castlekit's parts (stair_flight,
check_stair, chimney_fire) work unchanged.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.dirname(HERE)                               # scenes/modular-castle
ROOT = os.path.dirname(os.path.dirname(MC))
for _p in (MC, ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from blockrender import World                            # noqa: E402
from castlekit import Canvas, Ward                       # noqa: E402
from castlekit import parts as P                         # noqa: E402
from castlekit.ward import changed                       # noqa: E402

# ---------------------------------------------------------------- the plot (from the ward file)
WARD = 'farmhouse_plot'      # CODE: the current farmhouse's standalone plot file (unchanged)
BID = 'farmhouse'            # CODE: its building id in that file (only its plot box is used)
USABLE = (2, 13)             # USER: 16 x 16 plot, 2-block lane border -> usable x and z 2..13
OVERHEAD = 4                 # CODE (ward rule): lane cells stay clear from y -1 to y 3; eaves may
                             # overhang the lane from y 4 up

# ---------------------------------------------------------------- vertical frame (all concepts)
FLOOR = 1                    # ESTIMATE: main-level walking level, one step above the yard (a ranch
                             # on a low stem wall; the porch steps make up the one block)
WALL_TOP = 4                 # ESTIMATE: last wall row: 4 clear rows inside (y 1..4), the style's
                             # storey_clear (USER: 4 clear rows per storey)
CEILING = 5                  # ESTIMATE: flat plank ceiling over the rooms, roof space above it
ROOF0 = 5                    # ESTIMATE: the roof's eave level (level 0) sits on the wall head
B = -5                       # PROPOSAL: basement walking level: 4 clear rows (y -5..-2) under the
                             # 2-thick main floor (y 0 floor, y -1 slab; USER: floors 2 thick)
CELLAR_BOX = (2, 13, 2, 13)  # PROPOSAL: the basement fills the whole usable area (under the porch,
                             # veranda and yard too), walls 1 thick: 10 x 10 inside, as the current one
STAIR_X = 12                 # PROPOSAL: the stair column (inside column 9, along the east wall)
STAIR_Z0 = 5                 # PROPOSAL: its lowest tread (basement landing at z 4), climbing +z to the
                             # main-level landing at z 11: 6 treads, top tread flush with the floor
HEADROOM = 3                 # USER (settled): at least 3 clear rows over every step
STORE_BLOCKS = {'chest', 'barrel', 'copper_chest', 'hopper', 'composter', 'hay_block',
                'trapped_chest'}


def roles(name):
    """Canvas role resolver: every 'role' is already a literal block id."""
    return name


# ---------------------------------------------------------------- the world
def ward():
    return Ward(WARD)


def new_world(wd=None):
    """(world, ward, canvas, pad positions): the plot's pad layer and lanes (as the ward
    draws them for the current farmhouse), and a Canvas in the plot's frame."""
    wd = wd or ward()
    w, own, _, _ = wd.build(ids=[], pads=True)
    gx, _, gz, _ = wd.module_box(BID)
    c = Canvas(w, (gx, wd.g, gz), 0, roles)
    pads = {p for p in own.get('pads', ()) if p[1] == wd.g - 1}
    return w, wd, c, pads


def assemble(builder, wd=None):
    """Run a concept's builder on a fresh plot. Returns (world, ward, canvas, info, mine):
    mine = the house's blocks plus the plot's ground layer (y -1), the export set."""
    w, wd, c, pads = new_world(wd)
    x0, x1, z0, z1 = CELLAR_BOX
    c.clear(x0, B - 2, z0, x1, -1, z1)                     # dig the basement pit
    before = dict(w.blocks)
    info = builder(c)
    house = changed(w, before)
    gnd = {p for p in pads if p in w.blocks}
    mine = house | gnd
    info['house'] = house
    return w, wd, c, info, mine


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos if p in w.blocks}
    return out


# ---------------------------------------------------------------- plan helpers
def outline_cells(rects):
    """Union of inclusive rectangles (x0, x1, z0, z1) -> set of (x, z)."""
    return {(x, z) for x0, x1, z0, z1 in rects for x in range(x0, x1 + 1)
            for z in range(z0, z1 + 1)}


def perimeter(cells):
    """Cells of a footprint with at least one of the 8 neighbours outside it."""
    return {(x, z) for x, z in cells
            if any((x + dx, z + dz) not in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1))}


def corners(cells):
    """Perimeter cells where the outline turns (convex or concave corners): not part of
    a straight run along x or along z."""
    per = perimeter(cells)
    return {(x, z) for x, z in per
            if not ((x - 1, z) in per and (x + 1, z) in per)
            and not ((x, z - 1) in per and (x, z + 1) in per)}


def shell(c, cells, M, post_y=(1, WALL_TOP)):
    """Walls of a single-storey body on footprint `cells`: base course at y 0, walls
    y 1..WALL_TOP, posts at the corners, the floor (y 0) and the slab under it (y -1)
    inside, a flat ceiling at CEILING. Returns (perimeter, interior)."""
    per = perimeter(cells)
    inner = cells - per
    for x, z in per:
        c.put(x, 0, z, M['base'])
        c.put(x, -1, z, M['ceiling_slab'])
        for y in range(1, WALL_TOP + 1):
            c.put(x, y, z, M['wall'])
    for x, z in corners(cells):
        for y in range(post_y[0], post_y[1] + 1):
            c.put(x, y, z, M['post'], axis='y')
    for x, z in inner:
        c.put(x, -1, z, M['ceiling_slab'])
        c.put(x, 0, z, M['floor'])
        for y in range(1, CEILING):
            c.remove(x, y, z)
        c.put(x, CEILING, z, M['ceiling'])
    return per, inner


def window(c, x, z, axis, M, y=FLOOR + 1, h=2):
    """Glass panes in the wall cell (x, z), rows y..y+h-1."""
    for k in range(h):
        c.put(x, y + k, z, M['glass'])


def door(c, x, z, facing, M, y=FLOOR, hinge='left'):
    c.door(x, y, z, M['door'], facing=facing, hinge=hinge)


def bed(c, x, z, block, facing, y=FLOOR):
    P.bed(c, x, y, z, block, facing)


def lantern(c, x, z, y=CEILING - 1):
    c.put(x, y, z, 'lantern', hanging=True)


def roof(c, levels, M, pitch, base=ROOF0, gable=None, keep=()):
    """Draw a roof from {(x, z): (level, facing)}; facing None = a ridge cell.
    pitch 'full': one row per level (stairs, ridge full blocks);
    pitch 'half': half a row per level (slabs: even levels bottom slabs, odd top slabs).
    gable: footprint perimeter cells whose wall is filled from WALL_TOP + 1 up to the
    roof (gable ends and the eave rows); on those a top slab becomes a full wall block.
    keep: cells left alone (posts that run up to the roof). Returns {(x, z): top y}."""
    gable = gable or set()
    tops = {}
    for (x, z), (lv, facing) in levels.items():
        if (x, z) in keep:
            continue
        if pitch == 'full':
            y = base + lv
            if facing is None:
                c.put(x, y, z, M['roof_block'])
            else:
                c.put(x, y, z, M['roof_stairs'], facing=facing)
            fill_to = y - 1
            tops[(x, z)] = y + 1
        else:
            y = base + lv // 2
            top = lv % 2 == 1
            if (x, z) in gable and top:                 # verge: a full block of the roof
                c.put(x, y, z, M['roof_block'])
                fill_to = y - 1
            else:
                c.put(x, y, z, M['roof_slab'], half='top' if top else 'bottom')
                fill_to = y - 1
            tops[(x, z)] = y + 1
        if (x, z) in gable:
            for yy in range(WALL_TOP + 1, fill_to + 1):
                c.put(x, yy, z, M['gable'])
    return tops


def stair(c, M, x=STAIR_X, z0=STAIR_Z0):
    """The cellar stair: 6 treads from the basement (B) to the main floor (FLOOR),
    climbing +z in column x, solid under every tread, HEADROOM clear rows over each
    (through the floor where it passes under it). Returns the treads, lowest first."""
    P.stair_flight(c, x, x, z0, B, FLOOR, '+z', step=M['stair'], fill=M['stair_fill'],
                   headroom=HEADROOM)
    return [(x, B + k, z0 + k) for k in range(FLOOR - B)]


def stair_well(treads):
    """Main-level cells over the flight that must stay open (the walking row y FLOOR
    is inside some tread's headroom), and floor cells removed (y 0)."""
    walk, holes = [], []
    for x, y, z in treads:
        if y + HEADROOM >= FLOOR:
            walk.append((x, z))
        if y + HEADROOM >= 0 and y < 0:
            holes.append((x, z))
    return walk, holes


def chimney(c, x, z, y0, top, masonry, trapdoor):
    """A 1 x 1 stack of `masonry` from y0 to top - 1, with the style's chimney fire
    (campfire on the top row, a ring of open trapdoors round it: the greymantle
    'trapdoor' housing, so the smoke shows and the fire does not)."""
    for y in range(y0, top):
        c.put(x, y, z, masonry)
    opts = P.chimney_opts(type('p', (), {'chimney': {'fire': True, 'housing': 'trapdoor',
                                                     'signal_hay': False}})())
    return P.chimney_fire(c, x, z, top, opts, fire='campfire', base='hay_block', role=masonry,
                          trapdoor=trapdoor)


def yard(c, cells, block='grass_block'):
    """Ground top (y -1) on usable cells the house leaves open."""
    for x, z in cells:
        c.put(x, -1, z, block)


# ---------------------------------------------------------------- the basement (shared program)
FRAME_WALL = {'-z': '+z', '+z': '-z', '+x': '-x', '-x': '+x'}   # chest facing -> wall of its frame

# inside cells ix 0..9 (x 3..12), iz 0..9 (z 3..12); stair = ix 9, iz 2..7 (landing iz 1)
CELLS = [
    dict(id='crops', title='Crops and seeds', copper=1, door=3, button=2, golem=(2, 7),
         chests=[(0, 9, '-z', 'wheat'), (1, 9, '-z', 'carrot'), (2, 9, '-z', 'potato'),
                 (3, 9, '-z', 'beetroot'), (0, 8, '+x', 'wheat_seeds'),
                 (0, 7, '+x', 'beetroot_seeds'), (0, 6, '+x', 'pumpkin_seeds')]),
    dict(id='animal', title='Animal products', copper=8, door=6, button=7, golem=(7, 7),
         chests=[(6, 9, '-z', 'egg'), (7, 9, '-z', 'feather'), (8, 9, '-z', 'leather'),
                 (9, 9, '-z', 'wool_white'), (9, 8, '-x', 'raw_meat'),
                 (6, 8, '+x', 'raw_chicken'), (6, 7, '+x', 'paper')]),
]                                       # PROPOSAL: the current farmhouse's two sorter cells, with
                                        # the same items, turned to face a front hall
PARTITION_IZ = 4                        # PROPOSAL: wall row closing the cells (iz 5..9) from the hall
CELL_WALL = (4, 5)                      # PROPOSAL: 2-thick wall between the cells (as the current one)
STORE = dict(                           # PROPOSAL: the seed and tool store on the hall's front wall
    chests=[(1, 0, '+z', 'wheat_seeds'), (2, 0, '+z', 'beetroot_seeds')],
    barrels=[(0, 0, 'pumpkin_seeds'), (3, 0, 'potato')],
    tool_chest=(4, 0, '+z', 'shears'),
    racks=[(0, 0, '-z', ('axe', 'shovel')), (1, 0, '-z', ('pickaxe', 'shovel')),
           (2, 0, '-z', ('axe', 'hoe')), (4, 0, '-z', ('hoe', 'pickaxe'))])
COMPOST = dict(columns=(6, 8), bone_chest=(7, 0))  # PROPOSAL: barrel > hopper > composter > hopper > chest
FEED = dict(barrels=[(0, 1, 'wheat'), (0, 3, 'bone_meal')], hay=[(0, 2, 2)])   # PROPOSAL
CELLAR_LANTERNS = [(2, 2), (7, 2)]      # PROPOSAL: hall lanterns (each cell has one over its golem)
BUTTON = 'polished_blackstone_button'   # as the current farmhouse (golems press copper buttons only)


def basement(c, M):
    """The basement under CELLAR_BOX with the stair and the whole store. Returns info."""
    x0, x1, z0, z1 = CELLAR_BOX
    for y in range(B - 2, 0):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    c.put(x, y, z, M['cellar_base'] if y == B else M['cellar_wall'])
    c.fill(x0 + 1, B - 2, z0 + 1, x1 - 1, B - 2, z1 - 1, M['cellar_slab'])
    c.fill(x0 + 1, B - 1, z0 + 1, x1 - 1, B - 1, z1 - 1, M['cellar_floor'])
    c.fill(x0 + 1, -1, z0 + 1, x1 - 1, -1, z1 - 1, M['ceiling_slab'])

    def X(ix):
        return x0 + 1 + ix

    def Z(iz):
        return z0 + 1 + iz

    def pb(ix, y, iz, block, **kw):
        c.put(X(ix), y, Z(iz), block, **kw)

    def frame(ix, y, iz, wall, item):
        pb(ix, y, iz, 'item_frame', wall=wall, item=item)

    def wall(ix, iz):
        for y in range(B, B + 4):
            pb(ix, y, iz, M['cellar_base'] if y == B else M['cellar_wall'])

    for ix in range(0, 9):
        wall(ix, PARTITION_IZ)
    for ix in CELL_WALL:
        for iz in range(PARTITION_IZ + 1, 10):
            wall(ix, iz)
    hall = '-z'                                         # the hall is in front of the partition
    cells = []
    for cell in CELLS:
        ci, di, bi = cell['copper'], cell['door'], cell['button']
        pb(ci, B, PARTITION_IZ, 'copper_chest', facing=hall)
        pb(ci, B + 1, PARTITION_IZ, 'glass')
        frame(ci, B + 2, PARTITION_IZ - 1, '+z', 'paper')
        for half, dy in (('lower', 0), ('upper', 1)):
            pb(di, B + dy, PARTITION_IZ, 'iron_door', facing=hall, hinge='left', open=False,
               half=half)
        pb(bi, B + 1, PARTITION_IZ - 1, BUTTON, facing='-z')
        pb(bi, B + 1, PARTITION_IZ + 1, BUTTON, facing='+z')
        gx, gz = cell['golem']
        pb(gx, B, gz, 'copper_golem', facing='-z')
        pb(gx, B + 3, gz, 'lantern', hanging=True)
        for ix, iz, face, item in cell['chests']:
            pb(ix, B, iz, 'chest', facing=face)
            frame(ix, B + 1, iz, FRAME_WALL[face], item)
        cells.append(dict(cell, chests=list(cell['chests'])))
    store = []
    for ix, iz, face, item in STORE['chests'] + [STORE['tool_chest']]:
        pb(ix, B, iz, 'chest', facing=face)
        frame(ix, B + 1, iz, FRAME_WALL[face], item)
        store.append((ix, iz, item))
    for ix, iz, item in STORE['barrels']:
        pb(ix, B, iz, 'barrel')
        frame(ix, B + 1, iz, '-y', item)
        store.append((ix, iz, item))
    for ix, iz, w_, (lo, hi) in STORE['racks']:
        frame(ix, B + 2, iz, w_, lo)
        frame(ix, B + 3, iz, w_, hi)
    bx, bz = COMPOST['bone_chest']
    for cx in COMPOST['columns']:
        pb(cx, B + 3, bz, 'barrel')
        pb(cx, B + 2, bz, 'hopper', facing='down')
        pb(cx, B + 1, bz, 'composter', level=3, fill='compost')
        pb(cx, B, bz, 'hopper', facing='+x' if cx < bx else '-x')
    pb(bx, B, bz, 'chest', facing='+z')
    frame(bx, B + 1, bz, '-z', 'bone_meal')
    for ix, iz, item in FEED['barrels']:
        pb(ix, B, iz, 'barrel')
        frame(ix, B + 1, iz, '-y', item)
        store.append((ix, iz, item))
    for ix, iz, hh in FEED['hay']:
        for k in range(hh):
            pb(ix, B + k, iz, 'hay_block', axis='y')
    for ix, iz in CELLAR_LANTERNS:
        pb(ix, B + 3, iz, 'lantern', hanging=True)
    return dict(cells=cells, store=store, X=X, Z=Z)
