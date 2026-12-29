"""Cloudreach concept 2, Highstilt: a deck city on tall legs above the mountain.

    python -m blockrender scenes/cloudreach/highstilt/highstilt.py

One broad, chamfered platform high over the summit, held up by six slender
granite legs that rise, splayed like a table's, from the mountain's
shoulders and ridges (the west shoulder, the east subpeak, the north
shoulder and three ridge crests) to the deck's underside. On the deck a
walled grid town of terracotta and brick houses with red roofs, a park, and
a raised acropolis carrying a copper-domed temple and the clock tower.
Material identity: warm terracotta, brick and packed mud, copper domes,
granite legs with brick bands.

Concept level (ESTIMATE throughout): massing, not a build plan. y is world
Y; the mountain is mountain/mountain.py unchanged (summit y 164).

Writes out/cloudreach_highstilt_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Highstilt'
SLUG = 'highstilt'

# ------------------------------------------------------------------ the deck (ESTIMATES)
DECK_Y = 236             # floor top of the deck (USER: "way higher than the mountain"; ESTIMATE 72 over the summit)
DECK_C = (108, 116)      # deck centre, over the summit (108, 112) (ESTIMATE)
DECK_HALF = (44, 40)     # half-sizes in x and z
DECK_CUT = 24            # corner chamfer
DECK_THICK = 5           # the deck slab
UNDER_STEPS = [(6, 3), (5, 3), (5, 3), (5, 3)]   # inverted steps under the deck: (further inset, drop)
WALL_H = 3               # perimeter wall
STREET = 12              # street grid pitch; streets 2 wide
ACRO_HALF = 15           # acropolis: a raised square terrace, half-size
ACRO_Y = 248             # its floor top
TEMPLE_DOME = 8          # temple dome radius on the acropolis
CLOCK = (122, 130, 3, 44)   # clock tower x, z, radius, wall height on the acropolis (top about y 303)
PARK = (70, 118, 86, 140)   # park quarter, x0 z0 x1 z1 on the deck

# ------------------------------------------------------------------ the legs (ESTIMATES)
LEG_R = 2.3              # leg radius: 5 blocks across
LEG_REACH = 0.72         # where a leg meets the underside: share of the way from the deck centre to above its foot
# feet: ('shoulder', i) = the top of mountain.SUBPEAKS[i]; ('ridge', angle, distance) = the
# highest column near that point on a ridge crest
FEET = [('shoulder', 0, 'west shoulder'), ('shoulder', 1, 'east subpeak'), ('shoulder', 2, 'north shoulder'),
        ('ridge', -100, 42, 'front ridge'), ('ridge', -25, 44, 'right ridge'), ('ridge', 150, 46, 'back-left ridge')]

PAVE = 'packed_mud'
STREET_BLOCK = 'mud_bricks'
WALL = 'bricks'
HOUSE_WALLS = ['terracotta', 'bricks', 'mud_bricks', 'terracotta']
ROOF = 'red_terracotta_stairs'
ROOF_CAP = 'red_terracotta'
COPPER = 'copper_block'
LEG = 'polished_granite'
LEG_BAND = 'bricks'
UNDER = 'polished_granite'
UNDER_BAND = 'bricks'
TRIM = 'smooth_stone'


def foot(M, t, f):
    """(x, ground y, z) of a leg's foot on the mountain."""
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
    cx, cz = DECK_C
    cells = K.octagon(cx, cz, DECK_HALF[0], DECK_HALF[1], DECK_CUT)
    K.deck(w, cells, DECK_Y, DECK_THICK, PAVE, TRIM, UNDER)
    under_low = K.stepped_underside(w, cells, DECK_Y - DECK_THICK + 1, UNDER_STEPS, UNDER, UNDER_BAND, 3)
    a['under'] = K.front_point(w, lambda x, y, z: y == under_low)
    a['under_y'] = under_low

    # ---- legs
    a['feet'] = []
    for f in FEET:
        fx, fy, fz = foot(M, t, f)
        tx = cx + (fx - cx) * LEG_REACH
        tz = cz + (fz - cz) * LEG_REACH
        # keep the top inside the deck
        while (int(tx), int(tz)) not in cells:
            tx, tz = cx + (tx - cx) * 0.95, cz + (tz - cz) * 0.95
        ty = DECK_Y - DECK_THICK
        K.leg(w, (fx + 0.5, fy - 2, fz + 0.5), (tx + 0.5, ty, tz + 0.5), LEG_R, LEG, LEG_BAND, 10)
        # plinth on the mountain and a capital under the deck
        for k, rr in enumerate((4, 3)):
            for x, z in K.disc(fx, fz, rr):
                for yy in range(K.ground(t, x, z) - 1, fy + k):
                    w.put(x, yy, z, LEG_BAND if k == 0 else LEG)
        for k, rr in enumerate((5, 4, 3)):
            for x, z in K.perimeter(K.disc(int(tx), int(tz), rr)) | K.disc(int(tx), int(tz), rr - 1):
                w.put(x, ty - 1 - k, z, LEG)
        a['feet'].append(((fx + 0.5, fy + 2, fz + 0.5), f[-1], fy))
        a.setdefault('legmid', []).append(((fx + tx) / 2 + 0.5, (fy + ty) / 2, (fz + tz) / 2 + 0.5))
        s = (ty - 25 - fy) / (ty - fy)        # a point on the leg 25 below the deck (inside the close-up)
        a.setdefault('legtop', []).append((fx + (tx - fx) * s + 0.5, ty - 25, fz + (tz - fz) * s + 0.5))

    # ---- walls and corner towers
    K.wall_ring(w, cells, DECK_Y, WALL_H, WALL)
    hx, hz = DECK_HALF
    corners = [(cx - hx, cz - hz + DECK_CUT), (cx - hx + DECK_CUT, cz - hz), (cx + hx - DECK_CUT, cz - hz),
               (cx + hx, cz - hz + DECK_CUT), (cx + hx, cz + hz - DECK_CUT), (cx + hx - DECK_CUT, cz + hz),
               (cx - hx + DECK_CUT, cz + hz), (cx - hx, cz + hz - DECK_CUT)]
    for x, z in corners:
        x = min(max(x, cx - hx + 2), cx + hx - 2)
        z = min(max(z, cz - hz + 2), cz + hz - 2)
        K.tower(w, x, z, DECK_Y, 9, 2, WALL, COPPER, roof_h=5)
    a['wall'] = (cx - hx + 0.5, DECK_Y + WALL_H, cz + 0.5)

    # ---- acropolis: raised terrace, temple, clock tower
    acro = K.rect(cx - ACRO_HALF, cz - ACRO_HALF, cx + ACRO_HALF, cz + ACRO_HALF)
    for x, z in K.perimeter(acro):
        for yy in range(DECK_Y, ACRO_Y - 1):
            w.put(x, yy, z, TRIM if (yy - DECK_Y) % 4 == 3 else WALL)
    for x, z in acro:
        w.put(x, ACRO_Y - 1, z, TRIM)
    # a stair up the front
    for k in range(ACRO_Y - DECK_Y):
        for x in range(cx - 2, cx + 3):
            w.put(x, DECK_Y + k - 1, cz - ACRO_HALF - (ACRO_Y - DECK_Y) + k, TRIM)
    K.cylinder(w, cx - 4, cz - 3, ACRO_Y, ACRO_Y + 6, TEMPLE_DOME, TRIM)
    for x, z in K.perimeter(K.disc(cx - 4, cz - 3, TEMPLE_DOME)):
        if (x + z) % 3 == 0:
            w.fill(x, ACRO_Y, z, x, ACRO_Y + 5, z, 'glass')
    dtop = K.dome(w, cx - 4, cz - 3, ACRO_Y + 7, TEMPLE_DOME, COPPER, tip='gold_block')
    a['temple'] = (cx - 4 + 0.5, dtop - 1, cz - 3 - TEMPLE_DOME + 3.5)
    tx, tz, tr, th = CLOCK
    ctop = K.tower(w, tx, tz, ACRO_Y, th, tr, WALL, COPPER, window='glass', roof_h=9, tip='gold_block',
                   band=TRIM)
    for dx, dz in ((0, -tr), (-tr, 0)):         # clock faces
        w.put(tx + dx, ACRO_Y + th - 4, tz + dz, 'gold_block')
    a['clock'] = (tx + 0.5, ctop + 0.5, tz + 0.5)
    a['acro'] = (cx - ACRO_HALF + 0.5, ACRO_Y, cz - ACRO_HALF + 0.5)

    # ---- streets, park and houses
    inner = {c for c, e in K.edge_distance(cells).items() if e > 2} - K.rect(
        cx - ACRO_HALF - 1, cz - ACRO_HALF - 14, cx + ACRO_HALF + 1, cz + ACRO_HALF + 1)
    x0, z0 = cx - hx, cz - hz
    street = {(x, z) for x, z in inner if (x - x0) % STREET < 2 or (z - z0) % STREET < 2}
    for x, z in street:
        w.put(x, DECK_Y - 1, z, STREET_BLOCK)
    park = K.rect(*PARK) & inner
    for x, z in park - street:
        w.put(x, DECK_Y - 1, z, 'grass_block')
    K.grove(w, park - street, DECK_Y, 71, density=0.08)
    a['park'] = ((PARK[0] + PARK[2]) / 2 + 0.5, DECK_Y + 6, (PARK[1] + PARK[3]) / 2 + 0.5)
    taken = set(street) | park
    lots = inner - street - park
    for i, (lx, lz, wx, wz) in enumerate(K.place_lots(lots, 81, 70, [(4, 4), (4, 6), (5, 5), (6, 8), (5, 7)],
                                                       taken, gap=1, tries=3000)):
        hgt = 4 + int(K.rnd(82, i) * 6)
        wall = HOUSE_WALLS[i % len(HOUSE_WALLS)]
        if K.rnd(83, i) < 0.6:
            K.house(w, lx, lz, wx, wz, DECK_Y, hgt, wall, ROOF, ROOF_CAP, window='glass', corner=TRIM)
        else:
            K.house(w, lx, lz, wx, wz, DECK_Y, hgt, wall, window='glass', flat=TRIM)
    a['houses'] = (cx + 26.5, DECK_Y + 6, cz - 26.5)
    return w, a


