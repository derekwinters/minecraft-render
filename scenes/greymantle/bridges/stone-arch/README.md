# Stone arch bridge

A stone bridge in the castle's ward palette with the castle wall's body: 20-block
bays, a stepped buttress under every other lantern post, and the drawn arch in
every opening, 5 wide throughout with the rail and posts on the deck edges. It is
`arch_kit.build(openings, grid=True, west_x=90, body='wall', bay=20,
parapet_out='flush', arch20='drawn')` on the world grid, rendered by
`arch_bridge.py`.

Concept renders only: no 3D exports yet. Where the source of a value is not
`USER` (stated for the build) it is an ESTIMATE (a design proposal) or COUNT (it
follows from other values), recorded with its tag in `arch_kit.py`. Every block
is in `blockrender/palette.py`.

`arch_kit.build` also keeps the switches it was built with (other arch shapes,
parapets, 10-block bays, other deck widths), because the path module
(`../../path/`) and the kit's tests build through it; this module renders only
the configuration above.

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up
(design y is in-game y, water surface at sea level 63); z runs into the build
across the deck: z = 0 is the downstream face, the deck is z 0..4 and the
cutwaters point upstream (+z). In grid mode x is in-game x: the west bank-end
post stands on x = 90.

## Palette

Defined in `arch_kit.PALETTE`, so the module does not depend on the castle
folder:

- **Masonry**: stone bricks, weathered by position with cracked (18%) and mossy
  (12%) stone bricks.
- **Arch**: polished diorite on both faces (ring, slabs and stairs), stone-brick
  slabs and stairs between them, chiseled stone-brick keystones,
  deepslate-brick jamb stairs.
- **Deck**: stone-brick paving between polished andesite kerbs; a stone-brick
  wall rail on the deck faces.
- **Feet**: cobblestone footings with a cobblestone-stair ledge, a cobblestone
  plinth along the banks, deepslate-brick stair caps on the buttresses and
  cutwaters.
- **Lights**: a lantern on every lantern post (every world x ending in 0), the
  bank-end posts included.

## Layout

- **Bays** (USER: arches 20 long, a buttress on each 20, posts on each 10):
  3-thick piers centred on the world x that are multiples of 20 (119..121 around
  120, 139..141 around 140), one 17-clear arch between each pair, centred on the
  odd 10-line (102..118 around 110, 122..138 around 130, 142..158 around 150).
- **Posts**: a lantern post on every world x ending in 0 (a stone brick at rail
  level, two stone-brick walls, a lantern) and a block post on every one ending
  in 5 (one stone brick in the rail, level with its top). The lantern posts on
  the 20s stand over their buttresses, the ones on 110, 130 and 150 over the
  arch crowns on the chiseled keystones, and the block posts over the haunches.
  The bank-end posts are lantern posts too.
- **Abutments and ends**: each opening starts 2 past the first 20-line in from
  its bank, whose lantern post stands on the abutment's buttresses (both faces);
  the bank end is 10 beyond it, on an odd 10-line. Long span: three arches on
  piers 120 and 140, abutment buttresses on 100 and 160, ends 90..170 (81 long).
  (`K.short(body='wall', bay=20)`, one arch on 110 with ends 90..130, also
  builds.)
- `build` refuses openings that put a buttress off the 20s or an arch
  off-centre.

## The drawn arch

Each 17-clear opening is built column by column from `DRAWN_RUNS`,
`DRAWN_ENDS`, `DRAWN_CROWN` and `DRAWN_KEYSTONE` in `arch_kit.py`
(`drawn_soffits`, `drawn_faces`). Columns are numbered 1-17 across the opening;
the soffit underside over the springing line S:

| Column | Piece | Underside over S |
|---|---|---|
| 1 | deepslate-brick jamb stair | 0 / 0.5 |
| 2 | upside-down stair | 3 / 3.5 |
| 3 | upside-down stair | 4 / 4.5 |
| 4-5 | top slab | 4.5 |
| 6-7 | block | 5 |
| 8-10 | top slab | 5.5 |
| 9 (above) | chiseled keystone in the ring row | 6 |
| 11-17 | mirrored | |

The runs (8-10 slab, 6-7 block, 4-5 slab, each half a block lower) and the
stairs at 2-3 are USER; the jamb stair's level is an ESTIMATE. Polished diorite
faces, stone brick between, the diorite ring down each riser and up each jamb.

**Fit**: the keystone row sits right under the deck face row (y=69, walk - 2,
deck face y=70), which puts S on y=63, the waterline: jamb stairs 63/63.5,
crown slabs 68.5, keystone 69, walk y=71. The jamb stairs sit in the pier
footing's ledge row (y=63) at each opening's end columns, between the faces;
the cobblestone ledge stays around the pier outside the faces and below the
water.

## Deck and parapet: 5 wide throughout

The whole bridge is 5 wide, with the fences on the edge (USER). The rail and posts
stand on the deck faces z = 0 and z = 4, the walk is 3 (andesite kerbs on
z = 1 and 3, stone-brick paving on z = 2), and nothing stands outside z 0..4
from the arch crown row (y=69) up: no corbel course and no cornice. Across the
deck, flat:

| Row | z = 0 and 4 | z = 1, 3 | z = 2 |
|---|---|---|---|
| y >= 71 | rail and posts | walk | walk |
| y=70 (walk - 1) | face row | andesite kerbs | stone-brick paving |
| y=69 (crown row) | arch ring, keystones flush | spandrel | spandrel |

## Supports

- **Buttresses** (the castle wall's, 2 steps): under every lantern post on the
  20s, on the pier's downstream face and on both faces of the abutments (100 and
  160). The first step rises in full bricks to y=68 and meets the deck face
  directly under its lantern post; the second is 2 out with a deepslate-brick
  stair cap, over cobblestone base rows.
- **Piers**: 3 thick, weathered stone bricks from the bed to the deck, a
  cobblestone footing 1 proud on every face up to y=63, topped with a sloped
  cobblestone-stair ledge.
- **Cutwaters**: upstream only, a 2-row nose (full pier width, then the tip
  with lower shoulders) with deepslate-brick stair caps; the middle rises to
  y=68. The downstream face carries the buttress.
- **Abutments**: solid weathered stone bricks into each bank, a battered
  cobblestone plinth (cobblestone and a cobble stair 1 out) along the bank from
  the waterline up the slope, and a dirt approach path on the bank.

## Constants (all in `arch_kit.py`)

| Constant | Value | Source |
|---|---|---|
| WATER_SURFACE, WATER_DEPTH, BED | 63, 3, 59 | ESTIMATE, ESTIMATE, COUNT |
| DECK_W, WALK_W | 5, 3 | ESTIMATE, COUNT |
| POST_GRID (lantern posts on world x divisible by) | 10 | USER via the castle wall: lantern posts on the 0s |
| BLOCK_POST_GRID (block posts on the other multiples of) | 5 | USER via the castle wall: block posts on the 5s |
| BLOCK_POST_BODY, BLOCK_POST_CAP | 1, none | USER: posts on the 5s one block, level with the rail |
| LANTERN_POST_BODY, LANTERN_POST_TOP, LANTERN_POST_TOP_N | 1, stone-brick wall, 2 | USER via the castle wall |
| GRID_END_POST (the bank-end posts' stack) | lantern (the lantern post) | USER: no diorite-capped posts at the bank ends |
| PARAPET_OUT_FLUSH (`parapet_out='flush'`) | 'flush' | USER: the whole bridge 5 wide, fences on the edge |
| FLUSH_TOP_DY, FLUSH_BUTTRESS_CAP | 2, None (full brick top) | COUNT, ESTIMATE |
| BUTTRESS_STEPS, BUTTRESS_STEP2_UP | 2, 3 | USER via the castle wall, ESTIMATE |
| BUTTRESS_CAP | deepslate-brick stairs | ESTIMATE (keeps the bridge's colours) |
| PIER_T, FOOTING_TOP, CUTWATER_TOP | 3, 63, 65 | ESTIMATE, COUNT, COUNT |
| WALL_BODY_BAY_20 (`bay=20`) | 20 | USER: arches 20 long, a buttress on each 20, posts on each 10 |
| WALL_BODY_OPENING_20 | 17 | COUNT (WALL_BODY_BAY_20 - PIER_T) |
| WALL_BODY_SHORT_20, WALL_BODY_LONG_20 | (17,), (17, 17, 17) | ESTIMATE |
| WALL_BODY_ABUT_20 (bank-end post to first opening) | 12 | COUNT |
| WALL_BODY_WEST_X_20 (west bank end) | 90 | ESTIMATE (an odd 10-line; the long span ends on 170) |
| ARCH_20_DRAWN (`arch20='drawn'`) | 'drawn' | USER: the drawn arch in every opening |
| DRAWN_RUNS | 8-10 slab, 6-7 block, 4-5 slab | USER |
| DRAWN_ENDS (columns 3, 2, 1 over S) | 4/4.5, 3/3.5, 0/0.5 | USER (stairs at 2-3); jamb level ESTIMATE |
| DRAWN_CROWN, DRAWN_KEYSTONE | S + 5.5, S + 6 | COUNT |
| WEATHER (block mix) | stone / cracked / mossy bricks 70 / 18 / 12 | ESTIMATE |

Open questions: the real crossing width and bank heights; deck width (a 3-wide
walk, or wider for carts).

## Renders

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge.py`
writes:

- `out/arch_bridge_long_iso.png`: the long span from downstream left.
- `out/arch_bridge_front.png`: the long span's front elevation with in-game X
  and Y rulers, gold dashed lines on the 0s (lantern posts) and blue on the 5s
  (block posts).
- `out/arch_bridge_closeup.png`: the west arch (102..118) close up, columns 1-17
  numbered across the opening.

Tests: `python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_grid.py`
(the kit's layouts, posts and pinned builds, and the drawn arch column for column).
