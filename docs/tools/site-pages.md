# Site pages (`blockrender.tools.site`)

The Blueprints section of this site is generated when the site is built.
Nobody writes a page for a blueprint or a module: the generator reads every
`blueprint.toml` ([Blueprint manifest](blueprint-manifest.md)) and the
`index.json` the [Render CLI](render-cli.md) writes, and produces the pages,
the navigation and copies of every render and export.

```
python -m blockrender.tools render --all   # renders into site-renders/
mkdocs build --strict                      # pages + site
```

`mkdocs build` runs `docs/gen_pages.py` through the `mkdocs-gen-files`
plugin; that script only calls `blockrender.tools.site`. The pages can also be
written to a folder without MkDocs, to look at the Markdown:

```
python -m blockrender.tools site --out /tmp/pages [--root DIR] [--renders DIR]
```

## Inputs

| Variable | Default | Meaning |
|---|---|---|
| `BLOCKRENDER_SITE_ROOT` | the repo root | The folder that holds `scenes/` (tests point it at `tests/fixtures/blueprints`). |
| `BLOCKRENDER_RENDERS` | `<root>/site-renders` | The Render CLI's output folder, with `index.json`. Relative paths are taken from the current directory. |

The `site` command takes the same values as `--root` and `--renders`.

## Requirements

- S1. **Manifests drive the pages.** Every blueprint found under the root
  gets an overview page and every `[[module]]` a module page, in manifest
  order (blueprints by `order`, then slug). Titles and summaries come from the
  manifests. Adding a module to a manifest adds its page and nav entry with no
  other change.
- S2. **Renders fill the pages.** Images, heroes, captions, exports, status
  and provenance come from `index.json`. A blueprint or group with no entry in
  the index (or no `index.json` at all) still gets its page, with a note that
  it has not been rendered yet, so `mkdocs build --strict` passes in pull
  request CI without a full render.
- S3. **Layout.** Pages and files go under `blueprints/`:

    | Docs path | What |
    |---|---|
    | `blueprints/index.md` | Blueprints index: a card per blueprint (hero, title, summary, module count) |
    | `blueprints/SUMMARY.md` | Navigation for `mkdocs-literate-nav` |
    | `blueprints/<blueprint>/index.md` | Blueprint overview |
    | `blueprints/<blueprint>/<module>/index.md` | Module page |
    | `blueprints/<path in index.json>` | Every image and export the pages use, copied (never linked) |

    Every page is an `index.md`, so a page's images sit next to it and the
    relative paths work with and without `use_directory_urls`.

- S4. **Navigation.** Blueprints > *Blueprint title* > Overview, then one
  entry per module, in manifest order. The Blueprints index is the section's
  index page.
- S5. **Overview page.** Title, summary, the hero render, the blueprint's
  README prose (`readme`, default `README.md`), a wide gallery per full
  render (`[[render]]`) with captions, and a card grid of the modules (hero,
  title, summary, variant count) linking to the module pages.
- S6. **Module page.** Every module page has the same sections in the same
  order, specified in [Module page layout](module-page.md): title and
  summary, hero, Views, Plans, Sections and cutaways, Layer-by-layer build
  (the images sorted by their kind), Variants (one tab per variant),
  Downloads, 3D viewer, Notes (the module's `readme`) and the provenance
  footer. A section with nothing to show keeps its heading and says
  *Not yet available: ...* in one line. The viewer goes where its export
  is: a module-level viewer under the `## 3D viewer` heading, a variant's
  viewer inside that variant's tab under a **3D viewer (layer by layer)**
  label after its downloads (a label, not a heading, so the table of
  contents does not list it once per tab). The iframe loads lazily, so a
  viewer in a tab that is hidden at load only loads when its tab is opened,
  and it fits itself to the tab when shown.
- S7. **Prose.** A README's first `# heading` is dropped (the page has its own
  title); on a module page its other headings move one level down, under
  *Notes*. Relative links in it point at the file in the repository
  (`<repo_url>/blob/main/<blueprint dir>/<link>`) when `repo_url` is set, so
  they never break the strict build.
- S8. **Problems are shown.** A group or variant whose status is `failed` or
  `incomplete` gets a warning box listing its problems; the pages still build.
- S9. **Provenance footer.** Every overview and module page ends with
  "Rendered from commit `<short sha>` · blockrender `<short hash>`" from the
  index entries the page shows (several commits are listed when groups were
  rendered at different commits; `+ local changes` when the render ran on a
  dirty work tree).
- S10. **Deterministic.** The same manifests and index give byte-identical
  pages.
- S11. **Manifest errors fail the build.** An invalid manifest raises the
  loader's `ManifestError`, so a broken manifest never deploys a site with a
  blueprint silently missing.

## Python API

```python
from blockrender.tools import site

pages = site.generate(root=None, renders=None, repo_url=None, directory_urls=True)
pages.files      # {docs path: str} Markdown pages and SUMMARY.md
pages.copies     # {docs path: absolute source path} images and exports to copy
pages.write(out_dir)   # write both into a folder
```
