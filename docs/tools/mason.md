# Mason: the build language

Mason is a small language for writing a build as plain notes, without
Python. A `.mason` file compiles to blocks, and the same file always gives
the same blocks. It is a prototype; [the proposal](../proposals/build-language.md)
explains why it exists and what it can and cannot do yet.

```
python -m blockrender.mason check   scenes/greymantle/market_stall.mason   # find mistakes
python -m blockrender.mason explain scenes/greymantle/market_stall.mason   # what each line did
python -m blockrender.mason render  scenes/greymantle/market_stall.mason   # the pictures
python -m blockrender.mason hash    scenes/greymantle/market_stall.mason   # fingerprint of the blocks
python -m blockrender.mason blocks  scenes/greymantle/market_stall.mason   # every block, sorted
python -m blockrender.mason parts   scenes/greymantle/market_stall.mason   # the style's parts
```

Add `--variant NAME` to build a named variant, and `--out DIR` to render
somewhere other than `out/`.

Three complete examples are in the repo:

- `scenes/greymantle/market_stall.mason`: a small shop written from scratch.
- `scenes/greymantle/logging_hut.mason`: the logging hut, block for block the
  same as its Python form.
- `scenes/greymantle/tavern/tavern.mason`: the tavern (cellar, taproom, bar,
  jettied guest-room storey, gable roof, chimney, scissor stair), block for
  block the same as its Python form, `tavern_kit.py`.

`python scenes/greymantle/check_mason_identity.py` compares both against their
Python forms.

## Reading a Mason file

A Mason file starts with the language version it is written in:

```
mason: 1
title: Market stall
```

A file without a `mason:` line is read as version 1, and `check` warns.

A Mason file is a list of lines. Each line is a **head**, a colon, and a
**value**:

```
roof: gable, ridge along x
```

A line that ends with a colon owns the lines indented below it:

```
room hut: x 2..10, z 2..10
  walls: height 5
  roof: gable
```

So a line that owns nothing always has something after its colon. A
statement that needs nothing more than its defaults says so with the word
`default` (`frame: default`, `shutters: default`); a bare `frame:` is an
error that suggests it.

- **Comments** start with `#` and run to the end of the line, anywhere on
  it, with or without a space after the hash (`#walls` and `# walls` are
  both comments). `#` is a plain character in exactly two places: as the key
  of a legend entry (a line `#: ...` under `legend:` or under a legend
  heading, see *Plans*), and in grid rows, which are taken as drawn.
- **Indent** with spaces, never tabs. Lines at the same depth must line up.
- A value is a list of **phrases** separated by commas. The first phrase
  usually says *what* (a block, a role, a kind of roof, a wall). Every other
  phrase is a word and its value: `height 5`, `ridge along x`, `facing front`.
  Some words take no value: `double`, `spacers`.
- **Quotes**: label text may be put in double quotes, so that it can hold
  commas: `label: "Goods: hay, barrels and water", at forecourt`. Quotes are
  only for label text.
- Only letters, digits, spaces and `. , : ; + - * / = ' ? ! "` are allowed
  on a line. Grid rows, legend keys, quoted label text and a label's plan
  symbol (`at plan cellar: |`) may use any character.

### Numbers

| Write | Means |
|---|---|
| `5`, `-1` | a whole number |
| `HUT_X0 + 8` | arithmetic with `+ - * /` on dimensions (`*` and `/` go first; there are no brackets) |
| `HUT_DEPTH / 2` | divides and rounds down: `9 / 2` is 4, `-7 / 2` is -4 (`//` is an error that suggests `/`) |
| `2..10` | every number from 2 to 10, both ends included |
| `4 and 6 and 8` | a list; `2..4 and 9` mixes ranges and numbers |

Lists multiply: `x 3 and 5, z 12` is two blocks; `x 2..4, y 0..1, z 3` is six.

### Coordinates

Mason uses the repo's coordinates: **x** runs left to right across the
front, **y** is up, **z** runs into the build. A block at `x 3, y 0, z 4`
fills the cube from (3, 0, 4) to (4, 1, 5). `y 0` is the walking level; the
ground and floors sit at `y -1`.

Two words name those layers, so you need not write `y -1`. Use one of them
in place of `y` on a `place:`, `fill:`, `clear:` or `label:` line:

| Word | Means |
|---|---|
| `ground` | the layer under the walking level: `y -1` (the row the `ground:` line paints by default) |
| `floor` | a room's floor layer: the row its `floor:` line lays (`y -1`, or one under `top N`). The room is the one the line is under (or `on <room>:`), or the room named by `at` |

```
fill: paving, at front yard, ground
on hut:
  place: red_carpet, x 5..7, z 4..5, floor
```

`floor` outside a room is an error, and so is giving `y` with either word.
The anchor `hut.floor` (see *Anchors*) means the same layer, inside the
walls; the walking row on top of it is `hut.bottom`.

### Mistakes

Every mistake is reported with its file and line, and a guess when one is
close:

```
scenes/greymantle/market_stall.mason:40: unknown word "overhung" in "overhung 1"
  (did you mean "overhang"?); this line takes: ridge along, overhang, top, ...
```

Unknown words, blocks, roles, places, dimensions, view names and grid
characters are all errors. Nothing is silently ignored.

