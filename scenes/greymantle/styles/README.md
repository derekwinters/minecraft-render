# Styles, buildings and wards: the layered castle tooling

The stone castle look built for the v10 ward is saved as the style
**greymantle**: grey stone-brick walls weathered with cracked and mossy
bricks, a cobblestone base, stone-brick trim, polished diorite and deepslate
brick accents, and a mantle of deepslate-tile roofs.

The tooling has four layers. Each layer only knows about the ones below it,
so a new style, form, building or ward is a new file beside the existing
ones. Nothing existing has to change.

| layer | where | what it holds |
|---|---|---|
| 1. parts and forms | `castlekit/parts.py`, `castlekit/forms/` | Python. Reusable parts (wall run, tower, tower shell, arch, passage, machicolation, hip roof, steep gable, profile gable, spire, turret, slits, windows, doors, fence, stair flight, cellar (basement) and cellar stair with its walkability check, newel stair (stair path round a post, slab opening, guard rails: the interiors.py stair), landing stair (a switchback that turns only on flat landings), tree, bed, worker room, stores, paths, pads, foundation, wall-face texture: corbel row, parapet, buttress, plinth, string course, recess, face canvas, chimney, octagon footprint, octagonal stepped roof, octagon corbel ring, enchanting table and bookshelf ring with its game-rule check, ...) that take measurements and **role names** (`wall`, `base`, `trim_stairs`, `accent_a`, `roof`, ...), never block ids. Forms are complete designs for one building type behind a common contract: gate (twin_tower_gatehouse, plain_arch, barbican), curtain, corner_tower, wall_tower, tower_house, hall, stable, armory (armory_smithy), kitchen, lava_house (cauldron_hall), plaza, open_plot, court, tower (enchanting_bell_tower), farmhouse (farmhouse_keeper, cottage). |
| 2. building spec | `buildings/<name>.json` | One building: its type, chosen form, colourway, measurements, per-form measurements, role overrides and optional named variants. |
| 3. ward / project | `wards/<ward>.json` | The plot grid, which building goes on which plot and wall, the style used, and the world origin (anchor plot -> chunk, walking level -> Y, facing). |
| 4. style | `styles/<style>.json` | Roles -> blocks, accent families and colourways, weathering mix, shared proportions (storey, walls), and per building type the available forms, the default form and each form's default measurements. |

Measurements are merged in this order: style form defaults, then the
building's `measurements`, then its `form_measurements.<form>`. In any file,
a key starting with `_` is a comment, and a number can be written as
`{"value": 4, "source": "USER", "note": "..."}` to record where it came from.

## Running

    python scenes/greymantle/spec_export.py --list          # styles, forms, buildings, wards
    python scenes/greymantle/spec_export.py                 # gatehouse -> out/gatehouse_spec_3d/
    python scenes/greymantle/spec_export.py gatehouse --form plain_arch
    python -m blockrender scenes/greymantle/gatehouse_spec.py   # renders
    python scenes/greymantle/check_identity.py --all        # old builders vs new: must print TOTAL DIFF: 0
    python scenes/greymantle/check_identity.py --building stable
    python -m unittest discover -s scenes/greymantle -p 'test_*.py'

## Add a new style

1. Copy `styles/greymantle.json` to `styles/<newname>.json`, then change the
   blocks under `roles`, `accent_families` and `colourways`. You can also
   change the weathering, proportions and form defaults.
2. Keep every role name: the parts ask for them. A style can add roles of its
   own for new parts.
3. Use the new style by setting `"style": "<newname>"` in a ward file, or try
   it once with `spec_export.py --style <newname>`.

## Add a new gate form (or a form for another building type)

1. Add a module `castlekit/forms/<kind>_<name>.py` that defines `KIND`,
   `NAME`, `footprint(m, p)` and `build(c, m, p)`. Draw with the parts on the
   Canvas `c`, in the building's local frame: x along the wall, y 0 at the
   walking level, z 0 at the curtain's field face (negative z is the field
   side).
2. Return the contract's info keys (see `castlekit/forms/__init__.py`). For a
   gate these are `footprint`, `passage`, `opening`, `passage_depth`,
   `wall_ends`, `walk`, `at` and `accents`.
3. List the form's default measurements in each style that offers it, under
   `forms.<kind>.options.<name>`.

Forms are found automatically. `twin_tower_gatehouse` is complete, and
`plain_arch` proves that forms can be swapped. `barbican` (a NEW DESIGN,
proposal values) puts an outer gate block `project` rows out in the field,
joined to the curtain by two side walls whose tops carry the walk, with an
open killing ground between them and the inner arch in the curtain. Try it
with `spec_export.py gatehouse --form barbican`; `gatehouse_spec.py` renders
every gate form.

