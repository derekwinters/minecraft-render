# Modular castle: the vision (v5: one walled ward, wall-attached stable)

Derek (USER): "I want a outer wall with towers then the interior buildings
can just have space between them"; few or no inner walls; don't keep
tearing down wall towers.

So the castle is **one ward**: a closed curtain with corner towers round the
outside, and free-standing buildings inside with space between them.
Connection rules: the connections thread's spec
(`modular-castle/connections/connections_and_foundations.md`, v4),
summarised in `catalog.md` ("Layout: one walled ward (v4)"). Scene:
`vision.py`; kit: `kit.py` (canonical wall builders); block counts:
`vision_materials.md`. Every size is a proposal (ESTIMATE) except the
16 x 16 cell (USER), the 2-block floors (USER), the growth rule (USER: push a
side out, keep every tower) and the 6-row storey standard agreed with the
interiors thread.

## What changed from v3

- Curtain: **no inner rail** (row 0 parapet, rows 1..2 the walk at g+6).
- Corner towers 7 x 7 at **local -3..3** (was -4..2): 3 out on both faces,
  1 row proud of the curtain's inner face. Ground door **1 wide in the inner
  corner block**; the lobby cut in the curtain is gone.
- **No interval towers**: towers may be 48 apart, so the 3 x 3 ring has
  corner towers only (the four v3 interval towers are removed).
- The curtain over the crown no longer steps: every side has **one g**
  (front 9, left 9, right 9, back 3). The left side is cut into the crown
  (ground up to 14 under the wall) and retains the yard up to its walk (15).
  The only steps are the back's 6-down, inside the BL and BR corner towers.
- Growth: the next step is staked as the **left side pushed out 32**, not
  a separate ward joined by an inner wall.
- The lean-to moved from the left curtain (the side to be pushed out) to the
  back curtain.

## v5: the wall-attached stable (option A, chosen by Derek)

Derek: "The short tower house connected to the outer wall. That could be a
cool idea for how the stable works as well." The function-rooms thread drew
two options; Derek chose **A**, a 7-stall lean-to range against the curtain
with its hay loft at the walk (`rooms.stable_wall_a`, merged from that
thread's branch; its notes: function-rooms `ROOMS.md`, "Wall-attached
stable"). All stable sizes are ESTIMATE.

- **Where: the right curtain**, cell (3, 1), local u 7..40: x 61..68,
  z 31..64, g 9 (the right curtain's g). Not the left (staked to be pushed
  out: its curtain comes down), not the front (the gatehouse is in the middle
  of it), not the back (the short tower house is there, and the back curtain's
  g 3 would sink the stalls 5 below the ward). u 7 keeps 3 clear of both
  corner towers, so the FR door lane (x 65..67, z 27..29) and the BR door
  lane (x 65..67, z 66..68) stay clear.
- **How it joins:** `kit.wall_attached(..., mode='abut', walk_door=False)`
  with `vision.stable_canonical`, which draws `rooms.stable_wall_a` in the
  kit's canonical frame. The curtain stays whole and is the back wall of
  every stall. The placement derives from `kit.WALL_THICK` (`'abut'` starts
  at d = WALL_THICK), so if the foundations thread changes the curtain
  thickness, the stable moves with it.
- **Loft = walk:** the 2-block slab at g+4..5 puts the loft floor at 15, flush
  with the right walk (x 69..70) and open to it along the whole 34: you step
  straight off the walk onto the hay. The walk itself is unchanged: 2 wide,
  field parapet with merlons, 3 clear rows, continuous from the FR to the BR
  tower (`vision.check_stable`: clear end to end).
- **Roof (the exception):** mono-pitch slate, 1 in 2, **top at 18 = walk + 3**
  over the loft's walk edge (on 3 stripped-spruce posts at z 39, 47, 55),
  falling to the ward wall (eave at 14 over x 60). The catalog's lean-to rule
  keeps roofs under the walk; this one is the USER-approved exception
  (catalog, "Exception: wall stable roof rises to walk+3"). How it meets the
  wall: the roof's high edge stands beside the walk, never over it, so the
  parapet is untouched and the walk keeps open sky; from outside the slate
  shows 1 to 2 rows above the merlons. Its stone gable ends stop 3 short of
  each corner tower, so the roof never meets a tower and the towers' walk
  doors are not touched.
- **Ground:** the stalls are level at 9 on the stable's own foundation (cut
  into the crown in the middle, plinth at the back end where the hill falls
  to 4). A **stable yard** (x 58..60, z 30..54) is cut to 9 in front of the
  ward wall and joins the **gate court**, which now runs right along the front
  curtain (x 43..60): horses come in at the gate and walk to the wagon doors
  (z 38..40 and 50..52) without climbing. The yard also links to the FR
  tower's door lane (x 61..67, z 27..30). No paddock inside the ward (no
  room); hay and a barrel stand in the yard.
