# Färgargården: the dye ward

A Järngård ward (Dec 2026) that holds everything made with dye
(USER: wool, banners, carpets, beds, stained glass, terracotta). Its place in
Järngård is **not chosen** (USER), and it has no
ward number yet, so it is drawn in its own design frame. Its buildings are
greymantle modules written in Mason: the **Dyehouse**
(`scenes/greymantle/dyehouse/dyehouse.mason.yaml`) and the **Kiln house**
(`scenes/greymantle/kiln_house/kiln_house.mason.yaml`); `ward_dye_kit.py` stamps
each file on its plot (in its module frame, with the grass and the paths to its doors).

- **Size**: 3 x 4 plots of 16 x 16, 48 x 64 (USER),
  inside a greymantle curtain (4 thick on the outer plot seams) with
  its four 8 x 8 corner towers and the gatehouse on the front wall, centred on
  plot (1, 0). The ring is ward 1's earlier one (the stone-rail wall of
  curtain variant `buttressed_wallrail`, plain crenellated corner towers in
  two colourways, the roofed gatehouse), the ring this proposal was laid out
  against; ward 1 now builds the railed design, whose corbelled tower heads
  would take the Kiln house's 2-block clearance to 1. It is written in
  Mason: `ward_dye_curtain.mason.yaml` (the curtain and its four towers, the
  front right and back left towers dark with deepslate bricks, the other two
  light with polished diorite) and the style's
  `scenes/greymantle/gatehouse_roofed.mason.yaml`; `ward()` in the kit has
  the castle kit's Ward stamp them (`RING_FILE`, `GATE_FILE`). No seam towers are drawn (ESTIMATE: none were asked for, and
  without them the west pens and the east buildings have a straight wall to
  clear).
- **Front row (plots (0..2, 0)) — the dye garden** (USER): 2 x 8 strips (USER) either side of a 4-wide path from
  the gate: rose bush, beetroot, sunflower, peony, lilac, cactus and cocoa on
  jungle logs (the plants that regrow), then 5 spare strips; composters and
  two lantern posts on the back edge.
- **West two columns, rows 1..3 (2 x 3 plots) — the sheep pens** (USER, a 2 x 3
  plot section): 16 pens, one per colour, two rows of 8 either side
  of a 4-wide walkway down the middle that opens straight onto the lane, each
  pen **9 x 4 inside** with an **airlock entrance** (below), a water cauldron
  and 2 sheep drawn in each pen (2 to 8 kept, USER), lanterns on the walkway
  fence posts.
