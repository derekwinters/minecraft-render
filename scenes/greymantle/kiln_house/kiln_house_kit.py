"""Kiln house (Färgargården, the dye ward of Järngård): the build itself (constants + build()).

A small greymantle stone workshop on the dye ward's back-east corner plot (2, 3), where
the glass, the terracotta, the glazed terracotta and the green dye (smelted cactus) are
fired. Derek (Dec 2026): "I want there to be room around the buildings so even when they
are in the corner, they are not touching the wall or the corner towers." The plot's
usable 12 x 12 is ward x 34..45, z 50..61; the east curtain's inner face is x 46, the back
curtain's z 62 and the back-east corner tower's west and north faces x 44 and z 60. Keeping
WALL_CLEARANCE open blocks from all of them leaves 10 x 8 (ward x 34..43, z 50..57), roof
and chimney included, and the cellar stays under the building.

  * KILN ROOM (walking Y 93, one tall storey): a bank of 6 furnaces along the back wall
    in two groups of 3, each fed from its own input barrel through a hopper line, their
    output hoppers emptying into a barrel flush in the floor at each end; fuel by hand.
    A smoke hood over the bank and a chimney stack in the back wall. Sand, red sand and
    clay stock barrels; a crafting table.
  * TWO CELLAR LEVELS (walking Y 87 and Y 81) down a ladder in the front-west corner.
    10 x 8 is too small for the golem model's copper chests and golems (see README), so
    these are hand-sorted: chests 3 high round the walls, corners kept solid, one COLUMN PER
    COLOUR (stained glass on top, terracotta in the middle, glazed terracotta at the bottom,
    double chests), white to yellow on the upper level and lime to pink on the lower, plus
    one column of raw stock on each level.

THE MODULE FRAME: x 0..9 across the front (east in game), z 0..7 into the building
(south), y = world Y (walking level 93, pad Y 92). In the dye ward's design frame the
module sits at x + 34, z + 50.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.join(CASTLE, 'dyehouse'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from castlekit import Style                           # noqa: E402
from furnace_bank import furnace_bank                 # noqa: E402
import dyehouse_kit as DK                             # noqa: E402

COLOURS, nice, ring = DK.COLOURS, DK.nice, DK.ring
LEVEL_COLOURS = (COLOURS[:8], COLOURS[8:])   # ESTIMATE: white..yellow upper, lime..pink lower

# ---------------------------------------------------------------- footprint
WARD_X0, WARD_Z0 = 34, 50   # PLAN: plot (2, 3)'s usable corner in the dye ward's design frame
WALL_CLEARANCE = DK.WALL_CLEARANCE   # ESTIMATE (USER rule): 2 open blocks to the curtain / towers
W = 10                      # COUNT: ward x 34..43 (east curtain inner face x 46, less 2 clear)
D = 8                       # COUNT: ward z 50..57 (the corner tower's north face z 60 for x >= 44,
#                             less 2 clear; a full 10 wide reaches x 43, within 2 of the tower's
#                             west face x 44, so the building stops 2 short of z 60)
GROUND = DK.GROUND          # USER (Järngård): walking level Y 93
STOREY = DK.STOREY          # MODEL: 6-row storeys, 2-thick floors
LEVELS = (GROUND - STOREY, GROUND - 2 * STOREY)   # COUNT: cellar levels, walking Y 87 and Y 81
WALL_TOP = GROUND + 6       # ESTIMATE: one tall storey, walls Y 93..99 (room for the bank's
#                             input lines at Y 95..96 and a smoke hood at Y 97)
ROOF_Y0 = WALL_TOP + 1      # COUNT: roof from Y 100, flush with the walls (EAVES 0), ridge along x
RIDGE_ROWS = D // 2         # COUNT: 4 courses (Y 100..103)
CHIMNEY = ((4, 5), (6, 7), GROUND + 4, ROOF_Y0 + RIDGE_ROWS + 2)   # ESTIMATE: 2 x 2 stack in the back
#                             wall (x 4..5, z 6..7) from the hood (Y 97) to Y 106, inside the footprint

# ---------------------------------------------------------------- kiln room (ESTIMATE)
DOOR_X = (4, 5)             # ESTIMATE: 2-wide door in the front (north) wall
BANK_Z = 6                  # ESTIMATE: 6 furnaces x 2..7 against the back wall, facing north
BANK_X0 = 2
GROUPS = (('furnace', 3, '-'), ('furnace', 3, '+'))   # ESTIMATE: furnaces, not blast furnaces (a
#                             blast furnace smelts only ores and metal): group A (x 2..4) sand ->
#                             glass and cactus -> green dye; group B (x 5..7) clay -> terracotta and
#                             dyed terracotta -> glazed; outputs to barrels flush at x 1 and x 8
STOCK = ((8, 2), (8, 3), (8, 4))    # ESTIMATE: sand, red sand, clay stock barrels (2 high), east wall
CRAFT = (1, 4)              # ESTIMATE: crafting table, west wall
LADDER = (1, 1)             # ESTIMATE: ladder down both cellar levels in the front-west corner
WINDOWS = ((0, 3), (9, 3), (2, 0), (7, 0))   # ESTIMATE: 2-high windows
LAMPS = ((3, 3), (6, 3))

# ---------------------------------------------------------------- cellar levels (ESTIMATE)
# Each level: inside x 1..8, z 1..6. The ladder lands in (1, 1); (2, 1) stays clear to step off.
# Corners solid (no chest in a corner, the model's rule); runs, in order round the room:
RUNS = (
    ('front', [(x, 1) for x in range(3, 7)], '+z', (0, 1)),    # x 3..6 at z 1 (2 columns)
    ('east', [(8, z) for z in range(2, 6)], '-x', (-1, 0)),    # z 2..5 at x 8 (2)
    ('back', [(x, 6) for x in range(7, 1, -1)], '-z', (0, -1)),   # x 7..2 at z 6 (3)
    ('west', [(1, z) for z in range(5, 1, -1)], '+x', (1, 0)),    # z 5..2 at x 1 (2)
)
SOLID = ((7, 1), (8, 1), (8, 6), (1, 6))   # ESTIMATE: corner pillars
ROWS = ('glazed terracotta', 'terracotta', 'stained glass')   # ESTIMATE: bottom to top (3 high, by hand)
RAW = (('Sand', 'Red sand', 'Clay'), ('Glass (clear)', 'Terracotta (plain)', 'Fuel: coal / charcoal'))
#                             ESTIMATE: the 9th column on each level, top to bottom
CELLAR_LAMPS = ((4, 3), (5, 4))

ROLES = dict(DK.ROLES, floor='smooth_stone', hearth='bricks', hood='stone_brick_stairs')


def columns():
    """[(level index, cells (2), face, into, label rows {dy: label}, colour or None)]."""
    out = []
    for li in range(2):
        cols = []
        for name, cells, face, into in RUNS:
            for k in range(0, len(cells) - 1, 2):
                cols.append((cells[k:k + 2], face, into))
        for ci, (cells, face, into) in enumerate(cols):
            if ci < 8:
                c = LEVEL_COLOURS[li][ci]
                rows = {r: f'{nice(c)} {ROWS[r]}' for r in range(3)}
                out.append(dict(level=li, cells=cells, face=face, into=into, rows=rows, colour=c))
            else:
                raw = RAW[li]
                out.append(dict(level=li, cells=cells, face=face, into=into,
                                rows={0: raw[2], 1: raw[1], 2: raw[0]}, colour=None))
    return out


def shell(w, R):
    G = GROUND
    x1, z1 = W - 1, D - 1
    bottom = LEVELS[1] - 2
    for y in range(bottom, G - 1):                                # cellar ring = foundation
        ring(w, y, 0, x1, 0, z1, R['v_wall_base'] if y in LEVELS else R['v_wall'])
    for C in LEVELS:                                              # each level's floor (2 thick)
        w.fill(1, C - 2, 1, x1 - 1, C - 2, z1 - 1, R['v_slab'])
        w.fill(1, C - 1, 1, x1 - 1, C - 1, z1 - 1, R['v_floor'])
    w.fill(1, G - 2, 1, x1 - 1, G - 2, z1 - 1, R['slab'])         # kiln room floor
    w.fill(0, G - 1, 0, x1, G - 1, z1, R['base'])
    w.fill(1, G - 1, 1, x1 - 1, G - 1, z1 - 1, R['floor'])
    for y in range(G, WALL_TOP + 1):
        mat = R['base'] if y == G else R['band'] if y == WALL_TOP else R['wall']
        ring(w, y, 0, x1, 0, z1, mat)
    for x, z in ((0, 0), (x1, 0), (0, z1), (x1, z1)):
        for y in range(G + 1, WALL_TOP, 2):
            w.put(x, y, z, R['quoin'])
    for k in range(RIDGE_ROWS):                                   # gable roof, ridge along x
        y = ROOF_Y0 + k
        w.fill(0, y, k, x1, y, k, R['roof_stairs'], facing='+z')
        w.fill(0, y, z1 - k, x1, y, z1 - k, R['roof_stairs'], facing='-z')
        if k:
            for x in (0, x1):
                w.fill(x, y - 1, k, x, y - 1, z1 - k, R['wall'])
    w.fill(0, ROOF_Y0 + RIDGE_ROWS, RIDGE_ROWS - 1, x1, ROOF_Y0 + RIDGE_ROWS, D - RIDGE_ROWS,
           'deepslate_tile_slab')
    for x in (0, x1):
        w.fill(x, ROOF_Y0 + RIDGE_ROWS - 1, RIDGE_ROWS - 1, x, ROOF_Y0 + RIDGE_ROWS - 1, D - RIDGE_ROWS,
               R['wall'])


def openings(w, R):
    G = GROUND
    for i, x in enumerate(DOOR_X):
        w.door(x, G, 0, R['door'], facing='-z', hinge='left' if i == 0 else 'right')
        w.put(x, G + 2, 0, R['band'])
    for x, z in WINDOWS:
        for y in (G + 1, G + 2):
            w.put(x, y, z, R['glass'], axis='x' if z == 0 else 'z')
    for x in (0, W - 1):                                          # gable vent windows
        w.put(x, ROOF_Y0, 3, 'iron_bars')
        w.put(x, ROOF_Y0, 4, 'iron_bars')


def kiln_room(w, R, info):
    G = GROUND
    bank = furnace_bank(w, (BANK_X0, G, BANK_Z), along='+x', back='+z', groups=GROUPS, fuel=False,
                        input_block='barrel')
    for g in bank['groups']:
        w.put(*g['outlet'], 'barrel')                             # flush in the floor
    info['bank'] = bank
    # smoke hood over the bank (upside-down stone-brick stairs) and the chimney in the back wall
    (cx0, cx1), (cz0, cz1), cy0, cy1 = CHIMNEY
    for x in range(BANK_X0, BANK_X0 + 6):
        w.put(x, G + 4, BANK_Z - 1, R['hood'], facing='+z', half='top')
        w.put(x, G + 4, BANK_Z, R['wall'])
    for y in range(cy0, cy1 + 1):
        for x in range(cx0, cx1 + 1):
            for z in range(cz0, cz1 + 1):
                w.put(x, y, z, R['hearth'] if y > WALL_TOP else R['wall'])
    for x in range(cx0, cx1 + 1):                                 # chimney cap
        for z in range(cz0, cz1 + 1):
            w.put(x, cy1 + 1, z, 'stone_brick_slab')
    info['chimney'] = CHIMNEY
    for x, z in STOCK:
        w.put(x, G, z, 'barrel', axis='x')
        w.put(x, G + 1, z, 'barrel', axis='x')
    w.put(CRAFT[0], G, CRAFT[1], 'crafting_table')
    w.put(1, G, 5, 'water_cauldron')                              # quench / wash cauldron
    for x, z in LAMPS:
        w.put(x, WALL_TOP, z, 'lantern', hanging=True)


def cellar(w, R, info):
    G = GROUND
    lx, lz = LADDER
    for y in range(LEVELS[1], G):                                 # ladder shaft, through both floors
        if (lx, y, lz) in w.blocks:
            w.remove(lx, y, lz)
        w.put(lx, y, lz, 'ladder', facing='+x', wall='-x')
    chests = []
    for C in LEVELS:
        for x, z in SOLID:
            for y in range(C, C + 4):
                w.put(x, y, z, R['pillar'])
    for cl in columns():
        C = LEVELS[cl['level']]
        for r, label in cl['rows'].items():
            y = C + r
            for x, z in cl['cells']:
                w.put(x, y, z, 'chest', facing=cl['face'])
            fx, fz = cl['cells'][0][0] + cl['into'][0], cl['cells'][0][1] + cl['into'][1]
            w.put(fx, y, fz, 'item_frame', wall={'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[cl['face']])
            chests.append(dict(level=cl['level'], cells=cl['cells'], y=y, label=label, colour=cl['colour']))
    info['chests'] = chests
    for C in LEVELS:
        for x, z in CELLAR_LAMPS:
            w.put(x, C + 3, z, 'lantern', hanging=True)


def pad(w):
    G = GROUND
    for x in range(-1, W + 2):
        for z in range(-1, D + 1):
            if not (0 <= x < W and 0 <= z < D):
                w.put(x, G - 1, z, 'grass_block')
    for x in DOOR_X:
        w.put(x, G - 1, -1, 'dirt_path')


def build(context=True):
    st = Style(DK.STYLE_NAME)
    R = dict(ROLES)
    w = World()
    info = {}
    shell(w, R)
    openings(w, R)
    kiln_room(w, R, info)
    cellar(w, R, info)
    if context:
        pad(w)
    st.weather(w)
    info['count'] = len(w.blocks)
    return w, info


def storage_counts(info):
    ch = info['chests']
    lab = [c['label'] for c in ch]
    return dict(double=len(ch), stained=sum(l.endswith('stained glass') for l in lab),
                terracotta=sum(l.endswith(' terracotta') and 'glazed' not in l for l in lab),
                glazed=sum(l.endswith('glazed terracotta') for l in lab),
                raw=sum(c['colour'] is None for c in ch))
