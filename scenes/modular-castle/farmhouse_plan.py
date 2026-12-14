"""Farmhouse for the food farm: two-storey stone farmhouse on the free plot (3,2).

Plot (3,2) = chunk 168,-12, world X 2688..2703, Z -192..-177 (ward map). The food
farm strip (chunks 166..168,-11, food_farm_plan_d.py) lies south of it across the
street; the farm's 2-wide gate is at world X 2679..2680, Z -175. West: the tall
tower house (plot 2,2). North: the stable (plot 3,1). East: the curtain wall.

View: two flat top-down floor plans (cutaway, roof and upper walls removed; walls cut
at window height) in Derek's orientation, as the farm and ward plans: NORTH at the
BOTTOM, EAST on the LEFT (a true top view turned 180 degrees, not mirrored). The farm
is south of the house, so it is at the TOP of the image.

Local frame (the plot's): lx 0 = world X 2688 (x grows east), lz 0 = world Z -192
(z grows south). A block at local (lx, lz) goes on library x = X_MAX - lx,
z = lz - Z_MIN. Usable area (inside the 2-block lane border) lx 2..13, lz 2..13.

House (designed here, ESTIMATE): 11 x 8 outside (lx 2..12, lz 2..9), walls 1 thick,
two storeys on the kit vertical standard (storey = 6 rows: 2-row slab + 4 clear rows),
front door in the middle of the SOUTH wall facing the farm. The brief's 9 x 7 was too
small for a real stair (a 6-row rise needs 5 steps + a landing) beside a kitchen and a
store, so the house grew to 11 x 8; it still leaves a 4-row porch and front garden.

Style (kit.py / farm_kit.py): stone-brick body (70/18/12 plain/cracked/mossy), cobble
base course, deepslate-tile (slate) gable roof, dark oak doors, 2-row glass-pane windows
at floor + 1 and + 2, chiseled block over the door (as farm_kit.shed).

Sources: plot, lanes, neighbours, curtain and seam tower from the ward map (ward_map.py,
ward-layout/ward_map.md); farm from food_farm_plan_d.py; the brief (USER where marked);
everything else ESTIMATE.
"""
import importlib.util
import os
import sys

from blockrender import World, render, ortho, L, Style

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit as K  # noqa: E402

# ---------------------------------------------------------------- site (ward map)
WORLD_X0 = 2688           # world X of local x 0: plot (3,2) min X (ward map)
WORLD_Z0 = -192           # world Z of local z 0: plot (3,2) min Z (ward map)
PAD_Y = 92                # foundation pad Y; walk Y 93 (USER, ward file world.walk_y)
PASTE = (2688, 92, -192)  # min X, pad Y, min Z of the plot (USER / ward map paste corner)
PLOT = (0, 15, 0, 15)     # the plot, local x0, x1, z0, z1 (USER: 16 x 16)
USABLE = (2, 13, 2, 13)   # inside the 2-block lane border (USER: border 2, usable 12 x 12)
X_MIN, X_MAX = -11, 19    # drawn local x: west of the farm gate .. outer face of the seam tower
Z_MIN, Z_MAX = -5, 21     # drawn local z: the stable's edge .. two rows into the farm's plots

CURTAIN_E = (14, 17)      # wall_right X 2702..2705 (ward map; 4 thick = ward_map ASSUMPTION)
SEAM_TOWER = (14, 19, -2, 1)   # seam_right X 2702..2707 Z -194..-191 (ward map)
CURTAIN_H = 3             # drawn height, context only (ESTIMATE)
TOWER_H = 4               # drawn height, context only (ESTIMATE)
TALL_USABLE = (-14, -3, 2, 13)      # tall tower house (plot 2,2) usable X 2674..2685 (ward map)
STABLE_USABLE = (2, 13, -30, -3)    # stable (plots 3,0+3,1) usable Z -222..-195 (ward map)
FARM_X0, FARM_Z0 = 2656, -176       # food farm local origin (food_farm_plan_d.py)
FARM_GATE = (-9, -8, 17)            # farm gate X 2679..2680, Z -175 (food_farm_plan_d.py GATE)

