"""The apiary as 3D files: Litematica schematic, structure .nbt, OBJ + MTL, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]

Writes OUT_DIR/apiary.litematic, apiary.nbt, apiary.obj, apiary.mtl,
apiary_viewer.html and apiary_placement.txt (default OUT_DIR out/apiary_3d).
The files hold the whole 16 x 16 plot (its gravel lane, grass, paths and the
build) without the render's bees (entities).

PROPOSED SITE, PENDING the user's confirmation: an annex plot just outside
ward 1's south (back) curtain, behind the food farm: world X 2672..2687,
Z -160..-145 (chunk 167,-10), gate facing north toward the curtain, ground
Y 92 and walking level Y 93 like the ward's plots. Paste corner X 2672, Y 92,
Z -160. The plot's own lane overlaps the curtain and the back seam tower (see
SITE_NOTE and the README); the usable area does not.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apiary as K                                    # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

WALK_Y = 93             # USER (the ward's levels): walking level Y 93, ground Y 92
PLOT_CORNER = (2672, -160)   # USER (proposed site, PENDING confirmation): world X, Z of the
                        # plot's north-west corner; the plot is X 2672..2687, Z -160..-145
FORMATS = ('litematic', 'nbt', 'obj', 'html')
AUTHOR = 'modular-castle'
SITE_NOTE = [
    'PROPOSED SITE, PENDING CONFIRMATION: annex plot outside ward 1\'s south curtain, behind',
    'the food farm: X 2672..2687, Z -160..-145 (chunk 167,-10), gate facing north to the curtain,',
    'reached by a postern through the curtain (not modelled).',
    'CHECK BEFORE PASTING (ward_map.py geometry, curtain assumed 4 thick on the plot seam):',
    '  - the usable area X 2674..2685, Z -158..-147 is clear of every tower and the curtain;',
    '  - the plot\'s north lane rows Z -160..-159 lie inside the south curtain (Z -162..-159),',
    '    and its north-west lane cells X 2672..2673, Z -160..-157 inside the back seam tower',
    '    (X 2670..2673, Z -162..-157). The schematic holds gravel there at Y 92: paste',
    '    without those lane blocks (or skip non-air replacement) so the curtain and the',
    '    seam tower keep their blocks. Nothing above Y 92 is in those cells.',
]


def site_note(path):
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = [''] + SITE_NOTE
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/apiary_3d'):
    w, info = K.build(with_bees=False)
    title = 'Apiary'
    note = (f'{title}: a beekeeper\'s yard in the greymantle style on one {K.PLOT} x {K.PLOT} plot: '
            f'{len(info["hives"])} beehives in two back-to-back rows, each on a yellow carpet on a lit '
            f'campfire, under an open timber shelter with a deepslate-tile roof; flower beds, tall '
            f'flowers and flowering azaleas round it; a spruce fence and gate; a beekeeper\'s '
            f'lean-to. Proposed site (PENDING): plot X {PLOT_CORNER[0]}..{PLOT_CORNER[0] + K.PLOT - 1}, '
            f'Z {PLOT_CORNER[1]}..{PLOT_CORNER[1] + K.PLOT - 1}, walking level Y {WALK_Y}. '
            'Hive stack and flowers: the user; every other size an estimate.')
    res = export(w, os.path.join(out, 'apiary'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1])),
                 name='apiary', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    site_note(os.path.join(out, 'apiary_placement.txt'))
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
