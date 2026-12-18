"""Barracks: the garrison's quarters on two plots side by side (constants + build()).

A standalone build in the greymantle style on TWO whole 16 x 16 plots side
by side (32 x 16, two chunks), everything above grade on the usable 28 x 12
(x 2..29, z 2..13), no seam inside. It re-purposes the STEPPED-TERRACE
massing of the terrace bank concept (rejected as a bank: "those are cool
but don't look like banks; the strongbox could be an armory or something
though"): wide, heavy, battered lower tiers stepping back in terraces to a
compact iron-banded deepslate block at the summit. The armory and smithy
already make and store the ward's weapons, so the summit block is the
garrison's OWN kit room, and the building is the barracks.

  * MASSING, three steps (carried from the terrace concept): TIER 1 (the
    mess hall) 26 x 10 (walls x 3..28, z 3..12, to Y 101) on a battered
    deepslate-brick base (x 2..29, z 2..13, a sloped course of stairs at
    Y 95); TIER 2 (the bunk rooms) 18 x 9 (x 7..24, z 4..12, Y 102..107),
    set back 4 at each end and 1 at the front; the KIT ROOM block 12 x 8
    (x 10..21, z 5..12, Y 108..114), set back 3 more at each end and 1 at
    the front. The back is sheer from the hall to the top.
  * MILITARY READ: every parapet is CRENELLATED (merlons on alternate
    cells) instead of the bank's sloped coping; ARROW SLITS (1 wide) in
    place of the barred windows; red GARRISON BANNERS on the front, on the
    kit-room block and standing on the terraces; the kit-room lid is a
    crenellated WATCH PLATFORM reached by a ladder from terrace 2.
  * The TERRACES: tier 1's roof (Y 102) at each end (x 4..6, 25..27) is
    the DRILL GROUND: hay-bale archery butts on the west, the mess-hall
    chimney on the east; tier 2's roof (Y 108) at each end of the kit-room
    block (x 8..9, 22..23). An EXTERNAL STAIR (6 treads, solid under) climbs
    each end of tier 2 from terrace 1 to terrace 2; doors lead from tier 2
    onto terrace 1.
  * GROUND TIER (walking Y 94, up a step from the lane through the portal):
    the ENTRY GUARD POST just inside the door (an armour stand, the duty
    roster on a lectern, a barrel of arrows, a weapon rack of item frames on the front
    wall); the MESS HALL: two long spruce tables with benches both sides,
    the HEARTH in the east end (two campfires in a deepslate firebox under
    a hood, a chimney up through terrace 1), the cook's corner in the west
    end (smokers, barrels, a cauldron); flight A along the back of the west
    end.
  * SECOND TIER (Y 102): the SERGEANT'S ROOM at the west end (bed, chest,
    desk with orders in frames, lectern, bookshelves) and the BUNK ROOM in
    the rest: two rows of five beds, a PERSONAL CHEST at the foot of each,
    keepsakes in frames over the heads, barrels and banners between;
    parted by the solid spine of flight B.
  * SUMMIT (Y 108): the KIT ROOM in the old strongbox: deepslate-brick
    walls two thick, no windows, two iron-block bands, iron corner straps.
    Flight B comes up into an antechamber (the kit register on a lectern);
    the LEVER-LOCKED KIT DOOR (two iron doors either side of an iron pier;
    the lever on the pier is the lock) opens east into the kit room: armour
    stands, weapon racks of item frames (swords, bows, crossbows, a
    trident, shields), a grindstone and an anvil, chests of arrows.

The PLOT FRAME: x 0..31, z 0..15 from the west plot's north-west corner, x
east, y world Y, z south: the door faces north onto the front lane.

Sources: the plot rules and the walking level Y 93 are the user's (USER);
the massing and every tier, stair and terrace size are carried from the
terrace bank concept (ESTIMATE there, so ESTIMATE here); the brief (bunk
rooms with rows of beds and personal chests, armour stands and weapon
racks for the soldiers' own kit, a mess hall with long tables, benches and
a hearth, lived-in details) is the user's issue (USER); every interior
size is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import barracks_common as B                           # noqa: E402
from barracks_common import frame                     # noqa: E402
from barracks_common import PLOT, BORDER, GROUND, PODIUM  # noqa: E402,F401
from blockrender import World                         # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'barracks'
SITE_X, SITE_Z = 2 * PLOT, PLOT        # USER: two whole plots side by side, 32 x 16 (two chunks)
USABLE_X = (BORDER, SITE_X - 1 - BORDER)   # USER: usable x 2..29 (28)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)   # USER: usable z 2..13 (12)

# ---------------------------------------------------------------- levels (carried from terrace concept)
F0 = GROUND + PODIUM    # COUNT: the mess hall's walking level Y 94 (floor Y 93, up a step from the lane)
HALL_ROWS = 6           # carried from terrace concept (ESTIMATE): the hall is 6 clear rows (Y 94..99)
SLAB = 2                # USER (style): floor and roof slabs 2 thick
F1 = F0 + HALL_ROWS + SLAB   # COUNT: the bunk tier and terrace 1, Y 102
TIER2_ROWS = 4          # USER (style): 4 clear rows (Y 102..105)
F2 = F1 + TIER2_ROWS + SLAB  # COUNT: the kit-room floor and terrace 2, Y 108
KIT_ROWS = 5            # carried from terrace concept (ESTIMATE): the kit room is 5 clear rows (Y 108..112)
LID = F2 + KIT_ROWS     # COUNT: the kit-room lid Y 113..114 (two thick)
WATCH = LID + SLAB      # COUNT: the watch platform's walking level Y 115, its parapet Y 115..116
TOP = WATCH + 1         # COUNT: the merlons' top row Y 116 (23 over the lane)
LEVELS = (F0, F1, F2, WATCH)   # COUNT
KIT_LEVEL = F2          # COUNT
BUNK_LEVEL = F1         # COUNT

# ---------------------------------------------------------------- massing (x0, x1, z0, z1, inclusive)
BASE = (2, 29, 2, 13)   # USER (the usable area) / carried from terrace concept: the battered base, Y 93..95
TIER1 = (3, 28, 3, 12)  # carried from terrace concept (ESTIMATE): tier 1 walls (26 x 10), Y 93..101
HALL = (4, 27, 4, 11)   # COUNT: the mess hall inside, 24 x 8
TIER2 = (7, 24, 4, 12)  # carried from terrace concept (ESTIMATE): tier 2 walls (18 x 9), Y 102..107
TIER2_IN = (8, 23, 5, 11)    # COUNT: tier 2 inside, 16 x 7
KIT = (10, 21, 5, 12)        # carried from terrace concept (ESTIMATE): the kit-room block (12 x 8), Y 108..114
KIT_IN = (12, 19, 7, 10)     # COUNT: inside the block, 8 x 4
WALL_THICK = 2          # carried from terrace concept (ESTIMATE): the block's deepslate walls are two thick
BANDS = (F2 + 1, F2 + 4)     # carried from terrace concept (ESTIMATE): iron-block bands, Y 109 and Y 112
MERLON_PHASE = 0        # ESTIMATE: a merlon where (x + z) % 2 == MERLON_PHASE on every crenellated parapet

# ---------------------------------------------------------------- the front
DOOR_X = (15, 16)       # carried from terrace concept (COUNT): the double door on the middle of the front (z 3)
PORTAL_JAMBS = (14, 17)  # carried from terrace concept (ESTIMATE): polished-diorite jambs on the base course (z 2)
FRONT_BANNERS = (12, 19)     # ESTIMATE: red wall banners either side of the portal (on the z 3 wall, Y 97..)
KIT_BANNERS = (13, 18)       # ESTIMATE: red wall banners on the kit-room block's front (z 5 face, Y 110..)
HALL_SLITS = (5, 8, 23, 26)  # ESTIMATE: arrow slits in tier 1's front wall, 1 wide, Y 95..97
END_SLIT_Z = 7          # ESTIMATE: an arrow slit in tier 1's west end wall (x 3), Y 95..97
T2_SLITS = (9, 13, 17, 21)   # ESTIMATE: arrow slits in tier 2's front wall (z 4), Y 103..104
BACK_SLITS = (15, 19, 23)    # ESTIMATE: back-wall slits (z 12) over the bunk gaps: Y 95..97 and Y 103..104

# ---------------------------------------------------------------- stairs (carried from terrace concept)
FLIGHT_A = tuple((x, 11) for x in range(4, 12))       # hall -> tier 2, along the back, x 4..11 rising east
ARRIVE_F1 = (11, 10)    # COUNT: the tier-2 floor beside the head of flight A
FLIGHT_B = ((12, 11), (12, 10), (12, 9), (12, 8), (12, 7), (13, 7))   # tier 2 -> the kit-room floor
ARRIVE_F2 = (13, 8)     # COUNT: the antechamber cell at the head of flight B (beside the lever)
EXT_STAIRS = (6, 25)    # external stairs on terrace 1 against tier 2's ends, z 11 -> 6 rising north
EXT_Z = (11, 6)         # COUNT: first and last tread
EXT_LANDING_Z = 5       # COUNT: the landing block (Y 107) at the stair head, the parapet gap beside it
TERRACE_DOOR_Z = 5      # doors from tier 2 onto terrace 1 at each end (x 7 and 24, z 5)
LADDER = (22, 9)        # ESTIMATE: the ladder on the kit block's east face (x 21), terrace 2 -> the watch platform

# ---------------------------------------------------------------- ground tier: guard post and mess hall
GUARD_POST = (13, 14, 4, 5)  # ESTIMATE: the guard post just inside the door, west side, screened at z 6
GUARD_RACK_X = (17, 18)      # ESTIMATE: a weapon rack of item frames on the front wall, east of the door
TABLES = ((15, 24, 6), (15, 24, 9))   # ESTIMATE: long tables (x0, x1, z): benches at z - 1 and z + 1
HEARTH_Z = (8, 9)       # ESTIMATE: two campfires in the east end (x 27), jambs at z 7 and 10, hood at Y 96
COOK_X = 4              # ESTIMATE: the cook's corner along the west end wall (x 4, z 4..9)
HALL_LANTERNS = ((8, 7), (17, 7), (22, 8))   # ESTIMATE: hung from the hall ceiling (Y 99)
CANDLES = ((18, 6), (21, 9))  # ESTIMATE: a candle on each long table
HALL_BANNERS = (16, 20, 24)  # ESTIMATE: red banners on the back wall of the hall (z 11 cells, Y 97..)

# ---------------------------------------------------------------- second tier
NCO_DOOR = (12, 6)      # carried from terrace concept: the door between the sergeant's room and the bunk room
NCO_BED = (8, 8)        # ESTIMATE: the sergeant's bed, foot (8, 8), head (8, 9)
DESK = (10, 7, 8)       # ESTIMATE: the sergeant's desk x 10, z 7..8 (top spruce slabs), chair east of it
BUNK_X = (14, 16, 18, 20, 22)   # ESTIMATE: bed columns in each row (a gap between beds)
BACK_ROW = (11, 10, 9)  # ESTIMATE: back row: head z 11, foot z 10, footlocker chest z 9
FRONT_ROW = (5, 6, 7)   # ESTIMATE: front row: head z 5, foot z 6, footlocker chest z 7 (aisle z 8)
BUNK_LANTERNS = ((17, 8), (21, 8))   # ESTIMATE

# ---------------------------------------------------------------- the kit room
KIT_WALL_X = 14         # carried from terrace concept: the wall across the block: antechamber x 12..13, kit room x 15..19
KIT_PIER_Z = 8          # carried from terrace concept: the kit door's pier (14, 8), iron doors z 7 and 9
STANDS = (16, 17, 18)   # ESTIMATE: armour stands along the back wall (z 10)
RACK_X = (16, 17, 18)   # ESTIMATE: the weapon rack of item frames on the front wall (z 7 cells), two rows
SECTION_X = 16          # ESTIMATE (view only): the section plane: a table, two bunks, an armour stand


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def cells(box):
    return B.box_cells(*box)


def ring(box):
    return B.box_ring(*box)


def treads():
    """Flights A and B as (x, y, z, facing)."""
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
    return cells(TIER2_IN) - cells(KIT)


def beds():
    """Every bunk as (foot x, foot z, facing toward the head, chest z)."""
    out = []
    for head, foot, chest in (BACK_ROW, FRONT_ROW):
        f = '+z' if head > foot else '-z'
        out += [(x, foot, f, chest) for x in BUNK_X]
    return out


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
    kit_block(c)
    stairs(c)
    hearth(c)
    mess_hall(c)
    sergeant(c)
    bunks(c)
    door = kit_room(c)
    terraces(c)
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


def merlon(x, z):
    return (x + z) % 2 == MERLON_PHASE


def crenellate(c, box, y, role='wall', leave=(), skip=()):
    """A crenellated parapet on the edge of `box` (all but the cells in
    `leave`): a solid row at y and a merlon on alternate cells at y + 1 (and
    always at the four corners); none at `skip` (a gap to pass through)."""
    x0, x1, z0, z1 = box
    for x, z in ring(box):
        if (x, z) in leave or (x, z) in skip:
            continue
        c.put(x, y, z, role)
        if merlon(x, z) or (x in (x0, x1) and z in (z0, z1)):
            c.put(x, y + 1, z, role)


def slit(c, x, z, ys):
    """An arrow slit: the wall opened one wide over rows `ys`, a
    polished-andesite lintel over it."""
    for y in ys:
        c.remove(x, y, z)
    c.put(x, max(ys) + 1, z, 'quoin')


def tier1(c):
    """Tier 1: the battered base (deepslate bricks Y 93..94 round the whole
    footprint, a sloped course of deepslate-brick stairs on it, Y 95); the
    stone-brick walls (Y 93..101) with a deepslate band at the roof slab
    (Y 100), arrow slits; the hall floor; the roof slab (Y 100..101) paved
    where it is the terrace; the crenellated parapet (Y 102..103)."""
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
    ys = range(F0 + 1, F0 + 4)
    for x in HALL_SLITS:
        slit(c, x, TIER1[2], ys)
    for x in BACK_SLITS:
        slit(c, x, TIER1[3], ys)
    slit(c, TIER1[0], END_SLIT_Z, ys)
    crenellate(c, TIER1, F1, leave=ring(TIER2) | cells(TIER2))


def portal(c):
    """The way in on the middle of the front: the base course cut for a step
    (Y 93), polished-diorite jambs and a lintel standing on the base, a
    chiseled panel over the lintel, the double door in the wall (z 3), a red
    garrison banner on the wall either side."""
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
    for x in FRONT_BANNERS:
        c.put(x, F0 + 4, z, 'banner', wall='+z')


def tier2(c):
    """Tier 2: stone-brick walls Y 102..107 on a deepslate-brick course
    (Y 102), a deepslate band at the roof slab (Y 106), arrow slits front
    and back, the doors onto terrace 1 at each end, the roof slab (Y
    106..107) paved where it is terrace 2, the crenellated parapet (Y
    108..109) with a gap at each external stair's head."""
    for x, z in ring(TIER2):
        for y in range(F1, F2):
            c.put(x, y, z, 'plinth' if y == F1 else 'accent_b' if y == F2 - SLAB else 'wall')
    for x, z in cells(TIER2_IN):
        c.put(x, F2 - 2, z, 'wall')
        c.put(x, F2 - 1, z, 'paving' if (x, z) in terrace2_cells() else 'floor')
    ys = (F1 + 1, F1 + 2)
    for x in T2_SLITS:
        slit(c, x, TIER2[2], ys)
    for x in BACK_SLITS:
        slit(c, x, TIER2[3], ys)
    for x in (TIER2[0], TIER2[1]):
        c.door(x, F1, TERRACE_DOOR_Z, 'door', facing='-x' if x == TIER2[0] else '+x', hinge='left')
    gaps = {(TIER2[0], EXT_LANDING_Z), (TIER2[1], EXT_LANDING_Z)}
    crenellate(c, TIER2, F2, leave=cells(KIT), skip=gaps)


