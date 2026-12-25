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

- **The hall**: a 15 x 21 stone box of two storeys, each 6 rows of wall over
  its floor (walls y 0-12), plain stone on a stone brick foot, stone brick
  corner posts standing in for the pilasters.
- **The roof**: a steep deepslate brick gable (two rows up for each one in),
  its ridge front to back so the gable faces the street, ridge at y 28.
- **The tower**: a 5 x 5 tower in the front-left corner, 5 storeys from the
  ground (walls to y 33), with windows on each storey and a steep hip
  (pyramid) roof of deepslate bricks to y 39: about 8 times as tall as it is
  wide, taller and slenderer than the hall, as Palespire towers are.
- **Doors**: a double spruce door in the middle of the front (the shop
  entrance) and another at the back (the goods door).
- **Windows**: three paired windows 3 tall in every wall on both storeys
  (where the stairs inside leave room), with stone brick sills and lintels
  (`trim`).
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

Mason coordinates: the 32 x 32 plot (2 x 2 chunks) has the hall's
front-left corner at x 8, z 5 (Mason centres the house), x to the right, y
up, z into the build. The floor is level with the grass (floor blocks at
y -1), the walls start at y 0. Overall 17 x 41 x 23 blocks with the roof's
overhang; 2,736 blocks without the plot.

| Line (store.mason) | Value | Source |
|---|---|---|
| goods | netherite upgrades, netherrack, cobblestone and dirt, copper; room for later goods | USER |
| `site` | 2 x 2 chunks (32 x 32) | ESTIMATE |
| `box` | 15 wide, 21 deep, 6 tall per storey | ESTIMATE (the earlier design's hall size) |
| `storeys` | 2: shop below, stockroom above; floor between at y 6, walls to y 12 | ESTIMATE |
| `stairs` | stone brick, along the left wall | ESTIMATE |
| `doors` | front and back, each a pair | ESTIMATE |
| `windows` | 3 per wall, 3 tall, 2 wide | ESTIMATE |
| `trim` | stone brick sills and lintels (theme) | ESTIMATE |
| `roof` | steep deepslate brick gable (theme), ridge front to back, ridge y 28 | USER (deepslate brick roofs) / ESTIMATE (shape) |
| `tower` | front left, 5 wide, 5 storeys: walls to y 33, roof top y 39 | ESTIMATE |
| theme `walls` | stone, stone bricks at the foot | USER (stone walls) / roles.py |
| theme `floor` | spruce | roles.py (`floor`) |
| theme `door` | spruce | ESTIMATE (the castle has no doors) |
| export | hall's front-left corner at X 0, Z 0; first wall row at Y 64; front faces north | ESTIMATE (no site chosen) |

## Decisions

- The hand-written Python store (stair tower, arches, turrets, spires, six
  goods bays) was dropped for this Mason version at the user's request; it
  will come back as Mason grows.
- No weathering: Mason's `weathered` mixes cracked and mossy blocks up the
  whole wall, and Palespire weathers only low down.
- The theme is Palespire's own (`scenes/palespire/palespire.theme`); nothing
  is read from greymantle.
