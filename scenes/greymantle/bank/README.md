# Bank

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward, in **four concepts** to choose between:

- the **small bank** on **one 16 x 16 plot** (one chunk), everything above
  grade on the usable 12 x 12 inside the 2-block gravel lane border;
- the **large bank** on **two whole plots side by side** (32 x 16, two chunks),
  everything above grade on the usable 28 x 12, no seam inside: "a big
  imposing structure. Strong looking. Greymantle style but with extra strength
  and more tall, rectangular style. Pillars and towers" (USER);
- concept C, the **tower bank**, on **one plot**: a slim, very tall square
  vault tower with a low banking-hall wing in front;
- concept D, the **courtyard bank**, on **four plots two by two** (32 x 32,
  four chunks), everything above grade on the usable 28 x 28: a fortified
  quadrangle of ranges round a courtyard, a gate with a portcullis, corner
  towers and a vault tower at the back-centre.

The tower and courtyard concepts were asked for before choosing between the
first two: "I don't want to accept them without seeing two other concepts
first" (USER).

All four follow the brief "high value items in some type of secure vault maybe
higher up. Lesser valuables and storage below it" (USER): the **banking hall**
with a villager **trading desk** and display cases on the ground floor, the
**storage** and the **counting room** on the first floor, and the **vault**
on the floor above that, behind a **redstone-locked vault door**. The large
bank adds an attic **strongroom** over the vault for the most precious things
(the beacon, elytra, totems, nether stars). The tower and courtyard banks
stack the storage, counting room and vault floors in a tower served by a
newel stair, the vault at the top.

`bank_compared.png` shows all four side by side at the same scale (small,
tower, large, courtyard). Apart
from the plot rules and the brief, **every size is an ESTIMATE** (the tagged
constants at the top of each kit). Built with the style's roles (the **light**
colourway: polished-diorite columns and vault frame, deepslate-brick plinth and
bands), Canvas and parts from `scenes/greymantle/castlekit`; nothing in that
folder changed.

## Files

