# Apiary

A beekeeper's yard in the greymantle style (light colourway: weathered
stone bricks on a cobblestone row, dark oak beams, spruce posts, fence and
roof, deepslate tile roof, honeycomb blocks), on one 16 x 16 plot. Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles` and `Canvas`, as the watch tower does; nothing in the castle folder
changes.

The brief: "We need a bee keeper area. Hives with campfires and carpet
above. Flowers around it." The hive stack (a campfire, a carpet laid on it,
the hive on the carpet) and the flowers round the hives are the user's; the
plot rule is the ward's.

Review (Dec 2026), the user: "Try a different spot for the honeycomb building
so it can be a little bigger. Maybe 2x8 honeycomb. Make the apiary roof slant
the other way, tall part in the front." Our reading, recorded as USER:

1. The "honeycomb building" is the beekeeper's building (the first proposal's
   lean-to in the back-left corner). It moves to the back (south) edge of the
   yard and becomes a **honey house** whose **inside floor is 2 x 8** blocks.
2. The "apiary roof" is the hive shelter's roof. It becomes a **single-pitch
   (shed) roof, tall at the front** (north, the gate side) and low at the back.

Every other number is an **estimate**, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the gate is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (user's stack): six beehives in two back-to-back rows of three
  (x 6..8): the front row at z 6 faces north, the back row at z 7 faces
  south (one row further forward than the first proposal, to free z 9 for
  the path to the honey house door), so every entrance faces outward toward the flower beds. Each
  column is a lit campfire on the walking level (y 0), a yellow carpet on
  the campfire (y 1) and the hive on the carpet (y 2). A campfire calms a
  hive when it is at most 5 blocks below it, so honey bottles and
  honeycomb can be taken without angering the bees; here it is 2 below.
  The carpet covers the fire, so it cannot be walked into.
- **Shelter** (roof tall at the front: user's): an open timber shelter over
  the hive rows: four posts at x 5, 9 and z 5, 8, each a stone-brick pier
  block and spruce logs: the front pair (z 5) to y 7 under a dark oak front
  beam at y 8, the back pair (z 8) to y 4 under the back beam at y 5; the
  side beams step down under the roof. The roof is a single pitch of
  deepslate-tile stairs over x 4..10, z 4..9, one row up per block toward the
  front: y 5 at the back eave (z 9) to y 10 at the front eave (z 4), open on
  every side. A lantern hangs under the roof over each centre hive. The
  cells in front of each row (z 5 and z 8) are the keeper's walk: a dirt
  path under the roof with 5 clear rows at the back and 8 at the front.
- **Flowers** (round the hives): every free grass cell of the usable area is
  a flower, in 2 x 2 clumps of twelve kinds: dandelion, poppy, cornflower,
  allium, azure bluet, oxeye daisy, red, orange, white and pink tulips, lily
  of the valley and torchflower. Tall flowers stand in the corners: a lilac
  at the front-left, a peony at the front-right, and a rose bush, a lilac and
  a peony in the strip at the back-right beside the honey house. Two
  flowering azaleas flank the path just inside the gate.
- **Fence and paths**: a spruce fence on the usable edge (x, z 2 and 13),
  one spruce fence gate in the front side at x 7, lantern posts (fence 2
  high, lantern on top) either side of the gate and on the back-right
  corner. The honey house's west and back walls stand in for the fence
  there. A dirt path runs from the lane through the gate to the shelter,
  round the hives under the roof, and one cell on (x 7, z 9) to the honey
  house door.
- **Honey house** (inside floor 2 x 8: user's): x 2..11, z 10..13 along
  the back fence line (4 x 10 outside), its inside floor x 3..10, z 11..12.
  Stone-brick walls on a cobblestone course with a course of honeycomb
  blocks round all four walls at y 2 (the front wall's top course), a
  spruce door in the front wall at x 7 (on the centre line, behind the back
  hive row), and a spruce stair roof falling to the front: y 3 over the
  front wall to y 6 over the back wall, so it tucks under the shelter's
  low back eave (y 5 at z 9). Inside, the back row holds the fittings: a
  water cauldron, a chest (glass bottles, shears), three barrels (honeycomb,
  honey bottles; one stacked), and a honeycomb-block counter (x 8..10); the
  front row is the walk from the door, with a honey block on display at the
  west end and a spruce-stair bench at the east end. Two lanterns hang
  from the roof.
- **Glow**: lanterns and the covered campfires at the render's subtle glow
  (`glow=0.40`).

## Site (not chosen yet)

No site is chosen yet (USER, Dec 2026: module only). The module fits any
16 x 16 ward plot: ground Y 92, walking level Y 93, the gate on the plot's
north (lane) side. The 3D files are in the plot frame, with the plot's
north-west corner at local (0, 0, 0); once a site is picked, set
`PLOT_CORNER` in `apiary_export.py` to that corner's world X, Z and paste at
plot corner X, Y 92, plot corner Z (rotation none). The ward JSON is
unchanged.

## Decisions

- **Hive layout**: two back-to-back rows of three that share a back face,
  so the shelter stays small (posts on a 5 x 4 footprint) and leaves the flower beds as much ground as possible. The
  three-wide rows centre on x 7, so the gate, the path, the lanterns and the honey house door
  sit on x 7 (the 12-wide usable area's middle is 7.5).
- **Shelter height**: the back beam stays at y 5 (5 clear rows over the back
  walk, as the first proposal's beam ring), so the front, one row per block
  higher, reaches y 10 at the eave; the front posts run to y 7 under the
  front beam at y 8.
- **Roof**: the style's deepslate tiles (as the main buildings), not spruce;
  the honey house keeps the spruce stair roof of the style's small sheds
  (as the watch tower's shed). The shelter roof's pitch is one row per
  block (stairs), so the 6-row-deep roof rises 5 rows from the back eave
  to the front eave; the back keeps the first proposal's 5 clear rows over
  the keeper's walk.
- **Honey house spot**: along the back fence line, so two of its walls are
  the fence and the 2 x 8 inside floor fits beside the shelter; the hive
  rows and shelter moved one row forward to leave a path row (z 9)
  between the shelter's back eave and the house's door. The house roof falls
  to the front (low under the shelter's back eave) rather than to the back,
  so its tall wall stands on the lane side.
- **Honeycomb**: the house reads as a honey house by a honeycomb-block
  course round its walls and a honeycomb-block counter (a new library
  block, procedurally drawn).
- **Flower mix**: the bed pattern's z step changed (2 to 3) so that all
  twelve kinds still show in the smaller beds.
- **Two azaleas** flank the gate path rather than one, to keep the entrance
  symmetric.
- **Plan view**: flowers stand edge-on from above and vanish, so the plan
  draws every flower flat as its icon, and the tall ones by the icon of a
  flower of their colour (lilac as allium, peony as pink tulip, rose bush as
  poppy). View only.
- **Bees**: a few bees appear in the 3D renders. They are mobs, so the 3D
  files leave them out: move bees in from a nest (a hive broken with Silk
  Touch keeps its bees).
- **Cutaway**: the honey house's front wall would hide its 2-deep inside
  from any view angle, so the cutaway removes the front and west walls (the
  door shows in the section and the plan).
- **New blocks**: lilac, peony, rose bush (2-tall flowers, both halves
  exported), azalea, flowering azalea and (with the review) the honeycomb block were
  added to the library, procedurally drawn.

## Constants (all in `apiary.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT, LANE | 16, 2 (usable x, z 2..13) | USER (the ward's plot rule) |
| CAMPFIRE_Y, CARPET_Y, HIVE_Y | 0, 1, 2 | USER (campfire, carpet on it, hive on top) |
| SMOKE_REACH | 5 | RULE (Minecraft) |
| CARPET | yellow carpet | ESTIMATE |
| HIVE_XS, HIVE_ROWS | x 6..8; z 6 facing north, z 7 facing south | ESTIMATE (one row forward after the review) |
| POST_X, POST_Z | x 5, 9; z 5, 8 | COUNT (one beside the end hives / in front of each row) |
| PIER_H, BACK_BEAM_Y | 1; 5 (5 clear rows over the back walk) | ESTIMATE |
| ROOF_SLOPE | rises to the front (-z, north) | USER (review: "tall part in the front") |
| EAVE, ROOF_X, ROOF_Z, ROOF_PITCH | 1; x 4..10; z 4..9; 1 row per block | ESTIMATE, COUNT |
| BACK_EAVE_Y, FRONT_EAVE_Y, FRONT_BEAM_Y | 5 (z 9); 10 (z 4); 8 (z 5) | COUNT |
| FENCE, GATE_X | x, z 2 and 13; x 7 | ESTIMATE |
| GATE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 13); 2 | ESTIMATE |
| PATH_FRONT, DOOR_PATH_Z | x 7, z 0..5; x 7, z 9 | ESTIMATE, COUNT |
| HOUSE_IN_W, HOUSE_IN_D | 8, 2 (inside floor 2 x 8) | USER (review: "maybe 2x8"; our reading) |
| HOUSE_X0, HOUSE_Z1 | x 2, z 13 (on the fence lines) | ESTIMATE |
| HOUSE (X1, Z0) | x 2..11, z 10..13 | COUNT |
| HOUSE_FRONT_H, HOUSE_DOOR_X, HONEYCOMB_Y, COUNTER_XS | 3; x 7; y 2; x 8..10 | ESTIMATE |
| TALL_CORNERS, AZALEAS | (3, 3), (12, 3), (12, 12), (12, 11), (12, 10); (6, 3), (8, 3) | ESTIMATE |
| FLOWERS, CLUMP | twelve kinds; 2 x 2 | ESTIMATE |
| WALK_Y, PLOT_CORNER (`apiary_export.py`) | 93 (ward walking level), (0, 0) = plot frame | USER (ward levels; no site chosen yet, Dec 2026) |

