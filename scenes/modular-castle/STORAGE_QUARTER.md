# Storage quarter: the old vault split into 8 store houses for copper golems

The single-hall vault (`STORAGE_VAULT.md`) keeps the old layout sheet in one
32 x 48 room. Copper golems got lost when they had to sort a vault that big.
This alternative splits the same layout into **8 store houses, one per isle
(material group)**. Each house holds **2 walled golem cells**, and each cell
has 1 golem, 1 copper input chest and up to 8 target double chests on one
level. Every slot code, title and frame item from the sheet is kept
(`vault_plan.py`), so the old layout sheet still applies.

- Scene: `storage_quarter.py`. It imports the slot data (`vault_plan.py`), the
  stone options (`vault_palettes.py`) and the plan helpers
  (`storage_vault.py`).
- Run: `python -m blockrender scenes/modular-castle/storage_quarter.py`
- Renders (`out/`):
  - `storage_quarter_B_iso`, `_A_iso`: the whole quarter. House 1 is shown with its roof off.
  - `_B_cut`, `_A_cut`: close-up of house 1 with the roof off.
  - `_plan`: top-down plan of the quarter.
  - `_plan_buildings_1-4`, `_plan_buildings_5-8`: each house with every slot code, plus its slot table.
  - `_furnace_bank`: section through the loft forge of house 1 and its hopper drop.
- Furnace bank builder (shared with the single hall): `furnace_bank.py`.
- New library blocks (generic): `copper_chest` (chest shape) and
  `copper_golem` (a small stand-in figure, about 1.3 blocks tall);
  `furnace`, `blast_furnace` (an `oriented` shape: front face on `facing`),
  `hopper` (its own shape; `facing` = spout, `-y` = down) and `ladder`.

## Copper golem rules (RESEARCH) and the design rules they lead to

Copper golem behaviour (RESEARCH, from player reports and wiki notes; check in
your Bedrock version):

1. A golem takes items, up to 16 at a time, from a **copper chest**. It
   carries them to a **plain chest that already holds that item**. If no
   chest holds the item, it uses an **empty** chest.
2. It only uses copper chests as sources and plain chests as targets. It
   **ignores barrels, trapped chests, ender chests and shulker boxes**.
3. It searches about **32 blocks horizontally and 8 blocks vertically**.
4. In practice it checks about **10 chests per trip** and then starts again.
   In big rooms, players see golems "stuck" re-checking the same chests.
   That matches what happened in the old vault.

Design rules used here (ESTIMATE, based on the above):

- **One golem cell = at most ~8-10 target double chests + 1 copper input
  chest, on one level, fully walled.** Here a cell is 8 double chests, or 6
  in the two old stair bays.
- **Cells are separated by solid walls**: a 2-thick partition inside a house,
  and the house walls and lanes between houses. Golems cannot path from one
  cell to another, even though every cell is within 32 blocks of others.
- **No cells stacked vertically.** Every cell is on the ground storey, and
  there are no golem chests in the roof space or in a loft. The rule is that
  cells must be at least 9 rows apart vertically; here there is only one level.
- **Nothing solid on a chest (confirmed rule, Java and Bedrock).** A chest
  (plain or copper) does not open with a solid opaque block directly on
  top. Barrels and full stone blocks count as solid. Fine on top of a
  chest: another chest, glass, a stair, a slab, a hopper or air; item
  frames on a wall behind are fine. The first version of this quarter put
  2 barrels on each golem double chest and a frame block on each copper
  input chest, so none of them could be opened. **Fix:** the cell over each
  golem double chest is now air (the frame band at g+2 is not directly on
  the chest), each copper input chest has **glass** over it (a small window
  into the cell) or, in cell A of house 1, the forge's hopper drop, and its
  item frame moved up to g+2. The golem chests stay on the floor, where the
  golem surely reaches them.
- **Barrels for anything that must not be golem-sorted.** Golems ignore
  barrels. The manual-overflow barrels that sat on the chests moved to the
  **loft** of every house (the roof space over the ceiling slab): 2 barrel
  walls, at u 3 and u 12, v 6..13, 2 high = 32 per house, reached by a
  ladder from the vestibule. They are within the golem's 8-row vertical
  reach, which does not matter for barrels. The two old stair bays keep
  their floor barrels (2 high, nothing under them). The drop-off at the
  lane mouth is also barrels.
