# blockrender library

`blockrender/` draws a `World` of blocks as a PNG: textured isometric and
axonometric views, orthographic elevations with block rulers, and cutaways.
It needs only Python 3, Pillow and numpy. They are imported on first use
(`blockrender/lazy.py`), so building a `World`, compiling Mason and making
the 3D viewer's data need neither; drawing a picture needs both.

```
blockrender/   world.py     World and footprint helpers
               render.py    views, render(), labels, Style
               palette.py   block definitions (one block(...) line each)
               textures.py  procedural 16 x 16 texture generators
               shapes.py    block shapes (SHAPES)
               __main__.py  scene runner: python -m blockrender <scene.py>
               export.py  states.py  nbt.py  viewer.html   (see Exports)
               bedrock.py  bedrock_blocks.json   (Bedrock blocks, see Exports)
               style.py (style.toml loader)
               lazy.py (imports put off until first use)
blockrender/tools/          render CLI
```

## Coordinate system

```
        y (up)
        |
        |    z (into the build)
        |   /
        |  /
        | /
        +----------- x (across the front)
   z = 0 is the front face plane; z < 0 is outside, in front of the build
```

- A block at `(x, y, z)` fills the unit cube from `(x, y, z)` to
  `(x+1, y+1, z+1)`.
- All ranges (`fill`, `hollow`, `clear`, clip ranges) are **inclusive**.
- A floor whose walking surface is at y = N has its blocks at y = N-1.
- The frame is Minecraft's: right-handed, and the default export puts x on
  world X (east), y on Y and z on Z (south). Every render is **world-true**:
  it shows the build as the game and the 3D viewer show its export, never
  the mirror image. Seen from the front (looking along +z, south), +x (east)
  runs to the **left**; on a plan (`ortho('top')`, front at the bottom) +x
  runs right to left too.
- Left and right in names (`iso('front-left')`, `ortho('left')`, Mason
  words such as `5 from left`) mean -x and +x: the build's left and right as
  seen from inside it, looking out through its front. So `iso('front-left')`
  stands at -x, -z, the front's right-hand corner as seen from outside, and
  `ortho('left')` looks from -x.

These rules are fixed; every scene relies on them.

## World

`World` (`blockrender/world.py`) holds the blocks.

| Method | Does |
|---|---|
| `put(x, y, z, block, **props)` / `get` / `remove` | one block |
| `fill(x0, y0, z0, x1, y1, z1, block, **props)` | a solid box (inclusive) |
| `hollow(...)` | a box shell |
| `clear(...)` | empties a box |
| `replace(old, new, fraction, seed=0)` | swaps a random, seeded share of one block for another |
| `door(x, y, z, block, facing=, hinge=)` | places both halves of a door |
| `put_cells(cells, y, block, **props)` | places one block at height `y` on each `(x, z)` cell of a footprint |
| `mirror_x(plane)` | copies x < plane onto the other side, flipping facing and hinge |
| `clipped(x=, y=, z=)` | a copy with only the blocks in the given ranges |
| `bounds()` | the occupied box |
| `put_block(x, y, z, blk)` | a copy of a `Block`, its site mark kept (moving blocks between frames) |

