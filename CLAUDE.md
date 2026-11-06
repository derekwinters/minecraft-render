# minecraft-render: conventions

This repo renders Minecraft-style block builds as PNG images with the
`blockrender` package. Render every build with it, in the established style.

## Repo workflow
- `main` holds only the library (`blockrender/`), generic examples
  (`scenes/examples/`) and docs. No build-specific content on main.
- Each build lives on its own branch `build/<build-name>`, with its scenes in
  `scenes/<build-name>/`, and has its own pull request into main. Keep
  changes to a build on its branch and PR.
- Build-specific code (role palettes, shared builders) stays in the build's
  folder. Only genuinely generic library changes go to main, in their own
  commit or PR.
- Never commit rendered PNGs; `out/` is git-ignored.

## Coordinates (do not change)
- x: left -> right across the build's front. y: up. z: INTO the build.
- z = 0 is the front face plane; negative z is outside, in front of the build.
- A block at (x, y, z) fills the cube [x, x+1] x [y, y+1] x [z, z+1].
- All box helpers (`fill`, `hollow`, `clear`, clip ranges) take INCLUSIVE ranges.
- "Floor top at y=N" means the floor blocks sit at y = N-1.

## Style (keep it)
- Neutral light background (236, 233, 226), three-tone face shading (top
  brightest, then the two side faces), crisp outlines.
- Labels: white rounded boxes in a column at the side, with leader lines to
  3D world points. Never place labels by hand in pixel coordinates; use
  `L(text, (x, y, z), side=...)`.
- Glow from lava, candles, torches, lanterns and fire stays subtle.
- Renders are at least about 1600 px on the long side; the canvas auto-fits the content.

## Scenes
- Plain Python: build a `World`, call `render(...)`. Run with
  `python -m blockrender scenes/<build-name>/<scene>.py`.
- Every dimension goes in a named UPPER_CASE constant at the top of the scene;
  users correct these numbers often. Record each value's source: stated by
  the user, counted from screenshots, or an estimate.
- Output goes to `out/<scene>_<view>.png`.
- After rendering, open every PNG and check for clipping, overlapping labels,
  and labels that point at the wrong thing.

## Library
- New block: one `block(...)` line in `blockrender/palette.py` (texture
  generators live in `blockrender/textures.py`; draw them procedurally and
  never copy real Minecraft assets).
- New shape: a function in `blockrender/shapes.py`, registered in `SHAPES`.
- Dependencies: Python 3, Pillow, numpy only (`requirements.txt`).

## Git
- Commit messages, PR bodies and docs must contain no session links or URLs.
  A plain `Co-Authored-By:` trailer is fine. A PR body may end with the plain
  "Generated with Claude Code" line.
