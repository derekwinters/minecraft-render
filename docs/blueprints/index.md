# Blueprints

Each blueprint gets a section here: an overview page with its full renders
(the whole layout, ward or site), then one page per module with that
building's renders, its variants and its export downloads.

These pages are generated when the site is built, from each blueprint's
`blueprint.toml` manifest ([Blueprint manifest](../tools/blueprint-manifest.md))
and the images the [Render CLI](../tools/render-cli.md) draws from it. Adding
a blueprint to the site means adding a folder `scenes/<blueprint>/` with a
manifest; nothing in the docs needs editing by hand.

!!! note "Coming next"
    The page generator is not wired in yet, so no blueprints are listed.
