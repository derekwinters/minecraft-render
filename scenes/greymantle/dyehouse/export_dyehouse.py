"""Dyehouse (Färgargården) as 3D files: Litematica schematic, structure .nbt, a self-contained
HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/dyehouse/export_dyehouse.py [OUT_DIR]

Writes OUT_DIR/dyehouse.litematic, dyehouse.nbt, dyehouse_viewer.html and dyehouse_placement.txt
(default OUT_DIR out/dyehouse). The files hold the building with its cellar and the grass
of the yard over the cellar, without the grass round it.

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
    why = ' (the banners hang 1 block out from the west wall and the north gable)' if (x or z) else ''
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', f'MODULE FRAME, NOT A WORLD SITE: the dye ward (Färgargården) has no site yet. X and Z',
                  f'below count from the building\'s north-west corner ({K.W} x {K.DB} above ground; the cellar',
                  f'runs on to {K.W} x {K.D} under the yard behind); the door faces north (-Z).',
                  f'Y is world Y (walking level Y {K.GROUND}; the cellar floor slab is the lowest row, Y {y}).',
                  f'In the ward\'s design frame the corner is x {K.WARD_X0}, z {K.WARD_Z0}. In the world:',
                  f'  paste corner = the corner\'s world X{dx}, Y {y}, world Z{dz}{why}.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/' + NAME):
    w, info = K.build(context=False)
    note = (f'Greymantle Dyehouse for Färgargården (the dye ward of Järngård), {K.W} x {K.DB} on one plot over a '
            f'{K.W} x {K.D} cellar, {K.WALL_CLEARANCE} clear of the curtain and towers; cellar included. MODULE FRAME: X, Z from the '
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
