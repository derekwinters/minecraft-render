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

Two complete examples are in the repo:

- `scenes/greymantle/market_stall.mason`: a small shop written from scratch.
- `scenes/greymantle/logging_hut.mason`: the logging hut, block for block the
  same as its Python form.

## Reading a Mason file

A Mason file is a list of lines. Each line is a **head**, a colon, and a
**value**:

```
roof: gable, ridge along x
```

A line that ends with a colon owns the lines indented below it:

```
hut: room, x 2..10, z 2..10
  walls: wall, height 5
  roof: gable
```

- **Comments** start with `# ` (a hash and a space) and run to the end of the
  line. A hash with no space after it is not a comment, so `#: wall` in a
  legend is a real line.
- **Indent** with spaces, never tabs. Lines at the same depth must line up.
- A value is a list of **phrases** separated by commas. The first phrase
  usually says *what* (a block, a role, a kind of roof, a wall). Every other
  phrase is a word and its value: `height 5`, `ridge along x`, `facing north`.
  Some words take no value: `double`, `spacers`.
- Only letters, digits, spaces and `. , : ; + - * / = ' ? !` are allowed on a
  line. Grid rows may use any character.

### Numbers

| Write | Means |
|---|---|
| `5`, `-1` | a whole number |
| `HUT_X0 + 8` | arithmetic with `+ - * //` on dimensions (`//` divides and rounds down; `*` and `//` go first; there are no brackets) |
| `2..10` | every number from 2 to 10, both ends included |
| `4 and 6 and 8` | a list; `2..4 and 9` mixes ranges and numbers |

Lists multiply: `x 3 and 5, z 12` is two blocks; `x 2..4, y 0..1, z 3` is six.

### Coordinates

Mason uses the repo's coordinates: **x** runs left to right across the
front, **y** is up, **z** runs into the build. A block at `x 3, y 0, z 4`
fills the cube from (3, 0, 4) to (4, 1, 5). `y 0` is the walking level; the
ground and floors sit at `y -1`.

### Mistakes

Every mistake is reported with its file and line, and a guess when one is
close:

```
scenes/greymantle/market_stall.mason:31: unknown word "overhung" in "overhung 1"
  (did you mean "overhang"?); this line takes: ridge along, overhang, top, ...
```

Unknown words, blocks, roles, places, dimensions, view names and grid
characters are all errors. Nothing is silently ignored.

## The one rule: top to bottom

Lines run from the top of the file to the bottom. The lines inside a room run
in their own order, at the room's place in the file. **A later line paints
over an earlier one.** Nothing else decides which block wins.

`explain` shows this: for each line, how many blocks it placed, how many of
those painted over something, how many it cleared, and how many are still
standing at the end. A line with nothing standing is a line you can delete
or must move.

## Header

These lines describe the whole file. Put them at the top.

