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
  of a 4-wide walkway down the middle that opens straight onto the lane, each
  pen **9 x 4 inside** with an **airlock entrance** (below), a water cauldron
  and 2 sheep drawn in each pen (Derek keeps 2 to 8), lanterns on the walkway
  fence posts.
- **East column** (USER: "move the kiln house above the dye house", i.e. at the
  back): the **Dyehouse** on plots (2, 1) + (2, 2) and the **Kiln house** on
  the back-east corner plot (2, 3).

Colour order everywhere (USER): white, light gray, gray, black, brown, red,
orange, yellow, lime, green, cyan, light blue, blue, purple, magenta, pink.

## The clearance rule

Derek (USER, verbatim): "I want there to be room around the buildings so even
when they are in the corner, they are not touching the wall or the corner
towers." Every building keeps `WALL_CLEARANCE` = 2 open blocks
(ESTIMATE for the number) to the curtain's inner face and to every tower, and
no cellar reaches under the curtain or a tower; the pen fences keep `FENCE_CLEARANCE` = 2. `test_ward_dye.py` measures it
on the built World (Chebyshev gap, in blocks of air between the two):

| | Box (design x, z) | Gap above ground | Gap below ground |
|---|---|---|---|
| Dyehouse | x 34..43 (33 with the banners over the west lane), z 18..45 | 2 | 2 |
| Kiln house | x 34..43, z 50..57 | 2 | 1 (beside the corner tower's one-row foundation, not under it) |
| Sheep pens (fences) | x 4..29, z 18..58 | 2 | none |

## The sheep pens and their airlocks

Derek (USER, verbatim): "double gate is the lock style entrance. so I can
close one before opening another, in case a sheep follows me out." So the
"double gate" is an airlock, not two gates side by side. One **vestibule** is
shared by two neighbouring pens, on the fence between them at the walkway:

```
x     4        14  18
z 25  #.........#....     pen n+1 (light gray)
z 24  #.......#G#....     G at x 13: inner gate into pen n+1
z 23  ########vvG....     v v: the vestibule (x 12..13); G at x 14: the outer gate
z 22  #.......#G#....     G at x 13: inner gate into pen n
z 21  #.........#....     pen n (white); x 15..18 the walkway
```
(the west row's first vestibule, one character per block, x left to right; the
east row is its mirror)

Walk in through the **outer gate** on the walkway fence, close it, then open
the **inner gate** into either pen; out the same way. The vestibule is 1 x 2
inside (ESTIMATE): room to step in with a sheep on a lead and close the gate
behind. It costs each pen 2 cells (its inner gate and the fence beside it); a
1 x 1 vestibule would cost the same, because its inner gates need the same
fence beside them. 8 vestibules serve the 16 pens; the walkway fence has one
gate every 10 blocks, never two side by side.

| | Value |
|---|---|
| Pen inside | 9 x 4 (pitch 5) |
| Grass per pen | 33 (36 cells, less the inner gate, the fence beside it and the cauldron; the vestibule is not counted) |
| The last west pen (yellow) | 31: its back-west corner is cut by 2 cells to keep the fence 2 off the back-west corner tower |
| Vestibule | 1 x 2 inside, one per two pens, 8 in all |
| Fences | x 4..29, z 18..58 |

The fences keep `FENCE_CLEARANCE` = 2 open blocks to the curtain and the towers
(ESTIMATE: the 2-block rule is for buildings, so fences only have to stay off
the wall and the tower; 2 kept for consistency). The front fence stands on the
lane's edge (z 18): the 4-wide lane in front serves as the apron, so no
entrance apron is fenced off. Behind the pens a 3-deep grass strip (z 59..61)
is left.

## What changed against the agreed plan (v3)

- **Pens.** The plan used the west curtain as the west row's back fence, had a
  3-deep entrance apron and pens 11 x 4 inside, running to z 61 against the
  back-west corner tower. Now the west back fence stands at x 4 (2 clear of
  the curtain's inner face x 1), the apron is gone, and 8 pens at pitch 5 run
  from z 18 to z 58: **9 x 4 inside**, only the one corner near the tower cut
  back. (A first version of this PR kept the 2-block building rule for the
  fences and the apron, and came out at 9 x 3; Derek's airlock note replaced
  its 2-wide gates.)
- **The garden strips moved back one**, z 5..12 instead of z 4..11: the
  gatehouse's inner face stands at z 4 for x 17..30, and two strips sat in
  front of it.
- **No seam towers** (above).

## Files

| File | What it is |
|---|---|
| `ward_dye_kit.py` | the constants, `ward()` (the curtain, towers and gatehouse from ward 1's ward file), `build()` (garden, pens, both modules) and the clearance measure `clearances()` |
| `ward_dye_scene.py` | the five renders (below) |
| `test_ward_dye.py` | the ring geometry, the clearance rule, the pens (16, the colour order, sizes, grass), the airlocks (every pen through an outer gate, a closed vestibule and its own inner gate; no two walkway gates side by side) and the garden strips |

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
- `ward_dye_pens`, the pens' front end: the walkway and the airlock gates.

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
| FENCE_CLEARANCE | 2 | ESTIMATE |
| PEN_X, PEN_Z | x 4..29, z 18..58 | COUNT (2 clear of the west curtain; on the lane's edge; 3 clear of the back curtain) |
| TOWER_BW | (3, 60) | FILE (the back-west tower's inner corner) |
| WALK_W, PENS_PER_ROW | 4, 8 | USER |
| PEN_IN_X, PEN_PITCH | 9, 5 | COUNT (the plan had 11 and 5) |
| VESTIBULE | 1 x 2 inside | ESTIMATE (the airlock is USER) |
| PEN_SHEEP, PEN_LAMPS_EVERY | 2, 2 | ESTIMATE |
| DYEHOUSE_AT, KILN_AT | (34, 18), (34, 50) | PLAN |

The ward has no 3D export of its own: it has no world site yet. The two
buildings export from their module folders.
