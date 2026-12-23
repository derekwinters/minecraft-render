# Logging hut and lumber store

A NEW DESIGN (proposal) in the greymantle style: the ward's lumber store, a hut
with a sawmill and a golem-sorted storage cellar plus a covered log yard. Form
`castlekit/forms/logging_hut.py` (KIND `lumber_store`), spec
`buildings/logging_hut.json`, defaults and sources in `styles/greymantle.json`
(`forms.lumber_store`).

The same hut is also written in the Mason build language,
`logging_hut.mason` (see docs/tools/mason.md and the build-language proposal):
`python scenes/greymantle/check_mason_identity.py` compiles it and compares it block
for block with this form, its pad, weathering and warm trim (TOTAL DIFF 0, 2,323
blocks). A change to the form, the spec or the style defaults that the .mason file
does not repeat shows up there as a difference.

USER decision (Dec 2026): **all storage in a basement, like the other ward
buildings** (the stonemason's vault); **stairs to the basement, not ladders**; the
**main level is decorative and functional space** (hearth, sawmill, tools), with no
chests on it (only three deposit barrels, the basement's drops, see Basement). USER (Dec 2026, "Rebuild it now to match the reference"): the
basement is the ward's shared storage-cellar design. USER (Derek, Dec 2026: **"I want
the big stonemason basement everywhere"**): the cellar now runs under the **whole
16 x 16 plot** and is built like the stonemason vault, by the same builder
(`castlekit/parts.py` `storage_cellar`, see Basement below).

## Size

- **One plot module: 16 x 16, usable 12 x 12** (constants `MODULE`, `BORDER` in
  `logging_hut_site.py`; `usable` in the style file). Everything above grade stays
  inside the usable 12 x 12 (module x, z 2..13).
- Hut body 9 x 9 (x 2..10, z 2..10), interior 7 x 7, walls to Y +5, ridge +10
  above the walking level.
- **Basement** under the **whole plot** (ring on the plot edge x, z 0..15, inside
  14 x 14), below the hut, the front yard, the log yard and the gravel lane (the
  lane's own ground at y -1 stays). One storey down (`basement.depth` 6), floor row
  at y -6 (world Y 87), 4 clear rows, ceiling slab at y -2 under the ground (y -1);
  the sunken strip and the bottom chest row one row lower, slab to y -9 (world Y 84).
  Castle stone as the ward's cellars (golem vault option B): deepslate-brick walls
  on a deepslate-tile course, polished-deepslate floor, polished-diorite band and
  strip, deepslate-tile cornice and pillars, stone-brick slabs, polished-diorite
  stairs; not weathered.
- East lean-to log yard 3 x 12 (x 11..13), front yard 9 x 3 (z 11..13).
- It is a **standalone 16 x 16 plot module**, **not in ward 1** (`wards/v10_ward.json`,
  layout final, USER Dec 2026), with no world site set.

## What is in it

### Main level (living and work space, no storage)

- **Hearth** (back wall, x 6): a campfire fireplace with stone cheeks and mantel,
  its stack up through the roof to a chimney fire; a red rug and two chairs facing it.
- **Sawmill** (east wall, x 9): two stonecutters (the saws, a saw item frame above
  each), crafting table, fletching table (handles and sticks); a **grindstone** in
  the corner by the stairwell; a stripped-log **planing bench** mid-floor (z 7).
- **Axe rack** (front wall inside): six item frames (3 columns x 2) for axes, an
  armour stand in the lumberjack's kit, a lectern for the tally book.
- **Doors**: front single dark-oak door; **loading double door** in the east wall
  onto the log yard aisle.
- Open rafters on spruce tie beams with hanging lanterns.
- **Deposit barrels** (the basement's drops, not storage): three beside the sawmill,
  (8, 3), (8, 4) and (8, 8), each over a hopper column to a copper chest below.

### Stair (no ladders)

- **Cellar stair** along the inside of the west wall (x 3), six polished-diorite
  stair treads (the vault stair) from z 3 (basement floor) climbing south to z 8;
  you step off at the top by the front door (x 3, z 9). 1 wide, 3 clear blocks of
  headroom over every tread, solid under every tread; a spruce-fence rail round the
  stairwell on the main floor. No ladders anywhere (tested). **The stair did not
  move** (the ground floor plan is unchanged); below grade the flight is a
  vestibule: solid deepslate bricks round it (x 1..2 west of it, the vestibule
  wall x 4 east of it, (3, 1) past the foot and (3, 9) behind its top), its foot at
  (3, 2) straight off the bottom tread with a lantern over it, and the iron door at
  (4, 2).

### Basement (all the storage): the stonemason vault, under the whole plot

Built like the stonemason vault (`castlekit/forms/workshop_vault`, the golem house
"one room" cellar) by the same shared builder, `castlekit/parts.py`
`storage_cellar` (the layout is `basement` in the style file):

- **Vestibule and ONE iron door**: the stair comes down inside a solid vestibule
  (x 1..4, z 1..10 less the flight and its foot); the iron door (4, 2) opens east
  off the stair's foot (3, 2) onto the door landing (5, 2); a
  **polished-blackstone button each side** (room side over the door, vestibule
  side over the foot; copper golems press only copper buttons). A lantern hangs
  over the foot.
- **Double chests 3 high in columns along the walls over a 1-row sunken strip**,
  a full-block **spacer pillar** between columns, **solid corner and end pillars**
  (deepslate tiles, floor to cornice). Runs (the reference's column rule,
  `parts.vault_columns`): the north ring z 1 (oak, spruce, birch), the vestibule
  wall's east face x 5 (jungle, acacia, dark oak), the east ring x 14 under the log
  yard (cherry + 2 spare columns), the south ring z 14 under the front yard (3 spare
  columns), and a small annex west of the room (2 spare columns). The strip is one
  continuous ring round the main room, with a step stair out of it on each side.
- **The stonemason's inner chest spine** (x 9..11, z 4..11): a wall x 10 with the
  frame band on top, chests 2 high on both faces, 3 columns a face (12 double
  chests), a frame over each.
- **54 double chests (108 chest blocks)**, was 21. **One column per wood**, 3
  double chests: logs (floor row), planks (the row above), stripped logs (the
  bottom row, in the strip): 21 chests for the 7 woods, 33 spare (empty frames:
  label them in game, e.g. sticks, saplings, slabs, more woods).
- **An item frame per chest**: on the polished-diorite band the left frame names
  the floor-row chest (the wood's log) and the right one the chest above (its
  planks); the bottom chest's frame (stripped log) hangs on its front in the strip;
  the spine chests' frames sit on the spine's band. 54 frames.
- **Sorter: 7 copper chests and 7 copper golems** (was 2), one per group of at most
  9 double chests: N (north ring, 9), V (vestibule wall, 9), E (east ring, 9),
  S (south ring, 9), W (annex, 6), P (spine west face, 6), Q (spine east face, 6).
  Every chest has a cell beside it its golem can walk to (strip or aisle, tested).
- **The reference's drop for every copper chest**: a deposit barrel on a free
  floor cell above (a frame on its lid; the three wood groups show their first
  wood's log) and a hopper column from y -1 into the copper chest below. Inside the
  hut by the sawmill: N (8, 3) and P (8, 4) beside the stonecutter, V (8, 8) beside
  the fletching table. In the front yard: S (7, 12) beside the path and W (3, 11).
  In the log yard aisle: E (12, 3) at its north end and Q (11, 12) at the cart bay.
- **Tool chest** in the annex (2, 10): spare axes and saw blades, an axe frame on
  the band and a saw frame on the cornice over it.
- Lanterns: seven over the aisles (cornice row) and one over the stair's foot.
- Plain stone: the style's weathering is applied above grade only.

| wood | column | logs (floor row) | planks (above) | stripped (bottom) |
|---|---|---|---|---|
| oak | north ring, x 6..7 | oak_log | oak_planks | stripped_oak_log |
| spruce | north ring, x 9..10 | spruce_log | spruce_planks | stripped_spruce_log |
| birch | north ring, x 12..13 | birch_log | birch_planks | stripped_birch_log |
| jungle | vestibule wall, z 3..4 | jungle_log | jungle_planks | stripped_jungle_log |
| acacia | vestibule wall, z 6..7 | acacia_log | acacia_planks | stripped_acacia_log |
| dark oak | vestibule wall, z 9..10 | dark_oak_log | dark_oak_planks | stripped_dark_oak_log |
| cherry | east ring, z 4..5 | cherry_log | cherry_planks | stripped_cherry_log |

Above grade the only change is the seven deposit barrels (and the hopper under
each in the floor or the ground); the hut, the stair and the yards are otherwise
unchanged.

### Outside

- **Grass yard with a border** (USER, Dec 2026: "grass around instead of planks",
  then "Grass with border"): the open front yard (z 11..13) is grass
  (`paving` = grass_block, was a mud-brick apron) with a **dirt path**
  (`front_path` = dirt_path, drawn by `logging_hut_decor.front_path`) from the front
  door (x 6) to the lane; the plot border keeps its **gravel lane**; the log yard
  and the cart bay under the lean-to keep their coarse dirt (`worn_ground`).
- **Covered log yard** (east lean-to, dark-oak roof falling outward): seven
  log stacks, one row per wood, uneven heights (2-3 logs), a 1-wide aisle along the
  hut wall, and the **cart bay** at the south end with a hand cart (slab bed,
  fence rails and wheels, two logs aboard).
- **Chopping / stripping yard** (front): two chopping blocks, stripped-log offcuts,
  a sawbuck with a log row and a stripped row, a water cauldron, two lantern posts.

## Block counts

Whole build (hut, basement, yards and the pad layer): deepslate_bricks 391,
stone_bricks 380 (cellar slabs; the hut's stone bricks above grade are weathered,
the cellar's are plain), deepslate_tiles 278, polished_deepslate 151, birch_planks
146, polished_diorite 126, gravel 112, chest 109 (54 double chests + the tool chest,
all in the basement), dark_oak_stairs 107, cobblestone 61, stripped_spruce_log 57,
spruce_planks 42, hopper 35 (7 drop columns of 5), coarse_dirt 34, dark_oak_log 27,
grass_block 22, lantern 13, oak_fence 12, oak_log 11, polished_diorite_stairs 10 (6
cellar treads + 4 step stairs), dark_oak_planks 9, spruce_fence 9, spruce_trapdoor 8,
copper_chest 7, barrel 7 (the deposit barrels), glass_pane 6, spruce / birch / acacia
/ cherry_log 6 each, spruce_slab 5, torch 4, pale_oak_trapdoor 4, jungle_log 4,
dirt_path 3, dark_oak_door (2-high) 3, red_carpet 3, campfire 2, spruce_stairs 2,
stonecutter 2, polished_blackstone_button 2, stripped_oak_log 2, flower_pot 2,
iron_door (2-high) 1, crafting_table, fletching_table, grindstone, lectern, cauldron
1 each. Below grade (y -2 and down) 1553 blocks. The export holds **2242 blocks**.

## Placement

- **Standalone 16 x 16 plot module.** The hut is **not in ward 1**: ward 1's
  layout is final (USER, Dec 2026). **No world site is set**.
- The export is in the **module frame**: X and Z count from the plot's north-west
  corner, Y is world Y. **Paste corner (min X, Y, Z) = X 0, Y 84, Z 0** in that
  frame, box X 0..15, Y 84..104, Z 0..15, no rotation, no mirror. In the world:
  **paste corner = plot corner X, pad Y - 8 (Y 84 with the pad at Y 92), plot
  corner Z**. Y 84 is the bottom of the slab under the sunken strip, Y 87 the
  basement floor you walk on, Y 92 the pad layer, Y 93 the walking level (USER:
  ground level 93).
- **Dig first**: the basement needs a pit under the **whole plot** (16 x 16,
  x and z 0..15, Y 84..91)
  before pasting, or paste with Litematica's replace-all so the ground there is
  replaced.
- To give it a world site, set
  `PLOT_CORNER` in `logging_hut_site.py` to the plot's world X, Z and re-export,
  or set the Litematica origin to the plot corner by hand (any 16 x 16 plot; the
  numbers just shift).
- **Orientation**: the front door, front yard and cart bay face **+Z (south)**;
  the quiet back wall with the hearth is on the north (-Z); the log yard is
  on the east. To turn the build, rotate the Litematica placement.
- The pad layer (grass, gravel lane in the 2-block border) is included at Y 92.

## Not in the files (place by hand)

- 1 armour stand, 7 copper golems and 71 item frames are entities: on the main
  level 6 axe and 2 saw frames and the 7 deposit barrels' lid frames; in the
  basement 54 chest frames (per wood column: the wood's log and planks on the band,
  its stripped log on the bottom chest; the spare ones empty) and the tool chest's
  axe and saw frames. Put the item in each; place each golem beside its copper chest
  (module frame): N (7, 3), P (7, 4), V (7, 8), S (8, 12), W (4, 12), Q (12, 12),
  E (12, 4). The 2 chopping blocks
  have no vanilla block: put a stripped oak log with an axe stuck in it, or a
  plain log.
- Chests are exported empty; put one item of the column's kind in each chest so
  the golems sort into it (they fill chests that already hold that item).

## Renders, 3D files, commands

    python -m blockrender scenes/greymantle/logging_hut_scene.py        # out/logging_hut_*.png
    python scenes/greymantle/logging_hut_export.py                      # out/logging_hut_3d/

Renders (12): iso front-left (door side), iso rear, front elevation, plan
(main level), plan_basement, two main-level cutaways, cutaway_basement (A, from
the north-west) and cutaway_basement_b (from the north-east: the west run's
fronts), section_stair (the cellar stair in section), section_chests (the north
chest run), section through the log yard. The 3D viewer
(`logging_hut_viewer.html`) is self-contained and works on phones.

## Sources

All sizes are PROPOSAL values except the plot size and usable area (USER), the
ground level Y 93 (USER) and the decision to put the storage in a basement reached
by stairs (USER, Dec 2026); the basement depth (6) and the stair line are PROPOSAL; each has its source in the style file. View-only
constants in the scene files are ESTIMATE.

## Warm palette (style only)

USER request: "a little more welcoming ... too many buildings feel industrial
with the stone and deep slate". `buildings/logging_hut.json` `roles` turn the
hut into a timber-framed cabin (block choices PROPOSAL): birch-plank walls and
gables (`wall`), stripped-spruce corner posts, wall plate and door lintel
(`frame_post`, `frame_plate`, `feature`), dark-oak shingle roofs on the gable and
the log-yard lean-to (`roof`, `roof_stairs`), dark-oak tie beams and yard posts
(`timber`), a grass yard (`paving`, see Outside), spruce shutters beside the windows
(`shutter`) and two potted red tulips by the front door (`flower_pot_plant`).
The cobblestone base course stays. The frame, shutters and pots are drawn by
`logging_hut_decor.py` (called from `logging_hut_site.build()`), which only
re-materials existing wall blocks or fills empty cells, so the layout, openings
and every functional block are unchanged. The wall is no longer stone bricks,
so the style's weathering leaves it alone. The block counts above are
the current build's (warm palette, grass yard, whole-plot basement). A window side whose shutter
cells are partly taken (the door torches) gets no shutter.
