# Granary and food store

A raised timber granary and a store house beside it, written in Mason
(`granary.mason.yaml`: two `norse hall:` lines, the first `raised 3 on
stilts`; the steps, bins, stores, the smoking hearth and the yard in its
`blocks:` lines). The granary stands on dark oak stilts over cobble pads so
the grain keeps dry and the air runs under it; the store house holds the
village's food round a smoking hearth. Every number is an ESTIMATE (design
concept). Rows (y) count from the footing course of a hall on the ground,
y 0, as in the Mason file; the store house's floor and the yard's grass are
row -1. Places count from the granary's front-left corner.

| What | Value |
|---|---|
| Granary | 11 x 7 (x 0 to 10, z 0 to 6), raised 3 on stilts: stilts on rows 0 and 1, the floor on row 2 (walk on row 3), the footing course row 3, walls to row 6, eaves 2, overhang 1, ridge row 10 (11 over the end bays and the overhangs: sheer 1 and 1), posts every 4, dragon-head finials; no porch, no inner posts, no smoke louvre |
| Stilts | a dark oak log on a cobble pad in the grass row under every corner, wall post and door jamb (10), and the four eave props carried down to the yard the same way; a gravel bed under the floor, two lanterns on it so nothing spawns there |
| Steps | 3 wide (z 2 to 4) up the left gable: stairs at x -3 (row 0) and x -2 (row 1), a plank landing at x -1 level with the floor, plank cheeks and fence rails at the sides; the hooded gable door at x 0, z 3, its lantern under the overhang |
| Inside the granary | a clear aisle 3 wide (z 2 to 4) from the door to the far gable; along the front wall (z 1) hay bales two high, two composters (the loose grain), barrels; along the back wall (z 5) barrels, two composters, hay two high; four chests of seed at the far gable, two either side of the aisle's end; two lanterns hung on chains from the ridge over the aisle |
| Store house | a second hall 13 x 9 on the ground (x 18 to 30, z 0 to 8), walls to row 3, ridge row 8 (9 over the end bays), eaves 2, overhang 1, small finials, a smoke louvre; its door at x 21 under a gabled porch, a hooded gable door on the right (x 30, z 4) |
| Smoking hearth | a campfire on a cobble kerb at x 24, z 4 under the smoke louvre, between two racks 3 long (x 23 to 25, z 3 and z 5) hung with cod and pork; a smoker and a cauldron on the back wall behind it |
| Stores | barrels and chests along the walls, the middle and both doors kept clear: barrels and a pair of chests on the left gable, barrels and three chests of food on the back wall, barrels along the front wall and by the gable door; aisles 2 wide along both long walls; two lanterns hung over them |
| Outside | two fish racks (cod, salmon) in the front yard, a path from the lane to the porch and along the front to the granary steps, a path out of the store house's gable door, lantern poles at the steps' foot, by the porch path and by the gable door, the hearth's woodpile along the store house's back eave line, a spruce at the back-left corner |

The views: an iso from the front-left and one from the back-right, the front
elevation, a cutaway of each building with its roof and front wall taken off,
a long section through the granary's aisle (the stilts, the floor on row 2,
the steps, the lanterns), a plan at row 1 (the store house, the stilts and
steps) and a plan of the granary's floor.

`raised 3 on stilts` is a Norse word option (`blockrender/mason/norse.py`,
`norse_kit.on_stilts`), so any Frosthaven hall can stand on stilts.

Item frames (the fish and meat on the racks, the wheat and food signs) are
entities: the 3D files leave them out and the placement note lists them.

In the village (`village/village.py`) it stands inside the palisade, in
the farmstead ground the ring was drawn out east for: north of the farmstead
lane, facing it across its fish-rack yard, opposite the farm's gate (granary
x 46 to 56 from z 18, store house x 64 to 76; the yard's two paths joined
to the lane; village README).

## Open questions

- Every size: the granary's height off the ground (3 now), its length, the
  store house's size.
- Whether the food store should have a root cellar under it.
- Its place in the village (inside the drawn-out palisade, across the lane
  from the farm) is a layout proposal.
