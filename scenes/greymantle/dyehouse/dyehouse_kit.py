"""Dyehouse (Färgargården, the dye ward of Järngård): the build itself (constants + build()).

A greymantle stone workshop on ONE plot of the dye ward, (2, 1): the east column, second
row. Rule (USER): buildings keep open space round them, even in a corner, and never touch
the curtain or the corner towers. So the building, roof included, stops WALL_CLEARANCE
blocks short of the east curtain's inner face: above ground it stands on 10 x 12 (ward
x 34..43, z 18..29). Its golem cellar keeps its full 10 x 28 (ward z 18..45) and runs on
under plot (2, 2) behind, which stays free above ground (a grass yard over the cellar).

  * GROUND FLOOR (walking Y 93), the golems' drop room: the DYE ROOM at the front
    (cauldrons for dyeing leather, a crafting table, dye barrels at hand, the cellar stair)
    and, through a partition, the TEXTILE ROOM (looms, a crafting table, the ladder to the
    loft). Seven deposit barrels stand in the building; no plain chest stands on this
    floor (golem rule: the drop room holds barrels only).
  * CELLAR (walking Y 87): the project's golem cellar model (the one-room variant: GOLEM_VARIANTS.md,
    golem_house.u1_room): one room behind an iron door, chests 3 high over a sunken strip,
    solid pillars in the corners and between the bays, one copper chest + copper golem
    per bay. W1 and E1 sit under the building and take a straight 5-hopper column from
    their deposit barrels; the other five deposits drop through the floor and run as
    hopper lines along the cellar ceiling (LINE_Y, over head height) back to their copper
    chests under the yard. One COLUMN PER COLOUR: dye on top, wool in the middle, concrete
    at the bottom (double chests), white to yellow down the west wall and lime to pink
    down the east wall, front to back (the sheep pens' order), and the 10 dye inputs.
  * LOFT (walking Y 99): single chests, one column per colour again: carpet on top, bed in
    the middle, banner at the bottom, on the two long walls and a back-to-back island
    (chests facing opposite ways never join), solid pillars between columns. It stands 12
    rows over the cellar floor, out of the golems' ~8-row vertical search.
  * BANNERS: the 16 colours hang outside, white..yellow on the west wall and lime..pink on
    the north gable.

THE MODULE FRAME: x 0..9 across the front gable (east in game), z into the building
(south): the building z 0..11, the cellar z 0..27; y = world Y (walking level 93, pad
Y 92). In the dye ward's design frame the module sits at x + 34, z + 18
(ward_dye/ward_dye_kit.py places it).

Source tags: USER (the player), PLAN (the agreed ward plan), MODEL (the golem cellar model in
golem_house.py / GOLEM_VARIANTS.md), COUNT (derived), ESTIMATE (a proposal made here).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                             # scenes/greymantle (the style)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from castlekit import Style                           # noqa: E402

# ---------------------------------------------------------------- colours (USER: one order everywhere)
COLOURS = ('white', 'light_gray', 'gray', 'black', 'brown', 'red', 'orange', 'yellow',
           'lime', 'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink')
WEST_COLOURS, EAST_COLOURS = COLOURS[:8], COLOURS[8:]   # PLAN: the pens' rows (west row white..yellow)
# the 10 dye inputs (USER list), in the order of the colour they make; 2 spare slots
INPUTS = (('Bone meal', 'white'), ('Ink sac', 'black'), ('Cocoa beans', 'brown'),
          ('Rose bush', 'red'), ('Beetroot', 'red'), ('Sunflower', 'yellow'),
          ('Cactus', 'green'), ('Lapis lazuli', 'blue'), ('Lilac', 'magenta'), ('Peony', 'pink'))


def nice(c):
    return c.replace('_', ' ')


# ---------------------------------------------------------------- footprint (ward frame -> module frame)
WARD_X0, WARD_Z0 = 34, 18   # PLAN: the module's -x / -z corner in the dye ward's design frame
#                             (usable edge of plots (2, 1) + (2, 2): x 34, z 18)
WALL_CLEARANCE = 2          # ESTIMATE (the rule is USER: clear of the curtain and towers):
#                             open ground kept between any part of a building and the curtain's
#                             inner face (ward x 46) or a tower
W = 10                      # COUNT: ward x 34..43 = usable x 34..45 less WALL_CLEARANCE (x 44..45)
DB = 12                     # ESTIMATE (USER: the building smaller, on one plot): above ground the
#                             Dyehouse stands on plot (2, 1) only, ward z 18..29 (10 x 12)
D = 28                      # PLAN: the golem cellar keeps its size, ward z 18..45 under plots
#                             (2, 1) + (2, 2): under the building and the yard behind it
GROUND = 93                 # USER (Järngård): walking level Y 93, pad Y 92
SLAB = 2                    # MODEL: every floor 2 thick
CLEAR = 4                   # MODEL: 4 clear rows per storey (6-row storey)
STOREY = SLAB + CLEAR
CELLAR = GROUND - STOREY    # MODEL: cellar walking level g-6 = Y 87
LOFT = GROUND + STOREY      # COUNT: loft walking level Y 99
WALL_TOP = LOFT + CLEAR - 1  # COUNT: walls up to Y 102
ROOF_Y0 = WALL_TOP + 1      # COUNT: the first roof course at Y 103, on the wall line
EAVES = 0                   # ESTIMATE: the roof springs flush from the walls (no overhang), so
#                             the walls take the whole 10 blocks the clearance leaves; an eave of 1
#                             would cost the rooms 2 blocks of width (the apothecary's cone does the same)
RIDGE_ROWS = W // 2         # COUNT: 5 courses of tile stairs to the ridge (Y 103..107)

# ---------------------------------------------------------------- ground floor (ESTIMATE unless noted)
DOOR_X = (7, 8)             # ESTIMATE: 2-wide front door in the north gable, beside the cellar stair
SIDE_DOOR = (0, 8)          # ESTIMATE: side door from the west lane into the textile room
PARTITION_Z = 6             # ESTIMATE: dye room z 2..5 (the cellar stair at z 1) | textile room z 7..10
ARCH_X = (4, 5)             # ESTIMATE: 2-wide doorway in the partition
CAULDRONS = ((1, 3), (1, 4), (1, 5))      # ESTIMATE: water cauldrons on the west wall (leather dyeing)
CRAFT = ((8, 3), (1, 9))                  # ESTIMATE: crafting tables (dye room, textile room)
DYE_BARRELS = ((8, 4), (8, 5))            # ESTIMATE: dye barrels at hand, 2 high (manual)
LOOMS = ((1, 7), (1, 10), (8, 7))         # ESTIMATE: 3 looms
LADDER = (8, 10)            # ESTIMATE: ladder to the loft in the back-east corner, on the east wall
WIN_Z = (4, 8)                            # ESTIMATE: 2-high windows in both long walls (ground floor)
GABLE_WIN = (4, 5)                        # ESTIMATE: a window in each gable head (Y 103)
BANNER_Y = 101              # ESTIMATE: the banners' bar at Y 101 (cloth Y 100..101, 7 rows over the
#                             lane, above the ward's 4-row overhead limit)
BANNERS_WEST_Z = (2, 9)     # ESTIMATE: white..yellow on the west wall over the lane, z 2..9
BANNERS_GABLE_X = (1, 8)    # ESTIMATE: lime..pink across the north gable over the front lane, x 1..8

# ---------------------------------------------------------------- cellar (MODEL rules, fitted)
STAIR_U = (2, 6)            # MODEL (vestibule stair, turned): 5 treads x 2..6 along the front ring
STAIR_V = 1                 #   at z 1, g-6 .. g-2, climbing +x to the landing (7, 1) at g
VEST_WALL_Z = 2             # MODEL: 1-thick vestibule wall at z 2 (x 1..8), iron door at x 1
IRON_DOOR = (1, 2)
HIGH = 3                    # MODEL (USER: 3 high with spacers): chests 3 high over a sunken strip
LOW = CELLAR - 1            # MODEL: bottom chest one row down
BAND, CORNICE = CELLAR + 2, CELLAR + 3   # MODEL: frame band g-4, trim course g-3
RUN_Z = (6, 25)             # COUNT: the long-wall runs, z 6..25 (20 cells each)
BAY_COLS = 3                # ESTIMATE: 3 double-chest columns (9 chests) per bay, within the
#                             golems' ~10-chest check (RESEARCH in GOLEM_VARIANTS.md)
# Spacer pillars: the model puts one between every two columns. With the cellar kept under the
# building (the clearance rule) a long wall holds 20 cells, so a pillar goes between the BAYS
# (every 3 columns) instead: 3 x 3 columns + 2 pillars = 20 (ESTIMATE, see README).
BACK_RUN = (3, 6)           # COUNT: back wall run x 3..6 at z 26 (2 columns, the inputs bay)
CORNERS = ((1, 26), (2, 26), (8, 26), (7, 26), (8, 3), (8, 4), (8, 5), (1, 5))   # MODEL: corner
#                             L-pillars at the back; the front-east corner and the door end
STEP_STAIRS = (((2, 5), '-z'), ((7, 5), '-z'))   # MODEL: a stair at the front end of each strip
COPPER = {'W1': (3, 8), 'W2': (3, 15), 'W3': (3, 22),
          'E1': (6, 8), 'E2': (6, 15), 'E3': (6, 22), 'B': (4, 24)}   # ESTIMATE: copper chest of
#                             each bay on the floor at the strip's edge in front of its own run
DEPOSITS = {'W1': (3, 8), 'E1': (6, 8), 'B': (2, 10), 'W2': (3, 10), 'W3': (4, 10),
            'E3': (5, 10), 'E2': (6, 10)}   # ESTIMATE: the deposit barrels, all inside the building.
#                             W1 and E1 stand straight over their copper chests (5 hoppers down);
#                             the other five stand along the back wall and feed a hopper line that
#                             drops 2 through the floor, runs back along the cellar ceiling (LINE_Y,
#                             over the aisle and the west strip) and drops 2 into its copper chest
LINE_Y = GROUND - 3         # COUNT: the hopper lines at Y 90, the cornice row, over head height
GOLEM = {'W1': (4, 9), 'W2': (4, 16), 'W3': (4, 21),
         'E1': (5, 7), 'E2': (5, 14), 'E3': (5, 20), 'B': (5, 24)}    # ESTIMATE: golem start
CELLAR_LAMPS = ((4, 4), (3, 18), (6, 18), (5, 25))   # ESTIMATE: hanging lanterns at the cornice, clear of the lines
BUTTON = 'polished_blackstone_button'   # MODEL / RESEARCH: golems press copper buttons only

# ---------------------------------------------------------------- loft
# Single chests 3 high, one column per colour: down the west wall (x 1) and the east wall (x 8)
# and on both faces of a back-to-back island down the middle (x 4 faces west, x 5 faces east),
# a pillar between every two columns along a run. Back-to-back chests face opposite ways, so they
# never join. (cell, facing, colour), ESTIMATE:
LOFT_COLUMNS = ([((1, z), '+x') for z in (1, 3, 5, 7, 9)] + [((4, z), '-x') for z in (3, 5, 7)] +
                [((8, z), '-x') for z in (1, 3, 5, 7)] + [((5, z), '+x') for z in (3, 5, 7, 9)])
LOFT_PILLARS = ([(1, z) for z in (2, 4, 6, 8, 10)] + [(8, z) for z in (2, 4, 6, 8)] +
                [(4, z) for z in (4, 6, 8, 9)] + [(5, z) for z in (4, 6, 8)])
LOFT_ROWS = ('banner', 'bed', 'carpet')   # ESTIMATE: bottom to top (Y 99, 100, 101)
LOFT_LAMPS = ((4, 1), (5, 10))
LIGHTS_MAX = 16             # ESTIMATE: the glow stays subtle (lanterns only)

STYLE_NAME, COLOURWAY = 'greymantle', 'light'   # ESTIMATE: the light colourway, as the stonemason

# ---------------------------------------------------------------- roles (vault roles = option B, MODEL)
ROLES = {
    'wall': 'stone_bricks', 'base': 'cobblestone', 'band': 'polished_andesite',
    'quoin': 'chiseled_stone_bricks', 'roof': 'deepslate_tiles', 'roof_stairs': 'deepslate_tile_stairs',
    'floor': 'smooth_stone', 'loft_floor': 'spruce_planks', 'slab': 'stone_bricks',
    'glass': 'glass_pane', 'door': 'dark_oak_door', 'rail': 'stone_brick_wall',
    'fence': 'spruce_fence', 'tread': 'spruce_stairs', 'beam': 'dark_oak_log',
    'v_wall': 'deepslate_bricks', 'v_wall_base': 'deepslate_tiles', 'v_frame': 'polished_diorite',
    'v_trim': 'deepslate_tiles', 'v_floor': 'polished_deepslate', 'v_floor_line': 'polished_diorite',
    'v_slab': 'stone_bricks', 'v_stairs': 'polished_diorite_stairs', 'pillar': 'deepslate_tiles',
    'loft_pillar': 'spruce_log',
}


def cellar_columns():
    """The cellar's double-chest columns: [dict(bay, cells, face, wall, into, rows)], rows =
    {y: (label, colour key)} from the top (dye, wool, concrete for a colour column)."""
    cols = []
    for wall_x, face, into, colours, side in ((1, '+x', (1, 0), WEST_COLOURS, 'W'),
                                              (8, '-x', (-1, 0), EAST_COLOURS, 'E')):
        z = RUN_Z[0]
        items = [('colour', c) for c in colours] + [('inputs', side)]
        for b in range(3):
            for k in range(BAY_COLS):
                kind, key = items[b * BAY_COLS + k]
                cols.append(dict(bay=f'{side}{b + 1}', cells=[(wall_x, z), (wall_x, z + 1)],
                                 face=face, wall='-x' if side == 'W' else '+x', into=into,
                                 kind=kind, key=key))
                z += 2
            z += 1                                               # pillar between bays
    for k, x in enumerate(range(BACK_RUN[0], BACK_RUN[1] + 1, 2)):
        cols.append(dict(bay='B', cells=[(x, 26), (x + 1, 26)], face='-z', wall='+z', into=(0, -1),
                         kind='inputs', key=f'B{k}'))
    inputs = list(INPUTS) + [('Spare', None), ('Spare', None)]
    slots = {'W': inputs[0:3], 'B0': inputs[3:6], 'B1': inputs[6:8] + [inputs[10]],
             'E': inputs[8:10] + [inputs[11]]}
    for cl in cols:
        if cl['kind'] == 'colour':
            c = cl['key']
            cl['rows'] = {CELLAR + 1: (f'{nice(c)} dye', c), CELLAR: (f'{nice(c)} wool', c),
                          LOW: (f'{nice(c)} concrete', c)}
        else:
            s = slots[cl['key']]
            cl['rows'] = {CELLAR + 1: s[0], CELLAR: s[1], LOW: s[2]}
    return cols


def spacer_cells():
    out = []
    for x in (1, 8):
        for z in (RUN_Z[0] + 6, RUN_Z[0] + 13):                    # z 12 and 19
            out.append((x, z))
    return out


STRIP = sorted({(2, z) for z in range(RUN_Z[0], RUN_Z[1] + 1)} |
               {(7, z) for z in range(RUN_Z[0], RUN_Z[1] + 1)} |
               {(x, 25) for x in range(BACK_RUN[0], BACK_RUN[1] + 1)})


def ring(w, y, x0, x1, z0, z1, mat):
    """One course of a rectangular wall ring (x0..x1, z0..z1 inclusive)."""
    w.fill(x0, y, z0, x1, y, z0, mat)
    w.fill(x0, y, z1, x1, y, z1, mat)
    w.fill(x0, y, z0, x0, y, z1, mat)
    w.fill(x1, y, z0, x1, y, z1, mat)


def stairs(w, p, facing, mat):
    w.put(*p, mat, facing=facing)


# ================================================================= build
def shell(w, R):
    """The cellar ring and slabs under the building and the yard (z 0..D-1), then the building
    on the front DB rows: its two storeys' walls and floors and the gable roof."""
    G, C = GROUND, CELLAR
    x1, z1 = W - 1, D - 1
    b1 = DB - 1
    # cellar ring (its own foundation) from the lowered slab to g-2, the full cellar length
    for y in range(C - 3, G - 1):
        mat = R['v_wall_base'] if y == C else R['v_wall']
        ring(w, y, 0, x1, 0, z1, mat)
    w.fill(1, C - 2, 1, x1 - 1, C - 2, z1 - 1, R['v_slab'])        # cellar floor slab
    w.fill(1, C - 1, 1, x1 - 1, C - 1, z1 - 1, R['v_floor'])
    w.fill(1, G - 2, 1, x1 - 1, G - 2, z1 - 1, R['slab'])          # cellar ceiling slab
    w.fill(0, G - 1, 0, x1, G - 1, b1, R['base'])                  # plinth course round the edge
    w.fill(1, G - 1, 1, x1 - 1, G - 1, b1 - 1, R['floor'])
    w.fill(0, G - 1, DB, x1, G - 1, z1, 'grass_block')             # the yard over the cellar
    # walls: cobble base course, stone bricks, a polished-andesite band at the loft floor
    for y in range(G, WALL_TOP + 1):
        mat = R['base'] if y == G else R['band'] if y == LOFT - 1 else R['wall']
        ring(w, y, 0, x1, 0, b1, mat)
    for x, z in ((0, 0), (x1, 0), (0, b1), (x1, b1)):              # chiseled quoins every other row
        for y in range(G + 1, WALL_TOP + 1, 2):
            if y != LOFT - 1:
                w.put(x, y, z, R['quoin'])
    # loft floor (2 thick): stone-brick slab under spruce boards
    w.fill(1, LOFT - 2, 1, x1 - 1, LOFT - 2, b1 - 1, R['slab'])
    w.fill(1, LOFT - 1, 1, x1 - 1, LOFT - 1, b1 - 1, R['loft_floor'])
    # gable roof, ridge along z, flush with the walls (EAVES = 0)
    for k in range(RIDGE_ROWS):
        y = ROOF_Y0 + k
        w.fill(k, y, 0, k, y, b1, R['roof_stairs'], facing='+x')
        w.fill(x1 - k, y, 0, x1 - k, y, b1, R['roof_stairs'], facing='-x')
        if k:
            for z in (0, b1):                                    # gable walls under the roof
                w.fill(k, y - 1, z, x1 - k, y - 1, z, R['wall'])
    w.fill(RIDGE_ROWS - 1, ROOF_Y0 + RIDGE_ROWS, 0, W - RIDGE_ROWS, ROOF_Y0 + RIDGE_ROWS, b1,
           'deepslate_tile_slab')                                 # ridge cap
    for z in (0, b1):                                            # gable apex
        w.fill(RIDGE_ROWS - 1, ROOF_Y0 + RIDGE_ROWS - 1, z, W - RIDGE_ROWS, ROOF_Y0 + RIDGE_ROWS - 1, z,
               R['wall'])


