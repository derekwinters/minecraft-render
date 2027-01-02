# Järngård

Järngård is the walled-ward city built in the [Greymantle](../greymantle/README.md) style:
a castle town of **16 x 16 plot** wards, each inside a 4-thick greymantle curtain with
corner and seam towers. Every building in it is a greymantle module (gatehouse, curtain,
stable, stonemason, lava house, tall tower house, logging hut, mini gate and the rest; their
kits, building specs and pages stay with the style in `scenes/greymantle/`). This folder
holds what belongs to Järngård itself: the layout of its wards, the scenes that draw them
and the plans for growing it.

- `ward1_scene.py`: ward 1 as a whole (from outside the gate, from the back, top view).
- `ward_plan_top.py`: ward 1's flat plot map; `ward_gate_front.py`: its front row.
- `wards_site_plan.py`: the map of wards 1 to 4 as built (and the first site plan proposal).
- `ward2/`: the logging ward (proposal, drawn as ward 2; not yet placed: its spot west of
  ward 1 is now ward 2, Färgargården).
- `ward_dye/`: ward 2, Färgargården, the dye ward.
- `ward_map.py`: a plain-text map of a ward file with chunk addresses and paste corners.
- `concepts/`: the early castle layout concepts 1 to 5 (`compare.py` puts them on one sheet with concept 6, which stays in greymantle because its tower-house studies build on it); not rendered for the site.

Ward 1's ward file stays with the style's data, `scenes/greymantle/wards/v10_ward.json`:
the greymantle module scenes place their buildings on its plots, and a style never reads
from a city. The scenes here put `scenes/greymantle/` on `sys.path` to use its kits
(`castlekit`, `ward_scene.py`'s helpers).

## Where it is

Järngård stands in a real Minecraft world. The values live in the `world` block of
`scenes/greymantle/wards/v10_ward.json`; the boxes come from
`python scenes/jarngard/ward_map.py scenes/greymantle/wards/v10_ward.json`.

| Item | Value | Source |
|---|---|---|
| World seed | `-4821082468418235260` (kept as a string in the ward file, since it is a 64-bit integer) | USER |
| Gate position | X 2679, Y 93, Z -225: standing inside the gate (Dec 2026), in the gatehouse passage, chunk 167, -15 | USER |
| Gate faces | north (confirmed by that position: the gatehouse is the north wall's) | USER |
| Gate plot | chunk 167, -14: world X 2672..2687, Z -224..-209 (the gate court with the fountain) | USER |
| Gatehouse | X 2674..2685, Z -229..-221 (chunks 167, -15..-14) | CODE |
| Ward 1 plots | X 2640..2703, Z -224..-161 (chunks 165..168, -14..-11) | CODE |
| Curtain ring, outer faces | X 2638..2705, Z -226..-159 (68 x 68) | CODE |
| Whole ward with the towers | X 2636..2707, Z -229..-157 | CODE |
| Levels | walking level Y 93, foundation pad top Y 92 | USER |

In world terms the ward's design frame maps as world X = x + 2616, world Z = z - 248 (the gate
faces north, so design +z, into the ward, is south).

## Ward 1

The first ward is a **4 x 4 grid of plots (64 x 64)** inside a 4-thick curtain that stands
centred on the plot seams, with an 8 x 8 corner tower at each corner, a seam tower in the
middle of the left, right and back sides and a twin-tower gatehouse on the gate plot.
The curtain, corner towers and gatehouse have the greymantle **railed** design (Dec 2026;
the Greymantle curtain module): the walk at g + 7 as built in game, a stone parapet on
diorite corbels with a deepslate wall rail, block posts every 5 and lantern posts every 10,
deepslate buttresses under the lantern posts, a diorite base course and a slit in every
bay; the corner towers and the gatehouse are railed to match, and the gatehouse has a flat
stone-brick deck in place of its roof. The seam towers are railed the same way; where a
curtain lantern post stands right under a seam tower's corbelled head (world X 2637 and
X 2706, Z -190) its lantern gives way to the rail running up into the corbel.
Every plot has a 2-block border, so two neighbouring plots leave a 4-wide gravel lane between
them and every building stands on its plot's 12 x 12 usable area (or on whole plots).

