# Lava house: the castle's lava supply

One 16 x 16 module. Builder and renders: `lava_house.py`
(`python -m blockrender scenes/modular-castle/lava_house.py`; views iso,
cut, section, long, plan_ground, plan_upper, plans). Sizes are proposals
(ESTIMATE) built to the shared standard in `catalog.md`: 2-block floors
(USER), 6-row storeys and windows at floor + 1..2 (AGREED). The column
stack, the two cauldron rows, the aisles, the pools and their railings are
USER (revision 2).

## Purpose

Infinite lava (Bedrock Edition). A lava SOURCE sits on top of a solid block.
Pointed dripstone hangs from the underside of that block. An empty cauldron
under the dripstone tip slowly fills with lava. The lava source is never
used up, so the house supplies lava for ever after a 36-bucket setup.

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
  cauldrons running front to back, west row x 4..5 and east row x 10..11,
  both z 3..11 (2 x 9 = 18 cauldrons per row). Aisles: x 3 along the west
  wall, x 6..9 in the middle (from the door at x 7..8; the stair takes
  x 8, leaving x 6..7 and x 9 to walk), x 12 along the east wall. The back
  zone z 12 is a cross corridor that joins all the aisles. Every cauldron
  touches an aisle (the builder checks it). No dripstone bench: it would
  block the outer aisles.
- Upper storey (walks at y 6), lava cistern (USER): two 2 x 9 lava pools
  over the cauldron rows (x 4..5 and x 10..11, z 3..11) on the dripstone
  root blocks. Stone-brick-wall railing on y 6 along x 6 and x 9 (inner
  sides, z 3..11), along the outer strips x 3 and x 12 (z 3..12; not walked)
  and across the back ends at z 12 (x 3..6 and x 9..12). The four corners
  of the outer strips are dripstone-block posts with a 2-high stalagmite.
  Walkway x 7..8 between the pools, back landing x 7..8 at z 12. Floor
  finish is dripstone block.
- Stair: 1 wide in the central aisle at x 8, treads z 6..11 climbing to the
  back, 6 rises (y 0..5) on a solid dripstone-block core, arriving on the
  back landing (z 12). Opening in the upper slab at x 8, z 8..10, with
  railing over z 8..9 (z 10 stays open for headroom; the drop there is one
  block onto a tread).
  Why not along the back wall at z 12: with the pools reaching z 11, any
  straight 6-rise run at z 12 either opens the slab right behind a pool end
  (lava would pour into the stairwell) or blocks the z 12 corridor, which is
  the only ground-floor link to the outer aisles.
- Front door: front wall z 2, x 7..8, 3 high: iron double door (y 0..1),
  iron-bar transom (y 2), chiseled stone-brick lintel (y 3). Lanterns on
  stone-brick-wall posts either side (x 6 and 9, z 1).
- Windows, all iron bars (no glass): ground floor in both side walls at
  z 4 and z 10, y 1..2. Upper storey y 7..8: two 2-wide windows in each
  side wall at z 4..5 and z 9..10 (over the pools, so the lava glow shows),
  front and back walls x 7..8 (over the walkway and the landing). Chiseled
  lintels at y 9.
- Yard: cobblestone path x 7..8 from the plot edge to the door, gravel
  elsewhere, stalagmite clusters on dripstone patches in the four corners,
  lantern posts at (1, 7) and (14, 7).

## The lava column (one per cauldron, 36 in all)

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
| Lava sources | 36 (= 36 lava buckets to set up) |
| Cauldrons | 36 (drawn 18 full, 18 empty) |
| Pointed dripstone, hanging (1 per column) | 36 |
| Pointed dripstone, stalagmites (decoration) | 26 (8 on the upper corner posts, 18 in the yard) |
| Dripstone blocks | 128: 36 root blocks, 60 more floor finish upstairs, 15 stair core, 4 corner posts, 13 yard patches |
| Iron door | 1 double door (2 doors) |
| Iron bars | 36 (windows 32, door transom 2, vent grate 2) |
| Lanterns | 8 (4 on posts, 4 hanging) |
| Stone bricks, all kinds (body mix 70/18/12) | 642 |
| Cobblestone (footing, ground slab, base course, path) | 232 |
| Polished diorite (accent A) | 112 |
| Deepslate bricks (accent B) | 50 |
| Stone-brick walls (42 railing, 8 lantern posts) / stairs / slabs | 50 / 6 / 2 |
| Chiseled stone bricks (lintels) | 14 |
| Deepslate tile stairs / tiles (roof) | 138 / 4 |

## How to collect

- Take lava with an empty bucket from any full cauldron. Each full lava
  cauldron gives one bucket; the cauldron then starts filling again.
- Cauldrons fill at random (random ticks), so some are full and some empty
  at any time. The renders show about half full.
- Hoppers do not pull lava out of a cauldron: collect by hand with buckets.
- Lava buckets are fuel for the furnaces and blast furnaces by the storage
  vault (one bucket smelts 100 items).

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
  stone in the yard (no hay, fences, barrels or wood).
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
