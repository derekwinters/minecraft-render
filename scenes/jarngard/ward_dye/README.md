# Färgargården: the dye ward (proposal)

A PROPOSAL (Dec 2026) for a Järngård ward that holds everything made with dye
(USER: wool, banners, carpets, beds, stained glass, terracotta). Its place in
Järngård is **not chosen** (USER: "Ignore placement for now"), and it has no
ward number yet, so it is drawn in its own design frame. Its buildings are
greymantle modules: the **Dyehouse** (`scenes/greymantle/dyehouse/`) and the
**Kiln house** (`scenes/greymantle/kiln_house/`).

- **Size**: 3 x 4 plots of 16 x 16, 48 x 64 (USER: "make the ward 3x4"),
  inside ward 1's greymantle curtain (4 thick on the outer plot seams) with
  its four 8 x 8 corner towers and the gatehouse on the front wall, centred on
  plot (1, 0). No seam towers are drawn (ESTIMATE: none were asked for, and
  without them the west pens and the east buildings have a straight wall to
  clear).
- **Front row (plots (0..2, 0)) — the dye garden** (USER: "move the farm plots
  to the bottom 3x1"): 2 x 8 strips (USER) either side of a 4-wide path from
  the gate: rose bush, beetroot, sunflower, peony, lilac, cactus and cocoa on
  jungle logs (the plants that regrow), then 5 spare strips; composters and
  two lantern posts on the back edge.
- **West two columns, rows 1..3 (2 x 3 plots) — the sheep pens** (USER: "a 2x3
  chunk section for sheep"): 16 pens, one per colour, two rows of 8 either side
  of a 4-wide walkway down the middle, a 3-deep entrance at the front, 2-wide
  double gates (USER), a water cauldron and 2 sheep drawn in each pen (Derek
  keeps 2 to 8), lanterns on every second walkway post.
- **East column** (USER: "move the kiln house above the dye house", i.e. at the
  back): the **Dyehouse** on plots (2, 1) + (2, 2) and the **Kiln house** on
  the back-east corner plot (2, 3).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## The clearance rule

Derek (USER, verbatim): "I want there to be room around the buildings so even
when they are in the corner, they are not touching the wall or the corner
towers." Every building and the pens keep `WALL_CLEARANCE` = 2 open blocks
(ESTIMATE for the number) to the curtain's inner face and to every tower, and
no cellar reaches under the curtain or a tower. `test_ward_dye.py` measures it
on the built World (Chebyshev gap, in blocks of air between the two):

| | Box (design x, z) | Gap above ground | Gap below ground |
|---|---|---|---|
| Dyehouse | x 34..43 (33 with the banners over the west lane), z 18..45 | 2 | 2 |
| Kiln house | x 34..43, z 50..57 | 2 | 1 (beside the corner tower's one-row foundation, not under it) |
| Sheep pens | x 4..29, z 21..53 | 2 | none |

## What changed against the agreed plan (v3)

- **The pens were pulled back.** The plan used the west curtain as the west
  row's back fence and ran 8 pens of 4 inside (pitch 5) after the entrance to
  z 61, which touched the back-west corner tower (its north face is z 60). Now
  the west back fence stands at x 4 (2 clear of the curtain's inner face x 1)
  and the pens run at pitch 4 from z 21 to z 53, so each pen is **9 x 3
  inside** instead of the plan's **11 x 4**. That still holds 2 to 8 sheep. The
  fences are x 4..29, z 21..53; the open ground behind them (z 54..61) is a
  back yard for spare sheep or a shearing pen.
- **The garden strips moved back one**, z 5..12 instead of z 4..11: the
  gatehouse's inner face stands at z 4 for x 17..30, and two strips sat in
  front of it.
- **No seam towers** (above).

## Files

| File | What it is |
|---|---|
| `ward_dye_kit.py` | the constants, `ward()` (the curtain, towers and gatehouse from ward 1's ward file), `build()` (garden, pens, both modules) and the clearance measure `clearances()` |
| `ward_dye_scene.py` | the five renders (below) |
| `test_ward_dye.py` | the ring geometry, the clearance rule, the pens (16, the colour order, gates, sizes) and the garden strips |

```
python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py
python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
```

Renders, all `out/*.png`:

- `ward_dye_plan`, the top view drawn world-true as the other ward plans:
  north (the gate) at the bottom, **east on the left**; plants drawn as flat
  colours, because plant sprites vanish seen from straight above;
- `ward_dye_iso_front` (from outside the gate) and `ward_dye_iso_back` (from
  the back, the Kiln house in its corner);
- `ward_dye_clearance`, the east column from above with the 2-block gaps;
- `ward_dye_pens`, the pens' front end: entrance, walkway, gates.

## Constants (all in `ward_dye_kit.py`, each tagged)

| Constant | Value | Source |
|---|---|---|
| WARD | `v10_ward` | FILE (ward 1's ward file: plot size, curtain, towers) |
| PLOT, BORDER, PLOTS | 16, 2, 3 x 4 | USER |
| GATE_PLOT | (1, 0) | PLAN |
| WALL_CLEARANCE | 2 | ESTIMATE (the rule is USER) |
| GARDEN, GATE_PATH_X | x 2..45, z 2..13; x 22..25 | PLAN |
| STRIP_W, STRIP_L | 2, 8 | USER |
| STRIP_Z | z 5..12 | ESTIMATE (moved from the plan's z 4..11) |
| SLOTS_X, REGROW, COMPOSTERS | see the kit | PLAN |
| LIGHT_POSTS | (14, 13), (31, 13) | ESTIMATE |
| PEN_AREA | x 2..29, z 18..61 | PLAN |
| PEN_X | x 4..29 | COUNT (2 clear of the west curtain) |
| WALK_W, ENTRANCE, PENS_PER_ROW, GATE_W | 4, 3, 8, 2 | USER |
| PEN_IN_X, PEN_PITCH | 9, 4 | COUNT (the plan had 11 and 5) |
| PEN_SHEEP, PEN_LAMPS_EVERY | 2, 2 | ESTIMATE |
| DYEHOUSE_AT, KILN_AT | (34, 18), (34, 50) | PLAN |

The ward has no 3D export of its own: it has no world site yet. The two
buildings export from their module folders.
