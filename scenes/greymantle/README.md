# Greymantle

The *greymantle* style is the grey stone castle look: stone-brick walls
weathered with cracked and mossy bricks, a cobblestone base, polished diorite
and deepslate-brick accents and a mantle of deepslate-tile roofs
(`styles/greymantle.json`). Every building and structure made in it is a module
here: the walls, gate and buildings on **16 x 16 plot modules**, and the
standalone buildings and structures in the same stone.

Järngård, the walled-ward city built in this style, has its own folder,
`scenes/jarngard/` ([README](../jarngard/README.md)): the layout of ward 1, the
proposed logging ward 2 and the wards 1 to 4 site plan. The modules below stay
here, with the ward file they are placed by (`wards/v10_ward.json`).

## Ward 1 modules

The curtain, its towers and the gatehouse, and the buildings on ward 1's plots. The ward
is a 4 x 4 grid of plots inside a 4-thick curtain centred on the plot seams, with corner,
seam and gate towers (the layout and its history are in Järngård's README).
The curtain has the **railed** design (Dec 2026, `buildings/curtain.json`
variant `railed`; renders, a 3D viewer and a Litematica file from
`curtain_scene.py`): the walk at g + 7 (counted in game) behind a stone parapet
on two tiers of polished diorite corbels, a deepslate brick wall rail with a
deepslate block post every 5 and a deepslate lantern post every 10, a deepslate
buttress under each lantern post (a long diorite quoin at row 2 and a diorite
block where it meets the corbels), a flush diorite base course over the
cobblestone plinth and a 1 x 3 slit with a chiseled stone head in every bay.
The corner towers (`buildings/corner_tower.json` variant `railed`, form
`railed_corner`) and the gatehouse (`buildings/gatehouse.json` variant `railed`)
match it: plain stone corners, a diorite band and corbel ring, a stone parapet
and the deepslate rail with tall lantern posts at the corners; the gatehouse's
roof is replaced by a flat stone-brick deck. The seam towers (`buildings/seam_tower.json`
variant `railed`, form `railed_seam`) get the same railed top, their decks level with the
corner towers'.

The wall is drawn by the castlekit curtain form, not in Mason. Writing it in
Mason (`curtain.mason` writes the earlier `buttressed` face) would need words
for: a wall rail with posts on a world grid (block posts every 5, lantern posts
every 10), buttresses aligned to that grid and joined to the post above,
quoins and a corbel-row join block on a buttress front, a slit with a head
block in each bay between buttresses, a walk height set apart from the storey
height, and a railed head (rail, corner lantern posts with their feet) for a
tower or gate body in place of merlons. Every plot has a 2-block border, so
two neighbouring plots leave a 4-wide gravel lane between them and every
building stands on its plot's 12 x 12 usable area (or on whole plots).

The stable (Dec 2026: in the corner of the castle, with the fenced pen's gate on the
castle gate's side): the
range stands at the west end of its row, in the north-west corner by the corner tower,
with its stall fronts facing east into the paddock. The paddock runs east to the lane
beside the gate court, and its gate is in that east fence. The hay door is in the south
gable and the trough is against the front curtain. Before, the range stood at the east end
by the gate court and the paddock gate opened onto the south lane.


The tall tower house (Dec 2026: stairs added that fit within the tall tower house as
designed): the shell had 2-block floors on every storey
but no way between them. It has no turning treads: wherever the stair changes direction there is a
flat block landing, so in place of the 3 x 3 newel stair of `interiors.py` it has a 2 x 5
switchback along the south (back) wall instead: from a 3-cell floor landing at the west end, 3
polished andesite treads up east, a flat 2-cell half-landing of polished andesite blocks across
the east end at floor +3, 3 treads back west, the top one set in the next floor flush with it,
where the floor landing turns flat into the next flight (3 stairs up one way, 3 up
the other). Every tread is in a straight run; every change of direction is on a
flat landing (checked). A 5-cell opening in each floor and guard rails. Walls, windows, door,
turrets, roof, floor heights and footprint are unchanged, and every window stays clear. It is
the `stair` measurement of `buildings/tall_tower_house.json` (`parts.landing_stair`);
`tall_tower_house_stair.py` draws it (cutaways, sections, a plan of every floor) and checks it.
In world coordinates the stair occupies X 2678..2682, Z -182..-181; the ground-floor landing is
X 2678..2679 (Y 93), the half-landings are X 2682, Z -182..-181 at Y 96, 102, 108, 114, and the
last tread up into the garret is at X 2679, Z -181 (stair block at Y 116, walked at Y 117),
onto the garret landing at X 2678.

Then the bottom level got a floor. The ground storey had walked on the plot's grass
pad inside the walls; it now has its own 2-block floor like every other storey, smooth stone
on stone (INTERIORS.md "Floors"), over the whole 6 x 8 interior, its top at the existing
walking level, so the door, the stair's foot and every height stay where they were. It is the
`ground_floor` measurement of `buildings/tall_tower_house.json` (style roles `ground_floor`
and `ground_floor_base`; off by default, so the short tower house is unchanged). In world
coordinates it fills X 2677..2682, Z -188..-181, smooth stone at Y 92 and stone at Y 91.

Then the rooms (plan settled, Dec 2026): ground floor store (cask rack, upright
barrels, a double chest, hay), storey 1 hall (long table with benches, lord's seat, red
runner, sideboard, a fireplace, lanterns, candles), storey 2 the main bedroom (ROOMS.md, the
wardrobe moved to the east wall clear of the stair landing), storey 3 personal storage
(ROOMS.md, the back-left double chest moved to the north wall), garret (3 bunks, hay, chests,
a lantern under the ridge). Furniture only: walls, windows, door, floors, stair and rails are
untouched, nothing stands on a stair, landing or opening cell, on the way off a landing or in
front of a window, and every chest, barrel, bed and work block is reachable on foot from the
landing (`castlekit.fitouts.check_fit_out`). The shell has no chimney breast inside, so each
fireplace is a campfire against the east wall under an upside-down stone-brick stair hood; the
turrets have no closets (their insides are the tower's solid corners), so the storey 3 corner
nooks under the turret corbels take a barrel each. It is the `fit_out` measurement of
`buildings/tall_tower_house.json` (table `castlekit/fitouts.py` TALL_SWITCHBACK, every cell
with its source; off by default, so the short tower house is unchanged);
`tall_tower_house_rooms.py` draws every room (a cutaway, a view and a plan of each floor) and
runs the checks. The 6 item frames are entities: the 3D files list them to place by hand.

The views draw the ward the right way round: looking south from outside the gate, east is
on the left, as in game (see `castlekit/handed.py`).


## Standalone buildings and structures

Greymantle builds that are not placed in ward 1, each with its renders and 3D
files (where it has them) in its own frame:

- **Logging hut**: a plot module (`logging_hut_*.py`, `LOGGING_HUT.md`).
- **Ward keep**: a 100-block keep tower on a 2 x 2 plot, with a 75-block
  variant (two 24-tall tiers under a 16-wide spire) as concept renders
  (`ward-keep/`).
- **Watch tower**: a frontier sentry outpost on one plot: a 31-tall stone
  watch tower in a walled yard (`watch-tower/`, a design proposal).
- **Cliff dock**: a dock, cliff stairway and boathouse on a small cliff in
  front of the castle (`cliff-dock/`), with eight ship options to moor at its
  crane berth (a design study).
- **Lighthouse**: a tall, skinny round stone lighthouse with a newel (spiral)
  stair all the way up into a small bare glass lantern (no gallery,
  no railing), and a keeper's cottage, on a sea-cliff headland (`lighthouse/`, a
  proposal; every size an estimate). Its **round-outline** variant keeps the
  inside and makes the exterior rounder: circles with a 3-block flat on every
  face, 9 wide to 7, walls 2 thick, a 7-wide round lantern.
- **Nether portal hall**: a cross-gabled stone hall on one plot (everything
  above ground on the usable 12 x 12 inside the gravel lane) whose taller
  portal bay houses a working Nether portal (3 x 4 inside a 5 x 6 obsidian
  frame) on a one-step blackstone dais under a pointed blackstone arch, with
  a storage vault for Nether materials under the whole plot below it,
  reached by a 6-tread stair (`nether-portal/`, a proposal; every size but
  the vault's extent an estimate). Separate from the
  lava house's portal room variant.
- **Tavern**: a drinking and lodging house on **one 16 x 16 plot** (everything
  above grade on the usable 12 x 12, a small front lawn and grass strips left
  round it): a stone ground storey with the taproom, hearth and bar over a
  barrel cellar, and a timber-and-plaster upper storey jettied over the front
  with three guest rooms, under a steep gable roof with a stone chimney
  (`tavern/`, a proposal; sizes estimates except the plot rules).
- **Apothecary**: an oast house for brewing on **one 16 x 16 plot**
  (everything above grade on the usable 12 x 12, grass left round it): a
  round stone drying kiln 7 wide under a steep conical roof and a calcite cowl
  (stillroom with cauldrons round a fire pit and a copper still, a drying
  floor of hanging herbs up a curved stair) joined to a low hipped
  rubble-stone shop range (7 x 5) with the cleric's bed beside the brewing
  stand, and a walled herb bed (`apothecary/`, a proposal, the dark
  colourway; sizes estimates except the plot rules).
- **Dyehouse**: the workshop of Färgargården, Järngård's proposed dye ward,
  on **one plot** kept 2 blocks clear of the curtain (10 x 12): a dye room and
  a textile room over two standard chunk vaults, one under the building and one
  under the free yard behind, joined by their hall (8 copper chests fed by hidden
  hopper lines from deposit barrels in the building, one column per colour of dye,
  wool and concrete, plus the 10 dye inputs), a loft of single chests for
  carpets, beds and banners, and the 16 banners on the west wall and the gable (`dyehouse/`, a proposal; sizes estimates except the plot rules).
- **Kiln house**: Färgargården's kiln on the ward's back-east corner plot,
  10 x 8 so it keeps 2 blocks to both curtains and the corner tower: 2
  furnaces with a hopper above and beside each, a chimney, and the standard chunk vault below (16
  stained glass and 14 terracotta; the last 2 terracotta, the glazed
  terracotta and the raw stock in barrels in the kiln room) (`kiln_house/`, a proposal; sizes estimates except the plot rules).
- **Butcher**: the butcher villager's job site on **one 16 x 16 plot**
  (usable 12 x 12): a front-gabled stone shop with an open window over a
  stall board, meat on chains and a hoist beam, the butcher's bed in the loft
  and a cold store of packed and blue ice in the cellar; beside it a hipped
  rubble smokehouse with the smoker (the only job block) on a working hopper
  feed, a hearth under a hood with a tall stack, and curing racks; a walled
  back yard with a gate (`butcher/`, a proposal, the light colourway; not
  placed in the ward, plot (2, 1) the candidate; sizes estimates except the
  plot rules).
- **Bank**, in two sizes (`bank/`, a proposal, the light colourway; sizes
  estimates except the plot rules): high-value items in a vault on the top
  floor behind a redstone-locked iron door, storage and the counting room
  below it, villager tellers at a trading desk in the banking hall. The
  **small bank** on **one 16 x 16 plot** (a 10 x 10 block, 3 x 3 corner
  towers, a two-column portico, two tellers); the **large bank** on **two
  whole plots side by side** (32 x 16, usable 28 x 12: 5 x 5 corner towers
  to Y 126, a six-column colonnade, six tellers, a spiral stair tower, an
  attic strongroom with the beacon over the vault).
- **Apiary**: a beekeeper's yard on one plot: twelve beehives (two rows of
  six) on carpets over lit campfires under a small open timber honeycomb
  building with a double-sided tile gable and a walk all round the hives,
  flower beds, a spruce fence and gate that run into the apiary shed's front
  corners, and the apiary shed, a small stone-brick lean-to whose roof is
  tall at the front
  (`apiary/`, a proposal; no site chosen yet).
- **Barracks**: the garrison's quarters on **two 16 x 16 plots side by side**
  (usable 28 x 12): the stepped-terrace massing of the terrace bank concept
  made military, with crenellated parapets, arrow slits and red garrison
  banners. A mess hall with an entry guard post, two long tables with
  benches, a hearth and a cook's corner; a bunk tier with the sergeant's room
  and ten beds, each with a footlocker chest; on top, the garrison's own kit
  room (armour stands, a weapon rack, grindstone and anvil) behind a
  lever-locked iron door, its lid a crenellated watch platform; terraces with
  external stairs as the drill ground (`barracks/`, a proposal; sizes
  estimates except the plot rules).
- **Windmill**: a slender tower mill on **one 16 x 16 plot**, to stand
  beside the food farm, centred with open grass all round: a low
  one-storey octagonal cobblestone base 9 across under a deepslate-tile
  roof ring holds the store (hay, grain barrels, chests), the front door
  and the farm door; out of it rises an octagonal stone-brick tower 7
  across stepping in to 5 (milling and bin storeys, dark-oak curb), 25
  tall to the ridge, a dark-oak cap under a deepslate-tile roof, and four
  lattice-and-wool sails on a windshaft out toward the lane, clearing the
  ground by 15. One pair of millstones under a hopper chute, the grain bin
  above, brake wheel and sack-hoist head in the cap, ladders between
  floors (`windmill/`, a proposal; sizes estimates except the plot rules).
- **Bakery**: a baker's shop on **one 16 x 16 plot**, written, like the
  wayside chapel, in Mason's YAML form first, with no Python form: a 7 x 6
  stone shop with polished diorite quoins, a loft under a steep slate gable
  lit by a dormer, a door hood on posts and a shop window, and against its
  east wall a lower brick bakehouse under a hipped roof, its chimney stack
  at the back over a domed brick oven; inside, written in the YAML too, a
  counter, a window of cakes and the baker's loft, a hanging sign and a
  banner outside; barrels and hay before it (`bakery/bakery.mason.yaml` and its `.mason` twin, a proposal; sizes
  estimates except the plot rules).
- **Mini gate between wards**: ward 1's east curtain kept as the wall between
  ward 1 and a new ward 2, pierced by a small gate on a plot seam, so the
  4-wide lane runs straight through (`mini-gate/`, a proposal). Form A
  converts the east seam tower as built: a 2-wide x 4-high passage through
  its ground storey, 15 blocks out and 8 in, with the walk and the upper
  storey untouched. B is a new 8 x 4 gate tower in the curtain band, and B2 a
  plain arched passage through the curtain, both 4 wide (the gatehouse's
  width). An alternative to the recorded push-out growth (`catalog.md`), with
  a context render of ward 1 and a staked 2 x 4-plot ward 2.
- **Bridges** (`bridges/`, concepts): the stone arch bridge (`stone-arch/`,
  the castle's stone palette with its own role table: one design, the castle
  wall's body on 20-block bays with the drawn arch, 5 wide throughout) and the
  timber covered bridge (`timber/`, spruce and dark oak from the farmhouse
  cottage and logging hut, on stone abutments, a short and a long span).
- **Path** (`path/`, a proposal): a 5-wide path in the stone of the
  stone arch bridge (20-block bays, the drawn arch, 5 wide throughout):
  a 3-wide walk between two flush stone-brick edge rows (the deck's face
  rows), no curb, no railing. The walk is the chosen one of ten proposals,
  the chevron walk, made more random: a per-block random mix of the bridge's
  stones with a faint chevron and no straight lines of one block. Chiseled
  inlays mark the edge rows on the 5s, and the bridge's lantern posts stand
  in pairs on the edge rows where the path crosses an in-game x or z ending
  in 0. Laid from centreline waypoints, the same cells in three stages
  (dirt path + torches, cobblestone +
  torches, the full build with the lantern posts); with curves, a crossing, a T junction,
  slopes, a landing at the foot of the castle's 4-wide gate stairs, and a
  bridge head where the path meets the bridge's 5-wide deck row for row. The
  ten proposals stay as the record, with a phone-sized comparison sheet
  (`path/proposals.py`).
- **Standard chunk vault** (`vault/`, the standard since Dec 2026): the vault
  a city digs under every chunk before its building goes up. Each chunk's
  outer row is hall, so neighbours join into 2-wide halls on every chunk
  line; a 1-thick ring seals a 12 x 12 golem vault on the Model one room
  rules, under a stair core that can sit in any corner, slide along a wall
  or go deep. Copper chests sit in wall slots; a deposit barrel can stand
  anywhere on the building floor. Levels are relative to g (Järngård:
  g = Y 93, see `../jarngard/README.md`); the farmhouse cottage is the
  worked example.

Each of these folders keeps its own builder ("kit") code and README, which is
the module page's notes. The farmhouse cottage's own renders and 3D files use
its ward plot (3, 2).

## How it is built

- Styles, building specs and ward files drive the layered tooling in
  `castlekit/` (see `styles/README.md`); a few modules have their own builder
  scripts (`food_farm.py`, `farmhouse_ranch/cottage_kit.py`).
- Mason, the plain-text build language (`docs/tools/mason.md`), is growing
  into the style's design language: `greymantle.theme` gives a Mason house
  the style's blocks, weathered walls and steep roofs, and the farmhouse
  cottage and the tavern are written in Mason too
  (`farmhouse_ranch/cottage.mason` and `tavern/tavern.mason`, each rendered
  beside its Python module by `python -m blockrender.mason build`, from the
  `.mason` file and its `<stem>.mason.toml` sidecar; the Python side of each
  comparison comes from `mason_compare.py`). Which
  modules Mason can write next is in `docs/tools/mason-greymantle-inventory.md`.
- `ward_scene.py` renders the ward 1 modules on their plots (the whole-ward
  views are Järngård's, `scenes/jarngard/ward1_scene.py`); each module page
  lists the scene that renders it and offers its Litematica, structure-block
  and viewer files.
- Background and history: `catalog.md` (grid, storey standard, materials and
  earlier layouts), `GOLEM_VARIANTS.md` (the storage vaults; the standard chunk vault,
  `vault/README.md`, builds on its Model one room).
