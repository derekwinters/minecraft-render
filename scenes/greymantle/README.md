# Greymantle

The *greymantle* style is the grey stone castle look: stone-brick walls
weathered with cracked and mossy bricks, a cobblestone base, polished diorite
and deepslate-brick accents and a mantle of deepslate-tile roofs
(`styles/greymantle.json`). Everything built in it is here: the modular castle's
ward 1 with its curtain walls, gatehouse and buildings on **16 x 16 plot
modules**, and the standalone buildings and structures in the same stone.

## Ward 1

The first ward is a **4 x 4 grid of plots (64 x 64)** inside a 4-thick curtain
that stands centred on the plot seams, with an 8 x 8 corner tower at each
corner, a seam tower in the middle of the left, right and back sides and a
twin-tower gatehouse on the gate plot. The curtain has the **stone wall
rail** design (Derek approved it for ward 1, Dec 2026): a parapet corbelled
1 out on upside-down stairs carrying a continuous stone-brick wall rail in
place of the merlons and diorite slab coping, single-block posts every 5,
lantern posts on two walls every 10, stepped buttresses under the lantern
posts (Derek's pick, Dec 2026) and joined to them, and a battered
cobblestone plinth (`buildings/curtain.json` variant `buttressed_wallrail`,
with a full wall section in `curtain_wallrail_section.py`; it replaced the
**buttressed** field face, Derek's first choice, with merlons and buttresses
every 8; the other texture variants are in `styles/README.md`). Every plot has a 2-block border, so
two neighbouring plots leave a 4-wide gravel lane between them and every
building stands on its plot's 12 x 12 usable area (or on whole plots).

The layout is settled (`wards/v10_ward.json`, Dec 2026). Plot (i, j) counts
from the front-left: i runs west to east, j from the gate (north) to the back.
Plot (i, j) is chunk (165 + i, -14 + j).

| | West (i 0) | i 1 | i 2 | East (i 3) |
|---|---|---|---|---|
| **Back (j 3)** | Animal pens | Food farm | Food farm | Food farm |
| **j 2** | Animal pens | Kitchen house | Tall tower house | Farmhouse cottage |
| **j 1** | Animal pens | Enchanting bell tower | Free plot | Lava house |
| **Front (j 0)** | Stable and paddock | Stable and paddock | Gate court + gatehouse + fountain | Stonemason |

Rearranged in Dec 2026 (Derek: "let's get rid of the fountain or move it to the gate
courtyard. Move the lava house down, and put the farmhouse where the lava house was"):

- The fountain plot is gone; the fountain is a 4 x 4 basin in the gate court, east of the
  main route (the old plot's 6 x 6 basin, benches and flower beds do not fit beside it).
- The lava house moved from (3, 2) to (3, 1), chunk 168, -13 (paste corner X 2688, Y 92, Z -208).
- The farmhouse cottage, until then a standalone plot module, is on (3, 2), chunk 168, -12, in
  the white pale-oak finish (the spruce finish is one key in the ward file). Its storage cellar
  runs under the whole plot, so on the east side it reaches under the inner half of the curtain.
  Paste corner X 2688, Y 84, Z -192 (the cellar's floor slab is the lowest row).

Rearranged again in Dec 2026 (Derek: "I moved the stonemason building to the corner by the
lava house I think we said that would be an armory. I needed stonemason next and that was the
best spot."):

- The stonemason moved from (2, 1) to the front-east corner plot (3, 0), chunk 168, -14, in
  front of the lava house (paste corner X 2688, Y 84, Z -224; the vault floor is the lowest row).
  Its design, orientation and vault are unchanged here: Derek also changed the vault layout
  in-game, and that waits for his details. Set as drawn, its door faces north, onto the inner
  face of the front curtain; see the open points below.
- The armory no longer has the corner plot and is not placed in ward 1 for now. Its spec,
  renders and 3D files stay; they show it on its last proposed spot, (3, 0), for reference
  (`DESIGN_SPOT` in `armory_export.py`).
- (2, 1), chunk 167, -13, the stonemason's old plot, is a free plot (`open_cr1` in the ward
  file); the armory could go there later by swapping that one entry.

Open points from the move (not changed until Derek decides): the workshop's double door
(X 2695..2696, Y 93..94, Z -222) opens straight onto the front curtain's inner face (Z -223), with
no lane in between; the workshop's north-east corner (X 2700..2701, Z -222..-221, Y 92..100)
stands inside the NE corner tower's footprint and covers the tower's ground door (X 2700,
Y 93..94, Z -221); and the golem vault (Y 84..91) runs under the whole plot, so under the inner
half of the front and east curtains and under the corner tower's footprint
(X 2700..2703, Z -224..-221).

The stable (Dec 2026, Derek: "the stable should be in the corner of the castle, and the
gate entrance to the stable is on the castle gate entrance side of the fenced pen"): the
range stands at the west end of its row, in the north-west corner by the corner tower,
with its stall fronts facing east into the paddock. The paddock runs east to the lane
beside the gate court, and its gate is in that east fence. The hay door is in the south
gable and the trough is against the front curtain. Before, the range stood at the east end
by the gate court and the paddock gate opened onto the south lane.

**Wards 1 to 4 site plan (a proposal, Dec 2026):** `wards_site_plan.py` draws the
whole compound from above (`out/wards_site_plan.png`, plus a low-detail iso) on ward 1's
plot grid: ward 2 for logging (3 x 4 plots, west, behind ward 1's west curtain: one tree
grove per plot and the logging hut in the centre), ward 3 (7 x 2 plots behind wards 2 and
1: the ward keep, apothecary, watch tower and free plots) and ward 4 for farms
(2 x 6 plots east of wards 1 and 3: the animal pens and food farm moved out of ward 1, an
expansion pen, the apiary, the windmill and a second field). Ward 1 is drawn with the uses
it would get once ward 4 exists (Nether portal hall in the back-west corner plot 165,-11, the tavern on the plot planned for the
small bank, which is no longer placed (Derek: "The bank will be replaced with the tavern"),
armory, barracks, two freed plots), outlined in yellow; the ward file is not changed. Gates between wards carry
a lane through the wall (west, east and back seam towers, and a wall gate on seam X 2624). The top view is
made to read on a phone: no leader lines, just each plot's chunk id drawn on it (chunk x
over chunk z), ward names and gate codes (MG, G1 to G4) on the plan, and a legend below
it that lists every building by chunk id, ward by ward, front row first and each row west
to east.
A second version, core and offshoots (`out/wards_site_plan_stagger.png`; Derek: "make each
expansion a little offset or uniquely shaped or placed", then "Make Ward 3 a 4x4 Ward like 1.
Basically Ward 2 and 4 are offshoots"): ward 3 is a 4 x 4 core ward directly behind ward 1
(165..168, -10..-7, with a seam tower mid back wall as ward 1 has; its keep on
166..167, -10..-9, so G2 is a plain wall gate at the 165 | 166 seam), ward 2 (logging) is set
back two chunks on the west (162..164, -12..-9) and ward 4 (farms) skips row -14 on the east
(169..170, -13..-11 plus 169..171, -10..-9), with open grass outside the walls elsewhere.
In that version the 3 x 2 block 169..171, -10..-9 is one farm field in place of the food
farm module (Derek: "use the whole farm plot ... at once. I have a different layout I'm
gonna try for the crops"). Both
plans come from one table per variant (`VARIANTS` in the scene); walls and new towers are
derived from each variant's ward chunk sets.

The tall tower house (Dec 2026, Derek: "the tower has no stairs. Add stairs that fit within
the tall tower house as it is designed today"): the shell had 2-block floors on every storey
but no way between them. It first got the 3 x 3 newel stair of `interiors.py`; then Derek: "I
don't like the stairs turning directions at a connection. if the direction of the staircase
changes, there should be a flat block landing at the transition." It now has a 2 x 5
switchback along the south (back) wall instead: from a 3-cell floor landing at the west end, 3
polished andesite treads up east, a flat 2-cell half-landing of polished andesite blocks across
the east end at floor +3, 3 treads back west, the top one set in the next floor flush with it,
where the floor landing turns flat into the next flight (Derek: "3 stairs up one direct, three
stairs up the other"). Every tread is in a straight run; every change of direction is on a
flat landing (checked). A 5-cell opening in each floor and guard rails. Walls, windows, door,
turrets, roof, floor heights and footprint are unchanged, and every window stays clear. It is
the `stair` measurement of `buildings/tall_tower_house.json` (`parts.landing_stair`);
`tall_tower_house_stair.py` draws it (cutaways, sections, a plan of every floor) and checks it.
In world coordinates the stair occupies X 2678..2682, Z -182..-181; the ground-floor landing is
X 2678..2679 (Y 93), the half-landings are X 2682, Z -182..-181 at Y 96, 102, 108, 114, and the
last tread up into the garret is at X 2679, Z -181 (stair block at Y 116, walked at Y 117),
onto the garret landing at X 2678.

Then Derek: "The bottom level needs a floor." The ground storey had walked on the plot's grass
pad inside the walls; it now has its own 2-block floor like every other storey, smooth stone
on stone (INTERIORS.md "Floors"), over the whole 6 x 8 interior, its top at the existing
walking level, so the door, the stair's foot and every height stay where they were. It is the
`ground_floor` measurement of `buildings/tall_tower_house.json` (style roles `ground_floor`
and `ground_floor_base`; off by default, so the short tower house is unchanged). In world
coordinates it fills X 2677..2682, Z -188..-181, smooth stone at Y 92 and stone at Y 91.

Then the rooms (Derek approved the plan, Dec 2026): ground floor store (cask rack, upright
barrels, a double chest, hay), storey 1 hall (long table with benches, lord's seat, red
runner, sideboard, a fireplace, lanterns, candles), storey 2 Derek's bedroom (ROOMS.md, the
wardrobe moved to the east wall clear of the stair landing), storey 3 personal storage
(ROOMS.md, the back-left double chest moved to the north wall), garret (3 bunks, hay, chests,
a lantern under the ridge). Furniture only: walls, windows, door, floors, stair and rails are
untouched, nothing stands on a stair, landing or opening cell, on the way off a landing or in
front of a window, and every chest, barrel, bed and work block is reachable on foot from the
landing (`castlekit.fitouts.check_fit_out`). The shell has no chimney breast inside, so each
fireplace is a campfire against the east wall under an upside-down stone-brick stair hood; the
turrets have no closets (their insides are the tower's solid corners), so the storey 3 corner
nooks under the turret corbels take a barrel each. It is the `fit_out` measurement of
`buildings/tall_tower_house.json` (table `castlekit/fitouts.py` TALL_SWITCHBACK, every cell
with its source; off by default, so the short tower house is unchanged);
`tall_tower_house_rooms.py` draws every room (a cutaway, a view and a plan of each floor) and
runs the checks. The 6 item frames are entities: the 3D files list them to place by hand.

The views draw the ward the right way round: looking south from outside the gate, east is
on the left, as in game (see `castlekit/handed.py`).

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

## Standalone buildings and structures

Greymantle builds that are not placed in ward 1, each with its renders and 3D
files (where it has them) in its own frame:

- **Logging hut**: a plot module (`logging_hut_*.py`, `LOGGING_HUT.md`).
- **Ward keep**: a 100-block keep tower on a 2 x 2 plot, with a 75-block
  variant (two 24-tall tiers under a 16-wide spire) as concept renders
  (`ward-keep/`).
- **Watch tower**: a frontier sentry outpost on one plot: a 31-tall stone
  watch tower in a walled yard (`watch-tower/`, a design proposal).
- **Cliff dock**: a dock, cliff stairway and boathouse on a small cliff in
  front of the castle (`cliff-dock/`).
- **Lighthouse**: a tall, skinny round stone lighthouse with a newel (spiral)
  stair all the way up into a small bare glass lantern (no gallery,
  no railing), and a keeper's cottage, on a sea-cliff headland (`lighthouse/`, a
  proposal; every size an estimate). Its **round-outline** variant keeps the
  inside and makes the exterior rounder: circles with a 3-block flat on every
  face, 9 wide to 7, walls 2 thick, a 7-wide round lantern.
- **Nether portal hall**: a cross-gabled stone hall on one plot whose taller
  portal bay houses a working Nether portal (3 x 4 inside a 5 x 6 obsidian
  frame) on a one-step blackstone dais under a pointed blackstone arch, with
  a storage vault for Nether materials under the whole plot below it,
  reached by a 6-tread stair (`nether-portal/`, a proposal; every size but
  the vault's extent an estimate). Separate from the
  lava house's portal room variant.
- **Tavern**: a drinking and lodging house on **one 16 x 16 plot** (everything
  above grade on the usable 12 x 12, a small front lawn and grass strips left
  round it): a stone ground storey with the taproom, hearth and bar over a
  barrel cellar, and a timber-and-plaster upper storey jettied over the front
  with three guest rooms, under a steep gable roof with a stone chimney
  (`tavern/`, a proposal; sizes estimates except the plot rules).
- **Apothecary**: an oast house for brewing on **one 16 x 16 plot**
  (everything above grade on the usable 12 x 12, grass left round it): a
  round stone drying kiln 7 wide under a steep conical roof and a calcite cowl
  (stillroom with cauldrons round a fire pit and a copper still, a drying
  floor of hanging herbs up a curved stair) joined to a low hipped
  rubble-stone shop range (7 x 5) with the cleric's bed beside the brewing
  stand, and a walled herb bed (`apothecary/`, a proposal, the dark
  colourway; sizes estimates except the plot rules).
- **Butcher**: the butcher villager's job site on **one 16 x 16 plot**
  (usable 12 x 12): a front-gabled stone shop with an open window over a
  stall board, meat on chains and a hoist beam, the butcher's bed in the loft
  and a cold store of packed and blue ice in the cellar; beside it a hipped
  rubble smokehouse with the smoker (the only job block) on a working hopper
  feed, a hearth under a hood with a tall stack, and curing racks; a walled
  back yard with a gate (`butcher/`, a proposal, the light colourway; not
  placed in the ward, plot (2, 1) the candidate; sizes estimates except the
  plot rules).
- **Bank**, in two sizes (`bank/`, a proposal, the light colourway; sizes
  estimates except the plot rules): high-value items in a vault on the top
  floor behind a redstone-locked iron door, storage and the counting room
  below it, villager tellers at a trading desk in the banking hall. The
  **small bank** on **one 16 x 16 plot** (a 10 x 10 block, 3 x 3 corner
  towers, a two-column portico, two tellers); the **large bank** on **two
  whole plots side by side** (32 x 16, usable 28 x 12: 5 x 5 corner towers
  to Y 126, a six-column colonnade, six tellers, a spiral stair tower, an
  attic strongroom with the beacon over the vault).
- **Apiary**: a beekeeper's yard on one plot: twelve beehives (two rows of
  six) on carpets over lit campfires under a small open timber honeycomb
  building with a double-sided tile gable and a walk all round the hives,
  flower beds, a spruce fence and gate that run into the apiary shed's front
  corners, and the apiary shed, a small stone-brick lean-to whose roof is
  tall at the front
  (`apiary/`, a proposal; no site chosen yet).
- **Barracks**: the garrison's quarters on **two 16 x 16 plots side by side**
  (usable 28 x 12): the stepped-terrace massing of the terrace bank concept
  made military, with crenellated parapets, arrow slits and red garrison
  banners. A mess hall with an entry guard post, two long tables with
  benches, a hearth and a cook's corner; a bunk tier with the sergeant's room
  and ten beds, each with a footlocker chest; on top, the garrison's own kit
  room (armour stands, a weapon rack, grindstone and anvil) behind a
  lever-locked iron door, its lid a crenellated watch platform; terraces with
  external stairs as the drill ground (`barracks/`, a proposal; sizes
  estimates except the plot rules).
- **Windmill**: a slender tower mill on **one 16 x 16 plot**, to stand
  beside the food farm, centred with open grass all round: a low
  one-storey octagonal cobblestone base 9 across under a deepslate-tile
  roof ring holds the store (hay, grain barrels, chests), the front door
  and the farm door; out of it rises an octagonal stone-brick tower 7
  across stepping in to 5 (milling and bin storeys, dark-oak curb), 25
  tall to the ridge, a dark-oak cap under a deepslate-tile roof, and four
  lattice-and-wool sails on a windshaft out toward the lane, clearing the
  ground by 15. One pair of millstones under a hopper chute, the grain bin
  above, brake wheel and sack-hoist head in the cap, ladders between
  floors (`windmill/`, a proposal; sizes estimates except the plot rules).
- **Mini gate between wards**: ward 1's east curtain kept as the wall between
  ward 1 and a new ward 2, pierced by a small gate on a plot seam, so the
  4-wide lane runs straight through (`mini-gate/`, a proposal). Form A
  converts the east seam tower as built: a 2-wide x 4-high passage through
  its ground storey, 15 blocks out and 8 in, with the walk and the upper
  storey untouched. B is a new 8 x 4 gate tower in the curtain band, and B2 a
  plain arched passage through the curtain, both 4 wide (the gatehouse's
  width). An alternative to the recorded push-out growth (`catalog.md`), with
  a context render of ward 1 and a staked 2 x 4-plot ward 2.
- **Bridges** (`bridges/`, concepts): the stone arch bridge (`stone-arch/`,
  the castle's stone palette with its own role table) and the timber covered
  bridge (`timber/`, spruce and dark oak from the farmhouse cottage and
  logging hut, on stone abutments). Each is one module with a short and a
  long span; deck, parapet and terrain options are its variants.
- **Path** (`path/`, a proposal): a 5-wide path in the stone of Derek's
  final stone arch bridge (20-block bays, Derek's arch, 5 wide throughout):
  a 3-wide walk between two flush stone-brick edge rows (the deck's face
  rows), no curb, no railing. The walk is Derek's pick of ten proposals,
  the chevron walk, made more random: a per-block random mix of the bridge's
  stones with a faint chevron and no straight lines of one block. Chiseled
  inlays mark the edge rows on the 5s, and the bridge's lantern posts stand
  in pairs on the edge rows where the path crosses an in-game x or z ending
  in 0. Laid from centreline waypoints, the same cells in three stages
  (dirt, cobblestone, finished); with curves, a crossing, a T junction,
  slopes, a landing at the foot of the castle's 4-wide gate stairs, and a
  bridge head where the path meets the bridge's 5-wide deck row for row. The
  ten proposals stay as the record, with a phone-sized comparison sheet
  (`path/proposals.py`).

Each of these folders keeps its own builder ("kit") code and README, which is
the module page's notes. The farmhouse cottage's own renders and 3D files use
its ward plot (3, 2).

## How it is built

- Styles, building specs and ward files drive the layered tooling in
  `castlekit/` (see `styles/README.md`); a few modules have their own builder
  scripts (`food_farm.py`, `farmhouse_ranch/cottage_kit.py`).
- `ward_scene.py` renders the whole ward; each module page lists the scene
  that renders it and offers its Litematica, structure-block and viewer files.
- Background and history: `catalog.md` (grid, storey standard, materials and
  earlier layouts), `GOLEM_VARIANTS.md` (the storage vaults).
