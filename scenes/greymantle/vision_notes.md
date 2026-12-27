# Modular castle: the vision (v9, a 64 x 64 ward with open plots)

the user (USER), v9: "Let's replace the short tower with a kitchen", "Make the
stable a little smaller, maybe 3 or 4 stalls, so there is more open space
for the horses too.", "No garden and well on workshop. Let's make a
separate fountain plot instead of the well." and "Let's make the starting
build 64x64 but leave a few plots open."

v10 (the stable only), the user (USER): "for the stable I want more open
space. the stables can be relatively small." The 4-stall 12 x 12 stable
and the separate field shelter are replaced by a compact 3-stall range
(12 x 5) along the back edge of the module, with one open paddock in front
that the stalls open straight onto. Everything else is v9.

Standing rules (USER, from v8): "You already decided the walls would be on
the border so the build expands without becoming deformed. That's part of
why the plots of a 2 block border so a 4 block wall connects between them."
and "The buildings should always be inside a plot. If a building straddles
a plot it needs to take up two plots instead."

v8 (3 x 3) is withdrawn; it stays in the git history. Scene: `vision.py`;
v9 modules: `vision_modules.py` (kitchen house, 12 x 12 workshop, stable +
paddock, fountain plot, open-plot stakes) and `enchant_tower_j11.py` (J at
11 x 11); kit: `kit.py`; block counts: `vision_materials.md`. USER: the
16 x 16 plot, the 2-block border, the 4-thick curtain on the borders,
buildings inside a plot or on two whole plots, the 64 x 64 (4 x 4) ward
with open plots, the kitchen in place of the short tower house, 3 or 4
stalls, the fountain plot, no garden or well at the workshop, 2-block
floors. Everything else is a proposal (ESTIMATE).

## The rule (unchanged from v8)

- **Plot = 16 x 16 with a 2-block border** (local 0..1 and 14..15) round a
  **12 x 12 usable area** (local 2..13).
- **Walls stand only in borders.** The 4-thick curtain = the 2-block border
  of one plot + the 2-block border of the next: **centred on the seam**.
- **Lanes**: between two plots of the ward the two borders make a **4-wide
  lane** (gravel); routes run on the lanes, never through a building.
- **Buildings** inside one plot's usable area, or on **two whole plots** as
  one module (no seam inside: usable 12 x 28).
- **Corner towers** 8 x 8 centred on the corner seam crossings (local
  -2..5 from the field faces), with a 2 x 2 notch in each corner plot's
  usable area, kept clear; ground door in the inner corner, 3 clear.
- **Growth**: the left side is the push-out side (staked: pushed out 32,
  2 plots). Nothing on the left column is built yet, so the left curtain
  comes down without touching a building.

## New in v9

- **Ward 4 x 4 plots = 64 x 64** (x/z 24..87, castle_site cells 1..4).
  **Ring 68 x 68** field face to field face (x/z 22..89); with the corner
  towers 72 x 72 (x/z 20..91). The hill site is enlarged (crest x 44..68,
  z 58, radius 58); one pad level, g 9, so every lane is level.
- **Seam towers** (new module): the corner towers stand 64 apart, more than
  the spec's 48. On the left, right and back sides a tower 4 wide stands
  **centred on the middle seam** (world 56, so u 54..57): exactly the 2 + 2
  borders of the lane it closes, projecting 2 past the field face (local
  d -2..3), 2 storeys, deck at g+12. In borders only, like the curtain.
  Ground door 2 wide at the end of the lane; the wall walk runs through it.
  On the front the **gatehouse** splits the side instead. Largest gaps:
  front 40, the other sides 32 (limit 48).
- **Gatehouse** centred on the gate plot (2, 0): body x 57..69, z 19..27,
  passage x 62..64 (3 wide). Kept on the centre-right plot so the left (the growth
  side) stays free.

## Plot map (as built, `vision.PLOT_MAP`)

Front (gate side, downhill) at the bottom; i = left..right (x), j =
front..back (z). Plot (i, j) spans x 24 + 16 i .. +15, z 24 + 16 j .. +15.

| | Left (x 24..39) | Centre-left (x 40..55) | Centre-right (x 56..71) | Right (x 72..87) |
|---|---|---|---|---|
| **Back** (z 72..87) | Open (golem vault / storage?) | Enchanting tower J, 11 x 11 | Open (chapel?) | Open (orchard / bee yard?) |
| **Row 3** (z 56..71) | Open (great hall, 2 plots with row 4?) | Kitchen house | Tall tower house | Open (armoury or a second stable?) |
| **Row 2** (z 40..55) | Open (barracks?) | Workshop over vault U, 12 x 12 | Fountain plot | Stable range, 3 stalls (2-plot module with the paddock) |
| **Front** (z 24..39) | Open (lava house?) | Open (store house by the gate?) | Gate court + gatehouse | Horse paddock (same module) |

