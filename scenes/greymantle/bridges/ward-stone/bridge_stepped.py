"""Ward stone bridge, stepped deck variant: concept renders.

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_stepped.py

    out/ward_bridge_short_stepped_iso.png    short span, stepped deck, from downstream left
    out/ward_bridge_short_stepped_front.png  short span, stepped deck, front elevation
    out/ward_bridge_long_stepped_iso.png     long span, stepped deck, from downstream left
    out/ward_bridge_long_stepped_front.png   long span, stepped deck, front elevation
    out/ward_bridge_short_stepped_walk.png   short span cutaway (front parapet removed): the slab steps
    out/ward_bridge_long_stepped_walk.png    long span cutaway (front parapet removed): the slab steps

The same bridges as bridge_concept.py built with build(..., deck='stepped'):
the walk climbs in half-block slab steps (a row of stone-brick slabs, andesite
slabs at the kerbs, then a full block, then a slab, ...) from the banks to
STEP_RISE_SHORT / STEP_RISE_LONG over the crown, the crenellated parapet and
cornice step with it one full block at a time, and each arch rises with the deck
(STEP_SPANDREL). All dimensions are the named constants in bridge.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                       # noqa: E402
from bridge_concept import (OUT, ISO_YAW, ISO_PITCH, SC_SHORT, SC_SHORT_FRONT,   # noqa: E402
                            SC_LONG, SC_LONG_FRONT, style, yfmt)
from blockrender import render, iso, ortho, L            # noqa: E402

DECK = 'stepped'
ISO_PITCH_WALK = 40      # ESTIMATE (view only): cutaway views, steeper so the whole walk shows
WALK_CUT = 1             # COUNT: cutaway clip z >= 1: the front parapet row (z=0) and all in front removed
S, W = B.SPRING, B.DECK_W


def _sub(info, w):
    walk = info['walk']
    lo, hi = min(walk.values()), max(walk.values())
    n = len(info['spans'])
    rises = ', '.join(str(r) for r in info['rises'])
    return (f'{len(w.blocks)} blocks with terrain; {info["span"]} clear, {n} arch{"es" if n > 1 else ""} '
            f'(rise {rises}); stepped deck: walking level y={lo} at the banks up to y={hi} '
            f'(+{hi - lo}) in half-block slab steps; water surface y={B.WATER_SURFACE}; all dimensions ESTIMATE')


def _slabs(info, up=True):
    """x of the slab (half-step) columns on the rising (left) or falling (right) side."""
    walk, slab = info['walk'], info['slab']
    xs = [x for x in sorted(walk) if slab[x]]
    mid = sum(info['wing']) / 2
    return [x for x in xs if (x < mid) == up]


def _rises(info, up=True):
    """x of the full-block columns one block above their bank-side neighbour
    (where the parapet and cornice step), on the rising or falling side."""
    walk = info['walk']
    if up:
        return [x for x in sorted(walk) if x - 1 in walk and walk[x] > walk[x - 1]]
    return [x for x in sorted(walk) if x + 1 in walk and walk[x] > walk[x + 1]]


def _crown(info, k):
    (s0, s1), r = info['spans'][k], info['rises'][k]
    return (s0 + s1) / 2 + 0.5, S + r


def short_labels(info, front=False):
    xa, xb = info['wing']
    walk = info['walk']
    s0, s1 = info['spans'][0]
    up, down = _rises(info), _slabs(info, up=False)
    mx, cy = _crown(info, 0)
    top = max(walk.values())
    lab = [
        L(f'Bank end: level with the bank, y={walk[xa]}', (xa + 0.5, walk[xa] + 3.5, 0.5), 'left'),
        L('Parapet steps up one block per full-block rise', (up[1] + 0.5, walk[up[1]] + 0.5, 0), 'left'),
        L('Cornice steps with the deck', (up[0] + 0.5, walk[up[0]] - 0.5, -1), 'left'),
        L(f'Keystone; arch rise {info["rises"][0]} (the arch rises with the deck)', (mx, cy + 0.5, 0), 'right'),
        L(f'Crown level y={top}, +{top - walk[xa]} over the banks', (mx + 1.5, top + 1.5, 0), 'right'),
        L('Arch ring: polished diorite voussoirs', (s1 + 0.5, S + info['profiles'][0][-1] + 0.5, 0), 'right'),
    ]
    if front:
        lab.append(L('Slab ramp down to the bank (behind the parapet)', (down[-1] + 0.5, walk[down[-1]] + 1.5, 0), 'right'))
        lab.append(L(f'Water surface y={B.WATER_SURFACE}', (mx, B.WATER_SURFACE, -2), 'right'))
    else:
        lab.append(L('Bank slopes 1:1 to the water', (xb + 1.5, B.DECK_TOP - 3, -5), 'right'))
    return lab


def long_labels(info, front=False):
    xa, xb = info['wing']
    walk = info['walk']
    (p0, p1), (q0, q1) = info['piers']
    pm, qm = (p0 + p1) / 2 + 0.5, (q0 + q1) / 2 + 0.5
    up, down = _rises(info), _rises(info, up=False)
    ax, ay = _crown(info, 0)
    bx, by = _crown(info, 1)
    top = max(walk.values())
    side = L(f'Side arch, rise {info["rises"][0]}, under deck +{walk[int(ax)] - walk[xa]}', (ax, ay + 0.5, 0), 'left')
    centre = L(f'Centre arch, rise {info["rises"][1]}: the highest crown', (bx, by + 0.5, 0), 'right')
    refuge = L(f'Refuge on a level pier top, y={walk[q0]}', (qm, walk[q0] + 2.5, -1), 'right')
    rings = L(f'Deck +{top - walk[xa]} over the centre arch and both piers, y={top}', (bx + 3.5, top + 1.5, 0), 'right')
    if front:
        return [
            L(f'Bank end level with the bank, y={walk[xa]}', (xa + 0.5, walk[xa] + 3.5, 0.5), 'left'),
            L('Parapet and cornice step one block per full-block rise', (up[0] + 0.5, walk[up[0]] + 0.5, 0), 'left'),
            side,
            L(f'Cutwater nose, cap y={B.CUTWATER_TOP}', (pm, B.CUTWATER_TOP + 0.5, -1.5), 'left'),
            centre, rings, refuge,
            L('Slab ramp down to the right bank', (down[-1] + 0.5, walk[down[-1]] + 1.5, 0), 'right'),
            L(f'Water surface y={B.WATER_SURFACE}', (bx + 2, B.WATER_SURFACE - 1, -2), 'right'),
        ]
    return [
        L(f'Bank end level with the bank, y={walk[xa]}', (xa + 0.5, walk[xa] + 3.5, 0.5), 'left'),
        L('Parapet steps up one block per full-block rise', (up[1] + 0.5, walk[up[1]] + 0.5, 0), 'left'),
        side,
        centre, rings, refuge,
        L('Wingwall and abutment', (xb - 2.5, B.DECK_TOP - 2.5, 0), 'right'),
    ]


def walk_labels(info):
    """Cutaway (front parapet removed): the walk and its slab half-steps."""
    xa, xb = info['wing']
    walk = info['walk']
    sl, sr = _slabs(info), _slabs(info, up=False)
    up = _rises(info)
    top = max(walk.values())
    xt = [x for x in sorted(walk) if walk[x] == top and not info['slab'][x]]
    lab = [
        L(f'Bank end, walk y={walk[xa]}', (xa + 1.5, walk[xa], 2.5), 'left'),
        L('Half-step: a row of stone-brick slabs across the walk', (sl[0] + 0.5, walk[sl[0]] + 0.5, 2.5), 'left'),

        L('Full block: the walk one up, then the next slab', (up[0] + 0.5, walk[up[0]], 2.5), 'left'),
        L('Back parapet steps one block per full-block rise', (up[-1] + 0.5, walk[up[-1]] + 0.5, W - 1), 'left'),
        L(f'Level walk over the crown, y={top}', ((xt[0] + xt[-1]) / 2 + 0.5, top, 2.5), 'right'),
        L('Slab half-steps down to the far bank', (sr[-1] + 0.5, walk[sr[-1]] + 0.5, 2.5), 'right'),
        L('Polished andesite slabs on the kerbs', (sr[0] + 0.5, walk[sr[0]] + 0.5, W - 1.5), 'right'),
    ]
    if info['piers']:
        q0, q1 = info['piers'][1]
        lab.append(L('Back refuge bay over the pier, lantern post', ((q0 + q1) / 2 + 0.5, walk[q0] + 2.5, W), 'right'))
    return lab


def main():
    os.makedirs(OUT, exist_ok=True)
    # --- short span ---------------------------------------------------------
    w, info = B.build((B.SHORT_SPAN,), deck=DECK)
    sub = _sub(info, w)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_short_stepped_iso.png',
           style=style, scale=SC_SHORT,
           title='Ward stone bridge, short span, stepped deck: slab half-steps up to the crown', note=sub,
           labels=short_labels(info))
    render(w, ortho('front'), f'{OUT}/ward_bridge_short_stepped_front.png', style=style, scale=SC_SHORT_FRONT,
           ruler=True, grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-1, None)},
           title='Short span, stepped deck: front elevation (banks and water cut 1 block in front)', note=sub,
           labels=short_labels(info, front=True))
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH_WALK), f'{OUT}/ward_bridge_short_stepped_walk.png',
           style=style, scale=SC_SHORT, clip={'z': (WALK_CUT, None)},
           title='Short span, stepped deck: cutaway with the front parapet removed, showing the slab steps', note=sub,
           labels=walk_labels(info))
    # --- long span ----------------------------------------------------------
    w, info = B.build(B.LONG_ARCHES, deck=DECK)
    sub = _sub(info, w)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_long_stepped_iso.png',
           style=style, scale=SC_LONG,
           title='Ward stone bridge, long span, stepped deck: slab half-steps up to the centre arch', note=sub,
           labels=long_labels(info))
    render(w, ortho('front'), f'{OUT}/ward_bridge_long_stepped_front.png', style=style, scale=SC_LONG_FRONT,
           ruler=True, grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-B.NOSE, None)},
           title='Long span, stepped deck: front elevation (banks and water cut at the cutwater tips)', note=sub,
           labels=long_labels(info, front=True))
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH_WALK), f'{OUT}/ward_bridge_long_stepped_walk.png',
           style=style, scale=SC_LONG, clip={'z': (WALK_CUT, None)},
           title='Long span, stepped deck: cutaway with the front parapet removed, showing the slab steps', note=sub,
           labels=walk_labels(info))


if __name__ == '__main__':
    main()
