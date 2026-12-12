# Modular castle: catalog

This is the spec the other threads (interiors and so on) build against. Every
number here comes from the constants in `kit.py`, `vision.py` and
`castle_site.py`. If a number changes there, change it here as well.
Sources: **USER** means the user stated it. **AGREED** means the threads agreed
it. Everything else is a proposal (ESTIMATE).

## Grid and coordinates

- Modules sit on **16 x 16 cells** (USER, `castle_site.MOD`). Cell (i, j)
  covers x = 8 + 16i .. 8 + 16i + 15 and z = 8 + 16j .. 8 + 16j + 15. The
  8-block margin is an estimate (`GX0`, `GZ0`).
- x runs left to right across the castle front, y runs up, and z runs INTO
  the castle. z = 0 is the front plane, and negative z is in front of it.
- A block at (x, y, z) fills the cube [x, x+1] x [y, y+1] x [z, z+1]. All
  ranges here are **inclusive**.
- In the module tables below, x and z are **local to the cell**: 0..15 from
  the cell's front-left corner. y is given **relative to g**, the module's
  walking level (the top of the ground floor). The ground floor's own floor
  blocks are at g - 1.

## Storey standard

| Constant | Value | Source |
|---|---|---|
| `SLAB` | 2 rows: every floor is 2 blocks thick | USER |
| `CLEAR` | 4 clear rows per storey | AGREED |
| `STOREY` | 6 rows floor-to-floor (SLAB + CLEAR) | AGREED |
| `WIN_UP`, `WIN_H` | windows 2 rows tall, at floor + 1 and floor + 2 | AGREED |
| `LINTEL_UP` | lintel at floor + 3 (the last clear row) | AGREED |
| `FLOOR_MAT` | slab material in the shells: stone bricks | ESTIMATE, interiors may refine |

- Storey k (k = 0 is the ground floor) has its walking level at **g + 6k**.
  Its slab blocks are at **g + 6k - 2** and **g + 6k - 1**.
- Walking levels are g, g+6, g+12, g+18, g+24. Slab rows are g+4..5,
  g+10..11, g+16..17, g+22..23.
- On a tower house the top two wall rows are the slab of the garret floor
  under the roof. The crown accent sits on those two rows.

## Material list

| Role | Blocks |
|---|---|
| Body | stone bricks, mixed about 70 / 18 / 12 with cracked and mossy stone bricks |
| Base | cobblestone (base courses, plinths, the well) |
| Trim | stone-brick stairs, slabs and walls; chiseled stone bricks (keystone, door lintels) |
| Accent A | polished diorite (+ stairs, slab) |
| Accent B | deepslate bricks (+ stairs, slab) |
| Roof | deepslate tiles (+ stairs) on every roof |
| Openings | glass panes, iron bars (portcullis), dark oak doors |

Yard dressing and terrain are extra: hay, barrels, oak fences, lanterns,
torches, red banners and the dark-oak well roof.

## Colourways and the swap rule

- **light**: primary accent = polished diorite, secondary accent = deepslate bricks.
- **dark**: primary accent = deepslate bricks, secondary accent = polished diorite.
- A colourway swaps only the two accents. Body, base, trim and roofs never
  change.
- Two buildings of the **same style** always get **different colourways**.
  Different styles put their accents in **different places**.
- The whole castle uses one heraldic colour: red banners.

## Accent placement per style

| Style | Primary (A) | Secondary (B) |
|---|---|---|
| Tower house | quoins from g+1 to the row under the corbel course, in 3-row stones (half a storey) that alternate long and short; crown = the top 2 wall rows (the garret slab); turret heads (top 2 turret rows) | corbel course one block out, at the top storey's lintel row; turret corbels |
| Gatehouse | voussoir ring round both gate faces; machicolation corbels on the body and on both flanking towers | arch springers (2 per face) |
| Great hall | sill band g+1; eaves band (top wall row g+11); jambs and heads of the tall windows and of the gable windows | none (the buttresses stay stone) |
| Wall bay | coping slabs on merlons and crenels; cap course and pyramid cap on the end piers | none |
| Chapel / bell tower | 2-row base course g..g+1 on the tower and the nave; bell stage: jambs, lintel course, top course | bell-stage sill course (at the bell-stage floor) |

