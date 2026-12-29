# Cloudreach

*Cloudreach* is a concept for a city at cloud height: a city high above a
mountain, "maybe on a mountain but still way higher than the mountain"
(stated by the user). "Cloudreach" is a working name.

The first step, as asked, was the mountain alone, before any building. Then,
as asked ("Make 4 cloud city concepts"), four city concepts stand on that
same, unchanged mountain, each answering a different question: how does the
city relate to the peak? Everything is plain Python with `blockrender`, not
Mason, because Mason has no terrain words of that detail yet.

On `main` the style holds:

- **Mountain** (`mountain/`): the massif under the cities, built by the
  style's terrain generator `terrain.py`. See `mountain/README.md`.
- **Four city concepts**, one module each, on shared builders in
  `citykit.py`: `driftholm/`, `highstilt/`, `tetherfall/`, `needlecrown/`.
- **The comparison sheet** (`compare.py`): the four side by side from the
  same camera at one scale.

## The four concepts

| # | Concept | How it meets the mountain | Lowest city floor | Top | Materials |
|---|---|---|---|---|---|
| 1 | **Driftholm** | Floats: six isles with rock undersides and stalactites, joined by bridges; nothing touches the mountain | y 232 (gate isle; others 238 to 258) | y 299 (great tower) | white calcite and quartz, teal copper roofs, gold, gardens |
| 2 | **Highstilt** | Stands: one deck on six slender legs from the shoulders and ridge crests | y 236 (deck; acropolis 248) | y 302 (clock tower) | terracotta, brick, packed mud, red roofs, copper domes, granite legs |
| 3 | **Tetherfall** | Is held down: a citadel floating beside the peak, chained to the shoulders and a ridge; a lift and spiral stair climb from the summit | y 252 (outer ring; inner ward 262) | y 303 (keep spire) | blackstone, deepslate, gold, iron and blackstone chain links |
| 4 | **Needlecrown** | Grows from it: the summit goes on as a needle of the mountain's rock into a three-tier crown city | y 232 (lowest ring; terraces 246, 260) | y 309 (crown spire) | the mountain's rock, stone bricks, andesite, purple, amethyst, cherry |

Every concept keeps its lowest floor at least 68 blocks above the summit
(y 164) and 40 above the clouds (y 192), so the city reads as "way higher
than the mountain"; no block is above y 318 (the build limit is y 319).
Only the cloud height is the user's number; every other size is an
estimate, a named constant at the top of the concept's scene. The concepts
are massing studies: buildings are hollow shells with simple roofs, and
only visible blocks are placed.

Each concept writes three views, `out/cloudreach_<concept>_{iso,front,close}.png`:
a labelled front-left view of the whole scene with sparse cloud puffs at
y 192, a front elevation with world Y on the ruler and dashed guides at the
summit, the cloud layer and the city floors, and a close-up of the city
alone (cut a little below it). `compare.py` writes
`out/cloudreach_concepts_compare.png` (tiles in `out/_cloudreach_compare/`).

### Shared builders (`citykit.py`)

Style code, not library: `load_mountain()` (the Terrain from
`mountain/mountain.py`'s own `spec()`), footprints (`disc`, `blob`,
`octagon`, `perimeter`, `edge_distance`), `isle` (a floating island over an
inverted craggy cone with stalactites), `deck` and `stepped_underside`,
`house` with a `hip_roof`, `tower`, `cylinder`, `cone`, `dome`, `grove`,
`bridge`, `leg` and `chain_line` (thick 3D lines), `helix_stair`, `clouds`,
`place_lots`, `front_point` (a label anchor the front-left camera can see)
and `render_concept` (the three views of a concept).

## Heights

The scenes use world Y as y, so every ruler and label reads as in the game.

| What | World Y | Source |
|---|---|---|
| Tallest spire (Needlecrown) | 309 | estimate |
| City band of the concepts | about 230 to 310 | estimate (from "way higher than the mountain") |
| Cloud layer | 192 | stated by the user ("cloud height") |
| Summit | 164 | estimate |
| Snow line | about 116 to 126 | estimate |
| Forest line | about 88 | estimate |
| Foot of the massif | 40 | estimate |

The foot is below sea level (y 63) so that 124 blocks of relief still leave
28 blocks of open air between the summit and the clouds, and the cities
float well above both.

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
python -m blockrender scenes/cloudreach/driftholm/driftholm.py    # and highstilt, tetherfall, needlecrown
python -m blockrender scenes/cloudreach/compare.py
```

or the whole style with `python -m blockrender.tools render --style cloudreach`.
