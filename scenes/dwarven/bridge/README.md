# Dwarven bridge (concept)

A heavy deepslate arch bridge in the style of the dwarven castle: the castle's
palette B (deepslate bricks with 12% cracked, cobbled deepslate base, polished
tuff frame, tuff brick arches with chiseled tuff accents, deepslate tile
walkways, gold caps) and the copper accent study. The palette is copied into
`bridge.py`; nothing is imported from the castle's branch.

**Concept only.** Every dimension is an ESTIMATE proposal, not yet reviewed.

```
python -m blockrender scenes/dwarven/bridge/bridge_renders.py
python -m blockrender scenes/dwarven/bridge/compare.py    # parapet comparison sheet
```

## One builder for every span

`bridge.build_bridge(span, deck_w=DECK_W, ground='water' | 'land',
deck_profile='flat' | 'stepped', parapet='merlon' | 'railing')` returns `(World, info)`. A clear span up to `MAX_CLEAR` is one arch between the two
abutments (shore only); a longer span gets piers `PIER_W` wide so no arch is
wider than `MAX_CLEAR`, with the arches as equal as the span allows. Over
water the piers have pointed cutwaters on both faces; over land they stand on
square buttress footings of the same height. Nothing else changes.

Coordinates: x along the bridge (clear span x = 0 .. span-1, left abutment
x < 0), y up, z across (z = 0 is the front parapet face; the river flows
from -z to +z). The water's top face (or the valley floor) is y = 0; the
walking surface is y = 7.

## The design, low to high

- **Abutments** (5 long, 2 wider than the parapets on each side): cobbled
  deepslate up to y = 1, then deepslate brick panels between polished tuff
  frame columns, a polished tuff ledge at deck level. The landing between the
  towers is wider than the road, with a polished deepslate border.
- **Gate towers** (3 x 3, one each side of the road at each end): cobbled
  base course, deepslate bricks with polished tuff corners, a polished tuff
  ledge, a weathered cut copper crown band, corner merlons with polished
  deepslate slab caps, one gold cap per tower on its outer corner over the
  span, a lantern in the middle.
- **Piers** (5 wide): cobbled base, tuff corner columns, brick face. Over
  water: pointed cutwaters (3 steps out) capped with polished deepslate
  stairs. Over land: a square buttress footing with the same cap.
- **Arches**: segmental, springing at y = 1, crown soffit at y = 5 (5 clear
  rows over the water), tuff brick ring in the outer plane, chiseled tuff
  keystone.
