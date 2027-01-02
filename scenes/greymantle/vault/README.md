# Standard chunk vault

The greymantle plot is one chunk, and a city built in the style digs out every chunk and fits
it with the same vault **before** its building goes up. Every vault then joins the underground hall network right
away, and the building above only has to cover the stair opening; its one copper chest goes in
a chest column it picks from its own main level. It has been the standard since Dec 2026.

The vault is written in Mason. `standard_vault.mason.yaml` builds one chunk (the corner core,
an example copper column, A2, fed from a barrel in the room) on a `vault plot:` and its sidecar
draws the plan and the cutaway (`standard_vault_iso.png`); the 7 `standard_vault_core_*.variant.toml` files
swap its `chunk vault:` line for each core option, and `standard_vault_orientations.mason.yaml`
lays out the 8 turns. `standard_vault_copper_columns.variant.toml` (the 10 chest columns, the
menu of copper columns), `standard_vault_feed.variant.toml` (the example's drop point, line,
hopper column, copper chest and iron door in a plan and a section), `standard_vault_section.mason.yaml`
(3 x 3 chunks), `standard_vault_network.mason.yaml` (3 x 2 chunks) and
`standard_vault_farmhouse.mason.yaml` with `standard_vault_farmhouse_lifted.variant.toml`
(the worked example, the cottage's Mason file stamped over its vault) hold the rest. The
site publishes only the plan, the cutaway and the lifted farmhouse
(`standard_vault_farmhouse_iso.png`), so the sheet, the core options, the copper column menu,
the feed plans (the example's and the farmhouse's) and section, the section and the network are
kept as sidecar cuts and sheets but not drawn (add a
name to a sidecar's `views` to draw it). Build them with
`python -m blockrender.mason build scenes/greymantle/vault`. The words, every constant
and the core layouts are in `blockrender/mason/chunk_vault.py` (`vault_house.py` reads the
lines). The buildings that stand on the standard (the Dyehouse and the Kiln house) use the
same `chunk vault:` line under a `vault house:`, with `vault ground:` and `deposit feed:`
fitting it under the building. A `chunk vault:` line names its copper column (`copper column D2`);
a line that names none gets no copper chest (the core options, the section and the network).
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
opening and the chest columns turn with it. Every option passes the rule checks: at most 36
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

Every option holds **one copper chest and one golem** (see *The copper column*).

- **Sliding along a wall** keeps the landing on the ring, so its arch goes straight into
  the hall: no passage. Only the corner position gets the second (side) arch.
- **Deep tops.** A straight stair is 6 cells in a line from an arch (landing + 5 treads),
  so a top on the middle cross (x or z 7..8) needs no passage. A U-stair (2 treads, a turn
  landing at walk g-3, 2 treads back) puts its top beside its landing, so a top 1 or 2 rows
  in from any ring needs none either. Every other cell needs a walled 1-wide public passage
  of at most 2 cells to its arch. So the stair top can be under any cell of the 12 x 12.
- **Small buildings:** slide the core along the front wall (in 2 or in 4), or go deep. Both
  gain chests over the corner.

## The copper column

**One copper chest a vault** (USER), **in the vault room, behind the iron door**, where the
golems live, so they stay inside. The chest columns stay in their standard places (the plan);
each building turns **one of them into its copper column**, picked from where its **main level**
puts the drop point (the deposit barrel), so the main level is never designed round one hopper
(USER). Columns are named by bay and number along the run: A1..A3 (the right wall), B1..B3
(the back wall), C1, C2 (the front wall), D1, D2 (the core's face); the copper column menu
(`standard_vault_copper_columns.variant.toml`, a sidecar cut not drawn by default) lists them. In a `chunk vault:` line:
`copper column D2` (its hoppers behind the column's first cell along the run; `cell 2` for the
other), with its `line` and `barrel at` on a vault plot, or a `deposit feed:` line under a
vault house (`deposit feed: vault 1, column D2, barrel at 5 2, line ...`). A line with no
copper column gets none.

- **The copper chest** (ESTIMATE on the USER rule): a **double copper chest at the column's
  foot**, the bottom chest row (g-7), the row of the sunk strip's walk, where a golem on the
  strip reaches it like every bottom chest of the vault. Its **golem waits on the strip in
  front**. The column's **other 2 double chests stay** over it (a chest opens under a chest),
  so it **costs 1 double chest** (30 to 29 in the corner vault).
- **The hopper column comes in from behind** (USER): it replaces the column of wall directly
  behind the copper column, the ring behind A, B and C, the core wall behind D, from g-1 (or
  the line's end at g-2) down to g-7; the last hopper points sideways into the chest's back.
  It takes the place of that cell's frame band (g-4) and cornice (g-3), so **2 hoppers show
  over the column on the vault side**; behind a ring column, **4 hoppers (g-6..g-3) also show
  on the hall side** of the 1-thick ring, a strip 1 wide and 4 tall in the deepslate bricks
  where the tile course would be (USER: acceptable). Behind D1 or D2 the core wall faces the
  stair, so a hopper can show over a low tread (D1) or at the stair top (D2, at g-2 and g-1
  when the barrel stands over it); the Kiln house's and the farmhouse's lines keep theirs hidden.
- **The iron door** stays where the core puts it (a proposed follow-up: see *Open points*).

**Two rows first, the third later** (USER). A vault is built with its chests **2 high** (the
bottom row g-7 and the middle row g-6); the **third row** (g-5) is a **later expansion**, not
needed from the start. Most vaults start with **10 or fewer double chests**, built column by
column; the renders draw the full build, 3 high, and label the top row as the later expansion.
(Over the strip a golem could not use the third row anyway: it reaches at most 1 block above
its own, RESEARCH.)

**The golem bay.** A golem takes items from the copper chest and puts them only into a chest
that is empty or already holds that item, trying the nearest chest it has not tried each time;
after **10 misses** it wanders a few seconds and then tries other chests, so **farther chests
are still sorted, only more slowly** (RESEARCH, USER). So the rule (USER):

> **The copper column's 10 nearest chests in the lower two rows hold the building's main
> goods, each seeded with one item, no spare chest among them; further chests and the third
> row are overflow, sorted more slowly or filled by hand.**

Nearest is walking distance on the room floor and the strip from the golem's cell to the
column's front. A spare (empty) chest among the nearest 10 would take every item the golem
cannot place, so none is left there; an item with no chest of its own waits in the copper
chest until the golem finds a chest for it or a hand takes it. One golem is enough for most
vaults, which give it little to do (USER). **A busy vault (e.g. the stonemason) gets a second
golem at the same copper chest so it empties faster; everything else keeps one** (USER): the
same copper chest and hopper line, only a second golem on the strip beside the first. A vault names its bay's goods on its `chunk vault:`
line (`bay holding: [...]`, exactly 10, nearest first, and optionally `overflow holding: [...]`
for the further chests, the lower rows first, then the third row); the library checks the
count. The bay of each column (corner core, hoppers behind the first cell; nearest first,
double chests; `cell 2` can change the outer columns of the bay, as in the Kiln house):

| Copper column | Wall behind | Golem bay (10 lower-row double chests) | Further lower-row chests | Third row (later) |
|---|---|---|---|---|
| A1 / A2 / A3 | ring, right wall | A1 1 + C2 2 + A2 2 + C1 2 + A3 2 + D1 1 / A2 1 + A1 2 + A3 2 + C2 2 + B1 2 + D2 1 / A3 1 + A2 2 + B1 2 + A1 2 + B2 2 + C2 1 | 9 | 10 |
| B1 / B2 / B3 | ring, back wall | B1 1 + A3 2 + B2 2 + A2 2 + B3 2 + A1 1 / B2 1 + B1 2 + B3 2 + A3 2 + D2 2 + A2 1 / B3 1 + B2 2 + B1 2 + D2 2 + A3 2 + D1 1 | 9 | 10 |
| C1 / C2 | ring, front wall | C1 1 + D1 2 + C2 2 + D2 2 + A1 2 + A2 1 / C2 1 + C1 2 + A1 2 + D1 2 + A2 2 + D2 1 | 9 | 10 |
| D1 / D2 | core wall | D1 1 + C1 2 + D2 2 + C2 2 + A1 2 + A2 1 / D2 1 + D1 2 + C1 2 + A2 2 + B2 2 + B3 1 | 9 | 10 |

The copper column gives its bottom chest up to the copper chest and counts only its middle
chest. A vault that starts with 10 or fewer double chests has no further chests yet: every
chest it has is in the bay. The example's bay (A2) is labelled generically, "main goods
1..10", and the rest "further chest" or "third row, later expansion".

- **Picking the column.** Start from the main level: put the deposit barrel where the
  building's workers drop their goods, then pick the chest column nearest it, or the one whose
  bay suits the goods. A core-face column (D) suits a barrel beside the stair top; a ring
  column a barrel against the building's wall over it or out in the room.
- The other core options use the same rule on their own columns; a building with a core of its
  own (the farmhouse) names its own bays.
- **Older wall slots.** The 13-slot menu the vault was drawn with first (copper chests in
  spacers, pillar ends and the core wall) is kept in the library for the buildings that still
  list slots: the Dyehouse keeps 4 a vault (`slots 1 3 5 13`) while its feeds are decided.

## Feed rule

A deposit barrel can stand **anywhere on the building floor** (USER), so the building is
never designed round one hopper.

1. **The first hopper** sits at g-1 under the barrel.
2. **The line** runs sideways at g-1 or g-2 **along the vault ceiling under the upstairs
   floor** (USER) to the top of the wall column behind the copper column, then down it. At
   g-1 it hides under a building wall (the wall above, the g-2 slab below); anywhere else it
   runs at g-2, where it shows as a strip in the vault ceiling and the floor above stays whole
   (USER: the ceilings are 2 high, so the chain may show from underneath).
3. **Length:** about **20 hoppers** per line in practice (100 iron). A line moves 2.5 items/s
   however long it is, more than a golem sorts, so length only costs iron and a few seconds of
   delay.

Counts: the example (A2, a barrel in the middle of the room) uses 12 hoppers (1 under the
barrel, 5 along g-2, 6 down the ring); a barrel against a full-size building's wall over a
ring column about 8; the Kiln house (D2, barrel beside the stair top) 8; the farmhouse (D1) 9.
The feed sidecar (`standard_vault_feed.variant.toml`, not drawn by default: add `feed` or
`feed_section` to its `views`) shows the example in a plan and a section: the drop point, the
line, the hopper column, the copper chest, the iron door and the golem bay together.

## Worked example: the farmhouse cottage

The greymantle cottage module, white pale oak, on Järngård ward 1 plot (3, 2) **at its current
position** (CODE: cottage kit design
`a`). Its own cellar stair (x 10, 7 treads, iron door (9, 3)) is a standard straight core
with its landing on the front ring and an arch (10, 1) into the front hall: no move and no
passage. The vault holds **35 double chests** (bays W 9, K 9, E 9, F 3, C 3, D 2 over the
copper chest). **Its copper column is D1** (ESTIMATE), the core face beside the stair, inside
the iron door: the cottage's main floor has one free cell for a deposit barrel, beside the
stair top by the kitchen, over the core wall. A hopper under it in the raised floor, one down
to g-2, a step back into the core wall behind D1 and down it: **9 hoppers, none seen**. Its
golem bay holds the crops in the lower two rows, nearest first: **D1** wheat (over the copper
chest); **C1** potato, carrot; **K2** beetroot, beetroot seeds; **W2** pumpkin, melon slice;
**F1** wheat seeds, pumpkin seeds; **K1** sugar cane (bottom chest). The rest of the vault
(further chests and the third row, a later expansion) is overflow. (The first draft fed 4
copper chests through 32 hoppers; the next one copper chest in the core wall, CD, which was not a
chest column.) The farmhouse sidecar's `feed` cut (not drawn by default) draws the barrel, the
line, the hopper column, the copper chest, the iron door and the golem bay in one plan.

This is drawn as an example only: the cottage module's own whole-plot cellar is unchanged.

## Open points

- **Golem behaviour to test in game** before copying the vault: that it tries the 10 bay chests
  nearest first by walking distance as drawn, and how much slower the further chests fill after
  its 10 misses; that a seeded chest keeps its item with no spare chest among the nearest 10;
  whether a golem on the strip can use a third-row chest once that row is built; item frames
  on a hopper face.
- **The iron door in a chest column** (proposed follow-up, USER: less important): move the iron
  door into another of the vault's columns, so the copper column, the chests and the door all
  stand in the same standard places. Not done here: it means redrawing the core and its
  landing.
- City-specific points (where the hall network meets built vaults, walls and streets) live
  with the city: Järngård's are in its
  [README](../../jarngard/README.md#standard-chunk-vault).
