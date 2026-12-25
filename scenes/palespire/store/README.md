# Palespire store

A NEW DESIGN (proposal) in the palespire style: a shop for Palespire. The user
asked for "a store. It will sell netherite upgrades, netherrack, cobblestone
and dirt, copper. Maybe a few other things later." (USER). That goods list is
the only stated input; **every size is an ESTIMATE**, chosen to keep the
palespire proportions (see the style README, "What makes it Palespire").

- **The hall**: a two-storey stone hall, 15 wide and 21 deep, with 2 x 2
  corner pilasters, every panel between them set back 1 under a stepped
  pointed arch with a stone brick frame ring round the head and an inset wall
  1 more back that holds the open windows, on a stone brick plinth with a slab
  ledge. Three 5-wide arched panels on each long side between 1-wide piers.
  A steep deepslate brick gable roof (ridge front to back, y 26) with a small
  cone spire on each gable's apex.
- **The front**: one tall arch over a stepped pointed portal four planes
  deep (the arch, the inset wall, a stone brick ring, the door ring), open
  like every palespire window, with a hanging shop sign in its head, lancets
  either side for the shop and the stockroom, and a quatrefoil with stairs in
  its corners in the gable.
- **Corner turrets**: 3 x 3 bartizans on stepped corbels on the hall's three
  free corners, each with lit slits and a round cone spire, as on the castle.
- **The stair tower**: 7 x 7 at the front-left corner, 47 tall to its tallest
  tip (y 0-46, about 6.7 : 1), with corner pilasters, an arched panel with
  open slits on every free face (a quatrefoil on the front and outer side), a
  belfry with a lit slit a face, four corbelled corner turrets and five cone
  spires: one per turret (tips y 41) and the tallest in the middle (y 46). A
  spiral stair of stone brick stairs climbs round a stone post, 8 steps a
  turn: from the shop door (behind the shopkeeper's counter) one turn up to
  the stockroom door and on to the belfry floor.
- **The shop** (ground floor, surface y 1): a 3-wide aisle from the portal to
  the back wall; the shopkeeper by the door (counter, ledger on a lectern, till
  chest) with a bench opposite; then three counter bays a side, each a low
  stone brick wall, a chiseled stone brick counter end and three rows of goods
  behind a spruce-stair counter:

  | Bay | Side | Goods | Display |
  |---|---|---|---|
  | 1 | left, front | Netherite upgrades | two smithing tables, a netherite block under ancient debris, netherite ingot, chestplate, sword and pickaxe in frames, ingots and a diamond in frames on the counter |
  | 2 | right, front | Cobblestone and dirt | barrels topped with cobblestone and dirt, a chest, sample blocks, cobblestone on the counter end |
  | 3 | left, middle | Netherrack | six bulk barrels, a netherrack sample, netherrack on the counter end |
  | 4 | right, middle | Copper | a patina column (copper, exposed, weathered, oxidized, a lightning rod on top), copper blocks with lightning rods, oxidized copper on the counter end |
  | 5 | left, back | Future goods | counter and empty frames, kept for later goods |
  | 6 | right, back | Future goods | counter and empty frames, kept for later goods |

  Four lanterns hang over the aisle; candles on two counters.
- **The stockroom** (upper floor, surface y 8, open to the roof): chests 2 high
  down the left wall, barrels 2 high down the right with lanterns on them,
  crates by a goods hatch (trapdoor) over the aisle's end, spruce tie beams at
  the eaves, and at the back a 3-wide pointed loading door with a rail of
  fence gates over a stone landing, under a spruce hoist beam that reaches 3
  out with a chain.

Built with the style's roles (`roles.py`; the store's new roles are listed in
the style README) and its shared kit (`palespire_kit.py`: the cone spires,
pointed openings and weathering). Nothing from greymantle is used.

## Files

| File | What it is |
|---|---|
| `store.py` | the constants (with sources) and `build_store()`: hall, shop fittings, stair tower |
| `store_renders.py` | the nine renders (below) |
| `store_export.py` | `.litematic`, `.nbt`, the HTML viewer and the placement note in `out/palespire_store_3d/` |
| `../../../tests/test_palespire_store.py` | the tower's slenderness, the stair linking the floors (headroom, door passages), every goods bay and the two empty ones, no window seeing straight through, no greymantle code, every role a palette block |

```
python -m blockrender scenes/palespire/store/store_renders.py
python -m blockrender scenes/palespire/store/store_export.py
python -m unittest tests/test_palespire_store.py
```

Renders: `palespire_store_iso.png` (front-left, labelled),
`palespire_store_iso_back.png` (back-right, labelled), `palespire_store_front.png`
and `palespire_store_side.png` (elevations with rulers),
`palespire_store_plan_shop.png` (every goods bay labelled),
`palespire_store_plan_stockroom.png`, `palespire_store_cutaway_shop.png`,
`palespire_store_cutaway_stockroom.png` and `palespire_store_section.png`.

## Measurements

