"""Courtyard bank: concept D, a 2 x 2 plot block (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
FOUR WHOLE 16 x 16 PLOTS, 2 x 2 (32 x 32, one datum, no seam inside):
everything above grade on the usable 28 x 28 (x, z 2..29) inside the 2-block
gravel lane border. The 2 x 2 alternative the large bank's README mentions:
a fortified QUADRANGLE instead of a long block.

  * MASSING: four two-storey RANGES (7 deep: outer walls x / z 3 and 28,
    courtyard walls 9 and 22) round an open COURTYARD 12 x 12 (x, z
    10..21); a square CORNER TOWER 7 x 7 on every corner (to Y 110,
    crenellated); a GATEHOUSE in the middle of the front: two gate towers
    3 x 4 (to Y 109) either side of a gate passage with a PORTCULLIS (iron
    bars, drawn raised) in its arch; at the back-centre the VAULT TOWER 8 x 8
    (x 12..19, z 21..28) rising to a crenellated crown at Y 125, its STAIR
    TURRET 5 x 5 beside it (masonry to Y 129, coping Y 132). Crenellated
    parapets and a wall-walk on every range roof (Y 106).
  * GROUND FLOOR (walking Y 94 on a podium, a step up from the lane):
    through the gate passage into the courtyard. WEST RANGE: the BANKING
    HALL, two storeys tall (Y 94..103), the TRADING DESK along its outer
    wall (four villager tellers in sealed pockets, each beside its job
    block, a lintel rail over the windows), DISPLAY CASES under the
    courtyard windows; the coin store in the back-west tower behind it.
    FRONT RANGE: the guard room (west of the gate, with the front-west
    tower) and the porter's lodge (east) with the stair up. EAST RANGE:
    STORAGE (chest rows). BACK: the archive (east of the vault tower), the
    vault tower's ground-floor store, the stair turret's door.
  * FIRST FLOOR (Y 100): the COUNTING ROOM over the gate (the whole front
    range), the closet in the front-west tower; the front-east tower leads
    on to the EAST RANGE'S BULK STORAGE and the back-east tower store.
  * VAULT TOWER: its ground floor (Y 94, from the courtyard) chests of
    lesser valuables; up its stair turret: floor 1 (Y 100) shulker boxes,
    barrels, iron, floor 2 (Y 106) the guard room and armoury, floor 3
    (Y 112) the metal store (iron and copper blocks), floor 4 (Y 118) THE
    VAULT behind the REDSTONE-LOCKED VAULT DOOR (two
    iron doors either side of an iron pier in the wall between turret and
    tower; the lever on the pier, turret side, is the lock): bullion, the
    beacon, netherite and debris, a display case, items in frames; a ladder
    up to the crown.

The PLOT FRAME: x, z 0..31 from the north-west corner of the north-west plot
(the four plots are x 0..15 / 16..31 by z 0..15 / 16..31), x east, y world
Y, z south: the gate faces north onto the front lane.

Sources: the plot rules, the two-plot usable rule extended to 2 x 2 (no seam
inside) and the walking level Y 93 are the user's (USER); the brief (the
vault high up, lesser valuables and storage below, the vault door with a
redstone lock, display cases and item frames, counting room, villager
trading desk) is the user's (USER); the concept (a 2 x 2 fortified
quadrangle with a gate, a courtyard, corner towers and a vault tower) is the
user's request; every size is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_common as B                               # noqa: E402
from bank_common import frame, box_cells, box_ring    # noqa: E402
from bank_common import PLOT, BORDER, GROUND, PODIUM  # noqa: E402,F401
from blockrender import World                         # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'bank_courtyard'
PLOTS_X, PLOTS_Z = 2, 2                 # USER (request): a 2 x 2 block of plots, four chunks
SITE_X, SITE_Z = PLOT * PLOTS_X, PLOT * PLOTS_Z   # COUNT: 32 x 32
USABLE_X = (BORDER, SITE_X - 1 - BORDER)          # USER: usable x 2..29 (no seam inside a multi-plot module)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)          # USER: usable z 2..29 (28 x 28 in all)

# ---------------------------------------------------------------- levels
F0 = GROUND + PODIUM    # COUNT: ground floor walking level Y 94 (podium 1, as the small and large banks)
STOREY = 6              # USER (style): 4 clear rows + a 2-thick slab
SLAB = 2                # USER (style)
F1 = F0 + STOREY        # COUNT: first floor Y 100 (ranges and vault tower floor 1)
RANGE_ROOF = F1 + STOREY   # COUNT: range roofs (wall-walk) Y 106, roof slab Y 104..105
F2 = RANGE_ROOF         # COUNT: vault tower floor 2 (guard room, armoury) Y 106
F3 = F2 + STOREY        # COUNT: vault tower floor 3 (metal and shulker store) Y 112
F4 = F3 + STOREY        # COUNT: vault tower floor 4, THE VAULT, Y 118
VAULT_ROWS = 5          # ESTIMATE: the vault is 5 clear rows (Y 118..122)
VT_ROOF = F4 + VAULT_ROWS + SLAB   # COUNT: vault tower roof (crown wall-walk) Y 125, slab Y 123..124
TURRET_TOP = VT_ROOF + 4    # ESTIMATE: stair turret masonry to Y 129 (parapet Y 130, merlons Y 131, coping Y 132)
CORNER_TOP = RANGE_ROOF + 4  # ESTIMATE: corner-tower roofs Y 110, merlons Y 111
GATE_TOP = RANGE_ROOF + 3    # ESTIMATE: gate-tower roofs Y 109, merlons Y 110
LEVELS = (F0, F1, F2, F3, F4)   # COUNT: the turret stair serves the vault tower's floors 1..4
VAULT_LEVEL = F4        # COUNT
STORE_LEVEL = F1        # COUNT

# ---------------------------------------------------------------- the quadrangle
OUT = (3, 28)           # ESTIMATE: the ranges' outer walls x / z 3 and 28
IN = (9, 22)            # ESTIMATE: the courtyard walls x / z 9 and 22 (ranges 7 deep, rooms 5 deep)
COURT = (10, 21)        # COUNT: the courtyard x, z 10..21 (12 x 12)
CT = 7                  # ESTIMATE: corner towers 7 x 7, one proud of both faces
CORNERS = {'FL': (2, 2), 'FR': (23, 2), 'RL': (2, 23), 'RR': (23, 23)}   # COUNT: north-west corner of each
GATE_X = (15, 16)       # ESTIMATE: the gate passage x 15..16 through the front range (z 3..9)
GATE_TOWERS = ((12, 14, 2, 5), (17, 19, 2, 5))   # ESTIMATE: gate towers x 12..14 / 17..19, z 2..5 (proud 1)
GATE_ROWS = 4           # ESTIMATE: the passage is 4 rows high (Y 94..97); the portcullis teeth hang in Y 97
VT = (12, 19, 21, 28)   # ESTIMATE: the vault tower x 12..19, z 21..28 at the back-centre (1 into the courtyard)
VT_IN = (13, 18, 22, 27)    # COUNT: its rooms 6 x 6
TURRET = (8, 12, 22, 26)    # ESTIMATE: the stair turret 5 x 5 west of the vault tower (shares the wall x 12)
NEWEL = (10, 24)        # COUNT
CYCLE = ((10, 23), (11, 23), (11, 24), (11, 25), (10, 25), (9, 25), (9, 24), (9, 23))   # COUNT: round the newel
ENTRY = 0               # ESTIMATE: entered from the courtyard through the door (10, 22)
STOPS = {F1: 1, F2: 1, F3: 1, F4: 1}   # ESTIMATE: every floor's landing is (11, 23), its door in the wall x 12 at z 23
TURRET_DOOR = (10, 22)  # ESTIMATE
TOWER_DOOR = (12, 23)   # ESTIMATE: turret -> vault tower on floors 1..3 (the vault door's north leaf on floor 4)
VAULT_PIER_Z = 24       # ESTIMATE: the vault door: pier (12, 24), iron doors z 23 and 25
STUB = (20, 22, 23, 27)     # COUNT: the archive between the vault tower and the back-east tower
FILL = (9, 11, 27, 27)      # COUNT: solid masonry behind the turret

# ---------------------------------------------------------------- ground floor
HALL = (4, 8, 9, 22)    # COUNT: the banking hall (west range) x 4..8, z 9..22, two storeys tall
HALL_DOOR_Z = (15, 16)  # ESTIMATE: double door from the courtyard in the wall x 9
SCREEN_X = (4, 5)       # ESTIMATE: the trading desk along the outer wall: villager pocket x 4, counter x 5
SCREEN_Z = (10, 21)     # ESTIMATE
TELLERS = ((11, 'lectern', 'enchanted_book'), (14, 'smithing', 'pickaxe'), (17, 'grindstone', 'sword'),
           (20, 'cartography', 'compass'))   # ESTIMATE: (z of the villager, its job block at z + 1, what it sells)
#   each teller: the villager at x 4 against the outer wall, its job block beside it (z + 1), screen on its other
#   side, the counter in front (x 5) with the teller window over it and a lintel rail (Y 96) along the desk
CASES = (10, 11, 12, 13, 18, 19, 20, 21)   # ESTIMATE: display cases along x 8 under the courtyard windows
CASE_ITEMS = ('diamond', 'emerald', 'gold_ingot', 'enchanted_book', 'totem', 'elytra', 'netherite_ingot',
              'nether_star')   # ESTIMATE
GUARD = (9, 13, 4, 8)   # COUNT: the guard room (front range, west of the gate)
LODGE = (18, 22, 4, 8)  # COUNT: the porter's lodge (front range, east of the gate), the stair up
LODGE_STAIR = ((20, F0, 8, '+x'), (21, F0 + 1, 8, '+x'), (22, F0 + 2, 8, '-z'), (22, F0 + 3, 7, '-z'),
               (22, F0 + 4, 6, '-z'), (22, F0 + 5, 5, '-z'))   # ESTIMATE: 6 treads, turning, up to (22, 4) at Y 100
LODGE_ARRIVE = (22, 4)  # COUNT
EAST = (23, 27, 9, 22)  # COUNT: the east range's rooms (storage on both floors)
CORNER_ROOMS = {'FL': {F0: (8, 6), F1: (8, 6)}, 'FR': {F1: (23, 4)}, 'RL': {F0: (6, 23)},
                'RR': {F0: (25, 23), F1: (25, 23)}}   # ESTIMATE: tower rooms {level: door (x, z)}; the rest solid
FR_EAST_DOOR = (25, 8)  # ESTIMATE: front-east tower -> the east range, first floor

# ---------------------------------------------------------------- first floor
COUNT_TABLE = (14, 17, 6, 7)    # ESTIMATE: the counting table over the gate passage x 14..17, z 6..7
LEDGER = (10, 6)        # ESTIMATE


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def corner_box(k):
    x, z = CORNERS[k]
    return x, x + CT - 1, z, z + CT - 1


def corner_cells():
    return set().union(*(box_cells(*corner_box(k)) for k in CORNERS))


def gate_tower_cells():
    return set().union(*(box_cells(*g) for g in GATE_TOWERS))


def court_cells():
    return box_cells(COURT[0], COURT[1], COURT[0], COURT[1]) - box_cells(*VT)


def special():
    return corner_cells() | gate_tower_cells() | box_cells(*VT) | box_cells(*TURRET) | box_cells(*FILL)


def outer_ring():
    return box_ring(OUT[0], OUT[1], OUT[0], OUT[1]) - special()


def court_ring():
    return box_ring(IN[0], IN[1], IN[0], IN[1]) - special()


def range_rooms():
    """(x, z) of every range room cell (between the outer and courtyard walls,
    not a tower, the turret or the passage walls)."""
    out = box_cells(OUT[0] + 1, OUT[1] - 1, OUT[0] + 1, OUT[1] - 1) - box_cells(IN[0], IN[1], IN[0], IN[1])
    out |= box_cells(*STUB)
    return out - special()


def passage_walls():
    return {(x, z) for x in (GATE_X[0] - 1, GATE_X[1] + 1) for z in range(OUT[0] + 1, IN[0])} - gate_tower_cells()


def footprint():
    return box_cells(OUT[0], OUT[1], OUT[0], OUT[1]) | special() | {(x, OUT[0] - 1) for x in GATE_X}


def stair():
    return B.newel_stair(CYCLE, ENTRY, LEVELS, STOPS)


def treads():
    return stair()[0] + list(LODGE_STAIR)


def lodge_clear():
    return {(x, y + dy, z) for x, y, z, _ in LODGE_STAIR for dy in range(1, B.HEADROOM + 1)}


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    podium(c)
    ranges(c)
    corner_towers(c)
    gatehouse(c)
    vault_tower(c)
    turret(c)
    courtyard(c)
    hall(c)
    front_range(c)
    east_range(c)
    back(c)
    tower_floors(c)
    door = vault(c)
    st.weather(w)
    walk = walk_check(w)
    tr, landings, stands = stair()
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=treads(), stands=stands, landings=landings)
    return w, info


def terrain(c):
    """The four plots' pad layer: grass on the usable 28 x 28, the gravel lane
    in the 2-block border (no seam lanes inside)."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def podium(c):
    """Deepslate-brick podium (Y 92..93) under the whole quadrangle, the
    courtyard's paving and the rooms' floors in its top row, the steps up to
    the gate."""
    for x, z in footprint():
        c.put(x, GROUND - 1, z, 'plinth')
        c.put(x, GROUND, z, 'plinth')
    for x, z in range_rooms() | box_cells(*VT_IN) | {(x, z) for x in GATE_X for z in range(OUT[0], IN[0] + 1)}:
        c.put(x, GROUND, z, 'hall_line' if (x + z) % 5 == 0 else 'hall_floor')
    for x in GATE_X:
        c.put(x, GROUND, OUT[0] - 1, 'step', facing='+z', half='bottom')


