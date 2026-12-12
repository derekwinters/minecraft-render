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

## Layout: one walled ward (v5)

Derek (USER): an outer wall with towers; the buildings inside stand free with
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
  - **Exception: wall stable roof rises to walk+3** (USER-approved: Derek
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

Derek (USER): "The short tower house connected to the outer wall. That could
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

One ward of 3 x 3 cells, i 1..3, j 1..3 (x 24..71, z 24..71; corner towers
reach x 21..74, z 21..74; the curtain's inner faces are x 27 / 68, z 27 / 68).
Cell map, front (downhill, -z) at the bottom:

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

| Piece | Where (world x, z) | g | Colourway | Foundation |
|---|---|---|---|---|
| Curtain, front cells (1..3, 1) | z 24..27 (railing z 27) | 9 | light | plinth + batter on the slope |
| Curtain, left (1, 1..3) | x 24..27 (railing x 27) | 9 | light | plinth at both ends; cut into the crown in (1, 2), retaining the yard up to the walk (15) |
| Curtain, right (3, 1..3) | x 68..71 (railing x 68, out only at the stable's 2 loft doors, z 37 and 59) | 9 | light | plinth + batter |
| Curtain, back (1..3, 3) | z 68..71 (railing z 68) | 3 | light | low plinth / cut |
| Gatehouse | cell (2, 1): x 41..53, z 21..29, passage x 46..48 | 9 | light | plinth |
| Corner towers FL / FR (8 x 8) | x 21..28 / 67..74, z 21..28 | 9 | light / dark | plinth |
| Corner towers BL / BR (8 x 8, 3 storeys: back walk 9, side walk 15) | x 21..28 / 67..74, z 67..74 | 3 | dark / light | cut |
| Front left, the great hall's replacement (`vision.FRONT_LEFT`; default `'workshop'`: workshop over material vault, variant U, `workshop_vault_kit.build('ore', 'U')`, turned so its door (z 40..41) faces +x onto the main route) | building x 30..43, z 34..47 (14 x 14); plot x 30..45, z 33..48 (vault under all of it, down to g-9 = 4; its front 2 rows x 44..45 are the route's left strip) | 13 | dark | plot pad, the vault cut into it |
| Enchanting tower, option J (`enchant_tower_j.build`, enchant-tower thread; door onto the back lane, x 37) | x 31..43, z 52..65 (13 x 13 octagon z 53..65 + the door's lantern posts z 52); 47 high (top 57) | 13 | own accents (diorite, purple glass, amethyst) | plinth (no back apron: the low lane runs behind) |
| Tall tower house (door `'-z'`, onto the cross lane) | x 48..55, z 48..57 | 13 | light | plinth |
| Short tower house, wall-attached (`'into'` the back curtain, cell (2, 3), u 8..15) | x 48..55, z 64..71 (back wall = field face z 71; protrudes to z 64); first floor 9 = back walk; walk doors x 48 / 55, z 69..70; ground door in the -x wall, z 66 | 3 | dark | cut (own `kit.foundation`) |
| Stable, wall-attached (`'abut'` the right curtain, cell (3, 1), u 7..40, d 4..11; `rooms.stable_wall_a(closed=True)`) | x 60..67, z 31..64 (eave x 59); loft 15 = right walk, closed on the walk side (x 67) with 2 doors (z 37, 59); roof top 18 = walk + 3 (exception) | 9 | - (kit body / base) | own `kit.foundation` (cut at the crown, plinth at the back end) |
| Stable yard, in front of the stable's ward wall | x 57..59, z 30..54, joined to the gate court along z 30..32 and on to the FR door lane (x 60..66, z 28..30) | 9 | - | cut / fill, retaining facing |
| Gate court (extended right to the stable yard) | x 43..59, z 30..32 | 9 | - | plinth |
| Central court: main route head (x 44..49, z 38..47, 6 wide, the front-left door on it), cross lane to the tall house door (x 44..56, z 44..47) and back lane to the enchanting tower (x 31..47, z 48..51); 3-wide flight x 46..48 up from the gate court (z 33..36) | | 13 | - | cut |
| Kitchen garden (`kit.garden`) and well, right of the main route | garden x 50..55, z 34..39; well x 51..53, z 41..43 | 13 | - | plinth |
| Low lane (back lane cut to g 3) from the BL corner door, and low court at the short tower house's door, with a 2-wide flight up to the back lane (x 45..46, z 61 -> 52) | lane x 29..47, z 66..67; court x 45..47, z 62..67 | 3 | - | cut, retaining facing |
| Lean-to (stores) against the back curtain, behind the stable's end | x 57..62, z 66..67, roof top 8 | 5 | - | plinth |
| Crop farm (`farm_kit.crop_farm`), outside | x 28..43, z 1..16 | 4 | dark | plinth |
| Growth step, staked only | left side pushed out 32: new left curtain x -8..-5, new corner towers x -11..-4, z 21..28 / 67..74 | - | - | - |

No interval towers: every side is 48 between corner towers. Each side has
one g, so the only steps are the back's 6-down inside the BL and BR corner
towers.

**v5 re-fit.** With the stable abutting from local 4 (one further in), the
old row hall | route 6 | tall tower house | 4 | stable needed 41 across 40,
and the chapel had the same problem against the short tower house. So the
tall tower house and the chapel moved to the back half side by side (both
doors on the cross lane), the short tower house moved along the back
curtain to x 48..55 (4 from the chapel; at u 7 it also stood in the BL
tower's new door court, u 5..7), the kitchen garden and well took the tall
house's old place, and the low court became a low lane along the back
curtain. The hall did not move.

**v6 (USER: "I don't like the back of the stable being open. Skip the great
hall in the first ward, what can we use instead? Let's do enchantment tower
instead of chapel").** The great hall and the chapel are out of the first
ward (their modules below stay in the kit). Front left stands the hall's
replacement, one switch in `vision.py`: `FRONT_LEFT = 'workshop'` (default:
workshop over material vault, variant U, ore / blacksmith by
`WORKSHOP_KEY`; spec `WORKSHOP_VAULTS.md`), `'kitchen'` (`rooms.kitchen`),
`'lava'` (`lava_house.lava_house`) or `'yard'` (open gravel yard); all four
pass the checks. The workshop needs 14 x 14 where the hall had 13 x 10, so
the main route moved 1 right (x 44..49), the front-left slot runs to z 47
and the back row's lane moved back to z 48..51. Back left stands the
enchanting tower, option J (13 x 13, 47 high). Nothing else moved. The
stable's loft is closed on the walk side (module below).

Gaps as built (`vision.check_gaps` checks every rule and prints
`checks: ALL OK`): main route x 44..49, 6 wide, no building in it;
workshop-enchanting tower 4, workshop-gate 4, workshop-tall 4,
enchanting tower-tall 4, enchanting tower-short 4, tall-stable 4,
short-stable 4, tall-short 6, stable-gate 6, workshop-stable 16; workshop
and enchanting tower 2 from the curtain's inner face (zone from local 6),
tall 10; workshop-FL tower 5, enchanting tower-BL tower 2, stable-FR /
stable-BR tower 2 (end walls); every tower door court clear; the walk (rows
1..2) passable round the whole ring and through every tower walk door.
`vision.check_stable` checks the right walk, the loft flush with it, the
roof top (walk + 3), the loft's walk-side wall (closed, 2 doors) and the
railing (out only at the 2 doors, in elsewhere).

Foundation helpers: `castle_site.plinth` / `castle_site.cut_pad` for the
building pads, `kit.foundation` for wall pieces (plinth up from the terrain or
cut down to g, with a batter step on the field face below g - 4 and g - 8).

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
| Body | 13 (x) x 7 (z), at x 1..13, z -1..5: front 1 row outside the curtain's field face, the body back into the ward |
| Body walls | 12 rows, y 0..11 (2 storeys) |
| Storeys / walking levels | 0 (gate passage and guard rooms), 6 (upper floor = the wall walk's level); roof deck at 12 |
| Slabs | 4..5 (the ceiling of the gate passage), 10..11 (the roof deck) |
| Flanking towers | 3 wide, x 1..3 and x 11..13, z -3..-1 (projecting 3 outside the field face, 2 in front of the body). Walls y 0..17, deck at 18: one storey above the body |
| Wall walk doors | both side walls (x 1, x 13) at z 1..2, y 6..8: the walk enters the upper floor |
| Gate passage | x 6..8 (3 wide), y 0..3 (4 tall = the ground storey's clear rows), through z -1..5 |
| Arch (A) | jambs x 5 and 9 at y 1..4; head y 4 across x 6..8; tip at x 7, y 5; keystone (chiseled) at x 7, y 4; on both faces (z -1 and z 5) |
| Springers (B) | x 6 and 8 at y 3, on both faces |
| Portcullis | iron bars, raised: row y 3 at z 0, plus x 7 y 3 on each face |
| Windows, storey 1 | front and back (z = -1, z = 5) at x 5 and 9, rows 7..8, lintel 9 |
| Tower slits | each tower: front face (x 2 or x 12, z -3) and outer side face (x 1 or x 13, z -2), rows 1..2, 7..8, 13..14 |
| Machicolations (A) | corbel ring one block out: body at y 11, towers at y 17. Stone parapet one row above, merlons one row above that |
| Roof | hipped slate roof inside the body parapet, over x 1..13, z 0..5, from y 12 |
| Banners | over the gate, front and back (z -2, z 6), x 7, y 9 |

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

Function-rooms thread, option A, chosen by Derek (USER) ("The short tower
house connected to the outer wall. That could be a cool idea for how the
stable works as well."). Builder: `rooms.stable_wall_a` (`rooms.py`, merged
from the function-rooms branch); vision wrapper `vision.stable_canonical`;
programme and checks in the function-rooms `ROOMS.md` ("Wall-attached
stable"). Sizes are ESTIMATE.

| Item | Value |
|---|---|
| Placement | `'abut'` against one curtain's inner face (back wall = the curtain), on a side that will not be pushed out; 34 long, from local u = CORNER_IN + WALL_GAP + 1 = 7 (2 clear of the corner tower's proud row, door courts clear), 8 deep (d 4..11 = WALL_THICK .. WALL_THICK + 7), plus a 1-row eave |
| Level | g = the curtain's g (`walk_storey=1`), so the loft floor (g+6) is the walk |
| Ground storey | stone ward wall 6 high (g..g+5) with a base course; stone gable end walls up to the roof; smooth-stone floor |
| Stalls | 7, each 3 x 3 clear, in one row against the curtain: fence-gate front, hay bale and water-cauldron trough against the curtain, a lantern |
| Aisle | 3 wide along the ward wall; lanterns |
| Tack room | 4 x 3 at one end (plank walls, door): 2 chests, golden-carrot barrel, lectern, item frames; ladder up to the loft (closed loft: on the partition to stall 1, ix 3, iz 5, off the walk-side row) |
| Wagon doors | 2 in the ward wall, 3 fence gates wide, 3 high, feature-block lintel |
| Loft | 2-block slab at g+4..5, floor at g+6 **flush with the walk**; hay bales under the low eaves; 3 stripped-spruce posts on the walk edge |
| Loft, walk side (v6, USER: "I don't like the back of the stable being open") | `closed=True` (vision default): a stone-brick wall on the loft's walk-side row (canonical z D-1), 3 high (g+6..g+8) up to the roof's high edge, the 3 posts kept in it; **2 dark oak doors, 1 wide** (rooms ix 4 and 26: tack-room end and groom's-room end) from the walk into the loft. Before v6 the loft was open to the walk along its whole length (`closed=False`) |
| Groom's room | 4 x 3 in the loft at the other end (oak-plank walls, door): bed, chest, lantern |
| Roof | mono-pitch slate, 1 in 2, **top at g+9 = walk + 3** over the loft's walk edge, falling to the ward wall (eave row at g+5). **Exception** to the lean-to rule (USER-approved; see Layout) |
| Walk | unchanged: 2 wide, field parapet with merlons, 3 clear rows under the roof's high edge; it runs past the loft from corner tower to corner tower |
| Railing | the curtain's inner railing (d 3) stands along the whole stable except in front of the 2 loft doors (`rail_gap` = the 2 doors); open loft (`closed=False`): left out between the gable ends (`rail_gap=(1, W-2)`) |
| Ends | the stone gables stop 2 short of each corner tower's proud row: the towers' walk doors and ground-door lanes are not touched; the roof never meets a tower or the parapet |
| Vision | right curtain, cell (3, 1), x 60..67, z 31..64, g 9 (loft and walk 15, roof top 18; loft wall x 67 with doors at z 37 and 59; railing x 68 out only there); stable yard x 57..59, z 30..54 at g 9, level with the gate court; `vision_stable.png` |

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

## Not in this round

- Interiors are designed in the interiors thread. The slab rows above are
  built solid in stone bricks inside the shells so that the shells and the
  block counts match the standard. Stairs, hatches and fireplaces still have
  to be cut into them.
- The hall and nave roofs are open inside and have no garret slab.
