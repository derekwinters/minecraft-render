"""The keeper's house on the animal farm (buildings/animal_farm.json, form
keepers_house, ward id animal_farm, plots (0, 1) + (0, 2) + (0, 3)) as 3D files
in the ward's world coordinates: Litematica, structure .nbt, responsive HTML
viewer, OBJ and a placement note, plus a README, like armory_export.py.

    python scenes/modular-castle/farmhouse_export.py [OUT_DIR]

Writes, in OUT_DIR (default out/farmhouse_3d/):

    farmhouse.*                the house, yard and the module's pad layer (grass, gravel lanes)
    farmhouse_with_curtain.*   the same plus the curtain and towers within CONTEXT_REACH
    README.md

Also holds check_crops(): the farm-module rules for the crop bed.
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
BID = 'animal_farm'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
WATER_REACH = 4             # USER (farm conventions): farmland within 4 of water, same level
CROP_MULTIPLE = 8           # USER (farm conventions): crops in multiples of 8
CROPS = ('wheat', 'carrots', 'potatoes', 'beetroots')
RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def build(wd):
    """(world, mine, ctx, info, building) as armory_export.build."""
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


def check_crops(wd, w):
    """Farm-module crop rules on the built world: each crop's farmland count is a
    multiple of 8, no bare farmland, every farmland block within WATER_REACH
    (square) of water on its level. Returns (report lines, failures)."""
    g = wd.g
    gx, _, gz, _ = wd.module_box(BID)
    counts = {c: 0 for c in CROPS}
    land, bare, water = [], [], []
    for (x, y, z), b in w.items():
        if not (gx <= x < gx + 16 and gz <= z < gz + 48):
            continue
        if y == g - 1 and b.name == 'farmland':
            land.append((x, z))
            above = w.get(x, g, z)
            if above is None or above.name not in CROPS:
                bare.append((x, z))
            else:
                counts[above.name] += 1
        if y == g - 1 and b.name == 'water':
            water.append((x, z))
    far = [c for c in land if not any(max(abs(c[0] - a), abs(c[1] - b)) <= WATER_REACH
                                      for a, b in water)]
    fails = []
    if any(n % CROP_MULTIPLE or not n for n in counts.values()):
        fails.append('crop multiples')
    if bare:
        fails.append('bare farmland')
    if far:
        fails.append('farmland far from water')
    return [f'crops {counts} (multiples of {CROP_MULTIPLE}); farmland {len(land)}, bare {len(bare)}; '
            f'water blocks {len(water)}; farmland beyond {WATER_REACH} of water: {len(far)}'], fails


def readme(wd, b, model, model_ctx, info, stem):
    wk = wd.world()
    x0, x1, z0, z1 = wd.module_box(BID)
    (X0, Z0), (X1, Z1) = wd.xz(x0, z0), wd.xz(x1, z1)
    plots = [tuple(q) for q in wd.placements[BID]['plots']]
    chunks = sorted({(X // 16, Z // 16) for X in range(min(X0, X1), max(X0, X1) + 1, 16)
                     for Z in range(min(Z0, Z1), max(Z0, Z1) + 1, 16)})
    mn, mx, mc, xc = model.min, model.max, model_ctx.min, model_ctx.max
    size = lambda a, b_: ' x '.join(str(b_[i] - a[i] + 1) for i in (0, 1, 2))    # noqa: E731
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    f = info['local']
    X = lambda v: wd.xz(x0 + v, z0)[0]              # noqa: E731
    Z = lambda v: wd.xz(x0, z0 + v)[1]              # noqa: E731
    bx0, bx1, bz0, bz1 = f['box']
    yx0, yx1, yz0, yz1 = f['yard']
    wy = wk['walk_y']
    return f'''# Keeper's house on the animal farm as 3D files

A NEW DESIGN (proposal) for the v10 ward: a farmhouse at the gate end of the 1 x 3 animal farm,
plots {plots[0]} + {plots[1]} + {plots[2]} (module X {min(X0, X1)}..{max(X0, X1)}, Z {min(Z0, Z1)}..{max(Z0, Z1)}, chunks
{chunks[0][0]},{chunks[0][1]} .. {chunks[-1][0]},{chunks[-1][1]}), walking level Y {wy}, ground (pad) top Y {wy - 1}, gate facing north.
+X east, -Z north, +Z south. The files show the build as it is in the game.

| File | What it is |
|---|---|
| `{stem}_viewer.html` | 3D model for any web browser, phone friendly (drag, pinch, layer slider). Start here |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model |
| `{stem}_placement.txt` | The numbers below, written by the exporter |
| `{stem}_with_curtain.*` | The same plus the curtain wall run beside it, for context |

## Where it goes

| | House alone (with the module's pad layer) | With the curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (E-W x up x N-S) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks | {len(model.states):,} | {len(model_ctx.states):,} |

The house is X {X(bx0)}..{X(bx1)}, Z {Z(bz0)}..{Z(bz1)} ({bx1 - bx0 + 1} x {bz1 - bz0 + 1}); the keeper's yard is X {X(yx0)}..{X(yx1)}, Z {Z(yz0)}..{Z(yz1)}.
The rest of the usable area (Z {Z(yz1 + 1)}..{Z(45)}, 12 wide, about {45 - yz1} rows) is left open for pens and fields.

## What is where (walking level Y {wy})

- **House** 12 x 8: stone-brick walls on a cobblestone base, smooth-stone floor, 2-thick loft floor, steep slate gable along X
  (ridge Y {wy + f["ridge"]}), dark oak doors front (Z {Z(bz0)}, north, toward the armory and gate court) and back (Z {Z(bz1)}, onto the yard).
- **Keeper's room** (west end, behind a stone partition with a door): bed, chest, barrel, small table with a candle, hanging lantern.
- **Feed store** (left of the aisle): hay bales, barrels (crop and seed store), composter. **Kitchen corner** (right): furnace,
  smoker, barrel, water cauldron sink, serving table, campfire in the chimney breast on the east gable (smoke only).
- **Loft** (ladder): hay bales and barrels. Hay, barrels and the campfire are the only flammables; no lava anywhere near.
- **Keeper's yard** (fenced, Z {Z(yz0)}..{Z(yz1)}): crop bed with 8 each of wheat, carrots, potatoes and beetroot in rows along Z, one water
  channel between the carrots and potatoes (every farmland block within 4 of water), a water trough of two cauldrons, two composters,
  feed hay and a barrel, a dirt path from the back door to a fence gate at X {X(f["gate"][0])}, Z {Z(yz1)} with lantern posts either side.
- The lane border (2 blocks) is gravel; the west border runs under the curtain and is not in the files.

## Loading

Litematica: copy `{stem}.litematic` to `.minecraft/schematics/`, load it, set the placement origin to the paste corner above (rotation none,
mirror none). Structure block: put `{stem}.nbt` in `<world>/generated/minecraft/structures/` and load it from a structure block outside the box.
Beds, chests and barrels are empty. Java data version 3953.

## Materials (house + yard + pad layer)

| block | count |
|---|---|
{rows}

## Source

Form `castlekit/forms/farmhouse_keepers.py` (KIND `farmhouse`), spec `buildings/animal_farm.json`, style entry `forms.farmhouse` in
`styles/greymantle.json` (every dimension with its source), placement `animal_farm` in `wards/v10_ward.json`.
'''


def export_all(wd, out, quiet=True):
    w, mine, ctx, info, b = build(wd)
    pl = wd.placement()
    wk = wd.world()
    stem = 'farmhouse'
    title = "Keeper's house (animal farm)"
    note = (f'{title}: {b.form_name} in style {wd.style.name}, {wd.summary()}. Walking level Y '
            f'{wk["walk_y"]}, plot pad top Y {wk["walk_y"] - 1}, gate facing {wk["facing"]}.')
    os.makedirs(out, exist_ok=True)
    res = export(sub(w, mine), os.path.join(out, stem), FORMATS, placement=pl, name=stem,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    res2 = export(sub(w, mine | ctx), os.path.join(out, stem + '_with_curtain'), FORMATS,
                  placement=pl, name=stem + '_with_curtain', author=AUTHOR,
                  title=title + ' with the curtain', note=note + ' Curtain alongside for context.',
                  quiet=quiet)
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, b, res['model'], res2['model'], info, stem))
    return res, res2, info, b, w


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'farmhouse_3d'))
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    print(wd.summary())
    res, res2, info, b, w = export_all(wd, a.out)
    lines, fails = check_crops(wd, w)
    print('\n'.join(lines))
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; with curtain '
          f'{len(res2["model"].states)}, corner {res2["model"].min}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
