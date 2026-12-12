# Workshop over vault: a two-storey module built into the hill

A new module type for the modular castle. It is one 16 x 16 plot cut into the bank between two
terraces. The **vault** (storage) is on the lower terrace and the **workshop** is on the upper
terrace, directly above it. Furnaces in the workshop hopper their output down through the floor
into the vault's copper chest, where a copper golem sorts it into the vault's chests. All three
variants use the same shell, the same hopper chain and the same storage system. Only the workshop
fittings and the chest contents change:

| Variant | Workshop | Vault | Colourway |
|---|---|---|---|
| `portal` | Nether portal room | Nether materials | dark |
| `stone` | Stonemason | Stone | light |
| `ore` | Blacksmith | Ores and metals | dark |

- Builder: `workshop_vault_kit.py`. Scene: `workshop_vaults.py`.
- Run: `python -m blockrender scenes/modular-castle/workshop_vaults.py`. This also prints the
  checks: every furnace output and the drop-off reach the vault copper chest, the hopper
  directions, the storage counts, and stair headroom.
- Renders (`out/`). Each variant has these files, named `workshop_vault_<variant>_...`:
  - `ext`: the exterior from the lower terrace.
  - `ext_back`: the exterior from the upper terrace.
  - `cut`: a cutaway through the hopper chain and the stair.
  - `section`: a flat section through the furnace row, with a ruler.
  - `plan_shop`: plan of the workshop level.
  - `plan_vault`: plan of the vault level.

  `workshop_vault_compare.png` shows the three exteriors and cutaways side by side.
- New library blocks (generic): `furnace`, `blast_furnace`, `stonecutter`, `obsidian`,
  `nether_portal`, `copper_chest` and `copper_golem` (a small figure, about 1 block tall).

Sources: **USER** means stated by the user. **CATALOG** means from `catalog.md` or the connection
rules (`connections_and_foundations.md`). **ESTIMATE** is a proposal made for this module.

## Coordinates

- Plot-local coordinates. x 0..15 runs across the downhill front, left to right. z 0..15 runs into
  the hill (z 0 is the lower-terrace edge, z 15 the upper-terrace edge). y is relative to g, the
  workshop's walking level = the upper terrace.
- Inside the building, (ix, iz) count from the first interior block: x = 3 + ix, z = 3 + iz, with
  ix and iz from 0 to 9. iz 0 is the front (downhill).

## Dimensions

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 | USER |
| Floors | 2 thick everywhere | USER |
| Storey | 6 rows: slab 2 + 4 clear; storey k walks at g + 6k | CATALOG |
| Terrace step | 6 (one storey): lower terrace at g-6, upper terrace at g | CATALOG |
| Inset on open faces | 2 rows (front and both sides): apron in front, banked earth at the sides | CATALOG (connections 1) |
| Building footprint | 12 x 12, x 2..13, z 2..13 | ESTIMATE |
| Back rows | z 14..15 = upper-terrace gravel path along the back wall | ESTIMATE |
| Vault floor slab | g-8, g-7 (smooth-stone top) | CATALOG (2-thick) |
| Vault clear rows | g-6 .. g-3 (walk at g-6 = lower terrace) | CATALOG |
| Workshop floor slab | g-2 (stone bricks), g-1 (spruce planks) | CATALOG (2-thick) / ESTIMATE (materials) |
| Workshop clear rows | g .. g+3 (walk at g = upper terrace) | CATALOG |
| Walls | 1 thick, stone-brick mix, g-6 .. g+3 | CATALOG (materials) / ESTIMATE |
| Base course | cobblestone at g-6 | CATALOG |
| Roof | steep slate gable (2 rows per step), ridge along x, gables on the side walls, 1 eaves overhang front and back; from g+4, ridge row g+15 | CATALOG (deepslate-tile roofs) / ESTIMATE |
| Tie beams | dark oak logs at g+4, x 5 and x 10, carrying the workshop lanterns | ESTIMATE |
| Vault door | front wall z 2, x 7..8, g-6..g-5, dark oak, chiseled lintel g-4 | CATALOG (door slot local 7-8; lintel at floor+2) |
| Workshop door | back wall z 13, x 7..8, g..g+1, chiseled lintel g+2 | CATALOG |
| Windows | 2 rows at floor+1, +2. Vault: front x 4, 11. Workshop: front x 4, 6, 9, 11; back x 4, 11; sides z 6, 9 | CATALOG (rows) / ESTIMATE (positions) |
| Furnace bank | 4 furnaces (stone variants) or 4 blast furnaces (ore), ix 6..9 (x 9..12), iz 2 (z 5), on the workshop floor, fronts facing the front aisle | ESTIMATE |
| Front aisle | iz 0..1 (z 3..4), under the front windows | ESTIMATE |
| Hopper chain | see below: 17 hoppers per module | ESTIMATE |
| Stair | straight, 5 treads, x 3 (ix 0), climbing +z from z 7 (g-5) to z 11 (g-1); landing z 12 at g | CATALOG (6 rises = 1 storey) / ESTIMATE |
| Stair door | dark oak at the stair foot, x 3, z 6, g-6 | ESTIMATE |
| Vault chests | 10 double chests, 2 high (g-6, g-5): 4 on the back wall (z 12, x 5..12), 1 on the right wall (x 12, z 9..10) | USER (max 10, 2 high OK) / ESTIMATE (layout) |
| Vault copper chest | x 12, z 5, g-6, under the chute | USER (1 copper chest) / ESTIMATE (place) |
| Golem | 1 copper golem | USER |
| Overflow barrels | 2 x 2 at x 3..4, z 3, g-6..g-5 | ESTIMATE |

