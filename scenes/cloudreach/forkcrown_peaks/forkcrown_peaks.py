"""Cloudreach: Forkcrown with towers on the peaks (a towered Needlecrown variation).

    python -m blockrender scenes/cloudreach/forkcrown_peaks/forkcrown_peaks.py

Forkcrown unchanged on the main summit (forkcrown/forkcrown.py, reused
through its build_city), plus a tower on each of the mountain's lesser peaks
(USER: "try the needlecrown variations with towers on each mountain peak").
Each tower echoes the fork's prongs: a foot of the peak's own rock, a rock
prong leaning toward the nearest of the three crowns, a corbel of stone
bricks flaring into a small crown with a turret, and a long level bridge,
arched and braced from the prong, across to that crown. Each tower's crown is
level with the crown it links to (232, 246 and 260), so the north shoulder's
tower, linked to the highest crown, is the tallest though its peak is lowest.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged.

Writes out/cloudreach_forkcrown_peaks_{iso,front,close}.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
from blockrender import World, L        # noqa: E402

BASE = K.load_concept('forkcrown')
NAME = 'Forkcrown with peak towers'
SLUG = 'forkcrown_peaks'

# ------------------------------------------------------------------ the peak towers (ESTIMATES)
FOOT = (24, 10, 7.5, 5.0)     # rock foot: depth below the peak top, rise above it, radius low, high
PRONG_R = BASE.PRONG_R        # as the fork's prongs
LEAN = 7                      # the prong's top leans this far toward its crown
CORBEL_H = 9
CROWN_R = 7
TURRET = (2, 9, 7)            # radius, wall height, amethyst roof height
BRIDGE_W = BASE.BRIDGE_W
BRIDGE_ARCH = 3
BRACES = ((18, 0.30), (32, 0.60))   # (drop below the crown at the prong, share of the span reached)

WALL, TRIM, PAVE = BASE.WALL, BASE.TRIM, BASE.PAVE
GLASS, GOLD, PARAPET = BASE.GLASS, BASE.GOLD, BASE.PARAPET
CORBEL, CORBEL_BAND = BASE.CORBEL, BASE.CORBEL_BAND


def nearest_crown(sx, sz, p):
    """The fork crown (centre x, z, radius, floor) nearest peak p."""
    best = None
    for ang, fy, r in BASE.CROWNS:
        cx, cz = BASE.crown_centre(sx, sz, ang)
        d = math.dist((cx, cz), (p['x'], p['z']))
        if best is None or d < best[0]:
            best = (d, (cx, cz, r, fy))
    return best[1]


def build_tower(t, p, crown):
    w = World()
    a = {}
    px, pz, top = p['x'], p['z'], p['top']
    cx, cz, cr, fy = crown
    depth, rise, r_lo, r_hi = FOOT
    rock_top = P.rock_foot(w, t, p, depth, rise, r_lo, r_hi, seed=pz)
    hx, hz = P.toward((px, pz), (cx, cz), LEAN)           # the crown's centre, over the leaning prong
    prong = K.thick_line((px + 0.5, rock_top - 4, pz + 0.5), (hx + 0.5, fy - CORBEL_H, hz + 0.5), PRONG_R)
    K.put_shell(w, prong, K.rock_pick())
    cor = K.solid_of_revolution(hx, hz, fy - CORBEL_H, fy - 1,
                                lambda y, th: PRONG_R + 0.5 + (CROWN_R - PRONG_R - 0.5)
                                * ((y - fy + CORBEL_H) / (CORBEL_H - 1)) ** 1.4, CROWN_R + 1)
    K.put_shell(w, cor, lambda x, y, z: CORBEL_BAND if y % 4 == 0 else CORBEL)
    cells = K.disc(hx, hz, CROWN_R)
    for x, z in cells:
        w.put(x, fy - 1, z, PAVE)
    for x, z in K.perimeter(cells):
        w.put(x, fy, z, PARAPET)
    tr, th_, tc = TURRET
    K.tower(w, hx, hz, fy, th_, tr, WALL, 'amethyst_block', window=GLASS, roof_h=tc, tip=GOLD)
    a['top'] = max(y for _, y, _ in w.blocks)
    a['hx'] = hx
    a['crown'] = P.tower_point(w, fy - 1)
    a['prong'] = P.tower_point(w, (rock_top + fy) // 2)
    # the bridge to the fork crown, arched, braced from the prong
    b0 = K.rim_toward((hx, hz), CROWN_R, (cx, cz), 1)
    b1 = K.rim_toward((cx, cz), cr, (hx, hz), 1)
    a['bridge'] = K.bridge(w, b0, b1, fy, fy, BRIDGE_W, TRIM, PARAPET, arch=BRIDGE_ARCH, under=TRIM)
    span = math.dist(b0, b1)
    th = P.heading((hx, hz), (cx, cz))
    for drop, share in BRACES:
        d = CROWN_R - 1 + span * share
        y_at = fy - drop
        s = (y_at - (rock_top - 4)) / (fy - CORBEL_H - (rock_top - 4))      # where the prong is at that height
        ox, oz = px + (hx - px) * s, pz + (hz - pz) * s
        P.brace(w, (ox + 0.5 + (PRONG_R - 1) * math.cos(th), y_at, oz + 0.5 + (PRONG_R - 1) * math.sin(th)),
                (hx + 0.5 + d * math.cos(th), fy - 2 + BRIDGE_ARCH * math.sin(math.pi * share) - 1,
                 hz + 0.5 + d * math.sin(th)), TRIM, CORBEL_BAND)
    a['brace'] = (hx + 0.5 + (CROWN_R + span * 0.15) * math.cos(th), fy - 10,
                  hz + 0.5 + (CROWN_R + span * 0.15) * math.sin(th))
    return w, a


def build_city(M, t):
    w, a = BASE.build_city(M, t)
    sx, _, sz = K.summit_point(t)
    towers = []
    for p in P.peaks(M, t):
        crown = nearest_crown(sx, sz, p)
        tw, ta = build_tower(t, p, crown)
        towers.append((p, crown[3], tw, ta))
    return P.merge(w, *[tw for _, _, tw, _ in towers]), a, towers


def city(M, t):
    """The city World (fork and towers) and the main city's lowest floor (for the sheets)."""
    return build_city(M, t)[0], min(f for _, f, _ in BASE.CROWNS)


