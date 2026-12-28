# Tools

The tools that turn a Python scene into the pictures and files on this site.

| Tool | What it does |
|---|---|
| [blockrender library](blockrender.md) | `World`, views, `render`, labels, the coordinate system and the house style |
| [Writing a scene](writing-a-scene.md) | How a scene file is laid out, run and checked |
| [Adding a style](adding-a-style.md) | The steps from a new scene folder to its pages on this site |
| [Style manifest](style-manifest.md) | `style.toml`: how a style lists its modules, variants and whole-style renders, and how a city names the style it is built in |
| [Render CLI](render-cli.md) | `python -m blockrender.tools render`: renders styles from their manifests; `site-coverage` checks that every render is on the site |
| [Site pages](site-pages.md) | How the Styles and Cities pages are generated from the manifests and renders |
| [Module page layout](module-page.md) | The fixed sections of every module page, image kinds and what an empty section shows |
| [Exports](exports.md) | Litematica, structure block, OBJ and the browser 3D viewer |
| [Mason build language](mason.md) | Plain-text `.mason` files (or their `.mason.yaml` YAML form) for simple structures, grown one feature at a time; `python -m blockrender.mason build <file-or-folder>` draws their pictures and writes their 3D files; `python -m blockrender.tools label-report` measures their labels |
| [Mason greymantle inventory](mason-greymantle-inventory.md) | Which greymantle modules Mason can write today, and the words each still needs |
| [GitHub Actions](github-actions.md) | The reusable actions and workflows that render and publish the site |

Install the library's dependencies (Python 3, Pillow, numpy) with

```
pip install -r requirements.txt
```

and the docs toolchain, to build this site locally, with

```
pip install -r docs/requirements.txt
mkdocs serve          # or: mkdocs build --strict
```