- **The golem stays in its cell.** Each cell has its own door.
  ESTIMATE: mobs like this do not open wooden doors. If a golem ever gets
  out, swap to an iron door with a button.
- **The copper input chest sits in the wall between the vestibule and the
  cell.** The player fills it from the vestibule without entering the cell,
  and the golem empties it from inside. A chest opens from any side, but
  only with nothing solid on top, so glass sits over it. The item frame at
  g+2 above it on the vestibule side is only for the player.
- **Open slots stay as empty chests.** An item that no chest holds yet goes
  into an empty chest, so the Open slots catch new items for that group.

The golems only move items out of copper chests. The **player still has to
carry each item to the right house** (the drop-off barrels are for loot you
have not sorted yet). A later idea, not built: a hopper/redstone item-sorter
hub at the lane mouth that sends items to each house's copper chests by
minecart or water stream.

## Layout

Coordinates: x runs across the quarter's front (left to right), and z runs
from the entrance (z = 0) into the quarter. Each house is drawn in its own
frame and turned to face the lane. In that frame, u runs across the house's
front (left to right) and v runs from the lane inward.

- **Quarter: 2 x 4 plots (32 x 64).** A 4-wide lane runs at x 14..17 from
  the front to the back. Isles 1-4 stand on the left side, front to back
  (doors face +x). Isles 5-8 stand on the right side, front to back (doors
  face -x). The sheet pairs 1-5, 2-6, 3-7 and 4-8 face each other across the
  lane, as they faced each other across the old hall.
- **Store house** on each 16 x 16 plot:
  - Plot rows v 0..1 are its half of the lane.
  - The house is 14 x 14 (u 1..14, v 2..15). The back wall stands in the
    plot's edge row.
  - The 1-row strips at the sides make 2-wide gravel seam paths between
    neighbouring houses.
- **Inside, from the lane inward:**
  - 2-wide door (u 7..8), as in the catalog.
  - Vestibule, 2 deep (v 3..4).
  - Cell wall (v 5), with the 2 copper input chests (u 5 and 10, next to the
    door) and the 2 cell doors (u 3 and 12).
  - The 2 cells (v 6..14). Cell A is at u 2..6 and cell B at u 9..13. The
    2-thick partition between them is at u 7..8.
- **A cell** is laid out like 2 bays of the old isle: a chest column on the
  left and one on the right, with a 3-wide aisle between them. Bay
  (2k-1) is nearer the cell door and bay 2k is further in, with a
  1-block frame pilaster between them.
  - L (sec 1, 3) is always the left wall as you walk into the cell.
  - sec 1/2 are nearer the cell door and sec 3/4 further in, as on the sheet.
- **Each slot** is one stack of blocks in the chest column:
  - floor row: 1 double chest (the golem target);
  - row g+1: air (nothing solid on a chest);
  - frame band at g+2: the item frame with the sheet's frame item, on the
    aisle side;
  - trim cornice at g+3.
- **Colour code:** the isle's accent stairs form an upside-down lintel over
  the door. The same stairs make a band in both gables, so you can see the
  colour from the lane and from outside the quarter.
- **Drop-off:** 2 x 2 barrel stacks on each side of the lane mouth
  (z 0..1), with lanterns on top.

