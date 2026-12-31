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
- **The routes** (`routes.py`): the walks through the city that the walkability test checks.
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
| Crown | keep with 4 turrets on its rim, spire top y 314 |
| West shoulder crown | 53 across, tiers y 243, 255 and 266, top y 289; joins the market tier as a district |
| East subpeak crown | 37 across, tiers y 230 and 243, top y 263; joins the lowest ring as a district |
| South shoulder crown | 41 across, tiers y 230 and 242, top y 261; a short gate bridge to the ring |
| Bridges | three, at y 230, 243 and 255, on pillars down to the floors below; decks 3 clear blocks wide between parapet rows, rising in half-block steps |
| Tier stairs | a flight between every pair of tiers of every needle, 3 wide (2 on the small rings), along the front of each terrace wall |

**Joined crowns.** Two crowns join the central rings:

- The east crown shares the lowest ring's floor (y 230).
- The west crown shares the market tier's floor (y 243). Its corbel drum
  rises through the lowest ring's edge, so it overhangs that ring one tier up.

The parapets are opened where the floors meet, and no central houses stand
under or in a peak crown. The south crown, farthest out, stops just short of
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
| House corners, bands, landing piers, bridge pillars and braces, stairwell column and lining | `trim`, `keystone` (bands) | quartz bricks, chiseled polished blackstone |
| Flights between the tiers | `trim_stairs` | smooth quartz stairs |
| Half steps of the bridge decks | `trim_slab` | smooth quartz slab |
| Terrace walls under each floor | `trim`, bands every 7 up `wall` | quartz bricks, polished blackstone brick bands |
| Corbel cones under the crowns | `wall`, `keystone` (bands) | polished blackstone bricks, chiseled polished blackstone |
| Roofs; tower cones, the keep's spire, roof caps | `roof_stairs`; `roof` | warped stairs; warped planks |
| Arcades and windows | `glass` as a full block | cyan stained glass |
| Spire tips | `gold` | gold block |
| Spiral ramps in the stairwells | `base_slab` | blackstone slab (bottom and top halves) |
| Doors, stair-house lantern | `door`, `light` | warped door, soul lantern |
| Lamps in the stairwells, corridors and halls | none (chosen) | sea lantern, set flush into walls, ceilings and floors |

No role names a paving or a wall block, so these are chosen. The floors are a
checker of calcite and quartz bricks inside a 2-wide ring of polished
blackstone, which runs under and just inside the parapet; the bridge decks and
landings are calcite. Calcite has no stairs or slabs in the game, so the slopes
use the style's smooth quartz stairs and slabs, the nearest light block that has both. The parapets are polished blackstone brick wall. The first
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
- **Spiral:** a 2-wide ramp of blackstone slabs round the column (1.4 to
  3.65 blocks from the axis), rising half a block at a time and just under 6
  blocks a turn, so it is walked without jumping with 5 blocks of headroom.
  It replaced 2-wide blackstone stairs, 16 to a turn, whose steps on the
  diagonals could only be reached from the side (not walkable).
- **Lining:** quartz bricks with chiseled polished blackstone bands, 9 across
  outside, 7 open inside.
- **Foot:** a corridor 2 wide and 3 high runs in from a warped double door on
  the -z hillside, where the ground is about 3 blocks above the needle's foot.
- **Top:** the spiral arrives at 240 degrees on a landing in the lowest crown
  floor, just inside a small round stair house with a warped double door
  facing -z. The floor is open over the spiral's last turn below it, for
  headroom.
- **Way out:** the stair house stands in the hall under the next tier, which
  was walled all round; a gateway 3 wide and 3 high now opens the terrace wall
  on the -z side, under a band of chiseled polished blackstone.
- **Slits:** a window slit opens every 4 blocks of rise where the needle
  stands free of the mountain.

| Needle | Foot door y | Crown door y | Rise (turns) |
|---|---|---|---|
| Central | 141 | 230 | 89 (14.9) |
| West shoulder | 103 | 243 | 140 (23.9) |
| East subpeak | 93 | 230 | 137 (22.9) |
| South shoulder | 80 | 230 | 150 (25.9) |

### Walking

