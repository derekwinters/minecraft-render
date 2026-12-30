# Färgargården: the dye ward

A Järngård ward (Dec 2026) that holds everything made with dye
(USER: wool, banners, carpets, beds, stained glass, terracotta). It is the
**first ward added to Järngård** (USER), built against ward 1: its left
(design x 0) wall is the wall it shares with ward 1, to be taken down later
(USER). Which side of ward 1 that is has not been confirmed, so the ward is
drawn in its own design frame and *Orientation* below gives both cases. Its
buildings are greymantle modules written in Mason: the **Dyehouse**
(`scenes/greymantle/dyehouse/dyehouse.mason.yaml`) and the **Kiln house**
(`scenes/greymantle/kiln_house/kiln_house.mason.yaml`); `ward_dye_kit.py`
stamps each file on its plot (in its module frame, with the grass and the
paths to its doors).

Layout v5 (USER, the layout as built in game):

- **Size**: 3 x 4 plots of 16 x 16, 48 x 64 (USER),
  inside a greymantle curtain (4 thick on the outer plot seams) with
  its four 8 x 8 corner towers. The ring is ward 1's earlier one (the
  stone-rail wall of curtain variant `buttressed_wallrail`, plain crenellated
  corner towers in two colourways), the ring this proposal was laid out
  against; ward 1 now builds the railed design, whose corbelled tower heads
  would take a building's 2-block clearance to 1. It is written in Mason:
  `ward_dye_curtain.mason.yaml` (the curtain, its four towers and the gate's
  passage); `ward()` in the kit has the castle kit's Ward stamp it
  (`RING_FILE`). No seam towers are drawn (ESTIMATE: none were asked for).
- **The gate** (USER: on the x 48 border, centred on z 32): a **wall gate**
  through the right curtain at the lane between the middle row and the pens.
  The front wall is closed (no gatehouse). See *The gate*.
- **Front row (plots (0..2, 0)) — the dye garden** (USER): 2 x 8 strips (USER)
  at pitch 3 across the full width, no gate path: rose bush, beetroot,
  sunflower, peony, lilac, cactus and cocoa on jungle logs (the plants that
  regrow), then 7 spare strips; composters behind the spares and two lantern
  posts on the back edge. The front curtain is plain.
- **Middle row (plots (0..2, 1))** (USER): the **Kiln house** on plot (0, 1)
  (10 x 8, x 4..13, z 18..25) over its own vault; plot (1, 1) an **open grass
  yard** over the Dyehouse's second vault; the **Dyehouse** on plot (2, 1)
  (10 x 12, x 34..43, z 18..29), beside the gate.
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
| Light | torches on the field face only (an inner torch would stand 1 from the Dyehouse) |
| Inner face | x 46; the Dyehouse's back-east corner (43, 29) keeps 2 open blocks to it diagonally, the pens' front fence (z 36) 2 |

## The clearance rule and the ward edge

Rule (USER): buildings keep open space round them, even in a corner, and never
touch the curtain, the gate or the corner towers. Every building keeps
`WALL_CLEARANCE` = 2 open blocks (ESTIMATE for the number) above ground to the
curtain's inner face, the gate passage and every tower. The sheep pens are as
built (USER): their fences touch the side curtains and the back curtain, and
the two back corner pens are cut round the towers. `test_ward_dye.py` measures
it on the built World (Chebyshev gap, in blocks of air between the two):

| | Box (design x, z) | Gap above ground | Gap to the gate | Cellar (full chunks) |
|---|---|---|---|---|
| Kiln house | x 4..13, z 18..25 | 2 | 32 | x 0..15, z 16..31: one standard vault |
| Dyehouse | x 34..43, z 18..29 (x 33 and z 17 with the banners over the lanes) | 2 | 2 | x 16..47, z 16..31: two standard vaults |
| Sheep pens (fences) | x 2..45, z 36..61 | 0 (they touch the curtain, USER) | 2 | none |

