# Style manifest (`style.toml`)

Every style is a folder `scenes/<style>/` with a `style.toml`
manifest. The manifest is the only thing tools, workflows and the docs site
read to find a style, its modules and its whole-style renders: adding a style
is "add a folder with a `style.toml`", and adding a module is "add a
`[[module]]` table". A **city**, one specific build made in a style, is a
folder `scenes/<city>/` with the same manifest plus `kind = "city"` and
`style = "<style slug>"` (see [Cities](#cities)). This page is the contract;
the loader is `blockrender/style.py`.

```
python -m blockrender.style list            # styles and cities, renders, modules
python -m blockrender.style list --json     # the loaded manifests as JSON
python -m blockrender.style check           # validate; exit 1 on any problem
python -m blockrender.style --root DIR check   # another root (tests, fixtures)
```

Folders in `scenes/` without a `style.toml` are ignored. A style has exactly
one manifest, at the top of its folder: a module in a subfolder (such as
`cliff-dock/`) is a `[[module]]` table in `scenes/<style>/style.toml` with
scene paths like `cliff-dock/cliff_dock.py`, never a `style.toml` of its own
(see R9). The repo's
styles are `scenes/greymantle/` (the grey stone castle style: every
greymantle building and structure as a module, standalone ones in subfolders such as `ward-keep/`, `cliff-dock/`, `lighthouse/`, `nether-portal/`, `tavern/`, `apothecary/`, `butcher/`, `apiary/`, `mini-gate/`, `bank/`, `path/` and
`bridges/stone-arch/`), `scenes/dwarven/` (the dwarven bridge in
`bridge/`) and `scenes/palespire/` (the stone gothic twin-tower castle and its
tower in `castle/`, the tower hall in `tower_hall/` and the glassmaker, brewery
and stonemason workshops in `workshops/`), `scenes/highneedle/` (the tall
elvish style in its Nightstone Moon palette of quartz, blackstone and warped wood: a house, a shop, a chapel
and a lookout turret in `house/`, `shop/`, `chapel/` and `turret/`, side by
side in `compare.py`, and a palette study comparing candidate material mixes
in `palette_study/`) and `scenes/colour-themes/` (twelve
colour palettes kept as ideas for future styles, each a Mason theme shown on
placeholder buildings on one page) and `scenes/frosthaven/` (Frosthaven, the Norse viking timber
village concept: the longhouse, dwelling, smithy, mining outpost, enchanting house, farm, granary, animal pens, palisade and jetty modules,
written in Mason with the Norse words, and the whole-village render in `village/`), plus the tiny `scenes/examples/` (generic examples rather than a
build style; the one CI renders on every pull request). The repo's cities are
`scenes/jarngard/` (Järngård, the walled-ward city built in the greymantle
style: ward 1, ward 2 (Färgargården, the dye ward), the logging ward proposal and the
map of wards 1 to 4 as built) and
`scenes/lothras/` (Lothras, the cloud-height city built in the highneedle
style: the mountain site in `mountain/`, the city of needles in `lothras.py`).
`python -m blockrender.style list` shows them all.

## Words

- **Style**: one look and palette (for example greymantle stone or
  dwarven) and every build made in it. One top-level folder per style.
- **Module** (`[[module]]`): one building or structure of the style (a
  gatehouse, a curtain wall, a bridge, a dock).
- **Render group** (`[[render]]`): an optional whole-style render that shows
  several modules together; in a city, the city's own layouts (a ward, a site
  plan).
- **City** (`kind = "city"`): one specific build made in a style, such as
  Järngård in the greymantle style. Its folder holds its layouts and the
  scenes that draw them; the buildings stay modules of the style.
- **Variant** (`[[module.variants]]`): a material or colour alternative of a
  module.
- **Root**: the folder that holds `scenes/` (the repo root). Scenes run with
  the root as working directory (as `python -m blockrender` does), so their
  output paths such as `out/logging_hut_plan.png` are relative to the root.

## Example

```toml
# scenes/greymantle/style.toml
title = "Greymantle"
summary = "The grey stone castle style and every building made in it."
order = 10
hero = "logging-hut/logging_hut_iso_front_left.png"

[[module]]
id = "logging-hut"
title = "Logging hut"
summary = "A timber workshop with a sawmill and a vaulted basement store."
scene = "logging_hut_scene.py"
outputs = ["out/logging_hut_*.png"]
hero = "logging_hut_iso_front_left.png"
exports = ["out/logging_hut_3d/*.litematic", "out/logging_hut_3d/*_viewer.html"]
readme = "LOGGING_HUT.md"

[[module]]
id = "armory"
title = "Armory and smithy"
summary = "..."
scene = ["armory/armory.mason.yaml", "armory/armory_textured.variant.toml", "ward_scene.py"]
outputs = ["out/armory_*.png"]
exports = [{ glob = "out/armory_3d/armory.litematic", caption = "Litematica schematic" }]

[[module.variants]]                 # belongs to the armory above
id = "textured"
title = "Textured walls"
outputs = ["out/armory_textured_*.png"]
exports = ["out/armory_textured_3d/armory_textured.litematic"]
```

A city in that style:

```toml
# scenes/jarngard/style.toml
kind = "city"
style = "greymantle"
title = "Järngård"
summary = "The walled-ward city built in the Greymantle style."
hero = "ward/ward_iso_gate.png"

[[render]]
id = "ward"
title = "Ward 1"
scene = "ward1_scene.py"
outputs = [
  { glob = "out/ward_iso_gate.png", caption = "The whole ward from outside the gate" },
  "out/ward_plan.png",
]
```

The test fixture `tests/fixtures/styles/scenes/fixture-tiny/style.toml`
uses every field of a style, and `fixture-town/style.toml` is a city built in
it.

## General rules

- R1. The file is TOML (read with the standard library `tomllib`). Comments
  are encouraged: record where a value comes from.
- R2. Every key not listed on this page is an error, at every level, so a
  typo never passes silently.
- R3. Every error names the manifest (relative to the root) and the field,
  for example `scenes/demo/style.toml: module[1].outputs[0]: glob must
  start with "out/" ...`. The loader reports every problem of a manifest at
  once, and `check` reports every manifest.
- R4. An **id** (`slug`, render, module and variant ids) is lowercase letters
  and digits in groups joined by single hyphens: `logging-hut`, `v2`.
- R5. **Scene and readme paths** are relative to the style folder and must
  stay inside it.
- R6. **Output and export globs** are relative to the root, start with `out/`
  and contain no `..`. They use Python `glob` syntax (`*`, `?`, `[...]`,
  `**` for any depth). Scenes write to fixed `out/...` paths today, so a glob
  is usually the scene's own file prefix, for example `out/logging_hut_*.png`.
  Make a glob specific enough that it does not catch another module's files.
- R7. Globs are not checked against files by `check` (nothing is rendered
  then); the render tool ([Render CLI](render-cli.md)) reports a declared output
  that matched nothing.
- R8. **Every render is listed.** Together, the `outputs` globs of a
  style must match every image its scenes write under `out/`, so every
  render is on the docs site. Intermediate images go under an `out/_<name>/`
  folder (scratch, not renders). The render tool records any image no glob
  lists, and `python -m blockrender.tools site-coverage` (a pull request
  check) fails on it ([Render CLI](render-cli.md#every-render-on-the-site-site-coverage)).
- R9. **No nested manifests.** A `style.toml` anywhere below
  `scenes/<style>/` (for example `scenes/greymantle/cliff-dock/style.toml`)
  is read by no tool: its scenes are never rendered, so its images and
  exports never reach the site, and site-coverage cannot see them either.
  `discover()`, and so `check` and the render tool, report each one as
  `<path>: is not read: ...`; move its tables into the style's manifest and
  delete it. `stray_manifests(root)` lists them.

## Top level

| Field | Required | Type | Rule |
|---|---|---|---|
| `schema` | no | integer | Must be `1` (the default). A future incompatible format bumps it. |
| `kind` | no | string | `"style"` (the default) or `"city"`; see [Cities](#cities). |
| `style` | a city only | id | The slug of the style the city is built in. Required when `kind = "city"`, an error otherwise. That style must exist and be a style, not a city. |
| `slug` | no | id | The style's (or city's) URL and output folder name. Defaults to the folder name, which then must be a valid id. Unique across all styles and cities. |
| `title` | yes | string | Display name: nav entry and page title. |
| `summary` | yes | string | One line, shown on the Styles index and under the title. |
| `order` | no | integer | Nav position; lower first, ties sorted by slug. Default `100`. |
| `hero` | no | string | The style's headline image: `"<render or module id>/<file name>"`. The id must exist; a plain file name must match the base name of one of that group's output globs; a pattern (`*`, `?`, `[`) is not checked. Default: the first image of the first `[[render]]`, or of the first module when there is no `[[render]]`. |
| `readme` | no | path | Hand-written prose for the style page. Default `README.md` in the style folder if it exists. Must exist when given. |
| `[[render]]` | no | tables | Whole-style renders (several modules together, e.g. a layout); see below. |
| `[[module]]` | no | tables | One per building or structure; see below. A style needs at least one `[[module]]` or `[[render]]`. |

## `[[render]]` and `[[module]]`

A building or structure is always a `[[module]]`, so it gets the
[module page](module-page.md); a `[[render]]` group is for a view of
several buildings or of none (a layout, a site plan, a demo sheet). The
consistency check (`python -m blockrender.tools site-check`,
[Site pages](site-pages.md#consistency-check)) fails on a `[[render]]`
group that shows one Mason building, and on a `[[module]]` with no
`.mason.yaml` among its `scene`, `mason` or its variants' `mason` (so its
page can link to the live editor), apart from the Python-only modules
listed in `PYTHON_ONLY`, a list that may only shrink.

Render groups and modules share these fields. Their ids share one namespace
within a style, because each becomes the output folder
`<out-dir>/<style>/<id>/` of the render tool and a page of the site.

| Field | Render | Module | Type | Rule |
|---|---|---|---|---|
| `id` | required | required | id | Unique among the style's renders and modules. |
| `title` | optional (default: id in title case) | required | string | Page or gallery title. The site lists modules alphabetically by title (ignoring case and accents, numbers by value), in the nav and on the style page, whatever their order in the file. |
| `summary` | optional | required | string | One line, shown on the module card. |
| `scene` | required | required | scene or list | What to run; see *Scenes*. |
| `outputs` | required, non-empty | required, non-empty | list of outputs | The images the scenes write; see *Outputs*. Order is gallery order; on a module page each image goes to the section of its `kind`. |
| `hero` | optional | optional | file name | The headline image: a file name (not a path) that matches the base name of one output glob, or a pattern (not checked). Default: the first image the first output matches. |
| `exports` | optional | optional | list of outputs | 3D files to offer for download: `.litematic`, `.nbt`, `.mcstructure` and `_bedrock.mcpack` (Bedrock), `.obj`, `_viewer.html` (embedded or linked), placement notes. Same forms as `outputs`. |
| `readme` | optional | optional | path | Hand-written prose: the *Notes* section of the module page (for example `LOGGING_HUT.md`). Must exist. |
| `mason` | not allowed | optional | path or list of paths | The Mason building file(s) the module is built from, shown whole under *Mason source* on its module page. Needed only when a `.py` scene builds the module from them (the gatehouse, the curtain wall); see *Mason source*. |
| `variants` | not allowed | optional | tables | `[[module.variants]]`; see *Variants*. |

## Scenes

`scene` is one entry or a list of entries. An entry is either:

- a path string, `"logging_hut_scene.py"`, or
- a table `{ path = "export.py", args = ["--all"], env = { OUT = "out" } }`,
  where `args` (list of strings) are command-line arguments and `env` (table of
  strings) are extra environment variables.

Rules: the path is a `.py` scene, a Mason file (`.mason`, `.mason.yaml` or
`.mason.yml`) or a folder of them, exists, and is inside the style folder. A
Mason file or folder is
built by `python -m blockrender.mason build <path> [args...]` (its pictures,
3D viewer and schematics, no script of its own; see
[Mason: Seeing a file](mason.md#seeing-a-file)). A
scene runs with the root as working directory. The same scene (same path,
args and env) used by several groups runs once: one scene may render the full
render and several modules, each group then picking its files with its own
output globs.

## Outputs

`outputs` and `exports` are lists whose entries are either:

- a glob string, `"out/logging_hut_*.png"`, or
- a table `{ glob = "out/logging_hut_plan.png", caption = "Ground floor plan" }`;
  an `outputs` table may also set `kind`.

The `caption` (optional) applies to every file the glob matches, so give
captions on single-file globs. Without a caption, the site derives one from
the file name (the view name, for example `plan basement` from
`logging_hut_plan_basement.png`). Captions were chosen per entry, rather than
as a separate captions table, so a file, its order and its caption are
written in one place.

`kind` (`outputs` only, optional) says what the images show, and so which
section of the [module page](module-page.md) they appear in: `view`
(exterior views, elevations), `plan` (floor plans, top views), `section`
(sections and cutaways) or `layer` (layer-by-layer build). Any other value is
an error, and `kind` on an `exports` entry is an unknown key. Without it the
kind is inferred from the file name (`..._plan_basement.png` is a plan,
`..._cutaway.png` a section, `..._layer_03.png` a layer, anything else a
view; the full word list is in [Module page layout](module-page.md#image-kinds)),
so set it only when the name misleads:

```toml
outputs = [
  "out/arch_bridge_long_iso.png",                        # view (inferred)
  { glob = "out/arch_bridge_deck_walk.png",              # a cutaway the name hides
    caption = "Cutaway: the walk between the kerbs", kind = "section" },
]
```

## Variants

`[[module.variants]]` tables belong to the `[[module]]` above them. A variant
shares the module's scenes (list the scene that renders the variant in the
module's `scene`); it declares only its own files.

| Field | Required | Type | Rule |
|---|---|---|---|
| `id` | yes | id | Unique within the module. Output folder `<out-dir>/<style>/<module>/<variant>/`. |
| `title` | yes | string | Shown on the variant's tab or section. |
| `summary` | no | string | One line. |
| `outputs` | yes, non-empty | list of outputs | The variant's images. |
| `exports` | no | list of outputs | The variant's 3D files. |
| `hero` | no | file name | As for modules, matched against the variant's outputs. |
| `mason` | no | path or list of paths | The variant's own Mason file(s) (its `.variant.toml` or shape variant's `.mason.yaml`), shown in its tab; see *Mason source*. |

A module built in Mason keeps one building file, its `.mason.yaml`. A
material variant is a `<name>.variant.toml` beside it (`of` the
building, `swap` the blocks; docs/tools/mason.md, "Variants"), a shape
variant a building file of its own; the module's `scene` lists the
building and each variant file, and each variant's sidecar keys
(`files`) keep its pictures' old names:

```toml
[[module]]
id = "cottage"
scene = ["cottage/cottage.mason.yaml", "cottage/cottage_dark.variant.toml"]
outputs = ["out/cottage_iso.png"]

[[module.variants]]
id = "dark"
title = "Dark oak"
mason = "cottage/cottage_dark.variant.toml"   # shown in its tab, not the module's
outputs = ["out/cottage_dark_iso.png"]
```

## Mason source

A module written in Mason shows its building file whole on its module page
(*Mason source* in [Module page layout](module-page.md)): the site reads
the file from the repository on every build, so it is never copied by hand
and a module switched to Mason gets it with no other change. Which files:

- the module's `mason` key when it has one, else every Mason file
  (`.mason`, `.mason.yaml`, `.mason.yml`, `.variant.toml`) in its `scene`
  list; a `.mason.toml` sidecar (picture settings) is not shown;
- a file a variant names in its own `mason` key goes in that variant's tab
  instead of the module's section.

So a module whose `scene` is its `.mason.yaml` needs nothing more. Set
`mason` on a module only when a `.py` scene builds it from a Mason file
(`mason = "gatehouse.mason.yaml"`), and on a variant to put its own file
in its tab (above). Paths are relative to the style folder, must stay
inside it, exist and end in a Mason file ending; anything else is an error.

## Cities

A city is one specific build made in a style: Järngård is a walled-ward city
built in the greymantle style. The style keeps every building and structure
(its modules, their kits and shared builders); the city's folder
`scenes/<city>/` holds what belongs to that one build: its layouts (ward
plans, site plans, proposals), the scenes that draw them and their prose.

- C1. A city's `style.toml` sets `kind = "city"` and `style = "<style slug>"`.
  Every other field is the same as a style's: `[[render]]` groups for its
  layouts and, when a structure belongs to that city alone, `[[module]]`.
- C2. `style` must name an existing style (`kind = "style"`), never another
  city; `check` reports `scenes/<city>/style.toml: style: names no style ...`
  otherwise. Slugs of styles and cities share one namespace.
- C3. A city depends on its style, never the other way round: city scenes
  import the style's kits (they put `scenes/<style>/` on `sys.path`), and no
  style scene imports from a city folder.
- C4. The render tool renders cities like styles (`--all`, or `--style
  <city slug>`), into `<out-dir>/<city>/<id>/`; the index entry carries
  `kind` and `style`. The docs site shows cities in their own Cities section
  ([Site pages](site-pages.md), S13).

## Python API

```python
from blockrender.style import discover, load, ManifestError

for bp in discover():                 # every scenes/*/style.toml, by (order, slug); a nested one is a problem
    print(bp.slug, bp.title, bp.hero_ref, bp.kind, bp.style)   # kind 'style' or 'city'
    for g in bp.groups:               # renders first, then modules, in file order
        print(g.kind, g.id, [o.glob for o in g.outputs], [v.id for v in g.variants])
    print([s.path for s in bp.scenes()])   # each scene once, paths relative to the root
```

`styles_only(bps)` keeps the styles of a `discover()` result and
`cities(bps, style=None)` its cities (only those built in `style` when given);
`BuildStyle.is_city` is `kind == 'city'`. `Group.mason_files` is a module's
Mason files as *Mason source* reads them (its `mason`, else the Mason files
among its scenes).

All paths in the loaded objects (`BuildStyle.path`, `BuildStyle.dir`,
`BuildStyle.readme`, `Scene.path`, `Group.readme`, `Group.mason`,
`Variant.mason`) are relative to the root
with `/` separators. `ManifestError.problems` is a list of
`(file, field, message)`.