## Dimensions

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 | USER |
| Quarter | 2 x 4 plots = 32 (x) x 64 (z) | ESTIMATE |
| Lane | 4 wide (2 yard rows of each facing plot), x 14..17 | ESTIMATE |
| Seam paths | 2 wide, gravel, between houses | CATALOG (connections 8: shared 2-wide path) |
| House | 14 x 14, u 1..14, v 2..15 (back wall in the edge row) | ESTIMATE |
| Walls | 1 thick, base course at g in wall_base | ESTIMATE |
| Storey | floor slab 2 (g-2, g-1), 4 clear (g..g+3), ceiling slab 2 (g+4, g+5) | USER (2-thick floors) + CATALOG |
| Roof | pitched deepslate-tile stairs, ridge front to back, 8 courses, 1 eaves overhang at the sides and front, none at the back | CATALOG (deepslate-tile roofs) / ESTIMATE |
| Loft | barrel loft in every house (no chests there, so the vertical rule holds); house 1 also has the forge | ESTIMATE |
| Door | 2 wide (u 7..8), 2 high, trim surround | CATALOG (door slot 7-8) |
| Vestibule | 2 deep (v 3..4), full width | ESTIMATE |
| Cell wall | v 5: copper chests at u 5 / 10, cell doors at u 3 / 12 | ESTIMATE |
| Cells per house | 2 (A = bays 1+2, B = bays 3+4) | ESTIMATE (brief) |
| Cell | 5 wide (chest 1 + aisle 3 + chest 1) x 9 deep | ESTIMATE (vault aisle kept) |
| Partition between cells | 2 thick, full height to the ceiling slab | ESTIMATE |
| Target chests per cell | 8 double chests (6 in cells 2.B and 3.B) | ESTIMATE (golem rule) |
| Slot | 1 double chest (floor), air above, item frame on the band (g+2) | ESTIMATE (RULE: nothing solid on a chest) |
| Copper chest top | glass at g+1 over each copper input chest (house 1 cell A: the hopper drop); item frame at g+2 | ESTIMATE (RULE) |
| Overflow barrels | loft: 2 walls at u 3 and u 12, v 6..13, 2 high (g+6, g+7) = 32 per house; ladder at u 10, v 3 | ESTIMATE |
| Bay divider | 1-block frame pilaster, g..g+2 | ESTIMATE (vault) |
| Frame band / cornice | g+2 / g+3 | ESTIMATE (vault) |
| Accent lintel | 4 upside-down accent stairs over the door, 1 out from the wall, g+3 | SHEET (accent) / ESTIMATE |
| Gable accent band | 4 accent stairs in both gables at g+7 | ESTIMATE |
| Windows | 2-high panes either side of the door (u 4, 11) | ESTIMATE |
| Golem | 1 per cell, drawn mid-aisle (it walks about) | ESTIMATE |
| Lights | 2 hanging lanterns per cell aisle, 2 in the vestibule, torches by the door | ESTIMATE |
| Drop-off | barrels 2 long x 2 high on each side of the lane mouth | ESTIMATE |

Scene placement only: the walking level is g = 2.

## Slot-to-building mapping

| House (plot) | Isle / accent | Cell A (bays) | Cell B (bays) | Notes |
|---|---|---|---|---|
| 1 (left, row 1) | Ores, Copper & Redstone / waxed cut copper | 1.1 Metals & Gems, 1.2 Copper | 1.3 Redstone, 1.4 Overflow | 1.4.3, 1.4.4 Open |
| 2 (left, row 2) | Stone & Deepslate / deepslate tile | 2.1 Stone, 2.2 Deepslate | 2.3 Granite/Diorite/Andesite, 2.4 Overflow | 2.4 has 2 slots (old stair bay): its free L wall holds barrels; 6 targets in cell B |
| 3 (left, row 3) | Timber / cherry | 3.1 Common Woods, 3.2 Biome Woods | 3.3 Special Woods, 3.4 Nether Woods | 3.4 has 2 slots (old stair bay): its free R wall holds barrels; 6 targets in cell B |
| 4 (left, row 4) | Earth, Sand & Plants / sulfur brick | 4.1 Dirt & Clay, 4.2 Sand | 4.3 Cave & Cold, 4.4 Plants | |
| 5 (right, row 1) | Farming & Ocean / prismarine brick | 5.1 Crops, 5.2 Animals & Ocean | 5.3 Overflow, 5.4 Open | cell B is mostly Open |
| 6 (right, row 2) | Colored Blocks / lime concrete | 6.1 Wool, 6.2 Concrete & Terracotta | 6.3 Glass, 6.4 Open | |
| 7 (right, row 3) | Nether, End & Mob Drops / red nether brick | 7.1 Nether, 7.2 Nether & End | 7.3 Mob Drops, 7.4 Open | |
| 8 (right, row 4) | Travel, Utility & Decor / purple concrete | 8.1 Travel, 8.2 Utility & Decor | 8.3 Storage, 8.4 Open | |

All 124 slots are kept with their codes, titles and frame items. None was
dropped. Open and overflow slots stay as golem chests: Open ones catch new
items, and "Extra ..." ones take the same item as their main chest. The full
list per house is on the building sheets.

