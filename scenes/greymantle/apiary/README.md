# Apiary

A beekeeper's yard in the greymantle style (light colourway: weathered
stone bricks on a cobblestone row, dark oak beams, spruce posts and lean-to
roof, deepslate tile roof), on one 16 x 16 plot. It is written in Mason:
`apiary.mason.yaml` is the source (each line's note names the size it
follows), and `apiary.mason.toml` names its pictures, cuts and the labels of its
hives and flower beds. The constants below are the names its notes use.

A beekeeper's area: hives over campfires and carpet, with flowers round
them. Each hive stands on a stack (a campfire, a carpet laid on it, the hive
on the carpet) and flowers fill the beds round the hives (USER); the plot
rule is the ward's. The current design:

- The **honeycomb building** (the hive shelter) holds **12 hives** in two
  back-to-back rows of six under a **double-sided deepslate-tile stair
  gable**. It covers only the hives and the walk round them, and stands one
  block east of centre (`HIVE_X0 = 6`, USER).
- The **apiary shed** (the beekeeper's lean-to) keeps a small footprint in
  the back-left corner; its roof is **tall at the front** (the open side)
  and falls to the back wall, 4 high at the front (`LEANTO_BACK_H = 2`,
  USER).
- A **spruce fence and gate** close the yard; the fence **runs into the
  shed and does not surround it**, and the honeycomb building's posts stand
  near the fence.
- A player can **walk all the way round**: a dirt-path ring round the hives
  inside the fence, and the gravel lane round the outside of the fence and
  the shed.

In the drawings the hive shelter is labelled the **honeycomb building** and
the lean-to the **apiary shed**.

Every other number is an **estimate**, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the gate is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (stack and 2 x 6: USER): twelve beehives in two
  back-to-back rows of six (x 6..11): the front row at z 6 faces north,
  the back row at z 7 faces south, so every entrance faces outward toward
  the walk and the flower beds. Each column is a lit campfire on the
  walking level (y 0), a yellow carpet on the campfire (y 1) and the hive
  on the carpet (y 2). A campfire calms a hive when it is at most 5 blocks
  below it, so honey bottles and honeycomb can be taken without angering
  the bees; here it is 2 below. The carpet covers the fire, so it cannot be
  walked into.
- **Shelter** (the honeycomb building; double-sided tile gable and size:
  USER): an open timber shelter just big enough for the hives
  and the walk round them. Four posts at the corners, x 5 and 12 on the eave
  lines z 4 and 9 (a stone-brick pier block, then spruce logs y 1..3), a
  dark oak beam ring at y 4 and a low double-sided deepslate-tile stair
  gable with the ridge along the rows: x 5..12, z 4..9 (48 roof cells; 60
  at eight hives a row), eaves at y 5 on the front and back beams, ridge rows z 6, 7 at y 7,
  one row up per block, no overhang, open sides and open gable ends. Four
  lanterns hang under the ridge (x 6 and 11, over the end hives of each row).
- **Walk round the hives** (inside the fence): a 1-wide dirt-path ring
  under the shelter:
  - front walk z 5, x 6..11 (6 clear rows under the roof);
  - back walk z 8, x 6..11;
  - west end x 5, z 5..8, and east end x 12, z 5..8, beside the end
    hives under the open gable ends (4 clear rows under the end beams).
  No post stands on the ring; the posts are at its outer corners. The ring
  joins the gate path (x 7, z 0..4) and, at x 7, z 9, the path along z 10
  to the lean-to's open front (x 4..7).
- **Fence and gate** (USER): the fence runs into the shed and does not
  surround it. Spruce fence on the usable edge at the front
  (z 2) and the sides (x 2 and 13), and a back line on z 11, the lean-to's
  front line. The west side stops at z 10 against the lean-to's west wall,
  the back line at x 7 against its east wall: the lean-to closes the corner
  and stands half out of the yard. A spruce fence gate at x 7, z 2, with
  lantern posts (fence 2 high, lantern on top) at x 6 and 8 in the fence
  line, and a third lantern post on the back-right corner (13, 11). With
  the building moved one block east its west posts (x 5) stand two
  flower-bed cells in from the west fence and its east posts and end walk
  (x 12) right beside the east fence.
- **Walk round the outside**: the gravel lane (2 wide) goes all the way
  round the plot, past the front fence and gate, both side fences, the back
  bed and the lean-to's west, back and east walls.
- **Flowers** (round the hives): every free grass cell is a flower, two of a
  kind side by side: inside the fence the front bed (z 3), the beds under
  the eaves between the posts (z 4 and z 9) and the back bed beside the
  lean-to path (z 10), holding all twelve kinds (dandelion, poppy,
  cornflower, allium, azure bluet, oxeye daisy, red, orange, white and pink
  tulips, lily of the valley and torchflower); outside the fence a back bed
  beside the lean-to (x 7..13, z 12..13) off the lane. 45 short flowers in
  all. Tall flowers: a lilac (3, 3) and a peony (12, 3) in the yard's front
  corners, a rose bush (12, 10) in its back-right corner and a peony (13, 13)
  in the back bed; none stands on a walk. Two flowering azaleas flank the
  gate path (x 6 and 8, z 3).
- **Beekeeper's lean-to** (the apiary shed; back-left corner, x 2..6,
  z 11..13): stone-brick back and side walls on a cobblestone
  row, standing on the usable edge, an open front, and a spruce stair roof
  **tall at the front** (USER): y 4
  over the open front (z 11, 4 clear rows) falling one row per block to y 2
  over the back wall (z 13; the back wall is 2 high, y 0..1, and the side
  walls step up toward the front under the roof). Inside: a water cauldron,
  a chest (glass bottles, shears), two barrels (honeycomb, honey bottles), a
  honey block on display, a spruce-stair bench and a hanging lantern.
