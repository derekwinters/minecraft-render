"""Cloudreach, a Driftholm variation: Rootholm, one great isle and its satellites.

    python -m blockrender scenes/cloudreach/rootholm/rootholm.py

One big floating isle over the summit carries a giant world tree with a
timber town round its trunk. Its underside is earth and roots, with root
strands trailing below and gardens hanging down its edges. Four small
satellite isles float lower round it, each hung from the great isle's rim on
two chains and reached by a steep lantern-lit stair bridge. Materials:
oak, spruce and dark oak timber, green gardens, earth and mangrove roots.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_rootholm_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Rootholm'
SLUG = 'rootholm'

# ------------------------------------------------------------------ the great isle (ESTIMATES)
CENTRE = (108, 114)
ISLE_R = 34
ISLE_Y = 252             # floor top of the great isle
ISLE_DEPTH = 36
ROOT_SHARE = 0.10        # share of underside columns that trail a root strand
ROOT_LEN = (4, 12)       # root strand length
DRAPE_SHARE = 0.45       # share of rim cells with a hanging garden
DRAPE_LEN = (3, 11)
TRUNK_R = 3              # the world tree
TRUNK_TOP = 286
CANOPY = (16, 8, 292)    # canopy: horizontal radius, vertical radius, centre y (top about y 300)
HOUSES = 22

# ------------------------------------------------------------------ satellites (ESTIMATES)
SAT_DIST = 58            # satellite centres from the great isle's centre
SATS = [(205, 8, 232), (295, 7, 236), (25, 8, 234), (115, 7, 238)]   # angle, radius, floor top
                         # (lowest floor 232; USER: "way higher than the mountain")
SAT_DEPTH = 14
BRIDGE_W = 3
LANTERN_EVERY = 4

LOG, PLANKS, DARK = 'oak_log', 'spruce_planks', 'dark_oak_log'
ROOF, ROOF_CAP = 'dark_oak_stairs', 'dark_oak_planks'
LEAVES, GARDEN, GARDEN2 = 'oak_leaves', 'azalea', 'flowering_azalea'
DECK, RAIL = 'spruce_planks', 'spruce_fence'
LINK_A, LINK_B = 'iron_block', 'dark_oak_planks'
EARTH = ('dirt', 'coarse_dirt', 'mud', 'dirt')


def bottoms(w, cells):
    """Lowest placed y of each column of a footprint."""
    out = {}
    for (x, y, z) in w.blocks:
        if (x, z) in cells and y < out.get((x, z), 10 ** 6):
            out[(x, z)] = y
    return out


def lantern_bridge(w, a, b, ya, yb):
    """A stair bridge from cell a to cell b with lanterns on its rails."""
    mid = K.bridge(w, a, b, ya, yb, BRIDGE_W, DECK, RAIL)
    (ax, az), (bx, bz) = a, b
    n = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / n, (bz - az) / n
    for s in range(2, int(n) - 1, LANTERN_EVERY):
        yy = int(round(ya + (yb - ya) * s / n))
        for side in (-1, 1):
            x = int(math.floor(ax + 0.5 + ux * s + side * uz * (BRIDGE_W / 2 - 0.5)))
            z = int(math.floor(az + 0.5 + uz * s - side * ux * (BRIDGE_W / 2 - 0.5)))
            if w.get(x, yy, z) is not None and w.get(x, yy + 1, z) is None:
                w.put(x, yy + 1, z, 'lantern')
    return mid


def build_city():
    w = World()
    a = {'sats': []}
    cx, cz = CENTRE
    cells = K.blob(cx, cz, ISLE_R, 0.14, 400)
    low = K.isle(w, cells, ISLE_Y, ISLE_DEPTH, 400, rocks=EARTH, tip='mangrove_roots', spikes=0.06)
    # root strands under the isle, hanging gardens down its edges
    roots_low = low
    for (x, z), b in bottoms(w, cells).items():
        if K.rnd(401, x, z) < ROOT_SHARE:
            n = ROOT_LEN[0] + int(K.rnd(402, x, z) * (ROOT_LEN[1] - ROOT_LEN[0] + 1))
            for k in range(1, n + 1):
                w.put(x, b - k, z, 'mangrove_roots' if k < n else 'hanging_roots')
            roots_low = min(roots_low, b - n)
    a['roots'] = K.front_point(w, lambda x, y, z: y == low + 4 and w.get(x, y, z).name in ('mangrove_roots',))
    a['roots_low'] = roots_low
    K.drape(w, cells, ISLE_Y, 403, DRAPE_SHARE, DRAPE_LEN[0], DRAPE_LEN[1], LEAVES)
    K.drape(w, cells, ISLE_Y, 404, DRAPE_SHARE / 3, DRAPE_LEN[0], DRAPE_LEN[1] - 3, GARDEN2)
    a['drape'] = K.front_point(w, lambda x, y, z: y == ISLE_Y - 5 and w.get(x, y, z).name == LEAVES)

    # the world tree: trunk with flaring roots, canopy shell
    for y in range(ISLE_Y, TRUNK_TOP + 1):
        r = TRUNK_R + (2 if y < ISLE_Y + 3 else 0)
        for x, z in K.perimeter(K.disc(cx, cz, r)):
            w.put(x, y, z, LOG)
    for ang in range(0, 360, 60):                     # branches into the canopy
        th = math.radians(ang)
        K.leg(w, (cx + 0.5, TRUNK_TOP - 8, cz + 0.5),
              (cx + 0.5 + 10 * math.cos(th), CANOPY[2] - 2, cz + 0.5 + 10 * math.sin(th)), 0.9, LOG)
    hr, vr, cy = CANOPY
    canopy = set()
    for x in range(cx - hr, cx + hr + 1):
        for z in range(cz - hr, cz + hr + 1):
            for y in range(cy - vr, cy + vr + 1):
                q = ((x - cx) / hr) ** 2 + ((z - cz) / hr) ** 2 + ((y - cy) / vr) ** 2
                wob = 0.12 * math.sin(x * 0.7 + y * 0.5) * math.cos(z * 0.6)
                if q <= 1 + wob:
                    canopy.add((x, y, z))
    K.put_shell(w, canopy, lambda x, y, z: GARDEN2 if K.rnd(405, x, y, z) < 0.08 else LEAVES)
    a['tree'] = (cx + 0.5, cy + vr, cz + 0.5)
    a['trunk'] = (cx - TRUNK_R + 0.5, ISLE_Y + 12, cz + 0.5)

    # timber town round the trunk
    ed = K.edge_distance(cells)
    town = {c for c, e in ed.items() if e > 3} - K.disc(cx, cz, TRUNK_R + 4)
    taken = set()
    for i, (hx, hz, wx, wz) in enumerate(K.place_lots(town, 410, HOUSES, [(5, 5), (5, 6), (4, 6), (6, 7)], taken)):
        K.house(w, hx, hz, wx, wz, ISLE_Y, 5 + int(K.rnd(411, i) * 3), PLANKS, ROOF, ROOF_CAP, window='glass',
                corner=DARK)
    K.grove(w, town - taken, ISLE_Y, 412, density=0.03)
    a['houses'] = K.front_point(w, lambda x, y, z: y == ISLE_Y + 3 and (x, z) in town)

    # satellites: hung on chains from the rim, reached by lantern bridges
    rim_y = ISLE_Y - 2
    for k, (ang, r, fy) in enumerate(SATS):
        th = math.radians(ang)
        sx_, sz_ = int(cx + SAT_DIST * math.cos(th)), int(cz + SAT_DIST * math.sin(th))
        sc = K.blob(sx_, sz_, r, 0.12, 420 + k)
        slow = K.isle(w, sc, fy, SAT_DEPTH, 420 + k, rocks=EARTH, tip='mangrove_roots')
        K.drape(w, sc, fy, 430 + k, 0.4, 2, 6, LEAVES)
        inner = {c for c, e in K.edge_distance(sc).items() if e > 2}
        if k % 2 == 0:
            for x, z in inner:
                if x % 3:
                    w.put(x, fy - 1, z, 'farmland')
                    w.put(x, fy, z, 'wheat')
                else:
                    w.put(x, fy - 1, z, 'water')
            K.house(w, sx_ - 2, sz_ + r - 6, 4, 4, fy, 4, PLANKS, ROOF, ROOF_CAP, corner=DARK)
        else:
            K.grove(w, inner, fy, 440 + k, density=0.15)
        # two chains from posts on the satellite up to the great isle's rim
        perp = (-math.sin(th), math.cos(th))
        for side in (-1, 1):
            px, pz = int(round(sx_ - math.cos(th) * (r - 2) + side * perp[0] * 4)), \
                int(round(sz_ - math.sin(th) * (r - 2) + side * perp[1] * 4))
            w.fill(px, fy, pz, px, fy + 2, pz, DARK)
            rx = cx + math.cos(th) * (ISLE_R - 3) + side * perp[0] * 8
            rz = cz + math.sin(th) * (ISLE_R - 3) + side * perp[1] * 8
            K.chain_line(w, (px + 0.5, fy + 3, pz + 0.5), (rx + 0.5, rim_y, rz + 0.5), LINK_A, LINK_B, 2)
        m = lantern_bridge(w, K.rim_toward((sx_, sz_), r, CENTRE), K.rim_toward(CENTRE, ISLE_R, (sx_, sz_)),
                           fy, ISLE_Y)
        a['sats'].append((K.front_point(w, lambda x, y, z, fy=fy, c=sc: y == fy - 1 and (x, z) in c), fy, slow, m,
                          ((px + 0.5 + rx + 0.5) / 2, (fy + 3 + rim_y) / 2, (pz + 0.5 + rz + 0.5) / 2)))
    return w, a


def city(M, t):
    """The variation's city World and its lowest floor (for the comparison sheets)."""
    return build_city()[0], min(f for _, _, f in SATS)


