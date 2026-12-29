# Ship at the crane berth

The cliff dock's ship in the greymantle style: a caravel moored at the
**crane berth**, the open water in front of the west walkway (x 0..22),
under the boathouse hoist at x=7 with its hanging barrel and the crates on
the walkway (the slips, 3 wide, are too narrow for a ship). It lies along the
walkway, bow west (-x), its dock-side hull one block of water off the walkway
edge (z -5), with a gangway in the rail gap under the hoist at x=7, and stays
at x <= 22, one block clear of the first finger pier. The user gave no ship
sizes: every ship number is an ESTIMATE unless tagged otherwise in `ships.py`.

## The ship

| Part | Value |
|---|---|
| Hull | 26 long x 7 beam (+2 bowsprit), draught 3; stern at x 21 (rudder at the berth end, x 22), bow at x -4 |
| Wood | dark oak planks (hull and rudder) and dark oak logs (castle corner posts); pale oak strake just above the water with dark hold ports; oak plank deck; pale oak castle walls, oak floors and oak fence rails; stripped oak mast, yard and bowsprit |
| Decks | main deck y 65; two-tier aftcastle (cabin walk y 68 with windows, quarterdeck y 71 with lanterns); forecastle y 68 |
| Mast | one mast at u 12 (x 9), 19 above the deck (top y 83), a black banner at the masthead |
| Sail | a 9 x 15 pirate-flag square sail (skull and crossbones, 84 black and 51 white wool) from 2 rows above the deck (y 67..81), at x 8 beside the hoist arm (x 7), not under it |

The body (hull, decks, castles, bowsprit) is `caravel_body()` in `ships.py`,
given the dark oak by `G1_HULL = 'dark_oak_planks'` and `G1_POST =
'dark_oak_log'`. The sail picture is `G1_SAIL_PATTERN`: 15 strings of 9
characters (`#` white wool, `.` black wool, `G1_SAIL_INKS`), drawn by
`pattern_sail()` in `ship_kit.py`. The design is original and left-right
symmetric, so both faces of the one-block sail read the same.
`G1_SAIL_BOTTOM = 2` (ESTIMATE, rows of headroom under the sail), `G1_MAST_H`
(COUNT, 19: the sail, the yard and the banner), `G1_PENNANT = 'black_banner'`.
Pale oak blocks need Minecraft Java 1.21.4 or later.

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

The constants are `G1_DECOR` (on or off), `G1_LOWER_DECOR`, `G1_UPPER_DECOR`,
`G1_DECK_DECOR` (one `(u, h, v, block, props)` entry per block) and
`G1_KEEP_CLEAR`, plus the room sizes `G1_LOWER_ROOM`, `G1_LOWER_ALCOVE`,
`G1_UPPER_ROOM` and `G1_UPPER_SIDE`. The tests check the room sizes against
the model. They also check that decoration only fills air inside the hull,
keeps the doors, gangway and centreline clear, and matches the materials list.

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

| Constant | Value | Source |
|---|---|---|
| BERTH_GAP | 1 (hull side at z -5) | ESTIMATE |
| SHIP_WATER_DEPTH, SHIP_SEABED | 6, 56 | ESTIMATE, COUNT |
| WEST_X | -14 | ESTIMATE |
| BERTH_X1 | 22 | COUNT (first finger pier x 24, minus 2) |
| GANGWAY_X | 7 | COUNT (= HOIST_X) |
| Stern x | 21 | ESTIMATE (the rudder at the berth end) |

The ship scenes change only their own copy of the dock: they deepen the
water from 3 to 6 blocks and carry the cliff, water and bed on west to x -14
so the bowsprit has water under it. `dock.py` and the dock renders are
unchanged; for the real build the berth needs at least draught + 1 blocks of
water. The hull is blocks (the library has no boat entity); the square sail
is a wool sheet across the beam.

Code: `ship_kit.py` (hull, mast, sail and castle helpers in ship-local
coordinates, no dimensions), `ships.py` (constants and the builders),
`ship_options.py` (renders), `export_ships.py` (3D files), `test_ships.py`
(the ship fits the berth, floats clear of the bed and touches no dock block;
its rooms match their stated sizes and its decoration only adds blocks).

## Renders

`python -m blockrender scenes/greymantle/cliff-dock/ship_options.py --current`
writes `out/ship_options_g1_berth.png` (the ship at the crane berth,
labelled), `out/ship_options_g1_sail.png` (the pirate-flag sail face-on),
`out/ship_options_g1_lower_room.png` and `out/ship_options_g1_upper_room.png`
(the decorated rooms with the roof and near walls cut away) and
`out/ship_options_g1_plan_lower.png` and `out/ship_options_g1_plan_upper.png`
(decorated plans at the two walking levels).

## 3D export

`python scenes/greymantle/cliff-dock/export_ships.py --current [OUT_DIR] [X,Y,Z]`
writes `out/ship_options/g1/ship_g1.litematic`, `.nbt`, `_viewer.html` and
`_placement.txt`: the ship alone at its berth position (846 blocks with its
decoration), in the same coordinates as the dock export, so with the default
offset it pastes into the dock at the crane berth, and
`out/ship_options/g1/ship_g1_decor_materials.txt` (the decoration materials by
room). The schematic holds no air, so clear the water inside the hull after
pasting.
