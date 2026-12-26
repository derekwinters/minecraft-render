# Palespire tower hall (Mason)

A one-storey stone hall with a slender corner tower, written in **Mason**,
the repo's text building language (`docs/tools/mason.md`), as a test of the
language. It can serve as a shop, workshop, guild hall or anything else a
hall with a tower suits.

It was first designed as a store: the user asked for "a store. It will sell
netherite upgrades, netherrack, cobblestone and dirt, copper. Maybe a few
other things later." (USER), then to "have the palespire store try out the
new version of the mason language" and "just build with whatever features
mason has for now. we'll upgrade the store later" (USER), and after review
to "Make it one story and a tower" and "Try a smaller box and more shallow
roof pitch. Probably shorter tower too" and "Try 2 storey tower not 3"
(USER). Derek then asked for a generic name: "This could be a lot of things
besides just a store." (USER), so the module is the tower hall, and the
store is its first intended use.
So this module uses only the words Mason has on `main`; the fuller Palespire
details wait for Mason to grow (see "What Mason can't say yet").

| File | What it is |
|---|---|
| `tower_hall.mason` | the tower hall: nine lines of Mason, each with its source |
| `../palespire.theme` | the Palespire theme: which block each part is made of (from `roles.py`) |
| `tower_hall_mason.py` | the renders and the 3D export |
| `../../../tests/test_palespire_tower_hall.py` | the 7 x 9 one-storey hall with 5 rows of air (no ceiling), the Palespire blocks with the roof not steep, the 2-storey tower with its walls above the ridge |

```
python -m blockrender scenes/palespire/tower_hall/tower_hall_mason.py
```

writes `out/palespire_tower_hall_iso.png` (front-left), `_iso_back.png`
(back-right), `_front.png` and `_side.png` (elevations with rulers) and
`_section.png` (front and left walls cut away), each label quoting the line
of `tower_hall.mason` it shows, the way the Mason farmhouse cottage is rendered;
and `out/palespire_tower_hall_3d/` (`.litematic`, `.nbt`, the browser viewer and
the placement note).

## What Mason covers

