"""Palespire twin-tower castle: the parametric builder.

Two square gothic towers of pale stone bricks joined by a lower, set-back,
crenellated curtain wall, after the reference picture (see the style README
for every pixel measurement and its conversion to blocks).

    build_tower(w, ox, oz, P)   one tower, front-left-bottom corner of its shaft at (ox, 0, oz)
    build_curtain(w, x0, x1, P) the curtain wall from x0 to x1 (inclusive)
    build_castle(palette_name)  the whole castle on a grass plot -> (World, info)
    build_single_tower(...)     one tower on its own plot -> (World, info)

Coordinates (repo rules): x left -> right across the front, y up, z into the
build, z = 0 the towers' front face plane. The ground is y = -1 (grass), the
first course of stone is y = 0.

Sources: USER = stated by the user, COUNT = counted in the reference
picture, ESTIMATE = measured in pixels and scaled (or assumed). Pixel
measurements and the scale are in scenes/palespire/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World                       # noqa: E402
import roles                                        # noqa: E402

# ------------------------------------------------------------------ tower shaft
TOWER_W = 11            # USER: the tower base is 11 blocks wide
TOWER_D = 11            # ESTIMATE: assumed square (both visible faces look alike)
SHAFT_WALL = 2          # ESTIMATE: wall thickness, so the arch recess keeps a 1-thick back
SHAFT_H = 22            # ESTIMATE: 295 px / 13.8 px per block, ground to the belfry corbel (y 0..21)
PLINTH_H = 3            # ESTIMATE: 47 px, darker base courses (y 0..2)
PLINTH_HOLE_Y = (1, 2)  # ESTIMATE: small openings in the plinth, 2 tall
PLINTH_HOLE_U = (2, 4, 6, 8)   # COUNT: 4 openings per face, every other block
LEDGE_Y = 3             # ESTIMATE: course on top of the plinth (ledge line at 688 px)
CORNER_W = 1            # ESTIMATE: corner strip width up each shaft edge

# the pointed-arch recess on every face (u = 0..10 across the face, left to right)
FRAME_U = (1, 9)        # ESTIMATE: dark frame columns, one in from each corner strip (frame lines at 1.6 and 9.6 of 11)
RECESS_U = (2, 8)       # ESTIMATE: 7-wide recess opening, centred on u = 5
RECESS_Y0 = 4           # ESTIMATE: recess floor on the plinth ledge
RECESS_Y1 = 17          # ESTIMATE: top of the straight jambs; the pointed head rises 3 more rows to y 20
RECESS_DEPTH = 1        # ESTIMATE: one block deep, the frame shows on the right reveal
LANCET_U = (4, 6)       # ESTIMATE: two lancets with a 1-block mullion, 33 px across both
LANCET_Y = (6, 12)      # ESTIMATE: 97 px tall -> 7 blocks
QUATREFOIL_Y = 14       # ESTIMATE: bottom row of the quatrefoil (42 px tall -> 4 rows)
QUATREFOIL_ROWS = (1, 3, 3, 1)  # ESTIMATE: row widths bottom to top, 3 wide (32 px)
PUTLOG_U = (2, 8)       # COUNT: a column of small dark square holes inside each recess edge
PUTLOG_Y = (7, 9, 11, 13, 15)   # COUNT/ESTIMATE: 5-6 holes, every other row

# ------------------------------------------------------------------ belfry (corbelled upper stage)
BELFRY_OVERHANG = 1     # ESTIMATE: 135 px upper stage vs 119 px shaft face -> 12.5, so 13 wide
BELFRY_H = 5            # ESTIMATE: pale wall rows above the corbel (y 22..26)
BELFRY_WIN_U = (0, 3, 5, 7, 10)   # COUNT: one slit per corner turret, three between them
BELFRY_WIN_Y = (23, 26) # ESTIMATE: 70 px tall -> 4 blocks (right tower: 45 px / 10.8)
BARTIZAN_W = 3          # ESTIMATE: corner turret columns 3 wide (145-178 px)
# the cornice band (frame) sits on top of the belfry wall, the eaves on top of it
# corner turret spires: (half-width, height) tiers from the eaves up
CORNER_SPIRE = ((1, 2), (0, 3))   # ESTIMATE: tip at 275 px -> about y 33
FINIAL_H = 1            # ESTIMATE: thin spike on every tip

# ------------------------------------------------------------------ central storey and spire
CENTRAL_W = 7           # ESTIMATE: corner spires 57 px either side of the axis -> half-width 3
CENTRAL_H = 4           # ESTIMATE: pale walls 290-345 px -> 4 rows above the roof deck
CENTRAL_TURRET_W = 3    # ESTIMATE: pale turrets in the central storey's corners (pale bodies with dark caps)
CENTRAL_TURRET_H = 6    # ESTIMATE: their pale body rows, one above the storey's roof
CENTRAL_SPIRE_TIERS = ((1, 1), (0, 3))   # ESTIMATE: their flared spires, tips at 205 px -> about y 39
MID_SPIRE_BODY = 3      # ESTIMATE: pale 3 x 3 shaft of the tallest spire
MID_SPIRE = ((1, 2), (0, 3))      # ESTIMATE: tip at 160 px -> about y 42
MID_FINIAL_H = 1        # ESTIMATE

# ------------------------------------------------------------------ curtain wall
WALL_LEN = 17           # COUNT/ESTIMATE: 4 bays of 3 and 5 buttresses (188 px between the towers)
WALL_SETBACK = 3        # ESTIMATE: set back so the buttress feet come flush with the tower fronts
WALL_T = 3              # ESTIMATE: thickness, a 2-wide walk behind the parapet
WALL_TOP = 14           # ESTIMATE: walk floor blocks at y 14 (walking surface y 15); wall top 0.75 of the shaft
WALL_CORBEL_Y = 13      # ESTIMATE: machicolation corbels under the projecting band
MERLON_Y = 16           # ESTIMATE: merlons, wall 17 tall (merlon tops at 0.75-0.8 of the shaft)
BAY = 4                 # COUNT: buttress pitch (a buttress + a 3-wide bay)
SLIT_Y = (6, 10)        # ESTIMATE: bay slits, 5 tall
BUTTRESS_STEPS = ((1, 12), (2, 4), (3, 1))   # ESTIMATE: (projection, top row) of each buttress step; stairs on each

# ------------------------------------------------------------------ plot
GROUND_MARGIN = 4       # ESTIMATE: grass around the build
FLOORS = (3, 14)        # ESTIMATE: interior floor blocks (walking surfaces y 4 and 15, the curtain walk's); belfry floor is SHAFT_H - 1
SEED = 7                # weathering and growth randomness

OPP = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
FACES = ('-z', '+x', '+z', '-x')


def fmap(ox, oz, face, u, d):
    """(x, z) of a cell on a tower face. u runs 0..TOWER_W-1 across the face
    from the left as seen from outside; d is the depth into the wall (0 = the
    outer layer, -1 = one block outside it)."""
    W, D = TOWER_W - 1, TOWER_D - 1
    if face == '-z':
        return ox + u, oz + d
    if face == '+z':
        return ox + W - u, oz + D - d
    if face == '-x':
        return ox + d, oz + D - u
    return ox + W - d, oz + u


def ring(cx0, cx1, cz0, cz1):
    """Cells on the edge of the rectangle, each with the outward direction."""
    out = []
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if x in (cx0, cx1) or z in (cz0, cz1):
                if z == cz0:
                    f = '-z'
                elif z == cz1:
                    f = '+z'
                elif x == cx0:
                    f = '-x'
                else:
                    f = '+x'
                out.append((x, z, f))
    return out


def flare(w, cx, cz, r, y, block, half='bottom', keep=False):
    """A ring of stairs at half-width r around (cx, cz), tall halves inward.
    keep=True leaves cells that already hold a block alone."""
    for x, z, f in ring(cx - r, cx + r, cz - r, cz + r):
        if not (keep and (x, y, z) in w):
            w.put(x, y, z, block, facing=OPP[f], half=half)


def spire(w, cx, cz, y, tiers, P, finial_h, keep=False):
    """Tiered spire on (cx, cz) from height y: each tier (r, h) is a flare of
    stairs at r+1 and a (2r+1)-square of tiles h rows tall. keep=True builds
    around blocks already there (a neighbouring turret). Returns the tip y."""
    for r, h in tiers:
        flare(w, cx, cz, r + 1, y, P['roof_stairs'], keep=keep)
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                for yy in range(y, y + h):
                    if not (keep and (x, yy, z) in w):
                        w.put(x, yy, z, P['roof'])
        y += h
    for k in range(finial_h):
        w.put(cx, y + k, cz, P['finial'])
    return y + finial_h - 1


def quatrefoil_cells():
    """(u, y) cells of the quatrefoil window, centred on the recess."""
    cu = (RECESS_U[0] + RECESS_U[1]) // 2
    cells = []
    for i, width in enumerate(QUATREFOIL_ROWS):
        h = width // 2
        for u in range(cu - h, cu + h + 1):
            cells.append((u, QUATREFOIL_Y + i))
    return cells


def recess_cells():
    """(u, y) cells cleared for the pointed-arch recess (a 5-wide opening
    with a two-step pointed head)."""
    u0, u1 = RECESS_U
    cells = [(u, y) for u in range(u0, u1 + 1) for y in range(RECESS_Y0, RECESS_Y1 + 1)]
    k = 1
    while u0 + k <= u1 - k:
        cells += [(u, RECESS_Y1 + k) for u in range(u0 + k, u1 - k + 1)]
        k += 1
    return cells


def frame_cells():
    """(u, y) cells of the dark frame: the jambs, the sill and the pointed ring."""
    u0, u1 = RECESS_U
    fu0, fu1 = FRAME_U
    cells = [(u, y) for u in (fu0, fu1) for y in range(LEDGE_Y, RECESS_Y1 + 1)]
    cells += [(u, LEDGE_Y) for u in range(fu0, fu1 + 1)]
    k = 1
    while u0 + k - 1 <= u1 - k + 1:
        cells += [(u0 + k - 1, RECESS_Y1 + k), (u1 - k + 1, RECESS_Y1 + k)]
        k += 1
    return sorted(set(cells))


def build_tower(w, ox, oz, P, doors=()):
    """One tower with its shaft's front-left-bottom corner at (ox, 0, oz).

    doors: faces that get a 1 x 2 doorway at the curtain walk level
    (z = WALL_SETBACK + 1), for the face that meets the curtain wall.
    Returns a dict of key heights for labels.
    """
    W, D = TOWER_W, TOWER_D
    x1, z1 = ox + W - 1, oz + D - 1
    top = SHAFT_H - 1
    # shaft: a solid block, then the hollow inside
    w.fill(ox, 0, oz, x1, top, z1, P['wall'])
    w.clear(ox + SHAFT_WALL, 0, oz + SHAFT_WALL, x1 - SHAFT_WALL, top - 1, z1 - SHAFT_WALL)
    for face in FACES:
        put = lambda u, y, d, b, **kw: w.put(*_xyz(ox, oz, face, u, y, d), b, **kw)  # noqa: E731
        for u in range(W):
            for y in range(PLINTH_H):
                put(u, y, 0, P['base'])
            put(u, LEDGE_Y, 0, P['ledge'])
        for u in PLINTH_HOLE_U:
            for y in range(PLINTH_HOLE_Y[0], PLINTH_HOLE_Y[1] + 1):
                w.remove(*_xyz(ox, oz, face, u, y, 0))
                put(u, y, 1, P['window_dark'])
        for y in range(LEDGE_Y + 1, SHAFT_H):
            for u in range(CORNER_W):
                put(u, y, 0, P['corner'])
                put(W - 1 - u, y, 0, P['corner'])
        for u, y in frame_cells():
            put(u, y, 0, P['frame'])
        for u, y in recess_cells():
            for d in range(RECESS_DEPTH):
                w.remove(*_xyz(ox, oz, face, u, y, d))
        for u in LANCET_U:
            for y in range(LANCET_Y[0], LANCET_Y[1] + 1):
                put(u, y, RECESS_DEPTH, P['window_dark'])
        for u, y in quatrefoil_cells():
            put(u, y, RECESS_DEPTH, P['window_dark'])
        for u in PUTLOG_U:
            for y in PUTLOG_Y:
                put(u, y, RECESS_DEPTH, P['window_dark'])
    # floors and the ladder (interior)
    lx, lz = ox + SHAFT_WALL, z1 - SHAFT_WALL           # back-left inside corner
    for fy in FLOORS:
        w.fill(ox + SHAFT_WALL, fy, oz + SHAFT_WALL, x1 - SHAFT_WALL, fy, z1 - SHAFT_WALL, P['floor'])
    for y in range(LEDGE_Y + 1, top + 1):
        w.put(lx, y, lz, P['ladder'], wall='+z')
    # belfry: corbel ring, pale walls with lit slits, dark cornice, eaves and roof deck
    bo = BELFRY_OVERHANG
    by0, by1 = SHAFT_H, SHAFT_H + BELFRY_H - 1
    cornice = by1 + 1
    eave = cornice + 1
    w.fill(ox, top, oz, x1, top, z1, P['wall'])                       # belfry floor
    w.fill(ox + 1, top, oz + 1, x1 - 1, top, z1 - 1, P['floor'])
    w.put(lx, top, lz, P['ladder'], wall='+z')
    for x, z, f in ring(ox - bo, x1 + bo, oz - bo, z1 + bo):
        w.put(x, top, z, P['corbel'], facing=OPP[f], half='top')
        for y in range(by0, by1 + 1):
            w.put(x, y, z, P['wall'])
        w.put(x, cornice, z, P['frame'])
    bw = BARTIZAN_W
    for face in FACES:
        put = lambda u, y, d, b, **kw: w.put(*_xyz(ox, oz, face, u, y, d), b, **kw)  # noqa: E731
        # second corbel row under the corner turrets
        for u in list(range(-bo, -bo + bw)) + list(range(W + bo - bw, W + bo)):
            put(u, top - 1, -bo, P['corbel'], facing=OPP[face], half='top')
        # dark seams between the corner turrets and the middle of the face
        for u in (-bo + bw, W + bo - bw - 1):
            for y in range(by0, by1 + 1):
                put(u, y, -bo, P['frame'])
        for u in BELFRY_WIN_U:
            for y in range(BELFRY_WIN_Y[0], BELFRY_WIN_Y[1] + 1):
                put(u, y, -bo, P['window_lit'])
    # stage ladder up to the roof deck, against the left wall
    sx, sz = ox, oz + D // 2 - 1
    for y in range(by0, eave + 1):
        w.put(sx, y, sz, P['ladder'], wall='-x')
    # eaves and roof deck
    w.fill(ox - bo + 1, eave, oz - bo + 1, x1 + bo - 1, eave, z1 + bo - 1, P['roof'])
    w.fill(ox - bo, eave, oz - bo, x1 + bo, eave, z1 + bo, P['roof'])
    flare(w, ox + W // 2, oz + D // 2, W // 2 + bo + 1, eave, P['roof_stairs'])
    w.put(sx, eave, sz, P['ladder'], wall='-x')
    # central storey with small dark windows, pale turrets in its corners and the tall middle spire
    cw = CENTRAL_W
    cx0, cz0 = ox + (W - cw) // 2, oz + (D - cw) // 2
    cx1, cz1 = cx0 + cw - 1, cz0 + cw - 1
    cy0, cy1 = eave + 1, eave + CENTRAL_H
    w.hollow(cx0, cy0, cz0, cx1, cy1, cz1, P['wall'])
    w.clear(cx0 + 1, cy0, cz0 + 1, cx1 - 1, cy1, cz1 - 1)
    mx, mz = ox + W // 2, oz + D // 2
    for x, z in ((mx, cz0), (mx, cz1), (cx0, mz), (cx1, mz)):
        for y in (cy0 + 1, cy0 + 2):
            w.put(x, y, z, P['window_dark'])
    croof = cy1 + 1
    tw = CENTRAL_TURRET_W // 2
    ty1 = cy0 + CENTRAL_TURRET_H - 1
    turrets = [(x, z) for x in (cx0, cx1) for z in (cz0, cz1)]
    for x, z in turrets:                      # pale corner turrets, centred on the storey's corners
        w.fill(x - tw, cy0, z - tw, x + tw, ty1, z + tw, P['wall'])
        sx_ = 1 if x == cx1 else -1
        sz_ = 1 if z == cz1 else -1
        w.put(x + sx_ * tw, ty1 - 1, z, P['window_dark'])
        w.put(x, ty1 - 1, z + sz_ * tw, P['window_dark'])
    w.fill(cx0 + 1, croof, cz0 + 1, cx1 - 1, croof, cz1 - 1, P['roof'])
    flare(w, mx, mz, cw // 2, croof, P['roof_stairs'], keep=True)
    h = MID_SPIRE_BODY // 2
    body0 = croof + 1
    body1 = body0 + MID_SPIRE_BODY - 1
    w.fill(mx - h, body0, mz - h, mx + h, body1, mz + h, P['wall'])
    for x, z in ((mx, mz - h), (mx, mz + h), (mx - h, mz), (mx + h, mz)):
        w.put(x, body0 + 1, z, P['window_dark'])
    mid_tip = spire(w, mx, mz, body1 + 1, MID_SPIRE, P, MID_FINIAL_H, keep=True)
    tips = []
    for x, z in turrets:
        tips.append(spire(w, x, z, ty1 + 1, CENTRAL_SPIRE_TIERS, P, FINIAL_H, keep=True))
    central_tip = max(tips)
    # corner turret spires on the bartizans, built around the central turrets
    c = bw // 2 - bo                         # bartizan centre, in shaft cells
    corner = []
    for cx in (ox + c, x1 - c):
        for cz in (oz + c, z1 - c):
            corner.append(spire(w, cx, cz, eave, CORNER_SPIRE, P, FINIAL_H, keep=True))
    # doorways onto the curtain walk
    for face in doors:
        u = (WALL_SETBACK + 1) - oz if face in ('+x', '-x') else None
        if face == '-x':
            u = TOWER_D - 1 - u
        for d in range(SHAFT_WALL):
            for y in (WALL_TOP + 1, WALL_TOP + 2):
                w.remove(*_xyz(ox, oz, face, u, y, d))
    return {
        'shaft_top': top, 'belfry': (by0, by1), 'cornice': cornice, 'eave': eave,
        'central': (cy0, cy1), 'corner_tip': max(corner), 'central_tip': central_tip,
        'mid_tip': mid_tip, 'x0': ox, 'x1': x1, 'z0': oz, 'z1': z1,
    }


def _xyz(ox, oz, face, u, y, d):
    x, z = fmap(ox, oz, face, u, d)
    return x, y, z


def build_curtain(w, x0, x1, P):
    """The curtain wall from x0 to x1 (inclusive), front face at z = WALL_SETBACK."""
    zf, zb = WALL_SETBACK, WALL_SETBACK + WALL_T - 1
    w.fill(x0, 0, zf, x1, WALL_TOP, zb, P['wall'])
    buttresses = list(range(x0, x1 + 1, BAY))
    slits = [x + BAY // 2 for x in buttresses[:-1]]
    for x in slits:
        for y in range(SLIT_Y[0], SLIT_Y[1] + 1):
            w.put(x, y, zf, P['window_dark'])
            w.put(x, y, zb, P['window_dark'])
    for x in buttresses:
        for proj, ytop in BUTTRESS_STEPS:
            w.fill(x, 0, zf - proj, x, ytop, zf - proj, P['wall'])
            w.put(x, ytop + 1, zf - proj, P['buttress_cap'], facing='+z')
    # machicolation: corbels, the projecting band, the crenellated parapet
    zp = zf - 1
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            w.put(x, WALL_CORBEL_Y, zp, P['trim_corbel'], facing='+z', half='top')
        w.put(x, WALL_TOP, zp, P['trim'])
        w.put(x, WALL_TOP + 1, zp, P['parapet'])
        if (x - x0) % 2 == 0:
            w.put(x, MERLON_Y, zp, P['parapet'])
        w.put(x, WALL_TOP + 1, zb, P['parapet'])
    return {'zf': zf, 'zb': zb, 'buttresses': buttresses, 'slits': slits}


def weather(w, name):
    for i, (old, new, share, ymax) in enumerate(roles.WEATHERING.get(name, [])):
        w.replace(old, new, share, seed=SEED + i,
                  where=(lambda x, y, z, ymax=ymax: ymax is None or y <= ymax))


def growth(w, P, cells):
    """Leafy growth on the grass at the given (x, z) cells (only where empty)."""
    for x, z, hgt in cells:
        for y in range(hgt):
            if (x, y, z) not in w:
                w.put(x, y, z, P['growth'])


def ground(w, P, x0, x1, z0, z1):
    w.fill(x0 - GROUND_MARGIN, -1, z0 - GROUND_MARGIN, x1 + GROUND_MARGIN, -1, z1 + GROUND_MARGIN,
           P['ground'])


def build_castle(palette_name='pale', with_ground=True):
    """The twin-tower castle: left tower, curtain wall, right tower, on grass
    (with_ground=False leaves the grass plot out, for the 3D exports).
    Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    lx = 0
    wx0 = lx + TOWER_W
    wx1 = wx0 + WALL_LEN - 1
    rx = wx1 + 1
    left = build_tower(w, lx, 0, P, doors=('+x',))
    right = build_tower(w, rx, 0, P, doors=('-x',))
    # the curtain wall's ends sit against the towers' side faces: fill their
    # recesses where the wall covers them, so the walk has no holes
    for face, ox in (('+x', lx), ('-x', rx)):
        for u in range(TOWER_D):
            for y in range(RECESS_Y0, WALL_TOP + 1):
                x, z = fmap(ox, 0, face, u, 0)
                if WALL_SETBACK <= z <= WALL_SETBACK + WALL_T - 1 and (x, y, z) not in w:
                    w.put(x, y, z, P['wall'])
    wall = build_curtain(w, wx0, wx1, P)
    weather(w, palette_name)
    zf = wall['zf']
    cells = []
    for i, x in enumerate(range(wx0, wx1 + 1)):
        if x not in wall['buttresses'] and i % 3 != 1:
            cells.append((x, zf - 1, 1 + (i % 2)))
    for x in (lx + 1, lx + 9, rx + 1, rx + 9):
        cells.append((x, -1, 1))
    growth(w, P, cells)
    x1 = rx + TOWER_W - 1
    if with_ground:
        ground(w, P, lx, x1, 0, TOWER_D - 1)
    info = {'left': left, 'right': right, 'wall': wall, 'wall_x': (wx0, wx1),
            'x1': x1, 'palette': palette_name,
            'count': sum(1 for _, b in w.items() if b.name != P['ground'])}
    return w, info


def build_single_tower(palette_name='pale', with_ground=True):
    """One tower on its own grass plot. Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    t = build_tower(w, 0, 0, P)
    weather(w, palette_name)
    growth(w, P, [(1, -1, 1), (9, -1, 1), (-1, 3, 1)])
    if with_ground:
        ground(w, P, 0, TOWER_W - 1, 0, TOWER_D - 1)
    return w, {'tower': t, 'palette': palette_name,
               'count': sum(1 for _, b in w.items() if b.name != P['ground'])}
