# Stone clapper bridge

A rustic stone bridge concept, deliberately unlike the ward stone bridge's
crenellated arches: a low, flat deck of big stone lintels laid across chunky,
battered rubble piers. No arches and no suspension. It works over water or over
land, as a short span on the shore abutments alone or as a long span on piers in
the water, and every span has a flat deck or, as an option, a stepped deck.

Concept renders only: no 3D exports yet. The user gave no measurements: every
dimension is an ESTIMATE (a design proposal), recorded with its tag in
`clapper_kit.py`. Only blocks already in `blockrender/palette.py` are used.

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up
(design y is in-game y, water surface at sea level 63); z runs into the build
across the deck: z = 0 is the downstream face, the deck is z 0..4 and the
cutwaters point upstream (+z). x = 0 is the first open cell beside the left
abutment; the abutments run back into the banks from x = -1 and x = span.

## Design

- **Deck (lintels)**: one smooth-stone lintel per bay, the full 5-wide deck,
  bearing one block onto the support at each end; stone bricks (with some mossy
  and cracked ones) over the rest of each support. Deck blocks at y=67, walking
  level y=68, 4 open rows (y 63..66) above the water under a flat deck, flush with
  the bank tops, so no ramps.
- **Kerbs and posts**: a low kerb of stone-brick slabs along both edges (walk 3
  wide between them), a plain stone post (stone brick, slab cap) over the middle
  of each pier, and a lantern post (stone brick, stone-brick wall, lantern) at
  each of the four bridge ends. No other lights, and the glow is kept low.
- **Piers**: 3 thick along the bridge, rubble (cobblestone, mossy stone bricks,
  andesite, stone, cracked stone bricks; the mossy share doubles in the wet
  footing courses), a stone-brick bearing course under the deck. Each pier stands
  1 proud of both deck faces as a buttress, topped 2 below the deck with a sloped
  cobblestone-stair cap. **Batter**: the footing courses (up to y=63, one row out of the
  water) stand 1 proud of the pier on every face, with chamfered corners and a
  sloped cobblestone-stair ledge.
- **Cutwaters**: upstream only, a pointed 2-row nose (3 wide, then the tip) beyond
  the buttress, top y=64, capped with stairs sloping down to the tip; the footing
  follows the nose, its tip 3 out from the upstream deck face. The downstream end
  is square and battered.
- **Abutments**: the same rubble and batter, 5 long back into each bank, where the
  1:1 bank slope reaches the walking level; a dirt path continues on the bank.
- **Short span**: one bay, 6 clear between the abutments; 16 long.
- **Long span**: five bays of 5 clear on four piers, 37 clear; 47 long.
- **Stepped deck** (`stepped=True` in `build` / `build_bridge`, default
  `STEPPED = False`): from each bank the deck climbs one block at a time to a
  raised crown, a stone-brick stair across the whole width at each step (the
  stair also serves as the kerb there). The steps sit over the supports, so every
  lintel still lies flat: on the long span one step on each abutment and one on
  the bank-side cell of each pier up to the middle, crown bay +3 (walking y=71, 7
  open rows); on the short span two steps on each abutment, crown +2 (walking
  y=70). The piers and abutments rise with the deck; footings and cutwaters stay
  as they are. Modelled on the pale oak bridge's stepped deck, reimplemented here.
- **Over land** (`dry=True`): the channel becomes a dry grassy hollow at the old
  water level with a 3-wide lane under the bridge; the bridge is unchanged.

## Constants (all in `clapper_kit.py`)

| Constant | Value | Source |
|---|---|---|
| WATER_SURFACE, WATER_DEPTH, BED | 63, 3, 59 | ESTIMATE, ESTIMATE, COUNT |
| DECK_HEIGHT, DECK_Y, WALK_Y | 4, 67, 68 | ESTIMATE, COUNT, COUNT |
| APPROACH, ABUT_LEN (bank slope 1:1) | 5, 5 | COUNT |
| DECK_W, WALK_W | 5, 3 | ESTIMATE, COUNT |
| PIER_T, BUTTRESS, BATTER | 3, 1, 1 | ESTIMATE |
| FOOTING_TOP, CUTWATER_TOP | 63, 64 | COUNT |
| SHORT_OPENING | 6 | ESTIMATE |
| LONG_OPENING, LONG_BAYS, LONG_SPAN | 5, 5, 37 | ESTIMATE, ESTIMATE, COUNT |
| STEPPED | False (both rendered) | ESTIMATE |
| SHORT_ABUT_STEPS, LONG_ABUT_STEPS | 2, 1 | ESTIMATE |
| ROAD_W, FLOOR_TOP (over land) | 3, 62 | ESTIMATE, COUNT |
| REACH, LAND (terrain shown) | 6, 3 | ESTIMATE |
| RUBBLE, BEARING_MIX (block mixes) | see file | ESTIMATE |

Open questions: the real crossing widths and bank heights; deck width (3-wide
walk, or wider for carts); whether boats must pass under the flat deck (3 rows
above the footing ledge) or the stepped crown is wanted for that; lanterns on the
pier posts too; and whether a `mossy_cobblestone` block should be added to the
palette for a rougher rubble mix (not added: mossy stone bricks stand in for it).

## Renders

`python -m blockrender scenes/stone-clapper-bridge/clapper_bridge.py` writes
`out/clapper_bridge_*.png`: site (all four bridges), short_iso, short_front,
short_stepped_iso, short_land, long_iso, long_upstream, long_front, long_plan,
long_stepped_iso, long_stepped_front.