- **The hall**: a 7 x 9 stone box of one storey, 5 rows of wall over its
  floor, so 5 blocks of open air to the eaves (walls y 0-4), plain stone on
  a stone brick foot, stone brick corner posts standing in for the
  pilasters. Mason has no ceiling under a roof (#204), so the hall is open
  up into the roof above the eaves; Derek's 4 rows of air with a ceiling on
  row 5 is the extra wall row for now.
- **The roof**: a deepslate brick gable at Mason's normal pitch (one row up
  for each one in; the line says `not steep` to turn off the theme's steep),
  its ridge front to back so the gable faces the street, ridge at y 8.
- **The tower**: a 3 x 3 tower in the front-left corner, 2 storeys from the
  ground (walls to y 10, 2 rows above the ridge at y 8), with windows on
  each storey and a hip (pyramid) roof of deepslate bricks at the same
  normal pitch to y 12, 4 above the ridge: about 4 times as tall as it is
  wide (13 : 3), the tallest part of the hall. There is no way up into it: Mason's tower is a lookout seen
  from outside (no ladder or stair yet, #154).
- **Doors**: a single spruce door in the middle of the front (the
  entrance) and another at the back (the goods door).
- **Windows**: two single windows 3 tall in every wall, one each side of
  the door on the front and back, with stone brick sills and lintels
  (`trim`).
- **Inside**: a spruce floor and one room, the hall. As a store (its first
  intended use) the goods are sold here: netherite upgrades, netherrack,
  cobblestone and dirt, copper, with room for more. There is no stockroom
  now: stock goes in the hall (or the tower, once it has a way in) until
  Derek says otherwise.

## What Mason can't say yet

Left out of the tower hall because Mason has no words for them (each is a GitHub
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
- **A ceiling under the roof** (#204): Derek wants 4 rows of air and a
  flat ceiling on row 5 with the roof above; Mason's one-storey roof sits
  on the walls, and a half storey (a floor on row 5) can't have a tower yet,
  so the walls are 5 rows tall and open to the roof.
- **A door on an upper storey** (#188): a loading door and hoist; with one
  storey the goods door at the back is enough for now.
- **Fittings** (#172, rooms and furniture): for the store, counters, goods
  bays and displays (smithing tables, barrels, copper blocks, item frames),
  the shopkeeper's ledger, lanterns; other uses would want their own. The
  hall is an empty room for now.

## Measurements

Mason coordinates: the 16 x 16 plot (1 chunk) has the hall's front-left
corner at x 4, z 3 (Mason centres the house), x to the right, y up, z into
the build. The floor is level with the grass (floor blocks at y -1), the
walls start at y 0. Overall 9 x 14 x 11 blocks (wide x tall x deep) with
the roof's overhang; 379 blocks without the plot.

| Line (tower_hall.mason) | Value | Source |
|---|---|---|
| goods (as a store) | netherite upgrades, netherrack, cobblestone and dirt, copper; room for later goods | USER |
| `site` | 1 x 1 chunk (16 x 16), the smallest plot | ESTIMATE |
| `box` | 7 wide, 9 deep, 5 tall per storey (5 x 7 inside, 5 blocks of open air to the eaves, no ceiling) | USER (height: "Is it 4 blocks high before starting the ceiling on 5?"; Mason has no ceiling yet, #204) / ESTIMATE (footprint, after "Try a smaller box", from 9 x 11) |
| `storeys` | 1: the hall; walls to y 4 | USER ("Make it one story and a tower") |
| `doors` | front and back, 1 wide, centred | ESTIMATE |
| `windows` | 2 per wall, 3 tall, 1 wide | ESTIMATE (3 tall on the taller wall) |
| `trim` | stone brick sills and lintels (theme) | ESTIMATE |
| `roof` | deepslate brick gable (theme), `not steep`, ridge front to back, ridge y 8 | USER (deepslate brick roofs; "more shallow roof pitch") / ESTIMATE (shape) |
| `tower` | front left, 3 wide, 2 storeys: walls to y 10, roof top y 12; no way up | USER (a tower; "Probably shorter tower too"; "Try 2 storey tower not 3") / ESTIMATE (width) |
| theme `walls` | stone, stone bricks at the foot | USER (stone walls) / roles.py |
| theme `floor` | spruce | roles.py (`floor`) |
| theme `door` | spruce | ESTIMATE (the castle has no doors) |
| export | hall's front-left corner at X 0, Z 0; first wall row at Y 64; front faces north | ESTIMATE (no site chosen) |

## Decisions

- Named the **tower hall** at Derek's request ("This could be a lot of
  things besides just a store."): the module was `store` (`store/store.mason`,
  `out/palespire_store_*`) and is now `tower-hall` (`tower_hall/tower_hall.mason`,
  `out/palespire_tower_hall_*`). The build is unchanged; the store is its
  first intended use.
- The hand-written Python store (stair tower, arches, turrets, spires, six
  goods bays) was dropped for this Mason version at the user's request; it
  will come back as Mason grows.
- Shrunk after review: the user found the first version (15 x 21, 6-tall
  storeys) "way bigger than we want" and asked for 4 blocks of open air a
  storey. The hall became 9 x 11 with `4 tall per storey` (Mason's `tall`
  is the wall above each floor, so 4 blocks of air), on one chunk. The
  windows dropped to 2 per wall, 2 tall, 1 wide to suit the smaller walls.
- One storey and a tower, at the user's request: the stockroom and its
  stairs are gone (`stairs:` needs 2 storeys), the hall is the one floor and
  stock goes in the hall (or the tower) until Derek says otherwise; the back
  door stays as the goods door. The walls still give 4 blocks of open air
  (USER); with no ceiling word in Mason the room is open into the roof.
- Smaller, shallower and shorter, at the user's request ("Try a smaller
  box and more shallow roof pitch. Probably shorter tower too"): the box
  went from 9 x 11 to 7 x 9 (still 4 blocks of open air), the roof line
  says `not steep` so it climbs one row for each one in (ridge y 13 down to
  y 7), and the tower dropped from 4 storeys to 3. The theme keeps `steep`
  (only the tower hall uses the theme so far); its line turns it off,
  as Mason's docs show. The doors went from pairs to single doors so each
  sits in the middle of the 7-wide wall with a window either side (a 2-wide
  door can't be centred in an odd wall).
- A row taller, after Derek's "That building feels too low. Is it 4 blocks
  high before starting the ceiling on 5?": he wants 4 rows of air, a ceiling
  on row 5 and the roof above. Mason can't put a ceiling under a roof: a
  half storey (`4 tall, 1 tall upstairs` with `storeys: 2`) would lay a floor
  on row 5 but adds a knee wall and is refused with a tower. So the box is
  `5 tall per storey`: 5 rows of air open to the roof, the eaves and ridge
  one row higher (ridge y 7 to y 8), and the gap is #204. The windows went
  from 2 to 3 tall to suit the taller wall (the tower's too).
- The tower is 3 wide, Mason's smallest, and 2 storeys, after Derek's "Try
  2 storey tower not 3": its walls (y 10) stand 2 rows above the ridge
  (y 8) and its hip roof tops out at y 12, about 4 : 1 (13 over 3 wide).
  That is below the palespire 5 : 1 and the earlier test's "at least 3 rows
  clear of the ridge"; the tests now follow the user's choice (2 storeys,
  walls above the ridge at all, roof top the highest point). Mason gives it no way up
  (no ladder or stair into a tower yet, #154).
- No weathering: Mason's `weathered` mixes cracked and mossy blocks up the
  whole wall, and Palespire weathers only low down.
- The theme is Palespire's own (`scenes/palespire/palespire.theme`); nothing
  is read from greymantle.
