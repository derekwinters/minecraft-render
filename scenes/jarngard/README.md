# Järngård

Järngård is the walled-ward city built in the [Greymantle](../greymantle/README.md) style:
a castle town of **16 x 16 plot** wards, each inside a 4-thick greymantle curtain with
corner and seam towers. Every building in it is a greymantle module (gatehouse, curtain,
stable, stonemason, lava house, tall tower house, logging hut, mini gate and the rest; their
kits, building specs and pages stay with the style in `scenes/greymantle/`). This folder
holds what belongs to Järngård itself: the layout of its wards, the scenes that draw them
and the proposals for growing it.

- `ward1_scene.py`: ward 1 as a whole (from outside the gate, from the back, top view).
- `ward_plan_top.py`: ward 1's flat plot map; `ward_gate_front.py`: its front row.
- `wards_site_plan.py`: the wards 1 to 4 site plan (proposal).
- `ward2/`: the logging ward 2 (proposal).
- `ward_dye/`: Färgargården, the dye ward (proposal).
- `wall_texture/`: mockups to liven up ward 1's front wall as built in game (proposal).
- `ward_map.py`: a plain-text map of a ward file with chunk addresses and paste corners.
- `concepts/`: the early castle layout concepts 1 to 5 (`compare.py` puts them on one sheet with concept 6, which stays in greymantle because its tower-house studies build on it) and
  the v10 ward on a hill (`vision_hill.py`, `hill_notes.md`); not rendered for the site.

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
middle of the left, right and back sides and a twin-tower gatehouse on the gate plot (the
curtain design is the greymantle stone wall rail one; see the Greymantle curtain module).
Every plot has a 2-block border, so two neighbouring plots leave a 4-wide gravel lane between
them and every building stands on its plot's 12 x 12 usable area (or on whole plots).

The layout is settled (`scenes/greymantle/wards/v10_ward.json`, Dec 2026). Plot (i, j) counts
from the front-left: i runs west to east, j from the gate (north) to the back.
Plot (i, j) is chunk (165 + i, -14 + j).

| | West (i 0) | i 1 | i 2 | East (i 3) |
|---|---|---|---|---|
| **Back (j 3)** | Animal pens | Food farm | Food farm | Food farm |
| **j 2** | Animal pens | Kitchen house | Tall tower house | Farmhouse cottage |
| **j 1** | Animal pens | Enchanting bell tower | Free plot | Lava house |
| **Front (j 0)** | Stable and paddock | Stable and paddock | Gate court + gatehouse + fountain | Stonemason |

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
  renders and 3D files stay; they show it on its last proposed spot, (3, 0), for reference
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
on the left, as in game (see `castlekit/handed.py`).


## Wards 1 to 4 site plan (proposal)

(Dec 2026) `wards_site_plan.py` draws the
whole compound from above (`out/wards_site_plan.png`, plus a low-detail iso) on ward 1's
plot grid: ward 2 for logging (3 x 4 plots, west, behind ward 1's west curtain: one tree
grove per plot and the logging hut in the centre), ward 3 (7 x 2 plots behind wards 2 and
1: the ward keep, apothecary, watch tower and free plots) and ward 4 for farms
(2 x 6 plots east of wards 1 and 3: the animal pens and food farm moved out of ward 1, an
expansion pen, the apiary, the windmill and a second field). Ward 1 is drawn with the uses
it would get once ward 4 exists (Nether portal hall in the back-west corner plot 165,-11, the tavern on the plot planned for the
small bank, which is no longer placed (the tavern replaces the bank),
armory, barracks, two freed plots), outlined in yellow; the ward file is not changed. Gates between wards carry
a lane through the wall (west, east and back seam towers, and a wall gate on seam X 2624). The top view is
made to read on a phone: no leader lines, just each plot's chunk id drawn on it (chunk x
over chunk z), ward names and gate codes (MG, G1 to G4) on the plan, and a legend below
it that lists every building by chunk id, ward by ward, front row first and each row west
to east.
A second version, core and offshoots (`out/wards_site_plan_stagger.png`; each
expansion a little offset or uniquely shaped or placed, ward 3 a 4 x 4 ward like 1, wards 2
and 4 offshoots): ward 3 is a 4 x 4 core ward directly behind ward 1
(165..168, -10..-7, with a seam tower mid back wall as ward 1 has; its keep on
166..167, -10..-9, so G2 is a plain wall gate at the 165 | 166 seam), ward 2 (logging) is set
back two chunks on the west (162..164, -12..-9) and ward 4 (farms) skips row -14 on the east
(169..170, -13..-11 plus 169..171, -10..-9), with open grass outside the walls elsewhere.
In that version the 3 x 2 block 169..171, -10..-9 is one farm field in place of the food
farm module (the whole plot used as one field, for a crop layout of its own). Both
plans come from one table per variant (`VARIANTS` in the scene); walls and new towers are
derived from each variant's ward chunk sets.


