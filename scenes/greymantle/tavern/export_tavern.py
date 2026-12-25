"""Tavern as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/tavern/export_tavern.py [OUT_DIR]

Writes OUT_DIR/tavern.litematic, .nbt, _viewer.html and _placement.txt
(default OUT_DIR out/tavern). The files hold the whole plot (16 x 16): the
tavern, its cellar and the pad layer (grass on the usable area, the gravel
lane in the 2-block border).

No site is chosen yet, so the files are in the PLOT FRAME: X and Z count
from the plot's north-west corner, the front door faces north (-Z) onto the
lane, and Y is world Y (walking level Y 93, pad Y 92). The lowest blocks are
the cellar floor at Y 87, so the paste corner is the plot corner X, Y 87,
plot corner Z (dig out the cellar under the stone storey first).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tavern_kit as K                               # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the tavern yet. X and Z below count',
                  'from the plot\'s north-west corner; the front door faces north (-Z) onto the lane.',
                  f'Y is world Y (walking level Y {K.GROUND} on the pad, the cellar floor Y {K.F_CELLAR - 1}).',
                  f'In the world: paste corner = plot corner X, Y {y}, plot corner Z.',
                  f'Dig out the cellar under the stone storey (X {K.X0}..{K.X1}, Z {K.Z0}..{K.Z1} in the plot) first.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def note(lawn):
    return (f'Greymantle tavern on ONE {K.PLOT} x {K.PLOT} plot: everything above grade on the usable 12 x 12 '
            f'(x {K.USABLE_X[0]}..{K.USABLE_X[1]}, z {K.USABLE_Z[0]}..{K.USABLE_Z[1]}) inside the gravel lane, '
            f'{lawn} usable cells left as open lawn (the front lawn with the path and lantern posts, grass strips '
            f'round the sides and back). Stone ground storey {K.X1 - K.X0 + 1} x {K.Z1 - K.Z0 + 1} with the taproom, '
            f'hearth and bar (walking Y {K.GROUND}), a barrel cellar under it (walking Y {K.F_CELLAR}), a '
            f'timber-and-plaster upper storey jettied {K.JETTY} out at the front with {len(K.FRONT_ROOMS)} guest '
            f'rooms off a corridor (walking Y {K.F_UPPER}), a 45-degree deepslate-tile gable roof (ridge Y '
            f'{K.RIDGE_Y}) and a stone chimney. One straight stair ({K.UP_TREADS} treads) up and one '
            f'({K.CELLAR_TREADS} treads) down, sharing the strip along the back wall. PLOT FRAME: X, Z from the '
            'plot\'s north-west corner, front door to the north. Sizes are estimates except the plot rules.')


def main(out='out/tavern'):
    w, info = K.build()
    r = export(w, os.path.join(out, K.NAME), FORMATS,
               placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
               name=K.NAME, author=AUTHOR, title='Tavern', note=note(len(info['lawn'])), quiet=True)
    m = r['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, f'{K.NAME}_placement.txt'), m.min[1])
    print(f'{K.NAME}: {len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, '
          f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return r


if __name__ == '__main__':
    main(*[a for a in sys.argv[1:] if not a.endswith('.py')][:1])   # `python -m blockrender` passes the script too