| Line | Example | Meaning |
|---|---|---|
| `build:` | `build: Market stall` | The title on every picture. |
| `name:` | `name: logging_hut_mason` | The output name: pictures are `out/<name>_<view>.png`. Default: the file name. |
| `style:` | `style: greymantle` | The style folder `scenes/<style>/` that gives roles, weathering and parts. `style: plain` uses only this file's `roles:`. |
| `colourway:` | `colourway: light` | The style's accent colourway (greymantle: `light`, `dark`). |
| `plot:` | `plot: 16 x 16, border 2` | The plot: x 0..15, z 0..15. `border` is the lane width round the usable area. Defines the place `plot`. |
| `front:` | `front: +z` | Which side is the front. Default `-z` (the repo's convention). |
| `compass:` | `compass: north -z` | Which way north points. Then `north`, `east`, `south`, `west` can be used. |
| `seed:` | `seed: market-stall` | The weathering's hash. Default: the style's own (greymantle: `kit`). |
| `dimensions:` | see below | Every number with a name and a source. |
| `roles:` | see below | This build's own blocks for roles. |
| `views:` | `views: iso front-left, plan level 0` | The pictures `render` makes. |
| `variant NAME:` | see below | A named material alternative. |

### Directions

| Word | Meaning |
|---|---|
| `front`, `back` | the front side and the side opposite it |
| `left`, `right` | as seen by someone standing at the front, looking in |
| `north`, `east`, `south`, `west` | after a `compass:` line, as in Minecraft (north `-z` means east is `+x`) |
| `up`, `down` | y |
| `+x`, `-x`, `+z`, `-z` | the raw axes |

With the default front (`-z`), left is `-x` and right is `+x`. With
`front: +z`, left is `+x` and right is `-x`. Renders draw the repo's frame,
which is a mirror image of the Minecraft world, so on a picture the compass
words and left/right can look swapped; the blocks are right.

### `dimensions:`

```
dimensions:
  SHOP_X0: 4, proposal
  WALL_TOP: 5, user: stated in chat, Dec 2026
  RIDGE_Y: WALL_TOP + 1 + HUT_DEPTH // 2, derived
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
| `<name>: room` | `hut: room, x 2..10, z 2..10` |
| `<name>: area` | `log yard: area, x 11..13, z 2..13` |

A **room** can have walls, a floor, a roof, doors and windows (its lines are
indented below it). An **area** is a footprint for roofs, plans and
anchors. Both take `x` and `z` ranges, an optional `y` range (default 0), or
`at` another place. Names may have spaces. `plot` is made by the `plot:`
line.

`on <name>:` comes back to a place later in the file:

```
on hut:
  shutters: shutter
```

### Anchors

An anchor names part of a place. Join the parts with dots and add offsets
with ` + ` (spaces round the plus):

| Anchor | Means |
|---|---|
| `hut` | the whole box (a room's y runs from 0 to its wall top) |
| `hut.inside` | the box 1 in from each wall |
| `hut.front`, `.back`, `.left`, `.right`, `.east`, ... | the 1-thick slab on that side |
| `hut.front-left` | a corner column |
| `hut.top`, `hut.bottom`, `hut.floor` | the top row, the bottom row, the walking row |
| `hut.centre` | the middle column, on the floor row (rounding down) |
| `plot.usable` | the plot inside its border |
| `hut.inside.back + up 2` | moved 2 up |

Anywhere `at` is allowed, `x`, `y` and `z` can narrow it:
`place: lantern, at hut.inside.back, x 4, y 3`.

## Statements

### `ground:`

```
ground: pad, border lane
```

The plot's ground row (y -1): `pad` everywhere, `lane` in the border. `y N`
moves it.

### `place:` and `fill:`

```
place: lantern, x 3, y 4, z 6, hanging
place: item_frame, wall east, item saw, x 9, y 2, z 3 and 4
fill: worn_ground, at log yard, y -1
place: timber_planks, x 2..9, z 1, only on grass_block
```

The same statement under two names. The first phrase is a block or role (or
`air` to clear, `leave` to do nothing, `lantern post` for a fence post with a
lantern on top). Then where (`at`, `x`, `y`, `z`; `y` defaults to 0) and any
**block properties**:

| Property | Values |
|---|---|
| `facing`, `wall` | a direction (`facing north`, `wall east`, `facing up`) |
| `axis` | `x`, `y`, `z` |
| `half` | `bottom`, `top`, `lower`, `upper` |
| `hinge` | `left`, `right` |
| `open`, `lit`, `hanging`, `powered`, `waterlogged` | on its own means yes; or `yes` / `no` |
| `level`, `count` | a number |
| `item`, `fill`, `shape`, `type` | a word (`item axe`, `fill water`) |
| `plant` | a block or role (`plant red_tulip`) |

Extra words: `height N` (a column N blocks tall from each cell), `only on
<block>` (only replace that block), `only empty` (only fill empty cells).

### `clear:`

```
clear: x 5..10, y 1..3, z 6
```

Removes every block in the box.

### Room lines

These go indented under a room (or `on <room>:`).

| Line | Example | What it does |
|---|---|---|
| `floor:` | `floor: timber_planks` | The floor inside the walls, one row under the walking level. `top N` raises it (floor top at y N). |
| `walls:` | `walls: wall, height 5, base course base, footing base` | The four walls from y 0 to `height`. `base course`: the bottom row in another block. `footing`: a row under the walls at y -1. |
| `roof:` | `roof: gable, ridge along x` | See *Roofs*. |
| `door:` | `door: front, at 6, lintel feature, torches both sides` | A door in a wall: `at N` (x on the front and back walls, z on the side walls; a double door's first cell) or `centre`; `double` for a pair; `hinge left/right`; `lintel` a block over it; `torches both sides` outside at the lintel's height; `material` the door block (default role `door`); `y` the floor (default 0). |
| `window:` | `window: front, at 4 and 8, y 2..3` | Glass (role `glass`, or `glass <block>`) in a wall, set along the wall. |
| `beams:` | `beams: timber, at x 4 and 6 and 8, hanging lanterns` | Tie beams across the room at the wall top (`y N` to move), each with a lantern hanging under the middle. |
| `frame:` | `frame: posts frame_post, plate frame_plate` | A timber frame: posts up the corners and a plate round the wall top. Only replaces plain wall blocks, so doors and windows stay. |
| `shutters:` | `shutters: shutter` | An open trapdoor flat on the wall each side of every window, where the wall beside the glass is plain wall, it is not the only block between two windows, and nothing is in front. |
| `pots:` | `pots: red_tulip, beside front door` | A flower pot each side of a door, outside, where the cell is empty and has ground under it. |
| `path:` | `path: front_path, from front door, to plot.usable.front, over paving` | A 1-wide path from a door straight out to the far side of a place, on the ground row, only over `over` blocks with nothing standing on them. |

Name a door by its wall: `front door`, `east door`. The room must have
exactly one door on that wall.

### Roofs

| Roof | Example | Shape |
|---|---|---|
| `gable` | `roof: gable, ridge along x` | Two slopes of stairs up to a ridge, starting just above the wall top. An odd width has a ridge row of `cap` blocks; an even width meets in two stairs. The gable ends are filled with the walls' block (`gable ends <block>`, or `gable ends none`). |
| `hip` | `roof: hip, overhang 1` | Rings of stairs stepping in on all four sides, capped on top. |
| `lean-to` | `roof: lean-to, falls east, top 5` | One slope over a place, high at `top` and one lower per row toward `falls`. |
| `flat` | `roof: flat` | One row of `cap` over the place. |

Every roof takes `stairs <block>` (default role `roof_stairs`), `cap
<block>` (default role `roof`), `top N` (the row it sits on; default the
wall top) and `overhang N`.

### Plans

A plan draws one level from above as a picture of characters:

```
plan shop level 0:
  legend:
    #: leave                 # the walls, already built
    .: leave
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
- A legend entry is anything `place:` takes: a block or role with
  properties, `height N`, `leave`, `air` or `lantern post`.
- Several plans of the same place at different levels build something layer
  by layer (see the hand cart in `logging_hut.mason`).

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

The `storage cellar` plan's legend words:

| Legend | Options | Meaning |
|---|---|---|
| `wall` | | The outer ring (every edge cell) and solid walls inside |
| `floor` | | Open floor |
| `stair` | | The cellar stair's cells (drawn by its own line) |
| `stair foot` | `button <direction>`, `lantern above` | The cell you step off the stair onto |
| `iron door` | | The one door, in a wall, beside the stair foot |
| `chest run` | `bay X`, `facing <direction>`, `woods oak spruce ...` | A straight run of double-chest columns against a wall; one wood per column (`spare` for an unlabelled one) |
| `pillar` | | A solid pillar |
| `strip` | | The sunken strip in front of the runs |
| `step` | `climbing <direction>` | A step stair out of the strip |
| `spine wall` | `high N` | The inner chest wall |
| `spine chests` | `bay X`, `facing <direction>` | The chests along one face of the spine |
| `copper chest` | `bay X`, `facing <direction>` | A bay's copper chest (a hopper column and deposit barrel come up to the floor above) |
| `copper golem` | `bay X` | That bay's copper golem |
| `lantern` | | Floor with a lantern hung at the cornice |
| `tool chest` | `facing <direction>`, `frames axe saw` | A single chest with item frames above |

### `weather:`

```
weather: from y -1
weather: all
```

Applies the style's weathering (greymantle: some stone bricks become cracked
or mossy) at this point in the file, to every block from `y` up (or all). It
is the only variation in Mason and it is not random: each block's pick is a
hash of its position and the `seed:`, so it is the same on every run.
Because it runs where it is written, put it after anything that looks at
"plain wall" (such as `shutters:`), or before, on purpose.

