"""Modular castle: the lava house (the castle's lava supply), one 16 x 16 cell.

Bedrock Edition infinite lava: a lava SOURCE sits on a solid block, pointed
dripstone hangs from the underside of that block, and an empty cauldron
under the tip slowly fills with lava. The sources are never used up.

The house is two storeys of the 6-row standard (kit.py / catalog.md):
    ground floor (walks at g)       cauldron hall: 20 cauldrons in two 2-wide
                                    rows, 5 long (x 4..5, x 10..11; z 3..7),
                                    each under its own lava column; the two
                                    2 x 5 lava strips sit at y 3 inside a
                                    polished-deepslate curb; free back room
                                    z 8..12 with the stair
    upper storey (walks at g + 6)   gallery: a railed viewing hole (2 x 5,
                                    through the slab) over each lava strip;
                                    the rest is free floor
Per cauldron column (x, z), y relative to g (USER, revision 4):
    y 4..6  open viewing hole (slab removed), railed on the upper storey
    y 3     lava source          (top clear row of the ground storey)
    y 2     dripstone block      (root / safety block)
    y 1     pointed dripstone    ONE, hanging (it is the tip)
    y 0     cauldron             (directly under the tip, no air between)

Furnaces and blast furnaces are NOT in this module: they live by the storage
vault (USER).

Builder: lava_house(w, cx0, cz0, g, p) like the kit.py builders (cell
origin, walking level, colourway). Style "lava house": accent A on a 2-row
band at the upper slab (y 4..5) and on the jambs of the upper windows;
accent B on a 1-row eaves course (y 11) and the door jambs.

Design decided with the user's thread; every size is ESTIMATE (proposal)
unless marked USER or AGREED.

    python -m blockrender scenes/modular-castle/lava_house.py

Writes out/lava_house_<view>.png: iso, cut, section, long, plan_ground,
plan_upper, plans.
"""
import os
import sys
from collections import Counter, deque

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                                         # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402

# ---------------------------------------------------------------- plot and shell
CELL = 16                   # USER: modules sit on 16 x 16 cells
YARD = 2                    # AGREED (connections doc): 2-row foundation margin = the yard ring
BLD_X0, BLD_X1 = 2, 13      # ESTIMATE (decided): building 12 x 12, 1-thick walls
BLD_Z0, BLD_Z1 = 2, 13
IN_X0, IN_X1 = BLD_X0 + 1, BLD_X1 - 1      # interior 3..12
IN_Z0, IN_Z1 = BLD_Z0 + 1, BLD_Z1 - 1
STOREYS = 2                 # ESTIMATE (decided): ground + upper
WALL_TOP = K.STOREY * STOREYS - 1          # AGREED standard: walls y 0..11
UPPER = K.STOREY            # AGREED standard: upper storey walks at y 6, slab y 4..5
ROOF_DECK = (WALL_TOP - 1, WALL_TOP)       # 2-thick roof deck y 10..11 (USER: floors 2 thick)
ROOF_Y = WALL_TOP + 1       # hipped slate roof from y 12, as the gatehouse
ROOF_OVERHANG = 0           # ESTIMATE: flush, as the gatehouse (keeps the eaves course visible)

# ---------------------------------------------------------------- lava columns
ROWS = [(4, 5), (10, 11)]   # USER: two 2-wide cauldron rows, west x 4..5 and east x 10..11 ...
ROW_Z = (3, 7)              # USER: ... 5 long, front to back z 3..7 ("about 15-20 sources"):
                            #   2 rows x 2 wide x 5 long = 20 columns
AISLE_W = (3, 3)            # USER: west aisle along the west wall
AISLE_C = (6, 9)            # USER: central aisle, 4 wide, from the door at x 7..8
AISLE_E = (12, 12)          # USER: east aisle along the east wall
BACK_Z = (ROW_Z[1] + 1, IN_Z1)   # USER: the back half z 8..12 is free room (stair in it)
CAULDRON_Y = 0              # USER (rev. 4): cauldron on the ground floor
DRIP_Y = 1                  # USER (rev. 4): ONE pointed dripstone, hanging, right on the cauldron
ROOT_Y = 2                  # USER (rev. 4): root safety block (dripstone block)
LAVA_Y = 3                  # USER (rev. 4): lava source, top clear row of the ground storey
DRIP_REACH = 10             # Bedrock rule: cauldron at most 10 blocks below the tip
CURB = 'polished_deepslate' # ESTIMATE (my choice): 1-block curb ring round each lava strip, y 3,
                            #   dark against the lava, distinct from the dripstone roots
CURB_Z = ROW_Z[1] + 1       # USER: the curb closes the strips' back ends at z 8 (front: wall z 2)
HOLE_Y = (K.STOREY - 2, K.STOREY - 1)  # USER: viewing hole through both upper-slab rows, y 4..5
FILLED = {(x, z) for x in (4, 5, 10, 11) for z in range(ROW_Z[0], ROW_Z[1] + 1)
          if (2 * x + 3 * z) % 4 < 2}
# ^ ESTIMATE: which cauldrons are drawn already full (they fill at random)

# ---------------------------------------------------------------- door and windows
DOOR_X = (7, 8)             # AGREED (seam/door rule): front door at local 7..8 ...
DOOR_H = 3                  # ... 3 high (iron door 2 + iron-bar transom)
DOOR_LINTEL = DOOR_H        # chiseled lintel at y 3
GROUND_WIN_Z = (5, 10)      # ESTIMATE: ground windows in both side walls: by the rows, in the back room
GROUND_WIN_Y = (1, 2)       # AGREED: floor + 1, floor + 2
UP_WIN_Y = (UPPER + 1, UPPER + 2)          # AGREED: y 7..8, lintel y 9
UP_WIN_FB = (7, 8)          # ESTIMATE: front and back upper windows, x 7..8 (walkway / stairwell)
UP_WIN_SIDE = [(4, 6), (10, 11)]  # ESTIMATE: per side wall, 3-wide by the hole, 2-wide over the back room

