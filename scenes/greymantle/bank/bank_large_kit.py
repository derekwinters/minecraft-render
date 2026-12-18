"""Large bank: two plots side by side (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
TWO WHOLE 16 x 16 PLOTS side by side (a 32 x 16 multi-plot module, one
datum, no seam inside): everything above grade stands on the usable 28 x 12
(x 2..29, z 2..13) inside the 2-block gravel lane border, the two-plot
module rule in catalog.md ("on two whole plots as one module ... usable area
12 x 28"). The long side is the front: the bank's face is 28 wide.

  * MASSING: a long three-storey block (walls x 3..28, z 4..12) on a
    deepslate-brick plinth; a square TOWER 5 x 5 on each corner (x 2..6 /
    25..29, z 2..6 / 9..13) standing proud of every face and rising to
    crenellated tops at Y 125; across the front between the towers a
    COLONNADE of six polished-diorite columns (a giant order, two storeys)
    under an entablature; buttresses on the back; in the middle an ATTIC
    BLOCK (x 11..20) one storey higher than the wings: the strongroom.
  * GROUND FLOOR (Y 94, a tall 6-row hall): the BANKING HALL, 18 x 7, entered
    through the colonnade; along its back a TRADING DESK: a stone screen
    with six teller windows, a villager behind each in a sealed pocket
    beside its job block (librarian, armorer, toolsmith, weaponsmith,
    cleric, cartographer: emerald trades); DISPLAY CASES under the front
    windows. The STAIR TOWER is the back-west tower: a spiral round a newel.
  * FIRST FLOOR (Y 102): the COUNTING ROOM in the west (table, coins,
    ledger, shelves) and the LESSER VALUABLES AND BULK STORAGE: rows of
    chests with item-frame labels (iron, gold, copper, redstone, lapis,
    quartz, ...), barrels and shulker boxes in the tower rooms.
  * SECOND FLOOR (Y 108): the VAULT behind a 2-thick deepslate-brick wall
    and the REDSTONE-LOCKED VAULT DOOR (two iron doors either side of an
    iron pier; the lever on the pier, in the door recess, is the lock):
    bullion (gold, diamond, emerald, iron blocks), display cases, chests,
    shulker boxes and netherite in the two east tower rooms; the guard room
    in the front-west tower off the antechamber.
  * ATTIC (Y 114): the STRONGROOM, only reached up a stair inside the vault:
    the beacon on its base, netherite, elytra, totems, nether stars and
    enchanted books in frames, an ender chest.

The PLOT FRAME: x 0..31, z 0..15 from the north-west corner of the west plot
(the second plot is x 16..31). x runs left -> right along the front (east in
game), y is up (world Y: walking level 93 on the pad, the bank's ground floor
Y 94 on its podium), z runs INTO the plots (south in game): the doors face
north onto the front lane.

Sources: the plot rules, the two-plot usable 12 x 28 and the walking level
Y 93 are the user's rules (USER); the vault higher up with lesser valuables
and storage below it, "a big imposing structure, strong looking, more tall,
rectangular, pillars and towers" are the user's brief (USER); every size is
an ESTIMATE.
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

NAME = 'bank_large'
PLOTS_X, PLOTS_Z = 2, 1                 # ESTIMATE (choice): two plots side by side (1 x 2 chunks), the long side the front
SITE_X, SITE_Z = PLOT * PLOTS_X, PLOT * PLOTS_Z   # COUNT: 32 x 16
USABLE_X = (BORDER, SITE_X - 1 - BORDER)          # USER: usable x 2..29 (no seam inside a multi-plot module)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)          # USER: usable z 2..13 (12 x 28 in all)

# ---------------------------------------------------------------- massing
X0, X1 = 3, 28          # ESTIMATE: body side walls x 3 / 28 (between the towers)
Z0, Z1 = 4, 12          # ESTIMATE: body front wall z 4 (behind the colonnade), back wall z 12
TOWER = 5               # ESTIMATE: corner towers 5 x 5
TOWERS = {'FL': (2, 2), 'FR': (25, 2), 'RL': (2, 9), 'RR': (25, 9)}   # ESTIMATE: north-west corner of each tower
F0 = GROUND + PODIUM    # COUNT: ground floor walking level Y 94
SLAB = 2                # USER (style): floor slabs 2 thick
HALL_ROWS = 6           # ESTIMATE: the banking hall is 6 clear rows (Y 94..99), taller than the style's 4
STOREY = 6              # USER (style): 4 clear rows + a 2-thick slab
F1 = F0 + HALL_ROWS + SLAB   # COUNT: first floor Y 102
F2 = F1 + STOREY        # COUNT: vault floor Y 108
ROOF = F2 + STOREY      # COUNT: wing roof surface Y 114 (slab Y 112..113)
F3 = ROOF               # COUNT: the attic strongroom's walking level Y 114
ATTIC_ROOF = F3 + STOREY     # COUNT: attic roof surface Y 120
ATTIC_X = (11, 20)      # ESTIMATE: the attic block's walls x 11 / 20 (z 4..12), over the middle of the colonnade
TOWER_TOP = ATTIC_ROOF + 4   # ESTIMATE: tower masonry to Y 124 (a deepslate band), merlons Y 125
HALL = (7, 24, Z0 + 1, Z1 - 1)   # COUNT: the hall x 7..24, z 5..11
WINGS = ((4, 6), (25, 27))       # COUNT: the side strips between front and back towers, x 4..6 / 25..27, z 7..8
WING_Z = (7, 8)                  # COUNT

# ---------------------------------------------------------------- the front: colonnade and steps
COL_Z = 2               # COUNT: columns and steps on z 2, the porch z 3
COLUMNS = (8, 11, 14, 17, 20, 23)   # ESTIMATE: six columns, 2-wide openings, the door opening x 15..16 in the middle
CAPITAL_Y = F2 - 3      # COUNT: capitals Y 105: shafts Y 94..104 span the two lower storeys
ENTABLATURE_Y = CAPITAL_Y + 1   # COUNT: entablature Y 106..107 (level with the vault floor slab), cornice Y 108
DOOR_X = (15, 16)       # ESTIMATE: double door in the front wall (z 4)
FRONT_WINDOWS = ((9, 10), (12, 13), (18, 19), (21, 22))   # ESTIMATE: barred windows in the front wall between columns
BUTTRESSES = (9, 13, 18, 22)    # ESTIMATE: buttresses on the back (z 13) up to the roof

# ---------------------------------------------------------------- the stair tower (RL), spiral round a newel
NEWEL = (4, 11)         # COUNT: centre of the RL tower
CYCLE = ((3, 10), (4, 10), (5, 10), (5, 11), (5, 12), (4, 12), (3, 12), (3, 11))   # ESTIMATE: cells round the newel
ENTRY = 3               # ESTIMATE: the spiral starts on CYCLE[3] (x 5, z 11), entered from the hall door at (6, 11)
LEVELS = (F0, F1, F2)   # COUNT: the stair serves the ground, first and vault floors (no roof access)
EXIT_DOORS = {F0: (6, 11), F1: (6, 11), F2: (4, 9)}   # ESTIMATE: tower doorways: east into the hall, north to the antechamber

# ---------------------------------------------------------------- ground floor
SCREEN_X = (9, 22)      # ESTIMATE: the trading-desk screen x 9..22, z 9..11 (face z 9 to the hall)
SCREEN_Z = (9, 11)      # COUNT
TELLERS = ((10, 'lectern', 'enchanted_book'), (12, 'blast_furnace', 'chestplate'),
           (14, 'smithing', 'pickaxe'), (17, 'grindstone', 'sword'), (19, 'brewing_stand', 'potion'),
           (21, 'cartography', 'compass'))   # ESTIMATE: (x, job block, what that villager sells for emeralds)
#   each teller: the villager at z 10 in a pocket walled 2 high, its job block at z 11, the counter at z 9
#   (Y 94), the window over it (Y 95), a lintel rail along the desk (Y 96): the villager cannot jump out
CASES = (8, 9, 10, 12, 13, 18, 19, 21, 22, 23)   # ESTIMATE: display cases along z 5 under the front windows
CASE_ITEMS = ('diamond', 'emerald', 'gold_ingot', 'enchanted_book', 'iron_ingot', 'netherite_ingot', 'totem',
              'elytra', 'lapis', 'diamond')    # ESTIMATE
HALL_LANTERNS = ((10, 7), (15, 7), (21, 7))   # ESTIMATE: hung from the hall ceiling (Y 99)

# ---------------------------------------------------------------- first floor
COUNTING_WALL_X = 13    # ESTIMATE: wall between the counting room (x 7..12) and the storage (x 14..24), door z 8
COUNT_TABLE = (8, 11, 7, 8)     # ESTIMATE: the counting table x 8..11, z 7..8
STORE_ROWS = (5, 8, 11)          # ESTIMATE: chest rows along z 5 (front wall), z 8 (a free-standing double row, x 15..22), z 11
F1_LANTERNS = ((10, 6), (18, 6), (18, 10))   # ESTIMATE

# ---------------------------------------------------------------- vault floor and strongroom
VAULT_WALL_X = (9, 10)  # ESTIMATE: the vault's west wall, 2 thick (x 9..10, z 5..11); the vault x 11..24
VAULT_PIER_Z = 8        # ESTIMATE: the vault door: pier z 8, iron doors z 7 and 9, in x 10; the recess x 9
STRONG_FLIGHT = tuple((x, F2 + k, Z1 - 1, '+x') for k, x in enumerate(range(13, 19)))  # ESTIMATE: x 13..18 along z 11, Y 108..113
STRONG_ARRIVE = (19, Z1 - 1)    # COUNT: the strongroom cell at the head of the flight
BULLION = (('gold_store', 2), ('gold_store', 2), ('diamond_store', 2), ('diamond_store', 1),
           ('emerald_store', 2), ('emerald_store', 2), ('iron_store', 2), ('gold_store', 1),
           ('diamond_store', 2), ('emerald_store', 1), ('gold_store', 2), ('iron_store', 1))   # ESTIMATE: z 5, x 12..23
ISLAND = (14, 21, 8)    # ESTIMATE: display-case island x 14..21 at z 8 in the vault
BEACON_BASE = (14, 16, 6, 8)    # ESTIMATE: the strongroom's 3 x 3 beacon base x 14..16, z 6..8, the beacon on it
VAULT_LANTERNS = ((7, 8, F2), (17, 6, F2), (22, 9, F2), (13, 8, F3), (18, 7, F3))   # ESTIMATE: (x, z, floor)


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def tower_box(k):
    tx, tz = TOWERS[k]
    return tx, tx + TOWER - 1, tz, tz + TOWER - 1


def tower_cells(k=None):
    out = set()
    for key in ([k] if k else TOWERS):
        x0, x1, z0, z1 = tower_box(key)
        out |= {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    return out


def tower_inside(k):
    x0, x1, z0, z1 = tower_box(k)
    return {(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)}


def tower_ring(k):
    return tower_cells(k) - tower_inside(k)


def body_inside():
    """(x, z) inside the body walls on every floor (hall and wings), not the towers."""
    x0, x1, z0, z1 = HALL
    out = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    for a, b in WINGS:
        out |= {(x, z) for x in range(a, b + 1) for z in range(WING_Z[0], WING_Z[1] + 1)}
    return out


def body_walls():
    out = {(x, Z0) for x in range(7, 25)} | {(x, Z1) for x in range(7, 25)}
    out |= {(X0, z) for z in WING_Z} | {(X1, z) for z in WING_Z}
    return out


def footprint():
    return tower_cells() | body_walls() | body_inside() | {(x, z) for x in range(7, 25) for z in (COL_Z, COL_Z + 1)}


def spiral():
    """[(x, y, z, facing)] treads of the spiral and {level: (x, z) cell you
    stand on there}: from the entry landing round the newel, a rise of one per
    cell, LEVELS stops on the cell beside that floor's exit door."""
    k = ENTRY
    level = LEVELS[0]
    stands = {level: CYCLE[k]}
    out = []
    for target in LEVELS[1:]:
        while level < target:
            k += 1
            x, z = CYCLE[k % len(CYCLE)]
            out.append([x, level, z, None])
            level += 1
        stands[level] = CYCLE[k % len(CYCLE)]
    for i, t in enumerate(out):
        nx, nz = (CYCLE[(ENTRY + i + 2) % len(CYCLE)])
        f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - t[0], nz - t[2])]
        t[3] = f
    return [tuple(t) for t in out], stands


