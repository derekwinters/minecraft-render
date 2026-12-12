"""Modular castle: outer curtain wall with towers, free-standing buildings
inside (rules sheet v3, connections_and_foundations.md).

    python -m blockrender scenes/modular-castle/outer_wall.py

Writes
    out/outer_wall_growth.png       stage (a) first 2x2 ward, stage (b) a second
                                    2x2 ward added to the right, same camera
    out/outer_wall_detail.png       one corner and run on a slope, field side,
                                    interval tower cut open
    out/outer_wall_detail_ward.png  the same corner and run from inside the ward
    out/outer_wall_detail_section.png  section through the interval tower (ruler)
    out/outer_wall_plan.png         plan of stage (b), cut at g + 1: cell grid,
                                    building zones, gaps

Buildings come from kit.py (catalogue modules). Every number of the rules
sheet is a constant below. All are ESTIMATE (proposal) unless marked USER.
g = a module's ground walking level (top of its 2-thick ground slab).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                              # noqa: E402
import castle_site as S                      # noqa: E402
from blockrender import World, render, iso, ortho, L   # noqa: E402

# ================================================================ rules sheet v3
# 1. grid
CELL = 16                   # USER: layout grid of 16 x 16 cells
SLAB = K.SLAB               # USER: floors 2 thick
STOREY = K.STOREY           # sheet: storey pitch 6 (2 slab + 4 clear)
WARD_1 = (2, 2)             # sheet: first ward 2 x 2 cells (32 x 32)
WARD_2 = (2, 2)             # sheet: second ward, 2 x 2 cells, added beside the first
# 2. curtain
CURTAIN_ROWS = (0, 2)       # sheet: local 0..2 of the wall cell's outer edge rows
CURTAIN_T = 3               # sheet: 3 thick (field parapet row, walk, yard rail row)
WALK_UP = STOREY            # sheet: walk at g + 6
WALK_W = 2                  # sheet: walk 2 wide (here: walk row + the row under the rail)
MERLON_EVERY = 2            # sheet: merlons at g + 7 on even x (even z on side runs)
# 3. towers
CORNER = 7                  # sheet: corner towers 7 x 7 ...
CORNER_LOCAL = (-4, 2)      # sheet: ... local -4..2 on both axes (projects 4)
INT_W, INT_D = 5, 6         # sheet: interval tower 5 wide x 6 deep ...
INT_ACROSS = (14, 18)       # sheet: ... local 14..15 of one cell + 0..2 of the next
INT_DEPTH = (-3, 2)         # sheet: ... depth local -3..2 (projects 3, inner face flush)
MAX_TOWER_GAP = 32          # sheet: max 32 between towers
TOWER_WALL_UP = 11          # sheet: tower walls to g + 11 ...
TOWER_DECK_UP = 12          # sheet: ... roof deck at g + 12 with merlons
DOOR_W, DOOR_H = 2, 3       # sheet: walk doors 2 wide x 3 high at g + 6
GROUND_DOOR_W = 2           # sheet: tower ground door 2 wide on the ward side, at g
# 4. gatehouse
GATE_PASSAGE = (6, 8)       # sheet: passage local 6..8 (3 wide, 4 high), centred on the cell
GATE_BODY_OUT = 1           # sheet: front face 1 row outside the wall's field face
GATE_TOWER_OUT = 3          # sheet: flanking towers project 3 outward
# 5. growth
INNER_GATE = (6, 8)         # sheet: inner gate 3 wide at local 6..8 of a segment
INNER_GATE_CELL = 1         # ESTIMATE: in the back cell's segment (visible from the camera)
INNER_GATE_H = 4            # ESTIMATE: as high as the main gate passage
# 6. free-standing buildings
GAP_BUILD = 4               # sheet: at least 4 between buildings ...
GAP_ROUTE = 6               # sheet: ... 6 or more along the main route from the gate
GAP_WALL = 3                # sheet: at least 3 from the wall's inner face
ZONE_INNER = (2, 13)        # sheet: building zone, inner sides local 2..13
ZONE_WALL_FROM = 6          # sheet: wall sides start at local 6
YARD_GAP = 2                # sheet: farms / pens 2 from buildings
DOOR_LANE = 3               # sheet: keep 3 clear in front of tower doors
YARD_WALL_H = 2             # sheet: farms and pens fenced / low-walled, 2 high
# 7. hill
SEG_STEP = STOREY           # sheet: neighbouring segments differ by 0 or 6
PLINTH_BATTER = 4           # sheet (section 8): plinth steps out 1 every 4 rows down

# ================================================================ scene numbers
G = 0                       # ESTIMATE: scene ground walking level (flat ground)
PAL_WALL = K.PALETTES['light']      # ESTIMATE: curtain + towers: diorite coping
PAL_GATE = K.PALETTES['light']
PAL_TALL = K.PALETTES['light']      # tall tower house, light ...
PAL_HALL = K.PALETTES['dark']       # ... great hall dark
PAL_SHORT = K.PALETTES['dark']      # short tower house: the other colourway to the tall one
STAGE_B_DX = 56             # ESTIMATE: stage (b) drawn this far right of stage (a)
MARGIN = 7                  # ESTIMATE: grass round each stage
GROUND_DEPTH = 3            # cosmetic: ground slab thickness
SPIRE_TOWER = 'BR2'         # ESTIMATE: one corner tower with a slate spire, for variety

# building positions (ward 1 cells x 0..31, z 0..31; ESTIMATE, checked against the gaps)
TALL_AT = (6, 10)           # tall tower house 8 x 10: x 6..13, z 10..19
HALL_AT = (18, 13)          # great hall turned end-on to the gate: x 18..25, z 13..25
HALL_BUTTRESSES = ()        # buttresses dropped: with them the hall is 10 wide and breaks
                            # the 3 gap to the wall or the 4 gap to the tower house
WELL_AT = (15, 9)           # ESTIMATE: 3 x 3 well by the path
PATH_Z = (7, 8)             # ESTIMATE: cross path, 2 wide
# ward 2 (x 32..63), relative to the ward's own corner
SHORT_AT = (18, 12)         # short tower house 8 x 8: x 50..57, z 12..19
FARM = (4, 14, 18, 24)      # farm plot x 36..46, z 18..24 (fence ring included)
PEN = (4, 13, 11, 15)       # animal pen x 36..45, z 11..15 (kerb ring included)
LEANTO = (2, 10, 26, 28)    # lean-to x 34..42, z 26..28 against the back curtain

GROWTH_CAMERA = dict(view='front-right', yaw=40, pitch=68)  # ESTIMATE: high, to see into the wards
GROWTH_SCALE = 12           # px per block, the same for both stages
PLAN_SCALE = 18             # px per block
# detail scene (corner + run on a slope)
D_G_A = 0                   # segment A (corner side) g
D_G_B = D_G_A - SEG_STEP    # segment B one storey lower (step inside the interval tower)
D_SIDE_RUN = 15             # ESTIMATE: side run shown to z = 15 (cut there)
D_FRONT_RUN = 31            # ESTIMATE: front run shown to x = 31 (cut there)
D_FIELD_TOP = 4             # ESTIMATE: field ground at the wall face is 4 below g_A at the corner ...
D_FIELD_DROP = 6            # ESTIMATE: ... and falls 6 more along the run
D_FIELD_SLOPE = 0.8         # ESTIMATE: field falls 0.8 per block away from the wall
D_WARD_Z = 20               # ESTIMATE: ward ground shown to z = 20
D_BASE_Y = -20              # cosmetic: bottom of the terrain block
D_FIELD_W = 8               # ESTIMATE: field shown 8 out from the wall faces
DETAIL_SCALE = 24           # px per block
SECTION_SCALE = 34
SECTION_Y0 = -12            # section shows rows from here up
SECTION_Z = 0               # section slice z 0..1: the parapet + walk rows, through the walk doors
DETAIL_CAMERA = dict(view='front-left', yaw=28, pitch=24)
DETAIL_WARD_CAMERA = dict(view='back-right', yaw=40, pitch=32)

BODY, BASE = K.BODY, K.BASE
OUT = 'out'
OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
DIRS = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


# ================================================================ pieces
def curtain(w, axis, a0, a1, c0, field, g, pal=PAL_WALL):
    """Straight curtain along `axis` from a0..a1 (inclusive), 3 rows across
    starting at c0. field = -1: the field face is row c0; +1: row c0 + 2.
    Solid to the walk (g + 6), cobble foot on the field face, parapet row at
    g + 6 with merlons at g + 7 every second block and accent coping, a
    stone-brick wall rail on the yard side."""
    f_row = c0 if field < 0 else c0 + CURTAIN_T - 1
    rail = c0 + CURTAIN_T - 1 if field < 0 else c0
    walk = g + WALK_UP

    def P(a, y, c):
        return (a, y, c) if axis == 'x' else (c, y, a)
    for a in range(a0, a1 + 1):
        for c in range(c0, c0 + CURTAIN_T):
            for y in range(g, walk):
                w.put(*P(a, y, c), BODY)
        w.put(*P(a, g, f_row), BASE)
        w.put(*P(a, walk, f_row), BODY)
        if a % MERLON_EVERY == 0:
            w.put(*P(a, walk + 1, f_row), BODY)
            w.put(*P(a, walk + 2, f_row), pal['a']['slab'])
        else:
            w.put(*P(a, walk + 1, f_row), pal['a']['slab'])
        w.put(*P(a, walk, rail), K.TRIM_WALL)


def tower(w, x0, x1, z0, z1, g, deck, pal=PAL_WALL, field=(), spire=False):
    """Wall tower: walls g .. deck - 1, 2-thick floors every storey (the deck
    slab included), cobble base course, parapet row at the deck with merlons
    and accent coping (or a slate spire). Slits in the `field` faces."""
    S.box(w, x0, x1, z0, z1, g, deck - 1, BODY, deck=False)
    for lvl in range(g + STOREY, deck + 1, STOREY):
        w.fill(x0 + 1, lvl - SLAB, z0 + 1, x1 - 1, lvl - 1, z1 - 1, BODY)
    K.band(w, x0, x1, z0, z1, g, BASE)
    if spire:
        S.spire(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, deck, K.ROOF, K.SLATE, steep=2)
        K.course(w, x0, x1, z0, z1, deck - 1, pal['b']['stairs'])
    else:
        for x, z in K.perimeter(x0, x1, z0, z1):
            w.put(x, deck, z, BODY)
            corner = x in (x0, x1) and z in (z0, z1)
            if corner or (x + z) % 2 == 0:
                w.put(x, deck + 1, z, BODY)
                w.put(x, deck + 2, z, pal['a']['slab'])
            else:
                w.put(x, deck + 1, z, pal['a']['slab'])
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
    for lvl in range(g, deck, STOREY):
        for f in field:
            if f in ('-z', '+z'):
                K.slit(w, xm, lvl + 2, z0 if f == '-z' else z1)
            else:
                K.slit(w, x0 if f == '-x' else x1, lvl + 2, zm)


def spiral(w, x0, x1, z0, z1, y0, y1, entry):
    """Stair round the inside of a tower (interior x0..x1, z0..z1) from
    walking level y0 up to y1. It starts next to the `entry` cell (left free
    as the landing) and cuts the floors above it for headroom."""
    loop = [(x, z0) for x in range(x0, x1 + 1)] + \
           [(x1, z) for z in range(z0 + 1, z1 + 1)] + \
           [(x, z1) for x in range(x1 - 1, x0 - 1, -1)] + \
           [(x0, z) for z in range(z1 - 1, z0, -1)]
    n = len(loop)
    s = loop.index(entry) + 1
    for k in range(y1 - y0):
        (cx, cz), (nx, nz) = loop[(s + k) % n], loop[(s + k + 1) % n]
        f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - cx, nz - cz)]
        y = y0 + k
        w.clear(cx, y + 1, cz, cx, y + 3, cz)
        w.put(cx, y, cz, K.TRIM_STAIRS, facing=f)


def opening(w, cells, y, h=DOOR_H):
    for x, z in cells:
        w.clear(x, y, z, x, y + h - 1, z)


def ground_door(w, cells, y, facing):
    """2-wide dark oak double door with a chiseled lintel."""
    (xa, za), (xb, zb) = cells
    opening(w, cells, y, 2)
    left, right = ('left', 'right')
    w.door(xa, y, za, K.DOOR, facing=facing, hinge=left)
    w.door(xb, y, zb, K.DOOR, facing=facing, hinge=right)
    for x, z in cells:
        w.put(x, y + 2, z, K.FEATURE)


class Ward:
    """A ward of whole cells: x X0..X1, z Z0..Z1 (inclusive)."""

    def __init__(self, ox, oz, nx, nz, g=G):
        self.X0, self.Z0 = ox, oz
        self.X1, self.Z1 = ox + nx * CELL - 1, oz + nz * CELL - 1
        self.g = g

    def corner_box(self, c):
        lo, hi = CORNER_LOCAL
        X = (self.X0 + lo, self.X0 + hi) if c[1] == 'L' else (self.X1 - hi, self.X1 - lo)
        Z = (self.Z0 + lo, self.Z0 + hi) if c[0] == 'F' else (self.Z1 - hi, self.Z1 - lo)
        return X[0], X[1], Z[0], Z[1]


def corner_tower(w, ward, c, g, spire=False, vestibule='x'):
    """Corner tower c in 'FL', 'FR', 'BL', 'BR'. Its inner 3 x 3 is the wall
    corner, so it meets the ward only at one corner: the ward-side ground
    door is reached through a 2 x 2 lobby cut in the curtain foot beside it
    (`vestibule` = 'x': through the front/back curtain, 'z': the side one,
    None: no ground door)."""
    x0, x1, z0, z1 = ward.corner_box(c)
    sx = -1 if c[1] == 'L' else 1                  # outward x
    sz = -1 if c[0] == 'F' else 1                  # outward z
    fx = ['-x' if sx < 0 else '+x']
    fz = ['-z' if sz < 0 else '+z']
    deck = g + TOWER_DECK_UP
    tower(w, x0, x1, z0, z1, g, deck, field=fx + fz, spire=spire)
    cx = ward.X0 if sx < 0 else ward.X1            # wall corner block (field rows)
    cz = ward.Z0 if sz < 0 else ward.Z1

    def at(u, v):                                  # corner-local: u, v inward from the field face
        return (cx - sx * u, cz - sz * v)
    inner = 2                                      # the tower's inner faces (local 2)
    walk = g + WALK_UP
    # walk doors 2 x 3 at g + 6 on both faces that the curtain meets
    opening(w, [at(inner, 0), at(inner, 1)], walk)
    opening(w, [at(0, inner), at(1, inner)], walk)
    # stair from the ground door's landing cell to the roof deck
    ix0, ix1 = sorted((at(1, 1)[0], at(-3, 1)[0]))
    iz0, iz1 = sorted((at(1, 1)[1], at(1, -3)[1]))
    spiral(w, ix0, ix1, iz0, iz1, g, deck, at(1, 1))
    lane = []
    if vestibule == 'x':          # lobby in the front/back curtain foot, door faces the ward
        opening(w, [at(inner, 1), at(inner, 2)], g)
        opening(w, [at(3, 1), at(4, 1)], g)
        ground_door(w, [at(3, 2), at(4, 2)], g, OPP[fz[0]])
        lane = [at(u, v) for u in (3, 4) for v in range(3, 3 + DOOR_LANE)]
    elif vestibule == 'z':
        opening(w, [at(1, inner), at(2, inner)], g)
        opening(w, [at(1, 3), at(1, 4)], g)
        ground_door(w, [at(2, 3), at(2, 4)], g, OPP[fx[0]])
        lane = [at(u, v) for v in (3, 4) for u in range(3, 3 + DOOR_LANE)]
    return dict(box=(x0, x1, z0, z1), deck=deck, at=at, lane=lane)


def interval_tower(w, sx0, z_field, g_low, deck, ward_side='+z', door_g=None,
                   walk_left=None, walk_right=None):
    """Interval tower on a front (field = -z) run: x sx0 .. sx0 + 4, depth
    local -3..2 from the field face z_field. Walk doors on both sides (each
    side's walk level given), ground door on the ward side."""
    x0, x1 = sx0, sx0 + INT_W - 1
    z0, z1 = z_field + INT_DEPTH[0], z_field + INT_DEPTH[1]
    tower(w, x0, x1, z0, z1, g_low, deck, field=['-z'])
    rows = [z_field, z_field + 1]                  # parapet + walk rows
    if walk_left is not None:
        opening(w, [(x0, z) for z in rows], walk_left)
    if walk_right is not None:
        opening(w, [(x1, z) for z in rows], walk_right)
    gd = g_low if door_g is None else door_g
    entry = (x0 + 2, z1 - 1)
    ground_door(w, [(x0 + 2, z1), (x0 + 3, z1)], gd, '+z')
    spiral(w, x0 + 1, x1 - 1, z0 + 1, z1 - 1, g_low, deck, entry)
    return dict(box=(x0, x1, z0, z1))


def gatehouse(w, ward, cell_i, g):
    """Kit gatehouse straddling the front curtain of cell `cell_i`: body front
    1 row outside the field face, flanking towers projecting 3, passage local
    6..8; walk doors into its upper floor (g + 6) on both sides."""
    old = K.GATE_RECESS
    K.GATE_RECESS = GATE_TOWER_OUT - GATE_BODY_OUT      # kit: towers 1 more in front
    cx0 = ward.X0 + cell_i * CELL
    info = K.gatehouse(w, cx0, ward.Z0 - GATE_TOWER_OUT, g, PAL_GATE)
    K.GATE_RECESS = old
    x0, x1 = cx0 + K.GATE_X, cx0 + K.GATE_X + K.GATE_W - 1
    for x in (x0, x1):
        opening(w, [(x, ward.Z0), (x, ward.Z0 + 1)], g + WALK_UP)
    info['x'] = (x0, x1)
    return info


ROT = {'+x': '-z', '-z': '-x', '-x': '+z', '+z': '+x'}


def great_hall_endon(w, x0, z0, g, pal):
    """Kit great hall turned 90 degrees: its east gable (door) faces -z.
    Footprint x x0 .. x0 + 7, z z0 .. z0 + 12."""
    old = K.HALL_BUTT
    K.HALL_BUTT = HALL_BUTTRESSES
    t = World()
    info = K.great_hall(t, 0, 0, g, pal)       # walls x 1..13, z 1..8
    K.HALL_BUTT = old
    dx, dz = x0 - 1, z0 + K.HALL_L             # (x, z) -> (z + dx, -x + dz)
    for (x, y, z), b in t.items():
        p = dict(b.props)
        for k in ('facing', 'wall'):
            if p.get(k) in ROT:
                p[k] = ROT[p[k]]
        if 'axis' in p:
            p['axis'] = {'x': 'z', 'z': 'x'}.get(p['axis'], p['axis'])
        w.put(z + dx, y, -x + dz, b.name, **p)
    return dict(box=(x0, x0 + K.HALL_D - 1, z0, z0 + K.HALL_L - 1), top=info['top'],
                ridge=info['ridge'])


def tall_house(w, x0, z0, g, pal, size):
    info = K.tower_house(w, x0 - K.TOWER_OFF[0], z0 - K.TOWER_OFF[1], g, pal, size)
    return info


def path(w, x0, x1, z0, z1, g):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b = w.get(x, g - 1, z)
            if b is not None and b.name == 'grass_block':
                w.put(x, g - 1, z, 'dirt_path')


def pen(w, x0, x1, z0, z1, g):
    """Animal pen: stone-brick kerb ring with an oak fence on it (2 high in
    all), gate in the front side, hay and a trough inside."""
    gx = (x0 + x1) // 2
    for x, z in K.perimeter(x0, x1, z0, z1):
        w.put(x, g, z, BODY)
        w.put(x, g + YARD_WALL_H - 1, z, 'oak_fence')
    w.put(gx, g + 1, z0, 'oak_fence_gate', axis='x')
    w.put(gx + 1, g + 1, z0, 'oak_fence_gate', axis='x')
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if w.get(x, g - 1, z) is not None:
                w.put(x, g - 1, z, 'dirt' if (x * 7 + z * 3) % 4 else 'grass_block')
    w.put(x0 + 1, g, z1 - 1, 'hay_block')
    w.put(x0 + 2, g, z1 - 1, 'hay_block')
    w.put(x1 - 2, g - 1, z1 - 1, 'water')
    w.put(x1 - 1, g - 1, z1 - 1, 'water')
    for x in (x1 - 3, x1):
        w.put(x, g, z1 - 1, 'spruce_slab')


def lean_to(w, x0, x1, z0, z1, g):
    """Lean-to against the curtain at z1 + 1: posts at the front, roof sloping
    down from just under the walk rail (top at g + 5), open to the lane."""
    depth = z1 - z0 + 1
    top = g + WALK_UP - 1
    for i, z in enumerate(range(z1, z0 - 1, -1)):
        y = top - i
        for x in range(x0 - 1, x1 + 2):
            w.put(x, y, z, 'dark_oak_stairs', facing='+z')
    front_h = top - depth + 1
    for x in (x0, x1, (x0 + x1) // 2):
        w.fill(x, g, z0, x, front_h - 1, z0, 'oak_log')
    for z in range(z0 + 1, z1 + 1):                   # closed ends
        for x in (x0, x1):
            w.fill(x, g, z, x, top - (z1 - z) - 1, z, 'oak_planks')
    K.stores(w, x0 + 1, z0 + 1, g, ['hHbH', 'HbhB'])
    w.put(x0 + 4, g + 2, z0, 'lantern', hanging=True)


def ground_slab(w, x0, x1, z0, z1, g=G):
    w.fill(x0, g - GROUND_DEPTH, z0, x1, g - 2, z1, 'dirt')
    w.fill(x0, g - 1, z0, x1, g - 1, z1, 'grass_block')


# ================================================================ stages
def stage_a(w, ox=0, oz=0, closed_right=True):
    """First ward: 2 x 2 cells, closed ring, gatehouse in the front-right
    cell, tall tower house + great hall free-standing, well and paths."""
    g = G
    ward = Ward(ox, oz, *WARD_1, g)
    X0, X1, Z0, Z1 = ward.X0, ward.X1, ward.Z0, ward.Z1
    ground_slab(w, X0 - 4 - MARGIN, X1 + 4 + MARGIN, Z0 - 4 - MARGIN, Z1 + 4 + MARGIN)
    # paths first (they recolour grass)
    gx0 = X0 + CELL + GATE_PASSAGE[0]
    path(w, gx0, gx0 + 2, Z0 - 4 - MARGIN, Z0 - 1, g)             # approach
    path(w, gx0, gx0 + 2, Z0 + 6, Z0 + HALL_AT[1] - 1, g)         # gate -> hall
    path(w, X0 + 9, X1 - 3, Z0 + PATH_Z[0], Z0 + PATH_Z[1], g)    # cross path
    path(w, X0 + 9, X0 + 10, Z0 + PATH_Z[1], Z0 + TALL_AT[1] - 1, g)
    # curtain: front (left of the gate), back, left, right
    curtain(w, 'x', X0 + 3, X0 + CELL, Z0, -1, g)
    curtain(w, 'x', X0 + 3, X1 - 3, Z1 - 2, +1, g)
    curtain(w, 'z', Z0 + 3, Z1 - 3, X0, -1, g)
    curtain(w, 'z', Z0 + 3, Z1 - 3, X1 - 2, +1, g)
    gate = gatehouse(w, ward, 1, g)
    towers = {}
    for c, v in (('FL', 'x'), ('FR', None), ('BL', 'z'), ('BR', 'x')):
        towers[c] = corner_tower(w, ward, c, g, vestibule=v)
    # buildings
    tall = tall_house(w, X0 + TALL_AT[0], Z0 + TALL_AT[1], g, PAL_TALL, K.TALL)
    hall = great_hall_endon(w, X0 + HALL_AT[0], Z0 + HALL_AT[1], g, PAL_HALL)
    K.well(w, X0 + WELL_AT[0], Z0 + WELL_AT[1], g)
    return dict(ward=ward, gate=gate, towers=towers, tall=tall, hall=hall)


def stage_b(w, ox=0, oz=0):
    """Stage (a) plus a second 2 x 2 ward to the right. The new curtain joins
    the old corner towers; the old right curtain is now an inner wall with a
    3-wide inner gate."""
    a = stage_a(w, ox, oz)
    g = G
    w1 = a['ward']
    ward = Ward(w1.X1 + 1, oz, *WARD_2, g)
    X0, X1, Z0, Z1 = ward.X0, ward.X1, ward.Z0, ward.Z1
    ground_slab(w, w1.X1 + 5, X1 + 4 + MARGIN, Z0 - 4 - MARGIN, Z1 + 4 + MARGIN)
    # paths
    path(w, X0, X0 + SHORT_AT[0] + 4, Z0 + PATH_Z[0], Z0 + PATH_Z[1], g)
    gz0 = w1.Z0 + INNER_GATE_CELL * CELL + INNER_GATE[0]
    path(w, w1.X1 - 4, w1.X1 - 3, Z0 + PATH_Z[0], gz0 + 2, g)       # lanes to the inner gate
    path(w, X0, X0 + 1, Z0 + PATH_Z[0], gz0 + 2, g)
    path(w, X0 + SHORT_AT[0] + 3, X0 + SHORT_AT[0] + 4, Z0 + PATH_Z[1], Z0 + SHORT_AT[1] - 1, g)
    path(w, X0 + PEN[0] + 4, X0 + PEN[0] + 5, Z0 + PATH_Z[1], Z0 + PEN[2] - 1, g)
    # new curtain: front, back and right; joins the old FR / BR towers
    curtain(w, 'x', X0 + 4, X1 - 3, Z0, -1, g)
    curtain(w, 'x', X0 + 4, X1 - 3, Z1 - 2, +1, g)
    curtain(w, 'z', Z0 + 3, Z1 - 3, X1 - 2, +1, g)
    towers = {}
    for c, v in (('FR', 'z'), ('BR', 'x')):
        towers[c] = corner_tower(w, ward, c, g, vestibule=v, spire=(c == 'BR'))
    # walk doors from the new curtain into the old towers (their +x faces)
    for c in ('FR', 'BR'):
        x0, x1, z0, z1 = a['towers'][c]['box']
        fz = Z0 if c == 'FR' else Z1 - 1
        opening(w, [(x1, fz), (x1, fz + 1)], g + WALK_UP)
    # inner gate through the old right curtain (now the inner wall)
    w.clear(w1.X1 - 2, g, gz0, w1.X1, g + INNER_GATE_H - 1, gz0 + 2)
    for z in range(gz0, gz0 + 3):
        w.put(w1.X1 - 2, g - 1, z, 'dirt_path')
        w.put(w1.X1 - 1, g - 1, z, 'dirt_path')
        w.put(w1.X1, g - 1, z, 'dirt_path')
    for x in range(w1.X1 - 2, w1.X1 + 1):            # arch head
        w.put(x, g + INNER_GATE_H, gz0 - 1, PAL_WALL['a']['full'])
        w.put(x, g + INNER_GATE_H, gz0 + 3, PAL_WALL['a']['full'])
        for z in range(gz0, gz0 + 3):
            w.put(x, g + INNER_GATE_H, z, BODY)
    # buildings and yards
    short = tall_house(w, X0 + SHORT_AT[0], Z0 + SHORT_AT[1], g, PAL_SHORT, K.SHORT)
    fx0, fx1, fz0, fz1 = FARM
    K.garden(w, X0 + fx0, X0 + fx1, Z0 + fz0, Z0 + fz1, g)
    p0, p1, q0, q1 = PEN
    pen(w, X0 + p0, X0 + p1, Z0 + q0, Z0 + q1, g)
    l0, l1, m0, m1 = LEANTO
    lean_to(w, X0 + l0, X0 + l1, Z0 + m0, Z0 + m1, g)
    return dict(a=a, ward=ward, towers=towers, short=short)


def check_gaps(a, b=None):
    """Assert the sheet's gaps hold for the placed buildings."""
    w1 = a['ward']
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    gap_th = max(hx0 - tx1 - 1, hz0 - tz1 - 1, tx0 - hx1 - 1, tz0 - hz1 - 1)
    assert gap_th >= GAP_BUILD, gap_th
    assert tx0 - (w1.X0 + CURTAIN_T) >= GAP_WALL
    assert (w1.X1 - CURTAIN_T + 1) - hx1 - 1 >= GAP_WALL
    assert (w1.Z1 - CURTAIN_T + 1) - hz1 - 1 >= GAP_WALL
    gate_back = w1.Z0 + K.GATE_D - GATE_BODY_OUT - 1
    assert hz0 - gate_back - 1 >= GAP_ROUTE, hz0 - gate_back - 1
    assert max(tz0 - gate_back - 1, a['gate']['x'][0] - tx1 - 1) >= GAP_BUILD
    if b:
        w2 = b['ward']
        sx0, sx1, sz0, sz1 = b['short']['box']
        assert (w2.X1 - CURTAIN_T + 1) - sx1 - 1 >= GAP_WALL
        assert sx0 - (w2.X0 + FARM[1]) - 1 >= YARD_GAP
        assert sx0 - (w2.X0 + PEN[1]) - 1 >= YARD_GAP
    return gap_th


def gap_marks(w, a, b=None, g=G):
    """Coloured strips on the ground that measure the gaps: orange = 4
    between buildings, magenta = 3 to the wall, red = 6+ on the gate route,
    light blue = 2 from a yard to a building."""
    w1 = a['ward']
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    zr = hz0
    for x in range(tx1 + 1, hx0):                 # the whole gap where the two face each other
        for z in range(max(tz0, hz0), min(tz1, hz1) + 1):
            w.put(x, g - 1, z, 'orange_concrete')
    for x in range(w1.X0 + CURTAIN_T, tx0):
        w.put(x, g - 1, tz0, 'magenta_concrete')
    for x in range(hx1 + 1, w1.X1 - CURTAIN_T + 1):
        w.put(x, g - 1, hz0, 'magenta_concrete')
    gate_back = w1.Z0 + K.GATE_D - GATE_BODY_OUT - 1
    rx = w1.X0 + CELL + GATE_PASSAGE[0] - 1
    for z in range(gate_back + 1, hz0):
        w.put(rx, g - 1, z, 'red_concrete')
    out = dict(zr=zr, gate_back=gate_back, rx=rx)
    if b:
        w2 = b['ward']
        sx0, sx1, sz0, sz1 = b['short']['box']
        for x in range(sx1 + 1, w2.X1 - CURTAIN_T + 1):
            w.put(x, g - 1, sz1, 'magenta_concrete')
        for x in range(w2.X0 + FARM[1] + 1, sx0):
            w.put(x, g - 1, w2.Z0 + FARM[2], 'light_blue_concrete')
    return out


# ================================================================ render 1: growth
def growth():
    """Stage (a) and stage (b) rendered with the same camera and scale, then
    set side by side on one sheet (plus the two single images)."""
    g = G
    # (a)
    w = World()
    a = stage_a(w, 0, 0)
    check_gaps(a)
    K.weather(w)
    gm = gap_marks(w, a)
    w1 = a['ward']
    tall, hall = a['tall'], a['hall']
    tx0, tx1, tz0, tz1 = tall['box']
    hx0, hx1, hz0, hz1 = hall['box']
    gx = w1.X0 + CELL + GATE_PASSAGE[0] + 1
    labels = [
        L('Corner tower 7 x 7, projects 4', (w1.X0 - 4, g + 3, w1.Z0 - 1.5), 'left'),
        L('Curtain 3 thick, walk at g+6, merlons + coping', (w1.X1 - 0.5, g + WALK_UP + 1, 12),
          'right'),
        L('Gap >= 3 to the wall (magenta strip)', (w1.X0 + 4.5, g, tz0 + 0.5), 'left'),
        L('Tall tower house (light), free-standing', (tx0, tall['top'] - 3, tz0 + 4), 'left'),
        L('Gap >= 4 between buildings (orange)', ((tx1 + hx0 + 1) / 2, g, hz0 + 0.5), 'left'),
        L('Great hall (dark), end-on to the gate', (hx0 + 4, hall['top'] + 2, hz1 - 2), 'right'),
        L('Well + paths', (WELL_AT[0] + 1.5, g + 3, WELL_AT[1] + 1.5), 'right'),
        L('Gap >= 6 on the route from the gate (red)', (gm['rx'] + 0.5, g, hz0 - 1.5), 'right'),
        L('Gatehouse: passage local 6..8 (3 x 4)', (gx + 0.5, g + 4.5, w1.Z0 - 1), 'right'),
    ]
    render(w, iso(**GROWTH_CAMERA), f'{OUT}/outer_wall_growth_a.png',
           title='(a) First ward: 2 x 2 cells (32 x 32), closed ring',
           labels=labels, scale=GROWTH_SCALE)
    # (b)
    w = World()
    b = stage_b(w, 0, 0)
    check_gaps(b['a'], b)
    K.weather(w)
    gap_marks(w, b['a'], b)
    b1, b2 = b['a']['ward'], b['ward']
    sx0, sx1, sz0, sz1 = b['short']['box']
    labels = [
        L('Old corner tower = middle tower of the 4-cell side', (b1.X1 + 3, g + 9, b1.Z0 - 4),
          'left'),
        L('New curtain joins the old ring at its corner towers',
          (b2.X0 + 6.5, g + WALK_UP + 1, b2.Z0), 'left'),
        L('Inner wall (old curtain) + 3-wide inner gate',
          (b1.X1 + 1, g + 1.5, b1.Z0 + INNER_GATE_CELL * CELL + INNER_GATE[0] + 1.5), 'left'),
        L('Farm: wheat rows + water channel', (b2.X0 + FARM[0] + 3, g, b2.Z0 + FARM[3] - 3), 'left'),
        L('Lean-to against the curtain, roof under the walk rail',
          (b2.X0 + LEANTO[0] + 2, g + 3, b2.Z0 + LEANTO[2]), 'right'),
        L('Corner tower with slate spire (variety)', (b2.X1 + 2, g + 20, b2.Z1 + 2), 'right'),
        L('Animal pen: oak fence on stone-brick kerb, gate',
          (b2.X0 + (PEN[0] + PEN[1]) / 2 + 0.5, g + 1.5, b2.Z0 + PEN[2]), 'left'),
        L('Short tower house (other colourway: dark)', (sx1 + 0.5, 12, sz0 + 3), 'right'),
        L('Ward 2 corner tower', (b2.X1 + 4, g + 8, b2.Z0 - 1.5), 'right'),
    ]
    render(w, iso(**GROWTH_CAMERA), f'{OUT}/outer_wall_growth_b.png',
           title='(b) Second 2 x 2 ward added to the right',
           labels=labels, scale=GROWTH_SCALE)
    side_by_side([f'{OUT}/outer_wall_growth_a.png', f'{OUT}/outer_wall_growth_b.png'],
                 f'{OUT}/outer_wall_growth.png',
                 'Outer wall growth: one curtain ring with towers, free-standing buildings '
                 'inside (same camera and scale)',
                 'g = ground walking level. All sizes are proposals (rules sheet v3).')


def side_by_side(paths, out, title, note):
    from PIL import Image, ImageDraw
    from blockrender.render import BG, INK, font
    ims = [Image.open(p).convert('RGB') for p in paths]
    gap, m = 40, 48
    ft, fn = font(34), font(22, bold=False)
    W = sum(i.width for i in ims) + gap * (len(ims) - 1) + 2 * m
    top = m + 60
    H = top + max(i.height for i in ims) + 50 + m
    sheet = Image.new('RGB', (W, H), BG)
    x = m
    for im in ims:
        sheet.paste(im, (x, top))
        x += im.width + gap
    d = ImageDraw.Draw(sheet)
    d.text((m, m), title, font=ft, fill=INK)
    d.text((m, H - m - 22), note, font=fn, fill=(70, 70, 78))
    sheet.save(out)
    print(f'wrote {out}  {W}x{H}')


# ================================================================ render 3: plan
def zone_cells(ward_cells, walls):
    """Building-zone (x, z) blocks: per cell, inner sides local 2..13, wall
    sides from local 6 (the sheet's rule)."""
    out = set()
    for (cx0, cz0, wl, wr, wf, wb) in ward_cells:
        lo_x = ZONE_WALL_FROM if wl else ZONE_INNER[0]
        hi_x = CELL - 1 - ZONE_WALL_FROM if wr else ZONE_INNER[1]
        lo_z = ZONE_WALL_FROM if wf else ZONE_INNER[0]
        hi_z = CELL - 1 - ZONE_WALL_FROM if wb else ZONE_INNER[1]
        for x in range(cx0 + lo_x, cx0 + hi_x + 1):
            for z in range(cz0 + lo_z, cz0 + hi_z + 1):
                out.add((x, z))
    return out


def plan():
    w = World()
    b = stage_b(w, 0, 0)
    a = b['a']
    g = G
    w1, w2 = a['ward'], b['ward']
    # cells: (x0, z0, wall left, wall right, wall front, wall back)
    cells = []
    for wd, left_wall in ((w1, True), (w2, False)):
        for i in range(2):
            for j in range(2):
                cells.append((wd.X0 + i * CELL, wd.Z0 + j * CELL,
                              i == 0 and left_wall, i == 1,
                              j == 0, j == 1))
    zones = zone_cells(cells, None)
    # ward 2's left side is the old curtain (in ward 1's cells): keep 3 from it
    zones = {(x, z) for x, z in zones if not (w2.X0 <= x < w2.X0 + GAP_WALL)}
    for x, z in zones:
        bk = w.get(x, g - 1, z)
        if bk is not None and bk.name in ('grass_block', 'dirt_path', 'dirt'):
            w.put(x, g - 1, z, 'yellow_concrete')
    # cell grid: the two rows either side of every seam, on open ground
    xs = range(w1.X0 - 4 - MARGIN, w2.X1 + 5 + MARGIN)
    zs = range(w1.Z0 - 4 - MARGIN, w1.Z1 + 5 + MARGIN)
    for x in xs:
        for z in zs:
            if (x % CELL in (0, CELL - 1)) or (z % CELL in (0, CELL - 1)):
                bk = w.get(x, g - 1, z)
                if bk is not None and bk.name in ('grass_block', 'dirt_path', 'yellow_concrete'):
                    w.put(x, g - 1, z, 'white_concrete')
    m = gap_marks(w, a, b)
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    sx0, sx1, sz0, sz1 = b['short']['box']
    zr = m['zr']
    gate_back = m['gate_back']
    for t in list(a['towers'].values()) + list(b['towers'].values()):
        for x, z in t['lane']:
            w.put(x, g - 1, z, 'lime_concrete')               # 3 clear in front of tower doors
    cut = w.clipped(y=(None, g + 1))
    gx = w1.X0 + CELL + GATE_PASSAGE[0] + 1
    labels = [
        L('Cell grid 16 x 16 (white lines on the seams)', (w1.X0 + CELL - 0.5, g, w1.Z0 - 8), 'left'),
        L('Curtain: local 0..2 of the edge cells, 3 thick', (w1.X0 + 1.5, g + 2, 24), 'left'),
        L('Corner tower 7 x 7 at local -4..2', (w1.X0 - 1, g + 2, w1.Z1 + 1), 'left'),
        L('Gatehouse: passage local 6..8', (gx + 0.5, g + 2, w1.Z0 + 1), 'left'),
        L('Building zone (yellow): from local 6 on wall sides, 2..13 inside',
          (w1.X0 + 7, g, w1.Z0 + 25), 'left'),
        L('Gap 3 to the wall (magenta)', (w1.X0 + 4, g, tz0 + 0.5), 'left'),
        L('Gap 4 between buildings (orange)', (tx1 + 2.5, g, zr + 0.5), 'left'),
        L('Gap 6+ on the main route from the gate (red)', (m['rx'] + 0.5, g, gate_back + 4), 'left'),
        L('Tall tower house 8 x 10', (tx0 + 4, g + 2, tz0 + 5), 'left'),
        L('Great hall 8 x 13 (end-on)', (hx0 + 4, g + 2, hz1 - 3), 'left'),
        L('Inner wall + inner gate local 6..8', (w1.X1 - 1, g + 2, w1.Z0 + INNER_GATE_CELL * CELL + 7.5), 'right'),
        L('Old corner tower, middle of the 4-cell side', (w1.X1 + 3, g + 2, w1.Z0 - 1), 'right'),
        L('Short tower house 8 x 8', (sx0 + 4, g + 2, sz0 + 4), 'right'),
        L('Gap 3 to the wall (magenta)', (sx1 + 2.5, g, sz1 + 0.5), 'right'),
        L('Farm plot, 2 from buildings (blue)', (w2.X0 + FARM[1] + 2, g, w2.Z0 + FARM[2] + 0.5), 'right'),
        L('Animal pen', (w2.X0 + PEN[0] + 4, g + 1, w2.Z0 + PEN[3] - 0.5), 'right'),
        L('Lean-to against the curtain', (w2.X0 + LEANTO[0] + 5, g + 1, w2.Z0 + LEANTO[2] + 2.5), 'right'),
        L('Tower ground door: keep 3 clear (lime)', (w2.X1 - 3, g, w2.Z1 - 4), 'right'),
    ]
    render(cut, ortho('top'), f'{OUT}/outer_wall_plan.png',
           title='Plan of stage (b), cut at g + 1: cell grid, building zones, gaps',
           note='Yellow = building zone per cell. Coloured strips measure the gaps. '
                'Towers may project outside the ward; buildings may not.',
           labels=labels, scale=PLAN_SCALE)


# ================================================================ render 2: detail
def d_seg_g(x):
    return D_G_A if x <= INT_ACROSS[0] + 1 else D_G_B


def d_ground(x, z):
    """Walking level (top of terrain) at (x, z) for the detail scene."""
    if x >= 3 and z >= 3:                        # inside the ward
        return d_seg_g(x)
    t = min(max(x / 28, 0), 1)
    face = D_G_A - D_FIELD_TOP - round(D_FIELD_DROP * t)
    dist = max(-x, -z, 0)
    return face - int(round(D_FIELD_SLOPE * dist))


def plinth(w, cells, ground):
    """Cobble plinth under a structure footprint {(x, z): g}, with a batter
    on field faces: it steps out 1 every 4 rows going down."""
    for (x, z), g in cells.items():
        gr = ground(x, z)
        if gr < g:
            w.fill(x, gr - 1, z, x, g - 1, z, BASE)
    for (x, z), g in cells.items():
        for d, (dx, dz) in DIRS.items():
            if (x + dx, z + dz) in cells:
                continue
            for y in range(g - 1, D_BASE_Y, -1):
                out = (g - y - 1) // PLINTH_BATTER
                for k in range(1, out + 1):
                    px, pz = x + dx * k, z + dz * k
                    if (px < 0 or pz < 0) and ground(px, pz) <= y:
                        w.put(px, y, pz, BASE)


def detail_world():
    w = World()
    gA, gB = D_G_A, D_G_B
    xr = range(-D_FIELD_W, D_FRONT_RUN + 1)
    zr = range(-D_FIELD_W, D_WARD_Z + 1)
    for x in xr:
        for z in zr:
            t = d_ground(x, z)
            w.fill(x, D_BASE_Y, z, x, t - 4, z, 'stone')
            w.fill(x, t - 3, z, x, t - 2, z, 'dirt')
            w.put(x, t - 1, z, 'grass_block')
    # ward ground steps down 6 at x = 16: retaining wall + stair flight
    for z in range(3, D_WARD_Z + 1):
        w.fill(INT_ACROSS[0] + 1, gB, z, INT_ACROSS[0] + 1, gA - 1, z, BODY)
        w.put(INT_ACROSS[0] + 1, gA, z, K.TRIM_SLAB)
    fz = (9, 10)
    K.flight(w, fz[0], fz[1], INT_ACROSS[0] + 1 + SEG_STEP, gB, gA, '-x')
    w.clear(INT_ACROSS[0] + 1, gA, fz[0], INT_ACROSS[0] + 1, gA + 2, fz[1])
    for z in fz:
        w.put(INT_ACROSS[0] + 1, gA - 1, z, K.TRIM_STAIRS, facing='-x')
    # footprint for the plinth
    foot = {}
    ward = Ward(0, 0, 2, 2, gA)
    cx0, cx1, cz0, cz1 = ward.corner_box('FL')
    ix0, ix1 = INT_ACROSS
    iz0, iz1 = INT_DEPTH
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            foot[(x, z)] = gA
    for x in range(3, ix0):
        for z in range(0, 3):
            foot[(x, z)] = gA
    for z in range(3, D_SIDE_RUN + 1):
        for x in range(0, 3):
            foot[(x, z)] = gA
    for x in range(ix0, ix1 + 1):
        for z in range(iz0, iz1 + 1):
            foot[(x, z)] = gB
    for x in range(ix1 + 1, D_FRONT_RUN + 1):
        for z in range(0, 3):
            foot[(x, z)] = gB
    plinth(w, foot, d_ground)
    # curtain A (front, to the interval tower), side run, curtain B (one storey lower)
    curtain(w, 'x', 3, ix0 - 1, 0, -1, gA)
    curtain(w, 'z', 3, D_SIDE_RUN, 0, -1, gA)
    curtain(w, 'x', ix1 + 1, D_FRONT_RUN, 0, -1, gB)
    ct = corner_tower(w, ward, 'FL', gA, vestibule='x')
    it = interval_tower(w, ix0, 0, gB, gA + TOWER_DECK_UP, door_g=gB,
                        walk_left=gA + WALK_UP, walk_right=gB + WALK_UP)
    K.weather(w)
    return w, ct, it


def detail():
    gA, gB = D_G_A, D_G_B
    w, ct, it = detail_world()
    ix0, ix1, iz0, iz1 = it['box']
    # cutaway: take the interval tower's field wall away (and the plinth batter in front)
    cut = World()
    cut.blocks = dict(w.blocks)
    for (x, y, z) in list(cut.blocks):
        if ix0 <= x <= ix1 and z <= iz0 + 1 and y >= gB:
            cut.remove(x, y, z)
    labels = [
        L('Corner tower 7 x 7, projects 4 on both faces', (-4, gA + 8, -2), 'left'),
        L('Curtain 3 thick, walk g + 6, parapet + merlons, coping', (8.5, gA + WALK_UP + 1, 0),
          'left'),
        L('Cobble foot, then plinth on the downhill field face', (9.5, gA - 1.5, 0), 'left'),
        L('Plinth batter: steps out 1 every 4 rows down', (-1.5, gA - 5.5, -4), 'left'),
        L('Interval tower 5 wide x 6 deep, projects 3', (ix1 + 0.5, gA + 9, iz0 + 1), 'right'),
        L('Cut open: floors 2 thick at a 6 pitch', (ix0 + 2.5, gA + 5, iz0 + 2), 'right'),
        L('Stair inside the tower joins both walk levels', (ix0 + 1.5, gA - 3, iz0 + 2), 'right'),
        L('Segment A walk g + 6', (ix0 - 2, gA + WALK_UP + 0.5, 1.5), 'right'),
        L('Segment B: g 6 lower, walk enters the tower at its level',
          (ix1 + 3, gB + WALK_UP + 0.5, 1.5), 'right'),
        L('Roof deck g + 12 with merlons', (ix1, gA + TOWER_DECK_UP + 1.5, iz0 + 2), 'right'),
    ]
    render(cut, iso(**DETAIL_CAMERA), f'{OUT}/outer_wall_detail.png',
           title='Wall corner and run on a slope (field side), interval tower cut open',
           note='Segment B sits one storey (6) lower; the step happens inside the interval '
                'tower. g = segment ground level. Proposals (rules sheet v3).',
           labels=labels, scale=DETAIL_SCALE)
    # section through the interval tower, seen from the field (ortho, ruler)
    sec = w.clipped(x=(ix0 - 7, ix1 + 7), y=(SECTION_Y0, None), z=(SECTION_Z, SECTION_Z + 1))
    labels = [
        L('Segment A walk g + 6', (ix0 - 3.5, gA + WALK_UP + 0.5, 1), 'left'),
        L('Walk door 2 x 3 at segment A walk', (ix0 + 0.5, gA + WALK_UP + 1.5, 1), 'left'),
        L('Floor 2 thick (storey pitch 6)', (ix0 + 2.5, gA - 1, 0), 'left'),
        L('Segment A g', (ix0 - 4.5, gA - 0.5, 0), 'left'),
        L('Roof deck g + 12, merlons', (ix0 + 2.5, gA + TOWER_DECK_UP + 0.5, 1), 'right'),
        L('Stair inside the tower (the only way up)', (ix0 + 3.5, gA + 2.5, 1), 'right'),
        L('Walk door at segment B walk (6 lower)', (ix1 + 0.5, gB + WALK_UP + 1.5, 1), 'right'),
        L('Segment B walk = segment A walk - 6', (ix1 + 4.5, gB + WALK_UP + 0.5, 1), 'right'),
        L('Tower ground floor at segment B g', (ix1 - 1.5, gB - 0.5, 1), 'right'),
    ]
    render(sec, ortho('front'), f'{OUT}/outer_wall_detail_section.png',
           title='Section through the interval tower: the curtain steps down 6 inside it',
           note='Slice z = 0..1 (the curtain parapet and walk rows), looking from the field. '
                'Ruler: rows relative to segment A g.',
           labels=labels, scale=SECTION_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda v: f'{v - gA:+d}' if v != gA else 'g A')
    labels = [
        L('Corner tower ground door: 2 x 2 lobby in the curtain foot', (4, gA + 1, 3), 'auto'),
        L('Yard rail (stone-brick wall) at g + 6', (8.5, gA + WALK_UP + 0.5, 2.5), 'auto'),
        L('Walk door 2 x 3 into the corner tower (side run)', (1, gA + WALK_UP + 1.5, 3), 'auto'),
        L('Interval tower ground door, ward side, at its g', (ix0 + 3, gB + 1, iz1 + 1), 'auto'),
        L('Walk door 2 x 3 into the interval tower at segment B walk', (ix1 + 1, gB + WALK_UP + 1.5, 1), 'auto'),
        L('Ward ground steps 6 with the wall (retaining wall + stair)',
          (INT_ACROSS[0] + 4, gB + 3, 10), 'auto'),
        L('Segment B walk, one storey lower', (ix1 + 6.5, gB + WALK_UP + 0.5, 2.5), 'auto'),
    ]
    render(w, iso(**DETAIL_WARD_CAMERA), f'{OUT}/outer_wall_detail_ward.png',
           title='The same corner and run from inside the ward',
           note='Each tower is entered at the ground from the ward and its stair is the only '
                'way up to the walk.',
           labels=labels, scale=DETAIL_SCALE)


def main():
    growth()
    detail()
    plan()


if __name__ == '__main__':
    main()
