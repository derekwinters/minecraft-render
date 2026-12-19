"""Small bank: one plot (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
ONE 16 x 16 plot (one chunk; the user's Realm runs a 4-chunk simulation
distance): everything above grade stands on the plot's usable 12 x 12
(x, z 2..13) inside the 2-block gravel lane border.

  * MASSING: a three-storey stone block 10 x 10 (walls x 3..12, z 3..12) on a
    deepslate-brick plinth, with a square tower 3 x 3 on every corner
    (x 2..4 / 11..13, z 2..4 / 11..13) standing one block proud of both
    faces and rising past the parapet to crenellated tops. Between the two
    front towers a giant order of two polished-diorite columns (two storeys
    tall) carries an entablature: a "distyle in antis" front.
  * GROUND FLOOR (walking Y 94, up a step from the lane): the banking hall.
    On its west side the TRADING DESK: a stone screen with two teller
    windows; behind each a villager stands in a sealed pocket beside its
    job block (a librarian's lectern for enchanted books, a toolsmith's
    smithing table for diamond tools), both sell for emeralds. On the east
    side DISPLAY CASES: item frames on stone plinths under the barred
    windows. A straight stair of 6 treads along the back wall.
  * FIRST FLOOR (Y 100): LESSER VALUABLES AND STORAGE: chests, barrels and
    shulker boxes along the walls (iron, gold, lapis, redstone, food, ...)
    with item-frame labels, and the COUNTING ROOM: a table with coins
    (gold and emeralds in frames), chairs, a ledger lectern. A second stair
    of 6 treads, the other way, to the top floor.
  * TOP FLOOR (Y 106): THE VAULT (high value) over the portico, behind a
    deepslate-brick wall and the REDSTONE-LOCKED VAULT DOOR (two iron doors
    either side of an iron pier; the lever on the pier is the lock):
    diamond, emerald, gold and netherite blocks, ancient debris, a beacon on
    its base, shulker boxes and an ender chest; elytra, totems, enchanted
    books and a nether star in frames. No windows.
  * Flat roof with a coped parapet; the towers crenellated above it.

The PLOT FRAME: x, z 0..15 from the plot's north-west corner. x runs left ->
right along the front (east in game), y is up (world Y: walking level 93 on
the pad, the bank's ground floor Y 94 on its podium), z runs INTO the plot
(south in game): the door faces north onto the front lane.

Sources: the plot, its border and the walking level Y 93 are the user's plot
rules (USER); vault upstairs and lesser valuables below it are the user's
brief (USER); every size is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_common as B                               # noqa: E402
from bank_common import frame                         # noqa: E402
from bank_common import PLOT, BORDER, GROUND, PODIUM  # noqa: E402,F401
from blockrender import World                         # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'bank_small'
USABLE = (BORDER, PLOT - 1 - BORDER)   # USER: usable x, z 2..13 (12 x 12): everything above grade stays inside

# ---------------------------------------------------------------- massing
X0, X1 = 3, 12          # ESTIMATE: body walls x 3..12 (10 wide)
Z0, Z1 = 3, 12          # ESTIMATE: body walls z 3..12 (10 deep); front wall z 3 between the front towers
TOWER = 3               # ESTIMATE: corner towers 3 x 3, one proud of both faces (x 2..4 / 11..13, z 2..4 / 11..13)
TOWERS = ((2, 2), (11, 2), (2, 11), (11, 11))   # COUNT: north-west corner of each tower
F0 = GROUND + PODIUM    # COUNT: ground floor walking level Y 94
STOREY = 6              # USER (style): floors 2 thick, 4 clear rows: a storey rises 6
SLAB = 2                # USER (style): floor slabs 2 thick
F1 = F0 + STOREY        # COUNT: first floor Y 100
F2 = F1 + STOREY        # COUNT: top floor (the vault) Y 106
ROOF = F2 + STOREY      # COUNT: roof surface Y 112 (roof slab Y 110..111)
PARAPET_ROWS = 1        # ESTIMATE: parapet Y 112, coping slab on it
TOWER_TOP = ROOF + 4    # ESTIMATE: tower masonry to Y 116, merlons Y 117
INSIDE = (X0 + 1, X1 - 1, Z0 + 1, Z1 - 1)   # COUNT: interior x 4..11, z 4..11 (corner cells are tower piers)

# ---------------------------------------------------------------- the front (portico)
COLUMNS = (6, 9)        # ESTIMATE: two diorite columns at z 2 between the front towers
COL_Z = Z0 - 1          # COUNT: columns and steps on z 2
CAPITAL_Y = F2 - 3      # ESTIMATE: capitals Y 103: the shafts Y 94..102 span the two lower storeys (giant order)
ENTABLATURE_Y = CAPITAL_Y + 1   # COUNT: entablature Y 104..105 on the columns, level with the vault floor
STEPS = (5, 7, 8, 10)   # COUNT: step cells (stairs at Y 93) between and beside the columns
DOOR_X = (7, 8)         # ESTIMATE: double door, 2 wide, in the front wall (z 3)

# ---------------------------------------------------------------- stairs (straight, switchback)
# flight A: ground -> first floor along the back wall z 11, rising east (+x)
FLIGHT_A = tuple((x, F0 + k, Z1 - 1, '+x') for k, x in enumerate(range(5, 11)))   # ESTIMATE: x 5..10, Y 94..99
# flight B: first floor -> vault floor along z 10, rising west (-x)
FLIGHT_B = tuple((x, F1 + k, Z1 - 2, '-x') for k, x in enumerate(range(9, 3, -1)))  # ESTIMATE: x 9..4, Y 100..105
ARRIVE_F1 = (10, Z1 - 2)   # COUNT: the first-floor cell at the head of flight A
ARRIVE_F2 = (4, Z1 - 3)    # COUNT: the vault-floor cell at the head of flight B

# ---------------------------------------------------------------- ground floor: trading desk, display cases
SCREEN = (4, 6, 4, 9)   # ESTIMATE: the trading desk screen block x 4..6, z 4..9 (face x 6 to the hall)
TELLERS = ((5, 'lectern', 'enchanted_book'), (8, 'smithing', 'diamond'))   # ESTIMATE: (z, job block, item shown)
#   each teller: the villager at x 5 in a pocket walled 2 high, its job block at x 4, the counter at x 6
#   (Y 94), the teller window over it (Y 95), a lintel rail along the desk (Y 96): the villager cannot jump
#   the counter (it would need 2 clear rows over it) nor the 2-high walls round it
CASES = ((11, 6, 'diamond'), (11, 7, 'emerald'), (11, 8, 'gold_ingot'), (11, 9, 'enchanted_book'))  # ESTIMATE
HALL_LANTERNS = ((8, 6), (8, 9))   # ESTIMATE: lanterns hung from the hall ceiling

# ---------------------------------------------------------------- first floor: storage and counting room
COUNT_TABLE = (6, 8, 6, 7)       # ESTIMATE: counting table x 6..8, z 6..7 (top-half spruce slabs)
LEDGER = (5, 5)                  # ESTIMATE: ledger lectern
STORE_FRONT = range(5, 11)       # ESTIMATE: chests and barrels along the front wall (z 4), x 5..10
STORE_EAST = range(5, 10)        # ESTIMATE: shulker boxes and barrels along the east wall (x 11), z 5..9
F1_LANTERNS = ((7, 6), (9, 9))   # ESTIMATE: lanterns hung from the first-floor ceiling

# ---------------------------------------------------------------- vault floor
VAULT_WALL_Z = 8        # ESTIMATE: the vault's wall along x at z 8 (vault z 4..7 over the portico)
VAULT_PIER_X = 8        # ESTIMATE: vault door pier x 8, iron doors x 7 and 9
VAULT_ROWS = 4          # COUNT: vault clear rows Y 106..109


def in_plot(x, z):
    return 0 <= x < PLOT and 0 <= z < PLOT


def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def tower_cells():
    return {(tx + i, tz + j) for tx, tz in TOWERS for i in range(TOWER) for j in range(TOWER)}


def footprint():
    """(x, z) of everything the building stands on above the pad."""
    body = {(x, z) for x in range(X0, X1 + 1) for z in range(Z0, Z1 + 1)}
    front = {(x, COL_Z) for x in range(X0 + 2, X1 - 1)}
    return body | tower_cells() | front


def treads():
    return FLIGHT_A + FLIGHT_B


def stair_clear():
    return {(x, y + dy, z) for x, y, z, _ in treads() for dy in range(1, B.HEADROOM + 1)}


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    podium(c)
    walls(c)
    towers(c)
    portico(c)
    floors(c)
    stairs(c)
    ground_floor(c)
    first_floor(c)
    door = vault_floor(c)
    roof(c)
    st.weather(w)
    walk = walk_check(w)
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=treads())
    return w, info


def terrain(c):
    """The plot's pad layer (y GROUND - 1): grass on the usable 12 x 12, the
    gravel lane in the 2-block border."""
    for x in range(PLOT):
        for z in range(PLOT):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def podium(c):
    """The podium under the whole footprint: deepslate bricks at Y 92..93
    (the pad row taken), polished-andesite hall floor with diorite lines
    inside; the steps up from the lane."""
    for x, z in footprint():
        c.put(x, GROUND - 1, z, 'plinth')
        c.put(x, GROUND, z, 'plinth')
    x0, x1, z0, z1 = INSIDE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, F0 - 1, z, 'hall_line' if (x + z) % 4 == 0 else 'hall_floor')
    for x in STEPS:
        c.put(x, GROUND, COL_Z, 'step', facing='+z', half='bottom')
    for x in DOOR_X:
        c.put(x, F0 - 1, Z0, 'hall_floor')               # threshold


def walls(c):
    """Stone-brick walls y 94..111 on the plinth: a deepslate-brick band at
    each floor slab, polished-andesite quoins at the reentrant corners,
    barred windows on the ground and first floors (none on the vault floor),
    the front door."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if not (x in (X0, X1) or z in (Z0, Z1)):
                continue
            for y in range(F0, ROOF):
                role = 'accent_b' if y in (F1 - SLAB, F2 - SLAB, ROOF - SLAB) else 'wall'
                c.put(x, y, z, role)
    # barred windows: 2 rows, iron bars, polished-andesite sills
    for fl in (F0, F1):
        for z in (7, 8):
            for x in (X0, X1):
                for y in (fl + 1, fl + 2):
                    c.put(x, y, z, 'bars')
                c.put(x, fl, z, 'quoin')
        for x in (7, 8):
            for y in (fl + 1, fl + 2):
                c.put(x, y, Z1, 'bars')
            c.put(x, fl, Z1, 'quoin')
    for x in DOOR_X:                                         # first-floor window over the door, behind the columns
        for y in (F1 + 1, F1 + 2):
            c.put(x, y, Z0, 'bars')
    c.door(DOOR_X[0], F0, Z0, 'door', facing='-z', hinge='left')
    c.door(DOOR_X[1], F0, Z0, 'door', facing='-z', hinge='right')
    c.put(DOOR_X[0], F0 + 2, Z0, 'feature')
    c.put(DOOR_X[1], F0 + 2, Z0, 'feature')


