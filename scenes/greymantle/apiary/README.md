# Apiary

A beekeeper's yard in the greymantle style (light colourway: weathered
stone bricks on a cobblestone row, dark oak beams, spruce posts and lean-to
roof, deepslate tile roof), on one 16 x 16 plot. Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles` and `Canvas`, as the watch tower does; nothing in the castle folder
changes.

The brief: "We need a bee keeper area. Hives with campfires and carpet
above. Flowers around it." The hive stack (a campfire, a carpet laid on it,
the hive on the carpet) and the flowers round the hives are the user's; the
plot rule is the ward's.

Review (Dec 2026), the user: "Try a different spot for the honeycomb building
so it can be a little bigger. Maybe 2x8 honeycomb. Make the apiary roof slant
the other way, tall part in the front." Then, correcting our first reading
(which had enlarged the lean-to and given the hive shelter a shed roof): "You
made the apiary shed bigger not the honeycomb building. Keep the shed the
same just flip the roof. Make the honeycomb building roof the way it was,
double sided tile stairs." Our reading, recorded as USER:

1. The "honeycomb building" is the **hive shelter**. It moves to a new spot
   and grows to hold **2 x 8 hives**: two back-to-back rows of eight (our
   reading of "2x8 honeycomb"), 16 hives in all, under the first proposal's
   **double-sided deepslate-tile stair gable**.
2. The "apiary shed" is the **beekeeper's lean-to**. It keeps its size,
   spot, walls and fittings; only its roof is **flipped**, so the tall part
   is at the front (the open side) and it falls to the back wall.

Second review (Dec 2026), the user: "Apiary is too big. The log posts and
fence mean we can't walk around it now." Our reading (the 2 x 8 hives, the
double-sided tile-stair gable and the lean-to's size, spot and flipped roof
stay exactly as the user set them):

3. The **spruce fence and its gate go** entirely (the fence was our own
   estimate, never the user's). The gravel lane now joins the yard on every
   side; two lantern posts still mark the entrance either side of the front
   path.
4. A **walk loop** runs all the way round the hive shelter: the keeper's
   walk in front of each row (z 5 and z 8) is joined at both gable ends by a
   dirt-path column (x 2 west, x 13 east, z 4..9) that turns in along the
   eave lines (z 4 and z 9) round the corner posts. A player can walk front
   walk, west end, back walk, east end and back to the start without
   stepping over a post, hive, fence or tall plant. The posts stay; they
   stand inside the loop.

Every other number is an **estimate**, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the entrance is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (user's stack; 2 x 8: user's): sixteen beehives in two
  back-to-back rows of eight (x 4..11): the front row at z 6 faces north,
  the back row at z 7 faces south, so every entrance faces outward toward the flower beds. Each
  column is a lit campfire on the walking level (y 0), a yellow carpet on
  the campfire (y 1) and the hive on the carpet (y 2). A campfire calms a
  hive when it is at most 5 blocks below it, so honey bottles and
  honeycomb can be taken without angering the bees; here it is 2 below.
  The carpet covers the fire, so it cannot be walked into.
- **Shelter** (the "honeycomb building"; double-sided tile gable: user's):
  an open timber shelter over the hive rows, running across the yard: four
  posts at x 3, 12 and z 5, 8 (a stone-brick pier block, then spruce logs
  y 1..4), a dark oak beam ring at y 5 and a low double-sided
  deepslate-tile stair gable with the ridge along the rows (x 2..13, the
  whole usable width, z 4..9; eaves at y 5 on both sides, ridge rows z 6, 7
  at y 7), one row up per block, with open sides and open gable ends over
  the walk loop's ends. Four lanterns hang under the ridge (x 5 and 10, over
  each row). The cells in front of each row (z 5 and z 8, x 4..11, between
  the posts) are the keeper's walk: a dirt path under the roof with 5 clear
  rows, as in the first proposal.
- **Walk loop** (our reading of "we can't walk around it"): the keeper's
  walks are joined at both ends into one ring round the shelter. Loop cells
  (all dirt path, 5 clear rows under the roof):
  - front walk z 5, x 4..11; back walk z 8, x 4..11;
  - west end x 2, z 4..9, with links on z 4 and z 9 at x 3..4;
  - east end x 13, z 4..9, with links on z 4 and z 9 at x 11..12.
  The links go round the corner posts (x 3, 12 / z 5, 8), which stand
  inside the ring; the shelter's ends between the posts (x 3 and 12,
  z 6..7) stay flower beds. The gable's eave stairs over the ends are at
  y 5 and up, so the end columns keep 5 clear rows. The loop is joined to
  the entrance path (x 7, z 0..5) and, at x 7, z 9, to the path along z 10
  to the lean-to; the lean-to (z 11..13) is behind it and does not cut it.
- **Flowers** (round the hives): every free grass cell of the usable area is
  a flower, in 2 x 2 clumps of twelve kinds: dandelion, poppy, cornflower,
  allium, azure bluet, oxeye daisy, red, orange, white and pink tulips, lily
  of the valley and torchflower. Tall flowers stand in the corners: a lilac
  at the front-left, a peony at the front-right, and a rose bush, a lilac and
  a peony at the back-right (the back-left corner is the lean-to); none
  stands on the loop. With the fence gone the beds reach the usable edge:
  the front strip (z 2..4 between the loop's links), the shelter's two ends
  (x 3 and 12, z 6..7, under the gable) and the back (z 9..13 beside the
  lean-to): 54 flowers, all twelve kinds. Two flowering azaleas flank the
  entrance path (x 6 and 8, z 3), clear of the loop.
- **Entrance and paths**: no fence and no gate; the gravel lane joins the
  yard on every side. Two lantern posts (spruce fence 2 high, lantern on
  top) stand either side of the entrance path at x 6 and 8, z 2, and a third
  on the back-right corner (13, 13). A dirt path runs in from the lane at
  x 7 to the front walk, round the walk loop, out at x 7 (z 9) and along
  z 10 to the lean-to.
- **Beekeeper's lean-to** (the "apiary shed"; back-left corner, x 2..6,
  z 11..13, unchanged): stone-brick back and side walls on a cobblestone
  row, standing on the usable edge, an open front, and a spruce stair roof
  **tall at the front** (user's: the first proposal's roof flipped): y 5
  over the open front (z 11, 5 clear rows) falling one row per block to y 3
  over the back wall (z 13; the back wall is 3 high, y 0..2, and the side
  walls step up toward the front under the roof). Inside: a water cauldron, a chest (glass bottles,
  shears), two barrels (honeycomb, honey bottles), a honey block on display,
  a spruce-stair bench and a hanging lantern.
- **Glow**: lanterns and the covered campfires at the render's subtle glow
  (`glow=0.40`).

## Site (not chosen yet)

No site is chosen yet (USER, Dec 2026: module only). The module fits any
16 x 16 ward plot: ground Y 92, walking level Y 93, the entrance on the plot's
north (lane) side. The 3D files are in the plot frame, with the plot's
north-west corner at local (0, 0, 0); once a site is picked, set
`PLOT_CORNER` in `apiary_export.py` to that corner's world X, Z and paste at
plot corner X, Y 92, plot corner Z (rotation none). The ward JSON is
unchanged.

## Decisions

- **Shelter spot**: two rows of eight need 8 cells plus a post line at
  each end, so the rows run along x across the yard (hives x 4..11, posts
  x 3 and 12, centred on the usable area's middle, 7.5) and the gable spans
  the usable width. The rows moved one row forward (z 6/7, from z 7/8) so
  that a free path row (z 10) stays between the shelter's back eave (z 9)
  and the lean-to's open front (z 11), which keeps the lean-to exactly
  where it was. The entrance and its path stay on x 7.
- **Shelter ends**: the cells beside the end hives (x 3 and 12, z 6..7,
  between the posts) stay flower beds, so the flowers still reach round the
  shelter; the walk loop passes outside them, on x 2 and x 13.
- **Walk loop, not a smaller shelter**: the user kept the 2 x 8 hives and
  the gable, so we opened the walk instead of shrinking anything: the fence
  (our estimate) is gone and the loop's ends sit under the gable ends at
  x 2 and x 13, round the posts. The loop is a plain 1-wide dirt path with
  5 clear rows, joined to the lane by the entrance path and, since there is
  no fence, by the grass on every side.
- **Entrance markers**: the two lantern posts that flanked the gate stay either side of the
  entrance path (they do not touch it or the loop); the back-right corner
  lantern post stays too. The azaleas stay beside the entrance path, off
  the loop.
- **Shelter height**: posts 5 tall (beam ring y 5) rather than 4, so the hive
  fronts show under the eaves in the views and there is ample headroom. The
  9-block span between posts is carried by the beam ring with no middle
  posts, so the walks stay clear.
- **Lean-to heights**: the flip mirrors the first proposal's heights (y 3
  and y 5), so the open front keeps 5 clear rows and the back wall drops to
  3 high; the stacked barrels and the hanging lantern still fit under the
  roof.
- **Roof**: the style's deepslate tiles (as the main buildings), not spruce;
  the lean-to keeps the spruce stair roof of the style's small sheds (as the
  watch tower's shed).
- **Two azaleas** flank the entrance path rather than one, to keep the entrance
  symmetric.
- **Plan view**: flowers stand edge-on from above and vanish, so the plan
  draws every flower flat as its icon, and the tall ones by the icon of a
  flower of their colour (lilac as allium, peony as pink tulip, rose bush as
  poppy). View only.
- **Bees**: a few bees appear in the 3D renders. They are mobs, so the 3D
  files leave them out: move bees in from a nest (a hive broken with Silk
  Touch keeps its bees).
- **Lanterns**: four under the shelter ridge (two per row) for the longer
  rows; eight lights in all with the entrance, corner and lean-to lanterns.
- **New blocks**: lilac, peony, rose bush (2-tall flowers, both halves
  exported), azalea and flowering azalea were added to the library,
  procedurally drawn. (A honeycomb block was added to the library during the
  review; the apiary does not use it.)

## Constants (all in `apiary.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT, LANE | 16, 2 (usable x, z 2..13) | USER (the ward's plot rule) |
| CAMPFIRE_Y, CARPET_Y, HIVE_Y | 0, 1, 2 | USER (campfire, carpet on it, hive on top) |
| SMOKE_REACH | 5 | RULE (Minecraft) |
| CARPET | yellow carpet | ESTIMATE |
| HIVE_ROW_N, HIVES_PER_ROW | 2, 8 (16 hives) | USER (review: "Maybe 2x8 honeycomb"; our reading) |
| HIVE_X0, HIVE_XS | x 4; x 4..11 | ESTIMATE, COUNT |
| HIVE_ROWS | z 6 facing north, z 7 facing south | ESTIMATE |
| MID | x 7 (entrance and path line) | ESTIMATE |
| POST_X, POST_Z | x 3, 12; z 5, 8 | COUNT (one beside the end hives / in front of each row) |
| PIER_H, POST_H, BEAM_Y | 1, 5, 5 | ESTIMATE, COUNT |
| ROOF | double-sided gable of deepslate-tile stairs | USER (correction: "the way it was, double sided tile stairs") |
| EAVE, ROOF_X, ROOF_Z, EAVE_Y, RIDGE_Y | 1; x 2..13; z 4..9; 5; 7 | ESTIMATE, COUNT |
| LANTERN_XS | x 5, 10 | ESTIMATE |
| ENTRANCE_X, ENTRANCE_Z | x 7 (no fence, no gate); lantern posts on z 2 | ESTIMATE, COUNT |
| ENTRANCE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 13); 2 | ESTIMATE |
| LOOP_END_X | x 2, 13 (the walk loop's ends) | ESTIMATE (our reading of the second review) |
| LOOP_Z, LOOP_LINK_X | z 4..9; x 2..4 and 11..13 on z 4 and z 9 | COUNT |
| LOOP_HEADROOM | 2 free rows to walk | RULE (Minecraft) |
| PATH_FRONT, PATH_BACK_Z | x 7, z 0..5; z 10, x 3..7 (joined at x 7, z 9) | ESTIMATE |
| LEANTO | x 2..6, z 11..13 | ESTIMATE (kept: USER "Keep the shed the same") |
| LEANTO_SLOPE | rises to the open front (-z) | USER ("tall part in the front ... just flip the roof") |
| LEANTO_BACK_H, LEANTO_DEPTH, LEANTO_FRONT_H | 3 (back wall y 0..2, roof y 3); 2; 5 (roof y 5 at the front) | ESTIMATE, COUNT |
| TALL_CORNERS, AZALEAS | (3, 3), (12, 3), (12, 12), (11, 12), (12, 11); (6, 3), (8, 3) | ESTIMATE |
| FLOWERS, CLUMP | twelve kinds; 2 x 2 | ESTIMATE |
| WALK_Y, PLOT_CORNER (`apiary_export.py`) | 93 (ward walking level), (0, 0) = plot frame | USER (ward levels; no site chosen yet, Dec 2026) |

Open questions: the site (not chosen yet); the carpet
colour.

## Renders

`python -m blockrender scenes/greymantle/apiary/apiary.py` writes, in `out/`:

- `apiary_iso.png`: the apiary from the front-left (the entrance side);
- `apiary_iso_rear.png`: from the back-right: the back hive row and the
  lean-to;
- `apiary_front.png`: front elevation with a height ruler;
- `apiary_plan.png`: plan cut at y 2: hives, the walk loop round the
  shelter (a blue dashed ring), flower beds (drawn flat), paths, lean-to;
- `apiary_section.png`: section through a middle hive column (x 7) of both rows,
  with the campfire-to-hive rise measured;
- `apiary_cutaway.png`: the beekeeper's lean-to with its roof and west wall
  cut away (the flipped roof shows in the isos).

## 3D files

`python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]` writes, in
`out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 554 blocks, box 16 x 9 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

`python -m unittest scenes/greymantle/apiary/test_apiary.py` checks the hive
stacks, the two rows of eight (all calmed, back to back, facing outward), the
hive directions and the walk in front of them, the symmetric double-sided
gable over every hive, the flowers, the tall flowers' halves, the lean-to
(its spot, fittings, open front and roof higher at the front than the back),
the walk loop (a path search: from the front walk the back walk is reached
by the west end alone and by the east end alone, every loop cell has
headroom, the posts stand inside it, the lean-to stays clear of it and is
reached from the back walk), no fence or gate (the lane reaches the hives
along the path and joins the yard on every side), the lane, the glow and the vanilla export states.
