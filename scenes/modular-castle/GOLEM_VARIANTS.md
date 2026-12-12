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
    cellar, with dashed lines where the parts meet.
  - `golem_U_section`: section through house 1 at cell A's hopper column.
  - `golem_U_quarter`: the quarter, cut through the cellars of houses 1 and 5.
  - `golem_S_house_cut`: house 1 seen from the back (cell side), roof off.
  - `golem_S_section`: section through house 1 at the blast-furnace output,
    the deposit and copper chest A.
  - `golem_S_quarter`: the quarter, with house 1's roof off.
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
   double chests (here 8, or 6 in the two old stair bays).
4. Golems press **copper buttons** at random. So the door buttons here are
   **polished blackstone**, which they leave alone.
5. Golems do not open iron doors. An iron door opens only by button or
   lever, so the golem stays in its cell.

**Design rules.**

- One cell = 1 golem, 1 copper input chest and 8 double chests, behind a
  2-thick partition and an iron door.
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
deepslate-tile roof. Each house has 2 cells: A = bays 1 + 2 and B = bays
3 + 4, at u 2..6 and u 9..13, with a 2-thick partition at u 7..8. L (sec 1,
3) is the left wall as you walk into the cell, and sec 1/2 are nearer the
door, as on the sheet. All 124 slot codes, titles and frame items are kept.
The quarter layout is unchanged: isles 1-4 on the left of the lane, 5-8 on
the right, front to back.

## Variant U: underground (golem cellar under a drop room)

**Levels (aligned with the sibling "workshops over material vaults"
design: a vault at g-6 under a workshop at g, hopper line in g-1, chute
g-2..g-5, copper chest at g-6):**

