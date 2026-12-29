# Style candidates

Twelve proposed looks for new whole styles, each meant as a peer of the three
styles on main (greymantle, palespire and dwarven), not a re-skin of one
building. Each candidate is told apart by its forms as much as its materials:
roof shape and pitch, plans, towers, openings and wall treatment.

| Candidate | Look | Theme (starts from) | Forms that set it apart |
|---|---|---|---|
| Sunreach | Sun-baked sandstone, orange terracotta corners | `sunreach.theme` (`sandstone`) | Flat roofs, set-back roof terraces, colonnades, octagonal domed tower |
| Saltmere | Light blue terracotta and white concrete harbour town | `saltmere.theme` (`seaside`) | Gables to the water, stone quays, railed balconies, round banded light |
| Hearthholm | Spruce and dark oak on cobblestone | `hearthholm.theme` (`birch`) | Steep turf roofs, low framed walls, dormers, jettied tower, palisade |
| Blossomvale | White calcite and cherry | `blossomvale.theme` (`cherry`) | Low hip roofs, verandas, podiums, pagoda, open pavilion |
| Embergate | Nether brick on blackstone | `embergate.theme` (`nether`) | Battered, buttressed, crenellated flat tops, slits, portcullis front |
| Mirehollow | Mud brick and mangrove | `mirehollow.theme` (`mud`) | Round plans, steep cones, mangrove root plinths, stilt hall |
| Kettleford | Red brick and oxidised copper | `kettleford.theme` (`brick`) | Tall narrow storeys, stone bands, copper hips and spires, clock tower |
| Voidcrest | End stone and purpur | `voidcrest.theme` (`purpur`) | Octagons, purpur pillar pilasters, needle spires, domed temple |
| Patinholt | Clean deepslate brick and oxidised copper | `patinholt.theme` (`copper`) | Tall narrow forms, very steep copper roofs and needle spires, copper pilasters, no arches |
| Sablecourt | Polished blackstone and gold | `sablecourt.theme` (`blackstone`) | Symmetrical facades, gold quoins and bands, giant colonnade, ziggurat tower, flat roofs |
| Azurhold | Lapis and quartz | `azurhold.theme` (`lapis`) | Porticoes of quartz pillars, temple front with a pediment, tiered tower under a cone dome |
| Capwold | End stone and warped | `capwold.theme` (`endstone`) | Round stalk plans under wide warped caps, mushroom tower, warped plinths |

How it differs from the existing styles: greymantle is weathered grey stone brick
with crow-stepped steep slate gables, corner turrets and diorite accents;
palespire is pale stone gothic with corner pilasters, recessed pointed panels
and clusters of spires; dwarven is heavy deepslate brick and tile with tuff
frames and copper. No candidate repeats their signature forms; Patinholt shares
deepslate and copper with dwarven but is tall, light and arch-free, under
steep copper roofs and spires.

## Files

- `<slug>/<slug>.theme`: the candidate's Mason theme. Most say `theme: <library
  theme>` and change a few parts, so the palette is in one place. The library
  themes are in `blockrender/mason/themes/`.
- `<slug>/house.mason.yaml`, `tower.mason.yaml`, `hall.mason.yaml`,
  `gate.mason.yaml`: the same four building types in every candidate, in Mason's
  YAML form, each with a note at its top saying what makes it that style.
- `boards.py`: stamps the four buildings side by side on the candidate's ground,
  labels the key materials and forms, and writes one board per candidate and the
  overview sheet.

## Swapping a material

Every board can be tried in another material without editing the theme: add a
`swap:` line to a building file (for example `swap: {sandstone: quartz
bricks}`), or to the candidate's theme to change every building at once.
What is made of the block (its stairs, slabs, walls, doors) follows it. See
"Swapping a material" in the Mason reference.

## Choosing one

A candidate that is picked becomes a style of its own: a folder
`scenes/<slug>/` with its own `style.toml`, its theme moved beside it, and its
buildings as modules. Until then they stay here together, so they can be
compared on one page.
