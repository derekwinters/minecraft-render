# Golem vaults: two variants with locked-in golems and hopper-fed copper chests

The storage quarter (`STORAGE_QUARTER.md`) gives every material group its
own 16 x 16 store house with 2 walled golem cells. You asked to keep the
golems in behind iron doors and to feed them with hoppers, and to "try
both": the cells **underground** under a drop room, or on the **same
level** behind a front room. This file covers both. All dimensions are
proposals (ESTIMATE) unless marked USER, CATALOG or SHEET.

- Scene and builder: `golem_house.py` (`house_U(n)`, `house_S(n)`,
  `quarter('U' | 'S')`). It reuses the slot data (`vault_plan.py`), the
  stone options (`vault_palettes.py`, option B drawn), the furnace bank
  (`furnace_bank.py`) and the quarter layout and plot placement
  (`storage_quarter.py`).
- Run: `python -m blockrender scenes/modular-castle/golem_house.py`
- Renders (`out/`):
  - `golem_U_house_cut`: house 1, exploded: the drop room lifted off the
    full-plot cellar (cellar walls cut 2 high), with dashed lines where the
    parts meet.
  - `golem_U_section`: section across house 1 at v 4, through the copper
    chests and hopper columns of cells 1.1 and 1.3, ring to ring.
  - `golem_U_quarter`: the front of the quarter, houses 1 and 5 lifted off
    their cellars.
  - `golem_U_cellar_plan`: plan of house 1's cellar with every slot code,
    the cells, doors, copper chests (H = hopper column), corridor, stair and
    perimeter ring.
  - `golem_U_cellar_plan_quarter`: the whole quarter at cellar level: 8
    isolated full-plot cellars.
  - `golem_S_house_cut`: house 1 seen from the back (cell side), roof off.
  - `golem_S_section`: section through house 1 at the blast-furnace output,
    the deposit and copper chest A.
  - `golem_S_quarter`: the quarter, with house 1's roof off.
  - `golem_cells_compare_plan`, `golem_cells_compare_iso`: the two cell
    models of the U cellar for house 1 side by side (see "Cell models
    compared" at the end). Scene: `golem_cells_compare.py`.
  - `golem_oneroom_plan`, `golem_oneroom_iso`: the third U cellar model,
    one room behind one iron door, with and without the inner ring (see
    "Model one room" at the end). Scene: `golem_oneroom.py`.
- New library block (generic): buttons (`stone_button`,
  `polished_blackstone_button`, shape `button`, `facing` = the wall it is on).

## Rules both variants follow

**Chests (confirmed, Java and Bedrock).** A chest, plain or copper, does not
open with a solid opaque block directly on top. Barrels and full stone
blocks count as solid. Fine on top: another chest, glass, a stair, a slab, a
hopper or air. Item frames on a wall behind are fine. Here every golem
double chest has air above it, and every copper input chest has a hopper
(U) or air (S) above it.

**Copper golems (RESEARCH, from player reports and wiki notes; check in your
version).**

1. A golem takes items from a **copper chest** and carries them to a **plain
   chest** that already holds that item, or to an empty one. It ignores
   barrels, hoppers, trapped chests, ender chests and shulker boxes.
2. It searches about **32 blocks horizontally and 8 blocks vertically**.
3. It checks about 10 chests per trip. So a cell has at most 8-10 target
   double chests (U: 6 per cell; S: 8, or 6 in the two old stair bays).
4. Golems press **copper buttons** at random. So the door buttons here are
   **polished blackstone**, which they leave alone.
5. Golems do not open iron doors. An iron door opens only by button or
   lever, so the golem stays in its cell.

**Design rules.**

- One cell = 1 golem, 1 copper input chest and its target double chests
  (U: 6, S: 8), behind solid walls and an iron door.
- **No plain chests within a golem's reach except its own targets.** The
  drop room or front room has barrels and hoppers only: the deposits, the
  furnace bank's input, fuel and output containers, and the overflow. This
  matters most in U. The drop room is 6 rows above the cellar, inside the
  golem's 8-row vertical search. Any plain chest there would be a target
  the golem can see but not reach, which wastes its trips. Barrels are
  invisible to it.
- **Deposits are barrels, not chests.** A hopper pulls from a barrel above
  it just as it pulls from a chest. So a barrel over a hopper is the safest
  deposit: golems ignore it, and you can open it from any side.
- The player still carries each item to the right house, as in the quarter.
  You drop it in the deposit barrel of the cell whose item frame shows that
  item.

## The unit: one house per material group

The same plot and shell as the storage quarter: a 16 x 16 plot with the
house at 14 x 14 (u 1..14, v 2..15). The 2 yard rows in front make the 4-wide
lane with the opposite house. There is a 2-wide door at u 7..8, the isle
accent lintel over the door and accent stairs in both gables, and a pitched
deepslate-tile roof. In S each house has 2 cells: A = bays 1 + 2 and B = bays
3 + 4, at u 2..6 and u 9..13, with a 2-thick partition at u 7..8 (U has 4
cells, one per bay, in its full-plot cellar: see below). L (sec 1,
3) is the left wall as you walk into the cell, and sec 1/2 are nearer the
door, as on the sheet. All 124 slot codes, titles and frame items are kept.
The quarter layout is unchanged: isles 1-4 on the left of the lane, 5-8 on
the right, front to back.

## Variant U: underground (full-plot golem cellar under a drop room)

**Full-plot rule (USER):** "If we go underground on stuff, I want to have it
consume the full 16x16 except for a wall around the perimeter. Then each
underground section is cleanly isolated." So every U cellar fills its whole
16 x 16 plot: one perimeter wall ring, 1 thick, in the plot's edge rows
(u 0 and 15, v 0 and 15), and everything inside it (14 x 14, u and v 1..14)
is cellar. Two neighbouring cellars meet ring to ring (a 2-thick seam) and
share no space. Coordinates are plot-local, as in `catalog.md` (0..15; u
across the plot seen from the lane, v from the lane inward). The house above
keeps its footprint (u 1..14, v 2..15), so the cellar also runs under the
2 yard rows (the lane) and the seam path.

**Levels (aligned with the sibling "workshops over material vaults"
design: a vault at g-6 under a workshop at g, hopper line in g-1, chute
g-2..g-5, copper chest at g-6):**

| Row | What |
|---|---|
| g+4, g+5 | ceiling slab, then the roof |
| g .. g+3 | **drop room** (the player's room / workshop), 4 clear rows, house walls as before |
| g-1, g-2 | floor slab, 2 thick (= the cellar ceiling); hoppers pass through it. Over the yard and seam rows the lane / gravel is its top row |
| g-6 .. g-3 | **golem cellar**, 4 clear rows, walk at g-6 |
| g-8, g-7 | cellar floor slab, 2 thick |

**Cellar layout (g-6).** A 2-wide **corridor** runs front to back down the
middle (u 7..8, v 1..14), under the house door. A 1-thick **cell wall** on
each side (u 6 and u 9) holds the iron doors, the copper chests and the
hopper columns. Beyond them are **4 cells, one per bay**, 2 x 2, each 5 x 6
inside: front-left = bay 1, back-left = bay 2 (the old cell A), front-right
= bay 3, back-right = bay 4 (the old cell B). A 2-thick partition (v 7..8)
separates the front and back cells.

- **6 double chests per cell, all golem-sorted, all on the floor.** 2 double
  chests along each side wall (the sheet's 4 slots: L/R as you walk in
  through the door, sec 1/2 nearer the door) and 2 on the end wall against
  the ring (**sec 5 and 6, extra chests**: the overflow that the drop-room
  barrel walls used to take, now sorted by the golem). 6 targets per golem,
  well inside the 8-10 limit. Every chest has air above it, a frame band at
  g-4 and its **item frame** on the band (an empty frame on extra and open
  chests until you choose their item).
- **Copper input chest** in the cell wall at v 4 (front cells) or v 11 (back
  cells). It opens to the cell and to the corridor.
- **Hopper column**, 5 hoppers, all pointing down: g-1 under the deposit
  barrel, g-2 in the floor slab, then g-3, g-4, g-5 hidden in the cell wall.
  The bottom one sits on the copper chest (allowed).
- **Iron door** in the cell wall at v 2 (front cells) or v 13 (back cells),
  1 row in from the cell's outer side. A polished-blackstone button sits
  beside it in the corridor and another over it inside the cell.
- **1 copper golem** per cell.
- **Stair:** 1 wide in the corridor at u 7, 5 treads from g-2 (v 13) down to
  g-6 (v 9), climbing toward the back to a landing in the drop room at v 14.
  u 8 stays a full-height walkway beside it. The 1.2 / 1.4 (back) doors open
  beside and under the top of the stair, where there are 3-4 clear rows.
- **Old stair bays 2.4 and 3.4:** the stair no longer lives in a bay (every
  house has its own corridor stair), so their 2 missing slots become 2 more
  golem-sorted chests, `2.4.1`, `2.4.3`, `3.4.2`, `3.4.4`, marked "Open (old
  stair slot)". Their barrels are gone.

**Drop room (g).** 12 x 12 inside, as before. **4 deposit barrels** on the
floor at (u 6, v 4), (u 6, v 11), (u 9, v 4), (u 9, v 11), each directly
over its cell's hopper column, each with an item frame (front face for the
front cells, cell-side face for the back cells). A railed opening over the
stair (u 7, v 9..13). **No plain chests** (barrels and hoppers only): the
drop room is 6 rows above the cellar, inside the golem's 8-row vertical
search. **Overflow barrels:** the 2 barrel walls (36 per house) are dropped,
because the extra chests now take the overflow. A small **manual shelf** is
kept: 8 barrels (u 13, v 9..12, 2 high) for things you do not want sorted.
Houses 2-8 have the left half of the drop room free: the sibling design's
workshops (stonemason, blacksmith, portal room) could sit in these drop
rooms, with their furnace output joining the nearest deposit column.

