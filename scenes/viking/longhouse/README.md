# Longhouse

The chieftain's hall and the village's centrepiece. Built with
`viking_kit.hall` from the constants at the top of `longhouse.py`; every one
is an ESTIMATE (design concept).

| What | Value |
|---|---|
| Walls, gable to gable | 29 (x) |
| Walls, front to back at the middle | 11, stepping in to 9 over the last 5 blocks at each end (bow-sided) |
| Sill and walls | cobble sill (a third mossy) at y=1, walls y=2..4 |
| Roof | spruce stairs at 45 degrees, eaves 2 past the walls at y=3 (2 above the yard), boarded inside |
| Ridge | y=10, lifted to y=11 over the last 3 wall blocks and y=12 over the 1-block gable overhang |
| Finials | dark oak horns crossing at each apex, stair-carved dragon heads, red terracotta tongues |
| Doors | a spruce door in each gable in a stripped-log frame, a hatch vent above; a side door in the front wall at x=10 under a notch in the eave and a spruce hood |
| Inside | a 7-long fire (campfires in a cobble-slab kerb, a cauldron at one end) under a smoke hole; two rows of stripped-log roof posts every 4 with tie beams; dark oak wall benches; a high seat with banners and lanterns on the back wall; beds, a chest and a loom at the west end; barrels, chests and hay at the east end |

## Decisions

- **Spruce shingles, dark oak verges and ridge cap.** An all-dark-oak roof
  read as one black mass at render scale; spruce keeps the roof slopes
  legible and lets the dark oak verge trace the gable outline.
- **The upturned line is stepped**, not smooth: the ridge lifts by whole
  blocks, so the eaves lift with it. The steps sit over the end bays where the
  walls bow in, so the plan and the roof line agree.
- The gable overhang is one block; the dragon heads stand on it.

## Open

All numbers; whether the hall wants a porch (a projecting vestibule) on the
front instead of the hooded side door; whether the benches should be raised
plank platforms two blocks deep.
