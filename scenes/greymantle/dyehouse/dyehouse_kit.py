"""Dyehouse (Färgargården, the dye ward of Järngård): the build itself (constants + build()).

A greymantle stone workshop on ONE plot of the dye ward, (2, 1): the east column, second
row. Rule (USER): buildings keep open space round them, even in a corner, and never touch
the curtain or the corner towers. So the building, roof included, stops WALL_CLEARANCE
blocks short of the east curtain's inner face: above ground it stands on 10 x 12 (ward
x 34..43, z 18..29). Rule (USER): a building's cellar is always the full chunk(s) of its
plot, fitted with the standard vault (scenes/greymantle/vault/); more storage means a
bigger plot and a smaller building. The Dyehouse takes the chunks of plots (2, 1) and (2, 2):
two standard vaults joined by their hall, plot (2, 2) staying free above ground (a grass
yard over the second vault).

  * GROUND FLOOR (walking Y 93), the golems' drop room: the DYE ROOM at the front
    (cauldrons for dyeing leather, a crafting table, dye barrels at hand, the vault stair)
    and, through a partition, the TEXTILE ROOM (looms, a crafting table, the ladder to the
    loft). All 8 deposit barrels stand in the building, one per copper chest; no plain
    chest stands on this floor (golem rule: the drop room holds barrels only).
  * THE VAULTS (walking Y 87): the standard chunk vault, corner option (30 double chests,
    4 copper chests + golems in wall slots 1, 3, 5, 13), twice. The (2, 1) vault's core and
    stair come up inside the dye room; the (2, 2) vault keeps its own stair to a hatch in
    the yard (closed flush) and the two halls join. One COLUMN PER COLOUR: dye on top, wool
    in the middle, concrete at the bottom (double chests), white..yellow in (2, 1) and
    lime..pink in (2, 2), round each room from the door; the 10 dye inputs and 2 spare on
    the core faces. FEEDS: every deposit barrel is in the building; the hopper lines run
    hidden at g-1 under the walls, drop into the vault ceiling slab over pillars and core
    walls, run inside the rings and cross the joined hall's ceiling (vault_fit.fit_feeds).
  * WARD EDGE: the chunks reach under the east curtain, whose foundation goes only 1 row
    down (g-1, on top of the vault ceiling slab); the outer hall row under it is sealed
    with a 1-thick wall.
  * LOFT (walking Y 99): single chests, one column per colour again: carpet on top, bed in
    the middle, banner at the bottom, on the two long walls and a back-to-back island
    (chests facing opposite ways never join), solid pillars between columns. It stands 12
    rows over the vault floor, out of the golems' ~8-row vertical search.
  * BANNERS: the 16 colours hang outside, white..yellow on the west wall and lime..pink on
    the north gable.

THE MODULE FRAME: x 0..9 across the front gable (east in game), z into the building
(south): the building z 0..11, the two chunks x -2..13, z -2..29; y = world Y (walking
level 93, pad Y 92). In the dye ward's design frame the module sits at x + 34, z + 18
(ward_dye/ward_dye_kit.py places it).

Source tags: USER (the player), PLAN (the agreed ward plan), MODEL (the standard vault, vault_kit.py, and
GOLEM_VARIANTS.md), COUNT (derived), ESTIMATE (a proposal made here).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                             # scenes/greymantle (the style)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.join(CASTLE, 'vault'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from castlekit import Style                           # noqa: E402
import vault_kit as V                                 # noqa: E402
import vault_fit as VF                                # noqa: E402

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
WARD_X0, WARD_Z0 = 34, 18   # PLAN: the building's -x / -z corner in the dye ward's design frame
#                             (the usable corner of plot (2, 1): x 34, z 18)
WALL_CLEARANCE = 2          # ESTIMATE (the rule is USER: clear of the curtain and towers):
#                             open ground kept between any part of a building and the curtain's
#                             inner face (ward x 46) or a tower, above ground
W = 10                      # COUNT: ward x 34..43 = usable x 34..45 less WALL_CLEARANCE (x 44..45)
DB = 12                     # USER (the building smaller, on one plot): above ground the Dyehouse
#                             stands on plot (2, 1) only, ward z 18..29 (10 x 12)
GROUND = 93                 # USER (Järngård): walking level Y 93, pad Y 92
SLAB = 2                    # MODEL: every floor 2 thick
CLEAR = 4                   # MODEL: 4 clear rows per storey (6-row storey)
STOREY = SLAB + CLEAR
CELLAR = GROUND + V.B       # USER (the standard vault): vault walking level g-6 = Y 87
LOFT = GROUND + STOREY      # COUNT: loft walking level Y 99
WALL_TOP = LOFT + CLEAR - 1  # COUNT: walls up to Y 102
ROOF_Y0 = WALL_TOP + 1      # COUNT: the first roof course at Y 103, on the wall line
EAVES = 0                   # ESTIMATE: the roof springs flush from the walls (no overhang), so
#                             nothing reaches into the 2-block gap to the curtain
RIDGE_ROWS = W // 2         # COUNT: 5 courses of tile stairs to the ridge (Y 103..107)

# ---------------------------------------------------------------- the cellar: standard chunk vaults
# USER (standing rule): a building's cellar is always the full chunk(s) of the plot it uses,
# each fitted with the standard vault (scenes/greymantle/vault/); a building that needs more
# storage keeps the bigger plot and gets smaller above ground. The Dyehouse keeps its 1 x 2 plot:
# two vaults, (2, 1) under the building and (2, 2) under the yard, joined by their hall.
CHUNKS = (                  # PLAN: plot (2, 1) and (2, 2); origin = the chunk's north-west corner
    dict(plot=(2, 1), origin=(-2, -2), turn='id'),     # in the module frame (ward x 32, z 16 / 32);
    dict(plot=(2, 2), origin=(-2, 14), turn='id'),     # USER: the core and stair under the building
)                           # ESTIMATE: both vaults as drawn (core at the front-west corner)
CURTAIN_X = 12              # PLAN: the east curtain (ward x 46..49) covers module x 12..15, i.e.
#                             plot-local x 14..15 (the vault ring and the outer hall row)
SEAL_X = 13                 # USER (ward-edge rule): the outer hall row under the curtain is
#                             filled with a 1-thick wall (plot-local x 15)
HATCH = 'spruce_trapdoor'   # ESTIMATE: (2, 2)'s stair head in the yard, closed flush with the grass

# ---------------------------------------------------------------- ground floor (ESTIMATE)
DOOR_X = (4, 5)             # ESTIMATE: 2-wide front door in the north gable (slot 5's deposit
#                             barrel takes the front wall at x 7)
SIDE_DOOR = (0, 9)          # ESTIMATE: side door from the west lane into the textile room
PARTITION_Z = 4             # ESTIMATE: dye room z 1..3 | textile room z 5..10 (the vault stair
#                             comes up just behind the partition, at x 1)
ARCH_X = (4, 5)             # ESTIMATE: 2-wide doorway in the partition
CAULDRONS = ((1, 1), (1, 2), (1, 3))      # ESTIMATE: water cauldrons on the west wall (leather dyeing)
CRAFT = ((8, 1), (6, 7))                  # ESTIMATE: crafting tables (dye room, textile room)
DYE_BARRELS = ((8, 2), (8, 3))            # ESTIMATE: dye barrels at hand, 2 high (manual)
LOOMS = ((3, 10), (4, 7), (5, 7))         # ESTIMATE: 3 looms
RAILS = ((2, 5), (2, 6))    # ESTIMATE: stone-brick wall rail beside the stair opening
LADDER = (8, 10)            # ESTIMATE: ladder to the loft in the back-east corner, on the east wall
WIN_Z = (4, 8)                            # ESTIMATE: 2-high windows in both long walls (ground floor)
FRONT_WIN_X = (2, 7)                      # ESTIMATE: front windows in the dye room
GABLE_WIN = (4, 5)                        # ESTIMATE: a window in each gable head (Y 103)
BANNER_Y = 101              # ESTIMATE: the banners' bar at Y 101 (cloth Y 100..101, 7 rows over the
#                             lane, above the 4-row lane overhead)
BANNERS_WEST_Z = (2, 9)     # ESTIMATE: white..yellow on the west wall over the lane, z 2..9
BANNERS_GABLE_X = (1, 8)    # ESTIMATE: lime..pink across the north gable over the front lane, x 1..8
# Deposit barrels and their hopper lines (USER feed rule: a barrel anywhere on the building floor,
# hidden where possible, otherwise a chain seen in a ceiling). {(plot, slot): (barrel (x, z),
# waypoints (x, level, z))}, level 1 = g-1 under a wall, 2 = g-2 in the ceiling slab or ring; the
# last waypoint is the top of the copper chest's column; no waypoints = straight down (ESTIMATE):
FEEDS = {
    ((2, 1), 13): ((2, 7), None),        # the kit's own cell beside the stair top
    ((2, 1), 3): ((7, DB - 1), None),    # in the back wall, over slot 3
    ((2, 1), 5): ((7, 0), None),         # in the front wall, over slot 5
    ((2, 1), 1): ((W - 1, 5), [(9, 1, 5), (9, 1, 4), (9, 2, 4), (11, 2, 4)]),
    # (2, 2): every barrel in the Dyehouse's back or east wall; each line runs under the wall,
    # drops into the ceiling slab (over a pillar where one is), crosses the joined hall under
    # the yard and goes on in the (2, 2) ring or ceiling to its slot
    ((2, 2), 5): ((5, DB - 1), [(5, 1, 11), (5, 2, 11), (5, 2, 15), (7, 2, 15), (7, 2, 16)]),
    ((2, 2), 13): ((1, DB - 1), [(1, 1, 11), (1, 2, 11), (1, 2, 15), (2, 2, 15), (2, 2, 23)]),
    ((2, 2), 1): ((W - 1, 9), [(9, 1, 9), (9, 1, 11), (9, 2, 11), (9, 2, 12), (11, 2, 12), (11, 2, 15),
                               (12, 2, 15), (12, 2, 20), (11, 2, 20)]),
    ((2, 2), 3): ((4, DB - 1), [(4, 1, 11), (4, 2, 11), (4, 2, 26), (7, 2, 26), (7, 2, 27)]),
}
BUTTON = V.BUTTON           # MODEL / RESEARCH: golems press copper buttons only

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

# ---------------------------------------------------------------- roles
ROLES = {
    'wall': 'stone_bricks', 'base': 'cobblestone', 'band': 'polished_andesite',
    'quoin': 'chiseled_stone_bricks', 'roof': 'deepslate_tiles', 'roof_stairs': 'deepslate_tile_stairs',
    'floor': 'smooth_stone', 'loft_floor': 'spruce_planks', 'slab': 'stone_bricks',
    'glass': 'glass_pane', 'door': 'dark_oak_door', 'rail': 'stone_brick_wall',
    'fence': 'spruce_fence', 'tread': 'spruce_stairs', 'beam': 'dark_oak_log',
    'loft_pillar': 'spruce_log', 'seal': 'stone_bricks', 'yard': 'grass_block', 'lane': 'gravel',
}


def ring(w, y, x0, x1, z0, z1, mat):
    """One course of a rectangular wall ring (x0..x1, z0..z1 inclusive)."""
    w.fill(x0, y, z0, x1, y, z0, mat)
    w.fill(x0, y, z1, x1, y, z1, mat)
    w.fill(x0, y, z0, x0, y, z1, mat)
    w.fill(x1, y, z0, x1, y, z1, mat)


def under_curtain():
    """Module (x, z) cells under the east curtain (its foundation course is the g-1 row there)."""
    x0, x1, z0, z1 = chunk_area()
    return {(x, z) for x in range(CURTAIN_X, x1 + 1) for z in range(z0, z1 + 1)}


def chunk_area():
    """(x0, x1, z0, z1): the module's chunks in the module frame."""
    xs = [c['origin'][0] for c in CHUNKS]
    zs = [c['origin'][1] for c in CHUNKS]
    return (min(xs), max(xs) + V.CHUNK - 1, min(zs), max(zs) + V.CHUNK - 1)


