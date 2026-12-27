# Modular castle: the v10 ward on a hill

the user (USER): "Can you show me what it would look like on a hill"

Scene: `vision_hill.py` (reuses the v10 builders in `vision.py`,
`vision_modules.py`, `kit.py`; `vision.py` is unchanged). Run
`python -m blockrender scenes/jarngard/concepts/vision_hill.py` (or
`PYTHONPATH=. python scenes/jarngard/concepts/vision_hill.py --check` for checks
only). Rules: section 10 ("Growing uphill") of
`connections_and_foundations.md`, followed as written; the slope itself and
everything not in the spec is a proposal (ESTIMATE).

## The site (ESTIMATE)

Uphill = the back (+z), so the gate faces downhill; the left column stays
the push-out side (left open). The ground rises about 3 per plot row (0.19
per block) under rows 1 to 3, then steepens to about 6 per row (0.36 per
block) from z 66 to 84 and keeps rising behind the ward (ground ~24 at the
back field face, ~31 sixteen blocks further). Across x it is a spur: flat
over the ward, falling 0.45 per block outside it, so the side walls stand on
plinths. Grass, dirt, stone, a few rock outcrops and trees.

## Pad levels (by the rule)

SPEC: per plot (a two-plot module as one), the lowest multiple of 3 from 9
that keeps the cut at the high side to 4 or less; the low side is filled
(at most 4); neighbours differ by 0, 3 or 6. The script derives these from
the ground and checks them.

| Row (z) | Left (x 24..39) | Centre-left (x 40..55) | Centre-right (x 56..71) | Right (x 72..87) |
|---|---|---|---|---|
| Row 5, stage 2 (z 88..103) | **27** open | **27** lodging | **27** crop farm | **27** open |
| Row 4 / back (z 72..87) | **21** open | **21** enchanting tower | **21** open (chapel later) | **21** open (stage 2: bee garden) |
| Row 3 (z 56..71) | **15** open | **15** kitchen | **15** tall tower house | **15** open (stage 2: lava house) |
| Row 2 (z 40..55) | **12** open | **12** workshop | **12** fountain | **12** stable range (module) |
| Row 1 / front (z 24..39) | **9** open | **9** open (stage 2: store house) | **9** gate court | **12** paddock (module) |

- Ground range per plot and cut / fill at its edges: row 1 9..13 (cut 4);
  row 2 12..16 (cut 3-4); row 3 14..19 (cut 4, fill 0-1); row 4 18..24 (cut
  2-3, fill 2-3); row 5 23..30 (cut 2-3, fill 4).
- The stable + paddock module (2 plots, rows 1-2) takes one level for both
  plots (SPEC): ground 9..15 -> pad 12 (cut 3 at the back, fill 3 at the
  front). So the paddock plot is 3 above the gate court next to it.
- Steps between rows: +3, +3, +6 (stage 2: +6 again). The main route (gate
  court -> fountain -> tall tower house) climbs only steps of 3 (SPEC: keep
  the main route on the gentlest line).

## Lanes (SPEC)

- Between two plots at different levels the lane splits on the seam: the
  lower plot's 2-row border stays a 2-wide path at its level; the upper
  plot's border is solid to its pad with the **retaining face on the seam**
  (stone bricks, cobble foot), a **stone-brick-wall railing** on its outer
  row and a 1-wide path on its inner row. Usable areas never step.
- On the workshop's seams the vault's own perimeter wall is the retaining
  face (SPEC: the upper plot's cellar wall is the retaining wall).
- Crossings (the script prints the list):
  - **3 step** (40,40), (40,56), (72,56): 3 stairs + a landing in the 4 x 4
    crossing, 4 wide.
  - **6 step** (40,72), (56,72), (72,72) (stage 2 also (40,88), (72,88)):
    a flight of 6, 4 wide, in the uphill lane just below the crossing; the
    crossing raised to the upper level; the cross lane's lower half climbs
    into it with 2-wide flights of 6 on both sides.
  - **Slab ramps** (half a block per block: 6 long per 3 up) on the main
    route at (56,40) and (56,56), 4 wide in the lane beside the lower row,
    crossing at the upper level; and the **horse route** at (72,40): a
    2-wide ramp in the gate court's half of the lane (the paddock's half is
    already at 12) up to the crossing, then along the paddock lane to its
    gate.
- Lane-level checks: every flight / ramp column changes its walking surface
  by at most 1 per block; every door has a passable, floored cell in front.

