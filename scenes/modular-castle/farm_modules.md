# Farm plots and animal pens (optional plots)

Scene: `farm_modules.py` (builders in `farm_kit.py`). Render with
`python -m blockrender scenes/modular-castle/farm_modules.py`.
Everything is a proposal. All sizes are ESTIMATE except the 16 x 16 plot and
the 16 x 32 / 32 x 32 multi-plot footprints, which Derek asked for (USER).

## Shared rules (all farm modules)

- **Materials:** the castle list. Stone-brick body (70/18/12 plain/cracked/mossy),
  cobblestone base course, stone-brick stairs/slabs/walls and chiseled keystones,
  deepslate-tile (slate) roofs, dark oak doors. Farm dressing is extra: oak
  fences and fence gates, hay, barrels, chests, composters, cauldrons, hoppers,
  ladders, oak slabs, spruce logs and planks (hen-house posts and floor),
  pumpkins and melons, beehives, a bee nest, campfires, candles, a honey block, flowers, lanterns.
- **Farm style accents:** accent A goes only on the caps of the 2 x 2 corner piers
  and the two gate piers, the same way the curtain keeps it to the coping.
  Light colourway = diorite caps, dark = deepslate-brick caps.
- **Enclosure in the edge rows** (local 0 and 15). A neighbour's edge row
  stands beside it, so every seam is 2 thick. There are two kinds:
  - *wall*: a cobble row, a stone row and a slab cap, 2.5 high (the barmkin height);
  - *fence* (pastures, coop, bee garden, livestock yard): a cobble sill with oak
    fence on top and stone piers every 3 blocks. That is 2.5 high, so nothing
    jumps it, and you can still see the animals and the flower beds.
- **Capped ends:** 2 x 2 corner piers, one row above the wall, with accent caps.
  No raw wall ends.
- **Gate** on the outward face at local 7-8: piers either side carry accent
  blocks and lanterns, with stone-brick stair springers, a chiseled keystone
  pair and a slab on top. The gate itself is two oak fence gates.
- **Seam slots** at local 7-8 on every other side: a knock-out panel
  (cobblestone in the wall, between piers with a chiseled marker). To join a
  neighbour, knock out both panels and add a step if the datums differ.
  Low enclosures have no walk door. Plots never join the curtain (in the v3
  site view they stand outside the ward).
- **Nothing crosses a seam.** Roofs on buildings whose back wall stands in the
  edge row have no overhang on that side. A script check confirms every
  block stays inside its plot.
- **Airlock (every animal plot):** the main gate opens into a vestibule
  (2 x 2 on a 16 plot, 4 x 2 on the livestock yard), closed by an inner pair
  of fence gates. Close one gate before opening the other, so the herd can't
  slip out.
- **Corner shelter (pastures, pig pen):** a 6 x 6 byre/sty in the back-right
  corner, including the two edge rows. Its back and side walls are the edge
  rows (cobble base, 4 rows of stone), the 2 x 2 corner pier is its corner and
  the slate roof caps the pier. It is open on the two inner sides under an
  oak beam on one oak-log post, so the herd can walk in, and it keeps the
  rest of the plot open. It is the corner farthest from the gate.
- **Floors:** 2-thick ground slab (top block at datum-1, dirt below).
- **Vertical standard** (kit.py, catalog.md): a storey is 6 rows (2-row slab +
  4 clear rows). Outbuildings (tool shed, hen house, granary body) have one
  ground storey of 4 clear rows, open to the roof. Barns, the stable range and
  the windmill are whole storeys of 6 rows; an upper floor (hay loft, mill
  floor) is a 2-row slab at datum+4..5 and walks at datum+6. Windows are 2 rows
  at floor+1 and floor+2. Cart doors are 4 tall (the clear rows).
- **Kit registry:** `kit.modules()` lists these builders next to the castle
  modules (keys crop, cows, sheep, pigs, coop, bees, field, barn, grange, yard, and
  the tree farms: trees, tree_oak, tree_birch, tree_spruce, tree_dark_oak,
  hut; `farm_kit.MODULES`).
  Catalogue entry: "Farm and pen modules" in `catalog.md`.