## Loft forge in store house 1 (furnace bank)

A bank of 4 blast furnaces and 4 furnaces in the roof space of house 1
(Ores, Copper & Redstone). The blast furnaces' output drops by hopper into
**cell A's copper input chest**, and the golem sorts the ingots into the
iron, gold and copper chests of bays 1.1 and 1.2. All numbers are ESTIMATE.

**Why in the loft.** The forge's output has to reach the copper chest, which
stands on the floor (g) in the cell wall. A hopper can only push down or
sideways, so the bank must stand higher than the chest. In the 4-row storey,
the input chest, input line, down hoppers, furnace and output hopper need 5
rows, and the vestibule (2 deep) has no room for a 2-deep bank anyway. A
forge shed at the lane mouth would block the 4-wide lane. The roof space
over the ceiling slab is empty, and under the ridge it is 4 to 7 rows high.
So the bank stands on the ceiling slab (the loft floor, g+6), and its output
line runs in the top row of the slab. Nothing in the house moved, except
the item frame over copper chest A, which moves 1 block left because the
block behind it is now a hopper. A ladder goes up from the vestibule.

**Where (house frame: u across the front, v from the lane inward).** The
furnaces stand at u 6, v 6..13, facing +u, toward the ridge, where you
stand (u 7..10). The fuel row is behind them at u 5. The blast furnaces are
at v 6..9 (front) and the furnaces at v 10..13 (back). The ladder is at
u 10, v 3, on the inside of the front wall, next to the door, through the
ceiling slab. In the quarter, house 1 is the first house on the left of the
lane mouth.

**Hopper route.**

1. Input: the ore barrel (g+9, over v 6) feeds the blast furnaces' input
   line (g+8). The barrel for everything else (g+9, over v 10) feeds the
   furnaces' line. The down hoppers (g+7) pull from the line and feed each
   furnace from the top.
2. Fuel: the fuel barrel (g+8, behind v 6) feeds the fuel line (g+7) behind
   the furnaces. A side hopper at g+6 behind each furnace feeds its fuel
   slot. Use coal or charcoal blocks.
3. Blast furnace output: hoppers under the 4 blast furnaces (g+5, in the
   ceiling slab) run to the **front** (-v). A hand-over hopper at (u 6, v 5)
   points -u into a hopper drop at (u 5, v 5), which runs from g+5 down to
   g+1 inside the cell wall and ends in **copper input chest A** (u 5, v 5,
   g). Copper golem A takes the ingots out and puts them in the plain chest
   that already holds that item: Iron (1.1.2), Gold (1.1.4), Copper
   (1.2.3). Put a few ingots in each of those chests first, because cell A
   has no Open (empty) chest to fall back on.
4. Furnace output: hoppers under the 4 furnaces run to the **back** (+v)
   into a barrel set flush in the loft floor at (u 6, v 14). Glass, stone,
   charcoal or cooked food must not reach golem cell A, which has no chest
   for them.

Barrels, not chests, for the input, fuel and furnace output. Golems ignore
barrels, so golem A can never drop items into the forge. The forge has no
plain chests at all, so the golem rules still hold, even though the loft
lies within the golem's 8-block vertical search.

Watch: what golem A cannot place (e.g. nuggets from smelting tools in the
blast furnace) has no target chest in cell A. Smelt tools in the plain
furnaces instead, or keep an Open chest in cell A for leftovers.

| Name | Value | Source |
|---|---|---|
| Forge house | store house 1 (Ores, Copper & Redstone) | ESTIMATE (brief) |
| Furnaces | 4 blast furnaces (v 6..9) + 4 furnaces (v 10..13), one row, 8 long | ESTIMATE (brief) |
| Row | u 6, on the loft floor (g+6), facing +u (toward the ridge) | ESTIMATE |
| Fuel row | u 5: side hoppers g+6, fuel line g+7, fuel barrel g+8 | ESTIMATE |
| Input | per group: down hoppers g+7, input line g+8, input barrel g+9 | ESTIMATE |
| Output lines | g+5, in the top row of the ceiling slab; blast furnaces -> front, furnaces -> back | ESTIMATE |
| Drop | hand-over hopper (u 6, v 5, g+5) + 5 hoppers at u 5, v 5, g+5..g+1, inside the cell wall | ESTIMATE |
| Blast-furnace target | copper input chest of cell A (u 5, v 5, g) | brief |
| Furnace target | barrel in the loft floor (u 6, v 14, g+5) | ESTIMATE |
| Loft headroom | roof at g+10 over u 5, g+11 over u 6, g+12 over u 7..8 | derived (roof pitch) |
| Access | ladder at u 10, v 3, g..g+5, through the ceiling slab | ESTIMATE |
| Light | 1 lantern on the loft floor | ESTIMATE |

