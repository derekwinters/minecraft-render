# Logging hut and lumber store

A NEW DESIGN (proposal) in the greymantle style: the ward's lumber store, a hut
with a sawmill and a golem-sorted storage cellar plus a covered log yard. Form
`castlekit/forms/logging_hut.py` (KIND `lumber_store`), spec
`buildings/logging_hut.json`, defaults and sources in `styles/greymantle.json`
(`forms.lumber_store`).

USER decision (Dec 2026): **all storage in a basement, like the other ward
buildings** (the stonemason's vault); **stairs to the basement, not ladders**; the
**main level is decorative and functional space** (hearth, sawmill, tools), with no
chests or barrels on it. USER (Dec 2026, "Rebuild it now to match the reference"):
the basement is **the ward's shared storage-cellar design**, the golem house "one
room" cellar as the approved cottage kit basement copies it (see Basement below).

## Size

- **One plot module: 16 x 16, usable 12 x 12** (constants `MODULE`, `BORDER` in
  `logging_hut_site.py`; `usable` in the style file). Everything stays inside the
  usable 12 x 12 (module x, z 2..13).
- Hut body 9 x 9 (x 2..10, z 2..10), interior 7 x 7, walls to Y +5, ridge +10
  above the walking level.
- **Basement** under the plot's usable 12 x 12 (ring x, z 2..13, inside 10 x 10:
  the stair vestibule x 3..4 and one storage room x 6..12, z 3..12, 7 x 10), below
  the hut, the front yard and the log yard; the lanes are untouched. One storey
  down (`basement.depth` 6), floor row at y -6 (world Y 87), 4 clear rows, ceiling
  slab at y -2 under the ground (y -1); the sunken strip and the bottom chest row
  one row lower, slab to y -9 (world Y 84). Castle stone as the ward's cellars
  (golem vault option B): deepslate-brick walls on a deepslate-tile course,
  polished-deepslate floor, polished-diorite band and strip, deepslate-tile
  cornice and pillars, stone-brick slabs, polished-diorite stairs; not weathered.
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

### Stair (no ladders)

- **Cellar stair** along the inside of the west wall (x 3), six polished-diorite
  stair treads (the vault stair) from z 3 (basement floor) climbing south to z 8;
  you step off at the top by the front door (x 3, z 9). 1 wide, 3 clear blocks of
  headroom over every tread, solid under every tread; a spruce-fence rail round the
  stairwell on the main floor. No ladders anywhere (tested). **The stair's top did
  not move** (the ground floor is unchanged); below grade the flight is now a
  vestibule: solid deepslate bricks beside it (x 4) and behind its top (x 3,
  z 9..12), its foot at (4, 3) with a lantern over it, and the iron door at (5, 3).

### Basement (all the storage): the ward's storage cellar

Rebuilt to match the reference (golem_house "one room" cellar, `castlekit/forms/
workshop_vault`, as `farmhouse_ranch/cottage_kit.py` copies it), point for point:

- **Vestibule and ONE iron door**: the stair comes down behind the 1-thick
  vestibule wall (x 5, z 3..12); the iron door (5, 3) opens off the stair's foot
  (4, 3) onto the door landing (6, 3); a **polished-blackstone button each side**
  (room side over the door, vestibule side on the back wall over the foot; copper
  golems press only copper buttons). A lantern hangs over the foot.
- **Double chests 3 high in columns along the walls over a 1-row sunken strip**,
  a full-block **spacer pillar** between columns, **solid corner pillars**
  (deepslate tiles, floor to cornice). Runs (split by the reference's column rule,
  `workshop_vault._columns`): west wall x 6 (oak, spruce, birch), front wall z 12
  (jungle), east wall x 12 (acacia, dark oak, cherry). **One column per wood**, 3
  double chests: logs (floor row), planks (the row above), stripped logs (the
  bottom row, in the strip). **21 double chests (42 chest blocks)**.
