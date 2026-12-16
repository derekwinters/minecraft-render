# Palespire

The *palespire* style is a pale stone gothic castle look, built from one
reference picture the user supplied: two tall square towers of pale stone
joined by a lower, crenellated curtain wall. Each tower face has a deep
pointed-arch recess framed in dark stone, with a quatrefoil window and two
tall lancets; above the shaft a corbelled belfry with yellow-lit slits, a dark
cornice, and a cluster of deepslate tile spires: one on each corner turret,
pale turrets in the corners of a smaller central storey, and the tallest
spire in the middle.

It is a separate style from greymantle: its own palette (`roles.py`), its own
builder (`castle/castle.py`) and its own pages. "Palespire" is a working name.

On `main` the style holds two modules, both from the same builder:

- **Twin-tower castle** (`castle/`): the two towers and the curtain wall; a
  grey stone brick variant shows the other reading of the stone.
- **Tower**: one tower on its own, to reuse in other layouts.

Render and export with

```
python -m blockrender scenes/palespire/castle/castle_renders.py
python -m blockrender scenes/palespire/castle/castle_export.py
```

## Palette roles

Scenes ask for a role, never a block (`roles.py`). The default palette is
`pale`; `grey` is the variant.

| Role | `pale` (default) | `grey` (variant) | Used for |
|---|---|---|---|
| `wall` | quartz bricks | stone bricks | shafts, belfries, central storeys, curtain wall |
| `corner` | calcite | polished andesite | the corner strip up each shaft edge |
| `base` | stone bricks | tuff bricks | the 3-row plinth |
| `ledge` | polished andesite | polished tuff | the course on top of the plinth |
| `frame` | deepslate bricks | deepslate bricks | arch frames, belfry seams and cornice |
| `corbel` | deepslate brick stairs | deepslate brick stairs | upside-down corbels under the belfries |
| `trim` / `trim_corbel` | calcite / deepslate brick stairs | polished andesite / stone brick stairs | the curtain wall's band and machicolation corbels |
| `parapet` | stone bricks | cobblestone | crenellated parapet |
| `buttress_cap` | stone brick stairs | stone brick stairs | buttress steps |
| `roof` / `roof_stairs` | deepslate tiles / tile stairs | same | spires, eaves, roof decks |
| `finial` | chain | chain | the thin spike on every spire tip |
| `window_dark` | tinted glass | tinted glass | quatrefoils, lancets, slits, plinth openings, small holes |
| `window_lit` | yellow stained glass | yellow stained glass | belfry slits (light them from inside in game) |
| `floor`, `ladder` | spruce planks, ladder | same | interiors |
| `growth`, `ground` | oak leaves, grass | same | leafy growth at the foot, the plot |

Weathering (seeded): in `pale`, mossy stone bricks replace 22 % of the wall up
to y 4 and 6 % up to y 9, calcite 10 % everywhere; in `grey`, mossy stone
bricks low down and 10 % cracked stone bricks.

**Why quartz bricks.** The reference is lit by a low, warm evening sun, so
its stone reads pale pinkish beige while its shaded faces are neutral grey.
The style is meant to look pale, so the default uses warm off-white quartz
bricks with calcite; plain stone bricks (the `grey` variant) are the other
plausible reading of the same picture. Which one the build really uses is
open.

## Measurements

The only stated size is the tower base, **11 blocks wide (USER)**. Everything
else was measured in pixels in the reference (572 x 1024 px) and scaled to
that width. Sources: USER = stated by the user, COUNT = counted in the
picture, ESTIMATE = measured and scaled, or assumed.

**Scale.** The towers are seen corner-on, so both visible faces are
foreshortened. Left tower: front face 119 px (x 143 to 262), side face 95 px
(x 50 to 145); taking the two faces as one 11-block square seen at an angle
gives about 13.8 px per block vertically and 10.8 px per block across the
front face. Right tower (further away): faces 80 and 88 px, 10.8 px per block.
Heights below are from the ground line (y 735 px at the left tower, 700 px at
the right one).

