# Cloudreach

*Cloudreach* is a concept for a city at cloud height: a city high above a
mountain, "maybe on a mountain but still way higher than the mountain"
(stated by the user). "Cloudreach" is a working name.

The first step, as asked, was the mountain alone, before any building. Then,
as asked ("Make 4 cloud city concepts"), four city concepts stand on that
same, unchanged mountain, each answering a different question: how does the
city relate to the peak? Driftholm and Needlecrown were picked ("Driftholm
and Needlecrown are cool try a few variations of those"), so each has three
variations that change its layout and silhouette, not just its palette.
Then the three Needlecrown variations were tried again "with towers on each
mountain peak": the same cities with a tower on each lesser peak. Then, as
the user put it, "I wanted to see a bigger needlecrown with multiple towers. I
still like that design the most": Needlecrown Grand. Then, to "get the design
more fleshed out", four of its small buildings drawn block by block.
Everything is plain Python with `blockrender`, not
Mason, because Mason has no terrain words of that detail yet.

On `main` the style holds:

- **Mountain** (`mountain/`): the massif under the cities, built by the
  style's terrain generator `terrain.py`. See `mountain/README.md`.
- **Four city concepts**, one module each, on shared builders in
  `citykit.py`: `driftholm/`, `highstilt/`, `tetherfall/`, `needlecrown/`.
- **The comparison sheet** (`compare.py`): the four side by side from the
  same camera at one scale.
- **Six variations**, one module each: Driftholm's `skystair/`,
  `atollmere/` and `rootholm/`; Needlecrown's `spiralspire/`, `forkcrown/`
  and `halo/`.
- **Two family sheets** (`driftholm_variations.py`,
  `needlecrown_variations.py`): each original beside its three variations,
  same camera and scale.
- **Peak-tower versions** of the Needlecrown variations, one module each:
  `spiralspire_peaks/`, `forkcrown_peaks/`, `halo_peaks/`, on the shared
  tower foot in `peaktowers.py`, and their sheet `needlecrown_peaks.py`.
- **Needlecrown Grand** (`needlecrown_grand/`): the original Needlecrown
  bigger, with a crowned needle on each lesser peak, and its sheet
  beside the original (`needlecrown_grand_compare.py`).
- **Needlecrown Grand buildings** (`needlecrown_buildings/`): a terrace
  house, a market shop, a garden chapel and a turret, each a module at
  block scale, and their overview sheet (`overview.py`).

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

## The variations

| Family | Variation | Idea | Lowest city floor | Top | Materials |
|---|---|---|---|---|---|
| Driftholm | **A. Skystair** | Eight isles climb a narrowing spiral round the summit, a quarter turn and 10 blocks up each step, joined by stair bridges | y 232 (gate isle; top isle 302) | y 316 (temple spire) | Driftholm's calcite, quartz, teal roofs, gold |
| Driftholm | **B. Atollmere** | A citadel isle with a moat and three waterfalls inside a ring of eight small atoll isles, ring bridges and four spokes | y 236 (atolls 236 and 240; citadel 250) | y 284 (minarets) | packed mud, mud bricks, acacia, terracotta, gold |
| Driftholm | **C. Rootholm** | One great isle with a world tree and a timber town, root strands hanging to y 195; four satellites hung on chains from its rim | y 232 (satellites 232 to 238; great isle 252) | y 300 (tree canopy) | timber, dark oak, mangrove roots, iron chains, leaves |
| Needlecrown | **A. Spiralspire** | A twisted two-lobed needle wound by a spiral road, balcony houses along it, a crown terrace on top | y 235 (first balcony; crown terrace 284) | y 311 (amethyst spire) | the mountain's rock, stone bricks, purple roofs |
| Needlecrown | **B. Forkcrown** | The needle forks at y 202 into three prongs, each with a crown at its own height, joined by bridges | y 232 (houses; garden 246, spire crown 260) | y 297 (spire) | stone bricks, purple roofs, cherry gardens |
| Needlecrown | **C. Halo** | A slim needle ringed by a floating halo of houses 81 across, on six spokes and six struts, a garden halo above, a shrine on the tip | y 236 (main halo; upper halo 268) | y 315 (gold spire) | quartz, calcite, gold, purple glass |

Each variation writes the same three views as a concept,
`out/cloudreach_<variation>_{iso,front,close}.png`, titled "Driftholm
variation" or "Needlecrown variation". The family sheets are
`out/cloudreach_driftholm_variations.png` and
`out/cloudreach_needlecrown_variations.png` (tiles in
`out/_cloudreach_driftholm_variations/` and
`out/_cloudreach_needlecrown_variations/`). Every module has a `city(M, t)`
function returning its city World and lowest floor, which the sheets use.

## Peak towers

The towered versions reuse each Needlecrown variation's city unchanged (its
`build_city`) and add a tower on each of the mountain's lesser peaks: the
west shoulder (peak y 127), the east subpeak (y 116) and the north shoulder
(y 101). `peaktowers.py` finds the peaks (`peaks`) and grows each tower's
foot from the peak's own banded rock (`rock_foot`): a skirt that sheathes the
peak's narrow tip down to the slope, so the tower lands on the peak rather
than jutting out over it, then the variation's masonry above.

