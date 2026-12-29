# Interiors

Interior standard for the modular castle. Shells come from the kit
(`kit.py`, spec in `catalog.md`). Builders: `interiors.py` (tower houses
and the shared stair / slab helpers). Renders:

    python -m blockrender scenes/greymantle/interiors_tower_house.py

writes `out/interiors_tower_house_*.png` and prints the stair / slab check.

Every floor is 2 blocks thick (USER). AGREED with the catalogue thread:
storey 6 = 2-block slab + 4 clear rows; windows at floor + 1, + 2. Everything
else here is a proposal (ESTIMATE) until confirmed.

Local interior coordinates: ix 0..IW-1 left to right, iz 0..ID-1 front to
back. A floor "at +N" walks at g+N; its blocks sit at g+N-2 and g+N-1.

## Tower-house shells (kit)

| | tall (`kit.TALL`) | short (`kit.SHORT`) |
|---|---|---|
| Footprint / interior | 8 x 10 / 6 x 8 | 8 x 8 / 6 x 6 |
| Walls | 24 rows: storeys +0, +6, +12, +18, garret +24 | 18 rows: +0, +6, +12, garret +18 |
| Colourway | light (diorite quoins and crown) | dark (deepslate quoins and crown) |
| Roof ridge | along z (gables front and back) | along x (gables on the side walls) |
| Turrets | front-left, front-right, back-left | front-right, back-left |
| Chimney breast | ix 5, iz 3..4 | ix 5, iz 2..3 |
| Side windows (both side walls) | iz 2 and 5 | iz 1 and 4 |
| Front / back windows | ix 1 and 4 | ix 1 and 4 |
| Door | front, ix 2..3 | front, ix 2..3 |

The kit builds every slab solid in stone bricks; `interiors.slabs()`
replaces them with the layered floors below and the stair cuts its opening.
The body stone mix (`kit.weather`) is applied before the fit-out, so the
interior stone stays plain.

## Floors

| floor | lower layer (structure, ceiling below) | upper layer (walking finish) |
|---|---|---|
| ground | stone | smooth stone |
| +6 (over the store) | stone bricks, fire-proof | smooth stone |
| +12 and up, garret | dark oak planks, with dark oak log beams across the 6-wide span every 2nd row (odd iz) | spruce planks |

Both layers are solid everywhere except the stair opening. The chimney
breast and the newel post run through the slabs.

## The ward's tall tower house stair (switchback)

The ward's tall tower house (`buildings/tall_tower_house.json`, castlekit
form `crow_stepped`) got the newel stair below in Dec 2026; it now has no turning treads
(USER): wherever the stair changes direction there is a flat block landing. A newel stair turns on its treads at every corner, so the
module now has a switchback instead: its `stair` measurement {cycle, start}
drives `parts.landing_stair` in `castlekit/parts.py` (`landing_stair_path`,
`stair_turns`; the slab cut and the guard rails are the newel stair's
`cut_stair` / `stair_rails`). The stair goes into the shell as built: the
floors keep the shell's stone bricks, the shell has no chimney breast inside
(only the stack over the garret), and rails go only into empty cells.
The ground storey has its own floor (USER): the `ground_floor` measurement, 2 thick over the whole 6 x 8
interior with its top at the walking level (rows g - 2 stone, role
`ground_floor_base`, and g - 1 smooth stone, role `ground_floor`, as the
Floors table gives the ground floor), in place of the plot's grass pad
inside the walls. The walking level, door and stair foot do not move; the
stair starts on it with no opening.
Renders and the check: `tall_tower_house_stair.py`
(`out/tall_tower_house_*.png`); test: `test_castlekit.py`
`test_tall_tower_house_stair`.

- 2 x 5 along the back wall, ix 1..5, iz 6..7: a closed loop of 10 cells,
  one lap per storey. The 4 corners of the loop are turn cells, walked level
  with the cell before them; the other 6 cells rise 1 each, so a lap climbs
  the 6-row storey. No newel: the two lanes sit side by side.
- Per storey, from the floor landing (2, 7) (1, 7) (1, 6): 3 treads up +x
  along iz 6 at (2, 6), (3, 6), (4, 6) (floor +1..+3); a 2-cell half-landing
  across the east end at (5, 6) (5, 7), floor +3, polished andesite blocks
  level with the last tread; 3 treads back -x along iz 7, (4, 7) at +4,
  (3, 7) at +5 and (2, 7) at +6: that top tread sits in the next floor's
  top slab row, flush with the floor, on the slab's lower row (USER: a stair
  at the top too, 3 stairs up one way, 3 up the other). Then the floor landing turns flat at (1, 7) and
  (1, 6) into the next flight. The ground floor starts flat at (2, 7); in
  the garret the top tread at (2, 7) leads onto the 1-cell landing (1, 7).
  4 turns per storey, all flat (2 on the half-landing, 2 on the floor
  landing); 6 treads per storey (3 up +x, 3 up -x), 24 in all, every one in
  a straight run and facing the way it is walked.
