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
  ladders, oak slabs, spruce logs and planks (hen-house stilts and floor),
  beehives, a bee nest, campfires, candles, a honey block, flowers, lanterns.
- **Farm style accents:** accent A goes only on the caps of the 2 x 2 corner piers
  and the two gate piers, the same way the wall bay keeps it to the coping.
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
  The site view shows one opened. Low enclosures have no walk door. If a
  plot later gets a curtain wall, the slot rules for the walk at datum+6 apply.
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
  modules (keys crop, cows, sheep, pigs, coop, bees, barn, grange, yard;
  `farm_kit.MODULES`).
  Catalogue entry: "Farm and pen modules" in `catalog.md`.
- **Multi-plot modules** have no seam walls inside. Where their plots meet on
  an outer side, a 2-wide seam pier marks the line. Each 16-block segment of an
  outer side keeps its own seam slot (local 7-8 and 23-24).

## 16 x 16 modules

Derek's feedback (this round): keep the grange, the tithe barn + stable yard
and the crop farm. Replace the shared animal pen with a full pen per species
for large herds (or one big yard for all of them), a dedicated raised chicken
coop, and a plot for bees and flowers. The old animal pen, orchard + apiary
and kitchen garden + hen house are retired.

| Module | Colourway (shown) | What is in it | Minecraft mechanics |
|---|---|---|---|
| **Crop farm** (unchanged) | light | Two 6 x 9 beds, each with a water channel down the middle: wheat and carrots on the left, potatoes and beetroot on the right. Central path, tool shed 5 x 4 with slate roof, 3 composters, hay and barrels | Farmland hydration: every block is within 4 of water (checked by the builder). Lanterns on posts in the channels keep the light at 9+ for night growth. Composters turn surplus crops into bone meal. The wall stops mobs trampling the crops. |
| **Cow pasture** | dark | The whole plot is open grass for **11 cows**. Airlock behind the gate, water trough of 4 cauldrons, corner byre with the hay store (5 hay, 2 barrels, chest), 2 lantern posts. Fence enclosure | Breed with wheat, milk with a bucket. About 170 grass blocks for the herd. Lanterns stop mob spawns in the field. |
| **Sheep pasture** | dark | All grass, no paths, for **13 sheep** (one black). Airlock, water trough of 4 cauldrons, corner byre with hay, 2 lantern posts. **Shearing fold** on the -x side (4 x 4, fenced, gate to the field) with a wool chest, a barrel and wool | Sheep regrow wool by eating grass, so the field stays all grass. Lead a sheep into the fold with wheat and shear it there. Dye a sheep for coloured wool. |
| **Pig pen** | light | **11 pigs**. Low stone wall. A 6 x 6 mud wallow with a water hole and trodden dirt round it, a feed trough (3 composters on a slab kerb), 2 water cauldrons, airlock, corner sty with hay, barrels and a chest | Breed with carrots, potatoes or beetroot. Mud is decoration (pigs don't need it). The sty keeps them dry. |
| **Chicken coop** | light | A stone **hen house raised on spruce stilts** (5 x 5 body, 2 rows of stilts, spruce floor, 4 wall rows, slate roof). A 2-wide **oak-slab ramp** climbs to the pop hole; the keeper climbs a **ladder** to a door. Two **nest boxes** project from the front: hens sit on **hoppers** that drop the eggs into **egg chests** below. Fenced run for **13 chickens** (one on a nest), gravel dust bath, feeder (composter of seeds) and water, airlock | Hens lay where they stand, so on the hoppers the eggs go straight into the chests. Slab steps are half a block, so chickens can walk up. Breed with seeds. |
| **Bees + flowers** | dark | No trees. A flower meadow in striped beds on a gravel cross of paths: **12 flower types** (red, orange, pink and white tulips, allium, oxeye daisy, dandelion, cornflower, poppy, lily of the valley, azure bluet, blue orchid). **6 beehives** over campfires with slab hoods (3 round the central crossing, a row of 3 on the back wall) and **1 bee nest** over a campfire. A bench, and a 4 x 5 stone **honey-and-candle hut** with a slate roof, barrels with candles, a chest and a honey block at its door. Fence enclosure so the beds show | A campfire under a hive calms the bees, so you can take honey bottles and honeycomb (shears) safely. Bees fly to flowers within about 22 blocks. Honeycomb makes candles. |

## Multi-plot specials (proposals)

The tithe barn + stable yard and the grange are unchanged this round.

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
- **Fields** at front left: two hydrated beds of 6 x 12 (wheat, carrots, potatoes).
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
- **Mechanics:** fields are hydrated within 4. The windmill and granary are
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
  same raised coop as the chicken-coop plot (stilts, slab ramp, ladder, nest
  boxes on hoppers, egg chests), water and a feeder.
- **Shared stone byre** x 12..19, z 23..31: one storey (6 rows), back wall in
  the edge row, gable facing the aisle with the 4-wide cart door at the aisle
  end, front buttress, hay and barrels inside, fence-gate doors in both side
  walls into the sheep and chicken paddocks.
- **Seam rules:** no seam walls inside; 2-wide seam piers where the plots meet
  on the -x, +x and back sides; seam slots at local 7..8 and 23..24 on the
  sides (the back middle is the byre).

## On the castle hill (site view)

| Module | Cell(s) | Datum | Ground in the plot | Foundation |
|---|---|---|---|---|
| Sheep pasture | (0, 0) | 7 | 2..7 (rise 0, drop 5) | plinth |
| Crop farm | (0, 1) | 11 | 3..12 (rise 1, drop 8) | plinth |
| Cow pasture | (0, 2) | 12 | 4..13 (rise 1, drop 8) | plinth |
| Pig pen | (0, 3) | 9 | 2..10 (rise 1, drop 7) | plinth |
| Tithe barn + stable yard | (2..3, 0) | 7 | 1..7 (rise 0, drop 6) | plinth |

The crop farm's +x seam slot is opened to the gatehouse yard (datum 12) with
one stair. Plots on the steep left slope sit right at the 8-block plinth limit.
Stepping the left column down a terrace (6) would need cut pads uphill, so
the plinth is the simpler option there.

## Block counts

Counted with `kit.count` / `kit.grouped` (terrain excluded: natural ground,
paths, farmland, wheat, water, trees). "Other" holds the new farm blocks,
animals and flowers. A door counts once. `out/farm_materials.md` also has the raw
counts of farm blocks.

| Module | Size | Polished diorite | Deepslate bricks | Stone bricks (all kinds) | Cobblestone | Stone trim | Slate roof | Openings | Dressing | Other | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Crop farm | 16 x 16 | 16 | 0 | 154 | 81 | 57 | 42 | 3 | 22 | 70 | 445 |
| Cow pasture | 16 x 16 | 0 | 15 | 108 | 62 | 24 | 36 | 0 | 46 | 20 | 311 |
| Sheep pasture | 16 x 16 | 0 | 15 | 108 | 62 | 24 | 36 | 0 | 57 | 26 | 328 |
| Pig pen | 16 x 16 | 15 | 0 | 120 | 68 | 50 | 36 | 0 | 19 | 57 | 365 |
| Chicken coop | 16 x 16 | 18 | 0 | 150 | 75 | 31 | 49 | 2 | 42 | 103 | 470 |
| Bees + flowers | 16 x 16 | 0 | 18 | 122 | 74 | 34 | 20 | 3 | 40 | 186 | 497 |
| Tithe barn + stable yard | 32 x 16 (two plots) | 18 | 0 | 712 | 146 | 68 | 243 | 5 | 40 | 24 | 1,256 |
| Grange (manor farmstead) | 32 x 32 (four plots) | 16 | 18 | 1,451 | 226 | 133 | 352 | 18 | 92 | 291 | 2,597 |
| Livestock yard | 32 x 32 (four plots) | 18 | 0 | 383 | 156 | 64 | 121 | 6 | 162 | 169 | 1,079 |

Crop yield per harvest: the crop farm holds 90 farmland blocks; the grange
fields hold 120. Herds as drawn: cow pasture 11, sheep pasture 13, pig pen 11,
chicken coop 13, livestock yard 8 cows + 8 pigs + 9 sheep + 10 chickens.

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
- The hen house floor is one row of spruce planks on 2 rows of stilts, not
  a 2-row slab (it is a light timber floor). Make it 2 rows if it should
  follow the storey standard exactly; the ramp then needs 2 more steps.
- The corner shelter's roof caps the back-right corner pier instead of the
  accent slab. Say if the accent cap should show above the roof.
- Shelter, airlock, fold, coop and hut sizes are estimates (constants at the
  top of farm_kit.py: AIRLOCK, SHELTER, FOLD_W/FOLD_Z, COOP, COOP_LEGS, HUT,
  YARD_*).
- The windmill is decorative. Its sails sit on the front face of the tower.
- Renders use a slightly steeper camera (pitch 42) so you can see over the low walls.
