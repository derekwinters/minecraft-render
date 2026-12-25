# Tavern

A NEW DESIGN (proposal) in the `greymantle` style: a standalone module, NOT part of
the castle ward, on **one 16 x 16 plot**. A drinking and lodging house: a grey
stone ground storey with the taproom, the hearth and the bar, a barrel cellar
under it, and a timber-and-plaster upper storey of guest rooms off a corridor,
jettied over the front, under a steep deepslate-tile gable roof with a stone
chimney. Built with the style's roles, Canvas and parts from
`scenes/greymantle/castlekit` (nothing in that folder changed).

"The tavern needs to be re-worked to fit within a single plot. I still want it
to have a small amount of lawn space as well." (USER, issue 124). So everything
above grade, the eaves, verges, chimney, sign and lantern posts included, stands
on the plot's **usable 12 x 12** inside the 2-block gravel lane border, the same
plot rules as the windmill, the apothecary and the logging hut, and **50 of the
144 usable cells stay open lawn**. Apart from the plot rules, **every size is an
ESTIMATE** (the tagged constants in `tavern_kit.py`).

## Files

| File | What it is |
|---|---|
| `tavern_kit.py` | the constants, the role palette and `build()`; the walk, stair and lawn checks |
| `tavern.py` | the ten renders (below) |
| `export_tavern.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/tavern/`, in the plot frame |
| `test_tavern.py` | the plot, the lane, the lawn, walkability, stairs, rooms, bar, hearth, hanging things, jetty, roof, glow, export checks |
| `tavern.mason` | the same tavern written in the Mason build language (see *The tavern in Mason* below) |
| `tavern_mason_compare.py` | the Python and Mason builds side by side, the diff overlay, and the Mason file's own views |

```
python -m blockrender scenes/greymantle/tavern/tavern.py
python scenes/greymantle/tavern/export_tavern.py [OUT_DIR]
python -m unittest scenes/greymantle/tavern/test_tavern.py
python -m blockrender scenes/greymantle/tavern/tavern_mason_compare.py
python scenes/greymantle/check_mason_identity.py tavern
```

Renders: `tavern_iso_front`, `tavern_iso_rear`, `tavern_front` (elevation),
`tavern_plan_cellar`, `tavern_plan_ground`, `tavern_plan_upper`,
`tavern_cutaway_cellar`, `tavern_cutaway_ground`, `tavern_cutaway_upper` and
`tavern_section` (through the stair strip), all `out/*.png`. From the Mason
file: `tavern_mason_compare`, `tavern_mason_diff`, and its views
`tavern_mason_iso_front_left`, `tavern_mason_iso_back_right`,
`tavern_mason_front`, `tavern_mason_plan_m5`, `tavern_mason_plan_0`,
`tavern_mason_plan_6`, `tavern_mason_cutaway_0`,
`tavern_mason_cutaway_room_upper_storey` (the guest rooms, walls cut to one
row) and `tavern_mason_section_z_11`; from the recipe variant
`tavern_recipe_mason_compare` and `tavern_recipe_mason_diff`.

## The tavern in Mason

