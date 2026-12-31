# Ward keep

A tall keep tower in the `greymantle` style (stone bricks weathered with cracked
and mossy ones, a cobblestone base course, polished diorite trim, a deepslate
brick edge, chiseled stone-brick heads, a deepslate tile roof), the same
materials as the castle's curtain walls and ward buildings. It is written in
Mason: `keep.mason.yaml` (its `keep:` the tiers, storeys, pilasters, slits and
Gothic windows; its `keep gate:` the gatehouse; its `beacon spire:` the drum,
belfry, pyramid and beacons), with `keep.mason.toml` naming its pictures, its
labels and its 3D files. The 75-block keep is its variant,
`keep75.variant.toml`, which says the `keep:` and `beacon spire:` lines again
for two tiers under a bigger spire.

The render set covers the outside (front-left and back-right isos, front
elevation), a plan per tier and a roof plan, a section and a cutaway, the
stairs (a cutaway of the whole stair core, one per tier, one lap close up, a
section through it and a plan at every floor), and the 3D files (Litematica,
structure block, Bedrock structure and behaviour pack, browser viewer and a
placement note). The interior is the storey floors and the stairs between them
(see Stairs); no rooms or furnishings yet. Every opening is glazed (see
Glass). The 75-block keep has three views and no 3D files, and no stairs.

## Frame

x runs across the front, y is up, z runs into the build; the plot
is x, z 0..31 and z = 0 is its front edge. y = 0 is the ground walking level
(ground blocks at y = -1), so a block's y is its height above the ground.
Left and right (the stairs' back-left corner, a left face) are the keep's own,
as seen from inside looking out through the front: left is low x, right high
x. The pictures are world-true, as in the game and the 3D viewer, so seen from
the front (the front elevation, the plans with the front at the bottom) +x
runs to the left and the stair core in the back-left corner shows on the
right.

## Design

- **Plot**: a 2 x 2 plot, 32 x 32. The base is 24 x 24, centred, leaving a
  4-block free ring of grass round it inside the plot. A dirt path crosses the ring
  to the gate.
- **Height**: 100 blocks from the ground to the top of the beacon, spire
  included.
- **Setbacks**: every 24 blocks the shaft steps in 2 blocks per side: base
  24 x 24 (y 0..23), middle shaft 20 x 20 (y 24..47), upper shaft 16 x 16
  (y 48..71), spire drum 12 x 12 from y 72.
- **Storeys**: each tier holds two storeys, 12 floor to floor: 10 clear rows
  under a 2-thick slab (stone bricks with a spruce plank finish inside). The
  upper slab of each tier is the setback deck, so the walks sit on storey
  floors. Floor levels: 0, 12, 24, 36, 48, 60, and 72 (the spire walk). The
  ground storey's slab is below grade (y -2..-1), so the gate stays at grade. Each setback is a crenellated walk
  (merlons with diorite slab coping, one walk row inside the parapet) on the deck
  of the tier below, with a corner pinnacle and a lantern at each corner.
- **Detailing**: 3-wide corner pilasters on every face with diorite quoins on
  the arris; the panels between them recessed 1 block. A string course at each
  setback: a diorite band under a deepslate-brick deck edge. A cobblestone base
  course (2 rows) at the foot, a deepslate-brick plinth row on each upper tier.
  Glazed arrow slits (3 tall) in the base. In the middle and upper shafts, a pair of
  Gothic windows on every face of every storey: a projecting diorite sill,
  glass 2 wide and 6 tall from 2 above the floor, a point of two upside-down
  diorite stairs (glass behind, half a block of glass at the apex) and a
  chiseled keystone, so the head reaches 8 above the sill; bare wall (the slab)
  above. The glass sits in the panel plane, with a 1-deep reveal inside.
- **Spire**: a 12 x 12 drum (y 72..85, 14 rows so the top stays at 100 with
  24-tall tiers) with 2-wide, 8-tall glazed belfry openings on each
  face and a diorite band, then a steep deepslate tile pyramid (rings 12, 10, 8 and 6
  wide, 3 rows each, y 86..97), ending on a 4 x 4 iron block layer (y 98) that
  carries the beacons (y 99, top face at 100). No battlement crown.
- **Gatehouse**: a fortified gatehouse on the front face, kept
  inside the 24 x 24 footprint so the ring stays free: a 12-wide frontispiece
  flush with the corner pilasters (so it stands proud of the recessed panel),
  two 3-wide flanking towers with glazed slits and merlons, a crenellated gate wall
  between them, a 4-wide diorite arch with keystones and springers, an iron-bar
  portcullis 1 block in and dark oak doors 3 in, torches either side.

## Stairs

The first step of the interior: a way up from the ground floor through every
storey to the spire drum's floor, written as parts of the `keep:` line
(`newel stairs: {block: spruce stairs, newel: stone bricks, corner: back left}`
and `stair railing: spruce fence`). Everything is inside the shell; the only
change to the outside is the glass (see Glass and Exterior check).

- **Walkable** (USER): a flat landing at every turn, so no stair stands on a
  cell where the way changes direction; every stair is walked onto from its
  low side, one row up, never from the side; no jumps (between two cells of
  the walk the rise is 0 on a landing or 1 by a stair); 3 clear rows over
  every stair and landing. `tests/test_mason_keep.py` checks all of it on the
  built world.
- **Type**: a square newel stair, a 3 x 3 ring round a 1 x 1 stone brick
  newel: a spruce-plank landing on each corner of the ring and a spruce stair
  on each side between them, so a lap is 8 cells and 4 rows, and the lap above
  passes exactly 3 clear rows over the one below (no underside blocks: they
  would eat that headroom). 72 stairs and 70 landings from floor 0 to 72.
- **Where**: in each tier's inside back-left corner (left = low x, back = high
  z; on the right in the front-view pictures), against both walls, so every
  storey keeps the rest of its floor as one clear L. A tier set back 2 puts
  the next tier's newel 2 in along the diagonal, so two rings share a corner
  landing: the way crosses there to the next ring, on the flat. The core steps
  in with the tiers.

  | Ring | Newel (x, z) | Walk (top of the steps) | Floors met |
  |---|---|---|---|
  | base | 8, 23 | 0 to 21 | 0 (way in), 12 |
  | middle | 10, 21 | 21 to 43 | 24, 36 |
  | upper | 12, 19 | 43 to 69, then a last flight of 3 stairs to 72 | 48, 60, 72 |

