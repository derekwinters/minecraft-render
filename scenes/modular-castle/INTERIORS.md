# Interiors

Interior standard for the modular castle. Shells come from the kit
(`kit.py`, spec in `catalog.md`). Builders: `interiors.py` (tower houses
and the shared stair / slab helpers). Renders:

    python -m blockrender scenes/modular-castle/interiors_tower_house.py

writes `out/interiors_tower_house_*.png` and prints the stair / slab check.

USER: every floor is 2 blocks thick. AGREED with the catalogue thread:
storey 6 = 2-block slab + 4 clear rows; windows at floor + 1, + 2. Everything
else here is a proposal (ESTIMATE) until confirmed.

Local interior coordinates: ix 0..IW-1 left to right, iz 0..ID-1 front to
back. A floor "at +N" walks at g+N; its blocks sit at g+N-2 and g+N-1.

## Tower-house shells (kit)

| | tall (`kit.TALL`) | short (`kit.SHORT`) |
|---|---|---|
| Footprint / interior | 8 x 10 / 6 x 8 | 8 x 8 / 6 x 6 |
| Walls | 24 rows: storeys +0, +6, +12, +18, garret +24 | 18 rows: +0, +6, +12, garret +18 |
| Colourway | light (diorite quoins and crown) | dark (deepslate quoins and crown) |
| Roof ridge | along z (gables front and back) | along x (gables on the side walls) |
| Turrets | front-left, front-right, back-left | front-right, back-left |
| Chimney breast | ix 5, iz 3..4 | ix 5, iz 2..3 |
| Side windows (both side walls) | iz 2 and 5 | iz 1 and 4 |
| Front / back windows | ix 1 and 4 | ix 1 and 4 |
| Door | front, ix 2..3 | front, ix 2..3 |

The kit builds every slab solid in stone bricks; `interiors.slabs()`
replaces them with the layered floors below and the stair cuts its opening.
The body stone mix (`kit.weather`) is applied before the fit-out, so the
interior stone stays plain.

## Floors

| floor | lower layer (structure, ceiling below) | upper layer (walking finish) |
|---|---|---|
| ground | stone | smooth stone |
| +6 (over the store) | stone bricks, fire-proof | smooth stone |
| +12 and up, garret | dark oak planks, with dark oak log beams across the 6-wide span every 2nd row (odd iz) | spruce planks |

Both layers are solid everywhere except the stair opening. The chimney
breast and the newel post run through the slabs.

## Newel stair

- 3 x 3, newel post in the middle, 8 ring cells; 5 treads of rise 1 per
  storey, the 6th rise lands on the next floor. Treads are polished
  andesite stairs and the post is polished andesite, so the stair reads
  apart from the stone-brick walls in the top-down plans.
- Tall: back-right corner (ix 3..5, iz 5..7), the corner without a turret.
  Ring walked clockwise on the plan from (3, 7). Landing cells per storey
  (1, 1, 2, 3): ground (3, 7); +6 (3, 5); +12 (5, 5), (4, 5); +18 (5, 6),
  (5, 5), (4, 5); garret (5, 6). The chimney breast now sits next to the
  ring at iz 3..4, so (5, 5) has no way into the room: the +12 and +18
  landings run on to (4, 5), which opens onto (4, 4).
- Short: a 3 x 3 newel still fits the 6 x 6 rooms, but only in the
  front-left corner (ix 0..2, iz 0..2). Back-right would hit the chimney
  breast (iz 2..3), back-left the back-left turret step. Front-left is
  free and starts right at the door: the ground landing is the left door
  cell (2, 0). Every landing is 1 cell: ground (2, 0), +6 (2, 2), +12
  (0, 2), garret (0, 0). The stair takes the front-left window (ix 1) and
  the left window (iz 1) of each storey; the rooms keep the other six.
- Stair data were found by a search over start cell, direction and landing
  lengths: every landing must open onto its room, the short tower's door
  cell must be the stair foot.
- The opening in each 2-block floor is 3 ring cells (over the last three
  treads). Where the headroom cut takes only one layer of a slab, the other
  layer goes too, so there is never a 1-block shelf.
- Guard rails (stone-brick wall on the ground, spruce fence above) go on
  every room cell next to the opening or to a tread 2 or more above the
  floor, except the cells beside the landing.
- Check (`check_tower`, run by the scene): every rise 0 or 1 between
  adjacent cells, at least 2 air above every tread and landing, every
  landing opens onto its floor, and every floor cell outside the opening is
  exactly 2 solid blocks. Tall: 45 cells on the ground, 42 on every upper
  floor (48 minus 2 breast, 1 newel, 3 opening). Short: 33 and 30. RESULT:
  PASS for both.

## Chimney

- Deepslate-brick breast, 1 deep x 2 wide, inside the +x wall under the
  kit's stack, from the ground slab to the wall head; the ground-floor part
  is a solid pier. Above the wall head the kit's stone-brick stack carries
  on through the roof.
- Hall and chamber: a 2-wide fire opening, 2 high, a campfire in each cell,
  polished-deepslate mantel at floor + 2 and two polished-deepslate hearth
  stones in the floor in front. The tall tower's study has only the flue.

## Turret closets

The kit's corbelled turrets start at top - 3, two rows above the top
storey's floor. On the top storey (+18 tall, +12 short) a polished-andesite
step in each turret corner leads up into the turret: the closet is the
turret's corner column plus the two wall cells behind the turret walls, 5
rows tall to the turret deck, with the kit's turret windows and a candle.

## Rooms

| floor | tall tower | short tower |
|---|---|---|
| +0 | Store: cask rack (barrels on their side, 2 high), upright barrels, chests, hay, a barrel under the stair, front door, stair foot | Store: cask rack, barrels, hay, chests, a barrel under the stair; the stair starts at the door |
| +6 | Hall: long table with benches, lord's seat, red runner, sideboard, fireplace, lanterns, candles | Hall: table along the back wall with a bench, lord's seat, sideboard, fireplace |
| +12 | Lord's chamber: bed, night stand, chest, wardrobe (planks + open trapdoors), rug, writing desk and chair, fireplace | Lord's chamber: bed, night stand, chest, wardrobe, rug, writing desk, fireplace, 2 turret closets |
| +18 | Study / armoury: bookshelves (3 high), crafting table, desk and chair, two armour stands, chest, 3 turret closets | - |
| garret | Bunks along the left eave (3 beds), hay, chests, lantern under the ridge | 3 bunks along the back eave, hay, chest, lantern |

## Renders

- `tall_cut_fl`, `tall_cut_bl`, `short_cut_fl`, `short_cut_bl`: cutaways.
  The roof slope nearest the camera is lifted (`interiors.open_roof`) so
  the garret shows; the turrets and the chimney stack stay.
- `plan_<room>` and `plans` (tall), `short_plan_<room>` and `short_plans`.
- `section`: tall tower, through the fireplaces, looking back.

## Interior block list

Structure: stone, smooth stone, stone bricks, polished andesite (newel) and
polished-andesite stairs (treads), stone-brick wall and spruce fence
(rails), dark oak planks, dark oak log (beams), spruce planks, deepslate
bricks (breast), polished deepslate (mantel, hearth).
Furniture and light: spruce slab and stairs, dark oak slab and stairs,
barrel, chest, bookshelf, crafting table, red bed, blue bed, red carpet,
spruce trapdoor, armour stand, hay bale, campfire, lantern, candle.

## Open estimates

- Stair corners (tall back-right, short front-left) and their landings.
- Tread material (polished andesite).
- Room programme and furniture.
- Fire openings 2 wide on the 2-wide breast.
