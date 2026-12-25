# Proposal: Mason, a build language anyone can write

**Status:** prototype, for discussion. **Tracking:** issue #130.
**Reference:** [Mason language reference](../tools/mason.md).

## The question

Can a build be written by someone who does not program, in a plain text
file, and turn into exactly the same blocks every time?

Today the answer is no. Every greymantle building is a Python *form*
(`castlekit/forms/*.py`) and a JSON *building spec* that picks the form and
changes its measurements. The JSON is easy to edit, but it can only move what
the form already exposes: a new room, a second door or a different roof means
editing Python. The logging hut, for example, is 377 lines of form, 117 lines
of decoration, 74 lines of site code and about 830 lines of default
measurements in the style file.

This proposal answers yes, with a small language called **Mason** and a
working prototype that rebuilds the logging hut **block for block**
(2,323 blocks, 0 differences) from a 287-line text file.

## Why YAML, JSON or Markdown alone is not enough

A config format is a way to write down *data*. A build is not just data:

1. **Order matters.** A door is cut into a wall that already stands; a
   chimney stack passes through a roof that is already laid; a stair clears
   the floor above it. Data formats have no order (JSON objects are
   unordered, YAML maps too), so the order has to live in code somewhere.
2. **Geometry is relational.** "The ridge sits one row above the wall top
   plus half the depth" or "the door is in the middle of the front wall" are
   relations between things, not values. In JSON every number is a literal
   copied by hand, and they drift apart.
3. **Pictures beat lists.** The interior of a room is a layout. Writing 79
   furniture positions as `[x, z]` pairs is unreadable; drawing them is not.
4. **Some pieces are genuinely algorithms.** A storage cellar that splits
   wall runs into double-chest columns with spacers, labels each chest and
   routes hopper columns, or a chimney fire whose housing depends on the
   blocks around it, cannot reasonably be described as data.
5. **Mistakes must be caught.** A typo in a YAML key is silently ignored and
   the build quietly loses a feature. A non-programmer needs every mistake
   reported, with the line and a suggestion.

So the format has to be a (tiny) language, with a fixed order, names,
pictures and an escape hatch. The trick is to keep it reading like a
builder's notes.

## What makes it work

### 1. Three tiers, from intent down to single blocks

Most of a file is **intent**, one line per architectural idea:

```
room hut: x HUT_X0..HUT_X1, z HUT_Z0..HUT_Z1
  floor: timber_planks
  walls: height WALL_TOP
  roof: gable, ridge along x
  door: front, along FRONT_DOOR_ALONG, lintel feature, torches both sides
  door: left, double, along LOADING_DOOR_ALONG, lintel feature, torches both sides
  window: front, along FRONT_WINDOW_A and FRONT_WINDOW_B, y WINDOW_LOW..WINDOW_HIGH
  beams: at x BEAM_A and BEAM_B and BEAM_C, hanging lanterns
```

The roles a line would nearly always name come from the style when left
out: `walls: height WALL_TOP` is greymantle's wall role with a base course
and footing of its base role, and `beams:` uses the timber role.

When intent is not enough, drop to a **plan**: a picture of one level from
above, each character explained in a legend:

```
plan cart bay level 1:
  legend:
    s: spruce_slab, half bottom
    l: oak_log, axis z
  grid:
    ss
    ls
    ss
```

And for the odd block, a **single placement**:

```
place: item_frame, item saw, on hut.inside.left, along SAW_ALONG..SAW_ALONG + 1, up FRAME_UP
```

### 2. Roles, not blocks

A build says `wall`, `base`, `roof`, `timber`; the style says which block
each one is. The logging hut's warm look is eleven role lines; the market
stall's timber variant is four. A file may use raw block ids, but roles are
what make one file restyle.

### 3. Named places and anchors

Rooms and areas have names, and their parts have names:
`hut.inside.back + up 2`, `plot.usable.front`, `hut.roof`, `front door`.
Doors, windows and wall furniture are placed *along a wall*, counted one
way, the same inside and out: front and back walls from their left corner,
side walls from their front corner, the corner itself being 0
(`door: front, along 4`, `on hut.inside.left, along 6..7, up 2`), so moving
the wall moves them. Labels point at names too, including a plan's symbol:

```
views: hero = iso front-left, rear = iso back-right, ground plan = plan level 0, ...
label: Front door, at front door, side left, on hero and front
label: Iron door from the stair foot, at plan storage cellar: D, side left, on cellar plan
```