def ranges(c):
    """The range walls Y 94..105 (deepslate bands at the floor and roof
    slabs), the first-floor slab (not in the two-storey hall nor the
    archive), the roof slab, crenellated outer parapets (Y 106, merlons
    Y 107) and coped courtyard parapets: the wall-walk."""
    bands = (F1 - SLAB, RANGE_ROOF - SLAB)
    for x, z in outer_ring() | court_ring() | box_cells(*FILL):
        for y in range(F0, RANGE_ROOF):
            c.put(x, y, z, 'accent_b' if y in bands else 'wall')
    hall = box_cells(*HALL)
    for x, z in range_rooms():
        for fl in ((RANGE_ROOF,) if (x, z) in hall or (x, z) in box_cells(*STUB) else (F1, RANGE_ROOF)):
            c.put(x, fl - 2, z, 'wall')
            c.put(x, fl - 1, z, 'floor')
    for x, z in passage_walls():
        for y in range(F0, F0 + GATE_ROWS):
            c.put(x, y, z, 'wall')
    B.crenellate(c, sorted(outer_ring()), RANGE_ROOF)
    for x, z in court_ring() | box_cells(*FILL):
        c.put(x, RANGE_ROOF, z, 'wall')
        c.put(x, RANGE_ROOF + 1, z, 'coping', half='bottom')
    # windows: (cells, rows)
    win = [
        ([(10, 3), (11, 3), (20, 3), (21, 3)], (F1 + 1, F1 + 2)),            # counting room, front
        ([(10, 3), (21, 3)], (F0 + 1, F0 + 2)),                               # guard room and lodge slits
        ([(11, 9), (12, 9), (19, 9), (20, 9)], (F1 + 1, F1 + 2)),            # counting room, courtyard side
        ([(11, 9), (19, 9)], (F0 + 1, F0 + 2)),
        ([(9, 11), (9, 12), (9, 19), (9, 20)], tuple(range(F0 + 2, F1 + 2))),   # the hall's tall windows
        ([(3, 13), (3, 19)], tuple(range(F0 + 3, F1 + 2))),                  # the hall, outer wall over the desk
        ([(22, 12), (22, 13), (22, 18), (22, 19)], (F0 + 1, F0 + 2, F1 + 1, F1 + 2)),   # east range, courtyard
        ([(28, 12), (28, 16), (28, 19)], (F0 + 1, F0 + 2, F1 + 1, F1 + 2)),  # east range, outer slits
        ([(21, 28)], (F0 + 2, F0 + 3, F0 + 6, F0 + 7)),                      # archive, back
    ]
    for cells, rows in win:
        for x, z in cells:
            for y in rows:
                c.put(x, y, z, 'bars')