- Opening in each floor: 5 open cells, (4, 6) (5, 6) (5, 7) (4, 7) (3, 7),
  the (3, 7) tread sitting in the slab's lower row, plus the top tread
  (2, 7) set in the top row (the check counts 6 opening cells: a stair
  block, or the slab block holding one up, may sit in the opening). Floors
  stay 2 solid blocks everywhere else (39 cells per upper floor).
- Guard rails (stone-brick wall on the ground, spruce fence above) at
  (3..5, 5) on every floor below the garret; in the garret at (3, 6),
  (4, 5), (5, 5). The way off each landing is (1, 5), (0, 6), (0, 7).
- Room floor: the stair takes 10 cells (the old 3 x 3 newel took 9) plus 3
  rail cells, all in the two back rows; the rest of each room is a clear 6 x
  5 (ix 0..5, iz 0..4) plus (0, 5..7), (1, 5), (2, 5). Every window stays
  clear: the back windows (ix 1 and 4, floor +1..+2) are behind the floor
  landing (1, 7) and behind (4, 7), whose tread is at +3 (above the window);
  the side windows at iz 5 and the front windows are outside the stair.
- Check (`interiors.check_stair` with `flat_turns=True`, which adds
  `check_turns`): every rise 0 or 1, at least 2 air over every tread and
  landing, every landing opens onto its floor, every floor 2 thick outside
  the opening, and wherever the walking direction changes the cell is a
  landing (never a tread), level with the cell before it, on a solid full
  block; every tread faces the way it is walked. The ground floor is checked
  as a slab too: 2 solid in every interior cell, no opening (45 cells; the
  3 turret inner-corner columns are skipped as solid, and the test checks
  all 48 are stone under smooth stone). RESULT: PASS, 42 cells, 24
  treads, 16 changes of direction, all on flat landings.

## The real tall tower: floor 2 workshop options

The in-game tall tower differs from the ward model: floor 1 (ground) is misc, floor 2
is a 6 x 6 workshop (USER) and floor 3 is the bedroom. `tower_workshop_options.py` models
only that workshop, from an in-game screenshot: stone-brick floor, walls and ceiling, 4 clear rows
(ESTIMATE), two 1 x 2 glass-pane windows with a torch pair between them on the far wall and
on the right wall (COUNT), diorite columns at the far corners (COUNT), and the stair up and
down at the front, drawn simply (ESTIMATE). It furnishes the room five ways: as built (one
row of stations on the far wall, for reference) and four proposals, A smithy (forge under
a stone-brick hood, anvil on a hearth), B weaver (loom between banners, bookshelf wall, rug),
C storage wall (12-barrel cask wall, two double chests, station bench) and D storage wall +
rug (`storage_cozy`, after a request for something like B and C with more carpet: C's
layout with a 4 x 4 blue-bordered, white-centred rug and a runner to the stair, red and
blue banners, potted flowers and candles on the chests, two hanging lanterns and two corner
bookshelves). Carpet counts as walkable for the clear-path check. Each keeps the 3
chests (or more storage), anvil, smithing table, loom and crafting table and the way in from
the stair clear, which the scene asserts; all blocks are easy survival blocks. Renders:
`out/tower_workshop_<option>_plan.png`, `_cutaway_right.png`, `_cutaway_left.png` and
`out/tower_workshop_compare.png`; materials lists in `tower_workshop_options.md` (generated).
D is the room as designed: with `--current` the scene draws only D's plan and two cutaways,
which are the ones on the docs site (the tall tower house module). D is drawn with the
stair opening at the far LEFT of the stair-side wall (USER: "the stairs open all the way
left, not in the middle"; seen from inside, facing the windows), as in the ward model,
whose switchback lands at the west end of its south-wall lane: the runner leads to that
opening, the cask wall's spruce post stands one block in from the stair wall (beside the
way in) and its four 3-barrel columns run into the far-left corner, so the left double
chest's top carries the last item frame and the tulip moves one chest along (one candle
fewer, 8 spruce logs instead of 12). The first studies (as built, A, B, C) keep the
centred opening they were drawn with.

## The ward's tall tower house rooms (furniture)

