# Ward keep

A quick concept of a tall keep tower in the modular castle's ward stone style
(the `greymantle` style, light colourway: stone bricks weathered with cracked
and mossy ones, cobblestone base course, polished diorite accent, deepslate
brick second accent, chiseled stone-brick heads, deepslate tile roof), the same
materials as the castle's curtain walls and ward buildings. Materials come from
`scenes/modular-castle/styles/greymantle.json` through castlekit's `Style`,
`Roles`, `Canvas` and `parts`, as the ward stone bridge does; nothing in the
castle folder changes.

Concept renders only: the outside massing and detailing. No interiors (each
tier is a hollow shell closed by its deck) and no 3D exports yet.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..31 and z = 0 is its front edge. y = 0 is the ground walking level
(ground blocks at y = -1), so a block's y is its height above the ground.

## Design

- **Plot**: a 2 x 2 plot, 32 x 32. The base is 24 x 24, centred, leaving a
  4-block free ring of grass round it inside the plot. The renders mark the plot
  edge with a dashed line and a gravel strip outside it (context only); a dirt
  path crosses the ring to the gate.
- **Height**: 100 blocks from the ground to the top of the beacon, spire
  included.
- **Setbacks**: every 25 blocks the shaft steps in 2 blocks per side: base
  24 x 24 (y 0..24), middle shaft 20 x 20 (y 25..49), upper shaft 16 x 16
  (y 50..74), spire drum 12 x 12 from y 75. Each setback is a crenellated walk
  (merlons with diorite slab coping, one walk row inside the parapet) on the deck
  of the tier below, with a corner pinnacle and a lantern at each corner.
- **Detailing**: 3-wide corner pilasters on every face with diorite quoins on
  the arris; the panels between them recessed 1 block. A string course at each
  setback: a diorite band under a deepslate-brick deck edge. A cobblestone base
  course (2 rows) at the foot, a deepslate-brick plinth row on each upper tier.
  Arrow slits (3 tall) in the base, single glazed windows with diorite sill and
  hood in the middle shaft, paired 4-tall windows with chiseled heads in the upper
  shaft.
- **Spire**: a 12 x 12 drum (y 75..85) with 2-wide belfry openings on each face
  and a diorite band, then a steep deepslate tile pyramid (rings 12, 10, 8 and 6
  wide, 3 rows each, y 86..97), ending on a 4 x 4 iron block layer (y 98) that
  carries the beacons (y 99, top face at 100). No battlement crown.
- **Gatehouse (ASSUMPTION)**: the user has not chosen between a plain door and a
  gatehouse. The concept shows a fortified gatehouse on the front face, kept
  inside the 24 x 24 footprint so the ring stays free: a 12-wide frontispiece
  flush with the corner pilasters (so it stands proud of the recessed panel),
  two 3-wide flanking towers with slits and merlons, a crenellated gate wall
  between them, a 4-wide diorite arch with keystones and springers, an iron-bar
  portcullis 1 block in and dark oak doors 3 in, torches either side. Set
  `GATEHOUSE = False` in the scene for the plain front.
- **Glow**: lanterns, torches and the beacon at the render's subtle glow
  (`glow=0.40`).

## Decisions

- **Beacon**: the shaft is even-width (24 wide, so 12 at the spire), so no single
  block sits on its centre line. The tip is a 2 x 2 of beacons on a 4 x 4 iron
  block layer: each beacon has the full 3 x 3 iron base it needs under it. A
  single beacon would sit half a block off centre.
- **Openings**: a dark block (`polished_blackstone`, role `shadow`) stands just
  inside each slit, window and belfry opening as a stand-in for the unlit
  interior, because the shells are hollow and empty. It is a render stand-in,
  not part of the design.
- **Library**: `beacon` and `iron_block` were added to the palette for the tip.

## Constants (all in `keep_concept.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 32 (2 x 2 plots) | USER |
| BASE | 24 | USER |
| RING | 4 | COUNT (USER: 4-block free ring) |
| TOTAL_HEIGHT | 100 (spire included) | USER |
| SETBACK_EVERY | 25 | USER ("about every 25") |
| SETBACK_STEP | 2 per side | ESTIMATE |
| TIERS, SPIRE_INSET | 3, 6 | COUNT |
| WALL_T, PILASTER_W, QUOIN_ROWS, BASE_COURSE | 3, 3, 3, 2 | ESTIMATE |
| SLIT_COLS, SLIT_YS, SLIT_H | (4, 8, 15, 19), (6, 12, 18), 3 | ESTIMATE |
| MID_WIN_COLS, MID_WIN_UP, MID_WIN_H | (6, 13), (5, 14), 3 | ESTIMATE |
| TOP_WIN_COLS, TOP_WIN_UP, TOP_WIN_H | ((5, 6), (9, 10)), (6, 15), 4 | ESTIMATE |
| GATEHOUSE | True | ASSUMPTION (door or gatehouse still open) |
| GATEHOUSE_W, GATE_TOWER_W, GATE_TOWER_H, GATE_WALL_H | 12, 3, 20, 14 | ESTIMATE |
| GATE_W, GATE_H, PORTCULLIS_IN, DOORS_IN | 4, 4, 1, 3 | ESTIMATE |
| SPIRE_DRUM, BELFRY_H | 11, 6 | ESTIMATE |
| SPIRE_TIP | 4 (iron layer) | COUNT |
| BEACON | 2 (2 x 2 beacons) | ESTIMATE (USER: a beacon at the tip) |
| SPIRE_W, PYR_Y, PYR_RINGS, PYR_STEEP | 12, 86, 4, 3 | COUNT |

Open questions: plain door or gatehouse; the setback step (2 per side here);
whether the 2 x 2 beacon tip is wanted or a single off-centre beacon; window
pattern and how many floors the tiers hold once interiors are designed.

## Renders

`python -m blockrender scenes/ward-keep/keep_concept.py` writes
`out/ward_keep_iso.png` (the keep on its plot from the front-left) and
`out/ward_keep_front.png` (front elevation with a height ruler).
