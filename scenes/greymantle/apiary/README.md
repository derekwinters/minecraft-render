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
   now tighter): the keeper's walks z 5 and z 8 joined at both gable ends
   by x 3 and x 12.

Fourth review (Dec 2026), the user: "That's still big I asked for the
building to be smaller". Our reading (the hives, their stack and facing, the
double-sided tile-stair gable, the fence and the lean-to stay as the user
set them):

9. The honeycomb building **is** the 2 x 8: its whole footprint is the
   2 x 8 block of hive columns (x 4..11, z 6..7), 16 hives and nothing
   else. The shelter's posts, piers, beam ring, hanging lanterns and big
   roof are gone.
10. The **double-sided deepslate-tile stair gable** sits straight on the
    hives at y 3: one stair row over each hive row, back to back, each
    rising to the ridge between the rows. No overhang: the building is
    8 x 2 in plan and 4 rows tall (y 0..3).
11. The walk round the hive block, the fence, gate and lean-to stay; the
    cells the posts stood on are flower beds now. The walk is open to the
    sky.

Every other number is an **estimate**, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build. The
plot is x, z 0..15 and z = 0 is its front (north) edge, where the gate is.
The ward's 2-block gravel lane runs round the border (x, z 0..1 and 14..15),
so the usable area is x, z 2..13 (12 x 12). y = 0 is the walking level
(ground blocks at y = -1): world Y 93, ground Y 92.

## Design

- **Hives** (user's stack; 2 x 8: user's): sixteen beehives in two
  back-to-back rows of eight (x 4..11): the front row at z 6 faces north,
  the back row at z 7 faces south, so every entrance faces outward toward
  the walk and the flower beds. Each column is a lit campfire on the
  walking level (y 0), a yellow carpet on the campfire (y 1) and the hive
  on the carpet (y 2). A campfire calms a hive when it is at most 5 blocks
  below it, so honey bottles and honeycomb can be taken without angering
  the bees; here it is 2 below. The carpet covers the fire, so it cannot be
  walked into.