**Furnace bank (house 1).** In the drop room along the left wall: furnaces
at u 3, v 5..12 on the floor (g), facing +u; fuel row behind at u 2 (side
hoppers, fuel line, fuel barrel); input barrels at g+3 (ores over the blast
furnaces at the front, other items at the back). The output line runs in
the top row of the floor slab (g-1).

- **Blast furnaces** (v 5..8): the output line runs to the front into
  **3 hand-over hoppers** along v 4 (u 3, 4, 5, pointing +u) that push into
  the top hopper of **cell 1.1's column** (u 6, v 4). Everything falls into
  copper chest 1.1. Cell 1.1 (bay 1.1 Metals & Gems) holds **Iron 1.1.2** and
  **Gold 1.1.4**, so golem 1.1 sorts iron and gold ingots straight into their
  chests. **Copper ingots** would belong in Copper 1.2.3 (the next cell), so
  the extra chest **1.1.5 is dedicated to copper ingots from the forge**
  (seed it with 1 copper ingot, frame: copper ingot). Move them to 1.2.3 by
  hand when you want, or treat 1.1.5 as the copper-ingot chest. A second
  route to cell 1.2 would need an item filter, which this design avoids.
  Pre-seed 1.1.2 and 1.1.4 with an ingot as well.
- **Furnaces** (v 9..12): the output line runs to the back into a barrel set
  flush in the floor (u 3, v 13).

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16, plot-local u, v 0..15 | USER / CATALOG |
| Cellar extent | the whole plot: perimeter ring 1 thick in rows u 0, u 15, v 0, v 15 (g-8 .. g-2); inside 14 x 14 (u, v 1..14) | **USER** |
| House above | 14 x 14 (u 1..14, v 2..15), as the quarter | ESTIMATE (quarter) |
| Storeys | drop room g..g+3, cellar g-6..g-3, 2-thick slabs | USER (2-thick floors) + CATALOG (6-row storey, 4 clear) |
| Excavation | the whole plot, 16 x 16, from g-1 down to g-8 | derived (USER rule) |
| Corridor | u 7..8, v 1..14, 2 wide | ESTIMATE |
| Cell walls | u 6 and u 9, 1 thick, full height | ESTIMATE |
| Partition front / back | v 7..8, 2 thick | ESTIMATE |
| Cells | 4 per house, one per bay: 5 x 6 inside (u 1..5 / 10..14 x v 1..6 / 9..14) | ESTIMATE |
| Double chests per cell | 6: sheet sec 1..4 on the side walls + extra sec 5, 6 on the end wall; air above, frame band g-4, cornice g-3 | ESTIMATE (user brief: 4 + room for extras, max 8-10) |
| Copper input chest | in the cell wall, u 6 / u 9, v 4 (front) / v 11 (back), g-6 | ESTIMATE |
| Hopper column | 5 per cell, g-1 .. g-5, inside the slab and the cell wall | derived |
| Deposit barrels | over the columns, (u 6 / 9, v 4 / 11) at g, item frame on each | ESTIMATE |
| Iron doors | in the cell wall, v 2 (front) / v 13 (back); buttons beside (corridor) and over (inside) | ESTIMATE |
| Stair | 1 wide at u 7, treads v 13..9 at g-2..g-6; landing v 14 at g; rail at g | ESTIMATE |
| Manual shelf | 8 barrels, u 13, v 9..12, 2 high, drop room | ESTIMATE |
| Furnace bank (house 1) | furnaces u 3, v 5..12 at g; fuel row u 2; input barrels g+3; output line g-1 | ESTIMATE (brief) |
| Blast output | 3 hand-over hoppers (u 3..5, v 4, g-1) -> cell 1.1 column -> copper chest 1.1 | brief |
| Forge copper ingots | extra chest 1.1.5 | ESTIMATE |
| Furnace output | barrel flush in the floor, (u 3, v 13, g-1) | ESTIMATE |