def corner_towers(c):
    """Four corner towers 7 x 7 to Y 109 (crenellated Y 110..112): quoins,
    bands, slits on the outer faces; solid except the rooms in CORNER_ROOMS
    (5 x 5, four rows high, a door into the range)."""
    bands = (F1 - SLAB, RANGE_ROOF - SLAB, CORNER_TOP - 1)
    for k in CORNERS:
        x0, x1, z0, z1 = corner_box(k)
        for x, z in box_cells(x0, x1, z0, z1):
            corner = x in (x0, x1) and z in (z0, z1)
            ring = x in (x0, x1) or z in (z0, z1)
            for y in range(F0, CORNER_TOP):
                role = 'accent_b' if y in bands and ring else ('quoin' if corner and (y - F0) % 2 == 0 else 'wall')
                c.put(x, y, z, 'floor' if not ring and y == CORNER_TOP - 1 else role)
        for lv, (dx, dz) in CORNER_ROOMS.get(k, {}).items():
            for x, z in box_cells(x0 + 1, x1 - 1, z0 + 1, z1 - 1):
                c.put(x, lv - 1, z, 'floor')
                for y in range(lv, lv + 4):
                    c.remove(x, y, z)
            c.door(dx, lv, dz, 'door', facing='+x' if dx in (x0, x1) else '+z', hinge='left')
        xm, zm = x0 + 3, z0 + 3
        ox = x0 if x0 < 16 else x1
        oz = z0 if z0 < 16 else z1
        for y0 in (F0 + 1, F1 + 1, RANGE_ROOF + 1):
            for y in (y0, y0 + 1):
                c.put(ox, y, zm, 'bars')
                c.put(xm, y, oz, 'bars')
        B.crenellate(c, sorted(box_ring(x0, x1, z0, z1)), CORNER_TOP,
                     merlon=lambda x, z, x0=x0, x1=x1, z0=z0, z1=z1: (x - x0) % 3 == 0 and z in (z0, z1)
                     or (z - z0) % 3 == 0 and x in (x0, x1))
    c.door(FR_EAST_DOOR[0], F1, FR_EAST_DOOR[1], 'door', facing='+z', hinge='left')   # on to the east range


