# Lighthouse on a sea-cliff headland

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward. A tall, skinny round stone lighthouse on a headland that juts out
of a 7-high sea cliff (the cliff dock's cliff), with a small keeper's cottage
against its east side and a dirt path from the land. Built with the style's roles,
Canvas and parts from `scenes/greymantle/castlekit` (nothing in that folder
changed). The user gave no measurements, only the brief "I want it to be a lot
thinner of a structure. Tall skinny tower": **every size is an ESTIMATE** (the
tagged constants in `lighthouse_kit.py`).

## Layout (x left to right along the cliff seen from the sea, y up, z into the land)

- z = 0 is the main cliff-face plane, negative z is the sea. In game x runs east and
  z south, so the sea is to the north.
- **Site**: water surface y=63 (2 deep over a gravel bed at y 60), clifftop y=70
  (7 high, as the cliff dock), rock (stone, andesite, cobblestone) under 1 dirt +
  1 grass row, a few recessed face cells. The **headland** is x -8..12, out to
  z -13, front corners cut back 3; boulders at its foot. Land behind it x -16..22,
  z 0..13, with oak trees.
- **Tower** (centre cell x 0, z -7). Every footprint is a Minecraft circle (an odd
  square with its corners cut); the walls are 1 thick and meet corner to corner on
  the diagonals:
  - **Skirt**: a 9-wide circle of cobblestone stairs round the foot (y 70).
  - **Stage 1**, 7 wide (rows 3-5-7-7-7-5-3), y 70..84: 2 cobblestone plinth rows,
    stone bricks (weathered as the style), a deepslate-brick band at y 79 (the
    watch-room floor line) and a polished-diorite band at y 84.
  - **Ledge** at y 85: stone-brick stairs round the setback from 7 to 5.
  - **Stage 2**, 5 wide (rows 3-5-5-5-3), y 85..98, a polished-diorite band at y 92.
  - **Sill**: a deepslate-brick row at y 99 on the 5-wide shaft wall, at
    the lantern floor level inside (the stair's top). No gallery: the shaft runs straight up into the
    lantern, so nothing rings out past the 5-wide silhouette.
  - **Lantern**: 5-wide circle of glass panes (3 x 3 inside), y 100..103, no door.
  - **Nothing outside the glass**: no walkway, no railing, no fences; the glass
    stands straight on the sill, flush with the shaft.
  - **Roof**: slim stepped deepslate-tile cap, one row per stage (5, 3, 1 wide),
    y 104..106, a deepslate-brick wall finial at y 107. **Top y 108, 38 above the
    clifftop**, 7 wide at the base: about 5 times as tall as it is wide.
- **Rooms** in stage 1, on the 12 cells round the stair well (3 along each flat),
  walking levels 5 apart:
  - **y 70, store room** (smooth stone): barrels (2 high on the west flat), chests,
    a hanging lantern. Tower door in the land-side flat (z -4) with a chiseled
    block over it; a door from the cottage in the east flat (x 3).
  - **y 75, keeper's room** (spruce floor): bed, chest, two bookshelves, a table
    (top slab) with a lantern, a chair, a barrel.
  - **y 80, watch room** (spruce floor): lectern, cartography table, chest, chair;
    1 x 2 windows on all four flats. Its ceiling is the stage 2 wall.
  - **y 100, lantern room**: the stair arrives through a stairwell opening in
    its floor; the **lamp** stands on the newel, which rises through the
    opening as the lamp's column: a polished-diorite pedestal on the newel top
    (y 100), two sea lanterns (y 101..102) and a chain to the roof.
- **The climb**: a **newel stair** in a 3 x 3 well round a solid deepslate-brick
  newel that runs from y 70 to the lantern floor (y 99). The four edge cells are
  polished-andesite stair treads facing the way up, the four corners
  polished-andesite **slab landings** (top-half slabs) flush with the tread
  before, so each turn rises 4 and every tread has **3 clear rows** over it.
  Every flat section of the stair, the top landing included, is a slab: the
  walking level is that of a full block, but the underside is half a block
  thinner, so there are 3.5 clear rows under every landing. In stage 1 the well is open to the
  rooms; in stage 2 the well is the whole inside. **30 treads, 7.5 turns, all
  the way up with no ladder**: from the store floor (first tread y 70, sea
  side) round and round the newel, the last turn winding up through the
  lantern floor (treads y 94..99) to a **top slab landing** in the floor line at
  x 1, z -6 (block y 99, walking y 100), beside the lamp. A player walks from
  the door to the lantern room without jumping (route checked in the build:
  2 clear rows everywhere, steps of one, up only onto stairs) and can step off
  the stair into every room.
- **Lantern floor**: the last turn's headroom (3 clear rows over every tread)
  leaves the lantern floor open round the newel, so the floor is the stair's
  top: the last tread (x 1, z -7, y 99) and the top landing (x 1, z -6), 2
  cells to stand on along the east side of the lamp; the other 6 cells of the
  3 x 3 are the stairwell opening, with the newel and lamp in the middle.
- **Slit windows**: a 1 x 2 glass slit on the flat face behind each tread, at the
  height of a player on it, so the slits climb round the tower with the stair;
  left out where they would cut a band, the ledge, a door, the watch-room
  windows, the sill or the cottage (14 slits).
- **Keeper's cottage** x 3..9, z -9..-5 (7 x 5), its west wall merging with the
  tower's east flat: a cobblestone course and 2 stone-brick rows (y 70..72), a
  deepslate-tile gable roof with the ridge along x (ridge y 76) butting the tower,
  stone gable end with a chimney (to y 78) over a smoker hearth. Door in the
  land-side wall (x 6), an inner door into the tower's store room, glass-pane
  windows, crafting table, chests, barrel, table and chair, a lantern post by the
  door. Its ridge is only 6 above the clifftop, so the tower rises 32 clear
  above it.
- **Path**: dirt path 2 wide from the back of the land to the tower door, with a
  branch to the cottage door; a lantern post at the tower door.

## Constants (all in `lighthouse_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| CLIFF_HEIGHT | 7 | ESTIMATE (as the cliff dock's USER value) |
| WATER_SURFACE, WATER_DEPTH | 63, 2 | ESTIMATE (parameter; 2 deep keeps the export one 48-high tile) |
| TOP, SEABED | 70, 60 | COUNT |
| LAND_X0..X1, LAND_DEPTH, WATER_REACH | -16..22, 14, 21 | ESTIMATE |
| HEAD_X0..X1, HEAD_Z0, HEAD_CHAMFER | -8..12, -13, 3 | ESTIMATE |
| TX, TZ | 0, -7 | ESTIMATE |
| BASE_W/CH, SHAFT_W/CH, SKIRT_W/CH | 7/2, 5/1, 9/3 | ESTIMATE (user asked for a much thinner, tall skinny tower) |
| LANTERN_W/CH | 5/1 | ESTIMATE |
| ROOF_STAGES | (5, 1), (3, 0), (1, 0) | ESTIMATE |
| STOREY_RISE, SHAFT_ROWS | 5, 14 | ESTIMATE |
| F_STORE, F_KEEPER, F_WATCH, SETBACK_Y, F_LANTERN | 70, 75, 80, 85, 100 | COUNT |
| PLINTH_ROWS, LANTERN_ROWS, LAMP_ROWS | 2, 4, 2 | ESTIMATE |
| BAND_1, BAND_2, BAND_3 | 79, 84, 92 | COUNT, COUNT, ESTIMATE |
| LEDGE_Y, SILL_Y, ROOF_Y, FINIAL_Y | 85, 99, 104, 107 | COUNT |
| STAIR_START, STAIR_RISE_PER_TURN, STAIR_TOP, STAIR_TREADS | corner (-1, -1), 4, 100 (= F_LANTERN), 30 | ESTIMATE, COUNT, COUNT, COUNT |
| SLIT_H, WATCH_WIN, DOOR_SIDE | 2, 1 x 2, land side | ESTIMATE |
| COT_X0..X1, COT_Z0..Z1, COT_STONE_ROWS, COT_RIDGE, COT_DOOR_X | 3..9, -9..-5, 3, 76, 6 | ESTIMATE / COUNT |
| PATH_W, PATH_X | 2, 0..1 | ESTIMATE |

## Decisions and open questions

- **Thin, after feedback.** The first version (11 wide stepping to 9, 15-wide
  gallery, 7-wide lantern, 30 tall, five floors) read as too stout; the user
  asked for "a lot thinner of a structure. Tall skinny tower". Now 7 wide to 5,
  lantern 5, 38 tall.
- **No gallery, no fence.** The second version had a 9-wide gallery
  deck on two corbel rows with a stone-brick wall railing and a door in the
  glass. The user asked: "make the top of the lighthouse not have the outward
  ring. Maybe remove the walkway but it could look good to still have the fences
  just cling directly to the glass." The deck, corbels, wall railing and door
  are gone; a deepslate-brick sill row takes the corbels' place as the line
  between shaft and lantern; the overall height is unchanged (top y 108).
  The third version hung a 7-wide ring of spruce fences on the glass at the
  bottom pane row; the user then said "No fence", so the ring is gone and the
  lantern is bare glass on the sill, flush with the 5-wide shaft. The lantern
  has no outside access.
- **Spiral stair all the way up.** A 3 x 3 newel stair is the smallest real
  stair round a centre column and fits the 5-wide shaft exactly. The user asked
  "What's the inside? I'm leaning spiral staircase. Can we fit that?": the
  stair now runs all the way into the lantern room (30 treads, 7.5 turns); the
  earlier version stopped at a landing at y 94 and finished with a 6-rung ladder
  through a hatch. Trade-off: the last turn's headroom opens the lantern floor
  round the newel, so the lantern room is a stairwell with 2 cells to stand on
  (the last tread and the top landing) instead of 8 floor cells round the lamp.
  The lamp did not move: the newel rises through the opening as its column, so
  the lamp, pedestal and chain stand in the middle, clear of every step's
  headroom. Height and lantern size are unchanged (top y 108). The well is open
  to the rooms at every floor and to the lantern room (a drop next to the
  stair), as in most Minecraft spiral stairs; no railings round it.
- **Slab landings.** The user asked "Use slabs instead of blocks for the flat
  sections of stairs so it doesn't feel as cramped": the 30 landings (the 29
  corner landings and the top landing in the lantern floor) are top-half
  polished-andesite slabs instead of full blocks. Top slabs keep every walking
  level, so the route, the rise per turn and the tower height (top y 108) are
  unchanged; each landing's underside rises half a block, giving 3.5 clear
  rows to anyone passing beneath and a lighter look from below. The treads stay
  stair blocks (their underside is already a half step). There were no filler
  blocks under the stair to remove: the only solid core is the newel. The
  lantern room keeps its 2 cells to stand on (the last tread and the top slab
  landing).
