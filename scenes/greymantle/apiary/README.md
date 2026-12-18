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

Third review (Dec 2026), the user: "I liked the fence. I want the building
smaller. Have the fence hit the shed, not surround it. The honeycomb building
itself could be connected to the fence." Our reading (the 2 x 8 hives, their
stack and facing, the double-sided tile-stair gable and the lean-to stay as
the user set them):

5. The **spruce fence and its gate come back**, with the lantern posts
   either side of the gate on the front (north) side at x 7.
6. The **hive shelter is smaller**: it now covers only the 16 hives and the
   walk round them. The roof stops at the end posts (x 3..12, no overhang;
   it was x 2..13, the whole usable width), the posts and beams sit one row
   lower, and the four posts stand on the eave lines (z 4 and 9) at the
   corners, off every walk. Its end posts touch the fence (x 2), so the
   building is connected to the fence, as the user offered.
7. The **fence hits the shed and does not surround it**: the west fence
   (x 2) runs into the lean-to's west wall and the back fence (z 11, the
   lean-to's front line) runs into its east wall, and there it stops. The
   lean-to's walls close the gap, its open front faces the yard, and its
   back and east walls face the outside. Nothing runs behind or beside it.
8. **Walking round**: the fenced yard is 12 x 10 (x 2..13, z 2..11), not
   12 x 12. Outside it the gravel lane goes all the way round, past the
   fence and the lean-to's outer walls. Inside, a dirt-path ring goes all
   the way round the hives under the shelter (the first two reviews' walk,
   now tighter): the keeper's walks z 5 and z 8 joined at both gable ends.

Fourth review (Dec 2026), the user: "Keep the building. Just reduce the hive
count by a few." (An intermediate revision had replaced the building with a
different one; it was reverted, and this round starts again from the third
review's design.)

9. The **same honeycomb building, two hives fewer a row**: 12 hives in two
   back-to-back rows of six (`HIVES_PER_ROW = 6`, was 8), x 5..10. The
   building narrows to match and is otherwise identical: posts beside the
   end walks (x 4, 11), roof x 4..11, end walks x 4 and x 11, the same
   heights, beams, gable and lanterns. The two freed columns (x 3 and 12,
   between the building and the side fences) are flower beds.

Fifth review (Dec 2026), the user: "Move x4z4 to x5z4", then "x4z4 is a
position on apiary_plan. I wanted to see the whole behive moved one block
over."

10. The **whole honeycomb building moves one block east** (`HIVE_X0 = 6`,
    USER; it was centred at x 5): hives x 6..11, posts x 5 and 12, roof
    x 5..12, keeper's walks x 6..11, end walks x 5 and x 12, ridge
    lanterns over the end hives (x 6, 11). Nothing else changes. The
    vacated column x 4 (z 4..9) is flower bed like its neighbours; the
    east end walk and posts (x 12) now run right beside the east fence
    (x 13). The gate path (x 7) and the path along z 10 still join the
    walks at x 7.

Sixth review (Dec 2026), the user: "Shrink the small back shed 1 block
shorter" and, asked whether height or length: "4 high instead of 5 at the
front".

11. The **apiary shed is one block lower** (`LEANTO_BACK_H = 2`, USER):
    roof y 4 over the open front (z 11, 4 clear rows), y 3 at z 12, y 2
    over the back wall (z 13), its walls lowered to match. Same footprint,
    same slope, the same fittings in the same places (the stacked barrels
    and the hanging lantern, now at y 2, still fit). Nothing else changes.

In the drawings the hive shelter is labelled the **honeycomb building** and
the lean-to the **apiary shed**, the user's names.

Every other number is an **estimate**, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the gate is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (user's stack; 2 x 6: user's): twelve beehives in two
  back-to-back rows of six (x 6..11): the front row at z 6 faces north,
  the back row at z 7 faces south, so every entrance faces outward toward
  the walk and the flower beds. Each column is a lit campfire on the
  walking level (y 0), a yellow carpet on the campfire (y 1) and the hive
  on the carpet (y 2). A campfire calms a hive when it is at most 5 blocks
  below it, so honey bottles and honeycomb can be taken without angering
  the bees; here it is 2 below. The carpet covers the fire, so it cannot be
  walked into.
