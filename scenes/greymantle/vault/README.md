# Standard chunk vault

The greymantle plot is one chunk, and a city built in the style digs out every chunk and fits
it with the same vault **before** its building goes up. Every vault then joins the underground hall network right
away, and the building above only has to cover a few fixed cells: the stair opening and one
deposit barrel per copper chest. It has been the standard since Dec 2026.

The vault is written in Mason. `standard_vault.mason.yaml` builds one chunk (the corner core,
the recommended copper slots) on a `vault plot:` and its sidecar draws the plan and the
cutaway (`standard_vault_iso.png`); the 7 `standard_vault_core_*.variant.toml` files
swap its `chunk vault:` line for each core option, and `standard_vault_orientations.mason.yaml`
lays out the 8 turns. `standard_vault_slots.variant.toml` (every copper slot),
`standard_vault_feed.variant.toml` (the two feeds), `standard_vault_section.mason.yaml`
(3 x 3 chunks), `standard_vault_network.mason.yaml` (3 x 2 chunks) and
`standard_vault_farmhouse.mason.yaml` with `standard_vault_farmhouse_lifted.variant.toml`
(the worked example, the cottage's Mason file stamped over its vault) hold the rest. The
site publishes only the plan, the cutaway and the lifted farmhouse
(`standard_vault_farmhouse_iso.png`), so the sheet, the core options, the copper slots, the
feeds, the section and the network are kept as sidecar cuts and sheets but not drawn (add a
name to a sidecar's `views` to draw it). Build them with
`python -m blockrender.mason build scenes/greymantle/vault`. The words, every constant
and the core layouts are in `blockrender/mason/chunk_vault.py` (`vault_house.py` reads the
lines). The buildings that stand on the standard (the Dyehouse and the Kiln house) use the
same `chunk vault:` line under a `vault house:`, with `vault ground:` and `deposit feed:`
fitting it under the building.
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
opening and the copper slots turn with it. Every option passes the rule checks: at most 9
double chests per golem, 2 clear rows over every tread, solid under every tread, every
chest column reachable from the door, and no vault cell touching the stair or landing
(golems stay behind the one iron door).

| Option | Stair top (entry) | Passage | Double chests | Golems | Notes |
|---|---|---|---|---|---|
| Corner (standard) | (3, 9) | none, 2 arches | **30** (A 9, B 9, C 6, D 6) | 4 | the west wall carries no chests |
| Out 1 | (2, 9) | none, 2 arches | 30 | 4 | the ring is the flight wall; the building's wall on that side must stand off the stair row |
| In 2 along the wall | (5, 9) | none | **36** (A 9, B 9, C 3, D 6, E 9) | 4 | the west wall gains a bay; the front bay drops to 1 column |
| In 4 along the wall | (7, 9) | none | 33 (A 9, B 9, D 6, E 9) | 4 | front bay lost |
| Middle of the wall | (8, 9) | none | 33 (A 9, B 9, D 6, E 9) | 4 | front bay lost |
| Deep, straight stair | (8, 12) | none (climbs from the side arch) | 33 (A 9, C 9, E 6, F 6, B 3) | 4 | a straight stair can climb from any of the 4 rings |
| Deep, U-stair | (8, 12) | none (against the back ring) | 33 (A 9, C 9, E 9, F 6) | 4 | the top sits beside its landing, anywhere along a wall |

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

Every copper chest and its hopper column sit **in a wall line**, flush with the chest
fronts, never free on the floor. The golem waits on the strip in front. The corner vault
offers 13 standard slots:

| # | Kind | Cell | Copper chest | Hoppers (plain feed) | Its nearest 10 double chests |
|---|---|---|---|---|---|
| 1, 2 | spacer, east wall | (13, 6), (13, 9) | g-7 | 6 | A 8 + C 2 / A 8 + B 2 |
| 3, 4 | spacer, back wall | (9, 13), (6, 13) | g-7 | 6 | B 7 + A 3 / B 8 + D 2 |
| 5 | spacer, front wall | (9, 2) | g-7 | 6 | C 6 + A 2 + D 2 |
| 6 | spacer, core face | (5, 6) | g-7 | 6 | D 6 + C 4 |
| 7-10 | L-pillar ends, front-east and back-east | (13, 3), (12, 2), (13, 12), (12, 13) | g-7 | 6 | 5 + 5 of the 2 walls |
| 11 | back-west L-pillar end | (3, 13) | g-7 | 6 | B 7 + D 3 |
| 12 | core end pillar | (6, 2) | g-7 | 6 | C 5 + D 5 |
| 13 | core wall | (4, 9) | g-6 | 5 | D 6 + B 4 |

- A **spacer slot costs no chest**: the copper chest takes the foot of the spacer pillar.
- **Recommended for the corner core: 1, 3, 5, 13** (USER). It is the only 4-slot set whose
  nearest-10 chests reach all 30 double chests (checked in `test_vault.py`). Most other
  sets with one slot per wall reach 29-30, so a building can choose.
- **About 4 copper chests per 30-36 double chests** (USER). A golem takes items from the
  nearest copper chest and puts them in one of the ~10 chests nearest it (RESEARCH: it gives
  up after 10 chests), so the copper chest defines the bay, not the golem. One golem per
  copper chest; golems can share and take turns.
- If no slot fits, **a chest column may become the copper column** (it costs 3 double
  chests) (USER).
- The other core options use the same slot kinds on their own spacers, pillar ends and core
  walls.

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

Counts: a full-size building on slots 1, 3, 5, 13 with wall barrels uses 23 hoppers (6 + 6 +
6 + 5). The feed render's open-room barrel at (6, 6) feeds slot 1 through 13 hoppers.

## Worked example: the farmhouse cottage

The greymantle cottage module, white pale oak, on Järngård ward 1 plot (3, 2) **at its current
position** (CODE: cottage kit design
`a`). Its own cellar stair (x 10, 7 treads, iron door (9, 3)) is a standard straight core
with its landing on the front ring and an arch (10, 1) into the front hall: no move and no
passage. The vault holds **36 double chests and 4 golems** (bays W 9, K 9, E 9, F 3, C 3,
D 3). Copper chests: E (11, 8), K (9, 11) and CD (9, 7) in the core walls, W (2, 9) in a
spacer. The house floor is raised (floor blocks at y 0), so every line runs hidden in the
subfloor (32 hoppers); the 2 W line hoppers under the yard need a path block over them.
With the 4 slots the copper chests reach 31 of 36 chests; an optional 5th on the front end
pillar, fed from the porch, reaches 35.

This is drawn as an example only: the cottage module's own whole-plot cellar is unchanged.

## Open points

- **Golem behaviour to test in game** before copying the vault: whether a golem on the
  sunken strip (block g-7) can use the top chest (g-5) under the 1-above reach rule (if not,
  drop the strip or make the runs 2 high); nearest-first chest choice; item frames on a
  hopper face.
- City-specific points (where the hall network meets built vaults, walls and streets) live
  with the city: Järngård's are in its
  [README](../../jarngard/README.md#standard-chunk-vault).
