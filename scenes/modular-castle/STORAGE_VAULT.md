# Storage vault: the old vault layout, rebuilt for the modular castle

The user's old vault had a layout sheet (8 isles, slot codes, frame items,
isle colours and accent stairs). This module reuses that layout completely:
every isle, bay, slot, code, title, frame item and stair bay. Only the stone
and the block-level dimensions are new. The sheet has no block sizes, so
every dimension here is a proposal (ESTIMATE) unless it is marked USER,
CATALOG or SHEET.

- Scene: `storage_vault.py` (geometry and views). Stone options:
  `vault_palettes.py`. Layout data: `vault_plan.py` (transcribed from the
  sheet's PLAN data).
- Run: `python -m blockrender scenes/modular-castle/storage_vault.py`
- Furnace bank builder (shared with the storage quarter): `furnace_bank.py`.
- Renders (`out/`): `storage_vault_A_cut`, `_B_cut`, `_C_cut` (cutaways),
  `_compare` (A/B/C side by side), `_plan_sheet` (plan with every slot code
  plus the slot table), `_section_side` (chest stacking and levels),
  `_section_front` (the accent lintels over the back-row entrances),
  `_furnace_bank` (section through the rooftop forge and its hopper drop).

## Footprint: 2 x 3 plots (32 x 48), not 2 x 2

The brief asked for 2 x 2 (32 x 32) if possible. It does not fit. One row
of isles is 4 bays x 2 slots x 2 blocks = 16 chest blocks deep before any
bay dividers. Two rows facing each other are 32 deep with no hall and no
walls. So the vault takes **2 plots across (x) x 3 plots deep (z)**. The
width fills 32 exactly (4 isles, 3 partitions, 2 walls, 2 margin rows). The
depth leaves room for 1-block bay dividers and a 4-wide hall. The
connection rules only name 16x32 and 32x32 multi-plot modules, so this is
a new 32x48 special module. The rules for those still apply: no internal
seams, one datum, and door slots at local 7-8 of each 16-block edge
segment.

## Dimensions

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 | USER |
| Footprint | 2 x 3 plots = 32 (x) x 48 (z) | ESTIMATE (see above) |
| Foundation margin | 2 rows on every side (apron or banked earth) | CATALOG (connections 1) |
| Outer walls | 1 thick, at x 2 and 29, z 2 and 45 | ESTIMATE |
| Storey | floor slab 2 (g-2, g-1), 4 clear (g..g+3), roof slab 2 (g+4, g+5) | USER (2-thick floors) + CATALOG |
| Roof | flat walk-on roof, surface g+6, 1-row parapet | ESTIMATE |
| Isles | 8, in 2 rows of 4 across a hall | SHEET |
| Isle width | 5 = chest 1 + aisle 3 + chest 1 | ESTIMATE (brief) |
| Aisle | 3 | ESTIMATE (brief) |
| Partition between isles | 2 thick, full height | ESTIMATE (fills the 32 width) |
| Bays per isle | 4 (bay 1 at the hall) | SHEET |
| Slots per bay | 4: 2 per wall (sec 1, 3 left; 2, 4 right) | SHEET |
| Slot | 1 Bedrock double chest (2 wide), stacked 2 high = 2 double chests | ESTIMATE (brief) |
| Bay length | 4 (2 slots x 2) | derived |
| Bay divider | 1-block frame pilaster, g..g+2 | ESTIMATE |
| Isle depth | 19 = 4 bays x 4 + 3 dividers | derived |
| Hall | 4 wide (z 22..25), 28 long | ESTIMATE (brief: 3-5) |
| Chest rows | g and g+1 | ESTIMATE |
| Frame band | g+2, frame material, recessed into the wall behind the chest columns; the cell over each top chest is air; 1 item frame per slot, on the band | ESTIMATE (RULE: nothing solid on a chest) |
| Cornice | g+3, trim material | ESTIMATE |
| Accent lintel | 3 upside-down accent stairs over each isle entrance, g+3 | SHEET (accent) / ESTIMATE (placement) |
| Entrance | 2-wide dark oak door, left end of the hall, x 2, z 23..24 | CATALOG (door slot local 7-8 of the middle segment) |
| Lights | hanging lanterns: 2 per aisle (over the dividers of bays 1/2 and 3/4), 4 in the hall | ESTIMATE |

Scene placement only: the vault floor is at g = 2 and the module corner is
at (0, 0).

## Siting (proposal)

The vault is a "lower terrace" building on the hill. Its floor is at datum g.
The back (+z) and right (+x) sides are banked with earth up to the roof, so
the walk-on roof (g+6) is level with the upper terrace. This follows the
connections rule that terraces step by whole storeys. The front and left
sides are open, with an apron at floor level, and the entrance is at the
left end of the hall. The right end of the hall is in the hill. It has
drop-off barrels for unsorted loot (proposal) and no door.

## How the sheet maps to blocks

Coordinates are local to the module: x 0..31 left to right, z 0..47 from
the front (downhill) to the back.

- **Rows.** The back row is isles 8 7 6 5 (left to right), at z 26..44.
  The front row is isles 4 3 2 1 (left to right), at z 3..21. Both rows
  match the sheet.
- **Isle x ranges** (left chest column .. right chest column). Isles 8 and
  4: x 3..7. Isles 7 and 3: x 10..14. Isles 6 and 2: x 17..21. Isles 5
  and 1: x 24..28. The aisle is the 3 blocks between the two chest
  columns. The partitions are at x 8..9, 15..16 and 22..23.
- **Bays.** Bay 1 is next to the hall and bay 4 is furthest in.

  | Bay | Back row z | Front row z | Divider after it (back / front) |
  |---|---|---|---|
  | 1 | 26..29 | 21..18 | 30 / 17 |
  | 2 | 31..34 | 16..13 | 35 / 12 |
  | 3 | 36..39 | 11..8 | 40 / 7 |
  | 4 | 41..44 | 6..3 | (back / front wall) |

- **Slots.** In each bay, sec 1 and sec 2 take the first 2 blocks (nearer
  the hall) and sec 3 and sec 4 take the last 2. For example, slot 1.1.1
  is the left column of isle 1 (x 24), z 21..20, with chests at y g and
  g+1. Slot 8.2.4 is the right column of isle 8 (x 7), z 33..34.
- **Left / right.** L (sec 1, 3) is always the **sheet's left column**,
  which is the plan-left wall (lower x) in both rows. That keeps the plan
  looking exactly like the sheet. On the sheet the front row is drawn the
  same way up as the back row, with its entrance at the bottom, away from
  the hall. Here the front row is **mirrored about the hall**, so every
  entrance opens onto the hall and bay 1 is next to the hall. As a result,
  when you walk into a front-row isle from the hall, the sheet's L wall is
  on your **right hand**. In the back row it is on your left. The other
  way to do it is to rotate the front row by 180 degrees, which keeps L on
  your left everywhere. That moves the two stair bays apart (one at x 10,
  one at x 21) and the plan no longer matches the sheet, so it was not
  used. Tell me if you prefer it.
- **Item frames.** Each slot has one frame, on the recessed frame band
  (g+2), hanging in the air cell directly above the slot's first top chest. It holds the sheet's frame item. "Open" slots
  have no frame item on the sheet, so they get no frame: 97 frames for 124
  slots.
- **Accent markers.** Each isle has its sheet accent stair as an
  upside-down lintel over its entrance: 1 waxed cut copper, 2 deepslate
  tile, 3 cherry, 4 sulfur brick, 5 prismarine brick, 6 lime concrete,
  7 red nether brick, 8 purple concrete. The plan sheet uses the sheet's
  diorite-theme isle colours for the isle outlines and badges.

## Stair bays

The sheet has two bays with only 2 slots. The stair takes the missing wall:

- **2.4** (Overflow) has sec 2 and 4, so the stair is on its L wall: x 17, z 3..6.
- **3.4** (Nether Woods) has sec 1 and 3, so the stair is on its R wall: x 14, z 3..6.

These two bays are side by side across the 3|2 partition. That is how the
sheet draws them too. Together with that partition they make one 4 x 4
stair well (x 14..17, z 3..6) against the front wall. The stairs go **up
to the walk-on roof**, the upper terrace at g+6. A flight of 4 treads runs
along the front wall (z 3, rising +x). A 5th tread turns into the well
(x 17, z 4). You step out through a 3-cell opening in the roof slab, which
has a wall rail round it. The rest of the well is an open landing that you
can reach from both isle 2 and isle 3. A stair down to a future lower vault
would fit the same well if you prefer that.

## Stone options

The geometry is the same for all three options. Only the role palette in
`vault_palettes.py` changes.

| Role | A Castle standard | B Deep vault | C Diorite hall |
|---|---|---|---|
| Walls, partitions | stone bricks | deepslate bricks | polished diorite |
| Wall base (floor row) | deepslate bricks | deepslate tiles | calcite |
| Isle frames (jambs, dividers, band) | polished diorite | polished diorite | deepslate bricks |
| Trim (cornice, door surround) | deepslate bricks | deepslate tiles | deepslate bricks |
| Floor | polished andesite | polished deepslate | stone bricks |
| Floor lines (hall border, bay lines) | deepslate bricks | polished diorite | deepslate bricks |
| Hall inlay | polished diorite | polished diorite | polished diorite |
| Floor / roof slabs | stone bricks (catalog) | stone bricks | stone bricks |

## Chest count

| | Count |
|---|---|
| Slots | 124 (8 isles x 16 = 128, minus 4 at the two stair bays) |
| Per slot | 2 double chests = 4 chest blocks (2 wide x 2 high) |
| Double chests | 248 |
| Chest blocks | 496 |
| Capacity | 248 x 54 = 13,392 stacks |
| Item frames | 97 (the 27 "Open" slots have none) |
| Overflow / Open slots | as on the sheet (see the slot table on the plan sheet) |

## Rooftop forge (furnace bank)

A bank of 4 blast furnaces and 4 furnaces whose output runs by hopper
straight into a chest in the vault. All numbers are ESTIMATE.

**Why on the roof.** The hall has no free wall: both long sides are isle
entrances and partition ends, the left end has the door, and the right end
is only 4 cells wide between the chest columns of isles 1 and 5. The storey
is 4 clear rows, and a bank with an input chest, an input line, down
hoppers and furnaces needs all 4 of them. Its output line then has to sit
in the floor, so the collection chest would have to be sunk into the floor
too. On the walk-on roof the bank gets a full 8 furnaces with automatic fuel.
The output line runs in the top row of the roof slab, and gravity does the
rest: a hopper drop goes down through the slab into a normal chest on the
hall floor. Nothing inside the vault moved. The footprint is still 32 x 48.
The roof is the upper terrace (the stair in bays 3.4 + 2.4 comes up onto
it), so the forge is an open-air forge yard on that terrace. This matches
the idea of workshops standing over storage.

**Where.** The furnaces stand along the right-hand (hill-side) parapet at
x 27, z 23..30, facing -x, so you work at them from x 26 and below. The
fuel row is behind them at x 28. The blast furnaces are at z 30..27 and
the furnaces at z 26..23. The drop and the collection chest are in the hall
corner at x 28, z 22, at the mouth of isle 1 (Ores, Copper & Redstone),
next to the drop-off barrels.

**Hopper route.**

1. Input: each group has its own input chest at g+9, on top of its first
   furnace's input line. Ores go in the blast-furnace chest (z 30).
   Sand, cobble, logs and the like go in the furnace chest (z 26).
2. Each input line runs at g+8 along the row (-z), and its last hopper
   points down. A down hopper at g+7 over each furnace pulls from the line
   hopper above it and feeds the furnace from the top.
3. Fuel: the fuel chest (g+8, behind z 30) feeds a fuel line at g+7
   behind the furnaces. A side hopper at g+6 behind each furnace pulls from
   it and feeds the fuel slot. Use coal or charcoal blocks. Lava buckets
   also work, and the empty buckets come out with the output.
4. Output: a hopper under each furnace, at g+5 (the top row of the roof
   slab), pulls the finished items. The line runs -z under all 8 furnaces
   to z 22. A hand-over hopper there points +x into the drop.
5. Drop: hoppers at x 28, z 22, from g+5 down to g+1, all pointing down,
   end in the **collection chest** at (28, g, 22) in the hall.

Both groups share the output line, so everything ends up in one chest. Sort
it into isle 1 (ingots) and the other isles by hand. In Bedrock the chest
opens with the hopper above it. It is a single chest: place it after slot
1.1.2's double chest next to it, so it does not join that one.

| Name | Value | Source |
|---|---|---|
| Furnaces | 4 blast furnaces + 4 furnaces in one row, 8 long | ESTIMATE (brief) |
| Row | x 27, z 23..30, on the roof surface (g+6), facing -x | ESTIMATE |
| Fuel row | x 28 behind the furnaces: side hoppers g+6, fuel line g+7, fuel chest g+8 | ESTIMATE |
| Input | per group: down hoppers g+7, input line g+8, input chest g+9 | ESTIMATE |
| Output line | g+5, in the top row of the roof slab, under the furnaces | ESTIMATE |
| Drop | hand-over hopper (27, g+5, 22) + 5 hoppers at x 28, g+5..g+1 | ESTIMATE |
| Collection chest | single chest at (28, g, 22), hall corner at isle 1 | ESTIMATE |
| Bank size | 2 x 8 blocks, 4 rows above the roof (g+6..g+9), + 1 row in the slab | derived |
| Lights | 2 lanterns at the ends of the row | ESTIMATE |

| Count | |
|---|---|
| Blast furnaces / furnaces | 4 / 4 |
| Hoppers | 46: 8 down, 8 input line, 8 side (fuel), 8 fuel line, 8 output, 1 hand-over, 5 drop |
| Chests | 4: 2 input, 1 fuel, 1 collection |

The same bank is used by the storage quarter (`furnace_bank.py`). A sibling
design (workshops over their material vaults, e.g. a blacksmith over an ore
vault) may replace this forge later.

## Notes and open points

- **Chest rule (confirmed, Java and Bedrock): a chest does not open with a
  solid opaque block directly on top.** Barrels and full stone blocks count
  as solid. Fine on top of a chest: another chest, glass, a stair, a slab, a
  hopper or air. Item frames on a wall behind are fine. The first version
  of this vault had the frame band (a full block) directly on the top
  chest, so the top chests could not be opened. Fix: the band is now
  **recessed** into the wall behind the chest columns (frame material in
  the wall face at g+2), and the cell over each top chest at g+2 is air.
  The item frame hangs on the recessed band, right above its chest. The
  bay-divider pilasters and the cornice (g+3) are unchanged; the cornice is
  not directly on a chest. Chest on chest (2 high) is allowed. The
  collection chest of the forge has a hopper on top, which is also fine.
- Sulfur bricks are a modded or new block. They are drawn as a mustard-
  yellow brick. Lime and purple concrete stairs are drawn as flat concrete
  stairs.
- Rooms outside the vault on the sheet (Enchanting Building, Brewing
  Building, Weapons & Tools Room, Food Building) are not part of this
  module.
- Every size is an estimate. The ones most worth checking are the aisle
  (3), the hall (4), the 2-high stacking and the 1-block bay dividers. The
  dividers are what push the depth to 19 per row. Without them a row is 16
  deep and the hall could be 10 wide.