def city(M, t):
    """The concept's city World and its lowest floor (for the comparison sheets)."""
    return build_city(M, t)[0], DECK_Y


def main():
    M, t = K.load_mountain()
    city, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city.blocks)
    feet = sorted(a['feet'], key=lambda f: f[0][0] + f[0][2])
    iso_labels = [
        L(f'Clock tower, top y {top}', a['clock'], side='right'),
        L(f'Acropolis, floor y {ACRO_Y}: copper-domed temple', a['temple']),
        L(f'Deck, floor y {DECK_Y}: walled grid town', a['houses'], side='right'),
        L('Park', a['park']),
        L(f'Stepped underside, down to y {a["under_y"]}', a['under']),
        L(f'Summit, y {sy}: {DECK_Y - sy} blocks below the deck', (sx + 0.5, sy + 1, sz + 0.5), side='right'),
    ]
    for p, name, fy in feet[:4]:
        iso_labels.append(L(f'Leg from the {name}, foot y {fy}', p))
    front_labels = [
        L(f'Clock tower, top y {top}', a['clock'], side='right'),
        L(f'Acropolis, y {ACRO_Y}', a['acro'], side='left'),
        L(f'Deck, y {DECK_Y} (lowest city floor)', (DECK_C[0] + DECK_HALF[0] + 0.5, DECK_Y, 0), side='right'),
        L(f'Underside, down to y {a["under_y"]}', (DECK_C[0] + 0.5, a['under_y'], 0), side='left'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L('Six granite legs from the shoulders and ridges', a['legmid'][3], side='right'),
        L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L(f'Clock tower, top y {top}', a['clock'], side='right'),
        L('Temple: copper dome on a glazed drum', a['temple']),
        L(f'Acropolis terrace, y {ACRO_Y}, stair up the front', a['acro']),
        L('Terracotta and brick houses on a street grid', a['houses'], side='right'),
        L('Park', a['park']),
        L(f'Brick wall, {WALL_H} high, with copper-capped towers', a['wall']),
        L('Legs: granite, banded with brick, up to capitals',
                  min(a['legtop'], key=lambda p: p[0] + p[2])),
        L('Inverted steps under the deck', a['under'], side='right'),
    ]
    K.render_concept(SLUG, NAME, t, city, iso_labels, front_labels, close_labels,
                     {'y': (DECK_Y - 40, None)},
                     [(DECK_Y, 'deck'), (ACRO_Y, 'acropolis')],
                     f'One deck at y {DECK_Y} on six legs from the shoulders and ridges.',
                     close_note=f'Cut at y {DECK_Y - 40}: the legs go on down to the mountain. '
                                'Terracotta, brick and packed mud, red roofs, copper domes.')


if __name__ == '__main__':
    main()
