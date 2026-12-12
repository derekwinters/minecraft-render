# Workshop over a golem vault: U (underground) and S (same level)

Three workshops, each with its own golem vault. The vault is the storage quarter's store house for
that kind of goods (see `STORAGE_QUARTER.md`), so each workshop module replaces one store house:

| Variant | Workshop | Vault = store house | Furnaces feed | Colourway |
|---|---|---|---|---|
| `portal` | Nether portal room | 7, Nether, End & Mob Drops | 4 furnaces, copper chest A | dark |
| `stone` | Stonemason (stonecutters) | 2, Stone & Deepslate | 4 furnaces, copper chest A | light |
| `ore` | Blacksmith (anvil, smithing, grindstone) | 1, Ores, Copper & Redstone | 4 blast furnaces, copper chest A | dark |

Each workshop comes in two layouts (USER: "Try both"):

- **U, underground.** One 16 x 16 plot. The vault is a sealed underground section that fills the
  whole plot inside a 1-thick perimeter wall (USER). The workshop stands on top. Hoppers drop items
  down through the floor into the copper input chests in the room wall.
- **S, same level.** Two plots side by side (32 x 16). The workshop is the front (left) part and
  the golem room is the back (right) part. The furnaces and the drop-off barrels feed the copper
  input chests through the room wall.

## One large golem room (USER, this round)

Derek: "I would have one large room, not smaller rooms, behind the iron doors. Inside would be room
with all the chests around the outside and maybe the inside could have a second ring if I needed
it."

So the 2 golem cells of each vault are replaced by **one room**, in U and S alike:

- **Iron door** in the room wall, with a **stone button on each side** (polished blackstone in the
  portal room). Both buttons sit on the same wall block, next to the door. The player side
  (vestibule in U, workshop in S) stays outside the room.
- **2 copper input chests** set in the room wall. The player (and the hopper chains) fill them from
  outside; the golems empty them from inside. Chest A takes the furnace bank and drop-off A, chest
  B takes drop-off B.
- **Outer ring.** Double chests on the floor row along the inside of every wall (the golem
  targets), 2 barrels on each double chest (manual overflow), the frame band at floor + 2 with each
  slot's item frame facing the aisle, a trim course at floor + 3. The only gaps are the door, the
  inside button's block and the 2 copper chests. Where a wall run leaves one block over, it holds a
  barrel stack (S has 2).
