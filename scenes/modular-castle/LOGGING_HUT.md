# Logging hut and lumber store

A NEW DESIGN (proposal) in the greymantle style: the ward's lumber store, a hut
with a sawmill and sorting wall plus a covered log yard. Form
`castlekit/forms/logging_hut.py` (KIND `lumber_store`), spec
`buildings/logging_hut.json`, defaults and sources in `styles/greymantle.json`
(`forms.lumber_store`).

## Size

- **One plot module: 16 x 16, usable 12 x 12** (constants `MODULE`, `BORDER` in
  `logging_hut_site.py`; `usable` in the style file). Everything stays inside the
  usable 12 x 12 (module x, z 2..13).
- Hut body 9 x 9 (x 2..10, z 2..10), interior 7 x 7, walls to Y +5, ridge +10
  above the walking level (12 blocks tall with the pad layer).
- East lean-to log yard 3 x 12 (x 11..13), front yard 9 x 3 (z 11..13).
- Every ward plot is taken, so it is **standalone**: not in `wards/v10_ward.json`.
  The ward may grow; the module drops onto any free plot.

## What is in it

- **Sorting wall** (inside back wall, z 3): seven bays, west to east oak, spruce,
  birch, jungle, acacia, dark oak, cherry. Each bay is a chest (planks) under a
  barrel (logs / offcuts) with a plank sample block and a log sample above, so the
  wood is readable at a glance.
- **Sawmill** (west wall): two stonecutters (the saws, each with a saw item frame
  above), crafting table, grindstone (axes and blades), fletching table (handles
  and sticks), two stacked offcut barrels; a stripped-log planing bench mid-floor.
- **Plank pallets** (east wall inside): slab pallets under stacked spruce, birch and
  dark oak planks.
- **Axe rack** (front wall inside): six item frames (3 columns x 2) for axes, an
  armour stand in the lumberjack's kit, a lectern for the tally book by the door.
- **Doors**: front single dark-oak door; **loading double door** in the east wall
  onto the log yard aisle.
- **Covered log yard** (east lean-to, deepslate-tile roof falling outward): seven
  log stacks, one row per wood, uneven heights (2-3 logs), a 1-wide aisle along the
  hut wall, and the **cart bay** at the south end with a hand cart (slab bed,
  fence rails and wheels, two logs aboard).
- **Chopping / stripping yard** (front): two chopping blocks, stripped-log offcuts,
  a sawbuck with a log row and a stripped row, a water cauldron, two lantern posts.

## Lumber bays: materials

Per wood (7 woods): 1 chest, 1 barrel, 1 planks, 1 log (sample blocks), 
a stack row of 2 x 2-3 logs in the yard.

| wood | planks | log | stripped log | bay column (x) |
|---|---|---|---|---|
| oak | oak_planks | oak_log | stripped_oak_log | 3 |
| spruce | spruce_planks | spruce_log | stripped_spruce_log | 4 |
| birch | birch_planks | birch_log | stripped_birch_log | 5 |
| jungle | jungle_planks | jungle_log | stripped_jungle_log | 6 |
| acacia | acacia_planks | acacia_log | stripped_acacia_log | 7 |
| dark oak | dark_oak_planks | dark_oak_log | stripped_dark_oak_log | 8 |
| cherry | cherry_planks | cherry_log | stripped_oak_log (no cherry strip drawn) | 9 |

Whole-build counts (hut + yards, no pad layer): stone_bricks 126 (weathered mix
with 34 cracked, 20 mossy), deepslate_tile_stairs 108, deepslate_tiles 9,
cobblestone 29, spruce_log 31, oak_log 12, birch / acacia / cherry_log 7 each,
jungle / dark_oak_log 5 each, stripped_spruce_log 6, stripped_oak_log 2,
barrel 9, chest 7, oak_fence 12, spruce_fence 5, spruce_slab 8, glass_pane 6,
lantern 5, torch 4, dark_oak_door 3, stonecutter 2, crafting_table,
grindstone, fletching_table, lectern, cauldron 1 each. Pad layer adds gravel
112, grass_block 29, coarse_dirt 36, smooth_stone 27 (the export holds 751 blocks).

## Placement

- The export is in world coordinates. **Paste corner (min X, Y, Z) = X 2720,
  Y 92, Z -224**, box X 2720..2735, Y 92..103, Z -224..-209, no rotation, no
  mirror. Y 92 is the pad layer, Y 93 the walking level (USER: ground level 93).
- That corner is a PLACEHOLDER (ESTIMATE): chunk (170, -14), the chunk just east of
  the ward walls (ward chunks 164..168), because no plot is free. Change
  `SITE_CHUNK` in `logging_hut_site.py` and re-export, or paste the schematic at
  the corner you choose (any 16 x 16 spot; the numbers just shift).
- **Orientation**: the front door, front yard and cart bay face **+Z (south)**;
  the quiet back wall with the sorting wall is on the north (-Z); the log yard is
  on the east. To turn the build, rotate the Litematica placement.
- The pad layer (grass, gravel lane in the 2-block border) is included at Y 92.

## Not in the files (place by hand)

- 1 armour stand, 8 item frames (6 axe, 2 saw; put an axe / saw in each) are
  entities; the 2 chopping blocks have no vanilla block: put a stripped oak log
  with an axe stuck in it, or a plain log.
- Chests and barrels are exported empty; fill them (planks in chests, logs in
  barrels).

## Renders, 3D files, commands

    python -m blockrender scenes/modular-castle/logging_hut_scene.py        # out/logging_hut_*.png
    python scenes/modular-castle/logging_hut_export.py                      # out/logging_hut_3d/

Renders: iso front-left (door side), iso rear, front elevation, plan, two
interior cutaways, section through the log yard. The 3D viewer
(`logging_hut_viewer.html`) is self-contained and works on phones.

## Sources

All sizes are PROPOSAL values except the plot size and usable area (USER) and
the ground level Y 93 (USER); each has its source in the style file. View-only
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
greymantle palette's; the export now holds 763 blocks (751 before: +10 shutters,
+2 flower pots, and the materials swap 1 for 1).
