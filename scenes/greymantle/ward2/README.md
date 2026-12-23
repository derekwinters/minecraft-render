# Ward 2: the logging ward (proposal)

A plan for the castle's second ward, a logging ward. It has 3 x 4 plots and sits
**west of ward 1** on ward 1's plot grid, sharing ward 1's west curtain (the
"animal farm wall"). Each tree species gets its own grove plot. The logging hut
module stands on the centre plot, and one plot is kept empty for a future
species. Every walking surface is dirt path, light posts keep mobs away, and
mini gate form B carries ward 1's lane through the shared wall. Everything here
is a **proposal**. Ward 1's ward file (`wards/v10_ward.json`) and its renders
are not changed.

Scenes: `ward2_scene.py` renders every view, the builders are in
`ward2_kit.py` (every size is a named constant with its source), and
`test_ward2.py` runs the checks (it prints the light table when run directly).

```
python -m blockrender scenes/greymantle/ward2/ward2_scene.py
python scenes/greymantle/ward2/test_ward2.py
```

## Decisions and sources

USER = stated by Derek (Dec 2026). PLAN = the agreed plan, an estimate unless
noted. FILE / CODE = read from the ward and style data. ESTIMATE = a proposal
made here.

- USER: a logging-focused ward 2 with a plot for each species of tree and a
  plot for a logging hut. All paths in the ward are dirt paths. Light posts
  keep mobs away.