- **Inner ring (optional).** A free-standing island of double chests, 2 rows back to back, with a
  3-wide aisle (the storage quarter's aisle) all round it. It is drawn in the 3D views and dashed
  in the plans. It is a constant (`INNER_RING` in `workshop_vault_kit.py`); the ore U plan is also
  drawn without it (`workshop_vault_ore_U_plan_vault_outer_only.png`).
- **Slots.** The isle's slots (codes, titles, frame items from `vault_plan.py`) run round the outer
  ring in bay order, starting at the door and going left: bays 1 + 2 first (they end up near copper
  chest A), bays 3 + 4 last (they end at the door from the other side, near copper chest B). The
  spare positions in between are **Open (future)**. All inner-ring positions are Open too.
- **Golems.** 2 copper golems drawn, one in front of each copper chest. 1 is the minimum (as in the
  old cells); the second is the first mitigation for the ring size (see "Golem range" below).

### Room sizes and chest counts

| | U (each of the 3) | S (each of the 3) |
|---|---|---|
| Room (inside) | 14 x 10: x 1..14, z 5..14 | 10 x 12: x 20..29, z 3..14 |
| Outer ring | **20** double chests | **17** double chests + 2 barrel stacks |
| Inner ring (optional) | **6** double chests (2 rows of 3, x 5..10, z 9..10) | **4** double chests (2 rows of 2, x 24..25, z 7..10) |
| Total | **20** outer only, **26** with the inner ring | **17** outer only, **21** with the inner ring |
| Slots used (outer) | house 7: 16, house 2: 14, house 1: 16 | same |
| Open in the outer ring | house 7: 4 (+ 5 slots titled Open), house 2: 6 (+ 1), house 1: 4 (+ 2) | house 7: 1 (+ 5), house 2: 3 (+ 1), house 1: 1 (+ 2) |
| Barrels on the chests | 40 (+ 12 on the inner ring) | 34 + 4 in the stacks (+ 8 on the inner ring) |
| Copper chests / golems | 2 / 2 drawn | 2 / 2 drawn |

House 2 has 14 slots only (2.4.1 and 2.4.3 were the old stair bay).

### S stays on two plots

One room instead of two cells does not let S fit on one plot:

- On one plot the building is 14 x 14 outside, 12 x 12 inside.
- The room with the optional inner ring needs 10 deep (ring 1 + aisle 3 + inner ring 2 + aisle 3 +
  ring 1) plus its wall. That leaves the workshop a 12 x 1 strip.
- Even with the outer ring only, the 16 slots need about 12 x 7 inside, which leaves the workshop
  12 x 3 to 4: too small for the 4 x 5 portal frame, or for a bank of 4 furnaces with a work area
  in front, plus the workstations. That is the old problem again.
- So S keeps 32 x 16: workshop x 2..18 on the left plot, room wall x 19, the room x 20..29 across
  the plot seam on the right.

## Renders

Files are in `out/` and are named `workshop_vault_<variant>_<U|S>_<view>.png`:

| View | U | S |
|---|---|---|
| `ext` | exterior, front-left; terrain cut away at x 0 to show the buried vault | exterior, front-left |
| `cut` | cut at x 5 (furnace > chute A > copper chest A) and z 13; the slab and workshop over the room are taken off; seen from the back-left, into the room: door, buttons and copper chest B from inside, both rings, golems | cut at z 11 (furnace > output hopper > copper chest A) and x 28; room ceiling off; seen from the back-right, into the room |
| `section` | flat section through the room wall (z 4), with a ruler | flat section through the furnace at z 11, with a ruler |
| plans | `plan_shop` (workshop level g), `plan_vault` (vault level g-6: every slot code on its chests + the slot table) | `plan` (the one level: every slot code + the slot table) |

Also: `workshop_vault_ore_U_plan_vault_outer_only.png` (the same room without the inner ring) and
`workshop_vault_compare.png` (U and S for all three workshops: exteriors and cutaways).

- Builder: `workshop_vault_kit.py`. Scene: `workshop_vaults.py`.
- Run: `python -m blockrender scenes/modular-castle/workshop_vaults.py`. This writes the renders and
  prints the checks: every furnace and drop-off reaches the correct copper chest, furnace input and
  fuel, the iron door and both buttons, the room (chest count, slots placed, item frames, the
  floor in front of each copper chest free for the golem), no plain or copper chests outside the
  room, the stair headroom, and (U) that the perimeter wall and floor slab are sealed. All 6
  designs and the outer-only variant pass.

Sources: **USER** = stated by Derek. **CATALOG** = `catalog.md` or `connections_and_foundations.md`.
**SHEET** = the storage quarter / old vault sheet (`vault_plan.py`, `storage_quarter.py`).
**RESEARCH** = player reports on copper golem and hopper behaviour (check in game).
**ESTIMATE** = a proposal of this module.

## Coordinates

- x runs left to right across the front, z runs into the build, and y is relative to **g**, the
  workshop's walking level. z = 0 is the plot's front edge.
- The room is laid out in its own frame (`RoomFrame`): a along the room wall, left to right as
  seen from the door side; b from the room wall inward.
  - U: x = 1 + a, z = 5 + b (room wall z 4, the player in the vestibule).
  - S: x = 20 + b, z = 14 - a (room wall x 19, the player in the workshop). "Left" seen from the
    door is +z (the back of the building).

## Dimensions

| Name | Value | Source |
|---|---|---|
| Plot | 16 x 16 | USER |
| Floors | 2 thick | USER |
| Storey | 6 rows: slab 2 + 4 clear | CATALOG |
| **U: underground section** | the whole 16 x 16 plot (x 0..15, z 0..15); perimeter wall 1 thick in the edge rows 0 and 15 on all four sides; inside x 1..14, z 1..14 | USER / CATALOG (connections 9) |
| U: vault levels | floor slab g-8, g-7 (whole plot); walk at g-6, clear g-6..g-3; ceiling = the 2-thick ground slab g-2, g-1 (whole plot) | CATALOG (connections 9) |
| U: openings in the perimeter | none (the reserved slots at local 7..8 stay solid) | CATALOG / ESTIMATE |
| U: access | only the stair inside the workshop; no exterior vault door | ESTIMATE (decided, see below) |
| U: vestibule | x 1..14, z 1..3 (14 x 3; was 4 deep with the cells): the stair row z 3 and a 2-wide walk z 1..2 round it | ESTIMATE |
| U: room wall | z 4, x 1..14: copper chest A at x 5, inside-and-outside button block x 6, iron door x 7, copper chest B x 8 | ESTIMATE |
| U: golem room | x 1..14, z 5..14 (14 x 10); its side and back walls are the perimeter wall | ESTIMATE (as much of the 14 x 14 as the vestibule leaves) |
| U: stair | straight, along z 3: foot tread x 13 at g-6 (you step on from x 14), 5 treads climbing -x to x 9 at g-2, landing x 8 at g just inside the front door; opening at g-1 is x 9..10, railed with spruce fence | ESTIMATE |
| U: workshop | stone-brick shell x 1..14, z 2..15 (the store-house footprint); front apron z 0..1; gravel seam strips x 0 and x 15 | CATALOG (front inset 2) / SHEET |
| U: workshop door | front, z 2, x 7..8, at g | CATALOG (door slots at local 7..8) |
| U: site | cut pad: terrace level at g over the whole plot, so there is ground above the entire ceiling; retaining wall 2 high, 3 rows behind the plot | CATALOG (foundations, connections 9) / ESTIMATE |
| **S: footprint** | 2 plots, 32 x 16: building x 1..30, z 2..15; seam strips x 0 and x 31; front apron z 0..1 | ESTIMATE (fit, see above) |
| S: workshop | x 2..18 inside, front door z 2, x 7..8 | CATALOG / ESTIMATE |
| S: room wall | x 19, z 3..14 (was x 20): copper chest A z 11, copper chest B z 6, iron door z 5, button block z 4 | ESTIMATE |
| S: golem room | x 20..29, z 3..14 (10 x 12); ceiling slab g+4, g+5 | ESTIMATE / SHEET (slab as the store houses) |
| S: site | level terrace at g; a bank rises 2 per row to the next terrace behind | CATALOG (foundations) / ESTIMATE |
| Walls | 1 thick, stone-brick mix; workshop rows g..g+3 | CATALOG |
| Roof | steep slate gable (deepslate tiles), ridge along x, from g+4, 1 eaves front and back | CATALOG / ESTIMATE |
| Ring column | double chest (floor), 1 barrel row on it (2 per double chest), frame band at floor + 2 with the item frame, trim at floor + 3 | SHEET |
| Aisle round the inner ring | 3 wide | SHEET (storage quarter aisle) |
| Inner ring | 2 rows of double chests back to back, barrels and a frame band on top | ESTIMATE |
| Iron door | 1 per room, in the room wall, with a stone button on each side (polished blackstone in the portal room) at floor + 1 | USER (iron doors) / ESTIMATE (buttons) |
| Golems | 2 drawn (1 minimum) | ESTIMATE |
| Golem range | about 32 across, about 8 up and down, about 10 chests checked per trip | RESEARCH |
| Hoppers | U 22, S 20 per module (5 iron ingots each: U 110, S 100 ingots) | from the checks |

### U access: stair only, no exterior door (decided)

- The brief allowed an exterior door on the downhill face. I left it out:
  - The user wants each underground section "cleanly isolated".
  - connections 9 allows openings only at the reserved slots.
  - A section reached only from its own building can be sealed or rebuilt on its own.
- The stair stays inside the cell (connections 9: never a stair that crosses a cell edge).
- Because the vault is fully buried, U needs a **cut-pad or crest plot**: there must be ground
  above its whole ceiling.
- On a plinth plot, the same section can instead be an undercroft inside the plinth, with slit
  windows (connections 9). That was not drawn.

## Hopper chains, row by row

Every chain ends in a copper chest (checked by the script in all 6 designs).

### U (blast furnaces in the blacksmith, furnaces in the other two)

| Row | Furnace bank (x 2..5, z 4) | Drop-off A (x 6, z 4) | Drop-off B (x 8, z 4) |
|---|---|---|---|
| g+2 | input barrel (raw items) | | |
| g+1 | hopper DOWN into the furnace top; fuel barrel behind (z 5) | | |
| g | furnace / blast furnace, front -z, lit; fuel hopper behind (z 5) pointing -z into its back | drop-off barrel | drop-off barrel |
| g-1 (slab top) | hopper line: x 2..4 point +x, x 5 points DOWN | hopper pointing -x into the line | hopper DOWN |
| g-2 (slab) | chute A: hopper DOWN at x 5 | | chute B: hopper DOWN at x 8 |
| g-3 .. g-5 | chute A: 3 hoppers DOWN, in the room wall | | chute B: 3 hoppers DOWN, in the room wall |
| g-6 | **copper input chest A** (x 5, z 4) | | **copper input chest B** (x 8, z 4) |

- Path lengths, from the checks: the furnaces are 8, 7, 6 and 5 hoppers from chest A. Drop-off A
  is 6 hoppers from chest A, and drop-off B is 5 from chest B.
- The bank stands right over the room wall, so the chutes run inside the wall. In the room, the
  floor in front of each copper chest (z 5) is left free for the golems; in the vestibule (z 3) the
  player stands in front of them to fill them by hand.
- Drop-off B now stands at x 8, in front of the stair landing; the stair rail is at x 9..10 (z 4)
  and x 11 (z 3).

### S

| Row | Furnace bank (x 18, z 8..11) | Fuel (x 18 / x 19) | Drop-off A (x 18, z 12) | Drop-off B (x 18, z 6) |
|---|---|---|---|---|
| g+3 | input barrel | fuel barrel (x 18, z 7) | | |
| g+2 | hopper DOWN into the furnace top | feed hopper (x 18, z 7) pointing +x into the fuel line in the room wall: x 19, z 7..11, pointing +z (the last one points DOWN) | item frame | item frame |
| g+1 | furnace, front -x (to the workshop), lit | side hoppers in the wall (x 19, z 8..11) pointing -x into the furnace backs | drop-off barrel | drop-off barrel |
| g | output hoppers: z 8..10 point +z along the bank; z 11 points +x through the wall | | hopper pointing -z into the line | hopper pointing +x |
| g (x 19) | **copper input chest A** (z 11), in the room wall | | -> chest A | **copper input chest B** (z 6) |

- Path lengths: the furnaces are 4, 3, 2 and 1 hoppers from chest A. Drop-off A is 2 hoppers and
  drop-off B is 1.
- The copper chests sit at g, in the room wall. The player can't reach them from the workshop side,
  because the hoppers are in front of them; the golems take from the room side.
- The iron door (z 5) is beside drop-off B, clear of the bank.

### What feeds which copper chest

| Variant | Furnaces -> chest A (bays 1 + 2) | Drop-off A -> chest A | Drop-off B -> chest B (bays 3 + 4) |
|---|---|---|---|
| portal (house 7) | netherrack > nether brick (7.1.2), nether quartz ore > quartz (7.2.1), basalt > smooth basalt (7.1.3) | nether loot from the portal: netherrack, blackstone, quartz, glowstone, soul sand | mob drops and end loot for 7.3 / 7.4 |
| stone (house 2) | cobble > stone (2.1.2), stone > smooth stone (2.1.2), cobbled deepslate > deepslate (2.2.2) | stone bricks from the stonecutters, cobble, deepslate, tuff | granite, diorite, andesite (2.3 / 2.4) |
| ore (house 1) | raw iron > iron (1.1.2), raw gold > gold (1.1.4), raw copper > copper (1.2.3), ancient debris > netherite scrap (1.1.1) | gems and metal blocks | redstone, hoppers, spare raw ore and gold (1.3 / 1.4) |

## Where each slot goes (SHEET: `vault_plan.py`, frame item in brackets)

Walls as seen from the door side. Order round the room, starting at the door and going left.

| Run | U position | S position |
|---|---|---|
| bays 1 + 2 (8 slots) | door wall left of the copper chests (x 1..4, z 5), left wall (x 1, z 6..13), far wall x 1..4 | door wall (x 20, z 7..10 and z 12..13), left wall (z 14, x 21..28), far wall (x 29, z 13..14) |
| Open (future) | far wall x 5..12 (4 double chests) | far wall x 29, z 11..12 (1) |
| bays 3 + 4 (8 slots) | far wall x 13..14, right wall (x 14, z 6..13), door wall right of the door (x 9..14, z 5) | far wall (x 29, z 3..10), right wall (z 3, x 21..28) |

House 2 has 6 slots in bays 3 + 4, so its Open run is 2 longer (U 6, S 3).

- **House 1, Ores, Copper & Redstone** (blacksmith): 1.1.1 Netherite & Amethyst [Ancient Debris],
  1.1.2 Iron [Block of Iron], 1.1.3 Diamonds, Emeralds & Lapis [Block of Diamond], 1.1.4 Gold
  [Block of Gold], 1.2.1 Waxed Copper [Waxed Cut Copper], 1.2.2 Copper Decor [Copper Lantern],
  1.2.3 Copper [Block of Copper], 1.2.4 Extra Iron [Raw Iron]; then 1.3.1 Redstone Components
  [Block of Redstone], 1.3.2 Hoppers, Chests & TNT [Hopper], 1.3.3 Extra Redstone [Redstone Dust],
  1.3.4 Extra Copper [Raw Copper], 1.4.1 Extra Raw Ore [Raw Gold], 1.4.2 Extra Gold [Gold Ingot],
  1.4.3 Open, 1.4.4 Open.
- **House 2, Stone & Deepslate** (stonemason): 2.1.1 Cobblestone [Cobblestone], 2.1.2 Stone &
  Smooth Stone [Stone], 2.1.3 Stone Bricks [Stone Bricks], 2.1.4 Extra Cobblestone [Cobblestone],
  2.2.1 Cobbled Deepslate [Cobbled Deepslate], 2.2.2 Deepslate [Polished Deepslate], 2.2.3 Extra
  Cobbled Deepslate [Cobbled Deepslate], 2.2.4 Tuff, Calcite & Dripstone [Tuff Bricks]; then 2.3.1
  Granite [Granite], 2.3.2 Andesite [Andesite], 2.3.3 Diorite [Diorite], 2.3.4 Extra Stone [Stone],
  2.4.2 Extra Granite, Diorite & Andesite [Andesite], 2.4.4 Open.
- **House 7, Nether, End & Mob Drops** (portal room): 7.1.1 Netherrack [Netherrack], 7.1.2 Nether
  Bricks [Nether Bricks], 7.1.3 Blackstone & Basalt [Polished Blackstone Bricks], 7.1.4 Soul Sand &
  Magma [Soul Sand], 7.2.1 Quartz [Quartz Block], 7.2.2 Glowstone & Obsidian [Glowstone], 7.2.3 End
  Stone & Purpur [Purpur Pillar], 7.2.4 Chorus & End Loot [Chorus Flower]; then 7.3.1 Common Mob
  Drops [Rotten Flesh], 7.3.2 Rare Mob Drops [Blaze Rod], 7.3.3 Extra Netherrack [Netherrack],
  7.3.4 Open, 7.4.1 to 7.4.4 Open.

The plans write each code and short title on its double chest, and the slot table beside each plan
lists the slots in this order with their wall.

## Golem range: what a ring this big risks (RESEARCH)

Player reports (check in game): a copper golem searches about **32 blocks across** and about
**8 up and down**, and is said to check about **10 chests per trip** before it gives up and starts
again from its copper chest.

- The whole room is in range: U is 14 x 10 and S 10 x 12, all on one floor row (checked).
- **The risk is the chest count.** The outer ring alone is 20 (U) or 17 (S) double chests, 26 / 21
  with the inner ring. That is 2 to 3 times the ~10 a golem checks per trip. If the matching chest
  is not among the ones it checks, the golem makes several trips (slow), or it may never find a
  far chest and the item stays in the copper chest. Derek chose the big room knowing this.
- **Mitigations, built in:**
  - 2 copper chests, each with its own golem drawn: chest A gets the furnace bank and drop-off A,
    whose goods belong to bays 1 + 2, and those bays are the half of the ring nearest chest A;
    chest B's goods (bays 3 + 4) sit nearest chest B.
  - The spare (Open) positions are on the far side of the room, away from both copper chests.
  - Item frames on every slot, as in the storage quarter.
- **Mitigations to keep up in game:**
  - Keep every slot "seeded": at least one of its items always in its chest, so a golem can match
    it (golems put items in a chest that already holds that item).
  - Sort by hand into the inner ring; leave it out of the golems' job (or don't build it) if the
    golems get slow.
  - If one half is still too slow, add a third copper chest and golem for it (in the room wall, in
    place of one door-wall double chest), or split the far wall off as manual storage.

