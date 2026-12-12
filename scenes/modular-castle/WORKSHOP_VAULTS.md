# Workshop over a golem vault: U (underground) and S (same level)

Three workshops, each with its own golem vault. The vault is the storage quarter's store house for
that kind of goods (see `STORAGE_QUARTER.md`), so each workshop module replaces one store house:

| Variant | Workshop | Vault = store house | Furnaces feed | Colourway |
|---|---|---|---|---|
| `portal` | Nether portal room | 7, Nether, End & Mob Drops | 4 furnaces, cell A | dark |
| `stone` | Stonemason (stonecutters) | 2, Stone & Deepslate | 4 furnaces, cell A | light |
| `ore` | Blacksmith (anvil, smithing, grindstone) | 1, Ores, Copper & Redstone | 4 blast furnaces, cell A | dark |

Each workshop comes in two layouts (USER: "Try both"):

- **U, underground.** One 16 x 16 plot. The vault is a sealed underground section that fills the
  whole plot inside a 1-thick perimeter wall (USER). The workshop stands on top. Hoppers drop items
  down through the floor into the cells' copper input chests.
- **S, same level.** Two plots side by side (32 x 16). The workshop is the front room, and the
  2 golem cells are back rooms behind iron doors. The furnaces and the drop-off barrels feed the
  copper input chests through the cell wall.

Both layouts use the same 2 golem cells per vault: the storage quarter's cell, with the same slot
codes, titles and frame items as `vault_plan.py`. Each cell is closed by an **iron door with a
button on each side**.

- Builder: `workshop_vault_kit.py`. Scene: `workshop_vaults.py`.
- Run: `python -m blockrender scenes/modular-castle/workshop_vaults.py`. This writes the renders and
  prints the checks. It checks that every furnace and drop-off reaches the correct copper chest,
  and it checks the furnace input and fuel, the cell contents, the iron doors and buttons, that
  there are no plain or copper chests outside the cells, the stair headroom, and (U) that the
  perimeter wall and floor slab are sealed. All 6 designs pass.

Sources: **USER** = stated by Derek. **CATALOG** = `catalog.md` or `connections_and_foundations.md`.
**SHEET** = the storage quarter / old vault sheet (`vault_plan.py`, `storage_quarter.py`).
**RESEARCH** = player reports on copper golem and hopper behaviour (check in game).
**ESTIMATE** = a proposal of this module.

## Renders

Files are in `out/` and are named `workshop_vault_<variant>_<U|S>_<view>.png`:

| View | U | S |
|---|---|---|
| `ext` | exterior, front-left; terrain cut away at x 0 to show the buried vault | exterior, front-left |
| `cut` | cutaway at z 4, through the furnace > hopper > copper-chest chain and both iron doors | cutaway at x 19, through the bank, the cell wall and both cells |
| `section` | flat section through the cell wall (z 5), with a ruler | flat section through the furnace at z 11, with a ruler |
| plans | `plan_shop` (workshop level g), `plan_vault` (vault level g-6, every slot code + the slot table) | `plan` (the one level, every slot code + the slot table) |

`workshop_vault_compare.png` shows U and S for all three workshops: exteriors and cutaways.

## Coordinates

- x runs left to right across the front, z runs into the build, and y is relative to **g**, the
  workshop's walking level. z = 0 is the plot's front edge.
- The cells are drawn in the storage quarter's house frame (u across the house front, v from the
  vestibule inward):
  - U uses it unchanged: x = u, z = v.
  - S turns it 90 degrees: x = v + 15, z = 16 - u. The cells run along +x and cell A is at the back.

