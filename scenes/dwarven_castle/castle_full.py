"""Full castle proposal: the as-built front (castle_v3, variant B) closed into a
complete plan.

The user's brief (USER): "I want to see a render of a full castle build. I want
it to extend backwards on the right and further left on the left. I will clear
out existing infrastructure on the left including the hill to be level with
entrance."

  - Front: castle_v3.build('B'), unchanged (both towers, main face, entrance,
    lavafalls). The only edit is a doorway through the entrance's back wall
    (z 8) so the doors open into the courtyard.
  - Right: an east range runs BACKWARDS (+z) from the right tower along the
    bridge / water edge, ending in the keep at the rear-right corner.
  - Left: a lower wing runs further LEFT (-x) from the left tower on ground
    levelled to the walkway, ending in a minor corner tower; a lower return
    range runs back from it to the great hall.
  - Back: the great hall closes the courtyard between the return range and
    the keep.
  - Inside: an enclosed courtyard, deepslate tiles in a polished deepslate
    border, level with the floor behind the entrance doors.

Every new dimension is a proposal and is tagged ESTIMATE through C(...); the
front keeps the tags in castle_v3.py. Rows are the user's 1-based rows: scene
y = row - 1, world Y = y + 63. Coordinates as in CLAUDE.md, ranges inclusive.

    python -m blockrender scenes/dwarven_castle/castle_full.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, render, iso, ortho, L, Style, chamfered, ring, rect  # noqa: E402
import castle_v3 as V  # noqa: E402

SOURCES = []   # (name, value, source, note)


def C(name, value, source, note=''):
    assert source in ('USER', 'COUNT', 'ESTIMATE'), source
    SOURCES.append((name, value, source, note))
    return value


row = V.row
WALL, FRAME, BASE, BRACKET, CORNICE = V.WALL, V.FRAME, V.BASE, V.BRACKET, V.CORNICE
METAL = V.METAL

# ---------------------------------------------------------------- site
FRONT_VARIANT = C('FRONT_VARIANT', 'B', 'USER', 'as-built lavafalls: start under the row 21 line')
LEFT_GROUND_Y = C('LEFT_GROUND_Y', 0, 'USER', 'left side cleared level with the entrance walkway (world Y 63)')
GROUND_X = C('GROUND_X', (-44, 30), 'ESTIMATE', 'levelled ground extent (context)')
GROUND_Z = C('GROUND_Z', (-12, 52), 'ESTIMATE', 'levelled ground extent (context)')
GATE_OPENING = C('GATE_OPENING', ((2, 5), (2, 6)), 'ESTIMATE',
                 'doorway (x, y) through the entrance back wall at z 8 into the courtyard')

# ---------------------------------------------------------------- left wing (lower, subordinate)
LEFT_WING_X = C('LEFT_WING_X', (-27, -15), 'ESTIMATE', 'wing runs 13 left from the left tower')
LEFT_WING_Z = C('LEFT_WING_Z', (0, 8), 'ESTIMATE', 'front flush with the main face (z 0), 9 deep')
LOW_TOP = C('LOW_TOP', 20, 'ESTIMATE', 'lower wings top out at the row 21 line')
LOW_LEDGES = (2, 13, 20)                   # rows 3, 14, 21: the front's lines, continued
LOW_BRACKETS = (12, 19)                    # rows 13, 20, as on the towers
LEFT_WING_COLS = C('LEFT_WING_COLS', (-21,), 'ESTIMATE', 'frame column splitting the wing into 2 bays of 5')

# ---------------------------------------------------------------- left corner tower (minor)
LCT_X = C('LCT_X', (-36, -28), 'ESTIMATE', 'minor corner tower, 9 x 9 (front towers are 11 x 11)')
LCT_Z = C('LCT_Z', (-2, 6), 'ESTIMATE', 'projects 2 in front of the wing')
MINOR_SETBACK = C('MINOR_SETBACK', 20, 'ESTIMATE', 'minor tower setback at the row 21 line')
MINOR_TOP_LEDGE = C('MINOR_TOP_LEDGE', 27, 'ESTIMATE', 'minor top ledge at row 28 = main face top line')
MINOR_CORNICE = MINOR_TOP_LEDGE + 1        # same crown sequence as the big towers, 8 rows lower
MINOR_PARAPET = MINOR_CORNICE + 1
MINOR_MERLON = MINOR_CORNICE + 2
MINOR_PILLARS = (MINOR_CORNICE + 1, MINOR_CORNICE + 3)
MINOR_GOLD = MINOR_CORNICE + 4

# ---------------------------------------------------------------- left return range
LEFT_RANGE_X = C('LEFT_RANGE_X', (-35, -29), 'ESTIMATE', '7 thick, centred on the corner tower')
LEFT_RANGE_Z = C('LEFT_RANGE_Z', (7, 33), 'ESTIMATE', 'from the corner tower back to the great hall')
LEFT_RANGE_COLS = C('LEFT_RANGE_COLS', (16, 25), 'ESTIMATE', 'frame columns: 3 bays of 8, 8, 7')

# ---------------------------------------------------------------- great hall (rear range)
HALL_X = C('HALL_X', (-35, 8), 'ESTIMATE', 'full width, return range outer face to the keep')
HALL_Z = C('HALL_Z', (34, 44), 'ESTIMATE', '11 deep')
HALL_TOP = C('HALL_TOP', 27, 'ESTIMATE', 'same height as the main face (top ledge row 28)')
HALL_COLS = C('HALL_COLS', (-27, -19, -11, -1), 'ESTIMATE',
              'frame columns; the last bay x 0..7 is centred on the entrance axis 3.5')
HALL_DOOR_X = C('HALL_DOOR_X', (3, 4), 'ESTIMATE', 'double iron doors on the entrance axis')

# ---------------------------------------------------------------- keep (rear-right, full rank)
KEEP_X = C('KEEP_X', (9, 23), 'ESTIMATE',
           '15 x 15, projects 3 past the east range; wider than the right tower so its crown '
           'does not sit 1 block beside the tower crown in the front elevation')
KEEP_Z = C('KEEP_Z', (32, 46), 'ESTIMATE', 'projects 2 past the great hall front and back')

KEEP_PILLARS = C('KEEP_PILLARS', 'side', 'ESTIMATE',
                 'keep pillars on the side chamfer cell, so in the front elevation its gold caps '
                 'stand 3 clear of the right tower caps instead of reading as pairs')

# ---------------------------------------------------------------- east range (right, backwards)
RIGHT_RANGE_X = C('RIGHT_RANGE_X', (12, 20), 'ESTIMATE', '9 thick, outer face 1 behind the right tower face')
RIGHT_RANGE_Z = C('RIGHT_RANGE_Z', (8, 31), 'ESTIMATE', 'from the right tower back to the keep (24 long)')
RIGHT_RANGE_COLS = C('RIGHT_RANGE_COLS', (16, 23), 'ESTIMATE', 'frame columns: bays of 7, 6, 7')
HIGH_TOP = V.MAIN_TOP                      # right range: same rank as the main face

# ---------------------------------------------------------------- courtyard
COURT_X = C('COURT_X', (-28, 11), 'ESTIMATE', 'between the return range and the east range')
COURT_Z = C('COURT_Z', (6, 33), 'ESTIMATE', 'behind the main face up to the great hall')
COURT_FLOOR_TOP = C('COURT_FLOOR_TOP', 2, 'ESTIMATE', 'level with the floor behind the doors (y 2)')
COURT_FLOOR = 'deepslate_tiles'
COURT_BORDER = 'polished_deepslate'

# ---------------------------------------------------------------- windows
RANGE_WINDOWS = C('RANGE_WINDOWS', ((4, 7), (10, 11), (14, 17), (21, 24)), 'ESTIMATE',
                  'tower window rows, one pair per bay')
LOW_WINDOWS = C('LOW_WINDOWS', ((4, 7), (10, 11), (14, 17)), 'ESTIMATE', 'same rows, below the row 21 line')
MINOR_UPPER_WINDOW = C('MINOR_UPPER_WINDOW', (21, 24), 'ESTIMATE', 'single, above the minor setback')
CRACK_SEED = 47

OUT = 'out'

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- massing (for junctions)
def tower_feet(xr, zr):
    lower = chamfered(xr[0], xr[1], zr[0], zr[1], V.CHAMFER)
    s = V.UPPER_STEP
    upper = chamfered(xr[0] + s, xr[1] - s, zr[0] + s, zr[1] - s, V.CHAMFER)
    return lower, upper


def build_massing():
    """(cells, y0, y1) of every mass, front included, ignoring recesses."""
    m = []
    lo, up = tower_feet(V.TOWER_X, V.TOWER_Z)
    for flip in (False, True):
        f = (lambda c: (V.CENTRE_X2 - c[0], c[1])) if flip else (lambda c: c)
        m.append(({f(c) for c in lo}, 0, V.SETBACK_Y))
        m.append(({f(c) for c in up}, V.SETBACK_Y + 1, V.CORNICE_Y))
    m.append((set(rect(*V.MAIN_X, *V.MAIN_Z)), 0, V.MAIN_TOP))
    m.append((set(rect(-1, 8, 7, 8)), 0, 13))                 # entrance block behind the face
    lo, up = tower_feet(LCT_X, LCT_Z)
    m += [(set(lo), 0, MINOR_SETBACK), (set(up), MINOR_SETBACK + 1, MINOR_CORNICE)]
    lo, up = tower_feet(KEEP_X, KEEP_Z)
    m += [(set(lo), 0, V.SETBACK_Y), (set(up), V.SETBACK_Y + 1, V.CORNICE_Y)]
    m.append((set(rect(*LEFT_WING_X, *LEFT_WING_Z)), 0, LOW_TOP))
    m.append((set(rect(*LEFT_RANGE_X, *LEFT_RANGE_Z)), 0, LOW_TOP))
    m.append((set(rect(*HALL_X, *HALL_Z)), 0, HALL_TOP))
    m.append((set(rect(*RIGHT_RANGE_X, *RIGHT_RANGE_Z)), 0, HIGH_TOP))
    return m


MASS = build_massing()


def occupied(x, y, z):
    return any(y0 <= y <= y1 and (x, z) in cells for cells, y0, y1 in MASS)


def exposed_dirs(foot, x, y, z):
    """Outward directions of a footprint cell, and those not against another mass."""
    dirs = [d for d in N4 if (x + d[0], z + d[1]) not in foot]
    return dirs, [d for d in dirs if not occupied(x + d[0], y, z + d[1])]


# ---------------------------------------------------------------- builders
def framed_mass(w, foot, y_range, ledges, brackets, cols=lambda x, z: False):
    """V.framed_section, but junctions come from the massing: faces against
    another mass stay plain wall, a cell where a face meets a mass or turns a
    corner is a frame column, and `cols` adds bay columns."""
    foot = set(foot)
    for y in range(y_range[0], y_range[1] + 1):
        w.put_cells(foot, y, WALL)
    for y in range(y_range[0], y_range[1] + 1):
        for (x, z) in ring(foot):
            dirs, exp = exposed_dirs(foot, x, y, z)
            if not exp:
                continue
            if V.BASE_Y[0] <= y <= V.BASE_Y[1]:
                w.put(x, y, z, BASE)
            elif len(dirs) >= 2 or len(exp) < len(dirs) or cols(x, z) or y in ledges:
                w.put(x, y, z, FRAME)
            else:
                dx, dz = exp[0]
                w.remove(x, y, z)
                if y in brackets:
                    w.put(x, y, z, BRACKET, facing=V.DIRN[(-dx, -dz)], half='top')


def face_free(foot, x, z, d, y_range):
    return all(not occupied(x + d[0], y, z + d[1]) for y in range(y_range[0], y_range[1] + 1))


def windows_on_face(w, foot, fixed, axis, d, bays, levels):
    """One window pair (1 wide, 1 gap) centred in each bay of a straight face.

    axis 'x': the face runs along x at z = fixed; axis 'z': along z at x = fixed.
    """
    for (a, b) in bays:
        mid = (a + b) // 2
        for c in (mid - 1, mid + 1):
            x, z = (c, fixed) if axis == 'x' else (fixed, c)
            for yr in levels:
                if face_free(foot, x, z, d, yr):
                    V.window(w, x, z, d, yr)


def bays_between(a, b, cols):
    """Panels between the end junctions a, b (frame cells) and the columns."""
    edges = [a] + list(cols) + [b]
    return [(edges[i] + 1, edges[i + 1] - 1) for i in range(len(edges) - 1)]


def range_top(w, foot, top, outer_edge):
    """Wall-walk (round 5 roof floor) inside the top ledge, merlons on the outer edge."""
    foot = set(foot)
    walk = [(x, z) for (x, z) in foot if not exposed_dirs(foot, x, top, z)[1]]
    V.paint_floor(w, walk, top)
    for i, (x, z) in enumerate(sorted(outer_edge)):
        if i % 2 == 0 and not occupied(x, top + 1, z):
            w.put(x, top + 1, z, WALL)


def build_tower(w, xr, zr, rows, faces, pairs, upper_window, pillars_on='front/back'):
    """A tower like V.build_tower, generalised: any position, any crown rows,
    windows on the listed faces ('-z', '+z', '-x', '+x')."""
    x0, x1 = xr
    z0, z1 = zr
    lower, upper = tower_feet(xr, zr)
    s = V.UPPER_STEP
    framed_mass(w, lower, (0, rows['setback']), rows['ledges'], rows['brackets'])
    framed_mass(w, upper, (rows['setback'] + 1, rows['top_ledge']), (rows['top_ledge'],),
                (rows['top_ledge'] - 1,))
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    face = {'-z': ((0, -1), lambda k, st: (k, z0 + st), cx), '+z': ((0, 1), lambda k, st: (k, z1 - st), cx),
            '-x': ((-1, 0), lambda k, st: (x0 + st, k), cz), '+x': ((1, 0), lambda k, st: (x1 - st, k), cz)}
    for f in faces:
        d, at, c = face[f]
        for (ya, yb) in pairs:
            for k in (c - 1, c + 1):
                x, z = at(k, 0)
                if face_free(lower, x, z, d, (ya, yb)):
                    V.window(w, x, z, d, (ya, yb))
        x, z = at(c, s)
        V.window(w, x, z, d, upper_window)
    # crown: deck, cornice 1 out, parapet, merlons, one gold-capped pillar per corner
    cy = rows['cornice']
    edge = ring(lower)
    w.put_cells(upper, cy, WALL)
    for (x, z) in edge:
        f = '+z' if z == z0 else '-z' if z == z1 else '+x' if x == x0 else '-x'
        w.put(x, cy, z, CORNICE, facing=f, half='top')
    w.put_cells(edge, cy + 1, WALL)
    c = V.CHAMFER
    if pillars_on == 'front/back':          # as V.PILLAR_CELLS on the front towers
        pillars = {(x0 + c, z0), (x1 - c, z0), (x0 + c, z1), (x1 - c, z1)}
    else:                                   # the chamfer cell on the side faces
        pillars = {(x0, z0 + c), (x1, z0 + c), (x0, z1 - c), (x1, z1 - c)}
    for (x, z) in edge:
        if (x, z) in pillars:
            w.fill(x, rows['pillars'][0], z, x, rows['pillars'][1], z, WALL)
            w.put(x, rows['gold'], z, METAL)
        elif (x + z) % 2 == 0:
            w.put(x, rows['merlon'], z, WALL)
    V.paint_floor(w, upper, cy)


BIG = dict(setback=V.SETBACK_Y, ledges=V.LOWER_LEDGES, brackets=V.LOWER_BRACKETS,
           top_ledge=V.UPPER_LEDGE, cornice=V.CORNICE_Y, merlon=V.MERLON_Y,
           pillars=V.PILLAR_Y, gold=V.GOLD_Y)
MINOR = dict(setback=MINOR_SETBACK, ledges=LOW_LEDGES, brackets=LOW_BRACKETS,
             top_ledge=MINOR_TOP_LEDGE, cornice=MINOR_CORNICE, merlon=MINOR_MERLON,
             pillars=MINOR_PILLARS, gold=MINOR_GOLD)


def build_additions():
    n = World()
    # towers
    build_tower(n, LCT_X, LCT_Z, MINOR, ('-z', '-x'), LOW_WINDOWS, MINOR_UPPER_WINDOW)
    build_tower(n, KEEP_X, KEEP_Z, BIG, ('-z', '+z', '+x', '-x'), V.WINDOW_PAIRS, V.UPPER_WINDOW,
                KEEP_PILLARS)

    # left wing: front (z 0) and courtyard (z 8) faces
    wx, wz = LEFT_WING_X, LEFT_WING_Z
    foot = set(rect(*wx, *wz))
    framed_mass(n, foot, (0, LOW_TOP), LOW_LEDGES, LOW_BRACKETS, lambda x, z: x in LEFT_WING_COLS)
    bays = bays_between(wx[0], wx[1], LEFT_WING_COLS)
    windows_on_face(n, foot, wz[0], 'x', (0, -1), bays, LOW_WINDOWS)
    windows_on_face(n, foot, wz[1], 'x', (0, 1), bays, LOW_WINDOWS)
    range_top(n, foot, LOW_TOP, [(x, wz[0]) for x in range(wx[0], wx[1] + 1)])

    # left return range: outer (x -35) and courtyard (x -29) faces
    lx, lz = LEFT_RANGE_X, LEFT_RANGE_Z
    foot = set(rect(*lx, *lz))
    framed_mass(n, foot, (0, LOW_TOP), LOW_LEDGES, LOW_BRACKETS, lambda x, z: z in LEFT_RANGE_COLS)
    bays = bays_between(lz[0], lz[1], LEFT_RANGE_COLS)
    windows_on_face(n, foot, lx[0], 'z', (-1, 0), bays, LOW_WINDOWS)
    windows_on_face(n, foot, lx[1], 'z', (1, 0), bays, LOW_WINDOWS)
    range_top(n, foot, LOW_TOP, [(lx[0], z) for z in range(lz[0], lz[1] + 1)])

    # east range: outer (x 20, bridge / water side) and courtyard (x 12) faces
    rx, rz = RIGHT_RANGE_X, RIGHT_RANGE_Z
    foot = set(rect(*rx, *rz))
    framed_mass(n, foot, (0, HIGH_TOP), V.LOWER_LEDGES, V.LOWER_BRACKETS,
                lambda x, z: z in RIGHT_RANGE_COLS)
    bays = bays_between(rz[0], rz[1], RIGHT_RANGE_COLS)
    windows_on_face(n, foot, rx[1], 'z', (1, 0), bays, RANGE_WINDOWS)
    windows_on_face(n, foot, rx[0], 'z', (-1, 0), bays, RANGE_WINDOWS)
    range_top(n, foot, HIGH_TOP, [(rx[1], z) for z in range(rz[0], rz[1] + 1)])

    # great hall: courtyard (z 34), rear (z 44) and left end (x -35) faces
    hx, hz = HALL_X, HALL_Z
    foot = set(rect(*hx, *hz))
    framed_mass(n, foot, (0, HALL_TOP), V.LOWER_LEDGES, V.LOWER_BRACKETS,
                lambda x, z: x in HALL_COLS)
    bays = bays_between(hx[0], hx[1], HALL_COLS)
    side_bays, door_bay = bays[:-1], bays[-1]
    for zf, d in ((hz[0], (0, -1)), (hz[1], (0, 1))):
        windows_on_face(n, foot, zf, 'x', d, side_bays, RANGE_WINDOWS)
        # door bay (8 wide, centred on 3.5): one pair, 2 apart, symmetric about the axis
        a, b = door_bay
        for x in (a + 2, b - 2):
            for yr in RANGE_WINDOWS[2:] if zf == hz[0] else RANGE_WINDOWS:
                if face_free(foot, x, zf, d, yr):
                    V.window(n, x, zf, d, yr)
    windows_on_face(n, foot, hx[0], 'z', (-1, 0), [(hz[0] + 1, hz[1] - 1)], RANGE_WINDOWS)
    # hall door: iron doors in the panel plane, polished tuff jambs and lintel in the frame plane
    d0, d1 = HALL_DOOR_X
    fy = COURT_FLOOR_TOP
    z0 = hz[0]
    for x in (d0, d1):
        n.remove(x, fy, z0 + 1); n.remove(x, fy + 1, z0 + 1)
    n.door(d0, fy, z0 + 1, 'iron_door', facing='-z', hinge='left')
    n.door(d1, fy, z0 + 1, 'iron_door', facing='-z', hinge='right')
    n.fill(d0, fy + 2, z0 + 1, d1, fy + 2, z0 + 1, 'chiseled_tuff')
    n.fill(d0 - 1, fy, z0, d0 - 1, fy + 3, z0, FRAME)
    n.fill(d1 + 1, fy, z0, d1 + 1, fy + 3, z0, FRAME)
    n.fill(d0 - 1, fy + 3, z0, d1 + 1, fy + 3, z0, FRAME)
    # hall top: wall-walk, merlons on the rear and left edges, gold-capped corner pillars
    outer = [(x, hz[1]) for x in range(hx[0] + 1, hx[1] + 1)] + \
            [(hx[0], z) for z in range(hz[0] + 1, hz[1])]
    range_top(n, foot, HALL_TOP, outer)
    for (x, z) in ((hx[0], hz[0]), (hx[0], hz[1])):
        n.fill(x, V.MAIN_END_PILLARS[0], z, x, V.MAIN_END_PILLARS[1], z, WALL)
        n.put(x, V.MAIN_END_PILLARS[1] + 1, z, METAL)

    n.replace(WALL, 'cracked_deepslate_bricks', V.CRACKED, seed=CRACK_SEED)
    return n


def build():
    w = V.build(FRONT_VARIANT)            # the as-built front, untouched
    # doorway through the entrance's back wall into the courtyard
    (gx0, gx1), (gy0, gy1) = GATE_OPENING
    w.clear(gx0, gy0, 8, gx1, gy1, 8)
    # levelled ground (the left side cleared to the walkway level)
    gy = LEFT_GROUND_Y - 1
    for x in range(GROUND_X[0], GROUND_X[1] + 1):
        for z in range(GROUND_Z[0], GROUND_Z[1] + 1):
            if w.get(x, gy, z) is None:
                w.put(x, gy, z, 'grass_block')
    n = build_additions()
    for (x, y, z), b in n.items():
        old = w.get(x, y, z)
        if old is None or old.name == 'grass_block':
            w.put(x, y, z, b.name, **b.props)
    # courtyard floor: tiles in a polished deepslate border, wherever nothing stands
    fy = COURT_FLOOR_TOP - 1
    cells = [(x, z) for x in range(COURT_X[0], COURT_X[1] + 1)
             for z in range(COURT_Z[0], COURT_Z[1] + 1)
             if w.get(x, fy, z) is None and not occupied(x, fy, z)]
    s = set(cells)
    for (x, z) in cells:
        edge = any((x + dx, z + dz) not in s for dx, dz in N4)
        w.put(x, fy, z, COURT_BORDER if edge else COURT_FLOOR)
        for y in range(LEFT_GROUND_Y, fy):
            w.put(x, y, z, 'cobbled_deepslate')
    return w


def labels_overview(view):
    """Labels for the main parts; sides chosen per view to keep leaders short."""
    if view == 'front-left':
        return [
            L('Existing left tower', (-9, 30, -2), side='left'),
            L('Left corner tower (minor, 9 x 9)', (-32, 24, -1), side='left'),
            L(f'Left wing (13 long, top line row {row(LOW_TOP)})', (-24, 10, 0), side='left'),
            L('Left return range (7 thick)', (-35, 9, 16), side='left'),
            L('Great hall (rear range)', (-25, HALL_TOP + 1, 39), side='left'),
            L(f'Courtyard (tiles, floor y {COURT_FLOOR_TOP})', (-4, COURT_FLOOR_TOP, 29), side='left'),
            L('Keep (rear-right, tower rank)', (16, V.GOLD_Y - 1, 46), side='right'),
            L('East range (runs back on the right)', (16, HIGH_TOP + 1, 24), side='right'),
            L('Existing right tower', (16, 30, -2), side='right'),
            L('Hall door on the entrance axis', (3.5, COURT_FLOOR_TOP + 2, 34), side='right'),
            L('Entrance', (3.5, 8, 0), side='right'),
        ]
    if view == 'front-right':
        return [
            L('Left corner tower (minor)', (-32, 31, -1), side='left'),
            L('Great hall (rear range)', (-20, HALL_TOP + 1, 39), side='left'),
            L('Existing left tower', (-3, 22, -1), side='left'),
            L('Entrance', (3.5, 8, 0), side='left'),
            L('Keep (rear-right, tower rank)', (KEEP_X[1] + 1, 18, 39), side='right'),
            L('East range: outer face on the bridge / water side', (21, 15, 20), side='right'),
            L('Existing right tower', (21, 20, 2), side='right'),
        ]
    # back-right: -x runs up-right on screen, -z up-left
    return [
        L('Existing right tower', (16, V.GOLD_Y, 6), side='left'),
        L('Existing left tower', (-9, 40, 6), side='left'),
        L('East range: outer face', (21, 15, 20), side='left'),
        L('Keep (rear-right corner)', (KEEP_X[1] + 1, 20, 39), side='left'),
        L('Left corner tower (minor)', (-32, 31, 4), side='right'),
        L('Left return range', (-35, 18, 20), side='right'),
        L('Great hall: rear face', (-12, 15, 45), side='right'),
    ]


if __name__ == '__main__':
    w = build()
    st = Style(ao=0.38)
    vfmt = lambda v: f'{row(v)} | Y {v + V.WORLD_Y0}'  # noqa: E731
    note = ('Proposal. The front is castle_v3 (B) as built; every new dimension is an ESTIMATE '
            'constant in scenes/dwarven_castle/castle_full.py.')
    render(w, iso('front-left', pitch=45), f'{OUT}/castle_full_iso_left.png', style=st,
           min_long_side=2400, title='Full castle (proposal): front-left, left wing and courtyard',
           note=note, labels=labels_overview('front-left'))
    render(w, iso('front-right', pitch=40), f'{OUT}/castle_full_iso_right.png', style=st,
           min_long_side=2400, title='Full castle (proposal): front-right, east range running back',
           note=note, labels=labels_overview('front-right'))
    render(w, iso('back-right', pitch=35), f'{OUT}/castle_full_iso_rear.png', style=st,
           min_long_side=2400, title='Full castle (proposal): rear-right, keep and great hall',
           note=note, labels=labels_overview('back-right'))
    top = COURT_FLOOR_TOP
    render(w, ortho('top'), f'{OUT}/castle_full_plan.png', ruler=True, grid=False, scale=26,
           style=Style(glow=0.3),
           title='Full castle (proposal): plan from above, front at the bottom (x right, z up)',
           note=note, labels=[
               L(f'Left corner tower {LCT_X[1] - LCT_X[0] + 1} x {LCT_Z[1] - LCT_Z[0] + 1}',
                 ((LCT_X[0] + LCT_X[1] + 1) / 2, 40, LCT_Z[0] + 1), side='left'),
               L(f'Left wing x {LEFT_WING_X[0]}..{LEFT_WING_X[1]}, z {LEFT_WING_Z[0]}..{LEFT_WING_Z[1]}',
                 (-24, 40, 4), side='left'),
               L(f'Left return range x {LEFT_RANGE_X[0]}..{LEFT_RANGE_X[1]}, z {LEFT_RANGE_Z[0]}..{LEFT_RANGE_Z[1]}',
                 (-32, 40, 20), side='left'),
               L(f'Great hall x {HALL_X[0]}..{HALL_X[1]}, z {HALL_Z[0]}..{HALL_Z[1]}',
                 (-20, 40, 39), side='left'),
               L(f'Courtyard x {COURT_X[0]}..{COURT_X[1]}, z {COURT_Z[0]}..{COURT_Z[1]}',
                 (-12, 40, 20), side='left'),
               L('Existing left tower', (-9, 40, 2), side='left'),
               L('Entrance and lavafalls', (3.5, 40, -3), side='right'),
               L('Existing right tower', (16, 40, 2), side='right'),
               L(f'East range x {RIGHT_RANGE_X[0]}..{RIGHT_RANGE_X[1]}, z {RIGHT_RANGE_Z[0]}..{RIGHT_RANGE_Z[1]}',
                 (16, 40, 20), side='right'),
               L(f'Keep x {KEEP_X[0]}..{KEEP_X[1]}, z {KEEP_Z[0]}..{KEEP_Z[1]}', (16, 40, 39), side='right'),
               L('Hall door', (3.5, 40, 34), side='right'),
           ])
    render(w, ortho('front'), f'{OUT}/castle_full_elevation.png', ruler=True, grid=True, scale=24,
           style=Style(ao=0.45, glow=0.3), ruler_vfmt=vfmt, ruler_vtitle='row | world Y',
           title='Full castle (proposal): front elevation, your rows and world Y on the left',
           note=note, labels=[
               L('Keep (behind, rear-right)', (KEEP_X[1] + 0.5, 38, KEEP_Z[0]), side='right'),
               L('Existing right tower', (16, 33, -3), side='right'),
               L('Existing left tower', (-9, 30, -3), side='right'),
               L('Left corner tower (minor)', (-32, 26, -2), side='right'),
               L('Great hall, seen above the left wing', (-22, 24, HALL_Z[0]), side='right'),
               L(f'Left wing, top line row {row(LOW_TOP)}', (-24, LOW_TOP + 0.5, 0), side='right'),
               L('Entrance', (3.5, 7, 0), side='right'),
           ])
