"""Cloudreach, a Driftholm variation: Skystair, a vertical archipelago.

    python -m blockrender scenes/cloudreach/skystair/skystair.py

Where Driftholm spreads its isles out, Skystair stacks them: seven floating
isles climb a tight spiral over the summit, each nine blocks higher than the
last, joined by steep stair bridges, so the city reads as one rising helix
of islands. Gate landing at the bottom, houses and towers on the middle
isles, the temple and its spire on the highest. Driftholm's materials
(calcite and quartz, teal and copper roofs, gold), the layout is new.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_skystair_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Skystair'
SLUG = 'skystair'

# ------------------------------------------------------------------ the spiral (ESTIMATES)
CENTRE = (110, 110)      # the spiral's axis, over the summit
SPIRAL_R = (30, 8)       # isle centres from the axis, bottom isle to top isle: the helix narrows
START_ANGLE = 225        # degrees: the lowest isle faces the front-left viewer
STEP_ANGLE = 90          # degrees between one isle and the next (one full turn every 4 isles)
COUNT = 8
FIRST_FLOOR = 232        # the lowest isle's floor top (USER: "way higher than the mountain")
RISE = 10                # floor rise from one isle to the next: top isle at 232 + 7 x 10 = 302
ISLE_R = (13, 12, 11, 10, 9, 8, 7, 7)   # isle radii, bottom to top
DEPTH_PER_R = 1.4        # underside depth per block of radius ...
DEPTH_MAX = 14           # ... at most: clear of the buildings on the isle a turn below (40 lower)
BRIDGE_W = 3
TEMPLE_SIDE, TEMPLE_H, SPIRE_H = 7, 5, 8    # the shrine on the top isle (top about y 317)

WALL, TRIM = 'calcite', 'quartz_block'
ROOF, ROOF_CAP = 'prismarine_brick_stairs', 'light_blue_terracotta'
CONE, GOLD, GLASS = 'weathered_cut_copper', 'gold_block', 'light_blue_stained_glass'
DECK, RAIL, PAVE = 'calcite', 'diorite_wall', 'polished_diorite'


def isles():
    out = []
    for k in range(COUNT):
        th = math.radians(START_ANGLE + k * STEP_ANGLE)
        rr = SPIRAL_R[0] + (SPIRAL_R[1] - SPIRAL_R[0]) * k / (COUNT - 1)
        out.append((int(CENTRE[0] + rr * math.cos(th)), int(CENTRE[1] + rr * math.sin(th)),
                    ISLE_R[k], FIRST_FLOOR + k * RISE))
    return out


def build_city():
    w = World()
    a = {'isles': []}
    spec = isles()
    for k, (cx, cz, r, fy) in enumerate(spec):
        cells = K.blob(cx, cz, r, 0.16, 200 + k)
        low = K.isle(w, cells, fy, min(DEPTH_MAX, int(r * DEPTH_PER_R)), 200 + k, spikes=0.05)
        inner = {c for c, e in K.edge_distance(cells).items() if e > 2}
        taken = set()
        if k == 0:                                   # gate landing and beacon
            for x, z in K.disc(cx, cz, 5) & cells:
                w.put(x, fy - 1, z, PAVE)
            K.cylinder(w, cx, cz, fy, fy + 9, 2, WALL)
            w.fill(cx - 1, fy + 10, cz - 1, cx + 1, fy + 11, cz + 1, 'sea_lantern')
            K.cone(w, cx, cz, fy + 12, 3, 1.5, CONE, tip=GOLD)
            a['gate'] = (cx + 0.5, fy + 11, cz - 0.5)
        elif k == COUNT - 1:                         # the temple on the top isle
            x0, z0 = cx - TEMPLE_SIDE // 2, cz - TEMPLE_SIDE // 2
            for x, z in K.rect(x0 - 2, z0 - 2, x0 + TEMPLE_SIDE + 1, z0 + TEMPLE_SIDE + 1) & cells:
                w.put(x, fy - 1, z, PAVE)
            K.house(w, x0, z0, TEMPLE_SIDE, TEMPLE_SIDE, fy, TEMPLE_H, TRIM, ROOF, ROOF_CAP, window=GLASS,
                    corner=GOLD)
            K.cone(w, cx, cz, fy + TEMPLE_H, SPIRE_H, 2.5, TRIM, tip=GOLD)
            a['temple'] = (cx + 0.5, fy + TEMPLE_H + SPIRE_H + 1.5, cz + 0.5)
        else:
            if k % 2 == 1:                           # a tower and a house or two
                K.tower(w, cx, cz, fy, 10, 2, WALL, CONE, window=GLASS, tip=GOLD, roof_h=5)
                taken |= K.disc(cx, cz, 3)
            for hx, hz, wx, wz in K.place_lots(inner, 210 + k, 2 if k % 2 else 3, [(4, 4), (4, 5), (5, 5)], taken):
                K.house(w, hx, hz, wx, wz, fy, 5, WALL, ROOF, ROOF_CAP, window=GLASS, corner=TRIM)
            K.grove(w, inner - taken, fy, 220 + k, density=0.05, log='birch_log', leaves='birch_leaves')
        a['isles'].append((K.front_point(w, lambda x, y, z, fy=fy, cells=cells: y == fy - 1 and (x, z) in cells),
                           fy, low))
    # stair bridges, rim to rim, each climbing RISE
    for k in range(COUNT - 1):
        (ax, az, ar, ay), (bx, bz, br, by) = spec[k], spec[k + 1]
        mid = K.bridge(w, K.rim_toward((ax, az), ar, (bx, bz)), K.rim_toward((bx, bz), br, (ax, az)),
                       ay, by, BRIDGE_W, DECK, RAIL)
        a.setdefault('bridges', []).append(mid)
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    return build_city()[0], FIRST_FLOOR


def main():
    M, t = K.load_mountain()
    city_w, a = build_city()
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low_rock = min(lo for _, _, lo in a['isles'])
    top_floor = FIRST_FLOOR + (COUNT - 1) * RISE
    iso_labels = [
        L(f'Temple spire on the top isle, top y {top}', a['temple'], side='right'),
        L(f'Top isle, floor y {top_floor}', a['isles'][-1][0], side='right'),
        L(f'Eight isles climb a narrowing spiral, {RISE} blocks a step', a['isles'][4][0]),
        L('Stair bridges between the isles', a['bridges'][1]),
        L(f'Gate isle and beacon, y {FIRST_FLOOR} (lowest floor)', a['gate']),
        L(f'Rock undersides, down to y {low_rock}', K.front_point(city_w, lambda x, y, z: y == low_rock + 2)),
        L(f'Summit, y {sy}: {FIRST_FLOOR - sy} blocks below the lowest floor', (sx + 0.5, sy + 1, sz + 0.5),
          side='right'),
    ]
    front_labels = [
        L(f'Temple spire, top y {top}', a['temple'], side='right'),
        L(f'Top isle, y {top_floor}', (a['isles'][-1][0][0], top_floor, 0), side='right'),
        L(f'Gate isle, y {FIRST_FLOOR} (lowest floor)', (a['isles'][0][0][0], FIRST_FLOOR, 0), side='left'),
        L(f'Undersides down to y {low_rock}', (min(x for x, y, z in city_w.blocks if y == low_rock) + 0.5, low_rock + 0.5, 0),
          side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L('Temple and spire', a['temple'], side='right'),
        L(f'Top isle, y {top_floor}', a['isles'][-1][0], side='right'),
        L(f'Isle 5, y {a["isles"][4][1]}', a['isles'][4][0]),
        L(f'Isle 2, y {a["isles"][1][1]}', a['isles'][1][0], side='right'),
        L('Stair bridges, 3 wide', a['bridges'][2]),
        L('Houses and copper-capped towers', a['isles'][2][0]),
        L('Beacon over the gate landing', a['gate']),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (low_rock - 1, None)},
                     [(f, '') for _, f, _ in a['isles']],
                     f'Eight isles stacked in a spiral, floors y {FIRST_FLOOR} to {top_floor}; nothing touches the mountain.',
                     close_note='A Driftholm variation: the same calcite, quartz, teal and gold, the isles stacked '
                                'into one rising helix joined by stair bridges.',
                     heading='Driftholm variation')


if __name__ == '__main__':
    main()
