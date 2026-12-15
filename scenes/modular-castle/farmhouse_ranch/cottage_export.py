"""The two approved kit cottages (cottage_kit.py) as 3D files in the world's coordinates, through
the same pipeline and plot placement as ranch_export.py and farmhouse_export.py: Litematica,
structure .nbt, OBJ/MTL, HTML viewer, placement note and a README.

    python scenes/modular-castle/farmhouse_ranch/cottage_export.py [OUT_DIR] [--chunk CX CZ] [base a]

Writes OUT_DIR/<slug>/ (default OUT_DIR out/cottage_kit_3d; slug spruce or white-pale-oak):

    farmhouse_cottage_<s>.litematic / .nbt / .obj / .mtl / _viewer.html / _placement.txt
    README.md      paste corner, footprint, layout, stairs, materials, what to place by hand

The plot is wards/farmhouse_plot.json (unchanged): module frame (standalone plot module, not in ward 1; no world site set), ground Y 93, door
side facing north; --chunk moves it.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cottage_kit as CK                         # noqa: E402
import exterior_kit as X                         # noqa: E402
import ranch_kit as K                            # noqa: E402
from blockrender.export import export            # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'


def stem_of(key):
    return 'farmhouse_cottage_' + CK.DESIGNS[key]['slug'].replace('-', '_')


def with_chunk(chunk):
    wd = K.ward()
    if chunk:
        wd.data['world']['chunk'] = list(chunk)
    return wd


def readme(key, wd, info, model, stem):
    import cottage_palettes as CP
    wk = wd.world()
    mn, mx = model.min, model.max
    size = ' x '.join(str(mx[i] - mn[i] + 1) for i in (0, 1, 2))
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    ent = '\n'.join(f'- {k}: {v}' for k, v in sorted(model.unmapped.items()))
    Xw = lambda x: wd.xz(x, 0)[0]                 # noqa: E731
    Zw = lambda z: wd.xz(0, z)[1]                 # noqa: E731
    Y = lambda y: y + wk['walk_y']                # noqa: E731
    D, I = info['design'], info['interior']
    cap = CP.OPTIONS[key][2]
    bx0, bx1, bz0, bz1 = CK.BODY
    px0, px1, pz0, pz1 = CK.S.D1_PORCH
    cx0, cx1, cz0, cz1 = CK.CELLAR
    ut, ct = info['up_treads'], info['treads']
    ulx, ulz = info['up_landing']
    fx, fz = info['foot']
    other = [d['name'] for k, d in CK.DESIGNS.items() if k != key][0]
    cr, an = CK.BAYS
    n_dbl = len(info['cellar']['columns'])
    nm = lambda b: b.replace('_', ' ')            # noqa: E731
    V = CK.VAULT
    return f'''# {D["name"]} (3D files)

An APPROVED kit design (Derek, Dec 2026: "Original and white are awesome I like both ... I
approve both designs for the kit"). Its twin, **{other}**, has the same plan in other
materials. The current farmhouse design stays as it is; these are the kit's cottages.

Exterior exactly as approved: {cap[0].lower()}; {cap[1].lower()}; {cap[2].lower()}.
Interior (PROPOSAL): {I["summary"]}.

## Footprint and where it goes

- Plot: one standalone 16 x 16 chunk (wards/farmhouse_plot.json), 2-block lane border, front
  (door side) facing {wk["facing"]}. Default chunk {wk["chunk"][0]}, {wk["chunk"][1]}.
- House 8 x 6: X {Xw(bx0)}..{Xw(bx1)}, Z {Zw(bz0)}..{Zw(bz1)}; full-width front porch 8 x 2:
  Z {Zw(pz0)}..{Zw(pz1)}. At least 2 blocks of grass all round inside the lane.
- Main floor **Y {Y(CK.F)}** (one step above the yard, Y {Y(0)}); upper floor **Y {Y(CK.UP)}**;
  ridge Y {Y(info["ridge"])}.
- **Basement** walking level **Y {Y(CK.B)}** (4 clear rows), under the house, the porch and the
  grass ring: walls X {Xw(cx0)}..{Xw(cx1)}, Z {Zw(cz0)}..{Zw(cz1)}, floor slab down to
  Y {Y(CK.LOW - 2)} (under the sunken strip and the bottom chests). Dig that box down to
  Y {Y(CK.LOW - 2)} before pasting; the yard's grass (Y {Y(-1)})
  stays on top of the cellar ceiling. The lanes are not touched.
- Model box: {size} (east-west x up x north-south); {len(model.states):,} blocks.
- **Paste corner (minimum X, Y, Z): X {mn[0]}, Y {mn[1]}, Z {mn[2]}**.

| File | What it is |
|------|------------|
| `{stem}_viewer.html` | 3D model for any web browser, with a layer slider. Start here. |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{stem}_placement.txt` | The numbers, written by the exporter |

## Layout

- **Main floor** (6 x 4 inside): the front and back doors line up, with a rug runner between
  them. West of it the kitchen along the front wall (a water cauldron as the sink under the
  window, smoker, furnace; the crafting table tucked under the stair) and the dining table
  with three chairs. East of it the hearth (a campfire in the chimney's base, a brick breast
  in front) and the railed well of the cellar stair. No storage on this floor.
- **Upper floor** (the half storey): three beds end to end along the front wall, their heads
  under the two dormers (the knee wall behind each dormer window is opened into a little
  alcove with flowers); a bedside table, a rug, a bookshelf and a rail along the stair well.
- **Basement**: all the storage (below).

## Stairs, no ladders

- **Main stair**: 5 steps along the back wall (Z {Zw(ut[0][2])}), from X {Xw(ut[0][0])} beside the
  dining table (Y {Y(CK.F)}) climbing east to the upper landing (X {Xw(ulx)}, Z {Zw(ulz)},
  Y {Y(CK.UP)}). Open underneath: the back door passage runs under its 4th step (3 clear
  rows). 3 clear rows over every step.
- **Cellar stair**: 7 steps down the east column (X {Xw(ct[0][0])}): the top step (Z {Zw(ct[-1][2])})
  is flush with the main floor under the upper landing, reached from beside the hearth; it
  runs down toward the front, under the front wall and porch, to the vestibule and its iron door
  (foot at Z {Zw(fz)}, Y {Y(CK.B)}). Solid under every step, 3 clear rows over each, the open
  well railed by a fence, the chimney breast and the stack.

## Basement: all the storage, one room

Built like the castle's other storage cellars (Derek: "Basement storage should look [like
the] others. One section, not two, with the iron door entrance. Double chests along the
walls"; then "That doesn't look like the other basements"): the golem house's "one room"
cellar (golem_house.u1_room, the same model as the stonemason's vault), in the castle's
own stone, the same in both designs. Underground the castle stone is fine; the house above
keeps its wood and brick.

- **Materials** (the golem vaults' "deep vault" option, the ward style's vault roles):
  {nm(V["wall"])} walls on a {nm(V["wall_base"])} base course, {nm(V["floor"])} floor,
  a {nm(V["frame"])} frame band, {nm(V["trim"])} pillars and cornice, a {nm(V["floor_line"])}
  floor in the sunken strip, {nm(V["slab"])} floor and ceiling slabs, {nm(CK.VAULT_STAIRS)}
  on the cellar flight.
- **Vestibule**: the cellar stair runs down along the east wall behind a 1-thick wall. At its
  foot (X {Xw(fx)}, Z {Zw(fz)}) **one iron door** (X {Xw(CK.IRON_DOOR[0])}) opens west into
  the storage room, with a polished blackstone button on each side (golems press only copper
  buttons, so they stay in).
- **One storage room** ({CK.ROOM[1] - CK.ROOM[0] + 1} x {CK.ROOM[3] - CK.ROOM[2] + 1} inside, 4 clear rows):
  **{n_dbl} double chests, 3 high**, in columns along the two long walls, a full-block spacer
  pillar between neighbouring columns and solid pillars in the corners, so no chest wraps a
  corner. The bottom chest of each column sits one row down (Y {Y(CK.LOW)}) over a 1-wide
  sunken strip in front of the run: a golem in the strip reaches the bottom two chests, a
  golem on the floor the top two. Each chest is labelled by an item frame: the two upper ones
  on the frame band over the column (left frame = lower chest, right frame = upper chest),
  the bottom one on its front in the strip.
  - West wall, crops and seeds ({len(cr["items"])}, 3 columns): wheat, carrots, potatoes,
    beetroot, wheat seeds, beetroot seeds, pumpkin seeds, sugar, paper.
  - East wall, animal products ({len(an["items"])}, 2 columns): eggs, feathers, leather, wool,
    raw meat, raw chicken.
- **Golem sorter**: a copper input chest for each wall, with a copper golem beside it (2 of
  each): the crops chest on the floor at the front of the room, the animal-products chest in
  the vestibule wall beside the door with glass over it (as the farmhouse's input chests).
  No hopper column feeds them (the castle's golem cellars have a drop room above; here the
  house's rooms are above), so you carry the harvest down and drop it in.
- **Compost bay** on the front wall: two composters fed by surplus barrels, both emptying
  through hoppers into one bone meal chest.
- **Tool and feed store** on the back wall: a tool barrel (shears) under a feed barrel
  (wheat), a 2-high hay stack, and tool racks of item frames over them (axe, shovel, pickaxe,
  hoe). Barrels, so the golems leave them alone.
- Changed from the first one-room version: castle stone instead of cottage materials, chests
  3 high with spacer pillars over a sunken strip (15 double chests instead of 14), the back
  wall's two chests folded into the crops wall, the tool and feed store moved from the back
  corners onto the back wall, the bone meal feed barrel dropped (the compost chest is next
  to it).

## Not in the files (place by hand)

{ent}

Copper chests and copper golems need Minecraft 1.21.9+; pale oak needs 1.21.4+.

## Materials (including the ground layer)

| block | count |
|---|---|
{rows}

## Source

`scenes/modular-castle/farmhouse_ranch/` (cottage_kit.py, cottage_palettes.py,
exterior_studies.py design1); plot `wards/farmhouse_plot.json`. Every dimension is a named
constant with its source; the interior and basement layout is a PROPOSAL.
'''


def export_design(key, out, chunk=None, quiet=True):
    wd = with_chunk(tuple(chunk) if chunk else None)
    w, wd, c, info, mine = CK.assemble(key, wd)
    wk = wd.world()
    stem = stem_of(key)
    d = os.path.join(out, CK.DESIGNS[key]['slug'])
    os.makedirs(d, exist_ok=True)
    note = (f'{info["design"]["name"]} (approved kit design; interior PROPOSAL), farmhouse plot '
            f'at chunk {wk["chunk"][0]}, {wk["chunk"][1]}, ground Y {wk["walk_y"]}, main floor '
            f'Y {wk["walk_y"] + CK.F}, basement Y {wk["walk_y"] + CK.B}, door facing {wk["facing"]}.')
    res = export(X.sub(w, mine), os.path.join(d, stem), FORMATS, placement=wd.placement(),
                 name=stem, author=AUTHOR, title=info['design']['name'], note=note, quiet=quiet)
    with open(os.path.join(d, 'README.md'), 'w') as f:
        f.write(readme(key, wd, info, res['model'], stem))
    return res, info, wd, mine, d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('args', nargs='*', help='OUT_DIR and/or design keys base, a')
    ap.add_argument('--chunk', nargs=2, type=int, metavar=('CX', 'CZ'))
    a = ap.parse_args(argv)
    keys = [x for x in a.args if x in CK.DESIGNS] or list(CK.DESIGNS)
    outs = [x for x in a.args if x not in CK.DESIGNS]
    out = outs[0] if outs else os.path.join('out', 'cottage_kit_3d')
    for k in keys:
        res, info, wd, mine, d = export_design(k, out, a.chunk)
        m = res['model']
        print(f'{info["design"]["name"]}: {len(m.states)} blocks ({len(mine)} in the world), paste '
              f'corner {m.min}, box {m.min}..{m.max} -> {d}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
