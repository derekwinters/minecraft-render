# Bank

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward, in **two sizes** to choose between:

- the **small bank** on **one 16 x 16 plot** (one chunk), everything above
  grade on the usable 12 x 12 inside the 2-block gravel lane border;
- the **large bank** on **two whole plots side by side** (32 x 16, two chunks),
  everything above grade on the usable 28 x 12, no seam inside: "a big
  imposing structure. Strong looking. Greymantle style but with extra strength
  and more tall, rectangular style. Pillars and towers" (USER).

Both follow the brief "high value items in some type of secure vault maybe
higher up. Lesser valuables and storage below it" (USER): the **banking hall**
with a villager **trading desk** and display cases on the ground floor, the
**storage** and the **counting room** on the first floor, and the **vault**
on the floor above that, behind a **redstone-locked vault door**. The large
bank adds an attic **strongroom** over the vault for the most precious things
(the beacon, elytra, totems, nether stars).

`bank_small_vs_large.png` shows the two side by side at the same scale. Apart
from the plot rules and the brief, **every size is an ESTIMATE** (the tagged
constants at the top of each kit). Built with the style's roles (the **light**
colourway: polished-diorite columns and vault frame, deepslate-brick plinth and
bands), Canvas and parts from `scenes/greymantle/castlekit`; nothing in that
folder changed.

## Files

| File | What it is |
|---|---|
| `bank_common.py` | the constants both sizes share (plot rules, podium, headroom, light cap), the bank's role palette, the vault-door builder, item frames, the walk and stair checks |
| `bank_small_kit.py` | the small bank: its constants and `build()` |
| `bank_large_kit.py` | the large bank: its constants and `build()` |
| `bank.py` | the 23 renders (below) |
| `export_bank.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note for each size, in `out/bank/bank_small/` and `out/bank/bank_large/` |
| `test_bank.py` | for both sizes: everything above grade on the usable area, the lane clear, the walk routes, the stair treads and headroom, the vault door and its lock, the vault on the top floor above the storage, the villager tellers beside their job blocks and held in, the glow, the export; both unchanged block for block |

```
python -m blockrender scenes/greymantle/bank/bank.py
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
- `bank_small_vs_large`, the comparison.

## Layout (the plot frame)

x runs left to right along the front (east in game), y up (world Y), z into
the plot (south in game). The small bank's plot is x, z 0..15; the large
bank's two plots are x 0..31, z 0..15 (the second plot is x 16..31). The lane
border is the outer 2 blocks (gravel), the pad Y 92, the walking level Y 93.
Both banks stand on a podium one block high: the ground floor is Y 94, up a
step from the lane. The doors face north onto the front lane.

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

## Footprint: why the large bank is 1 x 2 plots, not 2 x 2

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
bank's. If the extra depth matters more than the chunks, the same parts (towers,
colonnade, vault door, teller desk) carry over to a 2 x 2 plan.

The small bank does the same job in one chunk: two tellers instead of six, the
vault and storage at a third of the volume, the towers and portico still there
but 8 blocks lower.

## Estimates and open questions

- every size (storey heights, tower sizes and heights, the column spacing, the
  room layouts, how many chests) is an ESTIMATE;
- which villager trades matter most decides the job blocks at the desk: swap
  them in `TELLERS` in either kit;
- item frames, armour stands and villagers are placed by hand after pasting;
  the chests and barrels are empty.