- **Three rooms**, small: the keeper's room and watch room are the 12 cells round
  the well, so the bed, chest and bookshelves stand on the flats the stair does
  not meet and are used from the next cell. The oil store of the first version is
  gone; the upper shaft holds only the stair.
- **Glass panes, no mullions**: the 5-wide lantern ring has no diagonal cells for
  mullions, so it is all glass.
- **Roof without an overhang** (5 wide on a 5-wide lantern) to keep the top slim.
- **Sea lantern**: a library block (`sea_lantern`, pale blue-white, subtle glow)
  for the lamp.
- Open questions for the user: the real sea level and cliff height at the site,
  whether the cottage should be on the other side or detached, a white (diorite or
  calcite) tower instead of grey stone, red-and-white stripes, a bigger lamp, and
  whether the lantern room wants more floor (it could be raised a turn, 4 blocks,
  or given a wider lantern).

## Renders

`python -m blockrender scenes/greymantle/lighthouse/lighthouse.py` writes
`out/lighthouse_*.png`: iso_sea, iso_land, front (in-game Y rulers), plan_entry,
plan_keeper, plan_lantern (lamp, stairwell opening, top landing, glass ring),
section (cut through the front row of the stair well: treads, slab landings, the last
turn rising into the lantern room), cutaway_tower (front-left quarter taken
away), cutaway_lantern (front and east walls taken away from y 90 up: the last
turn, top landing, lamp on the newel, glass, sill).

