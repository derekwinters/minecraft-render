# Apothecary

A NEW DESIGN (proposal) in the `greymantle` style: a standalone build, NOT part of
the castle ward. A shop and workroom for brewing, with the resident cleric's
sleeping corner beside the brewing stand, a herb-drying loft above and a walled
herb garden behind. A grey stone ground storey under a jettied
timber-and-plaster loft and a steep deepslate-tile gable roof, with a stone
chimney on the east wall over a simmering cauldron. Built with the style's
roles, Canvas and parts from `scenes/greymantle/castlekit` (nothing in that
folder changed), in the style's **dark** colourway (a deepslate-brick band) so
it reads apart from the tavern next to it. The issue gave no measurements, so
**every size is an ESTIMATE** (the tagged constants in `apothecary_kit.py`);
the one bed near the brewing stand is from the issue.

## Files

| File | What it is |
|---|---|
| `apothecary_kit.py` | the constants, the role palette and `build()`; the walk and stair checks |
| `apothecary.py` | the ten renders (below) |
| `export_apothecary.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/apothecary/` |
| `test_apothecary.py` | bed beside the brewing stand, walkability, stair, garden, fittings, hanging things, jetty, roof, glow, export checks |

```
python -m blockrender scenes/greymantle/apothecary/apothecary.py
python scenes/greymantle/apothecary/export_apothecary.py [OUT_DIR] [X,Y,Z]
python -m unittest scenes/greymantle/apothecary/test_apothecary.py
```

Renders: `apothecary_iso_front`, `apothecary_iso_rear`, `apothecary_front`
(elevation), `apothecary_plan_ground`, `apothecary_plan_upper`,
`apothecary_plan_garden`, `apothecary_cutaway_ground`,
`apothecary_cutaway_cleric` (a close view of the bed and brewing stand),
`apothecary_cutaway_upper` and `apothecary_section` (at x 1, through the
cleric's corner and the garden), all `out/*.png`. The garden plan draws the
plants as flat carpets of their colour (plant sprites vanish seen from straight
above), as the food farm's plans do.

## Layout (x left to right along the front, y up, z into the building)

- z = 0 is the stone front face; the loft juts one block out to z = -1 (and to
  z = 11 at the back). In game x runs east and z south, so the shop door faces
  north and the garden lies to the south.
- **Site**: flat grass at y 63 (walking level y 64, a parameter), dirt below,
  x -6..20, z -8..24; a 3-wide dirt path to the shop door, two oak trees.
- **Stone storey** (x 0..14, z 0..10, y 64..68): cobblestone plinth row, stone
  bricks (weathered as the style), a deepslate-brick band at y 68, glass-pane
  windows 2 high, spruce floor y 63. No cellar.
  - **Shop** (z 1..3): the door at x 7 under a chiseled block; display ledges
    (dark-oak top slabs) in the two front windows with potions, a ghast tear and
    glowstone in item frames lying on them; potion shelves (bookshelves 2 high
    with item frames) on the west wall; a customers' bench and a potted orchid
    on a barrel by the east wall; a warm lantern from the ceiling.
  - **Counter** (z 4): stripped spruce x 2..9 with a potted red mushroom, a
    candle, a potion in an item frame, an amethyst cluster and a potted allium;
    the gap at x 10 leads behind it; bookshelves x 11..13 face the shop with
    spider-eye, sugar and magma-cream frames.
  - **Workroom** (z 5..9): three cauldrons at z 6 (water, potion, empty) under a
    hanging soul lantern; a work table (a potted brown mushroom, a nether-wart
    frame) and a recipe lectern; shelves with redstone and gunpowder frames on
    the west wall; four bundles of herbs (hanging roots) drying from the
    ceiling; a cobweb under the stair.
  - **Hearth** in the east wall at z 6: a campfire with a potion-filled
    cauldron simmering on it, deepslate-brick jambs and lintel, a hearthstone
    and a stone-brick mantel; the chimney stack stands outside.
  - **The cleric's corner** (back-west, x 1..3, z 8..9): the **bed** (white, x 1,
    foot z 8, head z 9 against the back wall) and right beside its head the
    **brewing stand** (x 2, z 9), the cleric's job block, the only brewing stand
    in the build so a villager claims this one; a water cauldron beside it
    (x 3); a low dark-oak canopy (top slabs at y 66) over the nook; a bookshelf
    with a candle at the bed's foot; a small window over the brewing stand.
  - **Back door** at x 5 into the garden.
