"""Tavern as 3D files: Litematica schematic, structure .nbt and HTML viewer.

    python scenes/greymantle/tavern/export_tavern.py [OUT_DIR] [X,Y,Z]

The design y is the in-game y (GROUND in tavern_kit.py is the walking level
outside and in the taproom, grass at GROUND - 1), so the default offset is
(0, 0, 0): change GROUND to match your ground, or pass an offset. x runs east,
z runs south (into the building: the front door faces north). The paste corner
(minimum X, Y, Z) is printed in out/tavern/tavern_placement.txt.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tavern_kit as K                               # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

args = sys.argv[1:]
name = 'tavern'
out = args[0] if args else f'out/{name}'
off = tuple(int(v) for v in args[1].split(',')) if len(args) > 1 else (0, 0, 0)
w, info = K.build()
note = (f'Greymantle tavern (standalone): stone ground storey {K.X1 - K.X0 + 1} x {K.Z1 - K.Z0 + 1} with the taproom, '
        f'hearth and bar (walking y={K.GROUND}), a barrel cellar below (walking y={K.F_CELLAR}), a jettied '
        f'timber-and-plaster upper storey of five guest rooms off a corridor (walking y={K.F_UPPER}), '
        f'a 45-degree deepslate-tile gable roof (ridge y={K.RIDGE_Y}) and a stone chimney. One straight stair '
        f'({K.UP_TREADS} treads) up and one ({K.CELLAR_TREADS} treads) down, sharing the strip along the back wall. '
        'Includes the surrounding grass and dirt. All sizes are estimates.')
export(w, os.path.join(out, name), ('litematic', 'nbt', 'html'), placement=Placement(offset=off),
       name=name, author='modular-castle', title='Tavern', note=note)