def towers(c):
    """Four solid corner towers 3 x 3 from the plinth to Y 116, a deepslate
    band at each floor and under the top, slit windows, crenellated tops
    (corner merlons Y 117)."""
    for tx, tz in TOWERS:
        for i in range(TOWER):
            for j in range(TOWER):
                x, z = tx + i, tz + j
                for y in range(F0, TOWER_TOP + 1):
                    role = 'accent_b' if y in (F1 - SLAB, F2 - SLAB, ROOF - SLAB, TOWER_TOP) else 'wall'
                    if (i, j) != (1, 1) and (i in (0, 2) and j in (0, 2)) and y < TOWER_TOP:
                        role = 'quoin' if (y - F0) % 2 == 0 else role   # long-and-short quoins
                    c.put(x, y, z, role)
                if (i, j) != (1, 1) and (i in (0, 2) and j in (0, 2)):
                    c.put(x, TOWER_TOP + 1, z, 'wall')         # corner merlons
                    c.put(x, TOWER_TOP + 2, z, 'coping', half='bottom')
        # slits on the outer faces of the upper tower
        cx, cz = tx + 1, tz + 1
        fx = tx if tx < X0 + 1 else tx + 2
        fz = tz if tz < Z0 + 1 else tz + 2
        for y in (ROOF + 1, ROOF + 2):
            c.put(cx, y, fz, 'bars')
            c.put(fx, y, cz, 'bars')


