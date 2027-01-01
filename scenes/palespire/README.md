# Palespire

The *palespire* style is a stone gothic castle look, built from one reference
picture: two tall square towers joined by a lower,
crenellated curtain wall. Each tower shaft has a 2-block pilaster on every
corner, running from the ground to the belfry; between them the panel is set
back and closed by a stepped pointed arch, with a quatrefoil, two tall
lancets and a column of small slit windows on each side of them in a second, deeper recess (on the front and back faces). On top, a 3 x 3 turret over each corner
overhangs the shaft and hangs a stepped corbel down the pilaster; the belfry
walls between the turrets carry yellow-lit slits. Deepslate brick eaves, a
spire on every corner turret, a smaller central storey with turrets and
spires in its corners and the tallest spire in the middle.

It is a separate style from greymantle: its own palette (`roles.py`), its own
Mason files (`castle/tower.mason.yaml`, `castle/castle.mason.yaml`, built by
the `gothic tower:` and `twin towers:` words) and its own pages. "Palespire" is a working name.

On `main` the style holds these modules:

- **Twin-tower castle** (`castle/`): the two towers and the curtain wall.
- **Tower**: one tower on its own, to reuse in other layouts
  (`castle/tower.mason.yaml`, the file the castle builds its two towers from).
- **Tower hall** (`tower_hall/`): a one-storey stone hall with a gently
  pitched deepslate brick gable and a slender 2-storey corner tower, written
  in Mason's YAML form (`tower_hall/tower_hall.mason.yaml`) with only the words Mason has so
  far. First designed as a store (netherite upgrades, netherrack,
  cobblestone and dirt, and copper), it can serve as a workshop, guild hall
  and so on. See `tower_hall/README.md` for what Mason can't say yet.
- **Glassmaker**, **Brewery** and **Stonemason** (`workshops/`): work
  buildings to grow the town round the castle towers, written in Mason
  (`workshops/<name>.mason.yaml`). One family of compact stone halls (walls 5 rows to the eaves,
  the ceiling on row 5, corner pilasters, corbel tables, pointed openings,
  deepslate brick roofs) with three outlines: the glassmaker's stained glass
  gable and smoking kilns (the one Palespire building with glass), the
  brewery's round tower and smoking spire, the stonemason's open work bay,
  stone yard and crane. Each is a villager workplace (glassmaker: librarian,
  brewery: cleric, stonemason: mason); the rest of the interior is plain and
  can change to other crafting. See
  `workshops/README.md`.
- **Workshop street**: the three side by side along a path, a castle tower at
  one end for scale.
- **Mining quarry** (`quarry/`): a small stepped stone pit with a timber
  crane tower standing on its floor, shoring on its sheer walls, loose stone
  piles, and a small 7 x 7 quarry house on the rim (a workshop hall written in
  Mason, `quarry/quarry_house.mason.yaml`, with a stonecutter for a mason),
  stamped into the scene `quarry/quarry.py`. See `quarry/README.md`.
- **Cottage**, **Family house**, **Townhouse** and **Apartments** (`homes/`):
  four homes written in Mason (`homes/<name>.mason.yaml`), one family of stone houses
  (corner pilasters, pointed doors and windows, 45-degree deepslate brick
  roofs, storeys of 4 rows) told apart by size, shape and height: a 9 x 9
  cottage with a corbelled corner turret (spire tip y 18), a 12 x 9 family
  house with twin corner towers (spires y 24), a narrow 8 x 11 townhouse
  of 3 storeys with a round stair turret (spire tip y 32) and a 13 x 8
  mini apartment building of three flats for three tenants, crow-stepped
  gables and a shared stair turret on its front (spire tip y 27). Furnished (beds,
  kitchen and hearth, storage, a table), with clear walkways and every
  walking cell lit to 8 or more. See `homes/README.md`.
- **Homes side by side**: the four homes along a path, the tower hall at one
  end for scale (`homes/homes_street.py`).
- **Animal farm** (`animal_farm/`): a small village livestock farm written in
  Mason (`animal_farm/animal_farm.mason.yaml`): an 11 x 9 stone byre-barn of 2
  storeys (ridge y 14) with corner pilasters, pointed barn and hay doors, a
  hoist beam and a 3 x 3 corbelled corner turret (spire tip y 17); four cow
  stalls and a ladder to a hay loft inside; in front a 3-wide path between
  four fenced pens for cows, pigs, sheep and chickens (a little coop with a
  pointed roof and spire finial), each with a gate onto the path. The animals
  are a proposal (the user named none). See `animal_farm/README.md`.