- **Inside:** 7 stalls 3 x 3 against the curtain (gate, hay bale, water
  trough, lantern), 3-wide aisle, tack room at the back end (z 60..63) with
  the ladder up, groom's room in the loft at the front end (z 32..35).
- **What moved to make room:** the great hall, the tall tower house and the
  chapel came in off the right side round one axis from the gate (see
  "Buildings inside"); the short tower house moved 3 left along the back
  curtain; the kitchen garden and the well moved behind the hall. Close-up:
  `vision_stable.png`.

## Wall-attached short tower house (Derek: "The short tower house connected to the outer wall")

- **Where:** built into the **back curtain** at x 31..38, z 64..71 (cell
  (1, 3), local u 7..14; v4 had u 10..17, moved 3 left in v5 to keep 4 clear
  of the chapel). Back, not left: the left side is staked
  to be pushed out, and its curtain comes down then. The front has no room
  between the FL corner tower's door court and the gatehouse, and the right
  side is taken by the stable. Seen in the main view behind the
  left curtain, in the rear view from outside, and close up in
  `vision_wallhouse.png`.
- **How it joins:** mode `'into'`: its back wall IS the curtain's field face
  (z 71), so the curtain is continuous and the parapet stops at its side
  walls like at any wall tower. g = the back curtain's g 3, so its **first
  floor (9) is the back walk**: the walk runs through it by a 2 x 3 walk door
  in each side wall (x 31 and x 38, z 69..70, y 9..11). Crown, turrets and
  roof stand clear above the parapet; the back-left turret corbels out over
  the field face.
- **Ground door** at g 3 in the -x side wall (z 65..66), into a **low court**
  at 3 (x 28..30, z 63..67) shared with the BL corner tower's door, with a
  3-wide flight (x 28..30, from z 62) up into the ward. The ward face (z 64) has the
  banners and windows from the first floor up; the bank against its lower
  storey is the cut pad's retaining side. Chimney stays on the +x side wall.
- **Generic:** `kit.wall_attached(...)` / `kit.wall_tower_house(...)`; any
  building drawn in canonical orientation (back wall at z = D-1) can be
  attached in `'into'` or `'abut'` mode; the stable uses `'abut'` with
  `walk_door=False`. Rules: catalog.md, "Wall-attached buildings".

## Renders

- `vision_iso.png`: main view from the front left (looking down a little
  more than isometric, into the ward), labelled, with the staked push on the
  left.
- `vision_rear.png`: from the back right: back curtain 6 lower stepping in
  the corner towers, the right curtain at one g with no interval tower, the
  lane inside the curtain.
- `vision_styles.png`: style sheet: the five building styles plus the two
  wall pieces used here (curtain segment, corner tower with curtain stubs),
  each with its accent places.
- `vision_gatehouse.png`: the gatehouse in the curtain.
- `vision_towers.png`: the front-left corner tower from outside and from the
  ward (1-wide ground door in the inner corner, walk doors, no rail, the
  proud row), and the back-left corner tower where the curtain steps 6.
- `vision_wallhouse.png`: the short tower house built into the back curtain,
  from the ward (both sides: walk doors, ground door, low court, steps,
  chimney, lean-to; the left curtain is cut away in the first view, it hides
  the low court) and from outside (back wall = field face, parapet).
