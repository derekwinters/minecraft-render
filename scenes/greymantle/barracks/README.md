# Barracks

A NEW MODULE (proposal) in the `greymantle` style: the garrison's quarters, a
standalone build on **two whole 16 x 16 plots side by side** (32 x 16, two
chunks; everything above grade on the usable 28 x 12 inside the 2-block gravel
lane, no seam inside). Built with the style's roles and Canvas from
`scenes/greymantle/castlekit` (nothing in that folder changed).

## Where it comes from

The barracks re-purposes the **stepped-terrace massing** of the terrace bank
concept (bank concept D). The user rejected that concept as a bank: "Those are
cool but don't look like banks. The strongbox could be an armory or something
though." The ward already has an armory and smithy (`armory_spec.py`,
`buildings/armory.json`) that make and store the weapons, so the summit block
became the garrison's own kit room, and the building the barracks the issue
asks for (quarters, bunks, the soldiers' own kit, a mess hall), complementing
the armory rather than duplicating it.

Kept from the terrace concept: the three tiers and their sizes, the battered
base, the two terraces at each end and their external stairs, the two inner
flights, the deepslate block on top with its iron bands and corner straps, and
the lever-locked iron door. Changed for a military read: every parapet is
**crenellated** (the bank had sloped coping), the barred windows are **arrow
slits** under andesite lintels, red **garrison banners** hang on the front, the
kit block and inside and stand on the terraces, and the block's lid is a
crenellated **watch platform** reached by a ladder. The trading counter,
villagers, display cases, bullion and beacon are gone.

The code is self-contained: `barracks_common.py` is a trimmed copy of the
terrace concept's `bank_common.py`, so nothing here imports from the bank.

## Files

| File | What it is |
|---|---|
| `barracks_common.py` | plot rules, the role palette, the kit-room door, box helpers, the walk and stair checks |
| `barracks_kit.py` | the constants (source-tagged) and `build()`; the walk routes |
| `barracks.py` | the eleven renders (below) |
| `export_barracks.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/barracks/` |
| `test_barracks.py` | plot fit, walk routes, stairs, ladder, crenellations, bunks and footlockers, kit room, mess hall and hearth, glow, export checks |

```
python -m blockrender scenes/greymantle/barracks/barracks.py
python -m blockrender scenes/greymantle/barracks/export_barracks.py
python -m unittest scenes/greymantle/barracks/test_barracks.py
```

Renders (`out/*.png`): `barracks_iso_front`, `barracks_iso_rear`,
`barracks_front` (elevation), `barracks_plan_ground`, `barracks_plan_bunks`,
`barracks_plan_kit`, `barracks_plan_watch`, `barracks_cutaway_ground`,
`barracks_cutaway_bunks`, `barracks_cutaway_kit` and `barracks_section`
(at x 16, looking west).

## Layout (plot frame: x east, y world Y, z south; the door faces north)

- **Massing**: battered deepslate-brick base x 2..29, z 2..13 (Y 93..94, a
  sloped course of stairs Y 95); tier 1 walls x 3..28, z 3..12 to Y 101 with a
  crenellated parapet Y 102..103; tier 2 x 7..24, z 4..12, Y 102..107, parapet
  Y 108..109; the kit block x 10..21, z 5..12, walls two thick Y 108..112, lid
  Y 113..114, watch parapet Y 115..116 (23 over the lane). The back is sheer.
- **Tier 1, the mess hall** (walking Y 94, 6 rows): the portal (diorite jambs,
  a red banner either side) opens on the **guard post** west of the door (an
  armour stand, the duty roster on a lectern, a barrel of arrows, a sword and a
  shield on the wall, a low stone-brick screen) and a **weapon rack** of item
  frames east of it. Two **long tables** (x 15..24 at z 6 and z 9, spruce top
  slabs) with dark-oak **benches** both sides, candles and bread and drink in
  frames. The **hearth** in the east end (x 27): two campfires on a
  polished-deepslate hearthstone between deepslate jambs under a hood, the
  flue up through the slab to a **chimney** on terrace 1. The **cook's
  corner** along the west wall: crafting table, two smokers, a cauldron,
  barrels. Firewood and stores by the hearth, red banners on the back wall,
  three lanterns. Flight A (8 treads) climbs along the back of the west end.
- **Tier 2, the bunks** (Y 102, 4 rows): the **sergeant's room** at the west
  end (blue bed with a chest at its foot, a desk with a map and orders in
  frames and a chair, the muster book on a lectern, bookshelves, a blue
  banner), a door to terrace 1 west, and a door east into the **bunk room**:
  **two rows of five red beds** (heads to the front and back walls), a
  **footlocker chest at the foot of each**, keepsakes in frames over the heads
  (a sword, a compass, a map, a bow ...), barrels, an armour stand and a banner
  in the gaps, an aisle down the middle (z 8), a door to terrace 1 east.
  Flight B climbs on a solid spine between the two rooms.
- **The summit, the kit room** (Y 108, 5 rows): flight B arrives in the
  **antechamber** (the kit register on a lectern); the **kit door** (two iron
  doors either side of an iron pier; the **lever** on the pier's antechamber
  face is the lock, a button inside lets you out) opens east into the **kit
  room**: three **armour stands** along the back wall with shields hung over
  them, a **weapon rack** of item frames on the front wall (swords, bows, an
  axe, a crossbow, a trident) over chests and a barrel of arrows, a
  **fletching table, grindstone and anvil** and a fourth armour stand at the
  east end. No windows: deepslate walls two thick, iron bands.
- **Terraces**: terrace 1 (Y 102, x 4..6 and 25..27) is the **drill ground**:
  hay-bale archery butts with an arrow in a frame on the west, the chimney on
  the east, standing banners at the front corners. Terrace 2 (Y 108, x 8..9 and
  22..23) with standing banners. An external stair (6 treads) climbs each end
  of tier 2 from terrace 1 to terrace 2; a **ladder** on the kit block's east
  face (x 22, z 9) climbs from terrace 2 through a gap in the parapet to the
  **watch platform** on the lid (Y 115), with standing banners at its front.

Lights: 3 hall lanterns, 2 table candles, the 2 hearth campfires, 1 lantern in
the sergeant's room, 2 in the bunk room, 1 each in the antechamber and kit
room: 12, under the cap of 16 (the glow stays subtle).

## Sources and open estimates

- USER: the plot rules (16 x 16 plots, the 2-block lane, walking level Y 93,
  two plots side by side), the 2-thick slabs and the 4-row upper tier (style),
  the brief (issue: bunks with personal chests, armour stands and weapon racks,
  a mess hall with long tables, benches and a hearth, lived-in details).
- Carried from the terrace concept (ESTIMATE there): every tier, terrace,
  stair and wall size, the hall's 6 rows, the kit room's 5 rows, the bands.
- ESTIMATE: everything inside (table, bed, rack, stand and hearth positions),
  the slit, banner and ladder positions, the merlon pattern.
- No site is chosen: the 3D files are in the plot frame, paste corner = the
  west plot's north-west corner X, Y 92, Z. Item frames (36) and armour stands
  (6) are entities: place them by hand.
- Bells are left out: the library exports a bell hanging from a ceiling, and
  there is nothing above the guard post's or the watch platform's floor to hang
  one from.
