# Nether portal hall

A standalone greymantle module: a stone hall that houses a working Nether
portal on its main floor, and below it a storage vault for Nether materials,
reached by a stair from the portal floor. It is a module of its own on one
16 x 16 plot, separate from the lava house's "With the Nether portal room"
variant (`portal_room.md`), which puts a 4 x 5 portal in the lava house's
upper storey.

Materials come from `scenes/greymantle/styles/greymantle.json` (light
colourway: stone bricks weathered with cracked and mossy ones, cobblestone
plinth, polished diorite accent, chiseled stone-brick heads, deepslate-tile
roof, dark oak timber) through castlekit's `Style`, `Roles`, `Canvas` and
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

- **Hall**: outer walls x 1..13, z 3..14 (13 x 12; 11 x 10 inside), a 3-deep
  forecourt in front with a dirt path and two lantern posts. Walls y 0..7: a
  2-row cobblestone plinth, stone bricks, diorite quoins on the corners every
  other 2 rows and a diorite band on the wall top (y 7). A dark-oak door on
  the centre line (x 7) in diorite jambs under a chiseled head, a torch on
  each side. Glass-pane windows 1 wide, 2 tall (y 2..3) under chiseled heads:
  three in each side wall, two in the front and two in the back.
- **Roof**: a 45-degree deepslate-tile gable with its ridge along z, so the
  gable faces the front; eaves and verges overhang 1, eaves at y 8, a full
  ridge row at y 15. Each gable has a small round (plus-shaped) window and a
  chiseled stone brick above it. Inside, two dark-oak tie beams (z 6 and 12)
  at the wall top carry hanging lanterns.
- **Portal** (main floor): an obsidian frame 5 wide and 6 tall, the portal
  sheet 3 x 4 inside it (one size up from the smallest 2 x 3), plane along x
  at z 10, centred on x 7 (frame x 5..9). The frame's bottom row is sunk in
  the floor (y -1), so the portal is entered straight from the floor at y 0.
  The 14 frame blocks are obsidian; the 4 corners are crying obsidian, which
  is decorative only (a portal frame does not need corners; plain obsidian
  works the same). The frame stands on a pad of polished blackstone bricks
  (x 4..10, z 9..11) with a soul lantern on a 2-high blackstone post either
  side. Behind the portal three rows stay clear (z 11..13) for the arrival
  side; both sides are reachable round the frame.
- **Travel kit** (main floor, right wall): two chests (fire-resistance
  potions, gold armour, spare flint and steel), a brewing stand and an armour
  stand.
- **Stair**: a straight 1-wide flight of 6 polished diorite stairs along the
  left wall (x 2): the top tread (z 5, y -1) is flush with the main floor
  beside the door, the bottom tread (z 10) sits on the vault floor, with the
  landing at z 11. 3 clear rows over every tread. On the main floor the
  opening (x 2, z 6..8) has a stone-brick wall rail along its open side
  (x 3) and across its far end (x 2, z 9). In the vault, the flight's open
  side is a solid deepslate-brick wall (x 3, z 5..8) and a rail on a block
  at z 9, so the flight runs in a walled slot and nobody falls off it.