| File | What it is |
|---|---|
| `bank_common.py` | the constants all four share (plot rules, podium, headroom, light cap), the bank's role palette, the vault-door builder, item frames, the walk and stair checks, the newel stair (`newel_stair`), crenellations, the roof ladder |
| `bank_small_kit.py` | the small bank: its constants and `build()` |
| `bank_large_kit.py` | the large bank: its constants and `build()` |
| `bank_tower_kit.py` | concept C, the tower bank: its constants and `build()` |
| `bank_courtyard_kit.py` | concept D, the courtyard bank: its constants and `build()` |
| `bank.py` | the 22 renders of the small and large banks (below) |
| `bank_concepts.py` | the 28 renders of the tower and courtyard banks and the four-bank comparison |
| `export_bank.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note for each bank, in `out/bank/bank_small/`, `bank_large/`, `bank_tower/` and `bank_courtyard/` |
| `test_bank.py` | for all four: everything above grade on the usable area, the lane clear, the walk routes, the stair treads and headroom, the vault door and its lock, the vault on the top floor above the storage, the villager tellers beside their job blocks and held in, the glow, the export; the newel stairs' landings, the portcullis, the open courtyard |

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
- tower: `bank_tower_iso_front`, `bank_tower_iso_rear`, `bank_tower_front`,
  `bank_tower_plan_ground`, `_plan_first`, `_plan_second`, `_plan_third`,
  `_plan_vault`, `bank_tower_cutaway_ground`, `_cutaway_first`,
  `_cutaway_second`, `_cutaway_third`, `_cutaway_vault`,
  `bank_tower_section` (at z 11 through the turret stair and the vault stack);
- courtyard: `bank_courtyard_iso_front`, `bank_courtyard_iso_rear`,
  `bank_courtyard_front`, `bank_courtyard_plan_ground`, `_plan_first`,
  `_plan_second`, `_plan_third`, `_plan_vault`, `bank_courtyard_cutaway_ground`,
  `_cutaway_first`, `_cutaway_second`, `_cutaway_third`, `_cutaway_vault`,
  `bank_courtyard_section` (at x 15 on the gate axis through the vault stack);
- `bank_compared`, all four at the same scale.

## Layout (the plot frame)

x runs left to right along the front (east in game), y up (world Y), z into
the plot (south in game). The small bank's plot is x, z 0..15; the large
bank's two plots are x 0..31, z 0..15 (the second plot is x 16..31). The lane
border is the outer 2 blocks (gravel), the pad Y 92, the walking level Y 93.
The small, large and courtyard banks stand on a podium one block high: the
ground floor is Y 94, up a step from the lane. The tower bank has no podium:
its hall is at Y 93, level with the lane (a step would cost a row of the
12 x 12 in front of the door). The doors face north onto the front lane. The
courtyard bank's four plots are x, z 0..31.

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

### Tower bank (concept C, one plot)

A slim **7 x 7 square vault tower** (x 7..13, z 7..13) in the back-east
corner of the usable area, rising to a crenellated **crown** (roof Y 124,
merlons Y 125, coping Y 126: 33 blocks over the lane), with a **5 x 5 stair
turret** against its west face (x 3..7, z 9..13) rising four higher (coping
Y 131) as the lookout. In front, round the turret, a **low banking-hall wing**
(x 2..13, z 2..9) one tall storey high under a crenellated parapet (roof
Y 100). Deepslate bands at each floor, quoins, barred slit windows, a
chiseled course under the crown. A **newel stair** (6 treads a storey round a
stone newel) climbs the turret and lands at the same corner on every floor,
the door into the tower beside it.

| Floor | Y | What is there |
|---|---|---|
| Hall wing | 93 | the double door straight off the lane between diorite pilasters; the **trading desk** on the east side: a screen x 10..12 with two teller windows, a librarian (lectern) and a toolsmith (smithing table), the lintel rail; **display cases** along the west wall; the door to the turret stair; the door to the counting room |
| Tower ground: counting room | 93 | the counting table with coins in frames, chairs, the ledger lectern, shelves and chests |
| Tower 1: storage | 99 | **lesser valuables**: chests with barrels on them round the walls, labelled in frames |
| Tower 2: shulker and block store | 105 | shulker boxes, iron and copper blocks, barrels |
| Tower 3: guard room and archive | 111 | an armour stand, chests, bookshelves and a lectern: the last floor before the vault |
| Tower 4: the vault | 117 | five rows high, behind the **vault door** in the wall between turret and tower (the lever on the pier, turret side): gold, diamond, emerald and netherite blocks along the east wall, ancient debris, shulker boxes, an ender chest, a beacon on an iron block, a display case with a nether star, elytra, totems and books in frames; a **ladder** in the south-east corner up to the roof |
| Crown | 124 | the tower's wall-walk inside the crenellated parapet; the turret rises above it |

The trade-off: the most secure vault of the four (24 blocks up, one stair,
one door), the smallest footprint (one chunk) and the tallest look for its
size, but every floor is 5 x 5 inside, so storage is the smallest of the four
and the walk to the vault is five flights.

### Courtyard bank (concept D, four plots two by two)

A **fortified quadrangle** on 32 x 32 (usable x, z 2..29): two-storey
**ranges** (outer walls x / z 3 and 28, courtyard walls 9 and 22) round an
open **12 x 12 courtyard** (x, z 10..21), crenellated outer parapets with a
**wall-walk** on every range roof (Y 106); a **7 x 7 corner tower** on every
corner (roofs Y 110, merlons Y 111); a **gate** in the middle of the front
range (passage x 15..16) between two 3 x 4 **gate towers** (to Y 109), with a
raised **portcullis** (iron bars hanging in the top row of the passage) and
an inner double door; and the **vault tower** (x 12..19, z 21..28) at the
back-centre, standing one into the courtyard, rising to a crenellated crown
at Y 125 (merlons Y 126) with its **5 x 5 stair turret** to the west (coping
Y 132: 39 blocks over the lane), a newel stair inside.

| Floor | Y | What is there |
|---|---|---|
| Ground | 94 | through the gate (guard room west, porter's lodge east with the stair up) into the courtyard; the **banking hall** in the west range (x 4..8, z 9..22, two storeys tall) with the **trading desk** along its outer wall: four villager tellers (librarian, toolsmith, weaponsmith, cartographer) behind a counter and lintel rail, **display cases** under the courtyard windows; the east range's **storage**; the archive and the tower stores in the back range; the vault tower's ground floor: chests of lesser valuables |
| First | 100 | the **counting room** over the gate (table over the passage, the ledger); the east range's bulk storage and the front-east and back-east tower stores; vault tower floor 1: shulker boxes, barrels, iron, an ender chest |
| Wall-walk | 106 | the range roofs and parapets all round; vault tower floor 2: the **guard room and armoury** (armour stands, chests) |
| Vault tower 3 | 112 | the **metal store**: iron and copper blocks, shulker boxes, barrels |
| Vault tower 4: the vault | 118 | behind the **vault door** in the wall between turret and tower: bullion along the east wall, a display-case island, a beacon on its base, chests, items in frames; a ladder to the crown |
| Crown | 125 | the vault tower's wall-walk; the turret rises above it |

## Chunks: the courtyard bank's four-chunk cost

The courtyard bank takes **four chunks** (2 x 2 plots). The Realm runs a
**4-chunk simulation distance**: standing in the bank's courtyard, all four of
its chunks are simulated, so the bank and its four villager tellers work; but
the bank on its own fills the whole 2 x 2 block of plots, as much ground as
the ward keep, and is four times the small or tower bank's footprint and
twice the large bank's. Anything the player wants simulated while at the bank
(farms, the rest of the base) has to fit round it in the loaded area. It is
the biggest bank by far, with the most storage and the deepest rooms; the
question is whether that is worth four plots and four chunks.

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

## Footprint: why the large bank is 1 x 2 plots, not 2 x 2 (see concept D)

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
bank's. Concept D, the courtyard bank, is that 2 x 2 plan.

The small bank does the same job in one chunk: two tellers instead of six, the
vault and storage at a third of the volume, the towers and portico still there
but 8 blocks lower.

## Estimates and open questions

- every size (storey heights, tower sizes and heights, the column spacing, the
  room layouts, how many chests) is an ESTIMATE;
- which villager trades matter most decides the job blocks at the desk: swap
  them in `TELLERS` in each kit;
- the tower bank's five flights to the vault: a water elevator or a second
  ladder shaft would be quicker, at the cost of a hole in the vault's
  security;
- the courtyard bank's portcullis is drawn raised (iron bars, not
  redstone-driven); a working portcullis would need pistons and is not
  drawn;
- item frames, armour stands and villagers are placed by hand after pasting;
  the chests and barrels are empty.