### `label:`

```
label: Front door, at hut.front.centre + up 1, side left, on iso front-left and front
```

A label on the pictures: the text (no commas), where it points (`at` or
`x`/`y`/`z`; it points at the middle of that box), `side left/right` (which
column; plans and cutaways place it by position), and `on` the views it
belongs to (default: every view). A view named in `on` that is not on the
`views:` line is an error.

## Views

`views:` lists the pictures, separated by commas:

| View | Picture | File |
|---|---|---|
| `iso front-left` | isometric from the front, on the viewer's left (also `front-right`, `back-left`, `back-right`; add `yaw 30` to turn toward the front face, `pitch 50` to look down more) | `<name>_iso_front_left.png` |
| `plan level 0` | top view cut just above that level, front at the bottom, like a plan grid | `<name>_plan_0.png`, `<name>_plan_m6.png` for level -6 |
| `cutaway level 0` | iso front-left looking down steeply, everything above level + 2 off | `<name>_cutaway_0.png` |
| `front`, `back`, `left`, `right` (or compass words) | an elevation from that side | `<name>_front.png` |
| `section x 5` | an elevation from the low side with x below 5 cut away (also `section z N`) | `<name>_section_x5.png` |

Every picture's footer names the file, the block count and the start of the
block fingerprint.