Directions are said as you see them standing outside, facing the front:
`front`, `back`, `left`, `right`; compass words are an alias. Every picture
draws a front arrow so it can be checked against the file.

### 4. Every number in `dimensions`, with its source

```
dimensions:
  HUT_X1: 10, proposal: hut 9 wide; the log yard is on its left
  RIDGE_Y: WALL_TOP + 1 + HUT_DEPTH / 2, derived
```

This is the repo's existing rule for scenes ("every dimension in a named
constant, with its source"), now enforced: a dimension without a source is
an error. Derived numbers are written as arithmetic, so they cannot drift.

### 5. Order: top to bottom, and a short list of look-around lines

Lines apply top to bottom and **a later line paints over an earlier one**.
That is the whole story for most lines. A named, listed set of
**look-around lines** also read what is already there and place only where
it fits, so for them the order decides *whether* they place:

| Look-around line | What it looks at |
|---|---|
| `frame:` | replaces only the room's plain wall blocks |
| `shutters:` | the room's wall block beside the glass, not the only block between two windows, free cells in front |
| `pots:` | an empty cell beside the door with a block under it |
| `path:` | a block under each step (the `over` block, if given), an empty cell above |
| `place:` / `fill:` with `only on` or `only empty` | cells holding that block, or empty cells |
| `weather:` | the style's weathering block among the blocks built so far |

For all of these, a weathered block counts as the block it was weathered
from (read from the style's weathering table, not hard-coded), so
`weather:` may go before or after the trim lines and gives the same blocks.
Parts are Python and may look too; each part's documentation says what it
reads.

`python -m blockrender.mason explain` shows, per line, what it placed, what
it painted over and how much of it survives, and marks each look-around line
with the cells it left alone and why. That is the non-programmer's
debugger: a line with nothing standing is wrong or redundant.

`explain` found three real things while building the prototype:

- the logging hut's `paving` fill does nothing at all (`paving` and the plot
  pad are both grass), in the Python form too;
- the style's weathering does nothing to the logging hut (its walls are
  birch planks, so there is no stone brick above ground to weather);
- the Python form draws a lean-to post at the yard's front end that the hand
  cart then covers completely; the Mason file leaves it out and still
  matches.

### 6. Determinism by construction, and what it depends on

There is no random state. Dictionary or set order never decides which block
wins (only line order does). The single source of variation is the style's
weathering, and it is a pure function of each block's position and the
file's `seed`. `python -m blockrender.mason hash` prints the sha256 of the
sorted block list.

"Deterministic from the config" means deterministic from four inputs, and
the proposal says so plainly: **the `.mason` file, the style (its roles,
default roles and weathering table), the style's parts code, and the
language version** (`mason: 1` at the top of every file; a file without it
is read as version 1 with a warning). Change any one and the blocks may
change. So each example's hash is pinned in a test, and the test also
compiles each example in fresh processes with different Python hash seeds
and requires the pinned hash; the logging hut uses every greymantle part,
so the parts are held to the same test. A change to the blocks is then a
visible, reviewed diff (the reference says how: diff the `blocks` output,
check it, update the pin and say why), never a silent one.

### 7. Strictness, and every error at once

Unknown statements, words, blocks, roles, places, dimensions, views, grid
characters and unused legend entries are all errors with a file, a line and
a did-you-mean. `check` lists every error it can find in one run, sorted by
line, with a count; a failing line is skipped and errors that only follow
from it (the lines under a room whose declaration failed, the users of a
failed dimension) are left out, so one typo gives one message. Two messages
from drafts of the examples:

```
market_stall.mason:101: label: "barrels and water" is not one of at, x, y, z, side, on, ground, floor; if it is part of the text, put text with commas in quotes: label: "Goods: hay bales, barrels and water", ...
logging_hut.mason:110: storage cellar: cell (4, 1) "#": the outer ring must be all wall
```

### 8. Parts: the controlled escape hatch

A style folder can offer named **parts** written in Python
(`scenes/greymantle/mason_parts.py`). A part declares the option words it
accepts, so a `part:` line is checked like any other. Greymantle offers five:
four thin wrappers over the existing castlekit parts, `cellar shell`,
`storage cellar` (which takes its whole layout as a plan grid), `cellar
stair` and `chimney fire`, and the tavern's `scissor stair`. Algorithms stay in Python and reviewed code;
the layout and the numbers move to the file.

