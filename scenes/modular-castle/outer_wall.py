"""Modular castle: outer curtain wall with towers, free-standing buildings
inside (rules sheet v5, connections_and_foundations.md).

    python -m blockrender scenes/modular-castle/outer_wall.py

Writes
    out/outer_wall_growth.png       stages (a), (b), (c) stacked, same camera and scale
    out/outer_wall_growth_a.png     (a) first ring, 3 x 3 cells (48 x 48)
    out/outer_wall_growth_b.png     (b) right side pushed out 32: new curtain and
                                    corner towers built, old right curtain still up
    out/outer_wall_growth_c.png     (c) old curtain removed: 5 x 3 cells (80 x 48)
    out/outer_wall_plan.png         plan of stage (c), cut at g + 1: cell seams,
                                    building zones, gaps, first ring dashed
    out/outer_wall_detail.png       one corner and run on a slope, field side,
                                    interval tower cut open
    out/outer_wall_detail_ward.png  the same corner and run from inside the city
    out/outer_wall_detail_section.png  section through the interval tower (ruler)
    out/outer_wall_cross_section.png   cross-section through a 16-long curtain
                                    segment (v5, 4 thick), ruler from g
    out/outer_wall_cross_section_compare.png  the old 3-thick (v4) section beside
                                    the v5 one, same scale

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

# ================================================================ rules sheet v5
# 1. grid
CELL = 16                   # USER: layout grid of 16 x 16 cells
SLAB = K.SLAB               # USER: floors 2 thick
STOREY = K.STOREY           # sheet: storey pitch 6 (2 slab + 4 clear)
RING_1 = (3, 3)             # sheet: first ring 3 x 3 cells (48 x 48)
PUSH_CELLS = 2              # sheet: grow by pushing one side out, usually 2 cells (32)
# 2. curtain
CURTAIN_T = 4               # USER: 4 thick (over 3), local 0..3 of the wall cell's outer edge rows
WALK_UP = STOREY            # sheet: walk at g + 6
PARAPET_ROW = 0             # sheet: row 0 = field parapet (merlons, accent-A coping)
WALK_ROWS = (1, 2)          # sheet: rows 1..2 = the walk, 2 wide
RAIL_ROW = 3                # USER: row 3 = inner railing at g + 6 along the city face
RAIL = K.TRIM_WALL          # USER: the railing is a stone-brick wall block
MERLON_EVERY = 2            # sheet: merlons at g + 7 on even x (even z on side runs)
# 3. towers
CORNER = 8                  # sheet v5: corner towers 8 x 8 ...
CORNER_LOCAL = (-3, 4)      # sheet v5: ... local -3..4 on both axes (3 out, row 4 proud inside)
INT_W, INT_D = 5, 7         # sheet v5: interval tower 5 wide x 7 deep ...
INT_ACROSS = (14, 18)       # sheet: ... local 14..15 of one cell + 0..2 of the next
INT_DEPTH = (-3, 3)         # sheet v5: ... depth local -3..3 (projects 3, inner face flush)
MAX_TOWER_GAP = 48          # sheet: max 48 between towers (3 cells)
TOWER_WALL_UP = 11          # sheet: tower walls to g + 11 ...
TOWER_DECK_UP = 12          # sheet: ... roof deck at g + 12 with merlons
DOOR_W, DOOR_H = 2, 3       # sheet: walk doors 2 wide x 3 high at g + 6
GROUND_DOOR_W = 2           # sheet: tower ground door 2 wide on the city side, at g
CORNER_DOOR_W = 1           # finding: a corner tower meets the city only at its proud
                            # inner corner block (the curtains cover the rest of the
                            # proud row), so its ground door is 1 wide there
# 4. gatehouse
GATE_CELL = 1               # sheet: centred on a middle cell of a side (front, middle cell)
GATE_PASSAGE = (6, 8)       # sheet: passage local 6..8 (3 wide, 4 high)
GATE_BODY_OUT = 1           # sheet: front face 1 row outside the wall's field face
GATE_TOWER_OUT = 3          # sheet: flanking towers project 3 outward
# 6. free-standing buildings
GAP_BUILD = 4               # sheet: at least 4 between buildings ...
GAP_ROUTE = 6               # sheet: ... 6 or more along the main route from the gate
GAP_WALL = 2                # USER (v5): at least 2 from the wall's inner face (lane local 4..5)
                            # and from a corner tower's proud row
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
PAL_CHAPEL = K.PALETTES['light']
PAL_SHORT = K.PALETTES['dark']      # short tower house: the other colourway to the tall one
MARGIN = 7                  # ESTIMATE: grass round the ring
GROUND_DEPTH = 3            # cosmetic: ground slab thickness
SPIRE_TOWER = 'BR'          # ESTIMATE: the new back-right corner tower carries a slate spire

# building positions, city coordinates (first ring x 0..47, z 0..47); ESTIMATE,
# checked against the gaps by check_gaps()
TALL_AT = (6, 26)           # tall tower house 8 x 10: x 6..13, z 26..35 (v5: at the zone edge,
                            # local 6, so its magenta strip shows the 2 lane exactly)
HALL_AT = (20, 29)          # great hall end-on to the gate: walls x 20..27, z 29..41
HALL_BUTTRESSES = K.HALL_BUTT   # buttresses kept: with them the hall is 10 wide (x 19..28)
CHAPEL_CELL = (27, 9)       # chapel (kit cell origin): nave + tower, x 28..41, z 10..23
WELL_AT = (11, 15)          # ESTIMATE: 3 x 3 well in the square left of the route
CROSS_Z = (7, 8)            # ESTIMATE: cross path behind the gate, 2 wide
# new area (stage c, x 48..76 inside)
SHORT_AT = (61, 26)         # short tower house 8 x 8: x 61..68, z 26..33 (v5: 1 left, so the
                            # lean-to, now 1 further in, keeps its 4 gap)
FARM = (50, 59, 11, 18)     # farm plot x 50..59, z 11..18 (fence ring included)
PEN = (62, 71, 11, 17)      # animal pen x 62..71, z 11..17 (kerb ring included)
LANE_X = (60, 61)           # ESTIMATE: 2-wide lane between farm and pen to the tower house
LEANTO = (73, 75, 32, 40)   # lean-to x 73..75, z 32..40 against the new far-side curtain
                            # (v5: its inner face is x 76, 1 further in)

GROWTH_CAMERA = dict(view='front-right', yaw=36, pitch=58)  # ESTIMATE: high, to see inside
GROWTH_SCALE = 14           # px per block, the same for all three stages
PLAN_SCALE = 16             # px per block
# detail scene (corner + run on a slope)
D_G_A = 0                   # segment A (corner side) g
D_G_B = D_G_A - SEG_STEP    # segment B one storey lower (step inside the interval tower)
D_SIDE_RUN = 15             # ESTIMATE: side run shown to z = 15 (cut there)
D_FRONT_RUN = 31            # ESTIMATE: front run shown to x = 31 (cut there)
D_FIELD_TOP = 4             # ESTIMATE: field ground at the wall face is 4 below g_A at the corner ...
D_FIELD_DROP = 6            # ESTIMATE: ... and falls 6 more along the run
D_FIELD_SLOPE = 0.8         # ESTIMATE: field falls 0.8 per block away from the wall
D_WARD_Z = 20               # ESTIMATE: city ground shown to z = 20
D_BASE_Y = -20              # cosmetic: bottom of the terrain block
D_FIELD_W = 8               # ESTIMATE: field shown 8 out from the wall faces
DETAIL_SCALE = 24           # px per block
SECTION_SCALE = 34
SECTION_Y0 = -12            # section shows rows from here up
SECTION_Z = 1               # section slice z = 1: the first walk row, through the walk doors
# cross-section through a 16-long curtain segment (the wall runs along z here,
# field at -x, city at +x, so the x ruler reads wall-local rows)
XS_LEN = CELL               # sheet: one 16-long segment
XS_SLICE = 7                # ESTIMATE: cut at z = 7 (a crenel; the merlon at z = 8 shows behind)
XS_FIELD = 5                # ESTIMATE: field shown 5 out from the field face
XS_CITY = 10                # ESTIMATE: city shown to local 10
XS_DEPTH = 3                # cosmetic: ground rows shown under g
XS_BUILD_H = 2 * STOREY     # ESTIMATE: the sample building's wall, 2 storeys (g .. g + 11)
XS_PERSON = 2               # a person is 2 blocks tall (player height ~1.8)
XS_SCALE = 44               # px per block
OLD_CURTAIN_T = 3           # rules v4 (old): 3 thick, rows 0..2, no railing ...
OLD_GAP_WALL = 3            # ... and a 3 lane (local 3..5), zone also from local 6
DETAIL_CAMERA = dict(view='front-left', yaw=28, pitch=24)
DETAIL_WARD_CAMERA = dict(view='back-right', yaw=40, pitch=32)

BODY, BASE = K.BODY, K.BASE
OUT = 'out'
OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
DIRS = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


# ================================================================ pieces
def curtain(w, axis, a0, a1, c0, field, g, pal=PAL_WALL, thick=CURTAIN_T, rail=True):
    """Straight curtain along `axis` from a0..a1 (inclusive), `thick` rows
    across starting at c0. field = -1: the field face is row c0; +1: row
    c0 + thick - 1. Solid to the walk (g + 6), cobble foot on the field face,
    parapet row (row 0) at g + 6 with merlons at g + 7 every second block and
    accent coping; rows 1..2 are the 2-wide walk; with `rail`, the city-face
    row (row 3) carries the stone-brick railing at g + 6.
    thick=3, rail=False draws the old v4 wall (for the comparison section)."""
    walk = g + WALK_UP

    def row(r):                                    # wall-local row r -> c
        return c0 + r if field < 0 else c0 + thick - 1 - r

    def P(a, y, c):
        return (a, y, c) if axis == 'x' else (c, y, a)
    f_row = row(PARAPET_ROW)
    for a in range(a0, a1 + 1):
        for c in range(c0, c0 + thick):
            for y in range(g, walk):
                w.put(*P(a, y, c), BODY)
        w.put(*P(a, g, f_row), BASE)
        w.put(*P(a, walk, f_row), BODY)
        if a % MERLON_EVERY == 0:
            w.put(*P(a, walk + 1, f_row), BODY)
            w.put(*P(a, walk + 2, f_row), pal['a']['slab'])
        else:
            w.put(*P(a, walk + 1, f_row), pal['a']['slab'])
        if rail and thick > RAIL_ROW:
            w.put(*P(a, walk, row(RAIL_ROW)), RAIL)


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
    w.door(xa, y, za, K.DOOR, facing=facing, hinge='left')
    w.door(xb, y, zb, K.DOOR, facing=facing, hinge='right')
    for x, z in cells:
        w.put(x, y + 2, z, K.FEATURE)


class Ring:
    """The walled area: whole cells, x X0..X1, z Z0..Z1 (inclusive)."""

    def __init__(self, ox, oz, nx, nz, g=G):
        self.X0, self.Z0 = ox, oz
        self.X1, self.Z1 = ox + nx * CELL - 1, oz + nz * CELL - 1
        self.nx, self.nz = nx, nz
        self.g = g

    def corner_box(self, c):
        lo, hi = CORNER_LOCAL
        # local is measured inward: x = X0 + local on the left, X1 - local on the right
        X = (self.X0 + lo, self.X0 + hi) if c[1] == 'L' else (self.X1 - hi, self.X1 - lo)
        Z = (self.Z0 + lo, self.Z0 + hi) if c[0] == 'F' else (self.Z1 - hi, self.Z1 - lo)
        return X[0], X[1], Z[0], Z[1]

    def inner(self):
        """City ground inside the curtain's inner faces (inclusive)."""
        return (self.X0 + CURTAIN_T, self.X1 - CURTAIN_T,
                self.Z0 + CURTAIN_T, self.Z1 - CURTAIN_T)