- **Shelter** (the "honeycomb building"; double-sided tile gable and
  "smaller": user's): an open timber shelter just big enough for the hives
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
- **Fence and gate** (user: "I liked the fence ... Have the fence hit the
  shed, not surround it"): spruce fence on the usable edge at the front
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
- **Beekeeper's lean-to** (the "apiary shed"; back-left corner, x 2..6,
  z 11..13, unchanged; one block lower since the sixth review): stone-brick back and side walls on a cobblestone
  row, standing on the usable edge, an open front, and a spruce stair roof
  **tall at the front** (user's: the first proposal's roof flipped): y 4
  over the open front (z 11, 4 clear rows) falling one row per block to y 2
  over the back wall (z 13; the back wall is 2 high, y 0..1, and the side
  walls step up toward the front under the roof). Inside: a water cauldron,
  a chest (glass bottles, shears), two barrels (honeycomb, honey bottles), a
  honey block on display, a spruce-stair bench and a hanging lantern.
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

- **Shelter size**: the building is the hives plus a walk cell at each end:
  6 + 2 = 8 wide (x 5..12; centred on the gate path at x 4..11 until the
  user moved it one block east). The end walks run
  right beside the end hives (x 5, 12) and the posts stand off them, at the
  corners on the eave lines (z 4, 9). West of the building a two-cell
  flower bed (x 3..4) lies between the posts and the fence; the east posts
  and end walk (x 12) stand beside the east fence (x 13). That is the smallest shelter that still covers the hives and
  the walk in front of each row; the roof lost its overhang (x 2..13 became
  x 3..12, then x 4..11, now x 5..12 after the move) and the posts and beams one row of height (beams y 4, was y 5);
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
  of the gate (as in the first proposal); the third lantern post moved to
  the fence's back-right corner (13, 11).
- **Tall flowers**: the yard's back-left corner (3, 10) stays low so the
  lean-to's honey block shows from the front; the fourth tall flower stands
  in the back bed instead.
- **Lean-to heights**: the flip mirrored the first proposal's heights (y 3
  and y 5); the user then lowered the whole shed one block ("4 high instead
  of 5 at the front"): roof y 4 at the front, y 2 over the back wall, which
  is 2 high. The stacked barrels (y 0..1, under the y 3 row) and the
  hanging lantern (y 2 at z 12) still fit under the roof, unchanged.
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
- **Lanterns**: four under the shelter ridge (two per row) for the longer
  rows; eight lights in all with the gate, corner and lean-to lanterns.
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
| HIVE_ROW_N, HIVES_PER_ROW | 2, 6 (12 hives) | USER ("Maybe 2x8 honeycomb", then "Just reduce the hive count by a few") |
| HIVE_X0, HIVE_XS | x 6; x 6..11 (one block east of centred) | USER ("Move x4z4 to x5z4 ... the whole behive moved one block over"); COUNT |
| HIVE_ROWS | z 6 facing north, z 7 facing south | ESTIMATE |
| MID, GATE_X | x 7 (gate and path line) | ESTIMATE |
| WALK_Z, LOOP_END_X | z 5, 8 (keeper's walks); x 5, 12 (the walk's ends) | COUNT |
| POST_X, POST_Z | x 5, 12; z 4, 9 (corners, off the walk) | COUNT |
| PIER_H, POST_H, BEAM_Y | 1, 4, 4 | ESTIMATE, COUNT |
| ROOF | double-sided gable of deepslate-tile stairs | USER (correction: "the way it was, double sided tile stairs") |
| ROOF_X, ROOF_Z, EAVE_Y, RIDGE_Y | x 5..12 (no overhang); z 4..9; 5; 7 | COUNT (USER: "I want the building smaller") |
| LANTERN_XS | x 6, 11 (over the end hives) | ESTIMATE |
| WALK_HEADROOM | 2 free rows to walk | RULE (Minecraft) |
| FENCE_X, FENCE_Z, LEANTO_Z0 | x 2, 13; z 2 (front), 11 (back, the lean-to's front line) | ESTIMATE (USER: "I liked the fence ... hit the shed, not surround it") |
| GATE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 11); 2 | ESTIMATE |
| PATH_FRONT, PATH_BACK_Z | x 7, z 0..5; z 10, x 4..7 (joined at x 7, z 9) | ESTIMATE |
| LEANTO | x 2..6, z 11..13 | ESTIMATE (kept: USER "Keep the shed the same") |
| LEANTO_SLOPE | rises to the open front (-z) | USER ("tall part in the front ... just flip the roof") |
| LEANTO_BACK_H, LEANTO_DEPTH, LEANTO_FRONT_H | 2 (back wall y 0..1, roof y 2); 2; 4 (roof y 4 at the front) | USER ("Shrink the small back shed 1 block shorter"; "4 high instead of 5 at the front"), COUNT |
| YARD, BACK_BED | x 3..12, z 3..10 (inside the fence); x 7..13, z 12..13 | COUNT |
| TALL_FLOWERS, AZALEAS | (3, 3), (12, 3), (12, 10), (13, 13); (6, 3), (8, 3) | ESTIMATE |
| FLOWERS, CLUMP | twelve kinds; 2 cells a kind | ESTIMATE |
| WALK_Y, PLOT_CORNER (`apiary_export.py`) | 93 (ward walking level), (0, 0) = plot frame | USER (ward levels; no site chosen yet, Dec 2026) |

Open questions: the site (not chosen yet); the carpet
colour.

## Renders

`python -m blockrender scenes/greymantle/apiary/apiary.py` writes, in `out/`:

- `apiary_iso.png`: the apiary from the front-left (the gate side);
- `apiary_iso_rear.png`: from the back-right: the back hive row and the
  lean-to;
- `apiary_front.png`: front elevation with a height ruler;
- `apiary_plan.png`: plan cut at y 2 (the shed's back roof row, y 2, shows): hives, the walk round them (a blue
  dashed ring), the fence and gate meeting the lean-to, flower beds (drawn
  flat), paths, lean-to;
- `apiary_section.png`: section through a middle hive column (x 7) of both rows,
  with the campfire-to-hive rise measured;
- `apiary_cutaway.png`: the beekeeper's lean-to with its roof and west wall
  cut away (the flipped roof shows in the isos).

## 3D files

`python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]` writes, in
`out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 526 blocks, box 16 x 9 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

`python -m unittest scenes/greymantle/apiary/test_apiary.py` checks the hive
stacks, the two rows of six (all calmed, back to back, facing outward), the
hive directions and the walk in front of them, the symmetric double-sided
gable over every hive, the smaller shelter (48 roof cells, fewer than the
72 and 60 before; the freed end columns are flower beds; no overhang past the end posts; no post on the walk), the
flowers (all twelve kinds inside the fence), the tall flowers' halves, the
lean-to (its spot, fittings, open front and roof higher at the front than
the back), the walk round the hives (a path search: from the front walk the
back walk is reached by the west end alone and by the east end alone; every
ring cell has headroom; the ring lies inside the fence and is reached from
the gate; the lean-to's front is reached from the back walk), the fence and
gate (the fence line exactly as designed, the gate on the front between
the lantern posts), the fence meeting the lean-to (it touches the west and
east walls, never runs behind or beside it, and the lean-to opens on the
yard), the walk round the outside (with the gate shut the fence and lean-to
close the yard; the lane reaches every fence cell and the lean-to's outer
walls; with it open the gate path reaches the front walk), the lane, the
glow and the vanilla export states.