def openings(w, R):
    """Doors and windows."""
    G = GROUND
    for i, x in enumerate(DOOR_X):
        w.door(x, G, 0, R['door'], facing='-z', hinge='left' if i == 0 else 'right')
    w.put(DOOR_X[0], G + 2, 0, R['band']); w.put(DOOR_X[1], G + 2, 0, R['band'])   # lintel
    w.door(SIDE_DOOR[0], G, SIDE_DOOR[1], R['door'], facing='-x')
    for x in (0, W - 1):                                          # long walls: ground floor
        for z in WIN_Z:
            if (x, z) == SIDE_DOOR:
                continue
            for y in (G + 1, G + 2):
                w.put(x, y, z, R['glass'], axis='z')
    for z in (0, DB - 1):                                         # gable heads, over the loft chests
        for x in GABLE_WIN:
            w.put(x, ROOF_Y0, z, R['glass'], axis='x')
    for x in (2, 4):                                             # front windows in the dye room
        for y in (G + 1, G + 2):
            w.put(x, y, 0, R['glass'], axis='x')


def hopper_line(w, deposit, copper):
    """Hoppers from under a deposit barrel (x, z) to a copper chest (x, z): down through the
    floor and the ceiling slab to LINE_Y, along z, then along x, then down into the chest.
    Each hopper points at the next. Returns the cells in order."""
    G, C = GROUND, CELLAR
    (x, z), (cx, cz) = deposit, copper
    path = [(x, G - 1, z), (x, G - 2, z), (x, LINE_Y, z)]
    while z != cz:
        z += 1 if cz > z else -1
        path.append((x, LINE_Y, z))
    while x != cx:
        x += 1 if cx > x else -1
        path.append((x, LINE_Y, z))
    for y in range(LINE_Y - 1, C, -1):
        path.append((cx, y, cz))
    for i, (px, py, pz) in enumerate(path):
        if i + 1 < len(path):
            nx, ny, nz = path[i + 1]
            f = '-y' if ny < py else ('+z' if nz > pz else '-z') if nz != pz else ('+x' if nx > px else '-x')
        else:
            f = '-y'
        w.put(px, py, pz, 'hopper', facing=f)
    return path


