# Colour theme ideas

Twelve colour palettes kept as ideas for future styles, beside the styles on
main (greymantle, palespire and dwarven). Each is a Mason theme: what the
walls, corners, trim, roofs, floors and doors of a Mason building are made of
when its own file doesn't say. The boards show each palette on the same four
buildings, a house, a tower, a hall and a gate; those buildings only show the
colours, and their shapes are placeholders, not settled building styles. The
building styles to go with a palette are still to be designed.

| Theme | Colours | Theme file (starts from) |
|---|---|---|
| Sunreach | Warm sand: sandstone, smooth sandstone and orange terracotta. | `sunreach.theme` (`sandstone`) |
| Saltmere | Harbour blue and white: light blue terracotta, white concrete, spruce. | `saltmere.theme` (`seaside`) |
| Hearthholm | Dark timber and turf: spruce, dark oak, cobblestone, mossy green roofs. | `hearthholm.theme` (`birch`) |
| Blossomvale | Blossom white and pink: calcite, quartz and cherry. | `blossomvale.theme` (`cherry`) |
| Embergate | Ember red and black: nether bricks, red nether bricks, blackstone. | `embergate.theme` (`nether`) |
| Mirehollow | Marsh brown and red: mud bricks, packed mud, mangrove. | `mirehollow.theme` (`mud`) |
| Kettleford | Red brick and green copper: bricks, stone bricks, quartz, oxidised copper. | `kettleford.theme` (`brick`) |
| Voidcrest | Pale yellow and lilac: end stone bricks and purpur. | `voidcrest.theme` (`purpur`) |
| Patinholt | Dark slate and verdigris: deepslate bricks and oxidised copper. | `patinholt.theme` (`copper`) |
| Sablecourt | Black and gold: polished blackstone bricks and gold blocks. | `sablecourt.theme` (`blackstone`) |
| Azurhold | Royal blue and white: lapis, quartz and a touch of gold. | `azurhold.theme` (`lapis`) |
| Capwold | Teal on cream: end stone bricks and warped wood. | `capwold.theme` (`endstone`) |

## Files

- `<slug>/<slug>.theme`: the Mason theme. Most say `theme: <library theme>`
  and change a few parts; the library themes are in
  `blockrender/mason/themes/`.
- `<slug>/house.mason.yaml`, `tower.mason.yaml`, `hall.mason.yaml`,
  `gate.mason.yaml`: placeholder buildings in Mason's YAML form that use the
  theme.
- `boards.py`: stamps the four buildings side by side on the theme's ground,
  labels its materials, and writes one board per theme and the overview.

## Using a theme

Any Mason building can use one: copy the theme file beside the building's
file and say `theme: <slug>`. To try another material without editing the
theme, add a `swap:` line (for example `swap: {sandstone: quartz bricks}`);
what is made of the block (its stairs, slabs, walls, doors) follows it. See
"Themes" and "Swapping a material" in the Mason reference.

## Turning one into a style

A palette that is picked becomes a style of its own: a folder `scenes/<slug>/`
with its own `style.toml`, the theme moved beside it, and buildings designed
for it as modules.
