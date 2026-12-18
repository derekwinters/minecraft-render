"""Palespire twin-tower castle and single tower as 3D files: Litematica schematic,
structure-block .nbt and the browser viewer (with the placement notes).

    python -m blockrender scenes/palespire/castle/castle_export.py

    out/palespire_castle_3d/palespire_castle.litematic / .nbt / _viewer.html / _placement.txt
    out/palespire_tower_3d/palespire_tower.litematic / .nbt / _viewer.html / _placement.txt

The grass plot is left out: only the build is exported. The design's y = 0 is
the first stone course on the ground, so PLACEMENT_OFFSET puts it on a
default superflat-style ground at y = GROUND_Y (ESTIMATE: no site given yet;
change it to the corner you want). x runs east, z runs south, so the front of
the castle faces north. The paste corner (minimum X, Y, Z) is printed in each
*_placement.txt.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle as C                                    # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

GROUND_Y = 64            # ESTIMATE: in-game y of the first stone course (no site given)
PLACEMENT_OFFSET = (0, GROUND_Y, 0)   # ESTIMATE: no site given; front faces north


def main():
    pl = Placement(offset=PLACEMENT_OFFSET)
    w, info = C.build_castle(with_ground=False)
    lt = info['left']
    note = (f'Palespire twin-tower castle: two {C.TOWER_W} x {C.TOWER_D} towers (width USER, the rest '
            f'measured from the reference picture, ESTIMATE) joined by a {C.WALL_LEN}-long curtain wall '
            f'set back {C.WALL_SETBACK}. Stone walls, deepslate brick roofs. Corner turrets from y={C.BELFRY_Y0}, eaves y={C.EAVE_Y}, spire tips y={lt["mid_tip"]} (design y); '
            f'curtain walk surface y={C.WALL_TOP + 1}. Design y 0 = in-game y {GROUND_Y}. Front faces north.')
    export(w, 'out/palespire_castle_3d/palespire_castle', ('litematic', 'nbt', 'html'), placement=pl,
           name='palespire_castle', author='minecraft-render', title='Palespire twin-tower castle', note=note)
    print(f'castle: {len(w)} blocks')
    wt, it = C.build_single_tower(with_ground=False)
    t = it['tower']
    note = (f'Palespire tower: {C.TOWER_W} x {C.TOWER_D} (width USER), corner turrets span {C.TOWER_W + 2 * C.TURRET_OUT}, '
            f'spire tip y={t["mid_tip"]} (design y); the same on all four faces but for the corner slits, which open front and back. Design y 0 = in-game y {GROUND_Y}.')
    export(wt, 'out/palespire_tower_3d/palespire_tower', ('litematic', 'nbt', 'html'), placement=pl,
           name='palespire_tower', author='minecraft-render', title='Palespire tower', note=note)
    print(f'tower: {len(wt)} blocks')


if __name__ == '__main__':
    main()