def corner_tower(w, ring, c, g, spire=False, door='x'):
    """Corner tower c in 'FL', 'FR', 'BL', 'BR' at local -3..4: 3 rows out on
    both faces, 1 row proud of the curtain's inner face. Walk doors where the
    two curtains meet it; the ground door is in the proud inner corner block
    (door = 'x': on its x-facing side, 'z': its z-facing side), through the
    wall to the stair's landing."""
    x0, x1, z0, z1 = ring.corner_box(c)
    sx = -1 if c[1] == 'L' else 1                  # outward x
    sz = -1 if c[0] == 'F' else 1                  # outward z
    fx = ['-x' if sx < 0 else '+x']
    fz = ['-z' if sz < 0 else '+z']
    deck = g + TOWER_DECK_UP
    tower(w, x0, x1, z0, z1, g, deck, field=fx + fz, spire=spire)
    cx = ring.X0 if sx < 0 else ring.X1            # outer corner of the curtain
    cz = ring.Z0 if sz < 0 else ring.Z1

    def at(u, v):                                  # corner-local: u, v inward from the field face
        return (cx - sx * u, cz - sz * v)
    proud = CORNER_LOCAL[1]                        # local 4: the tower's inner walls
    walk = g + WALK_UP
    opening(w, [at(proud, r) for r in WALK_ROWS], walk)     # front / back curtain
    opening(w, [at(r, proud) for r in WALK_ROWS], walk)     # side curtain
    inn = (CORNER_LOCAL[0] + 1, CORNER_LOCAL[1] - 1)   # interior local -2..3
    ix0, ix1 = sorted((at(inn[0], 0)[0], at(inn[1], 0)[0]))
    iz0, iz1 = sorted((at(0, inn[0])[1], at(0, inn[1])[1]))
    landing = at(proud - 1, proud - 1)
    spiral(w, ix0, ix1, iz0, iz1, g, deck, landing)
    door_at = at(proud, proud)
    if door == 'x':
        passage, facing = at(proud - 1, proud), OPP[fx[0]]
        lane = [at(proud + k, proud) for k in range(1, DOOR_LANE + 1)]
    else:
        passage, facing = at(proud, proud - 1), OPP[fz[0]]
        lane = [at(proud, proud + k) for k in range(1, DOOR_LANE + 1)]
    opening(w, [door_at, passage], g, 2)
    w.door(door_at[0], g, door_at[1], K.DOOR, facing=facing, hinge='left')
    w.put(door_at[0], g + 2, door_at[1], K.FEATURE)
    return dict(box=(x0, x1, z0, z1), deck=deck, at=at, lane=lane, door=door_at,
                facing=facing, c=c)


def walk_door(w, cells, g):
    opening(w, cells, g + WALK_UP)


