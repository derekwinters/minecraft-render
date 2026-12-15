# minecraft-render

Renders Minecraft-style block builds as clean, labelled PNGs: textured
isometric/axonometric views, orthographic elevations with block rulers, and
cutaways. Pure Python, needing only Pillow and numpy.

```
pip install -r requirements.txt
python -m blockrender scenes/examples/blocks_demo.py     # writes out/blocks_demo_*.png
```

Renders go to `out/`, which is ignored by git. PNGs are never committed.

## Vocabulary

- **Blueprint**: a complete design with a full render (layout, ward or site)
  and a set of buildings, for example the modular castle or the cliff dock.
- **Module**: one building inside a blueprint.
- **Variant**: a material or colour alternative of a module (for example a
  spruce and a white pale oak cottage).

"Kit" is kept for code helpers such as `castlekit` or `cottage_kit.py`.

## Repo workflow

- Every blueprint lives on `main` in `scenes/<blueprint>/`, described by a
  `blueprint.toml` manifest (spec: `docs/blueprint-manifest.md`; validate
  with `python -m blockrender.blueprint check`), next to the library (`blockrender/`), the
  generic examples (`scenes/examples/`) and the docs.
- Render blueprints from their manifests with
  `python -m blockrender.tools render --all` (or `--blueprint SLUG`): every
  render, module and variant lands in `site-renders/<blueprint>/<module>/`
  with an `index.json` (spec: `docs/render-cli.md`).
- All changes go on a branch and reach `main` through a pull request.
- Blueprint-specific helpers (material role palettes, shared builders) stay
  in the blueprint's folder. Only genuinely generic code moves into
  `blockrender/`, in a separate commit or PR.

## Contributing

- Commits and PR titles follow Conventional Commits (`feat:`, `fix:`,
  `docs:`, `ci:`, `test:`, `refactor:`, `build:`, `chore:`). PRs are
  squash-merged, so the PR title becomes the commit on `main`.
- One issue per PR, closed with exactly one closing keyword.
- The PR body follows `.github/pull_request_template.md`: a plain-English
  lead, `## Renders` (screenshots of the visual result whenever renders or
  the site change), `## Deviations and Decisions` (`None.` when empty),
  `## Tests`, a `**Docs:**` line, then `Closes #N`.
- Third-party GitHub Actions are pinned by full commit SHA with the version
  in a comment; Dependabot keeps the pins and pip dependencies current.
- No session links or URLs in commits, PR bodies or docs.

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

Run it with `python -m blockrender scenes/<blueprint>/hut.py`. The runner sets
the working directory to the repo root, so `out/...` always lands in
`<repo>/out/`. Scenes in the same folder can import each other (the runner
puts nothing on the path, so add the scene's own folder:
`sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))`), which lets a
build share builder functions between its scenes.

### World helpers (`blockrender/world.py`)
`put`, `get`, `remove`, `fill`, `hollow`, `clear`, `replace` (random mix,
seeded), `door` (places both halves), `put_cells`, `mirror_x(plane)` (copies
x < plane onto the other side and flips facing and hinge), `clipped(x=, y=, z=)`,
`bounds()`. Footprint helpers: `rect`, `chamfered`, `ring`, `span`.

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

## 3D export (Litematica, structure block, browser viewer)

`blockrender/export.py` writes the same `World` as files you can load in
Minecraft Java Edition or open in a browser, so a build can be pasted or
followed layer by layer instead of read off a picture:

| format      | file                       | use |
|-------------|----------------------------|-----|
| `litematic` | `<name>.litematic`         | Litematica schematic (one region) |
| `nbt`       | `<name>.nbt`               | vanilla structure-block file; split into `_tile_i_j_k.nbt` pieces when the build is larger than 48 x 48 x 48 |
| `html`      | `<name>_viewer.html`       | one self-contained file (no network): orbit / zoom / pan, layer slider with "this layer only", block type and world X/Y/Z on hover, compass, chunk lines, material list per layer and for the whole build |
| `obj`       | `<name>.obj` + `.mtl`      | flat-coloured mesh for Blender and other 3D tools |
| `json`      | `<name>_blocks.json`       | block snapshot: one `[X, Y, Z, id, state]` per line, for diffs and tests |