- **Enchanting house** (`enchanting_house/`): a standalone enchanting
  building written in Mason (`enchanting_house/enchanting_house.mason.yaml`),
  a slender 9 x 9 stone tower-house of the homes' family (11 x 11 over its
  corner pilasters) with the castle tower's crown at village scale: a
  corbelled turret and spire on every corner round a round lantern storey
  under the tallest spire (tip y 34), and a round stair turret to the roof
  deck (spire tip y 32). A work floor (anvil, grindstone, smithing table,
  chests), a library (bookshelves, lectern, brewing stand) and, over them,
  a two-storey enchanting chamber lit by twin lancets under a stepped
  quatrefoil on three faces, its table in a ring of all 15 bookshelves
  (level 30). See `enchanting_house/README.md`.
- **Mill and granary** (`mill/`): food processing and storage. A slender
  square stone windmill tower (corner pilasters, string courses, open slits,
  a deepslate brick pyramid cap, four sails on its front) with five floors
  joined by a ladder and a grindstone millstone driven by an upright shaft,
  against a granary hall (a workshop hall written in Mason,
  `mill/granary.mason.yaml`) with a bake oven corner, a composter for a
  farmer, a grain loft under the roof and a cool storage cellar, each reached
  by a stair; every room lit. Stamped into the scene `mill/mill.py`. See
  `mill/README.md`.

Mason buildings take their blocks from the style's theme,
`palespire.theme` (`theme: palespire`): stone walls on a stone brick foot,
stone brick corners and trim, spruce floors and a steep deepslate brick roof,
from the roles below.

Render and export with

```
python -m blockrender.mason build scenes/palespire/castle/
python -m blockrender.mason build scenes/palespire/tower_hall/tower_hall.mason.yaml
python -m blockrender.mason build scenes/palespire/workshops/
python -m blockrender scenes/palespire/workshops/workshop_street.py
python -m blockrender scenes/palespire/quarry/quarry.py
python -m blockrender.mason build scenes/palespire/homes/
python -m blockrender scenes/palespire/homes/homes_street.py
python -m blockrender.mason build scenes/palespire/animal_farm/animal_farm.mason.yaml
python -m blockrender.mason build scenes/palespire/enchanting_house/enchanting_house.mason.yaml
python -m blockrender scenes/palespire/mill/mill.py
```

## What makes it Palespire

Palespire shares its materials with greymantle: stone, stone bricks, stone
brick stairs and deepslate bricks are in both. It is told apart by shape,
design and proportion, not by its blocks. A new Palespire module keeps these
rules (numbers from `castle/tower.mason.yaml` and `castle/castle.mason.yaml`):

- **Tall and slender.** An 11-wide tower is 54 tall to its tallest tip
  (y 0-53), about 5 : 1, with the eaves at y 33 and three spire tiers whose
  tips are at y 42, 48 and 53, so about two fifths of the height is roof and
  spires. Greymantle's towers are squatter: its 8 x 8 corner tower walls stop
  at walking level + 11 with the deck at + 12 (about 1.5 : 1), the tall tower
  house is 8 x 10 with 24 wall rows (`styles/greymantle.json`), the watch
  tower is 7 wide with its finial top at y 31 (`watch-tower/watch_tower.mason.yaml`),
  and the 11-wide enchanting bell tower stands 45 rows from its walking
  level to its finial (`enchant_tower_j11.py`), 9 less than a Palespire tower
  of the same width. Only the 100-block ward keep is taller, and it is 24
  wide and steps in by tiers (`greymantle/ward-keep/keep.mason.yaml`, about 4 : 1).
- **Square towers with corner pilasters.** A 2 x 2 pilaster on every corner
  from the ground to the turrets; between them the panel is set back 1 and
  closed by a stepped pointed arch, over a plinth flush with the pilasters.
- **A second, inset wall in the arch.** Set back 1 more, it holds twin
  lancets, a stepped quatrefoil with stairs in its corner cells, and a column
  of half-block slits by the reveals, each a pair of stairs.
- **Corbelled corner turrets (bartizans).** A 3 x 3 turret over each corner,
  overhanging by 1 on both axes, on a stepped corbel hanging 3 rows down the
  pilaster, with a lit slit in each outer face; lit slits in the belfry walls
  between them.
- **Clusters of round cone spires.** Each tower carries nine: one on each
  corner turret, a smaller central storey with a turret and spire in each
  corner, and the tallest spire in the middle. Every spire is one round,
  single-peak cone of deepslate brick stairs, with no flare.
- **Curtain walls of inset arched bays.** A flat face with recessed bays
  under one-row stair heads, machicolation corbels, a 1-row stone brick band
  and a deepslate brick crenellation, lower than the towers and set back.
- **Open windows.** Every window is an open hole with no glass; only the
  belfry and turret slits are lit glass. The glassmaker (`workshops/`) is one
  exception: its windows are stained glass, to show off its work. The homes
  (`homes/`) are the other: lived-in rooms, so their windows are glazed with
  glass panes to keep the lit rooms mob-safe; the enchanting house
  (`enchanting_house/`) glazes its lancets for the same reason. The animal farm's byre
  (`animal_farm/`) keeps its loft windows open but sets iron bars in the
  ground-floor ones, so the cows can't step out.

