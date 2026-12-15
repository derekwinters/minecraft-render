"""The three farmhouse concepts (ranches A and B, story-and-a-half C) as 3D files in the
world's coordinates (the same pipeline and plot placement as farmhouse_export.py for the
current farmhouse):
Litematica, structure .nbt, OBJ/MTL, HTML viewer, placement note and a README.

    python scenes/modular-castle/farmhouse_ranch/ranch_export.py [OUT_DIR] [--chunk CX CZ] [a|b|c ...]

Writes OUT_DIR/concept_<c>/ (default OUT_DIR out/farmhouse_ranch_3d):

    farmhouse_ranch_<c>.litematic / .nbt / .obj / .mtl / _viewer.html / _placement.txt
    README.md      paste corner, footprint, materials, what to place by hand

The plot is wards/farmhouse_plot.json (the current farmhouse's standalone plot, unchanged):
module frame (standalone plot module, not in ward 1; no world site set), ground Y 93, door side facing north; --chunk moves it.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ranch_kit as K                            # noqa: E402
import concept_a                                 # noqa: E402
import concept_b                                 # noqa: E402
import concept_c                                 # noqa: E402
from blockrender.export import export            # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONCEPTS = {'a': concept_a, 'b': concept_b, 'c': concept_c}


def with_chunk(chunk):
    wd = K.ward()
    if chunk:
        wd.data['world']['chunk'] = list(chunk)
    return wd


def readme(key, wd, info, model, stem):
    wk = wd.world()
    mn, mx = model.min, model.max
    size = ' x '.join(str(mx[i] - mn[i] + 1) for i in (0, 1, 2))
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    ent = '\n'.join(f'- {k}: {v}' for k, v in sorted(model.unmapped.items()))
    X = lambda x: wd.xz(x, 0)[0]                  # noqa: E731
    Z = lambda z: wd.xz(0, z)[1]                  # noqa: E731
    Y = lambda y: y + wk['walk_y']                # noqa: E731
    fx0, fx1, fz0, fz1 = info['footprint']
    tr = info['treads']
    lx, lz = info['landing']
    desc = CONCEPTS[key].__doc__.split('\n\n')[1].replace('\n', ' ')
    mat = CONCEPTS[key].__doc__.split('\n\n')[2].replace('\n', ' ')
    upper, inside = '', ''
    if 'up_treads' in info:
        ut = info['up_treads']
        ux, uz = info['up_landing']
        upper = (f'\n- **Upper floor** (bedrooms in the roof storey) walking level **Y {Y(info["up"])}**; '
                 f'the floor is 2 thick (Y {Y(info["up"] - 2)}..{Y(info["up"] - 1)}).')
        inside = (f'The inside stair: 6 steps up the middle of the house (row Z {Z(ut[0][2])}), from '
                  f'X {X(ut[0][0])} at the main level (Y {Y(K.FLOOR)}) climbing east to the upper landing '
                  f'(X {X(ux)}, Z {Z(uz)}, Y {Y(info["up"])}), solid under every step, 3 clear rows over '
                  f'each, boxed in by the two bedroom walls upstairs, a door from the landing to each '
                  f'bedroom.\n\n')
    return f'''# {info["title"]} (3D files)

A PROPOSAL: one of three alternatives to the current farmhouse (which is not changed):
two single-storey ranches (A, B) and a story-and-a-half farmhouse (C). Same plot as the
current farmhouse: one standalone 16 x 16 chunk with a 2-block gravel lane border. Front (door side) faces north.

{desc}

{mat}

## Footprint and where it goes

- House and porch inside the plot's 12 x 12 usable area: X {X(fx0)}..{X(fx1)}, Z {Z(fz0)}..{Z(fz1)}
  (default placement). Only roof eaves or beam ends reach over the lane, from Y {Y(4)} up,
  so the lane stays clear to walk.
- Main level walking level **Y {Y(K.FLOOR)}** (one step above the yard, Y {Y(0)}), wall head
  Y {Y(K.WALL_TOP)}, ridge Y {Y(info["ridge"] - 1)}.{upper}
- **Basement** under the whole 12 x 12, walking level **Y {Y(K.B)}**, its floor slab down to
  Y {Y(K.B - 2)}: dig the 12 x 12 down to Y {Y(K.B - 2)} before pasting.
- Model box: {size} (east-west x up x north-south); {len(model.states):,} blocks.
- **Paste corner (minimum X, Y, Z): X {mn[0]}, Y {mn[1]}, Z {mn[2]}** = chunk
  {wk["chunk"][0]}, {wk["chunk"][1]}.

| File | What it is |
|------|------------|
| `{stem}_viewer.html` | 3D model for any web browser, with a layer slider. Start here. |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{stem}_placement.txt` | The numbers, written by the exporter |

## Stairs, no ladders

{inside}The cellar stair: one straight stair of 6 steps along the east wall (X {X(tr[0][0])}), from the basement hall
(foot at Z {Z(tr[0][2] - 1)}, Y {Y(K.B)}) up toward the back to the main-level landing
(X {X(lx)}, Z {Z(lz)}, Y {Y(K.FLOOR)}); solid under every step, 3 clear rows over each, a
fence rail round the open well upstairs.

## Basement: all the storage

The same program as the current farmhouse's basement: two closed copper-golem sorting cells
(crops and seeds; eggs, feathers, leather, wool and meat), each with a copper input chest in
the partition (glass over it), an iron door with a button on each side, a golem and 7
labelled chests; in the hall in front of them the seed and tool store (seed chests and
barrels, the tool chest, tool racks of item frames), the compost bay (two composters into
one bone meal chest) and the feed store (hay, wheat and bone meal barrels).

## Not in the files (place by hand)

{ent}

## Materials (including the ground layer)

| block | count |
|---|---|
{rows}

## Source

`scenes/modular-castle/farmhouse_ranch/` ({CONCEPTS[key].__name__}.py, ranch_kit.py); plot
`wards/farmhouse_plot.json`. Every dimension is a named constant with its source; the layout
and materials are a PROPOSAL (ESTIMATE). Copper chests and golems need Minecraft 1.21.9+.
'''


def export_concept(key, out, chunk=None, quiet=True):
    wd = with_chunk(tuple(chunk) if chunk else None)
    w, wd, c, info, mine = K.assemble(CONCEPTS[key].build, wd)
    wk = wd.world()
    stem = f'farmhouse_ranch_{key}'
    d = os.path.join(out, f'concept_{key}')
    os.makedirs(d, exist_ok=True)
    note = (f'{info["title"]} (PROPOSAL), farmhouse plot at chunk {wk["chunk"][0]}, '
            f'{wk["chunk"][1]}, ground Y {wk["walk_y"]}, main level Y {wk["walk_y"] + K.FLOOR}, '
            f'door facing {wk["facing"]}.')
    res = export(K.sub(w, mine), os.path.join(d, stem), FORMATS, placement=wd.placement(),
                 name=stem, author=AUTHOR, title=info['title'], note=note, quiet=quiet)
    with open(os.path.join(d, 'README.md'), 'w') as f:
        f.write(readme(key, wd, info, res['model'], stem))
    return res, info, wd, mine, d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('args', nargs='*', help='OUT_DIR and/or concept keys a, b, c')
    ap.add_argument('--chunk', nargs=2, type=int, metavar=('CX', 'CZ'))
    a = ap.parse_args(argv)
    keys = [x for x in a.args if x in CONCEPTS] or ['a', 'b', 'c']
    outs = [x for x in a.args if x not in CONCEPTS]
    out = outs[0] if outs else os.path.join('out', 'farmhouse_ranch_3d')
    for k in keys:
        res, info, wd, mine, d = export_concept(k, out, a.chunk)
        m = res['model']
        print(f'{info["title"]}: {len(m.states)} blocks ({len(mine)} in the world), paste corner '
              f'{m.min}, box {m.min}..{m.max} -> {d}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