- `vision_stable.png`: the stable against the right curtain: from the ward
  (roof exception, wagon doors, stable yard, gable ends short of the towers),
  cut at the walk (loft open to the walk, hay, posts, groom's room), cut at
  the stalls (7 stalls, aisle, tack room, curtain as back wall), and a
  section through a stall and a wagon door (walk 15 = loft floor, roof top
  18 = walk + 3, parapet).
- `vision_rear.png` also shows the stable roof over the right curtain.

## Ward and cell map

One ward of 3 x 3 cells (i 1..3, j 1..3): x 24..71, z 24..71, so 48 x 48 to
the curtain's outer faces; the corner towers reach x 21..74, z 21..74. The
site ground is extended left to x -14 (cosmetic) so the staked push fits.
Front (downhill, -z) at the bottom:

```
      new BL - - - - - BL corner (dark, 3 st.) -- SHORT TOWER HOUSE in back curtain g 3 -- BR corner (light, 3 st.)
      :                | low court                   lean-to (back wall)          S |
j=2   :  staked:       | kitchen garden          chapel                 stable yd T | right g 9
      :  left side     | well -- cross lane (central court 13) ------------    A |
j=1   :  pushed 32     | great hall      main route     tall tower house       B |
      :                |  gate court (9) ---------------------------->         L |
      new FL - - - - - FL corner (light) -- front g 9 -- GATEHOUSE (2,1) -- FR corner (dark)
j=0                         crop farm          approach ramp
```
(STABL = the stable against the right curtain, z 31..64.)

## Wall ring

- **Curtain** (`kit.curtain`, light: diorite coping only): one segment per
  wall-cell side, in the outer edge rows (local 0..2), 3 thick, solid to the
  walk at g+6, 2-wide walk with no inner rail, field parapet with merlons on
  even blocks and accent coping. Own plinth with batter on the slopes, cut
  where the ground is higher.
- **Corner towers** (`kit.corner_tower`) 7 x 7 at all four corners, local
  -3..3, accents on the base batter and the merlon caps, alternating
  colourway (FL light, FR dark, BR light, BL dark). Front two: 2 storeys from
  g 9 (deck 21). Back two: 3 storeys from the back curtain's g 3 (deck 21),
  so the back walk (9) and the side walks (15) both meet them.
- Every tower has 2 x 3 walk doors at each walk level, a ladder inside (the
  only way up to the walk) and a 1-wide ground door in its inner corner
  block at its lower g, facing along that curtain's lane, with 3 clear rows
  in front cut down to the door's level.
- **Gatehouse** (`kit.gatehouse`, light) replaces the front-middle segment:
  passage local 6..8 (x 46..48), body front 1 outside the field face (z 23),
  flanking towers 3 outside it (z 21), body back into the ward to z 29. The
  walk enters its upper floor (g+6) through both side walls. A short gate
  court (cut to g 9) and a stair climb into the rising yard; the approach
  ramp runs downhill to the foot of the hill.

## Buildings inside

| Building | Footprint (x, z) | g | Colourway | Foundation |
|---|---|---|---|---|
| Great hall (door on the east gable, onto the main route) | 30..42, 35..42 (buttresses 34, 43) | 13 | dark | split pad |
| Tall tower house (door in the -x wall, onto the main route) | 49..56, 34..43 | 13 | light | plinth |
| Chapel (door onto the cross lane) | 43..56, 48..61 | 13 | light | plinth (back slope) |
| Short tower house, **wall-attached** (into the back curtain; first floor = back walk 9) | 31..38, 64..71 | 3 | dark | cut |
| Stable, **wall-attached** (abuts the right curtain; loft = right walk 15; roof top 18) | 61..68, 31..64 | 9 | - | cut / plinth |
| Kitchen garden | 30..37, 50..57 | 13 | - | plinth |

v5 layout: one axis from the gate. The gate court (9) runs along the front
curtain from the gate to the stable yard; a 3-wide flight (x 46..48, z 33..36)
climbs to the **central court** at 13: the main route between the hall (left)
and the tall tower house (right), both doors facing it, gap 6; then a cross
lane (z 44..47) with the chapel's door at its head, the well at its west end,
the kitchen garden behind the hall, and a path down to the low court. The
crown (natural 15) is cut to 13 there. In v4 the hall and the chapel stood on
the right side and the tall tower house on the crown at 15.

Gaps as built (clear blocks between footprints, `vision.check_gaps`):

| Pair | Gap | Rule |
|---|---:|---|
| hall - tall (the main route between them) | 6 | 6+ on the route |
| tall - chapel, hall - chapel, tall - gatehouse, hall - gatehouse | 4 | 4+ |
| tall - stable, chapel - stable, short - chapel | 4 | 4+ |
| stable - gatehouse / short - hall | 7 / 20 | 4+ |
| hall - FL tower (nearest free-standing) | 6 | 3+ from the proud row |
| short - BL tower, stable - FR tower, stable - BR tower (wall-attached, end walls) | 3 | 3+ from the proud row |
| every free-standing building to the curtain's inner face | 3 (hall), 7 (tall, chapel) | 3+ |
| short tower house and stable to the curtain | attached | exception (wall-attached) |

Each building has its own pad and g; the yard between them is the natural
hill, with stair flights where a path meets a pad edge. Dirt paths run from
the gate to every door. Yard dressing: a covered well at the west end of
the cross lane, a lean-to store against the back curtain (x 45..51, z 66..67,
floor 5, roof top 8 under the walk at 9, 4 clear of the chapel, clear of both
back tower door lanes) with
hay and barrels, lantern posts along the main route, barrels and hay in the
yard, banners on every tower and building.

## Outside

- **Crop farm** (`farm_kit.crop_farm`): x 28..43, z 1..16, g 4 on a plinth,
  left of the gate road, 3 clear of the gatehouse towers.
- **Growth staked** (spec v4 section 5): the left side pushed out 32.
  Dirt-path strips with posts every 8 mark where the lengthened front and
  back curtains (x -8..20) and the new left curtain (x -8..-6) will stand;
  dashed 7 x 7 outlines with corner posts mark the two new corner towers
  (x -11..-5, z 21..27 and 68..74). Build those first so the ward stays
  closed, then take down only the old left curtain (x 24..26, about
  3 x 6 x 40 blocks). The old FL and BL corner towers stay as mid-wall
  towers, 32 and 48 from their neighbours. No inner wall.

## Underground

Not drawn here. Underground sections (spec v4 section 9): one per cell,
1-thick perimeter wall at local 0 and 15, levels at g-6, g-12, openings only
at local 7..8; see `underground.py` (connections thread) and `catalog.md`.

## Totals (whole castle, terrain excluded)

From `vision_materials.md`: 762 polished diorite, 584 deepslate bricks,
8,758 stone bricks (all kinds), 4,367 cobblestone, **17,344 blocks** in all
(v4: 765 / 584 / 8,275 / 4,439, 16,005). The stable alone is 1,659 blocks
(459 stone bricks, 224 cobblestone, 166 slate roof, 101 dressing such as
hay, fences and lanterns, 687 other: spruce and oak planks, smooth stone,
fence gates, cauldrons, the fit-out). The wall ring (curtain, 4 corner
towers, gatehouse) is 338 diorite, 129 deepslate bricks, 5,222 stone bricks,
2,247 cobblestone, 8,104 blocks (v4 8,112: the short tower house moved
3 left).

## Open points and compromises

- The stable's roof is the one place where a roof rises above the walk
  (walk + 3, USER-approved exception). Curtain thickness is still an open
  decision with the foundations thread; the stable placement derives from
  `kit.WALL_THICK`, the rest of the stable from `rooms.py`.
- The stable yard is 3 wide (x 58..60) between the tall tower house's and
  the chapel's pads (retained, 4 high at the crown) and the stable's ward
  wall: enough for a horse at the wagon doors, no paddock inside the ward.
- The central court is cut 2 into the crown (15 -> 13); the hall, tall
  tower house and chapel all stand at 13.

- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `kit.py` and `vision.py`, then update `catalog.md`.
- With one g per side, the left curtain's field face on the crown stands
  only about 3 above the outside ground (its walk is at 15, the hill there
  is 12..13). Raising it would need a step, and steps need a tower.
- The corner towers' walk doors cut the tower's wall where the curtain meets
  it (u 3); the ground door passage runs through the proud row beside the
  inner corner. Tower interiors are shells with 2-thick floors and a ladder
  (`outer_wall.py` draws spiral stairs instead).
- The wall-attached tower house's interior has no stair yet (the kit's tower
  houses are shells): the ground floor and the walk storey need one inside
  (interiors thread). Its ground floor at 3 is half below the ward on the
  ward side, lit by the side-wall slits.
- `kit.interval_tower` stays in the kit for sides longer than 48; it is not
  used in this ring.
