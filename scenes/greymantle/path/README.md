# Path

A path in the greymantle style that grows with the world. It starts as a dirt
path between the parts of the world, then gets paved, then gets finished
with a mixed stone surface, an edging and light posts. Every stage is laid on the **same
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
wide." Later, on the finished path: "A or B. With a lightpost on coordinates
that are divisible by 10 in the direction the path goes. Maybe 5 wide. Maybe
more random texture less consistency."

The renders show one **showcase layout**: a demonstration of every part,
not a site. It has the gate stairs and the landing, a straight run, a 4-way
crossing, a 45° bend, a smooth 90° curve, a climb over a mound and back down,
a T junction and the head of a 3-wide bridge. Its coordinates are world
coordinates for the post rule: posts stand where the in-game x or z ends in 0.

## Sizes and sources

| Value | Size | Source |
|---|---|---|
| Path width | 3 (default); 5 as an option | USER (3 is the bridge width; "Maybe 5 wide") |
| Castle gate width | 4 | USER |
| Gate staircase width | 4 | USER |
| Bridge width | 3 | USER |
| Light posts | where the path crosses an in-game x or z ending in 0 | USER |
| Post side | even tens: the -z (north) or -x (west) side; odd tens: +z (south) or +x (east) | ESTIMATE |
| No line post near another post | within 2 blocks | ESTIMATE |
| No line post near a junction | within half the width + 2 of its centre (3 for 3 wide, 4 for 5 wide) | ESTIMATE |
| Light post | 2 walls + a lantern (lantern at ground + 2) | ESTIMATE |
| Hill height (stairs) | 6 | ESTIMATE (only drawn) |
| Landing pad | 1 wider each side than the wider of stairs and path: 6 x 5 (3 wide), 7 x 5 (5 wide) | ESTIMATE |
| Taper to a 3-wide bridge | the last 2 blocks 3 wide | ESTIMATE |
| Steepest slope | 1 up per 2 along | ESTIMATE (rule) |
| Surface mix weights | see below | ESTIMATE |

Everything else in the showcase (where the crossing, mound, T and bridge
are) is layout for the demonstration. The constants are at the top of
`path_kit.py` (rules) and `path.py` (layout).

## The stages

| | Stage 1: dirt | Stage 2: paved | Stage 3: finished |
|---|---|---|---|
| Surface (a per-block mix) | dirt path 85%, coarse dirt 10%, gravel 5% | cobblestone 85%, mossy cobblestone 8%, andesite 4%, gravel 3% | stone bricks 50%, cracked stone bricks 12%, mossy stone bricks 10%, cobblestone 8%, andesite 8%, polished andesite 8%, gravel 4% |
| Junction centre | - | - | chiseled stone bricks |
| Climbs | whole-block steps | cobblestone slab half steps | stairs matching the block they stand in for (stone brick, cobblestone or polished andesite stairs) |
| Edging | - | - | an option, below (the slab curb until one is chosen) |
| Light posts | - | - | deepslate brick wall x 2 + lantern, on the 10-lines |
| Landing pad | the dirt mix | the cobblestone mix | the stone mix, polished andesite border, chiseled centre |

Stage 2 options on the same cells: a **mossy cobblestone mix**
(cobblestone 60%, mossy cobblestone 35%, gravel 5%) or **gravel**. Gravel
falls, so it needs the dirt under it (it is there already), and it has no
slab: use cobblestone slabs for the half steps.

The stage 3 parts are independent: the edging, the posts and the stone
surface can each be added on their own and in any order. Posts and raised
edgings sit on the grass just **outside** the path, so the walking width
never changes.

### The surface mix

USER: "Maybe more random texture less consistency." Each surface is a
weighted mix, picked block by block. In the kit the pick is a hash of the
block's world position (`path_kit.pick`), so the same spot always gets the
same block whatever else changes, and an upgrade swaps every block in place.
In game, just scatter the minority blocks by eye at about these rates:

- **Stage 3**: stone bricks about half; cracked stone bricks 12%; mossy
  stone bricks 10%; cobblestone, andesite and polished andesite 8% each;
  gravel 4%. There is no centre stripe any more (polished andesite is part
  of the mix).
- **Edging B border rows**: deepslate bricks 55%, cracked deepslate bricks
  20%, deepslate tiles 15%, cobbled deepslate 10%.
