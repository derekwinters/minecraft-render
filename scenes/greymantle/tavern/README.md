# Tavern

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward. A drinking and lodging house: a grey stone ground storey with the
taproom, the hearth and the bar, a barrel cellar under it, and a jettied
timber-and-plaster upper storey of guest rooms off a corridor, under a steep
deepslate-tile gable roof with a stone chimney. Built with the style's roles,
Canvas and parts from `scenes/greymantle/castlekit` (nothing in that folder
changed). The issue gave no measurements, so **every size is an ESTIMATE** (the
tagged constants in `tavern_kit.py`).

## Files

| File | What it is |
|---|---|
| `tavern_kit.py` | the constants, the role palette and `build()`; the walk and stair checks |
| `tavern.py` | the ten renders (below) |
| `export_tavern.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/tavern/` |
| `test_tavern.py` | walkability, stairs, rooms, bar, hearth, hanging things, jetty, roof, glow, export checks |

```
python -m blockrender scenes/greymantle/tavern/tavern.py
python scenes/greymantle/tavern/export_tavern.py [OUT_DIR] [X,Y,Z]
python -m unittest scenes/greymantle/tavern/test_tavern.py
```

Renders: `tavern_iso_front`, `tavern_iso_rear`, `tavern_front` (elevation),
`tavern_plan_cellar`, `tavern_plan_ground`, `tavern_plan_upper`,
`tavern_cutaway_cellar`, `tavern_cutaway_ground`, `tavern_cutaway_upper` and
`tavern_section` (through the stair strip), all `out/*.png`.

## Layout (x left to right along the front, y up, z into the building)

- z = 0 is the stone front face; the upper storey juts one block out to z = -1
  (and to z = 11 at the back). In game x runs east and z south, so the front
  door faces north.
- **Site**: flat grass at y 63 (walking level y 64, a parameter), dirt below,
  x -7..23, z -10..17; a 3-wide dirt path to the front door, a 1-wide path from
  the kitchen door, three oak trees.
- **Cellar** (x 0..16, z 0..10, walls stone bricks on cobblestone courses,
  y 58..63): smooth-stone floor y 58 (walking y 59), 4 clear rows to the
  taproom floor, dark-oak beams under it (y 62) clear of the stair. Barrel racks
  2 barrels high with a spruce-slab shelf on top round the walls (west, front,
  east, back east of the stair foot) and a double rack down the middle
  (x 4..12, z 4..5), 109 barrels in the building in all; two chests; two
  lanterns hung from the taproom floor.
- **Ground storey** (y 64..68): cobblestone plinth row, stone bricks (weathered
  as the style), a polished-diorite band at y 68, glass-pane windows 2 high.
  Spruce floor y 63.
  - **Taproom** (the west two thirds): three dark-oak tables (top slabs) with
    benches on both sides and a candle each; four lanterns hung from the
    ceiling; the front door at x 5 under a chiseled block.
  - **Hearth** in the west wall at z 5: a campfire in the wall opening,
    deepslate-brick jambs and lintel, a deepslate-brick hearthstone and a
    stone-brick mantel (upside-down stairs) at y 66; the chimney stack stands
    outside the wall.
  - **Bar**: a stripped-spruce counter at x 11, z 1..6, with a cake and a
    brewing stand on it and four stools; the gap at z 7 leads behind it. The
    **back bar** along the east wall: barrels 2 high, two brewing stands, a
    water cauldron, a chest; the **kitchen** at the back: crafting table,
    furnace, smoker and the kitchen door (x 13).
- **Jetty** (y 69): the upper floor's dark-oak sill beams jut one block out over
  the front and the back, on upside-down dark-oak stair corbels at the posts.
- **Upper storey** (y 70..73, plate and ceiling y 74): dark-oak posts at
  x 0, 6, 11, 16 (front and back) and z -1, 4, 7, 11 (gables), calcite plaster
  infill, glass-pane windows 2 high. Plastered partitions and spruce doors:
  - corridor along x, z 5..6, two hanging lanterns;
  - front rooms A (x 1..5), B (x 7..10), C (x 12..15), z 0..3;
  - back rooms D (x 9..11) and E (x 13..15), z 8..10;
  - the stair hall at the back-west (x 1..7, z 7..10) with the stairwell
    opening and its spruce-fence railing.
  Each room has a bed (red, blue, green, white, red), a chest and a candle.
- **Roof**: a 45-degree deepslate-tile gable, ridge along x at y 81, eaves at the
  plate (y 74) one block out past the jetty (z -2 and z 12), one block of verge
  past each gable. The gables are plastered with a dark-oak centre post; a small
  window in the east gable. The attic under the roof is closed off by the
  ceiling (no use designed).
- **Chimney**: 3 wide outside the west wall (x -1, z 4..6), y 63..82, one above
  the ridge, with two stone-brick slabs and a campfire between them on top (y 83).
- **Entrance**: a lantern hung under the jetty over the door, the **hanging
  sign** (a spruce hanging sign) on a two-fence arm right of the door
  (x 7, board at y 66, arm y 67), two lantern posts at the path.

## The stairs (a scissor stair)

One 2-wide strip along the back wall (z 8..9) carries both flights:

- **Up flight**: 6 spruce stairs from x 8 (y 64) rising west to x 3 (y 69), the
  landing at x 2 on the upper floor (walking y 70). Plank stringers fill under
  its two low treads; the upper floor is open over the treads that need it
  (x 4..6).