def gatehouse(c):
    """Two gate towers 3 x 4 (solid, to Y 108, crenellated Y 109..111); the
    gate arch in the front wall between them: a 2-wide opening 3 rows high,
    the PORTCULLIS (iron bars, drawn raised: its teeth hang in the top row of
    the passage), a chiseled head; the passage through the front range
    (4 rows high, a lantern), the inner double door to the courtyard."""
    for g in GATE_TOWERS:
        x0, x1, z0, z1 = g
        for x, z in box_cells(*g):
            corner = x in (x0, x1) and z in (z0, z1)
            for y in range(F0, GATE_TOP):
                role = 'accent_b' if y in (F1 - SLAB, RANGE_ROOF - SLAB, GATE_TOP - 1) else (
                    'quoin' if corner and (y - F0) % 2 == 0 else 'wall')
                c.put(x, y, z, role)
        B.crenellate(c, sorted(box_ring(*g)), GATE_TOP, merlon=lambda x, z, x0=x0, x1=x1, z0=z0, z1=z1:
                     (x in (x0, x1) and z in (z0, z1)) or (x == x0 + 1 and z == z0))
        for y in (F1 + 1, F1 + 2):                          # slits facing the lane
            c.put(x0 + 1, y, z0, 'bars')
    z = OUT[0]
    for x in GATE_X:
        for y in range(F0, F0 + GATE_ROWS):
            for zz in range(z, IN[0] + 1):
                c.remove(x, y, zz)
        c.put(x, F0 + GATE_ROWS - 1, z, 'bars')              # the portcullis, raised
        c.put(x, F0 + GATE_ROWS, z, 'feature')               # the arch head
        c.put(x, F0 + GATE_ROWS + 1, z, 'accent_a')
    c.put(GATE_X[0], F0 + GATE_ROWS - 1, 6, 'lantern', hanging=True)
    for x, h in zip(GATE_X, ('left', 'right')):              # inner double door
        c.door(x, F0, IN[0], 'door', facing='-z', hinge=h)
        for y in range(F0 + 2, F0 + GATE_ROWS):
            c.put(x, y, IN[0], 'feature' if y == F0 + 2 else 'wall')


