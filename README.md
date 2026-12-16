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
  `blueprint.toml` manifest (spec: [docs/tools/blueprint-manifest.md](docs/tools/blueprint-manifest.md); validate
  with `python -m blockrender.blueprint check`), next to the library (`blockrender/`), the
  generic examples (`scenes/examples/`) and the docs.
- Render blueprints from their manifests with
  `python -m blockrender.tools render --all` (or `--blueprint SLUG`): every
  render, module and variant lands in `site-renders/<blueprint>/<module>/`
  with an `index.json` (spec: [docs/tools/render-cli.md](docs/tools/render-cli.md)).
- Every image a blueprint's scenes write must be listed by an `outputs` glob
  in its `blueprint.toml`, so it is on the docs site; the pull request check
  `python -m blockrender.tools site-coverage` fails on any that is not.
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

## Documentation

The docs site (MkDocs Material, sources in `docs/`) has the Blueprints and the
full tool reference. Build it locally with
`pip install -r docs/requirements.txt` and `mkdocs serve`
(`mkdocs build --strict` is the check). The Blueprints pages are generated
from the manifests and the renders in `site-renders/`; run
`python -m blockrender.tools render --all` first to see the pictures.

The site is published to GitHub Pages from the `gh-pages` branch by the
`docs-deploy.yml` workflow. Every push to `main` re-renders every blueprint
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
- [Adding a blueprint](docs/tools/adding-a-blueprint.md): from a scene
  folder to its pages on the site.
- [Blueprint manifest](docs/tools/blueprint-manifest.md): the
  `blueprint.toml` spec.
- [Render CLI](docs/tools/render-cli.md): rendering blueprints from their
  manifests, `index.json`, determinism.
- [Site pages](docs/tools/site-pages.md): how the Blueprints pages are
  generated from the manifests and `index.json`.
- [Exports](docs/tools/exports.md): Litematica, structure block, OBJ, block
  snapshot and the browser 3D viewer.
- [GitHub Actions](docs/tools/github-actions.md): the reusable actions
  (`setup-blockrender`, `render-blueprints`, `build-docs`), the reusable
  render workflow, the pull request CI (with a `site-preview` artifact) and
  the deploy workflow.

## Layout
```
blockrender/       world.py  textures.py  palette.py  shapes.py  render.py  __main__.py
                   export.py  states.py  nbt.py  viewer.html   (3D export)
                   blueprint.py   (blueprint.toml loader: list / check)
blockrender/tools/ render.py (render CLI: python -m blockrender.tools render),
                   site.py (Blueprints pages for the docs site), run_scene.py,
                   site_coverage.py (fails when a render is missing from the site)
tests/             unit tests (exporters, manifest loader, render CLI, site pages, site coverage); fixtures/ holds a
                   tiny test blueprint
scenes/examples/   blocks_demo.py and a tiny blueprint.toml (the smallest blueprint)
scenes/<blueprint>/  one folder per blueprint, with its blueprint.toml
out/               rendered PNGs (git-ignored)
site-renders/      render CLI output and index.json (git-ignored)
docs/              docs site pages (tools/), gen_pages.py (generates blueprints/),
                   hooks.py; mkdocs.yml at the root
site/              built docs site (git-ignored)
.github/actions/   composite actions: setup-blockrender, render-blueprints, build-docs
.github/workflows/ ci.yml (pull request gate, full render, site preview), render.yml (reusable
                   render), docs-deploy.yml (render everything, publish to gh-pages)
```
