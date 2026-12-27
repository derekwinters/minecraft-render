# Butcher

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward, on **one 16 x 16 plot** (one chunk), the job site of a butcher
villager, whose workstation is the **smoker**:

- the **shop** at the front-west: a stone-brick house 7 x 7 whose 45-degree
  deepslate-tile gable faces the street. It has an open shop window over a
  dark-oak stall board under a tiled pentice, sides of meat hung on chains
  over the board, a hanging sign, and a dark-oak hoist beam out of the gable
  apex with a carcass on its chain. Inside are the cutting bench with meat hung
  over it, two chopping blocks with a cleaver in each, and cleavers and a knife
  on the wall;
- the **loft** over the shop: the butcher's bed (the only bed), a chest and a
  barrel, gable windows front and back;
- the **cold store**, a cellar under the shop: a wall of packed ice, a blue-ice
  floor under two sides of meat on chains, barrels and chests, a soul lantern;
- the **smokehouse** at the front-east: a taller rubble-stone room 5 x 7 under
  a hipped tile roof. It holds the **smoker on a working hopper feed**, like the
  kitchen house's raised smoker; a campfire in a firebox in the east wall under
  a stone hood, its flue rising in a chimney breast to a stack above both roofs;
  and two dark-oak curing racks hung with meat;
- the walled **back yard** with a double gate onto the back lane (toward the
  animal pens; the tie-in is thematic only): a woodpile, a chopping block, hay,
  a stone water trough and a lantern on the gate wall.

It follows the same plot rules as the apothecary, the logging hut and the
Nether portal hall (USER): everything above grade sits on the plot's
**usable 12 x 12** inside the 2-block gravel lane border, walking level Y 93,
pad Y 92, door to the north (-z). Apart from the plot rules, **every size is
CHOSEN or an ESTIMATE** (the tagged constants in `butcher_kit.py`); the user has
not given any butcher measurement. `butcher_vs_apothecary.png` shows the
butcher's plot beside the apothecary's at the same scale. Built with the
style's roles (the **light** colourway: polished-diorite band, with the sooty
deepslate-brick accent on the smokehouse and chimney tops), Canvas and parts
from `scenes/greymantle/castlekit`; nothing in that folder changed.

**Site**: no plot is planned for the butcher on the ward map, and it is NOT in
`wards/v10_ward.json`. If the user wants it placed, the free plot **(2, 1)**,
chunk **167,-13**, is the candidate; the 3D files are in the plot frame until a
site is chosen.

## Files

| File | What it is |
|---|---|
| `butcher_kit.py` | the constants, the role palette and `build()`; the walk, smoker-feed and grass checks |
| `butcher.py` | the thirteen renders (below) |
| `export_butcher.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/butcher/` |
| `test_butcher.py` | the plot (everything above grade on the usable 12 x 12, pad and lane, some grass), the one smoker and no other job block but barrels, its hopper feed, the one bed in the loft, walk routes (both stairs, the bed, the cold store, the back gate), stair headroom, the hearth and open flue, the cold store, the meat on chains, the roofs and the closed valley, the yard and trough, glow and export checks |

```
python -m blockrender scenes/greymantle/butcher/butcher.py
python scenes/greymantle/butcher/export_butcher.py [OUT_DIR]
python -m unittest scenes/greymantle/butcher/test_butcher.py
```

Renders, all `out/*.png`; every one notes the footprint:

- `butcher_iso_front` (front-right, the hero view, with the pad, the lane and
  the plot's edge) and `butcher_iso_rear` (back-left, over the yard);
- `butcher_vs_apothecary`, the comparison;
- `butcher_front`, the elevation across the whole plot (x 0..15);
- the plans: `butcher_plan_ground` (the whole plot, the plot edge and the
  usable 12 x 12 dashed), `butcher_plan_loft` and `butcher_plan_cellar`;
- the cutaways: `butcher_cutaway_shop`, `butcher_cutaway_smokehouse`,
  `butcher_cutaway_loft` and `butcher_cutaway_cellar`;
- the sections: `butcher_section` (z 7, through the cellar stair, the shop, the
  loft, the smokehouse and the hearth's flue) and `butcher_section_smoker`
  (x 9, the hopper feed side on, as the kitchen house's smoker section).

The shop and smokehouse cutaways take the meat hung over the bench and on the
front rack off (their titles say so), because from any angle it hides the
fittings behind it. The iso views, the front elevation and the z-7 section
draw three render-only smoke puffs leaving the chimney top (campfire
`smoke_lift`); in game the lit campfire on its hay bale makes the smoke.

## Layout (the plot frame)

x runs left to right along the front (east in game), y up (world Y), z into
the plot (south in game). The plot is x, z 0..15 from its north-west corner;
the lane border is x or z 0..1 and 14..15 (gravel), the usable area x, z 2..13
(grass, pad Y 92, walking level Y 93). The shop door faces north onto the
front lane.

```
     x  2 3 4 5 6 7 8 9 10 11 12 13
z  2    k P k b m b k G  G  G  G  G     k pentice bracket / sign, P path, b stall board + meat, m meat in a frame
   3    S D S w w w S R  s  R  R  G     S shop wall, D door, w open window, R smokehouse wall, s barred slit
   4    S . . . . c S o  .  .  R  G     c cleavers in frames on the east wall, o output chest
   5    S v f B B c S F  .  .  R  G     v cellar stair (down to +z), f railing, B bench (meat over it), F smoker on its feed
   6    S v f . . c S e  .  h  R  C     e fuel chest, h hood, C chimney breast
   7    S v f x x . d .  .  h  H  C     x chopping blocks, d doorway, H firebox (campfire on hay)
   8    S u u u u u S .  .  h  R  C     u loft stair (x 7 low .. x 3 high)
   9    S S S S S S S R  b  R  R  G     b smokehouse back door
  10    W L . y . . . .  p  h  h  W     W yard wall, L woodpile, y chopping block, p path, h hay
  11    W L . . . p p p  p  t  t  W     t trough rim
  12    W L . . p p . .  t  ~  ~  W     ~ water trough
  13    W W W W g g W W  W  W  W  W     g double gate onto the back lane (a lantern on the wall at x 8)
```

- **Shop** (x 2..8, z 3..9; walls y 93..99): stone bricks (weathered as the
  style) on a cobblestone plinth and foundation; a **polished-diorite band** at
  the loft floor (y 97); a **dark-oak bressummer** (log) over the door and the
  window (y 96); smooth-stone flags (y 92) in the shop, dark-oak boards (y 97)
  in the loft. Its east wall (x 8) is shared with the smokehouse.
  - **Front**: the door (x 3); the **open shop window** (x 5..7, y 94..95, no
    glass) over a stone sill, the **dark-oak stall board** outside it
    (x 5..7, z 2, top slabs y 93) with a joint of raw meat in an item frame on
    it; the **pentice** of deepslate-tile slabs over the whole front (x 2..8,
    z 2, y 96) on two stone-brick brackets; **sides of meat on chains** from
    the pentice over the board's ends (x 5 and 7, meat y 94); the **hanging
    sign** under the pentice at x 4. A ground-floor window in the west wall
    (z 6) over the cellar stair.
  - **Gable roof**: 45 degrees, deepslate-tile stairs up each slope from the
    eaves (y 100, x 2 and 8) to a ridge of full tiles over x 5 (y 103),
    running one block past both gables (z 2..10). The front gable has the loft
    window (x 5, y 98..99) and the **hoist beam** (dark-oak log through the
    gable at y 102, out to z 2) with a chain and a **carcass** (y 100) over
    the window.
  - **Inside** (x 3..7, z 4..8, y 93..96): the floor behind the window (z 4);
    the **cutting bench** (x 5..6, z 5, dark-oak top slabs) with **two sides
    of meat on chains** from the loft floor over it (y 95) and a chicken in a
    frame on it; **two chopping blocks** (stripped oak, x 5..6, z 7) with an
    axe (the cleaver) in a frame on each; **two cleavers and a knife** (axes
    and a sword in frames) on the east wall at y 95, z 4..6; a lantern from the
    loft floor (x 6, z 6); the open **doorway into the smokehouse** (x 8, z 7,
    dark-oak lintel).
  - **Loft stair**: 5 dark-oak treads along the back wall (z 8) from x 7
    (y 93) up to x 3 (y 97), rising to the west, entered from the side at its
    foot. Barrels (two high) and dark-oak planks fill under the higher
    treads; the loft floor is cut away over x 4..6, so there are 3 clear rows
    over every tread.
  - **Cellar stair**: 3 stone-brick treads along the west wall (x 3) from just
    inside the door, z 5 (y 91), z 6 (90), z 7 (89), to the cellar floor at
    z 8; the shop floor is cut away over them; a **spruce railing** on x 4
    (z 5..7) and the barrels under the loft stair close the opening.
- **Loft** (walking y 98; knee walls y 98..99, then the roof; at least 3 clear
  rows everywhere, 5 under the ridge): the **butcher's bed** (red) along the
  east knee wall (x 7), head to the front gable (z 4), foot z 5; a chest and a
  barrel at the front-west; a spruce **railing** (x 4..6, z 7) and a chest
  (x 7, z 8) round the stair opening; gable windows front and back (x 5,
  y 98..99); a lantern hung from the ridge.
- **Cold store** (x 3..7, z 4..8 inside cobblestone cellar walls on the shop's
  wall line; floor y 88, walking y 89, 3 clear rows under the shop floor):
  a **wall of packed ice** along x 7 (z 4..7, y 89..91, 12 blocks); two
  **sides of meat on chains** from the shop floor (x 5 z 5, x 6 z 6, meat
  y 90) over **blue ice** let into the floor; **barrels** along the back wall
  (x 5..6, one stacked) and a chest (x 7, z 8); a chest in the nook beside the
  stair (x 3, z 4); a **soul lantern** (x 4, z 6) for a cold light.
- **Smokehouse** (x 8..12, z 3..9; walls y 93..99): a rubble mix (cobblestone,
  stone, andesite, mossy stone bricks, stone bricks) on a cobblestone plinth,
  stone-brick corners, a sooty **deepslate-brick band** at the top (y 99), a
  stone-brick floor (y 92). One open room to the roof, x 9..11, z 4..8.
  - **Hipped roof**: deepslate-tile stairs, 45 degrees, from the eaves (y 100)
    to a short ridge of full tiles (y 102) over x 10, z 5..7; x 8 is the shop
    roof's eave, and a row of full tiles at x 9, y 100 closes the valley
    between the two roofs.
  - **The smoker** (the butcher's job block, the only one, lit) against the
    shared wall at x 9, z 5, **raised one** (y 94) with its face into the
    room, on the kitchen house's hopper feed: the **input chest** (y 96) on a
    **hopper pointing DOWN** into its top (y 95, the input slot); the **fuel
    chest** (y 95) on a **hopper pointing into its side** (z 6, y 94, the fuel
    slot) with a stone plinth (not a hopper) under it; a **hopper under the
    smoker** (y 93) pointing north into the **output chest** (z 4). Nothing
    solid sits on the input chest, so it opens.
  - **The hearth**: a **campfire** in a firebox in the east wall (x 12, z 7)
    on a **hay bale** (a signal fire, so its smoke climbs the whole flue), under
    a **stone hood** of upside-down stone-brick stairs (x 11, z 6..8, y 95). The
    flue (x 12, z 7) is open from the fire to the sky, walled round by the
    wall, the **chimney breast** outside on x 13 (z 6..8, from the
    foundation), and a stone column on the room side above the hood; above the
    roof a 3 x 3 **stack** (x 11..13, z 6..8) to **y 104**, one above the
    shop's ridge, with a deepslate-brick top band.
  - **Curing racks**: two dark-oak beams across the room at y 98 (z 5 and z 8,
    their ends in the walls), each with **two sides of meat on chains**
    (meat y 96, 3 clear rows under it): z 5 at x 10..11, z 8 at x 9..10.
  - The barred **louvre slit** in the front (x 10, y 95..96, iron bars); the
    **back door** into the yard (x 10, z 9).
- **Yard** (x 3..12, z 10..12 inside the wall; the wall a cobblestone row with
  a stone-brick wall coping, 2 high, on x 2, x 13 and z 13): the **double
  spruce gate** (x 6..7, z 13) onto the back lane; a **woodpile** of spruce
  logs (x 3, z 10..12, two high), the fuel for the smoker and the fire; a
  **chopping block** with a cleaver (x 5, z 10); **hay bales** (x 11..12,
  z 10); a **stone water trough** (water x 11..12, z 12 on stone bricks, a
  stone-brick slab rim); a **lantern** on the wall top beside the gate (x 8);
  a dirt path from the back door to the gate.
- **Grass** (24 of the 144 usable cells): the front strip at z 2 east of the
  stall board, the strip east of the smokehouse (x 13, z 3..5 and 9), and the
  open yard.
- **Pad**: grass at Y 92 on the usable area, a dirt path from the front lane to
  the door (x 3, z 2), gravel in the 2-block lane border.

## Constants (all in `butcher_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| PLOT, BORDER, USABLE | 16, 2, x and z 2..13 (12 x 12) | USER (the plot rules) |
| GROUND | 93 (pad Y 92) | USER (as every plot module) |
| X0..X1, Z0..Z1 | 2..8, 3..9 (7 x 7) | CHOSEN |
| SHOP_ROWS, F_LOFT, LOFT_ROWS, PLATE_Y, PLINTH_ROWS | 4, 98, 2, 100, 1 | ESTIMATE, COUNT, ESTIMATE, COUNT, ESTIMATE |
| RIDGE_X, RIDGE_Y, VERGE, ROOF_Z | 5, 103, 1, 2..10 | COUNT, COUNT, ESTIMATE, COUNT |
| HX0..HX1, SMOKE_TOP, HIP_RINGS, HIP_TOP | 8..12, 99, 2, 102 | CHOSEN, COUNT, COUNT, COUNT |
| SMOKER, OUT_CHEST, FUEL | (9, 94, 5), (9, 93, 4), (9, 94, 6) | CHOSEN, COUNT, COUNT |
| FIRE, HOOD_Y, STACK, CHIM_TOP | (12, 93, 7), 95, x 11..13 z 6..8, 104 | CHOSEN, ESTIMATE, COUNT, COUNT |
| SMOKE_PUFFS | 3 | ESTIMATE (view only) |
| RACK_Y, RACKS | 98; z 5 (x 10, 11), z 8 (x 9, 10) | ESTIMATE, CHOSEN |
| BACK_DOOR, SMOKE_DOOR, SLIT | (10, 9), (8, 7), (10, 3) | CHOSEN |
| DOOR_X, WIN_X, WIN_ROWS, WEST_WIN_Z | 3, 5..7, 94..95, 6 | CHOSEN, CHOSEN, ESTIMATE, CHOSEN |
| PENTICE_Y, SIGN_X, FRONT_MEAT | 96, 4, x 5 and 7 | ESTIMATE, CHOSEN, CHOSEN |
| HOIST, HOIST_DROP | (5, 102), 1 | COUNT, ESTIMATE |
| BENCH, CHOP, CLEAVERS | x 5..6 z 5; (5, 7), (6, 7); z 4..6 | CHOSEN |
| UP_X, UP_Z, UP_TREADS, HEADROOM, RAILING_X | 7, 8, 5, 3, 4 | CHOSEN, COUNT, COUNT, ESTIMATE, COUNT |
| F_CELLAR, CELLAR_ROWS | 89, 3 | ESTIMATE, COUNT |
| DOWN_X, DOWN_Z0, DOWN_TREADS | 3, 5, 3 | CHOSEN, CHOSEN, COUNT |
| ICE_X, COLD_MEAT | 7; (5, 5), (6, 6) | CHOSEN |
| YARD_Z, YARD_WALL_ROWS, GATE_X | 10..13, 2, 6..7 | COUNT, ESTIMATE, CHOSEN |
| WOODPILE, YARD_CHOP, HAY, TROUGH, GATE_LAMP | x 3 z 10..12 two high; (5, 10); 3 bales; x 11..12 z 12; (8, 95, 13) | CHOSEN, COUNT |
| LIGHTS_MAX | 10 | ESTIMATE (the glow stays subtle: 5 light sources in the build, plus the lit smoker) |

## 3D files

`export_butcher.py` writes four files to `out/butcher/`: `butcher.litematic`,
`butcher.nbt`, `butcher_viewer.html` (with a layer slider) and
`butcher_placement.txt`. No site is chosen, so the files are in the **plot
frame**, as the apothecary's: X and Z count from the plot's north-west corner
and Y is world Y (walking level Y 93, pad Y 92). The box is the whole plot,
**16 x 17 x 16** (Y 88..104), and holds **972 blocks**, including the pad and
the lane. The cold store's floor is the lowest block, so the **paste corner =
plot corner X, Y 88, plot corner Z**. Every block exports to a vanilla block.
The **8 item frames** (the raw meat on the stall board, the chicken on the
bench, the three cleavers in the chopping blocks, two cleavers and a knife on
the wall) are entities: the placement note lists them to hang by hand. The
placement note also names the candidate plot (2, 1), chunk 167,-13.

## Decisions and open questions

- **Site**: designed on a standard ward plot in the plot frame; not placed in
  the ward map. Plot (2, 1), chunk 167,-13, is free if it is wanted in ward 1.
- **Shop and smokehouse as two masses**: a front-gabled shop (gable to the
  street, the hoist beam in its apex) beside a lower-pitched, taller-walled
  hipped smokehouse with a tall stack, so it reads apart from the tavern
  (gable along the street, jettied timber storey) and the apothecary (round
  kiln, low hip).
- **The smoker is the only job block**: no cauldron (the leatherworker's), no
  composter, grindstone or lectern; the trough is plain water in stone. A test
  checks it. **Barrels** (the fisherman's job block) are kept for storage, as
  the brief asks for barrels in the cold store: an unemployed villager nearby
  could still claim one.
- **The smoker feed** copies the kitchen house's (the smoker raised one, input
  from the top, fuel from the side, output from below into a chest); a test
  checks the hopper directions as `rooms.check_smokers` does.
- **Hanging meat**: Minecraft has no hanging-meat block, so a side of meat is a
  **nether wart block** on a **chain** (11 of them: front, bench, hoist, racks,
  cold store), with raw meat and chicken in item frames on the board and the
  bench. Three generic blocks were added to the library for this module:
  `packed_ice`, `blue_ice` and `nether_wart_block` (procedural textures,
  exported to their vanilla ids).
- **Hearth smoke**: the campfire sits on a hay bale (a signal fire) so in game
  its smoke climbs the 11-block flue; the renders draw three puffs at the
  stack's top through a new render-only campfire property, `smoke_lift`.
- **Hoist window, not a door**: the loading opening under the hoist beam is a
  glass window, not a door, so the butcher cannot walk out of the loft.
- **Cold store from the shop**: the cellar stair is inside, along the west
  wall just inside the door, behind a railing; the alternative, an outside
  bulkhead from the yard, would have cost most of the yard.
- **Colourway**: light (polished-diorite band) because the apothecary next to
  it in the comparison is dark; the deepslate-brick accent is used only where
  soot would be.
- **Open estimates**: every size but the plot rules (the shop 7 x 7 and its
  heights, the smokehouse 5 x 7 and its chimney to Y 104, the cellar at Y 89).