- **Vault**: under the whole hall (walls on the hall's wall line), walking
  level y -6 on a polished deepslate floor (y -7) over a stone-brick slab
  (y -8); 4 clear rows (y -6..-3) under a stone-brick ceiling (y -2), which
  with the main floor (y -1) is 2 thick. Five hanging lanterns.
  - **Chests**: double chests 2 high, ten pairs, contents suggested on the
    vault plan: right wall (x 12): netherrack and blackstone; basalt, soul
    sand and soul soil; nether quartz and glowstone dust; nether bricks and
    magma blocks. Back wall (z 13): nether wart and fungi; blaze rods, magma
    cream and ghast tears; gold nuggets and ingots (bartering); crimson and
    warped wood. Front wall (z 4): ancient debris, netherite scrap and ingots;
    portal spares (obsidian, flint and steel). Barrels 2 high in the corners
    for overflow.
  - **Work row** (front wall): a drop-off barrel, a blast furnace (ancient
    debris to netherite scrap) and a smithing table (netherite upgrades).
  - **Display island** (x 5..9, z 8..10, under the portal): a front row of
    netherrack, blackstone, a quartz block, glowstone and a magma block; a
    row of nether wart growing on soul sand sunk in the floor; a back row of
    polished basalt, nether bricks, ancient debris, a netherite block and
    gilded blackstone. Aisles 2 to 3 wide round it.
- **Glow**: lanterns, soul lanterns, torches, glowstone, magma and the portal
  at the render's subtle glow (`glow=0.40`).

## Decisions

- **Separate from the lava house's portal room**: this is its own module and
  plot. The lava house variant stays as it is.
- **Portal size**: 3 x 4 inside (the brief: standard or slightly larger), so
  it reads as the hall's centrepiece and two players can step in side by
  side, while it still takes only 14 obsidian.
- **Bottom row sunk**: as in the lava house's portal room, the frame's bottom
  row is in the floor, so there is no step up into the portal.
- **Stair by the door**: the flight starts beside the door and runs along the
  left wall, so the vault is reached without crossing the portal pad, and the
  portal floor keeps its middle clear.
- **Survival**: every block is obtainable in survival. Crying obsidian
  (corners), gilded blackstone, ancient debris and the netherite block are the
  rarer ones; the corners can be plain obsidian and the display blocks can be
  added as they are found.
- **Labels**: the chest contents are suggestions, labelled on the vault plan;
  in game, item frames or signs on the chests would carry them.
- **3D files frame**: no site is chosen, so the files are in the plot frame,
  as the watch tower's: X and Z count from the plot's north-west corner, the
  door faces north (-Z), the main floor is at the ward's Y 93 (pad Y 92), the
  vault's walking level is Y 87 and its slab Y 85, so the paste corner is
  plot corner X, Y 85, plot corner Z. Dig the plot out to Y 85 first.
  `WALK_Y` and `PLOT_CORNER` in `export_nether_portal.py` move it once a site
  is chosen.
- **What the 3D files hold**: the hall, the vault and the plot's grass pad
  with the path, not the gravel context strip. The armour stand is an entity
  and is not exported (the placement note lists it).

## Constants (all in `nether_portal_kit.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 16 (one plot) | USER (the style's plot module) |
| HX0, HX1, HZ0, HZ1 | x 1..13, z 3..14 (13 x 12) | ESTIMATE |
| WALL_TOP, BASE_ROWS, QUOIN_ROWS | 7, 2, 2 | ESTIMATE |
| OVERHANG, ROOF_Y, RIDGE_Y | 1, 8, 15 | ESTIMATE, COUNT |
| BEAM_ZS, BEAM_LANTERN_XS | z 6 and 12; x 4 and 10 | ESTIMATE |
| WIN_ZS, WIN_XS, WIN_Y, WIN_H, GABLE_WIN | z 6, 9, 12; x 4, 10; y 2..3; y 10..11 | ESTIMATE |
| PORTAL_IN_W, PORTAL_IN_H, FRAME_W, FRAME_H | 3, 4; 5, 6 | ESTIMATE, COUNT |
| PORTAL_Z, FX0..FX1, FY0..FY1 | 10; x 5..9; y -1..4 | ESTIMATE, COUNT |
| CORNERS | crying obsidian (decorative) | ESTIMATE |
| PAD, POSTS, POST_H | x 4..10, z 9..11; (4, 10), (10, 10); 2 | COUNT, ESTIMATE |
| VAULT_DEPTH, VB, VAULT_TOP | 6; walking level y -6; last clear row y -3 | ESTIMATE, COUNT |
| CHEST_STACK | 2 | ESTIMATE |
| STAIR_X, STAIR_BOTTOM_Z, STAIR_TREADS, STAIR_TOP_Z, HEADROOM | x 2; z 10; 6; z 5; 3 | ESTIMATE, COUNT |
| CHESTS | ten double-chest pairs and their contents | ESTIMATE |
| DROP_OFF, BLAST, SMITHING, BARRELS | (4, 4), (5, 4), (6, 4); five corner barrels | ESTIMATE |
| ISLAND, DISPLAY_FRONT, DISPLAY_BACK, WART_Z | x 5..9, z 8..10; two rows of five; z 9 | ESTIMATE |
| VAULT_LANTERNS | five, on the ceiling | ESTIMATE |
| KIT_CHESTS, BREWING, ARMOUR | (12, 4..5); (12, 7); (12, 8) | ESTIMATE |
| LAMP_POSTS | (3, 1), (11, 1) | ESTIMATE |
| WALK_Y, PLOT_CORNER (`export_nether_portal.py`) | 93 (ward walking level), (0, 0) = plot frame | ESTIMATE (no site chosen) |

Open questions: where the hall goes (the 3D files are in the plot frame until
then); whether the portal should be the smallest 2 x 3 or larger still; item
frames or signs on the vault chests; a hopper drop-off from the portal floor
into the vault.

## Renders

`python -m blockrender scenes/greymantle/nether-portal/nether_portal.py` writes, in `out/`:

- `nether_portal_iso.png`, `nether_portal_iso_rear.png`: the hall from the
  front-left and the back-right;
- `nether_portal_front.png`: front elevation with a height ruler;
- `nether_portal_plan_main.png`: the main floor, cut at y 3;
- `nether_portal_plan_vault.png`: the vault, cut at y -2, every chest pair
  labelled with its contents;
- `nether_portal_section_stair.png`: section along the stair (cut at x 2,
  seen from the left): the 6 treads from the portal floor to the vault;
- `nether_portal_section_portal.png`: section through the portal's plane
  (cut at z 10, seen from the front), the vault below;
- `nether_portal_cutaway_hall.png`, `nether_portal_cutaway_vault.png`: the
  portal floor and the vault in 3D, cut open.

## 3D files

`python scenes/greymantle/nether-portal/export_nether_portal.py [OUT_DIR]`
writes, in `out/nether_portal_3d/`: `nether_portal.litematic`,
`nether_portal.nbt`, `nether_portal_viewer.html` (a self-contained browser
viewer with a layer slider) and `nether_portal_placement.txt` (the paste
corner). 1,787 blocks, box 16 x 24 x 16, paste corner X 0, Y 85, Z 0 in the
plot frame (see Decisions).

## Checks

`python -m unittest scenes/greymantle/nether-portal/test_nether_portal.py`:
the frame is 14 obsidian round a 3 x 4 sheet of portal blocks, both sides of
the portal are reachable, the stair passes `parts.check_stair` (6 treads,
3 clear rows, landings clear), a player walks from the door down into the
vault on stairs only, the stair opening is railed, every chest, the work row
and the display island are in place, and the display holds every Nether
material the brief names.