def treads():
    return spiral()[0] + list(STRONG_FLIGHT)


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
    colonnade(c)
    attic(c)
    floors(c)
    stairs(c)
    ground_floor(c)
    first_floor(c)
    door = vault_floor(c)
    strongroom(c)
    roof(c)
    st.weather(w)
    walk = walk_check(w)
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=treads(), stands=spiral()[1])
    return w, info


def terrain(c):
    """The two plots' pad layer: grass on the usable 28 x 12, the gravel lane
    in the 2-block border (no seam lane between the two plots)."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def podium(c):
    """Deepslate-brick podium under the footprint (Y 92..93), the hall floor
    (polished andesite with diorite lines), the steps up from the lane."""
    for x, z in footprint():
        c.put(x, GROUND - 1, z, 'plinth')
        c.put(x, GROUND, z, 'plinth')
    for x, z in body_inside() | {(x, COL_Z + 1) for x in range(7, 25)}:
        c.put(x, F0 - 1, z, 'hall_line' if (x - z) % 5 == 0 else 'hall_floor')
    for x in range(7, 25):
        if x not in COLUMNS:
            c.put(x, GROUND, COL_Z, 'step', facing='+z', half='bottom')


def walls(c):
    """Stone-brick body walls on the plinth (Y 94..113): a deepslate-brick band
    at every floor slab, barred windows (front and back, ground and first
    floors), the double door under a chiseled lintel, buttresses on the
    back."""
    bands = (F1 - SLAB, F2 - SLAB, ROOF - SLAB)
    for x, z in body_walls():
        for y in range(F0, ROOF):
            c.put(x, y, z, 'accent_b' if y in bands else 'wall')
    for xa, xb in FRONT_WINDOWS:
        for x in (xa, xb):
            for z, fl, rows in ((Z0, F0, (F0 + 1, F0 + 2, F0 + 3)), (Z0, F1, (F1 + 1, F1 + 2)),
                                (Z1, F1, (F1 + 1, F1 + 2))):   # none in the back of the hall: the desk is there
                for y in rows:
                    c.put(x, y, z, 'bars')
                c.put(x, fl, z, 'quoin')
                c.put(x, rows[-1] + 1, z, 'quoin')
    for x, h in zip(DOOR_X, ('left', 'right')):
        c.door(x, F0, Z0, 'door', facing='-z', hinge=h)
        c.put(x, F0 + 2, Z0, 'feature')
        c.put(x, F0 + 3, Z0, 'quoin')
    for x in BUTTRESSES:                                    # buttresses on the back, stepped
        c.put(x, GROUND, Z1 + 1, 'plinth')
        for y in range(F0, ROOF - 2):
            c.put(x, y, Z1 + 1, 'plinth' if y < F0 + 2 else 'wall')
        c.put(x, ROOF - 2, Z1 + 1, 'trim_stairs', facing='-z', half='bottom')


def towers(c):
    """Four corner towers 5 x 5 from the plinth to Y 124: walls 1 thick
    (solid below the first floor), quoins on the outer corners, a deepslate
    band at each floor and at the top, slit windows, crenellated tops."""
    bands = (F1 - SLAB, F2 - SLAB, ROOF - SLAB, ATTIC_ROOF - SLAB, TOWER_TOP)
    for k in TOWERS:
        x0, x1, z0, z1 = tower_box(k)
        ring = tower_ring(k)
        for x, z in tower_cells(k):
            corner = x in (x0, x1) and z in (z0, z1)
            for y in range(F0, TOWER_TOP + 1):
                if (x, z) in ring:
                    role = 'accent_b' if y in bands else ('quoin' if corner and (y - F0) % 2 == 0 else 'wall')
                    c.put(x, y, z, role)
                elif k != 'RL' and (y < F1 - SLAB or y >= ROOF - SLAB):
                    c.put(x, y, z, 'wall')                  # solid tower base and top (rooms on floors 1 and 2)
                elif k == 'RL' and y >= ROOF - SLAB:
                    c.put(x, y, z, 'wall')
        for x, z in ring:                                   # merlons: corners and the middles of the faces
            if (x in (x0, x1) and z in (z0, z1)) or (x - x0) == 2 or (z - z0) == 2:
                c.put(x, TOWER_TOP + 1, z, 'wall')
                c.put(x, TOWER_TOP + 2, z, 'coping', half='bottom')
        cx, cz = x0 + 2, z0 + 2                             # slits in the outer faces, three heights
        outer = [(x0, cz)] if x0 == 2 else [(x1, cz)]
        outer += [(cx, z0)] if z0 == 2 else [(cx, z1)]
        for x, z in outer:
            for y0 in (F2 + 1, ROOF + 1, ATTIC_ROOF):
                for y in (y0, y0 + 1):
                    c.put(x, y, z, 'bars')


def colonnade(c):
    """Six polished-diorite columns (Y 94..104) on chiseled bases, chiseled
    capitals (Y 105), the entablature (Y 106 deepslate band, Y 107 stone
    bricks) from tower to tower over a porch ceiling, a cornice of stairs
    (Y 108), lanterns under the entablature."""
    for x in COLUMNS:
        c.put(x, GROUND, COL_Z, 'column_base')
        for y in range(F0, CAPITAL_Y):
            c.put(x, y, COL_Z, 'column')
        c.put(x, CAPITAL_Y, COL_Z, 'capital')
    for x in range(7, 25):
        for z in (COL_Z, COL_Z + 1):
            c.put(x, ENTABLATURE_Y, z, 'accent_b')
            c.put(x, ENTABLATURE_Y + 1, z, 'wall')
        c.put(x, ENTABLATURE_Y + 2, COL_Z, 'cornice', facing='+z', half='bottom')
        c.put(x, ENTABLATURE_Y + 2, COL_Z + 1, 'trim_slab', half='bottom')
    for x in (DOOR_X[0] - 1, DOOR_X[1] + 1):
        c.put(x, ENTABLATURE_Y - 1, COL_Z + 1, 'lantern', hanging=True)


def attic(c):
    """The attic block over the middle (x 11..20, z 4..12): walls Y 114..119
    on the body walls and on the vault floor's slab, a deepslate band at its
    roof slab, a chiseled panel on the front."""
    xa, xb = ATTIC_X
    for x in range(xa, xb + 1):
        for z in range(Z0, Z1 + 1):
            if x in (xa, xb) or z in (Z0, Z1):
                for y in range(ROOF - SLAB, ATTIC_ROOF):
                    c.put(x, y, z, 'accent_b' if y in (ROOF - SLAB, ATTIC_ROOF - SLAB) else 'wall')
    for x in range(xa + 3, xb - 2):                         # a panel over the colonnade's middle
        c.put(x, F3 + 1, Z0, 'feature')
        c.put(x, F3 + 2, Z0, 'feature')


def floors(c):
    """2-thick slabs (stone bricks) for the first floor, the vault floor, the
    wing roof (= the attic floor) and the attic roof; the tower rooms get
    theirs; holes where the stairs climb."""
    inside = body_inside()
    rooms = set().union(*(tower_inside(k) for k in ('FL', 'FR', 'RR')))
    for fl in (F1, F2, ROOF):
        for x, z in inside | rooms:
            for y in range(fl - SLAB, fl):
                c.put(x, y, z, 'floor' if y == fl - 1 else 'wall')
    xa, xb = ATTIC_X
    for x in range(xa + 1, xb):
        for z in range(Z0 + 1, Z1):
            for y in range(ATTIC_ROOF - SLAB, ATTIC_ROOF):
                c.put(x, y, z, 'floor' if y == ATTIC_ROOF - 1 else 'wall')
    for p in stair_clear():
        c.remove(*p)


def stairs(c):
    """The spiral in the RL tower: stone-brick treads round a stone newel
    from the ground floor to the vault floor, the entry landing, the doorways;
    the strongroom flight inside the vault."""
    nx, nz = NEWEL
    for y in range(F0, ROOF - SLAB):
        c.put(nx, y, nz, 'feature' if (y - F0) % 4 == 0 else 'wall')
    ex, ez = CYCLE[ENTRY]
    c.put(ex, F0 - 1, ez, 'hall_floor')
    for x, z in CYCLE:
        if (x, z) != (ex, ez):
            c.put(x, F0 - 1, z, 'plinth')
    for x, y, z, f in treads():
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
    for fl, (dx, dz) in EXIT_DOORS.items():
        c.remove(dx, fl, dz)
        c.remove(dx, fl + 1, dz)
        c.put(dx, fl - 1, dz, 'hall_floor')
        c.put(dx, fl + 2, dz, 'quoin')
    for p in stair_clear():
        c.remove(*p)


def ground_floor(c):
    """The trading desk: the screen x 9..22, z 9..11 with six teller windows,
    a villager behind each beside its job block; the display cases under
    the front windows; lanterns."""
    sx0, sx1 = SCREEN_X
    sz0, sz1 = SCREEN_Z
    for x in range(sx0, sx1 + 1):
        for z in range(sz0, sz1 + 1):
            for y in range(F0, F0 + 2):
                c.put(x, y, z, 'screen')
        c.put(x, F0 + 2, sz0, 'lintel', half='top')         # the lintel rail along the desk's face
    for x, job, item in TELLERS:
        c.remove(x, F0, sz0 + 1)
        c.remove(x, F0 + 1, sz0 + 1)
        c.put(x, F0, sz0 + 1, 'villager', facing='-z')
        c.put(x, F0, sz1, job, facing='-z')
        c.put(x, F0, sz0, 'counter')
        c.remove(x, F0 + 1, sz0)
        frame(c, x, F0, sz0 - 1, '+z', item)               # what this teller sells, on the counter's front
    for x in (15, 16):                                      # the middle of the desk: emeralds on the screen
        frame(c, x, F0 + 1, sz0 - 1, '+z', 'emerald')
    for x, item in zip(CASES, CASE_ITEMS):
        c.put(x, F0, Z0 + 1, 'counter')
        frame(c, x, F0 + 1, Z0 + 1, '-y', item)
    for x, z in HALL_LANTERNS:
        c.put(x, F1 - SLAB - 1, z, 'lantern', hanging=True)


def first_floor(c):
    """The counting room (x 7..12): table with coins, chairs, the ledger,
    shelves; a wall with a door at x 13; the storage (x 14..24): chests in
    rows with item-frame labels, barrels and shulker boxes in the three
    tower rooms and the east wing."""
    y = F1
    for z in range(Z0 + 1, Z1):
        for yy in range(y, F2 - SLAB):
            if z != 8 or yy > y + 1:
                c.put(COUNTING_WALL_X, yy, z, 'wall')
    c.door(COUNTING_WALL_X, y, 8, 'door', facing='+x', hinge='left')
    tx0, tx1, tz0, tz1 = COUNT_TABLE
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            c.put(x, y, z, 'table', half='top')
        c.put(x, y, tz0 - 1, 'chair', facing='-z', half='bottom')
        c.put(x, y, tz1 + 1, 'chair', facing='+z', half='bottom')
    for (x, z), item in zip(((tx0, tz0), (tx0 + 1, tz1), (tx0 + 2, tz0), (tx1, tz1)),
                            ('gold_ingot', 'emerald', 'paper', 'diamond')):
        frame(c, x, y + 1, z, '-y', item)
    c.put(7, y, 5, 'lectern', facing='+x')                  # the ledger
    for x in range(8, 13):
        c.put(x, y, Z0 + 1, 'shelf')
        c.put(x, y + 1, Z0 + 1, 'shelf')
    c.put(12, y, 11, 'chest', facing='-z')
    c.put(11, y, 11, 'chest', facing='-z')
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'arrow', 'food', 'leather', 'paper', 'wheat',
              'gunpowder', 'bone_meal')
    windows = {x for pair in FRONT_WINDOWS for x in pair}
    k = 0
    for z, face, wall in ((Z0 + 1, '+z', '-z'), (Z1 - 1, '-z', '+z')):   # wall rows: chest, barrel, label
        for x in range(COUNTING_WALL_X + 1, 25):
            c.put(x, y, z, 'chest', facing=face)
            if x not in windows:                            # under a window: the chest only
                c.put(x, y + 1, z, 'barrel', facing='+y')
                frame(c, x, y + 2, z, wall, labels[k % len(labels)])
                k += 1
    for x in range(16, 23):                                 # the island: two rows back to back
        for z, face in ((8, '-z'), (9, '+z')):
            c.put(x, y, z, 'chest', facing=face)
            c.put(x, y + 1, z, 'barrel', facing='+y')
            frame(c, x, y + 2, z, '-y', labels[k % len(labels)])
            k += 1
    for key in ('FL', 'FR', 'RR'):                          # tower rooms: barrels and shulker boxes
        cells = sorted(tower_inside(key))
        for i, (x, z) in enumerate(cells):
            if i == 4:
                continue                                   # the middle stays clear
            if (x, z) in _tower_door_inner(key):
                continue
            c.put(x, y, z, 'shulker' if i % 3 == 0 else 'barrel', **({} if i % 3 == 0 else {'facing': '+y'}))
            c.put(x, y + 1, z, 'barrel', facing='+y')
        _tower_door(c, key, y)
    for x, z in F1_LANTERNS:
        c.put(x, F2 - SLAB - 1, z, 'lantern', hanging=True)


TOWER_DOORS = {'FL': ((5, 6), (5, 5)), 'FR': ((26, 6), (26, 5)), 'RR': ((26, 9), (26, 10))}   # ESTIMATE: (doorway, cell inside)


def _tower_door_inner(key):
    return {TOWER_DOORS[key][1]}


def _tower_door(c, key, y):
    (x, z), _ = TOWER_DOORS[key]
    c.remove(x, y, z)
    c.remove(x, y + 1, z)
    c.put(x, y - 1, z, 'hall_floor')


def vault_floor(c):
    """The antechamber (x 4..8 and the west wing) at the stair head, the guard
    room in the FL tower; the vault (x 11..27) behind a 2-thick deepslate-brick
    wall (x 9..10) and the redstone-locked vault door in a recess; bullion
    along the front wall, a display-case island, chests, the stair up to the
    strongroom; shulker boxes (FR) and netherite (RR) in the east tower rooms."""
    y = F2
    vx0, vx1 = VAULT_WALL_X
    for z in range(Z0 + 1, Z1):
        for x in (vx0, vx1):
            for yy in range(y, ROOF - SLAB):
                c.put(x, yy, z, 'vault_wall')
    for x, z in body_inside():
        if x > vx1:
            c.put(x, y - 1, z, 'vault_floor')
    for key in ('FR', 'RR'):
        for x, z in tower_inside(key):
            c.put(x, y - 1, z, 'vault_floor')
    for z in (VAULT_PIER_Z - 1, VAULT_PIER_Z, VAULT_PIER_Z + 1):   # the recess through the outer leaf of the wall
        for yy in (y, y + 1):
            c.remove(vx0, yy, z)
        c.put(vx0, y - 1, z, 'vault_floor')
    door = B.vault_door(c, VAULT_PIER_Z, y, vx1, outside='-x', along='z')
    # bullion along the front wall (z 5), item frames over it
    for (role, h), x in zip(BULLION, range(12, 24)):
        for k in range(h):
            c.put(x, y + k, Z0 + 1, role)
    for x, item in zip(range(12, 24, 2), ('diamond', 'emerald', 'gold_ingot', 'enchanted_book', 'diamond', 'emerald')):
        frame(c, x, y + 2, Z0 + 1, '-z', item)
    ix0, ix1, iz = ISLAND                                  # display cases: polished andesite, frames on top
    for x in range(ix0, ix1 + 1):
        c.put(x, y, iz, 'counter')
        frame(c, x, y + 1, iz, '-y', ('diamond', 'emerald', 'enchanted_book', 'gold_ingot', 'netherite_ingot',
                                      'totem', 'nether_star', 'elytra')[(x - ix0) % 8])
    for z in range(Z0 + 1, Z1):                            # chests along the vault's east end (x 24)
        if z in WING_Z:
            continue
        c.put(24, y, z, 'chest', facing='-x')
        c.put(24, y + 1, z, 'chest', facing='-x')
    for z in (Z1 - 2, Z1 - 1):                             # chests by the flight's foot
        c.put(11, y, z, 'chest', facing='+x')
    _tower_door(c, 'FR', y)
    _tower_door(c, 'RR', y)
    for x, z in tower_inside('FR'):                        # FR: shulker boxes, two high, round an aisle
        if (x, z) not in _tower_door_inner('FR') and (x, z) != (27, 4):
            c.put(x, y, z, 'shulker')
            c.put(x, y + 1, z, 'shulker')
    for x, z in tower_inside('RR'):                        # RR: netherite and ancient debris
        if (x, z) not in _tower_door_inner('RR') and (x, z) != (27, 11):
            c.put(x, y, z, 'netherite_store' if (x + z) % 2 else 'debris')
    c.put(27, y, 7, 'ender', facing='-x')
    c.put(27, y, 8, 'barrel', facing='+y')
    # the antechamber and the guard room (FL tower)
    _tower_door(c, 'FL', y)
    c.put(3, y, 3, 'stand', facing='+z')
    c.put(3, y, 4, 'barrel', facing='+y')
    c.put(4, y, 3, 'chest', facing='+z')
    for x, z, fl in VAULT_LANTERNS:
        c.put(x, fl + 3, z, 'lantern', hanging=True)
    return door


def strongroom(c):
    """The attic strongroom (x 12..19, z 5..11, Y 114): no windows; the beacon
    on a 3 x 3 base of beacon materials (iron, gold, diamond, emerald and
    netherite blocks); elytra, totems, nether stars, enchanted books and
    netherite in frames round the walls; chests and an ender chest; a rail
    round the stair opening."""
    y = F3
    xa, xb = ATTIC_X
    for x in range(xa + 1, xb):
        for z in range(Z0 + 1, Z1):
            if (x, y - 1, z) not in stair_clear() and (x, y - 1, z) not in {t[:3] for t in STRONG_FLIGHT}:
                c.put(x, y - 1, z, 'vault_floor')
    bx0, bx1, bz0, bz1 = BEACON_BASE
    mats = ('iron_store', 'gold_store', 'diamond_store', 'emerald_store', 'netherite_store')
    for i, x in enumerate(range(bx0, bx1 + 1)):
        for j, z in enumerate(range(bz0, bz1 + 1)):
            c.put(x, y, z, mats[(i + 2 * j) % len(mats)])
    c.put((bx0 + bx1) // 2, y + 1, (bz0 + bz1) // 2, 'beacon')
    for x, item in zip(range(12, 20), ('elytra', 'totem', 'nether_star', 'enchanted_book', 'elytra', 'totem',
                                       'netherite_ingot', 'enchanted_book')):
        frame(c, x, y + 1, Z0 + 1, '-z', item)
    for z, item in zip(range(6, 11), ('totem', 'elytra', 'nether_star', 'enchanted_book', 'totem')):
        frame(c, xb - 1, y + 1, z, '+x', item)
    c.put(xb - 1, y, 6, 'chest', facing='-x')
    c.put(xb - 1, y, 7, 'chest', facing='-x')
    c.put(xb - 1, y, 9, 'ender', facing='-x')
    c.put(xa + 1, y, 9, 'stand', facing='+x')
    c.put(xa + 1, y, 10, 'chest', facing='+x')
    for x, _, z, _ in STRONG_FLIGHT:
        if x >= 15:
            c.put(x, y, Z1 - 2, 'rail')


def roof(c):
    """Wing roofs: a parapet on the body walls (Y 114) with coping, the attic
    roof's parapet (Y 120) with coping; the colonnade's roof behind its
    cornice."""
    xa, xb = ATTIC_X
    for x, z in body_walls():
        if xa <= x <= xb:
            continue
        c.put(x, ROOF, z, 'wall')
        c.put(x, ROOF + 1, z, 'coping', half='bottom')
    for x in range(xa, xb + 1):
        for z in range(Z0, Z1 + 1):
            if x in (xa, xb) or z in (Z0, Z1):
                c.put(x, ATTIC_ROOF, z, 'wall')
                c.put(x, ATTIC_ROOF + 1, z, 'coping', half='bottom')


# ---------------------------------------------------------------- checks
START = (15, GROUND, 0)   # COUNT: on the lane in front of the middle steps


def walk_check(w):
    """Walk from the lane up the steps, through the door, round the hall, up
    the spiral to the first and vault floors, through the vault door (lever
    thrown) and up the strongroom flight."""
    prev = B.walk(w, START, in_plot)
    sx0, _ = SCREEN_X
    sz0, _ = SCREEN_Z
    vx0, vx1 = VAULT_WALL_X
    stands = spiral()[1]
    routes = {
        'hall': B.route(prev, {(15, 7)}, F0),
        'trading desk': B.route(prev, {(x, sz0 - 1) for x, _, _ in TELLERS}, F0),
        'display cases': B.route(prev, {(x, Z0 + 2) for x in CASES}, F0),
        'stair tower': B.route(prev, {stands[F0]}, F0),
        'first floor': B.route(prev, {stands[F1]}, F1),
        'counting room': B.route(prev, B.beside({(x, z) for x in range(COUNT_TABLE[0], COUNT_TABLE[1] + 1)
                                                 for z in range(COUNT_TABLE[2], COUNT_TABLE[3] + 1)}), F1),
        'storage': B.route(prev, {(20, 6), (20, 10)}, F1),
        'tower stores': B.route(prev, {TOWER_DOORS['FR'][1]}, F1),
        'antechamber': B.route(prev, {(vx0, VAULT_PIER_Z)}, F2),
        'guard room': B.route(prev, {TOWER_DOORS['FL'][1]}, F2),
        'vault': B.route(prev, {(vx1 + 1, VAULT_PIER_Z), (vx1 + 2, VAULT_PIER_Z)}, F2),
        'vault towers': B.route(prev, {TOWER_DOORS['RR'][1]}, F2),
        'strongroom': B.route(prev, {STRONG_ARRIVE}, F3),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()}, info['stands'])
