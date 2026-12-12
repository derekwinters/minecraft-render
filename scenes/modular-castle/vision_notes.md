# Modular castle: the vision (v6: enchanting tower, workshop, closed stable loft; wall rules v5)

Derek (USER): "I want a outer wall with towers then the interior buildings
can just have space between them"; few or no inner walls; don't keep
tearing down wall towers.

So the castle is **one ward**: a closed curtain with corner towers round the
outside, and free-standing buildings inside with space between them.
Connection rules: the connections thread's spec
(`modular-castle/connections/connections_and_foundations.md`, v5),
summarised in `catalog.md` ("Layout: one walled ward"). Scene: `vision.py`;
kit: `kit.py` (canonical wall builders); block counts: `vision_materials.md`.
Every size is a proposal (ESTIMATE) except the 16 x 16 cell (USER), the
2-block floors (USER), the growth rule (USER: push a side out, keep every
tower), the 4-thick curtain with an inner railing and the 2 lane (USER, v5)
and the 6-row storey standard agreed with the interiors thread.

## What changed in v6

Derek (USER): "I don't like the back of the stable being open. Skip the
great hall in the first ward, what can we use instead? Let's do enchantment
tower instead of chapel."

- **Stable: back closed.** What was open: the hay loft's walk side. The
  loft (floor 15 = the right walk) had no wall between its floor and the
  roof's high edge (16..18) along its whole length, only the 3 roof posts,
  and the curtain's railing was left out there, so from the walk (and from
  outside, over the parapet) you looked straight into the loft. The ward
  face, the gable ends and the roof were already closed. Now
  (`rooms.stable_wall_a(closed=True)`): a stone-brick wall on the loft's
  walk-side row (x 67), 3 high (15..17) up to the roof's underside, the 3
  stripped-spruce posts kept in it, with **2 dark oak doors, 1 wide**, from
  the walk (z 37 by the tack-room end, z 59 by the groom's room). The
  railing (x 68) is back along the whole stable except in front of the 2
  doors. The tack-room ladder moved off the walk-side row (it came up at the
  wall's foot) to the partition to stall 1. Roof unchanged (top 18 = walk +
  3). `vision.check_stable` now also checks the wall (no hole at 15..17)
  and that the 2 railing gaps match the 2 doors.
- **Chapel out, enchanting tower in** (back left). Option J of the
  enchant-tower thread (`enchant_tower_j.py` on the F / H / I builders,
  brought in as modules; the thread's library blocks diorite, diorite wall,
  potion bottles, sand, sugar cane and a plain red `bed` added). Placed in
  the ward without its own 16 x 16 plinth and gravel yard (the ward pad
  replaces them): the 13 x 13 octagon at x 31..43, z 53..65 plus its door's
  diorite-wall lantern posts at z 52, so a 13 x 14 footprint; g 13; 47 high
  (finial at 57). Door on a new **back lane** (z 48..51, at 13). It sits
  1 right of and 4 behind the chapel's old spot: x 31 keeps 2 from the BL
  tower's proud corner (at x 30 the corner gap would be 1), z 52 is forced
  by the workshop in front.
- **Great hall out, `FRONT_LEFT` in** (front left). One switch in
  `vision.py`: `'workshop'` (default; workshop over material vault, variant
  U of the workshop-vaults thread, `WORKSHOP_KEY = 'ore'`, the blacksmith),
  `'kitchen'` (kitchen house, `rooms.kitchen`), `'lava'` (lava house,
  `lava_house.py` from the lava-house thread) or `'yard'` (open gravel yard
  with stores and lanterns). All four build and pass every check. The
  modules are turned a quarter (hands kept) so their front door faces +x
  onto the main route. Workshop: building 14 x 14 at x 30..43, z 34..47,
  plot 16 x 16 at x 30..45, z 33..48 with the golem vault under all of it
  (down to 4 = g-9); its front 2 rows (x 44..45) are the route's left
  strip. Library from that thread: copper chest, copper golem, furnace,
  blast furnace, stonecutter, buttons, crying obsidian, nether portal, a
  few accent stairs, and item frames lying flat (`wall='-y'`).
- **Moves it forced** (the workshop needs 14 x 14; the hall had 13 x 10):
  main route 1 right (x 43..48 -> 44..49; route head court, cross lane and
  paths with it); the front-left slot runs to z 47, so the cross lane to the
  tall house is now x 44..56 only and the back row's lane moved back to
  z 48..51; the low-court steps arrive on the back lane. Nothing else
  moved: tall and short tower houses, stable, gatehouse, garden, well, low
  lane / court, lean-to, farm.

## What changed for wall rules v5

- **Curtain 4 thick** (local 0..3, was 3): row 0 field parapet with merlons
  and accent coping, rows 1..2 the 2-wide walk at g+6, row 3 the **inner
  railing**, a stone-brick wall block at g+6 along the city face. The old
  "no inner rail" rule is gone. About 440 blocks per 16-long segment.
- **Corner towers 8 x 8** at local -3..4 (was 7 x 7 at -3..3): 3 out on both
  faces, row 4 stands 1 proud of the curtain's inner face (row 3); 1-wide
  ground door in the inner corner block (4, 4). Interval towers (not used
  here) are 5 x 7, depth -3..3.
- **Gap to the wall 2** (was 3), so building zones on a wall side still start
  at local 6; in a corner cell the block at local (6, 6) is out (2 from the
  tower's proud corner). `kit.WALL_GAP`, `kit.ZONE_FROM`.
- Everything in `kit.py` derives from `WALL_THICK` and `CORNER_IN` /
  `CORNER_OUT` (curtain rows, railing row, corner and interval tower boxes,
  `'abut'` depth, door lanes).
- **Wall-attached:** `'abut'` buildings start at local 4 (one further into
  the ward); `'into'` buildings keep their box and protrude 1 less into the
  ward (D - 4). Walk doors stay 2 x 3 on walk rows 1..2.
- **Railing at openings:** the railing would stand between the walk and
  anything an `'abut'` building opens onto it, so `kit.wall_attached` takes
  it out there: in front of a 2 x 3 walk door, and over `rail_gap`, the part
  of the building that is open to the walk. The stable uses
  `rail_gap = (1, W-2)`: no railing along its open hay loft (z 32..63),
  railing back on at both stone gable ends (z 31 and 64) and beyond. A
  building whose roof stays under the walk keeps the railing in front of
  it. `'into'` buildings replace the railing row with their own walls. At
  tower walk doors the railing simply ends at the tower wall. The gatehouse
  body runs 2 past the inner face and fills the lane there (spec: fine).

### Re-fit of the ward (what moved)

The stable abuts at local 4 now (x 60..67, was 61..68), so the old front
row **hall | route 6 | tall tower house | 4 | stable** needed 41 blocks
across 40 (x 28..67): no position kept every gap. With the chapel 14 x 14,
the back row had the same problem against the short tower house. The
re-fit, with every spec gap kept:

- **Tall tower house** moved from the front right (x 49..56, z 34..43) to the
  back right (x 48..55, z 48..57), door now on its front (-z) onto the cross
  lane; 4 clear of the stable and of the chapel.
- **Chapel** moved from x 43..56 to the back left (x 30..43, z 48..61): door
  still onto the cross lane (x 33), 2 from the left curtain's inner face.
- **Short tower house** moved along the back curtain from x 31..38 (cell
  (1, 3), u 7) to x 48..55 (cell (2, 3), u 8), behind the tall tower house:
  at u 7 it was 3 from the chapel and stood in the BL tower's new door court
  (the door moved to u 4, so the 3 clear in front are u 5..7).
- **Kitchen garden and well** took the tall house's old place right of the
  main route (garden x 50..55, z 34..39; well x 51..53, z 41..43).
- **Low court** split: the back lane (z 66..67) is cut to g 3 from the BL
  tower's door (x 28) to a court at the short tower house's -x door
  (x 45..47, z 62..67); a 2-wide flight (x 45..46, z 61 -> 51) climbs from
  it to the cross lane between the chapel and tall house pads.
- **Lean-to** moved to the back lane behind the stable's end (x 57..62,
  z 66..67), clear of the BR tower's door court (x 64..66).
- **Stable yard** x 57..59 (was 58..60), gate court x 43..59, FR link
  x 60..66, z 28..30 (out of the new railing row z 27).
- The great hall did not move. The stable kept z 31..64 (u 7 = 2 clear of
  both corner towers' proud rows).

## Wall-attached stable (option A, chosen by Derek)

Derek: "The short tower house connected to the outer wall. That could be a
cool idea for how the stable works as well." The function-rooms thread drew
two options; Derek chose **A**, a 7-stall lean-to range against the curtain
with its hay loft at the walk (`rooms.stable_wall_a`; its notes:
function-rooms `ROOMS.md`, "Wall-attached stable"). All stable sizes are
ESTIMATE.

- **Where: the right curtain**, cell (3, 1), local u 7..40, d 4..11: x 60..67,
  z 31..64, g 9 (the right curtain's g). Not the left (staked to be pushed
  out: its curtain comes down), not the front (the gatehouse), not the back
  (the short tower house, and the back curtain's g 3 would sink the stalls
  5 below the ward). u 7 keeps 2 clear of both corner towers' proud rows;
  the FR and BR tower doors open along the front and back lanes, so their
  door courts (x 64..66) stay clear.
- **How it joins:** `kit.wall_attached(..., mode='abut', walk_door=False,
  rail_gap=[the 2 loft doors])` with `vision.stable_canonical`, which draws
  `rooms.stable_wall_a` in the kit's canonical frame. The curtain stays whole
  and is the back wall of every stall.
- **Loft = walk, closed (v6):** the loft floor is at 15, flush with the
  right walk (x 69..70). Its walk side is a stone-brick wall (x 67, 15..17)
  with 2 doors (z 37, 59); the railing row (x 68) stands everywhere except
  in front of the doors. The walk itself is unchanged: 2 wide, 3 clear
  rows, continuous from the FR to the BR tower. `vision.check_stable`
  checks the walk end to end, the loft flush, the roof top, the wall and
  the railing: out at z 37 and 59, in on z 29..66 elsewhere.
- **Roof (the exception):** mono-pitch slate, **top at 18 = walk + 3** over
  the loft's walk edge (on 3 stripped-spruce posts), falling to the ward wall
  (eave over x 59). The USER-approved exception to the lean-to rule (catalog,
  "Exception: wall stable roof rises to walk+3"). The roof's high edge stands
  beside the walk, never over it; the stone gable ends stop 2 short of each
  corner tower's proud row, so the towers' walk doors are not touched.
- **Ground:** the stalls are level at 9 on the stable's own foundation. A
  **stable yard** (x 57..59, z 30..54) is cut to 9 in front of the ward wall
  and joins the **gate court** along the front curtain (x 43..59): horses
  come in at the gate and walk to the wagon doors without climbing. The
  yard links to the FR tower's door lane (x 60..66, z 28..30). No paddock
  inside the ward; hay and a barrel stand in the yard.
- **Inside:** 7 stalls 3 x 3 against the curtain (gate, hay bale, water
  trough, lantern), 3-wide aisle, tack room at the back end with the ladder
  up (on the partition to stall 1), groom's room in the loft at the front
  end. Close-up:
  `vision_stable.png`.

## Wall-attached short tower house (Derek: "The short tower house connected to the outer wall")

- **Where:** built into the **back curtain** at x 48..55, z 64..71 (cell
  (2, 3), local u 8..15), behind the tall tower house (6 clear) and 4 clear
  of the enchanting tower. Back, not left: the left side is staked to be pushed out.
  Seen in the main view behind the tall house, in the rear view from
  outside, and close up in `vision_wallhouse.png`.
- **How it joins:** mode `'into'`: its back wall IS the curtain's field face
  (z 71), so the curtain is continuous and the parapet and the railing stop
  at its side walls like at any wall tower; it protrudes 4 into the ward
  (z 64..67). g = the back curtain's g 3, so its **first floor (9) is the
  back walk**: the walk runs through it by a 2 x 3 walk door in each side
  wall (x 48 and x 55, z 69..70, y 9..11).
- **Ground door** at g 3 in the -x side wall (x 47, z 66), into the **low
  court** at 3 (x 45..47, z 62..67) on the low back lane, with the 2-wide
  flight up into the ward. The ward face (z 64) has the banners and windows
  from the first floor up. Chimney stays on the +x side wall.
- **Generic:** `kit.wall_attached(...)` / `kit.wall_tower_house(...)`; any
  building drawn in canonical orientation (back wall at z = D-1) can be
  attached in `'into'` or `'abut'` mode. Rules: catalog.md, "Wall-attached
  buildings".

## Renders

- `vision_iso.png`: main view from the front left, labelled, with the staked
  push on the left. (The short tower house is hidden behind the enchanting
  tower from here; it is labelled in the rear view.)
- `vision_rear.png`: from the back right: back curtain 6 lower stepping in
  the corner towers, the right curtain with the stable roof and its closed
  loft wall, the short tower house in the back curtain, the enchanting
  tower.
- `vision_styles.png`: style sheet: the buildings of the first ward (tall
  and short tower house, gatehouse, workshop U, enchanting tower J; the
  great hall and chapel tiles are replaced) plus the two
  wall pieces (curtain segment with its railing, 8 x 8 corner tower with
  curtain stubs), each with its accent places.
- `vision_gatehouse.png`: the gatehouse in the curtain.
- `vision_towers.png`: the front-left corner tower (8 x 8) from outside and
  from the ward (1-wide ground door in the inner corner, walk doors, the
  inner railing, the proud row 4), and the back-left corner tower where the
  curtain steps 6 (the low lane's bank cut away so its door shows).
- `vision_wallhouse.png`: the short tower house in the back curtain, from the
  ward (walk doors, ground door, low court, steps, chimney; the enchanting
  tower's pad is cut away in the first view), from the east (the other walk door, the walk
  and railing on to the BR tower, the lean-to; the stable is cut away in
  this panel) and from outside.
- `vision_stable.png`: the stable from the ward; from the walk side (field
  parapet cut away: the closed loft wall, its 2 doors, the railing back on);
  cut at the walk (the loft, the wall's bottom row and door sills); cut at
  the stalls; and a section through a stall and a wagon door (curtain 4
  thick, railing, loft wall up to the roof, walk 15 = loft floor, roof top
  18).
- `vision_enchant.png`: the enchanting tower in place (back lane, door,
  gaps to the tall house, the steps in the alley) and its cutaway (option
  J's four levels and the enchanting room).
- `vision_front.png`: the front-left building (workshop) from the route
  side and a section through its door and the golem vault.

## Ward and cell map

One ward of 3 x 3 cells (i 1..3, j 1..3): x 24..71, z 24..71, so 48 x 48 to
the curtain's outer faces; the corner towers reach x 21..74, z 21..74; the
curtain's inner faces are x 27 / 68 and z 27 / 68. Front (downhill, -z) at
the bottom:

```
      new BL - - - - BL corner (dark, 3 st.) -- low lane (3) -- SHORT TOWER HOUSE (back curtain g 3) -- BR corner (light, 3 st.)
      :              |                         steps   |        lean-to               S |
j=2   :  staked:     | ENCHANTING TOWER        tall tower house                    T | right g 9
      :  left side   | -- back lane (13) --    cross lane (13) ---  stable yd    A |
j=1   :  pushed 32   | WORKSHOP (FRONT_LEFT)  main route  garden + well          B |
      :              |  gate court (9) -------------------------->              L |
      new FL - - - - FL corner (light) -- front g 9 -- GATEHOUSE (2,1) -- FR corner (dark)
j=0                       crop farm          approach ramp
```
(STABL = the stable against the right curtain, z 31..64.)

## Wall ring

- **Curtain** (`kit.curtain`, light: diorite coping only): one segment per
  wall-cell side, in the outer edge rows (local 0..3), 4 thick, solid to the
  walk at g+6; row 0 parapet with merlons on even blocks and accent coping,
  rows 1..2 the 2-wide walk, row 3 the plain stone-brick railing. Own plinth
  with batter on the slopes, cut where the ground is higher.
- **Corner towers** (`kit.corner_tower`) 8 x 8 at all four corners, local
  -3..4, accents on the base batter and the merlon caps, alternating
  colourway (FL light, FR dark, BR light, BL dark). Front two: 2 storeys from
  g 9 (deck 21). Back two: 3 storeys from the back curtain's g 3 (deck 21),
  so the back walk (9) and the side walks (15) both meet them.
- Every tower has 2 x 3 walk doors at each walk level (on walk rows 1..2,
  beside the railing's end), a ladder inside (the only way up) and a 1-wide
  ground door in its inner corner block at its lower g, facing along that
  curtain's lane, with the 3 blocks in front (and the lane rows 4..5) cut
  down to the door's level.
- **Gatehouse** (`kit.gatehouse`, light) replaces the front-middle segment:
  passage local 6..8 (x 46..48), body front 1 outside the field face (z 23),
  flanking towers 3 outside it (z 21), body back to z 29, 2 past the inner
  face (it fills the lane there). The walk enters its upper floor (g+6)
  through both side walls.

## Buildings inside

| Building | Footprint (x, z) | g | Colourway | Foundation |
|---|---|---|---|---|
| Workshop over material vault, U (ore), `FRONT_LEFT` (door on the main route) | 30..43, 34..47 (plot 30..45, 33..48, vault under it) | 13 | dark | plot pad |
| Enchanting tower, option J (door onto the back lane) | 31..43, 52..65 | 13 | own accents | plinth (no back apron) |
| Tall tower house (door in the front, onto the cross lane) | 48..55, 48..57 | 13 | light | plinth |
| Short tower house, **wall-attached** (into the back curtain; first floor = back walk 9) | 48..55, 64..71 | 3 | dark | cut |
| Stable, **wall-attached** (abuts the right curtain; loft = right walk 15, closed, 2 doors; roof top 18) | 60..67, 31..64 | 9 | - | cut / plinth |
| Kitchen garden (and well beside it) | 50..55, 34..39 | 13 | - | plinth |

The gate court (9) runs along the front curtain from the gate to the stable
yard; a 3-wide flight (x 46..48) climbs to the **central court** at 13: the
main route (x 44..49, 6 wide) with the workshop's door on it and the
kitchen garden on its right, then the cross lane (z 44..47) to the tall
tower house's door, and the back lane (z 48..51) to the enchanting tower's
door, with the flight down to the low court in the alley (x 44..47)
between the tower and the tall house.

Gaps as built (clear blocks between footprints; `vision.check_gaps` checks
every rule and prints `checks: ALL OK`):

| Pair | Gap | Rule |
|---|---:|---|
| main route (x 44..49) | 6 wide, no building in it | 6+ |
| workshop - enchanting tower, workshop - gatehouse, workshop - tall, enchanting tower - tall, enchanting tower - short, tall - stable, short - stable | 4 | 4+ |
| tall - short / stable - gatehouse / workshop - stable | 6 / 6 / 16 | 4+ |
| workshop - FL tower / enchanting tower - BL tower | 5 / 2 | 2+ from the proud row |
| stable - FR tower, stable - BR tower (end walls) | 2 | 2+ from the proud row |
| workshop, enchanting tower to the curtain's inner face | 2 (zone from local 6) | 2+ |
| tall tower house to the curtain's inner face | 10 | 2+ |
| short tower house and stable to the curtain | attached | wall-attached |
| tower door courts (3 in front of each ground door) | clear | spec |
| walk (rows 1..2 at g+6) all round the ring, tower walk doors | passable | spec |

Each building has its own pad and g; the yard between them is the natural
hill, with stair flights where a path meets a pad edge. Dirt paths run from
the gate to every door. Yard dressing: the covered well by the garden, the
lean-to store against the back curtain (x 57..62, z 66..67, floor 5, roof
top 8 under the walk at 9) with hay and barrels, lantern posts along the
route, barrels and hay in the stable yard, banners on every tower and
building.

## Outside

- **Crop farm** (`farm_kit.crop_farm`): x 28..43, z 1..16, g 4 on a plinth,
  left of the gate road.
- **Growth staked** (spec section 5): the left side pushed out 32.
  Dirt-path strips with posts every 8 mark where the lengthened front and
  back curtains (x -3..20, 4 rows) and the new left curtain (x -8..-5) will
  stand; dashed 8 x 8 outlines with corner posts mark the two new corner
  towers (x -11..-4, z 21..28 and 67..74). Build those first so the ward
  stays closed, then take down only the old left curtain (x 24..27, about
  4 x 6 x 38 blocks plus its railing). The old FL and BL corner towers stay
  as mid-wall towers, 32 and 48 from their neighbours. No inner wall.

## Underground

Not drawn here. Underground sections (spec section 9): one per cell,
1-thick perimeter wall at local 0 and 15, levels at g-6, g-12, openings only
at local 7..8; see `underground.py` (connections thread) and `catalog.md`.

## Totals (whole castle, terrain excluded)

From `vision_materials.md` (v6): 1,292 polished diorite, 737 deepslate
bricks, 10,827 stone bricks (all kinds), 4,540 cobblestone, **22,262
blocks** in all (v5: 774 / 599 / 9,899 / 4,538, 18,778). The **wall ring**
(curtain, 4 corner towers, gatehouse) is 350 diorite, 144 deepslate bricks,
6,312 stone bricks, 2,493 cobblestone, 135 stone trim (the railing now runs
along the stable too), **9,596 blocks** (v5: 9,566). The enchanting tower
is 3,572 blocks (541 diorite, 959 stone bricks, 607 cobblestone, 809 slate
roof, 583 other: glass, amethyst, bookshelves, the fit-out); the workshop
with its vault and plot pad 2,545 (119 diorite, 350 deepslate bricks, 816
stone bricks, 600 slate roof, 469 other: chests, hoppers, furnaces, the
fit-out). The stable is 1,711 blocks (542 stone bricks: +83 for the loft
wall). The great hall and chapel are gone from the bill.

## Open points and compromises

- The hall's replacement is open (USER may still pick): `FRONT_LEFT` in
  `vision.py` ('workshop', 'kitchen', 'lava', 'yard'), and for the workshop
  `WORKSHOP_KEY` ('ore', 'stone', 'portal'). The back-row layout (back lane
  z 48..51, tower z 52..65) is the same for every choice; with 'kitchen',
  'lava' or 'yard' the tower could move 4 forward again.
- The enchanting tower is the tallest thing in the ward (finial 57, 20 above
  the tall tower house's crown) and hides the short tower house from the
  main view.
- The workshop's vault runs under the route's left strip (x 44..45);
  nothing else is dug there.
- The tall tower house stays off the main route (v5 re-fit); if Derek wants
  it on the route, the route between the front-left building and the tall
  house would be 5 (spec 6), or the stable would lose its 4-gap.
- The stable's roof is the one place where a roof rises above the walk
  (walk + 3, USER-approved exception). Its loft is closed (v6); the railing
  is out only at its 2 doors (1 wide each; 2 x 3 walk doors would take the
  whole 3-row wall height).
- The stable yard is 3 wide (x 57..59) between the garden's and the tall
  house's pads and the stable's ward wall: enough for a horse at the wagon
  doors, no paddock inside the ward.
- The low lane along the back curtain is cut 2..3 into the slope (natural
  5..6 down to 3); the 2-wide flight from it climbs 10 to the back lane.
- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `kit.py` and `vision.py`, then update `catalog.md`.
- With one g per side, the left curtain's field face on the crown stands
  only about 3 above the outside ground (its walk is at 15, the hill there
  is 12..13). Raising it would need a step, and steps need a tower.
- Tower interiors are shells with 2-thick floors and a ladder (`outer_wall.py`
  draws spiral stairs instead). The wall-attached tower house's interior has
  no stair yet (interiors thread).
- Other scenes that build on `kit.py` walls (`rooms_stable_wall.py`,
  `interiors_modules.py`) pick up the 4-thick wall and 8 x 8 towers when
  they are next rendered; they were not re-rendered here.
- `kit.interval_tower` (5 x 7) stays in the kit for sides longer than 48; it
  is not used in this ring.