def portico(c):
    """Two polished-diorite columns (giant order, Y 94..102) on chiseled bases,
    chiseled capitals (Y 103), the entablature over the front (Y 104 deepslate
    band, Y 105 stone bricks) from tower to tower, a cornice of upside-down
    stairs above, lanterns under the entablature."""
    for x in COLUMNS:
        c.put(x, GROUND, COL_Z, 'column_base')
        for y in range(F0, CAPITAL_Y):
            c.put(x, y, COL_Z, 'column')
        c.put(x, CAPITAL_Y, COL_Z, 'capital')
    for x in range(X0 + 2, X1 - 1):
        c.put(x, ENTABLATURE_Y, COL_Z, 'accent_b')
        c.put(x, ENTABLATURE_Y + 1, COL_Z, 'wall')
        c.put(x, ENTABLATURE_Y + 2, COL_Z, 'cornice', facing='+z', half='bottom')
    for x in (X0 + 2, X1 - 2):
        c.put(x, ENTABLATURE_Y - 1, COL_Z, 'lantern', hanging=True)


def floors(c):
    """2-thick floor slabs for the first floor, the vault floor and the roof
    (stone bricks), holes where the stairs climb through."""
    x0, x1, z0, z1 = INSIDE
    for fl in (F1, F2, ROOF):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(fl - SLAB, fl):
                    c.put(x, y, z, 'floor' if y == fl - 1 else 'wall')
    for p in stair_clear():
        c.remove(*p)


