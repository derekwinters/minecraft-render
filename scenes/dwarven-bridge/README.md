# Dwarven bridge (concept)

A heavy deepslate arch bridge in the style of the dwarven castle: the castle's
palette B (deepslate bricks with 12% cracked, cobbled deepslate base, polished
tuff frame, tuff brick arches with chiseled tuff accents, deepslate tile
walkways, gold caps) and the copper accent study. The palette is copied into
`bridge.py`; nothing is imported from the castle's branch.

**Concept only.** Every dimension is an ESTIMATE proposal, not yet reviewed.

```
python -m blockrender scenes/dwarven-bridge/bridge_renders.py
```

## One builder for every span

`bridge.build_bridge(span, deck_w=DECK_W, ground='water' | 'land')` returns
`(World, info)`. A clear span up to `MAX_CLEAR` is one arch between the two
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

## Constants (`bridge.py`)

| Constant | Value | Source |
|---|---|---|
| SHORT_SPAN, LONG_SPAN | 11, 43 | ESTIMATE (43 = 3 arches of 11 + 2 piers of 5) |
| DECK_W | 5 | ESTIMATE |
| MAX_CLEAR, PIER_W | 13, 5 | ESTIMATE |
| DECK_TOP, SPRING_Y, CROWN_Y | 7, 1, 4 | ESTIMATE |
| BASE_TOP, CUT_TOP, PARAPET_H | 1, 1, 2 | ESTIMATE |
| WATER_DEPTH | 3 | ESTIMATE |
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

## Substitutions and open questions

- The copper accent study used oxidized copper; the library has no oxidized
  cut copper block, so the trim is `weathered_cut_copper`.
- Gold: the castle uses one gold cap per corner pillar. On these small towers
  that read as a cluster, so each tower has a single gold cap and the other
  merlons get polished deepslate slabs. Open for the user.
- Open: road width, clearance under the arches, pier spacing, whether the
  gate towers should carry an arch over the road, and the copper stage.
