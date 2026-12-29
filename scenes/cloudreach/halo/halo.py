"""Cloudreach, a Needlecrown variation: Halo, ring cities round the needle.

    python -m blockrender scenes/cloudreach/halo/halo.py

The needle grows from the summit slimmer and taller than Needlecrown's, and
the city does not sit on top of it: it rings it. A broad halo, a ring of
houses, floats round the needle just above the clouds' headroom, held by
six spokes from the needle and six slanting struts beneath them, like a
wheel. A smaller second halo rings it higher up, and a shrine and spire
crown the needle's tip. White and gold: quartz and calcite rings, gold
bands and finials, purple glass, the needle's rock below and stone bricks
above.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_halo_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Halo'
SLUG = 'halo'

# ------------------------------------------------------------------ the needle (ESTIMATES)
SUMMIT_Y = 164
NEEDLE_FROM_Y = 140      # on the peak, about 14 in radius there (terrain.py heightmap)
BASE_R, SUMMIT_R = 14, 8
ROCK_TOP = 226           # rock up to here, then a stone brick shaft
SHAFT_R = 5
SHAFT_TOP = 292
TIP_TERRACE = (7, 294)   # radius, floor top of the shrine terrace on the tip
TIP_SPIRE = 14           # its spire (top about y 316)

# ------------------------------------------------------------------ the halos (ESTIMATES)
HALO = (26, 40, 236)     # inner radius, outer radius, floor top: the lowest city floor
                         # (USER: "way higher than the mountain")
HALO_THICK = 3
HALO_STEPS = [(3, 3), (3, 3)]   # inverted steps under the ring
SPOKES = 6
STRUT_FOOT = 204         # the struts meet the needle here
UPPER = (12, 18, 268)    # the upper halo: inner, outer radius, floor top
UPPER_SPOKES = 3
HOUSES = 34

RING, TRIM, PAVE = 'quartz_block', 'calcite', 'polished_diorite'
SHAFT, SHAFT_BAND = 'stone_bricks', 'gold_block'
ROOF, ROOF_CAP = 'purple_concrete_stairs', 'amethyst_block'
GLASS, GOLD, PARAPET = 'purple_stained_glass', 'gold_block', 'diorite_wall'


def build_city(M, t):
    w = World()
    a = {}
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y

    def radius(y, th):
        if y <= SUMMIT_Y:
            r = BASE_R + (SUMMIT_R - BASE_R) * (y - NEEDLE_FROM_Y) / (SUMMIT_Y - NEEDLE_FROM_Y)
        elif y <= ROCK_TOP:
            r = SUMMIT_R + (SHAFT_R + 1 - SUMMIT_R) * (y - SUMMIT_Y) / (ROCK_TOP - SUMMIT_Y)
        else:
            return 0
        return r * (1 + 0.14 * math.sin(3 * th + y * 0.13))
    solid = K.solid_of_revolution(sx, sz, NEEDLE_FROM_Y, ROCK_TOP, radius, int(BASE_R * 1.2) + 2)
    keep = K.from_peak(t)
    K.put_shell(w, {c for c in solid if keep(*c)}, K.rock_pick())
    K.cylinder(w, sx, sz, ROCK_TOP + 1, SHAFT_TOP, SHAFT_R, SHAFT, band=SHAFT_BAND, band_every=10,
               window=GLASS, window_every=4)
    a['needle'] = K.front_point(w, lambda x, y, z: y == 196)
    a['shaft'] = K.front_point(w, lambda x, y, z: y == 252)

    # the tip: corbel, shrine terrace, spire
    tr, ty = TIP_TERRACE
    for y in range(SHAFT_TOP - 2, ty - 1):
        for x, z in K.perimeter(K.disc(sx, sz, SHAFT_R + (tr - SHAFT_R) * (y - SHAFT_TOP + 3) / 3)):
            w.put(x, y, z, TRIM)
    for x, z in K.disc(sx, sz, tr):
        w.put(x, ty - 1, z, PAVE)
    for x, z in K.perimeter(K.disc(sx, sz, tr)):
        w.put(x, ty, z, PARAPET)
    K.cylinder(w, sx, sz, ty, ty + 5, 3, RING, window=GLASS, window_every=3)
    K.cone(w, sx, sz, ty + 6, TIP_SPIRE, 4, GOLD, tip=GOLD)
    a['spire'] = (sx + 0.5, ty + 6 + TIP_SPIRE + 1.5, sz + 0.5)

    # the main halo: ring deck, inverted steps, parapets, houses
    r_in, r_out, hy = HALO
    ring = K.annulus(sx, sz, r_in, r_out)
    K.deck(w, ring, hy, HALO_THICK, PAVE, RING, RING)
    low = K.stepped_underside(w, ring, hy - HALO_THICK + 1, HALO_STEPS, RING, GOLD)
    for x, z in K.perimeter(ring):
        w.put(x, hy, z, PARAPET)
    a['halo_low'] = low
    ed = K.edge_distance(ring)
    lots = {c for c, e in ed.items() if e > 2}
    taken = set()
    spokes = []
    for k in range(SPOKES):
        th = math.radians(225 + 30 + k * 360 / SPOKES)
        spokes.append(th)
        for r in range(r_in - 2, r_out + 1):
            taken |= K.disc(int(round(sx + r * math.cos(th))), int(round(sz + r * math.sin(th))), 2)
    for i, (hx, hz, wx, wz) in enumerate(K.place_lots(lots, 601, HOUSES, [(4, 5), (5, 5), (4, 6), (5, 6)], taken,
                                                       tries=3000)):
        K.house(w, hx, hz, wx, wz, hy, 4 + int(K.rnd(602, i) * 4), TRIM if i % 2 else RING, ROOF, ROOF_CAP,
                window=GLASS, corner=GOLD)
    a['houses'] = K.front_point(w, lambda x, y, z: y == hy + 3 and (x, z) in lots)
    a['halo'] = K.front_point(w, lambda x, y, z: y == hy - 2 and (x, z) in ring)
    # spokes (bridges) from the shaft to the ring, struts under them down to the needle
    for th in spokes:
        p0 = (int(round(sx + (SHAFT_R - 1) * math.cos(th))), int(round(sz + (SHAFT_R - 1) * math.sin(th))))
        p1 = (int(round(sx + (r_in + 1) * math.cos(th))), int(round(sz + (r_in + 1) * math.sin(th))))
        m = K.bridge(w, p0, p1, hy, hy, 3, PAVE, PARAPET, under=RING)
        a.setdefault('spokes', []).append(m)
        K.leg(w, (sx + 0.5 + 6 * math.cos(th), STRUT_FOOT, sz + 0.5 + 6 * math.sin(th)),
              (sx + 0.5 + (r_in + 2) * math.cos(th), hy - HALO_THICK - 1, sz + 0.5 + (r_in + 2) * math.sin(th)),
              1.0, RING, GOLD, 9)

    # a label anchor on the back strut, the one seen through the ring's hole
    back = max(spokes, key=lambda th: math.cos(th) + math.sin(th))

    def on_back_strut(x, y, z):
        d = math.atan2(z - sz, x - sx) - back
        return (y == hy - 9 and abs(math.hypot(x - sx, z - sz) - 24) < 2
                and abs(math.atan2(math.sin(d), math.cos(d))) < 0.2)
    a['strut_pt'] = K.front_point(w, on_back_strut)

    # the upper halo
    u_in, u_out, uy = UPPER
    up = K.annulus(sx, sz, u_in, u_out)
    K.deck(w, up, uy, 2, PAVE, RING, RING)
    for x, z in K.perimeter(up):
        w.put(x, uy, z, PARAPET)
    for x, z in K.perimeter(up) & K.annulus(sx, sz, u_out - 1, u_out):
        if (x + z) % 5 == 0:
            K.cylinder(w, x, z, uy, uy + 3, 0, RING)
            w.put(x, uy + 4, z, GOLD)
    for k in range(UPPER_SPOKES):
        th = math.radians(225 + k * 360 / UPPER_SPOKES)
        p0 = (int(round(sx + (SHAFT_R - 1) * math.cos(th))), int(round(sz + (SHAFT_R - 1) * math.sin(th))))
        p1 = (int(round(sx + (u_in + 1) * math.cos(th))), int(round(sz + (u_in + 1) * math.sin(th))))
        K.bridge(w, p0, p1, uy, uy, 3, PAVE, PARAPET, under=RING)
    K.grove(w, {c for c, e in K.edge_distance(up).items() if e > 1}, uy, 603, density=0.08,
            log='cherry_log', leaves='cherry_leaves')
    a['upper'] = K.front_point(w, lambda x, y, z: y == uy - 1 and (x, z) in up)
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    return build_city(M, t)[0], HALO[2]


def main():
    M, t = K.load_mountain()
    city_w, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    hy, uy = HALO[2], UPPER[2]
    iso_labels = [
        L(f'Shrine and gold spire on the tip, top y {top}', a['spire'], side='right'),
        L(f'Upper halo, floor y {uy}: garden ring', a['upper'], side='right'),
        L(f'Main halo, floor y {hy}: a ring of houses, {HALO[1] * 2 + 1} across', a['houses']),
        L('Spokes from the shaft', a['spokes'][1], side='right'),
        L('Stone brick shaft with gold bands', a['shaft'], side='right'),
        L('Needle of mountain rock from the summit', a['needle']),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, sz + 0.5), side='right'),
    ]
    front_labels = [
        L(f'Gold spire, top y {top}', a['spire'], side='right'),
        L(f'Upper halo, y {uy}', (sx + UPPER[1] + 0.5, uy, 0), side='right'),
        L(f'Main halo, y {hy} (lowest city floor)', (sx - HALO[1] + 0.5, hy, 0), side='left'),
        L(f'Ring underside, down to y {a["halo_low"]}', (sx + HALO[1] - 6.5, a['halo_low'], 0), side='right'),
        L(f'Struts meet the needle at y {STRUT_FOOT}', (sx + 6.5, STRUT_FOOT, 0), side='right'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L('Shrine terrace and gold spire', a['spire'], side='right'),
        L('Upper halo: cherry garden, gold posts', a['upper'], side='right'),
        L('Quartz and calcite houses, purple roofs', a['houses']),
        L('Spoke bridge to the shaft', a['spokes'][1], side='right'),
        L('Ring deck with gold-banded steps', a['halo']),
        L('Strut under a spoke, down to the needle', a['strut_pt'], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (STRUT_FOOT - 2, None)},
                     [(hy, ''), (uy, '')],
                     f'A slim needle from the summit ringed by a floating halo city at y {hy} on spokes and struts, '
                     f'a second halo at y {uy}.',
                     close_note=f'Cut at y {STRUT_FOOT - 2}. A Needlecrown variation in white and gold: the city '
                                'rings the needle instead of sitting on it.',
                     heading='Needlecrown variation')


if __name__ == '__main__':
    main()