def main():
    M, t = K.load_mountain()
    city_w, a = build_city()
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low_floor = min(f for _, _, f in SATS)
    front_sat = min(a['sats'], key=lambda s: s[0][0] + s[0][2])
    iso_labels = [
        L(f'World tree, canopy top y {top}', a['tree'], side='right'),
        L(f'Great isle, floor y {ISLE_Y}: timber town round the tree', a['houses'], side='right'),
        L('Hanging gardens down the edges', a['drape']),
        L(f'Earth and root underside, strands down to y {a["roots_low"]}', a['roots']),
        L(f'Satellite isle, floor y {front_sat[1]}', front_sat[0]),
        L('Hung from the rim on chains', front_sat[4]),
        L('Lantern-lit stair bridges', front_sat[3], side='right'),
        L(f'Summit, y {sy}: {low_floor - sy} blocks below the lowest floor', (sx + 0.5, sy + 1, sz + 0.5),
          side='right'),
    ]
    front_labels = [
        L(f'World tree, top y {top}', a['tree'], side='right'),
        L(f'Great isle, y {ISLE_Y}', (CENTRE[0] - ISLE_R + 0.5, ISLE_Y, 0), side='left'),
        L(f'Satellites, y {low_floor} to {max(f for _, _, f in SATS)} (lowest floor {low_floor})',
          (front_sat[0][0], front_sat[1], 0), side='right'),
        L(f'Root strands down to y {a["roots_low"]}', (CENTRE[0] + 0.5, a['roots_low'], 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L('World tree: oak trunk, branches, canopy', a['tree'], side='right'),
        L('Trunk', a['trunk']),
        L('Timber houses, dark oak roofs', a['houses'], side='right'),
        L('Hanging gardens', a['drape']),
        L('Mangrove roots trailing below', a['roots']),
        L('Satellite isle: fields or orchard', front_sat[0]),
        L('Chains to the rim', front_sat[4]),
        L('Stair bridge with lanterns', front_sat[3], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (a['roots_low'] - 2, None)},
                     [(ISLE_Y, '')] + [(f, '') for _, _, f in SATS],
                     f'One great isle with a world tree at y {ISLE_Y} and four satellite isles hung below it '
                     f'on chains (from y {low_floor}).',
                     close_note='A Driftholm variation in timber and green: roots and gardens hang from the '
                                'isles, chains and lantern bridges tie the satellites on.',
                     heading='Driftholm variation')


if __name__ == '__main__':
    main()
