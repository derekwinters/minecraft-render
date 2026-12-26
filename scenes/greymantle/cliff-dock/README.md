# Cliffside dock and boathouse

A standalone build, NOT part of the castle ward. It stands on a small cliff in
front of the castle, a little away from it. Built in the `greymantle` style of
the modular castle (roles, Canvas and parts from `scenes/greymantle/castlekit`,
nothing in that folder changed).

## Layout (x left to right along the cliff face seen from the water, y up, z into the cliff)

- z = 0 is the cliff-face plane, negative z is the water. The stairway descends toward +x.
- **Cliff**: water surface y=63, clifftop y=70 (7 high, USER), rock (stone, andesite,
  cobblestone) under 1 dirt + 1 grass row, face a few blocks recessed for texture.
- **Stairway**: cut into the face as an open notch, 2 wide (z 1..2) with a stone-brick
  wall parapet on the face line (z 0). Descends along the face from x=11 to the dock:
  flight 1 (2 stairs, y 69..68), landing 1 (x 13..14, top y=68), flight 2 (y 67..66),
  landing 2 (x 17..18, top y=66), flight 3 (y 65..64), then 2 blocks of deck inside a
  3-high tunnel mouth under a rock roof (x 21..22) that opens onto the walkway.
  Rise 6 (clifftop 70 to deck 64). Lantern gateposts (cobble, stone brick, polished
  diorite, lantern) at the head, lanterns on the landing parapets and in the tunnel.
- **Dock** (spruce deck on spruce piles, deck blocks at y=63, walking level y=64):
  main walkway x 0..45, z -3..-1 (3 wide) along the cliff foot, fence rail on the
  water edge (gap under the hoist hook); **4 slips**, each a 3-wide channel x 26..28,
  31..33, 36..38, 41..43, between 5 finger piers 2 wide, 9 long (z -4..-12). Mooring
  posts at the finger tips (one lantern per finger) and cleats mid-finger. Boats
  (1 wide, 5 long block hulls: oak slabs, stair bow and stern, mast and lantern) in
  slips 1 and 3; slips 2 and 4 are empty. Boats are blocks, the library and
  the exporter have no boat entity.
- **Boathouse** on the clifftop at the stair head: footprint x 0..8, z 2..8 (9 x 7).
  Cobblestone course + 2 stone-brick rows (greymantle wall), 2 timber rows (spruce
  logs and planks, glass windows), deepslate-tile gable roof with the ridge along x
  (ridge y=79), timber gable ends. Door in the east gable wall (dark oak, faces the
  stair head, paved forecourt), 3-wide loading bay in the front wall facing the cliff
  edge. Hoist: spruce post in front of the bay wall at x=7, jib arm out over the edge
  to z=-4, brace, chain down to a hanging barrel over the walkway (crates on deck
  below). Inside: chests, crates, tie beam with a hanging lantern.
- **Context**: rock mass x -6..51, z 0..12, water z -16..-1 (3 deep) on a gravel bed,
  a few oak trees on the clifftop. All of it is also in the 3D export.

## Constants (all in `dock.py`, each tagged)

USER: `CLIFF_HEIGHT = 7`. Everything else is an ESTIMATE or COUNT (derived):

| Constant | Value | Source |
|---|---|---|
| CLIFF_HEIGHT | 7 | USER |
| WATER_SURFACE | 63 | ESTIMATE (parameter; the water's top face is y=63) |
| TOP (clifftop), RISE, SEABED, DECK_TOP, FOOT_X, SLIPS_X0, WALK_X1 | 70, 6, 59, 64, 21, 24, 45 | COUNT (derived) |
| SLIP_COUNT | 4 | ESTIMATE (proposal) |
| SLIP_WIDTH, FINGER_WIDTH, SLIP_LENGTH | 3, 2, 9 | ESTIMATE |
| WALK_W, WALK_X0 | 3, 0 | ESTIMATE |
| STAIR_WIDTH, HEAD_X, RUN_STAIRS, RUNS, LANDING_LEN | 2, 11, 2, 3, 2 | ESTIMATE |
| FOOT_LEN, FOOT_CLEAR | 2, 3 | ESTIMATE |
| BH_X0..BH_X1, BH_Z0..BH_Z1 | 0..8, 2..8 | ESTIMATE |
| STONE_ROWS, TIMBER_ROWS, DOOR_Z, BAY_X, HOIST_X, HOOK_Z | 3, 2, 5, 3..5, 7, -3 | ESTIMATE |
| BOAT_SLIPS, BOAT_LEN, PILE_EVERY, WATER_DEPTH, WATER_REACH, CLIFF_DEPTH, CLIFF_X0/X1, FACE_RECESS | (0, 2), 5, 3, 3, 16, 13, -6/51, 0.12 | ESTIMATE |

Open questions for the user: the real water level, which way the stair should
run (it descends toward +x here), slip count and size, and where on the real
cliff the boathouse goes.

## Renders

`python -m blockrender scenes/greymantle/cliff-dock/cliff_dock.py` writes `out/cliff_dock_*.png`:
front, iso_water, iso_land, plan_dock, plan_top, section_stair (cut along the
stairway at z=1), cutaway_boathouse.

## 3D export

`python scenes/greymantle/cliff-dock/export_dock.py [OUT_DIR] [X,Y,Z]` writes `cliff_dock.litematic`,
`cliff_dock_tile_*.nbt` (2 tiles, larger than 48 wide), `cliff_dock_viewer.html` and
`cliff_dock_placement.txt`. Design y is in-game y, default offset (0, 0, 0), so the
paste corner is X -6, Y 59, Z -16 (58 x 21 x 29). Set `WATER_SURFACE` to your sea
level or pass an offset. Verified with `python -m blockrender.export --info`:
12810 blocks in the litematic and in the two nbt tiles (10641 + 2169).

## Block counts (12810 total)

Terrain: stone 4418, water 2616, andesite 1331, cobblestone 972, gravel 928, dirt 728,
grass 652, oak leaves 260, oak log 23. Build: spruce planks 365, spruce log 217,
deepslate tile stairs 88, spruce fence 57, stone bricks 33 (+ 10 cracked, 3 mossy),
lanterns 19, smooth stone 13, stone-brick stairs 12, deepslate tiles 11, stone-brick
wall 10, barrels 9, chain 7, oak slab 6, glass pane 6, oak stairs 4, oak fence 4,
dark oak door 2, chests 2, polished diorite 2, chiseled stone bricks 1, spruce stairs 1.

## Ship options (design study, every ship number a proposal)

Original ship designs for the user to choose from, each moored at the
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

E and F answer Derek's feedback on A to D (Dec 2026): "something between C and D,
but not B. B is too tall and short. I do want a few levels though like B and D."
Both sit between C and D in length and beam, keep C's low freeboard and masts at
most 17 above the deck, and carry a main deck, a two-tier stern castle and a
forecastle (`test_ships.py` checks that).

**Derek's pick: G1 and G2.** Derek chose "F body, E sail", built two ways so he
can confirm which he meant. Both keep F's body (`caravel_body()` in `ships.py`:
hull, decks, castles, bowsprit). G2 keeps F's materials too; G1 swaps the
mangrove for dark oak (below). The tests check both block for block:

| Option | Rig | Masts (x at the berth) | Sails |
|---|---|---|---|
| G1, Caravel, single square sail (pirate flag) | E's single square rig | one mast at u 12 (x 9), 19 above the deck (top y 83) | a 9 x 15 pirate-flag sail (skull and crossbones, 84 black and 51 white wool) from 2 rows above the deck (y 67..81), at x 8 beside the hoist arm (x 7); black banner at the masthead |
| G2, Caravel, two square sails | F's masts | main at u 13 (x 8, 17 above the deck), fore at u 20 (x 1, 14 above) | red and white square sails, 7 wide: main rows 4..14 in the lateen's place, fore as F's |

**G1: dark oak and the pirate flag.** Derek has no mangrove yet and picked dark
oak ("4") from a study of hull woods, then the pirate-flag sail ("Dark oak and
pirate flag I like that design"). G1 has its own constants, passed to
`caravel_body()` (F and G2 keep mangrove and their sails):

- `G1_HULL = 'dark_oak_planks'` (hull and rudder), `G1_POST = 'dark_oak_log'` (castle corner posts);
- `G1_SAIL_PATTERN`: the sail picture, 15 strings of 9 characters (`#` white wool, `.` black wool,
  `G1_SAIL_INKS`), drawn by `pattern_sail()` in `ship_kit.py`. The design is original and
  left-right symmetric, so both faces of the one-block sail read the same;
- `G1_SAIL_BOTTOM = 2` (ESTIMATE, rows of headroom under the sail), `G1_MAST_H` (COUNT, 19:
  the sail, the yard and the banner), `G1_PENNANT = 'black_banner'` (added to the library palette).

`out/ship_options_g1_sail.png` shows the sail face-on from the bow.

G2's main sail is 7 wide, not 9: its mast stands at x 8, and a 9-wide sail
would reach z -4 and hit the hoist arm. Constants: `G1_MAST_U`, `G1_MAST_H`,
`G1_SAIL_PATTERN`, `G1_SAIL_INKS`, `G1_SAIL_BOTTOM`, `G1_SAIL_HW`, `G1_PENNANT`, `G1_HULL`, `G1_POST`, `G2_MAIN_SAIL`, `G2_MAIN_HW`.

**Materials.** Derek, on E and F: "It also needs to be different materials than
the dock so it doesn't blend in too much. The dock is spruce planks." The dock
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
with square sails, G1 in dark oak with the pirate flag).

### Renders

`python -m blockrender scenes/greymantle/cliff-dock/ship_options.py` writes
`out/ship_options_<a..f, g1, g2>_berth.png` (each option at the crane
berth, labelled), `out/ship_options_compare.png` (A to D side by side),
`out/ship_options_compare_cefd.png` (C, E, F and D side by side),
`out/ship_options_compare_g.png` (G1 and G2, with F and E for reference),
`out/ship_options_g1_sail.png` (G1's pirate-flag sail face-on),
`out/ship_options_lineup.png` (side elevations of every option at one scale, sterns
lined up, dashed waterlines) and `out/ship_options_lineup_plan.png` (deck plans
at one scale). The comparison sheet's unlabelled tiles go to `out/_ship_options/`.

### 3D export

`python scenes/greymantle/cliff-dock/export_ships.py [OUT_DIR] [X,Y,Z]` writes
`out/ship_options/<a..f, g1, g2>/ship_<k>.litematic`, `.nbt`, `_viewer.html` and
`_placement.txt`: the ship alone at its berth position, in the same
coordinates as the dock export, so with the default offset it pastes into
the dock at the crane berth (A 202, B 619, C 298, D 1180, E 574, F 782, G1 797, G2 804 blocks). The
schematics hold no air, so clear the water inside the hull after pasting.
