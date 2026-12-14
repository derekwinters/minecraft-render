"""The animal pens (buildings/animal_farm.json, form animal_farm_pens, ward id animal_farm, plots
(0, 1) + (0, 2) + (0, 3)) as 3D files in the ward's world coordinates: Litematica, structure .nbt,
HTML viewer, OBJ, a placement note and a README, like armory_export.py / farmhouse_export.py.

    python scenes/modular-castle/animal_pen_export.py [OUT_DIR] [--copy-to DIR]

Writes, in OUT_DIR (default out/animal_pen_3d/):

    animal_pen.*                pens, fences, coop and the module's pad layer (grass, gravel lanes),
                                less any column the curtain stands in
    animal_pen_with_curtain.*   the same plus the curtain and towers within CONTEXT_REACH
    README.md

and copies the files to COPY_TO (default the project files folder) when that folder exists.
Animals are entities and are NOT in the files (the stand-in blocks are left out here).

Relocation (ward 3): the pens' position comes from wards/<ward>.json (plots of 'animal_farm'); the
plan constants PLOT_ORIGIN_X / PLOT_ORIGIN_Z / PASTE_Y in animal_pen_common.py must match (check_site()).
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.export import export            # noqa: E402
from blockrender.states import ENTITIES          # noqa: E402
from castlekit import Ward                       # noqa: E402
import animal_pen_common as C                    # noqa: E402

WARD = 'v10_ward'
BID = 'animal_farm'
STEM = 'animal_pen'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
COPY_TO = '/mnt/project-files/modular-castle/3d/animal-pen/'   # USER: where the files go
RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']


def sub(w, pos, entities=False):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos if entities or w.blocks[p].name not in ENTITIES}
    return out


def check_site(wd):
    """The ward's placement of the pens must agree with the plan's named site constants."""
    x0, _, z0, _ = wd.module_box(BID)
    X, Z = wd.xz(x0, z0)
    want = (C.PLOT_ORIGIN_X, C.PLOT_ORIGIN_Z)
    if (X, Z) != want or wd.world()['walk_y'] - 1 != C.PASTE_Y:
        raise ValueError(f'ward puts the pens at X {X}, Z {Z}, pad Y {wd.world()["walk_y"] - 1} but the plan '
                         f'(animal_pen_common.py) has {want}, Y {C.PASTE_Y}: update PLOT_ORIGIN_* / PASTE_Y')


def build(wd):
    """(world, mine, ctx, info, building): the pens plus the plot's pad layer (mine, with the animal
    stand-ins), the ring blocks near it (ctx), in the ward's design frame."""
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


