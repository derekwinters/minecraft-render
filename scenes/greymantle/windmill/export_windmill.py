"""Windmill as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/windmill/export_windmill.py [OUT_DIR]

Writes OUT_DIR/windmill.litematic, .nbt, _viewer.html and _placement.txt
(default OUT_DIR out/windmill). The files hold the whole plot (16 x 16): the
mill and the pad layer (grass on the usable area, the gravel lane in the
2-block border).

No site is chosen yet, so the files are in the PLOT FRAME: X and Z count
from the plot's north-west corner, the front door and the sails face north
(-Z), and Y is world Y (walking level Y 93, pad Y 92; the base's floor is
Y 94, a step up from the grass at each door). The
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
                  'from the plot\'s north-west corner; the front door and the sails face north (-Z), the farm',
                  f'door east (+X). Y is world Y (walking level Y {K.GROUND} on the pad, the base\'s floor Y {K.F0}',
                  f'a step up). In the world: paste corner = plot corner X, Y {y},',
                  'plot corner Z.',
                  'For a farm to the west, mirror the paste east-west (the farm door then faces west).']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def note():
    return (f'Greymantle windmill on ONE {K.PLOT} x {K.PLOT} plot, beside the food farm: the mill in the middle of '
            f'the usable 12 x 12 (x {K.USABLE_X[0]}..{K.USABLE_X[1]}, z {K.USABLE_Z[0]}..{K.USABLE_Z[1]}) with open '
            f'grass all round. A low one-storey octagonal base {2 * K.R_BASE + 1} across (cobblestone walls, a '
            f'sloped deepslate-tile roof ring Y {K.SKIRT_LOW}..{K.SKIRT_HIGH}) is the store and hoist floor (Y '
            f'{K.F0}): hay bales and grain barrels 2 high, meal sacks, store barrels, four chests, the hoist foot; '
            f'the front door north to the lane and the farm door east, each with a step. Out of it rises a slender '
            f'octagonal tower: 7 across for the stone-brick milling storey, stepping in at a sloped course to 5 '
            f'across for the bin storey, the polished-andesite band and the dark-oak curb; a dark-oak cap 5 x 6 '
            f'under a deepslate-tile roof (ridge Y {K.RIDGE}). Four sails (spruce stocks {K.ARM} long, white-wool '
            f'cloth, spruce-fence lattice) on a windshaft at Y {K.HUB_Y}, out of the cap toward the lane; the lowest '
            f'sail tip Y {K.HUB_Y - K.ARM}. Milling floor (Y {K.F1}): one pair of millstones under a hopper chute, a '
            f'meal barrel, a grindstone, the upright shaft; bin floor (Y {K.F2}): the grain bin; cap floor (Y '
            f'{K.F3}): the brake wheel, wallower and hoist head. Ladders between floors. PLOT FRAME: X, Z from the '
            'plot\'s north-west corner, front door to the north. Design proposal: sizes are estimates except the '
            'plot rules. Vanilla has no milling: the machinery is dressing.')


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