def interval_tower(w, sx0, z_field, g_low, deck, door_g=None,
                   walk_left=None, walk_right=None):
    """Interval tower on a front (field = -z) run: x sx0 .. sx0 + 4, depth
    local -3..3 from the field face z_field. Walk doors on both sides (each
    side's walk level given), ground door on the city side."""
    x0, x1 = sx0, sx0 + INT_W - 1
    z0, z1 = z_field + INT_DEPTH[0], z_field + INT_DEPTH[1]
    tower(w, x0, x1, z0, z1, g_low, deck, field=['-z'])
    rows = [z_field + r for r in WALK_ROWS]        # the two walk rows
    if walk_left is not None:
        opening(w, [(x0, z) for z in rows], walk_left)
    if walk_right is not None:
        opening(w, [(x1, z) for z in rows], walk_right)
    gd = g_low if door_g is None else door_g
    entry = (x0 + 2, z1 - 1)
    ground_door(w, [(x0 + 2, z1), (x0 + 3, z1)], gd, '+z')
    spiral(w, x0 + 1, x1 - 1, z0 + 1, z1 - 1, g_low, deck, entry)
    return dict(box=(x0, x1, z0, z1))


def gatehouse(w, ring, cell_i, g):
    """Kit gatehouse straddling the front curtain of cell `cell_i`: body front
    1 row outside the field face, flanking towers projecting 3, passage local
    6..8; walk doors into its upper floor (g + 6) on both sides."""
    old = K.GATE_FRONT, K.GATE_PROJECT
    K.GATE_FRONT, K.GATE_PROJECT = -GATE_BODY_OUT, GATE_TOWER_OUT
    cx0 = ring.X0 + cell_i * CELL
    info = K.gatehouse(w, cx0, ring.Z0, g, PAL_GATE)     # kit: cz0 = field face
    K.GATE_FRONT, K.GATE_PROJECT = old
    x0, x1 = cx0 + K.GATE_X, cx0 + K.GATE_X + K.GATE_W - 1
    for x in (x0, x1):
        walk_door(w, [(x, ring.Z0 + r) for r in WALK_ROWS], g)
    info['x'] = (x0, x1)
    info['box'] = (x0, x1, ring.Z0 - GATE_BODY_OUT, ring.Z0 - GATE_BODY_OUT + K.GATE_D - 1)
    return info


ROT = {'+x': '-z', '-z': '-x', '-x': '+z', '+z': '+x'}


def great_hall_endon(w, x0, z0, g, pal):
    """Kit great hall turned 90 degrees: its east gable (door) faces -z.
    Walls x x0 .. x0 + 7, z z0 .. z0 + 12; buttresses 1 out on both long sides."""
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
    b = 1 if HALL_BUTTRESSES else 0
    return dict(box=(x0 - b, x0 + K.HALL_D - 1 + b, z0, z0 + K.HALL_L - 1),
                walls=(x0, x0 + K.HALL_D - 1, z0, z0 + K.HALL_L - 1),
                top=info['top'], ridge=info['ridge'])


def tall_house(w, x0, z0, g, pal, size):
    return K.tower_house(w, x0 - K.TOWER_OFF[0], z0 - K.TOWER_OFF[1], g, pal, size)