**Counts, variant U (quarter = 8 houses):**

| | per house | quarter |
|---|---|---|
| Golem cells / golems | 4 / 4 | 32 / 32 |
| Double chests (all golem-sorted) | 24 | 192: 124 sheet slots + 4 open old-stair slots + 64 extra (sec 5, 6) |
| Copper input chests | 4 | 32 |
| Hoppers | 20 (4 columns x 5) | 203: 160 in the columns + 40 furnace bank + 3 hand-over |
| Iron doors / blackstone buttons | 4 / 8 | 32 / 64 |
| Barrels | 4 deposit + 8 shelf | 108: 32 deposit + 64 shelf + 4 forge (2 input, 1 fuel, 1 output) + 8 drop-off at the lane mouth |
| Item frames | 24 on the chests + 4 on the deposits | 192 + 32 |
| Capacity | 24 x 54 = 1,296 stacks golem-sorted + 8 x 27 = 216 manual | **10,368 stacks golem-sorted** + 1,728 manual (shelves) |

All the chest storage is golem-sorted; only the 8-barrel shelves (and the
lane-mouth drop-off) are manual. Compared with the previous U (2 cells per
house): golem-sorted capacity 6,696 -> 10,368 stacks, manual 8,208 -> 1,728;
the drop-room barrel walls are gone.

## Variant S: same level (front room and cells on one storey)

**Front room (v 3..5, 3 deep)** behind the lane door. The **dividing wall**
is at v 6, and the cells are behind it (v 7..14, 8 deep). The cells lose the
quarter's bay pilaster to make room for the front room. A floor line marks
the bay boundary instead. The cell is still 5 wide with 8 double chests.

- **Deposit barrel set in the dividing wall** at u 4 / u 11, at g+1, lid
  facing the front room. There is an item frame above it at g+2 on the
  front-room side.
- **Wall hopper** under it at g, in the wall, pointing +v into the
  **copper input chest** at the head of the cell aisle (v 7, g). Air is
  above the chest.
