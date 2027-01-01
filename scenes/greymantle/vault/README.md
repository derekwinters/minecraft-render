# Standard chunk vault

The greymantle plot is one chunk, and a city built in the style digs out every chunk and fits
it with the same vault **before** its building goes up. Every vault then joins the underground hall network right
away, and the building above only has to cover a few fixed cells: the stair opening and the
deposit barrel of its one copper chest. It has been the standard since Dec 2026.

The vault is written in Mason. `standard_vault.mason.yaml` builds one chunk (the corner core,
the default copper slot 13) on a `vault plot:` and its sidecar draws the plan, the
cutaway, the sheet and the core options; the 7 `standard_vault_core_*.variant.toml` files
swap its `chunk vault:` line for each core option, and `standard_vault_orientations.mason.yaml`
lays out the 8 turns. `standard_vault_slots.variant.toml` (the 13-slot menu),
`standard_vault_feed.variant.toml` (the two ways to feed a slot), `standard_vault_section.mason.yaml`
(3 x 3 chunks), `standard_vault_network.mason.yaml` (3 x 2 chunks) and
`standard_vault_farmhouse.mason.yaml` with `standard_vault_farmhouse_lifted.variant.toml`
(the worked example, the cottage's Mason file stamped over its vault) draw the rest. Build them
with `python -m blockrender.mason build scenes/greymantle/vault`. The words, every constant
and the core layouts are in `blockrender/mason/chunk_vault.py` (`vault_house.py` reads the
lines). The buildings that stand on the standard (the Dyehouse and the Kiln house) use the
same `chunk vault:` line under a `vault house:`, with `vault ground:` and `deposit feed:`
fitting it under the building. A `chunk vault:` line with no `slots` fits slot 13 alone.
The rule checks and the approved counts are tested in `test_vault.py`.

**Frame.** Plot-local x 0..15 runs west to east and z 0..15 runs from the front (north,
z 0) to the back. y is relative to the ground walking level g; every level here is given against g, so the
standard fits any city (Järngård sets g = world Y 93: [Järngård notes](../../jarngard/README.md#standard-chunk-vault)). Ranges are
inclusive. "Walk g-6" means the floor block is at g-7. The renders are world-true: in the
plans north is at the bottom and east is on the left, as in game.

**Sources.** USER = stated for the build. MODEL = the golem house "Model one room"
(`../GOLEM_VARIANTS.md`). RESEARCH = copper golem behaviour (minecraft.wiki
"Copper Golem"). CODE = read from the cottage kit. ESTIMATE = chosen while planning.

## Dimensions

| Item | Value | Source |
|---|---|---|
| Dig | the whole chunk from g-9 to g-1 (9 layers; Järngård Y 84..92), then build back up | USER |
| Plot | 1 chunk, 16 x 16; 2-block lane border; usable 12 x 12 at x, z 2..13 | USER |
| Levels | vault walk g-6 (Järngård Y 87), 4 clear rows g-6..g-3; ceiling slab g-2..g-1 (g-1 = building floor row); floor slab g-8..g-7, stepped down to g-9 under chests, pillars and strips | MODEL |
| Hall | each chunk's outer row (x 0, x 15, z 0, z 15), walk g-6, 4 clear rows, solid ground below | USER |
| Joined hall | 2 wide on every chunk line, under the middle of the 4-wide lane; 2 x 2 crossings at the chunk corners | USER |
| Hall lighting | 1 lantern per hall row at g-3; on a joined hall they alternate sides about every 6 blocks | ESTIMATE |
| Vault ring | 1 thick on x, z 1 and 14, g-9..g-2 | USER |
| Vault | x, z 2..13 (12 x 12) | USER |
| Chests | double chests 3 high (g-7..g-5), 1 spacer between columns, L-pillars in the corners, a 1-wide sunken strip (walk g-7) in front of every run, a frame band at g-4 and a cornice at g-3 | MODEL |
| Stair | 1 wide, landing at walk g-6 and 5 treads (walk g-5..g-1), top entry at walk g; solid under every tread; 2 clear rows over every tread | USER / MODEL |
| Arches | open, 2 high, from the landing through the ring into the halls | USER |
| Iron door | one per vault, in a core wall beside the landing; polished-blackstone buttons both sides (golems press only copper buttons) | USER |
| Palette | vault option B: deepslate bricks, tile base and cornice, diorite band and strip, polished deepslate floor; halls and landings in stone bricks | MODEL / ESTIMATE |

## Core options

The core (landing, stair, iron door, arches) is a parameter. The hall ring is the same on
all 4 sides, so every option works in any of the **8 rotations and mirrors**; the stair
opening and the copper slots turn with it. Every option passes the rule checks: at most 36
double chests (the golem house model's 4 bays of 9), 2 clear rows over every tread, solid under every tread, every
chest column reachable from the door, and no vault cell touching the stair or landing
(golems stay behind the one iron door).

| Option | Stair top (entry) | Passage | Double chests | Notes |
|---|---|---|---|---|
| Corner (standard) | (3, 9) | none, 2 arches | **30** (A 9, B 9, C 6, D 6) | the west wall carries no chests |
| Out 1 | (2, 9) | none, 2 arches | 30 | the ring is the flight wall; the building's wall on that side must stand off the stair row |
| In 2 along the wall | (5, 9) | none | **36** (A 9, B 9, C 3, D 6, E 9) | the west wall gains a bay; the front bay drops to 1 column |
| In 4 along the wall | (7, 9) | none | 33 (A 9, B 9, D 6, E 9) | front bay lost |
| Middle of the wall | (8, 9) | none | 33 (A 9, B 9, D 6, E 9) | front bay lost |
| Deep, straight stair | (8, 12) | none (climbs from the side arch) | 33 (A 9, C 9, E 6, F 6, B 3) | a straight stair can climb from any of the 4 rings |
| Deep, U-stair | (8, 12) | none (against the back ring) | 33 (A 9, C 9, E 9, F 6) | the top sits beside its landing, anywhere along a wall |

Every option holds **one copper chest and one golem** (see *Copper chest slots*).

- **Sliding along a wall** keeps the landing on the ring, so its arch goes straight into
  the hall: no passage. Only the corner position gets the second (side) arch.
- **Deep tops.** A straight stair is 6 cells in a line from an arch (landing + 5 treads),
  so a top on the middle cross (x or z 7..8) needs no passage. A U-stair (2 treads, a turn
  landing at walk g-3, 2 treads back) puts its top beside its landing, so a top 1 or 2 rows
  in from any ring needs none either. Every other cell needs a walled 1-wide public passage
  of at most 2 cells to its arch. So the stair top can be under any cell of the 12 x 12.
- **Small buildings:** slide the core along the front wall (in 2 or in 4), or go deep. Both
  gain chests over the corner.

## Copper chest slots

**One copper chest a vault** (USER). The 13 standard slots below are a **menu**: each
building picks the one its main level feeds most simply, so the building is never designed
round one hopper, and the vault is organised round that one slot. Every copper chest and its
hopper column sit **in a wall line**, flush with the chest fronts, never free on the floor.
The golem waits on the walk or strip in front.

**The default is slot 13** (ESTIMATE): the core wall at the stair top, 5 hoppers, the
barrel on the floor beside the stair top, no line. Every building already keeps the stair
opening clear, so this spot is always there.

**The golem-sorted bay.** A golem takes items from the copper chest and checks at most about
**10 containers** a trip, nearest first (RESEARCH: it gives up after 10 chests), so one copper
chest sorts into the **10 double chests nearest its slot**, the last column of the table. That
is the vault's golem-sorted bay; **the rest of the vault is hand-filled storage**. Put the
building's most-deposited goods in the bay (the things its workers drop off every trip) and its
bulk or rarely moved stock in the hand-filled columns. The bay is counted per chest (3 a
column: the bottom, walk and top rows), so a bay can end part-way up a column. One golem is
enough; a second on the same copper chest only adds speed, not reach.

| # | Kind | Cell | Copper chest | Hoppers (plain feed) | Golem-sorted bay: its nearest 10 double chests |
|---|---|---|---|---|---|
| 1, 2 | spacer, east wall | (13, 6), (13, 9) | g-7 | 6 | A 8 + C 2 / A 8 + B 2 |
| 3, 4 | spacer, back wall | (9, 13), (6, 13) | g-7 | 6 | B 7 + A 3 / B 8 + D 2 |
| 5 | spacer, front wall | (9, 2) | g-7 | 6 | C 6 + A 2 + D 2 |
| 6 | spacer, core face | (5, 6) | g-7 | 6 | D 6 + C 4 |
| 7-10 | L-pillar ends, front-east and back-east | (13, 3), (12, 2), (13, 12), (12, 13) | g-7 | 6 | 5 + 5 of the 2 walls |
| 11 | back-west L-pillar end | (3, 13) | g-7 | 6 | B 7 + D 3 |
| 12 | core end pillar | (6, 2) | g-7 | 6 | C 5 + D 5 |
| **13 (default)** | core wall | (4, 9) | g-6 | 5 | D 6 + B 4 (both core-face columns, the back column nearest the core, 1 of the next) |

- A **spacer slot costs no chest**: the copper chest takes the foot of the spacer pillar.
- **Picking the slot.** Start from the main level: a barrel set into a building wall straight
  over a wall slot needs no line (a full-size building's east, back and front walls stand over
  slots 1, 3 and 5); the default 13 needs only the floor cell beside the stair top. Then check
  that the slot's bay suits the goods: a slot in the middle of a wall (1 to 6) sorts one long
  bay, a corner slot (7 to 12) splits its 10 over two walls.
- If no slot fits, **a chest column may become the copper column** (it costs 3 double
  chests) (USER).
- The other core options use the same slot kinds on their own spacers, pillar ends and core
  walls; the bay is again the 10 double chests nearest the chosen slot.
- A building may still list several slots on its `chunk vault:` line (`slots 1 3 5 13`); the
  Dyehouse keeps 4 a vault while its feeds are decided.

## Feed rule

A deposit barrel can stand **anywhere on the building floor** (USER), so the building is
never designed round one hopper.

1. **Hidden where possible.** A barrel set into a building wall straight over a wall slot
   needs no line (for a full-size building: slots 1, 3 and 5 sit right under the east, back
   and front walls). A line can also run hidden at g-1 **under a building wall** (the wall
   above, the g-2 slab below), 1 hopper per cell.
2. **Anywhere else (USER):** the ceilings are all 2 blocks high, so the upper floor can
   stay intact with the hopper chain visible from underneath; that lets a line run
   anywhere in the room, at the cost of more hoppers. The first hopper sits at
   g-1 under the barrel; the line runs sideways at g-2, where it shows as a strip in the
   vault ceiling; then it drops down the pillar or wall into the slot.
3. **Length:** about **20 hoppers** per line in practice (one wall plus a turn; 100 iron).
   A line moves 2.5 items/s however long it is, more than a golem sorts, so length only costs
   iron and a few seconds of delay.

Counts: the default slot 13 uses 5 hoppers, a wall slot under a building wall 6. The feed
render shows both ways to feed a slot side by side (a building uses one): a barrel in the back
wall straight over slot 3 (6 hoppers) and an open-room barrel at (6, 6) feeding slot 1 through
13 hoppers.

## Worked example: the farmhouse cottage

The greymantle cottage module, white pale oak, on Järngård ward 1 plot (3, 2) **at its current
position** (CODE: cottage kit design
`a`). Its own cellar stair (x 10, 7 treads, iron door (9, 3)) is a standard straight core
with its landing on the front ring and an arch (10, 1) into the front hall: no move and no
passage. The vault holds **36 double chests** (bays W 9, K 9, E 9, F 3, C 3, D 3).
**Its one copper chest is CD (9, 7)**, in the core wall beside the stair, between bays C and
D (ESTIMATE): the main floor feeds it most simply, a barrel on the floor beside the stair
straight over it, its 2 hoppers hidden in the raised floor (floor blocks at y 0), no line.
Its golem sorts C 3, D 3 and the 4 nearest of E; W, K, F and the rest of E are filled by
hand. (The first draft fed 4 copper chests, E, K, CD and W, through 32 hoppers.)

This is drawn as an example only: the cottage module's own whole-plot cellar is unchanged.

## Open points

- **Golem behaviour to test in game** before copying the vault: whether a golem on the
  sunken strip (block g-7) can use the top chest (g-5) under the 1-above reach rule (if not,
  drop the strip or make the runs 2 high); nearest-first chest choice; item frames on a
  hopper face.
- City-specific points (where the hall network meets built vaults, walls and streets) live
  with the city: Järngård's are in its
  [README](../../jarngard/README.md#standard-chunk-vault).
