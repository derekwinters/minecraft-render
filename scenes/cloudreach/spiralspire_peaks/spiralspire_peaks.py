"""Cloudreach: Spiralspire with towers on the peaks (a towered Needlecrown variation).

    python -m blockrender scenes/cloudreach/spiralspire_peaks/spiralspire_peaks.py

Spiralspire unchanged on the main summit (spiralspire/spiralspire.py, reused
through its build_city), plus a tower on each of the mountain's lesser peaks
(USER: "try the needlecrown variations with towers on each mountain peak").
Each tower is a slimmer copy of the needle's idea: a foot of the peak's own
rock, a twisted two-lobed shaft (rock up to the clouds, stone bricks above)
wound by its own narrow spiral road, and a small crown terrace with a turret
and an amethyst cap. From each crown a level bridge, arched and braced from
the tower, crosses to the needle's balcony that faces it. The highest crown
stands on the highest peak.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged.

Writes out/cloudreach_spiralspire_peaks_{iso,front,close}.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
from blockrender import World, L        # noqa: E402

BASE = K.load_concept('spiralspire')
NAME = 'Spiralspire with peak towers'
SLUG = 'spiralspire_peaks'

# ------------------------------------------------------------------ the peak towers (ESTIMATES)
# Each tower's crown is level with the needle balcony it bridges to; the balcony is picked as the
# one facing the tower at about the wanted height (the highest crown on the highest peak).
WANT_CROWN = {'West shoulder': 268, 'East subpeak': 252, 'North shoulder': 257}
FOOT = (24, 12, 7.5, 4.8)     # rock foot: depth below the peak top, rise above it, radius low, high
SHAFT_R = 4.0                 # mean shaft radius
LOBE = 0.30                   # two lobes, as on the needle
TWIST = 0.06                  # radians per block
ROCK_TO = 200                 # rock up to here, stone bricks above
ROAD_IN, ROAD_W, ROAD_TURN = 4, 3, 22   # the tower's own spiral road
CROWN_R = 7
TURRET = (2, 6)               # radius, wall height
CAP = 7                       # amethyst cone
BRIDGE_W = 3
BRIDGE_ARCH = 3
BRACES = ((22, 0.33), (36, 0.62))   # (drop below the crown at the tower, share of the span reached)

ROAD, RAIL = BASE.ROAD, BASE.RAIL
WALL, TRIM, PAVE = BASE.WALL, BASE.TRIM, BASE.PAVE
ROOF_CAP, GLASS, GOLD = BASE.ROOF_CAP, BASE.GLASS, BASE.GOLD


def pick_balcony(balconies, sx, sz, p, want):
    """The needle balcony facing peak p (within 40 degrees) nearest the wanted height."""
    th = P.heading((sx, sz), (p['x'], p['z']))

    def off(b):
        (bx, _, bz), _f = b
        d = P.heading((sx, sz), (bx, bz)) - th
        return abs(math.atan2(math.sin(d), math.cos(d)))
    facing = [b for b in balconies if off(b) < math.radians(40)]
    return min(facing, key=lambda b: abs(b[1] - want))


def build_tower(t, p, crown_y, target):
    """One peak tower with its crown at crown_y and a bridge to target (x, z) at that height."""
    w = World()
    a = {}
    px, pz, top = p['x'], p['z'], p['top']
    depth, rise, r_lo, r_hi = FOOT
    rock_top = P.rock_foot(w, t, p, depth, rise, r_lo, r_hi, seed=px)

    def radius(y, th):
        return SHAFT_R * (1 + LOBE * math.cos(2 * (th - TWIST * y)))
    shaft = K.solid_of_revolution(px, pz, rock_top - 2, crown_y - 4, radius, int(SHAFT_R * (1 + LOBE)) + 2)
    rock = K.rock_pick()
    K.put_shell(w, shaft, lambda x, y, z: rock(x, y, z) if y <= ROCK_TO else (TRIM if y % 6 else WALL))
    start = math.radians(225)
    K.spiral_road(w, px, pz, top + 4, crown_y - 1, ROAD_IN, ROAD_W, ROAD_TURN, ROAD, RAIL, start)
    # corbel, crown terrace, turret, cap
    for k, y in enumerate(range(crown_y - 4, crown_y - 1)):
        for x, z in K.perimeter(K.disc(px, pz, SHAFT_R + 1 + (CROWN_R - SHAFT_R - 1) * (k + 1) / 3)):
            w.put(x, y, z, TRIM)
    cells = K.disc(px, pz, CROWN_R)
    for x, z in cells:
        w.put(x, crown_y - 1, z, PAVE)
    for x, z in K.perimeter(cells):
        w.put(x, crown_y, z, RAIL)
    tr, th_ = TURRET
    K.cylinder(w, px, pz, crown_y, crown_y + th_ - 1, tr, WALL, window=GLASS, window_every=3)
    K.cone(w, px, pz, crown_y + th_, CAP, tr + 1, ROOF_CAP, tip=GOLD)
    a['top'] = crown_y + th_ + CAP + 1
    a['crown'] = P.tower_point(w, crown_y - 1)
    a['shaft'] = P.tower_point(w, (rock_top + crown_y) // 2)
    # the bridge to the balcony, arched, with braces fanning from the tower
    b0 = P.toward((px, pz), target, CROWN_R - 1)
    b1 = target
    a['bridge'] = K.bridge(w, b0, b1, crown_y, crown_y, BRIDGE_W, PAVE, RAIL, arch=BRIDGE_ARCH, under=TRIM)
    span = math.dist(b0, b1)
    th = P.heading((px, pz), target)
    for drop, share in BRACES:
        d = CROWN_R - 1 + span * share
        P.brace(w, (px + 0.5 + (SHAFT_R - 1) * math.cos(th), crown_y - drop, pz + 0.5 + (SHAFT_R - 1) * math.sin(th)),
                (px + 0.5 + d * math.cos(th), crown_y - 2 + BRIDGE_ARCH * math.sin(math.pi * share) - 1,
                 pz + 0.5 + d * math.sin(th)), TRIM, WALL)
    a['brace'] = (px + 0.5 + (CROWN_R + span * 0.2) * math.cos(th), crown_y - 12,
                  pz + 0.5 + (CROWN_R + span * 0.2) * math.sin(th))
    return w, a


def build_city(M, t):
    w, a = BASE.build_city(M, t)
    sx, _, sz = K.summit_point(t)
    towers = []
    for p in P.peaks(M, t):
        (bx, _, bz), fy = pick_balcony(a['balconies'], sx, sz, p, WANT_CROWN[p['name']])
        target = K.rim_toward((int(bx), int(bz)), BASE.BALCONY_R, (p['x'], p['z']), 1)
        tw, ta = build_tower(t, p, fy, target)
        towers.append((p, fy, tw, ta))
    return P.merge(w, *[tw for _, _, tw, _ in towers]), a, towers


def city(M, t):
    """The city World (needle and towers) and the main city's lowest floor (for the sheets)."""
    w, a, _ = build_city(M, t)
    return w, min(f for _, f in a['balconies'])


