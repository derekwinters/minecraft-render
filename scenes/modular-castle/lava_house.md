# Lava house: the castle's lava supply

One 16 x 16 module. Builder and renders: `lava_house.py`
(`python -m blockrender scenes/modular-castle/lava_house.py`). All sizes are
proposals (ESTIMATE) built to the shared standard in `catalog.md`: 2-block
floors (USER), 6-row storeys and windows at floor + 1..2 (AGREED).

## Purpose

Infinite lava (Bedrock Edition). A lava SOURCE sits on top of a solid block.
Pointed dripstone hangs from the underside of that block. An empty cauldron
under the dripstone tip slowly fills with lava. The lava source is never
used up, so the house supplies lava for ever after an 18-bucket setup.

## Layout (x, z local to the cell, y relative to g)

- Plot 16 x 16. Building 12 x 12 at x 2..13, z 2..13 with 1-thick walls
  (interior x 3..12, z 3..12). The 2-wide ring around it is the yard.
- Walls y 0..11. Ground slab y -2..-1, upper slab y 4..5, roof deck
  y 10..11, hipped deepslate-tile roof from y 12 (top y 17). A stone heat
  vent stack at x 7..8, z 11 rises through the roof to y 18 (slab cap at
  y 19), over an iron-bar grate in the roof deck.
- Ground floor (walks at y 0), cauldron hall: two banks of 3 x 3 cauldrons,
  west x 3..5 and east x 10..12, both at z 6..8. Central aisle x 6..9 from
  the door to the back. A dripstone bench (wainscot, y 0..1) runs along the
  walls where nothing else stands, with stalagmites on its corners.
- Upper storey (walks at y 6), lava cistern and smelting floor: two 3 x 3
  lava pools over the cauldron banks, railed with stone-brick wall on their
  inner sides (west pool: x = 6 at z 5..9, and z = 5 and z = 9 at x 3..6;
  the east pool mirrors it at x = 9). Walkway x 7..8 between the pools.
  Furnaces (x 3..6) and blast furnaces (x 9..12) against the front wall at
  z 3. Floor finish is dripstone block.
- Stair: 1 wide along the back wall at z 12, treads x 4..9 climbing east,
  6 rises, arriving at x 10. Opening in the upper slab at x 6..8 with a
  stone-brick-wall railing on the upper floor (z 11, x 5..8 and x 5, z 12).
- Front door: front wall z 2, x 7..8, 3 high: iron double door (y 0..1),
  iron-bar transom (y 2), chiseled stone-brick lintel (y 3). Lanterns on
  stone-brick-wall posts either side (x 6 and 9, z 1).
- Windows, all iron bars (no glass): ground floor in both side walls at
  z 4 and z 10, y 1..2. Upper storey y 7..8: side walls z 6..8 (right over
  the pools, so the lava glow shows), front and back walls x 7..8.
  Chiseled lintels at y 9.
- Yard: cobblestone path x 7..8 from the plot edge to the door, gravel
  elsewhere, stalagmite clusters on dripstone patches in the four corners,
  lantern posts at (1, 7) and (14, 7).

## The lava column (one per cauldron, 18 in all)

| y (rel. g) | Block | Where |
|---|---|---|
| 6 | lava source | upper storey, open pool |
| 5 | dripstone block (the root) | upper slab, top row |
| 4 | pointed dripstone, base | upper slab, lower row |
| 3 | pointed dripstone, frustum | ground-floor ceiling space |
| 2 | pointed dripstone, tip | |
| 1 | air | |
| 0 | cauldron | ground floor |

Under the pools the lower slab row (y 4) is the dripstone bases, not stone
bricks; everywhere else the slab is stone bricks (y 4) + dripstone block (y 5).

## Block counts (from the builder)

| Item | Count |
|---|---|
| Lava sources | 18 (= 18 lava buckets to set up) |
| Cauldrons | 18 |
| Pointed dripstone, hanging (3 per column) | 54 |
| Pointed dripstone, stalagmites (decoration) | 31 (18 inside, 13 in the yard) |
| Dripstone blocks | 145: 18 root blocks + 78 more floor finish upstairs, 36 bench, 13 yard patches |
| Furnaces / blast furnaces | 4 / 4 |
| Iron door | 1 double door (2 doors) |
| Iron bars | 32 |
| Lanterns | 8 (4 on posts, 4 hanging) |
| Stone bricks, all kinds (body mix 70/18/12) | 689 |
| Cobblestone (footing, ground slab, base course, path) | 232 |
| Polished diorite (accent A) | 104 |
| Deepslate bricks (accent B) | 50 |
| Stone-brick walls / stairs / slabs, chiseled stone bricks | 35 / 6 / 2 / 12 |
| Deepslate tile stairs / tiles (roof) | 138 / 4 |

## How to collect

- Take lava with an empty bucket from any full cauldron. Each full lava
  cauldron gives one bucket; the cauldron then starts filling again.
- Cauldrons fill at random (random ticks), so some are full and some empty
  at any time. The renders show about half full.
- Hoppers do not pull lava out of a cauldron: collect by hand with buckets.
- Lava buckets are fuel for the furnace bank upstairs (one bucket smelts
  100 items).

## Bedrock notes

- The pointed dripstone must hang directly under the block that has the
  lava source on top of it (here: dripstone block at y 5, lava at y 6).
- The cauldron must be under the tip within 10 blocks (here: 2 blocks
  below the tip, with one air block between).
- The lava must be a SOURCE block, not flowing lava. Place each with a
  bucket into its pool cell. The pool cells are walled in by the exterior
  wall and the railings, so nothing flows.
- Place the hanging dripstone by hand, three per column, each under the
  last. The game shapes them into base, frustum and tip by itself. Nothing
  has to grow.

## Fire safety

- No wood or other flammable block anywhere on the plot: iron door, iron
  bars instead of glass, stone railings, lanterns (no torches), gravel and
  stone in the yard (no hay, fences, barrels or wood).
- The builder checks this: no flammable block within 3 blocks of any lava
  or lava cauldron (result: none on the whole plot).

## New style "lava house": accent placement (add to the catalog)

| Style | Primary (A) | Secondary (B) |
|---|---|---|
| Lava house | 2-row band at the lava floor (y 4..5, the upper slab rows) all round the outside; jambs of the upper-storey windows (y 7..8) | 1-row eaves course (top wall row, y 11); front door jambs (y 0..2) |

Rendered in colourway light (A = polished diorite, B = deepslate bricks).
Base: cobblestone footing y -2..-1 and base course y 0. Body: stone bricks
mixed 70/18/12 with cracked and mossy. Trim: chiseled stone-brick door and
window lintels, stone-brick-wall railings and lantern posts.
