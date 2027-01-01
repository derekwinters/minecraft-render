# Composite actions

Reusable steps for rendering styles and building the docs site. The
workflows in `.github/workflows/` are made of these, and any other workflow
(or, later, another repository) can chain them the same way. The full guide,
with the workflows, is `docs/tools/github-actions.md` (Tools > GitHub Actions
on the site).

| Path | Purpose |
|---|---|
| `setup-blockrender` | Python with a pip cache keyed on the requirements files; installs the library requirements and, optionally, the docs toolchain |
| `render-styles` | Runs the render CLI (`python -m blockrender.tools render`), optionally one shard of it, and optionally uploads the render folder as an artifact |
| `merge-renders` | Merges the folders of a sharded render (`python -m blockrender.tools render-merge`) and optionally uploads the merged folder as an artifact |
| `build-docs` | Runs `mkdocs build` (which generates the Styles pages from the manifests and a render folder) and optionally uploads the site as an artifact |

In this repository they are used with a local path after `actions/checkout`:

```yaml
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    with:
      persist-credentials: false
  - uses: ./.github/actions/setup-blockrender
    with:
      docs: 'true'
  - id: render
    uses: ./.github/actions/render-styles
    with:
      styles: all
      clean: 'true'
      artifact-name: style-renders
  - uses: ./.github/actions/build-docs
    with:
      renders: ${{ steps.render.outputs.out }}
```

From another repository, reference them by full commit SHA:
`derekwinters/minecraft-render/.github/actions/render-styles@<sha>`.

All inputs are strings (composite actions have no typed inputs), so booleans
are `'true'` or `'false'`. Inputs reach the shell through environment
variables, never by `${{ }}` substitution inside a script. Third-party
actions are pinned by full commit SHA with the version in a comment;
Dependabot bumps the pins (`.github/dependabot.yml` lists `/.github/actions/*` next to `/`).

## setup-blockrender

Runs `actions/setup-python` with `cache: pip`, then
`pip install -r requirements.txt` (and `-r docs/requirements.txt` when `docs`
is `'true'`). The cache key covers the files that are installed.

| Input | Default | Meaning |
|---|---|---|
| `python-version` | `'3.12'` | Python to install (3.11 or newer: the manifest loader uses `tomllib`) |
| `docs` | `'false'` | `'true'` also installs the docs toolchain (MkDocs and plugins) |
| `requirements` | `requirements.txt` | Library requirements file |
| `docs-requirements` | `docs/requirements.txt` | Docs toolchain requirements file |

| Output | Meaning |
|---|---|
| `python-version` | The Python version installed |
| `cache-hit` | Whether the pip cache was restored |

## render-styles

Runs `python -m blockrender.tools render` (see `docs/tools/render-cli.md`)
and writes the folder with `index.json`, one folder per style and group,
and the scene logs in `_logs/`. `SOURCE_DATE_EPOCH` is set to the commit time
of `HEAD` (unless the caller set it), so `.litematic` exports are
reproducible. A one-line result goes to the job summary.

| Input | Default | Meaning |
|---|---|---|
| `styles` | `all` | Space-separated style slugs, or `all` (`--all`) |
| `modules` | `''` | Space-separated render or module ids (`--module`); empty renders every group |
| `root` | `.` | Folder that holds `scenes/` (`tests/fixtures/styles` for the fixture) |
| `out` | `site-renders` | Output folder, relative to the workspace or absolute |
| `jobs` | `''` | Scenes at once (`--jobs`); empty uses the CPU count |
| `keep-going` | `'false'` | `'true'` runs every scene even after a failure |
| `shard` | `''` | Render only shard `I/N` of the scenes (`--shard`, e.g. `2/4`); empty renders them all |
| `clean` | `'false'` | `'true'` deletes the output folder first |
| `fail-on-error` | `'true'` | Fail the step when the CLI exits non-zero (after the upload); `'false'` only reports it in `status` |
| `artifact-name` | `''` | Upload the output folder as this artifact; empty skips the upload |
| `retention-days` | `'7'` | Days to keep the artifact (`0` uses the repository default) |

| Output | Meaning |
|---|---|
| `out` | Absolute path of the output folder |
| `status` | `ok` (exit 0), `problems` (exit 1: a scene failed, a glob matched nothing or a group was skipped) or `error` (exit 2: usage or manifest error) |
| `exit-code` | Exit code of the render CLI |
| `artifact-id` | ID of the uploaded artifact, empty when nothing was uploaded |

The artifact is uploaded even when the render failed, so the scene logs in
`_logs/` can be downloaded.

## merge-renders

Runs `python -m blockrender.tools render-merge` on every subfolder of
`shards` (one folder per shard of a `render-styles` run with `shard` set, as
`actions/download-artifact` writes several artifacts) and writes the folder
and `index.json` one unsharded render would (see `docs/tools/render-cli.md`).
A one-line result goes to the job summary. `.github/workflows/render.yml`
uses it when its `shards` input is more than 1.

| Input | Default | Meaning |
|---|---|---|
| `shards` | (required) | Folder holding one subfolder per shard |
| `root` | `.` | Folder that holds `scenes/` (the one the shards rendered) |
| `out` | `site-renders` | Merged output folder, relative to the workspace or absolute (replaced) |
| `fail-on-error` | `'true'` | Fail the step when the merge exits non-zero (after the upload) |
| `artifact-name` | `''` | Upload the merged folder as this artifact; empty skips the upload |
| `retention-days` | `'7'` | Days to keep the artifact (`0` uses the repository default) |

| Output | Meaning |
|---|---|
| `out` | Absolute path of the merged folder |
| `status` | `ok` (exit 0), `problems` (exit 1: a scene failed, a glob matched nothing or a group was skipped in a shard) or `error` (exit 2: a shard is missing or does not match) |
| `exit-code` | Exit code of `render-merge` |
| `artifact-id` | ID of the uploaded artifact, empty when nothing was uploaded |

## build-docs

Runs `mkdocs build` with `BLOCKRENDER_RENDERS` (and `BLOCKRENDER_SITE_ROOT`
when `root` is set) pointing at absolute paths, so the Styles pages are
generated from the manifests and the render folder (see
`docs/tools/site-pages.md`). Without an `index.json` the pages still build,
each with a "not rendered yet" note. The renders the pages show are
converted to lossless WebP during the build, on every core (site-pages.md,
S14). `DISABLE_MKDOCS_2_WARNING` and
`NO_MKDOCS_2_WARNING` are set to keep the MkDocs 2.0 notices out of the log.
Run `setup-blockrender` with `docs: 'true'` first.

| Input | Default | Meaning |
|---|---|---|
| `renders` | `site-renders` | Render CLI output folder (with `index.json`) |
| `root` | `''` | Folder that holds `scenes/`; empty uses the repository root |
| `strict` | `'true'` | `'true'` runs `mkdocs build --strict` |
| `config-file` | `mkdocs.yml` | MkDocs configuration file |
| `site-dir` | `site` | Where the site is written |
| `artifact-name` | `''` | Upload the site as this artifact; empty skips the upload |
| `retention-days` | `'7'` | Days to keep the artifact (`0` uses the repository default) |

| Output | Meaning |
|---|---|
| `site-dir` | Absolute path of the built site |
| `artifact-id` | ID of the uploaded artifact, empty when nothing was uploaded |
