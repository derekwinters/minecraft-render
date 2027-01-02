# Site pages (`blockrender.tools.site`)

The Styles and Cities sections of this site are generated when the site is
built. Nobody writes a page for a style, a city or a module: the generator reads every
`style.toml` ([Style manifest](style-manifest.md)) and the
`index.json` the [Render CLI](render-cli.md) writes, and produces the pages,
the navigation, a lossless WebP of every render a page shows (S14) and a copy of
every export.

```
python -m blockrender.tools render --all   # renders into site-renders/
mkdocs build --strict                      # pages + site
```

`mkdocs build` runs `docs/gen_pages.py` through the `mkdocs-gen-files`
plugin; that script only calls `blockrender.tools.site`. The pages can also be
written to a folder without MkDocs, to look at the Markdown:

```
python -m blockrender.tools site --out /tmp/pages [--root DIR] [--renders DIR] [--jobs N]
```

(`--jobs`: processes converting the renders to WebP, default the CPU count.)

## Inputs

| Variable | Default | Meaning |
|---|---|---|
| `BLOCKRENDER_SITE_ROOT` | the repo root | The folder that holds `scenes/` (tests point it at `tests/fixtures/styles`). |
| `BLOCKRENDER_RENDERS` | `<root>/site-renders` | The Render CLI's output folder, with `index.json`. Relative paths are taken from the current directory. |

The `site` command takes the same values as `--root` and `--renders`.

## Requirements

- S1. **Manifests drive the pages.** Every style found under the root
  gets a style page and every `[[module]]` a module page (styles in
  `order`, then slug; modules alphabetically, see S4). Titles and summaries come from the
  manifests. Adding a module to a manifest adds its page and nav entry with no
  other change.
- S2. **Renders fill the pages.** Images, heroes, captions, exports, status
  and provenance come from `index.json`. A style or group with no entry in
  the index (or no `index.json` at all) still gets its page, with a note that
  it has not been rendered yet, so `mkdocs build --strict` passes in pull
  request CI without a full render.
- S3. **Layout.** Pages and files go under `styles/`:

    | Docs path | What |
    |---|---|
    | `styles/index.md` | Styles index: a card per style (hero, title, summary, module count; whole-style render count for a style with no modules) |
    | `styles/SUMMARY.md` | Navigation for `mkdocs-literate-nav` |
    | `styles/<style>/index.md` | Style page |
    | `styles/<style>/<module>/index.md` | Module page |
    | `styles/<path in index.json, .png as .webp>` | Every render the pages show, as lossless WebP (S14) |
    | `styles/<path in index.json>` | Every export the pages offer (and any shown image that is not a PNG), copied (never linked) |
    | `styles/<style>/<module>/source/<file>` | Each Mason building file a module page shows (S6), copied from the repository |

    Every page is an `index.md`, so a page's images sit next to it and the
    relative paths work with and without `use_directory_urls`.

- S4. **Navigation.** Styles > *Style title* > one entry per module,
  alphabetically by title: case- and accent-insensitive (*Järngård* sorts as
  *jarngard*), numbers by value (*step 2* before *step 10*), ties broken by
  module id. Styles keep their `order`. The
  manifest order of modules still drives rendering and the render index; only
  the site's listings sort. The Styles index is the section's index page, and each
  style page is its style section's index page (`navigation.indexes`).
- S5. **Style page.** Title, summary, the hero render, a wide gallery per
  whole-style render (`[[render]]`, under *Whole-style render(s)*; the
  heading is left out when the style has none) with captions, a card
  grid of the modules (hero, title, summary, variant count), in the nav's
  alphabetical order (S4), linking to the
  module pages under *Modules*, then the style's README prose (`readme`,
  default `README.md`) under *Notes*, its headings moved one level down,
  as on a module page. A city page is the same with *Layouts* for its
  renders (S13). These are the only H2 sections of a style or city page,
  in that order.
