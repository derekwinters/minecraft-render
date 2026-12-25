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
every number except the plot, its 2-block border with the path on its outer
block and the vault's extent (the whole plot, stated by the user) is an estimate, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..15 and z = 0 is its front edge. y = 0 is the main floor's walking
level (floor blocks at y = -1), as the watch tower; the vault is below, at
negative y. As on every greymantle plot (the plot rules: `BORDER` and
`USABLE` in `butcher/butcher_kit.py`, "every plot has a 2-block border" in
`scenes/jarngard/README.md`), the plot's 2-block border is the walkway and
everything above ground stands on the usable 12 x 12 (x, z 2..13). Since v5
the border's outer block (x or z 0, 15) is dirt path, the plot's half of the
2-wide path between two plots, and the rest of it is grass.

## v5: grass border, path on the outer block

The user (Dec 2026): "The paths are only 2 blocks wide, but we reserve 4
blocks for larger paths if desired. That's only 2 blocks around each chunk.
You have 4 blocks within a chunk. I do want that spacing. Just not on the
ground with gravel or anything else. Just grass except the outer block."
So the building and its 2-block spacing are unchanged, and only the ground
in the border changes: v4 drew the whole border as a gravel lane; now the
outer ring (x or z 0, 15) is **dirt path** (`PATH_RING`, `PATH_ROLE`: the
style's `path` role, the block of the 2-wide paths in
`scenes/jarngard/ward2/ward2_kit.py`, where each plot gives local 0 and 15
to the path, "1 + 1 = 2 wide", and "all paths dirt, 2 wide" is the user's
rule) and the inner ring is **grass** (`BORDER_ROLE`). The 3-wide andesite
path from the door runs on across the grass ring (z 1) to the path ring
(`DOOR_LINK`), as the butcher's and the logging hut's door paths run out to
the plot's path; set `DOOR_LINK = False` to grass it over. The vault's top
row on the plot edge is under the path ring, so nothing of it shows. The
renders' context strip outside the plot shows the neighbouring plot's path
ring (the other half of the 2-wide path) and then grass.

## Design

Pulled in from the plot edge (v4, Dec 2026): the user said "I think we also
need to shrink the building a little. It goes all the way to the full back
of the chunk and I have walkways around all my buildings." v3 reached the
plot's back row (the back buttresses on z 15, the bay's eaves on z 15) and
its side buttresses and verges stood on x 1 and 13, so the building is now
a little smaller and everything above ground stays on the usable 12 x 12
inside the 2-block border, as the butcher, apothecary and tavern do:
the hall is 9 x 6 (was 11 x 8), the portal bay 7 x 5 (was 9 x 5) with the
portal's arch jambs in its side walls, both ridges one lower (10 and 14);
the portal, its frame, dais and arch, the stair and the vault are kept.
The cobbled forecourt became a one-row apron on the usable's front row, the
border in front of it is the walkway. Margins to the plot edge: 2 at the front
(eaves, hood, apron), 2 at the back (back eaves and buttresses on z 13),
2 on the left (verge and side buttress on x 2) and 3 on the right (the
build is centred on x 7, so the right buttress and verge end on x 12).

Vault widened (v3, Dec 2026): the user said "The vault is underground it
should take the whole chunk." The vault's walls now stand on the plot edge
(x 0..15, z 0..15, 14 x 14 inside) at the same depth, with twice the
storage; the building above, the stair and its landing are unchanged.

Second design (v2, Dec 2026): the user asked for "a little more flair but
not extreme". The plain front-gabled hall of the first design is replaced by
a cross-gabled hall with a taller portal bay; the vault below keeps its
place and its stair.