## Assembled castle (vision.py)

| Module | Cell (i, j) | Cell origin (x, z) | g | Colourway | Foundation |
|---|---|---|---|---|---|
| Tall tower house | (2, 2) | (40, 40) | 15 | light | hill cut flat: pad + retaining wall |
| Short tower house | (1, 2) | (24, 40) | 14 | dark | hill cut flat: pad + retaining wall |
| Gatehouse + yard | (1, 1) | (24, 24) | 12 | light | plinth extended down the slope |
| Great hall + yard | (2, 1) | (40, 24) | 12 | dark | plinth extended down the slope |
| Wall bay + yard | (3, 1) | (56, 24) | 11 | dark | plinth extended down the slope |
| Chapel | (3, 2) | (56, 40) | 13 | light | plinth extended down the slope |

Foundation options (`castle_site.py`):
- **cut**: the hill is cut flat to g. A retaining wall faces any higher bank,
  and the pad's edge gets a retaining wall with a coping where the pad stands
  above the slope.
- **plinth**: each column is filled with cobblestone down to the natural
  ground, with stepped buttresses where the drop is 3 or more. Ground higher
  than g inside the footprint is cut away.

## Modules

All x and z values are local to the cell (0..15). All y values are relative
to g.

### Tall tower house (`kit.TALL`, `kit.tower_house`)

| Item | Value |
|---|---|
| Footprint | 8 (x) x 10 (z), at x 4..11, z 3..12 (`TOWER_OFF` = (4, 3)) |
| Walls | 24 rows, y 0..23 (4 storeys x 6) |
| Storeys / walking levels | 0, 6, 12, 18; garret 24 |
| Slabs | 4..5, 10..11, 16..17, 22..23 (the garret slab = the crown) |
| Door | front wall z = 3, x 7..8 (2 wide), y 0..1, chiseled lintel at y 2, torches at x 6 and 9 |
| Ground floor | slits in both side walls (x = 4, x = 11) at z 6 and 9, y 1..2 |
| Windows, storeys 1-3 | front and back (z = 3, z = 12) at x 6 and 9; side walls (x = 4, x = 11) at z 6 and 9; rows 7..8, 13..14, 19..20; lintels 9, 15, 21 |
| Garret windows | both gables (z = 3, z = 12), x 7..8, y 25..26 |
| Quoins (A) | y 1..20 at all 4 corners. Long stones (2 wide on the front and back faces) at y 1..2, 6..8, 12..14, 18..20; short stones (2 wide on the side faces) at y 3..5, 9..11, 15..17 |
| Corbel course (B) | y 21, one block out all round |
| Crown (A) | y 22..23 |
| Turrets | 3 x 3 corbelled corner turrets: front-left x 3..5 z 2..4, front-right x 10..12 z 2..4, back-left x 3..5 z 11..13. Corbels at y 19, walls y 20..25 (heads in A at y 24..25), window at y 22, slate spire from y 26 |
| Chimney | breast inside the +x wall (x = 11) at z 7..8. The stack at x 10, z 7..8 rises through the roof from y 24 to 33, with a stone-brick slab cap at 34 |
| Roof | steep crow-stepped slate gable, ridge along z (gables front and back), from y 24, ridge row y 31 |
| Banners | front, x 7..8, hung at y 20 |

### Short tower house (`kit.SHORT`, `kit.tower_house`)

