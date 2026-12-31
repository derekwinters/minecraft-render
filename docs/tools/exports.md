# Exports

`blockrender/export.py` writes the same `World` a scene renders as files you
can load in Minecraft Java Edition or open in a browser, so a design can be
pasted or followed layer by layer instead of read off a picture.

| Format | File | Use |
|---|---|---|
| `litematic` | `<name>.litematic` | Litematica schematic (one region) |
| `nbt` | `<name>.nbt` | vanilla structure-block file; split into `_tile_i_j_k.nbt` pieces when the build is larger than 48 x 48 x 48 |
| `html` | `<name>_viewer.html` | browser 3D viewer (below) |
| `obj` | `<name>.obj` + `.mtl` | flat-coloured mesh for Blender and other 3D tools |
| `json` | `<name>_blocks.json` | block snapshot: one `[X, Y, Z, id, state]` per line, sorted, for diffs and tests (not loadable in game) |

Every export also writes `<name>_placement.txt` with the world box and the
corner to paste at. The default formats are `litematic`, `nbt` and `html`.

## From a scene

```python
from blockrender.export import export, Placement

export(w, 'out/hut', formats=('litematic', 'nbt', 'html'),
       placement=Placement(offset=(2600, 63, -230)), name='hut')
```

`export(...)` returns a dict with the model, the written files and the
structure tiles. Other arguments: `title=` (viewer title), `note=` (written
into the schematic description and shown in the viewer), `author=`,
`data_version=`, `fallback=` and `include_air=`.

## From the command line

```
python -m blockrender.export scenes/<style>/<scene>.py --world build \
    --offset 2600,63,-230 --formats litematic,nbt,html,obj --out out/hut
python -m blockrender.export --info out/hut.litematic      # decode and list a file
```

The CLI runs the scene file without its `__main__` block and exports a
`World` it defines. `--world` names a `World` variable, or a function that
returns a `World` (or a tuple whose first item is one); by default it takes
the first `build()` or `World` it finds. Other options: `--rotate`,
`--mirror-x`, `--name`, `--author`, `--data-version`, `--fallback`,
`--no-air` (leave air out of the `.nbt`). `--info` decodes a `.litematic`,
`.nbt` or `_blocks.json` and prints a summary.

## World coordinates

Minecraft uses +X = east, +Y = up, +Z = south.
`Placement(offset, rotate=0, mirror_x=False)` maps library coordinates to
the world: mirror x (optional), then `rotate` quarter turns clockwise seen
from above, then add `offset`. Facing, wall, axis, hinge and stair corners
turn with the blocks. All files are written in world coordinates, so the
schematic origin is the world corner (minimum X, Y, Z) to paste at.

## Block states

`blockrender/states.py` maps library names to Minecraft ids and turns the
library's properties into block states:

- stairs facing, half and shape (corners by Minecraft's rule) and slab type;
- doors: the library's `facing` is the side the panel is on, Minecraft's is
  the opposite side, and the hinge is worked out from the side the door
  swings to;
- wall torches, wall banners, ladders, levers and buttons (Minecraft facing
  points away from the wall), lanterns, beds, chests and trapdoors;
- wall, pane, iron bar and fence connections computed from the neighbours,
  because Litematica pastes states as they are stored;
- rails (`axis` x or z) as `shape` east_west or north_south.

Entities (animals, armour stands, item frames, minecarts) and library-only decor are
left out of the `.litematic`, `.nbt`, `.obj` and block snapshot and listed in
the placement note; `fallback='minecraft:...'` substitutes a block instead.
The browser viewer still shows them (below), marked "place by hand".
A minecart (`minecart`, `chest_minecart`) stands on a rail along its own
`axis`, which the stills draw under it and the files hold in its cell; only
the cart itself is placed by hand (`rail=False`: a cart on the bare floor).

## Data version

Files carry Java data version 3953 (1.21) by default; newer games upgrade
them on load. Pass `data_version=` or `--data-version` to change it.

## Browser viewer

`<name>_viewer.html` is one self-contained file that needs no network:
orbit, zoom and pan; a layer slider with "this layer only"; block type and
world X/Y/Z on hover; a compass and chunk lines; a material list per
layer and for the whole build; and a Flip toggle that shows the build
mirrored east-west (below).

The viewer also draws what the stills show but no vanilla block can hold:
entities (armour stands, item frames, animals, villagers, copper golems, minecarts) and
library-only decor (log piles, chopping blocks, potion bottles). Each is a
few boxes following its library shape (`hand_boxes()` in
`blockrender/export.py`, which shares part tables with
`blockrender/shapes.py`), textured from the palette. They are not counted as
blocks or put on the material list; a separate "Place by hand (entities /
non-vanilla decor)" list counts them per layer and for the whole build, and
hovering one says it is placed by hand. The box size and paste corner stay
those of the files; if such an item lies outside that box (an armour stand
on an otherwise empty top layer), only the layer slider's range grows to
reach it. `Model.extras` holds them (position -> library name); the files
never do.

