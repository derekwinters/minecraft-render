# Village concept

All the Frosthaven modules together: a layout proposal, every position an
ESTIMATE (the constants at the top of `village.py`; every building's sizes are
in its Mason file). `village.py` stamps the modules' Mason files
(`blockrender/mason/stamp.py`): the longhouse, the porch and annex dwellings,
the smithy, the enchanting house, the jetty and longship, and the ring palisade with its gate,
watchtower and ladders (`palisade/palisade_ring.mason.yaml`), then dresses the
ground between them with the Norse builders (`blockrender/mason/norse_kit.py`).
Its own frame is the builders' (the yard row at y = 0, each file one row up).
Front (-z) is the water side.

- **Palisade ring** 81 across, centred on the longhouse, with its fighting walk;
  the **gate** faces the water, a **watchtower** just inside it on the west.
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
- Hay and wood stores behind the hall, spruce woods outside the ring.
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