- **Stage 1 and 2**: lightly mixed, as in the table above.

Stage 3 risers use the nearest stair to the block they stand in for: stone
brick stairs for any stone brick, cobblestone stairs for cobblestone and
gravel, polished andesite stairs for either andesite (there are no mossy
stone brick or andesite stairs in the palette). Tuff would suit the mix but
is not in the palette yet.

### Edging options

The edge of the finished path is swappable. Every option keeps the walking
width exactly the path's width; options 0 to F leave the lantern posts where they are (G keeps only the 10-line ones);
`path_edging_compare.png` shows them all on the same stretch (a straight, the
4-way crossing and the 45° curve), and `path_finished_options.png` shows A
and B at 3 and 5 wide.

| | Name | Blocks | What it looks like |
|---|---|---|---|
| 0 | `slab` (current default) | deepslate brick slabs | a half-block curb on the grass just outside |
| A | `none` | - | the path meets the grass; posts only |
| B | `border` | the deepslate mix (outer rows) | a flush dark border inlaid in the path itself; nothing raised. The pad border turns deepslate too |
| C | `shoulder` | gravel | a flush 1-wide gravel strip outside, grass beyond |
| D | `kerb` | stone bricks, about a third mossy stone bricks | a full-block kerb, one high, outside the path |
| E | `stairs` | stone brick stairs | a bevelled curb: the high back against the path, the slope facing out. On a 45° run the stairs join into a sawtooth of corner pieces |
| F | `verge` | azalea, poppy, dandelion, cornflower | an azalea bush every 3 blocks along the edge with a flower after each |
| G | `matched` | polished andesite, polished diorite; the bridge's gatepost (cobblestone, stone bricks, polished diorite, lantern) | a flush border matched to the ward stone bridge: see below |

### G: matched to the bridge

Derek (Dec 2026): "I want to make a bridge and path that have the same style.
I also want the posts on the bridge to align on the divisible by 5
coordinates and the lights to be on posts divisible by 10 coordinates. I
don't want fences on the side of the path because we couldn't jump over it.
But we could use a similar material like stone at ground level to keep the
pattern and style consistent."

G is the approved ward stone bridge's 5/10 post grid (`grid=True`) at ground
level, in the bridge's own materials. Both use
`scenes/greymantle/post_grid.py`.

- **Border**: the path's outer row each side in polished andesite, the
  bridge deck's kerb block, flush. At a bridge head the border rows run
  straight on into the deck's kerbs. On a 5-wide path the border is the
  outer row each side, as B.
- **Marks**: on every in-game line ending in 0 or 5, measured as the light
  posts are (x on an east-west or 45° run, z on a north-south run), the
  border block on that line is polished diorite, the cap of the bridge's
  gatepost and its accent (arch ring, coping), flush in the ground. So the
  bridge's posts carry on along the path as light squares in the border. The landing pad's border is marked the same
  way (x along its front and back rows, z along its sides).
- **Lantern posts**: the bridge's bank-end gatepost, standing just off the
  path: cobblestone, stone bricks, polished diorite, a lantern (lantern at
  ground + 3). Only on the 10-lines, on the side the tens digit gives, as
  before.
- **No other posts**: G drops the landing's and the junctions' extra posts
  (they are not on the grid), and lets a 10-line post stand near a
  junction. Nothing beside the path is above ground level except the
  lantern posts.

`path_finished_matched_iso.png` shows it on the showcase; the bridge head
where it meets the bridge is rendered by
`scenes/greymantle/bridges/ward-stone/bridge_grid.py`
(`ward_bridge_head_iso.png`, `ward_bridge_head_plan.png`).

To choose one, pass its name: `path_kit.build(w, layout, 'finished',
height, edging='border')` (or `path.build('finished', edging='border')`). To
make it the stage 3 default, set `edging` in `STAGES['finished']` in
`path_kit.py`. The options are listed in `EDGINGS` there. On a 5-wide path
B's border is the outer row each side, leaving 3 rows of the stone mix.

### Blocks per 10 blocks of straight path