# ---------------------------------------------------------------- house (ESTIMATE unless noted)
HOUSE = (2, 12, 2, 9)     # outer walls, local x0, x1, z0, z1 -> 11 x 8
STOREYS = 2               # USER (brief): two storeys
STOREY = K.STOREY         # 6 rows floor to floor (kit standard: 2-row slab + 4 clear rows)
WIN_UP, WIN_H = K.WIN_UP, K.WIN_H   # windows at floor + 1, 2 rows tall (kit standard)
CUT = 2                   # plan cut: walls drawn up to floor + 1 (shows windows and door tops)
PARTITION_LX = 8          # ground-floor cross wall: kitchen west, store + stair east
DOOR = (7, 9)             # front door, south wall, centre of the 11-wide front (USER: faces south)
INNER_DOOR = (8, 7)       # kitchen -> store doorway in the cross wall
STAIR_LX = 11             # stair along the east wall, rising north
STAIR_LZ = (8, 4)         # first step (south) .. fifth step (north)
STAIR_BLOCK = 'dark_oak_stairs'   # interior stair (ESTIMATE; dark oak reads apart from floor and walls)
LANDING = (11, 3)         # landing on the upper floor slab, top of the stair
RAIL = (10, (4, 8))       # upper floor: fence railing along the stairwell's west edge
WINDOWS_GROUND = [(4, 9), (10, 9), (2, 6), (5, 2)]        # (lx, lz) wall cells
WINDOWS_UPPER = [(4, 9), (7, 9), (10, 9), (2, 6), (5, 2), (12, 6)]

KITCHEN = {               # ground floor, kitchen / hearth room lx 3..7, lz 3..8
    (3, 3): 'barrel', (4, 3): 'furnace', (5, 3): 'smoker', (6, 3): 'crafting_table',
    (7, 3): 'water_cauldron', (3, 4): 'chest', (3, 5): 'chest', (3, 6): 'barrel',
}
TABLE = [(5, 5), (5, 6)]                       # stripped oak table, 1 x 2
CHAIRS = [((4, 6), '+x'), ((6, 5), '-x')]      # oak stair chairs (facing = back side)
STORE = {                 # ground floor, seed and tool store lx 9..10, lz 3..8
    (9, 3): 'chest', (9, 4): 'chest', (9, 5): 'barrel', (9, 6): 'composter',
    (9, 8): 'grindstone',
}
BEDS = [3, 4, 6]          # upper floor beds: lx, head at lz 3, foot at lz 4
UPPER = {                 # upper floor storage and furniture
    (5, 3): 'barrel', (7, 3): 'barrel',
    (3, 8): 'chest', (4, 8): 'chest', (5, 8): 'chest', (6, 8): 'chest',
    (9, 5): 'barrel', (9, 6): 'barrel', (9, 7): 'barrel', (9, 8): 'barrel',
}
RUG = (4, 7, 5, 7)        # green carpet, lx 4..7, lz 5..7
NIGHT_LANTERNS = [(5, 3)]  # lantern on the nightstand barrel

