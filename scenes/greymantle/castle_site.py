"""Shared hill site and builders for the modular castle concepts.

All six concepts sit on this one hill and render from the same camera, so
they compare 1:1. The brief (USER): medieval castle, built from 16x16
modules that each look finished on their own, on a hill, showing both
foundation approaches. Everything else here is an ESTIMATE / proposal;
correct a number here and every concept follows.

Coordinates as in CLAUDE.md: x left->right across the front, y up, z into
the site. Ranges are inclusive. "Ground at y=N" = walking surface N (the
grass block sits at y=N-1).

Module grid (top view, front of the site at the bottom). Cell (i, j) covers
x = GX0 + 16i .. +15 and z = GZ0 + 16j .. +15:

    z 79 +--------------------------------------+
         |   (0,3)  (1,3)  (2,3)  (3,3)          |
         |   (0,2)  (1,2) [ridge / crown](3,2)   |
         |   (0,1)  (1,1)  (2,1)  (3,1)          |
         |   (0,0)  (1,0)  (2,0)  (3,0)          |
    z 0  +--------------------------------------+
         x 0                                  x 79

The hill is a short east-west ridge: its crest runs along z ~ 46 from
x ~ 34 to 54 and it falls away on all sides, steepest toward the front.
The camera looks from the front-left, so foundations on the front (-z) and
left (-x) slopes are the ones you see.
"""
import math

from blockrender import World, render, iso

# ---------------------------------------------------------------- site (all ESTIMATE)
SITE = (0, 79)              # ESTIMATE: 80 x 80 site = 4x4 modules + 8-block margin
BASE_Y = -5                 # ESTIMATE: bottom of the diorama slab (cosmetic)
LOW_GROUND = 1              # ESTIMATE: ground at the foot of the hill
HILL_H = 14                 # ESTIMATE: crown 14 blocks above the foot
CREST_X = (34, 54)          # ESTIMATE: flat-ish crest line, east-west
CREST_Z = 46                # ESTIMATE: crest sits a bit back of centre
HILL_R = 42                 # ESTIMATE: horizontal falloff distance from the crest
DIRT_DEPTH = 3              # dirt layers under the grass, stone below (cosmetic)

# ---------------------------------------------------------------- module grid (USER: 16x16)
MOD = 16                    # USER: module footprint 16x16
GX0 = 8                     # ESTIMATE: grid origin (8-block margin)
GZ0 = 8
GRID_N = 4                  # 4 x 4 cells
GRID_MARK = 'dirt_path'     # dashed outline of a staked-out next module

# ---------------------------------------------------------------- trees (ESTIMATE)
TREES = [(3, 5), (12, 2), (2, 30), (4, 52), (6, 72), (24, 76), (74, 4),
         (77, 24), (60, 2), (36, 3), (76, 66), (46, 77), (1, 16), (70, 76)]

CAMERA = dict(view='front-left')   # same camera for every concept
SCALE = 16                  # px per block, fixed so the six renders compare 1:1

# ---------------------------------------------------------------- shared materials
STONE = 'stone_bricks'
RUBBLE = 'cobblestone'
PLINTH = 'cobblestone'      # extended foundation (follows the slope)
RETAIN = 'stone_bricks'     # retaining edge of a cut pad


def cell(i, j):
    """Footprint (x0, x1, z0, z1) of module cell (i, j)."""
    x0 = GX0 + MOD * i
    z0 = GZ0 + MOD * j
    return x0, x0 + MOD - 1, z0, z0 + MOD - 1


def cells(i0, i1, j0, j1):
    """Footprint covering cells i0..i1 x j0..j1 (inclusive)."""
    a = cell(i0, j0)
    b = cell(i1, j1)
    return a[0], b[1], a[2], b[3]


def _wiggle(x, z):
    return 0.9 * math.sin(x * 0.08 + 0.4) + 0.7 * math.sin(z * 0.07 + 1.3)


def natural_ground(x, z):
    dx = max(0, CREST_X[0] - x, x - CREST_X[1])
    dz = z - CREST_Z
    if dz > 0:
        dz *= 1.25          # back slope a little steeper (out of view anyway)
    r = math.hypot(dx, dz) / HILL_R
    h = HILL_H * 0.5 * (1 + math.cos(math.pi * min(r, 1.0)))
    return LOW_GROUND + int(round(h + _wiggle(x, z) * min(r * 2, 1.0)))


