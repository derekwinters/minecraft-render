# Nether portal hall

A standalone greymantle module: a cross-gabled stone hall whose taller
portal bay houses a working Nether portal on its main floor, and below it a
storage vault for Nether materials, reached by a stair from the portal floor. It is a module of its own on one
16 x 16 plot, separate from the lava house's "With the Nether portal room"
variant (`portal_room.md`), which puts a 4 x 5 portal in the lava house's
upper storey.

Materials come from `scenes/greymantle/styles/greymantle.json` (light
colourway: stone bricks weathered with cracked and mossy ones, cobblestone
plinth, polished diorite accent, chiseled stone-brick heads, deepslate-tile
roof, dark oak timber), with polished blackstone bricks as the portal bay's
Nether trim, through castlekit's `Style`, `Roles`, `Canvas` and
`parts`. The vault is the style's cellar (`parts.cellar` and
`parts.cellar_stair`: deepslate-brick walls on a deepslate-tile base row,
polished deepslate floor, polished diorite stairs). The Nether blocks and the
furniture are literal block ids; nothing in castlekit changes.

This is a **design proposal**: the brief asked for a portal on the main floor,
a Nether storage vault below it and a stair between them, with no sizes, so
every number except the plot is an estimate, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..15 and z = 0 is its front edge. y = 0 is the main floor's walking
level (floor blocks at y = -1), as the watch tower; the vault is below, at
negative y.

## Design

Second design (v2, Dec 2026): the user asked for "a little more flair but
not extreme". The plain front-gabled hall of the first design is replaced by
a cross-gabled hall with a taller portal bay; the vault below keeps its
place and its stair.

