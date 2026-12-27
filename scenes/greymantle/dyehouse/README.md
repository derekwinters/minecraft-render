# Dyehouse (Färgargården)

A NEW DESIGN (proposal, Dec 2026) in the `greymantle` style: the workshop of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`). It
stands on **two merged plots**, (2, 1) + (2, 2), the east column's middle two
rows, and keeps everything made with dye in one building:

- the **dye room** at the front: water cauldrons for dyeing leather, crafting
  tables and dye barrels at hand;
- the **textile hall** behind it: six looms, a crafting table, wool barrels and
  the stair to the loft;
- the **golem cellar** under both, fitted from the project's golem model
  (`golem_house.u1_room`, `GOLEM_VARIANTS.md`): one column of double chests per
  colour (dye, wool, concrete), the 10 dye inputs, 7 copper chests and 7
  copper golems fed from deposit barrels on the ground floor;
- the **loft**: single chests for carpets, beds and banners, one column per
  colour;
- the **16 banners** hung over the west lane in the colour order, the ward's
  shop sign.

Derek (USER, verbatim): "I want there to be room around the buildings so even
when they are in the corner, they are not touching the wall or the corner
towers." So the building, roof included, stops `WALL_CLEARANCE` = 2 open blocks
short of the east curtain's inner face (ESTIMATE for the number; the rule is
USER), and the cellar stays under the building, never under the curtain. The
two plots' usable area is 12 x 28 (ward x 34..45, z 18..45); the Dyehouse uses
**10 x 28** (ward x 34..43). Apart from the plot rules, walking level Y 93 and
the golem model's rules, **every size is an ESTIMATE** (the tagged constants in
`dyehouse_kit.py`).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## Files

| File | What it is |
|---|---|
| `dyehouse_kit.py` | the constants, the role palette, `build()`, `footprint()`, `storage_counts()` and the cellar column map |
| `dyehouse.py` | the ten renders (below) |
| `export_dyehouse.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/dyehouse/` |
| `test_dyehouse.py` | footprint and clearance, the cellar under the building, storage counts, the colour order, every chest openable, one copper chest, golem and 5-hopper column per bay, no plain chest in golem reach outside the cellar, loft singles never side by side, stair headroom, subtle glow, vanilla export |

```
python -m blockrender scenes/greymantle/dyehouse/dyehouse.py
python scenes/greymantle/dyehouse/export_dyehouse.py [OUT_DIR]
python -m unittest scenes/greymantle/dyehouse/test_dyehouse.py
```

Renders, all `out/*.png`:

- `dyehouse_iso_front` (front-west, the banners) and `dyehouse_iso_rear`
  (back-east, the side that keeps 2 blocks to the curtain);
- `dyehouse_front`, the north gable elevation with the cellar below grade;
- the plans: `dyehouse_plan_cellar`, `dyehouse_plan_ground`,
  `dyehouse_plan_loft`;
- the cutaways: `dyehouse_cutaway_cellar`, `dyehouse_cutaway_ground`,
  `dyehouse_cutaway_loft`;
- `dyehouse_section`, at z 15 through all three levels and the roof.

## Layout (the module frame)

x runs 0..9 across the north gable (+x = east in game), y is world Y, z runs
0..27 into the building (south). In the ward's design frame the module sits at
x + 34, z + 18.

- **Shell**: stone-brick walls Y 93..102 on a cobblestone plinth, 2-thick floors,
  6-row storeys (the golem model's): cellar walking Y 87, ground Y 93, loft
  Y 99. A deepslate-tile gable roof, ridge along z, from Y 103 to Y 107,
  springing **flush from the wall line** (`EAVES = 0`) so no eave reaches into
  the 2-block gap. Windows 2 high in both long walls (z 4, 8, 15, 20, 24) and
  loft windows in both gables.
- **Doors**: a 2-wide front door in the north gable (x 7..8) beside the cellar
  stair; a side door from the west lane into the textile hall (x 0, z 14).
- **Ground floor** (the golems' drop room, barrels only): the partition at
  z 11 with a 2-wide doorway (x 4..5) splits the **dye room** (z 1..10:
  3 cauldrons, 2 crafting tables, 4 dye barrels 2 high) from the **textile
  hall** (z 12..26: 6 looms, a crafting table, 2 wool barrels, the loft stair
  at x 8, z 18..23). Seven **deposit barrels** stand over the seven copper
  chests; drop an item in the matching barrel and it falls 5 hoppers into the
  copper chest of its bay.
- **Cellar** (walking Y 87): the front vestibule (z 1) with the turned stair
  (x 2..6) and an iron door (x 1, z 2) opened by a polished blackstone button;
  then one room with chests 3 high over a sunken strip along each long wall
  (dye at Y 88, wool at Y 87, concrete at Y 86), corner L-pillars, and a pillar
  **between the bays** (z 12 and z 19). Seven bays:

  | Bay | Copper chest | Columns (front to back) |
  |---|---|---|
  | W1 | (3, 8) | white, light gray, gray |
  | W2 | (3, 15) | black, brown, red |
  | W3 | (3, 22) | orange, yellow; inputs: bone meal, ink sac, cocoa |
  | E1 | (6, 8) | lime, green, cyan |
  | E2 | (6, 15) | light blue, blue, purple |
  | E3 | (6, 22) | magenta, pink; inputs: lilac, peony, spare |
  | B (back wall x 3..6) | (4, 24) | inputs: rose bush, beetroot, sunflower, cactus, lapis, spare |

  Each colour column holds the dye on top, the wool in the middle and the
  concrete at the bottom, so one colour reads straight down. An item frame on
  every chest shows its contents (entities, placed by hand).
- **Loft** (walking Y 99): 8 columns of single chests 3 high down each long
  wall (x 1 and x 8, z 3, 5, .. 17), banner at Y 99, bed at Y 100, carpet at
  Y 101, a spruce-log pillar between every two so no two singles join. West
  wall white..yellow, east wall lime..pink, front to back. The loft floor is
  12 rows above the cellar floor, out of the golems' ~8-row vertical search
  (RESEARCH in `GOLEM_VARIANTS.md`), so plain chests are safe there. A loom and
  a crafting table for banners at the back (x 1, z 21 and 23).
- **Banners**: the 16 colours in order on the west wall's outside face
  (x -1, z 6..21), bar at Y 101, cloth Y 100..101, 7 rows over the lane.

## Storage against what was asked

| Asked | Where | Fits |
|---|---|---|
| 16 dyes, double | cellar, top row | 16 |
| 16 wools, double | cellar, middle row | 16 |
| 16 concretes, double | cellar, bottom row | 16 |
| 10 dye inputs, double | cellar, W3, E3 and B | 10, plus 2 spare |
| 16 carpets, single | loft, top row | 16 |
| 16 beds, single | loft, middle row | 16 |
| 16 banners, single | loft, bottom row | 16 |

60 double chests in the cellar (58 used, 2 spare), 48 single chests in the
loft, 7 copper chests, 7 golems, 7 deposit barrels, 35 hoppers.

## Constants (all in `dyehouse_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| WARD_X0, WARD_Z0 | 34, 18 | PLAN (plots (2, 1) + (2, 2)) |
| W, D | 10, 28 | COUNT (usable 12 less the clearance), PLAN |
| GROUND | 93 (pad Y 92) | USER (Järngård) |
| SLAB, CLEAR, STOREY | 2, 4, 6 | MODEL |
| CELLAR, LOFT, WALL_TOP, ROOF_Y0 | 87, 99, 102, 103 | MODEL, COUNT |
| EAVES, RIDGE_ROWS | 0, 5 | ESTIMATE, COUNT |
| DOOR_X, SIDE_DOOR | (7, 8), (0, 14) | ESTIMATE |
| PARTITION_Z, ARCH_X | 11, (4, 5) | ESTIMATE |
| CAULDRONS, CRAFT, DYE_BARRELS, LOOMS, HALL_BARRELS | see the kit | ESTIMATE |
| WIN_Z, GABLE_WIN | (4, 8, 15, 20, 24), (4, 5) | ESTIMATE |
| BANNER_Z0, BANNER_Y | 6, 101 | ESTIMATE |
| STAIR_U, STAIR_V, VEST_WALL_Z, IRON_DOOR | (2, 6), 1, 2, (1, 2) | MODEL |
| HIGH, LOW | 3, 86 | MODEL |
| RUN_Z, BACK_RUN | (6, 25), (3, 6) | COUNT |
| BAY_COLS | 3 | ESTIMATE (within the golems' ~10-chest check) |
| COPPER, GOLEM | see the table above | ESTIMATE |
| LOFT_CHEST_Z, LOFT_ROWS | z 3..17 step 2; banner, bed, carpet | ESTIMATE |
| LIGHTS_MAX | 16 | ESTIMATE |

## 3D files

`python scenes/greymantle/dyehouse/export_dyehouse.py` writes
`out/dyehouse/dyehouse.litematic`, `dyehouse.nbt`, `dyehouse_viewer.html` and
`dyehouse_placement.txt`. The ward has no world site yet (USER: "Ignore
placement for now"), so the files are in the **module frame**: X and Z count
from the building's north-west corner, Y is world Y. The paste corner is
**X -1, Y 84, Z 0** (the banners hang one block west of the wall; the cellar
floor slab is Y 84); box 11 x 25 x 28; 3503 blocks. Not exported (entities,
place by hand): 7 copper golems and 115 item frames.

## Decisions (open estimates for Derek)

- **2 open blocks** to the curtain and towers (`WALL_CLEARANCE`); the roof is
  flush with the walls so no eave crosses the gap.
- **10 x 28** on the two plots' 12 x 28.
- **Spacer pillars between bays only.** The model puts a pillar between every
  two columns; under a 10-wide building a long wall has 20 cells, which fits
  3 bays of 3 columns with 2 pillars, not a pillar between every column.
  Golems still see at most 9 chests per bay.
- **7 bays, 7 golems**, the inputs split over W3, E3 and the back wall.
- **Loft single chests** for carpets, beds and banners rather than golem
  sorting: all 48 fit, by hand.
- **Banners over the west lane** (they overhang the lane by 1 at Y 100..101,
  not the clearance gap, which is on the east side).
- The door positions and the partition line.
