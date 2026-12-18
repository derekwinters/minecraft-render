# Bank

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward, in **four concepts** to choose between:

- the **small bank** on **one 16 x 16 plot** (one chunk), everything above
  grade on the usable 12 x 12 inside the 2-block gravel lane border;
- the **large bank** on **two whole plots side by side** (32 x 16, two chunks),
  everything above grade on the usable 28 x 12, no seam inside: "a big
  imposing structure. Strong looking. Greymantle style but with extra strength
  and more tall, rectangular style. Pillars and towers" (USER);
- concept C, the **rotunda bank**, on **one plot**: a round building with no
  towers, a plinth storey, a drum and a corbelled upper drum under a stepped
  dome, every floor carried on a central pier;
- concept D, the **terrace bank**, on **two plots side by side** (32 x 16):
  a stepped pyramid with no towers or colonnade, two tiers with roof
  terraces and an iron-banded strongbox on top.

Concepts C and D were asked for before choosing between the first two: "I
don't want to accept them without seeing two other concepts first" (USER).
A first pair (a tower bank and a courtyard bank) was dropped as "too close to
the previous designs" (USER): square crenellated towers, boxy keeps and
colonnades again. The rotunda and the terrace bank avoid all three: one is
round and domed, the other a stepped mass with flat terraces, and neither
has a tower, a merlon or a column.

All four follow the brief "high value items in some type of secure vault maybe
higher up. Lesser valuables and storage below it" (USER): the **banking hall**
with a villager **trading desk** and display cases on the ground floor, the
**storage** and the **counting room** on the first floor, and the **vault**
on the floor above that, behind a **redstone-locked vault door**. The large
bank adds an attic **strongroom** over the vault for the most precious things
(the beacon, elytra, totems, nether stars). The rotunda and the terrace bank
have three floors each: the hall, then storage and counting room, then the
vault in the windowless top (the upper drum, the strongbox).

`bank_compared.png` shows all four side by side at the same scale (A small,
C rotunda, B large, D terrace). Apart
from the plot rules and the brief, **every size is an ESTIMATE** (the tagged
constants at the top of each kit). Built with the style's roles (the **light**
colourway: polished-diorite columns and vault frame, deepslate-brick plinth and
bands), Canvas and parts from `scenes/greymantle/castlekit`; nothing in that
folder changed.

## Files

