"""Storage quarter: the old vault split into 8 store houses, one per isle,
laid out for copper golems.

Copper golems failed to sort the single big vault (they got lost). Here every
isle of the old layout sheet becomes its own 16x16 store house, and each
store house is split into 2 walled golem cells (2 bays each). Each cell has
one copper input chest, one golem and at most 8 target double chests, all on
one level. Every slot code, title and frame item from the sheet is kept
(vault_plan.py); see STORAGE_QUARTER.md for the golem rules and the mapping.

    python -m blockrender scenes/greymantle/storage_quarter.py

Writes out/storage_quarter_<view>.png:
    A_iso, B_iso             the whole quarter (one store house with its roof off)
    B_cut, A_cut             one store house (isle 1), cut above the frame band
    plan                     top-down of the quarter: buildings, cells, lane
    plan_buildings_1-4       each store house's cells with every slot code,
    plan_buildings_5-8       plus its slot table
    furnace_bank             section through the loft forge of store house 1

Coordinates: one store house is drawn in a canonical frame (u across its
front, left -> right; v from the front inward; front faces -z) and then
turned onto its plot so its front faces the lane.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from vault_plan import ISLES                          # noqa: E402
from vault_palettes import OPTIONS, ACCENT_BLOCKS     # noqa: E402
from storage_vault import fit_text, _hex              # noqa: E402
from furnace_bank import furnace_bank, drop           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

# ---------------------------------------------------------------- grid / storey
MOD = 16                 # USER: modules sit on 16x16 plots
SLAB = 2                 # USER: every floor is 2 blocks thick
CLEAR = 4                # CATALOG: 4 clear rows per storey (6-row storey)
G = 2                    # scene placement: walking level of the quarter
ROOF_MAT = 'deepslate_tile_stairs'   # CATALOG: deepslate tiles on every roof

# ---------------------------------------------------------------- store house (canonical frame)
# u: 0..15 across the plot, left -> right seen from the lane; v: 0..15 from the lane inward.
YARD = 2                 # ESTIMATE: rows v 0..1 in front of the house; with the opposite
#                          house's 2 rows they make the 4-wide lane
HOUSE_U0, HOUSE_U1 = 1, 14   # ESTIMATE: 14 wide, 1 row free on each side (2-wide seam paths)
WALL = 1                 # ESTIMATE: outer wall thickness
VEST = 2                 # ESTIMATE: entry hall (vestibule) depth, where the player drops items
CELL_WALL = 1            # ESTIMATE: wall between the vestibule and the cells (holds the
#                          copper chests and the cell doors)
CHEST_D = 1              # a chest column is 1 block
AISLE = 3                # SHEET-vault ESTIMATE kept: 3-wide aisle between the 2 chest walls
PARTITION = 2            # ESTIMATE: 2-thick wall between the 2 golem cells (no golem gets past)
SLOT_LEN = 2             # ESTIMATE (vault): one slot = one double chest, 2 wide
SLOTS_PER_WALL = 2       # SHEET: per bay, sec 1+3 on the left wall, 2+4 on the right
DIVIDER = 1              # ESTIMATE (vault): 1-block frame pilaster between the 2 bays of a cell
BAYS_PER_CELL = 2        # ESTIMATE (brief): one golem cell = 2 bays = 8 slots
# RULE (confirmed, Java and Bedrock): a chest does not open with a solid opaque block on top
# (barrels and stone count). Fine on a chest: chest, glass, stair, slab, hopper, air.
BARREL_ROWS = 0          # so: NO barrels over the golem chests (the first version had 2 per
#                          slot there); the cell over each double chest is air
STAIR_BARREL_ROWS = 2    # ESTIMATE: the free wall of the old stair bays 2.4 / 3.4: barrels on the
#                          floor, 2 high (barrel on barrel is fine; no chest under them)
LOFT_BARREL_U = (3, 12)  # ESTIMATE: manual-overflow barrels moved to the loft: one wall each side
LOFT_BARREL_V = (6, 13)  # ESTIMATE: ... over the cells, v 6..13 ...
LOFT_BARREL_ROWS = 2     # ESTIMATE: ... 2 high (loft floor g+6, g+7; roof at g+8 there) =
#                          32 barrels per house, as many as the 2 per slot they replace
CU_TOP = 'glass'         # ESTIMATE: glass over each copper input chest (a window into the cell)
#                          instead of a frame block; its item frame moves up to g+2
BAND_UP = 2              # ESTIMATE (vault): frame band with the item frames at floor + 2
CORNICE_UP = 3           # ESTIMATE (vault): trim course at floor + 3
DOOR_U = (7, 8)          # CATALOG: 2-wide door at local 7-8
CU_CHEST_U = (5, 10)     # ESTIMATE: copper input chests, cell A / B, next to the main door
CELL_DOOR_U = (3, 12)    # ESTIMATE: cell doors at the outer end of each cell wall
GOLEM_V = 9              # ESTIMATE: golem stand-in drawn mid-cell (it walks about)
WINDOW_U = (4, 11)       # ESTIMATE: 2-high windows either side of the door (vestibule)
LINTEL_U = (6, 9)        # ESTIMATE: accent lintel over the door, 4 wide, 1 out from the wall
GABLE_MARK_UP = 7        # ESTIMATE: accent band in both gables at floor + 7 (seen from both sides)
EAVES = 1                # ESTIMATE: 1-row roof overhang at the sides and the front (none at
#                          the back: the back wall is in the plot's edge row)

# ---------------------------------------------------------------- loft forge (furnace bank)
FORGE_HOUSE = 1          # ESTIMATE (brief): the bank sits in store house 1 (Ores, Copper &
#                          Redstone) so the blast furnaces feed cell A's copper input chest
FORGE_GROUPS = (('blast_furnace', 4, '-'),   # ESTIMATE (brief): 4 blast furnaces, output to
                ('furnace', 4, '+'))         # the front (-v) = the copper chest; 4 furnaces,
#                                              output to the back (+v) = a loft-floor barrel
FORGE_U = 6              # ESTIMATE: furnace row in the loft at u 6 (fuel row u 5), facing +u,
#                          i.e. towards the ridge where the loft is tallest (you stand at u 7-10)
FORGE_V0 = 6             # ESTIMATE: first blast furnace at v 6; the 8 furnaces fill v 6..13
LADDER_U = 10            # ESTIMATE: ladder from the vestibule (u 10, v 3, on the front wall,
#                          next to the door) up through the ceiling slab into the loft

# ---------------------------------------------------------------- quarter
LEFT_COL = [1, 2, 3, 4]  # ESTIMATE: isles front -> back on the left of the lane
RIGHT_COL = [5, 6, 7, 8]  # ESTIMATE: facing them across the lane (pairs 1-5 .. 4-8 as on the sheet)
ROWS = 4                 # derived: 4 plots deep
DROP_Z = (0, 1)          # ESTIMATE: drop-off barrels at the lane mouth
CUT_HOUSE = 1            # quarter view: this store house is shown with its roof off

# ---------------------------------------------------------------- render
CUT_UP = 2               # cutaway keeps rows up to floor + 2 (frame band, item frames)
CUT_PITCH = 46           # close-up seen steeper than iso, to look into the cells
CUT_SCALE = 64           # px per block, close-up
FORGE_PITCH = 26         # forge close-up: a low view from the front-right ...
FORGE_YAW = 58           # ... turned toward the furnace fronts (+u)
FORGE_SCALE = 60         # px per block, forge close-up
QUARTER_PITCH = 50       # the quarter is seen down the lane, from above
QUARTER_YAW = 22         # small yaw: look along the lane so it shows between the houses
QUARTER_SCALE = 24       # px per block, quarter view
STYLE = Style(label_size=24, glow=0.35)
PLAN_SCALE = 44          # px per block, quarter plan
TILE_SCALE = 76          # px per block, store-house tiles on the building sheets
OUT = 'out/storage_quarter'

# ---------------------------------------------------------------- derived (do not edit)
FRONT_V = YARD                                    # 2: front wall
BACK_V = MOD - 1                                  # 15: back wall, in the plot's edge row
VEST_V = (FRONT_V + 1, FRONT_V + VEST)            # 3..4
CELLWALL_V = FRONT_V + VEST + 1                   # 5
BAY_LEN = SLOTS_PER_WALL * SLOT_LEN               # 4
CELL_V0 = CELLWALL_V + 1                          # 6
CELL_LEN = BAYS_PER_CELL * BAY_LEN + DIVIDER      # 9
CELL_V1 = CELL_V0 + CELL_LEN - 1                  # 14
IN_U0, IN_U1 = HOUSE_U0 + WALL, HOUSE_U1 - WALL   # 2..13
CELL_W = CHEST_D + AISLE + CHEST_D                # 5
CELL_U0 = (IN_U0, IN_U0 + CELL_W + PARTITION)     # 2, 9: left chest column of cell A / B
assert CELL_V1 == BACK_V - WALL, 'cells do not fill the depth'
assert 2 * CELL_W + PARTITION == IN_U1 - IN_U0 + 1, 'cells do not fill the width'
assert DOOR_U[0] == CELL_U0[0] + CELL_W and DOOR_U[1] == CELL_U0[1] - 1
CEIL = G + CLEAR                                  # ceiling slab rows CEIL, CEIL+1
WALL_TOP = CEIL + 1
QX = 2 * MOD                                      # quarter: 2 plots across ...
QZ = ROWS * MOD                                   # ... 4 deep
LANE_X = (MOD - YARD, MOD + YARD - 1)             # 14..17
ISLE = {I['n']: I for I in ISLES}


# ---------------------------------------------------------------- slots -> cells
def cell_of_bay(b):
    return (b - 1) // BAYS_PER_CELL                # bays 1,2 -> cell 0 (A); 3,4 -> cell 1 (B)


def bay_v0(b):
    return CELL_V0 + ((b - 1) % BAYS_PER_CELL) * (BAY_LEN + DIVIDER)


def slot_cells(slot):
    """(u of the chest column, [v, v+1]) of a slot. L = left wall when you walk
    into the cell from the vestibule; sec 1/2 nearer the cell door (SHEET)."""
    b = int(slot['code'].split('.')[1])
    u0 = CELL_U0[cell_of_bay(b)]
    u = u0 if slot['side'] == 'L' else u0 + CELL_W - 1
    v0 = bay_v0(b) + (0 if slot['sec'] in (1, 2) else SLOT_LEN)
    return u, [v0 + i for i in range(SLOT_LEN)]


def cells(n):
    """The 2 golem cells of store house n: bays, aisle, copper chest, door, golem."""
    out = []
    for c in range(2):
        u0 = CELL_U0[c]
        bays = [b for b in ISLE[n]['bays'] if cell_of_bay(b['n']) == c]
        out.append(dict(c=c, name='AB'[c], u0=u0, u1=u0 + CELL_W - 1, bays=bays,
                        codes=f"{n}.{bays[0]['n']} + {n}.{bays[-1]['n']}",
                        cu=(CU_CHEST_U[c], CELLWALL_V), door=(CELL_DOOR_U[c], CELLWALL_V),
                        golem=(u0 + 2, GOLEM_V),
                        targets=sum(len(b['slots']) for b in bays)))
    return out


# ---------------------------------------------------------------- one store house
def store_house(n, opt):
    """Canonical store house for isle n: front wall at v = FRONT_V facing -z."""
    P = OPTIONS[opt]
    acc = ACCENT_BLOCKS[n - 1]
    w = World()
    info = dict(chests=0, barrels=0, frames=0, slots=0, copper=0, golems=0, gates=set())
    u0, u1, v0, v1 = HOUSE_U0, HOUSE_U1, FRONT_V, BACK_V

    # floor slab, shell walls (base course at g), corner quoins, ceiling slab
    w.fill(IN_U0, G - 2, v0 + 1, IN_U1, G - 2, v1 - 1, P['slab'])
    w.fill(IN_U0, G - 1, v0 + 1, IN_U1, G - 1, v1 - 1, P['floor'])
    for y in range(G - 2, WALL_TOP + 1):
        mat = P['wall_base'] if y <= G else P['wall']
        w.fill(u0, y, v0, u1, y, v0, mat)
        w.fill(u0, y, v1, u1, y, v1, mat)
        w.fill(u0, y, v0, u0, y, v1, mat)
        w.fill(u1, y, v0, u1, y, v1, mat)
    for u in (u0, u1):
        for v in (v0, v1):
            w.fill(u, G + 1, v, u, WALL_TOP, v, P['trim'])
    w.fill(IN_U0, CEIL, v0 + 1, IN_U1, CEIL + 1, v1 - 1, P['slab'])
    # vestibule floor: a line in front of the cell wall
    w.fill(IN_U0, G - 1, VEST_V[1], IN_U1, G - 1, VEST_V[1], P['floor_line'])
    w.fill(DOOR_U[0], G - 1, VEST_V[0], DOOR_U[1], G - 1, VEST_V[0], P['inlay'])

    # cell wall (vestibule | cells) and the partition between the cells, full height
    for y in range(G, CEIL):
        mat = P['wall_base'] if y == G else P['wall']
        w.fill(IN_U0, y, CELLWALL_V, IN_U1, y, CELLWALL_V, mat)
        w.fill(DOOR_U[0], y, CELLWALL_V, DOOR_U[1], y, CELL_V1, mat)
    w.fill(DOOR_U[0], G + CORNICE_UP, CELLWALL_V, DOOR_U[1], G + CORNICE_UP, CELLWALL_V, P['trim'])

    # golem cells
    for cl in cells(n):
        cu, cv = cl['cu']
        w.put(cu, G, cv, 'copper_chest', facing='-z')         # opens from both sides
        w.put(cu, G + 1, cv, CU_TOP)                          # nothing solid on a chest
        w.put(cu, G + 2, cv - 1, 'item_frame', open=True, facing='+z')
        du, dv = cl['door']
        w.fill(du, G, dv, du, G + 2, dv, P['frame'])
        w.clear(du, G, dv, du, G + 1, dv)
        w.door(du, G, dv, 'dark_oak_door', facing='-z', hinge='left' if cl['c'] == 0 else 'right')
        gu, gv = cl['golem']
        w.put(gu, G, gv, 'copper_golem', facing='-z')
        info['copper'] += 1
        info['golems'] += 1
        xl, xr = cl['u0'], cl['u1']
        for u in (xl, xr):
            for v in range(CELL_V0, CELL_V1 + 1):
                if (v - CELL_V0) % (BAY_LEN + DIVIDER) == BAY_LEN:
                    w.fill(u, G, v, u, G + BAND_UP, v, P['frame'])     # bay divider pilaster
                else:
                    w.put(u, G + BAND_UP, v, P['frame'])
                w.put(u, G + CORNICE_UP, v, P['trim'])
        dv_ = CELL_V0 + BAY_LEN
        w.fill(xl + 1, G - 1, dv_, xr - 1, G - 1, dv_, P['floor_line'])
        for v in (CELL_V0 + 2, CELL_V1 - 2):
            w.put(xl + 2, G + CORNICE_UP, v, 'lantern', hanging=True)
        # slots: double chest (golem target) + barrels (manual) + item frame on the band
        filled = set()
        for bay in cl['bays']:
            for s in bay['slots']:
                u, vs = slot_cells(s)
                face = '+x' if u == xl else '-x'
                for v in vs:
                    w.put(u, G, v, 'chest', facing=face)
                    for r in range(BARREL_ROWS):
                        w.put(u, G + 1 + r, v, 'barrel', axis='x')
                    filled.add((u, v))
                info['chests'] += SLOT_LEN
                info['barrels'] += SLOT_LEN * BARREL_ROWS
                info['slots'] += 1
                if s['frame'] != '—':
                    fu = u + 1 if u == xl else u - 1
                    w.put(fu, G + BAND_UP, vs[0], 'item_frame', open=True,
                          facing='-x' if u == xl else '+x')
                    info['frames'] += 1
        # stair bays of the old sheet (2.4, 3.4): the missing wall gets manual barrels
        for bay in cl['bays']:
            if len(bay['slots']) < 4:
                for u in (xl, xr):
                    for v in range(bay_v0(bay['n']), bay_v0(bay['n']) + BAY_LEN):
                        if (u, v) not in filled:
                            w.fill(u, G, v, u, G + STAIR_BARREL_ROWS - 1, v, 'barrel')
                            info['barrels'] += STAIR_BARREL_ROWS
                            info.setdefault('stair_barrels', []).append((u, v))
    w.put(DOOR_U[0] - 1, G + CORNICE_UP, VEST_V[0], 'lantern', hanging=True)
    w.put(DOOR_U[1] + 1, G + CORNICE_UP, VEST_V[0], 'lantern', hanging=True)
    if n == FORGE_HOUSE:
        info['forge'] = loft_forge(w, cells(n)[0])
        info['gates'] |= info['forge']['cells']
    else:
        info['ladder'] = loft_ladder(w)
    info['loft_barrels'] = loft_barrels(w)
    info['barrels'] += len(info['loft_barrels'])

    # front: 2-wide door, trim surround, windows, accent lintel, torches
    w.fill(DOOR_U[0] - 1, G, v0, DOOR_U[1] + 1, G + 2, v0, P['trim'])
    w.clear(DOOR_U[0], G, v0, DOOR_U[1], G + 1, v0)
    w.door(DOOR_U[0], G, v0, 'dark_oak_door', facing='-z', hinge='left')
    w.door(DOOR_U[1], G, v0, 'dark_oak_door', facing='-z', hinge='right')
    for u in WINDOW_U:
        w.fill(u, G + 1, v0, u, G + 2, v0, 'glass_pane')
    for u in range(LINTEL_U[0], LINTEL_U[1] + 1):
        w.put(u, G + CORNICE_UP, v0 - 1, acc, facing='+z', half='top')
    for u in (LINTEL_U[0] - 1, LINTEL_U[1] + 1):
        w.put(u, G + 2, v0 - 1, 'torch', wall='+z')
    info['gates'] |= {(u, y, v) for u in range(DOOR_U[0] - 1, DOOR_U[1] + 2)
                      for y in range(G, G + CORNICE_UP + 1) for v in (v0, v0 - 1)
                      if (u, y, v) in w.blocks}

    # pitched deepslate-tile roof, ridge front -> back, gables front and back
    half = (u1 - u0 + 1 + 2 * EAVES) // 2                    # 8 courses each side
    rv0, rv1 = v0 - EAVES, v1                                 # no overhang at the back
    for k in range(half):
        y = WALL_TOP + k
        for u, f in ((u0 - EAVES + k, '+x'), (u1 + EAVES - k, '-x')):
            w.fill(u, y, rv0, u, y, rv1, ROOF_MAT, facing=f)
            if u0 <= u <= u1 and k >= 2:                      # gable infill under the slope
                for v in (v0, v1):
                    w.fill(u, WALL_TOP + 1, v, u, y - 1, v, P['wall'])
    for v in (v0, v1):                                        # accent band in both gables
        for u in range(LINTEL_U[0], LINTEL_U[1] + 1):
            w.put(u, G + GABLE_MARK_UP, v, acc, facing='-z' if v == v0 else '+z', half='top')
    info['ridge_y'] = WALL_TOP + half - 1
    return w, info


def loft_ladder(w):
    ladder = [(LADDER_U, yy, VEST_V[0]) for yy in range(G, CEIL + 2)]
    for p in ladder:
        w.put(*p, 'ladder', open=True, facing='-z')
    return ladder


def loft_barrels(w):
    """Manual-overflow barrels in the loft (the roof space over the ceiling
    slab): golems ignore barrels, so the 8-row vertical reach does not matter."""
    y = CEIL + 2
    out = []
    for u in LOFT_BARREL_U:
        for v in range(LOFT_BARREL_V[0], LOFT_BARREL_V[1] + 1):
            for r in range(LOFT_BARREL_ROWS):
                w.put(u, y + r, v, 'barrel', axis='x')
                out.append((u, y + r, v))
    return out


def loft_forge(w, cell_a):
    """Furnace bank in the loft of the store house (the roof space over the
    2-thick ceiling slab). Blast furnaces: output hoppers in the slab run to the
    front, hand over to a hopper drop inside the cell wall, which ends in cell
    A's copper input chest: the golem sorts the ingots. Furnaces: output to a
    barrel set in the loft floor. Input, fuel and collection are barrels, which
    golems ignore."""
    y = CEIL + 2                                          # loft floor = top of the ceiling slab
    bank = furnace_bank(w, (FORGE_U, y, FORGE_V0), along='+z', back='-x', groups=FORGE_GROUPS,
                        input_block='barrel', fuel_block='barrel')
    cu, cv = cell_a['cu']
    blast, furn = bank['groups']
    assert blast['outlet'] == (cu + 1, y - 1, cv), blast['outlet']
    w.put(*blast['outlet'], 'hopper', facing='-x')        # hand-over, in the slab over the cell wall
    col = [blast['outlet']] + drop(w, (cu, y - 1, cv), G)  # down the cell wall into the copper chest
    w.remove(cu, G + 1, cv - 1)                           # its item frame moves 1 left (the block
    w.put(cu - 1, G + 1, cv - 1, 'item_frame', open=True, facing='+z')  # behind is a hopper now)
    w.put(*furn['outlet'], 'barrel')                      # furnace output, flush in the loft floor
    ladder = loft_ladder(w)
    lamp = (FORGE_U + 3, y, FORGE_V0 + 3)
    w.put(*lamp, 'lantern')
    cells_ = bank['cells'] | set(col) | {furn['outlet'], lamp} | set(ladder)
    return dict(bank=bank, drop=col, copper=(cu, G, cv), barrel=furn['outlet'], ladder=ladder,
                cells=cells_, hoppers=bank['hoppers'] + len(col), y=y)


# ---------------------------------------------------------------- placing houses on the quarter
ROT = {
    'left': {'+x': '+z', '-x': '-z', '+z': '-x', '-z': '+x'},    # front faces +x
    'right': {'+x': '-z', '-x': '+z', '+z': '+x', '-z': '-x'},   # front faces -x
}


def house_plot(n):
    """(plot x origin, plot z origin, side) of store house n."""
    if n in LEFT_COL:
        return 0, MOD * LEFT_COL.index(n), 'left'
    return MOD, MOD * RIGHT_COL.index(n), 'right'


def to_world(n, u, y, v):
    """Continuous canonical point -> quarter world point."""
    px, pz, side = house_plot(n)
    if side == 'left':
        return (px + MOD - v, y, pz + u)
    return (px + v, y, pz + MOD - u)


def to_world_block(n, u, y, v):
    px, pz, side = house_plot(n)
    if side == 'left':
        return (px + MOD - 1 - v, y, pz + u)
    return (px + v, y, pz + MOD - 1 - u)


def place(world, local, n):
    _, _, side = house_plot(n)
    rot = ROT[side]
    for (u, y, v), b in local.blocks.items():
        p = dict(b.props)
        for k in ('facing', 'wall'):
            if p.get(k) in rot:
                p[k] = rot[p[k]]
        if p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
        world.put(*to_world_block(n, u, y, v), b.name, **p)


def quarter(opt, roof_off=CUT_HOUSE):
    P = OPTIONS[opt]
    w = World()
    tot = dict(chests=0, barrels=0, frames=0, slots=0, copper=0, golems=0)
    keys = list(tot)
    # ground: grass at G-1; lane paved; 2-wide gravel paths along the seams between houses
    for x in range(QX):
        for z in range(QZ):
            w.put(x, G - 2, z, 'dirt')
            lane = LANE_X[0] <= x <= LANE_X[1]
            seam = (z % MOD in (0, MOD - 1)) and not lane
            if lane:
                edge = x in LANE_X
                w.put(x, G - 1, z, P['floor_line'] if edge else P['floor'])
            elif seam and 0 < z < QZ - 1:
                w.put(x, G - 1, z, 'gravel')
            else:
                w.put(x, G - 1, z, 'grass_block')
    for n in LEFT_COL + RIGHT_COL:
        local, info = store_house(n, opt)
        if n == roof_off:
            local.blocks = {p: b for p, b in local.blocks.items()
                            if p[1] <= G + CUT_UP or p in info['gates']}
        place(w, local, n)
        for k in keys:
            tot[k] += info[k]
        if 'forge' in info:
            tot['forge'] = info['forge']
    # drop-off at the lane mouth: unsorted-loot barrels either side, lanterns on top
    for x in LANE_X:
        for z in range(DROP_Z[0], DROP_Z[1] + 1):
            w.fill(x, G, z, x, G + 1, z, 'barrel')
        w.put(x, G + 2, DROP_Z[0], 'lantern')
    return w, tot


# ---------------------------------------------------------------- views
def house_label_point(n, roofed=True):
    if roofed:
        return to_world(n, (HOUSE_U0 + HOUSE_U1 + 1) / 2, WALL_TOP + 5, (FRONT_V + BACK_V + 1) / 2)
    return to_world(n, CELL_U0[1] + 2.5, G + 1, CELL_V0 + 4.5)


def quarter_iso(opt):
    w, tot = quarter(opt)
    I = ISLE
    labels = [L('Drop-off: barrels for unsorted loot at the lane mouth',
                (LANE_X[0] + .5, G + 2, DROP_Z[0] + .5), 'right')]
    c = cells(CUT_HOUSE)[0]
    labels.append(L(f'Golem cell (bays {c["codes"]}): 8 double chests, copper input chest, 1 golem',
                    to_world(CUT_HOUSE, c['u0'] + 2.5, G + 1, CELL_V0 + 6.5), 'right'))
    for n in LEFT_COL:
        roofed = n != CUT_HOUSE
        labels.append(L(f"{n}  {I[n]['name']}" + ('' if roofed else ' (roof off)'),
                        house_label_point(n, roofed), 'right'))
    for n in RIGHT_COL:
        labels.append(L(f"{n}  {I[n]['name']}", house_label_point(n), 'left'))
    if CUT_HOUSE == FORGE_HOUSE:
        b0 = tot['forge']['bank']['groups'][0]
        labels.append(L('Loft forge in house 1: 4 blast furnaces + 4 furnaces (roof cut away)',
                        to_world(FORGE_HOUSE, b0['input'][0] + .5, b0['input'][1] + 1,
                                 b0['input'][2] + .5), 'right'))
    labels.append(L('Lane, 4 wide: every store house door opens onto it',
                    (MOD, G, 9.5), 'left'))
    p = f'{OUT}_{opt}_iso.png'
    render(w, iso('front-left', yaw=QUARTER_YAW, pitch=QUARTER_PITCH), p, labels=labels,
           style=STYLE, scale=QUARTER_SCALE,
           title=f'Storage quarter, option {OPTIONS[opt]["name"]}: 8 store houses, '
                 f'one per isle, 2 golem cells each',
           note=f'{OPTIONS[opt]["blurb"]}; deepslate-tile roofs. 2 x 4 plots (32 x 64). '
                f'{tot["slots"]} slots = {tot["slots"]} golem-sorted double chests, '
                f'{tot["barrels"]} barrels, {tot["golems"]} golems, '
                f'{tot["copper"]} copper input chests.\n'
                'Isle accent stairs over every door and in both gables, so the colour shows '
                'from the lane and from outside the quarter.')
    return tot


def house_cut(opt, n=CUT_HOUSE):
    w, info = store_house(n, opt)
    cw = World()
    # the loft forge would float over cell A here: keep only its parts inside the cut (the
    # top of the hopper drop) and the ladder; the forge has its own close-up (furnace_bank)
    hide = set()
    if 'forge' in info:
        hide = info['forge']['cells'] - set(info['forge']['ladder'])
    cw.blocks = {p: b for p, b in w.blocks.items()
                 if p[1] <= G + CUT_UP or (p in info['gates'] and p not in hide)}
    # ground around the house
    for u in range(MOD):
        for v in range(MOD):
            if (u, G - 1, v) not in cw.blocks:
                cw.put(u, G - 1, v, P_ground(u, v))
    A, B = cells(n)
    top = G + CUT_UP + 0.5
    acc = ISLE[n]['accent']
    labels = [
        L(f'Golem cell A: bays {A["codes"]}, 8 double chests', (A['u0'] + 2.5, G + CUT_UP + 1,
                                                                CELL_V0 + 4.5), 'right'),
        L('Item frame on the band: the slot item (sheet)', (A['u1'] - .1, G + BAND_UP + .5,
                                                            bay_v0(2) + .5), 'right'),
        L('Air over each chest (no barrels: nothing solid on a chest)', (A['u1'] + .5, G + 1.5,
                                                                       bay_v0(2) + 2.5), 'right'),
        L('Double chest = golem target (floor row)', (A['u1'], G + .4, bay_v0(1) + 2.5), 'right'),
        L('Copper golem (stand-in), one per cell', (A['golem'][0] + .5, G + 1,
                                                    A['golem'][1] + .5), 'right'),
        L('Cell door (keeps the golem in)', (A['door'][0] + .5, G + 1.5, A['door'][1]), 'right'),
        L(f'Copper input chest, cell A (bays {A["codes"]})', (A['cu'][0] + .5, G + .8,
                                                              A['cu'][1]), 'right'),
        L('Glass over the copper chest (window into the cell)', (A['cu'][0] + .5, G + 1.5,
                                                                 A['cu'][1] + .5), 'right'),
        L(f'Golem cell B: bays {B["codes"]}, 8 double chests', (B['u0'] + 2.5, G + CUT_UP + 1,
                                                                CELL_V0 + 4.5), 'left'),
        L('Partition, 2 thick, full height', (DOOR_U[1] + .5, top, CELL_V0 + 6.5), 'left'),
        L(f'Copper input chest + frame, cell B (bays {B["codes"]})', (B['cu'][0] + .5, G + 1.5,
                                                              B['cu'][1]), 'left'),
        L('Vestibule: the player drops items here', (WINDOW_U[1] - .5, G, VEST_V[0] + .5), 'left'),
        L(f'Accent lintel: {acc} (isle {n} colour)', (LINTEL_U[1] + .5, G + CORNICE_UP + .5,
                                                       FRONT_V - .5), 'left'),
        L('Door from the lane (2 wide)', (DOOR_U[1] + .5, G + 1, FRONT_V), 'left'),
    ]
    if n == FORGE_HOUSE:
        fg = info['forge']
        b0 = fg['bank']['groups'][0]
        labels += [
            L('Hopper drop from the loft forge (above, not shown): ingots into copper chest A',
              (fg['drop'][-1][0] + .5, fg['drop'][-1][1] + 1, fg['drop'][-1][2] + .5), 'right'),
            L('Ladder up to the loft (forge + overflow barrels)', (LADDER_U + .5, G + 3.5, VEST_V[0] + .1), 'left'),
        ]
    p = f'{OUT}_{opt}_cut.png'
    render(cw, iso('front-left', pitch=CUT_PITCH), p, labels=labels, style=STYLE,
           scale=CUT_SCALE,
           title=f'Store house {n} ({ISLE[n]["name"]}), option {OPTIONS[opt]["name"]}: '
                 f'roof off, cut above the frame band',
           note='16 x 16 plot, house 14 x 14, one storey (4 clear rows), 2-thick ceiling slab, '
                'pitched deepslate-tile roof (removed here).\n'
                'Each cell: 1 copper input chest in the vestibule wall (filled from the '
                'vestibule, emptied by the golem from inside), 8 double chests, 1 golem. Nothing '
                'solid on any chest (air or glass above); overflow barrels are in the loft.')


def forge_closeup(opt='B', n=FORGE_HOUSE):
    """Section through the loft forge of store house n: cut on the furnace row
    (u <= FORGE_U) and behind the front wall (v >= 3), roof removed, seen from
    the front-right so the furnace fronts and the hopper drop show."""
    w, info = store_house(n, opt)
    w.blocks = {p: b for p, b in w.blocks.items() if b.name != ROOF_MAT}
    fg = info['forge']
    cu = fg['copper']
    for y in range(G, CEIL + 1):                       # cut the cell wall open beside the drop
        p = (cu[0] + 1, y, cu[2])
        if p not in fg['cells']:
            w.remove(*p)
    bk = fg['bank']
    b, f = bk['groups']
    c = lambda p, dx=.5, dy=.5, dz=.5: (p[0] + dx, p[1] + dy, p[2] + dz)   # noqa: E731
    labels = [
        L('Input barrel: raw ores (blast furnaces)', c(b['input'], dy=.9), 'right'),
        L('Fuel barrel (coal or charcoal blocks)', c(bk['fuel']['chest'], dy=.9), 'right'),
        L('Input line: hoppers along the row', c(b['line'][0], dx=1), 'right'),
        L('Fuel line + side hoppers behind the furnaces', c(bk['fuel']['line'][0], dz=.2), 'right'),
        L('4 blast furnaces: output runs to the FRONT', c(bk['at'](1), dx=1), 'right'),
        L('Output hoppers in the ceiling slab (loft floor)', c(b['output'][1], dx=1, dy=.6),
          'right'),
        L('Hand-over hopper (points -u) in the slab', c(fg['drop'][0], dx=1), 'right'),
        L('Hopper drop inside the cell wall (wall cut open here)', c(fg['drop'][3], dx=.8),
          'right'),
        L('Copper input chest, cell A: the golem sorts the ingots', c(cu, dx=.9, dy=.4), 'right'),
        L('Input barrel: sand, cobble, logs... (furnaces)', c(f['input'], dy=.9), 'left'),
        L('Down hoppers: feed each furnace from the top', c(f['down'][1], dx=1), 'left'),
        L('4 furnaces: output runs to the BACK', c(bk['at'](6), dx=1), 'left'),
        L('Furnace output barrel, set in the loft floor', c(fg['barrel'], dy=.95), 'left'),
        L('Loft barrels: manual overflow (moved off the chests)',
          c(info['loft_barrels'][1], dx=.3, dy=1), 'right'),
        L('Golem cell A (bays 1.1 + 1.2)', (cu[0] - 1, G + 1.5, CELL_V0 + 7.5), 'left'),
    ]
    k = bk['kinds']
    render(w, iso('front-right', yaw=FORGE_YAW, pitch=FORGE_PITCH), f'{OUT}_furnace_bank.png',
           clip={'x': (None, FORGE_U), 'z': (VEST_V[0], None)}, labels=labels, style=STYLE,
           scale=FORGE_SCALE,
           title=f'Store house {n}: loft forge over golem cell A, section through the hopper lines',
           note=f"{k['blast_furnace']} blast furnaces + {k['furnace']} furnaces, {fg['hoppers']} "
                f"hoppers ({bk['hoppers']} in the bank, {len(fg['drop'])} hand-over + drop), "
                '2 input barrels, 1 fuel barrel, 1 output barrel (golems ignore barrels).\n'
                'Blast furnace output -> copper input chest of cell A -> the golem puts the '
                'ingots into the iron / gold / copper chests of bays 1.1 and 1.2.')


def P_ground(u, v):
    return 'gravel' if v < FRONT_V else 'grass_block'


# ---------------------------------------------------------------- plans
def quarter_plan():
    w, tot = quarter('A', roof_off=None)
    top = G                                         # cut through the chest row
    f_b, f_c = font(20), font(16, bold=False)

    def draw(d, to_px, scale):
        for n in LEFT_COL + RIGHT_COL:
            I = ISLE[n]
            col = _hex(I['color'])
            # house outline in the isle colour
            a = to_px(to_world(n, HOUSE_U0, top + 1, FRONT_V))
            b = to_px(to_world(n, HOUSE_U1 + 1, top + 1, BACK_V + 1))
            d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])],
                        outline=col + (255,), width=6)
            # cell captions in the aisles
            for cl in cells(n):
                cx, cy = to_px(to_world(n, cl['u0'] + 2.5, top + 1, CELL_V0 + 6.5))
                lines = [f"Cell {cl['name']}: {cl['codes']}"] + \
                        [f"{b['name']}" for b in cl['bays']]
                bw = max(d.textlength(t, font=f_c) for t in lines) + 16
                bh = 8 + 20 * len(lines)
                d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 6,
                                    fill=(255, 255, 255, 225), outline=col + (255,), width=2)
                for i, t in enumerate(lines):
                    d.text((cx - bw / 2 + 8, cy - bh / 2 + 4 + 20 * i), t, font=f_c,
                           fill=(30, 30, 34, 255))
            # badge on the partition
            cx, cy = to_px(to_world(n, DOOR_U[1], top + 1, CELL_V0 + 5))
            title = f"{n}  {I['name']}"
            bw = d.textlength(title, font=f_b) + 20
            d.rounded_rectangle([cx - bw / 2, cy - 17, cx + bw / 2, cy + 17], 8,
                                fill=col + (240,), outline=(255, 255, 255, 255), width=2)
            d.text((cx - bw / 2 + 10, cy - 12), title, font=f_b, fill=(255, 255, 255, 255))

    A = cells(1)[0]
    labels = [
        L('Drop-off barrels (lane mouth)', (LANE_X[0] + .5, top, DROP_Z[0] + .5), 'right'),
        L('Copper input chest (one per cell). House 1, cell A: also fed by the loft forge',
          to_world(1, A['cu'][0] + .5, top, A['cu'][1] + .5), 'right'),
        L('Ladder up to the loft: overflow barrels (+ forge in house 1)', to_world(FORGE_HOUSE, LADDER_U + .5, top,
                                                                 VEST_V[0] + .3), 'right'),
        L('Store-house door (2 wide, local 7-8)', to_world(1, DOOR_U[0] + .2, top, FRONT_V + .5),
          'right'),
        L('2-wide seam path between houses', (6, top - 1, MOD - .5), 'right'),
        L('Lane, 4 wide', (MOD, top - 1, MOD - .5), 'left'),
        L('Stair bay 2.4 of the sheet: barrels', to_world(2, CELL_U0[1] + .5, top,
                                                          bay_v0(4) + 2), 'right'),
        L('Front of the quarter (entrance)', (MOD + 8, top - 1, .5), 'left'),
    ]
    p = f'{OUT}_plan.png'
    render(w, ortho('top'), p, clip={'y': (None, top)}, labels=labels, style=STYLE,
           scale=PLAN_SCALE, overlay=draw,
           title='Storage quarter plan, cut through the chest row: 8 store houses, 16 golem cells '
                 '(+ the loft forge over house 1, not shown)',
           note='Left of the lane isles 1-4, right 5-8 (front to back), so the sheet pairs 1-5, '
                '2-6, 3-7, 4-8 face each other as in the old hall.\n'
                'Each house: cell A = bays 1 + 2, cell B = bays 3 + 4. Slot codes per house: see '
                'the building sheets. The small copper figure in each aisle is the golem.')


def house_tile(n):
    """Plan of store house n (canonical, front at the bottom) with every slot code."""
    w, info = store_house(n, 'A')
    for u in range(MOD):
        for v in range(MOD):
            if (u, G - 1, v) not in w.blocks:
                w.put(u, G - 1, v, P_ground(u, v))
    top = G
    I = ISLE[n]
    col = _hex(I['color'])
    f_code, f_bay = font(19), font(18)

    def draw(d, to_px, scale):
        for cl in cells(n):
            a = to_px((cl['u0'], top + 1, CELL_V1 + 1))
            b = to_px((cl['u1'] + 1, top + 1, CELL_V0))
            d.rectangle([a, b], outline=col + (255,), width=5)
            for bay in cl['bays']:
                for s in bay['slots']:
                    u, vs = slot_cells(s)
                    left = u == cl['u0']
                    ax0 = u + 1 if left else u - 1.5
                    p0 = to_px((ax0, top + 1, max(vs) + 1))
                    p1 = to_px((ax0 + 1.5, top + 1, min(vs)))
                    x0p, y0p, x1p, y1p = p0[0] + 3, p0[1] + 3, p1[0] - 3, p1[1] - 3
                    openy = s['title'] == 'Open'
                    d.rounded_rectangle([x0p, y0p, x1p, y1p], 6,
                                        fill=(255, 255, 255, 215) if not openy
                                        else (240, 238, 232, 200),
                                        outline=col + (255,), width=2)
                    d.text((x0p + 6, y0p + 4), s['code'], font=f_code,
                           fill=col + (255,) if n != 2 else (40, 40, 46, 255))
                    fn, lines = fit_text(d, s['short'], x1p - x0p - 10)
                    for i, t in enumerate(lines[:3]):
                        d.text((x0p + 6, y0p + 28 + 17 * i), t, font=fn,
                               fill=(30, 30, 34, 255) if not openy else (110, 108, 104, 255))
            # bay names over the divider row
            cx, cy = to_px((cl['u0'] + 2.5, top + 1, CELL_V0 + BAY_LEN + .5))
            t = f"bay {n}.{cl['bays'][0]['n']} below, {n}.{cl['bays'][-1]['n']} above"
            tw = d.textlength(t, font=f_bay)
            d.text((cx - tw / 2, cy - 11), t, font=f_bay, fill=(255, 255, 255, 255),
                   stroke_width=3, stroke_fill=(30, 30, 34, 255))
        for u, v in info.get('stair_barrels', [])[:1]:
            p0 = to_px((u + (1 if u in CELL_U0 else -1.5), top + 1, v + 3.9))
            for i, t in enumerate(['old stair', 'bay: free', 'wall =', 'barrels']):
                d.text((p0[0] + 6, p0[1] + 4 + 21 * i), t, font=font(16),
                       fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(30, 30, 34, 255))

    A, B = cells(n)
    labels = [
        L(f"Copper input, cell A ({A['codes']})", (A['cu'][0] + .5, top, A['cu'][1] + .5), 'right'),
        L(f"Copper input, cell B ({B['codes']})", (B['cu'][0] + .5, top, B['cu'][1] + .5), 'left'),
        L('Door to the lane', (DOOR_U[1], top, FRONT_V + .5), 'left'),
    ]
    p = f'out/_tiles/storage_quarter_house_{n}.png'
    os.makedirs('out/_tiles', exist_ok=True)
    render(w, ortho('top'), p, clip={'y': (None, top)}, labels=labels, style=STYLE,
           scale=TILE_SCALE, overlay=draw,
           title=f"Store house {n}: {I['name']}  (accent: {I['accent']})",
           note='Copper figure under the slot boxes = the golem (one per cell).')
    return Image.open(p).convert('RGB'), info


def house_table(n, height):
    I = ISLE[n]
    col = _hex(I['color'])
    f_h, f_b, f_s = font(26), font(21), font(19, bold=False)
    width = 1000
    im = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(im)
    y = 10
    d.rounded_rectangle([0, y, width - 10, y + 40], 6, fill=col)
    d.text((10, y + 6), f"Store house {n}  {I['name']}", font=f_h, fill=(255, 255, 255))
    y += 54
    for cl in cells(n):
        d.text((4, y), f"Cell {cl['name']}  (bays {cl['codes']}): {cl['targets']} double chests, "
               f"copper chest, golem", font=f_b, fill=INK)
        y += 32
        for bay in cl['bays']:
            d.text((18, y), f"Bay {n}.{bay['n']}  {bay['name']}", font=f_b, fill=(60, 60, 68))
            y += 29
            for s in bay['slots']:
                fr = '' if s['frame'] == '—' else f"  [{s['frame']}]"
                d.text((36, y), f"{s['code']} {s['side']}", font=f_s,
                       fill=col if n != 2 else INK)
                d.text((128, y), f"{s['title']}{fr}", font=f_s, fill=(40, 40, 46))
                y += 25
            if len(bay['slots']) < 4:
                d.text((36, y), f"{n}.{bay['n']}: old stair bay, the free wall holds barrels",
                       font=f_s, fill=(120, 90, 50))
                y += 25
        y += 10
    assert y < height, 'table too tall'
    return im


def building_sheet(ns, tag):
    tiles = []
    for n in ns:
        tile, info = house_tile(n)
        tiles.append((tile, house_table(n, max(tile.height, 880)), n))
    gap, m, head = 40, 40, 90
    cw = max(t.width + tb.width + 20 for t, tb, _ in tiles)
    ch = max(max(t.height, tb.height) for t, tb, _ in tiles)
    W = 2 * m + 2 * cw + gap
    H = 2 * m + head + 2 * ch + gap
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((m, m), f'Storage quarter: store houses {tag}, every slot code (plan, front at the '
                   'bottom; L = left wall walking into the cell)', font=font(40), fill=INK)
    d.text((m, m + 50), 'One slot = 1 double chest at floor level (golem target), air above it '
                        '(nothing solid on a chest) + its item frame on the band. Manual overflow '
                        'barrels: in the loft.', font=font(24, False),
           fill=(70, 70, 78))
    for i, (t, tb, n) in enumerate(tiles):
        x = m + (i % 2) * (cw + gap)
        y = m + head + (i // 2) * (ch + gap)
        out.paste(t, (x, y))
        out.paste(tb, (x + t.width + 20, y + 20))
    p = f'{OUT}_plan_buildings_{tag}.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def main():
    for opt in ('B', 'A'):
        tot = quarter_iso(opt)
        house_cut(opt)
    print('totals', {k: v for k, v in tot.items() if k != 'forge'})
    forge_closeup()
    quarter_plan()
    building_sheet([1, 2, 3, 4], '1-4')
    building_sheet([5, 6, 7, 8], '5-8')


if __name__ == '__main__':
    main()