def cellar(w, R, info):
    """The golem room (model one room, fitted to 8 x 26 inside)."""
    G, C = GROUND, CELLAR
    vz = VEST_WALL_Z
    for y in range(C, G - 2):                                     # vestibule wall z 2, x 1..8
        w.fill(1, y, vz, W - 2, y, vz, R['v_wall_base'] if y == C else R['v_wall'])
    for y in range(C - 2, G - 2):                                 # solid under the stair landing
        w.fill(7, y, 1, 8, y, 1, R['v_wall'])
    for y, mat in ((BAND, R['v_frame']), (CORNICE, R['v_trim'])):   # band + cornice round the room
        w.fill(1, y, D - 1, W - 2, y, D - 1, mat)
        for x in (0, W - 1):
            w.fill(x, y, vz, x, y, D - 1, mat)
        w.fill(1, y, vz, W - 2, y, vz, mat)
    # stair: treads x 2..6 at z 1, g-6 .. g-2, climbing +x; solid under them; landing (7, 1) at g
    treads = []
    for i, x in enumerate(range(STAIR_U[0], STAIR_U[1] + 1)):
        p = (x, C + i, STAIR_V)
        w.clear(x, p[1] + 1, STAIR_V, x, G - 1, STAIR_V)
        stairs(w, p, '+x', R['v_stairs'])
        for y in range(C - 2, p[1]):
            w.put(x, y, STAIR_V, R['v_wall'])
        treads.append(p)
    info['stair'] = treads
    info['landing'] = (STAIR_U[1] + 1, G, STAIR_V)
    # iron door + buttons (polished blackstone: golems leave them alone)
    dx, dz = IRON_DOOR
    w.clear(dx, C, dz, dx, C + 1, dz)
    w.door(dx, C, dz, 'iron_door', facing='-z', hinge='left')
    w.put(dx, C + 2, dz + 1, BUTTON, facing='-z')                 # room side, over the door
    w.put(dx, C + 1, STAIR_V, BUTTON, facing='-x')                # vestibule, on the ring wall
    info['door'] = dict(door=(dx, C, dz), inner=(dx, C + 2, dz + 1), outer=(dx, C + 1, STAIR_V))
    # sunken strip + lowered rows (slab stepped down one row)
    cols = cellar_columns()
    rows = {c for cl in cols for c in cl['cells']}
    pillars = list(CORNERS) + spacer_cells()
    for x, z in set(STRIP) | rows | set(pillars) | {q for q, _ in STEP_STAIRS}:
        w.remove(x, C - 1, z)
        w.put(x, C - 2, z, R['v_floor_line'] if (x, z) in STRIP else R['v_floor'])
        w.put(x, C - 3, z, R['v_slab'])
    for q, f in STEP_STAIRS:
        stairs(w, (q[0], C - 1, q[1]), f, R['v_stairs'])
    for x, z in pillars:
        for y in range(LOW, CORNICE + 1):
            w.put(x, y, z, R['pillar'])
    # chests and item frames
    chests = []
    for cl in cols:
        left, right = cl['cells']                                  # left / right as seen facing the wall
        for y, (label, key) in cl['rows'].items():
            for x, z in cl['cells']:
                w.put(x, y, z, 'chest', facing=cl['face'])
            if y == CELLAR:                                       # MODEL: band frame, left cell
                fa, fy = left, BAND
            elif y == CELLAR + 1:                                 # band frame, right cell
                fa, fy = right, BAND
            else:                                                 # bottom row: on the chest front
                fa = (left[0] + cl['into'][0], left[1] + cl['into'][1])
                fy = LOW
            w.put(fa[0], fy, fa[1], 'item_frame', wall=cl['wall'])
            chests.append(dict(bay=cl['bay'], cells=cl['cells'], y=y, label=label, key=key,
                               kind=cl['kind'], frame=(fa[0], fy, fa[1])))
    info['cellar_chests'] = chests
    info['columns'] = cols
    info['pillars'] = pillars
    # copper chest + golem per bay; its deposit barrel in the building and the hopper line
    bays = {}
    for bay, (cx, cz) in COPPER.items():
        face = '-x' if cx > 4 else '+x' if bay != 'B' else '+z'
        w.put(cx, C, cz, 'copper_chest', facing=face)
        dx, dz = DEPOSITS[bay]
        col = hopper_line(w, (dx, dz), (cx, cz))
        w.put(dx, G, dz, 'barrel')
        w.put(dx, G + 1, dz, 'item_frame', wall='-y')
        gx, gz = GOLEM[bay]
        w.put(gx, C, gz, 'copper_golem', facing='-x' if gx > 4 else '+x')
        mine = [ch for ch in chests if ch['bay'] == bay]
        bays[bay] = dict(copper=(cx, C, cz), column=col, deposit=(dx, G, dz), golem=(gx, C, gz),
                         chests=mine, labels=[ch['label'] for ch in mine])
    info['bays'] = bays
    for x, z in CELLAR_LAMPS:
        w.put(x, CORNICE, z, 'lantern', hanging=True)


