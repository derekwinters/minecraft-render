# Lava house: the castle's lava supply

One 16 x 16 module. Builder and renders: `lava_house.py`
(`python -m blockrender scenes/modular-castle/lava_house.py`; views iso,
cut, section, long, plan_ground, plan_upper, plans). Sizes are proposals
(ESTIMATE) built to the shared standard in `catalog.md`: 2-block floors
(USER), 6-row storeys and windows at floor + 1..2 (AGREED). The column
stack, the two cauldron rows, their length (5, from "about 15-20
sources"), the aisles and the railings are USER; revision 4 (USER) moves
the lava down into the ground storey (cauldron y 0, dripstone y 1, root
y 2, lava y 3) and opens a railed viewing hole over each lava strip.

## Purpose

Infinite lava (Bedrock Edition). A lava SOURCE sits on top of a solid block.
Pointed dripstone hangs from the underside of that block. An empty cauldron
under the dripstone tip slowly fills with lava. The lava source is never
used up, so the house supplies lava for ever after a 20-bucket setup.

Smelting: the furnaces and blast furnaces also live by the storage vault (USER).
The ward version of this house (castlekit form `cauldron_hall`) adds a small smelting
hall in the ground back room (see styles/README.md); this older module does not.
Carry lava buckets there as fuel.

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
- Lava (USER, revision 4): two 2 x 5 strips of lava sources at y 3, the
  top clear row of the ground storey, straight over the cauldron rows
  (x 4..5 and x 10..11, z 3..7), each source on its own dripstone root
  block (y 2). Each strip sits in a 1-block curb of polished deepslate at
  y 3 (ESTIMATE, my choice: dark against the lava and distinct from the
  dripstone roots): along x 3 and x 6 (west strip), x 9 and x 12 (east
  strip), and across the back ends at z 8 (x 3..6 and x 9..12); the front
  ends are closed by the front wall (z 2). 28 curb blocks. Under every
  curb cell y 0..2 is air, so the aisles keep 3 clear rows of headroom.
- Upper storey (walks at y 6), gallery (USER): a viewing hole 2 x 5
  through both slab rows (y 4..5) straight over each lava strip, so you
  look down onto the lava at y 3. Stone-brick-wall railing on y 6 on every
  cell round each hole: along x 6 and x 9 (inner sides), along the outer
  strips x 3 and x 12 (not walked) and across the back ends of the holes
  at z 8 (x 3..6 and x 9..12). The four outer hole corners, (3, 3),
  (12, 3), (3, 8), (12, 8), are dripstone-block posts with a 2-high
  stalagmite. The rest of the upper storey is ordinary floor (dripstone
  block finish): x 7..8 between the holes (z 3..8) and the whole back
  room.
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
  nearest viewing hole / lava column (the builder checks at least 1).
- Front door: front wall z 2, x 7..8, 3 high: iron double door (y 0..1),
  iron-bar transom (y 2), chiseled stone-brick lintel (y 3). Lanterns on
  stone-brick-wall posts either side (x 6 and 9, z 1).
- Windows, all iron bars (no glass): ground floor in both side walls at
  z 5 (by the rows) and z 10 (back room), y 1..2. Upper storey y 7..8, in
  each side wall: 3-wide by the viewing hole (z 4..6) and 2-wide over the free
  back room (z 10..11); front and back walls x 7..8 (over the walkway and
  the stairwell). Chiseled lintels at y 9, diorite jambs.
- Lanterns: hanging under the upper slab (x 7, y 3, between the curbs;
  z 5 and z 10) and under the roof deck (x 7; z 5 and z 10).
- Yard: cobblestone path x 7..8 from the plot edge to the door, gravel
  elsewhere, stalagmite clusters on dripstone patches in the four corners,
  lantern posts at (1, 7) and (14, 7).

## The lava column (one per cauldron, 20 in all)

| y (rel. g) | Block | Where | Source |
|---|---|---|---|
| 4..6 | air: open viewing hole, railed at y 6 | upper slab removed over the strip | USER |
| 3 | lava source | ground storey, top clear row, in the curb | USER |
| 2 | dripstone block (the root / safety block) | ground storey | USER |
| 1 | pointed dripstone, ONE, hanging (it is the tip) | ground storey | USER |
| 0 | cauldron | ground floor | USER |

The tip (y 1) sits right on the cauldron (y 0), no air between. This
compact stack is a choice, not a rule: in Bedrock the cauldron can be
anywhere up to 10 blocks below the tip, so the dripstone does not have to
be right above the cauldron's top.

Final (USER): the railed viewing holes stay open. Option B, not built: instead of leaving the viewing holes open, cover them:
glass blocks flush in the slab at y 5 (the lava stays visible from the
upper storey and the railings can go), or solid stone (the upper storey
becomes one plain floor). Not drawn; the renders show the open, railed
holes.

## Block counts (from the builder)

| Item | Count |
|---|---|
| Lava sources | 20 (= 20 lava buckets to set up) |
| Cauldrons | 20 (drawn 10 full, 10 empty) |
| Pointed dripstone, hanging (1 per column) | 20 |
| Pointed dripstone, stalagmites (decoration) | 33 (8 on the hole corner posts, 4 upstairs back corners, 3 ground back corner, 18 in the yard) |
| Dripstone blocks | 136: 20 root blocks, 76 more floor finish upstairs, 15 stair core, 4 corner posts, 8 benches, 13 yard patches |
| Iron door | 1 double door (2 doors) |
| Iron bars | 40 (windows 36, door transom 2, vent grate 2) |
| Lanterns | 8 (4 on posts, 4 hanging) |
| Polished deepslate (lava curb, y 3) | 28 |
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
  lava source on top of it (here: dripstone block at y 2, lava at y 3).
- The cauldron must be under the tip within 10 blocks; it does not have
  to touch it. Here it is the block right below the tip (y 0 under y 1).
- The lava must be a SOURCE block, not flowing lava. Place each with a
  bucket from the upper storey, down through the viewing hole, onto its
  root block. Each source is closed on five sides: the root block below,
  and on the four sides other sources, the polished-deepslate curb or the
  front wall; only the top is open (the hole), and lava does not flow
  upwards. The builder checks that no source has an open side or bottom.
- Place ONE pointed dripstone under each root block by hand. A single
  hanging dripstone is its own tip. Nothing has to grow.

## Fire safety

- No wood or other flammable block anywhere on the plot: iron door, iron
  bars instead of glass, stone railings, lanterns (no torches), gravel and
  stone in the yard (no hay, fences, barrels or wood). The free back rooms
  are drawn empty; chests placed there later are wood, so keep them more
  than 3 blocks from the lava (the back room's rear half, z 11..12, is).
- Upstairs no walkable cell is next to a viewing hole without a railing
  between (the builder checks this from the stair top). On the ground
  floor the lava is overhead at y 3, behind the curb; the aisles under
  the curb keep y 0..2 clear and every cauldron touches a reachable aisle
  (the builder checks both).
- The builder checks this: no flammable block within 3 blocks of any lava
  or lava cauldron (result: none on the whole plot).

## New style "lava house": accent placement (add to the catalog)

| Style | Primary (A) | Secondary (B) |
|---|---|---|
| Lava house | 2-row band at the upper slab (y 4..5) all round the outside; jambs of the upper-storey windows (y 7..8) | 1-row eaves course (top wall row, y 11); front door jambs (y 0..2) |

Rendered in colourway light (A = polished diorite, B = deepslate bricks).
Base: cobblestone footing y -2..-1 and base course y 0. Body: stone bricks
mixed 70/18/12 with cracked and mossy. Trim: chiseled stone-brick door and
window lintels, stone-brick-wall railings and lantern posts.
