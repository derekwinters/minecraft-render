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
  - **Sill**: a deepslate-brick row at y 99 on the 5-wide shaft wall, the
    lantern floor inside. No gallery: the shaft runs straight up into the
    lantern, so nothing rings out past the 5-wide silhouette.
  - **Lantern**: 5-wide circle of glass panes (3 x 3 inside), y 100..103, no door.
  - **Fence railing**: one row of spruce fences at y 100 (the bottom pane row) in
    the cells right outside the glass, a closed 7-wide ring (corner cut 1: three
    fences on each flat, two more running on to a corner fence on each
    diagonal). Nothing under it: the fences hang free, as fences can in Minecraft.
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
  - **y 100, lantern room**: polished-deepslate floor, the **lamp**: a
    polished-diorite pedestal on the newel, two sea lanterns (y 101..102) and a
    chain to the roof.
- **The climb**: a **newel stair** in a 3 x 3 well round a solid deepslate-brick
  newel that runs from y 70 to the lantern floor (y 99). The four edge cells are
  polished-andesite stair treads facing the way up, the four corners
  polished-andesite landings flush with the tread before, so each turn rises 4 and
  every tread has **3 clear rows** over it. In stage 1 the well is open to the
  rooms; in stage 2 the well is the whole inside. 24 treads, 6 full turns: from
  the store floor (first tread y 70, sea side) to a **top landing** at walking
  y 94 on the corner it started from (x -1, z -8). From there a **6-rung ladder**
  (y 94..99) on the sea-side wall at x 0, z -8 climbs through a 1-block **hatch**
  in the lantern floor and step off beside the lamp: the climb ends in the
  lantern room. A player walks and climbs from the door to the lantern room without jumping
  (route checked in the build: 2 clear rows everywhere, steps of one, up only
  onto stairs or off the ladder) and can step off the stair into every room.
- **Slit windows**: a 1 x 2 glass slit on the flat face behind each tread, at the
  height of a player on it, so the slits climb round the tower with the stair;
  left out where they would cut a band, the ledge, a door, the watch-room
  windows or the cottage (11 slits).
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
| LANTERN_W/CH, RAIL_W/CH | 5/1, 7/1 | ESTIMATE |
| ROOF_STAGES | (5, 1), (3, 0), (1, 0) | ESTIMATE |
| STOREY_RISE, SHAFT_ROWS | 5, 14 | ESTIMATE |
| F_STORE, F_KEEPER, F_WATCH, SETBACK_Y, F_LANTERN | 70, 75, 80, 85, 100 | COUNT |
| PLINTH_ROWS, RAIL_ROWS, LANTERN_ROWS, LAMP_ROWS | 2, (100,), 4, 2 | ESTIMATE |
| BAND_1, BAND_2, BAND_3 | 79, 84, 92 | COUNT, COUNT, ESTIMATE |
| LEDGE_Y, SILL_Y, ROOF_Y, FINIAL_Y | 85, 99, 104, 107 | COUNT |
| STAIR_START, STAIR_TURNS, STAIR_RISE_PER_TURN, STAIR_TOP | corner (-1, -1), 6, 4, 94 | ESTIMATE, ESTIMATE, COUNT, COUNT |
| LADDER, LADDER_Y | x 0, z -8 on the -z wall, y 94..99 | COUNT |
| SLIT_H, WATCH_WIN, DOOR_SIDE | 2, 1 x 2, land side | ESTIMATE |
| COT_X0..X1, COT_Z0..Z1, COT_STONE_ROWS, COT_RIDGE, COT_DOOR_X | 3..9, -9..-5, 3, 76, 6 | ESTIMATE / COUNT |
| PATH_W, PATH_X | 2, 0..1 | ESTIMATE |

## Decisions and open questions

- **Thin, after feedback.** The first version (11 wide stepping to 9, 15-wide
  gallery, 7-wide lantern, 30 tall, five floors) read as too stout; the user
  asked for "a lot thinner of a structure. Tall skinny tower". Now 7 wide to 5,
  lantern 5, 38 tall.
