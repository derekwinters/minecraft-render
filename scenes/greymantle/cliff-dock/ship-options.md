# Ship options at the crane berth

A design study in the greymantle style: every ship number is a proposal.

Original ship designs to choose from, each moored at the
**crane berth**: the open water in front of the west walkway (x 0..22),
under the boathouse hoist at x=7 with its hanging barrel and the crates on
the walkway. The slips (3 wide) are too narrow for a real ship. Every ship
lies along the walkway, bow west (-x), its dock-side hull one block of water
off the walkway edge (z -5), with a gangway (plank or step) in the rail gap
under the hoist at x=7. Ships stay at x <= 22, one block clear of the first
finger pier.

| Option | Type | Length x beam | Draught | Masts (tallest above deck) | Character |
|---|---|---|---|---|---|
| A, Greywater cutter | single-mast sloop | 13 x 5 (+3 bowsprit) | 2 | 1 (12) | Small and quick: spruce hull, dark oak gunwale, oak deck, gaff mainsail and jib, tiller and stern lantern; deck level with the walkway |
| B, Harbour cog | broad cargo cog | 17 x 9 | 3 | 1 (16) | Tubby trader: dark oak hull, bluff bow, flat stern with rudder, stern castle and forecastle, red and white square sail, cargo hatch under the hoist |
| C, Oared longship | long, low, double-ended | 23 x 5 | 2 | 1 (12) | Curled stem and stern posts, a rising gunwale at both ends, shields along both sides, rowers' sea chests, blue and white striped sail, steering oar |
| D, Three-masted carrack | large three-master | 27 x 9 (+5 bowsprit) | 4 | 3 (23) | Flagship: two-tier stern castle with windows and lanterns, forecastle, gun ports in the wale, course and topsail on fore and main, fore-and-aft mizzen |
| E, Castled war galley | long, low galley with castles | 25 x 7 | 2 | 1 (15) | Near-black dark oak hull with a red terracotta strake, pale oak deck; main deck level with the walkway (y 64); two-tier stern castle (cabin walk y 67 with windows, quarterdeck y 70 with lanterns), forecastle y 67 with a curled stem post, dark and pale oak shields, oar ports, one big red and white square sail 9 wide |
| F, Two-masted caravel | sleek two-masted trader | 26 x 7 (+2 bowsprit) | 3 | 2 (17) | Red mangrove hull with a pale oak strake and dark hold ports just above the water, yellow oak deck; main deck y 65, two-tier aftcastle in pale oak framed with mangrove logs (cabin y 68 with windows, poop deck y 71 with lanterns), forecastle y 68; stripped oak masts, lateen main (oak stair yard) and a square foresail |

E and F answer the feedback on A to D: something between C and D (not B, which is
too tall and short), with a few levels like B and D. Both sit between C and D in length and beam, keep C's low freeboard and masts at
most 17 above the deck, and carry a main deck, a two-tier stern castle and a
forecastle (`test_ships.py` checks that).

**The chosen combination: G1 and G2.** F's body with E's sail, built two ways to
confirm which was meant. Both keep F's body (`caravel_body()` in `ships.py`:
hull, decks, castles, bowsprit). G2 keeps F's materials too; G1 swaps the
mangrove for dark oak (below). The tests check both block for block:

| Option | Rig | Masts (x at the berth) | Sails |
|---|---|---|---|
| G1, Caravel, single square sail (pirate flag) | E's single square rig | one mast at u 12 (x 9), 19 above the deck (top y 83) | a 9 x 15 pirate-flag sail (skull and crossbones, 84 black and 51 white wool) from 2 rows above the deck (y 67..81), at x 8 beside the hoist arm (x 7); black banner at the masthead |
| G2, Caravel, two square sails | F's masts | main at u 13 (x 8, 17 above the deck), fore at u 20 (x 1, 14 above) | red and white square sails, 7 wide: main rows 4..14 in the lateen's place, fore as F's |

**G1: dark oak and the pirate flag (the chosen ship).** With no mangrove on hand,
dark oak was chosen from a study of hull woods, then the pirate-flag sail. G1 has its own constants, passed to
`caravel_body()` (F and G2 keep mangrove and their sails):

- `G1_HULL = 'dark_oak_planks'` (hull and rudder), `G1_POST = 'dark_oak_log'` (castle corner posts);
- `G1_SAIL_PATTERN`: the sail picture, 15 strings of 9 characters (`#` white wool, `.` black wool,
  `G1_SAIL_INKS`), drawn by `pattern_sail()` in `ship_kit.py`. The design is original and
  left-right symmetric, so both faces of the one-block sail read the same;
- `G1_SAIL_BOTTOM = 2` (ESTIMATE, rows of headroom under the sail), `G1_MAST_H` (COUNT, 19:
  the sail, the yard and the banner), `G1_PENNANT = 'black_banner'` (added to the library palette).

`out/ship_options_g1_sail.png` shows the sail face-on from the bow.

**G1 decoration.** G1 is decorated inside and on deck. The decoration adds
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
G1's 3D files):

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

