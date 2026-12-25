# Mason: the build language

Mason describes a simple structure in a few plain lines, without Python.
It is being grown one feature at a time: each step adds one thing, then
the language is reread and simplified before the next step. The steps are
in `scenes/examples/mason/`, and the [Language log](#language-log) below
says what each step added and what each refinement changed.

## A Mason file

```
site: 1x1 chunks
box: 7 wide, 5 deep, 4 tall
walls: stone bricks
roof: gable, oak
```

- One fact per line: a word, a colon, then what it says.
- Inside a line, commas separate the parts, in any order
  (`4 tall, 7 wide, 5 deep` is the same box).
- `#` starts a note that Mason ignores, to the end of the line.
- Capitals don't matter.
- Blocks are written the way the game names them, in plain words:
  `stone bricks`, `oak planks`. A plural works too (`oak logs` is oak log).
- A mistake stops Mason with the file name and line number, for example
  `house.mason:3: unknown word 'colour'. Words Mason knows: site, box, ...`.

## Words

| Word | Example | Means |
|---|---|---|
| `site` | `site: 1x1 chunks` | The plot, in chunks across by chunks back. A chunk is 16 x 16 blocks, so `2x1 chunks` is 32 wide and 16 deep. It is covered in grass. |
| `box` | `box: 7 wide, 5 deep, 4 tall` | The building's size in blocks. `tall` is the height of the walls. |
| `walls` | `walls: stone bricks` | The block the walls are made of. |
| `corners` | `corners: oak logs` | Optional. A post of another block at each of the box's four corners, the full height of the walls. The walls' block if left out. |
| `floor` | `floor: oak planks` | Optional. The floor's block; the walls' block if left out. |
| `at` | `at: 2 from left, 3 from front` | Optional. Where the box's front-left corner sits on the site. Left out (or `at: middle`), the box is in the middle of the site. |
| `raised` | `raised: 1, cobblestone` | Optional. Lifts the box onto a solid plinth this many blocks above the ground, with a step up at the front. The block is the plinth's; left out, it is cobblestone. |
| `sunk` | `sunk: 1` | Optional. Sets the box this many blocks into the ground: the floor is that far below the grass. A box is raised or sunk, not both. |
| `roof` | `roof: gable, oak` | Optional. A roof on the box: a style and a block. The only style so far is `gable`. The block is made into stairs for you (`oak`, `oak planks` and `oak stairs` all mean oak stairs); left out, it is oak. |

`site`, `box` and `walls` are needed; the rest are optional.

### How the box is built

The floor is level with the ground, and the walls stand on it. The box is
hollow, with no door yet.

### How a raised box is built

The plinth fills the box's footprint from the ground up, and the floor is
its top layer (the floor's block inside the walls, the plinth's block
under them). `4 tall` still means 4 blocks of wall above the floor, so
the whole box and its roof move up. A stair of the plinth's block (or the
block itself, when it has no stairs) climbs to the floor in the middle of
the front, one per block of height.

### How a sunk box is built

The site gets dirt under its grass, down to the box's floor. The floor is
that many blocks below the grass, the walls start on it (so the lowest
wall blocks stand where the grass was), and the inside is dug out. `4
tall` still counts from the floor, so less of the wall shows above the
ground. There is no way down into it yet.

### How a gable roof is built

The ridge runs along the box's longer side (along the width when the box
is square). The roof overhangs the walls by one block all round and climbs
one block for each block inward. When the span is odd, a slab of the same
block caps the ridge. The triangles at each end are the walls' block.

## Seeing a file

```
python -m blockrender scenes/examples/mason/mason_steps.py
```

renders every step to `out/mason_<step>_iso.png`, `_front.png` and
`_top.png`. From Python, `blockrender.mason.compile_file(path)` returns
the parts and a `World` of blocks.

## Language log

### Step 1: a site and a box

Added `site:` and `box:`, written as

```
site: 1x1 chunks
box: 7 x 5, walls 4 high, stone bricks
```

The box is centred on the site, with a floor and hollow walls.

### Step 2: a gable roof

Added `roof: gable, oak stairs`.

### Refinement after step 2

Reread both files as a reader on a phone would. Changes:

| Before | After | Why |
|---|---|---|
| `box: 7 x 5, walls 4 high, stone bricks` | `box: 7 wide, 5 deep, 4 tall` and `walls: stone bricks` | `7 x 5` didn't say which number was the width. One line held three things in a fixed order; now each line says one thing and the size words can come in any order. |
| `walls 4 high` | `4 tall` | Matches `wide` and `deep`, and is shorter. |
| `roof: gable, oak stairs` | `roof: gable, oak` | A roof is always stairs, so the word added nothing. `oak stairs` and `oak planks` still work. The block may be left out (oak). |
| floor always the walls' block | optional `floor:` | Lets a floor differ without touching the walls. |
| box always centred | optional `at: 2 from left, 3 from front` | Places the box; still centred when left out. |
| `1x1 chunks` only | `1x1`, `1 x 1`, `chunk` or `chunks` | Fewer ways to get an error for nothing. |

### Step 3: corner posts

Added `corners: oak logs`: a post at each corner, the full height of the
walls, in another block. The proposal was `walls: stone bricks, corners oak
logs`; a line of its own keeps the rule from the last refinement (one
thing per line) and reads the same. Block names may now be plural.

### Step 4: raised on a plinth

Added `raised: 1, cobblestone`, like the farmhouse: the floor sits on a
plinth one block above the grass, with a step up in the middle of the
front. The step leads to a blank wall until the door step. A front cut
view is drawn for a raised box.

### Step 5: sunk into the ground

Added `sunk: 1`: the floor is one block below the grass, the lowest row of
wall is below grade, and the site gets a layer of dirt under its grass. A
front cut view shows the part below the ground.

Next steps: a refinement pass over all five files. Then a door and
windows, a chimney, second levels and patios, one at a time.
