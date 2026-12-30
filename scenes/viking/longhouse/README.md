# Longhouse

The chieftain's hall and the village's centrepiece. Built with
`viking_kit.hall` from the constants at the top of `longhouse.py`; every one
is an ESTIMATE (design concept).

| What | Value |
|---|---|
| Walls, gable to gable | 29 (x) |
| Walls, front to back at the middle | 11, stepping in to 9 over the last 5 blocks at each end (bow-sided) |
| Walls | cobble footing (a third mossy) at y=1; a stripped spruce sill beam at y=2; stripped posts every 4 with dark oak corner posts; packed-mud and mud-brick daub panels, alternating bay by bay, to y=4; plank gables with a stripped tie beam under a dark oak triangle |
| Roof | spruce stairs at 45 degrees with a dark oak band every fourth row, dark oak verges, eaves 2 past the walls at y=3 (2 above the yard) carried by dark oak props on cobble pads, a dark oak trapdoor fringe under the eave and barge boards under the verges, boarded inside |
| Ridge | y=10, lifted to y=11 over the last 3 wall blocks and y=12 over the 1-block gable overhang |
| Finials | dark oak horns crossing at each apex, stair-carved dragon heads, red terracotta tongues |
| Doors | a spruce door in each gable in a stripped-log frame under a carved hood (stair brackets and a slab canopy) with a red board above, a hatch vent and a lantern on a chain; the side door at x=10 under a gabled porch 3 deep: dark oak posts, a stripped lintel with red-painted ends, benches, a horned finial |
| Inside | a 7-long fire (campfires in a cobble-slab kerb, a cauldron at one end) under a smoke louvre (a slab cap on fence posts over a gap in the ridge); two rows of stripped-log roof posts every 4 with tie beams; dark oak wall benches and trestle tables; a high seat with banners and lanterns on the back wall, blue and black banner tapestries between the posts, shields on the front wall; beds, a chest and a loom at the west end; barrels, chests and hay at the east end under a 4-deep loft (y=5) reached by a ladder on a post |
| Yard | lantern posts by the porch, shields on the wall between the props, firewood stacked along the back wall, a weapon rack, barrels and chests, a flower planter, a hide rack off the west gable, a woodpile and chopping block by the east gable |

## Decisions

- **Spruce shingles, dark oak verges and ridge cap.** An all-dark-oak roof
  read as one black mass at render scale; spruce keeps the roof slopes
  legible and lets the dark oak verge trace the gable outline.
- **The upturned line is stepped**, not smooth: the ridge lifts by whole
  blocks, so the eaves lift with it. The steps sit over the end bays where the
  walls bow in, so the plan and the roof line agree.
- The gable overhang is one block; the dragon heads stand on it.

- **Detail pass (second round).** The first version read as flat: plank
  walls and one-tone roofs. The walls now show their frame (sill beam, posts,
  daub panels), the roofs carry dark oak bands, a trapdoor fringe and props,
  and the porch replaces the hooded notch in the eave.

## Open

All numbers; whether the benches should be raised plank platforms two blocks
deep; whether the loft should run the full width of the store end.
