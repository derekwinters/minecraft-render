# Path, 5 wide

A path in the greymantle style that matches the stone arch bridge
(`bridges/stone-arch/`, Derek's approved bridge: pointed arches, fence
parapet). It is the bridge's deck laid on the ground with the fence parapet
cut down flush: a 3-wide walk between two 1-block edge rows, all five rows at
one level. It has no curb, no raised kerb and no fences. The light posts are
the bridge's bank-end lantern posts, standing on the edge rows.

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
(`arch_kit.build_bridge`, with its defaults), unchanged, then moved into
place, and the path carries on past the far bank. The layout's coordinates are world
coordinates for the post rule: posts stand where the in-game x or z ends in 0.

## Across the path

From one side to the other, in the finished stage:

| Row | Block | On the bridge |
|---|---|---|
| Edge row | polished diorite | the bridge's light trim: arch ring, parapet post caps, end-post heads (`accent_a`) |
| Kerb | polished andesite | the deck kerbs (`kerb`) |
| Centre | stone bricks, weathered | the deck paving (`pave`) |
| Kerb | polished andesite | the deck kerbs |
| Edge row | polished diorite | |

The stone bricks get the style's weathering mix (cracked and mossy bricks),
as on the bridge deck. Junction centres and the landing's centre are chiseled
stone bricks, the bridge's keystone. Half steps use the bridge's own step
slabs: stone-brick slabs, polished andesite slabs on the kerbs, and polished
diorite slabs (its post caps) on the edge rows. The edge rows are part of the
path and flush with it; the walk is the middle three rows.

## Meeting the bridge

The stone arch deck is 5 wide overall with a 3-wide walk (`DECK_W` 5,
`WALK_W` 3), the same as the path, so the path's five rows line up with the
deck's five: the edge rows run into the deck's edge rows (stone bricks, the
fence parapet standing on them) and the walk runs onto the deck walk
(andesite kerbs, stone-brick paving: the same blocks). No taper is needed.

The pointed short span's deck is 8 above the water, and its abutments run 8
back into each bank, which slopes 1:1 up to the deck. The path is laid on the
bank top, level with the deck, and stops at the end-post column: each edge
row runs up to one of the bridge's four bank-end lantern posts, which is the
same post the path uses. Line posts keep 2 clear of those end posts. On the
far bank the path starts again just past the end posts. The bridge's stepped
deck option would change nothing here: its steps start on the abutments, so
its ends stay at bank level.

## Sizes and sources

| Value | Size | Source |
|---|---|---|
| Path width | 5 | USER |
| Walk width | 3 | USER |
| Edge rows | 1 each side, flush | USER (flush: "doesn't have a curb") |
| Edge row block | polished diorite | ESTIMATE, matched to the bridge's light trim (open question) |
| Walk blocks | andesite kerbs, stone-brick centre | matched to the bridge deck |
| Light posts | where the path crosses an in-game x or z ending in 0 | USER (from PR 108) |
| Post | cobblestone, stone-brick wall, polished diorite, lantern (lantern at walking level + 3) | matched to the bridge's bank-end lantern post (`END_POST_H` 3) |
| Post side | even tens: the -z (north) or -x (west) edge row; odd tens: +z (south) or +x (east) | ESTIMATE |
| No line post near another post or a bridge end post | within 2 blocks | ESTIMATE |
| No line post near a junction | within 4 of its centre | ESTIMATE |
| Castle gate and gate stairs | 4 wide | USER |
| Hill height (stairs) | 6 | ESTIMATE (only drawn) |
| Landing pad | 7 x 5 (the path's 5 columns plus an edge row each side) | ESTIMATE |
| Steepest slope | 1 up per 2 along | ESTIMATE (rule) |
| Bridge | the stone arch bridge's short span (pointed, fence parapet), as built by its kit | matched to bridge |

The constants are at the top of `path_kit.py` (rules, materials) and
`path.py` (layout).

## The stages

Every stage is laid on the **same cells**, so an upgrade only swaps blocks.

| | Stage 1: dirt | Stage 2: paved | Stage 3: finished |
|---|---|---|---|
| Walk | dirt path | cobblestone | polished andesite kerbs, stone-brick centre |
| Edge rows | coarse dirt | polished diorite (they go in here and stay) | polished diorite |
| Junction and pad centre | - | - | chiseled stone bricks |
| Climbs | whole-block steps (dirt path has no slab) | slab half steps (cobblestone; diorite on the edge rows) | slab half steps (stone brick; andesite on the kerbs, diorite on the edge rows) |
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

The stone arch bridge's bank-end lantern post, standing on an edge row:
cobblestone, a stone-brick wall block, polished diorite, then the lantern on
top. The wall block is the block of the bridge's fence railing, used here as
a lone post shaft: posts never stand next to each other, so it never joins
into a railing (an open question for Derek, since the path has no fences). Where a run crosses an in-game
line ending in 0 (x for east-west and 45° runs, z for north-south runs), walk
across from the centreline along that line to the edge row and put the post
there. Even tens go on the -z (north) or -x (west) edge row, odd tens on the
+z or +x one, so the posts alternate and never depend on walking direction.
Junction and landing posts come first; a line post is skipped within 4 of a
junction centre and within 2 of another post or a bridge end post.
`POST_PAIRS = True` puts one on each edge row instead.

The 10-line rule is kept from PR 108 rather than the bridge's spacing: the
bridge lights only its four bank ends, which says nothing about a path.

## Edge options

`path_edge_options.png` shows the edge row in three of the stone arch
bridge's stones at the bridge head, on the same cells with the same posts:
**A** polished diorite (the default: its arch ring, post caps and end-post
heads), **B** stone bricks (its deck's own edge row under the parapet, so it
runs straight on; without the parapet it reads as part of the walk),
**C** deepslate bricks (its dark accent: arch springers, cutwater caps).
Choose with `build(..., edge='diorite' | 'stone' | 'deepslate')`.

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
- `path_3d/path_finished.litematic`, `path_finished_viewer.html` and the
  placement note: the finished showcase, with ground level at Y 64 and x and
  z as drawn, so the posts sit on in-game lines ending in 0.

`python -m unittest scenes/greymantle/path/test_path.py` checks the widths,
the flush rows, the posts, the stages, the junctions, the landing, the
bridge head and the exports.

## Open questions

- The edge row's stone: polished diorite (default), stone bricks or
  deepslate bricks.
- The post's shaft: the stone-brick wall block, as on the bridge's end posts
  (default), or a full stone-brick block if a wall block reads too much like
  the fence railing.
- Lanterns on the bridge itself: it lights only its four bank ends; the
  path's line posts stop 2 short of them.
- Post spacing: the 10-line rule with alternating sides, or pairs.
- Stages 1 and 2: are they still wanted, and with these edge blocks?