# ---------------------------------------------------------------- inside
STAIR_Z = IN_Z1             # ESTIMATE: straight 1-wide stair along the back wall, z 12 ...
STAIR_X0 = 4                # ... first tread x 4, 6 rises climbing east (+x), top tread x 9 ...
STAIR_RISES = K.STOREY      # ... 6 rises from y 0 to y 6, arriving upstairs at x 10, z 12
STAIR_CORE = 'dripstone_block'   # ESTIMATE: solid core under the treads (dripstone lining)
WELL_GAP = 1                # USER: at least 1 solid cell between the stairwell and any hole / lava
LANTERNS_GROUND = [(7, 3, 5), (7, 3, 10)]  # hanging under the slab: central aisle, back room
LANTERNS_UPPER = [(7, 9, 5), (7, 9, 10)]  # hanging under the roof deck: walkway, back room
VENT = ((7, 8), 11)         # ESTIMATE: heat vent 2 x 1 at x 7..8, z 11 (back)
VENT_TOP = 18               # ESTIMATE: stack body to y 18, slab cap y 19

# upper storey: stone-brick-wall railings on y 6 (USER) on every cell round each viewing
# hole; the outer hole corners are dripstone posts
HOLE_BACK = ROW_Z[1] + 1    # railing across the holes' back ends, z 8
CORNER_POSTS = [(IN_X0, IN_Z0), (IN_X1, IN_Z0), (IN_X0, HOLE_BACK), (IN_X1, HOLE_BACK)]
CORNER_STALAG_H = 2         # ESTIMATE: 2-high stalagmite on each corner post
# back-room dripstone dressing (ESTIMATE): benches along the side walls, corner stalagmites
BENCH_GROUND = [(IN_X0, z) for z in (9, 10)] + [(IN_X1, z) for z in (9, 10)]
BENCH_UPPER = [(IN_X0, z) for z in (10, 11)] + [(IN_X1, z) for z in (10, 11)]
STALAG_GROUND = [((IN_X1, IN_Z1), 2), ((IN_X1, IN_Z1 - 1), 1)]   # free back-east corner
STALAG_UPPER = [((IN_X0, IN_Z1), 2), ((IN_X1, IN_Z1), 2)]        # free back corners upstairs
STALAG_YARD = [((0, 0), 2), ((1, 0), 1), ((0, 1), 1),
               ((15, 0), 1), ((14, 0), 2), ((15, 1), 1), ((14, 1), 1),
               ((0, 15), 2), ((0, 14), 1), ((1, 15), 1),
               ((15, 15), 1), ((14, 15), 2), ((15, 14), 2)]
LANTERN_POSTS = [(6, 1), (9, 1), (1, 7), (14, 7)]   # stone-brick-wall posts, 2 high
PATH_X = DOOR_X             # cobblestone path from the plot edge to the door

# ---------------------------------------------------------------- portal room (optional overlay)
# lava_house(..., portal_room=True) fits a Nether portal room into the back half of the ground
# floor (z 9..12), over the lava house's dressing. The lava supply (z 3..8) is not touched.
# Sources: USER = stated by the user; BRIEF = the design brief for this build (modular-castle
# WORKSHOP_VAULTS.md portal room); ESTIMATE = my layout choice, to be corrected.
PORTAL_X = (6, 9)           # BRIEF: portal 4 wide (frame x 6..9, inner 2 wide x 7..8), centred on the
                            #   central aisle x 6..9 (door x 7..8); ESTIMATE for the exact x
PORTAL_Z = 10               # ESTIMATE: frame plane z 10; approach z 9 in front, back exit z 11
PORTAL_FRAME_H = 5          # BRIEF: 4 x 5 obsidian frame (inner 2 x 3)
PORTAL_BOTTOM = -1          # BRIEF: bottom frame row sunk into the ground slab (y -1), frame y -1..3
THRESHOLD_Y = -1            # BRIEF: blackstone thresholds are the floor's top row, z 9 and z 11
THRESHOLD = 'polished_blackstone_bricks'    # BRIEF (old design); ESTIMATE colour
DROP_BARREL = (6, 11)       # ESTIMATE: drop-off barrel at the back exit (x 6, z 11, y 0) ...
DROP_HOPPER_Y = -1          # ... on a hopper sunk in the slab's top row (as the old design) ...
DROP_CHEST = (5, 11)        # ESTIMATE: ... pointing -x into a collection chest sunk beside it
                            #   (y -1, nothing above it); in the whole castle this hopper would run on
                            #   into the storage vault's line instead (WORKSHOP_VAULTS.md)
SMITH_WALL = [(12, 9, 'smithing_table'), (12, 10, 'crafting_table'), (12, 11, 'barrel')]
                            # ESTIMATE: smithing + crafting wall on the east wall x 12, z 9..11
                            #   (replaces the east dripstone bench and the 1-high stalagmite at z 11)
SMITH_BARREL_UP = (12, 11)  # ESTIMATE: second barrel stacked on the z 11 barrel (y 1)
ARMOUR_STAND = (11, 12)     # ESTIMATE: armour stand in the back-east corner (x 11, z 12), faces -z
BENCH_PORTAL = [(IN_X0, 9), (IN_X0, 10)]    # ESTIMATE: the west bench x 3, z 9..10 becomes a
                            #   polished blackstone bench (stairs, back to the west wall)
LANTERN_MOVED = ((7, 3, 10), (7, 3, 9))     # ESTIMATE: the back-room hanging lantern at z 10 would
                            #   hang inside the frame's top row (y 3), so it moves to z 9, the approach
WIN_PORTAL_Z = 10           # the ground windows at z 10 (both side walls) get a blackstone surround
                            #   and a crying obsidian keystone (BRIEF: only if it fits: it does at
                            #   this height, y 1..2 + sill y 0 + lintel y 3; the old 7-high gable
                            #   window does not fit under the upper slab band, y 4..5)