The layout is settled (`scenes/greymantle/wards/v10_ward.json`, Dec 2026). Plot (i, j) counts
from the front-left: i runs west to east, j from the gate (north) to the back.
Plot (i, j) is chunk (165 + i, -14 + j).

| | West (i 0) | i 1 | i 2 | East (i 3) |
|---|---|---|---|---|
| **Back (j 3)** | Animal pens (as built: Nether portal hall) | Food farm | Food farm | Food farm |
| **j 2** | Animal pens | Kitchen house | Tall tower house | Farmhouse cottage |
| **j 1** | Animal pens | Enchanting bell tower | Free plot (as built: Tavern) | Lava house |
| **Front (j 0)** | Stable and paddock | Stable and paddock | Gate court + gatehouse + fountain | Stonemason |

As built (USER, Jan 2027), ward 1 is full: the Nether portal hall stands on 165,-11, the
back-west corner plot that the ward file still gives to the animal pens; the animal pens
(chickens and cows) are on 165,-13..-12; the tavern (the greymantle tavern module) is built
on 167,-13, the plot the ward file still has free; the food farm is on 166..168,-11. The ward
file is not changed: `ward_plan_top.py` draws ward 1 as built through its `AS_BUILT_PLOTS`,
`AS_BUILT_SPEC` and `AS_BUILT_ADD` overrides, and the wards map uses the same overrides;
`ward1_scene.py` and `ward_gate_front.py` still show the ward file's 1 x 3 pen and free plot.

Rearranged in Dec 2026 (the fountain moved into the gate courtyard, the lava house moved
down, and the farmhouse put where the lava house was):

