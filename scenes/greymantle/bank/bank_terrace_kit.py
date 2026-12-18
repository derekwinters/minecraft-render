"""Terrace bank: concept D, two plots side by side (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
TWO whole 16 x 16 plots side by side (32 x 16, two chunks, like the large
bank), everything above grade on the usable 28 x 12 (x 2..29, z 2..13), no
seam inside. Where the large bank is a long block with corner towers and a
colonnade, the terrace bank is a STEPPED PYRAMID: wide, heavy, low tiers
that step back to a compact armoured strongbox at the summit. No towers, no
columns, no merlons.

  * MASSING, three steps: TIER 1 (the hall) 26 x 10 (walls x 3..28,
    z 3..12, to Y 101) on a battered deepslate-brick base (x 2..29, z 2..13,
    a sloped course of stairs at Y 95); TIER 2 (storage and counting) 18 x 9
    (x 7..24, z 4..12, Y 102..107), set back 4 at each end and 1 at the
    front; the VAULT BLOCK 12 x 8 (x 10..21, z 5..12, Y 108..115), set back
    3 more at each end and 1 at the front: the summit. The back is sheer
    from the hall to the lid; the front and the ends step.
  * The TERRACES: tier 1's roof (Y 102) is a walkable terrace at each end
    (x 4..6 and 25..27, 3 wide) behind a coped parapet; tier 2's roof
    (Y 108) a terrace at each end of the vault block (x 8..9 and 22..23).
    An EXTERNAL STAIR (6 treads, solid under) climbs each end of tier 2
    from terrace 1 to terrace 2; doors lead from tier 2 onto terrace 1.
  * GROUND TIER (walking Y 94, up a step from the lane through a portal):
    the TRADING HALL, 24 x 8 and six rows high: a LONG COUNTER across the
    back (x 14..26) with four villager tellers in pockets behind it, each
    beside its job block under a lintel rail; DISPLAY CASES along the front
    wall; a straight stair of 8 treads along the back of the west end.
  * SECOND TIER (Y 102): the COUNTING ROOM at the west end (table with coins
    in frames, chairs, the ledger, shelves) and the STORAGE in the rest
    (chests under barrels in rows with labels in frames, a chest island,
    shulker boxes), parted by the solid spine of the vault stair.
  * SUMMIT (Y 108): THE VAULT in the strongbox: deepslate-brick walls two
    thick all round, no windows, two iron-block bands, iron corner straps
    and a lock plate on the front, a two-thick lid with a chamfered rim. The
    stair comes up into an antechamber at the west end; the
    REDSTONE-LOCKED VAULT DOOR (two iron doors either side of an iron pier;
    the lever on the pier is the lock) opens east into the vault: a beacon
    on a 3 x 3 base of precious blocks, bullion two high, netherite, chests,
    an ender chest, shulker boxes, elytra, totems, a nether star and books
    in frames.

The PLOT FRAME: x 0..31, z 0..15 from the west plot's north-west corner, x
east, y world Y, z south: the door faces north onto the front lane.

Sources: the plot rules and the walking level Y 93 are the user's (USER);
the brief (a stepped ziggurat / strongbox massing on two plots, wide heavy
lower tiers stepping back in terraces with battered walls and parapet edges,
an armoured vault block at the summit with thick deepslate walls, few or no
windows and iron bands; the trading hall with a long counter on the ground
tier, storage and the counting room on the second, the vault at the summit;
walkable terraces with external stairs; a redstone-locked vault door,
display cases and item frames, a counting room, a villager trading desk) is
the user's (USER); every size is an ESTIMATE.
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

NAME = 'bank_terrace'
SITE_X, SITE_Z = 2 * PLOT, PLOT        # USER: two whole plots side by side, 32 x 16 (two chunks)
USABLE_X = (BORDER, SITE_X - 1 - BORDER)   # USER: usable x 2..29 (28)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)   # USER: usable z 2..13 (12)

# ---------------------------------------------------------------- levels
F0 = GROUND + PODIUM    # COUNT: the hall's walking level Y 94 (floor Y 93, up a step from the lane)
HALL_ROWS = 6           # ESTIMATE: the hall is 6 clear rows (Y 94..99)
SLAB = 2                # USER (style): floor and roof slabs 2 thick
F1 = F0 + HALL_ROWS + SLAB   # COUNT: tier 2 floor and terrace 1, Y 102
TIER2_ROWS = 4          # USER (style): 4 clear rows (Y 102..105)
F2 = F1 + TIER2_ROWS + SLAB  # COUNT: the vault floor and terrace 2, Y 108
VAULT_ROWS = 5          # ESTIMATE: the vault is 5 clear rows (Y 108..112)
LID = F2 + VAULT_ROWS   # COUNT: the strongbox lid Y 113..114 (two thick)
LID_TOP = LID + SLAB    # COUNT: the lid's chamfered rim Y 115 (22 over the lane)
LEVELS = (F0, F1, F2)   # COUNT
VAULT_LEVEL = F2        # COUNT
STORE_LEVEL = F1        # COUNT

# ---------------------------------------------------------------- massing (x0, x1, z0, z1, inclusive)
BASE = (2, 29, 2, 13)   # USER (the usable area) / ESTIMATE: the battered base, deepslate bricks Y 93..94, stairs Y 95
TIER1 = (3, 28, 3, 12)  # ESTIMATE: tier 1 walls (26 x 10), Y 93..101, parapet Y 102..103
HALL = (4, 27, 4, 11)   # COUNT: the hall inside, 24 x 8
TIER2 = (7, 24, 4, 12)  # ESTIMATE: tier 2 walls (18 x 9), Y 102..107, parapet Y 108..109: back flush with tier 1
TIER2_IN = (8, 23, 5, 11)    # COUNT: tier 2 inside, 16 x 7
VAULT = (10, 21, 5, 12)      # ESTIMATE: the strongbox (12 x 8), Y 108..115, walls two thick
VAULT_IN = (12, 19, 7, 10)   # COUNT: inside the strongbox, 8 x 4
WALL_THICK = 2          # ESTIMATE: the strongbox's deepslate walls are two thick on every side
BANDS = (F2 + 1, F2 + 4)     # ESTIMATE: the iron-block bands round the strongbox, Y 109 and Y 112
LOCK_PLATE = ((15, 16), (F2 + 2, F2 + 3))   # ESTIMATE: the iron lock plate on the strongbox's front face

# ---------------------------------------------------------------- the front portal
DOOR_X = (15, 16)       # COUNT: the double door on the middle of the front (z 3)
PORTAL_JAMBS = (14, 17)  # ESTIMATE: polished-diorite jambs standing on the base course (z 2), Y 93..97

# ---------------------------------------------------------------- hall
DESK = (14, 26)         # ESTIMATE: the long counter x 14..26: counter row z 9, tellers z 10, back screen z 11
TELLERS = ((15, 'lectern', 'enchanted_book'), (18, 'smithing', 'diamond'), (21, 'blast_furnace', 'chestplate'),
           (24, 'brewing_stand', 'potion'))   # ESTIMATE: (villager x, job block, what it sells); job block at x + 1
CASES = ((5, 'diamond'), (7, 'emerald'), (9, 'gold_ingot'), (22, 'enchanted_book'), (24, 'totem'),
         (26, 'netherite_ingot'))   # ESTIMATE: display cases along the front wall (z 4): (x, item)
HALL_LANTERNS = ((7, 7), (12, 6), (20, 6), (25, 6))   # ESTIMATE: hung from the hall ceiling (Y 99)
HALL_WINDOWS = (5, 6, 9, 10, 21, 22, 25, 26)          # ESTIMATE: barred windows in the front wall, Y 96..97 (over the base)

# ---------------------------------------------------------------- stairs
FLIGHT_A = tuple((x, 11) for x in range(4, 12))       # ESTIMATE: hall -> tier 2, along the back, x 4..11 rising east
ARRIVE_F1 = (11, 10)    # COUNT: the tier-2 floor beside the head of flight A
FLIGHT_B = ((12, 11), (12, 10), (12, 9), (12, 8), (12, 7), (13, 7))   # ESTIMATE: tier 2 -> the vault floor
ARRIVE_F2 = (13, 8)     # COUNT: the antechamber cell at the head of flight B (beside the lever)
EXT_STAIRS = (6, 25)    # ESTIMATE: the external stairs on terrace 1 against tier 2's ends, z 11 -> 6 rising north
EXT_Z = (11, 6)         # COUNT: first and last tread
EXT_LANDING_Z = 5       # COUNT: the landing block (Y 107) at the stair head, the parapet gap beside it
TERRACE_DOOR_Z = 5      # ESTIMATE: doors from tier 2 onto terrace 1 at each end (x 7 and 24, z 5)

# ---------------------------------------------------------------- tier 2
COUNT_DOOR = (12, 6)    # ESTIMATE: the door between the counting room and the storage
COUNT_TABLE = (9, 10, 7, 8)   # ESTIMATE: counting table x 9..10, z 7..8 (top-half spruce slabs)
LEDGER = (11, 8)        # ESTIMATE: the ledger lectern, beside the table
STORE_BACK = range(14, 24)    # ESTIMATE: chests under barrels along the back wall (z 11)
STORE_ISLAND = range(16, 22)  # ESTIMATE: a double row of chests in the middle (z 8)
T2_WINDOWS = (9, 10, 17, 18, 21, 22)   # ESTIMATE: barred windows in tier 2's front wall (z 4), Y 103..104

# ---------------------------------------------------------------- vault
VAULT_WALL_X = 14       # ESTIMATE: the wall across the strongbox at x 14: antechamber x 12..13, vault x 15..19
VAULT_PIER_Z = 8        # ESTIMATE: the vault door's pier (14, 8), iron doors z 7 and 9
BEACON = (17, 9)        # ESTIMATE: the beacon on a 3 x 3 base x 16..18, z 8..10


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def cells(box):
    return B.box_cells(*box)


def ring(box):
    return B.box_ring(*box)


def treads():
    """Flights A and B and the two external stairs as (x, y, z, facing)."""
    out = []
    for flight, y0, arrive in ((FLIGHT_A, F0, (12, 11)), (FLIGHT_B, F1, ARRIVE_F2)):
        seq = list(flight) + [arrive]
        for k, (x, z) in enumerate(flight):
            nx, nz = seq[k + 1]
            out.append((x, y0 + k, z, B.STEP[(nx - x, nz - z)]))
    return out


def ext_treads():
    """The external stairs, terrace 1 -> terrace 2, each rising north."""
    return [(x, F1 + k, z, '-z') for x in EXT_STAIRS for k, z in enumerate(range(EXT_Z[0], EXT_Z[1] - 1, -1))]


def terrace1_cells():
    """The walkable part of terrace 1: tier 1's roof inside its parapet, beyond tier 2."""
    return cells(HALL) - cells(TIER2)


