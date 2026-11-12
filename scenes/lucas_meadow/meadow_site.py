"""Shared site for the Lucas meadow concepts.

The site comes from one player screenshot (no measurements): a rolling
grassy sunflower meadow that steps down in 1-block grass terraces toward a
lake, with an existing small oak-plank house on the lower slope near the
lake. Every number below is an ESTIMATE read off that screenshot; correct
them here and all six concept scenes follow.

Coordinates as in CLAUDE.md: x left->right across the front of the site,
y up, z into the site (toward the lake). Ranges are inclusive. "Ground at
y=N" means the walking surface is at N (grass blocks at y=N-1).

Layout (top view, front of the site at the bottom):

    z 55 +--------------------------------------+
         |  lake (back strip, widest at left)   |
         |    .-------.                         |
         |    | house |  terrace 1              |
         |    '-------'  terrace 2              |
         |               terrace 3              |
         |               upper meadow = build   |
    z 0  +--------------------------------------+
         x 0                                 x 47
"""
import math
import random

from blockrender import World, render, iso, L

# ---------------------------------------------------------------- site (all ESTIMATE)
SITE_X = (0, 47)            # ESTIMATE: site about 48 blocks wide
SITE_Z = (0, 55)            # ESTIMATE: ~48 deep of meadow, then open lake to z 55
BASE_Y = -3                 # ESTIMATE: bottom of the diorama slab (cosmetic)
TOP_GROUND = 4              # ESTIMATE: upper meadow surface; each terrace 1 lower
# Downhill distance d = z + SLANT * (SITE_X[1] - x) + wiggle(x); the ground
# drops one block at each threshold, so terraces run diagonally and the lake
# is widest at the back left, behind the house.
SLANT = 0.25                # ESTIMATE: slope also falls gently to the left
TERRACE_D = (22, 28, 34)    # ESTIMATE: three 1-block steps down toward the lake
LAKE_D = 44                 # ESTIMATE: shoreline
LAKE_SURFACE = 0            # ESTIMATE: water one block below the lowest grass (y=1)
LAKE_DEPTH = 2              # ESTIMATE: water blocks deep (cosmetic)

# Build zone: the upper meadow (ground TOP_GROUND), front right, roughly
# x 16-45, z 2-18 (builds level their own pads).
BUILD_ZONE = (16, 45, 2, 18)  # ESTIMATE

# ---------------------------------------------------------------- existing house (kept)
HOUSE_X = (6, 12)           # ESTIMATE: 7 wide, back left
HOUSE_Z = (26, 32)          # ESTIMATE: 7 deep, on the lowest terrace near the lake
HOUSE_GROUND = 1            # ESTIMATE: sits on the lowest terrace
HOUSE_WALL_H = 4            # ESTIMATE: 4-tall walls
HOUSE_PAD = 1               # ground levelled 1 block around the house

N_SUNFLOWERS = 26           # ESTIMATE: "a few" scattered sunflowers
FLOWER_SEED = 7

CAMERA = dict(view='front-left')   # same camera for every concept
SCALE = 19                  # px per block, fixed so the six renders compare 1:1


def _wiggle(x):
    return 1.1 * math.sin(x * 0.45) + 0.8 * math.sin(x * 0.17 + 1.0)


def natural_ground(x, z):
    """Walking-surface height of the untouched site, or None for lake."""
    in_pad = (HOUSE_X[0] - HOUSE_PAD <= x <= HOUSE_X[1] + HOUSE_PAD and
              HOUSE_Z[0] - HOUSE_PAD <= z <= HOUSE_Z[1] + HOUSE_PAD)
    if in_pad:
        return HOUSE_GROUND
    d = z + SLANT * (SITE_X[1] - x) + _wiggle(x)
    if d >= LAKE_D:
        return None
    return TOP_GROUND - sum(1 for t in TERRACE_D if d >= t)