The room plan for the ward module is settled (USER, Dec 2026). The fit-out is the
`fit_out` measurement of `buildings/tall_tower_house.json`: the table
`castlekit/fitouts.py` TALL_SWITCHBACK (every piece with its cells, rows, role and
source: USER for the settled plan and ROOMS.md, ESTIMATE for a cell chosen to fit the
shell), placed by `parts.fit_out` after the stair. Furniture only: walls, windows, door,
floors, stair and rails are the shell's; furniture roles (cask, chest, bed, bunk, rug,
table_top, seat, desk, wardrobe, wardrobe_door, lectern, crafting_table, ender_chest,
shulker_box, item_frame, candle, hearth_fire; plus bench, hay, lantern, banner,
trim_stairs) in `styles/greymantle.json`. Off by default: the short tower house is bare.
Renders: `tall_tower_house_rooms.py` (`out/tall_tower_house_rooms_*.png`,
`out/tall_tower_house_room_*.png`); test: `test_castlekit.py`
`test_tall_tower_house_fit_out`.

The ward shell differs from the `interiors.py` fit-out shell: no chimney breast inside
(only the stack over the garret at (5, 3..4)), so each fireplace is furniture, a lit
campfire against the east wall under a hood of upside-down stone-brick stairs at floor +2
(floor +3 left open so the slab stays 2 thick); the turrets' insides are the tower's solid
corner columns, so there are no turret closets: on storey 3 the corners (0, 0), (5, 0),
(0, 7) are 1-high nooks under the turret corbels (floor +1), and in the garret they are
solid diorite.

| floor | room | pieces (interior cells) |
|---|---|---|
| +0 | Store | cask rack (5, 0..1), barrels on their side, 2 high; upright barrels (0, 0..1); double chest (0, 3..4); hay (5, 3..4), one more on (5, 3); lantern over (2, 3) |
| +6 | Hall | long table (spruce top slabs) (2, 1..3), benches (1, 1..3) and (3, 1..3), lord's seat (2, 0) at the head; candles on the table; red runner (4, 0..4); sideboard: barrel + candle (5, 0), chest (5, 1); fireplace: 2 campfires (5, 3..4) under the hood; lanterns over (2, 2) and (4, 2) |
| +12 | Main bedroom | ROOMS.md; the wardrobe on the east wall (5, 3..4) with open trapdoors in (4, 3..4); the fireplace a campfire in the north-east corner (5, 0) under the hood, the blanket barrel at (5, 1) |
| +18 | Personal storage | ROOMS.md; the back-left double chest moved to the north wall (2..3, 0), 2 high, with the frames above it, and the barrel row (was (2..3, 0)) on the east wall (5, 3..4), 2 high, frames above; no turret closets: barrels in the nooks (0, 0) and (5, 0), (0, 7) left empty |
| +24 | Garret | 3 blue bunks side by side, heads to the west eave, feet (1, 1..3); hay (5, 1..2), one more on (5, 1); chests (1, 0) and (3, 0); lantern under the ridge over (2, 3) at garret +5 |

Kept free on every floor: the stair (all its cells and rows, so the floor openings and the
headroom too), the way off the landing (1, 5), (0, 6) and (0, 7) (storey 3: (1, 5), (0, 6);
garret: (1, 6), (1, 5)) and on the ground floor the door cells (2..3, 0) and (2..3, 1).

- Check (`castlekit.fitouts.check_fit_out`, run by the scene and the test): no piece on a
  stair cell; the free cells empty and reached; nothing but a candle in front of a window
  or slit at its rows (two night stand candles and none else stand there); every piece's
  access cell next to it, and every working piece (containers, beds, work blocks) has one
  reachable on foot from the floor's landing (walkable: a block under, the feet and head
  rows clear or carpet, candle, frame, banner, hanging lantern, open trapdoor). The stair
  check (`interiors.check_stair`, flat turns) still passes with the furniture in place.
  RESULT: PASS. 108 blocks (6 item frames are entities in the 3D files).

## Newel stair

The fitted-out tower houses below (`interiors.py`, its scenes and
`rooms.py`) keep this newel stair; their rooms are planned round it. The
stair helpers (`stair_path`, `cut_stair`, `stair_rail_cells`,
`stair_rails`, `newel_stair`) live in `castlekit/parts.py`; `interiors.py`
wraps them for its World-based scenes. The ward's tall tower house no longer
uses it (above).

- 3 x 3, newel post in the middle, 8 ring cells; 5 treads of rise 1 per
  storey, the 6th rise lands on the next floor. Treads are polished
  andesite stairs and the post is polished andesite, so the stair reads
  apart from the stone-brick walls in the top-down plans.
- Tall: back-right corner (ix 3..5, iz 5..7), the corner without a turret.
  Ring walked clockwise on the plan from (3, 7). Landing cells per storey
  (1, 1, 2, 3): ground (3, 7); +6 (3, 5); +12 (5, 5), (4, 5); +18 (5, 6),
  (5, 5), (4, 5); garret (5, 6). The chimney breast now sits next to the
  ring at iz 3..4, so (5, 5) has no way into the room: the +12 and +18
  landings run on to (4, 5), which opens onto (4, 4).
