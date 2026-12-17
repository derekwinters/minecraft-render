# Apothecary

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward. An **oast house** for brewing, L-shaped round a walled physic
garden:

- the **drying kiln**, the landmark: a round stone drum 9 wide and two storeys
  high under a steep cone of deepslate tiles and a white calcite cowl with a
  vane. Below, the low vaulted stillroom: four cauldrons ringed round a sunken
  fire pit and a copper still whose pipe runs out through the wall. Above, the
  slatted drying floor hung with herbs, reached by a curved stair that hugs the
  inside of the drum wall;
- the **shop range**: a low single-storey rubble-stone range under a hipped
  roof of deepslate tiles, with polished-andesite quoins and window surrounds
  and a deep stone porch. It holds the potion shop and, at the back, the
  cleric's stone alcove, where the one bed stands right beside the one brewing
  stand;
- the **physic garden** in the crook of the L.

The first design copied the tavern (a stone ground storey, a jettied
timber-and-plaster upper storey, a 45-degree gable and a side chimney). It was
rejected ("That's like exactly the tavern"), and this design starts over.
`apothecary_vs_tavern.png` shows the two side by side at the same scale. The
issue gave no measurements, so **every size is an ESTIMATE** (the tagged
constants in `apothecary_kit.py`). The concept's "about 9 wide" kiln and
"roughly 13 x 7" range are the user's rough sizes. The one bed beside the
brewing stand is from the issue. Built with the style's roles (the **dark**
colourway: deepslate-brick bands), Canvas and parts from
`scenes/greymantle/castlekit`; nothing in that folder changed.

## Files

| File | What it is |
|---|---|
| `apothecary_kit.py` | the constants, the role palette and `build()`; the walk, stair and cone checks |
| `apothecary.py` | the twelve renders (below) |
| `export_apothecary.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/apothecary/` |
| `test_apothecary.py` | one bed touching the one brewing stand, the alcove, walk routes (incl. the curved stair), the round drum, the cone closing, the hipped roof, no timber or plaster, wart, mushrooms, stillroom, hanging things, glow and export checks |

```
python -m blockrender scenes/greymantle/apothecary/apothecary.py
python scenes/greymantle/apothecary/export_apothecary.py [OUT_DIR] [X,Y,Z]
python -m unittest scenes/greymantle/apothecary/test_apothecary.py
```

Renders, all `out/*.png`:

- `apothecary_iso_front` (front-right, the hero view) and `apothecary_iso_rear`
  (back-left, over the garden);
- `apothecary_vs_tavern`, the comparison;
- `apothecary_front`, the elevation;
- the plans: `apothecary_plan_ground`, `apothecary_plan_drying` (the kiln's
  drying floor) and `apothecary_plan_garden`;
- the cutaways: `apothecary_cutaway_shop`, `apothecary_cutaway_cleric` (a close
  view of the alcove), `apothecary_cutaway_stillroom` and
  `apothecary_cutaway_drying`;
- `apothecary_section`, at z 6 through the kiln.

