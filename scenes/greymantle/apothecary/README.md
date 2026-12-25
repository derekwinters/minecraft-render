# Apothecary

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward, on **one 16 x 16 plot** (one chunk). An **oast house** for
brewing:

- the **drying kiln**, the landmark, in the plot's back-east corner: a round
  stone drum 7 wide and two storeys high under a steep cone of deepslate tiles
  and a white calcite cowl with a vane. Below, the low vaulted stillroom: four
  cauldrons ringed round a sunken fire pit and a copper still whose pipe runs
  out through the east wall. Above, the slatted drying floor hung with herbs,
  reached by a curved stair that hugs the inside of the drum wall;
- the **shop range** at the front-west: a low single-storey rubble-stone range
  (7 x 5) under a hipped roof of deepslate tiles, with polished-andesite quoins
  and window surrounds and a stone door hood. It holds the potion shop and, in
  the back-west corner under a stone arch, the cleric's corner, where the one
  bed stands right beside the one brewing stand;
- the **herb garden**, walled, in the back-west corner between the range and
  the drum;
- **grass** left showing round them: a lawn east of the range, a strip along
  the front under the eaves and down the west side, and grass round the kiln's
  foot with a few flowers.

The first design copied the tavern and was rejected ("That's like exactly the
tavern"); the oast house started over. It then sprawled to about 31 x 29
blocks. The user plays on a Bedrock Realm locked to a 4-chunk simulation
distance and wants builds tight, so this version fits **everything above grade
on the plot's usable 12 x 12** inside the 2-block gravel lane border, the same
plot rules as the logging hut, the farmhouse cottage and the Nether portal hall
(USER). "Make the apothecary have a little grass too" (USER): about 40 of the
144 usable cells stay open grass. `apothecary_vs_tavern.png` shows the
apothecary on its plot beside the tavern at the same scale. Apart from the plot
rules and the one bed beside the one brewing stand, **every size is an
ESTIMATE** (the tagged constants in `apothecary_kit.py`). Built with the
style's roles (the **dark** colourway: deepslate-brick bands), Canvas and parts
from `scenes/greymantle/castlekit`; nothing in that folder changed.

## Files

| File | What it is |
|---|---|
| `apothecary_kit.py` | the constants, the role palette and `build()`; the walk, stair, cone and grass checks |
| `apothecary.py` | the twelve renders (below) |
| `export_apothecary.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/apothecary/` |
| `test_apothecary.py` | the plot (everything above grade on the usable 12 x 12, pad and lane, some grass left), one bed touching the one brewing stand, the arch, walk routes (incl. the curved stair), the round drum, the cone closing, the hipped roof, no timber or plaster, wart, mushrooms, stillroom, hanging things, glow and export checks |

```
python -m blockrender scenes/greymantle/apothecary/apothecary.py
python scenes/greymantle/apothecary/export_apothecary.py [OUT_DIR]
python -m unittest scenes/greymantle/apothecary/test_apothecary.py
```

Renders, all `out/*.png`; every one notes the footprint (one 16 x 16 plot,
usable 12 x 12, grass cells left):

- `apothecary_iso_front` (front-right, the hero view, with the pad, the lane
  and the plot's edge) and `apothecary_iso_rear` (back-left, over the herb
  garden);
- `apothecary_vs_tavern`, the comparison;
- `apothecary_front`, the elevation across the whole plot (x 0..15);
- the plans: `apothecary_plan_ground` (the whole plot, with the plot edge and
  the usable 12 x 12 dashed), `apothecary_plan_drying` (the kiln's drying
  floor) and `apothecary_plan_garden`;
- the cutaways: `apothecary_cutaway_shop`, `apothecary_cutaway_cleric` (a close
  view of the corner, from the back), `apothecary_cutaway_stillroom` and
  `apothecary_cutaway_drying`;
- `apothecary_section`, at z 10 through the kiln.

The kiln cutaways take away the front-west half of the drum wall (and its
corbels) rather than clipping a box, so the round room shows. The plans draw
the plants as flat carpets of their colour, because plant sprites vanish seen
from straight above (as on the food farm's plans).

## Layout (the plot frame)

x runs left to right along the front (east in game), y up (world Y), z into
the plot (south in game). The plot is x, z 0..15 from its north-west corner;
the lane border is x or z 0..1 and 14..15 (gravel), the usable area x, z 2..13
(grass, pad Y 92, walking level Y 93). The shop door faces north onto the
front lane.

```
z  2  G G G h P h G G G G G G      x 2..13 left to right
   3  G R R R D R R R G G L G      R range walls, D door, h hood brackets / pots
   4  G R a a . . l R G G G G      a arch, l display ledge, P path from the lane
   5  G R b . . . c S G G G G      b bed, B brewing stand, c counter, S shelves
   6  G R b B . . . S G G G G
   7  W R R R d N k K K G G G      d back door, N shelf niche, k kiln doorway, K drum
   8  W f f p p K K K K K G G      f cold frame, p path, W garden wall
   9  W f f p K K K K K K K G
  10  W e e p K K K K K K K G      e berries
  11  W n n p K K K K K K K C      n nether wart, C drip cauldron
  12  W n n o r K K K K K G G      o composter, r rain cauldron
  13  W W W W W W K K K G G G      G grass, L the soul lantern post
```

- **Shop range** (x 3..9, z 3..7, walls y 93..97): a cobblestone plinth and a
  rubble mix (cobblestone, stone, andesite, mossy stone bricks, stone bricks)
  on a cobblestone foundation course; polished-andesite quoins (long and short
  on alternate rows) and window surrounds; spruce floor y 92 and ceiling y 98.
  Its back wall at x 8..9 is the drum's front wall.
  - **Hipped roof**: deepslate tiles all round, half a block up per ring (a
    bottom slab, then a full tile) from the eaves one block out (x 2..10,
    z 2..8, y 98, on the usable edge) to the ridge (top y 100). No gable, no
    jetty, no timber, no plaster. It stops where it meets the drum.
  - **Door hood** (the porch, kept shallow): deepslate-tile slabs at y 96 over
    x 5..7, z 2 on polished-andesite brackets, the spruce **hanging sign**
    under it (2 clear rows below), potted plants either side of the door and a
    **soul lantern** hung from the eaves at x 8.
  - **Shop**: the door at x 6 under a flat andesite arch; a display ledge in
    the front window (x 8) with a potion in an item frame; the polished
    andesite **counter** (x 8, z 5) with a candle; potion shelves set into the
    east wall (x 9, z 5..6) and the back wall (x 7, z 7) with item frames; a
    lantern and herbs from the ceiling. The way behind the counter (z 6) leads
    to the **doorway into the kiln** (x 8, z 7) and the **back door** to the
    garden (x 6, z 7).
  - **The cleric's corner** (back-west, x 4..5, z 5..6), under an **arch** of
    upside-down stone-brick stairs across its front (x 4..5, z 4, y 95, a stone
    header over it to the ceiling, 2 clear rows under it). The **bed** (white)
    runs along the west wall (x 4, foot z 5, head z 6). The **brewing stand**
    (x 5, z 6) touches the bed's head: it is the cleric's job block and the
    only brewing stand in the build. A **candle** stands on a stone bracket
    over the bed's foot, and a small west window lights the bed.
- **Kiln drum** (a 7-wide circle, rows 3-5-7-7-7-5-3, centred x 9, z 10;
  x 6..12, z 7..13; y 93..102): stone bricks (weathered as the style) on a
  cobblestone plinth and foundation, deepslate-brick bands at the drying floor
  (y 97) and the top (y 102). Slit windows west and south on both storeys and
  east on the stillroom, and a **purple-glass oculus** (a plus of five) on the
  east face at y 99..101. The herb beams' ends show in the wall.
  - **Stillroom** (y 93..96, smooth-stone floor, 5 wide inside): a **campfire**
    sunk into the floor at the centre (y 92, on deepslate bricks), **ringed by
    four cauldrons** (water and potion); round them a one-wide walk from the
    doorway, west and back round to the **copper still** against the east wall
    under the stair's landing (a copper block with a cut-copper cap), its
    weathered-cut-copper **pipe** running out through the wall at y 95 over a
    drip cauldron outside (x 13, z 11); stone-brick corbels round the wall
    under the drying floor (the low vault); herbs hung from the slats.
  - **Curved stair**: 5 spruce treads round the front-east of the drum from
    the doorway (dx, dz from the centre: 0,-2; 1,-2; 1,-1; 2,-1; 2,0),
    y 93..97, landing at (2, 1) on the drying floor. Each tread is against the
    wall or one in at the circle's corners, each facing the next, with 3 clear
    rows over every tread. Barrels are stacked under the higher treads and a
    spruce railing guards the opening on the drying floor.
  - **Drying floor** (slats y 97, walking y 98; rows y 98..102): spruce
    trapdoors and slabs in alternate rows, a **copper grate** over the fire so
    the heat vents up. Three spruce beams cross the drum at y 102 with **herb
    bundles** (hanging roots) under them, 3 clear rows above the floor.
    Barrels of dried herbs and a chest stand on the west side with **cobwebs**
    over them, and a soul lantern hangs from a beam.
- **Cone** (y 103..106): it springs **flush from the drum wall** (no eave past
  the drum, as on real oast roundels, so the kiln stays inside the usable
  area): the 7-wide circle one row, then the 5-wide circle two rows, then 3 x 3
  one row. The wall rows are full tiles and the steps deepslate-tile stairs
  facing the axis. It is hollow and open to the drying floor.
- **Cowl** (y 107..108): calcite, 3 x 3, its **vent** open to the east, capped,
  with a spruce-fence **vane** (y 109..110) and a trapdoor blade on top. The
  cone is closed everywhere else.
- **Herb garden** (back-west, x 2..6, z 7..13; the wall a cobblestone row with
  a stone-brick wall coping, 2 high, on x 2 and z 13, meeting the drum):
  - a **glass cold frame** against the range (x 3..4, z 8..9: a glass lid) with
    **mushrooms on podzol** under it;
  - **sweet berries** (x 3..4, z 10); **nether wart on soul sand** (x 3..4,
    z 11..12);
  - a dirt path from the back door along the drum (x 5, z 8..11), a
    **composter** at its end and a **rain cauldron** against the drum (x 6,
    z 12).
- **Grass** (40 of the 144 usable cells): the front strip under the eaves
  (z 2) and the west strip (x 2, z 2..6); the east lawn (x 10..13, z 2..7) with
  a **soul lantern on a post** (x 12, z 3); grass round the kiln's foot east
  and behind it (x 11..13, z 7..13) with five flowers (allium, azure bluet,
  cornflower, oxeye daisy, lily of the valley).
- **Pad**: grass at Y 92 on the usable area, a dirt path from the front lane to
  the door (x 6, z 2), gravel in the 2-block lane border.

## What changed against the tavern

| | Tavern | Apothecary |
|---|---|---|
| Footprint | one 16 x 16 plot (since issue 124; first a 31 x 28 site), house 10 x 8 | one 16 x 16 plot, everything above grade on 12 x 12 |
| Massing | one rectangular block | two joined masses: a round drum 7 wide and a 7 x 5 range |
| Storeys | stone ground storey, jettied upper storey | a single-storey range; a two-storey drum |
| Roof | 45-degree gable, ridge along x | a steep cone to y 106 with a calcite cowl; a low hip (26.5 degrees, top y 100) |
| Walls | stone bricks below, dark-oak frame with calcite plaster above | rubble stone with polished-andesite quoins; stone-brick drum; no timber, no plaster |
| Chimney | stone stack on the west gable | none: the kiln vents through the copper grate, the cone and the cowl |
| Entrance | door under the jetty | a stone door hood |

## Constants (all in `apothecary_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| PLOT, BORDER, USABLE | 16, 2, x and z 2..13 (12 x 12) | USER (the plot rules) |
| GROUND | 93 (pad Y 92) | USER (as every plot module) |
| CONTEXT, SITE_X0..X1, SITE_Z0..Z1 | 0, 0..15, 0..15 | ESTIMATE (view only), COUNT |
| X0..X1, Z0..Z1 | 3..9, 3..7 (7 x 5) | ESTIMATE |
| RANGE_ROWS, CEIL_Y, PLINTH_ROWS | 5, 98, 1 | ESTIMATE, COUNT, ESTIMATE |
| HIP_OVERHANG, HIP_RINGS, RIDGE_TOP | 1, 3, 100 | ESTIMATE, COUNT, COUNT |
| KX, KZ | 9, 10 | ESTIMATE |
| DRUM_ROWS, CORE_ROWS | 3-5-7-7-7-5-3, 3-5-5-5-3 | ESTIMATE, COUNT |
| STILL_ROWS, F_DRY, DRY_ROWS, DRUM_TOP, BEAM_Y | 4, 98, 5, 102, 102 | ESTIMATE, COUNT, ESTIMATE, COUNT, COUNT |
| CONE, CONE_Y0, CONE_TOP | 7 x 1 row, 5 x 2 rows, 3 x 1 row; 103; 106 | ESTIMATE, COUNT, COUNT |
| COWL_Y, COWL_ROWS, COWL_CAP, VENT, VANE_ROWS | 107, 1, 108, east side, 2 | COUNT, ESTIMATE, COUNT, ESTIMATE, ESTIMATE |
| STAIR, HEADROOM, LANDING, RAILING | 5 treads (above), 3, (2, 1), 3 posts | ESTIMATE |
| CAULDRONS, STILL, PIPE_Y, DRIP, STILL_HERBS | 4 round the centre, (2, 1), 95, (13, 93, 11), 2 | ESTIMATE, ESTIMATE, ESTIMATE, COUNT, ESTIMATE |
| DOOR_X, BACK_DOOR_X, KILN_DOOR | 6, 6, (8, 7) | ESTIMATE, ESTIMATE, COUNT |
| WIN_ROWS, WIN_FRONT, WIN_WEST, OCULUS_Y, SLITS | 94..95; x 4, x 8; z 5; 100; west, back, east | ESTIMATE |
| HOOD_X, HOOD_Y | 5..7, 96 | ESTIMATE |
| COUNTER_Z, COUNTER_X, LEDGE_X, NICHE, EAST_SHELF_Z | 5, 8, 8, (7, 7), 5..6 | ESTIMATE |
| ALCOVE_X, ARCH_Z, ARCH_Y | 4..5, 4, 95 | ESTIMATE, COUNT, ESTIMATE |
| BED_X, BED_Z, BREW, CANDLE | 4, 5..6, (5, 6), (4, 96, 5) | ESTIMATE (one bed beside the brewing stand: USER, from the issue) |
| GARDEN_X0, GARDEN_Z1, GARDEN_WALL_ROWS | 2, 13, 2 | COUNT, COUNT, ESTIMATE |
| GARDEN_PATH_X, GARDEN_PATH_Z, FRAME | 5, 8..11, x 3..4 z 8..9 | ESTIMATE |
| BERRIES, WART_BED, RAIN, COMPOSTER | x 3..4 z 10; x 3..4 z 11..12; (6, 12); (5, 12) | ESTIMATE |
| LAWN_FLOWERS, LAMP | 5 flowers; (12, 3) | ESTIMATE |
| LIGHTS_MAX | 12 | ESTIMATE (the glow stays subtle: 7 light sources in the build) |

## 3D files

`export_apothecary.py` writes four files to `out/apothecary/`:
`apothecary.litematic`, `apothecary.nbt`, `apothecary_viewer.html` (with a
layer slider) and `apothecary_placement.txt`. No site is chosen, so the files
are in the **plot frame**, as the logging hut's and the Nether portal hall's:
X and Z count from the plot's north-west corner and Y is world Y (walking level
Y 93, pad Y 92). The box is the whole plot, **16 x 20 x 16** (Y 91..110), and
holds 814 blocks, including the pad and the lane. The only block below the pad
is the sunken fire pit, so the **paste corner = plot corner X, Y 91, plot
corner Z**. Every block exports to a vanilla block (the filled cauldrons as
water cauldrons). The 4 item frames are entities: the placement note lists
them to hang by hand.

## Decisions and open questions

- **One plot** (USER: a Realm at 4-chunk simulation distance): the kiln went
  from 9 to 7 wide, the range from 13 x 7 to 7 x 5 with the porch cut to a door
  hood, and the garden from a walled yard to a compact walled bed. The kiln
  shares its front wall with the range's back-east corner, so the two masses
  stay distinct without taking more ground.
- **Flush cone**: an eave past a 7-wide drum would need 9 x 9 and push the
  kiln to the plot's middle or past the usable edge, so the cone springs from
  the wall top. The cowl tops out 15 blocks above the ground (23 on the
  9-wide kiln), in proportion to the smaller drum.
- **Grass**: the lane border stays clear gravel; about 40 usable cells stay
  open grass (a test keeps it between 24 and half the usable area), mostly
  east of the range and round the kiln, where the front view sees it.
- **Stillroom walk**: with four cauldrons round the fire in a 5-wide room the
  walk is a one-wide path round the west and back to the still; the stair
  takes the front-east quarter.
- **Oast house, not a second tavern**: round against rectangular, a cone and a
  hip against a gable, and rubble with andesite quoins against timber and
  plaster.
- **Cleric's corner in the range, not the kiln**: the bed touches the brewing
  stand under the stone arch. It is the only brewing stand in the build, so a
  villager has one job block to claim.
- **Copper**: the palette's copper block, weathered cut copper, cut-copper
  stairs and copper grate were already there, so no library change was needed.
- **Rubble mix**: build-specific role overrides on the greymantle palette,
  chosen for the "rough, mossy" look.
- **Calcite** appears only in the cowl (a test checks this), so there is no
  plaster look.
- **Eerie touches**: soul lanterns under the eaves, on the drying floor and on
  the lawn post; herbs hung to dry; cobwebs; the purple oculus. The glow stays
  subtle, with 7 light sources in all.
- **Mushroom cover**: the mushrooms grow on podzol under the cold frame's
  glass lid. Mushrooms on podzol grow in any light, so the cover is for the
  look.