## The wall on the slope (SPEC)

Walk = the pad of the plot behind it + 6.

| Side | Walk by plot (front -> back or left -> right) | Steps |
|---|---|---|
| Front | 15, 15, 15 (gatehouse), 18 | +3 at x 72 behind the gatehouse: 2-wide stair of 3 on the walk |
| Left | 15, 18, 21, 27 | +3 at z 40 (walk stair); +3 at z 56 (v10 seam tower, walk stair beside it); **+6 at z 72: mid-wall tower** |
| Right | 18, 18, 21, 27 | +3 at z 56 (seam tower, stair beside it); **+6 at z 72: mid-wall tower** |
| Back | 27 all along | none; v10 back seam tower |

- **Mid-wall towers** (2): left and right side on the z 72 seam, where the
  walk steps 6 (21 -> 27). Seam-tower module (4 wide, in the borders only,
  projecting 2), standing from the lower g (15), one storey more: deck at
  g + 18 = 33; the lower walk enters storey 2, the upper walk storey 3; the
  ladder joins them; 2-wide ground door on the lower half of the lane.
- Corner towers: FL at 9, FR at 12 (front plot (3,0) and right row 1 both
  12), BL / BR at 21. Gatehouse at 9.
- Field face: plinth with batter where the hill falls away (front corners,
  the sides), cut where it is higher.
- **Ditch** on the uphill (back) side: 4 wide along the field face of the
  curtain and the back towers, wrapping round the corner towers to the
  curtain line; floor and counterscarp stone-brick lined. Floor at the back
  curtain's foot (21): the ground at the field face is ~24, so the ditch is
  3 deep there, and the parapet stands 8 above the ditch floor (2-3 above
  the outside ground without it).

## Stage 2: grown uphill (SPEC: one plot row at a time)

- The back pushed out 16: row 5 (z 88..103) at **27**, +6 over row 4.
- **Old back curtain** (z 86..89): its two rows in row 4's border are
  removed down to the lane at 21 (806 blocks taken down); its two rows in
  row 5's border are kept up to the new pad (624 blocks reused) as the
  retaining wall on the seam, cobble foot, railing added on top.
- **Old corner towers BL / BR and the back seam tower stay.** Their walk
  doors onto the old back walk are walled up. Each old corner tower now
  stands where the side walk steps 6 (27 -> 33), so it serves as that
  seam's tower: the old walk enters by its door, the new walk at 33 arrives
  on its deck (= 21 + 12) through a gap in the merlons. The old back seam
  tower stands in the new lane crossing at x 56; its ground door still
  opens on the uphill lane at 21.
- New: left / right curtain on row 5 (walk 33), new back curtain (walk 33),
  new corner towers and back seam tower at 27, the ditch moved to the new
  back face (floor 27, ground ~31: 4 deep).
- Open plots built with existing modules: **store house** (short tower
  house, door -x onto the x 40 lane) on (1,0); **lava house**
  (`lava_house.py`) on (3,2); **bee garden** (`farm_kit`) on (3,3);
  **lodging** (tall tower house, dark) on (1,4); **crop farm**
  (`farm_kit`) on (2,4). Left column, (2,3) (chapel later), (0,4) and
  (3,4) stay open.

## Cost (`out/hill_costs.md`)

Placed blocks by category. "Level ground" is the same scene code with the
ground flat at 9 (the clean baseline for "extra because of the hill");
"v10 as built" is vision.py on its crowned hill (its 16 pads are cobble
plinths, 5,039 blocks). Terrain (grass, dirt, gravel, natural stone) is not
counted.