**8 plots built** (gate court, workshop, fountain, stable + paddock as one
two-plot module, kitchen, tall tower house, enchanting tower), **8 open**.
The built plots form a block round the main route: gate court -> fountain
-> tall tower house, with the workshop and kitchen on the west side of it
and the stable on the east. The left column (the push-out side) and three
back / right plots stay open. Swap entries in `PLOT_MAP` to rearrange.

| Module | Plot(s) | Footprint (world x, z) | Notes |
|---|---|---|---|
| Gate court | (2, 0) | usable x 58..69, z 26..37 | gatehouse inner rows z 26..28; path on to the fountain, posts, stores |
| Stable range (3 stalls) + open paddock | (3, 0) + (3, 1) | range x 74..85, z 49..53 (12 x 5); paddock fence x 74..85, z 28..48 (11 x 20 inside) | one 2-plot module; the right curtain closes the east side; FR tower door row z 27 kept clear |
| Workshop over vault U (blacksmith, dark) | (1, 1) | x 42..53, z 42..53 (12 x 12) | double door on the front lane (x 47..48, z 42); vault 16 x 16 under the whole plot (x 40..55), down to g-9 |
| Fountain plot (light) | (2, 1) | basin x 61..66, z 45..50 (6 x 6) in the 12 x 12 paving | front open to the route from the gate court |
| Kitchen house (dark) | (1, 2) | house x 42..53, z 58..65 (12 x 8); yard z 66..69 | door on the front lane (x 50, z 58); back door onto the yard |
| Tall tower house (light) | (2, 2) | x 60..67, z 59..68 (8 x 10) | unchanged; door -z onto the lane from the fountain |
| Enchanting tower J (11 x 11) | (1, 3) | octagon x 42..52, z 75..85; lantern posts at z 74 | door -z onto the back lane |
| Open plots (8) | see the map | staked: oak fence posts 2 high at the usable corners, dashed dirt-path edge | each labelled "Open" with a suggestion |

## The modules (new or changed)

- **Kitchen house** (replaces the short tower house): `rooms.kitchen` on
  one plot, 12 x 8, one storey + loft (worker room with bed and chest, hay
  store), steep slate gable, big chimney on the gable over the hearth.
  Kitchen: smoker raised 1 with input chest on a hopper pointing down, fuel
  chest on a side hopper and output chest; prep counters, water cauldron
  sink, long serving table and bench, food barrels. Kit shell, dark
  colourway: door surrounds + chimney cap in accent A (deepslate bricks),
  window sills in accent B (polished diorite). Its own garden is dropped
  for a **kitchen yard** behind it (z 66..69: herb beds behind a low
  hurdle, woodpile, chopping block, barrels, composter, rain cauldron).
- **Stable range, 3 stalls + open paddock** (one 2-plot module; v10,
  USER: "the stables can be relatively small"): a compact range **12 x 5**
  along the back edge of the module's 12 x 28 (local z 25..29), single
  storey + hay loft (floor g+3, 3 clear below), low slate gable along x
  with the front eave over the stall gates and the back eave flush (nothing
  over the lane). Stone-brick end and back walls on a cobblestone base
  course; open timber front (spruce posts and lintel). **3 stalls, 2 x 3
  clear** (the Minecraft horse stall), fence dividers, each opening
  straight onto the paddock through 2 fence gates (half-doors); hay bale +
  water cauldron at the back of each. Tack bay 1 x 3 at the west end (door,
  ladder to the loft, armour stand, chest + barrel); hay door in the west
  gable onto the lane. The rest is **one open paddock, 11 x 20 inside the
  fence** (220 cells, 210 free at ground level; v9: 11 x 13 plus a
  12 x 12 stable): 2-wide gate onto the lane, cauldron trough against the
  curtain side, covered hay rack on the front fence, 2 shade oaks; the
  field shelter is gone. 3 horses out, 2 stalled. Not wall-attached.
- **Workshop over vault U, 12 x 12** (one plot): vault U's walls and bank
  rebuilt at 12 x 12 (the 4 blast furnaces + 4 deposit barrels still reach
  their copper chests; check below), no garden or well, blacksmith look:
  anvil row, quench cauldron, brewing stand, barrel, forge hood and a
  2 x 2 chimney stack. The vault stays 16 x 16 under its own plot.
