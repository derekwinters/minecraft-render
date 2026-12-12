# Modular castle: the vision (v7, PROPOSED: the wall outside the plots)

Derek (USER): "I want a outer wall with towers then the interior buildings
can just have space between them"; the design is modular 16 x 16 plots.
v7 questions (USER): "What 9 plots are we using in the ward?" and "Show me
the ward without the wall, and each plot separately on one view with
spacing between them. Basically an exploded plot view."

**Status: PROPOSED, pending Derek's pick.** `vision.WALL_OUTSIDE = True`
(this layout) is the vision default; `False` brings back the v5 ring inside
the edge cells (below, "The switch"). Scene: `vision.py`; kit: `kit.py`;
block counts: `vision_materials.md`. Every size is a proposal (ESTIMATE)
except the 16 x 16 plot (USER), the 3 x 3 first ward (USER), the 2-block
floors (USER), the 4-thick curtain with its inner railing (USER, v5), the
growth rule (USER), the stable's closed loft (USER, v6) and the 16 x 32
stable module (USER, v7 brief).

## Why (what was wrong with v5 / v6)

Under wall rules v5 the 4-thick curtain sat inside the edge cells' outer
rows, so it took 4 rows (6 with the 2 lane) from 8 of the 9 plots, and the
buildings were placed by free gaps, not by plot: the stable ran over two
plot seams, the enchanting tower and the routes straddled seams. Nothing
lined up with Derek's 16 x 16 modules.

## The layout

- **Ward interior = exactly 3 x 3 whole plots**, 48 x 48, x/z 24..71
  (castle_site cells (1..3, 1..3)).
- **The curtain runs in a 4-wide band OUTSIDE the plot grid** (same v5
  profile: row 0 parapet with merlons and diorite coping, rows 1..2 the
  2-wide walk at g+6, row 3 the stone-brick inner railing). Ring 56 x 56,
  x/z 20..75. Band: front z 20..23, back z 72..75, left x 20..23, right
  x 72..75.
- **Corner towers 8 x 8 on the band corners, local -4..3**: they project 4
  past both field faces and stand flush with the band's inner face, so no
  plot loses a block (x/z 16..23 and 72..79). Their inner corner touches
  only curtain, so they have **no ground door**: in from the walk (2 x 3
  walk doors), ladder down inside. 2 storeys each (deck 21). 48 clear
  between towers on every side, so no interval towers.
- **One g, 9, all round** (v5 had the back at 3): every plot next to the
  band is at 9, so the walk (15) is 6 above them on every side and nothing
  steps inside the towers. The back band stands on a plinth with batter up
  to 7 high (back ground 1..3).
- **Gatehouse** in the front band over the gate plot's front edge (body
  x 41..53, z 19..25, flanking towers to z 17, passage x 46..48). Its spec'd
  body depth (7) puts its inner 2 rows (z 24..25) on the gate plot; they
  count as part of the gate court.
- **Every building inside its own plot(s)**, walls 1+ from the plot edge
  (so 2+ between buildings in different plots); paths run on the plot
  seams and through the open plots. Wall-attached buildings attach to the
  band's inner face (no margin on that side).

## Plot map (as built)

Front (gate side, downhill) at the bottom; i = left..right, j = front..back.

| | Left (x 24..39) | Middle (x 40..55) | Right (x 56..71) |
|---|---|---|---|
| **Back** (z 56..71) | Enchanting tower, option J (pad 9) | Short tower house, built into the back band (pad 9) | Stable part 2 (pad 9) |
| **Middle** (z 40..55) | Garden and well (pad 9) | Tall tower house, on the crown (pad 13) | Stable part 1 (pad 9) |
| **Front** (z 24..39) | Workshop over vault U, blacksmith (pad 9) | Gate court behind the gatehouse (pad 9) | Horse paddock: fenced, water trough, hay (pad 9) |