## Dimensions

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 | USER |
| Floors | 2 thick | USER |
| Storey | 6 rows: slab 2 + 4 clear | CATALOG |
| **U: underground section** | the whole 16 x 16 plot (x 0..15, z 0..15); perimeter wall 1 thick in the edge rows 0 and 15 on all four sides; room inside x 1..14, z 1..14 | USER / CATALOG (connections 9) |
| U: vault levels | floor slab g-8, g-7 (whole plot); walk at g-6, clear g-6..g-3; ceiling = the 2-thick ground slab g-2, g-1 (whole plot) | CATALOG (connections 9) |
| U: openings in the perimeter | none (the reserved slots at local 7..8 stay solid) | CATALOG / ESTIMATE |
| U: access | only the stair inside the workshop; no exterior vault door | ESTIMATE (decided, see below) |
| U: vestibule | x 1..14, z 1..4 (14 x 4) | derived |
| U: cell wall | z 5, with the copper input chests at x 5 (A) and x 10 (B) and the iron doors at x 3 (A) and x 12 (B) | SHEET |
| U: cells | A x 2..6, B x 9..13, both z 6..14; partition x 7..8 (2 thick); lining x 1 and x 14 beside the cells (the outer cell walls are 2 thick) | SHEET / ESTIMATE |
| U: stair | straight, along z 3: foot tread x 13 at g-6 (you step on from x 14), 5 treads climbing -x to x 9 at g-2, landing x 8 at g just inside the front door; opening at g-1 is x 9..10, railed with spruce fence | ESTIMATE |
| U: workshop | stone-brick shell x 1..14, z 2..15 (the store-house footprint); front apron z 0..1; gravel seam strips x 0 and x 15 | CATALOG (front inset 2) / SHEET |
| U: workshop door | front, z 2, x 7..8, at g | CATALOG (door slots at local 7..8) |
| U: site | cut pad: terrace level at g over the whole plot, so there is ground above the entire ceiling; retaining wall 2 high, 3 rows behind the plot | CATALOG (foundations, connections 9) / ESTIMATE |
| **S: footprint** | 2 plots, 32 x 16: building x 1..30, z 2..15; seam strips x 0 and x 31; front apron z 0..1 | ESTIMATE (fit, see below) |
| S: workshop | x 2..19 inside, front door z 2, x 7..8 | CATALOG / ESTIMATE |
| S: cell wall | x 20 (copper chests at z 11 (A) and z 6 (B); iron doors at z 13 (A) and z 4 (B)) | SHEET (turned) |
| S: cells | x 21..29; A z 10..14, B z 3..7, partition z 8..9; ceiling slab g+4, g+5 | SHEET (turned) |
| S: site | level terrace at g; a bank rises 2 per row to the next terrace behind | CATALOG (foundations) / ESTIMATE |
| Walls | 1 thick, stone-brick mix; workshop rows g..g+3 | CATALOG |
| Roof | steep slate gable (deepslate tiles), ridge along x, from g+4, 1 eaves front and back | CATALOG / ESTIMATE |
| Cell | 5 wide (chest column, 3-wide aisle, chest column) x 9 deep; 8 double chests on the floor row; 1 barrel row above each (2 per slot); item frame band at floor+2; 1 copper input chest; 1 golem | SHEET |
| Iron doors | 1 per cell, in the cell wall, with a stone button on each side (polished blackstone in the portal room) at floor+1 | USER (iron doors) / ESTIMATE (buttons) |
| Golem range | about 8 rows up and down, about 32 across | RESEARCH |
| Hoppers | U 22, S 20 per module (5 iron ingots each: U 110, S 100 ingots) | from the checks |

### Why U fills one plot and S needs two

- **U:** the 2 cells and their cell wall take 12 x 10 of the 14 x 14 room. That leaves the
  vestibule (14 x 4) for filling the copper chests and for the stair foot. The workshop sits
  above, on its own storey. Everything fits in one plot.
- **S:** the same cells need 12 x 10 on the workshop's own level. On one plot that leaves a strip
  of about 14 x 3 for the workshop. That strip is too small for the 4 x 5 portal frame, or for a
  furnace bank with a work area in front of it. So S uses two plots side by side: the workshop on
  the left plot and the cells (turned 90 degrees) on the right. It is one building across the
  plot seam.

### U access: stair only, no exterior door (decided)