- **Fountain plot** (light): stone-brick basin 6 x 6 with cut corners and a
  polished-diorite slab coping, water; pedestal 3 high with an upper bowl
  (diorite slab rim) and water; stone-brick paving with a polished-andesite
  band round the basin; stair benches on three sides facing the fountain,
  2 x 2 raised flower beds in the corners, 4 lantern posts.
- **Enchanting tower J at 11 x 11** (`enchant_tower_j11.py`): the same J
  design (octagon, diorite vertex quoins, string courses, purple glass
  enchanting room on level 4, spire) at 11 x 11, 9 x 9 inside: the 5 x 5
  table + 15-shelf ring fits with the ladder (x 8, z 11) outside it. The
  spire's last stage is trimmed (no floating finial). Rooms refurnished
  for 9 x 9: level 1 entrance + lodging, level 2 alchemy room, level 3
  scriptorium. 11 wide + door posts = 11 x 12, inside the 12 x 12 usable.
- **Seam tower** (new, see above).

## Plot check (`vision.check_plots`, `check_modules`)

`checks: ALL OK`. Every building block lies in its own plot's usable
area; walls only in borders except the corner towers' 2 x 2 notches and
the gatehouse's inner rows on the gate plot. Reported, not hidden:

- **Spill**: the gatehouse body (13 wide) puts 2 columns, (57, 26) and
  (57, 27), into the gate plot's west lane (as v8).
- Overhangs over the own border, 4+ up (nothing stands in a lane): tall
  tower house 30 blocks, enchanting tower 20 blocks (eaves).
- The workshop module's door torches and aprons at lane level (138 blocks)
  are trimmed off its border.
- Seam towers: 8 columns each, all in borders; lane ends clear in front of
  their ground doors; the walk passes through.
- Workshop: 4 blast furnaces and 4 deposits reach their copper chests, 36
  hoppers, isolation OK, stair headroom OK, perimeter sealed.
- Stable range (12 x 5) inside one plot's usable area, 3 stalls, paddock
  clear of the FR tower's door row; no new spills or overhangs. Enchanting tower octagon x 42..52, z 75..85 inside the usable
  area, 15 shelves.

## Compromises

- Stalls 2 wide (not the 3 x 3 of the function-rooms brief) so 3 stalls
  + the tack bay fit in the range's 10 inside; tack bay only 1 wide.
- The kitchen's own garden is replaced by the smaller yard behind it.
- Workshop 12 x 12: the cellar stair is re-routed (along z 14 under the
  back border at g-3, then up through the back wall row to (7, 11)), and
  deposit 1.1 and the bank are moved; the vault itself is unchanged.
- Enchanting tower rooms are refurnished for 9 x 9 (fewer pieces per room;
  the shelf ring and ladder are as J).
- Seam towers are new and proposals (4 wide to stay in the borders).
- The gatehouse lane spill stays (a 12-wide body would fix it).

## Renders

- `vision_plots_exploded.png`: the 16 plots pulled apart 8 blocks (no wall
  or towers), open plots staked and labelled with suggestions.
- `vision_plots_map.png`: top-down plan, open plots hatched.
- `vision_iso.png` (front left) and `vision_rear.png` (back right).
- `vision_gatehouse.png`, `vision_towers.png` (FL corner tower from outside
  and from the ward; the right seam tower), `vision_kitchen.png` (new),
  `vision_fountain.png` (new), `vision_stable.png`, `vision_enchant.png`,
  `vision_front.png` (workshop: outside, section with the vault, cellar
  stair), `vision_styles.png` (adds kitchen, fountain, seam tower).
- `vision_wallhouse.png` is dropped (the short tower house is gone).

## Totals (whole castle, terrain and gravel lanes excluded)

From `vision_materials.md` (v10): 1,290 polished diorite, 614 deepslate
bricks, 11,086 stone bricks (all kinds), 9,597 cobblestone, **26,382
blocks** in all (v9: 27,108; v8: 25,131). The **wall ring** (curtain, 4 corner
towers, 3 seam towers, gatehouse) is 12,862 (v8: 10,484). The 16 plot pads
are 5,039. Kitchen 776, workshop 2,218, enchanting tower 1,994, stable +
paddock 374 (v9: 1,100), fountain 232, open-plot stakes 58.

## Open points

- All sizes and positions are proposals; correct them in the constants at
  the top of `vision.py` / `vision_modules.py`, then update `catalog.md`.
- Open-plot suggestions are only ideas; the great hall would take two
  plots (rows 3 and 4 on the left).
- The gatehouse body (13 wide) still spills 2 columns into the west lane.
