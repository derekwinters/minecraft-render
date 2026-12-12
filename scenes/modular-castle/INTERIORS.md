# Tower-house interiors

Interior standard for the concept-6 tower house (8 x 10 footprint, 1-block
walls, 6 x 8 inside). Builders: `interiors.py`. Renders:
`python -m blockrender scenes/modular-castle/interiors_tower_house.py`
(writes `out/interiors_tower_house_*.png` and prints the stair check).

USER: every floor is 2 blocks thick. Everything else here is a proposal
(ESTIMATE) until confirmed.

Local interior coordinates below: ix 0..5 left to right, iz 0..7 front to
back. A floor "at +N" walks at g+N, and its blocks sit at g+N-2 and g+N-1.

## Vertical standard

| | value |
|---|---|
| Storey (floor to floor) | 6 |
| Floor slab | 2 solid blocks (USER) |
| Clear headroom | 4 |
| Tall tower | 24-block walls: ground +0, storeys at +6, +12, +18, garret floor = top 2 wall rows, walking at +24 inside the roof |
| Short tower | 18-block walls: +0, +6, +12, garret at +18 |

Slab build-up (lower layer is the ceiling seen from below, upper layer is
the walking finish):

| floor | lower layer (structure) | upper layer (finish) |
|---|---|---|
| ground | stone | smooth stone |
| +6 (over the store) | stone bricks, fire-proof | smooth stone flags |
| +12 and up, garret | dark oak planks, with dark oak log beams across the 6-wide span every 2nd row (iz 1, 3, 5, 7) | spruce planks |

Both layers are solid blocks everywhere except the stair opening. The
chimney breast and the newel post run through the slabs.

## Newel stair

- 3 x 3 in the back-right corner (ix 3..5, iz 5..7), stone-brick newel post
  in the middle (4, 6), stone-brick stair treads on the 8 ring cells,
  anticlockwise seen from above.
- Each storey: 5 treads of rise 1, the 6th rise lands on the next floor.
- A plain ring advances 6 cells per storey, so every 4th landing would fall
  in the back corner behind the newel with no way into the room. Fix: the
  tall tower's top storey (+18) has a 3-cell landing (iz 7, ix 5 -> 3) that
  walks round the corner to the room side. All other landings are 1 cell.
  Landing cells: ground (5, 5), +6 (3, 5), +12 (3, 7), +18 (5..3, 7),
  garret (5, 7). The short tower uses the first three and then the garret.
- The stair opening in each 2-block floor is 3 ring cells (where the flight
  below needs headroom). Where the headroom cut takes only one layer of a
  slab, the other layer is taken too, so there is never a 1-block shelf.
- Guard rails (stone-brick wall on the ground floor, spruce fence above)
  on the room cells along the stair (ix 2 / iz 4), open beside the landing.
  On the ground floor the rail is also open at (4, 4), because the
  chimney breast boxes in the landing's own exit (5, 4).
- Check result (both towers): every rise 0 or 1 between adjacent cells,
  minimum clear headroom 2 blocks over every tread and landing (tight spots
  are where a tread passes under the 2-block slab), every landing opens onto
  the room floor, and every floor cell outside the opening is exactly 2
  solid blocks: 44 cells on the ground, 41 on every upper floor (48 minus
  3 breast, 1 newel post, 3 opening). RESULT: PASS.

## Windows

- Storeys +6 and up: single 1-wide windows, glass pane at floor+1 and
  floor+2, polished-diorite lintel at floor+3, at front ix 1 and 4, left
  iz 3, right iz 4, back ix 1 (none on the chimney breast or the stair).
- Ground store: slits only, one pane at floor+2 (front ix 4, left iz 3,
  right iz 4).
- Garret: a 2 x 2 window in each gable (ix 2..3) with a diorite lintel.

## Chimney

- Deepslate-brick breast, 3 wide x 1 deep, against the right wall (ix 5,
  iz 1..3), from the ground up; the ground floor part is a solid pier.
- Hall and chamber: fire opening in the middle (iz 2), 2 high, campfire,
  polished-deepslate mantel at floor+2 and a polished-deepslate hearth
  stone in the floor in front (ix 4, iz 1..3). The study storey has only
  the flue.
- Stack rises through the right roof slope; its deepslate-brick slab cap
  is level with the ridge. Concept 6's back-gable chimney is left out
  (`tower_house(..., chimney=False)`).

## Turret closets

The corbelled turrets start at top-3, 2 above the top storey's floor. On
the top storey (+18 tall, +12 short) a stone-brick step in each of the
three turret corners (front-left, front-right, back-left) leads up into
the turret: the closet is the turret's corner cell plus the two wall cells
behind the turret walls, 5 high, with two small windows and a candle. The
turret's inner corner is closed again at garret level.

## Rooms

| floor | tall tower | short tower |
|---|---|---|
| +0 | Store: cask rack (barrels on their side, 2 high), upright barrels, chests, hay, front door, stair foot | same |
| +6 | Hall: long table (spruce top slabs) with benches, lord's seat at the head, red runner from the stair, sideboard, fireplace, lanterns, candles | same |
| +12 | Lord's chamber: bed, night stand with candle, chest, wardrobe (planks + open trapdoor doors), rug, writing desk and chair, fireplace | same, plus the turret closets |
| +18 | Study / armoury: bookshelves (3 high), crafting table, desk with candle, two armour stands, chest, turret closets | - |
| garret | Bunks along the eave (3 beds), hay, chests, lantern | same at +18 |

## Interior block list

Structure: stone, smooth stone, stone bricks, stone-brick stairs (treads),
stone-brick wall (rail), dark oak planks, dark oak log (beams), spruce
planks, spruce fence (rail), deepslate bricks (breast), polished deepslate
(mantel, hearth), polished diorite (lintels).
Furniture and light: spruce slab and stairs, dark oak slab and stairs,
barrel, chest, bookshelf, crafting table, red bed, blue bed, red carpet,
spruce trapdoor, armour stand, hay bale, campfire, lantern, candle.

## Open estimates

- Storey height 6 (4 clear). 5 clear would make 7-block storeys and a
  longer stair (6 treads, 7 cells per storey).
- Wall heights 24 / 18 and the module footprint 8 x 10 (from concept 6).
- Stair corner (back-right), its start cell and the 3-cell landing at +18.
- Chimney on the right wall; stack height (cap level with the ridge).
- Window positions and the ground-floor slits.
- Turret closets: 1 step up from the top storey; the turrets themselves
  are unchanged from concept 6 (start at top-3).
- Room programme and furniture.
- Exterior accents in this build: stone-brick mix body (70 / 18 / 12),
  deepslate-brick base course and a flush band at each upper floor's finish
  row, diorite turrets, wall head, gable coping and lintels.
