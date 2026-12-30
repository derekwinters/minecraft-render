# Village concept

All the Frosthaven modules together: a layout proposal, every position an
ESTIMATE (the constants at the top of `village.py`; every building's sizes are
in its Mason file). `village.py` stamps the modules' Mason files
(`blockrender/mason/stamp.py`): the longhouse, the porch and annex dwellings,
the smithy, the jetty and longship, and the ring palisade with its gate,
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
  behind the hall store wings.
- **Smithy** by the gate on the east, downwind of the houses.
- A **meeting place** by the hall door: a fire ring with log seats and lanterns.
- Hay and wood stores behind the hall, spruce woods outside the ring.
- The main path from the gate is edged in gravel; ladders climb to the
  fighting walk either side of the gate.
- A path from the gate down the beach to the **jetty**, the **longship** moored
  along its head; fish racks on the beach either side, barrels and chests at
  the jetty foot.

The 3D exports (viewer, Litematica, structure-block tiles) are placed with a
placeholder offset that puts the yard row (y = 0) at Y 64; the paste corner is
in `frosthaven_village_placement.txt`. No site has been chosen.

## Decisions

- **Stamped from the Mason files** (the switch to Mason, Dec 2026). The
  village has the same 27,659 blocks as when `village.py` called each
  module's Python `place()`; 98 of them differ, all by choice: the footing's
  mossy cobblestone and the planters' flowers are seeded from each file's own
  frame, so they no longer follow the village's coordinates, and each kind of
  dwelling is one file (one seed), so the two porch houses and the two
  store-wing houses are now exact copies (mirrored on the west).