## Palette roles

Scenes ask for a role, never a block (`roles.py`). There is one palette,
`stone`. The picture is mostly plain stone with deepslate brick roofs
(USER), and the curtain wall's parapet is deepslate brick over a
stone brick band (USER). Where the rest of the stone brick trim goes follows
the picture.

| Role | Block | Used for |
|---|---|---|
| `wall` | stone (USER) | shafts, pilasters, belfry walls, turrets, central storeys, curtain wall |
| `wall_stairs` | stone stairs (USER) | the quatrefoil's four corner cells, the stair pairs of the small slit windows, the half steps of the curtain wall's bay heads |
| `base` | stone bricks | the 4-row plinth between the pilasters; the curtain wall's stepped foot |
| `ledge` | stone brick slab | the ledge on the plinth top, in front of the recessed panel |
| `frame` | stone bricks | the outer step of the pointed-arch reveal (the ring around the inner recess) |
| `corbel` / `corbel_block` | stone brick stairs / stone bricks | the stepped corbels under the corner turrets |
| `trim` / `trim_corbel` | stone bricks / stone brick stairs | the curtain wall's band and machicolation corbels |
| `parapet` | deepslate bricks (USER) | the curtain wall's crenellated parapet: its 1-row base and the merlons |
| `foot_stairs` | stone brick stairs | the curtain wall's stepped bay sills and pier plinths |
| `roof` / `roof_stairs` | deepslate bricks / deepslate brick stairs (USER) | eaves, roof decks, the round spire rows |
| `roof_slab` | deepslate brick slab (USER) | spare role for caps |
| `roof_wall` | deepslate brick wall (USER) | the thin top of every spire |
| `finial` | chain | the thin spike on every spire tip |
| `window_lit` | yellow stained glass | belfry and turret slits (light them from inside in game) |
| `floor`, `ladder` | spruce planks, ladder | interiors |
| `growth`, `ground` | oak leaves, grass | leafy growth at the foot, the plot |

The workshops, the homes, the animal farm and the enchanting house, written in Mason, take their walls, foot, trim, roof, floor
and door from `palespire.theme` and name their other blocks (stained glass,
kilns, casks, the stone yard's stock, the farm's fences, hay and coop) on their own lines
(`workshops/*.mason.yaml`, `homes/*.mason.yaml`, `animal_farm/animal_farm.mason.yaml`,
`enchanting_house/enchanting_house.mason.yaml`).

Weathering (seeded), low down only, as in the picture: mossy stone bricks
replace 6 % of the stone up to y 5, and 25 % mossy and 10 % cracked stone
bricks in the plinth.

The arch frames and recesses look dark in the picture because of their depth
and shadow, not a dark block: they are stone and stone bricks set back in two
layers. The windows are the same (USER): open holes, no glass and no dark
block; only the belfry and turret slits are glass (yellow, lit).

## Measurements

The only stated size is the tower base, **11 blocks wide (USER)**: the outer
face of one corner pilaster to the other. Everything else was measured in
pixels in the reference (572 x 1024 px) and scaled. Sources: USER = stated by
the user, COUNT = counted in the picture, ESTIMATE = measured and scaled, or
assumed.

**Scale.** The towers are seen corner-on from near the ground. Across the left
tower's front face (x 143 to 262 px, 119 px for 11 blocks) a block is 10.8 px.
Up the tower, details that are one block square in game (the glass panes of
the belfry slits, the quatrefoil's arms, the plinth openings, the stair tiers
of the spires) are 10.5-11 px tall, so the vertical scale is the same, about
10.8 px per block near the ground and 10.5 near the top. The left tower's
ground line is at 736 px (the plinth foot) and its tallest finial top at
153 px: 583 px = 54 rows (y 0-53). Heights below are (736 - px) / 10.8,
the height of that line above the ground in blocks, rounded to a block
boundary; the belfry details come out 0.5-0.8 above the chosen boundary,
which keeps the corbels, turrets and slits in step with the side-by-side
sheet (the ground line is partly hidden by grass). The curtain wall stands further back: its foot is at about 725 px
and it measures 10.5-10.6 px per block.

*Correction.* The first version read 13.8 px per block up the tower (from
treating both visible faces as one foreshortened square), which made every
height about 20 % too low: a 42-tall tower with a 22-row shaft. The square
details above show that the picture is not stretched vertically, so the tower
is now 54 tall with a 28-row shaft.

