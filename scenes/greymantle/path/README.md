# Path

A path in the greymantle style that grows with the world. It starts as a dirt
path between the parts of the world, then gets paved, then gets finished
with stone bricks, curbs and light posts. Every stage is laid on the **same
cells**, so an upgrade only swaps blocks: what you laid in dirt is already the
right shape for cobblestone and for stone bricks.

The brief (Derek, Dec 2026): "I will start with just a dirt path to connect
different parts of the world we have. Then I would either replace with
cobblestone, or something else. Then I could add light posts, stone bricks,
slabs, or some other type of blocks to make the path more complete over
time. I would probably start the nice path out from my castle, likely
leading to bridges, etc. I'd need to be able to curve it, make
intersections, etc." And: "3 is good for the path, it is also what the
bridge width is. The only complication is the castle gate is 4 blocks wide
and I have a 4 wide staircase going down the hill in front of the gate, so
I'll need some kind of landing or something to ease the transition to 3
wide."

The renders show one **showcase layout**: a demonstration of every part,
not a site. It has the gate stairs and the landing, a straight run, a 4-way
crossing, a 45° bend, a smooth 90° curve, a climb over a mound and back down,
a T junction and the head of a 3-wide bridge.

## Sizes and sources

| Value | Size | Source |
|---|---|---|
| Path width | 3 | USER (the same as the bridges) |
| Castle gate width | 4 | USER |
| Gate staircase width | 4 | USER |
| Hill height (stairs) | 6 | ESTIMATE (only drawn) |
| Landing pad | 6 across x 5 deep | ESTIMATE |
| Steepest slope | 1 up per 2 along | ESTIMATE (rule) |
| Light post spacing | every 9 blocks along, alternating sides | ESTIMATE |
| Light post | 2 walls + a lantern (lantern at ground + 2) | ESTIMATE |
| No spacing post near a junction | within 3 blocks of its centre | ESTIMATE |

Everything else in the showcase (where the crossing, mound, T and bridge
are) is layout for the demonstration. The constants are at the top of
`path_kit.py` (rules) and `path.py` (layout).

## The stages

| | Stage 1: dirt | Stage 2: paved | Stage 3: finished |
|---|---|---|---|
| Surface | dirt path, about 1 in 8 coarse dirt | cobblestone | stone bricks, a few cracked |
| Centre stripe | - | - | polished andesite on the centreline |
| Junction centre | - | - | chiseled stone bricks |
| Climbs | whole-block steps | cobblestone slab half steps | stone brick stairs (polished andesite stairs on the stripe) |
| Curbs | - | - | deepslate brick slabs just outside the 3 wide |
| Light posts | - | - | deepslate brick wall x 2 + lantern |
| Landing pad | dirt path | cobblestone | stone bricks, polished andesite border, chiseled centre pair |

Stage 2 options on the same cells: a **mossy cobblestone mix** (about a third
mossy) or **gravel**. Gravel falls, so it needs the dirt under it (it is
there already), and it has no slab: use cobblestone slabs for the half
steps.

The stage 3 parts are independent: the curbs, the posts, the stone-brick
surface and the centre stripe can each be added on their own and in any
order. Curbs and posts sit on the grass just **outside** the 3-wide path, so
the walking width stays 3 at every stage and matches the bridge.

### Edging options

The edge of the finished path is swappable. Every option keeps the walking
width exactly 3 and leaves the lantern posts where they are;
`path_edging_compare.png` shows them all on the same stretch (a straight, the
4-way crossing and the 45° curve).

| | Name | Blocks | What it looks like |
|---|---|---|---|
| 0 | `slab` (current default) | deepslate brick slabs | a half-block curb on the grass just outside |
| A | `none` | - | the path meets the grass; posts only |
| B | `border` | deepslate bricks (outer rows), stone bricks (centre row) | a flush dark border inlaid in the path itself; nothing raised. The pad border turns deepslate too |
| C | `shoulder` | gravel | a flush 1-wide gravel strip outside, grass beyond |
| D | `kerb` | stone bricks, about a third mossy stone bricks | a full-block kerb, one high, outside the path |
| E | `stairs` | stone brick stairs | a bevelled curb: the high back against the path, the slope facing out. On a 45° run the stairs join into a sawtooth of corner pieces |
| F | `verge` | azalea, poppy, dandelion, cornflower | an azalea bush every 3 blocks along the edge with a flower after each |

To choose one, pass its name: `path_kit.build(w, layout, 'finished',
height, edging='kerb')` (or `path.build('finished', edging='kerb')`). To
make it the stage 3 default, set `edging` in `STAGES['finished']` in
`path_kit.py`. The options are listed in `EDGINGS` there; the stage 3 tables
above and the block counts below describe the current default, the slab curb.

### Blocks per 10 blocks of straight path

| Stage | Blocks |
|---|---|
| Dirt | 30 dirt path (a shovel on grass or dirt) |
| Paved | 30 cobblestone |
| Finished | 20 stone bricks, 10 polished andesite, 20 deepslate brick slabs, and about one post (2 deepslate brick walls, 1 lantern) |

Each step on a climb adds 3 slabs (paved) or 2 stone brick stairs and 1
polished andesite stair (finished).

