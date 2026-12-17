# Apiary

A beekeeper's yard in the greymantle style (light colourway: weathered
stone bricks on a cobblestone row, dark oak beams, spruce posts, fence and
roof, deepslate tile roof), on one 16 x 16 plot. Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles` and `Canvas`, as the watch tower does; nothing in the castle folder
changes.

The brief: "We need a bee keeper area. Hives with campfires and carpet
above. Flowers around it." The hive stack (a campfire, a carpet laid on it,
the hive on the carpet) and the flowers round the hives are the user's; the
plot rule is the ward's; every other number is an **estimate**, ready to be
corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the gate is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (user's stack): six beehives in two back-to-back rows of three
  (x 6..8): the front row at z 7 faces north, the back row at z 8 faces
  south, so every entrance faces outward toward the flower beds. Each
  column is a lit campfire on the walking level (y 0), a yellow carpet on
  the campfire (y 1) and the hive on the carpet (y 2). A campfire calms a
  hive when it is at most 5 blocks below it, so honey bottles and
  honeycomb can be taken without angering the bees; here it is 2 below.
  The carpet covers the fire, so it cannot be walked into.
- **Shelter**: an open timber shelter over the hive rows: four posts at x 5,
  9 and z 6, 9 (a stone-brick pier block, then spruce logs y 1..4), a dark
  oak beam ring at y 5 and a low deepslate-tile gable roof with the ridge
  along x (x 4..10, z 5..10, eaves at y 5, ridge rows at y 7), one row up per
  block, with open sides and open gable ends. Two lanterns hang under the
  ridge between the rows. The cells in front of each row (z 6 and z 9) are
  the keeper's walk: a dirt path under the roof with 5 clear rows.
- **Flowers** (round the hives): every free grass cell of the usable area is
  a flower, in 2 x 2 clumps of twelve kinds: dandelion, poppy, cornflower,
  allium, azure bluet, oxeye daisy, red, orange, white and pink tulips, lily
  of the valley and torchflower. Tall flowers stand in the corners: a lilac
  at the front-left, a peony at the front-right, and a rose bush, a lilac and
  a peony at the back-right (the back-left corner is the lean-to). Two
  flowering azaleas flank the path just inside the gate.
- **Fence and paths**: a spruce fence on the usable edge (x, z 2 and 13),
  one spruce fence gate in the front side at x 7, lantern posts (fence 2
  high, lantern on top) either side of the gate and on the back-right
  corner. A dirt path runs from the lane through the gate to the shelter,
  round the hives under the roof, and along z 10 to the lean-to.
- **Beekeeper's lean-to** (back-left corner, x 2..6, z 11..13): stone-brick
  back and side walls on a cobblestone row, standing on the fence line, an
  open front 3 clear, and a spruce stair roof falling to the front (y 5 at
  the back to y 3). Inside: a water cauldron, a chest (glass bottles,
  shears), two barrels (honeycomb, honey bottles), a honey block on display,
  a spruce-stair bench and a hanging lantern.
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
  three-wide rows centre on x 7, so the gate, the path and the ridge lanterns
  sit on x 7 (the 12-wide usable area's middle is 7.5).
- **Shelter height**: posts 5 tall (beam ring y 5) rather than 4, so the hive
  fronts show under the eaves in the views and there is ample headroom.
- **Roof**: the style's deepslate tiles (as the main buildings), not spruce;
  the lean-to keeps the spruce stair roof of the style's small sheds (as the
  watch tower's shed).
- **Two azaleas** flank the gate path rather than one, to keep the entrance
  symmetric.
- **Plan view**: flowers stand edge-on from above and vanish, so the plan
  draws every flower flat as its icon, and the tall ones by the icon of a
  flower of their colour (lilac as allium, peony as pink tulip, rose bush as
  poppy). View only.
- **Bees**: a few bees appear in the 3D renders. They are mobs, so the 3D
  files leave them out: move bees in from a nest (a hive broken with Silk
  Touch keeps its bees).
- **New blocks**: lilac, peony, rose bush (2-tall flowers, both halves
  exported), azalea and flowering azalea were added to the library,
  procedurally drawn.

## Constants (all in `apiary.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT, LANE | 16, 2 (usable x, z 2..13) | USER (the ward's plot rule) |
| CAMPFIRE_Y, CARPET_Y, HIVE_Y | 0, 1, 2 | USER (campfire, carpet on it, hive on top) |
| SMOKE_REACH | 5 | RULE (Minecraft) |
| CARPET | yellow carpet | ESTIMATE |
| HIVE_XS, HIVE_ROWS | x 6..8; z 7 facing north, z 8 facing south | ESTIMATE |
| POST_X, POST_Z | x 5, 9; z 6, 9 | COUNT (one beside the end hives / in front of each row) |
| PIER_H, POST_H, BEAM_Y | 1, 5, 5 | ESTIMATE, COUNT |
| EAVE, ROOF_X, ROOF_Z, EAVE_Y, RIDGE_Y | 1; x 4..10; z 5..10; 5; 7 | ESTIMATE, COUNT |
| FENCE, GATE_X | x, z 2 and 13; x 7 | ESTIMATE |
| GATE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 13); 2 | ESTIMATE |
| PATH_FRONT, PATH_BACK_Z | x 7, z 0..6; z 10, x 3..7 | ESTIMATE |
| LEANTO, LEANTO_FRONT_H | x 2..6, z 11..13; 3 | ESTIMATE |
| TALL_CORNERS, AZALEAS | (3, 3), (12, 3), (12, 12), (11, 12), (12, 11); (6, 3), (8, 3) | ESTIMATE |
| FLOWERS, CLUMP | twelve kinds; 2 x 2 | ESTIMATE |
| WALK_Y, PLOT_CORNER (`apiary_export.py`) | 93 (ward walking level), (0, 0) = plot frame | USER (ward levels; no site chosen yet, Dec 2026) |

Open questions: the site (not chosen yet); the carpet
colour; more hives (the shelter can take a third row pair if lengthened).

## Renders

`python -m blockrender scenes/greymantle/apiary/apiary.py` writes, in `out/`:

- `apiary_iso.png`: the apiary from the front-left (the gate side);
- `apiary_iso_rear.png`: from the back-right: the back hive row and the
  lean-to;
- `apiary_front.png`: front elevation with a height ruler;
- `apiary_plan.png`: plan cut at y 2: hives, keeper's walk, flower beds
  (drawn flat), paths, lean-to;
- `apiary_section.png`: section through the middle hive column of both rows,
  with the campfire-to-hive rise measured;
- `apiary_cutaway.png`: the beekeeper's lean-to with its roof and west wall
  cut away.

## 3D files

`python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]` writes, in
`out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 525 blocks, box 16 x 9 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

`python -m unittest scenes/greymantle/apiary/test_apiary.py` checks the hive
stacks, the hive directions and the walk in front of them, the roof over
every hive, the flowers, the tall flowers' halves, the lean-to, the fence and
gate, the lane, the glow and the vanilla export states.
