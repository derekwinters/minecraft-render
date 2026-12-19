"""The armory / smithy (buildings/armory.json, form armory_smithy) as 3D files in
the ward's world coordinates: Litematica, structure .nbt, HTML viewer, OBJ and
a placement note, like the stable's set (module_export.py), plus a README.

    python scenes/greymantle/armory_export.py [OUT_DIR] [--variant plain|textured]
    python scenes/greymantle/armory_export.py --all     # both variants

Writes, in OUT_DIR (default out/armory_3d/<variant>/):

    armory.*                the building + its plot's pad layer (grass, gravel lanes),
                            less any column the curtain stands in
    armory_with_curtain.*   the same plus the curtain and towers within CONTEXT_REACH
    README.md               paste corner, box, plots, materials, what to place by hand

The ward is built with Ward.build(pads=True, curtain=True) (the ring and pads
as in assemble()), so the building, the lanes and the curtain are exactly as in
the ward. World mapping from wards/v10_ward.json (ground Y 93, gate facing
north, gate plot = chunk 167, -14).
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
BID = 'armory'
VARIANTS = ('plain', 'textured')
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']


# The armory is NOT placed in ward 1 (USER, Dec 2026: the stonemason took the front-east
# corner plot (3, 0) it was proposed for). Its renders and files still show it on that
# last proposed spot, mirrored for the east curtain, in a copy of the ward with the
# building now on that plot left out: a design frame, not a placement. Once the ward file
# places the armory again, design_ward() uses that placement instead.
DESIGN_SPOT = {"id": BID, "spec": "armory", "plots": [[3, 0]], "standalone": True, "mirror": True}


def design_ward(name=WARD):
    """The ward with the armory placed: as in the ward file if it is there, else on
    DESIGN_SPOT with whatever holds that plot dropped. Sets wd.armory_placed."""
    wd = Ward(name)
    wd.armory_placed = BID in wd.placements
    if not wd.armory_placed:
        spot = {tuple(q) for q in DESIGN_SPOT['plots']}
        keep = [b for b in wd.data['buildings']
                if not ({tuple(q) for q in b.get('plots', ())} & spot)]
        wd.data = dict(wd.data, buildings=keep + [dict(DESIGN_SPOT)])
        wd.placements = {b['id']: b for b in wd.data['buildings']}
    return wd


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def build(wd, variant='plain'):
    """(world, mine, ctx, info, building): the armory plus its plot's pad layer
    (`mine`), the ring blocks near it (`ctx`), in the ward's design frame."""
    w, own, infos, blds = wd.build(ids=RING_IDS + [BID], pads=True, curtain=True,
                                   variants={BID: variant})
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


