# Path, 5 wide

A path in the greymantle style that matches the stone arch bridge
(`bridges/stone-arch/`, PR 114: the castle-wall body on 20-block bays with
the drawn arch, 5 wide throughout, on the world grid with the castle wall's
parapet), so the wall, the bridge and the path read as one design. It has the
bridge deck's five rows laid on the ground with the railing left off: a
3-wide walk between two 1-block edge rows, all five rows at one level. It has
no curb, no raised kerb and no railing. The light posts are the bridge's (and
the wall's) lantern posts, standing in pairs on the edge rows on every
in-game x or z ending in 0.

The brief (Dec 2026): a greymantle path system in the style of the bridge,
with flat sides and no curb, an outer edge row each side so it is 5 blocks
wide, light posts on those edge rows, a 3-wide walkable middle, and no
fences.

**The surface.** The walk is a randomised chevron: a per-block random mix
of the bridge's stones with only a faint chevron showing through, and no
straight line of one block anywhere on it. The edge rows carry flush
chiseled inlays on the 5s.

The path is laid in three stages on the same cells: dirt path + torches,
cobblestone + torches, and the full build with the lantern posts (below).

The renders show one **showcase layout**: a demonstration of every part,
not a site. It has the gate stairs and the landing, a straight run, a 4-way
crossing, a 45° bend, a smooth 90° curve, a climb over a mound and back
down, a T junction, and the bridge's short span (one 17-clear arch
between buttresses on the 20s, 41 long). The bridge is the stone arch
bridge's own Mason words (`path_bridge.mason.yaml`, its bank ends on x 50 and
90), stamped in place, and the path carries on past the far bank.

The path is written in Mason: `path.mason.yaml`, a `path network:` building
(see "Toward greymantle: the path" in `docs/tools/mason.md`), whose lines
are the numbers below: its routes, junctions, landing, walk mix, posts,
mound and hill, river, gate stub and the stamped bridge.
`path_dirt.variant.toml` and `path_cobblestone.variant.toml` are stages 1
and 2 (the same file, its `path network:` line saying `rough dirt path` or
`rough cobblestone`), and `path_layout.mason.yaml` the curve plan in marker
blocks.
The layout's coordinates are world coordinates for the post rule: posts
stand where the in-game x or z ends in 0.

## Across the path

From one side to the other, in the finished stage:

| Row | Block | On the bridge |
|---|---|---|
| Edge row | stone bricks, weathered; chiseled stone bricks where the path crosses a line ending in 5 | the deck's face row, which the rail and the posts stand on (`wall`); chiseled is its keystone (`feature`) |
| Walk (3 wide) | the randomised chevron mix (below) | the deck's paving and kerbs, its weathering and footing blocks |
| Edge row | as the other | |

The edge rows' stone bricks get the style's weathering mix (cracked and
mossy bricks), as on the bridge deck. Junction centres and the landing's
centre are chiseled stone bricks. The edge rows are part of the path and
flush with it; the walk is the middle three rows.

## The walk: a randomised chevron

Every walk block is picked by its world position (a fixed hash, so the
same block comes out every time) from one of three mixes. The weights are
estimates:

| Block | Dark band | Light band | No band (pad sides) |
|---|---|---|---|
| polished andesite | 50 | 13 | 30 |
| andesite | 20 | 8 | 12 |
| stone bricks | 14 | 46 | 32 |
| cracked stone bricks | 6 | 15 | 11 |
| mossy stone bricks | 3 | 10 | 7 |
| cobblestone | 7 | 8 | 8 |

The **chevron** is the band each walk block is in. Count blocks along the
centreline, take away one for each block out from it, and change band every
2 blocks. So each band is a V across the walk, 2 blocks long, and the dark
(andesite-leaning) and light (brick-leaning) Vs alternate down the path.
They bend with the path, and round a corner square they ring the corner.
About 70 % of a band's blocks have its look, enough for the Vs to show
faintly through the mix.

**No straight lines.** After the pick, the walk is checked along x and z.
Wherever 3 of one block, or 4 of one look (brick: stone, cracked or mossy
bricks; smooth: polished or plain andesite; cobble), stand in a row, the
second block of the run is picked again from its band's mix, leaving out
any block that would still make a run there. This repeats until none is
left. So there are no kerb rows, no centre stripe and no cross bands.

To lay it by hand, keep to the idea rather than the exact blocks: lean
andesite on the dark Vs and brick on the light ones, mix in a few cracked,
mossy and cobble blocks, and never put three of one block in a row.

