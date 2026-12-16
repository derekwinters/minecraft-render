# Collection inventory

Index of every structure designed for the collection. One row per structure.
Index only: no build code lives here. Each style's code lives on main in
`scenes/<style>/`.
All paths are relative: "project files" means the shared project folder
(`modular-castle/`, `farmhouse/`, `logging-hut/` and so on).

Placement comes from `ward-layout/ward_map.md` (project files). Plot (i, j) is
chunk (165 + i, -14 + j); plots are 16 x 16 (usable 12 x 12 inside a 2-block
lane border). Paste corner = min X, lowest Y, min Z. Pad Y is 92 (walking level
Y 93); a building with a basement pastes from below the pad (logging hut: Y 85,
i.e. pad Y - 7; farmhouse cottage: Y 84). The logging hut is not in ward 1: it is a
standalone 16 x 16 plot module with no world site set, so its paste corner is given
relative to its plot's north-west corner. The farmhouse cottage is on ward plot 3,2
(Dec 2026).

## Greymantle ward and related builds

| Building | Footprint / size | Ward plot / chunk address / paste corner | Status | PR / branch | Viewer / files |
|---|---|---|---|---|---|
| Armory (and smithy) | 1 plot, 16 x 16 (12 x 12 usable); model height unknown | Plot 0,0; chunk 165,-14; paste 2640,92,-224 | merged (PR 9) | PR 9; `claude/project-thread-vboszw` | `modular-castle/3d/armory/armory_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/armory/` |
| Stonemason (over the stone vault) | 1 plot, 16 x 16; vault dug to Y 84, box Y 84..108 | Plot 2,1; chunk 167,-13; paste 2672,84,-208 | merged (PR 8) | PR 8; `claude/stonemason-greymantle` | `modular-castle/3d/stonemason/stonemason_viewer.html` (+ `.litematic`, `.nbt`, `.obj`); `modular-castle/golem-vaults/` |
| Kitchen house | 1 plot, 16 x 16; 786 blocks | Plot 1,2; chunk 166,-12; paste 2656,92,-192 | merged (PR 7) | PR 7; `claude/project-thread-u106r0` | `modular-castle/3d/kitchen-house/kitchen_viewer.html` (+ `.litematic`, `.nbt`, `.obj`) |
| Enchanting tower | 1 plot, 16 x 16; 11 x 11 tower, box Y 91..137; 2,120 blocks | Plot 1,1; chunk 166,-13; paste 2656,91,-208 | merged (PR 10) | PR 10; `claude/project-thread-dstlzq` | `modular-castle/3d/enchant-tower/enchant_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `enchant_with_curtain.*`); `modular-castle/enchant-tower/` |
| Lava house with smelting hall | 1 plot, 16 x 16; box Y 92..112 | Plot 3,1 (moved from 3,2, Dec 2026); chunk 168,-13; paste 2688,92,-208 | merged (PR 12) | PR 12; `build/lava-house` | `modular-castle/3d/lava-house/lava_house_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/lava-house/` |
| Nether portal room (lava house variant) | 1 plot (lava house plot), 16 x 16; size otherwise unknown | Plot 3,1 (alternative to the lava house, moved with it from 3,2, Dec 2026); chunk 168,-13; paste 2688,92,-208 | merged (PR 13) | PR 13; `build/portal-room` | `modular-castle/portal-room/lava_house_portal_room_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `_with_curtain.*`); `modular-castle/portal-room-v2/` |
| Logging hut and lumber store | Plot module 16 x 16; hut 9 x 9, interior 7 x 7, walls to +5, ridge +10; basement: the stonemason-style vault under the whole 16 x 16 plot (floor Y 87), 54 double chests, 7 copper golems, 7 deposit barrels dropping into the copper chests; log yard 3 x 12; box 16 x 21 x 16, 2,242 blocks | Standalone 16 x 16 plot module; not in ward 1; no world site set: paste corner = plot corner X, Y 85 (pad Y - 7), plot corner Z | first design merged (PR 11); basement redesign (storage in the basement, stairs, no ladders) built, PR to come; whole-plot stonemason vault (Dec 2026) on `claude/project-thread-dnuqhb` | PR 11; basement redesign on `claude/project-thread-ua5kbp` | `logging-hut/basement/logging_hut_viewer.html` (+ `logging_hut.litematic`, `.nbt`, `.obj`, placement note); `logging-hut/basement/LOGGING_HUT.md` |
| Farmhouse: keeper's house and farm store (designs A and B merged into one) | Plot 16 x 16, house 12 x 12, two storeys and a loft over a basement (floor Y 87); box 16 x 29 x 16, 2,333 blocks | Standalone 16 x 16 plot module; not in ward 1; no world site set: paste corner = plot corner X, Y 85 (pad Y - 7), plot corner Z | designed: storage in the basement, stairs, no ladders; PR to come | `claude/project-thread-ua5kbp` | `farmhouse/basement/farmhouse_viewer.html` (+ `farmhouse.litematic`, `.nbt`, `.obj`, placement note); `farmhouse/basement/README.md` |
| Farmhouse cottage, spruce (approved kit design; an alternative to the farmhouse above, which is unchanged) | Plot 16 x 16 with a grass ring; house 8 x 6 + full-width front porch 8 x 2, 1.5 storeys with two dormers (ridge Y 103), basement: the stonemason-style vault under the whole 16 x 16 plot (14 x 14 inside, floor Y 87); box 16 x 23 x 16, 2,221 blocks + 59 hand-placed entities. Materials: spruce board-and-batten, stripped-spruce trim, mud-brick plinth, dark-oak roof, birch porch deck with oak fence posts and rails; inside oak floors, dark-oak furniture. Function: kitchen, hearth and dining on the main floor, three beds upstairs, all the farm storage in the basement, built as the castle's storage cellars (golem house one-room model, in its castle stone: deepslate-brick walls, diorite frame band, polished-deepslate floor): one room behind one iron door, 45 labelled double chests (3 high in columns along the four rings with spacer pillars over a sunken strip, and the stonemason's inner spine 2 high), 6 copper chests with golems, a deposit barrel in the kitchen dropping into the crops' copper chest, compost bay, tool and feed store; stairs, no ladders | Plot 3,2 (Dec 2026: "put the farmhouse where the lava house was"); chunk 168,-12; paste 2688,84,-192. The spruce finish is the alternative to the white one placed in the ward | approved design for the kit (Dec 2026, Derek); interior and basement designed; whole-plot stonemason vault | `claude/project-thread-qjdqic` (PR 22) | `farmhouse/cottage-kit/spruce/farmhouse_cottage_spruce_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, placement note, renders); `farmhouse/cottage-kit/spruce/README.md`; `farmhouse/cottage-kit/compare/` |
| Farmhouse cottage, white pale oak (approved kit design; same plan as the spruce cottage) | As the spruce cottage: house 8 x 6 + porch 8 x 2, 1.5 storeys, basement: the same whole-plot vault, floor Y 87; box 16 x 23 x 16, 2,221 blocks + 59 hand-placed entities. Materials: pale-oak boards, stripped pale-oak trim, red-brick plinth and chimney, dark-oak roof, green (oxidized copper) shutters, spruce porch deck with pale-oak fence posts and rails; inside spruce floors, pale-oak furniture; the same castle-stone storage cellar. Function: as the spruce cottage | Plot 3,2 (Dec 2026); chunk 168,-12; paste 2688,84,-192. The finish placed in the ward (`wards/v10_ward.json`, placement `farmhouse`); its storage cellar runs under the whole plot, on the east under the inner half of the curtain | in the ward (Dec 2026); approved design for the kit (Dec 2026, Derek); interior and basement designed; whole-plot stonemason vault | `claude/project-thread-qjdqic` (PR 22) | `farmhouse/cottage-kit/white-pale-oak/farmhouse_cottage_white_pale_oak_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, placement note, renders); `farmhouse/cottage-kit/white-pale-oak/README.md`; `farmhouse/cottage-kit/compare/` |
| Food farm (1 x 3 layout) | Plots 1,3+2,3+3,3: 48 x 16 (usable 44 x 12 approx.) | Plots 1,3+2,3+3,3; chunk 166,-11 (+2 E); paste 2656,92,-176 | designed (placed in ward map; no PR of its own found) | settled ward layout on `claude/project-thread-ua5kbp`; plans in `modular-castle/farms/` | `modular-castle/farms/` (renders); `ward-layout/ward_map.md` |
| Animal pen / farm | Plots 0,1-0,3: 16 x 48 (usable 12 x 44) | Plots 0,1+0,2+0,3; chunk 165,-13 (+2 S); paste 2640,92,-208 | designed (placed in ward map; no PR of its own found) | settled ward layout on `claude/project-thread-ua5kbp` | `modular-castle/farms/` (renders); `ward-layout/ward_map.md` |
| Fountain (courtyard) | 4 x 4 basin (2 x 2 water) in the gate court; was 1 plot, 16 x 16 | In the gate court, plot 2,0 (chunk 167,-14), east of the main route (Dec 2026: "move it to the gate courtyard"); its old plot 3,1 now holds the lava house | designed (gate court variant `fountain`) | in the ward file (`wards/v10_ward.json`, `buildings/gate_court.json`) | `ward-layout/rearrange/` (before / after maps) |
| Gate court (with the fountain basin, Dec 2026) | 1 plot, 16 x 16; height unknown | Plot 2,0; chunk 167,-14; paste 2672,92,-224 | designed (placed in ward map; no PR of its own found) | in the ward file (`wards/v10_ward.json`, settled layout on `claude/project-thread-ua5kbp`); no PR of its own | `modular-castle/gatehouse-guide/` (gatehouse, related) |
| Tall tower house | 1 plot, 16 x 16; storeys of 6 rows (catalog); total height unknown | Plot 2,2; chunk 167,-12; paste 2672,92,-192 | designed (placed in ward map; no PR of its own found) | in the ward file (`wards/v10_ward.json`, settled layout on `claude/project-thread-ua5kbp`); no PR of its own | `modular-castle/tower-house/` (renders) |
| Stable (3 stalls and paddock) | Plots 3,0+3,1: 16 x 32; box 14 x 9 x 30, 871 blocks | Plots 3,0+3,1; chunk 168,-14 (+1 S); paste 2688,92,-224 | designed (placed in ward map; no PR of its own found) | in the ward file (`wards/v10_ward.json`, settled layout on `claude/project-thread-ua5kbp`); no PR of its own | `modular-castle/3d/stable/stable_viewer.html` (+ `.litematic`, `.nbt`, `.obj`, `stable_with_curtain.*`) |
| Cliffside dock and boathouse | Cliff 7 blocks above the water; other sizes unknown | None: not part of the castle ward; site is a small cliff in front of the castle | merged (PR 15); not part of the castle ward | PR 15; `build/cliff-dock` | `cliff-concepts/` (project files; concept material, not confirmed to be this design) |
| Lighthouse (proposal) | Tall, skinny round tower 7 wide tapering to 5, lantern 5 wide, bare glass (no gallery, no railing), top 38 above the clifftop; newel (spiral) stair all the way up into the lantern, with top-half slab landings, round the newel that carries the lamp (no ladder); keeper's cottage 7 x 5; on a headland of a 7-high sea cliff; box 39 x 48 x 35, 10,800 blocks incl. terrain; all sizes estimates | None: standalone, no site chosen; design y = in-game y (water surface 63): paste corner X -16, Y 60, Z -21 at offset 0 | designed (Dec 2026), made thinner, then the gallery and the fence railing removed, then the stair carried up into the lantern room (no ladder), then slab landings, after feedback: full render set and 3D files; PR open | `claude/project-thread-0n3g51` | `lighthouse/` (project files: renders, `lighthouse_viewer.html`, `.litematic`, `.nbt`, placement note); scenes in `scenes/greymantle/lighthouse/` |
| Ward stone bridge (concept: short span and long span) | Deck 5 wide (walk 3), walking level 6 above the water; short span 9 clear on shore abutments (21 long with wingwalls); long span 35 clear, 3 arches on 2 piers with cutwaters (47 long); flat deck (default) or stepped deck option (+2 short, +3 long, half-block slab steps); all sizes estimates | None: standalone, no site chosen; same design over water or over land | concept renders only (Dec 2026); PR #54 | `claude/project-thread-tkvndn` | `bridges/ward-stone/` (renders and contact sheet); scenes in `scenes/greymantle/bridges/ward-stone/` |
| Ward keep (a 100-block keep tower in the ward stone style) | 2 x 2 plot, 32 x 32; base 24 x 24 centred with a 4-block free ring; three 24-tall tiers stepping in 2 per side (24, 20, 16, spire drum 12), each two 12-tall storeys (2-thick slabs, 10 clear) with paired Gothic windows above the base (slits in the base); spire with 2 x 2 beacons on a 4 x 4 iron layer, top 100 above the ground; gatehouse with portcullis on the front (assumption: door or gatehouse still open); detailing is an estimate; box 32 x 102 x 32, 17,228 blocks; interior floors only, no stairs or furnishings | None: no plot chosen; 3D files in the plot frame (X, Z from the plot's north-west corner, gate to the north, walking level Y 93): paste corner = plot corner X, Y 91, plot corner Z | design approved (100-block keep, Dec 2026); full render set and 3D files; PR to come | `claude/project-thread-5qjvrf` | `keep/` (project files: renders, `ward_keep_viewer.html`, `.litematic`, `.nbt` tiles, placement note); scenes in `scenes/greymantle/ward-keep/` |
| Ward keep, 75-block variant (the chosen height alternative of the ward keep) | Same plot, base, palette and detailing as the 100; top of the beacon 75. Two tiers: 24 / 24 tall (24 x 24 base, 20 x 20 upper shaft, 4 storeys), a bigger spire: 16 x 16 drum (13 rows, paired belfry openings) and a six-ring pyramid at 2 rows per ring; 15,204 blocks. A three-tier 75 (24 / 12 / 12) was tried and not chosen | None: concept renders only, no plot chosen and no 3D files | chosen by the user over the three-tier 75 (Dec 2026) | PR 63; `claude/project-thread-d4bqfu` | `keep75/final/` (project files: renders); scene `keep75_concept.py` in `scenes/greymantle/ward-keep/` |
| Watch tower (a frontier sentry outpost) | One 16 x 16 plot; a 7 x 7 stone tower 31 tall to the finial (guard room, bunk room, armoury, 7 floor to floor; one ladder), a 9 x 9 corbelled lookout platform with a signal brazier, lantern pinnacles, a bell and a 7 x 7 deepslate-tile pyramid roof on four posts; a walled yard with a 3-wide gate, a well, a lean-to supply shed, a trough and a woodpile; every size but the plot and the roof posts' height an estimate; box 16 x 35 x 16, 1,592 blocks | None: no site chosen; 3D files in the plot frame (X, Z from the plot's north-west corner, gate to the north, walking level Y 93): paste corner = plot corner X, Y 89, plot corner Z | approved by the user (Dec 2026); full render set and 3D files | PR 76; `claude/project-thread-xrvvch` | `watch-tower/` (project files: renders, `watch_tower_viewer.html`, `.litematic`, `.nbt`, placement note); scenes in `scenes/greymantle/watch-tower/` |

## Other builds

| Building | Footprint / size | Placement | Status | PR / branch | Viewer / files |
|---|---|---|---|---|---|
| Dwarven castle | unknown | Own build, not in the ward map | built (PR 1, open) | PR 1; `build/dwarven-castle` | `dwarven-castle/` (renders: plan, elevation, isometrics); scenes in `scenes/dwarven_castle/` on the branch |
| Stone arch bridge (concept: a ward-palette sibling of the ward stone bridge; chosen design pointed (gothic) arches with the fence parapet; round, segmental and flat-lintel arches and posts or solid parapets kept as options; flat or stepped deck) | Deck 5 wide (walk 3); deck 5 to 8 above the water by arch style; short span 6 to 13 clear on shore abutments; long span 37 to 48 clear on 2 or 4 piers with upstream cutwaters (47 to 64 long); stepped deck crowns +2 (short) and +3 (long); all sizes estimates | None: standalone, no site chosen; same design over water or over land | concept renders only (Dec 2026); PR open | `claude/project-thread-btw2lf` | `bridges/stone-arch/` (renders); scenes in `scenes/greymantle/bridges/stone-arch/` |
| Dwarven bridge (concept in the dwarven castle style: deepslate bricks and tiles, tuff frames and arch rings, chiseled tuff keystones, weathered copper on the tower crowns and lantern caps, gate towers at each end) | Road 5 wide, walking surface 7 above the water; short span 11 clear, one arch on shore abutments; long span 43 clear, three 11-wide arches on two 5-wide piers with pointed cutwaters (square footings over land); flat deck (default) or stepped deck option (half-block slab ramp, +2 short, +3 long); merlon parapet (default) or wall railing option (deepslate brick wall, tuff brick wall posts); all sizes estimates | None: standalone, no site chosen; same design over water or over land | concept renders only (Dec 2026); PR #50 | `claude/project-thread-641vxv` | `bridges/dwarven/` (renders and parapet comparison); scenes in `scenes/dwarven/bridge/` |
| Ward framework: greymantle style and layered tooling | Not a structure (shared style and tooling) | Defines the ward grid used above | merged (PR 6) | PR 6; `claude/project-thread-bqcnw0` | `modular-castle/catalog.md` (spec) |

## Decisions applied

- Dec 2026, Derek: the logging hut and the farmhouse keep all their storage in a
  basement like the other ward buildings, reached by stairs (no ladders); their
  main level is decorative and functional space.
- Dec 2026, Derek: ward 1's layout is final; nothing is added to it. Buildings
  not in ward 1 (logging hut, farmhouse, cottages) are standalone plot modules
  with no world site; ward planning beyond ward 1 is out of scope here.
  (Superseded for the farmhouse by the rearrangement below.)
- Dec 2026, Derek: "let's get rid of the fountain or move it to the gate courtyard.
  Move the lava house down, and put the farmhouse where the lava house was." The
  fountain is now a small basin in the gate court (plot 2,0), the lava house moved
  from plot 3,2 to 3,1 (the old fountain plot), and the farmhouse cottage (white
  pale oak) is on plot 3,2. The logging hut stays standalone.
- The ward map follows the settled plot layout (`ward-layout/ward_map.md`).
- Dec 2026, Derek: the big stonemason basement everywhere: the logging hut and the
  cottages get the stonemason-style storage vault under their whole plot. The old oak
  farmhouse and the ranch concepts are retired and left as they are.
- Dec 2026, Derek: the dormer cottage is approved for the kit in two finishes, the
  original spruce one (with oak porch posts to match its oak railings) and the white
  pale-oak farmhouse. Both are listed beside the current farmhouse, which stays as it is.
- Dec 2026, Derek: the cottages' basement storage looks like the other storage cellars:
  one room, not two, entered through an iron door, with double chests along the walls;
  then "That doesn't look like the other basements": the cellar is now the golem house's
  one-room model in the castle's own stone (chests 3 high, spacer pillars, sunken strip).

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