def kit_block(c):
    """The kit-room block (the old strongbox): deepslate-brick walls two
    thick (Y 108..112), the two-thick lid (Y 113..114, polished deepslate)
    that is the watch platform's floor, a crenellated deepslate-brick
    parapet round it (Y 115..116, a gap at the ladder head), two iron-block
    bands, iron straps up the four corners, red banners on the front; the
    floors (Y 107); the wall across (x 14) that holds the kit door."""
    x0, x1, z0, z1 = KIT
    for x, z in cells(KIT) - cells(KIT_IN):
        for y in range(F2, LID):
            c.put(x, y, z, 'vault_wall')
    for x, z in cells(KIT):
        for y in (LID, LID + 1):
            c.put(x, y, z, 'vault_floor')
    crenellate(c, KIT, WATCH, role='vault_wall', skip={(x1, LADDER[1])})
    for x, z in ring(KIT):
        for y in BANDS:
            c.put(x, y, z, 'kit_pier')
        if x in (x0, x1) and z in (z0, z1):
            for y in range(F2, TOP + 1):
                c.put(x, y, z, 'kit_pier')
    for x in KIT_BANNERS:
        c.put(x, F2 + 3, z0 - 1, 'banner', wall='+z')
    for x, z in cells(KIT_IN):
        c.put(x, F2 - 1, z, 'vault_floor' if x > KIT_WALL_X else 'floor')
        if x == KIT_WALL_X:
            for y in range(F2, LID):
                c.put(x, y, z, 'vault_wall')