## How they replace storage-quarter houses 1, 2 and 7

- Each module holds the same slots as its store house (codes, titles, frame items), now round one
  room instead of in 2 cells.
- Build one, and that store house drops out of the quarter. The quarter keeps houses 3 to 6 and 8.
  The lane can close up, or the free plots can take other modules.
- The storage quarter's loft forge (house 1) moves into the blacksmith. The blacksmith's
  4 blast furnaces feed copper chest A (1.1 + 1.2) in the same way.
- The quarter's 4 plain furnaces (and their output barrel) have no place in the ore module. Their
  work moves to the stonemason and portal-room banks.

## Golem rules kept

- **No plain chests outside the room**, and no copper chests outside the room wall. The workshops
  use barrels only, for the input, fuel, drop-off and stock barrels. Golems ignore barrels
  (RESEARCH), and a barrel feeds a hopper just like a chest. The check counts 0 stray chests in
  all 6 designs.
- **9-row vertical rule.**
  - U: the room is at g-6. Up to g+3 above it there are no chests, and the roof has none.
  - S: the room is at g, with no chests above it.
  - Nothing in another module may stack golem rooms or plain chests within 9 rows of these rooms.
    For U, that means the underground level below (g-12) must hold neither.
- **Iron door.** A golem cannot open an iron door. The buttons are stone (polished blackstone in
  the portal room), not copper, because copper golems press copper buttons (RESEARCH).
