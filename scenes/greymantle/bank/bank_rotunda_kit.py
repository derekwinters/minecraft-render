"""Rotunda bank: concept C, one plot (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward) on
ONE 16 x 16 plot (one chunk), everything above grade on the usable 12 x 12
(x, z 2..13) inside the 2-block gravel lane border. Where the small bank is
a square block with four corner towers, the rotunda is ROUND: no corners,
no towers, no columns, no merlons.

  * MASSING, bottom to top, all round on the plot's middle (x, z = 8):
    a heavy PLINTH STOREY 12 across (deepslate bricks, Y 93..99) holding the
    banking hall, its top a sloped WEATHERING of stairs (Y 100) back to the
    DRUM 10 across (stone bricks, Y 100..105) with a diorite STRING COURSE
    (Y 101) and a ring of eight TALL NARROW SLITS; a CORBEL TABLE (Y 106)
    carrying the UPPER DRUM out again to 12 across (Y 107..113): the vault,
    blind, between two deepslate bands; and a STEPPED DOME of deepslate
    tiles (six rings, Y 114..119) with a diorite cap. Wide - narrow - wide -
    dome: a strongbox in the shape of an inkpot.
  * GROUND FLOOR (walking Y 94, up a step from the lane through a deep
    portal): the ROUND BANKING HALL. In the middle a 2 x 2 stone PIER (it
    carries every floor) inside a CIRCULAR TRADING COUNTER: four villager
    tellers, one to each side (north, east, south, west), each in a pocket
    between the pier and the counter beside its job block, under a lintel
    rail that runs all round. Customers walk the ring between the counter
    and the wall; display cases stand in the ring's wider corners. A stair
    of 8 treads curls round the back of the ring to the first floor.
  * FIRST FLOOR (Y 102), the RING FLOOR round the pier: the COUNTING ROOM
    at the front (table with coins in frames, chairs, ledger, shelves) and
    the STORAGE on the east and back (chests under barrels with labels in
    frames, shulker boxes); the second flight (6 treads) curls up the west
    side, lit by the slits.
  * TOP: THE VAULT in the upper drum (Y 108). The stair comes up into an
    antechamber (the west third); a deepslate wall across the drum holds the
    REDSTONE-LOCKED VAULT DOOR (two iron doors either side of an iron pier;
    the lever on the pier is the lock). Behind it the vault, lined with a
    second ring of deepslate bricks: a beacon on a 3 x 3 base of precious
    blocks in the middle, bullion two high round the curved wall, chests,
    shulker boxes, an ender chest, elytra, totems, a nether star and books
    in frames. No windows; the dome is solid over it.

The PLOT FRAME: x, z 0..15 from the plot's north-west corner, x east, y
world Y, z south: the door faces north onto the front lane.

Sources: the plot rules and the walking level Y 93 are the user's (USER);
the brief (a round drum on a battered plinth, slits, string course, corbelled
upper drum, stepped dome, round hall with a circular counter round a central
pier, a ring floor for storage and counting, the vault under the dome; the
vault high with lesser valuables and storage below; a redstone-locked vault
door, display cases and item frames, a counting room, a villager trading
desk) is the user's (USER); every size is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_common as B                               # noqa: E402
from bank_common import frame                         # noqa: E402
from bank_common import PLOT, BORDER, GROUND, PODIUM  # noqa: E402,F401
from blockrender import World, disc, ring             # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'bank_rotunda'
USABLE = (BORDER, PLOT - 1 - BORDER)   # USER: usable x, z 2..13 (12 x 12): everything above grade stays inside

# ---------------------------------------------------------------- the round plan
CX = CZ = 8             # COUNT: the middle of the usable 12 x 12 (a block corner): every circle is centred on it
D_PLINTH = 12           # USER (about 12 across) / COUNT: the plinth storey fills the usable 12 (x, z 2..13)
D_DRUM = 10             # ESTIMATE: the drum above the weathering, 10 across (x, z 3..12)
D_UPPER = 12            # ESTIMATE: the corbelled upper drum (the vault), 12 across again
D_ISLAND = 6            # ESTIMATE: the circular counter round the pier, 6 across (x, z 5..10)
PIER = (7, 8, 7, 8)     # ESTIMATE: the central pier x, z 7..8 (2 x 2), Y 93..107: it carries every floor
DOME = (12, 10, 10, 8, 6, 4, 2)   # ESTIMATE: the stepped dome's rings, one row each, Y 114..120

# ---------------------------------------------------------------- levels
F0 = GROUND + PODIUM    # COUNT: banking hall walking level Y 94 (the hall floor Y 93, up a step from the lane)
HALL_ROWS = 6           # ESTIMATE: the hall is 6 clear rows (Y 94..99): the plinth storey is the tallest
SLAB = 2                # USER (style): floor slabs 2 thick
F1 = F0 + HALL_ROWS + SLAB   # COUNT: first floor (the ring floor) Y 102, slab Y 100..101
RING_ROWS = 4           # USER (style): 4 clear rows (Y 102..105)
F2 = F1 + RING_ROWS + SLAB   # COUNT: the vault floor Y 108, slab Y 106..107
VAULT_ROWS = 5          # ESTIMATE: the vault is 5 clear rows (Y 108..112)
CEILING = F2 + VAULT_ROWS    # COUNT: the vault's ceiling slab Y 113 (the upper drum's top band)
DOME_Y = CEILING + 1    # COUNT: the dome's first ring Y 114
TOP = DOME_Y + len(DOME)     # COUNT: the cap on the dome Y 121 (28 over the lane)
WEATHERING_Y = F1 - SLAB     # COUNT: Y 100, the sloped top of the plinth storey
STRING_Y = F1 - 1       # COUNT: Y 101, the diorite string course round the drum
CORBEL_Y = F2 - SLAB    # COUNT: Y 106, the corbel table under the upper drum
LEVELS = (F0, F1, F2)   # COUNT
VAULT_LEVEL = F2        # COUNT
STORE_LEVEL = F1        # COUNT

# ---------------------------------------------------------------- the front portal
DOOR_X = (7, 8)         # ESTIMATE: double door 2 wide in a deep portal on the front (north) axis
PORTAL_Z = 2            # COUNT: the portal through the plinth wall (z 2): a step at Y 93, open 3 rows, diorite jambs
DOOR_Z = 3              # COUNT: the doors one in (z 3), between stone jambs (x 6 and 9)

# ---------------------------------------------------------------- ground floor
TELLERS = (             # ESTIMATE: (villager, job block cell, counter, job role, what it sells, facing)
    ((7, 6), (8, 6), (7, 5), 'lectern', 'enchanted_book', '-z'),      # north: librarian, facing the door
    ((9, 8), (9, 7), (10, 8), 'smithing', 'diamond', '+x'),            # east: toolsmith
    ((8, 9), (7, 9), (8, 10), 'cartography', 'compass', '+z'),            # south: cartographer
    ((6, 7), (6, 8), (5, 7), 'grindstone', 'sword', '-x'),       # west: weaponsmith
)
#   each villager stands between the pier and the counter, its job block beside it, the island's corner
#   blocks (6, 6), (9, 6), (6, 9), (9, 9) close the pockets; a lintel rail of top slabs (Y 96) covers the
#   whole island, so the teller can see and trade through the window over its counter (Y 95) but not leave
CASES = ((4, 4, 'diamond'), (11, 4, 'emerald'), (3, 6, 'gold_ingot'), (12, 6, 'enchanted_book'))   # ESTIMATE
HALL_SLITS = ((2, 7), (13, 7), (4, 3), (11, 3), (7, 13))   # ESTIMATE: barred slits in the plinth storey, Y 95..97
HALL_LANTERNS = ((4, 5), (11, 5), (4, 10), (8, 12))        # ESTIMATE: hung from the hall ceiling (Y 99)

# ---------------------------------------------------------------- stairs (curling round the ring)
FLIGHT_A = ((11, 9), (11, 10), (11, 11), (10, 11), (9, 11), (8, 11), (7, 11), (6, 11))   # ESTIMATE: hall -> F1
ARRIVE_F1 = (6, 10)     # COUNT: the first-floor cell at the head of flight A
FLIGHT_B = ((5, 10), (5, 9), (4, 9), (4, 8), (4, 7), (4, 6))   # ESTIMATE: F1 -> the vault floor, up the west side
ARRIVE_F2 = (4, 5)      # COUNT: the antechamber cell at the head of flight B

# ---------------------------------------------------------------- first floor (the ring floor)
COUNT_TABLE = ((7, 5), (8, 5))   # ESTIMATE: the counting table (top-half spruce slabs) at the front
LEDGER = (5, 5)         # ESTIMATE: the ledger lectern
SLITS = ((6, 3), (9, 3), (12, 6), (12, 9), (9, 12), (6, 12), (3, 9), (3, 6))   # ESTIMATE: 8 slits, Y 102..105
BLIND = ((6, 2), (9, 2), (13, 6), (13, 9), (9, 13), (6, 13), (2, 9), (2, 6))   # ESTIMATE: blind slits on the
#   upper drum over the real ones (deepslate bricks, Y 109..111): the vault has no openings
STORE = ((11, 6), (11, 7), (11, 8), (11, 9), (9, 10), (8, 10), (7, 10))   # ESTIMATE: chests under barrels

# ---------------------------------------------------------------- vault floor
VAULT_WALL_X = 6        # ESTIMATE: the deepslate wall across the drum at x 6: antechamber west, vault east
VAULT_PIER_Z = 8        # ESTIMATE: the vault door's pier (6, 8), iron doors z 7 and 9
BEACON = (9, 8)         # ESTIMATE: the beacon on a 3 x 3 base x 8..10, z 7..9, in the middle of the vault


def in_plot(x, z):
    return 0 <= x < PLOT and 0 <= z < PLOT


def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def circle(d):
    """The cells of a d-wide round footprint on the plot's middle."""
    return set(disc(d, CX, CZ))