Scene placement only: g = 10.

## Siting on the hill

- The plot sits where the hill steps down one terrace (6 rows). The front (z 0) faces the lower
  terrace and the back (z 15) faces the upper terrace.
- **Front (downhill).** The vault's front wall stands 2 rows in, as the connection rules ask for
  an open face. The 2 rows in front are a cobblestone apron at g-6, so the ground door opens
  straight onto the lower terrace.
- **Sides.** The ground rises along the side walls from g-6 at the front to g at the back. The
  side walls of the vault are buried more and more toward the back, and the workshop's side walls
  stand clear of the ground. The 2-row margins at the sides are left as a grass bank (no
  retaining wall).
- **Back (uphill).** The earth is banked up to g against the back wall, so the vault is fully
  buried there. Plot rows z 14..15 are a gravel path on the upper terrace, and the workshop door
  opens onto it. From the upper terrace the module reads as a one-storey workshop under a tall
  slate roof.
- The building stays inside its plot. Only the eaves reach into the margin rows: z 1 at the front
  and z 14 at the back.

## Level scheme

| Rows (relative to g) | What |
|---|---|
| g+4 .. g+15 | slate gable roof, open inside, tie beams at g+4 |
| g .. g+3 | workshop (4 clear), walk at g = upper terrace |
| g-1 | workshop floor (spruce planks), the hopper line runs in this row |
| g-2 | floor slab (stone bricks), first chute hopper |
| g-6 .. g-3 | vault (4 clear), walk at g-6 = lower terrace |
| g-8, g-7 | vault floor slab |

## The hopper chain (furnaces hoppering into chests)

Each furnace column, top to bottom (front view in `_section`, 3D in `_cut`):

1. **Input barrel** at g+2, on
2. an **input hopper** at g+1 pointing DOWN into the furnace top. A hopper into the top fills
   the input slot.
3. **Furnace / blast furnace** at g, front facing the front aisle (-z), lit.
4. **Fuel.** A fuel hopper behind the furnace (iz 3, g) points -z into the furnace's back. A
   hopper into a side or the back fills the fuel slot. A fuel barrel sits on top of it at g+1, and
   you fill it from the room behind the bank.
5. **Hopper line** in the top slab row (g-1), under the furnaces. Each hopper pulls the output
   from the furnace above it. The hoppers at ix 5..8 point +x and pass items along. The last one
   (ix 9) points DOWN.
6. **Chute.** 4 hoppers pointing DOWN, at g-2 (slab), g-3, g-4 and g-5 (in the vault, in the
   corner by the right wall).
7. **Vault copper chest** at g-6. This is the golem's input.

- A **drop-off copper chest** sits on the workshop floor at ix 5, on the first hopper of the line.
  Anything put in it (loot, raw blocks) runs down the same line to the vault copper chest. In the
  portal variant it is the "drop off by the portal" chest, 1 block from the portal frame. The other
  two variants have it too, for raw stone or ore you bring home.
- **Path lengths** (from the checks): the drop-off is 9 hoppers from the vault chest, and the
  furnaces are 8, 7, 6 and 5. One hopper moves 2.5 items/s. A furnace makes 0.1 item/s and a blast
  furnace 0.2 item/s, so the line is never the bottleneck.