- **No gallery, fences on the glass.** The second version had a 9-wide gallery
  deck on two corbel rows with a stone-brick wall railing and a door in the
  glass. The user asked: "make the top of the lighthouse not have the outward
  ring. Maybe remove the walkway but it could look good to still have the fences
  just cling directly to the glass." The deck, corbels, wall railing and door
  are gone; a deepslate-brick sill row takes the corbels' place as the line
  between shaft and lantern; the overall height is unchanged (top y 108).
  The railing is one row of spruce fences (the style's timber fence) at the
  bottom pane row. Compared: one row, two rows (y 100..101) and a second ring at
  the top pane row; two rows read as a cage and the top ring crowds the roof,
  so one row. The ring uses corner cut 1 rather than the lantern's own circle
  outline so the diagonal fences connect and no post stands alone; it is 7
  wide, so the silhouette at the top is the base width, not wider. No player
  can stand on it, so the lantern has no outside access.
- **Newel stair, then a ladder.** A 3 x 3 newel stair is the smallest real stair
  round a centre column and fits the 5-wide shaft exactly. Carried up to the
  lantern floor, its last turn's headroom would cut 6 of the 8 floor cells round
  the lamp out of the 3 x 3 lantern room; so the stair stops at a landing 6 below
  the lantern floor and a ladder climbs the rest through a 1-block hatch. The well
  is open to the rooms at every floor (a 1..3 block drop next to the stair), as in
  most Minecraft spiral stairs; no railings round it. No trapdoor on the hatch
  (could be added).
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
  whether a ladder for the last 6 blocks is acceptable.

## Renders

`python -m blockrender scenes/greymantle/lighthouse/lighthouse.py` writes
`out/lighthouse_*.png`: iso_sea, iso_land, front (in-game Y rulers), plan_entry,
plan_keeper, plan_lantern (lamp, hatch, fence railing), section (cut through the front row of
the stair well: treads, landings, ladder), cutaway_tower (front-left quarter taken
away), cutaway_lantern (everything in front of the well's front row taken away
from y 90 up: top landing, ladder, lamp, fence railing).

## 3D export

`python scenes/greymantle/lighthouse/export_lighthouse.py [OUT_DIR] [X,Y,Z]` writes
`lighthouse.litematic`, `lighthouse.nbt`, `lighthouse_viewer.html` and
`lighthouse_placement.txt` into `out/lighthouse/`. Design y is in-game y, default
offset (0, 0, 0), so the paste corner is X -16, Y 60, Z -21 (39 x 48 x 35, one
structure tile). Set `WATER_SURFACE` to your sea level or pass an offset.
Verified with `python -m blockrender.export --info`: 10825 blocks in the
litematic and the nbt.

## Checks

`python -m unittest scenes/greymantle/lighthouse/test_lighthouse.py`: the stair
treads and headroom, the stair staying under the lantern floor, the ladder (every
rung on a solid wall, from beside the top landing up into the hatch), the walk and
climb from the door into the lantern room (2 clear rows at every step), every room
reachable from the stair, the lamp on the newel, the closed lantern with no door,
no deck, corbel or railing ring past the shaft above the setback except the fence
ring, every fence touching the glass or joining two fences that do, with nothing
under it, and the proportions (top 34..40 above the clifftop, shaft at most 7 then
5 wide, lantern as wide as the shaft).

## Block counts (10825 total)

Terrain: stone 4266, andesite 1259, water 1107, cobblestone 957 (with the plinth
and boulders), dirt 807, grass 704, gravel 558, oak leaves 256, oak log 23, dirt
path 48. Build: stone bricks 238 (+ 63 cracked, 41 mossy), glass pane 82,
deepslate tile stairs 66, deepslate bricks 58, spruce planks 57, polished diorite
29, spruce fence 28 (24 in the railing), polished andesite 24, polished andesite
stairs 24, smooth stone 22, deepslate tiles 17, stone-brick stairs 16, cobblestone
stairs 13, barrels 12, dark oak door 6 (3 doors), polished deepslate 7, ladder 6,
chests 6, lanterns 5, spruce stairs 3, chiseled stone
bricks 2, sea lanterns 2, spruce slab 2, red bed 2, bookshelves 2, and one each of
chain, deepslate-brick wall, stone-brick slab, smoker, crafting table, lectern,
cartography table.
