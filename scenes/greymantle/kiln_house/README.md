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
  never touch them), each stack filled bottom to top: the 16 **glazed
  terracotta** 4 high on the west wall (x 1, z 1..4: white..black, brown..yellow,
  lime..light blue, blue..pink, front to back); **magenta and pink
  terracotta**, the 2 the vault cannot take, 2 high on the back wall (x 2,
  beside the west fuel hopper); the **raw stock** 3 high on the east wall
  (x 8, z 5: sand, red sand, clay; z 6: clear glass, plain terracotta, fuel).
  A **crafting table** on the east wall at z 4; x 8, z 2..3 stay clear as the
  way to the vault stair. The middle of the room stays open.
- **One deposit barrel** with an item frame, on the floor at **(5, 2)**, beside
  the stair top, straight over the vault's one copper chest in **slot 13** (the
  standard's default, in the core wall at the stair top): 5 hoppers straight
  down, no line, none seen in the vault ceiling. The standard is one copper
  chest a vault, picked by the main level (`../vault/README.md`); here the
  kiln room's way to the stair already passes the spot, so slot 13 needs
  nothing else of the room.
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

  1 copper chest and its golem in wall slot 13 (the core wall at the stair
  top). Its golem sorts into the 10 double chests nearest it, all terracotta:
  columns 9 and 10 (the core face), column 8 and one chest of column 7; the
  rest (the stained glass and the other terracotta) is filled by hand. Item frames on
  every chest (place by hand).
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
| 16 stained glass, double | vault | 16 |
| 16 terracotta, double | vault 14; kiln room barrels 2 (magenta, pink) | 16 |
| 16 glazed terracotta | kiln room barrels | 16 |
| sand, clay, glass, fuel | kiln room barrels (east wall) | 6 |
| furnaces | kiln room | 2, a hopper above and one beside each |

30 double chests in the vault (16 stained glass, 14 terracotta), 24 barrels in
the kiln room (16 glazed, 2 terracotta, 6 raw stock), 1 copper chest, 1
golem, 1 deposit barrel, 5 feed hoppers (9 hoppers in all with the 4 on the
furnaces), 31 item frames. **Shortfall below ground: 2**
(the vault kit has no inner spine; its corner option holds 30). The kit's
`in2` core option holds 36 and would close the gap, but it needs its own slot
and stair design under a 10 x 8 room.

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
| Barrel stacks | 4, 2 and 3 high | `storage stacks` | ESTIMATE |
| Crafting table, windows, lanterns | (8, 4); see the file | `house things`, `house windows` | ESTIMATE |
| Feed | slot 13, barrel (5, 2), straight down | `deposit feed` | USER (one copper chest a vault), ESTIMATE (slot 13) |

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
1951 blocks. Not exported (entities, place by hand): 1 copper golem and 31
item frames.

## Decisions (open estimates to confirm)

- **The standard vault under the whole chunk** (USER rule), replacing the old
  two-level hand-sorted cellar: 30 doubles.
- **One copper chest, slot 13** (USER: one a vault, chosen by the main level; the slot an ESTIMATE):
  the barrel stands at the stair top, straight over it, so it needs no line.
  It replaced the 4 feeds (slots 1, 3, 5, 13; 38 hoppers) of the first
  design. Its golem sorts the ~10 double chests round the core face; the rest
  are filled by hand.
- **Stained glass first, then terracotta**; the 2 that do not fit (magenta,
  pink terracotta) and the glazed terracotta go to barrels in the kiln room.
  Closing the gap would take the kit's `in2` core (36) or a second plot.
- **Two furnaces** (USER), each with a hopper above and one on its outer side,
  loaded by hand; not blast furnaces, which do not smelt sand, clay or cactus.
  The 6-furnace bank and its hopper lines are gone.
- **10 x 8**, one tall storey; the door at x 6..7 to clear the vault stair.
- **On the west plot of the middle row** (the user's middle-row layout), the
  side shared with ward 1: the vault runs under that curtain and its outer
  hall row is sealed; when the wall comes down, the seal stays.