def wall_of(d):
    """The 1-thick round wall of a d-wide footprint (a Minecraft circle)."""
    return set(ring(sorted(circle(d))))


def pier_cells():
    return B.box_cells(*PIER)


def hall_cells():
    """The banking hall's floor (x, z): the plinth storey's inside."""
    return circle(D_PLINTH) - wall_of(D_PLINTH)


def island_cells():
    """The circular counter: the 6-wide island round the pier, pier excluded."""
    return circle(D_ISLAND) - pier_cells()


def ring_floor_cells():
    """The first floor (x, z): the drum's inside round the pier."""
    return circle(D_DRUM) - wall_of(D_DRUM) - pier_cells()


def vault_cells():
    """The vault's floor (x, z): inside the deepslate lining, east of the vault wall."""
    return {(x, z) for x, z in circle(D_DRUM - 2) if x > VAULT_WALL_X}


def antechamber_cells():
    return {(x, z) for x, z in circle(D_UPPER) - wall_of(D_UPPER) if x < VAULT_WALL_X}


def footprint():
    return circle(D_PLINTH)


def treads():
    """Both flights as (x, y, z, facing): each tread faces the next cell."""
    out = []
    for flight, y0, arrive in ((FLIGHT_A, F0, ARRIVE_F1), (FLIGHT_B, F1, ARRIVE_F2)):
        cells = list(flight) + [arrive]
        for k, (x, z) in enumerate(flight):
            nx, nz = cells[k + 1]
            out.append((x, y0 + k, z, B.STEP[(nx - x, nz - z)]))
    return out


