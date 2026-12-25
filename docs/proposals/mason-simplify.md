# Proposal: simpler Mason walls, storeys and cutaways

**Status:** implemented in part, for discussion. **Builds on:** [Mason, a
build language](build-language.md). **Reference:** [Mason language
reference](../tools/mason.md).

## The question

Writing the tavern in Mason worked: it rebuilds the Python tavern block for
block. But the review of that work found the walls hard to write, and a few
traps:

- The timber-framed upper storey was about ten hand-written `place:` and
  `fill:` lines: posts at x 3, 6, 9 and 12, the plate, the sill beams, the
  corbels and the partitions, each with its own coordinates.
- The polished-diorite band was a separate `fill: accent_a, ..., only on
  wall` line after the walls.
- Stacking a storey on another was arithmetic (`UPPER_Y: STONE_ROWS + 1`),
  and so was the jetty.
- The corridor had to be declared as a wall-less room just to hold the doors
  to the guest rooms.
- A cutaway could only cut at a height, so there was no picture of the upper
  floor: the room walls hid the beds.
- Brick weathering silently depended on where y 0 is in the game (a `game y:`
  line fixed the tavern, but nothing warned a file without it).
- A gable roof's eaves and verges could not take different overhangs.

The owner asked: could walls be easier to write, with an algorithm deciding
their texture, and could Mason be simplified in other ways?

## Answer in short

| Technique | State | Where it helps |
|---|---|---|
| Wall recipes: an algorithm textures every wall cell by its role | **built** | tavern, both storeys; hut walls |
| Stacked storeys: `room ...: above <room>, jetty front 1` | **built** | tavern upper storey |
| `partition:` lines with `door:`s under them | **built** | tavern corridor and room walls |
| `ceiling:` line | **built** | tavern upper storey |
| Windows: `wide N` and `up` (rows over the walking level) | **built** | tavern, every window line |
| Doors: `at` takes a list | **built** | tavern room doors |
| Gable ends from a recipe, with its king post | **built** | tavern roof |
| Separate roof overhangs: `overhang eaves N, verges M` | **built** | (no real build needs it yet) |
| `cutaway room <name>` view | **built** | tavern upper-floor cutaway |
| Weathering warning and `game y: none` | **built** | hut, market stall, any new file |
| Room-relative levels in numbers (`upper storey.floor` in a `y`) | proposed | tavern labels and plans |
| `posts mirrored` (partition posts on both faces of the building) | proposed | tavern variant |
| Plane cutaways (`cutaway z 8`: walls in front of a plane off) | proposed | any build |
| Recipes declared in a `.mason` file | proposed | one-off builds |
| Gable windows placed from the ridge | proposed | tavern east gable |

Both real files still build **block for block identical** to their Python
originals (`check_mason_identity.py`: hut 2323 of 2323, tavern 1358 of 1358,
TOTAL DIFF 0).

| File | Lines before | Lines after | Statement lines (no comments, no blanks) |
|---|---|---|---|
| `tavern/tavern.mason` | 430 | 408 | 269 to 250 |
| the tavern's storeys and roof (stone storey to the gable window) | | | 36 to 22 |
| `logging_hut.mason` | 287 | 287 | 229 to 229 |

The hut was already short in its walls (`walls: height 5` plus `frame:
default`), so it gains clarity more than lines: one walls line says what the
walls are, and it now states how it weathers. The tavern's savings are in the
part the review found hard, the walls: 14 fewer statement lines, and every
coordinate in the timber frame is gone except the two partition positions.

## 1. Wall recipes (built)

A style declares named wall constructions in its `mason_parts.py`; the
generic mechanism is `blockrender/mason/walls.py`. A recipe classifies each
wall cell by its role in the wall and picks a block:

- **rows:** the footing under the wall, the base course (plinth), band
  courses at a row, the top course (a plate or a band);
- **columns:** the corners, posts every N blocks or at named positions, and
  posts wherever a `partition:` meets the wall;
- **openings:** a lintel over each door, a lintel, sill and jambs at each
  window;
- **more:** corbels under the posts of a jettied wall, a king post in a gable
  end, logs laid along the wall in the footing or top course, and whether the
  style's weathering may touch it.