| Row | What |
|---|---|
| g+4, g+5 | ceiling slab, then the roof |
| g .. g+3 | **drop room** (the player's room / workshop), 4 clear rows |
| g-1, g-2 | floor slab, 2 thick (= the cellar ceiling); hoppers pass through it |
| g-6 .. g-3 | **golem cellar**, 4 clear rows, walk at g-6 |
| g-8, g-7 | cellar floor slab, 2 thick |

**Drop room (g).** It is open, 12 x 12 inside. Two **deposit barrels** stand
on the floor at u 5 and u 10, v 5, each with an item frame on its front.
Each one sits directly over its cell's hopper column. Barrel walls (2 high)
line both side walls for manual overflow. A railed stair opening runs along
the front wall. House 1 also has the furnace bank.

**Cellar (g-6).** The quarter's house layout moved one storey down: a
2-deep corridor (v 3..4) along the front, then the cell wall (v 5), then
the 2 cells (v 6..14: 2 bays of 4 with a frame pilaster between them).

- **Copper input chest** in the cell wall at u 5 / u 10. It opens to the
  corridor and to the cell.
- **Hopper column**, 5 hoppers, all pointing down. The top one is at g-1
  under the deposit barrel, then g-2 in the floor slab, then g-3, g-4 and
  g-5 hidden inside the cell wall. The bottom one is on top of the copper
  chest, which is allowed.
- **Iron doors** in the cell wall at u 3 / u 12. A blackstone button sits
  beside each door in the corridor and another over it inside the cell.
- **Stair:** 1 wide along the front wall (v 3), 5 treads from g-2 down to
  g-6, descending from u 5 to u 9. It lands in the corridor, so you never
  have to enter a cell.

**Furnace bank (house 1).** This is the quarter's loft forge moved down
into the drop room. No loft is needed. The furnaces stand on the drop-room
floor (g) at u 6, v 6..13, facing +u. The fuel row is behind them at u 5.
The input barrels are at g+3 and fit under the ceiling. The output line
runs in the top row of the floor slab (g-1). The blast furnaces' line runs
to the front. A hand-over hopper at (u 6, v 5, g-1) pushes -u into the top
hopper of **cell A's column**, so the ingots fall straight into copper chest
A. Golem A sorts them into Iron (1.1.2), Gold (1.1.4) and Copper (1.2.3).
Put a few ingots in each of those chests first. The furnaces' line runs to
the back, into a barrel set flush in the floor (u 6, v 14).

| Name | Value | Source |
|---|---|---|
| Plot / house | 16 x 16 / 14 x 14 (u 1..14, v 2..15) | USER / ESTIMATE (quarter) |
| Storeys | drop room g..g+3, cellar g-6..g-3, 2-thick slabs | USER (2-thick floors) + CATALOG (6-row storey, 4 clear) |
| Excavation | the house footprint down to g-8 (cellar floor slab) | derived |
| Deposit barrels | u 5 / u 10, v 5, at g, item frame on the front | ESTIMATE |
| Hopper column | 5 per cell, g-1 .. g-5, inside the slab and cell wall | derived |
| Copper input chest | in the cell wall, u 5 / u 10, v 5, g-6 | ESTIMATE (quarter) |
| Corridor | v 3..4, cellar | ESTIMATE (quarter vestibule) |
| Cells | 5 x 9, v 6..14, 2 bays of 4 + 1 pilaster, 8 double chests on the floor, air above | ESTIMATE (quarter) |
| Frame band / cornice | g-4 / g-3 (cell floor + 2 / + 3) | ESTIMATE |
| Iron doors | u 3 / u 12 in the cell wall; buttons beside (corridor) and over (inside) | ESTIMATE |
| Stair | 1 wide at v 3, treads u 5..9 at g-2..g-6; rail at g | ESTIMATE |
| Overflow barrels | drop room, u 2 and u 13, v 6..14, 2 high = 36 per house | ESTIMATE |
| Furnace bank (house 1) | furnaces u 6, v 6..13 at g; fuel row u 5; input barrels g+3; output line g-1 | ESTIMATE (brief) |
| Blast output | hand-over hopper (u 6, v 5, g-1) -> cell A column -> copper chest A | brief |
| Furnace output | barrel flush in the floor, (u 6, v 14, g-1) | ESTIMATE |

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
| Golem target double chests | 124 (on the floor, air above) | 124 |
| Copper input chests / golems | 16 / 16 | 16 / 16 |
| Iron doors / blackstone buttons | 16 / 32 | 16 / 32 |
| Deposit barrels | 16 | 16 |
| Hoppers | 121: 80 in the cell columns (5 x 16) + 41 forge (40 bank + 1 hand-over) | 57: 16 wall hoppers + 41 forge (40 bank + 1 floor hopper) |
| Barrels | 332: 16 deposit + 288 drop-room overflow + 16 old stair bays + 4 forge + 8 drop-off | 299: 16 deposit + 256 loft + 16 old stair bays + 3 forge + 8 drop-off |
| Furnace bank | 4 blast furnaces + 4 furnaces, house 1 drop room | 4 blast furnaces + 4 furnaces, house 1 front room |
| Item frames (slots) | 97 (+ 16 on the deposits) | 97 (+ 16 over the deposits) |
| Capacity | 124 x 54 = 6,696 golem-sorted + 304 x 27 = 8,208 manual | 6,696 golem-sorted + 272 x 27 = 7,344 manual |
| Excavation | 8 cellars, 14 x 14 x 8 rows each | none |
| Footprint | 2 x 4 plots (32 x 64) | 2 x 4 plots (32 x 64) |

## Pros and cons

**U underground**

- Pros
  - The golems are out of sight and out of the way. The drop room is a full
    12 x 12 room for you: deposits, overflow walls and the forge, with no
    cell walls in the way.
  - The furnace bank fits the standard builder exactly, with input barrels.
    Its output drops straight into copper chest A through the same column
    as the deposit, and no loft is needed.
  - The levels match the sibling workshop-over-vault design (g / g-6), so
    the two can share one terrace rule. The cellar could open to the lower
    terrace at the front.
  - Hoppers are hidden in the floor and the cell wall.
- Cons
  - 8 cellars to dig, 8 rows deep each, plus a stair in every house.
  - 5 hoppers per cell (80) instead of 1.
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
automatic fuel, output straight into cell A). The hopper path is a plain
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
- Each hopper moves about 2.5 items per second. A full deposit barrel of
  27 stacks takes several minutes to drain. That is fine for sorting, but
  do not expect it to be instant.
- The golem behaviour (search range, ignoring barrels, copper buttons, iron
  doors) is from player reports. Test one cell before building 16.