def terrace2_cells():
    return cells(TIER2_IN) - cells(VAULT)


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    tier1(c)
    portal(c)
    tier2(c)
    strongbox(c)
    stairs(c)
    hall(c)
    counting_room(c)
    storage(c)
    door = vault(c)
    st.weather(w)
    walk = walk_check(w)
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=treads() + ext_treads())
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 28 x 12, the gravel lane."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def inward(box, x, z):
    """The facing of a stair on the edge of `box` whose tall back is toward its inside."""
    x0, x1, z0, z1 = box
    return '+x' if x == x0 else '-x' if x == x1 else '+z' if z == z0 else '-z'


def parapet(c, box, y, leave=(), skip=()):
    """A parapet on the edge of `box` (all but the cells in `leave`): a
    stone-brick row at y, capped by a sloped coping of stone-brick stairs
    facing in (the batter carried up to the parapet's top); none at `skip`
    (a gap)."""
    for x, z in ring(box):
        if (x, z) in leave or (x, z) in skip:
            continue
        c.put(x, y, z, 'wall')
        c.put(x, y + 1, z, 'trim_stairs', facing=inward(box, x, z), half='bottom')


def tier1(c):
    """Tier 1: the battered base (deepslate bricks Y 93..94 round the whole
    footprint, a sloped course of deepslate-brick stairs on it, Y 95); the
    stone-brick walls (Y 93..101) with a deepslate band at the roof slab
    (Y 100), barred windows; the hall floor; the roof slab (Y 100..101)
    paved where it is the terrace; the parapet (Y 102..103)."""
    for x, z in ring(BASE):
        for y in (GROUND, GROUND + 1):
            c.put(x, y, z, 'plinth')
        c.put(x, GROUND + 2, z, 'plinth_stairs', facing=inward(BASE, x, z), half='bottom')
    for x, z in ring(TIER1):
        for y in range(GROUND, F1):
            c.put(x, y, z, 'plinth' if y < F0 + 1 else 'accent_b' if y == F1 - SLAB else 'wall')
    for x, z in cells(HALL):
        c.put(x, F0 - 1, z, 'hall_line' if (x + z) % 5 == 0 else 'hall_floor')
        c.put(x, F1 - 2, z, 'wall')
        c.put(x, F1 - 1, z, 'floor' if (x, z) in cells(TIER2) else 'paving')
    for x in HALL_WINDOWS:
        c.put(x, F0 + 1, TIER1[2], 'quoin')
        for y in (F0 + 2, F0 + 3):
            c.put(x, y, TIER1[2], 'bars')
    for z in (6, 7):
        for x in (TIER1[0], TIER1[1]):
            c.put(x, F0 + 1, z, 'quoin')
            for y in (F0 + 2, F0 + 3):
                c.put(x, y, z, 'bars')
    parapet(c, TIER1, F1, leave=ring(TIER2) | cells(TIER2))


