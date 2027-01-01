# Village concept

All the Frosthaven modules together: a layout proposal, every position an
ESTIMATE (the constants at the top of `village.py`; every building's sizes are
in its Mason file). `village.py` stamps the modules' Mason files
(`blockrender/mason/stamp.py`): the longhouse, the porch and annex dwellings,
the smithy, the enchanting house, the farm, the granary, the animal pens, the jetty and
longship, and the palisade with its gate, watchtower and ladders
(`palisade/palisade_ring.mason.yaml`), then dresses the
ground between them with the Norse builders (`blockrender/mason/norse_kit.py`).
Its own frame is the builders' (the yard row at y = 0, each file one row up).
Front (-z) is the water side.

- **Palisade**: a ring 81 across, centred on the longhouse, with its
  fighting walk, drawn out 62 east into a D (`extended 62 east, corners
  rounded 12`, `RING_EAST`): the ring's west half, then straight runs along
  z -40 and z 39 to an east wall at x 102, its two corners rounded. The
  **gate** faces the water, a **watchtower** just inside it on the west; the
  wall is closed but for the gate. The ground is drawn out to x 112
  (`GROUND_EAST`).
- **The farmstead** in the new eastern ground, all of it inside the wall
  (every position an ESTIMATE):
  - a **farmstead lane**, 2 wide on z 3 and 4, runs east from the hall's
    east side lane (x 18) to x 84, between the porch dwelling's woodpile
    and the store-wing dwelling's kitchen garden, lantern posts along it;
  - the **farm** (fenced 25 x 40) south of the lane, turned half round so
    its gate (x 48 to 50) opens onto the lane, the beds nearest it and the
    field barn at the far, south end (fence x 38 to 62, z -37 to 2);
  - the **animal pens** beside it to the east, turned half round too, the
    entrance between their lantern poles onto the lane at x 79 to 81 and
    the feed byre at the south end (fences x 66 to 96, z -24 to 2);
  - the **granary and its store house** north of the lane, facing it across
    their fish-rack yard, opposite the farm's gate (granary x 46 to 56 from
    z 18, its steps x 43 to 45; store house x 64 to 76); the yard's two
    paths (x 41 to 43 and 64 to 66) run down to the lane.
  The five spruces that stood east of the old ring are now inside the wall,
  so they moved out along its north wall and east end.
- **Longhouse** at the centre, its side door toward the gate; a lane runs round
  it and a 4-wide path runs from the gate to the door.
- **Four dwellings**, two beside the hall toward the gate and two behind it,
  doors toward the middle (the western two stamped mirrored), each with its
  kitchen garden and woodpile; the two toward the gate have porches, the two
  behind the hall store wings. The porch dwellings stand 2 out from the
  hall's side lanes (gables at x -23 and 23), so the lanes pass their porches
  instead of running through them.
- **Enchanting house** at the head of the village (`ENCHANTING_AT`, hall
  x -6 to 6, front wall z 22): behind the longhouse on the gate's axis, its
  door at x 0 facing the hall, its back to the woods and the far palisade,
  the quietest ground inside the ring; its rune stones round the amethyst
  seeing stone in the north-east corner of its lot (x 9 to 13, z 24 to 28).
  The lot comes whole but for its front-right spruce, which would stand in
  the store-wing dwelling's roof (`ENCHANTING_DROP`).
- **Smithy** by the gate on the east, downwind of the houses.
- A **meeting place** by the hall door: a fire ring with log seats and lanterns.
- Hay and wood stores behind the hall, spruce woods outside the palisade.
- The main path from the gate is edged in gravel; ladders climb to the
  fighting walk either side of the gate. Behind the hall the path runs on up
  the axis from the back lane, between the hay and wood stores, to the
  enchanting house's porch, edged in gravel too. The store-wing dwellings'
  paths go straight down to the back lane, clear of their chopping blocks.
- A path from the gate down the beach to the **jetty**, the **longship** moored
  along its head; fish racks on the beach either side, barrels and chests at
  the jetty foot.

The 3D exports (viewer, Litematica, structure-block tiles) are placed with a
placeholder offset that puts the yard row (y = 0) at Y 64; the paste corner is
in `frosthaven_village_placement.txt`. No site has been chosen.

## Decisions

- **The palisade drawn out east round the farmstead** (Jan 2027). The user
  wanted the farm, the granary and the animal pens in the village, not
  outside the wall: "get rid of the wall or expand it". Expanding keeps the
  village's defence (the gate, the watchtower, the fighting walk), so the
  ring stays as it was on the west and the water side and is drawn out 62
  east into a D, past the smithy, the side downwind of the houses. The three
  need about 25 x 40, 43 x 24 and 37 x 30 with lanes between: side by side in
  two rows either side of one lane that is about 60 of new ground east of
  the ring (the first estimate, 45, was for the ground alone). The farm and
  the pens are turned half round so their gates open onto the lane and the
  barn and byre sit together at the far end, away from the houses; the
  granary faces the farm's gate across the lane. A straight east end with
  rounded corners keeps the whole width for the farm and pens, where a round
  or oval end would cut their corners off. No second gate: everything is
  reached from the water gate along the hall's lanes; a field gate in the
  east wall is an open option. tests/test_mason_frosthaven.py checks the wall
  is closed but for its gate, that the farm, the granary and the pens stand
  inside it, off the fighting walk and in nobody's way, and that their doors,
  the farm's gate, the pens' entrance and the granary's steps are on the
  paths from the gate.

- **The enchanting house behind the hall** (Dec 2026). The free ground west
  of the gate, across from the smithy, was too tight for the 13 x 9 hall with
  its porch, eaves and rune stones between the palisade curve, the watchtower
  and the porch dwelling's kitchen garden. The open ground behind the
  longhouse, between the two store-wing dwellings, takes the whole lot
  without moving the ring or any other building's site; a seer at the head
  of the village, furthest from the gate, suits the house. The porch
  dwellings moved 2 out so every path is clear (their porches stood across
  the hall's side lanes). tests/test_mason_frosthaven.py checks the house is
  inside the ring and overlaps nothing, that every door is reachable from the
  gate on open ground, and that the paths alone run from the gate to each
  door and up to the enchanting house's porch.

- **Stamped from the Mason files** (the switch to Mason, Dec 2026). The
  village has the same 27,659 blocks as when `village.py` called each
  module's Python `place()`; 98 of them differ, all by choice: the footing's
  mossy cobblestone and the planters' flowers are seeded from each file's own
  frame, so they no longer follow the village's coordinates, and each kind of
  dwelling is one file (one seed), so the two porch houses and the two
  store-wing houses are now exact copies (mirrored on the west).
