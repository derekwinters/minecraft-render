# Mining outpost

A timber head house over a mine shaft, written in Mason
(`mining_outpost.mason.yaml`: one `norse hall:` 21 long with `open left gable`,
the shaft, gallery, cart shed and fittings in its `blocks:` lines). The hall's
long, low roof covers the house on its right and, carried on forward, an
open-sided cart shed on its left. Every number is an ESTIMATE (design concept).
Rows (y) count from the footing course, y 0, as in the Mason file; the yard's
grass is row -1.

| What | Value |
|---|---|
| Hall | 21 x 9, walls to row 3, eaves 1 past the long walls (row 3), overhang 1 past each gable, ridge row 8, lifted 1 over the end bays and the overhangs (sheer 1 and 1), dragon-head finials |
| Gable beams | at both gables a stripped-log collar beam on row 5 whose ends stand out of the roof slope, the ridge beam's end standing 2 out under the ridge (row 8), and a dark oak king post rising 2 above the ridge between the finial horns |
| Cart shed | x 0 to 11 (12 long): the long walls taken out on rows 1 and 2 between thick dark oak posts (x 0, 4, 8) under a stripped-log plate on row 3, dark oak knee braces, the eave fringe left off; the left gable open under its lintel; a raised gravel platform on row 0 with a cobble kerb |
| Rails and carts | one track along the hall's centre line from the shaft head (x 15) through the cross wall's opening and out of the open gable to a dark oak log buffer at x -1; a minecart at the shaft head, a chest minecart and a minecart of iron ore; a spoil heap of gravel, cobble and ore below the buffer |
| Stores | barrels and chests stacked along the shed's back side and in its front corner by the cross wall, a pickaxe on a post, three lanterns |
| Cross wall | x 12: cobble sill, stripped-log sill beam, daub, a tie beam on row 4, plank gable above; a 3-wide opening rows 1 to 3 between dark oak jambs for the rails |
| House | x 13 to 19, z 1 to 7 inside (7 x 7), plank floor raised to row 0, a spruce door at x 14 between dark oak jambs; the back gable (x 20) cobblestone to the collar beam, stone bricks above |
| Porch | a plank deck x 13 to 20, z -3 to -1, on row 0 with a stripped-log edge, a two-wide stair step at x 16 to 17, a spruce fence rail along the front and the right end, a lantern under the eave, a dirt path and a lantern pole |
| Shaft | x 17 to 18, z 4 to 5 (2 x 2), open from the floor (row 0) to the gallery floor's top (row -12), 13 rows; spruce plank cribbing with dark oak corner logs through the soil (rows -4 to -2), bare rock below; a ladder on its back wall the whole way; a fence rail on three sides of the opening (the back side the landing); a windlass beam on two fence posts over it, a lantern let down on a chain to row -3, a wall torch at row -8 |
| Gallery | x 7 to 18, z 4 to 5, rows -12 to -10 (3 high), running back under the cart shed from the shaft's foot: timber sets (dark oak posts, a stripped-log cap) at x 9, 12 and 15, rails, a minecart of coal, a lantern, coal and iron ore in the face, a pickaxe on the face |
| House fittings | a tool rack on the back wall (two pickaxes and a shovel in item frames), a grindstone, a bench along the front wall, a crate store (barrels and a chest), a lantern on a chain |
| Ground | a block of soil (rows -4 to -2) over rock (rows -14 to -5) under the lot, x -3 to 23, z -5 to 12, with pockets of gravel, andesite, iron and coal; the outside views take it away, the section and the shaft cutaway show it; the 3D files carry it so the shaft pastes whole |
| Yard | pit props stacked behind the house, coarse dirt at the shed's mouth and the porch, three spruces at the lot's edges |

The views: an iso from the front-left (turned to look into the open gable), one
from the back-right, the front elevation, a cutaway with the roof and the
house's front wall taken off, a second cutaway from the front-right with the
ground in front of the shaft taken away (the shaft and gallery in 3D), a section
on the line of the shaft and gallery looking at the ladder, and a plan.

Rails and the ores are library blocks added with this module; a minecart stands
on a rail, which the 3D files hold in its cell, the cart itself placed by hand.

## Open questions

- Every size, the shaft's depth and the gallery's length above all.
- Whether the rails should curve or run on past the buffer (only straight rails
  so far).
- A real winding gear over the shaft in place of the windlass beam.
