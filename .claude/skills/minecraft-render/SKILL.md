---
name: minecraft-render
description: Render Minecraft builds as PNG images (3D views, front/side/top elevations, cutaways) and export them as 3D files (Litematica, structure block, browser viewer) with this repo's blockrender library. Use for any request to render, visualize, compare or export a Minecraft build design.
---

# Minecraft build renderer

Use this repo's `blockrender` library for every Minecraft build render instead of writing a one-off script. Read CLAUDE.md, README.md and docs/tools/blockrender.md first: they hold the coordinate system, style rules and scene conventions.

## Setup
- `pip install -r requirements.txt` (Pillow and numpy only; add `--break-system-packages` if pip requires it).
- If the repo isn't in the session yet, attach `derekwinters/minecraft-render` with push access and clone it.
- The user's standing preference: delegate development work in the repo to a development or implementation agent rather than editing directly, and pass it CLAUDE.md's conventions.

## Repo workflow
- `main` holds only the library and generic examples (`scenes/examples/`).
- Each build has its own branch `build/<build-name>` and its own pull request into main. Its scenes live in `scenes/<build-name>/`, with a README (as-built numbers, decisions, open estimates) and, where the build has one, DESIGN_NOTES.md (principles, preferences, rejected ideas). Read both before working on a build.
- To continue a build, check out its branch. To start a new one, branch from main and open a new PR.
- Never commit rendered PNGs; `out/` is git-ignored. Re-render with `python -m blockrender scenes/<build-name>/<scene>.py`.
- Never put Claude session links or claude.ai URLs in commits, PR bodies or docs.

## Faithfulness
- When rendering what the user has actually built, use only numbers the user gave or that were counted from their screenshots. Never invent heights, widths or depths.
- Tag every scene constant with its source (USER, COUNT, ESTIMATE) and tell the user which values are still estimates.
- Ask for a specific missing measurement rather than guessing. Counting blocks along smooth blocks (polished tuff, polished deepslate) in a screenshot is a reliable way to measure heights. The user counts rows from 1, the first block above the walkway.
- Design studies and variants may use proposals, but say clearly which parts are proposals.
- Ask questions in plain text; the question dialog doesn't work for this user.

## 3D models
- When the user wants something to build from or to paste, export the scene's World with `blockrender.export` (see docs/tools/exports.md): a Litematica `.litematic`, a structure-block `.nbt` and a self-contained HTML viewer with a layer slider.
- Pass a `Placement` so the files are in the user's world coordinates, and give the user the paste corner (minimum X, Y, Z) printed in `<name>_placement.txt`.
- Check the export: `python -m blockrender.export --info <file>` must show the same block count as the World, the placement note must list no unexpected unexported blocks, and open the viewer in headless Chromium (Playwright) to screenshot it and check the console.
- Minecraft is +X east, +Z south; the viewer shows the build as in game. The 2D renders draw x to the right when looking toward +z, which is mirrored left-right compared with the game.

## Delivering renders
- Open every PNG and check it before sending: nothing clipped, labels pointing at the right things and not overlapping.
- Send renders as files. For comparisons, send a side-by-side sheet plus the individual images.
- Keep the house style: light neutral background, three-tone shading, labels in white boxes with leader lines, subtle glow for lava and lights.