def build_site():
    """Terrain, terraces and lake. Returns (world, ground) where ground is a
    dict (x, z) -> walking-surface y (None over water)."""
    w = World()
    ground = {}
    for x in range(SITE_X[0], SITE_X[1] + 1):
        for z in range(SITE_Z[0], SITE_Z[1] + 1):
            g = natural_ground(x, z)
            ground[(x, z)] = g
            if g is None:
                bed = LAKE_SURFACE - LAKE_DEPTH
                w.fill(x, BASE_Y, z, x, bed - 1, z, 'dirt')
                w.fill(x, bed, z, x, LAKE_SURFACE - 1, z, 'water')
            else:
                w.fill(x, BASE_Y, z, x, g - 2, z, 'dirt')
                w.put(x, g - 1, z, 'grass_block')
    return w, ground


def level(w, ground, x0, x1, z0, z1, y, top='grass_block'):
    """Flatten a rectangle so its walking surface is at y (fills or cuts)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.clear(x, y, z, x, y + 12, z)
            w.fill(x, BASE_Y, z, x, y - 2, z, 'dirt')
            w.put(x, y - 1, z, top)
            ground[(x, z)] = y


def surface(w, ground, x, z, name):
    """Replace the top ground block of a column (paths, farmland, gravel)."""
    g = ground.get((x, z))
    if g is not None:
        w.put(x, g - 1, z, name)


def house(w, wall='oak_planks', post=None, roof='oak_stairs', roof_top='oak_slab',
          ridge=None, floor=None, door='dark_oak_door', window='glass_pane'):
    """The existing house: fixed footprint HOUSE_X x HOUSE_Z, 4-tall walls,
    low two-step gable roof (ridge along z). Materials can be restyled per
    concept; the footprint and position never change."""
    x0, x1 = HOUSE_X
    z0, z1 = HOUSE_Z
    y0 = HOUSE_GROUND
    top = y0 + HOUSE_WALL_H - 1
    w.fill(x0, y0 - 1, z0, x1, y0 - 1, z1, floor or wall)
    w.hollow(x0, y0, z0, x1, top, z1, wall)
    w.clear(x0 + 1, y0, z0 + 1, x1 - 1, top, z1 - 1)
    if post:
        for x in (x0, x1):
            for z in (z0, z1):
                w.fill(x, y0, z, x, top, z, post)
    xm = (x0 + x1) // 2
    w.clear(xm, y0, z0, xm, y0 + 1, z0)
    w.door(xm, y0, z0, door, facing='-z')
    for x in (x0 + 1, x1 - 1):
        w.put(x, y0 + 1, z0, window)
    for z in (z0 + 2, z1 - 2):
        w.put(x0, y0 + 1, z, window)
        w.put(x1, y0 + 1, z, window)
    # low roof: stair, top slab, stair, top slab, ridge slab (half-pitch)
    yr = top + 1
    for z in range(z0 - 1, z1 + 2):
        w.put(x0 - 1, yr, z, roof, facing='+x')
        w.put(x1 + 1, yr, z, roof, facing='-x')
        w.put(x0, yr, z, roof_top, half='top')
        w.put(x1, yr, z, roof_top, half='top')
        w.put(x0 + 1, yr + 1, z, roof, facing='+x')
        w.put(x1 - 1, yr + 1, z, roof, facing='-x')
        w.put(x0 + 2, yr + 1, z, roof_top, half='top')
        w.put(x1 - 2, yr + 1, z, roof_top, half='top')
        w.put(xm, yr + 2, z, ridge or roof_top)
    # gable ends
    for z in (z0, z1):
        w.fill(x0 + 1, yr, z, x1 - 1, yr, z, wall)
        w.put(xm, yr + 1, z, wall)


HOUSE_LABEL_AT = ((HOUSE_X[0] + HOUSE_X[1] + 1) / 2, HOUSE_GROUND + 6, HOUSE_Z[0])


def house_label(side='left'):
    return L('Existing house (kept)', HOUSE_LABEL_AT, side=side)


def gable_roof(w, x0, x1, z0, z1, y, roof, fill, axis='z', overhang=1, ridge=None):
    """Full-pitch gable roof over the box x0..x1, z0..z1 starting at height y.
    axis is the ridge direction ('z': slopes face -x/+x, gable ends at z0/z1;
    'x': slopes face -z/+z, gable ends at x0/x1). Gable triangles use `fill`."""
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
        # gable-end fill under this course
        if l + 1 <= r - 1:
            for v in (a0, a1):
                for u in range(max(l + 1, lo), min(r - 1, hi) + 1):
                    put(u, yy, v, fill)
        i += 1
    return y + i


def path(w, ground, pts, name='dirt_path', width=1):
    """Paint a path on the ground through points (x, z), going x first then z
    between consecutive points (only on grass)."""
    def paint(x, z):
        for dx in range(width):
            for dz in range(width):
                g = ground.get((x + dx, z + dz))
                b = w.get(x + dx, g - 1, z + dz) if g is not None else None
                if b is not None and b.name == 'grass_block' and \
                        w.get(x + dx, g, z + dz) is None:
                    w.put(x + dx, g - 1, z + dz, name)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        sx = 1 if bx >= ax else -1
        for x in range(ax, bx + sx, sx):
            paint(x, az)
        sz = 1 if bz >= az else -1
        for z in range(az, bz + sz, sz):
            paint(bx, z)


def pad(w, ground, x0, x1, z0, z1, top='grass_block', at=None):
    """Level a building pad at the natural ground of its centre (or `at`);
    returns the pad's walking-surface height."""
    g = at if at is not None else ground[((x0 + x1) // 2, (z0 + z1) // 2)]
    level(w, ground, x0, x1, z0, z1, g, top=top)
    return g


def cottage(w, x0, x1, z0, z1, g, wall='oak_planks', post='oak_log', roof='spruce_stairs',
            base='cobblestone', wall_h=3, axis='z', door=('-z', None), window='glass_pane',
            ridge=None):
    """Simple cottage: base course, plank walls with log corners, gable roof,
    a door on side door[0] (at offset door[1] or the middle) and windows."""
    w.fill(x0, g - 1, z0, x1, g - 1, z1, base)
    w.hollow(x0, g, z0, x1, g + wall_h - 1, z1, wall)
    w.clear(x0 + 1, g, z0 + 1, x1 - 1, g + wall_h - 1, z1 - 1)
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, g, z, x, g + wall_h - 1, z, post)
    side, off = door
    if side in ('-z', '+z'):
        dz = z0 if side == '-z' else z1
        dx = x0 + off if off is not None else (x0 + x1) // 2
        w.clear(dx, g, dz, dx, g + 1, dz)
        w.door(dx, g, dz, 'dark_oak_door', facing=side)
        for x in range(x0 + 1, x1):
            if abs(x - dx) >= 2 and (x - dx) % 2 == 0:
                w.put(x, g + 1, dz, window)
    else:
        dx = x0 if side == '-x' else x1
        dz = z0 + off if off is not None else (z0 + z1) // 2
        w.clear(dx, g, dz, dx, g + 1, dz)
        w.door(dx, g, dz, 'dark_oak_door', facing=side)
        for z in range(z0 + 1, z1):
            if abs(z - dz) >= 2 and (z - dz) % 2 == 0:
                w.put(dx, g + 1, z, window)
    return gable_roof(w, x0, x1, z0, z1, g + wall_h, roof, wall, axis=axis, ridge=ridge)


def tree(w, x, y, z, log='oak_log', leaves='oak_leaves', trunk=4, r=2):
    """Simple round-ish tree with its trunk base at (x, y, z)."""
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


def sunflowers(w, ground, n=N_SUNFLOWERS, seed=FLOWER_SEED, keep_out=()):
    """Scatter sunflowers on free grass (never inside keep_out rectangles
    (x0, x1, z0, z1) or next to anything already standing there)."""
    rng = random.Random(seed)
    cells = sorted(ground)
    placed, tries = 0, 0
    while placed < n and tries < 4000:
        tries += 1
        x, z = rng.choice(cells)
        g = ground[(x, z)]
        if g is None or w.get(x, g - 1, z) is None or w.get(x, g - 1, z).name != 'grass_block':
            continue
        if any(a <= x <= b and c <= z <= d for a, b, c, d in keep_out):
            continue
        if any(w.get(x + dx, g + dy, z + dz) is not None
               for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1)):
            continue
        w.put(x, g, z, 'sunflower', height=1.6)
        placed += 1


def render_concept(w, scene, title, labels):
    """Render one concept from the shared camera to out/<scene>_iso.png."""
    render(w, iso(**CAMERA), f'out/{scene}_iso.png', title=title, labels=labels,
           scale=SCALE)
