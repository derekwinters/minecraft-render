"""Cloudreach, a Needlecrown variation: Forkcrown, a three-pronged needle.

    python -m blockrender scenes/cloudreach/forkcrown/forkcrown.py

The needle grows from the summit as in Needlecrown, but just above the
clouds it forks into three leaning prongs of rock. Each prong flares into
its own round crown at its own height: the lowest a ring of houses, the
middle one a garden with a chapel, the highest the spire. Bridges climb
from crown to crown. Needlecrown's materials (the mountain's rock, stone
bricks and andesite, purple roofs and glass, amethyst, cherry).

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_forkcrown_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Forkcrown'
SLUG = 'forkcrown'

# ------------------------------------------------------------------ the needle and the fork (ESTIMATES)
SUMMIT_Y = 164
NEEDLE_FROM_Y = 140      # on the peak, about 14 in radius there (terrain.py heightmap)
BASE_R, SUMMIT_R, FORK_R = 14, 9, 8
FORK_Y = 202             # where the needle splits
PRONG_R = 4.0
PRONG_OUT = 24           # crown centres from the axis
# crowns: (angle in degrees, floor top y, radius); the lowest floor 232 (USER: "way higher
# than the mountain"); angle 225 faces the front-left viewer
CROWNS = [(225, 232, 13), (345, 246, 11), (105, 260, 10)]
CORBEL_H = 12            # each prong flares into its crown over this many blocks
BRIDGE_W = 3
SPIRE = (4, 22, 14)      # the highest crown's tower: radius, wall height, cone (top about y 300)

WALL, TRIM, PAVE = 'polished_andesite', 'stone_bricks', 'smooth_stone'
ROOF, ROOF_CAP = 'purple_concrete_stairs', 'amethyst_block'
GLASS, GOLD, PARAPET = 'purple_stained_glass', 'gold_block', 'stone_brick_wall'
CORBEL, CORBEL_BAND = 'stone_bricks', 'chiseled_stone_bricks'


def crown_centre(sx, sz, ang):
    th = math.radians(ang)
    return int(round(sx + PRONG_OUT * math.cos(th))), int(round(sz + PRONG_OUT * math.sin(th)))


def build_city(M, t):
    w = World()
    a = {'crowns': []}
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y

    def radius(y, th):
        if y <= SUMMIT_Y:
            r = BASE_R + (SUMMIT_R - BASE_R) * (y - NEEDLE_FROM_Y) / (SUMMIT_Y - NEEDLE_FROM_Y)
        else:
            r = SUMMIT_R + (FORK_R - SUMMIT_R) * (y - SUMMIT_Y) / (FORK_Y - SUMMIT_Y)
        return r * (1 + 0.14 * math.sin(3 * th + y * 0.13))
    solid = K.solid_of_revolution(sx, sz, NEEDLE_FROM_Y, FORK_Y + 3, radius, int(BASE_R * 1.2) + 2)
    # the three prongs, from the fork to under each crown
    for ang, fy, r in CROWNS:
        cx, cz = crown_centre(sx, sz, ang)
        solid |= K.thick_line((sx + 0.5, FORK_Y - 2, sz + 0.5), (cx + 0.5, fy - CORBEL_H, cz + 0.5), PRONG_R)
    keep = K.from_peak(t)
    K.put_shell(w, {c for c in solid if keep(*c)}, K.rock_pick())
    a['needle'] = K.front_point(w, lambda x, y, z: y == 186)
    a['fork'] = K.front_point(w, lambda x, y, z: y == FORK_Y + 6)

    # crowns: corbel, floor, parapet, buildings
    centres = []
    for i, (ang, fy, r) in enumerate(CROWNS):
        cx, cz = crown_centre(sx, sz, ang)
        centres.append((cx, cz, r, fy))
        cor = K.solid_of_revolution(cx, cz, fy - CORBEL_H, fy - 1,
                                    lambda y, th, fy=fy, r=r: PRONG_R + 0.5 + (r - PRONG_R - 0.5)
                                    * ((y - fy + CORBEL_H) / (CORBEL_H - 1)) ** 1.4, r + 1)
        K.put_shell(w, cor, lambda x, y, z: CORBEL_BAND if y % 4 == 0 else CORBEL)
        cells = K.disc(cx, cz, r)
        for x, z in cells:
            w.put(x, fy - 1, z, PAVE)
        for x, z in K.perimeter(cells):
            w.put(x, fy, z, PARAPET)
        inner = {c for c, e in K.edge_distance(cells).items() if e > 2}
        if i == 0:                                   # a ring of houses round a small tower
            K.tower(w, cx, cz, fy, 10, 2, WALL, 'amethyst_block', window=GLASS, roof_h=6, tip=GOLD)
            for j, (hx, hz, wx, wz) in enumerate(K.place_lots(inner, 501, 9, [(4, 4), (4, 5), (5, 5)],
                                                              set(K.disc(cx, cz, 3)))):
                K.house(w, hx, hz, wx, wz, fy, 4 + j % 2, WALL if j % 2 else TRIM, ROOF, ROOF_CAP,
                        window=GLASS, corner=TRIM)
            a['houses'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 3 and (x, z) in inner)
        elif i == 1:                                 # a garden and a chapel
            for x, z in inner:
                w.put(x, fy - 1, z, 'grass_block')
            K.house(w, cx - 3, cz - 2, 6, 5, fy, 6, TRIM, ROOF, ROOF_CAP, window=GLASS, corner=WALL)
            K.cone(w, cx, cz, fy + 9, 6, 1.2, TRIM, tip=GOLD)
            K.grove(w, inner - K.rect(cx - 5, cz - 4, cx + 4, cz + 4), fy, 502, density=0.12,
                    log='cherry_log', leaves='cherry_leaves')
            a['garden'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy - 1 and (x, z) in inner)
        else:                                        # the spire
            tr, th, tc = SPIRE
            K.cylinder(w, cx, cz, fy, fy + th - 1, tr, WALL, band=TRIM, band_every=6, window=GLASS, window_every=5)
            for x, z in K.disc(cx, cz, tr):
                w.put(x, fy + th - 1, z, TRIM)
            K.cone(w, cx, cz, fy + th, tc, tr + 1, 'amethyst_block', tip=GOLD)
            a['spire'] = (cx + 0.5, fy + th + tc + 1.5, cz + 0.5)
            K.grove(w, inner - K.disc(cx, cz, tr + 2), fy, 503, density=0.08, log='cherry_log',
                    leaves='cherry_leaves')
        a['crowns'].append((K.front_point(w, lambda x, y, z, fy=fy, c=cells: y == fy - 1 and (x, z) in c), fy))
    # bridges climbing from crown to crown
    for i in range(len(centres)):
        (ax, az, ar, ay), (bx, bz, br, by) = centres[i], centres[(i + 1) % len(centres)]
        if ay > by:
            (ax, az, ar, ay), (bx, bz, br, by) = (bx, bz, br, by), (ax, az, ar, ay)
        m = K.bridge(w, K.rim_toward((ax, az), ar, (bx, bz), 1), K.rim_toward((bx, bz), br, (ax, az), 1),
                     ay, by, BRIDGE_W, TRIM, PARAPET, arch=2)
        a.setdefault('bridges', []).append(m)
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    return build_city(M, t)[0], min(f for _, f, _ in CROWNS)


def main():
    M, t = K.load_mountain()
    city_w, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    (_, f0, _), (_, f1, _), (_, f2, _) = CROWNS
    iso_labels = [
        L(f'Spire crown, floor y {f2}, top y {top}', a['spire'], side='right'),
        L(f'Garden crown, floor y {f1}', a['garden'], side='right'),
        L(f'Lowest crown, floor y {f0}: houses round a tower', a['houses']),
        L('Bridges climbing from crown to crown', a['bridges'][0], side='right'),
        L(f'Three prongs fork from the needle at y {FORK_Y}', a['fork']),
        L('Needle of mountain rock from the summit', a['needle']),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, sz + 0.5), side='right'),
    ]
    front_labels = [
        L(f'Spire, top y {top}', a['spire'], side='right'),
        L(f'Spire crown, y {f2}', (a['crowns'][2][0][0], f2, 0), side='right'),
        L(f'Garden crown, y {f1}', (a['crowns'][1][0][0], f1, 0), side='right'),
        L(f'Lowest crown, y {f0} (lowest city floor)', (a['crowns'][0][0][0], f0, 0), side='left'),
        L(f'Fork, y {FORK_Y}', (sx + 0.5, FORK_Y, 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L('Spire: andesite tower, amethyst cone', a['spire'], side='right'),
        L('Garden crown: chapel, cherry trees', a['garden'], side='right'),
        L('Lowest crown: houses, purple roofs', a['houses']),
        L('Bridge between crowns', a['bridges'][0], side='right'),
        L('Corbel under each crown', K.front_point(city_w, lambda x, y, z: y == f0 - 6)),
        L('Rock prongs from the fork', a['fork']),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (FORK_Y - 6, None)},
                     [(f0, ''), (f1, ''), (f2, '')],
                     f'The needle forks at y {FORK_Y} into three prongs, each carrying a crown: floors y {f0}, '
                     f'{f1} and {f2}.',
                     close_note=f'Cut at y {FORK_Y - 6}. A Needlecrown variation: three linked crowns on a forked '
                                'needle instead of one tiered crown.',
                     heading='Needlecrown variation')


if __name__ == '__main__':
    main()