def stairs(c):
    """Flight A (x 5..10 along z 11, up east) and flight B (x 9..4 along
    z 10, up west), stone-brick stairs, solid stone under flight B's
    treads where they stand on the first floor."""
    for x, y, z, f in treads():
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
    for p in stair_clear():
        c.remove(*p)


def ground_floor(c):
    """The trading desk screen with its two teller windows and villager
    pockets, the display cases on the east side, lanterns."""
    sx0, sx1, sz0, sz1 = SCREEN
    for x in range(sx0, sx1 + 1):
        for z in range(sz0, sz1 + 1):
            if (x, z) in tower_cells():
                continue
            for y in range(F0, F0 + 2):
                c.put(x, y, z, 'screen')
    for z in range(sz0 + 1, sz1 + 1):                     # the lintel rail along the desk's face
        c.put(sx1, F0 + 2, z, 'lintel', half='top')
    for z, job, item in TELLERS:
        c.remove(sx0 + 1, F0, z)                          # the villager's pocket, open above (2 clear rows)
        c.remove(sx0 + 1, F0 + 1, z)
        c.put(sx0 + 1, F0, z, 'villager', facing='+x')
        c.put(sx0, F0, z, job, facing='+x')               # its job block beside it
        c.put(sx1, F0, z, 'counter')                      # the counter
        c.remove(sx1, F0 + 1, z)                          # the teller window over it, the lintel above
        frame(c, sx1 + 1, F0, z, '-x', item)               # what this teller sells, on the counter's front
    for x, z, item in CASES:                               # display cases: plinth, item frame on top, glass hood
        c.put(x, F0, z, 'counter')
        frame(c, x, F0 + 1, z, '-y', item)
    for x, z in HALL_LANTERNS:
        c.put(x, F1 - SLAB - 1, z, 'lantern', hanging=True)


def first_floor(c):
    """Storage for the lesser valuables (chests, barrels, shulker boxes with
    item-frame labels) along the front and east walls; the counting room in
    the west half: table, chairs, coins in frames, the ledger."""
    y = F1
    labels = ('iron_ingot', 'gold_ingot', 'lapis', 'redstone', 'food', 'arrow')
    for k, x in enumerate(STORE_FRONT):
        c.put(x, y, Z0 + 1, 'chest', facing='+z')
        c.put(x, y + 1, Z0 + 1, 'barrel', facing='+y')
        frame(c, x, y + 2, Z0 + 1, '-z', labels[k % len(labels)])
    for k, z in enumerate(STORE_EAST):
        c.put(X1 - 1, y, z, 'shulker' if k % 2 == 0 else 'barrel', **({} if k % 2 == 0 else {'facing': '+y'}))
        c.put(X1 - 1, y + 1, z, 'iron_store' if k == 2 else ('barrel' if k % 2 == 0 else 'shulker'),
              **({'facing': '+y'} if k % 2 == 0 and k != 2 else {}))
    tx0, tx1, tz0, tz1 = COUNT_TABLE
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            c.put(x, y, z, 'table', half='top')
    frame(c, tx0, y + 1, tz0, '-y', 'gold_ingot')
    frame(c, tx0 + 1, y + 1, tz1, '-y', 'emerald')
    frame(c, tx1, y + 1, tz0, '-y', 'paper')
    for x in range(tx0, tx1 + 1):
        c.put(x, y, tz1 + 1, 'chair', facing='+z', half='bottom')   # chairs on the back side, facing the table
    c.put(LEDGER[0], y, LEDGER[1], 'lectern', facing='+z')
    for x, z in F1_LANTERNS:
        c.put(x, F2 - SLAB - 1, z, 'lantern', hanging=True)