| Plot | What, where (world x, z) | Walls to the plot edge (-x / +x / -z / +z) |
|---|---|---|
| Front-left | Workshop over material vault U (`ore`), turned so its door (z 31..32) faces +x onto the gate court; building x 24..37, z 25..38; 2-wide front strip x 38..39; golem vault under the whole plot (down to g-9 = 0) | **0** / 2 / 1 / 1 (see compromises) |
| Front-middle | Gate court: paths from the gate passage, lantern posts, stores, a hitching rail, the 3-wide flight up to the crown (x 46..48, z 36..39) | - |
| Front-right | Horse paddock: oak fence 1 in from the edge (x 57..70, z 25..38) with fence gates to the gate court (z 32..33) and to the stable yard (x 64..65); a 4-long stone-rimmed water trough, hay, 3 horses | 1 all round |
| Middle-left | Fenced kitchen garden (x 26..33, z 42..53) and the covered well (x 35..37, z 46..48) | 2 all round |
| Centre | Tall tower house (light), x 44..51, z 43..52, door -z onto the flight from the gate court; pad 13 on the crown, retaining walls to the 9 plots round it; a second flight (x 46..48, z 56..59) down into the back-middle plot | 4 / 4 / 3 / 3 |
| Back-left | Enchanting tower, option J: octagon x 25..37, z 58..70, lantern posts z 57, door -z onto the plot's front margin (path along z 56) | 1 / 2 / 1 / 1 (spire eaves overhang to 0 on -x and +z, inside the plot) |
| Back-middle | Short tower house (dark), `'into'` the back band: x 44..51, z 68..75 (4 rows in the plot, 4 in the band; back wall = field face); g 9 = the back band's g, so its first floor (15) is the back walk, which runs through it; ground door -z into the plot | 4 / 4 / 12 / band |
| Right-middle + right-back | **Stable, one 16 x 32 module** (`'abut'` the right band): x 64..71, z 41..70, eave x 63; stable yard x 56..63 along its ward wall | 8 / band / 1 / 1 |

`vision.check_plots` (replaces `check_gaps`) checks that every block a
building or a plot's dressing places lies in its own plot(s) (an `'into'`
building also in the band behind it), the wall margins, what the ring puts
into the plot grid, the clear between buildings, the wall-attached
buildings' g against their pad, and the walk all round; it prints
`checks: ALL OK` with these notes: the workshop's 0 margin, the short
tower house's batter and back turret out past the field face, the
enchanting tower's eaves at 0, and the gatehouse's inner rows on the gate
plot. Clear between buildings: workshop - tall 3, tall - enchanting tower 3,
short - enchanting tower 4, tall - stable 9, tall - short 11, the rest 18+.

### The stable as a 16 x 32 module

`rooms.stable_wall_a` refitted (new keyword arguments; defaults unchanged
for the other scenes): **30 long** (34 before) so it keeps 1 clear to the
paddock and to the back band inside its 32. **6 stalls**: 7 stalls need
tack room 4 + partition 1 + 7 x 3 + 6 dividers = 32 inside (34 long); 30
long has 28 inside = 4 + 1 + 6 x 3 + 5. Refit positions (ESTIMATE): roof
posts ix 7, 14, 21; wagon doors ix 10..12 and 18..20; loft doors ix 4 and
22 (z 65 and 47); groom's room ix 24..27; windows and aisle lanterns
spread to match. Unchanged: 8 deep, at the right band's g 9, abutting it
(the curtain is its back wall), the hay loft at the walk (15), **closed on
the walk side** (stone-brick wall, 2 dark oak doors, the railing out only
in front of them), the mono-pitch roof topping out at **walk + 3 = 18**
(the approved exception). `vision.check_stable`: walk clear end to end,
loft flush, roof top walk + 3, railing out only at the 2 doors, loft wall
closed.

## Grading

One pad per plot (`castle_site.plinth`: cut where the hill is higher,
cobble plinth where lower), each with a stone-brick edge row that shows the
plot's border. Every plot at **9** (the gate's level, so horses never
climb from the gate to the paddock, the stable and the back row) except the
**centre plot at 13** on the crown (ground 13..15). The 9 plots face the
centre's bank with a 4-high retaining wall; two 3-wide flights on the
centre column (x 46..48) climb from the gate court to the tall tower house
and down to the back-middle plot. The middle-left plot is cut up to 6 into
the crown.

Paths: gate passage north to the flight; west along z 31..32 to the
workshop door; a 2-wide lane on the left plots' east edge (x 38..39, z
33..69) past the garden to the enchanting tower's path (z 56); east along
z 32..33 to the paddock gate; up the seam x 55..56 and along the stable yard
(x 58..59) to the back row; along z 65..66 across the back row to the short
tower house's door.

## Outside