| Item | Value |
|---|---|
| Footprint | 8 (x) x 8 (z), at x 4..11, z 3..10 |
| Walls | 18 rows, y 0..17 (3 storeys x 6) |
| Storeys / walking levels | 0, 6, 12; garret 18 |
| Slabs | 4..5, 10..11, 16..17 (the garret slab = the crown) |
| Door | front wall z = 3, x 7..8, y 0..1, chiseled lintel at y 2 |
| Ground floor | slits in both side walls at z 5 and 8, y 1..2 |
| Windows, storeys 1-2 | front and back (z = 3, z = 10) at x 6 and 9; side walls (x = 4, x = 11) at z 5 and 8; rows 7..8, 13..14; lintels 9, 15 |
| Garret window | -x gable (x = 4) only, z 6..7, y 19..20. The +x gable carries the chimney |
| Quoins (A) | y 1..14. Long stones at 1..2, 6..8, 12..14; short stones at 3..5, 9..11 |
| Corbel course (B) | y 15 |
| Crown (A) | y 16..17 |
| Turrets | front-right x 10..12 z 2..4, back-left x 3..5 z 9..11. Corbels at y 13, walls y 14..19, slate spire from y 20 |
| Chimney | breast inside the +x wall (x = 11) at z 6..7. The stack at x 10, z 6..7 rises just inside the +x gable from y 18 to 27, with a slab cap at 28 |
| Roof | steep crow-stepped slate gable, ridge along x (gables on the side walls), from y 18, ridge row y 25 |

### Gatehouse (`kit.gatehouse`)

