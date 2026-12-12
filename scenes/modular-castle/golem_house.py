"""Golem house: the storage-quarter store house rebuilt so the copper golems
are locked in behind iron doors and fed by hoppers. Two variants (proposals):

    U  Underground: a drop room (the player's room / workshop) at ground g,
       the golem cells in a cellar cut into the hill at g-6. Each cell's copper
       input chest is fed by a hopper column that comes down through the
       2-thick floor from a deposit barrel in the drop room.
    S  Same level: a front room (drop room) and the golem cells behind it on
       one storey. A deposit barrel set in the dividing wall feeds a hopper in
       the wall, which pushes into the cell's copper input chest.

Both keep the old layout sheet (vault_plan.py: 8 isles, every slot code),
one 16x16 plot per material group, 2 golem cells per house (8 double chests,
1 copper input chest, 1 golem each), the isle accent lintel over the door, and
the RULE that nothing solid sits directly on a chest. See GOLEM_VARIANTS.md.

    python -m blockrender scenes/modular-castle/golem_house.py

Writes out/golem_<variant>_<view>.png:
    U_house_cut      house 1, exploded: drop room lifted off the cellar
    U_section        section through house 1 at cell A's hopper column
    U_quarter        the quarter, cut through the cellars of houses 1 and 5
    S_house_cut      house 1 from the back, roof off, cut open
    S_section        section through house 1 at cell A's wall hopper
    S_quarter        the quarter, house 1 with its roof off

Coordinates: one house is built in its canonical frame (u = x across its
front, left -> right; v = z from the lane inward; front wall faces -z) and
turned onto its plot by storage_quarter.place().
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from vault_plan import ISLES                          # noqa: E402
from vault_palettes import OPTIONS, ACCENT_BLOCKS     # noqa: E402
from furnace_bank import furnace_bank, drop           # noqa: E402
import storage_quarter as SQ                          # noqa: E402  (quarter layout, place())
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402

# ---------------------------------------------------------------- grid / storey
MOD = 16                 # USER: modules sit on 16x16 plots
SLAB = 2                 # USER: every floor is 2 blocks thick
CLEAR = 4                # CATALOG: 4 clear rows per storey (6-row storey)
STOREY = SLAB + CLEAR    # CATALOG: 6
G = 2                    # scene placement: ground walking level g
CELLAR = G - STOREY      # U: cellar walking level g-6 (aligned with the sibling "workshops
#                          over material vaults": vault at g-6 under a workshop at g)
ROOF_MAT = 'deepslate_tile_stairs'   # CATALOG: deepslate tiles on every roof
OPT = 'B'                # stone option drawn (vault_palettes.py); B = deep vault, as the quarter

# ---------------------------------------------------------------- house shell (as the quarter)
HOUSE_U0, HOUSE_U1 = 1, 14   # ESTIMATE (quarter): 14 wide, 2-wide seam paths between houses
FRONT_V, BACK_V = 2, 15      # ESTIMATE (quarter): 2 yard rows to the lane, back wall on the edge
DOOR_U = (7, 8)          # CATALOG: 2-wide door at local 7-8
WINDOW_U = (4, 11)       # ESTIMATE (quarter): 2-high windows either side of the door
LINTEL_U = (6, 9)        # ESTIMATE (quarter): accent lintel over the door
GABLE_MARK_UP = 7        # ESTIMATE (quarter): accent band in both gables at g+7
EAVES = 1                # ESTIMATE (quarter): roof overhang at the sides and front

# ---------------------------------------------------------------- golem cells (both variants)
CELL_U0 = (2, 9)         # ESTIMATE (quarter): left chest column of cell A / B
CELL_W = 5               # ESTIMATE (quarter): chest 1 + aisle 3 + chest 1
SLOT_LEN = 2             # one slot = one double chest, 2 wide
BAND_UP = 2              # ESTIMATE: frame band (item frames) at floor + 2; the row between it
#                          and the chest (floor + 1) is AIR: nothing solid on a chest (RULE)
CORNICE_UP = 3           # ESTIMATE: trim course at floor + 3
BUTTON = 'polished_blackstone_button'   # RESEARCH: copper golems press COPPER buttons at
#                          random, so the door buttons are blackstone (golems leave them alone)
STAIR_BARREL_ROWS = 2    # ESTIMATE: free wall of the old stair bays 2.4 / 3.4: floor barrels

# ---------------------------------------------------------------- variant U (underground)
U_CU_U = (5, 10)         # ESTIMATE (quarter): copper input chests in the cellar cell wall (v 5)
U_CELL_WALL_V = 5        # ESTIMATE (quarter): cell wall; corridor v 3..4 in front of it
U_CELL_V0 = 6            # ESTIMATE (quarter): cells v 6..14: 2 bays of 4 + 1 frame pilaster
U_IRON_DOOR_U = (3, 12)  # ESTIMATE (quarter cell doors, now iron)
U_STAIR_U0 = 5           # ESTIMATE: player stair, 1 wide along the front wall (v 3), 5 treads
U_STAIR_V = 3            #   from g-2 down to g-6, descending +u from u 5 to u 9
U_BARREL_U = (2, 13)     # ESTIMATE: manual-overflow barrel walls in the drop room ...
U_BARREL_V = (6, 14)     # ... along both side walls, v 6..14, 2 high (golems ignore barrels)
U_FORGE_U = 6            # ESTIMATE (quarter loft forge, moved down): furnaces at u 6, v 6..13,
U_FORGE_V0 = 6           #   facing +u; fuel row u 5; blast output -> front -> cell A's column
U_GROUPS = (('blast_furnace', 4, '-'), ('furnace', 4, '+'))   # ESTIMATE (brief)

# ---------------------------------------------------------------- variant S (same level)
S_DIV_V = 6              # ESTIMATE: dividing wall; front room v 3..5 (3 deep)
S_CELL_V0 = 7            # ESTIMATE: cells v 7..14, 8 deep: 2 bays of 4, NO pilaster (the
#                          front room needs the row); a floor line marks the bay boundary
S_CU_U = (4, 11)         # ESTIMATE: copper input chest at the aisle head, just behind the wall
S_IRON_DOOR_U = (5, 10)  # ESTIMATE: iron door into each cell, next to its copper chest
S_LADDER = (13, 5)       # ESTIMATE: ladder (u, v) up to the barrel loft, front-room corner
S_LOFT_BARREL_U = (3, 12)    # ESTIMATE (quarter fix): barrel loft, 2 walls, v 6..13, 2 high
S_LOFT_BARREL_V = (6, 13)
S_BLAST_U = (5, 2)       # ESTIMATE: 4 blast furnaces u 5..2 (row runs -u) at v 4, left of the
S_FURN_U = (10, 13)      #   door; 4 furnaces u 10..13 right of it; fuel rows v 3 behind them;
S_BANK_V = 4             #   furnaces at g+1 on their output hoppers (g); input line g+3 (no
#                          input barrel: the 4-row room has no 5th row; fill the first hopper)

# ---------------------------------------------------------------- render
STYLE = Style(label_size=24, glow=0.35)
CUT_SCALE = 62           # px per block, house views
SECTION_SCALE = 52       # px per block, sections
QUARTER_SCALE = 22       # px per block, quarter views
EXPLODE = 19             # U house view: the drop room is lifted this many rows off the cellar
OUT = 'out/golem'

# ---------------------------------------------------------------- derived (do not edit)
IN_U0, IN_U1 = HOUSE_U0 + 1, HOUSE_U1 - 1                 # 2..13
CEIL = G + CLEAR                                          # ceiling slab g+4, g+5
WALL_TOP = CEIL + 1
ISLE = {I['n']: I for I in ISLES}
BAY_LEN = 4                                               # 2 slots x 2
assert CELL_U0[1] == CELL_U0[0] + CELL_W + 2              # 2-thick partition u 7..8


def cell_u(c):
    return CELL_U0[c], CELL_U0[c] + CELL_W - 1


def bay_v0(variant, b):
    k = (b - 1) % 2
    if variant == 'U':
        return U_CELL_V0 + k * (BAY_LEN + 1)
    return S_CELL_V0 + k * BAY_LEN


def slot_cells(variant, slot):
    """(u of the chest column, [v, v+1]) of a slot; L = left wall walking in,
    sec 1/2 nearer the cell door (SHEET)."""
    b = int(slot['code'].split('.')[1])
    u0, u1 = cell_u((b - 1) // 2)
    u = u0 if slot['side'] == 'L' else u1
    v0 = bay_v0(variant, b) + (0 if slot['sec'] in (1, 2) else SLOT_LEN)
    return u, [v0, v0 + 1]


# ---------------------------------------------------------------- shared pieces
def walls(w, P, y0, y1, v0=FRONT_V, v1=BACK_V, base=None):
    for y in range(y0, y1 + 1):
        mat = P['wall_base'] if y == base else P['wall']
        w.fill(HOUSE_U0, y, v0, HOUSE_U1, y, v0, mat)
        w.fill(HOUSE_U0, y, v1, HOUSE_U1, y, v1, mat)
        w.fill(HOUSE_U0, y, v0, HOUSE_U0, y, v1, mat)
        w.fill(HOUSE_U1, y, v0, HOUSE_U1, y, v1, mat)


def front_and_roof(w, P, n, info):
    """Ground storey front (door, windows, accent lintel, torches) and the
    pitched deepslate-tile roof with the accent band in both gables (quarter)."""
    acc = ACCENT_BLOCKS[n - 1]
    v0, v1 = FRONT_V, BACK_V
    for u in (HOUSE_U0, HOUSE_U1):
        for v in (v0, v1):
            w.fill(u, G + 1, v, u, WALL_TOP, v, P['trim'])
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
    half = (HOUSE_U1 - HOUSE_U0 + 1 + 2 * EAVES) // 2
    for k in range(half):
        y = WALL_TOP + k
        for u, f in ((HOUSE_U0 - EAVES + k, '+x'), (HOUSE_U1 + EAVES - k, '-x')):
            w.fill(u, y, v0 - EAVES, u, y, v1, ROOF_MAT, facing=f)
            if HOUSE_U0 <= u <= HOUSE_U1 and k >= 2:
                for v in (v0, v1):
                    w.fill(u, WALL_TOP + 1, v, u, y - 1, v, P['wall'])
    for v in (v0, v1):
        for u in range(LINTEL_U[0], LINTEL_U[1] + 1):
            w.put(u, G + GABLE_MARK_UP, v, acc, facing='-z' if v == v0 else '+z', half='top')


def golem_cells(w, P, n, variant, y, v0, v1, info):
    """The 2 golem cells of house n between rows v0..v1 at walking level y:
    chest columns (1 double chest per slot, AIR above it), frame band with the
    item frames at y+2, cornice y+3, the 2-thick partition, the golem."""
    w.fill(DOOR_U[0], y, v0, DOOR_U[1], y + CLEAR - 1, v1, P['wall'])
    w.fill(DOOR_U[0], y, v0, DOOR_U[1], y, v1, P['wall_base'])
    for c in range(2):
        u0, u1 = cell_u(c)
        bays = [b for b in ISLE[n]['bays'] if (b['n'] - 1) // 2 == c]
        filled = set()
        for u in (u0, u1):
            for v in range(v0, v1 + 1):
                pil = variant == 'U' and v == v0 + BAY_LEN
                if pil:
                    w.fill(u, y, v, u, y + BAND_UP, v, P['frame'])     # bay pilaster (U)
                else:
                    w.put(u, y + BAND_UP, v, P['frame'])
                w.put(u, y + CORNICE_UP, v, P['trim'])
        bl = bay_v0(variant, bays[-1]['n']) - (1 if variant == 'U' else 0)
        w.fill(u0 + 1, y - 1, bl, u1 - 1, y - 1, bl, P['floor_line'])
        for v in (v0 + 2, v1 - 2):
            w.put(u0 + 2, y + CORNICE_UP, v, 'lantern', hanging=True)
        for bay in bays:
            for s in bay['slots']:
                u, vs = slot_cells(variant, s)
                for v in vs:
                    w.put(u, y, v, 'chest', facing='+x' if u == u0 else '-x')
                    filled.add((u, v))
                info['chests'] += 1
                info['slots'] += 1
                if s['frame'] != '—':
                    fu = u + 1 if u == u0 else u - 1
                    w.put(fu, y + BAND_UP, vs[0], 'item_frame', open=True,
                          facing='-x' if u == u0 else '+x')
                    info['frames'] += 1
            if len(bay['slots']) < 4:                                  # old stair bays 2.4 / 3.4
                for u in (u0, u1):
                    for v in range(bay_v0(variant, bay['n']), bay_v0(variant, bay['n']) + BAY_LEN):
                        if (u, v) not in filled:
                            w.fill(u, y, v, u, y + STAIR_BARREL_ROWS - 1, v, 'barrel')
                            info['barrels'] += STAIR_BARREL_ROWS
        gv = v0 + 4 if variant == 'U' else v0 + 3
        w.put(u0 + 2, y, gv, 'copper_golem', facing='-z')
        info['golems'] += 1
        info['cells'].append(dict(c=c, name='AB'[c], u0=u0, u1=u1, golem=(u0 + 2, y, gv),
                                  codes=f"{n}.{bays[0]['n']} + {n}.{bays[-1]['n']}",
                                  targets=sum(len(b['slots']) for b in bays)))


def iron_door(w, u, y, v, inside, info, hinge='left'):
    """Iron door in the wall row v (opens only by button), a blackstone button
    beside it on the outside and one over it on the inside (golem side)."""
    out = '-z' if inside == '+z' else '+z'
    w.clear(u, y, v, u, y + 1, v)
    w.door(u, y, v, 'iron_door', facing=out, hinge=hinge)
    bu = u + 1 if hinge == 'left' else u - 1
    dv = -1 if inside == '+z' else 1
    w.put(bu, y + 1, v + dv, BUTTON, facing=inside)                 # outside, beside the door
    w.put(u, y + 2, v - dv, BUTTON, facing=out)                    # inside, over the door
    info['iron_doors'] += 1
    info['buttons'] += 2
    return dict(door=(u, y, v), button=(bu, y + 1, v + dv), inner=(u, y + 2, v - dv))


def new_info():
    return dict(chests=0, barrels=0, frames=0, slots=0, copper=0, golems=0, hoppers=0,
                iron_doors=0, buttons=0, deposits=0, cells=[], gates=set(), path=[])


# ---------------------------------------------------------------- variant U
def house_U(n, opt=OPT):
    P = OPTIONS[opt]
    w = World()
    info = new_info()
    C = CELLAR
    # cellar: floor slab (C-2, C-1), walls C-2 .. g-1, ceiling = the drop room's floor slab
    walls(w, P, C - 2, G - 1, base=C)
    w.fill(IN_U0, C - 2, FRONT_V + 1, IN_U1, C - 2, BACK_V - 1, P['slab'])
    w.fill(IN_U0, C - 1, FRONT_V + 1, IN_U1, C - 1, BACK_V - 1, P['floor'])
    w.fill(IN_U0, G - 2, FRONT_V + 1, IN_U1, G - 2, BACK_V - 1, P['slab'])
    w.fill(IN_U0, G - 1, FRONT_V + 1, IN_U1, G - 1, BACK_V - 1, P['floor'])
    cw = U_CELL_WALL_V
    for y in range(C, G - 2):                                   # cell wall, cellar
        w.fill(IN_U0, y, cw, IN_U1, y, cw, P['wall_base'] if y == C else P['wall'])
    w.fill(IN_U0, C - 1, cw - 1, IN_U1, C - 1, cw - 1, P['floor_line'])
    golem_cells(w, P, n, 'U', C, U_CELL_V0, BACK_V - 1, info)
    for c, cu in enumerate(U_CU_U):
        # copper input chest in the cell wall (opens to the corridor and the cell); hopper
        # column straight up through the cell wall and the 2-thick floor to the deposit barrel
        w.put(cu, C, cw, 'copper_chest', facing='-z')
        col = drop(w, (cu, G - 1, cw), C)                       # g-1 .. C+1, all pointing down
        w.put(cu, G, cw, 'barrel')                              # deposit barrel, drop room
        w.put(cu, G, cw - 1, 'item_frame', open=True, facing='+z')    # label: what goes in
        info['cells'][c].update(cu=(cu, C, cw), col=col, deposit=(cu, G, cw))
        info['copper'] += 1
        info['hoppers'] += len(col)
        info['deposits'] += 1
        info['barrels'] += 1
        u = U_IRON_DOOR_U[c]
        info['cells'][c]['door'] = iron_door(w, u, C, cw, '+z', info,
                                             hinge='left' if c == 0 else 'right')
    for u in (IN_U0, IN_U1):
        w.put(u, C + CORNICE_UP, FRONT_V + 2, 'lantern', hanging=True)
    # player stair: 1 wide along the front wall, 5 treads g-2 .. g-6, through the floor slab
    treads = []
    for i in range(5):
        p = (U_STAIR_U0 + i, G - 2 - i, U_STAIR_V)
        w.clear(p[0], p[1] + 1, p[2], p[0], G - 1, p[2])
        w.put(*p, stairs_for_floor(P), facing='-x')
        treads.append(p)
    for u in range(U_STAIR_U0, U_STAIR_U0 + 4):                 # rail round the opening
        w.put(u, G, U_STAIR_V + 1, 'stone_brick_wall')
    w.put(U_STAIR_U0 + 4, G, U_STAIR_V, 'stone_brick_wall')
    info['stair'] = treads

    # drop room (ground storey): walls g..g+5, ceiling slab, roof
    walls(w, P, G, WALL_TOP, base=G)
    w.fill(IN_U0, CEIL, FRONT_V + 1, IN_U1, CEIL + 1, BACK_V - 1, P['slab'])
    for u in range(IN_U0, IN_U1 + 1):                            # floor line, not on the columns
        if w.get(u, G - 1, cw) is None or w.get(u, G - 1, cw).name != 'hopper':
            w.put(u, G - 1, cw, P['floor_line'])
    over = []
    for u in U_BARREL_U:                                         # manual overflow barrels
        for v in range(U_BARREL_V[0], U_BARREL_V[1] + 1):
            for y in (G, G + 1):
                w.put(u, y, v, 'barrel', axis='x')
                over.append((u, y, v))
    info['barrels'] += len(over)
    info['overflow'] = over
    for p in ((4, G + CORNICE_UP, 9), (11, G + CORNICE_UP, 9), (8, G + CORNICE_UP, 4)):
        w.put(*p, 'lantern', hanging=True)
    if n == 1:
        info['forge'] = forge_U(w, info['cells'][0])
        info['hoppers'] += info['forge']['hoppers']
        info['barrels'] += info['forge']['barrels']
    front_and_roof(w, P, n, info)
    return w, info


def stairs_for_floor(P):
    from blockrender.palette import stairs_for
    return stairs_for(P['frame'])


def forge_U(w, cell_a):
    """Furnace bank in the drop room of house 1 (the quarter's loft forge moved
    down): furnaces on the floor at g, output line in the top row of the floor
    slab (g-1). The blast furnaces' line runs to the front, a hand-over hopper
    pushes into the top of cell A's hopper column, and the ingots fall into
    copper chest A in the cellar. The furnaces' line runs to the back, into a
    barrel set flush in the floor."""
    bank = furnace_bank(w, (U_FORGE_U, G, U_FORGE_V0), along='+z', back='-x', groups=U_GROUPS,
                        input_block='barrel', fuel_block='barrel')
    blast, furn = bank['groups']
    top = cell_a['col'][0]
    assert blast['outlet'] == (top[0] + 1, top[1], top[2]), (blast['outlet'], top)
    w.put(*blast['outlet'], 'hopper', facing='-x')            # hand-over into the column top
    w.put(*furn['outlet'], 'barrel')                          # flush in the floor
    return dict(bank=bank, handover=blast['outlet'], barrel=furn['outlet'],
                hoppers=bank['hoppers'] + 1, barrels=bank['containers'] + 1)


# ---------------------------------------------------------------- variant S
def house_S(n, opt=OPT):
    P = OPTIONS[opt]
    w = World()
    info = new_info()
    walls(w, P, G - 2, WALL_TOP, base=G)
    w.fill(IN_U0, G - 2, FRONT_V + 1, IN_U1, G - 2, BACK_V - 1, P['slab'])
    w.fill(IN_U0, G - 1, FRONT_V + 1, IN_U1, G - 1, BACK_V - 1, P['floor'])
    w.fill(IN_U0, CEIL, FRONT_V + 1, IN_U1, CEIL + 1, BACK_V - 1, P['slab'])
    dv = S_DIV_V
    for y in range(G, CEIL):                                     # dividing wall
        w.fill(IN_U0, y, dv, IN_U1, y, dv, P['wall_base'] if y == G else P['wall'])
    w.fill(DOOR_U[0], G + CORNICE_UP, dv, DOOR_U[1], G + CORNICE_UP, dv, P['trim'])
    w.fill(IN_U0, G - 1, dv - 1, IN_U1, G - 1, dv - 1, P['floor_line'])
    golem_cells(w, P, n, 'S', G, S_CELL_V0, BACK_V - 1, info)
    for c, cu in enumerate(S_CU_U):
        # deposit barrel set in the dividing wall (lid to the front room) over a hopper in the
        # wall that pushes into the copper input chest at the head of the cell aisle
        w.put(cu, G, S_CELL_V0, 'copper_chest', facing='-z')
        w.put(cu, G, dv, 'hopper', facing='+z')
        w.put(cu, G + 1, dv, 'barrel', axis='z')
        w.put(cu, G + 2, dv - 1, 'item_frame', open=True, facing='+z')
        info['cells'][c].update(cu=(cu, G, S_CELL_V0), col=[(cu, G, dv)], deposit=(cu, G + 1, dv))
        info['copper'] += 1
        info['hoppers'] += 1
        info['deposits'] += 1
        info['barrels'] += 1
        info['cells'][c]['door'] = iron_door(w, S_IRON_DOOR_U[c], G, dv, '+z', info,
                                             hinge='left' if c == 0 else 'right')
    # barrel loft (manual overflow, as the quarter fix): ladder in the front-room corner
    lu, lv = S_LADDER
    ladder = [(lu, y, lv) for y in range(G, CEIL + 2)]
    for p in ladder:
        w.put(*p, 'ladder', open=True, facing='+x')
    loft = []
    for u in S_LOFT_BARREL_U:
        for v in range(S_LOFT_BARREL_V[0], S_LOFT_BARREL_V[1] + 1):
            for r in range(2):
                w.put(u, CEIL + 2 + r, v, 'barrel', axis='x')
                loft.append((u, CEIL + 2 + r, v))
    info['barrels'] += len(loft)
    info['loft'] = loft
    info['ladder'] = ladder
    info['gates'] |= set(ladder)
    for u in (3, 12):
        w.put(u, G + CORNICE_UP, 4, 'lantern', hanging=True)
    if n == 1:
        info['forge'] = forge_S(w, info['cells'][0])
        info['hoppers'] += info['forge']['hoppers']
        info['barrels'] += info['forge']['barrels']
        info['gates'] |= info['forge']['cells']
    front_and_roof(w, P, n, info)
    return w, info


def forge_S(w, cell_a):
    """Furnace bank in the front room of house 1, in two halves either side of
    the door. Furnaces stand at g+1 on their output hoppers (g); down hoppers
    g+2, input line g+3 (fill its first hopper by hand: no 5th row for an
    input barrel); fuel rows against the front wall. Blast furnaces: the output
    hoppers converge on u 4, a floor hopper in front pushes into the wall
    hopper and on into copper chest A. Furnaces: output into a floor barrel by
    the door."""
    y = G + 1
    blast = furnace_bank(w, (S_BLAST_U[0], y, S_BANK_V), along='-x', back='-z',
                         groups=(('blast_furnace', 4, '+'),), input_block=None,
                         fuel_block='barrel')
    furn = furnace_bank(w, (S_FURN_U[0], y, S_BANK_V), along='+x', back='-z',
                        groups=(('furnace', 4, '-'),), input_block=None, fuel_block='barrel')
    cu = cell_a['cu'][0]
    for u in range(S_BLAST_U[1], S_BLAST_U[0] + 1):            # converge on the copper column
        w.put(u, G, S_BANK_V, 'hopper', facing='+x' if u < cu else '-x' if u > cu else '+z')
    feed = (cu, G, S_BANK_V + 1)
    w.put(*feed, 'hopper', facing='+z')                        # floor hopper -> wall hopper
    w.put(*furn['groups'][0]['outlet'], 'barrel')               # furnace output barrel
    cells = blast['cells'] | furn['cells'] | {feed, furn['groups'][0]['outlet']}
    return dict(blast=blast, furn=furn, feed=feed, out_barrel=furn['groups'][0]['outlet'],
                hoppers=blast['hoppers'] + furn['hoppers'] + 1, barrels=2 + 1, cells=cells)


# ---------------------------------------------------------------- quarter
def build_house(variant, n, opt=OPT):
    return (house_U if variant == 'U' else house_S)(n, opt)


def quarter(variant, opt=OPT, roof_off=None, cut_up=CLEAR - 1):
    P = OPTIONS[opt]
    w = World()
    tot = new_info()
    deep = CELLAR - 3 if variant == 'U' else G - 3
    for x in range(SQ.QX):
        for z in range(SQ.QZ):
            w.fill(x, deep, z, x, G - 2, z, 'dirt')
            lane = SQ.LANE_X[0] <= x <= SQ.LANE_X[1]
            seam = (z % MOD in (0, MOD - 1)) and not lane
            if lane:
                w.put(x, G - 1, z, P['floor_line'] if x in SQ.LANE_X else P['floor'])
            elif seam and 0 < z < SQ.QZ - 1:
                w.put(x, G - 1, z, 'gravel')
            else:
                w.put(x, G - 1, z, 'grass_block')
    for n in SQ.LEFT_COL + SQ.RIGHT_COL:
        local, info = build_house(variant, n, opt)
        if variant == 'U':                       # the cellar interior replaces the earth
            for u in range(HOUSE_U0, HOUSE_U1 + 1):
                for v in range(FRONT_V, BACK_V + 1):
                    for yy in range(CELLAR - 2, G - 1):
                        p = SQ.to_world_block(n, u, yy, v)
                        if p in w.blocks:
                            del w.blocks[p]
        if n == roof_off:
            local.blocks = {p: b for p, b in local.blocks.items()
                            if p[1] <= G + cut_up or p in info['gates']}
        SQ.place(w, local, n)
        for k in ('chests', 'barrels', 'frames', 'slots', 'copper', 'golems', 'hoppers',
                  'iron_doors', 'buttons', 'deposits'):
            tot[k] += info[k]
        if 'forge' in info:
            tot['forge'] = info['forge']
    for x in SQ.LANE_X:                          # drop-off barrels at the lane mouth
        for z in range(SQ.DROP_Z[0], SQ.DROP_Z[1] + 1):
            w.fill(x, G, z, x, G + 1, z, 'barrel')
            tot['barrels'] += 2
        w.put(x, G + 2, SQ.DROP_Z[0], 'lantern')
    return w, tot


def ground(w, info=None, cellar=False):
    """Grass / gravel round a single house (and earth round its cellar)."""
    for u in range(MOD):
        for v in range(MOD):
            inside = HOUSE_U0 <= u <= HOUSE_U1 and FRONT_V <= v <= BACK_V
            if (u, G - 1, v) not in w.blocks and not inside:
                w.put(u, G - 1, v, 'gravel' if v < FRONT_V else 'grass_block')
            if cellar and not (HOUSE_U0 <= u <= HOUSE_U1 and FRONT_V <= v <= BACK_V):
                w.fill(u, CELLAR - 2, v, u, G - 2, v, 'dirt')


def c(p, dx=.5, dy=.5, dz=.5):
    return (p[0] + dx, p[1] + dy, p[2] + dz)


def count_note(tot):
    return (f"{tot['slots']} golem double chests, {tot['copper']} copper input chests, "
            f"{tot['golems']} golems, {tot['iron_doors']} iron doors, {tot['hoppers']} hoppers, "
            f"{tot['barrels']} barrels ({tot['deposits']} deposit)")


# ---------------------------------------------------------------- views: variant U
def dashed(d, a, b, col=(40, 40, 46, 255), width=4, dash=16):
    import math
    L_ = math.dist(a, b)
    n = max(1, int(L_ // dash))
    for i in range(0, n, 2):
        t0, t1 = i / n, min(1, (i + 1) / n)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=width)


def u_house_cut(n=1):
    """Exploded view of house n: the drop room (with its floor slab) lifted
    EXPLODE rows off the cellar, roof off; dashed lines join the hopper
    columns and the stair."""
    w, info = house_U(n)
    E = EXPLODE
    out = World()
    cols = {p for cl in info['cells'] for p in cl['col']} | set(info['stair'])
    for (u, y, v), b in w.blocks.items():
        if b.name == ROOF_MAT or y > G + CLEAR - 1:
            continue
        if y <= G - 3:                                   # cellar: open the front + left walls
            if (v == FRONT_V or u == HOUSE_U0) and y > CELLAR - 1:
                continue
            if y > CELLAR + BAND_UP and (u, y, v) not in cols:   # cut above the frame band,
                continue                                         # hopper columns kept
            out.blocks[(u, y, v)] = b
        else:                                            # drop room + floor slab, lifted
            if (v == FRONT_V or u == HOUSE_U0) and y >= G and (u, y, v) not in info['gates']:
                continue
            out.blocks[(u, y + E, v)] = b
    A, B = info['cells']
    fg = info['forge']
    bk = fg['bank']
    bl, fu = bk['groups']
    up = lambda p, dx=.5, dy=.5, dz=.5: (p[0] + dx, p[1] + E + dy, p[2] + dz)   # noqa: E731
    labels = [
        L('Deposit barrel, cell A: drop items here (frame shows what)', up(A['deposit'], dz=0),
          'left'),
        L('Hoppers in the 2-thick floor (g-1, g-2)', up(A['col'][1], dz=0), 'left'),
        L('Stair down to the cellar (5 treads, g-2 .. g-6)', up(info['stair'][0], dy=1), 'left'),
        L('Furnace bank (house 1): 4 blast furnaces + 4 furnaces', up(bk['at'](2), dx=1), 'left'),
        L('Blast output -> hand-over hopper -> cell A column', up(fg['handover'], dx=.5, dy=1),
          'left'),
        L('Hopper column in the cell wall (g-3 .. g-5)', c(A['col'][2], dz=0), 'left'),
        L(f"Copper input chest, cell A ({A['codes']})", c(A['cu'], dz=0, dy=.4), 'left'),
        L('Iron door + blackstone buttons (cell A)', c(A['door']['door'], dz=.1, dy=1), 'left'),
        L(f"Golem cell A: {A['codes']}, {A['targets']} double chests", c(A['golem'], dy=1.5),
          'left'),
        L('Copper golem, locked in its cell', c(A['golem'], dy=.8), 'left'),
        L('Overflow barrels (manual; golems ignore barrels)', up(info['overflow'][-1], dx=0),
          'right'),
        L('Input barrels: ores (front) / other (back)', up(bl['input'], dy=1), 'right'),
        L('Deposit barrel, cell B', up(B['deposit'], dz=0, dy=.8), 'right'),
        L('Drop room at g (the player\'s room), lifted for the view', up((12, G - 1, 9), dy=1),
          'right'),
        L(f"Golem cell B: {B['codes']}, {B['targets']} double chests", c(B['golem'], dy=1.5),
          'right'),
        L('Iron door + buttons (cell B)', c(B['door']['door'], dz=.1, dy=1), 'right'),
        L('Copper input chest, cell B', c(B['cu'], dz=0, dy=.4), 'right'),
        L('Cellar at g-6, cut into the hill (corridor, front wall cut away)',
          c((12, CELLAR, FRONT_V + 1), dy=0), 'right'),
    ]

    def overlay(d, to_px, scale):
        for cl in (A, B):
            u, _, v = cl['cu']
            dashed(d, to_px((u + .5, G - 2 + E, v + .5)), to_px((u + .5, G - 2, v + .5)))
        t = info['stair'][0]
        dashed(d, to_px((t[0] + .5, G - 2 + E, t[2] + .5)), to_px((t[0] + .5, G - 2, t[2] + .5)))

    render(out, iso('front-left', pitch=52), f'{OUT}_U_house_cut.png', labels=labels,
           style=STYLE, scale=CUT_SCALE, overlay=overlay,
           title=f'Variant U (underground), house {n} ({ISLE[n]["name"]}): drop room at g lifted '
                 f'{E} rows off the golem cellar at g-6 (cellar cut above its frame band)',
           note='Dashed lines: where the parts meet. Each deposit barrel sits on a hopper column '
                '(5 hoppers: 2 in the floor slab, 3 in the cell wall) that ends in the copper input '
                'chest; the golem sorts from there.\nIron doors (button only) keep the golems in. '
                'The drop room holds barrels and hoppers only, no plain chests, so no golem '
                'targets lie within its 8-row reach.')
    return info


def u_section(n=1):
    w, info = house_U(n)
    ground(w, cellar=True)
    A = info['cells'][0]
    fg = info['forge']
    cu = A['cu']
    xc = cu[0]
    labels = [
        L('Deposit barrel, cell A (drop room floor, g)', c(A['deposit'], dx=0), 'left'),
        L('Hand-over hopper from the blast furnaces (behind)', c(fg['handover'], dx=0), 'left'),
        L('Hoppers in the floor slab (g-1, g-2)', c(A['col'][1], dx=0), 'left'),
        L('Hoppers in the cell wall (g-3 .. g-5)', c(A['col'][3], dx=0), 'left'),
        L('Copper input chest, cell A (g-6)', c(cu, dx=0, dy=.4), 'left'),
        L('Cellar floor slab, 2 thick (g-8, g-7)', (xc, CELLAR - 1, 10.5), 'left'),
        L('Hill (earth)', (xc, CELLAR + 1, 0.5), 'right'),
        L('Stair, 5 treads through the floor slab', c(info['stair'][2], dx=0), 'right'),
        L('Fuel row of the furnace bank (u 5)', c(fg['bank']['at'](3, 1), dx=0, dy=1), 'right'),
        L('Golem cell A: double chests, air above each', (xc, CELLAR + 1.4, 12.5), 'left'),
        L('Frame band + item frames (g-4)', (xc, CELLAR + BAND_UP + .5, 8.5), 'right'),
        L('Drop room floor = cellar ceiling, 2 thick', (xc, G - 1, 12.5), 'right'),
        L('Overflow barrels (drop room, behind)', (xc, G + 1.5, 14.5), 'right'),
    ]
    render(w, ortho('left'), f'{OUT}_U_section.png',
           clip={'x': (xc, None), 'y': (None, G + CLEAR - 1)}, labels=labels,
           style=STYLE, scale=round(1.4 * SECTION_SCALE), ruler=True, grid=True,
           ruler_vfmt=lambda y: 'g' if y == G else f'g{y - G:+d}',
           ruler_vtitle='rows relative to the ground level g',
           title=f'Variant U, house {n}: section at u {xc} through cell A\'s hopper column '
                 '(deposit barrel -> 5 hoppers -> copper chest)',
           note='The column is 5 hoppers: 2 in the 2-thick floor, 3 hidden in the cell wall. A '
                'hopper on a chest is fine (nothing solid on a chest).\nThe blast furnaces\' output '
                'line (in the floor slab, behind the cut) pushes into the top hopper of the same '
                'column. (Cut below the drop room ceiling.)')


def u_quarter():
    w, tot = quarter('U')
    zc = 5
    I = ISLE
    labels = []
    for n in SQ.LEFT_COL:
        labels.append(L(f"{n}  {I[n]['name']}", SQ.to_world(n, 7.5, WALL_TOP + 5, 8.5), 'left'))
    for n in SQ.RIGHT_COL:
        labels.append(L(f"{n}  {I[n]['name']}", SQ.to_world(n, 7.5, WALL_TOP + 5, 8.5), 'right'))
    labels += [
        L('House 1 cut at u 5: drop room over golem cell A', SQ.to_world(1, 5, G + 1.5, 9.5),
          'left'),
        L('Hopper column: deposit barrel -> copper chest A', SQ.to_world(1, 5, G - 3, 5.5),
          'left'),
        L('Cellar at g-6: golem cell A (house 1)', SQ.to_world(1, 5, CELLAR + 1, 11.5), 'left'),
        L('House 5 cut at u 10: cell B column and cellar', SQ.to_world(5, 10, CELLAR + 1, 11.5),
          'right'),
        L('Lane, 4 wide (ground level g)', (MOD, G, zc + 4), 'right'),
    ]
    render(w, iso('front-left', yaw=30, pitch=30), f'{OUT}_U_quarter.png',
           clip={'z': (zc, None)}, labels=labels, style=STYLE, scale=QUARTER_SCALE,
           title='Variant U: the storage quarter with golem cellars, cut through houses 1 and 5',
           note=f'2 x 4 plots (32 x 64). Ground: 8 drop rooms (one per isle, accent lintel over '
                f'each door). Cellars at g-6 under each house. {count_note(tot)}.\nThe cut runs '
                'through the front row; every house has the same cellar.')
    return tot


# ---------------------------------------------------------------- views: variant S
def s_house_cut(n=1):
    """House n of variant S from the back-right (the cell side): roof off, back
    and right walls cut away, cells cut above the frame band, the dividing wall
    cut low, so the copper chests, the deposit barrels over them, the iron doors
    and the furnace fronts all show."""
    w, info = house_S(n)
    cw = World()
    keep = info['forge']['cells'] | set(info['ladder'])
    P_WALLS = {OPTIONS[OPT]['wall'], OPTIONS[OPT]['wall_base'], OPTIONS[OPT]['trim']}
    cw.blocks = {}
    for p, b in w.blocks.items():
        u, y, v = p
        if b.name == ROOF_MAT or y > G + CLEAR - 1:
            continue
        if (v == BACK_V or u == HOUSE_U1) and y > G - 1:            # back + right walls cut
            continue
        if v == FRONT_V or p in keep:                                # front wall, bank: full
            cw.blocks[p] = b
        elif v == S_DIV_V and y > G and b.name in P_WALLS:           # dividing wall cut low
            continue
        elif y <= G + BAND_UP:
            cw.blocks[p] = b
    ground(cw)
    A, B = info['cells']
    fg = info['forge']
    bb, ff = fg['blast'], fg['furn']
    labels = [
        L(f"Golem cell B: {B['codes']}, {B['targets']} double chests", c(B['golem'], dy=2.5, dz=2),
          'left'),
        L('Copper golem, locked in its cell', c(B['golem'], dy=.8), 'left'),
        L('Ladder up to the barrel loft (manual overflow)', c(info['ladder'][2], dx=.2), 'left'),
        L('4 furnaces at g+1 (output barrel by the door)', c(ff['at'](2), dz=1), 'left'),
        L('Deposit barrel in the wall, cell B', c(B['deposit'], dz=1), 'left'),
        L('Copper input chest, cell B', c(B['cu'], dz=1, dy=.4), 'left'),
        L('Iron door + blackstone button inside, cell B', c(B['door']['inner'], dz=1, dy=.2),
          'left'),
        L('Front room (drop room), 3 deep, door to the lane', (8, G, 4.5), 'left'),
        L(f"Golem cell A: {A['codes']}, {A['targets']} double chests, air above each",
          c(A['golem'], dy=2.5, dz=2), 'right'),
        L('Input line: fill its first hopper (ores)', c(bb['groups'][0]['input'], dy=1), 'right'),
        L('Fuel barrel + fuel line, against the front wall', c(bb['fuel']['chest'], dy=1), 'right'),
        L('4 blast furnaces at g+1, on their output hoppers', c(bb['at'](2), dz=1), 'right'),
        L('Floor hopper -> wall hopper (blast output, cell A)', c(fg['feed'], dy=.8), 'right'),
        L('Deposit barrel in the wall, cell A (frame on the front side)', c(A['deposit'], dz=1),
          'right'),
        L(f"Copper input chest, cell A ({A['codes']})", c(A['cu'], dz=1, dy=.4), 'right'),
        L('Iron door + blackstone buttons, cell A', c(A['door']['inner'], dz=1, dy=.2), 'right'),
    ]
    render(cw, iso('back-right', pitch=48), f'{OUT}_S_house_cut.png', labels=labels,
           style=STYLE, scale=CUT_SCALE,
           title=f'Variant S (same level), house {n} ({ISLE[n]["name"]}) seen from the back: roof '
                 'off, cells cut above the frame band, dividing wall cut low',
           note='Front room and golem cells on one storey. Deposit barrel in the dividing wall -> '
                'hopper in the wall -> copper input chest at the head of the cell aisle.\nIron '
                'doors (button only) keep the golems in. No plain chests in the front room: '
                'golems ignore barrels and hoppers.')
    return info


def s_section(n=1):
    w, info = house_S(n)
    ground(w)
    A = info['cells'][0]
    fg = info['forge']
    bb = fg['blast']
    xc = A['cu'][0]
    for p in info['ladder']:                     # the loft ladder (u 13) is behind the cut and
        w.remove(*p)                             # would hide the hopper path: not drawn here
    labels = [
        L('Input line (g+3): fill its first hopper by hand', (xc, G + 3.5, 4.5), 'right'),
        L('Down hopper (g+2): feeds the furnace from the top', (xc, G + 2.5, 4.5), 'right'),
        L('Blast furnace (g+1)', (xc, G + 1.5, 4.5), 'right'),
        L('Output hopper under it (g), points +v', (xc, G + .5, 4.5), 'right'),
        L('Fuel row against the front wall: side hopper, fuel line', (xc, G + 1.5, 3.5),
          'right'),
        L('Floor hopper in the front room (g)', c(fg['feed'], dx=0), 'right'),
        L('Deposit barrel set in the wall (g+1)', c(A['deposit'], dx=0), 'left'),
        L('Wall hopper (g) -> copper chest', c(A['col'][0], dx=0), 'left'),
        L('Copper input chest, cell A: air above it', c(A['cu'], dx=0, dy=.4), 'left'),
        L('Golem cell A: double chests along the walls', (xc, G + .5, 8.5), 'left'),
    ]
    render(w, ortho('left'), f'{OUT}_S_section.png',
           clip={'x': (xc, None), 'z': (None, S_CELL_V0 + 3), 'y': (None, G + CLEAR - 1)},
           labels=labels, style=STYLE, scale=2 * SECTION_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda y: 'g' if y == G else f'g{y - G:+d}',
           ruler_vtitle='rows relative to the ground level g',
           title=f'Variant S, house {n}: section at u {xc} through the blast-furnace output, the '
                 'deposit and cell A\'s copper chest',
           note='Blast furnace -> output hopper -> floor hopper -> wall hopper -> copper chest A; '
                'the deposit barrel over the wall hopper feeds the same hopper.\nThe furnaces stand '
                'one row up (g+1) so their output reaches the chest at floor level: a hopper '
                'cannot lift items. (The loft ladder behind the cut is not drawn.)')


def s_quarter():
    w, tot = quarter('S', roof_off=1)
    I = ISLE
    labels = [L('Drop-off: barrels for unsorted loot at the lane mouth',
                (SQ.LANE_X[0] + .5, G + 2, SQ.DROP_Z[0] + .5), 'left')]
    for n in SQ.LEFT_COL:
        roofed = n != 1
        pt = SQ.to_world(n, 7.5, WALL_TOP + 5, 8.5) if roofed else \
            SQ.to_world(n, 11.5, G + 2, 10.5)
        labels.append(L(f"{n}  {I[n]['name']}" + ('' if roofed else ' (roof off)'), pt, 'left'))
    for n in SQ.RIGHT_COL:
        labels.append(L(f"{n}  {I[n]['name']}", SQ.to_world(n, 7.5, WALL_TOP + 5, 8.5), 'right'))
    labels += [
        L('House 1 front room: furnace bank + 2 deposit barrels', SQ.to_world(1, 4, G + 3, 4.5),
          'left'),
        L('Golem cell A behind an iron door', SQ.to_world(1, 4, G + 1, 11.5), 'left'),
        L('Lane, 4 wide: every house door opens onto it', (MOD, G, 9.5), 'right'),
    ]
    render(w, iso('front-left', yaw=SQ.QUARTER_YAW, pitch=SQ.QUARTER_PITCH),
           f'{OUT}_S_quarter.png', labels=labels, style=STYLE, scale=QUARTER_SCALE,
           title='Variant S: the storage quarter, front rooms and golem cells on one level',
           note=f'2 x 4 plots (32 x 64), one house per isle, accent lintel over each door. '
                f'{count_note(tot)}.\nHouse 1 shown with its roof off.')
    return tot


def main():
    for name, f in (('U', u_quarter), ('S', s_quarter)):
        tot = f()
        print(name, {k: v for k, v in tot.items() if k not in ('forge', 'cells', 'gates', 'path')})
    u_house_cut()
    u_section()
    s_house_cut()
    s_section()


if __name__ == '__main__':
    main()
