# Lighthouse on a sea-cliff headland

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward. A tapering octagonal stone lighthouse on a headland that juts out
of a 7-high sea cliff (the cliff dock's cliff), with a keeper's cottage against
its east side and a dirt path from the land. Built with the style's roles,
Canvas and parts from `scenes/greymantle/castlekit` (nothing in that folder
changed). The user gave no measurements: **every size is an ESTIMATE** (the tagged
constants in `lighthouse_kit.py`).

## Layout (x left to right along the cliff seen from the sea, y up, z into the land)

- z = 0 is the main cliff-face plane, negative z is the sea. In game x runs east and
  z south, so the sea is to the north.
- **Site**: water surface y=63, clifftop y=70 (7 high, as the cliff dock), rock
  (stone, andesite, cobblestone) under 1 dirt + 1 grass row, a few recessed face
  cells. The **headland** is x -9..16, out to z -16, front corners cut back 4;
  boulders at its foot. Land behind it x -18..28, z 0..13, with oak trees.
- **Tower** (centre cell x 0, z -9), octagonal in plan, each stage's wall the
  8-connected edge of its octagon (1 thick on the flats, a closed staircase on the
  diagonals):
  - **Stage 1**, octagon 11 wide (chamfer 3), y 70..79: 2 cobblestone plinth rows
    on a skirt of cobblestone stairs (13 wide), stone bricks (weathered as the
    style), a polished-diorite band at y 79.
  - **Ledge** at y 80: stone-brick stairs round the setback from 11 to 9.
  - **Stage 2**, octagon 9 wide (chamfer 2), y 80..88, a deepslate-brick band at
    y 84 (the watch-room floor line).
  - **Gallery**: polished-diorite deck at y 89, an octagon 15 wide (chamfer 5), on
    two rows of deepslate-brick corbels (upside-down stairs and blocks, y 87..88),
    stone-brick wall railing at y 90. The walk round the lantern is 2..3 wide and
    goes all the way round.
  - **Lantern**: octagon 7 wide (chamfer 1) of glass panes, y 90..93, with
    polished-deepslate mullions on the four diagonals; a door in the land-side
    glass onto the gallery.
  - **Roof**: stepped octagonal deepslate-tile cap, one row per stage (9, 7, 5, 3,
    1 wide), y 94..98, a deepslate-brick wall finial at y 99. **Top y 100, 30 above
    the clifftop.**
- **Floors** (walking levels, 5 apart, 4 clear rows each):
  - **y 70, store room** (smooth stone): barrels (2 high on the west flat), chests,
    a hanging lantern. Tower door in the land-side flat (z -4) with a chiseled
    block over it; a door from the cottage in the east flat (x 5).
  - **y 75, keeper's room** (spruce floor): bed, chest, two bookshelves, a table
    (top slab) with a lantern, a chair, a barrel.
  - **y 80, oil store** (spruce floor, stage 2): barrels round the walls.
  - **y 85, watch room** (spruce floor): lectern, cartography table, chest, chair;
    3 x 2 windows on all four flats.
  - **y 90, lantern room**: polished-deepslate floor, the **lamp**: a
    polished-diorite pedestal on the newel, two sea lanterns (y 91..92) and a chain
    to the roof.
- **Stair**: a **newel stair** in a 3 x 3 well round a solid deepslate-brick newel
  that runs the full height (y 70..89). The four edge cells are polished-andesite
  stair treads facing the way up, the four corners polished-andesite landings flush
  with the tread before, so each turn rises 4 and every tread has **3 clear rows**
  over it. 20 treads, 5 full turns: from the store floor (first tread y 70, on the
  land side) to a landing on the lantern floor at the same corner (y 89, walking
  y 90). The well is open at every floor: you step off at any floor from the tread
  or landing at that floor's level. A player walks from the door to the gallery
  without jumping (route checked in the build: 2 clear rows everywhere, steps of
  one, up only onto stairs).
- **Slit windows**: a 1 x 2 glass slit on the flat face behind each tread, at the
  height of a player on it, so the slits climb round the tower with the stair;
  left out where they would cut a band, the ledge, the corbels, a door, the
  watch-room windows or the cottage (7 slits).
- **Keeper's cottage** x 5..13, z -12..-6 (9 x 7), its west wall merging with the
  tower's east flat: a cobblestone course and 2 stone-brick rows (y 70..72), a
  deepslate-tile gable roof with the ridge along x (ridge y 77) butting the tower,
  stone gable end with a chimney (to y 80) over a smoker hearth. Door in the
  land-side wall (x 9), an inner door into the tower's store room, glass-pane
  windows, crafting table, chests, barrels, table and chair, a lantern post by the
  door.
- **Path**: dirt path 2 wide from the back of the land to the tower door, with a
  branch to the cottage door; a lantern post at the tower door.

## Constants (all in `lighthouse_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| CLIFF_HEIGHT | 7 | ESTIMATE (as the cliff dock's USER value) |
| WATER_SURFACE | 63 | ESTIMATE (parameter) |
| TOP, SEABED | 70, 59 | COUNT |
| LAND_X0..X1, LAND_DEPTH, WATER_REACH | -18..28, 14, 26 | ESTIMATE |
| HEAD_X0..X1, HEAD_Z0, HEAD_CHAMFER | -9..16, -16, 4 | ESTIMATE |
| TX, TZ | 0, -9 | ESTIMATE |
| BASE_W/CH, SHAFT_W/CH, SKIRT_W/CH | 11/3, 9/2, 13/4 | ESTIMATE |
| GALLERY_W/CH, CORBEL_W/CH, LANTERN_W/CH | 15/5, 13/4, 7/1 | ESTIMATE |
| ROOF_STAGES | (9, 2), (7, 2), (5, 1), (3, 0), (1, 0) | ESTIMATE |
| STOREY_RISE | 5 | ESTIMATE |
| F_STORE, F_KEEPER, F_OIL, F_WATCH, F_LANTERN | 70, 75, 80, 85, 90 | COUNT |
| PLINTH_ROWS, CORBEL_ROWS, LANTERN_ROWS, LAMP_ROWS | 2, 2, 4, 2 | ESTIMATE |
| BAND_1, LEDGE_Y, BAND_2, DECK_Y, ROOF_Y, FINIAL_Y | 79, 80, 84, 89, 94, 99 | COUNT |
| STAIR_START, STAIR_RISE_PER_TURN | corner (1, 1), 4 | ESTIMATE, COUNT |
| SLIT_H, WATCH_WIN, DOOR_SIDE | 2, 3 x 2, land side | ESTIMATE |
| COT_X0..X1, COT_Z0..Z1, COT_STONE_ROWS, COT_RIDGE, COT_DOOR_X | 5..13, -12..-6, 3, 77, 9 | ESTIMATE / COUNT |
| PATH_W, PATH_X | 2, 0..1 | ESTIMATE |

## Decisions and open questions

- **Newel stair, not a wall stair.** A stair round the inside of the wall does not
  fit an octagonal tower of this size (its corners are diagonal), and a central
  newel lets the lamp stand on top of the stair's own column. The price: the well
  is open at every floor (a 1..3 block drop next to the stair), as in most
  Minecraft spiral stairs; no railings round it.
- **Five levels**, not three: the stage-2 wall needs a floor under it at y 79, so
  the brief's store, keeper's and watch rooms gained an oil store between them.
- **Sea lantern**: a new library block (`sea_lantern`, pale blue-white, subtle
  glow) for the lamp.
- **Gallery 15 wide** so the walk goes round the lantern's diagonals; the deck
  overhangs the headland edge on the sea side.
- Open questions for the user: the real sea level and cliff height at the site,
  whether the cottage should be on the other side or detached, a white (diorite or
  calcite) tower instead of grey stone, and a bigger lamp.

## Renders

`python -m blockrender scenes/greymantle/lighthouse/lighthouse.py` writes
`out/lighthouse_*.png`: iso_sea, iso_land, front (in-game Y rulers), plan_entry,
plan_keeper, plan_gallery, section (cut through the front row of the stair well),
cutaway_tower (front-left quarter taken away), cutaway_lantern.

## 3D export

`python scenes/greymantle/lighthouse/export_lighthouse.py [OUT_DIR] [X,Y,Z]` writes
`lighthouse.litematic`, `lighthouse.nbt`, `lighthouse_viewer.html` and
`lighthouse_placement.txt` into `out/lighthouse/`. Design y is in-game y, default
offset (0, 0, 0), so the paste corner is X -18, Y 59, Z -26 (47 x 41 x 40, one
structure tile). Set `WATER_SURFACE` to your sea level or pass an offset.
Verified with `python -m blockrender.export --info`: 16840 blocks in the
litematic and the nbt.

## Checks

`python -m unittest scenes/greymantle/lighthouse/test_lighthouse.py`: the stair
treads and headroom, the walk from the door to the gallery through every floor,
the lamp on the newel, the closed lantern and the height (24..30 above the
clifftop).

## Block counts (16840 total)

Terrain: stone 6285, water 2469, andesite 1819, cobblestone 1461 (with the plinth
and boulders), dirt 1054, grass 881, gravel 826, oak leaves 259, oak log 23, dirt
path 56. Build: stone bricks 370 (+ 106 cracked, 80 mossy), polished diorite 185,
spruce planks 183, deepslate tile stairs 156, glass pane 122, deepslate bricks 80,
deepslate tiles 65, deepslate brick stairs 60, smooth stone 58, stone-brick wall
56, stone-brick stairs 28, polished deepslate 28, barrels 24, cobblestone stairs
23, polished andesite 20, polished andesite stairs 20, dark oak door 8 (4 doors),
chests 6, lanterns 5, spruce fence 4, spruce stairs 3, spruce slab 2, chiseled
stone bricks 2, red bed 2, bookshelves 2, sea lanterns 2, and one each of
crafting table, smoker, stone-brick slab, lectern, cartography table, chain,
deepslate-brick wall.
