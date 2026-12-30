# Dwelling

The standard family house of the village, built with the same
`viking_kit.hall` as the longhouse but shorter, narrower and lower. Every
number is an ESTIMATE (design concept); they are the constants at the top of
`dwelling.py`.

| What | Value |
|---|---|
| Walls | 11 x 7, straight (no bow), cobble footing at y=1, timber frame (stripped sill beam and posts, daub panels) y=2..3 |
| Roof | shingles banded with dark oak, eaves 2 past the walls at y=2 (one above the yard) on dark oak props, ridge y=7, +1 over the end bays and the overhang, a smoke louvre |
| Finials | two short crossed horns with stair-cut heads (the dragon heads are kept for the longhouse) |
| Door | one spruce door in the west gable under a carved hood, lantern on a chain under the overhang |
| Inside | one campfire in a cobble kerb under the louvre, two beds at the back end, a chest, a loom, a barrel and a crafting table |
| Outside | split logs stacked along the back eave line, a hide drying rack, a chopping block, a lantern post, a barrel and a shield by the door, a 4 x 5 fenced kitchen garden (wheat, carrots, beetroot) in front |

## Variants

`place(..., variant=...)` gives the village some variety instead of four copies:

| Variant | What changes |
|---|---|
| `'plain'` | the house above |
| `'porch'` | the roof carried 3 past the door gable (`PORCH_DEEP`) on two dark oak posts over a plank floor, benches, shields and a lantern under it |
| `'annex'` | a 5 x 5 store wing (`ANNEX_LEN`, `ANNEX_W`) on the far gable, walls to y=3 with eaves 1, its ridge 2 below the house ridge, its own door, small horn finials, hay, barrels, a composter and a sheep |

`place(..., mirror=True)` builds it mirrored, the door in the east gable; the
village uses that so every door faces the centre. The village uses two porch
houses (toward the gate) and two with store wings (behind the hall).