- The brief allowed an exterior door on the downhill face. I left it out:
  - The user wants each underground section "cleanly isolated".
  - connections 9 allows openings only at the reserved slots.
  - A section reached only from its own building can be sealed or rebuilt on its own.
- The stair stays inside the cell (connections 9: never a stair that crosses a cell edge).
- Because the vault is fully buried, U needs a **cut-pad or crest plot**: there must be ground
  above its whole ceiling.
- On a plinth plot, the same 14 x 14 room can instead be an undercroft inside the plinth, with
  slit windows (connections 9). That was not drawn.

## Hopper chains, row by row

### U (blast furnaces in the blacksmith, furnaces in the other two)

| Row | Furnace bank (x 2..5, z 5) | Drop-off A (x 6, z 5) | Drop-off B (x 10, z 5) |
|---|---|---|---|
| g+2 | input barrel (raw items) | | |
| g+1 | hopper DOWN into the furnace top; fuel barrel behind (z 6) | | |
| g | furnace / blast furnace, front -z, lit; fuel hopper behind (z 6) pointing -z into its back | drop-off barrel | drop-off barrel |
| g-1 (slab top) | hopper line: x 2..4 point +x, x 5 points DOWN | hopper pointing -x into the line | hopper DOWN |
| g-2 (slab) | chute A: hopper DOWN at x 5 | | chute B: hopper DOWN at x 10 |
| g-3 .. g-5 | chute A: 3 hoppers DOWN, in the cell wall | | chute B: 3 hoppers DOWN, in the cell wall |
| g-6 | **copper input chest A** (x 5, z 5) | | **copper input chest B** (x 10, z 5) |

- Path lengths, from the checks: the furnaces are 8, 7, 6 and 5 hoppers from chest A. Drop-off A
  is 6 hoppers from chest A, and drop-off B is 5 from chest B.
- The workshop stands right over the cell wall, so the chutes run inside the wall. The cells never
  see them.

### S

| Row | Furnace bank (x 19, z 8..11) | Fuel (x 19 / x 20) | Drop-off A (x 19, z 12) | Drop-off B (x 19, z 6) |
|---|---|---|---|---|
| g+3 | input barrel | fuel barrel (x 19, z 7) | | |
| g+2 | hopper DOWN into the furnace top | feed hopper (x 19, z 7) pointing +x into the fuel line in the cell wall: x 20, z 7..11, pointing +z (the last one points DOWN) | item frame | item frame |
| g+1 | furnace, front -x (to the workshop), lit | side hoppers in the wall (x 20, z 8..11) pointing -x into the furnace backs | drop-off barrel | drop-off barrel |
| g | output hoppers: z 8..10 point +z along the bank; z 11 points +x through the wall | | hopper pointing -z into the line | hopper pointing +x |
| g (x 20) | **copper input chest A** (z 11), in the cell wall | | -> chest A | **copper input chest B** (z 6) |

- Path lengths: the furnaces are 4, 3, 2 and 1 hoppers from chest A. Drop-off A is 2 hoppers and
  drop-off B is 1.
- The copper chest sits at g, in the cell wall. The player can't reach it from the workshop side,
  because the output hopper is in front of it. The golem takes from the cell side.

### What feeds which cell

| Variant | Furnaces -> cell A | Drop-off A | Drop-off B -> cell B |
|---|---|---|---|
| portal (house 7) | netherrack > nether brick (7.1.2), nether quartz ore > quartz (7.2.1), basalt > smooth basalt (7.1.3) | nether loot from the portal: netherrack, blackstone, quartz, glowstone, soul sand | mob drops and end loot for 7.3 / 7.4 |
| stone (house 2) | cobble > stone (2.1.2), stone > smooth stone (2.1.2), cobbled deepslate > deepslate (2.2.2) | stone bricks from the stonecutters, cobble, deepslate, tuff | granite, diorite, andesite (2.3 / 2.4) |
| ore (house 1) | raw iron > iron (1.1.2), raw gold > gold (1.1.4), raw copper > copper (1.2.3), ancient debris > netherite scrap (1.1.1) | gems and metal blocks | redstone, hoppers, spare raw ore and gold (1.3 / 1.4) |

