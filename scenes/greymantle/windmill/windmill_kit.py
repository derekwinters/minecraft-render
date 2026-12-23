"""Windmill: a slender greymantle tower mill on a low storage base, on one
plot (constants + build()).

A standalone module in the greymantle style on ONE whole 16 x 16 plot, to
stand beside the food farm: the farm grows the grain, the mill grinds it.
The mill stands in the middle of the usable 12 x 12 inside the 2-block
gravel lane, with open grass all round it; only the sails sweep out over
the lane, well above head height.

  * BASE: a low one-storey octagonal STAGE 9 across round the tower's foot:
    cobblestone walls (Y 93..96) under a short sloped ring of deepslate-tile
    stairs (Y 97..98) that the tower rises out of. It is the mill's store
    and hoist floor (walking Y 94): hay bales and grain barrels 2 high,
    chests, sacks waiting for the cart, the foot of the sack hoist; the
    FRONT DOOR from the lane (north) and the FARM DOOR (east, the farm side:
    mirror it for a farm to the west), each with a step outside; ladder A
    up through the base's ceiling into the tower.
  * TOWER: a SLENDER octagonal stone tower rising out of the base roof, 7
    across for the milling storey (GREY STONE BRICK, Y 99..103), stepping
    in at a sloped course of stairs (Y 104) to 5 across for the bin storey
    (Y 104..109), the polished-andesite band (Y 110) and the dark-oak CURB
    the cap turns on (Y 111). 25 tall to the ridge.
  * CAP: a dark-oak weatherboarded cap 5 x 6 (longer along the windshaft)
    riding the curb, under a deepslate-tile gable roof (ridge Y 117).
  * SAILS: four sails (a pinwheel, the cloth on the trailing side of each
    stock, so they turn anticlockwise seen from the front) on a horizontal
    WINDSHAFT out of the cap's front gable toward the lane (-z): spruce-log
    stocks 6 long from a dark-oak hub at Y 114, white-wool cloth 2 wide,
    a spruce-fence lattice in front of the cloth. The lowest sail tip is
    Y 108, 15 above the ground and 10 above the base roof.
  * MILLING FLOOR (Y 100): one pair of MILLSTONES (a smooth-stone bed stone
    under a smooth-stone-slab runner) fed by a HOPPER chute from the grain
    bin above, a meal barrel, a grindstone for dressing the stones; the
    UPRIGHT SHAFT up the middle with its spur wheel; ladder B.
  * BIN FLOOR (Y 106): the grain bin over the chute, the hoist chain;
    ladder C.
  * CAP FLOOR (Y 112): the WINDSHAFT with its BRAKE WHEEL and the wallower
    on the upright shaft, the head of the SACK HOIST whose chain hangs down
    through every floor to the base.

Vanilla Minecraft has no milling: the machinery is dressing and the
storage works.

The PLOT FRAME: x 0..15, z 0..15 from the plot's north-west corner, x east,
y world Y, z south: the front door and the sails face north onto the lane.

Sources: the plot rules, the walking level Y 93 and the 2-thick floors are
the user's (USER); the brief (a tower mill with sails, a milling floor and
grain storage, beside the food farm) is the user's issue (USER); a thinner
tower (review 1) and the storage folded into the base of the windmill for
more green space (review 2) are the user's (USER); every size here is an
ESTIMATE.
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
F0 = GROUND + PODIUM    # COUNT: the base's floor walks at Y 94, floor Y 93
F1 = F0 + CLEAR + SLAB  # COUNT: the milling floor Y 100 (slab Y 98..99)
F2 = F1 + CLEAR + SLAB  # COUNT: the bin floor Y 106 (slab Y 104..105)
F3 = F2 + CLEAR + SLAB  # COUNT: the cap floor Y 112 (slab Y 110..111)
LEVELS = (F0, F1, F2, F3)   # COUNT

# ---------------------------------------------------------------- the mill's axis
XC, ZC = 7, 7           # ESTIMATE: the axis in the middle of the usable 12 x 12 (x, z 2..13): grass all round

# ---------------------------------------------------------------- base (the low storage stage round the foot)
R_BASE = 4              # ESTIMATE: the base 9 across (x 3..11, z 3..11): one storey round the tower's foot
BASE_CHAMFER = 2        # ESTIMATE: |dx| + |dz| <= 6: straight sides 5 long, chamfers of 3 steps (rounder)
BASE_WALL_TOP = F0 + CLEAR - 2   # COUNT: cobblestone walls Y 93..96 (the floor row and 3 rows)
SKIRT_LOW = BASE_WALL_TOP + 1    # COUNT: the sloped roof ring: stairs on the base wall at Y 97 (the eaves) ...
SKIRT_HIGH = SKIRT_LOW + 1       # COUNT: ... and round the tower's foot at Y 98; inside the base 4 clear rows Y 94..97

# ---------------------------------------------------------------- tower (a slender octagon, one step in)
CHAMFER = 1             # ESTIMATE: |dx| + |dz| <= r + 1: straight sides 3 long, chamfers of 2 steps
R_LOW = 3               # ESTIMATE: the milling storey, 7 across (x 4..10, z 4..10), Y 99..103
R_HIGH = 2              # ESTIMATE: the bin storey, band and curb, 5 across (x 5..9, z 5..9), Y 104..111
TOWER_FOOT = SKIRT_HIGH + 1  # COUNT: the tower's stone-brick walls rise out of the base roof from Y 99
COURSE = F2 - SLAB           # COUNT: the stone-brick sloped course on the 7-across ring, Y 104
BAND = F3 - SLAB             # COUNT: the polished-andesite band on the 5-across ring, Y 110
CURB = F3 - 1                # COUNT: the dark-oak curb the cap turns on, Y 111

# ---------------------------------------------------------------- cap
CAP = (XC - 2, XC + 2, ZC - 2, ZC + 3)   # ESTIMATE: walls x 5..9, z 5..10 (5 x 6, long along the windshaft)
CAP_WALL_TOP = F3 + 2   # COUNT: the cap's walls Y 112..114
RIDGE = CAP_WALL_TOP + 3     # COUNT: the ridge cap (a slab) at Y 117; the roof's eaves Y 114
ROOF_Z = (CAP[2], CAP[3] + 1)  # ESTIMATE: the roof runs z 5..11: flush at the front (the sails), 1 over the back
CAP_WINDOWS = ((CAP[0], ZC + 1), (CAP[1], ZC + 1))   # ESTIMATE: a pane in each side wall of the cap, Y 113

# ---------------------------------------------------------------- windshaft and sails
HUB_Y = F3 + 2          # ESTIMATE: the windshaft and hub at Y 114
SAIL_Z = ZC - R_HIGH - 2   # COUNT: the stocks, hub and lattice in the plane z 3, two in front of the cap
CLOTH_Z = SAIL_Z + 1    # COUNT: the white-wool cloth one behind the lattice, z 4
ARM = 6                 # ESTIMATE: each stock 6 long from the hub: the sails span x 1..13, Y 108..120
CLOTH_W = 2             # ESTIMATE: the cloth 2 wide on the trailing side of each stock
CLOTH_FROM = 2          # ESTIMATE: the cloth starts 2 out from the hub (the stock's heel bare)
SAILS = (               # (arm direction (dx, dy), cloth side (dx, dy)): a pinwheel, anticlockwise from the front
    ((0, 1), (1, 0)),   # up: cloth to the east
    ((-1, 0), (0, 1)),  # west: cloth above
    ((0, -1), (-1, 0)),  # down: cloth to the west
    ((1, 0), (0, -1)),  # east: cloth below
)
WHEEL_Z = ZC + 2        # ESTIMATE: the brake wheel on the windshaft (a 3 x 3 ring, in the plane z 9)
WHEEL_R = 1             # ESTIMATE

# ---------------------------------------------------------------- doors, ladders, hoist, machinery
FRONT_DOOR = (XC, ZC - R_BASE)    # COUNT: the front door (7, 3) on the lane side, a step outside at z 2
FARM_DOOR = (XC + R_BASE, ZC)     # COUNT: the farm door (11, 7) in the base's east face, a step outside at x 12
BASE_WINDOWS = ((XC - R_BASE, ZC), (XC, ZC + R_BASE))   # ESTIMATE: west and back windows in the base, Y 95..96
LADDERS = (             # ESTIMATE: (x, z), the side the ladder hangs on, a dark-oak post there below the slab?
    ((XC, ZC + 2), '+z', True),       # A: base -> milling floor (Y 94..99), on a post (7, 10), then the tower wall
    ((XC + 1, ZC + 1), '+z', True),   # B: milling floor -> bin floor (Y 100..105), on a post (8, 9), then the wall
    ((XC - 1, ZC + 1), '-x', False),  # C: bin floor -> cap floor (Y 106..111), on the 5-across wall
)
LADDER_A, LADDER_B, LADDER_C = (p for p, _, _ in LADDERS)
HOIST = (XC - 1, ZC - 1)    # ESTIMATE: the sack-hoist well (6, 6): the chain hangs from the cap roof to the base
SHAFT = (XC, ZC)            # COUNT: the upright shaft (7, 7), Y 100..113, under the windshaft
STONES = ((XC, ZC - 1),)    # ESTIMATE: one pair of millstones, in front of the upright shaft
MEAL = ((XC, ZC - 2),)      # ESTIMATE: the meal barrel in front of the stones
GRINDSTONE = (XC - 2, ZC - 1)   # ESTIMATE: the grindstone for dressing the stones
SPUR = ((XC - 1, ZC), (XC + 1, ZC), (XC, ZC + 1))     # ESTIMATE: the spur wheel's teeth (trapdoors, Y 103)
WALLOWER = ((XC - 1, ZC), (XC + 1, ZC), (XC, ZC - 1))  # ESTIMATE: the wallower's teeth (trapdoors, Y 113)
SECTION_X = XC          # ESTIMATE (view only): the section plane through the shafts, the stones, the door and the hub

# ---------------------------------------------------------------- the base's store (round the walls)
HAY = ((XC - 3, ZC + 1), (XC - 3, ZC + 2), (XC - 2, ZC + 3), (XC - 1, ZC + 3))   # ESTIMATE: hay 2 high, back-west
GRAIN_BARRELS = ((XC - 3, ZC - 2), (XC - 3, ZC - 1), (XC + 1, ZC + 3), (XC + 2, ZC + 3))   # ESTIMATE: 2 high
MEAL_BARRELS = ((XC + 3, ZC + 1), (XC + 3, ZC + 2))   # ESTIMATE: meal sacks (barrels) by the farm door for the cart
STORE_BARRELS = ((XC - 2, ZC - 3), (XC - 1, ZC - 3))  # ESTIMATE: two more barrels by the front door
CHESTS = ((XC + 1, ZC - 3, '+z'), (XC + 2, ZC - 3, '+z'), (XC + 3, ZC - 2, '-x'), (XC + 3, ZC - 1, '-x'))  # ESTIMATE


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


def base_oct(r=R_BASE):
    """The base's octagon of radius r (chamfer BASE_CHAMFER)."""
    return B.octagon(XC, ZC, r, BASE_CHAMFER)