CLOSE_CUT = 190               # the close-up's cut (the towers' crowns and bridges stay in view)


def main():
    M, t = K.load_mountain()
    city_w, a, towers = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    low = min(f for _, f, _ in BASE.CROWNS)
    side = {'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}
    iso_labels = [L(f'Spire crown on the fork, top y {top}', a['spire'], side='right'),
                  L(f'Fork crowns at y {low}, 246 and 260', a['houses'])]
    for p, fy, tw, ta in towers:
        iso_labels.append(L(f'{p["name"]} tower: peak y {p["top"]}, crown y {fy}, top y {ta["top"]}',
                            ta['crown'], side=side[p['name']]))
    west, north = towers[0][3], towers[2][3]
    iso_labels += [L('Level bridge to the nearest fork crown, braced from the prong', north['bridge']),
                   L('Leaning rock prong on the peak', west['prong']),
                   L(f'Fork, y {BASE.FORK_Y}', a['fork'], side='right')]
    front_labels = [L(f'Spire, top y {top}', a['spire'], side='right')]
    for p, fy, tw, ta in towers[:2]:
        front_labels.append(L(f'{p["name"]} tower, crown y {fy}, top y {ta["top"]}',
                              (ta['hx'] + 0.5, ta['top'], 0), side=side[p['name']]))
        front_labels.append(L(f'{p["name"]}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0),
                              side=side[p['name']]))
    front_labels += [L(f'Fork, y {BASE.FORK_Y}', (sx + 0.5, BASE.FORK_Y, 0), side='right'),
                     L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='left')]
    close_labels = [L('Spire crown', a['spire'], side='right'),
                    L('Houses round a tower, the lowest fork crown', a['houses'])]
    for p, fy, tw, ta in towers:
        close_labels.append(L(f'{p["name"]} tower crown, y {fy}', ta['crown'], side=side[p['name']]))
    close_labels += [L('Bridge to the highest fork crown', north['bridge'], side='right'),
                     L('Braces from the prong', north['brace'])]
    levels = [(f, '') for _, f, _ in BASE.CROWNS]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (CLOSE_CUT, None)}, levels,
                     'Forkcrown on the summit, a leaning prong tower with a small crown on each lesser peak, '
                     'bridged level to the nearest fork crown.',
                     close_note=f'Cut at y {CLOSE_CUT}: the towers stand on the peaks below.',
                     heading='Needlecrown variation')


if __name__ == '__main__':
    main()
