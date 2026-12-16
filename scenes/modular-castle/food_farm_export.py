"""The food farm (food_farm.py) as 3D files in the world's coordinates: Litematica,
structure .nbt, responsive HTML viewer, OBJ and a placement note, like the other plot
buildings (lava_house_export.py, farmhouse_export.py), plus a README.

    python scenes/modular-castle/food_farm_export.py [OUT_DIR]

Writes, in OUT_DIR (default out/food_farm_3d/):

    food_farm.*                the farm and its pad (gravel lanes, paths, plots), less the
                               columns the curtain and corner tower stand in
    food_farm_with_curtain.*   the same plus stand-in curtain and tower blocks (context only:
                               the real ring comes from the ward, these are plain stone bricks)
    README.md                  paste corner, footprint, plots, materials, what to place by hand

Mapping: world X = 2656 + x, Y = 92 + y, Z = -176 + z (no rotation: the gate faces north).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import food_farm as F                           # noqa: E402
from blockrender.export import Placement, export  # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
STEM = 'food_farm'


def readme(model, model_ctx, info):
    mn, mx = model.min, model.max
    mc, xc = model_ctx.min, model_ctx.max
    size = lambda a, b: ' x '.join(str(b[i] - a[i] + 1) for i in (0, 1, 2))   # noqa: E731
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    bx = F.plot_boxes()
    X = lambda x: F.PASTE[0] + x                 # noqa: E731
    Z = lambda z: F.PASTE[2] + z                 # noqa: E731
    plot_rows = []
    n = 0
    for name in F.PLOTS + ['sweet_berries']:
        n += 1
        cs = info['cells'][name]
        xs = [c[0] for c in cs]; zs = [c[1] for c in cs]
        plot_rows.append(f'| {n} | {F.TITLE[name]} | {F.GROUND[name].replace("_", " ")} | '
                         f'X {X(min(xs))}..{X(max(xs))}, Z {Z(min(zs))}..{Z(max(zs))} |')
    plots = '\n'.join(plot_rows)
    water_x = sorted({X(x) for x, z in info['water']})
    return f'''# Food farm (3D files)

The Greymantle ward's food farm, plan D: a 1 x 3 strip on chunks {F.CHUNKS[0][0]}..{F.CHUNKS[-1][0]}, {F.CHUNKS[0][1]}
(ward_map.md), 16 plots each growing a different crop, water channels between them, a 2-wide
gate in the middle of the north side. The farmhouse is NOT part of this model (it stands across the street on plot (3, 2)).

Minecraft directions: +X east, -Z north, +Z south. The files show the build as it looks in the game.

| File | What it is |
|------|------------|
| `{STEM}_viewer.html` | 3D model you can turn around in any web browser (responsive, works on a phone). Start here. |
| `{STEM}.litematic` | Litematica schematic |
| `{STEM}.nbt` | Vanilla structure-block file (tiled) |
| `{STEM}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{STEM}_placement.txt` | The numbers, written by the exporter |
| `{STEM}_with_curtain.*` | The same plus stand-in curtain walls and towers for context |

## Where it goes

| | Farm alone | With the stand-in curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z = north-west, bottom) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (east-west x up x north-south) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks (air not counted) | {len(model.states):,} | {len(model_ctx.states):,} |

Footprint {F.FARM_W} x {F.FARM_D} (X x Z) = chunks {F.CHUNKS[0][0]}..{F.CHUNKS[-1][0]}, {F.CHUNKS[0][1]}: X {F.PASTE[0]}..{F.PASTE[0] + F.FARM_W - 1},
Z {F.PASTE[2]}..{F.PASTE[2] + F.FARM_D - 1}. Walking level Y {F.WALK_Y}, ground layer (farmland, water, gravel) Y {F.PASTE[1]}.
The gate faces north. The farm model leaves out the columns the curtain wall (east X {X(F.FARM_W - F.CURTAIN_T)}..{X(F.FARM_W - 1)},
south Z {Z(F.FARM_D - F.CURTAIN_T)}..{Z(F.FARM_D - 1)}) and the corner tower stand in; the 2 x 2 notch at X {X(F.NOTCH[0])}..{X(F.NOTCH[1])},
Z {Z(F.NOTCH[2])}..{Z(F.NOTCH[3])} stays empty.

## Layout (west to east, north gate)

- **Gate:** 2-wide oak fence gate at X {X(F.GATE_X[0])}..{X(F.GATE_X[1])}, Z {Z(F.FENCE_Z)}, in the oak fence row (the fence also runs down the west side).
  A 2-wide path runs from the gate through the 2-block lane, and a **2-wide east-west main path** (Z {Z(F.PATH_Z[0])}..{Z(F.PATH_Z[1])}) lies behind the fence.
- **15 plots 2 x 8** in one row (Z {Z(F.PLOT_Z[0])}..{Z(F.PLOT_Z[1])}), flanked by **9 water channels** at X {', '.join(map(str, water_x))} (1 wide, 8 long, at ground level).
  Plots are in pairs round a channel; 1-wide gap paths at X {X(13)}, {X(24)}, {X(35)} and a 2-wide path at X {X(41)}..{X(42)} separate the groups.
- **Sweet berry bed** 8 x 2 along the back (south) wall, X {X(F.BERRY_BED[0])}..{X(F.BERRY_BED[1])}, Z {Z(F.BERRY_BED[2])}..{Z(F.BERRY_BED[3])}, reached from the 2-wide path.
- **Service bay** (south-west, X {X(F.SERVICE[0])}..{X(F.SERVICE[1])}): two composters, a chest, a barrel and a crafting table; a 2-wide **south walk** joins it to the berry path.
- **Lantern posts** (2 oak fence rows + lantern) at the gap paths and by the gate keep the crops lit (RULE: crops grow at light 9+, saplings too).

| # | Crop | Soil | Where |
|---|------|------|-------|
{plots}

Notes on the crops (all mature, ages as in the files): pumpkin and melon have a stem on every other cell with plain dirt between
(the fruit grows there); cactus on sand every other cell so none touch sideways; sugar cane is 3 high on sand with water on both sides of the plot;
nether wart on soul sand; mushrooms (red and brown) on podzol; cocoa is 4 jungle posts (3 high) with 24 pods; the pitcher plant is 2 tall
(both halves are exported); bamboo is {F.BAMBOO_H} high (it keeps growing).

## Hydration check (in code)

`food_farm.check()` asserts that every cell of all 16 plots lies within {F.HYDRATE} blocks (square, same level) of a water source, and that the
columns tile the 44-wide interior, the gate is in the middle, and the sugar cane has water on both sides. It runs on every render and export.
Farmland is exported wet (moisture 7).

## Not in the files

No entities. The farm needs seeds / crops planted by you only if you want them growing from scratch (the files place mature crops).
The corner tower, back seam tower and curtain are the ward's; the `with_curtain` files carry stand-in stone-brick blocks only for context
(heights {F.CURTAIN_H} and {F.TOWER_H} are ESTIMATES, not the ward's).

## 1. The browser viewer (no install)

Open `{STEM}_viewer.html` in any browser (phones and tablets too, works offline). Drag to turn, scroll or pinch to zoom; the layer slider shows the build up to a Y.

## 2. Litematica (Fabric mod)

1. Copy `{STEM}.litematic` into `.minecraft/schematics/`.
2. **M** > **Load Schematics**, pick `{STEM}`, **Load Schematic**.
3. **Schematic Placements** > the placement > **Configure**, origin **X {mn[0]}, Y {mn[1]}, Z {mn[2]}**. Rotation none, mirror none.

## 3. Structure block (vanilla, needs cheats / creative)

1. Copy `{STEM}.nbt` to `<world>/generated/minecraft/structures/{STEM}.nbt` (46 x 9 x 14 fits one structure block, limit 48).
2. `/give @s minecraft:structure_block`, place it OUTSIDE the box, for example at **X {mn[0] - 2}, Y {mn[1]}, Z {mn[2]}**.
3. Right-click it, mode **Load**, name `minecraft:{STEM}`, **Relative Position 2, 0, 0**. Rotation none, mirror none.
4. **Load** once to see the outline, again to place it. Break the structure block afterwards.

Java data version 3953 (1.21); newer 1.21.x versions read the files fine. Pitcher plant, torchflower, cocoa and sweet berry bushes need 1.20 or later.

## Materials

| block | count |
|---|---|
{rows}

## Sources of the numbers

Footprint, chunks, paste corner, plot size 2 x 8, 16 different crops, 2-wide gate in the middle of the north side, berry bed on the back wall,
tower notch: USER (the approved plan D) / WARD (ward_map.md). Channel width, path layout, service bay, heights of cane, bamboo, cocoa posts,
lantern posts, curtain stand-ins: ESTIMATE (named constants at the top of `food_farm.py`).
'''


def export_all(out, quiet=True):
    w, info = F.build()
    farm = F.farm_only(w, info['ctx'])
    pl = Placement(offset=F.PASTE)
    os.makedirs(out, exist_ok=True)
    note = (f'Food farm: 15 crop plots + sweet berry bed, chunks 166..168, -11, walking level Y {F.WALK_Y}, '
            f'ground layer Y {F.PASTE[1]}, gate facing north.')
    res = export(farm, os.path.join(out, STEM), FORMATS, placement=pl, name=STEM, author=AUTHOR,
                 title='Food farm', note=note, quiet=quiet)
    res_c = export(w, os.path.join(out, STEM + '_with_curtain'), FORMATS, placement=pl,
                   name=STEM + '_with_curtain', author=AUTHOR, title='Food farm with curtain (context)',
                   note=note + ' Curtain and towers are stand-ins.', quiet=quiet)
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(res['model'], res_c['model'], info))
    return res, res_c


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'food_farm_3d'))
    a = ap.parse_args(argv)
    res, res_c = export_all(a.out)
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
