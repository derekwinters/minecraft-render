# Dwarven castle

A dwarven deepslate castle front in survival: two mirrored towers, a main face
between them with a recessed entrance, and lavafalls into channels either
side of the walkway.

**New session? Read [DESIGN_NOTES.md](DESIGN_NOTES.md) first.** It covers the
site, the agreed design principles, the user's preferences and rejected ideas,
and the open questions.

```
python -m blockrender scenes/dwarven_castle/castle_v3.py   # current as-built design
python -m blockrender scenes/dwarven_castle/entrance.py    # entrance detail views
python -m blockrender scenes/dwarven_castle/castle_full.py # full-castle proposal
python -m blockrender scenes/dwarven_castle/accent_study.py # accent material study
python -m blockrender scenes/dwarven_castle/floor_patterns.py # roof floor pattern study
```

## Scenes

| Scene | What it is |
|---|---|
| `castle_v3.py` | **Current design**, faithful to the in-game build. Every constant is tagged USER, COUNT or ESTIMATE, and `v3_sources.png` lists the estimates. Variants A and B. |
| `castle_full.py` | **Full-castle proposal.** The castle_v3 (B) front unchanged, plus a lower left wing and minor corner tower, a left return range, a great hall at the back, a keep at the rear-right corner and an east range running back on the right, around a tiled courtyard. Every new dimension is an ESTIMATE. Views: front-left, front-right, rear-right, plan, front elevation. |
| `entrance.py` | The entrance, built by `build_entrance(world, ...)` and reused by every other scene. Views: 3D, front, cutaway and doorway close-up. |
| `castle_v2.py` | Earlier redesign: framed towers with a 3-bay main face. |
| `castle_front.py` | First whole-front model, with material roles (`build_castle_front(world, palette)`) and the `floor` role. |
| `accent_study.py` | Accent materials on castle_v3 (B), identical geometry: base, copper (oxidized grates, copper doors, lightning rods on the gold caps), blackstone + obsidian (gilded rims at the basins, obsidian spout surrounds with crying obsidian), gem (emerald keystone, chiseled deepslate end stops, cracked walkway tiles; lapis close-up). A front view and an entrance close-up per variant, plus `accent_study_compare.png`. Accent choices are ESTIMATE proposals. |
| `palette_study.py` | Palettes A–D on identical geometry. B was chosen. |
| `floor_patterns.py` | Roof floor patterns in polished granite / polished deepslate only, inside the polished deepslate border: the 1x1 checker (reference), 1x2 bricks stacked and running bond, granite crosses, inset 3x3 panels, basketweave, herringbone, chevron, diamond lattice, concentric frames, compass medallion. Top-down sheets on the tower deck + wall-walk (`floor_patterns_decks.png`) and a 29 x 21 patch (`floor_patterns_patch.png`, size ESTIMATE); candidates in 3D on castle_v3 (B) (`floor_patterns_<key>_front/_tower.png`, `floor_patterns_3d_compare.png`). |
| `floor_study.py` | Floor rounds 1–5 (`FLOOR_ROUNDS=5 python -m blockrender ...`). Round 5 was chosen. |
| `frame_study.py` | Frame system study: recessed panels with corner and ledge frames. |

The scenes import each other (`castle_v3` and `castle_v2` use `entrance`; the
studies build on `castle_front`), so keep them together in this folder.

## Height reference (as built)

- The user counts rows from 1: row 1 is the first block above the walkway,
  at world Y 63.
- Scene y = row − 1 and world Y = scene y + 63. The elevation rulers show
  both rows and world Y.
- **Tower ledges** (polished tuff, COUNT and user-confirmed): rows 3, 14, 21
  and 28. Row 28 is the setback.
  - Upside-down deepslate brick brackets sit under the row 14, 21 and 28
    ledges, at rows 13, 20 and 27.
- **Upper section:** top ledge at row 36 (approximate), crown overhang at
  row 37, gold caps at row 42 (the user's total).
- **Main face:** tuff lines at rows 14 and 21, and a top ledge at row 28
  (ESTIMATE).
- **Windows** (COUNT): paired, each 1 wide, with a 1-block gap.
  - Ground floor: a pair at rows 5–8 and a pair at rows 11–12.
  - Level 2 at rows 15–18, level 3 at rows 22–25.
  - Upper section: one centred window, rows 29–32.
- **Tower size:** 9-wide front face including the 1-wide tuff frame columns,
  so the brick panel is 7 wide. The right tower mirrors the left about
  x = 3.5.

## Design decisions so far

- **Palette B:**
  - Deepslate brick walls, 12% cracked, on a cobbled deepslate base.
  - Polished deepslate structure.
  - Tuff brick arch with chiseled tuff accents.
  - Gold caps.
- **Floors (round 5):**
  - Deepslate tiles outside: the walkway, the step, the recess floor and the
    threshold.
  - The roofs (wall-walk and tower decks) are a polished granite / polished
    deepslate checker inside a polished deepslate border.
- **Frame system:**
  - Polished tuff frame columns and ledges in the outer plane.
  - Deepslate brick panels set back 1 behind the frame.
- **Window plan:** shroomlight behind iron bars. The bars are in the panel
  plane, with the shroomlight one block deeper.
- **Entrance layers**, from the front face inward:

  | z | Layer |
  |---|---|
  | 0..1 | Polished tuff jamb |
  | 2..4 | Deepslate recess with the stepped overhang |
  | 5 | Tuff stepped arch |
  | 6 | Deepslate layer with upside-down stair shoulders, facing flipped to match the screenshot |
  | 7 | Spruce plank frame and iron doors |

- **Lavafalls (variant B):** each fall's top, top-down:
  - Row 21: tuff line.
  - Row 20: brackets, running the full width.
  - Row 19: upside-down cutout stairs.
  - Row 18: lava source.

  The "row 19 / row 18" reading is an interpretation of the user's words.

## Open items (ESTIMATE in `castle_v3.py`)

| Constant | Value | What it is |
|---|---|---|
| `CRACKED` | 0.12 | cracked brick share |
| `BASE`, `BASE_Y` | cobbled deepslate, rows 1–2 | tower base |
| `CHAMFER` | 1 | tower corner chamfer |
| `TOWER_X0` | −14 | left tower x −14..−4 |
| `PROJECTION` | 3 | how far the towers project in front of the main face |
| `TOWER_DEPTH` | 11 | tower depth |
| `PANEL_INSET` | 1 | panels behind the frame |
| `UPPER_STEP` | 1 | upper section stepped in per side |
| `UPPER_BRACKETS` | row 35 | bracket row under the top ledge |
| `PARAPET_Y`, `MERLON_Y` | rows 38, 39 | crown parapet and merlons |
| `PILLAR_Y`, `PILLAR_CELLS` | rows 38–41, front/back chamfer cell | corner pillars |
| `WINDOW_SIDES` | front face only | windows on the side faces? |
| `GLOW_TOP_ONLY` | False | the screenshots glow only in the top cell |
| `MAIN_X`, `MAIN_Z` | −3..10, 0..6 | main face extent and thickness |
| `MAIN_TOP` | row 28 | main face height ("level 3 in the middle") |
| `MAIN_INSET` | 0 | main face plain, not inset |
| `MAIN_MERLON_Y`, `MAIN_END_PILLARS` | row 29, rows 29–30 | main face battlements, gold-capped end pillars |
| `GROUND_X`, `GROUND_Z` | context only | ground extent |

**Also open: two entrance candles.** The candles at x 2 and 5, row 6, collide
with the stair shoulders and are skipped. Their placement needs the user.