G2's main sail is 7 wide, not 9: its mast stands at x 8, and a 9-wide sail
would reach z -4 and hit the hoist arm. Constants: `G1_MAST_U`, `G1_MAST_H`,
`G1_SAIL_PATTERN`, `G1_SAIL_INKS`, `G1_SAIL_BOTTOM`, `G1_SAIL_HW`, `G1_PENNANT`, `G1_HULL`, `G1_POST`, `G2_MAIN_SAIL`, `G2_MAIN_HW`.

**Materials.** E and F had to differ in material from the dock, so they do not
blend into it. The dock
and boathouse use spruce planks, logs, fences and stairs (plus the dark oak
boathouse door), so E and F carry no spruce at all, and each has its own
palette (constants `E_HULL`, `E_WALE`, `E_DECK_WOOD`, `E_CASTLE_MATS`, `E_SPAR`,
`E_SAIL_COLORS` and the `F_` set in `ships.py`):

| Part | E, war galley | F, caravel |
|---|---|---|
| Hull | dark oak planks | mangrove planks |
| Strake (wale) | red terracotta, along the gunwale | pale oak planks, just above the water, with dark hold ports |
| Deck | pale oak planks | oak planks |
| Castle walls, corner posts | dark oak planks, dark oak logs | pale oak planks, mangrove logs |
| Castle floors, rails | pale oak planks, pale oak fence | oak planks, oak fence |
| Masts, yards | dark oak logs | stripped oak logs (oak stair lateen yard) |
| Doors, gangway | dark oak | oak |
| Sails, details | red and white stripes; dark and pale oak trapdoor shields | white; red banners |

Pale oak blocks need Minecraft Java 1.21.4 or later. A to D still use spruce
(A spruce hull and masts, B spruce strake, deck, rails and masts, C spruce hull
and deck, D spruce strake, deck, rails and masts); they were left as they are.

Constants are in `ships.py`, one block per option (`A_*`, `B_*`, `C_*`, `D_*`:
length, half-beam, draught, deck and gunwale rows, taper lengths, castle
extents, mast positions and heights, sail rows, stern x at the berth), all
ESTIMATE; the berth values are:

| Constant | Value | Source |
|---|---|---|
| BERTH_GAP | 1 (hull side at z -5) | ESTIMATE |
| SHIP_WATER_DEPTH, SHIP_SEABED | 6, 56 | ESTIMATE, COUNT |
| WEST_X | -14 | ESTIMATE |
| BERTH_X1 | 22 | COUNT (first finger pier x 24, minus 2) |
| GANGWAY_X | 7 | COUNT (= HOIST_X) |
| A/B/C/D/E/F/G1/G2 stern x | 13 / 14 / 17 / 22 / 21 / 21 / 21 / 21 | ESTIMATE (B's hatch and A's hold under the hoist; C's and E's sails beside the hoist arm, not under it; F's rudder at the berth end) |

The ship scenes change only their own copy of the dock: they deepen the
water from 3 to 6 blocks (Option D draws 4) and carry the cliff, water and
bed on west to x -14 so the bowsprits have water under them. `dock.py`
and the dock renders are unchanged; for the real build the berth needs at
least draught + 1 blocks of water. Ship hulls are blocks (the library has no
boat entity); square sails are wool sheets across the beam, fore-and-aft
sails wool in the centreline plane.

Code: `ship_kit.py` (hull, mast, sail and castle helpers in ship-local
coordinates, no dimensions), `ships.py` (constants and one builder per
option), `ship_options.py` (renders), `export_ships.py` (3D files),
`test_ships.py` (each ship fits the berth, floats clear of the bed and
touches no dock block; E and F sit between C and D; G1 and G2 are F's body
with square sails, G1 in dark oak with the pirate flag; G1's rooms match their
stated sizes and its decoration only adds blocks).

## Renders

`python -m blockrender scenes/greymantle/cliff-dock/ship_options.py` writes
`out/ship_options_<a..f, g1, g2>_berth.png` (each option at the crane
berth, labelled), `out/ship_options_compare.png` (A to D side by side),
`out/ship_options_compare_cefd.png` (C, E, F and D side by side),
`out/ship_options_compare_g.png` (G1 and G2, with F and E for reference),
`out/ship_options_g1_sail.png` (G1's pirate-flag sail face-on),
`out/ship_options_g1_lower_room.png` and `out/ship_options_g1_upper_room.png`
(G1's decorated rooms with the roof and near walls cut away),
`out/ship_options_g1_plan_lower.png` and `out/ship_options_g1_plan_upper.png`
(decorated plans at the two walking levels),
`out/ship_options_lineup.png` (side elevations of every option at one scale, sterns
lined up, dashed waterlines) and `out/ship_options_lineup_plan.png` (deck plans
at one scale). The comparison sheet's unlabelled tiles go to `out/_ship_options/`.

## 3D export

`python scenes/greymantle/cliff-dock/export_ships.py [OUT_DIR] [X,Y,Z]` writes
`out/ship_options/<a..f, g1, g2>/ship_<k>.litematic`, `.nbt`, `_viewer.html` and
`_placement.txt`: the ship alone at its berth position, in the same
coordinates as the dock export, so with the default offset it pastes into
the dock at the crane berth (A 202, B 619, C 298, D 1180, E 574, F 782, G1 846 with its decoration, G2 804 blocks), and
`out/ship_options/g1/ship_g1_decor_materials.txt` (G1's decoration materials by room). The
schematics hold no air, so clear the water inside the hull after pasting.