- **Hive building** (the "honeycomb building"; 2 x 8, double-sided tile
  gable and "smaller": user's): nothing but the hive block, x 4..11,
  z 6..7 (8 x 2 in plan, 16 columns), capped by a double-sided
  deepslate-tile stair gable at y 3: the stairs over z 6 rise south and
  those over z 7 rise north, meeting in a ridge between the rows; the gable
  ends are the end stairs' own profile at x 4 and x 11. No posts, beams or
  overhang; the building is 4 rows tall (campfire, carpet, hive, roof).
- **Walk round the hives** (inside the fence): a 1-wide dirt-path ring
  round the hive block, open to the sky:
  - front walk z 5, x 4..11, in front of the north-facing hives;
  - back walk z 8, x 4..11, in front of the south-facing hives;
  - west end x 3, z 5..8, and east end x 12, z 5..8, beside the end
    hives, between them and the side fences.
  The ring joins the gate path (x 7, z 0..4) and, at x 7, z 9, the path
  along z 10 to the lean-to's open front (x 4..7).
- **Fence and gate** (user: "I liked the fence ... Have the fence hit the
  shed, not surround it"): spruce fence on the usable edge at the front
  (z 2) and the sides (x 2 and 13), and a back line on z 11, the lean-to's
  front line. The west side stops at z 10 against the lean-to's west wall,
  the back line at x 7 against its east wall: the lean-to closes the corner
  and stands half out of the yard. A spruce fence gate at x 7, z 2, with
  lantern posts (fence 2 high, lantern on top) at x 6 and 8 in the fence
  line, and a third lantern post on the back-right corner (13, 11).
- **Walk round the outside**: the gravel lane (2 wide) goes all the way
  round the plot, past the front fence and gate, both side fences, the back
  bed and the lean-to's west, back and east walls.
- **Flowers** (round the hives): every free grass cell is a flower, two of a
  kind side by side: inside the fence the front bed (z 3), the beds just
  outside the walk ring (z 4 and z 9, x 3..12, where the shelter posts
  stood) and the back bed beside the
  lean-to path (z 10), holding all twelve kinds (dandelion, poppy,
  cornflower, allium, azure bluet, oxeye daisy, red, orange, white and pink
  tulips, lily of the valley and torchflower); outside the fence a back bed
  beside the lean-to (x 7..13, z 12..13) off the lane. 41 short flowers in
  all. Tall flowers: a lilac (3, 3) and a peony (12, 3) in the yard's front
  corners, a rose bush (12, 10) in its back-right corner and a peony (13, 13)
  in the back bed; none stands on a walk. Two flowering azaleas flank the
  gate path (x 6 and 8, z 3).
- **Beekeeper's lean-to** (the "apiary shed"; back-left corner, x 2..6,
  z 11..13, unchanged): stone-brick back and side walls on a cobblestone
  row, standing on the usable edge, an open front, and a spruce stair roof
  **tall at the front** (user's: the first proposal's roof flipped): y 5
  over the open front (z 11, 5 clear rows) falling one row per block to y 3
  over the back wall (z 13; the back wall is 3 high, y 0..2, and the side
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

- **Hive building size**: the user asked twice for a smaller building, so
  the building is now the hive block itself (8 x 2 cells, 4 rows tall) and
  nothing more: the gable caps the hives with one stair row per side and no
  overhang. Two stairs back to back make the smallest double-sided gable
  there is; a ridge row or end caps would add height or width.
- **Not connected to the fence**: the user offered tying the building into
  the fence, but the walk round the hives needs a cell at each end (x 3,
  x 12) between the block and the side fences, so the block stands free.
- **Open walk**: with the roof only over the hives the walks are open to the
  sky; each hive entrance has clear air in front.
- **Fence line**: the back fence sits on the lean-to's front line (z 11), not
  on the usable edge (z 13), so the fence plainly ends at the lean-to's two
  front corners and the lean-to's back and east walls face the outside. This
  also makes the yard 12 x 10, smaller than the usable area. The sides and
  front stay on the usable edge: the walk ring and the beds round it need
  the full width inside. (Tightening the yard round the small block was
  considered; it would squeeze out the beds and the twelve flower kinds.)
- **Back bed**: the strip outside the back fence beside the lean-to (x 7..13,
  z 12..13) stays grass with flowers, off the lane.
- **Gate and markers**: the lantern posts stand in the fence line either side
  of the gate (as in the first proposal); the third lantern post moved to
  the fence's back-right corner (13, 11).
- **Tall flowers**: the yard's back-left corner (3, 10) stays low so the
  lean-to's honey block shows from the front; the fourth tall flower stands
  in the back bed instead.
- **Lean-to heights**: the flip mirrors the first proposal's heights (y 3
  and y 5), so the open front keeps 5 clear rows and the back wall drops to
  3 high; the stacked barrels and the hanging lantern still fit under the
  roof.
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
- **Lanterns**: four lights in all: the two gate posts, the corner post and
  the lean-to's hanging lantern (the shelter's hanging lanterns went with
  the shelter).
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
| MID, GATE_X | x 7 (gate and path line) | ESTIMATE |
| WALK_Z, LOOP_END_X | z 5, 8 (keeper's walks); x 3, 12 (the walk's ends) | COUNT |
| ROOF | double-sided gable of deepslate-tile stairs | USER (correction: "the way it was, double sided tile stairs") |
| BUILDING, ROOF_Y, BUILDING_TOP | x 4..11, z 6..7 (2 x 8, the hive block); 3; 3 (4 rows) | COUNT (USER: "That's still big I asked for the building to be smaller") |
| WALK_HEADROOM | 2 free rows to walk | RULE (Minecraft) |
| FENCE_X, FENCE_Z, LEANTO_Z0 | x 2, 13; z 2 (front), 11 (back, the lean-to's front line) | ESTIMATE (USER: "I liked the fence ... hit the shed, not surround it") |
| GATE_LANTERNS, CORNER_LANTERN, LANTERN_POST_H | x 6, 8 at z 2; (13, 11); 2 | ESTIMATE |
| PATH_FRONT, PATH_BACK_Z | x 7, z 0..5; z 10, x 4..7 (joined at x 7, z 9) | ESTIMATE |
| LEANTO | x 2..6, z 11..13 | ESTIMATE (kept: USER "Keep the shed the same") |
| LEANTO_SLOPE | rises to the open front (-z) | USER ("tall part in the front ... just flip the roof") |
| LEANTO_BACK_H, LEANTO_DEPTH, LEANTO_FRONT_H | 3 (back wall y 0..2, roof y 3); 2; 5 (roof y 5 at the front) | ESTIMATE, COUNT |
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
- `apiary_plan.png`: plan cut at y 2: hives, the walk round them (a blue
  dashed ring), the fence and gate meeting the lean-to, flower beds (drawn
  flat), paths, lean-to;
- `apiary_section.png`: section through a middle hive column (x 7) of both rows,
  with the campfire-to-hive rise measured and the roof stair on top: the
  whole 4-row, 2-deep building;
- `apiary_cutaway.png`: the beekeeper's lean-to with its roof and west wall
  cut away (the flipped roof shows in the isos).

## 3D files

`python scenes/greymantle/apiary/apiary_export.py [OUT_DIR]` writes, in
`out/apiary_3d/`: `apiary.litematic`, `apiary.nbt`, `apiary.obj` and
`apiary.mtl`, `apiary_viewer.html` (a self-contained browser viewer with a
layer slider) and `apiary_placement.txt` (the paste corner and how to place
it). 467 blocks, box 16 x 7 x 16, in the plot frame: paste corner = the plot's
north-west corner X, Y 92, Z once a site is chosen (see Site).

`python -m unittest scenes/greymantle/apiary/test_apiary.py` checks the hive
stacks, the two rows of eight (all calmed, back to back, facing outward), the
hive directions with clear air and a walk cell in front of each, the hive
building exactly the 2 x 8 block (every block of it inside x 4..11,
z 6..7, y 0..3, the block full, no posts or beams), the symmetric
double-sided gable cap (one stair row on each hive row at y 3, each rising
to the ridge), the
flowers (all twelve kinds inside the fence), the tall flowers' halves, the
lean-to (its spot, fittings, open front and roof higher at the front than
the back), the walk round the hives (a path search: from the front walk the
back walk is reached by the west end alone and by the east end alone; every
ring cell is open to the sky; the ring lies inside the fence and is reached from
the gate; the lean-to's front is reached from the back walk), the fence and
gate (the fence line exactly as designed, the gate on the front between
the lantern posts), the fence meeting the lean-to (it touches the west and
east walls, never runs behind or beside it, and the lean-to opens on the
yard), the walk round the outside (with the gate shut the fence and lean-to
close the yard; the lane reaches every fence cell and the lean-to's outer
walls; with it open the gate path reaches the front walk), the lane, the
glow and the vanilla export states.