## Laying a path (the waypoint rule)

A path is a list of **waypoints**, the centreline blocks where it changes
direction. Between two waypoints it runs straight north-south, east-west, or
at exactly 45°.

1. **Centreline.** Walk from one waypoint to the next one block at a time,
   **never diagonally**. A 45° run is a staircase: one step east, one step
   south, one east, one south, and so on. Mark the centreline first (in
   stage 1 it is just the middle row of the dirt path).
2. **One block either side.** At every centreline block, lay that block and
   one block either side, **across the direction of the step that brought
   you there**. After an east step, lay the blocks north and south of it.
   After a south step, lay the blocks east and west of it.
3. **Corners.** At every waypoint where the direction changes, also fill the
   3 x 3 square centred on it. That fills the outside of the bend, so no
   corner is notched.

What comes out:

- Straight runs are exactly 3 wide.
- A 45° run is **rows of 4, each row shifted one block** (a true width of
  about 2.8, the nearest whole-block match to 3). It has no gaps and no
  thin points.
- A **smooth 90° curve** is two 45° bends with a 45° run between them. The
  longer the 45° run, the wider the curve; the showcase uses 6 steps. A
  sharp 90° corner also works: rule 3 makes it a full square corner.

`path_curve_layout.png` shows the rule in marker colours: yellow is the
centreline, white is one block either side, red is the corner square.

## Junctions

- **4-way crossing**: the two paths cross on a 3 x 3 square. In stage 3 the
  centre block is chiseled stone bricks, the centre stripes stop at the
  square, the curbs stop at its corners, and a light post stands on each of
  the four outer corners (diagonally out from the square's corners).
- **T junction**: the branch starts from the main path's centreline. In
  stage 3 a post stands on each corner of the branch mouth, and a third
  stands on the far curb facing the branch.
- No spacing post is placed within 3 blocks of a junction centre; the
  junction's own posts light it.
- At stages 1 and 2 a junction is just the paths meeting; nothing is added.

## Slopes

- Climb only on **straight runs**, at most **1 block up per 2 blocks along**.
  Every step is then a riser block followed by at least one flat block.
- The path takes the ground's height on every cell, so the blocks across the
  path are always level.
- **Stage 1**: a whole-block step (one jump). Dirt path has no slab.
- **Stage 2**: a cobblestone slab (bottom half) on the low block of each
  step: a half step, so no jump.
- **Stage 3**: a stone brick stair on the low block of each step, facing up
  the slope (a polished andesite stair on the centre stripe). The curb slabs
  sit on the ground beside it and step up with it.

## The landing at the castle gate

The gate is 4 wide and the stairs down the hill are 4 wide; the path is 3. A
4-wide run cannot narrow to 3 symmetrically (one side or the other has to
give up a column), so the landing makes the switch on a flat pad:

- A **6 x 5 pad** at the foot of the stairs, 6 across (the stairs' 4 and one
  more on each side, so the pad is centred on the stairs) and 5 deep.
- The **path leaves flush with three of the four stair columns**: the three
  on the side the path turns to first, so the half-block offset is used up
  in the first bend. In the showcase the path turns east first, so it leaves
  in line with the east three stair columns.
- In stage 3 a **light post stands in line with the left-over fourth
  column**, at the pad's front edge, and a second post stands on the pad's
  other front corner. The two posts flank the 3-wide exit symmetrically, so
  from the path the exit looks centred, and from the stairs the odd column
  ends in a post.
- Stage 3 pad: stone bricks with a polished andesite border, a chiseled
  pair at the centre on the stairs' axis, and the slab curb round it.
- A **5-deep** pad also allows a side exit: a 3-wide path leaving from the
  pad's left or right side is centred on its depth, with no asymmetry at
  all. That is the option if the path should turn 90° straight away.

The stairs, the gate and the bridge stub are the same in every stage: the
stairs and the gate are already built, and the bridge is whichever bridge
design is chosen.

## Renders

| File | Shows |
|---|---|
| `path_compare.png` | the three stages side by side |
| `path_<stage>_iso.png` | the showcase in each stage (`dirt`, `paved`, `finished`) |
| `path_<stage>_plan.png` | the showcase from above with block rulers |
| `path_curve_layout.png` | the curve rule in marker colours |
| `path_landing_stages.png` | the landing in each stage |
| `path_slope_stages.png` | the climb cut along the centre line, per stage |
| `path_paved_alternatives.png` | stage 2 in cobblestone, a mossy mix, gravel |
| `path_edging_compare.png` | the stage 3 edging options on the same stretch |
| `path_finished_landing.png`, `_crossing.png`, `_tee.png` | stage 3 close-ups |

Run `python -m blockrender scenes/greymantle/path/path.py`; checks:
`python -m unittest scenes/greymantle/path/test_path.py`.

## Open questions

- The hill height, and the stairs' material, are estimates: only the 4-wide
  gate and stairs are known.
- Which side the path leaves the landing depends on where it turns first in
  the world. Tell us and the landing flips.
- Post spacing (9) and the edging are proposals. The slab curb is the
  default until one of the edging options is chosen.