def stairs(c):
    """Flights A and B (stone-brick stairs; the slabs opened over each tread
    for 3 clear rows; flight B solid under, so it is the wall between the
    sergeant's room and the bunk room), the external stairs (solid under, a
    landing block at the head, Y 107) and the ladder up the kit block's east
    face to the watch platform."""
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
    lx, lz = LADDER
    for y in range(F2, WATCH):
        c.put(lx, y, lz, 'ladder', wall='-x')


def hearth(c):
    """The mess-hall hearth in the east end (x 27): two campfires on a
    polished-deepslate hearthstone between deepslate-brick jambs, a hood of
    upside-down stairs over the opening, the flue (deepslate bricks) up
    through the roof slab and a chimney on terrace 1 capped by a slab."""
    x = HALL[1]
    za, zb = HEARTH_Z
    for z in (za - 1, zb + 1):
        for y in range(F0, F1 - SLAB):
            c.put(x, y, z, 'hearth')
    for z in (za, zb):
        c.put(x, F0 - 1, z, 'hearthstone')
        c.put(x - 1, F0 - 1, z, 'hearthstone')
        c.put(x, F0, z, 'fire')
        c.put(x - 1, F0 + 2, z, 'hood', facing='+x', half='top')
        for y in range(F0 + 2, F1 + 3):
            c.put(x, y, z, 'hearth')
        c.put(x, F1 + 3, z, 'flue_cap', half='bottom')