| Constant (the first builder's name; now a part of `gothic tower:` or `curtain wall:`) | Value | Source | Pixels |
|---|---|---|---|
| `TOWER_W` | 11 | USER | stated; 119 px across the front face |
| `TOWER_D` | 11 | ESTIMATE | assumed square; both visible faces carry the same pattern |
| `PIER_W` | 2 | COUNT | corner pilasters 22 px (145-167) and 20 px (242-262) wide on the front face |
| `PANEL_SET` | 1 | ESTIMATE | the right pilaster's reveal shows as a 9-11 px dark strip (231-242) on a face that recedes at 8.6 px per block |
| `RECESS_U` | panel x 2-8 (7 wide) | COUNT | 75 px between the pilasters (167-242) |
| `PLINTH_H` | 4 (y 0-3), flush with the pilasters | ESTIMATE | plinth top at 688 px: 48 px = 4.4 rows; its lit top band shows it stands in front of the panel |
| `PLINTH_HOLE_U`, `PLINTH_HOLE_Y` | x 2, 4, 6, 8; y 0-2; open through the 3-thick wall (x 4 and 6 into the room under the first floor, x 2 and 8 end against the side walls) | COUNT / ESTIMATE | 4 openings 10 px wide at 167, 190, 211, 232 px (2-block pitch); 700-732 px tall = 3 rows |
| `ARCH_SPRING`, apex | jambs to y 23, pointed head y 24-26 | ESTIMATE | the stepped arch line turns at 472 px (24.4) and peaks at 440 px (27.4); it steps 1 across per 1 up (3 blocks over 32 px) |
| `INNER_U`, `INNER_SPRING` | x 2-8 (7 wide, the panel's full width), jambs to y 22, head y 23 (x 3-7), 24 (x 4-6), apex y 25 (x 5) | ESTIMATE / USER | symmetric, a slit column on each side of the lancets (USER: every outer wall is symmetric, with slit windows on both sides of the lancets); on both sides it meets the pilaster's 2-deep reveal, as the picture shows on the right; the outer panel's frame rings the head 1 block wide; modelled as a second recess 1 deeper |
| `LANCET_U`, `LANCET_Y` | x 4 and 6, y 8-17 (10 tall) | COUNT / ESTIMATE | two 11 px wide lancets with a mullion; 535-645 px = 8.4-18.6 (the top includes the pointed tips) |
| `QUATREFOIL_Y`, `QUATREFOIL_ROWS` | y 20-23, rows 1-3-3-1 | COUNT / ESTIMATE | 33 px wide, arms 11 px; 469-512 px = 20.7-24.7 |
| `QUATREFOIL_STAIRS` | the four cells beside the 1-wide arms are stone stairs, open quarter toward the opening | USER | the outline steps in half blocks: 3, 2 and 1 wide (33, 22 and 11 px) |
| `PUTLOG_U`, `PUTLOG_H`, `PUTLOG_Y` | x 2 and x 8 (the inset wall's edge cells, by the pilasters' reveals), on every face; each a 1 x 2 cell; y 6-7, 9-10, 12-13, 15-16, 18-19, 21-22 | USER / COUNT / ESTIMATE | USER: x 3 and x 7, beside the lancets, are plain full blocks and the slits move out to x 2 and x 8, where the picture's column sits (stone 10 px from the lancet's edge at 210 px, slit 221-224 px, stone 4 px to the reveal at 229 px). At depth 2 a face's x 8 is the next face's x 2, so each tower corner holds one column, which opens toward the front or back face (`PUTLOG_OPEN_FACES`). 6 small windows a column (COUNT), 13-14 px tall with 14-16 px between them (28-29 px pitch), from 650 up to 494 px (y 8.0-22.4); 2 tall (USER) with a 1-row gap is the tightest fit that keeps them apart. Was x 3 and x 7 |
| `PUTLOG_STAIRS`, `PUTLOG_OPEN_FACES` | each corner cell an upright stone stair under an upside-down one, both inner-corner stairs, in the inset wall's plane (2 back), the tall back into the wall and the front quarter at the pilaster's reveal: solid but for the front quarter half a block in from the reveal, so the slit is half a block wide at x 2.5-3.0 and 8.0-8.5, with half a block of stair between it and the corner, half a block deep, from the bottom cell's middle to the top cell's; it opens toward the front and back faces, and the side faces meet a solid stair side | USER / ESTIMATE | the slits are 3-4 px wide (USER: stair pairs); USER: half a block of stair between the opening and the outside (was the quarter at the cell's outer corner, x 2.0-2.5 / 8.5-9.0, against the reveal); no stair shape leaves that margin toward both faces that share the cell, so the opening faces the front and back (ESTIMATE: where the slits showed best) and the side faces show none; outer-corner stairs were tried and read as 1-wide holes |
| `BELFRY_Y0` | 28 (shaft y 0-27) | ESTIMATE | the corner turrets' undersides at 425 px = 28.8 |
| `TURRET_W` | 3 | COUNT | turret faces 35 px (145-180) and 32 px (250-282) |
| `TURRET_OUT` | 1 on both axes (turrets span 13) | ESTIMATE | belfry front 137 px = 12.7 blocks; the right turret's side shows 8.5 px in front of the belfry wall, 1 block on a receding face |
| `CORBEL_ROWS` | 3 (y 25-27) | ESTIMATE | the stepped corbel under each turret hangs from 425 to 455-460 px (3 rows at 10.5 px) |
| `BELFRY_H` | walls y 28-32, flush with the pilasters | ESTIMATE | no step shows between the shaft and the belfry wall between the turrets |
| `BELFRY_WIN_U`, `BELFRY_WIN_Y` | x 3, 5, 7; y 29-31, y 32 plain stone under the eave band | COUNT / USER | three slits per face at 180, 201, 222 px (COUNT); 3 tall with a 1-block gap to the eaves (USER; the turret slits are 4): 3 panes, 379-422 px (14.7 px a pane), eave band's underside at 371 px, bottoms level with the turret slits' (416 px) |
| `TURRET_WIN_Y` | y 29-32, one slit per turret face; y 33 the turret's solid top row | USER / COUNT | 4 tall (USER, above): 4 panes, 356-416 px (15 px a pane); bottoms level with the belfry slits', tops 1 row higher |
| `TURRET_TOP`, `EAVE_Y` | turrets to y 33; eave band and roof deck y 33 | ESTIMATE | the dark eave band at 360-377 px = 33.2-34.8 |
| `CORNER_SPIRE` | one round cone, row radii 2.3, 1.5, 1.5, 1.0, 0, 0 (y 34-39), 2 wall rows and the finial: tip y 42 | USER shape / ESTIMATE rows | the outer spire tips at 274 px |
| `CENTRAL_W`, `CENTRAL_H` | 7 x 7, walls y 34-38, merlons y 39 | ESTIMATE | its corner spires 56 px either side of the tower axis (156 px): turret centres 3 out; stone walls 300-350 px |
| `CENTRAL_WIN_U`, `CENTRAL_WIN_Y`, `CENTRAL_WIN_H` | two windows a face at x 4 and 6, each 1 wide and 2 tall, y 36-37 | COUNT / USER | two dark windows a face (COUNT); 2 tall (USER), under the storey's top row (y 38) and its merlons (y 39) |
| `CENTRAL_TURRET_*`, `CENTRAL_SPIRE` | 3 x 3, walls y 34-41; one round cone, row radii 2.3, 1.5, 1.0, 0 (y 42-45), to tip y 48 | ESTIMATE / USER shape | turret tops at 285 px, spire tips at 205 px |
| `MID_BASE`, `MID_BODY`, `MID_SPIRE` | plain dark 3 x 3 foot y 39-40, stone body y 41-45, one round cone with row radii 2.3, 1.5, 1.5, 1.0, 0 (y 46-50), tip y 53 | ESTIMATE / USER shape | stone body 232-267 px, finial top 153 px |
| `WALL_LEN` | 17 | COUNT / ESTIMATE | 180 px between the towers at 10.5-10.6 px per block |
| `WALL_SETBACK` | 2 | ESTIMATE | 17 px of the right tower's side face shows in front of the wall: its 2-block pilaster |
| `WALL_T` | 3 | ESTIMATE | not visible; a 2-wide walk behind the parapet |
| `WALL_CORBEL_Y` | corbels y 15 | ESTIMATE | corbels 551-565 px |
| `BAND_Y` | one row of stone bricks, y 16 | USER | a stone brick row over the corbel stairs |
| `PARAPET_Y`, `MERLON_H`, `MERLON_Y` | deepslate brick base y 17 (continuous), merlons y 18 on every other block | USER / COUNT | deepslate brick, merlons 2 high counting the 1-row base: the picture shows the merlons about 1.3 blocks over the deepslate row (13-14 px) and the stack over the corbels 3.2-3.4 rows (551 to 515 px); stairs + 3 rows (was stairs + 4) |
| `WALL_TOP` | walk floor y 16, surface y 17 | ESTIMATE | the parapet base's foot: a 1-high breastwork in front of the walk, merlons 2 above it |
| merlons | every other block | COUNT | about 10 merlons at a 20 px pitch |
| `BAY`, `BAY_W`, `BAY_X0` | 4 inset bays at a 4-block pitch, each 3 wide with a 1-wide pier between: x 13-15, 17-19, 21-23, 25-27; piers x 12, 16, 20, 24 | COUNT / ESTIMATE | 4 slits (count); the bays' right reveals (their dark strips' right edges) at 318, 362 and 402 px and the last running into the right tower's side face at 435-440 px, 40-45 px apart: the last bay ends at the tower; slit centres 294, 339, 382, 422 px sit 15 px (1.5 blocks) left of the reveals once the 1-deep shift (about 8.5 px) is taken off, so the slit is centred in a 3-wide bay |
| `END_INSET_Y` | x 11, y 6-12: a 1-wide inset at the left end, flat top | ESTIMATE | 17 = 1 + 4 x 4 leaves one block; the picture shows a dark full-height strip there (262-271 px, top 586 px = y 13), the same rhythm's next reveal; kept at y 12 when the bay heads rose, so its flat top lines up with the bays' full-width rows (both top y 13) under their stair heads |
| `BAY_DEPTH` | 1 | USER (inset) / ESTIMATE (depth) | the reveals show 9-10 px wide, as the right tower's 2-deep side face shows 17-22 px |
| `BAY_Y`, `BAY_HEAD` | full width y 6-12; a one-row head at y 13: an upside-down stone stair each side (half a block in) and the middle cell open, top y 14, one solid row (y 14) under the corbels | USER / ESTIMATE | the head is one row, its upside-down stairs at y 13 (USER; was full width to y 11, stairs at y 12 and an apex cell at y 13); bay backs reach down to 658-662 px (y 6, ESTIMATE) |
| `SLIT_Y` | y 8-11, centred in each bay, 1 deep into the bay's back (closed by the wall's back layer) | ESTIMATE | 597-636 px |
| `BAY_SILL`, `PIER_FOOT` | stone bricks capped by a stone brick stair rising to the wall: in each bay (and the end inset) at y 5 in the recess, y 3 one out, y 1 two out; at each pier one further out (y 5, 3, 1 at 1, 2, 3 out) | ESTIMATE | each stair group starts at a reveal's foot (about y 6) and steps down and out (tread tops at 664, 672, 680, 695, 707 px: y 5.8 to 1.7); the dark faces between the groups are their left sides |
| `FLOORS` | walking surfaces y 4 and 17 | ESTIMATE | assumed: the plinth top and the curtain walk (it follows `WALL_TOP`) |
| `PIER_CORE` | a solid 3 x 3 stone pier up the middle of each tower room (y 0-26) and of the central storey (y 34-37), and a solid column in each room corner | ESTIMATE | not visible; it keeps the open windows from showing daylight through the tower (see Decisions) |