| Constant (castle.py) | Value | Source | How it was measured |
|---|---|---|---|
| `TOWER_W` | 11 | USER | stated |
| `TOWER_D` | 11 | ESTIMATE | assumed square; both visible faces carry the same pattern |
| `SHAFT_H` | 22 (y 0-21) | ESTIMATE | ground to the belfry corbel: 295 px / 13.8 = 21.4 (left), 235 px / 10.8 = 21.7 (right) |
| `SHAFT_WALL` | 2 | ESTIMATE | assumed, so the 1-deep recess keeps a 1-thick back |
| `PLINTH_H` | 3 | ESTIMATE | 47 px / 13.8 = 3.4 |
| `PLINTH_HOLE_U`, `PLINTH_HOLE_Y` | x 2, 4, 6, 8; y 1-2 | COUNT / ESTIMATE | 4 openings per face (at 168, 190, 213, 233 px), 30 px tall |
| `LEDGE_Y` | 3 | ESTIMATE | ledge line at 688 px |
| `FRAME_U`, `RECESS_U` | frame at 1 and 9, recess 2-8 (7 wide) | ESTIMATE | frame lines at 1.6 and 9.6 of 11 (right reveal at 8.1-9.2 in the front face) |
| `RECESS_DEPTH` | 1 | ESTIMATE | right reveal 12 px on a side face at 8.6 px per block |
| `RECESS_Y0`, `RECESS_Y1` | 4, 17 (pointed head to y 20) | ESTIMATE | arch springs at about 470 px, apex at 440 px, just under the corbel |
| `LANCET_U`, `LANCET_Y` | x 4 and 6, y 6-12 | COUNT / ESTIMATE | two lancets with a mullion, 33 px across both; 97 px tall = 7 rows |
| `QUATREFOIL_Y`, `QUATREFOIL_ROWS` | y 14-17, rows 1-3-3-1 | ESTIMATE | 32 px wide (3), 42 px tall (4 rows) |
| `PUTLOG_U`, `PUTLOG_Y` | x 2 and 8, y 7-15 every other row | COUNT / ESTIMATE | a column of 5-6 small dark holes inside the recess edge (490-650 px) |
| `BELFRY_OVERHANG` | 1 (belfry 13 wide) | ESTIMATE | belfry face 135 px vs shaft face 119 px = 12.5 blocks |
| `BELFRY_H` | 5 pale rows (y 22-26), cornice y 27, eaves y 28 | ESTIMATE | corbel 440-450 px, dark cornice and eave band 345-365 px |
| `BELFRY_WIN_U` | 5 per face (one per corner turret, three between) | COUNT | |
| `BELFRY_WIN_Y` | y 23-26 | ESTIMATE | 357-427 px on the left tower, 45 px / 10.8 on the right: 4 rows |
| `BARTIZAN_W` | 3 | ESTIMATE | corner turret columns 145-178 px |
| `CORNER_SPIRE` | tip y 33 | ESTIMATE | outer spire tips at 275 px |
| `CENTRAL_W` | 7 | ESTIMATE | the central group's side spires sit 57 px either side of the tower axis: half-width 2.9 |
| `CENTRAL_H`, `CENTRAL_TURRET_*` | storey y 29-32, turrets to y 34, tips y 39 | ESTIMATE | pale walls 290-345 px, spire tips at 205 px |
| `MID_SPIRE*` | tip y 42 | ESTIMATE | 160 px (left, 41.7) and 248 px (right, 41.9) |
| `WALL_LEN` | 17 | COUNT / ESTIMATE | 4 bays with a slit and 5 buttresses (3 + 1 pattern); 188 px between the towers at about 10.3 px per block = 18 |
| `BAY` | 4 | COUNT | buttress pitch |
| `WALL_SETBACK` | 3 | ESTIMATE | the wall meets the right tower's side 1-2 blocks behind its front; set back 3 so the buttress feet come flush with the tower fronts |
| `WALL_T` | 3 | ESTIMATE | not visible; a 2-wide walk behind the parapet |
| `WALL_TOP`, `WALL_CORBEL_Y`, `MERLON_Y` | walk y 15, corbels y 13, merlons y 16 (wall 17 tall) | ESTIMATE | merlon tops 197 px above the ground (15.4 blocks at the wall's smaller scale); side by side with the render the wall top sits at 0.75-0.8 of the shaft |
| merlons | every other block | COUNT | about 10 merlons at a 20 px pitch |
| `SLIT_Y` | y 6-10 | ESTIMATE | 42 px tall, made 5 rows with the taller wall |
| `BUTTRESS_STEPS` | 1 deep to y 12, 2 to y 4, 3 to y 1, stairs on each | ESTIMATE | the stepped feet and shadows |
| `FLOORS` | walking surfaces y 4 and 15 | ESTIMATE | assumed: the plinth top and the curtain walk |

Totals: the twin-tower castle is 43 x 43 x 15 blocks with the overhangs and
5951 blocks (no ground); one tower is 2467 blocks.

## Decisions

- Pale quartz bricks by default, grey stone bricks as a variant (see above).
- All four tower faces are the same; on the faces that meet the curtain wall
  the recess is filled where the wall covers it, and a 1 x 2 doorway leads
  from each tower onto the walk.
- Interiors are simple: plank floors at the plinth top and the walk, the
  belfry floor, a ladder up the back-left corner and a second ladder from the
  belfry to the roof deck. The reference shows only the outside.
- The lancets' pointed tops and the column of small holes are simplified to
  1-block cells. The spire finials are chains.
- The grass plot is in the renders only; the 3D exports hold the build alone.
- A side-by-side sheet against the reference is made by
  `castle/compare_reference.py`, which is not a site scene because the
  reference picture is not in the repo.

## Open estimates

Everything except the tower width. The most useful corrections would be: the
shaft height (22), the curtain wall length (17) and height (17), how far the
wall is set back (3), the tower depth (11), and which stone the walls really
are.
