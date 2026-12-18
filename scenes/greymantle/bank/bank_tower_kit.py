"""Tower bank: concept C, one plot (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
ONE 16 x 16 plot (one chunk), everything above grade on the usable 12 x 12
(x, z 2..13) inside the 2-block gravel lane border, like the small bank, but
with the opposite silhouette: instead of a boxy block with four corner
towers, one SLIM, VERY TALL square treasury tower (a donjon) with a stair
turret on its flank, and a LOW banking-hall wing at its foot.

  * MASSING: the vault tower 7 x 7 in the back-east corner of the usable area
    (x 7..13, z 7..13) rising to a crenellated crown at Y 124 (merlons Y 125,
    coping Y 126); the stair turret 5 x 5 against its west face (x 3..7,
    z 9..13) rising higher (masonry to Y 128, coping Y 131); the hall wing, one
    tall storey under a crenellated parapet (roof Y 100), across the whole
    front (x 2..13, z 2..6) and round the turret's front (x 2..6, z 7..8).
    No podium: the hall is at lane level (Y 93) behind a deepslate-brick
    base course, so the door opens straight off the lane (no steps needed
    in the 12 x 12).
  * HALL WING (walking Y 93): the banking hall; the TRADING DESK in its east
    end (a stone screen, two villager tellers in sealed pockets beside their
    job blocks, a lintel rail over the teller windows); DISPLAY CASES (item
    frames on plinths) along the west wall; the door into the stair turret.
  * TOWER, ground floor (Y 93): the COUNTING ROOM, straight behind the
    tellers (a door from the hall): table with coins in frames, chairs, the
    ledger, shelves.
  * TOWER, floors 1 to 3 (Y 99, 105, 111), off the stair turret: LESSER
    VALUABLES AND STORAGE: chests and barrels with frame labels (Y 99),
    shulker boxes, iron and copper blocks (Y 105), the guard room and the
    ledger archive (Y 111).
  * TOWER, top floor (Y 117): THE VAULT behind the REDSTONE-LOCKED VAULT
    DOOR (two iron doors either side of an iron pier in the wall between the
    turret and the tower; the lever on the pier, turret side, is the lock):
    gold, diamond, emerald and netherite blocks, ancient debris, the beacon,
    shulker boxes, an ender chest, elytra, totems and stars in frames; no
    windows; a ladder up to the crown's wall-walk (the lookout).
  * The STAIR TURRET: a stair round a newel, 6 treads a storey with landings
    round to each floor's door (the shared `newel_stair`).

The PLOT FRAME: x, z 0..15 from the plot's north-west corner, x east, y
world Y, z south: the door faces north onto the front lane.

Sources: the plot rules and the walking level Y 93 are the user's (USER);
the vault high up with lesser valuables and storage below it, the issue's
features (vault door with a redstone lock, display cases and item frames,
counting room, villager trading desk) are the user's brief (USER); the
concept (a slim tall tower bank on one plot) is the user's request; every
size is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_common as B                               # noqa: E402
from bank_common import frame                         # noqa: E402
from bank_common import PLOT, BORDER, GROUND          # noqa: E402,F401
from blockrender import World                         # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'bank_tower'
USABLE = (BORDER, PLOT - 1 - BORDER)   # USER: usable x, z 2..13 (12 x 12): everything above grade stays inside

# ---------------------------------------------------------------- levels
PODIUM = 0              # ESTIMATE: no podium: the hall floor is the pad row (Y 92), walking level Y 93 = the lane's
F0 = GROUND + PODIUM    # COUNT: hall and tower ground floor Y 93
STOREY = 6              # USER (style): 4 clear rows + a 2-thick slab
SLAB = 2                # USER (style): floor slabs 2 thick
F1 = F0 + STOREY        # COUNT: tower floor 1 (storage) Y 99
F2 = F1 + STOREY        # COUNT: tower floor 2 (shulker and block store) Y 105
F3 = F2 + STOREY        # COUNT: tower floor 3 (guard room, archive) Y 111
F4 = F3 + STOREY        # COUNT: tower top floor, THE VAULT, Y 117
VAULT_ROWS = 5          # ESTIMATE: the vault is 5 clear rows (Y 117..121), a storey higher than the rest
ROOF = F4 + VAULT_ROWS + SLAB   # COUNT: tower roof (the crown's wall-walk) Y 124, roof slab Y 122..123
TURRET_TOP = ROOF + 4   # ESTIMATE: turret masonry to Y 128 (parapet Y 129, merlons Y 130, coping Y 131)
LEVELS = (F0, F1, F2, F3, F4)   # COUNT: the turret stair serves every tower floor
VAULT_LEVEL = F4        # COUNT
STORE_LEVEL = F1        # COUNT: the first storage floor below the vault

# ---------------------------------------------------------------- massing
TOWER = (7, 13, 7, 13)  # ESTIMATE: vault tower x 7..13, z 7..13 (7 x 7), in the back-east corner of the usable area
TOWER_IN = (8, 12, 8, 12)   # COUNT: tower rooms 5 x 5
TURRET = (3, 7, 9, 13)  # ESTIMATE: stair turret 5 x 5 on the tower's west face (shares the wall x 7)
NEWEL = (5, 11)         # COUNT: the turret's middle
CYCLE = ((5, 10), (6, 10), (6, 11), (6, 12), (5, 12), (4, 12), (4, 11), (4, 10))   # COUNT: cells round the newel
ENTRY = 0               # ESTIMATE: the stair starts on (5, 10), entered from the hall through the door (5, 9)
STOPS = {F1: 1, F2: 1, F3: 1, F4: 1}   # ESTIMATE: every floor's landing is (6, 10), its door in the wall x 7 at z 10
TURRET_DOOR = (5, 9)    # ESTIMATE: hall -> turret
TOWER_DOOR = (7, 10)    # ESTIMATE: turret -> tower on floors 1..3 (the vault door's west leaf on the top floor)
VAULT_PIER_Z = 11       # ESTIMATE: the vault door: pier (7, 11), iron doors z 10 and 12 in the wall x 7
WING_X = (2, 13)        # ESTIMATE: hall wing walls x 2 / 13
WING_Z = (2, 9)         # ESTIMATE: front wall z 2; the wing reaches z 9 west of the tower (round the turret's front)
WING_ROWS = 5           # ESTIMATE: the hall is 5 clear rows (Y 93..97), roof slab Y 98..99
WING_ROOF = F0 + WING_ROWS + SLAB   # COUNT: wing roof Y 100: parapet Y 100, merlons Y 101

# ---------------------------------------------------------------- hall wing
DOOR_X = (6, 7)         # ESTIMATE: double door in the front wall (z 2), straight off the lane
PILASTERS = (5, 8)      # ESTIMATE: polished-diorite pilasters either side of the door, Y 93..98
SCREEN = (10, 12, 3, 6)   # ESTIMATE: trading desk screen x 10..12, z 3..6 (face x 10 to the hall)
TELLERS = ((4, 'lectern', 'enchanted_book'), (6, 'smithing', 'diamond'))   # ESTIMATE: (z, job block, item shown)
#   each teller: the villager at x 11 in a pocket walled 2 high, its job block at x 12, the counter at x 10, the
#   window over it, a lintel rail along the desk (Y 95): the villager cannot jump the counter nor the walls
CASES = ((3, 4, 'diamond'), (3, 5, 'emerald'), (3, 6, 'gold_ingot'), (3, 7, 'enchanted_book'))   # ESTIMATE
COUNT_DOOR = (9, 7)     # ESTIMATE: hall -> counting room (tower ground floor), beside the desk
HALL_LANTERNS = ((5, 4), (8, 5))   # ESTIMATE: hung from the hall ceiling (Y 97)

# ---------------------------------------------------------------- tower rooms
COUNT_TABLE = (9, 11, 10, 11)   # ESTIMATE: the counting table x 9..11, z 10..11 (top-half spruce slabs)
LEDGER = (12, 8)        # ESTIMATE: the ledger lectern
LADDER = (12, 12)       # ESTIMATE: the ladder from the vault to the roof in the vault's south-east corner


def in_plot(x, z):
    return 0 <= x < PLOT and 0 <= z < PLOT


def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def tower_cells():
    return B.box_cells(*TOWER)


def turret_cells():
    return B.box_cells(*TURRET)


def hall_cells():
    """The hall wing's floor (x, z): the front x 3..12, z 3..6 and the alcove
    in front of the turret x 3..6, z 7..8."""
    return B.box_cells(3, 12, 3, 6) | B.box_cells(3, 6, 7, 8)


def wing_walls():
    x0, x1 = WING_X
    z0, z1 = WING_Z
    out = {(x, z0) for x in range(x0, x1 + 1)} | {(x0, z) for z in range(z0, z1 + 1)}
    out |= {(x1, z) for z in range(z0, TOWER[2])} | {(x, z1) for x in range(x0, TURRET[0])}
    return out - tower_cells() - turret_cells()


def footprint():
    return tower_cells() | turret_cells() | hall_cells() | wing_walls()


def stair():
    return B.newel_stair(CYCLE, ENTRY, LEVELS, STOPS)


def treads():
    return stair()[0]


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    base(c)
    wing(c)
    tower(c)
    turret(c)
    hall(c)
    counting_room(c)
    storage(c)
    door = vault(c)
    crown(c)
    st.weather(w)
    walk = walk_check(w)
    tr, landings, stands = stair()
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=tr, stands=stands, landings=landings)
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 12 x 12, the gravel lane."""
    for x in range(PLOT):
        for z in range(PLOT):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def base(c):
    """The floors in the pad row (Y 92): deepslate bricks under the walls,
    polished andesite with diorite lines in the hall and the tower's ground
    floor, stone in the turret."""
    for x, z in footprint():
        c.put(x, F0 - 1, z, 'plinth')
    for x, z in hall_cells() | B.box_cells(*TOWER_IN):
        c.put(x, F0 - 1, z, 'hall_line' if (x + z) % 4 == 0 else 'hall_floor')
    for x, z in B.box_cells(TURRET[0] + 1, TURRET[1] - 1, TURRET[2] + 1, TURRET[3] - 1):
        c.put(x, F0 - 1, z, 'floor')
    for x in DOOR_X:
        c.put(x, F0 - 1, WING_Z[0], 'hall_floor')


