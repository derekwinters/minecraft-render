"""Barracks as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/barracks/export_barracks.py [OUT_DIR]

Writes OUT_DIR/barracks.litematic, .nbt, _viewer.html and _placement.txt
(default OUT_DIR out/barracks). The files hold the whole site (two plots
side by side, 32 x 16): the building and the pad layer (grass on the usable
area, the gravel lane in the 2-block border).

No site is chosen yet, so the files are in the PLOT FRAME: X and Z count
from the west plot's north-west corner, the door faces north (-Z), and Y is
world Y (walking level Y 93, pad Y 92; the mess hall is Y 94, a step up
from the lane). The lowest blocks are the pad at Y 92, so the paste corner
is the plot corner X, Y 92, plot corner Z. Item frames and armour stands
are entities: place them by hand.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import barracks_kit as K                             # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the west plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the barracks yet. X and Z below count',
                  'from the north-west corner of the west plot of the two; the door faces north (-Z). Y is world',
                  f'Y (walking level Y {K.GROUND} on the pad, the mess hall Y {K.F0} a step up). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.',
                  'Item frames and armour stands are entities: place them by hand.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def note():
    return (f'Greymantle barracks on TWO {K.PLOT} x {K.PLOT} plots side by side ({K.SITE_X} x {K.SITE_Z}): '
            f'everything above grade on the usable 28 x 12 (x {K.USABLE_X[0]}..{K.USABLE_X[1]}, z '
            f'{K.USABLE_Z[0]}..{K.USABLE_Z[1]}). The stepped-terrace massing of the terrace bank concept with a '
            f'military treatment: crenellated parapets, arrow slits, garrison banners. Tier 1 (Y {K.F0}): entry '
            f'guard post and the mess hall (two long tables with benches, a hearth, the cook\'s corner); tier 2 '
            f'(Y {K.F1}): the sergeant\'s room and the bunk room ({len(K.beds())} beds, a footlocker chest at '
            f'each foot); the summit (Y {K.F2}): the garrison\'s kit room behind a lever-locked iron door (lever '
            f'on the pier at x {K.KIT_WALL_X}, z {K.KIT_PIER_Z}, antechamber side): armour stands, weapon racks, '
            f'grindstone, anvil; the watch platform on its lid (Y {K.WATCH}), by ladder from terrace 2. Terraces '
            f'at Y {K.F1} and Y {K.F2} with external stairs. PLOT FRAME: X, Z from the west plot\'s north-west '
            'corner, door to the north. Design proposal: sizes are estimates except the plot rules.')


def main(out='out/barracks'):
    w, _ = K.build()
    r = export(w, os.path.join(out, K.NAME), FORMATS,
               placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
               name=K.NAME, author=AUTHOR, title='Barracks', note=note(), quiet=True)
    m = r['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, f'{K.NAME}_placement.txt'), m.min[1])
    print(f'{K.NAME}: {len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, '
          f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return r


if __name__ == '__main__':
    main(*[a for a in sys.argv[1:] if not a.endswith('.py')][:1])   # `python -m blockrender` passes the script too
