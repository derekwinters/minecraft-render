# Minecraft Render

Minecraft builds designed in Python or Mason and rendered as clean,
labelled pictures: textured isometric views, orthographic elevations with
block rulers, and cutaways. Each design can also be exported as a Litematica schematic, a
structure-block file or a browser 3D viewer, so it can be built in game.

Everything here is drawn by the repo's own `blockrender` library from
procedural textures; no Minecraft assets are used.

<div class="grid cards" markdown>

-   :material-castle:{ .lg .middle } **Styles**

    ---

    Every build style: its whole-style renders, then a page per building
    or structure with its own renders and downloads.

    [:octicons-arrow-right-24: Browse the styles](styles/index.md)

-   :material-home-city:{ .lg .middle } **Cities**

    ---

    Builds made in a style, such as Järngård in Greymantle: their ward
    layouts, site plans and proposals.

    [:octicons-arrow-right-24: Browse the cities](cities/index.md)

-   :material-wall:{ .lg .middle } **Mason**

    ---

    Describe a building in plain YAML (its size, walls, door, windows and
    roof) and get the same pictures, 3D viewer and schematics, with no
    Python.

    [:octicons-arrow-right-24: Start with Mason](mason/index.md)

-   :material-tools:{ .lg .middle } **Tools**

    ---

    The `blockrender` library, how to write a scene, the `style.toml`
    manifest, the render CLI, the exporters and the GitHub workflows.

    [:octicons-arrow-right-24: Read about the tools](tools/index.md)

</div>

## Words

Style
:   One look and palette and every build made in it, for example the
    greymantle stone style or the dwarven style, with optional whole-style
    renders such as a layout.

Module
:   One building or structure inside a style.

Variant
:   A material or colour alternative of a module, for example a spruce and a
    white pale oak cottage.

"Kit" is kept for code helpers such as `castlekit` or `cottage_kit.py`, never
for a design.

## How the site is made

Every style lives on `main` in `scenes/<style>/` with a
`style.toml` manifest. The site build renders every style from its
manifest ([Render CLI](tools/render-cli.md)) and generates the Styles
pages from the same manifests, so when a render tool improves, every picture
on the site is drawn again with it. Renders are never committed to the repo.