- **Massing**: a T in plan. The **hall** (outer walls x 3..11, z 3..8,
  9 x 6; 7 x 4 inside) has a 45-degree deepslate-tile gable with its ridge
  along x (eaves to the front and back, gables to the sides), ridge y 10.
  Behind it the **portal bay** (outer walls x 4..10, z 8..12, 7 x 5; 5 x 3
  inside; its front wall is the hall's back wall) stands taller: walls
  y 0..9 and its own 45-degree gable with the ridge along z at y 14, so its
  front gable rises out of the hall roof and the two roofs cross.
- **Walls**: a 2-row cobblestone plinth, stone bricks, diorite quoins on
  every corner (every other 2 rows). The hall has a diorite band on its
  wall top (y 6); the bay a polished-blackstone-brick band (y 9), its Nether
  trim.
- **Front**: a dark-oak door on the centre line (x 7) in diorite jambs
  under a chiseled head, sheltered by a small gabled deepslate hood (one
  block out, z 2, y 3..4) on two diorite corbels; a torch either side; a
  glass window under a chiseled head either side (x 4 and 10, y 2..3).
- **Border and apron**: the plot's 2-block border is the walkway round the
  building: dirt path on its outer block (x or z 0, 15), grass on the inner
  ring, crossed at the door by the andesite path (x 6..8, z 1). On the usable's front row (z 2) a cobbled
  apron x 2..12 with a polished-andesite path to the door and a stone-brick
  end under each of the two lantern posts (x 2 and 12); grass on the rest
  of the usable 12 x 12.
- **Windows**: a 2-wide window in each hall side wall (z 5..6, y 2..3) under
  a 2-wide window in each hall side gable (y 7..8), under chiseled heads; a
  lancet (y 2..5) in each bay side wall (z 10); a purple-stained-glass round
  (plus-shaped) window in each bay gable, centred on y 12, the only hint of
  the portal from outside.
- **Buttresses**: a two-step buttress (7 and 4 high) on each bay side wall
  (z 11, out to x 2 and 12) and a one-step buttress (6 high) either side of
  the portal on the bay's back wall (x 5 and 9, z 13); stone bricks on a
  cobblestone foot, weathered with polished-blackstone-brick stairs.
- **Inside the hall**: two dark-oak tie beams along z (x 5 and 9) at the
  wall top with a hanging lantern under each; the travel kit on the right
  wall (x 10, z 4..7): two chests (fire-resistance potions, gold armour), a
  brewing stand and an armour stand.
- **Arch into the bay**: the hall's back wall opens x 5..9 under a diorite
  arch (`parts.arch`: head y 5, chiseled key, deepslate-brick springers);
  in the opening a row of polished blackstone brick stairs is the one step
  up onto the dais.
- **Portal** (in the bay): a polished blackstone brick dais (x 5..9,
  z 9..11, blocks on y 0, walking level y 1). The obsidian frame is 5 wide
  and 6 tall, the portal sheet 3 x 4 inside it (one size up from the
  smallest 2 x 3), plane along x at z 11 against the bay's back wall,
  centred on x 7 (frame x 5..9, y 0..5); its bottom row is sunk in the dais,
  so the portal is entered straight from the dais. The 14 frame blocks are
  obsidian; the 4 corners are crying obsidian, decorative only. Round the
  frame a pointed arch of polished blackstone bricks: jambs x 4 and 10
  (y 1..5, set in the bay's side walls since v4), a stepped point over the frame (stairs outside, upside-down
  stairs inside, y 6..8) with a gilded-blackstone keystone at y 8 and the
  cells under the point left open. A soul lantern on a 1-high blackstone
  post on each front corner of the dais, and a lantern on a chain from
  under the bay ridge over the dais.
- **Stair**: a straight 1-wide flight of 6 polished diorite stairs along the
  hall's left wall (x 4): the top tread (z 5, y -1) is flush with the main
  floor beside the door, the bottom tread (z 10) sits on the vault floor,
  with the landing at z 11 (under the bay). 3 clear rows over every tread.
  On the main floor the opening (x 4, z 6..7) has a stone-brick wall rail
  along its open side (x 5); its far end is the hall's back wall (z 8),
  under which the flight runs on (its footing block is cut for the
  headroom). In the vault the flight's open side is a solid deepslate-brick
  wall (x 5, z 5..8) and a rail on a block at z 9, so the flight runs in a
  walled slot.
- **Vault**: under the whole plot (walls on the plot edge, x 0..15,
  z 0..15; inside x 1..14, z 1..14, 14 x 14), walking level y -6 on a
  polished deepslate floor (y -7) over a stone-brick slab (y -8); 4 clear
  rows (y -6..-3) under a stone-brick ceiling (y -2). Under the building the
  main floor (y -1) sits on the ceiling, 2 thick; outside it the ceiling is
  under the grass border and pad, the door path and the apron (y -1), and the
  walls' top row round the plot edge is under the path ring, so nothing of the
  vault shows above ground. The hall and bay walls stand on a cobblestone footing row
  (y -1) on the ceiling.
  - **Stair slot**: the flight runs in a walled slot: the deepslate-brick
    wall on its right (x 5) and, on its left, a 3-thick wall (x 1..3,
    z 4..10) under the hall's left wall (a strip beside the flight would be
    dead space). The landing (z 11) opens into the back of the vault.
  - **Pillars**: two deepslate-brick pillars (deepslate-tile foot,
    polished-diorite cap) under the hall's front wall: its centre (x 7,
    z 3) and its right corner (x 11, z 3). (v3's third, under the back right
    corner, would now stand in the display island.)
  - **Chests**: double chests 2 high, eighteen pairs, six on each of the
    front, right and back walls, contents suggested on the vault plan.
    Right wall (x 14, front to back): netherrack; blackstone and polished
    blackstone; basalt and smooth basalt; soul sand and soul soil; nether
    quartz and quartz blocks; glowstone and glowstone dust. Back wall (z 14,
    left to right): nether bricks; magma blocks and magma cream; nether wart
    and wart blocks; crimson and warped stems and planks; fungi, roots, vines
    and shroomlights; blaze rods and blaze powder. Front wall (z 1, left to
    right, under the border): ghast tears and fire charges; gold nuggets
    and ingots (bartering); barter loot (pearls, string, crying obsidian);
    ancient debris and netherite scrap; netherite ingots and upgrade
    templates; portal spares (obsidian, flint and steel). Overflow barrels
    2 high in the four corners.
  - **Work row** (left wall, at the stair foot, z 11..13): a drop-off barrel,
    a blast furnace (ancient debris to netherite scrap) and a smithing table
    (netherite upgrades).
  - **Display island** (x 8..11, z 6..9, 4 x 4, beside the stair slot): a
    front row of netherrack, blackstone, a magma block and nether bricks; a
    row of nether wart growing on soul sand sunk in the floor; quartz block,
    glowstone, polished basalt and a shroomlight; a back row of ancient
    debris, a netherite block, gilded blackstone and crying obsidian. Aisles
    2 wide all round it (x 6..7 between it and the stair slot).
  - **Aisles**: at least 1 clear row in front of every chest, the work row
    and the barrels, all reached on foot from the stair foot; six hanging
    lanterns on the ceiling.