A "Grid lines on blocks (G)" checkbox under "this layer only" draws thin
dark lines along every block's edges on each visible face, so blocks can
be told apart and counted; it is off by default, as the build reads as in
the game without them. The `G` key toggles it too, and in the compact
(phone and narrow-pane) layout a **Grid** button sits in the always-visible
bar beside **Controls**. The lines keep about the same width on screen,
fade where blocks are drawn too small to count and fade with layers
ghosted by "this layer only"; sprites (a campfire's fire) and hover
picking ignore them. The choice is remembered in the browser
(`localStorage`) where it allows that.

When a build has any such items, a "Show hand-placed items (entities,
decor)" checkbox sits under "this layer only", checked by default.
Unchecking it hides them from the view and from hover and click picking;
the "Place by hand" list stays, greyed out.

A "Flip (mirror east–west)" button under the camera buttons (key: F) shows
the build mirrored left to right, to build it flipped. It mirrors across the
middle of the box along world X, east <-> west (x -> size X - 1 - x, so the
box and paste corner stay the same); X is the axis that runs left to right
across the default view from the north. Everything the viewer shows follows
the mirror image: the blocks, the layer view and material lists, the
hand-placed items, hover and click info, and the world X/Y/Z given there.
Block states are mirrored as Minecraft's mirror does it
(`mirror_x_props()` in `blockrender/export.py`; the data's `mprops` per
palette entry): facings and rail shapes east <-> west, stair corners
(`inner_`/`outer_`), door `hinge` and chest `type` left <-> right, the east
and west sides of walls, panes, fences and vines swapped, and `rotation`
(0-15) r -> (16 - r) % 16; axes stay. The compass, chunk lines and the
"From north / east / south / west" buttons stay true to the world, and the
camera stays where it is. Flip is off when the page opens and is not saved.
Only the viewer flips: the pictures, `.litematic`, `.nbt`, `.obj` and block
snapshot are not mirrored (for mirrored files, export with
`Placement(mirror_x=True)` or `--mirror-x`).

Another page can show builds in the viewer without reloading it, as the
docs site's [live Mason editor](../mason/editor.md) does: a viewer page
written with no data waits, and `window.viewer.load(data)` shows the data
`_viewer_data()` makes. The first build frames the camera; each later one
keeps the camera, and the layer slider stays at the top if it was there.
The data's `atlas` may be `{png: base64, cols, rows}` or `{url, cols,
rows}`; the same atlas is loaded once. `_viewer_data(model, title, note,
looks=table)` takes each block's colours and tiles from an
`export.viewer_looks()` table in place of the textures, so it needs
neither numpy nor Pillow.

## Reproducible files

The same world gives the same bytes. NBT files are gzip with `mtime=0`, and
the `.litematic` creation and modification times come from
`SOURCE_DATE_EPOCH` (seconds) when it is set, else 0, never from the clock
([Render CLI, Determinism](render-cli.md#determinism)).

NBT is written with the standard library (`blockrender/nbt.py`); the tests
in `tests/` decode the files again (`python -m unittest discover -s tests`).
