"""Ward stone bridge: concept renders (short span and long span).

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_concept.py

    out/ward_bridge_site.png         both spans side by side (site render)
    out/ward_bridge_short_iso.png    short span over water, from downstream left
    out/ward_bridge_short_front.png  short span, front elevation (in-game Y ruler)
    out/ward_bridge_short_land.png   the same short span over a dry gully with a road
    out/ward_bridge_long_iso.png     long span over water, from downstream left
    out/ward_bridge_long_front.png   long span, front elevation (in-game Y ruler)
    out/ward_bridge_long_plan.png    long span, top plan

All dimensions are the named constants in bridge.py (COUNT / ESTIMATE tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                       # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 26          # ESTIMATE (view only): label font px
ISO_YAW = 22             # ESTIMATE (view only): turn the iso toward the front face
ISO_PITCH = 26           # ESTIMATE (view only): a little flatter than isometric to see under the arches
SC_SHORT, SC_SHORT_FRONT = 44, 48   # ESTIMATE (view only): px per block, short span views
SC_LONG, SC_LONG_FRONT, SC_PLAN = 30, 34, 30   # ESTIMATE (view only): px per block, long span views
SC_SITE = 22             # ESTIMATE (view only): px per block, both spans
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

D, S, W = B.DECK_TOP, B.SPRING, B.DECK_W
yfmt = lambda y: f'y{y}'                                 # design y == in-game y   # noqa: E731


def _sub(info, w):
    n = len(info['spans'])
    piers = f'{len(info["piers"])} piers {B.PIER_T} thick' if info['piers'] else 'no piers'
    return (f'{len(w.blocks)} blocks with terrain; {info["span"]} clear between abutments, '
            f'{n} arch{"es" if n > 1 else ""}, {piers}; deck {W} wide (walk {B.WALK_W}), '
            f'walking level y={D}, water surface y={B.WATER_SURFACE}; all dimensions ESTIMATE')


def short_labels(info, front=False):
    xa, xb = info['wing']
    s0, s1 = info['spans'][0]
    mid = (s0 + s1) / 2 + 0.5
    lab = [
        L('Bank-end gatepost: cobble, brick, diorite, lantern', (xa + 0.5, D + 3.5, 0.5), 'left'),
        L('Crenellated parapet, diorite slab coping (curtain wall)', (xa + 4.5, D + 1.5, 0), 'left'),
        L('Wingwall on the abutment, holds the approach', (-1.5, D - 2.5, 0), 'left'),
        L('Arch ring: polished diorite voussoirs', (s1 + 0.5, S + 2.5, 0), 'right'),
        L('Springer (deepslate brick stair)', (s0 + 0.5, S + 1.2, 0), 'left'),
        L('Keystone (chiseled stone bricks)', (mid, S + B.ARCH_RISE + 0.5, 0), 'right'),
        L('Cornice: upside-down brick stairs', (s1 + 3.5, D - 0.5, -1), 'right'),
        L(f'Segmental arch, {info["span"]} clear, rise {B.ARCH_RISE}', (s1 - 1.5, S + 2, 0.5), 'right'),
    ]
    if not front:
        lab.append(L(f'Bank slopes 1:1 to the water', (xb + 1.5, D - 3, -5), 'right'))
    else:
        lab.append(L(f'Water surface y={B.WATER_SURFACE}', (mid, B.WATER_SURFACE, -2), 'right'))
    return lab


def long_labels(info, front=False):
    xa, xb = info['wing']
    (a0, a1), (b0, b1), (c0, c1) = info['spans']
    (p0, p1), (q0, q1) = info['piers']
    pm = (p0 + p1) / 2 + 0.5
    qm = (q0 + q1) / 2 + 0.5
    side_arch = L(f'Side arch, {a1 - a0 + 1} clear', ((a0 + a1) / 2 + 0.5, S + B.ARCH_RISE + 0.5, 0), 'left')
    centre = L(f'Centre arch, {b1 - b0 + 1} clear, same crown',
               ((b0 + b1) / 2 + 0.5, S + B.ARCH_RISE + 0.5, 0), 'right')
    nose = L(f'Cutwater nose, deepslate brick cap y={B.CUTWATER_TOP}', (pm, B.CUTWATER_TOP + 0.5, -1.5), 'left')
    pier = L(f'Pier, {B.PIER_T} thick, pilaster up to the refuge', (p0 + 0.5, S + 0.5, -1), 'left')
    ring = L('Arch ring diorite, springers deepslate brick', (c1 + 1.5, S + 1.5, 0), 'right')
    if front:
        return [
            L('Bank-end gatepost with lantern', (xa + 0.5, D + 3.5, 0.5), 'left'),
            L('Crenellated parapet, diorite coping', (xa + 6.5, D + 1.5, 0), 'left'),
            side_arch,
            L('Wingwall and abutment', (xa + 2.5, D - 2.5, 0), 'left'),
            nose, pier,
            L('Refuge over the pier: parapet steps out, lantern post', (qm, D + 2.5, -1), 'right'),
            centre, ring,
            L(f'Water surface y={B.WATER_SURFACE}, bed y={B.SEABED}',
              (c0 + 4, B.WATER_SURFACE - 1, -2), 'right'),
        ]
    return [
        L('Refuge over the pier: parapet steps out, lantern post', (pm, D + 2.5, -0.5), 'left'),
        L('Bank-end gatepost with lantern', (xa + 0.5, D + 3.5, 0.5), 'left'),
        L('Crenellated parapet, diorite coping', (xa + 6.5, D + 1.5, 0), 'left'),
        side_arch, nose, pier,
        L('Wingwall and abutment', (xb - 2.5, D - 2.5, 0), 'right'),
        L('Corbels under the refuge', (qm + 1, D - 1.5, -2), 'right'),
        centre, ring,
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    # --- short span over water -------------------------------------------
    w, info = B.build((B.SHORT_SPAN,))
    sub = _sub(info, w)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_short_iso.png', style=style, scale=SC_SHORT,
           title='Ward stone bridge, short span: one arch on shore abutments', note=sub,
           labels=short_labels(info))
    render(w, ortho('front'), f'{OUT}/ward_bridge_short_front.png', style=style, scale=SC_SHORT_FRONT, ruler=True,
           grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-1, None)},
           title='Short span: front elevation (banks and water cut 1 block in front)', note=sub,
           labels=short_labels(info, front=True))
    # --- the same short span over a dry gully --------------------------------
    w, info = B.build((B.SHORT_SPAN,), dry=True)
    s0, s1 = info['spans'][0]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_short_land.png', style=style, scale=SC_SHORT,
           title='Short span over land: the same bridge across a dry gully', note=_sub(info, w),
           labels=[
               L('Same arch, abutments and parapet as over water', (s0 + 1, S + 3.2, 0), 'left'),
               L('Bank-end gatepost with lantern', (info['wing'][0] + 0.5, D + 3.5, 0.5), 'left'),
               L(f'Road under the arch, {B.ROAD_W} wide', ((s0 + s1) / 2 + 0.5, B.GULLY_FLOOR + 1, -5), 'right'),
               L(f'Gully floor at the old water level, y={B.GULLY_FLOOR + 1}', (s1 + 0.5, B.GULLY_FLOOR + 1, -8), 'right'),
           ])
    # --- long span over water ---------------------------------------------
    w, info = B.build(B.LONG_ARCHES)
    sub = _sub(info, w)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_long_iso.png', style=style, scale=SC_LONG,
           title='Ward stone bridge, long span: three arches on two river piers', note=sub,
           labels=long_labels(info))
    render(w, ortho('front'), f'{OUT}/ward_bridge_long_front.png', style=style, scale=SC_LONG_FRONT, ruler=True,
           grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-B.NOSE, None)},
           title='Long span: front elevation (banks and water cut at the cutwater tips)', note=sub,
           labels=long_labels(info, front=True))
    xa, xb = info['wing']
    (p0, p1), (q0, q1) = info['piers']
    pm, qm = (p0 + p1) / 2 + 0.5, (q0 + q1) / 2 + 0.5
    render(w, ortho('top'), f'{OUT}/ward_bridge_long_plan.png', style=style, scale=SC_PLAN, ruler=True, grid=True,
           ruler_vfmt=lambda z: f'z{z}', clip={'z': (-6, W + 5)},
           title='Long span: plan from above', note=sub,
           labels=[
               L('Bank-end gateposts', (xa + 0.5, D + 4, 0.5), 'left'),
               L(f'Walk {B.WALK_W} wide: stone-brick paving, andesite kerbs', (xa + 3.5, D, 2.5), 'left'),
               L('Crenellated parapet, both faces', (xa + 8.5, D + 2, W - 0.5), 'left'),
               L('Downstream cutwater nose (tip z=-2)', (pm, B.CUTWATER_TOP + 1, -1.5), 'left'),
               L('Refuge bay with lantern post', (qm, D + 3, -0.5), 'right'),
               L('Upstream cutwater nose', (qm, B.CUTWATER_TOP + 1, W + 1.5), 'right'),
               L('Bank slope 1:1 beside the wingwall', (xb - 1.5, D - 2, W + 3), 'right'),
               L('River', ((info['spans'][2][0] + info['spans'][2][1]) / 2, B.WATER_SURFACE, -5), 'right'),
           ])
    # --- site: both spans side by side --------------------------------------
    sw = World()
    _, si = B.build((B.SHORT_SPAN,), world=sw)
    off = si['box'][1] + 1 + B.APPROACH + B.BANK_EXTRA     # long span's banks start where the short's end
    _, li = B.build(B.LONG_ARCHES, origin=(off, 0, 0), world=sw)
    sx = (si['spans'][0][0] + si['spans'][0][1]) / 2 + 0.5
    lx = off + (li['spans'][1][0] + li['spans'][1][1]) / 2 + 0.5
    render(sw, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_site.png', style=style, scale=SC_SITE,
           title='Ward stone bridges: short span (shore abutments) and long span (river piers)',
           note=(f'Same deck, parapet, lanterns and arch language; short {si["span"]} clear, '
                 f'long {li["span"]} clear; ward stone (greymantle) style; all dimensions ESTIMATE'),
           labels=[
               L(f'Short span: one arch, {si["span"]} clear, no piers', (sx, S + B.ARCH_RISE + 0.5, 0), 'left'),
               L('Stream', (sx, B.WATER_SURFACE, -6), 'left'),
               L(f'Long span: {len(li["spans"])} arches, {li["span"]} clear', (lx, S + B.ARCH_RISE + 0.5, 0), 'right'),
               L('Piers with cutwaters and lantern refuges', (off + li['piers'][1][0] + 1.5, D + 2.5, -0.5), 'right'),
               L('River', (lx + 6, B.WATER_SURFACE, -6), 'right'),
           ])


if __name__ == '__main__':
    main()
