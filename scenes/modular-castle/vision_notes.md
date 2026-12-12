# Modular castle: the vision (v4, one walled ward)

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

## Wall-attached short tower house (Derek: "The short tower house connected to the outer wall")

- **Where:** built into the **back curtain** at x 34..41, z 64..71 (cells
  (1, 3) and (2, 3), local u 10..17). Back, not left: the left side is staked
  to be pushed out, and its curtain comes down then. The front has no room
  between the FL corner tower's door court and the gatehouse, and the right
  side is taken by the hall and the chapel. Seen in the main view behind the
  left curtain, in the rear view from outside, and close up in
  `vision_wallhouse.png`.
- **How it joins:** mode `'into'`: its back wall IS the curtain's field face
  (z 71), so the curtain is continuous and the parapet stops at its side
  walls like at any wall tower. g = the back curtain's g 3, so its **first
  floor (9) is the back walk**: the walk runs through it by a 2 x 3 walk door
  in each side wall (x 34 and x 41, z 69..70, y 9..11). Crown, turrets and
  roof stand clear above the parapet; the back-left turret corbels out over
  the field face.
- **Ground door** at g 3 in the -x side wall (z 65..66), into a **low court**
  at 3 (x 28..33, z 64..68) shared with the BL corner tower's door, with a
  3-wide flight (x 29..31) up into the ward. The ward face (z 64) has the
  banners and windows from the first floor up; the bank against its lower
  storey is the cut pad's retaining side. Chimney stays on the +x side wall.
- **Generic:** `kit.wall_attached(...)` / `kit.wall_tower_house(...)`; any
  building drawn in canonical orientation (back wall at z = D-1) can be
  attached in `'into'` or `'abut'` mode. The stable can use it (`'abut'`,
  `walk_door=False` if its roof stays under the walk). Rules: catalog.md,
  "Wall-attached buildings".
- Its old plot at the front left (x 30..37, z 34..41) is now a **kitchen
  garden** (`kit.garden`, pad at 12); the lean-to moved right to x 45..51.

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
  chimney, lean-to) and from outside (back wall = field face, parapet).

## Ward and cell map

One ward of 3 x 3 cells (i 1..3, j 1..3): x 24..71, z 24..71, so 48 x 48 to
the curtain's outer faces; the corner towers reach x 21..74, z 21..74. The
site ground is extended left to x -14 (cosmetic) so the staked push fits.
Front (downhill, -z) at the bottom:

```
      new BL - - - - - BL corner (dark, 3 st.) -- SHORT TOWER HOUSE in back curtain g 3 -- BR corner (light, 3 st.)
      :                |  low court                  lean-to (back wall)                  |
j=2   :  staked:       left curtain g 9   tall tower house (crown)   chapel               | right g 9
      :  left side     |   well                                                           |
j=1   :  pushed 32     |   kitchen garden   main route   great hall                       |
      new FL - - - - - FL corner (light) -- front g 9 -- GATEHOUSE (2,1) -- FR corner (dark)
j=0                         crop farm          approach ramp
```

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
| Tall tower house | 40..47, 48..57, on the crown, door facing the gate | 15 | light | plinth (back slope, buttresses) |
| Short tower house, **wall-attached** (into the back curtain; first floor = back walk 9) | 34..41, 64..71 | 3 | dark | cut |
| Kitchen garden (old short tower house plot) | 30..37, 34..41 | 12 | - | plinth |
| Great hall (door on the west gable, facing the route) | 53..65, 35..42 (buttresses 34, 43) | 13 | dark | split pad |
| Chapel | 52..65, 48..61 | 13 | light | plinth |

The tall tower house, hall and chapel are unchanged from v3; the short tower
house moved into the back curtain.

Gaps as built (clear blocks between footprints, `vision.check_gaps`):

| Pair | Gap | Rule |
|---|---:|---|
| tall - gatehouse, chapel - gatehouse | 18 | 6+ on the route |
| short - hall / short - chapel | 20 / 10 | 4+ |
| tall - short | 6 | 4+ |
| tall - hall | 5 | 4+ |
| tall - chapel, hall - chapel, hall - gatehouse | 4 | 4+ |
| short - BL tower, hall - FR tower, chapel - BR tower (nearest) | 6 | 3+ from the proud row |
| every free-standing building to the curtain's inner face | 3 (tall 11) | 3+ |
| short tower house to the curtain | attached | exception (wall-attached) |

Each building has its own pad and g; the yard between them is the natural
hill, with stair flights where a path meets a pad edge. Dirt paths run from
the gate to every door. Yard dressing: a covered well by the garden, a
lean-to store against the back curtain (x 45..51, z 65..67, floor 5, roof
top 8 under the walk at 9, 3 clear of the tower house, clear of both back
tower door lanes) with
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

From `vision_materials.md`: 765 polished diorite, 584 deepslate bricks,
8,275 stone bricks (all kinds), 4,439 cobblestone, 16,005 blocks in all. The
wall ring alone (curtain, 4 corner towers, gatehouse) is 341 diorite, 129
deepslate bricks, 5,227 stone bricks, 2,247 cobblestone, 8,112 blocks (the
short tower house replaces 8 columns of the back curtain). v3
(with 4 interval towers and the rail) was 839 / 666 / 9,443 / 4,791, 17,946
blocks; its wall ring 10,014.

## Open points and compromises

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