def readme(wd, model, model_ctx, info):
    wk = wd.world()
    x0, x1, z0, z1 = wd.module_box(BID)
    (X0, Z0), (X1, Z1) = wd.xz(x0, z0), wd.xz(x1, z1)
    mn, mx, mc, xc = model.min, model.max, model_ctx.min, model_ctx.max
    size = lambda a, b: ' x '.join(str(b[i] - a[i] + 1) for i in (0, 1, 2))     # noqa: E731
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    wx = lambda v: wd.xz(x0 + v, z0)[0]                                          # noqa: E731
    wz = lambda v: wd.xz(x0, z0 + v)[1]                                          # noqa: E731
    pens = '\n'.join(
        f'| {p["key"]} | {p["n"]} | {p["box"][1] - p["box"][0] + 1} x {p["box"][3] - p["box"][2] + 1} | '
        f'X {wx(p["box"][0])}..{wx(p["box"][1])} | Z {wz(p["box"][2])}..{wz(p["box"][3])} | {p["grass"] / p["n"]:.1f} |'
        for p in info['pens'])
    v = info['vest']
    wy = wk['walk_y']
    return f'''# Animal pens as 3D files

A NEW DESIGN (proposal) for the v10 ward: option A of the animal pen plans (`animal_pen_plan_a.py`) on the 1 x 3 west
plot, plots (0, 1) + (0, 2) + (0, 3), chunks {X0 // 16},{Z0 // 16 + 2}..{Z0 // 16} (X {min(X0, X1)}..{max(X0, X1)},
Z {min(Z0, Z1)}..{max(Z0, Z1)}), walking level Y {wy}, ground (pad) top Y {wy - 1}, gate facing north.
+X east, -Z north, +Z south. The files show the build as it is in the game.

| File | What it is |
|---|---|
| `{STEM}_viewer.html` | 3D model for any web browser, phone friendly (drag, pinch, layer slider). Start here |
| `{STEM}.litematic` | Litematica schematic |
| `{STEM}.nbt` | Vanilla structure-block file |
| `{STEM}.obj` / `.mtl` | Plain 3D model |
| `{STEM}_placement.txt` | The numbers below, written by the exporter |
| `{STEM}_with_curtain.*` | The same plus the curtain wall and corner tower beside it, for context |

## Where it goes

| | Pens alone (with the module's pad layer) | With the curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (E-W x up x N-S) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks | {len(model.states):,} | {len(model_ctx.states):,} |

The plot itself starts at X {X0}, Z {Z0} (plot corner {X0}, {wy - 1}, {Z0}). The files start at X {mn[0]}: the two west columns and the two south rows of the plot are
the curtain wall and corner tower, which this file does not touch, so paste at the corner in the table, not at the plot corner.

## Pens (north to south from the gate)

| Pen | Animals | Interior | X | Z | Grass per animal |
|---|---|---|---|---|---|
{pens}

Total {sum(p["n"] for p in info["pens"])} animals. Every pen holds at most what its per-animal floor minimum allows (cramming rule).

## What is where (walking level Y {wy})

- **Border**: the 2 blocks round the whole plot are gravel and kept clear (the west and south borders run under the curtain wall and the
  corner tower; the tower's 2 x 2 notch at X {wx(2)}..{wx(3)}, Z {wz(44)}..{wz(45)} is empty).
- **Main gate**: 2-wide oak fence gate at X {wx(C.GATE_X[0])}..{wx(C.GATE_X[1])}, Z {wz(C.FENCE_N_Z)}, between two stone brick piers with lanterns. Inside, a 2-wide entry lane
  with a second 2-wide gate at X {wx(C.AIRLOCK_X)} (keep the main gate shut while it is open), then the 3 x 2 vestibule.
- **Service spot** 3 x 2 (X {wx(C.SERVICE[0])}..{wx(C.SERVICE[1])}, Z {wz(C.SERVICE[2])}..{wz(C.SERVICE[3])}): trough of 2 water cauldrons, barrel, chest, composter, hay bale.
- **Keeper spur**: 1 wide dirt path at X {wx(info["spur_x"])}, Z {wz(5)}..{wz(43)}. Each pen has a double-gate airlock: a 2 x 1 vestibule in its north-west corner,
  outer gate onto the spur ({", ".join(f"X {wx(q['outer'][0])}, Z {wz(q['outer'][1])}" for q in v)}), inner gate in the vestibule's south wall ({", ".join(f"X {wx(q['inner'][0])}, Z {wz(q['inner'][1])}" for q in v)}), not in line with it.
- **Fences**: a standard single oak fence (1.5 collision height stops jumping; no sill, not double height), single oak fence gates, lanterns on the corner posts. No fence inside the cow pen.
- **Troughs**: 2 water cauldrons per pen (one trough each). **Hay**: hay bales in the sheep and cow pens.
- **Shade**: slab and log pergolas (oak log posts 3 high, oak slab roof, 3 x 3) in the sheep and cow pens.
- **Chicken coop**: spruce hen house on four oak log stilts, spruce stair gable roof, two-block slab ramp to the pop hole, two nest-box hoppers
  feeding an egg chest on its north side, perches, composter and barrel as the seed feeder, gravel and coarse dirt dust bath.

## Not in the files

- **Animals** (entities): {", ".join(f"{p['key']} x{p['n']}" for p in info["pens"])}. Put them in by hand; the renders show stand-ins.
- Chests, barrels, hoppers and composters are empty; fill the composter with seeds and the barrel as you like.

## Loading

Litematica: copy `{STEM}.litematic` to `.minecraft/schematics/`, load it, set the placement origin to the paste corner above (rotation none, mirror none).
Structure block: put `{STEM}.nbt` in `<world>/generated/minecraft/structures/` and load it from a structure block outside the box.
If the curtain already stands, use the alone file (the with-curtain file overlaps the curtain). Java data version 3953.

## Materials (pens alone, including the pad layer)

| block | count |
|---|---|
{rows}

## Source

Form `castlekit/forms/animal_farm_pens.py` (KIND `animal_farm`), spec `buildings/animal_farm.json`, style entry `forms.animal_farm` in
`styles/greymantle.json`, placement `animal_farm` in `wards/v10_ward.json`; the layout comes from `animal_pen_plan_a.py` and `animal_pen_common.py`.
To move the pens to ward 3, change the plots of `animal_farm` in the ward file and `PLOT_ORIGIN_X / PLOT_ORIGIN_Z / PASTE_Y` in `animal_pen_common.py`.
'''


def export_all(wd, out, quiet=True):
    check_site(wd)
    w, mine, ctx, info, b = build(wd)
    pl = wd.placement()
    wk = wd.world()
    title = 'Animal pens (chickens, sheep, cows)'
    note = (f'{title}: {b.form_name} in style {wd.style.name}, {wd.summary()}. Walking level Y '
            f'{wk["walk_y"]}, plot pad top Y {wk["walk_y"] - 1}, gate facing {wk["facing"]}. Animals are not included.')
    os.makedirs(out, exist_ok=True)
    res = export(sub(w, mine), os.path.join(out, STEM), FORMATS, placement=pl, name=STEM,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    res2 = export(sub(w, mine | ctx), os.path.join(out, STEM + '_with_curtain'), FORMATS, placement=pl,
                  name=STEM + '_with_curtain', author=AUTHOR, title=title + ' with the curtain',
                  note=note + ' Curtain and tower alongside for context.', quiet=quiet)
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, res['model'], res2['model'], info))
    return res, res2, info, b, w


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'animal_pen_3d'))
    ap.add_argument('--copy-to', default=COPY_TO)
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    print(wd.summary())
    res, res2, info, b, w = export_all(wd, a.out)
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; with curtain '
          f'{len(res2["model"].states)}, corner {res2["model"].min}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    if a.copy_to and os.path.isdir(a.copy_to):
        for f in os.listdir(a.out):
            shutil.copy(os.path.join(a.out, f), a.copy_to)
        print('copied to', a.copy_to)
    return 0


if __name__ == '__main__':
    sys.exit(main())
