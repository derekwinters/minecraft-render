"""Palespire store as 3D files: Litematica schematic, structure-block .nbt and
the browser viewer (with the placement note).

    python -m blockrender scenes/palespire/store/store_export.py

    out/palespire_store_3d/palespire_store.litematic / _tile_*.nbt / _viewer.html / _placement.txt

The grass plot is left out: only the build is exported. The design's y = 0 is
the shop's floor course, which sits on the grass, so PLACEMENT_OFFSET puts it
on a default superflat-style ground at y = GROUND_Y (ESTIMATE: no site given
yet; change it to the corner you want). x runs east, z runs south, so the front
of the store faces north. The paste corner (minimum X, Y, Z) is printed in
palespire_store_placement.txt. Item frames are entities: the placement note
lists them for placing by hand.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import store as S                                     # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

GROUND_Y = 64            # ESTIMATE: in-game y of the shop's floor course (no site given)
PLACEMENT_OFFSET = (0, GROUND_Y, 0)   # ESTIMATE: no site given; front faces north


def main():
    pl = Placement(offset=PLACEMENT_OFFSET)
    w, info = S.build_store(with_ground=False)
    t, h = info['tower'], info['hall']
    note = (f'Palespire store: a {S.HALL_W} x {S.HALL_D} two-storey shop hall (eaves y={S.EAVE_Y}, ridge '
            f'y={h["ridge"]}) with a {S.TOWER_W} x {S.TOWER_W} stair tower at its front-left corner (spire tips '
            f'y={t["corner_tip"]} and {t["mid_tip"]}), design y. Shop floor surface y={S.FLOOR_Y + 1}, stockroom '
            f'y={S.UPPER_FLOOR_Y + 1}. Goods list USER; every size an estimate. Design y 0 = in-game y {GROUND_Y}. '
            f'Front faces north.')
    export(w, 'out/palespire_store_3d/palespire_store', ('litematic', 'nbt', 'html'), placement=pl,
           name='palespire_store', author='minecraft-render', title='Palespire store', note=note)
    print(f'store: {len(w)} blocks')


if __name__ == '__main__':
    main()
