# Workshop over a golem vault: U (underground) and S (same level)

Three workshops, each with its own golem vault. The vault is the storage quarter's store house for
that kind of goods (see `STORAGE_QUARTER.md`), so each workshop module replaces one store house:

| Variant | Workshop | Vault = store house | Furnace bank feeds | Colourway |
|---|---|---|---|---|
| `portal` | Nether portal room | 7, Nether, End & Mob Drops | U: bay 7.1 Nether (H1); S: copper chest A | dark |
| `stone` | Stonemason (stonecutters) | 2, Stone & Deepslate | U: bay 2.1 Stone (H1); S: copper chest A | light |
| `ore` | Blacksmith (anvil, smithing, grindstone) | 1, Ores, Copper & Redstone | U: bay 1.1 Metals & Gems (H1); S: copper chest A | dark |

Each workshop comes in two layouts:

- **U, underground (one plot).** The vault is the castle's **golem cellar model**, chosen in the
  storage-vault thread (USER: 3 high with spacers): **one room, chests 3 high with
  spacers**. The workshop stands on top and is that model's **drop room**.
- **S, same level (two plots, 32 x 16).** The workshop is the front (left) part and one golem room
  is the back (right) part. S keeps its own room (see "S: why the cellar model does not fit").

## U: the shared cellar model

The cellar is not described again here. It is `golem_house.u1_cellar(w, P, n, info, high=3,
spacer=True)` in `golem_house.py`, and every rule, dimension and source is in
**`GOLEM_VARIANTS.md`, section "Model one room"**. In short:

- The cellar fills the whole 16 x 16 plot inside a 1-thick perimeter wall (USER). Walk g-6, 4
  clear rows, 2-thick slabs. The wall and the slab under the chest runs go down to g-9.
- One iron door (x 1, z 13) from a small stair vestibule in the back-left corner. The stair has
  treads at x 2..6 along z 14 and a landing at x 7, z 14 at g.
- Each wall holds one bay as a straight run: 1 = left, 2 = front, 3 = right, 4 = back. Corners are
  solid L-pillars, and full-block (non-stair) spacer pillars stand between the chest columns.
- Chests sit 3 high (g-7, g-6, g-5) over a 1-wide sunken strip (walk g-7). There is a stair at
  each end of the strip.
- golem_house's model has 4 copper chests (H1..H4), one per bay. The workshop vaults follow the
  greymantle vault rule instead (USER, Jan 2027: one copper chest a vault, in the golem room inside
  the iron door, at the foot of a standard chest column, fed from behind): `u_copper_column` takes
  the model's 4 copper chests, columns, golems and deposits 2..4 out and fits ONE copper chest H1 at
  the foot of bay 1's back column (x 1, z 9..10, the sunk row g-7), its golems G1 and G2 on the
  strip in front (x 2, z 10 and z 9). Its hopper line (`U_COPPER_COLUMN`) starts at bay 1's old column top (x 2,
  z 13, g-1), where the bank's hand-over and deposit barrel 1 already feed, drops into the ceiling
  slab (g-2), runs along it to z 10, then x 1 and the ring (x 0) and down the ring behind the
  column into the chest's back: 12 hoppers. The castlekit stonemason form builds the same
  (`styles/greymantle.json` `copper_column`).
