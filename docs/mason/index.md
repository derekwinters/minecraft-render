# Mason

Mason is a plain description of a building. You say what the building
is: its size, where it stands, its walls, door, windows and roof. Mason
builds it and draws the same pictures as the Python scenes: labelled
isometric views, elevations with rulers, sections, the layer-by-layer 3D
viewer, and Litematica and structure-block schematics. You write no
Python and no coordinates.

The easiest way to write Mason is YAML: a file named `*.mason.yaml`.
The words said once for the whole plot go at the top, then `buildings:`
lists one entry per building:

```yaml
# house.mason.yaml
site: 1x1 chunks                     # a 16 x 16 plot of grass
yard: grass, dirt path to the door

buildings:
  - name: house
    box: {wide: 7, deep: 5, tall: 4} # the size in blocks
    walls: stone bricks
    door: {wall: front, block: oak}
    windows: {per wall: 2, block: glass panes}
    roof: {style: gable, block: oak}
```

One command builds it:

```
python -m blockrender.mason build house.mason.yaml
```

Each label in a picture is a short caption of the part it points at,
made from its line (or the line's own `label`). Here is
step 113 of the language ladder, a house, a shed, a back room and a
workshop on one plot, written in YAML:

[![Step 113: four buildings on one plot, written as a YAML list of buildings](../styles/examples/mason-step113-yaml/mason_step113_yaml_iso.webp){ loading=lazy .no-lightbox }](../styles/examples/mason-step113-yaml/index.md)

YAML is Mason's default form: every step of the language ladder and
every greymantle module is a `.mason.yaml` file. A value may be a short
Mason phrase where that reads better than a mapping (`chimney: back
right, bricks`; under `furniture:`, `- barrel, 5 from left, 0 from
front`). Mason has a second form, Mason lines (`*.mason`): one word a
line, such as `box: 7 wide, 5 deep, 4 tall`. It reads the same and builds
exactly the same blocks; `python -m blockrender.mason to-mason` and
`to-yaml` turn one form into the other. These pages lead with YAML.

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Getting started**

    ---

    Write your first file, build it, add a second building, change
    materials with a theme and `swap`, and look up a word's keys.

    [:octicons-arrow-right-24: Start building](getting-started.md)

-   :material-pencil-box-outline:{ .lg .middle } **Live editor**

    ---

    Write Mason in the browser: mistakes underlined as you type, the
    building in 3D, any theme, and the full picture on demand.

    [:octicons-arrow-right-24: Open the editor](editor.md)

-   :material-book-open-variant:{ .lg .middle } **Language reference**

    ---

    Every word, the YAML form in full, themes and swaps, errors, the
    build command's outputs, and the log of how the language grew.

    [:octicons-arrow-right-24: Read the reference](../tools/mason.md)

-   :material-content-copy:{ .lg .middle } **Examples**

    ---

    The greymantle buildings written in Mason's YAML form, each with its
    picture and the path of the file to copy from.

    [:octicons-arrow-right-24: Browse the examples](examples.md)

-   :material-clipboard-list-outline:{ .lg .middle } **Greymantle inventory**

    ---

    Which greymantle modules Mason can write today, and the words each
    still needs.

    [:octicons-arrow-right-24: See the inventory](../tools/mason-greymantle-inventory.md)

</div>

## Where Mason buildings appear on this site

A Mason building is listed in its style's `style.toml` like any scene,
so its renders and downloads appear on the style's page. A module built
from a Mason file also shows the file itself on its module page, under
*Mason source*, read from the repository each time the site is built (see
[Module page layout](../tools/module-page.md)). The greymantle Mason
buildings are on the [Greymantle](../styles/greymantle/index.md) page,
and the [examples](examples.md) link to each one's module page; the
language ladder, one step a feature, is on the
[Examples](../styles/examples/index.md) page.