def vault_tower(c):
    """The vault tower x 12..19, z 21..28: walls to Y 124 with quoins and a
    band at every floor slab, the floor slabs, slit windows (none at the
    vault), a chiseled course and the crenellated crown (Y 125..127), the
    door from the courtyard."""
    x0, x1, z0, z1 = VT
    bands = {f - SLAB for f in (F1, F2, F3, F4, VT_ROOF)}
    for x, z in box_ring(*VT):
        corner = x in (x0, x1) and z in (z0, z1)
        for y in range(F0, VT_ROOF):
            role = 'accent_b' if y in bands else ('quoin' if corner and (y - F0) % 2 == 0 else 'wall')
            c.put(x, y, z, role)
        c.put(x, VT_ROOF - 3, z, 'feature')
    for fl in (F1, F2, F3, F4, VT_ROOF):
        for x, z in box_cells(*VT_IN):
            c.put(x, fl - 2, z, 'wall')
            c.put(x, fl - 1, z, 'floor')
    for fl in (F1, F2, F3):                                  # slits: front (over the courtyard) and back
        for y in (fl + 1, fl + 2):
            for x in (15, 16):
                c.put(x, y, z0, 'bars')
                c.put(x, y, z1, 'bars')
    for y in (F0 + 1, F0 + 2):
        c.put(15, y, z1, 'bars')
        c.put(16, y, z1, 'bars')
    for y in (F2 + 1, F2 + 2, F3 + 1, F3 + 2):
        c.put(x1, y, 24, 'bars')
        c.put(x0, y, 27, 'bars')
    for x, h in zip((15, 16), ('left', 'right')):
        c.door(x, F0, z0, 'door', facing='-z', hinge=h)
        c.put(x, F0 + 2, z0, 'feature')
    ring = [(x, z) for x, z in box_ring(*VT) if not (x == x0 and TURRET[2] <= z <= TURRET[3])]
    B.crenellate(c, ring, VT_ROOF, merlon=lambda x, z: (x in (x0, x1) and z in (z0, z1))
                 or (x - x0) % 2 == 1 and z in (z0, z1) or (z - z0) % 2 == 1 and x in (x0, x1))


def turret(c):
    """The stair turret x 8..12, z 22..26 (shares the vault tower's wall at
    x 12 and the back-west tower's at x 8): walls to Y 129, crenellated; the
    newel stair with its landings; the roof over the shaft (Y 123..124),
    solid above; the door from the courtyard; the doors into the vault tower
    on floors 1 to 3."""
    x0, x1, z0, z1 = TURRET
    bands = {f - SLAB for f in (F1, F2, F3, F4, VT_ROOF)}
    for x, z in box_ring(*TURRET):
        lo = VT_ROOF if x == x1 else F0                      # x 12 is the vault tower's wall below its roof
        for y in range(lo, TURRET_TOP + 1):
            c.put(x, y, z, 'accent_b' if y in bands or y == TURRET_TOP else 'wall')
    for x, z in box_cells(x0 + 1, x1 - 1, z0 + 1, z1 - 1):
        c.put(x, F0 - 1, z, 'floor')
        for y in range(VT_ROOF - SLAB, TURRET_TOP + 1):
            c.put(x, y, z, 'wall')
    nx, nz = NEWEL
    for y in range(F0, VT_ROOF - SLAB):
        c.put(nx, y, nz, 'feature' if (y - F0) % 6 == 0 else 'wall')
    tr, landings, _ = stair()
    for x, y, z, f in tr:
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
    for x, lv, z in landings[1:]:
        c.put(x, lv - 1, z, 'trim_slab', half='top')
    for y in (RANGE_ROOF + 2, RANGE_ROOF + 3, F3 + 2, F3 + 3, F4 + 1, F4 + 2):   # slits over the courtyard
        c.put(nx, y, z0, 'bars')
    B.crenellate(c, sorted(box_ring(*TURRET)), TURRET_TOP + 1,
                 merlon=lambda x, z: (x in (x0, x1) and z in (z0, z1)) or (x, z) in ((nx, z0), (nx, z1), (x0, nz)))
    c.door(TURRET_DOOR[0], F0, TURRET_DOOR[1], 'door', facing='-z', hinge='left')
    c.put(TURRET_DOOR[0], F0 + 2, TURRET_DOOR[1], 'quoin')
    for fl in (F1, F2, F3):
        c.door(TOWER_DOOR[0], fl, TOWER_DOOR[1], 'door', facing='-x', hinge='left')


def courtyard(c):
    """The courtyard paving (Y 93): stone bricks, a polished-andesite walk on
    the gate axis to the vault tower door, diorite edging; two lantern posts."""
    for x, z in court_cells():
        role = 'hall_floor' if x in GATE_X else ('pave_line' if x in (14, 17) else 'pave')
        c.put(x, GROUND, z, role)
    for x, z in ((11, 11), (20, 11)):
        c.put(x, F0, z, 'post')
        c.put(x, F0 + 1, z, 'lantern')


