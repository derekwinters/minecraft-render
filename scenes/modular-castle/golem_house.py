"""Golem house: the storage-quarter store house rebuilt so the copper golems
are locked in behind iron doors and fed by hoppers. Two variants (proposals):

    U  Underground: a drop room (the player's room / workshop) at ground g
       over a golem cellar at g-6 that fills the WHOLE 16x16 plot inside one
       1-thick perimeter wall ring (USER rule), so every plot's cellar is
       isolated. 4 cells per house, one per bay (6 double chests each), round
       a 2-wide corridor with the stair. Each cell's copper input chest is fed
       by a hopper column from its own deposit barrel in the drop room.
       house_U(n, cells=2) builds the other cell model (2 x 8): 2 cells per
       house (A = bays 1+2, B = bays 3+4), 8 double chests each, overflow in
       barrel walls inside the cells (see golem_cells_compare.py).
       house_U(n, cells=1[, inner=True, high=2|3, spacer=True|False]) builds
       model "one room": one open room behind one iron door, one bay per wall
       in columns of double chests 2 high (or 3 high over a sunken strip),
       corners solid, optional spacer pillars, 1 copper chest + golem per
       bay, optional inner ring (golem_oneroom.py).
    S  Same level: a front room (drop room) and the golem cells behind it on
       one storey. A deposit barrel set in the dividing wall feeds a hopper in
       the wall, which pushes into the cell's copper input chest.

Both keep the old layout sheet (vault_plan.py: 8 isles, every slot code),
one 16x16 plot per material group, the isle accent lintel over the door, and
the RULE that nothing solid sits directly on a chest. S keeps 2 golem cells
per house (8 double chests each). See GOLEM_VARIANTS.md.

    python -m blockrender scenes/modular-castle/golem_house.py

Writes out/golem_<variant>_<view>.png:
    U_house_cut      house 1, exploded: drop room lifted off the cellar
    U_section        section across house 1 at v 4 (copper chests 1.1 and 1.3)
    U_quarter        the quarter, cut through the cellars of houses 1 and 5
    U_cellar_plan    plan of house 1's cellar with every slot code
    U_cellar_plan_quarter   the quarter at cellar level: 8 isolated cellars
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
# Plot-local coordinates as in catalog.md: u 0..15 across the plot (left -> right seen from
# the lane), v 0..15 from the lane inward. The house above stays at u 1..14, v 2..15.
U_RING = (0, MOD - 1)    # USER: the cellar fills the whole 16x16 plot inside ONE perimeter
#                          wall ring, 1 thick, in the plot's edge rows 0 and 15 -> 14 x 14
#                          inside (u, v 1..14). Two neighbouring cellars meet ring to ring
#                          (a 2-thick seam) and share no space: each one is isolated
U_SPINE_U = (7, 8)       # ESTIMATE: 2-wide central corridor, v 1..14, under the house door
U_CELLWALL_U = (6, 9)    # ESTIMATE: 1-thick cell walls either side of the corridor; they hold
#                          the iron doors, the copper input chests and the hopper columns
U_CELL_U = ((1, 5), (10, 14))   # derived: left / right cells, 5 wide (4 chest cells + 1 free
#                          row in front of the door wall)
U_PART_V = (7, 8)        # ESTIMATE: 2-thick partition between the front and the back cells
U_CELL_V = ((1, 6), (9, 14))    # derived: front / back cells, 6 deep
U_BAY_AT = {(0, 0): 1, (0, 1): 2, (1, 0): 3, (1, 1): 4}   # ESTIMATE: (left/right, front/back)
#                          -> bay. One cell per bay: left = bays 1, 2 (the old cell A),
#                          right = bays 3, 4 (the old cell B), front first
U_DOOR_IN = 1            # ESTIMATE: iron door 1 row in from the cell's outer side row (v 2 / 13)
U_CU_IN = 3              # ESTIMATE: copper input chest 3 rows in (v 4 / 11), in the cell wall
U_EXTRA_SECS = (5, 6)    # ESTIMATE: 2 extra golem-sorted double chests per cell on its end
#                          wall (sec 5, 6): the overflow the drop-room barrel walls used to take
U_STAIR_U = 7            # ESTIMATE: stair 1 wide in the corridor at u 7, 5 treads from g-2
U_STAIR_V = (13, 9)      #   (v 13) to g-6 (v 9), climbing +v to a landing at v 14 in the
#                          drop room; u 8 stays a full-height walkway beside it
U_SHELF_U = 13           # ESTIMATE: a small manual shelf kept in the drop room: barrels at
U_SHELF_V = (9, 12)      #   u 13, v 9..12, 2 high = 8 per house
U_FORGE_U = 3            # ESTIMATE: house 1 furnace bank on the drop-room floor along the left
U_FORGE_V0 = 5           #   wall: furnaces u 3, v 5..12, facing +u; fuel row u 2; input
#                          barrels g+3; output line in the floor (g-1)
U_GROUPS = (('blast_furnace', 4, '-'), ('furnace', 4, '+'))   # ESTIMATE (brief): blast output
#                          to the front (v 4) -> hand-over hoppers -> cell 1.1's column
U_FORGE_COPPER = '1.1.5' # ESTIMATE: copper ingots from the blast furnaces also land in copper
#                          chest 1.1; extra chest 1.1.5 (seeded with 1 copper ingot) takes them
U_CELLS = 4              # cell model of the U cellar: 4 = one cell per bay, 6 double chests
#                          each (the current U); 2 = cell A = bays 1+2, cell B = bays 3+4, 8
#                          double chests each, overflow in barrels (manual). Both keep the ring,
#                          the corridor, the stair, the copper chests at v 4 / 11 and the doors
# model 2 x 8 (cells=2): one cell per side, the front/back partition dropped -> 5 x 14 inside
U2_CELL_V = (1, 14)      # derived: the whole depth inside the ring
U2_BAY_V0 = (5, 9)       # ESTIMATE: the cell's 2 bays, 4 rows each (2 slots of 2), v 5..8 and
#                          v 9..12, behind a 4-row vestibule (v 1..4) with the door and the copper
#                          chest; chest columns on both long walls (u 1 / 5, u 10 / 14), aisle 3
#                          wide, as the storage quarter's cells (chest 1 + aisle 3 + chest 1)
U2_GOLEM_V = 7           # ESTIMATE: golem stands in the aisle between the bays
U2_BARREL_UP = 2         # ESTIMATE: overflow barrels 2 high (C, C+1); never on a chest
U2_VEST_V = (1, 4)       # ESTIMATE: barrel wall on the vestibule's outer (ring) side, v 1..4
U2_BACK_V = (13, 14)     # ESTIMATE: barrel wall across the back: v 14 full width, v 13 in the
#                          two chest columns (the aisle end v 13 stays free to reach them)
# model one room (cells=1): USER "one large room, not smaller rooms, behind the iron doors
# ... all the chests around the outside and maybe the inside could have a second ring".
# The whole 14 x 14 inside the ring is one golem room, apart from a small stair vestibule.
# USER (2nd round): "I don't want the chests to overlap in the corners. I may even want
# blocks in between columns of chests. With the golems I can have the chests 2 high, or 3
# high if I have a stair drop to the bottom and the block in between columns is not a stair."
U1_VEST_WALL_V = 13      # ESTIMATE: 1-thick vestibule wall, u 1..6 at v 13, full height; it
U1_VEST_U = (1, 6)       #   holds the iron door (u 1) and bay 1's copper chest + column (u 2)
U1_STAIR_V = 14          # ESTIMATE: stair 1 wide along the back ring at v 14: treads u 2..6,
U1_STAIR_U = (2, 6)      #   g-6 (u 2) .. g-2 (u 6), climbing +u to a landing in the drop room at
#                          (u 7, v 14); bottom cell u 1 (the back-left corner); solid under the
#                          treads, so the vestibule is just the stair + 1 cell (6 cells inside)
U1_DOOR_U = 1            # ESTIMATE: iron door in the vestibule wall at u 1 -> room cell (1, 12)
U1_HIGH = 3              # USER: chests stacked 2 high (golem reaches both from the floor) or
#                          3 high with a 1-row step down (the "stair drop") in front of them
U1_SPACER = True         # USER ("may even want"): a 1-wide solid block (not a stair) between
#                          neighbouring chest columns; False = columns side by side
# wall runs: (bay, chest-row cells in order along the wall, chest facing, wall side, inward)
# USER: no chest in or round a corner -> every corner is an L-pillar (the corner cell + one
# cell along each wall, ESTIMATE), so no two runs share the cell in front of a chest
U1_RUNS = (
    (1, [(1, v) for v in range(3, 11)], '+x', '-x', (1, 0)),     # left wall, v 3..10 (8)
    (2, [(u, 1) for u in range(3, 13)], '+z', '-z', (0, 1)),     # front wall, u 3..12 (10)
    (3, [(14, v) for v in range(3, 13)], '-x', '+x', (-1, 0)),   # right wall, v 3..12 (10)
    (4, [(u, 14) for u in range(8, 13)], '-z', '+z', (0, -1)),   # back wall, u 8..12 (5)
)                        # ESTIMATE (layout): one bay per wall, in order from the door
U1_CORNERS = ((1, 1), (2, 1), (1, 2), (13, 1), (14, 1), (14, 2), (13, 14), (14, 14), (14, 13))
U1_ENDS = ((1, 11), (7, 14))   # ESTIMATE: end pillars where a run meets the door landing (1, 12)
#                          and the stair notch (u 7); the step ends in front of them hold stairs
U1_STEP_STAIRS = (((2, 11), '+z'), ((7, 13), '-z'))   # ESTIMATE (3 high): a stair at each end
#                          of the sunken strip, walking up to the floor at (2, 12) and (7, 12)
U1_CU = {1: (2, 13), 2: (6, 3), 3: (12, 6), 4: (10, 12)}   # ESTIMATE: copper input chest of
#                          each bay (u, v), on the floor at the edge of the strip in front of its
#                          own wall (bay 1: in the vestibule wall next to the door, column hidden
#                          in the wall); all 4 under the drop room (u 2..13, v 3..14) so each
#                          column is straight: deposit barrel (g) -> hoppers g-1 .. g-5 -> chest.
#                          H2 at u 6, not 7: the drop room's front door is at u 7..8
U1_GOLEM = {1: (3, 12), 2: (6, 4), 3: (11, 6), 4: (10, 11)}   # ESTIMATE: golem start, beside H
U1_SPINE_U = (5, 10)     # ESTIMATE (option "if needed"): inner ring = 1 spine across the middle,
U1_SPINE_V = (6, 7, 8)   #   chest rows v 6 (facing the front) and v 8 (facing the back) on a
#                          1-thick wall at v 7 that rises to the frame band (g-4); 2 high
U1_INNER_HIGH = 2        # USER brief: the inner ring 2 high is fine (no sunken strip in the middle)
U1_GROUPS = (('furnace', 4, '-'), ('blast_furnace', 4, '+'))   # ESTIMATE: house 1's bank with
#                          the groups swapped: blast furnaces at the back (v 9..12), so their
#                          output reaches bay 1's column (u 2, v 13) through 1 hand-over hopper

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
U_QUARTER_SCALE = 44     # px per block, U quarter view (front row opened)
PLAN_SCALE = 96          # px per block, U cellar plan (one house)
QPLAN_SCALE = 34         # px per block, U cellar plan (quarter)
EXPLODE = 24             # U house view: the drop room is lifted this many rows off the cellar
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
    return S_CELL_V0 + k * BAY_LEN            # variant S only (U builds its own cells)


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
                w.put(u, y + BAND_UP, v, P['frame'])
                w.put(u, y + CORNICE_UP, v, P['trim'])
        bl = bay_v0(variant, bays[-1]['n'])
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
        gv = v0 + 3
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
def u_slots(n, bay):
    """The 6 golem-sorted double chests of one cellar cell: the sheet's 4 slots
    (sec 1..4; an old stair bay's missing slots become open chests) + the 2
    extra chests (sec 5, 6) that take the overflow."""
    have = {s['sec']: s for s in bay['slots']}
    out = []
    for sec in (1, 2, 3, 4) + U_EXTRA_SECS:
        code = f"{n}.{bay['n']}.{sec}"
        if sec in have:
            s = dict(have[sec], kind='sheet')
        elif sec <= 4:
            s = dict(sec=sec, code=code, title='Open (old stair slot)', short='Open (old stair)',
                     frame='—', kind='stair')
        elif code == U_FORGE_COPPER:
            s = dict(sec=sec, code=code, title='Copper ingots from the forge',
                     short='Copper ingots (forge)', frame='Copper Ingot', kind='extra')
        else:
            s = dict(sec=sec, code=code, title='Extra (golem-sorted overflow)',
                     short='Extra', frame='—', kind='extra')
        out.append(s)
    return out


def u_cell_geom(side, fb):
    """Geometry of one cellar cell. side 0 = left (u 1..5), 1 = right; fb 0 =
    front (v 1..6), 1 = back. Chests: 2 rows of 2 double chests along the side
    walls (the 4 cells away from the door wall) and 2 on the end wall. L = left
    hand walking in through the door, sec 1/2 nearer the door (SHEET)."""
    u0, u1 = U_CELL_U[side]
    v0, v1 = U_CELL_V[fb]
    uw = U_CELLWALL_U[side]                        # door wall (corridor side)
    walk = '-x' if side == 0 else '+x'
    ue = u0 if side == 0 else u1                   # end wall chest column
    into = 1 if side == 0 else -1                  # from the end column into the aisle
    row_u = sorted(range(u0, u1 + 1), key=lambda u: abs(u - uw))[1:]   # 4 cells, door row free
    near, far = sorted(row_u[:2]), sorted(row_u[2:])
    vL, vR = (v0, v1) if walk == '-x' else (v1, v0)
    pos = {}

    def row(vr, us):
        fu = max(us, key=lambda u: abs(u - ue))    # frame on the cell away from the end wall
        fv = vr + 1 if vr == v0 else vr - 1
        return dict(cells=[(u, vr) for u in us], facing='+z' if vr == v0 else '-z',
                    frame_at=(fu, fv), frame_facing='-z' if vr == v0 else '+z')

    def col(vs):
        fv = max(vs, key=lambda v: min(abs(v - v0), abs(v - v1)))
        return dict(cells=[(ue, v) for v in vs], facing='+x' if side == 0 else '-x',
                    frame_at=(ue + into, fv), frame_facing='-x' if side == 0 else '+x')

    pos[1], pos[2], pos[3], pos[4] = row(vL, near), row(vR, near), row(vL, far), row(vR, far)
    halves = [[v0 + 1, v0 + 2], [v0 + 3, v0 + 4]]
    if vL == v1:
        halves.reverse()
    pos[U_EXTRA_SECS[0]], pos[U_EXTRA_SECS[1]] = col(halves[0]), col(halves[1])
    door_v = v0 + U_DOOR_IN if fb == 0 else v1 - U_DOOR_IN
    cu_v = v0 + U_CU_IN if fb == 0 else v1 - U_CU_IN
    out = 1 if side == 0 else -1                   # +u from the door wall = corridor (left)
    return dict(side=side, fb=fb, u0=u0, u1=u1, v0=v0, v1=v1, uw=uw, pos=pos,
                door_v=door_v, cu_v=cu_v, out=out, umid=(u0 + u1) // 2)


def u_iron_door(w, g, info):
    """Iron door in the cell wall (a column at u = uw), a blackstone button
    beside it in the corridor and one over it inside the cell (golem side)."""
    u, v, y, o = g['uw'], g['door_v'], CELLAR, g['out']
    face_out = '+x' if o == 1 else '-x'
    face_in = '-x' if o == 1 else '+x'
    w.clear(u, y, v, u, y + 1, v)
    w.door(u, y, v, 'iron_door', facing=face_out, hinge='left' if g['fb'] == 0 else 'right')
    bv = v + 1 if g['fb'] == 0 else v - 1
    button = (u + o, y + 1, bv)
    inner = (u - o, y + 2, v)
    w.put(*button, BUTTON, facing=face_in)          # corridor side: pad on the wall (toward -o)
    w.put(*inner, BUTTON, facing=face_out)          # cell side, over the door
    info['iron_doors'] += 1
    info['buttons'] += 2
    return dict(door=(u, y, v), button=button, inner=inner)


def u2_cell_geom(side):
    """Geometry of one cell of the 2 x 8 model: side 0 = cell A (u 1..5, bays
    1 + 2), 1 = cell B (u 10..14, bays 3 + 4), v 1..14. Walking into the cell
    means walking down its aisle toward the back (+v): L = the -u chest column,
    sec 1/2 nearer the door (front), as the storage quarter's cells."""
    u0, u1 = U_CELL_U[side]
    v0, v1 = U2_CELL_V
    uw = U_CELLWALL_U[side]
    out = 1 if side == 0 else -1
    pos = {}
    for k, bv in enumerate(U2_BAY_V0):
        for sec in (1, 2, 3, 4):
            u = u0 if sec % 2 == 1 else u1                         # L = odd sec, R = even
            vs = [bv, bv + 1] if sec <= 2 else [bv + 2, bv + 3]
            fu = u + 1 if u == u0 else u - 1
            pos[(k, sec)] = dict(cells=[(u, v) for v in vs], facing='+x' if u == u0 else '-x',
                                 frame_at=(fu, vs[0]), frame_facing='-x' if u == u0 else '+x')
    outer = u0 if side == 0 else u1                                # against the ring
    barrels = [(outer, v) for v in range(U2_VEST_V[0], U2_VEST_V[1] + 1)]
    barrels += [(u, U2_BACK_V[1]) for u in range(u0, u1 + 1)]
    barrels += [(u, U2_BACK_V[0]) for u in (u0, u1)]
    return dict(side=side, fb=0, u0=u0, u1=u1, v0=v0, v1=v1, uw=uw, pos=pos, out=out,
                door_v=v0 + U_DOOR_IN, cu_v=v0 + U_CU_IN, umid=(u0 + u1) // 2,
                barrels=barrels)


def u2_cells(w, P, n, info):
    """The 2 cells of the 2 x 8 model: 8 double chests each (the sheet's 2
    bays; a missing old-stair slot becomes 2 barrels, 2 high), barrel overflow
    walls in the vestibule and across the back, copper chest + hopper column and
    iron door in the cell wall at the front, 1 golem."""
    C = CELLAR
    for side in (0, 1):
        g = u2_cell_geom(side)
        bays = ISLE[n]['bays'][2 * side:2 * side + 2]
        slots, barrels = [], []
        for k, bay in enumerate(bays):
            have = {s['sec']: s for s in bay['slots']}
            for sec in (1, 2, 3, 4):
                p = g['pos'][(k, sec)]
                if sec not in have:                                # old stair bay 2.4 / 3.4
                    barrels += p['cells']
                    continue
                for u, v in p['cells']:
                    w.put(u, C, v, 'chest', facing=p['facing'])
                    w.put(u, C + BAND_UP, v, P['frame'])          # frame band; C+1 stays AIR
                    w.put(u, C + CORNICE_UP, v, P['trim'])
                fu, fv = p['frame_at']
                w.put(fu, C + BAND_UP, fv, 'item_frame', open=True, facing=p['frame_facing'])
                info['frames'] += 1
                info['chests'] += 1
                info['slots'] += 1
                info['sheet'] += 1
                slots.append(dict(have[sec], kind='sheet', cells=p['cells'],
                                  frame_at=p['frame_at']))
            if bay is bays[0]:                                     # floor line between bays
                bl = U2_BAY_V0[1]
                w.fill(g['u0'] + 1, C - 1, bl, g['u1'] - 1, C - 1, bl, P['floor_line'])
        barrels += g['barrels']
        for u, v in barrels:
            w.fill(u, C, v, u, C + U2_BARREL_UP - 1, v, 'barrel', axis='x')
        info['overflow'] += U2_BARREL_UP * len(barrels)
        info['barrels'] += U2_BARREL_UP * len(barrels)
        info['slot_list'] += slots
        cell = u_cell_common(w, g, info, gol=(g['umid'], C, U2_GOLEM_V),
                             lamps=(g['v0'] + 3, g['v1'] - 4))
        cell.update(name=f"{n}.{'AB'[side]}", bay=None, slots=slots, barrel_cells=barrels,
                    title=' + '.join(b['name'] for b in bays), targets=len(slots),
                    codes=f"{n}.{bays[0]['n']} + {n}.{bays[1]['n']}")
        info['cells'].append(cell)


def u_cell_common(w, g, info, gol, lamps):
    """Copper input chest in the cell wall (opens to the cell and the
    corridor), the hopper column straight up through the wall and the 2-thick
    floor to the deposit barrel, the iron door, the golem and the lamps."""
    C = CELLAR
    side, uw, cv = g['side'], g['uw'], g['cu_v']
    w.put(uw, C, cv, 'copper_chest', facing='-x' if side == 0 else '+x')
    col = drop(w, (uw, G - 1, cv), C)                             # g-1 .. g-5, all down
    w.put(uw, G, cv, 'barrel')                                    # deposit barrel, drop room
    if g['fb'] == 0:
        fr = ((uw, G, cv - 1), '+z')                              # item frame on its front
    else:
        fr = ((uw - g['out'], G, cv), '+x' if side == 0 else '-x')   # on its cell-side face
    w.put(*fr[0], 'item_frame', open=True, facing=fr[1])
    door = u_iron_door(w, g, info)
    w.put(*gol, 'copper_golem', facing='+x' if side == 0 else '-x')
    for lv in lamps:
        w.put(g['umid'], C + CORNICE_UP, lv, 'lantern', hanging=True)
    info['copper'] += 1
    info['golems'] += 1
    info['hoppers'] += len(col)
    info['col_hoppers'] += len(col)
    info['deposits'] += 1
    info['barrels'] += 1
    return dict(g, cu=(uw, C, cv), col=col, deposit=(uw, G, cv), deposit_frame=fr[0],
                door=door, golem=gol)


_LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # viewer looking that way
_DIRN = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def u1_columns(cells, spacer):
    """Split a straight run of chest-row cells into double-chest columns (2
    cells each). spacer=True: 1 solid cell between neighbouring columns; the
    cells left over become pillars at the ends (half at each end, the odd one
    at the far end). Returns (columns, pillar cells)."""
    n = len(cells)
    step = 3 if spacer else 2
    k = (n + 1) // 3 if spacer else n // 2
    used = 3 * k - 1 if spacer else 2 * k
    lead = (n - used) // 2
    cols, pillars = [], []
    for i in range(k):
        j = lead + i * step
        cols.append(list(cells[j:j + 2]))
        if spacer and i < k - 1:
            pillars.append(cells[j + 2])
    return cols, pillars + list(cells[:lead]) + list(cells[lead + used:])


def u1_slot(n, bay, sec):
    """Slot record of golem chest n.bay.sec: the sheet's slot for sec 1..4 (an
    old stair bay's missing slot becomes an open chest), extra chests after."""
    code = f"{n}.{bay['n']}.{sec}"
    have = {s['sec']: s for s in bay['slots']}
    if sec <= 4 and sec in have:
        return dict(have[sec], kind='sheet')
    if sec <= 4:
        return dict(sec=sec, code=code, title='Open (old stair slot)', short='Open (old stair)',
                    frame='—', kind='stair')
    if code == U_FORGE_COPPER:
        return dict(sec=sec, code=code, title='Copper ingots from the forge',
                    short='Cu ingots', frame='Copper Ingot', kind='extra')
    return dict(sec=sec, code=code, title='Extra (golem-sorted overflow)', short='Extra',
                frame='—', kind='extra')


def u1_room(w, P, n, info, inner, high=U1_HIGH, spacer=U1_SPACER):
    """Model one room: the whole cellar behind ONE iron door. Each wall holds
    one bay's chest run, stopped short of the corners by L-pillars; columns of
    double chests stacked `high` (2 or 3), with a solid pillar between columns
    if `spacer`. high=3: the bottom chest sits one row down and a 1-wide
    sunken strip runs in front of the run, so a golem in the strip reaches
    the bottom two chests and a golem on the floor the top two. 1 copper
    chest + 1 golem per bay in front of its own wall; optional inner ring
    (inner=True): 1 spine in the middle, chests 2 high on both faces."""
    assert high in (2, 3)
    C = CELLAR
    low = C - 1 if high == 3 else C                                # bottom chest row
    vw = U1_VEST_WALL_V
    for y in range(C, G - 2):                                     # vestibule wall
        w.fill(U1_VEST_U[0], y, vw, U1_VEST_U[1], y, vw, P['wall_base'] if y == C else P['wall'])
    for y, mat in ((C + BAND_UP, P['frame']), (C + CORNICE_UP, P['trim'])):   # band + cornice
        for a in U_RING:
            w.fill(U_RING[0] + 1, y, a, U_RING[1] - 1, y, a, mat)
            w.fill(a, y, U_RING[0] + 1, a, y, U_RING[1] - 1, mat)
        w.fill(U1_VEST_U[0], y, vw, U1_VEST_U[1], y, vw, mat)
    # stair: treads u 2..6 at v 14, g-6 .. g-2, climbing +u; solid under them
    treads = []
    for i, u in enumerate(range(U1_STAIR_U[0], U1_STAIR_U[1] + 1)):
        p = (u, C + i, U1_STAIR_V)
        w.clear(u, p[1] + 1, p[2], u, G - 1, p[2])
        w.put(*p, stairs_for_floor(P), facing='+x')
        for y in range(C, p[1]):
            w.put(u, y, p[2], P['wall'])
        treads.append(p)
    info['stair'] = treads
    info['landing'] = (U1_STAIR_U[1] + 1, G, U1_STAIR_V)
    info['vest_bottom'] = (U1_VEST_U[0], C, U1_STAIR_V)
    # iron door (vestibule -> room) and blackstone buttons
    du = U1_DOOR_U
    w.clear(du, C, vw, du, C + 1, vw)
    w.door(du, C, vw, 'iron_door', facing='+z', hinge='left')
    inner_b = (du, C + 2, vw - 1)
    outer_b = (du, C + 1, U1_STAIR_V)
    w.put(*inner_b, BUTTON, facing='+z')                          # room side, over the door
    w.put(*outer_b, BUTTON, facing='-x')                          # vestibule, on the ring wall
    info['iron_doors'] += 1
    info['buttons'] += 2
    info['door'] = dict(door=(du, C, vw), button=outer_b, inner=inner_b)
    # wall runs -> columns and pillars
    runs, pillars = [], list(U1_CORNERS) + list(U1_ENDS)
    for bay_n, cells, face, wall, into in U1_RUNS:
        cols, pil = u1_columns(cells, spacer)
        pillars += pil
        runs.append(dict(bay=bay_n, cols=cols, face=face, wall=wall, into=into,
                         spacers=pil, cells=cells))
    strip, steps = set(), {}
    if high == 3:                                                 # the sunken strip ("stair drop")
        rows = {(u, v) for _, cells, _, _, _ in U1_RUNS for u, v in cells} | set(pillars)
        for u, v in rows:
            for du_, dv_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (u + du_, v + dv_)
                if 2 <= q[0] <= 13 and 2 <= q[1] <= 13 and q not in rows and \
                        not (q[0] <= U1_VEST_U[1] and q[1] >= U1_VEST_WALL_V - 1):
                    strip.add(q)
        strip |= {(2, 2), (13, 2), (13, 13)}                      # corner diagonals join the runs
        strip = {q for q in strip if q[0] in (2, 13) or q[1] in (2, 13)}
        for q, f in U1_STEP_STAIRS:
            steps[q] = f
            strip.add(q)
        for u, v in strip | rows:                                 # slab stepped down one row
            if (u, C - 1, v) in w.blocks:
                w.remove(u, C - 1, v)
            w.put(u, C - 2, v, P['floor_line'] if (u, v) in strip else P['floor'])
            w.put(u, C - 3, v, P['slab'])
        for q, f in steps.items():
            w.put(q[0], C - 1, q[1], stairs_for_floor(P), facing=f)
    for u, v in pillars:                                          # corner / end / spacer pillars
        for y in range(low, C + CORNICE_UP + 1):
            w.put(u, y, v, P['trim'])
    # chests: per bay, columns nearest the copper chest first; the 2 floor-level
    # rows (C, C+1) take sec 1.. first (the 4 sheet slots), then the bottom row (3 high)
    bays = ISLE[n]['bays']
    cells_by_bay = {b: dict(bay=b, slots=[], columns=[]) for b in (1, 2, 3, 4)}
    rows_up = [C, C + 1]
    for r in runs:
        b = r['bay']
        cu = U1_CU[b]
        order = sorted(r['cols'], key=lambda cl: (abs((cl[0][0] + cl[1][0]) / 2 - cu[0]) +
                                                   abs((cl[0][1] + cl[1][1]) / 2 - cu[1])))
        lx, lz = _LEFT_OF[r['wall']]
        seq = [(cl, y) for cl in order for y in rows_up]
        if high == 3:
            seq += [(cl, low) for cl in order]
        colrec = {id(cl): dict(cells=cl, bay=b, chests={}, ring='outer') for cl in order}
        for sec, (cl, y) in enumerate(seq, 1):
            s = u1_slot(n, bays[b - 1], sec)
            info[{'sheet': 'sheet', 'extra': 'extra', 'stair': 'open_stair'}[s['kind']]] += 1
            for u, v in cl:
                w.put(u, y, v, 'chest', facing=r['face'])
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            if y == C:                                            # band frame, left cell
                fa, fy, ff = left, C + BAND_UP, r['wall']
            elif y == C + 1:                                      # band frame, right cell
                fa, fy, ff = right, C + BAND_UP, r['wall']
            else:                                                 # bottom: on the strip's riser
                fa = (left[0] + r['into'][0], left[1] + r['into'][1])
                fy, ff = low, _DIRN[r['into']]
            w.put(fa[0], fy, fa[1], 'item_frame', open=True, facing=ff)
            info['frames'] += 1
            info['chests'] += 1
            info['slots'] += 1
            s = dict(s, cells=cl, level=y, frame_at=fa, frame_y=fy, bay=b, ring='outer')
            colrec[id(cl)]['chests'][y] = s
            cells_by_bay[b]['slots'].append(s)
            info['slot_list'].append(s)
        cells_by_bay[b]['columns'] = [colrec[id(cl)] for cl in order]
    # inner ring (option): 1 spine, a 1-thick wall up to the band with chests 2 high both sides
    island, icols, ipil = [], [], []
    if inner:
        va, vm, vb = U1_SPINE_V
        u0, u1 = U1_SPINE_U
        for y in range(C, C + BAND_UP + 1):
            w.fill(u0, y, vm, u1, y, vm, P['frame'] if y == C + BAND_UP else P['wall'])
        k = 0
        for v, face, ff in ((va, '-z', '+z'), (vb, '+z', '-z')):
            cols, pil = u1_columns([(u, v) for u in range(u0, u1 + 1)], spacer)
            for u, vv in pil:
                for y in range(C, C + BAND_UP + 1):
                    w.put(u, y, vv, P['trim'])
            ipil += pil
            lx, lz = _LEFT_OF[ff]
            for cl in cols:
                rec = dict(cells=cl, bay=None, chests={}, ring='inner')
                left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                for y, fa in ((C, left), (C + 1, right))[:U1_INNER_HIGH]:
                    k += 1
                    for a, bb in cl:
                        w.put(a, y, bb, 'chest', facing=face)
                    w.put(fa[0], C + BAND_UP, fa[1], 'item_frame', open=True, facing=ff)
                    s = dict(code=f"{n}.in.{k}", short='Inner (if needed)',
                             title='Inner ring (if needed)', frame='—', kind='inner', cells=cl,
                             level=y, frame_at=fa, frame_y=C + BAND_UP, ring='inner')
                    rec['chests'][y] = s
                    island.append(s)
                    info['frames'] += 1
                    info['chests'] += 1
                    info['slots'] += 1
                    info['inner'] += 1
                icols.append(rec)
        info['slot_list'] += island
    info['island'] = island
    info['u1'] = dict(high=high, spacer=spacer, low=low, runs=runs, pillars=pillars,
                      strip=strip, steps=steps, inner_cols=icols, inner_pillars=ipil,
                      columns=[c for b in (1, 2, 3, 4) for c in cells_by_bay[b]['columns']])
    # copper chest + column + deposit + golem per bay
    for b in (1, 2, 3, 4):
        cu, cv = U1_CU[b]
        face = {1: '-z', 2: '+z', 3: '-x', 4: '-z'}[b]                # latch toward the room
        w.put(cu, C, cv, 'copper_chest', facing=face)
        col = drop(w, (cu, G - 1, cv), C)
        w.put(cu, G, cv, 'barrel')                                # deposit barrel, drop room
        fr = ((cu, G + 1, cv), None)                              # its item frame on the lid
        w.put(*fr[0], 'item_frame')
        gol = (U1_GOLEM[b][0], C, U1_GOLEM[b][1])
        w.put(*gol, 'copper_golem', facing='-x' if gol[0] > 7 else '+x')
        info['copper'] += 1
        info['golems'] += 1
        info['hoppers'] += len(col)
        info['col_hoppers'] += len(col)
        info['deposits'] += 1
        info['barrels'] += 1
        cells_by_bay[b].update(name=f"{n}.{b}", title=bays[b - 1]['name'], cu=(cu, C, cv),
                               col=col, deposit=(cu, G, cv), deposit_frame=fr[0], golem=gol,
                               targets=len(cells_by_bay[b]['slots']), codes=f"{n}.{b}",
                               door=info['door'])
        info['cells'].append(cells_by_bay[b])
    for u, v in ((4, 4), (11, 4), (4, 10), (11, 11)):             # lanterns
        w.put(u, C + CORNICE_UP, v, 'lantern', hanging=True)


def u1_drop_room(w, P, n, info):
    """Drop room bits of the one-room model: rail round the stair opening, the
    manual shelf, lanterns and (house 1) the furnace bank."""
    deposits = {cl['deposit'] for cl in info['cells']}
    for u in range(U1_STAIR_U[0], U1_STAIR_U[1] + 1):             # rail on the room side
        if (u, G, U1_STAIR_V - 1) not in deposits:
            w.put(u, G, U1_STAIR_V - 1, 'stone_brick_wall')
    shelf = []
    for v in range(U_SHELF_V[0], U_SHELF_V[1] + 1):
        for y in (G, G + 1):
            w.put(U_SHELF_U, y, v, 'barrel', axis='x')
            shelf.append((U_SHELF_U, y, v))
    info['barrels'] += len(shelf)
    info['shelf'] = shelf
    for p in ((6, G + CORNICE_UP, 9), (11, G + CORNICE_UP, 6), (8, G + CORNICE_UP, 4)):
        w.put(*p, 'lantern', hanging=True)
    if n == 1:
        cell_1 = info['cells'][0]
        bank = furnace_bank(w, (U_FORGE_U, G, U_FORGE_V0), along='+z', back='-x',
                            groups=U1_GROUPS, input_block='barrel', fuel_block='barrel')
        furn, blast = bank['groups']
        top = cell_1['col'][0]
        out = blast['outlet']
        assert out[1:] == top[1:] and out[0] > top[0], (out, top)
        hand = [(u, out[1], out[2]) for u in range(out[0], top[0], -1)]
        for p in hand:
            w.put(*p, 'hopper', facing='-x')
        w.put(*furn['outlet'], 'barrel')                          # flush in the floor
        info['forge'] = dict(bank=bank, handover=hand, barrel=furn['outlet'],
                             hoppers=bank['hoppers'] + len(hand),
                             barrels=bank['containers'] + 1)
        info['hoppers'] += info['forge']['hoppers']
        info['barrels'] += info['forge']['barrels']


def u_cellar_shell(w, P):
    """Perimeter ring in the plot's edge rows (cellar floor slab to ceiling
    slab), the 2-thick cellar floor slab and the ceiling slab: its lower row
    over the whole plot, its upper row (g-1) under the house footprint (over
    the yard and seam rows the ground's own top is the 2nd row)."""
    C = CELLAR
    r0, r1 = U_RING
    i0, i1 = r0 + 1, r1 - 1
    for y in range(C - 2, G - 1):
        mat = P['wall_base'] if y == C else P['wall']
        for a in (r0, r1):
            w.fill(r0, y, a, r1, y, a, mat)
            w.fill(a, y, r0, a, y, r1, mat)
    w.fill(i0, C - 2, i0, i1, C - 2, i1, P['slab'])              # cellar floor slab
    w.fill(i0, C - 1, i0, i1, C - 1, i1, P['floor'])
    w.fill(i0, G - 2, i0, i1, G - 2, i1, P['slab'])              # ceiling slab (lower row)
    w.fill(HOUSE_U0, G - 1, FRONT_V, HOUSE_U1, G - 1, BACK_V, P['floor'])


def u1_cellar(w, P, n, info, inner=False, high=U1_HIGH, spacer=U1_SPACER, shell=True):
    """The one-room golem cellar of house n on its own (no drop room above
    except the 4 deposit barrels and their frames at g): the ring and slabs
    (shell=True), the room (u1_room) and, 3 high, the ring taken down to the
    lowered slab. `info` needs the house_U keys (see new_u1_info). Used by
    house_U and by the workshop vaults (workshop_vault_kit.py)."""
    C = CELLAR
    r0, r1 = U_RING
    if shell:
        u_cellar_shell(w, P)
    u1_room(w, P, n, info, inner, high, spacer)
    if high == 3:                                                 # ring down to the lowered slab
        for a in (r0, r1):
            w.fill(r0, C - 3, a, r1, C - 3, a, P['wall'])
            w.fill(a, C - 3, r0, a, C - 3, r1, P['wall'])
    return info


def new_u1_info():
    """info dict for u1_cellar (as house_U(cells=1) starts it)."""
    info = new_info()
    info.update(sheet=0, extra=0, open_stair=0, slot_list=[], overflow=0, col_hoppers=0,
                model=1, inner=0)
    return info


def house_U(n, opt=OPT, cells=U_CELLS, inner=False, high=U1_HIGH, spacer=U1_SPACER):
    """House n, variant U: the drop room (ground storey, house walls as the
    quarter) over a golem cellar that fills the whole 16x16 plot inside one
    perimeter wall ring (USER), round a central corridor. cells=4: one cell
    per bay, 6 double chests each; cells=2: cell A = bays 1+2, cell B = bays
    3+4, 8 double chests each and barrel overflow walls (model 2 x 8);
    cells=1: one room behind one iron door, one bay's run of double-chest
    columns per wall (high = 2 or 3; spacer pillars between columns or not)
    and 4 copper chests / golems (one per bay); inner=True adds the optional
    inner ring (model one room)."""
    assert cells in (1, 2, 4)
    P = OPTIONS[opt]
    w = World()
    info = new_info()
    info.update(sheet=0, extra=0, open_stair=0, slot_list=[], overflow=0, col_hoppers=0,
                model=cells, inner=0)
    C = CELLAR
    i0, i1 = U_RING[0] + 1, U_RING[1] - 1
    u_cellar_shell(w, P)
    if cells == 1:                                                # model one room
        u1_cellar(w, P, n, info, inner, high, spacer, shell=False)
        walls(w, P, G - 1, WALL_TOP, base=G)
        w.fill(IN_U0, CEIL, FRONT_V + 1, IN_U1, CEIL + 1, BACK_V - 1, P['slab'])
        u1_drop_room(w, P, n, info)
        front_and_roof(w, P, n, info)
        return w, info
    for y in range(C, G - 2):                                     # cell walls + partitions
        mat = P['wall_base'] if y == C else P['wall']
        for u in U_CELLWALL_U:
            w.fill(u, y, i0, u, y, i1, mat)
        for a, b in U_CELL_U if cells == 4 else ():
            w.fill(a, y, U_PART_V[0], b, y, U_PART_V[1], mat)
    for v in (i0, i1):                                            # corridor ends marked
        w.fill(U_SPINE_U[0], C - 1, v, U_SPINE_U[1], C - 1, v, P['floor_line'])
    if cells == 2:
        u2_cells(w, P, n, info)
    for side, fb in sorted(U_BAY_AT, key=lambda k: U_BAY_AT[k]) if cells == 4 else ():
        bay_n = U_BAY_AT[(side, fb)]
        bay = ISLE[n]['bays'][bay_n - 1]
        g = u_cell_geom(side, fb)
        slots = []
        for s in u_slots(n, bay):
            p = g['pos'][s['sec']]
            for u, v in p['cells']:
                w.put(u, C, v, 'chest', facing=p['facing'])
                w.put(u, C + BAND_UP, v, P['frame'])              # frame band; C+1 stays AIR
                w.put(u, C + CORNICE_UP, v, P['trim'])
            fu, fv = p['frame_at']
            w.put(fu, C + BAND_UP, fv, 'item_frame', open=True, facing=p['frame_facing'])
            info['frames'] += 1
            info['chests'] += 1
            info['slots'] += 1
            info[{'sheet': 'sheet', 'extra': 'extra', 'stair': 'open_stair'}[s['kind']]] += 1
            slots.append(dict(s, cells=p['cells'], frame_at=p['frame_at']))
        info['slot_list'] += slots
        cell = u_cell_common(w, g, info, gol=(g['umid'], C, g['cu_v']),
                             lamps=(g['v0'] + 2 if fb == 0 else g['v1'] - 2,))
        cell.update(name=f"{n}.{bay_n}", bay=bay_n, title=bay['name'], slots=slots,
                    targets=len(slots), codes=f"{n}.{bay_n}")
        info['cells'].append(cell)
    for v in (3, 7, 12):                                          # corridor lights
        w.put(U_SPINE_U[1], C + CORNICE_UP, v, 'lantern', hanging=True)
    # player stair in the corridor: 5 treads g-2 (v 13) .. g-6 (v 9), climbing +v
    treads = []
    for i in range(5):
        p = (U_STAIR_U, G - 2 - i, U_STAIR_V[0] - i)
        w.clear(p[0], p[1] + 1, p[2], p[0], G - 1, p[2])
        w.put(*p, stairs_for_floor(P), facing='+z')
        if p[1] - C < 3:                                          # solid under the low treads
            for y in range(C, p[1]):
                w.put(p[0], y, p[2], P['wall'])
        treads.append(p)
    info['stair'] = treads

    # drop room (ground storey): walls g-1 .. g+5, ceiling slab, roof
    walls(w, P, G - 1, WALL_TOP, base=G)
    w.fill(IN_U0, CEIL, FRONT_V + 1, IN_U1, CEIL + 1, BACK_V - 1, P['slab'])
    deposits = {cl['deposit'] for cl in info['cells']}
    for v in range(U_STAIR_V[1], U_STAIR_V[0] + 1):               # rail round the opening
        for u in (U_STAIR_U - 1, U_STAIR_U + 1):
            if (u, G, v) not in deposits:
                w.put(u, G, v, 'stone_brick_wall')
    w.put(U_STAIR_U, G, U_STAIR_V[1] - 1, 'stone_brick_wall')
    info['landing'] = (U_STAIR_U, G, U_STAIR_V[0] + 1)
    shelf = []
    for v in range(U_SHELF_V[0], U_SHELF_V[1] + 1):               # small manual shelf
        for y in (G, G + 1):
            w.put(U_SHELF_U, y, v, 'barrel', axis='x')
            shelf.append((U_SHELF_U, y, v))
    info['barrels'] += len(shelf)
    info['shelf'] = shelf
    for p in ((4, G + CORNICE_UP, 9), (11, G + CORNICE_UP, 6), (8, G + CORNICE_UP, 4)):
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


def forge_U(w, cell_11):
    """Furnace bank on the drop-room floor of house 1, along the left wall.
    Output line in the top row of the floor slab (g-1). The blast furnaces'
    line runs to the front; 3 hand-over hoppers along v 4 push +u into the top
    of cell 1.1's hopper column, so iron, gold and copper ingots fall into
    copper chest 1.1. The furnaces' line runs to the back, into a barrel set
    flush in the floor."""
    bank = furnace_bank(w, (U_FORGE_U, G, U_FORGE_V0), along='+z', back='-x', groups=U_GROUPS,
                        input_block='barrel', fuel_block='barrel')
    blast, furn = bank['groups']
    top = cell_11['col'][0]
    out = blast['outlet']
    assert out[1:] == top[1:] and out[0] < top[0], (out, top)
    hand = [(u, out[1], out[2]) for u in range(out[0], top[0])]
    for p in hand:
        w.put(*p, 'hopper', facing='+x')
    w.put(*furn['outlet'], 'barrel')                          # flush in the floor
    return dict(bank=bank, handover=hand, barrel=furn['outlet'],
                hoppers=bank['hoppers'] + len(hand), barrels=bank['containers'] + 1)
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
    tot.update(sheet=0, extra=0, open_stair=0)
    deep = CELLAR - 3 if variant == 'U' else G - 3
    top_dirt = CELLAR - 3 if variant == 'U' else G - 2      # U: every plot is a cellar
    for x in range(SQ.QX):
        for z in range(SQ.QZ):
            w.fill(x, deep, z, x, top_dirt, z, 'dirt')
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
        if variant == 'U':                       # the house's own floor (and stair opening)
            for u in range(HOUSE_U0, HOUSE_U1 + 1):
                for v in range(FRONT_V, BACK_V + 1):
                    w.blocks.pop(SQ.to_world_block(n, u, G - 1, v), None)
        if n == roof_off:
            local.blocks = {p: b for p, b in local.blocks.items()
                            if p[1] <= G + cut_up or p in info['gates']}
        SQ.place(w, local, n)
        for k in ('chests', 'barrels', 'frames', 'slots', 'copper', 'golems', 'hoppers',
                  'iron_doors', 'buttons', 'deposits', 'sheet', 'extra', 'open_stair'):
            tot[k] += info.get(k, 0)
        if 'forge' in info:
            tot['forge'] = info['forge']
    for x in SQ.LANE_X:                          # drop-off barrels at the lane mouth
        for z in range(SQ.DROP_Z[0], SQ.DROP_Z[1] + 1):
            w.fill(x, G, z, x, G + 1, z, 'barrel')
            tot['barrels'] += 2
        w.put(x, G + 2, SQ.DROP_Z[0], 'lantern')
    return w, tot


def ground(w, info=None, cellar=False, margin=0):
    """Grass / gravel round a single house. cellar=True (U): earth beyond the
    plot's edges (margin columns either side in u), where the next plots start."""
    for u in range(-margin, MOD + margin):
        for v in range(MOD):
            inplot = 0 <= u < MOD
            inside = HOUSE_U0 <= u <= HOUSE_U1 and FRONT_V <= v <= BACK_V
            if (u, G - 1, v) not in w.blocks and not inside:
                w.put(u, G - 1, v, 'gravel' if inplot and v < FRONT_V else 'grass_block')
            if cellar and not inplot:
                w.fill(u, CELLAR - 3, v, u, G - 2, v, 'dirt')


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
    EXPLODE rows off the cellar, roof off; the cellar walls cut 2 rows high
    (doors whole), the frame band, item frames and inner buttons kept, the
    front and left ring opened; dashed lines join the hopper columns and the
    stair."""
    w, info = house_U(n)
    E = EXPLODE
    out = World()
    treads = set(info['stair'])
    cols = {p for cl in info['cells'] for p in cl['col']} | treads
    band = {'item_frame', BUTTON, OPTIONS[OPT]['frame']}
    for (u, y, v), b in w.blocks.items():
        if b.name == ROOF_MAT or y > G + CLEAR - 1:
            continue
        if y <= G - 3 or (u, y, v) in treads:            # cellar
            if (v == U_RING[0] or u == U_RING[0]) and y > CELLAR - 1:
                continue
            if y > CELLAR + 1 and (u, y, v) not in cols and not (    # walls cut 2 high;
                    y == CELLAR + BAND_UP and b.name in band):           # band, frames,
                continue                                                 # columns kept
            out.blocks[(u, y, v)] = b
        else:                                            # drop room + floor slab, lifted
            if (v == FRONT_V or u == HOUSE_U0) and y >= G and (u, y, v) not in info['gates']:
                continue
            out.blocks[(u, y + E, v)] = b
    c1, c2, c3, c4 = info['cells']
    fg = info['forge']
    bk = fg['bank']
    bl, _ = bk['groups']
    up = lambda p, dx=.5, dy=.5, dz=.5: (p[0] + dx, p[1] + E + dy, p[2] + dz)   # noqa: E731

    def cell_t(cl):
        return f"Cell {cl['name']} {cl['title']}: 6 double chests, 1 golem"
    labels = [
        L('Deposit barrel, cell 1.1 (frame shows what goes in)', up(c1['deposit'], dz=0),
          'left'),
        L('Furnace bank (house 1): 4 blast furnaces + 4 furnaces', up(bk['at'](2), dx=1), 'left'),
        L('Blast output -> 3 hand-over hoppers in the floor -> cell 1.1 column',
          up(fg['handover'][1], dy=1, dz=0), 'left'),
        L('Deposit barrel, cell 1.2', up(c2['deposit'], dx=0), 'left'),
        L('Copper input chest + hopper column, cell 1.1', c(c1['cu'], dz=0, dy=.4), 'left'),
        L(cell_t(c1), c(c1['golem'], dy=1.6), 'left'),
        L('Iron door + blackstone buttons, cell 1.1', c(c1['door']['door'], dx=1, dy=1.2),
          'left'),
        L(cell_t(c2), c(c2['golem'], dy=1.6), 'left'),
        L('Stair opening, railed; landing at the back', up((U_STAIR_U - 1, G, 12), dy=1),
          'right'),
        L('Input barrels: ores (front) / other (back)', up(bl['input'], dy=1), 'right'),
        L('Manual shelf: 8 barrels (golems ignore barrels)', up(info['shelf'][-1], dx=0),
          'right'),
        L('Deposit barrel, cell 1.4', up(c4['deposit'], dz=0, dy=.8), 'right'),
        L('Deposit barrel, cell 1.3', up(c3['deposit'], dz=0, dy=.8), 'right'),
        L('Drop room at g, lifted for the view', up((12, G - 1, 5), dy=1), 'right'),
        L('Stair: 5 treads g-2 .. g-6 in the corridor', c(info['stair'][1], dy=1), 'right'),
        L(cell_t(c4), c(c4['golem'], dy=1.6), 'right'),
        L('Corridor, 2 wide: all 4 iron doors open onto it', (8.5, CELLAR, 2.5), 'right'),
        L(cell_t(c3), c(c3['golem'], dy=1.6), 'right'),
        L('Perimeter wall ring, plot edge rows 0 and 15 (front + left cut to the floor)',
          (12.5, CELLAR - 1, 0), 'right'),
        L('Copper input chest + column, cell 1.3', c(c3['cu'], dx=0, dz=0, dy=.4), 'right'),
    ]

    def overlay(d, to_px, scale):
        for cl in info['cells']:
            u, _, v = cl['cu']
            dashed(d, to_px((u + .5, G - 2 + E, v + .5)), to_px((u + .5, G - 2, v + .5)))
        t = info['stair'][0]
        dashed(d, to_px((t[0] + .5, G - 1 + E, t[2] + .5)), to_px((t[0] + .5, G - 1, t[2] + .5)))

    render(out, iso('front-left', pitch=52), f'{OUT}_U_house_cut.png', labels=labels,
           style=STYLE, scale=CUT_SCALE, overlay=overlay,
           title=f'Variant U (underground), house {n} ({ISLE[n]["name"]}): drop room at g lifted '
                 f'{E} rows off the full-plot golem cellar at g-6 (cellar walls cut 2 high)',
           note='The cellar fills the whole 16 x 16 plot inside one perimeter wall ring: 4 cells, '
                'one per bay, round a 2-wide corridor. Dashed lines: where the parts meet.\nEach '
                'deposit barrel sits on a 5-hopper column (2 in the floor slab, 3 in the cell wall) '
                'that ends in the cell\'s copper input chest. Iron doors (button only) keep the '
                'golems in; the drop room holds barrels and hoppers only.')
    return info


def u_section(n=1):
    """Section across house n at v 4: the front cells' copper chests and hopper
    columns, the blast-furnace hand-over and the perimeter ring both sides."""
    w, info = house_U(n)
    M = 2
    ground(w, cellar=True, margin=M)
    c1, _, c3, _ = info['cells']
    fg = info['forge']
    zc = c1['cu'][2]
    z = zc                                                   # labels on the cut face
    C = CELLAR
    labels = [
        L('Deposit barrel, cell 1.1 (drop room floor, g)', (6.5, G + .5, z), 'left'),
        L('Furnace bank: blast furnace at g (behind the cut)', (U_FORGE_U + .5, G + .5, zc + 1),
          'left'),
        L('Hand-over hoppers (g-1): blast output -> column top', (4.5, G - .5, z), 'left'),
        L('Hoppers in the 2-thick floor slab (g-1, g-2)', (6.5, G - 1.5, z), 'left'),
        L('Hoppers in the cell wall (g-3 .. g-5)', (6.5, C + 2.5, z), 'left'),
        L('Copper input chest, cell 1.1 (g-6)', (6.5, C + .4, z), 'left'),
        L('Cell 1.1: end-wall chest 1.1.6, frame band over it', (1.5, C + .5, z), 'left'),
        L('Perimeter wall, plot edge row u 0', (.5, C + 1.5, z), 'left'),
        L('Cellar floor slab, 2 thick (g-8, g-7)', (3.5, C - 1.5, z), 'left'),
        L('Next plot: its own cellar behind its own ring (earth drawn)', (-1, C + 1, z),
          'left'),
        L('Deposit barrel, cell 1.3', (9.5, G + .5, z), 'right'),
        L('Stair up to the drop room (corridor, behind)', (7.5, C + 3.5, U_STAIR_V[0] - 1),
          'right'),
        L('Corridor, 2 wide, 4 clear rows (g-6 .. g-3)', (8.5, C + 1.5, z), 'right'),
        L('Copper input chest, cell 1.3', (9.5, C + .4, z), 'right'),
        L('Copper golem, cell 1.3', (12.5, C + .5, z), 'right'),
        L('Item frame on the frame band (g-4), air under it', (13.5, C + 2.5, z), 'right'),
        L('Drop room floor = cellar ceiling, 2 thick', (11.5, G - 1, z), 'right'),
        L('Manual shelf barrels (drop room, behind)', (U_SHELF_U + .5, G + 1.5,
                                                         U_SHELF_V[0]), 'right'),
        L('Perimeter wall, plot edge row u 15', (15.5, C + 1.5, z), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}_U_section.png',
           clip={'z': (zc, None), 'y': (None, G + CLEAR - 1)}, labels=labels,
           style=STYLE, scale=round(1.6 * SECTION_SCALE), ruler=True, grid=True,
           ruler_vfmt=lambda y: 'g' if y == G else f'g{y - G:+d}',
           ruler_vtitle='rows relative to the ground level g',
           title=f'Variant U, house {n}: section across the plot at v {zc} through the copper '
                 'chests of cells 1.1 and 1.3 (deposit barrel -> 5 hoppers -> copper chest)',
           note='The cellar takes the whole plot: 14 x 14 inside one ring (u 0 and u 15 here). '
                'Each column is 5 hoppers: 2 in the 2-thick floor, 3 hidden in the cell wall; a '
                'hopper on a chest is fine.\nThe blast furnaces\' output line (in the floor, '
                'behind the cut) ends in 3 hand-over hoppers that push into the top of cell 1.1\'s '
                'column. (Cut below the drop room ceiling.)')


def u_quarter():
    """The quarter with the front row (houses 1 and 5) opened down to the
    cellars: everything over g-5 is lifted off those two plots, so both full-
    plot cellars show, and the cut face of the next row shows ring meeting ring."""
    w, tot = quarter('U')
    keep = CELLAR + 1
    w.blocks = {p: b for p, b in w.blocks.items()
                if p[2] < 2 * MOD and (p[2] >= MOD or p[1] <= keep)}   # front 2 rows drawn
    I = ISLE
    labels = [L(f"{n}  {I[n]['name']} (drop room over its cellar)",
                SQ.to_world(n, 7.5, WALL_TOP + 5, 8.5), side)
              for n, side in ((SQ.LEFT_COL[1], 'left'), (SQ.RIGHT_COL[1], 'right'))]
    h1 = lambda u, v, dy=0: SQ.to_world(1, u, CELLAR + dy, v)    # noqa: E731
    h5 = lambda u, v, dy=0: SQ.to_world(5, u, CELLAR + dy, v)    # noqa: E731
    labels += [
        L('House 1 cellar (Ores, Copper & Redstone): 4 cells, house lifted off',
          h1(3, 11, 1), 'left'),
        L('Copper chest 1.1 under its hopper column', h1(6.5, 4.5, 1), 'left'),
        L('Stair in the corridor, up to the drop room', SQ.to_world(1, U_STAIR_U + .5, CELLAR + 2, U_STAIR_V[1] + 1.5),
          'left'),
        L('Perimeter ring of house 1 (plot edge)', h1(.5, 8, 2), 'left'),
        L('Next plot (house 2): its own ring, slab and drop room over it',
          SQ.to_world(2, 4, CELLAR + 1, 4), 'left'),
        L('Ring + ring under the lane: cellars 1 and 5 share no space', (MOD, CELLAR + 2, 6),
          'right'),
        L('House 5 cellar (Farming & Ocean)', h5(12, 3.5, 1), 'right'),
        L('Iron door + blackstone buttons, cell 5.3', h5(9, 2.5, 1.5), 'right'),
    ]
    render(w, iso('front-left', yaw=30, pitch=46), f'{OUT}_U_quarter.png',
           labels=labels, style=STYLE, scale=U_QUARTER_SCALE,
           title='Variant U: front of the storage quarter, houses 1 and 5 lifted off their '
                 'full-plot golem cellars (rows 3-4 of the quarter not drawn)',
           note=f'2 x 4 plots (32 x 64). Ground: 8 drop rooms (one per isle). Under each plot a '
                f'cellar at g-6 fills the whole 16 x 16 inside its own perimeter ring.\n'
                f'{count_note(tot)}. Every house has the same cellar.')
    return tot


def _slot_box(d, to_px, y, s, col, f_code, ink=(30, 30, 34, 255)):
    from storage_vault import fit_text
    us = [u for u, _ in s['cells']]
    vs = [v for _, v in s['cells']]
    a = to_px((min(us), y, max(vs) + 1))
    b = to_px((max(us) + 1, y, min(vs)))
    x0, y0, x1, y1 = min(a[0], b[0]) + 3, min(a[1], b[1]) + 3, max(a[0], b[0]) - 3, \
        max(a[1], b[1]) - 3
    grey = s['kind'] != 'sheet' and s['frame'] == '—'
    d.rounded_rectangle([x0, y0, x1, y1], 6,
                        fill=(255, 255, 255, 225) if not grey else (240, 238, 232, 215),
                        outline=col + (255,), width=2)
    d.text((x0 + 5, y0 + 3), s['code'], font=f_code, fill=col + (255,) if sum(col) > 200 else ink)
    fn, lines = fit_text(d, s['short'], x1 - x0 - 10, sizes=(15, 14, 13, 12))
    for i, t in enumerate(lines[:5]):
        d.text((x0 + 5, y0 + 26 + 17 * i), t, font=fn,
               fill=ink if not grey else (110, 108, 104, 255))


def u_cellar_plan(n=1):
    """Top-down of house n's cellar, cut through the chest row (g-6): the ring,
    the 4 cells with every slot code, doors, copper chests under their hopper
    columns, the corridor and the stair."""
    from storage_vault import _hex
    from blockrender.render import font
    w, info = house_U(n)
    C = CELLAR
    treads = set(info['stair'])
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if p[1] <= C or p in treads}
    col = _hex(ISLE[n]['color'])
    f_code, f_cell = font(17), font(17)

    def draw(d, to_px, scale):
        for cl in info['cells']:
            a = to_px((cl['u0'], C + 1, cl['v1'] + 1))
            b = to_px((cl['u1'] + 1, C + 1, cl['v0']))
            d.rectangle([a, b], outline=col + (255,), width=5)
            for s in cl['slots']:
                _slot_box(d, to_px, C + 1, s, col, f_code)
            # cell caption in the aisle
            cx, cy = to_px((cl['umid'] + .5 + (.5 if cl['side'] == 0 else -.5), C + 1,
                            cl['cu_v'] + (-1.5 if cl['fb'] == 0 else 1.5) + .5))
            lines = [f"Cell {cl['name']}", cl['title'], '6 double chests']
            bw = max(d.textlength(t, font=f_cell) for t in lines) + 16
            bh = 8 + 21 * len(lines)
            d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 6,
                                fill=col + (235,), outline=(255, 255, 255, 255), width=2)
            for i, t in enumerate(lines):
                d.text((cx - bw / 2 + 8, cy - bh / 2 + 4 + 21 * i), t, font=f_cell,
                       fill=(255, 255, 255, 255))
            # hopper column marker on the copper chest
            u, _, v = cl['cu']
            p = to_px((u + .5, C + 1, v + .5))
            r = scale * .36
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=(30, 30, 34, 255),
                      width=4)
            d.text((p[0] - 7, p[1] - 12), 'H', font=font(20), fill=(30, 30, 34, 255))
        for i, t in enumerate(info['stair']):                     # tread heights
            p = to_px((t[0] + .5, t[1] + 1, t[2] + .5))
            txt = f'g{t[1] + 1 - G:+d}'
            tw = d.textlength(txt, font=font(16))
            d.rounded_rectangle([p[0] - tw / 2 - 4, p[1] - 12, p[0] + tw / 2 + 4, p[1] + 12], 4,
                                fill=(30, 30, 34, 220))
            d.text((p[0] - tw / 2, p[1] - 10), txt, font=font(16), fill=(255, 255, 255, 255))

    c1, c2, c3, c4 = info['cells']
    t2 = info['stair'][1]
    labels = [
        L('Perimeter wall ring, plot edge rows 0 and 15 (USER)', (.5, C + 1, 9.5), 'left'),
        L('Iron door + blackstone buttons (cell 1.1)', c(c1['door']['door'], dy=1), 'left'),
        L('H = copper input chest under its hopper column (1.1)', c(c1['cu'], dy=1), 'left'),
        L('Copper golem (one per cell)', c(c2['golem'], dy=1), 'left'),
        L('Partition, 2 thick, between front and back cells', (3.5, C + 1, 8), 'left'),
        L('Iron door (cell 1.2): opens under the stair', c(c2['door']['door'], dy=1), 'left'),
        L('Front: the lane is overhead (yard rows v 0..1)', (4.5, C + 1, .5), 'left'),
        L('Corridor, 2 wide (u 7..8), v 1..14', (8.5, C + 1, 6.5), 'right'),
        L('Stair: 5 treads (tags = step tops), up to the drop room', (t2[0] + .85, t2[1] + 1,
                                                                    t2[2] + .5), 'right'),
        L('Landing in the drop room at g (v 14), over here', (7.5, C + 1, 14.5), 'right'),
        L('H = copper input chest + column (cell 1.3)', c(c3['cu'], dy=1), 'right'),
        L('Iron door + buttons (cell 1.4)', c(c4['door']['door'], dy=1), 'right'),
        L('Cell wall, 1 thick: doors, copper chests, columns', (9.5, C + 1, 7.5), 'right'),
    ]
    render(pw, ortho('top'), f'{OUT}_U_cellar_plan.png', labels=labels, style=STYLE,
           scale=PLAN_SCALE, overlay=draw,
           title=f'Variant U, house {n} ({ISLE[n]["name"]}): cellar plan at g-6, cut through the '
                 'chest row (front at the bottom)',
           note='The cellar fills the whole 16 x 16 plot inside one 1-thick ring (rows 0 and 15): '
                '14 x 14 inside. 4 cells, one per bay, 6 double chests each (4 sheet slots + 2 '
                'extra, sec 5/6), all golem-sorted.\nEvery chest: air above it, item frame on the '
                'band at g-4. 1.1.5 takes the copper ingots from the forge. Slot boxes sit on the '
                'chests they name.')


def u_cellar_plan_quarter():
    """Top-down of the whole quarter at the cellar level: 8 isolated cellars."""
    from storage_vault import _hex
    from blockrender.render import font
    w, tot = quarter('U')
    C = CELLAR
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if p[1] <= C}
    f_b = font(17)

    def draw(d, to_px, scale):
        for n in SQ.LEFT_COL + SQ.RIGHT_COL:
            I = ISLE[n]
            colr = _hex(I['color'])
            a = to_px(SQ.to_world(n, 0, C + 1, 0))
            b = to_px(SQ.to_world(n, MOD, C + 1, MOD))
            box = [min(a[0], b[0]) + 2, min(a[1], b[1]) + 2, max(a[0], b[0]) - 2,
                   max(a[1], b[1]) - 2]
            d.rectangle(box, outline=(255, 255, 255, 255), width=10)
            d.rectangle(box, outline=colr + (255,), width=6)
            cx, cy = to_px(SQ.to_world(n, 8, C + 1, 4.5))      # front half of the corridor
            title = f"{n}  {I['name']}"
            bw = d.textlength(title, font=f_b) + 20
            d.rounded_rectangle([cx - bw / 2, cy - 17, cx + bw / 2, cy + 17], 8,
                                fill=colr + (240,), outline=(255, 255, 255, 255), width=2)
            d.text((cx - bw / 2 + 10, cy - 12), title, font=f_b, fill=(255, 255, 255, 255))

    labels = [
        L('Ring + ring = 2-thick seam: cellars 1 and 2 share no space',
          SQ.to_world(1, MOD, C + 1, 12), 'left'),
        L('Each cellar: 4 golem cells round a 2-wide corridor', SQ.to_world(2, 3, C + 1, 4),
          'left'),
        L('Stair up to its own drop room (one per house)', SQ.to_world(3, 7.5, C + 1, 9.5),
          'left'),
        L('Front of the quarter (lane mouth overhead)', (8, C + 1, .5), 'left'),
        L('Under the lane: the yard rows of facing plots, ring against ring',
          (MOD, C + 1, 2 * MOD + 2.5), 'right'),
        L('Copper input chest under its hopper column (32 in all)',
          SQ.to_world(6, 9.5, C + 1, 4.5), 'right'),
        L('Back edge of the quarter', (24, C + 1, SQ.QZ - .5), 'right'),
    ]
    render(pw, ortho('top'), f'{OUT}_U_cellar_plan_quarter.png', labels=labels, style=STYLE,
           scale=QPLAN_SCALE, overlay=draw,
           title='Variant U: cellar level (g-6) of the whole quarter: 8 isolated full-plot cellars',
           note=f'Each plot\'s cellar fills its 16 x 16 inside its own ring wall; neighbours meet '
                f'ring to ring, so no cellar shares space with another.\n'
                f'{tot["slots"]} golem double chests, {tot["copper"]} copper chests, '
                f'{tot["golems"]} golems, {tot["iron_doors"]} iron doors. Left of the lane isles '
                '1-4, right 5-8, front to back.')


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
    u_cellar_plan()
    u_cellar_plan_quarter()
    s_house_cut()
    s_section()


if __name__ == '__main__':
    main()
