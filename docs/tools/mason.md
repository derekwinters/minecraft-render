# Mason: the build language

Mason describes a simple structure in a few plain lines, without Python.
It is being grown one feature at a time: each step adds one thing, then
the language is reread and simplified before the next step. The steps are
in `scenes/examples/mason/`, and the
[Language log](#language-log) below says what each step added.

## A Mason file

```
site: 1x1 chunks
box: 7 x 5, walls 4 high, stone bricks
roof: gable, oak stairs
```

- One fact per line: a word, a colon, then what it says.
- `#` starts a note that Mason ignores, to the end of the line.
- Blocks are written the way the game names them, in plain words:
  `stone bricks`, `oak planks`.
- A mistake stops Mason with the file name and line number, for example
  `house.mason:3: unknown word 'colour'`.

## Words

| Word | Example | Means |
|---|---|---|
| `site` | `site: 1x1 chunks` | The plot: chunks across x chunks back. A chunk is 16 x 16 blocks, so `2x1 chunks` is 32 wide and 16 deep. It is covered in grass. |
| `box` | `box: 7 x 5, walls 4 high, stone bricks` | A box, wide x deep, with hollow walls of that height and a floor of the same block, centred on the site. |

| `roof` | `roof: gable, oak stairs` | A roof on the box. The only style so far is `gable`, made of a stairs block. |

The floor is level with the ground; the walls stand on it.

A gable roof's ridge runs along the box's longer side (along the width when
the box is square). It overhangs the walls by one block all round, climbs
one block for each block inward, and has a slab of the same wood along the
ridge when the span is odd. The triangles at each end are the wall block.

## Seeing a file

```
python -m blockrender scenes/examples/mason/mason_steps.py
```

renders every step to `out/mason_<step>_iso.png`, `_front.png` and
`_top.png`. From Python, `blockrender.mason.compile_file(path)` returns
the parts and a `World` of blocks.

## Language log

### Step 1: a site and a box

Added `site:` and `box:`. The box is centred on the site, with a floor and
hollow walls.

### Step 2: a gable roof

Added `roof: gable, <stairs block>`.

Next steps: a second box style, then a box raised one
level (like the farmhouse), then a box sunk one block into the ground.