def hall(c):
    """The banking hall (west range, two storeys): the trading desk along the
    outer wall (four tellers, each beside its job block behind a counter, a
    lintel rail along the desk), display cases under the courtyard windows,
    the double door from the courtyard, lanterns."""
    sx0, sx1 = SCREEN_X
    for z in range(SCREEN_Z[0], SCREEN_Z[1] + 1):
        for x in (sx0, sx1):
            for y in (F0, F0 + 1):
                c.put(x, y, z, 'screen')
        c.put(sx1, F0 + 2, z, 'lintel', half='top')
    for z, job, item in TELLERS:
        c.remove(sx0, F0, z)
        c.remove(sx0, F0 + 1, z)
        c.put(sx0, F0, z, 'villager', facing='+x')
        c.put(sx0, F0, z + 1, job, facing='+x')              # the job block beside it (screen over it)
        c.put(sx1, F0, z, 'counter')
        c.remove(sx1, F0 + 1, z)
        frame(c, sx1 + 1, F0, z, '-x', item)
    for z in (13, 16, 19):
        frame(c, sx1 + 1, F0 + 1, z, '-x', 'emerald')
    for z, item in zip(CASES, CASE_ITEMS):
        c.put(HALL[1], F0, z, 'counter')
        frame(c, HALL[1], F0 + 1, z, '-y', item)
    for z, h in zip(HALL_DOOR_Z, ('left', 'right')):
        c.door(IN[0], F0, z, 'door', facing='-x', hinge=h)
        c.put(IN[0], F0 + 2, z, 'feature')
    for z in (12, 19):
        c.put(6, RANGE_ROOF - SLAB - 1, z, 'lantern', hanging=True)
    x0, x1, z0, z1 = corner_box('RL')                        # the coin store behind the desk
    for x in range(x0 + 1, x1):
        c.put(x, F0, z1 - 1, 'chest', facing='-z')
    c.put(x0 + 1, F0, z0 + 2, 'barrel', facing='+y')
    c.put(x0 + 1, F0, z0 + 3, 'barrel', facing='+y')
    frame(c, x0 + 3, F0 + 2, z1 - 1, '+z', 'emerald')


def front_range(c):
    """Ground floor: the guard room (armour stands, chest, barrel; the
    front-west tower beyond it) and the porter's lodge with its turning
    stair. First floor: the counting room over the gate (table with coins
    in frames, chairs, the ledger, shelves, chests), the closet in the
    front-west tower; a rail round the stairwell."""
    y = F0
    c.door(GATE_X[0] - 1, y, 7, 'door', facing='-x', hinge='left')
    c.door(GATE_X[1] + 1, y, 7, 'door', facing='+x', hinge='left')
    c.put(9, y, 4, 'stand', facing='+z')
    c.put(10, y, 4, 'stand', facing='+z')
    c.put(9, y, 8, 'chest', facing='+x')
    c.put(13, y, 8, 'barrel', facing='+y')
    c.put(11, F1 - SLAB - 1, 6, 'lantern', hanging=True)
    x0, x1, z0, z1 = corner_box('FL')
    c.put(x0 + 1, y, z0 + 1, 'stand', facing='+z')
    c.put(x0 + 2, y, z0 + 1, 'chest', facing='+z')
    for x, yy, z, f in LODGE_STAIR:
        c.put(x, yy, z, 'trim_stairs', facing=f, half='bottom')
    for p in lodge_clear():                                 # headroom through the first-floor slab
        c.remove(*p)
    c.put(18, y, 6, 'lectern', facing='+x')                  # the porter's desk
    c.put(20, y, 4, 'barrel', facing='+y')
    y = F1
    for z in (6, 7, 8):                                     # a rail along the stairwell
        c.put(21, y, z, 'rail')
    tx0, tx1, tz0, tz1 = COUNT_TABLE
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            c.put(x, y, z, 'table', half='top')
        c.put(x, y, tz1 + 1, 'chair', facing='+z', half='bottom')
    for x in GATE_X:
        c.put(x, y, tz0 - 1, 'chair', facing='-z', half='bottom')
    for (x, z), item in zip(((tx0, tz0), (tx0 + 1, tz1), (tx0 + 2, tz0), (tx1, tz1)),
                            ('gold_ingot', 'emerald', 'paper', 'diamond')):
        frame(c, x, y + 1, z, '-y', item)
    c.put(LEDGER[0], y, LEDGER[1], 'lectern', facing='+x')
    for x in (9, 10, 11):
        c.put(x, y, 4, 'shelf')
        c.put(x, y + 1, 4, 'shelf')
    c.put(9, y, 8, 'chest', facing='+x')
    c.put(9, y, 7, 'chest', facing='+x')
    c.put(20, y, 8, 'chest', facing='-z')
    for x in (12, 19):
        c.put(x, RANGE_ROOF - SLAB - 1, 7, 'lantern', hanging=True)
    for x in (x0 + 1, x0 + 2, x0 + 3):                      # the closet in the front-west tower
        c.put(x, y, z0 + 1, 'chest', facing='+z')
    x0, x1, z0, z1 = corner_box('FR')
    c.put(x1 - 1, y, z0 + 1, 'barrel', facing='+y')
    c.put(x1 - 1, y, z0 + 2, 'barrel', facing='+y')
    c.put(x1 - 1, y, z0 + 3, 'shulker')


