# minecraft-render: conventions

This repo renders Minecraft-style block builds as PNG images with the
`blockrender` package. Render every build with it, in the established style.

## Vocabulary
- **Style**: one look and palette and every build made in it, e.g. the
  greymantle stone style or the dwarven style. Each style is a top-level
  folder `scenes/<style>/` holding its modules, kits and shared builders;
  it may have whole-style renders.
- **City**: a specific build made in a style, e.g. Järngård in the
  greymantle style. Its layouts and ward renders (ward 1, ward 2, site
  plans) live in `scenes/<city>/`, with a `style.toml` that sets
  `kind = "city"` and `style = "<style>"`; its buildings stay modules of
  the style. A city imports the style's kits, never the other way round.
- **Module**: one building or structure in a style (a gatehouse, a wall, a
  bridge, a dock).
- **Variant**: a material or colour alternative of a module.
- "Kit" means a code helper (`castlekit`, `cottage_kit.py`), never a design.

## Repo workflow
- Every style (and city) lives on `main` in `scenes/<style>/`, described
  by a `style.toml` manifest. `main` also holds the library (`blockrender/`),
  generic examples (`scenes/examples/`) and docs.
- All work goes on a branch with its own pull request into main; never push
  to main directly.
- Style-specific code (role palettes, shared builders) stays in the
  style's folder. Only genuinely generic library changes go into
  `blockrender/`, in their own commit or PR.
- Never commit rendered PNGs; `out/` is git-ignored.
- Every module needs a `.mason.yaml` the live editor can open (its page's
  "Open in the live editor" link); `python -m blockrender.tools site-check`
  enforces it in CI. The Python-only exception list (`PYTHON_ONLY` in
  `blockrender/tools/site_check.py`) must not grow, only shrink.
- Every render must be on the docs site: each image a style's scenes
  write under `out/` needs an `outputs` entry in its `style.toml`
  (intermediate tiles go under `out/_<name>/`). CI's "Docs site includes
  every render" check fails otherwise; run it locally with
  `python -m blockrender.tools render --all --clean` then
  `python -m blockrender.tools site-coverage`.

## Coordinates (do not change)
- x: across the build's front. y: up. z: INTO the build.
- z = 0 is the front face plane; negative z is outside, in front of the build.
- Renders are world-true, as the game and the 3D viewer show the default export
  (x -> world X east, z -> world Z south): seen from the front, +x runs to the
  LEFT. Left and right in names (`iso('front-left')`, `ortho('left')`, Mason
  words) mean -x and +x: the build's left and right as seen from inside it,
  looking out through its front. A frame the export places mirrored is drawn
  with `mirrored(camera)`.
- A block at (x, y, z) fills the cube [x, x+1] x [y, y+1] x [z, z+1].
- All box helpers (`fill`, `hollow`, `clear`, clip ranges) take INCLUSIVE ranges.
- "Floor top at y=N" means the floor blocks sit at y = N-1.

## Style (keep it)
- Neutral light background (236, 233, 226), three-tone face shading (top
  brightest, then the two side faces), crisp silhouette and crease
  outlines; no seams between coplanar blocks (a wall reads as one surface,
  as in the game). Real block borders are baked into textures.
- Labels: white rounded boxes in a column at the side, with leader lines to
  3D world points. Never place labels by hand in pixel coordinates; use
  `L(text, (x, y, z), side=...)`.
- Glow from lava, candles, torches, lanterns and fire stays subtle.
- Renders are at least about 1600 px on the long side; the canvas auto-fits the content.

## Scenes
- Plain Python: build a `World`, call `render(...)`. Run with
  `python -m blockrender scenes/<style>/<scene>.py`.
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

## Git and pull requests
- Conventional Commits (`feat:`, `fix:`, `docs:`, `ci:`, `test:`,
  `refactor:`, `build:`, `chore:`). PRs merge by squash, so the PR title is
  the commit on main and must be a Conventional Commit too.
- One issue, one branch, one PR, with exactly one closing keyword.
- PR body (see `.github/pull_request_template.md`): a plain-English lead,
  `## Renders` (required when renders or the site change),
  `## Deviations and Decisions` (`None.` when empty), `## Tests`, a
  `**Docs:**` line, then `Closes #N`.
- Reconcile the docs a change affects in the same PR.
- Pin third-party GitHub Actions by full commit SHA with the version in a
  comment: `uses: owner/repo@<sha> # vX.Y.Z`.
- Commit messages, PR bodies and docs must contain no session links or URLs.
  A plain `Co-Authored-By:` trailer is fine. A PR body may end with the plain
  "Generated with Claude Code" line.
