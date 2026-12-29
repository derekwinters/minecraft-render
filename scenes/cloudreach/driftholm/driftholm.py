"""Cloudreach concept 1, Driftholm: floating isles high above the mountain.

    python -m blockrender scenes/cloudreach/driftholm/driftholm.py

Six islands hover over the summit with nothing touching the mountain: each a
grassy top over an inverted, craggy cone of rock with stalactite spikes,
joined by arched white bridges. The palace isle in the middle carries a
domed quartz palace and the great tower; around it a lower gate isle with a
beacon, a west isle of houses, an east isle with an observatory, a high
north isle with a temple and an orchard isle. Material identity: white
calcite and quartz walls, teal roofs, gold finials, green gardens.

Concept level (ESTIMATE throughout): massing, not a build plan. y is world
Y; the mountain is mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_driftholm_{iso,front,close}.png.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Driftholm'
SLUG = 'driftholm'

# ------------------------------------------------------------------ isles (ESTIMATES unless noted)
# (key, centre x, centre z, radius, floor top y, underside depth, seed). Floors 232 to 258: every
# floor well above the summit (y 164) (USER: "way higher than the mountain").
ISLES = {
    'palace':  (106, 108, 24, 248, 34, 11),   # the big middle isle, over the summit
    'gate':    (122, 58, 8, 232, 16, 12),     # the lowest, in front: landing and beacon
    'west':    (60, 92, 13, 238, 24, 13),
    'east':    (154, 100, 14, 242, 24, 14),
    'north':   (122, 160, 15, 258, 28, 15),   # the highest isle: the temple
    'orchard': (74, 146, 11, 244, 20, 16),
}
ISLE_WOBBLE = 0.22       # how irregular the isle outlines are (ESTIMATE)
SPIKES = 0.05            # share of underside cells that hang a stalactite (ESTIMATE)
# bridges: (from isle, to isle, arch rise in blocks) (ESTIMATE)
BRIDGES = [('palace', 'gate', 3), ('palace', 'west', 3), ('palace', 'east', 3),
           ('palace', 'north', 2), ('palace', 'orchard', 2), ('orchard', 'north', 3),
           ('west', 'orchard', 3)]
BRIDGE_WIDTH = 3         # (ESTIMATE)

# ------------------------------------------------------------------ buildings (ESTIMATES)
HALL = 17                # palace hall, square side
HALL_H = 10              # palace wall height
DOME_R = 7               # palace dome radius
CORNER_TOWER_H = 20      # the palace's four corner towers
GREAT_TOWER = (108, 124, 3, 40)   # x, z, radius, wall height: the tallest tower, top about y 299
PLAZA_R = 12             # paved plaza round the palace
HOUSES = 16              # houses on the palace isle (attempted)
HOUSE_SIZES = [(5, 5), (5, 7), (6, 7), (5, 6)]
HOUSE_H = 5
OBSERVATORY_R = 6        # east isle dome
TEMPLE = (13, 9)         # north isle temple hall: side, wall height
TEMPLE_SPIRE = 22        # its spire above the hall (ESTIMATE): top about y 300

WALL = 'calcite'
TRIM = 'quartz_block'
ROOF = 'prismarine_brick_stairs'
ROOF_CAP = 'light_blue_terracotta'
CONE = 'weathered_cut_copper'
GOLD = 'gold_block'
GLASS = 'light_blue_stained_glass'
PAVE = 'polished_diorite'
DECK = 'calcite'
RAIL = 'diorite_wall'


def edge_point(a, b, inset=2):
    """The cell on isle a's rim facing isle b (inset blocks in)."""
    ax, az, ar = ISLES[a][:3]
    bx, bz = ISLES[b][:2]
    d = ((bx - ax) ** 2 + (bz - az) ** 2) ** 0.5
    return (int(round(ax + (bx - ax) * (ar - inset) / d)), int(round(az + (bz - az) * (ar - inset) / d)))