def mess_hall(c):
    """The guard post inside the door, the two long tables with benches, the
    cook's corner, the lanterns, candles and banners."""
    y = F0
    gx0, gx1, gz0, gz1 = GUARD_POST
    c.put(gx0, y, gz0, 'stand', facing='+z')                 # the guard's spare kit
    c.put(gx0, y, gz1, 'lectern', facing='+x')              # the duty roster
    c.put(gx0 - 1, y, gz0, 'barrel', facing='+y')           # a barrel of arrows
    frame(c, gx0 - 1, y + 1, gz0, '-y', 'arrow')
    for x in (gx0 - 1, gx0, gx1):                            # a low screen behind the post
        c.put(x, y, gz1 + 1, 'post')
    for k, item in enumerate(('sword', 'shield')):
        frame(c, gx0 + k, y + 2, gz0, '-z', item)
    for x, (lo, hi) in zip(GUARD_RACK_X, (('sword', 'bow'), ('crossbow', 'arrow'))):   # the door rack
        frame(c, x, y + 1, HALL[2], '-z', lo)
        frame(c, x, y + 2, HALL[2], '-z', hi)
    for x0, x1, z in TABLES:
        for x in range(x0, x1 + 1):
            c.put(x, y, z, 'table', half='top')
            c.put(x, y, z - 1, 'bench', facing='-z', half='bottom')
            c.put(x, y, z + 1, 'bench', facing='+z', half='bottom')
    for x, z in CANDLES:
        c.put(x, y + 1, z, 'candle')
    for (x, z), item in zip(((16, 6), (20, 6), (23, 9), (17, 9)), ('food', 'food', 'bottle', 'paper')):
        frame(c, x, y + 1, z, '-y', item)
    x = COOK_X                                               # the cook's corner along the west end
    for z, role in ((4, 'crafting'), (5, 'smoker'), (6, 'smoker'), (7, 'cauldron'), (8, 'barrel'), (9, 'barrel')):
        c.put(x, y, z, role, facing='+x')
    c.put(x, y + 1, 8, 'barrel', facing='+y')
    frame(c, x, y + 1, 9, '-y', 'food')
    for x, z, role in ((26, 11, 'barrel'), (27, 11, 'barrel'), (26, 4, 'chest'), (27, 4, 'barrel'),
                       (27, 5, 'barrel')):                   # firewood and stores by the hearth
        c.put(x, y, z, role, facing='-z' if role == 'chest' else '+y')
    c.put(27, y + 1, 11, 'barrel', facing='+y')
    for x, z in HALL_LANTERNS:
        c.put(x, F1 - SLAB - 1, z, 'lantern', hanging=True)
    for x in HALL_BANNERS:
        c.put(x, y + 3, HALL[3], 'banner', wall='+z')