def base_ring():
    """The base's wall ring (9 across)."""
    return B.oct_ring(XC, ZC, R_BASE, BASE_CHAMFER)


def base_inside():
    """The base's floor inside its walls (7 across, 45 cells)."""
    return base_oct(R_BASE - 1)


def footprint():
    """Every (x, z) the mill stands on at grade: the base."""
    return base_oct()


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
    base(c)
    tower(c)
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


def base(c):
    """The low storage stage round the tower's foot: its floor (Y 93), the
    cobblestone walls (Y 93..96), the sloped roof ring of deepslate-tile
    stairs, on the wall (Y 97, the eaves; full tiles on the chamfers so the
    hips close) and round the tower's foot (Y 98), which is also the base's
    ceiling outside the tower; windows."""
    for x, z in base_inside():
        c.put(x, F0 - 1, z, 'floor')
    for x, z in base_ring():
        for y in range(GROUND, BASE_WALL_TOP + 1):
            c.put(x, y, z, 'base')
        if max(abs(x - XC), abs(z - ZC)) < R_BASE:           # a chamfer cell: a full block closes the hip
            c.put(x, SKIRT_LOW, z, 'roof')
        else:
            c.put(x, SKIRT_LOW, z, 'roof_stairs', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in base_inside() - oct_(R_LOW - 1):
        c.put(x, SKIRT_HIGH, z, 'roof_stairs', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in BASE_WINDOWS:
        for y in (F0 + 1, F0 + 2):
            c.put(x, y, z, 'glass')


def tower(c):
    """The slender octagon rising out of the base roof: the 7-across ring,
    stone brick Y 99..103, its sloped course (Y 104); the 5-across ring,
    stone brick Y 104..109, the polished-andesite band (Y 110) and the
    dark-oak curb (Y 111); the floors (the slabs Y 98..99, 104..105 and
    110..111) with their holes for the ladders and the hoist; windows."""
    for x, z in ring(R_LOW):
        for y in range(TOWER_FOOT, COURSE):
            c.put(x, y, z, 'wall')
        c.put(x, COURSE, z, 'course', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in oct_(R_LOW - 1):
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
    for (x, z), y in (((XC - R_LOW, ZC), F1 + 1), ((XC + R_LOW, ZC), F1 + 1), ((XC, ZC + R_LOW), F1 + 1),
                      ((XC, ZC - R_LOW), F1 + 1),
                      ((XC - R_HIGH, ZC), F2 + 1), ((XC + R_HIGH, ZC), F2 + 1), ((XC, ZC + R_HIGH), F2 + 1),
                      ((XC, ZC - R_HIGH), F2 + 1)):
        for yy in (y, y + 1):
            c.put(x, yy, z, 'glass')


def doors(c):
    """The front door (lane side) and the farm door (the base's east face):
    dark-oak doors, a chiseled lintel over each, a cobblestone step outside
    each (on the grass, off the lane)."""
    for (x, z), out, f in ((FRONT_DOOR, (0, -1), '-z'), (FARM_DOOR, (1, 0), '+x')):
        c.door(x, F0, z, 'door', facing=f, hinge='left')
        c.put(x, F0 + 2, z, 'feature')
        back = {'-z': '+z', '+x': '-x'}[f]
        c.put(x + out[0], GROUND, z + out[1], 'step', facing=back, half='bottom')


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
    """The base, the mill's store and hoist floor: hay bales and grain
    barrels 2 high, meal sacks (barrels) by the farm door, store barrels,
    chests, ladder A on its post, the foot of the hoist chain with a sack
    (barrel) hooked on, a lantern."""
    y = F0
    for x, z in HAY:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'hay')
    for x, z in GRAIN_BARRELS:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'barrel', facing='+y')
    for x, z in MEAL_BARRELS + STORE_BARRELS:
        c.put(x, y, z, 'barrel', facing='+y')
    for x, z, f in CHESTS:
        c.put(x, y, z, 'chest', facing=f)
    at, wall, post = LADDERS[0]
    ladder(c, at, F0, F1, wall, post)
    hx, hz = HOIST
    c.put(hx, F0, hz, 'barrel', facing='+y')                 # a sack on the hoist
    for yy in range(F0 + 1, RIDGE - 1):
        c.put(hx, yy, hz, 'chain')
    c.put(XC + 1, F1 - SLAB - 1, ZC + 1, 'lantern', hanging=True)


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
    c.put(XC + 1, F3 - SLAB - 1, ZC, 'lantern', hanging=True)


def cap_floor(c):
    """The cap floor: a lantern hung from the roof (the machinery is in
    machinery(), the hoist chain in ground_floor())."""
    c.put(XC + 1, RIDGE - 2, ZC, 'lantern', hanging=True)


# ---------------------------------------------------------------- checks
START = (FRONT_DOOR[0], GROUND, 0)   # COUNT: on the lane in front of the door
FARM_OUT = (FARM_DOOR[0] + 2, GROUND, FARM_DOOR[1])   # COUNT: on the grass outside the farm door's step


def walk_check(w):
    """Walk from the lane up the step and through the front door into the
    base, round the store (every chest, the hay, the meal barrels) and out
    of the farm door down its step onto the grass; up ladder A to the
    milling floor (the millstones, the meal barrel, the grindstone), up
    ladder B to the bin floor (the grain bin) and up ladder C to the cap
    floor."""
    prev = B.walk(w, START, in_plot)
    inside = B.route(prev, {(XC, ZC)}, F0)
    indoors = footprint() | {(FARM_DOOR[0] + 1, FARM_DOOR[1]), FARM_OUT[::2]}   # out by the farm door only
    out = B.route(B.walk(w, inside[-1], lambda x, z: (x, z) in indoors), {FARM_OUT[::2]}, GROUND)
    routes = {
        'base': inside,
        'farm door': inside + out[1:],
        **{f'chest {k + 1}': B.route(prev, B.beside({(x, z)}), F0) for k, (x, z, _) in enumerate(CHESTS)},
        'hay': B.route(prev, B.beside(set(HAY)), F0),
        'meal sacks': B.route(prev, B.beside(set(MEAL_BARRELS)), F0),
        'grain barrels': B.route(prev, B.beside(set(GRAIN_BARRELS)), F0),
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