## The identity result

`scenes/greymantle/logging_hut.mason` against the Python logging hut
(`logging_hut_site.build()`: the castlekit form with `buildings/logging_hut.json`,
the plot pad, the style weathering and the warm trim of `logging_hut_decor.py`),
compared as (x, y, z, block, properties) in the module frame:

```
$ python scenes/greymantle/check_mason_identity.py "logging hut"
== logging hut: logging_hut.mason
python form : 2323 blocks
mason file  : 2323 blocks, sha256 4695968d10c91cded48d547d48db89278be9c496d6d8bb3ef255f84fe11620ec
only python : 0
only mason  : 0
TOTAL DIFF: 0
```

How the 2,323 blocks divide (the line that last touched each block):

| Drawn by | Blocks |
|---|---|
| Parts (cellar shell 703, storage cellar 846, cellar stair 26, chimney fire 5) | 1,580 |
| Plain Mason (ground, walls, gable roof, doors, windows, beams, hearth, lean-to, plans, cart, frame, shutters, pots, path) | 743 |

The plain-Mason primitives are written independently of castlekit (they
share only the block resolver); they matched on the first compile. The part
blocks match by construction, because the parts call the same castlekit
code, but the *input* to the storage cellar, its basement section of the
style file (38 dense lines of nested JSON lists, 474 lines when
pretty-printed) (runs, pillars, strip boxes, copper chests, lanterns, ...),
is now one 16 x 16 picture:

```
grid:
  ################
  #+NNNNNNNN+#####
  #+~~v~~~~~.DF###
  #+~7.*.1n~V#=###
  #E~e}|{2p~V#=###
  ...
```

The renders (`out/logging_hut_mason_compare.png`, the Python and Mason
builds side by side, and `out/logging_hut_mason_diff.png`, the overlay) are on
the *Logging hut in Mason* page of the greymantle style.

### The second identity result: the tavern

`scenes/greymantle/tavern/tavern.mason` against the Python tavern
(`tavern_kit.build()`, moved down by its walking level, Y 93, into the module
frame): 1,358 blocks, `TOTAL DIFF: 0`
(`python scenes/greymantle/check_mason_identity.py tavern`). Almost all of it is
plain Mason: two rooms with walls, floors, doors and windows, a gable roof with
plastered gable ends, `place:` and `fill:` lines for the timber frame,
partitions and chimney, and seven plan grids for the furniture (cellar racks,
taproom and bar, guest rooms). Two things needed more:

- **`game y:`**, a new header line. Greymantle's weathering hashes each block's
  position, and the Python tavern stands at Y 93, so the same stone at y 0 in
  Mason weathered differently (110 of its stone bricks). `game y: GROUND` hands the
  weathering in-game positions and changes nothing else; the default, 0,
  leaves every other file's blocks as they were.
- **`scissor stair`**, a greymantle part: an up flight over a cellar flight in
  one strip, whose stringers and railing depend on where carving the headroom
  opened the floor. That is an algorithm, so it is a part, not notes.

The renders are on the *Tavern in Mason* page.

## Written from scratch: the market stall

`scenes/greymantle/market_stall.mason` is a new building written only in
Mason: a stone shop with a serving hatch over a counter, a hip roof, a timber
awning on two posts, a side door with flower pots and a dirt path, stores
inside drawn as a plan, goods on the forecourt, weathered walls, and a
`timber` variant. It is 112 lines including comments and labels, 495 blocks,
and needed no Python. On its page: four views and the variant.

## What did not work, or felt awkward

Honest notes from writing both files:

- **Coordinates still show up, less.** Plans, anchors, wall placement
  (`on hut.inside.left, along 6..7, up 2`) and named label targets removed
  most of them. What is left: free-standing blocks outside a room (the
  hearth stack, the lean-to post) and a few labels that point at a spot no
  name covers (`check` warns about a label at bare numbers).
- **Commas in labels** need quotes, because commas separate phrases: the
  first draft had to write "hay bales barrels and water"; now label text may
  be quoted (`label: "Goods: hay bales, barrels and water", ...`).
- **Plans rotate with the front.** With `front: +z` the grid is drawn from
  the door side, so it is turned 180 degrees from the repo's x/z data. That is
  correct (it is what you see standing at the door) but converting existing
  coordinates into a grid by hand is error-prone; the logging hut's grids were
  generated from the Python build and checked by the identity script.
