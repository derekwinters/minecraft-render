# GitHub Actions

The tools on the other pages run in GitHub Actions as three reusable
composite actions (under `.github/actions/`) and two workflows (under
`.github/workflows/`). Each workflow is a short chain of the actions, so a
new workflow, or later another repository, reuses the same steps.

!!! note "Deploy workflow"
    The workflow that renders every blueprint on each push to `main` and
    publishes this site to GitHub Pages arrives in #36. It chains the same
    pieces: the `render.yml` workflow, then `build-docs` on its artifact,
    then a push of the site folder to the `gh-pages` branch.

## Workflows

| Workflow | Runs on | What it does |
|---|---|---|
| `ci.yml` | every pull request (any base branch, so stacked PRs too) and pushes to `main` | The pull request gate (below) |
| `render.yml` | `workflow_call` from another workflow, or by hand (`workflow_dispatch`, Actions tab > Render blueprints > Run workflow) | Checkout, `setup-blockrender`, `render-blueprints`, upload the render folder as an artifact |

Both run with `permissions: contents: read`. `ci.yml` cancels an older run on
the same branch when a new commit arrives.

### CI jobs (`ci.yml`)

| Job | Checks |
|---|---|
| Unit tests | `python -m unittest discover -s tests` with the docs toolchain installed, so the end-to-end site test runs too |
| Blueprint manifests | `python -m blockrender.blueprint check` on the repository and on the fixture root |
| Render smoke test | Calls `render.yml` on the fixture blueprint (`tests/fixtures/blueprints`) and uploads `fixture-renders` |
| Render smoke test (examples) | Calls `render.yml` on the repository's `examples` blueprint (`scenes/examples/`, seconds) and uploads `example-renders`, so a library change that breaks a real scene fails the PR |
| Docs build (strict) | `mkdocs build --strict` of the real site, without renders (every blueprint page shows "not rendered yet") |
| Docs build from fixture renders | Downloads `fixture-renders` and builds the site from the fixture blueprint and its renders with `--strict`: the same chain the deploy workflow uses |

### Render workflow (`render.yml`)

Inputs mirror the `render-blueprints` action: `blueprints` (`all`),
`modules`, `root` (`.`), `out` (`site-renders`), `jobs`, `keep-going`
(boolean), `fail-on-error` (boolean, `true`), `artifact-name`
(`blueprint-renders`), `retention-days` (`7`), plus `python-version`
(`'3.12'`) and `ref` (empty: the triggering ref). The output folder is always
cleaned first. Outputs: `status`, `exit-code` and `artifact-name`.

```yaml
jobs:
  render:
    uses: ./.github/workflows/render.yml
    with:
      blueprints: modular-castle cliff-dock
      keep-going: true

  site:
    needs: render
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: ./.github/actions/setup-blockrender
        with:
          docs: 'true'
      - uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2
        with:
          name: ${{ needs.render.outputs.artifact-name }}
          path: ${{ runner.temp }}/renders
      - uses: ./.github/actions/build-docs
        with:
          renders: ${{ runner.temp }}/renders
```

## Actions

All inputs are strings, so booleans are `'true'` or `'false'`. Inputs reach
the shell through environment variables, never by `${{ }}` substitution
inside a script.

### `setup-blockrender`

Python with a pip cache keyed on the files it installs, then
`pip install -r requirements.txt` (and `docs/requirements.txt` with
`docs: 'true'`).

| Input | Default | Meaning |
|---|---|---|
| `python-version` | `'3.12'` | Python to install (3.11 or newer: the manifest loader uses `tomllib`) |
| `docs` | `'false'` | `'true'` also installs the docs toolchain |
| `requirements` | `requirements.txt` | Library requirements file |
| `docs-requirements` | `docs/requirements.txt` | Docs toolchain requirements file |

Outputs: `python-version`, `cache-hit`.

### `render-blueprints`

Runs the [Render CLI](render-cli.md). Sets `SOURCE_DATE_EPOCH` to the
commit time of `HEAD` unless the caller set it, so `.litematic` exports are
byte-identical between runs of the same commit. Writes a one-line result to
the job summary. The artifact is uploaded even when the render failed, so the
scene logs in `_logs/` can be downloaded; the step fails afterwards when
`fail-on-error` is `'true'`.

| Input | Default | Meaning |
|---|---|---|
| `blueprints` | `all` | Space-separated blueprint slugs, or `all` |
| `modules` | `''` | Space-separated render or module ids; empty renders every group |
| `root` | `.` | Folder that holds `scenes/` |
| `out` | `site-renders` | Output folder |
| `jobs` | `''` | Scenes at once; empty uses the CPU count |
| `keep-going` | `'false'` | Run every scene even after a failure |
| `clean` | `'false'` | Delete the output folder first |
| `fail-on-error` | `'true'` | Fail the step when the CLI exits non-zero |
| `artifact-name` | `''` | Upload the output folder as this artifact; empty skips it |
| `retention-days` | `'7'` | Days to keep the artifact (`0`: repository default) |

| Output | Meaning |
|---|---|
| `out` | Absolute path of the output folder |
| `status` | `ok` (exit 0), `problems` (exit 1) or `error` (exit 2), see the CLI's exit status |
| `exit-code` | Exit code of the render CLI |
| `artifact-id` | ID of the uploaded artifact |

### `build-docs`

Runs `mkdocs build`, which generates the Blueprints pages from the manifests
and a render folder ([Site pages](site-pages.md)). `renders` and `root` are
passed as absolute `BLOCKRENDER_RENDERS` and `BLOCKRENDER_SITE_ROOT`.
Without an `index.json` the pages still build, with a "not rendered yet"
note. The MkDocs 2.0 notices are silenced with `DISABLE_MKDOCS_2_WARNING`
and `NO_MKDOCS_2_WARNING`. Needs `setup-blockrender` with `docs: 'true'`.

| Input | Default | Meaning |
|---|---|---|
| `renders` | `site-renders` | Render CLI output folder |
| `root` | `''` | Folder that holds `scenes/`; empty uses the repository root |
| `strict` | `'true'` | Run with `--strict` |
| `config-file` | `mkdocs.yml` | MkDocs configuration file |
| `site-dir` | `site` | Where the site is written |
| `artifact-name` | `''` | Upload the site as this artifact; empty skips it |
| `retention-days` | `'7'` | Days to keep the artifact |

Outputs: `site-dir` (absolute path), `artifact-id`.

## Pins and updates

Third-party actions are pinned by full commit SHA with the version in a
comment (`actions/checkout`, `actions/setup-python`,
`actions/upload-artifact`, `actions/download-artifact`). Dependabot bumps
them weekly, in the workflows and in each composite action.

The workflows are checked with
[actionlint](https://github.com/rhysd/actionlint) (with shellcheck
installed, so the `run:` scripts are linted too):

```
actionlint
```

## Running the same steps locally

```
python -m unittest discover -s tests                          # unit tests
python -m blockrender.blueprint check                         # every blueprint.toml
python -m blockrender.tools render --root tests/fixtures/blueprints --all --out /tmp/fixture-renders
BLOCKRENDER_SITE_ROOT=tests/fixtures/blueprints BLOCKRENDER_RENDERS=/tmp/fixture-renders \
    mkdocs build --strict --site-dir /tmp/fixture-site        # site from the fixture
python -m blockrender.tools render --all                      # every blueprint into site-renders/
mkdocs build --strict                                         # the real site
```
