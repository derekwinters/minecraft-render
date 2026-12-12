# Modular castle: the vision (v8, the wall on the plot borders)

Derek (USER): "I want a outer wall with towers then the interior buildings
can just have space between them"; the design is modular 16 x 16 plots.
On v7 (the wall in a band outside the plots), Derek (USER): "You already
decided the walls would be on the border so the build expands without
becoming deformed. That's part of why the plots of a 2 block border so a 4
block wall connects between them." and "The buildings should always be
inside a plot. If a building straddles a plot it needs to take up two plots
instead." Earlier: "What 9 plots are we using in the ward?" and "Show me the
ward without the wall, and each plot separately on one view with spacing
between them. Basically an exploded plot view."

v7 is withdrawn (it stays in the git history). Scene: `vision.py`; kit:
`kit.py`; block counts: `vision_materials.md`. USER: the 16 x 16 plot, the
2-block plot border, the 4-thick curtain on the borders, buildings inside a
plot or on two whole plots, the 3 x 3 first ward, 2-block floors, the
curtain profile with its inner railing (v5), the growth rule, the stable's
closed loft (v6). Everything else is a proposal (ESTIMATE).

## The rule (v8)

- **Plot = 16 x 16 with a 2-block border** on every side (local 0..1 and
  14..15) round a **12 x 12 usable area** (local 2..13).
- **Walls stand only in borders.** The 4-thick curtain = the 2-block border
  of one plot + the 2-block border of the next, so it is **centred on the
  plot seam**. On the ward's edge its inner 2 rows (walk row 2, railing row
  3) are in the edge plots' borders and its outer 2 rows (parapet row 0,
  walk row 1) in the borders of the next, future plots. Profile unchanged:
  parapet with merlons and diorite coping on the field side, 2-wide walk at
  g+6, stone-brick railing on the ward side.
- **Growth without deforming**: when a side is pushed out, the old curtain
  stands on the seam between the old and the new plots; taking it down
  frees both borders and every plot is whole again. Staked in the main
  view: left side pushed out 32 (2 plots), new curtain on the new seam
  (field face x -10, inner face x -7), new corner towers x -12..-5.
- **Lanes**: between two plots of the ward the two borders make a **4-wide
  lane** (gravel). The routes run on the lanes; from the gate the route
  goes through the gate court onto the lanes, never through a building. On
  the ward's edge the border is under the curtain, so the usable area of an
  edge plot starts at the curtain's inner face (no lane along the wall).
- **Buildings**: inside one plot's usable area, or on **two whole plots**
  as one module (catalog "Multi-plot modules: seam rules": no seam inside a
  multi-plot module, so its usable area is 12 x 28). Wall-attached
  buildings build into their wall's border ('into') or abut the curtain's
  inner face ('abut').
