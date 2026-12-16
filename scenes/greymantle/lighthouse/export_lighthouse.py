"""Lighthouse as 3D files: Litematica schematic, structure .nbt and HTML viewer.

    python scenes/greymantle/lighthouse/export_lighthouse.py [OUT_DIR] [X,Y,Z]

The design y is the in-game y (WATER_SURFACE in lighthouse_kit.py is the
water's top face), so the default offset is (0, 0, 0): change WATER_SURFACE to
match the sea in your world, or pass an offset. x runs east, z runs south
(into the land; the sea is to the north). The paste corner (minimum X, Y, Z)
is printed in out/lighthouse/lighthouse_placement.txt.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else 'out/lighthouse'
off = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (0, 0, 0)
w, info = K.build()
note = (f'Tall, skinny lighthouse on a sea-cliff headland (standalone, greymantle style). Cliff {K.CLIFF_HEIGHT} high, '
        f'water surface y={K.WATER_SURFACE}, clifftop y={K.TOP}; floors y {", ".join(map(str, K.FLOORS))}; '
        f'top y={K.FINIAL_Y + 1}. Newel stair from the door (y={K.TOP}) to a landing at y={K.STAIR_TOP}, '
        f'then a ladder through a hatch into the lantern room (y={K.F_LANTERN}), ringed outside by a spruce-fence railing on the glass. '
        'All sizes are estimates.')
export(w, os.path.join(out, 'lighthouse'), ('litematic', 'nbt', 'html'), placement=Placement(offset=off),
       name='lighthouse', author='modular-castle', title='Lighthouse', note=note)
