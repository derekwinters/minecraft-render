"""Cloudreach, a Needlecrown variation: Spiralspire, a twisted needle with a road.

    python -m blockrender scenes/cloudreach/spiralspire/spiralspire.py

The summit grows on as a taller, twisted needle: its two-lobed section turns
as it rises, so the rock spirals. A broad road winds up round it from the
peak, and above the clouds balconies jut from the road, each with a house:
the city is strung along the climb, not stacked in tiers. At the top, a
small crown terrace with a tower and an amethyst spire. Needlecrown's
materials (the mountain's rock, stone bricks, purple roofs, amethyst).

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_spiralspire_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Spiralspire'
SLUG = 'spiralspire'

# ------------------------------------------------------------------ the needle (ESTIMATES)
SUMMIT_Y = 164           # mountain/mountain.py's summit
NEEDLE_FROM_Y = 140      # starts on the peak, where it is about 14 in radius (terrain.py heightmap)
BASE_R = 14
SHAFT_R = 8.5            # mean radius above the summit
LOBE = 0.32              # how far the two lobes stand out (share)
TWIST = 0.045            # radians of twist per block of height
NEEDLE_TOP = 282         # the needle's flat top
CROWN_Y = 284            # crown terrace floor top
CROWN_R = 11
CROWN_TOWER = (4, 14)    # radius, wall height
CROWN_CAP = 12           # amethyst cone (top about y 314)

# ------------------------------------------------------------------ the road and balconies (ESTIMATES)
ROAD_FROM = 166          # the road starts on the summit landing
ROAD_TO = CROWN_Y - 1
ROAD_IN, ROAD_W = 8, 7   # road from radius 8 (inside the rock) out to 15
ROAD_TURN = 34           # rise per full turn
BALCONY_FROM = 232       # the first balcony: the lowest city floor (USER: "way higher than the mountain")
BALCONY_EVERY = 60       # degrees of road between balconies
BALCONY_R = 4            # balcony radius, centred just outside the road
BALCONY_AT = 18          # balcony centre from the axis

ROAD, RAIL = 'smooth_stone_slab', 'stone_brick_wall'
WALL, TRIM, PAVE = 'polished_andesite', 'stone_bricks', 'smooth_stone'
ROOF, ROOF_CAP = 'purple_concrete_stairs', 'amethyst_block'
GLASS, GOLD = 'purple_stained_glass', 'gold_block'


def radius(y, th):
    if y <= SUMMIT_Y:
        base = BASE_R + (SHAFT_R - BASE_R) * (y - NEEDLE_FROM_Y) / (SUMMIT_Y - NEEDLE_FROM_Y)
    elif y <= NEEDLE_TOP:
        base = SHAFT_R
    else:
        return 0
    lobe = LOBE * math.cos(2 * (th - y * TWIST)) if y > SUMMIT_Y - 6 else 0.1 * math.sin(3 * th)
    return base * (1 + lobe)


def build_city(M, t):
    w = World()
    a = {}
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y
    solid = K.solid_of_revolution(sx, sz, NEEDLE_FROM_Y, NEEDLE_TOP, radius, int(BASE_R * 1.2) + 2)
    keep = K.from_peak(t)
    K.put_shell(w, {c for c in solid if keep(*c)}, K.rock_pick())
    a['needle'] = K.front_point(w, lambda x, y, z: y == 200)
    a['twist'] = K.front_point(w, lambda x, y, z: y == 250)

    # crown terrace on the top: a short corbel, the tower and its spire
    for y in range(NEEDLE_TOP - 4, CROWN_Y - 1):
        r = SHAFT_R + (CROWN_R - SHAFT_R) * (y - NEEDLE_TOP + 5) / 6
        for x, z in K.perimeter(K.disc(sx, sz, r)):
            w.put(x, y, z, TRIM)
    for x, z in K.disc(sx, sz, CROWN_R):
        w.put(x, CROWN_Y - 1, z, PAVE)
    for x, z in K.perimeter(K.disc(sx, sz, CROWN_R)):
        w.put(x, CROWN_Y, z, RAIL)
    cr, ch = CROWN_TOWER
    K.cylinder(w, sx, sz, CROWN_Y, CROWN_Y + ch - 1, cr, WALL, band=TRIM, band_every=5, window=GLASS,
               window_every=5)
    for x, z in K.disc(sx, sz, cr):
        w.put(x, CROWN_Y + ch - 1, z, TRIM)
    K.cone(w, sx, sz, CROWN_Y + ch, CROWN_CAP, cr + 1, 'amethyst_block', tip=GOLD)
    a['spire'] = (sx + 0.5, CROWN_Y + ch + CROWN_CAP + 1.5, sz + 0.5)
    a['crown'] = K.front_point(w, lambda x, y, z: y == CROWN_Y - 1)

    # the summit landing and the road
    for x, z in K.disc(sx, sz, ROAD_IN + ROAD_W):
        if K.ground(t, x, z) <= ROAD_FROM:
            w.put(x, ROAD_FROM - 1, z, PAVE)
    start = math.radians(225)
    pts = K.spiral_road(w, sx, sz, ROAD_FROM, ROAD_TO, ROAD_IN, ROAD_W, ROAD_TURN, ROAD, RAIL, start)
    a['road'] = min((p for p in pts if 200 < p[1] < 215), key=lambda p: p[0] + p[2])

    # balconies with houses along the road above the clouds
    a['balconies'] = []
    turns = (ROAD_TO - ROAD_FROM) / ROAD_TURN
    for k in range(int(turns * 360 / BALCONY_EVERY) + 1):
        ang = k * BALCONY_EVERY
        hy = ROAD_FROM + ROAD_TURN * ang / 360
        fy = int(hy) + 1
        if fy < BALCONY_FROM or fy > ROAD_TO - 6:
            continue
        th = start + math.radians(ang)
        bx, bz = int(round(sx + BALCONY_AT * math.cos(th))), int(round(sz + BALCONY_AT * math.sin(th)))
        cells = K.disc(bx, bz, BALCONY_R)
        for x, z in cells:
            w.put(x, fy - 1, z, PAVE)
            w.put(x, fy - 2, z, TRIM)
        for x, z in K.perimeter(cells):
            w.put(x, fy - 3, z, TRIM)
        K.house(w, bx - 2, bz - 2, 4, 4, fy, 4, WALL if k % 2 else TRIM, ROOF, ROOF_CAP, window=GLASS, corner=TRIM)
        a['balconies'].append(((bx + 0.5, fy, bz + 0.5), fy))
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    w, a = build_city(M, t)
    return w, min(f for _, f in a['balconies'])


def main():
    M, t = K.load_mountain()
    city_w, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low = min(f for _, f in a['balconies'])
    first = min(a['balconies'], key=lambda b: b[1])
    front_bal = min(a['balconies'], key=lambda b: b[0][0] + b[0][2])
    iso_labels = [
        L(f'Crown tower and amethyst spire, top y {top}', a['spire'], side='right'),
        L(f'Crown terrace, floor y {CROWN_Y}', a['crown'], side='right'),
        L(f'Balcony houses along the road, from y {low}', front_bal[0]),
        L('Twisted two-lobed needle of mountain rock', a['twist'], side='right'),
        L(f'Road winding up from the summit, {ROAD_TURN} blocks a turn', a['road']),
        L(f'Summit, y {sy}: the road starts here', (sx + 0.5, sy + 2, sz + 0.5), side='right'),
    ]
    front_labels = [
        L(f'Crown spire, top y {top}', a['spire'], side='right'),
        L(f'Crown terrace, y {CROWN_Y}', (sx - CROWN_R + 0.5, CROWN_Y, 0), side='left'),
        L(f'First balcony, y {low} (lowest city floor)', (first[0][0], low, 0), side='right'),
        L('Road winding round the needle', (a['road'][0], a['road'][1], 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L('Crown tower, amethyst spire', a['spire'], side='right'),
        L('Crown terrace on a corbel', a['crown'], side='right'),
        L('Balcony with a house', front_bal[0]),
        L('Road: smooth stone, walled edge', (a['road'][0], max(a['road'][1], 222), a['road'][2])
          if a['road'][1] > 216 else K.front_point(city_w, lambda x, y, z: y == 224 and
                                                    city_w.get(x, y, z).name == ROAD)),
        L('Twisted rock needle', a['twist'], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (216, None)},
                     [(low, ''), (CROWN_Y, '')],
                     f'A twisted needle from the summit with a road winding up it; balcony houses from y {low}, '
                     f'the crown at y {CROWN_Y}.',
                     close_note='Cut at y 216. A Needlecrown variation: the city strung along a spiral road '
                                'instead of stacked in tiers.',
                     heading='Needlecrown variation')


if __name__ == '__main__':
    main()