- **Stair**: one straight spruce flight along the back wall (z 9), 6 treads from
  x 12 (y 64, approached from x 13) rising west to x 7 (y 69), the landing at
  x 6 in the loft (walking y 70). Barrels of ingredients are stacked under it
  (2 high where the tread allows, 1 under the second tread); the loft floor is
  open over x 8..10 with a spruce-fence railing at z 8; 3 clear rows over every
  tread.
- **Jetty** (y 69): the loft floor's dark-oak sill beams jut one block out over
  the front and the back, on upside-down dark-oak stair corbels at the posts.
- **Drying loft** (y 70..73, plate and ceiling y 74): dark-oak posts at
  x 0, 5, 9, 14 and z -1, 5, 11, calcite plaster infill, windows 2 high. One
  open room: barrels (2 high), chests and barrels on the west wall; the
  ingredient library (bookshelves 2 high, seven labelled item frames, an
  amethyst cluster and a potted bluet on top) on the east wall; a writing desk
  under the front windows (candle, paper, lily of the valley) with two chairs;
  ten bundles of herbs in two rows from the ceiling; a soul lantern; cobwebs in
  three corners.
- **Roof**: a 45-degree deepslate-tile gable, ridge along x at y 81, eaves at the
  plate (y 74) one block out past the jetty (z -2 and z 12), one block of verge
  past each gable. Plastered gables with a dark-oak centre post; the west gable
  window is **purple stained glass** (the odd accent), the east one plain glass
  (behind the chimney).
- **Chimney**: 3 wide outside the east wall (x 15, z 5..7), y 63..82, with two
  stone-brick slabs and a campfire between them on top (y 83).
