# Modular castle: the vision

One assembled castle on the shared hill (`castle_site.py`), built from the
kit in `kit.py`. Scene: `vision.py`. Block counts: `vision_materials.md`.
Every size is a proposal (ESTIMATE) except the 16 x 16 module (USER), the
2-block floors (USER) and the storey standard agreed with the interiors
thread. The full per-module spec is in `catalog.md`.

## Storey standard

- Every storey is 6 blocks floor-to-floor: a 2-block floor slab (USER) plus
  4 clear rows. Storey k walks at g + 6k, and its slab is at g + 6k - 2 and
  g + 6k - 1.
- Windows are 2 rows tall at floor + 1 and floor + 2, with the lintel at
  floor + 3, on every storey.
- Tall tower house: 4 storeys, 24 wall rows. Short tower house: 3 storeys,
  18 rows. On both, the top two wall rows are the garret floor and carry the
  crown accent. The corbel course sits at the top storey's lintel row. Quoin
  stones are 3 rows (half a storey), so they change on every floor line.
- Both tower houses have a chimney stack over a breast inside the +x wall,
  rising through the roof.
- Gatehouse: 2 storeys, 12 rows, roof deck at g + 12. The flanking towers
  stand one storey higher (18 rows). Great hall: one double-height storey,
  12 rows, with 7-row windows. Chapel bell tower: 3 storeys, 18 rows, with
  the bell stage as the top storey. Nave: one storey, 6 rows. Wall bay: walk
  at g + 6.
- The floor slabs are built solid in stone bricks inside the tower houses,
  the gatehouse and the bell tower, so the block counts include them.

## Material list (the whole castle)

| Role | Blocks |
|---|---|
| Body | stone bricks, mixed ~70 / 18 / 12 with cracked and mossy stone bricks |
| Base | cobblestone (plinths, base courses, the well) |
| Trim | stone-brick stairs, slabs and walls; chiseled stone bricks (keystone, door lintels) |
| Accent A | polished diorite (+ stairs, slab) |
| Accent B | deepslate bricks (+ stairs, slab) |
| Roof | deepslate tiles (+ stairs), every roof |
| Openings | glass panes, iron bars (portcullis), dark oak doors |

Yard dressing (hay, barrels, oak fences, lanterns, torches, red banners,
dark-oak well roof) and terrain are extra and kept out of the list.

## Palette rules

- Two colourways that swap only the two accents:
  - **light**: accent A = polished diorite, accent B = deepslate bricks
  - **dark**: accent A = deepslate bricks, accent B = polished diorite
- Body stone, base, trim and slate roofs never change, so every module reads
  as the same castle.
- Two buildings of the same style get different colourways (the tall tower
  house is light, the short one dark).
- One heraldic colour (red banners) for the whole castle.

## Style rules (where the accents go)

Each style puts its accents in its own place, so styles stay distinct even
in the same colourway.

| Style | Accent A | Accent B |
|---|---|---|
| Tower house (tall, short) | quoins (long / short, 3-row stones) and the crown: top 2 rows of wall (the garret floor) and the turret heads | corbel course under the crown, turret corbels |
| Gatehouse | arch voussoirs round both gate faces, machicolation corbels on body and flanking towers | arch springers |
| Great hall | sill band and eaves band, surrounds (jambs + head) of the tall windows | none (buttresses stay stone) |
| Wall bay | coping on merlons and crenels, cap-pier caps | none |
| Chapel / bell tower | 2-row base course (tower and nave), bell stage | bell-stage sill course |

Shared by all styles: stone body with cobblestone base course, chiseled
keystones / lintels over doors, steep deepslate-tile roofs (crow-stepped on
tower houses, hipped on the gatehouse, plain steep gables on hall and nave,
octagonal spire on the bell tower).

## Modules

Cells are (i, j) on the site grid (`castle_site.cell`): x = 8 + 16 i,
z = 8 + 16 j. Walking levels are block y of the yard surface.

| Module | Style | Cell | Colourway | Foundation | Yard level |
|---|---|---|---|---|---|
| Tall tower house (8 x 10, 24 rows = 4 storeys, 3 turrets) | tower house | (2, 2) | light | hill cut flat (pad + retaining wall) | 15 |
| Short tower house (8 x 8, 18 rows = 3 storeys, 2 turrets) | tower house | (1, 2) | dark | hill cut flat (pad + retaining wall) | 14 |
| Gatehouse (13 x 7 body, 12 rows = 2 storeys; two 3-wide flanking towers, 18 rows) + yard | gatehouse | (1, 1) | light | plinth extended down the slope | 12 |
| Great hall (13 x 8, 12 rows = one double-height storey) + yard | great hall | (2, 1) | dark | plinth extended down the slope | 12 |
| Wall bay (16 long, 3 thick, walk at +6, cap piers 3 x 5) + yard | wall bay | (3, 1) | dark | plinth extended down the slope | 11 |
| Chapel (nave 7 x 12, 6 rows; octagonal bell tower 7 x 7, 18 rows) | chapel | (3, 2) | light | plinth extended down the slope | 13 |

Next module staked out: (0, 1).

Yards: low stone yard walls with slab caps on every outer edge; stone-brick
wall parapets or coping where a pad stands 2+ blocks above its neighbour;
stair flights wherever neighbouring yards differ in level. Details: approach
ramp from the gate to the foot of the hill with lantern posts, dirt paths
between doors and stairs, a covered well and hay store in the wall-bay yard,
barrels in the hall and tower yards, a fenced kitchen garden in the gate
yard, banners on every building, torches at doors and gates, chimneys on the
tower houses (on the +x wall) and the hall.

## Totals (whole castle, terrain excluded)

See `vision_materials.md` for the per-module bill. Roughly: 516 polished
diorite, 513 deepslate bricks, 4,518 stone bricks (all kinds; about 950 of
them are the solid floor slabs and decks inside the shells), 2,597
cobblestone, 9,928 blocks in all. Before the 6-block storey standard the
totals were 484 diorite, 405 deepslate bricks, 3,478 stone bricks and 8,706
blocks.

## Open points

- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `kit.py` and `vision.py`, then update
  `catalog.md` to match.
- Bell-tower ground-storey windows sit at g + 2..3, one row above the
  standard, so that the 2-row base course stays whole.
- The short tower house's crown is two dark rows tucked under the eaves.
  From the front it reads mostly as the line of the diorite corbel course.
- The gate arch is partly hidden by the left flanking tower from the main
  camera; the gatehouse close-up turns the camera to show it.
- The wall-bay coping and the hall's eaves band (on the long walls it sits
  under the eaves overhang; it shows on the gable ends) are thin details that read
  best in the close-ups and the style sheet.
