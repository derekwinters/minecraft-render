"""The settled ward's front (gate) row from the layered tooling (wards/v10_ward.json):
the stable turned into its 1 x 2 row west of the gate court, the armory (mirrored)
in the east gate corner and the fountain behind it, with the pads, lanes, curtain,
towers and the gatehouse. The other plots are left as bare pads so nothing hides
the front row.

    python -m blockrender scenes/modular-castle/ward_gate_front.py

    out/ward_gate_front_iso.png    from inside the ward (south-east), looking at the gate
    out/ward_gate_front_plan.png   top view of the front two plot rows

Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from blockrender.export import Placement               # noqa: E402
from castlekit import Ward                             # noqa: E402

OUT = 'out'
WARD = 'v10_ward'
SHOW = ['stable', 'armory', 'fountain', 'court']        # plot buildings drawn (the rest: bare pads)
ROWS = 2                    # plot rows shown, from the front (gate) curtain
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
ISO_SCALE = 20              # ESTIMATE (view only): px per block, isometric view
PLAN_SCALE = 22             # ESTIMATE (view only): px per block, plan
YAW = 30                    # ESTIMATE (view only): turn toward the front face


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    ring = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
    w, own, infos, _ = wd.build(ids=ring + SHOW, pads=True, curtain=True)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = wd.rose()
    g = wd.g
    zcut = wd.origin[1] + ROWS * wd.plot - 1                # last row shown (design z)
    acc = {(b, t): pt for b in ('stable', 'armory') for t, pt, _ in infos[b]['accents']}
    S, A = infos['stable']['local'], infos['armory']['local']
    sp = lambda x, y, z: wd.module_point('stable', x, y, z)     # noqa: E731  own frame -> ward
    ap = lambda x, y, z: wd.module_point('armory', x, y, z)     # noqa: E731
    plots = lambda b: ' + '.join(str(tuple(q)) for q in wd.placements[b]['plots'])   # noqa: E731
    fx0, fx1, fz0, fz1 = wd.usable_box('fountain')
    gx0, gx1, gz0, gz1 = wd.module_box('court')
    ix0 = A['interior'][0]
    note = (f'{wd.summary()}. Stable on plots {plots("stable")} (turn '
            f'{wd.placements["stable"].get("turn", 0)}), armory on {plots("armory")} (mirrored), '
            f'fountain on {plots("fountain")}; the other plots are shown as bare pads.')
    sx0 = S['box'][0]
    labels_iso = [
        L(f'Stable range (plots {plots("stable")}), stall fronts facing west',
          acc['stable', 'Open timber front, a gate pair per stall'], 'right'),
        L('Hay door in the south gable', acc['stable', 'Hay door in the gable'], 'right'),
        L('Paddock gate onto the south lane', acc['stable', 'Paddock gate onto the lane'], 'right'),
        L('Paddock trough against the front curtain', sp(13.5, 0.8, 15.5), 'right'),
        L('Gatehouse', (wd.module_box('court')[0] + 8.0, g + 12.0, wd.ring[2] + 2.0), 'left'),
        L(f'Gate court (plot {plots("court")})', ((gx0 + gx1) / 2 + 0.5, g, gz1 - 3.5), 'left'),
        L('Armory chimney on the north (curtain) wall', acc['armory', 'Chimney stack'], 'left'),
        L('Armory furnace wall on the east curtain', ap(ix0 + 0.5, 1.5, 7.5), 'left'),
        L('Armory door and yard onto the lane', acc['armory', 'Double door onto the yard'], 'left'),
        L(f'Fountain (plot {plots("fountain")})', ((fx0 + fx1) / 2 + 0.5, g + 1.0, (fz0 + fz1) / 2 + 0.5),
          'left'),
    ]
    render(w, iso('back-right', yaw=YAW), f'{OUT}/ward_gate_front_iso.png',
           clip={'z': (None, zcut)}, labels=labels_iso,
           title='Ward 1, front row: stable, gate court, armory and fountain (from inside the ward)',
           note=note, scale=ISO_SCALE, style=st, compass=rose)
    # plan in Derek's orientation (as ward_plan_top.py): north (gate) at the bottom, east on
    # the left. The library's top view draws +x to the right with -z at the bottom, so the
    # ward is mirrored in x for this view only (x -> -x - 1; label points x -> -x).
    m = lambda q: (-q[0], q[1], q[2])                           # noqa: E731
    labels_plan = [
        L('Stable range: tack bay + 3 stalls, loft over', m(sp(sx0 + 10.0, 4.0, S['box'][2] + 2.5)), 'right'),
        L('Paddock (grazed ground, trough, hay rack, oaks)', m(sp(5.0, 0.0, 12.0)), 'right'),
        L('Paddock gate onto the south lane', m(acc['stable', 'Paddock gate onto the lane']), 'right'),
        L('Strip kept clear by the NW corner tower', m(sp(9.0, 0.0, 2.5)), 'right'),
        L('Armory chimney (north wall, curtain side)', m(acc['armory', 'Chimney stack']), 'left'),
        L('Armory furnace wall on the east curtain', m(ap(ix0 + 0.5, 1.0, 7.5)), 'left'),
        L('Armory door + yard onto the lane', m(acc['armory', 'Double door onto the yard']), 'left'),
        L('Fountain', m(((fx0 + fx1) / 2 + 0.5, g + 1.0, (fz0 + fz1) / 2 + 0.5)), 'left'),
        L('Gate court', m(((gx0 + gx1) / 2 + 0.5, g, gz1 - 3.5)), 'left'),
    ]
    flip = {'+x': '-x', '-x': '+x'}
    render(Placement(mirror_x=True).apply(w), ortho('top'), f'{OUT}/ward_gate_front_plan.png',
           clip={'z': (None, zcut + 2)}, labels=labels_plan,
           title='Ward 1, front two plot rows: top view (north / gate at the bottom, east on the left)',
           note=note, scale=PLAN_SCALE, style=st, compass={flip.get(k, k): v for k, v in rose.items()})


if __name__ == '__main__':
    main()