def sergeant(c):
    """Tier 2's west end: the sergeant's room: bed with a chest at its foot,
    a desk with orders and a map in frames, a chair, the lectern (the muster
    book), bookshelves; the door east into the bunk room."""
    y = F1
    bx, bz = NCO_BED
    c.world.bed(bx, y, bz, c.R('bed_nco'), facing='+z')
    c.put(bx, y, bz - 1, 'chest', facing='+z')
    dx, dz0, dz1 = DESK
    for z in (dz0, dz1):
        c.put(dx, y, z, 'table', half='top')
    c.put(dx + 1, y, dz0, 'chair', facing='+x', half='bottom')
    frame(c, dx, y + 1, dz0, '-y', 'map')
    frame(c, dx, y + 1, dz1, '-y', 'paper')
    c.put(9, y, 5, 'lectern', facing='+z')
    for x in (10, 11):
        c.put(x, y, 5, 'shelf')
        c.put(x, y + 1, 5, 'shelf')
    c.put(8, y + 2, 9, 'banner_b', wall='-x')
    for yy in range(y, F2 - SLAB):                           # the wall to the bunk room, round its door
        c.put(12, yy, 5, 'wall')
        if yy >= y + 2:
            c.put(12, yy, NCO_DOOR[1], 'wall')
    c.door(NCO_DOOR[0], y, NCO_DOOR[1], 'door', facing='+x', hinge='left')
    c.put(9, F2 - SLAB - 1, 7, 'lantern', hanging=True)


