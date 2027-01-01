# Dyehouse (Färgargården)

A design (Dec 2026) in the `greymantle` style: the workshop of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`). Above
ground it stands on **one plot**, (2, 1), the east plot of the ward's middle
row, and keeps everything made with dye in one building:

- the **dye room** at the front: water cauldrons for dyeing leather, a crafting
  table and dye barrels at hand;
- the **textile room** behind it: three looms, a crafting table, the vault
  stair and the ladder to the loft;
- the **cellar**: the full chunks of plots (2, 1) and (1, 1), side by side
  under the middle row, each fitted with the **standard vault**
  (`scenes/greymantle/vault/`, corner option) and joined by their hall under
  the lane between them: one column of double chests per colour (dye, wool, concrete),
  the 10 dye inputs, 8 copper chests and 8 copper golems fed by hoppers from
  8 deposit barrels in the building. Plot (1, 1), the middle plot, stays
  **free above ground** (a grass yard, with the second vault's own stair under
  a flush hatch);
- the **loft**: single chests for carpets, beds and banners, one column per
  colour;
- the **16 banners** hung outside in the colour order, the ward's shop sign.

Rules (USER): buildings keep open space round them, even in a corner, and
never touch the curtain or the corner towers above ground; and a building's
cellar is always the full chunk(s) of its plot, built to the standard vault
layout. If more storage is needed, the plot grows and the building above
ground gets smaller. So the building, roof included, stops `WALL_CLEARANCE` = 2
open blocks short of the east curtain's inner face (ESTIMATE for the number),
and the two vaults fill both chunks, running under the curtain (see *Ward
edge*). The building is **10 x 11** (USER; ward x 34..43, z 18..28); the cellar is
**32 x 16** (ward x 16..47, z 16..31). The ward's gate is in the east curtain
at z 30..33, so the building's back-east corner keeps 2 blocks to the gate
passage too (diagonally). Apart from the plot rules, walking level
Y 93 and the vault's rules, **every size is an ESTIMATE** (the numbers in
`dyehouse.mason.yaml`, each line's source in its comments).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.


**Directions in this README** are the module's and the ward design's (+x =
east, the front north). Färgargården stands west of ward 1, so the ward and
this building are built **mirrored east-west** in the world: there "west"
here is east, and the "east curtain" and the gate are on the west (see *3D
files*).

## Files

| File | What it is |
|---|---|
| `dyehouse.mason.yaml` | the module in Mason: a `vault house:` (two storeys, the loft floor, a flush gable along z, quoins, weathering) over two `chunk vault:` lines (the standard vault under plot (2, 1), and under plot (1, 1) with its hatch in the yard), the `vault ground:` (the grass yard, the lanes, the curtain's row left out, the sealed hall row), doors, windows, gable windows, the loft's `storage stacks:`, `house things:` (the dye room and textile room, the ridge beams, the 16 banners, the paths to the doors) and the 8 `deposit feed:` lines |
| `dyehouse.mason.toml` | its pictures (the eleven views below, their cuts and labels) and its 3D files (the module frame, the placement note) |

The Mason build is block for block the Python builder's it replaced (switch-over batch 17);
`tests/test_mason_vault_house.py` pins it and checks the feeds, the ward edge, the hatch and
the loft's single chests.

```
python -m blockrender.mason build scenes/greymantle/dyehouse/dyehouse.mason.yaml
```

Renders, all `out/*.png`:

- `dyehouse_iso_front` (front-west, the banners) and `dyehouse_iso_rear`
  (back-east, the side that keeps 2 blocks to the curtain);
- `dyehouse_front`, the north gable elevation with the vault ring below grade;
- the plans: `dyehouse_plan_cellar`, `dyehouse_plan_hoppers` (every hopper
  line from a deposit barrel to its copper chest), `dyehouse_plan_ground`,
  `dyehouse_plan_loft`;
- the cutaways: `dyehouse_cutaway_cellar`, `dyehouse_cutaway_ground`,
  `dyehouse_cutaway_loft`;
- `dyehouse_section`, a long section across the ward at z 6, looking toward
  the back, through the yard, the building and both vaults with their hall.

The pictures are drawn in the file's frame, the rulers numbered in game (x and z from the
building's north-west corner, Y world Y).

## Layout (the module frame)

x runs 0..9 across the north gable (+x = east in game), y is world Y, z runs
into the building (south): the building z 0..10, the two chunks x -18..13,
z -2..13. In the ward's design frame the module sits at x + 34, z + 18.

- **Shell**: stone-brick walls Y 93..102 on a cobblestone plinth standing on the
  vault's ceiling slab, 2-thick floors, 6-row storeys: vault walking Y 87,
  ground Y 93, loft Y 99. A deepslate-tile gable roof, ridge along z, from
  Y 103 to the ridge cap at Y 108, springing **flush from the wall line**
  (`EAVES = 0`) so no eave reaches into the 2-block gap. Windows 2 high in both
  long walls (z 4 and 8), front windows in the dye room and loft windows in
  both gables. West of the building, across the lane (x -16..-5), grass at
  Y 92 covers the second vault: the yard.
- **Doors**: a 2-wide front door in the north gable (x 4..5); a side door from
  the west lane into the textile room (x 0, z 9).
- **Ground floor** (the golems' drop room, barrels only): the partition at
  z 4 with a 2-wide doorway (x 4..5) splits the **dye room** (z 1..3: 3
  cauldrons on the west wall, a crafting table, 2 dye barrels 2 high) from the
  **textile room** (z 5..9: the (2, 1) vault stair coming up along the west
  wall with a rail, 3 looms, a crafting table, the loft ladder at x 8, z 9).
- **Deposit barrels**, one per copper chest, each with an item frame:

  | Vault, slot | Barrel (x, z) | Line | Hoppers (seen in a ceiling) |
  |---|---|---|---|
  | (2, 1) 13 | (2, 7), floor, beside the stair top | straight down | 5 |
  | (2, 1) 3 | (7, 10), back wall | down under the wall, one step back into its column | 7 (1) |
  | (2, 1) 5 | (7, 0), front wall | straight down | 6 |
  | (2, 1) 1 | (9, 5), east wall | under the east wall, into the ring | 9 (2) |
  | (1, 1) 1 | (0, 7), west wall | under the wall, across the joined hall | 14 (4) |
  | (1, 1) 13 | (0, 8), west wall | under the wall, across both vaults to the core wall | 20 (13) |
  | (1, 1) 5 | (2, 0), front wall | along the front of both vaults | 17 (6) |
  | (1, 1) 3 | (2, 10), back wall | under the wall, back one, along the back of both vaults | 18 (6) |

  96 hoppers, 32 of them seen from below. Nothing shows above ground.
- **Feed design for (1, 1).** All eight barrels stand in the building, so the
  golems' drop room stays one room and the yard stays untouched. The four
  (1, 1) lines start in the building's west, front and back walls, drop under
  the wall to the vault ceiling slab (g-2) and run west along x in it, over
  the (2, 1) vault's front and back rows or across the joined hall, to drop
  down a pillar column into the copper chest. The longest, slot 13 to the far
  core wall, is 20 hoppers (the kit's practical limit), 13 of them seen in the
  ceiling. The other choice was 4 flush barrels in the yard at g-1 over the
  (1, 1) slots (5 to 6 hoppers each, all hidden); it was not taken because it
  splits sorting into two places and fixes cells in the yard.
- **Vaults** (walking Y 87): two standard chunk vaults, corner option, the same
  turn. The (2, 1) vault's core and stair come up inside the textile room; the
  (1, 1) vault keeps its own stair to the yard hatch (ward x 19, z 23..24).
  Their halls join under the lane at ward x 31..32. In each vault, round the room from the iron door:

  | Vault | Bay C | Bay A | Bay B | Core face D |
  |---|---|---|---|---|
  | (2, 1) | white, light gray | gray, black, brown | red, orange, yellow | bone meal, ink sac, cocoa beans, rose bush, beetroot, sunflower |
  | (1, 1) | lime, green | cyan, light blue, blue | purple, magenta, pink | cactus, lapis lazuli, lilac, peony, 2 spare |

  Each colour column holds the dye on top, the wool in the middle and the
  concrete at the bottom, so one colour reads straight down. An item frame on
  every chest shows its contents (entities, placed by hand).
- **Ward edge.** The east curtain stands on module x 12..15 of the (2, 1)
  chunk.
  Its foundation, like every curtain and tower block, goes down only to g-1
  (Y 92), so the vault's ceiling slab at g-2 lies under it; the vaults leave
  the g-1 row there to the curtain. The ring and the inner hall row run under
  the curtain's inner half; the outer hall row (x 13) is **sealed with a
  1-thick stone-brick wall** from the vault floor to the cornice. No block of
  the vaults and the curtain overlap.
- **Loft** (walking Y 99, up the ladder): 16 columns of single chests 3 high,
  banner at Y 99, bed at Y 100, carpet at Y 101: white..brown down the west
  wall (x 1), red..yellow on the west face of a back-to-back island (x 4),
  lime..light blue down the east wall (x 8), blue..pink on the island's east
  face (x 5). Spruce-log pillars stand between columns along a run, and the
  island's two faces point opposite ways, so no two singles join. The island
  runs back to the back wall (z 3..9), so the way round it is at the front
  (z 1..2); the ladder comes up at x 8, z 9, behind the east wall's last post.
  The loft floor is 12 rows above the vault floor, out of the golems' ~8-row vertical
  search (RESEARCH in `GOLEM_VARIANTS.md`), so plain chests are safe there.
- **Banners**: the 16 colours in order, bar at Y 101, cloth Y 100..101, 7 rows
  over the lanes: white..yellow on the west wall's outside face (x -1,
  z 2..9), lime..pink across the north gable (z -1, x 1..8).

## Storage against what was asked

| Asked | Where | Fits |
|---|---|---|
| 16 dyes, double | vaults, top row | 16 |
| 16 wools, double | vaults, middle row | 16 |
| 16 concretes, double | vaults, bottom row | 16 |
| 10 dye inputs, double | vaults, core faces | 10, plus 2 spare |
| 16 carpets, single | loft, top row | 16 |
| 16 beds, single | loft, middle row | 16 |
| 16 banners, single | loft, bottom row | 16 |

60 double chests in the two vaults (58 used, 2 spare), 48 single chests in the
loft, 8 copper chests, 8 golems, 8 deposit barrels, 96 hoppers.

## Sizes (in `dyehouse.mason.yaml`, each with its source)

| Size | Value | Line | Source |
|---|---|---|---|
| Clearance to the curtain | 2 | the house's size and corner | ESTIMATE (the rule is USER) |
| The house's corner in the ward | x 34, z 18 | `corner` (the site is the two chunks) | PLAN (plot (2, 1), the middle-row layout) |
| Width, depth | 10, 11 | `wide`, `deep` | USER (10 wide, 11 deep; was 10 x 12); the width is also the usable 12 less the clearance |
| The vaults | (2, 1) and (1, 1), chunk corners (-2, -2) and (-18, -2) | `chunk vault` | PLAN, USER (the cellar is the full chunks) |
| Walking level | Y 93 (pad Y 92) | `level` | USER (Järngård) |
| Storeys | 6 rows, 2-thick floors: vault Y 87, ground Y 93, loft Y 99 | `tall`, `band row`, `loft row` | MODEL, COUNT |
| Walls, roof | Y 93..102, roof Y 103..107 flush (no eave), cap Y 108 | `tall`, `ridge` | ESTIMATE, COUNT |
| Curtain, sealed row | x 12, x 13 | `vault ground` | PLAN, USER (the ward-edge rule) |
| Doors | front x 4..5, side door z 9 | `house doors` | ESTIMATE |
| Partition, doorway, furniture, rail, ladder | z 4, x 4..5; see the file | `house things` | ESTIMATE |
| Windows | long walls z 4 and 8, front x 2 and 7, gable heads x 4 and 5 | `house windows`, `gable windows` | ESTIMATE |
| Banners | Y 101, west wall z 2..9, gable x 1..8 | `house things` | ESTIMATE |
| Hatch | spruce trapdoor | `chunk vault` | ESTIMATE |
| Feeds | see the table above | `deposit feed` | ESTIMATE |
| Loft columns and posts | see the file; banner, bed, carpet | `storage stacks` | ESTIMATE |

The vault's own sizes (slab, ring, hall, slots) are the standard's
(`scenes/greymantle/vault/README.md`, built by `chunk vault:`).

## 3D files

**In Färgargården the apiary stands on plot (1, 1)** (USER), over the second
vault; the module still draws that plot as its grass yard. The hatch stays
where it is, on the apiary's walk (see `scenes/jarngard/ward_dye/README.md`).

**In Färgargården the Dyehouse is built mirrored east-west** (the ward stands
west of ward 1, USER): it stands at world X 2596..2605, Z -206..-196, its
module east wall on the west (the gate side) and the yard vault to its east.
The pictures and files here show the module frame, unmirrored (the pictures
as its own 3D viewer shows it); build it from the dye ward's plan, viewer and
placement note (`scenes/jarngard/ward_dye/`), which show it mirrored, as it
stands in the ward.

The Mason build writes
`out/dyehouse/dyehouse.litematic`, `dyehouse.nbt`, `dyehouse_viewer.html` and
`dyehouse_placement.txt`. The ward has no world site yet (its placement is
open, USER), so the files are in the **module frame**: X and Z count
from the building's north-west corner, Y is world Y. The box starts at the
west chunk's corner: the paste corner is **X -18, Y 84, Z -2** (the vault floor
slab is Y 84); box 32 x 25 x 16; 3848 blocks (the paths to the doors and the
yard's grass included). Not exported (entities, place by hand):
8 copper golems and 116 item frames.

## Decisions (open estimates to confirm)

- **2 open blocks** to the curtain and towers (`WALL_CLEARANCE`); the roof is
  flush with the walls so no eave crosses the gap.
- **10 x 11 on one plot** (USER: the building smaller, then 10 wide, 11 deep) over **two standard
  chunk vaults** (USER: the cellar is always the full chunks), so the storage
  grew to the vault layout: 60 doubles, as before.
- **All deposit barrels in the building**, the (1, 1) lines west through the
  vault ceilings (see *Feed design for (1, 1)*); the longest is 20 hoppers.
- **The middle row**: Kiln house west, the open yard in the middle, the
  Dyehouse east beside the gate lane (the user's middle-row layout); the
  vaults lie side by side, so their halls join under the lane between them.
- **Plot (1, 1) free above ground**: a grass yard over the second vault, with
  its stair under a flush spruce hatch; anything built there must not dig into
  the vault's ceiling (Y 91..92).
- **11 deep, not 12** (USER, Jan 2027): the back wall moved forward from z 11 to
  z 10, the front, partition and dye room unchanged. The textile room lost its
  back row: the ladder and the third loom moved forward one (to z 9), the
  west wall's back loft post (in the new wall) went, the ridge beam ends at
  z 9 and its back lantern hangs over the island's back post. The two
  back-wall barrels moved into the new wall at (7, 10) and (2, 10) (x 2, not
  1, so the item frame is not in the side door's entry); their columns into the
  vault are unchanged, so each line drops under the wall and steps back one
  (96 hoppers, up from 93). The row the house left is grass, as round the
  rest of the house.
- **The front door moved to x 4..5** and the partition to z 4, so the (2, 1)
  vault's stair comes up inside the textile room; a **ladder** to the loft.
- **The outer hall row under the curtain is sealed**; the ring and inner row
  stay open under the curtain's inner half.
- **Loft single chests** for carpets, beds and banners rather than golem
  sorting: all 48 fit, by hand, on the two walls and a back-to-back island.
- **Banners on the west wall and the north gable** (8 each; they overhang the
  lanes by 1 at Y 100..101, not the clearance gap, which is on the east side).