## Cell contents (SHEET: `vault_plan.py`, frame item in brackets)

- **House 1, Ores, Copper & Redstone** (blacksmith):
  - Cell A, 1.1 Metals & Gems + 1.2 Copper:
    - 1.1.1 Netherite & Amethyst [Ancient Debris]
    - 1.1.2 Iron [Block of Iron]
    - 1.1.3 Diamonds, Emeralds & Lapis [Block of Diamond]
    - 1.1.4 Gold [Block of Gold]
    - 1.2.1 Waxed Copper [Waxed Cut Copper]
    - 1.2.2 Copper Decor [Copper Lantern]
    - 1.2.3 Copper [Block of Copper]
    - 1.2.4 Extra Iron [Raw Iron]
  - Cell B, 1.3 Redstone + 1.4 Overflow:
    - 1.3.1 Redstone Components [Block of Redstone]
    - 1.3.2 Hoppers, Chests & TNT [Hopper]
    - 1.3.3 Extra Redstone [Redstone Dust]
    - 1.3.4 Extra Copper [Raw Copper]
    - 1.4.1 Extra Raw Ore [Raw Gold]
    - 1.4.2 Extra Gold [Gold Ingot]
    - 1.4.3 Open
    - 1.4.4 Open
- **House 2, Stone & Deepslate** (stonemason):
  - Cell A, 2.1 Stone + 2.2 Deepslate:
    - 2.1.1 Cobblestone [Cobblestone]
    - 2.1.2 Stone & Smooth Stone [Stone]
    - 2.1.3 Stone Bricks [Stone Bricks]
    - 2.1.4 Extra Cobblestone [Cobblestone]
    - 2.2.1 Cobbled Deepslate [Cobbled Deepslate]
    - 2.2.2 Deepslate [Polished Deepslate]
    - 2.2.3 Extra Cobbled Deepslate [Cobbled Deepslate]
    - 2.2.4 Tuff, Calcite & Dripstone [Tuff Bricks]
  - Cell B, 2.3 Granite, Diorite & Andesite + 2.4 Overflow (6 double chests):
    - 2.3.1 Granite [Granite]
    - 2.3.2 Andesite [Andesite]
    - 2.3.3 Diorite [Diorite]
    - 2.3.4 Extra Stone [Stone]
    - 2.4.2 Extra Granite, Diorite & Andesite [Andesite]
    - 2.4.4 Open
    - Bay 2.4 was the old stair bay, so its free left wall holds barrels.
- **House 7, Nether, End & Mob Drops** (portal room):
  - Cell A, 7.1 Nether + 7.2 Nether & End:
    - 7.1.1 Netherrack [Netherrack]
    - 7.1.2 Nether Bricks [Nether Bricks]
    - 7.1.3 Blackstone & Basalt [Polished Blackstone Bricks]
    - 7.1.4 Soul Sand & Magma [Soul Sand]
    - 7.2.1 Quartz [Quartz Block]
    - 7.2.2 Glowstone & Obsidian [Glowstone]
    - 7.2.3 End Stone & Purpur [Purpur Pillar]
    - 7.2.4 Chorus & End Loot [Chorus Flower]
  - Cell B, 7.3 Mob Drops + 7.4 Open:
    - 7.3.1 Common Mob Drops [Rotten Flesh]
    - 7.3.2 Rare Mob Drops [Blaze Rod]
    - 7.3.3 Extra Netherrack [Netherrack]
    - 7.3.4 Open
    - 7.4.1 Open
    - 7.4.2 Open
    - 7.4.3 Open
    - 7.4.4 Open

## How they replace storage-quarter houses 1, 2 and 7

- Each module holds exactly the 2 cells of its store house, with the same slot positions in the
  same house frame: the same codes, titles, frame items and copper chest places. In S the house
  frame is turned 90 degrees.