- **Iron door** next to it at u 5 / u 10. A blackstone button sits beside
  it in the front room and another over it inside the cell.
- **Barrel loft** for manual overflow, as in the fixed quarter: 2 walls at
  u 3 and u 12, v 6..13, 2 high, reached by a ladder in the front-room
  corner (u 13, v 5).

**Furnace bank (house 1)** in the front room, in two halves either side of
the door. The 4 blast furnaces are at u 5..2 and the 4 furnaces at u 10..13,
both at v 4, facing +v toward you. Their fuel rows are at v 3, against the
front wall. **The furnaces stand at g+1 on their output hoppers (g).** A
hopper cannot lift items, and copper chest A stands on the floor, so the
output has to leave at floor level. The stack is output g, furnace g+1,
down hopper g+2 and input line g+3. That fills the 4-row storey, so there
is **no input barrel**: you fill the first hopper of the input line directly
(5 slots that pass along). The fuel barrels are at g+3 at the door end of
each half, where you can open them from the side.

- Blast furnaces: the output hoppers converge on u 4. A floor hopper in
  front of them (u 4, v 5, g) pushes into the wall hopper, and from there
  into **copper chest A**. The deposit barrel A feeds the same wall hopper.
- Furnaces: the output goes into a floor barrel by the door (u 9, v 4).

| Name | Value | Source |
|---|---|---|
| Plot / house | 16 x 16 / 14 x 14 | USER / ESTIMATE (quarter) |
| Storey | g..g+3, ceiling slab g+4..g+5, loft over it | USER + CATALOG |
| Front room | v 3..5, 3 deep, 12 wide | ESTIMATE |
| Dividing wall | v 6, full height | ESTIMATE |
| Deposit | barrel in the wall at g+1 (u 4 / u 11), wall hopper under it at g | ESTIMATE |
| Copper input chest | v 7, u 4 / u 11, at g, in the cell | ESTIMATE |
| Iron doors | u 5 / u 10 in the dividing wall; buttons beside and over | ESTIMATE |
| Cells | 5 x 8, v 7..14, 2 bays of 4, no pilaster, 8 double chests on the floor, air above | ESTIMATE |
| Barrel loft | u 3 / u 12, v 6..13, 2 high = 32 per house; ladder u 13, v 5 | ESTIMATE |
| Furnace bank (house 1) | blast u 5..2, furnaces u 10..13, v 4, at g+1; fuel rows v 3 | ESTIMATE (brief) |
| Blast output | output hoppers (g) -> floor hopper (u 4, v 5) -> wall hopper -> copper chest A | brief |
| Furnace output | floor barrel (u 9, v 4) | ESTIMATE |

## Counts (whole quarter, 8 houses)

| | U underground | S same level |
|---|---|---|
| Golem target double chests | 192 (124 sheet + 4 old-stair + 64 extra; on the floor, air above) | 124 |
| Copper input chests / golems | 32 / 32 (4 cells per house) | 16 / 16 |
| Iron doors / blackstone buttons | 32 / 64 | 16 / 32 |
| Deposit barrels | 32 | 16 |
| Hoppers | 203: 160 in the cell columns (5 x 32) + 43 forge (40 bank + 3 hand-over) | 57: 16 wall hoppers + 41 forge (40 bank + 1 floor hopper) |
| Barrels | 108: 32 deposit + 64 shelf + 4 forge + 8 drop-off | 299: 16 deposit + 256 loft + 16 old stair bays + 3 forge + 8 drop-off |
| Furnace bank | 4 blast furnaces + 4 furnaces, house 1 drop room | 4 blast furnaces + 4 furnaces, house 1 front room |
| Item frames (slots) | 192, one per chest (+ 32 on the deposits) | 97 (+ 16 over the deposits) |
| Capacity | 192 x 54 = 10,368 golem-sorted + 64 x 27 = 1,728 manual | 6,696 golem-sorted + 272 x 27 = 7,344 manual |
| Excavation | 8 cellars, each the full 16 x 16 plot x 8 rows (g-1 .. g-8) | none |
| Footprint | 2 x 4 plots (32 x 64) | 2 x 4 plots (32 x 64) |

## Pros and cons

**U underground**

- Pros
  - Each cellar fills its own plot inside its own ring (USER rule), so no
    two underground sections share space: a plot can be dug, changed or
    left out on its own.
  - 4 small cells with 6 targets each: shorter golem trips, and 192 golem-
    sorted double chests (10,368 stacks). The overflow is sorted too; only
    an 8-barrel shelf per house stays manual.
  - The golems are out of sight. The drop room is a 12 x 12 room for you
    (or a workshop) with only 4 deposit barrels, the stair rail and the shelf.
  - The furnace bank fits the standard builder exactly, with input barrels.
    Its output drops into copper chest 1.1 through cell 1.1's column.
  - The levels match the sibling workshop-over-vault design (g / g-6), so
    the two can share one terrace rule.
  - Hoppers are hidden in the floor and the cell walls.
- Cons
  - 8 full-plot cellars to dig, 16 x 16 x 8 rows each, plus a stair in every
    house.
  - 5 hoppers per cell (160 in all) instead of 1.
  - Twice as many golems, copper chests, deposits and iron doors (32 each).
  - Copper ingots from the forge land in cell 1.1 (chest 1.1.5), not in
    Copper 1.2.3.
  - The drop room lies within the golem's 8-row vertical reach. That is
    fine with barrels only, but you must never put a plain chest there.
  - To see or fix a cell you walk down a storey.