OPPOSITE = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}


def inward(x, z):
    """The facing of a stair on a round ring whose tall back is toward the middle."""
    dx, dz = x + 0.5 - CX, z + 0.5 - CZ
    if abs(dx) > abs(dz):
        return '-x' if dx > 0 else '+x'
    return '-z' if dz > 0 else '+z'


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    plinth(c)
    portal(c)
    drum(c)
    upper_drum(c)
    dome(c)
    pier(c)
    hall(c)
    stairs(c)
    ring_floor(c)
    door = vault(c)
    st.weather(w)
    walk = walk_check(w)
    info = dict(walk=walk, door=door, count=len(w.blocks), treads=treads())
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 12 x 12, the gravel lane."""
    for x in range(PLOT):
        for z in range(PLOT):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def plinth(c):
    """The plinth storey, 12 across: deepslate-brick wall Y 93..99 with a
    polished-andesite band (Y 97), the hall floor (Y 93: polished andesite
    with diorite lines), barred slits, the sloped weathering of
    stone-brick stairs on top (Y 100) back to the drum, and the hall's
    ceiling slab (Y 100..101)."""
    for x, z in wall_of(D_PLINTH):
        for y in range(GROUND, WEATHERING_Y):
            c.put(x, y, z, 'band' if y == F0 + 3 else 'plinth')
        c.put(x, WEATHERING_Y, z, 'trim_stairs', facing=inward(x, z), half='bottom')
    for x, z in hall_cells():
        c.put(x, F0 - 1, z, 'hall_line' if (x + z) % 4 == 0 else 'hall_floor')
    for x, z in circle(D_DRUM):
        c.put(x, WEATHERING_Y, z, 'wall')
        c.put(x, F1 - 1, z, 'floor')
    for x, z in HALL_SLITS:
        for y in (F0 + 1, F0 + 2, F0 + 3):
            c.put(x, y, z, 'bars')


def portal(c):
    """The way in: a deep portal through the plinth wall on the front axis
    (a step at Y 93, open three rows, polished-diorite jambs and lintel, a
    chiseled keystone pair over it), and the double door one block in
    between stone jambs."""
    for x in DOOR_X:
        for y in range(F0, F0 + 3):
            c.remove(x, y, PORTAL_Z)
        c.put(x, GROUND, PORTAL_Z, 'step', facing='+z', half='bottom')
        c.put(x, F0 + 3, PORTAL_Z, 'accent_a')
        c.put(x, F0 + 4, PORTAL_Z, 'feature')
        c.put(x, F0 - 1, DOOR_Z, 'hall_floor')
    for x in (DOOR_X[0] - 1, DOOR_X[1] + 1):
        for y in range(F0, F0 + 4):
            c.put(x, y, PORTAL_Z, 'accent_a')
        for y in range(F0, WEATHERING_Y):
            c.put(x, y, DOOR_Z, 'wall')
    for x, hinge in zip(DOOR_X, ('left', 'right')):
        c.door(x, F0, DOOR_Z, 'door', facing='-z', hinge=hinge)
        for y in range(F0 + 2, WEATHERING_Y):
            c.put(x, y, DOOR_Z, 'feature' if y == F0 + 2 else 'wall')


def drum(c):
    """The drum, 10 across: stone-brick wall Y 100..105 with the diorite
    string course (Y 101), eight tall narrow slits (Y 102..105, iron bars on
    polished-andesite sills), the corbel table (upside-down stairs on the
    12-wide ring, Y 106) and the vault's floor slab (Y 106..107)."""
    for x, z in wall_of(D_DRUM):
        for y in range(WEATHERING_Y, CORBEL_Y + 1):
            c.put(x, y, z, 'accent_a' if y == STRING_Y else 'wall')
    for x, z in SLITS:
        for y in range(F1, F1 + RING_ROWS):
            c.put(x, y, z, 'bars')
    for x, z in wall_of(D_UPPER):
        c.put(x, CORBEL_Y, z, 'trim_stairs', facing=inward(x, z), half='top')
    for x, z in circle(D_DRUM) - wall_of(D_DRUM):
        c.put(x, CORBEL_Y, z, 'wall')