Blocks put inside `with site_ground():` (`blockrender.world`) are the
site's ground, not the build's: the plot's grass, its lanes, the earth
under them. A module's material list leaves them out; the 3D viewer draws
them and the files keep them ([Exports](exports.md#the-sites-ground)).

Footprint helpers: `rect`, `chamfered`, `ring`, `disc` (a round footprint `d` blocks across: `ring(disc(12, 8, 8))` is a 12-wide round wall), `span`.

Block properties are keyword arguments to `put` and `fill`:

- `facing` (`'+x' '-x' '+z' '-z'`). Stairs `facing` is the side of the tall
  back half, as in Minecraft; stairs form inner and outer corners from their
  neighbours like in the game. A door's `facing` is the side of its cell the
  thin panel sits against.
- `half` (`bottom` or `top`, slabs and stairs), `open`, `hinge` (doors),
  `lit`, `wall` (the side a candle or torch is mounted on), `hanging`
  (lanterns), `corner` (force a stair corner shape) and `shape` (override the
  palette shape).

## Views and `render`

```python
from blockrender import World, render, iso, ortho, L, Style
```

- `iso(view, yaw=45, pitch=35.26, tones=None)`: `view` is `front-left`,
  `front-right`, `back-left` or `back-right`. A `yaw` below 45 turns toward
  the front or back face, which helps when looking into recesses. A lower
  `pitch` gives a flatter view; a negative one looks up. `tones=LOW_SUN`
  (`from blockrender.render import LOW_SUN`) gives raking light so insets
  read.
- `ortho('front' | 'back' | 'left' | 'right' | 'top')`: one block is one
  square. `top` is the plan with the front (z = 0) at the bottom.
- `mirrored(camera)`: the camera drawing the mirror image. Use it for a
  World built in a frame the export places mirrored (a design placed with
  `Placement(mirror_x=True)`, or a site plan laid out with
  `x = X_max - X`), so its pictures still show the world as built. Mason
  does this itself for a file whose `[placement]` has `mirror_x`.

`render(world, camera, path, ...)` writes the PNG at `path`:

| Argument | Does |
|---|---|
| `labels=[L(...), ...]` | labels with leader lines (below) |
| `title=`, `note=` | heading and a note under the picture; both wrap to the content's width (below) |
| `ruler=True`, `grid=True` | block rulers and a faint grid (ortho views); `ruler_vfmt=lambda y: ...` relabels the vertical ruler, for example with in-game Y |
| `clip={'x': (4, None), 'y': (None, 11)}` | cutaway: keep only blocks in these inclusive ranges |
| `compass={'+x': 'E', '-z': 'N'}` | a small direction rose |
| `guides=[((x, y, z), (x, y, z)), ...]` | dashed lines between world points, for example chunk or plot edges |
| `overlay=fn` | calls `fn(canvas, to_canvas)` before the labels are drawn; `to_canvas((x, y, z))` gives a world point's canvas pixel, so a scene can draw its own marks at world points with Pillow |
| `min_long_side=1800` / `scale=` | the canvas auto-fits its content (below); its long side is about `min_long_side` px unless `scale` fixes pixels per block |
| `style=Style(...)` | glow strength, edge ambient occlusion (`ao`, off by default), sky light (`sky`, off by default; below), outline darkness, margins, label font size |
| `light_world=` | with sky light on, the world that is lit (default: the one drawn, after `clip`); pass the whole build to keep its lighting in a close-up of a part |

**Canvas.** Pictures are judged at the size the docs site shows them: a
hero render is about 690 CSS px wide on a laptop, so a canvas much wider
than its drawing makes the drawing and its labels too small to read
without zooming. The canvas is fitted to its content: the drawing (cut to
what it draws, its glow and its label points, with `CROP_PAD` 8 px round
it), its ruler, and a label column at each side that has labels,
`COL_GAP` (36 px) from the drawing or its ruler. The title and the note
wrap to that width, never narrower than `MIN_TEXT_W` (600 px), so a long
title or note makes the text block taller, not the canvas wider; a
narrower drawing is centred under them. `Style.margin` (32 px) goes round
everything. No canvas is padded with empty background.

With an automatic scale the picture's long side is about `min_long_side`
(1800 px by default, never more than 4% over it): the drawing is drawn as
big as the labels, ruler and margins leave room for, so it takes most of
the width. A fixed `scale` is kept, except that a render the earlier,
looser layout made at least `MIN_CANVAS_LONG` (1600 px) long, and the
tighter one would make shorter, is drawn at a bigger scale to reach it. A
small build at a small fixed scale stays small, and a picture written
under an `_`-named folder (an intermediate tile) is never rescaled;
`render(..., min_canvas=px)` sets that long side itself.
`wrap_text(text, font, width)` is the wrapping helper, for scenes that lay
out their own sheets; Mason's sheets wrap their titles with it the same way
(the views centred under a title that still needs more room).

**Sky light.** `Style(sky=0.7, sky_full=14, sky_span=4)` darkens faces that
only window light reaches, so an open window or a deep slit reads dark from
its depth instead of needing a dark block. Light works as in Minecraft: a
cell open to the sky is level 15, and light spreads one level less per step
through every cell that is not a full opaque block. A face takes the level of
the cell it looks into; at `sky_full` and above it keeps full brightness, and
it darkens by up to `sky` over the next `sky_span` levels down. Emissive faces
are not darkened. A build whose openings look into a hollow inside should
close that inside (floors, inner walls), or the background shows through.
For sections and cutaways leave it off: a cut-open room would be lit from the
cut.

## Labels

```python
labels=[L('Door', (3, 1, 0)), L('Chimney', (5, 9, 2), side='right')]
```

`L(text, (x, y, z), side='auto' | 'left' | 'right')` anchors a label to a 3D
world point. Labels are white rounded boxes stacked in a column at the side
of the picture, `COL_GAP` from it, without overlapping, with a leader line
to the point. A label's text wraps to lines no wider than `LABEL_MAX_W`
(320 px), in one box of several lines, so a long label makes its column
taller, not wider. Never
place labels by hand in pixel coordinates.

- `side='auto'` puts a label in the column on the side its point falls;
  while one column has more than two rows over the other, the auto label
  nearest the middle moves across (`choose_sides`).
- Labels in a row at one point and on one side (a long label split in
  pieces) stay together, in their order.
- Each column is first ordered by the height of its points; then a label
  moves to another place in the column whenever that leaves fewer leader
  lines crossing; if some still cross, the whole column is tried a quarter
  row to a row up or down. The left column is right-aligned, so all its
  leaders start on one line, as the right column's do.
- `render(..., refine=True)` moves a free label (`Label(text, at, side,
  free=True)`) to the other column when that lowers the layout's cost:
  600 for each pair of crossing leaders plus each pixel of leader over the
  picture, so a leader that would cross the building to reach its column
  goes to the other side. One group moves at a time, the best move first;
  while leaders cross and no single move helps, a group from each column
  may swap. Neither column grows past the picture's height (or the longer
  column's first length), so the canvas grows no taller. With
  `refine='crossings'` a label moves only when that leaves fewer crossings
  (sides a scene chose on purpose). With a ruler, a label moved to the left
  of an elevation points at a whole y, between the ruler's numbers
  (`refine_sides`).
- `render(..., layout=[])` fills the list with a `Leader` for each drawn
  label (box, start, end, and `over`: its pixels over the picture);
  `leader_crossings(layout)` counts the pairs of leaders that cross, the
  measure of a tidy layout. `point_hidden(world, camera, p)` tells whether
  a block stands between a point and the viewer.

## Style

Keep the house style so every render on the site matches:

- Neutral light background (236, 233, 226), three-tone face shading (top
  brightest, then the two side faces), crisp silhouette and crease
  outlines, and no seams between coplanar blocks (below). Elevations shade
  the faces toward the camera at 0.96; 3D views shade the top 1.0, the lit
  side 0.94, the shadow side 0.76 and the underside 0.56, so a wall reads as
  light in 3D as in its elevation. The 3D viewer uses the same values.
- Labels in a side column with leader lines, as above.
- Glow from lava, candles, torches, lanterns and fire stays subtle.
- Renders are at least about 1600 px on the long side.

### Outlines and block borders

The renderer draws a line only where the surface changes plane: a crease,
where faces facing different ways meet (a wall's corner, a stair's nose, a
slab's top against a block's front), and, darker, a silhouette where the
depth jumps (`Style(outline=..., silhouette=...)`). Faces of neighbouring
blocks that lie in one plane get no line between them, even where the block
changes (stone bricks next to andesite): in the game a wall reads as one
continuous surface, so a scene should not look busier than the build. Blocks
with `outline=False` in the palette (glass, water, plants) draw no crease
or silhouette line against each other either. The 3D viewer draws no block
edges by default and relies on face shading, as the game does; its "Grid
lines on blocks" toggle draws every block's edges for counting
([Exports, Browser viewer](exports.md#browser-viewer)).

A block that has a visible frame in the game (smooth stone, the polished
stones, chiseled stone bricks, quartz block, metal blocks, crafting table
top) carries it in its texture (`bordered` in `textures.py`). A block that
tiles seamlessly in the game (stone, cobblestone, every brick and plank,
terracotta, concrete, wool) must have no border, and its pattern must line
up from block to block.

## Walkability

`blockrender.walk` checks that a player can cross a build without jumping, for
routes through it (bridges, terraces, stairs between floors):

```python
from blockrender.walk import Walker
wk = Walker(world, box=((x0, y0, z0), (x1, y1, z1)))   # box: inclusive, optional
wk.connected((ax, 230, az), (bx, 243, bz))             # walkable at all
wk.connected((ax, 230, az), (bx, 243, bz), wide=True)  # on a path 2 blocks wide
wk.nearest((x, 230, z), 6, wide=True)                   # snap a point to a floor
```

Points are `(x, y, z)`: a cell and its floor top (a half on a slab). It works on
a half-block grid, as the game does:

- Full blocks, slabs and stairs (their real half and corner shapes) can be
  stood on. Walls, fences and fence gates are 1.5 high and never stood on.
  Plants, torches, ladders, doors, carpets and signs are walked through;
  anything else (lanterns, panes) is in the way.
- The player moves half a block at a time and rises or falls at most half a
  block per move: a slab step or a stair climbed the way it faces is fine, a
  bare full-block step is not. Moves go both ways, so no drops either.
- It needs `headroom` blocks clear above its feet (default 2).
- `wide=True` moves a window 2 blocks square that must stand on a continuous
  surface: a post or merlon on the path, a gap, or a 1-wide stair fails it.

`stair_turns(world, box, names)` lists the corners of stair flights that have
no landing: a stair whose next step up stands to its side, or faces another
way. A flight that turns should do it on a level landing.

`tests/test_walk.py` shows each rule; Lothras's `tests/test_lothras_walkable.py`
walks a whole city's routes.

## Lighting

`blockrender.light` works out the block light in each cell, for lit routes
(stairwells and corridors dark enough for mobs to spawn in):

```python
from blockrender.light import block_light, feet_cell
lit = block_light(world, box=((x0, y0, z0), (x1, y1, z1)))   # {(x, y, z): 1..15}
lit.get(feet_cell(*walker_position), 0)
```

Light spreads from every source at its Bedrock level (`LEVELS`: lantern 15,
soul lantern 10, torch 14, sea lantern 15, candle 3 per candle...) and drops by
1 per step to a neighbouring cell. Opaque full blocks take none; glass, leaves
and anything not full let it through; slabs and stairs stop it at their solid
faces, so a slab floor is not lit from below. Sky light is left out, as at
night in a closed room. `tests/test_light.py` shows each rule.

## Adding a block or a shape

A new block is one line in `blockrender/palette.py`:

```python
block('mossy_stone_bricks', T.stone_bricks)                       # reuse a texture
block('tuff_stairs', T.tuff_bricks, shape='stairs')               # other shapes
block('grass_block', {'top': T.grass_top, 'side': T.grass_side, 'bottom': T.dirt})
block('glowstone', T.gold_block, emissive=1.0, glow=(255, 210, 120))
```

Shapes: `full`, `slab`, `stairs`, `door`, `candle`, `torch`, `lantern`,
`campfire`, `wall`, `pane`, `lava`. `stairs_for(block)` and
`cracked_for(block)` look up a block's stair and cracked variants
(`STAIRS_FOR`, `CRACKED_FOR`).

The `campfire` shape (blocks `campfire` and `soul_campfire`) follows the
game's model: two bottom logs on the ground, two upper logs crossing on top
(`facing` `-z`/`+z` puts the upper logs across x, `+x`/`-x` across z), an
ember log between the bottom logs, and fire on two crossed planes about a
block high (`crossed_quads` in `shapes.py`, fixed in the world rather than a
billboard). A campfire always burns: `lit` is ignored, and the schematics
always write `lit=true`. Its textures are keys on the palette line: `log`
(one sheet holding the bark, the inner face with its ember cracks and the end
grain), `ember`, `fire` and `smoke`. `smoke=N` and `smoke_lift=H` draw N soft
puffs over the fire (render only). The 3D viewer draws the logs, the ember
log and the two fire planes (`state_planes` in `export.py`).
The demo is `scenes/examples/campfire_demo.py`.

A new texture is a 16 x 16 RGBA generator in `blockrender/textures.py`,
built from the helpers there (`bricks`, `tiles`, `bordered`, `blobs`,
`draw_mask`, `noise`). Textures are drawn procedurally; never copy Minecraft
assets.

The building stones (stone, the stone bricks, cobblestone, andesite, diorite,
granite, smooth stone, gravel, calcite, the tuff, deepslate and blackstone
families) are as bright as the game: each generator ends with
`calibrate(t, name)`, which scales the texture so its mean colour matches the
vanilla block's mean in `REFERENCE_MEANS` (a published table of block-average
colours; the source is noted there). Give a new stone texture an entry there
and end it with `calibrate`; `tests/test_texture_brightness.py` checks them
all. Stone bricks also match the game's look, not just its level: speckled
bricks with bright top and left bevels and dark bottom and right edges in thin
mortar, which is what makes a stone brick wall read light in the game. The
blue cast of a wall in a screenshot is the game's sky light, not the block, so
the textures stay neutral grey.

A new shape is a function in `blockrender/shapes.py`, registered in
`SHAPES`.
