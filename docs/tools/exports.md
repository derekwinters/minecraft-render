# Exports

`blockrender/export.py` writes the same `World` a scene renders as files you
can load in Minecraft Java Edition, Bedrock Edition (including Realms) or open
in a browser, so a design can be pasted or followed layer by layer instead of
read off a picture.

| Format | File | Use |
|---|---|---|
| `litematic` | `<name>.litematic` | Litematica schematic (one region) |
| `nbt` | `<name>.nbt` | vanilla structure-block file; split into `_tile_i_j_k.nbt` pieces when the build is larger than 48 x 48 x 48 |
| `mcstructure` | `<name>.mcstructure` | Bedrock Edition structure file ([Bedrock](#bedrock)); split into `_tile_i_j_k.mcstructure` pieces when the build is larger than 64 x 384 x 64 |
| `mcpack` | `<name>_bedrock.mcpack` | Bedrock behaviour pack holding the `.mcstructure` file(s), for `/structure load` in a world or Realm (writes the `.mcstructure` too) |
| `html` | `<name>_viewer.html` | browser 3D viewer (below) |
| `obj` | `<name>.obj` + `.mtl` | flat-coloured mesh for Blender and other 3D tools |
| `json` | `<name>_blocks.json` | block snapshot: one `[X, Y, Z, id, state]` per line, sorted, for diffs and tests (not loadable in game) |

Every export also writes `<name>_placement.txt` with the world box and the
corner to paste at. The default formats are `litematic`, `nbt`, `mcstructure`,
`mcpack` and `html`.

An export that writes a `.litematic` or `.nbt` writes the Bedrock
`.mcstructure` and `_bedrock.mcpack` too, even when `formats=` leaves them
out, so every build that can be pasted in Java can be loaded in Bedrock.
To leave them out, pass `bedrock=False` (CLI: `--no-bedrock`; Mason sidecar:
`bedrock = false`). A build that shares a wall with one already standing
needs no opt-out: its `void=` cells are void in the `.mcstructure` as in the
`.nbt`, so `/structure load` keeps that wall.

## From a scene

```python
from blockrender.export import export, Placement

export(w, 'out/hut', formats=('litematic', 'nbt', 'html'),
       placement=Placement(offset=(2600, 63, -230)), name='hut')
```

`export(...)` returns a dict with the model, the written files, the
structure tiles (`tiles` for the `.nbt`, `bedrock_tiles` for the
`.mcstructure`) and `bedrock_issues`, the Bedrock substitutions with their
counts. Other arguments: `title=` (viewer title), `note=` (written
into the schematic description and shown in the viewer), `author=`,
`data_version=`, `fallback=`, `include_air=`, `void=`, `bedrock=` and
`site=` ([The site's ground](#the-sites-ground)).

`void=` lists library-frame positions the build does not own, such as a
neighbour's wall that falls inside the export box. The ones the build leaves
empty are written as `structure_void` in the `.nbt` and as void (-1) in the
`.mcstructure`, so a structure block or `/structure load`
paste keeps what stands there instead of clearing it. A `.litematic` can only
hold them as air, so the placement note tells Litematica users to paste with
the replace behaviour set to "None".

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
`--no-air` (leave air out of the `.nbt` and `.mcstructure`), `--no-bedrock`
(no `.mcstructure` or `.mcpack` beside the Java files). `--info` decodes a
`.litematic`, `.nbt`, `.mcstructure` or `_blocks.json` and prints a summary.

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
- leaves with `persistent=true` (Bedrock: `persistent_bit`), as if placed by
  hand, so pasted leaves away from logs never decay.
- rails (`axis` x or z) as `shape` east_west or north_south.

Entities (animals, armour stands, item frames, minecarts) and library-only decor are
left out of the `.litematic`, `.nbt`, `.obj` and block snapshot and listed in
the placement note; `fallback='minecraft:...'` substitutes a block instead.
The browser viewer still shows them (below), marked "place by hand".
A minecart (`minecart`, `chest_minecart`) stands on a rail along its own
`axis`, which the stills draw under it and the files hold in its cell; only
the cart itself is placed by hand (`rail=False`: a cart on the bare floor).

## Bedrock

The `mcstructure` format writes the build for Minecraft Bedrock Edition and
Bedrock Realms. It is a structure file as the game's own
structure block exports it: uncompressed little-endian NBT (`nbt.write(...,
little=True)`), `format_version` 1, the `size`, the `structure_world_origin`
(the world corner, as in the other files), and under `structure` two layers of
block indices (x slowest, z fastest: index = (x * size_y + y) * size_z + z),
an empty entity list and the palette. Every palette entry is a Bedrock block
name, its states and the version 18168865. Format version 1 is the one every
Bedrock release and Structura read; newer games load it and save it as
version 2.

Cells with no block are air, as in the `.nbt`, so pasting clears the box;
`include_air=False` (`--no-air`) writes them as void (-1) instead, which keeps
what is already there; `void=` cells are always void. Air is always palette entry 0. A waterlogged block
(a waterlogged trapdoor) gets water in the second layer; every other cell of
that layer is void, as in the game's own files.

### Java to Bedrock blocks

`blockrender/bedrock.py` turns the Java id and state the library's
`states.py` gives each block into its Bedrock name and states, with the
table in `blockrender/bedrock_blocks.json`. The table is made from
PrismarineJS minecraft-data (commit `0472b89`, recorded in the table):
`bedrock/1.26.30/blocksJ2B.json` maps every Java state to its Bedrock state,
and `bedrock/1.26.70/blockStates.json`, the newest Bedrock release there,
adds the states Bedrock gained since (stair `minecraft:corner`, fence and
pane `minecraft:connection_*`), filled from the Java property with the same
meaning; the stair and fence cases were checked against GeyserMC's mappings
for Bedrock 1.26.70. `pc/1.21.11/blocks.json` gives the Java defaults for
properties the library leaves out. Most differences are names and state
names: stairs `weirdo_direction` and `upside_down_bit`, slabs
`minecraft:vertical_half` and `*_double_slab`, walls
`wall_connection_type_*` and `wall_post_bit`, doors (`wooden_door`,
`minecraft:cardinal_direction` turned a quarter from Java's facing,
`upper_block_bit`, `door_hinge_bit`), trapdoors `direction`, wall torches
as `torch` with `torch_facing_direction`, logs `pillar_axis`, beds `bed`
with `direction`, chests and furnaces `minecraft:cardinal_direction`
(`lit_furnace` when lit), barrels, ladders and hoppers `facing_direction`,
water and lava `liquid_depth`. Buttons, levers and vines, where two Java
properties make one Bedrock state, are stored state by state.

Poplar (Java 26.3, Bedrock 26.50) is newer than blocksJ2B, so the table
makes the poplar wood set from pale oak's rows with the names swapped
(`DERIVED_WOODS` in `bedrock_table.py`), for every poplar block that
`bedrock/1.26.70/blockStates.json` lists: `poplar_log` (`pillar_axis`),
`stripped_poplar_log`, `poplar_wood`, `poplar_planks`, stairs, slabs,
doors, fences and the rest, `poplar_sapling` (`age_bit`) and the three leaf
colours `red_poplar_leaves`, `orange_poplar_leaves` and
`yellow_poplar_leaves` (`persistent_bit`). minecraft-data has no Java 26.3
yet (`pc` stops at 26.1), so the Java ids are taken to be the Bedrock names,
as for every wood set since 1.20: the library's `poplar_leaves_<colour>`
blocks are exported as `<colour>_poplar_leaves` in Java and Bedrock alike.

What Bedrock keeps in block entities goes into `block_position_data`: bed
colours (`color`), banner colours (`Base`) and the plant in a flower pot
(`PlantBlock`). Chest contents and sign text are not exported (nor in the
`.nbt`).

A block with no Bedrock block never stops an export. Red terracotta stairs
become granite stairs (`bedrock.SUBSTITUTES`); any other unknown id becomes a block of the same
kind keeping its state (an unknown `*_stairs` becomes stone brick stairs) or
stone. Each one is printed, returned in `bedrock_issues` and listed in the
placement note. A test tries every palette block in its shapes' states and
fails when one has no Bedrock block, so a new palette block cannot go
missing silently.

To update the table, download the four files named in
`blockrender/tools/bedrock_table.py` from minecraft-data into a folder and
run `python -m blockrender.tools.bedrock_table <folder> --commit <sha>`; it
checks that the table reproduces blocksJ2B for every Java state and that
every Bedrock state it writes is listed in blockStates.

### Loading it in Bedrock and on a Realm

The `mcpack` format wraps the structure file(s) in a behaviour pack, so the
structure is called `blockrender:<name>`. The zip holds `manifest.json`, a
procedural 64 x 64 `pack_icon.png` (one stone-grey block in the renders'
shading), the folders `structures/` and `structures/blockrender/` as their
own entries, and `structures/blockrender/<name>.mcstructure`. The manifest
(format 2) names the pack "<Name> structure" (the build's name in title
case) and asks for `min_engine_version` 1.20.0. Its header and module UUIDs
are in the standard random (version 4) form but derived from a hash of the
build's name, so a re-export updates the same pack; its version is
`[1, 0, N]` with N = 1 + (a hash of the structure files mod 999), small, the
same for the same build and different (barring a 1-in-999 clash) when the
build changes. The game refused an earlier layout (version 5 UUIDs, a
six-digit version, no icon, no folder entries) with "unknown pack name"; this
one imports. The placement note gives the steps and the exact command:

1. Import `<name>_bedrock.mcpack` by opening it with Minecraft (double-click
   it on Windows).
2. Activate it as a behaviour pack: on a single-player world under Edit
   world, Behavior Packs; on a Realm under Edit Realm, Behavior Packs, which
   uploads it with the Realm. If the Realm does not offer the pack, download
   the Realm world, activate the pack on it and upload it again.
3. With cheats on and operator rights, run `/structure load blockrender:<name>
   X Y Z` with the corner from the note: the structure's north-west bottom
   corner lands on X Y Z. A structure block in Load mode with the same name
   works too.

Bedrock uses the same axes as Java (+X east, +Z south, +Y up), so the
corner and box in the note are the same numbers in both editions. Only
Windows can export structure files from the game; loading them from a pack
works on every platform that can import a pack.

Structura (a free tool by RavinMaddHatter, GitHub repository
RavinMaddHatter/Structura; AlecsDeveloper/Structura is a fork) turns a
`.mcstructure` into a resource pack that shows the build as see-through
ghost blocks around an armour stand, layer by layer, to build by hand without
cheats. It reads the first layer of block indices, the palette names and
states, the size and the origin, and takes palette entry 0 as air when a
structure lists none, which is why air is always entry 0. Blocks Structura
does not know yet (newer names such as `iron_chain`) are skipped and listed
by it.

## Data version

Files carry Java data version 3953 (1.21) by default; newer games upgrade
them on load. Pass `data_version=` or `--data-version` to change it.

## Browser viewer

`<name>_viewer.html` is one self-contained file that needs no network:
orbit, zoom and pan; a layer slider with "this layer only"; block type and
world X/Y/Z on hover; a compass and chunk lines; a material list per
layer and for the whole build; and a Flip toggle that shows the build
mirrored east-west (below). A module's material list leaves the site's
ground out ([The site's ground](#the-sites-ground)).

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

The panel folds away to give the view the room. In the wide layout a
**‹** button at the panel's top right folds it to a slim strip down the
left edge, labelled "Layers & controls"; clicking the strip opens it
again, and the canvas takes the width in between. In the compact (phone
and narrow-pane) layout a **▾** button beside **Controls** hides the
whole sheet, layer stepper included, behind a small "▴ Layers &
controls" tab at the bottom, which opens it again. Both buttons say
whether the panel is open (`aria-expanded`), and the choice is
remembered in the browser (`localStorage`) where it allows that.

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

## The site's ground

A module (one building) stands on a site: the plot's grass, its gravel lane
and earth paths, the earth under them, a cliff, a river and its water.
Those blocks are not materials to gather for the building, so a module's
viewer leaves them off its material list, and says under the list how many
blocks of the site's ground it left out. Everything else is as before: the
viewer draws the ground with the build (same view, camera and block total),
and the `.litematic`, `.nbt`, `.mcstructure`, `.mcpack`, `.obj` and block
snapshot hold every block, so a paste lays the ground as drawn (the
placement note counts the site's blocks).

What is the site's is marked where it is laid, not by block type (a gravel
floor or a garden's soil is the building's): every block put inside
`world.site_ground()` carries `Block.site`, and the mark rides along when
a block is copied, moved, swapped, mirrored or placed. A block the building
puts over a site block later is the building's again.

```python
from blockrender.world import site_ground

with site_ground():
    w.fill(0, -1, 0, 15, -1, 15, 'grass_block')     # the plot's lawn: the site's
w.put(7, -1, 7, 'cobblestone')                      # the doorstep: the building's
```

Mason marks, as the site's: the plot's grass and the earth under it
(`site:`, `ground:`, `headland:`), the yard's lane and trodden patches,
the yard's ground, a `paths:` path and the path to the front door when
their block is earth (grass, dirt, dirt path, gravel, sand: `NATURAL_GROUND`
in `blockrender/mason/site.py`), the earth under a `paths:` route that
climbs, a footing of the ground's own block in the ground's row (`grass
block under the walls`), the pens' floors and lanes (`animal pens:`), the
ground and lanes over a chunk vault or vault house and the stone round
them, a river's banks and water, a cliff dock's cliff and water, a path
network's ground and river, a Norse site's water. The building keeps
everything built: walls, floors, foundations, cellars and vaults, the
yard's fence or wall and gate, paving of any other block (a
`yard: cobblestone`, `paths:` of smooth stone with their steps, a stone
path to the front door), path posts and lanterns,
garden beds and plots with their soil, pen fences, troughs, racks, trees,
lantern posts, docks and bridges.

`export(..., site=False)` (or `Model(world, site=False)`) makes the
module's materials so: the Mason build command writes every building's 3D
files so, and the live editor shows builds so. It changes only the
materials (`Model.materials()` and the viewer's lists): in the viewer's
data a state laid as the site's ground has a palette entry of its own
marked `site`, drawn like any other and not counted. The default,
`site=True`, counts every block as before, for scenes that export a whole
ward or city (a ward stamps modules, and their ground is the ward's).

## Reproducible files

The same world gives the same bytes. NBT files are gzip with `mtime=0` (the
`.mcstructure` is not compressed), the `.mcpack` zip has fixed dates, and
the `.litematic` creation and modification times come from
`SOURCE_DATE_EPOCH` (seconds) when it is set, else 0, never from the clock
([Render CLI, Determinism](render-cli.md#determinism)).

NBT is written with the standard library (`blockrender/nbt.py`); the tests
in `tests/` decode the files again (`python -m unittest discover -s tests`).