- **An item frame per chest**, as the reference: on the polished-diorite band the
  left frame names the floor-row chest (the wood's log) and the right one the chest
  above (its planks); the bottom chest's frame (stripped log) hangs on its front in
  the strip. 21 frames.
- **Polished-diorite frame band** (floor + 2) and **deepslate-tile cornice**
  (floor + 3) round the ring and on the vestibule wall; the strip floor is
  polished diorite, a step stair out of each side strip (in front of a spacer).
- **Sorter**: two copper input chests on the back wall (8, 3) and (10, 3), each
  with a **copper golem** beside it (8, 4) / (10, 4): golem A serves the west and
  front runs, golem B the east run. Every chest has a cell beside it the golem can
  walk to (strip or aisle, tested), the same reach as the reference.
- **Tool chest** between the copper chests (9, 3): spare axes and saw blades, an
  axe frame on the band and a saw frame on the cornice over it.
- Lanterns: two over the aisle (cornice row) and one over the stair's foot.
- Plain stone: the style's weathering is applied above grade only.

| wood | column | logs (floor row) | planks (above) | stripped (bottom) |
|---|---|---|---|---|
| oak | west, z 4..5 | oak_log | oak_planks | stripped_oak_log |
| spruce | west, z 7..8 | spruce_log | spruce_planks | stripped_spruce_log |
| birch | west, z 10..11 | birch_log | birch_planks | stripped_birch_log |
| jungle | front, x 8..9 | jungle_log | jungle_planks | stripped_jungle_log |
| acacia | east, z 10..11 | acacia_log | acacia_planks | stripped_acacia_log |
| dark oak | east, z 7..8 | dark_oak_log | dark_oak_planks | stripped_dark_oak_log |
| cherry | east, z 4..5 | cherry_log | cherry_planks | stripped_cherry_log |

Remaining differences from the reference: no hopper column from the ground floor
into the copper chests (the cottage has none either: the ground floor above is a
workshop, not a deposit room); no inner chest spine (the room is 7 wide); 2 golems
for 21 chests (the cottage has 2 for 15, the golem house 4 for 33).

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

Whole build (hut, basement, yards and the pad layer): deepslate_bricks 296,
stone_bricks 195 (cellar slabs; the hut's stone bricks above grade are weathered,
the cellar's are plain), deepslate_tiles 171, birch_planks 146, gravel 112,
dark_oak_stairs 107, polished_deepslate 76, polished_diorite 70, cobblestone 61,
stripped_spruce_log 57, spruce_planks 45, chest 43 (21 double chests + the tool
chest, all in the basement), coarse_dirt 36, dark_oak_log 27, grass_block 24,
oak_fence 12, oak_log 11, dark_oak_planks 9, spruce_fence 9, polished_diorite_stairs
8 (6 cellar treads + 2 step stairs), lantern 8, spruce_trapdoor 8, glass_pane 6,
dark_oak_door (2-high) 3, spruce / birch / acacia / cherry_log 6 each, jungle_log 4,
spruce_slab 5, torch 4, pale_oak_trapdoor 4, dirt_path 3, red_carpet 3, iron_door
(2-high) 1, polished_blackstone_button 2, copper_chest 2, campfire 2, spruce_stairs
2, stonecutter 2, stripped_oak_log 2, flower_pot 2, crafting_table, fletching_table,
grindstone, lectern, cauldron 1 each. Below grade (y -2 and down) 891 blocks.
The export holds **1611 blocks**.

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
- **Dig first**: the basement needs a pit under the plot's usable area (12 x 12,
  x and z 2..13, Y 84..91)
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

- 1 armour stand, 2 copper golems and 31 item frames are entities: on the main
  level 6 axe and 2 saw frames; in the basement 21 chest frames (per column: the
  wood's log and planks on the band, its stripped log on the bottom chest) and the
  tool chest's axe and saw frames. Put the item in each; place each golem beside
  its copper chest (8, 4) and (10, 4) in the module frame. The 2 chopping blocks
  have no vanilla block: put a stripped oak log with an axe stuck in it, or a
  plain log.
- Chests are exported empty; put one item of the column's kind in each chest so
  the golems sort into it (they fill chests that already hold that item).

## Renders, 3D files, commands

    python -m blockrender scenes/modular-castle/logging_hut_scene.py        # out/logging_hut_*.png
    python scenes/modular-castle/logging_hut_export.py                      # out/logging_hut_3d/

Renders (12): iso front-left (door side), iso rear, front elevation, plan
(main level), plan_basement, two main-level cutaways, cutaway_basement (A, from
the north-west) and cutaway_basement_b (from the north-east: the west run's
fronts), section_stair (the cellar stair in section), section_chests (the east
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
the current build's (warm palette, grass yard, rebuilt basement). A window side whose shutter
cells are partly taken (the door torches) gets no shutter.
