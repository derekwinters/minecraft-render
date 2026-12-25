# Stone arch bridge

**Chosen design (Derek): the castle-wall body on 20-block bays with Derek's
arch, 5 wide throughout** (Derek: "yup that's the bridge."): `build(openings,
grid=True, west_x=90, body='wall', bay=20, parapet_out='flush',
arch20='derek')` on the world grid (west bank-end post on x = 90). Buttresses
on the 20s (100, 120, 140, 160 on the long span), lantern posts on the 0s, block posts on the 5s, fences on the deck edges, and
each 17-clear opening built as Derek's arch (see *Derek's arch on the 20-block
bays* and *Derek's runs*). Rendered by `arch_bridge_wallbody20_derek.py`:
`out/arch_bridge_wallbody20_derek_long_iso.png`, `..._front.png`,
`..._closeup.png` and `out/arch_bridge_wallbody20_tudor_vs_derek.png`. The
build defaults are unchanged (`ARCH_STYLE =
'pointed'`, `PARAPET = 'fence'`, `body='plain'`, `bay=10`,
`arch20='four-centred'`), so the chosen design is reached through those
switches.

The previous choice was the pointed (gothic) arches with the fence parapet (the
defaults, shown in `arch_bridge_chosen_site.png`: short span, long span with a
flat deck and stepped long span). That and every other variant here (the other
arch shapes and parapets, the grid placement, the other wall-body options, the
Tudor 20-block bays and the arch smoothing study) are studies kept as switches
and comparison renders.

A sibling of the ward stone bridge: the same castle stone palette, different
details. The arch shape and the parapet are switches, so one builder makes every
combination: round, segmental, pointed (gothic) or flat-lintel openings, and a
fence, posts or solid parapet. No merlons: the crenellated parapet stays the ward
bridge's look. It works over water or over land, as a short span on the shore
abutments alone or as a long span on piers in the water, with a flat deck or, as
an option, a stepped deck. No suspension.

Concept renders only: no 3D exports yet. The user gave no measurements: every
dimension is an ESTIMATE (a design proposal), recorded with its tag in
`arch_kit.py`. Every block is in `blockrender/palette.py`; the polished
andesite slab (kerbs on the deck steps) was added for this module.

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up
(design y is in-game y, water surface at sea level 63); z runs into the build
across the deck: z = 0 is the downstream face, the deck is z 0..4 and the
cutwaters point upstream (+z). x = 0 is the first open cell beside the left
abutment; the abutments run back into the banks from x = -1 and x = span.

## Palette

The ward bridge's blocks (the castle's greymantle style, light colourway),
defined in `arch_kit.PALETTE` so this module does not depend on the castle
folder:

- **Masonry**: stone bricks, weathered by position with cracked (18%) and mossy
  (12%) stone bricks.
- **Arch ring**: polished diorite voussoirs and stairs, chiseled stone-brick
  keystones, deepslate-brick stair springers; the segmental arches add a
  deepslate-brick hood course over the ring.