def upper_drum(c):
    """The upper drum, 12 across, Y 107..113: stone bricks between two
    deepslate-brick bands (Y 107 and Y 113), blind (no windows); the vault
    floor (polished deepslate) and the antechamber floor (stone bricks) at
    Y 107; the deepslate-brick lining inside on the vault side (the vault
    walls are two thick); the ceiling slab (Y 113)."""
    for x, z in wall_of(D_UPPER):
        for y in range(F2 - 1, CEILING + 1):
            c.put(x, y, z, 'accent_b' if y in (F2 - 1, CEILING) else 'wall')
    for x, z in BLIND:
        for y in range(F2 + 1, F2 + 4):
            c.put(x, y, z, 'accent_b')
    for x, z in circle(D_DRUM):
        c.put(x, F2 - 1, z, 'vault_floor' if x > VAULT_WALL_X else 'floor')
        c.put(x, CEILING, z, 'wall')
    for x, z in wall_of(D_DRUM):
        if x > VAULT_WALL_X:
            for y in range(F2, CEILING):
                c.put(x, y, z, 'vault_wall')
    for x, z in circle(D_DRUM):                             # the wall across the drum (the door goes in it)
        if x == VAULT_WALL_X:
            for y in range(F2, CEILING):
                c.put(x, y, z, 'vault_wall')


