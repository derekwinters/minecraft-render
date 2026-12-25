# Palespire store (Mason)

A shop for Palespire, written in **Mason**, the repo's text building language
(`docs/tools/mason.md`), as a test of the language. The user asked for "a
store. It will sell netherite upgrades, netherrack, cobblestone and dirt,
copper. Maybe a few other things later." (USER), then to "have the palespire
store try out the new version of the mason language" and "just build with
whatever features mason has for now. we'll upgrade the store later" (USER).
So this module uses only the words Mason has on `main`; the fuller Palespire
details wait for Mason to grow (see "What Mason can't say yet").

| File | What it is |
|---|---|
| `store.mason` | the store: ten lines of Mason, each with its source |
| `../palespire.theme` | the Palespire theme: which block each part is made of (from `roles.py`) |
| `store_mason.py` | the renders and the 3D export |
| `../../../tests/test_palespire_store.py` | the hall, the Palespire blocks, the tower above the ridge and at least 5 : 1 |

```
python -m blockrender scenes/palespire/store/store_mason.py
```

writes `out/palespire_store_iso.png` (front-left), `_iso_back.png`
(back-right), `_front.png` and `_side.png` (elevations with rulers) and
`_section.png` (front and left walls cut away), each label quoting the line
of `store.mason` it shows, the way the Mason farmhouse cottage is rendered;
and `out/palespire_store_3d/` (`.litematic`, `.nbt`, the browser viewer and
the placement note).

## What Mason covers

- **The hall**: a 9 x 11 stone box of two storeys, each 4 rows of wall over
  its floor, so 4 blocks of open air in each storey (walls y 0-8, the floor
  between at y 4), plain stone on a stone brick foot, stone brick corner
  posts standing in for the pilasters.
- **The roof**: a steep deepslate brick gable (two rows up for each one in),
  its ridge front to back so the gable faces the street, ridge at y 18.
- **The tower**: a 3 x 3 tower in the front-left corner, 5 storeys from the
  ground (walls to y 23, 5 clear of the ridge), with windows on each storey
  and a steep hip (pyramid) roof of deepslate bricks to y 27: about 9 times
  as tall as it is wide, taller and slenderer than the hall, as Palespire
  towers are.
- **Doors**: a double spruce door in the middle of the front (the shop
  entrance) and another at the back (the goods door).
- **Windows**: two single windows 2 tall in every wall on both storeys
  (where the doors, the tower and the stairs inside leave room), with stone
  brick sills and lintels (`trim`).
- **Inside**: spruce floors, the shop on the ground storey (the goods are
  sold here: netherite upgrades, netherrack, cobblestone and dirt, copper,
  with room for more), the stockroom upstairs, and a straight flight of stone
  brick stairs along the left wall between them.

## What Mason can't say yet

Left out of the store because Mason has no words for them (each is a GitHub
issue under the Mason umbrella #157):

- **Open windows** (#182). Palespire's windows are open holes; Mason needs a window
  block, so the theme gives glass panes.
- **Pointed and stepped arches** (#183): the pointed-arch panels, the stepped portal
  and pointed lancet windows; Mason's openings are rectangles.
- **Corner pilasters and set-back panels** (#184): Mason's corner posts are flush
  with the walls, and a wall is one plane.
- **Corbelled corner turrets** (bartizans) hanging off the hall's corners,
  with lit glass slits (#185).
- **Cone spires** (#186): round deepslate brick spires on the turrets, the gables and
  the tower; the tower gets Mason's hip roof instead.
- **A tower outside the box** (#187, and #154 for a way up): the design's 7 x 7 stair tower
  stood outside the hall at its front-left corner with a spiral stair inside;
  Mason's tower is a corner of the box, with no way up into it.
- **A door on an upper storey** (#188): the stockroom's loading door and hoist at
  the back; the goods door is on the ground storey instead.
- **Shop fittings** (#172, rooms and furniture): counters, goods bays and displays (smithing tables,
  barrels, copper blocks, item frames), the shopkeeper's ledger, lanterns.
  The shop is an empty room for now.

## Measurements

Mason coordinates: the 16 x 16 plot (1 chunk) has the hall's front-left
corner at x 3, z 2 (Mason centres the house), x to the right, y up, z into
the build. The floor is level with the grass (floor blocks at y -1), the
walls start at y 0. Overall 11 x 29 x 13 blocks (wide x tall x deep) with
the roof's overhang; 938 blocks without the plot.

| Line (store.mason) | Value | Source |
|---|---|---|
| goods | netherite upgrades, netherrack, cobblestone and dirt, copper; room for later goods | USER |
| `site` | 1 x 1 chunk (16 x 16), the smallest plot | ESTIMATE |
| `box` | 9 wide, 11 deep, 4 tall per storey (7 x 9 inside, 4 blocks of open air a storey) | USER (height: "Interior should be 4 blocks of open air height") / ESTIMATE (footprint, after "That's way bigger than we want", from 15 x 21) |
| `storeys` | 2: shop below, stockroom above; floor between at y 4, walls to y 8 | ESTIMATE |
| `stairs` | stone brick, 4 steps along the left wall | ESTIMATE |
| `doors` | front and back, each a pair | ESTIMATE |
| `windows` | 2 per wall, 2 tall, 1 wide | ESTIMATE |
| `trim` | stone brick sills and lintels (theme) | ESTIMATE |
| `roof` | steep deepslate brick gable (theme), ridge front to back, ridge y 18 | USER (deepslate brick roofs) / ESTIMATE (shape) |
| `tower` | front left, 3 wide, 5 storeys: walls to y 23, roof top y 27 | ESTIMATE |
| theme `walls` | stone, stone bricks at the foot | USER (stone walls) / roles.py |
| theme `floor` | spruce | roles.py (`floor`) |
| theme `door` | spruce | ESTIMATE (the castle has no doors) |
| export | hall's front-left corner at X 0, Z 0; first wall row at Y 64; front faces north | ESTIMATE (no site chosen) |

## Decisions

- The hand-written Python store (stair tower, arches, turrets, spires, six
  goods bays) was dropped for this Mason version at the user's request; it
  will come back as Mason grows.
- Shrunk after review: the user found the first version (15 x 21, 6-tall
  storeys) "way bigger than we want" and asked for 4 blocks of open air a
  storey. The hall is now 9 x 11 with `4 tall per storey` (Mason's `tall`
  is the wall above each floor, so 4 blocks of air), on one chunk. The
  windows dropped to 2 per wall, 2 tall, 1 wide to suit the smaller walls.
- The tower is 3 wide, Mason's smallest, and 5 storeys: at 4 storeys its
  walls stop level with the steep ridge (y 18), which Mason allows but which
  hides the top storey's windows behind the roof and doesn't read as a
  tower; 5 storeys stand 5 clear of the ridge.
- No weathering: Mason's `weathered` mixes cracked and mossy blocks up the
  whole wall, and Palespire weathers only low down.
- The theme is Palespire's own (`scenes/palespire/palespire.theme`); nothing
  is read from greymantle.