- **Deck**: stone-brick paving, polished andesite kerbs (stone-brick and
  polished andesite slabs on the steps), a cornice of upside-down stone-brick stairs on both faces; the lintel
  style uses smooth-stone lintels (the castle's paving block).
- **Feet**: cobblestone footings with a cobblestone-stair ledge, a cobblestone
  foot where the abutment faces meet the bank, deepslate-brick stair caps on the
  cutwaters.
- **Lights**: a lantern on each of the four bank-end posts (cobblestone,
  stone-brick wall, polished diorite), nowhere else; on the world grid the
  bank-end posts are lantern posts and the lanterns also stand on the lantern
  posts on world x ending in 0 (see *World grid placement*).

## Switches (`build(openings, arch=, parapet=, stepped=, dry=)`)

| Arch style (`ARCH_STYLE`) | Deck above water | Short span | Long span | Arch |
|---|---|---|---|---|
| `round` | 7 (walk y=70) | 9 clear, rise 5 | 5, 7, 9, 7, 5 on 4 piers (45 clear, 59 long) | semicircle; narrower arches spring higher (y=64, 65) so all share the crown |
| `segmental` | 6 (walk y=69) | 13 clear, rise 3 | 11, 13, 11 on 2 piers (41 clear, 53 long) | flat circular segment, springs at the waterline, hood course over the ring |
| `pointed` (default; the previous choice) | 8 (walk y=71) | 8 clear, rise 6 | 6, 8, 8, 8, 6 on 4 piers (48 clear, 64 long) | two-centred, radius 0.8 x width; the two apex columns meet in stairs |
| `lintel` | 5 (walk y=68) | 6 clear | 5 x 5 on 4 piers (37 clear, 47 long) | flat smooth-stone lintel, bearing 1 on each support |

The deck sits on the ring at the crown (one course; two for the segmental, whose
hood runs over the ring), so each style has its own deck height and its own
bank height; the banks slope 1:1, so each abutment runs back as far as the deck
is high.

| Parapet (`PARAPET`) | Blocks |
|---|---|
| `fence` (default; the chosen design's parapet on the world grid) | a stone-brick wall railing (1 high) between stone-brick posts with polished diorite slab caps, a post every 4 columns and over each pier (on the world grid: the castle wall's block posts on the 5s and lantern posts on the 0s, see below) |
| `posts` | stone-brick posts with diorite slab caps every 3 columns, 2-wide gaps between |
| `solid` | a plain stone-brick wall 1 high with polished diorite slab coping |

- **Stepped deck** (`stepped=True`): from each bank the deck climbs one block at
  a time to a raised crown. Every walking slope is built from slabs, never
  stairs (Derek's rule for all bridges, as on the ward 1 castle entrance): each
  1-block rise is a row of bottom slabs across the full deck width (stone-brick
  slabs, polished andesite slabs on the kerbs) and then the full block, so the
  walk climbs in half-block steps over 2 columns (`STEP_PITCH`). The steps sit
  over the supports, so every bay stays level and its arch rises with it: on the
  long span one slab step on each abutment and one on the bank-side cell of each
  pier up to the middle (crown +3); on the short span two slab steps on each
  abutment, 2 columns apart (crown +2). The parapet steps with the deck (a post
  or a raised piece of wall beside each slab step). The approaches meet the deck
  level with the bank, so there are no ramps. Stairs stay only where nobody
  walks: the arch rings and soffits, the springers, the upside-down cornice, the
  cutwater caps and the footing ledges.
- **Over land** (`dry=True`): the channel becomes a dry grassy hollow at the old
  water level with a 3-wide lane under the bridge; the bridge is unchanged.

## World grid placement (`build(..., grid=True, west_x=100)`)

Derek wants the castle wall, this bridge and the paths to read as one design,
the bridge taking its style from the wall. So on the world grid the bridge
carries **the castle wall's parapet**, the curtain's wall-rail proposal (PR 129:
a continuous stone-brick wall rail, block posts on the 5s, lantern posts on the
0s, buttresses under the lantern posts and joined to them, no diorite slabs). The coordinate is the
in-game one along the bridge (world X or world Z, whichever the bridge runs
along), so paths started anywhere line up. Grid mode is opt-in and works with
the fence parapet only (the chosen design's); with it off, every build is the
approved one block for block.

- **Placement**: `grid_origin(openings, arch, west_x)` gives the offset that puts
  the west bank-end post on world x = `west_x` (a multiple of 10, i.e. on a 0;
  100 in the renders, `GRID_WEST_X`). `build(..., grid=True, west_x=...)`
  returns the World in world x; `info` keeps the bridge's local x and gives the
  offset as `info['ox']` (world x = local x + ox) and the posts as
  `info['grid_posts']`, `(local x, world x, lit)` (lit: a lantern post).
- **Matching the wall**: the bridge's rail stays one stone-brick wall at the
  walking level (top 1 above the walk). The wall's rail stands on its parapet
  row, one block above the walk; on the bridge that row is the deck's
  stone-brick face row (y = walk - 1), so above it every post is the wall's
  stack block for block. Heights below count from the walking level y = walk
  (the rail block).

  | Piece | Where (both faces) | Blocks, bottom to top |
  |---|---|---|
  | Rail | every other column | `stone_brick_wall` at walk (top at walk + 1) |
  | Block post | world x ending in 5 (`BLOCK_POST_GRID` = 5) | one stone brick (weathered mix) at walk in the rail line, nothing above (top at walk + 1, level with the rail top; Derek: "the posts on 5 should only be one block not two") |
  | Lantern post | world x ending in 0 (`POST_GRID` = 10) | stone bricks (weathered mix) at walk (the block post's body, no slab), `stone_brick_wall` at walk + 1 and walk + 2, `lantern` at walk + 3 |
  | Bank-end post | the bank ends (`GRID_END_POST` = `'lantern'`) | the lantern post: stone bricks (weathered mix) at walk, `stone_brick_wall` at walk + 1 and walk + 2, `lantern` at walk + 3 (Derek: "I don't like the diorite capped posts on the shore/anchor sides of the bridge") |

  The deck's edge under the parapet is as approved: a stone-brick face row at
  walk - 1 on z = 0 and z = 4 (the posts' footing, as the wall's parapet row),
  a cornice of upside-down stone-brick stairs at walk - 1 projecting on z = -1
  and z = 5, polished andesite kerbs at walk - 1 on z = 1 and 3 and stone-brick
  paving on z = 2.
- **Posts**: short span with the west post on 100: block posts on 105 and 115,
  lantern posts on 110 and 120. Long span: block posts on 105, 115, ..., 155,
  lantern posts on 110, 120, ..., 160. These replace the approved fence's post
  every 4 columns, the posts over the pier middles and the posts beside the
  slab steps. No diorite or cobblestone anywhere in the parapet rows.
- **Stepped deck**: posts stand on the rail level of their column (beside a slab
  step, the higher neighbour's level, a stone-brick block under it); where a
  slab step has no post the rail just steps up on a stone-brick block.
- **Buttresses** (`LANTERN_CORBEL`, off): the wall puts a buttress under each
  lantern post, joined to it (the corbel stair under the post a full stone
  brick, so buttress and post are one column); the bridge has no analogue. On the bridge the nearest match is an upside-down stone-brick
  stair corbel under the cornice below each lantern post (outer faces); it was
  tried and left off: the cornice is already a continuous corbel course, the
  extra stair reads as a stray step, and the lantern posts fall at different
  places over the arches (on a ring's haunch, over a pier, on an abutment), so
  they don't make a rhythm with the arches the way the wall's buttresses do.
  The toggle is kept and tested.
- **Bank-end posts**: Derek didn't like the approved diorite-capped end posts
  (cobblestone, stone-brick wall, polished diorite, lantern) on the shore ends,
  so on the grid both ends, both faces, are built as lantern posts with the same
  helper (`GRID_END_POST`; stone brick, two stone-brick walls, lantern at
  walk + 3). With grid mode off they stay as approved. With the west one on 100 the
  east one lands on 123 (short span, 24 long) or 163 (long span, 64 long), not
  on the grid. Pending Derek: extending the deck one block onto each bank would
  put the ends on 100 and 125 (short) or 100 and 165 (long); `GRID_END_EXTEND`
  (0) is kept for it and the builder refuses other values until that is decided.

Earlier options for the grid posts (four `LIT_POSTS` styles with diorite tops,
and nine `FENCE_MATERIALS` for rail and posts in one wall block) are removed
with their renders: the rail and posts now follow the wall's stone brick.

## Castle-wall body (option: `build(..., grid=True, body='wall')`)

Derek: "I'm curious if a bridge could look more like the castle walls. Not
exactly a match just with an arch cut out, but the same general design and
style with the buttress design or something. I do like the extra colors on the
bridge still." `BODY = 'plain'` (the default) is the bridge as approved, block
for block; `body='wall'` builds the grid bridge's masonry in the family of the
buttressed curtain with the wall-rail parapet (PR 129). It needs grid mode (the
posts it joins are the grid's), the pointed arches and water; flat or stepped
deck. The deck height is unchanged.

- **Bays: the columns line up** (Derek: "The bridge columns should align with
  the buttress on the bridge"). As on the castle wall, which has a buttress
  under every lantern post every 10, the wall body has its own openings
  (`K.short(body='wall')`, `K.long(body='wall')`): 10-block bays
  (`WALL_BODY_BAY`), 7-clear pointed arches (`WALL_BODY_OPENING`, ratio 0.8
  kept) between the 3-thick piers, each pier centred on a world x ending in 0.
  Every lantern post stands on a buttress and every buttress carries a lantern
  post; every block post on the 5s stands over an arch's crown, on its
  keystone. With the west bank-end post on 100:
  - **Short span**: one 7-clear arch (112..118, centred on 115, jambs 111 and
    119), abutment buttresses under the lantern posts 110 and 120, bank ends
    100 and 130 (31 long; the approved short span is 8 clear, 24 long, ends
    100..123).
  - **Long span**: five 7-clear arches (112..118, 122..128, 132..138, 142..148,
    152..158) on four piers centred on 120, 130, 140, 150; abutment buttresses
    under 110 and 160; bank ends 100 and 170 (71 long; the approved long span is
    6, 8, 8, 8, 6 clear, 64 long, ends 100..163). Five openings and a central
    arch (135) as approved; four bays would be 61 long but centre a pier.
  - **Abutments** run 12 from each bank-end post to the first opening
    (`WALL_BODY_ABUT`, approved 8 = the 1:1 bank slope), so the bank ends land
    on 0-lines and the lantern posts nearest the banks (110, 160) stand on
    masonry; the deck runs 4 onto level bank past the top of the slope. The
    bank ends settle the off-grid east end for this version only.
  - `build` raises a ValueError for body 'wall' with openings that leave a
    lantern post without a buttress, a buttress without a post or a bank end
    off the grid.

- **5-wide option** (`build(..., body='wall', opening=5)`; Derek: "I'd like
  to see a version that is 5 blocks wide instead of 7"). `WALL_BODY_OPENINGS =
  (7, 5)`; the 7-wide stays the default (`WALL_BODY_OPENING = 7`, block for
  block as before). The 10-block bays are kept, so every lantern post still
  stands on a buttress: the arches are 5 clear, centred on the 5-lines (block
  posts on the keystones), between 5-thick piers centred on the 0-lines
  (`K.short(body='wall', opening=5)`, `K.long(..., opening=5)`). With the west
  bank-end post on 100:
  - **Short span**: one 5-clear arch 113..117, abutment buttresses under 110
    and 120, bank ends 100 and 130 (31 long, as the 7-wide).
  - **Long span**: five 5-clear arches (113..117 .. 153..157) on four 5-thick
    piers (118..122, 128..132, 138..142, 148..152), buttresses 110..160, bank
    ends 100 and 170 (71 long, as the 7-wide).
  - **Arch heights**: the same pointed profile (ratio 0.8): rise 4 (columns
    2, 3, 4, 3, 2) against the 7-wide's 5, so under the shared crown (keystone
    row y=69, top open row y=68 on the flat deck) it springs one row higher,
    y=65 against y=64, as the plain bridge's narrower arches do. It reads as a
    lancet, not stubby.
  - **Abutments 13** (`WALL_BODY_ABUT_5`, one more than the 7-wide's 12): the
    narrower arch, still centred on 115, starts one further from the bank (113,
    not 112), so the bank ends stay on the same 0-lines.
  - **Piers**: the pier buttress stays one column on the pier's centre line
    under each lantern post; the cutwater's first nose row spans the full 5,
    the tip row tapers to 3 (tip and shoulders, as the 3-thick pier's), with
    the footing round the corners; the cutwater middle still rises to the
    corbel course. On a 3-thick pier the nose is unchanged.
  - `opening` must be one of `WALL_BODY_OPENINGS` and needs body 'wall';
    openings that do not fit its layout are refused as above.

- **Corbelled parapet**: the cornice gives way to the wall's: a course of
  upside-down stone-brick stairs at walk - 2, 1 out (z = -1 and z = 5), a
  stone-brick parapet row on it at walk - 1, and the grid rail and posts on the
  corbelled line at the walk, with the same stacks (the walk widens by the old
  face rows). Under every lantern post and bank-end post, and on top of every
  buttress, the course is a full stone brick (the wall's `post_join`), so post,
  parapet row and buttress read as one column.
- **Buttresses** (2 steps, as the wall's: the first 1 out, rising solid to the
  corbel course; the second 2 out, 3 rows over its base with a cap; cobblestone
  base rows). The caps are deepslate-brick stairs, like the cutwaters, to keep
  the bridge's colours.
  - **On every pier's middle column** (`PIER_BUTTRESS`), under the lantern
    posts 120, 130, 140, 150: downstream a stepped buttress whose lower cap is
    level with the cutwater tip's (y=65), wrapped by the footing; upstream the
    cutwater's middle rises to the corbel course.
  - **Under the lantern posts over the abutments** (`ABUT_BUTTRESS`), both
    faces: 110 and 120 on the short span, 110 and 160 on the long span. The
    block posts on the abutments (105, 125 short; 105, 165 long) get none, as
    on the wall; the plinth runs under them.
  - **None through an arch**: no lantern post falls over an opening any more,
    so no post stops on the corbel course; the block posts on the 5s over the
    crowns stand on the projecting keystones.
- **Projecting keystones** (`KEYSTONE_CORBEL`): the crown keystones sit at the
  corbel course's height, so they project 1 into it (chiseled) instead of
  being hidden behind it; they carry the block posts on the 5s (115 short;
  115..155 long).
- **Plinth**: the piers' cobblestone footing with its cobble-stair ledge is
  already the wall's plinth (base + base stairs, 1 out). The abutments get the
  same along the bank, both faces: cobblestone on the bank top and a cobble stair
  above it, 1 out, from the waterline (the stair at y=63, level with the pier
  ledges) up the slope to walk - 4.
- **Kept**: diorite voussoir rings, chiseled keystones, deepslate-brick
  springers and cutwater caps, andesite kerbs, cobblestone feet.

- **5 across option** (`build(..., body='wall', parapet_out=0)`,
  `PARAPET_OUT_NARROW`; the other reading of Derek's "5 blocks wide instead
  of 7": the overall width, not the arches). `PARAPET_OUTS = (1, 0, 'flush')`; 1 (7
  across, corbelled out) stays the default, block for block as before.
  Across the deck (z), with the walk at y=71 on the flat deck:

  | Row | 7 across (default, `parapet_out=1`) | 5 across (`parapet_out=0`) |
  |---|---|---|
  | above the walk (y >= 71) | rail and posts on z = -1 and z = 5 | rail and posts on z = 0 and z = 4 (same stacks) |
  | walk - 1 (y=70) | z = -1, 5: stone-brick parapet row; z = 0, 4: face row (walked on); z = 1, 3: andesite kerbs; z = 2: paving | z = -1, 5: the corbel course (upside-down stairs; full bricks at the joins); z = 0, 4: face row (rail on it); z = 1, 3: kerbs; z = 2: paving |
  | walk - 2 (y=69) | z = -1, 5: the corbel course (stairs, joins, projecting keystones) | z = -1, 5: nothing (face plane at z = 0, 4; keystones flush) |
  | across the top | 7 (parapet to parapet), walk 5 | 5 (parapet to parapet), walk 3 |

  - The corbel course stays one row under the parapet, where the plain
    bridge's cornice is, so the top is 5 across but the cornice still reads as
    the wall's corbel (same stairs, same joins).
  - **Joins**: a full stone brick in the course under every lantern post
    (bank ends included) and on top of every buttress, as now; the buttress's
    first step rises one row higher (to y=69 under the join at y=70), so 3
    rows of plain face show under the course above the lower cap instead of 2.
    The upstream cutwater middles also rise to the course.
  - **Keystones flush**: the crown keystone (y=69) is below the course now,
    so there is nothing to project into; a lone chiseled block sticking out
    under the stair course read as a stray bracket, so the block posts on the
    5s stand over the flush keystone (same x) with the course running
    unbroken over it.
  - Buttresses, plinth, bays, arches (7 clear by default; `opening=5` also
    works), ends, length, colours and deck height unchanged. `parapet_out`
    must be one of `PARAPET_OUTS` and needs body 'wall'.

- **5 wide throughout option** (`build(..., body='wall', parapet_out='flush')`,
  `PARAPET_OUT_FLUSH`; Derek: "The whole bridge. I like the fences on the edge
  but I want to see it only 5 total blocks wide."). Rail and posts (same
  stacks) on the deck faces z = 0 and z = 4, walk 3 (kerbs, paving), and
  nothing outside z 0..4 from the arch crown row (walk - 2, y=69 on the flat
  deck) up: no corbel course and no cornice stairs on z = -1 or z = 5.
  Across the deck (z), flat deck:

  | Row | 5 across (`parapet_out=0`) | 5 wide throughout (`parapet_out='flush'`) |
  |---|---|---|
  | above the walk (y >= 71) | rail and posts on z = 0 and z = 4 | rail and posts on z = 0 and z = 4 |
  | walk - 1 (y=70) | z = -1, 5: corbel course; z = 0..4: face rows, kerbs, paving | z = -1, 5: nothing; z = 0..4: face rows, kerbs, paving |
  | walk - 2 (y=69, the crown row) | z = -1, 5: nothing | z = -1, 5: nothing (keystones flush) |
  | walk - 3 (y=68) and below | buttresses, cutwaters, plinth, footings | buttresses (top brick at y=68), cutwaters, plinth, footings |
  | overall | 7 at y=70, 5 above | 5 from y=69 up |

  - **Buttresses kept** (the wall's feature): the same columns as the
    default (under every lantern post, `FLUSH_TOP_DY = 2`), the first step
    rising in full bricks to y=68, the row under the crown row, where it meets
    the deck face directly under its lantern post (`FLUSH_BUTTRESS_CAP = None`:
    no weathering stair, so the column reads as running up into the post's
    face); the lower step and its deepslate cap as before. The upstream
    cutwater middles also stop at y=68.
  - "The whole bridge" could also mean the buttresses go too, leaving the
    below-deck body inside z 0..4 except the footings; not built (it would
    drop the wall's main feature), a follow-up if Derek wants it.
  - Bays, arches (7 clear by default; `opening=5` also works), ends, length,
    colours and deck height unchanged.

- **2x2 bank-end posts option** (`build(..., body='wall', end_post='2x2')`,
  `END_POST_2X2`, `END_POSTS = ('lantern', '2x2')`; Derek: "try a different
  version with the 7 wide top still, but a 2x2 post on the ground connection
  sides"). Built on the default 7 across only (`parapet_out=1`; refused
  otherwise). Each bank-end lantern post becomes a 2x2 gate pier on each
  corner of each end:

  - **Footprint**: the end column on the 0-line (100, or 130 / 170 east) and
    the next column inward along x (101; 129 / 169), by the two outer z
    columns of that side: z = -1 and 0 downstream, z = 4 and 5 upstream.
  - **Stack** from rail level (y=71 on the flat deck): two rows of weathered
    stone bricks (y=71, 72, one row above the rail's top), a bottom
    stone-brick slab cap at y=73 on three cells, and on the outer corner (the
    0-line column on the parapet line, where every lantern post stands) a
    stone-brick wall at y=73 and a lantern at y=74, level with the lantern
    posts' lanterns. One lantern per pier, four per bridge, the same count and
    places as the lantern-post ends: lanterns on all four cells would crowd
    the cap and outshine the run of single lanterns.
  - **Seat**: it stands on the parapet row (z = -1) and the deck's face row
    (z = 0) where they meet the level bank (the bank top is y=70 there), so it
    reads as a gate pier on the ground; no extra plinth (it would sit on the
    grass beside the path). The rail runs into its inner face (x = 102 / 128).
  - The walk narrows from 5 to 3 between the piers, in line with the 3-wide
    approach path. Every other block is the default wall body's.

- **20-block bay option** (`build(..., body='wall', bay=20)` with
  `K.short(body='wall', bay=20)` / `K.long(body='wall', bay=20)`,
  `WALL_BODY_BAY_20`; Derek: "What if the arches of the bridge were 20 long
  instead of 10? Keep the buttress on each 20, keep the posts on each 10.").
  Rendered 5 wide throughout (`parapet_out='flush'`, Derek's latest); it also
  builds with the 7-across (`parapet_out=1`) and 5-across (`0`) parapets.

  - **Bays**: 3-thick piers, each with its downstream buttress (and the
    cutwater upstream), centred on the world x that are multiples of 20
    (119..121 around 120, 139..141 around 140); one 17-clear arch between each
    pair, centred on the odd 10-line (122..138 around 130).
  - **Posts unchanged**: a lantern post on every 0-line and a block post on
    every 5. So the lantern posts on the 20s stand over their buttresses, the
    ones on the odd 10s (110, 130, 150) over the arch crowns on the chiseled
    keystones, and the block posts on the 5s over the haunches. Every buttress
    still carries a lantern post; the build refuses openings that put a
    buttress off the 20s or an arch off-centre.
  - **Arch profile**: a 17-wide two-centred arch at the bridge's ratio 0.8
    would rise 13 rows (even a semicircle rises 9), and there are 6 rows
    between the water (y=63) and the crown's top open row (y=68) under the
    deck at y=71. The deck keeps its height, so these arches are
    **four-centred (Tudor) pointed arches** (`ARCH_PROFILE_20`,
    `four_centred()`): from each jamb a haunch arc of radius 3.5
    (`ARCH_20_HAUNCH_R`) centred on the springing line, 60 degrees round
    (`ARCH_20_PHI`), then a flat crown arc meeting its mirror at the apex.
    Rows open per column: 2, 3, 3, 4, 4, 5, 5, 5, 6, 5, 5, 5, 4, 4, 3, 3, 2;
    only the keystone column reaches the full rise (`ARCH_20_RISE = 6`), so
    the crown reads pointed. Springing at the waterline (y=63), keystone
    y=69, deck face y=70, walk y=71, all as the 10-block bays. Diorite rings,
    chiseled keystones and deepslate springers as before. The pier footing's
    cobblestone stairs (y=63) sit in the bottom row of the opening beside each
    pier, as a ledge at the springing.
  - **Abutments and ends**: the 10-block bay's rule kept (`WALL_BODY_ABUT_20 =
    12`): the opening starts 2 past the first 20-line in from each bank, whose
    lantern post stands on the abutment's buttresses (both faces), and the
    bank end is 10 beyond it, on an odd 10-line, with a bank-end lantern post
    (no buttress) as now. Ends on the 20-lines instead would need 22-long
    abutments, the deck running 14 onto level bank. The example puts the west
    end on 90 (`WALL_BODY_WEST_X_20`, the default `west_x` for `bay=20`).
  - **Short span**: one arch 102..118 centred on 110, abutment buttresses on
    100 and 120, ends 90..130 (41 long; the 10-block bay's: 31).
  - **Long span**: three arches centred on 110, 130 and 150 on piers 120 and
    140, abutment buttresses 100 and 160, ends 90..170 (81 long). The nearest
    to the 10-block bay's 71 with a central arch; two arches would be 61.
  - Cutwaters, plinth, footings, buttress steps, rail, posts and colours as
    the 10-block bays. Flat and stepped decks both build (stepped, the arches
    rise with the deck as before).

- **Derek's arch on the 20-block bays** (`build(..., body='wall', bay=20,
  arch20='derek')`, `ARCH_20_DEREK`; Derek, on the study arch: "arch is
  good"). Every 17-clear opening is built from the study's column profile
  (`DEREK_RUNS`, `DEREK_ENDS`, `DEREK_CROWN`, `DEREK_KEYSTONE` in
  `arch_kit.py`, which `arch_runs.py` now builds the study from too, so the two
  cannot drift) instead of `four_centred()`. Everything else is the 20-block
  bay as above; the default (`arch20='four-centred'`) is unchanged block for
  block.

  - **Columns** (soffit underside over the springing line S): 1 jamb stair
    S/S+0.5 (deepslate brick on the faces), 2 stair S+3/S+3.5, 3 stair
    S+4/S+4.5, 4-5 top slab S+4.5, 6-7 block S+5, 8-10 top slab S+5.5,
    chiseled keystone in the ring row S+6 above 9, 11-17 mirrored. Polished
    diorite ring, slabs and stairs on the faces, stone-brick slabs and stairs
    between, the diorite ring down each riser and up each jamb, as in the study.
  - **Fit**: the keystone row goes where the Tudor keystone is (y=69, walk - 2,
    right under the deck face row y=70), which puts S on y=63, the waterline,
    where the Tudor arches spring too. So the study's levels carry over
    exactly (jamb stair 63/63.5, crown slabs 68.5, keystone 69), with the same
    spandrel as the Tudor arches, and the deck (walk y=71), piers, cutwaters,
    footings and posts are unchanged. Nothing had to move to fit.
  - The jamb stairs sit in the pier footing's ledge row (y=63) at each
    opening's end columns, between the faces; the cobblestone ledge stays
    around the pier outside the faces and below the water.

| Constant | Value | Source |
|---|---|---|
| BODY | 'plain' ('wall' rendered) | USER (Derek): a bridge in the castle wall's general style, buttresses, keep the bridge's colours |
| PARAPET_OUT (parapet corbelled out, the default) | 1 | USER via the wall (PR 129) |
| PARAPET_OUT_NARROW (`parapet_out=0`: parapet on the deck faces, 5 across) | 0 | USER (Derek): a version 5 wide across instead of 7 |
| PARAPET_OUT_FLUSH (`parapet_out='flush'`: 5 wide from the crown row up) | 'flush' | USER (Derek): the whole bridge 5 wide, fences on the edge |
| FLUSH_TOP_DY (flush: buttress columns and cutwaters stop at walk - N - 1) | 2 | COUNT (crown row at walk - 2) |
| FLUSH_BUTTRESS_CAP | None (full brick top) | ESTIMATE |
| PARAPET_OUTS (the parapet_out values built) | (1, 0, 'flush') | COUNT |
| END_POST (bank-end post, the default) | 'lantern' | USER (Derek): no diorite-capped posts at the bank ends |
| END_POST_2X2 (`end_post='2x2'`) | '2x2' | USER (Derek): 2x2 posts at the bank ends |
| END_PIER_W | 2 | USER (Derek): 2x2 |
| END_PIER_BODY (brick rows from rail level) | 2 | ESTIMATE |
| END_PIER_CAP | stone-brick slab | ESTIMATE |
| END_PIER_LANTERN (wall + lantern on the outer corner) | 'outer' | ESTIMATE |
| BUTTRESS_STEPS | 2 | USER via the wall (PR 129) |
| BUTTRESS_STEP2_UP (rows of the lower step over its base, the last a cap) | 3 | ESTIMATE |
| BUTTRESS_CAP | deepslate-brick stairs | ESTIMATE (keep the bridge's colours) |
| BUTTRESS_CLEAR (lower caps and plinth stairs at most walk - N) | 4 | ESTIMATE |
| BUTTRESS_MIN_ROWS (rows a buttress must show) | 2 | ESTIMATE |
| PIER_BUTTRESS, KEYSTONE_CORBEL | True, True | ESTIMATE |
| ABUT_BUTTRESS (under the lantern posts over the abutments only) | True | USER (Derek): columns align with the buttresses |
| WALL_BODY_BAY (pier and buttress spacing, lantern post on each) | 10 | USER (Derek): columns align with the buttresses; as the wall, every 10 |
| WALL_BODY_OPENING (clear, between 3-thick piers) | 7 | COUNT (WALL_BODY_BAY - PIER_T) |
| WALL_BODY_SHORT | (7,) | ESTIMATE (approved: 8) |
| WALL_BODY_LONG | (7, 7, 7, 7, 7) | ESTIMATE (approved: 6, 8, 8, 8, 6) |
| WALL_BODY_ABUT (bank-end post to first opening) | 12 | COUNT (bank ends on 0-lines, lantern post 110 on the abutment) |
| WALL_BODY_OPENINGS (the clear openings built; WALL_BODY_OPENING the default) | (7, 5) | USER (Derek): a version with 5-wide arches beside the 7-wide |
| WALL_BODY_OPENING_5 | 5 | USER (Derek): a version with 5-wide arches |
| WALL_BODY_PIER_5 (pier thickness with 5-clear arches) | 5 | COUNT (WALL_BODY_BAY - WALL_BODY_OPENING_5) |
| WALL_BODY_SHORT_5, WALL_BODY_LONG_5 | (5,), (5, 5, 5, 5, 5) | USER (Derek) via the 7-wide (same counts of arches) |
| WALL_BODY_ABUT_5 | 13 | COUNT (arch centred on the 5-line, bank ends on the same 0-lines) |
| WALL_BODY_BAY_20 (`bay=20`) | 20 | USER (Derek): arches 20 long, buttress on each 20, posts on each 10 |
| WALL_BODY_BAYS | (10, 20) | USER (Derek): the 10-block bay (default) and the 20-block bay |
| WALL_BODY_OPENING_20 | 17 | COUNT (WALL_BODY_BAY_20 - PIER_T) |
| WALL_BODY_SHORT_20, WALL_BODY_LONG_20 | (17,), (17, 17, 17) | ESTIMATE (one arch on 110; three, 81 long) |
| WALL_BODY_ABUT_20 | 12 | COUNT (WALL_BODY_ABUT: the 10-block bay's abutment rule) |
| WALL_BODY_WEST_X_20 (west bank end, `bay=20` default) | 90 | ESTIMATE (an odd 10-line; long span ends on 170 as the 10-block bay) |
| ARCH_PROFILE_20 | 'four-centred' | ESTIMATE (a two-centred 17-wide arch does not fit under the deck) |
| ARCH_20_RISE (open rows, water to crown) | 6 | COUNT (deck_h - 2 - crown + 1) |
| ARCH_20_HAUNCH_R, ARCH_20_PHI | 3.5, 60 degrees | ESTIMATE |
| ARCH_20S (`arch20=`) | ('four-centred', 'derek') | COUNT: the 20-block bay's arches, four-centred the default |
| DEREK_RUNS | 8-10 slab, 6-7 block, 4-5 slab | USER (Derek) |
| DEREK_ENDS (columns 3, 2, 1 over S) | 4/4.5, 3/3.5, 0/0.5 | USER (Derek: stairs at 2-3, 2 up one block); jamb ESTIMATE |
| DEREK_CROWN, DEREK_KEYSTONE | S + 5.5, S + 6 | COUNT (the study) |

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_wall_body.py`
writes `out/arch_bridge_wallbody_*.png`: short_iso, long_iso, front (long span,
in-game X and Y) and vs_current (a run of the wall stand-in from
`arch_bridge_grid.py`, the wall-body long span and the current grid long span,
front elevations on the same x); and for the 5-wide option
`out/arch_bridge_wallbody5_*.png` (short_iso, long_iso, front) and
`out/arch_bridge_wallbody_7_vs_5.png` (the long span front elevations, 7-wide
above 5-wide, on the same x ruler); and for the 5 across option
`out/arch_bridge_wallbody_narrow_short_iso.png`, `..._narrow_long_iso.png` and
`out/arch_bridge_wallbody_width_compare.png` (cross-sections looking west
through the lantern post 110 and the crown 115, 7 across beside 5 across, with
a z ruler); and for the 5 wide throughout option
`out/arch_bridge_wallbody_flush_short_iso.png`, `..._flush_long_iso.png` and
`..._flush_section.png` (cross-sections through 110 and 115 with a z ruler);
and for the 2x2 bank-end posts `out/arch_bridge_wallbody_endpier_short_iso.png`,
`..._endpier_long_iso.png` and `..._endpier_closeup.png` (the west end close
up); and for the 20-block bay option (5 wide throughout)
`out/arch_bridge_wallbody20_short_iso.png`, `..._long_iso.png`, `..._front.png`
(in-game X ruler) and `out/arch_bridge_wallbody_10_vs_20.png` (long span front
elevations, 10-block bays above 20-block bays, on the same x ruler).
`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_wallbody20_derek.py`
writes the 20-block bays with Derek's arch (long span, 5 wide throughout):
`out/arch_bridge_wallbody20_derek_long_iso.png`, `..._front.png` (in-game X
ruler), `..._closeup.png` (the west arch with the columns 1-17 numbered) and
`out/arch_bridge_wallbody20_tudor_vs_derek.png` (long span front elevations,
four-centred above Derek's arch, on the same x ruler). Tests: the
`WallBody`, `WallBody5`, `WallBodyNarrow`, `WallBodyFlush`, `WallBodyEndPier`,
`WallBody20`, `WallBody20Derek` and `WallBodyPinned` (the 7-wide, 5-wide, 5-across and plain grid
builds' digests) classes in `test_arch_grid.py`.

## Arch smoothing study (`arch_smoothing.py`)

Derek: "Just render me a few arches. I'm curious about using slabs and stairs to
help smooth out the arch instead of just stairs." Arch close-ups only; the bridge
builds are unchanged. Each arch stands alone in a short piece of spandrel, 5 deep
like the deck, 3 columns of masonry each side and 2 rows above the keystone, in
the bridge's materials (diorite ring on the faces, chiseled keystone,
deepslate-brick springers, stone-brick soffit): the 17-wide four-centred arch of
the 20-block bay and the 7-wide pointed arch of the 10-block bay. All three
versions keep the bridge's whole-row outline, so the opening is the same; only
the top open cell of a column may hold a half-block piece.

- **Stairs only (current)**: the bridge as built, an upside-down stair in every
  column whose neighbour is lower, facing it; deepslate-brick springers in the
  jamb columns on the faces.
- **Stairs and slabs**: half-block steps. Walking from each jamb to the crown,
  where the outline climbs one row into a run of two or more level columns, the
  first column of the run gets a top slab (a whole-row step becomes two half
  steps); where it climbs one row into a single column, or two rows at once (the
  steep haunch), that column gets an upside-down stair facing down the slope; a
  lone apex column a row above both neighbours gets a top slab. Springers as now.
- **Slabs only**: the same plan with every stair a top slab; a deepslate-brick
  slab at a jamb only where it stays on or above the curve.

Faces: polished diorite slabs and stairs; between them stone-brick slabs and
stairs. Every piece the smoothing adds sits on or above the arch's ideal curve
rounded down to the half block. The outline is the curve rounded to whole rows
and mostly sits at or just below it, so the rule works from the outline's steps
rather than rounding the curve afresh (that would leave the 17-wide almost
untouched). On the 17-wide arch, which climbs a row every two columns, the slabs
replace all seven soffit stairs and the curve becomes even half-block steps (so
stairs and slabs and slabs only differ only at the springers); on the 7-wide
arch the haunches keep a stair each and the two columns beside the keystone get
slabs, which sharpens the point.

`out/arch_smoothing_17.png` and `out/arch_smoothing_7.png`: front elevations of
the three versions stacked (top to bottom: stairs only, stairs and slabs, slabs
only); `out/arch_smoothing_iso.png`: the 17-wide arch's three versions from
below, so the soffit shows. Tests:
`python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_smoothing.py`.

### Derek's runs (`arch_runs.py`)

On the slabs-only 17-wide arch Derek first asked for "a 3 slab middle. Then 3
blocks, then 2 slabs, etc.", then gave the columns exactly, counting 1 to 17
across the opening (9 under the keystone): "8-10 is slab, 6-7 / 11-12 is block,
4-5 / 13-14 is slab". Columns 4 to 14 are level runs going outward from the
crown, mirrored about column 9, each run half a block lower than the one inside
it. On the version that carried that half-block alternation on out to the
jambs he said: "The arch should get steeper after the pattern I stated." On two
steeper endings (column 3 a stair or a slab, 2 a block) he then said: "2,3 and
15,16 should be a stair." So columns 2, 3, 15 and 16 are each an upside-down
stair, its low half outward (facing down the slope), and 1 and 17 stay the
deepslate-brick jamb stair. Of the two drop sequences shown next (gentle, half a
block per half column; steep, 2 blocks per column) he took the steep one and said:
"Move 2 and 16 up one block". That is Derek's arch. Columns 1 to 17 (soffit
underside, y; a stair as its two halves, left then right):

| Version | 1 | 2 | 3 | 4-5 | 6-7 | 8-10 | 11-12 | 13-14 | 15 | 16 | 17 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Derek's arch | jamb stair 63/63.5 | stair 66/66.5 | stair 67/67.5 | slabs 67.5 | blocks 68 | slabs 68.5 | blocks 68 | slabs 67.5 | stair 67.5/67 | stair 66.5/66 | jamb stair 63.5/63 |

Column 3's inner half is level with column 4's slabs and column 2 is a block
below 3, a smooth curve; the jamb stair's outer half sits on the springing line,
so between 2 and 1 the soffit drops 2.5 blocks (66 to 63.5) and the sides run
nearly straight down into the springer. That drop is a tall riser on column 1,
solid wall faced with the diorite ring, so nothing is open. The jamb stairs are
deepslate brick on the faces, stone brick between them; the ring, slabs, blocks
and stairs are polished diorite on the faces, the soffit between them stone-brick
slabs, blocks and stairs. The crown (keystone row y=69 above column 9, the middle
slabs under it) and the springing line (y=63) are the study's; the jambs run
straight down from the jamb stair. The column profile is kept in `arch_kit.py`
(`DEREK_*`, relative to the springing line) and shared with the 20-block bay's
`arch20='derek'` option.

`out/arch_runs_17.png`: front elevations stacked (the study's slabs only for
reference, then Derek's arch) with the columns numbered 1 to 17;
`out/arch_runs_iso.png`: Derek's arch from below. Tests:
`python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_runs.py`.

## Arch drawings from text (`arch_text.py`, `arches/*.arch`)

Derek: "I want a way to use mason, or maybe a new system, to define these 2D
renders as well." Each flat front-view arch drawing can be written as a short
text file in `arches/` instead of Python. `arch_text.py` reads every `.arch`
file there and draws it in the arch runs' style: the weathered stone-brick wall,
the diorite ring, the slabs, blocks and stairs under it, the chiseled keystone,
one label per run line and the columns numbered across the bottom. It builds
with `arch_runs.py`'s own builder (`soffit_piece`), so a file draws exactly what
the hand-coded arches draw. Derek's final 17-wide arch,
`arches/arch_17_final.arch` (without its comments and title):

```
arch: 17 wide
ring: diorite
wall: stone bricks
keystone: chiseled, above 9
8-10: slab
6-7: block, down 1/2
4-5: slab, down 1/2
3: stair, down 1/2
2: stair, down 1
1: stair, down 3
```

One fact per line, `word: value`, in any order, except that the run lines are
read from the crown outward. `#` starts a comment.

- `arch: 17 wide`: the opening's width; its columns are numbered 1 to 17 left
  to right.
- Run lines, `8-10: slab` or `3: stair, down 1/2`: the piece under the ring in
  those columns, and how far its underside is below the run just inside it.
  The first run line is the crown, under the keystone row, and has no `down`.
  The right half mirrors the left (column 6 is column 12 mirrored), so only the
  left half is needed; both sides may be written too, as `6-7 / 11-12: block`
  or `6-7, 11-12: block`.
- Pieces: `slab` (a top slab, its underside half a block under the ring),
  `block` (the ring itself, nothing under it) and `stair` (an upside-down stair
  facing into the opening). A stair's underside is its lower, outer half; the
  run outside it measures `down` from there. A slab's underside is always half a
  block off the rows and a block's or stair's on a row, so the amounts have to
  add up (the file says so with the line number if they do not).
- Amounts: `1/2`, `half`, `1`, `1 1/2`, `1.5`, `1½`, `2`; `up 1/2` raises a run.
- `ring:` (default polished diorite; plain `diorite` means polished diorite as
  on the bridge) gives the ring and the face slabs and stairs; `wall:` (default
  stone bricks, weathered as on the bridge) the spandrel and the soffit between
  the faces; `jamb:` (default deepslate bricks) the slab or stair in columns 1
  and 17 on the faces (`jamb: ring` for none; `jamb: deepslate bricks, faces
  only` leaves the jamb columns open between the faces, as the smoothing study
  builds its springers); `keystone: chiseled, above 9` (default; `keystone:
  none` for none).
- Optional: `title:` (the label at the arch's top left), `rise: 6` (rows from
  the springing line up to the keystone row, default 6, the study's y=63 to
  y=69), `mirror: off` (every column given; a run then measures from the column
  next to it toward the crown).

So the smallest file is `arch:` and the run lines. Mistakes come back as one
plain message naming the file and line: an unknown word or piece, a column
given twice or not at all, a range that is not mirrored, a run written before
the run inside it, an amount that is not a whole or half block, a piece that
would drop below the springing line.

`arches/arch_17_final.arch` is Derek's final arch, `arch_runs.py`'s arch:
stairs at 3 (67/67.5) and 2 (66/66.5), then the jamb stair at 1 with its outer
half on the springing line (63/63.5), `1: stair, down 3`; the 2.5-block drop
from 2 to 1 is column 1's solid wall, faced with the diorite ring.
`runs_gentle.arch` is the same but for column 1 (`1: stair, down 1`, the jamb
stair at 65/65.5); it and `runs_steep.arch` (`2: stair, down 2`, `1: stair,
down 2`) keep the two earlier stair endings, from before Derek raised 2 and 16,
and `runs_reference.arch` the study's slabs only. The tests check that the files
give the same blocks as `arch_runs.py` and `arch_smoothing.py` (the earlier
endings through its builder), and the final file against the spec's column
table and front elevation. `out/arch_text_<name>.png` draws each file alone and
`out/arch_text_runs_17.png` stacks them, Derek's final arch first, then the
reference, gentle and steep. To try a new
arch, copy a file in `arches/`, change the run lines and run
`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_text.py`
(add the new image to `style.toml`). Tests:
`python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_text.py`.

This is kept apart from Mason (the 3D build words) for now. It could later
fold into Mason as an `arch:` word whose run lines are these lines.

## Supports

- **Piers**: 3 thick along the bridge, weathered stone bricks from the bed to the
  deck, a cobblestone footing 1 proud on every face up to y=63 (one row out of
  the water), topped with a sloped cobblestone-stair ledge.
- **Cutwaters**: upstream only, a 2-row nose (full pier width, then the tip with
  lower shoulders), deepslate-brick stair caps stepping down from y=66 to y=64;
  the footing follows the nose. The downstream face is flat.
- **Abutments**: solid weathered stone bricks into each bank, with a cobblestone
  foot along the bank slope and a dirt approach path on the bank.

## Constants (all in `arch_kit.py`)

| Constant | Value | Source |
|---|---|---|
| ARCH_STYLE, PARAPET | 'pointed', 'fence' | user (Derek chose) |
| STEPPED, DRY | False, False (both rendered) | ESTIMATE |
| ARCH_STYLES (deck_h, crown, short, long, rise, ratio) | see the table above | ESTIMATE |
| WATER_SURFACE, WATER_DEPTH, BED | 63, 3, 59 | ESTIMATE, ESTIMATE, COUNT |
| DECK_W, WALK_W | 5, 3 | ESTIMATE, COUNT |
| END_POST_H | 3 | ESTIMATE |
| FENCE_POST_EVERY, POSTS_EVERY | 4, 3 | ESTIMATE |
| POST_GRID (grid mode: lantern posts on world x divisible by) | 10 | USER via the wall (PR 129): lantern posts on the 0s |
| BLOCK_POST_GRID (grid mode: block posts on the other multiples of) | 5 | USER via the wall (PR 129): block posts on the 5s |
| LIGHT_GRID (grid mode: lanterns on posts divisible by) | 10 (the lantern posts) | user (Derek) |
| BLOCK_POST_BODY, BLOCK_POST_CAP (block post: stone bricks from the walk, then an optional bottom slab) | 1, none | USER (Derek): posts on the 5s one block, level with the rail |
| LANTERN_POST_BODY, LANTERN_POST_TOP, LANTERN_POST_TOP_N (lantern post: stone bricks from the walk, then walls, then the lantern) | 1, stone-brick wall, 2 | USER via the wall (PR 129) |
| LANTERN_CORBEL (stair corbel under the cornice below each lantern post) | False | ESTIMATE (tried, left off) |
| GRID_END_POST (grid mode: the bank-end posts' stack) | lantern (the lantern post) | USER (Derek): no diorite-capped posts at the bank ends |
| GRID_WEST_X (grid mode: example world x of the west bank-end post) | 100 | ESTIMATE |
| GRID_END_EXTEND (deck extended onto each bank) | 0 (only 0 is built) | pending Derek |
| PIER_T, BATTER | 3, 1 | ESTIMATE |
| FOOTING_TOP, CUTWATER_TOP | 63, 65 | COUNT |
| SHORT_ABUT_STEPS, LONG_ABUT_STEPS | 2, 1 | ESTIMATE |
| STEP_PITCH (columns per 1-block slab rise) | 2 | COUNT (user: every slope is slabs) |
| ROAD_W, FLOOR_TOP (over land) | 3, 62 | ESTIMATE, COUNT |
| REACH, LAND (terrain shown) | 6, 3 | ESTIMATE |
| WEATHER (block mix) | stone / cracked / mossy bricks 70 / 18 / 12 | ESTIMATE |

Open questions: the real crossing
widths and bank heights (each style here sets its own deck height); deck width
(3-wide walk, or wider for carts); whether the pointed and round arches should
spring from the waterline on every pier (a hump or a stepped deck instead of a
shared crown); lanterns over the piers too.

## Renders

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge.py` writes
`out/arch_bridge_*.png`: lineup (the four arch styles), elevations (the four long
spans on one sheet), parapets (fence, posts, solid), and long_segmental_iso
(a segmental, posts-parapet variant). Every other render shows the
pointed arches and fence parapet (the previous choice): chosen_site (short span, long span and
stepped long span together), long_pointed_iso, long_pointed_upstream,
long_pointed_stepped_iso, short_pointed_iso, short_stepped_iso, short_land.

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_grid.py`
writes `out/arch_bridge_grid_*.png`, the pointed-arch design on the world grid with the
castle wall's parapet and lantern posts at both bank ends, the west one on
x = 100: short_iso and
long_iso (flat decks), short_front (front elevation with in-game X and Y rulers,
gold dashed lines on the 0s where the lantern posts stand and blue ones on the
5s, the block posts), long_stepped_iso (rail and posts stepping with the deck)
and vs_wall (front elevation of the short span with a run of the wall's
proposed parapet above it on the same x: a stand-in built in the scene from the
wall's block stacks, the buttressed curtain with the corbelled parapet, walk at
g + 6, each buttress joined to its lantern post by a full stone brick where the
corbel stair was). Tests:
`python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_grid.py`.