**S same level**

- Pros
  - No digging. One hopper per cell (16), and the whole house is on one
    level.
  - The deposit is right next to the iron door, and you can watch the golem
    through the door.
  - The copper chest stands inside the cell, so the golem always reaches it.
- Cons
  - The front room is only 3 deep. With the bank in house 1 it is cramped:
    a 1-row walkway in front of the furnaces.
  - The bank has to stand on its output hoppers (furnaces at g+1), so it
    has no input barrel. You fill the first input hopper by hand, and it
    holds 5 stacks.
  - The cells lose the bay pilaster (8 deep instead of 9).
  - Overflow needs the barrel loft and a ladder.

## Recommendation

**U (underground)**, if digging the cellars is acceptable. It is the
cleaner design. Golem cells, deposits and forge each get the room they
need, and the furnace bank works without compromise (input barrels,
automatic fuel, output straight into cell 1.1). With the full-plot rule every
cellar is isolated and holds 4 golem cells, and all chest storage is
golem-sorted. The hopper path is a plain
vertical column, so it cannot be misrouted. It also lines up with the
workshop-over-vault design at g / g-6, so the castle uses one terrace rule
for both. If you want no excavation, or you want to build and test a cell
quickly, take **S**. It works with the same rules, and the only real
compromise is the cramped front room in house 1.

Either way: build one cell first and check that the golem stays in, sorts
from the copper chest, and leaves the blackstone buttons alone.

## Deviations and open points

- In S the front room is 3 deep, so the cells lost the 1-block bay
  pilaster.
- In S house 1, the bank's input has no barrel. You fill the first line
  hopper by hand.
- In U the copper chest sits in the cell wall, as in the quarter. It opens
  from both sides, and the golem reaches it from the cell aisle. In S it
  stands inside the cell.
- In U the cells of one house lie side by side (as cells A and B did), so
  a golem's 32 x 8 search also covers its neighbours' chests behind the
  walls. The ring isolates the houses from each other, not the cells inside
  a house. Test that a golem only uses chests it can walk to.
- In U the 2 extra chests per cell (sec 5, 6) are new codes, not on the
  sheet; give them items as you need overflow. The old stair bays 2.4 and
  3.4 get 2 open chests each (sec 3, 4).
- In U the corridor stair takes u 7 at v 9..13; the back cells' doors open
  beside it and under its top treads (3-4 clear rows there).
- Each hopper moves about 2.5 items per second. A full deposit barrel of
  27 stacks takes several minutes to drain. That is fine for sorting, but
  do not expect it to be instant.
- The golem behaviour (search range, ignoring barrels, copper buttons, iron
  doors) is from player reports. Test one cell before building 16.

## Cell models compared: 4 x 6 vs 2 x 8 (variant U)

You asked to see both cell models in the full-plot cellar. Both use the same
cellar (g-6, 1-thick perimeter ring, 2-wide corridor u 7..8 with the stair at
u 7), the same copper chest + 5-hopper column + deposit barrel per cell, the
same iron doors with blackstone buttons, and the same drop room above (with
its 8-barrel manual shelf). The builder switch is
`house_U(n, cells=4 | 2)` (`U_CELLS` in `golem_house.py`, default 4).

- **Model 4 x 6** (the current U): 4 cells, one per bay, 5 x 6 inside, a
  2-thick front/back partition. 6 double chests per cell: the 4 sheet slots
  plus 2 extra (sec 5, 6), all golem-sorted.
- **Model 2 x 8**: 2 cells, A = bays 1 + 2 (u 1..5), B = bays 3 + 4
  (u 10..14), 5 x 14 inside, no partition. Each cell is the storage
  quarter's cell turned along the plot: a 4-row vestibule at the front
  (v 1..4) with the iron door (v 2) and the copper chest (v 4) in the cell
  wall, then the 2 bays as chest columns on both long walls (v 5..8 and
  v 9..12, aisle 3 wide, floor line between the bays). 8 double chests per
  cell, 6 in 2.B and 3.B (the old stair bays 2.4 / 3.4); a missing slot
  there becomes a 2-high barrel pair. **Overflow in barrels (manual), inside
  the cells:** a 2-high barrel wall on the vestibule's ring side (v 1..4)
  and across the back (v 14 full width, v 13 in the two chest columns; the
  aisle end v 13 stays free). No barrel sits on a chest; golems ignore the
  barrels. You reach them through the iron door. The corridor is left clear:
  at 2 wide, with the stair in it, a barrel wall would block it.
- Renders: `golem_cells_compare_plan` (both plans at one scale, every slot
  code, cells, H = copper chest under its column, doors, golems, stair, a
  heading with the counts per panel) and `golem_cells_compare_iso` (both
  cellars as cutaway isos, ceiling off, walls cut 2 high, same camera).
- All new dimensions are ESTIMATE (constants `U2_*` in `golem_house.py`).

**Per house** (houses 4-8; house 1 adds the forge's 43 hoppers and 4
barrels; houses 2 and 3 differ where noted):