def wing(c):
    """The hall wing: stone-brick walls on a deepslate base course (Y 93),
    Y 93..99, a deepslate band at the roof slab, barred windows, the front
    door between two diorite pilasters under a chiseled lintel, the roof
    slab (Y 98..99) and a crenellated parapet (Y 100, merlons Y 101)."""
    top = WING_ROOF - 1
    for x, z in wing_walls():
        for y in range(F0, top + 1):
            c.put(x, y, z, 'plinth' if y == F0 else ('accent_b' if y == top - 1 else 'wall'))
    for x, z in hall_cells():
        for y in (top - 1, top):
            c.put(x, y, z, 'floor' if y == top else 'wall')
    for x in DOOR_X:                                        # the door, a chiseled lintel, a panel over it
        c.door(x, F0, WING_Z[0], 'door', facing='-z', hinge='left' if x == DOOR_X[0] else 'right')
        c.put(x, F0 + 2, WING_Z[0], 'feature')
        c.put(x, F0 + 3, WING_Z[0], 'quoin')
    for x in PILASTERS:
        c.put(x, F0, WING_Z[0], 'column_base')
        for y in range(F0 + 1, top - 1):
            c.put(x, y, WING_Z[0], 'column')
        c.put(x, top - 1, WING_Z[0], 'capital')
    windows = (((3, 2), (4, 2), (F0 + 1, F0 + 2, F0 + 3)),            # front, west of the door
               ((10, 2), (11, 2), (F0 + 2, F0 + 3)),                # front, over the trading desk
               ((2, 4), (2, 5), (F0 + 2, F0 + 3)),                  # west, over the display cases
               ((13, 4), (13, 5), (F0 + 2, F0 + 3)))                # east, over the tellers
    for a, b, rows in windows:
        for x, z in (a, b):
            for y in rows:
                c.put(x, y, z, 'bars')
            c.put(x, rows[0] - 1, z, 'quoin')
    B.crenellate(c, sorted(wing_walls()), WING_ROOF)
    for x, z in HALL_LANTERNS:
        c.put(x, top - 2, z, 'lantern', hanging=True)