def path(w, x0, x1, z0, z1, g=G):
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
    down from just under the walk (top at g + 5), open to the lane."""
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
    return dict(box=(x0 - 1, x1 + 1, z0, z1), top=top)


def lean_to_x(w, x0, x1, z0, z1, g):
    """lean_to() turned to lean on a far-side curtain at x1 + 1 (footprint
    x x0..x1, z z0..z1)."""
    t = World()
    info = lean_to(t, -z1, -z0, x0, x1, g)          # temp: wall at +z; (x, z) -> (z, -x)
    for (x, y, z), b in t.items():
        p = dict(b.props)
        for k in ('facing', 'wall'):
            if p.get(k) in ROT:
                p[k] = ROT[p[k]]
        if 'axis' in p:
            p['axis'] = {'x': 'z', 'z': 'x'}.get(p['axis'], p['axis'])
        w.put(z, y, -x, b.name, **p)
    return dict(box=(x0, x1, z0 - 1, z1 + 1), top=info['top'])


def ground_slab(w, x0, x1, z0, z1, g=G):
    w.fill(x0, g - GROUND_DEPTH, z0, x1, g - 2, z1, 'dirt')
    w.fill(x0, g - 1, z0, x1, g - 1, z1, 'grass_block')


# ================================================================ stages
def ring_walls(w, ring, g, skip_right=False, skip_left=False, gate_cell=GATE_CELL,
               x_from=None):
    """Curtain round `ring` between the corner towers (local 4.. on every
    side), with the gatehouse gap in the front side. x_from: build the front
    and back runs only from this x (the rest is already standing)."""
    X0, X1, Z0, Z1 = ring.X0, ring.X1, ring.Z0, ring.Z1
    a0 = X0 + CORNER_LOCAL[1] + 1 if x_from is None else x_from
    a1 = X1 - CORNER_LOCAL[1] - 1
    if gate_cell is not None:
        gx0 = X0 + gate_cell * CELL + K.GATE_X
        gx1 = gx0 + K.GATE_W - 1
        if a0 < gx0:
            curtain(w, 'x', a0, gx0 - 1, Z0, -1, g)
        curtain(w, 'x', max(a0, gx1 + 1), a1, Z0, -1, g)
    else:
        curtain(w, 'x', a0, a1, Z0, -1, g)
    curtain(w, 'x', a0, a1, Z1 - CURTAIN_T + 1, +1, g)
    s0, s1 = Z0 + CORNER_LOCAL[1] + 1, Z1 - CORNER_LOCAL[1] - 1
    if not skip_left:
        curtain(w, 'z', s0, s1, X0, -1, g)
    if not skip_right:
        curtain(w, 'z', s0, s1, X1 - CURTAIN_T + 1, +1, g)


def first_ring(w, g=G):
    """Stage (a) world: 3 x 3 cells, closed ring, gatehouse in the middle
    front cell, buildings free-standing, well and paths."""
    ring = Ring(0, 0, *RING_1, g)
    X0, X1, Z0, Z1 = ring.X0, ring.X1, ring.Z0, ring.Z1
    towers = {}
    for c, d in (('FL', 'x'), ('FR', 'x'), ('BL', 'z'), ('BR', 'x')):
        towers[c] = corner_tower(w, ring, c, g, door=d)
    gate = gatehouse(w, ring, GATE_CELL, g)
    ring_walls(w, ring, g)
    tall = tall_house(w, TALL_AT[0], TALL_AT[1], g, PAL_TALL, K.TALL)
    hall = great_hall_endon(w, HALL_AT[0], HALL_AT[1], g, PAL_HALL)
    chapel = K.chapel(w, CHAPEL_CELL[0], CHAPEL_CELL[1], g, PAL_CHAPEL)
    cx0 = CHAPEL_CELL[0]
    chapel['box'] = (cx0 + 1, cx0 + 14, CHAPEL_CELL[1] + 1, CHAPEL_CELL[1] + 3 + K.NAVE[1] - 1)
    K.well(w, WELL_AT[0], WELL_AT[1], g)
    return dict(ring=ring, gate=gate, towers=towers, tall=tall, hall=hall, chapel=chapel)


def paths_a(w, a, x_end, g=G):
    ring, gate, hall, tall = a['ring'], a['gate'], a['hall'], a['tall']
    gx0 = ring.X0 + GATE_CELL * CELL + GATE_PASSAGE[0]
    hx0, hx1, hz0, hz1 = hall['walls']
    tx0, tx1, tz0, tz1 = tall['box']
    path(w, gx0, gx0 + 2, ring.Z0 - 4 - MARGIN, hz0 - 1, g)          # approach + main route
    path(w, ring.X0 + 6, x_end, CROSS_Z[0], CROSS_Z[1], g)           # cross path
    zm = tz0 - 3
    path(w, (tx0 + tx1) // 2 - 1, gx0 - 1, zm, zm + 1, g)            # route -> tower house
    path(w, (tx0 + tx1) // 2 - 1, (tx0 + tx1) // 2, zm, tz0 - 1, g)
    door = a['chapel']['door']
    path(w, door[0], door[0], CROSS_Z[1], door[1] - 1, g)


def stage(w, which):
    """Build stage 'a', 'b' or 'c' into w; returns the placed pieces."""
    g = G
    a = first_ring(w, g)
    r1 = a['ring']
    big = Ring(r1.X0, r1.Z0, RING_1[0] + PUSH_CELLS, RING_1[1], g)
    X1 = big.X1 if which != 'a' else r1.X1
    ground_slab(w, r1.X0 - 4 - MARGIN, X1 + 4 + MARGIN, r1.Z0 - 4 - MARGIN,
                r1.Z1 + 4 + MARGIN)
    out = dict(a=a, ring=r1, which=which)
    if which == 'a':
        paths_a(w, a, r1.X1 - 6, g)
        return out
    # pushed out: lengthened front / back runs, new far side, new corner towers
    new = {}
    for c in ('FR', 'BR'):
        new[c] = corner_tower(w, big, c, g, spire=(c == SPIRE_TOWER), door='x')
    ring_walls(w, big, g, skip_left=True, gate_cell=None,
               x_from=r1.X1 + CORNER_LOCAL[1] + 1)
    for c in ('FR', 'BR'):                       # walk doors on the old towers' outer faces
        x0, x1, z0, z1 = a['towers'][c]['box']
        zf = big.Z0 if c == 'FR' else big.Z1
        sz = 1 if c == 'FR' else -1
        walk_door(w, [(x1, zf + sz * r) for r in WALK_ROWS], g)
    out.update(big=big, new=new)
    old_x = (r1.X1 - CURTAIN_T + 1, r1.X1)
    old_z = (r1.Z0 + CORNER_LOCAL[1] + 1, r1.Z1 - CORNER_LOCAL[1] - 1)
    out['old'] = (old_x, old_z)
    if which == 'b':
        paths_a(w, a, r1.X1 - 6, g)
        return out
    # (c): remove the old right curtain, wall up its walk doors in the old towers
    w.clear(old_x[0], g, old_z[0], old_x[1], g + WALK_UP + 2, old_z[1])
    for x in range(old_x[0], old_x[1] + 1):
        for z in range(old_z[0], old_z[1] + 1):
            w.put(x, g - 1, z, 'gravel')
    for c in ('FR', 'BR'):
        at = a['towers'][c]['at']
        for r in WALK_ROWS:
            x, z = at(r, CORNER_LOCAL[1])
            w.fill(x, g + WALK_UP, z, x, g + WALK_UP + DOOR_H - 1, z, BODY)
    paths_a(w, a, PEN[1], g)
    sx = SHORT_AT[0] + 3                                              # short tower house door
    lz = SHORT_AT[1] - 4
    path(w, LANE_X[0], LANE_X[1], CROSS_Z[1] + 1, lz + 1, g)          # lane between farm and pen
    path(w, LANE_X[0], sx + 1, lz, lz + 1, g)
    path(w, sx, sx + 1, lz, SHORT_AT[1] - 1, g)
    pm = (PEN[0] + PEN[1]) // 2
    path(w, pm, pm + 1, CROSS_Z[1] + 1, PEN[2] - 1, g)                # to the pen gate
    path(w, (FARM[0] + FARM[1]) // 2, (FARM[0] + FARM[1]) // 2, CROSS_Z[1] + 1, FARM[2] - 1, g)
    out['short'] = tall_house(w, SHORT_AT[0], SHORT_AT[1], g, PAL_SHORT, K.SHORT)
    K.garden(w, *FARM, g)
    pen(w, *PEN, g)
    out['leanto'] = lean_to_x(w, *LEANTO, g)
    return out


# ================================================================ gaps
def rgap(p, q):
    """Clear rows between two boxes (x0, x1, z0, z1): the larger axis gap
    (negative if they overlap)."""
    return max(q[0] - p[1] - 1, p[0] - q[1] - 1, q[2] - p[3] - 1, p[2] - q[3] - 1)


def check_gaps(st):
    """Assert the sheet's gaps hold for the placed buildings; returns the
    measured values."""
    a = st['a']
    ring = st.get('big', st['ring']) if st['which'] == 'c' else st['ring']
    towers = list(a['towers'].values()) + list(st.get('new', {}).values())
    builds = {'tall': a['tall']['box'], 'hall': a['hall']['box'],
              'chapel': a['chapel']['box']}
    yards = {}
    if st['which'] == 'c':
        builds['short'] = st['short']['box']
        yards = {'farm': FARM, 'pen': PEN}
    m = {}
    names = list(builds)
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            m[p + '-' + q] = rgap(builds[p], builds[q])
            assert m[p + '-' + q] >= GAP_BUILD, (p, q, m[p + '-' + q])
    gate = a['gate']['box']
    for p, b in builds.items():
        assert rgap(b, gate) >= GAP_BUILD, (p, 'gate', rgap(b, gate))
    # main route: gate passage straight back to the hall door, 6+ either side
    gx0 = ring.X0 + GATE_CELL * CELL + GATE_PASSAGE[0]
    route = (gx0, gx0 + 2, gate[3] + 1, a['hall']['box'][2] - 1)
    m['route'] = a['hall']['box'][2] - gate[3] - 1
    assert m['route'] >= GAP_ROUTE
    left = [b for b in builds.values() if b[1] < route[0] and b[3] >= route[2]]
    right = [b for b in builds.values() if b[0] > route[1] and b[3] >= route[2]]
    for p in left:
        for q in right:
            assert rgap(p, q) >= GAP_ROUTE, (p, q)
            m['route-sides'] = min(m.get('route-sides', 99), rgap(p, q))
    # wall: 2 from the inner faces, and 2 from every tower (its proud row)
    ix0, ix1, iz0, iz1 = ring.inner()
    for p, b in list(builds.items()):
        d = min(b[0] - ix0, ix1 - b[1], b[2] - iz0, iz1 - b[3])
        m[p + '-wall'] = d
        assert d >= GAP_WALL, (p, d)
        for t in towers:
            assert rgap(b, t['box']) >= GAP_WALL, (p, t['c'], rgap(b, t['box']))
            for lx, lz in t['lane']:                       # 3 clear in front of tower doors
                assert not (b[0] <= lx <= b[1] and b[2] <= lz <= b[3])
    for y, b in yards.items():
        for p, q in builds.items():
            assert rgap(b, q) >= YARD_GAP, (y, p, rgap(b, q))
        for t in towers:
            for lx, lz in t['lane']:
                assert not (b[0] <= lx <= b[1] and b[2] <= lz <= b[3])
    if st['which'] == 'c':
        lb = st['leanto']['box']
        for t in towers:
            for lx, lz in t['lane']:
                assert not (lb[0] <= lx <= lb[1] and lb[2] <= lz <= lb[3])
        assert st['leanto']['top'] < G + WALK_UP
        for p, b in builds.items():
            assert rgap(lb, b) >= GAP_BUILD, ('leanto', p, rgap(lb, b))
        m['pen-short'] = rgap(PEN, builds['short'])
    # towers: at most 48 between them along every side
    xs = sorted({t['box'][0] for t in towers})
    for p, q in zip(xs, xs[1:]):
        assert q - p <= MAX_TOWER_GAP, (p, q)
    return m


def gap_marks(w, st, g=G):
    """Coloured strips on the ground that measure the gaps: orange = 4
    between buildings, magenta = 2 to the wall, red = 6+ on the gate route,
    light blue = 2 from a yard to a building."""
    a = st['a']
    ring = st['big'] if st['which'] == 'c' else st['ring']
    ix0, ix1, iz0, iz1 = ring.inner()
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    cx0, cx1, cz0, cz1 = a['chapel']['box']
    zo = (max(tz0, hz0), min(tz1, hz1))
    for x in range(tx1 + 1, hx0):                 # tall | hall, where they face each other
        for z in range(zo[0], zo[1] + 1):
            w.put(x, g - 1, z, 'orange_concrete')
    zt = tz0 + 4
    for x in range(ix0, tx0):
        w.put(x, g - 1, zt, 'magenta_concrete')
    xh = hx0 + 4
    for z in range(hz1 + 1, iz1 + 1):
        w.put(xh, g - 1, z, 'magenta_concrete')
    gate = a['gate']['box']
    rx = st['ring'].X0 + GATE_CELL * CELL + GATE_PASSAGE[0] - 1
    for z in range(gate[3] + 1, hz0):
        w.put(rx, g - 1, z, 'red_concrete')
    zc = cz0 + 4
    if st['which'] != 'c':                        # chapel | old right curtain
        for x in range(cx1 + 1, st['ring'].inner()[1] + 1):
            w.put(x, g - 1, zc, 'magenta_concrete')
    out = dict(zt=zt, xh=xh, rx=rx, zo=zo, gate_back=gate[3], zc=zc)
    if st['which'] == 'c':
        sx0, sx1, sz0, sz1 = st['short']['box']
        zs = sz0 + 3
        for x in range(sx1 + 1, ix1 + 1):
            w.put(x, g - 1, zs, 'magenta_concrete')
        xb = sx0 + 5
        for z in range(PEN[3] + 1, sz0):
            w.put(xb, g - 1, z, 'light_blue_concrete')
        out.update(zs=zs, xb=xb, zb=(PEN[3] + 1 + sz0) / 2)
    return out


# ================================================================ render 1: growth
def growth():
    """Stages (a), (b), (c) with the same camera and scale, stacked on one
    sheet, plus the three single images."""
    g = G
    W = G + WALK_UP
    # (a)
    w = World()
    st = stage(w, 'a')
    m = check_gaps(st)
    K.weather(w)
    gm = gap_marks(w, st)
    a, r = st['a'], st['ring']
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    cx0, cx1, cz0, cz1 = a['chapel']['box']
    fl = a['towers']['FL']
    gx = r.X0 + GATE_CELL * CELL + GATE_PASSAGE[0] + 1
    labels = [
        L('Corner tower 8 x 8 at local -3..4: 3 out, row 4 proud inside',
          (r.X1 + 3.5, g + 9, r.Z0 - 3), 'right'),
        L('Curtain 4 thick: parapet + merlons, walk 2 wide at g+6, inner railing',
          (r.X1 - 1, W, 30), 'right'),
        L('Corner tower ground door in its proud inner corner (1 wide)',
          (fl['door'][0] + 1, g + 1, fl['door'][1] + 0.5), 'left'),
        L('Gatehouse in the middle front cell: passage local 6..8',
          (gx + 0.5, g + 4.5, r.Z0 - 1), 'left'),
        L('Gap >= 2 to the wall (magenta)', (cx1 + 2, g, gm['zc'] + 0.5), 'right'),
        L('Tall tower house (light)', (tx0, a['tall']['top'] - 3, tz0 + 4), 'left'),
        L('Gap >= 4 between buildings (orange)', ((tx1 + hx0 + 1) / 2, g, sum(gm['zo']) / 2 + 0.5),
          'left'),
        L('Great hall (dark), buttresses, end-on to the gate', (hx0 + 4, a['hall']['top'] + 2, hz1 - 2),
          'right'),
        L('Chapel (bell tower + nave)', (cx1 - 3, g + 23, cz0 + 3), 'right'),
        L('Well, square and paths', (WELL_AT[0] + 1.5, g + 3, WELL_AT[1] + 1.5), 'left'),
        L('Gap >= 6 on the route from the gate (red)', (gm['rx'] + 0.5, g, hz0 - 3.5), 'right'),
    ]
    render(w, iso(**GROWTH_CAMERA), f'{OUT}/outer_wall_growth_a.png',
           title='(a) First ring: 3 x 3 cells (48 x 48), corner towers only',
           labels=labels, scale=GROWTH_SCALE)
    print('gaps (a):', m)
    # (b)
    w = World()
    st = stage(w, 'b')
    check_gaps(st)
    K.weather(w)
    gap_marks(w, st)
    a, r, big = st['a'], st['ring'], st['big']
    (ox0, ox1), (oz0, oz1) = st['old']
    ofr = a['towers']['FR']['box']
    labels = [
        L('Old curtain, removed next (it still closes the ring)',
          (ox0 + 1, W, (oz0 + oz1) / 2 + 6), 'left'),
        L('Lengthened sides: curtain built on from the old corner towers',
          (r.X1 + 14.5, W + 1, big.Z0), 'right'),
        L('New far side + new corner towers, built first', (big.X1 - 0.5, W, 30), 'right'),
        L('Walk door cut in the old tower\'s outer face', (ofr[1] + 0.5, W + 1.5, big.Z0 + 1.5),
          'right'),
        L('Corner tower with slate spire (variety)', (big.X1 - 0.5, g + 15, big.Z1 + 0.5), 'right'),
        L('Gatehouse', (r.X0 + GATE_CELL * CELL + 7.5, g + 8, r.Z0 - 1), 'left'),
    ]
    render(w, iso(**GROWTH_CAMERA), f'{OUT}/outer_wall_growth_b.png',
           title='(b) Right side pushed out 32: new sides built, old curtain still standing',
           labels=labels, scale=GROWTH_SCALE)
    # (c)
    w = World()
    st = stage(w, 'c')
    mc = check_gaps(st)
    K.weather(w)
    gm = gap_marks(w, st)
    a, r, big = st['a'], st['ring'], st['big']
    (ox0, ox1), (oz0, oz1) = st['old']
    ofr = a['towers']['FR']['box']
    obr = a['towers']['BR']['box']
    sx0, sx1, sz0, sz1 = st['short']['box']
    lb = st['leanto']['box']
    labels = [
        L('Old curtain removed (gravel strip)', (ox0 + 1.5, g, (oz0 + oz1) / 2 + 4), 'left'),
        L('Old corner tower, now a mid-wall tower (48 | 32)', (ofr[0] + 0.5, g + 9, ofr[2] + 1),
          'left'),
        L('Old back corner tower: its proud row now juts on both sides',
          ((obr[0] + obr[1]) / 2 + 0.5, g + 2, obr[2]), 'right'),
        L('Short tower house (dark colourway)', (sx1 + 0.5, g + 14, sz0 + 3), 'right'),
        L('Gap >= 2 to the wall (magenta)', (sx1 + 2.5, g, gm['zs'] + 0.5), 'right'),
        L('Farm plot: wheat rows + water channel', ((FARM[0] + FARM[1]) / 2 - 2, g, FARM[3] - 2),
          'left'),
        L('Gap >= 2 pen to building (blue)', (gm['xb'] + 0.5, g, gm['zb']), 'right'),
        L('Animal pen: fence on stone-brick kerb', ((PEN[0] + PEN[1]) / 2 + 0.5, g + 1.5, PEN[2]),
          'left'),
        L('Lean-to against the curtain, roof under the walk', (lb[0] + 1, g + 4, (lb[2] + lb[3]) / 2 + 0.5), 'right'),
    ]
    render(w, iso(**GROWTH_CAMERA), f'{OUT}/outer_wall_growth_c.png',
           title='(c) Old curtain removed: 5 x 3 cells (80 x 48), every tower kept',
           labels=labels, scale=GROWTH_SCALE)
    print('gaps (c):', mc)
    sheet([f'{OUT}/outer_wall_growth_{s}.png' for s in 'abc'], f'{OUT}/outer_wall_growth.png',
          'Outer wall growth: push one side out 32, keep every tower (same camera and scale)',
          'g = ground walking level. All sizes are proposals (rules sheet v5).')


def sheet(paths, out, title, note):
    """Stack images on one sheet (left-aligned), with a title and a note."""
    from PIL import Image, ImageDraw
    from blockrender.render import BG, INK, font
    ims = [Image.open(p).convert('RGB') for p in paths]
    gap, m = 30, 48
    ft, fn = font(34), font(22, bold=False)
    W = max(i.width for i in ims) + 2 * m
    top = m + 60
    H = top + sum(i.height for i in ims) + gap * (len(ims) - 1) + 50 + m
    sh = Image.new('RGB', (W, H), BG)
    y = top
    for im in ims:
        sh.paste(im, (m + (W - 2 * m - im.width) // 2, y))
        y += im.height + gap
    d = ImageDraw.Draw(sh)
    d.text((m, m), title, font=ft, fill=INK)
    d.text((m, H - m - 22), note, font=fn, fill=(70, 70, 78))
    sh.save(out)
    print(f'wrote {out}  {W}x{H}')


# ================================================================ render 3: plan
def zones(ring, towers):
    """Building-zone (x, z) blocks: per cell, inner sides local 2..13, wall
    sides from local 6; minus 2 round every tower (its proud row)."""
    out = set()
    for i in range(ring.nx):
        for j in range(ring.nz):
            cx0, cz0 = ring.X0 + i * CELL, ring.Z0 + j * CELL
            lo_x = ZONE_WALL_FROM if i == 0 else ZONE_INNER[0]
            hi_x = CELL - 1 - ZONE_WALL_FROM if i == ring.nx - 1 else ZONE_INNER[1]
            lo_z = ZONE_WALL_FROM if j == 0 else ZONE_INNER[0]
            hi_z = CELL - 1 - ZONE_WALL_FROM if j == ring.nz - 1 else ZONE_INNER[1]
            for x in range(cx0 + lo_x, cx0 + hi_x + 1):
                for z in range(cz0 + lo_z, cz0 + hi_z + 1):
                    if all(rgap((x, x, z, z), t['box']) >= GAP_WALL for t in towers):
                        out.add((x, z))
    return out


def plan():
    g = G
    w = World()
    st = stage(w, 'c')
    a, r, big = st['a'], st['ring'], st['big']
    towers = list(a['towers'].values()) + list(st['new'].values())
    for x, z in zones(big, towers):
        bk = w.get(x, g - 1, z)
        if bk is not None and bk.name in ('grass_block', 'dirt_path', 'dirt', 'gravel'):
            w.put(x, g - 1, z, 'yellow_concrete')
    # cell seams: the two rows either side of every seam, on open ground
    for x in range(big.X0 - 4 - MARGIN, big.X1 + 5 + MARGIN):
        for z in range(big.Z0 - 4 - MARGIN, big.Z1 + 5 + MARGIN):
            if (x % CELL in (0, CELL - 1)) or (z % CELL in (0, CELL - 1)):
                bk = w.get(x, g - 1, z)
                if bk is not None and bk.name in ('grass_block', 'dirt_path', 'yellow_concrete',
                                                  'gravel'):
                    w.put(x, g - 1, z, 'white_concrete')
    m = gap_marks(w, st)
    for t in towers:
        for x, z in t['lane']:
            w.put(x, g - 1, z, 'lime_concrete')               # 3 clear in front of tower doors
    cut = w.clipped(y=(None, g + 1))
    # the first ring's outline, dashed (2 on, 2 off), drawn above the cut
    for x, z in K.perimeter(r.X0, r.X1, r.Z0, r.Z1):
        if (x + z) % 4 < 2:
            cut.put(x, g + 3, z, K.SLATE)
    tx0, tx1, tz0, tz1 = a['tall']['box']
    hx0, hx1, hz0, hz1 = a['hall']['box']
    cx0, cx1, cz0, cz1 = a['chapel']['box']
    sx0, sx1, sz0, sz1 = st['short']['box']
    (ox0, ox1), (oz0, oz1) = st['old']
    ofr = a['towers']['FR']['box']
    gx = r.X0 + GATE_CELL * CELL + GATE_PASSAGE[0] + 1
    lb = st['leanto']['box']
    y = g + 3
    labels = [
        L('Cell seams every 16 (white)', (r.X0 + CELL - 0.5, g, r.Z0 - 9), 'left'),
        L('First ring 3 x 3 (48 x 48), dashed', (r.X0 + 0.5, y, r.Z0 + 20.5), 'left'),
        L('Corner tower 8 x 8 at local -3..4', (r.X0 - 2, y, r.Z1 + 2), 'left'),
        L('Tower ground door: keep 3 clear (lime)',
          (a['towers']['BL']['lane'][1][0] + 0.5, g, a['towers']['BL']['lane'][1][1] + 0.5), 'left'),
        L('Gap 2 to the wall (magenta)', (r.X0 + 5, g, m['zt'] + 0.5), 'left'),
        L('Tall tower house 8 x 10', (tx0 + 4, y, tz0 + 2), 'left'),
        L('Gap 4 between buildings (orange)', (tx1 + 2.5, g, m['zo'][1] - 0.5), 'left'),
        L('Building zone (yellow): local 6 on wall sides, 2..13 inside, 2 off towers',
          (r.X0 + 10, g, r.Z0 + 9), 'left'),
        L('Gap 6+ on the route from the gate (red)', (m['rx'] + 0.5, g, m['gate_back'] + 9), 'left'),
        L('Gatehouse: passage local 6..8', (gx + 0.5, y, r.Z0), 'left'),
        L('Great hall 8 x 13 + buttresses', (hx0 + 5, y, hz1 - 3), 'left'),
        L('Chapel', (cx0 + 4, y, cz1 - 3), 'left'),
        L('Old curtain removed (gravel)', (ox0 + 1.5, g, oz0 + 10), 'right'),
        L('Old corner tower = mid-wall tower: 48 then 32', (ofr[0] + 3.5, y, ofr[2] + 2), 'right'),
        L('Farm plot', ((FARM[0] + FARM[1]) / 2, g, FARM[2] + 0.5), 'right'),
        L('Pen 2 from buildings (blue)', (m['xb'] + 0.5, g, m['zb']), 'right'),
        L('Short tower house 8 x 8', (sx0 + 4, y, sz1 - 2), 'right'),
        L('Gap 2 to the wall (magenta)', (sx1 + 2.5, g, m['zs'] + 0.5), 'right'),
        L('Animal pen', ((PEN[0] + PEN[1]) / 2, y, PEN[2] + 1.5), 'right'),
        L('Lean-to against the far-side curtain', (lb[0] + 1.5, y, (lb[2] + lb[3]) / 2 + 0.5), 'right'),
        L('New corner tower', (big.X1 + 0.5, y, big.Z1 + 1), 'right'),
    ]
    render(cut, ortho('top'), f'{OUT}/outer_wall_plan.png',
           title='Plan of stage (c), cut at g + 1: cell seams, building zones, gaps',
           note='Dashed = the first 3 x 3 ring; its right side was pushed out 32. '
                'Towers may project outside the wall; buildings may not.',
           labels=labels, scale=PLAN_SCALE)


# ================================================================ render 2: detail
def d_seg_g(x):
    return D_G_A if x <= INT_ACROSS[0] + 1 else D_G_B


def d_ground(x, z):
    """Walking level (top of terrain) at (x, z) for the detail scene."""
    if x >= CURTAIN_T and z >= CURTAIN_T:        # inside the ward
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
    for z in range(CURTAIN_T, D_WARD_Z + 1):
        w.fill(INT_ACROSS[0] + 1, gB, z, INT_ACROSS[0] + 1, gA - 1, z, BODY)
        w.put(INT_ACROSS[0] + 1, gA, z, K.TRIM_SLAB)
    fz = (9, 10)
    K.flight(w, fz[0], fz[1], INT_ACROSS[0] + 1 + SEG_STEP, gB, gA, '-x')
    w.clear(INT_ACROSS[0] + 1, gA, fz[0], INT_ACROSS[0] + 1, gA + 2, fz[1])
    for z in fz:
        w.put(INT_ACROSS[0] + 1, gA - 1, z, K.TRIM_STAIRS, facing='-x')
    # footprint for the plinth
    foot = {}
    ring = Ring(0, 0, 2, 2, gA)
    cx0, cx1, cz0, cz1 = ring.corner_box('FL')
    ix0, ix1 = INT_ACROSS
    iz0, iz1 = INT_DEPTH
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            foot[(x, z)] = gA
    for x in range(cx1 + 1, ix0):
        for z in range(0, CURTAIN_T):
            foot[(x, z)] = gA
    for z in range(cz1 + 1, D_SIDE_RUN + 1):
        for x in range(0, CURTAIN_T):
            foot[(x, z)] = gA
    for x in range(ix0, ix1 + 1):
        for z in range(iz0, iz1 + 1):
            foot[(x, z)] = gB
    for x in range(ix1 + 1, D_FRONT_RUN + 1):
        for z in range(0, CURTAIN_T):
            foot[(x, z)] = gB
    plinth(w, foot, d_ground)
    # curtain A (front, to the interval tower), side run, curtain B (one storey lower)
    curtain(w, 'x', cx1 + 1, ix0 - 1, 0, -1, gA)
    curtain(w, 'z', cz1 + 1, D_SIDE_RUN, 0, -1, gA)
    curtain(w, 'x', ix1 + 1, D_FRONT_RUN, 0, -1, gB)
    ct = corner_tower(w, ring, 'FL', gA, door='x')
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
        L('Corner tower 8 x 8 at local -3..4, projects 3 on both faces', (-3, gA + 8, -2), 'left'),
        L('Curtain 4 thick, walk g + 6, parapet + merlons, coping', (8.5, gA + WALK_UP + 1, 0),
          'left'),
        L('Cobble foot, then plinth on the downhill field face', (9.5, gA - 1.5, 0), 'left'),
        L('Plinth batter: steps out 1 every 4 rows down', (-1.5, gA - 5.5, -4), 'left'),
        L('Interval tower 5 wide x 7 deep, projects 3', (ix1 + 0.5, gA + 9, iz0 + 1), 'right'),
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
                'tower. g = segment ground level. Proposals (rules sheet v5).',
           labels=labels, scale=DETAIL_SCALE)
    # section through the interval tower, seen from the field (ortho, ruler)
    sec = w.clipped(x=(ix0 - 7, ix1 + 7), y=(SECTION_Y0, None), z=(SECTION_Z, SECTION_Z))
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
           note='Slice z = 1 (the first walk row), looking from the field. '
                'Ruler: rows relative to segment A g.',
           labels=labels, scale=SECTION_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda v: f'{v - gA:+d}' if v != gA else 'g A')
    labels = [
        L('Corner tower ground door in its proud inner corner, faces the city',
          (ct['door'][0] + 1, gA + 1, ct['door'][1] + 0.5), 'auto'),
        L('Walk 2 wide at g + 6', (8.5, gA + WALK_UP, 2.5), 'auto'),
        L('Inner railing (stone-brick wall) on row 3', (11.5, gA + WALK_UP + 1, 4), 'auto'),
        L('Walk door 2 x 3 into the corner tower (side run)',
          (WALK_ROWS[1], gA + WALK_UP + 1.5, CORNER_LOCAL[1] + 1), 'auto'),
        L('Interval tower ground door, city side, at its g', (ix0 + 3, gB + 1, iz1 + 1), 'auto'),
        L('Walk door 2 x 3 into the interval tower at segment B walk', (ix1 + 1, gB + WALK_UP + 1.5, 1), 'auto'),
        L('City ground steps 6 with the wall (retaining wall + stair)',
          (INT_ACROSS[0] + 4, gB + 3, 10), 'auto'),
        L('Segment B walk, one storey lower', (ix1 + 6.5, gB + WALK_UP + 0.5, 2.5), 'auto'),
    ]
    render(w, iso(**DETAIL_WARD_CAMERA), f'{OUT}/outer_wall_detail_ward.png',
           title='The same corner and run from inside the city',
           note='Each tower is entered at the ground from the city and its stair is the only '
                'way up to the walk.',
           labels=labels, scale=DETAIL_SCALE)


def xs_world(thick, rail, g=G):
    """Cross-section world: a 16-long curtain along z (field at -x), city
    ground with the lane, a building wall at the zone edge (local 6), a
    person on the walk. Returns the world clipped to the slice and the
    numbers the labels need."""
    w = World()
    x_lo, x_hi = -XS_FIELD, XS_CITY
    for x in range(x_lo, x_hi + 1):
        for z in range(0, XS_LEN):
            w.fill(x, g - XS_DEPTH, z, x, g - 2, z, 'dirt')
            w.put(x, g - 1, z, 'grass_block')
    curtain(w, 'z', 0, XS_LEN - 1, 0, -1, g, thick=thick, rail=rail)
    lane = (thick, ZONE_WALL_FROM - 1)
    for x in range(lane[0], lane[1] + 1):              # the lane: a path strip
        for z in range(0, XS_LEN):
            w.put(x, g - 1, z, 'dirt_path')
    for x in range(ZONE_WALL_FROM, x_hi + 1):          # building zone (yellow, as on the plan)
        for z in range(0, XS_LEN):
            w.put(x, g - 1, z, 'yellow_concrete')
    bx = ZONE_WALL_FROM                                 # sample building: wall at the zone edge,
    for z in range(0, XS_LEN):                          # 2-thick floors under g + 6 and g + 12
        w.fill(bx, g, z, bx, g + XS_BUILD_H - 1, z, BODY)
        w.put(bx, g, z, BASE)
        for y in K.slab_rows(g, 1):
            w.fill(bx + 1, y, z, x_hi, y, z, K.FLOOR_MAT)
        for y in K.slab_rows(g, 2):
            w.fill(bx + 1, y, z, x_hi, y, z, K.FLOOR_MAT)
    walk = g + WALK_UP
    px = WALK_ROWS[0]                                   # person on the first walk row
    w.put(px, walk, XS_SLICE, 'orange_concrete')
    w.put(px, walk + 1, XS_SLICE, 'light_blue_concrete')
    cut = w.clipped(z=(XS_SLICE, XS_LEN - 1))
    return cut, dict(walk=walk, lane=lane, px=px, bx=bx)


def xs_ruler(g=G):
    return lambda v: 'g' if v == g else f'g{v - g:+d}'


def cross_section():
    """Front orthographic section through a curtain segment, v5 (4 thick),
    and the old v4 (3 thick) one beside it at the same scale."""
    g = G
    w, n = xs_world(CURTAIN_T, True, g)
    walk = n['walk']
    lab_v5 = [
        L(f'Parapet row 0: g+6, merlon g+7 (even blocks), accent-A coping',
          (PARAPET_ROW + 0.5, walk + 2.5, XS_SLICE), 'left'),
        L('Crenel coping at g+7 (odd blocks); this cut is through a crenel',
          (PARAPET_ROW + 0.5, walk + 1.5, XS_SLICE), 'left'),
        L(f'Cobble foot on the field face (row 0, at g)', (0.5, g + 0.5, XS_SLICE), 'left'),
        L(f'Solid body, {CURTAIN_T} thick (local 0..{CURTAIN_T - 1}), g .. g+5',
          (1.5, g + 3, XS_SLICE), 'left'),
        L('Field ground (outside the city)', (-XS_FIELD + 1.5, g - 0.5, XS_SLICE), 'left'),
        L(f'Walk rows {WALK_ROWS[0]}..{WALK_ROWS[1]}: 2 wide at g+6',
          (WALK_ROWS[1] + 0.5, walk, XS_SLICE), 'right'),
        L(f'Person, {XS_PERSON} tall, on the walk (head under g+8)',
          (n['px'] + 0.5, walk + 1.6, XS_SLICE), 'right'),
        L(f'Inner railing row {RAIL_ROW}: stone-brick wall block at g+6',
          (RAIL_ROW + 0.5, walk + 0.6, XS_SLICE), 'right'),
        L(f'Lane {GAP_WALL} wide (local {n["lane"][0]}..{n["lane"][1]})',
          ((n['lane'][0] + n['lane'][1]) / 2 + 0.5, g, XS_SLICE), 'right'),
        L(f'Building zone from local {ZONE_WALL_FROM}: sample building wall',
          (n['bx'] + 0.5, g + 8.5, XS_SLICE), 'right'),
        L('Building floors 2 thick (storey 6)', (n['bx'] + 2.5, g + 4.5, XS_SLICE), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/outer_wall_cross_section.png',
           title=f'Curtain cross-section (v5): {CURTAIN_T} thick, 2-wide walk, inner railing, '
                 f'{GAP_WALL} lane',
           note=f'Cut across a 16-long segment, field on the left, city on the right. '
                f'Ruler: x = wall-local row, rows from g. About '
                f'{curtain_blocks(CURTAIN_T, True)} blocks per 16-long segment.',
           labels=lab_v5, scale=XS_SCALE, ruler=True, grid=True, ruler_vfmt=xs_ruler(g))
    # the old v4 section, same scale, then both side by side
    wo, no = xs_world(OLD_CURTAIN_T, False, g)
    lab_v4 = [
        L('Parapet row 0 + merlons + coping (same)', (0.5, walk + 2.5, XS_SLICE), 'left'),
        L('Cobble foot (same)', (0.5, g + 0.5, XS_SLICE), 'left'),
        L(f'Solid body, {OLD_CURTAIN_T} thick (local 0..{OLD_CURTAIN_T - 1})',
          (1.5, g + 3, XS_SLICE), 'left'),
        L(f'Walk rows 1..2, 2 wide, NO railing: open drop to the city',
          (2.5, walk, XS_SLICE), 'right'),
        L('Person on the walk', (no['px'] + 0.5, walk + 1.6, XS_SLICE), 'right'),
        L(f'Lane {OLD_GAP_WALL} wide (local {no["lane"][0]}..{no["lane"][1]})',
          ((no['lane'][0] + no['lane'][1]) / 2 + 0.5, g, XS_SLICE), 'right'),
        L(f'Building zone from local {ZONE_WALL_FROM} (same)', (no['bx'] + 0.5, g + 8.5, XS_SLICE),
          'right'),
    ]
    render(wo, ortho('front'), f'{OUT}/_xs_old.png',
           title=f'Old (v4): {OLD_CURTAIN_T} thick, no railing, {OLD_GAP_WALL} lane',
           note=f'About {curtain_blocks(OLD_CURTAIN_T, False)} blocks per 16-long segment.',
           labels=lab_v4, scale=XS_SCALE, ruler=True, grid=True, ruler_vfmt=xs_ruler(g))
    render(w, ortho('front'), f'{OUT}/_xs_new.png',
           title=f'New (v5): {CURTAIN_T} thick, inner railing, {GAP_WALL} lane',
           note=f'About {curtain_blocks(CURTAIN_T, True)} blocks per 16-long segment. '
                f'The building line stays at local {ZONE_WALL_FROM}.',
           labels=lab_v5, scale=XS_SCALE, ruler=True, grid=True, ruler_vfmt=xs_ruler(g))
    side_by_side([f'{OUT}/_xs_old.png', f'{OUT}/_xs_new.png'],
                 f'{OUT}/outer_wall_cross_section_compare.png',
                 'Curtain cross-section: old 3-thick wall (v4) beside the new 4-thick wall (v5)',
                 'Same scale and slice. The extra row carries the inner railing; the lane '
                 f'is cut from {OLD_GAP_WALL} to {GAP_WALL}, so buildings still start at local '
                 f'{ZONE_WALL_FROM}.')
    for p in ('_xs_old', '_xs_new'):
        os.remove(f'{OUT}/{p}.png')


def curtain_blocks(thick, rail, g=G):
    """Blocks in one 16-long curtain segment."""
    w = World()
    curtain(w, 'x', 0, XS_LEN - 1, 0, -1, g, thick=thick, rail=rail)
    return len(w.blocks)


def side_by_side(paths, out, title, note):
    """Put images side by side (top-aligned) on one sheet, with a title and a note."""
    from PIL import Image, ImageDraw
    from blockrender.render import BG, INK, font
    ims = [Image.open(p).convert('RGB') for p in paths]
    gap, m = 40, 48
    ft, fn = font(34), font(22, bold=False)
    W = sum(i.width for i in ims) + gap * (len(ims) - 1) + 2 * m
    top = m + 60
    H = top + max(i.height for i in ims) + 50 + m
    sh = Image.new('RGB', (W, H), BG)
    x = m
    for im in ims:
        sh.paste(im, (x, top))
        x += im.width + gap
    d = ImageDraw.Draw(sh)
    d.text((m, m), title, font=ft, fill=INK)
    d.text((m, H - m - 22), note, font=fn, fill=(70, 70, 78))
    sh.save(out)
    print(f'wrote {out}  {W}x{H}')


def main():
    # OUTER_WALL_ONLY=cross_section,plan renders a subset (default: all)
    which = os.environ.get('OUTER_WALL_ONLY', 'growth,detail,plan,cross_section').split(',')
    for name in which:
        globals()[name]()


if __name__ == '__main__':
    main()