FLAMMABLE = ('planks', 'log', 'wool', 'hay', 'fence', 'leaves', 'barrel', 'banner',
             'oak', 'spruce', 'wheat', 'sunflower', 'campfire')
FIRE_RANGE = 3              # no flammable block within this many blocks of lava

# ---------------------------------------------------------------- render
G = 0                       # scene placement only: walking level
CX0, CZ0 = 0, 0             # scene placement only: cell origin
OUT = 'out/lava_house'
STYLE = Style(label_size=22)
PLAN_SCALE = 90             # px per block on both plans
SECTION_SCALE = 72          # px per block on the sections (more than one label per row)
CUT_PITCH = 26              # cutaway camera pitch (degrees)
CUT_SCALE = 56              # px per block on the cutaway (the stack is small)


# ================================================================ builder
def lava_house(w, cx0, cz0, g, p, portal_room=False):
    """Lava house on the cell at (cx0, cz0), ground floor walking at g,
    colourway p (kit.PALETTES). portal_room=True also fits the Nether portal
    room into the back half of the ground floor (portal_fit). Returns an info
    dict of key points."""
    a, b = p['a'], p['b']

    def P(x, y, z):
        return (cx0 + x, g + y, cz0 + z)

    def put(x, y, z, name, **kw):
        w.put(*P(x, y, z), name, **kw)

    def fill(x0, y0, z0, x1, y1, z1, name, **kw):
        w.fill(*P(x0, y0, z0), *P(x1, y1, z1), name, **kw)

    # ---- yard ring and ground
    fill(0, -3, 0, CELL - 1, -3, CELL - 1, 'dirt')
    fill(0, -2, 0, CELL - 1, -2, CELL - 1, 'dirt')
    fill(0, -1, 0, CELL - 1, -1, CELL - 1, 'gravel')
    for z in range(0, BLD_Z0):
        for x in PATH_X:
            put(x, -1, z, K.BASE)
    # ---- shell: walls y 0..11, cobble footing, 2-thick slabs
    w.hollow(*P(BLD_X0, 0, BLD_Z0), *P(BLD_X1, WALL_TOP, BLD_Z1), K.BODY)
    w.clear(*P(IN_X0, 0, IN_Z0), *P(IN_X1, WALL_TOP, IN_Z1))
    for x, z in K.perimeter(BLD_X0, BLD_X1, BLD_Z0, BLD_Z1):
        fill(x, -2, z, x, -1, z, K.BASE)
    fill(IN_X0, -2, IN_Z0, IN_X1, -2, IN_Z1, K.BASE)               # ground slab
    fill(IN_X0, -1, IN_Z0, IN_X1, -1, IN_Z1, K.BODY)
    fill(IN_X0, UPPER - 2, IN_Z0, IN_X1, UPPER - 2, IN_Z1, K.BODY)  # upper slab, lower row
    fill(IN_X0, UPPER - 1, IN_Z0, IN_X1, UPPER - 1, IN_Z1, 'dripstone_block')  # floor finish
    for y in ROOF_DECK:
        fill(IN_X0, y, IN_Z0, IN_X1, y, IN_Z1, K.BODY)
    # ---- accents (style "lava house") and base course
    K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g, K.BASE)
    for y in (UPPER - 2, UPPER - 1):                   # A: 2-row band at the upper slab
        K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g + y, a['full'])
    K.band(w, cx0 + BLD_X0, cx0 + BLD_X1, cz0 + BLD_Z0, cz0 + BLD_Z1, g + WALL_TOP,
           b['full'])                                  # B: eaves course
    # ---- lava columns: cauldron, ONE pointed dripstone, root block, source
    columns = []
    for rx0, rx1 in ROWS:
        for x in range(rx0, rx1 + 1):
            for z in range(ROW_Z[0], ROW_Z[1] + 1):
                put(x, CAULDRON_Y, z, 'lava_cauldron' if (x, z) in FILLED else 'cauldron')
                put(x, DRIP_Y, z, 'pointed_dripstone', direction='down')
                put(x, ROOT_Y, z, 'dripstone_block')
                put(x, LAVA_Y, z, 'lava')
                for y in HOLE_Y:                       # viewing hole through the upper slab
                    w.remove(*P(x, y, z))
                columns.append((x, z))
    # ---- curb: 1-block ring round each lava strip at y 3 (front end: the wall, z 2)
    curb = []
    for rx0, rx1 in ROWS:
        for x in range(rx0 - 1, rx1 + 2):
            for z in range(ROW_Z[0], CURB_Z + 1):
                if rx0 <= x <= rx1 and z <= ROW_Z[1]:
                    continue
                put(x, LAVA_Y, z, CURB)
                curb.append((x, z))
    # ---- stair along the back wall: 1 wide at z 12, 6 rises climbing east
    stair = []
    for k in range(STAIR_RISES):
        x = STAIR_X0 + k
        if k:
            fill(x, 0, STAIR_Z, x, k - 1, STAIR_Z, STAIR_CORE)
        put(x, k, STAIR_Z, K.TRIM_STAIRS, facing='+x')
        stair.append((x, k, STAIR_Z))
        for y in (k + 1, k + 2):                       # headroom: 2 clear over each tread
            if y in (UPPER - 2, UPPER - 1) and w.get(*P(x, y, STAIR_Z)) is not None:
                w.remove(*P(x, y, STAIR_Z))
    for k in range(STAIR_RISES):                       # 2-thick or open, never a shelf
        x = STAIR_X0 + k
        have = [y for y in (UPPER - 2, UPPER - 1) if w.get(*P(x, y, STAIR_Z)) is not None]
        if len(have) == 1 and w.get(*P(x, have[0], STAIR_Z)).name != K.TRIM_STAIRS:
            w.remove(*P(x, have[0], STAIR_Z))
    hole = [(STAIR_X0 + k, STAIR_Z) for k in range(STAIR_RISES)
            if w.get(*P(STAIR_X0 + k, UPPER - 1, STAIR_Z)) is None]
    # ---- upper-storey railings (stone-brick wall, y 6) and dripstone corner posts
    rails = set()
    for x in (AISLE_C[0], AISLE_C[1], IN_X0, IN_X1):   # inner sides + outer strips
        for z in range(ROW_Z[0], HOLE_BACK + 1):
            rails.add((x, z))
    for x in list(range(IN_X0, AISLE_C[0] + 1)) + list(range(AISLE_C[1], IN_X1 + 1)):
        rails.add((x, HOLE_BACK))                      # back ends of the holes, z 8
    top = stair[-1][:1] + stair[-1][2:]
    for hx, hz in hole:                                # stairwell: rail every floor cell beside it
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (hx + dx, hz + dz)
            if (c not in hole and c != top and IN_X0 <= c[0] <= IN_X1 and IN_Z0 <= c[1] <= IN_Z1
                    and w.get(*P(c[0], UPPER - 1, c[1])) is not None):
                rails.add(c)
    rails -= set(CORNER_POSTS)
    for x, z in rails:
        put(x, UPPER, z, K.TRIM_WALL)
    for x, z in CORNER_POSTS:
        put(x, UPPER, z, 'dripstone_block')
        for k in range(CORNER_STALAG_H):
            put(x, UPPER + 1 + k, z, 'pointed_dripstone', direction='up')
    # ---- back-room dripstone dressing: side benches, corner stalagmites
    for floor, bench, stal in ((0, BENCH_GROUND, STALAG_GROUND),
                               (UPPER, BENCH_UPPER, STALAG_UPPER)):
        for x, z in bench:
            put(x, floor, z, 'dripstone_block')
        for (x, z), h in stal:
            for k in range(h):
                put(x, floor + k, z, 'pointed_dripstone', direction='up')
    lanterns = [LANTERN_MOVED[1] if (portal_room and q == LANTERN_MOVED[0]) else q
                for q in LANTERNS_GROUND] + LANTERNS_UPPER
    for x, y, z in lanterns:
        put(x, y, z, 'lantern', hanging=True)
    # ---- front door: iron door, iron-bar transom, chiseled lintel, B jambs
    zf = BLD_Z0
    for y in range(0, DOOR_H):
        put(DOOR_X[0] - 1, y, zf, b['full'])
        put(DOOR_X[1] + 1, y, zf, b['full'])
    for x in DOOR_X:
        w.remove(*P(x, 0, zf)); w.remove(*P(x, 1, zf))
        put(x, DOOR_H - 1, zf, K.BARS)
        put(x, DOOR_LINTEL, zf, K.FEATURE)
    w.door(*P(DOOR_X[0], 0, zf), 'iron_door', facing='-z', hinge='left')
    w.door(*P(DOOR_X[1], 0, zf), 'iron_door', facing='-z', hinge='right')
    # ---- windows: iron bars everywhere (lava glow shows through)
    for xs in (BLD_X0, BLD_X1):
        for z in GROUND_WIN_Z:
            for y in GROUND_WIN_Y:
                put(xs, y, z, K.BARS, axis='z')
        for wz0, wz1 in UP_WIN_SIDE:
            for z in range(wz0, wz1 + 1):
                for y in UP_WIN_Y:
                    put(xs, y, z, K.BARS, axis='z')
                put(xs, UP_WIN_Y[1] + 1, z, K.FEATURE)
            for y in UP_WIN_Y:                           # A: jambs
                put(xs, y, wz0 - 1, a['full'])
                put(xs, y, wz1 + 1, a['full'])
    for zs in (BLD_Z0, BLD_Z1):
        for x in range(UP_WIN_FB[0], UP_WIN_FB[1] + 1):
            for y in UP_WIN_Y:
                put(x, y, zs, K.BARS)
            put(x, UP_WIN_Y[1] + 1, zs, K.FEATURE)
        for y in UP_WIN_Y:
            put(UP_WIN_FB[0] - 1, y, zs, a['full'])
            put(UP_WIN_FB[1] + 1, y, zs, a['full'])
    # ---- hipped slate roof and the heat vent at the back
    S_roof_top = _hipped(w, P, BLD_X0, BLD_X1, BLD_Z0, BLD_Z1, ROOF_Y, ROOF_OVERHANG)
    (vx0, vx1), vz = VENT
    for x in (vx0, vx1):
        for y in ROOF_DECK:
            w.remove(*P(x, y, vz))
        put(x, ROOF_DECK[0], vz, K.BARS)                 # ceiling grate over the vent
        fill(x, ROOF_DECK[1], vz, x, VENT_TOP - 1, vz, K.BODY)
        w.remove(*P(x, ROOF_DECK[1], vz))
        put(x, VENT_TOP + 1, vz, K.TRIM_SLAB)
    # ---- yard: stalagmite clusters on dripstone patches, lantern posts
    for (x, z), h in STALAG_YARD:
        put(x, -1, z, 'dripstone_block')
        for k in range(h):
            put(x, k, z, 'pointed_dripstone', direction='up')
    for x, z in LANTERN_POSTS:
        fill(x, 0, z, x, 1, z, K.TRIM_WALL)
        put(x, 2, z, 'lantern')
    portal = portal_fit(w, P) if portal_room else None
    K.weather(w)
    return dict(P=P, portal=portal, columns=columns, curb=sorted(curb), rails=sorted(rails), hole=sorted(hole),
                roof_top=S_roof_top, stair=stair)


