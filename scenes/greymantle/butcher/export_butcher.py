"""Butcher as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/butcher/export_butcher.py [OUT_DIR]

Writes OUT_DIR/butcher.litematic, butcher.nbt, butcher_viewer.html and
butcher_placement.txt (default OUT_DIR out/butcher). The files hold the whole
16 x 16 plot: the shop, the smokehouse, the cold store under the shop, the
yard and the pad layer (grass on the usable 12 x 12, the gravel lane in the
2-block border).

No site is chosen yet, so the files are in the PLOT FRAME, as the
apothecary's: X and Z count from the plot's north-west corner, the shop door
faces north (-Z), and Y is world Y (GROUND in butcher_kit.py: walking level
Y 93, pad Y 92). The cold store's floor is the lowest block (Y 88), so the
paste corner is the plot corner X, Y 88, plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import butcher_kit as K                              # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the butcher yet. X and Z',
                  f'below count from the {K.PLOT} x {K.PLOT} plot\'s north-west corner; the shop door faces',
                  f'north (-Z). Y is world Y (walking level Y {K.GROUND}, pad Y {K.GROUND - 1}; the cold',
                  f'store\'s floor under the shop is the lowest block, at Y {y}). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.',
                  '  Candidate plot if it goes in ward 1: the free plot (2, 1), chunk 167,-13.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/butcher'):
    w, info = K.build(context=False)
    u0, u1 = K.USABLE
    note = (f'Greymantle butcher (standalone) on ONE {K.PLOT} x {K.PLOT} plot: everything above grade on the '
            f'usable {u1 - u0 + 1} x {u1 - u0 + 1} (x, z {u0}..{u1}) inside the {K.BORDER}-block gravel lane. A '
            f'front-gabled stone-brick shop {K.X1 - K.X0 + 1} x {K.Z1 - K.Z0 + 1} (x {K.X0}..{K.X1}, z {K.Z0}..'
            f'{K.Z1}, ridge Y {K.RIDGE_Y}) with an open window, a stall board under a pentice and a hoist beam; '
            f'the butcher\'s loft (Y {K.F_LOFT}) with the only bed; a cold store under the shop (Y {K.F_CELLAR}: '
            f'packed ice, blue ice, barrels, chests); a hipped rubble smokehouse {K.HX1 - K.HX0 + 1} x '
            f'{K.Z1 - K.Z0 + 1} (x {K.HX0}..{K.HX1}) with the smoker (the job block, the only one) at '
            f'{K.SMOKER} on its hopper feed, a hearth campfire under a hood with its chimney to Y {K.CHIM_TOP}, '
            'curing racks; a walled yard behind with a gate onto the back lane. PLOT FRAME: X, Z from the plot\'s '
            'north-west corner, door to the north. Design proposal: sizes are estimates except the plot rules.')
    res = export(w, os.path.join(out, 'butcher'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
                 name='butcher', author=AUTHOR, title='Butcher', note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'butcher_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