def portal(c):
    """The way in on the middle of the front: the base course cut for a step
    (Y 93), polished-diorite jambs and a lintel standing on the base, a
    chiseled panel over the lintel, the double door in the wall (z 3)."""
    z = BASE[2]
    for x in DOOR_X:
        c.remove(x, GROUND + 1, z)
        c.remove(x, GROUND + 2, z)
        c.put(x, GROUND, z, 'step', facing='+z', half='bottom')
        c.put(x, F0 - 1, TIER1[2], 'hall_floor')
    for x in PORTAL_JAMBS:
        for y in range(GROUND, F0 + 4):
            c.put(x, y, z, 'accent_a')
    for x in range(PORTAL_JAMBS[0], PORTAL_JAMBS[1] + 1):
        c.put(x, F0 + 4, z, 'accent_a')
        c.put(x, F0 + 5, z, 'accent_a_slab', half='bottom')
    for x, hinge in zip(DOOR_X, ('left', 'right')):
        c.door(x, F0, TIER1[2], 'door', facing='-z', hinge=hinge)
        c.put(x, F0 + 2, TIER1[2], 'feature')


def tier2(c):
    """Tier 2: stone-brick walls Y 102..107 on a deepslate-brick course
    (Y 102), a deepslate band at the roof slab (Y 106), barred windows in
    the front, the doors onto terrace 1 at each end, the roof slab (Y
    106..107) paved where it is terrace 2, the parapet (Y 108..109) with a
    gap at each external stair's head."""
    for x, z in ring(TIER2):
        for y in range(F1, F2):
            c.put(x, y, z, 'plinth' if y == F1 else 'accent_b' if y == F2 - SLAB else 'wall')
    for x, z in cells(TIER2_IN):
        c.put(x, F2 - 2, z, 'wall')
        c.put(x, F2 - 1, z, 'paving' if (x, z) in terrace2_cells() else 'floor')
    for x in T2_WINDOWS:
        for y in (F1 + 1, F1 + 2):
            c.put(x, y, TIER2[2], 'bars')
    for x in (TIER2[0], TIER2[1]):
        c.door(x, F1, TERRACE_DOOR_Z, 'door', facing='-x' if x == TIER2[0] else '+x', hinge='left')
    gaps = {(TIER2[0], EXT_LANDING_Z), (TIER2[1], EXT_LANDING_Z)}
    parapet(c, TIER2, F2, leave=cells(VAULT), skip=gaps)