- Short: a 3 x 3 newel still fits the 6 x 6 rooms, but only in the
  front-left corner (ix 0..2, iz 0..2). Back-right would hit the chimney
  breast (iz 2..3), back-left the back-left turret step. Front-left is
  free and starts right at the door: the ground landing is the left door
  cell (2, 0). Every landing is 1 cell: ground (2, 0), +6 (2, 2), +12
  (0, 2), garret (0, 0). The stair takes the front-left window (ix 1) and
  the left window (iz 1) of each storey; the rooms keep the other six.
- Stair data were found by a search over start cell, direction and landing
  lengths: every landing must open onto its room, the short tower's door
  cell must be the stair foot.
- The opening in each 2-block floor is 3 ring cells (over the last three
  treads). Where the headroom cut takes only one layer of a slab, the other
  layer goes too, so there is never a 1-block shelf.
- Guard rails (stone-brick wall on the ground, spruce fence above) go on
  every room cell next to the opening or to a tread 2 or more above the
  floor, except the cells beside the landing.
- Check (`check_tower`, run by the scene): every rise 0 or 1 between
  adjacent cells, at least 2 air above every tread and landing, every
  landing opens onto its floor, and every floor cell outside the opening is
  exactly 2 solid blocks. Tall: 45 cells on the ground, 42 on every upper
  floor (48 minus 2 breast, 1 newel, 3 opening). Short: 33 and 30. RESULT:
  PASS for both.

## Chimney

- Deepslate-brick breast, 1 deep x 2 wide, inside the +x wall under the
  kit's stack, from the ground slab to the wall head; the ground-floor part
  is a solid pier. Above the wall head the kit's stone-brick stack carries
  on through the roof.
- Hall and chamber: a 2-wide fire opening, 2 high, a campfire in each cell,
  polished-deepslate mantel at floor + 2 and two polished-deepslate hearth
  stones in the floor in front. The tall tower's study has only the flue.

## Turret closets

The kit's corbelled turrets start at top - 3, two rows above the top
storey's floor. On the top storey (+18 tall, +12 short) a polished-andesite
step in each turret corner leads up into the turret: the closet is the
turret's corner column plus the two wall cells behind the turret walls, 5
rows tall to the turret deck, with the kit's turret windows and a candle.

## Rooms

The table below is the `interiors.py` fit-out (newel stair, chimney breast, turret
closets); the ward's tall tower house has its own rooms round the switchback (above).

| floor | tall tower | short tower |
|---|---|---|
| +0 | Store: cask rack (barrels on their side, 2 high), upright barrels, chests, hay, a barrel under the stair, front door, stair foot | Store: cask rack, barrels, hay, chests, a barrel under the stair; the stair starts at the door |
| +6 | Hall: long table with benches, lord's seat, red runner, sideboard, fireplace, lanterns, candles | Hall: table along the back wall with a bench, lord's seat, sideboard, fireplace |
| +12 | Lord's chamber: bed, night stand, chest, wardrobe (planks + open trapdoors), rug, writing desk and chair, fireplace | Lord's chamber: bed, night stand, chest, wardrobe, rug, writing desk, fireplace, 2 turret closets |
| +18 | Study / armoury: bookshelves (3 high), crafting table, desk and chair, two armour stands, chest, 3 turret closets | - |
| garret | Bunks along the left eave (3 beds), hay, chests, lantern under the ridge | 3 bunks along the back eave, hay, chest, lantern |

## Renders

- `tall_cut_fl`, `tall_cut_bl`, `short_cut_fl`, `short_cut_bl`: cutaways.
  The roof slope nearest the camera is lifted (`interiors.open_roof`) so
  the garret shows; the turrets and the chimney stack stay.
- `plan_<room>` and `plans` (tall), `short_plan_<room>` and `short_plans`.
- `section`: tall tower, through the fireplaces, looking back.

## Interior block list

Structure: stone, smooth stone, stone bricks, polished andesite (newel) and
polished-andesite stairs (treads), stone-brick wall and spruce fence
(rails), dark oak planks, dark oak log (beams), spruce planks, deepslate
bricks (breast), polished deepslate (mantel, hearth).
Furniture and light: spruce slab and stairs, dark oak slab and stairs,
barrel, chest, bookshelf, crafting table, red bed, blue bed, red carpet,
spruce trapdoor, armour stand, hay bale, campfire, lantern, candle.

## Open estimates

- Stair corners (tall back-right, short front-left) and their landings.
- Tread material (polished andesite).
- Room programme and furniture.
- Fire openings 2 wide on the 2-wide breast.

# Bell tower with an enchanting room