def tower(c):
    """The vault tower x 7..13, z 7..13: stone-brick walls on the base course
    up to the roof (Y 123), long-and-short polished-andesite quoins, a
    deepslate band at every floor slab, slit windows (barred) on the outer
    faces of floors 0 to 3 (none at the vault), the floor slabs."""
    x0, x1, z0, z1 = TOWER
    bands = {f - SLAB for f in (F1, F2, F3, F4, ROOF)}
    for x, z in B.box_ring(*TOWER):
        corner = x in (x0, x1) and z in (z0, z1)
        for y in range(F0, ROOF):
            if y == F0:
                role = 'plinth'
            elif y in bands:
                role = 'accent_b'
            elif corner and (y - F0) % 2 == 0:
                role = 'quoin'
            else:
                role = 'wall'
            c.put(x, y, z, role)
    for fl in (F1, F2, F3, F4, ROOF):                       # floor slabs
        for x, z in B.box_cells(*TOWER_IN):
            c.put(x, fl - 2, z, 'wall')
            c.put(x, fl - 1, z, 'floor')
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2                  # slits in the middle of the outer faces
    for fl in (F0, F1, F2, F3):
        for y in (fl + 1, fl + 2):
            c.put(x1, y, zm, 'bars')
            c.put(xm, y, z1, 'bars')
            if fl > F0:
                c.put(xm, y, z0, 'bars')                     # north face, over the wing roof
    c.door(COUNT_DOOR[0], F0, COUNT_DOOR[1], 'door', facing='-z', hinge='left')
    c.put(COUNT_DOOR[0], F0 + 2, COUNT_DOOR[1], 'quoin')
    for fl in (F1, F2, F3):
        c.door(TOWER_DOOR[0], fl, TOWER_DOOR[1], 'door', facing='-x', hinge='left')


