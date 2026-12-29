"""Cloudreach: Halo with towers on the peaks (a towered Needlecrown variation).

    python -m blockrender scenes/cloudreach/halo_peaks/halo_peaks.py

Halo unchanged on the main summit (halo/halo.py, reused through its
build_city), plus a tower on each of the mountain's lesser peaks (USER: "try
the needlecrown variations with towers on each mountain peak"). Each tower is
a small cousin of the needle: a foot of the peak's own rock, a slim stone
brick shaft with gold bands and purple glass, a small halo ring at the main
halo's height (y 236) joined to it by a level spoke bridge propped on a strut
from the shaft, and a shrine with a gold spire on top. The tallest tower
stands on the highest peak.

Concept level (ESTIMATE throughout). y is world Y; the mountain is
mountain/mountain.py unchanged.

Writes out/cloudreach_halo_peaks_{iso,front,close}.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
from blockrender import World, L        # noqa: E402

BASE = K.load_concept('halo')
NAME = 'Halo with peak towers'
SLUG = 'halo_peaks'

# ------------------------------------------------------------------ the peak towers (ESTIMATES)
SHAFT_TOP = {'West shoulder': 266, 'East subpeak': 256, 'North shoulder': 248}   # the tallest on the highest peak
FOOT = (24, 10, 7.0, 4.5)     # rock foot: depth below the peak top, rise above it, radius low, high
SHAFT_R = 3
RING = (5, 9)                 # the tower's halo: inner, outer radius; floor at the main halo's (y 236)
RING_THICK = 2
SHRINE = (4, 2, 4, 7)         # terrace radius, shrine radius, shrine wall height, gold cone height
BRIDGE_W = 3
STRUT_DROP = 22               # the strut leaves the shaft this far below the halo floor

RING_B, TRIM, PAVE = BASE.RING, BASE.TRIM, BASE.PAVE
SHAFT, SHAFT_BAND = BASE.SHAFT, BASE.SHAFT_BAND
GLASS, GOLD, PARAPET = BASE.GLASS, BASE.GOLD, BASE.PARAPET


def build_tower(t, p, sx, sz):
    w = World()
    a = {}
    px, pz = p['x'], p['z']
    hy = BASE.HALO[2]
    top_y = SHAFT_TOP[p['name']]
    depth, rise, r_lo, r_hi = FOOT
    rock_top = P.rock_foot(w, t, p, depth, rise, r_lo, r_hi, seed=px + pz)
    K.cylinder(w, px, pz, rock_top - 1, top_y, SHAFT_R, SHAFT, band=SHAFT_BAND, band_every=10,
               window=GLASS, window_every=4)
    a['shaft'] = P.tower_point(w, (rock_top + hy) // 2)
    # the small halo
    r_in, r_out = RING
    ring = K.annulus(px, pz, r_in, r_out)
    K.deck(w, ring, hy, RING_THICK, PAVE, RING_B, RING_B)
    for x, z in K.perimeter(ring):
        w.put(x, hy, z, PARAPET)
    for x, z in K.perimeter(ring) & K.annulus(px, pz, r_out - 1, r_out):
        if (x * 3 + z) % 7 == 0:
            K.cylinder(w, x, z, hy, hy + 2, 0, RING_B)
            w.put(x, hy + 3, z, GOLD)
    for k in range(4):                                     # short spokes from the shaft to its halo
        th = math.radians(45 + 90 * k)
        K.bridge(w, P.toward((px, pz), (px + math.cos(th), pz + math.sin(th)), SHAFT_R - 1),
                 P.toward((px, pz), (px + math.cos(th), pz + math.sin(th)), r_in + 1), hy, hy, 2, PAVE, None,
                 under=RING_B)
    a['ring'] = P.tower_point(w, hy - 1)
    # the spoke bridge to the main halo, on a strut from the shaft
    _, m_out, _ = BASE.HALO
    b0 = P.toward((px, pz), (sx, sz), r_out - 1)
    b1 = P.toward((sx, sz), (px, pz), m_out - 2)
    a['bridge'] = K.bridge(w, b0, b1, hy, hy, BRIDGE_W, PAVE, PARAPET, under=RING_B)
    th = P.heading((px, pz), (sx, sz))
    mid = (math.dist((px, pz), b0) + math.dist((px, pz), b1)) / 2
    K.leg(w, (px + 0.5 + (SHAFT_R - 0.5) * math.cos(th), hy - STRUT_DROP, pz + 0.5 + (SHAFT_R - 0.5) * math.sin(th)),
          (px + 0.5 + mid * math.cos(th), hy - 2, pz + 0.5 + mid * math.sin(th)), 1.0, RING_B, GOLD, 9)
    a['strut'] = (px + 0.5 + mid * 0.6 * math.cos(th), hy - 2 - STRUT_DROP * 0.4,
                  pz + 0.5 + mid * 0.6 * math.sin(th))
    # the shrine on top
    tr, sr, sh, sc = SHRINE
    for x, z in K.perimeter(K.disc(px, pz, tr - 0.5)):
        w.put(x, top_y - 1, z, TRIM)
    for x, z in K.disc(px, pz, tr):
        w.put(x, top_y, z, PAVE)
    for x, z in K.perimeter(K.disc(px, pz, tr)):
        w.put(x, top_y + 1, z, PARAPET)
    K.cylinder(w, px, pz, top_y + 1, top_y + sh, sr, RING_B, window=GLASS, window_every=2)
    K.cone(w, px, pz, top_y + sh + 1, sc, sr + 1, GOLD, tip=GOLD)
    a['top'] = max(y for _, y, _ in w.blocks)
    a['spire'] = (px + 0.5, a['top'] + 0.5, pz + 0.5)
    return w, a


def build_city(M, t):
    w, a = BASE.build_city(M, t)
    sx, _, sz = K.summit_point(t)
    towers = []
    for p in P.peaks(M, t):
        tw, ta = build_tower(t, p, sx, sz)
        towers.append((p, tw, ta))
    return P.merge(w, *[tw for _, tw, _ in towers]), a, towers


def city(M, t):
    """The city World (needle, halos and towers) and the main city's lowest floor (for the sheets)."""
    return build_city(M, t)[0], BASE.HALO[2]