def ground_floor(w, R, info):
    """Dye room and textile room: the drop room over the cellar (barrels, no plain chests)."""
    G = GROUND
    # stair opening and its rail
    for x in range(STAIR_U[0], STAIR_U[1] + 1):
        w.remove(x, G - 1, STAIR_V)
        w.remove(x, G - 2, STAIR_V)
        w.put(x, G, STAIR_V + 1, R['rail'])
    # partition with its doorway
    for y in range(G, LOFT - 2):
        w.fill(1, y, PARTITION_Z, W - 2, y, PARTITION_Z, R['wall'])
    w.clear(ARCH_X[0], G, PARTITION_Z, ARCH_X[1], G + 2, PARTITION_Z)
    for x, z in CAULDRONS:
        w.put(x, G, z, 'water_cauldron')
    for x, z in CRAFT:
        w.put(x, G, z, 'crafting_table')
    for x, z in DYE_BARRELS:
        w.put(x, G, z, 'barrel', axis='x')
        w.put(x, G + 1, z, 'barrel', axis='x')
    for x, z in LOOMS:
        w.put(x, G, z, 'loom', facing='+x' if x < 4 else '-x')
    # ladder to the loft on the east wall, through a hole in the loft floor
    lx, lz = LADDER
    w.remove(lx, LOFT - 1, lz)
    w.remove(lx, LOFT - 2, lz)
    info['ladder'] = []
    for y in range(G, LOFT + 1):
        w.put(lx, y, lz, 'ladder', facing='-x', wall='+x')
        info['ladder'].append((lx, y, lz))
    for x, z in ((4, 3), (5, 8)):
        w.put(x, LOFT - 3, z, 'lantern', hanging=True)