- **Spandrels**: deepslate brick panels set back 1 behind the ring and the
  deck ledge (the castle's frame system), with upside-down deepslate brick
  stair corbels under the polished tuff deck ledge.
- **Deck**: deepslate tiles with a polished deepslate border and a polished
  granite / deepslate checker centre line (the castle's roof checker).
- **Parapets**: a solid deepslate brick row and a merlon every other block.
  A lantern post over each pier: polished deepslate, weathered cut copper
  cap, lantern.

## Stepped deck (`deck_profile='stepped'`)

The multi-level walkway of the pale oak bridge, which the user liked, built
as a slab ramp in the dwarven materials (the default `'flat'` is unchanged).
The user chose slabs for every bridge slope (as on the ward 1 castle
entrance): each step rises half a block, full block, bottom slab, full block
one row higher, and so on, at most one half step per block along the
bridge. The deck climbs from bank level to `STEP_RISE_SHORT` (2) over the
crown of the single arch, or `STEP_RISE_LONG` (3) over the middle of the
piered bridge; both rises fit in the spans. `bridge.deck_levels(span,
profile)` gives the rise per x in half rows: the pale oak bridge's camber
rounded to half rows, never dipping toward the middle, with these rules:
the ramp stays inside the clear span, so the landings and gate towers stay
at bank level; no x is higher than its distance from the nearer bank in
half rows; each pier is level at its highest level, so no step lands on a
pier's lantern post, and the cells toward the bank are raised where a pier
would otherwise leave a step of more than half a row. If a span is too short
for the full rise, the ramp tops out lower.

Rise per x across the clear span, in half rows (2 = one block):

| Span | Rise per x (half rows) |
|---|---|
| Short (11) | `0 1 2 3 4 4 4 3 2 1 0` |
| Long (43) | `0 1 1 2 2 3 3 3 4 4 5` on the left arch, 6 over both piers and the middle arch (x = 11 .. 31), mirrored on the right arch |

- **Ramp**: on a half-row cell a bottom slab sits on the full deck block,
  the deck pattern kept: deepslate tile slabs, polished deepslate slabs on
  the border, and brick slabs on the checker line (the library has no
  polished granite slab; brick is the nearest colour, see below).
- **Below the deck**: the spandrel fill, the pier fill, the corbels and the
  polished tuff ledge rise with the full deck block, so nothing opens under
  it; beside a slab the parapet closes the face.
- **Parapets**: step in whole rows, once per whole row of the ramp (a slab
  cell takes the parapet of the next row up, so the solid row stands 1 to
  1.5 above the walking surface). On the low side of each parapet step the
  parapet is always two high so the solid rows meet. Merlons keep their
  every-other-block rhythm on the level runs. The pier lantern posts stand
  on the raised parapet.

## Wall railing (`parapet='railing'`)

The user asked to try fences on the bridge in the bridge's own materials.
Minecraft has no stone fences, so the stone equivalent is wall blocks. The
default `'merlon'` parapet is unchanged.

- **Rail**: `deepslate_brick_wall`, one row, standing straight on the
  polished tuff deck ledge (`RAIL_CURB = 0`), so the parapet reads as an open
  fence over the arches rather than a solid wall. The wall blocks connect to
  each other, to the lantern posts and to the gate towers (full blocks).
- **Posts**: `tuff_brick_wall`, `RAIL_POST_H` (2) rows high, over each
  arch's end columns (in line with the tuff frame columns of the abutments
  and piers) and over its crown (the keystone column). Over the 11-wide
  arches that is a post every 5 blocks, with the pier lantern posts
  (unchanged: polished deepslate, copper cap, lantern) between the arch-end
  posts. `bridge.rail_posts(span, profile)` lists them.
- **Stepped deck**: on a slab cell the parapet face is closed by a full
  deepslate brick block beside the slab (as on the merlon version) and the
  rail stands on it, so the rail always sits on a full block. Where the
  parapet steps up a row, the post on the low side is two high and the
  higher rail connects to its top: no gaps. A crown or arch-end post right
  next to such a step post is left out, so posts never pair up.
- **Landings**: the low parapet behind the gate towers becomes the same
  rail, with a post at the landing's land end. The gate towers are
  unchanged.
- **Alternative tried**: the railing on a one-row deepslate brick curb
  (`RAIL_CURB = 1`). It keeps the bridge as heavy as the merlon parapet and
  the rail reads as a different crenellation rather than a fence;
  `compare.py` shows all three side by side.
- **Library note**: `blockrender` draws a wall block's centre post on every
  block, so a straight run renders slightly toothed (post, arm, post). In
  game, a straight wall run with nothing above has no posts and its top is
  flat between the tuff posts.

## Constants (`bridge.py`)

| Constant | Value | Source |
|---|---|---|
| SHORT_SPAN, LONG_SPAN | 11, 43 | ESTIMATE (43 = 3 arches of 11 + 2 piers of 5) |
| DECK_W | 5 | ESTIMATE |
| MAX_CLEAR, PIER_W | 13, 5 | ESTIMATE |
| DECK_TOP, SPRING_Y, CROWN_Y | 7, 1, 4 | ESTIMATE |
| BASE_TOP, CUT_TOP, PARAPET_H | 1, 1, 2 | ESTIMATE |
| WATER_DEPTH | 3 | ESTIMATE |
| RAIL_CURB, RAIL_POST_H | 0, 2 | user asked for fences in the bridge's materials (wall blocks); sizes ESTIMATE |
| STEP_RISE_SHORT, STEP_RISE_LONG | 2, 3 | the pale oak bridge's stepped deck (user liked it); climbed in half-row slab steps (user's choice) |
| ABUT_LEN, ABUT_OUT, TOWER_W, TOWER_BODY | 5, 2, 3, 3 | ESTIMATE |
| ROAD_LEN, Z_PAD | 8, 8 | ESTIMATE (context terrain) |
| CRACKED | 0.12 | castle palette B |

## Renders

| File | View |
|---|---|
| `out/dwarven_bridge_short_side.png` | Short span over water, side elevation (banks cut at the abutment face) |
| `out/dwarven_bridge_short_iso.png` | Short span over water, front-left |
| `out/dwarven_bridge_long_side.png` | Long span over water, side elevation |
| `out/dwarven_bridge_long_iso.png` | Long span over water, front-left |
| `out/dwarven_bridge_long_land_iso.png` | Long span over a dry valley, front-left |
| `out/dwarven_bridge_short_stepped_side.png` | Short span, stepped deck (slab ramp), side elevation |
| `out/dwarven_bridge_short_stepped_iso.png` | Short span, stepped deck, over water, front-left |
| `out/dwarven_bridge_long_stepped_side.png` | Long span, stepped deck, side elevation |
| `out/dwarven_bridge_long_stepped_iso.png` | Long span, stepped deck, over water, front-left |
| `out/dwarven_bridge_short_railing_iso.png` | Short span, wall railing, over water, front-left |
| `out/dwarven_bridge_long_railing_iso.png` | Long span, wall railing, over water, front-left |
| `out/dwarven_bridge_long_railing_side.png` | Long span, wall railing, side elevation |
| `out/dwarven_bridge_long_stepped_railing_iso.png` | Long span, stepped deck with the wall railing, front-left |
| `out/dwarven_bridge_parapet_compare.png` | Long span: merlon parapet, wall railing, railing on a curb (`compare.py`) |

## Substitutions and open questions

- The copper accent study used oxidized copper; the library has no oxidized
  cut copper block, so the trim is `weathered_cut_copper`.
- Gold: the castle uses one gold cap per corner pillar. On these small towers
  that read as a cluster, so each tower has a single gold cap and the other
  merlons get polished deepslate slabs. Open for the user.
- Stepped deck checker line: the library has no `polished_granite_slab`,
  so the renders use `brick_slab` (the nearest colour) on the slab cells of
  the granite checker line. In game, use polished granite slabs.
- Railing: open whether the user prefers it on a curb (`RAIL_CURB = 1`),
  and posts in polished deepslate wall instead of tuff brick wall.
- Open: road width, clearance under the arches, pier spacing, whether the
  gate towers should carry an arch over the road, and the copper stage.
