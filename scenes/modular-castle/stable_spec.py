"""The stable (buildings/stable.json, form stable_paddock) as the settled ward places it
(wards/v10_ward.json: plots (0, 0) + (1, 0), a 1 x 2 row along the front curtain, the
module turned a quarter turn from its own 1 x 2 column frame): renders from the layered
tooling.

    python -m blockrender scenes/modular-castle/stable_spec.py

    out/stable_iso_lane.png     from the south-west, over the lane: paddock gate, stall fronts
    out/stable_iso_court.png    from the south-east: the range's back wall and hay-door gable
    out/stable_plan.png         plan with the roof and loft off: tack bay, stalls, paddock
    out/stable_context.png      the row in the ward with the curtain, the NW corner tower and
                                the gatehouse

Every number comes from the data files; the constants here only say what to show. Own-frame
points (the form's) go through Ward.module_point, so the placement's turn is followed.
The 3D files: python scenes/modular-castle/module_export.py stable
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.export import Placement                      # noqa: E402
from castlekit import Ward                                    # noqa: E402

OUT = 'out'
WARD = 'v10_ward'
BID = 'stable'
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 40              # ESTIMATE (view only): px per block, isometric views
PLAN_SCALE = 44             # ESTIMATE (view only): px per block, plan
CONTEXT_SCALE = 24          # ESTIMATE (view only): px per block, context view
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
YAW = 35                    # ESTIMATE (view only): turn toward the front face


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos if p in w.blocks}
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    ring = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
    w, own, infos, _ = wd.build(ids=ring + [BID], pads=True, curtain=True)
    info = infos[BID]
    f = info['local']
    g = wd.g
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    P = lambda x, y, z: wd.module_point(BID, x, y, z)       # noqa: E731  own frame -> ward
    acc = {t: pt for t, pt, _ in info['accents']}
    x0, x1, z0, z1 = wd.module_box(BID)
    pad = {p for p in own.get('pads', ()) if p[1] == g - 1 and x0 <= p[0] <= x1 and z0 <= p[2] <= z1}
    ringp = set().union(*(own.get(k, set()) for k in ['curtain'] + ring))
    ring_cols = {(x, z) for x, _, z in ringp}
    mine = set(own[BID]) | {p for p in pad if (p[0], p[2]) not in ring_cols}
    alone = sub(w, mine)
    plots = ' + '.join(str(tuple(q)) for q in wd.placements[BID]['plots'])
    turn = wd.placements[BID].get('turn', 0)
    note = (f'{wd.summary()}; plots {plots} (turn {turn}: a quarter turn anticlockwise from the '
            f'module\'s own column frame); {len(mine)} blocks with the pad layer')
    title = 'Stable range (3 stalls) + open paddock'
    bx0, bx1, bz0, bz1 = f['box']
    stalls = f['stalls']
    rx0, rx1, rz = wd.building(BID).m['paddock']['rack']
    tr = wd.building(BID).m['paddock']['trough']
    loft = f['loft']
    # ---- from the lane (south-west): paddock, its gate, the open stall fronts
    render(alone, iso('back-left', yaw=YAW), f'{OUT}/stable_iso_lane.png',
           labels=[L('Paddock gate onto the south lane', acc['Paddock gate onto the lane'], 'left'),
                   L('Open timber front, a gate pair per stall', acc['Open timber front, a gate pair per stall'], 'right'),
                   L('Hay loft over the stalls', acc['Hay loft over the stalls'], 'right'),
                   L('Low slate gable', acc['Low slate gable'], 'right'),
                   L('Covered hay rack on the paddock fence', P(rx0 + 1.5, 1.0, rz + 0.5), 'left'),
                   L('Cauldron trough on the curtain side (north)', P(tr[1][0] + 0.5, 0.8, tr[1][1] + 0.5), 'left')],
           title=f'{title}: from the lane (south-west)', note=note, scale=ISO_SCALE, style=st,
           compass=rose)
    # ---- from the south-east: back wall on the lane to the gate court, hay door gable
    render(alone, iso('back-right', yaw=YAW), f'{OUT}/stable_iso_court.png',
           labels=[L('Hay door in the south gable', acc['Hay door in the gable'], 'right'),
                   L('Back wall on the lane to the gate court (east)', P(bx0 + 6.0, 2.5, bz1 + 1.0), 'left'),
                   L('Low slate gable', acc['Low slate gable'], 'left'),
                   L('Paddock gate onto the south lane', acc['Paddock gate onto the lane'], 'right')],
           title=f'{title}: from the south-east (gate court side)', note=note, scale=ISO_SCALE,
           style=st, compass=rose)
    # ---- plan, roof and loft off; in Derek's orientation (as ward_plan_top.py): north at
    #      the bottom, east on the left, so the ward is mirrored in x for this view only
    m = lambda q: (-q[0], q[1], q[2])                                    # noqa: E731
    flip = {'+x': '-x', '-x': '+x'}
    render(Placement(mirror_x=True).apply(alone), ortho('top'), f'{OUT}/stable_plan.png',
           clip={'y': (None, g + loft - 1)},
           labels=[L('Tack bay: door, ladder, armour stand, chest', m(P(f['ladder'][0] + 0.5, 1.0, bz0 + 2.5)), 'left'),
                   L('Stall 1', m(P(stalls[0][0] + 1.0, 0.5, bz0 + 2.5)), 'left'),
                   L('Stall 2', m(P(stalls[1][0] + 1.0, 0.5, bz0 + 2.5)), 'left'),
                   L('Stall 3', m(P(stalls[2][0] + 1.0, 0.5, bz0 + 2.5)), 'left'),
                   L('Paddock gate (south lane)', m(acc['Paddock gate onto the lane']), 'right'),
                   L('Cauldron trough (curtain side)', m(P(tr[1][0] + 0.5, 0.8, tr[1][1] + 0.5)), 'right'),
                   L('Hay rack', m(P(rx0 + 1.5, 1.0, rz + 0.5)), 'right')],
           title=f'{title}: plan (roof and loft off; north at the bottom, east on the left)', note=note,
           scale=PLAN_SCALE, style=st, compass={flip.get(k, k): v for k, v in rose.items()})
    # ---- context: the row with the curtain and the towers near it
    r = CONTEXT_REACH
    ctx = {p for p in ringp if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r}
    render(sub(w, mine | ctx), iso('back-left', yaw=YAW), f'{OUT}/stable_context.png',
           labels=[L(f'Stable (plots {plots})', acc['Hay loft over the stalls'], 'left'),
                   L('Front (north) curtain', ((x0 + x1) / 2, g + 4.5, wd.ring[2] + 3.0), 'left'),
                   L('West curtain', (wd.ring[0] + 3.0, g + 4.5, z1 - 2.5), 'right'),
                   L('NW corner tower', (wd.ring[0] + 3.0, g + 10.0, wd.ring[2] + 3.0), 'right'),
                   L('Gatehouse tower', (x1 + 4.0, g + 8.0, wd.ring[2] + 2.0), 'left')],
           title=f'{title}: in its row along the front curtain', note=note, scale=CONTEXT_SCALE,
           style=st, compass=rose)


if __name__ == '__main__':
    main()
