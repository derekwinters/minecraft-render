"""Windmill: a slender greymantle tower mill and its granary on one plot
(constants + build()).

A standalone module in the greymantle style on ONE whole 16 x 16 plot, to
stand beside the food farm: the farm grows the grain, the mill grinds it.
Everything at grade stands on the usable 12 x 12 inside the 2-block gravel
lane; only the sails sweep out over the lane, well above head height.

  * TOWER: a SLENDER octagonal stone tower, 7 across for its two lower
    storeys (a COBBLESTONE ground storey, Y 93..97, then GREY STONE BRICK,
    Y 98..103), stepping in at a sloped course of stairs (Y 104) to 5 across
    for the bin storey (Y 104..109), the polished-andesite band (Y 110) and
    the dark-oak CURB the cap turns on (Y 111). 25 tall to the ridge.
  * CAP: a dark-oak weatherboarded cap 5 x 6 (longer along the windshaft)
    riding the curb, under a deepslate-tile gable roof (ridge Y 117).
  * SAILS: four sails (a pinwheel, the cloth on the trailing side of each
    stock, so they turn anticlockwise seen from the front) on a horizontal
    WINDSHAFT out of the cap's front gable toward the lane (-z): spruce-log
    stocks 6 long from a dark-oak hub at Y 114, white-wool cloth 2 wide,
    a spruce-fence lattice in front of the cloth. The lowest sail tip is
    Y 108, 15 above the ground.
  * GROUND FLOOR (walking Y 94): the hoist floor: the front door from the
    lane, a door east into the granary, the foot of the sack hoist, meal
    barrels and a chest; ladder A up.
  * MILLING FLOOR (Y 100): one pair of MILLSTONES (a smooth-stone bed stone
    under a smooth-stone-slab runner) fed by a HOPPER chute from the grain
    bin above, a meal barrel, a grindstone for dressing the stones; the
    UPRIGHT SHAFT up the middle with its spur wheel; ladder B.
  * BIN FLOOR (Y 106): the grain bin over the chute, the hoist chain;
    ladder C.
  * CAP FLOOR (Y 112): the WINDSHAFT with its BRAKE WHEEL and the wallower
    on the upright shaft, the head of the SACK HOIST whose chain hangs down
    through every floor to the ground floor.
  * GRANARY: a low side building on the tower's east face (x 9..13,
    z 4..12), one storey at lane level under a deepslate-tile gable (ridge
    Y 99): hay bales, grain barrels and chests; the FARM DOOR on its east
    wall straight onto the lane (the farm side: mirror it for a farm to the
    west) and a door and step up into the tower.

Vanilla Minecraft has no milling: the machinery is dressing and the
storage works.

The PLOT FRAME: x 0..15, z 0..15 from the plot's north-west corner, x east,
y world Y, z south: the front door and the sails face north onto the lane.

Sources: the plot rules, the walking level Y 93 and the 2-thick floors are
the user's (USER); the brief (a tower mill with sails, a milling floor and
grain storage, beside the food farm) is the user's issue (USER); the
redesign (a thinner tower, the storage in a side building) is the user's
review (USER); every size here is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import windmill_common as B                           # noqa: E402
from windmill_common import PLOT, BORDER, GROUND, PODIUM, SLAB, CLEAR  # noqa: E402,F401
from blockrender import World                         # noqa: E402
from castlekit import Canvas                          # noqa: E402

NAME = 'windmill'
SITE_X, SITE_Z = PLOT, PLOT            # USER: one whole plot, 16 x 16
USABLE_X = (BORDER, SITE_X - 1 - BORDER)   # USER: usable x 2..13 (12)
USABLE_Z = (BORDER, SITE_Z - 1 - BORDER)   # USER: usable z 2..13 (12)

# ---------------------------------------------------------------- levels
F0 = GROUND + PODIUM    # COUNT: the tower's ground floor walks at Y 94, floor Y 93
F1 = F0 + CLEAR + SLAB  # COUNT: the milling floor Y 100 (slab Y 98..99)
F2 = F1 + CLEAR + SLAB  # COUNT: the bin floor Y 106 (slab Y 104..105)
F3 = F2 + CLEAR + SLAB  # COUNT: the cap floor Y 112 (slab Y 110..111)
LEVELS = (F0, F1, F2, F3)   # COUNT

# ---------------------------------------------------------------- tower (a slender octagon, one step in)
XC, ZC = 6, 6           # ESTIMATE: the tower's axis: west of the plot's middle to leave the east for the granary
CHAMFER = 1             # ESTIMATE: |dx| + |dz| <= r + 1: straight sides 3 long, chamfers of 2 steps
R_LOW = 3               # ESTIMATE: the two lower storeys, 7 across (x 3..9, z 3..9), Y 93..103
R_HIGH = 2              # ESTIMATE: the bin storey, band and curb, 5 across (x 4..8, z 4..8), Y 104..111
BASE_TOP = F1 - SLAB - 1     # COUNT: the cobblestone ground storey's top row, Y 97 (stone brick from Y 98)
COURSE = F2 - SLAB           # COUNT: the stone-brick sloped course on the 7-across ring, Y 104
BAND = F3 - SLAB             # COUNT: the polished-andesite band on the 5-across ring, Y 110
CURB = F3 - 1                # COUNT: the dark-oak curb the cap turns on, Y 111

# ---------------------------------------------------------------- cap
CAP = (4, 8, 4, 9)      # ESTIMATE: the cap's walls x 4..8, z 4..9 (5 x 6, long along the windshaft, 1 over the back)
CAP_WALL_TOP = F3 + 2   # COUNT: the cap's walls Y 112..114
RIDGE = CAP_WALL_TOP + 3     # COUNT: the ridge cap (a slab) at Y 117; the roof's eaves Y 114
ROOF_Z = (CAP[2], CAP[3] + 1)  # ESTIMATE: the roof runs z 4..10: flush at the front (the sails), 1 over the back
CAP_WINDOWS = ((CAP[0], 7), (CAP[1], 7))   # ESTIMATE: a pane in each side wall of the cap, Y 113

# ---------------------------------------------------------------- windshaft and sails
HUB_Y = F3 + 2          # ESTIMATE: the windshaft and hub at Y 114
SAIL_Z = 2              # ESTIMATE: the sail stocks, hub and lattice in the plane z 2 (the front of the usable area)
CLOTH_Z = SAIL_Z + 1    # COUNT: the white-wool cloth one behind the lattice, z 3
ARM = 6                 # ESTIMATE: each stock 6 long from the hub: the sails span x 0..12, Y 108..120
CLOTH_W = 2             # ESTIMATE: the cloth 2 wide on the trailing side of each stock
CLOTH_FROM = 2          # ESTIMATE: the cloth starts 2 out from the hub (the stock's heel bare)
SAILS = (               # (arm direction (dx, dy), cloth side (dx, dy)): a pinwheel, anticlockwise from the front
    ((0, 1), (1, 0)),   # up: cloth to the east
    ((-1, 0), (0, 1)),  # west: cloth above
    ((0, -1), (-1, 0)),  # down: cloth to the west
    ((1, 0), (0, -1)),  # east: cloth below
)
WHEEL_Z = 8             # ESTIMATE: the brake wheel on the windshaft (a 3 x 3 ring, in the plane z 8, behind the shaft)
WHEEL_R = 1             # ESTIMATE

# ---------------------------------------------------------------- doors, ladders, hoist, machinery
FRONT_DOOR = (XC, ZC - R_LOW)     # COUNT: the front door (6, 3) on the lane side, a step outside at z 2
TOWER_DOOR = (XC + R_LOW, ZC)     # COUNT: the door (9, 6) in the tower's east face, into the granary
GRANARY_STEP = (XC + R_LOW + 1, ZC)   # COUNT: the step up (10, 6) in the granary to the tower door
LADDERS = (             # ESTIMATE: (x, z), the side the ladder hangs on, a dark-oak post there below the slab?
    ((6, 8), '+z', False),   # A: ground floor -> milling floor (Y 94..99), on the tower's back wall
    ((7, 7), '+z', True),    # B: milling floor -> bin floor (Y 100..105), on a post at (7, 8), then the 5-across wall
    ((5, 7), '-x', False),   # C: bin floor -> cap floor (Y 106..111), on the 5-across wall
)
LADDER_A, LADDER_B, LADDER_C = (p for p, _, _ in LADDERS)
HOIST = (5, 5)          # ESTIMATE: the sack-hoist well: the chain hangs from the cap roof to the ground floor
SHAFT = (XC, ZC)        # COUNT: the upright shaft (6, 6), Y 100..113, under the windshaft
STONES = ((6, 5),)      # ESTIMATE: one pair of millstones, in front of the upright shaft
MEAL = ((6, 4),)        # ESTIMATE: the meal barrel in front of the stones
GRINDSTONE = (4, 5)     # ESTIMATE: the grindstone for dressing the stones
SPUR = ((5, 6), (7, 6), (6, 7))   # ESTIMATE: the spur wheel's teeth (trapdoors, Y 103), round the shaft but the chute
WALLOWER = ((5, 6), (7, 6), (6, 5))   # ESTIMATE: the wallower's teeth (trapdoors, Y 113), clear of ladder C's head
SECTION_X = XC          # ESTIMATE (view only): the section plane through the shafts, the stones, the door and the hub

# ---------------------------------------------------------------- tower ground floor: the hoist floor
TOWER_BARRELS = ((4, 6), (4, 7))  # ESTIMATE: meal sacks (barrels) waiting for the cart
TOWER_CHEST = (8, 7, '-x')        # ESTIMATE: a chest of tools and spare sacks

# ---------------------------------------------------------------- granary (the side building)
GRANARY = (9, 13, 4, 12)          # ESTIMATE: walls x 9..13, z 4..12 (5 x 9); the west wall is the tower's face at z 5..7
GRANARY_FLOOR = GROUND - 1        # ESTIMATE: at lane level: floor Y 92, walking Y 93 (the farm door needs no step)
GRANARY_WALL_TOP = GROUND + CLEAR - 1   # COUNT: walls Y 93..96, 4 clear rows
GRANARY_RIDGE = GRANARY_WALL_TOP + 3    # COUNT: eaves Y 97, ridge block Y 98, ridge slab Y 99
GRANARY_ROOF_Z = (GRANARY[2] - 1, GRANARY[3] + 1)   # ESTIMATE: the roof 1 over at each gable, z 3..13
FARM_DOOR = (GRANARY[1], 8)       # ESTIMATE: the farm door (13, 8) on the granary's east wall, onto the lane
GRANARY_WINDOWS = ((GRANARY[1], 6), (GRANARY[1], 10), (11, GRANARY[2]), (11, GRANARY[3]))  # ESTIMATE: Y 94
HAY = ((10, 10), (10, 11), (11, 11), (12, 11))   # ESTIMATE: hay bales 2 high in the back corner
GRAIN_BARRELS = ((10, 8), (10, 9), (12, 9), (12, 10))   # ESTIMATE: grain barrels 2 high
CHESTS = ((10, 5, '+x'), (12, 5, '-x'), (12, 6, '-x'), (TOWER_CHEST))   # ESTIMATE: (x, z, front); the last in the tower
STORE_BARRELS = ((10, 7),)        # ESTIMATE: one more barrel by the step


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def oct_(r):
    return B.octagon(XC, ZC, r, CHAMFER)


def ring(r):
    return B.oct_ring(XC, ZC, r, CHAMFER)


def box(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def cap_cells():
    return box(*CAP)


def cap_ring():
    x0, x1, z0, z1 = CAP
    return {(x, z) for x, z in cap_cells() if x in (x0, x1) or z in (z0, z1)}


def granary_cells():
    """The granary's own cells: its rectangle less the tower."""
    return box(*GRANARY) - oct_(R_LOW)


