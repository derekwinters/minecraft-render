# Lothras

*Lothras* is a sky city built in the Highneedle style (the names were chosen
by the user: "Highneedle theme name, Lothras city name"). It is a city at cloud
height, "maybe on a mountain but still way higher than the mountain" (stated
by the user). A needle of rock grows from the summit of a mountain, up through
the clouds, into a crown of five tiers. Each of the mountain's lesser peaks
grows a smaller crowned needle of the same design.

The design came out of a round of cloud-city concepts. Four concepts led to
variations, then to peak-tower versions, and then to this one, which the user
picked: "I still like that design the most". It was then made bigger
("Let's make the tops bigger") and given stairs ("a spiral staircase around a
ladder to each pillar"). The other concepts are kept in git history only.

The Highneedle style itself is in `scenes/highneedle/`: its buildings, kit and
role palette. Lothras is at massing level, built in the style's palette,
Nightstone Moon (see *Materials* below).

Everything here is plain Python with `blockrender`, not Mason, because Mason
has no terrain words of the detail the mountain needs yet.

The city's folder holds:

- **The site** (`mountain/`): the mountain under the city, terrain only,
  built by the city's terrain generator `terrain.py`. See `mountain/README.md`.
- **The city** (`lothras.py`): the needles, crowns, bridges and stairwells.
  It uses the builders in `citykit.py` and the lesser-peak helpers in
  `peaktowers.py`.

## The city

A banded rock needle carries a corbelled cone of polished blackstone bricks.
On it stand quartz brick terraces banded in blackstone, with cyan glass arcades, quartz houses with
warped roofs, a cherry garden with chapels, turrets, and a keep under a warped
spire. The same design repeats,
smaller, on the mountain's three lesser peaks. One builder (`needle_city` in
`lothras.py`) makes the central city and the peak needles.

| Part | Size |
|---|---|
| Needle | 31 across at y 138, 25 at the summit, 23 at the waist (y 196) |
| Tiers (floor y, across) | houses y 230 (101), market y 243 (75), garden y 255 (53), turrets y 266 (35), keep y 277 (23) |
| Crown | keep with 6 turrets, spire top y 314 |
| West shoulder crown | 53 across, tiers y 243, 255 and 266, top y 289; joins the market tier as a district |
| East subpeak crown | 37 across, tiers y 230 and 243, top y 263; joins the lowest ring as a district |
| North shoulder crown | 41 across, tiers y 230 and 242, top y 261; a short gate bridge to the ring |
| Bridges | three, at y 230, 243 and 255, on pillars down to the floors below |

**Joined crowns.** Two crowns join the central rings:

- The east crown shares the lowest ring's floor (y 230).
- The west crown shares the market tier's floor (y 243). Its corbel drum
  rises through the lowest ring's edge, so it overhangs that ring one tier up.

The parapets are opened where the floors meet, and no central houses stand
under or in a peak crown. The north crown, farthest out, stops just short of
the ring.

**Peak needles.** They grow from their peaks like the central one, sheathing
each peak's tip down to the slope. Their lowest tiers carry full-size houses
and the smaller upper tiers little flat-roofed ones. Each has a keep with
turrets and a warped spire. Cloud puffs never overwrite a needle (`clouds`
fills around blocks already there).

### Materials

The city takes its blocks from the Highneedle style's role table
(`scenes/highneedle/roles.py`, `roles.palette()`), so it follows the style's
palette, Nightstone Moon, and a change of palette there recolours the city
too. The constants at the top of `lothras.py` map each part to a role:

| Part | Role | Block |
|---|---|---|
| House and keep walls | `wall_smooth` | smooth quartz |
| House corners, bands, terrace stairs, bridge pillars and braces, stairwell column and lining | `trim`, `keystone` (bands) | quartz bricks, chiseled polished blackstone |
| Terrace walls under each floor | `trim`, bands every 7 up `wall` | quartz bricks, polished blackstone brick bands |
| Corbel cones under the crowns | `wall`, `keystone` (bands) | polished blackstone bricks, chiseled polished blackstone |
| Roofs; tower cones, the keep's spire, roof caps | `roof_stairs`; `roof` | warped stairs; warped planks |
| Arcades and windows | `glass` as a full block | cyan stained glass |
| Spire tips | `gold` | gold block |
| Spiral stairs | `base_stairs` | blackstone stairs |
| Doors, stair-house lantern | `door`, `light` | warped door, soul lantern |

No role names a paving or a wall block, so these are chosen. The floors are a
checker of calcite and quartz bricks inside a 2-wide ring of polished
blackstone, which runs under and just inside the parapet; the bridge decks and
landings are calcite. The parapets are polished blackstone brick wall. The first
recolour paved every floor and walled every terrace in blackstone, and from
above the city read too heavy ("I agree the floors are heavy when that dark",
USER), so the floors and terraces went light and the black stayed only as edges
and bands. The gardens keep their cherry trees for the pink. The needles' rock
below the waist, the mountain, the terrain and the clouds stay natural.

