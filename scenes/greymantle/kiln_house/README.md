# Kiln house (Färgargården)

A design (Dec 2026) in the `greymantle` style: the kiln of
**Färgargården**, the dye ward of Järngård (`scenes/jarngard/ward_dye/`), on
the **west plot of the ward's middle row, (0, 1)**, 2 blocks clear of the west
curtain (the wall shared with ward 1). It fires everything the dye ward
smelts:

- sand to **glass** (dyed into stained glass at the Dyehouse or here);
- clay to **terracotta**, terracotta to **glazed terracotta**;
- cactus to **green dye**.

Rules (USER): buildings keep open space round them, even in a corner, and
never touch the curtain or the corner towers above ground; and a building's
cellar is always the full chunk of its plot, built to the standard vault
layout. The plot's usable 12 x 12 is ward x 2..13, z 18..29; the west
curtain's inner face is x 1. Keeping `WALL_CLEARANCE` = 2 open blocks
(ESTIMATE; the rule is USER) from it leaves the house at ward x 4..13; it is
**10 x 8** (ward x 4..13, z 18..25), roof and chimney included, with grass
behind it. Below it the **standard chunk vault** fills plot (0, 1)'s whole
chunk (ward x 0..15, z 16..31), running under the west curtain's inner half
(see *Ward edge*). Its hall meets the Dyehouse's yard vault's hall at ward
x 15..16. Apart from the plot rules,
walking level Y 93 and the vault's rules, **every size is an ESTIMATE** (the
numbers in `kiln_house.mason.yaml`, each line's source in its comments).


**Directions in this README** are the module's and the ward design's (+x =
east, the front north). Färgargården stands west of ward 1, so the ward and
this building are built **mirrored east-west** in the world: there "west"
here is east, and the "west curtain" is ward 1's west curtain (see *3D
files*).

## Files

| File | What it is |
|---|---|
| `kiln_house.mason.yaml` | the module in Mason: a `vault house:` (walls, flush gable, quoins, weathering) over one `chunk vault:` (the standard vault, turned `swap`), its `vault ground:`, doors, windows, gable vents, `storage stacks:` (the barrel stacks), `house things:` (the furnaces and their hoppers, the chimney, the rail, the path to the door) and the one `deposit feed:` line |
| `kiln_house.mason.toml` | its pictures (the ten views below, their cuts and labels) and its 3D files (the module frame, the placement note) |

The Mason build is block for block the Python builder's it replaced (switch-over batch 17);
`tests/test_mason_vault_house.py` pins it and checks the feeds, the ward edge and the furnaces.

```
python -m blockrender.mason build scenes/greymantle/kiln_house/kiln_house.mason.yaml
```