def _column(w, x, z, g, top='grass_block'):
    w.fill(x, BASE_Y, z, x, g - 2 - DIRT_DEPTH, z, 'stone')
    w.fill(x, max(BASE_Y, g - 1 - DIRT_DEPTH), z, x, g - 2, z, 'dirt')
    w.put(x, g - 1, z, top)


def build_site():
    """Hill terrain. Returns (world, ground): ground maps (x, z) -> surface y."""
    w = World()
    ground = {}
    for x in range(SITE[0], SITE[1] + 1):
        for z in range(SITE[0], SITE[1] + 1):
            g = natural_ground(x, z)
            ground[(x, z)] = g
            _column(w, x, z, g)
    return w, ground


def g_at(ground, x, z):
    return ground[(x, z)]


def g_range(ground, x0, x1, z0, z1):
    vals = [ground[(x, z)] for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
    return min(vals), max(vals)


# ---------------------------------------------------------------- the two foundation styles
def plinth(w, ground, x0, x1, z0, z1, floor, mat=PLINTH, band=STONE, buttress=4,
           top=None):
    """Foundation EXTENDED DOWN to the slope: the footprint's floor is at
    `floor` (walking surface) and a stone plinth fills every column down to
    the natural ground, so it follows the terrain. Stepped buttresses stand
    out from the plinth every `buttress` blocks where the drop is 3 or more.
    Ground higher than the floor inside the footprint is cut away."""
    for x in range(x0 - 1, x1 + 2):         # face any bank left above the floor
        for z in range(z0 - 1, z1 + 2):
            if x0 <= x <= x1 and z0 <= z <= z1:
                continue
            g = ground.get((x, z))
            if g is not None and g > floor:
                w.fill(x, floor, z, x, g - 1, z, RETAIN)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g = ground[(x, z)]
            w.clear(x, floor, z, x, floor + 40, z)
            w.fill(x, min(g, floor) - 1, z, x, floor - 2, z, mat)
            edge = x in (x0, x1) or z in (z0, z1)
            w.put(x, floor - 1, z, band if (edge or top is None) else top)
            ground[(x, z)] = floor
    if not buttress:
        return
    sides = [((x, z0 - 1), '+z') for x in range(x0, x1 + 1, buttress)] + \
            [((x0 - 1, z), '+x') for z in range(z0, z1 + 1, buttress)] + \
            [((x, z1 + 1), '-z') for x in range(x0, x1 + 1, buttress)] + \
            [((x1 + 1, z), '-x') for z in range(z0, z1 + 1, buttress)]
    for (bx, bz), facing in sides:
        g = ground.get((bx, bz))
        if g is None or floor - g < 3:
            continue
        top = floor - 3
        w.fill(bx, g - 1, bz, bx, top - 1, bz, mat)
        w.put(bx, top, bz, 'stone_brick_stairs', facing=facing)


def cut_pad(w, ground, x0, x1, z0, z1, floor, apron=1, wall=RETAIN, top='grass_block',
            coping='stone_brick_wall'):
    """Hill CUT FLAT: the footprint plus an apron is levelled to `floor`
    (cut where the hill is higher, filled where lower). Wherever the pad
    meets higher ground the bank is faced with a retaining wall; wherever it
    stands above the slope its edge is a retaining wall with a low coping,
    so the pad has a finished edge all round."""
    ax0, ax1, az0, az1 = x0 - apron, x1 + apron, z0 - apron, z1 + apron
    orig = dict(ground)
    for x in range(ax0, ax1 + 1):
        for z in range(az0, az1 + 1):
            w.clear(x, BASE_Y, z, x, floor + 40, z)
            _column(w, x, z, floor, top)
            ground[(x, z)] = floor
    # banks above the pad: face the ring cells just outside with stone
    for x in range(ax0 - 1, ax1 + 2):
        for z in range(az0 - 1, az1 + 2):
            if ax0 <= x <= ax1 and az0 <= z <= az1:
                continue
            g = orig.get((x, z))
            if g is not None and g > floor:
                w.fill(x, floor, z, x, g - 1, z, wall)
    # edges above the slope: retaining wall in the apron's edge cells
    for x in range(ax0, ax1 + 1):
        for z in range(az0, az1 + 1):
            if not (x in (ax0, ax1) or z in (az0, az1)):
                continue
            outs = [orig.get((x + dx, z + dz)) for dx in (-1, 0, 1) for dz in (-1, 0, 1)
                    if not (ax0 <= x + dx <= ax1 and az0 <= z + dz <= az1)]
            outs = [g for g in outs if g is not None]
            low = min(outs) if outs else floor
            if low < floor:
                w.fill(x, low - 1, z, x, floor - 1, z, wall)
                if floor - low >= 2 and coping:
                    w.put(x, floor, z, coping)


def plot(w, ground, i, j, mark=GRID_MARK, post='oak_fence'):
    """Stake out the NEXT module: a dashed 16x16 outline on the ground with
    fence posts at the corners, to show where the castle grows next."""
    x0, x1, z0, z1 = cell(i, j)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            g = ground[(x, z)]
            b = w.get(x, g - 1, z)
            if b is None or b.name != 'grass_block' or w.get(x, g, z) is not None:
                continue
            corner = x in (x0, x1) and z in (z0, z1)
            if corner:
                w.put(x, g, z, post)
                w.put(x, g + 1, z, post)
            if corner or (x + z) % 2 == 0:
                w.put(x, g - 1, z, mark)


def seams(w, ground, area, mark=GRID_MARK):
    """Mark the module seams (16-block grid lines) inside `area`
    (x0, x1, z0, z1) on open grass, so the grid reads on the ground."""
    x0, x1, z0, z1 = area
    def on(v, o):
        k = (v - o) % MOD
        return k in (0, MOD - 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (on(x, GX0) and x0 < x < x1) and not (on(z, GZ0) and z0 < z < z1):
                continue
            g = ground.get((x, z))
            b = w.get(x, g - 1, z) if g is not None else None
            if b is not None and b.name == 'grass_block' and w.get(x, g, z) is None:
                w.put(x, g - 1, z, mark)


def pilasters(w, ground, x0, x1, z, y_top, outer='-z', mat=STONE):
    """Seam pilasters on a wall face running along x (face plane z, outer
    side `outer`): a 1-block column at each module seam, from the ground up
    to y_top, so the 16-block modules read on the wall itself."""
    dz = -1 if outer == '-z' else 1
    for x in range(x0 + 1, x1 + 1):
        if (x - GX0) % MOD == 0:
            for xx in (x - 1, x):
                g = ground.get((xx, z + dz))
                w.fill(xx, (g if g is not None else 0) - 1, z + dz, xx, y_top, z + dz, mat)


def pilasters_z(w, ground, z0, z1, x, y_top, outer='-x', mat=STONE):
    """As pilasters() for a wall running along z (face plane x)."""
    dx = -1 if outer == '-x' else 1
    for z in range(z0 + 1, z1 + 1):
        if (z - GZ0) % MOD == 0:
            for zz in (z - 1, z):
                g = ground.get((x + dx, zz))
                w.fill(x + dx, (g if g is not None else 0) - 1, zz, x + dx, y_top, zz, mat)


def trees(w, ground, keep_out=()):
    """Place the fixed TREES on free natural grass outside keep_out boxes."""
    for i, (x, z) in enumerate(TREES):
        if any(a - 3 <= x <= b + 3 and c - 3 <= z <= d + 3 for a, b, c, d in keep_out):
            continue
        g = ground[(x, z)]
        b = w.get(x, g - 1, z)
        if b is None or b.name != 'grass_block':
            continue
        tree(w, x, g, z, trunk=4 + i % 2, r=2)


def tree(w, x, y, z, log='oak_log', leaves='oak_leaves', trunk=4, r=2):
    w.fill(x, y, z, x, y + trunk - 1, z, log)
    cy = y + trunk
    for dy in range(-1, 2):
        rr = r if dy < 1 else r - 1
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if abs(dx) == rr and abs(dz) == rr:
                    continue
                if (x + dx, cy + dy, z + dz) not in w:
                    w.put(x + dx, cy + dy, z + dz, leaves)
    w.put(x, cy + 2, z, leaves)


def path(w, ground, pts, name='dirt_path', width=2):
    """Paint a path on open grass through points (x, z), x first then z."""
    def paint(x, z):
        for dx in range(width):
            for dz in range(width):
                g = ground.get((x + dx, z + dz))
                b = w.get(x + dx, g - 1, z + dz) if g is not None else None
                if b is not None and b.name in ('grass_block', GRID_MARK) and \
                        w.get(x + dx, g, z + dz) is None:
                    w.put(x + dx, g - 1, z + dz, name)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        sx = 1 if bx >= ax else -1
        for x in range(ax, bx + sx, sx):
            paint(x, az)
        sz = 1 if bz >= az else -1
        for z in range(az, bz + sz, sz):
            paint(bx, z)


def ramp(w, ground, x0, z, y, width=3, mat=PLINTH, path_to=None):
    """Stone stair flight from walking level y at row z, descending toward
    -z until it meets the slope; then a path on down to z = path_to."""
    y -= 1
    while z > 0 and y >= ground[(x0, z)]:
        for x in range(x0, x0 + width):
            g = ground[(x, z)]
            if g <= y - 1:
                w.fill(x, g - 1, z, x, y - 1, z, mat)
            w.put(x, y, z, 'stone_brick_stairs', facing='+z')
            w.clear(x, y + 1, z, x, y + 6, z)
        y -= 1
        z -= 1
    if path_to is not None:
        path(w, ground, [(x0, z), (x0, path_to)], width=min(width, 2))
    return z


# ---------------------------------------------------------------- castle builders
def crenellate(w, x0, x1, z0, z1, y, mat=STONE, sides='nsew'):
    """Merlons on alternate blocks of a rectangle's rim at height y, with
    the corners always solid so every edge reads as capped."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            on = (('w' in sides and x == x0) or ('e' in sides and x == x1) or
                  ('s' in sides and z == z0) or ('n' in sides and z == z1))
            if not on:
                continue
            corner = x in (x0, x1) and z in (z0, z1)
            if corner or (x + z) % 2 == 0:
                w.put(x, y, z, mat)


def box(w, x0, x1, z0, z1, y0, y1, mat, deck=True):
    """Hollow walls y0..y1 with a solid deck at y1 (a closed, capped box)."""
    w.hollow(x0, y0, z0, x1, y1, z1, mat)
    if x1 - x0 >= 2 and z1 - z0 >= 2 and y1 - y0 >= 1:
        w.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1 - 1, z1 - 1)
    if deck:
        w.fill(x0, y1, z0, x1, y1, z1, mat)


def corbel(w, x0, x1, z0, z1, y, mat='stone_brick_stairs'):
    """Upside-down stair ring one block out at height y (machicolation look)."""
    for x in range(x0 - 1, x1 + 2):
        w.put(x, y, z0 - 1, mat, facing='+z', half='top')
        w.put(x, y, z1 + 1, mat, facing='-z', half='top')
    for z in range(z0, z1 + 1):
        w.put(x0 - 1, y, z, mat, facing='+x', half='top')
        w.put(x1 + 1, y, z, mat, facing='-x', half='top')


def windows(w, x0, x1, z0, z1, ys, every=4, name='glass_pane', faces='sw', off=2):
    """Slit windows on the chosen faces (s = -z face, w = -x face, n, e)."""
    for y in ys:
        if 's' in faces:
            for x in range(x0 + off, x1 - off + 1, every):
                w.put(x, y, z0, name)
        if 'n' in faces:
            for x in range(x0 + off, x1 - off + 1, every):
                w.put(x, y, z1, name)
        if 'w' in faces:
            for z in range(z0 + off, z1 - off + 1, every):
                w.put(x0, y, z, name)
        if 'e' in faces:
            for z in range(z0 + off, z1 - off + 1, every):
                w.put(x1, y, z, name)


def pyramid_roof(w, x0, x1, z0, z1, y, stairs, cap, overhang=0):
    """Hipped / pyramid roof of stair rings over x0..x1, z0..z1 from y up.
    Square footprints give a spire; long ones a ridge. Returns top y."""
    x0, x1, z0, z1 = x0 - overhang, x1 + overhang, z0 - overhang, z1 + overhang
    yy = y
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            w.fill(x0, yy, z0, x1, yy, z1, cap)
            break
        for x in range(x0, x1 + 1):
            w.put(x, yy, z0, stairs, facing='+z')
            w.put(x, yy, z1, stairs, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(x0, yy, z, stairs, facing='+x')
            w.put(x1, yy, z, stairs, facing='-x')
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        yy += 1
    return yy


def spire(w, x0, x1, z0, z1, y, stairs, cap, steep=2):
    """Steep pyramid: each stair ring repeated `steep` times with solid fill
    under it (a tall conical cap for round-ish towers). Returns top y."""
    solid = cap
    yy = y
    while x1 - x0 >= 2 and z1 - z0 >= 2:
        for k in range(steep):
            last = k == steep - 1
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    edge = x in (x0, x1) or z in (z0, z1)
                    if not edge:
                        w.put(x, yy, z, solid)
                    elif last:
                        f = ('+z' if z == z0 else '-z' if z == z1 else
                             '+x' if x == x0 else '-x')
                        if x in (x0, x1) and z in (z0, z1):
                            f = '+z' if z == z0 else '-z'
                        w.put(x, yy, z, stairs, facing=f)
                    else:
                        w.put(x, yy, z, solid)
            yy += 1
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    w.fill(x0, yy, z0, x1, yy, z1, cap)
    w.put((x0 + x1) // 2, yy + 1, (z0 + z1) // 2, 'oak_fence')
    return yy + 1


def gable_roof(w, x0, x1, z0, z1, y, roof, fill, axis='z', overhang=1, ridge=None):
    """Full-pitch gable roof over x0..x1, z0..z1 from height y (axis = ridge
    direction). Gable triangles use `fill`. Returns the y above the ridge."""
    if axis == 'z':
        lo, hi, a0, a1 = x0, x1, z0, z1
        put = lambda u, yy, v, n, **k: w.put(u, yy, v, n, **k)   # noqa: E731
        up, down = '+x', '-x'
    else:
        lo, hi, a0, a1 = z0, z1, x0, x1
        put = lambda u, yy, v, n, **k: w.put(v, yy, u, n, **k)   # noqa: E731
        up, down = '+z', '-z'
    i = 0
    while lo - overhang + i <= hi + overhang - i:
        l, r = lo - overhang + i, hi + overhang - i
        yy = y + i
        for v in range(a0 - overhang, a1 + overhang + 1):
            if l == r:
                put(l, yy, v, ridge or fill)
            else:
                put(l, yy, v, roof, facing=up)
                put(r, yy, v, roof, facing=down)
        if l + 1 <= r - 1:
            for v in (a0, a1):
                for u in range(max(l + 1, lo), min(r - 1, hi) + 1):
                    put(u, yy, v, fill)
        i += 1
    return y + i


def flag(w, x, y, z, color='red_terracotta', pole=3):
    w.fill(x, y, z, x, y + pole - 1, z, 'oak_fence')
    w.put(x + 1, y + pole - 1, z, color)
    w.put(x + 2, y + pole - 1, z, color)
    w.put(x + 1, y + pole - 2, z, color)


def gate(w, x0, x1, z, y, h, face='-z'):
    """Arched gate opening x0..x1 in a wall plane z (or x when face is -x)."""
    if face in ('-z', '+z'):
        w.clear(x0, y, z, x1, y + h - 1, z)
        w.put(x0, y + h - 1, z, 'stone_brick_stairs', facing='-x', half='top')
        w.put(x1, y + h - 1, z, 'stone_brick_stairs', facing='+x', half='top')
        w.fill(x0 + 1, y + h - 1, z, x1 - 1, y + h - 1, z, 'iron_bars')
    else:
        w.clear(z, y, x0, z, y + h - 1, x1)
        w.put(z, y + h - 1, x0, 'stone_brick_stairs', facing='-z', half='top')
        w.put(z, y + h - 1, x1, 'stone_brick_stairs', facing='+z', half='top')
        w.fill(z, y + h - 1, x0 + 1, z, y + h - 1, x1 - 1, 'iron_bars')


def weather(w, seed=1):
    """Light rubble mix so stone walls don't read as flat."""
    w.replace(STONE, RUBBLE, 0.07, seed=seed)


def render_concept(w, scene, title):
    """Render one concept from the shared camera to out/<scene>_iso.png."""
    render(w, iso(**CAMERA), f'out/{scene}_iso.png', title=title, scale=SCALE)


def finish(w, ground, keep_out, next_plots=()):
    """Shared last steps: staked next plots, trees, weathering."""
    for i, j in next_plots:
        plot(w, ground, i, j)
    trees(w, ground, keep_out)
    weather(w)
    return w