### Needle stairs

Every needle holds a stairwell, as asked: "a spiral staircase around a ladder
to each pillar". It is built from real block states, so an export would be
buildable.

- **Ladder:** a 1x1 ladder (facing +x) on the west face of a quartz brick
  column on the needle's axis.
- **Spiral:** 2-wide blackstone stairs round the column, facing the way up,
  with 16 steps and 16 blocks of headroom per turn.
- **Lining:** quartz bricks with chiseled polished blackstone bands, 9 across.
- **Foot:** a corridor runs in from a warped door on the -z hillside, where
  the ground is about 3 blocks above the needle's foot.
- **Top:** the spiral arrives on a half-ring landing in the lowest crown
  floor, inside a small round stair house with a warped door facing -z.
- **Slits:** a window slit opens off every fourth step where the needle
  stands free of the mountain.

| Needle | Foot door y | Crown door y | Steps (turns) |
|---|---|---|---|
| Central | 141 | 230 | 88 (5.5) |
| West shoulder | 103 | 243 | 139 (8.7) |
| East subpeak | 93 | 230 | 136 (8.5) |
| North shoulder | 80 | 230 | 149 (9.3) |

The renders place only visible blocks, so the section and the cutaway fill
the cut rock with dark deepslate. Stairwells and tunnels remove the
mountain's blocks through `city.carve` (citykit's `carve`).

`lothras.py` writes
`out/lothras_{iso,iso_back,front,close,section_needle,cutaway_needles}.png`.
The mountain scene writes `out/lothras_site_{iso,iso_back,front,plan,headroom}.png`.

## City builders (`citykit.py`, `peaktowers.py`)

These are city code, not library code.

- **`citykit.py`:**
  - The site: `load_mountain()`, which builds the Terrain from
    `mountain/mountain.py`'s own `spec()`.
  - Footprints: `disc`, `perimeter`, `edge_distance`, `rect`.
  - Buildings: `house` with a `hip_roof`, `tower`, `cylinder`, `cone`,
    `grove`, `place_lots`.
  - Lines: `bridge`, `leg`, `thick_line`.
  - Rock: `solid_of_revolution` (needles and corbels); `rock_pick` and
    `from_peak` (rock grown out of a peak without overhangs).
  - Clouds and views: `clouds`, `carve`, `front_point` (a label anchor the
    front-left camera can see), `render_city` (the front-left, front and
    close views).
- **`peaktowers.py`:** `peaks` (the three lesser peaks), `heading` and
  `brace`.

## Heights

The scenes use world Y as y, so every ruler and label reads as in the game.

| What | World Y | Source |
|---|---|---|
| Keep spire | 314 | estimate |
| City band | 230 to 314 | estimate (from "way higher than the mountain") |
| Cloud layer | 192 | stated by the user ("cloud height") |
| Summit | 164 | estimate |
| Snow line | about 116 to 126 | estimate |
| Forest line | about 88 | estimate |
| Foot of the massif | 40 | estimate |

The foot is below sea level (y 63). That way, 124 blocks of relief still
leave 28 blocks of open air between the summit and the clouds, and the city
floats well above both.

## Terrain generator

`terrain.py` turns a `MountainSpec` into a `World`. It uses numpy only and a
fixed seed, so the same numbers always give the same mountain.

- **Main cone:** concave, stretched outward along ridges with sharp crests
  (star-shaped contours, with valleys between the ridges), its outline warped
  by noise.
- **Subpeaks and shoulders:** rounded crowns, joined to the massif by a soft
  maximum so saddles form between them.
- **Surface detail:** crags and gullies that grow with height, and a light
  thermal erosion pass that knocks down single-column spikes. Rolling
  foothills and a level skirt at the map edge finish it.
- **Tarn:** optional. Its water level comes from the lowest ground on its rim.
- **Materials:** chosen by altitude, steepness and aspect. Steepness is a
  smoothed gradient, so terrace steps do not count as cliffs.
  - Low down: grass, podzol and coarse dirt.
  - Spruce forest thinning to a forest line.
  - Above it: scree of gravel and andesite.
  - Steep faces: layered rock (stone, andesite, deepslate and cobblestone
    bands 4 blocks thick).
  - Snow above a ragged snow line, which lies lower on slopes facing -z.

Only blocks that can be seen are placed: each column's top block and its side
down to its lowest neighbour (at least the block under the top), never the
solid inside. The 208 x 208 mountain is about 123,000 blocks.

The generator stays in the city folder for now. A generic heightmap-to-World
helper could move into `blockrender/` once a second build needs terrain.

Render with

```
python -m blockrender scenes/lothras/mountain/mountain.py
python -m blockrender scenes/lothras/lothras.py
```

or the whole city with `python -m blockrender.tools render --style lothras`.
