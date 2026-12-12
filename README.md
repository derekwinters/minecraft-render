# minecraft-render

Renders Minecraft-style block builds as clean, labelled PNGs: textured
isometric/axonometric views, orthographic elevations with block rulers, and
cutaways. Pure Python, needing only Pillow and numpy.

```
pip install -r requirements.txt
python -m blockrender scenes/examples/blocks_demo.py     # writes out/blocks_demo_*.png
```

Renders go to `out/`, which is ignored by git. PNGs are never committed.

## Repo workflow

- `main` holds only the library (`blockrender/`) and generic examples
  (`scenes/examples/`).
- Each build lives on its own branch, `build/<build-name>`, with its scenes
  in `scenes/<build-name>/`, and is tracked in its own pull request.
- Build-specific helpers (material role palettes, shared builders) stay in
  the build's folder. Only genuinely generic code moves into `blockrender/`,
  and that lands on main in a separate commit or PR.

## Coordinate system

```
        y (up)
        |
        |    z (into the build)
        |   /
        |  /
        | /
        +----------- x (left -> right across the front)
   z = 0 is the front face plane; z < 0 is outside, in front of the build
```

A block at `(x, y, z)` fills the unit cube from `(x, y, z)` to `(x+1, y+1, z+1)`.
All ranges (`fill`, `clear`, clip ranges) are inclusive. A floor whose walking
surface is at y = N has its blocks at y = N-1.

## Writing a scene

```python
from blockrender import World, render, iso, ortho, L, Style

W = 6                     # put every dimension in a constant
w = World()
w.fill(0, -1, 0, W - 1, -1, 4, 'grass_block')       # x0,y0,z0, x1,y1,z1 inclusive
w.hollow(0, 0, 0, W - 1, 4, 4, 'deepslate_bricks')
w.clear(2, 0, 0, 3, 1, 0)                            # doorway
w.door(2, 0, 0, 'dark_oak_door', facing='-z', hinge='left')
w.door(3, 0, 0, 'dark_oak_door', facing='-z', hinge='right')
w.put(1, 2, -1, 'torch', wall='+z')                  # wall-mounted, wall is at +z
w.put(2, 5, 0, 'polished_deepslate_stairs', facing='+z', half='bottom')
w.replace('deepslate_bricks', 'cracked_deepslate_bricks', 0.1, seed=1)

render(w, iso('front-left'), 'out/hut_iso.png',
       title='Hut', labels=[L('Door', (3, 1, 0))])
render(w, ortho('front'), 'out/hut_front.png', ruler=True, grid=True)
render(w, iso('front-left'), 'out/hut_cut.png', clip={'x': (3, None)})
```

Run it with `python -m blockrender scenes/<build-name>/hut.py`. The runner sets
the working directory to the repo root, so `out/...` always lands in
`<repo>/out/`. Scenes in the same folder can import each other (the runner
puts nothing on the path, so add the scene's own folder:
`sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))`), which lets a
build share builder functions between its scenes.

### World helpers (`blockrender/world.py`)
`put`, `get`, `remove`, `fill`, `hollow`, `clear`, `replace` (random mix,
seeded), `door` (places both halves), `put_cells`, `mirror_x(plane)` (copies
x < plane onto the other side and flips facing and hinge), `clipped(x=, y=, z=)`,
`bounds()`, `bed`. Footprint helpers: `rect`, `chamfered`, `ring`, `span`.

Block properties are keyword arguments to `put`/`fill`:
`facing` (`'+x' '-x' '+z' '-z'`), `half` (`bottom`/`top` for slabs and stairs),
`open`, `hinge` (doors), `lit`, `wall` (the side a candle or torch is mounted
on), `hanging` (lanterns), `corner` (force a stair corner shape), and `shape`
(override the palette shape).

Stairs `facing` is the side of the tall back half, as in Minecraft. Stairs form
inner and outer corners from their neighbours like in the game. A door's
`facing` is the side of its cell that the thin panel sits against.

