"""The two approved kit cottages (cottage_kit.py) as 3D files in the world's coordinates, through
the same pipeline and plot placement as ranch_export.py and farmhouse_export.py: Litematica,
structure .nbt, OBJ/MTL, HTML viewer, placement note and a README.

    python scenes/modular-castle/farmhouse_ranch/cottage_export.py [OUT_DIR] [--chunk CX CZ] [base a]

Writes OUT_DIR/<slug>/ (default OUT_DIR out/cottage_kit_3d; slug spruce or white-pale-oak):

    farmhouse_cottage_<s>.litematic / .nbt / .obj / .mtl / _viewer.html / _placement.txt
    README.md      paste corner, footprint, layout, stairs, materials, what to place by hand

The plot is wards/farmhouse_plot.json, set where ward 1 places the farmhouse (plot (3, 2), chunk
168, -12: cottage_kit.ward()), ground Y 93, door side facing north; --chunk moves it.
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
    wd = CK.ward()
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
    cel = info['cellar']
    by = {b['id']: b for b in cel['bays']}
    n_dbl = len(cel['columns'])
    n_gol = len(cel['coppers'])
    n_spine = len([q for q in cel['columns'] if q['kind'] == 'spine'])
    dx_, dy_, dz_ = next(c['barrel'] for c in cel['coppers'].values() if c['barrel'])
    nm = lambda b: b.replace('_', ' ')            # noqa: E731
    V = CK.VAULT
    return f'''# {D["name"]} (3D files)

An APPROVED kit design (Derek, Dec 2026: "Original and white are awesome I like both ... I
approve both designs for the kit"). Its twin, **{other}**, has the same plan in other
materials. The current farmhouse design stays as it is; these are the kit's cottages.

Exterior exactly as approved: {cap[0].lower()}; {cap[1].lower()}; {cap[2].lower()}.
Interior (PROPOSAL): {I["summary"]}.

## Footprint and where it goes

- Plot: ward 1 plot (3, 2), one 16 x 16 chunk (wards/v10_ward.json placement `farmhouse`; the
  plot itself is wards/farmhouse_plot.json), 2-block lane border, front (door side) facing
  {wk["facing"]} onto the lane to the lava house. Chunk {wk["chunk"][0]}, {wk["chunk"][1]}.
  The cellar runs under the whole plot, so on the east its ring wall and the room's outer
  column lie under the inner half of the curtain: dig them before the curtain's footing
  goes in (or under it, keeping the curtain's pad row).
- House 8 x 6: X {Xw(bx0)}..{Xw(bx1)}, Z {Zw(bz0)}..{Zw(bz1)}; full-width front porch 8 x 2:
  Z {Zw(pz0)}..{Zw(pz1)}. At least 2 blocks of grass all round inside the lane.
- Main floor **Y {Y(CK.F)}** (one step above the yard, Y {Y(0)}); upper floor **Y {Y(CK.UP)}**;
  ridge Y {Y(info["ridge"])}.
- **Basement** walking level **Y {Y(CK.B)}** (4 clear rows), under the WHOLE plot (house,
  porch, grass ring and lanes): walls X {Xw(cx0)}..{Xw(cx1)}, Z {Zw(cz0)}..{Zw(cz1)}, floor slab
  down to Y {Y(CK.LOW - 2)} (under the sunken strip and the bottom chests). Dig the whole
  chunk down to Y {Y(CK.LOW - 2)} before pasting; the yard's grass and the lanes' gravel
  (Y {Y(-1)}) stay on top of the cellar ceiling.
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

## Basement: all the storage, one room under the whole plot

Built like the stonemason vault (Derek, Dec 2026: "I want the big stonemason basement
everywhere"), by the same builder as the castle's other storage cellars (the golem house's
"one room" cellar, golem_house.u1_room, as castlekit's workshop vault builds it), in the
castle's own stone, the same in both designs. Underground the castle stone is fine; the
house above keeps its wood and brick. The cellar now runs under the whole 16 x 16 plot
(it was an 8 x 10 room under the house and porch with 15 double chests).

- **Materials** (the golem vaults' "deep vault" option, the ward style's vault roles):
  {nm(V["wall"])} walls on a {nm(V["wall_base"])} base course, {nm(V["floor"])} floor,
  a {nm(V["frame"])} frame band, {nm(V["trim"])} pillars and cornice, a {nm(V["floor_line"])}
  floor in the sunken strip, {nm(V["slab"])} floor and ceiling slabs, {nm(CK.VAULT_STAIRS)}
  on the cellar flight.
- **Vestibule**: the cellar stair (unchanged) runs down between two walls. At its foot
  (X {Xw(fx)}, Z {Zw(fz)}) **one iron door** (X {Xw(CK.IRON_DOOR[0])}) opens west into the
  storage room, with a polished blackstone button on each side (golems press only copper
  buttons, so they stay in).
- **One storage room** ({CK.ROOM[1] - CK.ROOM[0] + 1} x {CK.ROOM[3] - CK.ROOM[2] + 1} inside the
  ring, 4 clear rows, wrapped round the vestibule): **{n_dbl} double chests** and
  **{n_gol} copper golems**.
  - Wall runs, 3 high: double-chest columns along the west, back (south), east and front
    rings, a full-block spacer pillar between neighbouring columns and solid pillars in the
    corners. The bottom chest of each column sits one row down (Y {Y(CK.LOW)}) over a 1-wide
    sunken strip in front of the run. Two frames per column on the frame band (left = the
    floor-row chest, right = the one above), the bottom chest's on its front in the strip.
  - The stonemason's inner spine: a wall down the west half with the frame band on top and
    chests 2 high on both faces ({n_spine} double chests), a frame over each.
  - Back ring, crops and seeds ({len(by["back"]["items"])}): wheat, carrots, potatoes, beetroot,
    wheat seeds, beetroot seeds, pumpkin seeds, sugar, paper.
  - East ring, animal products: eggs, feathers, leather, wool, raw meat, raw chicken, and 3
    spare chests. Every other chest is spare (empty frames: label them in game).
- **Golem sorter**: one copper input chest with a copper golem beside it for each group of at
  most 9 double chests ({n_gol}: back, east, west and front rings, the two spine faces).
- **Drop** (the stonemason's deposit barrel): a barrel on the main floor (X {Xw(dx_)},
  Z {Zw(dz_)}, under the main stair's third step, beside the crafting table) with a wheat
  frame on its lid; a hopper column through the floor feeds the crops' copper chest below.
  The other copper chests sit under the porch, the walls, the furniture or the approved yard,
  so for them you carry it down and drop it in.
- **Compost bay** in the front-east corner: two composters fed by surplus barrels, both
  emptying through hoppers into one bone meal chest.
- **Tool and feed store** beside it on the east ring: a tool barrel (shears) under a feed
  barrel (wheat), a 2-high hay stack, and tool racks of item frames over them (axe, shovel,
  pickaxe, hoe). Barrels, so the golems leave them alone.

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