- **Cellar flight**: 4 stone-brick stairs from the same landing cell x 2 on the
  ground floor (walking y 64) down east to x 6 (y 59), on a cobblestone fill,
  arriving on the cellar floor at x 7 (walking y 59). It runs under the up
  flight's high end, so it has the up flight 6 or more rows over it. The
  taproom floor is open over x 3..5, with a spruce-fence railing on the
  taproom side.
- Both flights keep 3 clear rows over every tread. The build checks that a
  player walks from the front door, without jumping (steps of one, up only
  onto stairs, 2 clear rows), to every guest room, behind the bar (through the
  gap, not over the counter) and down to the cellar.

## Constants (all in `tavern_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| GROUND, SOIL_DEPTH | 64, 7 | ESTIMATE (ground is a parameter) |
| SITE_X0..X1, SITE_Z0..Z1 | -7..23, -10..17 | ESTIMATE |
| X0..X1, Z0..Z1 | 0..16, 0..10 (17 x 11) | ESTIMATE |
| JETTY | 1 | ESTIMATE |
| CELLAR_ROWS, F_CELLAR | 4, 59 | ESTIMATE, COUNT |
| STONE_ROWS, F_UPPER | 5, 70 | ESTIMATE, COUNT |
| UPPER_ROWS, PLATE_Y | 4, 74 | ESTIMATE, COUNT |
| PLINTH_ROWS, BAND_Y | 1, 68 | ESTIMATE, COUNT |
| ROOF_OVERHANG, EAVE_Z0, EAVE_Z1, RIDGE_Z, RIDGE_Y, VERGE | 1, -2, 12, 5, 81, 1 | ESTIMATE, COUNT x 4, ESTIMATE |
| POSTS_X, POSTS_Z | 0, 6, 11, 16; -1, 4, 7, 11 | ESTIMATE |
| DOOR_X, BACK_DOOR_X, WIN_H | 5, 13, 2 | ESTIMATE |
| WIN_FRONT, WIN_BACK, WIN_WEST, WIN_EAST | x 2, 3, 8, 9, 13, 14; x 9, 10; z 2, 8; z 4, 8 | ESTIMATE |
| UP_WIN_FRONT, UP_WIN_BACK, UP_WIN_WEST, UP_WIN_EAST | x 3, 8, 9, 13, 14; x 4, 5, 10, 14; z 1, 2, 9; z 1, 2, 5, 6, 9 | ESTIMATE |
| HEARTH_Z, CHIMNEY_X, CHIMNEY_Z, CHIMNEY_TOP | 5, -1, 4..6, 82 | ESTIMATE, COUNT x 3 |
| BAR_X, BAR_Z, STOOL_Z, BACKBAR_X | 11, 1..6, 2..5, 15 | ESTIMATE x 3, COUNT |
| TABLES | (3, z 2..3), (7, z 2..3), (4, z 5..6) | ESTIMATE |
| STAIR_Z, UP_X, UP_TREADS, LANDING_X, CELLAR_TREADS, HEADROOM | 8..9, 8, 6, 2, 4, 3 | ESTIMATE, ESTIMATE, COUNT x 3, ESTIMATE |
| FRONT_ROOM_Z, CORRIDOR_Z, FRONT_WALL_Z, BACK_WALL_Z | 0..3, 5..6, 4, 7 | COUNT/ESTIMATE |
| FRONT_ROOMS, BACK_ROOMS | 1..5, 7..10, 12..15; 9..11, 13..15 | ESTIMATE |
| FRONT_DOORS, BACK_DOORS, HALL_X | 3, 8, 13; 10, 14; 1..7 | ESTIMATE, ESTIMATE, COUNT |
| SIGN_X, SIGN_Y, PATH_X | 7, 66, 4..6 | ESTIMATE |
| LIGHTS_MAX | 24 | ESTIMATE (the glow stays subtle: 21 light sources in the build) |

## 3D files

`export_tavern.py` writes `out/tavern/tavern.litematic`, `tavern.nbt`,
`tavern_viewer.html` (layer slider) and `tavern_placement.txt`. The design y is
the in-game y, so at the default offset the paste corner is X -7, Y 56, Z -10;
the box is 31 x 28 x 28 (one structure tile), 8,365 blocks including the grass
and dirt round the cellar. Every block exports to a vanilla block; the cauldron
is a water cauldron.

## Decisions and open questions

- **Scissor stair.** Both flights share one 2-wide strip along the back wall:
  the cellar flight runs down under the high end of the up flight, from the
  same landing cell, which keeps the taproom free. A separate cellar hatch or a
  stair behind the bar are alternatives.
- **"Outward-swinging look"** is read as a jettied upper storey: the timber
  floor juts one block over the stone storey front and back on corbels. A
  deeper jetty (2) or a jetty on the gables too are easy changes (JETTY).
- **One guest floor**, five rooms. The steep roof leaves a tall attic (closed by
  the ceiling at y 74) that could take a second floor of rooms with dormers.
- **Hanging sign**: added `spruce_hanging_sign` (a ceiling hanging sign) to the
  library; the board carries no text or picture in the renders.
- **Plaster** is calcite, both on the outer infill and the partitions.
- **Glow**: 21 light sources (11 lanterns, 8 candles, the hearth and chimney
  campfires), all with the library's normal subtle glow.