def portal_fit(w, P):
    """The Nether portal room in the back half of the ground floor: a 4 x 5
    obsidian frame (inner 2 x 3 portal) across the central aisle at z 10 with
    its bottom row sunk into the slab, blackstone thresholds at the approach
    (z 9) and the back exit (z 11), a drop-off barrel on a hopper at the exit, a
    smithing + crafting + barrel wall on the east wall, a polished blackstone
    bench on the west wall, an armour stand, and a blackstone surround with
    crying obsidian keystones on the two z 10 side windows. Nothing at z <= 8
    is touched. Returns the key points (design frame via P)."""
    x0, x1 = PORTAL_X
    z = PORTAL_Z
    top = PORTAL_BOTTOM + PORTAL_FRAME_H - 1
    for x in range(x0, x1 + 1):                          # frame + portal, plane along x
        for y in range(PORTAL_BOTTOM, top + 1):
            edge = x in (x0, x1) or y in (PORTAL_BOTTOM, top)
            w.put(*P(x, y, z), 'obsidian' if edge else 'nether_portal', axis='x')
    for x in range(x0, x1 + 1):                          # thresholds (floor top row)
        for tz in (z - 1, z + 1):
            w.put(*P(x, THRESHOLD_Y, tz), THRESHOLD)
    bx, bz = DROP_BARREL
    w.put(*P(bx, 0, bz), 'barrel')                       # drop-off barrel on a sunk hopper
    w.put(*P(bx, DROP_HOPPER_Y, bz), 'hopper', facing='-x')
    cx, cz = DROP_CHEST
    w.put(*P(cx, DROP_HOPPER_Y, cz), 'chest', facing='+z')
    for x, tz, name in SMITH_WALL:                       # smithing + crafting wall (east)
        w.put(*P(x, 0, tz), name)
    w.put(*P(SMITH_BARREL_UP[0], 1, SMITH_BARREL_UP[1]), 'barrel')
    w.put(*P(ARMOUR_STAND[0], 0, ARMOUR_STAND[1]), 'armor_stand', facing='-z')
    for x, tz in BENCH_PORTAL:                           # blackstone bench (west)
        w.put(*P(x, 0, tz), 'polished_blackstone_stairs', facing='-x')
    for xs in (BLD_X0, BLD_X1):                          # window surround + keystone
        for y in range(0, 4):
            for dz in (-1, 1):
                if y in GROUND_WIN_Y or y in (0, 3):
                    w.put(*P(xs, y, WIN_PORTAL_Z + dz), THRESHOLD)
        w.put(*P(xs, 0, WIN_PORTAL_Z), THRESHOLD)
        w.put(*P(xs, 3, WIN_PORTAL_Z), 'crying_obsidian')
    return dict(frame=(x0, PORTAL_BOTTOM, z, x1, top), portal=((x0 + 1, 0, z), (x1 - 1, 2, z)),
                barrel=(bx, 0, bz), hopper=(bx, DROP_HOPPER_Y, bz), chest=(cx, DROP_HOPPER_Y, cz),
                smith=SMITH_WALL, stand=ARMOUR_STAND, bench=BENCH_PORTAL)