# porch and front garden (south of the house, facing the farm)
PORCH = (5, 9, 10, 11)    # spruce deck, 5 x 2, lx 5..9, lz 10..11
PORCH_POSTS = [(5, 11), (9, 11)]   # stone-brick wall posts (lean-to slate roof removed)
BENCH = [(5, 10), (6, 10)]         # spruce stair bench against the house
PATH = [(7, 12)]                   # dirt path from the porch to the garden gate
GARDEN_FENCE_Z = 13                # oak fence along the plot's south edge (usable row)
GARDEN_SIDES = [2, 13]             # oak fence down the garden's sides, lz 10..12
GARDEN_GATE = (7, 13)              # oak fence gate onto the south lane / street
WELL = (10, 12, 10, 12)            # cobblestone ring, water in the middle
FLOWER_BED = (3, 4, 10, 12)        # flowers on grass, west of the porch
FLOWERS = ['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'allium', 'red_tulip']
LANTERNS = [(5, 11), (9, 11), (6, 13), (8, 13)]   # porch posts, garden gate posts
PLAN_SCALE = 60           # px per block (layout only)


# ---------------------------------------------------------------- helpers
def rng(a, b):
    return range(a, b + 1)


def in_box(x, z, b):
    return b[0] <= x <= b[1] and b[2] <= z <= b[3]


def lib(lx, lz):
    return X_MAX - lx, lz - Z_MIN


def pt(lx, y, lz):
    """Centre of local cell (lx, lz) at height y, library coordinates."""
    return (X_MAX - lx + 0.5, y, lz - Z_MIN + 0.5)


def wx(lx):
    return WORLD_X0 + lx


def wz(lz):
    return WORLD_Z0 + lz


def on_wall(lx, lz):
    x0, x1, z0, z1 = HOUSE
    return in_box(lx, lz, HOUSE) and (lx in (x0, x1) or lz in (z0, z1))


def stair_cells():
    a, b = STAIR_LZ
    return [(STAIR_LX, lz) for lz in range(a, b - 1, -1)]   # step 1 .. 5


def load_plan_d():
    spec = importlib.util.spec_from_file_location('food_farm_plan_d', os.path.join(HERE, 'food_farm_plan_d.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- checks
def check():
    x0, x1, z0, z1 = HOUSE
    assert in_box(x0, z0, USABLE) and in_box(x1, z1, USABLE), 'house outside the usable area'
    for box in (PORCH, WELL, FLOWER_BED):
        assert in_box(box[0], box[2], USABLE) and in_box(box[1], box[3], USABLE), box
    assert DOOR[1] == z1 and x0 < DOOR[0] < x1, 'front door not in the south wall'
    assert (x1 - x0 + 1) % 2 == 1 and DOOR[0] == (x0 + x1) // 2, 'front door off centre'
    assert in_box(DOOR[0], DOOR[1] + 1, PORCH), 'no porch in front of the door'
    assert (DOOR[0], DOOR[1] - 1) not in KITCHEN, 'door blocked inside'
    steps = stair_cells()
    assert len(steps) + 1 == STOREY, 'stair must climb one storey: 5 steps + landing'
    assert LANDING == (STAIR_LX, STAIR_LZ[1] - 1)
    assert all(not on_wall(*c) for c in steps + [LANDING])
    assert (STAIR_LX - 1, STAIR_LZ[0]) not in STORE, 'stair foot blocked'
    assert (INNER_DOOR[0] + 1, INNER_DOOR[1]) not in STORE and (INNER_DOOR[0] - 1, INNER_DOOR[1]) not in KITCHEN
    lx_e = CURTAIN_E[0]
    assert x1 < USABLE[1] < lx_e, 'no gap between the house and the curtain'
    print(f'farmhouse {x1 - x0 + 1} x {z1 - z0 + 1}, {STOREYS} storeys, '
          f'X {wx(x0)}..{wx(x1)} Z {wz(z0)}..{wz(z1)}; door X {wx(DOOR[0])} Z {wz(DOOR[1])}: OK')


# ---------------------------------------------------------------- world
def context(put, farm):
    """Ground, lanes, neighbours (grey outlines), curtain, seam tower, farm."""
    for lx in rng(X_MIN, X_MAX):
        for lz in rng(Z_MIN, Z_MAX):
            if lx < CURTAIN_E[0]:
                put(lx, 0, lz, 'dirt_path')                  # lanes and street
            else:
                put(lx, 0, lz, 'grass_block')                # outside the curtain
    for box in (TALL_USABLE, STABLE_USABLE):
        for lx in rng(box[0], box[1]):
            for lz in rng(box[2], box[3]):
                edge = lx in (box[0], box[1]) or lz in (box[2], box[3])
                put(lx, 0, lz, 'andesite' if edge else 'smooth_stone')
    for lx in rng(USABLE[0], USABLE[1]):
        for lz in rng(USABLE[2], USABLE[3]):
            put(lx, 0, lz, 'grass_block')
    # food farm (plan D), its north fence and gate
    D, plan = farm
    D.paint_farm(lambda flx, y, flz, name, **k: put(FARM_X0 + flx - WORLD_X0, y, FARM_Z0 + flz - WORLD_Z0,
                                                    name, **k), plan)
    for lx in rng(CURTAIN_E[0], CURTAIN_E[1]):
        for lz in rng(Z_MIN, Z_MAX):
            for y in range(CURTAIN_H):
                put(lx, y, lz, 'stone')
    b = SEAM_TOWER
    for lx in rng(b[0], b[1]):
        for lz in rng(b[2], b[3]):
            for y in range(TOWER_H):
                put(lx, y, lz, 'stone_bricks')


def garden(put):
    for lx in rng(PORCH[0], PORCH[1]):
        for lz in rng(PORCH[2], PORCH[3]):
            put(lx, 0, lz, 'spruce_planks')
    for lx, lz in PORCH_POSTS:
        put(lx, 1, lz, K.TRIM_WALL)
    for lx, lz in BENCH:
        put(lx, 1, lz, 'spruce_stairs', facing='-z')
    for lx, lz in PATH:
        put(lx, 0, lz, 'dirt_path')
    for lx in rng(USABLE[0], USABLE[1]):
        if (lx, GARDEN_FENCE_Z) == GARDEN_GATE:
            put(lx, 1, GARDEN_FENCE_Z, 'oak_fence_gate', axis='x')
        else:
            put(lx, 1, GARDEN_FENCE_Z, 'oak_fence')
    for lx in GARDEN_SIDES:
        for lz in rng(HOUSE[3] + 1, GARDEN_FENCE_Z - 1):
            put(lx, 1, lz, 'oak_fence')
    x0, x1, z0, z1 = WELL
    for lx in rng(x0, x1):
        for lz in rng(z0, z1):
            centre = lx == (x0 + x1) // 2 and lz == (z0 + z1) // 2
            put(lx, 0, lz, 'water' if centre else K.BASE)
            if not centre:
                put(lx, 1, lz, K.BASE)
    x0, x1, z0, z1 = FLOWER_BED
    for lx in rng(x0, x1):
        for lz in rng(z0, z1):
            put(lx, 1, lz, FLOWERS[(lx * 2 + lz * 3) % len(FLOWERS)])
    for lx, lz in LANTERNS:                 # on the porch posts and the fence posts by the gate
        put(lx, 2, lz, 'lantern')


def walls(put, windows, door_cell, inner=None):
    """Outer walls (and the cross wall) cut at floor + CUT; windows as panes, doors."""
    x0, x1, z0, z1 = HOUSE
    for lx in rng(x0, x1):
        for lz in rng(z0, z1):
            if not on_wall(lx, lz) and not (inner and lx == PARTITION_LX):
                continue
            for y in rng(1, CUT):
                if (lx, lz) == door_cell or (inner and (lx, lz) == inner):
                    continue
                if (lx, lz) in windows and y >= 1 + WIN_UP:
                    ax = 'x' if lz in (z0, z1) else 'z'
                    put(lx, y, lz, K.GLASS, axis=ax)
                    continue
                put(lx, y, lz, K._pick(K.BODY_MIX, (wx(lx), y, wz(lz)), 'farmhouse'))
    if door_cell:
        put(door_cell[0], 1, door_cell[1], K.DOOR, facing='+z', hinge='left', half='lower')
        put(door_cell[0], 2, door_cell[1], K.DOOR, facing='+z', hinge='left', half='upper')


def floor(put, name):
    x0, x1, z0, z1 = HOUSE
    for lx in rng(x0, x1):
        for lz in rng(z0, z1):
            put(lx, 0, lz, name)


def ground_floor(put):
    floor(put, 'spruce_planks')
    walls(put, WINDOWS_GROUND, DOOR, inner=INNER_DOOR)
    for (lx, lz), b in list(KITCHEN.items()) + list(STORE.items()):
        put(lx, 1, lz, b, facing='+z' if lz == HOUSE[2] + 1 else '-x')   # fronts into the room
    for lx, lz in TABLE:
        put(lx, 1, lz, 'stripped_oak_log', axis='z')
    for (lx, lz), f in CHAIRS:
        put(lx, 1, lz, 'oak_stairs', facing=f)
    for k, (lx, lz) in enumerate(stair_cells()):
        put(lx, 1 + k, lz, STAIR_BLOCK, facing='-z')
    put(LANDING[0], STOREY - 1, LANDING[1], K.FLOOR_MAT)      # landing (slab) seen above


def upper_floor(put):
    floor(put, 'oak_planks')
    walls(put, WINDOWS_UPPER, None)
    for lx, lz in stair_cells():                               # stairwell: open to the stair
        put(lx, 0, lz, None)
    for k, (lx, lz) in enumerate(stair_cells()):
        put(lx, 1 + k - STOREY, lz, STAIR_BLOCK, facing='-z')
    put(LANDING[0], 0, LANDING[1], K.FLOOR_MAT)
    lx, (za, zb) = RAIL
    for lz in rng(za, zb):
        put(lx, 1, lz, 'spruce_fence')
    for lx in BEDS:
        put(lx, 1, HOUSE[2] + 2, 'red_bed', facing='-z', part='foot')
        put(lx, 1, HOUSE[2] + 1, 'red_bed', facing='-z', part='head')
    x0, x1, z0, z1 = RUG
    for lx in rng(x0, x1):
        for lz in rng(z0, z1):
            put(lx, 1, lz, 'green_carpet')
    for (lx, lz), b in UPPER.items():
        put(lx, 1, lz, b, facing='-z' if lz == HOUSE[3] - 1 else '+z' if lz == HOUSE[2] + 1 else '+x')
    for lx, lz in NIGHT_LANTERNS:
        put(lx, 2, lz, 'lantern')


def make_world(floor_fn, farm):
    w = World()

    def put(lx, y, lz, name, **k):
        if X_MIN <= lx <= X_MAX and Z_MIN <= lz <= Z_MAX:
            x, z = lib(lx, lz)
            if name is None:
                w.remove(x, y, z)
            else:
                w.put(x, y, z, name, **k)

    context(put, farm)
    garden(put)
    floor_fn(put)
    return w


# ---------------------------------------------------------------- labels
def context_labels():
    return [
        L('Food farm (plan D), chunks 166-168,-11', pt(0, 2, 20.5), side='right'),
        L('Farm gate (2-wide), X 2679..2680 Z -175', pt(-8.5, 2, FARM_GATE[2]), side='right'),
        L('Farm fence (north side of the farm)', pt(-4, 2, 17), side='right'),
        L('Street (plot lanes + farm lane)', pt(-1, 1, 15), side='right'),
        L('Tall tower house, plot 2,2 (outline)', pt(-6, 1, 8), side='right'),
        L('Stable, plot 3,1 (outline)', pt(6, 1, -3.4), side='right'),
        L('Plot lane (2 wide)', pt(0.5, 1, 4), side='right'),
        L('East: curtain wall', pt(15.5, CURTAIN_H, 15), side='left'),
        L('East seam tower', pt(16.5, TOWER_H, -0.5), side='left'),
    ]


def garden_labels():
    return [
        L('Porch: spruce deck, stone-brick posts, lanterns', pt(6.5, 1, 11), side='right'),
        L('Bench (spruce stairs)', pt(5.5, 2, 10), side='right'),
        L('Garden gate, path to the street and the farm gate', pt(7, 2, 13), side='right'),
        L('Garden well (cobble ring, water)', pt(11, 1, 11), side='left'),
        L('Flower bed', pt(3.5, 2, 11.5), side='right'),
        L('Front garden fence (oak)', pt(12, 2, 13), side='left'),
    ]


def ground_labels():
    return context_labels() + garden_labels() + [
        L('Front door (dark oak), faces south to the farm', pt(7, 2, 9), side='left'),
        L('Kitchen / hearth room 5 x 6', pt(6, 1, 7.5), side='right'),
        L('Hearth wall: furnace, smoker, crafting table, cauldron', pt(5, 2, 3), side='right'),
        L('Pantry: double chest + barrels', pt(3, 2, 4.5), side='right'),
        L('Table and chairs', pt(5, 2, 5.5), side='right'),
        L('Cross wall with doorway', pt(8, 2, 7), side='left'),
        L('Seed and tool store 2 x 6: seed chests, tool barrel, composter, grindstone',
          pt(9, 2, 5), side='left'),
        L('Stair up: 5 steps + landing (rises north)', pt(11, 2, 7.6), side='left'),
        L('Window, 2 rows (glass panes)', pt(2, 3, 6), side='right'),
        L('Stone-brick walls (70/18/12 mix), cobble base', pt(12, 3, 3.5), side='left'),
    ]


def upper_labels():
    return context_labels() + [
        L('Porch below (lean-to slate roof removed)', pt(6.5, 1, 11), side='right'),
        L('Garden and well below', pt(11, 1, 11), side='left'),
        L('Bedroom / loft 9 x 6, one open room', pt(3, 2, 6.5), side='right'),
        L('Beds (3), heads to the north wall', pt(3.5, 2, 3.5), side='right'),
        L('Nightstand barrel + lantern', pt(5, 3, 3), side='right'),
        L('Wardrobe barrel', pt(7, 2, 3), side='left'),
        L('Chests (2 double), south wall', pt(4.5, 2, 8), side='right'),
        L('Storage barrels (4)', pt(9, 2, 6.5), side='left'),
        L('Rug (green carpet)', pt(6, 2, 5), side='right'),
        L('Stairwell (stair seen below)', pt(11, 1, 6), side='left'),
        L('Railing (spruce fence)', pt(10, 2, 5), side='left'),
        L('Landing (top of the stair)', pt(11, 1, 3), side='left'),
        L('Windows south, west, north, east (2 rows)', pt(7, 3, 9), side='left'),
    ]


# ---------------------------------------------------------------- render
def main():
    check()
    os.makedirs('out', exist_ok=True)
    D = load_plan_d()
    assert (D.WORLD_X0, D.WORLD_Z0) == (FARM_X0, FARM_Z0)
    farm = (D, D.build())
    D.check(farm[1], quiet=True)
    x0, x1, z0, z1 = HOUSE
    note = (f'Farmhouse {x1 - x0 + 1} x {z1 - z0 + 1}, {STOREYS} storeys ({STOREYS * STOREY} wall rows + '
            f'slate gable, ridge east-west), corners NW X {wx(x0)} Z {wz(z0)}, NE X {wx(x1)} Z {wz(z0)}, '
            f'SW X {wx(x0)} Z {wz(z1)}, SE X {wx(x1)} Z {wz(z1)}. Front door X {wx(DOOR[0])} Z {wz(DOOR[1])}, '
            f'faces south.\nPlot (3,2) = chunk 168,-12, X {wx(PLOT[0])}..{wx(PLOT[1])} Z {wz(PLOT[2])}..'
            f'{wz(PLOT[3])}; usable X {wx(USABLE[0])}..{wx(USABLE[1])} Z {wz(USABLE[2])}..{wz(USABLE[3])}. '
            f'Paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]} (min X, pad Y, min Z); walk Y {PAD_Y + 1}, '
            f'upper floor walk Y {PAD_Y + 1 + STOREY}.\nCutaway plan, roof removed, walls cut at floor + 1. '
            f'North (street side of the plot) at the bottom, east on the left; the farm is at the top. '
            f'Dashed lines = chunk lines.')
    guides = []
    gy = TOWER_H + 1.1
    for c in (0, 16):                 # chunk lines X 2688, 2704
        guides.append(((X_MAX + 1 - c, gy, 0), (X_MAX + 1 - c, gy, Z_MAX - Z_MIN + 1)))
    for c in (0, 16):                 # chunk lines Z -192, -176
        guides.append(((0, gy, c - Z_MIN), (X_MAX - X_MIN + 1, gy, c - Z_MIN)))
    common = dict(ruler=True, grid=False,
                  ruler_hmap=lambda v: WORLD_X0 + X_MAX - v, ruler_htitle='world X',
                  ruler_vmap=lambda v: WORLD_Z0 + Z_MIN + v, ruler_vtitle='world Z',
                  ruler_every=2, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
                  guides=guides, style=Style(glow=0.25), scale=PLAN_SCALE)
    render(make_world(ground_floor, farm), ortho('top'), 'out/farmhouse_plan_ground_top.png',
           title='Farmhouse, chunk 168,-12: ground floor (kitchen, store, stair)', note=note,
           labels=ground_labels(), **common)
    render(make_world(upper_floor, farm), ortho('top'), 'out/farmhouse_plan_upper_top.png',
           title='Farmhouse, chunk 168,-12: upper floor (beds and storage)', note=note,
           labels=upper_labels(), **common)


if __name__ == '__main__':
    main()