def yard_cell(x, z):
    """Inside the merged usable area of the plots (grass), not the outer lanes."""
    x0, x1, z0, z1 = chunk_area()
    return x0 + 2 <= x <= min(x1 - 2, CURTAIN_X - 1) and z0 + 2 <= z <= z1 - 2


# ================================================================= build
def vaults(w, info):
    """The two standard vaults, placed; the g-1 row over them set to the yard's grass and the
    lanes' gravel and left out under the curtain; the outer hall row under it sealed."""
    G = GROUND
    x0, x1, z0, z1 = chunk_area()
    info['sealed'] = [(SEAL_X, z) for z in range(z0, z1 + 1)]
    info['vaults'], info['vault_problems'] = VF.fit_cellar(w, G, CHUNKS, under_curtain(), yard_cell,
                                                           ROLES, seal=info['sealed'])
    for m in info['vaults'][1:]:                                  # stair heads under the yard: hatches
        m['hatch'] = [p for p in m['slab_open'] if p[1] == G - 1]
        for p in m['hatch']:
            w.put(*p, HATCH, half='top', facing='-z')


def cellar_chests(info):
    """The 60 double chests: per vault, the 10 columns in walking order; the first 8 take the
    colours (white..yellow under the building, lime..pink under the yard), dye on top, wool in
    the middle, concrete at the bottom; the last 2 the dye inputs (and 2 spare)."""
    G = GROUND
    inputs = list(INPUTS) + [('Spare', None), ('Spare', None)]
    rows = (G + V.B + 1, G + V.B, G + V.LOW)                      # dye, wool, concrete
    chests = []
    for k, m in enumerate(info['vaults']):
        cols = VF.ordered_columns(m)
        colours = COLOURS[8 * k: 8 * k + 8]
        ins = inputs[6 * k: 6 * k + 6]
        for i, cl in enumerate(cols):
            for r, y in enumerate(rows):
                if i < 8:
                    c = colours[i]
                    label, key, kind = f'{nice(c)} {("dye", "wool", "concrete")[r]}', c, 'colour'
                else:
                    label, key = ins[(i - 8) * 3 + r]
                    kind = 'inputs'
                chests.append(dict(vault=k, bay=cl['bay'], cells=cl['cells'], y=y, label=label,
                                   key=key, kind=kind, column=i))
    info['cellar_chests'] = chests
    info['columns'] = [dict(vault=k, bay=cl['bay'], cells=cl['cells'], face=cl['face'],
                            key=(COLOURS[8 * k + i] if i < 8 else 'inputs'), index=i)
                       for k, m in enumerate(info['vaults']) for i, cl in enumerate(VF.ordered_columns(m))]