Every export also writes `<name>_placement.txt` with the world box and the
corner to paste at.
Exports are reproducible: the same world gives the same bytes. The `.litematic`
creation and modification times come from `SOURCE_DATE_EPOCH` (seconds) when
it is set, else 0, never from the clock (docs/render-cli.md, Determinism).

```python
from blockrender.export import export, Placement
export(w, 'out/hut', formats=('litematic', 'nbt', 'html'),
       placement=Placement(offset=(2600, 63, -230)), name='hut')
```

```
python -m blockrender.export scenes/<blueprint>/<scene>.py --world build \
    --offset 2600,63,-230 --formats litematic,nbt,html,obj --out out/hut
python -m blockrender.export --info out/hut.litematic      # decode and list a file
```

- **World coordinates.** Minecraft uses +X = east, +Y = up, +Z = south.
  `Placement(offset, rotate=0, mirror_x=False)` maps library coordinates to
  the world: mirror x (optional), then `rotate` quarter turns clockwise seen
  from above, then add `offset`. Facing, wall, axis, hinge and stair corners
  turn with the blocks. All files are written in world coordinates, so the
  schematic origin is the world corner (minimum X, Y, Z) to paste at.
- **Block states.** `blockrender/states.py` maps library names to Minecraft
  ids and turns the library's properties into block states: stairs
  facing/half/shape (corners by Minecraft's rule), slab type, doors (the
  library's `facing` is the side the panel is on, Minecraft's is the opposite
  side; the hinge is worked out from the side the door swings to), wall
  torches, wall banners, ladders, levers and buttons (Minecraft facing points
  away from the wall), lanterns, beds, chests, trapdoors, and wall / pane /
  iron bar / fence connections computed from the neighbours (Litematica
  pastes states as they are stored). Entities (animals, armour stands, item
  frames) and library-only decor are left out and listed in the placement
  note; `fallback='minecraft:...'` substitutes a block instead.
- **Data version.** Files carry Java data version 3953 (1.21) by default; newer
  games upgrade them on load. Pass `data_version=` / `--data-version` to change it.
- NBT is written with the standard library (`blockrender/nbt.py`); tests in
  `tests/` decode the files again (`python -m unittest discover -s tests`).

## Adding a block

Add one line to `blockrender/palette.py`:

```python
block('mossy_stone_bricks', T.stone_bricks)                       # reuse a texture
block('tuff_stairs', T.tuff_bricks, shape='stairs')               # other shapes
block('grass_block', {'top': T.grass_top, 'side': T.grass_side, 'bottom': T.dirt})
block('glowstone', T.gold_block, emissive=1.0, glow=(255, 210, 120))
```

Shapes: `full`, `slab`, `stairs`, `door`, `candle`, `torch`, `lantern`,
`campfire`, `wall`, `pane`, `lava`. `stairs_for(block)` and `cracked_for(block)`
look up a block's stair and cracked variants (`STAIRS_FOR`, `CRACKED_FOR`). For
a new texture, write a 16x16 RGBA generator in `blockrender/textures.py`, using
the helpers there (`bricks`, `tiles`, `bordered`, `blobs`, `draw_mask`,
`noise`). All textures are drawn procedurally; no Minecraft assets are used.

## Layout
```
blockrender/       world.py  textures.py  palette.py  shapes.py  render.py  __main__.py
                   export.py  states.py  nbt.py  viewer.html   (3D export)
                   blueprint.py   (blueprint.toml loader: list / check)
blockrender/tools/ render.py (render CLI: python -m blockrender.tools render),
                   run_scene.py
tests/             unit tests (exporters, manifest loader, render CLI); fixtures/ holds a
                   tiny test blueprint
scenes/examples/   blocks_demo.py
scenes/<blueprint>/  one folder per blueprint, with its blueprint.toml
out/               rendered PNGs (git-ignored)
site-renders/      render CLI output and index.json (git-ignored)
```