Renders, all `out/*.png`: `kiln_house_iso_front`, `kiln_house_iso_rear`,
`kiln_house_front`, `kiln_house_plan_ground`, `kiln_house_plan_cellar`,
`kiln_house_plan_hoppers`, `kiln_house_plan_copper` (the drop point, the line, the hopper
column, the copper chest and the iron door in one plan), `kiln_house_cutaway_kiln`,
`kiln_house_cutaway_cellar` and `kiln_house_section` (at z 6 through the
2 furnaces, the chimney and the vault). The pictures are drawn in the file's frame,
the rulers numbered in game (x and z from the building's north-west corner, Y world Y).

## Layout (the module frame)

x runs 0..9 across the front (+x = east in game), y is world Y, z runs 0..7
into the building (south); the chunk is x -4..11, z -2..13. In the ward's
design frame the module sits at x + 4, z + 18.

- **Shell**: one tall storey, stone-brick walls Y 93..99 on the vault's ceiling
  slab, a deepslate-tile gable roof with its ridge along x from Y 100 to Y 103,
  flush with the walls (no eave into the gap). A 2-wide door in the north wall
  (x 6..7), windows 2 high east, west and in the front wall (x 3, over the
  stair).
- **Two furnaces** (USER: two is fine) at x 4..5 against the back wall (z 6),
  facing north. Each has a **hopper above it** (Y 94, pointing down: the items
  to smelt) and a **hopper on its outer side** (x 3 pointing east, x 6
  pointing west: the fuel), all four loaded by hand from the room; no output
  hopper, the furnaces are emptied by hand. Over them a brick chimney breast
  (Y 95..96), a smoke hood of stone-brick stairs and a 2 x 2 brick
  **chimney** in the back wall (x 4..5, z 6..7) up to Y 106 with a cap at
  Y 107.
- **The vault stair** climbs east along the vault's front ring and opens at
  x 3..4, z 1 behind a stone-brick rail; the door stands clear of it at
  x 6..7.
- **Room barrels** (above ground, not golem-sorted; barrels only, so the golems
  never touch them), each stack filled bottom to top: the 16 **stained glass**
  4 high on the west wall (x 1, z 1..4: white..black, brown..yellow,
  lime..light blue, blue..pink, front to back), moved up out of the vault so it
  can hold all the terracotta; **blue, purple, magenta and pink terracotta**,
  the 4 dyed the vault cannot take, 4 high on the back wall (x 2, beside the
  west fuel hopper); the **raw stock** 3 high on the east wall
  (x 8, z 5: sand, red sand, clay; z 6: clear glass, plain terracotta, fuel).
  A **crafting table** on the east wall at z 4; x 8, z 2..3 stay clear as the
  way to the vault stair. The middle of the room stays open.
- **One deposit barrel** with an item frame, on the floor at **(5, 2)**, beside
  the stair top: the kiln room's one way from the door (x 6..7) to the stair
  passes it, the furnaces and stock stand along the walls, and it is over the
  core wall. It feeds the vault's one copper chest at the foot of **chest
  column D2** (column 10: the core's face nearest the stair top, inside the
  iron door with the chests and the golem): a hopper under the barrel, one
  down to Y 91 (g-2), one west along the vault ceiling into the core wall
  behind D2 and 5 down it, the last pointing sideways into the chest's back;
  **8 hoppers, none seen** (the treads beside the core wall are solid under).
  The standard is one copper chest a vault in a chest column picked by the
  main level (`../vault/README.md`).
- **Vault** (walking Y 87): the standard chunk vault, corner option, turned so
  its core and stair sit under the kiln room. 29 double chests, 3 high in
  full (the copper chest takes column 10's foot); it starts **2 high** (19
  double chests) and the **third row is a later expansion**. **All
  terracotta**: plain, the 16 glazed and 12 dyed, each in colour order (white,
  light gray, gray, black, brown, red, orange, yellow, lime, green, cyan,
  light blue, blue, purple, magenta, pink). Numbered round the room from the
  iron door, bottom, middle, top (**bold**: the golem bay, its 10 nearest
  lower-row chests; the top is the third row, dyed terracotta, built later):

  | Column | Bay | Bottom, middle; top (third row) |
  |---|---|---|
  | 1 | C1 | **lime glazed**, green glazed; orange dyed |
  | 2 | C2 | white, light gray dyed; light blue dyed |
  | 3 | A1 | magenta, pink glazed; cyan dyed |
  | 4 | A2 | **orange, yellow glazed**; red dyed |
  | 5 | A3 | cyan, light blue glazed; lime dyed |
  | 6 | B1 | blue, purple glazed; green dyed |
  | 7 | B2 | **gray, black glazed**; black dyed |
  | 8 | B3 | **brown, red glazed**; brown dyed |
  | 9 | D1 (core face) | **white, light gray glazed**; yellow dyed |
  | 10 | D2, the copper column | the copper chest, **plain terracotta**; gray dyed |

  1 copper chest (a double) and its golem at the foot of column 10 (D2).
  **Its golem bay** (the vault README's rule: the copper column's 10 nearest
  chests in the lower two rows, each seeded with one item, no spare among
  them), nearest first: D2 plain terracotta (every clay firing), D1 white and
  light gray glazed, B2 gray and black, B3 brown and red, A2 orange and
  yellow, C1 lime glazed. The rest is **overflow**, sorted more slowly (the
  golem tries other chests after 10 misses) or filled by hand: the other 7
  glazed and white and light gray dyed in the further lower-row chests
  (columns 1, 2, 3, 5, 6), then the other 10 dyed in the third row once it is
  built. The glazed terracotta is in the bay because each firing turns a stack
  of plain into one colour and drops it in the barrel; dyed terracotta is made
  in batches at the dye works. Item frames on every chest (place by hand).
- **Ward edge.** The west curtain (shared with ward 1, to be taken down)
  covers module x -6..-3; every curtain block goes down only to g-1 (Y 92), so
  the vault's ceiling slab at g-2 lies under it and the vault leaves the g-1
  row at and west of x -3 to it (`under the wall: [to x -3]`). The ring and
  inner hall row run under the curtain's inner half; the outer hall row
  (x -4, ward x 0) is **sealed with a 1-thick stone-brick wall**. No block of
  the vault and the curtain overlap, and nothing above ground leans on the
  curtain, so it can come down.

## Storage against what was asked

| Asked | Where | Fits |
|---|---|---|
| 16 stained glass | kiln room barrels (west wall) | 16 |
| plain terracotta | vault (golem bay) | 1 |
| 16 glazed terracotta, double | vault (9 in the golem bay, 7 in further lower-row chests) | 16 |
| 16 dyed terracotta, double | vault 12 (2 lower-row, 10 in the third row, later); kiln room barrels 4 (blue, purple, magenta, pink) | 16 |
| sand, clay, glass, fuel | kiln room barrels (east wall) | 6 |
| furnaces | kiln room | 2, a hopper above and one beside each |

29 double chests in the vault (1 plain, 16 glazed and 12 dyed terracotta; 10 in
the golem bay), 26 barrels in the kiln room (16 stained glass, 4 dyed
terracotta, 6 raw stock), 1 double copper chest, 1
golem, 1 deposit barrel, 8 feed hoppers (12 hoppers in all with the 4 on the
furnaces), 30 item frames. **Below ground: 29 of the 49** kinds (the vault kit has no inner spine; its
corner option holds 30); the 4 dyed terracotta and the 16 stained glass that do not fit stand
in barrels upstairs, which still has room for them. The kit's `in2` core option holds 36, but
it needs its own copper column and stair design under a 10 x 8 room.

## Sizes (in `kiln_house.mason.yaml`, each with its source)

| Size | Value | Line | Source |
|---|---|---|---|
| Clearance to the curtain | 2 | the house's size and corner | ESTIMATE (the rule is USER) |
| The house's corner in the ward | x 4, z 18 | `corner` (the site is the plot's chunk) | PLAN (plot (0, 1), the middle-row layout) |
| Width, depth | 10, 8 | `wide`, `deep` | COUNT (usable 12 less the clearance), ESTIMATE (depth) |
| Walking level, vault walk | Y 93, Y 87 | `level`; the standard vault | USER, MODEL |
| The vault | plot (0, 1)'s chunk, corner (-4, -2), turned `swap` | `chunk vault` | PLAN, USER (the cellar is the full chunk) |
| Curtain, sealed row | to x -3; x -4 | `vault ground` | PLAN, USER (the ward-edge rule) |
| Walls, roof | 7 tall (Y 93..99), roof Y 100..103, cap Y 104 | `tall`, `ridge` | ESTIMATE, COUNT |
| Chimney | x 4..5, z 6..7, to Y 106 (cap Y 107) | `house things` | ESTIMATE |
| Door | x 6..7 | `house doors` | ESTIMATE |
| Furnaces, breast | (4, 6), (5, 6); Y 95..96 | `house things` | USER (two), ESTIMATE |
| Furnace hoppers | over each furnace (down); (3, 6) east, (6, 6) west | `house things` | USER |
| Barrel stacks | 4, 4 and 3 high | `storage stacks` | ESTIMATE |
| Crafting table, windows, lanterns | (8, 4); see the file | `house things`, `house windows` | ESTIMATE |
| Copper column, feed | D2 (`cell 2`), barrel (5, 2), line (5, -1, 2) to (4, -2, 2), 8 hoppers | `chunk vault`, `deposit feed` | USER (one copper chest a vault in a chest column, hoppers from behind, a line along the vault ceiling), ESTIMATE (the column and the barrel) |