| Category | Level ground | v10 as built | Hill, stage 1 | **Extra (hill - level)** | Hill, stage 2 |
|---|---:|---:|---:|---:|---:|
| Curtain incl. plinth / foundation | 6,269 | 6,866 | 6,172 | -97 | 7,371 |
| Gatehouse | 1,202 | 1,457 | 1,206 | +4 | 1,206 |
| Corner towers (4) | 2,480 | 3,691 | 2,890 | +410 | 4,115 |
| Seam towers, mid-side (v10) | 789 | 848 | 789 | 0 | 1,044 |
| **Mid-wall towers (walk steps 6)** | 0 | 0 | 758 | **+758** | 758 |
| **Walk stairs** | 0 | 0 | 24 | **+24** | 24 |
| **Retaining faces in the lanes** | 0 | 0 | 640 | **+640** | 640 |
| **Lane railings** | 0 | 0 | 144 | **+144** | 188 |
| **Lane stairs, ramps, raised crossings** | 0 | 0 | 1,316 | **+1,316** | 1,848 |
| **Ditch lining** | 0 | 0 | 749 | **+749** | 777 |
| Plot pads | 0 | 5,039 | 0 | 0 | 0 |
| Old back curtain changes (stage 2) | 0 | 0 | 0 | 0 | 64 |
| Buildings + dressing (v10's 8 built plots) | 7,323 | 7,323 | 7,323 | 0 | 7,323 |
| Stage-2 modules (5) | 0 | 0 | 0 | 0 | 4,707 |
| Open-plot stakes | 58 | 58 | 58 | 0 | 44 |
| **Total placed** | **18,121** | **25,282** | **22,069** | **+3,948** | **30,109** |

The hill costs about **3,950 extra placed blocks** (+22 %) over the same
ward on level ground: lane stairs / ramps 1,316, ditch lining 749, the two
mid-wall towers 758, retaining faces 640, corner-tower plinths +410,
railings 144, walk stairs 24. The curtain is about the same (the mid-wall
towers take over a few curtain columns; cut and fill roughly balance). It
is still **3,200 fewer than v10 as built**, whose crown was cut down and
whose pads stand on 5,039 blocks of cobble plinth. Stage 2 adds 8,040 more
(new wall 2,700, five modules 4,707, lanes 576, ditch 28), and reuses 624
blocks of the old back curtain as the retaining wall.

Earthworks (dirt / stone moved, not placed):

| | v10 as built | Hill, stage 1 | Hill, stage 2 |
|---|---:|---:|---:|
| Pad cut (high sides) | 8,757 | 5,624 | 6,114 |
| Pad fill (dirt, low sides) | cobble plinths (placed) | 556 | 1,418 |
| Cut under the wall and towers (field side) | - | 1,278 | 1,518 |
| Ditch cut | - | 1,287 | 1,415 |

(The workshop vault's own dig is left out of all columns; it is the same
in each.)

## Interpretations and compromises

- **A 3 step on a tower seam** (left and right sides at z 56, where v10's
  seam towers stand): a 4-wide tower has no room for a half-storey stair,
  so the tower takes both walk doors at the lower walk and the 2-wide stair
  of 3 stands on the walk right beside it. A 6 step gets the full
  mid-wall tower as the spec says.
- **Ramp crossings**: the cross lane's lower half climbs into the raised
  crossing with 2-wide flights of 3, as the spec does for 6 steps (it says
  nothing for ramps).
- No railings on 6-flights, the 6-long ramps or the side flights (the spec
  asks for railings only on 12-long ramps); they stand up to 6 above the
  usable areas beside them.
- Retaining faces are 1 block thick (the spec's "retaining face on the
  seam").
- Ditch depth: floor at the wall foot, 3 deep at stage 1 (SPEC), 4 deep at
  stage 2 (the ground there is 4 above the pad). The ditch wraps round the
  back corner towers and stops at the curtain line.
- Stage 2: the old corner towers keep 2 storeys; the new walk enters on
  their decks rather than adding a storey. Their 2 x 2 notches now also
  reach into row 5's corner plots (left open). The farm modules'
  enclosures fall in the borders and are trimmed (the lane railings and
  walls close them).
- The lava house went to (3,2), not the front-left plot suggested in v10:
  every row-1 plot's front border is under the front curtain, so its door
  (facing -z) would open into the wall. The kit chapel (14 x 14) and great
  hall (13 wide) do not fit a 12 x 12 usable area, so neither is used;
  (2,3) stays open for a chapel.
- The left push-out stakes of v10 and the crop farm outside the gate are
  not drawn here.
- The gatehouse's 2-column spill into the west lane (v10) is unchanged.

## Renders

- `hill_iso.png`: stage 1 from the front left: pad levels, retaining lane
  walls, 3-step and 6-step crossings, ramps, walk stairs, mid-wall tower.
- `hill_side.png`: right-side orthographic elevation (the walk stepping
  with the rows, both seam towers, the ditch) over a section through the
  central lane at x 55 (ramps, flight of 6, pads, the workshop vault).
- `hill_rear.png`: from uphill (back right): the ditch, counterscarp, back
  walk, mid-wall tower.
- `hill_grown_iso.png`: stage 2 from the back left.
- `hill_compare.png`: v10 as built vs the hill, same camera and scale.
