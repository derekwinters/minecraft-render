# Adding a style

A style appears on this site as soon as its folder has a
`style.toml`. No docs page is written by hand: the style page, one page
per module, the navigation and every image are generated
([Site pages](site-pages.md)).

1. **Make the folder and scenes.** Put the scenes in `scenes/<style>/`
   ([Writing a scene](writing-a-scene.md)). Each scene writes its PNGs, and
   any 3D exports, under `out/`.
2. **Write the manifest.** Add `scenes/<style>/style.toml` with a
   title, a one-line summary, a `[[module]]` per building or structure and,
   if the style has one, a `[[render]]` per whole-style render (several
   modules together, such as a layout)
   ([Style manifest](style-manifest.md)). A new building in an existing
   style is one more `[[module]]` in that style's manifest, with its scenes
   in a subfolder of the style:

    ```toml
    title = "Harbour Stone"
    summary = "Quays and boathouses in pale sandstone."

    [[render]]
    id = "harbour"
    scene = "harbour.py"
    outputs = ["out/harbour_*.png"]

    [[module]]
    id = "boathouse"
    title = "Boathouse"
    summary = "The covered dock and its winch room."
    scene = "boathouse/boathouse.py"
    outputs = ["out/boathouse_*.png"]
    exports = ["out/boathouse_3d/*.litematic", "out/boathouse_3d/*.nbt",
               "out/boathouse_3d/*_viewer.html"]
    ```

    A `README.md` next to the manifest becomes the style page's prose; a
    module's `readme` becomes the *Notes* section of its page. List
    `*_viewer.html` in a module's `exports` to embed the 3D viewer on its
    page, or in a variant's `exports` to embed that variant's viewer in its
    tab. Every module page has the same sections
    ([Module page layout](module-page.md)); a module's images are sorted into
    Views, Plans, Sections and cutaways and Layer-by-layer build by their
    `kind`.
3. **Check it.** `python -m blockrender.style check` validates every
   manifest and names the file and field of any problem.
4. **Render and preview.**

    ```
    python -m blockrender.tools render --style <style>
    mkdocs serve
    ```

    Open every render and check it (clipping, overlapping labels, labels that
    point at the wrong thing), then open the style's pages.
5. **List every render.** Every image the style's scenes write under
   `out/` must be listed by an `outputs` glob, or it never appears on the
   site, and the pull request check *Docs site includes every render* fails
   and names it. Intermediate images (tiles pasted into a comparison sheet)
   go under an `out/_<name>/` folder instead. Check it locally:

    ```
    python -m blockrender.tools render --all --clean
    python -m blockrender.tools site-coverage
    ```

6. **Open a pull request.** The site is rendered again from every manifest
   when the change reaches `main`.

Adding a module later is the same: add a `[[module]]` table, and its page and
navigation entry follow.

## Adding a city

A **city** is one specific build made in an existing style (Jarngard is a
city built in greymantle). Its layouts go in their own folder,
`scenes/<city>/`, with a `style.toml` that says what it is built in:

```toml
kind = "city"
style = "greymantle"
title = "Jarngard"
summary = "The walled-ward city built in the Greymantle style."

[[render]]
id = "ward"
title = "Ward 1"
scene = "ward1_scene.py"
outputs = ["out/ward_iso_gate.png", "out/ward_plan.png"]
```

The buildings stay modules of the style; the city's scenes import the style's
kits by putting `scenes/<style>/` on `sys.path`, and nothing in the style
imports from the city. The city gets a page in the site's Cities section,
linked to and from its style's page
([Style manifest](style-manifest.md#cities)). Steps 3 to 6 above apply as
they are (`python -m blockrender.tools render --style <city>`).