- **Walled herb garden** (x 0..14, z 11..21; walls a cobblestone row with a
  stone-brick wall coping, 2 high, built off the building's back corners):
  a dirt path from the back door straight to a spruce gate in the back wall
  (x 5) and a cross path at z 16;
  - **nether wart** on soul sand, 4 x 4 (x 1..4, z 12..15);
  - **flower beds** (x 6..9, z 12..15): allium, bluets, cornflowers, lilies of
    the valley, daisies, orchids, poppies, dandelions; more herbs at x 7..9,
    z 18..19;
  - **mushrooms** (red and brown) on podzol in the north-east corner (x 10..13,
    z 11..14), shaded by the back jetty and a dark-oak slab pergola (y 67) on a
    spruce-fence post;
  - **sweet berry bushes** at z 17 and z 20 (x 1..4) and two composters;
  - a potting bench (dark-oak slabs, two potted flowers) and a rain cauldron
    along the back wall; a **soul lantern** on a post at the cross path.
- **Entrance**: a **soul lantern** hung under the jetty over the door, the
  spruce **hanging sign** on a two-fence arm right of the door (x 9, board at
  y 66), potted plants either side of the door.

## Constants (all in `apothecary_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| GROUND, SOIL_DEPTH | 64, 3 | ESTIMATE (ground is a parameter) |
| SITE_X0..X1, SITE_Z0..Z1 | -6..20, -8..24 | ESTIMATE |
| X0..X1, Z0..Z1 | 0..14, 0..10 (15 x 11) | ESTIMATE |
| JETTY | 1 | ESTIMATE |
| STONE_ROWS, F_UPPER | 5, 70 | ESTIMATE, COUNT |
| UPPER_ROWS, PLATE_Y | 4, 74 | ESTIMATE, COUNT |
| PLINTH_ROWS, BAND_Y | 1, 68 | ESTIMATE, COUNT |
| ROOF_OVERHANG, EAVE_Z0, EAVE_Z1, RIDGE_Z, RIDGE_Y, VERGE | 1, -2, 12, 5, 81, 1 | ESTIMATE, COUNT x 4, ESTIMATE |
| POSTS_X, POSTS_Z | 0, 5, 9, 14; -1, 5, 11 | ESTIMATE |
| DOOR_X, BACK_DOOR_X, WIN_H | 7, 5, 2 | ESTIMATE |
| WIN_FRONT, WIN_BACK, WIN_WEST, WIN_EAST | x 2, 3, 4, 10, 11, 12; x 2; z 2, 8; z 2, 9 | ESTIMATE |
| UP_WIN_FRONT, UP_WIN_BACK, UP_WIN_WEST, UP_WIN_EAST | x 2, 3, 7, 11, 12; x 2, 3, 11, 12; z 2, 8; z 9 | ESTIMATE |
| SHOP_Z, COUNTER_Z, COUNTER_X, GAP_X, SHELF_X | 1..3, 4, 2..9, 10, 11..13 | ESTIMATE x 3, COUNT x 2 |
| LEDGE_X, BENCH_Z | 3..4 and 10..12; 2..3 | ESTIMATE |
| WORK_Z, CAULDRONS_X, CAULDRON_Z, TABLE_X, LECTERN_X | 5..9, 4..6, 6, 8..9, 10 | COUNT, ESTIMATE x 4 |
| HEARTH_Z, CHIMNEY_X, CHIMNEY_Z, CHIMNEY_TOP | 6, 15, 5..7, 82 | ESTIMATE, COUNT x 3 |
| BED_X, BED_Z, BREW, BREW_WATER_X | 1, 8..9, (2, 9), 3 | ESTIMATE (one bed beside the brewing stand: USER, from the issue) |
| CANOPY_Y, CANOPY_X | 66, 1..3 | ESTIMATE |
| STAIR_Z, UP_X, UP_TREADS, LANDING_X, HEADROOM | 9, 12, 6, 6, 3 | COUNT, ESTIMATE, COUNT x 2, ESTIMATE |
| GARDEN_Z1, GARDEN_WALL_ROWS, GARDEN_PATH_X, GARDEN_CROSS_Z | 21, 2, 5, 16 | ESTIMATE, ESTIMATE, COUNT, ESTIMATE |
| WART_BED, FLOWER_BEDS, SHADE, PERGOLA_Y, BERRY_ROWS | x 1..4 z 12..15; x 6..9 z 12..15; x 10..13 z 11..14; 67; z 17 and 20 | ESTIMATE |
| SIGN_X, SIGN_Y, PATH_X | 9, 66, 6..8 | ESTIMATE |
| LIGHTS_MAX | 16 | ESTIMATE (the glow stays subtle: 10 light sources in the build) |

## 3D files

`export_apothecary.py` writes `out/apothecary/apothecary.litematic`,
`apothecary.nbt`, `apothecary_viewer.html` (layer slider) and
`apothecary_placement.txt`. The design y is the in-game y, so at the default
offset the paste corner is X -6, Y 60, Z -8; the box is 27 x 24 x 33 (one
structure tile), 5,194 blocks including the grass and dirt. Every block exports
to a vanilla block (the filled cauldrons as water cauldrons); the 23 item
frames are entities, listed in the placement note to hang by hand.

## Decisions and open questions

- **The cleric's corner** is on the ground floor, in the workroom's back-west
  corner, so the cleric sleeps next to the job block: the bed's head touches the
  brewing stand. It is the only brewing stand in the build, so a villager has one
  job block to claim (the tavern's back bar has several); a second, decorative
  stand on the counter would be easy to add but would compete.
- **One open drying loft** rather than rooms: the apothecary needs storage and
  a place to hang herbs more than bedrooms. The steep roof leaves an attic
  (closed by the ceiling at y 74).
- **Dark colourway** (deepslate-brick band) rather than the tavern's light one,
  for a slightly darker, eerier shop that still uses the style's palette.
- **Eerie touches**: two soul lanterns inside and two outside (door, garden),
  herbs hung to dry, cobwebs, an amethyst cluster on the counter and one in the
  library, a purple-glass gable window. The glow stays the library's subtle
  glow (10 light sources in all).
- **New library blocks**: `soul_lantern` (the lantern shape with a cool
  blue-green flame), `cobweb` and `hanging_roots` (cross sprites; the roots read
  as bundles of drying herbs), each with a procedural texture.
- **Garden wall** is 2 high (cobblestone and a stone-brick wall coping): low
  enough to see the beds from the back view, high enough that the garden is
  only reached through the back door or the gate.
- **Mushroom shade**: the corner sits under the back jetty and a slab pergola;
  mushrooms grow on podzol in any light, so the shade is for the look.
- **Plaster** is calcite, as on the tavern.
