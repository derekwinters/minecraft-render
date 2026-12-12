# Modular castle: the vision

One assembled castle on the shared hill (`castle_site.py`), built from the
kit in `kit.py`. Scene: `vision.py`. Block counts: `vision_materials.md`.
Every size is a proposal (ESTIMATE) except the 16 x 16 module (USER).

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
| Tower house (tall, short) | quoins (long / short, 2-row stones) and the crown: top 2 rows of wall and the turret heads | corbel course under the crown, turret corbels |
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
| Tall tower house (8 x 10, 22 rows, 3 turrets) | tower house | (2, 2) | light | hill cut flat (pad + retaining wall) | 15 |
| Short tower house (8 x 8, 15 rows, 2 turrets) | tower house | (1, 2) | dark | hill cut flat (pad + retaining wall) | 14 |
| Gatehouse (13 x 7 body, two 3-wide flanking towers) + yard | gatehouse | (1, 1) | light | plinth extended down the slope | 12 |
| Great hall (13 x 8, 8 rows) + yard | great hall | (2, 1) | dark | plinth extended down the slope | 12 |
| Wall bay (16 long, 3 thick, walk at +6, cap piers 3 x 5) + yard | wall bay | (3, 1) | dark | plinth extended down the slope | 11 |
| Chapel (nave 7 x 12, octagonal bell tower 7 x 7) | chapel | (3, 2) | light | plinth extended down the slope | 13 |

Next module staked out: (0, 1).

Yards: low stone yard walls with slab caps on every outer edge; stone-brick
wall parapets or coping where a pad stands 2+ blocks above its neighbour;
stair flights wherever neighbouring yards differ in level. Details: approach
ramp from the gate to the foot of the hill with lantern posts, dirt paths
between doors and stairs, a covered well and hay store in the wall-bay yard,
barrels in the hall and tower yards, a fenced kitchen garden in the gate
yard, banners on every building, torches at doors and gates, chimneys on the
tower houses and the hall.

## Totals (whole castle, terrain excluded)

See `vision_materials.md` for the per-module bill. Roughly: 484 polished
diorite, 405 deepslate bricks, 3,478 stone bricks (all kinds), 2,597
cobblestone, 8,706 blocks in all.

## Open points

- All sizes, levels and positions are proposals; correct them in the
  constants at the top of `kit.py` and `vision.py`.
- The gate arch is partly hidden by the left flanking tower from the main
  camera; the gatehouse close-up turns the camera to show it.
- The wall-bay coping and the hall's eaves band are thin details that read
  best in the close-ups and the style sheet.
