"""Shared builders for the cloudreach city concepts (style code, not library).

Massing helpers at concept level: floating isles with rocky undersides,
flat decks, hollow houses with hip roofs, round towers, domes, cones,
bridges, thick 3D lines (legs, struts, chains), small trees and sparse
cloud puffs. Every builder places only blocks that can be seen: walls are
shells, isles and decks keep their insides empty.

Conventions follow CLAUDE.md: y is world Y, "floor top at y = N" means
the floor blocks sit at y = N - 1, and every range is inclusive. A footprint
is a set of (x, z) cells.

The concepts (`<concept>/<concept>.py`) and the comparison sheet use
`load_mountain()` so every one of them stands on the same, unchanged
mountain from `mountain/mountain.py`.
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
WORLD_TOP_Y = 318        # highest block any concept may place; the build limit is y 319 (game rule, 320 exclusive)
CITY_LOW_Y = 230         # every concept's lowest city floor is at or above this (USER: "way higher than
                         # the mountain"; the band 230 to 260 is the brief's reading of it)
CLOUD_PUFFS = 16         # cloud puffs in the overview views (ESTIMATE)


# ------------------------------------------------------------------ the mountain
def load_mountain():
    """The mountain module and its Terrain, built from mountain/mountain.py's
    own spec(), so every concept stands on exactly that mountain."""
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


def blob(cx, cz, r, wobble=0.18, seed=0, lobes=(2, 3, 5)):
    """A rounded, irregular footprint: radius r varied by a few sine lobes."""
    ph = [rnd(seed, k) * 2 * math.pi for k in range(len(lobes))]
    amp = [wobble * rnd(seed, 10 + k) + wobble * 0.5 for k in range(len(lobes))]

    def radius(th):
        return r * (1 + sum(a * math.sin(n * th + p) for a, n, p in zip(amp, lobes, ph)) / len(lobes))
    ir = int(r * (1 + wobble * 2)) + 2
    out = set()
    for x in range(cx - ir, cx + ir + 1):
        for z in range(cz - ir, cz + ir + 1):
            dx, dz = x - cx, z - cz
            if math.hypot(dx, dz) <= radius(math.atan2(dz, dx)) + 0.5:
                out.add((x, z))
    return out


def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def octagon(cx, cz, hx, hz, cut):
    """An axis-aligned rectangle (half-sizes hx, hz) with its corners cut by `cut`."""
    return {(x, z) for x in range(cx - hx, cx + hx + 1) for z in range(cz - hz, cz + hz + 1)
            if abs(x - cx) + abs(z - cz) <= hx + hz - cut}


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def perimeter(cells):
    """Cells with a 4-neighbour outside the footprint."""
    return {(x, z) for x, z in cells if any((x + dx, z + dz) not in cells for dx, dz in N4)}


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


# ------------------------------------------------------------------ isles and decks
def isle(w, cells, floor_y, depth, seed=0, top='grass_block', soil='dirt',
         rocks=('stone', 'andesite', 'stone', 'deepslate'), tip='dripstone_block',
         spikes=0.05, profile=0.75):
    """A floating island: a flat top (floor top at floor_y) over an inverted,
    craggy cone of rock with stalactite spikes hanging from it.

    depth: how far the underside reaches below the floor at the deepest point.
    Only the top, the underside and the exposed sides are placed. Returns the
    lowest y placed."""
    ed = edge_distance(cells)
    emax = max(ed.values())
    bottom = {}
    for (x, z), e in ed.items():
        f = (e / emax) ** profile
        lump = 0.22 * (math.sin(x * 0.31 + seed) + math.sin(z * 0.27 - seed * 1.7)
                       + math.sin((x + z) * 0.19 + seed * 0.6))
        d = depth * f * (1 + lump * 0.5)
        if rnd(seed, x, z) < spikes and e > 2:          # a stalactite cluster
            d += depth * (0.15 + 0.35 * rnd(seed, z, x, 3)) * f ** 0.3
        bottom[(x, z)] = floor_y - 1 - max(1, int(round(d)))
    # neighbours of a spike hang a little lower too, so spikes taper
    for (x, z), b in list(bottom.items()):
        nb = [bottom.get((x + dx, z + dz), floor_y) for dx, dz in N4]
        lo = min(nb)
        if lo < b - 4:
            bottom[(x, z)] = (b + lo) // 2 + 2
    low = floor_y
    for (x, z), b in bottom.items():
        nb = max(bottom.get((x + dx, z + dz), floor_y) for dx, dz in N4)
        hi = min(floor_y - 1, nb - 1)
        ys = set(range(b, hi + 1)) | {b, floor_y - 1}
        for yy in ys:
            k = floor_y - 1 - yy
            if k == 0:
                blk = top
            elif k <= 2:
                blk = soil
            elif yy - b < 2 and floor_y - b > depth * 0.7:
                blk = tip
            else:
                wob = int(2 * math.sin(x * 0.4 + z * 0.23 + seed))
                blk = rocks[((yy + wob) // 4) % len(rocks)]
            w.put(x, yy, z, blk)
        low = min(low, b)
    return low


def deck(w, cells, floor_y, thick, top, side=None, under=None):
    """A flat platform: top layer at floor_y - 1, its rim down `thick` blocks,
    and an underside layer. Inside left empty."""
    side = side or top
    under = under or side
    rim = perimeter(cells)
    for x, z in cells:
        w.put(x, floor_y - 1, z, top)
        w.put(x, floor_y - thick, z, under)
    for x, z in rim:
        for yy in range(floor_y - thick, floor_y - 1):
            w.put(x, yy, z, side)


def stepped_underside(w, cells, floor_y, steps, block, band=None, band_every=0):
    """An inverted ziggurat under a platform: each step `steps[i] = (inset, drop)`
    shrinks the footprint by a further `inset` and goes `drop` blocks deeper. Returns the
    lowest y placed."""
    ed = edge_distance(cells)
    y = floor_y - 1
    k = 0
    cur = set(cells)
    total = 0
    for inset, drop in steps:
        total += inset
        nxt = {c for c in cur if ed[c] > total}
        lo = y - drop
        rim = cur - nxt if nxt else cur
        for x, z in rim:            # the step's underside face
            w.put(x, lo, z, block if not band or (k % 2) else band)
        for x, z in perimeter(cur):  # the step's outer wall
            for yy in range(lo, y):
                b = band if band and band_every and (yy % band_every == 0) else block
                w.put(x, yy, z, b)
        cur, y, k = nxt, lo, k + 1
        if not cur:
            break
    for x, z in cur:
        w.put(x, y, z, block)
    return y


# ------------------------------------------------------------------ walls and buildings
def wall_ring(w, cells, floor_y, h, block, crenel=True, skip=()):
    """A wall along the footprint's rim, h high, crenellated on alternate cells."""
    for x, z in perimeter(cells):
        if (x, z) in skip:
            continue
        for yy in range(floor_y, floor_y + h):
            w.put(x, yy, z, block)
        if crenel and (x + z) % 2 == 0:
            w.put(x, floor_y + h, z, block)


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
    stairs (with `cap` on the ridge) or a flat top of `flat`. Returns the top y."""
    x1, z1 = x0 + wx - 1, z0 + wz - 1
    w.hollow(x0, y0, z0, x1, y0 + h - 1, z1, wall)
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


def dome(w, cx, cz, y0, r, block, tip=None, squash=1.0):
    """A hemispherical shell on y0 (its rim at y0), height r * squash."""
    cells = disc(cx, cz, r)
    hgt = {(x, z): int(round(math.sqrt(max(0.0, (r + 0.5) ** 2 - (x - cx) ** 2 - (z - cz) ** 2)) * squash))
           for x, z in cells}
    for (x, z), hh in hgt.items():
        lo = min(hgt.get((x + dx, z + dz), -1) for dx, dz in N4) + 1
        for yy in range(max(0, min(lo, hh)), hh + 1):
            w.put(x, y0 + yy, z, block)
    if tip:
        top = y0 + max(hgt.values())
        for k in range(1, 4):
            w.put(cx, top + k, cz, tip)
    return y0 + max(hgt.values())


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
def bridge(w, a, b, ya, yb, width, deck_block, rail=None, arch=0, under=None):
    """A straight bridge from cell a to cell b (x, z), floor top rising from ya to
    yb (plus an arch of `arch` blocks at mid-span), `width` blocks wide, rails
    on its edges. Returns the mid-span point (x, y, z)."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / L, (bz - az) / L
    hw = width / 2
    xs = range(int(min(ax, bx) - hw - 1), int(max(ax, bx) + hw + 2))
    zs = range(int(min(az, bz) - hw - 1), int(max(az, bz) + hw + 2))
    for x in xs:
        for z in zs:
            px, pz = x + 0.5 - (ax + 0.5), z + 0.5 - (az + 0.5)
            s = px * ux + pz * uz
            if s < 0 or s > L:
                continue
            d = abs(px * uz - pz * ux)
            if d > hw:
                continue
            t = s / L
            fy = int(round(ya + (yb - ya) * t + arch * 4 * t * (1 - t)))
            w.put(x, fy - 1, z, deck_block)
            if under:
                w.put(x, fy - 2, z, under)
            if rail and d > hw - 1:
                w.put(x, fy, z, rail)
    return ((ax + bx) / 2 + 0.5, (ya + yb) / 2 + arch + 1, (az + bz) / 2 + 0.5)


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


