# Adding a blueprint

A blueprint appears on this site as soon as its folder has a
`blueprint.toml`. No docs page is written by hand: the overview page, one page
per module, the navigation and every image are generated
([Site pages](site-pages.md)).

1. **Make the folder and scenes.** Put the scenes in `scenes/<blueprint>/`
   ([Writing a scene](writing-a-scene.md)). Each scene writes its PNGs, and
   any 3D exports, under `out/`.
2. **Write the manifest.** Add `scenes/<blueprint>/blueprint.toml` with a
   title, a one-line summary, at least one `[[render]]` (the full render of
   the whole design) and a `[[module]]` per building
   ([Blueprint manifest](blueprint-manifest.md)):

    ```toml
    title = "Cliff Dock"
    summary = "A boathouse cut into a cliff face."

    [[render]]
    id = "site"
    scene = "cliff_dock.py"
    outputs = ["out/cliff_dock_*.png"]

    [[module]]
    id = "boathouse"
    title = "Boathouse"
    summary = "The covered dock and its winch room."
    scene = "export_dock.py"
    outputs = ["out/boathouse_*.png"]
    exports = ["out/dock_3d/*.litematic", "out/dock_3d/*.nbt",
               "out/dock_3d/*_viewer.html"]
    ```

    A `README.md` next to the manifest becomes the overview page's prose; a
    module's `readme` becomes the *Notes* section of its page. List
    `*_viewer.html` in a module's `exports` to embed the 3D viewer on its
    page, or in a variant's `exports` to embed that variant's viewer in its
    tab. Every module page has the same sections
    ([Module page layout](module-page.md)); a module's images are sorted into
    Views, Plans, Sections and cutaways and Layer-by-layer build by their
    `kind`.
3. **Check it.** `python -m blockrender.blueprint check` validates every
   manifest and names the file and field of any problem.
4. **Render and preview.**

    ```
    python -m blockrender.tools render --blueprint <blueprint>
    mkdocs serve
    ```

    Open every render and check it (clipping, overlapping labels, labels that
    point at the wrong thing), then open the blueprint's pages.
5. **List every render.** Every image the blueprint's scenes write under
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