Totals: the twin-tower castle is 43 x 54 x 15 blocks with the overhangs and
7337 blocks (no ground); one tower is 15 x 54 x 15 and 3095 blocks. (The
symmetric inset wall, x 2-8 with slit columns then at x 3 and x 7, took out the
frame stone on the x 2 column and under the wider head, and the doorway passages gained a floor cell each: from 7504 and 3183.
The split wall top, one row lower, took the castle from 7581. The
inset bays in place of the buttresses took the castle from 7632. Moving
the slit windows into the inset wall took out the frame stone the inner
recess now covers on the slit column: from 7692 and 3219. Shortening the
belfry slits to 3 and the turret slits to 4 (USER) turned 40 yellow glass
blocks back into stone in the castle and 20 in one tower; the totals did not
change. Raising the curtain bays' stair heads one row (USER) opened two more
cells in each bay: from 7345. Moving the slit columns out to the inset
wall's corner cells (USER) swaps stairs for stone and stone for stairs one
for one; the totals did not change.)

## Decisions

- One palette, stone walls and deepslate brick roofs (USER). The earlier quartz
  brick default and grey stone brick variant are gone.
- The 11-block width is read as the outer width, pilaster face to pilaster
  face: the base is measured edge to edge, and the pilasters are the
  outermost part of the shaft.
