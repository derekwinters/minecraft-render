"""Palespire store: the parametric builder.

A two-storey Palespire shop hall with a slender stair tower at its
front-left corner. The shop sells netherite upgrades, netherrack,
cobblestone and dirt, and copper, with two bays kept empty for goods to come
(USER: "It will sell netherite upgrades, netherrack, cobblestone and dirt,
copper. Maybe a few other things later."). Upstairs is the stockroom, with a
loading door and a hoist beam at the back.

    build_store(palette_name, with_ground)  -> (World, info)

Massing, in the palespire style (see the style README, "What makes it
Palespire"):

- The hall, 15 wide and 21 deep: 2 x 2 corner pilasters, every panel between
  them set back 1 and closed by a stepped pointed arch, an inset wall 1 more
  back holding the open windows, a stone brick plinth with a slab ledge. Three
  arched panels a long side, with lancets for the shop and the stockroom
  (twin on one side, single on the other, alternating). A steep deepslate brick gable roof (ridge front to back)
  with a small cone spire on each gable's apex.
- The front: one tall arch over a stepped pointed portal (four planes deep:
  the arch, the inset wall, the portal ring, the door ring), lancets either
  side and a quatrefoil with stairs in its corners in the gable.
- Corbelled 3 x 3 corner turrets (bartizans) with lit slits and a cone spire
  on the hall's three free corners.
- The stair tower, 7 x 7 and 47 tall to its tallest tip (about 6.7 : 1): corner
  pilasters, an arched panel with slits on every free face (a quatrefoil on the front and outer side), a
  belfry with lit slits, four corbelled corner turrets, five cone spires (one
  per turret and the tallest in the middle). A spiral stair climbs it from
  the shop to the stockroom and on to the belfry.

Coordinates (repo rules): x left -> right across the front, y up, z into the
build, z = 0 the front face plane. The ground is y = -1 (grass); the shop's
floor blocks are at y = 0 (walking surface y 1).

Sources: USER = stated by the user, COUNT = counted, ESTIMATE = a design
choice or assumption. Only the goods list is the user's; every size is an
ESTIMATE, sized after the palespire castle's proportions.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World                                    # noqa: E402
import roles                                                     # noqa: E402
import palespire_kit as K                                        # noqa: E402
from palespire_kit import OPP, pointed, spire                    # noqa: E402

# ------------------------------------------------------------------ hall
HALL_W = 15             # ESTIMATE: pilaster face to pilaster face across the front (9 inside)
HALL_D = 21             # ESTIMATE: front face to back face (15 inside)
PIER_W = 2              # ESTIMATE: corner pilasters 2 x 2, as on the castle towers
WALL_T = 3              # ESTIMATE: pilaster face, the panel (set back 1), the inset wall (set back 2)
PLINTH_H = 2            # ESTIMATE: stone brick plinth y 0-1, flush with the pilasters
LEDGE_Y = 2             # ESTIMATE: slab ledge on the plinth top, in front of the panels
PANEL_Y0 = 2            # ESTIMATE: the set-back panels start on the plinth
FLOOR_Y = 0             # ESTIMATE: shop floor blocks (walking surface y 1, one step above the grass)
UPPER_FLOOR_Y = 7       # ESTIMATE: stockroom floor blocks (6 clear rows in the shop, surface y 8)
WALL_TOP = 13           # ESTIMATE: the long walls' last row (6 clear rows in the stockroom under the eaves)
EAVE_Y = 14             # ESTIMATE: the roof's eave lip
ROOF_STEPS = (2, 1, 2, 1, 2, 1, 2, 1)   # ESTIMATE: rows climbed per block in toward the ridge (about 56 deg),
#                                         a steep gothic roof: ridge at y 26
ROOF_OVERHANG = 1       # ESTIMATE: the roof runs 1 past the gables and the long walls
SIDE_PANELS = ((2, 6), (8, 12), (14, 18))   # ESTIMATE: three 5-wide arched panels a long side (u along the face),
#                                             with 1-wide piers between them at u 7 and 13
SIDE_SPRING = 10        # ESTIMATE: outer arch jambs to y 10, head y 11 (3 wide) and 12 (apex); inner one row lower
SIDE_WINDOWS = {        # ESTIMATE: per long face, (panel offsets, (y0, y1)) of each lancet group in a panel.
    # The two faces alternate, so no window looks straight across the hall to the sky
    # through the one opposite: the right face has twin shop lancets and one tall
    # stockroom lancet, the left face one tall shop lancet and twin stockroom lancets.
    '+x': (((1, 3), (2, 5)), ((2,), (9, 11))),
    '-x': (((2,), (2, 6)), ((1, 3), (9, 10))),
}
END_PANEL = (2, 12)     # ESTIMATE: the front and back faces: one 11-wide arched panel between the pilasters
END_SPRING = 12         # ESTIMATE: jambs to y 12, apex y 17 (outer arch); inner arch one row lower
PORTAL = ((4, 10, 6), (5, 9, 5), (6, 8, 4))   # ESTIMATE: the portal's three pointed rings, (u0, u1, spring):
#                                                the frame ring on the inset wall (z 2), the door ring one back
#                                                (z 3) and the opening, 3 wide, 4 to the spring, apex y 5
FRONT_LOW_LANCETS = (3, 11)      # ESTIMATE: shop lancets either side of the portal, y 2-5
FRONT_HIGH_LANCETS = (4, 10)     # ESTIMATE: stockroom lancets either side of the portal head, y 8-11
LOW_LANCET_Y = (2, 5)
HIGH_LANCET_Y = (8, 11)
QUATREFOIL_Y = 13       # ESTIMATE: the front gable's quatrefoil, rows 1-3-3-1 (y 13-16), centred
QUATREFOIL_ROWS = (1, 3, 3, 1)
BACK_LOW_LANCETS = (4, 10)       # ESTIMATE: back wall lancets into the two future-goods bays
BACK_HIGH_LANCETS = (3, 11)      # ESTIMATE: stockroom lancets either side of the loading door, offset from the
#                                  front ones so no window looks straight through the building to the sky
LOADING_DOOR = (6, 8, 8, 10)     # ESTIMATE: x 6-8, y 8-10, apex y 11: the stockroom's loading door at the back
HOIST_Y = 12            # ESTIMATE: the hoist beam, just over the loading door's apex
HOIST_OUT = 3           # ESTIMATE: the beam reaches 3 past the back face
HOIST_CHAIN = (10, 11)  # ESTIMATE: the chain hangs 2 from the beam's end
GABLE_SPIRE = (1.0, 0)  # ESTIMATE: a small cone on each gable's apex (rows above the ridge)
GABLE_SPIRE_THIN = 1
FINIAL_H = 1

# ------------------------------------------------------------------ corner turrets (bartizans)
BARTIZAN_CORNERS = ('front-right', 'back-left', 'back-right')   # ESTIMATE: the hall's three free corners
BARTIZAN_W = 3          # as the castle's corner turrets: 3 x 3, overhanging 1 on both axes
BARTIZAN_Y = (12, 16)   # ESTIMATE: turret walls y 12-16, rising through the eaves
BARTIZAN_WIN_Y = (13, 15)   # ESTIMATE: a lit slit in each outer face
CORBEL_ROWS = 3         # as the castle: the stepped corbel hangs 3 rows under the turret
BARTIZAN_SPIRE = (1.5, 1.0, 1.0, 0)   # ESTIMATE: one round cone, tip y 23
BARTIZAN_SPIRE_THIN = 2

# ------------------------------------------------------------------ stair tower
TOWER_W = 7             # ESTIMATE: 7 x 7 at the hall's front-left corner, its front flush with the hall's
TOWER_X0 = -TOWER_W     # the tower stands against the hall's left face: x -7..-1, z 0..6
TOWER_Z0 = 0
TOWER_WALL = 2          # ESTIMATE: pilaster face and panel; a 3 x 3 well inside for the spiral stair
TOWER_PANEL = (2, 4)    # ESTIMATE: a 3-wide arched panel between the pilasters on every face
TOWER_SPRING = 26       # ESTIMATE: jambs to y 26, apex y 27
TOWER_SLIT_Y = ((5, 6), (10, 11), (15, 16), (19, 20))   # ESTIMATE: 1 x 2 open slits up the panel's middle
TOWER_QUATREFOIL_Y = 22     # ESTIMATE: a quatrefoil under the arch head, y 22-25
TOWER_QUATREFOIL_FACES = ('-z', '-x')   # ESTIMATE: the front and the outer side only, so none sees through the well
BELFRY_Y0 = 30          # ESTIMATE: the shaft is y 0-29 (belfry floor y 29); belfry walls y 30-33
BELFRY_WIN_Y = (30, 32) # ESTIMATE: one lit slit a face, 3 tall, a plain row under the eaves (as the castle)
TURRET_TOP = 34         # ESTIMATE: corner turrets y 30-34, overhanging 1 on both axes
TURRET_WIN_Y = (31, 33) # ESTIMATE: a lit slit in each turret's outer faces
TOWER_EAVE_Y = 34       # ESTIMATE: deepslate brick eave band and roof deck
TOWER_CORNER_SPIRE = (2.3, 1.5, 1.0, 0)        # ESTIMATE: one round cone on each turret, tip y 41
TOWER_CORNER_SPIRE_THIN = 2
TOWER_BODY = (35, 37)   # ESTIMATE: a 3 x 3 stone body under the middle spire
TOWER_MID_SPIRE = (2.3, 1.5, 1.5, 1.0, 0, 0)   # ESTIMATE: the tallest spire, tip y 46
TOWER_MID_SPIRE_THIN = 2

# ------------------------------------------------------------------ the shop
# Inside the hall: x 3..11, z 3..17. A 3-wide aisle (x 6..8) from the portal to the back wall,
# a 3-deep counter bay on each side (x 3..5 and 9..11); the shopkeeper's zone by the door (z 3..5),
# then three bays a side, each 4 long: a partition row, then 3 rows of goods behind the counter.
AISLE = (6, 8)          # ESTIMATE
FRONT_ZONE = (3, 5)     # ESTIMATE: the shopkeeper's counter (left) and a bench (right)
BAY_Z0 = 6              # ESTIMATE: first bay row
BAY_LEN = 4             # ESTIMATE: partition + 3 rows of goods
GOODS = {               # ESTIMATE: which goods line takes which bay (USER: the goods list)
    ('left', 0): 'netherite',
    ('left', 1): 'netherrack',
    ('left', 2): 'future',
    ('right', 0): 'cobble_dirt',
    ('right', 1): 'copper',
    ('right', 2): 'future',
}
GOODS_NAMES = {
    'netherite': 'Netherite upgrades',
    'netherrack': 'Netherrack',
    'cobble_dirt': 'Cobblestone and dirt',
    'copper': 'Copper',
    'future': 'Future goods',
}
PARTITION_H = 2         # ESTIMATE: the low stone brick walls between bays
COPPER_COLUMN_Z = 1     # ESTIMATE: the patina column (the four oxidation stages stacked) in the copper bay's middle row
LANTERN_Z = (5, 9, 13, 16)  # ESTIMATE: lanterns hung over the aisle
HATCH = (7, 16)         # ESTIMATE: the goods hatch in the stockroom floor, over the aisle's end
TIE_BEAM_Z = (7, 13)    # ESTIMATE: spruce tie beams across the stockroom at the eaves
TIE_BEAM_Y = 14

# ------------------------------------------------------------------ plot
GROUND_MARGIN = 4       # ESTIMATE: grass round the build
SEED = 11               # weathering and growth randomness

INSIDE = (3, HALL_W - 4, 3, HALL_D - 4)     # x0, x1, z0, z1 of the hall's inside


# ------------------------------------------------------------------ helpers
def fmap(x0, z0, x1, z1, face, u, d):
    """(x, z) of a cell on a face of the box x0..x1, z0..z1: u runs across the
    face from the left as seen from outside, d is the depth into the wall
    (0 = the pilasters' face, -1 = one block outside it)."""
    if face == '-z':
        return x0 + u, z0 + d
    if face == '+z':
        return x1 - u, z1 - d
    if face == '-x':
        return x0 + d, z1 - u
    return x1 - d, z0 + u


def face_dir(face, side):
    """World direction of +u (side 1) or -u (side -1) along a face."""
    d = {'-z': '+x', '+z': '-x', '-x': '-z', '+x': '+z'}[face]
    return d if side > 0 else OPP[d]


def quatrefoil(u_mid, y0, rows=QUATREFOIL_ROWS):
    """(open cells, corner-stair cells) of a quatrefoil centred on u_mid: the
    stairs sit beside each narrow row, over or under the wider row next to it,
    as on the castle towers."""
    open_ = []
    stairs = []
    for i, width in enumerate(rows):
        h = width // 2
        open_ += [(u, y0 + i) for u in range(u_mid - h, u_mid + h + 1)]
        for j, half in ((i - 1, 'top'), (i + 1, 'bottom')):
            if 0 <= j < len(rows) and rows[j] > width:
                for k in range(h + 1, rows[j] // 2 + 1):
                    stairs += [(u_mid - k, y0 + i, half, -1), (u_mid + k, y0 + i, half, 1)]
    return open_, stairs


def roof_top(k):
    """Top row of the roof k blocks in from the eave lip."""
    return EAVE_Y + sum(ROOF_STEPS[:k])


RIDGE_Y = roof_top(len(ROOF_STEPS))


def corbelled_turret(w, P, cx, cz, sx, sz, y0, y1, win_y, rows=CORBEL_ROWS):
    """A 3 x 3 turret centred on the corner cell (cx, cz), overhanging 1 toward
    (sx, sz), y0..y1, with a lit slit in its two outer faces and a stepped
    corbel hanging `rows` rows under the overhang (the castle's bartizan)."""
    w.fill(cx - 1, y0, cz - 1, cx + 1, y1, cz + 1, P['wall'])
    for y in range(win_y[0], win_y[1] + 1):
        w.put(cx + sx, y, cz, P['window_lit'])
        w.put(cx, y, cz + sz, P['window_lit'])
    fx = '+z' if sz < 0 else '-z'          # the outer row's corbel stairs face back toward the wall
    fz = '+x' if sx < 0 else '-x'
    for i in range(3):                    # i: cells in from the corner
        n = rows - i
        for k in range(n):
            y = y0 - 1 - k
            low = k == n - 1
            for (x, z, f) in ((cx + sx - sx * i, cz + sz, fx), (cx + sx, cz + sz - sz * i, fz)):
                if low:
                    w.put(x, y, z, P['corbel'], facing=f, half='top')
                else:
                    w.put(x, y, z, P['corbel_block'])


# ------------------------------------------------------------------ the hall
def carve_face(w, P, box, face, panels, spring, skip=()):
    """Pilasters stay; each panel (u0, u1) is set back 1 under a pointed arch
    (a stone brick frame ring shows round the head) and its inset wall 1 more
    under an arch one row lower, over a plinth with a slab ledge."""
    def at(u, d):
        return fmap(*box, face, u, d)
    for i, (u0, u1) in enumerate(panels):
        if i in skip:
            continue
        outer = pointed(u0, u1, PANEL_Y0, spring)
        inner = pointed(u0, u1, PANEL_Y0, spring - 1)
        for u, y in outer:
            x, z = at(u, 0)
            w.remove(x, y, z)
            x, z = at(u, 1)
            w.put(x, y, z, P['frame'])
        for u, y in inner:
            x, z = at(u, 1)
            w.remove(x, y, z)
            x, z = at(u, 2)
            w.put(x, y, z, P['wall'])
        for u in range(u0, u1 + 1):
            for y in range(PLINTH_H):
                x, z = at(u, 0)
                w.put(x, y, z, P['base'])
            x, z = at(u, 0)
            w.put(x, LEDGE_Y, z, P['ledge'], half='bottom')


def open_cells(w, box, face, cells, d=2):
    for u, y in cells:
        x, z = fmap(*box, face, u, d)
        w.remove(x, y, z)


def build_hall(w, P):
    x0, z0, x1, z1 = 0, 0, HALL_W - 1, HALL_D - 1
    box = (x0, z0, x1, z1)
    ix0, ix1, iz0, iz1 = INSIDE
    # the shell: long walls to WALL_TOP, the gable ends up under the roof
    w.fill(x0, 0, z0, x1, WALL_TOP, z1, P['wall'])
    w.clear(ix0, FLOOR_Y + 1, iz0, ix1, WALL_TOP, iz1)
    for x in range(x0, x1 + 1):
        k = min(x - (x0 - ROOF_OVERHANG), (x1 + ROOF_OVERHANG) - x)
        top = roof_top(k - 1) - 1 if k >= 1 else EAVE_Y - 1
        for zs in ((z0, z0 + WALL_T - 1), (z1 - WALL_T + 1, z1)):
            if top >= EAVE_Y:
                w.fill(x, EAVE_Y, zs[0], x, top, zs[1], P['wall'])
    # long faces: three arched panels each; behind the tower the left face's front panel stays solid
    carve_face(w, P, box, '+x', SIDE_PANELS, SIDE_SPRING)
    carve_face(w, P, box, '-x', SIDE_PANELS, SIDE_SPRING, skip=(2,))
    for face, skip in (('+x', ()), ('-x', (2,))):
        for i, (u0, u1) in enumerate(SIDE_PANELS):
            if i in skip:
                continue
            for offs, (ya, yb) in SIDE_WINDOWS[face]:
                open_cells(w, box, face, [(u0 + o, y) for o in offs for y in range(ya, yb + 1)])
    # front and back: one tall arch each
    for face in ('-z', '+z'):
        carve_face(w, P, box, face, (END_PANEL,), END_SPRING)
    qa, qs = quatrefoil(HALL_W // 2, QUATREFOIL_Y)       # the front gable only: the back has the hoist
    open_cells(w, box, '-z', qa)
    for u, y, half, side in qs:
        x, z = fmap(*box, '-z', u, 2)
        w.put(x, y, z, P['wall_stairs'], facing=face_dir('-z', side), half=half)
    # front: lancets and the stepped portal
    open_cells(w, box, '-z', [(u, y) for u in FRONT_LOW_LANCETS for y in range(LOW_LANCET_Y[0], LOW_LANCET_Y[1] + 1)])
    open_cells(w, box, '-z', [(u, y) for u in FRONT_HIGH_LANCETS for y in range(HIGH_LANCET_Y[0], HIGH_LANCET_Y[1] + 1)])
    ring1, ring2, opening = (set(pointed(a, b, 1, s)) for a, b, s in PORTAL)
    for u, y in ring1:                       # cut through the plinth and the frame layer down to the threshold
        for d in (0, 1):
            w.remove(*_xyz(box, '-z', u, y, d))
        w.put(*_xyz(box, '-z', u, y, 2), P['frame'])
    for u, y in ring2:
        w.remove(*_xyz(box, '-z', u, y, 2))
        w.put(*_xyz(box, '-z', u, y, 3), P['frame'])
    for u, y in opening:
        w.remove(*_xyz(box, '-z', u, y, 3))
    a, b, _ = PORTAL[0]
    for x in range(a, b + 1):                # the threshold and a step up from the grass
        for z in range(z0, z0 + WALL_T + 1):
            w.put(x, FLOOR_Y, z, P['threshold'])
    for x in range(a + 1, b):
        w.put(x, FLOOR_Y, z0 - 1, P['step'], facing='+z')
    w.put(HALL_W // 2, max(y for _, y in ring2), z0 + 2, P['sign'], facing='-z')
    # back: lancets into the future bays, the loading door, the hoist
    open_cells(w, box, '+z', [(HALL_W - 1 - u, y) for u in BACK_LOW_LANCETS for y in range(LOW_LANCET_Y[0], LOW_LANCET_Y[1] + 1)])
    open_cells(w, box, '+z', [(HALL_W - 1 - u, y) for u in BACK_HIGH_LANCETS for y in range(HIGH_LANCET_Y[0], HIGH_LANCET_Y[1] + 1)])
    la, lb, ly0, lspring = LOADING_DOOR
    for x, y in pointed(la, lb, ly0, lspring):
        for z in range(z1 - WALL_T + 1, z1 + 1):
            w.remove(x, y, z)
    for x in range(la, lb + 1):              # landing for the hoisted goods, and a rail across the door
        for z in range(z1 - WALL_T + 1, z1 + 1):
            w.put(x, UPPER_FLOOR_Y, z, P['frame'])
        w.put(x, UPPER_FLOOR_Y + 1, z1 - WALL_T + 1, P['loading_gate'], facing='+z')
    hx = HALL_W // 2
    for z in range(z1 - 1, z1 + HOIST_OUT + 1):
        w.put(hx, HOIST_Y, z, P['beam'], axis='z')
    for y in range(HOIST_CHAIN[0], HOIST_CHAIN[1] + 1):
        w.put(hx, y, z1 + HOIST_OUT, P['hoist_chain'])
    # the roof: steep deepslate brick gable, ridge front to back
    for x in range(x0 - ROOF_OVERHANG, x1 + ROOF_OVERHANG + 1):
        k = min(x - (x0 - ROOF_OVERHANG), (x1 + ROOF_OVERHANG) - x)
        top = roof_top(k)
        lo = roof_top(k - 1) if k >= 1 else top
        for z in range(z0 - ROOF_OVERHANG, z1 + ROOF_OVERHANG + 1):
            for y in range(lo, top):
                w.put(x, y, z, P['roof'])
            if k == len(ROOF_STEPS):
                w.put(x, top, z, P['roof'])
            else:
                w.put(x, top, z, P['roof_stairs'], facing='+x' if x < hx else '-x', half='bottom')
    gable_tips = [spire(w, hx, zz, RIDGE_Y + 1, GABLE_SPIRE, P, GABLE_SPIRE_THIN, FINIAL_H)
                  for zz in (z0, z1)]
    # corner turrets on the free corners
    corners = {'front-right': (x1, z0, 1, -1), 'back-right': (x1, z1, 1, 1),
               'front-left': (x0, z0, -1, -1), 'back-left': (x0, z1, -1, 1)}
    bart = []
    for name in BARTIZAN_CORNERS:
        cx, cz, sx, sz = corners[name]
        corbelled_turret(w, P, cx, cz, sx, sz, BARTIZAN_Y[0], BARTIZAN_Y[1], BARTIZAN_WIN_Y)
        bart.append(spire(w, cx, cz, BARTIZAN_Y[1] + 1, BARTIZAN_SPIRE, P, BARTIZAN_SPIRE_THIN, FINIAL_H))
    # floors and the tie beams
    w.fill(ix0, FLOOR_Y, iz0, ix1, FLOOR_Y, iz1, P['shop_floor'])
    w.fill(ix0, UPPER_FLOOR_Y, iz0, ix1, UPPER_FLOOR_Y, iz1, P['floor'])
    w.put(HATCH[0], UPPER_FLOOR_Y, HATCH[1], P['hatch'], half='top')
    for z in TIE_BEAM_Z:
        for x in range(ix0 - 1, ix1 + 2):
            w.put(x, TIE_BEAM_Y, z, P['beam'], axis='x')
    return {'ridge': RIDGE_Y, 'gable_tip': max(gable_tips), 'bartizan_tip': max(bart)}


def _xyz(box, face, u, y, d):
    x, z = fmap(*box, face, u, d)
    return x, y, z


# ------------------------------------------------------------------ the shop fittings
def bay_rows(i):
    z0 = BAY_Z0 + i * BAY_LEN
    return z0, [z0 + 1, z0 + 2, z0 + 3]


def build_shop(w, P):
    ix0, ix1, iz0, iz1 = INSIDE
    fy = FLOOR_Y + 1
    sides = {'left': (ix0, ix0 + 1, AISLE[0] - 1, '-x', -1), 'right': (ix1, ix1 - 1, AISLE[1] + 1, '+x', 1)}
    bays = {}
    for side, (wall_x, mid_x, ctr_x, back, s) in sides.items():
        for i in range(3):
            z0, rows = bay_rows(i)
            for x in (wall_x, mid_x):                       # the partition, then the counter end
                for y in range(fy, fy + PARTITION_H):
                    w.put(x, y, z0, P['partition'])
            w.put(ctr_x, fy, z0, P['counter_end'])
            for z in rows:
                w.put(ctr_x, fy, z, P['counter'], facing=back, half='top')
            bays[(side, i)] = {'goods': GOODS[(side, i)], 'z0': z0, 'rows': rows,
                               'wall_x': wall_x, 'mid_x': mid_x, 'ctr_x': ctr_x}
    fr = lambda x, y, z, item=None, wall='-x': w.put(x, y, z, P['display_frame'], wall=wall,  # noqa: E731
                                                      **({'item': item} if item else {}))
    for (side, i), b in bays.items():
        g, rows, wx, mx, cx = b['goods'], b['rows'], b['wall_x'], b['mid_x'], b['ctr_x']
        wall = '-x' if side == 'left' else '+x'
        if g == 'netherite':
            w.put(wx, fy, rows[0], P['smithing'])
            w.put(wx, fy, rows[1], P['smithing'])
            w.put(wx, fy, rows[2], P['netherite'])
            w.put(wx, fy + 1, rows[2], P['debris'])
            fr(wx, fy + 2, rows[0], 'netherite_ingot', wall)
            fr(wx, fy + 2, rows[1], 'chestplate', wall)
            fr(wx, fy + 1, rows[0], 'sword', wall)
            fr(wx, fy + 1, rows[1], 'pickaxe', wall)
            for z, it in zip(rows, ('netherite_ingot', 'diamond', 'netherite_ingot')):
                fr(cx, fy + 1, z, it, '-y')
        elif g == 'netherrack':
            for z in rows:
                w.put(wx, fy, z, P['bulk_bin'], facing='+y')
                w.put(wx, fy + 1, z, P['bulk_bin'], facing='+y')
            w.put(mx, fy, rows[1], P['netherrack'])
            w.put(cx, fy + 1, b['z0'], P['netherrack'])        # a sample block on the counter end
        elif g == 'cobble_dirt':
            w.put(wx, fy, rows[0], P['bulk_bin'], facing='+y')
            w.put(wx, fy + 1, rows[0], P['cobble'])
            w.put(wx, fy, rows[1], P['till'], facing=OPP[wall])
            w.put(wx, fy, rows[2], P['bulk_bin'], facing='+y')
            w.put(wx, fy + 1, rows[2], P['dirt'])
            w.put(mx, fy, rows[0], P['cobble'])
            w.put(mx, fy, rows[2], P['dirt'])
            w.put(cx, fy + 1, b['z0'], P['cobble'])
        elif g == 'copper':
            cz = rows[COPPER_COLUMN_Z]
            for k in range(4):                                 # the patina column, freshest at the foot
                w.put(wx, fy + k, cz, P[f'copper_{k}'])
            w.put(wx, fy + 4, cz, P['copper_rod'])
            for z in (rows[0], rows[2]):
                w.put(wx, fy, z, P['copper_0'])
                w.put(wx, fy + 1, z, P['copper_rod'])
            w.put(cx, fy + 1, b['z0'], P['copper_3'])
        else:                                                 # future goods: empty frames, a bare bay
            for z in rows:
                fr(wx, fy + 1, z, None, wall)
            w.put(cx, fy + 1, b['z0'], P['candle'], lit=True)
    # the shopkeeper's corner by the door: counter, ledger and till; the tower door behind it
    lx = sides['left']
    for z in range(FRONT_ZONE[0] + 1, FRONT_ZONE[1] + 1):
        w.put(lx[2], fy, z, P['counter'], facing='-x', half='top')
    w.put(ix0 + 1, fy, FRONT_ZONE[0] + 1, P['ledger'], facing='+x')
    w.put(ix0, fy, FRONT_ZONE[1], P['till'], facing='+x')
    w.put(lx[2], fy + 1, FRONT_ZONE[1], P['candle'], lit=True)
    # a bench on the right by the door
    for z in range(FRONT_ZONE[0] + 1, FRONT_ZONE[1] + 1):
        w.put(ix1, fy, z, P['counter'], facing='+x')
    for z in LANTERN_Z:
        w.put(HALL_W // 2, UPPER_FLOOR_Y - 1, z, P['lantern'], hanging=True)
    # the stockroom: chests down the left wall, barrels down the right, lanterns on the barrels
    sy = UPPER_FLOOR_Y + 1
    for z in range(iz0 + 3, iz1 - 2):
        for y in (sy, sy + 1):
            w.put(ix0, y, z, P['till'], facing='+x')
            w.put(ix1, y, z, P['bulk_bin'], facing='-x')
    for z in (iz0 + 5, iz1 - 5):
        w.put(ix1, sy + 2, z, P['lantern'])
    for x in range(ix0 + 1, ix0 + 3):                         # a stack of crates by the hatch
        w.put(x, sy, iz1 - 1, P['bulk_bin'], facing='+y')
    return bays


# ------------------------------------------------------------------ the stair tower
TOWER_FACES = ('-z', '+x', '+z', '-x')
SPIRAL = ((1, 1), (1, 0), (0, 0), (-1, 0), (-1, 1), (-1, 2), (0, 2), (1, 2))   # ring cells round the post,
#                                                                                 as (dx, dz) from the well's
#                                                                                 x-middle and front row


def build_tower(w, P):
    x0, z0 = TOWER_X0, TOWER_Z0
    x1, z1 = x0 + TOWER_W - 1, z0 + TOWER_W - 1
    box = (x0, z0, x1, z1)
    tw = TOWER_WALL
    top = BELFRY_Y0 - 1
    w.fill(x0, 0, z0, x1, top, z1, P['wall'])
    w.clear(x0 + tw, FLOOR_Y + 1, z0 + tw, x1 - tw, top - 1, z1 - tw)
    hall_roof = roof_top(1)                    # the hall's roof against the tower's right face
    for face in TOWER_FACES:
        y_min = hall_roof + 1 if face == '+x' else 0
        u0, u1 = TOWER_PANEL
        outer = [(u, y) for u, y in pointed(u0, u1, PANEL_Y0, TOWER_SPRING) if y >= y_min]
        inner = set(pointed(u0, u1, PANEL_Y0, TOWER_SPRING - 1))
        for u, y in outer:
            w.remove(*_xyz(box, face, u, y, 0))
            w.put(*_xyz(box, face, u, y, 1), P['wall'] if (u, y) in inner else P['frame'])
        if face != '+x':
            for u in range(u0, u1 + 1):
                for y in range(PLINTH_H):
                    w.put(*_xyz(box, face, u, y, 0), P['base'])
                w.put(*_xyz(box, face, u, LEDGE_Y, 0), P['ledge'], half='bottom')
        mid = TOWER_W // 2
        for ya, yb in TOWER_SLIT_Y:
            if ya >= y_min:
                for y in range(ya, yb + 1):
                    w.remove(*_xyz(box, face, mid, y, 1))
        if face in TOWER_QUATREFOIL_FACES and TOWER_QUATREFOIL_Y >= y_min:
            qa, qs = quatrefoil(mid, TOWER_QUATREFOIL_Y)
            for u, y in qa:
                w.remove(*_xyz(box, face, u, y, 1))
            for u, y, half, side in qs:
                w.put(*_xyz(box, face, u, y, 1), P['wall_stairs'], facing=face_dir(face, side), half=half)
    # the spiral stair round a stone post: one step a cell, 8 a turn
    wx, wz = x0 + tw + 1, z0 + tw              # the well's middle column, front row
    post = (wx, wz + 1)
    for y in range(FLOOR_Y, top):
        w.put(post[0], y, post[1], P['wall'])
    cells = []
    for k in range(1, top + 1):
        dx, dz = SPIRAL[k % 8]
        ndx, ndz = SPIRAL[(k + 1) % 8]
        x, z = wx + dx, wz + dz
        step = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(ndx - dx, ndz - dz)]
        landing = k in (UPPER_FLOOR_Y, top)
        w.put(x, k, z, P['wall'] if landing else P['tower_stair'], facing=step, half='bottom')
        cells.append((x, k, z))
    # doors: the shop (cell 0, by the post's right) and the stockroom (cell 7, one turn up, 7 higher)
    d0 = (wx + SPIRAL[0][0], wz + SPIRAL[0][1])
    d7 = (wx + SPIRAL[7][0], wz + SPIRAL[7][1])
    for (dx, dz), ys in ((d0, (FLOOR_Y + 1, FLOOR_Y + 2)), (d7, (UPPER_FLOOR_Y + 1, UPPER_FLOOR_Y + 2))):
        for x in range(dx + 1, INSIDE[0]):
            for y in ys:
                w.remove(x, y, dz)
    # belfry floor, with the stair coming up through it
    w.fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, P['floor'])
    for k in (top - 2, top - 1):
        dx, dz = SPIRAL[k % 8]
        w.remove(wx + dx, top, wz + dz)
    w.put(post[0], top, post[1], P['floor'])
    by1 = TOWER_EAVE_Y - 1
    for x, z, f in K.ring(x0, x1, z0, z1):
        for y in range(BELFRY_Y0, by1 + 1):
            w.put(x, y, z, P['wall'])
    mid = TOWER_W // 2
    for face in TOWER_FACES:
        for y in range(BELFRY_WIN_Y[0], BELFRY_WIN_Y[1] + 1):
            w.put(*_xyz(box, face, mid, y, 0), P['window_lit'])
    # eave band and the roof deck
    for face in TOWER_FACES:
        f_in = OPP[face]
        for u in range(TOWER_PANEL[0], TOWER_PANEL[1] + 1):
            w.put(*_xyz(box, face, u, TOWER_EAVE_Y, 0), P['roof'])
            w.put(*_xyz(box, face, u, TOWER_EAVE_Y, -1), P['roof_stairs'], facing=f_in, half='bottom')
            w.put(*_xyz(box, face, u, TOWER_EAVE_Y + 1, 0), P['roof_stairs'], facing=f_in, half='bottom')
    w.fill(x0 + 1, TOWER_EAVE_Y, z0 + 1, x1 - 1, TOWER_EAVE_Y, z1 - 1, P['roof'])
    # corner turrets on stepped corbels, a spire on each
    tips = []
    for cx, sx in ((x0, -1), (x1, 1)):
        for cz, sz in ((z0, -1), (z1, 1)):
            corbelled_turret(w, P, cx, cz, sx, sz, BELFRY_Y0, TURRET_TOP, TURRET_WIN_Y)
            tips.append(spire(w, cx, cz, TURRET_TOP + 1, TOWER_CORNER_SPIRE, P,
                              TOWER_CORNER_SPIRE_THIN, FINIAL_H))
    # the middle: a stone body and the tallest spire
    mx, mz = x0 + mid, z0 + mid
    w.fill(mx - 1, TOWER_BODY[0], mz - 1, mx + 1, TOWER_BODY[1], mz + 1, P['wall'])
    by = (TOWER_BODY[0] + TOWER_BODY[1]) // 2
    for x, z in ((mx, mz - 1), (mx, mz + 1), (mx - 1, mz), (mx + 1, mz)):
        w.remove(x, by, z)
    w.put(mx, by, mz, P['wall'])
    mid_tip = spire(w, mx, mz, TOWER_BODY[1] + 1, TOWER_MID_SPIRE, P, TOWER_MID_SPIRE_THIN, FINIAL_H)
    return {'x0': x0, 'x1': x1, 'z0': z0, 'z1': z1, 'corner_tip': max(tips), 'mid_tip': mid_tip,
            'shaft_top': top, 'post': post, 'door_shop': d0, 'door_stock': d7, 'stair': cells}


# ------------------------------------------------------------------ the whole store
def growth(w, P, cells):
    for x, z, hgt in cells:
        for y in range(hgt):
            if (x, y, z) not in w:
                w.put(x, y, z, P['growth'])


def build_store(palette_name=roles.DEFAULT, with_ground=True):
    """The store: hall, shop fittings and stair tower, on grass
    (with_ground=False leaves the grass out, for the 3D exports).
    Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    hall = build_hall(w, P)
    bays = build_shop(w, P)
    tower = build_tower(w, P)
    ix0, ix1, iz0, iz1 = INSIDE
    tx0, tz0 = TOWER_X0 + TOWER_WALL, TOWER_Z0 + TOWER_WALL

    def outside(x, y, z):
        in_hall = ix0 <= x <= ix1 and iz0 <= z <= iz1
        in_tower = tx0 <= x <= tx0 + 2 and tz0 <= z <= tz0 + 2
        return not (in_hall or in_tower)
    K.weather(w, palette_name, SEED, keep=outside)
    growth(w, P, [(-1, 9, 1), (-1, 15, 2), (HALL_W, 6, 1), (HALL_W, 16, 1), (TOWER_X0 - 1, 3, 1),
                  (1, -1, 1), (HALL_W - 3, -1, 1)])
    b = w.bounds()
    if with_ground:
        (bx0, _, bz0), (bx1, _, bz1) = b
        w.fill(bx0 - GROUND_MARGIN, -1, bz0 - GROUND_MARGIN, bx1 + GROUND_MARGIN, -1, bz1 + GROUND_MARGIN,
               P['ground'])
    info = {'hall': hall, 'tower': tower, 'bays': bays, 'bounds': b, 'palette': palette_name,
            'count': sum(1 for _, blk in w.items() if blk.name != P['ground'])}
    return w, info


if __name__ == '__main__':
    w, info = build_store()
    print(info['bounds'], info['count'], info['hall'], {k: v for k, v in info['tower'].items() if k != 'stair'})