- **The busy-vault rule** (USER, Jan 2027): a really busy vault, with a lot of turnaround, gets a
  second copper golem at the SAME copper chest, so the chest isn't constantly full; every other
  vault keeps one golem (most do little, and that's fine). Every U store house is busy: its
  furnace bank and deposit barrel feed the one copper chest all the time (the stonemason's
  stone, the ore smelter, the portal room's nether loads), so all three variants have 2 golems:
  `U_COPPER_COLUMN` `golems=2`, the Mason word `golems: 2` on the stonemason's `copper column`,
  and `copper_column.golems` in `styles/greymantle.json`. G2 stands on the strip in front of the
  chest's other cell (x 2, z 9). The S (same-level) vault is unchanged.
- **The golem bay** (USER, Jan 2027): a vault starts 2 high; a column's third row (g-5) is a later
  expansion (and 2 over G1's feet in the strip). G1 prefers the 10 double chests it walks to first
  in the two starting rows (`copper_column.golem_bay`): bay 1's two near columns (walk and sunk rows) and the spine's
  nearest faces. `U_HOLDING` puts each variant's main goods there, the furnace bank's output first,
  each chest's goods in its frame (a labelled item frame): stone 2.1.1 Stone (furn.), 2.1.8
  Cobblestone, 2.1.3 Smooth Stone, 2.in.5 Stone Bricks, 2.in.6 Granite, 2.in.1 Andesite, 2.in.2
  Diorite, 2.1.9 Cobbled Deepslate, 2.1.5 Deepslate (furn.), 2.in.7 Polished Deepslate; ore Iron,
  Raw Ore, Gold, Diamonds, Emeralds & Lapis, Redstone, Coal, Netherite, Cu ingots, Copper Blocks;
  portal Nether Bricks, Basalt, Netherrack, Soul Sand, Glowstone, Magma, Nether Wart, Blackstone,
  Quartz (furn.), Piglin Gold. The third rows and the far runs (their old plan titles, the extras
  "later or further") are overflow: after 10 misses G1 wanders and tries them, so they get sorted
  slower, or by hand. `plan_vault` numbers the bay in gold and tags each slot `[golem]` or
  `[later]`; `check_u` checks the bay is 10 labelled chests, none a third row.
  The stone vault's list is the stonemason's too (its Mason file and castlekit form).
- The optional inner spine adds 8 double chests, 2 high.
- The store house's slot codes and titles come from `vault_plan.py` (`U_HOLDING` over them). The first two
  rows of the two columns nearest each copper chest take the sheet slots. The rest are extras.

The workshop module builds the cellar with that function and changes only these things:

| Change | Why | Source |
|---|---|---|
| Buttons: stone (stonemason, blacksmith) or polished blackstone (portal room) | the workshops' colourways; copper golems press copper buttons only | ESTIMATE / RESEARCH |
| Deposit-barrel item frames lie flat on the lids (`item_frame` `wall='-y'`, new in the library) | the model puts them "on the lid" | sibling model |
| Extra chests 2.1.5 "Smelted deepslate from the furnaces" [Deepslate] and 7.1.5 "Quartz from the furnaces and the portal" [Quartz] | furnace output whose sheet slot is in bay 2 lands in bay 1's copper chest; the first extra of bay 1 takes it, like 1.1.5 "Copper ingots from the forge" in the model | ESTIMATE |
| Cellar stone option B (deep vault) | as the model | SHEET |

## U: the workshop as the drop room

The workshop keeps the store-house footprint (x 1..14, z 2..15, CATALOG), with the front door at
x 7..8, z 2. The cellar fixes these positions in it:

- The **stair opening** is in the back-left corner, along the back wall: x 2..6, z 14. A
  stone-brick wall rail runs along z 13 (x 3..6). Deposit barrel 1 stands at x 2 in the rail line.
  The landing is x 7, z 14.
- There are **4 deposit barrels**, one over each bay's column: x 2, z 13 (bay 1), x 6, z 3 (bay 2,
  beside the front door), x 12, z 6 (bay 3) and x 10, z 12 (bay 4).
- The workshop is **chest-free** (barrels only), as the model's drop room is. It is 6 rows above
  the golems, inside their ~8-row vertical search (RESEARCH).

### Hopper chains, row by row (U)

The furnace bank stands along the left wall, as the model's house-1 forge does. Its output takes the
shortest route into **bay 1's column**:

| Row | Bank (x 3, z 9..12) | Fuel row (x 2, z 9..12) | x 3, z 13 | Bay 1 column (x 2, z 13) | Portal drop-off (x 4, z 12; portal room only) |
|---|---|---|---|---|---|
| g+2 | input barrel (raw items) | | | | |
| g+1 | hopper DOWN into the furnace top | fuel barrel | (rail) | item frame on the lid | |
| g | furnace / blast furnace, lit, front +x | side hopper pointing +x into the furnace back | rail | **deposit barrel 1** | drop-off barrel |
| g-1 (slab top) | output hopper pointing +z (the line) | | **hand-over hopper pointing -x** | line top, hopper DOWN | hopper pointing -x into the line at x 3, z 12 |
| g-2 (slab) | | | | the copper line: along the ceiling slab to z 10, then x 1, x 0 | |
| g-3 .. g-7 | (cellar: strip and the bay 1 run below) | | | down the ring at x 0, z 10, the last hopper +x into **copper chest H1** (x 1, z 9..10, g-7) | |

- Path lengths (from the checks): the furnaces at z 9, 10, 11 and 12 are 17, 16, 15 and 14 hoppers
  from H1. Deposit barrel 1 is 12.
- Bays 2, 3 and 4 have no copper chest or deposit of their own any more: the golem sorts into
  its bay by H1 (above), and reaches the rest of the vault more slowly.
- Hoppers per module: 12 in the copper line + 4 input + 4 output + 4 fuel + 1 hand-over = **25**
  (portal room **26** with the drop-off hopper), so 125 / 130 iron ingots.
- Check in game: the hand-over hopper and the deposit barrel both push into the same column-top
  hopper. A hopper accepts items from any side, so the two only share its speed (2.5 items/s). The
  bank makes at most 0.8 items/s (4 blast furnaces).

### What feeds which bay (U)

Since the vault rule (one copper chest, H1) only bay 1's column is fed: the other bays' goods
are put in their chests by hand (the table keeps what each bay holds).

| Variant | Bay 1 (H1): bank + deposit 1 | Bay 2 (by hand) | Bay 3 (by hand) | Bay 4 (by hand) |
|---|---|---|---|---|
| portal (house 7) | 4 furnaces: netherrack > nether brick (7.1.2), basalt > smooth basalt (7.1.3), quartz ore > quartz (extra 7.1.5). **Portal drop-off** (x 4, z 12, beside the portal's back exit): netherrack, blackstone, soul sand, quartz. Deposit 1: the same, by hand | 7.2 Nether & End: glowstone, obsidian, end stone, purpur, chorus | 7.3 Mob Drops | 7.4 Open (future loot) |
| stone (house 2) | 4 furnaces: cobble > stone, stone > smooth stone (2.1.2), cobbled deepslate > deepslate (extra 2.1.5). Deposit 1: cobble, stone, stone bricks from the stonecutters | 2.2 Deepslate: cobbled deepslate, tuff, calcite, dripstone | 2.3 Granite, Diorite & Andesite | 2.4 Overflow |
| ore (house 1) | 4 blast furnaces: iron (1.1.2), gold (1.1.4), netherite scrap (1.1.1), copper ingots (extra 1.1.5). Deposit 1: gems, iron and gold blocks | 1.2 Copper: blocks, waxed and decorative copper | 1.3 Redstone: redstone, hoppers, chests, TNT | 1.4 Overflow: spare raw ore and gold |

Glowstone from the portal belongs in bay 7.2. Put it in deposit 2 by hand, not in the portal
drop-off: golem 1 would not find a 7.2 chest for it.

### U workshop fittings (ESTIMATE)

| Variant | Inside | Outside |
|---|---|---|
| Portal room | portal 4 x 5 at x 5..8, z 11 (bottom row in the slab), blackstone thresholds at z 10 / 12; drop-off barrel at the back exit (x 4, z 12); smithing table, crafting table and barrels on the right wall (x 13, z 8..10); armour stand x 13, z 13; blackstone bench x 11..12, z 14 | tall window in the left gable (z 5..6, g+1..g+7) with a polished blackstone surround and crying obsidian keystones; blackstone quoins |
| Stonemason | 2 stonecutters, a crafting table and stock barrels on the right wall (x 13, z 8..11); cutting bench x 8..9, z 8; stock barrels x 12..13, z 14 | stone-yard lean-to on the front apron (x 10..13) with a yard stonecutter and block piles |
| Blacksmith | anvil, smithing table, grindstone and crafting table on the right wall (x 13, z 8..11); quench cauldron x 6, z 10; armour stand + barrel x 12..13, z 14; smoke hood over the bank at g+3 | 2 x 2 cobblestone chimney (x 2..3, z 10..11), 2 above the ridge |

The left-wall windows move to z 5 and 7, clear of the bank.

### Chest counts (U, every workshop)

| | U |
|---|---|
| Double chests round the walls | **33** (11 columns x 3): 9 / 9 / 9 / 6 per bay (left / front / right / back) |
| Optional inner spine | **+8** (2 high) = 41 |
| Sheet slots | 16 per house (house 2: 14 + 2 open old-stair slots), all in the 2 floor-level rows of the 2 columns nearest each copper chest |
| Copper chests / golems / deposit barrels | 4 / 4 / 4 |
| Every bay within the ~10-chest golem limit | yes (largest 9) |
| Item frames | 1 per chest (41 with the spine) + 4 on the deposit lids |

The old U (one 14 x 10 room, 20 + 6 double chests 1 high with barrels on them, 2 copper chests) is
gone.

## S: same level (kept)

Two plots side by side (32 x 16): the workshop is x 2..18 (left plot) and the room wall is x 19.
The golem room is x 20..29, z 3..14 (10 x 12) across the plot seam, with a ceiling slab at
g+4..g+5. An iron door (z 5) has a button on each side. 2 copper input chests sit in the room
wall: A (z 11) and B (z 6).

- **Outer ring:** 17 double chests along the walls, with 2 barrels on each, the frame band at g+2
  and the trim at g+3. There are 2 barrel stacks where a run leaves one block over.
- **Optional inner ring:** 4 double chests (2 rows of 2) with a 3-wide aisle round them.
- The slots run round the ring in bay order: bays 1 + 2 from the door one way (near chest A), and
  bays 3 + 4 the other way (near chest B). The spare positions are Open (future).
- **2 golems** are drawn, one in front of each copper chest.

| | S (each of the 3) |
|---|---|
| Outer ring | **17** double chests + 2 barrel stacks |
| Inner ring (optional) | **4** = 21 |
| Open in the outer ring | house 7: 1, house 2: 3, house 1: 1 |
| Hoppers | 20 |

### S: why the cellar model does not fit

I tried to bring the S room in line with the cellar rules: corner pillars, full-block spacers,
3 high over a sunken strip, and one copper chest + golem per bay. It does not fit reasonably:

- **The copper chests can't stand in front of their own walls.** At the same level, the
  workshop's hoppers can feed a copper chest only sideways through the shared room wall (x 19), or
  from above. From above would need a deposit loft over the room's ceiling. So all 4 copper
  chests would sit in the room wall, with the iron door. Each needs the floor cell in front of it
  free for its golem, so the door wall holds no chests at all.
- **That leaves 3 walls for 4 bays.** The 10 x 12 room, after the corner L-pillars and spacers,
  holds 2 + 3 + 2 = 7 columns = **21** double chests, 3 high. That is fewer than the 33 in U.
  Bay 4 would have to go on an inner spine.
- **The model's golem mitigation breaks.** Each copper chest is meant to stand in front of its
  own wall's run, so that the golem's nearest chests are its own bay (GOLEM_VARIANTS.md). In S,
  the far-wall bay's copper chest would be 9 blocks away, across the room, with the spine's chests
  nearer to it than its own.

So S keeps its room as before. If S is wanted on the new rules, the cleaner route is a deposit loft
over the room (hopper line at g+4, columns down to copper chests at the runs). That is a bigger
redesign, and it was not drawn.

### Hopper chains, row by row (S)

| Row | Furnace bank (x 18, z 8..11) | Fuel (x 18 / x 19) | Drop-off A (x 18, z 12) | Drop-off B (x 18, z 6) |
|---|---|---|---|---|
| g+3 | input barrel | fuel barrel (x 18, z 7) | | |
| g+2 | hopper DOWN into the furnace top | feed hopper (x 18, z 7) pointing +x into the fuel line in the room wall: x 19, z 7..11, pointing +z (the last one points DOWN) | item frame | item frame |
| g+1 | furnace, front -x (to the workshop), lit | side hoppers in the wall (x 19, z 8..11) pointing -x into the furnace backs | drop-off barrel | drop-off barrel |
| g | output hoppers: z 8..10 point +z along the bank; z 11 points +x through the wall | | hopper pointing -z into the line | hopper pointing +x |
| g (x 19) | **copper input chest A** (z 11), in the room wall | | -> chest A | **copper input chest B** (z 6) |

- Path lengths: the furnaces are 4, 3, 2 and 1 hoppers from chest A. Drop-off A is 2 and
  drop-off B is 1.
- Chest A takes the furnace bank and drop-off A (bays 1 + 2). Chest B takes drop-off B (bays
  3 + 4).
- S keeps the old open points: 21 double chests is about twice the ~10 a golem checks per trip,
  and the barrels stand directly on the chests (see the open points).

### S stays on two plots

On one plot the building is 12 x 12 inside. A room for 16 slots needs about 12 x 7, which leaves
the workshop a 12 x 3..4 strip: too small for the portal frame or a furnace bank with a work area.
So S keeps 32 x 16.

## Renders

Files are in `out/` and are named `workshop_vault_<variant>_<U|S>_<view>.png`:

| View | U | S |
|---|---|---|
| `ext` | exterior, front-left; terrain cut away at x 0 to show the buried vault (wall down to g-9) | exterior, front-left |
| `cut` | cut at z 13 (hand-over hopper, bay 1's column, copper chest H1, the iron door) and x 13; from the slab up only the furnace bank is kept; seen from the back-right into the room: the 3-high runs of the left and front walls over the sunken strip, spacers, corner pillar, the copper line in the ceiling, H1 and its golem, the inner spine | cut at z 11 (furnace > output hopper > copper chest A) and x 28; room ceiling off; seen from the back-right |
| `section` | flat section along the left wall (x 1..3), seen from +x, with a ruler: bank, output line, hand-over, the copper line, H1, the 3-high run, the strip and the stepped slab | flat section through the furnace at z 11, with a ruler |
| plans | `plan_shop` (the drop room at g: bank, deposits, stair opening, fittings), `plan_vault` (cellar at g-6 with the model's overlay: every column's codes, top chest first, bay bars, H1 and G1, strip; plus the bay table: each bay's feed and chests) | `plan` (the one level: every slot code + the slot table) |

Also: `workshop_vault_ore_U_plan_vault_outer_only.png` (the cellar without the inner spine) and
`workshop_vault_compare.png` (U and S for all three workshops: exteriors and cutaways).

- Builder: `workshop_vault_kit.py` (U calls `golem_house.u1_cellar`). Scene: `workshop_vaults.py`
  (the cellar plan reuses `golem_oneroom.plan_overlay`).
- Run: `python -m blockrender scenes/greymantle/workshop_vaults.py`. This writes the renders and
  prints the checks. For U, the checks are:
  - every furnace, the portal drop-off and every deposit barrel ends in the right bay's copper
    chest;
  - furnace input and fuel;
  - every hopper in the build ends in a copper chest or a furnace (the hopper facings);
  - the iron door and both buttons;
  - the room: 2 chest blocks per double chest, 1 frame per chest (the copper chest took one),
    the strip open, one copper chest with its 2 golems (a busy vault);
  - no plain or copper chest outside the cellar room (the workshop has barrels only);
  - stair headroom (2 rows over every tread and the landing);
  - the sealed perimeter (wall g-9..g-2, floor slab under every cell; the copper line's hoppers
    down the ring count as wall);
  - the ceiling slab open only for the 4 columns and the stair.

  S keeps its earlier checks. All 6 designs and the spine-less variant pass.

Sources: **USER** = stated for the build. **CATALOG** = `catalog.md` or `connections_and_foundations.md`.
**SHEET** = the storage quarter / old vault sheet (`vault_plan.py`, `storage_quarter.py`).
**RESEARCH** = player reports on copper golem and hopper behaviour (check in game).
**ESTIMATE** = a proposal of this module.

## Dimensions (workshop-specific; the cellar's are in GOLEM_VARIANTS.md)

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 (U), 2 plots 32 x 16 (S) | USER / ESTIMATE (S fit) |
| Floors / storey | 2 thick / 6 rows (slab 2 + 4 clear) | USER / CATALOG |
| U cellar model | one room, `high=3`, `spacer=True`, inner spine drawn (`U_INNER`) | USER (storage-vault thread) |
| U workshop | stone-brick shell x 1..14, z 2..15, front door x 7..8; front apron z 0..1; gravel seam strips | CATALOG / SHEET |
| U furnace bank | x 3, z 9..12 at g, fronts +x; input barrel g+2 on a hopper g+1; fuel row x 2 (side hopper g, barrel g+1) | ESTIMATE (as the model's forge) |
| U output line | g-1, x 3, z 9..12 pointing +z; hand-over x 3, z 13 pointing -x into bay 1's column top (x 2, z 13) | derived |
| U portal drop-off | barrel x 4, z 12 on a hopper (g-1) pointing -x into the line | ESTIMATE |
| U portal | x 5..8, z 11, 4 x 5 obsidian, bottom row in the slab | ESTIMATE |
| U windows | front / back x 4 and 11 (back also 7, 8), right wall z 6 and 11, left wall z 5 and 7 (portal room: the tall gable window z 5..6 instead) | ESTIMATE |
| U site | cut pad: terrace level at g over the whole plot; retaining wall 2 high, 3 rows behind | CATALOG / ESTIMATE |
| S footprint | building x 1..30, z 2..15; workshop x 2..18; room wall x 19; room x 20..29, z 3..14 | ESTIMATE |
| S room wall | copper chest A z 11, copper chest B z 6, iron door z 5, button block z 4 | ESTIMATE |
| S bank | x 18, z 8..11 at g+1; fuel line in the room wall | ESTIMATE |
| Walls / roof | 1 thick, stone-brick mix; steep slate gable (deepslate tiles), ridge along x, 1 eaves | CATALOG |
| Golem range | about 32 across, about 8 up and down, about 10 chests per trip | RESEARCH |

### U access: stair only, no exterior door (decided)

- The vault is reached only by the stair inside the workshop: no exterior door and no openings
  in the perimeter wall. This matches the cleanly-isolated rule (USER) and connections 9.
- Because the vault is fully buried, U needs a **cut-pad or crest plot**, with ground above its
  whole ceiling.

## How they replace storage-quarter houses 1, 2 and 7

- Each U module **is** that store house's golem cellar (the castle model) with a workshop as its
  drop room. The slot codes, titles and frame items are the same. The model's manual barrel shelf
  is not built in the workshops: their own stock barrels take that role.
- The quarter's loft forge (house 1) moves into the blacksmith: 4 blast furnaces into H1, as in
  the model's house 1. The model's 4 plain furnaces (and their floor barrel) are not built in the
  ore workshop; their work moves to the stonemason and portal-room banks.

## Golem rules kept

- **No plain chests outside the golem room**, and no copper chests outside the cellar room (U) or
  the room wall (S). The workshops use barrels only. Golems ignore barrels (RESEARCH). The checks
  count 0 stray chests in all 6 designs.
- **9-row vertical rule.** U: the room's chests are on g-7..g-5, and nothing above them holds a
  chest. The level below (g-12 and lower) must hold no golem room or plain chests. S: the room is
  at g, with no chests above it.
- **Iron door.** A golem cannot open an iron door. The buttons are not copper, because copper
  golems press copper buttons (RESEARCH).
- **Isolation.** U is sealed by the perimeter wall, the stepped floor slab and the ceiling slab
  (the only openings are the 4 hopper columns and the stair). S is sealed by its walls, the room
  wall and its ceiling slab.

## Exteriors: how the three read differently

| Variant | U and S |
|---|---|
| Portal room | tall window (g+1..g+7) in the left gable with a polished blackstone surround and crying obsidian keystones; blackstone quoins on the workshop storey; the portal glows faintly through it |
| Stonemason | stone-yard lean-to on the front apron (stone-brick wall posts, slab roof) with a yard stonecutter and block piles (cobble, stone, cobbled deepslate, andesite) |
| Blacksmith | smoke hood over the blast furnaces at g+3 and a 2 x 2 cobblestone chimney stack 2 above the ridge |

The portal and the blacksmith use the dark colourway, and the stonemason uses the light one. Don't
put the two dark ones on neighbouring plots.

## Open points and estimates to check

- **Golem behaviour** (RESEARCH): the ~10 chests per trip, the 8-row and 32-block search, that
  golems ignore barrels, and that they step into and out of the sunken strip. The open points of
  the cellar model apply here too (GOLEM_VARIANTS.md).
- **Furnace output in bay 1's chest.** Deepslate (stonemason) and quartz (portal room) belong in
  bay 2, but they reach H1. They go to the extras 2.1.5 / 7.1.5 (seed them). Move them by hand, or
  accept them there.
- **Two feeds into one column top** (hand-over + deposit 1): should be fine, check in game.
- **Portal position** (x 5..8, z 11) and its drop-off at the back exit: ESTIMATE. The front exit
  (z 10) is 2 steps further from the drop-off.
- **Deposit 2 beside the front door** (x 6, z 3) comes from the cellar model's H2 position (H2
  is at x 6, not 7, because the door is at x 7..8). It sits right inside the door.
- **S, chests under barrels** (kept from the old S): in Java Edition a chest does not open when a
  full block such as a barrel sits on it. If that holds, give S's barrels a gap, or move them
  beside the chests. The U cellar keeps air over every chest.
- **S across the plot seam:** the building runs over the seam between its two plots. If modules
  must stay inside single plots, S doesn't fit, and U is the one-plot option.
- Estimates worth checking: the bank position and the hand-over, the workshop fittings, the
  window moves, the lean-to size and the chimney height.

## Library changes on this branch

- From the storage quarter / golem house: `copper_chest`, `copper_golem`, `furnace`,
  `blast_furnace`, `hopper` (the spout `facing` can be `-y` or a side), the `button` shape with
  `stone_button` and `polished_blackstone_button` (`facing` = the wall it is on).
- Ours: `obsidian`, `nether_portal`, `stonecutter`, `crying_obsidian`, lit furnace fronts,
  item-frame icons, the `ladder` shape (`wall`, or `open=True` + `facing`) and, new this round,
  the item frame lying flat on the block below (`wall='-y'`).