Open questions: the site (not chosen yet); the carpet
colour; more hives (the shelter can take a third row pair if lengthened).

## Renders

`python -m blockrender scenes/greymantle/apiary/apiary.py` writes, in `out/`:

- `apiary_iso.png`: the apiary from the front-left (the gate side);
- `apiary_iso_rear.png`: from the back-right: the shed roof rising to the
  front and the honey house's back wall;
- `apiary_front.png`: front elevation with a height ruler;
- `apiary_plan.png`: plan cut at y 2: hives, keeper's walk, flower beds
  (drawn flat), paths, honey house;
- `apiary_section.png`: section through the middle hive column of both rows
  and the honey house door, with the campfire-to-hive rise measured and the
  shed roof's heights (y 10 at the front, y 5 at the back);
- `apiary_honey_house.png`: the honey house with its roof, front wall and
  west wall cut away.

## 3D files

`python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]` writes, in
`out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 610 blocks, box 16 x 12 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

`python -m unittest scenes/greymantle/apiary/test_apiary.py` checks the hive
stacks, the hive directions and the walk in front of them, the roof over
every hive, the shed roof rising to the front (and the front posts taller
than the back), the flowers, the tall flowers' halves, the honey house (inside
floor 2 x 8, walls, door and path, fittings, honeycomb course), the fence and
gate, the lane, the glow and the vanilla export states.
