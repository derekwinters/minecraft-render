"""Dyehouse (Färgargården) as 3D files: Litematica schematic, structure .nbt, a self-contained
HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/dyehouse/export_dyehouse.py [OUT_DIR]

Writes OUT_DIR/dyehouse.litematic, dyehouse.nbt, dyehouse_viewer.html and dyehouse_placement.txt
(default OUT_DIR out/dyehouse). The files hold the building with its two vaults (the full chunks of
plots (2, 1) and (2, 2)) and the yard over them.

The dye ward has no world site yet (its placement is open, USER), so the files are in
the MODULE FRAME: X and Z count from the building's north-west corner (its door faces north,
-Z), Y is world Y (walking level Y 93). In the dye ward's design frame the north-west corner
is at x 34, z 18; once the ward has a site, the paste corner is that point's world X, Z and
the lowest Y the note gives.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dyehouse_kit as K                                     # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

CORNER = (0, 0)         # ESTIMATE: world X, Z of the building's north-west corner; (0, 0) = module frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'
NAME = 'dyehouse'


def frame_note(path, lo):
    """Say at the top of the placement note that X and Z are the module frame."""
    x, y, z = lo
    dx = f' {x:+d}' if x else ''
    dz = f' {z:+d}' if z else ''
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', f'MODULE FRAME, NOT A WORLD SITE: the dye ward (Färgargården) has no site yet. X and Z',
                  f'below count from the building\'s north-west corner ({K.W} x {K.DB} above ground); the door faces north (-Z).',
                  f'The cellar is the full chunk(s) of plots (2, 1) and (2, 2), two standard vaults; the box starts at the chunk corner,',
                  f'X {x}, Z {z} from the building corner (the banners hang 1 block out from the west wall and the north gable; the 2-block yard strip in front and to the west).',
                  f'Y is world Y (walking level Y {K.GROUND}; the vault floor slab is the lowest row, Y {y}).',
                  f'In the ward\'s design frame the building corner is x {K.WARD_X0}, z {K.WARD_Z0}. In the world:',
                  f'  paste corner = the building corner\'s world X{dx}, Y {y}, world Z{dz}.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/' + NAME):
    w, info = K.build(context=False)
    note = (f'Greymantle Dyehouse for Färgargården (the dye ward of Järngård), {K.W} x {K.DB} on one plot over a '
            f'standard vault under each of plots (2, 1) and (2, 2), {K.WALL_CLEARANCE} clear of the curtain and towers. MODULE FRAME: X, Z from the '
            'north-west corner, door to the north. Design proposal: sizes are estimates except the plot and '
            'clearance rules.')
    res = export(w, os.path.join(out, NAME), FORMATS,
                 placement=Placement(offset=(CORNER[0], 0, CORNER[1])),
                 name=NAME, author=AUTHOR, title='Dyehouse (Färgargården)', note=note, quiet=True)
    m = res['model']
    if tuple(CORNER) == (0, 0):
        frame_note(os.path.join(out, NAME + '_placement.txt'), m.min)
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