Greymantle has three recipes: `stone`, `timber frame` and `framed`
(`python -m blockrender.mason recipes <file>` lists them).

### The tavern's stone storey

Before:

```
room stone storey: x X0..X1, z Z0..Z1
  floor: floor_boards
  walls: height BAND_Y                               # cobblestone plinth and footing, stone bricks
  fill: accent_a, at stone storey.top, only on wall  # the polished-diorite band
  window: front, at TAPROOM_WINDOW_X..TAPROOM_WINDOW_X + 1 and BAR_WINDOW_X..BAR_WINDOW_X + 1, y 1..WIN_H
  window: back, at BACK_WINDOW_X..BACK_WINDOW_X + 1, y 1..WIN_H
  window: left, at WEST_WINDOW_Z, y 1..WIN_H
  window: right, at EAST_WINDOW_Z, y 1..WIN_H
  door: front, at DOOR_X, lintel feature
```

After:

```
room stone storey: x X0..X1, z Z0..Z1
  floor: floor_boards
  walls: stone, height BAND_Y        # cobblestone footing and plinth, stone bricks, the polished-diorite band
  window: front, at TAPROOM_WINDOW_X and BAR_WINDOW_X, wide 2, up 1..WIN_H
  window: back, at BACK_WINDOW_X, wide 2, up 1..WIN_H
  window: left, at WEST_WINDOW_Z, up 1..WIN_H
  window: right, at EAST_WINDOW_Z, up 1..WIN_H
  door: front, at DOOR_X             # the recipe's chiseled lintel over it
```

### The tavern's jetty and upper storey

Before (the jetty, then the storey, the corridor as a wall-less room, and
the windows):

```
place: frame, axis x, x X0..X1, y UPPER_Y - 1, z UP_Z0 and Z1
place: frame, axis z, x X0 and X1, y UPPER_Y - 1, z UP_Z0 + 1..Z1 - 1
place: corbel, facing back, half top, x X0 and POST_X1 and POST_X2 and X1, y UPPER_Y - 2, z UP_Z0

room upper storey: x X0..X1, y UPPER_Y, z UP_Z0..Z1
  floor: floor_boards
  walls: plaster, height UPPER_ROWS - 1, base course none, footing none
  place: frame, x X0 and POST_X1 and POST_X2 and X1, y UPPER_Y..PLATE_Y - 1, z UP_Z0 and Z1
  place: frame, x X0 and X1, y UPPER_Y..PLATE_Y - 1, z CORRIDOR_WALL_Z
  place: frame, axis x, x X0..X1, y PLATE_Y, z UP_Z0 and Z1
  place: frame, axis z, x X0 and X1, y PLATE_Y, z UP_Z0 + 1..Z1 - 1
  fill: ceiling, x X0 + 1..X1 - 1, y PLATE_Y, z UP_Z0 + 1..Z1 - 1
  fill: partition, x X0 + 1..X1 - 1, y UPPER_Y..PLATE_Y - 1, z CORRIDOR_WALL_Z
  fill: partition, x POST_X1 and POST_X2, y UPPER_Y..PLATE_Y - 1, z UP_Z0 + 1..CORRIDOR_WALL_Z - 1

room corridor: x X0..X1, y UPPER_Y, z CORRIDOR_WALL_Z..Z1
  door: front, at ROOM_A_DOOR, material room_door
  door: front, at ROOM_B_DOOR, material room_door
  door: front, at ROOM_C_DOOR, material room_door

on upper storey:
  window: front, at ROOM_A_X0..ROOM_A_X0 + 1 and ROOM_B_X0..ROOM_B_X0 + 1 and ROOM_C_X0..ROOM_C_X0 + 1, y UPPER_Y + 1..UPPER_Y + WIN_H
  window: back, at ROOM_C_X0..ROOM_C_X0 + 1, y UPPER_Y + 1..UPPER_Y + WIN_H
  window: left, at ROOM_WINDOW_Z..ROOM_WINDOW_Z + 1, y UPPER_Y + 1..UPPER_Y + WIN_H
  window: right, at ROOM_WINDOW_Z..ROOM_WINDOW_Z + 1 and EAST_WINDOW_Z, y UPPER_Y + 1..UPPER_Y + WIN_H
  place: lantern, hanging, x CORRIDOR_LANTERN_X, y PLATE_Y - 1, z CORRIDOR_Z

on upper storey:
  roof: gable, ridge along x, top PLATE_Y, overhang ROOF_OVERHANG, gable ends plaster
  place: frame, axis y, x X0 and X1, y PLATE_Y + 1..RIDGE_Y - 1, z RIDGE_Z
  window: right, at RIDGE_Z - 1 and RIDGE_Z + 1, y RIDGE_Y - 3..RIDGE_Y - 2
```

