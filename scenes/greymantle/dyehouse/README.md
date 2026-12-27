# Dyehouse (Färgargården)

A NEW DESIGN (proposal, Dec 2026) in the `greymantle` style: the workshop of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`). Above
ground it stands on **one plot**, (2, 1), the east column's second row, and
keeps everything made with dye in one building:

- the **dye room** at the front: water cauldrons for dyeing leather, a crafting
  table, dye barrels at hand and the cellar stair;
- the **textile room** behind it: three looms, a crafting table, the seven
  deposit barrels and the ladder to the loft;
- the **golem cellar**, fitted from the project's golem model
  (`golem_house.u1_room`, `GOLEM_VARIANTS.md`): one column of double chests per
  colour (dye, wool, concrete), the 10 dye inputs, 7 copper chests and 7
  copper golems fed by hoppers from the deposit barrels. It keeps its full
  10 x 28 and runs on under plot (2, 2) behind the building, which stays
  **free above ground** (a grass yard);
- the **loft**: single chests for carpets, beds and banners, one column per
  colour;
- the **16 banners** hung outside in the colour order, the ward's shop sign.

Rule (USER): buildings keep open space round them, even in a corner, and never
touch the curtain or the corner towers. So the building, roof included, stops `WALL_CLEARANCE` = 2 open blocks
short of the east curtain's inner face (ESTIMATE for the number; the rule is
USER), and the cellar stays inside the same x range, never under the curtain.
The building is **10 x 12** (ward x 34..43, z 18..29); the cellar is **10 x 28**
(ward x 34..43, z 18..45). Apart from the plot rules, walking level Y 93 and
the golem model's rules, **every size is an ESTIMATE** (the tagged constants in
`dyehouse_kit.py`).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## Files

| File | What it is |
|---|---|
| `dyehouse_kit.py` | the constants, the role palette, `build()`, `footprint()`, `storage_counts()` and the cellar column map |
| `dyehouse.py` | the eleven renders (below) |
| `export_dyehouse.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/dyehouse/` |
| `test_dyehouse.py` | footprint and clearance, the cellar under the building, storage counts, the colour order, every chest openable, one copper chest and golem per bay fed by an unbroken hopper line from a deposit barrel inside the building, the yard free above ground, no plain chest in golem reach outside the cellar, loft singles never joined, stair and ladder headroom, subtle glow, vanilla export |

```
python -m blockrender scenes/greymantle/dyehouse/dyehouse.py
python scenes/greymantle/dyehouse/export_dyehouse.py [OUT_DIR]
python -m unittest scenes/greymantle/dyehouse/test_dyehouse.py
```

Renders, all `out/*.png`:

- `dyehouse_iso_front` (front-west, the banners) and `dyehouse_iso_rear`
  (back-east, the side that keeps 2 blocks to the curtain);
- `dyehouse_front`, the north gable elevation with the cellar below grade;
- the plans: `dyehouse_plan_cellar`, `dyehouse_plan_hoppers` (the hopper
  lines along the cellar ceiling), `dyehouse_plan_ground`, `dyehouse_plan_loft`;
- the cutaways: `dyehouse_cutaway_cellar`, `dyehouse_cutaway_ground`,
  `dyehouse_cutaway_loft`;
- `dyehouse_section`, a long section at x 4 through the building, the yard
  and the cellar under both.

## Layout (the module frame)

x runs 0..9 across the north gable (+x = east in game), y is world Y, z runs
into the building (south): the building z 0..11, the cellar z 0..27. In the
ward's design frame the module sits at x + 34, z + 18.

- **Shell**: stone-brick walls Y 93..102 on a cobblestone plinth, 2-thick floors,
  6-row storeys (the golem model's): cellar walking Y 87, ground Y 93, loft
  Y 99. A deepslate-tile gable roof, ridge along z, from Y 103 to the ridge cap
  at Y 108, springing **flush from the wall line** (`EAVES = 0`) so no eave
  reaches into the 2-block gap. Windows 2 high in both long walls (z 4 and 8),
  front windows in the dye room and loft windows in both gables. Behind the
  building (z 12..27) the cellar's roof slab is covered by grass at Y 92: the
  yard, free to build on lightly or leave open.
- **Doors**: a 2-wide front door in the north gable (x 7..8) beside the cellar
  stair; a side door from the west lane into the textile room (x 0, z 8).
- **Ground floor** (the golems' drop room, barrels only): the partition at
  z 6 with a 2-wide doorway (x 4..5) splits the **dye room** (z 1..5: the
  cellar stair along the front, 3 cauldrons, a crafting table, 2 dye barrels
  2 high) from the **textile room** (z 7..10: 3 looms, a crafting table, the
  loft ladder at x 8, z 10). Seven **deposit barrels** stand in the textile
  room, each with an item frame on top: W1 and E1 at z 8 and the other five
  along the back wall (z 10).
- **Hoppers**: W1 and E1 stand straight over their copper chests and drop 5
  hoppers. The other five drop 2 through the floor and run as **hopper lines
  along the cellar ceiling** at Y 90 (the cornice row, over head height) back
  over the aisle and the west strip to their copper chests, then drop 2 into
  them: W2 and E2 10 hoppers, W3 and E3 18, B 21; 87 in all. Every line is
  buried in the cellar; nothing shows above the yard.
- **Cellar** (walking Y 87): the front vestibule (z 1) with the turned stair
  (x 2..6) and an iron door (x 1, z 2) opened by a polished blackstone button;
  then one room with chests 3 high over a sunken strip along each long wall
  (dye at Y 88, wool at Y 87, concrete at Y 86), corner L-pillars, and a pillar
  **between the bays** (z 12 and z 19). Seven bays:

  | Bay | Deposit barrel | Copper chest | Columns (front to back) |
  |---|---|---|---|
  | W1 | (3, 8) | (3, 8) | white, light gray, gray |
  | W2 | (3, 10) | (3, 15) | black, brown, red |
  | W3 | (4, 10) | (3, 22) | orange, yellow; inputs: bone meal, ink sac, cocoa |
  | E1 | (6, 8) | (6, 8) | lime, green, cyan |
  | E2 | (6, 10) | (6, 15) | light blue, blue, purple |
  | E3 | (5, 10) | (6, 22) | magenta, pink; inputs: lilac, peony, spare |
  | B (back wall x 3..6) | (2, 10) | (4, 24) | inputs: rose bush, beetroot, sunflower, cactus, lapis, spare |

  Each colour column holds the dye on top, the wool in the middle and the
  concrete at the bottom, so one colour reads straight down. An item frame on
  every chest shows its contents (entities, placed by hand).
- **Loft** (walking Y 99, up the ladder): 16 columns of single chests 3 high,
  banner at Y 99, bed at Y 100, carpet at Y 101: white..brown down the west
  wall (x 1), red..yellow on the west face of a back-to-back island (x 4),
  lime..light blue down the east wall (x 8), blue..pink on the island's east
  face (x 5). Spruce-log pillars stand between columns along a run, and the
  island's two faces point opposite ways, so no two singles join. The loft
  floor is 12 rows above the cellar floor, out of the golems' ~8-row vertical
  search (RESEARCH in `GOLEM_VARIANTS.md`), so plain chests are safe there.
- **Banners**: the 16 colours in order, bar at Y 101, cloth Y 100..101, 7 rows
  over the lanes: white..yellow on the west wall's outside face (x -1,
  z 2..9), lime..pink across the north gable (z -1, x 1..8).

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
loft, 7 copper chests, 7 golems, 7 deposit barrels, 87 hoppers. Nothing moved
out of the building when it shrank: every chest kept its place in the cellar,
and the loft still holds all 48 singles.

## Constants (all in `dyehouse_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| WARD_X0, WARD_Z0 | 34, 18 | PLAN (plot (2, 1); the cellar runs on under (2, 2)) |
| W, DB, D | 10, 12, 28 | COUNT (usable 12 less the clearance), ESTIMATE (one plot, USER: smaller), PLAN (the cellar) |
| GROUND | 93 (pad Y 92) | USER (Järngård) |
| SLAB, CLEAR, STOREY | 2, 4, 6 | MODEL |
| CELLAR, LOFT, WALL_TOP, ROOF_Y0 | 87, 99, 102, 103 | MODEL, COUNT |
| EAVES, RIDGE_ROWS | 0, 5 | ESTIMATE, COUNT |
| DOOR_X, SIDE_DOOR | (7, 8), (0, 8) | ESTIMATE |
| PARTITION_Z, ARCH_X | 6, (4, 5) | ESTIMATE |
| CAULDRONS, CRAFT, DYE_BARRELS, LOOMS, LADDER | see the kit | ESTIMATE |
| WIN_Z, GABLE_WIN | (4, 8), (4, 5) | ESTIMATE |
| BANNER_Y, BANNERS_WEST_Z, BANNERS_GABLE_X | 101, (2, 9), (1, 8) | ESTIMATE |
| STAIR_U, STAIR_V, VEST_WALL_Z, IRON_DOOR | (2, 6), 1, 2, (1, 2) | MODEL |
| HIGH, LOW | 3, 86 | MODEL |
| RUN_Z, BACK_RUN | (6, 25), (3, 6) | COUNT |
| BAY_COLS | 3 | ESTIMATE (within the golems' ~10-chest check) |
| COPPER, GOLEM, DEPOSITS | see the table above | ESTIMATE |
| LINE_Y | 90 | COUNT (the cornice row, over head height) |
| LOFT_COLUMNS, LOFT_PILLARS, LOFT_ROWS | see the kit; banner, bed, carpet | ESTIMATE |
| LIGHTS_MAX | 16 | ESTIMATE |

## 3D files

`python scenes/greymantle/dyehouse/export_dyehouse.py` writes
`out/dyehouse/dyehouse.litematic`, `dyehouse.nbt`, `dyehouse_viewer.html` and
`dyehouse_placement.txt`. The ward has no world site yet (its placement is
open, USER), so the files are in the **module frame**: X and Z count
from the building's north-west corner, Y is world Y. The paste corner is
**X -1, Y 84, Z -1** (the banners hang one block out from the west wall and
the north gable; the cellar floor slab is Y 84); box 11 x 25 x 29; 2727 blocks. Not exported (entities,
place by hand): 7 copper golems and 115 item frames.

## Decisions (open estimates to confirm)

- **2 open blocks** to the curtain and towers (`WALL_CLEARANCE`); the roof is
  flush with the walls so no eave crosses the gap.
- **10 x 12 on one plot** (USER: the building smaller); the golem cellar keeps
  its 10 x 28 under the building and the yard, so no storage was lost.
- **Hopper lines under the yard.** Only two bays (W1, E1) lie under the
  12-deep building, so the other five deposits feed hopper lines along the
  cellar ceiling back to their copper chests. The barrels stay inside the
  building; the lines run under the yard, below ground only. The other choice
  would be to move those five copper chests forward, which breaks the model's
  copper chest in front of its own bay.
- **Plot (2, 2) free above ground**: a grass yard over the cellar; anything
  built there must not dig into the cellar roof (Y 91..92).
- **Spacer pillars between bays only.** The model puts a pillar between every
  two columns; under a 10-wide building a long wall has 20 cells, which fits
  3 bays of 3 columns with 2 pillars, not a pillar between every column.
  Golems still see at most 9 chests per bay.
- **7 bays, 7 golems**, the inputs split over W3, E3 and the back wall.
- **Loft single chests** for carpets, beds and banners rather than golem
  sorting: all 48 fit, by hand, on the two walls and a back-to-back island.
  A **ladder** replaces the old loft stair, which no longer fitted.
- **Banners on the west wall and the north gable** (8 each; they overhang the
  lanes by 1 at Y 100..101, not the clearance gap, which is on the east side).
- The door positions and the partition line.