- **Isolation.** In U the room is enclosed by the perimeter wall, the floor slab, the ground slab
  and the room wall. In S by the outer walls, the room wall and its ceiling slab.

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

- **Golem behaviour** (RESEARCH) needs checking in game: the ~10 chests per trip and how it
  behaves in a ring of 20+; its search range (8 rows vertically, 32 across); that golems ignore
  barrels; that golems press copper buttons but not stone ones.
- **Chests under barrels** (SHEET layout, kept): in Java Edition a chest does not open for the
  player when a full block such as a barrel sits on it. If that holds in your version, keep the
  barrels for overflow but leave a gap (or a slab) between, or put the barrels beside the chests.
  The golems and hoppers may still reach them; check in game.
- **Button next to a chute (U).** Both buttons sit on the wall block at x 6, next to chute A at
  x 5. Pressing a button powers that block for a moment, which may pause the hopper beside it for
  about a second. Harmless, but if it bothers you, move the buttons to the other side of the door.
- **Horizontal range between neighbours.** Two neighbouring U sections put rooms only 2 blocks
  apart, through the 2-thick wall pair. The walls block pathing, but a golem searching 32 across
  may still try targets next door. The storage quarter has the same layout.
- **Furnace speed** (RESEARCH): a hopper moves 2.5 items/s; a furnace makes 0.1 items/s and a blast
  furnace 0.2 items/s. One chute easily carries a bank of 4.