| Count | |
|---|---|
| Blast furnaces / furnaces | 4 / 4 |
| Hoppers | 46: 8 down, 8 input line, 8 side (fuel), 8 fuel line, 8 output, 1 hand-over, 5 drop |
| Barrels | 4: 2 input, 1 fuel, 1 furnace output |
| Chests | 0 new (the blast furnaces feed copper chest A, already counted) |

The bank is the same builder as the single hall's rooftop forge
(`furnace_bank.py`, `furnace_bank(...)`), so any other building can reuse
it. **A sibling design may supersede this forge:** workshops over their
material vaults (e.g. a blacksmith with blast furnaces over an ore vault, a
stone workshop over a stone vault). In that case house 1 goes back to having
no loft.

## Counts

| | Single hall | Storage quarter |
|---|---|---|
| Slots | 124 | 124 |
| Double chests (golem targets) | 248 (2 per slot) | 124 (1 per slot) |
| Barrels | drop-off only | 272 (256 in the lofts, 32 per house, + 16 in the two old stair bays) + 8 drop-off |
| Copper input chests | - | 16 |
| Copper golems | - | 16 (2 per house) |
| Furnace bank | rooftop forge: 4 blast furnaces + 4 furnaces, 46 hoppers, 4 chests | loft forge in house 1: 4 blast furnaces + 4 furnaces, 46 hoppers, 4 barrels |
| Item frames (slots) | 97 | 97 (+ 16 over the copper chests) |
| Capacity | 248 x 54 = 13,392 stacks | 124 x 54 = 6,696 golem-sorted + 272 x 27 = 7,344 manual = 14,040 stacks |
| Footprint | 2 x 3 plots (32 x 48), one 32 x 48 special module | 2 x 4 plots (32 x 64), 8 ordinary 16 x 16 modules |

Half the capacity is golem-sorted (the floor-row chests). The other half is
the barrel loft over the cells, which you fill by hand. Golems ignore barrels, so
they never scatter items there.

## Pros and cons compared with the single hall

**Pros**
- Golems work: each one has a small, walled cell with 8 chests, within its
  ~10-chests-per-trip habit. None can wander into another group.
- 8 ordinary 16 x 16 modules instead of one 32 x 48 special module. The
  houses can be built one at a time (start with the groups you use most), and
  they follow the plot, seam and door rules without exceptions.
- Colour-coded houses along a lane are easy to find, and the old sheet still
  works house by house.
- Each house has a pitched roof and fits the castle's look. The hall was a
  bunker with a walk-on roof.
- No stairs inside: the two old stair bays become barrel space.

**Cons**
- More walking: from the lane mouth to house 4 or 8 is about 55 blocks.
  The hall was one room.
- Golems only sort what you drop in the right house's copper chest. You
  still pre-sort by group, unless the later sorter hub is built.
- Golem-sorted capacity is half that of the hall's chests. The other half is
  manual barrels. If you want everything golem-sorted, use 4 cells per house
  (one per bay, 4 double chests each). That needs a deeper house, or a
  second house per group.
- 2 more plots (8 against 6) and more walls, roof and lighting to build.
- The golem rules are from player reports (RESEARCH). Test one cell first
  before building all 16.

## Open points

- Stone: option B (deep vault) is drawn first, as the likely choice. Option
  A (castle standard) uses the same geometry. Option C from
  `vault_palettes.py` would also work, without code changes.
- The lane order (1-4 left, 5-8 right) is a proposal. You could put the
  groups you use most (stone, timber, earth) nearest the entrance instead.
- The chest rule (nothing solid on a chest) holds in Java and Bedrock;
  this design now follows it everywhere. Golem variants with iron doors
  and hopper-fed copper chests: `GOLEM_VARIANTS.md`.
