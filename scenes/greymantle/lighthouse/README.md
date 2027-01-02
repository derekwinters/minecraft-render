# Lighthouse on a sea-cliff headland

A standalone build in the `greymantle` style, not part of the castle ward: a tall
round stone lighthouse on a headland that juts out of a 7-high sea cliff (the
cliff dock's cliff), with a small keeper's cottage against its east side and a
dirt path from the land. It is written in Mason:
`lighthouse_round.mason.yaml` (its `headland:` the cliff, the sea and the
trees; its `lighthouse:` and `keeper's cottage:` the buildings; `furniture:`
the rooms), with `lighthouse_round.mason.toml` naming its pictures and 3D
files. No measurements were given, only the brief of a tall, skinny tower:
**every size is an ESTIMATE**.

## Layout (world X, Y, Z: x left to right along the cliff seen from the sea, y up, z into the land)

- z = 0 is the main cliff-face plane, negative z is the sea. In game x runs east and
  z south, so the sea is to the north.
- **Site**: water surface y=63 (2 deep over a gravel bed at y 60), clifftop y=70
  (7 high, as the cliff dock), rock (stone, andesite, cobblestone) under 1 dirt +
  1 grass row, a few recessed face cells. The **headland** is x -8..12, out to
  z -13, front corners cut back 3; boulders at its foot. Land behind it x -16..22,
  z 0..13, with oak trees.
- **Tower** (centre cell x 0, z -7). Every footprint is a true Minecraft circle
  (symmetric both ways, the columns have the row widths) with a **3-block flat on
  each cardinal face**, so it reads round; the walls are filled solid from the
  circle to the interior, **2 thick** on every face, and no two wall cells meet
  only at a corner:
  - **Skirt**: an 11-wide circle of cobblestone stairs round the foot (y 70),
    rows 3-7-9-9-11-11-11-9-9-7-3.
  - **Stage 1**, 9 wide (rows 3-7-7-9-9-9-7-7-3), y 70..84: 2 cobblestone plinth
    rows, stone bricks (weathered as the style), a deepslate-brick band at y 79
    (the watch-room floor line) and a polished-diorite band at y 84.
  - **Ledge** at y 85: stone-brick stairs round the setback from 9 to 7 (1 cell,
    2 on the diagonal steps).
  - **Stage 2**, 7 wide (rows 3-5-7-7-7-5-3), y 85..98, a polished-diorite band at y 92.
  - **Sill**: a deepslate-brick row at y 99 on the shaft wall, at the lantern floor
    level inside (the stair's top). No gallery: the shaft runs straight up into the
    lantern, so nothing rings out past the 7-wide silhouette.
  - **Lantern**: a 7-wide circle of glass panes (rows 3-5-7-7-7-5-3, 13 cells
    inside), y 100..103, flush with the shaft, no door. Its ring is joined edge to
    edge (2 cells on each diagonal step), so the panes connect all the way round.
  - **Nothing outside the glass**: no walkway, no railing, no fences; the glass
    stands straight on the sill.
  - **Roof**: a stepped deepslate-tile cap of round rows, one row per stage (7, 5,
    3 wide), y 104..106, a deepslate-brick wall finial at y 107. **Top y 108, 38
    above the clifftop**, 9 wide at the base: about 4 times as tall as it is wide.
- **Rooms** in stage 1, on the 12 cells round the stair well (3 along each flat),
  walking levels 5 apart:
  - **y 70, store room** (smooth stone): barrels (2 high on the west flat), chests,
    a hanging lantern. Tower door in the land-side flat (z -3) with a chiseled
    block over it; a door from the cottage in the east flat. Both doors sit in the outer cell of
    the 2-thick wall with a 1 x 2 passage behind them.
  - **y 75, keeper's room** (spruce floor): bed, chest, two bookshelves, a table
    (top slab) with a lantern, a chair, a barrel.
  - **y 80, watch room** (spruce floor): lectern, cartography table, chest, chair;
    1 x 2 windows on all four flats (glass in the outer cell, the inner cell open
    as a deep reveal). Its ceiling is the stage 2 wall.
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
  leaves the 3 x 3 round the newel open, so the stair's top (the last tread at
  x 1, z -7, y 99 and the top landing at x 1, z -6) and a floor cell on each
  flat of the 7-wide lantern give 6 cells to stand on round the stairwell
  opening, with the newel and lamp in the middle.
- **Slit windows**: a 1 x 2 glass slit on the flat face behind each tread, at the
  height of a player on it, so the slits climb round the tower with the stair;
  left out where they would cut a band, the ledge, a door, the watch-room
  windows, the sill or the cottage (14 slits). Each has its pane in the outer
  cell of the wall and the inner cell left open.
- **Keeper's cottage** x 4..10, z -9..-5 (7 x 5), its west wall on the tower's
  east flat: a cobblestone course and 2 stone-brick rows (y 70..72), a
  deepslate-tile gable roof with the ridge along x (ridge y 76) butting the tower,
  stone gable end with a chimney (to y 78) over a smoker hearth. Door in the
  land-side wall (x 7), an inner door into the tower's store room, glass-pane
  windows, crafting table, chests, barrel, table and chair, a lantern post by the
  door. Its ridge is only 6 above the clifftop, so the tower rises 32 clear
  above it.
- **Path**: dirt path 2 wide from the back of the land to the tower door, with a
  branch to the cottage door; a lantern post at the tower door.

The Mason file's frame is this one moved by (16, -70, 21): x and z count
from the site's front-left corner (world X -16, Z -21), y 0 is the clifftop's
walking level (Y 70). The sidecar's placement offset puts it back.

## Design notes

- **Round profile.** For 9 wide, 3-7-7-9-9-9-7-7-3 is the only true circle with a
  3-block flat on each face and smooth steps (2, then 1, then 1, then 2 round each
  quarter); the octagon 3-5-7-9-9-9-7-5-3 has long 45-degree runs and reads as an
  octagon. For 7 wide, 3-5-7-7-7-5-3 is the only circle with 3-block flats.
- **Walls 2 thick.** The rooms (5 x 5 less the corners) and the 3 x 3 well need
  the 9- and 7-wide circles round them; the walls are filled solid from the circle
  to the interior, so openings go through the whole wall: the doors in the outer
  cell with a passage behind, the windows and slits with the pane outside and a
  deep reveal inside.
- **No gallery, no fence.** The top has no outward ring and no walkway; a
  deepslate-brick sill row marks the line between shaft and lantern, and the
  lantern is bare glass on the sill, flush with the shaft. It has no outside
  access. Mullions on the diagonals would read as a closed room with windows,
  so the glass runs all the way round.
- **Spiral stair all the way up.** A 3 x 3 newel stair is the smallest real stair
  round a centre column. It runs all the way into the lantern room (30 treads,
  7.5 turns, no ladder); the lamp stands on the newel, which rises through the
  stairwell opening as its column, clear of every step's headroom. The well is
  open to the rooms at every floor and to the lantern room (a drop next to the
  stair), as in most Minecraft spiral stairs; no railings round it.
- **Slab landings.** The 30 landings (the 29 corner landings and the top landing
  in the lantern floor) are top-half polished-andesite slabs: every walking level
  is that of a full block, and each landing's underside rises half a block,
  giving 3.5 clear rows beneath. The only solid core is the newel.
- **Three rooms**, small: the keeper's room and watch room are the 12 cells round
  the well, so the bed, chest and bookshelves stand on the flats the stair does
  not meet and are used from the next cell; the upper shaft holds only the stair.
- **Sea lantern**: a library block (`sea_lantern`, pale blue-white, subtle glow)
  for the lamp.
- Open questions: the real sea level and cliff height at the site, whether the
  cottage should be on the other side or detached, a white (diorite or calcite)
  tower instead of grey stone, red-and-white stripes, and a bigger lamp.

## Renders

`python -m blockrender.mason build scenes/greymantle/lighthouse/lighthouse_round.mason.yaml`
writes `out/lighthouse_round_*.png`: iso_sea, iso_land, front, plan_entry
(the round base, 3-block flats, skirt), plan_keeper, plan_shaft (the three
nested circles) and plan_lantern (lamp, stairwell opening, the glass ring);
the sidecar keeps the tower cutaway but does not draw it.

## 3D export

The same build writes `lighthouse_round.litematic`, `.nbt`, `_viewer.html`
and `_placement.txt` into `out/lighthouse_round/`, placed at world Y (the
clifftop Y 70): the paste corner is X -16, Y 60, Z -21 (39 x 48 x 35, one
structure tile), 11460 blocks. Change the sidecar's offset to put the sea's
surface on your world's.

## Checks

`tests/test_mason_lighthouse.py`: the headland's rock, sea and trees, the
round rows of every stage, the stair from the door to the lantern floor with
three clear rows over every tread and no ladder, every landing a top-half
slab, the lamp on the newel, the cottage on the east flat, and the export's
corner and block count.