- Build one, and that store house drops out of the quarter. The quarter keeps houses 3 to 6 and 8.
  The lane can close up, or the free plots can take other modules.
- The storage quarter's loft forge (house 1) moves into the blacksmith. The blacksmith's
  4 blast furnaces feed cell A (1.1 + 1.2) in the same way.
- The quarter's 4 plain furnaces (and their output barrel) have no place in the ore module. Their
  work moves to the stonemason and portal-room banks.

## Golem rules kept

- **No plain chests outside the cells**, and no copper chests outside the cell walls. The
  workshops use barrels only, for the input, fuel, drop-off and stock barrels. Golems ignore
  barrels (RESEARCH), and a barrel feeds a hopper just like a chest. The check counts 0 stray
  chests in all 6 designs.
- **9-row vertical rule.**
  - U: the cells are at g-6. Up to g+3 above them there are no chests, and the roof has none.
  - S: the cells are at g, with no chests above them.
  - Nothing in another module may stack golem cells or plain chests within 9 rows of these cells.
    For U, that means the underground level below (g-12) must hold neither.
- **Iron doors.** A golem cannot open an iron door. The buttons are stone (polished blackstone in
  the portal room), not copper, because copper golems press copper buttons (RESEARCH).
- **Solid walls between cells**: a 2-thick partition. In U, every cell is also enclosed by the
  lining and the perimeter wall.

## Exteriors: how the three read differently

| Variant | U and S |
|---|---|
| Portal room | tall window (g+1..g+7) in the left gable with a polished blackstone surround and crying obsidian keystones; blackstone quoins on the workshop storey; the portal glows faintly through it |
| Stonemason | stone-yard lean-to on the front apron (stone-brick wall posts, slab roof) with a yard stonecutter and block piles (cobble, stone, cobbled deepslate, andesite) |
| Blacksmith | smoke hood over the blast furnaces at g+3 and a 2 x 2 cobblestone chimney stack 2 above the ridge |

- Colourways: the portal and the blacksmith use the dark colourway, and the stonemason uses the
  light one. Don't put the two dark ones on neighbouring plots.
- Accent A: corner quoins and the door surround. Accent B: window lintels.

## Open points and estimates to check

- **Golem behaviour** (RESEARCH) needs checking in game:
  - its search range (8 rows vertically, 32 across);
  - that golems ignore barrels;
  - that golems press copper buttons but not stone ones.
- **Horizontal range.** Two neighbouring U sections put cells only 2 blocks apart, through the
  2-thick wall pair. The walls block pathing, but a golem searching 32 across may still try
  targets next door. The storage quarter has the same layout.
- **Furnace speed** (RESEARCH): a hopper moves 2.5 items/s; a furnace makes 0.1 items/s and a blast
  furnace 0.2 items/s. One chute easily carries a bank of 4.
- **U stair:** a straight stair along z 3. Its foot (x 13) sits in front of the button and door of
  cell B, which you reach along z 4. A switchback would free the front row but needs more room.
- **U workshop door** is at the front. With the stair landing just inside, the back wall has
  windows instead of a door. If the uphill side needs a door, put it at x 7..8 on the back wall.
- **S across the plot seam:** the building runs over the seam between its two plots. It is a
  double-plot module like a hall. If modules must stay inside single plots, S doesn't fit, and U
  is the one-plot option.
- **Plinth plots:** U as an undercroft inside a plinth (connections 9) was not drawn.
- Estimates worth checking in game: the stair position, the drop-off places, the fuel-line
  layout in S (the hoppers split fuel between the 4 furnaces), the lean-to size and the chimney
  height.

## Library changes on this branch

- From the storage quarter: `copper_chest`, `copper_golem`, `furnace`, `blast_furnace` and
  `hopper` (the spout `facing` can be `-y` or a side).
- Ours: `obsidian`, `nether_portal`, `stonecutter`, `crying_obsidian`, the `button` shape
  (`stone_button`, `polished_blackstone_button`), lit furnace fronts, item-frame icons and the
  `ladder` / `item_frame` `open=True` option.