- **U vestibule** is 3 deep now. The stair foot (x 13) is entered from x 14; from there the walk
  round to the copper chests and the door is along z 1..2. A switchback stair would free more room
  but needs more space.
- **U workshop door** is at the front. With the stair landing just inside, the back wall has
  windows instead of a door. If the uphill side needs a door, put it at x 7..8 on the back wall.
- **S across the plot seam:** the building runs over the seam between its two plots. It is a
  double-plot module like a hall. If modules must stay inside single plots, S doesn't fit, and U
  is the one-plot option.
- **Plinth plots:** U as an undercroft inside a plinth (connections 9) was not drawn.
- Estimates worth checking in game: the room-wall positions (vestibule depth, door, copper
  chests), the 2nd golem, the inner-ring size, the stair position, the drop-off places, the
  fuel-line layout in S (the hoppers split fuel between the 4 furnaces), the lean-to size and the
  chimney height.

## Library changes on this branch

- From the storage quarter: `copper_chest`, `copper_golem`, `furnace`, `blast_furnace` and
  `hopper` (the spout `facing` can be `-y` or a side).
- Ours: `obsidian`, `nether_portal`, `stonecutter`, `crying_obsidian`, the `button` shape
  (`stone_button`, `polished_blackstone_button`), lit furnace fronts, item-frame icons and the
  `ladder` / `item_frame` `open=True` option.
