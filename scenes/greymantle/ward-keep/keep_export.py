"""The ward keep as 3D files: Litematica schematic, structure .nbt (tiled, the
keep is taller than 48), a self-contained HTML viewer and a placement note.

    python scenes/greymantle/ward-keep/keep_export.py [OUT_DIR]

Writes OUT_DIR/ward_keep.litematic, ward_keep*.nbt, ward_keep_viewer.html and
ward_keep_placement.txt (default OUT_DIR out/ward_keep_3d). The files hold the
keep and its 32 x 32 plot's grass pad with the gate path, without the render's
view-only parts (the gravel strip outside the plot and the dark shadow blocks
behind the back openings).

No plot is chosen yet, so the files are in the PLOT FRAME: X and Z count from
the plot's north-west corner, the gate faces north (-Z), and Y is world Y with
the walking level at the ward's Y 93 (pad Y 92), as the ward's plot modules.
The ground storey's slab is below grade (Y 91), so the paste corner is
plot corner X, Y 91, plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keep_concept as K                              # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

WALK_Y = 93             # ESTIMATE: world Y of the keep's walking level (the ward's pad Y 92 + 1);
                        # no plot chosen yet
PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no plot is chosen for the keep yet. X and Z below',
                  'count from the 32 x 32 plot\'s north-west corner; the gate faces north (-Z). Y is',
                  f'world Y (walking level Y {WALK_Y}, pad Y {WALK_Y - 1}). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/ward_keep_3d'):
    w, _ = K.build(shadows=False, context=False)
    title = 'Ward keep'
    note = (f'{title}: a {K.TOTAL_HEIGHT}-block keep tower in the greymantle ward stone style on a '
            f'{K.PLOT} x {K.PLOT} plot (2 x 2 plots), base {K.BASE} x {K.BASE} centred. PLOT FRAME: X, Z '
            f'from the plot\'s north-west corner, gate to the north. Walking level Y {WALK_Y}. '
            'Concept interior: floors only, no stairs or furnishings.')
    res = export(w, os.path.join(out, 'ward_keep'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1])),
                 name='ward_keep', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'ward_keep_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
