"""The watch tower outpost as 3D files: Litematica schematic, structure .nbt,
a self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/watch-tower/watch_tower_export.py [OUT_DIR]

Writes OUT_DIR/watch_tower.litematic, watch_tower.nbt, watch_tower_viewer.html
and watch_tower_placement.txt (default OUT_DIR out/watch_tower_3d). The files
hold the outpost and its 16 x 16 plot's grass pad with the path, without the
render's view-only parts (the gravel strip outside the plot and the dark
stand-ins in the back slits of the front elevation).

No site is chosen yet, so the files are in the PLOT FRAME: X and Z count from
the plot's north-west corner, the gate faces north (-Z), and Y is world Y with
the walking level at the ward's Y 93 (pad Y 92), like the ward's plot modules.
The well shaft goes down to Y 89, so the paste corner is plot corner X, Y 89,
plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import watch_tower as K                               # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

WALK_Y = 93             # ESTIMATE: world Y of the walking level (the ward's pad Y 92 + 1);
                        # no site chosen yet
PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the outpost yet. X and Z',
                  'below count from the 16 x 16 plot\'s north-west corner; the gate faces north (-Z).',
                  f'Y is world Y (walking level Y {WALK_Y}, pad Y {WALK_Y - 1}). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/watch_tower_3d'):
    w, _ = K.build(context=False)
    title = 'Watch tower'
    note = (f'{title}: a frontier sentry outpost in the greymantle style on one {K.PLOT} x {K.PLOT} '
            f'plot: a {K.TOWER_W} x {K.TOWER_W} stone tower (guard room, bunk room, armoury, '
            f'lookout platform with a bell and a signal brazier) in a walled yard. PLOT FRAME: X, Z '
            f'from the plot\'s north-west corner, gate to the north. Walking level Y {WALK_Y}. '
            'Design proposal: every size but the plot and the roof posts\' height is an estimate.')
    res = export(w, os.path.join(out, 'watch_tower'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1])),
                 name='watch_tower', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'watch_tower_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
