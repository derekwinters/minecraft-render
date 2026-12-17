"""The apiary as 3D files: Litematica schematic, structure .nbt, OBJ + MTL, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]

Writes OUT_DIR/apiary.litematic, apiary.nbt, apiary.obj, apiary.mtl,
apiary_viewer.html and apiary_placement.txt (default OUT_DIR out/apiary_3d).
The files hold the whole 16 x 16 plot (its gravel lane, grass, paths and the
build) without the render's bees (entities).

No site is chosen yet (USER, Dec 2026: module only), so the files are in the
PLOT FRAME: X and Z count from the plot's north-west corner at local (0, 0, 0),
the entrance faces north (-Z, the plot's lane side), and Y is world Y with ground
Y 92 and walking level Y 93 like the ward's plots. The module fits any 16 x 16
ward plot: once a site is picked, set PLOT_CORNER to the plot's world X, Z and
paste at plot corner X, Y 92, plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apiary as K                                    # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

WALK_Y = 93             # USER (the ward's levels): walking level Y 93, ground Y 92
PLOT_CORNER = (0, 0)    # USER (Dec 2026: no site chosen yet): world X, Z of the plot's
                        # north-west corner; (0, 0) = plot frame, set when a site is picked
FORMATS = ('litematic', 'nbt', 'obj', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the apiary yet. X and Z',
                  'below count from the 16 x 16 plot\'s north-west corner; the entrance faces north (-Z,',
                  'the plot\'s lane side). The module fits any 16 x 16 ward plot.',
                  f'Y is world Y (walking level Y {WALK_Y}, ground Y {WALK_Y - 1}). Once a site is chosen:',
                  f'  paste corner = the plot\'s north-west corner X, Y {y}, the same corner\'s Z',
                  '  (rotation none), and set PLOT_CORNER in apiary_export.py to re-export there.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/apiary_3d'):
    w, info = K.build(with_bees=False)
    title = 'Apiary'
    note = (f'{title}: a beekeeper\'s yard in the greymantle style on one {K.PLOT} x {K.PLOT} plot: '
            f'{len(info["hives"])} beehives in two back-to-back rows of {K.HIVES_PER_ROW}, each on a '
            f'yellow carpet on a lit campfire, under a small open timber honeycomb building with a double-sided '
            f'deepslate-tile gable and a dirt-path walk all round the hives; a spruce fence with a gate '
            f'that runs into the apiary shed\'s front corners; flower beds, tall flowers and flowering '
            f'azaleas; an apiary shed (the beekeeper\'s lean-to) with its roof tall at the open front. No site chosen yet: '
            f'PLOT FRAME, X, Z from the plot\'s north-west corner, '
            f'entrance to the north. Walking level Y {WALK_Y}. '
            f'Hive stack, flowers, 2 x {K.HIVES_PER_ROW} hives, the gable, the apiary shed\'s front-high roof, '
            'the smaller honeycomb building and the fence meeting the shed: the user; '
            'every other size an estimate.')
    res = export(w, os.path.join(out, 'apiary'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1])),
                 name='apiary', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'apiary_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
