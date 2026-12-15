# Minecraft Render

Minecraft builds designed in Python and rendered as clean, labelled pictures:
textured isometric views, orthographic elevations with block rulers, and
cutaways. Each design can also be exported as a Litematica schematic, a
structure-block file or a browser 3D viewer, so it can be built in game.

Everything here is drawn by the repo's own `blockrender` library from
procedural textures; no Minecraft assets are used.

<div class="grid cards" markdown>

-   :material-castle:{ .lg .middle } **Blueprints**

    ---

    Every design: a full render of the whole blueprint, then a page per
    building with its own renders and downloads.

    [:octicons-arrow-right-24: Browse the blueprints](blueprints/index.md)

-   :material-tools:{ .lg .middle } **Tools**

    ---

    The `blockrender` library, how to write a scene, the `blueprint.toml`
    manifest, the render CLI, the exporters and the GitHub workflows.

    [:octicons-arrow-right-24: Read about the tools](tools/index.md)

</div>

## Words

Blueprint
:   A complete design with one or more full renders (layout, ward or site)
    and its buildings, for example the modular castle or the cliff dock.

Module
:   One building inside a blueprint.

Variant
:   A material or colour alternative of a module, for example a spruce and a
    white pale oak cottage.

"Kit" is kept for code helpers such as `castlekit` or `cottage_kit.py`, never
for a design.

## How the site is made

Every blueprint lives on `main` in `scenes/<blueprint>/` with a
`blueprint.toml` manifest. The site build renders every blueprint from its
manifest ([Render CLI](tools/render-cli.md)) and generates the Blueprints
pages from the same manifests, so when a render tool improves, every picture
on the site is drawn again with it. Renders are never committed to the repo.
