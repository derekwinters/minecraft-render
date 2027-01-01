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

- **Style**: one look and palette and every build made in it, for example
  the greymantle stone style or the dwarven style; one top-level folder
  `scenes/<style>/` each, with its modules and optional whole-style renders.
- **City**: a specific build made in a style, for example Järngård in the
  greymantle style; its layouts and ward renders (ward 1, ward 2, the site
  plan) live in `scenes/<city>/` (`kind = "city"` in its `style.toml`).
- **Module**: one building or structure inside a style.
- **Variant**: a material or colour alternative of a module (for example a
  spruce and a white pale oak cottage).

"Kit" is kept for code helpers such as `castlekit` or `cottage_kit.py`.

## Repo workflow

- Every style lives on `main` in `scenes/<style>/`, described by a
  `style.toml` manifest (spec: [docs/tools/style-manifest.md](docs/tools/style-manifest.md); validate
  with `python -m blockrender.style check`), next to the library (`blockrender/`), the
  generic examples (`scenes/examples/`) and the docs.
- Render styles from their manifests with
  `python -m blockrender.tools render --all` (or `--style SLUG`): every
  render, module and variant lands in `site-renders/<style>/<module>/`
  with an `index.json` (spec: [docs/tools/render-cli.md](docs/tools/render-cli.md)).
  `--shard I/N` renders one of N balanced shares (CI uses four runners) and
  `render-merge` joins them; the shares are balanced by the scene times in
  `scenes/render-timings.json`.
- Every image a style's scenes write must be listed by an `outputs` glob
  in its `style.toml`, so it is on the docs site; the pull request check
  `python -m blockrender.tools site-coverage` fails on any that is not.
- All changes go on a branch and reach `main` through a pull request.
- Style-specific helpers (material role palettes, shared builders) stay
  in the style's folder. Only genuinely generic code moves into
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
        +----------- x (across the front)
   z = 0 is the front face plane; z < 0 is outside, in front of the build
```

A block at `(x, y, z)` fills the unit cube from `(x, y, z)` to `(x+1, y+1, z+1)`.
All ranges (`fill`, `clear`, clip ranges) are inclusive. A floor whose walking
surface is at y = N has its blocks at y = N-1.

The frame is Minecraft's (right-handed: the default export puts x on world X,
east, and z on Z, south), and every render is world-true, as the game and the
3D viewer show the build: seen from the front, +x runs to the **left**. Left
and right in view names and Mason words mean -x and +x, the build's left and
right as seen from inside it looking out through its front.

## Documentation

The docs site (MkDocs Material, sources in `docs/`) has the Styles, the
Cities, Mason (the build language, with a getting-started guide) and the
full tool reference. Build it locally with
`pip install -r docs/requirements.txt` and `mkdocs serve`
(`mkdocs build --strict` is the check). The Styles pages are generated
from the manifests and the renders in `site-renders/`; run
`python -m blockrender.tools render --all` first to see the pictures.

The site is published to GitHub Pages from the `gh-pages` branch by the
`docs-deploy.yml` workflow. Every push to `main` re-renders every style
with the current tools and redeploys, so a render tool improvement
regenerates every hosted picture. To re-render and redeploy by hand: Actions
tab > Deploy docs > Run workflow (or `gh workflow run docs-deploy.yml --ref
main`). Pages setup: Settings > Pages > Deploy from a branch > `gh-pages`,
`/ (root)`; the repository is private, so Pages needs a plan that supports
private Pages.

- [blockrender library](docs/tools/blockrender.md): `World` helpers and
  block properties, views and `render(...)` options, labels, the house
  style, adding a block, texture or shape.
- [Writing a scene](docs/tools/writing-a-scene.md): a sample scene, the rules
  for constants, output names and checking renders, sharing code between
  scenes.
- [Adding a style](docs/tools/adding-a-style.md): from a scene
  folder to its pages on the site.
- [Style manifest](docs/tools/style-manifest.md): the
  `style.toml` spec.
- [Render CLI](docs/tools/render-cli.md): rendering styles from their
  manifests, `index.json`, determinism.
- [Site pages](docs/tools/site-pages.md): how the Styles pages are
  generated from the manifests and `index.json`.
- [Exports](docs/tools/exports.md): Litematica, structure block, Bedrock
  `.mcstructure` and behaviour pack (Realms, Structura), OBJ, block snapshot
  and the browser 3D viewer.
- [GitHub Actions](docs/tools/github-actions.md): the reusable actions
  (`setup-blockrender`, `render-styles`, `build-docs`), the reusable
  render workflow, the pull request CI (with a `site-preview` artifact) and
  the deploy workflow.

## Layout
```
blockrender/       world.py  textures.py  palette.py  shapes.py  render.py  __main__.py
                   export.py  states.py  nbt.py  viewer.html   (3D export)
                   bedrock.py  bedrock_blocks.json   (Java -> Bedrock blocks)
                   style.py       (style.toml loader: list / check)
blockrender/tools/ render.py (render CLI: python -m blockrender.tools render),
                   render_merge.py, render_timings.py (render-merge, render-timings: sharded renders),
                   site.py (Styles pages for the docs site), run_scene.py,
                   site_coverage.py (fails when a render is missing from the site),
                   label_report.py (label-report: label counts, crossings, leader over Mason pictures),
                   bedrock_table.py (regenerates bedrock_blocks.json)
tests/             unit tests (exporters, manifest loader, render CLI, site pages, site coverage); fixtures/ holds a
                   tiny test style
scenes/examples/   blocks_demo.py and a tiny style.toml (the smallest manifest; generic examples)
scenes/<style>/    one folder per style, with its style.toml
scenes/render-timings.json  seconds per scene, for balancing sharded renders (render-timings)
out/               rendered PNGs (git-ignored)
site-renders/      render CLI output and index.json (git-ignored)
docs/              docs site pages (mason/, tools/), gen_pages.py (generates styles/),
                   hooks.py; mkdocs.yml at the root
site/              built docs site (git-ignored)
.github/actions/   composite actions: setup-blockrender, render-styles, build-docs
.github/workflows/ ci.yml (pull request gate, full render, site preview), render.yml (reusable
                   render), docs-deploy.yml (render everything, publish to gh-pages)
```