- **Compass words and left/right disagreed on renders.** Mason's compass
  follows Minecraft (north -z means east is +x), while left/right follow the
  repo's drawing frame, which is a mirror of the world, so a picture can
  show "east" on the viewer's left. Now front/back/left/right are the house
  words, compass words are only an alias, and every picture draws a front
  arrow (and the compass rose when there is a compass line) to check it by.
- **Order is power and a trap.** In the first market stall draft,
  weathering ran before `shutters:`, a cracked brick beside a window no longer
  counted as plain wall, and that shutter quietly disappeared (the variant
  with plank walls kept it, which is how a test found it). Now the
  look-around lines count a weathered brick as plain wall, so that file
  gives the same blocks with `weather:` before or after `shutters:` (a test
  holds it), and the remaining look-around lines are listed by name.
- **Legends run out of letters** in a busy plan (the cellar uses digits for
  copper chests and lowercase letters for golems). The cellar's bays are now
  named in words (`bay back run`, `bay spine left`) and each bay's symbols
  sit under one legend heading, which reads much better; multi-character
  cells are on the roadmap.
- **Parts are the cellar's real complexity.** The storage cellar plan is
  readable, but its rules (what a run, a spine or a strip is) live in Python
  and are explained only in the reference. A non-programmer can rearrange a
  cellar; inventing a new kind of cellar still needs a programmer.
- **Roofs are basic.** Gable, hip, lean-to and flat cover these buildings;
  steep gables, crow steps, spires and octagons (all castlekit parts) are not
  primitives yet.
- **No multi-storey vocabulary.** A second floor is `floor: ..., top 6` and
  walls are one height; storeys, stairs between them and wall courses per
  storey are future work.

## Limitations of the prototype

- One plot, one building per file; no wards or placements in a world.
- No exports from the Mason CLI yet (the World it builds goes to the normal
  exporters from Python).
- The generic primitives are the ones the two examples needed. Other forms
  will need more (towers, arches, crenellation, battered plinths).
- A legend entry cannot call a part yet (`part ...` in a legend is reported
  as unsupported).
- Grid cells are one character. A busy plan still needs digits and
  lowercase letters for its symbols; legend headings and worded bays make
  the legend readable, but not the grid itself.
- Error recovery: every syntax error and every meaning error in the body is
  reported at once, but a header line other than `dimensions:` and `views:`
  (style, plot, roles, ...) stops at its first error, because every line
  below needs it.
- A part may look at what is already built (greymantle's `chimney fire`
  picks its housing by the block under its top row); unlike the core
  look-around lines, a part does not see weathered blocks as their base
  block unless its own code does.

## Changes after review

A first review read the proposal, the reference and both examples for ease
of use and readability by a non-programmer. Its points, and what changed:

- **One direction vocabulary.** `front`, `back`, `left`, `right` (as seen
  outside, facing the front) are the house words in both examples; compass
  words are an alias. Every picture draws a front arrow, and the reference's
  directions section leads with one diagram.
- **Names instead of numbers.** Labels point at names (`at front door`,
  `at shop.roof`, `at plan shop: s`), wall furniture is placed along a
  room's wall (`on hut.inside.left, along 6..7, up 2`), `ground` and `floor`
  replace `y -1`, views may be named (`hero = iso front-left yaw 30`), and
  `check` warns about a label left on bare numbers.
- **Keywords first, quotes for label text.** `room hut: ...` and
  `area log yard: ...`, so a user's name never sits where a keyword goes;
  label text in double quotes keeps its commas.
- **Less boilerplate.** The style supplies default roles
  (`walls: height WALL_TOP`), `.` means leave in every legend, `/` divides,
  `title:` and `plot: 16 by 16` read as English, and `#` starts a comment
  anywhere except a legend key and grid rows.
- **An honest order rule.** "One precedence rule" was not quite true: the
  look-around lines read what is there. They are now listed by name with
  what each looks at, they count weathered blocks as their base block (so
  `weather:` can go anywhere relative to them), and `explain` marks them
  with what they skipped and why.
- **Every meaning error at once.** `check` reports every error it can,
  sorted by line, with a count, and leaves out the ones that only follow
  from another.