def build_city():
    w = World()
    cells, low = {}, {}
    for key, (cx, cz, r, fy, depth, seed) in ISLES.items():
        cells[key] = K.blob(cx, cz, r, ISLE_WOBBLE, seed)
        low[key] = K.isle(w, cells[key], fy, depth, seed, spikes=SPIKES)
    a = {}

    # bridges, rim to rim
    for i, (p, q, arch) in enumerate(BRIDGES):
        mid = K.bridge(w, edge_point(p, q), edge_point(q, p), ISLES[p][3], ISLES[q][3],
                       BRIDGE_WIDTH, DECK, RAIL, arch=arch)
        a[f'bridge_{p}_{q}'] = mid

    # ---- the palace isle
    cx, cz, r, fy = ISLES['palace'][:4]
    taken = set()
    plaza = K.disc(cx, cz, PLAZA_R) & cells['palace']
    for x, z in plaza:
        w.put(x, fy - 1, z, PAVE)
    taken |= plaza
    h0 = HALL // 2
    x0, z0 = cx - h0, cz - h0
    K.house(w, x0, z0, HALL, HALL, fy, HALL_H, TRIM, window=GLASS, corner=WALL, flat=TRIM)
    dome_top = K.dome(w, cx, cz, fy + HALL_H, DOME_R, TRIM, tip=GOLD)
    a['palace'] = (cx + 0.5, dome_top - 2, cz - DOME_R + 2.5)
    a['palace_floor'] = (x0 + 0.5, fy, z0 + 0.5)
    for tx, tz in ((x0, z0), (x0 + HALL - 1, z0), (x0, z0 + HALL - 1), (x0 + HALL - 1, z0 + HALL - 1)):
        K.tower(w, tx, tz, fy, CORNER_TOWER_H, 2, WALL, CONE, window=GLASS, tip=GOLD)
    gx, gz, gr, gh = GREAT_TOWER
    great_top = K.tower(w, gx, gz, fy, gh, gr, WALL, CONE, window=GLASS, roof_h=10, tip=GOLD,
                        band=TRIM)
    a['great'] = (gx + 0.5, great_top + 0.5, gz + 0.5)
    ring = cells['palace'] - K.disc(cx, cz, PLAZA_R + 1)
    ed = K.edge_distance(cells['palace'])
    ring = {c for c in ring if ed[c] > 2}
    for hx, hz, wx, wz in K.place_lots(ring, 21, HOUSES, HOUSE_SIZES, taken):
        K.house(w, hx, hz, wx, wz, fy, HOUSE_H, WALL, ROOF, ROOF_CAP, window=GLASS, corner=TRIM)
    K.grove(w, ring - taken, fy, 31, density=0.05, log='birch_log', leaves='birch_leaves')

    # ---- gate isle: landing and beacon tower
    cx, cz, r, fy = ISLES['gate'][:4]
    for x, z in K.disc(cx, cz, 5) & cells['gate']:
        w.put(x, fy - 1, z, PAVE)
    K.cylinder(w, cx, cz, fy, fy + 13, 2, WALL)
    for x, z in K.disc(cx, cz, 2):
        w.put(x, fy + 13, z, TRIM)
    w.fill(cx - 1, fy + 14, cz - 1, cx + 1, fy + 15, cz + 1, 'sea_lantern')   # the beacon lamp, open
    K.cone(w, cx, cz, fy + 16, 3, 1.5, CONE, tip=GOLD)
    a['gate'] = (cx + 0.5, fy + 15, cz - 0.5)

    # ---- west isle: houses round a small tower
    cx, cz, r, fy = ISLES['west'][:4]
    tk = set(K.disc(cx, cz, 2))
    K.tower(w, cx, cz, fy, 16, 2, WALL, CONE, window=GLASS, tip=GOLD)
    inner = {c for c, e in K.edge_distance(cells['west']).items() if e > 2}
    for hx, hz, wx, wz in K.place_lots(inner, 41, 6, HOUSE_SIZES, tk):
        K.house(w, hx, hz, wx, wz, fy, HOUSE_H, WALL, ROOF, ROOF_CAP, window=GLASS, corner=TRIM)
    K.grove(w, inner - tk, fy, 42, density=0.05)
    a['west'] = (cx + 0.5, fy + 18, cz + 0.5)

    # ---- east isle: observatory
    cx, cz, r, fy = ISLES['east'][:4]
    K.cylinder(w, cx, cz, fy, fy + 5, OBSERVATORY_R, TRIM)
    for x, z in K.disc(cx, cz, OBSERVATORY_R):
        w.put(x, fy + 5, z, TRIM)
    otop = K.dome(w, cx, cz, fy + 6, OBSERVATORY_R, GLASS, tip=GOLD)
    inner = {c for c, e in K.edge_distance(cells['east']).items() if e > 2} - K.disc(cx, cz, OBSERVATORY_R + 2)
    K.grove(w, inner, fy, 51, density=0.07, log='cherry_log', leaves='cherry_leaves')
    a['east'] = (cx + 0.5, otop, cz + 0.5)

    # ---- north isle: the temple, the highest isle
    cx, cz, r, fy = ISLES['north'][:4]
    side, th = TEMPLE
    tx0, tz0 = cx - side // 2, cz - side // 2
    for x, z in K.rect(tx0 - 2, tz0 - 2, tx0 + side + 1, tz0 + side + 1) & cells['north']:
        w.put(x, fy - 1, z, PAVE)
    K.house(w, tx0, tz0, side, side, fy, th, TRIM, ROOF, ROOF_CAP, window=GLASS, corner=GOLD)
    K.cone(w, cx, cz, fy + th, TEMPLE_SPIRE, 3, TRIM, tip=GOLD)
    a['north'] = (cx + 0.5, fy + th + TEMPLE_SPIRE + 1.5, cz + 0.5)
    a['north_floor'] = (tx0 - 2 + 0.5, fy, tz0 - 2 + 0.5)

    # ---- orchard isle: fields and fruit trees
    cx, cz, r, fy = ISLES['orchard'][:4]
    inner = {c for c, e in K.edge_distance(cells['orchard']).items() if e > 1}
    for x, z in inner:
        if z < cz and x % 4 != 0:
            w.put(x, fy - 1, z, 'farmland')
            w.put(x, fy, z, 'wheat')
        elif z < cz:
            w.put(x, fy - 1, z, 'water')
    K.grove(w, {c for c in inner if c[1] > cz + 1}, fy, 61, density=0.12)
    a['orchard'] = (cx + 0.5, fy, cz - 2.5)

    return w, cells, low, a