def readme(wd, b, model, model_ctx, info, variant, stem):
    pl = wd.placement()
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
    f = info['local']
    X = lambda x: wd.xz(x, 0)[0]                    # noqa: E731
    Z = lambda z: wd.xz(0, z)[1]                    # noqa: E731
    bx0, bx1, bz0, bz1 = f['box']
    yx0, yx1, yz0, yz1 = f['yard']
    lx = lambda v: X(wd.module_pos(BID, v, 0, 0)[0])   # noqa: E731  own frame -> world (mirror followed)
    lz = lambda v: Z(wd.module_pos(BID, 0, 0, v)[2])   # noqa: E731
    span = lambda f_, a, b: '..'.join(map(str, sorted((f_(a), f_(b)))))   # noqa: E731
    pots = ', '.join(f'X {lx(a)}, Z {lz(bz)}' for a, bz in f['lava_pots'])
    flue = f['flue'][0]
    mirrored = bool(wd.placements[BID].get('mirror'))
    placed_note = '' if getattr(wd, 'armory_placed', True) else (
        '. **Not placed in ward 1 for now**: the stonemason took this corner plot (Dec 2026), so the '
        'files below show the armory on its last proposed spot, for reference only (do not paste it '
        'there: the stonemason stands on it). Shown')
    furnace_side = 'east' if lx(f['interior'][0]) > lx(f['interior'][1]) else 'west'
    store_side = 'west' if furnace_side == 'east' else 'east'
    return f'''# Armory and smithy ({variant} walls) as 3D files

A NEW DESIGN (proposal) for the v10 ward: a one-storey armourer's and blacksmith's hall{placed_note}
on plot {plot}, the front-row east corner plot just east of the gate court, in your world's coordinates:
walking level Y {wk["walk_y"]}, ground (plot pad) top Y {wk["walk_y"] - 1}, gate facing north.
Plot {plot} = chunk **{chunk[0]}, {chunk[1]}** (X {min(X0, X1)}..{max(X0, X1)}, Z {min(Z0, Z1)}..{max(Z0, Z1)}).

Minecraft directions: +X east, -Z north, +Z south. The files show the build as it looks in the game.
The hall's back wall (the chimney side) is on the north, against the curtain wall; the double
door and the small yard face south, onto the lane toward the fountain. The furnace wall is on the
{furnace_side} side{" (the design is mirrored east-west here, so it backs onto the east curtain)" if mirrored else ""};
the smithing tables, grindstone and storage are on the {store_side} side.

| File | What it is |
|------|------------|
| `{stem}_viewer.html` | 3D model you can turn around in any web browser (works on a phone). Start here. |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{stem}_placement.txt` | The numbers below, written by the exporter |
| `{stem}_with_curtain.*` | The same plus the curtain wall run behind it (and the gatehouse's wall stub / corner tower where within 6 blocks), for context |

## Where it goes

| | Armory alone | With the curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z = north-west, bottom) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (east-west x up x north-south) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks (air not counted) | {len(model.states):,} | {len(model_ctx.states):,} |

Anchor: the gate plot (2, 0) is chunk 167, -14; this file is at plot {plot}, one plot east,
so chunk {chunk[0]}, {chunk[1]}. The body is X {span(lx, bx0, bx1)}, Z {span(lz, bz0, bz1)}
({bx1 - bx0 + 1} x {bz1 - bz0 + 1}), the yard X {span(lx, yx0, yx1)}, Z {span(lz, yz0, yz1)}.

What is where (all at walking level Y {wk["walk_y"]} unless noted):

- **Hall**: stone-brick walls (weathered mix) on a cobblestone base course, walls to Y {wk["walk_y"] + f["wall_top"]},
  deepslate-tile gable roof along X (ridge Y {wk["walk_y"] + f["ridge"]}), open to the rafters over spruce tie beams.
- **Door**: double dark-oak door at X {span(lx, f["door"][0], f["door"][0] + 1)}, Z {lz(bz1)} (south wall), chiseled
  stone-brick lintel, torches either side.
- **Forge** on the north wall (Z {lz(f["hearth_row"])}): a stone hood over the hearth row (Y {wk["walk_y"] + 2}..{wk["walk_y"] + f["wall_top"]}),
  two blast furnaces, two campfires under the flue (X {span(lx, flue[0], flue[0] + 1)}), a barrel at each end, and the
  chimney stack rising to Y {wk["walk_y"] + f["stack_top"]}.
- **Lava pots** ({pots}): the lava house's source module closed in the hood: lava cauldron (Y {wk["walk_y"]}),
  one pointed dripstone hanging (Y {wk["walk_y"] + 1}), dripstone-block root (Y {wk["walk_y"] + 2}) and a lava SOURCE
  (Y {wk["walk_y"] + 3}) sealed in stone on all six sides. Place the lava source LAST (after the walls are up)
  and fill the cauldron once with a bucket if you do not want to wait: it refills itself
  from the dripstone. Glow is low (a cauldron and two campfires).
- **Work floor**: two anvils, a water quench cauldron, furnaces (on the {furnace_side} wall), smithing tables, a grindstone, chests,
  barrels, 3 armour stands (entities, see below), sword / bow / crossbow / trident / arrow / chestplate
  item frames as weapon racks (entities), lanterns hanging from the tie beams.
- **Yard** (2 rows): water trough, a covered armour rack with a stand, log pile, chopping block, an
  outdoor anvil, two lantern posts.
- The ground layer (Y {wk["walk_y"] - 1}) is included: grass, gravel lanes in the borders, smooth stone in
  the hall and yard. The north and east borders of the plot are under the curtain wall and not in this file.

Nothing goes below Y {wk["walk_y"] - 1}: no cellar, no foundation needed on level ground.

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

If the curtain wall is already built: the box overlaps the curtain's inner rows along the north edge
(Z {mn[2]}..{mn[2] + 1}) with air, and a paste that copies the schematic's air would clear them. The alone file leaves those
columns out except for the building's own blocks; if you use `_with_curtain`, paste before the curtain or set
Litematica's paste behaviour so that schematic air does not replace blocks.

## 3. Structure block (vanilla, needs cheats / creative)

1. Copy `{stem}.nbt` to `<world>/generated/minecraft/structures/{stem}.nbt`.
2. `/give @s minecraft:structure_block`, place it OUTSIDE the box, for example at
   **X {mn[0] - 2}, Y {mn[1]}, Z {mn[2]}** (two blocks west of the corner, in the lane).
3. Right-click it, mode **Load**, name `minecraft:{stem}`, **Relative Position 2, 0, 0**. Rotation none, mirror none.
4. **Load** once to see the outline, again to place it. Break the structure block afterwards.

## Not in the files (place by hand)

- **Armour stands** (entities, listed with their cells in the placement note): 3 in the hall, 1 in the yard rack.
- The item frames (12, entities) are exported as blocks; put the items in them (swords, bows, crossbows, tridents, arrows, chestplates, shears).
- The **log pile** (spruce logs) and **chopping stump** (stripped oak log) are plain log blocks, so they export.
- Water cauldrons ({model.materials().get("minecraft:water_cauldron", 0)}) are exported full; lava cauldrons ({model.materials().get("minecraft:lava_cauldron", 0)}) as lava cauldrons.

Java data version 3953 (1.21); newer 1.21.x versions read the files fine.

## Materials (the armory alone, including the pad layer)

| block | count |
|---|---|
{rows}

## Source and options

Form `castlekit/forms/armory_smithy.py` (KIND `armory`), spec `buildings/armory.json`, style entry
`forms.armory` in `styles/greymantle.json`; placement `armory` in `wards/v10_ward.json` when placed
(not placed for now: `DESIGN_SPOT` in `armory_export.py` gives the last proposed spot).
Variant exported here: **{variant}**. The other variant (`plain` = no wall texture, `textured` = corbelled
eaves, a battered plinth and buttresses on the end walls, like the curtain's
`buttressed` variant) is in its own folder. All sizes are PROPOSAL values with sources in the style file.
'''


