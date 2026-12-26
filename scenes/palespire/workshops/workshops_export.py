"""Palespire workshops as 3D files: Litematica schematic, structure-block .nbt
and the browser viewer (with the placement notes), one set per building.

    python -m blockrender scenes/palespire/workshops/workshops_export.py

    out/palespire_glassmaker_3d/palespire_glassmaker.litematic / .nbt / _viewer.html / _placement.txt
    out/palespire_brewery_3d/palespire_brewery.litematic / ...
    out/palespire_stonemason_3d/palespire_stonemason.litematic / ...

No grass plot. The design's y = 0 is the floor course, which stands on the
ground, so PLACEMENT_OFFSET puts it on a default ground at y = GROUND_Y
(ESTIMATE: no site given yet). x runs east, z runs south: each front faces
north. The paste corner (minimum X, Y, Z) is in each *_placement.txt; the
stonemason's gravel yard floor is at design y -1 (in place of the ground), so its
corner is one lower. The
campfire smoke in the renders is a drawing only; the campfires themselves are
exported (lit), walled in under open 1 x 1 flues in the kilns and the
brewery's spire top, so their smoke rises in game.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_kit as K                              # noqa: E402,F401  (puts the style on the path)
import glassmaker as GM                               # noqa: E402
import brewery as BR                                  # noqa: E402
import stonemason as SM                               # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

GROUND_Y = 64            # ESTIMATE: in-game y of the floor course (no site given)
PLACEMENT_OFFSET = (0, GROUND_Y, 0)   # ESTIMATE: no site given; fronts face north


def main():
    pl = Placement(offset=PLACEMENT_OFFSET)
    gw, gi = GM.build_glassmaker()
    bw, bi = BR.build_brewery()
    sw, si = SM.build_stonemason()
    jobs = [
        ('glassmaker', 'Palespire glassmaker', gw,
         f'{GM.W} x {GM.D} stone hall, walls to y {K.WALL_TOP} (USER: 4 rows of air, the ceiling on row 5), a 45-degree '
         f'deepslate brick gable to the street (ridge y {gi["ridge_y"]}), stained glass portal, lancets and quatrefoil, '
         f'two kilns with lit blast furnace mouths and stacks to y {gi["stack_top"]} round open flues; a librarian\'s lectern.'),
        ('brewery', 'Palespire brewery', bw,
         f'{BR.W} x {BR.D} brewhouse hall (ridge y {bi["ridge_y"]}) with a round tower {BR.TOWER_D} across on its '
         f'front-left corner, 2 storeys to y {BR.TOWER_TOP}, a deepslate brick cone spire to y {bi["spire_tip"]} and a '
         f'stone brick flue to y {bi["flue_top"]} round an open shaft over a lit campfire walled in at the spire top; casks, cauldrons and the '
         f'brewing stand (cleric).'),
        ('stonemason', 'Palespire stonemason', sw,
         f'{SM.W} x {SM.D} workshop with two open pointed arches, a half-pitch roof (ridge y {si["ridge_top"]:g}), two '
         f'stonecutters (mason), and a stone yard to its right with stacks and a spruce gantry crane to y {SM.CRANE_TOP}.'),
    ]
    for name, title, w, desc in jobs:
        note = f'{title}: {desc} Sizes are proposals (ESTIMATE). Design y 0 = in-game y {GROUND_Y}. Front faces north.'
        export(w, f'out/palespire_{name}_3d/palespire_{name}', ('litematic', 'nbt', 'html'), placement=pl,
               name=f'palespire_{name}', author='minecraft-render', title=title, note=note)
        print(f'{name}: {len(w)} blocks')


if __name__ == '__main__':
    main()
