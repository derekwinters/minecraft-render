"""Apothecary as 3D files: Litematica schematic, structure .nbt and HTML viewer.

    python scenes/greymantle/apothecary/export_apothecary.py [OUT_DIR] [X,Y,Z]

The design y is the in-game y (GROUND in apothecary_kit.py is the walking level
outside, in the shop and in the garden, grass at GROUND - 1), so the default
offset is (0, 0, 0): change GROUND to match your ground, or pass an offset. x
runs east, z runs south (into the building: the shop door faces north, the
garden lies to the south). The paste corner (minimum X, Y, Z) is printed in
out/apothecary/apothecary_placement.txt. Item frames are entities, not blocks:
the placement note lists them to hang by hand.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apothecary_kit as K                           # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

args = sys.argv[1:]
name = 'apothecary'
out = args[0] if args else f'out/{name}'
off = tuple(int(v) for v in args[1].split(',')) if len(args) > 1 else (0, 0, 0)
w, info = K.build()
note = (f'Greymantle apothecary (standalone): stone ground storey {K.X1 - K.X0 + 1} x {K.Z1 - K.Z0 + 1} with the '
        f'shop, counter and workroom (walking y={K.GROUND}); the cleric\'s corner at the back-west: the bed '
        f'(x {K.BED_X}, z {K.BED_Z[0]}..{K.BED_Z[1]}) beside the brewing stand (x {K.BREW[0]}, z {K.BREW[1]}); '
        f'a jettied timber-and-plaster drying loft (walking y={K.F_UPPER}); a 45-degree deepslate-tile gable '
        f'roof (ridge y={K.RIDGE_Y}); a stone chimney on the east wall over a simmering cauldron; a walled herb '
        f'garden behind (z {K.Z1 + 1}..{K.GARDEN_Z1}). One straight stair ({K.UP_TREADS} treads) up along the '
        'back wall. Includes the surrounding grass and dirt. All sizes are estimates.')
export(w, os.path.join(out, name), ('litematic', 'nbt', 'html'), placement=Placement(offset=off),
       name=name, author='modular-castle', title='Apothecary', note=note)