- **East column** (USER: the kiln house behind the dye house): the **Dyehouse** on plot (2, 1) (10 x 12), plot (2, 2) behind it **free above
  ground** (a grass yard over the Dyehouse's second standard vault), and the
  **Kiln house** on the back-east corner plot (2, 3) over its own vault.

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## The clearance rule and the ward edge

Rule (USER): buildings keep open space round them, even in a corner, and never
touch the curtain or the corner towers. Every building keeps `WALL_CLEARANCE` = 2 open blocks
(ESTIMATE for the number) above ground to the curtain's inner face and to every
tower; the pen fences keep `FENCE_CLEARANCE` = 2 to the curtain and never touch
a tower. `test_ward_dye.py` measures it on the built World (Chebyshev gap, in
blocks of air between the two):

| | Box (design x, z) | Gap above ground | Cellar (full chunks) |
|---|---|---|---|
| Dyehouse | x 34..43, z 18..29 (x 33 and z 17 with the banners over the lanes) | 2 | x 32..47, z 16..47: two standard vaults |
| Kiln house | x 34..43, z 50..57 | 2 | x 32..47, z 48..63: one standard vault |
| Sheep pens (fences) | x 4..29, z 18..58 | 2 to the curtain, 1 to the back-west tower (diagonal) | none |

Rule (USER): a building's cellar is always the full chunk(s) of its plot,
built to the standard vault layout (`scenes/greymantle/vault/`). On the east
column those chunks reach under the curtain and the back-east corner tower.
Every curtain and tower block goes down only one row below the walking level
(g-1), so the vault's ceiling slab (g-2) lies under them; each building leaves
the g-1 row there to the curtain or tower, and the outer hall rows under the
curtain (design x 45, and z 61 under the back curtain) are **sealed with a
1-thick wall**. The vault rings and inner hall rows run under the curtain's
inner half and the tower's footprint. `clearances()` reports the overlap
(`clash`, none), the foundation depth, the cells under the curtain and the
sealed rows, and the test checks them.

## The sheep pens and their airlocks

Each pair of pens shares a lock-style entrance (USER), so one gate can be
closed before the next is opened and no sheep follows you out: an airlock, not
two gates side by side. One **vestibule** is
shared by two neighbouring pens, on the fence between them at the walkway:

```
x     4        14  18
z 25  #.........#....     pen n+1 (light gray)
z 24  #......##G#....     G at x 13: inner gate into pen n+1
z 23  ########vvG....     v v: the vestibule (x 12..13); G at x 14: the outer gate
z 22  #......##G#....     G at x 13: inner gate into pen n
z 21  #.........#....     pen n (white); x 15..18 the walkway
```
(the west row's first vestibule, one character per block, x left to right; the
east row is its mirror)

Walk in through the **outer gate** on the walkway fence, close it, then open
the **inner gate** into either pen; out the same way. The vestibule is 1 x 2
inside (ESTIMATE): room to step in with a sheep on a lead and close the gate
behind. The lock is a closed, linked fence ring: its side fences (z 22 and
z 24) run one block past its inner end (to x 11) and meet the divider fence
(z 23) in a corner, so every fence and gate joins a neighbour and there is no
diagonal gap a sheep could slip through. Each gate joins only the fences in
its own line, as in the game. It costs each pen 3 cells (its inner gate and
two fences). 8 vestibules serve the 16 pens; the walkway fence has one gate
every 10 blocks, never two side by side. `test_ward_dye.py` checks that every
fence round a lock joins two neighbours, in the render and in the exported
blockstates alike.

| | Value |
|---|---|
| Pen inside | 9 x 4 (pitch 5) |
| Grass per pen | 32, every pen alike (36 cells, less the inner gate, two fences and the cauldron; the vestibule is not counted) |
| Vestibule | 1 x 2 inside, one per two pens, 8 in all |
| Fences | x 4..29, z 18..58 |

The fences keep `FENCE_CLEARANCE` = 2 open blocks to the curtain (ESTIMATE:
the 2-block rule is for buildings, so fences only have to stay off the wall).
The yellow pen (the last west pen) is full size: its back corner (x 4, z 58) is
1 open block, diagonally, from the back-west tower's corner (3, 60), which is
enough (USER, `FENCE_TOWER_GAP`). The front fence stands on the
lane's edge (z 18): the 4-wide lane in front serves as the apron, so no
entrance apron is fenced off. Behind the pens a 3-deep grass strip (z 59..61)
is left.

## What changed against the agreed plan (v3)

- **Pens.** The plan used the west curtain as the west row's back fence, had a
  3-deep entrance apron and pens 11 x 4 inside, running to z 61 against the
  back-west corner tower. Now the west back fence stands at x 4 (2 clear of
  the curtain's inner face x 1), the apron is gone, and 8 pens at pitch 5 run
  from z 18 to z 58: **9 x 4 inside**, all 16 alike. (A first version of this PR kept the 2-block building rule for the
  fences and the apron, and came out at 9 x 3; the airlock entrance replaced
  its 2-wide gates.)
- **The garden strips moved back one**, z 5..12 instead of z 4..11: the
  gatehouse's inner face stands at z 4 for x 17..30, and two strips sat in
  front of it.
- **No seam towers** (above).

## Files

| File | What it is |
|---|---|
| `ward_dye_kit.py` | the constants, `ward()` (the curtain, towers and gatehouse stamped from their Mason files on ward 1's ward file), `build()` (garden, pens, both modules) and the clearance measure `clearances()` |
| `ward_dye_curtain.mason.yaml` | the curtain and its four corner towers in Mason |
| `ward_dye_scene.py` | the five renders (below) |
| `test_ward_dye.py` | the ring geometry, the clearance rule, the pens (16, the colour order, sizes, grass), the airlocks (every pen through an outer gate, a closed vestibule and its own inner gate; no two walkway gates side by side), the lock fences joining up and the garden strips |

```
python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py
python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
```

Renders, all `out/*.png`:

- `ward_dye_plan`, the top view drawn world-true as the other ward plans:
  north (the gate) at the bottom, **east on the left**; plants drawn as flat
  colours, because plant sprites vanish seen from straight above;
- `ward_dye_iso_front` (from outside the gate) and `ward_dye_iso_back` (from
  the back, the Kiln house in its corner);
- `ward_dye_clearance`, the east column from above with the 2-block gaps;
- `ward_dye_pens`, the pens' front end: the walkway and the airlock gates;
- `ward_dye_export_iso` and `ward_dye_export_vaults`, the whole-ward export
  as built and its vault level (from `export_ward_dye.py`).

## Constants (all in `ward_dye_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WARD | `v10_ward` | FILE (ward 1's ward file: plot size, curtain, towers) |
| PLOT, BORDER, PLOTS | 16, 2, 3 x 4 | USER |
| GATE_PLOT | (1, 0) | PLAN |
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| GARDEN, GATE_PATH_X | x 2..45, z 2..13; x 22..25 | PLAN |
| STRIP_W, STRIP_L | 2, 8 | USER |
| STRIP_Z | z 5..12 | ESTIMATE (moved from the plan's z 4..11) |
| SLOTS_X, REGROW, COMPOSTERS | see the kit | PLAN |
| LIGHT_POSTS | (14, 13), (31, 13) | ESTIMATE |
| PEN_AREA | x 2..29, z 18..61 | PLAN |
| FENCE_CLEARANCE | 2 | ESTIMATE |
| PEN_X, PEN_Z | x 4..29, z 18..58 | COUNT (2 clear of the west curtain; on the lane's edge; 3 clear of the back curtain) |
| FENCE_TOWER_GAP | 1 | USER (the yellow pen's corner to the back-west tower) |
| WALK_W, PENS_PER_ROW | 4, 8 | USER |
| PEN_IN_X, PEN_PITCH | 9, 5 | COUNT (the plan had 11 and 5) |
| VESTIBULE | 1 x 2 inside | ESTIMATE (the airlock is USER) |
| PEN_SHEEP, PEN_LAMPS_EVERY | 2, 2 | ESTIMATE |
| DYEHOUSE_AT, KILN_AT | (34, 18), (34, 50) | PLAN |

## The whole-ward export (to build it)

`export_ward_dye.py` writes the whole ward as one build, in its own design
frame: the curtain, the corner towers, the gatehouse, the lanes, the dye
garden, the sheep pens with their airlocks, the Dyehouse, the Kiln house and
their three standard chunk vaults (the same World the renders draw,
`ward_dye_kit.build()`).

```
python scenes/jarngard/ward_dye/export_ward_dye.py
```

It writes `out/ward_dye/`: `ward_dye.litematic`, four structure-block tiles
`ward_dye_tile_*.nbt`, `ward_dye_viewer.html` (layer by layer, vaults
included) and `ward_dye_placement.txt`, plus two check renders,
`out/ward_dye_export_iso.png` and `out/ward_dye_export_vaults.png`.

- **No site yet** (USER): X and Z count from the ward's **front-left
  (north-west) outer corner**, the outer corner of the front-left corner
  tower (design x -5, z -5), as X 0, Z 0. The gate faces **north** (-Z), as
  in ward 1; Y is world Y.
- **Size** 58 x 29 x 75 (east-west x height x north-south), 21,076 blocks.
- **Paste corner** (Litematica origin): **X 0, Y 84, Z -1** from that corner;
  the gatehouse stands 1 block out in front of the corner towers.
- **Levels**: walking level Y 93; the vaults walk at Y 87 and their floor slab,
  Y 84, is the lowest row. Dig the east column's three chunks (plots (2, 1),
  (2, 2) and (2, 3)) out to Y 84 first.
- **Place by hand** (entities, not in the files): 12 copper golems (8 in the
  Dyehouse vaults, 4 in the Kiln house vault), 150 item frames and 32 sheep
  (2 of each colour, one colour per pen). The banners are blocks and are in the
  files.

The two buildings also export on their own from their module folders.
