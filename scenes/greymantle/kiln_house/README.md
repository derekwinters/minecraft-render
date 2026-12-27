# Kiln house (Färgargården)

A NEW DESIGN (proposal, Dec 2026) in the `greymantle` style: the kiln of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`), on
the ward's **back-east corner plot (2, 3)**, in front of the Dyehouse. It
fires everything the dye ward smelts:

- sand to **glass** (dyed into stained glass at the Dyehouse or here);
- clay to **terracotta**, terracotta to **glazed terracotta**;
- cactus to **green dye**.

Derek (USER, verbatim): "I want there to be room around the buildings so even
when they are in the corner, they are not touching the wall or the corner
towers." The plot's usable 12 x 12 is ward x 34..45, z 50..61; the east
curtain's inner face is x 46, the back curtain's z 62, and the back-east corner
tower's west and north faces x 44 and z 60. Keeping `WALL_CLEARANCE` = 2 open
blocks (ESTIMATE; the rule is USER) from all of them leaves **10 x 8** (ward
x 34..43, z 50..57), roof and chimney included; both cellar levels stay under
the building. Apart from the plot rules and walking level Y 93, **every size
is an ESTIMATE** (the tagged constants in `kiln_house_kit.py`).

## Files

| File | What it is |
|---|---|
| `kiln_house_kit.py` | the constants, `build()` and `storage_counts()`; the role palette from the Dyehouse |
| `kiln_house.py` | the nine renders (below) |
| `export_kiln_house.py` | `.litematic`, `.nbt`, the HTML viewer and the placement note in `out/kiln_house/` |
| `test_kiln_house.py` | footprint and clearance, storage counts, the colour order, every chest openable and the corners solid, the furnace bank, the ladder down both levels, subtle glow, vanilla export |

```
python -m blockrender scenes/greymantle/kiln_house/kiln_house.py
python scenes/greymantle/kiln_house/export_kiln_house.py [OUT_DIR]
python -m unittest scenes/greymantle/kiln_house/test_kiln_house.py
```

Renders, all `out/*.png`: `kiln_house_iso_front`, `kiln_house_iso_rear`,
`kiln_house_front`, `kiln_house_plan_ground`, `kiln_house_plan_cellar_1`,
`kiln_house_plan_cellar_2`, `kiln_house_cutaway_kiln`,
`kiln_house_cutaway_cellar` and `kiln_house_section` (at z 6 through the
furnace bank and the chimney).

## Layout (the module frame)

x runs 0..9 across the front (+x = east in game), y is world Y, z runs 0..7
into the building (south). In the ward's design frame the module sits at
x + 34, z + 50.

- **Shell**: one tall storey, stone-brick walls Y 93..99, a deepslate-tile
  gable roof with its ridge along x from Y 100 to Y 103, flush with the walls
  (no eave into the gap). A 2-wide door in the north wall (x 4..5), windows
  2 high east, west and either side of the door.
- **Furnace bank** (`castlekit.furnace_bank`): 6 furnaces x 2..7 against the
  back wall (z 6), facing north, in two groups of 3. Each group is fed from its
  own input barrel through a hopper line over the furnaces; the output hoppers
  under them empty into a barrel set flush at each end (x 1 and x 8). Fuel by
  hand from the front. 18 hoppers, 2 input barrels, 2 output barrels. A smoke
  hood of stone-brick stairs over the bank and a 2 x 2 brick **chimney** in the
  back wall (x 4..5, z 6..7) up to Y 106 with a cap.
- **Stock**: sand, red sand and clay barrels 2 high on the east wall (x 8,
  z 2..4), a crafting table on the west wall (x 1, z 4).
- **Cellars**: a ladder in the front-west corner (x 1, z 1) down to **two
  levels**, walking Y 87 and Y 81. Each level is inside x 1..8, z 1..6 with the
  corners solid and chests 3 high round the walls: 9 double-chest columns, one
  per colour, **stained glass on top, terracotta in the middle, glazed
  terracotta at the bottom**. Level 1 holds white..yellow and a raw column
  (sand, red sand, clay); level 2 holds lime..pink and a raw column (clear
  glass, plain terracotta, fuel). Item frames on every chest (place by hand).

## Storage against what was asked

| Asked | Fits |
|---|---|
| 16 stained glass, double | 16 |
| 16 terracotta, double | 16 |
| 16 glazed terracotta, single | 16, as double chests (the 3-high columns are doubles) |
| sand and clay storage | barrels on the kiln floor, plus 6 raw-stock doubles in the cellars |
| furnaces | 6, hopper-fed |

54 double chests in all (48 colour, 6 raw).

## Constants (all in `kiln_house_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| WARD_X0, WARD_Z0 | 34, 50 | PLAN (plot (2, 3)) |
| W, D | 10, 8 | COUNT (usable 12 x 12 less the clearance to curtain and tower) |
| GROUND, STOREY | 93, 6 | USER, MODEL |
| LEVELS | Y 87, Y 81 | COUNT |
| WALL_TOP, ROOF_Y0, RIDGE_ROWS | 99, 100, 4 | ESTIMATE, COUNT, COUNT |
| CHIMNEY | x 4..5, z 6..7, to Y 106 | ESTIMATE |
| DOOR_X | (4, 5) | ESTIMATE |
| BANK_Z, BANK_X0, GROUPS | 6, 2, 2 x 3 furnaces | ESTIMATE |
| STOCK, CRAFT, LADDER, WINDOWS | see the kit | ESTIMATE |
| LEVEL_COLOURS, RUNS, SOLID, ROWS, RAW | see the kit | ESTIMATE |

## 3D files

`python scenes/greymantle/kiln_house/export_kiln_house.py` writes
`out/kiln_house/kiln_house.litematic`, `kiln_house.nbt`,
`kiln_house_viewer.html` and `kiln_house_placement.txt`, in the module frame
(the ward has no world site yet). Paste corner **X 0, Y 79, Z 0** (the lower
cellar's floor slab is Y 79); 1308 blocks. Not exported: 54 item frames
(entities, place by hand).

## Decisions (open estimates for Derek)

- **No golems here.** A 10 x 8 room is too small for the golem model's copper
  chests, golems and walking strip, so the cellars are **hand-sorted**, two
  levels down a ladder.
- **Glazed terracotta in double chests** (asked as singles): the 3-high colour
  columns are doubles, which gives room to spare.
- **Furnaces, not blast furnaces**: blast furnaces do not smelt sand, clay or
  cactus. Fuel by hand.
- **Ladder** to the cellars rather than a stair (a stair would take a third of
  a 10 x 8 floor).
- **10 x 8**, one tall storey; the door position.
- The lower cellar is 1 block clear of the corner tower's footprint, not under
  it (the tower's foundation is only one row deep).