| | 4 x 6 | 2 x 8 |
|---|---|---|
| Cells / golems / copper chests | 4 / 4 / 4 | 2 / 2 / 2 |
| Golem double chests | 24 (16 sheet + 8 extra; houses 2, 3: 14 sheet + 2 open + 8 extra) | 16 (houses 2, 3: 14) |
| Golem chests per golem | 6 | 8 (6 in 2.B and 3.B) |
| Golem-sorted capacity | 1,296 stacks | 864 stacks (houses 2, 3: 756) |
| Overflow barrels in the cellar (manual) | 0 | 44 (houses 2, 3: 52) |
| Manual capacity (cellar barrels + 8-barrel shelf) | 216 stacks | 1,404 stacks (houses 2, 3: 1,620) |
| Total capacity | 1,512 stacks | 2,268 stacks |
| Iron doors / blackstone buttons | 4 / 8 | 2 / 4 |
| Hoppers in the columns | 20 | 10 |
| Deposit barrels / item frames on chests | 4 / 24 | 2 / 16 |

**Quarter (8 houses):**

| | 4 x 6 | 2 x 8 |
|---|---|---|
| Cells / golems / copper chests | 32 | 16 |
| Golem double chests | 192 (124 sheet + 4 open old-stair + 64 extra) | 124 (the sheet) |
| Golem-sorted capacity | 10,368 stacks | 6,696 stacks |
| Overflow barrels in the cellars | 0 | 368 |
| Manual capacity (cellars + shelves) | 1,728 stacks (64 shelf barrels) | 11,664 stacks (368 + 64 barrels) |
| Total capacity | 12,096 stacks | 18,360 stacks |
| Iron doors / blackstone buttons | 32 / 64 | 16 / 32 |
| Hoppers | 203 (160 columns + 43 forge) | 123 (80 columns + 43 forge) |
| Barrels (without the 8 drop-off barrels) | 100 (32 deposit + 64 shelf + 4 forge) | 452 (16 deposit + 368 overflow + 64 shelf + 4 forge) |

**Model 4 x 6**

- Pros
  - Everything in the chests is golem-sorted: 10,368 stacks, 3,672 more
    than 2 x 8. Overflow lands sorted in the extra chests.
  - Short golem walks: 6 targets in a 5 x 6 cell, well inside the 8-10
    chest limit.
  - One deposit per bay, so the player drops items one bay at a time; the
    frames on 4 deposits per house tell you where things go.
- Cons
  - Twice the golems, copper chests, deposits, iron doors and column
    hoppers (32 / 160 in the quarter).
  - Less total capacity (12,096 stacks), and only the shelf for things you
    do not want sorted.
  - The extra chests (64) and open old-stair chests (4) need items chosen
    before they are useful.
  - The back cells' doors open under the stair top.

**Model 2 x 8**

- Pros
  - Half the golems, copper chests, iron doors and hoppers (16 / 80 in the
    quarter). Cheaper and quicker to build and test.
  - The sheet exactly: 124 golem chests, no extra codes to assign.
  - Most total capacity (18,360 stacks): 368 overflow barrels in the cells.
  - Both doors and both copper chests sit at the front of the cellar, away
    from the stair; the long cells are the storage quarter's cells, so the
    walk-in L / R and sec order stay the same.
- Cons
  - The overflow is manual: 11,664 stacks of barrels that you fill and
    search yourself, and only through an iron door (the golem can step out
    while it is open).
  - Golem-sorted capacity drops to 6,696 stacks (-35 %).
  - 8 targets per golem and a 14-long cell: longer trips, nearer the
    8-10 chest limit.
  - A deposit serves 2 bays, so its item frame cannot show one bay's items.

Short version: pick **4 x 6** if you want everything sorted by golems;
pick **2 x 8** if you want fewer golems and machines and a large manual
overflow next to the sorted chests.


## Model one room (variant U, `cells=1`)

You asked for this (USER): "I would have one large room, not smaller rooms,
behind the iron doors. Inside would be room with all the chests around the
outside and maybe the inside could have a second ring if I needed it."

The cellar is the same as in the other models: it fills the 16 x 16 plot
inside the 1-thick perimeter ring, the walking level is g-6 with 4 clear
rows, and the slabs are 2 thick. The drop room above has the deposit
barrels, the 8-barrel manual shelf and house 1's furnace bank. The
corridor and the cell walls are gone. Behind **one iron door** the whole
14 x 14 is one golem room, except for a small stair vestibule. The builder
call is `house_U(n, cells=1, inner=False | True)` (constants `U1_*` in
`golem_house.py`). The scene is `golem_oneroom.py`.

- Renders:
  - `golem_oneroom_plan`: plans of house 1 at one scale. Left: outer ring
    only. Right: with the inner ring. Each panel has every slot code, a
    coloured bar per bay, the copper chests (H1-H4) and golems (G1-G4), the
    door, the stair and the walkway widths, plus a heading with the counts.
  - `golem_oneroom_iso`: a cutaway iso of the room with the inner ring. The
    ceiling is off, the walls are cut 2 high, and the front and left ring
    are cut to the floor.
- **Vestibule** (back left, kept small): a 1-wide stair along the back ring
  at v 14. It has 5 treads (u 2..6, g-6 .. g-2) and climbs to a landing in
  the drop room at (u 7, v 14). The space under the treads is solid. The
  bottom cell is the corner (u 1, v 14), so 6 cells are inside. A 1-thick
  wall at v 13 (u 1..6) separates the vestibule from the room. It holds
  the **iron door** (u 1). It has blackstone buttons on both sides: one on
  the ring wall in the vestibule, one over the door in the room. The same
  wall holds bay 1's copper chest and column (u 2).
