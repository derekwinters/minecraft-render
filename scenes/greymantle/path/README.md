# Path, 5 wide

A path in the greymantle style that matches the stone arch bridge
(`bridges/stone-arch/`, Derek's approved bridge: pointed arches, fence
parapet) as it is placed on the world grid with the castle wall's parapet
(PR 114, which follows the wall-rail proposal of PR 129), so the wall, the
bridge and the path read as one design. It is the bridge's deck laid on the
ground with the railing left off: a 3-wide walk between two 1-block edge
rows, all five rows at one level. It has no curb, no raised kerb and no
railing. The light posts are the bridge's (and the wall's) lantern posts,
standing in pairs on the edge rows on every in-game x or z ending in 0.

The brief (Derek, Dec 2026): "Design a greymantle path system that matches
the style of the greymantle bridge. Flatten the sides of the path so it
doesn't have a curb. Have the path include an outer edge so it's 5 blocks
wide and include light posts on the same outer edge. The inner walkable area
should still be 3 wide." Also: no fences.

This replaces the 3-wide evolving path of PR 108. Its laying rule,
junctions, landing, slope rule, stages and post rule are carried over and
reworked for 5 wide. Its curbs and edging options are dropped.

The renders show one **showcase layout**: a demonstration of every part,
not a site. It has the gate stairs and the landing, a straight run, a 4-way
crossing, a 45° bend, a smooth 90° curve, a climb over a mound and back
down, a T junction, and the stone arch bridge's short span (one pointed arch,
8 clear, fence parapet). The bridge is built by its own builder
(`arch_kit.build_bridge`, with its defaults, in grid mode with its west
bank-end post on x 40), unchanged, then moved into place, and the path
carries on past the far bank. The layout's coordinates are world
coordinates for the post rule: posts stand where the in-game x or z ends in 0.

## Across the path

From one side to the other, in the finished stage:

| Row | Block | On the bridge |
|---|---|---|
| Edge row | stone bricks, weathered | the deck's face row, which the rail and the posts stand on (`wall`) |
| Kerb | polished andesite | the deck kerbs (`kerb`) |
| Centre | stone bricks, weathered | the deck paving (`pave`) |
| Kerb | polished andesite | the deck kerbs |
| Edge row | stone bricks, weathered | |

The stone bricks get the style's weathering mix (cracked and mossy bricks),
as on the bridge deck. Junction centres and the landing's centre are chiseled
stone bricks, the bridge's keystone. Half steps use the bridge's own step
slabs: stone-brick slabs on the centre and the edge rows, polished andesite
slabs on the kerbs. The edge rows are part of the path and flush with it;
the walk is the middle three rows. With the kerbs between them the edge rows
read as a band of the same brick as the centre, as on the bridge deck; no
diorite is used.

## Meeting the bridge

