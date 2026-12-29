"""Mini gate between wards, in context: ward 1 and a staked ward 2 joined by gate A.

    python -m blockrender scenes/greymantle/mini-gate/mini_gate_context.py

    out/mini_gate_context_iso.png     ward 1 and a staked ward 2 joined by gate A, from the north-east
    out/mini_gate_context_plan.png    the same from above (gate north at the bottom, east on the left)

Ward 1 is built as its ward file has it (wards/v10_ward.json, its ring stamped from
curtain.mason.yaml); gate A is stamped over its east seam tower from mini_gate.mason.yaml
(the tower and the columns round it, mini_gate_kit.A_BOX in the file's frame); ward 2 is
the kit's staked proposal east of it (mini_gate_kit.ward2), its curtain and towers stamped
from mini_gate_ward2_curtain.mason.yaml, its pads and lanes the ward's. The ward frame is drawn
world-true with castlekit.handed (east on the left from the gate). The gates' own
pictures and 3D files come from their Mason files' sidecars.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import mini_gate_kit as K                                # noqa: E402  (sets the paths)
from blockrender import render, iso, ortho, Style        # noqa: E402
from blockrender.mason.stamp import stamped              # noqa: E402
from castlekit import handed as H                        # noqa: E402

OUT = 'out'
GATE_A = os.path.join(HERE, 'mini_gate.mason.yaml')
A_BOX = {'x': (11, 16), 'z': (5, 12)}   # COUNT: gate A's tower and a block round it, in its file's frame (its 3D files' box)
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CONTEXT_SCALE = 12          # ESTIMATE (view only): px per block, context iso
PLAN_SCALE = 14             # ESTIMATE (view only): px per block, context plan


def st():
    return Style(label_size=LABEL_SIZE, label_gap=12)


def stamp_gate_a(w, wd):
    """Gate A over the east seam tower: the columns of A_BOX cleared from the pad row
    (y g - 1) up and filled with mini_gate.mason.yaml's blocks there."""
    pl = K.file_to_ward(wd, K.TOWER_SEAM)
    gate, _ = stamped(GATE_A, ground=True)
    (x0, x1), (z0, z1) = A_BOX['x'], A_BOX['z']
    part = type(gate)()
    part.blocks = {q: b for q, b in gate.blocks.items() if x0 <= q[0] <= x1 and z0 <= q[2] <= z1 and q[1] >= -1}
    placed = pl.apply(part)
    cols = {(q[0], q[2]) for q in placed.blocks}
    for q in [q for q in w.blocks if (q[0], q[2]) in cols and q[1] >= wd.g - 1]:
        del w.blocks[q]
    w.blocks.update(placed.blocks)


def _top(own, key):
    pts = own[key]
    xs = [q[0] for q in pts]
    zs = [q[2] for q in pts]
    return ((min(xs) + max(xs) + 1) / 2, max(q[1] for q in pts) + 1, (min(zs) + max(zs) + 1) / 2)


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = K.ward()
    w, own, infos, _ = wd.build(pads=True, curtain=True)
    wd.style.weather(w)
    stamp_gate_a(w, wd)
    w2 = K.ward2(wd)
    ww, own2, _, _ = w2.build(pads=True, curtain=True)
    K.merge(w, ww)
    g, pt, walk = wd.g, K.side_pt(wd), wd.ring_p().wall_walk
    u0, u1, d0, d1 = K.tower_box(wd)
    pu = u0 + 2                                         # the passage's middle (between its 2 columns)
    gx0, gx1, gz0, gz1 = w2.grid_box
    labs = [
        H.L('Mini gate A: the east seam tower with a passage through it', pt(pu, 13, d0 + 1), 'left'),
        H.L('Ward 2 (staked proposal): 2 x 4 plots east of ward 1, pads and lanes',
            (gx0 + 8, g, gz0 + 40), 'left'),
        H.L('Ward 2 lane carries on from ward 1\'s lane through the gate', pt(pu, 0, d0 - 4), 'left'),
        H.L('Ward 1\'s NE corner tower: now where three walls meet', _top(own, 'corner_fr'), 'right'),
        H.L('Ward 2\'s new NE corner tower', _top(own2, 'corner_fr'), 'left'),
        H.L('Ward 2\'s seam tower (east side 68 long > 48)', _top(own2, 'seam_right'), 'left'),
        H.L('Ward 1\'s east curtain stays: now an inner wall, walk and towers kept', pt(26, walk + 1, 1), 'right'),
        H.L('Gatehouse (ward 1)', infos['gatehouse']['at'], 'right'),
        H.L('B or B2 could also go here (seam 1), or on seam 3', pt(K.seam_u(wd, K.GATE_SEAM), walk, 0), 'right'),
    ]
    tw = H.world(w)
    rose = H.rose(wd.rose())
    note = (f'{wd.summary()}; ward 2 = {K.WARD2_PLOTS[0]} x {K.WARD2_PLOTS[1]} plots (proposal); '
            f'cellars and vaults under the plots not shown')
    render(tw, iso('front-left'), f'{OUT}/mini_gate_context_iso.png', labels=labs,
           clip={'y': (g - 2, None)}, title='Ward 1 and a staked ward 2 joined by mini gate A (from the north-east)',
           note=note, scale=CONTEXT_SCALE, style=st(), compass=rose)
    plan = [
        H.L('Mini gate A (seam tower)', pt(pu, 0, (d0 + d1 + 1) / 2), 'left'),
        H.L('Ward 1 lane -> gate -> ward 2 lane', pt(pu, 0, d1 + 4), 'right'),
        H.L('Ward 2 lane', pt(pu, 0, d0 - 4), 'left'),
        H.L('Ward 2 (staked): 2 x 4 plots', (gx0 + 8, g, gz0 + 24), 'left'),
        H.L('Ward 1: 4 x 4 plots', (wd.grid_box[0] + 40, g, wd.grid_box[2] + 20), 'right'),
        H.L('Seam 1: place for B or B2', pt(K.seam_u(wd, K.GATE_SEAM), 1, 1.5), 'left'),
        H.L('Seam 3: place for B or B2', pt(K.seam_u(wd, 3), 1, 1.5), 'left'),
    ]
    render(tw, ortho('top'), f'{OUT}/mini_gate_context_plan.png', labels=plan,
           clip={'y': (g - 2, None)},
           title='Ward 1 and ward 2 from above (north / gate at the bottom, east on the left)',
           note=note, scale=PLAN_SCALE, style=st(), compass=rose)


if __name__ == '__main__':
    main()
