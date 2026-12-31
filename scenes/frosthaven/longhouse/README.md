# Longhouse

The chieftain's hall and the village's centrepiece, written in Mason
(`longhouse.mason.yaml`: the `norse hall:` word with its long fire, woodpile,
lantern poles and drying rack, the fittings and yard in its `blocks:` lines;
`longhouse.mason.toml` names its views and 3D files). Every size is an
ESTIMATE (design concept). Rows (y) count from the footing course, y 0, as in the Mason file; the yard's grass is row -1.

| What | Value |
|---|---|
| Walls, gable to gable | 29 (x) |
| Walls, front to back at the middle | 11, stepping in to 9 over the last 5 blocks at each end (bow-sided) |
| Walls | cobble footing (a third mossy) on row 0; a stripped spruce sill beam on row 1; stripped posts every 4 with dark oak corner posts; packed-mud and mud-brick daub panels, alternating bay by bay, to row 3; plank gables with a stripped tie beam under a dark oak triangle |
| Roof | spruce stairs at 45 degrees with a dark oak band every fourth row, dark oak verges, eaves 2 past the walls on row 2 (2 above the yard) carried by dark oak props on cobble pads, a dark oak trapdoor fringe under the eave and barge boards under the verges, boarded inside |
| Ridge | row 9, lifted to row 10 over the last 3 wall blocks and row 11 over the 1-block gable overhang |
| Finials | dark oak horns crossing at each apex, stair-carved dragon heads, red nether brick stair tongues |
| Doors | a spruce door in each gable in a stripped-log frame under a carved hood (stair brackets and a slab canopy) with a red board above, a hatch vent and a lantern on a chain; the side door at x=10 under a gabled porch 3 deep: dark oak posts, a stripped lintel with red-painted ends, benches, a horned finial |
| Inside | a 7-long fire (campfires in a cobble-slab kerb, a cauldron at one end) under a smoke louvre (a slab cap on fence posts over a gap in the ridge); two rows of stripped-log roof posts every 4 with tie beams; dark oak wall benches along both long walls; two feasting tables on the fire's centre line (z 5), one off each end of its kerb: x 6 to 9 at the west end and x 19 to 21 at the east end, oak top slabs with dark oak stair stools down both sides, candles, cakes, a flower pot and a lantern on them, a barrel keg by the east one; a high seat with banners and lanterns on the back wall, blue and black banner tapestries between the posts, shields on the front wall; beds, a chest and a loom at the west end; barrels, chests and hay at the east end under a 4-deep loft (row 4) reached by a ladder on a post |
| Yard | lantern posts by the porch, shields on the wall between the props, firewood (spruce logs on their sides) along the back wall, a weapon rack, barrels and chests, a flower planter, a hide rack off the west gable, a woodpile and chopping block by the east gable |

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

- **Feasting tables in line with the fire, off both its ends.** The
  user marked them on the plan on the fire's centre line, running the
  long way of the hall from each end of the kerb. The west table runs
  x 6 to 9: x 10 stays open, the side door's way in to the fire, and
  x 1 to 5 stay open in front of the west gable door and the beds and
  loom. The east table runs x 19 to 21: x 18 stays clear of the cauldron
  and x 22 is the way onto the ladder at x 23. Each is one block wide
  with a stool on both sides (z 4 and z 6); the walk round them is z 3
  and z 7, inside the roof posts, so both gable doors stay reachable.
  The tops are oak, not dark oak: light scrubbed boards read against the
  spruce floor and the dark oak stools. The old 2-long slab tables before
  the high seat were too small to read and are gone.
- **Red nether brick stairs for the dragon tongues.** They were red
  terracotta stairs, a block neither Bedrock nor Java has. Red nether
  brick is the nearest real red stair; the painted boards stay red
  terracotta (full blocks exist).

## Open

All numbers; whether the benches should be raised plank platforms two blocks
deep; whether the loft should run the full width of the store end.
