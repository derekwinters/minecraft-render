# Ship at the crane berth

The cliff dock's ship in the greymantle style: a caravel moored at the
**crane berth**, the open water in front of the west walkway (x 0..22),
under the boathouse hoist at x=7 with its hanging barrel and the crates on
the walkway (the slips, 3 wide, are too narrow for a ship). It lies along the
walkway, bow west (-x), its dock-side hull one block of water off the walkway
edge (z -5), with a gangway in the rail gap under the hoist at x=7, and stays
at x <= 22, one block clear of the first finger pier. The user gave no ship
sizes: every ship number is an ESTIMATE unless the file tags it USER.

## Files

Written in Mason, every block:

- `ship_g1.mason.yaml`: the ship alone, in the cliff dock's coordinates
  (in-game x -14..51, Y from 63, z -16..12), as the `ship:` kind with its
  `ship castle:` tiers, `ship doors:`, `hold ports:`, `bowsprit:`, `stern
  lanterns:`, `rudder:`, `gangway:`, `mast:`, `pattern sail:`, `pennant:`
  and its decoration as three labelled `ship things:` groups. Places along
  the ship: *u* from the stern, *h* up from the water, *v* across (+ the
  dock side).
- `ship_g1.mason.toml`: its pictures (the sail, the two rooms, the two
  plans), their file names (`ship_options_g1_*`) and its 3D files.
- `ship_g1_berth.variant.toml`: the ship moored at the dock, with
  `berth:` stamping `cliff_dock.mason.yaml` around it; only the berth
  picture.

The other ship options of the first study (A to G2) are not on the site
and went with the switch to Mason.

## The ship


| Part | Value |
|---|---|
| Hull | 26 long x 7 beam (+2 bowsprit), draught 3; stern at x 21 (rudder at the berth end, x 22), bow at x -4 |
| Wood | dark oak planks (hull and rudder) and dark oak logs (castle corner posts); pale oak strake just above the water with dark hold ports; oak plank deck; pale oak castle walls, oak floors and oak fence rails; stripped oak mast, yard and bowsprit |
| Decks | main deck y 65; two-tier aftcastle (cabin walk y 68 with windows, quarterdeck y 71 with lanterns); forecastle y 68 |
| Mast | one mast at u 12 (x 9), 19 above the deck (top y 83), a black banner at the masthead |
| Sail | a 9 x 15 pirate-flag square sail (skull and crossbones, 84 black and 51 white wool) from 2 rows above the deck (y 67..81), at x 8 beside the hoist arm (x 7), not under it |

The sail picture is the `pattern sail:` rows: 15 strings of 9 letters
(`w` white wool, `b` black wool), top row first. The design is original
and left-right symmetric, so both faces of the one-block sail read the
same. Pale oak blocks need Minecraft Java 1.21.4 or later.

## Decoration


The ship is decorated inside and on deck. The decoration adds
blocks to air cells only: no hull, wall, floor, roof, door or window changes, so
it fits a ship that is already built. The rooms in the model, with *deep*
along the ship and *wide* across it:

| Room | Model interior | Floor (walk) | Use |
|---|---|---|---|
| Lower room (aftcastle tier 1) | 4 deep x 5 wide (u 2..5, v -2..2), plus a 1 deep x 3 wide alcove at the stern end (u 1, v -1..1); 2 high | y 65 | captain's cabin |
| Upper room (poop cabin) | 2 deep x 3 wide (u 1..2, v -1..1); the forward row (u 2) also has one cell each side (v -2 and +2); 2 high | y 68 | navigation room |

- **Lower room, the captain's cabin:**
  - a red bed across the stern alcove, under the stern windows, and a treasure chest beside it;
  - a two-slab dark oak chart table with candles, a lantern hanging over it, and two oak-stair chairs;
  - a lectern (the captain's log) and two bookshelves, one with a lantern on top;
  - two barrels and a chest along the dock side;
  - a blue carpet runner from the door.
- **Upper room, the navigation room:**
  - a cartography table with a candle under the stern windows, a chest and a barrel;
  - a lectern and a carpet;
  - barrels in the two side cells, one with a lantern on top. These cells are in the model only; skip them if the room is 3 wide all the way.
- **Decks:**
  - cargo barrels and chests on the main deck by the cabin door;
  - two anvils as stand-ins for deck guns, pointing outboard;
  - a barrel and a chest by the forecastle, and lanterns on the bulwark top;
  - two barrels in the forecastle;
  - a helm on the quarterdeck: an oak fence post with an open dark oak trapdoor as the wheel;
  - a ship's bell on the forecastle roof.

The door cells and the cell inside each door stay clear, as do the gangway and
the deck centreline (v -1..1). Blue carpet is the one exception: you can walk on
it. The model has no stair or ladder up to the quarterdeck or the forecastle
roof, so the helm and the bell need whatever way up the real ship has.

Decoration materials (49 items; also in `ship_g1_decor_materials.txt` next to
the ship's 3D files):

| Item | Count | | Item | Count |
|---|---|---|---|---|
| barrel | 12 | | bookshelf | 2 |
| lantern | 7 | | dark oak slab | 2 |
| chest | 6 | | lectern | 2 |
| blue carpet | 6 | | oak stairs | 2 |
| candle | 3 | | bell | 1 |
| anvil | 2 | | cartography table | 1 |
| red bed | 1 | | dark oak trapdoor | 1 |
| oak fence | 1 | | | |

## Berth

| Value | | Source |
|---|---|---|
| Hull side at z -5, one block of water off the walkway | `stern at: {x: 21, z: -8}` | ESTIMATE |
| Water 6 deep (seabed Y 56) in the berth view | `berth: ..., water 6 deep` | ESTIMATE |
| Cliff and water run on west to x -14 | `west to -14` | ESTIMATE |
| Stern x 21 (the rudder at x 22, the first finger pier at x 24) | | COUNT |
| Gangway at x 7 (the hoist) | `gangway: {at: 14}` | COUNT |

The berth view changes only its own copy of the dock: it deepens the
water from 3 to 6 blocks, carries the dock's piles down, and runs the
cliff, water and bed on west to x -14 so the bowsprit has water under it.
The dock's own file and renders are unchanged; for the real build the
berth needs at least draught + 1 blocks of water. The hull is blocks (the
library has no boat entity); the square sail is a wool sheet across the
beam.

## Renders

`python -m blockrender.mason build scenes/greymantle/cliff-dock/ship_g1.mason.yaml`
writes `out/ship_options_g1_plan_lower.png` and `out/ship_options_g1_plan_upper.png`
(decorated plans at the two walking levels); the sidecar keeps the sail
face-on and the two rooms cut open (`[cuts.sail]`, `[cuts.lower_room]`,
`[cuts.upper_room]`) but does not draw them, as the site publishes a
module's 3D views, front elevation and floor plans. Building
`ship_g1_berth.variant.toml` writes `out/ship_options_g1_berth.png` (the
ship at the crane berth, labelled).

## 3D export

The ship's build writes `out/ship_options/g1/ship_g1.litematic`, `.nbt`,
`_viewer.html` and `_placement.txt`: the ship alone at its berth position
(846 blocks with its decoration), in the same coordinates as the dock
export, so with the default offset it pastes into the dock at the crane
berth, and `out/ship_options/g1/ship_g1_decor_materials.txt` (the
decoration materials by room). The schematic holds no air, so clear the
water inside the hull after pasting.