`tavern.mason` describes the whole tavern in the Mason build language
(docs/tools/mason.md): every size as a named dimension with its source (the
same names and values as the constants in `tavern_kit.py`, with heights counted
from the taproom's walking level, y 0, instead of in-game Y), the build's
roles, and the build in the same order as `build()`. The cellar, the taproom
and the guest rooms are furnished from plan grids. `game y: GROUND` tells the
weathering that y 0 is in-game Y 93, so the stone weathers by the same
positions as the Python build. The walls come from greymantle's wall
recipes: `walls: stone` (cobblestone footing and plinth, stone bricks, the
polished-diorite band) and `walls: timber frame` (sill beams, posts, plate,
plaster and the jetty's corbels), on an upper storey declared `above stone
storey, jetty front JETTY`, with `partition:` lines for the corridor wall
(its three doors under it) and the walls between the rooms. The scissor stair is the greymantle part
`scissor stair` (`scenes/greymantle/mason_parts.py`), because its stringers and
railing depend on where the floors are cut.

`python scenes/greymantle/check_mason_identity.py tavern` compiles the file
and compares it block for block (position, block, properties) with
`tavern_kit.build()` moved down by `GROUND`: **TOTAL DIFF 0, 1,358 blocks**.
`scenes/greymantle/test_mason_tavern.py` holds it to that, pins its hash (in
`test_mason_hut.py`), and runs the Python tavern's own stair and walk checks
on the Mason build. The Python tavern stays the source of the renders and the
export. A change to `tavern_kit.py` that the .mason file does not repeat shows
up as a difference.

`tavern_recipe.mason` is the same file but for its upper walls line: without
`posts at x POST_X1 and POST_X2` the timber-frame recipe puts posts only at
the corners and where partitions meet the walls, so the back wall has no
middle posts (16 cells differ from the Python tavern, the two back posts).
`tavern_mason_compare.py` renders it beside the Python tavern for the owner to
choose; `test_mason_tavern.py` checks it differs only in that line.

## Layout (the plot frame: x left to right along the front, y up, z into the building)

- The **plot**: x 0..15, z 0..15 from its north-west corner; the pad at Y 92
  (walking level Y 93, USER as every plot module): grass on the usable
  x, z 2..13, gravel in the 2-block lane border. Nothing stands over the lane.
  In game x runs east and z south, so the front door faces north onto the lane.
- The stone front face is at z = 5; the upper storey juts one block out to
  z = 4. The back wall (z 12) is flush, one storey over the other.
- **Lawn** (50 usable cells, 35 %, open grass with nothing on it to head
  height): the **front lawn** z 2..4 either side of a 3-wide dirt path (x 6..8)
  from the lane to the door, with a lantern post each side at the lane edge
  (x 5 and x 9, z 2); and 1-wide **grass strips** down the west side (x 2, either
  side of the chimney), the east side (x 13) and along the back (z 13). The front
  lawn's back rows sit under the jetty and the eaves; the side and back strips
  under the verges and eaves, ten rows up.
- **Cellar** (under the stone storey only, x 3..12, z 5..12, walls stone bricks
  on cobblestone courses, Y 87..92): smooth-stone floor Y 87 (walking Y 88),
  4 clear rows to the taproom floor, dark-oak beams under it (x 6 and x 9, Y 91)
  clear of the stair strip. Barrel racks 2 barrels high with a spruce-slab shelf
  on top along the west, front and east walls and one down the middle (x 6..9,
  z 8): 36 barrels; two chests at the stair foot; two lanterns hung from the
  taproom floor; the space under the landing at x 4.
- **Ground storey** (Y 93..97): cobblestone plinth row, stone bricks (weathered
  as the style), a polished-diorite band at Y 97, glass-pane windows 2 high.
  Spruce floor Y 92.
  - **Taproom** (the west half): a long dark-oak table by the front window
    (x 5, z 6..7) and a short one by the hearth (x 6, z 9), each with benches
    both sides and a candle; three lanterns hung from the ceiling; the front
    door at x 7 under a chiseled block.
  - **Hearth** in the west wall at z 9: a campfire in the wall opening,
    deepslate-brick jambs and lintel, a deepslate-brick hearthstone and a
    stone-brick mantel (upside-down stairs) at Y 95; the chimney stack stands
    outside the wall.
  - **Bar**: a stripped-spruce counter at x 9, z 6..8, with a cake and a
    brewing stand on it and two stools; the gap at z 9 leads behind it. The
    **back bar** along the east wall (x 11, z 6..9): barrels 2 high, a brewing
    stand, a water cauldron and a smoker; a chest at the counter's end.
- **Jetty** (Y 98): the upper floor's dark-oak sill beam juts one block out over
  the front, on upside-down dark-oak stair corbels at the posts.
- **Upper storey** (Y 99..102, plate and ceiling Y 103): dark-oak posts at
  x 3, 6, 9, 12 (front and back) and z 4, 9, 12 (gables), calcite plaster
  infill, glass-pane windows 2 high (one 2-wide bay per room at the front).
  Plastered partitions and spruce doors:
  - three guest rooms A (x 4..5), B (x 7..8), C (x 10..11), z 5..8, each with a
    bed (red, blue, green), a chest and a candle;
  - a 1-wide corridor along x at z 10 with a hanging lantern;
  - along the back wall (z 11) the landing (x 4), the top tread (x 5), the
    stairwell opening (x 6..8) and the corridor's end over the low treads
    (x 9..11).
- **Roof**: a 45-degree deepslate-tile gable, ridge along x at Y 108, eaves at
  the plate (Y 103) one block out past the jetty and the back wall (z 3 and
  z 13), one block of verge past each gable (x 2 and x 13), all on the usable
  edge. The gables are plastered with a dark-oak centre post; a small window in
  the east gable. The attic under the roof is closed off by the ceiling.
- **Chimney**: 3 wide outside the west wall (x 2, z 8..10), Y 92..109, one above
  the ridge, with two stone-brick slabs and a campfire between them on top
  (Y 110).
- **Entrance**: a lantern hung under the jetty over the door, the **hanging
  sign** (a spruce hanging sign) on a two-fence arm just right of the door over
  the path (x 8, board at Y 95, arm Y 96).

## The stairs (a scissor stair)

One 1-wide strip along the back wall (z 11) carries both flights:

- **Up flight**: 6 spruce stairs from x 10 (Y 93) rising west to x 5 (Y 98), the
  landing at x 4 on the upper floor (walking Y 99). It is entered from the
  taproom at x 11. Plank stringers fill under its two low treads; the upper
  floor is open over the treads that need it (x 6..8).
- **Cellar flight**: 4 stone-brick stairs from the same landing cell x 4 on the
  ground floor (walking Y 93, reached past the hearth) down east to x 8
  (Y 88), on a cobblestone fill, arriving on the cellar floor at x 9 (walking
  Y 88). It runs under the up flight's high end, so it has the up flight 6 or
  more rows over it. The taproom floor is open over x 5..7, with a spruce-fence
  railing on the taproom side.
- Both flights keep 3 clear rows over every tread. The build checks that a
  player walks from the gravel lane, in by the front door and without jumping
  (steps of one, up only onto stairs, 2 clear rows), to every guest room,
  behind the bar (through the gap, not over the counter) and down to the cellar.

## Constants (all in `tavern_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| PLOT, BORDER, USABLE_X, USABLE_Z | 16, 2, 2..13, 2..13 (12 x 12) | USER (the plot rules) |
| GROUND | 93 (pad Y 92) | USER (as every plot module) |
| LAWN_MIN | 15 % of the usable cells (50 open: 35 %) | USER ("a small amount of lawn"), share ESTIMATE |
| LANE_CLEAR | 4 | ESTIMATE |
| X0..X1, Z0..Z1 | 3..12, 5..12 (10 x 8) | ESTIMATE |
| JETTY | 1 (front only) | ESTIMATE |
| CELLAR_ROWS, F_CELLAR | 4, 88 | ESTIMATE, COUNT |
| STONE_ROWS, F_UPPER | 5, 99 | ESTIMATE, COUNT |
| UPPER_ROWS, PLATE_Y | 4, 103 | ESTIMATE, COUNT |
| PLINTH_ROWS, BAND_Y | 1, 97 | ESTIMATE, COUNT |
| ROOF_OVERHANG, EAVE_Z0, EAVE_Z1, RIDGE_Z, RIDGE_Y, VERGE | 1, 3, 13, 8, 108, 1 | ESTIMATE, COUNT x 4, ESTIMATE |
| POSTS_X, POSTS_Z | 3, 6, 9, 12; 4, 9, 12 | ESTIMATE |
| DOOR_X, WIN_H | 7, 2 | ESTIMATE |
| WIN_FRONT, WIN_BACK, WIN_WEST, WIN_EAST | x 4, 5, 10, 11; x 9, 10; z 6; z 10 | ESTIMATE |
| UP_WIN_FRONT, UP_WIN_BACK, UP_WIN_WEST, UP_WIN_EAST | x 4, 5, 7, 8, 10, 11; x 10, 11; z 6, 7; z 6, 7, 10 | ESTIMATE |
| HEARTH_Z, CHIMNEY_X, CHIMNEY_Z, CHIMNEY_TOP | 9, 2, 8..10, 109 | ESTIMATE, COUNT x 3 |
| BAR_X, BAR_Z, STOOL_Z, BACKBAR_X, BACKBAR_Z | 9, 6..8, 6..7, 11, 6..9 | ESTIMATE x 3, COUNT, ESTIMATE |
| TABLES | (5, z 6..7), (6, z 9) | ESTIMATE |
| STAIR_Z, UP_X, UP_TREADS, LANDING_X, CELLAR_TREADS, HEADROOM | 11, 10, 6, 4, 4, 3 | ESTIMATE, ESTIMATE, COUNT x 3, ESTIMATE |
| FRONT_ROOM_Z, FRONT_WALL_Z, CORRIDOR_Z | 5..8, 9, 10 | COUNT/ESTIMATE, COUNT, ESTIMATE |
| FRONT_ROOMS, FRONT_DOORS | 4..5, 7..8, 10..11; 5, 8, 10 | ESTIMATE |
| SIGN_X, SIGN_Y, PATH_X, POSTS_LAMP | 8, 95, 6..8, (5, 2) and (9, 2) | ESTIMATE |
| LIGHTS_MAX | 16 | ESTIMATE (the glow stays subtle: 16 light sources in the build) |

## 3D files

`export_tavern.py` writes `out/tavern/tavern.litematic`, `tavern.nbt`,
`tavern_viewer.html` (layer slider) and `tavern_placement.txt` in the **plot
frame**: X and Z count from the plot's north-west corner, Y is world Y. No site
is chosen yet: the paste corner is the plot corner X, **Y 87** (the cellar
floor), plot corner Z; dig out the cellar under the stone storey first. The box
is 16 x 24 x 16, 1,358 blocks including the pad and the lane. Every block
exports to a vanilla block; the cauldron is a water cauldron.

## Decisions and open questions

- **One plot** (issue 124). The first design (PR 91) was a 17 x 11 stone storey
  jettied front and back on a 31 x 28 site. To fit the usable 12 x 12 with its
  chimney, eaves and verges, the stone storey is now 10 x 8, the upper storey
  is jettied at the front only (the back wall is flush, so the back eave stays
  on the usable edge at z 13), and the stair strip is 1 wide.
- **Walking level Y 93**, the plot modules' rule, in place of the first
  design's Y 64; the files are in the plot frame like the windmill's.
- **Lawn**: the front lawn (z 2..4) is the lawn proper, with the path and the
  lantern posts; the 1-wide strips round the sides and back are what is left
  between the walls and the lane. Grass is counted as lawn only where nothing
  stands on it up to head height (50 cells); the dirt path, the posts, the sign
  and the chimney are not.
- **Cellar under the stone storey only**: the lawn and the lane stay solid. The
  logging hut shows a basement under the lane is accepted, but the tavern does
  not need it.
- **Three guest rooms** (were five), each 2 x 4 with a bed, a chest and a
  candle. The steep roof still leaves a closed attic (ridge 5 above the
  ceiling) that could take a dormitory up a ladder.
- **No kitchen** and no back door: the smoker in the back bar stands in for the
  kitchen; the back strip is 1 wide under the eaves.
- **Upper stairwell**: the 1-wide corridor runs beside the stairwell opening
  without a railing (a railing would close the corridor).
- **Scissor stair**: both flights share one strip along the back wall: the
  cellar flight runs down under the high end of the up flight, from the same
  landing cell, which keeps the taproom free.
- **Hanging sign**: `spruce_hanging_sign` (a ceiling hanging sign); the board
  carries no text or picture in the renders.
- **Plaster** is calcite, both on the outer infill and the partitions.
- **Glow**: 16 light sources (9 lanterns, 5 candles, the hearth and chimney
  campfires), all with the library's normal subtle glow.
