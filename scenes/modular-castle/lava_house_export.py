"""The lava house (buildings/lava_house.json, form cauldron_hall) as 3D files in
the ward's world coordinates: Litematica, structure .nbt, responsive HTML viewer,
OBJ and a placement note, like the armory's set (armory_export.py), plus a README.

    python scenes/modular-castle/lava_house_export.py [OUT_DIR]

Writes, in OUT_DIR (default out/lava_house_3d/):

    lava_house.*                the building + its plot's pad layer (grass, gravel lanes),
                                less any column the curtain stands in
    lava_house_with_curtain.*   the same plus the curtain and towers within CONTEXT_REACH
    README.md                   paste corner, box, plots, materials, what to place by hand

The ward is built with Ward.build(pads=True, curtain=True) (the ring and pads as in
assemble()), so the building, the lanes and the curtain are exactly as in the ward.
World mapping from wards/v10_ward.json (ground Y 93, gate facing north, gate plot =
chunk 167, -14); the lava house is plot (3, 2) = chunk 168, -12.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.export import export            # noqa: E402
from castlekit import Ward                       # noqa: E402

WARD = 'v10_ward'
BID = 'lava_house'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def build(wd):
    """(world, mine, ctx, info, building): the lava house plus its plot's pad layer
    (`mine`), the ring blocks near it (`ctx`), in the ward's design frame."""
    w, own, infos, blds = wd.build(ids=RING_IDS + [BID], pads=True, curtain=True)
    x0, x1, z0, z1 = wd.module_box(BID)
    ring = set(own['curtain'])
    for k in RING_IDS:
        ring |= own.get(k, set())
    ring_cols = {(x, z) for x, _, z in ring}
    g = wd.g
    mine = set(own[BID]) | {p for p in own.get('pads', ()) if p[1] == g - 1 and
                            x0 <= p[0] <= x1 and z0 <= p[2] <= z1 and (p[0], p[2]) not in ring_cols}
    r = CONTEXT_REACH
    ctx = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
           and p not in own.get('gatehouse', ())}
    return w, mine, ctx, infos[BID], blds[BID]