- **Hopper count per module:** 4 input + 4 fuel + 5 line + 4 chute = 17 (85 iron ingots).
- **Nothing in the workshop is a plain chest.** The input and fuel containers are **barrels**.
  The golem searches about 8 rows up and the workshop floor is only 6 above the vault floor, so a
  plain chest up there could become a golem target. Golems ignore barrels, and a barrel feeds a
  hopper exactly like a chest. If you prefer chests on top of the furnaces (they look nicer), they
  work the same. See open points.
- **Two-stage smelting** (cobble > stone > smooth stone) is not automatic. A furnace's output goes
  to the vault, so smooth stone is a second pass: take stone from the vault and put it into an
  input barrel. That is why the stonemason labels 2 furnaces for cobble and 2 for stone.

## Workshop and vault contents per variant

The chest numbers follow `_plan_vault`:

- Chests 1-8 are on the back wall, left to right. Each double chest has a lower and an upper
  chest, so 1-2 is the first double chest, 3-4 the second, and so on.
- Chests 9-10 are on the right wall (9 lower, 10 upper).

### 1. Portal room over the nether vault (dark colourway)

**Workshop**

- **Nether portal** in the bank row: a minimum 4 x 5 obsidian frame at ix 1..4, iz 2 (x 4..7,
  z 5). The bottom frame row sits in the floor slab (g-1) and the top row is at g+3. The portal
  sheet is 2 x 3, g..g+2.
  - You can walk through between the front aisle and the room.
  - Polished blackstone bricks are set into the floor as thresholds on both sides.
- **Drop-off copper chest** right of the frame. Nether loot goes straight down to the vault.
- **Smithing table** for netherite upgrades, a crafting table and a 2-high barrel stack on the
  right wall.
- An armour stand, and a polished-blackstone bench against the back wall.
- **Furnaces** (4):
  - ancient debris > netherite scrap
  - nether gold or quartz ore
  - netherrack > nether brick
  - basalt > smooth basalt

**Vault chests**

| # | Contents |
|---|---|
| 1 | netherrack + nether bricks |
| 2 | blackstone family (+ gilded) |
| 3 | basalt + smooth basalt |
| 4 | soul sand + soul soil |
| 5 | nether quartz (+ quartz blocks) |
| 6 | glowstone (dust + blocks) |
| 7 | magma blocks + magma cream |
| 8 | nether wart (+ wart blocks, shroomlight) |
| 9 | crimson + warped stems and planks |
| 10 | ancient debris, netherite scrap / ingots, gold nuggets |

### 2. Stonemason over the stone vault (light colourway)

**Workshop**

- **2 stonecutters** with a crafting table between them on the right wall, and a 2-high stock
  barrel stack.
- A cutting bench of stone-brick slabs in the middle of the room.
- 2 stock barrels by the stair.
- **Furnaces** (4):
  - 2 for cobble > stone
  - 2 for stone > smooth stone
  - also cobbled deepslate > deepslate and clay > bricks

**Vault chests**

| # | Contents |
|---|---|
| 1 | cobblestone |
| 2 | stone |
| 3 | smooth stone |
| 4 | deepslate + cobbled deepslate |
| 5 | granite (+ polished) |
| 6 | diorite (+ polished) |
| 7 | andesite (+ polished) |
| 8 | tuff (+ polished, bricks) |
| 9 | calcite |
| 10 | bricks (+ clay) |

### 3. Blacksmith over the ore vault (dark colourway)

**Workshop**

- **Anvil, smithing table, grindstone and crafting table** on the right wall.
- A water cauldron as the quench tub.
- An armour stand and a barrel by the stair.
- **4 blast furnaces.** They smelt raw iron, gold and copper into ingots at twice the speed of a
  furnace. Ingots go to the vault.

**Vault chests**

| # | Contents |
|---|---|
| 1 | raw iron (+ blocks) |
| 2 | iron ingots (+ blocks, nuggets) |
| 3 | raw gold (+ blocks) |
| 4 | gold ingots (+ blocks, nuggets) |
| 5 | raw copper (+ blocks) |
| 6 | copper ingots (+ blocks) |
| 7 | coal + charcoal |
| 8 | diamonds + emeralds |
| 9 | redstone |
| 10 | lapis lazuli |

Quartz stays in the nether vault.

## Style and colourways

- Materials are exactly the catalog list:
  - **Body:** stone bricks mixed about 70 / 18 / 12 with cracked and mossy stone bricks.
  - **Base:** cobblestone (base course and apron).
  - **Trim:** chiseled stone-brick lintels and stone-brick stairs.
  - **Roof:** deepslate tiles.
  - **Doors and windows:** dark oak doors, glass panes.
  - **Extra:** the nether decoration in the portal room (obsidian, polished blackstone).