`check` reports **every** error it can find in one run, sorted by line, and
then a count; it exits with 1 if there is any. A line with an error is
skipped and the next one runs. Errors that only follow from an earlier one
are left out, so one typo gives one error: if `room shed:` fails, the
`on shed:` lines and the labels `at shed` stay quiet; if a dimension fails,
the lines that use it stay quiet; if a room's `walls:` line fails, its
`roof:` (which needs the walls) stays quiet.

```
e.mason:21: unknown block or role "bsae" (did you mean "base" or "barrel"?)
e.mason:24: unknown block or role "lantrn" (did you mean "lantern" or "sea_lantern" or "soul_lantern"?)
e.mason:29: unknown dimension WW (did you mean "W"?); add it under dimensions:
e.mason: 3 errors
```

Mistakes in the shape of the file (indentation, a missing colon, a bad
character) are found first and are also all listed; the header lines other
than `dimensions:` and `views:` stop at their first error, because every
line below needs them.

`check` also prints **warnings**, which never stop the build: a label given
with bare numbers (`label: Tool chest, x 2, z 10`), because it drifts when a
dimension changes (point it at a name instead, see *`label:`*), and a file
without a `mason:` line.

## Order: top to bottom, and the look-around lines

Lines run from the top of the file to the bottom. The lines inside a room run
in their own order, at the room's place in the file. **A later line paints
over an earlier one.**

Most lines paint whatever is there. A short, named list of **look-around
lines** also read what is already built and place only where it fits, so
for them the order decides *whether* they place, not only what wins:

| Look-around line | What it looks at |
|---|---|
| `frame:` | replaces only the room's plain wall blocks (so doors and windows stay) |
| `shutters:` | needs the room's wall block beside the glass, not the only block between two windows, and free cells in front |
| `pots:` | needs an empty cell beside the door with a block under it |
| `path:` | needs a block under each step (the `over` block, if given) and an empty cell above it |
| `place:` / `fill:` with `only on <block>` or `only empty` | only cells that hold that block, or empty cells |
| `weather:` | weathers only the style's weathering block (greymantle: stone bricks) among the blocks built so far, so it acts on what is above it in the file |

For every one of these checks a **weathered block counts as the block it
was weathered from** (from the style's weathering table: greymantle's
cracked and mossy stone bricks count as stone bricks, so as `wall` when the
wall role is stone bricks). So `weather:` may go before or after `frame:`,
`shutters:` and `path:` and gives the same blocks. Parts (`part:`) are
Python and may also look; a part's own documentation says what it reads
(greymantle's `chimney fire` picks its housing by the block under its top
row).

`explain` shows all of this: for each line, how many blocks it placed, how
many of those painted over something, how many it cleared, and how many are
still standing at the end. A line with nothing standing is a line you can
delete or must move. A look-around line is marked `looks`, with the cells it
left alone and why:

```
 line  placed  over removed standing         statement
   87       4     0       0        4  looks  shutters: spruce_trapdoor
                                        skipped 4: beside the glass is not wall (4)
   93      24    24       0       24  looks  weather: all
```

## Header

These lines describe the whole file. Put them at the top.

