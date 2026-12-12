# Farm plots and animal pens (optional plots)

Scene: `farm_modules.py` (builders in `farm_kit.py`). Render with
`python -m blockrender scenes/modular-castle/farm_modules.py`.
Everything is a proposal. All sizes are ESTIMATE except the 16 x 16 plot and
the 16 x 32 / 32 x 32 multi-plot footprints, which Derek asked for (USER).

## Shared rules (all farm modules)

- **Materials:** the castle list. Stone-brick body (70/18/12 plain/cracked/mossy),
  cobblestone base course, stone-brick stairs/slabs/walls and chiseled keystones,
  deepslate-tile (slate) roofs, dark oak doors. Farm dressing is extra: oak
  fences and fence gates, hay, barrels, composters, cauldrons, beehives,
  campfires, lanterns.
- **Farm style accents:** accent A goes only on the caps of the 2 x 2 corner piers
  and the two gate piers, the same way the wall bay keeps it to the coping.
  Light colourway = diorite caps, dark = deepslate-brick caps.
- **Enclosure in the edge rows** (local 0 and 15). A neighbour's edge row
  stands beside it, so every seam is 2 thick. There are two kinds:
  - *wall*: a cobble row, a stone row and a slab cap, 2.5 high (the barmkin height);
  - *fence* (pens): a cobble sill with oak fence on top and stone piers every 3
    blocks. That is 2.5 high, so nothing jumps it, and you can still see the animals.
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
- **Floors:** 2-thick ground slab (top block at datum-1, dirt below).
- **Vertical standard** (kit.py, catalog.md): a storey is 6 rows (2-row slab +
  4 clear rows). Outbuildings (tool shed, hen house, granary body) have one
  ground storey of 4 clear rows, open to the roof. Barns, the stable range and
  the windmill are whole storeys of 6 rows; an upper floor (hay loft, mill
  floor) is a 2-row slab at datum+4..5 and walks at datum+6. Windows are 2 rows
  at floor+1 and floor+2. Cart doors are 4 tall (the clear rows).
- **Kit registry:** `kit.modules()` lists these builders next to the castle
  modules (keys crop, pen, apiary, garden, barn, grange; `farm_kit.MODULES`).
  Catalogue entry: "Farm and pen modules" in `catalog.md`.
- **Multi-plot modules** have no seam walls inside. Where their plots meet on
  an outer side, a 2-wide seam pier marks the line. Each 16-block segment of an
  outer side keeps its own seam slot (local 7-8 and 23-24).

## 16 x 16 modules

| Module | Colourway (shown) | What is in it | Minecraft mechanics |
|---|---|---|---|
| **Crop farm** | light | Two 6 x 9 beds, each with a water channel down the middle: wheat and carrots on the left, potatoes and beetroot on the right. Central path, tool shed 5 x 4 with slate roof, 3 composters, hay and barrels | Farmland hydration: every block is within 4 of water (checked by the builder). Lanterns on posts in the channels keep the light at 9+ for night growth. Composters turn surplus crops into bone meal. The wall stops mobs trampling the crops. |
| **Animal pen** | dark | Central aisle (x 7-8) with paddocks off it: cows, pigs, sheep and chickens. Outer gate, then a 2 x 2 vestibule, then an inner gate (airlock). Fence-gate doors into each paddock, cauldron troughs, a pig mud wallow. Lean-to slate shelter on log posts along the back edge row, with hay, nest barrels and trapdoor perches | Airlock: an animal that slips out of a paddock only reaches the aisle. Breeding foods: wheat (cows, sheep), carrots (pigs), seeds (chickens). Sheep regrow wool on the grass. Hay bales are feed and decoration. |
| **Orchard + apiary** | dark | Three small oak "apple" trees (front-left corner left open), four beehives each over a campfire with a slab hood, flower beds along a gravel cross path, honey bench (barrels, cauldron), composters | A campfire under a hive calms the bees, so you can take honey bottles and honeycomb (shears) safely. Bees pollinate the flowers and nearby crops. Oak leaves drop apples. |
| **Kitchen garden + hen house** | light | Pumpkin and melon rows (fruit spot, stem, water, stem, fruit spot), a raised bed with a slab kerb and water in the centre, a fenced chicken run, a 5 x 5 stone hen house with slate roof and pop hole | A stem needs hydrated farmland and a free dirt or grass block beside it for the fruit. Raised bed: farmland one block up with a water source in the middle. Chickens lay eggs. |

## Multi-plot specials (proposals)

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

## On the castle hill (site view)

| Module | Cell(s) | Datum | Ground in the plot | Foundation |
|---|---|---|---|---|
| Crop farm | (0, 1) | 11 | 3..12 (rise 1, drop 8) | plinth |
| Animal pen | (0, 2) | 12 | 4..13 (rise 1, drop 8) | plinth |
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
| Animal pen | 16 x 16 | 0 | 16 | 126 | 64 | 32 | 42 | 0 | 68 | 43 | 391 |
| Orchard + apiary | 16 x 16 | 0 | 18 | 92 | 68 | 60 | 0 | 0 | 10 | 100 | 348 |
| Kitchen garden + hen house | 16 x 16 | 15 | 0 | 160 | 81 | 70 | 49 | 3 | 25 | 40 | 443 |
| Tithe barn + stable yard | 32 x 16 (two plots) | 18 | 0 | 712 | 146 | 68 | 243 | 5 | 40 | 24 | 1,256 |
| Grange (manor farmstead) | 32 x 32 (four plots) | 16 | 18 | 1,451 | 226 | 133 | 352 | 18 | 92 | 291 | 2,597 |

Crop yield per harvest: the crop farm holds 90 farmland blocks; the grange
fields hold 120.

## Open points / estimates to check
- The enclosure height (2.5) and the fence-pier spacing (3) are estimates.
- Outbuildings are 4 clear rows open to the roof (no ceiling slab). Raise them
  to a full 6-row storey if they should carry a loft like the barns.
- Farm buildings use 45-degree slate roofs, lower than the steep crow-stepped
  roofs on the tower houses, so they read as service buildings. Steepen them
  if they should match.
- Animals are drawn as low-poly block figures for legibility. They are not to scale.
- The kitchen garden's raised bed is small (one row of carrots and beetroot).
  Swap it for a herb bed or a bigger bed if wanted.
- The windmill is decorative. Its sails sit on the front face of the tower.
- Renders use a slightly steeper camera (pitch 42) so you can see over the low walls.