- The fountain plot is gone; the fountain is a 4 x 4 basin in the gate court, east of the
  main route (the old plot's 6 x 6 basin, benches and flower beds do not fit beside it).
- The lava house moved from (3, 2) to (3, 1), chunk 168, -13 (paste corner X 2688, Y 92, Z -208).
- The farmhouse cottage, until then a standalone plot module, is on (3, 2), chunk 168, -12, in
  the white pale-oak finish (the spruce finish is one key in the ward file). Its storage cellar
  runs under the whole plot, so on the east side it reaches under the inner half of the curtain.
  Paste corner X 2688, Y 84, Z -192 (the cellar's floor slab is the lowest row).

Rearranged again in Dec 2026 (the stonemason was built in game on the corner by the lava
house, the spot planned for the armory):

- The stonemason moved from (2, 1) to the front-east corner plot (3, 0), chunk 168, -14, in
  front of the lava house (paste corner X 2688, Y 84, Z -224; the vault floor is the lowest row).
  Its design, orientation and vault are unchanged here: the vault layout was also changed
  in game, and that waits for the details. Set as drawn, its door faces north, onto the inner
  face of the front curtain; see the open points below.
- The armory no longer has the corner plot and is not placed in ward 1 for now. Its spec,
  renders and 3D files stay; they show it on its last planned spot, (3, 0), for reference
  (`ARMORY_SPOT` in `scenes/greymantle/ward_scene.py`).
- (2, 1), chunk 167, -13, the stonemason's old plot, is a free plot (`open_cr1` in the ward
  file); the armory could go there later by swapping that one entry.

Open points from the move (not changed until decided): the workshop's double door
(X 2695..2696, Y 93..94, Z -222) opens straight onto the front curtain's inner face (Z -223), with
no lane in between; the workshop's north-east corner (X 2700..2701, Z -222..-221, Y 92..100)
stands inside the NE corner tower's footprint and covers the tower's ground door (X 2700,
Y 93..94, Z -221); and the golem vault (Y 84..91) runs under the whole plot, so under the inner
half of the front and east curtains and under the corner tower's footprint
(X 2700..2703, Z -224..-221).


The views draw the ward the right way round: looking south from outside the gate, east is
on the left, as in game and in the 3D viewer (the library draws every frame world-true; the
ward's design frame is the world's).


## Wards 1 to 4 map (as built)

(Jan 2027) `wards_site_plan.py --current` draws the wards as built
(`out/wards_site_plan_stagger.png`; USER, Jan 2027), on ward 1's plot grid:

- **Ward 1** (165..168, -14..-11) as built, full: the Nether portal hall on 165,-11, the food
  farm on 166..168,-11, the animal pens (chickens and cows) on 165,-13..-12, the tavern on
  167,-13, the rest as the ward file has it. The armory and the barracks of the earlier plan
  are not placed.
- **Ward 2** is Färgargården, the dye ward (162..164, -14..-11), even with ward 1's front
  wall, drawn with its layout v5.
- **Ward 3** is on the east: 169,-14 plus the 3 x 3 block 169..171, -13..-11. Only its walls
  are built; 169,-14 is planned for a construction yard (its design still to be settled), the
  other plots are open (the owner is still deciding).
- **Ward 4** is the 4 x 4 ward directly behind ward 1 (165..168, -10..-7), planned, not built:
  the ward keep on 166..167, -10..-9, the apothecary on 168,-10, the watch tower on 165,-7
  and free plots, with a seam tower mid back wall as ward 1 has. Its walls and towers are
  drawn pale.
- **No walls and no gates between wards**: the walls between joined wards are being torn down
  as the city grows, so one curtain runs round all four wards, with its towers and the main
  gate (the scene's `walls='outer'`). Ward 1's seam towers now stand inside and are not drawn.
- **Not placed**: the logging ward (below) and the earlier farm offshoot east of ward 1
  (expansion pen, animal pens, apiary, windmill, farm field). Other chunks of the bounding
  box are open grass outside the walls.

The top view is made to read on a phone: no leader lines, just each plot's chunk id drawn
on it (chunk x over chunk z), ward names on the plan, and a legend below it that lists every
building by chunk id, ward by ward, front row first and each row west to east. Walls and
new towers are derived from the ward chunk sets (`VARIANTS` in the scene; it still holds the
first, clean-rectangle proposal with gates G1 to G4, drawn without `--current` and not on
the site).


## The logging ward (proposal, not yet placed)

**Not ward 2 and not placed.** Its spot west of ward 1 is ward 2, Färgargården, the dye
ward (162..164, -14..-11; USER); the plan below is kept as drawn (as "ward 2", beside ward 1
with mini gate B), and the logging ward has no place yet.

`ward2/` (Dec 2026, a proposal) plans a 3 x 4 plot logging ward **west of ward 1**,
sharing ward 1's west curtain, the animal farm wall (USER). It has a grove for each tree
species: oak, birch, cherry, acacia, poplar (new in Minecraft 26.3), mangrove, dark oak,
pale oak, giant spruce and giant jungle. The logging hut module stands on the centre plot,
with its door facing the gate lane, and one plot is **kept empty for a future
species** (USER). The paths between the plots are 2 wide and all dirt path, and every plot has one
fence with the middle 4 of each side left open (USER). The light sits on the fence posts
(no scattered posts, USER), with a few shroomlights set flush into the grove floors, so
every sapling gets light 9 or more and the ground of every plot stays at block light 6 or
more: no mob spawns there (checked by `ward2/test_ward2.py`).
Mini gate **form B** (USER) goes through ward 1's west curtain at its first seam (passage
world Z -210..-207) and carries ward 1's lane between the stable and the animal pens into
ward 2, stamped from Mason with ward 1's ring (`ward2/ward1_curtain_gate.variant.toml`).
Ward 1's ward file is unchanged. Details, sources and the open points are in
`ward2/README.md`.

## Ward 2: Färgargården, the dye ward

`ward_dye/` (Dec 2026) plans a 3 x 4 plot ward for everything made with dye, the first
ward added to Järngård (USER), ward 2 (USER, Jan 2027). It stands **west of ward 1** on chunks 162..164, -14..-11
(world X 2592..2639, Z -224..-161; USER), sharing ward 1's west curtain, behind which stand
ward 1's stable, the animal pen and the Nether portal hall (built on 165,-11); that is the
spot the logging ward proposal (first drawn as ward 2) had. The design is drawn with that wall on its left and mirrored
east-west into the world (X = 2639 - design x, Z = -224 + design z); its renders draw the
design frame mirrored (`castlekit/handed.py`), so they show the ward as built: the plans
read as the in-game top view, north at the bottom and east on the left. Layout v5 (USER, as built):
a dye garden of 2 x 8 strips across the front (north) row (one per plant dye, 10 from beetroot to cocoa, small flowers in a checkerboard, then 4 spare); a middle row with the greymantle
**Kiln house** (furnaces for glass, terracotta, glazed terracotta and green dye over one
standard vault) beside ward 1's wall, the style's **apiary** in the middle (USER) and the **Dyehouse**
(one plot, 10 x 11: dye room, textile room, a loft of carpets, beds and banners, over two
standard chunk vaults side by side under the apiary and its own plot, one column of dye, wool
and concrete per colour) on the west plot; and 16 sheep pens across the back two rows, two
rows the full width with a 4-wide path between them and a 2-wide cross path, entered
through airlocks (outer gate, vestibule, inner gate) shared by each two neighbouring pens.
The gate is a wall gate in the west curtain at X 2590..2593, Z -194..-191, on the lane
between the middle row and the pens (USER); the north wall is closed. Every cellar is its
plot's full chunk (USER rule); every building keeps 2 open blocks to the curtain, the gate
and the corner towers above ground (USER rule); the pen fences touch the curtain, as built.
The shared wall is drawn plain (it is to come down) and is left out of the files with ward
1's two corner towers. The realm is Bedrock, so the useful outputs are the 3D viewer, the
plan, the placement note's world coordinates and the Bedrock behaviour pack
`ward_dye_bedrock.mcpack` (two `.mcstructure` tiles for `/structure load`, ward 1's wall
columns void); the whole-ward `.litematic` and `.nbt` tiles
(`ward_dye/export_ward_dye.py`, at the world site, 53 x 25 x 74, 17,115 blocks) are for Java.
Details, sources and the open points are in `ward_dye/README.md`.

## Standard chunk vault

Järngård builds every chunk on the greymantle
[standard chunk vault](../greymantle/vault/README.md) (the standard since Dec 2026): each
chunk is dug out and fitted with the vault before its building goes up.

- **World levels.** g = world Y 93; vault walk g-6 = Y 87; dig each chunk Y 84..92
  (g-9..g-1).
- **Halls join across the wards.** Every chunk's outer row is hall, so neighbouring chunks
  join into 2-wide halls on every chunk line under the lanes, ward to ward.
- **Open points.**
  - *Stonemason vault (built):* its ring is on the plot edge, so its chunk has no hall rows
    and the grid has a hole there; joining it needs a 2-high doorway through its ring into a
    neighbour's hall row (behind a door if golems can reach it), at the cost of a column.
  - *Outer halls vs the curtain:* the outermost chunks' hall rows run into the curtain
    foundations: seal the outer row or end the network one chunk short; both need the
    curtain's footing depth against g-9.
  - *Hall-only chunks:* streets, squares and gates need a chunk type that carries the halls
    through (hall rows plus solid fill or a plain ring).
  - *Already-built hallways* may not line up with the chunk-line halls; check them before
    digging the next chunk.

## How it is built

- `ward1_scene.py` builds the whole ward from the ward file through greymantle's layered
  tooling (`castlekit/`), stamping the Mason modules (the food farm on its three plots); the greymantle module
  pages show each building on its plot (`scenes/greymantle/ward_scene.py`).
- `ward_plan_top.py` and `wards_site_plan.py` read the ward the way `ward_map.py` does, with
  ward 1's as-built overrides (`ward_plan_top.as_built_rows`).
- Background and history of the layout: `scenes/greymantle/catalog.md` (grid, storey
  standard, materials and earlier layouts) and `scenes/greymantle/vision_notes.md` (the v8 to
  v10 ward designs in `vision.py`, still the reference builder for several modules).
