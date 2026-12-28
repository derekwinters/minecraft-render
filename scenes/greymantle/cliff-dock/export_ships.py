"""Each ship option as 3D files (Litematica schematic, structure .nbt, HTML
viewer), the ship alone at its berth position, in the same coordinates as
the cliff dock export (export_dock.py).

    python scenes/greymantle/cliff-dock/export_ships.py [OUT_DIR] [X,Y,Z]

Writes OUT_DIR/<a..f, g1, g2>/ship_<k>.litematic, ship_<k>_viewer.html,
ship_<k>.nbt (or tiles) and ship_<k>_placement.txt (paste corner), plus
OUT_DIR/g1/ship_g1_decor_materials.txt (G1's decoration: what to bring). With the
default offset (0, 0, 0) a ship pastes into the cliff dock export at the
crane berth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ships as S                                    # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else 'out/ship_options'
off = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (0, 0, 0)
for k in S.OPTIONS:
    w, info = S.ship_world(k)
    note = (f"{info['name']} (cliff dock ship option, greymantle style): {info['length']} long x "
            f"{info['beam']} beam, draught {info['draught']}. Placed at the crane berth, bow west; "
            f"water surface y={S.WS}. All sizes are proposals.")
    export(w, os.path.join(out, k, f'ship_{k}'), ('litematic', 'nbt', 'html'),
           placement=Placement(offset=off), name=f'ship_{k}', author='modular-castle',
           title=info['name'], note=note)
    print(k, len(w.blocks), 'blocks')

mats = os.path.join(out, 'g1', 'ship_g1_decor_materials.txt')
with open(mats, 'w') as fh:
    fh.write(S.g1_decor_materials_text())
print('wrote', mats)
