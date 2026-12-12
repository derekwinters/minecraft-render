"""Workshop + golem vault: two layouts for each of three workshops.

The vaults are the storage quarter's store houses 1, 2 and 7: each holds the
isle's 2 golem cells (cell A = bays 1 + 2, cell B = bays 3 + 4) with the exact
slot codes, titles and frame items of vault_plan.py, laid out as in
storage_quarter.py (5 x 9 cells, 8 double chests on the floor row, 2 barrels
above, item frame band, copper input chest in the cell wall, 1 golem). Here
every cell is closed by an IRON door with a button on each side.

U (underground), one 16 x 16 plot on a cut pad (level terrace at g). The
vault storey fills the whole cell inside a 1-thick perimeter wall (rows 0
and 15, USER), so it is a sealed, isolated section; no exterior door, the
only way in is the stair from the workshop:

          ground g      +-------- slate roof --------+
    ====================| workshop g .. g+3          |=======  furnaces, drop-offs
    |##################### ground slab g-2, g-1 ###########|  hopper line in g-1
    |# vestibule z 1..4 | cell wall z 5 | cells A, B z 6..14 #|  (g-6 .. g-3)
    |##################### floor slab g-8, g-7 #############|
     x 0 / z 0 .. 15: perimeter wall; hoppers drop through the slab and the
     cell wall into the copper input chests (g-6)

S (same level), two plots side by side (32 x 16) on one terrace:

    +-- workshop (x 2..19) --+= cell wall x 20 =+-- cells x 21..29 --+
    | furnaces at g+1 on output hoppers at g  -> copper chests at g   |

Coordinates: x across the downhill front (left -> right), z into the hill,
y relative to g (the workshop's walking level). The cell layout is drawn in
the storage quarter's house frame (u across the house front, v from the
vestibule inward) and mapped onto the plot by CellFrame.

Sources: USER = stated by the user, CATALOG = catalog.md / the connection
rules, SHEET = the storage quarter / old vault sheet (vault_plan.py,
storage_quarter.py), RESEARCH = player reports on golem / hopper behaviour,
ESTIMATE = a proposal of this module. Notes: WORKSHOP_VAULTS.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kit as K                              # noqa: E402
import storage_quarter as SQ                 # noqa: E402
from vault_palettes import OPTIONS, ACCENT_BLOCKS   # noqa: E402
from blockrender import World                # noqa: E402

# ---------------------------------------------------------------- shared standard
PLOT = 16                   # USER: plots are 16 x 16
SLAB = K.SLAB               # USER: floors are 2 blocks thick
CLEAR = K.CLEAR             # CATALOG: 4 clear rows per storey
STOREY = K.STOREY           # CATALOG: 6 rows floor to floor; terraces step by whole storeys
WALL_UP = CLEAR - 1         # walls end at g + 3, roof from g + 4 (CATALOG)
DOOR_X = (7, 8)             # CATALOG (connections 4): door slots at local 7-8 of a plot edge
ROOF_EAVES = 1              # ESTIMATE: slate eaves 1 out over the front and back walls
CELL_MATS = OPTIONS['A']    # SHEET: storage quarter option A (castle standard) inside the cells
ISLE_OF = {'portal': 7, 'stone': 2, 'ore': 1}   # USER brief: houses 7, 2 and 1 of the quarter
GOLEM_RANGE_UP = 8          # RESEARCH: golem search about 8 rows up / down ...
GOLEM_RANGE_XZ = 32         # RESEARCH: ... and about 32 across

# ---------------------------------------------------------------- U: underground (one plot)
U_VAULT = (0, PLOT - 1)     # USER: the underground storey fills the whole 16 x 16 cell ...
U_PERIM = 1                 # USER/CATALOG (connections 9): ... except a 1-thick perimeter wall
#                             in the edge rows 0 and 15; room inside 1..14 (14 x 14)
U_BX = (1, 14)              # CATALOG/SHEET: workshop above ground keeps the store-house
U_BZ = (2, 15)              # footprint 14 x 14 (x 1..14), front inset 2 (apron), back in row 15
U_LINE_X = (1, 14)          # ESTIMATE: cells keep the store-house frame (u 2..13); the 1-row
#                             strips at x 1 and x 14 are lined solid beside the cells
U_VEST_Z = (1, 4)           # derived: vestibule z 1..4 (4 deep, 14 wide) in front of the cell wall
U_TIE_X = (5, 10)           # ESTIMATE: dark oak tie beams at g+4 carry the workshop lanterns
U_SHOP_WIN_X = (4, 11)      # ESTIMATE: workshop windows front and back (g+1 .. g+2)
U_SIDE_WIN_Z = (6, 11)      # ESTIMATE: workshop side windows
U_STAIR_Z = 3               # ESTIMATE: straight stair along z 3 (vestibule / workshop front row)
U_STAIR_X0 = 13             # ... foot tread at x 13 (from x 14), climbing -x to x 9; landing x 8
U_STAIR_TREADS = STOREY - 1  # CATALOG: 6 rises = 1 storey (5 treads + the slab)
U_BANK_X = (2, 3, 4, 5)     # ESTIMATE: 4 furnaces in the workshop, over the cell wall (z 5)
U_BANK_Z = SQ.CELLWALL_V    # = 5: the bank stands right over the cell wall
U_FUEL_Z = U_BANK_Z + 1     # fuel hoppers into the furnace backs, fuel barrels on them
U_DROP_A_X = 6              # drop-off barrel for cell A, on the hopper line
U_DROP_B_X = SQ.CU_CHEST_U[1]   # = 10: drop-off barrel for cell B, right over its chute
U_CUT_BACK = 2              # ESTIMATE (scene): cut-pad retaining wall 2 high, 3 rows behind the plot

# ---------------------------------------------------------------- S: same level (two plots)
S_W = 2 * PLOT              # ESTIMATE (fit, see the notes): 2 plots side by side along the terrace
S_BX = (1, 30)              # ESTIMATE: 1-row seam strips at both ends
S_BZ = (2, 15)              # CATALOG: front inset 2; back wall in the plot edge row
S_SHIFT = 15                # cell frame: v -> x = v + 15 (cell wall x 20, cells x 21..29)
S_FLIP = 16                 # cell frame: u -> z = 16 - u (so cell A is at the back, z 10..14)
S_CELLWALL_X = SQ.CELLWALL_V + S_SHIFT          # 20
S_BANK_X = S_CELLWALL_X - 1                     # 19: bank column, against the cell wall
S_BANK_Z = (8, 9, 10, 11)   # ESTIMATE: 4 furnaces at g+1; z 11 is in front of copper chest A
S_FUEL_FEED_Z = 7           # ESTIMATE: fuel barrel (g+3) + feed hopper (g+2) beside the bank
S_DROP_A_Z = 12             # ESTIMATE: drop-off barrel A at g+1 on a hopper into the line
S_TIE_X = (6, 12, 17)       # ESTIMATE: tie beams over the workshop
S_SHOP_WIN_X = (4, 11, 14, 17)   # ESTIMATE: front windows of the workshop
S_BACK_WIN_X = (4, 11, 17)
S_SIDE_WIN_Z = (6, 11)
S_CEIL = CLEAR              # cells get a 2-thick ceiling slab at g+4, g+5 (SHEET: as the store houses)

# ---------------------------------------------------------------- terrain (scene only, ESTIMATE)
TER_SIDE = 4
TER_FRONT = 5
TER_BACK = 6
TER_DEPTH = 1

# ---------------------------------------------------------------- exterior extras (ESTIMATE)
CHIMNEY = 2                 # blacksmith: 2 x 2 stack over the smoke hood, 2 above the ridge
LEANTO_X = (10, 13)         # stonemason: stone-yard lean-to on the front apron, x 10..13
GABLE_WIN_H = 7             # portal room: tall window in the left gable, g+1 .. g+7

STAIRS_TRIM = K.TRIM_STAIRS


# ================================================================ cell frame
FACE_S = {'+x': '-z', '-x': '+z', '+z': '+x', '-z': '-x'}


class CellFrame:
    """Maps the storage quarter's house frame (u, v) onto the plot.
    U: x = u, z = v (identical to a store house on its plot).
    S: x = v + 15, z = 16 - u (the house turned so the cells run along +x)."""

    def __init__(self, kind):
        self.kind = kind

    def xz(self, u, v):
        return (u, v) if self.kind == 'U' else (v + S_SHIFT, S_FLIP - u)

    def pt(self, u, y, v):
        """Continuous point (u, y, v) -> world point."""
        return (u, y, v) if self.kind == 'U' else (v + S_SHIFT, y, S_FLIP + 1 - u)

    def face(self, f):
        return f if self.kind == 'U' or f not in FACE_S else FACE_S[f]

    def props(self, p):
        p = dict(p)
        for k in ('facing', 'wall'):
            if k in p:
                p[k] = self.face(p[k])
        if self.kind == 'S' and p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
        return p

    def put(self, w, u, y, v, name, **p):
        x, z = self.xz(u, v)
        w.put(x, y, z, name, **self.props(p))

    def door(self, w, u, y, v, name, facing, hinge):
        x, z = self.xz(u, v)
        w.door(x, y, z, name, facing=self.face(facing), hinge=hinge)


# ================================================================ golem cells (shared by U and S)
def golem_cells(w, F, n, y, button, frame_over_copper=True):
    """The 2 golem cells of store house n with their cell wall and partition,
    at walking level y, mapped by F. Iron doors with a button on each side.
    Returns a list of cell dicts with world positions."""
    M = CELL_MATS
    for yy in range(y, y + CLEAR):
        mat = M['wall_base'] if yy == y else K.BODY
        for u in range(SQ.IN_U0, SQ.IN_U1 + 1):
            F.put(w, u, yy, SQ.CELLWALL_V, mat)
        for u in SQ.DOOR_U:                               # partition, 2 thick (SHEET)
            for v in range(SQ.CELLWALL_V, SQ.CELL_V1 + 1):
                F.put(w, u, yy, v, mat)
    for u in range(SQ.IN_U0, SQ.IN_U1 + 1):               # cell floors
        for v in range(SQ.CELL_V0, SQ.CELL_V1 + 1):
            if u not in SQ.DOOR_U:
                F.put(w, u, y - 1, v, M['floor'])
    out = []
    for cl in SQ.cells(n):
        c = cl['c']
        cu, cv = cl['cu']
        F.put(w, cu, y, cv, 'copper_chest', facing='-z')
        if frame_over_copper:                               # beside the chute (SHEET: moved 1)
            F.put(w, cu - 1, y + 1, cv - 1, 'item_frame', open=True, facing='+z')
        du, dv = cl['door']
        for yy in range(y, y + 3):
            F.put(w, du, yy, dv, M['frame'])
        F.door(w, du, y, dv, 'iron_door', facing='-z', hinge='left' if c == 0 else 'right')
        side = -1 if c == 0 else 1                          # outer button away from the copper chest
        b_out = (du + side, y + 1, dv - 1)
        b_in = (du - side, y + 1, dv + 1)
        F.put(w, *b_out, button, wall='+z')
        F.put(w, *b_in, button, wall='-z')
        gu, gv = cl['golem']
        F.put(w, gu, y, gv, 'copper_golem', facing='-z')
        xl, xr = cl['u0'], cl['u1']
        for u in (xl, xr):
            for v in range(SQ.CELL_V0, SQ.CELL_V1 + 1):
                if (v - SQ.CELL_V0) % (SQ.BAY_LEN + SQ.DIVIDER) == SQ.BAY_LEN:
                    for yy in range(y, y + SQ.BAND_UP + 1):
                        F.put(w, u, yy, v, M['frame'])          # bay divider pilaster
                else:
                    F.put(w, u, y + SQ.BAND_UP, v, M['frame'])
                F.put(w, u, y + SQ.CORNICE_UP, v, M['trim'])
        dv_ = SQ.CELL_V0 + SQ.BAY_LEN
        for u in range(xl + 1, xr):
            F.put(w, u, y - 1, dv_, M['floor_line'])
        for v in (SQ.CELL_V0 + 2, SQ.CELL_V1 - 2):
            F.put(w, xl + 2, y + SQ.CORNICE_UP, v, 'lantern', hanging=True)
        slots, filled = [], set()
        for bay in cl['bays']:
            for s in bay['slots']:
                u, vs = SQ.slot_cells(s)
                face = '+x' if u == xl else '-x'
                for v in vs:
                    F.put(w, u, y, v, 'chest', facing=face)
                    for r in range(SQ.BARREL_ROWS):
                        F.put(w, u, y + 1 + r, v, 'barrel', axis='x')
                    filled.add((u, v))
                if s['frame'] != '—':
                    fu = u + 1 if u == xl else u - 1
                    F.put(w, fu, y + SQ.BAND_UP, vs[0], 'item_frame', open=True,
                          facing='-x' if u == xl else '+x')
                slots.append(dict(s, u=u, vs=vs, left=u == xl, bay=bay['n']))
        stair_barrels = []
        for bay in cl['bays']:                              # old stair bays (2.4): barrels
            if len(bay['slots']) < 4:
                for u in (xl, xr):
                    for v in range(SQ.bay_v0(bay['n']), SQ.bay_v0(bay['n']) + SQ.BAY_LEN):
                        if (u, v) not in filled:
                            for yy in range(y, y + 1 + SQ.BARREL_ROWS):
                                F.put(w, u, yy, v, 'barrel')
                            stair_barrels.append((u, v))
        def W(u, yy, v):
            x, z = F.xz(u, v)
            return (x, yy, z)
        out.append(dict(cl, F=F, y=y, slots=slots, stair_barrels=stair_barrels,
                        copper=W(cu, y, cv), door=W(du, y, dv), b_out=W(*b_out), b_in=W(*b_in),
                        golem_at=W(gu, y, gv)))
    return out


def walls(w, x0, x1, z0, z1, y0, y1, mat):
    """Four 1-thick walls of the rectangle, rows y0..y1."""
    w.fill(x0, y0, z0, x1, y1, z0, mat)
    w.fill(x0, y0, z1, x1, y1, z1, mat)
    w.fill(x0, y0, z0, x0, y1, z1, mat)
    w.fill(x1, y0, z0, x1, y1, z1, mat)


def door_with_surround(w, x_pair, y, z, facing, a_full, feature=K.FEATURE, torches=True):
    """2-wide dark oak door in a wall at z, chiseled lintel, accent-A surround."""
    for x in x_pair:
        w.remove(x, y, z)
        w.remove(x, y + 1, z)
    w.door(x_pair[0], y, z, K.DOOR, facing=facing, hinge='left')
    w.door(x_pair[1], y, z, K.DOOR, facing=facing, hinge='right')
    for x in x_pair:
        w.put(x, y + 2, z, feature)
    for x in (x_pair[0] - 1, x_pair[1] + 1):
        for yy in range(y, y + 3):
            w.put(x, yy, z, a_full)
    for x in range(x_pair[0] - 1, x_pair[1] + 2):
        w.put(x, y + 3, z, a_full)
    if torches:
        dz = -1 if facing == '-z' else 1
        for x in (x_pair[0] - 2, x_pair[1] + 2):
            w.put(x, y + 2, z + dz, 'torch', wall=('+z' if facing == '-z' else '-z'))


def window(w, x, z, f, axis, b_full):
    for yy in (f + K.WIN_UP, f + K.WIN_UP + 1):
        w.put(x, yy, z, K.GLASS, axis=axis)
    w.put(x, f + K.LINTEL_UP, z, b_full)


def furnace_column(w, x, z, y, furnace, front, out_facing):
    """Furnace at y (lit, front toward `front`), input hopper + barrel above,
    output hopper under it pointing `out_facing`."""
    w.put(x, y, z, furnace, facing=front, lit=True)
    w.put(x, y + 1, z, 'hopper', facing='-y')
    w.put(x, y + 2, z, 'barrel')
    w.put(x, y - 1, z, 'hopper', facing=out_facing)


# ================================================================ U: terrain, shell, stair, chain
def u_ground(g, x, z):
    """Terrain top (walking level) around the U plot: a cut pad at g, the
    hillside 2 higher behind the retaining wall."""
    return g + U_CUT_BACK if z > PLOT + 2 else g


def u_terrain(w, g):
    """Cut pad: the terrace is level at g over the whole cell (ground above
    the vault's ceiling everywhere, connections 9); a 2-high retaining wall
    3 rows behind the plot holds the hillside. Soil to g-4, stone below."""
    gl = g - STOREY
    base = gl - SLAB - TER_DEPTH
    for x in range(-TER_SIDE, PLOT + TER_SIDE):
        for z in range(-TER_FRONT, PLOT + TER_BACK):
            if 0 <= x < PLOT and 0 <= z < PLOT:
                w.fill(x, base, z, x, gl - SLAB - 1, z, 'stone')
                continue
            h = u_ground(g, x, z)
            w.fill(x, base, z, x, g - 5, z, 'stone')
            w.fill(x, g - 4, z, x, h - 2, z, 'dirt')
            w.put(x, h - 1, z, 'grass_block')
    zr = PLOT + 3                                       # retaining wall, slab cap
    for x in range(-TER_SIDE, PLOT + TER_SIDE):
        w.fill(x, g, zr, x, g + U_CUT_BACK - 1, zr, K.BODY)
        w.put(x, g + U_CUT_BACK, zr, K.TRIM_SLAB, half='bottom')
        for z in range(PLOT, zr):
            w.put(x, g - 1, z, 'gravel')
    for x in DOOR_X:
        for z in range(-TER_FRONT, 0):
            w.put(x, g - 1, z, 'dirt_path')


def u_shell(w, g, p, key):
    """Underground storey: the whole 16 x 16 cell, 1-thick perimeter wall in
    rows 0 / 15, floor slab g-8..g-7, ceiling = the 2-thick ground slab
    g-2..g-1. No exterior door: the vault is reached only by the stair.
    Workshop above on the store-house footprint, front door at x 7-8."""
    a, b = p['a'], p['b']
    gl = g - STOREY
    v0, v1 = U_VAULT
    x0, x1 = U_BX
    z0, z1 = U_BZ
    top = g + WALL_UP
    w.fill(v0, gl - SLAB, v0, v1, gl - 1, v1, K.BODY)           # vault floor slab
    w.fill(v0 + 1, gl - 1, v0 + 1, v1 - 1, gl - 1, v1 - 1, CELL_MATS['floor'])
    walls(w, v0, v1, v0, v1, gl, g - SLAB - 1, K.BODY)          # perimeter wall
    K.band(w, v0, v1, v0, v1, gl, CELL_MATS['wall_base'])
    for x in U_LINE_X:                                          # lining beside the cells
        w.fill(x, gl, SQ.CELLWALL_V, x, g - SLAB - 1, v1 - 1, K.BODY)
    w.fill(v0, g - SLAB, v0, v1, g - 1, v1, K.BODY)             # ground slab = vault ceiling
    w.fill(x0 + 1, g - 1, z0 + 1, x1 - 1, g - 1, z1 - 1, 'spruce_planks')
    for x in range(v0, v1 + 1):                                 # apron + seam strips on top
        for z in range(v0, v1 + 1):
            if not (x0 <= x <= x1 and z0 <= z <= z1):
                w.put(x, g - 1, z, K.BASE if z < z0 else 'gravel')
    w.fill(v0 + 1, gl - 1, U_VEST_Z[1], v1 - 1, gl - 1, U_VEST_Z[1], CELL_MATS['floor_line'])
    w.fill(DOOR_X[0], gl - 1, U_VEST_Z[0], DOOR_X[1], gl - 1, U_VEST_Z[1] - 1,
           CELL_MATS['inlay'])
    walls(w, x0, x1, z0, z1, g, top, K.BODY)                    # workshop
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    ridge = K.steep_gable(w, x0, x1, z0, z1, top + 1, 'x', K.BODY, eaves=ROOF_EAVES)
    for x in U_TIE_X:
        for z in range(z0 + 1, z1):
            w.put(x, top + 1, z, 'dark_oak_log', axis='z')
    for x in (x0, x1):                                          # accent A: corner quoins
        for z in (z0, z1):
            for y in range(g + 1, top + 1):
                w.put(x, y, z, a['full'])
    door_with_surround(w, DOOR_X, g, z0, '-z', a['full'])
    wins = [(x, z0, g, 'x') for x in U_SHOP_WIN_X] + \
           [(x, z1, g, 'x') for x in U_SHOP_WIN_X + DOOR_X] + \
           [(x1, z, g, 'z') for z in U_SIDE_WIN_Z]
    if key != 'portal':                                          # portal room: tall gable window
        wins += [(x0, z, g, 'z') for z in U_SIDE_WIN_Z]
    for x, z, f, ax in wins:
        window(w, x, z, f, ax, b['full'])
    return ridge


def u_stair(w, g):
    """Straight stair along z 3: foot tread at x 13 (g-6, entered from x 14
    in the vestibule), climbing -x to x 9 (g-2); the 6th rise is the
    workshop floor at x 8 (landing, just inside the front door)."""
    gl = g - STOREY
    z = U_STAIR_Z
    treads = []
    for j in range(U_STAIR_TREADS):
        x = U_STAIR_X0 - j
        y = gl + j
        for yy in range(gl, y):
            if y - gl <= 2:                               # solid under the low treads only
                w.put(x, yy, z, K.BODY)
        w.put(x, y, z, STAIRS_TRIM, facing='-x')
        for yy in (y + 1, y + 2):                          # 2 clear rows over every tread
            if yy < g:
                w.remove(x, yy, z)
        treads.append((x, y + 1))
    opening = [x for x, s in treads if w.get(x, g - 1, z) is None]
    for x in opening:
        w.put(x, g, z + 1, 'spruce_fence')
    w.put(max(opening) + 1, g, z, 'spruce_fence')
    return dict(treads=treads, opening=opening, landing=(U_STAIR_X0 - U_STAIR_TREADS, g, z))


def u_chain(w, g, furnace):
    """Bank of 4 furnaces over the cell wall -> hopper line in the slab (g-1)
    -> chute down the cell wall -> copper chest A. Drop-off barrel A on the
    line; drop-off barrel B straight over its own chute to copper chest B."""
    gl = g - STOREY
    z = U_BANK_Z
    cu_a = SQ.CU_CHEST_U[0]
    for x in U_BANK_X:
        furnace_column(w, x, z, g, furnace, '-z', '-y' if x == cu_a else '+x')
        w.put(x, g, U_FUEL_Z, 'hopper', facing='-z')        # fuel into the back
        w.put(x, g + 1, U_FUEL_Z, 'barrel')
    w.put(U_DROP_A_X, g, z, 'barrel')
    w.put(U_DROP_A_X, g - 1, z, 'hopper', facing='-x')
    w.put(U_DROP_B_X, g, z, 'barrel')
    w.put(U_DROP_B_X, g - 1, z, 'hopper', facing='-y')
    for cu in SQ.CU_CHEST_U:                               # chutes: slab g-2 and the vault rows
        for y in range(gl + 1, g - 1):
            w.put(cu, y, z, 'hopper', facing='-y')
    sources = [(f'furnace x {x}', (x, g, z)) for x in U_BANK_X] + \
              [('drop-off A', (U_DROP_A_X, g, z)), ('drop-off B', (U_DROP_B_X, g, z))]
    return dict(sources=sources)


def u_lights(w, g):
    gl = g - STOREY
    for x in (3, 7):
        w.put(x, gl + WALL_UP, 2, 'lantern', hanging=True)
    for x in U_TIE_X:
        for z in (8, 12):
            w.put(x, g + WALL_UP, z, 'lantern', hanging=True)


# ================================================================ S: terrain, shell, chain
def s_ground(g, x, z):
    if z <= S_BZ[1] + 2:
        return g
    return g + min(STOREY, 2 * (z - S_BZ[1] - 2))


def s_terrain(w, g):
    base = g - SLAB - TER_DEPTH
    for x in range(-TER_SIDE, S_W + TER_SIDE):
        for z in range(-TER_FRONT, PLOT + TER_BACK):
            if S_BX[0] <= x <= S_BX[1] and S_BZ[0] <= z <= S_BZ[1]:
                w.fill(x, base, z, x, g - SLAB - 1, z, 'dirt')
                continue
            h = s_ground(g, x, z)
            w.fill(x, base, z, x, h - 2, z, 'dirt')
            w.put(x, h - 1, z, 'grass_block')
    for x in range(S_BX[0], S_BX[1] + 1):
        for z in range(0, S_BZ[0]):
            w.put(x, g - 1, z, K.BASE)
    for x in DOOR_X:
        for z in range(-TER_FRONT, 0):
            w.put(x, g - 1, z, 'dirt_path')
    for x in (0, S_W - 1):                                # seam strips
        for z in range(0, PLOT):
            w.put(x, g - 1, z, 'gravel')
    for x in range(-TER_SIDE, S_W + TER_SIDE):            # path along the back, under the bank
        for z in (S_BZ[1] + 1, S_BZ[1] + 2):
            w.put(x, g - 1, z, 'gravel')


def s_shell(w, g, p, key):
    a, b = p['a'], p['b']
    x0, x1 = S_BX
    z0, z1 = S_BZ
    top = g + WALL_UP
    cx = S_CELLWALL_X
    w.fill(x0, g - SLAB, z0, x1, g - 1, z1, K.BODY)
    w.fill(x0 + 1, g - 1, z0 + 1, cx - 1, g - 1, z1 - 1, 'spruce_planks')
    walls(w, x0, x1, z0, z1, g, top, K.BODY)
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    ridge = K.steep_gable(w, x0, x1, z0, z1, top + 1, 'x', K.BODY, eaves=ROOF_EAVES)
    w.fill(cx + 1, g + S_CEIL, z0 + 1, x1 - 1, g + S_CEIL + 1, z1 - 1, K.BODY)
    for x in S_TIE_X:
        for z in range(z0 + 1, z1):
            w.put(x, top + 1, z, 'dark_oak_log', axis='z')
    for x in (x0, x1):                                    # accent A: corner quoins g+1 .. g+3
        for z in (z0, z1):
            for y in range(g + 1, top + 1):
                w.put(x, y, z, a['full'])
    door_with_surround(w, DOOR_X, g, z0, '-z', a['full'])
    wins = [(x, z0, g, 'x') for x in S_SHOP_WIN_X] + [(x, z1, g, 'x') for x in S_BACK_WIN_X]
    if key != 'portal':
        wins += [(x0, z, g, 'z') for z in S_SIDE_WIN_Z]
    for x, z, f, ax in wins:
        window(w, x, z, f, ax, b['full'])
    return ridge


def s_chain(w, g, furnace):
    """Bank of 4 furnaces at g+1 against the cell wall: input barrel g+3 ->
    hopper g+2 -> furnace g+1 -> output hopper at g; the output line runs +z
    to z 11, whose hopper points +x through the wall into copper chest A.
    Fuel: barrel g+3 + feed hopper g+2 beside the bank -> fuel line in the
    wall (g+2) -> side hoppers in the wall (g+1) into the furnace backs.
    Drop-off A: barrel at g+1 on a hopper into the line. Drop-off B: barrel
    at g+1 on a hopper pointing +x into copper chest B."""
    x, cx = S_BANK_X, S_CELLWALL_X
    za = S_FLIP - SQ.CU_CHEST_U[0]                        # 11: copper chest A
    zb = S_FLIP - SQ.CU_CHEST_U[1]                        # 6: copper chest B
    for z in S_BANK_Z:
        w.put(x, g + 1, z, furnace, facing='-x', lit=True)
        w.put(x, g + 2, z, 'hopper', facing='-y')
        w.put(x, g + 3, z, 'barrel')
        w.put(x, g, z, 'hopper', facing='+x' if z == za else '+z')
        w.put(cx, g + 1, z, 'hopper', facing='-x')          # fuel: into the furnace back
    for z in range(S_FUEL_FEED_Z, max(S_BANK_Z) + 1):       # fuel line in the wall
        w.put(cx, g + 2, z, 'hopper', facing='-y' if z == max(S_BANK_Z) else '+z')
    w.put(x, g + 3, S_FUEL_FEED_Z, 'barrel')
    w.put(x, g + 2, S_FUEL_FEED_Z, 'hopper', facing='+x')
    w.put(x, g + 1, S_DROP_A_Z, 'barrel')
    w.put(x, g, S_DROP_A_Z, 'hopper', facing='-z')
    w.put(x, g + 1, zb, 'barrel')
    w.put(x, g, zb, 'hopper', facing='+x')
    for z in (S_DROP_A_Z, zb):                              # item frame over each drop-off
        w.put(x, g + 2, z, 'item_frame', open=True, facing='+x')
    sources = [(f'furnace z {z}', (x, g + 1, z)) for z in S_BANK_Z] + \
              [('drop-off A', (x, g + 1, S_DROP_A_Z)), ('drop-off B', (x, g + 1, zb))]
    return dict(sources=sources, fuel=(x, g + 3, S_FUEL_FEED_Z))


def s_lights(w, g):
    for x in S_TIE_X:
        for z in (6, 11):
            w.put(x, g + WALL_UP, z, 'lantern', hanging=True)


# ================================================================ workshops (fittings + exterior)
def portal_room(w, g, kind, ridge):
    """Nether portal (4 x 5 obsidian frame, bottom row in the floor slab),
    blackstone thresholds, netherite corner; outside: a tall gable window with
    a blackstone surround and crying-obsidian keystone, blackstone quoins."""
    if kind == 'U':
        px, pz, wall_x, rx = (2, 5), 10, U_BX[0], 13
        smith = [(rx, 8, 'smithing_table'), (rx, 9, 'crafting_table'), (rx, 10, 'barrel')]
        stand, bench = (2, 13), [(10, 14), (11, 14)]
        gz = (9, 10)
        bx, bz = U_BX, U_BZ
    else:
        px, pz, wall_x, rx = (4, 7), 10, S_BX[0], 2
        smith = [(rx, 4, 'smithing_table'), (rx, 5, 'crafting_table'), (rx, 6, 'barrel')]
        stand, bench = (13, 13), [(14, 14), (15, 14)]
        gz = (8, 9)
        bx, bz = S_BX, S_BZ
    for x in range(px[0], px[1] + 1):
        for y in range(g - 1, g + CLEAR):
            edge = x in px or y in (g - 1, g + CLEAR - 1)
            w.put(x, y, pz, 'obsidian' if edge else 'nether_portal', axis='x')
    for x in range(px[0], px[1] + 1):
        for z in (pz - 1, pz + 1):
            w.put(x, g - 1, z, 'polished_blackstone_bricks')
    for x, z, n in smith:
        w.put(x, g, z, n)
    w.put(smith[-1][0], g + 1, smith[-1][1], 'barrel')
    w.put(stand[0], g, stand[1], 'armor_stand', facing='-z' if kind == 'S' else '+x')
    for x, z in bench:
        w.put(x, g, z, 'polished_blackstone_stairs', facing='+z')
    # tall gable window in the left wall, blackstone surround, crying obsidian keystone
    for z in gz:
        for y in range(g + 1, g + GABLE_WIN_H + 1):
            w.put(wall_x, y, z, K.GLASS, axis='z')
    for z in (gz[0] - 1, gz[1] + 1):
        for y in range(g + 1, g + GABLE_WIN_H + 1):
            w.put(wall_x, y, z, 'polished_blackstone_bricks')
    for z in range(gz[0] - 1, gz[1] + 2):
        w.put(wall_x, g, z, 'polished_blackstone_bricks')
        w.put(wall_x, g + GABLE_WIN_H + 1, z, 'polished_blackstone_bricks')
    w.put(wall_x, g + GABLE_WIN_H + 2, gz[0], 'crying_obsidian')
    w.put(wall_x, g + GABLE_WIN_H + 2, gz[1], 'crying_obsidian')
    for x in bx:                                          # blackstone quoins on the workshop storey
        for z in bz:
            for y in range(g, g + WALL_UP + 1):
                w.put(x, y, z, 'polished_blackstone_bricks' if (y - g) % 2 == 0 else
                      'blackstone')
    return dict(portal=((px[0] + px[1]) / 2 + .5, g + 1.5, pz + .5),
                frame=(px[0] + .5, g + 2.5, pz + .5),
                threshold=(px[0] + 1.5, g, pz - .5),
                smith=(smith[0][0] + .5, g + 1, smith[0][1] + .5),
                craft=(smith[1][0] + .5, g + 1, smith[1][1] + .5),
                barrels=(smith[2][0] + .5, g + 2, smith[2][1] + .5),
                stand=(stand[0] + .5, g + 1.2, stand[1] + .5),
                bench=(bench[0][0] + 1, g + .5, bench[0][1] + .5),
                gable=(wall_x, g + 4.5, gz[0] + 1.0),
                keystone=(wall_x, g + GABLE_WIN_H + 2.5, gz[0] + 1.0))


def stonemason(w, g, kind, ridge):
    """Two stonecutters, a crafting table and stock barrels inside; outside:
    a stone-yard lean-to on the front apron with a third stonecutter and
    block piles."""
    if kind == 'U':
        rx, zs = 13, (8, 9, 10, 11)
        bench, stock = [(5, 10), (6, 10)], [(2, 13), (3, 13)]
        ay, x0 = g, LEANTO_X[0]
    else:
        rx, zs = 2, (5, 6, 7, 8)
        bench, stock = [(8, 9), (9, 9)], [(2, 13), (3, 13)]
        ay, x0 = g, LEANTO_X[0]
    w.put(rx, g, zs[0], 'stonecutter', axis='z')
    w.put(rx, g, zs[1], 'crafting_table')
    w.put(rx, g, zs[2], 'stonecutter', axis='z')
    w.put(rx, g, zs[3], 'barrel')
    w.put(rx, g + 1, zs[3], 'barrel')
    for x, z in bench:
        w.put(x, g, z, K.TRIM_SLAB, half='top')
    for x, z in stock:
        w.put(x, g, z, 'barrel')
    # stone-yard lean-to on the apron (z 0..1), against the front wall
    x1 = LEANTO_X[1]
    for x in (x0, x1):
        for y in range(ay, ay + 3):
            w.put(x, y, 0, K.TRIM_WALL)
    for x in range(x0 - 0, x1 + 1):
        for z in (0, 1):
            w.put(x, ay + 3, z, K.TRIM_SLAB, half='bottom')
    w.put(x0 + 1, ay, 1, 'stonecutter', axis='x')
    for x, z, n, h in ((x1 - 1, 1, 'cobblestone', 2), (x1, 1, 'cobblestone', 1),
                       (x1 - 1, 0, 'stone', 1), (x0 + 1, 0, 'cobbled_deepslate', 2),
                       (x0 + 2, 0, 'andesite', 1)):
        for y in range(ay, ay + h):
            w.put(x, y, z, n)
    return dict(cutter=(rx + .5, g + .8, zs[0] + .5), craft=(rx + .5, g + 1, zs[1] + .5),
                cutter2=(rx + .5, g + .8, zs[2] + .5), stock_r=(rx + .5, g + 2, zs[3] + .5),
                bench=(bench[0][0] + 1, g + 1, bench[0][1] + .5),
                stock=(stock[0][0] + 1, g + 1, stock[0][1] + .5),
                leanto=(x0 + 2, ay + 3.5, 0.5), yard_cutter=(x0 + 1.5, ay + .8, 1.5),
                piles=(x1 - .5, ay + 1.5, 1.0))


def blacksmith(w, g, kind, ridge):
    """Anvil, smithing table, grindstone, crafting table, quench cauldron,
    armour stand; a smoke hood over the blast furnaces and a 2 x 2 chimney
    stack through the roof."""
    if kind == 'U':
        rx, zs = 13, (8, 9, 10, 11)
        cauldron, stand, barrel = (4, 9), (2, 13), (3, 13)
        hood = [(x, U_BANK_Z - 1) for x in range(U_BANK_X[0], U_DROP_A_X + 1)]
        hood_solid = [(x, z) for x in range(U_BANK_X[0], U_DROP_A_X + 1)
                      for z in (U_BANK_Z, U_FUEL_Z)]
        stack = [(x, z) for x in (2, 3) for z in (U_BANK_Z, U_FUEL_Z)]
        hood_f = '+z'
    else:
        rx, zs = 2, (5, 6, 7, 8)
        cauldron, stand, barrel = (9, 9), (13, 13), (14, 13)
        hood = [(S_BANK_X - 1, z) for z in range(S_FUEL_FEED_Z, S_DROP_A_Z + 1)]
        hood_solid = []                                     # the input barrels fill g+3
        stack = [(x, z) for x in (S_BANK_X - 1, S_BANK_X) for z in (9, 10)]
        hood_f = '+x'
    w.put(rx, g, zs[0], 'anvil', axis='z')
    w.put(rx, g, zs[1], 'smithing_table')
    w.put(rx, g, zs[2], 'grindstone', axis='z')
    w.put(rx, g, zs[3], 'crafting_table')
    w.put(*(cauldron[0], g, cauldron[1]), 'cauldron', level=3, fill='water')
    w.put(stand[0], g, stand[1], 'armor_stand', facing='+x' if kind == 'U' else '-z')
    w.put(barrel[0], g, barrel[1], 'barrel')
    hy = g + WALL_UP
    for x, z in hood:
        w.put(x, hy, z, STAIRS_TRIM, facing=hood_f, half='top')
    for x, z in hood_solid:
        w.put(x, hy, z, K.BASE)
    for x, z in stack:                                     # chimney: from the hood to above the ridge
        for y in range(hy + 1, ridge + CHIMNEY + 1):
            w.put(x, y, z, K.BASE)
    for x, z in stack:
        w.put(x, ridge + CHIMNEY + 1, z, K.TRIM_WALL)
    sx = sum(x for x, _ in stack) / 4 + .5
    sz = sum(z for _, z in stack) / 4 + .5
    return dict(anvil=(rx + .5, g + .9, zs[0] + .5), smith=(rx + .5, g + 1, zs[1] + .5),
                grind=(rx + .5, g + .9, zs[2] + .5), craft=(rx + .5, g + 1, zs[3] + .5),
                quench=(cauldron[0] + .5, g + .9, cauldron[1] + .5),
                stand=(stand[0] + .5, g + 1.2, stand[1] + .5),
                hood=(hood[2][0] + .5, hy + .5, hood[2][1] + .5),
                chimney=(sx, ridge + CHIMNEY, sz))


# ================================================================ variants
VARIANTS = {
    'portal': dict(
        title='Portal room', vault='nether vault (store house 7)', colourway='dark',
        furnace='furnace', room=portal_room, button='polished_blackstone_button',
        bank='4 furnaces -> cell A (7.1 + 7.2): 2 netherrack > nether brick (7.1.2), '
             'nether quartz ore > quartz (7.2.1), basalt > smooth basalt (7.1.3)',
        drop_a='nether loot by the portal (netherrack, blackstone, quartz, glowstone, soul sand)',
        drop_b='mob drops and end loot that belong in 7.3 / 7.4'),
    'stone': dict(
        title='Stonemason', vault='stone vault (store house 2)', colourway='light',
        furnace='furnace', room=stonemason, button='stone_button',
        bank='4 furnaces -> cell A (2.1 + 2.2): 2 cobble > stone (2.1.2), stone > smooth '
             'stone (2.1.2), cobbled deepslate > deepslate (2.2.2)',
        drop_a='stone bricks from the stonecutters, cobble, deepslate, tuff',
        drop_b='granite, diorite, andesite (2.3 / 2.4)'),
    'ore': dict(
        title='Blacksmith', vault='ore vault (store house 1)', colourway='dark',
        furnace='blast_furnace', room=blacksmith, button='stone_button',
        bank='4 blast furnaces -> cell A (1.1 + 1.2): raw iron > iron (1.1.2), raw gold > '
             'gold (1.1.4), raw copper > copper (1.2.3), ancient debris > netherite scrap (1.1.1)',
        drop_a='gems and metal blocks (diamonds, emeralds, lapis, copper blocks)',
        drop_b='redstone, hoppers, spare raw ore and gold (1.3 / 1.4)'),
}


def build(key, kind, g):
    """Build one design: key in VARIANTS, kind 'U' or 'S'. Returns (world, info)."""
    v = VARIANTS[key]
    p = K.PALETTES[v['colourway']]
    n = ISLE_OF[key]
    w = World()
    F = CellFrame(kind)
    if kind == 'U':
        gl = g - STOREY
        u_terrain(w, g)
        ridge = u_shell(w, g, p, key)
        cells = golem_cells(w, F, n, gl, v['button'], frame_over_copper=True)
        st = u_stair(w, g)
        chain = u_chain(w, g, v['furnace'])
        u_lights(w, g)
        cell_y = gl
    else:
        s_terrain(w, g)
        ridge = s_shell(w, g, p, key)
        cells = golem_cells(w, F, n, g, v['button'], frame_over_copper=False)
        st = None
        chain = s_chain(w, g, v['furnace'])
        s_lights(w, g)
        cell_y = g
    room = v['room'](w, g, kind, ridge)
    K.weather(w)
    return w, dict(key=key, kind=kind, g=g, cell_y=cell_y, ridge=ridge, cells=cells, stair=st,
                   chain=chain, room=room, palette=p, variant=v, isle=n,
                   accent=ACCENT_BLOCKS[n - 1])


# ================================================================ checks
DIRV = {'-y': (0, -1, 0), 'down': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0),
        '+z': (0, 0, 1), '-z': (0, 0, -1)}


def follow(w, start):
    """From a hopper, follow the item path to the first block that is not a
    hopper. Returns (hops, block, pos)."""
    pos, hops = start, 0
    for _ in range(40):
        b = w.get(*pos)
        if b is None or b.name != 'hopper':
            return hops, b, pos
        d = DIRV[b.get('facing', '-y')]
        pos = (pos[0] + d[0], pos[1] + d[1], pos[2] + d[2])
        hops += 1
    return hops, None, pos


def check(w, info):
    """Hopper chains, cell contents, golem isolation, doors and (U) stair
    headroom. Returns (lines, bad)."""
    lines, bad = [], []
    g, kind = info['g'], info['kind']
    cells = info['cells']
    cu = {c['name']: c['copper'] for c in cells}
    for name, s in info['chain']['sources']:
        target = 'B' if name.endswith('B') else 'A'
        hops, b, pos = follow(w, (s[0], s[1] - 1, s[2]))
        ok = b is not None and b.name == 'copper_chest' and pos == cu[target]
        extra = ''
        if name.startswith('furnace'):
            fb = w.get(*s)
            inp, top = w.get(s[0], s[1] + 1, s[2]), w.get(s[0], s[1] + 2, s[2])
            ok_in = fb is not None and fb.name in ('furnace', 'blast_furnace') and \
                inp is not None and inp.name == 'hopper' and inp.get('facing') == '-y' and \
                top is not None and top.name == 'barrel'
            back = {'-z': (0, 0, 1), '-x': (1, 0, 0)}[fb.get('facing')]
            fp = (s[0] + back[0], s[1], s[2] + back[2])
            fh = w.get(*fp)
            want = {(0, 0, 1): '-z', (1, 0, 0): '-x'}[back]
            ok_fuel = fh is not None and fh.name == 'hopper' and fh.get('facing') == want
            if kind == 'U':
                above = w.get(fp[0], fp[1] + 1, fp[2])
                ok_fuel = ok_fuel and above is not None and above.name == 'barrel'
            else:                                           # fed by the fuel line above it
                line = w.get(fp[0], fp[1] + 1, fp[2])
                ok_fuel = ok_fuel and line is not None and line.name == 'hopper'
            extra = f', input {"OK" if ok_in else "FAIL"}, fuel {"OK" if ok_fuel else "FAIL"}'
            ok = ok and ok_in and ok_fuel
        lines.append(f'  {name}: {hops} hoppers to copper chest {target} '
                     f'{"OK" if ok else "FAIL"}{extra}')
        if not ok:
            bad.append(name)
    # cells: chests, copper chest, golem, iron door + 2 buttons
    for c in cells:
        x, y, z = c['door']
        d = w.get(x, y, z)
        bo, bi = w.get(*c['b_out']), w.get(*c['b_in'])
        n_t = sum(1 for s in c['slots'])
        ok = d is not None and d.name == 'iron_door' and bo is not None and 'button' in bo.name \
            and bi is not None and 'button' in bi.name and n_t == c['targets']
        lines.append(f'  cell {c["name"]} ({c["codes"]}): {n_t} double chests, 1 copper chest, '
                     f'1 golem, iron door + 2 buttons {"OK" if ok else "FAIL"}')
        if not ok:
            bad.append(f'cell {c["name"]}')
    # golem isolation: no plain or copper chest outside the cells' walls / cell wall
    cell_y = info['cell_y']
    cell_cells = set()
    for c in cells:
        F = c['F']
        for u in range(SQ.IN_U0, SQ.IN_U1 + 1):
            for v in range(SQ.CELLWALL_V, SQ.CELL_V1 + 1):
                cell_cells.add(F.xz(u, v))
    def inside(p):
        return (p[0], p[2]) in cell_cells and cell_y <= p[1] < cell_y + CLEAR
    stray = [(p, b.name) for p, b in w.items() if b.name in ('chest', 'copper_chest')
             and not inside(p)]
    in_cells = [p for p, b in w.items() if b.name in ('chest', 'copper_chest') and inside(p)]
    rows = max(p[1] for p in in_cells) - cell_y
    ok = not stray and rows < GOLEM_RANGE_UP
    lines.append(f'  golem isolation: plain/copper chests outside the cells: {len(stray)}; '
                 f'cell chests on rows +0..+{rows}  {"OK" if ok else "FAIL " + str(stray[:3])}')
    if not ok:
        bad.append('isolation')
    if info['stair']:
        hb = []
        for x, s in info['stair']['treads']:
            for y in (s, s + 1):
                if w.get(x, y, U_STAIR_Z) is not None:
                    hb.append((x, y))
        lines.append(f'  stair: treads {info["stair"]["treads"]}, headroom '
                     f'{"OK" if not hb else "BLOCKED " + str(hb)}')
        if hb:
            bad.append('stair')
    if kind == 'U':                                         # sealed 16 x 16 section
        gl = g - STOREY
        v0, v1 = U_VAULT
        gaps = [(x, y, z) for y in range(gl - SLAB, g - 1) for x in range(v0, v1 + 1)
                for z in range(v0, v1 + 1)
                if (x in U_VAULT or z in U_VAULT or y < gl) and
                (w.get(x, y, z) is None or not w.get(x, y, z).name.startswith(
                    ('stone', 'cobble', 'mossy', 'cracked', 'polished', 'deepslate',
                     'smooth', 'chiseled', 'andesite', 'tuff', 'calcite')))]
        lines.append(f'  perimeter wall + floor slab (16 x 16, g-8 .. g-2): '
                     f'{"sealed OK" if not gaps else "GAPS " + str(gaps[:4])}')
        if gaps:
            bad.append('perimeter')
    n_h = sum(1 for _, b in w.items() if b.name == 'hopper')
    lines.append(f'  hoppers: {n_h}')
    info['hoppers'] = n_h
    return lines, bad
