---
name: minecraft-render
description: Render Minecraft builds as PNG images (3D views, front/side/top elevations, cutaways) and export them as 3D files (Litematica, structure block, Bedrock structure and behaviour pack, browser viewer) with this repo's blockrender library. Use for any request to render, visualize, compare or export a Minecraft build design.
---

# Minecraft build renderer

Use this repo's `blockrender` library for every Minecraft build render instead of writing a one-off script. Read CLAUDE.md, README.md and docs/tools/blockrender.md first: they hold the coordinate system, style rules and scene conventions.

## Setup
- `pip install -r requirements.txt` (Pillow and numpy only; add `--break-system-packages` if pip requires it).
- If the repo isn't in the session yet, attach `derekwinters/minecraft-render` with push access and clone it.
- The user's standing preference: delegate development work in the repo to a development or implementation agent rather than editing directly, and pass it CLAUDE.md's conventions.

## Repo workflow
- A look and palette is a **style** (`scenes/<style>/`, e.g. greymantle, dwarven), each building or structure in it a **module**, and a material or colour alternative of a module a **variant** ("kit" only names code helpers such as `castlekit`).
- Every style lives on `main` in `scenes/<style>/`, described by a `style.toml` manifest (docs/tools/style-manifest.md), next to the library and the generic examples (`scenes/examples/`). Its folder has a README (as-built numbers, decisions, open estimates) and, where it has one, DESIGN_NOTES.md (principles, preferences, rejected ideas). Read both before working on a style.
- A city is a specific build made in a style (Järngård is the walled-ward city built in greymantle): its layouts and ward renders (ward 1, ward 2, the site plan) live in `scenes/<city>/` with a `style.toml` that sets `kind = "city"` and `style = "<style>"`. Its buildings stay modules of the style; city scenes put `scenes/<style>/` on `sys.path` to use the style's kits, and nothing in a style imports from a city.
- All work goes on a branch with its own pull request into main (Conventional Commit title, squash merge); never push to main directly.
- Every module needs a Mason building in YAML (`.mason.yaml`, as its scene or in `mason`), so its docs page links to the live editor; `python -m blockrender.tools site-check` (CI) fails otherwise. The Python-only exception list (`PYTHON_ONLY` in `blockrender/tools/site_check.py`) must not grow.
- A new module or variant also needs an entry in the style's `style.toml` (`[[module]]` or `[[module.variants]]`: its scene, the PNGs it writes and its 3D exports), so the docs site shows it. A new style needs a new `scenes/<style>/style.toml`. Check with `python -m blockrender.style check` and render it with `python -m blockrender.tools render --style <slug>` (docs/tools/render-cli.md). On the module's page each image goes to the Views, Plans, Sections and cutaways or Layer-by-layer build section by its kind, inferred from the file name or set with `kind` on the output entry (docs/tools/module-page.md). Every PNG a style's scenes write must be listed in an `outputs` glob (intermediate tiles go under `out/_<name>/`); confirm with `python -m blockrender.tools render --all --clean` then `python -m blockrender.tools site-coverage`, the same check CI runs on every pull request.
- Never commit rendered PNGs; `out/` is git-ignored. Re-render with `python -m blockrender scenes/<style>/<scene>.py`.
- A building written in Mason needs no picture script. Write it in Mason's YAML form (`<name>.mason.yaml`, the default; short Mason phrases are fine as values, e.g. `- barrel, 5 from left, 0 from front` under `furniture:`); Mason lines (`.mason`) are the other form. `python -m blockrender.mason build <file-or-folder>` writes its standard pictures with automatic labels, the 3D viewer and the schematics (docs/tools/mason.md, "Seeing a file"). Titles, output names and an optional comparison with a Python building go in a `<stem>.mason.toml` sidecar, and the style.toml scene is the Mason file itself.
- Never put Claude session links or claude.ai URLs in commits, PR bodies or docs.

## Faithfulness
- When rendering what the user has actually built, use only numbers the user gave or that were counted from their screenshots. Never invent heights, widths or depths.
- Tag every scene constant with its source (USER, COUNT, ESTIMATE) and tell the user which values are still estimates.
- Ask for a specific missing measurement rather than guessing. Counting blocks along smooth blocks (polished tuff, polished deepslate) in a screenshot is a reliable way to measure heights. The user counts rows from 1, the first block above the walkway.
- Design studies and variants may use proposals, but say clearly which parts are proposals.
- Ask questions in plain text; the question dialog doesn't work for this user.

## 3D models
- When the user wants something to build from or to paste, export the scene's World with `blockrender.export` (see docs/tools/exports.md): a Litematica `.litematic`, a structure-block `.nbt`, the Bedrock `.mcstructure` and `_bedrock.mcpack` (written by default beside the Java files; `bedrock=False` opts out) and a self-contained HTML viewer with a layer slider. List the Bedrock files in the style's `exports` too.
- Pass a `Placement` so the files are in the user's world coordinates, and give the user the paste corner (minimum X, Y, Z) printed in `<name>_placement.txt`.
- Check the export: `python -m blockrender.export --info <file>` must show the same block count as the World, the placement note must list no unexpected unexported blocks, and open the viewer in headless Chromium (Playwright) to screenshot it and check the console.
- Minecraft is +X east, +Z south; the viewer and every 2D render show the build as in game (world-true): seen from the front (looking toward +z), +x runs to the left. Left and right in view names and Mason words mean -x and +x. A World whose export is placed mirrored (`Placement(mirror_x=True)`) is drawn with `mirrored(camera)`, so its pictures still match the game.

## Delivering renders
- Open every PNG and check it before sending: nothing clipped, labels pointing at the right things and not overlapping.
- Send renders as files. For comparisons, send a side-by-side sheet plus the individual images.
- Keep the house style: light neutral background, three-tone shading, labels in white boxes with leader lines, subtle glow for lava and lights.
