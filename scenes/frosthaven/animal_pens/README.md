# Animal pens

A pig pen and a sheep fold either side of a straight walking path, with a
small feed byre at the path's head, written in Mason
(`animal_pens.mason.yaml`: one `norse hall:` for the byre, `lantern pole:`,
`woodpile:` and `spruce tree:` for the yard, the fences, gates, lean-tos,
troughs and stores in its `blocks:` lines). Built for hand-building on
Bedrock: a clear path to every gate, no way out for an animal, and every
walked cell lit. Every number is an ESTIMATE (design concept). Places count
from the byre's front-left corner (its front wall's left end); rows (y) count
from the footing course, y 0, the yard's grass row -1. The pens' fronts and
the entrance are at the front (low z), the byre at the back.

| What | Value |
|---|---|
| Over all | 33 x 30 (x -13 to 19, z -19 to 8, lean-to eaves and woodpile included), byre ridge cap row 7 (8 over its end bays) |
| Path | 3 wide (x 3 to 5), dirt path between coarse-dirt edges, from the entrance (z -20) to the byre door (x 4, z 0); nothing stands on it, 2 clear rows over it |
| Sheep fold | single spruce fence ring x -12 to -2, z -16 to -4: 9 x 11 inside, kept in grass (sheep eat it to grow back their wool); 5 sheep shown |
| Pig pen | ring x 10 to 18, z -14 to -4: 7 x 9 inside, coarse dirt with a 3 x 3 mud wallow; 4 pigs shown |
| Airlocks | off the path's middle, one per pen: a 3 x 3 fenced pen on gravel (sheep x -1 to 1, pigs x 7 to 9; z -10 to -8) with a spruce fence gate onto the path and one into the pen, both on its middle row (z -9). Close one gate before opening the other. The sheep's airlock is the shearing stall: hold a sheep in it to shear |
| Stores | just outside each airlock's front fence (z -12), out of the animals' reach: the shearer's stump, a wool barrel and a fleece; the pigs' composter and two barrels for carrots, potatoes and beetroot |
| Lean-tos | on each pen's far side, shelter 3 x 5 (sheep x -11 to -9, z -14 to -10; pigs x 15 to 17, z -12 to -8): a spruce-plank back wall on a cobble sill standing in the fence line (rows 0 to 2, dark oak log ends), a spruce-shingle roof falling toward the path with dark oak verges and eave, a slab cap, on two dark oak props; 3 rows clear under the back, 2 at the eave; hay bedding and a hanging lantern under it |
| Troughs | two water cauldrons in each pen, a block in from its front fence |
| Byre | norse hall 9 long x 7 wide, walls to row 2, eaves 1, sheer 1 and 1, small horn finials, side door at x 4 facing the path; inside hay stacked 2 high, feed barrels, a chest, a loom for the wool, a water cauldron, a composter; shears and a carrot in frames by the door; a woodpile along the back eave, a prop under it |
| Lighting | lanterns on every pen corner post and two more on the sheep fold's long fences, on the airlocks' outer corners and under each lean-to; lantern poles (3 tall) either side of the entrance and of the byre door. Block light reaches 7 or more on every cell of the path, the airlocks and the pens (hostile mobs spawn only at block light 0, on Bedrock as on Java) |

The views: an iso from the front-left and one from the back-right, a cutaway
with everything from row 2 up taken off (the gates and what stands inside the
byre and under the lean-tos), a section on the gates' row looking toward the
byre (path gate, airlock and pen gate on each side, the lean-tos' profiles),
and a plan.

## Keeping the animals in

- A single fence or a closed fence gate is a 1.5-block barrier: no pig or
  sheep jumps it. Each ring is fence all round, the lean-to's back wall
  standing in its line and joined to the fence at both ends.
- An animal can jump onto a 1-block-high block and from there over a fence,
  so nothing solid stands next to a fence inside a pen or an airlock: the
  troughs stand a block in, the hay sits against the lean-to's 3-high wall,
  and the stores stand outside the airlocks.
- The pigs and sheep, the shears and carrot frames are entities: not in the
  3D files. Lead or tempt the animals in (wheat for sheep, carrots for pigs)
  or use spawn eggs.

tests/test_mason_frosthaven.py checks each ring is closed, that nothing an
animal could jump on stands by a fence inside it, that each path gate opens
into a closed airlock, that the path is clear from the entrance to the byre
door, and the light on every walked cell.

## Where it could go in the village

Not in the village concept yet (`village/village.py` is unchanged). Inside the
palisade no free ground takes 33 x 30: the open ground west of the gate path,
across from the smithy, is about 25 across between the path, the watchtower,
the porch dwelling's kitchen garden and the ring's curve, and the enchanting
house took the open ground behind the hall. The suggested spot is just
outside the ring on the east, south-east of the smithy and downwind of the
houses like it: the byre's front-left corner at village x 58, z -22, so the
pens fill x 45 to 77, z -42 to -13, the entrance facing the water at z -42,
and a spur path along z -43 (between the ring and the beach) from the gate
path to the pens' path at x 61 to 63. It clears the ring (radius 40) by 5 or
more and the spruce at (42, -24). Without the turn of the spur the pens could
as well stand mirrored on the west.

## Open questions

- Every size: the pens (a handful of animals each now), the path's width, the
  byre.
- Whether the user wants a cow or chicken pen added on the same path (the
  path can run on past the byre).
- The spot outside the palisade is a proposal; the village's ground is drawn
  only out to 45, so the pens are not in its renders.
