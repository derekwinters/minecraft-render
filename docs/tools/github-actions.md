# GitHub Actions

The tools on the other pages run in GitHub Actions as four reusable
composite actions (under `.github/actions/`) and three workflows (under
`.github/workflows/`). Each workflow is a short chain of the actions, so a
new workflow, or later another repository, reuses the same steps.

## Workflows

| Workflow | Runs on | What it does |
|---|---|---|
| `ci.yml` | every pull request (any base branch, so stacked PRs too) and pushes to `main` | The pull request gate (below), including a full render and a site preview; on `main` only the quick jobs run |
| `render.yml` | `workflow_call` from another workflow, or by hand (`workflow_dispatch`, Actions tab > Render styles > Run workflow) | Checkout, `setup-blockrender`, `render-styles`, upload the render folder as an artifact; optionally split across several runners and merged ([below](#render-workflow-renderyml)) |
| `docs-deploy.yml` | every push to `main`, or by hand (Actions tab > Deploy docs > Run workflow) | Renders every style, builds this site and publishes it to the `gh-pages` branch ([below](#deploy-workflow-docs-deployyml)) |

All three run with `permissions: contents: read`; only the deploy's publish
job gets `contents: write`. `ci.yml` cancels an older run on the same branch
when a new commit arrives; deploys never cancel each other.

### CI jobs (`ci.yml`)

| Job | Checks |
|---|---|
| Unit tests | `python -m unittest discover -s tests` with the docs toolchain installed, so the end-to-end site test runs too |
| Style manifests | `python -m blockrender.style check` on the repository and on the fixture root, then `python -m blockrender.tools site-check`, the docs site's consistency check ([Site pages](site-pages.md#consistency-check)) |
| Render smoke test | Calls `render.yml` on the fixture style (`tests/fixtures/styles`) and uploads `fixture-renders` |
| Render every style | Pull requests only. Calls `render.yml` on every real style with `shards: 4` (jobs *Render shard 1 of 4* to *4 of 4*, then *Render*, which merges them) and uploads `style-renders`, so a scene or library change that breaks any render fails the PR |
| Docs build (strict) and site preview | Pull requests only. Downloads `style-renders`, builds the real site with `--strict` and uploads it as the `site-preview` artifact (kept 7 days) |
| Docs build from fixture renders | Downloads `fixture-renders` and builds the site from the fixture style and its renders with `--strict` |
| Docs site includes every render | Pull requests only. Downloads `style-renders` and runs `python -m blockrender.tools site-coverage --github`: fails when a scene of a style writes an image under `out/` that no `outputs` glob in its `style.toml` lists (so it would never appear on the site). Each missing render is printed with its scene, style and the fix, annotated on the `style.toml` and listed in the job summary ([Render CLI](render-cli.md#every-render-on-the-site-site-coverage)) |

The full render and site build run on every pull request, with no path
filter: a check that is sometimes skipped is harder to require than one
that always runs. The render is split across four runners so it takes
about a quarter of the time; the check to require for it is *Render every
style / Render*, the merge, which fails when any shard failed. They do not
run again on the push to `main` after a merge: the
[deploy workflow](#deploy-workflow-docs-deployyml) renders that commit
anyway and refuses to publish if any render fails, so each merge renders
every style once, not twice. On `main`, `ci.yml` runs the unit tests, the
style manifests, the render smoke test and the fixture docs build.

To look at a pull request's site: open the CI run's summary page, download
`site-preview` under Artifacts, unzip it and serve the folder
(`python -m http.server -d site-preview`, then open `localhost:8000`). The
pages use absolute links from `site_url`, so open them through a server
rather than as files.

### Deploy workflow (`docs-deploy.yml`)

Every push to `main` re-renders **every** style with the tools on that
commit, builds the site and replaces the published one. There is no path
filter and no render cache, so an improvement to a render tool, a texture or
a shape regenerates every picture on the site on the next merge. Renders are
never committed to `main`.

| Job | Permissions | What it does |
|---|---|---|
| Render every style | `contents: read` | `render.yml` with `styles: all`, `shards: 4`, one scene per runner core, `keep-going: false`; uploads `deploy-renders` |
| Build site (strict) | `contents: read` | `build-docs` with `--strict` on those renders; uploads `deploy-site` |
| Publish to gh-pages | `contents: write` | Downloads `deploy-site` and runs `ghp-import --no-jekyll --no-history --force --push --branch gh-pages` as `github-actions[bot]` |

- A render failure in any shard or a strict build warning fails the run
  before the publish job, so the live site is never replaced by a
  half-rendered one.
  The render logs are in the `deploy-renders` artifact (`_logs/`).
- `gh-pages` holds one commit, replaced on every deploy (`--no-history`), so
  re-rendered pictures (WebP on the site) do not pile up in the repository's history. The commit
  message names the `main` commit and the run. A `.nojekyll` file is always
  included, so Pages serves the folder as built.
- `concurrency: pages` with `cancel-in-progress: false`: deploys queue and
  never stop half-way through a push.
- The publish job installs only `ghp-import`, at the version pinned in
  `docs/requirements.txt`, and runs nothing from the site build.

#### Re-rendering everything by hand

Actions tab > **Deploy docs** > **Run workflow**, pick `main`, optionally
fill in `reason` (it goes into the `gh-pages` commit message) and run. Every
run is already a clean, full re-render, so there is no "force" option. The
same from a terminal:

```
gh workflow run docs-deploy.yml --ref main -f reason="new stone textures"
```

To render without publishing (for example a branch, or a few styles),
run **Render styles** (`render.yml`) instead and download its artifact.

#### GitHub Pages setup

One-time, in the repository settings: **Settings > Pages > Build and
deployment > Source: Deploy from a branch**, branch **`gh-pages`**, folder
**`/ (root)`**. The branch exists after the first deploy run; run the
workflow by hand once if Pages does not offer it yet. The site's address is
`site_url` in `mkdocs.yml`.

The repository is private, and Pages for a private repository needs a
GitHub plan that supports it (Pro, Team or Enterprise). On Enterprise Cloud
a private site can also be limited to people with read access, and may get a
different address than `site_url`; if so, update `site_url`.

### Render workflow (`render.yml`)

Inputs mirror the `render-styles` action: `styles` (`all`),
`modules`, `root` (`.`), `out` (`site-renders`), `jobs`, `keep-going`
(boolean), `fail-on-error` (boolean, `true`), `artifact-name`
(`style-renders`), `retention-days` (`7`), plus `shards` (`1`),
`python-version` (`'3.12'`) and `ref` (empty: the triggering ref). The output
folder is always cleaned first. Outputs: `status`, `exit-code` and
`artifact-name`.

With `shards: 1` the *Render* job renders everything. With `shards: N` (2 to
8) a matrix job *Render shard I of N* renders each shard on its own runner
(`render --shard I/N`, [Render CLI](render-cli.md#sharded-renders-render-merge-render-timings))
and uploads it as `<artifact-name>-shard-<I>`, kept one day; the *Render* job
then downloads them, merges them with `merge-renders` and uploads the merged
folder as `artifact-name`, with the same outputs. Callers see no difference
beyond the extra jobs:

- The shards are balanced by the scene times in `scenes/render-timings.json`;
  update it with `render-timings` when scenes are added or change a lot.
- Every shard runs to the end (`fail-fast: false`), like one runner, so the
  merge reports every failure. *Render* runs even when a shard failed, fails
  when any shard failed or is missing, and still uploads the merged folder
  with the logs; it is skipped only when the run is cancelled.
- Each shard costs a runner start, checkout and setup (well under a
  minute), and the merge adds a download, a merge and an upload.

```yaml
jobs:
  render:
    uses: ./.github/workflows/render.yml
    with:
      styles: greymantle dwarven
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

### `render-styles`

Runs the [Render CLI](render-cli.md). Sets `SOURCE_DATE_EPOCH` to the
commit time of `HEAD` unless the caller set it, so `.litematic` exports are
byte-identical between runs of the same commit. Writes a one-line result to
the job summary. The artifact is uploaded even when the render failed, so the
scene logs in `_logs/` can be downloaded; the step fails afterwards when
`fail-on-error` is `'true'`.

| Input | Default | Meaning |
|---|---|---|
| `styles` | `all` | Space-separated style slugs, or `all` |
| `modules` | `''` | Space-separated render or module ids; empty renders every group |
| `root` | `.` | Folder that holds `scenes/` |
| `out` | `site-renders` | Output folder |
| `jobs` | `''` | Scenes at once; empty uses the CPU count |
| `keep-going` | `'false'` | Run every scene even after a failure |
| `shard` | `''` | Render only this shard, `I/N` (`--shard`); empty renders every scene |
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

### `merge-renders`

Runs `python -m blockrender.tools render-merge` on every subfolder of
`shards` (one per shard, as `download-artifact` writes several artifacts)
into `out`, writes a one-line result to the job summary, uploads the merged
folder even when the merge reported problems and then fails when
`fail-on-error` is `'true'`.

| Input | Default | Meaning |
|---|---|---|
| `shards` | | Folder with one subfolder per shard |
| `root` | `.` | Folder that holds `scenes/` (the one the shards rendered) |
| `out` | `site-renders` | Merged output folder (replaced) |
| `fail-on-error` | `'true'` | Fail the step when the merge exits non-zero |
| `artifact-name` | `''` | Upload the merged folder as this artifact; empty skips it |
| `retention-days` | `'7'` | Days to keep the artifact (`0`: repository default) |

Outputs: `out`, `status` (`ok`, `problems` or `error`, as `render-styles`),
`exit-code`, `artifact-id`.

### `build-docs`

Runs `mkdocs build`, which generates the Styles pages from the manifests
and a render folder ([Site pages](site-pages.md)). `renders` and `root` are
passed as absolute `BLOCKRENDER_RENDERS` and `BLOCKRENDER_SITE_ROOT`.
Without an `index.json` the pages still build, with a "not rendered yet"
note. The renders the pages show are converted from PNG to lossless WebP
during the build, on every core of the runner (Site pages, S14); on the 4-core
runner a full site's renders add about 9 minutes to the step, so the jobs that build the site (the deploy workflow's *Build site* and CI's docs build) have a 30-minute timeout. The MkDocs 2.0 notices are silenced with `DISABLE_MKDOCS_2_WARNING`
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
python -m blockrender.style check                         # every style.toml
python -m blockrender.tools render --root tests/fixtures/styles --all --out /tmp/fixture-renders
BLOCKRENDER_SITE_ROOT=tests/fixtures/styles BLOCKRENDER_RENDERS=/tmp/fixture-renders \
    mkdocs build --strict --site-dir /tmp/fixture-site        # site from the fixture
python -m blockrender.tools render --all                      # every style into site-renders/
python -m blockrender.tools render --all --shard 1/4 --out /tmp/s1   # one shard, as CI
python -m blockrender.tools render-merge /tmp/s1 /tmp/s2 /tmp/s3 /tmp/s4 --out site-renders
python -m blockrender.tools site-coverage                     # every render is on the site
mkdocs build --strict                                         # the real site
```

The publish step can be rehearsed against a throwaway repository, never the
real `origin`:

```
git init --bare /tmp/pages.git
git clone . /tmp/pages-work && cd /tmp/pages-work
git remote set-url origin /tmp/pages.git
ghp-import --no-jekyll --no-history --force --push --branch gh-pages \
    --message "Deploy test" /path/to/minecraft-render/site
git --git-dir /tmp/pages.git ls-tree gh-pages --name-only
```
