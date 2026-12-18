"""Apothecary as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/apothecary/export_apothecary.py [OUT_DIR]

Writes OUT_DIR/apothecary.litematic, apothecary.nbt, apothecary_viewer.html
and apothecary_placement.txt (default OUT_DIR out/apothecary). The files hold
the whole 16 x 16 plot: the building, the herb garden and the pad layer (grass
on the usable 12 x 12, the gravel lane in the 2-block border).

No site is chosen yet, so the files are in the PLOT FRAME, as the logging
hut's and the Nether portal hall's: X and Z count from the plot's north-west
corner, the shop door faces north (-Z), and Y is world Y (GROUND in
apothecary_kit.py: walking level Y 93, pad Y 92). The only block below the pad
is the stillroom's sunken fire pit (Y 91), so the paste corner is the plot
corner X, Y 91, plot corner Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apothecary_kit as K                           # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the apothecary yet. X and Z',
                  f'below count from the {K.PLOT} x {K.PLOT} plot\'s north-west corner; the shop door faces',
                  f'north (-Z). Y is world Y (walking level Y {K.GROUND}, pad Y {K.GROUND - 1}; the sunken',
                  f'fire pit is the one block below the pad, at Y {y}). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/apothecary'):
    w, info = K.build(context=False)
    u0, u1 = K.USABLE
    note = (f'Greymantle apothecary (standalone), an oast house on ONE {K.PLOT} x {K.PLOT} plot: everything above '
            f'grade on the usable {u1 - u0 + 1} x {u1 - u0 + 1} (x, z {u0}..{u1}) inside the {K.BORDER}-block gravel '
            f'lane, {len(K.grass_cells(w))} cells of grass left. A low rubble-stone shop range '
            f'{K.X1 - K.X0 + 1} x {K.Z1 - K.Z0 + 1} (x {K.X0}..{K.X1}, z {K.Z0}..{K.Z1}) under a hipped '
            f'deepslate-tile roof with a stone door hood; the cleric\'s corner: the bed (x {K.BED_X}, '
            f'z {K.BED_Z[0]}..{K.BED_Z[1]}) beside the brewing stand (x {K.BREW[0]}, z {K.BREW[1]}); a round kiln '
            f'drum 7 wide centred on x {K.KX}, z {K.KZ}: stillroom (Y {K.GROUND}) round a sunken campfire, drying '
            f'floor (Y {K.F_DRY}) up a curved {len(K.STAIR)}-tread stair, a steep cone to Y {K.CONE_TOP} and a '
            f'calcite cowl to Y {K.COWL_CAP}; a walled herb garden in the back-west corner. PLOT FRAME: X, Z from '
            'the plot\'s north-west corner, door to the north. Design proposal: sizes are estimates except the '
            'plot rules.')
    res = export(w, os.path.join(out, 'apothecary'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
                 name='apothecary', author=AUTHOR, title='Apothecary', note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'apothecary_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