def loft_plan():
    """[(cell, facing, colour)] in the colour order: white..yellow on the west wall then the
    island's west face, lime..pink on the east wall then the island's east face."""
    return [(cell, f, c) for (cell, f), c in zip(LOFT_COLUMNS, COLOURS)]


def loft(w, R, info):
    """Carpets, beds and banners: single chests in colour columns, pillars between."""
    chests = []
    for (x, z), face, c in loft_plan():
        into = 1 if face == '+x' else -1
        for r, kind in enumerate(LOFT_ROWS):
            y = LOFT + r
            w.put(x, y, z, 'chest', facing=face)
            w.put(x + into, y, z, 'item_frame', wall='-x' if into > 0 else '+x')
            chests.append(dict(cell=(x, y, z), facing=face, label=f'{nice(c)} {kind}', colour=c, kind=kind))
    for x, z in LOFT_PILLARS:
        for r in range(len(LOFT_ROWS)):
            w.put(x, LOFT + r, z, R['loft_pillar'])
    info['loft_chests'] = chests
    for z in range(1, DB - 1):                                    # ridge beams
        w.put(4, WALL_TOP + 1, z, R['beam'], axis='z')
        w.put(5, WALL_TOP + 1, z, R['beam'], axis='z')
    for x, z in LOFT_LAMPS:
        w.put(x, WALL_TOP, z, 'lantern', hanging=True)