The stone arch deck is 5 wide overall with a 3-wide walk (`DECK_W` 5,
`WALK_W` 3), the same as the path, so the path's five rows line up with the
deck's five: the edge rows run into the deck's face rows (stone bricks, the
same block, with the bridge's rail and posts standing on them) and the walk
runs onto the deck walk (andesite kerbs, stone-brick paving: the same
blocks). No taper is needed.

The pointed short span's deck is 8 above the water, and its abutments run 8
back into each bank, which slopes 1:1 up to the deck. The path is laid on the
bank top, level with the deck, and stops at the end-post column: each edge
row runs up to one of the bridge's four bank-end posts. The bridge is placed
with its grid mode (`build_bridge(..., grid=True)`, `grid_origin(...,
west_x=40)`), so the showcase's x is the bridge's world x: its west bank-end
posts on x 40, its block posts on 45 and 55, its lantern posts (both faces)
on 50 and 60, its east bank-end posts on 63. The path's first lantern pair
past the far bank is on x 70, so lantern posts stand on every 0-line along
the path and over the bridge alike. Line posts keep 2 clear of the bank-end
posts. The bridge's stepped deck option would change nothing here: its steps
start on the abutments, so its ends stay at bank level.

## Sizes and sources

| Value | Size | Source |
|---|---|---|
| Path width | 5 | USER |
| Walk width | 3 | USER |
| Edge rows | 1 each side, flush | USER (flush: "doesn't have a curb") |
| Edge row block | stone bricks, weathered | matched to bridge PR 114 (its deck face row) |
| Walk blocks | andesite kerbs, stone-brick centre | matched to the bridge deck |
| Light posts | where the path crosses an in-game x or z ending in 0 | USER (from PR 108); the bridge's lantern posts are on the same 0-lines |
| Post | 1 stone brick, 2 stone-brick walls, lantern (lantern at walking level + 3; the bridge's bank-end posts are now this same post) | matched to bridge PR 114 (its grid lantern post, `LANTERN_POST_BODY` 1, `LANTERN_POST_TOP_N` 2 of `LANTERN_POST_TOP`), laid by its `_lantern_post` |
| Posts per line | a pair, one on each edge row | matched to bridge PR 114 (lantern posts on both faces); `POST_PAIRS = False` alternates sides by the tens digit |
| No line post near another post or a bridge end post | within 2 blocks | ESTIMATE |
| No line post near a junction | within 4 of its centre | ESTIMATE |
| Castle gate and gate stairs | 4 wide | USER |
| Hill height (stairs) | 6 | ESTIMATE (only drawn) |
| Landing pad | 7 x 5 (the path's 5 columns plus an edge row each side) | ESTIMATE |
| Steepest slope | 1 up per 2 along | ESTIMATE (rule) |
| Bridge | the stone arch bridge's short span (pointed, fence parapet), as built by its kit in grid mode, west bank-end post on x 40 | matched to bridge PR 114; x 40 ESTIMATE (any 0-line) |

The constants are at the top of `path_kit.py` (rules, materials) and
`path.py` (layout).

## The stages

Every stage is laid on the **same cells**, so an upgrade only swaps blocks.

| | Stage 1: dirt | Stage 2: paved | Stage 3: finished |
|---|---|---|---|
| Walk | dirt path | cobblestone | polished andesite kerbs, stone-brick centre |
| Edge rows | coarse dirt | stone bricks (they go in here and stay) | stone bricks |
| Junction and pad centre | - | - | chiseled stone bricks |
| Climbs | whole-block steps (dirt path has no slab) | slab half steps (cobblestone; stone brick on the edge rows) | slab half steps (stone brick; andesite on the kerbs) |
| Light posts | - | - | on the edge rows |

## Laying it in game

1. **Centreline.** Mark the centreline from waypoint to waypoint, one block
   at a time and never diagonally. A 45° run is a staircase of single steps
   that alternate x and z.
2. **Two blocks either side.** At every centreline block, lay that block and
   two blocks either side, across the step that arrived at it. The outermost
   block each side is the edge row; the middle three are the walk.
3. **Corners.** At every waypoint where the direction changes, also fill the
   5 x 5 square round it. Its outer ring is edge.
4. **Walk wins.** Where two pieces overlap (a bend, a junction, the
   landing), a block that is walk in either piece is walk. So the walks carry
   straight through and the edge rows turn the corners.
5. **Kerbs.** In the finished stage, a walk block touching an edge block
   (sides or corners) is polished andesite; the rest of the walk is stone
   bricks.

`path_curve_layout.png` shows this in marker colours. On a 45° run the edge
rows come out as a diagonal staircase of single blocks, and the walk is
closed in by them on every side.

## Junctions

The paths simply overlap, and walk wins over edge. Each walk carries
straight through; the edge rows and the andesite kerbs turn the corners.

- **Crossing**: a post on each of the edge rows' four inner corners, a
  chiseled centre.
- **T junction**: posts on the two corners of the branch mouth and one on
  the far edge row facing the branch, a chiseled centre.

## The landing

The castle gate and its stairs are 4 wide; the path is 5. A 7 x 5 pad sits at
the stairs' foot: the path's five columns as walk, inside an edge ring. The
edge ring stops where the stairs land, so the stairs land on walk. 4 to 5
cannot be symmetric: the path's centreline is the stairs' centre moved half a
block toward the side it turns to first, so the path covers all four stair
columns and one more. Posts stand on the pad's two front corners.

## Slopes

At most 1 block up per 2 blocks along, on straight runs only. A half step is
a row of bottom slabs right across all five rows, the edge rows included, so
the edge rows stay flush with the walk on a climb, as on the bridge's stepped
deck. Slabs, not stairs (USER, for the bridge: "all slopes are slabs").

## Light posts

The stone arch bridge's grid lantern post, which is the castle wall's
lantern post (PR 114, PR 129), standing on an edge row as the bridge's stands
on its deck face row: one stone brick (weathered), two stone-brick wall
blocks, then the lantern on top, at walking level + 3 (level with the
bridge's bank-end lanterns). The path lays it with the bridge's own
`arch_kit._lantern_post`, so the two cannot drift apart. The two wall blocks
are a lone post shaft: posts never stand next to each other, so they never
join into a railing. Junction and landing posts are the same post.

Where a run crosses an in-game line ending in 0 (x for east-west and 45°
runs, z for north-south runs), walk across from the centreline along that
line to each edge row and put a post there: a pair, as the bridge has a
lantern post on both faces at every x ending in 0. Junction and landing
posts come first; a line post is skipped within 4 of a junction centre and
within 2 of another post or a bridge bank-end post. `POST_PAIRS = False`
puts one post per line instead: even tens on the -z (north) or -x (west)
edge row, odd tens on the +z or +x one.

The bridge's block posts (stone brick and a stone-brick slab on x ending in
5) and its stone-brick wall rail are its railing, so the path has neither.

## Edge options

`path_edge_options.png` shows the edge row in three of the stone arch
bridge's stones at the bridge head, on the same cells with the same posts:
**A** stone bricks (the default: the deck's own face row, which its posts
stand on, so it runs straight on), **B** polished diorite (its arch ring; the earlier default, a
brighter band), **C** deepslate
bricks (its dark accent: arch springers, cutwater caps).
Choose with `build(..., edge='stone' | 'diorite' | 'deepslate')`.

## Ten proposals

Derek (Dec 2026): "For the sake of the path design, consider the in progress
5 wide bridge final. Come up with 10 design proposals that match the style
for a path." `proposals.py` (shared code in `proposals_kit.py`) lays ten
designs on one test piece, so they compare cell for cell. The piece is a
straight run over world x -3..25 (0-lines x 0, 10, 20 and 5-lines x 5, 15,
25), a 90° bend round (28, 0) and a short run south over z 5 and 10, on
grass that falls 2 blocks away in front of the run so its side shows. No
bridge is drawn: its width is still being settled (PR 114).

All ten keep the standing spec: 5 wide (a 3-wide walk and a 1-block edge row
each side), every row flush, no curb, no fence or wall railing, and light
posts on the edge rows. The light post is the bridge's lantern post (stone
brick, two stone-brick walls, lantern at walking level + 3), plus one on the
bend's outer corner. Every block is one the bridge already uses. They are
proposals: every choice below is an estimate.

| # | Name | Idea | Blocks |
|---|------|------|--------|
| 1 | Bridge rhythm | The bridge deck on the ground, with the bridge's whole post rhythm: lantern pairs on the 0s, one-brick posts on the 5s. | Edge: weathered stone bricks. Walk: polished andesite kerbs, stone-brick centre. Posts: lantern pairs on every 0, block posts on every 5, both edge rows. |
| 2 | Dark border | Deepslate-brick edge rows frame the light walk, as the bridge's deepslate caps frame its stone. | Edge: deepslate bricks, a deepslate course under it where the ground falls away. Walk: andesite kerbs, stone-brick centre. Posts: lantern pairs on every 0. |
| 3 | Plinth edge | Cobblestone edge rows like the bridge's plinth; where the ground falls they step out below grade like its footings. | Edge: cobblestone. Walk: andesite kerbs, stone-brick centre. Side: cobble course + cobblestone stair footing step, below walking level. Posts: lantern pairs on every 0. |
| 4 | Bay bands | Cross bands mark the bridge's 10-block bays on the ground: chiseled stone at every 0, deepslate at every 5, all five rows wide. | Edge: weathered stone bricks. Walk: andesite kerbs, stone-brick centre. Bands: chiseled stone bricks on the 0s (under the lantern pair), deepslate bricks on the 5s. |
| 5 | Diorite trim | Polished diorite edge rows like the voussoir rings, with a chiseled keystone set in the walk between each lantern pair. | Edge: polished diorite. Walk: andesite kerbs, stone-brick centre, a chiseled stone brick in the centre on every 5. Posts: lantern pairs on every 0. |
| 6 | Corbel cornice | Where the ground falls away, the edge row sits on the bridge's corbel course of upside-down stairs, a full brick under each post. | Edge: weathered stone bricks. Walk: andesite kerbs, stone-brick centre. Side: upside-down stone-brick stairs under the edge row, full stone brick under posts. Posts: lantern pairs on every 0. |
| 7 | Staggered lights | One lantern per 0-line, alternating sides, with one-brick posts on both edge rows at the 5s; an all-andesite walk. | Edge: weathered stone bricks. Walk: polished andesite, all three rows. Posts: one lantern on every 0 (front on even tens, back on odd), block posts on every 5, both edge rows. |
| 8 | Buttress posts | Each lantern post is a little buttress: a deepslate-brick base on a cobblestone pad in the edge row, with a cobble footing step on the low side. | Edge: weathered stone bricks, cobblestone under and either side of each post. Walk: andesite kerbs, stone-brick centre. Posts: lantern pairs on every 0 with a deepslate-brick bottom block; cobble course + cobblestone stair footing below grade. |
| 9 | Mossy lane | An old, mossy path: mossy stone-brick edge rows and a heavily weathered walk, like the bridge's oldest masonry. | Edge: mossy stone bricks, a mossy course under it where the ground falls. Walk: andesite kerbs, stone-brick centre in a heavy moss-and-crack mix. Posts: lantern pairs on every 0, mossy block posts on every 5. |
| 10 | Chevron walk | A chevron of andesite and stone brick runs down the walk, with chiseled stone inlays flush in the edge rows on the 5s. | Edge: weathered stone bricks, chiseled stone bricks on every 5. Walk: polished andesite and stone bricks in a chevron, chiseled at the bend. Posts: lantern pairs on every 0. |

Proposals 3, 6 and 8 add blocks below walking level on the low side (a
cobble course, a cobblestone stair footing step, an upside-down stair
course). The footing steps stand one block out from the edge row, on the
fallen ground below the walk, so the path is still 5 wide where you walk.

`python -m blockrender scenes/greymantle/path/proposals.py` writes
`path_proposal_NN_<name>.png` (one labelled view each),
`path_proposals_sheet.png` (all ten, 2 columns x 5 rows, sized for a phone)
and `path_proposals_plan_sheet.png` (the same from above).
`python -m unittest scenes/greymantle/path/test_proposals.py` checks them.

## Renders

`python -m blockrender scenes/greymantle/path/path.py` writes to `out/`:

- `path_finished_iso.png`, `path_finished_plan.png`: the showcase, finished.
- `path_section.png`: the path's cross-section beside the bridge deck's.
- `path_bridge_head.png`: the path meeting the bridge.
- `path_landing.png`, `path_crossing.png`, `path_tee.png`: close-ups.
- `path_slope_stages.png`: the climb cut along the centre line, each stage.
- `path_curve_layout.png`: the laying rule in marker colours.
- `path_compare.png`: the three stages side by side.
- `path_edge_options.png`: the edge row in three stones, at the bridge head.
- `path_proposal_01_bridge_rhythm.png` ... `path_proposal_10_chevron_walk.png`,
  `path_proposals_sheet.png`, `path_proposals_plan_sheet.png`: the ten
  proposals (from `proposals.py`, see above).
- `path_3d/path_finished.litematic`, `path_finished_viewer.html` and the
  placement note: the finished showcase, with ground level at Y 64 and x and
  z as drawn, so the posts sit on in-game lines ending in 0.

`python -m unittest scenes/greymantle/path/test_path.py` checks the widths,
the flush rows, the posts, the stages, the junctions, the landing, the
bridge head and the exports.

## Open questions

- Block posts on the path: the bridge and the wall put a block post on every
  x ending in 5 as part of their railing; the path, which has no railing,
  leaves them out. Add them on the edge rows if the path should read as the
  bridge's parapet cut down.
- Lantern pairs or one post per line (alternating sides): pairs match the
  bridge.
- The edge row's stone: stone bricks (default), polished diorite or
  deepslate bricks.
- Which of the ten proposals (or which mix of them) to build.
- Stages 1 and 2: are they still wanted, and with these edge blocks?
- This design follows PR 114 and PR 129, neither merged: if their posts
  change, the path's posts follow (it uses the bridge's own builder).