## Meeting the bridge

The final bridge's deck is 5 wide overall with a 3-wide walk (`DECK_W` 5,
`WALK_W` 3), the same as the path, so the path's five rows line up with the
deck's five: the edge rows run into the deck's face rows (stone bricks, the
same block, with the bridge's rail and posts standing on them) and the walk
runs onto the deck walk (andesite kerbs, stone-brick paving). No taper is
needed.

The deck's walking level is 8 above the water (walk y 71 in the bridge's
frame). Its banks slope 1:1 for 8 blocks up from the water, and its
abutments carry the deck 4 further to the bank-end lantern posts on the
0-lines, 12 from the channel. The path is laid on the bank top, level with
the deck, and stops at the bank-end column: each edge row runs up to one of
the bridge's four bank-end lantern posts. The bridge is placed with its grid
mode (`build(..., grid=True, west_x=50, body='wall', bay=20,
parapet_out='flush', arch20='drawn')`), so the showcase's x is the bridge's
world x: its bank ends on x 50 and 90 (odd 10-lines), its buttresses on 60
and 80 (the 20s), its lantern posts (both faces) on 60, 70 and 80, its block
posts on the 5s. The path's lantern pairs are on 40 before it and 100 after
it, and its inlays on 45 and 95, so the posts stand on every 0-line along
the path and over the bridge alike. Line posts keep 2 clear of the bank-end
posts. The long span (three arches, ends 90 and 170 in the bridge's example)
meets the path the same way at either bank end; it is too long for the
showcase.

## Sizes and sources

| Value | Size | Source |
|---|---|---|
| Path width | 5 | USER |
| Walk width | 3 | USER |
| Edge rows | 1 each side, flush | USER (flush, no curb) |
| Edge row block | stone bricks, weathered | matched to bridge PR 114 (its deck face row) |
| Edge row inlays | chiseled stone bricks on lines ending in 5 | USER |
| Walk | randomised chevron: a hashed per-block mix, bands 2 long, no 3 of one block or 4 of one look in a row | USER (chevron, more random, no straight lines); band length, weights and the look rule ESTIMATE |
| Light posts | where the path crosses an in-game x or z ending in 0 | USER (from PR 108); the bridge's lantern posts are on the same 0-lines |
| Post | 1 stone brick, 2 stone-brick walls, lantern (lantern at walking level + 3; the bridge's bank-end posts are now this same post) | matched to bridge PR 114 (its grid lantern post); `path posts: stone bricks body, stone brick wall shaft 2 high` |
| Posts per line | a pair, one on each edge row | matched to bridge PR 114 (lantern posts on both faces); without `in pairs` the sides alternate by the tens digit |
| No line post near another post or a bridge end post | within 2 blocks | ESTIMATE |
| No line post near a junction | within 4 of its centre | ESTIMATE |
| Castle gate and gate stairs | 4 wide | USER |
| Hill height (stairs) | 6 | ESTIMATE (only drawn) |
| Landing pad | 7 x 5 (the path's 5 columns plus an edge row each side) | ESTIMATE |
| Steepest slope | 1 up per 2 along | ESTIMATE (rule) |
| Bridge | The stone arch bridge's short span (castle-wall body, 20-block bays, the drawn arch, 5 wide flush), `path_bridge.mason.yaml`, west bank-end post on x 50 | USER (PR 114); x 50 ESTIMATE (any odd 10-line) |

Each number is on a line of `path.mason.yaml`, with its source in a note.

## The stages

Three stages: 1, the dirt path block only (not dirt) with
torches on the ground; 2, cobblestone only with torches on the ground; 3, the
full build with lanterns on posts on the 10 coordinates.

Every stage is laid on the **same cells**, so an upgrade only swaps blocks.
The torches of stages 1 and 2 stand on the ground on exactly the cells the
lantern posts take in stage 3 (every post spot: the 0-line pairs, the
junction and landing posts), so the last upgrade swaps each torch for a
lantern post on the same cell.

| | 1 Dirt path + torches | 2 Cobblestone + torches | 3 Full build, lantern posts on the 10s |
|---|---|---|---|
| Walk | dirt path only | cobblestone only | the randomised chevron mix (above) |
| Edge rows | dirt path only (flush with the walk) | cobblestone only | stone bricks, weathered, chiseled inlays on the 5s |
| Junction and pad centre | dirt path | cobblestone | chiseled stone bricks |
| Lights | a torch standing on the ground (on the edge-row cell, at walking level) on every future post spot; no posts | the same torches on the same cells; no posts | the bridge's lantern posts on those cells |
| Climbs | whole-block steps (no dirt path slab) | cobblestone-slab half steps right across all five rows | slab half steps, each walk block's own slab; stone brick on the edge rows |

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
5. **Walk and inlays.** In the finished stage, fill the walk with the
   randomised chevron (above), and set a chiseled stone brick into each
   edge row where the path crosses an in-game line ending in 5.

`path_curve_layout.png` shows this in marker colours. On a 45° run the edge
rows come out as a diagonal staircase of single blocks, and the walk is
closed in by them on every side.

## Junctions

The paths simply overlap, and walk wins over edge. Each walk carries
straight through; the edge rows turn the corners and the random walk
carries on through them.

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
deck. Slabs, not stairs (USER: on the bridge, every slope is slabs).

## Light posts

The stone arch bridge's grid lantern post, which is the castle wall's
lantern post (PR 114, PR 129), standing on an edge row as the bridge's stands
on its deck face row: one stone brick (weathered), two stone-brick wall
blocks, then the lantern on top, at walking level + 3 (level with the
bridge's bank-end lanterns); the `path posts:` line says it. The two wall blocks
are a lone post shaft: posts never stand next to each other, so they never
join into a railing. Junction and landing posts are the same post.

Where a run crosses an in-game line ending in 0 (x for east-west and 45°
runs, z for north-south runs), walk across from the centreline along that
line to each edge row and put a post there: a pair, as the bridge has a
lantern post on both faces at every x ending in 0. Junction and landing
posts come first; a line post is skipped within 4 of a junction centre and
within 2 of another post or a bridge bank-end post. Leaving out `in pairs`
puts one post per line instead: even tens on the -z (north) or -x (west)
edge row, odd tens on the +z or +x one.

The bridge's block posts (one stone brick on x ending in 5) and its
stone-brick wall rail are its railing, so the path has neither. It marks
the 5s with flush chiseled inlays in the edge rows instead. An inlay is skipped within 4 of a junction centre, on the landing
pad, under a post and within 2 of another inlay (where a bend's two runs
cross the same line).

## Edge options

The edge rows are weathered stone bricks with chiseled inlays. Another
edge block (polished diorite, deepslate bricks) is the `edges:` part of the
`path network:` line.

## Renders

`python -m blockrender.mason build scenes/greymantle/path/path.mason.yaml` writes to `out/`
(the sheets' tiles under `out/_path_<sheet>/`):

- `path_finished_iso.png`, `path_finished_plan.png`: the showcase, finished.
- `path_finished_closeup.png`: a straight stretch close up, so the walk's
  texture shows on a phone.
- `path_section.png`: the path's cross-section beside the bridge deck's.
- `path_bridge_head.png`: the path meeting the bridge.
- `path_landing.png`, `path_crossing.png`, `path_tee.png`: close-ups.
- `path_slope_stages.png`: the climb cut along the centre line, each stage.
- `path_curve_layout.png`: the laying rule in marker colours.
- `path_compare.png`: the three stages on the same stretch (the crossing
  and the 45° bend), stacked for a phone.
- `path_3d/path_finished.litematic`, `path_finished_viewer.html` and the
  placement note: the finished showcase, with ground level at Y 64 and x and
  z as drawn, so the posts sit on in-game lines ending in 0.

`python -m pytest -q tests/test_mason_path.py` checks the counts, the
widths, the posts and inlays, the walk (no straight lines), the stages on
the same cells, the half steps, the stamped bridge and the curve plan.

## Open questions

- The walk mix: the weights, the 2-block chevron band and the look rule (no
  4 bricks or 4 andesites in a row) are estimates. Say if the chevron should
  show more or less, or if a block (cobblestone, mossy) should go.
- Block posts on the path: the bridge and the wall put a block post on every
  x ending in 5 as part of their railing; the path marks the 5s with flush
  chiseled inlays instead.
- Lantern pairs or one post per line (alternating sides): pairs match the
  bridge.
- Torches on dirt path: check in game that a torch can be placed on top of a
  dirt path block (it is a little lower than a full block). If it cannot,
  stage 1 needs another block under each torch.
- This design follows PR 114 and PR 129: if their posts change, the
  `path posts:` line and `path_bridge.mason.yaml` change with them.