def strongbox(c):
    """The vault block: deepslate-brick walls two thick (Y 108..112), the
    two-thick lid (Y 113..114, polished deepslate), a chamfered rim of
    polished-deepslate stairs (Y 115) round a polished-deepslate top, two
    iron-block bands, iron straps up the four corners, an iron lock plate on
    the front; the vault and antechamber floors (Y 107); the wall across
    (x 14) that holds the vault door."""
    x0, x1, z0, z1 = VAULT
    for x, z in cells(VAULT) - cells(VAULT_IN):
        for y in range(F2, LID):
            c.put(x, y, z, 'vault_wall')
    for x, z in cells(VAULT):
        for y in (LID, LID + 1):
            c.put(x, y, z, 'vault_floor')
    for x, z in ring(VAULT):
        c.put_block(x, LID_TOP, z, 'polished_deepslate_stairs', facing=inward(VAULT, x, z), half='bottom')
        for y in BANDS:
            c.put(x, y, z, 'vault_pier')
        if x in (x0, x1) and z in (z0, z1):
            for y in range(F2, LID + 2):
                c.put(x, y, z, 'vault_pier')
    for x, z in cells((x0 + 1, x1 - 1, z0 + 1, z1 - 1)):
        c.put_block(x, LID_TOP, z, 'polished_deepslate_slab', half='bottom')
    xs, ys = LOCK_PLATE
    for x in xs:
        for y in ys:
            c.put(x, y, z0, 'vault_pier')
    for x, z in cells(VAULT_IN):
        c.put(x, F2 - 1, z, 'vault_floor' if x > VAULT_WALL_X else 'floor')
        if x == VAULT_WALL_X:
            for y in range(F2, LID):
                c.put(x, y, z, 'vault_wall')


