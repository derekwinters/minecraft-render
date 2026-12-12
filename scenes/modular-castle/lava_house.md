# Lava house: the castle's lava supply

One 16 x 16 module. Builder and renders: `lava_house.py`
(`python -m blockrender scenes/modular-castle/lava_house.py`; views iso,
cut, section, long, plan_ground, plan_upper, plans). Sizes are proposals
(ESTIMATE) built to the shared standard in `catalog.md`: 2-block floors
(USER), 6-row storeys and windows at floor + 1..2 (AGREED). The column
stack, the two cauldron rows, their length (5, from "about 15-20
sources"), the aisles, the pools and their railings are USER (revision 3).

## Purpose

Infinite lava (Bedrock Edition). A lava SOURCE sits on top of a solid block.
Pointed dripstone hangs from the underside of that block. An empty cauldron
under the dripstone tip slowly fills with lava. The lava source is never
used up, so the house supplies lava for ever after a 20-bucket setup.

Smelting is not done here: the furnaces and blast furnaces live by the
storage vault (USER). Carry lava buckets there as fuel.

## Layout (x, z local to the cell, y relative to g)

- Plot 16 x 16. Building 12 x 12 at x 2..13, z 2..13 with 1-thick walls
  (interior x 3..12, z 3..12). The 2-wide ring around it is the yard.
- Walls y 0..11. Ground slab y -2..-1, upper slab y 4..5, roof deck
  y 10..11, hipped deepslate-tile roof from y 12 (top y 17). A stone heat
  vent stack at x 7..8, z 11 rises through the roof to y 18 (slab cap at
  y 19), over an iron-bar grate in the roof deck.
- Ground floor (walks at y 0), cauldron hall (USER): two 2-wide rows of
  cauldrons, 5 long, running front to back: west row x 4..5 and east row
  x 10..11, both z 3..7 (2 x 5 = 10 cauldrons per row, 20 in all). Aisles:
  x 3 along the west wall, x 6..9 in the middle (4 wide, from the door at
  x 7..8), x 12 along the east wall. Every cauldron touches an aisle (the
  builder checks it).
- Back half, ground floor (z 8..12): free room, open floor that joins all
  the aisles. Left empty on purpose (no chests drawn): room for chests,
  bucket racks or other use. Dressing: dripstone-block benches against the
  side walls at x 3 and x 12, z 9..10, and a stalagmite cluster in the
  back-east corner (x 12, z 11..12). The stair runs along the back wall.
- Upper storey (walks at y 6), lava cistern (USER): two 2 x 5 lava pools
  over the cauldron rows (x 4..5 and x 10..11, z 3..7) on the dripstone
  root blocks. Stone-brick-wall railing on y 6 along x 6 and x 9 (inner
  sides), along the outer strips x 3 and x 12 (not walked) and across the
  back ends of the pools at z 8 (x 3..6 and x 9..12). The four pool
  corners on the outer strips, (3, 3), (12, 3), (3, 8), (12, 8), are
  dripstone-block posts with a 2-high stalagmite. Walkway x 7..8 between
  the pools, z 3..8. Floor finish is dripstone block.
- Back half, upper storey (z 9..12): free room, open dripstone floor, left
  empty for storage or other use. Dripstone benches against the side walls
  at x 3 and x 12, z 10..11, and a 2-high stalagmite in each back corner
  (x 3 and x 12, z 12).
- Stair: one straight 1-wide run along the back wall at z 12, treads
  x 4..9 climbing east, 6 rises (y 0..5) on a solid dripstone-block core.
  Foot at x 3, z 12 (reached from the back room); you arrive upstairs on
  the top tread (x 9) and step off east onto x 10, z 12. Opening in the
  upper slab at x 6..8, z 12 (2 clear blocks of headroom over every
  tread). Railing upstairs on every floor cell beside the opening: z 11
  at x 6..8 and x 5 at z 12. The opening is 4 solid cells away from the
  nearest pool / root block (the builder checks at least 1).
- Front door: front wall z 2, x 7..8, 3 high: iron double door (y 0..1),
  iron-bar transom (y 2), chiseled stone-brick lintel (y 3). Lanterns on
  stone-brick-wall posts either side (x 6 and 9, z 1).
- Windows, all iron bars (no glass): ground floor in both side walls at
  z 5 (by the rows) and z 10 (back room), y 1..2. Upper storey y 7..8, in
  each side wall: 3-wide over the pool (z 4..6) and 2-wide over the free
  back room (z 10..11); front and back walls x 7..8 (over the walkway and
  the stairwell). Chiseled lintels at y 9, diorite jambs.
- Lanterns: hanging under the upper slab (x 7; z 5 and z 10) and under the
  roof deck (x 7; z 5 and z 10).
- Yard: cobblestone path x 7..8 from the plot edge to the door, gravel
  elsewhere, stalagmite clusters on dripstone patches in the four corners,
  lantern posts at (1, 7) and (14, 7).

## The lava column (one per cauldron, 20 in all)

| y (rel. g) | Block | Where |
|---|---|---|
| 6 | lava source | upper storey, open pool |
| 5 | dripstone block (the root) | upper slab, top row |
| 4 | pointed dripstone, ONE, hanging (it is the tip) | upper slab, lower row |
| 1..3 | air | ground-floor headroom |
| 0 | cauldron | ground floor |

Tip (y 4) to cauldron (y 0): 3 air blocks between, well inside the Bedrock
limit of 10 blocks. Under the pools the lower slab row (y 4) is the
pointed dripstone, not stone bricks; everywhere else the slab is stone
bricks (y 4) + dripstone block (y 5).

## Block counts (from the builder)

| Item | Count |
|---|---|
| Lava sources | 20 (= 20 lava buckets to set up) |
| Cauldrons | 20 (drawn 10 full, 10 empty) |
| Pointed dripstone, hanging (1 per column) | 20 |
| Pointed dripstone, stalagmites (decoration) | 33 (8 on the pool corner posts, 4 upstairs back corners, 3 ground back corner, 18 in the yard) |
| Dripstone blocks | 136: 20 root blocks, 76 more floor finish upstairs, 15 stair core, 4 corner posts, 8 benches, 13 yard patches |
| Iron door | 1 double door (2 doors) |
| Iron bars | 40 (windows 36, door transom 2, vent grate 2) |
| Lanterns | 8 (4 on posts, 4 hanging) |
| Stone bricks, all kinds (body mix 70/18/12) | 652 |
| Cobblestone (footing, ground slab, base course, path) | 232 |
| Polished diorite (accent A) | 112 |
| Deepslate bricks (accent B) | 50 |
| Stone-brick walls (28 railing, 8 lantern posts) / stairs / slabs | 36 / 6 / 2 |
| Chiseled stone bricks (lintels) | 16 |
| Deepslate tile stairs / tiles (roof) | 138 / 4 |

## How to collect

- Take lava with an empty bucket from any full cauldron. Each full lava
  cauldron gives one bucket; the cauldron then starts filling again.
- Cauldrons fill at random (random ticks), so some are full and some empty
  at any time. The renders show about half full.
- Hoppers do not pull lava out of a cauldron: collect by hand with buckets.
- Lava buckets are fuel for the furnaces and blast furnaces, which live by
  the storage vault, not in this house (one bucket smelts 100 items).

## Bedrock notes

- The pointed dripstone must hang directly under the block that has the
  lava source on top of it (here: dripstone block at y 5, lava at y 6).
- The cauldron must be under the tip within 10 blocks (here: 4 blocks
  below the tip, with 3 air blocks between).
- The lava must be a SOURCE block, not flowing lava. Place each with a
  bucket into its pool cell. The pool cells are walled in by the exterior
  wall, the railings and the corner posts, so nothing flows (the builder
  checks that no source has an open side or bottom).
- Place ONE pointed dripstone under each root block by hand. A single
  hanging dripstone is its own tip. Nothing has to grow.

## Fire safety

- No wood or other flammable block anywhere on the plot: iron door, iron
  bars instead of glass, stone railings, lanterns (no torches), gravel and
  stone in the yard (no hay, fences, barrels or wood). The free back rooms
  are drawn empty; chests placed there later are wood, so keep them more
  than 3 blocks from the pools (the back room's rear half, z 11..12, is).
- Upstairs no walkable cell is next to lava without a railing between
  (the builder checks this from the stair top).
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