- Approach ramp from the gate down the slope (x 46..48), lantern posts.
- **Crop farm** (`farm_kit.crop_farm`) x 24..39, z -2..13, g 4, left of the
  gate road.
- **Growth staked**: the left side pushed out **32 (2 plots)**: new left
  band x -12..-9, new corner towers x -16..-9; the new plots x -8..23 stay
  on the 16 grid and take in the old left band (x 20..23) once that curtain
  comes down. The old FL / BL corner towers stand on the front / back band,
  outside every plot, and stay as mid-wall towers.
- Site ground extended to x -20..85, z -6..85.

## The switch (WALL_OUTSIDE)

Everything derives from `vision.WALL_OUTSIDE` / `BAND` (= `kit.WALL_THICK`),
`PLOT_CELL0` and the plot map: the ring box, the kit frames per side
(`side_cell`), the corner towers (`CORNER_INN` / `CORNER_PROJ`, new
`inn` / `proj` / `ground_door` arguments of `kit.corner_box` /
`kit.corner_tower`), the gatehouse cell, the wall-attached positions and the
building positions (all plot-relative). With `False` the ring is the v5 one
(48 outer, curtain in the edge plots' outer rows, towers -3..4 with ground
doors, back g 3); the scene still builds and `check_plots` lists what no
longer fits (the workshop over the front walk, the short tower house's g 3
against its pad 9, the stable's roof against the BR tower, ...).

## Renders

- `vision_plots_exploded.png` (new): the 9 plots pulled apart 8 blocks, no
  wall, towers or gatehouse; each plot on its own pad with 4 blocks of
  ground under it (the workshop plot down to its vault floor); the stable's
  two plots kept together as one 16 x 32 piece; each plot labelled.
- `vision_plots_map.png` (new): top-down plan of the 3 x 3 plots in the
  band: plot names, ranges, pads; the buildings' wall footprints.
- `vision_iso.png`: main view from the front left; `vision_rear.png`: from
  the back right.
- `vision_gatehouse.png`, `vision_towers.png` (FL corner from outside and
  from the ward with the workshop left out; BR corner from behind on the
  back plinth), `vision_wallhouse.png`, `vision_stable.png` (from the ward
  with the paddock, from the walk, the loft, the stalls, a section),
  `vision_enchant.png`, `vision_front.png` (the workshop and a section
  through its vault), `vision_styles.png` (corner tower tile at -4..3).

## Totals (whole castle, terrain excluded)

From `vision_materials.md` (v7): 1,352 polished diorite, 745 deepslate
bricks, 11,452 stone bricks (all kinds), 11,796 cobblestone, **30,203
blocks** in all (v6: 22,262). The **wall ring** is 14,532 (v6: 9,596; the
curtain is 56 a side instead of 48, and the back band stands on a plinth up
to 7 high instead of g 3). The 9 **plot pads** (plinths, retaining faces,
edge rows) are 4,240 blocks, mostly cobblestone; that and the ring's
plinths are where the extra cobblestone goes. The stable is 1,408 blocks
(v6: 1,711, 34 long).

## Open points and compromises

- **Pending Derek's pick**: wall outside the plots (v7, here) or the v5
  ring inside the edge plots.
- The **workshop** module's own layout puts its 14 x 14 building at local
  z 2..15 (front strip 2, back 0), so on its plot it stands flush with the
  left edge, against the left band; its back eaves are trimmed at the plot
  edge. Fixing that needs a change in the workshop-vaults module (front
  strip 1, back 1).
- The **enchanting tower's** spire eaves reach the plot edge on two sides
  (walls 1 and 2 clear).
- The **gatehouse** body's inner 2 rows stand on the gate plot (its spec'd
  depth); a shallower body would keep the gate plot whole.
- **Corner towers have no ground door** (they meet the ward only at the
  band's inner corner); the walk is reached from the short tower house
  (through its first floor), the stable loft (ladder from the tack room)
  and the gatehouse's upper floor. A ward-side stair to the walk could
  stand on a plot edge if wanted.
- **Back band g 9** on a plinth up to 7 high (v5: g 3 with a step in the
  back corner towers). One g all round keeps the walk 6 above every plot.
- The **stable** drops to 6 stalls (7 need 34 long).
- The left plots are cut deep into the crown (middle-left up to 6).
- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `vision.py`, then update `catalog.md`.
