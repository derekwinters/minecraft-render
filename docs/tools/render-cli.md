# Render CLI (`python -m blockrender.tools render`)

One command renders styles from their manifests
([style-manifest.md](style-manifest.md)) and collects the images and
3D exports into a fixed folder layout with an `index.json`. The docs site and
the CI workflows read only that layout, so this is the tool they wrap.

```
python -m blockrender.tools render --all                       # every style
python -m blockrender.tools render --style greymantle          # one style
python -m blockrender.tools render --style greymantle --module logging-hut
python -m blockrender.tools render --style jarngard            # one city
python -m blockrender.tools render --all --jobs 4 --out site-renders --keep-going
python -m blockrender.tools render --root tests/fixtures/styles --all --out /tmp/r
python -m blockrender.tools render --all --shard 2/4 --out /tmp/s2   # one quarter of the scenes
python -m blockrender.tools render-merge /tmp/s1 /tmp/s2 /tmp/s3 /tmp/s4 --out site-renders
```

`python -m blockrender <scene.py>` is unchanged; this CLI is an addition.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--all` | | Render every style and city (`scenes/*/style.toml`). |
| `--style SLUG` | | Render this style or city; repeat for several. |
| `--module ID` | all | Only these render or module ids (repeatable) in the selected styles. Variants come with their module. |
| `--jobs N` | CPU count | Scenes run at the same time. `--jobs 1` runs them one after another. |
| `--out DIR` | `<root>/site-renders` | Output folder (git-ignored by default). Relative to the current directory when given. |
| `--root DIR` | the repo root | The folder that holds `scenes/` (tests use the fixture root). |
| `--keep-going` | off | Run every scene even after one fails. |
| `--clean` | off | Delete the whole output folder first, so nothing from an earlier run is kept. |
| `--shard I/N` | all | Run only shard `I` of `N` (1-based) of the selected scenes, for rendering on several machines at once; merge the `N` folders with `render-merge` (R13). |
| `--timings FILE` | `<root>/scenes/render-timings.json` | Scene times that shards are balanced with and scenes are started in (R3, R13). A missing file is fine. |

One of `--all` or `--style` is required.

## Requirements

- R1. **Each scene runs once.** The scenes of the selected groups are
  de-duplicated across all styles by (path, args, env), so a scene shared
  by a whole-style render and several modules runs once.
- R2. **Same contract as `python -m blockrender`.** A scene runs in its own
  Python process with the root as working directory, `out/` created, the repo
  on `PYTHONPATH`, `sys.argv = [scene, *args]` and the manifest's `env` added
  to the environment. `OUT` is removed from the inherited environment (scenes
  read it as their output folder); only the manifest's `env` can set it. A crash in one scene does not stop the others.
- R3. **Parallel.** Up to `--jobs` scenes run at once, started longest first
  by the timings file (R13; scene order when it has no times), so the slowest
  scenes do not start last. Files are collected only after every scene has
  finished, so a parallel and a serial run give the same files and the same
  `index.json` (apart from the times of R14).
- R4. **Logs.** Each scene's stdout and stderr go to
  `<out>/_logs/<scene path with / as __>.log` (plus a short hash when the
  scene has args or env). The log starts with the command line and ends with
  the exit code.
- R5. **Fresh files only.** Before running, the tool records the modification
  time of every file under `<root>/out/`. Only files that are new or changed
  after that count as outputs of this run. A file left by an earlier run that
  matches a glob is ignored (and reported as stale), so a scene that stopped
  writing a file is caught.
- R6. **Layout.** For each selected group the folder `<out>/<style>/<id>/`
  is deleted and refilled with the files its `outputs` and `exports` globs
  matched; a variant's files go to `<out>/<style>/<module>/<variant>/`.
  Files are copied flat by base name (an `.obj` and its `.mtl` stay side by
  side). Two matched files with the same base name in one folder is a problem.
- R7. **Missing outputs and failures are reported per module.** A failed scene
  (non-zero exit) marks every group that uses it `failed`. An `outputs` or
  `exports` glob that matched no fresh file marks the group (or variant)
  `incomplete`. Each problem is listed under its group in the summary and in
  `index.json`. Files that were found are still collected.
- R8. **Stopping early.** Without `--keep-going`, no new scene starts after
  the first failure (running scenes finish). Groups whose scenes never ran are
  `skipped`: their folders and earlier `index.json` entries are left alone.
- R9. **Duplicate claims warn.** A file matched by more than one group or
  variant is a warning (globs should not overlap). When the claimants are
  rendered by different scenes the warning says so: two scenes writing one
  file at the same time can clobber each other.
- R10. **Exit status.** `0` when every selected scene succeeded and every glob
  matched; `1` when any scene failed, any glob matched nothing or anything was
  skipped; `2` for usage or manifest errors (nothing is rendered).
- R11. **Incremental index.** `index.json` lists every style that has a
  manifest now. Groups rendered in this run get fresh entries; groups rendered
  by an earlier run into the same `--out` (and whose folder still exists) keep
  their earlier entry, with the commit and library hash that produced them.
  Styles and groups that no longer exist in the manifests are dropped
  (and so are their folders). `--clean` starts from nothing.
- R12. **Unlisted renders are recorded.** After the run, every fresh image
  under `<root>/out/` (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`) that no
  `outputs` glob of any render, module or variant in any manifest matches is
  *unlisted*: it is never copied, so it can never be on the docs site. Each
  one is recorded in `index.json` under `render_check.unlisted`, with the
  scenes that wrote it, their style and the groups that use those scenes,
  and is printed as an `unlisted:` warning. Images under a folder or with a
  file name starting with `_` (`out/_tiles/a.png`) are *scratch*
  (intermediate tiles pasted into a sheet), not renders; they are listed under
  `render_check.scratch` and need no manifest entry. To name the writer, each
  scene process records every path it saves through Pillow
  (`BLOCKRENDER_WRITES`, set by the CLI and removed from the inherited
  environment). Unlisted renders do not change the exit status (R10); the
  `site-coverage` command below fails on them.

- R13. **Shards.** `--shard I/N` splits the selected scenes into `N` shards
  and runs only shard `I`, so `N` machines can render one selection at once.
  The split is a pure function of the selected scenes and the timings file,
  so every shard computes the same one:
  - Scenes that must run together form one unit: the scenes of one group
    (its files are collected together) and the scenes whose paths match one
    entry of the timings file's `together` list (scenes that share an on-disk
    cache, such as a city built once and read by several scenes).
  - Each unit's expected time is the sum of its scenes' `seconds` in the
    timings file; a scene missing from it counts as the median of the file
    (1 second when the file is empty or missing).
  - Units are taken longest first, each onto the shard with the least
    expected time so far (the lowest-numbered on a tie).

  A shard writes its folder like any run, with only its groups, and an
  `index.json` whose `render_check.selection` is `shard` (so `site-coverage`
  refuses it) and whose extra `shard` entry records the split, the groups it
  rendered, their warnings and the writers of unlisted images.
  `render-merge` (below) combines the `N` folders into the folder and
  `index.json` one unsharded run would write.
  Groups on different shards must not collect the same file: a glob that
  matches a file another group's scene writes finds nothing on a shard
  without that scene. Such overlaps are already a duplicate claim warning
  (R9).
- R14. **Times.** Each scene's wall time in seconds is recorded in
  `render_check.scene_seconds` (by scene name, see the timings file below)
  and the whole run's in `render_check.wall_seconds`; these are the only
  parts of `index.json` that differ between two runs of the same scenes.

## `index.json`

Paths are relative to the output folder with `/` separators. Titles,
summaries and order always come from the current manifests.

```json
{
  "schema": 1,
  "commit": "b8fee90...",
  "dirty": false,
  "blockrender_hash": "sha256:4c1f...",
  "warnings": ["..."],
  "render_check": {
    "selection": "all",
    "scenes_run": 2, "scenes_failed": 0, "scenes_skipped": 0,
    "unlisted": [
      {"source": "out/fixture_yard_back.png", "scenes": ["scenes/fixture-tiny/yard.py"],
       "styles": ["fixture-tiny"], "groups": ["fixture-tiny/yard", "fixture-tiny/stone-hut"]}
    ],
    "scratch": ["out/_tiles/a.png"],
    "scene_seconds": {"scenes/fixture-tiny/yard.py": 1.52, "scenes/fixture-town/street.py": 0.97},
    "wall_seconds": 2.1
  },
  "styles": [
    {
      "slug": "fixture-tiny",
      "kind": "style",
      "style": null,
      "title": "Fixture: tiny yard",
      "summary": "...",
      "order": 900,
      "dir": "scenes/fixture-tiny",
      "readme": "scenes/fixture-tiny/README.md",
      "hero": "fixture-tiny/yard/fixture_yard_iso.png",
      "renders": [ GROUP, ... ],
      "modules": [ GROUP, ... ]
    },
    { "slug": "fixture-town", "kind": "city", "style": "fixture-tiny", ... }
  ]
}
```

Cities ([Style manifest](style-manifest.md#cities)) are rendered like styles
and listed in the same `styles` array: `kind` is `"style"` or `"city"`, and
`style` is a city's style slug (`null` for a style). `--style` takes a city
slug too.

A `GROUP` (render or module):

```json
{
  "kind": "module",
  "id": "wood-hut",
  "title": "Wood hut",
  "summary": "...",
  "readme": "scenes/fixture-tiny/WOOD_HUT.md",
  "status": "ok",
  "problems": [],
  "commit": "b8fee90...",
  "blockrender_hash": "sha256:4c1f...",
  "scenes": ["scenes/fixture-tiny/wood_hut.py --all"],
  "logs": ["_logs/scenes__fixture-tiny__wood_hut.py-1a2b3c4d.log"],
  "hero": "fixture-tiny/wood-hut/fixture_wood_hut_oak_iso.png",
  "images": [
    {"path": "fixture-tiny/wood-hut/fixture_wood_hut_oak_iso.png",
     "file": "fixture_wood_hut_oak_iso.png", "source": "out/fixture_wood_hut_oak_iso.png",
     "view": "iso", "caption": "iso", "kind": "view", "width": 1600, "height": 1200}
  ],
  "exports": [
    {"path": "fixture-tiny/wood-hut/wood_hut.litematic", "file": "wood_hut.litematic",
     "source": "out/fixture_wood_hut/wood_hut.litematic",
     "caption": "Litematica schematic", "bytes": 1234}
  ],
  "variants": [
    {"id": "spruce", "title": "Spruce", "summary": "...", "status": "ok", "problems": [],
     "hero": "...", "images": [...], "exports": [...]}
  ]
}
```

- `status` is `ok`, `incomplete` (a glob matched nothing), `failed` (a scene
  failed) or `skipped` (only when no earlier entry exists).
- `scenes` lists the group's scenes as `path args...`; `logs` the matching log
  files of the run that produced the entry.
- `commit` is `git rev-parse HEAD` of the root (`null` outside git) and
  `dirty` is true when the work tree had uncommitted changes.
  `blockrender_hash` is a SHA-256 over the relative path and bytes of every
  file in `blockrender/` (`__pycache__` and `*.pyc` excluded), so the site can
  show which library version drew each render.
- **Images** are the files matched by `outputs`; `width` and `height` are read
  with Pillow (`null` when the file is not an image). **Exports** are the
  files matched by `exports`, with their size in `bytes`.
- **View and caption.** `view` is derived from the file name: the base name
  without extension, minus the glob's literal prefix (`logging_hut_*.png`
  gives `plan basement` for `logging_hut_plan_basement.png`). For a glob
  without wildcards the prefix is the part up to and including the group id
  (`ward_plan.png` in group `ward` gives `plan`), else the whole name.
  Underscores become spaces. `caption` is the manifest's caption when the
  output entry has one, else the view. Exports get a `caption` the same way
  (no `view`). `kind` (`view`, `plan`, `section` or `layer`) is the output
  entry's `kind`, else inferred from the file name; the module page puts each
  image in the section of its kind ([Module page layout](module-page.md#image-kinds)).
- **Heroes.** A group's or variant's `hero` is the first image whose file
  name matches the manifest's `hero` (a name or pattern), else its first
  image. The style's `hero` resolves `"<id>/<name>"` the same way in that
  group, else it is the first image of the first whole-style render (or, with
  none, of the first module). A `hero` that
  matches no image is a warning and falls back to the first image.
- `warnings` lists duplicate claims, stale files, heroes that matched
  nothing and unlisted renders.
- `render_check` describes this run only (R12): `selection` is `all`, or
  `partial` when `--style` or `--module` limited it, or `shard` for one shard
  (R13); `unlisted` and `scratch` are sorted by path. `scene_seconds` maps
  each scene that ran (`path args...`, plus `[NAME=value]` for a manifest
  `env`) to its wall time and `wall_seconds` is the run's (R14).
- `shard` is only in the `index.json` of one shard (R13), for `render-merge`. An unlisted image that was not saved through
  Pillow has empty `scenes`, `styles` and `groups`.

## Sharded renders (`render-merge`, `render-timings`)

CI renders every style on four runners at once ([GitHub Actions](github-actions.md)):
each runs one shard, and a last job merges them.

```
python -m blockrender.tools render --all --clean --shard 1/4 --out /tmp/s1   # ... up to 4/4
python -m blockrender.tools render-merge /tmp/s1 /tmp/s2 /tmp/s3 /tmp/s4 --out site-renders
python -m blockrender.tools site-coverage --renders site-renders
```

`render-merge SHARD_DIR... --out DIR [--root DIR] [--clean]` takes the
folders of all `N` shards of one selection, rendered from one commit, and
writes `DIR` (which must be empty, or use `--clean`) with every group's
folder, every scene log and the `index.json` an unsharded run of the same
selection would write into an empty folder: the same groups, statuses,
problems, warnings (duplicate claims across shards included) and
`render_check`, with `selection` `all` when the shards covered every style.
Only the times (R14) differ; `wall_seconds` is the slowest shard's. The
summary prints each shard's wall time.

| Exit | Meaning |
|---|---|
| `0` | Every scene of every shard succeeded and every glob matched. |
| `1` | A scene failed, a glob matched nothing or a group was skipped in any shard (R10). |
| `2` | A shard is missing (no `index.json`: it did not finish), appears twice, comes from another commit, split or selection, or the manifests under `--root` select other scenes. |

### The timings file

`scenes/render-timings.json` (in the root; `--timings` names another file)
holds the seconds each scene took, which the split (R13) and the start order
(R3) use:

```json
{
  "schema": 1,
  "note": "...",
  "together": [["scenes/lothras/lothras.py", "scenes/lothras/*_render.py"]],
  "seconds": {"scenes/examples/blocks_demo.py": 3.1, "...": 0.0}
}
```

`together` is a list of lists of scene path patterns (`fnmatch`, relative to
the root); the scenes one entry matches always run on one shard. It is
edited by hand, for scenes that share an on-disk cache under `out/_<name>/`,
so the cache is built once instead of on every shard. The repository's file
keeps the Lothras scenes together: they share the city that
`scenes/lothras/citycache.py` builds once into `out/_lothras/`.

The times need only be roughly right: a new scene counts as the median
until the file is updated, and a stale time only makes the shards less even.
To update it after scenes were added or got much slower or faster:

```
python -m blockrender.tools render --all --clean          # records scene_seconds
python -m blockrender.tools render-timings                # [--renders DIR] [--timings FILE]
```

`render-timings` copies `render_check.scene_seconds` from the index into the
file (rounded to 0.1 s), keeps the times of scenes the index lacks, drops
scenes no manifest lists and keeps `together`. The merged `style-renders`
artifact of a CI run works too (`--renders` its unzipped folder); CI runners
are slower than a laptop, but only the ratios matter.

## Every render on the site (`site-coverage`)

Every image a style's scenes write must appear on the docs site. A
picture appears only when an `outputs` glob in the style's
`style.toml` lists it, so a scene that gains a view without a manifest
entry would quietly leave it off the site. This command turns that into a
failing check, and CI runs it on every pull request (job *Docs site includes
every render*, [GitHub Actions](github-actions.md)).

```
python -m blockrender.tools render --all --clean        # writes site-renders/index.json
python -m blockrender.tools site-coverage               # [--renders DIR] [--github]
```

It reads `render_check` from `<renders>/index.json` and renders nothing
itself.

It only sees images from scenes some manifest lists: a scene listed only in a
`style.toml` nested below `scenes/<style>/` is never run, so its images are
neither on the site nor unlisted. That case fails earlier, in
`python -m blockrender.style check` and the render tool, which reject nested
manifests ([Style manifest](style-manifest.md), R9).

| Exit | Meaning |
|---|---|
| `0` | Every image the scenes wrote is listed by an `outputs` glob (scratch images under `out/_*` excepted). |
| `1` | At least one render is missing from the site. Each is printed with its file, the scene that wrote it, its style and `style.toml`, and the groups it can be added to, followed by how to fix it. |
| `2` | The index cannot answer: no `index.json`, one from an older render CLI (no `render_check`), a partial render (`--style` / `--module`) or one shard (`--shard`; merge the shards first). Re-render with `--all --clean`. |

With `--github` (the default when `GITHUB_ACTIONS` is `true`), each missing
render is also an `::error` annotation on its `style.toml`, and a table of
them goes to the job summary. When scenes failed or were skipped, the output
notes that their images could not be checked.

To fix a failure, for each file either add it to the `outputs` of the
`[[render]]`, `[[module]]` or `[[module.variants]]` it belongs to (ideally with
a `caption`), write it under an `out/_<name>/` folder if it is only an
intermediate image, or stop the scene from writing it. A scene that no
manifest runs (a concept or study kept in the folder) writes nothing during
the render, so it is outside this check: list its scene in a manifest to put
it on the site.

## Python API

```python
from blockrender.tools.render import merge_renders, render_styles

code = render_styles(root=None, out='site-renders', styles=['fixture-tiny'],
                         modules=None, jobs=4, keep_going=False, clean=False,
                         shard=None, timings=None)
code = merge_renders(['/tmp/s1', '/tmp/s2'], 'site-renders', root=None, clean=False)
```

`styles=None` renders every style and `modules=None` every group;
`shard=(2, 4)` renders shard 2 of 4 and `timings` names the timings file.
It returns the exit status (R10) and prints the same summary as the CLI.

Scenes are started with `python -m blockrender.tools.run_scene <scene.py>
[args...]`, which is `python -m blockrender` for one scene plus
`sys.argv = [scene, *args]`; it can be run by hand to reproduce one scene of
a manifest.

## Determinism

The same scene gives byte-identical files in every run: PNGs and every export
format, in any process, with any `PYTHONHASHSEED`, serial or parallel. The
deploy workflow re-renders everything on each push, so an unchanged file
means an unchanged design or tool, and a changed one is a real change.

- **Textures** use one NumPy generator per texture, seeded with
  `crc32(name)` (`blockrender/textures.py`, `rng_for`), never `hash()` or an
  unseeded RNG. `World.replace` uses `random.Random(seed)` (default 0).
- **PNGs** carry only `IHDR`, `IDAT` and `IEND` chunks: Pillow writes no
  time or text metadata.
- **NBT** (`.nbt`, `.litematic`) is gzip with `mtime=0`.
- **`.litematic` times.** `TimeCreated` and `TimeModified` are
  `SOURCE_DATE_EPOCH` (seconds, the reproducible-builds convention) times
  1000 when that variable is set to an integer, else 0. They were the clock
  before, which made every `.litematic` differ in every run. Litematica only
  shows these times in its schematic browser; 0 reads as 1 January 1970.
  `write_litematic(..., time_ms=...)` sets them explicitly.

Measured by running each scene twice in separate processes
(`PYTHONHASHSEED=1` and `12345`, then `7` and `99999` after the fix) and
comparing SHA-256 and pixels; a third run with all scenes in parallel and
`PYTHONHASHSEED=random` matched too. Python 3.13, Pillow 13.0, NumPy 2.5.

| Scene | Outputs | Before | After |
|---|---|---|---|
| `scenes/examples/blocks_demo.py` | 3 PNG | identical | identical |
| `scenes/greymantle/logging_hut_scene.py` | 13 PNG | identical | identical |
| `scenes/greymantle/farmhouse_ranch/cottage_views.py` | 34 PNG (incl. comparison tiles) | identical | identical |
| `scenes/greymantle/cliff-dock/cliff_dock.py` | 7 PNG | identical | identical |
| `scenes/greymantle/cliff-dock/export_dock.py` | `.litematic`, `.nbt`, `_viewer.html`, placement | `.litematic` differs (time) | identical |
| `scenes/greymantle/logging_hut_export.py` | `.litematic`, `.nbt`, `.obj`/`.mtl`, `_viewer.html` | `.litematic` differs (time) | identical |
| `scenes/greymantle/farmhouse_ranch/cottage_export.py` | 2 designs: `.litematic`, `.nbt`, `.obj`/`.mtl`, `_viewer.html`, README | `.litematic` differs (time) | identical |

In total 57 PNGs and 25 export files; all 57 PNGs were already identical, and
the fix changed no pixel (before against after: 0 differing pixels) and no
byte outside the two `.litematic` time fields.

Bytes are only guaranteed for the same Python, Pillow and NumPy versions:
another zlib or Pillow version may compress a PNG differently with the same
pixels. Compare pixels, not bytes, across machines.

`tests/test_determinism.py` renders and exports a small scene twice in
separate processes with different `PYTHONHASHSEED` values and asserts
identical bytes; `tests/test_render_cli.py` checks that a serial and a
parallel run of the fixture style give the same files and `index.json`, and
`tests/test_render_shards.py` that 2 and 3 shards, merged, give the same
files and `index.json` as one unsharded run (times aside).
