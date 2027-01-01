"""Shared builders for Lothras, the city of the Highneedle style (city code, not library).

Massing helpers: hollow houses with hip roofs, round towers, cones,
solids of revolution (the needles), bridges, thick 3D lines (legs,
struts), small trees and sparse cloud puffs. Every builder places only blocks that can be seen: walls are
shells, isles and decks keep their insides empty.

Conventions follow CLAUDE.md: y is world Y, "floor top at y = N" means
the floor blocks sit at y = N - 1, and every range is inclusive. A footprint
is a set of (x, z) cells.

The city (`lothras.py`) uses `load_mountain()` so it stands on exactly the
site's mountain from `mountain/mountain.py`.
"""
from __future__ import annotations

import math
import os
import sys
from collections import deque

from blockrender import World

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# ------------------------------------------------------------------ shared heights (world Y)
CLOUD_Y = 192            # Minecraft's cloud layer (USER: "cloud height")
WORLD_TOP_Y = 318        # highest block the city may place; the build limit is y 319 (game rule, 320 exclusive)
CITY_LOW_Y = 230         # the city's lowest floor is at or above this (USER: "way higher than
                         # the mountain"; the band 230 to 260 is the brief's reading of it)
CLOUD_PUFFS = 16         # cloud puffs in the overview views (ESTIMATE)


# ------------------------------------------------------------------ the mountain
def load_mountain():
    """The mountain module and its Terrain, built from mountain/mountain.py's
    own spec(), so the city stands on exactly that mountain."""
    sys.path.insert(0, os.path.join(HERE, 'mountain'))
    import mountain as M          # guarded: importing it renders nothing
    from terrain import build
    return M, build(M.spec())


def ground(t, x, z):
    """World Y of the top face of terrain column (x, z) (the block sits one below)."""
    return int(t.y[z, x]) + 1


# ------------------------------------------------------------------ hashing / noise
def rnd(*a):
    """A deterministic number in [0, 1) from integers."""
    n = 0x9E3779B1
    for v in a:
        n = ((n ^ (int(v) & 0xFFFFFFFF)) * 0x85EBCA6B) & 0xFFFFFFFF
        n ^= n >> 13
        n = (n * 0xC2B2AE35) & 0xFFFFFFFF
        n ^= n >> 16
    return (n & 0xFFFFFF) / 0x1000000


# ------------------------------------------------------------------ footprints
def disc(cx, cz, r):
    """Cells of a round footprint centred on cell (cx, cz), radius r (blocks)."""
    rr = (r + 0.5) ** 2
    ir = int(math.ceil(r)) + 1
    return {(x, z) for x in range(cx - ir, cx + ir + 1) for z in range(cz - ir, cz + ir + 1)
            if (x - cx) ** 2 + (z - cz) ** 2 <= rr}


def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def perimeter(cells):
    """Cells with a 4-neighbour outside the footprint."""
    return {(x, z) for x, z in cells if any((x + dx, z + dz) not in cells for dx, dz in N4)}


def components(cells):
    """The 4-connected patches of a footprint, each a set of cells."""
    left, out = set(cells), []
    while left:
        seed = left.pop()
        part, todo = {seed}, deque([seed])
        while todo:
            x, z = todo.popleft()
            for dx, dz in N4:
                c = (x + dx, z + dz)
                if c in left:
                    left.discard(c)
                    part.add(c)
                    todo.append(c)
        out.append(part)
    return out


def edge_distance(cells):
    """Steps from each cell to the nearest cell outside (4-neighbour BFS), rim = 1."""
    d = {}
    q = deque()
    for c in perimeter(cells):
        d[c] = 1
        q.append(c)
    while q:
        x, z = q.popleft()
        for dx, dz in N4:
            n = (x + dx, z + dz)
            if n in cells and n not in d:
                d[n] = d[(x, z)] + 1
                q.append(n)
    return d