## Add a new building spec

Create `buildings/<name>.json` with `type`, an optional `form` (otherwise
the style's default for that type), `colourway`, `measurements` and any
`roles` overrides. Then place it in a ward:
`{"id": ..., "spec": "<name>", "plot": [i, j], "wall": "front"}`.
`along` is the offset along the plot, and `null` centres the building.

## Named variants of a building spec

A building spec can list named variants under `"variants"`. Each one holds
`measurements` (merged over the spec's), and can also hold `roles`, `form`
and `extends` (another variant of the same spec, merged in first). The spec
as written, without a variant, is unchanged. Pick a variant:

* for one build: `Ward.build(..., variants={'<id>': '<variant>'})`. Use
  `'curtain'` as the id for the curtain; `{'<id>': None}` builds the spec as
  written even where the ward file names a variant;
* in a ward file: `"variant": "<variant>"` on a building's placement, or in
  the ward's `"curtain"` block. Ward 1 (`wards/v10_ward.json`) sets
  `"variant": "buttressed_wallrail"` on its curtain (Derek approved the
  stone wall rail design for ward 1, Dec 2026; it was `buttressed` before).

## Curtain field-face texture

The curtain form (`castlekit/forms/curtain_walk.py`) has field-face
features that can each be switched on separately. All of them are off by
default, so the spec as written is the plain wall the old builders drew, and
every identity check (on `wards/v10_vision.json`, which names no variant)
is unchanged. Ward 1 builds the `buttressed_wallrail` variant. A
feature is switched on in a spec or variant as
`"features": {"<feature>": {"on": true, ...}}`, and any option left out
takes its default from `FEATURES` in the form. The features are drawn with
generic parts in `castlekit/parts.py` (`corbel_row`, `parapet`, `buttress`,
`plinth`, `string_course`, `recess`; arrow slits use `slit`, banners use
`banner`). The parts use the roles `trim_stairs`, `trim_slab`, `base`,
`base_stairs`, `band` and `banner`.

| feature | what it adds | main options (default) |
|---|---|---|
| `corbelled_parapet` | parapet, merlons and coping moved 1 out past the field face onto upside-down stairs, facing the wall, in the row under the walk | `every` (1: a corbel on every column; 2: a top slab every other column), `tiers` (1; 2 adds a second corbel under each merlon), `backing` (`walk`: the old parapet row is cleared and the walk becomes 3 wide; `solid`: the old row stays), `moulding` (none; a role puts a flush course behind the corbels) |
| `buttresses` | stepped buttresses spaced evenly along each run between towers and gate, with stair caps; or, with `align` `world_grid`, on every column whose world coordinate along the run (`world_u`, as `wall_rail`'s posts) is a multiple of `grid`, not within `end_gap` of a run end (a tower's base skirt) | `spacing` 8, `margin` 2, `width` 1, `heights` [5, 2] (rows 1 out, 2 out), `align` `run`, `grid` 10, `end_gap` 1, `post_join` off, `role` `wall`. Under a corbelled parapet the first step is solid up to the corbel; with `post_join` (Derek: "the stair under the posts above the buttress should be a block") the corbel over each buttress is a full `role` block too, so buttress, corbel and the post above are one column on the field face (the lower steps keep their stair caps) |
| `plinth` | battered foot: base rows 1 out, capped with base stairs | `rows` 1, `end_gap` 1 (stops 1 short of each run end, where a corner tower wraps its own base skirt) |
| `string_course` | band at row `y` | `y` 3, `mode` `projecting` (upside-down stairs 1 out), `ledge` (stairs the right way up) or `flush`; `band_role` (none; a role replaces the face row) |
| `recessed_panels` | face row cleared 1 deep between buttresses | `y0` 1, `y1` 2, `inset` 1 (needs buttresses) |
| `arrow_slits` | 1 x `h` openings in the face row, midway between buttresses (without buttresses, at the buttress rhythm) | `y` 1, `h` 2 |
| `banners` | a banner on the front of every other buttress | `y` 3, `role` `banner` |
| `wall_rail` | a lighter parapet: the merlons and the polished diorite slab coping go and a continuous stone-brick wall rail stands on the parapet row (rail top at walk + 2). On every column whose world coordinate along the run (X on the front and back, Z on the sides; the ward passes `world_u`) is a multiple of `block_grid`, a block post: stone bricks to walk + `block_up` (one stone block in the rail line, level with it), with an optional `cap` above (none: Derek, "the posts on 5 should only be one block not two"). On multiples of `grid` (a subset), a lantern post instead: stone bricks to walk + `body_up`, `top_n` stone-brick walls above and a lantern on them. The inner railing is left as it is | `rail` `rail`, `block_grid` 5, `block_up` 1, `cap` none (a role, e.g. `trim_slab`, caps it at walk + 2), `grid` 10, `post` `wall`, `post_top` `rail`, `top_n` 2, `light` `lantern`, `body_up` 1 (Derek: "the post the same height as the intermediate post and use 2 fences"; stone bricks at walk and walk + 1, walls at walk + 2 and + 3, the lantern at walk + 4; `body_up` 2 would put it at walk + 5) |

What stays fixed: the inner face, the walk height, the inner rail, and every
tower and gate block. Features are added only on the field side, at most 2
blocks out, which is less than the towers project, so the ring's outer box
and paste corner stay the same (`test_curtain_variants_contract`). The
outermost face row changes only where a slit, recess or the walk backing
cuts it.

`buildings/curtain.json` defines five variants. Derek chose `buttressed`
for ward 1 (Dec 2026), then approved `buttressed_wallrail` for ward 1 (USER,
Dec 2026: Derek approved the stone wall rail design for ward 1), so
`wards/v10_ward.json` and every ward render and export built from it show
the wall rail; `buttressed` stays as a variant (the wall rail extends it)
and the other three stay PROPOSALS (`buttressed_wallrail` is Derek's idea from Dec 2026, "stone walls instead
of diorite slabs ... posts every 10", then "fewer blocks on the castle wall
parapet. More fences instead. Keep blocks for main posts. Maybe do blocks
every 5", then "only the light posts should be one block higher"; its
buttresses stand under the lantern posts, every 10 (USER: Derek chose
that when asked whether they should line up with the posts); then "the
stair under the posts above the buttress should be a block ... have the
post be the same height as the intermediate post and use 2 fences", so
each buttress runs up into its lantern post and the lantern stands on two
walls on a block post's body; then "the posts on 5 should only be one
block not two", so a block post is one stone block in the rail line with
no cap), drawn beside ward 1's previous `buttressed` wall for
comparison in `out/curtain_variants_wallrail_vs_current.png`):

| variant | features | ring blocks (curtain, gate, towers; no pads) | extra blocks to gather vs the plain wall |
|---|---|---|---|
| (none, baseline) | plain wall, as first built | 10,719 | - |
| `corbelled` | corbelled parapet (every column, 2 tiers, walk 3 wide) | 11,019 | +300 stone brick stairs |
| `buttressed` (ward 1 before the wall rail) | corbelled + buttresses every 8 + plinth | 11,691 | +300 stone brick stairs, +416 cobblestone, +160 cobblestone stairs, +about 96 stone bricks |
| `buttressed_wallrail` (**ward 1**) | buttressed, buttresses on the lantern-post columns, + wall rail (merlons and the 200 diorite coping slabs give way to a continuous stone-brick wall rail; 22 block posts (one stone brick at walk + 1 in the rail line, no cap) on world coordinates ending in 5 and 20 lantern posts (the block post's two stone bricks, two stone-brick walls, a lantern at walk + 4) on those ending in 0: X 2650, 2660, 2670, 2690 on the front, X 2650, 2660, 2680, 2690 on the back and Z -220, -210, ..., -170 on each side; towers and gate take the other columns; 16 buttresses instead of 24, one under every lantern post but the 4 on a side's run end against a tower (Z -220 and -190): X 2650, 2660, 2670, 2690 on the front, X 2650, 2660, 2680, 2690 on the back, Z -210, -200, -180, -170 on each side; the corbel over each buttress a full stone-brick block, joining it to the post) | 11,611 | as buttressed, then -200 polished diorite slabs, +198 stone brick walls, +20 lanterns, -16 cobblestone, +8 cobblestone stairs, -16 stone brick stairs, about 74 fewer stone bricks |
| `banded` | corbelled + projecting string course with a polished andesite face band at g+3 + arrow slits | 11,171 | +500 stone brick stairs, +200 polished andesite (about 250 fewer stone bricks) |
| `full` | buttressed + string course + slits + banners | 11,850 | +476 stone brick stairs, +416 cobblestone, +160 cobblestone stairs, +200 polished andesite, +15 red banners (about 136 fewer stone bricks) |

    python scenes/greymantle/curtain_variants.py     # export every variant + render

This writes `out/curtain_variants/<variant>/ring_<variant>.*` (litematic,
nbt, viewer html, json and the placement note, in world coordinates), plus
a close-up of the front wall, a wall section for each variant, two
side-by-side sheets and the parapet-top comparison of ward 1's previous
wall (`buttressed`) with `buttressed_wallrail`, all in `out/`.

A full wall section of `buttressed_wallrail` (Derek: "get a full render of
a wall section now"), ground to lanterns, comes from its own scene:

    python scenes/greymantle/curtain_wallrail_section.py

It draws the front run between the north-west corner tower and the
gatehouse (design x 29..56, world X 2645..2672: lantern posts and
buttresses on X 2650, 2660, 2670, block posts on X 2645, 2655, 2665, two
full 10-block bays), with the corner tower (where the ladder reaches the
walk) and the gatehouse's west wall for context: a field-side and a
ward-side view (`out/curtain_wallrail_section_iso_field.png`,
`_iso_ward.png`, the corner tower partly cut away to show the ladder), the
front elevation with world rulers (`_front.png`), cross-sections through
the lantern post at X 2660 and the block post at X 2655 (`_cut_lantern.png`,
`_cut_block.png`, side by side in `_cuts.png`) and a plan cut just above
the walk (`_plan.png`), plus the section as a Litematica file, structure
block, viewer and placement note in world coordinates
(`out/curtain_wallrail_section_3d/`, paste corner X 2635 Y 92 Z -229,
1,907 blocks). The grass is drawn for context only and is not exported.

## Armory and smithy (a new design)

`buildings/armory.json` (type `armory`, form `armory_smithy`, `castlekit/forms/armory_smithy.py`) is a
NEW DESIGN, not a port: a one-storey armourer's and blacksmith's hall. It is NOT placed in ward 1 for now:
it was proposed for ward plot (3, 0), chunk 168,-14 (moved there in Dec 2026 from plot (0, 0) when the stable
was built in-game on the old armory and fountain plots), but Derek built the stonemason on that corner plot
in Dec 2026 ("I needed stonemason next and that was the best spot"). Its renders and files still show it on
(3, 0), its last proposed spot (`DESIGN_SPOT` and `design_ward()` in `armory_export.py`: a copy of the ward
with the stonemason left out); the free plot (2, 1) is where it could go next. The form is drawn with the curtain on its north (back) and
west sides; on plot (3, 0) the curtain is on its north and east sides, so the ward places it with
`"mirror": true` (east-west): the forge and chimney stay centred on the north wall against the curtain,
the furnace wall backs onto the east curtain, and the door and yard still face south onto the lane. It was first designed for plot (1, 0), the front-row
plot beside the gate court (there it replaced the open plot `open_fcl`; chosen because it is next to
the gate, its door faces the lane and the yard to the south, and the chimney backs onto the curtain
without blocking a lane or the gate court's route). Body 10 x 9 (x 3..12, z 3..11 of the plot, inside
the usable 2..13), 2-row yard, stone-brick walls on a cobblestone base to g + 5, deepslate-tile gable
(ridge g + 10) open to the rafters, chimney to g + 11. Inside: a forge hood with two blast furnaces and
two campfires under the flue, and two lava pots built as the lava house's source module (cauldron,
one pointed dripstone, root, lava source, sealed in the hood), furnaces, two anvils, a water quench
cauldron, smithing tables, a grindstone, chests and barrels, armour stands, item-frame weapon racks,
lanterns. All sizes are PROPOSAL values with sources in `styles/greymantle.json` (`forms.armory`).

Texture features (`features` in a spec or variant, all off by default, drawn with `face_canvas` and the
curtain's wall-face parts): `corbelled_eaves`, `plinth`, `buttresses`, `string_course`. Named variants:
`plain` (as written) and `textured` (corbelled eaves, plinth, buttresses on the end walls, +104
blocks). The ward uses the plain spec, matching the curtain as built. Generic parts added:
`face_canvas`, `face_length`, `chimney`.

    python scenes/greymantle/armory_export.py --all          # out/armory_3d/<variant>/ (files + README)
    python -m blockrender scenes/greymantle/armory_spec.py   # renders

`check_identity.py` (on `wards/v10_vision.json`, vision.py's layout) leaves the armory and the open
plot it replaces there out of the comparison (`NEW_DESIGNS`): the ward then totals 25,029 blocks.

## Chimney fires

Every chimney stack drawn by the layered tooling can hold a lit campfire, so
smoke comes out of the top, inside a housing that hides the campfire so
only the smoke shows. The style switches it on in its `"chimney"` section
(greymantle: on, housing `trapdoor`); a building turns it off, or changes
it, with `"measurements": {"chimney": {"fire": false}}` (or
`{"housing": "wide"}`).

| option | greymantle | meaning |
|---|---|---|
| `fire` | `true` (USER) | a lit campfire (role `chimney_fire`) on the stack's first cell |
| `housing` | `trapdoor` (USER: "just one trap door row") | `trapdoor`, `wide` or `none`, below |
| `trapdoors` | stone_bricks / polished_diorite: `pale_oak_trapdoor`, deepslate_bricks: `dark_oak_trapdoor` (ESTIMATE) | `trapdoor` housing: the trapdoor for the stack block under the campfire; any other block takes role `chimney_trapdoor` (greymantle `pale_oak_trapdoor`) |
| `signal_hay` | `true` (ESTIMATE) | a hay bale (role `chimney_fire_base`) under the campfire: Minecraft's signal fire, a much taller smoke column. `trapdoor`: only where the stack's own blocks hide it on all 4 sides |
| `fire_depth` | `2` (ESTIMATE) | `wide` / `none`: the campfire is this many rows under the stack's top (cap) row |
| `facing` | `-z` | which way the campfire's logs face (looks only) |

Housings:

- `trapdoor` (greymantle): ONE row. The campfire takes the cap's place, on
  the stack's top masonry, with open sky above, and every horizontal
  neighbour of it that is not a solid block gets an OPEN trapdoor on the
  same row, its panel against the campfire (Minecraft `open=true`,
  `half=bottom`, `powered=false`, `waterlogged=false`, `facing` pointing
  away from the campfire). On a 1 x 2 stack the other cell's cap slab
  becomes a trapdoor too, so the ring is always 4; a roof stair in the way
  would become masonry. No trapdoor on any other row. No hay: every
  greymantle stack is 1 thick, so a hay bale under the campfire would show
  at the sides (the plain campfire's smoke still rises several blocks).
  Per chimney: +1 campfire, +4 trapdoors, the cap slab(s) gone; the tall
  tower house's campfire is at world X 2682 Y 127 Z -185.
  The panel is a full block tall, so it hides the campfire from the side and
  from below (from the ground: nothing of it shows); looking DOWN into the
  ring from above the chimney top the flame tips show (the flames reach
  the top of the cell).
- `wide`: the campfire `fire_depth` rows down, the stack's top widened to
  3 x 3 round the flue. On the rows from the hay (or the campfire without
  hay) up to the row under the top, each of the 8 cells round the flue that
  is not already a solid block gets the stack's masonry (`wall`, or a copy
  of the flue's own block on that row where it is not `wall`, such as an
  accent band); the top row gets cap slabs round the open flue (a copy of
  the stack's own cap slab where there is one); every new cell with air
  under it sits on a corbel of upside-down `trim_stairs` facing back to the
  stack. A roof stair in the way becomes masonry; solid roof and gable
  blocks are kept. Hides the fire from every angle. Tall tower house: +21
  stone bricks, +7 slabs, +7 stairs; great hall, per stack: +24, +8, +8.
- `none`: the campfire and hay show at the sides of a 1-thick stack.

Trapdoor material: vanilla has no stone trapdoor, and `iron_trapdoor` only
stays open while redstone powers it, so the trapdoors are hand-openable
ones matched to the stack: `pale_oak_trapdoor` (near-white grey, Minecraft
1.21.4+) reads closest to stone bricks and diorite; waxed weathered /
oxidized copper trapdoors (1.21+) read green and their slots show the fire;
spruce and dark oak are brown, dark oak the nearest to deepslate. On a game
older than 1.21.4 set role `chimney_trapdoor` and the `trapdoors` map to
`spruce_trapdoor`.

Campfire smoke only rises through open space, so every cell above the
campfire is left empty. The parts are `parts.chimney_stack(c, cells, y0,
y1, opts)` (the stack, the cap, the fire and its housing) and
`parts.chimney_fire(c, x, z, top, opts)` (the fire and its housing alone,
for a form that draws its own stack and cap, `top` being the cap row;
optional `role`, `cap`, `corbel`, `trapdoor` roles); a form gets `opts`
from `parts.chimney_opts(p, m)`. The tall and short tower houses (one stack
each) and the great hall (two stacks) use them.

`check_identity.py` compares with the fires off (`IDENTITY_OVERRIDES`,
through `castlekit.style.overrides`), because the old builders have none;
`TestChimneyFire` in `test_castlekit.py` checks, for every housing, the air
above the campfire to the sky and that nothing changes against the fires
off except the campfire, the hay, the open cells and the housing's own
cells; for `wide`, that each flue cell from the hay to the top has all 4
sides covered; for `trapdoor`, that the campfire stands where the cap was,
all 4 sides are a solid block or an open trapdoor (the stack's material)
against it, the new trapdoors are exactly one row at the campfire's Y, and
any hay is hidden on all 4 sides.

    python scenes/greymantle/chimney_fire.py   # ward export per housing + renders

## Lava house (the lava supply, moved into the ward style)

`buildings/lava_house.json` (type `lava_house`, form `cauldron_hall`,
`castlekit/forms/lava_house_cauldron.py`) is the earlier lava house module (`lava_house.md`, revision 4,
builder `lava_house.py`) on ward plot (3, 1) = chunk 168, -13, between the free plot (2, 1) and the
right-hand curtain, behind the stonemason in the corner (Dec 2026) (Dec 2026: moved from (3, 2), where it replaced the open plot `open_r2`, into the old fountain plot). The USER numbers are kept: 20 cauldrons in two
2 x 5 rows, the cauldron / one pointed dripstone / root / lava column at y 0..3 with the lava in a
polished-deepslate curb, 2-block floors, railed viewing holes. The body (12 x 12) fills the usable area, so
the old yard ring is dropped (the border is the ward's lane); the form draws in its own frame and turns it
by `turn` quarter turns so the iron door faces the lane (west) and the vent stack the curtain. The stone
heat-vent stack carries the ward's chimney: a campfire on the cap row inside one ring of open trapdoors
(`parts.chimney_fire`, housing `trapdoor`). The form checks itself at build (column stacks, lava closed
on five sides, access, railings, fire safety, and the smelting hall's furnace placement, hopper feed paths and
chest access) and raises if one fails. **Smelting hall** (USER request, layout ESTIMATE, in the ground back
room): 2 blast furnaces + 2 furnaces facing the aisle, each with an ore-in chest over a down hopper, a fuel chest
over a side hopper (lava buckets or coal) and an output hopper in the floor layer feeding a chain to one
ingot-out chest. Vanilla cannot pipe lava into a furnace: the lava is carried as buckets, which are fuel. Every number in
`styles/greymantle.json` (`forms.lava_house`) carries its source (USER / AGREED / ESTIMATE).

    python scenes/greymantle/lava_house_export.py            # out/lava_house_3d/ (files + README)
    python -m blockrender scenes/greymantle/lava_house_spec.py   # renders

`check_identity.py` leaves the lava house and the open plot it replaces out of the comparison
(`NEW_DESIGNS`).

## Gate court fountain and the farmhouse in the ward (Dec 2026)

USER: "let's get rid of the fountain or move it to the gate courtyard. Move the lava house down, and
put the farmhouse where the lava house was." In `wards/v10_ward.json`:

* The fountain plot is gone. The gate court takes the variant `fountain` of `buildings/gate_court.json`:
  a 4 x 4 basin (2 x 2 water, wall rim with an accent-slab coping) in the 4-wide strip east of the
  main route (`court_gate.fountain`, which refuses a basin over the route), and the east yard stores
  move behind it. The old plot's 6 x 6 basin, benches and flower beds do not fit beside the route.
  The fountain spec and form stay for `wards/v10_vision.json` (the identity reference).
* The lava house moved from plot (3, 2) to (3, 1), the old fountain plot (chunk 168, -13).
* The farmhouse cottage (`buildings/farmhouse_cottage.json`, form farmhouse / `cottage`,
  `castlekit/forms/farmhouse_cottage.py`) is on plot (3, 2) (chunk 168, -12). The form draws the
  approved kit cottage (`farmhouse_ranch/cottage_kit.py`) unchanged, through an identity role
  resolver; the spec's variants `spruce` and `white-pale-oak` pick the finish (the ward uses
  `white-pale-oak`). It is `standalone` with `clear_below`, as the stonemason, so the storage cellar
  under the whole plot is dug out first. `clear_below` keeps the pad level under any column where
  something already stands (here the right-hand curtain over the plot's east border), so the
  cellar's east ring runs under the curtain without cutting its footing. The cottage's own scenes
  and 3D files (`farmhouse_ranch/cottage_views.py`, `cottage_export.py`) place its plot
  (`wards/farmhouse_plot.json`) at the same chunk through `cottage_kit.ward()`.

## Add a new ward or project

Create `wards/<ward>.json` with `style`, `grid`, `curtain`, `world` and
`buildings`. A different project with its own style is a new ward file plus
a new style file. Its buildings can reuse the existing specs or add new ones.

## Rename the style

The style's name is its file name, and nothing inside the file repeats it.
To rename it:

    git mv scenes/greymantle/styles/greymantle.json scenes/greymantle/styles/<newname>.json
    grep -rl '"greymantle"' scenes/greymantle/wards      # change "style" in each ward listed

Then run `check_identity.py --all`. Renders and exports print the name
from the ward, so nothing else changes.

## What has moved so far

| building | spec | form | identity check (`check_identity.py --building ...`) |
|---|---|---|---|
| gatehouse | `buildings/gatehouse.json` | gate / `twin_tower_gatehouse` | 1,136 blocks alone, 1,514 with curtain stubs, against `kit.gatehouse` via `gatehouse_export.py`; `.nbt` and `.obj` byte-identical |
| stonemason | `buildings/stonemason.json` | workshop / `vault_workshop` | 2,290 blocks alone (2,241 exported), against `vision.workshop_module(key='stone')` (`vision_modules.workshop12` on `workshop_vault_kit` and `golem_house.u1_cellar`); `.nbt` and `.obj` byte-identical, and equal to the files written earlier by `module_export.py` (`compare_export.py`) |
| stable | `buildings/stable.json` | stable / `stable_paddock` | 548 blocks against `vision.stable_module` (`vision_modules.stable_paddock`), alone and in the ward (18,821 blocks with pads, ring and lanes, against `module_export.build('stable')`'s path); files byte-identical |
| curtain | `buildings/curtain.json` | curtain / `walk_parapet` | `--building ring`: 5,900 blocks in the ward against `kit.curtain` via `vision.build_ring` (on `wards/v10_vision.json`: no variant, the plain wall; the texture variants, including ward 1's `buttressed_wallrail`, are new designs) |
| corner towers (4) | `buildings/corner_tower.json` | corner_tower / `square_corner` | 610 blocks each against `kit.corner_tower` |
| seam towers (3) | `buildings/seam_tower.json` | wall_tower / `seam_tower` | 257 blocks each against `vision.seam_tower` |
| kitchen house | `buildings/kitchen_house.json` | kitchen / `kitchen_house_yard` | 789 blocks against `vision_modules.kitchen_house` as `vision.kitchen_module` sets it on plot (1, 2), alone and in the ward (19,072 with pads, ring and lanes); files byte-identical. No deliberate differences. The house's own garden (`rooms.kitchen`, behind the house) is not drawn, as in the old builder |
| tower houses | `buildings/tall_tower_house.json`, `short_tower_house.json` | tower_house / `crow_stepped` | tall: 1,910 blocks against `kit.tower_house(TALL)` plus the switchback stair, the ground floor and the furniture (`check_identity.kit_tall`, `TALL_STAIR`, `TALL_GROUND_FLOOR`, `TALL_FIT_OUT` with `TALL_FIT_OUT_BLOCKS`; the spec's `stair`, `ground_floor` and `fit_out` measurements are the additions to the kit shell), alone and in the ward (20,169); short: 1,144 / 1,145 (door `-z` / `-x`) against `kit.tower_house(SHORT)` |
| great hall | `buildings/great_hall.json` | hall / `great_hall` | 866 blocks against `kit.great_hall`, both colourways, door `+x` and `-x` (not placed in the v10 ward) |
| enchanting tower | `buildings/enchant_tower.json` | tower / `enchanting_bell_tower` | 1,995 blocks against `enchant_tower_j11.build()` (less plinth and yard), and in the ward against `vision.enchant_module` with pads, ring and lanes (20,156); files byte-identical |
| fountain | `buildings/fountain.json` | plaza / `fountain` | 280 blocks against `vision.fountain_module`, alone and in the ward |
| open plots (8) | `buildings/open_plot.json` | open_plot / `staked` | 26 to 30 blocks each against `vision.open_module` (corners under a ring tower left out) |
| gate court | `buildings/gate_court.json` | court / `gate_court` | 68 blocks in the ward against `vision.court_plot` |
| pads and lanes | ward `pads` | - | 8,132 blocks against `vision.plot_pads` / `paint_lanes`; the whole ring ward (18,355 blocks) and its files byte-identical |

`Ward.assemble()` builds the ward as `vision.build()` lays it out on level
ground: the plot pads, the curtain (one run per side, leaving the columns of
every ring tower and wall building to them), the buildings in file order,
the lanes and the weathering. Ring towers name the curtain runs they join
(`"walls": [["front", "start"], ["left", "start"]]`) or the plot seam they
stand on (`"side": "left", "seam": 2`); they draw in the ward frame with the
kit's side frames (`parts.side_frame`), because the kit's merlon parity,
ladder corners and midpoints are tied to the ward's axes.

A plot building (`"plots": [[i, j], ...]` in the ward) is drawn in its
module's own frame (x and z from the module's -x / -z corner, y 0 the
walking level). With `"standalone": true` it is drawn on its own, then set
on its plots with the blocks low in the outer borders trimmed, as
`vision.put_module` does; `"weather_alone": true` also weathers it in its
own frame first (the stable, as `vision_modules.stable_paddock` does).
A standalone plot building can also be turned and mirrored onto its plots
(`Ward.module_transform`): `"turn": k` (quarter turns clockwise seen from
above) and `"mirror": true` (its own x mirrored first). The module is drawn
and weathered in its own frame (the module box with x and z swapped after
an odd turn), then turned with `blockrender.export.Placement` (facing, axis,
hinges and stair corners turn with the blocks) and trimmed to the usable
area as usual; its info (footprint, label points) is mapped with
`Ward.module_canvas`, and `Ward.module_pos` / `module_point` map any
own-frame block or point to the ward. In `wards/v10_ward.json` the stable
(a 1 x 2 column module, variant `corner`) stands with `"turn": 1, "mirror":
true` in the 1 x 2 row (0, 0) + (1, 0) along the front curtain: the range in
the north-west corner, the paddock gate in its east fence onto the lane to the
gate court. The armory stands with `"mirror": true`.

The ward's design frame is the world's (x east, z south), which is right-handed,
while the library draws +x to the right looking along +z. A render straight
from the design frame is therefore a mirror image of the world. The ward views
(`ward_scene.py`, Jarngard's `ward_gate_front.py`, `stable_spec.py`, the curtain close-ups
in `curtain_variants.py`) draw world-true through `castlekit/handed.py`: the
world, label points, clip ranges and compass are mirrored in x for the view
only. After that mirror, `iso('front-right')` looks from the north-west and
`iso('back-left')` from the south-east. The exports and their 3D viewer use
world coordinates and were already world-true.

    python -m blockrender scenes/greymantle/stable_spec.py       # the stable in its row
    python -m blockrender scenes/jarngard/ward_gate_front.py     # the front row: stable, gate court with the fountain, stonemason, lava house
    python scenes/greymantle/module_export.py stable             # out/stable_3d/ (files + README)

`check_identity.py --building ward` assembles everything above from the
ward file (`Ward.assemble()`) and compares it, piece by piece and whole
(25,029 blocks, files byte-identical), with vision's own builders in
`vision.build()`'s order on level ground.

Still drawn only by the old scripts, which stay unchanged as the references:

* the blacksmith fit-out of the workshop (`vision_modules._blacksmith12`): the
  stonemason is converted (the `vault_workshop` form carries the vault,
  shell, furnace bank and stair; its fit-out is the `fitout` measurement,
  `FITOUTS` in the form), the blacksmith's is the next entry in `FITOUTS`;
* the site outside the ring (hill terrain, ramp, staked push, farm, trees)
  and the yard paths to the kitchen and tower-house doors.

The kitchen house stands on plot (1, 2) in `wards/v10_ward.json` as a
`standalone` plot building with `weather_alone`, between the tall tower
house and the stable, as `vision.build()` orders them.

`module_export.py` exports the stable (871 blocks) from the layered tooling
on its settled plots in `wards/v10_ward.json` (turned; a README with the
paste corner, plots and chunks) and the stonemason (2,181) from the layered
tooling on its settled plot (3, 0), the front-east corner (Dec 2026), with a
`_with_curtain` set (`--old` for vision's builders and plots);
`--check-vision` reports 0 differing. `compare_export.py OLD_DIR NEW_DIR NAME`
compares two exports block for block (litematic, nbt, obj bytes). Weathering hashes design-frame positions, so the ward
keeps vision.py's design frame.

## Enchanting tower: how it was converted, and the differences

`enchant_tower_j11.py` (option J on the 11 x 11 octagon, a chain of six
scripts) is the form `castlekit/forms/tower_enchanting.py`, spec
`buildings/enchant_tower.json`, ward entry `enchant` on plot (1, 1) in the settled
layout (plot (1, 3) in the vision layout, `wards/v10_vision.json`). New
parts: `Octagon` (footprint, edge, vertices, posts), `octagon_stages`
(stepped octagonal roof), `corbel_ring`, `enchanting_ring` and
`check_enchanting` (table, 15 shelves, game-rule check). The tower's own
accents are roles in the spec (amethyst, amethyst_cluster, purple_glass,
ceiling, timber_slab_dark, post_wall); polished diorite is accent A.
`python scenes/greymantle/check_identity.py --building enchant` prints
DIFF 0. Deliberate differences and quirks:

* The form draws no plinth, yard, steps or grass (the old script's 16 x 16
  cell): `vision.enchant_module` drops them for the ward's pad, so the check
  compares the old World less those blocks. The frame is the plot's (old
  x + 1, z + 1, y - 2 from the old cell frame).
* Weathering: the old script weathers in its own frame, then the ward again.
  The ward entry's `weather_shift` repeats that (new generic key of
  `weather_alone` plot buildings).
* Kept from the old script so the blocks match: level 3's windows have no
  diorite sill (`sill_levels` [0, 1]; the old loop counts 2 storeys), and
  the corbel stair facing at 8 diagonal cells follows the old frame's set
  order (`edge_frame`). Both are measurements and can be corrected.
* Not exported as blocks: 2 potion_bottles (no vanilla block); the bell is
  exported hanging from the ceiling.
* Renders: `python -m blockrender scenes/greymantle/enchant_tower_spec.py`.
  Export: `python scenes/greymantle/module_export.py enchant OUT_DIR`
  (built from the ward file).