- **Accent placement for this style** differs from the other styles:
  - **Primary (A):**
    - the **floor band** on the workshop floor slab: 2 rows (g-2, g-1) in polished diorite, or
      1 row (g-1) in deepslate bricks, as connections 2 asks;
    - the **door surrounds** (jambs and head) of both doors.
  - **Secondary (B):** the **window lintels** at floor+3 on both storeys.
- Colourways: portal = dark, stone = light, ore = dark. With three modules and two colourways,
  two must share. The portal and ore modules are both dark, so do not put them on neighbouring
  plots; put the stonemason between them. From outside, the three variants differ only in
  colourway. The workshop is what tells them apart.

## How it fits the split vault and the golem system

- Each module is one **golem cell**: 1 copper chest as the input, 10 target double chests (the
  maximum the brief allows), 1 golem, all on one level in a walled room 10 x 10.
  - The chests span 8 x 8 blocks and are at most 1 row above the floor, inside the golem's limits
    (about 32 across and 8 up).
  - 10 chests is right at the "about 10 chests per trip" habit.
- **The golem stays in the vault.**
  - The vault ground door is a dark oak door.
  - The stair has a door at its foot (ESTIMATE: golems do not open wooden doors; if one gets out,
    swap to iron doors with buttons, as the storage-quarter design says).
  - No golem cell is stacked above another. The workshop above has no plain chests, only barrels
    and copper chests that the hoppers keep empty.
- **The copper chest is reachable from both levels.**
  - From the vault: walk in from the lower terrace and drop items into the copper chest by the
    right wall.
  - From the workshop: put items into the drop-off copper chest, or into any furnace input
    barrel. Everything ends in the same copper chest.
- These modules are the material groups that need **processing**: nether, stone and ores. The
  other groups of the split vault (timber, earth, colours, farming, travel and so on) stay in the
  plain store houses. In the storage quarter's mapping:
  - this ore vault takes over the "Ores, Copper & Redstone" metals and gems;
  - the stone vault takes over "Stone & Deepslate";
  - the nether vault takes over the nether part of "Nether, End & Mob Drops".
- Overflow: 4 barrels in the vault's front-left corner for manual overflow. The golem ignores
  them. An "Open" slot is not needed: the golem fills an empty chest with a new item, so leave
  one of the 10 empty if you want that.

## Open points and estimates to check

- **Chest stacking in Bedrock.** Double chests stacked 2 high must open with a chest on top. That
  is true in Bedrock (the old vault relied on it) but not in Java.
- **Golem behaviour** comes from player reports (RESEARCH, as in the storage-quarter notes):
  - the 8-row vertical range;
  - the habit of checking about 10 chests per trip;
  - whether golems open doors;
  - whether a golem keeps trying to reach the workshop drop-off copper chest. It sits 6 rows up.
    The hoppers empty it within a second, but if golems wander to the stair door, swap the
    drop-off to a barrel; it does the same job.

  Test one vault before building three.
- **Input barrels vs chests.** Barrels were drawn on top of the furnaces to keep plain chests out
  of the golem's 8-row range. Chests work the same if you prefer them.
- **Footprint.** The building is 12 x 12, inset 2 on the front and sides. At the back it stops 2
  rows short of the plot edge (the gravel path) instead of standing in the edge row. If the upper
  terrace has a neighbour on the same datum, the building could grow to z 15 with no back inset.
- **Roof.** The steep gable over 12 deep is tall (ridge at g+15). A walk-on roof at g+6 (the
  wall-walk level) is the alternative. It would be lower and would join a curtain walk, but it
  would read as a bunker.
- **Front eaves.** The front eaves hide most of the workshop's front wall from below. You see the
  vault front, the floor band and the roof. Drop the eaves at the front if you want the workshop
  windows to show.
- **Fuel** is loaded by hand into 4 fuel barrels. A shared fuel line (one barrel feeding a hopper
  run behind the bank) is possible, but it needs one more row.
- **Stair door at the foot** closes off the stair. A door at the top would also work, but it
  would sit in the workshop.
- **Chest assignments** are proposals. Swap any group in the `chests` lists in
  `workshop_vault_kit.VARIANTS`.
- **Ground slope** at the sides is a smooth bank from g-6 to g (ESTIMATE). On the real hill,
  measure the rise and drop as the foundation table describes.