# ------------------------------------------------------------------ walls and buildings
def hip_roof(w, x0, z0, x1, z1, y, stair, cap):
    """A hip roof of stairs over the box x0..x1, z0..z1 starting at height y."""
    while x0 <= x1 and z0 <= z1:
        if x0 == x1 or z0 == z1:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    w.put(x, y, z, cap)
            return y
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, stair, facing='+z')
            w.put(x, y, z1, stair, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(x0, y, z, stair, facing='+x')
            w.put(x1, y, z, stair, facing='-x')
        x0, z0, x1, z1, y = x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1
    return y - 1


def house(w, x0, z0, wx, wz, y0, h, wall, roof=None, cap=None, window='glass',
          corner=None, flat=None):
    """A hollow box building on floor top y0 (first wall row at y0): wx by wz,
    h rows of wall, windows every other block, then a hip roof of `roof`
    stairs (with `cap` on the ridge) or a flat top of `flat`. Inside, it is open
    from the floor below (top y0) to its ceiling (y0 + h - 1). Returns the top y."""
    x1, z1 = x0 + wx - 1, z0 + wz - 1
    w.hollow(x0, y0, z0, x1, y0 + h - 1, z1, wall)
    w.clear(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1)   # no floor of its own: it stands on the floor below,
                                                      # so a door at y0 opens level with the street
    if corner:
        for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            w.fill(x, y0, z, x, y0 + h - 1, z, corner)
    if window and h >= 4:
        for yy in range(y0 + 1, y0 + h - 1, 4):
            for x in range(x0 + 1, x1, 2):
                w.put(x, yy + 1 if yy + 1 < y0 + h - 1 else yy, z0, window)
                w.put(x, yy + 1 if yy + 1 < y0 + h - 1 else yy, z1, window)
            for z in range(z0 + 1, z1, 2):
                w.put(x0, yy + 1 if yy + 1 < y0 + h - 1 else yy, z, window)
                w.put(x1, yy + 1 if yy + 1 < y0 + h - 1 else yy, z, window)
    top = y0 + h - 1
    if roof:
        top = hip_roof(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, y0 + h, roof, cap or wall)
    elif flat:
        w.fill(x0, top, z0, x1, top, z1, flat)
    return top


def cylinder(w, cx, cz, y0, y1, r, block, band=None, band_every=0, window=None,
             window_every=0):
    """A round shell (tower body or pillar) from y0 to y1."""
    for x, z in perimeter(disc(cx, cz, r)):
        for yy in range(y0, y1 + 1):
            b = block
            if band and band_every and (yy - y0) % band_every == 0:
                b = band
            elif window and window_every and (yy - y0) % window_every == window_every // 2 \
                    and (x + z) % 3 == 0:
                b = window
            w.put(x, yy, z, b)


def cone(w, cx, cz, y0, h, r0, block, tip=None):
    """A cone (roof or spire) of radius r0 at y0 narrowing to one block at y0 + h - 1."""
    for k in range(h):
        r = r0 * (1 - k / h)
        cur = disc(cx, cz, r) if r >= 0.5 else {(cx, cz)}
        rn = r0 * (1 - (k + 1) / h)
        nxt = disc(cx, cz, rn) if rn >= 0.5 else set()
        for x, z in (cur - nxt) | perimeter(cur):
            w.put(x, y0 + k, z, block)
    if tip:
        w.put(cx, y0 + h, cz, tip)
        w.put(cx, y0 + h + 1, cz, tip)


def tower(w, cx, cz, y0, h, r, wall, roof, window=None, roof_h=None, tip=None, band=None):
    """A round tower: shell, a ring of crenels or a cone roof. Returns the top y."""
    cylinder(w, cx, cz, y0, y0 + h - 1, r, wall, band=band, band_every=6 if band else 0,
             window=window, window_every=5 if window else 0)
    for x, z in disc(cx, cz, r):
        w.put(x, y0 + h - 1, z, wall)
    rh = roof_h or int(r * 2.2) + 2
    cone(w, cx, cz, y0 + h, rh, r + 1, roof, tip=tip)
    return y0 + h + rh + (2 if tip else 0)


def tree(w, x, y, z, h=5, log='oak_log', leaves='oak_leaves'):
    """A small round tree standing on floor top y."""
    for k in range(h):
        w.put(x, y + k, z, log)
    top = y + h - 1
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(-1, 3):
                d = dx * dx + dz * dz + (dy - 0.5) ** 2 * 1.3
                if d <= 5.5 and not (dx == 0 and dz == 0 and dy < 1):
                    if w.get(x + dx, top + dy, z + dz) is None:
                        w.put(x + dx, top + dy, z + dz, leaves)


def grove(w, cells, y, seed, density=0.06, log='oak_log', leaves='oak_leaves', hmin=4, hmax=6):
    """Scatter small trees over the cells (floor top y), keeping them apart."""
    taken = set()
    for x, z in sorted(cells):
        if rnd(seed, x, z) < density and not any((x + dx, z + dz) in taken
                                                  for dx in range(-3, 4) for dz in range(-3, 4)):
            tree(w, x, y, z, hmin + int(rnd(seed, z, x) * (hmax - hmin + 1)), log, leaves)
            taken.add((x, z))


# ------------------------------------------------------------------ lines: bridges, legs, chains
MAX_SLOPE = 0.5          # a walkable deck rises at most half a block per block (a slab step; blockrender.walk)


def bridge_arch(L, ya, yb, arch):
    """The arch a deck of length L from floor top ya to yb can take and still rise at most
    MAX_SLOPE per block: the requested arch, lowered on short spans."""
    room = MAX_SLOPE * L - abs(yb - ya)
    assert room >= 0, f'a deck rising {abs(yb - ya)} over {L:.1f} blocks is too steep to walk'
    return max(0.0, min(arch, 0.95 * room / 4))


def bridge_surface(ya, yb, arch, t):
    """The deck's walking surface (floor top, in blocks) at t in [0, 1] along a bridge, rounded to
    half blocks: whole numbers on full deck blocks, halves on slabs."""
    f = ya + (yb - ya) * t + arch * 4 * t * (1 - t)
    return math.floor(f * 2 + 0.5) / 2


def bridge(w, a, b, ya, yb, width, deck_block, rail=None, arch=0, under=None, slab=None):
    """A straight walkable bridge from cell a to cell b (x, z): its floor top rises from ya to yb
    (plus an arch at mid-span, lowered where it would be steeper than MAX_SLOPE) in half-block
    steps, so a player crosses without jumping (blockrender.walk). The walking path is `width`
    blocks wide and clear; `rail` blocks stand on an edge row of deck either side of it, never on
    the path. Each cell's deck is a `deck_block` under a whole-block surface, or that block with a
    bottom `slab` on it under a half; `under` goes one below the deck. Returns the mid-span point
    (x, y, z) and the arch used."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / L, (bz - az) / L
    arch = bridge_arch(L, ya, yb, arch)
    hw = width / 2
    reach = hw + (1 if rail else 0)
    xs = range(int(min(ax, bx) - reach - 1), int(max(ax, bx) + reach + 2))
    zs = range(int(min(az, bz) - reach - 1), int(max(az, bz) + reach + 2))
    for x in xs:
        for z in zs:
            px, pz = x + 0.5 - (ax + 0.5), z + 0.5 - (az + 0.5)
            s = px * ux + pz * uz
            if s < 0 or s > L:
                continue
            d = abs(px * uz - pz * ux)
            if d > reach:
                continue
            fy = bridge_surface(ya, yb, arch, s / L)
            base = math.floor(fy)
            w.put(x, base - 1, z, deck_block)
            if under:
                w.put(x, base - 2, z, under)
            if d > hw:                                   # the edge row: a rail on the deck
                w.put(x, base, z, rail)
                if fy > base:                            # beside a slab: the rail stands as high as on a full deck
                    w.put(x, base + 1, z, rail)
                    w.put(x, base, z, deck_block)
            elif fy > base:
                w.put(x, base, z, slab or deck_block, **({'half': 'bottom'} if slab else {}))
            if d <= hw:                                    # a clear path, 3 high: nothing left standing on it
                clear_from = base + 1 if fy > base else base
                for y in range(clear_from, clear_from + 3):
                    w.remove(x, y, z)
    return ((ax + bx) / 2 + 0.5, bridge_surface(ya, yb, arch, 0.5) + 1, (az + bz) / 2 + 0.5), arch


def thick_line(p0, p1, r):
    """Cells (x, y, z) within r of the segment p0-p1 (3D), as a set."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    L = math.dist(p0, p1)
    n = max(1, int(L * 2))
    ir = int(math.ceil(r))
    offs = [(dx, dy, dz) for dx in range(-ir, ir + 1) for dy in range(-ir, ir + 1)
            for dz in range(-ir, ir + 1) if dx * dx + dy * dy + dz * dz <= r * r + 0.3]
    out = set()
    for i in range(n + 1):
        t = i / n
        cx = int(math.floor(x0 + (x1 - x0) * t))
        cy = int(math.floor(y0 + (y1 - y0) * t))
        cz = int(math.floor(z0 + (z1 - z0) * t))
        for dx, dy, dz in offs:
            out.add((cx + dx, cy + dy, cz + dz))
    return out


N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def put_shell(w, cells, block_at, keep=None):
    """Place the cells of a 3D set that have a face open to the outside;
    block_at(x, y, z) picks each block; keep(x, y, z), if given, filters them."""
    for x, y, z in cells:
        if keep and not keep(x, y, z):
            continue
        if any((x + dx, y + dy, z + dz) not in cells for dx, dy, dz in N6):
            w.put(x, y, z, block_at(x, y, z))


def leg(w, p0, p1, r, block, band=None, band_every=8):
    """A slender inclined or upright leg (thick line), banded along its height."""
    def pick(x, y, z):
        return band if band and y % band_every == 0 else block
    put_shell(w, thick_line(p0, p1, r), pick)


# ------------------------------------------------------------------ clouds
def clouds(w, y, seed, n, size, keep=lambda x, z: True, block='white_wool'):
    """Sparse flat cloud puffs at height y over a size x size area: each a few
    overlapping flattened ellipsoids, 2 to 4 blocks thick, around (never over)
    blocks already there. keep(x, z) rejects puff centres (to leave the
    mountain in view)."""
    placed = 0
    tries = 0
    while placed < n and tries < n * 40:
        tries += 1
        cx = int(rnd(seed, tries, 1) * size)
        cz = int(rnd(seed, tries, 2) * size)
        if not keep(cx, cz):
            continue
        placed += 1
        for k in range(3 + int(rnd(seed, tries, 3) * 3)):
            ox = cx + int((rnd(seed, tries, k, 4) - 0.5) * 14)
            oz = cz + int((rnd(seed, tries, k, 5) - 0.5) * 10)
            rx = 4 + rnd(seed, tries, k, 6) * 5
            rz = 3 + rnd(seed, tries, k, 7) * 3
            ry = 1.2 + rnd(seed, tries, k, 8) * 1.3
            for x in range(int(ox - rx), int(ox + rx) + 1):
                for z in range(int(oz - rz), int(oz + rz) + 1):
                    q = ((x - ox) / rx) ** 2 + ((z - oz) / rz) ** 2
                    if q > 1 or not (0 <= x < size and 0 <= z < size):
                        continue
                    hgt = ry * math.sqrt(1 - q)
                    for yy in range(int(round(y - hgt * 0.4)), int(round(y + hgt)) + 1):
                        if (x, yy, z) not in w.blocks:      # never over a needle or a tower
                            w.put(x, yy, z, block)


def copy(world):
    w = World()
    w.blocks.update(world.blocks)
    return w


def check_limits(w, low=CITY_LOW_Y):
    """The city's highest block stays at or below WORLD_TOP_Y."""
    top = max(y for _, y, _ in w.blocks)
    assert top <= WORLD_TOP_Y, f'block at y {top} above the limit {WORLD_TOP_Y}'
    return top


# ------------------------------------------------------------------ placing houses
def place_lots(cells, seed, n, sizes, taken=None, gap=1, tries=600):
    """Pick up to n non-overlapping rectangles (x0, z0, wx, wz) wholly inside
    `cells`, at least `gap` apart from each other and from `taken` cells.
    Deterministic for a seed. Adds the lots (with the gap) to `taken`."""
    taken = taken if taken is not None else set()
    cl = sorted(cells)
    lots = []
    for i in range(tries):
        if len(lots) >= n:
            break
        x0, z0 = cl[int(rnd(seed, i, 1) * len(cl))]
        wx, wz = sizes[int(rnd(seed, i, 2) * len(sizes))]
        if rnd(seed, i, 3) < 0.5:
            wx, wz = wz, wx
        fp = rect(x0, z0, x0 + wx - 1, z0 + wz - 1)
        halo = rect(x0 - gap, z0 - gap, x0 + wx - 1 + gap, z0 + wz - 1 + gap)
        if not fp <= cells or halo & taken:
            continue
        taken |= halo
        lots.append((x0, z0, wx, wz))
    return lots


# ------------------------------------------------------------------ the three overview views of the city
def summit_point(t):
    z, x = divmod(int(t.y.argmax()), t.y.shape[1])
    return x, int(t.y.max()), z


def cloud_keep(t, clear=34):
    """Leave the front of the mountain in view in the front-left iso: no puff
    centre on the viewer's side of the summit, near the line of sight."""
    sx, _, sz = summit_point(t)

    def keep(x, z):
        u, v = (x - sx) + (z - sz), (x - sx) - (z - sz)
        return u > 20 or abs(v) > 2 * clear + 40
    return keep


def render_city(slug, name, t, city, iso_labels, front_labels, close_labels, close_clip,
                levels, tagline, close_note=None, seed=3, views=('iso', 'front', 'close')):
    """Write out/<slug>_{iso,front,close}.png for the city (those in views) and return the full world
    (terrain and city, stairwells carved).

    levels: [(y, text)] dashed guides on the front elevation (the city's
    floors); the cloud layer and the summit are added here."""
    import time
    from blockrender import render, iso, ortho
    t0 = time.time()
    full = copy(t.world)
    full.blocks.update(city.blocks)
    carve(full, city)
    top = check_limits(full)
    sky = copy(full)
    clouds(sky, CLOUD_Y, seed, CLOUD_PUFFS, t.y.shape[0], cloud_keep(t))
    sx, sy, sz = summit_point(t)
    out = f'out/{slug}'
    if 'iso' in views:
        render(sky, iso('front-left'), f'{out}_iso.png',
               title=f'{name}, from the front-left',
               note=f'{tagline} White puffs: the cloud layer at y {CLOUD_Y}.',
               labels=iso_labels, min_long_side=2800, refine=True)
    size = t.y.shape[0]
    guides = [((0, CLOUD_Y, -1), (size, CLOUD_Y, -1)), ((0, sy + 1, -1), (size, sy + 1, -1))]
    guides += [((0, y, -1), (size, y, -1)) for y, _ in levels]
    if 'front' in views:
        render(sky, ortho('front'), f'{out}_front.png', ruler=True, ruler_vtitle='world Y',
               title=f'{name}, front elevation, world Y on the ruler',
               note='Dashed: the summit, the cloud layer and the city levels.',
               labels=front_labels, guides=guides, min_long_side=2400)
    if 'close' in views:
        render(full, iso('front-left'), f'{out}_close.png', clip=close_clip,
               title=f'{name}, the city close up',
               note=close_note, labels=close_labels, min_long_side=2600, refine=True)
    print(f'{name}: {len(city.blocks)} city blocks, top y {top}, rendered in {time.time() - t0:.1f} s')
    return full


def carve(full, city):
    """Remove the terrain blocks in the cells a city marks as air (`city.carve`, optional):
    stairwells and tunnels through the mountain."""
    for c in getattr(city, 'carve', ()):
        if c not in city.blocks:
            full.blocks.pop(c, None)


def front_point(world, pred):
    """The centre of the -x face of the block nearest the front-left viewer
    (smallest x + z) among those with pred(x, y, z): a label anchor that the
    front-left iso can see."""
    x, y, z = min((p for p in world.blocks if pred(*p)), key=lambda p: (p[0] + p[2], -p[1]))
    return (x, y + 0.5, z + 0.5)


# ------------------------------------------------------------------ more shapes
def solid_of_revolution(cx, cz, y0, y1, radius_at, rmax):
    """Cells (x, y, z) inside radius_at(y, angle) round (cx, cz), y0..y1 (a needle,
    a corbel, a twisted spire)."""
    out = set()
    for y in range(y0, y1 + 1):
        for x in range(cx - rmax, cx + rmax + 1):
            for z in range(cz - rmax, cz + rmax + 1):
                dx, dz = x - cx, z - cz
                r = radius_at(y, math.atan2(dz, dx))
                if r > 0 and math.hypot(dx, dz) <= r + 0.5:
                    out.add((x, y, z))
    return out


def rock_pick(rocks=('stone', 'andesite', 'stone', 'deepslate')):
    """Block chooser for rock: the mountain's 4-block bands, slightly wavy."""
    def pick(x, y, z):
        wob = int(2 * math.sin(x * 0.4 + z * 0.23))
        return rocks[((y + wob) // 4) % len(rocks)]
    return pick


def from_peak(t, hang=4, summit_y=None):
    """Filter for a solid grown out of the peak: above the ground, and below the
    summit at most `hang` blocks above the ground under it (no overhangs)."""
    sy = summit_y if summit_y is not None else int(t.y.max())

    def keep(x, y, z):
        if not (0 <= x < t.y.shape[1] and 0 <= z < t.y.shape[0]):
            return True
        g = ground(t, x, z)
        return y >= g and (y >= sy or y <= g + hang)
    return keep


def rim_toward(a, ra, b, inset=2):
    """The cell on the rim of a round footprint at a (x, z), radius ra, facing
    point b, `inset` blocks in (a bridge's end)."""
    (ax, az), (bx, bz) = a, b
    d = math.hypot(bx - ax, bz - az)
    return (int(round(ax + (bx - ax) * (ra - inset) / d)), int(round(az + (bz - az) * (ra - inset) / d)))


# ------------------------------------------------------------------ stairs between tiers
SIDES = {'-z': ((1, 0), (0, 1)), '+x': ((0, 1), (-1, 0)), '+z': ((-1, 0), (0, -1)), '-x': ((0, -1), (1, 0))}
# a side's rotation, as the world (x, z) of the canonical axes: the flight is planned on the -z side,
# climbing +x; on side '+x' it stands on the +x side, climbing +z, and so on (exact quarter turns)


def to_world(cx, cz, side, dx, dz):
    """The world cell of canonical offset (dx, dz) from centre (cx, cz) on a side."""
    (ax, az), (bx, bz) = SIDES[side]
    return cx + dx * ax + dz * bx, cz + dx * az + dz * bz


def side_dir(side, d):
    """The world facing ('+x', '-z'...) of a canonical one on a side."""
    vx, vz = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[d]
    (ax, az), (bx, bz) = SIDES[side]
    wx, wz = vx * ax + vz * bx, vx * az + vz * bz
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(wx, wz)]


def tier_flight(r, nr, rise, widths=(3, 2), landings=(3, 2), walkway=2, approach=2):
    """Plan a walkable flight of stairs from a tier of radius r up `rise` blocks to the tier of
    radius nr above it, in canonical offsets from the needle's axis: on the -z side, along the
    front of the upper terrace wall, climbing +x. The flight is `width` stairs wide (the first of
    `widths` that fits), one stair per block of rise, from `approach` blocks of lower floor to a
    landing (the first of `landings` blocks wide that fits) that runs from the flight to the upper floor's rim. Every cell of
    approach, flight and landing row stays on the lower floor's walkable cells (inside its parapet),
    and `walkway` rows of them stay free outside the flight along its length, so the floor stays
    passable 2 wide past it and round to its foot.
    Returns {'width', 'approach', 'stairs': [(dx, k, dz)], 'landing': [(dx, dz)], 'rim': [(dx, dz)]}
    or None when it does not fit."""
    lower = edge_distance(disc(0, 0, r))
    upper = disc(0, 0, nr)
    for width, landing in [(wd, ld) for wd in widths for ld in landings]:
        rows = [-(nr + 1 + j) for j in range(width)]
        n = rise + approach + landing                # approach, stairs, landing columns
        a0 = -(n // 2)
        for shift in sorted(range(-n, n + 1), key=abs):
            a = a0 + shift
            cols = range(a, a + n)
            walk = [rows[-1] - 1 - j for j in range(walkway)]
            if not all(lower.get((x, z), 0) >= 2 for x in cols for z in rows + walk):
                continue
            stairs = [(a + approach + k, k, z) for k in range(rise) for z in rows]
            land, rim = [], []
            for x in range(a + approach + rise, a + n):
                z = rows[0]
                while (x, z) not in upper:
                    land.append((x, z))
                    z += 1
                    if z > 0:
                        break
                rim.append((x, z))
                land += [(x, zz) for zz in rows[1:]]
            if not all(lower.get(c, 0) >= 2 or c in upper for c in land):
                continue
            return dict(width=width, landing_w=landing, approach=[(x, z) for x in range(a, a + approach) for z in rows], stairs=stairs,
                        landing=land, rim=rim)
    return None
