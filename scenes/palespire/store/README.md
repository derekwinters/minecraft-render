# Palespire store (Mason)

A shop for Palespire, written in **Mason**, the repo's text building language
(`docs/tools/mason.md`), as a test of the language. The user asked for "a
store. It will sell netherite upgrades, netherrack, cobblestone and dirt,
copper. Maybe a few other things later." (USER), then to "have the palespire
store try out the new version of the mason language" and "just build with
whatever features mason has for now. we'll upgrade the store later" (USER),
and after review to "Make it one story and a tower" (USER).
So this module uses only the words Mason has on `main`; the fuller Palespire
details wait for Mason to grow (see "What Mason can't say yet").

| File | What it is |
|---|---|
| `store.mason` | the store: nine lines of Mason, each with its source |
| `../palespire.theme` | the Palespire theme: which block each part is made of (from `roles.py`) |
| `store_mason.py` | the renders and the 3D export |
| `../../../tests/test_palespire_store.py` | the one-storey hall with 4 blocks of air, the Palespire blocks, the tower above the ridge and at least 5 : 1 |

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

- **The hall**: a 9 x 11 stone box of one storey, 4 rows of wall over its
  floor, so 4 blocks of open air to the eaves (walls y 0-3), plain stone on
  a stone brick foot, stone brick corner posts standing in for the
  pilasters. Mason has no ceiling for a one-storey box, so the shop is open
  up into the roof above the eaves.
- **The roof**: a steep deepslate brick gable (two rows up for each one in),
  its ridge front to back so the gable faces the street, ridge at y 13.
- **The tower**: a 3 x 3 tower in the front-left corner, 4 storeys from the
  ground (walls to y 18, 5 clear of the ridge), with windows on each storey
  and a steep hip (pyramid) roof of deepslate bricks to y 22: about 8 times
  as tall as it is wide, taller and slenderer than the hall, as Palespire
  towers are. There is no way up into it: Mason's tower is a lookout seen
  from outside (no ladder or stair yet, #154).
- **Doors**: a double spruce door in the middle of the front (the shop
  entrance) and another at the back (the goods door).
- **Windows**: two single windows 2 tall in every wall (where the doors and
  the tower leave room), with stone brick sills and lintels (`trim`).
- **Inside**: a spruce floor and one room, the shop (the goods are sold
  here: netherite upgrades, netherrack, cobblestone and dirt, copper, with
  room for more). There is no stockroom now: stock goes in the shop (or the
  tower, once it has a way in) until Derek says otherwise.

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
- **A door on an upper storey** (#188): a loading door and hoist; with one
  storey the goods door at the back is enough for now.
- **Shop fittings** (#172, rooms and furniture): counters, goods bays and displays (smithing tables,
  barrels, copper blocks, item frames), the shopkeeper's ledger, lanterns.
  The shop is an empty room for now.

## Measurements

Mason coordinates: the 16 x 16 plot (1 chunk) has the hall's front-left
corner at x 3, z 2 (Mason centres the house), x to the right, y up, z into
the build. The floor is level with the grass (floor blocks at y -1), the
walls start at y 0. Overall 11 x 24 x 13 blocks (wide x tall x deep) with
the roof's overhang; 694 blocks without the plot.

| Line (store.mason) | Value | Source |
|---|---|---|
| goods | netherite upgrades, netherrack, cobblestone and dirt, copper; room for later goods | USER |
| `site` | 1 x 1 chunk (16 x 16), the smallest plot | ESTIMATE |
| `box` | 9 wide, 11 deep, 4 tall per storey (7 x 9 inside, 4 blocks of open air to the eaves) | USER (height: "Interior should be 4 blocks of open air height") / ESTIMATE (footprint, after "That's way bigger than we want", from 15 x 21) |
| `storeys` | 1: the shop; walls to y 3 | USER ("Make it one story and a tower") |
| `doors` | front and back, each a pair | ESTIMATE |
| `windows` | 2 per wall, 2 tall, 1 wide | ESTIMATE |
| `trim` | stone brick sills and lintels (theme) | ESTIMATE |
| `roof` | steep deepslate brick gable (theme), ridge front to back, ridge y 13 | USER (deepslate brick roofs) / ESTIMATE (shape) |
| `tower` | front left, 3 wide, 4 storeys: walls to y 18, roof top y 22; no way up | USER (a tower) / ESTIMATE (size) |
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
- One storey and a tower, at the user's request: the stockroom and its
  stairs are gone (`stairs:` needs 2 storeys), the shop is the one floor and
  stock goes in the shop (or the tower) until Derek says otherwise; the back
  door stays as the goods door. The walls still give 4 blocks of open air
  (USER); with no ceiling word in Mason the room is open into the roof.
- The tower is 3 wide, Mason's smallest, and 4 storeys: at 3 storeys its
  walls stop level with the lower ridge (y 13), which Mason allows but which
  hides the top storey's windows behind the roof and doesn't read as a
  tower; 4 storeys stand 5 clear of the ridge. Mason gives it no way up
  (no ladder or stair into a tower yet, #154).
- No weathering: Mason's `weathered` mixes cracked and mossy blocks up the
  whole wall, and Palespire weathers only low down.
- The theme is Palespire's own (`scenes/palespire/palespire.theme`); nothing
  is read from greymantle.
