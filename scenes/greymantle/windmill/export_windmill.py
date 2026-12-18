"""Windmill as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/windmill/export_windmill.py [OUT_DIR]

Writes OUT_DIR/windmill.litematic, .nbt, _viewer.html and _placement.txt
(default OUT_DIR out/windmill). The files hold the whole plot (16 x 16): the
mill and the pad layer (grass on the usable area, the gravel lane in the
2-block border); the granary floor replaces the pad under it.

No site is chosen yet, so the files are in the PLOT FRAME: X and Z count
from the plot's north-west corner, the front door and the sails face north
(-Z), and Y is world Y (walking level Y 93, pad Y 92; the tower's ground
floor is Y 94, a step up from the lane; the granary is at lane level). The
lowest blocks are the pad at Y 92, so the paste corner is the plot corner
X, Y 92, plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import windmill_kit as K                             # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the windmill yet. X and Z below count',
                  'from the plot\'s north-west corner; the front door and the sails face north (-Z), the granary\'s',
                  f'farm door east (+X). Y is world Y (walking level Y {K.GROUND} on the pad and in the granary, the',
                  f'tower\'s ground floor Y {K.F0} a step up). In the world: paste corner = plot corner X, Y {y},',
                  'plot corner Z.',
                  'For a farm to the west, mirror the paste east-west (the farm door then faces west).']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def note():
    return (f'Greymantle windmill on ONE {K.PLOT} x {K.PLOT} plot, beside the food farm: the tower and its granary on '
            f'the usable 12 x 12 (x {K.USABLE_X[0]}..{K.USABLE_X[1]}, z {K.USABLE_Z[0]}..{K.USABLE_Z[1]}). A slender '
            f'octagonal tower mill: 7 across for the cobblestone ground storey and the stone-brick milling storey, '
            f'stepping in at a sloped course to 5 across for the bin storey, the polished-andesite band and the '
            f'dark-oak curb; a dark-oak cap 5 x 6 under a deepslate-tile roof (ridge Y {K.RIDGE}). Four sails '
            f'(spruce stocks {K.ARM} long, white-wool cloth, spruce-fence lattice) on a windshaft at Y {K.HUB_Y}, '
            f'out of the cap toward the lane; the lowest sail tip Y {K.HUB_Y - K.ARM}. Tower floors: ground (Y '
            f'{K.F0}): the hoist foot, meal barrels, a chest; milling (Y {K.F1}): one pair of millstones under a '
            f'hopper chute, a meal barrel, a grindstone, the upright shaft; bin floor (Y {K.F2}): the grain bin; cap '
            f'floor (Y {K.F3}): the brake wheel, wallower and hoist head. Ladders between floors. Granary: a low '
            f'stone building on the tower\'s east face (x {K.GRANARY[0]}..{K.GRANARY[1]}, z {K.GRANARY[2]}..'
            f'{K.GRANARY[3]}) at lane level, deepslate-tile gable (ridge Y {K.GRANARY_RIDGE}): hay, grain barrels, '
            'chests, the farm door east onto the lane and a door and step up into the tower. PLOT FRAME: X, Z from '
            'the plot\'s north-west corner, front door to the north. Design proposal: sizes are estimates except '
            'the plot rules. Vanilla has no milling: the machinery is dressing.')


def main(out='out/windmill'):
    w, _ = K.build()
    r = export(w, os.path.join(out, K.NAME), FORMATS,
               placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
               name=K.NAME, author=AUTHOR, title='Windmill', note=note(), quiet=True)
    m = r['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, f'{K.NAME}_placement.txt'), m.min[1])
    print(f'{K.NAME}: {len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, '
          f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return r


if __name__ == '__main__':
    main(*[a for a in sys.argv[1:] if not a.endswith('.py')][:1])   # `python -m blockrender` passes the script too