def bunks(c):
    """Tier 2's bunk room: two rows of five beds (heads to the front and back
    walls), a personal chest (footlocker) at the foot of each, keepsakes in
    frames over the heads, barrels and banners in the gaps, the aisle down
    the middle (z 8); lanterns."""
    y = F1
    keeps = ('sword', 'compass', 'map', 'bow', 'feather', 'shield', 'paper', 'arrow', 'leather', 'crossbow')
    for k, (x, fz, f, cz) in enumerate(beds()):
        c.world.bed(x, y, fz, c.R('bed'), facing=f)
        c.put(x, y, cz, 'chest', facing='-z' if f == '+z' else '+z')
        hz = fz + (1 if f == '+z' else -1)
        frame(c, x, y + 2, hz, f, keeps[k % len(keeps)])
    for x in (15, 19):                                       # belongings in the back-row gaps
        c.put(x, y, BACK_ROW[0], 'barrel', facing='+y')
    c.put(21, y, BACK_ROW[0], 'stand', facing='-z')
    c.put(17, y + 2, BACK_ROW[0], 'banner', wall='+z')
    c.put(23, y, 11, 'barrel', facing='+y')
    c.put(23, y + 1, 11, 'barrel', facing='+y')
    c.put(23, y, 10, 'chest', facing='-x')
    for x, z in BUNK_LANTERNS:
        c.put(x, F2 - SLAB - 1, z, 'lantern', hanging=True)