The kiln cutaways take away the front-west half of the drum wall (and its
corbels) rather than clipping a box, so the round room shows. The garden plan
draws the plants as flat carpets of their colour, because plant sprites vanish
seen from straight above (as on the food farm's plans).

## Layout (x left to right along the front, y up, z into the building)

- z = 0 is the range's front face; the porch stands in front of it (z -3..-1).
  In game x runs east and z south, so the shop door faces north, the kiln
  stands at the back-east and the garden lies to the south.
- **Site**: flat grass at y 63 (walking level y 64, a parameter), dirt below,
  x -5..25, z -9..19; a 3-wide dirt path to the porch, two oak trees.
- **Shop range** (x 0..12, z 0..6, walls y 64..68): a cobblestone plinth and
  a rubble mix (cobblestone, stone, andesite, mossy stone bricks, stone
  bricks) on a cobblestone foundation course; polished-andesite quoins (long
  and short on alternate rows) and window surrounds (sill, jambs, lintel);
  spruce floor y 63 and ceiling y 69.
  - **Hipped roof**: deepslate tiles all round, half a block up per ring (a
    bottom slab, then a full tile) from the eaves one block out (x -1..13,
    z -1..7, y 69) to the ridge slab (top y 71.5). No gable, no jetty, no
    timber, no plaster. It stops where it meets the drum.
  - **Porch** (x 3..7, z -3..-1): stone-wall piers on cobblestone, polished
    andesite lintels at y 67, a tile canopy with a slab eave at y 68. The
    spruce **hanging sign** hangs under the front lintel (2 clear rows below
    it) and a **soul lantern** from the canopy. Potted plants stand either
    side.
  - **Shop** (z 1..2): the door at x 5 under a flat andesite arch; display
    ledges (spruce top slabs) in the front windows (x 2..3 and 7..8) with
    potions, a ghast tear and glowstone in item frames lying on them; potion
    shelves (bookshelves, 2 high, with item frames) on both end walls; a
    lantern from the ceiling.
  - **Counter** (z 3): polished andesite, x 4..8, with a potted mushroom, a
    candle, a potion frame and a potted allium. The way behind it is the gap
    at x 9, and shelves at x 10..11 face the shop.
  - **Back room** (z 4..5): barrels, a chest and a lectern, herbs drying from
    the ceiling, the **back door** to the garden at x 7, and the open
    **doorway into the kiln** at x 12, z 5.
  - **The cleric's corner** (back-west, x 1..2, z 4..5): a stone alcove,
    walled off from the shop at z 3 and open to the back room under an
    **arch** of upside-down stone-brick stairs (x 3, y 66, 2 clear rows under
    it). The **bed** (white) runs along the west wall (x 1, foot z 4, head
    z 5). The **brewing stand** (x 2, z 5) touches the bed's head: it is the
    cleric's job block and the only brewing stand in the build. A **candle**
    stands on a stone bracket high over the bed's foot, and a small west
    window lights the bed.
- **Kiln drum** (a 9-wide circle, rows 3-7-7-9-9-9-7-7-3, centred x 16, z 6;
  x 12..20, z 2..10; y 64..75): stone bricks (weathered as the style) on a
  cobblestone plinth and foundation, deepslate-brick bands at the drying floor
  (y 69) and the top (y 75). Slit windows east and south, both storeys, and a
  **purple-glass oculus** (a plus of five) on the front face at y 71..73. Its
  west wall shares the range's back-east corner.
  - **Stillroom** (y 64..68, smooth-stone floor): a **campfire** sunk into the
    floor at the centre (y 63, on deepslate bricks), **ringed by four
    cauldrons** (water and potion); the **copper still** against the front
    wall (a copper block with a cut-copper cap), its weathered-cut-copper
    **pipe** running out through the wall at y 66 over a drip cauldron
    outside; stone-brick corbels round the wall under the drying floor (the
    low vault); a shelf of ingredients, barrels and a chest; herbs hung from
    the slats.
  - **Curved stair**: 6 spruce treads round the back-east of the drum (dx, dz
    from the centre: -1,3; 0,3; 1,3; 1,2; 2,2; 2,1), y 64..69. Each tread
    against the wall or one in at the circle's corners, each facing the next,
    3 clear rows over every tread. Barrels are stacked under the higher treads
    and a spruce railing guards the opening on the drying floor.
  - **Drying floor** (slats y 69, walking y 70; rows y 70..75): spruce
    trapdoors and slabs in alternate rows, a **copper grate** over the fire so
    the heat vents up. Three spruce beams cross the drum at y 75 with **herb
    bundles** (hanging roots) under them. Barrels of dried herbs and a chest
    stand on the west side, **cobwebs** sit in the nook behind them and a soul
    lantern hangs from a beam.
- **Cone** (y 76..84): an 11-wide eave ring one block past the drum, then
  circles 9, 7, 5 and 3 wide, two rows each (about 63 degrees). The wall rows
  are full tiles and the steps deepslate-tile stairs facing the axis. It is
  hollow and open to the drying floor.
- **Cowl** (y 85..87): calcite, 3 x 3, its **vent** open to the east, capped,
  with a spruce-fence **vane** (y 88..89) and a trapdoor blade on top. The
  cone is closed everywhere else.
- **Physic garden** in the crook of the L (behind the range, west of the
  drum; x 0..15, z 7..15; walls a cobblestone row with a stone-brick wall
  coping, 2 high, meeting the drum):
  - a **glass cold frame** leaning on the range's back wall (x 1..6, z 7..9:
    a cobblestone kerb, glass-pane sides, a stepped glass roof) with
    **mushrooms on podzol** under it;
  - two **flower beds**; **nether wart on soul sand** (x 1..5, z 13..14);
    **sweet berries** (x 8..11, z 13..14); herbs in the east corner;
  - a **rain cauldron** and a composter against the drum;
  - a path from the back door to a spruce **gate** in the back wall (x 7), a
    cross path at z 12 and a **soul lantern** on a post.