> **Superseded.** The enchanting bell tower is now designed in the enchanting
> bell tower thread, option F (`scenes/greymantle/enchant_tower_f.py`, on
> that thread's branch). The stand-in shell and interior below
> (`bell_tower.py`, `interiors_bell_tower.py`) stay in the repo for reference
> but are no longer the proposal. The plain kit chapel tower is fitted out in
> "Chapel" under "Larger modules" below.

A larger bell tower option with a full enchanting room at the top, in
diorite and purple stained glass with amethyst accents. Builder:
`bell_tower.py`. Renders:

    python -m blockrender scenes/greymantle/interiors_bell_tower.py

writes `out/interiors_bell_tower_{cut,enchanting,plans,plan_<room>}.png`
and prints the stair / slab check and the enchanting check.

## Stand-in shell (PROPOSAL for the exterior thread)

The exterior belongs to the catalogue thread; this shell only gives the
interior something to sit in. All `SHELL_*` constants are ESTIMATE.

| | proposal |
|---|---|
| Footprint | octagon 11 x 11, 3-block chamfers, 1-block walls (interior 9 x 9 with 2-block chamfers) |
| Walls | 24 rows = 4 storeys of 6; slabs at g+4..5, g+10..11, g+16..17 and the deck g+22..23 |
| Materials | polished diorite walls, 2-row stone-brick base course |
| Door | -x face, centre, towards the chapel nave |
| Windows | lower storeys: clear panes, 1 wide x 2 tall, centre of each straight face (ground one row up, above the base course) |
| Enchanting storey | purple stained-glass panes, 3 wide x 3 tall (floor + 1..+ 3) on the 4 straight faces, amethyst sill and head; amethyst panels on the 4 chamfer faces |
| Belfry | open lantern on the deck: 5 x 5, 4 diorite corner posts 5 rows tall, diorite ring beam, bell on a dark-oak beam; slate skirt (2 rings of stairs) round the deck edge |
| Spire | slate, octagonal stages 7 / 5 / 3 wide, chiseled stone and fence finial |

Compared with the kit chapel tower (7 x 7, 18 rows, bell stage at +12),
this is a wider and one storey taller tower: the enchanting room needs a
5 x 5 shelf ring plus a walkway round it, which a 5 x 5 interior cannot
hold.

## Storeys

| floor | room |
|---|---|
| +0 | Vestry / entrance: door to the chapel, vestment chests and press, wall bench, runner, stair foot |
| +6 | Library / archive: bookshelves 3 high on the right wall and the front, lectern, reading desk with candles, archive chest |
| +12 | Bell-ringers' room / store: bench, barrels, hay, chests |
| +18 | Enchanting room (clear rows +18..+21) |
| +24 | Belfry deck (2-block slab g+22..23 is the enchanting room's ceiling) |

Floors: ground stone / smooth stone; +6 and +12 dark oak beams + spruce
planks; enchanting floor dark oak beams + dark oak planks; deck dark oak
beams + stone bricks.

## Stair

- Hugs the wall: one tread per cell round the interior's outer cells (a
  32-cell loop, 2 cells on each chamfer), clockwise on the plan. 5 treads
  per storey, polished-andesite stairs. It uses about two thirds of the
  loop over 3 storeys; the right side is never under the stair.
- Landings (searched like the tower houses): ground (7, 8); +6 (3, 8);
  +12 (1, 4), (1, 3); +18 (5, 1), the front centre, outside the shelf ring.
  The door cell (1, 5) is never a tread at ground level.
- Openings 3 cells each; rails as in the tower houses, except inside the
  5 x 5 shelf ring area, which stays clear.
- The belfry deck has no hatch: how the bell is reached (ladder hatch or a
  stair continuing up in the enchanting room) is still open.
- Check result: rises 0 or 1, at least 2 air over every walking cell, every
  landing opens onto its floor, every slab outside the opening exactly 2
  solid: 69 cells on the ground and the deck, 66 on the three upper floors
  (3 opening). RESULT: PASS.

## Enchanting room rules (Java game rules, checked by `check_enchanting`)

- A bookshelf counts if it is at (dx, dy, dz) from the table with
  max(|dx|, |dz|) = 2 and dy = 0 or 1, and the block halfway between,
  (dx / 2, dy, dz / 2) rounded toward zero, is air. 15 shelves give the
  maximum (level 30 offers); more do nothing.
- Layout: table at the centre (5, 5) at floor level; 15 bookshelves on the
  5 x 5 ring round it at table level, the 16th cell (5, 3), front centre,
  left open as the entrance; the 3 x 3 inside the ring is air at both
  levels. The upper layer of the ring holds no bookshelves (15 is already
  the maximum): candles on the 4 corners and amethyst clusters on 3 sides.
- The stair lands at (5, 1), outside the ring, straight in front of the
  gap: landing -> (5, 2) -> gap (5, 3) -> table.
- Check result: exactly 15 valid shelves, all at dy = 0, none blocked, air
  between the table and every shelf, the gap open 2 high. RESULT: PASS.
- Extras: lectern on the left, lapis chest on the right, amethyst plinths
  with clusters in three corners, a lantern behind the table.

## New blocks (library)

enchanting table (obsidian sides, red cover, floating book), bell (gold,
under a beam), lectern, purple stained glass and pane, amethyst block,
amethyst cluster (cross sprite, faint glow), obsidian.

## Open estimates

- Every `SHELL_*` dimension (octagon 11, chamfer 3, 24 rows, lantern 5 x 5,
  spire stages): for the exterior thread to confirm or replace.
- Stair route and landings; belfry access.
- Room programme of the lower storeys.

# Worker rooms (rule)

**Every larger building gets a small worker's room with a bed** (USER),
so the player can sleep anywhere and set the spawn point there.

- Applies to every module larger than a single tower house room: gatehouse,
  great hall, corner and interval towers, chapel (and any later large module).
- Contents, at minimum: a bed (blue, the worker colour), a chest, a crafting
  table or a barrel (most get both), and a candle or a lantern.
- The bed, chest and table/barrel must each have a reachable floor cell beside
  them; the room must be reachable on foot (or by a checked ladder) from the
  building's door. `interiors_modules.check_room` tests this.
- Close-ups of all five: `out/interiors_worker_rooms.png`.

| Module | Worker's room | Floor | Contents |
|---|---|---|---|
| Gatehouse | gatekeeper's room = left guard room, x 2..4, z 0..4 | ground (g) | bed (2, 3..4), chest (4, 4), barrel + candle (3, 4), crafting table (2, 0), barrel (4, 0), lantern; door into the gate passage at (5, 2) |
| Great hall | gallery room over the end bay, x 2..3, z 2..7 | g+6 | crafting table (2, 2), bed (2, 3..4), chest (2, 5), barrel + candle (2, 6), lantern on the gallery rail (4, 4); ladder arrives at (2, 7) |
| Corner tower | worker's bunk / guard post | storey 1 (g+6 = wall walk) | bed (-2..-1, -2), chest (-2, 0), barrel + candle (-2, 1), crafting table (0, -2), lantern |
| Interval tower | tiny bunk room, 3 x 4 | storey 1 (g+6) | bed (15, -2..-1), chest (16, -2), barrel + candle (15, 0), lantern |
| Chapel | priest's / worker's cell in the bell tower | storey 1 (g+6) | bed (9, 3..4), chest (9, 5), crafting table (13, 3), barrel + candle (12, 6), lantern |

# Larger modules

Builders: `interiors_modules.py` (each takes the kit's `cx0, cz0, g, p`, builds
the kit shell and fits it out; the gatehouse goes through
`rooms.gatehouse_armory`). Scene:

    python -m blockrender scenes/greymantle/interiors_modules_render.py

writes `out/interiors_{gatehouse,great_hall,corner_tower,interval_tower,chapel}_*.png`,
`out/interiors_towers_plans.png`, `out/interiors_worker_rooms.png` (+ one
close-up per worker room) and prints the checks. `ONLY=<module>` renders one.

Coordinates below are local to the module's cell (x, z from `cx0, cz0`), as in
catalog.md. Everything is ESTIMATE (a proposal) except the 2-block floors (USER)
and the 6-row storey (AGREED).

## Checks (all modules)

New generic helpers in `interiors.py`:
- `check_ladder`: a ladder in every row from the foot to the slab under the
  arrival floor, each backed by a solid full block on its `wall` side, 2
  clear (air or ladder) at every rung, 2 clear over the top rung and a floor
  cell to step off onto.
- `check_slabs`: every floor cell outside the listed openings is exactly 2
  solid blocks (and the row under it is not more floor, except over listed
  walls or partitions); openings must be really open (no 1-block shelf).
- `check_walk`: a walked route (stairs, dais steps, yard flight) has rises of
  0 or 1, something to stand on and 2 clear rows over every cell.

The only openings cut in any kit slab are 1 x 1 ladder hatches. Result of the
last run: **PASS for every module** (output below, world = local coordinates).

```
gatehouse:
  ground -> armory: ladder (11, 4) rungs y 1..6 (6 rungs), backed on +z, 2 clear at every rung, steps off at walk y=7
  armory floor: 54 cells exactly 2 solid, 1 opening [(11, 4)]
  roof deck: 55 cells exactly 2 solid; ground floor: 40 cells
  gatekeeper's room: 9 walkable cells; bed, chest, barrel, crafting table all reachable
  guardroom: 9 walkable cells; weapon chest, lever, ladder all reachable
great_hall:
  bay -> gallery: ladder (2, 7) rungs y 1..6, backed on -x (west gable), steps off onto (3, 7)
  gallery slab: 17 cells exactly 2 solid, 1 opening [(2, 7)]; hall floor: 66 cells
  door -> screens passage -> dais: 13 cells, rises [0, 1]
  gallery worker's room: 7 walkable cells; bed, chest, barrel, crafting table reachable
corner_tower:
  ground -> deck: ladder (2, -2) rungs y 1..12 (12 rungs), backed on -z, steps off at the deck
  floors g+6 and g+12: 24 cells exactly 2 solid each, 1 opening [(2, -2)]; ground: 25
  worker's bunk: 20 walkable cells from the walk doors; everything reachable
interval_tower:
  ground -> deck: ladder (17, -2) rungs y 1..12, backed on -z
  floors g+6 and g+12: 11 cells exactly 2 solid each, 1 opening [(17, -2)]; ground: 12
  worker's bunk: 8 walkable cells; everything reachable
chapel:
  vestry -> cell -> bell stage: ladder (10, 6) rungs y 1..12, backed on +z
  tower floors g+6, g+12: 20 cells exactly 2 solid, 1 opening [(10, 6)]; spire deck g+18: 21 cells
  nave + tower ground: 71 cells; aisle -> altar step rises [0, 1];
  nave -> kit door (8, 4) -> vestry level, 2 clear either side
  priest's cell: 16 walkable cells; everything reachable
OVERALL: PASS
```

## Gatehouse (`interiors_modules.gatehouse`)

Shell: kit v3 gatehouse, body x 1..13, z -1..5, interior x 2..12, z 0..4;
gate passage x 6..8 at ground; slabs g+4..5 (armory floor) and g+10..11
(roof deck), both kept solid.

| Floor | Room |
|---|---|
| ground, left (x 2..4) | **Gatekeeper's room (worker's room)**: see "Worker rooms" |
| ground, passage (x 6..8) | gate passage, cobblestone floor; the kit's raised portcullis |
| ground, right (x 10..12) | **Guardroom**: portcullis winch stand-in (grindstone as the drum at (10, 0) with a chain up to the ceiling, lever on the partition at (10, 1)), weapon double chest (12, 0..1), stool (spruce slab, (12, 2)), armour stand (12, 3), lantern, ladder up |
| g+6 | **Armory** (function rooms thread, `rooms.room_armory`, unchanged programme); its yard ("deck") stair outside the +x wall |
| g+12 | roof deck under the kit's hipped roof (as in the kit) |