def dome(c):
    """The stepped dome: rings of deepslate tiles, one row each (Y 114 up),
    a stair facing in wherever no ring sits on top (the steps), a full tile
    under the ring above (a hollow shell), a polished-diorite cap on top."""
    for k, d in enumerate(DOME):
        y = DOME_Y + k
        above = circle(DOME[k + 1]) if k + 1 < len(DOME) else set()
        shell = above - (circle(DOME[k + 1] - 2) if k + 1 < len(DOME) and DOME[k + 1] > 2 else set())
        for x, z in circle(d):
            if (x, z) not in above:
                c.put(x, y, z, 'roof_stairs', facing=inward(x, z), half='bottom')
            elif (x, z) in shell:
                c.put(x, y, z, 'roof')
    for x, z in circle(2):
        c.put(x, TOP, z, 'accent_a_slab', half='bottom')


def pier(c):
    """The central pier, 2 x 2, from the hall floor to the vault floor: stone
    bricks with a chiseled course at each floor."""
    for x, z in pier_cells():
        for y in range(F0 - 1, F2 - 1):
            c.put(x, y, z, 'feature' if y in (F0 + 3, F1 + 2) else 'wall')


def hall(c):
    """The circular trading counter round the pier (screen blocks two high,
    a counter with a teller window over it on each side, a villager and its
    job block behind, a lintel rail of top slabs over the whole island), the
    display cases in the ring, the lanterns."""
    y = F0
    for x, z in island_cells():
        c.put(x, y, z, 'screen')
        c.put(x, y + 1, z, 'screen')
        c.put(x, y + 2, z, 'lintel', half='top')
    for vil, job, counter, role, item, facing in TELLERS:
        c.remove(*(vil[0], y + 1, vil[1]))
        c.put(vil[0], y, vil[1], 'villager', facing=facing)
        c.remove(job[0], y + 1, job[1])
        c.put(job[0], y, job[1], role, facing=facing)
        c.put(counter[0], y, counter[1], 'counter')
        c.remove(counter[0], y + 1, counter[1])
        cx, cz = 2 * counter[0] - vil[0], 2 * counter[1] - vil[1]     # the customer's cell in front of it
        frame(c, cx, y, cz, OPPOSITE[facing], item)                     # what it sells, on the counter's face
    for x, z, item in CASES:
        c.put(x, y, z, 'counter')
        frame(c, x, y + 1, z, '-y', item)
    for x, z in HALL_LANTERNS:
        c.put(x, F1 - SLAB - 1, z, 'lantern', hanging=True)


def stairs(c):
    """Both flights, stone-brick stairs: the treads, solid under the lowest,
    the floor slabs opened over each for 3 clear rows."""
    tr = treads()
    for x, y, z, f in tr:
        for dy in range(1, B.HEADROOM + 1):
            c.remove(x, y + dy, z)
    for x, y, z, f in tr:
        c.put(x, y, z, 'trim_stairs', facing=f, half='bottom')
        if y == F0 + 1:
            c.put(x, F0, z, 'wall')                          # the second tread on a block: no gap under it


def ring_floor(c):
    """The first floor round the pier: the counting room at the front (the
    table with coins in frames, chairs, the ledger, shelves), the storage
    on the east and back (chests under barrels with labels, the back row
    doubling as the rail of the stairwell), shulker boxes; lanterns."""
    y = F1
    for x, z in COUNT_TABLE:
        c.put(x, y, z, 'table', half='top')
        c.put(x, y, z - 1, 'chair', facing='-z', half='bottom')
    frame(c, 7, y + 1, 5, '-y', 'gold_ingot')
    frame(c, 8, y + 1, 5, '-y', 'emerald')
    c.put(*(LEDGER[0], y, LEDGER[1]), 'lectern', facing='+x')
    for x, z in ((6, 4), (9, 4)):
        c.put(x, y, z, 'shelf')
        c.put(x, y + 1, z, 'shelf')
    labels = ('iron_ingot', 'gold_ingot', 'redstone', 'lapis', 'food', 'arrow', 'gunpowder')
    for k, (x, z) in enumerate(STORE):
        facing = '-x' if x == 11 else '-z'
        c.put(x, y, z, 'chest', facing=facing)
        c.put(x, y + 1, z, 'barrel', facing='+y')
        frame(c, x, y + 2, z, '-y', labels[k % len(labels)])
    c.put(10, y, 5, 'shulker')
    c.put(10, y + 1, 5, 'shulker')
    c.put(10, y, 10, 'barrel', facing='+y')
    for x, z in ((7, 6), (9, 8)):
        c.put(x, F2 - SLAB - 1, z, 'lantern', hanging=True)