def stairs(c):
    """Flights A and B (stone-brick stairs; the slabs opened over each tread
    for 3 clear rows; flight B solid under, so it is the wall between the
    counting room and the storage) and the external stairs (solid under,
    a landing block at the head, Y 107)."""
    inner = treads()
    for x, y, z, f in inner + ext_treads():
        for dy in range(1, B.HEADROOM + 1):
            c.remove(x, y + dy, z)
    for x, y, z, f in inner:
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
        if y >= F1:
            for yy in range(F1, y):
                c.put(x, yy, z, 'wall')
    for x, y, z, f in ext_treads():
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
        for yy in range(F1, y):
            c.put(x, yy, z, 'wall')
    for x in EXT_STAIRS:
        for yy in range(F2 - 2, F2):
            c.put(x, yy, EXT_LANDING_Z, 'wall' if yy < F2 - 1 else 'paving')
    for x in (8, 9, 10):                                     # a rail round the hole flight A leaves in tier 2's floor
        c.put(x, F1, 10, 'rail')


def hall(c):
    """The long counter across the back of the hall: four villager tellers in
    pockets (each beside its job block, a counter with a teller window over
    it in front, screen blocks between and behind, a lintel rail of top
    slabs over the counter and the pockets); the display cases along the
    front wall; the lanterns."""
    y = F0
    x0, x1 = DESK
    for x in range(x0, x1 + 1):
        for z in (9, 10, 11):
            c.put(x, y, z, 'screen')
            c.put(x, y + 1, z, 'screen')
        c.put(x, y + 2, 9, 'lintel', half='top')
        c.put(x, y + 2, 10, 'lintel', half='top')
    for vx, job, item in TELLERS:
        c.remove(vx, y + 1, 10)
        c.put(vx, y, 10, 'villager', facing='-z')
        c.remove(vx + 1, y + 1, 10)
        c.put(vx + 1, y, 10, job, facing='-z')
        c.put(vx, y, 9, 'counter')
        c.remove(vx, y + 1, 9)
        frame(c, vx, y, 8, '+z', item)
    frame(c, 19, y + 1, 8, '+z', 'emerald')                 # emeralds on the screen in the middle of the desk
    for x, item in CASES:
        c.put(x, y, HALL[2], 'counter')
        frame(c, x, y + 1, HALL[2], '-y', item)
    for x, z in HALL_LANTERNS:
        c.put(x, F1 - SLAB - 1, z, 'lantern', hanging=True)


