# Logging hut and lumber store

A NEW DESIGN (proposal) in the greymantle style: the ward's lumber store, a hut
with a sawmill and sorting wall plus a covered log yard. Form
`castlekit/forms/logging_hut.py` (KIND `lumber_store`), spec
`buildings/logging_hut.json`, defaults and sources in `styles/greymantle.json`
(`forms.lumber_store`).

USER decision (Dec 2026): **all storage in a basement, like the other ward
buildings** (the stonemason's vault); **stairs to the basement, not ladders**; the
**main level is decorative and functional space** (hearth, sawmill, tools), with no
chests or barrels on it.

## Size

- **One plot module: 16 x 16, usable 12 x 12** (constants `MODULE`, `BORDER` in
  `logging_hut_site.py`; `usable` in the style file). Everything stays inside the
  usable 12 x 12 (module x, z 2..13).
- Hut body 9 x 9 (x 2..10, z 2..10), interior 7 x 7, walls to Y +5, ridge +10
  above the walking level.
- **Basement** under the whole hut body (x 2..10, z 2..10, interior 7 x 7): one
  storey down (`basement.depth` 6, PROPOSAL), floor row at y -6 (world Y 87), 4
  clear rows, vault ceiling at y -2 under the plank floor, slab to y -8 (world Y 85).
  Same materials as the stonemason's vault: deepslate-brick walls on a
  deepslate-tile course, polished deepslate floor, stone-brick ceiling.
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
  headroom over every tread; a spruce-fence rail round the stairwell on the main
  floor. No ladders anywhere (tested).

### Basement (all the storage)

- **Sorting wall** (east wall, x 9, z 3..9): seven bays, north to south oak,
  spruce, birch, jungle, acacia, dark oak, cherry. Each bay is a chest (planks)
  under a barrel (logs / offcuts) with a plank sample and a log sample above, so
  the wood is readable at a glance.
- **Plank pallets** (north wall): slab pallets under stacked spruce, birch and
  dark-oak planks.
- **Offcut barrels**: two stacked at x 8, z 3.
- **Tool chest** (back by the stair foot, x 5, z 9): spare axes and saw blades,
  an axe item frame on it.
- Two hanging lanterns.

### Outside

- **Covered log yard** (east lean-to, deepslate-tile roof falling outward): seven
  log stacks, one row per wood, uneven heights (2-3 logs), a 1-wide aisle along the
  hut wall, and the **cart bay** at the south end with a hand cart (slab bed,
  fence rails and wheels, two logs aboard).
- **Chopping / stripping yard** (front): two chopping blocks, stripped-log offcuts,
  a sawbuck with a log row and a stripped row, a water cauldron, two lantern posts.

## Lumber bays: materials

Per wood (7 woods): 1 chest, 1 barrel, 1 planks, 1 log (sample blocks), 
a stack row of 2 x 2-3 logs in the yard.

| wood | planks | log | stripped log | basement bay row (z, at x 9) |
|---|---|---|---|---|
| oak | oak_planks | oak_log | stripped_oak_log | 3 |
| spruce | spruce_planks | spruce_log | stripped_spruce_log | 4 |
| birch | birch_planks | birch_log | stripped_birch_log | 5 |
| jungle | jungle_planks | jungle_log | stripped_jungle_log | 6 |
| acacia | acacia_planks | acacia_log | stripped_acacia_log | 7 |
| dark oak | dark_oak_planks | dark_oak_log | stripped_dark_oak_log | 8 |
| cherry | cherry_planks | cherry_log | stripped_oak_log (no cherry strip drawn) | 9 |

Whole-build counts (hut, basement and yards; the pad layer under the hut is
replaced by the basement): deepslate_bricks 212, stone_bricks 206 (weathered mix
with 50 cracked, 31 mossy, 3 chiseled), deepslate_tile_stairs 107, cobblestone 61,
spruce_planks 49, polished_deepslate 44, deepslate_tiles 41, spruce_log 30,
oak_log 12, birch / acacia / cherry_log 7 each, jungle / dark_oak_log 5 each,
stripped_spruce_log 6, stripped_oak_log 2, polished_diorite_stairs 6 (the cellar
stair), barrel 9, chest 8 (all in the basement), oak_fence 12, spruce_fence 9,
spruce_slab 8, lantern 7, glass_pane 6, dark_oak_door (2-high) 3, torch 4,
stonecutter 2, campfire 2, crafting_table, grindstone, fletching_table, lectern,
cauldron 1 each. Outside the hut: gravel 112, coarse_dirt 36, smooth_stone 27.
The export holds **1165 blocks**.

## Placement

- **Standalone 16 x 16 plot module.** The hut is **not in ward 1**: ward 1's
  layout is final (USER, Dec 2026). **No world site is set**.
- The export is in the **module frame**: X and Z count from the plot's north-west
  corner, Y is world Y. **Paste corner (min X, Y, Z) = X 0, Y 85, Z 0** in that
  frame, box X 0..15, Y 85..104, Z 0..15, no rotation, no mirror. In the world:
  **paste corner = plot corner X, pad Y - 7 (Y 85 with the pad at Y 92), plot
  corner Z**. Y 85 is the bottom of the basement slab, Y 87 the basement floor you
  walk on, Y 92 the pad layer, Y 93 the walking level (USER: ground level 93).
- **Dig first**: the basement needs a pit under the hut body (9 x 9, Y 85..92)
  before pasting, or paste with Litematica's replace-all so the ground there is
  replaced.
- To give it a world site, set
  `PLOT_CORNER` in `logging_hut_site.py` to the plot's world X, Z and re-export,
  or set the Litematica origin to the plot corner by hand (any 16 x 16 plot; the
  numbers just shift).
- **Orientation**: the front door, front yard and cart bay face **+Z (south)**;
  the quiet back wall with the sorting wall is on the north (-Z); the log yard is
  on the east. To turn the build, rotate the Litematica placement.
- The pad layer (grass, gravel lane in the 2-block border) is included at Y 92.

## Not in the files (place by hand)

- 1 armour stand, 9 item frames (6 axe and 2 saw on the main level, 1 axe on the
  basement tool chest; put an axe / saw in each) are entities; the 2 chopping blocks have no vanilla block: put a stripped oak log
  with an axe stuck in it, or a plain log.
- Chests and barrels are exported empty; fill them (planks in chests, logs in
  barrels).

## Renders, 3D files, commands

    python -m blockrender scenes/modular-castle/logging_hut_scene.py        # out/logging_hut_*.png
    python scenes/modular-castle/logging_hut_export.py                      # out/logging_hut_3d/

Renders (11): iso front-left (door side), iso rear, front elevation, plan
(main level), plan_basement, two main-level cutaways, cutaway_basement,
section_stair (the cellar stair in section), section_sorting (the basement
sorting wall), section through the log yard. The 3D viewer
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
(`timber`), a mud-brick apron (`paving`), spruce shutters beside the windows
(`shutter`) and two potted red tulips by the front door (`flower_pot_plant`).
The cobblestone base course stays. The frame, shutters and pots are drawn by
`logging_hut_decor.py` (called from `logging_hut_site.build()`), which only
re-materials existing wall blocks or fills empty cells, so the layout, openings
and every functional block are unchanged. The wall is no longer stone bricks,
so the style's weathering leaves it alone. The block counts above are the
greymantle palette's; the export now holds 1175 blocks (1165 before: +8 shutters,
+2 flower pots, and the materials swap 1 for 1). A window side whose shutter
cells are partly taken (the door torches) gets no shutter.