- **Corner towers** 8 x 8 **centred on the corner seam crossing**, 4 each
  way (local -2..5 from the field faces: project 2 past them, 2 proud of
  the curtain's inner face). They fill the borders of the 4 plots that meet
  there plus a **2 x 2 notch** at the corner of each plot's usable area
  (local 2..3 x 2..3), which stays clear. Ground door 1 wide in the inner
  corner, 3 clear in front of it; the base batter's stair ring stops at the
  usable areas. 52 between field faces, so no interval towers.
- **Gatehouse** in the front curtain, centred on the gate plot (body x
  41..53, z 19..27, flanking towers to z 19, passage x 46..48). Its inner
  2 rows (z 26..27) stand on the gate plot's usable area and count as the
  gate plot's building; its body's west column (x 41, z 26..27) stands in
  the gate plot's west border.

**Spec discrepancy.** The connections spec (`connections_and_foundations.md`
v5, section 2) puts the curtain "in the wall cell's outer edge rows, local
0..3, so the outer face is on the cell edge". Derek's v8 statement
overrides that: the curtain is centred on the seam, 2 rows on each side.
The spec's 2-block gap to the curtain (lane local 4..5) and its building
zone (wall sides from local 6) no longer apply; the plot border takes their
place.

## Plot map (as built, `vision.PLOT_MAP`)

Front (gate side, downhill) at the bottom; i = left..right, j = front..back.
Every pad at 9 (one level so every lane is level; the crown, 13..15, is cut
down; v7 had the centre at 13).

| | Left (x 24..39) | Middle (x 40..55) | Right (x 56..71) |
|---|---|---|---|
| **Back** (z 56..71) | Enchanting tower J (2 plots, with back-middle) | Enchanting tower: forecourt | Short tower house, into the back curtain (1 plot) |
| **Middle** (z 40..55) | Workshop: garden and well | Tall tower house (1 plot) | Stable (2 plots, with front-right) |
| **Front** (z 24..39) | Workshop over vault U (2 plots, with middle-left) | Gate court (1 plot) | Stable + horse run |

Three two-plot modules (workshop, enchanting tower, stable) + tall tower
house + short tower house + gate court = 9 plots.

**Why this arrangement.** The brief asked for the gate court front-middle,
the tall tower house in the centre, the short tower house back-middle, the
stable in the right column and two more two-plot pairs. That cannot be
done: with the gate, the centre and the back-middle taken, the 6 plots left
are the left and right columns, 3 each, and a column of 3 cannot be cut
into pairs. So the short tower house moved to the **back-right** corner
(still built into the back curtain) and the enchanting tower took the
**back-left + back-middle** pair along the back wall. The workshop takes
the left column's front two plots, next to the gate court and its door on
the lane by the court; nothing on the left (the push-out side) is attached
to the wall, so the left curtain can come down without touching a
building. Swap entries in `PLOT_MAP` to rearrange (a two-plot module must
be a 1 x 2 or 2 x 1 rectangle).

| Module | Plots | Usable area | What, where (world x, z) |
|---|---|---|---|
| Workshop over vault U (`ore`) + garden and well | front-left + middle-left | x 26..37, z 26..53 (12 x 28) | Workshop turned to face +x: walls x 26..39, z 28..41 (row z 27 left for the FL tower's door), door x 39 (z 34..35) onto the lane by the gate court; vault 16 x 16 under it x 26..41, z 27..42 down to g-9 = 0. Garden x 26..33, z 44..53; well x 35..37, z 45..47; stores, lantern post |
| Gate court | front-middle | x 42..53, z 26..37 | Gatehouse inner rows z 26..27; 3-wide path from the passage (x 46..48) back to the lane; lantern posts, stores, hitching rail |
| Tall tower house (light) | centre | x 42..53, z 42..53 | x 44..51, z 43..52, door -z onto the front lane |
| Stable + horse run | front-right + middle-right | x 58..69, z 26..53 | Stable `'abut'` the right curtain: x 62..69, z 28..53 (26 long, z 26..27 left for the FR tower's notch and door); horse run x 59..61 between its ward wall and an oak fence at x 58 (gates at z 32..33 and 47..48 to the lane), cauldron troughs, hay, 2 horses |
| Enchanting tower J + forecourt | back-left + back-middle | x 26..53, z 58..69 (28 x 12) | Tower turned to face +x: octagon x 30..42, z 57..69, lantern posts x 43; forecourt x 44..53 with paths to the east and front lanes, lantern posts, stores |
| Short tower house (dark) | back-right | x 58..69, z 58..69 | `'into'` the back curtain: x 58..65, z 66..73 (4 rows in the usable area, 2 in the border, 2 in the curtain's outer rows; back wall = field face); first floor 15 = back walk, which runs through it; 2 of walk to the BR tower's walk door |

### Which modules fit their plots

- **Fit as built**: tall tower house (8 x 10 in 12 x 12), short tower house
  (wall-attached into its border), stable (26 x 8 in 12 x 28; it was 30
  long with 6 stalls in v7, now **26 long with 5 stalls** to stay inside
  the usable area past the FR tower's notch), gate court.
- **Too wide for a usable area (flagged, not redesigned)**:
  - **Workshop U is 14 x 14**: 2 wider than any usable area (12), in one
    plot or two. As placed, its 2 east columns (x 38..39) stand in its own
    lane-side border (the lane beside it is 2 wide, x 40..41), and its 16 x
    16 vault, moved with it, runs 2 columns under the gate plot's border
    (x 40..41, underground). Fix: a **12-wide workshop** (12 x 14 fits two
    plots; 12 x 12 one plot) in the workshop-vaults thread; the vault can
    stay 14 x 14 at local 1..14 under its own plot.
  - **Enchanting tower J is a 13 x 13 octagon**: 1 wider than the 12-deep
    usable area of its pair. As placed, its front face (7 blocks of the
    chamfered side, x 33..39) stands in the front border at z 57, so the
    lane there is 3 wide. Fix: an **11 x 11 octagon** (or 12 x 12 with a
    2-wide door) in the enchant-tower thread; that would also fit one plot.
  - A one-plot stable would be 12 long (2 stalls).
- Single-plot ("shrunk") versions are not built here: none is a constant
  change (both the workshop's furnace bank / vault and the enchanting
  room's shelf ring are laid out for their current widths).

## Plot check (`vision.check_plots`)

Every block of a building or a module's dressing above its pad is sorted:
usable area / own border / overhang over the own border (4+ above the pad)
/ another plot's border / another plot's usable area / outside the grid;
underground blocks against the module's plots; ring pieces against the
borders; the lanes kept clear; 3 clear in front of each corner tower's
ground door; the walk all round. As built: `checks: ALL OK`, with:

- **No block in another plot's usable area. Walls only in borders**, except
  the 4 corner towers' 2 x 2 notches and the gatehouse's inner rows on the
  gate plot (expected, above).
- Spills (reported, not hidden): workshop 104 blocks in its own east border
  (lane 2 wide beside it) and 218 underground under the gate plot's border
  (its vault); enchanting tower 189 blocks in its own front border (lane 3
  wide there); gatehouse 2 columns of the gate plot's west lane.
- Overhangs over the own border, 4+ up (nothing stands in a lane): tall
  tower house turrets and eaves (30 blocks), short tower house turret
  (122), workshop eaves (24), enchanting tower eaves (4).
- The short tower house's rows in the back border and the curtain's outer
  rows, its back turret corbelled over the field face and its plinth
  batter are wall-attached (allowed, as the curtain's own).
- `vision.check_stable`: walk clear end to end past the stable, loft flush
  with the walk (15), roof top 18 = walk + 3, railing (x 70) out only at
  the 2 loft doors (z 34 and 48), loft wall closed.

## Renders

- `vision_plots_exploded.png`: the 9 plots pulled apart 8 blocks, no wall,
  towers or gatehouse; each module's plot(s) on a fresh 4-deep slab with
  the 2-block border in gravel and the usable area in grass; two-plot
  modules as one 16 x 32 piece with the borders between their plots merged
  into the usable area; every piece labelled with its name and 1 plot / 2
  plots. The workshop's vault hangs under its piece.
- `vision_plots_map.png`: top-down plan: usable areas (grass), borders
  (gravel / sand alternating per plot so the seams show), the curtain on
  the seams, the towers and the gatehouse, the buildings' footprints, the
  garden, the well and the horse run.
- `vision_iso.png` (main view, front left) and `vision_rear.png`.
- `vision_gatehouse.png`, `vision_towers.png` (FL corner from outside and
  from the ward with the workshop left out: ground door and notch; BR
  corner from behind beside the short tower house), `vision_wallhouse.png`,
  `vision_stable.png`, `vision_enchant.png` (the tower in its pair; the
  cutaway in the tower's own frame), `vision_front.png` (the workshop
  module and a section through its door and vault), `vision_styles.png`.

## Sizes

- Plot grid 48 x 48, x/z 24..71 (castle_site cells (1..3, 1..3)).
- **Ring 52 x 52 field face to field face** (x/z 22..73): curtain rows x/z
  22..25 and 70..73; with the corner towers 56 x 56 (x/z 20..75).
- One g, 9, all round; walk 15; corner towers 2 storeys, deck 21.

## Totals (whole castle, terrain and gravel lanes excluded)

From `vision_materials.md` (v8): 1,300 polished diorite, 733 deepslate
bricks, 9,984 stone bricks (all kinds), 8,490 cobblestone, **25,131
blocks** in all (v7: 30,203). The **wall ring** is 10,484 (v7: 14,532: the
ring is 52 instead of 56 a side and the towers project 2 instead of 4). The
9 plot pads are 3,693 blocks (cobblestone plinths). Stable 1,234 (26 long).

## Open points

- The workshop U and the enchanting tower J need 12-wide versions to sit
  wholly in their usable areas (above); until then they stand 2 and 1
  rows into their own lane-side borders.
- The plot arrangement departs from the brief (short tower house
  back-right instead of back-middle, enchanting tower along the back): see
  "Why this arrangement". Derek can swap modules in `PLOT_MAP`.
- The crown is cut down to 9 under the centre plot (up to 6) so the lanes
  are level; `PLOT_G` can raise a plot again, with flights at its usable
  edge.
- The gatehouse body (13 wide) stands 1 column into the gate plot's west
  border; a 12-wide body would keep the lane whole.
- The corner towers project 2 into the next plots' borders and take a 2 x
  2 notch of the 4 plots at their crossing; when the ward grows, an old
  corner tower stays as a mid-wall tower on the seam crossing (never torn
  down) and the new plots beside it keep their notch.
- All sizes and positions are proposals; correct them in the constants at
  the top of `vision.py`, then update `catalog.md`.