## Determinism

`hash` prints the sha256 of the sorted block list (`blocks` prints the list
itself: `x y z block key=value;...`, one block per line, sorted by
position). The same file gives the same hash on every run, in every process,
on every machine: there is no random state anywhere, dictionary and set
order never decides which block wins, and weathering is a hash of position
and seed. `tests/test_mason.py` compiles each example in fresh processes
with different hash seeds and checks the hashes agree.

## For style authors: `mason_parts.py`

A style folder makes itself available to Mason with a `mason_parts.py`
that defines `setup(style)`:

```python
from blockrender.mason.parts import Part

def setup(style):
    style.role_table = lambda colourway, overrides: {...}   # role -> block
    style.weatherer = lambda world, seed: ...               # pure: position + seed only
    style.default_seed = 'kit'
    style.canvas = lambda world, resolve: ...               # the style's drawing helper for parts
    style.add(Part('chimney fire', fn, keys={'x': 'int', 'z': 'int', 'top': 'int'},
                   required=('x', 'z', 'top'), doc='...'))
```

A part function receives `(ctx, options, plan)`: `ctx.world` is the World,
`ctx.canvas()` the style's helper, `ctx.block(word)` resolves a role or block,
`ctx.error(msg, node)` reports a line. Option types: `int`, `span`, `items`,
`list`, `dir`, `dir3`, `word`, `words`, `text`, `flag`, `bool`, `block`,
`blocks`, `anchor`, or a tuple of allowed words. See
`scenes/greymantle/mason_parts.py`.