| Stage | 3 wide | 5 wide |
|---|---|---|
| Dirt | 30 dirt path (a shovel on grass or dirt), a few coarse dirt and gravel | 50 |
| Paved | 30, mostly cobblestone | 50 |
| Finished | 30 of the stone mix (about 15 stone bricks), one post (2 deepslate brick walls, 1 lantern), and the edging: 20 slabs (0), none (A), or 20 of the 30 in the deepslate mix (B) | 50 of the stone mix; B: 20 of them deepslate |

Each step on a climb adds one slab (paved) or one stair (finished) per
block of width.

## Light posts

USER: "With a lightpost on coordinates that are divisible by 10 in the
direction the path goes."

- **Where**: a post wherever the path crosses an in-game coordinate line
  ending in 0, measured in the direction the path goes: x = ..0 on a run
  heading east-west, z = ..0 on a run heading north-south. Lay them by the
  F3 coordinates: walk the path, and at every x (or z) ending in 0 put a
  post.
- **45° runs** use the **x** line (x = ..0), the same as east-west runs.
  On a diagonal x and z change together, so either would do; x is chosen
  so that one rule covers everything but north-south runs. The post stands
  on that x, just off the path's edge in z.
- **Which side**: by the tens digit. Even tens (x = 0, 20, 40, -20 ...):
  the -z (north) side of an east-west run, the -x (west) side of a
  north-south run. Odd tens (10, 30, -10 ...): the +z (south) or +x (east)
  side. So the posts alternate sides every 10 blocks, and the side never
  depends on which way you walk.
- **Exactly where**: on the 10-line, the first block off the path walking
  across from the centreline (2 blocks out on a 3-wide straight, 3 on a 5
  wide one).
- **Pairs**: `POST_PAIRS = True` in `path_kit.py` puts a post each side on
  every line instead (twice the posts).
