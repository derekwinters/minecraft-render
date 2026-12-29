# Cliffside dock and boathouse

A standalone build, NOT part of the castle ward. It stands on a small cliff in
front of the castle, a little away from it, in the greymantle style.

It is written in Mason: `cliff_dock.mason.yaml` builds every block of it, the
cliff, water and trees included, with the `cliff dock:` kind and its words
(`cliff stair:`, `dock walk:`, `dock slips:`, `boathouse:`, `hoist:`, `trees:`,
and `lettering:` for the variant; see `docs/tools/mason.md`). Its sidecar
`cliff_dock.mason.toml` names the seven pictures and the 3D files:

    python -m blockrender.mason build scenes/greymantle/cliff-dock/cliff_dock.mason.yaml

The file's site is 58 x 29 blocks: its x is in-game x + 6, its y in-game y - 70
(the clifftop's walking level at y 0), its z in-game z + 16 (the cliff face at
z 16). The places below are in-game, as the 3D files place them.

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
  below). Inside: chests, barrels, a tie beam with a hanging lantern.
- **Context**: rock mass x -6..51, z 0..12, water z -16..-1 (3 deep) on a gravel bed,
  a few oak trees on the clifftop. All of it is also in the 3D export.

## Sizes

USER: the cliff 7 high over the water. Everything else is an ESTIMATE or follows
from other sizes (each on its line of `cliff_dock.mason.yaml`): water 3 deep and
16 in front of the face, the land 13 behind it; the stair 2 wide in 3 flights of
2 with landings 2 long, its foot tunnel 2 long and 3 clear; the walkway 3 wide;
4 slips 3 wide between fingers 2 wide, 9 long, boats in slips 1 and 3; the
boathouse 9 x 7 with 3 stone rows and 2 timber rows, its door 3 back from its
front, the loading bay 3 wide; the hoist's hook 3 out from the face.

Open questions: the real water level, which way the stair should
run (it descends toward +x here), slip count and size, and where on the real
cliff the boathouse goes.

## Pictures

`out/cliff_dock_*.png`: front, iso_water, iso_land, plan_dock, plan_top,
section_stair (cut along the stairway through the tread row), cutaway_boathouse.

## Variant: Järngård lettering

`cliff_dock_lettering.mason.yaml` (pictures `out/cliff_dock_lettering_*.png`:
front, iso, closeup) is the module's file with the cliff 7 longer and a
`lettering:` line: the word JÄRNGÅRD (USER) set in block capitals on the cliff
face (3- and 4-wide glyphs, 1-block gaps).

- **Where**: the clear face east of the foot tunnel, x 23..58, y 64..69 (36 x 6: the
  rows above the deck blocks up to the old grass row). Only 29 columns were clear up to
  the old cliff end at x=51 and the word is 32 wide, so the variant runs the cliff
  to x 58, `65 long` (ESTIMATE; the user calls the real wall "really large").
  The word sits at x 25..56, 2 blocks clear each side.
- **Letters**: 4 high (y 64..67), polished blackstone, **inlaid flush** (they replace the
  face blocks at z = 0). Proud letters at z = -1 would stand on the walkway deck.
  Behind them the face is made a flat stone panel: recesses filled, no andesite or
  cobblestone mottling, and the dirt and grass rows at z = 0 dressed in stone, so the
  dark letters and diacritics read on light grey.
- **Diacritics**: two rows above the capitals. Ä: two dots in the top row (y=69) over an
  empty row. Å: a 3 x 3 diamond ring whose bottom block is the A's apex (y 67..69), so
  it shows a hole and is not mistaken for a dot.
- **Trade-offs**: a 7-high cliff leaves 6 face rows above the deck, and capitals plus
  diacritics need all 6, so there is no margin above or below: the caps stand on the
  deck walking level and the marks fill the top row. From the water the finger-pier
  mooring posts and lanterns stand in front of the lower letters; the close-up leaves
  the fingers out.

## 3D files

`out/cliff_dock/`: `cliff_dock.litematic`, `cliff_dock_tile_*.nbt` (2 tiles, larger
than 48 wide), `cliff_dock_viewer.html` and `cliff_dock_placement.txt`: the
paste corner at X -6, Y 59, Z -16, the water's surface at Y 63. 12810 blocks.

## dock.py

`dock.py` is not this module's: it stays only because the ship module beside it
(below) builds the dock around its ship through it.

## The ship at the crane berth

The ship moored at the crane berth (under the boathouse hoist), G1 of the ship
study, is a separate module, *Ship at the crane berth*, with its own page, notes
(`ship-options.md`) and 3D files (`ships.py`, `ship_kit.py`, `ship_options.py
--current`, `export_ships.py --current`, `test_ships.py`). It is still Python.
