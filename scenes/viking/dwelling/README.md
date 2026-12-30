# Dwelling

The standard family house of the village, written in Mason
(`dwelling.mason.yaml`): the same `norse hall:` word as the longhouse but
shorter, narrower and lower, the hearth, furniture, garden and yard in its
`blocks:` lines. Every number is an ESTIMATE (design concept). Rows (y) count from the footing course, y 0, as in the Mason file; the yard's grass is row -1.

| What | Value |
|---|---|
| Walls | 11 x 7, straight (no bow), cobble footing on row 0, timber frame (stripped sill beam and posts, daub panels) rows 1 and 2 |
| Roof | shingles banded with dark oak, eaves 2 past the walls on row 1 (one above the yard) on dark oak props, ridge row 6, +1 over the end bays and the overhang, a smoke louvre |
| Finials | two short crossed horns with stair-cut heads (the dragon heads are kept for the longhouse) |
| Door | one spruce door in the west gable under a carved hood, lantern on a chain under the overhang |
| Inside | one campfire in a cobble kerb under the louvre, two beds at the back end, a chest, a loom, a barrel and a crafting table |
| Outside | spruce logs stacked on their sides along the back eave line, a hide drying rack, a chopping block (an upright stripped oak log), a lantern post, a barrel and a shield by the door, a 4 x 5 fenced kitchen garden (wheat, carrots, beetroot) in front |

## Variants

Shape variants, each a Mason file of its own, give the village some variety instead of four copies:

| Variant | What changes |
|---|---|
| `dwelling.mason.yaml` | the house above |
| `dwelling_porch.mason.yaml` | the roof carried 3 past the door gable (`overhang: 3 and 1`) on two dark oak posts over a plank floor, benches, shields and a lantern under it |
| `dwelling_annex.mason.yaml` | a 5 x 5 store wing (a second `norse hall:`) on the far gable, walls to row 2 with eaves 1, its ridge 2 below the house ridge, its own door, small horn finials, hay, barrels, a composter and a sheep |

The village stamps the western two mirrored (`stamp(..., mirror=True)`), the
door in the east gable, so every door faces the centre. The village uses two porch
houses (toward the gate) and two with store wings (behind the hall).