Rule (USER): a building's cellar is always the full chunk(s) of its plot,
built to the standard vault layout (`scenes/greymantle/vault/`). The three
middle-row chunks reach under the west and east curtains. Every curtain block
goes down only one row below the walking level (g-1), so the vault's ceiling
slab (g-2) lies under it; each building leaves the g-1 row there to the
curtain, and the outer hall rows under the curtains (design x 0 and x 47) are
**sealed with a 1-thick wall**. The vault rings and inner hall rows run under
the curtains' inner halves. The three vaults stand side by side, so their
halls join: the Dyehouse's two under the lane at x 31..32, and the Kiln
house's with the yard vault's at x 15..16. The yard vault's stair comes up
under a flush spruce hatch in the yard (x 19, z 23..24). `clearances()`
reports the overlap (`clash`, none), the foundation depth, the cells under the
curtain and the sealed rows, and the test checks them.

## The shared wall

The left curtain (design x -2..1) is the wall shared with ward 1, to be taken
down (USER). It is drawn **plain**: no lanterns, banners or stairs on it, a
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

## Orientation

The design frame is **x 0..47 left to right across the front (the garden),
z 0..63 into the ward (to the pens), y up** (walking level Y 93). The export
writes that frame **as is**: design x becomes world +X (east) and z becomes
world +Z (south), with **no mirror** (`Placement(offset=...)` only shifts).
Library renders of the frame draw +x to the right looking along +z, so a plain
top view of the frame (x right, z up the page, as the layout plans draw it) is
a **mirror** of the in-game top view when +X is east. Ward 1's plans
(`ward_plan_top.py`) draw the world true: north at the bottom, **east on the
left**. `ward_dye_plan` draws the world-true view (assuming the frame is the
world's); `ward_dye_plan_design` draws the frame as the layout plans do. Both
carry a compass and design-x / design-z rulers.

Ward 1's plots are world X 2640..2703, Z -224..-161, its front (gate) facing
north. The dye ward's left side has the same length (64), so it fits on
either side wall of ward 1, z running north to south:

| | **A: east of ward 1** (shares ward 1's east curtain) | **B: west of ward 1** (shares ward 1's west curtain) |
|---|---|---|
| Design to world | X = 2704 + x, Z = -224 + z | X = 2639 - x, Z = -224 + z (**mirrored** in x) |
| Shared side (design x 0) | east curtain, X 2702..2705: ward 1's east curtain | west curtain, X 2638..2641: ward 1's west curtain |
| The gate (design x 48) | east curtain X 2750..2753, Z -194..-191, opening **east** | west curtain X 2590..2593, Z -194..-191, opening **west** |
| Garden / pens | north / south | north / south |
| The export | fits as is: paste corner **X 2699, Y 84, Z -229** | needs mirroring east-west: not made (the buildings would mirror too) |
| The layout plans (x right, z up) | a mirror of the in-game top view | world-true, north at the bottom (as ward 1's plans) |

The phrase "the left wall connects to the right wall of ward 1" fits case A
with the design's naming (+x = right = east), but that is not confirmed. In
both cases the left curtain and its two left corner towers stand where ward
1's wall and towers stand: leave them out of the paste (or paste first and
let ward 1's wall stand).

## Files

| File | What it is |
|---|---|
| `ward_dye_kit.py` | the constants, `ward()` (the curtain, towers and gate stamped from their Mason file on ward 1's ward file), `build()` (the plain shared side, garden, pens, both modules) and the clearance measure `clearances()` |
| `ward_dye_curtain.mason.yaml` | the curtain, its four corner towers and the wall gate in Mason |
| `ward_dye_scene.py` | the seven renders (below) |
| `export_ward_dye.py` | the whole-ward export and its two check renders |
| `test_ward_dye.py` | the ring geometry, the gate, the plain shared side, the clearance rule, the ward edge, the pens (16, the colour order, sizes, grass), the airlocks, the lock fences joining up, the garden strips and the export |

```
python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py
python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
```

Renders, all `out/*.png`:

- `ward_dye_plan`, the top view world-true **if the design frame is the
  world's** (case A): north (the garden) at the bottom, east (the gate) on the
  left; plants drawn as flat colours, because plant sprites vanish seen from
  straight above;
- `ward_dye_plan_design`, the same top view in the design frame as the layout
  plans draw it (x right, z up);
- `ward_dye_iso_front` (from the front-east, the gate side) and
  `ward_dye_iso_back` (from the back-west, the pens and the plain shared
  wall);
- `ward_dye_clearance`, the middle row from above with the 2-block gaps;
- `ward_dye_gate`, the wall gate from outside;
- `ward_dye_pens`, the west half of the pens: the paths and the airlock gates;
- `ward_dye_export_iso` and `ward_dye_export_vaults`, the whole-ward export
  as built and its vault level (from `export_ward_dye.py`).

## Constants (all in `ward_dye_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WARD | `v10_ward` | FILE (ward 1's ward file: plot size, curtain, towers) |
| PLOT, BORDER, PLOTS | 16, 2, 3 x 4 | USER |
| GATE_SIDE, GATE_Z | right (x 48), z 30..33 | USER |
| GATE_FORM | wall gate | ESTIMATE |
| SHARED_SIDE | left (x 0) | USER |
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| GARDEN | x 2..45, z 2..13 | PLAN |
| STRIP_W, STRIP_L | 2, 8 | USER |
| STRIP_Z, STRIP_PITCH | z 5..12, 3 | ESTIMATE, PLAN |
| SLOTS_X, REGROW, COMPOSTERS | 14 strips from x 3; see the kit | COUNT, PLAN |
| LIGHT_POSTS | (14, 13), (24, 13) | ESTIMATE |
| PEN_X, FRONT_ROW, WALK_Z, BACK_ROW | x 2..45; z 36..46, 47..50, 51..61 | USER |
| CROSS_X, CROSS_Z | x 23..24, z 34..61 | USER |
| GROUPS, PEN_PITCH, PENS_PER_ROW | see above, 5, 8 | COUNT, USER |
| VESTIBULE | 1 x 2 inside | USER |
| PEN_SHEEP | 2 | ESTIMATE |
| KILN_AT, YARD, DYEHOUSE_AT | (4, 18); x 18..29, z 18..29; (34, 18) | PLAN |

## The whole-ward export (to build it)

`export_ward_dye.py` writes the whole ward as one build, in its own design
frame: the curtain, the corner towers, the wall gate, the lanes, the dye
garden, the sheep pens with their airlocks, the Kiln house, the yard, the
Dyehouse and their three standard chunk vaults (the same World the renders
draw, `ward_dye_kit.build()`).

```
python scenes/jarngard/ward_dye/export_ward_dye.py
```

It writes `out/ward_dye/`: `ward_dye.litematic`, four structure-block tiles
`ward_dye_tile_*.nbt`, `ward_dye_viewer.html` (layer by layer, vaults
included) and `ward_dye_placement.txt`, plus two check renders,
`out/ward_dye_export_iso.png` and `out/ward_dye_export_vaults.png`.

- **No confirmed site** (USER): X and Z count from the outer corner of the
  front-left corner tower (design x -5, z -5) as X 0, Z 0, not mirrored. Placed
  as is, +X is east: case A above (paste corner X 2699, Y 84, Z -229 there).
- **Size** 58 x 25 x 74 (along X x height x along Z), 19,966 blocks.
- **Paste corner** (Litematica origin): **X 0, Y 84, Z 0** from that corner.
- **The gate**: X 51..54, Z 35..38 from that corner.
- **Levels**: walking level Y 93; the vaults walk at Y 87 and their floor slab,
  Y 84, is the lowest row. Dig the middle row's three chunks (plots (0, 1),
  (1, 1) and (2, 1)) out to Y 84 first.
- **Place by hand** (entities, not in the files): 12 copper golems (8 in the
  Dyehouse vaults, 4 in the Kiln house vault), 150 item frames and 32 sheep
  (2 of each colour, one colour per pen). The banners are blocks and are in the
  files.

The two buildings also export on their own from their module folders.
