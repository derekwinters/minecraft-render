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
- **The bazaar** (`lothras_bazaar.py`, drawn by `bazaar_render.py`): the covered market in the hall under the
  market tier; see *The covered bazaar*.
- **The street life** (`streetkit.py`, drawn by `streets_render.py`): lamps, benches, planters, stalls and fountains
  along every walk.
- **The routes** (`routes.py`): the walks through the city that the walkability test checks.
  It uses the builders in `citykit.py` and the lesser-peak helpers in
  `peaktowers.py`.

## The city

A banded rock needle carries a corbelled cone of polished blackstone bricks.
On it stand quartz brick terraces banded in blackstone, with cyan glass arcades, houses in
varied white stone under varied roofs (mostly hips of different heights), a cherry garden and four lawns in its look, turrets, and a keep under a warped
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
| Keep walls | `wall_smooth` | smooth quartz |
| Houses | the style's house sets (`scenes/highneedle/house_sets.py`, see *Houses* below) | varied |
| Landing piers, bridge pillars and braces, stairwell column and lining, bands | `trim`, `keystone` (bands) | quartz bricks, chiseled polished blackstone |
| Flights between the tiers | `trim_stairs` | smooth quartz stairs |
| Half steps of the bridge decks | `trim_slab` | smooth quartz slab |
| Terrace walls under each floor | `trim`, bands every 7 up `wall` | quartz bricks, polished blackstone brick bands |
| Corbel cones under the crowns | `wall`, `keystone` (bands) | polished blackstone bricks, chiseled polished blackstone |
| Tower cones, the keep's spire, roof caps | `roof_stairs`; `roof` | warped stairs; warped planks |
| Arcades and windows | `glass` as a full block | cyan stained glass |
| Spire tips | `gold` | gold block |
| Spiral ramps in the stairwells | `base_slab` | blackstone slab (bottom and top halves) |
| Doors, stair-house lantern | `door`, `light` | warped door, soul lantern |
| Lamps in the stairwells, corridors and halls | none (chosen) | sea lantern, set flush into walls, ceilings and floors |

### Houses

Every house (the rings' dwellings, the market's shops and the tiny houses on the peak needles) is one of
the Highneedle style's material sets and, for the ring and market houses, one of its roof shapes
(`scenes/highneedle/house_sets.py`, previewed in `scenes/highneedle/house_materials/`). The user asked
for "other materials for houses ... similar but other shades. Still make one house consistent but make
it so every single house isn't exactly the same", approved the preview ("Highneedle yes") and asked
that "most [be] the hip/round style maybe just different heights" (USER). First: smooth quartz and
quartz brick houses alternating under one low warped hip.

- **Material sets** (weights 3 : 3 : 2 : 2 : 2 : 1.5 : 1 : 1): smooth quartz or quartz bricks under
  warped roofs (as before), calcite under dark prismarine, polished diorite on a blackstone plinth under
  deepslate tiles, quartz bricks with stripped warped stem corners, a blackstone brick ground course
  under smooth quartz, calcite under oxidized copper, and a dark polished blackstone brick accent. Each
  house keeps one set for its walls, corners, glass and roof.
- **Roof shapes** (weights out of 15): the hip family, 11: today's low hip 3, a mid hip 3, a steep hip
  2, a rounded hip 2, a mid hip with a corbelled corner turret and needle spire 1; the accents 1 each:
  a steep front gable, a steep side gable, a side gable with a dormer gable over the door (fronts 8
  wide) and a flat roof with a parapet and roof garden (small lots). The gable, dormer and turret face
  the house's door side, away from the needle's axis.