## What changed against the tavern

| | Tavern | Apothecary |
|---|---|---|
| Massing | one rectangular block, 17 x 11 | an L of two masses: a round drum 9 wide and a 13 x 7 range |
| Storeys | stone ground storey, jettied upper storey | a single-storey range; a two-storey drum |
| Roof | 45-degree gable, ridge along x at y 81 | a steep cone to y 84 with a calcite cowl; a low hip (26.5 degrees, top y 71.5) |
| Walls | stone bricks below, dark-oak frame with calcite plaster above | rubble stone with polished-andesite quoins; stone-brick drum; no timber, no plaster |
| Chimney | stone stack on the west gable | none: the kiln vents through the copper grate, the cone and the cowl |
| Entrance | door under the jetty | a deep stone porch |

## Constants (all in `apothecary_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| GROUND, SOIL_DEPTH | 64, 3 | ESTIMATE (ground is a parameter) |
| SITE_X0..X1, SITE_Z0..Z1 | -5..25, -9..19 | ESTIMATE |
| X0..X1, Z0..Z1 | 0..12, 0..6 (13 x 7) | ESTIMATE |
| RANGE_ROWS, CEIL_Y, PLINTH_ROWS | 5, 69, 1 | ESTIMATE, COUNT, ESTIMATE |
| HIP_OVERHANG, HIP_RINGS, RIDGE_TOP | 1, 4, 71.5 | ESTIMATE, COUNT, COUNT |
| KX, KZ | 16, 6 | ESTIMATE |
| DRUM_ROWS, CORE_ROWS | 3-7-7-9-9-9-7-7-3, 3-5-7-7-7-5-3 | ESTIMATE, COUNT |
| STILL_ROWS, F_DRY, DRY_ROWS, DRUM_TOP, BEAM_Y | 5, 70, 6, 75, 75 | ESTIMATE, COUNT, ESTIMATE, COUNT, COUNT |
| CONE, CONE_Y0, CONE_TOP | 11 x 1, then 9, 7, 5, 3 x 2 rows; 76; 84 | ESTIMATE, COUNT, COUNT |
| COWL_Y, COWL_ROWS, COWL_CAP, VENT, VANE_ROWS | 85, 2, 87, east side, 2 | COUNT, ESTIMATE, COUNT, ESTIMATE, ESTIMATE |
| STAIR, HEADROOM, LANDING | 6 treads (above), 3, (3, 1) | ESTIMATE |
| CAULDRONS, STILL, PIPE_Y, DRIP | 4 round the centre, (0, -3), 66, (16, 64, 1) | ESTIMATE x 3, COUNT |
| DOOR_X, BACK_DOOR_X, KILN_DOOR | 5, 7, (12, 5) | ESTIMATE, ESTIMATE, COUNT |
| WIN_ROWS, WIN_FRONT, WIN_BACK, WIN_WEST, OCULUS_Y | 65..66; x 2..3, 7..8; x 9..10; z 4; 72 | ESTIMATE |
| PORCH_X, PORCH_Z, PORCH_ROWS | 3..7, -3, 3 | ESTIMATE |
| SHOP_Z, COUNTER_Z, COUNTER_X, GAP_X, SHELF_X | 1..2, 3, 4..8, 9, 10..11 | ESTIMATE x 3, COUNT x 2 |
| ALCOVE_X, ARCH_X, ARCH_Y | 1..2, 3, 66 | ESTIMATE, COUNT, ESTIMATE |
| BED_X, BED_Z, BREW, CANDLE | 1, 4..5, (2, 5), (1, 68, 4) | ESTIMATE (one bed beside the brewing stand: USER, from the issue) |
| GARDEN_X, GARDEN_Z1, GARDEN_WALL_ROWS, GARDEN_PATH_X, GARDEN_CROSS_Z | 0..15, 15, 2, 7, 12 | ESTIMATE, ESTIMATE, ESTIMATE, COUNT, ESTIMATE |
| FRAME_X, FRAME_Z | 1..6, 7..9 | ESTIMATE |
| WART_BED, FLOWER_BEDS, BERRIES, RAIN | x 1..5 z 13..14; x 1..6 z 10..11 and x 8..11 z 8..10; x 8..11 z 13..14; (12, 8) | ESTIMATE |
| LIGHTS_MAX | 12 | ESTIMATE (the glow stays subtle: 7 light sources in the build) |

