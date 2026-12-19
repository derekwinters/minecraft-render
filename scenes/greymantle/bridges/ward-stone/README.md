# Ward stone bridge

A standalone stone bridge concept in the modular castle's ward stone style (the
`greymantle` style: weathered stone bricks with cracked and mossy ones mixed in,
polished diorite accent, deepslate brick second accent, chiseled keystones,
cobblestone foot). Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles`, `Canvas` and `parts`; nothing in the castle folder changes.

Concept renders only: no 3D exports yet. Every dimension is an ESTIMATE.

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

## The 5/10 post grid (option): the approved bridge and the path on one grid

Derek (Dec 2026): "I want to make a bridge and path that have the same style. I
also want the posts on the bridge to align on the divisible by 5 coordinates and
the lights to be on posts divisible by 10 coordinates." And, on a first try
that replaced the parapet: "The old bridge design was approved". So the grid is
added to the approved bridge and changes nothing else:
`build(..., origin=(X0, 0, Z0), grid=True)` (`GRID` in `bridge.py`, off by
default; renders by `bridge_grid.py`). The path's edging G
(`scenes/greymantle/path`, `edging='matched'`) repeats the grid at ground level.
The rule and the post are in `scenes/greymantle/post_grid.py`.

- **What is added**: a post in the parapet line on both faces at every in-game
  x ending in 0 or 5. The post is the approved bank-end gatepost without its
  lantern: cobblestone, stone brick, polished diorite (3 high, half a block
  over the merlons' coping). It takes the place of that column's merlon or
  crenel; the merlons either side stay where they were.
- **The lights**: a lantern on the post where x ends in 0, on one face per
  line by the tens digit, the path's rule: even tens (100, 120, 140) on the
  north (-z) face, odd tens (110, 130) on the south (+z) face, so the lights
  zig-zag across the bridge and on along the path. `GRID_LIGHTS = 'both'`
  lights both faces of every 10-line instead.
- **Unchanged**: the crenellated parapet and its diorite slab coping, the
  cornice, deck, kerbs, arches, piers, cutwaters, the bridge's length, the
  bank-end gateposts (lit both sides, as approved) and the pier refuges with
  their lantern posts. With the option off the bridge is block-for-block the
  approved build (tested).
- **At the ends**: a bank-end gatepost that stands on a 5-line is that line's
  post (with its lantern, as approved).
- **Over a pier**: the refuge bay is unchanged; its outer row is the parapet
  line there, so a 5-line through a bay corner puts the post on that corner,
  and a line through the refuge's lantern post leaves that post as it is (it
  counts as the line's post). The refuge lantern posts are not moved, so one
  of them is off the 10-lines (below).
- **The kerbs**: the deck's polished andesite kerbs are the path's G border
  rows, so at the bridge head the kerb line runs straight on into the path.

### Placing it in game

The bridge must know its in-game x: `build(..., origin=(X0, 0, Z0))`, where X0
is the in-game x of the first clear column (bridge x 0) and Z0 the in-game z of
the north face. x runs along the bridge, west to east; the bridge's y is
in-game y. The wing ends are X0 - 6 and X0 + span + 5.

- **Short span (21 long)**: put X0 on an x ending in 6 (`grid_origin()`).
  Both ends then land on 10-lines (X0 = 106: ends 100 and 120, posts on 100,
  105, 110, 115, 120, lanterns on 100 and 120 both sides and 110 south).
- **Long span (47 long)**: 47 is not 1 more than a multiple of 5, so both ends
  cannot sit on the grid without changing its length. The best placement puts
  one end on a 10-line: X0 ending in 6 puts the west end on a 10-line (X0 =
  106: x 100 to 146); `grid_origin(..., end='east')` (X0 ending in 0) puts
  the east end on one instead. The other end's gatepost is one block past a
  5-line, so the 145 post stands beside the 146 gatepost, and that gatepost's
  lantern is off the 10s. The refuges then sit over x 115 to 117 and 129 to
  131: the 130 refuge post is on a 10-line, the 116 one is not.
- Walk the deck and put a post at every x ending in 0 or 5 on both sides,
  with a lantern where x ends in 0 (north side when the tens digit is even,
  south when odd).

A bridge that runs north-south uses z in place of x (the same rule, as the
path's posts); the kit renders east-west.

### Grid renders

`python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_grid.py`
writes `out/ward_bridge_grid_short_iso.png`, `_short_front.png`,
`_long_iso.png`, `_long_front.png` (in-game x ruler, 5- and 10-lines dashed),
`out/ward_bridge_head_iso.png` and `out/ward_bridge_head_plan.png`: the path
with edging G meeting the short span in one world frame, posts, marks and
lanterns on the same lines. Checks:
`python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_grid.py`.

| Value | Size | Source |
|---|---|---|
| Post lines | every in-game x ending in 0 or 5 | USER |
| Light lines | every in-game x ending in 0 | USER |
| Light side | tens digit even: north (-z); odd: south (+z) (`GRID_LIGHTS`) | ESTIMATE (the path's rule) |
| Post | the bank-end gatepost: cobblestone, stone brick, polished diorite; lantern on the 10s | ESTIMATE (the approved gatepost) |
| Render placement | X0 = 106 for both spans (short: 100 to 120; long: 100 to 146); Z0 = 18 | ESTIMATE (view) |

### The deepslate posts parapet (rejected, kept as an option)

`build(..., parapet='deepslate_posts')` is the first try at the grid, which
replaced the approved parapet: a low stone-brick wall with diorite slab coping,
deepslate-brick posts on the 5-lines, no gateposts, and the deck run on to the
next 5-line at each end. It is not the design and is not rendered; it stays in
the kit, tested, in case it is wanted somewhere else.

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
| PARAPET | 'crenel' (approved; 'deepslate_posts' the rejected option) | ESTIMATE |
| GRID, GRID_LIGHTS | False (True: the 5/10 post grid), 'alternate' ('both') | USER, ESTIMATE |
| STEP_RISE_SHORT, STEP_RISE_LONG | 2, 3 | ESTIMATE |
| STEP_LANDING, STEP_SPANDREL | 2, 1 | ESTIMATE |

Open questions: the grid on or off by default (an option until Derek picks);
grid lights alternating (the path's rule) or on both faces of every 10-line;
on the long span, whether the off-grid end gatepost (and the off-grid refuge
lantern) should stay as approved; the real crossing widths and bank heights, deck width (3-wide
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