| Version | Towers | Crown or halo floors (west, east, north) | Tops (west, east, north) | Link to the city |
|---|---|---|---|---|
| **Spiralspire with peak towers** | slimmer twisted two-lobed shafts, each with its own spiral road, a crown with a turret and amethyst cap | y 269, 252, 257 | y 283, 266, 271 | a level arched bridge to the needle balcony facing each tower, braced from the tower |
| **Forkcrown with peak towers** | rock prongs leaning toward the nearest fork crown, a corbel into a small crown with a turret | y 232, 246, 260 | y 249, 263, 277 | a level arched bridge to the nearest fork crown, braced from the prong |
| **Halo with peak towers** | slim stone brick shafts with gold bands, a small halo, a shrine with a gold spire | y 236 (all, level with the main halo) | y 279, 269, 261 | a level spoke bridge to the main halo, on a strut from the shaft |

Each writes `out/cloudreach_<variation>_peaks_{iso,front,close}.png`; the
close-ups are cut just below the clouds' headroom, so the towers stand on
peaks out of frame. The sheet is `out/cloudreach_needlecrown_peaks.png`
(tiles in `out/_cloudreach_needlecrown_peaks/`), with the original
Needlecrown as a reference tile. In the front elevations the north shoulder
tower stands behind the needle. Cloud puffs never overwrite a tower or a
needle (`clouds` fills around blocks already there).

## Needlecrown Grand

The original Needlecrown's design (banded rock needle, corbelled stone brick
cone, terraces with purple glass arcades, purple-roofed houses, cherry
garden with chapels, turrets, amethyst-capped keep), bigger, and repeated
smaller on the mountain's three lesser peaks. One builder
(`needle_city` in the module) makes the central city and the peak needles.

Then, as asked ("Let's make the tops bigger"), the crowns grew outward (the
spire was already near the build limit):

| Part | Original Needlecrown | Needlecrown Grand (first) | Needlecrown Grand (bigger tops, current) |
|---|---|---|---|
| Needle | 29 across at y 140, 17 at the summit, 15 at the waist (y 200) | 31 / 21 / 19 (waist y 196) | 31 at y 138, 25 at the summit, 23 at the waist (y 196) |
| Tiers (floor y, across) | 3: y 232 (65), 246, 260 | 5: y 230 (75), 243 (55), 255 (39), 266 (29), 277 (19) | 5: houses y 230 (101), market y 243 (75), garden y 255 (53), turrets y 266 (35), keep y 277 (23) |
| Crown | crown tower, 4 turrets, spire top y 309 | keep, 4 turrets, top y 314 | keep, 6 turrets, top y 314 |
| West shoulder crown | none | 21 across, y 243 and 255, top y 276 | 53 across, y 243, 255, 266, top y 289; joins the market tier as a district |
| East subpeak crown | none | 21 across, y 230 and 243, top y 261 | 37 across, y 230 and 243, top y 263; joins the lowest ring as a district |
| North shoulder crown | none | 21 across, y 230, top y 246 | 41 across, y 230 and 242, top y 261; a short gate bridge to the ring |
| Bridges | none | five, y 230, 243, 255 | three, y 230, 243, 255, on pillars down to the floors below |

The bigger crowns would have collided with the central rings, so two now
join them: the east crown shares the lowest ring's floor (y 230) and the
west crown shares the market tier's (y 243), its corbel drum rising through
the lowest ring's edge, so it overhangs that ring one tier up. The parapets
are opened where the floors meet, and no central houses stand under or in a
peak crown. The north crown, farthest out, stops just short of the ring.
The corbel cones flare later (a steeper curve) to carry the wider tops.

The peak needles grow from their peaks like the central one, sheathing each
peak's tip down to the slope; their lowest tiers carry full-size houses, the
smaller upper tiers little flat-roofed ones, and each has a keep with turrets and an amethyst spire. ### Needle stairs

As asked ("a spiral staircase around a ladder to each pillar"), every needle
holds a stairwell, built from real block states so an export would be
buildable: a 1x1 ladder (facing +x) on the west face of a stone brick column
on the needle's axis, and a 2-wide spiral of stone brick stairs (facing the
way up, 16 steps and 16 blocks of headroom per turn) round it, inside a
stone brick lining 9 across. A corridor runs in from a spruce foot door on
the -z hillside, where the ground is about 3 blocks above the needle's
foot; at the top the spiral arrives on a half-ring landing in the lowest
crown floor, inside a small round stair house with a spruce door facing -z.
Window slits open off every fourth step where the needle stands free of the
mountain.