## 3D export

`python scenes/greymantle/lighthouse/export_lighthouse.py [OUT_DIR] [X,Y,Z]` writes
`lighthouse.litematic`, `lighthouse.nbt`, `lighthouse_viewer.html` and
`lighthouse_placement.txt` into `out/lighthouse/`. Design y is in-game y, default
offset (0, 0, 0), so the paste corner is X -16, Y 60, Z -21 (39 x 48 x 35, one
structure tile). Set `WATER_SURFACE` to your sea level or pass an offset.
Verified with `python -m blockrender.export --info`: 10800 blocks in the
litematic and the nbt.

## Checks

`python -m unittest scenes/greymantle/lighthouse/test_lighthouse.py`: the stair
treads and headroom, every landing a top-half slab, the stair's top landing in the lantern floor, no ladder
anywhere, at least 2 cells to stand on in the lantern room, the walk from the
door into the lantern room by stairs only (2 clear rows at every step), every room
reachable from the stair, the lamp on the newel and clear of every step's
headroom and the route, the closed lantern with no door,
nothing at all past the 5-wide shaft footprint above the setback (no deck,
corbels, railing or fences), and the proportions (top 34..40 above the clifftop, shaft at most 7 then
5 wide, lantern as wide as the shaft).

## Block counts (10800 total)

Terrain: stone 4266, andesite 1259, water 1107, cobblestone 957 (with the plinth
and boulders), dirt 807, grass 704, gravel 558, oak leaves 256, oak log 23, dirt
path 48. Build: stone bricks 233 (+ 63 cracked, 40 mossy), glass pane 88,
deepslate tile stairs 66, deepslate bricks 58, spruce planks 57, polished diorite
29, spruce fence 4 (the lantern posts), polished andesite slab 30 (top half, the
landings), polished andesite stairs 30, smooth stone 22, deepslate tiles 17, stone-brick stairs 16, cobblestone
stairs 13, barrels 12, dark oak door 6 (3 doors), chests 6, lanterns 5, spruce stairs 3, chiseled stone
bricks 2, sea lanterns 2, spruce slab 2, red bed 2, bookshelves 2, and one each of
chain, deepslate-brick wall, stone-brick slab, smoker, crafting table, lectern,
cartography table.