- Partitions: stone-brick walls at x 5 and x 9 (z 0..4, 4 rows) beside the
  passage, each with a dark oak door at z 2.
- Ladder: (11, 4) against the back wall (+z), rungs g..g+5, through a 1 x 1
  hatch in the armory floor; it arrives at armory interior cell (9, 4),
  which the armory leaves free. A 3-wide room has no room for a stair with
  headroom, so a ladder it is. The armory is also reached by the wall walk
  (doors in both side walls at g+6, kit v3); the function-rooms yard stair
  and +x armory door were dropped (they clashed with the curtain).
- Flanking towers: tops as in the kit (no interior work).
- Renders: `interiors_gatehouse_cut.png` (two cutaways side by side: front-left
  shows the gatekeeper's room, front-right the guardroom and ladder; a
  single view cannot show both rooms past the partitions),
  `interiors_gatehouse_plans.png` (ground + upper).

## Great hall (`interiors_modules.great_hall`)

Shell: kit great hall with the door on the west gable (`door='-x'`, as in the
ward), interior x 2..12, z 2..7, one double-height storey. Fit-out:

- **Open to the roof**: the kit leaves the hall open to the roof (no cap row).
- **End bay** at the door gable, 3 deep (x 2..4):
  - ground: screens passage z 4..5 straight in from the door; buttery in
    front (cask rack (2, 2..3) 2 high, chest (3, 2)), pantry behind (barrels
    (3, 7) 2 high, chest (3, 6)); a spruce-plank screen at x 4 (z 2..3 and
    6..7, 4 rows) open at the passage; lantern over the passage.
  - **gallery slab** x 2..4, z 2..7 at g+4 (dark oak planks) and g+5
    (spruce planks): exactly 2 thick, one opening (the ladder).
  - g+6: **worker's room** (x 2..3) on the **minstrels' gallery**, with a
    spruce-fence rail along x 4 overlooking the hall.
  - Ladder (2, 7) against the west gable, rungs g..g+5.