def turret(c):
    """The stair turret x 3..7, z 9..13: walls (the east wall is the tower's)
    to Y 128 with a crenellated top, a stone newel, the treads (stone-brick
    stairs) and landings (top slabs) of the newel stair, slit windows on the
    west face, the roof slab over the shaft (Y 122..123) and solid masonry
    above it."""
    tx0, tx1, tz0, tz1 = TURRET
    bands = {f - SLAB for f in (F1, F2, F3, F4, ROOF)}
    for x, z in B.box_ring(*TURRET):
        if x == tx1:
            continue                                        # the tower's wall
        for y in range(F0, TURRET_TOP + 1):
            role = 'plinth' if y == F0 else ('accent_b' if y in bands or y == TURRET_TOP else 'wall')
            c.put(x, y, z, role)
    for x, z in B.box_ring(*TURRET):                         # the shared wall above the tower roof
        if x == tx1:
            for y in range(ROOF, TURRET_TOP + 1):
                c.put(x, y, z, 'accent_b' if y == TURRET_TOP else 'wall')
    for x, z in B.box_cells(tx0 + 1, tx1 - 1, tz0 + 1, tz1 - 1):   # the roof over the shaft, solid above
        for y in range(ROOF - SLAB, TURRET_TOP + 1):
            c.put(x, y, z, 'wall')
    nx, nz = NEWEL
    for y in range(F0, ROOF - SLAB):
        c.put(nx, y, nz, 'feature' if (y - F0) % 6 == 0 else 'wall')
    tr, landings, _ = stair()
    for x, y, z, f in tr:
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
    for x, lv, z in landings[1:]:
        c.put(x, lv - 1, z, 'trim_slab', half='top')
    B.crenellate(c, [(x, z) for x, z in B.box_ring(*TURRET)], TURRET_TOP + 1,
                 merlon=lambda x, z: x in (tx0, tx1) and z in (tz0, tz1) or (x, z) in ((5, 9), (5, 13), (3, 11), (7, 11)))
    for y in (F1 + 1, F1 + 2, F3 + 1, F3 + 2):              # slits on the west face
        c.put(tx0, y, nz, 'bars')
    for y in (F2 + 1, F2 + 2, F4 + 1, F4 + 2):
        c.put(nx, y, tz1, 'bars')
    c.door(TURRET_DOOR[0], F0, TURRET_DOOR[1], 'door', facing='-z', hinge='left')
    c.put(TURRET_DOOR[0], F0 + 2, TURRET_DOOR[1], 'quoin')


