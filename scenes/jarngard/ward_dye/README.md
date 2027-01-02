# Färgargården: the dye ward

Ward 2 of Järngård (USER, Jan 2027; see the wards map, `../wards_site_plan.py`).
A Järngård ward (Dec 2026) that holds everything made with dye
(USER: wool, banners, carpets, beds, stained glass, terracotta). It is the
**first ward added to Järngård** (USER), built against ward 1: its left
(design x 0) wall is ward 1's **west curtain**, to be taken down later (USER):
the ward stands **west of ward 1** on chunks 162..164, -14..-11 (USER), behind
ward 1's stable, animal pen and Nether portal hall (built on 165,-11, Jan 2027), on the
spot the logging ward proposal (first drawn as ward 2) had. The design is drawn in its own frame and mirrored
east-west into the world (*Orientation and world coordinates* below). Its
buildings are greymantle modules written in Mason: the **Dyehouse**
(`scenes/greymantle/dyehouse/dyehouse.mason.yaml`) and the **Kiln house**
(`scenes/greymantle/kiln_house/kiln_house.mason.yaml`); `ward_dye_kit.py`
stamps each file on its plot (in its module frame, with the grass and the
paths to its doors).

Layout v5 (USER, the layout as built in game):

- **Size**: 3 x 4 plots of 16 x 16, 48 x 64 (USER),
  inside a greymantle curtain (4 thick on the outer plot seams) with
  its four 8 x 8 corner towers. The ring is **ward 1's current one**, the
  railed Dec 2026 design (`scenes/greymantle/curtain.mason.yaml`), as ward
  2's is: the walk at g + 7 (Y 100) behind a stone parapet on two tiers of
  polished diorite corbels, a deepslate brick wall rail on the parapet with a
  deepslate post every 5 and a lantern post every 10 on the world's grid
  (world X ending in 0 on the north and south walls, design x 9, 19, 29, 39;
  world Z ending in 0 on the west wall, design z 4, 14, .., 54), a deepslate
  buttress under each lantern post with its diorite quoin and corbel, the
  diorite band over the cobblestone foot and plinth, a slit with a chiseled
  head in every bay; the railed corner towers (their deck at g + 13 behind a
  parapet on a diorite corbel ring 1 out, the diorite band, floors at g + 7
  and g + 12, the smooth stone skirt, a tall lantern post on each corner).
  It replaces ward 1's earlier ring the ward was first laid out against
  (the stone-rail curtain variant `buttressed_wallrail`, walk at g + 6, plain
  crenellated corner towers in two colourways; USER, Jan 2027: "walls are the
  old style still"). It is written in Mason: `ward_dye_curtain.mason.yaml`
  (the curtain, its four towers and the gate's passage); `ward()` in the kit
  has the castle kit's Ward stamp it (`RING_FILE`). No seam towers are drawn
  (ESTIMATE: none were asked for).
- **The gate** (USER: on the x 48 border, centred on z 32): a **wall gate**
  through the right curtain at the lane between the middle row and the pens.
  The front wall is closed (no gatehouse). See *The gate*.
- **Front row (plots (0..2, 0)) — the dye garden** (USER): 2 x 8 strips (USER)
  at pitch 3 across the full width, no gate path. There is one strip for each
  dye a plant gives directly (USER), in this order: beetroot (red; USER: it is
  food too, so it replaces the rose bush), orange tulip (orange), sunflower
  (yellow), peony (pink), lilac (magenta), blue orchid (light blue),
  cornflower (blue), lily of the valley (white), cactus (green) and cocoa on
  jungle logs (brown). Then come 4 spare farmland strips, with composters
  behind them and two lantern posts on the back edge. Beetroot grows on
  farmland watered from its strip. The tall flowers stand on grass. The small
  flowers (orange tulip, blue orchid, cornflower, lily of the valley) grow on
  grass in a checkerboard, so half the cells stay open grass. In Bedrock, bone
  meal on one flower spreads copies onto that open grass. Every strip is
  ringed by dirt path: the 1-wide walks between strips, plus a walk along
  each end (`GARDEN_WALK_Z`, z 4 and z 13). No strip's grass touches
  another's, so bone meal can't spread a flower into the next strip. Lapis
  gives blue too. The other dyes need no strip: black comes from squid; lime,
  cyan, purple, gray and light gray are crafted. The placement note says how
  to plant and refill each strip in Bedrock. The front curtain is closed (no gate).
- **Middle row (plots (0..2, 1))** (USER): the **Kiln house** on plot (0, 1)
  (10 x 8, x 4..13, z 18..25) over its own vault; plot (1, 1) the **apiary**
  (USER: the style's apiary module) over the Dyehouse's second vault; the **Dyehouse** on plot (2, 1)
  (10 x 11, USER; x 34..43, z 18..28), beside the gate.
- **Back two rows (plots (0..2, 2..3)) — the sheep pens** (USER, as built):
  16 pens, one per colour, in two rows the full width, a 4-wide path between
  them wall to wall and a 2-wide cross path through the middle (below).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## The gate

A gatehouse would stand about 3 blocks into the ward, onto the pens' front row
and the Dyehouse, so the gate is the mini gate's **form B2**, a wall gate:
a passage through the curtain with nothing built up over it, the wall walk
carried across (ESTIMATE, the form; the place is USER).

| | |
|---|---|
| Footprint | design x 46..49 (the curtain's thickness), z 30..33: the lane's 4 columns, centred on z 32 |
| Opening | 4 wide, 4 tall, round-arched, polished diorite voussoirs, chiseled keystones, deepslate brick springers on both faces |
| Closing | a portcullis (iron bars teeth) and spruce fence gates 2 blocks in |
| Light | torches on the field face only (an inner torch would stand 1 from the Dyehouse); the south one stands on the front of the lantern post's buttress at z 34 (world Z -190), which flanks the arch |
| Over it | 2 solid rows of the curtain over the 4-high arch (g + 4, g + 5), the walk's floor at g + 6, walked at g + 7 (Y 100) with the rail and posts on the parapet; the field face cleared below the corbels in front of the passage |
| Inner face | x 46; the Dyehouse's back corner on the gate side (43, 29) keeps 2 open blocks to it diagonally, the pens' front fence (z 36) 2 |

## The clearance rule and the ward edge

Rule (USER): buildings keep open space round them, even in a corner, and never
touch the curtain, the gate or the corner towers. Every building keeps
`WALL_CLEARANCE` = 2 open blocks (ESTIMATE for the number) above ground to the
curtain's inner face, the gate passage and every tower. The sheep pens are as
built (USER): their fences touch the side curtains and the back curtain, and
the two back corner pens are cut round the towers. `test_ward_dye.py` measures
it on the built World (Chebyshev gap, in blocks of air between the two):

The railed towers' corbel rings stand a block out of the towers' bodies
high up (the deck's row), over design x 4 and 43 and z 4 and 59. Measured on
the built World they stay far from every building: the nearest, the Kiln
house, keeps 13 open blocks to the front-left tower and the Dyehouse 12 to the
front-right; the nearest ring block to each building is the side curtain's
inner face, 2 away, as before. (The README used to say the corbelled heads
would take the Kiln house's clearance to 1; that does not hold for this
layout, so the ward takes the railed ring with no building moved.)

| | Box (design x, z) | Gap above ground | Gap to the gate | Cellar (full chunks) |
|---|---|---|---|---|
| Kiln house | x 4..13, z 18..25 | 2 | 32 | x 0..15, z 16..31: one standard vault |
| Dyehouse | x 34..43, z 18..28 (x 33 and z 17 with the banners over the lanes) | 2 | 2 | x 16..47, z 16..31: two standard vaults |
| Sheep pens (fences) | x 2..45, z 36..61 | 0 (they touch the curtain, USER) | 2 | none |

Rule (USER): a building's cellar is always the full chunk(s) of its plot,
built to the standard vault layout (`scenes/greymantle/vault/`). The three
middle-row chunks reach under both side curtains (the west curtain and ward 1's
wall on the east). Every curtain block
goes down only one row below the walking level (g-1), so the vault's ceiling
slab (g-2) lies under it; each building leaves the g-1 row there to the
curtain, and the outer hall rows under the curtains (design x 0 and x 47) are
**sealed with a 1-thick wall**. The vault rings and inner hall rows run under
the curtains' inner halves. The three vaults stand side by side, so their
halls join: the Dyehouse's two under the lane at x 31..32, and the Kiln
house's with the yard vault's at x 15..16. The yard vault's stair comes up
under a flush spruce hatch on the apiary's walk (x 19, z 23..24; see *The
apiary*). `clearances()`
reports the overlap (`clash`, none), the foundation depth, the cells under the
curtain and the sealed rows, and the test checks them.

## The apiary

The apiary (USER, Dec 2026) is the style's module
(`scenes/greymantle/apiary/apiary.mason.yaml`), stamped whole on plot (1, 1)
between the Kiln house and the Dyehouse, its gate north toward the lane in
front of the middle row. Drawn as the module is, a flower bed would cover the
yard vault's hatch (x 19, z 23..24), so the kit mirrors the module left-right
on the plot (`APIARY_MIRROR`): the hatch then lies on the keeper's dirt-path
walk round the hives, with 4 open rows over it to the shelter's beam, and
the vault is not changed. The ward's own east-west mirror into the world
mirrors the apiary back, so in game it is the module exactly as its own
pictures draw it, the lean-to on the west. Nothing of the apiary goes below
the ground row (g-1, Y 92): on that row it only relays grass, gravel and path
over the vault's ceiling slab (g-2) and leaves the hatch; its campfires
stand at Y 93. `test_ward_dye.py` checks all of it, and that the apiary in
the exported files equals the module block for block.

## The shared wall

The left curtain (design x -2..1) is ward 1's west curtain (world X
2638..2641), to be taken down (USER); it and ward 1's NW and SW corner towers
are not in the files. It is drawn **plain**: no lanterns, banners or stairs on it, a
plain stone-brick parapet on the field side. Nothing in the ward depends on
it: the Kiln house keeps 2 blocks from it, the Kiln vault's outer hall row
under it is sealed by the vault's own wall (which stays when the curtain
goes), and the end pens' fences stand on the ward's own ground at x 2. **One
note:** the back-left corner pen (lime, fences x 2..7, z 51..61) is cut round
the back-left corner tower, which stands in for its fence corner at x 2..3,
z 60..61 (the tower's corner and its ground doorway). If that tower comes down
with the wall, close the corner with fences there. The two back corner towers'
ground doors open into the lime and pink corner pens, so a sheep can wander
into a tower: close the doorways or keep them shut.

## The sheep pens and their airlocks

As built (USER): two rows of 8 across the back two plot rows, fences from
x 2 to x 45 (both touching the side curtains):

| | Value |
|---|---|
| Front row | fences z 36..46, its near fence on the path |
| The path | z 47..50, 4 wide, wall to wall |
| Back row | fences z 51..61, its far fence on the back curtain |
| Cross path | x 23..24, 2 wide, from the lane (z 30..33) to the back curtain |
| Groups | 4 groups of 4 pens (fences x 2, 7, 12, 17, 22 and x 25, 30, 35, 40, 45) |
| Pen inside | 4 x 9 (pitch 5) |
| Grass per pen | 32 (lime and pink 28: cells lost to the tower) |

Each pair of pens shares a lock-style entrance (USER), so one gate can be
closed before the next is opened and no sheep follows you out: an airlock, not
two gates side by side. One **vestibule** is shared by two neighbouring pens,
on the fence between them at the path:

```
z  47..50  ..... the path
z  46      ##G##   G at x 7: the outer gate on the path fence
z  45      .G.G.   G at x 6 and x 8: the inner gates into the two pens;
z  44      .#.#.     the vestibule is x 7, z 44..45
z  43      .###.   the lock's closing fence
z  42      ..#..   the divider fence (x 7) between pen n and pen n+1
x          5...9
```
(the front row's first lock, one character per block; the back row is its
mirror across the path)

Walk in through the **outer gate** on the path fence, close it, then open the
**inner gate** into either pen; out the same way. The vestibule is 1 x 2
inside (USER, as built): room to step in with a sheep on a lead and close the
gate behind. The lock is a closed, linked fence ring: its side fences run one
block past its inner end and meet the divider fence in a corner, so every
fence and gate joins a neighbour and there is no diagonal gap a sheep could
slip through. 8 vestibules serve the 16 pens, on the fences x 7, 17, 30 and
40 of each row. `test_ward_dye.py` checks that every fence round a lock joins
two neighbours, in the render and in the exported blockstates alike.

Each pen has a water cauldron on its far fence row and 2 sheep drawn (2 to 8
kept, USER); lanterns stand on the path fence posts.

## Orientation and world coordinates

The design frame is **x 0..47 left to right across the front (the garden),
z 0..63 into the ward (to the pens), y up** (walking level Y 93). The ward
stands west of ward 1 (USER), so the frame is **mirrored east-west** into the
world:

**world X = 2639 - x, world Z = -224 + z, world Y = 84 + y** (g = 9 is Y 93).

Design +x (right, the gate side) is **west**, the front (z 0) is **north**, the
back is south and the left (x 0) side is **east**, ward 1's west curtain. The
library draws every frame as the game does (+x east on the left looking along
+z, south), so the scenes here draw the design frame **mirrored**
(`castlekit/handed.py`, `camera()`) and every render is world-true: the plans
read as the in-game top view, north at the bottom and east on the left (as
ward 1's `ward_plan_top.py`), and the isos match the ward's 3D viewer.
`ward_dye_plan` carries world X / Z rulers and `ward_dye_plan_design` design
x / z rulers; the picture is the same. The buildings' own module pictures
(`dyehouse_*`, `kiln_house_*`) show each module as its own 3D files place it
(the module frame, unmirrored, their "east" +x); in this ward both buildings
are built **mirrored**, so a module's east wall stands on the west. Build
them from the ward's plan, its viewer and its placement note (world
coordinates), which show them as they stand here.

| | Design | World |
|---|---|---|
| Ward plots | x 0..47, z 0..63 | X 2592..2639, Z -224..-161 (chunks 162..164, -14..-11) |
| North (front) curtain | x 4..43, z -2..1 | X 2596..2635, Z -226..-223 |
| South (back) curtain | x 4..43, z 62..65 | X 2596..2635, Z -162..-159 |
| West curtain (gate side) | x 46..49, z 4..59 | X 2590..2593, Z -220..-165 |
| North-west corner tower | x 44..51, z -4..3 | X 2588..2595, Z -228..-221 |
| South-west corner tower | x 44..51, z 60..67 | X 2588..2595, Z -164..-157 |
| East side: ward 1's west curtain and its NW, SW towers | x -2..1; x -4..3 | X 2638..2641; X 2636..2643 (already built, not in the files) |
| Gate (wall gate) | x 46..49, z 30..33 | X 2590..2593, Z -194..-191, Y 93..96, opening west |
| Lane from the gate | z 30..33 | Z -194..-191 |
| Dye garden | x 2..45, z 2..13; strips z 5..12 | X 2594..2637, Z -222..-211; strips Z -219..-212 |
| Kiln house | x 4..13, z 18..25 | X 2626..2635, Z -206..-199 |
| Apiary: plot; fence and lean-to (hatch) | x 16..31, z 16..31; x 18..29, z 18..29 (x 19, z 23..24) | X 2608..2623, Z -208..-193; X 2610..2621, Z -206..-195 (X 2620, Z -201..-200) |
| Apiary gate; hives | x 24, z 18; x 20..25, z 22..23 | X 2615, Z -206; X 2614..2619, Z -202..-201, Y 95 |
| Dyehouse | x 34..43, z 18..28 | X 2596..2605, Z -206..-196 |
| Kiln house vault dig | x 0..15, z 16..31 | X 2624..2639, Z -208..-193, Y 84..92 (chunk 164, -13) |
| Dyehouse vaults dig | x 16..47, z 16..31 | X 2592..2623, Z -208..-193, Y 84..92 (chunks 162..163, -13) |
| Sheep pens (fences) | x 2..45; z 36..46, path 47..50, 51..61 | X 2594..2637; Z -188..-178, path Z -177..-174, Z -173..-163 |
| Cross path | x 23..24, z 34..61 | X 2615..2616, Z -190..-163 |

The garden's strips run east to west: beetroot X 2635..2636, orange tulip
2632..2633, sunflower 2629..2630, peony 2626..2627, lilac 2623..2624, blue
orchid 2620..2621, cornflower 2617..2618, lily of the valley 2614..2615, cactus
2611..2612, cocoa 2608..2609, then 4 spare strips every 3 blocks to
X 2596..2597. The pens' colours run east to west, white .. yellow in the north
row and lime .. pink in the south row.

**Ward 1's wall as drawn by ward 1's model.** Ward 1's curtain model dresses its
west (field) face, which faces this ward: a plinth 1 block out, buttresses 2
out under the lantern posts (design z 14, 24, 44, 54), a corbelled parapet 1
out and the west seam tower 3 out at design z 30..34, the lane's east end. Built
like that, a buttress would stand against the Kiln house's east wall (design
x 3, z 24: no gap) and the plinth on the end pen fences' line. The shared wall
in game is undecorated (USER), so the design keeps it plain; whether the seam
tower stands there in game is worth a look before building the lane's east
end.

## Files

| File | What it is |
|---|---|
| `ward_dye_kit.py` | the constants, `ward()` (the curtain, towers and gate stamped from their Mason file on ward 1's ward file), `build()` (the plain shared side, garden, pens, both modules) and the clearance measure `clearances()` |
| `ward_dye_curtain.mason.yaml` | the railed curtain, its four railed corner towers and the wall gate in Mason |
| `ward_dye_scene.py` | the seven renders (below) |
| `export_ward_dye.py` | the whole-ward export and its two check renders |
| `test_ward_dye.py` | the railed ring (walk at g + 7, deepslate rail, lantern posts on the world grid, railed towers), the ring geometry, the gate, the plain shared side, the clearance rule, the ward edge, the pens (16, the colour order, sizes, grass), the airlocks, the lock fences joining up, the garden strips (one per plant dye in the order given, beetroot on watered farmland, small flowers in a checkerboard on grass, no grass touching another strip's, 4 spare farmland, the composters) and the export |

```
python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py
python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
```

Renders, all `out/*.png`:

- `ward_dye_plan`, the in-game top view (north at the bottom, east and ward
  1's wall on the left, the gate on the right), world X / Z rulers; plants
  drawn as flat colours, because plant sprites vanish seen from straight above;
- `ward_dye_plan_design`, the same picture with design x / z rulers, labelled
  as the design view;
- `ward_dye_iso_front` (from the north-west, the gate side) and
  `ward_dye_iso_back` (from the south-east, the pens and the plain shared
  wall);
- `ward_dye_clearance`, the middle row from above with the 2-block gaps;
- `ward_dye_gate`, the wall gate from outside;
- `ward_dye_pens`, the east half of the pens (the shared-wall side): the paths and the airlock gates;
- `ward_dye_export_iso` and `ward_dye_export_vaults`, the whole-ward export
  at its site and its vault level (from `export_ward_dye.py`).

## Constants (all in `ward_dye_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WARD | `v10_ward` | FILE (ward 1's ward file: plot size, curtain, towers) |
| PLOT, BORDER, PLOTS | 16, 2, 3 x 4 | USER |
| GATE_SIDE, GATE_Z | right (x 48), z 30..33 | USER |
| GATE_FORM | wall gate | ESTIMATE |
| SHARED_SIDE | left (x 0) | USER |
| WORLD_X0, WORLD_Z0 | 2639, -224 (X = 2639 - x, Z = -224 + z) | USER (west of ward 1), CODE |
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| GARDEN | x 2..45, z 2..13 | PLAN |
| STRIP_W, STRIP_L | 2, 8 | USER |
| STRIP_Z, STRIP_PITCH | z 5..12, 3 | ESTIMATE, PLAN |
| SLOTS_X, DYE_PLANTS, SMALL_FLOWERS, GARDEN_WALK_Z, COMPOSTERS | 14 strips from x 3: 10 dye plants in the order given (beetroot first), 4 spare; small flowers in a checkerboard; dirt-path walks at z 4 and 13; composters x 33..43 | COUNT, USER, CODE, PLAN |
| LIGHT_POSTS | (14, 13), (24, 13) | ESTIMATE |
| PEN_X, FRONT_ROW, WALK_Z, BACK_ROW | x 2..45; z 36..46, 47..50, 51..61 | USER |
| CROSS_X, CROSS_Z | x 23..24, z 34..61 | USER |
| GROUPS, PEN_PITCH, PENS_PER_ROW | see above, 5, 8 | COUNT, USER |
| VESTIBULE | 1 x 2 inside | USER |
| PEN_SHEEP | 2 | ESTIMATE |
| KILN_AT, YARD, DYEHOUSE_AT | (4, 18); x 18..29, z 18..29; (34, 18) | PLAN |
| APIARY_AT, APIARY_MIRROR | (16, 16), mirrored on the plot | USER (the apiary on plot (1, 1)), ESTIMATE (the mirror) |

## The whole-ward export (to build it)

The realm is **Bedrock**, so the useful outputs are the **3D viewer**
(`ward_dye_viewer.html`, layer by layer, vaults included, at the world
coordinates), the plans and the **placement note**
(`ward_dye_placement.txt`), which lists the world coordinates of every
corner, the gate, both buildings, both vault digs, the pens and the garden and
what to place by hand. `export_ward_dye.py` writes them from the same World
the renders draw (`ward_dye_kit.build()`), placed at the world site with the
frame mirrored east-west (`Placement(mirror_x=True)`: every block's facing,
wall side, stair corner and door hinge mirrors with it; fences, panes and
stair shapes are worked out again from their mirrored neighbours). The shared
east curtain and ward 1's two corner towers are **left out** (3,364 blocks):
they are ward 1's and already stand there. Nothing of the ward is written in
their columns from Y 92 (ward 1's curtain foundation, g-1) up. Below that the
ward's ground pad is left out too, except the Kiln house vault's ceiling at
Y 91 (g-2), which runs under the shared wall.
The railed towers' corbel rings overhang a block past their footprint, over
the ward's north and south curtain ends (X 2635): those ring cells are ward 1's
too, kept as `structure_void`, and the curtain ends under them are in the
files. Eight of the ward's own blocks stand over ward 1's tower foot (its
skirt), so they are not in the files: the north and south curtains' parapet
ends at X 2635 (two corbels, a parapet block and a rail post each). The
placement note lists them to build by hand.

The box still reaches over ward 1's wall and towers (X 2635..2639). So a paste
cannot clear them, every empty cell the ward does not own is marked: every
empty cell over ward 1's wall and tower footprint, and every cell of a box
column the ward does not use (11,495 cells). The `.nbt` tiles hold them as
`structure_void` and the `.mcstructure` tiles as void, so a structure block or
Bedrock's `/structure load` keeps what stands there. A `.litematic`
can only hold them as air, so paste it with Litematica's replace behaviour set
to **None** (only into air), or it clears ward 1's wall and towers. The
placement note says the same.

```
python scenes/jarngard/ward_dye/export_ward_dye.py
```

It writes `out/ward_dye/`: `ward_dye_viewer.html`, `ward_dye_placement.txt`,
for Java `ward_dye.litematic` and four structure-block tiles
`ward_dye_tile_*.nbt`, and for **Bedrock** two `ward_dye_tile_*.mcstructure`
tiles in the behaviour pack `ward_dye_bedrock.mcpack` (the placement note
gives the `/structure load` command for each tile); plus two check
renders, `out/ward_dye_export_iso.png` and `out/ward_dye_export_vaults.png`.

- **Box** X 2587..2639, Y 84..110, Z -229..-156 (53 x 27 x 74), 17,784 blocks.
- **Levels**: walking level Y 93 (ground blocks at Y 92); the vaults walk at
  Y 87 and their floor slab, Y 84, is the lowest row. Dig the middle row's
  three chunks out to Y 84 first (X 2592..2639, Z -208..-193).
- **Place by hand** (entities, in no file): 12 copper golems (8 in the
  Dyehouse vaults, 4 in the Kiln house vault), 150 item frames and 32 sheep
  (2 of each colour, one colour per pen). The banners are blocks.
- **Bedrock:** the hoppers, copper golems, item frames and plants get a
  separate Bedrock check; this design has not been checked against Bedrock's
  rules yet.

The two buildings also export on their own from their module folders, in
their module frames (unmirrored, as their own pictures show them); in this
ward they stand mirrored, as the ward's renders, viewer and placement note
show them.
