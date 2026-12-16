"""Lighthouse as 3D files: Litematica schematic, structure .nbt and HTML viewer.

    python scenes/greymantle/lighthouse/export_lighthouse.py [OUT_DIR] [X,Y,Z] [--outline round]

The design y is the in-game y (WATER_SURFACE in lighthouse_kit.py is the
water's top face), so the default offset is (0, 0, 0): change WATER_SURFACE to
match the sea in your world, or pass an offset. x runs east, z runs south
(into the land; the sea is to the north). The paste corner (minimum X, Y, Z)
is printed in out/lighthouse/lighthouse_placement.txt. With `--outline round`
it exports the round-outline variant as out/lighthouse_round/lighthouse_round.*.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

args = sys.argv[1:]
outline = 'base'
if '--outline' in args:
    i = args.index('--outline')
    outline = args[i + 1]
    del args[i:i + 2]
name = 'lighthouse' if outline == 'base' else f'lighthouse_{outline}'
out = args[0] if args else f'out/{name}'
off = tuple(int(v) for v in args[1].split(',')) if len(args) > 1 else (0, 0, 0)
w, info = K.build(outline)
o = info['outline']
shape = ('' if outline == 'base' else
         f'Round-outline variant: stage 1 {o.base_w} wide (rows {"-".join(map(str, K.profile(o.base)))}), '
         f'stage 2 {o.shaft_w} wide (rows {"-".join(map(str, K.profile(o.shaft)))}), lantern {o.lantern_w} wide, '
         'walls 2 thick, every face a 3-block flat; inside as the base design. ')
note = shape + (f'Tall, skinny lighthouse on a sea-cliff headland (standalone, greymantle style). Cliff {K.CLIFF_HEIGHT} high, '
        f'water surface y={K.WATER_SURFACE}, clifftop y={K.TOP}; floors y {", ".join(map(str, K.FLOORS))}; '
        f'top y={K.FINIAL_Y + 1}. Newel stair ({K.STAIR_TREADS} treads) from the door (y={K.TOP}) all the way up '
        f'into the lantern room (y={K.F_LANTERN}), landings are top-half slabs, round the newel that carries the lamp; nothing outside the glass. '
        'All sizes are estimates.')
export(w, os.path.join(out, name), ('litematic', 'nbt', 'html'), placement=Placement(offset=off),
       name=name, author='modular-castle',
       title='Lighthouse' if outline == 'base' else f'Lighthouse ({outline} outline)', note=note)