- S6. **Module page.** Every module page has the same sections in the same
  order, specified in [Module page layout](module-page.md): title and
  summary, hero, Views, Plans, Sections and cutaways, Layer-by-layer build
  (the images sorted by their kind), Variants (one tab per variant),
  Downloads, 3D viewer, Mason source (the module's Mason building file,
  read from the repository and copied beside the page under `source/`,
  each `.mason.yaml` with a link that opens it in the live editor; see
  [Links to the live editor](#links-to-the-live-editor)),
  Notes (the module's `readme`) and the provenance footer. A section with nothing to show keeps its heading and says
  *Not yet available: ...* in one line (Sections and cutaways, empty by
  choice, says *Not published: ...* instead). The viewer goes where its export
  is: a module-level viewer under the `## 3D viewer` heading, a variant's
  viewer inside that variant's tab under a **3D viewer (layer by layer)**
  label after its downloads (a label, not a heading, so the table of
  contents does not list it once per tab). The iframe loads lazily, so a
  viewer in a tab that is hidden at load only loads when its tab is opened,
  and it fits itself to the tab when shown.
- S7. **Prose.** A README's first `# heading` is dropped (the page has its own
  title); on a module page its other headings move one level down, under
  *Notes*. Relative links in it point at the file in the repository
  (`<repo_url>/blob/main/<style dir>/<link>`) when `repo_url` is set, so
  they never break the strict build.
- S8. **Problems are shown.** A group or variant whose status is `failed` or
  `incomplete` gets a warning box listing its problems; the pages still build.
- S9. **Provenance footer.** Every style and module page ends with
  "Rendered from commit `<short sha>` · blockrender `<short hash>`" from the
  index entries the page shows (several commits are listed when groups were
  rendered at different commits; `+ local changes` when the render ran on a
  dirty work tree).
- S10. **Deterministic.** The same manifests and index give byte-identical
  pages.
- S11. **Manifest errors fail the build.** An invalid manifest raises the
  loader's `ManifestError`, so a broken manifest never deploys a site with a
  style silently missing.
- S12. **Old addresses redirect.** Pages that moved keep their old address:
  `REDIRECTS` maps each old page folder to the page that holds it now, and
  `docs/hooks.py` writes a stub `index.html` at every old address after the
  build (a meta refresh and a script that keep any `#anchor`, a canonical
  link to the new page, `noindex`, and a plain link). The table covers every
  page of the site from before blueprints were renamed styles:
  `blueprints/` goes to `styles/`, `blueprints/modular-castle/<module>/` to
  `styles/greymantle/<module>/`, the standalone blueprints (and their old
  modules, such as a bridge's `short-span/` and `long-span/`) to the one
  module page that holds them now (`blueprints/dwarven-bridge/` to
  `styles/dwarven/dwarven-bridge/`, `blueprints/cliff-dock/dock-and-boathouse/`
  to `styles/greymantle/cliff-dock/`), and `tools/adding-a-blueprint/` and
  `tools/blueprint-manifest/` to `tools/adding-a-style/` and
  `tools/style-manifest/`. A removed module's page goes to the module that
  replaced it: the ward stone bridge was removed, so
  `styles/greymantle/ward-stone-bridge/` and its old
  `blueprints/ward-bridge/` pages (and their `short-span/` and `long-span/`)
  go to `styles/greymantle/stone-arch-bridge/`. The build fails when an old address is a real page
  again, or, built from this repository's scenes, when a new page is
  missing; a build from another root (the test fixture) skips the redirects
  whose page it does not have. When you move or rename a style or module
  page, add its old folder to `REDIRECTS`.
- S13. **Cities.** A manifest with `kind = "city"` ([Style manifest](style-manifest.md#cities))
  is not a style: it gets no card on the Styles index and no Styles nav entry.
  Cities have their own section, laid out like Styles under `cities/`:

    | Docs path | What |
    |---|---|
    | `cities/index.md` | Cities index: a card per city (hero, title, summary, the style it is built in, layout count), or a *No cities yet* note |
    | `cities/SUMMARY.md` | Navigation: Cities > *City title* > its modules, if any, alphabetically as in S4 |
    | `cities/<city>/index.md` | City page: as a style page (S5), with a "A city built in the *Style* style." line linking to the style page, and its `[[render]]` galleries under *Layouts* |
    | `cities/<city>/<module>/index.md` | Module page of a city's own `[[module]]` (S6) |
    | `cities/<path in index.json>` | Every render the city pages show, as WebP (S14), and every export, copied |

    The style page of a style with cities lists them under the summary
    ("Built in this style: *City*", each linked to its city page), and its
    card on the Styles index has a city count chip. Both sections are always
    generated, so the Cities nav entry in `mkdocs.yml` resolves in a build
    with no cities (the test fixture has one, `fixture-town`).

- S14. **Renders are published as WebP.** Every render a page shows (a hero,
  a gallery figure, a card picture) that is a PNG in the renders folder is
  written into the site as lossless WebP beside where the PNG would be
  (`<name>.png` becomes `<name>.webp`), and the page links the `.webp`; the
  site holds no copy of the PNG. The conversion happens only while the site
  is built: scenes, `out/`, the renders folder, `style.toml` `outputs` and the
  render index stay PNG. It is pixel for pixel: Pillow's
  `save(..., 'WEBP', lossless=True, exact=True, method=1, quality=80)`
  (`WEBP_OPTIONS`), with a palette or greyscale PNG widened to RGB or RGBA
  first; an image WebP cannot hold exactly (16-bit, float, CMYK) fails the
  build. Exports (`.litematic`, `.nbt`, the viewer `.html` and the rest of the
  downloads table) are copied as they are, and so is a PNG listed as an export
  rather than shown: a download is the file as rendered. A shown image that
  is not a PNG (`.jpg`, `.gif`, `.webp`) is copied as it is.

    The renders are converted in parallel, one process per CPU core. Measured
    on 983 real renders (the examples style and two greymantle modules, 497
    MB of PNG) on 4 cores, the WebP files were 0.50 of the PNGs' size and
    the conversion added about 0.23 s per render to the build (3 min 45 s in
    all, about 0.9 CPU-seconds per render); a higher `method` or `quality`
    took several times longer for a file no smaller, and `method=0` was
    about three times faster but left the files at about 0.7 of the PNGs'
    size. `mkdocs build` converts into a cache folder under the system temp
    folder (`webp_cache_dir()`, one per renders folder, conversion setting
    and Pillow version) and keeps a WebP whose modification time matches its
    PNG's, so `mkdocs serve` does not convert every render again on each
    edit; a fresh runner starts with an empty cache.

## Page templates

Every page that shows renders comes from one of two generated templates,
so the site shows every build the same way:

| Template | Pages | What it is for | Sections |
|---|---|---|---|
| Module page | `styles/<style>/<module>/`, `cities/<city>/<module>/` | One building or structure (`[[module]]`): every greymantle and Palespire building, each Mason ladder step, ... | [Module page layout](module-page.md): Views, Plans, Sections and cutaways, Layer-by-layer build, Variants, Downloads, 3D viewer, Mason source, Notes |
| Style or city page | `styles/<style>/`, `cities/<city>/` | What is not one building: ward layouts and site plans (*Layouts*), whole-style renders such as the blocks demo, and the card grid of the modules | S5: *Layouts* or *Whole-style render(s)*, *Modules*, *Notes* |

A building is always a `[[module]]`: a `[[render]]` group is for a view of
several buildings or of no building (a layout, a site plan, a demo sheet).
Hand-written pages show renders only by linking to these pages (below).

## Consistency check

`python -m blockrender.tools site-check` (CI: the *Style manifests* job)
needs no renders: it reads the manifests, generates the pages in memory and
reads the hand-written pages, and fails with one line per problem:

- C1. Every module page has the module page's sections, in order.
- C2. Every style and city page has only the sections of S5, in order.
- C3. A `[[render]]` group whose scenes are all Mason building files shows
  one building, so it must be a `[[module]]`.
- C4. Every Mason building file a manifest uses (in a `scene` or a `mason`
  key) is shown on a module page under *Mason source*. A Mason file no
  manifest uses is not on the site and is not checked: the partial Mason
  forms of modules still built in Python stay in the repository for the
  Mason work, but the site shows each module once, as it is now.
- C5. A hand-written page shows renders only when it is on the check's list
  (`RENDER_PAGES`: the Mason examples, getting started and the Mason
  overview), and each render it shows is one its group declares, as a link
  to that group's page:
  `[![Step 113](../styles/examples/mason-step113-yaml/mason_step113_yaml_iso.webp){ loading=lazy .no-lightbox }](../styles/examples/mason-step113-yaml/index.md)`.
  It links the WebP the site has (S14): `<file>.webp` shows the render
  `out/<file>.png`, matched against the group's `outputs` as that PNG, and a
  link to the `.png` is a problem, since the site has no such file.
- C6. Every module has a Mason building the live editor can open (a
  `.mason.yaml` among its own or its variants' Mason files), so its page
  has an **Open in the live editor** link
  ([Links to the live editor](#links-to-the-live-editor)). This is checked
  in every style and city, the dwarven style included. The only exceptions
  are the modules still built in Python alone, listed by name in
  `PYTHON_ONLY` in `blockrender/tools/site_check.py` (the dwarven bridge,
  five highneedle modules and four palespire ones). That list may only
  shrink: a new module is written in Mason, and an entry whose module now
  has a Mason building, or no longer exists, fails the check until it is
  removed.

One named exception, `EXCLUDED_STYLES` in `blockrender/tools/site_check.py`:
the dwarven style may be redone, so the check skips it for now. C3 has no
exceptions, so a side-by-side "X in Mason" comparison group (a module
built in Python beside its partial Mason form) can't come back: the site
shows the current state of each build, not the steps that got it there.

## Hand-written pages

The site has five tabs: **Home**, **Styles** and **Cities** (generated, as
above), **Mason** and **Tools**. The Mason and Tools tabs, and the home
page, are hand-written Markdown listed in the `nav:` of `mkdocs.yml`:

| Tab | Pages |
|---|---|
| Mason | `mason/index.md` (overview), `mason/getting-started.md`, the live editor `mason/editor.md` (below), the language reference `tools/mason.md`, `mason/examples.md` and the greymantle inventory `tools/mason-greymantle-inventory.md`. The reference and the inventory keep their `tools/` paths, which code, manifests, themes and tests name, but sit in the Mason tab. |
| Tools | `tools/index.md` and the other `tools/*.md` pages |

A hand-written page on the check's list (C5) may show a render the
generated pages put into the site, by its docs path relative to the page
(the `.webp` of the render, S14), as a link to its group's page:
`[![Step 113](../styles/examples/mason-step113-yaml/mason_step113_yaml_iso.webp){ .no-lightbox }](../styles/examples/mason-step113-yaml/index.md)`
(the WebP files sit at `styles/<style>/<group>/<file>.webp` and
`cities/<city>/<group>/<file>.webp`, S3, S13 and S14; add `{ loading=lazy }` on a
page with many). In a build with no renders (pull request CI without
`index.json`) the file is not there, so `docs/hooks.py` replaces each such
image whose file the build does not have with a one-line *Not rendered in
this build* note, and `mkdocs build --strict` still passes. A link to a
style's page (`[Greymantle](../styles/greymantle/index.md)`) is kept as its
plain text in a build that has no such page (the fixture build has only the
fixture styles). Only images and page links whose path goes up into
`styles/` are checked this way; any other broken link still fails the
strict build.

## The live Mason editor

`mason/editor.md` is a hand-written page where a visitor edits a Mason
building and sees it change, with no server: everything runs in the
browser. Its own files are in `docs/mason/live/`:

| File | Does |
|---|---|
| `boot.js` | A plain script: picks where Pyodide and CodeMirror come from, writes CodeMirror's import map, loads `editor.css`, then starts `editor.js`. |
| `editor.js` | The page: the Building and Theme tabs, the example, style building and theme pickers, the problem list (each problem also under its line, with a one-tap fix), Reset and Download, the 3D view, **Render now**, and the edits the Reference pane makes. |
| `reference.js` | The Reference pane: which YAML key the cursor is on, what Mason's reference says about it, and the line edits behind its buttons. |
| `designs.js` | Saved designs: My designs, Save, the unsaved marker, the working copy, files (import, export, backup, restore) and share links, all in the browser's `localStorage`. |
| `layout.js` | The layout: three columns with a mouse; the touch layout on a touch screen (three resizable columns in landscape; picture-in-picture and sheet in portrait; switcher, key bar, the keyboard, full screen). |
| `worker.js` | The Web Worker: Pyodide, the bundle, the calls into `live.py`, and `read` (a Mason file's text from the unpacked bundle, for the style building picker). |
| `live.py` | The Python the worker runs (packed into the bundle as `mason_live.py`): `build` (check, compile, viewer data, with an edited theme when given), `check_theme`, `as_mapping` (a word's Mason line as a one-line YAML mapping, `yaml_parts.split`), `render_png`. Buildings are always read in the YAML form (`building.mason.yaml`). |
| `editor.css` | The page's layout. |

The page says `LIVE_BASE` where its script's folder goes; `docs/hooks.py`
puts the relative path to `mason/live/` there. After the build the hook
runs `blockrender.tools.site_live`, which writes into `<site>/mason/live/`
(all made from the repository at build time; none is committed):

| File | Holds |
|---|---|
| `manifest.json` | The file names below, the examples (each in the YAML form: its file, the file `mkdocs.yml` names as `source`, label, text and its folder's own themes), the theme names, each shared theme's text (`theme_texts`: each style's, then the library's, the first of a name kept, as Mason finds them), and the themes of each folder below a style's (`folder_themes`: `{folder: {name: text}}`, such as `scenes/colour-themes/azurhold`), for the Theme tab of a building opened from a module page or the style building picker, and that picker's list (`buildings`: `[{style, title, buildings: [{label, file}]}]`, below). |
| `blockrender-<hash>.zip` | The library's `.py` and `.theme` files (not `blockrender/tools/`), every Mason, theme and `.variant.toml` file under `scenes/` (each style's `scenes/<style>/*.theme` among them, and the files a building stamps or names, such as a twin-tower castle's tower file), each example's folder's Mason and theme files, and `mason_live.py`, in the repository's layout, so Mason finds its themes and files as it does here. |
| `looks-<hash>.json` | `export.viewer_looks()` less its PNG: each block's viewer colours and texture tiles, worked out with numpy and Pillow at build time. |
| `atlas-<hash>.png` | The texture tiles. |
| `viewer.html` | `blockrender/viewer.html` with no build in it, and a style that hides its panel (and its fold tab) when the page puts it in the picture-in-picture and keeps its compact hover box clear of the 3D view's fold button. |
| `reference-<hash>.json` | Mason's reference as data (`python -m blockrender.mason reference --json`, [Mason](mason.md)): each word's "Means" text from the Words table, its example in the YAML form, its keys with their value kinds and choices, its other names, the sections its row links to, the ladder steps that add it, and its group (with the top-level `groups`, each group's words in the Words table's order, in sets by the module that reads them). A step whose iso picture the built site has (`styles/.../mason_<stem>_iso.webp`, which the Styles pages copy in) gets `image`, the picture's path from `mason/live/`; a build with no renders (pull request CI) has none. |

The examples are listed in `mkdocs.yml` under `extra: mason_live:
examples:` (`file`, relative to the repo root, and `label`); the first is
shown on load. A missing file fails the build. The page edits buildings in
Mason's YAML form only, so each example is shown as YAML: a `.mason.yaml`
example as it is, a `.mason` example by its `.mason.yaml` twin beside it
when there is one, else written as YAML at build time
(`yaml_form.to_yaml`, never in the browser); a test holds every listed
example's YAML to the same blocks as the file it comes from. The same command writes the
files without MkDocs:

```
python -m blockrender.tools site-live --out /tmp/live --example scenes/examples/mason/step07_chimney.mason.yaml
```

(`--site <built site>` adds the ladder pictures that site has to the
reference; the site build passes its own.)

How the page works:

- The worker loads Pyodide (version pinned in `boot.js`, from the jsDelivr
  CDN), unpacks the bundle and imports `mason_live`. Importing the library
  needs neither numpy nor Pillow (they are imported on first use), and the
  viewer's data takes its colours and tiles from the looks table, so the
  live path loads neither.
- 300 ms after the typing stops, `build` runs Mason's own check
  (`check.py`); each problem is underlined on its line and listed with a
  button to go to it. When the check passes it compiles the text
  (`compile_text`, with the example's folder as the file's folder) and
  makes the viewer's data; the page hands that to the viewer in the frame
  (`window.viewer.load`), which keeps its camera. A compiler error (a box
  that doesn't fit its site) is shown as a problem too. Only the newest
  text is built: an answer that arrives after more typing is dropped.
- **The Building tab** is YAML only, highlighted by CodeMirror's YAML
  language; the worker checks and compiles it as a `.mason.yaml` file, so
  every problem's line is the YAML's.
- **Theme** builds the text with the YAML form's top-level `theme:` key
  replaced (or added before the first line that is not a note); a
  `theme:` under a building entry is indented and left alone, and the
  text in the editor is not changed.
- **The Theme tab** holds the theme the building is built in: the one
  picked in **Theme**, else the one the building's `theme:` line names
  (loaded once it has built), its text from the manifest (the example's
  folder, or the building's folder's `folder_themes`, first). Editing it marks the tab *(edited)* and shows **Reset**,
  which loads the text again. An edited theme is built like this: the
  worker writes it beside the building, in the example's folder in
  Pyodide's file system, as `<name>-live.theme`, reads it on its own
  (`load_theme`, which stops at the theme's first mistake: only that one
  is listed), then compiles the building with `theme: <name>-live`. The
  house's folder is where Mason looks first, so the bundled
  `<name>.theme` is untouched, and a `theme: seaside` line in the edited
  theme still finds the bundled seaside. Messages say
  `<name>.theme (edited)` for the scratch file and never list it as a
  theme. Each problem carries its file: the building's and the edited
  theme's are underlined in their tab; one in a bundled theme (the base
  an edited theme starts from) is listed with its file name only.
- **Download** saves the tab shown as a file (`<example>.mason.yaml` or
  `<theme>.theme`).
- **Style building**, beside **Example**, opens any building a module
  page links to with **Open in the live editor**, without going back to
  that page. The manifest's `buildings` (`site_live.style_buildings`)
  lists each one under its Styles manifest, with the name and file that
  page's link gives it (`site.mason_titles`): the groups in the Styles
  order (greymantle, palespire, frosthaven, then the examples folder's
  Mason ladder), each group alphabetical with numbers in order (step 2
  before step 10). It holds no building text: the worker reads the file
  from the bundle it already unpacked (`{type: 'read', file}`), so the
  manifest grows by about 30 kB, not by every building. The picked
  building then opens through the same `open` as an example, with the
  content a module page's share link holds (`building`, `file`, no theme
  or title), so it gets its folder's themes and the files it names just
  as the link does; unsaved changes to what was open are put aside with
  **Bring them back**, as for an example. A pick made while Python is
  still starting opens once it has started. The button is a select-like
  button that opens a list to filter: a search box (every word must
  appear in the building's name, its group's title or its path; accents
  and case ignored), the buildings under a sticky heading per group with
  its count, arrow keys and Enter to pick, Escape to close. It names the
  open building when that is one of the list's files, and is blank for
  a building of the visitor's own (the **Example** picker then shows
  `—` in place of *Your own building*). A city (`kind = "city"`) gets a
  group, titled `<city> (<style> city)`, only for a `[[module]]` of its
  own with a Mason building; its buildings are its style's modules, so
  today no city has one. The examples folder's buildings (the Mason
  ladder) are listed too, as its module pages link to them; the
  **Example** picker keeps its short list from `mkdocs.yml`.
- **Saved designs** (`designs.js`) need no server: they live in the
  browser's `localStorage`. localStorage rather than IndexedDB, because a
  design is a few kB of text and the working copy has to be written as
  the page closes, which only a synchronous store allows. Every site on
  the same `github.io` host shares one storage, so every key starts
  `minecraft-render:mason-live:v1:`:

    | Key | Holds |
    |---|---|
    | `…design:<id>` | One saved design: `{v, id, name, created, changed, building, file, title, theme, themeName, themeText}`. Times are in ms; `theme` is the **Theme** picker (`""` for "As the file says"), `themeText` the Theme tab's text when edited, else `null`; `file` and `title` are the example or style building it came from (`""` for a building of the visitor's own). |
    | `…thumb:<id>` | `{v, src}`: a 160×120 JPEG data URL of the 3D view when it was saved (the viewer keeps its drawing buffer). Written after the design, and left out when it doesn't fit. |
    | `…working` | The working copy, `{v, at, id, name, base, content}`, written 800 ms after each change and when the page is hidden or closed. `base` is a fingerprint of the content as last opened or saved; the design has unsaved changes when the content's fingerprint differs. |
    | `…previous` | The unsaved work put aside when something else was opened. |

    Every record carries `v` (now 1). A reader passes each record through
    `migrate()`, where a later format adds its steps, and skips one from
    a newer page; the `v1` in the prefix lets a later format keep its own
    keys while it reads these. On load the page opens a share link if
    there is one, else the working copy (with a toast offering the
    example instead), else the first example. Opening a design, an
    example, a file or a link while the open one has unsaved changes
    writes them to `previous` and offers them back in a toast; Delete
    deletes and offers Undo (the record kept in memory) rather than
    asking first. The first save asks for persistent storage
    (`navigator.storage.persist()`). A write that fails (the storage is
    full, `QuotaExceededError`, or unavailable, as in some private
    windows) says so and changes nothing else; the editor's text is never
    touched.

    A **backup** is `{format: "minecraft-render/mason-live-backup", v,
    exported, designs: [design with thumb]}`; restoring merges: a design
    whose id is here with the same content, or with the same name and
    content, is skipped, and a name already taken gets ` (2)`. A **share
    link** is the page's address with `#design=1z.<data>`: the JSON
    `{v, n (name), b (building), f (file), t (theme), tn, tt (edited
    theme)}`, compressed with `CompressionStream('deflate-raw')` and
    written as base64url (`1j.` and no compression where the browser has
    no `CompressionStream`). The fragment never reaches the server. The
    page opens the link as an unsaved design and then takes the fragment
    out of the address, so a reload keeps the visitor's working copy.
  The address bar never follows the typing: a link is made only when
  asked for (**Copy share link**) or by a module page (below).
- **Render now** starts a second worker the first time, loads numpy and
  Pillow into it (`pyodide.loadPackage`), and draws what
  `python -m blockrender.mason render` draws (iso from the front left, no
  labels), so the live view keeps working while it draws. If numpy or
  Pillow can't be loaded, it says so.
- **Problems under their line**: each problem of the building or the
  edited theme is also shown under its line. When Mason's message ends
  "Did you mean 'x'?", a **Fix** button (there and in the list) replaces
  the quoted word just before it (`'gabel'`, `'stone brickz'`, the key
  `'chimny'`) with x: at the problem's column when the word is there,
  else where it first appears on the line.
- **The Reference pane** loads `reference-<hash>.json` and follows the
  Building tab's cursor: the YAML key under it, found from the lines'
  indentation and, inside a `{ }` mapping, the part the cursor is in, so
  `roof:` shows the roof and `style: gable` under it (or in its `{ }`)
  shows `roof.style`. Names Mason reads as a word (`porch`, `window`)
  show that word. It shows only what the reference says: the summary
  (its first sentences, **More** for the rest, with its own links into
  [Mason](mason.md)), the key's choices to tap, the keys table, the
  example, the ladder steps (with their pictures when the site has them,
  else their notes alone) and links to the Words table and the sections
  the row links to. Tapping a choice sets that key on the word's line in
  the building the cursor is in: in its `{ }` mapping, on its line under
  it, or, on a line written as Mason words, in the mapping
  `as_mapping` makes of it (a line that doesn't split says so and is left
  alone); a word with no line yet gets one. **Insert** adds the example
  at the end of the building's entry (a whole-file word before
  `buildings:`), indented as its keys are; **Replace my line** (when the
  word is there) replaces that line and the lines under it. The edits
  are typing as far as the page is concerned: checked and built the
  same way, undone with Undo. **Pin** keeps the word wherever the cursor
  goes. With the cursor on no key (and nothing pinned) the pane shows
  its home: every word, in the reference's `groups` (by the module of
  Mason's that reads it, `MODULE_GROUP` in `reference.py`; the
  structures' words under the building they belong to), each with its
  summary as one line, a dot on the words the building uses (its
  top-level and entry keys); the long groups start folded. The search
  box filters the list as it is typed, by name or other name; Enter
  opens the word (pinned) when the name is whole or one is left. ‹, or ✕
  on a word's page, goes back to the list; ✕ on the list hides the pane
  (**Reference** in the bar, or **Docs**, brings it back). The pane's
  buttons don't take the focus, so an on-screen keyboard stays up.
- **The touch layout** (`layout.js`), on a touch screen (a coarse
  pointer; `?layout=touch` or `?layout=desktop` forces one): 18 px text,
  targets at least 44 px, an **Edit / 3D / Docs** switcher and **Split**,
  and a key bar under the editor for what an on-screen keyboard hides:
  indent and outdent, `- `, `:`, `{ }` and `[ ]` (the cursor between),
  `,`, `#`, Undo, Redo, the cursor left and right, and **Check now**
  (build without waiting); its buttons never take the focus, so the
  keyboard stays up.
  - **Landscape**: three columns, editor | 3D | Reference (40/35/25 by
    default), with dividers to drag (no column under 14 %; a double-tap
    resets; the widths are kept in `sessionStorage` for the tab). Split
    (the default) shows all three; Edit the editor and the Reference;
    3D or Docs one pane; the same button again goes back to Split.
    `layout.js` sets the grid's columns from the panes shown.
  - **Portrait**: the editor full width, the 3D view a picture-in-picture
    at its top right (its own panel hidden; tap it for the 3D view
    alone), the Reference a sheet across the bottom, folded to its
    first lines and opened by its handle. The sheet stops above the key
    bar, and the editor (Split, Edit) or the 3D view (3D) stops above
    the sheet (its height measured with a `ResizeObserver`; the 3D view
    in a 0.2 s transition).
  - **Portrait or landscape** follows the window's shape, except while
    typing: a keyboard that shrinks the window would make a portrait
    window look landscape, so it is kept (or, if the width changed,
    taken from the screen's shape).
  - **The keyboard**: the app is sized to the visible part of the window
    (`window.visualViewport`, its `resize` and `scroll` events). While
    an editor or a text box of the app has the focus and the visible
    height is more than 120 px under the tallest seen in that
    orientation, the keyboard is taken to be up: the app is pinned
    (`position: fixed`) over the visible part, above the keyboard, and
    a placeholder keeps the page's length; the bar is one slim row with
    no status line, the problem list moves above the key bar, which
    sits on the keyboard, the portrait picture-in-picture hides and the
    folded sheet is one row, and the editor scrolls its cursor's line
    (and a problem under it) back into sight. Under 700 px of visible
    height the bar is slim even without a keyboard. The page's viewport
    tag says `interactive-widget=resizes-content` (added by
    `docs/hooks.py`), so where the browser supports it the keyboard
    shrinks the window instead of covering it; `?keyboard=overlay`
    tries Chrome's VirtualKeyboard API instead (the keyboard over the
    page, its height from `navigator.virtualKeyboard.boundingRect`).
  - **Full screen** (⛶ in the bar): `requestFullscreen` on the page
    (the whole document, so the toasts and the My designs panel come
    along) and a focus mode that hides the site's header, tabs, footer,
    sidebars and the page's text and pins the app over the window.
    Where full screen is refused (iOS Safari, a headless browser), the
    focus mode alone. ✕, Esc, or leaving the browser's full screen ends
    both. The choice is kept in `sessionStorage`; after a reload it
    comes back as focus mode (full screen needs a tap).
  - **The 3D view's framing**: whenever the view's shape changes
    (columns, the keyboard, the sheet, the picture-in-picture) the
    camera moves so the building fits: the viewer's lens is fixed top
    to bottom, so what fits across goes with the width over the height.
    The distance is the viewer's own framing (for a view at least that
    wide) times `max(1, FIT_ASPECT × height / width)` (`FIT_ASPECT` =
    1.1 in `layout.js`), applied as a ratio, so the angle and any zoom
    of the visitor's are kept. The viewer's own panel hides in the
    picture-in-picture and while typing.

  With a mouse the three panes sit side by side, the Reference a column
  on the right. Each folds to a 28 px strip (its name written down it
  and a chevron) with its fold button (‹ beside Download, ›‹ over the
  3D view's top right corner, › beside the Reference's ✕); the strip, a
  button, opens it again, and the focus moves between the two. The grid
  takes its columns from `--ml-c1` to `--ml-c3`, which a folded pane
  sets to 28 px (`ml-fold-left`, `ml-fold-right`, `ml-fold-ref` on the
  app), so the others share the room and the 3D frame resizes. The last
  pane open can't fold (its button is disabled), and closing the
  Reference (✕) when the others are folded opens the 3D view. Reference
  in the bar opens a folded Reference; Docs does too. The folds are
  kept in `localStorage` (`…:folds`); the touch layout ignores them and
  hides the fold buttons. While the 3D view is folded, My designs keeps
  no thumbnail. The viewer's own panel folds too (Exports, Browser
  viewer); the viewer's hover box in the compact layout stops short of
  the ›‹ button (`VIEWER_PIP` in `site_live.py`).
- Without CodeMirror (the CDN blocked) the editor is a plain text box: the
  problems are listed but not underlined; the Reference pane, the key bar
  and the fixes in the list still work.

For a local test or a mirror the page takes `?pyodide=<folder holding
pyodide.mjs>` and `?codemirror=<URL pattern with {name}, {version} and
{path}>` (or `?codemirror=none` for the plain text box); serve the built
site with `python -m http.server`.

### Links to the live editor

Every module page with a Mason building in the YAML form links to the
live editor: an **Open in the live editor** button under the summary (the
module's first such file, its own, else a variant's) and, in *Mason
source*, a link beside each `.mason.yaml` file's download link (in a
variant's tab for the variant's file). Each link is a share link made at
site-build time (`site_live.share_code`, the same format as **Copy share
link**: `#design=1z.` and the raw-deflated JSON `{v, n, b, f, t}` in
base64url), so it needs no server and nothing new in the page: `n` is the
module's title (`<module> (<file stem>)` for a module's second file,
`<module>, <variant>` for a variant's), `b` the file's text, `f` its path
from the repository root and `t` empty ("As the file says"). The editor
opens it as an unsaved design, compiled in the file's folder, where the
bundle has every theme and file that folder has, so it builds the same
blocks as `python -m blockrender.mason build` (a test compiles every
linked building from the bundle and compares). The link is relative to the
page (`../../../mason/editor/#design=...`, `editor.html` without
`use_directory_urls`). The longest is about 5,600 characters.

A file the editor can't open gets no link: a `.variant.toml` (a building
and its changes) and Mason lines (`.mason`). A module built only in Python
(no Mason file) has neither the button nor the link; the consistency check
(C6) allows that only for the modules in its `PYTHON_ONLY` list, which may
only shrink.

## Python API

```python
from blockrender.tools import site

pages = site.generate(root=None, renders=None, repo_url=None, directory_urls=True)
pages.files      # {docs path: str} Markdown pages and SUMMARY.md
pages.copies     # {docs path: absolute source path} exports (and non-PNG images) to copy
pages.images     # {docs path of a .webp: absolute source PNG} renders to convert (S14)
pages.convert(cache_dir, jobs=None)   # make the WebPs in a cache folder, in parallel
                                      # -> {docs path: path of its .webp}
pages.write(out_dir, jobs=None)       # write pages, copies and WebPs into a folder

site.site_image(path)        # the path the site shows a render at ('x.png' -> 'x.webp')
site.to_webp(src, dest)      # one lossless, pixel-identical WebP
site.convert_images(pairs, jobs=None)  # [(src, dest)] on `jobs` processes (default: every core)
site.webp_cache_dir(renders) # the cache folder mkdocs build uses for a renders folder

site.REDIRECTS         # {old page folder: new page folder}, from the site root
site.redirect_files(site_url=None, directory_urls=True)
                       # {old folder/index.html: stub HTML} (S12)

from blockrender.tools import site_live

site_live.build(root=REPO, examples=())   # {file name: bytes}, manifest.json included
site_live.write(out_dir, root=REPO, examples=())
site_live.share_code(name, building, file='', theme='')   # '1z.<data>': after '#design=' in the editor's address
```
