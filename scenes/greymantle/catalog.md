# Modular castle: catalog

This is the spec the other threads (interiors and so on) build against. Every
number here comes from the constants in `kit.py`, `vision.py` and
`castle_site.py`. If a number changes there, change it here as well.
Sources: **USER** means the user stated it. **AGREED** means the threads agreed
it. Everything else is a proposal (ESTIMATE).

## Grid and coordinates

- Modules sit on **16 x 16 cells** (USER, `castle_site.MOD`). Cell (i, j)
  covers x = 8 + 16i .. 8 + 16i + 15 and z = 8 + 16j .. 8 + 16j + 15. The
  8-block margin is an estimate (`GX0`, `GZ0`).
- x runs left to right across the castle front, y runs up, and z runs INTO
  the castle. z = 0 is the front plane, and negative z is in front of it.
- A block at (x, y, z) fills the cube [x, x+1] x [y, y+1] x [z, z+1]. All
  ranges here are **inclusive**.
- In the module tables below, x and z are **local to the cell**: 0..15 from
  the cell's front-left corner. y is given **relative to g**, the module's
  walking level (the top of the ground floor). The ground floor's own floor
  blocks are at g - 1.

## Storey standard

| Constant | Value | Source |
|---|---|---|
| `SLAB` | 2 rows: every floor is 2 blocks thick | USER |
| `CLEAR` | 4 clear rows per storey | AGREED |
| `STOREY` | 6 rows floor-to-floor (SLAB + CLEAR) | AGREED |
| `WIN_UP`, `WIN_H` | windows 2 rows tall, at floor + 1 and floor + 2 | AGREED |
| `LINTEL_UP` | lintel at floor + 3 (the last clear row) | AGREED |
| `FLOOR_MAT` | slab material in the shells: stone bricks | ESTIMATE, interiors may refine |

- Storey k (k = 0 is the ground floor) has its walking level at **g + 6k**.
  Its slab blocks are at **g + 6k - 2** and **g + 6k - 1**.
- Walking levels are g, g+6, g+12, g+18, g+24. Slab rows are g+4..5,
  g+10..11, g+16..17, g+22..23.
- On a tower house the top two wall rows are the slab of the garret floor
  under the roof. The crown accent sits on those two rows.

## Material list

| Role | Blocks |
|---|---|
| Body | stone bricks, mixed about 70 / 18 / 12 with cracked and mossy stone bricks |
| Base | cobblestone (base courses, plinths, the well) |
| Trim | stone-brick stairs, slabs and walls; chiseled stone bricks (keystone, door lintels) |
| Accent A | polished diorite (+ stairs, slab) |
| Accent B | deepslate bricks (+ stairs, slab) |
| Roof | deepslate tiles (+ stairs) on every roof |
| Openings | glass panes, iron bars (portcullis), dark oak doors |

Yard dressing and terrain are extra: hay, barrels, oak fences, lanterns,
torches, red banners and the dark-oak well roof.

## Colourways and the swap rule

- **light**: primary accent = polished diorite, secondary accent = deepslate bricks.
- **dark**: primary accent = deepslate bricks, secondary accent = polished diorite.
- A colourway swaps only the two accents. Body, base, trim and roofs never
  change.
- Two buildings of the **same style** always get **different colourways**.
  Different styles put their accents in **different places**.
- The whole castle uses one heraldic colour: red banners.

## Accent placement per style

| Style | Primary (A) | Secondary (B) |
|---|---|---|
| Tower house | quoins from g+1 to the row under the corbel course, in 3-row stones (half a storey) that alternate long and short; crown = the top 2 wall rows (the garret slab); turret heads (top 2 turret rows) | corbel course one block out, at the top storey's lintel row; turret corbels |
| Gatehouse | voussoir ring round both gate faces; machicolation corbels on the body and on both flanking towers | arch springers (2 per face) |
| Great hall | sill band g+1; eaves band (top wall row g+11); jambs and heads of the tall windows and of the gable windows | none (the buttresses stay stone) |
| Curtain segment | ONLY the coping: slabs on merlons and crenels | none |
| Corner tower | base batter (accent stair ring one out at g) + base course (g), merlon caps (slabs) | none |
| Interval tower | door surrounds: jambs and heads of both walk doors, jambs and head of the ground door | string course: the top wall row (deck level) all round |
| Chapel / bell tower | 2-row base course g..g+1 on the tower and the nave; bell stage: jambs, lintel course, top course | bell-stage sill course (at the bell-stage floor) |

## Layout: 64 x 64 ward with open plots (v9, USER)

the user (USER): "Let's make the starting build 64x64 but leave a few plots
open.", "Let's replace the short tower with a kitchen", "Make the stable a
little smaller, maybe 3 or 4 stalls, so there is more open space for the
horses too." and "No garden and well on workshop. Let's make a separate
fountain plot instead of the well." The v8 rules below (plot border, curtain
on the seams, buildings inside one plot or two whole plots) are unchanged.
Scene: `vision.py`; v9 modules: `vision_modules.py`, `enchant_tower_j11.py`;
notes: `vision_notes.md`. Placement and every size not quoted are ESTIMATE.

- **Ward 4 x 4 plots = 64 x 64**, x/z 24..87 (castle_site cells 1..4);
  **ring 68 x 68** field face to field face (x/z 22..89); with the corner
  towers x/z 20..91. One pad level, g 9; walk 15.
- **Seam towers** (new): corner towers 64 apart is more than 48, so the
  left, right and back sides get a tower **centred on the middle seam**
  (world 56): 4 wide (u 54..57 = the 2 + 2 borders of the lane it closes),
  projecting 2 (d -2..3), 2 storeys, deck g+12. In borders only. The front
  is split by the gatehouse instead. Largest gaps: front 40, sides 32.
- **Gatehouse** centred on the gate plot (2, 0) (v2: centre line between
  x 63 | 64): body x 58..69 (12 wide = the plot's usable width), z 19..27,
  passage x 62..65 (4 wide, USER); inner rows z 26..28 count as the gate
  plot's building. No lane spill (the 13-wide v1 body put x 57 in the lane).
- **8 plots built, 8 open.** Open plots are staked (oak fence posts at the
  usable corners, dashed dirt-path edge) and labelled with a suggestion.

Plot map (i = left..right, j = front..back; plot (i, j) = x 24 + 16 i,
z 24 + 16 j, 16 x 16):

| | Left (x 24..39) | Centre-left (x 40..55) | Centre-right (x 56..71) | Right (x 72..87) |
|---|---|---|---|---|
| **Back** (z 72..87) | Open (golem vault / storage?) | Enchanting tower J, 11 x 11 | Open (chapel?) | Open (orchard / bee yard?) |
| **Row 3** (z 56..71) | Open (great hall with row 4?) | Kitchen house | Tall tower house | Open (armoury / second stable?) |
| **Row 2** (z 40..55) | Open (barracks?) | Workshop over vault U, 12 x 12 | Fountain plot | Stable range, 3 stalls (with the paddock: one 2-plot module) |
| **Front** (z 24..39) | Open (lava house?) | Open (store house?) | Gate court + gatehouse | Horse paddock (with the stable: one 2-plot module) |

| Piece | Where (world x, z) | Colourway |
|---|---|---|
| Curtain, centred on the seams | front z 22..25, back z 86..89, left x 22..25, right x 86..89 | light |
| Corner towers FL / FR / BR / BL (8 x 8) | x 20..27 / 84..91, z 20..27 / 84..91 | light / dark / light / dark |
| Seam towers left / right / back (4 wide) | left x 20..25, z 54..57; right x 86..91, z 54..57; back x 54..57, z 86..91 | light / dark / dark |
| Gate court | usable x 58..69, z 26..37 | - |
| Stable range + open paddock | range x 74..85, z 49..53; paddock fence x 74..85, z 28..48 | - |
| Workshop over vault U, 12 x 12 | x 42..53, z 42..53; vault x 40..55, z 40..55 to g-9 | dark |
| Fountain plot | basin x 61..66, z 45..50 in the plot's paving | light |
| Kitchen house | x 42..53, z 58..65; yard z 66..69 | dark |
| Tall tower house | x 60..67, z 59..68 | light |
| Enchanting tower J, 11 x 11 | octagon x 42..52, z 75..85; lantern posts z 74 | own accents |

`vision.check_plots` / `check_modules`: `checks: ALL OK`; every building
inside its own usable area; overhangs 4+ up over its own border: tall tower
house 30, enchanting tower 20. Totals (`vision_materials.md`): 27,108
blocks; wall ring 12,862.

## Layout: the wall on the plot borders (v8, USER)

the user (USER): "You already decided the walls would be on the border so the
build expands without becoming deformed. That's part of why the plots of a
2 block border so a 4 block wall connects between them." and "The
buildings should always be inside a plot. If a building straddles a plot it
needs to take up two plots instead." This replaces the v7 proposal (the
wall in a band outside the plots), which is withdrawn, and the curtain
position of v5 (next section). Scene: `vision.py`; notes:
`vision_notes.md`.

- **Plot = 16 x 16 with a 2-block border** on every side (local 0..1 and
  14..15, USER) round a **12 x 12 usable area** (local 2..13).
- **Walls stand only in borders** (USER): the 4-thick curtain is the
  2-block border of one plot + the 2-block border of the next, **centred on
  the plot seam** (`vision.RING_OUT` = 2). On the ward's edge: walk row 2
  and the railing (row 3) in the edge plots' borders, the parapet (row 0)
  and walk row 1 in the next plots' borders. Same profile as v5: parapet
  with merlons and coping, 2-wide walk at g+6, inner railing (the spec as
  written; ward 1 builds the curtain variant `buttressed_wallrail`, a stone
  wall rail with posts in place of the merlons and coping: USER, Dec 2026,
  the user approved the stone wall rail design for ward 1; `styles/README.md`).
- **Growth**: push a side out by whole plots; the old curtain stands on the
  seam between the old and new plots, and taking it down frees both
  borders, so nothing deforms. Towers are never torn down.
- **Growth, alternative (Dec 2026, a proposal, not decided)**: the user asked
  whether to tear down the wall and corner towers when another ward comes, or
  to build small gate buildings between the wards. `mini-gate/` draws the
  second answer: the old curtain **stays as an inner wall** between ward 1
  and a new ward 2 (staked as 2 x 4 plots east of ward 1, sharing ward 1's
  east curtain), pierced by a mini gate **on a plot seam**, so the passage
  is the 4-wide lane carried through the wall. Forms: A converts the east
  seam tower as built (2 x 4 passage through its ground storey: 15 blocks
  out, 8 in, 31 replaced; walk and upper storey untouched); B a new 8 x 4
  gate tower in the curtain band, 4 x 4 passage; B2 a plain 4 x 4 arched
  passage through the curtain. Only the east seam tower ends a lane (the
  west and back ones back onto the 3-plot animal pens and food farm). This
  sits beside the push-out above and the recorded "No inner walls" (v5
  below); it does not replace them.
- **Lanes**: between two plots of the ward the borders make a **4-wide
  lane** (2 + 2, gravel): the routes. From the gate the route runs through
  the gate court onto the lanes, not through buildings. On the ward's edge
  the border is under the curtain: an edge plot's usable area starts at the
  curtain's inner face.
- **Buildings** (USER): inside one plot's usable area, or on **two whole
  plots** as one module; a multi-plot module has no seam inside (see
  "Multi-plot modules: seam rules"), so a two-plot module's usable area is
  **12 x 28**. Wall-attached buildings build into their wall's border
  (`'into'`) or abut the curtain's inner face (`'abut'`).
- **Corner towers 8 x 8 centred on the corner seam crossing** (ESTIMATE):
  4 each way, local -2..5 from the field faces (`CORNER_PROJ` 2,
  `CORNER_INN` 5): the borders of the 4 plots that meet there + a **2 x 2
  notch** of each plot's usable area (local 2..3 x 2..3), kept clear. Ground
  door 1 wide in the inner corner, 3 clear in front; the base batter stops
  at the usable areas. 52 between field faces: corner towers only.
- **Gatehouse** in the front curtain, centred on the gate plot; its inner
  2 rows stand on the gate plot's usable area and count as that plot's
  building (its west column also stands in the gate plot's west border).
- **One pad level, 9**, for the whole ward (the crown cut down) so every
  lane is level.
- Check: `vision.check_plots` (no block in another plot's usable area;
  walls only in borders; spills into a module's own border, lanes blocked,
  overhangs and underground spills listed; tower door clearance; the walk
  all round).

**Spec discrepancy.** The connections spec (v5, section 2) puts the
curtain in the wall cell's outer rows, local 0..3. the user's v8 statement
overrides it: centred on the seam. The spec's 2 gap to the curtain and its
wall-side building zone (from local 6) are replaced by the plot border.

**Plot map (vision v8, as built; `vision.PLOT_MAP`).** Front = gate side.

| | Left (x 24..39) | Middle (x 40..55) | Right (x 56..71) |
|---|---|---|---|
| **Back** (z 56..71) | Enchanting tower J (2 plots, with back-middle) | Enchanting tower: forecourt | Short tower house, into the back curtain |
| **Middle** (z 40..55) | Workshop: garden and well | Tall tower house | Stable (2 plots, with front-right) |
| **Front** (z 24..39) | Workshop over vault U (2 plots, with middle-left) | Gate court | Stable + horse run |

**Two-plot assignments**: workshop over vault U + garden and well
(front-left + middle-left, usable 12 x 28), enchanting tower J + forecourt
(back-left + back-middle, usable 28 x 12), stable + horse run (front-right
+ middle-right, usable 12 x 28). One plot each: gate court, tall tower
house, short tower house. Tall tower house in the centre, short tower house
back-right: with the gate, the centre and the back-middle taken, the two
side columns (3 plots each) cannot be cut into pairs, so the short tower
house moved to the back-right corner.

**Not yet inside their usable areas (flagged)**: the workshop U (14 x 14:
2 columns in its own lane-side border, its vault 2 columns under the gate
plot's border) and the enchanting tower J (13 x 13 octagon: 1 row in its
front border). Both need a 12-wide version (workshop 12 x 14 or 12 x 12;
octagon 11 x 11) from their threads. The stable is refitted to 26 long, 5
stalls.

## Layout: one walled ward (v5)

*Superseded in part by v8 (above): the curtain now stands centred on the
plot seam, not in the cell's outer rows, and buildings keep to the plots'
usable areas instead of the gap rules below. The rest (wall height, walk,
towers, growth by pushing out) still holds.*

the user (USER): an outer wall with towers; the buildings inside stand free with
space between them; few or no inner walls; don't keep tearing down wall
towers. **No walls connect buildings**: the old yard walls (barmkin) between
plots and the wall bay used between buildings are retired. `kit.barmkin`
stays only as the farm plots' low enclosure wall.

Full rules: `modular-castle/connections/connections_and_foundations.md` (v5,
the connections thread). If that file and this summary differ, the file wins.
All ESTIMATE unless marked.

- A **ward** (walled area) is a rectangle of whole 16 x 16 cells inside the
  curtain. Cells on its edge are wall cells. The ring is always closed.
  **First ring: 3 x 3 cells (48 x 48)**, gatehouse in the middle front cell.
- **Curtain** in each wall cell's outer edge rows (local 0..3, outer face on
  the cell edge), **4 thick** (USER, v5), walk at g+6: row 0 the field
  parapet, rows 1..2 the 2-wide walk, row 3 the **inner railing** (USER, v5:
  a stone-brick wall block at g+6 along the city face). One segment (`kit.curtain`) per cell
  side, each with its own g. Neighbouring segments differ by 0 or 6 (3 with a
  stair); the step happens inside a tower.