Coordinates: x left to right across the front, y up, z into the build, z = 0
the front face. The hall is x 0..14, z 0..20; the tower x -7..-1, z 0..6.
The shop's floor blocks are y 0 (grass at y -1). Overall 25 x 47 x 26 blocks
with the turret overhangs and the hoist beam; 4,903 blocks (no grass), 13 of
them item frames.

| Constant (store.py) | Value | Source | Why |
|---|---|---|---|
| goods list, `GOODS` | netherite upgrades, netherrack, cobblestone and dirt, copper, two empty bays | USER (goods) / ESTIMATE (bay order) | "Maybe a few other things later": two bays left empty |
| `HALL_W`, `HALL_D` | 15 x 21 | ESTIMATE | 9 x 15 inside: a 3-wide aisle and two 3-deep counter bays; a door zone and three 4-long bays a side |
| `PIER_W`, `WALL_T` | 2; 3 thick | ESTIMATE | the castle's 2 x 2 pilasters, the panel set back 1 and the inset wall 1 more |
| `PLINTH_H`, `LEDGE_Y` | y 0-1; slab ledge y 2 | ESTIMATE | the castle's plinth and ledge, lower for a smaller building |
| `UPPER_FLOOR_Y`, `WALL_TOP`, `EAVE_Y` | stockroom floor y 7 (surface 8); walls to y 13; eaves y 14 | ESTIMATE | 6 clear rows in each storey |
| `ROOF_STEPS`, ridge | 2, 1, 2, 1 ... rows a step in; ridge y 26 | ESTIMATE | a steep (about 56 deg) gothic roof that stays well under the tower |
| `SIDE_PANELS`, `SIDE_SPRING` | three 5-wide panels at u 2-6, 8-12, 14-18; arch jambs to y 10, apex y 12 | ESTIMATE | |
| `SIDE_WINDOWS` | right: twin shop lancets (y 2-5), one tall stockroom lancet (y 9-11); left: one tall shop lancet (y 2-6), twin stockroom lancets (y 9-10) | ESTIMATE | the sides alternate so no open window looks straight across the hall to the sky (the castle keeps the same rule) |
| `END_PANEL`, `END_SPRING` | front and back: one 11-wide panel, jambs to y 12, apex y 17 | ESTIMATE | |
| `PORTAL` | rings x 4-10 (to y 9), 5-9 (to y 7), opening x 6-8 (apex y 5) | ESTIMATE | a stepped pointed portal, open (no door) like every palespire opening |
| `QUATREFOIL_Y` | front gable, y 13-16, rows 1-3-3-1, stairs in the corners | ESTIMATE | the castle's quatrefoil; the back gable holds the hoist instead |
| `LOADING_DOOR`, `HOIST_*` | x 6-8, y 8-10 (apex 11); beam y 12, 3 out, chain y 10-11 | ESTIMATE | bulk deliveries to the stockroom |
| `BARTIZAN_*` | 3 x 3, overhang 1, y 12-16, corbel 3 rows, lit slits y 13-15, spire tip y 23 | ESTIMATE | the castle's corner turrets at the hall's scale |
| `TOWER_W`, `TOWER_WALL` | 7 x 7, walls 2 thick, a 3 x 3 well | ESTIMATE | room for a spiral stair round a post |
| `TOWER_SPRING`, `TOWER_SLIT_Y`, `TOWER_QUATREFOIL_Y` | arch jambs to y 26; slits y 5-6, 10-11, 15-16, 19-20; quatrefoil y 22-25 | ESTIMATE | |
| `BELFRY_Y0`, `BELFRY_WIN_Y`, `TURRET_TOP`, `TOWER_EAVE_Y` | belfry floor y 29, walls y 30-33, slits y 30-32; turrets y 30-34; eaves y 34 | ESTIMATE | |
| `TOWER_CORNER_SPIRE`, `TOWER_MID_SPIRE` | round cones, tips y 41 and y 46 | ESTIMATE | five spires in a cluster, the tallest in the middle |
| `AISLE`, `FRONT_ZONE`, `BAY_Z0`, `BAY_LEN` | aisle x 6-8; door zone z 3-5; bays from z 6, 4 long | ESTIMATE | |
| `LANTERN_Z`, `HATCH`, `TIE_BEAM_*` | lanterns over the aisle at z 5, 9, 13, 16; hatch x 7 z 16; beams y 14 at z 7 and 13 | ESTIMATE | |

## Decisions and open points

- The tower stands against the hall's left face, its front flush with the
  hall's: with 2-thick tower walls and 3-thick hall walls that is the only
  way both the shop door (bottom of the stair) and the stockroom door (one
  turn up) open into the hall.
- The portal and every window are open, no glass and no door, as the style
  asks; only the turret and belfry slits are lit glass. A door can go in the
  3-wide opening if the shop must close.
- The two empty bays (5 and 6, at the back) take whatever is sold later; the
  goods order in the other four is a design choice, easy to swap (`GOODS`).
- No fire in the netherrack bay: the glow is kept to the lanterns and candles.
- Item frames are entities and are not in the `.litematic` / `.nbt`: the
  placement note lists the 13 of them to place by hand.
- The exports put design y 0 (the shop floor course) at in-game Y 64 with the
  front facing north (ESTIMATE: no site chosen yet).