- **Skipped**: no line post within half the width + 2 blocks of a junction
  centre (the junction's own corner posts light it), and none within 2
  blocks of another post (the landing's and junctions' posts are placed
  first and win). So a junction or the landing near a 10-line replaces that
  line's post.

## Width: 3 or 5

USER: "Maybe 5 wide." The width is one parameter: `path.layout(width=5)`,
`path.build('finished', width=5)`; `path_kit.WIDTH` is the default (3 until
chosen). Everything follows the same rule with two blocks either side
instead of one:

- Straights are exactly 5 wide; a 45° run is rows of 6 shifted one block a
  row (about 4.2 true width).
- Corners fill a 5 x 5 square round the waypoint; crossings and T junctions
  meet on a 5 x 5 square; corner posts move out one block.
- Slopes and the edgings work unchanged.
- **Bridges are 3 wide.** A 5-wide path tapers to 3 at a bridge head: the
  outer row each side stops 2 blocks short of the deck, a single symmetric
  step (5 to 3 loses one block each side). `path_finished_taper_5wide.png`
  shows it; the bridge's parapets then line up with the 5-wide path's outer
  rows. The x = 40 post in the showcase stands beside the bridge head.

## Laying a path (the waypoint rule)

A path is a list of **waypoints**, the centreline blocks where it changes
direction. Between two waypoints it runs straight north-south, east-west, or
at exactly 45°.

1. **Centreline.** Walk from one waypoint to the next one block at a time,
   **never diagonally**. A 45° run is a staircase: one step east, one step
   south, one east, one south, and so on. Mark the centreline first (in
   stage 1 it is just the middle row of the dirt path).
2. **One block either side** (two for a 5-wide path). At every centreline
   block, lay that block and one block either side, **across the direction
   of the step that brought you there**. After an east step, lay the blocks
   north and south of it. After a south step, lay the blocks east and west
   of it.
3. **Corners.** At every waypoint where the direction changes, also fill the
   3 x 3 square (5 x 5) centred on it. That fills the outside of the bend,
   so no corner is notched.

What comes out:

- Straight runs are exactly 3 (5) wide.
- A 45° run is **rows of 4 (6), each row shifted one block** (a true width
  of about 2.8 (4.2), the nearest whole-block match). It has no gaps and no
  thin points.
- A **smooth 90° curve** is two 45° bends with a 45° run between them. The
  longer the 45° run, the wider the curve; the showcase uses 6 steps. A
  sharp 90° corner also works: rule 3 makes it a full square corner.

`path_curve_layout.png` shows the rule in marker colours (3 wide): yellow is
the centreline, white is one block either side, red is the corner square.

## Junctions

- **4-way crossing**: the two paths cross on a 3 x 3 (5 x 5) square. In
  stage 3 the centre block is chiseled stone bricks, the curbs stop at its
  corners, and a light post stands on each of the four outer corners
  (diagonally out from the square's corners).
- **T junction**: the branch starts from the main path's centreline. In
  stage 3 a post stands on each corner of the branch mouth, and a third
  stands on the far curb facing the branch.
- No line post is placed within half the width + 2 blocks of a junction
  centre; the junction's own posts light it.
- At stages 1 and 2 a junction is just the paths meeting; nothing is added.

## Slopes

- Climb only on **straight runs**, at most **1 block up per 2 blocks along**.
  Every step is then a riser block followed by at least one flat block.
- The path takes the ground's height on every cell, so the blocks across the
  path are always level.
- **Stage 1**: a whole-block step (one jump). Dirt path has no slab.
- **Stage 2**: a cobblestone slab (bottom half) on the low block of each
  step: a half step, so no jump.
- **Stage 3**: a stair on the low block of each step, facing up the slope,
  matching the block it stands in for (see the surface mix). Raised
  edgings sit on the ground beside it and step up with it.

## The landing at the castle gate

The gate is 4 wide and the stairs down the hill are 4 wide; the path is 3 (or
5). 4 cannot go to 3 or 5 symmetrically (one side or the other has to give
or gain a column), so the landing makes the switch on a flat pad. The rule
for both widths: the path's centreline is the stairs' centre moved half a
block toward the side the path turns to first, so the half-block offset is
used up in the first bend. In the showcase the path turns east first.

**3 wide** (narrowing):

- A **6 x 5 pad** at the foot of the stairs, 6 across (the stairs' 4 and one
  more on each side, so the pad is centred on the stairs) and 5 deep.
- The **path leaves flush with the east three stair columns**.
- In stage 3 a **light post stands in line with the left-over fourth
  column**, at the pad's front edge, and a second post stands on the pad's
  other front corner. The two posts flank the 3-wide exit symmetrically, so
  from the path the exit looks centred, and from the stairs the odd column
  ends in a post.
- Stage 3 pad: the stone mix with a polished andesite border, a chiseled
  pair at the centre on the stairs' axis, and the edging round it.

**5 wide** (widening, `path_finished_landing_5wide.png`):

- A **7 x 5 pad**, one block wider than the path each side, **centred on
  the path**. The path covers all four stair columns plus one more on the
  east (the turn side).
- The stairs therefore land half a block off the pad's centre: one spare
  pad column west of the stairs, two east. That is on the pad's back edge,
  where it reads as the pad reaching toward the way the path goes.
- The two landing posts stand in line with the pad's outer columns, just in
  front of it, flanking the 5-wide exit symmetrically.
- Stage 3 pad: as for 3 wide; the chiseled centre is a single block on the
  path's axis.

Either width: a **5-deep** pad also allows a side exit, centred on its
depth, with no asymmetry at all. That is the option if the path should turn
90° straight away.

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
| `path_finished_options.png` | A, B or G, 3 or 5 wide, with the 10-lines dashed in white |
| `path_finished_matched_iso.png` | edging G, matched to the bridge: border marks on the 5-lines, lantern posts on the 10s |
| `path_finished_landing.png`, `_crossing.png`, `_tee.png` | stage 3 close-ups |
| `path_finished_landing_5wide.png` | the landing for a 5-wide path |
| `path_finished_taper_5wide.png` | a 5-wide path narrowing to a 3-wide bridge |

Run `python -m blockrender scenes/greymantle/path/path.py`; checks:
`python -m unittest scenes/greymantle/path/test_path.py`.

## Open questions

- A, B or G, and 3 or 5 wide: the default stays the slab curb, 3 wide, until
  chosen. G is the one that matches the bridge (recommended after Derek's
  bridge-and-path request); one word in `STAGES['finished']` makes it the
  default.
- One post per 10-line alternating sides, or a pair (`POST_PAIRS`)?
- The mix weights are a first guess; more or less variety is one number
  each in `MIXES`.
- The hill height, and the stairs' material, are estimates: only the 4-wide
  gate and stairs are known.
- Which side the path leaves the landing depends on where it turns first in
  the world. Tell us and the landing flips.
