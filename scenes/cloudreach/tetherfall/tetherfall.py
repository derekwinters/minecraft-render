"""Cloudreach concept 3, Tetherfall: a floating citadel chained to the mountain.

    python -m blockrender scenes/cloudreach/tetherfall/tetherfall.py

A round, walled citadel floats high over the mountain, a little in front of
and to the right of the summit, on an inverted stepped cone that ends in a
gold pendant. It would drift away but for four heavy chains running down
from its rim to anchor blocks on the west shoulder, the east subpeak, the
north shoulder and the front ridge. The way up is from the peak itself: a
lift shaft rises from the summit straight into the citadel's underside,
wound round by a long spiral stair. On top, an outer ring of houses inside
a towered wall and a raised inner ward with the keep and its gilded spire.
Material identity: polished blackstone and deepslate, gold bands and
finials, iron and blackstone chain links.

Concept level (ESTIMATE throughout): massing, not a build plan. y is world
Y; the mountain is mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_tetherfall_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Tetherfall'
SLUG = 'tetherfall'

# ------------------------------------------------------------------ the citadel (ESTIMATES)
CENTRE = (134, 94)       # offset in front of and right of the summit (108, 112): about 31 blocks (ESTIMATE)
RADIUS = 34              # the citadel disc
RING_Y = 252             # outer ring floor top: the lowest city floor (USER: "way higher than the mountain")
INNER_R = 17             # raised inner ward radius
INNER_Y = 262            # its floor top
CONE_STEPS = [(3, 4)] * 11   # the inverted stepped cone: (inset, drop) per step, about 44 deep
PENDANT = 8              # gold pendant under the cone tip, blocks
WALL_H = 6               # outer wall
WALL_TOWERS = 8          # round towers on the outer wall
KEEP = (13, 18)          # keep: side, wall height on the inner ward
SPIRE_H = 22             # gilded spire on the keep (top about y 306)
HOUSES = 34              # houses in the outer ring (attempted)

# ------------------------------------------------------------------ chains and the lift (ESTIMATES)
# anchors: ('shoulder', i) = the top of mountain.SUBPEAKS[i]; ('ridge', angle, distance) = the
# highest column near that point on a ridge crest
ANCHORS = [('shoulder', 0, 'west shoulder'), ('shoulder', 1, 'east subpeak'),
           ('shoulder', 2, 'north shoulder'), ('ridge', -100, 44, 'front ridge')]
CHAIN_FROM_Y = RING_Y - 6    # chains leave the rim's outer step at this height
LINK = 3                 # chain link length, blocks
SHAFT_HALF = 1           # lift shaft: 3 x 3
STAIR_R = 4              # spiral stair radius round the shaft
STAIR_TURN = 26          # rise per full turn of the stair

STONE = 'polished_blackstone_bricks'
DARK = 'blackstone'
TILE = 'deepslate_tiles'
ROOF = 'deepslate_tile_stairs'
GOLD = 'gold_block'
GILD = 'gilded_blackstone'
PAVE = 'polished_blackstone'
LINK_A, LINK_B = 'iron_block', 'polished_blackstone'


def anchor_at(M, t, f):
    if f[0] == 'shoulder':
        sp = M.SUBPEAKS[f[1]]
        x, z = M.peak_near(t, sp.u, sp.v)
    else:
        ang, dist = math.radians(f[1]), f[2]
        nx, nz = int(M.SUMMIT_X + dist * math.cos(ang)), int(M.SUMMIT_Z + dist * math.sin(ang))
        x, z = max(((x, z) for x in range(nx - 6, nx + 7) for z in range(nz - 6, nz + 7)),
                   key=lambda c: t.y[c[1], c[0]])
    return x, K.ground(t, x, z), z


def build_city(M, t):
    w = World()
    a = {}
    cx, cz = CENTRE
    cells = K.disc(cx, cz, RADIUS)
    ed = K.edge_distance(cells)
    # the platform and the inverted cone under it
    for x, z in cells:
        w.put(x, RING_Y - 1, z, PAVE)
    low = K.stepped_underside(w, cells, RING_Y, CONE_STEPS, DARK, GILD, 0)
    for k in range(1, PENDANT + 1):
        w.put(cx, low - k, cz, GOLD)
        if k < PENDANT // 2:
            for dx, dz in K.N4:
                w.put(cx + dx, low - k, cz + dz, GOLD)
    a['pendant'] = (cx + 0.5, low - PENDANT, cz + 0.5)
    a['cone'] = K.front_point(w, lambda x, y, z: y == RING_Y - 13)
    a['low'] = low - PENDANT

    # ---- outer wall and towers
    K.wall_ring(w, cells, RING_Y, WALL_H, STONE)
    for k in range(WALL_TOWERS):
        th = 2 * math.pi * (k + 0.5) / WALL_TOWERS
        tx, tz = int(round(cx + (RADIUS - 1) * math.cos(th))), int(round(cz + (RADIUS - 1) * math.sin(th)))
        K.tower(w, tx, tz, RING_Y, 13, 3, STONE, TILE, roof_h=8, tip=GOLD, band=GILD)
    a['wall'] = K.front_point(w, lambda x, y, z: y == RING_Y + 2 and (x, z) in cells)

    # ---- inner ward: raised and walled, the keep and its spire
    inner = K.disc(cx, cz, INNER_R)
    for x, z in K.perimeter(inner):
        for yy in range(RING_Y, INNER_Y + 2):
            w.put(x, yy, z, GILD if yy == INNER_Y - 1 else STONE)
    for x, z in inner:
        w.put(x, INNER_Y - 1, z, PAVE)
    for x, z in K.perimeter(inner):
        if (x + z) % 2 == 0:
            w.put(x, INNER_Y + 2, z, STONE)
    side, kh = KEEP
    kx0, kz0 = cx - side // 2, cz - side // 2
    K.house(w, kx0, kz0, side, side, INNER_Y, kh, STONE, window='yellow_stained_glass', corner=GILD,
            flat=STONE)
    for x, z in K.perimeter(K.rect(kx0, kz0, kx0 + side - 1, kz0 + side - 1)):
        if (x + z) % 2 == 0:
            w.put(x, INNER_Y + kh, z, STONE)
    for tx, tz in ((kx0, kz0), (kx0 + side - 1, kz0), (kx0, kz0 + side - 1), (kx0 + side - 1, kz0 + side - 1)):
        K.tower(w, tx, tz, INNER_Y, kh + 6, 2, STONE, TILE, roof_h=6, tip=GOLD)
    K.cone(w, cx, cz, INNER_Y + kh, SPIRE_H, 4, GILD, tip=GOLD)
    a['spire'] = (cx + 0.5, INNER_Y + kh + SPIRE_H + 1.5, cz + 0.5)
    a['keep'] = (kx0 + 0.5, INNER_Y + kh - 3, kz0 + side / 2)
    a['inner'] = K.front_point(w, lambda x, y, z: y == INNER_Y - 1 and (x, z) in K.perimeter(inner))

    # ---- the lift from the summit and the spiral stair round it
    sx, sy, sz = K.summit_point(t)
    under_y = min(y for (x, y, z) in w.blocks if abs(x - sx) <= SHAFT_HALF and abs(z - sz) <= SHAFT_HALF)
    for x in range(sx - SHAFT_HALF, sx + SHAFT_HALF + 1):
        for z in range(sz - SHAFT_HALF, sz + SHAFT_HALF + 1):
            for yy in range(sy + 1, under_y):
                edge = abs(x - sx) == SHAFT_HALF and abs(z - sz) == SHAFT_HALF
                if edge:
                    w.put(x, yy, z, STONE if (yy - sy) % 12 else GOLD)
                elif x != sx or z != sz:
                    w.put(x, yy, z, 'iron_bars')
    for x, z in K.disc(sx, sz, STAIR_R + 2):         # a landing on the summit
        w.put(x, sy, z, PAVE)
    K.helix_stair(w, sx, sz, sy + 1, under_y - 2, STAIR_R, 'deepslate_tile_slab', STAIR_TURN)
    # the lift house on the ring above the shaft
    K.house(w, sx - 2, sz - 2, 5, 5, RING_Y, 6, STONE, ROOF, TILE, window='glass', corner=GILD)
    a['lift'] = (sx - 0.5, (sy + under_y) / 2, sz + 0.5)
    a['lift_low'] = (sx - 0.5, sy + 14, sz + 0.5)
    a['stair_top'] = under_y

    # ---- chains to the anchors
    a['anchors'] = []

    def above_ground(x, y, z):
        return not (0 <= x < t.y.shape[1] and 0 <= z < t.y.shape[0]) or y >= K.ground(t, x, z)
    for f in ANCHORS:
        ax, ay, az = anchor_at(M, t, f)
        d = math.hypot(ax - cx, az - cz)
        rx, rz = cx + (ax - cx) / d * (RADIUS - 2), cz + (az - cz) / d * (RADIUS - 2)
        # anchor block: a stepped stone base with a gold ring
        for x, z in K.disc(ax, az, 3):
            g = K.ground(t, x, z)
            for yy in range(g - 1, ay + 3):
                w.put(x, yy, z, STONE)
        for x, z in K.perimeter(K.disc(ax, az, 3)):
            w.put(x, ay + 2, z, GOLD)
        for x, z in K.disc(ax, az, 1):
            w.put(x, ay + 3, z, STONE)
        K.chain_line(w, (ax + 0.5, ay + 4, az + 0.5), (rx + 0.5, CHAIN_FROM_Y, rz + 0.5), LINK_A, LINK_B,
                     LINK, keep=above_ground)
        q = (CHAIN_FROM_Y - 20 - ay - 4) / (CHAIN_FROM_Y - ay - 4)     # 20 below the rim: in the close-up
        a['anchors'].append(((ax + 0.5, ay + 3, az + 0.5), f[-1], ay,
                             ((ax + rx) / 2 + 0.5, (ay + 4 + CHAIN_FROM_Y) / 2, (az + rz) / 2 + 0.5),
                             (ax + (rx - ax) * q + 0.5, CHAIN_FROM_Y - 20, az + (rz - az) * q + 0.5)))

    # ---- houses in the outer ring
    ring = {c for c in cells if ed[c] > 3} - K.disc(cx, cz, INNER_R + 2) - K.disc(sx, sz, 4)
    taken = set()
    for k in range(WALL_TOWERS):
        th = 2 * math.pi * (k + 0.5) / WALL_TOWERS
        taken |= K.disc(int(round(cx + (RADIUS - 1) * math.cos(th))), int(round(cz + (RADIUS - 1) * math.sin(th))), 5)
    for i, (hx, hz, wx, wz) in enumerate(K.place_lots(ring, 91, HOUSES, [(4, 5), (5, 5), (4, 6), (5, 7)],
                                                       taken, tries=2000)):
        K.house(w, hx, hz, wx, wz, RING_Y, 5 + int(K.rnd(92, i) * 4), STONE if i % 3 else DARK, ROOF, TILE,
                window='yellow_stained_glass', corner=GILD)
    for x, z in ring - taken:
        if (x + z) % 9 == 0 and (x - z) % 5 == 0:
            w.put(x, RING_Y, z, 'lantern')
    a['houses'] = K.front_point(w, lambda x, y, z: y == RING_Y + 6 and ed.get((x, z), 0) > 3
                                and (x, z) not in K.disc(cx, cz, INNER_R + 2))
    return w, a


def city(M, t):
    """The concept's city World and its lowest floor (for the comparison sheets)."""
    return build_city(M, t)[0], RING_Y


