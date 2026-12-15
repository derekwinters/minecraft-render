"""Pale oak bridge: concept renders of the short (one arch, shore abutments only)
and the long (three arches on two piers) crossing, over water, plus the short
one over land.

    python -m blockrender scenes/pale-oak-bridge/pale_oak_bridge.py

In out/:

    pale_oak_bridge_short_side.png   side elevation, one arch between the banks
    pale_oak_bridge_short_iso.png    the same from the front-left
    pale_oak_bridge_long_side.png    side elevation, three arches on two piers
    pale_oak_bridge_long_iso.png     the same from the front-left
    pale_oak_bridge_short_land.png   the short bridge over a dry hollow (land)
    pale_oak_bridge_both_iso.png     both crossings side by side, same scale

Every number here is a design PROPOSAL (ESTIMATE); the user gave no sizes.
Shared numbers (deck width, water depth, arch rise) are in bridge_kit.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bridge_kit as K                                    # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
STEM = f'{OUT}/pale_oak_bridge'

# ---------------------------------------------------------------- dimensions
SHORT_SPANS = [11]          # ESTIMATE: one 11-wide arch between the shore abutments
LONG_SPANS = [10, 14, 10]   # ESTIMATE: three arches, the middle one wider (40 between banks)
PIER_W = 3                  # ESTIMATE: pier thickness along the bridge
SHORT_CAMBER = 2            # ESTIMATE: deck rise bank -> middle, short bridge (rows)
LONG_CAMBER = 3             # ESTIMATE: deck rise bank -> middle, long bridge (rows)
BOTH_GAP_Z = 6              # ESTIMATE (view only): gap between the two sites in the comparison

# ---------------------------------------------------------------- view settings
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
SIDE_SCALE = 44             # ESTIMATE (view only): px per block, short side elevation
LONG_SIDE_SCALE = 30        # ESTIMATE (view only): px per block, long side elevation
ISO_YAW = 25                # ESTIMATE (view only): turn toward the front (arch) face
ISO_PITCH = 28              # ESTIMATE (view only): a little flatter than true iso
ISO_SCALE = 34              # ESTIMATE (view only): px per block, short iso views
LONG_ISO_SCALE = 26         # ESTIMATE (view only): px per block, long iso view
STYLE = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

MATERIALS = ('Polished diorite arch rings and coping, calcite spandrels, pale-oak deck, '
             'pale-oak fence railings, stripped pale-oak lantern posts')


def build(spans, camber, water=True):
    w = World()
    info = K.build_bridge(w, spans, pier_w=PIER_W, camber=camber, water=water)
    return w, info


def offset(dst, src, dx, dz):
    for (x, y, z), b in src.blocks.items():
        dst.blocks[(x + dx, y, z + dz)] = b


def note(info, water=True):
    d = info['deck']
    top = max(d.values()) + 1
    arches = ' + '.join(str(s) for s in info['spans'])
    piers = (f', {len(info["piers"])} piers {info["pier_w"]} thick' if info['piers']
             else ', shore abutments only')
    under = (f'water surface {K.WATER_LINE} (3 below the banks), '
             f'{K.WATER_TOP - K.BED} deep' if water else
             f'dry hollow at {K.WATER_LINE} (3 below the banks)')
    return (f'PROPOSAL. Deck {K.DECK_W} wide (3-wide walkway), {info["length"]} long; '
            f'arches {arches} open{piers}; walking level 0 at the banks, {top} at the '
            f'crown; {under}.\n{MATERIALS}.')


def short_labels(info, iso_view):
    d, t = info['deck'], info['total']
    span = info['spans'][0]
    ring = K.arch_profile(span)
    cx = t // 2
    sx = 1                                  # a column with calcite between ring and deck
    while d[sx] - 1 <= ring[sx]:
        sx -= 1
    end = info['x1']
    out = [
        L('Lantern post: stripped pale oak, lantern on top', (end + 0.5, d[end] + 2.5, 0.5), 'right'),
        L('Railing: pale-oak fence on polished-diorite coping', (cx + 3.5, d[cx + 3] + 1.5, 0.5), 'right'),
        L(f'Arch ring: polished diorite, {span} open, rise {K.arch_rise(span)}',
          (1.5, ring[1] + 0.5, 0), 'left'),
        L('Spandrel: calcite', (sx + 0.5, d[sx] - 0.5, 0), 'left'),
        L('Water surface 3 below the bank', (cx - 2.5, K.WATER_LINE, -1.5), 'left'),
        L('Bank: grass over dirt and stone', (-K.APPROACH - 2.5, 0, -1.5), 'left'),
    ]
    if iso_view:
        out.append(L('Walkway: pale-oak planks, stairs at each step', (cx - 1.5, d[cx - 1] + 1, 2.5),
                     'right'))
        out.append(L('Shore abutment: polished-diorite face course', (t, K.WATER_LINE + 0.5, 3.5),
                     'right'))
    return out


def long_labels(info):
    d, t = info['deck'], info['total']
    (p0a, p0b), (p1a, p1b) = info['piers']
    pm0, pm1 = p0a + 1, p1a + 1
    mid = t // 2
    (_, a0, a1), (_, m0, m1) = info['runs'][0], info['runs'][2]
    side, middle = info['spans'][0], info['spans'][1]
    rs, rm = K.arch_profile(side), K.arch_profile(middle)
    return [
        L('Lantern posts at the two ends and over each pier', (pm0 + 0.5, d[pm0] + 2.5, 0.5), 'left'),
        L('Railing: pale-oak fence on polished-diorite coping', (m1 + 6.5, d[m1 + 6] + 1.5, 0.5), 'right'),
        L('Deck rises 3 rows to the middle arch', (mid + 0.5, d[mid] + 1, 2.5), 'right'),
        L(f'Middle arch: {middle} open, rise {K.arch_rise(middle)}',
          (m0 + 3.5, rm[3] + 0.5, 0), 'left'),
        L(f'Side arches: {side} open, rise {K.arch_rise(side)}',
          (a0 + 1.5, rs[1] + 0.5, 0), 'left'),
        L('Pier: a slim pilaster up to the coping', (pm1 + 0.5, d[pm1] - 1.5, -0.5), 'right'),
        L('Pointed cutwater, stair cap just above the water', (pm1 + 0.5, K.WATER_LINE + 0.5, -1.5), 'right'),
        L('Calcite spandrels', (p0b + 2.5, d[p0b + 2] - 0.5, 0), 'left'),
        L('Water surface 3 below the banks', (a0 + 2.5, K.WATER_LINE, -2.5), 'left'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    sw, si = build(SHORT_SPANS, SHORT_CAMBER)
    lw, li = build(LONG_SPANS, LONG_CAMBER)
    title_s = 'Pale oak bridge, short span: one arch, shore abutments only'
    title_l = 'Pale oak bridge, long span: three arches on two piers'

    render(sw, ortho('front'), f'{STEM}_short_side.png', scale=SIDE_SCALE, style=STYLE,
           ruler=True, title=title_s + ' (side elevation)', note=note(si),
           labels=short_labels(si, False))
    render(sw, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{STEM}_short_iso.png', style=STYLE,
           scale=ISO_SCALE,
           title=title_s, note=note(si), labels=short_labels(si, True))
    render(lw, ortho('front'), f'{STEM}_long_side.png', scale=LONG_SIDE_SCALE, style=STYLE,
           ruler=True, title=title_l + ' (side elevation)', note=note(li),
           labels=long_labels(li))
    render(lw, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{STEM}_long_iso.png', style=STYLE,
           scale=LONG_ISO_SCALE,
           title=title_l, note=note(li), labels=long_labels(li))

    # both crossings side by side: the short one behind, centred on the long one
    both = World()
    offset(both, lw, 0, 0)
    depth = K.DECK_W + 2 * (K.BANK_Z + K.CUTWATER)
    dx, dz = (li['total'] - si['total']) // 2, depth + BOTH_GAP_Z
    offset(both, sw, dx, dz)
    sc = dx + si['total'] // 2
    render(both, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{STEM}_both_iso.png',
           style=STYLE, scale=LONG_ISO_SCALE,
           title='Pale oak bridge: the long and the short crossing, same bridge and scale',
           note=(f'PROPOSAL. Front: long crossing, {li["total"]} between the banks, arches '
                 f'{" + ".join(map(str, li["spans"]))} on two piers. Behind: short crossing, '
                 f'{si["total"]} between the banks, one arch on shore abutments.\n{MATERIALS}.'),
           labels=[L(f'Short: one {si["spans"][0]}-wide arch, shore abutments only',
                     (sc + 0.5, si['deck'][si['total'] // 2] + 1.5, dz + 0.5), 'left'),
                   L(f'Long: {len(li["spans"])} arches on {len(li["piers"])} piers in the water',
                     (li['piers'][1][0] + 1.5, li['deck'][li['piers'][1][0] + 1] + 1.5, 0.5),
                     'right')])

    dw, di = build(SHORT_SPANS, SHORT_CAMBER, water=False)
    t = di['total']
    render(dw, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{STEM}_short_land.png', style=STYLE,
           scale=ISO_SCALE,
           title='Pale oak bridge, short span over land: the same bridge, a dry hollow below',
           note=note(di, water=False),
           labels=[L('Same arch, abutments and deck as over water',
                     (t // 2 + 0.5, K.arch_profile(t)[t // 2] + 0.5, 0), 'right'),
                   L('Grass hollow at the water-surface level', (t // 2 - 2.5, K.WATER_LINE, -1.5),
                     'left'),
                   L('Lantern posts at the two ends', (di['x0'] + 0.5, di['deck'][di['x0']] + 2.5, 0.5),
                     'left')])


if __name__ == '__main__':
    main()