def shell(w, R):
    """The building on plot (2, 1): its two storeys' walls and floors and the gable roof. The
    vault's ceiling slab (g-2) is the ground floor's under-slab; the floor row is g-1."""
    G = GROUND
    x1, b1 = W - 1, DB - 1
    w.fill(0, G - 1, 0, x1, G - 1, b1, R['base'])                  # plinth course round the edge
    w.fill(1, G - 1, 1, x1 - 1, G - 1, b1 - 1, R['floor'])
    for y in range(G, WALL_TOP + 1):
        mat = R['base'] if y == G else R['band'] if y == LOFT - 1 else R['wall']
        ring(w, y, 0, x1, 0, b1, mat)
    for x, z in ((0, 0), (x1, 0), (0, b1), (x1, b1)):              # chiseled quoins every other row
        for y in range(G + 1, WALL_TOP + 1, 2):
            if y != LOFT - 1:
                w.put(x, y, z, R['quoin'])
    w.fill(1, LOFT - 2, 1, x1 - 1, LOFT - 2, b1 - 1, R['slab'])    # loft floor (2 thick)
    w.fill(1, LOFT - 1, 1, x1 - 1, LOFT - 1, b1 - 1, R['loft_floor'])
    for k in range(RIDGE_ROWS):                                   # gable roof, ridge along z, flush
        y = ROOF_Y0 + k
        w.fill(k, y, 0, k, y, b1, R['roof_stairs'], facing='+x')
        w.fill(x1 - k, y, 0, x1 - k, y, b1, R['roof_stairs'], facing='-x')
        if k:
            for z in (0, b1):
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
        w.put(x, G + 2, 0, R['band'])                             # lintel
    w.door(SIDE_DOOR[0], G, SIDE_DOOR[1], R['door'], facing='-x')
    for x in (0, W - 1):                                          # long walls: ground floor
        for z in WIN_Z:
            for y in (G + 1, G + 2):
                w.put(x, y, z, R['glass'], axis='z')
    for z in (0, DB - 1):                                         # gable heads, over the loft chests
        for x in GABLE_WIN:
            w.put(x, ROOF_Y0, z, R['glass'], axis='x')
    for x in FRONT_WIN_X:
        for y in (G + 1, G + 2):
            w.put(x, y, 0, R['glass'], axis='x')