def chain_line(w, p0, p1, link_a, link_b, link=3, keep=None):
    """A heavy chain or cable from p0 to p1, about 2 blocks thick, its links
    alternating two blocks every `link` blocks along it."""
    L = math.dist(p0, p1)

    def pick(x, y, z):
        t = ((x - p0[0]) * (p1[0] - p0[0]) + (y - p0[1]) * (p1[1] - p0[1])
             + (z - p0[2]) * (p1[2] - p0[2])) / L
        return link_a if int(t // link) % 2 == 0 else link_b
    put_shell(w, thick_line(p0, p1, 0.9), pick, keep)


def helix_stair(w, cx, cz, y0, y1, r, block, turn=24):
    """A spiral ramp of slabs round (cx, cz) from y0 to y1, radius r, rising
    one half-block per step, `turn` blocks of rise per full turn."""
    steps = (y1 - y0) * 2
    last = None
    for i in range(steps + 1):
        th = 2 * math.pi * (i / 2) / turn
        yy = y0 + i // 2
        half = 'top' if i % 2 else 'bottom'
        for dr in (0, 1):
            x = int(round(cx + (r + dr) * math.cos(th)))
            z = int(round(cz + (r + dr) * math.sin(th)))
            if (x, yy, z) != last:
                w.put(x, yy, z, block, half=half)
        last = (x, yy, z)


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


# ------------------------------------------------------------------ the three views of a concept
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


def render_concept(slug, name, t, city, iso_labels, front_labels, close_labels, close_clip,
                   levels, tagline, close_note=None, seed=3, heading='concept'):
    """Write out/cloudreach_<slug>_{iso,front,close}.png for one concept.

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
    out = f'out/cloudreach_{slug}'
    render(sky, iso('front-left'), f'{out}_iso.png',
           title=f'Cloudreach {heading}: {name}, from the front-left',
           note=f'{tagline} White puffs: the cloud layer at y {CLOUD_Y}.',
           labels=iso_labels, min_long_side=2800, refine=True)
    size = t.y.shape[0]
    guides = [((0, CLOUD_Y, -1), (size, CLOUD_Y, -1)), ((0, sy + 1, -1), (size, sy + 1, -1))]
    guides += [((0, y, -1), (size, y, -1)) for y, _ in levels]
    render(sky, ortho('front'), f'{out}_front.png', ruler=True, ruler_vtitle='world Y',
           title=f'Cloudreach {heading}: {name}, front elevation, world Y on the ruler',
           note='Dashed: the summit, the cloud layer and the city levels.',
           labels=front_labels, guides=guides, min_long_side=2400)
    render(full, iso('front-left'), f'{out}_close.png', clip=close_clip,
           title=f'Cloudreach {heading}: {name}, the city close up',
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


# ------------------------------------------------------------------ more shapes (the variations)
def annulus(cx, cz, r_in, r_out):
    """Cells of a ring footprint between two radii."""
    return disc(cx, cz, r_out) - disc(cx, cz, r_in)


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


def spiral_road(w, cx, cz, y0, y1, r_in, width, turn, block, rail=None, start=0.0):
    """A ramp of slabs winding round (cx, cz) from y0 to y1, its inner edge at
    r_in, `width` blocks wide, rising `turn` blocks per full turn, with an
    optional rail on its outer edge. Returns the list of (x, y, z) centre-line points."""
    pts = []
    rmid = r_in + width / 2
    steps = int((y1 - y0) / turn * 2 * math.pi * (r_in + width) * 1.6) + 1
    for i in range(steps + 1):
        s = i / steps
        th = start + 2 * math.pi * (y1 - y0) / turn * s
        hy = y0 + (y1 - y0) * s
        yy, half = int(hy), ('top' if hy - int(hy) >= 0.5 else 'bottom')
        for k in range(width + 1):
            r = r_in + k
            x = int(round(cx + r * math.cos(th)))
            z = int(round(cz + r * math.sin(th)))
            if w.get(x, yy, z) is None or w.get(x, yy, z).name == block:
                w.put(x, yy, z, block, half=half)
        if rail:
            x = int(round(cx + (r_in + width + 1) * math.cos(th)))
            z = int(round(cz + (r_in + width + 1) * math.sin(th)))
            if w.get(x, yy + 1, z) is None:
                w.put(x, yy + 1, z, rail)
        pts.append((cx + rmid * math.cos(th), hy, cz + rmid * math.sin(th)))
    return pts


def waterfall(w, x, z, y_top, length, width=2, dx=1, dz=0):
    """A falling sheet of water from y_top down `length` blocks, `width` wide
    along (dx, dz)."""
    for k in range(width):
        for yy in range(y_top - length, y_top + 1):
            w.put(x + dx * k, yy, z + dz * k, 'water')


def drape(w, cells, floor_y, seed, share, lo, hi, block):
    """Hang columns of `block` (leaves, roots) down the outside of a footprint's
    rim: on `share` of the rim cells, in the cell just outside, lo..hi long."""
    for x, z in sorted(perimeter(cells)):
        if rnd(seed, x, z) >= share:
            continue
        for dx, dz in N4:
            o = (x + dx, z + dz)
            if o not in cells:
                n = lo + int(rnd(seed, z, x) * (hi - lo + 1))
                for yy in range(floor_y - 1 - n, floor_y - 1):
                    if w.get(o[0], yy, o[1]) is None:
                        w.put(o[0], yy, o[1], block)
                break


# ------------------------------------------------------------------ comparison sheets
def wrap_text(d, text, f, width):
    """Split text into lines no wider than width px."""
    lines, cur = [], ''
    for word in text.split():
        trial = f'{cur} {word}'.strip()
        if cur and d.textlength(trial, font=f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


SHEET_SCALE = 3.4        # px per block on every comparison sheet (ESTIMATE, view only)


def compare_sheet(t, entries, out, tiles_dir, title, footer):
    """Render each (slug, name, idea, city World, lowest floor) on the mountain
    from one camera at one scale, align the tiles on the mountain's front
    corner, and lay them out in a row with names, ideas and heights."""
    from PIL import Image, ImageChops, ImageDraw
    from blockrender import render, iso
    from blockrender.render import BG, INK, font
    os.makedirs(tiles_dir, exist_ok=True)
    sx, sy, sz = summit_point(t)
    tiles = []
    for slug, name, idea, city, low in entries:
        w = copy(t.world)
        w.blocks.update(city.blocks)
        carve(w, city)
        top = check_limits(w)
        clouds(w, CLOUD_Y, 3, CLOUD_PUFFS, t.y.shape[0], cloud_keep(t))
        path = f'{tiles_dir}/{slug}.png'
        anchor = []                 # the canvas pixel of the mountain's front corner
        render(w, iso('front-left'), path, scale=SHEET_SCALE,
               overlay=lambda canvas, to_canvas: anchor.append(to_canvas((0, 0, 0))))
        tiles.append((Image.open(path).convert('RGB'), name, idea, low, top, anchor[0]))
        print(f'{name}: lowest floor y {low}, top y {top}')
    pad, title_h, gap, margin, head = 30, 200, 30, 44, 120
    rel = []
    for im, *_, (ax, ay) in tiles:
        b = ImageChops.difference(im, Image.new('RGB', im.size, BG)).getbbox()
        rel.append((b[0] - ax, b[1] - ay, b[2] - ax, b[3] - ay))
    bx0 = int(min(r[0] for r in rel)) - pad
    by0 = int(min(r[1] for r in rel)) - pad
    bx1 = int(max(r[2] for r in rel)) + pad
    by1 = int(max(r[3] for r in rel)) + pad
    crops = []
    for im, *_, (ax, ay) in tiles:
        c = Image.new('RGB', (bx1 - bx0, by1 - by0), BG)
        c.paste(im, (-(bx0 + int(round(ax))), -(by0 + int(round(ay)))))
        crops.append(c)
    tw, th = crops[0].size
    W = 2 * margin + len(crops) * tw + (len(crops) - 1) * gap
    H = 2 * margin + head + title_h + th + 50
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), title, font=font(52), fill=INK)
    d.text((margin, margin + 66),
           f'Same camera and scale for all. Summit y {sy}, cloud layer y {CLOUD_Y} (white puffs), '
           f'build limit y {WORLD_TOP_Y + 1}.', font=font(30), fill=INK)
    for i, (crop, (_, name, idea, low, top, _a)) in enumerate(zip(crops, tiles)):
        x = margin + i * (tw + gap)
        y = margin + head
        d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + title_h + th + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 16, y + 12), name, font=font(44), fill=INK)
        for k, line in enumerate(wrap_text(d, idea, font(24), tw - 32)):
            d.text((x + 16, y + 70 + 30 * k), line, font=font(24), fill=INK)
        d.text((x + 16, y + 140), f'Lowest city floor y {low} ({low - sy} above the summit), top y {top}',
               font=font(26), fill=INK)
        sheet.paste(crop, (x, y + title_h))
    d.text((margin, H - margin - 30), footer, font=font(24), fill=INK)
    sheet.save(out)
    print(f'wrote {out}  {W}x{H}')


def load_concept(name):
    """Import scenes/cloudreach/<name>/<name>.py as a module (it renders nothing on import)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(f'cloudreach_{name}', os.path.join(HERE, name, f'{name}.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rim_toward(a, ra, b, inset=2):
    """The cell on the rim of a round footprint at a (x, z), radius ra, facing
    point b, `inset` blocks in (a bridge's end)."""
    (ax, az), (bx, bz) = a, b
    d = math.hypot(bx - ax, bz - az)
    return (int(round(ax + (bx - ax) * (ra - inset) / d)), int(round(az + (bz - az) * (ra - inset) / d)))