| Needle | Foot door y | Crown door y | Steps (turns) |
|---|---|---|---|
| Central | 141 | 230 | 88 (5.5) |
| West shoulder | 103 | 243 | 139 (8.7) |
| East subpeak | 93 | 230 | 136 (8.5) |
| North shoulder | 80 | 230 | 149 (9.3) |

The renders place only visible blocks, so the section and cutaway fill the
cut rock with dark deepslate; stairwells and tunnels carve the mountain's
blocks through `city.carve` (citykit `carve`).

The mountain is unchanged. Writes
`out/cloudreach_needlecrown_grand_{iso,iso_back,front,close,section_needle,cutaway_needles}.png` and
`out/cloudreach_needlecrown_grand_compare.png` (tiles in
`out/_cloudreach_needlecrown_grand_compare/`).

## Needlecrown Grand buildings

As asked: "I want to get more accurate renders for needlecrown now with
actual building designs. Start small just make some renders of small
buildings to get the design more fleshed out." Four buildings, one from each
kind of tier, are drawn block by block in the city's materials. Each stands
alone on its own terrace floor, and the city does not use them yet. Each has
five views: from the front-left (labelled), from the back-right, a front
elevation with a ruler, a plan, and a cutaway with the interior furnished.
The helpers are in `needlecrown_buildings/nbkit.py`. It takes its
materials from `needlecrown_grand.py`, so the city and the buildings use
the same palette.

**Materials.**
- Walls: polished andesite, with stone brick corners, base courses and
  floor bands, and chiseled stone brick bands, lintels and window heads.
- Paving: smooth stone.
- Roofs: purple concrete stairs, with amethyst block ridges and cones and
  gold finials.
- Glass: purple stained glass and panes.
- Woodwork: spruce for doors, floors, pews, trapdoors and fence posts.
- Garden tier: cherry trees on grass.

**Library gaps.** There is no cherry door, no purple bed and no full
purple concrete block in the library, so the buildings use spruce doors,
red beds and stairs throughout. No library blocks were added.

| Building | Tier | Footprint | Height (top) | Inside |
|---|---|---|---|---|
| Terrace house | lowest ring | 7 x 9 | ridge 13, chimney 16 | kitchen, table, ladder to a bedroom |
| Market shop | market | 7 x 6, 7 x 7 upstairs (jetty) | ridge 13 | open counter under an awning, living room above |
| Garden chapel | cherry garden | 7 x 11 (9 over the buttresses) | ridge 16, finial 21 | pews, aisle, lectern, altar; bell-cote |
| Turret | turret ring | 7 across, chamber 9 across | eaves 16, finial 26 | spiral stair round a core, watch chamber |

Heights are blocks above the terrace floor. Every size is an estimate.
Writes `out/cloudreach_needlecrown_<building>_{iso,iso_back,front,plan,cutaway}.png`
for `terrace_house`, `market_shop`, `garden_chapel` and `turret`, plus
`out/cloudreach_needlecrown_buildings.png` (tiles in
`out/_cloudreach_needlecrown_buildings/`).

### Shared builders (`citykit.py`)

Style code, not library: `load_mountain()` (the Terrain from
`mountain/mountain.py`'s own `spec()`), footprints (`disc`, `blob`,
`octagon`, `perimeter`, `edge_distance`), `isle` (a floating island over an
inverted craggy cone with stalactites), `deck` and `stepped_underside`,
`house` with a `hip_roof`, `tower`, `cylinder`, `cone`, `dome`, `grove`,
`bridge`, `leg` and `chain_line` (thick 3D lines), `helix_stair`, `clouds`,
`place_lots`, `front_point` (a label anchor the front-left camera can see)
`render_concept` (the three views of a concept or variation), and for the
variations `annulus`, `solid_of_revolution` (needles and corbels),
`rock_pick` and `from_peak` (rock grown out of the peak without overhangs),
`spiral_road`, `waterfall`, `drape`, `rim_toward`, `load_concept` and
`compare_sheet` (the side-by-side sheets).

## Heights

The scenes use world Y as y, so every ruler and label reads as in the game.

| What | World Y | Source |
|---|---|---|
| Tallest spire (Skystair) | 316 | estimate |
| City band of the concepts and variations | about 230 to 316 | estimate (from "way higher than the mountain") |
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
python -m blockrender scenes/cloudreach/halo/halo.py              # and the other variations
python -m blockrender scenes/cloudreach/driftholm_variations.py
python -m blockrender scenes/cloudreach/needlecrown_variations.py
python -m blockrender scenes/cloudreach/halo_peaks/halo_peaks.py  # and spiralspire_peaks, forkcrown_peaks
python -m blockrender scenes/cloudreach/needlecrown_peaks.py
python -m blockrender scenes/cloudreach/needlecrown_grand/needlecrown_grand.py
python -m blockrender scenes/cloudreach/needlecrown_grand_compare.py
```

or the whole style with `python -m blockrender.tools render --style cloudreach`.
