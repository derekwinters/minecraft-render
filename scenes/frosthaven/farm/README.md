# Farm

A Norse farmstead plot, written in Mason (`farm.mason.yaml`: one `norse
hall:` for the field barn; the beds, channels, paths, fence and fittings in
its `blocks:` lines). Four crop beds in front of a small barn, inside a
spruce fence, with paths between every bed and lanterns enough that the
crops grow at night and nothing spawns. Every number is an ESTIMATE (design
concept). Rows (y) count from the footing course, y 0, as in the Mason file;
the farmland, the water, the barn's floor and the yard's grass are row -1.
Places count from the barn's front-left corner; the fields lie in front of
it, at negative z.

| What | Value |
|---|---|
| Plot | fenced 25 x 40 (x -7 to 17, z -29 to 10) in spruce fence (the wattle look), a gate 3 wide (x 4 to 6) on the middle path, lanterns on the fence's corners, the gate posts, both sides and the back |
| Beds | four of 9 x 9 farmland: wheat (front-left, x -5 to 3, z -27 to -19), carrots (front-right, x 7 to 15), potatoes (back-left, z -15 to -7) and beetroot (back-right); each with a water channel down its middle (x -1 and x 11; every farmland within 4 of water) and two lanterns on mossy cobble in the channel, 2 and 6 from the bed's front (every crop within 6 blocks of a lantern: light 9 or more) |
| Paths | the middle path 3 wide (x 4 to 6) from the gate to the barn's porch, a cross path 3 wide (z -18 to -16) between the front and back beds, a walk 1 wide round the beds and 2 wide along the barn's front; lantern posts (2 tall) on the four beds' corners at the crossing |
| Scarecrow | in the wheat at x 1, z -23: a fence post, a hay bale body with fence arms, a pumpkin head |
| Barn | 11 x 7 (x 0 to 10, z 0 to 6), walls to row 3, eaves 2, overhang 1, ridge row 7 (8 over the end bays and the overhangs), small finials, no smoke louvre; its door at x 5 under a gabled porch facing the fields, a hooded gable door on the right (x 10, z 3) |
| Inside the barn | hay at the left end, a composter by the door, three chests of seed on the back wall under a tool rack (hoes, a shovel, an axe, shears in frames), the farmer's bed beside them (x 7, foot at z 4, head against the back wall at z 5; two rows clear over it), a grindstone and barrels by the gable door; the middle of the floor kept clear; two lanterns hung from the ridge |
| Outside the barn | three composters and a stack of hay on its left, by the beds; hay bales and a water barrel on its right, a path out of the gable door; a woodpile along the back eave line |

The views: an iso from the front-left (the gate nearest) and one from the
back-right (the barn nearest), the front elevation from the gate, a cutaway of
the barn with its roof and front wall taken off, a section through the front
beds at the scarecrow (the channels, the lanterns on their stones) and a plan.

A farmer can live here: one bed, the barn's composter (a farmer's job site)
and the farmland are what one farmer villager needs. Bring a villager in and
it claims the bed and the composter, works the beds and walks the clear
floor, the porch door and the paths between them.

The light and water rules, the bed and its headroom are checked in
tests/test_mason_frosthaven.py.
The crops are pasted fully grown. The item frames (the tools and the seed
sign) are entities: the 3D files leave them out and the placement note lists
them. No animal pens: those are a separate design.

In the village (`village/village.py`) it stands inside the palisade, in
the farmstead ground the ring was drawn out east for: turned half round so
its gate opens north onto the farmstead lane (fence x 38 to 62, z -37 to 2,
the barn at its south end), the animal pens beside it to the east and the
granary across the lane (village README).

## Open questions

- Every size: the beds (9 x 9 suits one channel each), the number of beds,
  the barn.
- Pumpkins, melons or flax beds as well, or more wheat.
- Its place in the village (inside the drawn-out palisade, east of the
  smithy) is a layout proposal.