def kit_room(c):
    """The kit-room floor: the antechamber (x 12..13) at the head of flight
    B with the kit register; the LEVER-LOCKED KIT DOOR in the wall x 14
    (pier z 8, iron doors z 7 and 9, the lever on the antechamber side);
    and the kit room (x 15..19): armour stands along the back wall, a
    weapon rack of item frames on the front wall over chests of arrows,
    a grindstone and an anvil at the east end, banners."""
    y = F2
    door = B.kit_door(c, KIT_PIER_Z, y, KIT_WALL_X, outside='-x', along='z')
    c.put(13, y, 10, 'lectern', facing='-z')                 # the kit register
    c.put(12, LID - 1, 10, 'lantern', hanging=True)
    for x in STANDS:
        c.put(x, y, KIT_IN[3], 'stand', facing='-z')
        frame(c, x, y + 3, KIT_IN[3], '+z', 'shield')
    zf = KIT_IN[2]
    for x, (lo, hi) in zip(RACK_X, (('sword', 'bow'), ('axe', 'crossbow'), ('sword', 'trident'))):
        frame(c, x, y + 1, zf, '-z', lo)
        frame(c, x, y + 2, zf, '-z', hi)
    c.put(16, y, zf, 'chest', facing='+z')
    c.put(17, y, zf, 'barrel', facing='+y')
    c.put(18, y, zf, 'chest', facing='+z')
    ex = KIT_IN[1]
    c.put(ex, y, 7, 'fletching')
    c.put(ex, y, 8, 'grindstone', axis='z')
    c.put(ex, y, 9, 'anvil', axis='z')
    c.put(ex, y, 10, 'stand', facing='-x')
    for z, item in ((8, 'chestplate'), (9, 'sword')):
        frame(c, ex, y + 2, z, '+x', item)
    c.put(17, LID - 1, 8, 'lantern', hanging=True)
    return door


def terraces(c):
    """The drill ground and the watch: hay-bale archery butts on terrace 1
    west, standing red banners at the front corners of terrace 1, the back
    corners of terrace 2 and the front of the watch platform."""
    for z in (9, 10):
        c.put(4, F1, z, 'hay')
    frame(c, 4, F1 + 1, 9, '-y', 'arrow')
    for x in (HALL[0], HALL[1]):
        c.put(x, F1, HALL[2], 'banner')
    for x in (TIER2_IN[0], TIER2_IN[1]):
        c.put(x, F2, TIER2_IN[3], 'banner')
    kx0, kx1, kz0, _ = KIT
    for x in (kx0 + 1, kx1 - 1):
        c.put(x, WATCH, kz0 + 1, 'banner')


# ---------------------------------------------------------------- checks
START = (15, GROUND, 0)   # COUNT: on the lane in front of the portal


def walk_check(w):
    """Walk from the lane through the portal, to the guard post, round the
    mess hall (both tables, the hearth, the cook's corner), up flight A to
    tier 2 (the sergeant's room, the bunk-room aisle and every footlocker),
    out onto terrace 1 at both ends and up both external stairs to terrace
    2, and up flight B into the antechamber and through the kit door (lever
    thrown) into the kit room."""
    prev = B.walk(w, START, in_plot)
    gx0, gx1, gz0, gz1 = GUARD_POST
    routes = {
        'hall': B.route(prev, {(15, 4), (16, 4)}, F0),
        'guard post': B.route(prev, {(gx1, gz0), (gx1, gz1)}, F0),
        'table 1': B.route(prev, {(x, 4) for x in range(15, 25)}, F0),
        'table 2': B.route(prev, {(x, 11) for x in range(15, 25)}, F0),
        'hearth': B.route(prev, {(26, z) for z in HEARTH_Z}, F0),
        'cook': B.route(prev, {(COOK_X + 1, z) for z in range(4, 10)}, F0),
        'tier 2': B.route(prev, {ARRIVE_F1}, F1),
        'sergeant': B.route(prev, B.beside({(DESK[0], DESK[1])}) & cells(TIER2_IN), F1),
        'bunk room': B.route(prev, {(x, 8) for x in BUNK_X}, F1),
        **{f'footlocker {k + 1}': B.route(prev, B.beside({(x, cz)}), F1)
           for k, (x, _, _, cz) in enumerate(beds())},
        'terrace 1 west': B.route(prev, {(5, 8)}, F1),
        'terrace 1 east': B.route(prev, {(27, 6)}, F1),
        'terrace 2 west': B.route(prev, {(8, 10)}, F2),
        'terrace 2 east': B.route(prev, {(23, 10)}, F2),
        'ladder foot': B.route(prev, B.beside({LADDER}) & terrace2_cells(), F2),
        'antechamber': B.route(prev, {ARRIVE_F2}, F2),
        'kit room': B.route(prev, {(15, 7), (15, 9)}, F2),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