## 3D files

`export_apothecary.py` writes four files to `out/apothecary/`:
`apothecary.litematic`, `apothecary.nbt`, `apothecary_viewer.html` (with a
layer slider) and `apothecary_placement.txt`. The design y is the in-game y,
so at the default offset the paste corner is X -5, Y 60, Z -9. The box is
31 x 30 x 29 (one structure tile) and holds 4,954 blocks, including the grass
and dirt. Every block exports to a vanilla block (the filled cauldrons as
water cauldrons). The 9 item frames are entities: the placement note lists
them to hang by hand.

## Decisions and open questions

- **Oast house, not a second tavern**: the brief was to differ in massing,
  silhouette, roof shape and materials while keeping the greymantle style.
  Round against rectangular, a cone and a hip against a gable, and rubble with
  andesite quoins against timber and plaster.
- **Cleric's corner in the range, not the kiln**: the bed touches the brewing
  stand in a stone alcove off the back room. It is the only brewing stand in
  the build, so a villager has one job block to claim. The stillroom's
  cauldrons do not compete for the cleric.
- **Copper**: the palette's copper block, weathered cut copper, cut-copper
  stairs and copper grate were already there, so no library change was
  needed.
- **Rubble mix**: the range walls mix cobblestone, stone, andesite, mossy
  stone bricks and stone bricks by a fixed hash. These are build-specific role
  overrides on the greymantle palette (the style's own roles are stone bricks
  and cobblestone), chosen for the "rough, mossy" look.
- **Calcite** appears only in the cowl (a test checks this), so there is no
  plaster look.
- **The cone is a stepped circle stack** (each circle two rows high, the steps
  tile stairs), as Minecraft allows. The cowl's vent is the only opening; a
  test floods the cone's air to check this.
- **Eerie touches**: soul lanterns in the porch, on the drying floor and in
  the garden; herbs hung to dry; cobwebs; the purple oculus. The glow stays
  subtle, with 7 light sources in all.
- **Mushroom cover**: the mushrooms grow on podzol under the cold frame's
  glass. Mushrooms on podzol grow in any light, so the cover is for the look.