- **Corner tower** 8 x 8 at every ward corner, **local -3..4** on both axes:
  3 rows project outward on both faces, row 4 stands 1 proud of the
  curtain's inner face (row 3); only its inner corner block (4, 4) meets the
  ward, so its ground door is **1 wide in that inner corner block**.
- **Towers at most 48 apart**, so the 3 x 3 first ring has **corner towers
  only**. **Interval towers** (5 x 7 on a cell seam, `kit.interval_tower`)
  come in only when a side grows past 48. Keep a side you plan to push out
  free of interval towers.
- **Gatehouse** replaces the curtain on one wall-cell segment (passage local
  6..8), front 1 outside the field face, flanking towers project 3, body back
  into the ward 2 past the curtain's inner face (it fills the lane there,
  which is fine); the walk enters its upper floor at g+6.
- **Buildings** free-standing: gap 4+ between buildings (6+ along the main
  route from the gate), **2+ from the curtain's inner face** (USER, v5: the
  lane is local 4..5) and from a corner tower's proud row, so the building
  zone still starts at local 6 on a wall side (2..13 in an inner cell); in a
  corner cell the block at local (6, 6) is left out (2 from the tower's
  proud corner); 3 clear in front of every tower's ground door. Lean-tos may
  stand against the curtain if their roof stays under the walk (g+6) and they
  don't block a tower door. **Exception: wall-attached buildings** (next
  section) stand in or against the curtain on purpose.
  - **Exception: wall stable roof rises to walk+3** (USER-approved
    chose the function-rooms thread's option A). The wall-attached stable's
    mono-pitch roof springs 3 above the walk (top g+9) over the loft's walk
    edge and falls to its ward wall, so along the stable the walk has a roof
    edge 3 above it on the ward side instead of open sky. It applies to the
    stable only (module "Stable, wall-attached lean-to" below); every other
    lean-to keeps its roof under the walk. The walk itself stays 2 wide,
    open, with 3 clear rows, and the loft floor is flush with it; the inner
    railing is left out along the open loft (see Wall-attached buildings).
- **Growth** (USER chose: push a side out, keep every tower): push one side
  of the wall out by whole cells (usually 2 = 32). Build the two lengthened
  sides and the new far side first (new corner towers on it), then **remove
  only the old side's curtain**. Towers are never torn down: the old side's
  corner towers stay as mid-wall towers. **No inner walls.**
  (Dec 2026: the inner-wall alternative with a mini gate between wards is a
  proposal in `mini-gate/`, see the v8 growth notes above; not decided.)
- **Foundations** (spec table): cut pad (rise up to 4, drop up to 2), plinth
  (drop 2..8, cobblestone, stepping out 1 every 4 rows), split pad, step a
  terrace (move g 6), two-level plot. Wall pieces build their own plinth or
  cut (`kit.foundation`). Where the ground inside is higher than the curtain's
  foot, the curtain is cut in and retains the yard.
- **Underground sections** (spec section 9): a section fills its whole cell
  inside a 1-thick perimeter wall at local 0 and 15 (room 14 x 14), levels at
  g-6, g-12 ... under the 2-thick ground slab, openings only at local 7..8
  (2 wide, 3 high). Access by a stair inside a building or tower in the same
  cell, or a courtyard hatch. Scene: `underground.py` (connections thread).
  Not drawn in the vision render.

**Canonical builders.** `kit.py` (`curtain`, `corner_tower`,
`interval_tower`, `gatehouse`, `foundation`) is the source of truth for the
wall pieces and is what `vision.py` uses (per-segment g, hill foundations).
`outer_wall.py` (connections thread) draws the same v5 rules on flat
ground with its own builders (spiral stairs inside the towers) for the rule
renders; if the two ever differ, change `kit.py` to match the spec file.
Every wall depth in `kit.py` derives from `WALL_THICK` (4), `RAIL_ROW`
(= WALL_THICK - 1), `WALL_GAP` (2) and `CORNER_IN` / `CORNER_OUT` (4 / 3).

### Wall-attached buildings (`kit.wall_attached`)

the user (USER): "The short tower house connected to the outer wall. That could
be a cool idea for how the stable works as well." A wall-attached building
has its back on the curtain instead of standing free; it is the one
exception to the 2-gap rule to the curtain. Everything below is ESTIMATE
(proposal) except the quote.

- **Two modes.** `'into'` (default, used for the short tower house): the
  building is built INTO the curtain, its back wall on the curtain's field
  face (local d 0 .. D-1, so it reaches D-4 past the inner face). It replaces
  the curtain over its width: pass `kit.wall_attached_box(...)` in the
  curtain's `skip`, exactly like a wall tower. The curtain stays continuous:
  the building's back wall is the curtain there (and its walls replace the
  railing row). `'abut'`: the back wall stands against the inner face
  (d 4 .. D+3, starting at local 4) and the curtain stays whole; use it for
  low buildings (a stable range, stores) and for anything that must come off
  later without touching the wall.
- **Level.** `g = g_wall + 6 - 6 * walk_storey` (`kit.wall_attached_g`).
  Default `walk_storey = 1`: the building stands at the curtain's own g and
  its **first floor is the walk level** (g_wall + 6). With a different g,
  add steps inside.
- **Walk connection.** `'into'`: the walk runs THROUGH the walk storey: a
  2 x 3 walk door in each end wall on the walk rows (local d 1..2), walk floor
  solid between them, like the walk doors of a wall tower. `'abut'`: one 2 x 3
  door from the walk into the back wall at walk level, or none
  (`walk_door=False`) for a building whose roof stays under the walk (the
  lean-to rule) or that makes its own walk-side doors (the stable's closed
  loft, v6: 2 doors in its walk-side wall).
- **Railing (v5).** The inner railing (row 3) would stand between the walk
  and anything an `'abut'` building opens onto it, so `kit.wall_attached`
  takes it out there: in front of the 2 x 3 walk door, and over `rail_gap`
  (a canonical x range of the building that is open to the walk, or a list
  of ranges; the stable passes its 2 loft doors, `[(5, 5), (27, 27)]`, since
  v6 closed its loft; an open loft would pass `(1, W-2)`). Elsewhere the railing
  stays, also in front of a building whose roof stays under the walk. Build
  the curtain before the building.
- **Parapet** stops at the building's end walls, as at any wall tower; the
  crown, turrets and roof stand above it (a back turret may corbel out over
  the field face: towers may stick out, buildings may not, and this one is
  part of the wall).
- **Ground door** faces into the ward: the ward face, or a side wall (as
  here, `door='-x'`) where the ground in front of the ward face is a bank.
  Keep 3 clear in front of it, as for tower doors.