def main():
    M, t = K.load_mountain()
    city_w, a, towers = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low = min(f for _, f in a['balconies'])
    side = {'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}
    iso_labels = [L(f'Crown spire on the needle, top y {top}', a['spire'], side='right'),
                  L(f'Needle balconies from y {low} (lowest city floor)', a['balconies'][0][0])]
    for p, fy, tw, ta in towers:
        iso_labels.append(L(f'{p["name"]} tower: peak y {p["top"]}, crown y {fy}, top y {ta["top"]}',
                            ta['crown'], side=side[p['name']]))
    west = towers[0][3]
    iso_labels += [L('Arched bridge to a needle balcony, braced from the tower', west['bridge']),
                   L('Each tower has its own spiral road', west['shaft']),
                   L(f'Summit, y {sy}', (sx + 0.5, sy + 1, sz + 0.5), side='right')]
    front_labels = [L(f'Needle crown spire, top y {top}', a['spire'], side='right')]
    for p, fy, tw, ta in towers[:2]:
        front_labels.append(L(f'{p["name"]} tower, crown y {fy}, top y {ta["top"]}',
                              (p['x'] + 0.5, fy, 0), side=side[p['name']]))
        front_labels.append(L(f'{p["name"]}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0),
                              side=side[p['name']]))
    front_labels += [L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='left')]
    close_labels = [L('Needle crown terrace and spire', a['spire'], side='right'),
                    L('Road winding up the needle', a['road'])]
    for p, fy, tw, ta in towers:
        close_labels.append(L(f'{p["name"]} tower crown, y {fy}', ta['crown'], side=side[p['name']]))
    close_labels += [L('Bridge to a balcony', west['bridge']),
                     L('Braces from the tower', west['brace'])]
    levels = [(low, '')] + [(fy, '') for _, fy, _, _ in towers]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (CLOSE_CUT, None)}, levels,
                     'Spiralspire on the summit, a slimmer twisted tower with its own spiral road on each lesser '
                     'peak, bridged level to the needle\'s balconies.',
                     close_note=f'Cut at y {CLOSE_CUT}: the towers stand on the peaks below. The north shoulder '
                                'tower is behind the needle.',
                     heading='Needlecrown variation')


CLOSE_CUT = 196               # the close-up's cut (the towers' crowns and bridges stay in view)

if __name__ == '__main__':
    main()