def east_range(c):
    """Storage on both floors of the east range: chests under barrels with
    frame labels along the outer wall, an island of chests down the middle,
    barrels along the courtyard wall; tower stores in the back-east tower."""
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'arrow', 'food', 'leather', 'paper', 'wheat',
              'gunpowder', 'bone_meal')
    k = 0
    x0, x1, z0, z1 = EAST
    for y in (F0, F1):
        for z in range(z0 + 1, z1):
            c.put(x1, y, z, 'chest', facing='-x')
            c.put(x1, y + 1, z, 'barrel', facing='+y')
            frame(c, x1, y + 2, z, '+x', labels[k % len(labels)])
            k += 1
        for z in range(z0 + 2, z1 - 1):
            c.put(x0 + 2, y, z, 'chest', facing='-x' if z % 2 else '+x')
            c.put(x0 + 2, y + 1, z, 'barrel', facing='+y')
            frame(c, x0 + 2, y + 2, z, '-y', labels[k % len(labels)])
            k += 1
        for z in (z0 + 1, z0 + 2, z1 - 2, z1 - 1):
            c.put(x0, y, z, 'barrel', facing='+x')
    for z in HALL_DOOR_Z:                                     # door from the courtyard
        c.door(IN[1], F0, z, 'door', facing='+x', hinge='left' if z == HALL_DOOR_Z[0] else 'right')
    c.put(x0 + 1, F1 - SLAB - 1, 14, 'lantern', hanging=True)
    c.put(x0 + 1, RANGE_ROOF - SLAB - 1, 17, 'lantern', hanging=True)
    x0, x1, z0, z1 = corner_box('RR')
    for y in (F0, F1):
        for x, z in box_cells(x0 + 1, x1 - 1, z0 + 2, z1 - 1):
            if x == x0 + 2:
                continue                                     # the aisle from the door
            c.put(x, y, z, 'shulker' if (x + z) % 3 == 0 else 'barrel', **({} if (x + z) % 3 == 0 else {'facing': '+y'}))


def back(c):
    """The archive (x 20..22, z 23..27, two storeys tall): bookshelves, a
    lectern, chests; its door from the courtyard."""
    x0, x1, z0, z1 = STUB
    c.door(21, F0, IN[1], 'door', facing='-z', hinge='left')
    for y in range(F0, F0 + 4):
        for z in range(z0 + 1, z1 + 1):
            c.put(x1, y, z, 'shelf')
        for z in range(z0 + 2, z1 + 1):
            c.put(x0, y, z, 'shelf')
    c.put(21, F0, z1, 'lectern', facing='-z')
    c.put(21, RANGE_ROOF - SLAB - 1, 25, 'lantern', hanging=True)


def tower_floors(c):
    """The vault tower below the vault. Ground floor (Y 94, from the
    courtyard): lesser valuables: chests under barrels with frame labels
    round three walls. Floor 1 (Y 100): shulker boxes, barrels, iron and
    copper blocks, an ender chest. Floor 2 (Y 106): the guard room and
    armoury: armour stands, chests, a lectern, barrels. Floor 3 (Y 112): the
    metal store: iron and copper blocks, shulker boxes, barrels."""
    x0, x1, z0, z1 = VT_IN
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'arrow', 'food', 'gunpowder', 'paper')
    k = 0
    y = F0
    for x in range(x0, x1 + 1):
        c.put(x, y, z1, 'chest', facing='-z')
        c.put(x, y + 1, z1, 'barrel', facing='+y')
        frame(c, x, y + 2, z1, '+z', labels[k % len(labels)])
        k += 1
    for z in range(z0 + 1, z1):
        for x, f, wall in ((x0, '+x', '-x'), (x1, '-x', '+x')):
            c.put(x, y, z, 'chest', facing=f)
            c.put(x, y + 1, z, 'barrel', facing='+y')
            frame(c, x, y + 2, z, wall, labels[k % len(labels)])
            k += 1
    c.put(15, F1 - SLAB - 1, 24, 'lantern', hanging=True)
    y = F1
    for x in range(x0 + 2, x1 + 1):
        c.put(x, y, z1, 'shulker')
        c.put(x, y + 1, z1, 'shulker' if x % 2 else 'barrel', **({} if x % 2 else {'facing': '+y'}))
    for z in range(z0, z1):
        c.put(x1, y, z, ('iron_store', 'copper_store', 'barrel', 'shulker', 'iron_store')[(z - z0) % 5],
              **({'facing': '+y'} if (z - z0) % 5 == 2 else {}))
    c.put(x0, y, z1, 'ender', facing='+x')
    c.put(x0 + 1, y, z1, 'barrel', facing='+y')
    frame(c, 15, y + 2, z1, '+z', 'iron_ingot')
    c.put(15, F2 - SLAB - 1, 24, 'lantern', hanging=True)
    y = F2
    for x in (x1, ):
        for z in (z0 + 2, z0 + 3):
            c.put(x, y, z, 'stand', facing='-x')
    for x in (x0 + 1, x0 + 2, x0 + 3):
        c.put(x, y, z1, 'chest', facing='-z')
    c.put(x1, y, z1, 'lectern', facing='-z')
    c.put(x1, y, z0, 'barrel', facing='+y')
    frame(c, x1, y + 2, z0 + 2, '+x', 'sword')
    frame(c, x1, y + 2, z0 + 3, '+x', 'shield')
    c.put(15, F3 - SLAB - 1, 24, 'lantern', hanging=True)
    y = F3
    for z in range(z0 + 2, z1 + 1):                         # the metal store: iron and copper blocks, shulker boxes
        c.put(x1, y, z, ('iron_store', 'copper_store')[z % 2])
        c.put(x1, y + 1, z, 'shulker')
    for x in range(x0 + 1, x1):
        c.put(x, y, z1, 'shulker')
        c.put(x, y + 1, z1, 'barrel', facing='+y')
    frame(c, 15, y + 2, z1, '+z', 'iron_ingot')
    frame(c, x1, y + 2, 25, '+x', 'redstone')
    c.put(15, F4 - SLAB - 1, 24, 'lantern', hanging=True)