- **Main hall** x 5..12: dais x 11..12 (spruce planks, 1 high); high table
  (dark oak slabs) at x 11, z 3..6 with chairs (dark oak stairs) at x 12; two
  long tables x 6..9 at z 3 and z 6, benches on the wall side (z 2 and z 7),
  so the middle z 4..5 stays a free aisle in line with the door; candles.
- **Fireplaces** on the back wall, each directly under a kit chimney stack
  (west x 5 = `kit.HALL_CHIMNEY_W`, east x 10; both stacks start at roof
  level, top + 1): campfire at z 7, polished-deepslate mantel at g+2 and a
  hearth stone in the floor in front, as in the tower houses. Above the
  mantel a deepslate-brick chimney breast, 1 deep, runs up the back wall to
  the wall top, where the stone-brick stack carries on through the roof. No
  stepped flue.
- Banners: two over the high table on the east gable, two on the front wall.
- Chandeliers: dark oak tie beams across the hall at x 6 and x 9 (top wall
  row), two chains and a lantern on each (4 lanterns).
- Windows: the tall windows at x 3 (front and back) fall in the bay: they
  light both the buttery and the gallery room, with the gallery slab edge
  behind the glass at g+4..5. Nothing stands in front of any glass; the door
  and passage are clear.
- Renders: `interiors_great_hall_cut.png`, `interiors_great_hall_plan.png`
  (ground + gallery), `interiors_great_hall_section.png` (across the bay at
  x 2, looking east: the 2-block gallery slab, ladder, worker's room, rail).

## Corner tower (`interiors_modules.corner_tower`)

Shell: kit v4 corner tower 7 x 7 at local -3..3 on both axes (2 storeys + deck,
`n=2`; `n=3` gives the 3-storey variant), interior x -2..2, z -2..2; built
with short curtain stubs on both sides so the walk doors connect.

| Floor | Room |
|---|---|
| ground | store: barrels 2 high (-2..-1, -2), (-2, -1); chests (-2, 1..2); hay (0, -2); lantern. Entry from the kit's ground door in the inner corner (3, 3), through (2, 3) to (2, 2) |
| g+6 (= wall walk) | **worker's bunk / guard post**; entry from both walk doors at (2, 1..2) and (1..2, 2) |
| g+12 | deck |

- Ladder: the kit's ladder at (2, -2) on the outer (-z) face, through both
  slabs to the deck: rungs g..g+11, 1 x 1 hatches at g+4..5 and g+10..11.

## Interval tower (`interiors_modules.interval_tower`)

Shell: kit interval tower 5 x 6 (local x 14..18, z -3..2), interior x 15..17,
z -2..1; curtain stubs on both sides.

- Ground: small store: barrels (15, -2) 2 high and (16, -2), chest (15, -1),
  hay (15, 0), lantern. Ground door on the ward side enters at (15..16, 1).
- g+6: **tiny worker's bunk room**; the row z 1 stays clear between the two
  walk doors.
- Ladder: the kit's ladder (17, -2) on the outer face, through both slabs to
  the deck (rungs g..g+11).

## Chapel (`interiors_modules.chapel`)

Shell: kit chapel, nave x 1..7, z 3..14 (interior x 2..6, z 4..13) and the
octagonal bell tower x 8..14, z 1..7 (interior 19 cells), 3 storeys.

- Nave: open to the roof (as built by the kit). Red-carpet centre aisle x 4; pews (spruce stairs facing the
  altar) at x 2..3 and 5..6 in rows z 6, 8, 10; altar step z 12..13 (polished
  andesite, 1 high); altar (chiseled stone bricks) at (4, 13) with a candle on
  it and two either side, a banner above; lectern at (5, 12) on the step. The
  rose windows are the kit's (gables, g+7..8).
- Door nave -> tower: the kit's, through the nave wall (7, 4) and the
  tower's west face (8, 4) at g..g+1 (dark oak door in the tower face,
  chiseled lintel). The vestry keeps (9, 4) in front of it clear.
- Tower ground (vestry): chest (13, 3), barrel (13, 5), armour stand as the
  vestment stand (12, 6), bench (11, 6), lantern.
- Tower g+6: **priest's / worker's cell**.
- Tower g+12: bell stage with the kit's four openings; the bell hangs at the
  centre (11, 4) from the deck slab (g+16..17), at g+15.
- Ladder (10, 6) on the back wall (+z), rungs g..g+11, hatches in the g+4..5
  and g+10..11 slabs; the spire deck slab stays whole.
- Renders: `interiors_chapel_cut.png` (nave from the front-left with the roof
  removed; tower from the front-right), `interiors_chapel_plans.png` (ground,
  cell, bell stage).

## Library additions

`lever` (on its `wall` side) and `chain` (thin vertical links), for the
portcullis winch and the chandeliers.

## Deviations and open points

- Gatehouse: the armory was refit to kit v3 during the merge (frame moved to
  `GATE_FRONT`; spare-gear chest and weapon rack moved off the new wall-walk
  doors; see ROOMS.md). The armory's yard stair, which clashed with the
  curtain at z 0..2, was dropped by the function-rooms thread; the armory is
  reached by the wall-walk doors and this ladder.
- The tower plans show the curtain stubs only for context.
