"""Cliff dock and boathouse as 3D files: Litematica schematic, structure .nbt,
HTML viewer (and OBJ).

    python scenes/greymantle/cliff-dock/export_dock.py [OUT_DIR] [X,Y,Z]

The design y is the in-game y (WATER_SURFACE in dock.py is the water's top face),
so the default offset is (0, 0, 0): change WATER_SURFACE to match the sea in your
world, or pass an offset. x runs east, z runs south (into the cliff). The paste
corner (minimum X, Y, Z) is printed in out/cliff_dock/cliff_dock_placement.txt.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dock as D                                     # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else 'out/cliff_dock'
off = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (0, 0, 0)
w, info = D.build()
note = (f'Cliff dock and boathouse (standalone, greymantle style). Cliff {D.CLIFF_HEIGHT} high, '
        f'water surface y={D.WATER_SURFACE}, clifftop y={D.TOP}, {D.SLIP_COUNT} slips. '
        'Boats are block hulls (the exporter has no boat entities).')
export(w, os.path.join(out, 'cliff_dock'), ('litematic', 'nbt', 'html'), placement=Placement(offset=off),
       name='cliff_dock', author='modular-castle', title='Cliff dock and boathouse', note=note)