- The panel between the pilasters is set back 1 and the inner recess 1 more,
  so the walls are 3 thick at the pilasters and 1 thick behind the windows.
- Inset wall (USER): the slit windows are part of the inset wall, on every
  outer wall, on both sides of the lancets. The inner recess runs the
  panel's full width, x 2 to x 8, so the lancets, the quatrefoil and both
  slit columns are on one wall plane, 2 back from the pilaster face, and the
  face is symmetric. On both sides the inset wall meets the pilaster's
  reveal, 2 deep, as the picture shows on the right of the front face; the
  outer panel (the stone brick frame) shows as the 1-block ring round the
  arch head. The head steps in 1 a row from the 7-wide jambs: y 23 x 3-7,
  y 24 x 4-6, a single-cell apex at y 25 x 5, each row one in from the outer
  arch's rows (y 24-26).
- The belfry walls between the turrets are flush with the pilasters; only the
  turrets overhang (1 on both axes).
- Belfry and turret slit heights (USER): the three slits on each belfry wall are 3 tall (y 29-31) with one row of
  plain stone (y 32) between them and the deepslate eave band (y 33); the
  slit in each turret face is 4 tall (y 29-32), under the turret's solid top
  row (y 33). In the picture both sets start at about the same row (422 and
  416 px) and the turret slits reach about one row higher, so both start at
  y 29. Same on every face of both towers.
- All four tower faces are the same but for the corner slits, which open
  toward the front and back faces only (below); on the faces that meet the curtain wall
  the recesses are filled where the wall covers them, and a 1 x 2 doorway
  leads from each tower onto the walk.