- **Picking** (`varied_house` in `lothras.py`): deterministic per house from the needle's seed, tier and
  lot (as `K.rnd`), re-picked first while a house within 12 blocks on the same floor (on any needle) has
  the same set, then only while one has the same set and roof. A roof that would run into anything
  already built above its eave course (a terrace wall, a market turret, a neighbour's roof) becomes a
  low hip; an eave cell that meets a wall is left out. Roofs start above the walls, so doors, rooms,
  lights and furniture are as before; where a gable end or dormer leaves a door with no eave over it,
  the door pass adds a slab hood of the roof's material for its lantern.
- **In the city now:** 22 ring and market houses: 17 hip-family roofs (7 low, 4 rounded, 3 mid, 2 with a
  needle turret, 1 steep) and 5 accents (3 side gables, a front gable, a dormer gable); no flat roof
  garden is placed (none of the small lots drew one that fits). Sets: quartz bricks 6, stem corners 5,
  smooth quartz 4, diorite 3, calcite and dark prismarine 2, dark accent 1, two-tone 1 (calcite under
  oxidized copper, the rarest, drew none).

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
  the market turrets 1 block in, so the walk passes them 2 wide. Turrets
  and houses give way where a stair or a landing stands: the turret ring
  keeps 6 of its 8 turrets. (The cherry garden's small chapels gave way to
  one chapel in the hall under the turret ring; see *Interiors*.)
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

### Lawns

The user: "I'd like to add green space to lothras. The lawn area up there looks cool I'd like more space like that
but not everywhere." The lawn up there is the cherry garden (y 255): grass with a sparse grove of cherry trees
(984 blocks of grass, 30 trees). Four more lawns are made in its look, in a chosen few places on paving left open
(`GREENS` and `greens()` in `lothras.py`; every size an ESTIMATE):

| Lawn | Where | Size |
|---|---|---|
| East crown lawn | the east subpeak crown's ring (y 230), which holds no houses, round its keep terrace | 107 blocks of grass, 3 cherry trees, 3 radial paths |
| South crown lawn | the south shoulder crown's ring (y 230), round its keep terrace | 239 blocks of grass, 7 cherry trees, 4 radial paths |
| West lawn | an open stretch of the central lowest ring (y 230) on its west side, about 10 x 13 | 64 blocks of grass, 2 cherry trees |
| Front lawn | an open stretch of the lowest ring at its front-left, about 10 x 14 | 76 blocks of grass, 2 cherry trees |

- **Look:** grass blocks over the light paving, and cherry trees (4 to 6 high) at the garden's share, one to about
  33 blocks of grass, at least 2 on a lawn; trees already standing there count.
- **Paths kept:** the 2-wide walk inside every parapet, a 2-wide walk along the terrace wall above, 2 blocks of
  paving round every building and its door, every flight, landing, gateway and bridge corridor, the floor where a
  crown joins a central ring, and radial paths 3 wide across the crown lawns stay paved. Grass goes only where the
  sky is open (none under the west crown's overhang) and patches under 8 blocks stay paved.
- **Not everywhere:** together the lawns cover under a tenth of the city's floors; the market tier, the turret
  ring, the keeps and the west crown keep their paving.
- **Check:** `tests/test_lothras_walkable.py` checks that each lawn has grass and trees, keeps door steps, flights,
  gateways and bridges paved, and that the lawns stay under a tenth of the floors; the walk, door and light checks
  run on the city with its lawns. `out/lothras_greens_plan.png` shows them from above.

### Street life

The user: "The city walkways need more on them. Flowers, benches, street lamps, etc. it needs to feel more loved in and
busy." And, standing feedback, leave walking paths and light everything well, with creative, themed light. The last pass
of `build_city`, `streetkit.street_life`, furnishes the open paving of every floor of every needle (rings, market tier,
garden, turret ring, keep terraces, the peak crowns) round the houses, doors, lawns and interiors already built. Every
spacing is an ESTIMATE, a named constant at the top of `streetkit.py`; every block is a Bedrock block; the stall vendors
are villagers, entities placed by hand.

| Street life | Where | Count (about) |
|---|---|---|
| Street lamps: a lantern on a post of the parapet's own blackstone brick wall (2 high), in the parapet line | every 7 blocks round every floor; every third a soul lantern from the garden up | 213 |
| Sea lanterns set flush into the terrace walls, at head height | every 6 blocks of terrace wall facing a floor | 120 |
| Lanterns hung under the eaves (over every door and at the eave corners) and on the bridge rails | houses and shops; bridges every 5 rail blocks | 90; 7 |
| Lamp posts (as the street lamps) and lamp stones (a sea lantern flush in the paving), lanterns in the cherry trees | wherever the floor was still darker than light 8, posts first | 125; 60; 30 |
| Benches: two warped stairs between two moss planters of flowers | facing out over the view 5 to 6 blocks in from the rim, or backs to a wall | 25 |
| Planters of mixed flowers (moss, 2 or 3 long) along house and terrace walls; flowers in the lawns and the cherry garden | walls off the walk; a tenth of the grass | 30; 1 in 10 |
| Market stalls: three quartz counters with wares, a vendor between warped fence posts, a striped wool awning over the stall and its customers' row, a hanging lantern (florist, grocer, apothecary, baker, weaver, jeweller) | in clusters on the market tier and the lowest ring, with barrels beside them | 6 |
| Barrels, hay and composters against walls | beside stalls and houses | 20 |
| Moonwell fountains: a quartz brick basin round water, soul lanterns on chiseled blackstone corners | the widest open spots of the lowest ring and the market tier | 2 |
| Banners (cyan, purple, light blue) on the terrace walls; a signpost at a flight | every 9 blocks of wall | 55; 1 |

- **Lanes kept by construction:** nothing goes on the promenade inside the parapet (the 2 walk rows), on a flight,
  gateway, bridge corridor or the Arcanum's plaza (with a block's margin), within 2 of a door's outside cell or on the
  3-wide run 4 out from it, or on a lawn or the row round it. Stalls keep 2 rows clear in front for their customers,
  fountains a walk 2 wide round the basin.
- **Lanes kept by check:** a prop is placed only if `lane_ok`: on the floor's grid of open cells, every cell a 2 x 2 or a
  3 x 3 window of open cells covered before still is, and the windows round it stay connected. So no prop narrows a walk
  that was 3 wide below 3 (or a 2-wide one below 2) or cuts an area off. The walks were 3 wide or more nearly
  everywhere; they are 2 wide only on the promenade where a house stands close to it, as before the street life.
- **Light:** every open street cell has block light 8 or more (no hostile mob spawns), from the lamps above; the
  lighting pass adds lamp posts where they cover most dark cells, and where no post fits a lantern in a tree, a lantern
  on the grass or a lamp stone.
- **Check:** `tests/test_lothras_streets.py` checks the lanes on every floor (`lanes_kept`, 2 and 3 wide), that no prop
  stands where it must not, the light, the lamps' rhythm, that the street life is there and that every block exists in
  Bedrock; `tests/test_lothras_walkable.py` walks every route and door with it in place, and
  `tests/test_lothras_interiors.py` checks the interiors with it.

`streets_render.py` writes `out/lothras_streets_{market,ring}_{iso,plan,lanes}.png`, the before and after sheet
`out/lothras_streets_before_after.png` (its halves under `out/_lothras_streets/`) and exports the city's crowns from
y 228 up with their street life in `out/lothras_streets_3d/` (Litematica, 9 Bedrock structure tiles and a behaviour
pack, the 3D viewer, placement notes, in the city's world coordinates).

### Doors and light

The user, in game: "none of the buildings have doors yet", and of a pitch-dark
stairwell, "the staircase towers need lighting".

- **Doors:** every building (houses, market houses, the chapel, the Arcanum, the armory and its lounge, the bazaar's four
  gateways, the turret ring's
  and the market's turrets, keeps, keep turrets, tiny houses, stair houses) has
  a warped door. Houses stand open on the floor below (no raised floor of their
  own), so a door opens level with the street. `doors()` puts each door where
  the walk network reaches its outside and the cell inside is a floor with 2
  blocks of headroom, on the wall facing away from the needle's axis when it
  can. No building is solid or without a floor inside.
- **Light:** sea lanterns (light 15) are set flush, off the walking path: 4 to a
  turn in each stairwell's lining at head height over the ramp, over the well's
  floor and in the stair house's wall; in the foot corridor's ceiling every 4
  blocks; and in the floor of the hall round each stair house every 5 blocks (not in the central hall, the bazaar, nor
  the west crown's, the armory: their own lanterns light them).
  Every place a player stands in a stairwell, a foot corridor, a stair house
  or its hall has block light 8 or more (`blockrender.light`, Bedrock levels; 8
  is the least anywhere), so no hostile mob spawns there. Every building's
  interior is lit too (see *Interiors*).

### Interiors

The user: "I want to add interiors to all the buildings. Small houses would be dwellings. Other buildings
would have different dedicated roles like an enchantments and potions building ... An armory/smithy/blacksmith
with storage for each type of weapon with item frames ... an archery range, and a lounge/library with seats and
chairs and fireplaces ... make sure everything has good lighting but be creative with sources to match the theme
of the building, and make sure to leave walking paths through the areas." Every block is a Bedrock block
(the user plays Bedrock). Item frames and armour stands are entities: the exports list them to place by hand.

`lothras_interiors.py` is the kit: a seeded wall packer puts furniture against the walls and keeps the middle free,
then `light_up` places the fewest themed lights that bring every standing cell to light 8. The halls have their
own modules: `lothras_arcanum.py`, `lothras_armory.py`, `lothras_chapel.py`. `interiors_render.py` draws them and exports the armory
and the Arcanum.

| Building | Where | Inside | Light |
|---|---|---|---|
| Dwellings (17) | houses on the lowest rings | 4 x 5 inside or more; seeded layouts (single, couple, scholar, family): beds, kitchen (smoker, crafting table), table and chairs, chests and barrels, bookshelf and lectern, plants, rugs | a lantern on the furniture, candles on the table, a lantern on chains, a shroomlight in the ceiling |
| Shops (5) | market houses | a counter, wares (barrels with item frames), the trade's workstation: baker (smoker), herbalist (composter), cartographer, fletcher, weaver (loom); a sixth trade, jeweller, waits for a sixth shop | a lantern on the counter or on chains |
| Arcanum | hall under the cherry garden, portal of 3 warped doors from the market tier | ground: foyer with a 2-wide stair, enchanting chamber (table, 26 bookshelves at the 1-block gap, crying obsidian, amethyst pillars, lectern, lapis chest), alchemy lab (brewing stands, water cauldrons, a soul campfire, 6 ingredient barrels with item frames); upper floor: arcane library (shelf rows 3 high, aisles 2 wide, lecterns, reading desks) | end rods, candles, sea lanterns set in the floor between the storeys, crying obsidian |
| Armory | west crown hall (y 243) round the stair house | weapon hall: a double chest and item frames per weapon (sword, axe, bow, arrow, crossbow, trident, shield), armour stands; smithy: forge with a lava cauldron behind iron bars between lit blast furnaces, a flue to a chimney, anvils, smithing table, grindstone, quench cauldron, metal barrels; archery range: 4 lanes, target blocks in a hay backstop 15 to 18 blocks from a red-carpet shooting line behind a fence rail | lanterns on chains, glowstone behind iron bars, the forge |
| Lounge and library | west crown hall above (y 255) | two fireplaces (campfires in blackstone hearths, chimney breasts outside the wall), armchairs and a table at each, a round reading table with 8 chairs, bookshelves and lecterns | the fires, lanterns on bookshelves and chains |
| Chapel | hall under the turret ring, door from the cherry garden | pews either side of a centre aisle 3 wide (cyan carpet), altar of chiseled blackstone and gold, lecterns, blue and yellow glass | candles, lanterns on chains |
| Keeps | every needle's top | central keep: great hall (long table, chairs, throne on a dais, banners); the peak keeps: guard rooms (beds, table, chests, armour stand) | lanterns on chains |
| Covered bazaar | central hall under the market tier (y 230), four gateways | a ring of 8 open huts round the plaza (counter, awning, job block, vendor, item frames), a loop and a mall walk 4 wide, 15 walk-in mall shops against the wall, a gallery on their roofs with 4 upper shops and a tea house; see *The covered bazaar* | lamp posts, lanterns on long chains, a lantern and candles in each hut, each shop's own lanterns and candles, the kitchen fires |
| Turrets, keep turrets | rings and keep rims | lookouts and stores (chests, barrels) | a lantern |
| Tiny houses (3 x 3) | round the keeps | wayshrines: candles on a bracket, a banner | candles |

`tests/test_lothras_interiors.py` checks that every building has an interior, every floor cell and room is
reached 2 wide with 2 of headroom from the door (1 wide only in the tiny buildings), every furniture face that is
used is reached, no floor is more than 45% full, every standing cell has block light 8 or more, the enchanting
table has 15 bookshelves or more at the gap, every weapon section has its frames, the range is 15 or more long,
and every interior block exists in Bedrock.

To make room for dwellings and halls the lots changed: a house is now 6 x 7 to 8 x 9 (4 x 5 inside or more)
and a market house 5 x 7 to 6 x 8, a lot keeps 2 blocks clear all round (so the diagonal walks stay 2 wide) and
may stand 1 block from the terrace wall above. Fewer, bigger houses fit: 14 dwellings on the central ring
(20 before), 3 on the west crown (10 before), none on the south crown (2 before; the east crown had none),
and the 8 tiny houses are wayshrines, and 5 shops (15 market houses before).

`interiors_render.py` writes `out/lothras_interiors_*.png` and the armory and Arcanum exports in
`out/lothras_armory_3d/` and `out/lothras_arcanum_3d/` (litematic, mcstructure, 3D viewer, placement notes).

### The covered bazaar

The user: "What could we fill the bottom floor of the large central building with? Like y230 or 229. Feels like a
large market or little shops could be interesting." Then: "Can you make a bazaar with like inside buildings and shops
inside it, around the outside sections? Like a mall inside around the sides, if there is room. Then the little huts
like you have, on the inside section". The bottom floor is the hall round the central stair house: floor top y 230
(floor blocks y 229), inside the market tier's terrace wall (73 across), 12 high under the market floor (y 242).
`lothras_bazaar.py` makes it a covered bazaar, laid out round its walks first (the standing feedback: "leave walking
paths ... Sometimes you have put too many things close together with no room to walk"). From the middle out: the
plaza, one ring of open huts, the loop, lamp posts, the mall walk, then the mall of walk-in shops against the wall,
with a gallery on their roofs. Every size is an ESTIMATE.

| Part | What | Size |
|---|---|---|
| Plaza | clear floor round the stair house and its door | 5 blocks all round (to 9.5 from the axis) |
| Huts | one ring of open-front huts facing the plaza: fence posts and warped plank walls, a counter (candles and wares on it), the vendor's place, the trade's job block between its stock, three item frames on the back wall showing the wares, a lantern, a striped wool awning over the hut and its customers' row; 2 rows kept clear in front of every counter | 8, each 5 x 5, within 17 of the axis |
| Loop | round the hall outside the huts | 4 wide (17 to 21 from the axis) |
| Lamp posts | warped fence posts with a lantern on top between the loop and the mall walk (none near the diagonals, where a post would pinch the way 2 wide) | 9 |
| Mall walk | in front of the shopfronts, all the way round | 4 wide (22 to 26 from the axis) |
| Mall shops | every hall cell from 26 out to the wall, drawn on a grid of 3 x 3 blocks (so every shopfront is straight runs of 3 or more) and cut by party walls of smooth quartz along rays from the axis, about one shop per 21 degrees; each a room behind a shopfront of polished blackstone pilasters, display windows of cyan glass panes and a quartz brick lintel, a warped door with an item frame over it showing the trade; inside, placed round a walk 2 wide from the door by the interiors kit: the trade's job block and its vendor, a counter of goods, two barrels of wares under item frames, storage (shelves for the scribes and chart-makers) | 15 rooms of 69 to 105 floor cells (8 to 15 across), 5 high under the gallery deck |
| Aisles and gateways | straight aisles 5 wide from the plaza to each gateway, through the shop ring as a passage under the deck; the old gateway on -z and three new ones (+x, +z, -x), each 3 wide and 3 high under a chiseled blackstone band, with three warped doors under a quartz brick transom; a new one moves along the wall until the lowest ring's walk in front of it is clear | +x moved 5 blocks and +z 4 (a house and a cherry tree stood in front of the middle); -x in the middle; none skipped |
| Gallery | the shops' roofs (warped planks) round the wall, railed with warped fence, reached by two straight flights of smooth quartz stairs (3 wide, on polished blackstone bricks) that climb through gaps in the shop ring | floor y 236, about 10 wide; 6 blocks of headroom under the market floor |
| Upper shops | walk-in shops against the wall off the gallery, kept 3 clear of the railing | 4, of 37 to 39 floor cells, 6 high |
| Tea house | on the gallery's +x side, its deck reaching out over the mall walk: a kitchen against the wall (lit smokers, barrels, kettles: cauldrons over campfires) behind a quartz counter, two cooks, five tea tables with spruce chairs along the railing, a walk 4 wide between | 15 either side of the axis |

The trades are new to the city (the street stalls sell flowers, groceries, potions, bread, cloth and jewels) and none
repeats. Each job block gives its vendor a profession in Bedrock, so all thirteen professions work here:

| Huts (round the plaza) | Job block (profession) |
|---|---|
| Butcher, poulterer | smoker (butcher) |
| Spice and tea merchant | composter (farmer) |
| Chandler and charms, curio dealer | brewing stand (cleric) |
| Scribe and bookbinder | lectern (librarian) |
| Cartographer | cartography table (cartographer) |
| Dyer | loom (shepherd) |

| Mall shops (round the wall, from +x toward +z) | Job block (profession) |
|---|---|
| Stonemason | stonecutter (mason) |
| Toolsmith, ironmonger | smithing table (toolsmith) |
| Armourer, bellfounder and lampsmith | blast furnace (armorer) |
| Cutler and bladesmith | grindstone (weaponsmith) |
| Fletcher and bowyer, crossbow and trident maker | fletching table (fletcher) |
| Leatherworker, saddler and farrier | cauldron (leatherworker) |
| Provisioner, fishmonger | barrel (fisherman) |
| Seed and grain merchant | composter (farmer) |
| Glassblower and bottler | brewing stand (cleric) |
| Tailor and hatter | loom (shepherd) |
| *Upper shops:* enchanted books and scrolls; rare curios and relics; charts and globes; fine tack and harness | lectern; brewing stand; cartography table; cauldron |

Light ("be creative with sources to match the theme"): no floor lamps here. 9 lamp posts stand between the loop and
the mall walk; 69 lanterns hang on long chains from the ceiling over the plaza, the loop and the walks, 8 under the
deck in the gateways' passages and 57 on chains over the gallery, and 14 stand on the railing posts over the stairs
(nothing hangs over a flight, where it would catch a climbing player's head). Each hut has a lantern and three candles
on its counter. Each shop is lit by its trade's own sources first (forge lanterns on chains for the smiths, soul
lanterns on the stock for the brewers, candles on the counter for the scribes and chart-makers, lanterns on the stock
for the rest), then lanterns on chains where still dark: 76 lanterns, 2 soul lanterns and 13 sets of candles in all,
with the smiths' lit blast furnaces. The fewest are placed (a greedy cover) until every cell a player stands on, on
both levels, the flights and in every shop, has block light 8 or more.

The vendors (8 in the huts, 19 in the shops) and the two cooks are villagers, and the item frames entities:
`bazaar_render.py`'s export lists each with its position and item at the end of
`out/lothras_bazaar_3d/lothras_bazaar_placement.txt`. `tests/test_lothras_bazaar.py` checks the huts (one ring of 8
inside the loop, each with its job block, vendor, frames and lantern), that no trade repeats nor repeats a street
stall's, the 2 clear rows in front of every hut counter, every hut counter and every shop door's step reached 2 wide
from every gateway, the mall shops (12 or more round the wall, each with a door, display windows, an item frame over
the door, its job block and vendor, room 4 x 4 inside), that each shop is closed but for its door and lit to 8, the
plaza clear, the loop, the mall walk and the aisles to all four gateways walked by a 4 x 4 window, the gateways
reached from the stair house, the gallery and its upper shops reached by two straight flights with 2 of headroom, the
tea house, the light, and that every block exists in Bedrock; `tests/test_lothras_interiors.py` walks and lights
every shop's furniture with the other interiors. `bazaar_render.py` writes
`out/lothras_bazaar_{iso,mall_iso,plan,balcony_plan,section,lanes}.png` and `out/lothras_bazaar_3d/` (litematic,
mcstructure tiles, behaviour pack, 3D viewer, placement notes). The export holds only the hall and its terrace wall (y 229 to
241, the market tier's disc); every other cell of its box is structure void, so the pack loads straight into the
built city and leaves the lowest ring round the hall as it is. The pack has functions in the city pack's style:
`/function lothras_bazaar/normal/prepare`, `build`, `cleanup`, `tp_bazaar`, and the same under `flat/` for a Flat
world (95 lower), each build checking the world kind by the block at 0 -61 0.

## City builders (`citykit.py`, `peaktowers.py`)

These are city code, not library code.

- **`citykit.py`:**
  - The site: `load_mountain()`, which builds the Terrain from
    `mountain/mountain.py`'s own `spec()`.
  - Footprints: `disc`, `perimeter`, `edge_distance`, `rect`, `components` (4-connected patches).
  - Buildings: `house` with a `hip_roof`, `tower`, `cylinder`, `cone`,
    `grove`, `place_lots`.
  - Lines: `bridge` (walkable decks: `bridge_arch`, `bridge_surface`), `leg`, `thick_line`.
  - Stairs between tiers: `tier_flight` (plans a flight in a canonical frame), `to_world`, `side_dir`.
  - Rock: `solid_of_revolution` (needles and corbels); `rock_pick` and
    `from_peak` (rock grown out of a peak without overhangs).
  - Clouds and views: `clouds`, `carve`, `front_point` (a label anchor the
    front-left camera can see), `render_city` (the front-left, front and
    close views, or those named in `views`).
- **`streetkit.py`:** the street life pass (`street_life`), its lane check
  (`lane_ok`, `lanes_kept`, `windows`) and its builders (lamps, benches,
  stalls, fountains, planters, the lighting pass).
- **`peaktowers.py`:** `peaks` (the three lesser peaks), `heading` and
  `brace`.
- **`citycache.py`:** `load_city()`, the built city shared by every scene and
  test that needs it: the mountain's Terrain and `lothras.build_city`'s World,
  anchors and peak needles. The first caller builds it (about a minute and a
  half) and pickles it to `out/_lothras/city-<key>.pickle`; every later caller,
  in the same process or another, loads it in about a second and gets a fresh
  copy it may change. The key hashes every file in `scenes/lothras/`,
  `scenes/highneedle/` and `blockrender/` (with the Python and numpy versions),
  so any change builds afresh. Scenes that start together wait on a lock while
  one of them builds; the file is written whole or not at all.
  `LOTHRAS_CITY_CACHE=0` skips the disk cache. Its functions are partials, not
  closures, so the city pickles (`rad` in `needle_city`, the bazaar's
  `booth_frame` and `flight_cells`).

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
`lothras.py` renders every view, or only the views named on its command line
(`iso`, `front`, `close`, `back`, `greens`, `section`, `cutaway`): the
manifest runs them as a few scenes side by side, so the longest Lothras scene
no longer holds up a parallel render, and each loads the one cached build.