def vault(c):
    """The vault (floor 4, Y 118, five rows): the redstone-locked door in the
    wall x 12; a polished-deepslate floor; bullion two high along the east
    wall, the beacon on an iron block and chests on the south wall, shulker
    boxes and an ender chest on the north wall, a display-case island in
    the middle, items in frames; the ladder to the crown (the lookout)."""
    y = F4
    x0, x1, z0, z1 = VT_IN
    for x, z in box_cells(*VT_IN):
        c.put(x, y - 1, z, 'vault_floor')
    door = B.vault_door(c, VAULT_PIER_Z, y, VT[0], outside='-x', along='z')
    for (role, h), z in zip((('gold_store', 2), ('diamond_store', 2), ('emerald_store', 2), ('gold_store', 2),
                             ('netherite_store', 1), ('debris', 1)), range(z0, z1 + 1)):
        for k in range(h):
            c.put(x1, y + k, z, role)
    for x, role in ((14, 'shulker'), (15, 'ender'), (16, 'shulker'), (17, 'shulker')):
        c.put(x, y, z0, role, **({'facing': '+z'} if role == 'ender' else {}))
    c.put(15, y, z1, 'iron_store')
    c.put(15, y + 1, z1, 'beacon')
    for x in (14, 16, 17):
        c.put(x, y, z1, 'chest', facing='-z')
    for (x, z), item in zip(((15, 24), (16, 24), (15, 25), (16, 25)), ('diamond', 'emerald', 'nether_star', 'totem')):
        c.put(x, y, z, 'counter')
        frame(c, x, y + 1, z, '-y', item)
    for z, item in zip(range(z0 + 1, z1), ('elytra', 'totem', 'enchanted_book', 'nether_star')):
        frame(c, x1, y + 2, z, '+x', item)
    frame(c, 15, y + 2, z0, '-z', 'elytra')
    frame(c, 17, y + 2, z1, '+z', 'netherite_ingot')
    c.put(15, VT_ROOF - SLAB - 1, 24, 'lantern', hanging=True)
    B.roof_ladder(c, x0, z1, y, VT_ROOF - 1, '-x')
    return door


# ---------------------------------------------------------------- checks
START = (15, GROUND, 0)   # COUNT: on the lane in front of the gate steps


def walk_check(w):
    """Walk from the lane up the step, under the portcullis, through the
    passage into the courtyard; round every ground-floor room; up the
    lodge stair to the counting room and on through the front-east tower to
    the east range's first floor; up the turret stair to the vault tower's
    floors and through the vault door (lever thrown) into the vault."""
    prev = B.walk(w, START, in_plot)
    vx = VT[0]
    routes = {
        'gate passage': B.route(prev, {(GATE_X[0], 6)}, F0),
        'courtyard': B.route(prev, {(15, 15)}, F0),
        'banking hall': B.route(prev, {(7, 15)}, F0),
        'trading desk': B.route(prev, {(SCREEN_X[1] + 1, z) for z, _, _ in TELLERS}, F0),
        'display cases': B.route(prev, {(HALL[1] - 1, z) for z in CASES}, F0),
        'coin store': B.route(prev, {(6, 24)}, F0),
        'guard room': B.route(prev, {(11, 6)}, F0),
        'guard tower': B.route(prev, {(6, 6)}, F0),
        'porter\'s lodge': B.route(prev, {(19, 7)}, F0),
        'storage': B.route(prev, {(24, 15)}, F0),
        'tower store': B.route(prev, {(25, 25)}, F0),
        'archive': B.route(prev, {(21, 25)}, F0),
        'vault tower store': B.route(prev, {(15, 24)}, F0),
        'stair turret': B.route(prev, {CYCLE[ENTRY]}, F0),
        'counting room': B.route(prev, B.beside(box_cells(*COUNT_TABLE)), F1),
        'counting closet': B.route(prev, {(6, 6)}, F1),
        'bulk storage': B.route(prev, {(24, 15)}, F1),
        'lesser valuables': B.route(prev, {(14, 24)}, F1),
        'armoury': B.route(prev, {(15, 24)}, F2),
        'metal store': B.route(prev, {(14, 24)}, F3),
        'antechamber': B.route(prev, {CYCLE[STOPS[F4]]}, F4),
        'vault': B.route(prev, {(vx + 2, 24), (vx + 2, 23)}, F4),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()}, info['stands'])