def vault_floor(c):
    """The vault over the portico (x 4..11, z 4..7): a deepslate-brick wall
    along z 8 with the redstone-locked vault door; a polished-deepslate floor;
    bullion and blocks, the beacon on its base, shulker boxes and an ender
    chest, item frames on the walls; the antechamber (z 9..11) at the stair
    head with a rail along the stair opening."""
    y = F2
    x0, x1, z0, z1 = INSIDE
    for x in range(x0, x1 + 1):
        for z in range(z0, VAULT_WALL_Z):
            if (x, z) not in tower_cells():
                c.put(x, y - 1, z, 'vault_floor')
        for yy in range(y, ROOF - SLAB):
            c.put(x, yy, VAULT_WALL_Z, 'vault_wall')
    door = B.vault_door(c, VAULT_PIER_X, y, VAULT_WALL_Z, outside='+z', along='x')
    # contents, front row (against z 4): gold, diamond, emerald, netherite blocks stacked 2 high
    row = (('gold_store', 2), ('diamond_store', 2), ('emerald_store', 2), ('netherite_store', 1),
           ('debris', 1), ('gold_store', 1))
    for (role, h), x in zip(row, range(5, 11)):
        for k in range(h):
            c.put(x, y + k, z0, role)
    c.put(x0, y, 5, 'shulker')                            # west: shulker boxes and the ender chest
    c.put(x0, y + 1, 5, 'shulker')
    c.put(x0, y, 6, 'ender', facing='+x')
    c.put(x0, y, 7, 'shulker')
    c.put(x1, y, 5, 'iron_store')                         # east: the beacon on a block of its base
    c.put(x1, y + 1, 5, 'beacon')
    c.put(x1, y, 6, 'chest', facing='-x')
    c.put(x1, y, 7, 'chest', facing='-x')
    for x, item in ((5, 'elytra'), (6, 'totem'), (9, 'nether_star'), (10, 'enchanted_book')):
        frame(c, x, y + 2, z0, '-z', item)               # on the stacks' wall, above them
    frame(c, x0, y + 2, 6, '-x', 'netherite_ingot')
    frame(c, x1, y + 2, 6, '+x', 'diamond')
    c.put(7, ROOF - SLAB - 1, 6, 'lantern', hanging=True)
    # antechamber: rail along the stair opening where the treads allow it, a lantern
    for x in range(7, 10):
        c.put(x, y, Z1 - 2, 'rail')
    c.put(10, ROOF - SLAB - 1, 10, 'lantern', hanging=True)
    return door


def roof(c):
    """Flat roof: a parapet ring on the body walls between the towers (Y 112),
    stone-brick coping slabs on it."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if (x in (X0, X1) or z in (Z0, Z1)) and (x, z) not in tower_cells():
                c.put(x, ROOF, z, 'wall')
                c.put(x, ROOF + 1, z, 'coping', half='bottom')


# ---------------------------------------------------------------- checks
START = (7, GROUND, 0)   # COUNT: where the walk checks start: on the lane in front of the steps


def walk_check(w):
    """Walk from the lane up the steps, through the door, round the hall,
    up both flights, through the vault door (lever thrown) into the vault."""
    prev = B.walk(w, START, in_plot)
    sx1 = SCREEN[1]
    vx = VAULT_PIER_X
    routes = {
        'hall': B.route(prev, {(8, 6)}, F0),
        'trading desk': B.route(prev, {(sx1 + 1, z) for z, _, _ in TELLERS}, F0),
        'display cases': B.route(prev, B.beside({(x, z) for x, z, _ in CASES}), F0),
        'first floor': B.route(prev, {ARRIVE_F1}, F1),
        'counting room': B.route(prev, B.beside({(LEDGER[0], LEDGER[1])}), F1),
        'storage': B.route(prev, {(x, Z0 + 2) for x in STORE_FRONT}, F1),
        'antechamber': B.route(prev, {(vx, VAULT_WALL_Z + 1)}, F2),
        'vault': B.route(prev, {(vx, VAULT_WALL_Z - 1), (vx - 1, VAULT_WALL_Z - 2)}, F2),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