def counting_room(c):
    """Tier 2's west end: the counting table with coins in frames, chairs,
    the ledger, shelves along the front wall, a chest of coin; the door
    east into the storage."""
    y = F1
    tx0, tx1, tz0, tz1 = COUNT_TABLE
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            c.put(x, y, z, 'table', half='top')
        c.put(x, y, tz1 + 1, 'chair', facing='+z', half='bottom')
    for (x, z), item in zip(((tx0, tz0), (tx1, tz0), (tx0, tz1)), ('gold_ingot', 'emerald', 'paper')):
        frame(c, x, y + 1, z, '-y', item)
    c.put(LEDGER[0], y, LEDGER[1], 'lectern', facing='-x')
    for x in (10, 11):
        c.put(x, y, 5, 'shelf')
        c.put(x, y + 1, 5, 'shelf')
    c.put(8, y, 8, 'chest', facing='+x')
    for yy in range(y, F2 - SLAB):                           # the wall to the storage, round its door
        c.put(12, yy, 5, 'wall')
        if yy >= y + 2:
            c.put(12, yy, COUNT_DOOR[1], 'wall')
    c.door(COUNT_DOOR[0], y, COUNT_DOOR[1], 'door', facing='+x', hinge='left')
    c.put(9, F2 - SLAB - 1, 8, 'lantern', hanging=True)


def storage(c):
    """Tier 2's storage: chests under barrels along the back wall with labels
    in frames, a double row of chests in the middle, shulker boxes and
    barrels along the east end, iron and copper blocks; lanterns."""
    y = F1
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'food', 'arrow', 'gunpowder', 'paper', 'leather',
              'bone_meal')
    for k, x in enumerate(STORE_BACK):
        c.put(x, y, 11, 'chest', facing='-z')
        c.put(x, y + 1, 11, 'barrel', facing='+y')
        frame(c, x, y + 2, 11, '+z', labels[k % len(labels)])
    for k, x in enumerate(STORE_ISLAND):
        c.put(x, y, 8, 'chest', facing='-z')
        c.put(x, y, 9, 'chest', facing='+z')
        if k % 2 == 0:
            frame(c, x, y + 1, 8, '-y', labels[(k + 3) % len(labels)])
    for z in (7, 8, 9):
        c.put(23, y, z, 'shulker')
        c.put(23, y + 1, z, 'barrel', facing='+y')
    for z in (8, 9, 10, 11):                                 # barrels stacked against the stair's spine
        c.put(13, y, z, 'barrel', facing='+y')
        c.put(13, y + 1, z, 'barrel', facing='+y')
    for x, role in ((19, 'iron_store'), (20, 'copper_store'), (21, 'iron_store')):
        c.put(x, y, 5, role)
    for x, z in ((17, 6), (21, 10)):
        c.put(x, F2 - SLAB - 1, z, 'lantern', hanging=True)