- **Massing**: a T in plan. The **hall** (outer walls x 2..12, z 3..10,
  11 x 8; 9 x 6 inside) has a 45-degree deepslate-tile gable with its ridge
  along x (eaves to the front and back, gables to the sides), ridge y 11.
  Behind it the **portal bay** (outer walls x 3..11, z 10..14, 9 x 5; 7 x 3
  inside; its front wall is the hall's back wall) stands taller: walls
  y 0..9 and its own 45-degree gable with the ridge along z at y 15, so its
  front gable rises out of the hall roof and the two roofs cross.
- **Walls**: a 2-row cobblestone plinth, stone bricks, diorite quoins on
  every corner (every other 2 rows). The hall has a diorite band on its
  wall top (y 6); the bay a polished-blackstone-brick band (y 9), its Nether
  trim.
- **Front**: a dark-oak door on the centre line (x 7) in diorite jambs
  under a chiseled head, sheltered by a small gabled deepslate hood (one
  block out, y 3..4) on two diorite corbels; a torch either side; a glass
  window under a chiseled head either side (x 4 and 10, y 2..3).
- **Forecourt**: cobbled, x 3..11, z 0..2: cobblestone with a
  polished-andesite path to the door and a stone-brick kerb, a lantern post
  on each front corner; the dirt path runs on out to the lane.
- **Windows**: two in each hall side wall (z 5 and 8, y 2..3), a 2-wide
  window in each hall side gable (y 8..9) under chiseled heads; a lancet
  (y 2..5) in each bay side wall; a purple-stained-glass round (plus-shaped)
  window in each bay gable, centred on y 13, the only hint of the portal
  from outside.
- **Buttresses**: a two-step buttress (7 and 4 high) on each bay side wall
  (z 13) and a one-step buttress (6 high) either side of the portal on the
  bay's back wall (x 5 and 9, z 15); stone bricks on a cobblestone foot,
  weathered with polished-blackstone-brick stairs.
- **Inside the hall**: two dark-oak tie beams along z (x 5 and 9) at the
  wall top with a hanging lantern under each; the travel kit on the right
  wall: two chests (fire-resistance potions, gold armour), a brewing stand
  and an armour stand.
- **Arch into the bay**: the hall's back wall opens x 4..10 under a diorite
  arch (`parts.arch`: head y 5, chiseled key, deepslate-brick springers);
  in the opening a row of polished blackstone brick stairs is the one step
  up onto the dais.
- **Portal** (in the bay): a polished blackstone brick dais (x 4..10,
  z 11..13, blocks on y 0, walking level y 1). The obsidian frame is 5 wide
  and 6 tall, the portal sheet 3 x 4 inside it (one size up from the
  smallest 2 x 3), plane along x at z 13 against the bay's back wall,
  centred on x 7 (frame x 5..9, y 0..5); its bottom row is sunk in the dais,
  so the portal is entered straight from the dais. The 14 frame blocks are
  obsidian; the 4 corners are crying obsidian, decorative only. Round the
  frame a pointed arch of polished blackstone bricks: jambs x 4 and 10
  (y 1..5), a stepped point over the frame (stairs outside, upside-down
  stairs inside, y 6..8) with a gilded-blackstone keystone at y 8 and the
  cells under the point left open. A soul lantern on a 1-high blackstone
  post on each front corner of the dais, and a lantern on a chain from
  under the bay ridge over the dais.
- **Stair**: a straight 1-wide flight of 6 polished diorite stairs along the
  hall's left wall (x 3): the top tread (z 5, y -1) is flush with the main
  floor beside the door, the bottom tread (z 10) sits on the vault floor,
  with the landing at z 11 (under the bay). 3 clear rows over every tread.
  On the main floor the opening (x 3, z 6..8) has a stone-brick wall rail
  along its open side (x 4) and across its far end (x 3, z 9). In the vault
  the flight's open side is a solid deepslate-brick wall (x 4, z 5..8) and a
  rail on a block at z 9, so the flight runs in a walled slot.
- **Vault**: under the whole footprint (walls on x 2..12, z 3..14; inside
  x 3..11, z 4..13), walking level y -6 on a polished deepslate floor
  (y -7) over a stone-brick slab (y -8); 4 clear rows (y -6..-3) under a
  stone-brick ceiling (y -2), which with the main floor (y -1) is 2 thick.
  Four hanging lanterns. Where the vault's wall line runs outside the
  building (beside the bay) its top row is under the grass.
  - **Chests**: double chests 2 high, nine pairs, contents suggested on the
    vault plan: right wall (x 11): netherrack and blackstone; basalt, soul
    sand and soul soil; nether quartz and glowstone dust; nether bricks and
    magma blocks. Back wall (z 13): nether wart, fungi, crimson and warped
    stems; blaze rods, magma cream and ghast tears; gold nuggets and ingots
    (bartering). Front wall (z 4): ancient debris, netherite scrap and
    ingots; portal spares (obsidian, flint and steel). Barrels 2 high in the
    back corners for overflow.
  - **Work row** (front wall): a drop-off barrel, a blast furnace (ancient
    debris to netherite scrap) and a smithing table (netherite upgrades).
  - **Display island** (x 6..8, z 7..10, the middle of the vault): a front
    row of netherrack, blackstone and a magma block; a row of nether wart
    growing on soul sand sunk in the floor; quartz block, glowstone and
    polished basalt; a back row of ancient debris, a netherite block and
    gilded blackstone. A clear aisle at least 1 wide all round it.
- **Glow**: lanterns, soul lanterns, torches, glowstone, magma and the portal
  at the render's subtle glow (`glow=0.40`).

## What changed from the first design

| | First design (v1) | This design (v2) |
|---|---|---|
| Massing | one 13 x 12 box, front-facing gable, ridge y 15 | 11 x 8 hall (ridge along x, y 11) + 9 x 5 portal bay (ridge along z, y 15): cross gable |
| Portal | 3 x 4, free-standing at z 10 on a flat blackstone pad, both sides open | 3 x 4 against the bay's back wall (z 13) on a one-step dais, under a pointed blackstone arch with a gilded key |
| Trim | diorite only | diorite on the hall, polished blackstone bricks on the bay (band, dais, arch, buttress caps), purple gable windows |
| Front | plain door, torches, dirt path | gabled hood on corbels, cobbled forecourt with an andesite path |
| Buttresses | none | two-step on the bay sides, one-step either side of the portal |
| Vault | 11 x 10 inside, ten chest pairs, a 5 x 3 island under the portal | 9 x 10 inside, nine chest pairs (crimson/warped wood merged with wart and fungi), a 3 x 4 island in the middle |
| Blocks | 1,787 exported | 1,741 exported |

## Decisions

- **Separate from the lava house's portal room**: this is its own module and
  plot. The lava house variant stays as it is.
- **Replaces the first design**: v2 is the module's design, not a variant;
  the first design is in the git history and the comparison sheet sent with
  it.
- **Portal size**: 3 x 4 inside (the brief: standard or slightly larger), so
  it reads as the bay's centrepiece and two players can step in side by
  side, while it still takes only 14 obsidian.
- **Portal against the back wall**: the bay is only 3 deep inside, so the
  frame stands against its back wall and is entered from the front; a
  player arriving from the Nether steps out forward onto the dais. (The
  first design kept 3 rows clear behind a free-standing frame.)
- **Bottom row sunk in the dais**: no extra step into the portal itself.
- **Stair by the door**: the flight starts beside the door and runs along the
  left wall, so the vault is reached without crossing the portal floor; it
  lands under the bay.
- **Smaller vault**: the vault follows the hall's narrower walls (11 wide
  instead of 13), so one chest pair less and a smaller island; storage can
  grow by adding chest rows on the island's sides if needed.
