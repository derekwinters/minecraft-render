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

Ward 1 builds the ring from Mason: `curtain.mason.yaml` (the wall run with its
field face, the railed walk, the gap for the gatehouse and the four corner and
three seam towers, railed) and `gatehouse.mason.yaml` (the twin-tower gatehouse
on the gate plot), named by `"mason"` on the curtain and the gatehouse in
`wards/v10_ward.json`; the plain-arch gate form is
`gatehouse_plain_arch.mason.yaml`. The castlekit forms stay for ward 2 and
Järngård's dye ward, which build their rings with them. Every plot has a 2-block border, so
two neighbouring plots leave a 4-wide gravel lane between them and every
building stands on its plot's 12 x 12 usable area (or on whole plots).

The stable (Dec 2026: in the corner of the castle, with the fenced pen's gate on the
castle gate's side): the
range stands at the west end of its row, in the north-west corner by the corner tower,
with its stall fronts facing east into the paddock. The paddock runs east to the lane
beside the gate court, and its gate is in that east fence. The hay door is in the south
gable and the trough is against the front curtain. Before, the range stood at the east end
by the gate court and the paddock gate opened onto the south lane.


The tall tower house on plot (2, 2) is written in Mason
(`tall-tower-house/tall_tower_house.mason.yaml`, the ward's key `mason`): the
crow-stepped shell with its corner turrets, a switchback stair along the back that turns
only on flat landings, its own ground floor and the furnished rooms (store, hall, the main
bedroom, personal storage, garret bunks). Its README (`tall-tower-house/README.md`) has the
stair, the room plan and the floor 2 workshop.

The views draw the ward the right way round: looking south from outside the gate, east is
on the left, as in game and in the 3D viewer (the library draws every frame world-true; a
frame placed mirrored is drawn with `castlekit/handed.py`).


## Standalone buildings and structures

Greymantle builds that are not placed in ward 1, each with its renders and 3D
files (where it has them) in its own frame:

- **Logging hut**: a plot module with a storage cellar under the whole plot,
  written in Mason; ward 2 stamps it on its centre plot (`logging-hut/`).
- **Ward keep**: a 100-block keep tower on a 2 x 2 plot, written in Mason,
  with a 75-block variant (two 24-tall tiers under a 16-wide spire, renders
  only) (`ward-keep/`).
- **Watch tower**: a frontier sentry outpost on one plot: a 31-tall stone
  watch tower in a walled yard (`watch-tower/`).
- **Cliff dock**: a dock, cliff stairway and boathouse on a small cliff in
  front of the castle (`cliff-dock/`, written in Mason, `cliff_dock.mason.yaml`,
  and its JÄRNGÅRD lettering variant), with its ship (in Mason too), a dark oak caravel
  with a pirate-flag sail, moored at the crane berth (`cliff-dock/ship-options.md`).
- **Lighthouse**: a tall round stone lighthouse, true circles with a 3-block
  flat on every face, 9 wide stepping in to 7, walls 2 thick, with a newel
  (spiral) stair all the way up into a 7-wide bare glass lantern (no gallery,
  no railing), and a keeper's cottage, on a sea-cliff headland (`lighthouse/`;
  every size an estimate).
- **Nether portal hall**: a cross-gabled stone hall on one plot (everything
  above ground on the usable 12 x 12 inside the gravel lane) whose taller
  portal bay houses a working Nether portal (3 x 4 inside a 5 x 6 obsidian
  frame) on a one-step blackstone dais under a pointed blackstone arch, with
  a storage vault for Nether materials under the whole plot below it,
  reached by a 6-tread stair (`nether-portal/`; every size but
  the vault's extent an estimate).
- **Tavern**: a drinking and lodging house on **one 16 x 16 plot** (everything
  above grade on the usable 12 x 12, a small front lawn and grass strips left
  round it): a stone ground storey with the taproom, hearth and bar over a
  barrel cellar, and a timber-and-plaster upper storey jettied over the front
  with three guest rooms, under a steep gable roof with a stone chimney
  (`tavern/`, written in Mason; sizes estimates except the plot rules).
- **Apothecary**: an oast house for brewing on **one 16 x 16 plot**
  (everything above grade on the usable 12 x 12, grass left round it): a
  round stone drying kiln 7 wide under a steep conical roof and a calcite cowl
  (stillroom with cauldrons round a fire pit and a copper still, a drying
  floor of hanging herbs up a curved stair) joined to a low hipped
  rubble-stone shop range (7 x 5) with the cleric's bed beside the brewing
  stand, and a walled herb bed (`apothecary/`, the dark
  colourway; sizes estimates except the plot rules).
- **Dyehouse**: the workshop of Färgargården, Järngård's dye ward,
  on **one plot** kept 2 blocks clear of the curtain (10 x 11): a dye room and
  a textile room over two standard chunk vaults, one under the building and one
  under the free yard behind, joined by their hall (8 copper chests fed by hidden
  hopper lines from deposit barrels in the building, one column per colour of dye,
  wool and concrete, plus the 10 dye inputs), a loft of single chests for
  carpets, beds and banners, and the 16 banners on the west wall and the gable, written in Mason (`dyehouse/dyehouse.mason.yaml`; sizes estimates except the plot rules).
- **Kiln house**: Färgargården's kiln on the ward's back-east corner plot,
  10 x 8 so it keeps 2 blocks to both curtains and the corner tower: 2
  furnaces with a hopper above and beside each, a chimney, and the standard chunk vault below (16
  stained glass and 14 terracotta; the last 2 terracotta, the glazed
  terracotta and the raw stock in barrels in the kiln room), written in Mason (`kiln_house/kiln_house.mason.yaml`; sizes estimates except the plot rules).
- **Butcher**: the butcher villager's job site on **one 16 x 16 plot**
  (usable 12 x 12): a front-gabled stone shop with an open window over a
  stall board, meat on chains and a hoist beam, the butcher's bed in the loft
  and a cold store of packed and blue ice in the cellar; beside it a hipped
  rubble smokehouse with the smoker (the only job block) on a working hopper
  feed, a hearth under a hood with a tall stack, and curing racks; a walled
  back yard with a gate (`butcher/`, the light colourway; not
  placed in the ward, plot (2, 1) the candidate; sizes estimates except the
  plot rules).
- **Bank**, in two sizes (`bank/`, the light colourway; sizes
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
  (`apiary/`; no site chosen yet).
- **Barracks**: the garrison's quarters on **two 16 x 16 plots side by side**
  (usable 28 x 12): a stepped-terrace massing
  made military, with crenellated parapets, arrow slits and red garrison
  banners. A mess hall with an entry guard post, two long tables with
  benches, a hearth and a cook's corner; a bunk tier with the sergeant's room
  and ten beds, each with a footlocker chest; on top, the garrison's own kit
  room (armour stands, a weapon rack, grindstone and anvil) behind a
  lever-locked iron door, its lid a crenellated watch platform; terraces with
  external stairs as the drill ground (`barracks/`; sizes
  estimates except the plot rules).
- **Windmill**: a slender tower mill on **one 16 x 16 plot**, to stand
  beside the food farm, centred with open grass all round: a low
  one-storey octagonal cobblestone base 9 across under a deepslate-tile
  roof ring holds the store and the bake oven corner (smoker and furnace
  under a stone hood, its stack through the roof ring, the composter), the
  front door and the farm door, over a cool cellar down a railed stone
  flight (barrels on packed ice, grain, chests); out of it rises an octagonal stone-brick tower 7
  across stepping in to 5 (milling and bin storeys, dark-oak curb), 25
  tall to the ridge, a dark-oak cap under a deepslate-tile roof, and four
  lattice-and-wool sails on a windshaft out toward the lane, clearing the
  ground by 15. One pair of millstones under a hopper chute, the grain bin
  above, brake wheel and sack-hoist head in the cap, ladders between
  floors (`windmill/`; sizes estimates except the plot rules).
- **Bakery**: a baker's shop on **one 16 x 16 plot**, written, like the
  wayside chapel, in Mason's YAML form first, with no Python form: a 7 x 6
  stone shop with polished diorite quoins, a loft under a steep slate gable
  lit by a dormer, a door hood on posts and a shop window, and against its
  east wall a lower brick bakehouse under a hipped roof, its chimney stack
  at the back over a domed brick oven; inside, written in the YAML too, a
  counter, a window of cakes and the baker's loft, a hanging sign and a
  banner outside; barrels and hay before it (`bakery/bakery.mason.yaml` and its `.mason` twin; sizes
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
- **Bridges** (`bridges/`): the stone arch bridge (`stone-arch/`, written in
  Mason, `stone_arch_bridge.mason.yaml`: one design, the castle wall's body on
  20-block bays with the drawn arch, 5 wide throughout, over its river) and the
  timber covered bridge (`timber/`, spruce and dark oak from the farmhouse
  cottage and logging hut, on stone abutments, a short and a long span).
- **Path** (`path/`): a 5-wide path in the stone of the
  stone arch bridge (20-block bays, the drawn arch, 5 wide throughout):
  a 3-wide walk between two flush stone-brick edge rows (the deck's face
  rows), no curb, no railing. The walk is a randomised chevron: a per-block random mix of the bridge's
  stones with a faint chevron and no straight lines of one block. Chiseled
  inlays mark the edge rows on the 5s, and the bridge's lantern posts stand
  in pairs on the edge rows where the path crosses an in-game x or z ending
  in 0. Laid from centreline waypoints, the same cells in three stages
  (dirt path + torches, cobblestone +
  torches, the full build with the lantern posts); with curves, a crossing, a T junction,
  slopes, a landing at the foot of the castle's 4-wide gate stairs, and a
  bridge head where the path meets the bridge's 5-wide deck row for row.
  Written in Mason (`path/path.mason.yaml`, a path network; its rough
  stages are variants).
- **Standard chunk vault** (`vault/`, the standard since Dec 2026): the vault
  a city digs under every chunk before its building goes up. Each chunk's
  outer row is hall, so neighbours join into 2-wide halls on every chunk
  line; a 1-thick ring seals a 12 x 12 golem vault on the Model one room
  rules, under a stair core that can sit in any corner, slide along a wall
  or go deep. One copper chest a vault, inside the iron door at the foot of
  one chest column the building picks from its main level, its hoppers
  coming down the wall behind it; its golem sorts the building's main
  goods into its 10 nearest chests in the lower two rows (each seeded
  with one item) first, and further chests more slowly. A vault starts with
  its chests 2 high; the third row is a later expansion.
  A deposit barrel can stand anywhere on the building floor. Levels are relative to g (Järngård:
  g = Y 93, see `../jarngard/README.md`); the farmhouse cottage is the
  worked example. Written in Mason (`vault/standard_vault.mason.yaml`, a
  vault plot; core options, slots, feed, section, network and the farmhouse
  are its variants and sibling files).

Each of these folders keeps its own builder ("kit") code and README, which is
the module page's notes. The farmhouse cottage's own renders and 3D files use
its ward plot (3, 2).

## How it is built

- Styles, building specs and ward files drive the layered tooling in
  `castlekit/` (see `styles/README.md`); a few modules have their own builder
  scripts.
- Mason, the plain-text build language (`docs/tools/mason.md`), is growing
  into the style's design language: `greymantle.theme` gives a Mason house
  the style's blocks, weathered walls and steep roofs. Modules switched to
  Mason (the farmhouse cottage, the kitchen house, the stable, the food
  farm, the watch tower, the apiary, the timber bridge) are each one
  `.mason.yaml` file and its `<stem>.mason.toml` sidecar, rendered and
  exported by `python -m blockrender.mason build`, and ward 1 stamps them
  on their plots (the `"mason"` placement key). Which
  modules Mason can write next is in `docs/tools/mason-greymantle-inventory.md`.
- `ward_scene.py` renders the ward 1 modules on their plots (the whole-ward
  views are Järngård's, `scenes/jarngard/ward1_scene.py`); each module page
  lists the scene that renders it and offers its Litematica, structure-block
  and viewer files.
- Background and history: `catalog.md` (grid, storey standard, materials and
  earlier layouts), `GOLEM_VARIANTS.md` (the storage vaults; the standard chunk vault,
  `vault/README.md`, builds on its Model one room).