def vault(c):
    """The vault floor: the antechamber (x 12..13) at the head of flight B,
    the REDSTONE-LOCKED VAULT DOOR in the wall x 14 (pier z 8, iron doors
    z 7 and 9, the lever on the antechamber side), and the vault (x 15..19):
    a beacon on a 3 x 3 base of iron, gold, diamond, emerald and netherite
    blocks, bullion two high along the east wall, netherite, chests, an
    ender chest and shulker boxes along the front, elytra, totems, a nether
    star and books in frames; no windows."""
    y = F2
    door = B.vault_door(c, VAULT_PIER_Z, y, VAULT_WALL_X, outside='-x', along='z')
    c.put(12, LID - 1, 10, 'lantern', hanging=True)
    bx, bz = BEACON
    base = ('iron_store', 'gold_store', 'iron_store', 'diamond_store', 'netherite_store', 'emerald_store',
            'iron_store', 'gold_store', 'iron_store')
    for k, (x, z) in enumerate((x, z) for z in range(bz - 1, bz + 2) for x in range(bx - 1, bx + 2)):
        c.put(x, y, z, base[k])
    c.put(bx, y + 1, bz, 'beacon')
    for z, role in ((8, 'gold_store'), (9, 'diamond_store'), (10, 'emerald_store')):
        for k in range(2):
            c.put(19, y + k, z, role)
    c.put(19, y, 7, 'netherite_store')
    c.put(19, y + 1, 7, 'debris')
    c.put(16, y, 7, 'chest', facing='+z')
    c.put(17, y, 7, 'ender', facing='+z')
    c.put(18, y, 7, 'shulker')
    for x, z, wall, item in ((16, 10, '+z', 'elytra'), (18, 10, '+z', 'totem'), (17, 7, '-z', 'nether_star'),
                             (19, 9, '+x', 'enchanted_book'), (16, 7, '-z', 'netherite_ingot')):
        frame(c, x, y + 2, z, wall, item)
    c.put(17, LID - 1, 8, 'lantern', hanging=True)
    return door


# ---------------------------------------------------------------- checks
START = (15, GROUND, 0)   # COUNT: on the lane in front of the portal


def walk_check(w):
    """Walk from the lane through the portal, round the hall to every teller
    window and display case, up flight A to tier 2 (the counting room, the
    storage), out onto terrace 1 at both ends and up both external stairs to
    terrace 2, and up flight B into the antechamber and through the vault
    door (lever thrown) into the vault."""
    prev = B.walk(w, START, in_plot)
    routes = {
        'hall': B.route(prev, {(15, 5), (16, 5)}, F0),
        'trading desk': B.route(prev, {(vx, 8) for vx, _, _ in TELLERS}, F0),
        **{f'teller {k + 1}': B.route(prev, {(vx, 8)}, F0) for k, (vx, _, _) in enumerate(TELLERS)},
        'display cases': B.route(prev, {(x, HALL[2] + 1) for x, _ in CASES}, F0),
        'tier 2': B.route(prev, {ARRIVE_F1}, F1),
        'counting room': B.route(prev, B.beside({LEDGER}) & cells(TIER2_IN), F1),
        'storage': B.route(prev, {(x, 10) for x in STORE_BACK}, F1),
        'terrace 1 west': B.route(prev, {(4, 8)}, F1),
        'terrace 1 east': B.route(prev, {(27, 8)}, F1),
        'terrace 2 west': B.route(prev, {(8, 10)}, F2),
        'terrace 2 east': B.route(prev, {(23, 10)}, F2),
        'antechamber': B.route(prev, {ARRIVE_F2}, F2),
        'vault': B.route(prev, {(15, 7), (15, 9)}, F2),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