def _hipped(w, P, x0, x1, z0, z1, y, over):
    """Hipped (here square: pyramid) slate roof, as the gatehouse's."""
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    yy = y
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    w.put(*P(x, yy, z), K.SLATE)
            break
        for x in range(x0, x1 + 1):
            w.put(*P(x, yy, z0), K.ROOF, facing='+z')
            w.put(*P(x, yy, z1), K.ROOF, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(*P(x0, yy, z), K.ROOF, facing='+x')
            w.put(*P(x1, yy, z), K.ROOF, facing='-x')
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        yy += 1
    return yy


# ================================================================ checks
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def check(w, info):
    """Mechanics, access and fire-safety checks; returns report lines."""
    P = info['P']
    out = []

    def name(x, y, z):
        bl = w.get(*P(x, y, z))
        return bl.name if bl else None

    # 1. column stack: cauldron, ONE hanging dripstone right on it, root block, lava source
    bad = []
    for x, z in info['columns']:
        drips = [y for y in range(CAULDRON_Y + 1, LAVA_Y) if name(x, y, z) == 'pointed_dripstone']
        ok = (name(x, LAVA_Y, z) == 'lava' and LAVA_Y == ROOT_Y + 1 and
              name(x, ROOT_Y, z) == 'dripstone_block' and drips == [DRIP_Y] and
              DRIP_Y == ROOT_Y - 1 and
              name(x, CAULDRON_Y, z) in ('cauldron', 'lava_cauldron') and
              1 <= DRIP_Y - CAULDRON_Y <= DRIP_REACH)
        if not ok:
            bad.append((x, z))
    out.append(f'columns: {len(info["columns"])}, bad {bad}; cauldron y {CAULDRON_Y} / dripstone '
               f'y {DRIP_Y} / root y {ROOT_Y} / lava y {LAVA_Y}; tip -> cauldron '
               f'{DRIP_Y - CAULDRON_Y} block(s) (limit {DRIP_REACH})')
    # 2. every lava source closed on 5 sides (below + 4 sides: solid or lava); air above allowed
    leaks = []
    for x, z in info['columns']:
        below = w.get(*P(x, LAVA_Y - 1, z))
        sides = [name(x + dx, LAVA_Y, z + dz) for dx, dz in NB4]
        if below is None or below.name == 'lava' or any(n is None for n in sides):
            leaks.append((x, z))
    above = Counter(name(x, LAVA_Y + 1, z) or 'air' for x, z in info['columns'])
    out.append(f'lava sources with an open side or bottom: {len(leaks)} {leaks[:5]}; '
               f'above the lava: {dict(above)}; curb cells {len(info["curb"])} ({CURB})')
    # 3. every cauldron touches a ground-floor aisle cell; aisle cells all reachable from the door
    def walk0(x, z):
        return (IN_X0 <= x <= IN_X1 and IN_Z0 <= z <= IN_Z1 and name(x, 0, z) is None
                and name(x, 1, z) is None)
    seen, todo = set(), deque([(DOOR_X[0], IN_Z0)])
    while todo:
        c = todo.popleft()
        if c in seen or not walk0(*c):
            continue
        seen.add(c)
        todo.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
    lonely = [(x, z) for x, z in info['columns']
              if not any((x + dx, z + dz) in seen for dx, dz in NB4)]
    under = [(x, z) for x, z in info['curb']
             if any(name(x, y, z) is not None for y in range(0, LAVA_Y))]
    out.append(f'ground: {len(seen)} walkable cells reachable from the door; '
               f'cauldrons not touching a reachable aisle: {len(lonely)} {lonely}; '
               f'curb cells without clear y 0..{LAVA_Y - 1} under them: {under}')
    # 4. upper storey: walkable cells reachable from the stair top, none beside a viewing hole
    def walk6(x, z):
        return (IN_X0 <= x <= IN_X1 and IN_Z0 <= z <= IN_Z1 and name(x, UPPER, z) is None
                and name(x, UPPER + 1, z) is None and name(x, UPPER - 1, z) is not None)
    sx, sy, sz = info['stair'][-1]
    seen6, todo = set(), deque([(sx + 1, sz)])
    while todo:
        c = todo.popleft()
        if c in seen6 or not walk6(*c):
            continue
        seen6.add(c)
        todo.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
    cols = set(info['columns'])
    open_hole = [c for c in cols if any(name(c[0], y, c[1]) is not None
                                        for y in list(HOLE_Y) + [UPPER])]
    unrailed = [(x, z) for x, z in cols for dx, dz in NB4
                if (x + dx, z + dz) not in cols and name(x + dx, UPPER, z + dz) is None]
    hot = [c for c in seen6 if any((c[0] + dx, c[1] + dz) in cols for dx, dz in NB4)]
    out.append(f'upper: {len(seen6)} walkable cells reachable from the stair top; viewing-hole '
               f'cells not open y {HOLE_Y[0]}..{UPPER}: {open_hole}; hole edges without a '
               f'railing: {unrailed}; walkable cells beside a hole: {hot}')
    # 4b. stairwell: clear of the holes / lava, railed upstairs, stair foot reachable
    near = [h for h in info['hole'] if any(abs(h[0] - x) <= WELL_GAP and abs(h[1] - z) <= WELL_GAP
                                           for x, z in cols)]
    gap = min(max(abs(h[0] - x), abs(h[1] - z)) - 1 for h in info['hole'] for x, z in cols)
    stair_cells = {(x, z) for x, _, z in info['stair']}
    open_edge = [c for c in seen6 if c not in stair_cells and
                 any((c[0] + dx, c[1] + dz) in info['hole'] for dx, dz in NB4)]
    fx, _, fz = info['stair'][0]
    out.append(f'stairwell {info["hole"]}: solid cells to the nearest hole / lava column {gap} '
               f'(need >= {WELL_GAP}), too close {near}; walkable cells beside the opening '
               f'without a railing {open_edge}; stair foot ({fx - 1}, {fz}) reachable: '
               f'{(fx - 1, fz) in seen}')
    # 5. fire
    lava = [p for p, bl in w.items() if bl.name in ('lava', 'lava_cauldron')]
    flam = []
    for p, bl in w.items():
        if any(f in bl.name for f in FLAMMABLE):
            if any(max(abs(p[i] - q[i]) for i in range(3)) <= FIRE_RANGE for q in lava):
                flam.append((p, bl.name))
    out.append(f'flammable within {FIRE_RANGE} of lava: {len(flam)} {flam[:5]}')
    anyflam = sorted({bl.name for _, bl in w.items() if any(f in bl.name for f in FLAMMABLE)})
    out.append(f'flammable blocks anywhere: {anyflam or "none"}')
    info['walk_ground'], info['walk_upper'] = seen, seen6
    return out


def counts(w):
    c = Counter()
    for (x, y, z), bl in w.items():
        if bl.name.endswith('_door') and bl.get('half') == 'upper':
            continue
        c[bl.name] += 1
    return c


# ================================================================ views
def build():
    w = World()
    info = lava_house(w, CX0, CZ0, G, K.PALETTES['light'])
    return w, info


def view_iso(w, info):
    P = info['P']
    labels = [
        L('Iron door, iron-bar transom, chiseled lintel', P(8, 1.2, BLD_Z0), 'right'),
        L('Door jambs (deepslate bricks)', P(9.5, 2.5, BLD_Z0), 'right'),
        L('Lanterns on stone-brick-wall posts', P(9.5, 2.3, 1.5), 'right'),
        L('Diorite band at the upper slab, y 4..5', P(BLD_X0, 4.5, 8.5), 'left'),
        L('Upper window by the viewing hole: iron bars, diorite jambs', P(BLD_X0, 7.8, 5.5), 'left'),
        L('Upper window over the free back room', P(BLD_X0, 7.8, 10.5), 'left'),
        L('Ground windows: iron bars', P(BLD_X0, 1.5, 5.5), 'left'),
        L('Deepslate-brick eaves course, y 11', P(11.5, 11.5, BLD_Z0), 'right'),
        L('Hipped deepslate-tile roof', P(10.5, 14.5, 4), 'right'),
        L('Heat vent stack over a ceiling grate', P(8, VENT_TOP - 1, VENT[1]), 'right'),
        L('Yard stalagmites on dripstone', P(0.5, 1.2, 0.5), 'left'),
        L('Cobblestone base course', P(BLD_X0, 0.5, 12.5), 'left'),
        L('Gravel yard: nothing flammable', P(14.5, 0, 3.5), 'right'),
    ]
    render(w, iso('front-left'), f'{OUT}_iso.png', labels=labels, style=STYLE,
           title='Lava house (castle lava supply): exterior, 16 x 16 cell, colourway light',
           note='Building 12 x 12 in a 2-row yard ring; 2 storeys of the 6-row standard. '
                'No wood or other flammable block anywhere on the plot.')


def view_cut(w, info):
    P = info['P']
    clip = {'x': (ROWS[0][0], None), 'z': (None, BLD_Z1 - 1), 'y': (None, UPPER + 3)}
    x0 = ROWS[0][0]
    labels = [
        L('Viewing hole over the west strip (slab y 4..5 open)', P(x0 + 1, 4, 6.5), 'right'),
        L('Lava source, west strip 2 x 5 (y 3)', P(x0, 3.5, 3.5), 'right'),
        L('Dripstone block, the root (y 2)', P(x0, 2.5, 4.5), 'right'),
        L('ONE pointed dripstone per column (y 1)', P(x0 + .5, 1.5, 5.5), 'right'),
        L('Cauldron (y 0), right under the tip', P(x0, 0.4, 4.5), 'right'),
        L('Cut through the west row at x 4 (5 long, z 3..7)', P(x0, 0.3, 7.5), 'right'),
        L('Railing round the hole, x 6 (stone-brick wall, y 6)', P(6.5, 6.8, 4.5), 'right'),
        L('Curb, polished deepslate (y 3), closes the strip at z 8', P(5.5, 3.5, CURB_Z + 1),
          'right'),
        L('Railing across the hole ends, z 8', P(10.5, 6.8, 8.5), 'left'),
        L('Stalagmites in the free back corners', P(12.5, 0.8, 12.5), 'left'),
        L('Corner post: dripstone + stalagmites', P(12.5, 6.5, 8.5), 'left'),
        L('Free room upstairs (z 9..12): storage / other use', P(10, 6, 10), 'left'),
        L('Stairwell, railed (x 6..8, z 12)', P(7.5, 6.8, 11.5), 'left'),
        L('Stair along the back wall: 6 rises, x 4..9, on a dripstone core',
          P(6, 2.5, BLD_Z1), 'left'),
        L('Free room, ground floor (z 8..12): chests, bucket racks', P(5, 0, 9.5), 'right'),
    ]
    render(w, iso('back-left', pitch=CUT_PITCH), f'{OUT}_cut.png', clip=clip, labels=labels,
           style=STYLE, scale=CUT_SCALE,
           title='Lava house: cutaway from the back-left (west wall, west aisle, back wall '
                 'and roof removed)',
           note='Per column: lava source y 3 / dripstone block y 2 / ONE pointed dripstone y 1 / '
                'cauldron y 0; open viewing hole y 4..5 above.  20 columns (2 x 5 per row) in two '
                'rows, x 4..5 and x 10..11, z 3..7, each strip in a polished-deepslate curb; back '
                'half z 8..12 free.')


def view_section(w, info):
    P = info['P']
    zc = 5                   # through the middle of both rows
    x = ROWS[1][0]
    labels = [
        L('Roof deck, y 10..11', P(5.5, 10.5, zc), 'left'),
        L('Railing on the outer strip (x 3)', P(IN_X0 + .5, 6.7, zc), 'left'),
        L('Railing round the hole (x 6)', P(AISLE_C[0] + .5, 6.4, zc), 'left'),
        L('Viewing hole, 2 wide, slab y 4..5 open (slab beyond: z 8)', P(ROWS[0][0] + 1, 5, zc), 'left'),
        L('Upper floor x 7..8 between the holes', P(7.5, 5.9, zc), 'left'),
        L('Curb, polished deepslate (x 3 / x 6, y 3)', P(AISLE_C[0] + .5, 3.5, zc), 'left'),
        L('West aisle x 3: 3 clear rows under the curb', P(IN_X0 + .5, 1.5, zc), 'left'),
        L('Stair along the back wall (z 12, behind)', P(6.5, 2.5, IN_Z1), 'left'),
        L('Central aisle x 6..9', P(7, 0.2, zc), 'left'),
        L('Ground slab, y -2..-1', P(4.5, -1, zc), 'left'),
        L('Diorite band y 4..5', P(BLD_X1 + .5, 4.2, zc), 'right'),
        L('Viewing hole over the east strip', P(x + 1, 5, zc), 'right'),
        L('Lava source (y 3)', P(x + .5, 3.7, zc), 'right'),
        L('Dripstone block, the root (y 2)', P(x + .5, 2.5, zc), 'right'),
        L('Pointed dripstone, one, hanging (y 1)', P(x + .5, 1.5, zc), 'right'),
        L('Cauldron (y 0), right under the tip', P(x + .5, 0.5, zc), 'right'),
        L('Curb (x 12, y 3)', P(IN_X1 + .5, 3.2, zc), 'right'),
        L('East aisle x 12, 3 clear rows under the curb', P(IN_X1 + .5, 1.9, zc), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}_section.png', clip={'z': (zc, None)}, ruler=True,
           grid=True, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Lava house: cross-section at z = {zc} through both cauldron rows, looking back')


def view_long(w, info):
    P = info['P']
    xc = ROWS[1][0]
    labels = [
        L('Front wall, z 2: closes the strip at the front', P(xc, 3.8, BLD_Z0 + .5), 'left'),
        L('Viewing hole, 5 long, slab y 4..5 open (slab beyond: x 9)', P(xc, 5, 4.5), 'left'),
        L('Lava strip, 5 sources in a row (y 3)', P(xc, 3.3, 3.5), 'left'),
        L('Dripstone root blocks (y 2)', P(xc, 2.5, 4.5), 'left'),
        L('Pointed dripstone, one per column (y 1)', P(xc, 1.5, 5.5), 'left'),
        L('Cauldrons, 5 in the row (y 0)', P(xc, 0.5, 6.5), 'left'),
        L('Railing at the hole end (z 8)', P(xc, 6.6, 8.5), 'right'),
        L('Curb at the strip end, polished deepslate (z 8, y 3)', P(xc, 3.5, 8.5), 'right'),
        L('Free room upstairs, z 9..12 (open floor on the slab)', P(xc, 5.5, 10.5), 'right'),
        L('Free room, ground floor, z 8..12 (open floor)', P(xc, 0.5, 9.5), 'right'),
        L('Stair along the back wall, seen end-on (top tread x 9, y 5)',
          P(9, 2.3, 12.5), 'right'),
        L('Back wall, z 13', P(xc, 8.5, BLD_Z1 + .5), 'right'),
    ]
    render(w, ortho('right'), f'{OUT}_long.png', clip={'x': (None, xc)}, ruler=True,
           grid=True, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Lava house: long section at x = {xc} along the east row, looking west '
                 '(front at the left)')


GROUND_LABELS = [   # (text, (x, y, z), side)
    ('Iron door (front, x 7..8)', (7.5, 1, 2.5), 'right'),
    ('West row: 2 x 5 cauldrons, dripstone tips on top', (4.5, 1.5, 5.5), 'left'),
    ('East row: 2 x 5 cauldrons, dripstone tips on top', (11.5, 1.5, 5.5), 'right'),
    ('West aisle x 3', (3.5, 0, 4.5), 'left'),
    ('East aisle x 12', (12.5, 0, 4.5), 'right'),
    ('Central aisle x 6..9', (6.5, 0, 6.5), 'left'),
    ('Free room z 8..12: chests, bucket racks (left empty)', (8.5, 0, 10.5), 'right'),
    ('Stair up: 6 rises along the back wall, treads x 4..9', (6.5, 1, 12.5), 'right'),
    ('Stair foot (x 3, z 12)', (3.5, 0, 12.5), 'left'),
    ('Dripstone bench', (3.5, 1, 9.5), 'left'),
    ('Dripstone bench', (12.5, 1, 9.5), 'right'),
    ('Stalagmites in the free corner', (12.5, 0.8, 11.5), 'right'),
    ('Ground window, iron bars', (2.5, 2, 10.5), 'left'),
    ('Cobblestone path', (7.5, 0, 0.5), 'right'),
    ('Lantern post', (6.5, 2, 1.5), 'left'),
    ('Yard stalagmites', (0.5, 1, 0.5), 'left'),
    ('Gravel yard ring, 2 wide', (14.5, 0, 14.5), 'right'),
]
UPPER_LABELS = [
    ('West viewing hole 2 x 5: lava visible below (y 3)', (4.5, 4, 5.5), 'left'),
    ('East viewing hole 2 x 5: lava visible below (y 3)', (11.5, 4, 5.5), 'right'),
    ('Railing round the hole, inner side (x 6 / x 9)', (6.5, 7, 6.5), 'left'),
    ('Railing on the outer strip (x 3 / x 12)', (3.5, 7, 4.5), 'left'),
    ('Railing across the hole ends (z 8)', (10.5, 7, 8.5), 'right'),
    ('Free floor x 7..8 between the holes', (7.5, 6, 4.5), 'right'),
    ('Corner post: dripstone + stalagmite', (12.5, 8, 3.5), 'right'),
    ('Free room z 9..12: storage / other use (left empty)', (8.5, 6, 9.5), 'right'),
    ('Stairwell x 6..8 (treads below), railed at z 11', (7.5, 7, 11.5), 'left'),
    ('Stair top (x 9): arrive at x 10, z 12', (9.5, 6, 12.5), 'right'),
    ('Dripstone bench', (3.5, 7, 10.5), 'left'),
    ('Dripstone bench', (12.5, 7, 10.5), 'right'),
    ('Stalagmites in the back corners', (3.5, 8, 12.5), 'left'),
    ('Upper window, iron bars', (7.5, 8, 2.5), 'right'),
    ('Dripstone floor', (5.5, 6, 9.5), 'left'),
]


def plans(w, info):
    P = info['P']
    paths = []
    for name, F, cut, crop, labs, cap in (
            ('ground', 0, 1, (0, CELL - 1), GROUND_LABELS,
             'Ground floor: cauldron hall (walks at g)'),
            ('upper', UPPER, 2, (BLD_X0, BLD_X1), UPPER_LABELS,
             'Upper storey: gallery with railed viewing holes (walks at g + 6)')):
        lo, hi = crop
        clip = {'x': (CX0 + lo, CX0 + hi), 'z': (CZ0 + lo, CZ0 + hi),
                'y': (G - 2 if F else G + F - 2, G + F + cut)}   # upper: treads show in the opening
        labels = [L(t, P(*pt), s) for t, pt, s in labs]
        p = f'{OUT}_plan_{name}.png'
        render(w, ortho('top'), p, clip=clip, ruler=True, grid=True, labels=labels,
               style=STYLE, scale=PLAN_SCALE,
               title=f'Plan: {cap}, cut at floor +{cut}; front at the bottom')
        paths.append((p, cap))
    return paths


def sheet(paths, panel_h=1500, gap=30):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    f = panel_h / max(im.height for im in ims)
    ims = [im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS) for im in ims]
    W = sum(im.width for im in ims) + gap * (len(ims) + 1)
    H = max(im.height for im in ims) + 2 * gap + 70
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Lava house: floor plans (1 square = 1 block, front at the bottom)',
           font=font(40), fill=INK)
    x = gap
    for im in ims:
        out.paste(im, (x, gap + 70))
        x += im.width + gap
    p = f'{OUT}_plans.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def main():
    w, info = build()
    print('\n'.join(check(w, info)))
    print(f'stair treads {info["stair"]}; slab opening {info["hole"]}')
    c = counts(w)
    for k in sorted(c):
        print(f'  {k:32s} {c[k]}')
    view_iso(w, info)
    view_cut(w, info)
    view_section(w, info)
    view_long(w, info)
    sheet(plans(w, info))


if __name__ == '__main__':
    main()
