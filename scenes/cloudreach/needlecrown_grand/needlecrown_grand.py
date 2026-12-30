"""Cloudreach: Needlecrown Grand, a bigger Needlecrown with a needle city on every peak.

    python -m blockrender scenes/cloudreach/needlecrown_grand/needlecrown_grand.py

The user: "I wanted to see a bigger needlecrown with multiple towers. I still
like that design the most" (USER). The original Needlecrown's design
(needlecrown/needlecrown.py), scaled up: a wider needle of the mountain's
banded rock grows from the summit through the clouds and flares in a
corbelled stone brick cone into five tiers instead of three: a broad ring of
houses, a market tier with turrets, a cherry garden with chapels, a ring of
turrets, and the keep with its amethyst spire. Terrace walls carry purple
glass arcades; stairs climb the front.

Then "Let's make the tops bigger" (USER): the crowns grew outward, the
lowest ring to 101 across. Each of the mountain's lesser peaks (west
shoulder, east subpeak, north shoulder) grows a crowned needle of the same
design, about twice as wide as before, with two or three tiers of houses,
turrets and a keep with its amethyst spire (the tallest on the highest
peak). Big crowns that close to the centre would collide with the central
rings, so two of them join it: the east crown shares the lowest ring's floor
as a district, and the west crown shares the market tier's floor, its corbel
drum rising through the lowest ring's edge. The north crown stops just short
of the ring behind a short gate bridge. Arched bridges link the upper tiers,
on pillars down to the floors below and braced where they fly free.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164; peaks y 127, 116, 101).

Writes out/cloudreach_needlecrown_grand_{iso,iso_back,front,close}.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Needlecrown Grand'
SLUG = 'needlecrown_grand'

# ------------------------------------------------------------------ the central needle (ESTIMATES)
SUMMIT_Y = 164
NEEDLE_FROM_Y = 138      # starts on the peak, about 15 in radius there (terrain.py heightmap)
NEEDLE_BASE_R = 15       # original Needlecrown: 14
NEEDLE_SUMMIT_R = 12     # original: 8 (first Grand: 10)
NEEDLE_WAIST_Y = 196     # original: 200
NEEDLE_WAIST_R = 11      # original: 7 (23 across instead of 15; first Grand: 9)
NEEDLE_HANG = 4          # below the summit: no needle block more than this above the ground
FLARE = 1.8              # corbel curve from the waist to the lowest tier (flares late, under the wide tops)
CRAG = 0.16

# ------------------------------------------------------------------ the central tiers (ESTIMATES)
# (floor top y, radius, what stands on it); lowest floor y 230 (USER: "way higher than the mountain")
# original: (232, 32), (246, 22), (260, 13)
# USER: "Let's make the tops bigger": first Grand (230, 37), (243, 27), (255, 19), (266, 14), (277, 9)
TIERS = [(230, 50, 'houses'), (243, 37, 'market'), (255, 26, 'garden'), (266, 17, 'turrets'),
         (277, 11, 'keep')]
KEEP = (6, 17, 19)       # the central keep: radius, wall height, amethyst cone (top about y 314)
HOUSES = (70, 36)        # houses attempted on the lowest ring and on the market tier
SMALL_HOUSES = 5         # tiny houses on a peak needle's tier
HOUSE_SIZES = {'houses': [(4, 5), (5, 5), (4, 6), (5, 6)], 'market': [(3, 4), (4, 4), (3, 5)]}

# ------------------------------------------------------------------ the peak needles (ESTIMATES)
# Each a small Needlecrown: needle radius at its foot (24 below the peak top, the peak's own width
# there), at the peak top and at its waist; tiers as above; keep (radius, wall height, cone).
FOOT_DEPTH = 24
# First Grand: crowns 21, 21 and 21 across with one or two small tiers; now about twice as wide.
PEAK_NEEDLES = {
    'West shoulder': dict(r=(9.5, 7.0, 6.0), waist_y=212,
                          tiers=[(243, 26, 'houses'), (255, 15, 'market'), (266, 8, 'keep')], keep=(4, 12, 10)),
    'East subpeak': dict(r=(9.0, 6.5, 5.5), waist_y=200,
                         tiers=[(230, 18, 'houses'), (243, 11, 'keep')], keep=(4, 10, 9)),
    'North shoulder': dict(r=(9.0, 6.5, 5.5), waist_y=200,
                           tiers=[(230, 20, 'houses'), (242, 11, 'keep')], keep=(4, 10, 8)),
}
# The bigger crowns would collide with the central rings, so two of them join a central tier as a
# district on the same floor: (peak, its tier index, central tier index). The east crown joins the
# lowest ring at y 230; the west crown joins the market tier at y 243, standing over the lowest
# ring's edge on its corbel drum. The north crown stops just short of the ring.
MERGES = [('West shoulder', 0, 1), ('East subpeak', 0, 0)]
# Bridges: (peak, its tier index, central tier index, sideways turn of the central landing in degrees)
BRIDGES = [('West shoulder', 1, 2, 0), ('East subpeak', 1, 1, 0), ('North shoulder', 0, 0, 0)]
PILLAR_REACH = 18        # a bridge pillar stands on whatever floor is at most this far below it
BRACE_RUN = 6            # a free (unsupported) run of the bridge at least this long gets a brace
BRIDGE_W = 3
BRIDGE_ARCH = 3
PILLAR_EVERY = 4         # arcade pillars where a bridge crosses a lower central terrace
CORRIDOR = 3             # houses and trees keep this far from a bridge's line

WALL, TRIM, PAVE = 'polished_andesite', 'stone_bricks', 'smooth_stone'
ROOF, ROOF_CAP = 'purple_concrete_stairs', 'amethyst_block'
GLASS, GOLD, PARAPET = 'purple_stained_glass', 'gold_block', 'stone_brick_wall'
CORBEL, CORBEL_BAND = 'stone_bricks', 'chiseled_stone_bricks'
ROCK = ('stone', 'andesite', 'stone', 'deepslate')


# ------------------------------------------------------------------ one needle city (central or on a peak)
def needle_radius(y, th, from_y, base_r, top_y, top_r, waist_y, waist_r, t1, r_tier):
    """A Needlecrown needle: base_r at from_y narrowing to top_r at its peak's top, to waist_r at
    waist_y, then the corbel flaring to r_tier under the lowest tier (floor blocks at t1)."""
    if y <= waist_y:
        if y <= top_y:
            r = base_r + (top_r - base_r) * max(0.0, (y - from_y) / (top_y - from_y))
        else:
            r = top_r + (waist_r - top_r) * (y - top_y) / (waist_y - top_y)
        crag = CRAG * (math.sin(3 * th + y * 0.13) * 0.6 + math.sin(7 * th - y * 0.21) * 0.4)
        return r * (1 + crag)
    return waist_r + (r_tier - waist_r) * ((y - waist_y) / (t1 - waist_y)) ** FLARE


def corridor(a, b, half):
    """Cells (x, z) within `half` of the segment a-b."""
    (ax, az), (bx, bz) = a, b
    L_ = math.hypot(bx - ax, bz - az)
    out = set()
    for x in range(int(min(ax, bx) - half - 1), int(max(ax, bx) + half + 2)):
        for z in range(int(min(az, bz) - half - 1), int(max(az, bz) + half + 2)):
            s = max(0.0, min(L_, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L_))
            if math.hypot(ax + (bx - ax) * s / L_ - x, az + (bz - az) * s / L_ - z) <= half:
                out.add((x, z))
    return out


def needle_city(w, t, cx, cz, from_y, radii, top_y, waist_y, tiers, keep, hang, seed, blocked, stairs=False):
    """Build a needle with its corbel and tiered crown city into w. radii = (foot, peak top, waist).
    blocked: cells kept clear of houses, trees and chapels (bridge corridors). Returns anchors."""
    a = {}
    base_r, top_r, waist_r = radii
    t1 = tiers[0][0] - 1
    r0 = tiers[0][1]

    def rad(y, th):
        return needle_radius(y, th, from_y, base_r, top_y, top_r, waist_y, waist_r, t1, r0)
    solid = K.solid_of_revolution(cx, cz, from_y, t1, rad, r0 + 2)

    def pick(x, y, z):
        if y > waist_y + 2:
            return CORBEL_BAND if y % 5 == 0 else CORBEL
        wob = int(2 * math.sin(x * 0.4 + z * 0.23))
        return ROCK[((y + wob) // 4) % len(ROCK)]
    keep_fn = K.from_peak(t, hang=hang, summit_y=top_y + 1)
    K.put_shell(w, {c for c in solid if keep_fn(*c)}, pick)
    a['needle'] = K.front_point(w, lambda x, y, z: y == (top_y + waist_y) // 2
                                and math.hypot(x - cx, z - cz) < r0)
    a['corbel'] = K.front_point(w, lambda x, y, z: y == (waist_y + t1) // 2 + 3
                                and math.hypot(x - cx, z - cz) < r0 + 1)
    a['rad'] = rad

    # floors, walls between tiers with purple glass arcades, parapets, front stairs
    for i, (fy, r, _) in enumerate(tiers):
        cells = K.disc(cx, cz, r)
        for x, z in cells:
            w.put(x, fy - 1, z, PAVE)
        if i > 0:
            prev = tiers[i - 1][0]
            for x, z in K.perimeter(cells):
                for yy in range(prev, fy - 1):
                    arch = (yy - prev) % 7 in (2, 3, 4) and (x * 3 + z) % 4 == 0
                    w.put(x, yy, z, GLASS if arch else (TRIM if (yy - prev) % 7 == 0 else WALL))
        for x, z in K.perimeter(cells):
            w.put(x, fy, z, PARAPET)
        if stairs and i + 1 < len(tiers):
            nfy, nr, _ = tiers[i + 1]
            rise = nfy - fy
            for k in range(rise):
                for x in range(cx - 1, cx + 2):
                    w.put(x, fy + k, cz - nr - rise + k, TRIM)
            for x in range(cx - 1, cx + 2):
                w.remove(x, nfy, cz - nr)
            blocked |= K.rect(cx - 2, cz - nr - rise - 2, cx + 2, cz - nr)

    # what stands on each tier
    for i, (fy, r, kind) in enumerate(tiers):
        inner_r = tiers[i + 1][1] + 2 if i + 1 < len(tiers) else 0
        edge = 1 if kind == 'market' else 2
        ring = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > edge} - K.disc(cx, cz, inner_r)
        ring -= blocked
        if kind in ('houses', 'market'):
            n = HOUSES[0] if kind == 'houses' else HOUSES[1]
            taken = set(blocked)
            if kind == 'market':
                for k in range(4):
                    th = math.pi / 4 + k * math.pi / 2
                    tx, tz = int(round(cx + (r - 4) * math.cos(th))), int(round(cz + (r - 4) * math.sin(th)))
                    if (tx, tz) in ring:
                        K.tower(w, tx, tz, fy, 14, 2, TRIM, ROOF_CAP, window=GLASS, roof_h=6, tip=GOLD)
                        taken |= K.disc(tx, tz, 4)
                a['market'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 10
                                            and math.hypot(x - cx, z - cz) <= r)
            if r > 14:
                lots = K.place_lots(ring, seed + i, n, HOUSE_SIZES[kind], taken, tries=3000) \
                    if ring else []
                for j, (hx, hz, wx, wz) in enumerate(lots):
                    K.house(w, hx, hz, wx, wz, fy, 5 + int(K.rnd(seed, i, j) * 3), WALL if j % 2 else TRIM, ROOF,
                            ROOF_CAP, window=GLASS, corner=TRIM)
            else:                            # a small tier: tiny flat-roofed houses between its rim and the wall above
                d = (r + inner_r - 2) / 2 + 0.3
                for j in range(SMALL_HOUSES):
                    th = 2 * math.pi * (j + 0.5) / SMALL_HOUSES
                    hx = int(round(cx + d * math.cos(th))) - 1
                    hz = int(round(cz + d * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked:
                        continue
                    K.house(w, hx, hz, 3, 3, fy, 4, WALL if j % 2 else TRIM, flat=TRIM, window=None)
                    w.put(hx + 1, fy + 4, hz + 1, ROOF_CAP)
                    taken |= K.rect(hx - 1, hz - 1, hx + 3, hz + 3)
            K.grove(w, ring - taken, fy, seed + 50 + i, density=0.04 if r > 14 else 0.0, log='cherry_log', leaves='cherry_leaves')
            if 'houses' not in a and r > 14:
                a['houses'] = K.front_point(w, lambda x, y, z, fy=fy, ring=ring: y == fy + 4 and (x, z) in ring)
        elif kind == 'garden':
            garden = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > 1} - K.disc(cx, cz, inner_r - 1)
            for x, z in garden:
                w.put(x, fy - 1, z, 'grass_block')
            tk = set(blocked)
            nc = 8 if r >= 24 else 6
            for k in range(nc):
                th = math.pi / nc + k * 2 * math.pi / nc
                d = (r + tiers[i + 1][1]) / 2                   # between this rim and the wall above
                hx = int(round(cx + d * math.cos(th))) - 2
                hz = int(round(cz + d * math.sin(th))) - 2
                if K.rect(hx, hz, hx + 3, hz + 3) & blocked:
                    continue
                K.house(w, hx, hz, 4, 4, fy, 6, TRIM, ROOF, ROOF_CAP, window=GLASS, corner=WALL)
                w.put(hx + 1, fy + 8, hz + 1, GOLD)
                tk |= K.rect(hx - 2, hz - 2, hx + 5, hz + 5)
            K.grove(w, garden - tk, fy, seed + 70, density=0.08, log='cherry_log', leaves='cherry_leaves')
            a['garden'] = K.front_point(w, lambda x, y, z, fy=fy, g=garden: y == fy + 3 and (x, z) in g)
        elif kind == 'turrets':
            nt = 8 if r >= 16 else 6
            for k in range(nt):
                th = k * 2 * math.pi / nt
                K.tower(w, int(round(cx + (r - 3) * math.cos(th))), int(round(cz + (r - 3) * math.sin(th))), fy,
                        10, 1, TRIM, ROOF_CAP, roof_h=5, tip=GOLD)
            a['turrets'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 6 and math.hypot(x - cx, z - cz) <= r)
        if kind == 'keep':
            kr, kh, kc = keep
            K.cylinder(w, cx, cz, fy, fy + kh - 1, kr, WALL, band=TRIM, band_every=6, window=GLASS,
                       window_every=5)
            for x, z in K.disc(cx, cz, kr):
                w.put(x, fy + kh - 1, z, TRIM)
            for x, z in K.perimeter(K.disc(cx, cz, kr + 1)):
                w.put(x, fy + kh - 1, z, TRIM)
                if (x + z) % 2 == 0:
                    w.put(x, fy + kh, z, TRIM)
            K.cone(w, cx, cz, fy + kh, kc, kr, 'amethyst_block', tip=GOLD)
            a['spire'] = (cx + 0.5, fy + kh + kc + 1.5, cz + 0.5)
            nk = 6 if r >= 11 else (4 if r >= 8 else 2)
            for k in range(nk):
                th = k * 2 * math.pi / nk + math.pi / 4
                d = r - 2 if r >= 9 else r - 2
                K.tower(w, int(round(cx + d * math.cos(th))), int(round(cz + d * math.sin(th))), fy,
                        9 if r >= 9 else 6, 1, TRIM, ROOF_CAP, roof_h=4, tip=GOLD)
            a['keep'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + kh // 2
                                      and math.hypot(x - cx, z - cz) <= kr + 0.6)
            if r >= 10:                      # a single-tier needle: tiny houses round its keep
                for j in range(SMALL_HOUSES):
                    th = 2 * math.pi * (j + 0.5) / SMALL_HOUSES + math.pi / SMALL_HOUSES
                    hx = int(round(cx + (r - 2.7) * math.cos(th))) - 1
                    hz = int(round(cz + (r - 2.7) * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked:
                        continue
                    K.house(w, hx, hz, 3, 3, fy, 4, WALL if j % 2 else TRIM, flat=TRIM, window=None)
                    w.put(hx + 1, fy + 4, hz + 1, ROOF_CAP)
        a[f'tier{i}'] = K.front_point(w, lambda x, y, z, fy=fy, r=r: y == fy and math.hypot(x - cx, z - cz) <= r + 0.6)
    return a


def build_city(M, t):
    w = World()
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y
    peaks = {p['name']: p for p in P.peaks(M, t)}

    # plan the bridges first, so the houses keep clear of them
    plans = []
    blocked_c = set()
    blocked_p = {n: set() for n in peaks}
    for name, ti, ci, turn in BRIDGES:
        p, spec = peaks[name], PEAK_NEEDLES[name]
        fy, pr, _ = spec['tiers'][ti]
        cfy, cr, _ = TIERS[ci]
        assert fy == cfy, f'{name} tier {ti} (y {fy}) does not match central tier {ci} (y {cfy})'
        th = P.heading((sx, sz), (p['x'], p['z'])) + math.radians(turn)
        land = (int(round(sx + (cr - 1) * math.cos(th))), int(round(sz + (cr - 1) * math.sin(th))))
        start = K.rim_toward((p['x'], p['z']), pr, land, 1)
        plans.append((name, ti, ci, fy, start, land))
        c = corridor(start, land, CORRIDOR)
        blocked_c |= c
        blocked_p[name] |= c

    for name, p in peaks.items():                        # no central houses under or in a peak crown
        blocked_c |= K.disc(p['x'], p['z'], PEAK_NEEDLES[name]['tiers'][0][1] + 2)
    for name, pi, ci in MERGES:
        p = peaks[name]
        d = math.dist((sx, sz), (p['x'], p['z']))
        assert d < PEAK_NEEDLES[name]['tiers'][pi][1] + TIERS[ci][1] - 1, f'{name} does not reach the ring'
        assert PEAK_NEEDLES[name]['tiers'][pi][0] == TIERS[ci][0]

    a = needle_city(w, t, sx, sz, NEEDLE_FROM_Y, (NEEDLE_BASE_R, NEEDLE_SUMMIT_R, NEEDLE_WAIST_R), SUMMIT_Y,
                    NEEDLE_WAIST_Y, TIERS, KEEP, NEEDLE_HANG, 700, blocked_c, stairs=True)
    a['foot'] = K.front_point(w, lambda x, y, z: y == sy + 2)
    towers = {}
    for name, p in peaks.items():
        spec = PEAK_NEEDLES[name]
        ta = needle_city(w, t, p['x'], p['z'], p['top'] - FOOT_DEPTH, spec['r'], p['top'], spec['waist_y'],
                         spec['tiers'], spec['keep'], 40, 800 + p['x'], blocked_p[name])
        towers[name] = (p, spec, ta)

    # joined districts: open the parapets where a peak crown and a central tier share a floor
    for name, pi, ci in MERGES:
        p = peaks[name]
        fy, pr, _ = PEAK_NEEDLES[name]['tiers'][pi]
        cr = TIERS[ci][1]
        pd, cd = K.disc(p['x'], p['z'], pr), K.disc(sx, sz, cr)
        inside = K.disc(p['x'], p['z'], pr - 1) | K.disc(sx, sz, cr - 1)
        for x, z in (K.perimeter(pd) | K.perimeter(cd)) & inside:
            if (x, z) in pd and (x, z) in cd or (x, z) in K.disc(p['x'], p['z'], pr - 1) and (x, z) in cd \
                    or (x, z) in K.disc(sx, sz, cr - 1) and (x, z) in pd:
                b = w.get(x, fy, z)
                if b is not None and b.name == PARAPET:
                    w.remove(x, fy, z)
                w.put(x, fy - 1, z, PAVE)
        a.setdefault('merges', []).append((name, fy, K.front_point(
            w, lambda x, y, z, pd=pd, cd=cd, fy=fy: y == fy - 1 and (x, z) in pd and (x, z) in cd)))

    # the bridges: arched, level, on pillars down to the floor below, braced where they fly free
    a['bridges'] = []
    for name, ti, ci, fy, start, land in plans:
        for x, z in corridor(start, land, 1.5):           # open the parapets where the bridge lands
            b = w.get(x, fy, z)
            if b is not None and b.name == PARAPET:
                w.remove(x, fy, z)
        mid = K.bridge(w, start, land, fy, fy, BRIDGE_W, PAVE, PARAPET, arch=BRIDGE_ARCH, under=TRIM)
        a['bridges'].append((name, fy, mid))
        L_ = math.dist(start, land)
        free = []
        for k in range(0, int(L_) + 1):
            s = k / L_
            x = int(round(start[0] + (land[0] - start[0]) * s))
            z = int(round(start[1] + (land[1] - start[1]) * s))
            deck = int(round(fy + BRIDGE_ARCH * 4 * s * (1 - s))) - 2
            floor = next((yy for yy in range(deck - 1, deck - PILLAR_REACH, -1) if w.get(x, yy, z)), None)
            if floor is None:
                free.append(s)
            elif k % PILLAR_EVERY == 0:
                for yy in range(floor + 1, deck):
                    w.put(x, yy, z, TRIM if (yy - floor) % 4 else CORBEL_BAND)
        if len(free) * L_ / max(1, int(L_)) >= BRACE_RUN:  # a brace from the peak needle to the free run
            p, spec, ta = towers[name]
            th = P.heading((p['x'], p['z']), land)
            s_b = free[len(free) // 2]
            bx, bz = start[0] + (land[0] - start[0]) * s_b, start[1] + (land[1] - start[1]) * s_b
            yb = fy + BRIDGE_ARCH * 4 * s_b * (1 - s_b) - 3
            y0 = spec['waist_y'] - 4
            r_at = ta['rad'](y0, th) - 1
            P.brace(w, (p['x'] + 0.5 + r_at * math.cos(th), y0, p['z'] + 0.5 + r_at * math.sin(th)),
                    (bx + 0.5, yb, bz + 0.5), TRIM, CORBEL_BAND)
    return w, a, towers


def city(M, t):
    """The city World and its lowest floor (for the comparison sheet)."""
    return build_city(M, t)[0], TIERS[0][0]


def back_point(world, pred):
    """A label anchor the back-right camera can see: the +x face of the block nearest that viewer."""
    x, y, z = max((p for p in world.blocks if pred(*p)), key=lambda p: (p[0] + p[2], p[1]))
    return (x + 1, y + 0.5, z + 0.5)


CLOSE_CUT = 200          # the close-up's cut: the central city and the peak needles' crowns


def main():
    import time
    from blockrender import render, iso
    M, t = K.load_mountain()
    city_w, a, towers = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    fys = [fy for fy, _, _ in TIERS]
    side = {'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}

    def tower_text(name):
        p, spec, ta = towers[name]
        tops = max(y for x, y, z in city_w.blocks if math.hypot(x - p['x'], z - p['z']) < 6 and y > 200)
        tiers = ' and '.join(str(fy) for fy, _, _ in spec['tiers'])
        return f'{name} needle: peak y {p["top"]}, tier{"s" if len(spec["tiers"]) > 1 else ""} y {tiers}, ' \
               f'top y {tops}', tops
    tops = {n: tower_text(n)[1] for n in towers}
    iso_labels = [
        L(f'Keep and amethyst spire, top y {top}', a['spire'], side='right'),
        L(f'Keep terrace y {fys[4]}, turret ring y {fys[3]}', a['turrets'], side='right'),
        L(f'Cherry garden and chapels, y {fys[2]}', a['garden'], side='right'),
        L(f'Market tier with turrets, y {fys[1]}', a['market'], side='right'),
        L(f'Lowest ring of houses, y {fys[0]}, {TIERS[0][1] * 2 + 1} across', a['houses']),
        L('Corbelled stone brick cone', a['corbel']),
        L(f'Needle of banded rock, {NEEDLE_WAIST_R * 2 + 1} across at its waist', a['needle']),
    ]
    for name, (p, spec, ta) in towers.items():
        iso_labels.append(L(tower_text(name)[0], ta['spire'], side=side[name]))
    west_bridge = next(m for n, fy, m in a['bridges'] if n == 'West shoulder' and fy == 255)
    iso_labels.append(L('Arched bridges at the tier levels, on arcades over the terraces', west_bridge,
                        side='left'))
    front_labels = [L(f'Keep spire, top y {top}', a['spire'], side='right')]
    for i, (fy, r, _) in enumerate(TIERS[:4]):
        front_labels.append(L(f'Tier {i + 1}, y {fy}' + (' (lowest city floor)' if i == 0 else ''),
                              (sx + (r if i % 2 else -r) + 0.5, fy, 0), side='right' if i % 2 else 'left'))
    for name in ('West shoulder', 'East subpeak'):
        p, spec, ta = towers[name]
        front_labels.append(L(f'{name} needle, top y {tops[name]}', (p['x'] + 0.5, tops[name], 0), side=side[name]))
        front_labels.append(L(f'{name}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0), side=side[name]))
    front_labels += [L(f'Needle waist, y {NEEDLE_WAIST_Y}', (sx + NEEDLE_WAIST_R + 0.5, NEEDLE_WAIST_Y, 0),
                       side='right'),
                     L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='left')]
    close_labels = [
        L(f'Keep, amethyst spire, top y {top}', a['spire'], side='right'),
        L('Ring of turrets', a['turrets'], side='right'),
        L('Cherry garden with chapels', a['garden'], side='right'),
        L('Market tier: houses and turrets', a['market'], side='right'),
        L('Purple glass arcades in the terrace walls', a['tier1']),
        L('Lowest ring: stone houses, purple roofs', a['houses']),
    ]
    for name, (p, spec, ta) in towers.items():
        close_labels.append(L(f'{name} needle crown', ta['spire'], side=side[name]))
    close_labels.append(L('Bridge arcade over the lower terraces', west_bridge, side='left'))
    full = K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                            {'y': (CLOSE_CUT, None)}, [(fy, '') for fy in fys],
                            f'The original Needlecrown, bigger: five tiers from y {fys[0]} to {fys[4]} on a wider '
                            'needle, and a crowned needle on each lesser peak, two joined to the city as districts.',
                            close_note=f'Cut at y {CLOSE_CUT}: the needles go on down to the summit and the peaks.',
                            heading='Needlecrown variation')
    # the back view
    t0 = time.time()
    sky = K.copy(full)
    K.clouds(sky, K.CLOUD_Y, 3, K.CLOUD_PUFFS, t.y.shape[0], K.cloud_keep(t))
    back_labels = [L(f'Keep spire, top y {top}', back_point(city_w, lambda x, y, z: y == top), side='right')]
    for name, (p, spec, ta) in towers.items():
        fy = spec['tiers'][-1][0]
        back_labels.append(L(f'{name} needle, top y {tops[name]}',
                             back_point(city_w, lambda x, y, z, p=p, fy=fy: y == fy + 3
                                        and math.hypot(x - p['x'], z - p['z']) < 5.5),
                             side='left' if name == 'East subpeak' else 'right'))
    back_labels.append(L(f'Lowest ring, y {fys[0]}', back_point(city_w, lambda x, y, z: y == fys[0] - 1
                                                                  and math.hypot(x - sx, z - sz) < TIERS[0][1] + 1)))
    render(sky, iso('back-right'), f'out/cloudreach_{SLUG}_iso_back.png',
           title=f'Cloudreach Needlecrown variation: {NAME}, from the back-right',
           note='The north shoulder needle and its bridge, hidden behind the city from the front.',
           labels=back_labels, min_long_side=2800, refine=True)
    print(f'back view in {time.time() - t0:.1f} s')


if __name__ == '__main__':
    main()
