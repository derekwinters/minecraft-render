# Dwelling

The standard family house of the village, built with the same
`viking_kit.hall` as the longhouse but shorter, narrower and lower. Every
number is an ESTIMATE (design concept); they are the constants at the top of
`dwelling.py`.

| What | Value |
|---|---|
| Walls | 11 x 7, straight (no bow), sill at y=1, walls y=2..3 |
| Roof | eaves 2 past the walls at y=2 (one above the yard), ridge y=7, +1 over the end bays and the overhang |
| Finials | two short crossed horns with stair-cut heads (the dragon heads are kept for the longhouse) |
| Door | one spruce door in the west gable, lantern on a chain under the overhang |
| Inside | one campfire in a cobble kerb under the smoke hole, two beds at the back end, a chest, a loom, a barrel and a crafting table |
| Outside | split logs stacked under the back eave, a chopping block, a lantern post, a 4 x 5 fenced kitchen garden (wheat, carrots, beetroot) in front |

`place(..., mirror=True)` builds it mirrored, the door in the east gable; the
village uses that so every door faces the centre.