def ground_floor(w, R, info):
    """Dye room and textile room over the vault: the stair opening, the furniture, the ladder."""
    G = GROUND
    m = info['vaults'][0]
    for p in m['slab_open']:                                      # the vault stair comes up here
        w.remove(*p)
    for x, z in RAILS:
        w.put(x, G, z, R['rail'])
    for y in range(G, LOFT - 2):                                   # partition with its doorway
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
        w.put(x, G, z, 'loom', facing='+x' if x < 4 else '-z' if z == 7 else '-x')
    lx, lz = LADDER                                               # ladder to the loft, east wall
    w.remove(lx, LOFT - 1, lz)
    w.remove(lx, LOFT - 2, lz)
    info['ladder'] = []
    for y in range(G, LOFT + 1):
        w.put(lx, y, lz, 'ladder', facing='-x', wall='+x')
        info['ladder'].append((lx, y, lz))
    for x, z in ((4, 2), (6, 9)):
        w.put(x, LOFT - 3, z, 'lantern', hanging=True)
    info['stair'] = m['treads']
    info['entry'], info['approach'] = m['entry'], m['approach']


def barrel_at(w, x, z):
    """A deposit barrel at (x, G, z) with an item frame for its label: on the lid for a floor
    barrel, on its room face for a barrel set into a wall."""
    G = GROUND
    w.put(x, G, z, 'barrel')
    if x == W - 1:
        w.put(x - 1, G, z, 'item_frame', wall='+x')
    elif z == DB - 1:
        w.put(x, G, z - 1, 'item_frame', wall='+z')
    elif z == 0:
        w.put(x, G, z + 1, 'item_frame', wall='-z')
    else:
        w.put(x, G + 1, z, 'item_frame', wall='-y')


