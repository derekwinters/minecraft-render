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

### Workshop over vault (`workshop_vault_kit.build`, 3 workshops x 2 layouts)

A workshop with its own golem vault, which replaces storage-quarter store house 7 (portal room),
2 (stonemason) or 1 (blacksmith). Details and sources: `WORKSHOP_VAULTS.md`.

| Item | U: underground | S: same level |
|---|---|---|
| Footprint | 1 plot. The vault fills all 16 x 16 inside a 1-thick perimeter wall (rows 0 / 15); the workshop is x 1..14, z 2..15 above it | 2 plots, 32 x 16: building x 1..30, z 2..15 |
| Vault model | the castle's golem cellar, "one room, 3 high with spacers" (`golem_house.u1_cellar`, `GOLEM_VARIANTS.md`); the workshop is its drop room | one room behind the room wall (outer ring, optional inner ring); not the cellar model (see `WORKSHOP_VAULTS.md`) |
| Levels | cellar walk g-6, floor slab g-8..g-7, stepped to g-9..g-8 under the chest runs and the sunken strip (walk g-7); perimeter wall g-9..g-2; ceiling slab g-2..g-1; workshop walks at g | one level at g; room ceiling slab g+4..g+5 |
| Access | front door z 2, x 7..8 at g; vault only by the stair in the back-left corner (treads x 2..6 along z 14, landing x 7 at g) into a stair vestibule, then the iron door (x 1, z 13); no exterior vault door, no perimeter openings | front door z 2, x 7..8; the room through the iron door in the room wall x 19 (z 5) |
| Golem room | one room, one bay per wall, corner L-pillars, full-block spacers, 4 copper chests (H1 x 2 z 13 in the vestibule wall, H2 x 6 z 3, H3 x 12 z 6, H4 x 10 z 12) + 4 golems | ONE room, 10 x 12 (x 20..29, z 3..14); room wall x 19 holds the door and 2 copper input chests (z 11, z 6) |
| Chests | 33 double chests round the walls, 3 high (g-7..g-5), 9 / 9 / 9 / 6 per bay; optional inner spine 8 (2 high): 33 or 41 | outer ring 17 double chests + 2 barrel stacks; optional inner ring 4: 17 or 21; 2 golems drawn |
| Hopper chain | bank of 4 at x 3, z 9..12 (fronts +x), fuel row x 2; output line in g-1 runs +z, 1 hand-over hopper (x 3, z 13) into bay 1's column > H1; 4 deposit barrels on 5-hopper columns into H1..H4; portal room: a portal drop-off (x 4, z 12) into the line | furnaces at g+1 (x 18) > output hoppers at g > through the room wall into the copper chests at g |
| Site | cut pad or crest (ground over the whole ceiling) | level terrace (cut pad / plinth) |
| Exterior | portal: tall gable window, blackstone, crying obsidian; stonemason: stone-yard lean-to; blacksmith: smoke hood + chimney | same |

## Not in this round

- Interiors are designed in the interiors thread. The slab rows above are
  built solid in stone bricks inside the shells so that the shells and the
  block counts match the standard. Stairs, hatches and fireplaces still have
  to be cut into them.
- The hall and nave roofs are open inside and have no garret slab.