- **Crop beds (USER: "multiples of 8 for each crop, 8 or 16 of each";
  pumpkins and melons half, "since it would need to be every other"):** crop
  rows run along z and are 8 or 16 farmland long, so each crop gets 8 or 16
  blocks. Pumpkin and melon stems stand on every other block of their row
  (from the first block), with plain dirt between them for the fruit, so a
  row of 8 holds 4 stems and a row of 16 holds 8. Water channels run the
  length of the rows; every farmland block is within 4 of water.
  **Script check** (`farm_kit.check_crops`, run by every builder with crop
  rows and again by `farm_modules.py`, which prints the counts): farmland per
  crop is a multiple of 8 (stems: of 4), no bare farmland, every farmland block
  within 4 (square) of water on the same level, and every stem has a free
  dirt / farmland / grass block beside it for the fruit.
- **Multi-plot modules** have no seam walls inside. Where their plots meet on
  an outer side, a 2-wide seam pier marks the line. Each 16-block segment of an
  outer side keeps its own seam slot (local 7-8 and 23-24).

## 16 x 16 modules

Derek's feedback (latest round, USER): "The chicken coop should just be 1
block off the ground. I want farm plots that let me have multiples of 8 for
each crop I grow. 8 or 16 of each, generally. Stuff like pumpkins or water
melons would be half since it would need to be every other." So the hen house
now stands 1 block up (both coops), the crop farm and the grange fields are
rows of 8, and a new 16 x 32 **crop field** has rows of 16.

| Module | Wheat | Carrots | Potatoes | Beetroot | Pumpkin stems | Melon stems | Farmland |
|---|---:|---:|---:|---:|---:|---:|---:|
| Crop farm (16 x 16) | 16 | 16 | 16 | 16 | 4 | 4 | 72 |
| Crop field (16 x 32) | 16 | 16 | 16 | 16 | 8 | 8 | 80 |
| Grange fields (32 x 32) | 16 | 16 | 16 | 16 | 4 | 4 | 72 |

Derek's feedback (round before): keep the grange, the tithe barn + stable yard
and the crop farm. Replace the shared animal pen with a full pen per species
for large herds (or one big yard for all of them), a dedicated raised chicken
coop, and a plot for bees and flowers. The old animal pen, orchard + apiary
and kitchen garden + hen house are retired.