- The picture shows the column of small holes only on the right side of the
  front face's arch; they are built on both sides of the lancets on every
  face (above), so every face
  has two columns, mirrored, one at each corner of its inset wall. Since the
  corner cells are shared and each now opens toward one face only (below),
  the front and back faces show both columns and the side faces none.
- Small windows (USER): the six holes in each column are 1 wide and 2
  tall. The picture spaces them about 2.65 rows apart, which 2-tall windows
  cannot keep, so they sit 3 rows apart with a 1-row gap (y 6-22): the top
  one level with the quatrefoil's middle, the bottom one 1 row under the
  lancets' foot, a row of panel left above and below the column.
- Slit windows (USER): each 1 x 2 cell is a stone stair under an
  upside-down stone stair, in the inset wall's plane. The bottom stair's
  lower step and the top stair's upper step leave a slit half a block wide
  and one block tall (from the middle of the bottom cell to the middle of the
  top cell).
- Where the slit columns go (USER): the column next to the lancets
  (x 3 / x 7) is plain full blocks and the slits sit in the inset wall's
  edge cells (x 2 / x 8), by the pilasters' reveals, where the picture's
  column is (stone 10 px, slit 221-224 px, stone 4 px). At depth 2 a face's
  x 8 is the same cell as the next face's x 2 (the corner where the two
  inset walls meet, beside the corner pilaster), so each tower corner holds
  one slit column, opening toward the front or back face.
- Corner slits (USER): each cell is an inner-corner stone stair under an
  upside-down inner-corner stair, the tall back half into the wall and the
  front quarter at the pilaster's reveal, so only the front quarter half a
  block in from the reveal is open. Seen from the face it opens to, that
  quarter is a slit half a block wide at x 2.5-3.0 / 8.0-8.5, with half a
  block of stair between it and the corner, one block tall (the bottom cell's
  middle to the top cell's) and half a block deep. It is closed behind by the
  stair's back half, on the lancet side by the full block at x 3 / x 7 and on
  the reveal side by the stair's front quarter, so no daylight shows through
  from any side. Each corner cell is shared by two faces and no stair shape
  leaves the half-block margin toward both, so the slits open toward the
  front and back faces (`PUTLOG_OPEN_FACES`, ESTIMATE: where they showed
  best) and the side faces see a plain solid stair side in their corner
  cells, with no slits. The earlier version left the quarter at the cell's
  outer corner open, against the reveal (x 2.0-2.5 / 8.5-9.0), which showed
  on both faces but with no stone between the slit and the corner.
  Outer-corner stairs (only the inner quarter solid) were tried first: their
  open three quarters run the full cell width across the front, so each
  slit read as a 1-wide hole. In the game a lone corner stair keeps its
  shape only as pasted (Litematica, structure block) or set with the debug
  stick: a block update beside it turns it back into a straight stair.
- Faces at the curtain wall: the corner cells by the curtain wall (the left
  tower's front-right corner, the right tower's front-left) are hidden from
  the side by the wall below the walk but still show on the front face, so
  they keep their slits except the y 18-19 one, which sits beside the
  doorway passage (y 17-18) and would open into it. Every other corner has
  all six.
- Doorways: the passage onto the walk runs straight through the wall (depth
  0-2) and then turns one step toward the face's middle into the room
  beside its corner column, so the corner column stays whole. The turn runs over the top of the
  lancet behind the curtain wall, so the passage gets a solid floor there.
- Central storey windows (USER): the two windows on each face of the 7 x 7
  storey are 1 wide and 2 tall, y 36-37, in the same columns (x 4 and 6).
  Nothing above them moves: the storey's top row (y 38) stays a solid lintel
  under the merlons (y 39), and the tallest spire's foot sits inside on the
  storey roof.
- Open windows (USER): the windows read dark from shadow, not from a dark
  block, so every tinted glass block is gone. The lancets,
  the quatrefoil, the plinth openings, the central storey's windows, the
  central turrets' slits and the openings in the tallest spire's body are
  open (air). The roofs, eaves and spires stay deepslate brick, and the
  belfry and turret slits stay lit yellow glass. Nothing deepslate is left below the eaves (y 33); above them
  the only deepslate that is not a roof is the dark 3 x 3 foot of the tallest
  spire (y 39-40), kept as the picture shows it.
- What a window looks into: the lancets and the quatrefoil go through the
  recess's 1-thick back into the tower room; the two middle plinth openings
  into the room under the first floor; the central storey windows into the
  storey. Each tower room has a solid 3 x 3 pier up the middle and a solid
  column in each corner (ESTIMATE, the picture shows only the outside), so
  the room is four window bays: a window shows the dim bay and the pier
  behind it, never daylight through the tower or round its corner. The
  central storey has the same pier. The outer plinth openings (x 2 and 8),
  the central turrets' slits (2 deep) and the spire-body openings (1 deep)
  end against solid stone.
- Curtain wall (USER): inset arches, not buttresses. The five projecting stepped buttresses are gone. The wall's front is a flat
  face with four inset arched bays, recessed 1, 3 wide at a 4-block pitch;
  the piers between them are the unrecessed face. The dark vertical strips in
  the picture are read as each bay's shadowed right reveal (sun from the
  right; the camera, left of the wall, sees the right reveals), and their
  tops step sideways twice under the corbels, so each bay closes in a stepped
  pointed head: 3 wide to y 12, then a one-row head at y 13 (USER): an upside-down stone stair on each side (the
  opening narrows half a block) and the middle cell open, a solid row at
  y 14 under the corbels.
