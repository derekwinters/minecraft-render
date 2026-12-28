"""Kiln house (Färgargården, the dye ward of Järngård): the build itself (constants + build()).

A small greymantle stone workshop on the dye ward's back-east corner plot (2, 3), where
the glass, the terracotta, the glazed terracotta and the green dye (smelted cactus) are
fired. Rule (USER): buildings keep open space round them, even in a corner, and never
touch the curtain or the corner towers (above ground). The plot's
usable 12 x 12 is ward x 34..45, z 50..61; the east curtain's inner face is x 46, the back
curtain's z 62 and the back-east corner tower's west and north faces x 44 and z 60. Keeping
WALL_CLEARANCE open blocks from all of them leaves 10 x 8 (ward x 34..43, z 50..57), roof
and chimney included.

  * KILN ROOM (walking Y 93, one tall storey): 2 furnaces against the back wall (USER: two
    is fine), each with a hopper above (the items to smelt) and one on its outer side (the
    fuel), loaded and emptied by hand, in a brick chimney breast under a smoke hood and the
    chimney stack in the back wall. Barrel stacks 3 high for the glazed terracotta, the last
    2 terracotta and the raw stock; a crafting table; 4 deposit barrels; the vault stair
    comes up beside the door.
  * THE CELLAR (walking Y 87): plot (2, 3)'s whole chunk, fitted with the standard vault
    (USER rule: a building's cellar is always the full chunk(s) of its plot;
    scenes/greymantle/vault/). The vault is turned so its stair comes up inside the kiln room:
    30 double chests, 4 copper chests and golems fed from deposit barrels in the room. Stained
    glass (16) and terracotta take it in the colour order; the vault holds 30, so the last 2
    terracotta colours, the 16 glazed terracotta and the raw stock stand in barrels in the kiln
    room (the kit has no optional inner spine to add the missing 2 below ground).
  * WARD EDGE: the chunk reaches under the east and back curtains and under the back-east
    corner tower, whose foundations go only 1 row down (g-1, on top of the vault's ceiling
    slab); the outer hall rows under them are sealed with a 1-thick wall.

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
sys.path.insert(0, os.path.join(CASTLE, 'vault'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from castlekit import Style                           # noqa: E402
import dyehouse_kit as DK                             # noqa: E402
import vault_kit as V                                 # noqa: E402
import vault_fit as VF                                # noqa: E402

COLOURS, nice, ring = DK.COLOURS, DK.nice, DK.ring

# ---------------------------------------------------------------- footprint
WARD_X0, WARD_Z0 = 34, 50   # PLAN: plot (2, 3)'s usable corner in the dye ward's design frame
WALL_CLEARANCE = DK.WALL_CLEARANCE   # ESTIMATE (USER rule): 2 open blocks to the curtain / towers
W = 10                      # COUNT: ward x 34..43 (east curtain inner face x 46, less 2 clear)
D = 8                       # COUNT: ward z 50..57 (the corner tower's north face z 60 for x >= 44,
#                             less 2 clear; a full 10 wide reaches x 43, within 2 of the tower's
#                             west face x 44, so the building stops 2 short of z 60)
GROUND = DK.GROUND          # USER (Järngård): walking level Y 93
STOREY = DK.STOREY          # MODEL: 6-row storeys, 2-thick floors
CELLAR = GROUND + V.B       # USER (the standard vault): vault walking level g-6 = Y 87
WALL_TOP = GROUND + 6       # ESTIMATE: one tall storey, walls Y 93..99 (a smoke hood at Y 97)
ROOF_Y0 = WALL_TOP + 1      # COUNT: roof from Y 100, flush with the walls (EAVES 0), ridge along x
RIDGE_ROWS = D // 2         # COUNT: 4 courses (Y 100..103)
CHIMNEY = ((4, 5), (6, 7), GROUND + 4, ROOF_Y0 + RIDGE_ROWS + 2)   # ESTIMATE: 2 x 2 stack in the back
#                             wall (x 4..5, z 6..7) from the hood (Y 97) to Y 106, inside the footprint

# ---------------------------------------------------------------- the cellar: one standard chunk vault
CHUNK = dict(plot=(2, 3), origin=(-2, -2), turn='swap')   # PLAN: plot (2, 3)'s north-west corner in
#                             the module frame (ward x 32, z 48). ESTIMATE: the vault turned (x and z
#                             swapped, one of the kit's 8 turns) so its stair climbs east along the
#                             front ring and comes up inside the kiln room at (7, 1)
CURTAIN = 12                # PLAN: the east (ward x 46..) and back (ward z 62..) curtains cover module
#                             x >= 12 and z >= 12 (plot-local 14..15: the vault ring and the hall row)
TOWER = 9                   # PLAN: the back-east corner tower's one-row foundation covers ward x >= 43,
#                             z >= 59, i.e. module x >= 9 and z >= 9
SEAL = 13                   # USER (ward-edge rule): the outer hall rows under the curtains (module
#                             x 13 and z 13, plot-local 15) are filled with a 1-thick wall
# Storage in the vault (USER: stained glass and terracotta first), then barrels in the kiln room:
VAULT_ORDER = [f'{nice(c)} stained glass' for c in COLOURS] + [f'{nice(c)} terracotta' for c in COLOURS]

# ---------------------------------------------------------------- kiln room (ESTIMATE)
DOOR_X = (2, 3)             # ESTIMATE: 2-wide door in the front (north) wall, beside the vault stair
FURNACES = ((4, 6), (5, 6))  # USER (two is fine): 2 furnaces against the back wall under the chimney,
#                             facing north, loaded through hoppers and emptied by hand; furnaces, not blast furnaces (a
#                             blast furnace smelts only ores and metal: sand, clay and cactus need a furnace)
# USER: a hopper above each furnace (pointing down: the items to smelt) and one on its side (pointing
# into it: the fuel); the side hoppers on the outer sides; no output hopper. Both loaded by hand.
TOP_HOPPERS = [((x, GROUND + 1, z), '-y') for x, z in FURNACES]
SIDE_HOPPERS = [((3, GROUND, 6), '+x'), ((6, GROUND, 6), '-x')]
BREAST = GROUND + 2, GROUND + 3   # ESTIMATE: a brick chimney breast over the top hoppers up to the hood
RAILS = ((4, 1), (5, 2), (6, 2))   # ESTIMATE: stone-brick wall rail round the stair opening (5..6, 1)
GLAZED = ((1, 1), (1, 2), (1, 3), (1, 4))   # ESTIMATE: the 16 glazed terracotta on the west wall,
GLAZED_H = 4                #   4 high (Y 93..96), white..pink front to back ((1, 5) and (1, 6) stay
#                             clear: the item frames of the west-wall and back-wall deposit barrels)
LEFT = (2, 6)               # ESTIMATE: the 2 terracotta the vault cannot take, a 2-high stack on the
#                             back wall beside the fuel hopper
STOCK = ((8, 5), (8, 6))    # ESTIMATE: raw stock on the east wall, 3 high ((7, 6) stays open to reach
STOCK_H = 3                 #   the corner stack)
RAW = ('Sand', 'Red sand', 'Clay', 'Glass (clear)', 'Terracotta (plain)', 'Fuel: coal / charcoal')
CRAFT = (8, 4)              # ESTIMATE: crafting table on the east wall (the side hoppers take x 3 and 6;
#                             (8, 2..3) stay clear: the way to the vault stair at (7..8, 1))
WINDOWS = ((0, 6), (9, 3), (5, 0), (7, 0))   # ESTIMATE: 2-high windows
LAMPS = ((3, 3), (6, 3))
# Deposit barrels and hopper lines {(plot, slot): (barrel (x, z), waypoints (x, level, z))}, as
# dyehouse_kit.FEEDS (level 1 = g-1 under a wall or a barrel, 2 = g-2), ESTIMATE:
FEEDS = {
    ((2, 3), 13): ((7, 2), None),                                     # beside the stair top
    ((2, 3), 5): ((0, 5), [(0, 1, 5), (0, 1, 7), (0, 2, 7)]),          # in the west wall
    ((2, 3), 3): ((W - 1, 1), [(9, 1, 1), (9, 1, 7), (9, 2, 7), (11, 2, 7)]),   # under the east wall
    ((2, 3), 1): ((1, D - 1), [(1, 1, 7), (1, 2, 7), (1, 2, 11), (4, 2, 11)]),  # back wall, by the outlet
}

ROLES = dict(DK.ROLES, floor='smooth_stone', hearth='bricks', hood='stone_brick_stairs')


def under_edge(x, z):
    """Is the g-1 row at module (x, z) a curtain or tower foundation (not the module's)?"""
    return x >= CURTAIN or z >= CURTAIN or (x >= TOWER and z >= TOWER)


def chunk_cells():
    ox, oz = CHUNK['origin']
    return [(x, z) for x in range(ox, ox + V.CHUNK) for z in range(oz, oz + V.CHUNK)]


def yard_cell(x, z):
    ox, oz = CHUNK['origin']
    return ox + 2 <= x and oz + 2 <= z


def vault(w, info):
    G = GROUND
    edge = {q for q in chunk_cells() if under_edge(*q)}
    ox, oz = CHUNK['origin']
    seal = sorted({(SEAL, z) for z in range(oz, oz + V.CHUNK)} | {(x, SEAL) for x in range(ox, ox + V.CHUNK)})
    ms, probs = VF.fit_cellar(w, G, [CHUNK], edge, yard_cell, dict(yard='grass_block', lane='gravel',
                                                                      seal=ROLES['seal']), seal=seal)
    info['vault'], info['vault_problems'], info['sealed'] = ms[0], probs, seal
    rows = (G + V.B + 1, G + V.B, G + V.LOW)                       # top, middle, bottom
    chests = []
    k = 0
    for i, cl in enumerate(VF.ordered_columns(ms[0])):
        for y in rows:
            label = VAULT_ORDER[k]
            chests.append(dict(where='vault', bay=cl['bay'], cells=cl['cells'], y=y, label=label,
                               column=i, colour=label.rsplit(' ', 2 if 'glass' in label else 1)[0]))
            k += 1
    info['chests'] = chests
    info['columns'] = [dict(bay=cl['bay'], cells=cl['cells'], face=cl['face'], index=i)
                       for i, cl in enumerate(VF.ordered_columns(ms[0]))]


def shell(w, R):
    """The kiln room's walls on the vault's ceiling slab (g-2), the floor row g-1, the roof."""
    G = GROUND
    x1, z1 = W - 1, D - 1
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
    for x, z in FURNACES:                                         # fed and emptied by hand
        w.put(x, G, z, 'furnace', facing='-z')
    info['furnaces'] = [(x, G, z) for x, z in FURNACES]
    for p, f in TOP_HOPPERS + SIDE_HOPPERS:                       # loaded by hand, no output hopper
        w.put(*p, 'hopper', facing=f)
    info['furnace_hoppers'] = TOP_HOPPERS + SIDE_HOPPERS
    # a brick chimney breast over the furnaces, a smoke hood (upside-down stone-brick stairs) in
    # front of it and the chimney in the back wall
    (cx0, cx1), (cz0, cz1), cy0, cy1 = CHIMNEY
    for x, z in FURNACES:
        for y in range(BREAST[0], BREAST[1] + 1):
            w.put(x, y, z, R['hearth'])
        w.put(x, G + 4, z - 1, R['hood'], facing='+z', half='top')
    for y in range(cy0, cy1 + 1):
        for x in range(cx0, cx1 + 1):
            for z in range(cz0, cz1 + 1):
                w.put(x, y, z, R['hearth'] if y > WALL_TOP else R['wall'])
    for x in range(cx0, cx1 + 1):                                 # chimney cap
        for z in range(cz0, cz1 + 1):
            w.put(x, cy1 + 1, z, 'stone_brick_slab')
    info['chimney'] = CHIMNEY
    m = info['vault']
    for p in m['slab_open']:                                      # the vault stair comes up here
        w.remove(*p)
    for x, z in RAILS:
        w.put(x, G, z, R['rail'])
    store = []
    glazed = [f'{nice(c)} glazed terracotta' for c in COLOURS]
    left = VAULT_ORDER[len(info['chests']):]                      # what the vault could not take
    for k, (x, z) in enumerate(GLAZED):
        for h in range(GLAZED_H):                                 # bottom to top
            p = (x, G + h, z)
            w.put(*p, 'barrel', facing='+x')
            store.append(dict(where='room', cell=p, label=glazed[k * GLAZED_H + h]))
    for h, label in enumerate(left):
        p = (LEFT[0], G + h, LEFT[1])
        w.put(*p, 'barrel', facing='-z')
        store.append(dict(where='room', cell=p, label=label))
    raw = iter(RAW)
    for x, z in STOCK:
        for h in range(STOCK_H):
            p = (x, G + h, z)
            w.put(*p, 'barrel', facing='-x')
            store.append(dict(where='room', cell=p, label=next(raw)))
    info['room_store'] = store
    w.put(CRAFT[0], G, CRAFT[1], 'crafting_table')
    for x, z in LAMPS:
        w.put(x, WALL_TOP, z, 'lantern', hanging=True)


def barrel_at(w, x, z):
    """A deposit barrel at (x, G, z) with an item frame: on its room face in a wall, else on the lid."""
    G = GROUND
    w.put(x, G, z, 'barrel')
    if x == W - 1:
        w.put(x - 1, G, z, 'item_frame', wall='+x')
    elif x == 0:
        w.put(x + 1, G, z, 'item_frame', wall='-x')
    elif z == D - 1:
        w.put(x, G, z - 1, 'item_frame', wall='+z')
    else:
        w.put(x, G + 1, z, 'item_frame', wall='-y')


def feeds(w, info):
    info['feeds'], info['feed_problems'] = VF.fit_feeds(
        w, GROUND, FEEDS, {CHUNK['plot']: info['vault']}, barrel=barrel_at,
        roofed={q for q in chunk_cells() if under_edge(*q)})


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
    vault(w, info)
    shell(w, R)
    openings(w, R)
    kiln_room(w, R, info)
    feeds(w, info)
    if context:
        pad(w)
    st.weather(w)
    info['count'] = len(w.blocks)
    return w, info


def storage_counts(info):
    ch = info['chests']
    rs = info['room_store']
    lab = [c['label'] for c in ch]
    rl = [c['label'] for c in rs]
    fd = info['feeds']
    return dict(double=len(ch), stained=sum(l.endswith('stained glass') for l in lab),
                terracotta=sum(l.endswith(' terracotta') and 'glazed' not in l for l in lab),
                glazed=sum(l.endswith('glazed terracotta') for l in lab),
                room_barrels=len(rs), room_glazed=sum(l.endswith('glazed terracotta') for l in rl),
                room_terracotta=sum(l.endswith(' terracotta') and 'glazed' not in l and 'plain' not in l
                                    for l in rl),
                raw=sum(l in RAW for l in rl), spare=sum(l == 'Spare' for l in rl),
                shortfall=len(VAULT_ORDER) - len(ch),
                copper=len(fd), golems=len(fd), deposits=len(fd),
                hoppers=sum(len(r['chain']) for r in fd.values()),
                seen=sum(len(r['seen']) for r in fd.values()))
