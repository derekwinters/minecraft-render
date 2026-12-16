# Watch tower

A frontier sentry outpost in the greymantle style (light colourway: stone
bricks weathered with cracked and mossy ones, cobblestone base, polished
diorite accent, deepslate-brick second accent, chiseled stone-brick heads,
deepslate tile roof, spruce and dark oak timber). Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles`, `Canvas` and `parts`, as the ward keep does; nothing in the castle
folder changes.

This is a **design proposal**: the brief was "a watch tower / sentry outpost"
with no sizes, so every number except the plot and the roof posts' height
(stated by the user: one log higher than first proposed) is an estimate, ready
to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..15 and z = 0 is its front edge (the gate). y = 0 is the ground
walking level (ground blocks at y = -1), so a block's y is its height above the
ground.

## Design

- **Plot**: one 16 x 16 plot. A low stone wall stands on the plot edge, and the
  tower stands in the back-right of the yard (x, z 7..13), so the front and
  left of the plot are the yard. The renders show a gravel strip outside the
  plot for context only.
- **Tower**: 7 x 7, a 1-thick stone-brick shell (5 x 5 inside each storey),
  31 tall to the top of the roof finial. Three cobblestone rows at the foot and
  a battered foot one block out all round (a full cobblestone ring, then a
  ring of cobblestone stairs). Diorite quoins on the corners, every other 2
  rows, and a deepslate-brick band at each floor line.
- **Storeys**: 7 floor to floor, 5 clear rows over a 2-thick floor (stone
  bricks with a spruce plank finish): guard room (floor y 0), bunk room
  (y 7), armoury (y 14), then the lookout deck (y 21).
  - Guard room: a dark oak door in the middle of the front face, with diorite
    jambs, a chiseled head and a torch on each side; a spruce-stair bench, a
    crafting table and a furnace, a chest and a barrel, a hanging lantern.
  - Bunk room: three red beds, each with a chest at its foot, and a hanging
    lantern.
  - Armoury: two armour stands, an anvil and a grindstone, a fletching table,
    two chests and a barrel, and a hanging lantern.
- **Ladder**: one ladder shaft on the back wall in the back-right inner corner
  (x 12, z 12), from the guard room through a hole in each floor and up
  through the deck.
- **Arrow slits**: 1 wide and 3 tall from 1 above each floor, with a chiseled
  head; one per face in the guard room (none over the door), two per face on
  the upper storeys.
- **Lookout**: the platform is corbelled out 1 block on every side (9 x 9) on
  a ring of upside-down deepslate-brick stairs, with a deepslate-brick deck
  edge. The parapet alternates merlons (2 rows and a diorite slab) and crenels
  (1 row and a diorite slab, chest high). The front-left corner is the
  **signal brazier**: a lit campfire on a hay bale (Minecraft makes it a signal
  fire with a tall smoke column). The other three corners carry lantern
  pinnacles. Four dark oak posts, 5 logs tall (y 21..25), at the corners of the
  7 x 7 walk carry a deepslate-tile pyramid roof (rings 7, 5, 3, 1, one row
  each, eaves at y 26)
  with a spruce fence finial; the brazier and the parapet stay open to the
  sky. The **bell** hangs from the roof's underside on the centre line.
- **Yard**: the wall is a cobblestone row, two stone-brick rows, then merlons
  and crenels with diorite slab coping (4.5 tall to the merlon tops), with a
  lantern pinnacle on each corner. The gate in the front wall is 3 wide on the
  door's line: three spruce fence gates between deepslate-brick posts under a
  dark oak lintel, a lantern on each post end. A dirt path runs from outside
  the gate to the door.
  - **Well** (front-left): a 3 x 3 cobblestone head round a water shaft 3 deep,
    two spruce fence posts, a chain and a small spruce gable roof.
  - **Lean-to supply shed** (back-left): dark oak posts and a spruce stair roof
    falling from the back wall to the front; hay bales, a log pile, a chest and
    barrels, and a hanging lantern.
  - A **water trough** (two water cauldrons) against the left wall, a
    **woodpile** against the right wall and two **lantern posts** beside the
    path.
- **Glow**: lanterns, torches and the campfire at the render's subtle glow
  (`glow=0.40`).

## Decisions

- **Tower size**: 7 x 7 (the brief's smallest), so each storey is 5 x 5 and
  the tower, its batter and its overhang fit the plot with room for a yard in
  front and on the left. An odd width puts the door, the bell and the roof's
  apex on one centre line.
- **Ladder, not stairs**: a stair in a 5 x 5 room takes most of the floor; one
  ladder shaft keeps each storey usable.
- **Roof over the walk only**: the roof covers the 7 x 7 walk inside the
  parapet, so the brazier's smoke and the parapet are under open sky and the
  lookout can still see out over the merlons.
- **Openings and shadows**: in the front elevation the front and back slits
  line up, so that view (only) puts a dark `polished_blackstone` stand-in in
  each back-face slit. It is not part of the design or the 3D files.
- **3D files frame**: no site is chosen, so the files are in the plot frame:
  X and Z count from the plot's north-west corner, the gate faces north (-Z),
  and the walking level is the ward's Y 93 (pad Y 92), like the ward's plot
  modules. The well shaft reaches Y 89, so the paste corner is plot corner X,
  Y 89, plot corner Z. `WALK_Y` and `PLOT_CORNER` in `watch_tower_export.py`
  move it once a site is chosen.
- **What the 3D files hold**: the outpost and its grass pad with the path, not
  the gravel context strip or the slit stand-ins. The two armour stands are
  entities and are not exported (the placement note lists them).

## Constants (all in `watch_tower.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 16 (one plot) | USER (the style's plot module) |
| TOWER_W, TOWER_X0, TOWER_Z0 | 7, 7, 7 (tower x, z 7..13) | ESTIMATE |
| WALL_T, BATTER, BATTER_ROWS, BASE_ROWS, QUOIN_ROWS | 1, 1, 2, 3, 2 | ESTIMATE |
| STOREY_CLEAR, FLOOR_T, STOREY_H | 5, 2, 7 | ESTIMATE (FLOOR_T from the style), COUNT |
| STOREYS, FLOORS, DECK_Y | 3; 0, 7, 14; 21 | ESTIMATE, COUNT |
| DOOR_COL | 3 (x 10) | ESTIMATE |
| SLIT_UP, SLIT_H, SLIT_COLS | 1, 3; one per face (guard room), two per face above | ESTIMATE |
| OVERHANG, PARAPET | 1 (9 x 9 platform), 2 | ESTIMATE |
| ROOF_CLEAR, ROOF_W, ROOF_Y, ROOF_RINGS | 5 (posts y 21..25), 7, 26, 4 | USER (one log higher than the first proposal's 4), ESTIMATE, COUNT |
| FINIAL, TOP_Y | 1, 30 (top face at 31) | ESTIMATE, COUNT |
| LADDER | (12, 12), on the back wall | ESTIMATE |
| YARD_WALL_H | 3 rows plus merlons and coping | ESTIMATE |
| GATE_X, GATE_POST_H | x 9..11, 4 | ESTIMATE |
| WELL, WELL_DEPTH | x, z 2..4, 3 deep | ESTIMATE |
| SHED, SHED_FRONT_H | x 1..4, z 12..14; 3 | ESTIMATE |
| TROUGH, WOODPILE, LAMP_POSTS | (1, 9..10); x 14, z 1..4, 2 high; (7, 4), (13, 4) | ESTIMATE |
| SECTION_Z | 10, the tower's centre line (view only) | COUNT |
| PLAN_CUT, GROUND_CUT, LOOKOUT_CUT | 3 above each storey floor; y 2; y 25 (view only) | ESTIMATE, COUNT |
| ROSE | gate faces north (view only, matches the export) | ESTIMATE |
| WALK_Y, PLOT_CORNER (`watch_tower_export.py`) | 93 (ward walking level), (0, 0) = plot frame | ESTIMATE (no site chosen) |

Open questions: where the outpost goes (the 3D files are in the plot frame
until then); whether the tower should be taller or wider (9 x 9 gives 7 x 7
rooms but leaves less yard); a trapdoor over the ladder hatch; a stable stall
or a horse in the shed.

## Renders

`python -m blockrender scenes/greymantle/watch-tower/watch_tower.py` writes, in `out/`:

- `watch_tower_iso.png`: the outpost from the front-left;
- `watch_tower_iso_rear.png`: from the back-right;
- `watch_tower_front.png`: front elevation with a height ruler;
- `watch_tower_plan_ground.png`: the yard and the guard room, cut at y 2;
- `watch_tower_plan_bunk.png`, `watch_tower_plan_armoury.png`: the bunk room
  and the armoury, cut 3 above their floors through the slits;
- `watch_tower_plan_lookout.png`: the lookout platform, cut at y 25 under the
  roof;
- `watch_tower_section.png`: the back half seen from the front, cut on the
  tower's centre line: the floors, the ladder and the bell;
- `watch_tower_cutaway.png`: the same back half in 3D from the front-left.

## 3D files

`python scenes/greymantle/watch-tower/watch_tower_export.py [OUT_DIR]` writes,
in `out/watch_tower_3d/`: `watch_tower.litematic`, `watch_tower.nbt`,
`watch_tower_viewer.html` (a self-contained browser viewer with a layer
slider) and `watch_tower_placement.txt` (the paste corner). 1,592 blocks, box
16 x 35 x 16, paste corner X 0, Y 89, Z 0 in the plot frame (see Decisions).