| Item | Value |
|---|---|
| Body | 13 (x) x 7 (z), at x 1..13, z 1..7 (set back 1 from the cell front) |
| Body walls | 12 rows, y 0..11 (2 storeys) |
| Storeys / walking levels | 0 (gate passage and guard rooms), 6 (upper floor); roof deck at 12 |
| Slabs | 4..5 (the ceiling of the gate passage), 10..11 (the roof deck) |
| Flanking towers | 3 wide, x 1..3 and x 11..13, z 0..1 (1 in front of the gate face). Walls y 0..17, deck at 18: one storey above the body |
| Gate passage | x 6..8 (3 wide), y 0..3 (4 tall = the ground storey's clear rows), through z 1..7 |
| Arch (A) | jambs x 5 and 9 at y 1..4; head y 4 across x 6..8; tip at x 7, y 5; keystone (chiseled) at x 7, y 4; on both faces (z 1 and z 7) |
| Springers (B) | x 6 and 8 at y 3, on both faces |
| Portcullis | iron bars, raised: row y 3 at z 2, plus x 7 y 3 on each face |
| Windows, storey 1 | front and back (z = 1, z = 7) at x 5 and 9, rows 7..8, lintel 9 |
| Tower slits | each tower: front face (x 2 or x 12, z 0) and outer side face (x 1 or x 13, z 1), rows 1..2, 7..8, 13..14 |
| Machicolations (A) | corbel ring one block out: body at y 11, towers at y 17. Stone parapet one row above, merlons one row above that |
| Roof | hipped slate roof inside the body parapet, over x 1..13, z 2..7, from y 12 |
| Banners | over the gate, front and back, x 7, y 9 |

### Great hall (`kit.great_hall`)

| Item | Value |
|---|---|
| Footprint | 13 (x) x 8 (z), at x 1..13, z 1..8 |
| Walls | 12 rows, y 0..11: one double-height storey (AGREED) |
| Storeys / walking levels | 0 only. The hall is open to the roof. A gallery or loft would follow the standard: walking level 6, slab 4..5 |
| Bands (A) | sill band y 1, eaves band y 11 (the top wall row) |
| Tall windows | front and back (z = 1, z = 8) at x 3, 7, 11; glass y 2..8 (7 tall); surround (A) jambs x +-1 at y 2..8, head y 9 |
| Door | east gable x = 13, z 4..5 (2 wide), y 0..1, chiseled lintel at y 2, torches at z 3 and 6 |
| Gable windows | both gables (x = 1, x = 13), z 4..5, y 13..15, surround (A): jambs z 3 and 6, head y 16 |
| Buttresses | stone, at x 1, 5, 9, 13 on z 0 (front) and z 9 (back): y 0..7 with a stair cap at y 8 |
| Roof | steep slate gable, ridge along x, 1 eaves and 1 verge overhang, from y 12, ridge row y 19 |
| Chimneys | 2 stacks on the back slope at (x 4, z 7) and (x 10, z 7), up to 1 above the ridge, slab caps |

### Wall bay with capped ends (`kit.wall_bay`)

| Item | Value |
|---|---|
| Footprint | 16 (x) x 3 (z), at x 0..15, z 0..2 (16 long: USER module) |
| Body | solid, y 0..5; cobble at the foot of both faces |
| Wall walk | walking level 6 (one storey, = `STOREY`) |
| Parapet | field side z = 0: y 6 everywhere, merlons at y 7 on even x |
| Coping (A) | slabs: on merlons at y 8 (even x), on crenels at y 7 (odd x) |
| Yard rail | stone-brick wall at z = 2, y 6 |
| Cap piers | x 0..2 and x 13..15, z -1..3 (3 x 5, 1 proud of the field face). Walls y 0..8, cap course (A) y 9, pyramid cap (A stairs and slab) from y 10. Slits at x 1 (or 14), z -1, y 2..3 and y 6..7 |
| Stair to the walk | yard side z = 3, x 4..9, climbing +x from y 0 to 5. The rail is open at x 4..10 |

### Chapel with octagonal bell tower (`kit.chapel`)

| Item | Value |
|---|---|
| Nave | 7 (x) x 12 (z), at x 1..7, z 3..14 |
| Nave walls | 6 rows, y 0..5 (one storey) |
| Nave door | front gable z = 3, x 4 (1 wide), y 0..1, chiseled lintel at y 2 |
| Nave windows | west wall x = 1 at z 6, 9, 12; east wall x = 7 at z 9, 12; glass y 2..4 |
| Rose windows | both gables (z 3, z 14): x 3..5 at y 7, x 4 at y 8 |
| Nave roof | steep slate gable, ridge along z, 1 eaves and 1 verge overhang, from y 6 |
| Bell tower | octagon 7 x 7 with chamfer 2, at x 8..14, z 1..7 (front right) |
| Tower walls | 18 rows, y 0..17 (3 storeys, AGREED) |
| Storeys / walking levels | 0, 6, 12 (the bell stage) |
| Slabs | 4..5, 10..11, and 16..17 (the deck under the spire) |
| Base course (A) | y 0..1 on the tower and the nave |
| Tower windows | front (x 11, z 1) and east (x 14, z 4): storey 1 at y 7..8. The ground storey's windows sit at y 2..3, one row above the standard, so that the 2-row base course stays whole |
| Bell stage | sill course (B) y 12; openings 1 wide, y 13..14, at the centre of the 4 straight faces (x 11 on z 1 and z 7; z 4 on x 8 and x 14); jambs (A) y 13..14; lintel course (A) y 15; top course (A) y 17 |
| Spire | slate eaves ring y 18, then 3 stages of 3 rows (5, 3 and 1 wide) y 19..27, chiseled finial at y 28, fence finial at y 29..30 |

## Farm and pen modules (`farm_kit.py`, listed in `kit.modules()`)

Optional plots: four 16 x 16 modules and two multi-plot modules. Builders
take the same arguments as the castle builders, `(w, cx0, cz0, g, p)`, and
return the kit info keys (`at`, `accents`) plus a name, labels and mechanics.
Scene: `farm_modules.py`; notes and block counts: `farm_modules.md`. The
16 x 16 plot and the 32 x 16 / 32 x 32 footprints are USER. Everything else
is an ESTIMATE. As above, x and z are local to the module (0..15, or 0..31
on a multi-plot side) and y is relative to g.

### Shared rules for all farm modules

| Item | Value |
|---|---|
| Materials | the castle list: stone-brick body (weathered mix), cobblestone base, stone-brick stairs, slabs and walls, chiseled keystones, slate roofs, dark oak doors. Farm dressing is extra: oak fences and fence gates, hay, barrels, composters, cauldrons, beehives, campfires, lanterns, spruce planks (granary floor) |
| Style: accent A | ONLY on the caps of the 2 x 2 corner piers (A slab) and the two gate piers (A block), like the wall bay keeps it to the coping |
| Style: accent B | none, except the grange windmill's top band |
| Colourways | as the castle. Neighbouring plots get different colourways |
| Ground | 2-thick ground slab: grass (or farmland, path, water) at y -1, dirt at y -2 |
| Enclosure | in the module's own edge rows (local 0 and 15 / 31), so two neighbours make a 2-thick seam. *Wall*: cobble y 0, stone y 1, stone-brick slab cap y 2 (`kit.barmkin(h=3)` with a cobble base row). *Fence* (animal pen): cobble sill y 0, oak fence y 1 (2.5 high, nothing jumps it), stone piers every 3 blocks (y 1..2, slab cap y 3) |
| Corner piers | 2 x 2 at every corner: cobble y 0, stone y 1..3, accent-A slab cap y 4. No raw wall ends |
| Main gate | on the outward (front, z = 0) face at x 7..8 (x 15..16 on a 32-wide front). Piers at x 6 and 9 (14 and 17): cobble y 0, stone y 1..3, accent A y 4, lantern y 5. Leaves: oak fence gates at y 0; stair springers y 3, chiseled keystone pair y 4, slab y 5; path below |
| Seam slots | every other side, at local 7..8 of each 16 segment (and 23..24 on a 32 side): a cobblestone knock-out panel, y 0..1, between piers (local 6 and 9) that carry a chiseled marker at y 1 and a slab cap at y 3. To join a neighbour, knock out both panels; add a step if the datums differ |
| Nothing crosses a seam | a building whose back wall stands in the edge row has no roof overhang on that side; every block stays inside the module (checked by script) |
| Vertical standard | outbuildings (tool shed, hen house, granary body): one ground storey of 4 clear rows, y 0..3, open to the roof, which starts at y 4. Barns, stable range, windmill: whole storeys of 6 rows; an upper floor is a 2-row slab at y 4..5 and walks at y 6. Windows 2 rows at floor + 1, + 2. Cart doors 4 tall (y 0..3), so they fit under a loft slab |
| Foundations | as the castle (`castle_site.py`): **plinth** (cobblestone down to the natural ground, buttresses at 3+) or **cut** pad. The whole module, multi-plot ones included, sits on one datum g. In the site view: crop farm cell (0, 1) g 11, animal pen (0, 2) g 12, tithe barn cells (2..3, 0) g 7, all plinths |

### Crop farm, 16 x 16 (`crop`, `farm_kit.crop_farm`)

| Item | Value |
|---|---|
| Enclosure | wall; gate on the front at x 7..8; seam slots on the -x, +x and back sides |
| Beds | two 6 x 9 beds, x 1..6 and x 9..14, z 2..10, farmland at y -1. Water channels at x 3 and x 12 (every block within 4). Left: wheat z 2..6, carrots z 7..10. Right: potatoes z 2..6, beetroot z 7..10 |
| Paths | central x 7..8, z 1..14; cross path x 1..6, z 11 |
| Tool shed | x 9..13, z 11..14, walls y 0..3 (cobble base y 0), door on the -x face at (9, 12) with a chiseled lintel at y 2, window (11, 11) at y 1..2, slate gable along z from y 4, ridge y 7 |
| Dressing | 3 composters x 2..4 at z 12; hay and barrels at z 13; lantern posts at (6, 1), (9, 1), (6, 11) and on posts in both channels at z 6 |
| Minecraft mechanics | farmland hydrates within 4 of water; lanterns keep the light at 9+ for growth at night; composters turn surplus crops into bone meal; the wall and closed gates keep mobs from trampling the crops |

### Animal pen, 16 x 16 (`pen`, `farm_kit.animal_pen`)

| Item | Value |
|---|---|
| Enclosure | fence (cobble sill + oak fence, stone piers every 3); gate on the front at x 7..8; the back edge row is the shelter wall |
| Aisle (airlock) | x 7..8, z 1..14 (path). Outer gate in the front wall, a 2 x 2 vestibule, inner fence gates at (7..8, 3). Aisle fences at x 6 and x 9 with paddock gates at z 5 and z 9 |
| Paddocks | front left cows, back left sheep, front right pigs (mud wallow x 11..14, z 2..5), back right chickens. Dividers at z 7. Cauldron troughs at (4..5, 6), (10..11, 6), (4..5, 8) |
| Shelter | back wall z = 15, x 2..13: cobble y 0, stone y 1..4, slab y 5. Closed ends x 1 and x 14, z 13..14. Lean-to slate roof (stairs) z 12..14 at y 3..5 on oak-log posts at x 4, 7, 8, 11 (z 12, y 0..2). Hay, a barrel, nest barrels with trapdoor perches (x 12..13, z 14), hanging lantern |
| Minecraft mechanics | airlock: an animal that slips out of a paddock only reaches the aisle; a fence on a 1-block sill is 2.5 high, so nothing jumps it; breeding foods: wheat (cows, sheep), carrots (pigs), seeds (chickens); sheep regrow wool on grass |

### Orchard + apiary, 16 x 16 (`apiary`, `farm_kit.apiary`)

| Item | Value |
|---|---|
| Enclosure | wall; gate on the front at x 7..8; seam slots on the other three sides |
| Paths | gravel cross: x 7..8 along z, z 7..8 along x |
| Trees | small oak "apple" trees (trunk 3, radius 1) at (12, 3), (3, 12), (12, 12); the front-left quarter stays open |
| Hives | beehives at y 1 over campfires (y 0) with a stone-brick slab hood (y 2), at (5, 6), (10, 6), (5, 9), (10, 9), facing the paths |
| Flowers | poppy, dandelion and cornflower beds along z 6 and z 9 and along x 6 and x 9 |
| Dressing | honey bench: barrels (10..11, 11), cauldron (12, 10); composters (2..3, 10); lantern posts at (6, 1), (9, 1) |
| Minecraft mechanics | a campfire under a hive calms the bees, so honey bottles and honeycomb (shears) can be taken safely; bees pollinate flowers and nearby crops; oak leaves drop apples |

### Kitchen garden + hen house, 16 x 16 (`garden`, `farm_kit.kitchen_garden`)

| Item | Value |
|---|---|
| Enclosure | wall; gate on the front at x 7..8; seam slots on the other three sides |
| Pumpkin and melon rows | z 2..10: water x 3, farmland with stems x 2 and x 4, free fruit spots (dirt) x 1 and x 5. Pumpkins at the front, melons at the back |
| Raised bed | x 1..6, z 12..14: stone-brick top-slab kerb at y 0, farmland at y 0 inside, water at x 3, carrots and beetroot at y 1 |
| Chicken run | fence x 9 (z 2..9, gate at z 5) and z 2 (x 10..14) |
| Hen house | x 10..14, z 10..14, walls y 0..3, door on the front at (12, 10), pop hole (11, 10), window (10, 12) at y 1..2, slate gable along x from y 4, ridge y 7 |
| Minecraft mechanics | a stem needs hydrated farmland and a free dirt or grass block beside it for the fruit; raised bed: farmland one up with a water source in the middle; chickens lay eggs |

### Multi-plot modules: seam rules

- A multi-plot module is one build on one datum. There are **no seam walls
  inside it**. Buildings, paths and the main gate may stand on the internal
  seam lines.
- Its **outer** sides keep the 16 x 16 rules: the enclosure stands in the
  outer edge rows, each 16-block segment of a side keeps its own seam slot
  (local 7..8 and 23..24), and the 2 x 2 corner piers stand at the outer
  corners only.
- Where two of its plots meet on an outer side, a **2-wide seam pier** (local
  15..16: cobble y 0, stone y 1..2, slab cap y 3) marks the line. On the side
  with the main gate the gate itself takes the middle (x 15..16).
- Nothing overhangs the outer edge. Back walls in the edge row have no eaves
  on that side.

### Tithe barn + stable yard, 32 x 16 (`barn`, `farm_kit.tithe_barn`)

| Item | Value |
|---|---|
| Footprint | 32 (x) x 16 (z): two plots side by side, one datum |
| Enclosure | wall; main gate at x 15..16 on the front (on the internal seam line); seam slots at z 7..8 on the -x and +x sides; the back edge row is the barn and stable back walls (x 2..19, 21..29), so it has no slots; seam pier at x 15..16 is replaced by the gate on the front |
| Tithe barn | x 2..19, z 7..15 (back wall in the edge row). One storey: walls y 0..5, cobble base y 0, open to a 45-degree slate gable along x from y 6, ridge y 10, no overhang. Front buttresses every 4 (x 2, 6, 14, 18) at z 6, y 0..3, stair cap y 4. Ventilation slits y 2..3. Cart door x 9..12 at z 7, y 0..3: dark oak doors y 0..1, plank leaves y 2..3, stair springers and a chiseled keystone row at y 4 |
| Stable range | x 21..29, z 7..15. One storey: walls y 0..5, open to a slate gable from y 6, ridge y 10. Three 2-wide horse stalls x 22..23, 24..25, 26..27 with fence-gate fronts at z 7, path floors, hay and a water cauldron in each; fence dividers at x 24 and 26. Tack room x 28 with its own door at z 7 (chiseled lintel y 2) and barrels |
| Stable yard | path x 15..16, z 1..6 from the gate and x 9..28, z 5..6 along the fronts; cauldron trough (10..12, 3); hay and barrels; lantern posts (13, 4), (18, 4); a horse tied up |
| Accents | A: corner-pier caps and gate-pier caps only |
| Foundations | one plinth or cut pad under the whole 32 x 16 at one datum (site view: cells (2..3, 0), g 7, plinth) |
| Minecraft mechanics | horses are tamed and saddled; fence-gate stall fronts keep them in; hay bales breed and heal horses; the barn is bulk storage and a covered cart floor |

### Grange (manor farmstead), 32 x 32 (`grange`, `farm_kit.grange`)

| Item | Value |
|---|---|
| Footprint | 32 x 32: four plots, one datum |
| Enclosure | wall; main gate at x 15..16 on the front; seam slots at z 7..8 and 23..24 on the -x and +x sides and at x 7..8 on the back (x 12..29 of the back edge row is the great barn's back wall); seam piers at local 15..16 on the -x, +x and back sides |
| Fields | front left, two hydrated beds x 2..7 and x 8..13, z 2..13, water at x 4 and x 11: wheat z 2..7, carrots / potatoes z 8..13 |
| Granary | front right, x 20..28, z 3..9: stone-brick-wall staddles y 0 (every 2nd post), a 2-row spruce floor slab y 1..2 (walks at y 3), stone walls y 3..6 open to a slate gable (overhang 1) from y 7, ridge y 11. Door (24, 3) at y 3..4, chiseled lintel y 5; windows x 21 and 27 at y 4..5. Stone-stair flight x 21..23 at z 2 climbing +x to a cobble landing at (24, 2) |
| Paddock | x 21..29, z 12..20, fenced, gate at (21, 16) off the farmyard; cows and sheep, trough, hay |
| Farmyard | gravel x 11..20, z 15..21 with a covered well (`kit.well`) at x 14..16, z 17..19; path x 15..16 from the gate; hay, barrels, composters, lantern posts |
| Tower windmill | back left: octagon 7 x 7 (chamfer 2) at x 2..8, z 22..28. Two storeys: walls y 0..11 (cobble y 0), mill-floor slab y 4..5, cap deck y 10..11; accent **B** band on the top row y 11. Door (5, 22) y 0..1, chiseled lintel y 2; windows on the -x face at z 25, y 1..2 and 7..8. Slate cap: ring y 12, then 3 stages of 2 rows up to y 18, fence finial y 19. Sails on the front face (z 21): hub at x 5, y 9, four oak arms of 5 with wool cloth |
| Great barn | back right, x 12..29, z 23..31 (back wall in the edge row). Two storeys: walls y 0..11, hay-loft slab y 4..5 (walks at y 6), loft windows y 7..8; open to a slate gable from y 12, ridge y 16, no overhang. Front buttresses at x 12, 20, 24, 28 (z 22), y 0..9, stair cap y 10. Cart door x 15..18 at z 23, y 0..3 under the loft slab |
| Accents | A: corner-pier caps and gate-pier caps. B: the windmill's top band only |
| Foundations | one plinth or cut pad under the whole 32 x 32 at one datum |
| Minecraft mechanics | fields hydrated within 4; the windmill and granary are dressing and storage (vanilla has no milling); paddock gate off the farmyard; in the game the well should be a 2 x 2 pool for an infinite water source (drawn 1 x 1 here) |

## Not in this round

- Interiors are designed in the interiors thread. The slab rows above are
  built solid in stone bricks inside the shells so that the shells and the
  block counts match the standard. Stairs, hatches and fireplaces still have
  to be cut into them.
- The hall and nave roofs are open inside and have no garret slab.