- **Determinism, stated plainly.** The blocks depend on the file, the
  style, its parts code and the language version (`mason: 1`); each
  example's hash is pinned and checked in fresh processes, so any change to
  the output is a reviewed diff.
- **A readable cellar legend.** Bays are named in words relative to the
  front (`bay back run`, `bay left run`), and each bay's chest run, copper
  chest and golem sit together under a legend heading.

A second review round (R1-R4) followed:

- **One wall-counting rule.** `along` used to count from the wall's left end
  as seen facing it, which flipped between inside and outside. It now counts
  in the house frame, the same inside and out: front and back walls from
  their left end, side walls from their front end, with the corner block as
  `along 0` (so `along 1` is the first block past the corner, and `along N`
  is the same wall block from either side). `door:` and `window:` take
  `along` too (`at` stays, for plot coordinates); both examples now place
  their doors and windows with it.
- **No empty heads.** A line ending in a colon owns indented lines, so
  `frame:` and `shutters:` alone are now errors that suggest `frame:
  default` / `shutters: default`.
- **Notes, not arithmetic, in the first build lines.** `place:`, `fill:` and
  `clear:` take `in <room>.<side>` (the wall itself) beside `on`, an area may
  be declared that way (`area hatch: in shop.front, along 1..6, up 1..3`),
  and `at` takes several places (`at awning.front-left and
  awning.front-right`). The market stall's hatch, counter, pots, awning posts
  and hatch label and the hut's lean-to post use them; the blocks are
  unchanged (same pinned hashes, identity check 0).
- **Multi-cell label points, stated.** A label at a plan symbol drawn on
  several cells points at the exact middle of the box round them (tested).

Multi-character grid cells (review point B3, in part) are on the roadmap.
The review's two questions for the owner are answered here by the
reviewer's recommendations, and stay the owner's call: relative directions
as the house vocabulary, and files that depend on the style's role table
with a hash pinned per example, rather than holding every role inline.

## Simpler walls, storeys and cutaways

Writing the tavern showed the walls were the hard part. Wall recipes (an
algorithm that textures each wall cell by its role), stacked jettied storeys,
`partition:` lines, room cutaways and a loud weathering warning are written
up, with before and after excerpts from the hut and the tavern, in
[Simpler Mason walls, storeys and cutaways](mason-simplify.md).

## Open questions

1. **File per building, or one file per style with many buildings?** Mason
   could replace `buildings/*.json` one for one, or grow to hold a style's
   role table too.
2. **Should building specs become Mason?** Mason can already express what
   a JSON spec does (`roles:`, `dimensions:`, `variant`). Converting the
   forms one by one, each with an identity check like the logging hut's,
   keeps every existing build unchanged.
3. **How much belongs in parts?** The line between a primitive and a part
   decides how much a non-programmer can change. A rule of thumb: if two
   buildings would write it the same way, make it a primitive.
4. **Relative or absolute positions inside rooms?** Partly answered: wall
   furniture is room-relative (`on hut.inside.left, along N, up N`) and
   labels point at names and plan symbols. Free-standing placements inside
   a room (a block at a spot in the middle of the floor) are still plot
   coordinates or plan cells; a room-relative `at hut.inside, from left 2,
   from back 3` is the open part.

## Roadmap

| Phase | What | Done when |
|---|---|---|
| 0 (this PR) | The language core, greymantle roles, weathering and four parts, the logging hut at TOTAL DIFF 0, the market stall, renders on the site, reference and this proposal | merged |
| 1. Editing | Multi-character grid cells (or per-plan symbol sets) for busy plans, so a grid can say `Nc` or `gl` instead of running out of letters; an editor grammar (syntax colours, folding), `check` on save, a live preview that re-renders the changed view, `explain` linked from each line | a non-programmer edits a building without the CLI |
| 2. Convert forms | Port the simpler forms (stable, kitchen, farmhouse cottage, open plot) each with its own identity check; add primitives as they are needed (towers, arches, crenellation, steep gables) | most standalone greymantle buildings are `.mason` files with TOTAL DIFF 0 |
| 3. Wards and layouts | A ward file in Mason: plots, which building on which plot, turns and mirrors, the curtain and lanes; exports (litematic, nbt, viewer) straight from the CLI | ward 1 compiles from Mason with the same files as `check_identity.py --building ward` |
| 4. Other styles | `mason_parts.py` for the dwarven and palespire styles; shared primitives move into the core as more styles use them | a second style builds a module from Mason |
