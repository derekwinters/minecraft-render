# Writing a scene

A scene is a plain Python file in `scenes/<style>/` that builds a
`World` and calls `render(...)`. The [style manifest](style-manifest.md)
lists which scenes make a style's modules and whole-style renders.

## A small scene

```python
from blockrender import World, render, iso, ortho, L

# Dimensions: every number in a named constant, with its source.
W = 6          # front width, stated by the user
DEPTH = 5      # counted from screenshots
WALL_H = 5     # estimate

w = World()
w.fill(0, -1, 0, W - 1, -1, DEPTH - 1, 'grass_block')     # x0,y0,z0, x1,y1,z1 inclusive
w.hollow(0, 0, 0, W - 1, WALL_H - 1, DEPTH - 1, 'deepslate_bricks')
w.clear(2, 0, 0, 3, 1, 0)                                 # doorway
w.door(2, 0, 0, 'dark_oak_door', facing='-z', hinge='left')
w.door(3, 0, 0, 'dark_oak_door', facing='-z', hinge='right')
w.put(1, 2, -1, 'torch', wall='+z')                       # wall-mounted, wall is at +z
w.put(2, 5, 0, 'polished_deepslate_stairs', facing='+z', half='bottom')
w.replace('deepslate_bricks', 'cracked_deepslate_bricks', 0.1, seed=1)

render(w, iso('front-left'), 'out/hut_iso.png',
       title='Hut', labels=[L('Door', (3, 1, 0))])
render(w, ortho('front'), 'out/hut_front.png', ruler=True, grid=True)
render(w, iso('front-left'), 'out/hut_cut.png', clip={'x': (3, None)})
```

## Rules

- **Constants first.** Every dimension goes in a named UPPER_CASE constant
  at the top of the scene, with a comment saying where the value came from:
  stated by the user, counted from screenshots, or an estimate. These are
  the numbers that get corrected most often.
- **Output names.** Write to `out/<scene>_<view>.png`. `out/` is ignored by
  git; PNGs are never committed.
- **Labels** use `L(text, (x, y, z))`, never pixel positions
  ([Labels](blockrender.md#labels)).
- **Check every picture.** After rendering, open every PNG and look for
  clipping, overlapping labels and labels that point at the wrong thing.

## Running it

```
python -m blockrender scenes/<style>/hut.py [more scenes...]
```

The runner sets the working directory to the repo root, so `out/...` always
lands in `<repo>/out/`. To render a whole style, or every style, from
its manifest, use the [Render CLI](render-cli.md).

## Sharing code between scenes

Scenes in the same folder can import each other. The runner puts nothing on
the path, so add the scene's own folder first:

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shared_builders import build_tower
```

Style-specific helpers (material role palettes, shared builders) stay in
the style's folder. Only genuinely generic code moves into
`blockrender/`, in its own commit or pull request.

## Exporting the build

To build it in game, export the same `World` as a schematic or a browser 3D
viewer: see [Exports](exports.md).

## Without Python

A build can also be written as plain notes in a `.mason` file and rendered
with `python -m blockrender.mason render FILE`: see
[Mason build language](mason.md). It is a prototype.