def hall(c):
    """The trading desk (screen, two tellers, counters, the lintel rail), the
    display cases along the west wall."""
    sx0, sx1, sz0, sz1 = SCREEN
    for x in range(sx0, sx1 + 1):
        for z in range(sz0, sz1 + 1):
            for y in (F0, F0 + 1):
                c.put(x, y, z, 'screen')
    for z in range(sz0, sz1 + 1):
        c.put(sx0, F0 + 2, z, 'lintel', half='top')
    for z, job, item in TELLERS:
        c.remove(sx0 + 1, F0, z)
        c.remove(sx0 + 1, F0 + 1, z)
        c.put(sx0 + 1, F0, z, 'villager', facing='-x')
        c.put(sx1, F0, z, job, facing='-x')
        c.put(sx0, F0, z, 'counter')
        c.remove(sx0, F0 + 1, z)
        frame(c, sx0 - 1, F0, z, '+x', item)
    frame(c, sx0 - 1, F0 + 1, 5, '+x', 'emerald')            # emeralds on the screen between the windows
    for x, z, item in CASES:
        c.put(x, F0, z, 'counter')
        frame(c, x, F0 + 1, z, '-y', item)


def counting_room(c):
    """The tower's ground floor behind the tellers: the counting table with
    coins in frames, chairs, the ledger, shelves, a chest of coin."""
    y = F0
    tx0, tx1, tz0, tz1 = COUNT_TABLE
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            c.put(x, y, z, 'table', half='top')
        c.put(x, y, tz1 + 1, 'chair', facing='+z', half='bottom')
    for (x, z), item in zip(((tx0, tz0), (tx0 + 1, tz1), (tx1, tz0)), ('gold_ingot', 'emerald', 'paper')):
        frame(c, x, y + 1, z, '-y', item)
    c.put(LEDGER[0], y, LEDGER[1], 'lectern', facing='-x')
    for z in (9, 10, 11):
        c.put(12, y, z, 'shelf')
        c.put(12, y + 1, z, 'shelf')
    c.put(8, y, 12, 'chest', facing='+x')
    c.put(8, y, 11, 'chest', facing='+x')
    c.put(10, F1 - SLAB - 1, 9, 'lantern', hanging=True)


def storage(c):
    """Floors 1 to 3 of the tower: lesser valuables and storage.
    Y 99: chests under barrels with frame labels round three walls.
    Y 105: shulker boxes, iron and copper blocks, barrels.
    Y 111: the guard room and the ledger archive: armour stand, chest,
    bookshelves, a lectern."""
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'food', 'arrow', 'gunpowder', 'paper')
    k = 0
    y = F1
    for x in range(9, 13):                                   # north and south walls
        for z, wall in ((8, '-z'), (12, '+z')):
            c.put(x, y, z, 'chest', facing='+z' if z == 8 else '-z')
            c.put(x, y + 1, z, 'barrel', facing='+y')
            frame(c, x, y + 2, z, wall, labels[k % len(labels)])
            k += 1
    for z in (9, 10, 11):                                    # east wall: barrels
        c.put(12, y, z, 'barrel', facing='-x')
        c.put(12, y + 1, z, 'barrel', facing='+y')
    c.put(10, F2 - SLAB - 1, 10, 'lantern', hanging=True)
    y = F2
    for i, x in enumerate(range(9, 13)):
        c.put(x, y, 8, 'shulker')
        c.put(x, y + 1, 8, 'shulker' if i % 2 else 'barrel', **({} if i % 2 else {'facing': '+y'}))
        c.put(x, y, 12, ('iron_store', 'copper_store', 'iron_store', 'barrel')[i],
              **({'facing': '+y'} if i == 3 else {}))
    for z in (9, 10, 11):
        c.put(12, y, z, 'shulker')
        c.put(12, y + 1, z, 'barrel', facing='+y')
    frame(c, 10, y + 2, 8, '-z', 'iron_ingot')
    frame(c, 10, y + 1, 12, '+z', 'redstone')
    c.put(10, F3 - SLAB - 1, 10, 'lantern', hanging=True)
    y = F3
    c.put(12, y, 8, 'stand', facing='-x')
    c.put(12, y, 9, 'chest', facing='-x')
    for x in (9, 10, 11, 12):
        c.put(x, y, 12, 'shelf')
        c.put(x, y + 1, 12, 'shelf')
    c.put(12, y, 11, 'lectern', facing='-x')
    c.put(9, y, 8, 'barrel', facing='+y')
    c.put(10, F4 - SLAB - 1, 10, 'lantern', hanging=True)