| Module | Colourway (shown) | What is in it | Minecraft mechanics |
|---|---|---|---|
| **Crop farm** (rows of 8) | light | Rows of 8 along z (z 2..9) either side of the 2-wide central path (x 7..8). Left: wheat x 1..2, water channel x 3, carrots x 4..5, pumpkin stems x 6. Right: melon stems x 9, potatoes x 10..11, water channel x 12, beetroot x 13..14. **Wheat, carrots, potatoes and beetroot 16 each; pumpkins and melons 4 stems each** (stems at z 2, 4, 6, 8, the fruit on the dirt at z 3, 5, 7, 9). Tool shed 5 x 4 with slate roof (unchanged, it still fits behind the rows), 3 composters, hay and barrels | Farmland hydration: every block within 4 of water (script check; the stems at x 6 and x 9 are 3 from a channel). A stem grows its fruit on a free dirt, grass or farmland block beside it; here that is the dirt between the stems in its own row (the path beside it does not count). Lanterns on posts in the channels keep the light at 9+ for night growth. Composters turn surplus crops into bone meal. The wall stops mobs trampling the crops. |
| **Cow pasture** | dark | The whole plot is open grass for **11 cows**. Airlock behind the gate, water trough of 4 cauldrons, corner byre with the hay store (5 hay, 2 barrels, chest), 2 lantern posts. Fence enclosure | Breed with wheat, milk with a bucket. About 170 grass blocks for the herd. Lanterns stop mob spawns in the field. |
| **Sheep pasture** | dark | All grass, no paths, for **13 sheep** (one black). Airlock, water trough of 4 cauldrons, corner byre with hay, 2 lantern posts. **Shearing fold** on the -x side (4 x 4, fenced, gate to the field) with a wool chest, a barrel and wool | Sheep regrow wool by eating grass, so the field stays all grass. Lead a sheep into the fold with wheat and shear it there. Dye a sheep for coloured wool. |
| **Pig pen** | light | **11 pigs**. Low stone wall. A 6 x 6 mud wallow with a water hole and trodden dirt round it, a feed trough (3 composters on a slab kerb), 2 water cauldrons, airlock, corner sty with hay, barrels and a chest | Breed with carrots, potatoes or beetroot. Mud is decoration (pigs don't need it). The sty keeps them dry. |
| **Chicken coop** | light | A stone **hen house raised 1 block (USER) on short spruce posts** (5 x 5 body, 1 row of posts, spruce floor at y 1 so the hens walk at y 2, 4 wall rows, slate roof). A short 2-wide **oak-slab ramp** of 3 half-steps climbs to the pop hole; the keeper climbs a 2-rung **ladder** to a door. Two **nest boxes** project from the front: hens sit on **hoppers** (y 1, level with the floor) that drop the eggs into **egg chests standing on the ground** right under them (y 0), so eggs are still collected from the front of the coop. Fenced run for **13 chickens** (one on a nest), gravel dust bath, feeder (composter of seeds) and water, airlock | Hens lay where they stand, so on the hoppers the eggs go straight into the chests. Slab steps are half a block, so chickens can walk up. Breed with seeds. |
| **Bees + flowers** | dark | No trees. A flower meadow in striped beds on a gravel cross of paths: **12 flower types** (red, orange, pink and white tulips, allium, oxeye daisy, dandelion, cornflower, poppy, lily of the valley, azure bluet, blue orchid). **6 beehives** over campfires with slab hoods (3 round the central crossing, a row of 3 on the back wall) and **1 bee nest** over a campfire. A bench, and a 4 x 5 stone **honey-and-candle hut** with a slate roof, barrels with candles, a chest and a honey block at its door. Fence enclosure so the beds show | A campfire under a hive calms the bees, so you can take honey bottles and honeycomb (shears) safely. Bees fly to flowers within about 22 blocks. Honeycomb makes candles. |

## Multi-plot specials (proposals)

Latest round: a new **crop field** (16 x 32); the grange fields are now rows
of 8; the livestock yard's coop is 1 block up like the coop plot. The tithe
barn + stable yard is unchanged.

### Crop field: 16 x 32 (two plots deep) (`field`, `farm_kit.crop_field`)
- **Rows of 16** along z (z 2..17), 16 of each crop (USER: "8 or 16 of each").
- **Right (+x) bed:** wheat x 10, carrots x 11, water channel x 12, potatoes
  x 13, beetroot x 14: **16 each**. Lantern posts on the grass verge at x 9.
- **Left (-x) bed:** free dirt row x 2, pumpkin stems x 3, water channel x 4,
  melon stems x 5, free dirt row x 6: **8 pumpkin and 8 melon stems** on
  every other block (z 2, 4, ... 16); the fruit grows on the dirt between the
  stems and on the dirt rows outside them. The stems are on the -x side, the
  crops on the +x side, so the low wall nearest the camera hides only the dirt
  rows.
- **Central path** x 7..8 from the gate to the back, a cross path at z 19,
  and a **store yard** behind the rows: tool and seed shed 5 x 5 with slate
  roof (x 9..13, z 25..29, door -x), 3 composters, hay, barrels, a chest and
  the harvest of pumpkins and melons stacked by the shed. Lanterns on posts
  in both channels and on the verges.
- Wall enclosure, castle gate at x 7..8; a seam pier marks the line between
  the two plots on the outer sides (no seam wall inside).
- **Mechanics:** every farmland block within 4 of water (script check); each
  stem has free dirt beside it; light 9+ from the lanterns.

### Tithe barn + stable yard: 32 x 16 (two plots side by side)
- **Tithe barn**, 18 x 9, one storey (6 rows of stone), open to a slate roof (45 degrees). Its back wall is
  the module's back edge row. It has front buttresses, ventilation slits, and a
  4 x 4 cart door with dark oak doors below, plank leaves above, stair springers
  and a chiseled keystone row.
- **Stable range**, 9 x 9, one storey (6 rows): three 2-wide horse stalls with fence-gate fronts, hay
  and a water cauldron in each, plus a tack room (barrels) with its own door.
- **Stable yard** in front: trough, hay, a horse tied up, lantern posts, and the main
  gate centred on the front (it stands on the internal seam line, which is
  allowed because there is no seam wall inside the module).
- **Mechanics:** horses are tamed and saddled; stall fronts are closed fence gates;
  hay bales breed and heal horses. The barn is bulk storage.

### Grange (manor farmstead): 32 x 32 (four plots)
- **Fields** at front left: rows of 8 (z 2..9), laid out as the crop farm with
  a 1-wide walk at x 7 instead of the 2-wide path: wheat x 1..2, water x 3,
  carrots x 4..5, pumpkin stems x 6, walk x 7, melon stems x 8, potatoes
  x 9..10, water x 11, beetroot x 12..13. **Wheat, carrots, potatoes and
  beetroot 16 each; pumpkins and melons 4 stems each.** Lanterns on posts in
  both channels.
- **Granary** at front right, 9 x 7, raised on staddle stones (stone-brick wall
  posts, 1 row) under a 2-row spruce floor slab (walks at datum+3), 4 clear rows
  of stone wall, slate roof, and a stone-stair flight up to a landing at the door.
- **Paddock** at right centre with cows and sheep, a gate off the farmyard, a trough and hay.
- **Farmyard** in the centre (gravel) with a covered well, hay, barrels, composters,
  chickens and a horse.
- **Tower windmill** at back left: octagonal stone tower 7 x 7, 2 storeys (12 rows,
  mill floor slab 4..5, cap deck 10..11), side windows at 1..2 and 7..8, a
  secondary-accent band (the top row) under a slate cap, and four sails (oak arms, wool cloth)
  on the front face. Sail radius 5, so the sails stay inside the plot.
- **Great barn** at back right, 18 x 9, 2 storeys (12 rows) with a hay-loft slab at
  4..5 (walks at datum+6) and loft windows at 7..8; back wall in the edge row; cart door.
- **Mechanics:** fields are hydrated within 4 (script check). The windmill and granary are
  dressing and storage, because vanilla has no milling. In the game the well
  should be a 2 x 2 pool for an infinite water source; it is drawn 1 x 1 here.

### Livestock yard: 32 x 32 (four plots)
Why 32 x 32 and not 32 x 16: four species each need room for a herd. On
32 x 16 the four paddocks would be about 7 x 13 each, smaller than half a
single pen. On 32 x 32 each paddock is about 12 x 13 (the back ones about
11 x 16) around a 4-wide central aisle, with one shared byre and one shared
airlock gate. That is still less wall, shelter and gate than four separate
16 x 16 pens.
- **Shared airlock:** the main gate (x 15..16) opens into the first two rows
  of the aisle (4 x 2), closed by inner fence gates at z 3.
- **Central aisle** x 14..17, z 1..22 (path), fenced at x 13 and x 18. Each
  paddock has its own fence gate off the aisle (z 7 front, z 19 back).
  Fences at z 14 divide front from back paddocks.
- **Cows** front left (8), trough and hay. **Pigs** front right (8), mud
  wallow with water, feed trough (composters), cauldrons. **Sheep** back left
  (9, one black), all grass, trough and hay. **Chickens** back right (10), the
  same raised coop as the chicken-coop plot (1 block up on short spruce
  posts, 3-step slab ramp, ladder, nest boxes on hoppers, egg chests on the
  ground under them), water and a feeder.
- **Shared stone byre** x 12..19, z 23..31: one storey (6 rows), back wall in
  the edge row, gable facing the aisle with the 4-wide cart door at the aisle
  end, front buttress, hay and barrels inside, fence-gate doors in both side
  walls into the sheep and chicken paddocks.
- **Seam rules:** no seam walls inside; 2-wide seam piers where the plots meet
  on the -x, +x and back sides; seam slots at local 7..8 and 23..24 on the
  sides (the back middle is the byre).

## Tree farms (proposals)

Derek's request (USER): "A large 32x32 or rows of 16x32 plots for tree farms
with a central logging hut. Or maybe I make tree plots outside the main
castle for different species of trees." Three options, all drawn here.
Scene: `tree_farms.py` (builders in `farm_kit.py`, the groves in
`tree_farms.py`). Render with
`python -m blockrender scenes/modular-castle/tree_farms.py`.
Renders: `tree_farm_a_iso.png`, `tree_farm_b_iso.png`,
`tree_groves_site_iso.png`, `tree_groves_close.png`, `tree_farm_compare.png`.

**Bedrock growth rules (checked by script for every sapling spot):**
- Light 9+: saplings grow by sky light in the day; at night a lantern must be
  within 5 steps (light 15 minus the Manhattan distance; the lanterns stand on
  1 fence, so they sit 1 above the sapling). Every sapling in every option gets
  9 or 10. The lanterns also stop mobs spawning among the trees.
- Headroom: nothing solid (walls, roofs, posts, lanterns) in the 3 x 3 column
  above a sapling, up to 7 rows (oak), 8 (birch), 10 (spruce), 9 (cherry,
  dark oak), and open sky for giant spruce and jungle. Leaves of a neighbour
  are fine; they get replaced as the tree grows.
- Spacing: 1 x 1 species (oak, birch, spruce) on a 4 grid, so 3 blocks
  between saplings; cherry on a 5 grid. 2 x 2 species (dark oak, giant
  spruce, jungle) only grow from four saplings in a square on one level; their
  squares sit 4 blocks apart. In the groves on the slope each square is
  levelled to its highest block first.
- Drawn as a worked farm: grown trees, cut stumps (a felled tree leaves its
  bottom log here: break it and replant) and fresh saplings mixed.
- Ground: grass with dirt paths; coarse dirt round the hut; podzol under the
  giant spruces.

**Logging hut** (shared by A and B, `farm_kit.logging_hut`): 8 x 6 stone body
(cobble base course), 4 wall rows open to a slate gable along z (overhang 1,
45 degrees). The front (-z) is an open bay between stripped-oak posts under a
stripped-oak lintel beam; the front gable has a stripped-oak beam on the wall
head and a 2-wide king post. Spruce-plank floor. Inside: crafting table,
two double chests on the back wall, three barrels, a hanging lantern. Dark oak
doors with a chiseled lintel on the other faces. Woodpiles of log piles under
the -x eaves; a chopping block, a stripped log, and the **sapling nursery**:
a bench of top oak slabs with potted saplings (stock for replanting; potted
saplings never grow), plus a composter for bone meal.

### Option A: tree farm, 32 x 32 (four plots) (`trees`, `farm_kit.tree_farm`)
- **One species per quadrant:** oak front left, birch front right, spruce
  back left (8 spots each, trunks at local 3, 7, 11 and mirrored, minus the
  corner by the hut), dark oak back right (three 2 x 2 squares at (26, 20),
  (20, 26), (26, 26)). Drawn: 8 oak, 8 birch, 8 spruce, 3 dark oak squares.
- **Harvest rotation:** the oak quadrant is drawn just felled and replanted
  (1 grown, 3 stumps, 4 saplings), the others mixed, the way you would cut
  one quadrant at a time.
- **Hut** in the middle, x 12..19, z 13..18, doors on the -x, +x and back
  faces, open bay to the front; coarse-dirt work yard x 10..21, z 11..20.
  Woodpiles x 11 (z 13..14 and 17..18) either side of the -x door and x 20,
  z 17..18. Chopping block, nursery bench (oak, birch, spruce) and composter
  in front of the bay.
- **Paths:** 2 wide from the yard to all four sides (x 15..16 and z 15..16),
  so every quadrant is reached from the hut.
- **Lanterns:** 4 low lanterns per 1 x 1 quadrant at (5, 5), (9, 5), (5, 9),
  (9, 9) and mirrored; 4 in the dark oak quadrant; post lanterns at the gate.
- **Seam rules:** low stone wall; no seam walls inside; seam piers at local
  15..16 on the -x, +x and back sides; seam slots at 7..8 and 23..24; one
  gate on the front at x 15..16.

### Option B: a row of 16 x 32 tree plots (`tree_oak`, `tree_birch`, `tree_spruce`, `tree_dark_oak`, `hut`)
- **Layout chosen: a 16 x 16 logging-hut plot at the end of the row**, not a
  hut in the middle plot. Why: every 16 x 32 plot stays a whole tree plot
  (a hut in the middle would take half a plot of trees), the row can grow by
  adding plots at the other end without moving the hut, and the hut plot is a
  normal 16 x 16 module. The free 16 x 16 behind the hut plot is left for a
  later plot (shown staked out).
- Shown: hut plot, then oak, spruce and dark oak plots (birch is the same
  builder). Each tree plot is 16 (x) by 32 (z) with its own fence enclosure
  (light, so the trees show) and gate on the front.
- **Inside a tree plot:** a path from the gate along the -x side (x 1..2) to
  the back, and a cross lane at z 7..8 that lines up with the side seam
  slots. Those slots are knocked out between neighbours, so one lane runs
  from the hut through the whole row. 1 x 1 species: trunks at x 4, 8, 12 by
  z 4, 11, 15, 19, 23, 27 (18 spots), low lanterns at x 6 and 10 on z 6, 13,
  21, 29. Dark oak: 2 x 2 squares at x 4 and 10 by z 3, 12, 18, 24 (8
  squares), a lantern at x 7 between each pair.
- **Hut plot:** wall enclosure, gate at x 7..8; the hut at x 4..11, z 9..14
  (doors -x and +x, open bay onto the lane); a 3-high woodpile under the -x
  eaves; log stacks 3 x 3 at x 11..13, z 1..3; chopping block; two nursery
  benches with all six species (oak, birch, spruce, cherry, dark oak, jungle)
  and two composters; a chest and barrel for saplings; four lantern posts.

### Option C: species groves outside the castle (`tree_farms.py`, no plot module)
- **Where (v3 ward):** further out than the farm plots, on the foot of the
  east slope, north of the farm lane. The site is extended east to x 149
  with the same hill formula. Six groves of 16 x 20 in two rows: front row
  (z 12..31): birch x 90..105, cherry x 110..125, oak x 130..145; back row
  (z 38..57): dark oak x 90..105, giant spruce x 110..125, jungle x 130..145.
  Small trees in front, tall ones behind. They stay clear of the tower apron
  (the first ring of cells, to x 87) and of every farm cell (the chicken coop
  ends at x 103, z 7).
- **Foundation:** none (loose groves on natural ground; only each 2 x 2
  sapling square is levelled to one height).
- **Looser style:** no walls or gates. A cobblestone kerb with oak fence on
  top that steps with the slope, open 2 wide facing the path, with two
  **marker posts** (stone-brick wall posts capped with that species' log and a
  lantern).
- **Lantern path:** from the east end of the farm lane (z -11..-10, which
  comes from the gate) north at x 106..107, then east along z 34..35 between
  the two grove rows, with short spurs to each opening and lantern posts
  every 8.
- **Trees:** birch and oak 10 each (staggered 4 grid), cherry 6 (5 grid), dark
  oak, giant spruce and jungle 4 squares each (6 grid). Podzol floor under the
  giant spruces, some coarse dirt in the dark oak grove. Low lanterns placed by
  script so every sapling gets 9+ counting the slope.

## On the castle hill (site view, v3 walled ward)

`farm_site_iso.png`, `farm_site_closeup.png`. The v3 ward (`vision.py`)
covers cells i 1..3, j 1..3 (x 24..71, z 24..71); cells are x = 8 + 16 i,
z = 8 + 16 j. All placements are proposals (ESTIMATE).

- **Why the second ring.** The corner towers, interval towers and gatehouse
  project 4 beyond the curtain's field face (x 20..23, x 72..75, z 20..23),
  so every cell of the first ring round the ward is cut by a tower, and the
  spec keeps that apron free ("towers may stick out, nothing is built outside
  the curtain"). (0,1) is also staked for the next ward, whose towers would
  reach x 4. The plots therefore stand on whole cells of the second ring and
  beyond, in front of the ward on the foot of the hill. The approach ramp and
  v3's own crop farm (x 28..43, z 1..16, g 4, plinth, by the gate road) stay
  as they are.
- **Row A, j = -1 (z -8..7):** cow pasture, pig pen, sheep pasture to the
  left of v3's crop farm; tithe barn and chicken coop to the right of the
  approach. Gates face the farm lane.
- **Farm lane:** z -11..-10 from x -24 to x 107, joined to the approach path
  (x 46..47, carried down from the foot of the ramp), with a spur to every
  gate and lantern posts every 8 on its outer side. Band j = -2 stays open
  grass: row A's gates open onto it.
- **Row B, along the approach below the gate (j = -4..-3):** bee garden and
  crop field to the left of the road, the grange as the outer farmstead to
  the right (the livestock yard would sit on the same 32 x 32). Their gates
  face a lower lane at z -60..-59 that the road (x 46..47, lantern posts)
  reaches.
- **Foundations** from the table, per plot (`farm_modules.pick_foundation`:
  cut pad if rise <= 4 and drop <= 2, else split pad, else plinth, else step
  a terrace). The foot of the hill is nearly flat, so every plot is a cut
  pad. Each builder is checked to place nothing outside its cells, and the
  crop check runs again on the site.

| Module | Cell(s) | x | z | g | Ground rise / drop | Foundation | Colourway |
|---|---|---|---|---|---|---|---|
| Cow pasture | (-2, -1) | -24..-9 | -8..7 | 1 | 0 / 0 | cut pad | dark |
| Pig pen | (-1, -1) | -8..7 | -8..7 | 2 | 0 / 1 | cut pad | light |
| Sheep pasture | (0, -1) | 8..23 | -8..7 | 2 | 1 / 0 | cut pad | dark |
| Crop farm (v3, vision.py) | off grid | 28..43 | 1..16 | 4 | | plinth | dark |
| Tithe barn + stable yard | (3..4, -1) | 56..87 | -8..7 | 2 | 0 / 1 | cut pad | light |
| Chicken coop | (5, -1) | 88..103 | -8..7 | 2 | 1 / 0 | cut pad | dark |
| Bees + flowers | (0, -4) | 8..23 | -56..-41 | 1 | 1 / 0 | cut pad | light |
| Crop field | (1, -4..-3) | 24..39 | -56..-25 | 1 | 0 / 1 | cut pad | dark |
| Grange (outer farmstead) | (3..4, -4..-3) | 56..87 | -56..-25 | 0 | 1 / 1 | cut pad | light |
| Tree groves (option C) | east, no cells | 90..145 | 12..57 | natural | | none (loose) | |

## Block counts

Counted with `kit.count` / `kit.grouped` (terrain excluded: natural ground,
paths, farmland, wheat, water, trees). "Other" holds the new farm blocks,
animals and flowers. A door counts once. `out/farm_materials.md` also has the raw
counts of farm blocks.

| Module | Size | Polished diorite | Deepslate bricks | Stone bricks (all kinds) | Cobblestone | Stone trim | Slate roof | Openings | Dressing | Other | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Crop farm | 16 x 16 | 16 | 0 | 154 | 81 | 57 | 42 | 3 | 22 | 65 | 440 |
| Crop field | 16 x 32 (two plots deep) | 0 | 17 | 195 | 119 | 93 | 49 | 3 | 29 | 86 | 591 |
| Cow pasture | 16 x 16 | 0 | 15 | 108 | 62 | 24 | 36 | 0 | 46 | 20 | 311 |
| Sheep pasture | 16 x 16 | 0 | 15 | 108 | 62 | 24 | 36 | 0 | 57 | 26 | 328 |
| Pig pen | 16 x 16 | 15 | 0 | 120 | 68 | 50 | 36 | 0 | 19 | 57 | 365 |
| Chicken coop | 16 x 16 | 18 | 0 | 150 | 73 | 31 | 49 | 2 | 42 | 77 | 442 |
| Bees + flowers | 16 x 16 | 0 | 18 | 122 | 74 | 34 | 20 | 3 | 40 | 186 | 497 |
| Tithe barn + stable yard | 32 x 16 (two plots) | 18 | 0 | 712 | 146 | 68 | 243 | 5 | 40 | 24 | 1,256 |
| Grange (manor farmstead) | 32 x 32 (four plots) | 16 | 18 | 1,451 | 226 | 133 | 352 | 18 | 98 | 291 | 2,603 |
| Livestock yard | 32 x 32 (four plots) | 18 | 0 | 383 | 154 | 64 | 121 | 6 | 162 | 143 | 1,051 |
| Tree farm (four plots) | 32 x 32 (four plots) | 0 | 18 | 230 | 153 | 129 | 80 | 3 | 47 | 74 | 734 |
| Oak plot (birch, spruce the same) | 16 x 32 (two plots deep) | 0 | 18 | 96 | 93 | 42 | 0 | 0 | 68 | 4 | 321 |
| Dark oak plot | 16 x 32 (two plots deep) | 0 | 18 | 96 | 93 | 42 | 0 | 0 | 60 | 4 | 313 |
| Logging hut plot | 16 x 16 | 18 | 0 | 166 | 83 | 58 | 80 | 4 | 19 | 109 | 537 |

Crop yield per harvest: the crop farm and the grange fields hold 72
farmland blocks each (16 each of wheat, carrots, potatoes, beetroot, 4
pumpkin and 4 melon stems); the crop field holds 80 (16 each, 8 + 8 stems). Herds as drawn: cow pasture 11, sheep pasture 13, pig pen 11,
chicken coop 13, livestock yard 8 cows + 8 pigs + 9 sheep + 10 chickens.
Tree farms: trees, leaves, saplings, podzol and coarse dirt count as terrain
here; `out/farm_materials.md` has their raw counts per module and for the
six groves (logs, leaves, saplings, log piles, lanterns, kerb blocks).

## Open points / estimates to check
- The enclosure height (2.5) and the fence-pier spacing (3) are estimates.
- Outbuildings are 4 clear rows open to the roof (no ceiling slab). Raise them
  to a full 6-row storey if they should carry a loft like the barns.
- Farm buildings use 45-degree slate roofs, lower than the steep crow-stepped
  roofs on the tower houses, so they read as service buildings. Steepen them
  if they should match.
- Animals are drawn as low-poly block figures for legibility. They are not to scale.
  Herd sizes are what fits the drawing; in the game each pen holds many more
  (vanilla has no hard cap; entity cramming only bites at 24 in one block).
- The hen house floor is one row of spruce planks on 1 row of short posts
  (USER: 1 block off the ground), not a 2-row slab (it is a light timber
  floor). Eggs: the egg chests stand on the ground under the nest-box hoppers
  (they still fit with the floor 1 up), opened from the front.
- Crop beds: rows of 8 / 16 per crop as asked. Pumpkin and melon stems share
  the dirt block between them for their fruit, which is a little slower than
  giving each stem its own block; say if each stem should get its own fruit
  block (fewer stems per row, or a dirt row beside each stem row as in the
  crop field).
- The crop farm's tool shed kept its size; the crop rows fit in front of it.
- The corner shelter's roof caps the back-right corner pier instead of the
  accent slab. Say if the accent cap should show above the roof.
- Shelter, airlock, fold, coop and hut sizes are estimates (constants at the
  top of farm_kit.py: AIRLOCK, SHELTER, FOLD_W/FOLD_Z, COOP, COOP_LEGS, HUT,
  YARD_*).
- The windmill is decorative. Its sails sit on the front face of the tower.
- Renders use a slightly steeper camera (pitch 42) so you can see over the low walls.
- Tree farms: tree shapes and heights are simplified Bedrock trees (oak 4-6
  trunk, birch 5-7, spruce 7-9, dark oak 6-7, giant spruce 17-20, jungle
  15-17); real giant spruce and jungle trees can grow to 30+. Light is checked
  as 15 minus the Manhattan distance to the nearest lantern, ignoring the
  little light that leaves take; the low lanterns stand on 1 fence (ESTIMATE).
- Site view: v3's crop farm (x 28..43, z 1..16) is off the 16 grid; on
  whole cells it would be (1,-1) or (2,-1), next to the approach. The plots
  sit a full ring out because of the tower apron; say if some should move
  into first-ring cells where a tower only clips a corner (that needs a
  smaller plot or a notched corner).
- Tree farm spacing (4 grid, 2 x 2 squares 4 apart), hut size (8 x 6), grove
  size (16 x 20) and the east extension of the site are estimates (constants
  at the top of farm_kit.py and tree_farms.py).
- Cut trees are drawn with their bottom log left as a stump. In the game you
  break it and replant on the same spot.
- Option B: the free 16 x 16 behind the hut plot is unassigned.