The user walked the city in game: "All the bridges I've looked at weren't
walkable" (USER). Bridge decks climbed in whole-block steps, their parapet
blocks stood on the walking path, the tier stairs were bare blocks one up
each, the peak crowns had no stairs between their tiers, each crown stair
house opened into a hall walled all round, and the stairwell spirals could
not be climbed without jumping. Now every route can be walked without
jumping, on a path at least 2 blocks wide:

- **Bridges:** the deck rises in half-block steps (calcite, with smooth quartz
  slabs on the halves); the arch is lowered on short spans so it never rises
  more than half a block per block. The walking path is 3 wide and clear, the
  polished blackstone brick wall stands on an edge row either side, and the
  parapets of the floors open where it lands.
- **Tier stairs:** a flight of smooth quartz stairs, one per block of rise,
  runs along the front of each terrace wall (on the +x side for the north
  crown, whose -z side is its bridge's) from a 2-deep approach to a calcite
  landing that meets the floor above, with quartz brick piers under it. It is
  3 wide, or 2 where the ring is small (central y 266, west y 255, east y 230),
  leaves a 2-wide walk outside it and keeps a plaza clear to the parapet.
- **Walks:** houses and trees keep 2 blocks clear inside every parapet; the
  turret ring's turrets moved 1 block in against the terrace wall above, and
  the market turrets 1 block in, so the walk passes them 2 wide. Turrets,
  chapels and houses give way where a stair or a landing stands: the cherry
  garden keeps 5 of its 8 chapels (one gave way to the west bridge before,
  two to its stair) and the turret ring 6 of its 8 turrets.
- **Check:** `routes.py` lists the routes (bridges, joined districts, tier
  stairs, stairwells); `tests/test_lothras_walkable.py` walks each with
  `blockrender.walk` (rises of half a block or a stair, 2 blocks of headroom,
  2 wide) and checks every route's ends are reached from the central
  stairwell's top. It also checks every building's door (reached, a floor
  inside), the light on every enclosed walk, and the corners.

- **Keep terraces:** the keep turrets stood 2 in from the rim, where at the
  diagonals they touched both the keep and the parapet and cut each keep
  terrace into closed pockets. They now stand on the rim in the parapet line,
  on corbels where they overhang (moved up to 20 degrees round it to clear the
  turret ring's roofs below), and the tiny houses round a keep stand 1 in from
  the rim, midway between the turrets: a walk 2 wide or more runs round every
  keep. The central keep keeps 4 turrets (one gave way to its flight, one to
  the turret ring's roofs) and 2 tiny houses.
- **Corners:** no flight turns on its stairs (`blockrender.walk.stair_turns`);
  each climbs straight to a landing. The spiral ramps have no corners: every
  slab of every turn is passed 2 wide.

### Doors and light

The user, in game: "none of the buildings have doors yet", and of a pitch-dark
stairwell, "the staircase towers need lighting".

- **Doors:** every building (houses, market houses, chapels, the turret ring's
  and the market's turrets, keeps, keep turrets, tiny houses, stair houses) has
  a warped door. Houses stand open on the floor below (no raised floor of their
  own), so a door opens level with the street. `doors()` puts each door where
  the walk network reaches its outside and the cell inside is a floor with 2
  blocks of headroom, on the wall facing away from the needle's axis when it
  can. No building is solid or without a floor inside; the interiors are empty.
- **Light:** sea lanterns (light 15) are set flush, off the walking path: 4 to a
  turn in each stairwell's lining at head height over the ramp, over the well's
  floor and in the stair house's wall; in the foot corridor's ceiling every 4
  blocks; and in the floor of the hall round each stair house every 5 blocks.
  Every place a player stands in a stairwell, a foot corridor, a stair house
  or its hall has block light 8 or more (`blockrender.light`, Bedrock levels; 8
  is the least anywhere), so no hostile mob spawns there. House interiors are
  not lit yet.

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
  - Lines: `bridge` (walkable decks: `bridge_arch`, `bridge_surface`), `leg`, `thick_line`.
  - Stairs between tiers: `tier_flight` (plans a flight in a canonical frame), `to_world`, `side_dir`.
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
