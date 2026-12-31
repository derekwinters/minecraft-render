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
stairs (a cutaway of the whole stair core, one per tier, a section through it
and a plan at every floor), and the 3D files (Litematica, structure block,
browser viewer and a placement note). The interior is the storey floors and
the stairs between them (see Stairs); no rooms or furnishings yet. The
75-block keep has three views and no 3D files, and no stairs.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..31 and z = 0 is its front edge. y = 0 is the ground walking level
(ground blocks at y = -1), so a block's y is its height above the ground.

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
  Arrow slits (3 tall) in the base. In the middle and upper shafts, a pair of
  Gothic windows on every face of every storey: a projecting diorite sill,
  glass 2 wide and 6 tall from 2 above the floor, a point of two upside-down
  diorite stairs (glass behind, half a block of glass at the apex) and a
  chiseled keystone, so the head reaches 8 above the sill; bare wall (the slab)
  above. The glass sits in the panel plane, with a 1-deep reveal inside.
- **Spire**: a 12 x 12 drum (y 72..85, 14 rows so the top stays at 100 with
  24-tall tiers) with 2-wide, 8-tall belfry openings on each
  face and a diorite band, then a steep deepslate tile pyramid (rings 12, 10, 8 and 6
  wide, 3 rows each, y 86..97), ending on a 4 x 4 iron block layer (y 98) that
  carries the beacons (y 99, top face at 100). No battlement crown.
- **Gatehouse**: a fortified gatehouse on the front face, kept
  inside the 24 x 24 footprint so the ring stays free: a 12-wide frontispiece
  flush with the corner pilasters (so it stands proud of the recessed panel),
  two 3-wide flanking towers with slits and merlons, a crenellated gate wall
  between them, a 4-wide diorite arch with keystones and springers, an iron-bar
  portcullis 1 block in and dark oak doors 3 in, torches either side.

## Stairs

The first step of the interior: a way up from the ground floor through every
storey to the spire drum's floor, written as two parts of the `keep:` line
(`newel stairs: {block: spruce stairs, newel: stone bricks, corner: back left}`
and `stair railing: spruce fence`). Everything is inside the shell: no block
of the outside changes (see Exterior check).

- **Type**: a spiral (newel) stair, a 3 x 3 ring round a 1 x 1 stone brick
  newel, a stair on every cell, so 8 rows a lap and 12 cells a storey. Under
  each tread an upside-down stair of the same wood, so the flight reads as one
  ribbon and no tread hangs by an edge.
- **Where**: in each tier's inside back-left corner (left = low x, back =
  high z), against both walls, so every storey keeps the rest of its floor as
  one clear L (base 18 x 18, middle 14 x 14, upper 10 x 10, each less the 4 x 4
  corner of the stair and its railing). A tier set back 2 puts the next tier's
  newel 2 in along the diagonal, so the three rings share a corner cell: the
  stair crosses there to the next ring, which turns the other way. The core
  steps in with the tiers, like the tiers themselves.

  | Ring | Newel (x, z) | Treads (rows) | Storeys |
  |---|---|---|---|
  | base | 8, 23 | y 0 to 21 | 1, 2 |
  | middle | 10, 21 | y 22 to 41 | 3, 4 |
  | upper | 12, 19 | y 42 to 70, and a last tread at 12, 17 (y 71) | 4 (top), 5, 6 |

- **Ways off**: at every floor a tread level with it stands beside a cell of
  the room, open in the railing: floor 12 at x 10, z 24; floor 24 at 9, 19;
  floor 36 at 12, 22; floor 48 at 11, 17; floor 60 at 14, 20. The way in on the
  ground floor is along the left wall at 7, 22. The top tread steps out of the
  ring onto the spire drum's floor at y 72 (off at 12, 16), inside the hollow
  belfry drum, with the belfry openings round it.
- **Headroom**: 3 clear rows over every tread (2 is the least a player
  needs), and 7 over the tread a lap below. Where the last treads of a tier run
  under the next tier's walls, the slab between (inside the walls, never the
  outer face) is cut away: the base ring's top treads reach y 21 with 3 clear
  rows under the middle tier's wall at 24.
- **Stairwells**: each ring's shaft is open through the slabs it climbs
  through (the cut blocks are all inside the tiers' inside faces); a spruce
  fence stands round the hole on every floor from 12 to 72, open at the way
  off. The upper ring starts in storey 4, so storey 4 has the middle ring and
  the first six treads of the upper ring round the upper newel (from floor 36).
- **Windows**: the stair passes inside some Gothic windows of the middle and
  upper shafts and inside two of the base's arrow slits (as a castle's stair
  would); from outside, the stair is seen through that glass.
- **Materials**: spruce stairs (treads and the ribbon under them), a stone
  brick newel (weathered with the walls), spruce fence; all in Bedrock
  Edition. Stone brick stairs read like the rest of the shell; the stairs block
  is one word in `keep.mason.yaml` (`block: stone brick stairs`).
- **The set-back walks are not reached** (open): the walks at 24, 48 and 72
  have no opening onto them from inside. The tier walls are solid at deck level,
  and a belfry opening's sill (a slab at y 73) is 1.5 over the spire walk, too
  high to step back in. Reaching them needs a change to the outside, so it is
  left for a decision: a door through the middle shaft's wall at floor 24 and
  the upper shaft's at 48 (2 tall, in a panel), and a door or a step at one
  belfry opening for the spire walk.
- **Floors**: none added or moved; the storeys of 12 on slabs 2 thick take a
  12-cell lap each.

### Exterior check

The keep's blocks outside the tiers' inside faces are the same before and
after the stairs (a block-by-block comparison: every changed block is inside).
The outside pictures (iso, rear iso, front, roof plan) differ only inside
window and slit openings, where the new stairs and railings are now seen
through the glass; the roof plan is pixel-identical.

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
| Blocks (with the plot's grass) | 17,358 (17,228 before the stairs) | 14,728 |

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
| Stairs (`newel stairs`, `stair railing`) | a newel stair 3 x 3 in each tier's back-left corner, a stair a cell, spruce on a stone brick newel, spruce fence railing; 3 clear rows over each tread | ESTIMATE (USER: staircases through the whole building) |

Open: doors onto the set-back walks (see Stairs), rooms and furnishings, and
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
  the whole stair core from the ground to the spire floor;
- `ward_keep_stairs_base.png`, `ward_keep_stairs_middle.png`,
  `ward_keep_stairs_upper.png`: the stair core of each tier, closer;
- `ward_keep_stairs_section.png`: section through the stair core at z 19;
- `ward_keep_plan_stairs_0.png` to `ward_keep_plan_stairs_72.png`: the
  back-left corner at each floor (0, 12, 24, 36, 48, 60, 72), cut 2 over it:
  the stairwell (dashed), its railing, the way off, and each tread seen from
  above numbered with the height of its top (blue from that floor up, grey
  below). The numbers are `marks` in `keep.mason.toml`, written from the
  built stairs; they need writing again if the stairs change.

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
`ward_keep_placement.txt` (the paste corner and the tile corners). 17,358
blocks, box 32 x 102 x 32, paste corner X 0, Y 91, Z 0 in the plot frame (see
Decisions).