| File | What it is |
|---|---|
| `bank_common.py` | the constants all four share (plot rules, podium, headroom, light cap), the bank's role palette, the vault-door builder, item frames, the walk and stair checks, the box helpers |
| `bank_small_kit.py` | the small bank: its constants and `build()` |
| `bank_large_kit.py` | the large bank: its constants and `build()` |
| `bank_rotunda_kit.py` | concept C, the rotunda bank: its constants and `build()` |
| `bank_terrace_kit.py` | concept D, the terrace bank: its constants and `build()` |
| `bank.py` | the 22 renders of the small and large banks (below) |
| `bank_concepts.py` | the 20 renders of the rotunda and terrace banks and the four-bank comparison |
| `export_bank.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note for each bank, in `out/bank/bank_small/`, `bank_large/`, `bank_rotunda/` and `bank_terrace/` |
| `test_bank.py` | for all four: everything above grade on the usable area, the lane clear, the walk routes, the stair treads and headroom, the vault door and its lock, the vault on the top floor above the storage, the villager tellers beside their job blocks and held in, the glow, the export; A and B unchanged block for block; the rotunda round, symmetric, its dome only narrowing and its pier carrying every floor; the terrace bank stepping in at every tier, both terraces reachable at both ends, the strongbox walls two thick |

```
python -m blockrender scenes/greymantle/bank/bank.py
python -m blockrender scenes/greymantle/bank/bank_concepts.py
python scenes/greymantle/bank/export_bank.py [OUT_DIR]
python -m unittest scenes/greymantle/bank/test_bank.py
```

Renders, all `out/*.png`; every one notes the footprint:

- small: `bank_small_iso_front` (the hero view), `bank_small_iso_rear`,
  `bank_small_front` (elevation), `bank_small_plan_ground`, `_plan_first`,
  `_plan_vault`, `bank_small_cutaway_ground`, `_cutaway_first`,
  `_cutaway_vault`, `bank_small_section` (at x 8 through the vault stack);
- large: `bank_large_iso_front`, `bank_large_iso_rear`, `bank_large_front`,
  `bank_large_plan_ground`, `_plan_first`, `_plan_vault`, `_plan_strongroom`,
  `bank_large_cutaway_ground`, `_cutaway_first`, `_cutaway_vault`,
  `_cutaway_strongroom`, `bank_large_section` (at z 8 through the vault
  stack);
- rotunda: `bank_rotunda_iso_front`, `bank_rotunda_iso_rear`,
  `bank_rotunda_front`, `bank_rotunda_plan_ground`, `_plan_first`,
  `_plan_vault`, `bank_rotunda_cutaway_ground`, `_cutaway_first`,
  `_cutaway_vault`, `bank_rotunda_section` (at z 8 through the pier, the
  vault door and the beacon);
- terrace: `bank_terrace_iso_front`, `bank_terrace_iso_rear`,
  `bank_terrace_front`, `bank_terrace_plan_ground`, `_plan_first`,
  `_plan_vault`, `bank_terrace_cutaway_ground`, `_cutaway_first`,
  `_cutaway_vault`, `bank_terrace_section` (at x 14 through the vault door
  and the three tiers);
- `bank_compared`, all four at the same scale (A, C, B, D).

## Layout (the plot frame)

x runs left to right along the front (east in game), y up (world Y), z into
the plot (south in game). The small bank's plot is x, z 0..15; the large
bank's two plots are x 0..31, z 0..15 (the second plot is x 16..31). The lane
border is the outer 2 blocks (gravel), the pad Y 92, the walking level Y 93.
All four banks stand a step up from the lane: the ground floor is Y 94. The
doors face north onto the front lane. The rotunda's plot is x, z 0..15, the
terrace bank's two plots x 0..31, z 0..15, like the large bank's.

### Small bank (one plot)

A tall square stone block, 10 x 10 (walls x 3..12, z 3..12), on a
deepslate-brick plinth, with a **3 x 3 tower on every corner** standing proud
of both faces and rising past the parapet to crenellated tops (masonry to
Y 116, merlons Y 117, 25 blocks over the lane). Between the front towers two
polished-diorite **columns** two storeys tall carry an entablature over the
steps. Barred windows, deepslate bands at each floor.

| Floor | Y | What is there |
|---|---|---|
| Ground: banking hall | 94 | the door between the columns; the **trading desk** on the west side: a stone screen with two teller windows, a villager behind each beside its job block (a librarian's lectern for enchanted books, a toolsmith's smithing table for diamond tools); what each sells is in an item frame on its counter; **display cases** (item frames on plinths) on the east side; a straight stair of 6 treads along the back wall |
| First: storage and counting room | 100 | **lesser valuables**: chests with barrels on them along the front wall (iron, gold, lapis, redstone, food, arrows, labelled in frames), shulker boxes and barrels along the east wall; the **counting room** table with coins (gold and emeralds in frames), chairs and the ledger; the second flight of 6 treads, the other way |
| Top: the vault | 106 | an antechamber at the stair head, then a deepslate-brick wall with the **vault door**; behind it, over the portico, the **vault**: gold, diamond, emerald and netherite blocks and ancient debris two high along the front wall, shulker boxes and an ender chest, a beacon on an iron block, elytra, a totem, a nether star and enchanted books in frames; no windows |
| Roof | 112 | flat, coped parapet; the towers rise 5 more |

### Large bank (two plots side by side)

A long, tall stone block (walls x 3..28, z 4..12) on a deepslate-brick plinth,
with a **5 x 5 tower on every corner** rising to crenellated tops (masonry to
Y 124, merlons Y 125, 33 blocks over the lane), a **colonnade of six
polished-diorite columns** two storeys tall across the front under an
entablature, buttresses on the back, and a raised **attic block** in the
middle (to Y 121) holding the strongroom.

| Floor | Y | What is there |
|---|---|---|
| Ground: banking hall | 94 | a tall hall 18 x 7 (six rows high) behind the colonnade; along its back the **trading desk**: a screen with **six teller windows**, a villager behind each beside its job block (librarian, armourer, toolsmith, weaponsmith, cleric, cartographer: the emerald trades), what each sells in a frame on its counter, emeralds on the screen in the middle; **display cases** under the front windows; the **spiral stair** in the back-west tower round a newel, stopping at each floor |
| First: counting room and storage | 102 | the **counting room** in the west behind a wall and door (table with coins, chairs, ledger, shelves); the **storage**: rows of chests with barrels and frame labels along the front and back walls, a chest island in the middle; barrels and shulker boxes in the three other tower rooms |
| Second: the vault | 108 | the antechamber at the spiral head and the **guard room** (front-west tower: armour stand, chest); a **2-thick deepslate-brick vault wall** with the **vault door** in a recess; the **vault** (x 11..24): bullion along the front wall (gold, diamond, emerald, iron blocks with frames over them), a display-case island of item frames, chests, an ender chest; shulker boxes in the front-east tower, **netherite and ancient debris** in the back-east tower |
| Attic: the strongroom | 114 | reached only up a 6-tread stair **inside the vault**: the **beacon** on a 3 x 3 base of iron, gold, diamond, emerald and netherite blocks; elytra, totems, nether stars and enchanted books in frames; an armour stand with elytra; chests and an ender chest |

### Rotunda bank (concept C, one plot)

A **round** building centred on the plot (every circle on x, z 8, a block
corner, so it is symmetric both ways), with no towers and no merlons. From
the ground up:

- the **plinth storey**, deepslate bricks, **12 across** (the whole usable
  12 x 12 but its corners, which stay grass), Y 93..99, a polished-andesite
  band, barred slits and a **deep portal** on the front axis: diorite jambs,
  a step up at Y 93, the double door one in;
- a sloped **weathering** (stone-brick stairs) at Y 100, where the wall steps
  in, and a polished-diorite **string course** at Y 101;
- the **drum**, stone bricks, **10 across**, Y 100..106, lit by **eight tall
  barred slits** (Y 102..105);
- a **corbel table** at Y 106 (upside-down stairs) carrying the **upper
  drum**, **12 across** again, Y 107..113: the vault, windowless, with
  deepslate bands and **blind slits** (deepslate panels) over the real ones;
- a **stepped dome** of deepslate tiles, rings 12, 10, 10, 8, 6, 4, 2 (Y
  114..120), a stair on every step, and a polished-diorite **cap** at Y 121:
  28 blocks over the lane.

A **2 x 2 pier** in the middle (x, z 7..8) runs from Y 93 to Y 107 and
carries every floor. Two **curved flights** climb round the inside of the
wall: flight A (8 treads) round the back from the hall to the ring floor,
flight B (6 treads) up the west side to the vault floor.

| Floor | Y | What is there |
|---|---|---|
| Hall: the round banking hall | 94 | six rows high; a **ring walk** round a **circular counter** 6 across round the pier; in it **four villager tellers**, one to each side, each beside its job block behind a teller window and the lintel rail: north a librarian (lectern, enchanted books), east a toolsmith (smithing table, diamond tools), south a cartographer (cartography table, maps and compasses), west a weaponsmith (grindstone, swords), what each sells in a frame on its counter; **display cases** in the ring (diamond, emerald, gold, a book); flight A starts behind the east teller |
| Ring floor: counting room and storage | 102 | the **counting room** at the front: the table with gold and emeralds in frames, chairs, the ledger lectern, shelves; the **storage** round the pier: chests under barrels with frame labels along the east wall and the stairwell rail, shulker boxes; flight B on the west side |
| Upper drum: the vault | 108 | five rows high, no windows; the **antechamber** at the head of flight B (west), then a deepslate-brick **cross wall** at x 6 with the **vault door** (pier at x 6, z 8, the lever on the antechamber side); the **vault** east of it, its curved wall lined two thick: gold, diamond, emerald and iron blocks two high round the wall, netherite and ancient debris, shulker boxes and an ender chest, chests, the **beacon** on a 3 x 3 base, a display case with a nether star, elytra and a totem in frames |
| Dome | 114 | solid over the vault's ceiling slab (Y 113): no way in from above |

The trade-off: one chunk and a striking silhouette, the vault two floors up
behind one door with no windows and the dome over it; but a circle 12 across
is small inside, so the hall is a ring 1 to 2 wide round the counter and the
storage is about the small bank's.

### Terrace bank (concept D, two plots side by side)

A **stepped pyramid** on 32 x 16 (usable x 2..29, z 2..13), with no towers,
no colonnade and no merlons. The front steps back at every tier; the back
rises sheer (12 blocks of depth leave room for only one setback at the
front), so the **terraces** sit at the ends.

- a **battered base** of deepslate bricks round the whole footprint (Y
  93..94, a sloped course of deepslate-brick stairs at Y 95);
- **tier 1** (walls x 3..28, z 3..12, 26 x 10) to Y 101, a parapet Y 102..103
  with sloped coping; the portal in the middle of the front, between
  polished-diorite jambs standing on the base; barred hall windows;
- **tier 2** (walls x 7..24, z 4..12, 18 x 9) to Y 107, parapet Y 108..109:
  **terrace 1** is tier 1's roof at each end (x 4..6 and 25..27);
- the **strongbox** (x 10..21, z 5..12, 12 x 8) on top: deepslate-brick walls
  **two thick**, iron-block **bands** at Y 109 and 112, corner straps and an
  iron **lock plate** on the front, a deepslate-tile **lid** Y 113..114 with a
  chamfered rim at Y 115: 22 blocks over the lane. **Terrace 2** is tier 2's
  roof either side of it (x 8..9 and 22..23).

| Floor | Y | What is there |
|---|---|---|
| Tier 1: the trading hall | 94 | 24 x 8, six rows high; the **long counter** (x 14..26) across the back: **four villager tellers**, each beside its job block behind a teller window and the lintel rail: a librarian (lectern, books), a toolsmith (smithing table, diamond tools), an armourer (blast furnace, armour), a cleric (brewing stand, potions), what each sells in a frame on its counter; **display cases** along the front wall (diamond, emerald, gold, a book, a totem, netherite); **flight A** (8 treads) along the back wall, west of the counter |
| Tier 2: counting room and storage | 102 | the **counting room** in the west (table with coins in frames, chairs, the ledger, shelves), a door east into the **storage**: chests under barrels with frame labels along the back wall, a double **chest island**, shulker boxes, iron and copper blocks; **flight B** (6 treads) on a solid spine up to the strongbox; a door at each end onto **terrace 1**, where an **external stair** (6 treads) against tier 2's end climbs to terrace 2 through a gap in its parapet |
| Strongbox: the vault | 108 | five rows high, no windows; the **antechamber** (x 12..13) at the head of flight B, the **vault door** in the cross wall at x 14 (pier at z 8, the lever on the antechamber side); the **vault** (x 15..19, z 7..10): gold, diamond and emerald blocks two high on the east wall, netherite and ancient debris, a chest, an ender chest and a shulker box, the **beacon** on a 3 x 3 base, elytra, a totem and a nether star in frames; terrace 2 outside |

The trade-off: two chunks like the large bank, but lower (22 over the lane
against 33) and with the most outdoor space of the four (two terraces at
each end, reached from inside and by the external stairs); the strongbox
reads as a safe from the lane. The vault is two floors up behind one door,
but the terraces put people on the roof right beside the strongbox's walls,
which are two thick for that reason.

## The vault door (redstone lock)

Two **iron doors** either side of a 2-high **iron-block pier**, an iron lintel
over the three and polished-diorite jambs. Iron doors have no handle: they open
only when powered. The **lever** on the pier's outside face (the antechamber
side; in the large bank inside the door recess) strongly powers the pier block,
and a powered block opens both doors beside it at once. A **stone button** on
the pier's inside face lets you out. No other redstone is needed. It keeps mobs
and the casual visitor out; it is not a combination lock (anyone who finds the
lever can throw it). To hide it, the lever can go behind a painting or the pier
can be fed from a hidden lever elsewhere: a short line of redstone dust, not
drawn.

## Villager tellers

Each teller is a villager in a pocket one block wide inside the stone screen,
its job block beside it, a counter block in front with the teller window over
it. A continuous **lintel slab rail** (top half) runs along the desk's face at
the window's top, so a villager can see and trade through the window but
cannot jump over the counter. Players trade from the hall side. Getting a
villager into its pocket: lead one in through the stair-side end of the
screen before the last screen block goes on, or bring a zombie villager in a
boat and cure it there. Villagers are **entities**: they are drawn in the
renders but not in the exported 3D files, as with the item frames and armour
stands; the placement notes count them, and the plans show where each goes.

## Footprint: why the two-plot banks are 1 x 2 plots, not 2 x 2

The large bank stands on **two plots side by side** (1 x 2 chunks, 32 x 16),
the long side as the front:

- the style's plot rule (catalog.md) allows a building on one plot, or on two
  whole plots as one module (usable 12 x 28); a 2 x 2 bank would be the only
  four-plot building besides the ward keep;
- **chunks**: the Realm runs a **4-chunk simulation distance** and compact
  builds are the goal. Two chunks is half of a 2 x 2. Standing inside, the
  whole bank (and its six villagers) stays in simulation either way, but the
  1 x 2 bank leaves more of the loaded area for the rest of the base;
- the **28-block frontage** is what makes it imposing from the lane: six
  columns between two big towers, a front wider than it is tall.

The trade-off, honestly: the depth stays 12 blocks, so the rooms are long and
shallow (the hall is 18 x 7) and the bank reads as a long block rather than a
square palazzo. A 2 x 2 bank (usable 28 x 28) would give a deeper hall, a
courtyard or a central vault tower with rooms all round it, and room for many
more chests, at the cost of four chunks and a footprint four times the small
bank's. The terrace bank keeps the same 1 x 2 footprint for the same reasons.

The small bank does the same job in one chunk: two tellers instead of six, the
vault and storage at a third of the volume, the towers and portico still there
but 8 blocks lower.

## Estimates and open questions

- every size (storey heights, tower sizes and heights, the column spacing, the
  room layouts, how many chests) is an ESTIMATE;
- which villager trades matter most decides the job blocks at the desk: swap
  them in `TELLERS` in each kit;
- the rotunda's hall is tight (a ring 1 to 2 wide): a 14-wide plinth would
  need the lane, so 12 is the limit on one plot;
- the terrace bank's terraces are open to anyone who walks up the external
  stairs: drop the stairs (reach the terraces only from tier 2) if the
  strongbox should have no outside approach;
- item frames, armour stands and villagers are placed by hand after pasting;
  the chests and barrels are empty.
