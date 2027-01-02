# Module page layout

Every module of every style gets a page with the **same sections in the
same order**, whatever the module is: a ward building, a bridge, the dock or
the keep. A reader learns the layout once and finds the plans, the 3D viewer
or the downloads in the same place on every page, and a missing piece shows
up as a gap instead of a page that is simply shorter.

Every building or structure on the site is a module and gets this page:
the greymantle and Palespire buildings and each step of the Mason language
ladder. What is not one building (a ward layout, a site plan, the blocks
demo) is a whole-style render on its style or city page instead
([Site pages: Page templates](site-pages.md#page-templates)). The
consistency check `python -m blockrender.tools site-check` holds every
module page to the sections below (C1) and fails when a Mason building is
shown any other way (C3); it skips the dwarven style for now, which may be
redone. It also fails when a module has no Mason building the live editor
can open (C6, the dwarven style included), apart from the Python-only
modules it lists by name.

Nobody writes these pages: the [site generator](site-pages.md) builds them
from the module's `[[module]]` table in its
[style manifest](style-manifest.md), the renders in `index.json` and, for
a module written in Mason, its building file in the repository.
The template is the lava house page (views, plans, a variant with its own
3D files, downloads and the 3D viewer); this page is the
contract, `module_page()` in `blockrender/tools/site.py` implements it.

## Sections, in order

| # | Section | Heading | What goes in it | Source |
|---|---|---|---|---|
| 1 | Title and summary | the page title | The module title and its one-line summary, then, when the module has a Mason building the live editor can open (a `.mason.yaml`; its own, else a variant's), an **Open in the live editor** button that opens it there (see [Site pages: Links to the live editor](site-pages.md#links-to-the-live-editor)). Every module must have one: `site-check` (C6) fails otherwise, except for the Python-only modules it lists by name, a list that may only shrink. | `title`, `summary`, `mason` or the Mason files in `scene` |
| 2 | Hero | none | The headline render, full width. | `hero` (default: the first image) |
| 3 | Views | `## Views` | Exterior views: isometric views, elevations, the module in its setting, comparison sheets. | `outputs` of kind `view` |
| 4 | Plans | `## Plans` | Floor plans and top views, one per level. | `outputs` of kind `plan` |
| 5 | Sections and cutaways | `## Sections and cutaways` | Sections, cross-sections, wall profiles and cutaways that show the inside. | `outputs` of kind `section` |
| 6 | Layer-by-layer build | `## Layer-by-layer build` | One image per layer (or a few layers), bottom up, to build from. | `outputs` of kind `layer` |
| 7 | Variants | `## Variants` | One tab per variant: its summary, then its images under the labels **Views**, **Plans**, **Sections and cutaways**, **Layer-by-layer build** (only the ones it has, in this order), then its **Downloads**, when it has a `*_viewer.html` export its **3D viewer (layer by layer)**, and when it names its own Mason file its **Mason source**: the same order as the page. | `[[module.variants]]` |
| 8 | Downloads | `## Downloads` | A table of the module's 3D files: file, kind, size. | `exports` |
| 9 | 3D viewer | `## 3D viewer` | The browser viewer of the first `*_viewer.html` export, embedded, with a link to open it full screen. | `exports` |
| 10 | Mason source | `## Mason source` | The module's Mason building file, whole, as a code block titled with its path (it scrolls when long), with a link to download it, one to open it in the live editor (a `.mason.yaml` only) and one to it in the repository; one block per file. A `.variant.toml` says first which building it is a variant of. | `mason`, else the Mason files in `scene` |
| 11 | Notes | `## Notes` | The module's hand-written prose: sizes and their sources, design decisions, placement, commands. Its headings are moved one level down so they sit under *Notes*. | `readme` |
| 12 | Provenance | none | "Rendered from commit ... · blockrender ..." under a rule. | `index.json` |

Images keep their manifest order within a section; captions come from the
manifest or the file name ([Style manifest: Outputs](style-manifest.md#outputs)).
Galleries are the same grid at the top level and inside a variant tab.

## Image kinds

Each image belongs to exactly one of the sections 3 to 6, by its **kind**:
`view`, `plan`, `section` or `layer`. Set it on an output entry with
`kind = "..."`; without it the kind is inferred from the words of the file
name (split at `_`, `-` and `.`):

| Kind | Words in the file name |
|---|---|
| `layer` | `layer`, `layers` |
| `section` | `section`, `sections`, `cutaway`, `cutaways`, `cut`, `cross`, `profile`, `profiles` |
| `plan` | `plan`, `plans`, `top` |
| `view` | anything else (`iso`, `front`, `elevation`, `context`, `compare`, ...) |

The first row that matches wins. Set `kind` explicitly when the file name
misleads, for example a cutaway named `..._walk.png`.

## Empty sections

A section with nothing to show **keeps its heading** and shows one short
line instead of content, so gaps are obvious and every page has the same
outline (and the same table of contents):

> *Not yet available: no floor plans of this module.*

The wording is fixed per section: `no exterior views or elevations`, `no
floor plans`, `no layer-by-layer build`, `no 3D
viewer`, `no 3D files (Litematica, structure block)`, `this module is not
written in Mason yet`, `no design notes`. A
module without variants says *None: this module has no variants.* (a missing
variant is not a gap). The note is styled as a muted line (`.mr-gap`).

*Sections and cutaways* is empty by choice: a module publishes its 3D
views, its front elevation and a plan of each floor (a Mason ladder step
its one isometric view), so its scenes draw no sections or cutaways. The
section keeps its heading and says so, not as a gap:

> *Not published: module pages show the 3D views, the front elevation and
> the floor plans; sections and cutaways are not drawn.*

An output of kind `section` still goes there if a module lists one.

When the module itself has nothing for an image section, the 3D viewer or the
downloads but one of its variants does (the farmhouse cottage keeps its plans
and 3D files per finish), the line points there instead of reporting a gap:

> *See Variants: the plans are in the variant tabs.*

The same goes for *Mason source* when each variant names its own file (the
farmhouse cottage's two finishes): *See Variants: the Mason source is in
the variant tabs.*

Every 3D viewer has a layer slider, so the *Layer-by-layer build* section of a
module without layer images but with a viewer points to it (*See 3D viewer:
its layer slider builds the module one layer at a time; no layer-by-layer
images yet.*), or to the variant tabs when only the variants have viewers.

Inside a variant tab, image sections the variant does not have are left out:
a variant is an alternative of the module, whose own sections already show
any gap.

A module that has not been rendered at all (no entry in `index.json`) gets
the "Not rendered yet" note under its title, and every section shows its gap
line. A render that failed or is incomplete gets a warning box under the
title (S8 in [Site pages](site-pages.md)).

## Filling a gap

| Section | How to fill it |
|---|---|
| Views, Plans, Sections and cutaways, Layer-by-layer build | Render the views in a scene and list them in the module's `outputs`, with `kind` where the file name does not say it. |
| Variants | Add a `[[module.variants]]` table. |
| 3D viewer, Downloads | Export the module (`blockrender.export`, see [Exports](exports.md)) and list the files in `exports`, including the `*_viewer.html`. |
| Mason source | Write the module in Mason and list its `.mason.yaml` in the module's `scene` (or, when a `.py` scene builds from it, in `mason`); see [Style manifest: Mason source](style-manifest.md#mason-source). |
| Notes | Write a Markdown file in the style folder and set the module's `readme`. |