## Ward 2: the logging ward (proposal)

`ward2/` (Dec 2026, a proposal) plans a 3 x 4 plot logging ward **west of ward 1**,
sharing ward 1's west curtain, the animal farm wall (USER). It has a grove for each tree
species: oak, birch, cherry, acacia, poplar (new in Minecraft 26.3), mangrove, dark oak,
pale oak, giant spruce and giant jungle. The logging hut module stands on the centre plot,
turned so that its door faces the gate lane, and one plot is **kept empty for a future
species** (USER). The paths between the plots are 2 wide and all dirt path, and every plot has one
fence with the middle 4 of each side left open (USER). The light sits on the fence posts
(no scattered posts, USER), with a few shroomlights set flush into the grove floors, so
every sapling gets light 9 or more and the ground of every plot stays at block light 6 or
more: no mob spawns there (checked by `ward2/test_ward2.py`).
Mini gate **form B** (USER) goes through ward 1's west curtain at its first seam (passage
world Z -210..-207) and carries ward 1's lane between the stable and the animal pens into
ward 2. Ward 1's ward file is unchanged. Details, sources and the open points are in
`ward2/README.md`.

## Färgargården: the dye ward (proposal)

`ward_dye/` (Dec 2026, a proposal) plans a 3 x 4 plot ward for everything made with dye.
Its place in Järngård and its ward number are not chosen yet (USER), so it is drawn in its own frame. The front row is a dye garden of 2 x 8 strips;
the west two columns behind it hold 16 sheep pens, one per colour, either side of a
4-wide walkway; the east column holds the greymantle **Dyehouse** (one plot, 10 x 12: dye room,
textile room, a loft of carpets, beds and banners, over two standard chunk vaults with one
column of dye, wool and concrete per colour; the second vault lies under the next plot,
which stays free above ground) and, in the back-east corner, the **Kiln house**
(furnaces for glass, terracotta, glazed terracotta and green dye over one standard vault).
Every cellar is its plot's full chunk (USER rule): the vaults run under the curtain and the
corner tower, whose foundations stop one row below grade, and their outer hall rows there
are sealed. Every building and the pens keep 2 open blocks to the curtain and the
corner towers above ground (USER rule), and the pens' fences 2 off the curtain, clear of the towers; the pens are 9 x 4 inside, entered through an airlock
(outer gate, vestibule, inner gate) shared by each two neighbouring pens. Details, sources and
the open points are in `ward_dye/README.md`.

## Ward 1 front wall: texture mockups (proposal)

`wall_texture/` (Dec 2026, a proposal). Ward 1's front curtain was built in game, close to
the stone wall rail design but with a different tall corner tower. It reads as plain:
without the renders' block outlines, the stone bricks blend smoothly. Two rounds of
mockups draw the wall as built and ways to give it more life:

- **Round 1** (`wall_texture_scene.py`) tried generic castle ideas: a block mix,
  deepslate arches and slits, gothic lancets and banners. The user turned them down as not
  fitting the building style.
- **Round 2** (`wall_round2_scene.py`) uses only the greymantle buildings' own detailing:
  diorite corbels, pilasters, string courses and quoins, tall slits, and the enchanting
  tower's spire. It shows every option beside the gatehouse and the enchanting tower.
- **Round 3** (`wall_round3_scene.py`) draws four variations of round 2's option B (diorite
  pilasters, a sill course and tall slits), the one the user leans toward.
- **Round 4** (`wall_round4_scene.py`) puts deepslate on the top of round 3's B1, the one
  the user picked: the rail, the lantern posts, the parapet course, the buttresses and mixes of those (3D
  views only).
- **Round 5** (`wall_round5_scene.py`) draws full renders of D1 and of D7's deepslate
  buttresses with the rail (D8) or the whole top (D9).
- **Round 6** (`wall_round6_scene.py`) carries D8, the user's pick, onto the corner tower
  and the gatehouse, and replaces the gatehouse roof with a flat deck.
- **Round 7** (`wall_round7_scene.py`) is round 6 with the tower tops railed like the wall
  instead of crenellated.

Ward 1's ward file and the greymantle curtain are unchanged. Details and sources are in
`wall_texture/README.md`.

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
- `ward_plan_top.py` and `wards_site_plan.py` read the ward the way `ward_map.py` does.
- Background and history of the layout: `scenes/greymantle/catalog.md` (grid, storey
  standard, materials and earlier layouts) and `scenes/greymantle/vision_notes.md` (the v8 to
  v10 ward designs in `vision.py`, still the reference builder for several modules).
