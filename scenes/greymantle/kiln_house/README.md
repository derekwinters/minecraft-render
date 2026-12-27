# Kiln house (Färgargården)

A NEW DESIGN (proposal, Dec 2026) in the `greymantle` style: the kiln of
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
tagged constants in `kiln_house_kit.py`).

## Files

| File | What it is |
|---|---|
| `kiln_house_kit.py` | the constants, `build()` and `storage_counts()`; the role palette from the Dyehouse |
| `kiln_house.py` | the nine renders (below) |
| `export_kiln_house.py` | `.litematic`, `.nbt`, the HTML viewer and the placement note in `out/kiln_house/` |
| `test_kiln_house.py` | footprint and clearance, the cellar is the full chunk and passes the vault kit's check, the ward edge (nothing at g-1 under the curtains or the tower, the sealed rows), storage counts, the colour order, every deposit barrel feeding its copper chest, no plain chest above ground, 2 furnaces with no hoppers but the vault's feeds, everything within reach, subtle glow, vanilla export |

```
python -m blockrender scenes/greymantle/kiln_house/kiln_house.py
python scenes/greymantle/kiln_house/export_kiln_house.py [OUT_DIR]
python -m unittest scenes/greymantle/kiln_house/test_kiln_house.py
```

Renders, all `out/*.png`: `kiln_house_iso_front`, `kiln_house_iso_rear`,
`kiln_house_front`, `kiln_house_plan_ground`, `kiln_house_plan_cellar`,
`kiln_house_plan_hoppers`, `kiln_house_cutaway_kiln`,
`kiln_house_cutaway_cellar` and `kiln_house_section` (at z 6 through the
2 furnaces, the chimney and the vault).

## Layout (the module frame)

x runs 0..9 across the front (+x = east in game), y is world Y, z runs 0..7
into the building (south); the chunk is x -2..13, z -2..13. In the ward's
design frame the module sits at x + 34, z + 50.

- **Shell**: one tall storey, stone-brick walls Y 93..99 on the vault's ceiling
  slab, a deepslate-tile gable roof with its ridge along x from Y 100 to Y 103,
  flush with the walls (no eave into the gap). A 2-wide door in the north wall
  (x 2..3), windows 2 high east, west and in the front wall (x 5 and 7).
- **Two furnaces** (USER: two is fine) at x 4..5 against the back wall (z 6),
  facing north, fed, fuelled and emptied by hand: no hoppers, no input or
  output barrels. Over them a brick chimney breast (Y 94..96), a smoke hood of
  stone-brick stairs and a 2 x 2 brick **chimney** in the back wall
  (x 4..5, z 6..7) up to Y 106 with a cap at Y 107.
- **The vault stair** comes up along the front wall (x 4..6, z 1) behind a
  stone-brick rail and opens at x 7, z 1, beside the door.
- **Room barrels** (above ground, not golem-sorted; barrels only, so the golems
  never touch them), every stack 3 high (Y 93..95), each filled bottom to top:
  the 16 **glazed terracotta** on the west wall (x 1, z 1..4: white..light blue,
  front to back) and on the back wall (x 2: blue, purple, magenta; x 3: pink),
  then **magenta and pink terracotta**, the 2 the vault cannot take, on top of
  the x 3 stack; the **raw stock** on the back wall beside the furnaces (x 7:
  sand, red sand, clay; x 8: clear glass, plain terracotta, fuel). A
  **crafting table** at x 6, z 6, between the furnaces and the raw stock. The
  middle of the room stays open.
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
| sand, clay, glass, fuel | kiln room barrels (back wall) | 6 |
| furnaces | kiln room | 2, by hand |

30 double chests in the vault (16 stained glass, 14 terracotta), 24 barrels in
the kiln room (16 glazed, 2 terracotta, 6 raw stock), 4 copper chests, 4
golems, 4 deposit barrels, 40 feed hoppers. **Shortfall below ground: 2**
(the vault kit has no inner spine; its corner option holds 30). The kit's
`in2` core option holds 36 and would close the gap, but it needs its own slot
and stair design under a 10 x 8 room.

## Constants (all in `kiln_house_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| WARD_X0, WARD_Z0 | 34, 50 | PLAN (plot (2, 3)) |
| W, D | 10, 8 | COUNT (usable 12 x 12 less the clearance to curtain and tower) |
| GROUND, STOREY, CELLAR | 93, 6, 87 | USER, MODEL, MODEL (the vault, g-6) |
| CHUNK | plot (2, 3), origin (-2, -2), turn 'swap' | PLAN, USER (the cellar is the full chunk) |
| CURTAIN, TOWER, SEAL | 12, 9, 13 | PLAN, PLAN, USER (the ward-edge rule) |
| WALL_TOP, ROOF_Y0, RIDGE_ROWS | 99, 100, 4 | ESTIMATE, COUNT, COUNT |
| CHIMNEY | x 4..5, z 6..7, to Y 106 (cap Y 107) | ESTIMATE |
| DOOR_X | (2, 3) | ESTIMATE |
| FURNACES, BREAST | (4, 6), (5, 6); Y 94..96 | USER (two), ESTIMATE |
| RAILS, STACKS, STACK_H, STOCK, RAW | see the kit; 3 high | ESTIMATE (USER: lower stacks fine) |
| CRAFT, WINDOWS, LAMPS | (6, 6); see the kit | ESTIMATE |
| FEEDS | see the table above | ESTIMATE |

## 3D files

`python scenes/greymantle/kiln_house/export_kiln_house.py` writes
`out/kiln_house/kiln_house.litematic`, `kiln_house.nbt`,
`kiln_house_viewer.html` and `kiln_house_placement.txt`, in the module frame
(the ward has no world site yet). The box starts at the chunk corner: paste
corner **X -2, Y 84, Z -2** (the vault floor slab is Y 84); box 16 x 24 x 16;
2035 blocks. Not exported (entities, place by hand): 4 copper golems and 34
item frames.

## Decisions (open estimates to confirm)

- **The standard vault under the whole chunk** (USER rule), replacing the old
  two-level hand-sorted cellar: golem-sorted, 30 doubles.
- **Stained glass first, then terracotta**; the 2 that do not fit (magenta,
  pink terracotta) and the glazed terracotta go to barrels in the kiln room.
  Closing the gap would take the kit's `in2` core (36) or a second plot.
- **Two furnaces by hand** (USER), not blast furnaces: blast furnaces do not
  smelt sand, clay or cactus. The hopper-fed 6-furnace bank is gone.
- **10 x 8**, one tall storey; the door moved to x 2..3 to clear the vault
  stair.
- **The outer hall rows under the curtains are sealed**; the ring and inner rows
  stay open under the curtains' inner halves and the tower.
