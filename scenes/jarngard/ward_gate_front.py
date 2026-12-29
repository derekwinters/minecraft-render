"""The settled ward's front (gate) row from the layered tooling (wards/v10_ward.json):
the stable in its 1 x 2 row west of the gate court (range in the north-west corner, paddock
gate on the gate court side), the gate court with its fountain, the
stonemason (over its golem vault) in the east gate corner and the lava house behind it, with the pads,
lanes, curtain, towers and the gatehouse. The other plots are left as bare pads so nothing hides
the front row.

    python -m blockrender scenes/jarngard/ward_gate_front.py

    out/ward_gate_front_iso.png    from inside the ward (south-east), looking at the gate
    out/ward_gate_front_plan.png   top view of the front two plot rows

Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.join(os.path.dirname(HERE), 'greymantle')   # the greymantle style: kits and data
sys.path.insert(0, GREY)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, Style      # noqa: E402
from blockrender.mason import compile_file             # noqa: E402
from castlekit import Ward                             # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored
import ward_plan_top as WP                             # noqa: E402  the court's basin

OUT = 'out'
WARD = 'v10_ward'
SHOW = ['stable', 'stonemason', 'lava_house', 'court']        # plot buildings drawn (the rest: bare pads)
ISO_HIDE = ['lava_house']    # left out of the view from inside the ward: it stands in front of the stonemason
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
    wi = wd.build(ids=ring + [b for b in SHOW if b not in ISO_HIDE], pads=True, curtain=True)[0]
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = H.rose(wd.rose())        # both views are drawn world-true: see castlekit/handed.py
    g = wd.g
    zcut = wd.origin[1] + ROWS * wd.plot - 1                # last row shown (design z)
    sm = compile_file(os.path.join(GREY, wd.placements['stonemason']['mason']))   # the stonemason's Mason file
    M = dict(box=(sm.box.x0, sm.box.x1, sm.box.z0, sm.box.z1), ridge=max(y for _, y, _ in sm.world.blocks) + 1)
    sp = infos['stable']['point']           # the stable's Mason file (blocks: frame, from the range's corner) -> ward
    mp = lambda x, y, z: wd.module_point('stonemason', x, y, z)  # noqa: E731
    plots = lambda b: ' + '.join(str(tuple(q)) for q in wd.placements[b]['plots'])   # noqa: E731
    fb = WP.court_fountain()                                    # court frame (gate_court.mason.yaml)
    fpt = wd.module_point('court', (fb[0] + fb[1] + 1) / 2, 1.0, (fb[2] + fb[3] + 1) / 2)
    lh = infos['lava_house']['at']
    gx0, gx1, gz0, gz1 = wd.module_box('court')
    mb = M['box']                                               # workshop walls, own frame
    tower = infos['corner_fr']['footprint']
    note = (f'{wd.summary()}. Stable on plots {plots("stable")} (turn '
            f'{wd.placements["stable"].get("turn", 0)}{" + mirror" if wd.placements["stable"].get("mirror") else ""}), stonemason on {plots("stonemason")} (as drawn, not turned), '
            f'fountain in the gate court, lava house on {plots("lava_house")}; the other plots are shown '
            f'as bare pads.')
    labels_iso = [
        L(f'Stable range in the NW corner (plots {plots("stable")}), stall fronts facing east',
          sp(6.5, 1.0, 0.0), 'left'),                       # the stall gates, x 3..10 on z 0
        L('Hay door in the south gable', sp(0.0, 4.5, 2.5), 'left'),
        L('Paddock gate onto the lane to the gate court', sp(8.0, 0.5, -20.5), 'left'),
        L('Paddock trough against the front curtain', sp(11.5, 0.8, -8.0), 'right'),
        L('Gatehouse', (wd.module_box('court')[0] + 8.0, g + 12.0, wd.ring[2] + 2.0), 'right'),
        L(f'Gate court (plot {plots("court")})', ((gx0 + gx1) / 2 + 0.5, g, gz1 - 3.5), 'right'),
        L(f'Stonemason over the golem vault (plot {plots("stonemason")})',
          mp((mb[0] + mb[1] + 1) / 2, M['ridge'] - 1.0, mb[3] + 1.0), 'right'),
        L('Stonemason back wall onto the lane to the lava house', mp(mb[0] + 3.5, 2.5, mb[3] + 1.0), 'right'),
        L('Fountain basin in the gate court, east of the route', fpt, 'right'),
    ]
    render(H.world(wi), iso('back-left', yaw=YAW), f'{OUT}/ward_gate_front_iso.png',
           clip={'z': (None, zcut)}, labels=labels_iso,
           title='Ward 1, front row: stable, gate court with the fountain, stonemason (from inside the ward)',
           note=note.replace('the other plots', 'the lava house (in front of the stonemason from here) and the other plots'), scale=ISO_SCALE, style=st, compass=rose)
    # plan in the plan orientation used for these plans (as ward_plan_top.py): north (gate) at the bottom, east on
    # the left: the world-true top view with the front (-z) at the bottom.
    labels_plan = [
        L('Stable range: tack bay + 3 stalls, loft over', sp(8.0, 4.0, 2.5), 'right'),
        L('Paddock (grazed ground, trough, hay rack, oaks)', sp(5.0, 0.0, -12.0), 'right'),
        L('Paddock gate onto the lane to the gate court', sp(8.0, 0.5, -20.5), 'right'),
        L('Strip kept clear by the NW corner tower', sp(6.0, 0.0, 7.0), 'right'),
        L(f'Stonemason (plot {plots("stonemason")}), golem vault under the whole plot',
          mp((mb[0] + mb[1] + 1) / 2, M['ridge'], (mb[2] + mb[3] + 1) / 2), 'left'),
        L('Stonemason door (north wall) faces the front curtain', mp((mb[0] + mb[1] + 1) / 2, 1.0, mb[2]), 'left'),
        L('Workshop corner meets the NE corner tower', (tower[0] + 1.0, g + 8.0, tower[3] + 0.5), 'left'),
        L('Fountain basin (gate court)', fpt, 'left'),
        L('Lava house', lh, 'left'),
        L('Gate court', ((gx0 + gx1) / 2 + 0.5, g, gz1 - 3.5), 'left'),
    ]
    render(H.world(w), ortho('top'), f'{OUT}/ward_gate_front_plan.png',
           clip={'z': (None, zcut + 2)}, labels=labels_plan,
           title='Ward 1, front two plot rows: top view (north / gate at the bottom, east on the left)',
           note=note, scale=PLAN_SCALE, style=st, compass=rose)


if __name__ == '__main__':
    main()
