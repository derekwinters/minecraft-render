# The logging ward (proposal, not yet placed)

A plan for a Järngård logging ward, first proposed as the second ward ("ward 2"; the
files, scenes and outputs here keep that name). It has 3 x 4 plots and sits
**west of ward 1** on ward 1's plot grid, sharing ward 1's west curtain (the
"animal farm wall"). Each tree species gets its own grove plot. The logging hut
module stands on the centre plot, and one plot is kept empty for a future
species. Every walking surface is dirt path, the paths between the plots are
2 wide, and every plot has one fence with the middle 4 of each side left open.
The light sits on the fence line (lanterns on the fence posts) plus a few
shroomlights set flush into the grove floors, so nothing stands about between
the trees. Mini gate form B carries ward 1's lane through the shared wall.
**Its spot is now taken:** ward 2 is Färgargården, the dye ward (`../ward_dye/`),
west of ward 1 on chunks 162..164, -14..-11, sharing that same west curtain
(USER, Dec 2026 and Jan 2027). This plan is kept as drawn; the logging ward is not
ward 2 and has no place yet. The walls between Järngård's wards are being taken
down as the city grows, with no gates between wards (USER, Jan 2027), so mini
gate B below belongs to this first proposal only.
Everything here is a **proposal**. Ward 1's ward file (`scenes/greymantle/wards/v10_ward.json`, kept with the style's data) and its renders
are not changed.

Scenes: `ward2_scene.py` renders every view, the builders are in
`ward2_kit.py` (every size is a named constant with its source), and
`test_ward2.py` runs the checks (it prints the light table when run directly).

```
python -m blockrender scenes/jarngard/ward2/ward2_scene.py
python scenes/jarngard/ward2/test_ward2.py
```

## Decisions and sources

USER = stated for the build (Dec 2026). PLAN = the agreed plan, an estimate unless
noted. FILE / CODE = read from the ward and style data. ESTIMATE = a proposal
made here.

- USER: a logging-focused ward 2, with a plot for each species of tree and a
  plot for a logging hut. All paths in the ward are dirt paths. Lights keep
  mobs away.
- USER: no fences and posts scattered around: one fence ring per plot with 4-wide openings on all four
  sides, 2-wide paths, and no free-standing light posts, marker posts or low
  lanterns among the trees.
