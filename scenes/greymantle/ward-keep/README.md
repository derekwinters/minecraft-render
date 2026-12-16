# Ward keep

A quick concept of a tall keep tower in the modular castle's ward stone style
(the `greymantle` style, light colourway: stone bricks weathered with cracked
and mossy ones, cobblestone base course, polished diorite accent, deepslate
brick second accent, chiseled stone-brick heads, deepslate tile roof), the same
materials as the castle's curtain walls and ward buildings. Materials come from
`scenes/greymantle/styles/greymantle.json` through castlekit's `Style`,
`Roles`, `Canvas` and `parts`, as the ward stone bridge does; nothing in the
castle folder changes.

The design is approved (100-block keep). The full render set covers the
outside (front-left and back-right isos, front elevation), a plan per tier and
a roof plan, a section and a cutaway, and the 3D files (Litematica, structure
block, browser viewer and a placement note). The interior is the storey floors
only: no furnishings or stairs between storeys yet.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..31 and z = 0 is its front edge. y = 0 is the ground walking level
(ground blocks at y = -1), so a block's y is its height above the ground.

## Design

- **Plot**: a 2 x 2 plot, 32 x 32. The base is 24 x 24, centred, leaving a
  4-block free ring of grass round it inside the plot. The renders mark the plot
  edge with a dashed line and a gravel strip outside it (context only); a dirt
  path crosses the ring to the gate.
- **Height**: 100 blocks from the ground to the top of the beacon, spire
  included.
- **Setbacks**: every 24 blocks the shaft steps in 2 blocks per side: base
  24 x 24 (y 0..23), middle shaft 20 x 20 (y 24..47), upper shaft 16 x 16
  (y 48..71), spire drum 12 x 12 from y 72.
- **Storeys**: each tier holds two storeys, 12 floor to floor: 10 clear rows
  under a 2-thick slab (stone bricks with a spruce plank finish inside). The
  upper slab of each tier is the setback deck, so the walks sit on storey
  floors. Floor levels: 0, 12, 24, 36, 48, 60, and 72 (the spire walk). The
  ground storey's slab is below grade (y -2..-1), so the gate stays at grade. Each setback is a crenellated walk
  (merlons with diorite slab coping, one walk row inside the parapet) on the deck
  of the tier below, with a corner pinnacle and a lantern at each corner.
- **Detailing**: 3-wide corner pilasters on every face with diorite quoins on
  the arris; the panels between them recessed 1 block. A string course at each
  setback: a diorite band under a deepslate-brick deck edge. A cobblestone base
  course (2 rows) at the foot, a deepslate-brick plinth row on each upper tier.
  Arrow slits (3 tall) in the base. In the middle and upper shafts, a pair of
  Gothic windows on every face of every storey: a projecting diorite sill,
  glass 2 wide and 6 tall from 2 above the floor, a point of two upside-down
  diorite stairs (glass behind, half a block of glass at the apex) and a
  chiseled keystone, so the head reaches 8 above the sill; bare wall (the slab)
  above. The glass sits in the panel plane, with a 1-deep reveal inside.
- **Spire**: a 12 x 12 drum (y 72..85, stretched from 11 to 14 rows so the top
  stays at 100 with 24-tall tiers) with 2-wide, 8-tall belfry openings on each
  face and a diorite band, then a steep deepslate tile pyramid (rings 12, 10, 8 and 6
  wide, 3 rows each, y 86..97), ending on a 4 x 4 iron block layer (y 98) that
  carries the beacons (y 99, top face at 100). No battlement crown.
- **Gatehouse (ASSUMPTION)**: the user has not chosen between a plain door and a
  gatehouse. The concept shows a fortified gatehouse on the front face, kept
  inside the 24 x 24 footprint so the ring stays free: a 12-wide frontispiece
  flush with the corner pilasters (so it stands proud of the recessed panel),
  two 3-wide flanking towers with slits and merlons, a crenellated gate wall
  between them, a 4-wide diorite arch with keystones and springers, an iron-bar
  portcullis 1 block in and dark oak doors 3 in, torches either side. Set
  `GATEHOUSE = False` in the scene for the plain front.
- **Glow**: lanterns, torches and the beacon at the render's subtle glow
  (`glow=0.40`).

## Decisions

- **Beacon**: the shaft is even-width (24 wide, so 12 at the spire), so no single
  block sits on its centre line. The tip is a 2 x 2 of beacons on a 4 x 4 iron
  block layer: each beacon has the full 3 x 3 iron base it needs under it. A
  single beacon would sit half a block off centre.
- **Storey layout**: each storey is its 10 clear rows with its slab above, not
  below, so each tier's top slab doubles as the setback deck and the gate and
  ground floor stay at grade (the ground slab is below grade).
- **Base openings**: the arrow slits still fit (rows 6..8 in storey 1, 12..14 and
  18..20 in storey 2, all clear of the slabs at 10..11 and 22..23), so the base
  keeps slits on both storeys; the Gothic windows are in the middle and upper
  shafts only.
- **Window point**: a 2-wide opening cannot hold a true point, so the stairs
  narrow it to a half-block notch and a chiseled keystone over it carries the
  head to 8 above the sill.
- **Openings and shadows**: the interiors are real floors now, so the dark
  `shadow` blocks (`polished_blackstone`) are gone except where the background
  would show through: just inside the back face's slits and windows (they line
  up with the front ones in the front elevation) and behind the belfry openings
  of the hollow drum. The section is built without them. They are render
  stand-ins, not part of the design.