- **Survival**: every block is obtainable in survival. Crying obsidian
  (corners), gilded blackstone (keystone and display), ancient debris and the
  netherite block are the rarer ones; the corners can be plain obsidian, the
  keystone a chiseled stone brick, and the display blocks can be added as
  they are found.
- **Labels**: the chest contents are suggestions, labelled on the vault plan;
  in game, item frames or signs on the chests would carry them.
- **3D files frame**: no site is chosen, so the files are in the plot frame,
  as the watch tower's: X and Z count from the plot's north-west corner, the
  door faces north (-Z), the main floor is at the ward's Y 93 (pad Y 92), the
  vault's walking level is Y 87 and its slab Y 85, so the paste corner is
  plot corner X, Y 85, plot corner Z. Dig the plot out to Y 85 first.
  `WALK_Y` and `PLOT_CORNER` in `export_nether_portal.py` move it once a site
  is chosen.
- **What the 3D files hold**: the hall, the bay, the vault and the plot's
  grass pad with the forecourt and path, not the gravel context strip. The
  armour stand is an entity and is not exported (the placement note lists
  it).

## Constants (all in `nether_portal_kit.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 16 (one plot) | USER (the style's plot module) |
| HX0, HX1, HZ0, HZ1 | hall x 2..12, z 3..10 (11 x 8) | ESTIMATE |
| WALL_TOP, BASE_ROWS, QUOIN_ROWS | 6, 2, 2 | ESTIMATE |
| OVERHANG, ROOF_Y, RIDGE_Y | 1, 7, 11 | ESTIMATE, COUNT |
| BEAM_XS, BEAM_LANTERN_Z | x 5 and 9; z 7 | ESTIMATE |
| FRONT_WIN_XS, SIDE_WIN_ZS, WIN_Y, WIN_H | x 4, 10; z 5, 8; y 2..3 | ESTIMATE |
| GABLE_WIN_ZS, GABLE_WIN_Y | z 6..7; y 8..9 | COUNT, ESTIMATE |
| DOOR_HOOD_Y | 3 (hood y 3..4, z 2) | ESTIMATE |
| BX0, BX1, BZ0, BZ1 | bay x 3..11, z 10..14 (9 x 5) | ESTIMATE |
| BAY_TOP, BAY_ROOF_Y, BAY_RIDGE_Y | 9, 10, 15 | ESTIMATE, COUNT |
| BAY_GABLE_WIN, LANCET_Z, LANCET_Y, LANCET_H | y 13; z 12; y 2..5 | ESTIMATE |
| ARCH_X0, ARCH_X1, ARCH_H | x 4..10; head y 5 | COUNT, ESTIMATE |
| BUTTRESS_SIDE_Z, BUTTRESS_SIDE_H, BUTTRESS_BACK_XS, BUTTRESS_BACK_H | z 13; 7 and 4; x 5, 9; 6 | ESTIMATE |
| PORTAL_IN_W, PORTAL_IN_H, FRAME_W, FRAME_H | 3, 4; 5, 6 | ESTIMATE, COUNT |
| PORTAL_Z, FX0..FX1, FY0..FY1 | 13; x 5..9; y 0..5 | COUNT |
| DAIS, DAIS_Y, STEP_Z | x 4..10, z 11..13; y 0; z 10 | COUNT, ESTIMATE |
| CORNERS, SURROUND_X, SURROUND_KEY_Y | crying obsidian (decorative); x 4, 10; y 8 | ESTIMATE, COUNT |
| DAIS_LANTERNS, CHAIN_LANTERN | (4, 11), (10, 11); x 7, z 11, y 9 | COUNT, ESTIMATE |
| VX0..VZ1, VAULT_DEPTH, VB, VAULT_TOP | x 2..12, z 3..14; 6; walking level y -6; last clear row y -3 | COUNT, ESTIMATE |
| CHEST_STACK | 2 | ESTIMATE |
| STAIR_X, STAIR_BOTTOM_Z, STAIR_TREADS, STAIR_TOP_Z, HEADROOM | x 3; z 10; 6; z 5; 3 | ESTIMATE, COUNT |
| CHESTS | nine double-chest pairs and their contents | ESTIMATE |
| DROP_OFF, BLAST, SMITHING, BARRELS | (5, 4), (6, 4), (7, 4); four back-corner barrels | ESTIMATE |
| ISLAND, DISPLAY_ROWS, WART_Z | x 6..8, z 7..10; three rows of three; z 8 | ESTIMATE |
| VAULT_LANTERNS | four, on the ceiling | ESTIMATE |
| KIT_CHESTS, BREWING, ARMOUR | (11, 5..6); (11, 8); (11, 9) | ESTIMATE |
| COURT, LAMP_POSTS | x 3..11, z 0..2; (3, 0), (11, 0) | ESTIMATE |
| TRIM, TRIM_STAIRS | polished blackstone bricks (and stairs) | ESTIMATE |
| WALK_Y, PLOT_CORNER (`export_nether_portal.py`) | 93 (ward walking level), (0, 0) = plot frame | ESTIMATE (no site chosen) |