- USER: ward 2 goes on the animal farm wall of ward 1, which is its **west**
  curtain (the animal pens are ward 1's column 0).
- USER: the one spare plot is kept empty for a future species.
- USER: mini gate **form B** (the 8 x 4 gate tower, `../../greymantle/mini-gate/`).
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
  ward 1's curtain spec and variant (`railed`, FILE): the deepslate wall rail
  with block posts every 5 and lantern posts every 10 over deepslate
  buttresses, diorite detailing and a slit in every bay, 4 thick, centred on the
  plot seam, with the walk at g + 7. The new NW and SW corner towers (railed, as
  ward 1's) and a railed seam tower mid-way along the west side (seam 2) copy ward 1's. Ward 1's
  west curtain and its NW and SW corner towers form ward 2's east side; none
  of them is rebuilt. Stamped from Mason, `ward2_curtain.mason.yaml`: the
  file draws the ring whole (ward 1's side and towers too, so the runs end
  where they meet them) and the ward leaves out everything on ward 1's
  footprint (`castlekit/ward.py`: `ring_at`, `ring_shared`), as
  `mini_gate_kit.ward2` does for the staked east ward, mirrored. The plot
  ground, fences and groves are laid by `ward2_kit.py` (planting, not
  buildings); the logging hut and mini gate B are Mason files.
- **Paths (USER).** The path between two neighbouring plots is 2 wide: each
  plot gives local 0 and 15 of its 16 x 16 (the chunk grid stays). Every path
  is dirt path. Along the curtains the curtain covers the plot edge (local 0
  and 1) as before, so there is no path there (see Deviations).
- **Plot fence (USER).** Every plot, the hut plot and the empty plot included,
  has one spruce fence ring just inside the path (local 1 and 14, enclosing
  1..14). The middle 4 of each side (local 6..9) are left open, with no gate,
  and the ground in the openings is dirt path. The fence is left out where a
  curtain, a corner or seam tower, ward 1's plinth or buttresses, the mini gate
  or the 4-block apron in front of its passage stand on the line.
- **Fence-post lanterns.** A lantern stands on top of every corner post and on
  every post where the fence stops: both ends of each opening, and where a
  wall, a tower or the gate apron cuts the fence. They light the plots' edges,
  the 2-wide paths and the crossings. There are no other posts in the plots
  (the curtains' lantern posts stand on the wall top).
- **Logging hut (1, 1).** The style's Mason logging hut
  (`scenes/greymantle/logging-hut/logging_hut.mason.yaml`, unchanged, basement
  and all) is stamped onto the plot, its site's corner on the plot's corner.
  Its front door faces north onto the mini gate's path. At render time only,
  its gravel lane becomes dirt path, its grass front apron becomes coarse dirt, and a dirt-path strip runs from the door (local x 9) through
  the fence's north opening to the path. Blocks low over the outer borders are
  trimmed, as the ward kit trims them. The hut module's own lights stay.
- **Mini gate B.** It stands on ward 1's west curtain at its first seam, with
  the passage at world X 2638..2641, Z -210..-207, Y 93. It carries ward 1's
  lane between the stable (plots (0, 0) + (1, 0)) and the animal pens (column
  0) into ward 2's path between rows 0 and 1, in front of the hut door. The
  passage is 4 wide and the path 2, so the plot fences stay off a 4-block
  apron of dirt path in front of the passage. It is stamped from Mason with
  ward 1's ring: `ward1_curtain_gate.variant.toml` is ward 1's
  `curtain.mason.yaml` with one more tower, gate B's (the gate tower of
  `../../greymantle/mini-gate/mini_gate_b.mason.yaml`, turned onto the west
  side), and its passage; `ward2_kit.build_ward1` stamps the ward's ring from
  it in place of the ward file's.

## Groves

Every grove plants inside the plot's 12 x 12 (local 2..13), inside its fence.

- A 1-wide dirt-path **walk** crosses the grove as a cross (one column and one
  row, at local 9 in the 4-grid groves and 8 in the rest), joining the four
  fence openings. Leaves are pruned to keep 3 rows clear over the walk and 4
  rows over the paths and the fence line (FILE: the ward's `overhead`).
- **Flush shroomlights** sit in place of a ground block, in a fixed pattern
  per planting grid (table below). Each pattern alone puts every tree spot
  within 3 steps of a light, so the lights are planned for light 11
  (`LAMP_MARGIN` 2) without leaning on the fence lanterns, which the curtain
  sides lack. None is on a tree cell or on the walk.
- Trees are planted by `farm_kit.plant`, in mixed grown, stump and sapling
  states. The trees stay off the walk; the fence and its lanterns sit outside
  every sapling's 3 x 3 growth column.

| Plot | Species | Grid (local) | Trees | Ground | Walk | Flush lights (local x, z) |
|---|---|---|---|---|---|---|
| (0, 0) | oak | 4 grid x, z 3, 7, 11 | 8 (one spot lost to the NW corner tower) | grass | 9 | 5: pinwheel (3, 4), (10, 3), (11, 10), (4, 11) + (6, 6) |
| (1, 0) | birch | 4 grid | 9 | grass | 9 | 5: pinwheel |
| (2, 0) | cherry | 5 grid x, z 5, 10 | 4 | grass | 8 | 2: (5, 7), (10, 7) |
| (0, 1) | acacia | 5 grid | 4 | grass, coarse-dirt patches | 8 | 2: (5, 7), (10, 7) |
| (2, 1) | poplar | 4 grid | 9 | grass | 9 | 5: pinwheel |
| (0, 2) | mangrove | 6 grid x, z 4, 10 | 4 propagule spots | mud | 8 | 2: (4, 7), (10, 7) |
| (2, 2) | dark oak | 2 x 2 squares at 4, 10 | 4 squares | grass, coarse-dirt patches | 8 | 4: (6, 5), (9, 5), (6, 10), (9, 10) |
| (0, 3) | pale oak | 2 x 2 squares | 3 (one lost to the SW corner tower) | pale moss | 8 | 4 |
| (1, 3) | giant spruce | 2 x 2 squares | 4 | podzol | 8 | 4 |
| (2, 3) | jungle | 2 x 2 squares | 4 | grass | 8 | 4 |
| (1, 2) | none (USER) | - | - | grass inside the fence | - | none (nothing planted; a future grove adds its pattern) |

The poplar rows no longer move back: there is no marker post by an opening.
The species are told apart by their trees; the identifying log under a lantern
post was left out (it would add a second kind of post).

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
poplar_sapling. The poplar blocks are real (Bedrock 26.50 lists `poplar_log`,
`poplar_sapling` and `red_`, `orange_` and `yellow_poplar_leaves`); the leaves
export as `<colour>_poplar_leaves` (docs/tools/exports.md, "Java to Bedrock blocks").

## Light (USER: lights keep mobs away; no scattered posts)

- **Lanterns on the fence posts only**: corners and the ends of every fence
  run (see Layout). **Flush shroomlights** in the grove floors (see Groves).
  No free-standing light posts, marker posts or low lanterns.
- **Check.** Block light uses the Minecraft rule: a source's level drops 1 per step
  through every cell that is not a full opaque block (leaves pass light).
  Lanterns, shroomlights and campfires are 15 and torches 14. The light comes
  from one flood over the whole build, ward 1's lights included. A spawn cell
  is any ground block of a plot (its whole 16 x 16, paths included, tower
  rooms left out) with two free cells above it. Dirt path counts as
  spawnable, to be safe. Mobs spawn only at block light 0. Saplings grow at
  9+, checked three ways: `farm_kit.check_growth` (light 15 - Manhattan
  distance - 1, plus the headroom check) at every spot as if it held a
  sapling; the flood at every planted sapling; and the flood at every sapling
  and stump cell as if a sapling stood there.

| Plot | Use | Fence lanterns | Flush lights | Lowest ground light | Lowest sapling light (flood / kit / as if planted) |
|---|---|---|---|---|---|
| (0, 0) | oak | 7 | 5 | 9 | 11 / 11 / 11 |
| (1, 0) | birch | 10 | 5 | 10 | 11 / 11 / 11 |
| (2, 0) | cherry | 5 | 2 | 7 | 11 / 11 / 11 |
| (0, 1) | acacia | 10 | 2 | 9 | 11 / 11 / 11 |
| (1, 1) | logging hut | 12 (+ the hut's own) | 0 | 8 | - |
| (2, 1) | poplar | 8 | 5 | 8 | 13 / 11 / 11 |
| (0, 2) | mangrove | 10 | 2 | 8 | 11 / 11 / 11 |
| (1, 2) | empty | 12 | 0 | 6 | - |
| (2, 2) | dark oak | 10 | 4 | 9 | 11 / 11 / 10 |
| (0, 3) | pale oak | 7 | 4 | 8 | no sapling planted now / 11 / 10 |
| (1, 3) | giant spruce | 10 | 4 | 10 | 11 / 11 / 10 |
| (2, 3) | jungle | 7 | 4 | 9 | 11 / 11 / 10 |

108 fence lanterns and 37 flush shroomlights in all. Every plot's ground is at
light 6 or more, so no mob spawns on it.

## Renders

- `out/ward2_plan.png`: top view with ward 1's west column, each plot
  labelled (north at the bottom, east on the left, as ward 1's plan).
- `out/ward2_iso_front.png`: from the north-west.
- `out/ward2_iso_back.png`: from the south-west.
- `out/ward2_grove.png`: the dark oak grove close up, with the canopy cut away
  4 above the ground: fence, openings, fence-post lanterns, flush
  shroomlights, the cross walk.
- `out/ward2_fence.png`: a plot fence corner and opening (the empty plot's
  north-west corner) beside the 2-wide path and the next plot's fence.
- `out/ward2_gate.png`: mini gate B seen from ward 2, as a slice along the
  path with the trees left out.
- `out/ward2_context.png`: ward 2 beside the whole of ward 1.

## Constants (`ward2_kit.py`)

| Constant | Value | Source |
|---|---|---|
| `PLOT` | 16 | USER |
| `PATH_W`, `LANE` | 2; local 0 and 15 | USER (2-wide paths) |
| `FENCE_RING` | local 1 and 14 | USER (one fence round each plot) |
| `OPENING` | local 6..9 on every side, no gate | USER (middle 4 open) |
| `BORDER`, `USABLE` | 2; planting in local 2..13 | PLAN |
| `PLOTS` | 3 x 4 | PLAN (accepted) |
| `OVERHEAD` | 4 rows clear over paths and the fence | FILE (ward grid) |
| `WALK_CLEAR` | 3 rows clear over a walk | ESTIMATE |
| `COLOURWAY` | light (new curtain and towers) | ESTIMATE |
| `LAYOUT` | the table above | PLAN; empty plot USER |
| `GRID4`, `GRID5`, `GRID6` | (3, 7, 11), (5, 10), (4, 10) | PLAN spacings 4, 5, 6 |
| `FLUSH_PIN4`, `FLUSH_ROW7`, `FLUSH_MANGROVE`, `FLUSH_SQUARES` | the patterns above | ESTIMATE (checked by COUNT) |
| `PLANTING` | grid, walk, ground and flush pattern per species | PLAN grounds; walk and flush ESTIMATE |
| `PATCH_EVERY` | 5 (coarse-dirt patches) | ESTIMATE |
| `STATES_BIG` | grown, sapling, stump, grown | ESTIMATE (as farm_kit) |
| `FENCE` | spruce fence | ESTIMATE |
| `FENCE_LANTERN` | lantern on a fence post | USER (lights on the fence line) |
| `FLUSH` | shroomlight | ESTIMATE |
| `LAMP_MARGIN` | 2 (lights planned for light 11) | ESTIMATE |
| `PATH`, `EDGE` | dirt path, coarse dirt (hut apron) | USER, PLAN |
| `MOB_MIN`, `LIGHT` | 1; Minecraft block light levels | Minecraft rules |
| `GATE_SEAM` | 1 (first seam of ward 1's west side) | PLAN |
| `GATE_APRON` | 4 (dirt path, no fence, in front of the passage) | ESTIMATE |
| `PLINTH` | 1 (ward 1's west plinth, 1 out) | FILE (curtain variant railed) |
| `HUT` | the style's Mason logging hut, door to the north | FILE |
| `HUT_GROUND` | gravel -> dirt path, grass -> coarse dirt | USER, PLAN |

## Deviations and open points

- **No path along the curtains.** Ward 1's grid puts the curtain (4 thick,
  centred on the plot seam) over the outer plots' local 0 and 1, so the
  planting area meets the curtain's inner face, and the fence ring (local 1)
  lies under the curtain on those sides: the wall closes them. Ward 2 keeps
  ward 1's grid. A side plot therefore has 3 openings and a corner plot 2.
- **Fence cut-outs.** The NW and SW corner towers and ward 1's NW and SW towers
  take the fence's corner on the corner plots; ward 1's seam tower takes a
  few cells by the path between rows 1 and 2. The fence is left off the
  4-block apron in front of the mini gate (cherry's south side and poplar's
  north side stop at their openings' west ends). A lantern stands on each
  post where the fence stops.
- **Flush lights.** The fence lanterns alone cannot reach the inner tree
  spots (8 steps from the fence), so the groves have 2 to 5 shroomlights set
  flush in the ground in a fixed pattern (USER: no posts among the
  trees; a flush block is not a post).
- **Ward 1's west curtain plinth and buttresses** stand 1 to 2 blocks out on
  the ward 2 side, on column 2's last usable columns (a buttress under each
  lantern post, world Z ending in 0; mini gate B takes the one at Z -210).
  The curtains' lantern posts stand on the wall top; they are the wall
  design, not posts in the plots, and the no-posts check leaves them to the
  curtain. Ward 1's west seam tower
  projects 2 blocks into the end of ward 2's path between rows 1 and 2. Both
  stay as built.
- **Corner towers.** The 8 x 8 corner towers stand on the corner plots' usable
  corners, as in ward 1. One oak spot (0, 0) and one pale-oak square (0, 3)
  are left out because the tower stands in their growth column.
- The pale oak grove has no sapling in its current mix of states (2 grown, 1
  stump). Its spots pass the kit check as if planted.
- Poplar: its size is a guess (see above).
- 3D export: none yet (renders only).