def readme(wd, b, model, model_ctx, info, stem):
    wk = wd.world()
    x0, x1, z0, z1 = wd.module_box(BID)
    (X0, Z0), (X1, Z1) = wd.xz(x0, z0), wd.xz(x1, z1)
    plot = tuple(wd.placements[BID]['plots'][0])
    chunk = (min(X0, X1) // 16, min(Z0, Z1) // 16)
    mn, mx = model.min, model.max
    mc, xc = model_ctx.min, model_ctx.max
    size = lambda m0, m1: ' x '.join(str(m1[i] - m0[i] + 1) for i in (0, 1, 2))   # noqa: E731
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    walk = wk['walk_y']
    gx0, _, gz0, _ = wd.module_box(BID)
    X = lambda x: wd.xz(gx0 + x, 0)[0]              # noqa: E731  plot-frame x -> world X
    Z = lambda z: wd.xz(0, gz0 + z)[1]              # noqa: E731  plot-frame z -> world Z
    rng = lambda f, a, b: f'{min(f(a), f(b))}..{max(f(a), f(b))}'   # noqa: E731
    bx0, bx1, bz0, bz1 = info['box']
    r0, r1 = info['rows']
    fx, fy, fz = info['fire']
    dz = sorted(Z(d[1]) for d in info['door'])
    mats_d = model.materials()
    n = lambda k: mats_d.get(f'minecraft:{k}', 0)   # noqa: E731
    return f'''# Lava house (the castle's lava supply) as 3D files

The lava house for the v10 ward, built in the layered ward style (form `cauldron_hall`, spec
`buildings/lava_house.json`), on plot {plot}: chunk **{chunk[0]}, {chunk[1]}**
(X {min(X0, X1)}..{max(X0, X1)}, Z {min(Z0, Z1)}..{max(Z0, Z1)}), between the tall tower house at chunk
167, -12 and the right-hand curtain wall. Walking level Y {walk}, plot pad top Y {walk - 1}, gate facing north.
The design is the earlier "lava house" module (lava_house.md, revision 4), moved into the ward
tooling and turned so the iron door faces west onto the lane (toward the tall tower) and the
heat-vent stack with its chimney stands on the east side, against the curtain.

Minecraft directions: +X east, -Z north, +Z south. The files show the build as it looks in the game.

| File | What it is |
|------|------------|
| `{stem}_viewer.html` | 3D model you can turn around in any web browser (responsive, works on a phone). Start here. |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{stem}_placement.txt` | The numbers below, written by the exporter |
| `{stem}_with_curtain.*` | The same plus the curtain wall run beside it (and the seam tower where within 6 blocks), for context |

## Where it goes

| | Lava house alone | With the curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z = north-west, bottom) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (east-west x up x north-south) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks (air not counted) | {len(model.states):,} | {len(model_ctx.states):,} |

The paste corner of the plot is X {min(X0, X1)}, Z {min(Z0, Z1)} (plot 16 x 16); the building is the 12 x 12 inside
the 2-block border, X {rng(X, bx0, bx1)}, Z {rng(Z, bz0, bz1)}. The border is the ward's gravel lane;
nothing of the house stands in it below Y {walk + 4} (the door lanterns hang from brackets at Y {walk + 4}..{walk + 5}).

What is where (Y relative to walking level {walk}, so Y {walk} = y 0):

- **Cauldron hall** (ground floor): 20 cauldrons in two 2 x 5 rows (USER), both X {rng(X, r0[0], r0[1])}; the rows are at
  Z {rng(Z, r0[2], r0[3])} and Z {rng(Z, r1[2], r1[3])}; the central aisle is 4 wide from the door, the side aisles 1 wide.
  Free back room with the stair (and room for chests / bucket racks).
- **Lava columns** (20, one per cauldron): cauldron (Y {walk}), ONE pointed dripstone hanging (Y {walk + 1}), dripstone-block
  root (Y {walk + 2}), lava SOURCE (Y {walk + 3}) in a 1-block polished-deepslate curb. Each source is closed on five sides (root
  below, neighbouring sources, curb or the wall); only the top is open.
- **Upper storey** (gallery, Y {walk + 6}): a railed 2 x 5 viewing hole through both slab rows (Y {walk + 4}..{walk + 5}, 2-block floors) over each
  lava strip; the rest is open dripstone floor. One straight stair along the back wall.
- **Door**: iron double door at Z {dz[0]}..{dz[-1]} in the west wall (X {X(info["door"][0][0])}), iron-bar transom, chiseled stone-brick lintel,
  deepslate-brick jambs, a lantern either side.
- **Windows**: iron bars only (the lava glow shows), diorite jambs and chiseled lintels upstairs. Body: weathered stone bricks on a
  cobblestone base course, polished-diorite band at the upper slab, deepslate-brick eaves course, hipped deepslate-tile roof.
- **Heat-vent stack** (X {X(info["vent"][0][0])}, Z {Z(info["vent"][0][1])} and {Z(info["vent"][1][1])}): masonry over an iron-bar ceiling grate up to Y {walk + info["stack_top"] - 1}. On top
  the ward's chimney style: a campfire on the cap row (X {X(fx)}, Y {walk + fy}, Z {Z(fz)}) with one ring of open pale-oak trapdoors around it, so
  no flame shows from the sides, only the smoke. Subtle glow only (lava, cauldrons, lanterns).
- **Ground**: the pad layer (Y {walk - 1}) is included: stone-brick floor inside, gravel lane in the border, grass elsewhere.

Nothing goes below Y {walk - 1}: no cellar, no foundation needed on level ground.

## Setting it up (order matters)

1. Paste the file (or build layer by layer in the viewer / Litematica).
2. The 20 lava sources are exported as lava; if your paste leaves them out, place each with a bucket from the upper storey,
   down through the viewing hole, onto its dripstone root block (20 lava buckets). Place the lava LAST.
3. Pointed dripstone hanging under each root block, one per column: a single hanging dripstone is its own tip. The cauldrons fill
   at random (the files show {n("lava_cauldron")} full and {n("cauldron")} empty); take lava with an empty bucket from any full cauldron.
4. Smelting is not done here: furnaces live by the storage vault (USER). Carry lava buckets there.

Bedrock Edition: the cauldron must be under the tip within 10 blocks (here it is right under it). The sources must be source
blocks. In Java the dripstone-lava-cauldron trick works too (the tip fills the cauldron every few minutes).

## Fire safety

No wood in the house: iron door and iron bars instead of glass, stone railings, lanterns instead of torches. The only wood is the
{n("pale_oak_trapdoor")} trapdoors on the chimney top, 16 blocks above the lava. The builder checks that no flammable block is within 3
blocks of any lava, and that no walkable cell upstairs is beside a viewing hole without a railing.

## 1. The browser viewer (no install)

Open `{stem}_viewer.html` in Chrome, Edge, Firefox or Safari (phones and tablets too). It works offline.
Drag to turn, right-drag or Shift-drag to slide, scroll or pinch to zoom; the layer slider shows the build
up to a Y (tick *This layer only* for one layer and its material list).

## 2. Litematica (Fabric mod)

1. Copy `{stem}.litematic` into `.minecraft/schematics/`.
2. **M** > **Load Schematics**, pick `{stem}`, **Load Schematic**.
3. **Schematic Placements** > the placement > **Configure**, origin
   **X {mn[0]}, Y {mn[1]}, Z {mn[2]}**. Rotation none, mirror none.
   (For `{stem}_with_curtain`: **X {mc[0]}, Y {mc[1]}, Z {mc[2]}**.)
4. Use the render layer mode to build layer by layer, or paste in creative.

If the curtain wall is already built: the box overlaps the curtain's inner rows on the east edge with air, and a paste that copies
the schematic's air would clear them. The alone file leaves those columns out except for the building's own blocks; if you use
`_with_curtain`, paste before the curtain or set Litematica's paste behaviour so that schematic air does not replace blocks.

## 3. Structure block (vanilla, needs cheats / creative)

1. Copy `{stem}.nbt` to `<world>/generated/minecraft/structures/{stem}.nbt`.
2. `/give @s minecraft:structure_block`, place it OUTSIDE the box, for example at
   **X {mn[0] - 2}, Y {mn[1]}, Z {mn[2]}** (two blocks west of the corner, in the lane).
3. Right-click it, mode **Load**, name `minecraft:{stem}`, **Relative Position 2, 0, 0**. Rotation none, mirror none.
4. **Load** once to see the outline, again to place it. Break the structure block afterwards.

Java data version 3953 (1.21); newer 1.21.x versions read the files fine. Trapdoors need 1.21.4+ for pale oak (use spruce
trapdoors on an older game).

## Materials (the lava house alone, including the pad layer)

| block | count |
|---|---|
{rows}

## Source and options

Form `castlekit/forms/lava_house_cauldron.py` (KIND `lava_house`), spec `buildings/lava_house.json`, style entry
`forms.lava_house` in `styles/greymantle.json`, placement `lava_house` in `wards/v10_ward.json`. Every number in the style entry
carries its source (USER / AGREED / ESTIMATE). USER: 20 cauldrons in two 2 x 5 rows, the column stack (cauldron, one dripstone,
root, lava at y 0..3), 2-block floors, the viewing holes and railings, 4-wide central aisle, the plot size and border. ESTIMATE:
the 12 x 12 body, windows, door lanterns, benches, stalagmites, the curb block, the turn (door west) and the vent stack.
Dropped from the earlier design because the plot's border is the ward's lane: the stalagmite clusters and lantern posts in the yard
ring (the door lanterns hang from brackets instead) and the second footing row under the floor (the pad's cobblestone is the
second floor row).
'''


def export_all(wd, out, quiet=True):
    w, mine, ctx, info, b = build(wd)
    pl = wd.placement()
    wk = wd.world()
    title = 'Lava house (castle lava supply)'
    note = (f'{title}: {b.form_name} in style {wd.style.name}, {wd.summary()}. Walking level Y '
            f'{wk["walk_y"]}, plot pad top Y {wk["walk_y"] - 1}, gate facing {wk["facing"]}. '
            f'Plot {tuple(wd.placements[BID]["plots"][0])}.')
    stem = 'lava_house'
    os.makedirs(out, exist_ok=True)
    res = export(sub(w, mine), os.path.join(out, stem), FORMATS, placement=pl, name=stem,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    res2 = export(sub(w, mine | ctx), os.path.join(out, stem + '_with_curtain'), FORMATS,
                  placement=pl, name=stem + '_with_curtain', author=AUTHOR,
                  title=title + ' with the curtain',
                  note=note + ' Curtain and towers alongside for context.', quiet=quiet)
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, b, res['model'], res2['model'], info, stem))
    return res, res2, info, b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'lava_house_3d'))
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    print(wd.summary())
    res, res2, info, b = export_all(wd, a.out)
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; with curtain '
          f'{len(res2["model"].states)} blocks, corner {res2["model"].min}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