def vault(c):
    """The vault on the top floor (Y 117, five rows): the redstone-locked door
    in the wall x 7 (pier z 11, iron doors z 10 and 12, the lever on the
    turret side); a polished-deepslate floor; bullion two high along the east
    wall, the beacon on an iron block, shulker boxes and an ender chest on
    the north wall, chests on the south wall, a display case in the middle,
    elytra, totems, stars and books in frames; the ladder to the roof."""
    y = F4
    for x, z in B.box_cells(*TOWER_IN):
        c.put(x, y - 1, z, 'vault_floor')
    door = B.vault_door(c, VAULT_PIER_Z, y, TOWER[0], outside='-x', along='z')
    for z in (TURRET[2], TURRET[3]):                         # the jambs are the turret's corners: plain masonry outside
        for dy in (0, 1, 2):
            c.put(TOWER[0], y + dy, z, 'wall')
    for (role, h), z in zip((('gold_store', 2), ('diamond_store', 2), ('emerald_store', 2), ('netherite_store', 1),
                             ('debris', 1)), range(8, 13)):
        if (12, z) == LADDER:
            continue
        for k in range(h):
            c.put(12, y + k, z, role)
    for x, role in ((9, 'shulker'), (10, 'iron_store'), (11, 'shulker')):
        c.put(x, y, 8, role)
    c.put(10, y + 1, 8, 'beacon')
    c.put(9, y + 1, 8, 'ender', facing='+z')
    c.put(9, y, 12, 'chest', facing='-z')
    c.put(10, y, 12, 'chest', facing='-z')
    c.put(11, y, 12, 'debris')                               # (the bullion row's last cell is the ladder's)
    c.put(10, y, 10, 'counter')                              # the display case in the middle
    frame(c, 10, y + 1, 10, '-y', 'nether_star')
    for x, item in ((9, 'elytra'), (11, 'totem')):
        frame(c, x, y + 2, 8, '-z', item)
    frame(c, 12, y + 3, 9, '+x', 'enchanted_book')
    frame(c, 12, y + 3, 11, '+x', 'netherite_ingot')
    frame(c, 10, y + 2, 12, '+z', 'diamond')
    c.put(10, ROOF - SLAB - 1, 10, 'lantern', hanging=True)
    B.roof_ladder(c, LADDER[0], LADDER[1], y, ROOF - 1, '+x')
    return door


def crown(c):
    """The tower's crown: a chiseled course under the parapet, the parapet
    (Y 124) with merlons on the corners and the face middles (Y 125, coping
    Y 126): the lookout, reached up the ladder from the vault."""
    x0, x1, z0, z1 = TOWER
    ring = [(x, z) for x, z in B.box_ring(*TOWER) if not (x == x0 and TURRET[2] <= z <= TURRET[3])]
    for x, z in ring:
        c.put(x, ROOF - 3, z, 'feature')
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
    B.crenellate(c, ring, ROOF, merlon=lambda x, z: (x in (x0, x1) and z in (z0, z1)) or (x - x0) % 2 == 0 and z in (z0, z1)
                 or (z - z0) % 2 == 0 and x in (x0, x1))


# ---------------------------------------------------------------- checks
START = (6, GROUND, 0)   # COUNT: on the lane in front of the door


def walk_check(w):
    """Walk from the lane through the door, round the hall to the desk and
    the cases, into the counting room, up the turret stair to each tower
    floor and through the vault door (lever thrown) into the vault."""
    prev = B.walk(w, START, in_plot)
    sx0 = SCREEN[0]
    routes = {
        'hall': B.route(prev, {(6, 4)}, F0),
        'trading desk': B.route(prev, {(sx0 - 1, z) for z, _, _ in TELLERS}, F0),
        'display cases': B.route(prev, B.beside({(x, z) for x, z, _ in CASES}) & hall_cells(), F0),
        'counting room': B.route(prev, {(9, 9), (10, 9)}, F0),
        'stair turret': B.route(prev, {CYCLE[ENTRY]}, F0),
        'storage': B.route(prev, {(10, 10)}, F1),
        'block store': B.route(prev, {(10, 10)}, F2),
        'guard room': B.route(prev, {(10, 10)}, F3),
        'antechamber': B.route(prev, {CYCLE[STOPS[F4]]}, F4),
        'vault': B.route(prev, {(9, 11), (9, 10)}, F4),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()}, info['stands'])