### Views (`blockrender/render.py`)
- `iso(view, yaw=45, pitch=35.26, tones=None)`: `view` is `front-left`,
  `front-right`, `back-left` or `back-right`. A `yaw` below 45 turns toward the
  front/back face, which helps when looking into recesses. A lower `pitch` gives a
  flatter view; a negative one looks up. `tones=LOW_SUN` gives raking light so
  insets read.
- `ortho('front' | 'back' | 'left' | 'right' | 'top')`: one block = one square.
- `render(..., ruler=True, grid=True)` adds block rulers and a faint grid (ortho
  views). `ruler_vfmt=lambda y: ...` relabels the vertical ruler, e.g. with
  in-game Y.
- `render(..., clip={'x': (4, None), 'y': (None, 11)})` gives a cutaway.
- `labels=[L(text, (x, y, z), side='left'|'right'|'auto')]`. Labels stack in a
  column on each side without overlapping, and leader lines point to the 3D point.
- `style=Style(glow=0.3, ao=0.38, ...)`: glow strength, edge ambient occlusion
  (off by default; darkens faces next to a solid block, e.g. inside recesses),
  outline darkness, margins and font size.
- The canvas is auto-fitted, and the scale is chosen so the long side is about
  `min_long_side` px (default 1800). Pass `scale=` to fix pixels per block.

## Adding a block

Add one line to `blockrender/palette.py`:

```python
block('mossy_stone_bricks', T.stone_bricks)                       # reuse a texture
block('tuff_stairs', T.tuff_bricks, shape='stairs')               # other shapes
block('grass_block', {'top': T.grass_top, 'side': T.grass_side, 'bottom': T.dirt})
block('glowstone', T.gold_block, emissive=1.0, glow=(255, 210, 120))
```

Shapes: `full`, `slab`, `stairs`, `door`, `candle`, `torch`, `lantern`,
`campfire`, `wall`, `pane`, `fence`, `cross` (plant sprites; `height=` prop), `lava`,
`carpet`, `bed` (place with `World.bed(x, y, z, name, facing)`; facing points
foot -> head), `chest` (latch on the `facing` side), `trapdoor` (`half`, or
`open=True` against its `facing` side), `armor_stand`, `banner`, `enchanting_table`
(with a floating book), `bell` (hangs under a beam along `axis`), `lectern`,
`crop` (four-plane crop rows), `front` (full block with a `front` texture on its
`facing` side), `fence_gate` (`axis`, `open`), `composter`, `cauldron` (a `fill`
texture gives contents), `animal` (low-poly farm animal figure; `facing` = head
direction), `ladder` (against its `wall` side), `hopper` (spout `facing` 'down' or a
side), `log_pile`, `chopping_block`, `pot`, `oriented` (full block with a `front`
(or lit `front_lit`) texture on its `facing` side: smoker, loom, dispenser),
`brewing_stand`, `item_frame` (`wall`, `item`), `anvil` and `grindstone` (`axis`) and
`cake`, `lever` (on its `wall` side; `on`) and `chain` (thin vertical links).
Cauldrons take `level` 0..3 and `fill` ('water', 'potion').
`cross` sprites glow faintly if the material is emissive (amethyst clusters). A full block with a
`top` texture (logs, barrels) lies on its side with `axis='x'` or `axis='z'`. `stairs_for(block)` and `cracked_for(block)`
look up a block's stair and cracked variants (`STAIRS_FOR`, `CRACKED_FOR`). For
a new texture, write a 16x16 RGBA generator in `blockrender/textures.py`, using
the helpers there (`bricks`, `tiles`, `bordered`, `blobs`, `draw_mask`,
`noise`). All textures are drawn procedurally; no Minecraft assets are used.

## Layout
```
blockrender/       world.py  textures.py  palette.py  shapes.py  render.py  __main__.py
scenes/examples/   blocks_demo.py
scenes/<build>/    one folder per build, on its own branch (not on main)
out/               rendered PNGs (git-ignored)
```