- **Glow**: lanterns, soul lanterns, torches, glowstone, magma and the portal
  at the render's subtle glow (`glow=0.40`).

## What changed from the earlier designs

v4 pulls the building in from the plot edge for the walkway:

| | v3 | v4 (this design) |
|---|---|---|
| Above ground | x 1..13, z 0..15 (buttresses x 1, 13 and z 15; bay eaves z 15; lantern posts z 0) | x 2..12, z 2..13: inside the usable 12 x 12 (2-block border, the plot rules) |
| Hall | 11 x 8 (x 2..12, z 3..10), ridge y 11 | 9 x 6 (x 3..11, z 3..8), ridge y 10 |
| Portal bay | 9 x 5 (x 3..11, z 10..14), 7 x 3 inside, ridge y 15 | 7 x 5 (x 4..10, z 8..12), 5 x 3 inside, ridge y 14; the portal arch's jambs in its side walls |
| Portal | 3 x 4 in a 5 x 6 frame at z 13 | unchanged, at z 11 |
| Front | cobbled forecourt x 3..11, z 0..2, lantern posts at z 0 | walkway on z 0..1 (v5: dirt path on z 0, grass on z 1); a cobbled apron x 2..12 on z 2, lantern posts at its ends |
| Stair | along x 3, z 5..10 | along x 4, z 5..10 (runs on under the hall's back wall) |
| Vault | under the whole plot | unchanged; the stair wall 3 thick (x 1..3), two pillars, the island moved to x 8..11 |
| Blocks | 2,295 exported | 2,134 exported |

| | First design (v1) | Second design (v2) |
|---|---|---|
| Massing | one 13 x 12 box, front-facing gable, ridge y 15 | 11 x 8 hall (ridge along x, y 11) + 9 x 5 portal bay (ridge along z, y 15): cross gable |
| Portal | 3 x 4, free-standing at z 10 on a flat blackstone pad, both sides open | 3 x 4 against the bay's back wall (z 13) on a one-step dais, under a pointed blackstone arch with a gilded key |
| Trim | diorite only | diorite on the hall, polished blackstone bricks on the bay (band, dais, arch, buttress caps), purple gable windows |
| Front | plain door, torches, dirt path | gabled hood on corbels, cobbled forecourt with an andesite path |
| Buttresses | none | two-step on the bay sides, one-step either side of the portal |
| Vault | 11 x 10 inside, ten chest pairs, a 5 x 3 island under the portal | 9 x 10 inside, nine chest pairs (crimson/warped wood merged with wart and fungi), a 3 x 4 island in the middle |
| Blocks | 1,787 exported | 1,741 exported |

v3 changes only the vault:

| | v2 | v3 (this design) |
|---|---|---|
| Vault extent | under the footprint: walls x 2..12, z 3..14, 9 x 10 inside | the whole plot: walls x 0..15, z 0..15, 14 x 14 inside (stated by the user: whole chunk) |
| Depth | floor y -6, 4 clear | unchanged |
| Chests | nine pairs on the right, back and front walls | eighteen pairs, six each on the front, right and back walls |
| Work row | front wall (z 4), beside the stair's nook | left wall at the stair foot (x 1, z 11..13) |
| Island | 3 x 4, x 6..8, z 7..10 | 4 x 4, x 7..10, z 6..9 (a fourth column: nether bricks, shroomlight, crying obsidian) |
| Supports | the cellar walls under the hall walls | a 2-thick wall beside the stair under the hall's left wall, three pillars under the others |
| Blocks | 1,741 exported | 2,295 exported |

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
- **Vault under the whole plot (v3)**: the user asked for the vault to take
  the whole chunk, so its walls stand on the plot edge at the same depth
  (nothing forced a change). Its ceiling stays at y -2 under the path ring,
  the grass and the apron, so it shows nowhere above ground. Storage stays on the
  walls (six chest pairs a wall) so the middle stays open round the island;
  the left wall carries the work row at the stair foot instead of chests,
  since the stair and the wall beside it take most of it.
- **Supports**: Minecraft needs none, but a hall standing on an open
  14 x 14 ceiling looks wrong in the cutaways, so the hall's left wall stands
  on the 3-thick wall beside the stair and two modest pillars stand under
  its front wall; its back wall and the bay's walls stand on the open
  ceiling over the island and the back aisle.
- **Walkway margin (v4)**: the plot rule shared by the butcher, apothecary,
  tavern and bank (usable 12 x 12 inside a 2-block border) is applied
  to everything above ground, overhangs and buttresses included. The
  building keeps its look and its portal, and shrinks only where it has to:
  2 off the hall's width and depth, 2 off the bay's width.
- **Forecourt cut to an apron (v4)**: the forecourt stood on the plot's
  front two rows, now the walkway, so only its usable row is kept, as a
  cobbled apron with the path to the door; the lantern posts moved to its
  ends.
- **Portal arch in the bay walls (v4)**: a 7-wide bay is the narrowest that
  keeps the 5-wide frame; the arch's jambs and lowest steps take the place
  of the side walls' blocks in the frame's plane, so the arch reads as
  before from inside the bay.
- **Hall cutaway**: the narrower opening hid the portal, so the cutaway also
  takes the arch's head off (cut at y 4) and looks down a little more.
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
  plot corner X, Y 85, plot corner Z. The vault takes the whole plot, so
  dig the whole 16 x 16 plot out to Y 85 first.
  `WALK_Y` and `PLOT_CORNER` in `export_nether_portal.py` move it once a site
  is chosen.
- **What the 3D files hold**: the hall, the bay, the vault and the plot's
  ground row (the dirt path ring, the grass, the door path and the apron),
  not the context strip outside the plot. The
  armour stand is an entity and is not exported (the placement note lists
  it).

## Constants (all in `nether_portal_kit.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 16 (one plot) | USER (the style's plot module) |
| BORDER, USABLE | 2; usable x, z 2..13 (12 x 12) | USER (the plot rules; convention from `butcher/butcher_kit.py` and `scenes/jarngard/README.md`) |
| PATH_RING, PATH_ROLE | 1 (the outer block, x or z 0, 15); `path` (dirt path) | USER (v5: paths 2 wide, 1 per plot; dirt as in `scenes/jarngard/ward2/ward2_kit.py`) |
| BORDER_ROLE | `pad` (grass) on the rest of the border | USER (v5: "just grass except the outer block") |
| DOOR_LINK | True: the andesite door path crosses the grass ring (z 1) | ESTIMATE (as the butcher's door path) |
| CONTEXT | 2 (view only): the neighbour's path ring, then grass | ESTIMATE |
| HX0, HX1, HZ0, HZ1 | hall x 3..11, z 3..8 (9 x 6) | ESTIMATE |
| WALL_TOP, BASE_ROWS, QUOIN_ROWS | 6, 2, 2 | ESTIMATE |
| OVERHANG, ROOF_Y, RIDGE_Y | 1, 7, 10 | ESTIMATE, COUNT |
| BEAM_XS, BEAM_LANTERN_Z | x 5 and 9; z 6 | ESTIMATE |
| FRONT_WIN_XS, SIDE_WIN_ZS, WIN_Y, WIN_H | x 4, 10; z 5..6; y 2..3 | ESTIMATE |
| GABLE_WIN_ZS, GABLE_WIN_Y | z 5..6; y 7..8 | COUNT, ESTIMATE |
| DOOR_HOOD_Y | 3 (hood y 3..4, z 2) | ESTIMATE |
| BX0, BX1, BZ0, BZ1 | bay x 4..10, z 8..12 (7 x 5) | ESTIMATE |
| BAY_TOP, BAY_ROOF_Y, BAY_RIDGE_Y | 9, 10, 14 | ESTIMATE, COUNT |
| BAY_GABLE_WIN, LANCET_Z, LANCET_Y, LANCET_H | y 12; z 10; y 2..5 | ESTIMATE |
| ARCH_X0, ARCH_X1, ARCH_H | x 5..9; head y 5 | COUNT, ESTIMATE |
| BUTTRESS_SIDE_Z, BUTTRESS_SIDE_H, BUTTRESS_BACK_XS, BUTTRESS_BACK_H | z 11; 7 and 4; x 5, 9 (z 13); 6 | COUNT, ESTIMATE |
| PORTAL_IN_W, PORTAL_IN_H, FRAME_W, FRAME_H | 3, 4; 5, 6 | ESTIMATE, COUNT |
| PORTAL_Z, FX0..FX1, FY0..FY1 | 11; x 5..9; y 0..5 | COUNT |
| DAIS, DAIS_Y, STEP_Z | x 5..9, z 9..11; y 0; z 8 | COUNT, ESTIMATE |
| CORNERS, SURROUND_X, SURROUND_KEY_Y | crying obsidian (decorative); x 4, 10; y 8 | ESTIMATE, COUNT |
| DAIS_LANTERNS, CHAIN_LANTERN | (5, 9), (9, 9); x 7, z 9, y 9 | COUNT, ESTIMATE |
| VX0..VZ1 | walls x 0..15, z 0..15 (14 x 14 inside) | USER (stated by the user: whole chunk) |
| VAULT_DEPTH, VB, VAULT_TOP | 6; walking level y -6; last clear row y -3 | ESTIMATE (kept from v2), COUNT |
| STAIR_WALL, PILLARS | x 1..3, z 4..10; (7, 3), (11, 3) | ESTIMATE |
| CHEST_STACK | 2 | ESTIMATE |
| STAIR_X, STAIR_BOTTOM_Z, STAIR_TREADS, STAIR_TOP_Z, HEADROOM | x 4; z 10; 6; z 5; 3 | ESTIMATE, COUNT |
| CHESTS | eighteen double-chest pairs and their contents | ESTIMATE |
| DROP_OFF, BLAST, SMITHING, BARRELS | (1, 11), (1, 12), (1, 13); barrels in the four corners | ESTIMATE |
| ISLAND, DISPLAY_ROWS, WART_Z | x 8..11, z 6..9; three rows of four; z 7 | ESTIMATE |
| VAULT_LANTERNS | six, on the ceiling | ESTIMATE |
| KIT_CHESTS, BREWING, ARMOUR | (10, 4..5); (10, 6); (10, 7) | ESTIMATE |
| COURT, LAMP_POSTS | apron x 2..12, z 2; (2, 2), (12, 2) | ESTIMATE, COUNT |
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
- `nether_portal_plan_main.png`: the main floor and the bay, cut at y 4,
  with the plot edge and the usable 12 x 12 dashed, the path ring and the grass
  border round it;
- `nether_portal_plan_vault.png`: the vault under the whole plot, cut at
  y -2, every chest pair labelled with its contents;
- `nether_portal_section_stair.png`: section along the stair (cut at x 4,
  seen from the left): the 6 treads from the portal floor to the vault;
- `nether_portal_section_portal.png`: section across the portal bay (cut at
  z 9, the vault at z 11, seen from the front): the portal face on under its
  pointed arch, the vault below with the stair foot and the work row;
- `nether_portal_cutaway_hall.png`: the portal floor in 3D, the hall and the
  arch cut at y 4 and the bay at its wall top, roofs, front and left walls off, looking
  through the arch at the portal;
- `nether_portal_cutaway_vault.png`: the vault in 3D, cut open.

## 3D files

`python scenes/greymantle/nether-portal/export_nether_portal.py [OUT_DIR]`
writes, in `out/nether_portal_3d/`: `nether_portal.litematic`,
`nether_portal.nbt`, `nether_portal_viewer.html` (a self-contained browser
viewer with a layer slider) and `nether_portal_placement.txt` (the paste
corner). 2,134 blocks, box 16 x 23 x 16, paste corner X 0, Y 85, Z 0 in the
plot frame (see Decisions).

## Checks

`python -m unittest scenes/greymantle/nether-portal/test_nether_portal.py`:
the frame is 14 obsidian round a 3 x 4 sheet of portal blocks, sunk in the
dais with the step up to it, the cell in front of the portal is reached from
the door and the back wall stands behind it, the pointed arch has its jambs,
keystone and open point, the bay ridge stands above the hall ridge,
everything above ground stays on the usable 12 x 12 (v4) and the 2-block
border is dirt path on the outer ring and grass on the inner one, but for the
andesite door path (v5), the stair passes `parts.check_stair` (6
treads, 3 clear rows, landings clear), a player walks from the door down
into the vault on stairs only, the stair opening is railed (or closed by the hall's back wall), the vault's
walls stand on the plot edge with its ceiling and slab whole, outside the
building the ground row is the path ring, the grass or the apron with nothing of the
vault above it, every chest and the work row are in place and the cell in
front of each (eighteen pairs, the work row) is reached on foot, the display island holds every Nether material
the brief names and has a clear aisle all round.
