# Modular castle: the vision (v3, one walled ward)

Derek's change (USER): "When it comes to walls I'm not sure I want walls
connecting buildings on plots. I want a outer wall with towers then the
interior buildings can just have space between them."

So the castle is now **one ward**: a closed curtain with towers round the
outside, and free-standing buildings inside with space between them. The
yard walls that joined buildings and the wall bay used between buildings
are gone. Connection rules: the connections thread's spec
(`modular-castle/connections/connections_and_foundations.md`, v3), summarised
in `catalog.md` ("Layout: one walled ward"). Scene: `vision.py`; kit:
`kit.py`; block counts: `vision_materials.md`. Every size is a proposal
(ESTIMATE) except the 16 x 16 cell (USER), the 2-block floors (USER) and the
6-row storey standard agreed with the interiors thread.

## Renders

- `vision_iso.png`: main view from the front left (looking down a little
  more than isometric, into the ward), labelled.
- `vision_rear.png`: from the back right: back curtain, its step, the back
  and right interval towers, the lean-to and the lane inside the curtain.
- `vision_styles.png`: style sheet: the five building styles plus the three
  wall pieces (curtain segment, corner tower with curtain stubs, interval
  tower), each with its accent places.
- `vision_gatehouse.png`: the gatehouse in the curtain.
- `vision_towers.png`: the front-left corner tower and the left interval
  tower from outside (top) and from inside the ward (bottom: walk doors,
  ground doors, the corner tower's lobby, the yard rail).

## Ward and cell map

One ward of 3 x 3 cells (i 1..3, j 1..3): x 24..71, z 24..71, so 48 x 48 to
the curtain's outer faces; the towers reach x 20..75, z 20..75 on the
80 x 80 site. It sits on the hill's crown (crest about z 46, top 15). Front
(downhill, -z) at the bottom:

```
j=3   BL corner (dark, 3 st.) -- back curtain g 3 -- [int x56] -- BR corner (light, 3 st.)
      |  lean-to (left wall)                                                   |
j=2 [int z56]  yard / well      tall tower house (crown)   chapel             |
      |  left curtain g 15                                                     |
j=1 [int z40]  short tower house   main route   great hall          [int z40] right g 9
      |                                                                        |
      FL corner (light) -- front g 9 -- GATEHOUSE (2,1) -- front g 9 -- FR corner (dark)
j=0   next ward staked (0,1)    crop farm      approach ramp
```

## Wall ring

- **Curtain** (`kit.curtain`, light: diorite coping only): one segment per
  wall-cell side, in the outer edge rows (local 0..2), 3 thick, solid to the
  walk at g+6, 2-wide walk, field parapet with merlons on even blocks and
  accent coping, yard rail (stone-brick wall) on a corbel course at local 3.
  Segment levels: front 9, right 9, left 9 / 15 / 9 (the middle cell is on
  the crown), back 3 (the back edge is 6 lower). Each step is 6 and happens
  inside a tower.
- **Corner towers** (`kit.corner_tower`) 7 x 7 at all four corners, local
  -4..2 on both axes, accents on the base batter and the merlon caps; they
  alternate colourway round the ring (FL light, FR dark, BR light, BL dark).
  The front two are 2 storeys (deck at g+12 = 21). The back two stand from
  the back curtain's g 3 and rise 3 storeys (deck at 21 too), so the back walk
  (9) and the side walks (15) both meet them.
- **Interval towers** (`kit.interval_tower`, dark) 5 x 6 on seams. The 32
  spacing rule needs one on the right (seam z 40) and one on the back (seam
  x 56); the front has the gatehouse. The left side gets two (seams z 40 and
  z 56) because the curtain steps 6 at both, and the step must be inside a
  tower; those two are 3 storeys. Accents: door surrounds (A) and a string
  course at the deck (B), different from the corner towers.
- Every tower has walk doors (2 x 3) at each walk level, a ladder inside
  (the only way up to the walk) and a ground door on the ward side. A corner
  tower has no face on the ward, so its ground door is reached through a
  2-wide lobby cut in the inner rows of the curtain beside it. The spec's 3
  clear rows in front of every ground door are cut down to the tower's g.
- **Gatehouse** (`kit.gatehouse`, light) replaces the front-middle segment:
  passage local 6..8 (x 46..48), body front 1 outside the field face (z 23),
  flanking towers 3 outside it (z 21), body back into the ward to z 29. The
  walk enters its upper floor (g+6) through both side walls. A short gate
  court behind it (cut to g 9) and a stair climb into the rising yard; the
  approach ramp runs downhill from the towers to the foot of the hill.

## Buildings inside (free-standing)

| Building | Footprint (x, z) | g | Colourway | Foundation |
|---|---|---|---|---|
| Tall tower house | 40..47, 48..57, on the crown, door facing the gate | 15 | light | plinth (back slope, buttresses) |
| Short tower house | 30..37, 34..41 | 13 | dark | split pad |
| Great hall (door on the west gable, facing the route) | 53..65, 35..42 (buttresses 34, 43) | 13 | dark | split pad |
| Chapel | 52..65, 48..61 | 13 | light | plinth |

Gaps as built (clear blocks between footprints, `vision.check_gaps`):

| Pair | Gap | Rule |
|---|---:|---|
| short - hall (the main route from the gate runs between them) | 15 | 6+ on the route |
| tall - gatehouse, chapel - gatehouse | 18 | 6+ on the route |
| tall - short | 6 | 4+ |
| tall - hall | 5 | 4+ |
| tall - chapel, hall - chapel, short - gatehouse, hall - gatehouse | 4 | 4+ |
| every building to the curtain's inner face | 3 (tall 11) | 3+ |

Each building has its own pad and g; the yard between them is the natural
hill, with stair flights where a path meets a pad edge. Dirt paths run from
the gate to every door. Yard dressing: a covered well between the two tower
houses, a lean-to store against the left curtain (cell (1, 3); roof under
the walk rail, clear of both tower door courts) with hay and barrels,
lantern posts along the main route, barrels and hay in the yard, banners on
every tower and building.

## Outside

- **Crop farm** (`farm_kit.crop_farm`, from the farm thread, merged into
  this branch): x 28..43, z 1..16, g 4 on a plinth, left of the gate road,
  3 clear of the gatehouse towers.
- **Next ward staked** on cell (0, 1) (dashed outline and fence posts): its
  curtain would join the old ring at the front-left corner tower and the
  left interval tower (seam z 40); the old left segment (1, 1) then becomes
  an inner wall with a 3-wide inner gate at local 6..8.

## Totals (whole castle, terrain excluded)

From `vision_materials.md`: 839 polished diorite, 666 deepslate bricks,
9,443 stone bricks (all kinds), 4,791 cobblestone, 17,946 blocks in all. The
wall ring alone (curtain, 8 towers, gatehouse) is 411 diorite, 211 deepslate
bricks, 6,193 stone bricks, 2,679 cobblestone, 10,014 blocks. The previous
six-module layout was 516 / 513 / 4,518 / 2,597, 9,928 blocks.

## Open points and compromises

- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `kit.py` and `vision.py`, then update `catalog.md`.
- The spec asks for a 3-thick curtain with a 2-wide walk and a yard rail at
  g+6; with a parapet on the field row there is no room for the rail inside 3,
  so the rail stands on a corbel course one block into the yard (local 3).
- Corner towers have no face on the ward, so their ground doors go through a
  lobby in the curtain beside them; their walk doors cut the tower's inner
  corner column (the walk rows are local 1..2 and the tower's inner wall is
  local 2).
- The left side has 2 interval towers where the 32-spacing rule asks for
  none, because the curtain steps up 6 over the crown and back down.
- Interiors of the wall towers are shells with 2-thick floors and a ladder.
- The ward fills most of the hill; the steep back and left flanks are where
  the spec suggests terraced farms and pens, and the staked next ward.