Open questions: where the hall goes (the 3D files are in the plot frame until
then); whether the portal should be the smallest 2 x 3 or larger still; item
frames or signs on the vault chests; a hopper drop-off from the portal floor
into the vault.

## Renders

`python -m blockrender scenes/greymantle/nether-portal/nether_portal.py` writes, in `out/`:

- `nether_portal_iso.png`, `nether_portal_iso_rear.png`: the hall and its
  portal bay from the front-left and the back-right;
- `nether_portal_front.png`: front elevation with a height ruler;
- `nether_portal_plan_main.png`: the main floor and the bay, cut at y 4;
- `nether_portal_plan_vault.png`: the vault, cut at y -2, every chest pair
  labelled with its contents;
- `nether_portal_section_stair.png`: section along the stair (cut at x 3,
  seen from the left): the 6 treads from the portal floor to the vault;
- `nether_portal_section_portal.png`: section across the portal bay (cut at
  z 11, seen from the front): the portal face on under its pointed arch,
  the vault below;
- `nether_portal_cutaway_hall.png`: the portal floor in 3D, the hall cut at
  y 4 and the bay at its wall top, roofs, front and left walls off, looking
  through the arch at the portal;
- `nether_portal_cutaway_vault.png`: the vault in 3D, cut open.

## 3D files

`python scenes/greymantle/nether-portal/export_nether_portal.py [OUT_DIR]`
writes, in `out/nether_portal_3d/`: `nether_portal.litematic`,
`nether_portal.nbt`, `nether_portal_viewer.html` (a self-contained browser
viewer with a layer slider) and `nether_portal_placement.txt` (the paste
corner). 1,741 blocks, box 16 x 24 x 16, paste corner X 0, Y 85, Z 0 in the
plot frame (see Decisions).

## Checks

`python -m unittest scenes/greymantle/nether-portal/test_nether_portal.py`:
the frame is 14 obsidian round a 3 x 4 sheet of portal blocks, sunk in the
dais with the step up to it, the cell in front of the portal is reached from
the door and the back wall stands behind it, the pointed arch has its jambs,
keystone and open point, the bay ridge stands above the hall ridge and
everything stays on the plot, the stair passes `parts.check_stair` (6
treads, 3 clear rows, landings clear), a player walks from the door down
into the vault on stairs only, the stair opening is railed, every chest and
the work row are in place, the display island holds every Nether material
the brief names and has a clear aisle all round.