- **Chimney** on a side wall (the builder's canonical +x wall), never on the
  curtain side.
- **Spacing.** Gap 4+ to other buildings and 2+ (plus the door court) to
  a corner tower's proud row still hold; only the gap to the curtain is
  waived. It does not count as a wall tower for the 48-between-towers rule.
- **Growth caveat.** Attach only to a side that will NOT be pushed out. On a
  side that is pushed out, the old curtain comes down: an `'abut'` building
  becomes free-standing and needs a 2-gap check against the new layout, and an
  `'into'` building is left with its back wall as a stub of the old wall (keep
  it as a free-standing tower, like the old corner towers, and wall up the
  two walk doors). In the vision the left side is staked for the push, so the
  short tower house goes on the back curtain.
- **Generic API** (for the stable thread and others):
  `kit.wall_attached(w, cx0, cz0, side, u0, g_wall, build, W, D, mode='into',
  walk_storey=1, walk_door=True, ground=None, rail_gap=None)`. Inputs: the wall cell
  `(cx0, cz0)` and its curtain `side` ('front' / 'back' / 'left' / 'right');
  `u0`, the first local column along the side (may run past 15 into the next
  cell); `g_wall`, that curtain segment's g (walk at g_wall + 6); and
  `build(tw, g)`, which draws the building into a scratch World in canonical
  orientation: footprint x 0..W-1, z 0..D-1, ward face at z = 0, back wall at
  z = D-1. The kit rotates it onto the side (a rotation, so doors, stairs and
  chimneys keep their hands), cuts the walk doors, builds the foundation if
  `ground` is given, and returns the builder's info with points in world
  coordinates plus `box`, `g`, `walk`, `walk_doors`, `rail_open`. What it
  modifies: the building's own blocks and foundation, and in `'abut'` mode the
  railing blocks in front of its openings; the rest of the curtain is the caller's job
  (`skip` the box in `'into'` mode). `kit.wall_tower_house(...)` wraps it for
  the tower houses; `vision.stable_canonical` wraps `rooms.stable_wall_a`
  for the stable (`'abut'`, `walk_door=False`, `rail_gap` = the 2 loft doors). The placement derives from
  `kit.WALL_THICK` (`'abut'` starts at d = WALL_THICK), so a thinner or
  thicker curtain moves the stable with it.

### Assembled ward (vision.py)

**v9 is the vision default** (see "Layout: 64 x 64 ward with open plots (v9, USER)").

**v8 (USER rule: the wall on the plot borders; superseded by v9).** Plots
x/z 24..71 (castle_site cells (1..3, 1..3)); ring (field faces) x/z 22..73;
corner towers x/z 20..27 and 68..75. Details, renders and checks:
`vision_notes.md`.

| Piece | Where (world x, z) | g | Colourway | Foundation |
|---|---|---|---|---|
| Curtain, all four sides, centred on the seams | front z 22..25, back z 70..73, left x 22..25, right x 70..73 (railing on the inner row; out only at the stable's 2 loft doors, z 34 and 48) | 9 all round | light | plinth + batter (back up to 7 high) |
| Corner towers FL / FR / BR / BL (8 x 8, local -2..5, 2 storeys, deck 21, ground door 1 wide in the inner corner) | x 20..27 / 68..75, z 20..27 / 68..75 | 9 | light / dark / light / dark | own plinth |
| Gatehouse | x 41..53, z 19..27 (inner 2 rows z 26..27 on the gate plot), passage x 46..48 | 9 | light | plinth |
| Workshop module (front-left + middle-left): workshop over material vault U (`FRONT_LEFT = 'workshop'`, `WORKSHOP_KEY = 'ore'`), turned so its door (x 39, z 34..35) faces +x onto the lane by the gate court; garden and well | workshop x 26..39, z 28..41 (x 38..39 in its border); vault x 26..41, z 27..42 to g-9; garden x 26..33, z 44..53; well x 35..37, z 45..47 | 9 | dark | pad, vault cut in |
| Gate court (front-middle): path from the passage to the lane, stores, lanterns, hitching rail | usable x 42..53, z 26..37 | 9 | - | pad |
| Tall tower house (centre, door -z) | x 44..51, z 43..52 | 9 | light | pad (crown cut to 9) |
| Stable module (front-right + middle-right): stable `'abut'` the right curtain + horse run | stable x 62..69, z 28..53 (eave x 61); run x 59..61, fence x 58, gates z 32..33 and 47..48 | 9 | - | own `kit.foundation` |
| Enchanting module (back-left + back-middle): option J turned to face +x + forecourt | octagon x 30..42, z 57..69 (z 57 in its border); lantern posts x 43; forecourt x 44..53 | 9 | own accents | pad |
| Short tower house (back-right), `'into'` the back curtain | x 58..65, z 66..73; first floor 15 = back walk | 9 | dark | own `kit.foundation` |
| Crop farm (outside) | x 24..39, z -2..13 | 4 | dark | plinth |
| Growth, staked | left side pushed out 32: new curtain x -10..-7 (on the new seam x -8), new corner towers x -12..-5 | - | - | - |

`vision.check_plots` and `vision.check_stable` print `checks: ALL OK`; the
spills listed by the check are the workshop and the enchanting tower above.

**Before v8**: v7 (PROPOSED, withdrawn): the curtain in a 4-wide band
outside the 3 x 3 plots (ring 56 x 56), corner towers at -4..3 without
ground doors, one building per plot, the centre on the crown at 13. v5 / v6:
the curtain in the edge cells' outer rows, buildings placed by gaps. Both
are in the git history.

## Modules

All x and z values are local to the cell (0..15). All y values are relative
to g.

### Tall tower house (`kit.TALL`, `kit.tower_house`)

| Item | Value |
|---|---|
| Footprint | 8 (x) x 10 (z), at x 4..11, z 3..12 (`TOWER_OFF` = (4, 3)) |
| Walls | 24 rows, y 0..23 (4 storeys x 6) |
| Storeys / walking levels | 0, 6, 12, 18; garret 24 |
| Slabs | 4..5, 10..11, 16..17, 22..23 (the garret slab = the crown) |
| Door | front wall z = 3, x 7..8 (2 wide), y 0..1, chiseled lintel at y 2, torches at x 6 and 9 |
| Ground floor | slits in both side walls (x = 4, x = 11) at z 6 and 9, y 1..2 |
| Windows, storeys 1-3 | front and back (z = 3, z = 12) at x 6 and 9; side walls (x = 4, x = 11) at z 6 and 9; rows 7..8, 13..14, 19..20; lintels 9, 15, 21 |
| Garret windows | both gables (z = 3, z = 12), x 7..8, y 25..26 |
| Quoins (A) | y 1..20 at all 4 corners. Long stones (2 wide on the front and back faces) at y 1..2, 6..8, 12..14, 18..20; short stones (2 wide on the side faces) at y 3..5, 9..11, 15..17 |
| Corbel course (B) | y 21, one block out all round |
| Crown (A) | y 22..23 |
| Turrets | 3 x 3 corbelled corner turrets: front-left x 3..5 z 2..4, front-right x 10..12 z 2..4, back-left x 3..5 z 11..13. Corbels at y 19, walls y 20..25 (heads in A at y 24..25), window at y 22, slate spire from y 26 |
| Chimney | breast inside the +x wall (x = 11) at z 7..8. The stack at x 10, z 7..8 rises through the roof from y 24 to 33, with a stone-brick slab cap at 34 |
| Roof | steep crow-stepped slate gable, ridge along z (gables front and back), from y 24, ridge row y 31 |
| Banners | front, x 7..8, hung at y 20 |
| Stair (ward module only) | 2 x 5 switchback along the back wall (INTERIORS.md), x 6..10, z 10..11, one lap per storey: floor landing (7, 11) (6, 11) (6, 10); treads up +x at (7, 10) (8, 10) (9, 10) to +3; flat half-landing (10, 10) (10, 11) at +3 (polished andesite blocks); treads back -x at (9, 11) +4, (8, 11) +5 and (7, 11) +6, that top tread set in the next floor's top slab row, flush with it. 3 treads each way per storey; turns only on flat landings. A 5-cell opening in every floor (x 9..10 z 10, x 8..10 z 11); guard rails at x 8..10 z 9 (garret: (8, 10), (9..10, 9)). `kit.tower_house` itself has none |
| Ground floor slab (ward module only) | 2 thick over the interior x 5..10, z 4..11: stone at y -2, smooth stone at y -1, top at the walking level (INTERIORS.md Floors; the `ground_floor` measurement). `kit.tower_house` itself has none (it walks on the plot pad) |
| Furniture (ward module only) | store, hall, the owner's bedroom, personal storage, garret bunks round the switchback (the `fit_out` measurement, `castlekit/fitouts.py` TALL_SWITCHBACK; INTERIORS.md, ROOMS.md): 108 blocks, furniture only. `kit.tower_house` itself has none |

### Short tower house (`kit.SHORT`, `kit.tower_house`)

| Item | Value |
|---|---|
| Footprint | 8 (x) x 8 (z), at x 4..11, z 3..10 |
| Walls | 18 rows, y 0..17 (3 storeys x 6) |
| Storeys / walking levels | 0, 6, 12; garret 18 |
| Slabs | 4..5, 10..11, 16..17 (the garret slab = the crown) |
| Door | front wall z = 3, x 7..8, y 0..1, chiseled lintel at y 2. Option `door='-x'`: in the -x wall at z 4..5 (canonical z 1..2), torch at z 6 |
| Ground floor | slits in both side walls at z 5 and 8, y 1..2 |
| Wall-attached (vision) | `kit.wall_tower_house`, mode `'into'`: back wall (z = 10) on the curtain's field face, g = curtain g, walk doors 2 x 3 in both side walls at z 8..9, y 6..8 (they replace the side windows there on storey 1); ground door `'-x'` |
| Windows, storeys 1-2 | front and back (z = 3, z = 10) at x 6 and 9; side walls (x = 4, x = 11) at z 5 and 8; rows 7..8, 13..14; lintels 9, 15 |
| Garret window | -x gable (x = 4) only, z 6..7, y 19..20. The +x gable carries the chimney |
| Quoins (A) | y 1..14. Long stones at 1..2, 6..8, 12..14; short stones at 3..5, 9..11 |
| Corbel course (B) | y 15 |
| Crown (A) | y 16..17 |
| Turrets | front-right x 10..12 z 2..4, back-left x 3..5 z 9..11. Corbels at y 13, walls y 14..19, slate spire from y 20 |
| Chimney | breast inside the +x wall (x = 11) at z 6..7. The stack at x 10, z 6..7 rises just inside the +x gable from y 18 to 27, with a slab cap at 28 |
| Roof | steep crow-stepped slate gable, ridge along x (gables on the side walls), from y 18, ridge row y 25 |

### Gatehouse (`kit.gatehouse`)

Sits in the curtain on the front side of a wall cell (field face at local
z 0). Local x and z from that cell.

| Item | Value |
|---|---|
| Body | 12 (x) x 7 (z), at x 2..13, z -1..5: front 1 row outside the curtain's field face, the body back into the ward. Symmetric about the line between x 7 and 8 (v2; v1 was 13 wide at x 1..13) |
| Body walls | 12 rows, y 0..11 (2 storeys) |
| Storeys / walking levels | 0 (gate passage and guard rooms), 6 (upper floor = the wall walk's level); roof deck at 12 |
| Slabs | 4..5 (the ceiling of the gate passage), 10..11 (the roof deck) |
| Flanking towers | 3 wide, x 2..4 and x 11..13, z -3..-1 (projecting 3 outside the field face, 2 in front of the body). Walls y 0..17, deck at 18: one storey above the body |
| Wall walk doors | both side walls (x 2, x 13) at z 1..2, y 6..8: the walk enters the upper floor |
| Gate passage | x 6..9 (4 wide, USER v2: centred between two blocks), y 0..3 (4 tall = the ground storey's clear rows), through z -1..5 |
| Arch (A) | jambs x 5 and 10 at y 1..4; head y 4 across x 6..9; tip pair at x 7..8, y 5; keystone pair (chiseled) at x 7..8, y 4; on both faces (z -1 and z 5) |
| Springers (B) | x 6 and 9 at y 3, on both faces |
| Portcullis | iron bars, raised: row y 3 at z 0 (x 6..9), plus x 7..8 y 3 on each face |
| Windows, storey 1 | front and back (z = -1, z = 5) at x 5 and 10 (over the jambs), rows 7..8, lintel 9 |
| Tower slits | each tower: front face (x 3 or x 12, z -3) and outer side face (x 2 or x 13, z -2), rows 1..2, 7..8, 13..14 |
| Machicolations (A) | corbel ring one block out: body at y 11, towers at y 17. Stone parapet one row above, merlons one row above that, counted from each corner so every edge is mirror-symmetric (2-wide merlon over the centre) |
| Roof | hipped slate roof inside the body parapet, over x 2..13, z 0..5, from y 12 |
| Banners | a pair over the gate, front and back (z -2, z 6), x 7 and 8, y 9 |

### Great hall (`kit.great_hall`)

Not in the first ward (v6, USER: "Skip the great hall in the first ward");
the vision's front-left slot holds `vision.FRONT_LEFT` instead.

| Item | Value |
|---|---|
| Footprint | 13 (x) x 8 (z), at x 1..13, z 1..8 |
| Walls | 12 rows, y 0..11: one double-height storey (AGREED) |
| Storeys / walking levels | 0 only. The hall is open to the roof. A gallery or loft would follow the standard: walking level 6, slab 4..5 |
| Bands (A) | sill band y 1, eaves band y 11 (the top wall row) |
| Tall windows | front and back (z = 1, z = 8) at x 3, 7, 11; glass y 2..8 (7 tall); surround (A) jambs x +-1 at y 2..8, head y 9 |
| Door | east gable x = 13 (or the west gable x = 1 with `door='-x'`, as in the ward), z 4..5 (2 wide), y 0..1, chiseled lintel at y 2, torches at z 3 and 6 |
| Gable windows | both gables (x = 1, x = 13), z 4..5, y 13..15, surround (A): jambs z 3 and 6, head y 16 |
| Buttresses | stone, at x 1, 5, 9, 13 on z 0 (front) and z 9 (back): y 0..7 with a stair cap at y 8 |
| Roof | steep slate gable, ridge along x, 1 eaves and 1 verge overhang, from y 12, ridge row y 19 |
| Chimneys | 2 stacks on the back slope at (x 5, z 7) and (x 10, z 7), up to 1 above the ridge, slab caps; the west stack is in line with the fire at x 5 |

### Curtain segment (`kit.curtain`), replaces the wall bay

One segment per wall-cell side, 16 long. Local u runs along the side (0..15),
d is the depth from the cell's outer edge into the ward; y relative to the
segment's g. Columns inside a tower or the gatehouse are left to that piece.

| Item | Value |
|---|---|
| Footprint | u 0..15, d 0..3 (4 thick, USER v5; outer face on the cell edge) |
| Body | solid, y 0..5; cobblestone foot on the field face (d 0, y 0) |
| Wall walk | walking level 6, 2 wide (d 1..2) |
| Inner railing | d 3, y 6: one stone-brick wall block per column along the city face (USER v5); left out only where an `'abut'` building opens onto the walk (walk door, the stable's open loft) |
| Parapet | field side d 0: y 6 all along, merlons at y 7 on even x (or even z on a left / right side) |
| Coping (A) | slabs on the merlons at y 8 and on the crenels at y 7 |
| Access | only through the towers' internal stairs (no stair on the curtain) |
| Foundation | own plinth from the terrain to y -1 in cobblestone (or cut down to y 0); batter on the field face: 1 out below y -4, 2 out below y -8 |
| Ends | always meet a tower or the gatehouse |

### Corner tower (`kit.corner_tower`)

| Item | Value |
|---|---|
| Footprint | 8 x 8 on the ward corner: **local -3..4** on both axes (3 rows project outward on both faces, row 4 stands 1 proud of the curtain's inner face) |
| Base level | the lower g of its two curtain segments |
| Walls | 2 storeys: y 0..11, deck at 12 (walls to g+11); 3 storeys (y 0..17, deck 18) where the two segments differ by 6 |
| Floors | 2-thick slabs at 4..5, 10..11 (deck) (and 16..17); ladder in an outer corner (internal stair), through every slab and the deck slab, so it comes out on the deck |
| Walk doors | 2 wide (d 1..2) x 3 high at each segment's g + 6, in the tower's inner wall where the curtain meets it (u 4, or u 11 at a cell side's end); the railing ends at the tower wall beside them |
| Ground door | **1 wide**, dark oak, in the inner corner block (u 4, d 4 of the lower segment's frame) at the base level, facing along that segment's lane; a 1-block passage through the proud wall row (u 3, d 4) leads to the landing; chiseled lintel at y 2; the spec's 3 clear in front of it (u 5..7, lane rows d 4..5) are cut to the base level. No lobby in the curtain |
| Base batter + base course (A) | accent stair ring one block out at y 0 (high side to the wall; left open in front of the ground door), accent full blocks in the wall's bottom row |
| Merlons | on the deck rim (corners solid, alternate blocks) with accent slab caps (A) |
| Banner | on the outermost face, 2 below the deck |

### Interval tower (`kit.interval_tower`): only when a side passes 48

Not in the 3 x 3 first ring (towers may be 48 apart). Use one on a side longer
than 48, never on a side planned to be pushed out.

| Item | Value |
|---|---|
| Footprint | 5 along the wall (local 14..15 of one cell + 0..2 of the next) x 7 deep (d -3..3: projects 3, inner face flush with the curtain's inner face) |
| Walls | y 0..11, deck at 12 (g+11 / g+12); one storey more (deck 18) where the curtain steps 6 across it, standing from the lower g |
| Floors | 2-thick slabs at 4..5 and 10..11 (and 16..17); ladder inside, through the deck slab to the deck |
| Walk doors (A surround) | 2 wide (d 1..2) x 3 high in both side faces at each segment's walk level; accent jamb at d 0 and accent head row over the door |
| Ground door (A surround) | 2 wide, centred on the inner face (u 15..16), y 0..1; accent jambs u 14 and 17 and head y 2 |
| String course (B) | the top wall row (deck level) all round |
| Merlons | plain stone with stone-brick slab caps |
| Banner | on the outer face, 2 below the deck |

### Chapel with octagonal bell tower (`kit.chapel`)

Not in the first ward (v6, USER: "Let's do enchantment tower instead of
chapel"): the enchanting tower, option J of the enchant-tower thread
(`enchant_tower_j.py`, notes `enchant_tower_notes.md` and
`enchant_tower_options.md`), stands in its place.

| Item | Value |
|---|---|
| Nave | 7 (x) x 12 (z), at x 1..7, z 3..14 |
| Nave walls | 6 rows, y 0..5 (one storey); open to the roof (no cap row) |
| Nave door | front gable z = 3, x 4 (1 wide), y 0..1, chiseled lintel at y 2 |
| Tower door | from the nave: z 4, through the nave's east wall (x 7) and the tower's west face (x 8), y 0..1; dark oak door in the tower face, chiseled lintel at y 2 |
| Nave windows | west wall x = 1 at z 6, 9, 12; east wall x = 7 at z 9, 12; glass y 2..4 |
| Rose windows | both gables (z 3, z 14): x 3..5 at y 7, x 4 at y 8 |
| Nave roof | steep slate gable, ridge along z, 1 eaves and 1 verge overhang, from y 6 |
| Bell tower | octagon 7 x 7 with chamfer 2, at x 8..14, z 1..7 (front right) |
| Tower walls | 18 rows, y 0..17 (3 storeys, AGREED) |
| Storeys / walking levels | 0, 6, 12 (the bell stage) |
| Slabs | 4..5, 10..11, and 16..17 (the deck under the spire) |
| Base course (A) | y 0..1 on the tower and the nave |
| Tower windows | front (x 11, z 1) and east (x 14, z 4): storey 1 at y 7..8. The ground storey's windows sit at y 2..3, one row above the standard, so that the 2-row base course stays whole |
| Bell stage | sill course (B) y 12; openings 1 wide, y 13..14, at the centre of the 4 straight faces (x 11 on z 1 and z 7; z 4 on x 8 and x 14); jambs (A) y 13..14; lintel course (A) y 15; top course (A) y 17 |
| Spire | slate eaves ring y 18, then 3 stages of 3 rows (5, 3 and 1 wide) y 19..27, chiseled finial at y 28, fence finial at y 29..30 |

### Stable, wall-attached lean-to (`rooms.stable_wall_a`, placed by `kit.wall_attached`)

Function-rooms thread, option A, chosen by the user (USER) ("The short tower
house connected to the outer wall. That could be a cool idea for how the
stable works as well."). Builder: `rooms.stable_wall_a` (`rooms.py`, merged
from the function-rooms branch); vision wrapper `vision.stable_canonical`;
programme and checks in the function-rooms `ROOMS.md` ("Wall-attached
stable"). Sizes are ESTIMATE.

| Item | Value |
|---|---|
| Placement | `'abut'` against one curtain's inner face (back wall = the curtain), on a side that will not be pushed out. v8: **a two-plot module** (usable 12 x 28), 8 deep from the curtain's inner face (module-local x 6..13), **26 long** (z 4..29 of its 32, clear of the corner tower's 2 x 2 notch and its door); the rest of its width (x 2..5) a horse run. v7: 30 long. v5 / v6: 34 long, from local u = CORNER_IN + WALL_GAP + 1 = 7, 8 deep (d 4..11), plus a 1-row eave |
| Level | g = the curtain's g (`walk_storey=1`), so the loft floor (g+6) is the walk |
| Ground storey | stone ward wall 6 high (g..g+5) with a base course; stone gable end walls up to the roof; smooth-stone floor |
| Stalls | v8: **5** (26 long: 24 inside = tack 4 + partition 1 + 5 x 3 + 4 dividers); v7: 6 (30 long); v5 / v6: 7 (34 long). Each 3 x 3 clear, in one row against the curtain: fence-gate front, hay bale and water-cauldron trough against the curtain, a lantern |
| Aisle | 3 wide along the ward wall; lanterns |
| Tack room | 4 x 3 at one end (plank walls, door): 2 chests, golden-carrot barrel, lectern, item frames; ladder up to the loft (closed loft: on the partition to stall 1, ix 3, iz 5, off the walk-side row) |
| Wagon doors | 2 in the ward wall, 3 fence gates wide, 3 high, feature-block lintel |
| Loft | 2-block slab at g+4..5, floor at g+6 **flush with the walk**; hay bales under the low eaves; 3 stripped-spruce posts on the walk edge |
| Loft, walk side (v6, USER: "I don't like the back of the stable being open") | `closed=True` (vision default): a stone-brick wall on the loft's walk-side row (canonical z D-1), 3 high (g+6..g+8) up to the roof's high edge, the 3 posts kept in it; **2 dark oak doors, 1 wide** (rooms ix 4 and 26 at 34 long; v8 refit ix 4 and 18: tack-room end and by the groom's room) from the walk into the loft. Before v6 the loft was open to the walk along its whole length (`closed=False`) |
| Groom's room | 4 x 3 in the loft at the other end (oak-plank walls, door): bed, chest, lantern |
| Roof | mono-pitch slate, 1 in 2, **top at g+9 = walk + 3** over the loft's walk edge, falling to the ward wall (eave row at g+5). **Exception** to the lean-to rule (USER-approved; see Layout) |
| Walk | unchanged: 2 wide, field parapet with merlons, 3 clear rows under the roof's high edge; it runs past the loft from corner tower to corner tower |
| Railing | the curtain's inner railing (d 3) stands along the whole stable except in front of the 2 loft doors (`rail_gap` = the 2 doors); open loft (`closed=False`): left out between the gable ends (`rail_gap=(1, W-2)`) |
| Ends | the stone gables stop 2 short of each corner tower's proud row: the towers' walk doors and ground-door lanes are not touched; the roof never meets a tower or the parapet |
| Refit | `rooms.stable_wall_a(..., x1=, stalls=, posts=, wagon=, loft_doors=, windows=, lights=)`; defaults are the 34-long, 7-stall range. v8: x1 = WS_X0 + 25, 5 stalls, posts ix 7 / 12 / 16, wagon doors ix 9..11 / 17..19, loft doors ix 4 / 18, groom's room ix 20..23 (ESTIMATE) |
| Vision | v8: front-right + middle-right plots, `'abut'` the right curtain: x 62..69, z 28..53, eave x 61, g 9 (loft and walk 15, roof top 18; loft wall x 69 with doors at z 34 and 48; railing x 70 out only there); horse run x 59..61 fenced at x 58 with 2 gates to the lane. v7: right-middle + right-back, 30 long. v6: x 60..67, z 31..64. `vision_stable.png` |

### Kitchen house, one plot (v9, `vision_modules.kitchen_house`)

Replaces the short tower house in the ward (USER). ESTIMATE sizes.

| Item | Value |
|---|---|
| Footprint | 12 (x) x 8 (z) at local x 2..13, z 2..9; yard z 10..13 |
| Builder | `rooms.kitchen` (function-rooms thread) on the kit shell; its own garden dropped |
| Storeys | one storey (6) + loft under a steep slate gable; ridge g+7 |
| Kitchen | smoker raised 1 (input chest on a hopper pointing down, fuel chest on a side hopper, output chest), prep counters, water-cauldron sink, long serving table + bench, food barrels, hearth (campfire under the chimney) |
| Loft | worker room (bed, chest), hay store; ladder from the kitchen |
| Accents | dark colourway: door surrounds + chimney cap = A (deepslate bricks), window sills = B (polished diorite) |
| Yard | herb beds (carrots, beetroot) behind a low oak hurdle, woodpile, chopping block, barrels, composter, rain cauldron; back door onto it |
| Vision | plot (1, 2): x 42..53, z 58..65, door on the front lane (x 50, z 58). `vision_kitchen.png` |

### Workshop over vault U, 12 x 12 (v9, `vision_modules.workshop12`)

| Item | Value |
|---|---|
| Footprint | 12 x 12, the whole usable area (local 2..13); vault 16 x 16 under the whole plot, down to g-9 |
| Builder | vault U (`workshop_vaults.py`) with its constants patched to 12 x 12; checks `WV.check_u` + footprint |
| Bank | 4 blast furnaces (z 8..11) and 4 deposit barrels, each reaching its copper chest (36 hoppers); deposit 1.1 moved to (3, 12) |
| Cellar stair | re-routed: along z 14 under the back border at g-3, then up through the back wall row, landing (7, 11) with a fence rail either side; the lane's ground stays whole |
| Look | blacksmith: anvil row (x 12, z 8..11), quench cauldron, brewing stand, barrel, forge hood and a 2 x 2 chimney stack |
| Garden / well | none (USER); the fountain plot is across the lane |
| Vision | plot (1, 1): x 42..53, z 42..53, double door on the front lane (x 47..48, z 42). `vision_front.png` |

### Stable range, 3 stalls + open paddock, 2 plots (v10, `vision_modules.stable_paddock`)

the user (USER): "Make the stable a little smaller, maybe 3 or 4 stalls, so
there is more open space for the horses too." and "for the stable I want
more open space. the stables can be relatively small."

| Item | Value |
|---|---|
| Plots | one 2-plot module (usable 12 x 28, module-local x 2..13, z 2..29, no seam inside): a compact range along the back edge, the rest one open paddock |
| Stable range | **12 x 5** (local x 2..13, z 25..29), single storey + hay loft (floor at g+3, 3 clear in the stalls); low slate gable along x (ridge g+7, top g+8), front eave 1 out over the stall gates, back eave flush (nothing over the lane); stone-brick end and back walls on a cobblestone base course, stone-brick gable triangles; open timber front (spruce log posts + lintel, plank loft front) |
| Stalls | **3** (USER: "3 or 4", "relatively small"), each **2 x 3 clear** (the Minecraft horse stall; a horse is 1.4 wide), in one row along the back wall; spruce fence dividers; each opens straight onto the paddock through **2 fence gates** (half-doors, 2 wide so a horse fits through); hay bale + water cauldron at the back, a small window, a hanging lantern. 2 horses stalled |
| Tack | tack bay 1 x 3 at the west end behind a plank partition: dark oak door onto the paddock, ladder up to the loft just inside, armour stand, chest + barrel |
| Loft | spruce plank floor over the stalls and tack bay, hay stacked along the back; hay door (fence gate, chiseled head) in the west gable onto the lane |
| Paddock | one open paddock **11 x 20 inside the fence** (x 3..13, z 5..24; 220 cells, 210 free at ground level), fenced on the front (z 4) and west (x 2); the right curtain closes the east side; runs right up to the stall gates. 2-wide gate in the west fence onto the lane (z 9..10, lanterns either side); water trough (3 cauldrons against the curtain side, x 13, z 14..16); covered hay rack on the front fence (3 hay, spruce posts, slab roof); 2 shade oaks (x 6, z 17 and x 10, z 9); worn coarse dirt in front of the stalls; 3 horses out. The v9 field shelter is gone (the range's eave and the trees give shade) |
| Corner tower | the front-right corner tower's door row (z 3) stays clear outside the fence |
| Walk link | none (not wall-attached) |
| Blocks | 374 (terrain and trees excluded; v9: 1,100): 82 stone bricks (all kinds), 20 cobblestone, 72 slate (60 stairs + 12 tiles), 22 spruce logs, 52 spruce planks, 22 smooth stone, 30 oak fence + 2 gates, 10 spruce fence + 7 gates, 6 cauldrons, 20 hay, 7 lanterns |
| Vision | plots (3, 0) + (3, 1): range x 74..85, z 49..53; paddock fence x 74..85, z 28..48. `vision_stable.png` |
| Settled ward | `wards/v10_ward.json` (Dec 2026): plots (0, 0) + (1, 0), the 1 x 2 row along the front curtain west of the gate court, the module turned a quarter turn anticlockwise (`"turn": 3`): range at the row's east end (x 49..53, z 26..37) backing onto the lane to the gate court, paddock gate onto the south lane, trough against the front curtain, the clear strip by the NW corner tower. The west / east / front words in the rows above are the module's own frame. `stable_spec.py`, `module_export.py stable` |

### Fountain plot, one plot (v9, `vision_modules.fountain_plot`)

| Item | Value |
|---|---|
| Basin | stone brick, 6 x 6 with cut corners (local 5..10), coping = accent A slab, water |
| Pedestal | 2 x 2, 3 high (chiseled top), upper bowl with an A-slab rim and water |
| Paving | stone bricks, a polished-andesite band round the basin |
| Dressing | stair benches on three sides facing the fountain, 2 x 2 raised flower beds in the corners, 4 lantern posts; front side open to the route |
| Vision | plot (2, 1), light colourway, between the gate court and the tall tower house. `vision_fountain.png` |

### Enchanting tower J at 11 x 11, one plot (v9, `enchant_tower_j11.py`)

| Item | Value |
|---|---|
| Footprint | 11 x 11 octagon (was 13 x 13), 9 x 9 inside; door posts make 11 x 12, inside the 12 x 12 usable |
| Builder | `enchant_tower_j11.load(11)` source-patches option J (TOWER 11, spire top stage trimmed) |
| Level 4 | enchanting table + 15 bookshelves in the 5 x 5 ring; ladder at (8, 11) outside the ring, all floors |
| Levels 1..3 | refurnished for 9 x 9: entrance + lodging, alchemy room, scriptorium |
| Height | 45 to the finial |
| Vision | plot (1, 3): octagon x 42..52, z 75..85. `vision_enchant.png` |

### Seam tower (v9, `vision.seam_tower`)

| Item | Value |
|---|---|
| When | a side longer than 48 between towers: centred on the middle seam crossing |
| Size | 4 wide along the wall (the 2 + 2 borders of the lane it closes), d -2..3 (projects 2 past the field face), 2 storeys, deck g+12 |
| Doors | ground door 2 wide at the end of the lane (A head); walk doors at g+6 with A surrounds; the walk runs through |
| Accents | door surrounds = A, deck string course = B |
| Vision | left, right and back middle seams (world 56). `vision_towers.png` |

### Bakery, one plot (Mason, `bakery/bakery.mason.yaml`)

A new building for the stone town, written in Mason's YAML form first
(no Python form); its `.mason` twin is written from it with
`python -m blockrender.mason to-mason`. Every size is an ESTIMATE (a
proposal for the user to review) but the catalog's plot, storey and
window standards. Built with `python -m blockrender.mason build
scenes/greymantle/bakery/bakery.mason.yaml`.

| Item | Value |
|---|---|
| Plot | one 16 x 16 plot, the gravel lane 2 wide round it, grass inside; y 0 the walking level |
| Shop | **7 x 6** at local x 2..8, z 5..10: one storey 4 clear (CLEAR) + a loft with a knee wall 2 high under a steep slate gable along x (ridge g+12); body stone bricks weathered on a cobblestone base course, spruce floors |
| Accents | light colourway: quoins = A (polished diorite), long and short in courses of 2; sills and lintels the theme's trim (polished diorite) |
| Openings | dark oak door at x 4 under a spruce door hood 3 wide, 2 deep on two posts; shop window 2 wide at x 6..7 and one in the west wall, 2 tall (WIN_H); a dormer over the front for the loft |
| Bakehouse | **5 x 6** at x 8..12 against the shop's east wall, front in line: one room 4 tall of bricks on a cobblestone foot, stone brick corners, stone brick floor, low hipped slate roof (ridge g+6); a doorway through the shared wall, a window to the street; a brick chimney stack 3 wide on its back wall to g+8, capped with stone brick slabs |
| Yard | barrels (flour) and hay (grain) 2 x 2 at x 11..12, z 2..3 before the bakehouse; a lantern post at x 7, z 1 by the dirt path to the shop door |
| Rooms (`furniture:`, `sign:`) | bakehouse: brick oven 3 x 2, 3 rows, across the back wall at the chimney's foot (x 9..11, z 8..9), a lit fire in its arched mouth, a dome of brick stairs, on polished andesite; a flour barrel with a lantern. Shop: window display of barrels with cakes (x 6..7, z 6), spruce counter 3 long with candles and a cake (x 4..6, z 8), flour barrel and crafting table behind, a lantern hanging from the loft floor. Loft: red bed, chest, a lantern on it, the ladder up in the back left corner. Outside: a spruce hanging sign on a fence bracket at x 8, a red banner on the bakehouse at x 11 |
| Not yet | a flour hoist |
| Renders | `out/bakery_mason_iso.png`, `_rear`, `_front`, `_section`, `_rooms`, `_rooms_bakehouse`, `_rooms_upstairs`, `_rooms_plan`; viewer and schematics in `out/bakery_mason_3d/` |

## Farm and pen modules (`farm_kit.py`, listed in `kit.modules()`)

Optional plots: six 16 x 16 modules, three multi-plot modules and the tree
farms (a 32 x 32 tree farm, 16 x 32 tree plots and a 16 x 16 logging-hut
plot; species groves outside the castle are a site option, not a module). Builders
take the same arguments as the castle builders, `(w, cx0, cz0, g, p)`, and
return the kit info keys (`at`, `accents`) plus a name, labels and mechanics.
Scenes: `farm_modules.py`, `tree_farms.py`; notes and block counts:
`farm_modules.md`. The
16 x 16 plot and the 32 x 16 / 32 x 32 footprints are USER. Everything else
is an ESTIMATE. As above, x and z are local to the module (0..15, or 0..31
on a multi-plot side) and y is relative to g.

### Shared rules for all farm modules

| Item | Value |
|---|---|
| Materials | the castle list: stone-brick body (weathered mix), cobblestone base, stone-brick stairs, slabs and walls, chiseled keystones, slate roofs, dark oak doors. Farm dressing is extra: oak fences and fence gates, hay, barrels, chests, composters, cauldrons, hoppers, ladders, oak slabs, beehives, a bee nest, campfires, candles, a honey block, flowers, lanterns, spruce planks (granary floor, hen-house floor) and spruce logs (hen-house stilts) |
| Style: accent A | ONLY on the caps of the 2 x 2 corner piers (A slab) and the two gate piers (A block), like the curtain keeps it to the coping |
| Style: accent B | none, except the grange windmill's top band |
| Colourways | as the castle. Neighbouring plots get different colourways |
| Ground | 2-thick ground slab: grass (or farmland, path, water) at y -1, dirt at y -2 |
| Enclosure | in the module's own edge rows (local 0 and 15 / 31), so two neighbours make a 2-thick seam. *Wall*: cobble y 0, stone y 1, stone-brick slab cap y 2 (`kit.barmkin(h=3)` with a cobble base row). *Fence* (pastures, chicken coop, bee garden, livestock yard): cobble sill y 0, oak fence y 1 (2.5 high, nothing jumps it), stone piers every 3 blocks (y 1..2, slab cap y 3) |
| Airlock (animal plots) | behind the main gate: a vestibule z 1..2 between fences at x 6 and x 9 (x 13 and x 18 on the livestock yard, 4 x 2), closed by inner oak fence gates at z 3 (x 7..8, or 15..16). Only one gate is open at a time |
| Corner shelter (pastures, pig pen) | 6 x 6 in the back-right corner, x 10..15, z 10..15, edge rows included. Back wall z 15 (x 10..13) and side wall x 15 (z 10..13): cobble y 0, stone y 1..3, built in place of the enclosure there; the 2 x 2 corner pier is its corner. Open on the -x and -z sides: oak-log post (10, 10) y 0..2, oak-log beams y 3 along z 10 and x 10. Slate gable along x from y 4 (eaves z 10 and z 15, no overhang), stone gable ends; it caps the corner pier. Hanging lantern inside |
| Corner piers | 2 x 2 at every corner: cobble y 0, stone y 1..3, accent-A slab cap y 4. No raw wall ends |
| Main gate | on the outward (front, z = 0) face at x 7..8 (x 15..16 on a 32-wide front). Piers at x 6 and 9 (14 and 17): cobble y 0, stone y 1..3, accent A y 4, lantern y 5. Leaves: oak fence gates at y 0; stair springers y 3, chiseled keystone pair y 4, slab y 5; path below |
| Seam slots | every other side, at local 7..8 of each 16 segment (and 23..24 on a 32 side): a cobblestone knock-out panel, y 0..1, between piers (local 6 and 9) that carry a chiseled marker at y 1 and a slab cap at y 3. To join a neighbour, knock out both panels; add a step if the datums differ |
| Nothing crosses a seam | a building whose back wall stands in the edge row has no roof overhang on that side; every block stays inside the module (checked by script) |
| Vertical standard | outbuildings (tool shed, corner shelters, honey hut, granary body): one ground storey of 4 clear rows, y 0..3, open to the roof, which starts at y 4. Raised hen house: stilts y 0..1, a 1-row spruce floor y 2 (walks at y 3), 4 wall rows y 3..6, roof from y 7. Barns, stable range, windmill: whole storeys of 6 rows; an upper floor is a 2-row slab at y 4..5 and walks at y 6. Windows 2 rows at floor + 1, + 2. Cart doors 4 tall (y 0..3), so they fit under a loft slab |
| Foundations | as the castle (`castle_site.py`): **plinth** (cobblestone down to the natural ground, buttresses at 3+) or **cut** pad. The whole module, multi-plot ones included, sits on one datum g. In the site view: sheep pasture cell (0, 0) g 7, crop farm (0, 1) g 11, cow pasture (0, 2) g 12, pig pen (0, 3) g 9, tithe barn cells (2..3, 0) g 7, all plinths |

### Crop farm, 16 x 16 (`crop`, `farm_kit.crop_farm`)

| Item | Value |
|---|---|
| Enclosure | wall; gate on the front at x 7..8; seam slots on the -x, +x and back sides |
| Beds | two 6 x 9 beds, x 1..6 and x 9..14, z 2..10, farmland at y -1. Water channels at x 3 and x 12 (every block within 4). Left: wheat z 2..6, carrots z 7..10. Right: potatoes z 2..6, beetroot z 7..10 |
| Paths | central x 7..8, z 1..14; cross path x 1..6, z 11 |
| Tool shed | x 9..13, z 11..14, walls y 0..3 (cobble base y 0), door on the -x face at (9, 12) with a chiseled lintel at y 2, window (11, 11) at y 1..2, slate gable along z from y 4, ridge y 7 |
| Dressing | 3 composters x 2..4 at z 12; hay and barrels at z 13; lantern posts at (6, 1), (9, 1), (6, 11) and on posts in both channels at z 6 |
| Minecraft mechanics | farmland hydrates within 4 of water; lanterns keep the light at 9+ for growth at night; composters turn surplus crops into bone meal; the wall and closed gates keep mobs from trampling the crops |

### Cow pasture, 16 x 16 (`cows`, `farm_kit.cow_pasture`)

| Item | Value |
|---|---|
| Enclosure | fence; gate on the front at x 7..8; seam slots at local 7..8 on the -x, +x and back sides; the corner shelter takes x 10..13 of the back edge row and z 10..13 of the +x edge row |
| Airlock | vestibule x 7..8, z 1..2 (path), fences x 6 and x 9, inner gates (7..8, 3) |
| Field | open grass, everything not listed here; 11 cows |
| Water | trough of 4 water cauldrons x 2..5 at z 12 |
| Shelter | corner byre (see shared rules); hay x 10..12 at z 14 (2 high at x 10..11), barrels (13, 14) and (14, 13), chest (14, 12) |
| Lights | lantern posts (4, 7) and (11, 6) |
| Minecraft mechanics | breed with wheat, milk with a bucket; the airlock keeps the herd in; lanterns stop mob spawns in the field |

### Sheep pasture, 16 x 16 (`sheep`, `farm_kit.sheep_pasture`)

| Item | Value |
|---|---|
| Enclosure, airlock, shelter | as the cow pasture |
| Field | all grass (no paths), 13 sheep (one black) |
| Shearing fold | x 1..4, z 5..8: fences z 4 and z 9 (x 1..5) and x 5 (z 5..8) with a gate at (5, 7) to the field. Chest (1, 5), barrel (1, 6), white wool (1, 8) 2 high and (2, 8) |
| Water | 4 water cauldrons x 2..5 at z 12 |
| Shelter stores | hay x 10..11 at z 14 (2 high at x 10), barrel (12, 14) |
| Lights | lantern posts (6, 10) and (11, 7) |
| Minecraft mechanics | sheep regrow wool by eating grass, so the field stays all grass; lead a sheep into the fold with wheat and shear it there; breed with wheat |

### Pig pen, 16 x 16 (`pigs`, `farm_kit.pig_pen`)

| Item | Value |
|---|---|
| Enclosure | wall (low stone wall); gate on the front at x 7..8; seam slots on the other sides; corner sty as the shared corner shelter |
| Airlock | as the cow pasture |
| Mud wallow | mud x 2..7, z 7..12 at y -1, water hole (4..5, 9) and (4, 10), mud spots (1, 9), (8, 10), (5, 13), trodden dirt round it |
| Feed trough | 3 composters x 11..13 at z 6 between stone-brick slabs at x 10 and x 14 |
| Water | 2 water cauldrons x 11..12 at z 9 |
| Sty stores | hay (10, 14), barrels (11..12, 14) and (11, 14) y 1, chest (14, 12) |
| Herd | 11 pigs |
| Minecraft mechanics | breed with carrots, potatoes or beetroot; the mud is decoration; the 2.5-high wall and the airlock keep them in |

### Chicken coop, 16 x 16 (`coop`, `farm_kit.chicken_coop`)

| Item | Value |
|---|---|
| Enclosure | fence (the whole plot is the run); gate and airlock as the cow pasture; seam slots on the other three sides |
| Hen house | raised, body x 9..13, z 9..13. Spruce-log stilts y 0..1 at x 9, 11, 13 by z 9, 11, 13 (not the centre) and a ladder post (10, 9). Spruce-plank floor y 2 (walks at y 3). Stone walls y 3..6, cobble base course y 3. Slate gable along x from y 7, overhang 1. Window on the -x face at z 10, y 4 |
| Ramp | 2 wide (z 11..12), oak slabs climbing +x from x 3 (bottom slab y 0) to x 8 (top slab y 2), half a block per step, spruce-fence trestles below; pop hole (9, 3, 11..12), 1 high |
| Keeper's access | ladder (10, 0..2, 8) on the post and the floor, dark oak door (10, 3..4, 9), chiseled lintel y 5 |
| Nest boxes | x 12..13 at z 8, projecting from the front: hoppers y 2 (hens sit on them), opening into the house at y 3, slab lids y 4, stone side walls x 11 and x 14; egg chests y 1 under the hoppers on cobble y 0. A hen on one nest, straw (hay) in the other |
| Run | gravel dust bath x 5..7, z 6..8; feeder composter (12, 3), barrel (13, 3); water cauldrons x 12..13 at z 5; lantern post (4, 8); 13 chickens |
| Minecraft mechanics | hens lay where they stand, so on the hoppers the eggs drop straight into the chests; slab steps are half a block, so chickens walk up; breed with seeds |

### Bees + flowers, 16 x 16 (`bees`, `farm_kit.bee_garden`)

| Item | Value |
|---|---|
| Enclosure | fence (so the beds show); gate on the front at x 7..8; seam slots on the other three sides. No airlock (no herd) |
| Paths | gravel x 7..8 (z 1..14), z 7..8 (x 1..14), and z 13 (x 1..6) in front of the hive row |
| Beds (two-row stripes) | front left x 1..6, z 1..6: red, orange, pink tulip. Front right x 9..14, z 1..6: white tulip, allium, oxeye daisy. Back left x 1..6, z 9..12: dandelion, cornflower. Blue orchid x 14, z 9..13; azure bluet and lily of the valley along z 14 (x 10..13); poppy between the back hives; lily of the valley (14, 7) |
| Hives | 6 beehives y 1 over campfires y 0 with a stone-brick slab hood y 2: (6, 6), (9, 6), (6, 9) facing the paths, and a row (1, 14), (3, 14), (5, 14) facing -z. Bee nest over a campfire at (14, 8) |
| Bench | oak stairs (6, 10..11), backs to -x, facing the main path |
| Honey + candle hut | x 10..13, z 9..13: stone walls y 0..3 (cobble base), slate gable along z from y 4, no overhang. Door on the -x face (10, 11), window (11, 9). At the door: barrels with candles (9, 9) and (9, 10), chest (9, 12), honey block (9, 13) |
| Other | lantern posts (6, 1), (9, 1); no trees |
| Minecraft mechanics | a campfire under a hive calms the bees, so you can take honey bottles and honeycomb (shears) safely; bees fly to flowers within about 22 blocks; honeycomb makes candles |

### Multi-plot modules: seam rules

- A multi-plot module is one build on one datum. There are **no seam walls
  inside it**. Buildings, paths and the main gate may stand on the internal
  seam lines.
- Its **outer** sides keep the 16 x 16 rules: the enclosure stands in the
  outer edge rows, each 16-block segment of a side keeps its own seam slot
  (local 7..8 and 23..24), and the 2 x 2 corner piers stand at the outer
  corners only.
- Where two of its plots meet on an outer side, a **2-wide seam pier** (local
  15..16: cobble y 0, stone y 1..2, slab cap y 3) marks the line. On the side
  with the main gate the gate itself takes the middle (x 15..16).
- Nothing overhangs the outer edge. Back walls in the edge row have no eaves
  on that side.

### Tithe barn + stable yard, 32 x 16 (`barn`, `farm_kit.tithe_barn`)

| Item | Value |
|---|---|
| Footprint | 32 (x) x 16 (z): two plots side by side, one datum |
| Enclosure | wall; main gate at x 15..16 on the front (on the internal seam line); seam slots at z 7..8 on the -x and +x sides; the back edge row is the barn and stable back walls (x 2..19, 21..29), so it has no slots; seam pier at x 15..16 is replaced by the gate on the front |
| Tithe barn | x 2..19, z 7..15 (back wall in the edge row). One storey: walls y 0..5, cobble base y 0, open to a 45-degree slate gable along x from y 6, ridge y 10, no overhang. Front buttresses every 4 (x 2, 6, 14, 18) at z 6, y 0..3, stair cap y 4. Ventilation slits y 2..3. Cart door x 9..12 at z 7, y 0..3: dark oak doors y 0..1, plank leaves y 2..3, stair springers and a chiseled keystone row at y 4 |
| Stable range | x 21..29, z 7..15. One storey: walls y 0..5, open to a slate gable from y 6, ridge y 10. Three 2-wide horse stalls x 22..23, 24..25, 26..27 with fence-gate fronts at z 7, path floors, hay and a water cauldron in each; fence dividers at x 24 and 26. Tack room x 28 with its own door at z 7 (chiseled lintel y 2) and barrels |
| Stable yard | path x 15..16, z 1..6 from the gate and x 9..28, z 5..6 along the fronts; cauldron trough (10..12, 3); hay and barrels; lantern posts (13, 4), (18, 4); a horse tied up |
| Accents | A: corner-pier caps and gate-pier caps only |
| Foundations | one plinth or cut pad under the whole 32 x 16 at one datum (site view: cells (2..3, 0), g 7, plinth) |
| Minecraft mechanics | horses are tamed and saddled; fence-gate stall fronts keep them in; hay bales breed and heal horses; the barn is bulk storage and a covered cart floor |

### Grange (manor farmstead), 32 x 32 (`grange`, `farm_kit.grange`)

| Item | Value |
|---|---|
| Footprint | 32 x 32: four plots, one datum |
| Enclosure | wall; main gate at x 15..16 on the front; seam slots at z 7..8 and 23..24 on the -x and +x sides and at x 7..8 on the back (x 12..29 of the back edge row is the great barn's back wall); seam piers at local 15..16 on the -x, +x and back sides |
| Fields | front left, two hydrated beds x 2..7 and x 8..13, z 2..13, water at x 4 and x 11: wheat z 2..7, carrots / potatoes z 8..13 |
| Granary | front right, x 20..28, z 3..9: stone-brick-wall staddles y 0 (every 2nd post), a 2-row spruce floor slab y 1..2 (walks at y 3), stone walls y 3..6 open to a slate gable (overhang 1) from y 7, ridge y 11. Door (24, 3) at y 3..4, chiseled lintel y 5; windows x 21 and 27 at y 4..5. Stone-stair flight x 21..23 at z 2 climbing +x to a cobble landing at (24, 2) |
| Paddock | x 21..29, z 12..20, fenced, gate at (21, 16) off the farmyard; cows and sheep, trough, hay |
| Farmyard | gravel x 11..20, z 15..21 with a covered well (`kit.well`) at x 14..16, z 17..19; path x 15..16 from the gate; hay, barrels, composters, lantern posts |
| Tower windmill | back left: octagon 7 x 7 (chamfer 2) at x 2..8, z 22..28. Two storeys: walls y 0..11 (cobble y 0), mill-floor slab y 4..5, cap deck y 10..11; accent **B** band on the top row y 11. Door (5, 22) y 0..1, chiseled lintel y 2; windows on the -x face at z 25, y 1..2 and 7..8. Slate cap: ring y 12, then 3 stages of 2 rows up to y 18, fence finial y 19. Sails on the front face (z 21): hub at x 5, y 9, four oak arms of 5 with wool cloth |
| Great barn | back right, x 12..29, z 23..31 (back wall in the edge row). Two storeys: walls y 0..11, hay-loft slab y 4..5 (walks at y 6), loft windows y 7..8; open to a slate gable from y 12, ridge y 16, no overhang. Front buttresses at x 12, 20, 24, 28 (z 22), y 0..9, stair cap y 10. Cart door x 15..18 at z 23, y 0..3 under the loft slab |
| Accents | A: corner-pier caps and gate-pier caps. B: the windmill's top band only |
| Foundations | one plinth or cut pad under the whole 32 x 32 at one datum |
| Minecraft mechanics | fields hydrated within 4; the windmill and granary are dressing and storage (vanilla has no milling); paddock gate off the farmyard; in the game the well should be a 2 x 2 pool for an infinite water source (drawn 1 x 1 here) |

### Livestock yard, 32 x 32 (`yard`, `farm_kit.livestock_yard`)

| Item | Value |
|---|---|
| Footprint | 32 x 32: four plots, one datum. Chosen over 32 x 16 because four herds need room: on 32 x 16 each paddock would be about 7 x 13 |
| Enclosure | fence; main gate at x 15..16 on the front; seam slots at local 7..8 and 23..24 on the -x and +x sides and 7..8 / 23..24 on the back; seam piers at local 15..16 on the -x and +x sides; the byre takes x 12..19 of the back edge row |
| Shared airlock | vestibule x 14..17, z 1..2 between the aisle fences, inner fence gates (15..16, 3) |
| Central aisle | x 14..17, z 1..22 (path); fences x 13 and x 18 with paddock gates at z 7 and z 19; dividers z 14 (x 1..12 and x 19..30) |
| Cows | front left x 1..12, z 1..13: 8 cows, 3 water cauldrons x 2..4 at z 12, hay (11..12, 2) |
| Pigs | front right x 19..30, z 1..13: 8 pigs, mud x 24..29, z 8..12 with water (26..27, 10), feed trough of 3 composters x 20..22 at z 6, 2 water cauldrons (29, 6..7) |
| Sheep | back left x 1..12, z 15..30 (x 1..11 beside the byre): 9 sheep (one black), all grass, 3 water cauldrons x 2..4 at z 28, hay (2..3, 15) |
| Chickens | back right x 19..30, z 15..30 (x 20..30 beside the byre): 10 chickens, raised hen house as the chicken-coop plot with its body at x 25..29, z 16..20 (ramp x 19..24 at z 18..19, nest boxes and ladder at z 15), water cauldrons (21..22, 16), feeder composter (23, 16) |
| Shared byre | x 12..19, z 23..31 (back wall in the edge row). One storey: walls y 0..5, cobble base y 0, slate gable along z from y 6 (gable faces the aisle), no overhang. Cart door x 14..17 at z 23, y 0..3; front buttress (12, 22). Fence-gate doors (12, 27) and (19, 27) into the sheep and chicken paddocks, chiseled lintel y 2. Hay x 13..14 and 17..18 at z 29..30 (2 high at x 13), barrels (18, 29..30) y 1 |
| Lights | lantern posts (4, 5), (8, 13), (26, 6), (5, 23) |
| Accents | A: corner-pier caps and gate-pier caps only |
| Minecraft mechanics | one airlock serves the whole yard: every paddock opens off the aisle, so a stray only reaches the aisle; one species per paddock; the byre is the shared shelter and hay store |

### Tree farms: shared rules (`farm_kit.py`, scene `tree_farms.py`)

| Item | Value |
|---|---|
| Growth rules (Bedrock, checked by script) | every sapling at light 9+ from a lantern within 5 steps (lanterns on 1 oak fence); nothing solid in the 3 x 3 column above a sapling up to 7 (oak), 8 (birch), 10 (spruce), 9 (cherry, dark oak) rows, open sky for giant spruce and jungle; 2 x 2 species as four saplings in a square on one level |
| Spacing | 1 x 1 species on a 4 grid (3 blocks between saplings), cherry on a 5 grid; 2 x 2 squares 4 blocks apart; canopies stay inside the plot (checked) |
| Drawn state | grown trees, cut stumps (bottom log left) and saplings mixed |
| Ground | grass, dirt paths, coarse dirt round the hut, podzol under giant spruce |
| Logging hut (`farm_kit.logging_hut`) | body 8 (x) x 6 (z): stone walls y 0..3, cobble base y 0, open to a slate gable along z from y 4 (overhang 1, ridge row y 8). Front (-z) open bay: stripped-oak posts at local 1 and 6 of the face, y 0..2, stripped-oak lintel y 3, bay 4 wide; front gable: stripped-oak beam y 4 and a 2-wide king post. Spruce-plank floor. Inside: crafting table, two double chests on the back wall, three barrels, hanging lantern. Dark oak doors (chiseled lintel y 2) on the other faces as needed |
| Hut dressing | log-pile woodpiles under the -x eaves, chopping block, stripped logs, sapling nursery (bench of top oak slabs with potted saplings: replanting stock that never grows), composter |
| New blocks | birch, dark oak, jungle and cherry logs; birch, spruce, dark oak and jungle leaves; six saplings; stripped oak and spruce logs; podzol; coarse dirt; crafting table; log pile; chopping block; flower pot |

### Tree farm, 32 x 32 (`trees`, `farm_kit.tree_farm`)

| Item | Value |
|---|---|
| Footprint | 32 x 32: four plots, one datum |
| Enclosure | wall; main gate at x 15..16 on the front; seam slots at local 7..8 and 23..24 on the -x, +x and back sides; seam piers at local 15..16 on those sides; no seam walls inside |
| Quadrants | one species each: oak front left, birch front right, spruce back left (8 spots each: trunks at x, z in {3, 7, 11}, mirrored, minus the corner by the hut), dark oak back right (2 x 2 squares at (26, 20), (20, 26), (26, 26)). Oak quadrant drawn just felled and replanted (harvest rotation) |
| Hut and yard | hut x 12..19, z 13..18 (doors -x (12, 15), +x (19, 15), back (15, 18)); coarse-dirt yard x 10..21, z 11..20; woodpiles x 11 at z 13..14 and 17..18, x 20 at z 17..18; chopping block (13, 11); nursery bench x 17..19, z 11 (oak, birch, spruce); composter (20, 11) |
| Paths | x 15..16 and z 15..16 from the yard to all four sides |
| Lanterns | low lanterns (5, 5), (9, 5), (5, 9), (9, 9) mirrored per 1 x 1 quadrant; (29, 21), (29, 26), (20, 29), (23, 23) for the dark oak; lantern posts (14, 1), (17, 1), (14, 30) |
| Accents | A: corner-pier caps and gate-pier caps only |

### Tree plot, 16 x 32 (`tree_oak`, `tree_birch`, `tree_spruce`, `tree_dark_oak`, `farm_kit.tree_plot`)

| Item | Value |
|---|---|
| Footprint | 16 (x) x 32 (z): two plots deep, one datum, one species |
| Enclosure | fence; gate at x 7..8 on the front; seam slots at z 7..8 and 23..24 on the -x and +x sides, 7..8 on the back; seam piers at z 15..16 on the sides |
| Paths | x 1..2 along the -x side, z 1..30; front strip x 1..8, z 1..2; cross lane z 7..8 (x 1..14) in line with the side slots |
| 1 x 1 species | trunks at x 4, 8, 12 by z 4, 11, 15, 19, 23, 27 (18 spots); low lanterns at x 6 and 10 on z 6, 13, 21, 29 |
| Dark oak | 2 x 2 squares at x 4 and 10 by z 3, 12, 18, 24 (8 squares); low lanterns (7, 3), (7, 12), (7, 18), (7, 24) |
| Dressing | chest (14, 1), composter (13, 1) |
| In a row | neighbours knock out the facing z 7..8 slots, so one lane runs through the row |

### Logging hut plot, 16 x 16 (`hut`, `farm_kit.hut_plot`)

The tree-farm hut concept. The lumber store is the standalone logging hut
(`LOGGING_HUT.md`, form `logging_hut`), with its storage in a basement reached
by stairs (USER, Dec 2026). It is a standalone 16 x 16 plot module, not in
ward 1, with no world site set. The basement is the stonemason-style storage vault
under the whole plot (USER, Dec 2026): 54 double chests and 7 copper golems,
with deposit barrels on the main level dropping into the copper chests.

| Item | Value |
|---|---|
| Use | the end of a row of tree plots (option B); its +x slot opens onto the first plot's lane |
| Enclosure | wall; gate at x 7..8 on the front; seam slots on the other sides |
| Hut | x 4..11, z 9..14, open bay on z 9 facing the lane, doors -x (4, 11) and +x (11, 11), window on the back |
| Yard | coarse dirt x 1..14, z 1..8; path x 7..8 from the gate; lane z 7..8 |
| Dressing | woodpile x 3, z 10..13, 3 high; log stacks x 11..13, z 1..3 (3 high, 2 at z 3); chopping block (10, 5), stripped logs (11..12, 5); nursery benches x 3..5 at z 3 and z 5 with all six species; composters (6, 3), (6, 5); chest (1, 1), barrel (2, 1); lantern posts (6, 2), (9, 2), (13, 12), (2, 12) |

### Species groves outside the castle (site option, `tree_farms.py`)

| Item | Value |
|---|---|
| Site | extended east from x 79 to x 139 with the same hill formula; groves of 16 x 20 outside every castle and farm cell |
| Groves | front row at the foot (z 4..23): birch x 79..94 (10), cherry x 99..114 (6), oak x 119..134 (10); back row on the lower east slope (z 30..49): dark oak x 79..94, giant spruce x 99..114, jungle x 119..134 (4 squares each) |
| Edge | cobblestone kerb with oak fence on top, stepping with the slope; 2-wide opening on the side facing the path between two marker posts (stone-brick wall y 0..1, species log y 2, lantern y 3); no gates |
| Path | dirt path from the foot of the castle ramp east along z 2..3, north at x 74..75, east along z 26..27 between the rows; spurs to the openings; lantern posts every 8 |
| Floors | grass; podzol in the giant spruce grove; coarse dirt patches in the dark oak grove; 2 x 2 squares levelled with dirt to their highest block |

## Ward 2: the logging ward (`scenes/jarngard/ward2/`, proposal, Dec 2026)

A 3 x 4 plot ward west of ward 1 on the same grid. It shares ward 1's west curtain, the
animal farm wall (USER). Builders: `scenes/jarngard/ward2/ward2_kit.py` (Järngård, the city built in this style), which also adds the acacia,
mangrove, pale oak and poplar species to `farm_kit.SPECIES` / `grow`.

| Item | Value |
|---|---|
| Grid | 3 x 4 plots, design x -24..23, z 24..87 = world X 2592..2639, Z -224..-161, Y 93 (PLAN) |
| Ring | new curtain (ward 1's buttressed spec) on the front, back and west sides; new NW / SW corner towers; seam tower on west seam 2; ward 1's west curtain and its NW / SW towers are the east side |
| Plots | row 0: oak, birch, cherry; row 1: acacia, logging hut, poplar; row 2: mangrove, empty (USER: for a future species), dark oak; row 3: pale oak, giant spruce, jungle |
| Plot fence | every plot (USER): one spruce fence ring at local 1 / 14 just inside the path, the middle 4 of each side (local 6..9) open with no gate; left out under curtains, towers, ward 1's plinth / buttresses and the 4-block apron in front of the mini gate |
| Groves | planting inside local 2..13; a 1-wide dirt-path cross walk joining the four openings; flush shroomlights in a fixed pattern per grid (5 pinwheel on the 4 grid, 2 on the 5 grid and mangrove, 4 beside the 2 x 2 squares), planned for light 11 |
| Planting | 1 x 1 on a 4 grid (oak, birch, poplar), 5 grid (cherry, acacia), 6 grid (mangrove); 2 x 2 squares at 4 and 10 (dark oak, pale oak, giant spruce, jungle) |
| Grounds | grass; podzol (giant spruce); pale moss (pale oak); mud (mangrove); coarse-dirt patches (acacia, dark oak) |
| Paths | 2 wide between plots (USER: each plot's local 0 and 15), all dirt path (USER); none along the curtains (the curtain covers the plot edge); the hut's gravel lane becomes dirt path and its paved apron coarse dirt (render-time override) |
| Light | no free-standing posts (USER): lanterns on the fence posts at the corners and every fence end (108), 37 flush shroomlights in the groves; lowest ground block light per plot 6..10 (mobs need 0); lowest at a sapling 11 (needs 9) |
| Mini gate | form B (USER) on ward 1's west curtain, seam 1, passage world X 2638..2641, Z -210..-207 |

## Standalone builds (outside the ward)

### Cliffside dock and boathouse (`scenes/greymantle/cliff-dock/`, branch `build/cliff-dock`)

Not part of the castle. On a small cliff in front of the castle, a little away.
greymantle style (castlekit roles, Canvas and parts). Cliff 7 high (USER); every
other size is an ESTIMATE (see `scenes/greymantle/cliff-dock/README.md` and the tagged
constants in `dock.py`).

| Item | Value |
|---|---|
| Site | water surface y=63 (parameter), clifftop y=70; x runs along the face, z into the cliff, z 0 = face |
| Stairway | open notch cut into the face, 2 wide, parapet wall on the face; 3 flights of 2 stairs, 2 landings of 2, rise 6, descends toward +x from x=11 to a 3-high foot tunnel (x 21..22) |
| Dock | spruce deck y=63 on piles; walkway 3 wide x 46 long along the cliff foot; **4 slips**, 3 wide x 9 long, between 5 finger piers 2 wide; mooring posts and lanterns; block-hull boats in slips 1 and 3 |
| Boathouse | 9 x 7 on the clifftop at the stair head: cobble + stone-brick base (3 rows), 2 timber rows, deepslate-tile gable roof (ridge y=79), door facing the stair head, 3-wide loading bay, hoist arm and chain over the cliff edge |
| Files | renders `out/cliff_dock_*.png`, `cliff_dock.litematic`, `.nbt` tiles, `cliff_dock_viewer.html`, 12810 blocks incl. cliff and water context |
| Ship options | design study, four original ships at the crane berth under the hoist (west walkway, x 0..22): A cutter 13 x 5, B cog 17 x 9, C longship 23 x 5, D three-masted carrack 27 x 9, and between C and D (the user's ask) E castled war galley 25 x 7 and F two-masted caravel 26 x 7, and the user's pick (F body, E sail) as G1 (one square sail) and G2 (two square sails); renders `out/ship_options_*.png`, one `ship_<k>.litematic` and viewer each (`ships.py`, `ship_options.py`, `export_ships.py`) |

### Lighthouse (`scenes/greymantle/lighthouse/`)

Not part of the castle. A proposal on a sea-cliff headland (the cliff dock's 7-high
cliff), greymantle style (castlekit roles, Canvas and parts). Every size is an
ESTIMATE (see `scenes/greymantle/lighthouse/README.md` and the tagged constants in
`lighthouse_kit.py`).

| Item | Value |
|---|---|
| Site | water surface y=63 (parameter, 2 deep), clifftop y=70; headland x -8..12 out to z -13 from the main face (z 0) |
| Tower | tall and skinny, round (Minecraft circles): stage 1 7 wide y 70..84 (cobblestone plinth and 9-wide skirt, deepslate-brick band y 79, diorite band y 84), ledge y 85, stage 2 5 wide y 85..98 (diorite band y 92), deepslate-brick sill y 99 (no gallery: the shaft runs straight into the lantern), glass lantern 5 wide y 100..103 (bare glass: no walkway, railing or fences), slim stepped deepslate-tile cap y 104..106, finial y 107 (top 38 above the clifftop) |
| Floors | store y 70, keeper's room y 75, watch room y 80 (on the 12 cells round the stair well), lantern room y 100 (no outside walkway) |
| Climb | newel stair, 3 x 3 well round a solid newel, 4 treads + 4 corner landings per turn (landings are top-half polished-andesite slabs, so 3.5 clear rows under each), 3 clear rows over every tread, 30 treads (7.5 turns) from the door level all the way up through a stairwell opening in the lantern floor to a top slab landing at walking y 100 (no ladder; 2 cells to stand on beside the lamp); lamp (2 sea lanterns) on a diorite pedestal on the newel, which rises through the opening |
| Cottage | 7 x 5 against the tower's east flat, stone walls, deepslate-tile gable (ridge y 76), chimney over a smoker hearth, door to the land and into the tower |
| Files | renders `out/lighthouse_*.png`, `lighthouse.litematic`, `lighthouse.nbt`, `lighthouse_viewer.html`, 10800 blocks incl. headland and sea context |

**Round-outline variant** (`lighthouse_round.py`, `build('round')`): the same
inside, stair, rooms, lamp, cottage and site; only the exterior changes.

| Item | Value |
|---|---|
| Outline | true Minecraft circles, a 3-block flat on each cardinal face: stage 1 9 wide (rows 3-7-7-9-9-9-7-7-3), stage 2 7 wide (rows 3-5-7-7-7-5-3), skirt 11 wide (rows 3-7-9-9-11-11-11-9-9-7-3) |
| Walls | filled solid from the circle to the base design's interior: 2 thick on every face, no cells meeting only at a corner; doors, windows and slits pass through both cells (glass or door in the outer cell, a deep reveal inside) |
| Lantern and cap | lantern 7 wide (rows 3-5-7-7-7-5-3), flush with the 7-wide shaft, an edge-joined ring of glass panes (no mullions); its floor gains a cell on each flat (6 cells to stand on); stepped round cap 7, 5, 3 wide y 104..106, finial y 107 (top y 108, as the base) |
| Cottage | moved 1 east (x 4..10) to meet the 9-wide base's east flat; door x 7 |
| Files | renders `out/lighthouse_round_*.png` (with a base-vs-round comparison sheet), `out/lighthouse_round/lighthouse_round.litematic`, `.nbt`, `_viewer.html`, 11460 blocks |

### Nether portal hall (`scenes/greymantle/nether-portal/`)

Not part of the castle ward; a module on one 16 x 16 plot (everything above ground
on the usable 12 x 12 inside the 2-block gravel lane, v4), separate from the lava
house's portal room variant. greymantle style (castlekit roles, Canvas and parts; the
vault is `parts.cellar`). Every size but the plot and the vault's extent (the
whole plot, stated by the user) is an ESTIMATE (see
`scenes/greymantle/nether-portal/README.md` and the tagged constants in
`nether_portal_kit.py`).

| Item | Value |
|---|---|
| Frame | plot x, z 0..15, front z 0; main floor walking level y 0 (floor blocks y -1); 2-block border (the walkway) round the usable x, z 2..13 (USER: the plot rules): dirt path on its outer block (x or z 0, 15; USER v5: paths 2 wide, 1 per plot), grass on the rest, crossed by the andesite door path |
| Hall | outer walls x 3..11, z 3..8 (9 x 6), walls y 0..6: cobblestone plinth y 0..1, diorite quoins, diorite band y 6; 45-degree deepslate-tile gable with the ridge along x, eaves y 7, ridge y 10, overhang 1; dark-oak door x 7 in diorite jambs under a gabled deepslate hood (z 2) on diorite corbels; windows y 2..3; cobbled apron x 2..12, z 2, lantern posts at its ends |
| Portal bay | outer walls x 4..10, z 8..12 (7 x 5), walls y 0..9 with a polished-blackstone-brick band y 9; 45-degree gable with the ridge along z, ridge y 14 (crosses the hall roof); purple-glass round window in each gable; lancets y 2..5; two-step buttresses on the sides (z 11, out to x 2 and 12), one-step either side of the portal (x 5, 9, z 13); diorite arch x 5..9 (head y 5) from the hall |
| Portal | obsidian frame 5 x 6 (14 obsidian, crying-obsidian corners decorative), portal 3 x 4, plane along x at z 11 against the bay's back wall, frame x 5..9, y 0..5 (bottom row in the dais); polished blackstone brick dais x 5..9, z 9..11 (one step, stairs at z 8); pointed polished-blackstone-brick arch (jambs x 4, 10 in the bay's side walls; gilded-blackstone key y 8); soul lanterns on the dais, a lantern on a chain |
| Stair | 6 polished diorite stairs along x 4, top tread z 5 (y -1, flush with the floor), bottom tread z 10 (y -6), landing z 11; 3 clear rows; wall rail along the opening, the hall's back wall over its far end; walled slot in the vault |
| Vault | under the whole plot (walls x 0..15, z 0..15, 14 x 14 inside; USER: whole chunk): walking level y -6 (floor y -7, slab y -8), 4 clear, ceiling y -2 under the path ring, grass and apron; eighteen double-chest pairs 2 high (six each on the front, right and back walls), corner overflow barrels; drop-off barrel, blast furnace, smithing table on the left wall at the stair foot; display island x 8..11, z 6..9 (netherrack, blackstone, magma, nether bricks; nether wart on soul sand; quartz, glowstone, basalt, shroomlight; ancient debris, netherite block, gilded blackstone, crying obsidian); a 3-thick wall beside the stair and two pillars under the hall's front wall |
| Files | renders `out/nether_portal_*.png`, `out/nether_portal_3d/nether_portal.litematic`, `.nbt`, `_viewer.html`, 2134 blocks (plot frame, paste corner Y 85; dig the whole plot out) |

### Tavern (`scenes/greymantle/tavern/`)

Not part of the castle. A proposal for a drinking and lodging house on **one
16 x 16 plot** (everything above grade on the usable 12 x 12 inside the 2-block
gravel lane, a small lawn left; USER), greymantle style (castlekit roles,
Canvas and parts). Every size apart from the plot rules is an ESTIMATE (see
`scenes/greymantle/tavern/README.md` and the tagged constants in
`tavern_kit.py`).

| Item | Value |
|---|---|
| Site | one plot x 0..15, z 0..15 (plot frame), pad y 92 (walking level y 93): grass on the usable x, z 2..13, gravel lane in the border; 50 of the 144 usable cells open lawn (front lawn z 2..4 with the path and lantern posts, 1-wide grass strips west, east and back) |
| Stone storey | 10 x 8 (x 3..12, z 5..12), y 93..97: cobblestone plinth, stone bricks, diorite band y 97; spruce floor y 92; front door x 7 |
| Cellar | under the stone storey only (not the lawn or lane), walking y 88 (smooth stone y 87), 4 clear rows; barrel racks 2 high with slab shelves round the walls and down the middle (36 barrels), chests |
| Taproom and bar | two tables with benches and candles, hearth (campfire) in the west wall (z 9) with a mantel; stripped-spruce counter x 9, z 6..8 with two stools; back bar along the east wall (x 11): barrels, brewing stand, cauldron, smoker |
| Upper storey | jettied 1 out at the front (z 4..12) on dark-oak corbels, back wall flush, y 99..102: dark-oak frame, calcite infill; three guest rooms A, B, C (2 x 4 each, z 5..8) with a bed, chest and candle, off a 1-wide corridor (z 10); the landing and stairwell along the back wall |
| Roof and chimney | 45-degree deepslate-tile gable, ridge along x y 108, eaves at the plate y 103 (z 3 and 13), verges x 2 and 13; stone chimney outside the west wall (x 2) to y 109, campfire on top y 110 |
| Stairs | one 1-wide strip z 11: 6 spruce treads up (x 10..5) to the landing x 4 at y 99; 4 stone-brick treads down from the same landing cell (x 5..8) to the cellar under the up flight; 3 clear rows over every tread |
| Entrance | lantern hung under the jetty over the door, spruce hanging sign on a fence arm (x 8) over the path, lantern posts at the lane edge |
| Files | renders `out/tavern_*.png`, `tavern.litematic`, `tavern.nbt`, `tavern_viewer.html`; plot frame, box 16 x 24 x 16, 1358 blocks incl. the pad and lane; paste corner = plot corner X, Y 87, plot corner Z |

### Apothecary (`scenes/greymantle/apothecary/`)

Not part of the castle. A proposal for an oast house for brewing on **one
16 x 16 plot** (everything above grade on the usable 12 x 12 inside the 2-block
lane border, grass left round it; USER: a Realm at 4-chunk simulation
distance), greymantle style (castlekit roles, Canvas and parts, the dark
colourway), designed to read apart from the tavern: a round kiln with a cone
and a low hipped range instead of a jettied, gabled block. Sizes are ESTIMATES
except the plot rules (see `scenes/greymantle/apothecary/README.md` and the
tagged constants in `apothecary_kit.py`); the one bed beside the brewing stand
is from the issue.

| Item | Value |
|---|---|
| Plot | plot frame x, z 0..15; gravel lane x or z 0..1 and 14..15; usable x, z 2..13 (grass pad Y 92, walking level Y 93); 40 of the 144 usable cells left as grass |
| Shop range | 7 x 5 (x 3..9, z 3..7), one storey y 93..97: cobblestone plinth, rubble mix (cobblestone, stone, andesite, mossy stone bricks, stone bricks), polished-andesite quoins and window surrounds; spruce floor y 92 and ceiling y 98; its back wall at x 8..9 is the drum's front wall |
| Range roof | hipped, deepslate-tile slabs and tiles, half a block up per ring from the eaves (x 2..10, z 2..8, y 98) to the ridge (top y 100); no gable |
| Door hood | x 5..7, z 2: tile slabs y 96 on polished-andesite brackets, hanging sign under it, pots either side; soul lantern under the eaves |
| Shop | display ledge with a potion frame in the front window (x 8), polished-andesite counter x 8, z 5, potion shelves set into the east wall (x 9, z 5..6) and the back wall (x 7, z 7); lantern and herbs from the ceiling |
| Cleric's corner | x 4..5, z 5..6 under an arch of upside-down stairs across its front (x 4..5, z 4, y 95); bed x 4, z 5..6; brewing stand x 5, z 6 touching the bed's head (the only one); candle on a stone bracket y 96 |
| Kiln drum | 7-wide circle (3-5-7-7-7-5-3) centred x 9, z 10 (x 6..12, z 7..13), y 93..102: stone bricks on a cobblestone plinth, deepslate-brick bands y 97 and 102; doorway from the range at x 8, z 7; purple-glass oculus on the east face y 99..101 |
| Stillroom | y 93..96, smooth-stone floor: sunken campfire at the centre ringed by four cauldrons, copper still (copper block, cut-copper cap) under the stair head, piped out through the east wall to a drip cauldron at x 13, z 11; stone corbels round the wall |
| Drying floor | slats y 97 (spruce trapdoors and slabs in alternate rows), copper grate over the fire; three spruce beams y 102 hung with herb bundles; barrels, chest, cobwebs, soul lantern |
| Stair | curved, 5 spruce treads round the front-east of the drum wall, y 93..97, barrels under the higher treads; 3 clear rows over every tread |
| Cone and cowl | y 103..106, flush with the drum: circles 7 (one row), 5 (two rows), 3 (one row), hollow, deepslate tiles and tile stairs; calcite cowl y 107..108, vent to the east; spruce vane y 109..110 |
| Garden | back-west, x 2..6, z 7..13, wall 2 high on x 2 and z 13: glass cold frame on the range (mushrooms on podzol), sweet berries, nether wart on soul sand x 3..4 z 11..12, path, composter, rain cauldron |
| Grass | front strip z 2, west strip x 2, east lawn x 10..13 with a soul lantern post, round the kiln's foot with five flowers |
| Files | renders `out/apothecary_*.png` (incl. `apothecary_vs_tavern.png`), `apothecary.litematic`, `apothecary.nbt`, `apothecary_viewer.html`; plot frame, box 16 x 20 x 16, 814 blocks incl. the pad and lane (plus 4 item frames); paste corner = plot corner X, Y 91, plot corner Z |

### Butcher (`scenes/greymantle/butcher/`)

Not part of the castle ward. A proposal for the butcher villager's job site
(the smoker is the workstation) on **one 16 x 16 plot** (everything above
grade on the usable 12 x 12 inside the 2-block lane border), greymantle style
(castlekit roles and Canvas, the light colourway), in the plot frame like the
apothecary. No plot is planned for it on the ward map; the free plot (2, 1),
chunk 167,-13, is the candidate if it goes in ward 1. Sizes are CHOSEN or
ESTIMATES except the plot rules (see `scenes/greymantle/butcher/README.md` and
the tagged constants in `butcher_kit.py`).

| Item | Value |
|---|---|
| Plot | plot frame x, z 0..15; gravel lane x or z 0..1 and 14..15; usable x, z 2..13 (grass pad Y 92, walking level Y 93); 24 usable cells left as grass |
| Shop | 7 x 7 (x 2..8, z 3..9), walls y 93..99 in stone bricks on a cobblestone plinth, polished-diorite band y 97, dark-oak bressummer y 96; smooth-stone floor y 92, dark-oak loft floor y 97; its east wall shared with the smokehouse |
| Shop roof | front gable, 45 degrees, deepslate-tile stairs from the eaves (y 100) to a ridge over x 5 (y 103), one block past both gables (z 2..10); hoist beam (dark-oak log) through the front gable at y 102 with a carcass on a chain over the loft window |
| Shop front | door x 3; open window x 5..7, y 94..95 over a dark-oak stall board (z 2); pentice of tile slabs y 96 over x 2..8 on two brackets; meat on chains over the board's ends; hanging sign x 4; raw meat in a frame on the board |
| Shop inside | cutting bench x 5..6, z 5 with two sides of meat on chains over it; two chopping blocks (stripped oak, x 5..6, z 7) with cleavers; two cleavers and a knife in frames on the east wall; doorway to the smokehouse x 8, z 7 |
| Stairs | loft stair: 5 dark-oak treads along z 8, x 7 (y 93) to x 3 (y 97), barrels under; cellar stair: 3 stone-brick treads along x 3, z 5..7 (y 91..89), a railing on x 4; 3 clear rows over every tread |
| Loft | walking y 98, knee walls y 98..99: the butcher's bed (the only one) x 7, z 4..5; chests, a barrel; railing round the opening; gable windows; lantern from the ridge |
| Cold store | cellar under the shop, x 3..7, z 4..8, walking y 89 (3 rows): a wall of packed ice x 7, z 4..7; meat on chains over blue ice (x 5 z 5, x 6 z 6); barrels and chests; a soul lantern |
| Smokehouse | 5 x 7 (x 8..12, z 3..9), walls y 93..99 rubble mix with a deepslate-brick top band; hipped tile roof, ridge y 102; the valley to the shop roof closed at x 9, y 100 |
| Smoker | the job block, the only one: (9, 94, 5), raised one, face into the room; input chest y 96 on a hopper DOWN into its top; fuel chest on a hopper into its side (z 6); a hopper under it into the output chest (z 4) |
| Hearth and chimney | campfire on a hay bale (signal fire) in a firebox in the east wall (12, 93, 7) under a hood of upside-down stairs (x 11, y 95); flue open to the sky in a chimney breast (x 13) and a 3 x 3 stack to y 104 |
| Curing racks | dark-oak beams y 98 at z 5 and z 8, two sides of meat on chains under each (y 96) |
| Yard | x 2..13, z 10..13, wall 2 high on x 2, x 13 and z 13; double spruce gate x 6..7 onto the back lane; woodpile, chopping block, hay, a stone water trough, a lantern on the gate wall |
| Files | renders `out/butcher_*.png` (incl. `butcher_vs_apothecary.png`), `out/butcher/butcher.litematic`, `.nbt`, `_viewer.html`, placement note; plot frame, box 16 x 17 x 16, 972 blocks incl. the pad and lane (plus 8 item frames by hand); paste corner = plot corner X, Y 88, plot corner Z |

### Bank (`scenes/greymantle/bank/`)

Not part of the castle. A proposal for a bank in two sizes, greymantle style
(castlekit roles, Canvas and parts, the light colourway): "high value items in
some type of secure vault maybe higher up. Lesser valuables and storage below
it" and, for the bigger bank, "a big imposing structure. Strong looking ...
more tall, rectangular style. Pillars and towers" (USER). The small bank fits
one plot; the large bank two whole plots side by side (the two-plot module
rule above; chosen over 2 x 2 for the Realm's 4-chunk simulation distance and
the 28-block frontage, at the cost of a 12-block depth). Sizes are ESTIMATES
except the plot rules (see `scenes/greymantle/bank/README.md` and the tagged
constants in `bank_small_kit.py` and `bank_large_kit.py`).

| Item | Small bank (one plot) | Large bank (two plots) |
|---|---|---|
| Plot | x, z 0..15; usable x, z 2..13 | x 0..31, z 0..15 (west plot x 0..15); usable x 2..29, z 2..13; no seam inside |
| Massing | block 10 x 10 (walls x 3..12, z 3..12) on a deepslate-brick plinth; 3 x 3 corner towers to Y 116, merlons Y 117 | block walls x 3..28, z 4..12; 5 x 5 corner towers to Y 124, merlons Y 125; attic block x 11..20 to Y 121; buttresses on the back |
| Front | two polished-diorite columns (x 6, 9) two storeys high under an entablature, steps x 5..10 | six columns (x 8..23, every 3) under an entablature, steps between them |
| Ground floor Y 94 | banking hall; trading desk (screen x 4..6, z 4..9): 2 villager tellers (lectern, smithing table) behind a lintel rail; display cases x 11; stair 6 treads x 5..10 along z 11 | hall x 7..24, z 5..11, six rows high; trading desk (screen x 9..22, z 9..11): 6 tellers (lectern, blast furnace, smithing table, grindstone, brewing stand, cartography table); display cases along z 5; spiral stair in the back-west tower |
| First floor | Y 100: chests and barrels along the front wall, shulker boxes and barrels on the east; counting room table x 6..8, z 6..7 | Y 102: counting room x 7..12 behind a wall and door at x 13; storage rows and a chest island; tower stores |
| Vault | Y 106: antechamber; vault wall along z 8, door pier x 8; bullion two high, netherite and debris, shulker boxes, ender chest, beacon; frames | Y 108: 2-thick vault wall x 9..10, door pier z 8 in a recess; bullion along z 5, display island, chests; netherite and shulker tower rooms; guard room |
| Strongroom | none | attic Y 114, up a 6-tread stair inside the vault: beacon on a 3 x 3 mixed base, frames, armour stand, chests |
| Vault door | two iron doors either side of an iron-block pier; lever on the pier's outside face (the lock), stone button inside | the same |
| Files | renders `out/bank_small_*.png`, `out/bank/bank_small/` (`.litematic`, `.nbt`, viewer, placement); box 16 x 27 x 16, 2247 blocks incl. the pad and lane (plus 2 villagers, 21 item frames) | renders `out/bank_large_*.png`, `out/bank/bank_large/`; box 32 x 35 x 16, 6337 blocks (plus 6 villagers, 77 item frames, 2 armour stands) |
| Paste corner | plot corner X, Y 92, plot corner Z | west plot corner X, Y 92, plot corner Z |

The comparison at the same scale is `out/bank_small_vs_large.png`.

### Apiary (`scenes/greymantle/apiary/`)

A proposal for a beekeeper's yard on one plot, greymantle style (castlekit roles
and Canvas). The hive stack (campfire, carpet on it, hive on the carpet) and the
flowers round the hives are the user's, and so (review, Dec 2026) are the 2 x 8
hives under a double-sided tile gable and the lean-to's roof flipped tall to
the front. A later review ("Apiary is too big. The log posts and fence mean
we can't walk around it now.") removed the fence and opened a walk loop; the
next ("I liked the fence. I want the building smaller. Have the fence hit the
shed, not surround it. The honeycomb building itself could be connected to
the fence.") brought the fence and gate back, running into the lean-to's
front corners, and shrank the hive shelter to the hives and the walk round
them; the latest ("Keep the building. Just reduce the hive count by a few.")
kept that building and cut the hives to 2 x 6, narrowing it to match; the
next ("Move x4z4 to x5z4 ... I wanted to see the whole behive moved one block
over") moved the whole building one block east; the next ("Shrink the small
back shed 1 block shorter", "4 high instead of 5 at the front") lowered the
apiary shed one block; every
other size is an ESTIMATE (see
`scenes/greymantle/apiary/README.md` and the tagged constants in `apiary.py`).

| Item | Value |
|---|---|
| Frame | plot x, z 0..15, front (gate, north) z 0; gravel lane x, z 0..1 and 14..15, usable 2..13; walking level y 0 = world Y 93 (ground y -1 = Y 92) |
| Hives | twelve beehives (2 x 6, reduced from 2 x 8), x 6..11 in two back-to-back rows: z 6 faces north, z 7 faces south; each column campfire y 0 (lit), yellow carpet y 1, hive y 2 (2 above the fire; Minecraft calms a hive up to 5 above) |
| Honeycomb building (hive shelter) | moved one block east (USER); four posts at the corners, x 5, 12 on the eave lines z 4, 9 (stone-brick pier y 0, spruce logs y 1..3), a flower bed (x 3..4) between them and the west fence, the east posts and end walk right beside the east fence (x 13); dark-oak beam ring y 4; double-sided deepslate-tile stair gable x 5..12, z 4..9 (48 cells, no overhang; eaves y 5, ridge y 7 over z 6..7), open sides and gable ends; four lanterns hung under the ridge over the end hives (x 6, 11) |
| Walk round the hives | dirt-path ring under the shelter: keeper's walks z 5 and z 8 (x 6..11) joined by the gable ends x 5 and x 12 (z 5..8; 4 clear rows under the end beams); no post on it; joined to the gate path (x 7) and, at x 7, z 9, to the path along z 10 to the lean-to |
| Fence and gate | spruce fence on the front (z 2) and sides (x 2, 13), back line z 11 from x 13 to x 7; the west side and the back line stop against the lean-to's west and east walls (it is not fenced round); spruce gate x 7, z 2 between lantern posts x 6, 8; a third lantern post on the back-right corner (13, 11); fenced yard 12 x 10 |
| Walk round the outside | the gravel lane, all round the plot, past the fence and the lean-to's outer walls |
| Planting | tall flowers: lilac (3, 3), peony (12, 3), rose bush (12, 10), peony in the back bed (13, 13); flowering azaleas at x 6 and 8 inside the gate; every other free grass cell a flower, two of a kind: all twelve kinds inside the fence (dandelion, poppy, cornflower, allium, azure bluet, oxeye daisy, four tulips, lily of the valley, torchflower), and a back bed outside it beside the lean-to (x 7..13, z 12..13); 45 short flowers |
| Apiary shed (lean-to) | x 2..6, z 11..13 in the back-left corner: stone-brick back and side walls on a cobblestone row, open front facing the yard, spruce stair roof tall at the front: y 4 over the open front (z 11, 4 clear; USER: "Shrink the small back shed 1 block shorter", "4 high instead of 5 at the front") falling to y 2 over the back wall (z 13, 2 high); water cauldron, chest, two barrels, honey block, spruce-stair bench, hanging lantern |
| Site | not chosen yet (USER, Dec 2026); fits any 16 x 16 ward plot (ground Y 92, walking level Y 93, entrance on the plot's north/lane side); the 3D files are in the plot frame, paste corner = the plot's north-west corner X, Y 92, Z once a site is picked |
| Files | renders `out/apiary_*.png`, `out/apiary_3d/apiary.litematic`, `.nbt`, `.obj`/`.mtl`, `_viewer.html`, placement note; 526 blocks incl. the ground |

### Barracks (`scenes/greymantle/barracks/`)

Not part of the castle ward. A proposal for the garrison's quarters on **two
whole 16 x 16 plots side by side** (everything above grade on the usable
28 x 12 inside the 2-block lane), greymantle style (castlekit roles and
Canvas, the light colourway). It re-purposes the stepped-terrace massing of
the terrace bank concept, which the user rejected as a bank ("Those are cool
but don't look like banks. The strongbox could be an armory or something
though."); the armory and smithy already make and store the weapons, so the
summit block is the garrison's own kit room. Sizes are carried from that
concept or are ESTIMATES, except the plot rules (see
`scenes/greymantle/barracks/README.md` and the tagged constants in
`barracks_kit.py`).

| Item | Value |
|---|---|
| Frame | plot frame x 0..31, z 0..15 from the west plot's north-west corner; gravel lane in the 2-block border, usable x 2..29, z 2..13; walking level Y 93, the mess hall Y 94 a step up |
| Massing | battered deepslate-brick base x 2..29, z 2..13 (Y 93..95); tier 1 x 3..28, z 3..12 to Y 101, crenellated parapet Y 102..103; tier 2 x 7..24, z 4..12, Y 102..107, parapet Y 108..109; kit block x 10..21, z 5..12, deepslate walls two thick, iron bands Y 109 and 112, iron corner straps, lid Y 113..114, watch parapet Y 115..116 |
| Exterior | arrow slits (1 wide, andesite lintels) front, back and west end; diorite portal with a red banner either side; red banners on the kit block; standing banners on the terraces and the watch platform |
| Mess hall (Y 94) | guard post inside the door (armour stand, duty roster lectern, arrows, screen) and a weapon rack of frames; two long spruce tables x 15..24 at z 6 and 9 with dark-oak benches both sides, candles, bread and drink in frames; hearth in the east end (two campfires, hood, flue to a chimney on terrace 1); cook's corner on the west wall (crafting table, two smokers, cauldron, barrels); flight A along the back |
| Bunk tier (Y 102) | sergeant's room x 8..11 (bed and footlocker, desk with a map and orders, muster book, bookshelves); bunk room x 13..23: ten red beds in two rows (heads to the front and back walls), a footlocker chest at each foot, keepsakes in frames, barrels, an armour stand; flight B on a solid spine between them |
| Kit room (Y 108) | antechamber with the kit register; lever-locked kit door (two iron doors either side of an iron pier, lever on the antechamber side, button inside); three armour stands with shields over them, a weapon rack of item frames over chests of arrows, fletching table, grindstone, anvil, a fourth stand |
| Terraces and watch | terrace 1 (Y 102) at each end: hay-bale archery butts (west), the chimney (east); terrace 2 (Y 108); external stairs from 1 to 2 at each end; a ladder on the kit block's east face to the watch platform (Y 115) through a gap in its parapet |
| Site | not chosen yet; 3D files in the plot frame, paste corner = the west plot's north-west corner X, Y 92, Z |
| Files | renders `out/barracks_*.png`, `out/barracks/barracks.litematic`, `.nbt`, `_viewer.html`, placement note; 3451 blocks incl. the pad and lane (36 item frames and 6 armour stands placed by hand) |

### Windmill (`scenes/greymantle/windmill/`)

Not part of the castle ward. A proposal for a slender tower mill on a low
storage base on **one whole 16 x 16 plot**, to stand beside the food farm,
greymantle style (castlekit roles and Canvas, the light colourway). The
mill stands in the middle of the usable 12 x 12 with open grass all round;
only the sails sweep over the lane, at Y 108 and above. Every size is an
ESTIMATE except the plot rules (see `scenes/greymantle/windmill/README.md`
and the tagged constants in `windmill_kit.py`). The tower is the grange's
tower windmill's width (an octagon 7 x 7) but twice as tall, with its own
interior; redesigned after review from an 11-across drum that held the
grain store, then (second review) the side granary folded into a low base
round the tower's foot for more green space.

| Item | Value |
|---|---|
| Frame | plot frame x 0..15, z 0..15 from the plot's north-west corner; gravel lane in the 2-block border, usable x 2..13, z 2..13; walking level Y 93 on the grass, the base's floor Y 94 a step up; 73 of the 144 usable cells open grass (71 built on) |
| Base | octagon round x 7, z 7 (chamfer 2): x 3..11, z 3..11, one storey; floor Y 93, cobblestone walls Y 93..96, deepslate-tile roof ring: stairs on the wall Y 97 (full tiles on the chamfers), stairs round the tower's foot Y 98; front door (7, 3) and farm door (11, 7) with steps (7, 2) and (12, 7); windows (3, 7) and (7, 11) |
| Base store (Y 94) | hay bales 2 high (4, 8), (4, 9), (5, 10), (6, 10); grain barrels 2 high (4, 5), (4, 6), (8, 10), (9, 10); meal sacks (10, 8), (10, 9); store barrels (5, 4), (6, 4); chests (8, 4), (9, 4), (10, 5), (10, 6); a sack on the hoist chain (6, 6); ladder A (7, 9) on a dark-oak post (7, 10) |
| Tower | octagon round x 7, z 7 (chamfer 1) rising out of the base roof: x 4..10, z 4..10, stone brick Y 99..103, sloped course Y 104; x 5..9, z 5..9, stone brick Y 104..109, polished-andesite band Y 110, dark-oak curb Y 111; floors Y 98..99, 104..105, 110..111 |
| Cap | dark-oak walls x 5..9, z 5..10, Y 112..114, corner posts, a pane each side; deepslate-tile gable roof along z, eaves Y 114, ridge slab Y 117, 1 over at the back |
| Sails | windshaft Y 114 from the hub (7, 114, 3) to the cap's back wall; four spruce-log stocks 6 long, white-wool cloth 2 wide (z 4) behind a spruce-fence lattice (z 3), a pinwheel turning anticlockwise from the front; sweep x 1..13, Y 108..120 (lowest tip 15 above the ground, 10 above the base roof) |
| Milling floor (Y 100) | one pair of millstones (smooth stone + slab runner) at (7, 6) under a hopper chute Y 102..105; meal barrel; upright shaft (7, 7) with spur wheel; grindstone; ladder B on a post |
| Bin floor (Y 106) | the grain bin over the chute; ladder C |
| Cap floor (Y 112) | brake wheel on the windshaft (z 9); wallower; the hoist head, its chain from the roof to the base |
| Site | not chosen yet; 3D files in the plot frame, paste corner = the plot's north-west corner X, Y 92, Z; farm door east (mirror for a farm to the west) |
| Files | renders `out/windmill_*.png`, `out/windmill/windmill.litematic`, `.nbt`, `_viewer.html`, placement note; 1039 blocks incl. the pad and lane |

## Not in this round

- Interiors are designed in the interiors thread. The slab rows above are
  built solid in stone bricks inside the shells so that the shells and the
  block counts match the standard. Stairs, hatches and fireplaces still have
  to be cut into them.
- The hall and nave roofs are open inside and have no garret slab.
