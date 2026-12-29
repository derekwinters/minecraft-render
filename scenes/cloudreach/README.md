# Cloudreach

*Cloudreach* is a concept for a city at cloud height: a city high above a
mountain, "maybe on a mountain but still way higher than the mountain"
(stated by the user). "Cloudreach" is a working name.

The first step, as asked, is the mountain alone, before any building. It is
written in plain Python with `blockrender`, not in Mason, because Mason has no
terrain words of that detail yet.

On `main` the style holds:

- **Mountain** (`mountain/`): the massif the city will float above, built by
  the style's terrain generator `terrain.py`. See `mountain/README.md`.

No buildings yet. The city is planned for the band from the cloud layer
(y 192, Minecraft's cloud height) up to about y 260, over the summit.

## Heights

The scenes use world Y as y, so every ruler and label reads as in the game.

| What | World Y | Source |
|---|---|---|
| Planned city top | about 260 | estimate (from the brief) |
| Cloud layer, the city's floor | 192 | stated by the user ("cloud height") |
| Summit | 164 | estimate |
| Snow line | about 116 to 126 | estimate |
| Forest line | about 88 | estimate |
| Foot of the massif | 40 | estimate |

The foot is below sea level (y 63) so that 124 blocks of relief still leave
28 blocks of open air between the summit and the clouds.

## Terrain generator

`terrain.py` turns a `MountainSpec` into a `World` (numpy only, a fixed
seed, so the same numbers always give the same mountain):

- a concave main cone, stretched outward along ridges with sharp crests
  (star-shaped contours, valleys between the ridges), its outline warped by
  noise;
- subpeaks and shoulders with rounded crowns, joined to the massif by a soft
  maximum so saddles form between them;
- crags and gullies that grow with height, a light thermal erosion pass that
  knocks down single-column spikes, rolling foothills, and a level skirt at
  the map edge;
- an optional tarn whose water level comes from the lowest ground on its rim;
- materials by altitude, steepness (a smoothed gradient, so terrace steps do
  not count as cliffs) and aspect: grass, podzol and coarse dirt low down,
  spruce forest thinning to a forest line, scree of gravel and andesite above
  it, layered rock (stone, andesite, deepslate, cobblestone bands 4 blocks
  thick) on steep faces, and snow above a ragged snow line that lies lower on
  slopes facing -z.

Only blocks that can be seen are placed: each column's top block and its side
down to its lowest neighbour (at least the block under the top), never the
solid inside. The 208 x 208 mountain is about 123,000 blocks.

It stays in the style folder for now. A generic heightmap-to-World helper
could move into `blockrender/` once a second style needs terrain.

Render with

```
python -m blockrender scenes/cloudreach/mountain/mountain.py
```
