"""The mini gates as 3D files in ward 1's world coordinates, with a change list for each.

    python scenes/greymantle/mini-gate/mini_gate_export.py [OUT_DIR]

Writes to OUT_DIR (default out/mini_gate_3d/), for each form F in a, b, b2:

    mini_gate_F.litematic / .nbt / .obj (+ .mtl) / _viewer.html / _placement.txt
        the gate as it stands after the work: A the whole converted seam tower; B the gate
        tower; B2 the curtain columns the passage goes through. World coordinates from the
        ward file (wards/v10_ward.json: plot (2, 0) on chunk 167, -14, walking level Y 93).
    mini_gate_F_changes.txt
        the work on the wall as built, block by block: every block to take out and every
        block to place (new or replacing another), with world X, Y, Z.

A is the east seam tower (world X 2702..2707, Z -194..-191 in ward 1's mapping); B and B2
are shown on the east curtain's seam 1 (between the stonemason and lava house plots); they fit
seam 3 the same way, 32 blocks further south.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import copy                                         # noqa: E402
import mini_gate_kit as K                           # noqa: E402
from blockrender import World                       # noqa: E402
from blockrender.export import export               # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
TITLES = {'a': 'Mini gate A: the east seam tower converted',
          'b': 'Mini gate B: gate tower in the curtain',
          'b2': 'Mini gate B2: wall gate'}


def region(w, wd, box, pad=1):
    """The blocks of w on the side-frame box (u0, u1, d0, d1) grown by `pad`, from the pad
    row (y g - 1) up."""
    u0, u1, d0, d1 = box
    cols = {K.ward_xz(wd, u, d) for u in range(u0 - pad, u1 + pad + 1)
            for d in range(d0 - pad, d1 + pad + 1)}
    out = World()
    out.blocks = {q: b for q, b in w.blocks.items() if (q[0], q[2]) in cols and q[1] >= wd.g - 1}
    return out


def builds(wd):
    """{form: (before world, after world, info)} on the stretch each form stands on."""
    out = {}
    w, _, _ = K.stretch(wd, K.TOWER_SEAM)
    before = copy.deepcopy(w)
    info = K.convert_seam_tower(w, wd)
    wd.style.weather(w)
    out['a'] = (before, w, info)
    before, _, _ = K.stretch(wd, K.GATE_SEAM, ids=())
    w, _, _ = K.stretch(wd, K.GATE_SEAM, ids=(), skip=[K.gate_box(wd, K.GATE_SEAM)])
    info = K.gate_tower(w, wd, K.GATE_SEAM)
    wd.style.weather(w)
    out['b'] = (before, w, info)
    w = copy.deepcopy(before)
    info = K.wall_gate(w, wd, K.GATE_SEAM)
    wd.style.weather(w)
    out['b2'] = (before, w, info)
    return out


def _state(b):
    p = ','.join(f'{k}={v}' for k, v in sorted(b.props.items()) if v not in (None, False))
    return b.name + (f'[{p}]' if p else '')


def changes(path, wd, before, after, title):
    """Write the block-by-block work list in world coordinates; returns (removed, placed)."""
    pl = wd.placement()
    removed, added, changed = K.diff(before, after)
    wp = pl.apply(after)                     # placed blocks with world-turned properties
    rows_r = sorted((pl.pos(*q), _state(before.blocks[q])) for q in removed)
    rows_p = sorted((pl.pos(*q), _state(wp.blocks[pl.pos(*q)]),
                     _state(before.blocks[q]) if q in changed else '') for q in added | changed)
    with open(path, 'w') as f:
        f.write(f'{title}: the work on the wall as built, in world coordinates\n')
        f.write(f'({wd.summary()})\n\n')
        f.write(f'TAKE OUT ({len(rows_r)} blocks; they are air afterwards)\n')
        for (x, y, z), s in rows_r:
            f.write(f'  {x:6d} {y:4d} {z:6d}  {s}\n')
        f.write(f'\nPLACE ({len(rows_p)} blocks: {len(added)} into air, {len(changed)} replacing '
                'the block shown after "was")\n')
        for (x, y, z), s, was in rows_p:
            f.write(f'  {x:6d} {y:4d} {z:6d}  {s}' + (f'   (was {was})' if was else '') + '\n')
    return len(rows_r), len(rows_p)


def main(out='out/mini_gate_3d'):
    wd = K.ward()
    res = {}
    for form, (before, after, info) in builds(wd).items():
        part = region(after, wd, info['box'], pad=1 if form != 'b' else 2)
        note = (f'{TITLES[form]} (greymantle, a proposal): ward 1\'s east curtain kept as the wall '
                f'between ward 1 and a new ward 2, passage {info["opening"][0]} wide x '
                f'{info["opening"][1]} high on a plot seam. World coordinates from the ward file.')
        r = export(part, os.path.join(out, f'mini_gate_{form}'), FORMATS,
                   placement=wd.placement(), name=f'mini_gate_{form}', author=AUTHOR,
                   title=TITLES[form], note=note, quiet=True)
        m = r['model']
        nr, npl = changes(os.path.join(out, f'mini_gate_{form}_changes.txt'), wd, before, after,
                          TITLES[form])
        res[form] = (len(part), len(m.states), m.min, m.max, nr, npl, dict(m.unmapped))
        print(f'{form}: {len(part)} blocks, {len(m.states)} exported, paste corner {m.min}, '
              f'box {m.min}..{m.max}; changes: take out {nr}, place {npl}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