- USER: ward 2 goes on the animal farm wall of ward 1, which is its **west**
  curtain (the animal pens are ward 1's column 0).
- USER: the one spare plot is "kept empty for a future species".
- USER: mini gate **form B** (the 8 x 4 gate tower, `../mini-gate/`).
- PLAN (accepted): 3 columns x 4 rows. The plot grid is world X 2592..2639
  (chunks 162..164) by Z -224..-161 (chunks -14..-11), walking level Y 93,
  front facing north, as ward 1.

## Layout

Column 0 is the west column and column 2 is beside ward 1. Row 0 is the front
(north) row.

| Row | Column 0 (west) | Column 1 | Column 2 (by ward 1) |
|---|---|---|---|
| 0 (north) | oak | birch | cherry |
| 1 | acacia | **logging hut** | poplar |
| 2 | mangrove | **empty: kept for a future species** | dark oak |
| 3 (south) | pale oak | giant spruce (2 x 2) | jungle (giant 2 x 2) |

- **Ring.** The new curtain runs along the front, back and west sides. It is
  ward 1's curtain spec with its buttressed field face (FILE), 4 thick, centred
  on the plot seam, with the walk at g + 6. The new NW and SW corner towers and
  a seam tower mid-way along the west side (seam 2) copy ward 1's. Ward 1's
  west curtain and its NW and SW corner towers form ward 2's east side; none
  of them is rebuilt. Built by the ward kit (`castlekit/ward.py`), as
  `mini_gate_kit.ward2` builds the staked east ward, mirrored.
- **Lanes.** The 4-wide lanes between plots are dirt path (USER). As in ward 1,
  the outer 2-block border of every plot lies under the curtain, so there is no
  lane along a curtain (see Deviations).
- **Logging hut (1, 1).** The standalone logging hut module
  (`logging_hut_site.build`, unchanged, basement and all) is turned 180
  degrees so its front door faces north onto the mini gate's lane. At render
  time only, its gravel lane becomes dirt path, its paved front apron becomes
  coarse dirt, and a dirt-path strip runs from the door to the lane. Blocks low
  over the outer borders are trimmed, as the ward kit trims them.
- **Mini gate B.** It stands on ward 1's west curtain at its first seam, with
  the passage at world X 2638..2641, Z -210..-207, Y 93. It carries ward 1's
  lane between the stable (plots (0, 0) + (1, 0)) and the animal pens (column
  0) into ward 2's lane between rows 0 and 1, in front of the hut door. It is
  `mini_gate_kit.gate_tower` drawn on the west side frame, with the curtain
  leaving the gate's columns free.

## Groves

Every grove fills the plot's usable 12 x 12 (local 2..13).

- A low spruce fence runs on the usable edge, except on sides that face a
  curtain.
- A spruce fence gate opens onto the working lane: rows 0 and 1 open onto the
  lane between them (the gate lane), and rows 2 and 3 onto the lane between
  them.
- A **species marker post** stands beside the gate: 2 logs of the grove's own
  wood with a lantern on top.
- A 1-wide dirt-path **walk** runs from the gate across the grove. Leaves are
  pruned to keep 3 rows clear over the walk and 4 rows over the lanes (FILE:
  the ward's `overhead`).
- **Low lanterns** on one oak fence (`farm_kit.tree_lanterns`) stand where
  `farm_kit.lamp_cover` puts them, planned for light 11 so that shading by the
  trunks still leaves every sapling at 9 or more.
- Trees are planted by `farm_kit.plant`, in mixed grown, stump and sapling
  states.

| Plot | Species | Grid (local) | Trees | Ground | Walk x |
|---|---|---|---|---|---|
| (0, 0) | oak | 4 grid x 3, 7, 11 | 8 (one spot lost to the NW corner tower) | grass | 9 |
| (1, 0) | birch | 4 grid | 9 | grass | 9 |
| (2, 0) | cherry | 5 grid x, z 5, 10 | 4 | grass | 8 |
| (0, 1) | acacia | 5 grid | 4 | grass, coarse-dirt patches | 8 |
| (2, 1) | poplar | 4 grid (rows 4, 8, 12) | 9 | grass | 9 |
| (0, 2) | mangrove | 6 grid x, z 4, 10 | 4 propagule spots | mud | 7 |
| (2, 2) | dark oak | 2 x 2 squares at 4, 10 | 4 squares | grass, coarse-dirt patches | 8 |
| (0, 3) | pale oak | 2 x 2 squares | 3 (one lost to the SW corner tower) | pale moss | 8 |
| (1, 3) | giant spruce | 2 x 2 squares | 4 | podzol | 8 |
| (2, 3) | jungle | 2 x 2 squares | 4 | grass | 8 |
| (1, 2) | none (USER) | - | - | grass, fenced, a blank stripped-spruce marker post, 4 low lanterns ready for saplings | - |

In the 4-grid groves whose gate is on the front fence (row 1, poplar), the tree
rows move one block back (4, 8, 12), so that the gate's marker post stays out
of every sapling's 3 x 3 growth column.

**New species** in `farm_kit.SPECIES` / `grow` (ESTIMATE shapes after the
Bedrock trees):

- Acacia: a 2..3 straight foot, two diagonal steps, a flat canopy, and a short
  second branch.
- Mangrove: prop roots round the foot, a trunk of 5..7, a rounded crown and
  hanging propagules, on mud.
- Pale oak: grows as a dark oak (2 x 2) with pale oak logs and pale leaves.
- **Poplar** is new in Minecraft 26.3 "Wilderness Bound". Its wood is a warm
  grey like pale oak, and it grows into a tall narrow tree with red, orange or
  yellow leaves, any colour from the same sapling (the colour is picked by the
  seed here). Its size is not known: ESTIMATE a 9..11 trunk with a columnar
  crown, about 12 tall.

New blocks (library, `blockrender/palette.py`, procedural textures):
acacia_leaves, acacia_sapling, mangrove_log, mangrove_leaves, mangrove_roots,
mangrove_propagule, pale_oak_leaves, pale_oak_sapling, pale_moss_block,
poplar_log, poplar_leaves_red, poplar_leaves_orange, poplar_leaves_yellow and
poplar_sapling. The names of the poplar blocks are guesses until 26.3's real
ids are known.

## Light (USER: light posts to keep mobs away)

- **Light posts** stand at all 16 lane crossings and lane ends. Each one is a
  coarse-dirt edging block under 3 stripped-spruce logs, with a spruce fence
  cap and an arm, and a lantern hanging under the arm. The post stands on a
  grove's usable corner, as the fence's corner post. The arm runs along the
  fence line over one more fence cell (coarse dirt under it too), so the lanes
  stay clear. In column 2 the post sits one block in from ward 1's curtain
  plinth.
- **Check.** Block light uses the Minecraft rule, the one
  `mini_gate_kit.light_levels` uses: a source's level drops 1 per step
  through every cell that is not a full opaque block (leaves pass light).
  Lanterns and campfires are 15 and torches 14. The light comes from one flood
  over the whole build, ward 1's lights included. A spawn cell is any ground
  block of a plot (its whole 16 x 16, lanes included, tower rooms left out)
  with two free cells above it. Dirt path counts as spawnable, to be safe.
  Mobs spawn only at block light 0. Saplings grow at 9+, checked two ways: the
  flood at every planted sapling, and `farm_kit.check_growth` (light
  15 - Manhattan distance, plus the headroom check) at every spot as if it
  held a sapling.

| Plot | Use | Lowest ground light | Lowest sapling light (flood / kit) |
|---|---|---|---|
| (0, 0) | oak | 7 | 11 / 11 |
| (1, 0) | birch | 5 | 11 / 11 |
| (2, 0) | cherry | 6 | 12 / 11 |
| (0, 1) | acacia | 4 | 12 / 11 |
| (1, 1) | logging hut | 4 | - |
| (2, 1) | poplar | 6 | 11 / 11 |
| (0, 2) | mangrove | 4 | 11 / 11 |
| (1, 2) | empty | 6 | - |
| (2, 2) | dark oak | 6 | 11 / 11 |
| (0, 3) | pale oak | 3 | no sapling planted now / 11 |
| (1, 3) | giant spruce | 6 | 11 / 11 |
| (2, 3) | jungle | 7 | 11 / 11 |

Every plot's ground is at light 3 or more, so no mob spawns on it.

## Renders

- `out/ward2_plan.png`: top view with ward 1's west column, each plot
  labelled (north at the bottom, east on the left, as ward 1's plan).
- `out/ward2_iso_front.png`: from the north-west.
- `out/ward2_iso_back.png`: from the south-west.
- `out/ward2_grove.png`: the dark oak grove close up, with the canopy cut away
  4 above the ground.
- `out/ward2_light_post.png`: one light post.
- `out/ward2_gate.png`: mini gate B seen from ward 2, as a slice along the
  lane with the trees left out.
- `out/ward2_context.png`: ward 2 beside the whole of ward 1.

## Constants (`ward2_kit.py`)

| Constant | Value | Source |
|---|---|---|
| `PLOT`, `BORDER` | 16, 2 (usable 12 x 12) | USER |
| `PLOTS` | 3 x 4 | PLAN (accepted) |
| `OVERHEAD` | 4 rows clear over lanes | FILE (ward grid) |
| `WALK_CLEAR` | 3 rows clear over a walk | ESTIMATE |
| `COLOURWAY` | light (new curtain and towers) | ESTIMATE |
| `LAYOUT` | the table above | PLAN; empty plot USER |
| `GATE_SIDE` | rows 0 and 2 +z, rows 1 and 3 -z | ESTIMATE |
| `GRID4`, `GRID5`, `GRID6` | (3, 7, 11), (5, 10), (4, 10) | PLAN spacings 4, 5, 6 |
| `PLANTING` | grid, walk column and ground per species | PLAN grounds; walk ESTIMATE |
| `PATCH_EVERY` | 5 (coarse-dirt patches) | ESTIMATE |
| `STATES_BIG` | grown, sapling, stump, grown | ESTIMATE (as farm_kit) |
| `FENCE`, `GATE` | spruce fence, spruce fence gate | ESTIMATE |
| `MARKER_H` | 2 logs + lantern | ESTIMATE |
| `LAMP_MARGIN` | 2 (lanterns planned for light 11) | ESTIMATE |
| `EMPTY_LAMPS` | (5, 5), (10, 5), (5, 10), (10, 10) | ESTIMATE |
| `PATH`, `EDGE` | dirt path, coarse dirt | USER, PLAN |
| `POST`, `POST_H`, `ARM`, `LANTERN_Y` | stripped spruce log, 3, spruce fence, 2 | PLAN |
| `MOB_MIN`, `LIGHT` | 1; Minecraft block light levels | Minecraft rules |
| `GATE_SEAM` | 1 (first seam of ward 1's west side) | PLAN |
| `PLINTH` | 1 (ward 1's west plinth, 1 out) | FILE (curtain variant buttressed) |
| `HUT_TURN` | 2 (door to the north) | ESTIMATE |
| `HUT_GROUND` | gravel -> dirt path | USER |

## Deviations and open points

- **No 2-wide lane along the curtains.** The plan asked for one, but ward 1's
  grid puts the curtain (4 thick, centred on the plot seam) over the outer
  2-block border, so the outer plots' usable area meets the curtain's inner
  face. Ward 2 keeps ward 1's grid. The groves have no fence on a curtain
  side, because the wall closes them.
- **Ward 1's west curtain plinth and buttresses** stand 1 to 2 blocks out on
  the ward 2 side, on column 2's last usable columns. Ward 1's west seam tower
  projects 2 blocks into the end of ward 2's lane between rows 1 and 2. Both
  stay as built.
- **Corner towers.** The 8 x 8 corner towers stand on the corner plots' usable
  corners, as in ward 1. One oak spot (0, 0) and one pale-oak square (0, 3)
  are left out because the tower stands in their growth column.
- The pale oak grove has no sapling in its current mix of states (2 grown, 1
  stump). Its spots pass the kit check as if planted.
- Poplar: its size and its block ids are guesses (see above).
- 3D export: none yet (renders only).