def banners(w, info):
    """The 16 colours' banners in the colour order: white..yellow along the west wall over the
    lane (front to back), lime..pink across the north gable over the front lane (west to east)."""
    cells = []
    z0, z1 = BANNERS_WEST_Z
    x0, x1 = BANNERS_GABLE_X
    spots = [((-1, BANNER_Y, z), '+x') for z in range(z0, z1 + 1)] + \
            [((x, BANNER_Y, -1), '+z') for x in range(x0, x1 + 1)]
    for (p, wall), c in zip(spots, COLOURS):
        w.put(*p, f'{c}_banner', wall=wall)
        cells.append(p)
    info['banners'] = cells


def pad(w):
    """The grass round the building and the yard out to the plots' usable edge (x 34..45 in the
    ward): the clearance strip on the east (x 10..11 here), a dirt path to each door."""
    G = GROUND
    for x in range(-1, W + 2):
        for z in range(-1, D + 1):
            if not (0 <= x < W and 0 <= z < D):
                w.put(x, G - 1, z, 'grass_block')
    for x in DOOR_X:
        w.put(x, G - 1, -1, 'dirt_path')
    w.put(-1, G - 1, SIDE_DOOR[1], 'dirt_path')


def build(context=True):
    """Returns (World, info). context: the grass round the building out to the usable edge
    (the export leaves it out)."""
    st = Style(STYLE_NAME)
    R = dict(ROLES)
    w = World()
    info = dict()
    shell(w, R)
    openings(w, R)
    cellar(w, R, info)
    ground_floor(w, R, info)
    loft(w, R, info)
    banners(w, info)
    if context:
        pad(w)
    st.weather(w)
    info['count'] = len(w.blocks)
    return w, info