- **Glow**: lanterns and the covered campfires at the render's subtle glow
  (`glow=0.40`).

## Site: Färgargården

**Placed in Färgargården** (USER, Dec 2026), Järngård's dye ward, on its
middle plot (1, 1) between the Kiln house and the Dyehouse, over the
Dyehouse's second vault (`scenes/jarngard/ward_dye/`): world plot
X 2608..2623, Z -208..-193, the gate north at X 2615, Z -206, the hives at
X 2614..2619, Z -202..-201, Y 95. It is built there exactly as this module
draws it (the ward's design frame mirrors it on the plot and the ward's
own east-west mirror into the world mirrors it back), so the vault's hatch
(X 2620, Z -201..-200) lands on the keeper's walk round the hives. The ward
stamps this file; nothing of it goes below the ground row, so it never cuts
into the vault.

The module itself fits any 16 x 16 ward plot: ground Y 92, walking level
Y 93, the entrance on the plot's north (lane) side. The 3D files are in the plot frame, with the plot's
north-west corner at local (0, 0, 0); once a site is picked, set the
placement offset in `apiary.mason.toml` to that corner's world X, Z and paste at
plot corner X, Y 92, plot corner Z (rotation none). The ward JSON is
unchanged.

## Decisions

- **Shelter size**: the building is the hives plus a walk cell at each end:
  6 + 2 = 8 wide (x 5..12, one block east of centred on the gate path). The end walks run
  right beside the end hives (x 5, 12) and the posts stand off them, at the
  corners on the eave lines (z 4, 9). West of the building a two-cell
  flower bed (x 3..4) lies between the posts and the fence; the east posts
  and end walk (x 12) stand beside the east fence (x 13). That is the smallest shelter that still covers the hives and
  the walk in front of each row; the roof lost its overhang (x 2..13 became
  x 3..12, then x 4..11, now x 5..12) and the posts and beams one row of height (beams y 4, was y 5);
  the eaves (y 5) and the ridge (y 7) keep their heights.
- **Posts**: four, no middle posts (the beam ring carries the 8-block
  span), each still a stone-brick pier under spruce logs. Moving them to
  the eave lines keeps every walk cell clear; at the ends the end beams
  (y 4) leave 4 clear rows.
- **Shelter height**: beams at y 3 were tried; seen from the isos the front
  beam then hid the hive fronts, so they sit at y 4.
- **Fence line**: the back fence sits on the lean-to's front line (z 11), not
  on the usable edge (z 13), so the fence plainly ends at the lean-to's two
  front corners and the lean-to's back and east walls face the outside. This
  also makes the yard 12 x 10, smaller than the usable area. The sides and
  front stay on the usable edge: the walk ring needs the full width inside.
- **Back bed**: the strip outside the back fence beside the lean-to (x 7..13,
  z 12..13) stays grass with flowers, off the lane.
- **Gate and markers**: the lantern posts stand in the fence line either side
  of the gate; the third lantern post moved to
  the fence's back-right corner (13, 11).
- **Tall flowers**: the yard's back-left corner (3, 10) stays low so the
  lean-to's honey block shows from the front; the fourth tall flower stands
  in the back bed instead.
- **Lean-to heights**: the shed is 4 high at the front (USER): roof y 4 at the front, y 2 over the back wall, which
  is 2 high. The stacked barrels (y 0..1, under the y 3 row) and the
  hanging lantern (y 2 at z 12) still fit under the roof, unchanged.
- **Roof**: the style's deepslate tiles (as the main buildings), not spruce;
  the lean-to keeps the spruce stair roof of the style's small sheds (as the
  watch tower's shed).
- **Two azaleas** flank the gate path rather than one, to keep the entrance
  symmetric.
- **Plan view**: flowers stand edge-on from above, so the plan shows the
  beds as grass with a label; the iso views show them.
- **Bees**: none are drawn; they are mobs, so the 3D files leave them out
  too: move bees in from a nest (a hive broken with Silk Touch keeps its
  bees).
- **Lanterns**: four under the shelter ridge (two per row) for the longer
  rows; eight lights in all with the gate, corner and lean-to lanterns.
