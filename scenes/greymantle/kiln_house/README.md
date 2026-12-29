# Kiln house (Färgargården)

A design (Dec 2026) in the `greymantle` style: the kiln of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`), on
the ward's **back-east corner plot (2, 3)**, in front of the Dyehouse. It
fires everything the dye ward smelts:

- sand to **glass** (dyed into stained glass at the Dyehouse or here);
- clay to **terracotta**, terracotta to **glazed terracotta**;
- cactus to **green dye**.

Rules (USER): buildings keep open space round them, even in a corner, and
never touch the curtain or the corner towers above ground; and a building's
cellar is always the full chunk of its plot, built to the standard vault
layout. The plot's usable 12 x 12 is ward x 34..45, z 50..61; the east
curtain's inner face is x 46, the back curtain's z 62, and the back-east corner
tower's west and north faces x 44 and z 60. Keeping `WALL_CLEARANCE` = 2 open
blocks (ESTIMATE; the rule is USER) from all of them leaves **10 x 8** (ward
x 34..43, z 50..57), roof and chimney included. Below it the **standard chunk
vault** fills plot (2, 3)'s whole chunk (ward x 32..47, z 48..63), running
under both curtains and the tower (see *Ward edge*). Apart from the plot rules,
walking level Y 93 and the vault's rules, **every size is an ESTIMATE** (the
numbers in `kiln_house.mason.yaml`, each line's source in its comments).

## Files

| File | What it is |
|---|---|
| `kiln_house.mason.yaml` | the module in Mason: a `vault house:` (walls, flush gable, quoins, weathering) over one `chunk vault:` (the standard vault, turned `swap`), its `vault ground:`, doors, windows, gable vents, `storage stacks:` (the barrel stacks), `house things:` (the furnaces and their hoppers, the chimney, the rail, the grass and path round it) and the 4 `deposit feed:` lines |
| `kiln_house.mason.toml` | its pictures (the nine views below, their cuts and labels) and its 3D files (the module frame, the placement note) |

The Mason build is block for block the Python builder's it replaced (switch-over batch 17);
`tests/test_mason_vault_house.py` pins it and checks the feeds, the ward edge and the furnaces.

```
python -m blockrender.mason build scenes/greymantle/kiln_house/kiln_house.mason.yaml
```

Renders, all `out/*.png`: `kiln_house_iso_front`, `kiln_house_iso_rear`,
`kiln_house_front`, `kiln_house_plan_ground`, `kiln_house_plan_cellar`,
`kiln_house_plan_hoppers`, `kiln_house_cutaway_kiln`,
`kiln_house_cutaway_cellar` and `kiln_house_section` (at z 6 through the
2 furnaces, the chimney and the vault). The pictures are drawn in the file's frame,
the rulers numbered in game (x and z from the building's north-west corner, Y world Y).

## Layout (the module frame)

x runs 0..9 across the front (+x = east in game), y is world Y, z runs 0..7
into the building (south); the chunk is x -2..13, z -2..13. In the ward's
design frame the module sits at x + 34, z + 50.

- **Shell**: one tall storey, stone-brick walls Y 93..99 on the vault's ceiling
  slab, a deepslate-tile gable roof with its ridge along x from Y 100 to Y 103,
  flush with the walls (no eave into the gap). A 2-wide door in the north wall
  (x 2..3), windows 2 high east, west and in the front wall (x 5 and 7).
- **Two furnaces** (USER: two is fine) at x 4..5 against the back wall (z 6),
  facing north. Each has a **hopper above it** (Y 94, pointing down: the items
  to smelt) and a **hopper on its outer side** (x 3 pointing east, x 6
  pointing west: the fuel), all four loaded by hand from the room; no output
  hopper, the furnaces are emptied by hand. Over them a brick chimney breast
  (Y 95..96), a smoke hood of stone-brick stairs and a 2 x 2 brick
  **chimney** in the back wall (x 4..5, z 6..7) up to Y 106 with a cap at
  Y 107.
- **The vault stair** comes up along the front wall (x 4..6, z 1) behind a
  stone-brick rail and opens at x 7, z 1, beside the door.
- **Room barrels** (above ground, not golem-sorted; barrels only, so the golems
  never touch them), each stack filled bottom to top: the 16 **glazed
  terracotta** 4 high on the west wall (x 1, z 1..4: white..black, brown..yellow,
  lime..light blue, blue..pink, front to back); **magenta and pink
  terracotta**, the 2 the vault cannot take, 2 high on the back wall (x 2,
  beside the west fuel hopper); the **raw stock** 3 high on the east wall
  (x 8, z 5: sand, red sand, clay; z 6: clear glass, plain terracotta, fuel).
  A **crafting table** on the east wall at z 4; x 8, z 2..3 stay clear as the
  way to the vault stair. The middle of the room stays open.
- **Deposit barrels**, one per copper chest, each with an item frame:

  | Slot | Barrel (x, z) | Line | Hoppers (seen) |
  |---|---|---|---|
  | 13 | (7, 2), floor, at the stair top | straight down | 5 |
  | 5 | (0, 5), west wall | under the west wall | 8 |
  | 3 | (9, 1), east wall | under the east wall, into the ring | 14 (2) |
  | 1 | (1, 7), back wall, by outlet A | under the back wall, across the ceiling | 13 (6) |

  40 hoppers, 8 seen in the vault ceiling; nothing shows above ground.
- **Vault** (walking Y 87): the standard chunk vault, corner option, turned so
  its core and stair sit under the kiln room. 30 double chests, 3 high,
  numbered round the room from the iron door:

  | Column | Bay | Top, middle, bottom |
  |---|---|---|
  | 1, 2 | C | white, light gray, gray / black, brown, red stained glass |
  | 3, 4, 5 | A | orange .. lime / green .. light blue / blue, purple, magenta stained glass |
  | 6 | B | pink stained glass; white, light gray terracotta |
  | 7, 8 | B | gray, black, brown / red, orange, yellow terracotta |
  | 9, 10 | D (core face) | lime, green, cyan / light blue, blue, purple terracotta |

  4 copper chests and golems in wall slots 1, 3, 5 and 13. Item frames on every
  chest (place by hand).
- **Ward edge.** The east curtain covers module x 12..15, the back curtain
  z 12..15, and the corner tower's one-row foundation x 9.. and z 9..; every
  curtain and tower block goes down only to g-1 (Y 92), so the vault's ceiling
  slab at g-2 lies under them and the vault leaves the g-1 row there to them.
  The ring and inner hall rows run under the curtains' inner halves and the
  tower's footprint; the outer hall rows (x 13 and z 13) are **sealed with a
  1-thick stone-brick wall**. No block of the vault and the curtain or tower
  overlap.

## Storage against what was asked

| Asked | Where | Fits |
|---|---|---|
| 16 stained glass, double | vault | 16 |
| 16 terracotta, double | vault 14; kiln room barrels 2 (magenta, pink) | 16 |
| 16 glazed terracotta | kiln room barrels | 16 |
| sand, clay, glass, fuel | kiln room barrels (east wall) | 6 |
| furnaces | kiln room | 2, a hopper above and one beside each |

30 double chests in the vault (16 stained glass, 14 terracotta), 24 barrels in
the kiln room (16 glazed, 2 terracotta, 6 raw stock), 4 copper chests, 4
golems, 4 deposit barrels, 40 feed hoppers. **Shortfall below ground: 2**
(the vault kit has no inner spine; its corner option holds 30). The kit's
`in2` core option holds 36 and would close the gap, but it needs its own slot
and stair design under a 10 x 8 room.

## Sizes (in `kiln_house.mason.yaml`, each with its source)

| Size | Value | Line | Source |
|---|---|---|---|
| Clearance to the curtain and tower | 2 | the house's size and corner | ESTIMATE (the rule is USER) |
| The house's corner in the ward | x 34, z 50 | `corner` (the site is the plot's chunk) | PLAN (plot (2, 3)) |
| Width, depth | 10, 8 | `wide`, `deep` | COUNT (usable 12 x 12 less the clearance) |
| Walking level, vault walk | Y 93, Y 87 | `level`; the standard vault | USER, MODEL |
| The vault | plot (2, 3)'s chunk, turned `swap` | `chunk vault` | PLAN, USER (the cellar is the full chunk) |
| Curtain, tower, sealed rows | x 12 / z 12, from 9 9; x 13 / z 13 | `vault ground` | PLAN, USER (the ward-edge rule) |
| Walls, roof | 7 tall (Y 93..99), roof Y 100..103, cap Y 104 | `tall`, `ridge` | ESTIMATE, COUNT |
| Chimney | x 4..5, z 6..7, to Y 106 (cap Y 107) | `house things` | ESTIMATE |
| Door | x 2..3 | `house doors` | ESTIMATE |
| Furnaces, breast | (4, 6), (5, 6); Y 95..96 | `house things` | USER (two), ESTIMATE |
| Furnace hoppers | over each furnace (down); (3, 6) east, (6, 6) west | `house things` | USER |
| Barrel stacks | 4, 2 and 3 high | `storage stacks` | ESTIMATE |
| Crafting table, windows, lanterns | (8, 4); see the file | `house things`, `house windows` | ESTIMATE |
| Feeds | see the table above | `deposit feed` | ESTIMATE |

## 3D files

The Mason build writes
`out/kiln_house/kiln_house.litematic`, `kiln_house.nbt`,
`kiln_house_viewer.html` and `kiln_house_placement.txt`, in the module frame
(the ward has no world site yet). The box starts at the chunk corner: paste
corner **X -2, Y 84, Z -2** (the vault floor slab is Y 84); box 16 x 24 x 16;
2037 blocks. Not exported (entities, place by hand): 4 copper golems and 34
item frames.

## Decisions (open estimates to confirm)

- **The standard vault under the whole chunk** (USER rule), replacing the old
  two-level hand-sorted cellar: golem-sorted, 30 doubles.
- **Stained glass first, then terracotta**; the 2 that do not fit (magenta,
  pink terracotta) and the glazed terracotta go to barrels in the kiln room.
  Closing the gap would take the kit's `in2` core (36) or a second plot.
- **Two furnaces** (USER), each with a hopper above and one on its outer side,
  loaded by hand; not blast furnaces, which do not smelt sand, clay or cactus.
  The 6-furnace bank and its hopper lines are gone.
- **10 x 8**, one tall storey; the door moved to x 2..3 to clear the vault
  stair.
- **The outer hall rows under the curtains are sealed**; the ring and inner rows
  stay open under the curtains' inner halves and the tower.