## 3D files

**In Färgargården the Kiln house is built mirrored east-west** (the ward
stands west of ward 1, USER): it stands at world X 2626..2635, Z -206..-199,
its module west wall on the east, 2 clear of ward 1's west curtain. The
pictures and files here show the module frame, unmirrored (the pictures as
its own 3D viewer shows it); build it from the dye ward's plan, viewer and
placement note (`scenes/jarngard/ward_dye/`), which show it mirrored, as it
stands in the ward.

The Mason build writes
`out/kiln_house/kiln_house.litematic`, `kiln_house.nbt`,
`kiln_house_viewer.html` and `kiln_house_placement.txt`, in the module frame
(the ward has no world site yet). The box starts at the chunk corner: paste
corner **X -4, Y 84, Z -2** (the vault floor slab is Y 84); box 16 x 24 x 16;
1953 blocks. Not exported (entities, place by hand): 1 copper golem and 30
item frames.

## Decisions (open estimates to confirm)

- **The standard vault under the whole chunk** (USER rule), replacing the old
  two-level hand-sorted cellar: 30 doubles (29 with the copper column).
- **One copper chest, column D2** (USER: one a vault, in a chest column chosen by the main
  level, behind the iron door; the column an ESTIMATE): the barrel stands beside the stair top,
  where the way from the door to the stair passes, and D2 is the chest column nearest it; its
  hoppers come in from behind through the core wall. It replaced slot 13 (a core-wall cell
  by the stair top, not a chest column) and, before that, 4 feeds (slots 1, 3, 5, 13; 38
  hoppers). Its golem sorts into its 10 nearest lower-row chests first and the further
  ones more slowly. It costs 1 double chest.
- **Terracotta in the vault, stained glass in the barrels** (a change: the vault held the
  stained glass and 13 dyed terracotta, the barrels the glazed): the golem bay holds the
  kiln's own output, plain and the first 9 glazed in colour order; the other 7 glazed and 12
  dyed are overflow, the dyed mostly in the third row (a later expansion); the 4 dyed that do not fit (blue, purple, magenta, pink) and
  the 16 stained glass go to barrels in the kiln room. The west-wall stack keeps its 16
  barrels; the back-wall stack grows from 3 to 4.
  Closing the gap would take the kit's `in2` core (36) or a second plot.
- **Two furnaces** (USER), each with a hopper above and one on its outer side,
  loaded by hand; not blast furnaces, which do not smelt sand, clay or cactus.
  The 6-furnace bank and its hopper lines are gone.
- **10 x 8**, one tall storey; the door at x 6..7 to clear the vault stair.
- **On the west plot of the middle row** (the user's middle-row layout), the
  side shared with ward 1: the vault runs under that curtain and its outer
  hall row is sealed; when the wall comes down, the seal stays.