def main():
    M, t = K.load_mountain()
    city, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city.blocks)
    anchors = sorted(a['anchors'], key=lambda f: f[0][0] + f[0][2])
    iso_labels = [
        L(f'Keep spire, top y {top}', a['spire'], side='right'),
        L(f'Inner ward, floor y {INNER_Y}', a['inner']),
        L(f'Outer ring, floor y {RING_Y}: houses inside a towered wall', a['houses'], side='right'),
        L(f'Inverted stepped cone, gold pendant to y {a["low"]}', a['pendant'], side='right'),
        L(f'Lift and spiral stair from the summit to y {a["stair_top"]}', a['lift_low'], side='left'),
        L(f'Summit, y {sy}: {RING_Y - sy} blocks below the city', (sx + 0.5, sy + 1, sz + 0.5), side='right'),
    ]
    sides = {'north shoulder': 'left', 'west shoulder': 'left', 'front ridge': 'right', 'east subpeak': 'right'}
    for p, name, ay, mid, _ in anchors:
        iso_labels.append(L(f'Chain to the {name} (anchor y {ay})', mid, side=sides[name]))
    front_labels = [
        L(f'Keep spire, top y {top}', a['spire'], side='right'),
        L(f'Inner ward, y {INNER_Y}', (CENTRE[0] - INNER_R + 0.5, INNER_Y, 0), side='left'),
        L(f'Outer ring, y {RING_Y} (lowest city floor)', (CENTRE[0] + RADIUS + 0.5, RING_Y, 0), side='right'),
        L(f'Pendant, down to y {a["low"]}', (a['pendant'][0], a['pendant'][1], 0), side='right'),
        L('Lift shaft and spiral stair', (a['lift'][0], a['lift'][1], 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L('Chains to the shoulders and the ridge', anchors[0][3], side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L(f'Keep with gilded spire, top y {top}', a['spire'], side='right'),
        L('Keep: blackstone, gilded corners, four turrets', a['keep']),
        L(f'Inner ward, y {INNER_Y}', a['inner']),
        L(f'Outer ring, y {RING_Y}: houses, lanterns', a['houses'], side='right'),
        L(f'Outer wall, {WALL_H} high, {WALL_TOWERS} towers', a['wall']),
        L('Lift house over the shaft', (sx + 0.5, RING_Y + 8, sz - 2), side='left'),
        L('Inverted stepped cone, gilded bands', a['cone']),
        L('Iron and blackstone chain links', [f for f in anchors if f[1] == 'front ridge'][0][4], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city, iso_labels, front_labels, close_labels,
                     {'y': (RING_Y - 56, None)},
                     [(RING_Y, 'ring'), (INNER_Y, 'inner ward')],
                     f'A citadel at y {RING_Y}, offset from the peak, held by four chains; '
                     f'a lift and stair climb from the summit.',
                     close_note=f'Cut at y {RING_Y - 56}: the chains and the lift go on down to the mountain. '
                                'Blackstone and deepslate, gold bands, iron chain links.')


if __name__ == '__main__':
    main()