def vault(c):
    """The vault floor: the antechamber west of the vault wall (stair head,
    a rail at the stairwell, a lantern), the REDSTONE-LOCKED VAULT DOOR in
    the wall (pier (6, 8), iron doors z 7 and 9, the lever on the
    antechamber side), and the vault: a beacon on a 3 x 3 base of iron,
    gold, diamond, emerald and netherite blocks, bullion two high round the
    curved east wall, chests, shulker boxes, an ender chest, a display case,
    elytra, totems, a nether star and books in frames."""
    y = F2
    door = B.vault_door(c, VAULT_PIER_Z, y, VAULT_WALL_X, outside='-x', along='z')
    c.put(5, y, 9, 'rail')                                   # a wall post at the stairwell's edge
    c.put(4, CEILING - 1, 4, 'lantern', hanging=True)
    bx, bz = BEACON
    base = ('iron_store', 'gold_store', 'iron_store', 'diamond_store', 'netherite_store', 'emerald_store',
            'iron_store', 'gold_store', 'iron_store')
    for k, (x, z) in enumerate((x, z) for z in range(bz - 1, bz + 2) for x in range(bx - 1, bx + 2)):
        c.put(x, y, z, base[k])
    c.put(bx, y + 1, bz, 'beacon')
    for z, role, h in ((6, 'gold_store', 2), (7, 'diamond_store', 2), (8, 'emerald_store', 2), (9, 'gold_store', 2)):
        for k in range(h):
            c.put(11, y + k, z, role)
    c.put(10, y, 5, 'netherite_store')
    c.put(10, y, 10, 'debris')
    c.put(9, y, 4, 'chest', facing='+z')
    c.put(8, y, 4, 'chest', facing='+z')
    c.put(9, y, 11, 'shulker')
    c.put(8, y, 11, 'shulker')
    c.put(7, y, 11, 'ender', facing='-z')
    c.put(7, y, 4, 'counter')                                # the display case by the door
    frame(c, 7, y + 1, 4, '-y', 'nether_star')
    for x, z, wall, item in ((11, 6, '+x', 'elytra'), (11, 8, '+x', 'totem'), (9, 4, '-z', 'enchanted_book'),
                             (8, 11, '+z', 'netherite_ingot'), (10, 5, '-z', 'diamond')):
        frame(c, x, y + 2, z, wall, item)
    c.put(9, CEILING - 1, 6, 'lantern', hanging=True)
    c.put(9, CEILING - 1, 10, 'lantern', hanging=True)
    return door


# ---------------------------------------------------------------- checks
START = (7, GROUND, 0)   # COUNT: on the lane in front of the portal


def walk_check(w):
    """Walk from the lane up the step and through the portal, round the
    hall's ring to every teller window and display case, up flight A round
    the back, round the ring floor to the counting room and the storage, up
    flight B to the antechamber and through the vault door (lever thrown)."""
    prev = B.walk(w, START, in_plot)
    routes = {
        'hall': B.route(prev, {(7, 4), (8, 4)}, F0),
        'trading desk': B.route(prev, set(teller_customers()), F0),
        **{f'teller {k + 1}': B.route(prev, {cell}, F0) for k, cell in enumerate(teller_customers())},
        'display cases': B.route(prev, B.beside({(x, z) for x, z, _ in CASES}) & hall_cells(), F0),
        'first floor': B.route(prev, {ARRIVE_F1}, F1),
        'counting room': B.route(prev, B.beside({LEDGER}) & ring_floor_cells(), F1),
        'storage': B.route(prev, B.beside(set(STORE)) & ring_floor_cells(), F1),
        'antechamber': B.route(prev, {ARRIVE_F2}, F2),
        'vault': B.route(prev, {(7, 7), (7, 9)}, F2),
    }
    return routes


def teller_customers():
    """The hall cell in front of each teller window."""
    return [tuple(2 * cn[i] - vl[i] for i in (0, 1)) for vl, _, cn, *_ in TELLERS]


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
