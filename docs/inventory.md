# Collection inventory

Index of every structure designed for the collection. One row per structure.
Index only: no build code lives here. Build code stays on each build's branch.
All paths are relative: "project files" means the shared project folder
(`modular-castle/`, `farmhouse/`, `logging-hut/` and so on).

Placement comes from `ward-layout/ward_map.md` (project files). Plot (i, j) is
chunk (165 + i, -14 + j); plots are 16 x 16 (usable 12 x 12 inside a 2-block
lane border). Paste corner = min X, lowest Y, min Z. Pad Y is 92.

## Greymantle ward and related builds

| Building | Footprint / size | Ward plot / chunk address / paste corner | Status | PR / branch | Viewer / files |
|---|---|---|---|---|---|
| Armory (and smithy) | 1 plot, 16 x 16 (12 x 12 usable); model height unknown | Plot 0,0; chunk 165,-14; paste 2640,92,-224 | built in ward style (PR 9, open) | PR 9; `claude/project-thread-vboszw` | `modular-castle/3d/armory/armory_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/armory/` |
| Stonemason (over the stone vault) | 1 plot, 16 x 16; vault dug to Y 84, box Y 84..108 | Plot 2,1; chunk 167,-13; paste 2672,84,-208 | built in ward style (PR 8, open) | PR 8; `claude/stonemason-greymantle` | `modular-castle/3d/stonemason/stonemason_viewer.html` (+ `.litematic`, `.nbt`, `.obj`); `modular-castle/golem-vaults/` |
| Kitchen house | 1 plot, 16 x 16; 786 blocks | Plot 1,2; chunk 166,-12; paste 2656,92,-192 | built in ward style (PR 7, open) | PR 7; `claude/project-thread-u106r0` | `modular-castle/3d/kitchen-house/kitchen_viewer.html` (+ `.litematic`, `.nbt`, `.obj`) |
| Enchanting tower | 1 plot, 16 x 16; 11 x 11 tower, box Y 91..137; 2,120 blocks | Plot 1,1; chunk 166,-13; paste 2656,91,-208 | built in ward style (PR 10, open) | PR 10; `claude/project-thread-dstlzq` | `modular-castle/3d/enchant-tower/enchant_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `enchant_with_curtain.*`); `modular-castle/enchant-tower/` |
| Lava house with smelting hall | 1 plot, 16 x 16; box Y 92..112 | Plot 3,2; chunk 168,-12; paste 2688,92,-192 | built in ward style (PR 12, open) | PR 12; `build/lava-house` | `modular-castle/3d/lava-house/lava_house_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/lava-house/` |
| Nether portal room (lava house variant) | 1 plot (lava house plot), 16 x 16; size otherwise unknown | Plot 3,2 (alternative to the lava house); chunk 168,-12; paste 2688,92,-192 | built in ward style (PR 13, open) | PR 13; `build/portal-room` | `modular-castle/portal-room/lava_house_portal_room_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/portal-room-v2/` |
| Logging hut and lumber store | Plot module 16 x 16; hut 9 x 9, interior 7 x 7, walls to +5, ridge +10; log yard 3 x 12 | Not placed in the ward map (no free plot); paste corner in `logging-hut/logging_hut_placement.txt` | built in ward style (PR 11, open) | PR 11; `claude/project-thread-adcpzq` | `logging-hut/logging_hut_viewer.html` (+ `logging_hut.litematic`, `.nbt`, `.obj`); `logging-hut/LOGGING_HUT.md` |
| Farmhouse, design A: keeper's house on the animal farm | House 12 x 8 on the animal farm plots; export paste corner 2642,92,-208 | Animal farm plots 0,1+0,2+0,3; chunk 165,-13 (+2 S); paste 2640,92,-208 | designed (no PR yet; two farmhouse designs still being merged) | none found; commit on `claude/project-thread-b23uc5` | `modular-castle/farmhouse/farmhouse_viewer.html` (+ `farmhouse.litematic`, `.nbt`, `.obj`, `farmhouse_with_curtain.*`); `modular-castle/farmhouse/farmhouse_notes.md` |
| Farmhouse, design B: keeper's house and farm store (standalone plot) | Plot 16 x 16, house 12 x 12; model box 16 x 22 x 16; 1,701 blocks | Not in ward map (needs the ward widened); default chunk 169,-11; paste 2704,92,-176 | designed (no PR yet; two farmhouse designs still being merged) | none found; commit on `claude/project-thread-gfo8cy` | `farmhouse/3d/farmhouse_viewer.html` (+ `farmhouse.litematic`, `.nbt`, `.obj`); `farmhouse/README.md` |
| Food farm (1 x 3 layout) | Plots 1,3+2,3+3,3: 48 x 16 (usable 44 x 12 approx.) | Plots 1,3+2,3+3,3; chunk 166,-11 (+2 E); paste 2656,92,-176 | designed (placed in ward map; no PR of its own found) | ward layout on `claude/project-thread-g2nuf3`; plans in `modular-castle/farms/` | `modular-castle/farms/` (renders); `ward-layout/ward_map.md` |
| Animal pen / farm | Plots 0,1-0,3: 16 x 48 (usable 12 x 44) | Plots 0,1+0,2+0,3; chunk 165,-13 (+2 S); paste 2640,92,-208 | designed (placed in ward map; no PR of its own found) | ward layout on `claude/project-thread-g2nuf3` | `modular-castle/farms/` (renders); `ward-layout/ward_map.md` |
| Fountain (courtyard) | 1 plot, 16 x 16; height unknown | Plot 1,0; chunk 166,-14; paste 2656,92,-224 | designed (placed in ward map; no PR of its own found) | in the ward file (`v10_ward.json`); no PR found | none found in project files |
| Gate court | 1 plot, 16 x 16; height unknown | Plot 2,0; chunk 167,-14; paste 2672,92,-224 | designed (placed in ward map; no PR of its own found) | in the ward file (`v10_ward.json`); no PR found | `modular-castle/gatehouse-guide/` (gatehouse, related) |
| Tall tower house | 1 plot, 16 x 16; storeys of 6 rows (catalog); total height unknown | Plot 2,2; chunk 167,-12; paste 2672,92,-192 | designed (placed in ward map; no PR of its own found) | in the ward file (`v10_ward.json`); no PR found | `modular-castle/tower-house/` (renders) |
| Stable (3 stalls and paddock) | Plots 3,0+3,1: 16 x 32; box 14 x 9 x 30, 871 blocks | Plots 3,0+3,1; chunk 168,-14 (+1 S); paste 2688,92,-224 | designed (placed in ward map; no PR of its own found) | in the ward file (`v10_ward.json`); no PR found | `modular-castle/3d/stable/stable_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `stable_with_curtain.*`) |
| Cliffside dock and boathouse | Cliff 7 blocks above the water; other sizes unknown | None: not part of the castle ward; site is a small cliff in front of the castle | in progress, being designed in another thread; not part of the castle ward | none yet | `cliff-concepts/` (project files; concept material, not confirmed to be this design) |

## Other builds

| Building | Footprint / size | Placement | Status | PR / branch | Viewer / files |
|---|---|---|---|---|---|
| Dwarven castle | unknown | Own build, not in the ward map | built (PR 1, open) | PR 1; `build/dwarven-castle` | `dwarven-castle/` (renders: plan, elevation, isometrics); scenes in `scenes/dwarven_castle/` on the branch |
| Ward framework: greymantle style and layered tooling | Not a structure (shared style and tooling) | Defines the ward grid used above | built (PR 6, open) | PR 6; `claude/project-thread-bqcnw0` | `modular-castle/catalog.md` (spec) |

## Pending changes (not applied)

- Kitchen house: Derek may replace the back mini farm (herb and crop yard) with
  outdoor seating, or with a small crop corner with a table. Not to be applied
  until Derek confirms.

## Keeping this inventory updated

- Every new structure gets a row in the same change that adds it (or as soon as
  its design thread starts, with status "in progress").
- Update the row when status moves: in progress, designed, built in ward style
  (PR n, open), merged.
- Fill the plot, chunk address and paste corner from the ward map; write
  "unknown" instead of guessing a size.
- Use relative paths only. No URLs and no session links in this file.
- Queue anything Derek has not confirmed under "Pending changes (not applied)".
