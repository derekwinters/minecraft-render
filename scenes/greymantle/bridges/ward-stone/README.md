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

## Matched parapet: the bridge and the path on one grid

Derek (Dec 2026): "I want to make a bridge and path that have the same style. I
also want the posts on the bridge to align on the divisible by 5 coordinates and
the lights to be on posts divisible by 10 coordinates." The option
`build(..., parapet='posts')` (`PARAPET` in `bridge.py`; renders by
`bridge_matched.py`) swaps the crenellated parapet for a post-and-wall one that
the path's edging G (`scenes/greymantle/path`, `edging='matched'`) repeats at
ground level. The grid and the post are in `scenes/greymantle/post_grid.py`.

- **The wall**: a stone-brick block with a polished diorite slab coping on top
  (1.5 high: a drop guard you cannot jump over). Arch, deck, cornice,
  abutments and piers are unchanged.
- **The post**: deepslate bricks, 2 high, on every in-game x ending in 0 or 5,
  on both faces. A plain post is capped with a polished diorite slab; a light
  post has a polished diorite block and a lantern on it instead.
- **The lights**: on the posts whose x ends in 0, one side per line by the tens
  digit, the path's rule: even tens (100, 120, 140) on the north (-z) face, odd
  tens (110, 130) on the south (+z) face. So the lights zig-zag across the
  bridge and keep zig-zagging along the path either side.
- **The ends**: the deck runs on to the next 5-line beyond each wing end (at
  most 4 more columns of level deck on the bank), so the parapet always starts
  and ends on a post. There are no separate gateposts. An end on a 10-line is
  lit on both faces (the bridge head, the way the path's junctions were lit
  both sides); an end on a 5-line only has plain caps.
- **The pier refuges** keep their bays over the piers. The piers are not moved
  to the grid: the refuge's outer row carries the wall, and a post (or a
  lantern) only where a 5-line (10-line) crosses it.
- **The kerbs**: the deck's polished andesite kerbs are the path's G border
  rows, so at the bridge head the kerb line runs straight on into the path.

### Placing it in game

The bridge must know its in-game x: `build(..., origin=(X0, 0, Z0))`, where X0
is the in-game x of the first clear column (bridge x 0) and Z0 the in-game z of
the north face. x runs along the bridge, west to east; the bridge's y is
in-game y.

1. Find the river's west edge: that is X0. The wing ends are X0 - 6 and
   X0 + span + 5 (short span: X0 + 14; long span: X0 + 40).
2. Move each end outward to the next x ending in 0 or 5: that is where the
   parapet starts and ends (the deck runs on to it).
3. Walk the deck and put a post at every x ending in 0 or 5 on both sides,
   with a lantern where x ends in 0 (north side when the tens digit is even,
   south when odd; both sides at an end).

With X0 ending in 6 the short span's ends land on x ..0 exactly (the renders:
X0 = 106, ends 100 and 120, both lit, no run-on). The long span with X0 = 106
runs from 100 to 146 and on to 150. A bridge that runs north-south uses z in
place of x (the same rule, as the path's posts); the kit renders east-west.

### Matched renders

`python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_matched.py`
writes `out/ward_bridge_matched_short_iso.png`, `_long_iso.png`,
`_long_front.png` (in-game x ruler, 5- and 10-lines dashed),
`out/ward_bridge_head_iso.png` and `out/ward_bridge_head_plan.png`: the path
with edging G meeting the short span in one world frame, posts, marks and
lanterns on the same lines. Checks:
`python -m unittest scenes/greymantle/bridges/ward-stone/test_bridge_matched.py`.

| Value | Size | Source |
|---|---|---|
| Post lines | every in-game x ending in 0 or 5 | USER |
| Light lines | every in-game x ending in 0 | USER |
| Light side | tens digit even: north (-z); odd: south (+z); both at an end | ESTIMATE (the path's rule) |
| Post | deepslate bricks x 2; polished diorite slab cap, or polished diorite + lantern | ESTIMATE |
| Wall | stone bricks + polished diorite slab coping (1.5 high) | ESTIMATE |
| Deck run-on | to the next 5-line beyond each wing end (0 to 4 columns) | ESTIMATE |
| Render placement | short span X0 = 106 (ends 100, 120); long span X0 = 106 (100 to 150); Z0 = 18 | ESTIMATE (view) |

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
| PARAPET | 'crenel' ('posts', the matched parapet, the option) | ESTIMATE |
| STEP_RISE_SHORT, STEP_RISE_LONG | 2, 3 | ESTIMATE |
| STEP_LANDING, STEP_SPANDREL | 2, 1 | ESTIMATE |

Open questions: crenellated or matched parapet as the default (the matched one
is an option until Derek picks); lights alternating or a pair on every 10-line;
the real crossing widths and bank heights, deck width (3-wide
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