def city(M, t):
    """The concept's city World and its lowest floor (for the comparison sheets)."""
    return build_city()[0], min(v[3] for v in ISLES.values())


def main():
    M, t = K.load_mountain()
    city, cells, low, a = build_city()
    sx, sy, sz = K.summit_point(t)
    lowest_floor = min(v[3] for v in ISLES.values())
    lowest_rock = min(low.values())
    top = max(y for _, y, _ in city.blocks)
    # a point on the palace isle's underside, at the front: the spikes
    pcx, pcz = ISLES['palace'][:2]
    und = min(((x, y, z) for (x, y, z) in city.blocks if abs(x - pcx + 8) < 3 and abs(z - pcz + 8) < 3),
              key=lambda p: p[1])
    iso_labels = [
        L(f'Great tower, top y {top}', a['great'], side='right'),
        L(f'Temple isle, floor y {ISLES["north"][3]} (highest)', a['north'], side='right'),
        L(f'Palace isle, floor y {ISLES["palace"][3]}: domed palace', a['palace']),
        L(f'Observatory isle, y {ISLES["east"][3]}', a['east'], side='right'),
        L(f'Orchard isle, y {ISLES["orchard"][3]}', a['orchard']),
        L(f'West isle, y {ISLES["west"][3]}', a['west']),
        L(f'Gate isle and beacon, y {ISLES["gate"][3]} (lowest floor)', a['gate'], side='right'),
        L('Arched bridges between the isles', a['bridge_palace_west']),
        L(f'Rock undersides with stalactites, down to y {lowest_rock}', (und[0] + 0.5, und[1], und[2] + 0.5)),
        L(f'Summit, y {sy}: {lowest_floor - sy} blocks below the lowest floor', (sx + 0.5, sy + 1, sz + 0.5), side='right'),
    ]
    front_labels = [
        L(f'Great tower, top y {top}', a['great'], side='right'),
        L(f'Temple isle, y {ISLES["north"][3]}', a['north_floor'], side='right'),
        L(f'Palace isle, y {ISLES["palace"][3]}', a['palace_floor'], side='left'),
        L(f'Gate isle, y {ISLES["gate"][3]} (lowest floor)', (ISLES['gate'][0] + 0.5, ISLES['gate'][3], 0), side='right'),
        L(f'Undersides down to y {lowest_rock}', (und[0] + 0.5, und[1], 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L(f'Great tower, top y {top}', a['great'], side='right'),
        L('Palace: quartz hall, dome, four corner towers', a['palace']),
        L('Temple and spire', a['north'], side='right'),
        L('Observatory: glass dome', a['east'], side='right'),
        L('Orchard: wheat terraces and fruit trees', a['orchard']),
        L('West isle: houses round a tower', a['west']),
        L('Beacon (sea lanterns) over the landing', a['gate'], side='right'),
        L(f'Bridges, {BRIDGE_WIDTH} wide, arched', a['bridge_palace_west']),
        L('Stalactite underside', (und[0] + 0.5, und[1], und[2] + 0.5)),
    ]
    K.render_concept(SLUG, NAME, t, city, iso_labels, front_labels, close_labels,
                     {'y': (lowest_rock - 1, None)},
                     [(v[3], k) for k, v in ISLES.items()],
                     f'Six floating isles, floors y {lowest_floor} to {ISLES["north"][3]}, '
                     f'nothing touching the mountain.',
                     close_note='Calcite and quartz walls, teal roofs, gold finials; '
                                'every isle hangs a rock cone with stalactites.')


if __name__ == '__main__':
    main()