After:

```
room upper storey: above stone storey, jetty front JETTY
  floor: floor_boards
  walls: timber frame, height UPPER_ROWS, posts at x POST_X1 and POST_X2   # also in the back wall
  ceiling: default
  partition: z CORRIDOR_WALL_Z
    door: front, at ROOM_A_DOOR and ROOM_B_DOOR and ROOM_C_DOOR, material room_door
  partition: x POST_X1 and POST_X2, z UP_Z0..CORRIDOR_WALL_Z
  window: front, at ROOM_A_X0 and ROOM_B_X0 and ROOM_C_X0, wide 2, up 1..WIN_H
  window: back, at ROOM_C_X0, wide 2, up 1..WIN_H
  window: left, at ROOM_WINDOW_Z, wide 2, up 1..WIN_H
  window: right, at ROOM_WINDOW_Z..ROOM_WINDOW_Z + 1 and EAST_WINDOW_Z, up 1..WIN_H
  place: lantern, hanging, x CORRIDOR_LANTERN_X, y PLATE_Y - 1, z CORRIDOR_Z
  roof: gable, ridge along x, overhang ROOF_OVERHANG, gable ends timber frame
  window: right, at RIDGE_Z - 1 and RIDGE_Z + 1, y RIDGE_Y - 3..RIDGE_Y - 2
```

The recipe lays the sill beams under the walls (the jetty and the floor's
edge), the corbels under the front posts, the posts at the corners and where
the partitions meet the walls (x 6 and 9 in the front, z 9 on both sides),
the plate and the plaster. The roof sits on the plate without `top PLATE_Y`,
and the gable ends get their king posts from the same recipe. Five tavern
roles (plaster, frame, corbel, ceiling, partition) became style defaults.

### The algorithm's own choice: a variant to compare

Left to itself, the timber-frame recipe puts posts only at the corners and
where a partition meets a wall. That gives the front wall its posts at x 6
and 9, because the room partitions meet it there, but not the back wall,
which no partition meets. The Python tavern has posts there too, so the main
file keeps `posts at x POST_X1 and POST_X2` to stay identical.

`tavern/tavern_recipe.mason` is the same file without those words. It
differs from the Python tavern in 16 cells: the two back-wall posts, 4 rows
each, become plaster (8 cells only in Python, 8 only in Mason). The renders
`tavern_recipe_mason_compare.png` (side by side from the back) and
`tavern_recipe_mason_diff.png` (the cells marked) show it, so the owner can
choose: keep the mirrored posts (the main file), or take the recipe's plainer
back wall. A test checks that the variant differs from the main file in its
walls line only, so the two cannot drift apart.

### The logging hut

Before:

```
room hut: x HUT_X0..HUT_X1, z HUT_Z0..HUT_Z1
  floor: timber_planks
  walls: height WALL_TOP
  roof: gable, ridge along x
  door: front, along FRONT_DOOR_ALONG, lintel feature, torches both sides
  door: left, double, along LOADING_DOOR_ALONG, lintel feature, torches both sides
...
on hut:
  frame: default                 # posts frame_post, plate frame_plate
  shutters: default
```

After:

```
room hut: x HUT_X0..HUT_X1, z HUT_Z0..HUT_Z1
  floor: timber_planks
  walls: framed, height WALL_TOP    # birch on a cobblestone base, spruce corner posts and plate
  roof: gable, ridge along x
  door: front, along FRONT_DOOR_ALONG, torches both sides       # the recipe's lintel over it
  door: left, double, along LOADING_DOOR_ALONG, torches both sides
...
on hut:
  shutters: default
```

