"""Cloudreach, a Driftholm variation: Atollmere, a ring of isles round a citadel.

    python -m blockrender scenes/cloudreach/atollmere/atollmere.py

Eight small atoll isles, sand-rimmed, float in a wide ring round one larger
citadel isle over the summit, joined to each other by a ring of bridges and
to the citadel by four rising spokes. The citadel's moat spills over its
edge in three waterfalls that pour down towards the clouds. Warm materials:
terracotta and red terracotta undersides, packed mud and mud brick walls,
acacia roofs, gold domes, jungle palms.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_atollmere_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Atollmere'
SLUG = 'atollmere'

# ------------------------------------------------------------------ layout (ESTIMATES)
CENTRE = (108, 112)      # the citadel isle, over the summit
CITADEL_R = 19
CITADEL_Y = 250          # citadel floor top
CITADEL_DEPTH = 30
RING_R = 48              # ring isle centres from the centre
RING_COUNT = 8
RING_ISLE_R = 9
RING_Y = (236, 240)      # ring isle floors, alternating: the lowest floor 236 (USER: "way higher than the mountain")
RING_DEPTH = 16
SPOKES = (0, 2, 4, 6)    # ring isles with a spoke bridge to the citadel
BRIDGE_W = 3
MOAT = (9, 11)           # the citadel's moat ring, inner and outer radius
FALLS = (200, 320, 80)   # waterfall directions, degrees (0 = +x)
FALL_LENGTH = 46         # how far the falls drop (to about the cloud layer)
PALACE = (11, 9)         # citadel palace: side, wall height
DOME_R = 5
MINARET_H = 30           # four minarets on the palace corners (top about y 287)

WALL, WALL2 = 'packed_mud', 'mud_bricks'
ROOF, ROOF_CAP = 'acacia_stairs', 'terracotta'
GOLD, GLASS = 'gold_block', 'orange_stained_glass'
DECK, RAIL = 'mud_bricks', 'brick_wall'
ROCKS = ('terracotta', 'red_terracotta', 'terracotta', 'packed_mud')


def ring_isles():
    out = []
    for k in range(RING_COUNT):
        th = math.radians(225 + k * 360 / RING_COUNT)
        out.append((int(CENTRE[0] + RING_R * math.cos(th)), int(CENTRE[1] + RING_R * math.sin(th)),
                    RING_ISLE_R, RING_Y[k % 2]))
    return out


def palm(w, x, y, z, h=6):
    for k in range(h):
        w.put(x + (1 if k > h - 3 else 0), y + k, z, 'jungle_log')
    tx, ty = x + 1, y + h - 1
    w.put(tx, ty + 1, z, 'jungle_leaves')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in (1, 2):
            w.put(tx + dx * k, ty + (1 if k == 1 else 0), z + dz * k, 'jungle_leaves')
        w.put(tx + dx * 3, ty - 1, z + dz * 3, 'jungle_leaves')


def atoll_top(w, cells, fy, seed):
    """Sand rim, grass inside, a few palms."""
    ed = K.edge_distance(cells)
    for (x, z), e in ed.items():
        w.put(x, fy - 1, z, 'sand' if e <= 2 else 'grass_block')
    for (x, z), e in sorted(ed.items()):
        if e == 3 and K.rnd(seed, x, z) < 0.12:
            palm(w, x, fy, z, 5 + int(K.rnd(seed, z, x) * 3))


def build_city():
    w = World()
    a = {'ring': []}
    cx, cz = CENTRE
    # ---- the citadel isle
    cells = K.blob(cx, cz, CITADEL_R, 0.12, 300)
    low = K.isle(w, cells, CITADEL_Y, CITADEL_DEPTH, 300, top='grass_block', soil='sand', rocks=ROCKS,
                 tip='red_terracotta', spikes=0.05)
    a['low'] = low
    ed = K.edge_distance(cells)
    for (x, z), e in ed.items():
        if e <= 2:
            w.put(x, CITADEL_Y - 1, z, 'sand')
    for x, z in K.annulus(cx, cz, MOAT[0] - 1, MOAT[1]) & cells:
        w.put(x, CITADEL_Y - 1, z, 'water')
    # channels from the moat to the rim and the falls over the edge
    a['falls'] = []
    for ang in FALLS:
        th = math.radians(ang)
        last = None
        for r in range(MOAT[1], CITADEL_R + 6):
            x, z = int(round(cx + r * math.cos(th))), int(round(cz + r * math.sin(th)))
            if (x, z) in cells:
                for d in (0, 1):
                    w.put(x + d * (abs(math.sin(th)) > 0.5), CITADEL_Y - 1, z + d * (abs(math.sin(th)) <= 0.5), 'water')
                last = (x, z)
            elif last:
                K.waterfall(w, x, z, CITADEL_Y - 1, FALL_LENGTH, 2, int(abs(math.sin(th)) > 0.5),
                            int(abs(math.sin(th)) <= 0.5))
                a['falls'].append((x + 0.5, CITADEL_Y - FALL_LENGTH / 2, z + 0.5))
                break
    # the palace: courtyard walls, gold dome, minarets
    side, ph = PALACE
    x0, z0 = cx - side // 2, cz - side // 2
    K.house(w, x0, z0, side, side, CITADEL_Y, ph, WALL, window=GLASS, corner=WALL2, flat=WALL2)
    dtop = K.dome(w, cx, cz, CITADEL_Y + ph, DOME_R, GOLD, tip=GOLD)
    for tx, tz in ((x0, z0), (x0 + side - 1, z0), (x0, z0 + side - 1), (x0 + side - 1, z0 + side - 1)):
        K.cylinder(w, tx, tz, CITADEL_Y, CITADEL_Y + MINARET_H - 1, 1, WALL2, band=WALL, band_every=5)
        K.cone(w, tx, tz, CITADEL_Y + MINARET_H, 3, 1.6, GOLD, tip=GOLD)
    a['dome'] = (cx + 0.5, dtop - 1, cz - DOME_R + 1.5)
    a['minaret'] = (x0 + 0.5, CITADEL_Y + MINARET_H + 4.5, z0 + 0.5)
    # houses between the moat and the rim
    band = {c for c, e in ed.items() if e > 3} - K.disc(cx, cz, MOAT[1] + 1)
    taken = set()
    for ang in FALLS:
        th = math.radians(ang)
        for r in range(MOAT[1], CITADEL_R + 2):
            taken |= K.disc(int(round(cx + r * math.cos(th))), int(round(cz + r * math.sin(th))), 2)
    for i, (hx, hz, wx, wz) in enumerate(K.place_lots(band, 301, 12, [(4, 4), (4, 5), (5, 5)], taken)):
        K.house(w, hx, hz, wx, wz, CITADEL_Y, 4 + int(K.rnd(302, i) * 3), WALL if i % 2 else WALL2, ROOF,
                ROOF_CAP, window=GLASS, corner=WALL2)
    a['moat'] = K.front_point(w, lambda x, y, z: y == CITADEL_Y - 1 and w.get(x, y, z).name == 'water'
                              and math.hypot(x - cx, z - cz) <= MOAT[1])
    a['houses'] = K.front_point(w, lambda x, y, z: y == CITADEL_Y + 3 and (x, z) in band)

    # ---- the ring of atoll isles
    spec = ring_isles()
    for k, (ix, iz, r, fy) in enumerate(spec):
        icells = K.blob(ix, iz, r, 0.14, 310 + k)
        ilow = K.isle(w, icells, fy, RING_DEPTH, 310 + k, rocks=ROCKS, soil='sand', tip='red_terracotta')
        atoll_top(w, icells, fy, 320 + k)
        if k % 2 == 0:                       # a domed shrine
            K.cylinder(w, ix, iz, fy, fy + 4, 3, WALL)
            for x, z in K.disc(ix, iz, 3):
                w.put(x, fy + 4, z, WALL2)
            K.dome(w, ix, iz, fy + 5, 3, GOLD, tip=GOLD)
        else:                                # two houses
            for hx, hz, wx, wz in K.place_lots({c for c, e in K.edge_distance(icells).items() if e > 3},
                                               330 + k, 2, [(4, 4), (4, 5)]):
                K.house(w, hx, hz, wx, wz, fy, 4, WALL2, ROOF, ROOF_CAP, window=GLASS, corner=WALL)
        a['ring'].append((K.front_point(w, lambda x, y, z, fy=fy, c=icells: y == fy - 1 and (x, z) in c), fy, ilow))
    for k in range(RING_COUNT):
        (ax, az, ar, ay), (bx, bz, br, by) = spec[k], spec[(k + 1) % RING_COUNT]
        m = K.bridge(w, K.rim_toward((ax, az), ar, (bx, bz)), K.rim_toward((bx, bz), br, (ax, az)), ay, by,
                     BRIDGE_W, DECK, RAIL, arch=2)
        a.setdefault('ring_bridges', []).append(m)
    for k in SPOKES:
        ax, az, ar, ay = spec[k]
        m = K.bridge(w, K.rim_toward((ax, az), ar, CENTRE), K.rim_toward(CENTRE, CITADEL_R, (ax, az)), ay,
                     CITADEL_Y, BRIDGE_W, DECK, RAIL)
        a.setdefault('spokes', []).append(m)
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    return build_city()[0], min(RING_Y)


def main():
    M, t = K.load_mountain()
    city_w, a = build_city()
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low_rock = min([a['low']] + [lo for _, _, lo in a['ring']])
    front_fall = min(a['falls'], key=lambda p: p[0] + p[2])
    iso_labels = [
        L(f'Minarets, top y {top}', a['minaret'], side='right'),
        L(f'Citadel isle, floor y {CITADEL_Y}: gold-domed palace', a['dome'], side='right'),
        L('Moat spilling over the edge', a['moat']),
        L(f'Waterfalls, {FALL_LENGTH} blocks down towards the clouds', front_fall),
        L(f'Ring of {RING_COUNT} atoll isles, floors y {RING_Y[0]} and {RING_Y[1]}', a['ring'][0][0]),
        L('Ring bridges', a['ring_bridges'][1], side='right'),
        L('Spoke bridges up to the citadel', a['spokes'][0]),
        L(f'Summit, y {sy}: {min(RING_Y) - sy} blocks below the lowest floor', (sx + 0.5, sy + 1, sz + 0.5),
          side='right'),
    ]
    front_labels = [
        L(f'Minarets, top y {top}', a['minaret'], side='right'),
        L(f'Citadel isle, y {CITADEL_Y}', (CENTRE[0] - CITADEL_R + 0.5, CITADEL_Y, 0), side='left'),
        L(f'Ring isles, y {RING_Y[0]} and {RING_Y[1]} (lowest floor {min(RING_Y)})',
          (a['ring'][2][0][0], RING_Y[0], 0), side='right'),
        L('Waterfalls', (front_fall[0], front_fall[1], 0), side='left'),
        L(f'Undersides down to y {low_rock}', (CENTRE[0] + 0.5, low_rock, 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L(f'Minarets with gold caps, top y {top}', a['minaret'], side='right'),
        L('Palace: packed mud, gold dome', a['dome'], side='right'),
        L('Moat and channels to the falls', a['moat']),
        L('Mud brick houses, acacia roofs', a['houses']),
        L('Atoll isle: sand rim, palms, gold shrine', a['ring'][0][0]),
        L('Waterfall', front_fall),
        L('Spoke bridge', a['spokes'][0], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (CITADEL_Y - 60, None)},
                     [(CITADEL_Y, ''), (RING_Y[0], ''), (RING_Y[1], '')],
                     f'A ring of atoll isles round a citadel isle, floors y {min(RING_Y)} to {CITADEL_Y}; '
                     f'waterfalls pour off the citadel.',
                     close_note=f'Cut at y {CITADEL_Y - 60}. A Driftholm variation in warm terracotta, packed mud '
                                'and gold, with sand rims, palms and water.',
                     heading='Driftholm variation')


if __name__ == '__main__':
    main()