- **Library**: `beacon` and `iron_block` were added to the palette for the tip.
- **3D files frame**: no plot is chosen, so the files are in the plot frame:
  X and Z count from the 32 x 32 plot's north-west corner, the gate faces north
  (-Z), and the walking level is the ward's Y 93 (pad Y 92), like the ward's
  plot modules. The ground storey's slab is below grade, so the paste corner is
  plot corner X, Y 91, plot corner Z. `WALK_Y` and `PLOT_CORNER` in
  `keep_export.py` move it once a plot is chosen.
- **What the 3D files hold**: the keep and its plot's grass pad with the gate
  path. The render-only parts are left out: the gravel strip outside the plot
  and the dark `shadow` stand-ins behind the back openings.
- **Plans**: the ground storey is cut at y 3, through the gate passage under the
  arch (a cut through the slits at y 6..8 would hide the passage under the arch
  top); the middle and upper shafts are cut 5 above their lower storey's floor,
  through the windows' glass, so each also shows the setback walk below. The
  plans and the cutaway are built without the shadow stand-ins. The compass
  follows the export's placement (gate to the north).

## Constants (all in `keep_concept.py`)

| Constant | Value | Source |
|---|---|---|
| PLOT | 32 (2 x 2 plots) | USER |
| BASE | 24 | USER |
| RING | 4 | COUNT (USER: 4-block free ring) |
| TOTAL_HEIGHT | 100 (spire included) | USER |
| SETBACK_EVERY | 24 (tier height) | USER |
| SETBACK_STEP | 2 per side | USER (approved) |
| STOREY_H, FLOOR_T, CLEAR_H | 12, 2, 10 | USER |
| STOREYS_PER_TIER | 2 | COUNT |
| TIERS, SPIRE_INSET | 3, 6 | COUNT |
| WALL_T, PILASTER_W, QUOIN_ROWS, BASE_COURSE | 3, 3, 3, 2 | ESTIMATE |
| SLIT_COLS, SLIT_YS, SLIT_H | (4, 8, 15, 19), (6, 12, 18), 3 | ESTIMATE |
| WIN_W, WIN_H, WIN_SILL, WIN_REACH | 2, 6, 2, 8 | USER |
| WIN_COLS | middle (5, 13), upper (4, 10) | ESTIMATE |
| WIN_TIERS | middle and upper | ESTIMATE (slits fit the base) |
| GATEHOUSE | True | ASSUMPTION (door or gatehouse still open) |
| GATEHOUSE_W, GATE_TOWER_W, GATE_TOWER_H, GATE_WALL_H | 12, 3, 20, 14 | ESTIMATE |
| GATE_W, GATE_H, PORTCULLIS_IN, DOORS_IN | 4, 4, 1, 3 | ESTIMATE |
| SPIRE_DRUM, BELFRY_H | 14, 8 (were 11, 6) | ESTIMATE |
| SPIRE_TIP | 4 (iron layer) | COUNT |
| BEACON | 2 (2 x 2 beacons) | ESTIMATE (USER: a beacon at the tip) |
| SPIRE_W, PYR_Y, PYR_RINGS, PYR_STEEP | 12, 86, 4, 3 | COUNT |
| SECTION_Z | 16 (view only; also the cutaway's cut) | ESTIMATE |
| SCALE_PLAN, PLAN_CUTS | 40 px; 3 (ground), 5 (shafts) above the floor (view only) | ESTIMATE |
| ROSE | gate faces north (view only, matches the export) | ESTIMATE |
| WALK_Y, PLOT_CORNER (`keep_export.py`) | 93 (ward walking level), (0, 0) = plot frame | ESTIMATE (no plot chosen) |

Open questions: plain door or gatehouse; whether the 2 x 2 beacon tip is
wanted or a single off-centre beacon; stairs between storeys and furnishings;
which plot the keep goes on (the 3D files are in the plot frame until then).

## Renders

`python -m blockrender scenes/greymantle/ward-keep/keep_concept.py` writes, in `out/`:

- `ward_keep_iso.png`: the keep on its plot from the front-left;
- `ward_keep_iso_rear.png`: from the back-right (the plain back face);
- `ward_keep_front.png`: front elevation with a height ruler;
- `ward_keep_plan_ground.png`: ground storey plan, cut at y 3 through the gate
  passage;
- `ward_keep_plan_middle.png`, `ward_keep_plan_upper.png`: storeys 3 and 5,
  cut through the windows, over the setback walk below;
- `ward_keep_plan_roof.png`: the setback walks and the spire from above;
- `ward_keep_section.png`: the back half seen from the front: storey floors and
  levels, and the Gothic windows from inside;
- `ward_keep_cutaway.png`: the same back half in 3D from the front-left.

On the docs site the outside views are the "The keep" render group and the
plans, section, cutaway and 3D files the "Keep tower" module.

## 3D files

`python scenes/greymantle/ward-keep/keep_export.py [OUT_DIR]` writes, in
`out/ward_keep_3d/`: `ward_keep.litematic`, the structure-block pieces
`ward_keep_tile_0_{0,1,2}_0.nbt` (the keep is 102 tall, so the `.nbt` is split
into 48-high tiles), `ward_keep_viewer.html` (a self-contained browser viewer
with a layer slider) and `ward_keep_placement.txt` (the paste corner and the
tile corners). 17,228 blocks, box 32 x 102 x 32, paste corner X 0, Y 91, Z 0
in the plot frame (see Decisions).