- **Outer ring: 24 double chests**, on the floor along the walls. There are
  7 on the front, 6 on the right, 5 on the left, 4 on the back and 2 on the
  vestibule wall's face. Every chest has air above it. The ring wall gets a
  frame band at g-4 with each chest's **item frame**, and a cornice at g-3.
  Going round from the door, the 16 sheet slots sit in bay order and keep
  their codes. Each bay wraps one corner (2 double chests on each wall).
  The 8 extra chests fill the gaps between bays:
  - bay 1.1 (back left, at the door): 1.1.1-1.1.2 on the vestibule face,
    1.1.3-1.1.4 on the left wall; extra 1.1.5;
  - bay 1.2 (front left): 1.2.1-1.2.2 on the left wall, 1.2.3-1.2.4 on the
    front; extra 1.2.5-1.2.7 (front middle);
  - bay 1.3 (front right): 1.3.1-1.3.2 on the front, 1.3.3-1.3.4 on the
    right; extra 1.3.5-1.3.6;
  - bay 1.4 (back right): 1.4.1-1.4.2 on the right, 1.4.3-1.4.4 on the back;
    extra 1.4.5-1.4.6.
- **Copper chests: 1 per bay, 4 in all, each beside its own bay.** Each one
  is fed by its own deposit barrel in the drop room. Under the barrel a
  straight column of 5 hoppers runs down to the chest (g-1, g-2 in the
  slab, g-3 .. g-5 above the chest; a hopper on a chest is fine). The
  item frame on the deposit barrel names its bay.
  - H1 (bay 1.1) is in the vestibule wall next to the door (u 2, v 13). Its
    column is hidden in the wall, as in the 4 x 6 cell walls.
  - H2, H3 and H4 stand at the inner corners of the walkway: (u 2, v 3),
    (u 13, v 3) and (u 13, v 13). Each sits under 3 open hoppers.
  - All 4 columns are under the drop room floor (u 2..13, v 3..14), so none
    of them needs a sideways hopper.
- **Golems: 4, one per bay**, starting beside their copper chests. They all
  share the room, so any golem can top up any chest. That is fine.
- **Inner ring (if needed): +16 double chests.** It is built as 2
  freestanding spines of back-to-back double chests, u 4..11 at v 4..5 and
  v 8..9. Every chest faces out. The walkways to the outer ring are 2 wide
  (u 2..3, u 12..13, v 2..3, v 10..11; 4 wide along the back right). The
  aisle between the spines (v 6..7) is also 2 wide. These chests have
  nothing on top, so each one's item frame lies flat on the floor in front
  of it. That placement works in every version. A frame on the chest front
  is not confirmed to work.
- **Drop room:** 4 deposit barrels: bay 1 at (u 2, v 13) by the stair rail,
  bays 2-4 at (2, 3), (13, 3) and (13, 13). It also has the railed stair
  opening along the back wall (u 2..6, v 14) and the 8-barrel shelf.
  There are **no plain chests** (barrels and hoppers only).