def footprint(w, y0=GROUND):
    """(x0, x1, z0, z1) of every block at or above the walking level (pad context excluded;
    the banners included)."""
    ps = [(x, z) for (x, y, z), b in w.blocks.items() if y >= y0]
    return (min(p[0] for p in ps), max(p[0] for p in ps), min(p[1] for p in ps), max(p[1] for p in ps))


def storage_counts(info):
    ch = info['cellar_chests']
    lo = info['loft_chests']
    used = [c for c in ch if c['label'] != 'Spare']
    return dict(cellar_double=len(ch), cellar_used=len(used),
                dyes=sum(c['label'].endswith(' dye') for c in ch),
                wool=sum(c['label'].endswith(' wool') for c in ch),
                concrete=sum(c['label'].endswith(' concrete') for c in ch),
                inputs=sum(c['kind'] == 'inputs' and c['label'] != 'Spare' for c in ch),
                spare=sum(c['label'] == 'Spare' for c in ch),
                loft_single=len(lo), carpets=sum(c['kind'] == 'carpet' for c in lo),
                beds=sum(c['kind'] == 'bed' for c in lo), banners=sum(c['kind'] == 'banner' for c in lo),
                copper=len(info['bays']), golems=len(info['bays']), deposits=len(info['bays']),
                hoppers=sum(len(b['column']) for b in info['bays'].values()))