- **New blocks**: lilac, peony, rose bush (2-tall flowers, both halves
  exported), azalea and flowering azalea were added to the library,
  procedurally drawn. (A honeycomb block was also added to the library;
  the apiary does not use it.)

## Constants (from the retired `apiary.py`, named in the file's notes)

| Constant | Value | Source |
|---|---|---|
| PLOT, LANE | 16, 2 (usable x, z 2..13) | USER (the ward's plot rule) |
| CAMPFIRE_Y, CARPET_Y, HIVE_Y | 0, 1, 2 | USER (campfire, carpet on it, hive on top) |
| SMOKE_REACH | 5 | RULE (Minecraft) |
| CARPET | yellow carpet | ESTIMATE |
| HIVE_ROW_N, HIVES_PER_ROW | 2, 6 (12 hives) | USER (two rows, a few hives fewer than 2 x 8) |
| HIVE_X0, HIVE_XS | x 6; x 6..11 (one block east of centred) | USER (the whole hive block one block east); COUNT |
| HIVE_ROWS | z 6 facing north, z 7 facing south | ESTIMATE |
| MID, GATE_X | x 7 (gate and path line) | ESTIMATE |
| WALK_Z, LOOP_END_X | z 5, 8 (keeper's walks); x 5, 12 (the walk's ends) | COUNT |
| POST_X, POST_Z | x 5, 12; z 4, 9 (corners, off the walk) | COUNT |
| PIER_H, POST_H, BEAM_Y | 1, 4, 4 | ESTIMATE, COUNT |
| ROOF | double-sided gable of deepslate-tile stairs | USER |
| ROOF_X, ROOF_Z, EAVE_Y, RIDGE_Y | x 5..12 (no overhang); z 4..9; 5; 7 | COUNT (USER: smaller building) |
| LANTERN_XS | x 6, 11 (over the end hives) | ESTIMATE |
| WALK_HEADROOM | 2 free rows to walk | RULE (Minecraft) |
| FENCE_X, FENCE_Z, LEANTO_Z0 | x 2, 13; z 2 (front), 11 (back, the lean-to's front line) | ESTIMATE (USER: the fence runs into the shed) |
| GATE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 11); 2 | ESTIMATE |
| PATH_FRONT, PATH_BACK_Z | x 7, z 0..5; z 10, x 4..7 (joined at x 7, z 9) | ESTIMATE |
| LEANTO | x 2..6, z 11..13 | ESTIMATE (USER: footprint kept) |
| LEANTO_SLOPE | rises to the open front (-z) | USER (tall at the front) |
| LEANTO_BACK_H, LEANTO_DEPTH, LEANTO_FRONT_H | 2 (back wall y 0..1, roof y 2); 2; 4 (roof y 4 at the front) | USER (4 high at the front), COUNT |
| YARD, BACK_BED | x 3..12, z 3..10 (inside the fence); x 7..13, z 12..13 | COUNT |
| TALL_FLOWERS, AZALEAS | (3, 3), (12, 3), (12, 10), (13, 13); (6, 3), (8, 3) | ESTIMATE |
| FLOWERS, CLUMP | twelve kinds; 2 cells a kind | ESTIMATE |
| WALK_Y, PLOT_CORNER (the sidecar's placement offset) | 93 (ward walking level), (0, 0) = plot frame | USER (ward levels; no site chosen yet, Dec 2026) |

Open questions: the site (not chosen yet); the carpet
colour.

## Renders

`python -m blockrender.mason build scenes/greymantle/apiary/apiary.mason.yaml` writes, in `out/`:

- `apiary_iso.png`: the apiary from the front-left (the gate side);
- `apiary_iso_rear.png`: from the back-right: the back hive row and the
  lean-to;
- `apiary_front.png`: front elevation with a height ruler;
- `apiary_plan.png`: plan cut at y 2: hives, the walk round them, the
  fence and gate meeting the lean-to, flower beds, paths, lean-to;
- `apiary_section.png`: section through a middle hive column (x 7) of both
  rows, seen from the left;
- `apiary_cutaway.png`: the beekeeper's lean-to with its roof and west wall
  cut away (the flipped roof shows in the isos).

## 3D files

The same build writes, in `out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 529 blocks, box 16 x 9 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

For Bedrock (the first module with Bedrock files, to try on a Realm before
the other modules get them) it also writes `apiary.mcstructure` and
`apiary_bedrock.mcpack`, a behaviour pack holding it: activate the pack,
then `/structure load blockrender:apiary X 92 Z` at the plot's north-west
corner; or open the `.mcstructure` in Structura for a ghost-block guide. The
placement note has the steps (docs/tools/exports.md, "Bedrock").
Every block has a Bedrock block of its own; none is substituted.

`tests/test_mason_apiary.py` checks the shelter on its posts, the twelve
hive stacks (lit campfire, carpet, hive, facing outward), the lean-to and
its fittings, the fence, gate and lanterns, every flower kind and the tall
flowers' halves.