- **Forge (house 1):** the bank's 2 groups are swapped. The furnaces are
  now at the front (v 5..8), with their output into a barrel flush in the
  floor at (u 3, v 4). The blast furnaces are at the back (v 9..12). Their
  output line ends in **1 hand-over hopper** (u 3, v 13, g-1). It pushes
  into the top of bay 1's column, so the output falls into **copper chest
  H1**. Golem 1 sorts iron into Iron 1.1.2 and gold into Gold 1.1.4.
  **Copper ingots** go to the extra **1.1.5** ("Copper ingots from the
  forge"). Seed it with 1 copper ingot. It is on the left wall, 2 double
  chests from H1. Copper 1.2.3 is in the next bay and further away. In one
  room, golem 1 might also reach it on its own, but do not count on that.

| Name | Value | Source |
|---|---|---|
| Cellar | whole 16 x 16 plot, ring u/v 0 and 15, 14 x 14 inside, walk g-6, 4 clear rows, 2-thick slabs | USER (full plot, 2-thick floors) + CATALOG (6-row storey) |
| Room | one room behind one iron door, all of u, v 1..14 except the vestibule | USER |
| Vestibule wall | v 13, u 1..6, 1 thick, full height | ESTIMATE |
| Stair | 1 wide at v 14, treads u 2..6 (g-6 .. g-2), solid under them, bottom cell (1, 14), landing (7, 14) at g | ESTIMATE |
| Iron door | (u 1, v 13); buttons: ring wall in the vestibule + over the door in the room | ESTIMATE |
| Outer ring | 24 double chests on the floor round the walls; frame band g-4, cornice g-3; air above every chest | USER (chests round the outside) + ESTIMATE (layout) |
| Ring order | from the door: bay 1 (4), 1 extra, bay 2 (4), 3 extra, bay 3 (4), 2 extra, bay 4 (4), 2 extra | USER (bay order) + ESTIMATE (spacing) |
| Copper chests | H1 (2, 13) in the vestibule wall; H2 (2, 3), H3 (13, 3), H4 (13, 13) at the walkway corners | ESTIMATE |
| Columns | 5 hoppers each, g-1 .. g-5, straight down from the deposit barrel | derived |
| Golems | 4, one per bay; start (3, 11), (3, 3), (12, 3), (12, 12) | ESTIMATE (mitigation) |
| Inner ring (option) | 2 spines, u 4..11 x v 4..5 and v 8..9, back to back, 16 double chests; frames flat on the floor in front | USER ("if needed") + ESTIMATE |
| Walkways | 2 wide between the rings and between the spines (4 along the back right) | USER brief (at least 2) |
| Forge (house 1) | groups swapped: furnaces v 5..8 -> floor barrel (3, 4); blast v 9..12 -> 1 hand-over hopper (3, 13) -> H1 | ESTIMATE |
| Forge copper ingots | extra 1.1.5 | ESTIMATE |

**Golem limit and the mitigation.** RESEARCH: a golem checks about 10
chests per trip and then starts its loop again. The room has 24 or 40
chests, so one golem would never reach them all. The mitigation is an
ESTIMATE: one copper chest and one golem per bay, with each copper chest
placed right beside its bay's 4 chests. Then a golem's nearest chests are
its own bay plus the extras next to it (5-7 per bay). **We are relying on
golems checking the nearest chests first. That is not confirmed.** If they
still get lost (trips that end with items unsorted, items going to a far
bay, or the copper chest filling up), the fallback is to put walls back
between the bays. That is the 4 x 6 model, which keeps the same ring, slab
and drop room. With the inner ring, the inner chests are nearer to each
copper chest than some of its own bay's chests. So the inner ring raises
the risk.

**Counts, model one room.** Per house (houses 2 and 3: 14 sheet + 2 open
old-stair slots instead of 16 sheet; house 1 adds the forge's 41 hoppers
and 4 barrels):

| | outer ring only | with the inner ring |
|---|---|---|
| Rooms / iron doors / blackstone buttons | 1 / 1 / 2 | 1 / 1 / 2 |
| Copper chests / golems / deposit barrels | 4 / 4 / 4 | 4 / 4 / 4 |
| Golem double chests | 24 (16 sheet + 8 extra) | 40 (24 outer + 16 inner) |
| Golem-sorted capacity | 1,296 stacks | 2,160 stacks |
| Manual (8-barrel shelf) | 216 stacks | 216 stacks |
| Column hoppers | 20 | 20 |
| Item frames on chests / deposits | 24 / 4 | 40 / 4 |

Quarter (8 houses):

| | outer ring only | with the inner ring |
|---|---|---|
| Golem double chests | 192 (124 sheet + 4 open old-stair + 64 extra) | 320 (+128 inner) |
| Golem-sorted capacity | 10,368 stacks | 17,280 stacks |
| Copper chests / golems / deposits | 32 / 32 / 32 | 32 / 32 / 32 |
| Iron doors / blackstone buttons | 8 / 16 | 8 / 16 |
| Hoppers | 201 (160 columns + 41 forge) | 201 |
| Barrels (without the 8 drop-off) | 100 (32 deposit + 64 shelf + 4 forge) | 100 |
| Manual capacity (shelves) | 1,728 stacks | 1,728 stacks |

**Compared with the cell models (quarter):**

| | 4 x 6 | 2 x 8 | one room | one room + inner ring |
|---|---|---|---|---|
| Iron doors | 32 | 16 | 8 | 8 |
| Golems / copper chests | 32 | 16 | 32 | 32 |
| Golem double chests | 192 | 124 | 192 | 320 |
| Golem-sorted capacity | 10,368 | 6,696 | 10,368 | 17,280 |
| Manual capacity | 1,728 | 11,664 | 1,728 | 1,728 |
| Total capacity | 12,096 | 18,360 | 12,096 | 19,008 |
| Golems kept to their own chests | yes, by walls | yes, by walls | no: nearest-first only (not confirmed) | no, and the inner ring is nearer |
| Walking to a chest | through a cell door | through a cell door | one door, then any chest | one door, then any chest |

**Pros**
- One iron door per house instead of 4 (or 2). You walk in once and can
  reach every chest, and you can see the whole room.
- Same golem-sorted capacity as 4 x 6 with the outer ring alone. With the
  inner ring it has the most golem-sorted storage of all the models (17,280
  stacks in the quarter).
- There are no cell walls or corridor. The 4 deposits and columns are
  the same as in 4 x 6 (H1 is still hidden in a wall).
- The inner ring is optional: add it later, house by house, when it is
  needed.

**Cons and risks**
- The main risk is the golem limit. Nothing stops a golem from wandering
  to another bay's chests. The layout only works if golems check the
  nearest chests first, which is not confirmed. Test it with one house
  before building the rest. The fallback is the 4 x 6 walls.
- Empty extra chests (and the whole inner ring) are targets for any item
  the golem cannot place ("or an empty one"). Seed each one with an item
  and give it a frame before letting the golems run.
- H2-H4 stand in the open with 3 hoppers above them (only H1 is hidden).
  At the walkway corners they narrow the turn to 1 block where 2 walkways
  meet.
- With the inner ring, the inner chests are nearer to some copper chests
  than parts of their own bay are.
- The forge's groups had to be swapped (blast furnaces at the back) to reach
  H1 by the door.
- Golems can leave while the one door is open. Close it behind you.