- Bay rhythm: 17 does not divide into 4-block bays. The picture puts the
  last bay's right reveal against the right tower's side face and shows one
  more dark strip a block wide against the left tower, so the bays sit at x
  13-15, 17-19, 21-23 and 25-27 (piers x 12, 16, 20, 24) and the left-over
  block (x 11) is a 1-wide inset of the same depth, flat-topped at y 12.
- Curtain wall slits: one centred in each bay (y 8-11), open 1 deep into
  the bay's back and closed by the wall's back layer, so no daylight shows
  through; the plain back of the wall has no bays or slits (the picture does
  not show it).
- Foot of the curtain wall: the stone brick stairs in the picture start at
  the foot of each reveal and step down and outward, with dark left sides
  between the groups. They are built as both: a stepped sill in each bay
  (a stair in the recess at y 5, then y 3 and y 1, one block further out
  each) and a stepped plinth at each pier's foot standing one further out
  (y 5, 3, 1 at 1, 2 and 3 out). Nothing climbs above y 6, so nothing reads
  as a buttress; mossy and cracked bricks and leaves round them.
- Curtain wall top (USER): split materials, one row lower than before.
  Bottom up, the machicolation corbels (stone
  brick stairs, y 15, unchanged), one row of stone bricks (y 16), then the
  deepslate brick parapet: a continuous base row (y 17) with merlons on
  every other block (y 18). The merlons are read as 2 high counting
  the base row, which makes the top one row lower than before, and the
  picture shows the merlons only about 1.3 blocks over the deepslate row.
  The top is one row lower (merlons y 18, were y 19). The walk floor sits
  one lower too (surface y 17), so the base is a 1-high breastwork and the
  merlons stand 2 above the walk; the towers' walk-level floors and the
  doorways moved down with it (on the two tower faces over the walk, the
  passage now turns over the top of the lancet beside it, on a solid floor,
  so it has no side opening). The merlons keep the picture's 2-block
  pitch (about 19-20 px), one at each end. If the merlons should stand 2
  above the base, set `merlons: 2` in `castle.mason.yaml` (the top goes back to y 19).
- How the openings read: the renders use the renderer's sky light (see
  docs/tools/blockrender.md), Minecraft-style light that loses a level a
  block away from open sky, so the backs of the openings and the rooms
  behind them are shaded darker (each view's `style` in
  `castle/castle.mason.toml` and `castle/tower.mason.toml`). The windows read dark grey rather than the near-black
  of the evening picture; the sections, cutaway and plans keep the flat
  shading.
- Interiors are simple: plank floors at the plinth top and the walk, the
  belfry floor, a ladder up the pier in the left bay and a second ladder from
  the belfry to the roof deck. The doorway onto the curtain walk goes through
  the wall and turns beside the room's corner column into the front bay.
- Quatrefoil (USER): the four stone cells beside its 1-wide arms are stone stairs in the wall
  plane, tall back away from the opening (upside-down at the top, upright
  at the bottom), so the opening steps 3, 2, 1 wide in half blocks. The open
  quarter looks into the room, like the opening.
- Spires (USER): a single, rounded peak. Every spire is one cone. Each row is a disc
  (the cells within a radius of the spire's axis, so the square's corners
  drop out); its edge cells are deepslate brick stairs facing inward, with
  outer-corner stairs where the edge turns, and an edge cell the next row
  covers is a full block, so the outline only steps in. The radii never grow
  going up, so the earlier second flares are gone. The tallest spire keeps
  its tip at y 53 and its stone body (y 41-45, as in the picture), with one
  roof on top; the dark foot under the body (y 39-40) has lost its stair
  flare. The row radii are estimates, tuned against the reference picture.
- The lancets' pointed tops are simplified to square cells. The spire
  finials are chains.
- The grass plot is in the renders only; the 3D exports hold the build alone.

## Open estimates

Everything except the tower width and the materials. The picture is a
perspective view, so the most useful corrections would be: the tower depth
(11, assumed square), the shaft height to the turrets (28), the spire tips
(42, 48, 53), the curtain wall's height (merlons y 18) and set-back (2), its bay
width and the stairs at its foot, and
whether the arch's inner step is a real second recess.