CLOSE_CUT = 200               # the close-up's cut (the towers' halos and bridges stay in view)


def main():
    M, t = K.load_mountain()
    city_w, a, towers = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    hy, uy = BASE.HALO[2], BASE.UPPER[2]
    side = {'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}
    iso_labels = [L(f'Gold spire on the needle, top y {top}', a['spire'], side='right'),
                  L(f'Main halo, floor y {hy} (lowest city floor); upper halo y {uy}', a['houses'], side='right')]
    for p, tw, ta in towers:
        iso_labels.append(L(f'{p["name"]} tower: peak y {p["top"]}, halo y {hy}, top y {ta["top"]}',
                            ta['spire'], side=side[p['name']]))
    west, north = towers[0][2], towers[2][2]
    iso_labels += [L('Each tower\'s small halo', west['ring']),
                   L('Spoke bridge to the main halo, on a strut', north['bridge']),
                   L(f'Summit, y {sy}', (sx + 0.5, sy + 1, sz + 0.5), side='right')]
    front_labels = [L(f'Needle gold spire, top y {top}', a['spire'], side='right'),
                    L(f'Main halo and tower halos, y {hy}', (sx + BASE.HALO[1] + 0.5, hy, 0), side='right')]
    for p, tw, ta in towers[:2]:
        front_labels.append(L(f'{p["name"]} tower, top y {ta["top"]}', (p['x'] + 0.5, ta['top'], 0),
                              side=side[p['name']]))
        front_labels.append(L(f'{p["name"]}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0),
                              side=side[p['name']]))
    front_labels += [L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='left')]
    close_labels = [L('Needle shrine and gold spire', a['spire'], side='right'),
                    L('Main halo: a ring of houses', a['houses'], side='right')]
    for p, tw, ta in towers:
        close_labels.append(L(f'{p["name"]} tower shrine, top y {ta["top"]}', ta['spire'], side=side[p['name']]))
    close_labels += [L('Tower halo', west['ring']),
                     L('Spoke bridge on a strut', north['strut'])]
    K.render_concept(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                     {'y': (CLOSE_CUT, None)}, [(hy, ''), (uy, '')],
                     f'Halo on the summit, a slim tower on each lesser peak carrying a small halo at y {hy}, '
                     'bridged to the main halo.',
                     close_note=f'Cut at y {CLOSE_CUT}: the towers stand on the peaks below.',
                     heading='Needlecrown variation')


if __name__ == '__main__':
    main()