| Line | Example | Meaning |
|---|---|---|
| `mason:` | `mason: 1` | The language version. Missing, the file is read as version 1 with a warning; write it in every file. |
| `title:` | `title: Market stall` | The title on every picture. |
| `name:` | `name: logging_hut_mason` | The output name: pictures are `out/<name>_<view>.png`. Default: the file name. |
| `style:` | `style: greymantle` | The style folder `scenes/<style>/` that gives roles, weathering and parts. `style: plain` uses only this file's `roles:`. |
| `colourway:` | `colourway: light` | The style's accent colourway (greymantle: `light`, `dark`). |
| `plot:` | `plot: 16 by 16, border 2` | The plot: x 0..15, z 0..15. `border` is the lane width round the usable area. Defines the place `plot`. |
| `front:` | `front: +z` | Which side is the front. Default `-z` (the repo's convention). |
| `compass:` | `compass: north -z` | Which way north points. Then `north`, `east`, `south`, `west` may be used as aliases, and the pictures draw a compass rose. |
| `seed:` | `seed: market-stall` | The weathering's hash. Default: the style's own (greymantle: `kit`). |
| `game y:` | `game y: GROUND` | The in-game Y of the walking level, y 0 (a number or dimensions), or `none` to weather by the file's own positions. The blocks stay where they are; only `weather:` uses it (see *`weather:`*). In a style that weathers by position (greymantle), a file that weathers without this line gets a `check` warning. |
| `dimensions:` | see below | Every number with a name and a source. |
| `roles:` | see below | This build's own blocks for roles. |
| `views:` | `views: hero = iso front-left, plan level 0` | The pictures `render` makes, optionally named (see *Views*). |
| `variant NAME:` | see below | A named material alternative. |

### Directions

```
                     back
           +-----------------------+
           |                       |
     left  |   the build, seen     |  right
           |   from above          |
           |                       |
           +-----------------------+
                     front
                       ^
                       |
          you, outside, facing the front
```

Directions are said from where **you stand: outside the build, facing its
front**. `left` and `right` are your left and right, `back` is the far
side. Every plan grid and every plan picture is drawn this way round (front
at the bottom), and every picture has a small **front arrow** in its top
right corner that points the way the front faces, so you can check a picture
against the file. Write these words; they are the house vocabulary.

| Word | Meaning |
|---|---|
| `front`, `back`, `left`, `right` | as in the diagram |
| `up`, `down` | y |
| `north`, `east`, `south`, `west` | aliases, after a `compass:` line (then the pictures also draw a compass rose) |
| `+x`, `-x`, `+z`, `-z` | the raw axes |

The `front:` line says which axis the front faces: with the default `-z`,
left is `-x` and right is `+x`; with `front: +z` (the logging hut), left is
`+x` and right is `-x`.

### `dimensions:`

```
dimensions:
  SHOP_X0: 4, proposal
  WALL_TOP: 5, user: stated in chat, Dec 2026
  RIDGE_Y: WALL_TOP + 1 + HUT_DEPTH / 2, derived
```

A dimension name is UPPER_CASE. After the number comes its source, one of
`user`, `screenshot`, `estimate`, `proposal`, `agreed`, `house-style`,
`style`, `derived`, then any note. A dimension without a source is an error.
A dimension may use the ones above it.

### `roles:`

```
roles:
  wall: birch_planks
  shutter: spruce_trapdoor
```

A role is a name for a job in the build (`wall`, `base`, `roof`,
`roof_stairs`, `timber`, `door`, `glass`, ...). The style gives every role a
block; these lines change it for this build, or add new roles. Everywhere a
block goes you can write a role or a block id; a role wins when a word is
both. Write roles, not blocks, so the style and its variants can restyle the
build.

### Default roles

Most room lines start with a role, and it is nearly always the same one, so
you may leave it out: `walls: height 5` means `walls: wall, height 5`, plus
whatever the style adds. Write the role only when it differs
(`walls: base, height 3`). An option the style supplies can be switched off
with `none` (`walls: height 5, footing none`).

| Line | Left out, it uses | Greymantle adds |
|---|---|---|
| `walls:` | role `wall` | `base course base`, `footing base` |
| `floor:` | role `floor` | |
| `beams:` | role `timber` | |
| `shutters:` | role `shutter` | |
| `pots:` | role `flower_pot_plant` | |
| `path:` | role `path` | |
| `frame:` | `posts frame_post`, `plate frame_plate` | |

So `shutters: default` and `frame: default` are whole lines: `default` as
the first phrase means "the defaults for everything I leave out", and more
options may follow it (`frame: default, plate none`). An empty value
(`frame:`) is an error that suggests `default`. If a default role is not
defined (in the style or the file's `roles:`), the line is an error that
says to add the role or name a block.

### `variant NAME:`

```
variant timber:
  roles:
    wall: spruce_planks
    roof: dark_oak_planks
  colourway: dark
```

A variant holds `roles:` and `colourway:` only. Build it with
`--variant timber`; its pictures are `out/<name>_timber_<view>.png`.

## Places

A place is a named box. Lines can then say `at hut.front` instead of
coordinates.

| Line | Example |
|---|---|
| `room <name>:` | `room hut: x 2..10, z 2..10` |
| `area <name>:` | `area log yard: x 11..13, z 2..13` |

A **room** can have walls, a floor, a roof, doors and windows (its lines are
indented below it). An **area** is a footprint for roofs, plans and
anchors. Both take `x` and `z` ranges, an optional `y` range (default 0), or
`at` another place. An area may also be a piece of a room's wall, given the
way wall furniture is (see *By a wall*): `area hatch: in shop.front, along
1..6, up 1..3` names the serving hatch so that `clear: at hatch`, `at
hatch.bottom` and a label can use it. Names may have spaces, and any name may be used, even a
word Mason uses itself (`room path:`, `area ground:`), because the kind
comes first. `plot` is made by the `plot:` line. The old order
(`hut: room, ...`) is an error that shows the new one.

A room may stand **on another room** instead of giving its own numbers:

```
room upper storey: above stone storey, jetty front 1
```

`above <room>` takes the x and z of the room below (its walls: line must come
first) and puts the walking level on the floor layer just over that room's
top row: walking level = the room below's top + 2 (the tavern: stone walls
y 0..4, floor and sill beams y 5, guest rooms walk at y 6). `jetty front 1`
(or `jetty front 1 and left 1`) moves those walls out over the room below; a
wall recipe with corbels puts them under the jettied posts. `x` or `z` may
still be given to change the footprint; `y` may not.

`on <name>:` comes back to a place later in the file:

```
on hut:
  shutters: default
```

### Anchors

An anchor names part of a place. Join the parts with dots and add offsets
with ` + ` (spaces round the plus):

| Anchor | Means |
|---|---|
| `hut` | the whole box (a room's y runs from 0 to its wall top) |
| `hut.inside` | the box 1 in from each wall |
| `hut.front`, `.back`, `.left`, `.right` | the 1-thick slab on that side (compass words too, after a `compass:` line) |
| `hut.front-left` | a corner column |
| `hut.top`, `hut.bottom` | the top row; the bottom row (for a room, the walking row, y 0) |
| `hut.floor` | a room's floor layer inside its walls: the row its `floor:` line lays (y -1, or one under `top N`), the same as the word `floor` |
| `hut.roof` | the box round the blocks the place's `roof:` line laid (`log yard.roof.back`: its back slab) |
| `hut.centre` | the middle column, on the floor row (rounding down) |
| `plot.usable` | the plot inside its border |
| `hut.inside.back + up 2` | moved 2 up |
| `front door`, `left door` | the room's door on that wall, both halves (the room the line is under, or the one room that has such a door) |
| `back window` | every window cell on that wall |
| `plan shop: s` | the cells the plan of `shop` drew with `s`; `plan cart bay level 1: l` picks one level of several. A part's plan counts too (`plan storage cellar: D`) |

The anchors that name doors, windows, roofs and plan symbols look at what
the lines above have built, so they must come after those lines (labels
usually go at the end anyway). A plan symbol may be any character but `#`
and `,` (`#` starts a comment), and it must be drawn in that plan: `at plan
shop: q` with no `q` in the grid is an error that lists the symbols it has.

Anywhere `at` is allowed, `x`, `y` and `z` can narrow it:
`place: lantern, at hut.inside.back, x 4, y 3`. On `place:`, `fill:` and
`clear:`, `at` may name several places joined by `and`
(`place: timber_fence, at awning.front-left and awning.front-right, height 3`).

## Statements

### `ground:`

```
ground: pad, border lane
```

The plot's ground row (`ground`, y -1): `pad` everywhere, `lane` in the
border. `y N` moves it.

### `place:` and `fill:`

```
place: lantern, x 3, y 4, z 6, hanging
place: item_frame, item saw, on hut.inside.left, along 6..7, up 2
place: timber_fence, at awning.front-left and awning.front-right, height 3
fill: worn_ground, at log yard, ground
place: timber_planks, x 2..9, z 1, only on grass_block
```

The same statement under two names. The first phrase is a block or role (or
one of the *pseudo-blocks* below). Then where (`at`, `x`, `y`, `z`; `y`
defaults to 0, or `ground` / `floor` for y) and any **block properties**:

| Property | Values |
|---|---|
| `facing`, `wall` | a direction (`facing front`, `wall left`, `facing up`) |
| `axis` | `x`, `y`, `z` |
| `half` | `bottom`, `top`, `lower`, `upper` |
| `hinge` | `left`, `right` |
| `open`, `lit`, `hanging`, `powered`, `waterlogged` | on its own means yes; or `yes` / `no` |
| `level`, `count` | a number |
| `item`, `fill`, `shape`, `type` | a word (`item axe`, `fill water`) |
| `plant` | a block or role (`plant red_tulip`) |

Extra words: `height N` (a column N blocks tall from each cell), `only on
<block>` (only replace that block, or a block weathered from it), `only
empty` (only fill empty cells). With either `only` word the line is a
look-around line (see *Order*).

**By a wall.** Wall furniture (item frames, torches, signs, lanterns), and
anything else that belongs to a wall, can be placed by the room instead of
by plot coordinates. `place:`, `fill:`, `clear:` and `area` take this form:

```
place: item_frame, item saw, on hut.inside.left, along 6..7, up 2
place: torch, on hut.front, along 2, up 2
place: flower_pot, plant red_tulip, in shop.front, along 2 and 5, up 2
```

- `on <room>.inside.<side>`: the row of cells just inside that wall;
  `on <room>.<side>`: the row just outside it; `in <room>.<side>`: the wall
  itself (a hatch cut into it, a counter laid in it).
- `along N` counts the wall's blocks from a corner. **One rule, the same
  inside and outside:** the front and back walls count from their **left**
  end, the left and right walls from their **front** end. Left and front
  are the house's (seen from outside, facing the build's front), so you
  never have to imagine turning round. The corner block is `along 0`, the
  first block past it `along 1`. So `along 2` is the same wall block from
  inside and from outside: inside, the cell just behind it; outside, the cell
  just in front of it. Inside a room the corners cannot be reached, so
  inside runs from `along 1` to the last block before the far corner.
  `along 1..3` is three blocks; `along 2 and 5` is two.
- `up N`: rows above the room's walking level (`up 2` is y 2 in a room on
  the ground).