def export_variant(wd, variant, out, quiet=True):
    w, mine, ctx, info, b = build(wd, variant)
    pl = wd.placement()
    wk = wd.world()
    title = f'Armory and smithy ({variant} walls)'
    note = (f'{title}: {b.form_name} in style {wd.style.name}, {wd.summary()}. Walking level Y '
            f'{wk["walk_y"]}, plot pad top Y {wk["walk_y"] - 1}, gate facing {wk["facing"]}. '
            f'Plot {tuple(wd.placements[BID]["plots"][0])}'
            + ('' if getattr(wd, 'armory_placed', True) else
               ' (last proposed spot; not placed in ward 1, the stonemason stands there)') + '.')
    stem = 'armory'
    os.makedirs(out, exist_ok=True)
    res = export(sub(w, mine), os.path.join(out, stem), FORMATS, placement=pl, name=stem,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    res2 = export(sub(w, mine | ctx), os.path.join(out, stem + '_with_curtain'), FORMATS,
                  placement=pl, name=stem + '_with_curtain', author=AUTHOR,
                  title=title + ' with the curtain',
                  note=note + ' Curtain and towers alongside for context.', quiet=quiet)
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, b, res['model'], res2['model'], info, variant, stem))
    return res, res2, info, b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?')
    ap.add_argument('--variant', default='plain', choices=VARIANTS)
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args(argv)
    wd = design_ward()
    print(wd.summary())
    if not wd.armory_placed:
        print(f'armory not placed in {WARD}: exported on its last proposed spot, plot '
              f'{tuple(DESIGN_SPOT["plots"][0])}')
    for v in (VARIANTS if a.all else (a.variant,)):
        out = os.path.join(a.out or os.path.join('out', 'armory_3d'), v) if (a.all or not a.out) \
            else a.out
        res, res2, info, b = export_variant(wd, v, out)
        m = res['model']
        print(f'{v}: {len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; with curtain '
              f'{len(res2["model"].states)} blocks, corner {res2["model"].min}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
