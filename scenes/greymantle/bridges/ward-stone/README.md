# Ward stone bridge

A standalone stone bridge concept in the modular castle's ward stone style (the
`greymantle` style: weathered stone bricks with cracked and mossy ones mixed in,
polished diorite accent, deepslate brick second accent, chiseled keystones,
cobblestone foot). Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles`, `Canvas` and `parts`; nothing in the castle folder changes.

Concept renders only: no 3D exports yet. Every dimension is an ESTIMATE except
the world grid rule (USER, see *World grid placement*).

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up;
z runs into the build across the deck, z = 0 the downstream face (negative z is
downstream). The clear channel is x = 0 .. SPAN-1; the abutments and wingwalls
run back into the banks from x = -1 and x = SPAN.

## Design

- **Deck**: 5 wide overall (z 0..4), walk 3 wide between the parapets
  (stone-brick paving with polished andesite kerbs). Walking level y=69, 6 above
  the water surface (y=63), flush with the banks, so no ramps.
- **Parapet**: the curtain wall's crenellated parapet (`parts.parapet`): a
  stone-brick row with merlons on alternate columns and diorite slab coping.
  Under it a cornice of upside-down stone-brick stairs on the deck row.
- **Arches**: segmental, springing at the waterline, every arch with the same
  crown (4 open rows, soffit crown block y=67, so the deck is 2 thick there).
  Diorite voussoir ring on both faces, chiseled keystone, deepslate-brick
  springer stairs, upside-down stairs smoothing the steps of the soffit.
- **Abutments and wingwalls**: solid masonry from the bed to the deck, running 6
  blocks back into each bank (the banks slope 1:1 from the water to the deck
  level), with a cobblestone foot where the wing faces meet the slope.
- **Lanterns**: on bank-end gateposts (cobblestone, stone brick, diorite,
  lantern), one each side at each end; and on a post in each pier refuge.
- **Short span**: one arch, 9 clear, shore abutments only. 21 long with wings.
- **Long span**: three arches (9, 11, 9 clear) on two piers 3 thick, 35 clear
  between abutments, 47 long with wings. Each pier has a pointed cutwater both
  upstream and downstream (2 deep, sloped deepslate-brick cap at y=65); its
  first nose row rises to the deck as a pilaster and the parapet steps out over
  it into a refuge bay with a lantern post, on corbels.
- **Deck style**: flat (the default, `DECK_STYLE = 'flat'`) or stepped
  (`build(arches, deck='stepped')`). All slopes are slabs, not stairs (as on
  the castle entrance in-game). The stepped walk stays level with the bank for
  3 columns at each end (gatepost + two), then climbs in half-block steps along
  a parabolic hump to +2 over the short span's arch (y=71) or +3 over the long
  span's centre arch and both piers (y=72; +2 over each side arch's crown). A
  half-step is a row of bottom stone-brick slabs across the walk (polished
  andesite slabs on the kerbs) on top of the column's paving; the next column up
  is a full block. Neighbouring columns differ by at most half a block. Short
  span, bank to crown: level, slab, full, slab, slab, full (+2). Long span:
  level, slab, slab, full, full, slab, slab, slab, full, full, full, slab, slab,
  full (+3) at the first pier. The crenellated parapet and the cornice step one
  full block where the full-block level changes (beside a slab the parapet
  starts at the slab's base; the merlon rhythm carries across the steps), and
  the deck is kept level across each pier at a whole block so the refuges sit
  on a flat top. The arches rise with the deck, by its level at
  the crown less `STEP_SPANDREL` (1): short arch rise 5, long arches 5, 6, 5, so
  the spandrel over each crown is one course thicker than on the flat deck.
- **Over land**: the same bridge works unchanged over a dry gully or road
  (`build(..., dry=True)`): the gully floor sits where the water surface was,
  with a 3-wide road under the arch.

## Constants (all in `bridge.py`)

| Constant | Value | Source |
|---|---|---|
| WATER_SURFACE, WATER_DEPTH | 63, 3 | ESTIMATE |
| DECK_HEIGHT (deck above water) | 6 | ESTIMATE |
| DECK_TOP, BANK_TOP, APPROACH, SEABED | 69, 69, 6, 59 | COUNT |
| DECK_W, WALK_W | 5, 3 | ESTIMATE, COUNT |
| ARCH_RISE, SPRING | 4, 63 | ESTIMATE, COUNT |
| SHORT_SPAN | 9 | ESTIMATE |
| LONG_ARCHES, PIER_T, LONG_SPAN | (9, 11, 9), 3, 35 | ESTIMATE, ESTIMATE, COUNT |
| NOSE, CUTWATER_TOP, REFUGE | 2, 65, True | ESTIMATE |
| POST_H, END_POST_H | 2, 3 | ESTIMATE |
| ROAD_W, GULLY_FLOOR | 3, 62 | ESTIMATE, COUNT |
| REACH, BANK_EXTRA (terrain shown) | 9, 4 | ESTIMATE |
| DECK_STYLE | 'flat' ('stepped' the option) | ESTIMATE |
| STEP_RISE_SHORT, STEP_RISE_LONG | 2, 3 | ESTIMATE |
| STEP_LANDING, STEP_SPANDREL | 2, 1 | ESTIMATE |
| POST_GRID | 5 | USER |
| LIGHT_GRID | 10 | USER |
| GRID_WEST_X (example placement) | 100 | ESTIMATE |
| SURFACE_POST_H (grid surface posts) | 3 (= END_POST_H) | ESTIMATE |

## World grid placement

Rule (USER): posts on the bridge surface stand on every in-game coordinate
along the bridge divisible by 5 (`POST_GRID`), and only posts whose coordinate
ends in 0 (`LIGHT_GRID`, 10) carry a lantern, so paths started anywhere line
up. The coordinate is the one along the bridge: world X if the bridge runs
east-west, world Z if it runs north-south (then read "x" below as z); the rule
is the same.

- **Gateposts**: the bank-end gateposts stay where they are and must
  themselves be on the 5-grid (`check_grid`). The short span's are 20 apart,
  so the west (or north) one on any coordinate ending in 0, e.g. x = 100, puts
  the east one on 120: both on 0s, all four lit.
- **Surface posts**: at every multiple of 5 strictly between the gateposts, on
  both faces (the downstream and upstream parapet lines), a post built exactly
  like a gatepost: cobblestone at walk level, stone brick, a polished diorite
  cap, `SURFACE_POST_H` tall (3, the gatepost height), a lantern on top only
  on a coordinate ending in 0. On the short span at x = 100 they stand on
  105, 110 and 115, with a lantern on 110.
- **In the crenellation**: the post simply takes its column of the parapet
  line (that column is cleared first). The merlons either side do not move,
  so a post lands on a merlon column or a crenel column depending on the
  placement; on the short span at x = 100, 105 and 115 are crenels and 110 a
  merlon. Every other block (parapet, cornice, deck, arches, gateposts,
  materials) is the approved design. On the stepped deck a post stands on its
  column's walking level.
- **Long span**: pending. Its gateposts and refuge lantern posts are 16, 14,
  16 apart (`LONG_ARCHES`), so `build(..., grid=True)` raises a ValueError
  naming the off-grid posts (e.g. the east gatepost on 146 and a refuge post
  on 116 when the west gatepost is on 100). The surface-post code already
  covers it: a 5-line over a pier refuge puts its post on the refuge's outer
  line (one out from the face) in place of what is there.

In code: `build(arches, origin=grid_origin(arches, 100), grid=True)`.
`grid_origin(arches, west_x=GRID_WEST_X)` is the Canvas origin that puts the
west gatepost on world x = west_x; `post_columns(arches)` and
`post_world_xs(arches, origin)` give the gateposts and refuge posts,
`check_grid(arches, origin)` checks them, and `surface_post_columns(arches,
origin)` gives the local x of the surface posts. `info['posts']` (gateposts
and refuge posts) and `info['surface_posts']` list `(x, z, rows, world x,
lit)`. With `grid` off (the default) there are no surface posts and the build
is the approved one, block for block (`test_bridge_grid.py` pins it).

Open questions: the real crossing widths and bank heights, deck width (3-wide
walk or wider for carts both ways), crenellated or plain parapet, and whether the
long span wants a hump or a higher centre arch for boats (the stepped deck is
one answer), and flat or stepped deck.

## Renders

`python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_concept.py` writes
`out/ward_bridge_*.png`: site (both spans), short_iso, short_front, short_land,
long_iso, long_front, long_plan.

`python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_stepped.py` writes the stepped
deck variant: short_stepped_iso, short_stepped_front, short_stepped_walk,
long_stepped_iso, long_stepped_front, long_stepped_walk (`_walk` is a cutaway
with the front parapet removed, so the slab steps on the walk show).

`python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_grid.py` writes the
short span on the world grid (gateposts on x=100 and x=120, surface posts on
105, 110 and 115 on both faces, lanterns on 100, 110 and 120): grid_short_iso
and grid_short_front (in-game X and Y rulers, dashed lines on the x ending in 5
and 0, stopped short of the posts). Its `PLACEMENTS` table takes a long-span entry once that fits the grid.

Tests: `python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_grid.py`.