def feeds(w, info):
    """Every copper chest's deposit barrel in the building and its hopper line (FEEDS)."""
    vaults = {m['plot']: m for m in info['vaults']}
    info['feeds'], info['feed_problems'] = VF.fit_feeds(
        w, GROUND, FEEDS, vaults, barrel=lambda w_, x, z: barrel_at(w_, x, z), roofed=under_curtain())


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
    """A dirt path to each door over the lane (the grass and gravel over the vaults are part
    of the build)."""
    G = GROUND
    for x in DOOR_X:
        w.put(x, G - 1, -1, 'dirt_path')
        w.put(x, G - 1, -2, 'dirt_path')
    w.put(-1, G - 1, SIDE_DOOR[1], 'dirt_path')
    w.put(-2, G - 1, SIDE_DOOR[1], 'dirt_path')


def build(context=True):
    """Returns (World, info). context: the paths to the doors (the export leaves them out)."""
    st = Style(STYLE_NAME)
    R = dict(ROLES)
    w = World()
    info = dict()
    vaults(w, info)
    cellar_chests(info)
    shell(w, R)
    openings(w, R)
    ground_floor(w, R, info)
    loft(w, R, info)
    feeds(w, info)
    banners(w, info)
    if context:
        pad(w)
    st.weather(w)
    info['count'] = len(w.blocks)
    return w, info


def footprint(w, y0=GROUND):
    """(x0, x1, z0, z1) of every building block at or above the walking level (the banners
    included; the hatch, grass and gravel at g-1 are below)."""
    ps = [(x, z) for (x, y, z), b in w.blocks.items() if y >= y0]
    return (min(p[0] for p in ps), max(p[0] for p in ps), min(p[1] for p in ps), max(p[1] for p in ps))


def storage_counts(info):
    ch = info['cellar_chests']
    lo = info['loft_chests']
    fd = info['feeds']
    return dict(cellar_double=len(ch), cellar_used=sum(c['label'] != 'Spare' for c in ch),
                vaults=len(info['vaults']),
                dyes=sum(c['label'].endswith(' dye') for c in ch),
                wool=sum(c['label'].endswith(' wool') for c in ch),
                concrete=sum(c['label'].endswith(' concrete') for c in ch),
                inputs=sum(c['kind'] == 'inputs' and c['label'] != 'Spare' for c in ch),
                spare=sum(c['label'] == 'Spare' for c in ch),
                loft_single=len(lo), carpets=sum(c['kind'] == 'carpet' for c in lo),
                beds=sum(c['kind'] == 'bed' for c in lo), banners=sum(c['kind'] == 'banner' for c in lo),
                copper=len(fd), golems=len(fd), deposits=len(fd),
                hoppers=sum(len(r['chain']) for r in fd.values()),
                seen=sum(len(r['seen']) for r in fd.values()),
                longest=max(len(r['chain']) for r in fd.values()))