def granary_inside():
    x0, x1, z0, z1 = GRANARY
    return box(x0 + 1, x1 - 1, z0 + 1, z1 - 1)


def sail_cells():
    """{'stock': [(x, y)], 'cloth': [(x, y)], 'lattice': [(x, y)]} in the sail plane, plus the hub."""
    out = {'stock': [], 'cloth': [], 'lattice': []}
    for (ax, ay), (cx, cy) in SAILS:
        for a in range(1, ARM + 1):
            out['stock'].append((XC + ax * a, HUB_Y + ay * a, 'x' if ax else 'y'))
            if a < CLOTH_FROM:
                continue
            for b in range(1, CLOTH_W + 1):
                p = (XC + ax * a + cx * b, HUB_Y + ay * a + cy * b)
                out['cloth'].append(p)
                if b == CLOTH_W or a % 2 == 0 or a == ARM:   # outer rail, cross bars, the tip bar
                    out['lattice'].append(p)
    return out


def wheel_cells():
    """The brake wheel's rim (the ring of Chebyshev radius WHEEL_R round the windshaft)."""
    r = WHEEL_R
    return [(XC + dx, HUB_Y + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1)
            if max(abs(dx), abs(dy)) == r]


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    tower(c)
    granary(c)
    doors(c)
    cap(c)
    sails(c)
    machinery(c)
    ground_floor(c)
    milling_floor(c)
    bin_floor(c)
    cap_floor(c)
    st.weather(w)
    info = dict(walk=walk_check(w), count=len(w.blocks))
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 12 x 12, the gravel lane."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def tower(c):
    """The slender octagon: the 7-across ring, cobblestone Y 93..97 and
    stone brick Y 98..103, its sloped course (Y 104); the 5-across ring,
    stone brick Y 104..109, the polished-andesite band (Y 110) and the
    dark-oak curb (Y 111); the floors (Y 93, the slabs Y 98..99, 104..105
    and 110..111) with their holes for the ladders and the hoist; windows."""
    for x, z in ring(R_LOW):
        for y in range(GROUND, COURSE):
            c.put(x, y, z, 'base' if y <= BASE_TOP else 'wall')
        c.put(x, COURSE, z, 'course', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in oct_(R_LOW - 1):
        c.put(x, F0 - 1, z, 'floor')
        for y in (F1 - 2, F1 - 1):
            c.put(x, y, z, 'floor')
    for x, z in ring(R_HIGH):
        for y in range(COURSE, BAND):
            c.put(x, y, z, 'wall')
        c.put(x, BAND, z, 'band')
        c.put(x, CURB, z, 'curb')
    for x, z in oct_(R_HIGH - 1):
        for lv in (F2, F3):
            for y in (lv - 2, lv - 1):
                c.put(x, y, z, 'floor')
    for (x, z), (lo, hi) in zip((LADDER_A, LADDER_B, LADDER_C), ((F0, F1), (F1, F2), (F2, F3))):
        for y in (hi - 2, hi - 1):
            c.remove(x, y, z)
    for lv in (F1, F2, F3):
        for y in (lv - 2, lv - 1):
            c.remove(HOIST[0], y, HOIST[1])
    for (x, z), y in (((XC - R_LOW, ZC), F0 + 1), ((XC, ZC + R_LOW), F0 + 1),
                      ((XC - R_LOW, ZC), F1 + 1), ((XC + R_LOW, ZC), F1 + 1), ((XC, ZC + R_LOW), F1 + 1),
                      ((XC, ZC - R_LOW), F1 + 1),
                      ((XC - R_HIGH, ZC), F2 + 1), ((XC + R_HIGH, ZC), F2 + 1), ((XC, ZC + R_HIGH), F2 + 1),
                      ((XC, ZC - R_HIGH), F2 + 1)):
        for yy in (y, y + 1):
            c.put(x, yy, z, 'glass')


def granary(c):
    """The granary: a spruce floor at lane level (Y 92), walls Y 93..96 (a
    cobblestone footing row, stone brick above, dark-oak corner posts), its
    west wall the tower's face where they meet; a deepslate-tile gable roof
    along z (eaves Y 97, ridge slab Y 99), 1 over at each gable; windows."""
    x0, x1, z0, z1 = GRANARY
    tower_cells = oct_(R_LOW)
    for x, z in granary_inside():
        c.put(x, GRANARY_FLOOR, z, 'granary_floor')
    for x, z in granary_cells() - granary_inside():
        corner = x in (x0, x1) and z in (z0, z1)
        for y in range(GROUND, GRANARY_WALL_TOP + 1):
            if corner:
                c.put(x, y, z, 'post', axis='y')
            else:
                c.put(x, y, z, 'base' if y == GROUND else 'wall')
    for x, z in GRANARY_WINDOWS:
        c.put(x, GROUND + 1, z, 'glass')
    for z in (z0, z1):                                       # the gables
        for x in range(x0 + 1, x1):
            c.put(x, GRANARY_WALL_TOP + 1, z, 'wall')
    xm = (x0 + x1) // 2
    for z in range(GRANARY_ROOF_Z[0], GRANARY_ROOF_Z[1] + 1):
        for k in range(2):                                   # eaves Y 97 at x 9 / 13, Y 98 at x 10 / 12
            for x, f in ((x0 + k, '+x'), (x1 - k, '-x')):
                if (x, z) not in tower_cells:
                    c.put(x, GRANARY_WALL_TOP + 1 + k, z, 'roof_stairs', facing=f, half='bottom')
        c.put(xm, GRANARY_RIDGE - 1, z, 'roof')
        c.put(xm, GRANARY_RIDGE, z, 'roof_slab', half='bottom')


def doors(c):
    """The front door (lane side), the door from the tower into the granary
    and the farm door (the granary's east wall): dark-oak doors, a chiseled
    lintel over each; a cobblestone step outside the front door and one up
    from the granary floor to the tower door."""
    x, z = FRONT_DOOR
    c.door(x, F0, z, 'door', facing='-z', hinge='left')
    c.put(x, F0 + 2, z, 'feature')
    c.put(x, GROUND, z - 1, 'step', facing='+z', half='bottom')
    x, z = TOWER_DOOR
    c.door(x, F0, z, 'door', facing='+x', hinge='left')
    c.put(x, F0 + 2, z, 'feature')
    sx, sz = GRANARY_STEP
    c.put(sx, GROUND, sz, 'step', facing='-x', half='bottom')
    x, z = FARM_DOOR
    c.door(x, GROUND, z, 'door', facing='+x', hinge='left')
    c.put(x, GROUND + 2, z, 'feature')


def cap(c):
    """The cap: a spruce deck over the curb (Y 111) where it overhangs the
    tower top; dark-oak plank walls (Y 112..114) with dark-oak corner posts
    and a pane in each side; gables front and back; a deepslate-tile gable
    roof, ridge along z, eaves Y 114, ridge cap Y 117, flush at the front
    (the sails turn just in front of it), 1 over at the back."""
    x0, x1, z0, z1 = CAP
    for x, z in cap_cells() - oct_(R_HIGH):
        c.put(x, CURB, z, 'cap_floor')
    for x, z in cap_ring():
        for y in range(F3, CAP_WALL_TOP + 1):
            corner = x in (x0, x1) and z in (z0, z1)
            c.put(x, y, z, 'cap_post' if corner else 'cap_wall', **({'axis': 'y'} if corner else {}))
    for x, z in CAP_WINDOWS:
        c.put(x, F3 + 1, z, 'glass')
    for z in (z0, z1):                                       # the gables
        for x in range(x0 + 1, x1):
            c.put(x, CAP_WALL_TOP + 1, z, 'cap_wall')
    for z in range(ROOF_Z[0], ROOF_Z[1] + 1):
        for k in range(3):                                   # eaves Y 114 at x 3 / 9 up to x 5 / 7 at Y 116
            c.put(x0 - 1 + k, CAP_WALL_TOP + k, z, 'roof_stairs', facing='+x', half='bottom')
            c.put(x1 + 1 - k, CAP_WALL_TOP + k, z, 'roof_stairs', facing='-x', half='bottom')
        c.put(XC, RIDGE - 1, z, 'roof')
        c.put(XC, RIDGE, z, 'roof_slab', half='bottom')


def sails(c):
    """The windshaft (dark-oak log along z from the hub through the cap's
    front gable to a bearing in the back wall), the hub, the four stocks
    (spruce logs), the cloth (white wool, z 3) and the lattice (spruce
    fences, z 2, in front of the cloth)."""
    for z in range(SAIL_Z, CAP[3]):
        c.put(XC, HUB_Y, z, 'shaft' if z > SAIL_Z else 'hub', axis='z')
    s = sail_cells()
    for x, y, axis in s['stock']:
        c.put(x, y, SAIL_Z, 'stock', axis=axis)
    for x, y in s['cloth']:
        c.put(x, y, CLOTH_Z, 'cloth')
    for x, y in s['lattice']:
        c.put(x, y, SAIL_Z, 'lattice')


def machinery(c):
    """The brake wheel on the windshaft (a spruce ring, z 8); the upright
    shaft (6, 6) from the milling floor to under the windshaft; its wallower
    (trapdoors, Y 113) and spur wheel (trapdoors, Y 103)."""
    for x, y in wheel_cells():
        c.put(x, y, WHEEL_Z, 'wheel')
    sx, sz = SHAFT
    for y in range(F1, HUB_Y):
        c.put(sx, y, sz, 'shaft', axis='y')
    for x, z in WALLOWER:
        c.put(x, HUB_Y - 1, z, 'gear', half='top', facing='+z')
    for x, z in SPUR:
        c.put(x, F1 + 3, z, 'gear', half='top', facing='+z')


def ladder(c, at, lo, hi, wall, post):
    """A ladder from level lo up through the slab to level hi, hung on its
    `wall` side; with `post`, a dark-oak post there up to the slab."""
    x, z = at
    dx, dz = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[wall]
    for y in range(lo, hi):
        c.put(x, y, z, 'ladder', wall=wall)
    if post:
        for y in range(lo, hi - SLAB):
            c.put(x + dx, y, z + dz, 'post', axis='y')


def ground_floor(c):
    """The tower's ground floor: meal barrels, a chest, ladder A, the foot
    of the hoist chain with a sack (barrel) hooked on, a lantern; the
    granary: hay bales and grain barrels 2 high, chests, a barrel, a
    lantern."""
    for x, z in TOWER_BARRELS:
        c.put(x, F0, z, 'barrel', facing='+y')
    x, z, f = TOWER_CHEST
    c.put(x, F0, z, 'chest', facing=f)
    (at, wall, post), lo, hi = LADDERS[0], F0, F1
    ladder(c, at, lo, hi, wall, post)
    hx, hz = HOIST
    c.put(hx, F0, hz, 'barrel', facing='+y')                 # a sack on the hoist
    for yy in range(F0 + 1, RIDGE - 1):
        c.put(hx, yy, hz, 'chain')
    c.put(7, F1 - SLAB - 1, 6, 'lantern', hanging=True)
    y = GROUND
    for x, z in HAY:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'hay')
    for x, z in GRAIN_BARRELS:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'barrel', facing='+y')
    for x, z, f in CHESTS[:-1]:
        c.put(x, y, z, 'chest', facing=f)
    for x, z in STORE_BARRELS:
        c.put(x, y, z, 'barrel', facing='+y')
    c.put((GRANARY[0] + GRANARY[1]) // 2, GRANARY_RIDGE - 2, 8, 'lantern', hanging=True)


def milling_floor(c):
    """The milling floor: the pair of millstones (bed stone, runner slab)
    fed by a hopper chute from the grain bin on the bin floor (hoppers
    Y 102..105), a meal barrel, the grindstone, ladder B, a lantern."""
    y = F1
    for x, z in STONES:
        c.put(x, y, z, 'bed_stone')
        c.put(x, y + 1, z, 'runner_stone', half='bottom')
        for yy in range(y + 2, F2):
            c.put(x, yy, z, 'hopper', facing='down')
    for x, z in MEAL:
        c.put(x, y, z, 'barrel', facing='+y')
    gx, gz = GRINDSTONE
    c.put(gx, y, gz, 'grindstone', axis='x')
    at, wall, post = LADDERS[1]
    ladder(c, at, F1, F2, wall, post)
    c.put(XC + R_LOW - 1, F2 - SLAB - 1, ZC, 'lantern', hanging=True)


def bin_floor(c):
    """The bin floor: the grain bin (barrel) over the chute, ladder C, a
    lantern."""
    for x, z in STONES:
        c.put(x, F2, z, 'barrel', facing='+y')
    at, wall, post = LADDERS[2]
    ladder(c, at, F2, F3, wall, post)
    c.put(7, F3 - SLAB - 1, 6, 'lantern', hanging=True)


def cap_floor(c):
    """The cap floor: a lantern hung from the roof (the machinery is in
    machinery(), the hoist chain in ground_floor())."""
    c.put(7, RIDGE - 2, 6, 'lantern', hanging=True)


# ---------------------------------------------------------------- checks
START = (FRONT_DOOR[0], GROUND, 0)   # COUNT: on the lane in front of the door
FARM_OUT = (FARM_DOOR[0] + 1, GROUND, FARM_DOOR[1])   # COUNT: on the lane outside the farm door


def walk_check(w):
    """Walk from the lane through the front door into the tower, through
    the granary door and down its step round the granary (every chest, the
    hay) and out of the farm door onto the lane; up ladder A to the milling
    floor (the millstones, the meal barrel, the grindstone), up ladder B to
    the bin floor (the grain bin) and up ladder C to the cap floor."""
    prev = B.walk(w, START, in_plot)
    tower_cells = oct_(R_LOW)
    inside = B.route(prev, {(XC, ZC)}, F0)
    indoors = tower_cells | granary_cells() | {FARM_OUT[::2]}   # out by the farm door only, not round the outside
    out = B.route(B.walk(w, inside[-1], lambda x, z: (x, z) in indoors), {FARM_OUT[::2]}, GROUND)
    routes = {
        'tower': inside,
        'granary': B.route(prev, {(11, 8)}, GROUND),
        'farm door': inside + out[1:],
        **{f'chest {k + 1}': B.route(prev, B.beside({(x, z)}), GROUND if (x, z) in granary_cells() else F0)
           for k, (x, z, _) in enumerate(CHESTS)},
        'hay': B.route(prev, B.beside(set(HAY)), GROUND),
        'ladder A': B.route(prev, {LADDER_A}, F0),
        'milling floor': B.route(prev, {(XC, ZC + 1)}, F1),
        **{f'millstone {k + 1}': B.route(prev, B.beside({p}), F1) for k, p in enumerate(STONES)},
        **{f'meal {k + 1}': B.route(prev, B.beside({p}), F1) for k, p in enumerate(MEAL)},
        'grindstone': B.route(prev, B.beside({GRINDSTONE}), F1),
        'ladder B': B.route(prev, {LADDER_B}, F1),
        'bin floor': B.route(prev, {(XC + 1, ZC)}, F2),
        **{f'grain bin {k + 1}': B.route(prev, B.beside({p}), F2) for k, p in enumerate(STONES)},
        'ladder C': B.route(prev, {LADDER_C}, F2),
        'cap floor': B.route(prev, {(XC, ZC + 1)}, F3),
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