The walls line now says what the walls are; the frame no longer lives in a
look-around line 150 lines further down. (`frame:` still works, for files
that want it.)

## 2. Stacked storeys (built)

`room upper storey: above stone storey, jetty front JETTY` takes the x and z
of the room below and stands on the floor layer just over its top row
(walking level = the room below's top + 2). The jetty is a word: it moves
that wall out, and a recipe with corbels puts them under the jettied posts.
The tavern still keeps `UPPER_Y` as a dimension, because its stair part and
some labels count from it (see 6, proposed).

## 3. Partitions (built)

`partition: z 9` builds an inside wall across the room, wall to wall;
`partition: x 6 and 9, z 4..9` gives its span. The junction cells (on the
outer walls or an earlier partition) are left alone. Doors go under it as
indented lines, which replaces the corridor-as-a-wall-less-room trick, and
`door: at` takes a list, so three doors are one line. When the wall's recipe
has partition posts, the partition puts a post where it meets the wall.

## 4. Separate roof overhangs (built)

`roof: gable, overhang eaves 1, verges 2` (also `eaves 1, verges 2`);
`overhang N` still sets both. Neither real build needs different values yet;
it is in so the next build does not need a workaround.

## 5. Cutaways by room (built)

`views: upper cutaway = cutaway room upper storey` renders the room's floor
with everything above its walking level + 1 removed and its walls and
partitions cut to one row: the tavern's guest rooms, beds, chests, candles
and corridor are now visible (`tavern_mason_cutaway_room_upper_storey.png`).
An unknown room name is a `check` error.

## 6. Weathering: the trap made loud (built)

A style that weathers by each block's position sets
`style.weathers_by_position = True`. A file in that style with a `weather:`
line and no `game y:` gets a `check` warning that explains the trap.
`game y: none` says "weather by this file's own positions" and silences it:
the logging hut (whose castlekit form weathers in its module frame) and the
market stall (no site yet) now say so. No blocks changed.

## Proposed, not built

- **Room-relative levels in numbers.** The tavern still has `UPPER_Y` and
  `PLATE_Y` in about twenty labels, plans and the stair part (`plan upper
  storey level UPPER_Y`, `y UPPER_Y - 2`). Letting a number say `upper
  storey.floor` or `stone storey.top + 1` would remove them, but it makes
  numbers depend on statements that ran before them (today a dimension is
  known before the first statement). That is a real change to how numbers
  work, worth its own review. Not built.
- **`posts mirrored`.** A recipe option to put a partition's post on the
  opposite wall too would give the Python tavern's back posts without
  numbers, and so make the variant above unnecessary. Not built until the
  owner chooses which back wall is right.
- **Plane cutaways.** `cutaway z 8` (walls in front of a plane removed, from
  an iso camera) would show any slice. `section x/z N` already gives a flat
  version, and the room cutaway covered the tavern's need. Not built.
- **Recipes in a `.mason` file.** A `wall recipe <name>:` block would let a
  one-off build define a construction without Python. Every recipe so far
  is house style, which belongs in the style module. Not built.
- **Gable windows from the ridge.** `window: right gable, either side of the
  ridge, 2 high` would replace the tavern's `RIDGE_Y - 3..RIDGE_Y - 2`
  arithmetic. It is one line in one build, so not worth the extra syntax yet.

## What was checked

- `check_mason_identity.py`: hut TOTAL DIFF 0 (2323 blocks), tavern TOTAL
  DIFF 0 (1358 blocks).
- `tests/test_mason.py`: new tests for each feature (recipe rows, columns,
  overrides, lintels, jambs, sills, weathering exclusion; stacked storeys and
  corbels; partitions, junctions, partition posts, partition doors; eaves and
  verges; gable king posts; the weathering warning; the room cutaway).
- `scenes/greymantle/test_mason_tavern.py`: the variant differs from the main
  file in its walls line only, and differs from Python only in the two back
  posts; the upper cutaway shows all six bed halves.
