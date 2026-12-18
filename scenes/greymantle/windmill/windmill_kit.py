"""Windmill: a greymantle tower mill on one plot (constants + build()).

A standalone module in the greymantle style on ONE whole 16 x 16 plot, to
stand beside the food farm: the farm grows the grain, the mill grinds it.
Everything at grade stands on the usable 12 x 12 inside the 2-block gravel
lane; only the sails sweep out over the lane, well above head height.

  * TOWER: an octagonal stone tower that TAPERS in two steps, each marked
    by a sloped course of stairs: a COBBLESTONE ground storey 11 across
    (Y 93..97), a GREY STONE-BRICK milling storey 9 across (Y 98..103), and
    a 7-across top ring (a polished-andesite band, Y 104, and the dark-oak
    CURB the cap turns on, Y 105).
  * CAP: a dark-oak weatherboarded cap 7 x 9 (longer along the windshaft)
    riding the curb, under a deepslate-tile gable roof (ridge Y 112); it
    overhangs the tower top, as a turning cap does.
  * SAILS: four sails (a pinwheel, the cloth on the trailing side of each
    stock, so they turn anticlockwise seen from the front) on a horizontal
    WINDSHAFT out of the cap's front gable toward the lane (-z): spruce-log
    stocks 7 long from a dark-oak hub at Y 108, white-wool cloth 2 wide,
    a spruce-fence lattice in front of the cloth. The lowest sail tip is
    Y 101, 8 above the ground.
  * GROUND FLOOR (walking Y 94): the GRAIN STORE: hay bales, barrels of
    grain, chests; the front door to the lane and the FARM DOOR on the east
    face (the farm side: mirror it for a farm to the west); ladder A up.
  * MILLING FLOOR (Y 100): two pairs of MILLSTONES (a smooth-stone bed
    stone under a smooth-stone-slab runner) fed by HOPPER chutes from the
    grain bins above, a meal barrel at each, a grindstone for dressing the
    stones; the UPRIGHT SHAFT down the middle with its spur wheel; ladder B.
  * SACK FLOOR in the cap (Y 106): the grain bins over the chutes, sacks,
    the WINDSHAFT with its BRAKE WHEEL and the wallower on the upright
    shaft, the head of the SACK HOIST whose chain hangs down through every
    floor to the ground floor.

Vanilla Minecraft has no milling: the machinery is dressing and the
storage works.

The PLOT FRAME: x 0..15, z 0..15 from the plot's north-west corner, x east,
y world Y, z south: the front door and the sails face north onto the lane.

Sources: the plot rules, the walking level Y 93 and the 2-thick floors are
the user's (USER); the brief (a tower mill with sails, a milling floor and
grain storage, beside the food farm) is the user's issue (USER); every size
here is an ESTIMATE.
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
F0 = GROUND + PODIUM    # COUNT: the ground floor (grain store) walks at Y 94, floor Y 93
F1 = F0 + CLEAR + SLAB  # COUNT: the milling floor Y 100 (slab Y 98..99)
F2 = F1 + CLEAR + SLAB  # COUNT: the sack floor in the cap Y 106 (slab Y 104..105)
LEVELS = (F0, F1, F2)   # COUNT

# ---------------------------------------------------------------- tower (an octagon that tapers)
XC, ZC = 7, 8           # ESTIMATE: the tower's axis; x 7 is half a block west of the plot's middle (odd widths)
CHAMFER = 2             # ESTIMATE: |dx| + |dz| <= r + 2: straight sides 5 long, chamfers 3 steps
R_BASE = 5              # ESTIMATE: the cobblestone ground storey, 11 across (x 2..12, z 3..13), Y 93..97
R_BODY = 4              # ESTIMATE: the stone-brick milling storey, 9 across (x 3..11, z 4..12), Y 98..103
R_TOP = 3               # ESTIMATE: the band (Y 104) and curb (Y 105), 7 across (x 4..10, z 5..11)
BASE_TOP = F1 - SLAB - 1     # COUNT: the cobblestone ground storey's top row, Y 97
COURSE_1 = F1 - SLAB         # COUNT: the cobblestone sloped course on the base ring, Y 98
COURSE_2 = F2 - SLAB         # COUNT: the stone-brick sloped course on the body ring, Y 104
BAND = F2 - SLAB             # COUNT: the polished-andesite band on the top ring, Y 104
CURB = F2 - 1                # COUNT: the dark-oak curb the cap turns on, Y 105

# ---------------------------------------------------------------- cap
CAP = (4, 10, 4, 12)    # ESTIMATE: the cap's walls x 4..10, z 4..12 (7 x 9, long along the windshaft)
CAP_WALL_TOP = F2 + 2   # COUNT: the cap's walls Y 106..108
RIDGE = CAP_WALL_TOP + 4     # COUNT: the ridge cap (a slab) at Y 112; the roof's eaves Y 108
ROOF_Z = (CAP[2], CAP[3] + 1)  # ESTIMATE: the roof runs z 4..13: flush at the front (the sails), 1 over the back
CAP_WINDOWS = ((CAP[0], 9), (CAP[1], 9))   # ESTIMATE: a pane in each side wall of the cap, Y 107

# ---------------------------------------------------------------- windshaft and sails
HUB_Y = F2 + 2          # ESTIMATE: the windshaft and hub at Y 108
SAIL_Z = 2              # ESTIMATE: the sail stocks, hub and lattice in the plane z 2 (the front of the usable area)
CLOTH_Z = SAIL_Z + 1    # COUNT: the white-wool cloth one behind the lattice, z 3
ARM = 7                 # ESTIMATE: each stock 7 long from the hub: the sails span x 0..14, Y 101..115
CLOTH_W = 2             # ESTIMATE: the cloth 2 wide on the trailing side of each stock
CLOTH_FROM = 2          # ESTIMATE: the cloth starts 2 out from the hub (the stock's heel bare)
SAILS = (               # (arm direction (dx, dy), cloth side (dx, dy)): a pinwheel, anticlockwise from the front
    ((0, 1), (1, 0)),   # up: cloth to the east
    ((-1, 0), (0, 1)),  # west: cloth above
    ((0, -1), (-1, 0)),  # down: cloth to the west
    ((1, 0), (0, -1)),  # east: cloth below
)
WHEEL_Z = 7             # ESTIMATE: the brake wheel on the windshaft (radius 2, in the plane z 7)
WHEEL_R = 2             # ESTIMATE

# ---------------------------------------------------------------- doors, ladders, hoist, machinery
FRONT_DOOR = (XC, ZC - R_BASE)    # COUNT: the front door (7, 3) on the lane side, a step outside at z 2
FARM_DOOR = (XC + R_BASE, ZC)     # COUNT: the farm door (12, 8) on the east face, a step outside at x 13
LADDER_A = (5, 10)      # ESTIMATE: ground floor -> milling floor (Y 94..99), against a dark-oak post at z 11
LADDER_B = (9, 10)      # ESTIMATE: milling floor -> sack floor (Y 100..105), against a dark-oak post at z 11
HOIST = (6, 10)         # ESTIMATE: the sack-hoist well: the chain hangs from the cap roof to the ground floor
SHAFT = (XC, ZC)        # COUNT: the upright shaft (7, 8), Y 100..107, under the windshaft
STONES = ((5, 8), (9, 8))    # ESTIMATE: the two pairs of millstones either side of the upright shaft
MEAL = ((4, 8), (10, 8))     # ESTIMATE: a meal barrel at the outer side of each pair of stones
GRINDSTONE = (7, 11)    # ESTIMATE: the grindstone for dressing the stones, on the milling floor's back
SECTION_X = XC          # ESTIMATE (view only): the section plane through the shafts, the door and the hub

# ---------------------------------------------------------------- ground floor: the grain store
HAY = ((3, 6), (3, 7), (3, 9), (3, 10))          # ESTIMATE: hay bales 2 high on the west wall
GRAIN_BARRELS = ((6, 12), (7, 12), (8, 12), (9, 12), (5, 12))   # ESTIMATE: grain barrels 2 high along the back
CHESTS = ((4, 5, '+x'), (10, 5, '-x'), (11, 6, '-x'), (11, 10, '-x'), (10, 11, '-x'))  # ESTIMATE: (x, z, front)
STORE_BARRELS = ((5, 4), (9, 4), (11, 7), (11, 9))  # ESTIMATE: more barrels round the walls


def in_plot(x, z):
    return 0 <= x < SITE_X and 0 <= z < SITE_Z


def in_usable(x, z):
    return USABLE_X[0] <= x <= USABLE_X[1] and USABLE_Z[0] <= z <= USABLE_Z[1]


def oct_(r):
    return B.octagon(XC, ZC, r, CHAMFER)


def ring(r):
    return B.oct_ring(XC, ZC, r, CHAMFER)


def cap_cells():
    x0, x1, z0, z1 = CAP
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def cap_ring():
    x0, x1, z0, z1 = CAP
    return {(x, z) for x, z in cap_cells() if x in (x0, x1) or z in (z0, z1)}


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
    """The brake wheel's rim (Chebyshev radius WHEEL_R round the windshaft, no corners) and spokes."""
    r = WHEEL_R
    rim = [(XC + dx, HUB_Y + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1)
           if max(abs(dx), abs(dy)) == r and not (abs(dx) == r and abs(dy) == r)]
    spokes = [(XC + dx, HUB_Y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return rim, spokes


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = B.style()
    w = World()
    c = Canvas(w, roles=B.roles())
    terrain(c)
    tower(c)
    doors(c)
    cap(c)
    sails(c)
    machinery(c)
    grain_store(c)
    milling_floor(c)
    sack_floor(c)
    st.weather(w)
    info = dict(walk=walk_check(w), count=len(w.blocks))
    return w, info


def terrain(c):
    """The pad layer (Y 92): grass on the usable 12 x 12, the gravel lane."""
    for x in range(SITE_X):
        for z in range(SITE_Z):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')


def tower(c):
    """The tapering octagon: the cobblestone ground storey (ring r 5, Y
    93..97) and its sloped course (Y 98); the stone-brick milling storey
    (ring r 4, Y 98..103) and its sloped course (Y 104); the top ring (r 3):
    the polished-andesite band (Y 104) and the dark-oak curb (Y 105); the
    floors (Y 93, the slabs Y 98..99 and Y 104..105) with their holes for the
    ladders, the hoist, the chutes and the upright shaft; windows."""
    for x, z in ring(R_BASE):
        for y in range(GROUND, BASE_TOP + 1):
            c.put(x, y, z, 'base')
        c.put(x, COURSE_1, z, 'base_stairs', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in oct_(R_BASE - 1):
        c.put(x, F0 - 1, z, 'floor')
    for x, z in ring(R_BODY):
        for y in range(COURSE_1, COURSE_2):
            c.put(x, y, z, 'wall')
        c.put(x, COURSE_2, z, 'course', facing=B.inward(XC, ZC, x, z), half='bottom')
    for x, z in oct_(R_BODY - 1):
        for y in (F1 - 2, F1 - 1):
            c.put(x, y, z, 'floor')
    for x, z in ring(R_TOP):
        c.put(x, BAND, z, 'band')
        c.put(x, CURB, z, 'curb')
    for x, z in oct_(R_TOP - 1):
        for y in (F2 - 2, F2 - 1):
            c.put(x, y, z, 'floor')
    for (x, z), ys in ((LADDER_A, (F1 - 2, F1 - 1)), (HOIST, (F1 - 2, F1 - 1)),
                       (LADDER_B, (F2 - 2, F2 - 1)), (HOIST, (F2 - 2, F2 - 1))):
        for y in ys:
            c.remove(x, y, z)
    for x, z, ys in ((XC - R_BASE, ZC, (F0 + 1, F0 + 2)), (XC, ZC + R_BASE, (F0 + 1, F0 + 2)),
                     (XC - R_BODY, ZC, (F1 + 1, F1 + 2)), (XC + R_BODY, ZC, (F1 + 1, F1 + 2)),
                     (XC, ZC + R_BODY, (F1 + 1, F1 + 2)), (XC, ZC - R_BODY, (F1 + 1, F1 + 2))):
        for y in ys:
            c.put(x, y, z, 'glass')


def doors(c):
    """The front door (lane side) and the farm door (east face): dark-oak
    doors in the cobblestone wall, a chiseled lintel over each, a
    cobblestone step outside."""
    x, z = FRONT_DOOR
    c.door(x, F0, z, 'door', facing='-z', hinge='left')
    c.put(x, F0 + 2, z, 'feature')
    c.put(x, GROUND, z - 1, 'step', facing='+z', half='bottom')
    x, z = FARM_DOOR
    c.door(x, F0, z, 'door', facing='+x', hinge='left')
    c.put(x, F0 + 2, z, 'feature')
    c.put(x + 1, GROUND, z, 'step', facing='-x', half='bottom')


def cap(c):
    """The cap: a spruce deck over the curb (Y 105) where it overhangs the
    tower top; dark-oak plank walls (Y 106..108) with dark-oak corner posts
    and a pane in each side; gables front and back; a deepslate-tile gable
    roof, ridge along z, eaves Y 108, ridge cap Y 112, flush at the front
    (the sails turn just in front of it), 1 over at the back."""
    x0, x1, z0, z1 = CAP
    for x, z in cap_cells() - oct_(R_TOP):
        c.put(x, CURB, z, 'cap_floor')
    for x, z in cap_ring():
        for y in range(F2, CAP_WALL_TOP + 1):
            corner = x in (x0, x1) and z in (z0, z1)
            c.put(x, y, z, 'cap_post' if corner else 'cap_wall', **({'axis': 'y'} if corner else {}))
    for x, z in CAP_WINDOWS:
        c.put(x, F2 + 1, z, 'glass')
    for z in (z0, z1):                                       # the gables
        for k in range(1, 3):
            for x in range(x0 + k, x1 - k + 1):
                c.put(x, CAP_WALL_TOP + k, z, 'cap_wall')
    for z in range(ROOF_Z[0], ROOF_Z[1] + 1):
        for k in range(4):                                   # eaves Y 108 at x 3 / 11 up to x 6 / 8 at Y 111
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
    """The brake wheel on the windshaft (a spruce rim and fence spokes, z 7);
    the upright shaft (7, 8) from the milling floor to under the windshaft;
    its wallower (trapdoors, Y 107) and spur wheel (trapdoors, Y 103)."""
    rim, spokes = wheel_cells()
    for x, y in rim:
        c.put(x, y, WHEEL_Z, 'wheel')
    for x, y in spokes:
        c.put(x, y, WHEEL_Z, 'spoke')
    sx, sz = SHAFT
    for y in range(F1, HUB_Y):
        c.put(sx, y, sz, 'shaft', axis='y')
    for dx, dz in ((1, 0), (-1, 0), (0, 1)):                 # the wallower, under the brake wheel's rim
        c.put(sx + dx, HUB_Y - 1, sz + dz, 'gear', half='top', facing='+z')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):        # the spur wheel drives the stone nuts
        c.put(sx + dx, F1 + 3, sz + dz, 'gear', half='top', facing='+z')


def grain_store(c):
    """The ground floor: hay bales, grain barrels and chests round the
    walls; ladder A on its post; the foot of the hoist chain with a sack
    (barrel) hooked on; a lantern."""
    y = F0
    for x, z in HAY:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'hay')
    for x, z in GRAIN_BARRELS:
        for dy in (0, 1):
            c.put(x, y + dy, z, 'barrel', facing='+y')
    for x, z, f in CHESTS:
        c.put(x, y, z, 'chest', facing=f)
    for x, z in STORE_BARRELS:
        c.put(x, y, z, 'barrel', facing='+y')
    ladder(c, LADDER_A, F0, F1)
    hx, hz = HOIST
    c.put(hx, y, hz, 'barrel', facing='+y')                  # a sack on the hoist
    for yy in range(y + 1, RIDGE - 1):
        c.put(hx, yy, hz, 'chain')
    c.put(8, F1 - SLAB - 1, 7, 'lantern', hanging=True)


def ladder(c, at, lo, hi):
    """A ladder from level lo up through the slab to level hi, against a
    dark-oak post on its +z side (the post stops under the slab)."""
    x, z = at
    for y in range(lo, hi):
        c.put(x, y, z, 'ladder', wall='+z')
    for y in range(lo, hi - SLAB):
        c.put(x, y, z + 1, 'post', axis='y')


def milling_floor(c):
    """The milling floor: two pairs of millstones (bed stone, runner slab),
    each fed by a hopper chute from its grain bin on the sack floor (hoppers
    Y 102..105), a meal barrel beside each, the grindstone, ladder B, a
    lantern."""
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
    ladder(c, LADDER_B, F1, F2)
    c.put(8, F2 - SLAB - 1, 10, 'lantern', hanging=True)


def sack_floor(c):
    """The sack floor in the cap: a grain bin (barrel) over each chute,
    sacks (barrels), a lantern hung from the roof."""
    y = F2
    for x, z in STONES:
        c.put(x, y, z, 'barrel', facing='+y')
    for x, z in ((8, 11), (9, 11)):
        c.put(x, y, z, 'barrel', facing='+y')
    c.put(5, RIDGE - 3, 10, 'lantern', hanging=True)


# ---------------------------------------------------------------- checks
START = (FRONT_DOOR[0], GROUND, 0)   # COUNT: on the lane in front of the door


def walk_check(w):
    """Walk from the lane through the front door round the grain store
    (every chest), out of the farm door, up ladder A to the milling floor
    (both millstones, both meal barrels, the grindstone) and up ladder B to
    the sack floor (both grain bins)."""
    prev = B.walk(w, START, in_plot)
    fx, fz = FARM_DOOR
    inside = B.route(prev, {(XC, ZC)}, F0)
    tower_and_step = oct_(R_BASE) | {(fx + 1, fz)}            # out by the farm door only, not round the outside
    out = B.route(B.walk(w, inside[-1], lambda x, z: (x, z) in tower_and_step), {(fx + 1, fz)}, F0)
    routes = {
        'grain store': inside,
        'farm door': inside + out[1:],
        **{f'chest {k + 1}': B.route(prev, B.beside({(x, z)}), F0) for k, (x, z, _) in enumerate(CHESTS)},
        'hay': B.route(prev, B.beside(set(HAY)), F0),
        'ladder A': B.route(prev, {LADDER_A}, F0),
        'milling floor': B.route(prev, {(XC, ZC - 2)}, F1),
        **{f'millstone {k + 1}': B.route(prev, B.beside({p}), F1) for k, p in enumerate(STONES)},
        **{f'meal {k + 1}': B.route(prev, B.beside({p}), F1) for k, p in enumerate(MEAL)},
        'grindstone': B.route(prev, B.beside({GRINDSTONE}), F1),
        'ladder B': B.route(prev, {LADDER_B}, F1),
        'sack floor': B.route(prev, {(XC, 10)}, F2),
        **{f'grain bin {k + 1}': B.route(prev, B.beside({p}), F2) for k, p in enumerate(STONES)},
    }
    return routes


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', {k: len(v) for k, v in info['walk'].items()})