- With `on`, the block's `wall` property is set to that wall (the frame
  hangs on it), unless the line gives `wall` or `facing` itself. `in` sets
  no property.
- Doors and windows take `along` too (`door: right, along 3`,
  `window: left, along 2..3, y 2..3`), so everything on one wall is counted
  the same way. `at N` (plot x or z) still works.

```
   a 9 by 9 room seen from above, the front at the bottom

          back wall:  0  1  2  3  4  5  6  7  8  ->
                    +--+--+--+--+--+--+--+--+--+
                  8 |                          | 8
                  7 |                          | 7
   left wall:     . |      along 0 is the      | .     right wall:
   front to back  2 |      corner block        | 2     front to back
         ^        1 |                          | 1           ^
         |        0 +--+--+--+--+--+--+--+--+--+ 0           |
          front wall: 0  1  2  3  4  5  6  7  8  ->

                    you stand here, outside the front

   front and back walls: from the left corner, left to right
   left and right walls: from the front corner, front to back
   inside the room: along 1..7 on every wall; outside: along 0..8
```

A wrong `along` is an error that says the range of that wall.

### Pseudo-blocks

Words that go where a block goes (in `place:`, `fill:` and plan legends)
but are not one block:

| Pseudo-block | What it places |
|---|---|
| `leave` | nothing: the cell keeps whatever is there. `.` in a plan means `leave` unless the legend says otherwise |
| `air` | removes the block in the cell (with `height N`, a column of them) |
| `lantern post` | a fence post (role `fence`) 2 high with a lantern (role `lantern`) on top; `height N` sets the post's height, `post <block or role>` the post block and `light <block or role>` the block on top, e.g. `lantern post, post spruce_fence, light soul_lantern`. It takes no block properties |

One more word works like them in options: `none`, for an option a style
supplies by default (`footing none`, `plate none`).

### `clear:`