- **Ways off**: every floor is met by a corner landing level with it beside a
  doorway (3 tall) into the room: the way in on the ground floor at x 10, z 24
  (from the landing at 9, 24, the floor itself); floor 12 at 10, 24; floors 24
  and 36 at 9, 19; floors 48 and 60 at 14, 20. At the top the way goes on out
  of the upper ring's front-right corner in a straight flight of 3 stairs up
  through the upper tier's deck (13, 17 to 13, 15) onto the spire drum's floor
  at 72 (off at 13, 14), inside the hollow belfry drum.
- **Stair towers**: on each storey, walls of stone bricks round the rings it
  holds, floor to ceiling, with the doorway at the way off; masonry fills
  under the steps (never in their clear rows), so nothing beside the walk is
  a floor a row above or below it: a player can only get on or off at a
  doorway. Each tower takes about a 5 x 5 corner of its storey.
- **Lighting** (USER): a lantern in a niche of the tower or shell wall beside
  a landing, one row over it (the niche never opens the outer face); 14 of
  them, placed so every stair and landing is within 4 blocks of one (the
  farthest is 3.7). The landings take most of the light; the glow stays the
  renderer's subtle one.
- **Stairwells**: each ring's shaft is open through the slabs it climbs
  through (inside the tiers' inside faces only), inside the stair tower; on
  the spire drum's floor, which has no tower, a spruce fence goes round the
  hole, open at the way off.
- **Windows**: the stair towers stand inside some openings: the base's arrow
  slits at z 23 (left face) and x 8 (back face), and in the middle and upper
  shafts the Gothic windows nearest the corner, which now light the stairs.
  Half of two Gothic windows of the middle shaft (left face at z 19, back face
  at x 12) have a tower wall behind them, seen through the glass from outside.
- **Materials**: spruce stairs, spruce plank landings, a stone brick newel
  and tower walls (weathered with the shell), lanterns, spruce fence; all in
  Bedrock Edition.
- **Floors**: none added or moved; each storey of 12 rows is 3 laps.

## Walk doors and the belfry stile

Each set-back walk is reached from the stairs without a jump (USER: reach
the walks; the places and blocks are estimates). `walk doors:` and the spire's
`stile:` say them.

| Walk | Way out | Blocks |
|---|---|---|
| 1 (y 24) | from floor 24 through the middle shaft's left wall, column 9 of that face: z 16, x 8 to 6, out onto the walk at x 5 | a spruce door 2 tall (y 24, 25) in the panel's plane at x 7, closed, under a chiseled stone brick head; the wall cleared in front and behind it |
| 2 (y 48) | from floor 48 through the upper shaft's back wall, column 7: x 16, z 21 to 23, out onto the walk at z 24 | the same: a spruce door at z 22, y 48, 49, head at y 50 |
| 3 (y 72) | from the spire drum's floor through the front belfry opening (x 15, 16), both ways | a stone brick stair facing in on the walk (z 9), the opening's diorite slab sill (z 10) and a second slab behind it (z 11), a stone brick stair facing out on the drum's floor (z 12); that opening's glass (16 panes) taken out |

- **Doors**: each door is in a panel between the pilasters, clear of the
  Gothic windows (left face of the middle shaft at z 19, 20 and 11, 12; back
  face of the upper shaft at x 18, 19 and 12, 13) and under the string course;
  its sill is level with the storey's floor and the walk, so the way from the
  stair tower's doorway (floor 24 at 9, 19; floor 48 at 14, 20) to the walk
  is level across the room. Spruce doors are in Bedrock Edition.
- **Outside**: the walk cell in front of each door and those either side of
  it have 3 clear rows; no merlon, pinnacle or lantern stands there (the
  pinnacles are at the corners).
- **Stile**: the feet go 72, 72.5, 73, 73.5, 73.5, 73, 72.5, 72 from the walk
  to the drum's floor, never more than half a block, and back the same way;
  the opening stays clear from y 74 for the head. Walking along walk 3 past
  the front opening goes over the low half of the outside stair.
## Glass

`glazed openings: yes` (USER: all the ward keep windows should have glass)
sets the theme's glass panes in every opening that had none; the Gothic
windows were glazed already.

| Opening | Where | Glass |
|---|---|---|
| Arrow slits | base, every face, columns 4, 8, 15, 19 from rows 6, 12, 18, 3 tall (48 slits) | in the panels' plane, as the Gothic windows' glass |
| Gate tower slits | both gate towers, rows 6 and 12, 3 tall (4 slits) | 1 in from the towers' face |
| Belfry openings | spire drum, every face, columns 5 and 6, y 74 to 81 | 1 in from the drum's face; the front one has none (the stile goes through it) |
| Gothic windows | middle and upper shafts | unchanged (glass already) |

The gate passage stays open (its portcullis and doors are the way in), and
so does the front belfry opening, for the stile. 204 panes; with them no air
from outside reaches a room or the drum but through that opening (a test fills
the air from outside and finds no other way in). The 75-block keep says
`glazed openings` too: its slits and belfry openings take 268 panes.

### Exterior check

Block by block, the keep's outside is the same as on main but for the 204
panes in the openings, the two walk doors with their heads, and the stile's
two stairs and slab (and 4 lantern niches in the shell's inner layer, which
don't reach the outer face). Rendered without labels, the outside pictures
differ only there: iso 7,998 px (the openings, walk door 1 and the stile),
rear iso 10,494 px (the openings and walk door 2), front 30,809 px (the
openings and the stile's sill); the roof plan 320 px, the stile's stair on
walk 3.

## Decisions

- **Beacon**: the shaft is even-width (24 wide, so 12 at the spire), so no single
  block sits on its centre line. The tip is a 2 x 2 of beacons on a 4 x 4 iron
  block layer: each beacon has the full 3 x 3 iron base it needs under it. A
  single beacon would sit half a block off centre.
- **Storey layout**: each storey is its 10 clear rows with its slab above, not
  below, so each tier's top slab doubles as the setback deck and the gate and
  ground floor stay at grade (the ground slab is below grade).
- **Base openings**: the arrow slits still fit (rows 6..8 in storey 1, 12..14 and
  18..20 in storey 2, all clear of the slabs at 10..11 and 22..23), so the base
  keeps slits on both storeys; the Gothic windows are in the middle and upper
  shafts only.
- **Window point**: a 2-wide opening cannot hold a true point, so the stairs
  narrow it to a half-block notch and a chiseled keystone over it carries the
  head to 8 above the sill.
- **3D files frame**: no plot is chosen, so the files are in the plot frame:
  X and Z count from the 32 x 32 plot's north-west corner, the gate faces north
  (-Z), and the walking level is the ward's Y 93 (pad Y 92), like the ward's
  plot modules. The ground storey's slab is below grade, so the paste corner is
  plot corner X, Y 91, plot corner Z. `[placement] offset` in
  `keep.mason.toml` moves it once a plot is chosen.
- **What the 3D files hold**: the keep and its plot's grass pad with the gate
  path, without the earth under the pad.
- **Plans**: the ground storey is cut at y 3, through the gate passage under the
  arch (a cut through the slits at y 6..8 would hide the passage under the arch
  top); the middle and upper shafts are cut 5 above their lower storey's floor,
  through the windows' glass, so each also shows the setback walk below.

## 75-block variant

`keep75.variant.toml` is the keep at 75 blocks from the ground to the top of
the beacon (USER), in two stacks of the 24 height instead of 3 (USER): two
24-tall tiers, base 24 x 24 and upper shaft 20 x 20, two 12-tall storeys in
each (floor levels 0, 12, 24, 36), with the 100's plot, palette, detailing,
slits, gatehouse and parapets. Gothic windows are in the upper shaft only; the
base keeps its slits. With two sections the steeple needs to be bigger (USER),
so the spire is widened to 16 (ESTIMATE): the drum is 16 x 16 (x, z 8..23), set
back 2 a side from the 20 x 20 deck like every other set-back, so the walk round
it is 1 row inside the parapet with lantern pinnacles at the corners.

| Rows | Part |
|---|---|
| y 0..23 | base 24 x 24, 2 storeys (floors 0, 12), arrow slits |
| y 24..47 | upper shaft 20 x 20, 2 storeys (floors 24, 36), Gothic windows; set-back walk at y 24 |
| y 48..60 | spire drum 16 x 16 (13 rows), walk round it at y 48; two 2-wide belfry openings on each face (face columns 4..5 and 10..11), 7 tall (y 50..56), with diorite sills and chiseled keystones (ESTIMATE) |
| y 61..72 | pyramid: six rings 16, 14, 12, 10, 8, 6 wide, 2 rows per ring (ESTIMATE) |
| y 73 | iron layer 4 x 4 |
| y 74 | 2 x 2 beacons; top face at 75 |

| Part | 100 keep | 75 keep |
|---|---|---|
| Tiers (tall) | 24 / 24 / 24 | 24 / 24 |
| Base 24 x 24 | y 0..23, 2 storeys | y 0..23, 2 storeys |
| 20 x 20 shaft | y 24..47, 2 storeys (middle) | y 24..47, 2 storeys (upper) |
| 16 x 16 shaft | y 48..71, 2 storeys | none |
| Storeys (floor levels) | 6 (0, 12, 24, 36, 48, 60) | 4 (0, 12, 24, 36) |
| Set-back walks | 3 (y 24, 48, 72) | 2 (y 24, 48) |
| Spire drum | 12 x 12, y 72..85 (14 rows) | 16 x 16, y 48..60 (13 rows) |
| Belfry openings | one 2-wide per face, 8 tall | two 2-wide per face, 7 tall |
| Pyramid rings | 12, 10, 8, 6; 3 rows each; y 86..97 | 16, 14, 12, 10, 8, 6; 2 rows each; y 61..72 |
| Iron layer, beacons | y 98, y 99 (top 100) | y 73, y 74 (top 75) |
| Blocks (with the plot's grass) | 18,146 (17,228 before the stairs, glass and walk doors) | 14,996 (14,728 before the glass) |

## Sizes (the lines of `keep.mason.yaml`)

| Size | Value | Source |
|---|---|---|
| Plot (`site`) | 2 x 2 chunks, 32 x 32 | USER |
| Base (`keep: wide`) | 24, at 4 from left and front (a free ring of 4) | USER |
| Height | 100 to the beacon's top face, spire included | USER |
| Tiers (`tiers`, `set back`) | 3 of 24 rows, 2 in a side each | USER |
| Storeys (`storeys`) | 12 rows floor to floor, floors 2 thick, 10 clear | USER |
| Walls, pilasters, quoins, foot | 3 thick; 3 wide, panels recessed 1; every 3 rows; 2 high | ESTIMATE |
| Arrow slits | 3 tall at 4, 8, 15, 19 from rows 6, 12, 18 | ESTIMATE |
| Gothic windows | 2 wide, 6 tall, 2 up, reaching 8 | USER |
| Window columns | middle shaft 5 and 13, upper shaft 4 and 10 | ESTIMATE |
| Keep gate | 12 wide, towers 3 wide by 20 tall, wall 14, passage 4 by 4, portcullis 1 in, doors 3 in | ESTIMATE |
| Beacon spire | drum 14 tall 6 in, belfry openings 8 tall at 5 and 6, 3 rows a ring, iron top 4 wide, beacons 2 wide | ESTIMATE (USER: a beacon at the tip) |
| Placement | plot frame, walking level Y 93 | ESTIMATE (no plot chosen) |
| Stairs (`newel stairs`, `stair railing`) | a newel stair 3 x 3 in each tier's back-left corner, spruce stairs and plank landings on a stone brick newel, stair towers, spruce fence railing on the drum floor | ESTIMATE (USER: staircases through the whole building) |
| Stair rules | a flat landing at every turn, stairs walked from the low side, 3 clear rows over every step, a lantern within 4 of every step | USER |
| Glass (`glazed openings`) | glass panes in every slit and belfry opening | USER |
| Walk doors (`walk doors`, `stile`) | spruce doors from floor 24 (left face, column 9) and 48 (back face, column 7); a stile through the front belfry opening | ESTIMATE (USER: reach the set-back walks) |

Open: rooms and furnishings, and
which plot the keep goes on (the 3D files are in the plot frame until then).

## Renders

`python -m blockrender.mason build scenes/greymantle/ward-keep/keep.mason.yaml`
writes, in `out/`:

- `ward_keep_iso.png`: the keep on its plot from the front-left;
- `ward_keep_iso_rear.png`: from the back-right (the plain back face);
- `ward_keep_front.png`: front elevation with a height ruler;
- `ward_keep_plan_ground.png`: ground storey plan, cut at y 3 through the gate
  passage;
- `ward_keep_plan_middle.png`, `ward_keep_plan_upper.png`: storeys 3 and 5,
  cut through the windows, over the set-back walk below;
- `ward_keep_plan_roof.png`: the set-back walks and the spire from above;
- `ward_keep_section.png`: the back half seen from the front: storey floors and
  levels, and the Gothic windows from inside;
- `ward_keep_cutaway.png`: the same back half in 3D from the front-left;
- `ward_keep_stairs_cutaway.png`: the back-left quarter from the front-right,
  the whole stair core from the ground to the spire floor, each tier's stair
  tower cut away in front of its ring;
- `ward_keep_stairs_base.png`, `ward_keep_stairs_middle.png`,
  `ward_keep_stairs_upper.png`: the stair core of each tier, closer, inside its
  stair tower (the lanterns kept with the block they stand on);
- `ward_keep_stairs_flight.png`: one lap round the middle newel close up, its
  landings and stairs numbered with their tops' heights (orange a landing,
  blue a stair) and the lantern over a landing;
- `ward_keep_stairs_section.png`: section through the stair core, cut in steps
  along each ring's front;
- `ward_keep_plan_stairs_0.png` to `ward_keep_plan_stairs_72.png`: the
  back-left corner at each floor (0, 12, 24, 36, 48, 60, 72), cut 2 over it:
  the ring (dashed), its stair tower and doorway, and each step seen from
  above numbered with the height of its top (blue a stair, orange a landing,
  grey below that floor). The numbers are `marks` in `keep.mason.toml`, written from the
  built stairs; they need writing again if the stairs change.
- `ward_keep_walk_door.png`: the door from floor 24 out onto walk 1 close up,
  the parapet in front cut away;
- `ward_keep_belfry_stile.png`: the stile over the front belfry opening's sill
  onto the spire walk.

`python -m blockrender.mason build scenes/greymantle/ward-keep/keep75.variant.toml`
writes the 75-block keep's three views: `out/ward_keep75_iso.png`,
`out/ward_keep75_front.png` and `out/ward_keep75_section.png`.

On the docs site the keep is the "Ward keep" module of the greymantle style;
the 75 is its variant tab "75 blocks".

## 3D files

The same build writes, in `out/ward_keep_3d/`: `ward_keep.litematic`, the
structure-block pieces `ward_keep_tile_0_{0,1,2}_0.nbt` (the keep is 102 tall,
so the `.nbt` is split into 48-high tiles), `ward_keep_viewer.html` (a
self-contained browser viewer with a layer slider) and
`ward_keep_placement.txt` (the paste corner and the tile corners). 18,146
blocks, box 32 x 102 x 32, paste corner X 0, Y 91, Z 0 in the plot frame (see
Decisions).

For Bedrock it also writes `ward_keep.mcstructure` (one file: Bedrock's
structure limit is 64 x 384 x 64, so the 102-tall keep needs no tiles) and
`ward_keep_bedrock.mcpack`, a behaviour pack holding it: activate the pack,
then `/structure load blockrender:ward_keep X 91 Z` at the plot's north-west
corner, or open the `.mcstructure` in Structura for a ghost-block guide. The
placement note has the steps (docs/tools/exports.md, "Bedrock"). Every block
has a Bedrock block of its own; none is substituted.