```
clear: at hatch
clear: in shop.front, along 1..6, up 1..3
clear: x 5..10, y 1..3, z 6
```

Removes every block in the box. It takes the same places as `place:`
(`at`, several joined by `and`, `x`/`y`/`z`, or by a wall).

### Room lines

These go indented under a room (or `on <room>:`).

| Line | Example | What it does |
|---|---|---|
| `floor:` | `floor: timber_planks` | The floor inside the walls, one row under the walking level (the room's `floor` layer). `top N` raises it (floor top at y N). |
| `walls:` | `walls: height 5` or `walls: stone, height 4` | The four walls from the walking level up to `height` (the top row is walking level + height), in the `wall` role unless the line starts with another block. `base course`: the bottom row in another block. `footing`: a row under the walls at y -1. Greymantle gives both, in `base`, by default. When the first word names one of the style's **wall recipes**, every wall cell is textured by its role instead: see *Wall recipes*. |
| `ceiling:` | `ceiling: default` or `ceiling: spruce_planks` | The room's inside at its walls' top row (`y N` to move); default role `ceiling`. |
| `partition:` | `partition: z 9` or `partition: x 6 and 9, z 4..9` | An inside wall: at each `x` (running front to back) or `z` (running left to right), wall to wall unless the other axis gives its span. Cells on the outer walls or on an earlier partition are the junctions and stay as they are. Rows from the walking level up to under the walls' top row, or `height N`. Block: first word (a block, role or wall recipe, whose field it uses), else role `partition`, else the walls' block. Indented `door:` lines put doors in it (see below). Where it meets an outer wall whose recipe has partition posts, that wall column becomes a post. |
| `roof:` | `roof: gable, ridge along x` | See *Roofs*. |
| `door:` | `door: front, along 4, lintel feature, torches both sides` | A door in a wall: `along N` (counted from the corner, like wall furniture: see *By a wall*; a double door takes `along N` and `N + 1`), `at N` (plot x on the front and back walls, z on the side walls; a double door's first cell; `at 5 and 8 and 10` makes a door at each) or `centre`; `double` for a pair; `hinge left/right`; `lintel` a block over it (`lintel none` for none; a recipe wall gives its own); `torches both sides` outside at the lintel's height; `material` the door block (default role `door`); `y` the floor (default the walking level). |
| `window:` | `window: front, at 4 and 10, wide 2, up 1..2` | Glass (role `glass`, or `glass <block>`) in a wall: `along` (from the corner, see *By a wall*) or `at` (plot x or z), each `wide N` columns from there (default 1); `y` (absolute rows) or `up` (rows over the walking level). A recipe wall adds its window lintel, sill and jambs. |
| `beams:` | `beams: at x 4 and 6 and 8, hanging lanterns` | Tie beams across the room at the wall top (`y N` to move), each with a lantern hanging under the middle. |
| `frame:` | `frame: default` or `frame: posts timber, plate none` | A timber frame: posts up the corners and a plate round the wall top. Only replaces plain wall blocks (a weathered one counts), so doors and windows stay. |
| `shutters:` | `shutters: default` or `shutters: spruce_trapdoor` | An open trapdoor flat on the wall each side of every window, where the wall beside the glass is the room's wall block (a weathered one counts), it is not the only block between two windows, and nothing is in front. |
| `pots:` | `pots: beside front door` or `pots: red_tulip, beside front door` | A flower pot each side of a door, outside, where the cell is empty and has ground under it. |
| `path:` | `path: from front door, to plot.usable.front, over paving` | A 1-wide path (role `path` unless named first) from a door straight out to the far side of a place, on the ground row, only over `over` blocks (a weathered one counts) with nothing standing on them. |

A door under a `partition:` line faces the way its first word says, which
must be across the partition:

```
partition: z CORRIDOR_WALL_Z
  door: front, at ROOM_A_DOOR and ROOM_B_DOOR and ROOM_C_DOOR, material room_door
```

Name a door by its wall: `front door`, `left door`. The room must have
exactly one door on that wall (partition doors do not count). The roles each line uses when it does not
name one are in *Default roles*. `frame:`, `shutters:`, `pots:` and `path:`
are look-around lines (see *Order*).

### Wall recipes

A style may declare named **wall recipes** (in its `mason_parts.py`, see *For
style authors*): how it builds a wall, as an algorithm that picks each wall
cell's block from the cell's role in the wall. A room then writes

```
walls: stone, height 4
walls: timber frame, height 4, posts at x 6 and 9
```

and gets the whole texture. Each cell of the wall ring, from the walking level
to the top row, is classified, first match wins:

| Role | Which cells |
|---|---|
| top | the top row: a wall plate, or a band course at the top |
| base | the bottom row: a plinth or base course |
| corner | the four corner columns, between base and top |
| post | a post column: every N blocks from the corner (`posts every N`), at `posts at x ...` (front and back walls) or `posts at z ...` (side walls), and where a `partition:` meets the wall when the recipe has partition posts |
| band | a band course at a row counted from the walking level |
| field | everything else |

and the row under the wall is the **footing** (a foundation course, or under
a jettied storey its sill beams). A recipe may lay the footing, base and top
as logs along the wall (axis x on the walls along x, corners included; axis
z on the others), put **corbels** under the posts and corners of a jettied
wall (see `above ..., jetty` in *Places*), give doors a **lintel**, windows
a **lintel**, a **sill** and **jambs**, and fill a gable end with its field
round a **king post** (`roof: gable, gable ends timber frame`). A recipe may
also keep the style's weathering off its blocks.

The walls line may override a recipe: `base course <block>|none`, `footing
<block>|none`, `top <block>|none`, `field <block>`, and add `posts at x ...`
/ `posts every N`. The blocks are roles, so `roles:` and the colourway still
change them. Without a recipe word, `walls:` is the explicit form above,
unchanged.

Greymantle's recipes (`python -m blockrender.mason recipes scenes/greymantle/<file>.mason` lists them):

| Recipe | Lays |
|---|---|
| `stone` | footing and base course `base` (cobblestone), field `wall` (stone bricks, weathered by `weather:`), top `accent_a` (the colourway's band: polished diorite in `light`), door lintel `feature` |
| `timber frame` | footing (sill) and top (plate) `frame` (dark oak log) laid along the wall, posts `frame` at the corners and where partitions meet the wall, field `plaster` (calcite), corbels `corbel` (dark oak stairs) under jettied posts, gable king post `frame` |
| `framed` | footing and base course `base`, field `wall`, corner posts `frame_post` and a plate `frame_plate` laid along (stripped spruce), door lintel `feature`: the warm trim of the castlekit forms, as one walls line |

The tavern's upper storey, as written:

```
room upper storey: above stone storey, jetty front JETTY
  floor: floor_boards
  walls: timber frame, height UPPER_ROWS, posts at x POST_X1 and POST_X2
  ceiling: default
  partition: z CORRIDOR_WALL_Z
    door: front, at ROOM_A_DOOR and ROOM_B_DOOR and ROOM_C_DOOR, material room_door
  partition: x POST_X1 and POST_X2, z UP_Z0..CORRIDOR_WALL_Z
```

The sill beams, the corbels under the front posts, the posts at x 3, 6, 9
and 12 front and back and at z 9 on the sides (where the corridor wall meets
them), the plate and the plaster all come from the recipe. Without `posts at
x ...` the recipe puts posts only at the corners and the partitions, so the
back wall loses its middle posts: `tavern/tavern_recipe.mason` is that
variant, rendered beside the Python tavern (`tavern_recipe_mason_compare.png`).

### Roofs

| Roof | Example | Shape |
|---|---|---|
| `gable` | `roof: gable, ridge along x` | Two slopes of stairs up to a ridge, starting just above the wall top. An odd width has a ridge row of `cap` blocks; an even width meets in two stairs. The gable ends are filled with the walls' block (`gable ends <block>`, or `gable ends none`). |
| `hip` | `roof: hip, overhang 1` | Rings of stairs stepping in on all four sides, capped on top. |
| `lean-to` | `roof: lean-to, falls left, top 5` | One slope over a place, high at `top` and one lower per row toward `falls`. |
| `flat` | `roof: flat` | One row of `cap` over the place. |

Every roof takes `stairs <block>` (default role `roof_stairs`), `cap
<block>` (default role `roof`), `top N` (the row it sits on; default the
wall top) and `overhang N`. A gable may give its two overhangs apart:
`overhang eaves 1, verges 2` (also `eaves 1, verges 2`): the eaves run
along the ridge's sides, the verges past the gable ends; `overhang N` sets
both. `gable ends <recipe>` fills the gable ends from a wall recipe (its
field, with its king post on the ridge row).

### Plans

A plan draws one level from above as a picture of characters:

```
plan shop level 0:
  legend:
    #: leave                 # the walls, already built
    b: barrel, facing up
    c: chest, facing front
    h: hay_block, axis y
    s: bench, facing back
  grid:
    ########
    #bbc.h.#
    #......#
    #..s...#
    ########
```

- The grid is a **top view with the front at the bottom** and the viewer's
  left on the left. Rows go from the back to the front.
- The grid covers the place exactly: one row per block of depth, one
  character per block of width. A wrong size is an error that says the size
  expected.
- Every character must be in the legend, and every legend entry must be
  used. A space is an error (use `.`).
- `.` means `leave` without a legend line. A legend may still give `.`
  another meaning (the storage cellar's says `.: floor`). No other character
  has a default; `#` in particular must be in the legend.
- A legend line's key is the one character before the colon, whatever it is:
  `#: wall` is an entry, not a comment. After the value, `#` starts a
  comment as usual (`#: leave   # the walls`). A legend line that does not
  start with a character and a colon, such as `# the walls`, is a comment.
- A legend entry is anything `place:` takes: a block or role with
  properties, `height N`, or a pseudo-block (`leave`, `air`, `lantern post`).
- Several plans of the same place at different levels build something layer
  by layer (see the hand cart in `logging_hut.mason`).
- A **legend heading** groups entries that share words. A line of several
  words ending in a colon, with entries indented under it, adds its words to
  each of them as one more phrase:

  ```
  legend:
    #: wall
    bay back run:
      N: chest run, facing front, woods oak spruce birch
      1: copper chest, facing back
      n: copper golem
  ```

  reads as `N: chest run, facing front, woods oak spruce birch, bay back run`
  and so on, so everything for one bay sits together. A heading takes no
  value and headings do not nest.

### `part:`

```
part: chimney fire, x 6, z 3, top 11
```

A part is a named piece whose geometry is too algorithmic to write as
notes; the style folder provides it in Python (its `mason_parts.py`). A part
line is checked like any other: unknown option words are errors.
`python -m blockrender.mason parts FILE` lists the style's parts.

Greymantle's parts:

| Part | Options | What it draws |
|---|---|---|
| `cellar shell` | `depth N`, `dig`, `sunken strip`, `at <place>` (default the plot) | The storage cellar's ring wall, floor and ceiling slabs, digging out the plot first. |
| `cellar stair` | `x N` or `z N` (the flight's line), `from N` (the bottom tread), `depth N`, `climbing <direction>`, `step`, `fill`, `headroom` | A straight stair 1 wide from the cellar up to the ground floor, solid under every tread. |
| `chimney fire` | `x`, `z`, `top` (the stack's top row), `housing trapdoor/wide/none`, `fire yes/no`, `hay yes/no` | The style's lit campfire on a chimney, hidden in its housing. |
| `storage cellar` | `depth N`, `chests high N`, `spacers`, `band N`, `cornice N`, `frames labelled/open`, and a `plan:` | The one storage room, drawn from a plan grid at the cellar floor (below). |
| `scissor stair` | `z N` (or `x N`: the 1-wide strip), `landing N` (the landing cell along the strip), `up N`, `down N` (treads), `climbing <direction>` (both flights climb toward the landing), `step`, `cellar step`, `stringer`, `fill`, `railing`, `railing side <direction>`, `headroom` | The tavern's stair: an up flight (block y 0 .. up-1) and, under it, a cellar flight (block y -2 down, solid `fill` under each tread) from one landing cell, with `headroom` rows carved clear over every tread. It reads the ground-floor row (y -1) after carving: the `stringer` under the up flight's low end stays only where that floor stays, and the `railing` goes beside the cellar flight only where the floor was opened. |

The `storage cellar` plan's legend words:

| Legend | Options | Meaning |
|---|---|---|
| `wall` | | The outer ring (every edge cell) and solid walls inside |
| `floor` | | Open floor |
| `stair` | | The cellar stair's cells (drawn by its own line) |
| `stair foot` | `button <direction>`, `lantern above` | The cell you step off the stair onto |
| `iron door` | | The one door, in a wall, beside the stair foot |
| `chest run` | `bay <words>`, `facing <direction>`, `woods oak spruce ...` | A straight run of double-chest columns against a wall; one wood per column (`spare` for an unlabelled one) |
| `pillar` | | A solid pillar |
| `strip` | | The sunken strip in front of the runs |
| `step` | `climbing <direction>` | A step stair out of the strip |
| `spine wall` | `high N` | The inner chest wall |
| `spine chests` | `bay <words>`, `facing <direction>` | The chests along one face of the spine |
| `copper chest` | `bay <words>`, `facing <direction>` | A bay's copper chest (a hopper column and deposit barrel come up to the floor above) |
| `copper golem` | `bay <words>` | That bay's copper golem |
| `lantern` | | Floor with a lantern hung at the cornice |
| `tool chest` | `facing <direction>`, `frames axe saw` | A single chest with item frames above |

A bay is named in words, by where it is, in the house directions: `bay back
run`, `bay left run`, `bay spine right`. Write each bay as a legend heading
with its chest run, copper chest and copper golem under it (see
`logging_hut.mason`), so all the symbols of one bay read together.

### `weather:`

```
weather: from ground
weather: all
```

Applies the style's weathering (greymantle: some stone bricks become cracked
or mossy) at this point in the file, to every block from `y` up (`from ground` is
`from y -1`), or all. It
is the only variation in Mason and it is not random: each block's pick is a
hash of its position and the `seed:`, so it is the same on every run.
It weathers the blocks built above it in the file, so put it after the
walls. It may go before or after the look-around lines (`frame:`,
`shutters:`, `path:`): they count a weathered block as its base block.

The hash uses each block's **in-game** position: its Mason position with
`game y:` added to y. A build that stands at in-game Y 93 (the tavern, on a
plot pad whose walking level is Y 93) says `game y: 93` and weathers exactly
as it does in the world and in its Python form there, while the file keeps
`y 0` as the walking level. Without the line, y 0 is hashed as Y 0, and
in a style that weathers by position `check` warns: the pattern would change
the day the build moves. Say `game y: none` when the file's own positions
are meant (the logging hut, whose castlekit form weathers in its module
frame; the market stall, which has no site yet).

### `label:`

```
label: Front door, at front door, side left, on hero and front
label: "Goods: hay, barrels and water", at plan forecourt: h, side left
label: Stool, at plan shop: s, side right, on plan level 0
label: Hip roof, at shop.roof, side right
```

A label on the pictures: the text (in double quotes when it has a comma;
an unquoted label with a comma is an error that suggests the quotes), where
it points, `side left/right` (which column; plans and cutaways place it by
position), and `on` the views it belongs to, by name or written out
(default: every view). A view in `on` that is not on the `views:` line is an
error.

Point labels at **names** (`at` and any anchor: a place, `hut.roof`,
`front door`, `plan shop: s`); the label then follows the build when a
dimension changes. `x`/`y`/`z` (with `ground` or `floor` for y) still work,
with dimensions; a label given with bare numbers is allowed but `check`
warns about it. A label points at the exact middle of the box round what it
names. For `at plan shop: h` where `h` is drawn on several cells, that is the
middle of the smallest box holding all of them, at half the height of the
plan's level: two cells side by side give the line between them, and cells
far apart (a hay bale at each end) can give a point between them where
nothing is drawn. Use another symbol for the one cell you mean when that
matters.

## Views

`views:` lists the pictures, separated by commas. A picture may be given a
short name, `name = view`, so labels can say `on hero` instead of repeating
`iso front-left yaw 30`:

```
views: hero = iso front-left yaw 30, rear = iso back-right, plan level 0, front
```

Names are one or more words that do not start with a view word (`plan`,
`iso`, ...); unnamed views stay as they are. A name does not change the
file name.

| View | Picture | File |
|---|---|---|
| `iso front-left` | isometric from the front, on the viewer's left (also `front-right`, `back-left`, `back-right`; add `yaw 30` to turn toward the front face, `pitch 50` to look down more) | `<name>_iso_front_left.png` |
| `plan level 0` | top view cut just above that level, front at the bottom, like a plan grid | `<name>_plan_0.png`, `<name>_plan_m6.png` for level -6 |
| `cutaway level 0` | iso front-left looking down steeply, everything above level + 2 off | `<name>_cutaway_0.png` |
| `cutaway room upper storey` | the same camera, cut to one room's floor: everything above its walking level + 1 off, and its walls and partitions cut to one row, so beds, chests and candles show over them | `<name>_cutaway_room_upper_storey.png` |
| `front`, `back`, `left`, `right` (or compass words) | an elevation from that side | `<name>_front.png` |
| `section x 5` | an elevation from the low side with x below 5 cut away (also `section z N`) | `<name>_section_x5.png` |

Every picture's footer names the file, the block count and the start of the
block fingerprint. Every picture has a front arrow in its top right corner
(on an elevation, where the front faces you or away, it says so), and a
compass rose beside it when the file has a `compass:` line.

## Determinism

`hash` prints the sha256 of the sorted block list (`blocks` prints the list
itself: `x y z block key=value;...`, one block per line, sorted by
position). The same inputs give the same hash on every run, in every
process, on every machine: there is no random state anywhere, dictionary and
set order never decides which block wins, and weathering is a hash of
position and seed.

**What the blocks depend on.** "The same inputs" is four things, not one:

1. the `.mason` file;
2. the style: its roles, its default roles and its weathering table
   (greymantle: `scenes/greymantle/styles/greymantle.json`);
3. the style's parts code (`scenes/<style>/mason_parts.py` and what it
   calls, for greymantle `castlekit`);
4. the language version (`mason: 1`) and this compiler.

Change any of them and the hash may change. That is intended; what matters
is that a change is **seen**.

**Pinned hashes.** Each example's hash is written down in a test
(`scenes/greymantle/test_mason_hut.py`, `PINNED`), and the same test
compiles each example in fresh processes with different `PYTHONHASHSEED`
values and checks they give the pinned hash. The logging hut and the tavern
together use every greymantle part, so the parts are held to it too. `tests/test_mason.py`
does the same seed check for a plain-style file.

When a change to the blocks is **intended** (a new roof shape, a role
changed in the style, a fix in a part):

1. run `python -m blockrender.mason blocks FILE > before.txt` on the old
   code and again after the change, and `diff` the two;
2. check that every changed block is one you meant to change (render and
   look as well);
3. put the new `python -m blockrender.mason hash FILE` in `PINNED`, and say
   in the pull request which blocks changed and why.

An unexplained hash change is a bug.

## For style authors: `mason_parts.py`

A style folder makes itself available to Mason with a `mason_parts.py`
that defines `setup(style)`:

```python
from blockrender.mason.parts import Part
from blockrender.mason.walls import Recipe

def setup(style):
    style.role_table = lambda colourway, overrides: {...}   # role -> block
    style.weatherer = lambda world, seed: ...               # pure: position + seed only
    style.weathered = {'cracked_stone_bricks': 'stone_bricks', ...}  # weathered -> base
    style.default_seed = 'kit'
    style.canvas = lambda world, resolve: ...               # the style's drawing helper for parts
    style.add(Part('chimney fire', fn, keys={'x': 'int', 'z': 'int', 'top': 'int'},
                   required=('x', 'z', 'top'), doc='...'))
    style.add_recipe(Recipe('stone', field='wall', footing='base', base='base',
                            top='accent_a', door_lintel='feature'))
    style.weathers_by_position = True   # check warns when a weathering file has no game y:
```

A `Recipe` (`blockrender/mason/walls.py`) takes role words for `field`,
`footing`, `base`, `top`, `bands={row: role}`, `corners` (default: the
posts), `posts`, `post_every`, `partition_posts`, `laid_along` (any of
footing, base, top), `corbels`, `door_lintel`, `window_lintel`,
`window_sill`, `jambs`, `gable_post`, and `weathers=False` to keep the
weathering off it. Roles a recipe uses that the style's table lacks need a
default in the role table (greymantle's `RECIPE_ROLES`), or every file must
define them.

`style.weathered` reads the weathering table backwards: the look-around
lines count each weathered block as its base block. Derive it from the same
table the weatherer uses (greymantle's `_weathered`), never by hand.

A part function receives `(ctx, options, plan)`: `ctx.world` is the World,
`ctx.canvas()` the style's helper, `ctx.block(word)` resolves a role or block,
`ctx.error(msg, node)` reports a line. Option types: `int`, `span`, `items`,
`list`, `dir`, `dir3`, `word`, `words`, `text`, `flag`, `bool`, `block`,
`blocks`, `anchor`, or a tuple of allowed words. See
`scenes/greymantle/mason_parts.py`.
