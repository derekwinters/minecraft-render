# Mason: the greymantle inventory

Which greymantle modules Mason can write today, and what each still
needs. One row per module in `scenes/greymantle/style.toml`, each linked
to its module page (a module written in Mason shows its file there). "Can
Mason say it?" is about the basic form only (the shell, roof, doors,
windows, chimney), not decor or rooms:

- **yes**: every part of the form has a Mason word; what differs is decor.
- **nearly**: one or two missing words away.
- **no**: needs a kind of build Mason doesn't have yet.

The words Mason has are in the [reference](mason.md#words). Issue
numbers are the open GitHub issues for a gap.

## Modules

| Module | Its form | Mason? | Missing |
|---|---|---|---|
| [Farmhouse cottage](../styles/greymantle/cottage/index.md) | 8 x 6, a half storey with dormers, porch on posts, inside chimney | yes (the module itself: `farmhouse_ranch/cottage.mason.yaml`, its spruce finish, and `cottage_white_pale_oak.variant.toml`; its rooms, stairs and storage vault in words: `vault:`, `chest walls:`, `vault stair:`) | none |
| [Tavern](../styles/greymantle/tavern/index.md) | 10 x 8 stone storey, plaster storey jettied over the front, gable, chimney with hearth, cellar | yes (the module itself: `tavern/tavern.mason.yaml`; its cellar, scissor stair, guest-room partitions, bar, hearth and sign in words) | none |
| [Armory](../styles/greymantle/armory/index.md) | one-storey stone hall, gable along x, double door, forge chimney | yes (the module itself: `armory/armory.mason.yaml`, and `armory_textured.variant.toml` with its corbelled eaves, plinth and buttresses; its forge hood, lava pots, forge stack and threshold in words; its labelled storage, chests and barrels under item frames and spruce wall signs, in `furniture:` lines) | none |
| [Lava house](../styles/greymantle/lava-house/index.md) | two-storey hall, hipped roof, heat-vent stack | yes (the module itself: `lava_house/lava_house.mason.yaml`, the `lava house:` kind, which ward 1 stamps on its plot; its lava strips, curb, viewing holes, gallery rails, stair, dripstone, smelting hall and heat vent in words) | none |
| [Kitchen house](../styles/greymantle/kitchen/index.md) | one storey and loft, steep gable, front and back doors, chimney breast in the gable | yes (the module itself: `kitchen_house/kitchen_house.mason.yaml`, `gable walls up`; its counters, fed smoker, loft room, campfire chimney and `garden:` in words) | none |
| [Stonemason](../styles/greymantle/stonemason/index.md) | 12 x 12 workshop, steep gable, 2-wide door, over a vault under the whole plot | yes (the module itself: `stonemason/stonemason.mason.yaml`, the `vault workshop:` kind with its `furnace bank:`, `golem vault:` and `copper chest:` lines; the door surround, lintels, tie beams, the golem storage and the stair in words, the fit-out `furniture:`) | none |
| [Logging hut](../styles/greymantle/logging-hut/index.md) | 9 x 9 timber-framed hut, gable, storage cellar under the whole plot, covered log yard at the side | yes (the module itself: `logging-hut/logging_hut.mason.yaml`, the `hut:` kind with its `log yard:`, `log stacks:`, `hand cart:` and `sawbuck:` lines over a `storage cellar:` with its `chest run:` and `copper chest:` lines; the fit-out `furniture:`; Järngård's logging ward proposal stamps it) | none |
| [Butcher](../styles/greymantle/butcher/index.md) | 7 x 7 front-gabled shop with loft and cellar, taller hipped smokehouse beside | yes (the module itself: `butcher/butcher.mason.yaml`, the smokehouse a second building; its open slits, lintel and pentice, cold store, rubble mix, deep chimney and walled back yard in words) | the hoist beam (one `blocks:` line) |
| [Nether portal hall](../styles/greymantle/nether-portal/index.md) | 9 x 6 hall crossed by a taller 7 x 5 bay | yes (the module itself: `nether-portal/nether_portal.mason.yaml`, the `portal hall:` kind; the bay, both roofs, the buttresses, the portal on its dais under its arch, the storage vault and its stair, the apron and the display island in words, the travel kit and the vault's fit-out `furniture:`) | none |
| [Watch tower](../styles/greymantle/watch-tower/index.md) | 7 x 7 stone tower 31 tall, corbelled lookout, roof on posts, walled yard | yes (the module itself: `watch-tower/watch_tower.mason.yaml`) | the shed's front eave slab |
| [Stable](../styles/greymantle/stable/index.md) | 12 x 5 range, open timber front, low gable, loft; paddock | yes (the module itself: `stable/stable.mason.yaml`; its `stalls:`, tack corner, loft, hay rack and worn paddock in words) | none |
| [Tall tower house](../styles/greymantle/tall-tower-house/index.md) | four storeys, crow-stepped gables, corner turrets | yes (the module itself: `tall-tower-house/tall_tower_house.mason.yaml`; its shell, turrets, chimney fire, switchback stair and rooms in words) | none |
| [Bank (small)](../styles/greymantle/bank-small/index.md) | tall square block, four 3 x 3 corner towers, two-column portico | yes (the module itself: `bank/bank_small.mason.yaml`; its tellers, vault door, stair and frames in words) | none |
| [Bank (large)](../styles/greymantle/bank-large/index.md) | long block, four 5 x 5 corner towers, colonnade, attic | yes (the module itself: `bank/bank_large.mason.yaml`; its buttresses, stair tower, 2-thick vault wall, strongroom stair, tellers and frames in words) | none |
| [Ward keep](../styles/greymantle/ward-keep/index.md) | 24 x 24 base in three set-back tiers, Gothic windows, spire | yes (the module itself: `ward-keep/keep.mason.yaml`, the `keep:` kind with its `keep gate:` and `beacon spire:` lines; the pilasters' quoins, the Gothic windows' points and keystones, the gatehouse, the belfry drum and the beacons in words; its newel stairs (landings, stair towers, lanterns), their railing and the glazed openings on the `keep:` line; the 75-block keep its variant) | none |
| [Barracks](../styles/greymantle/barracks/index.md) | stepped crenellated block on a battered base, outside stairs | yes (the module itself: `barracks/barracks.mason.yaml`; its iron-banded kit tier, slits at two rows, portal, hearth, turning flights, outside ladder, terraces and rooms in words) | none |
| [Apothecary](../styles/greymantle/apothecary/index.md) | round stone kiln under a cone, joined to a hipped shop range | yes (the module itself: `apothecary/apothecary.mason.yaml`, the kiln a round second building; its low hip, cone stages and cowl, slatted floor, window surrounds, door hood and herb garden in words) | the potion shelves, the still's pipe, the oculus and the slab where the roofs meet (`blocks:` lines) |
| [Enchanting tower](../styles/greymantle/enchanting-tower/index.md) | 11 x 11 octagon, bell spire | yes (the module itself: `enchanting-tower/enchant_tower.mason.yaml`, the `enchanting tower:` kind with its `bell spire:`, `enchanting room:` and `winding stair:` lines; the quoins, corbel ring, purple glass, bell chamber, lucarnes and finial in words, the rooms `furniture:`; ward 1 stamps it on its plot) | none |
| Open plot | a free plot staked out for later | yes (`open-plot/open_plot.mason.yaml`, the `stakes:` word, which ward 1 stamps on its free plot (2, 1)) | none |
| [Windmill](../styles/greymantle/windmill/index.md) | octagon base and tower, cap, sails | yes (the module itself: `windmill/windmill.mason.yaml`, the `windmill:` kind; its skirt, course, band and curb, the cap over the curb, the sails, the shafts, wheels, stones, chute, hoist and ladders in words, the oven's chimney on the `windmill:` line, the cellar under the base a `cellar:` line, its rooms' things `furniture:`) | none |
| [Bakery](../styles/greymantle/bakery/index.md) | 7 x 6 stone shop with loft and dormer, brick bakehouse beside with its oven chimney | yes (done: `bakery/bakery.mason.yaml`, a new building written in YAML first, its `.mason` written from it by `to-mason`, Greymantle 89; furnished from the YAML, Greymantle 91: oven, counter, loft room, sign and banner; no Python form) | the flour hoist |
| [Lighthouse](../styles/greymantle/lighthouse/index.md) | round tower 38 tall, spiral stair, lantern, keeper's cottage | yes (the module itself: `lighthouse/lighthouse_round.mason.yaml`, the `lighthouse:` and `keeper's cottage:` kinds on a `headland:`; the skirt, ledge, bands, slits, slab landings, lamp, finial, path, the cliff, sea, boulders and trees in words, the rooms `furniture:`) | none |
| [Apiary](../styles/greymantle/apiary/index.md) | open timber shed over hives, lean-to shed, fenced yard | yes (the module itself: `apiary/apiary.mason.yaml`, the lean-to a second building, the hives, flowers and fittings `things:` and `flowers:`) | none |
| [Animal pens](../styles/greymantle/animal-pens/index.md) | fenced pens with airlock gates, raised coop | yes (the module itself: `animal-pens/animal_pens.mason.yaml`, the `animal pens:` kind with its `animal pen:` and `service spot:` lines; the airlocks, coop, pergolas, troughs, lanterns and piers in words) | none |
| [Gatehouse](../styles/greymantle/gatehouse/index.md) | twin towers flanking a gate passage in the curtain | yes (the module itself: `gatehouse.mason.yaml`, the `gatehouse:` kind, which ward 1 builds on its gate plot; its railed top, tower slits, walk doors, windows, banners and the passage's diorite arch, teeth, portcullis and torches in words; the plain-arch form `gatehouse_plain_arch.mason.yaml`; the roofed gatehouse laid out for the dye ward `gatehouse_roofed.mason.yaml` (the ward now has a wall gate), `machicolated` with its `hip` roof, switch-over batch 20; the view-only curtain stubs beside it `gatehouse_curtain_stub.mason.yaml` and its variant) | none |
| [Curtain wall](../styles/greymantle/curtain/index.md) | 4-thick wall round the ward, corner and seam towers | yes (the module itself: `curtain.mason.yaml`, the ring ward 1 builds; its field face (foundation, base course, buttresses under the lantern posts, quoins, slits), the railed walk on two tiers of corbels, the gap for the gatehouse and the railed corner and seam towers in words; the rings built against ward 1, Järngård's logging ward proposal `ward2_curtain.mason.yaml` and the mini gate's staked ward `mini_gate_ward2_curtain.mason.yaml`; the dye ward's ring, `jarngard/ward_dye/ward_dye_curtain.mason.yaml`, railed as ward 1's with its wall gate (a `passage:` in the right side); first written in switch-over batch 20 as the earlier stone-rail ring, which brought in a `stair on the plinth` and the towers' battered feet) | none |
| [Mini gate](../styles/greymantle/mini-gate/index.md) | passage through the curtain | yes (the module itself: `mini-gate/mini_gate.mason.yaml` form A, the east seam tower opened, and its shape variants `mini_gate_b.mason.yaml` (a gate tower) and `mini_gate_b2.mason.yaml` (a passage through the curtain), each on a stretch of the curtain with the wards' ground; the arch, fence gates, torches, the storeyed gate tower, machicolations and banners in words; `mini_gate_as_built` and `mini_gate_b_as_built.mason.yaml` the wall as built, for the change lists; the logging ward proposal stamps gate B with ward 1's ring) | none |
| [Gate court](../styles/greymantle/gate-court/index.md) | paved court with a fountain and stores | yes (the module itself: `gate_court.mason.yaml`, a yard on its own: its route, lantern posts, basin on its stone floor, stores laid cell by cell (`rows`) and the hitching rail, every block; ward 1 stamps it, switch-over batch 16) | none |
| [Food farm](../styles/greymantle/food-farm/index.md) | sixteen crop plots in a strip | yes (the module itself: `food_farm.mason.yaml`, a yard on its own; its plots (mixes, walks, cocoa), berry rows, service bay and lantern posts in words) | none |
| [Cliff dock](../styles/greymantle/cliff-dock/index.md) | four slips at a cliff's foot, a stair cut in the face, a boathouse with a hoist on top | yes (the module itself: `cliff-dock/cliff_dock.mason.yaml`, the `cliff dock:` kind with its `cliff stair:`, `dock walk:`, `dock slips:`, `boathouse:`, `hoist:` and `trees:`, every block; the lettering variant `cliff_dock_lettering.mason.yaml` with `lettering:`, switch-over batch 15) | none |
| [Ship at the crane berth](../styles/greymantle/ship-options/index.md) | a caravel 26 x 7 afloat at the cliff dock, one mast with a pattern sail, decorated | yes (the module itself: `cliff-dock/ship_g1.mason.yaml`, the `ship:` kind with its castles, doors, ports, bowsprit, lanterns, rudder, gangway, mast, `pattern sail:`, pennant and `ship things:`, every block; the berth view `ship_g1_berth.variant.toml` with `berth:`, switch-over batch 16) | none |
| [Dyehouse (Färgargården)](../styles/greymantle/dyehouse/index.md) | 10 x 11 two-storey stone workshop, flush gable along z, loft, over two standard chunk vaults side by side, joined by their hall | yes (the module itself: `dyehouse/dyehouse.mason.yaml`, the `vault house:` kind with two `chunk vault:` lines (the second under the yard, its hatch), `vault ground:`, doors, windows, `storage stacks:` (the loft's chests), `house things:` (the rooms, the banners) and 8 `deposit feed:` lines, every block, switch-over batch 17) | none |
| [Kiln house (Färgargården)](../styles/greymantle/kiln-house/index.md) | 10 x 8 stone kiln room, flush gable along x, brick chimney, over a standard chunk vault | yes (the module itself: `kiln_house/kiln_house.mason.yaml`, the `vault house:` kind with its `chunk vault:` (turned), `vault ground:`, doors, windows, gable vents, `storage stacks:`, `house things:` and `deposit feed:` lines, every block, switch-over batch 17) | none |
| [Standard chunk vault](../styles/greymantle/standard-vault/index.md) | the vault under every chunk: halls on its outer rows, a ring, a 12 x 12 golem vault round a stair core | yes (the module itself: `vault/standard_vault.mason.yaml`, the `vault plot:` kind with its `chunk vault:` lines (the 7 cores, the copper slots, golems, an own core and copper chests with their feed lines), a variant for each core, the slot menu and the feeds, the section, the network and the farmhouse example with the cottage `stamp`ed over its vault; its sheets from the sidecar's grid `sheets`, `guides`, `marks` and `tint`, every block, switch-over batch 20) | none |
| [Stone arch bridge](../styles/greymantle/stone-arch-bridge/index.md) | 5-wide deck on 20-block arched bays | yes (the module itself: `bridges/stone-arch/stone_arch_bridge.mason.yaml`, the `arch bridge:` kind with its `drawn arches:`, `cutwaters:`, `wall buttresses:`, `bridge posts:` and `river banks:`, every block, switch-over batch 15) | none |
| [Timber bridge](../styles/greymantle/timber-bridge/index.md) | covered bridge on stone piers | yes (the module itself: `bridges/timber/timber_bridge.mason.yaml` and its short spans, on two piers or none, sills, stringer, braces, ties, lantern posts) | the posts dropped to the sills, the portal gable infill |
| [Path](../styles/greymantle/path/index.md) | 5-wide path network with posts | yes (the module itself: `path/path.mason.yaml`, the `path network:` kind with its routes, junctions, landing, walk mix, posts, mound, river, gate stub and stamped bridge, every block; its rough stages as variants, switch-over batch 16) | none |

**37 yes, 0 nearly, 0 no** (37 modules). Written in Mason so far: every module.

## Missing words, most needed first

| Missing | Modules | Issue |
|---|---|---|
| Ground that isn't flat, a path cut into it, a dock | done (`ground: cliff 7 high, 16 back from the front, water 3 deep in front`, a path below the ground cut into it with `in a tunnel`, `dock: ..., 4 slips 3 wide, 9 long`, steps 102 to 104): the cliff dock written | #243, #244, #245 |
| Crops, pens and paths on their own in a yard | done (`plots:`, `pens:`, `paths:`, a yard with no building, steps 96 to 97; paths leg by leg, bending, climbing, stairs and junctions, steps 100 to 100b): the food farm, the animal pens and the path written | #234, #239, #240 |
| Two buildings on one site | done (`shed box:` lines, step 62): the watch tower's shed, the butcher's smokehouse and the apiary's lean-to written | #195 |
| Round or octagonal plan | done (`plan: round`, `plan: octagon`, step 88; a top storey of its own height, step 90): the apothecary, the enchanting tower, the lighthouse and the windmill's body written | #194 |
| Towers standing out by side, a colonnade, an attic | done (`tower: ..., standing 1 out, 2 out at the front`, `patio: ..., 6 polished diorite columns`, the attic a storey set back, steps 99 to 99b): the large bank written | #237, #238 |
| Set-backs that differ side by side, outside stairs | done (`storeys: 3, set back 4 then 3 at the sides, 1 at the front`, `box: ..., 6, 4 and 5 tall`, `stairs: ..., outside at the sides`, steps 98 to 98b): the barracks written | #235, #236 |
| Buttresses | done (`walls: buttresses every 8`, step 93, on a wall run's field face or a box's walls): the curtain and the mini gate written with them | #197 |
| Crow-stepped gables, corbelled turrets | done (`roof: gable, crow-stepped`, step 77; `tower: ..., 6 tall, corbelled`, step 78): the tall tower house written | #185 |
| Floors 2 thick, a floor under the roof | done (`floor: ..., 2 thick, under the roof`, step 79): the tall tower house, the lava house, the kitchen house, the small bank and the ward keep on them, a flat roof's deck on the floor under the roof (step 84, #222) | #220, #222 |
| A band at the top of the walls, on corbels | done (`walls: ..., polished diorite band 2 high at the top, on deepslate brick corbels`, `stripped spruce log plate`, step 80): the tall tower house's crown, the lava house's eaves course, the logging hut's and the tavern's plates | #221, #214 |
| A cross wing | done (`wing: back, 7 wide, 4 deep, 11 tall`, step 76): the Nether portal hall written | none |
| Open building or wall on posts | done (`walls: open`, step 63): the watch tower's shed, the stable and the apiary written | #199 |
| Towers at several corners | done (`tower: every corner, 3 wide, 3 storeys`, step 75; `the front corners`, 75b; `standing out, crenellated`, step 81): the small bank written; the tall tower house has its turrets corbelled (#185) | #200, #218 |
| Whole-plot cellar | done (`cellar: 4 tall, under the whole site, deepslate bricks`, step 73): the stonemason written | #170 |
| A wall run and a gate passage | done (`wall run: 68 wide, 68 deep, 4 thick, 6 tall`, `walk: crenellated, corbelled 1 out, railed`, step 91; `passage: 4 wide, 4 tall, arched, portcullis`, step 92): the gatehouse, the curtain wall and the mini gate written | #201 |
| Winding stairs | done (`stairs: winding`, `winding round a newel`, step 89; `to the roof`, step 90b): the lighthouse's stair up to its lantern | #202 |
| A bridge | done (`bridge: 81 long, 5 wide, 8 high`, `arches: 3, 17 wide`, `piers: 2, 3 thick`, a building `on the bridge`, step 95): the stone arch and the timber bridge written | #203 |
| Quoins | done (`corners: polished diorite, quoins 3 high`, `every other row`, steps 107 to 107b): the tall tower house and both banks | #248 |
| Column bases and capitals, a cornice | done (`patio: ..., chiseled stone brick bases and capitals, cornice`, steps 108 to 108b, the walls' band along the entablature): both banks | #249 |
| Walls more than 1 thick | done (`walls: stone bricks, 3 thick`, step 109): the ward keep | #250 |
| A wall rail with lantern posts on a walk | done (`walk: ..., rail on the parapet, posts every 5, lantern posts every 10`, step 110): the mini gate | #251 |
| Copings, a parapet more than a row tall | done (`roof: flat, ..., parapet, crenellated, polished diorite coping`, `tower: ..., crenellated, stone brick coping`, `walk: ..., polished diorite coping`, `parapet 2 tall`, steps 111 to 111b): the banks, the keep, the watch tower, the curtain, the gatehouse's stubs, the mini gate | #210 |
| A parapet and tower tops on corbels | done (`roof: flat, ..., parapet on polished diorite corbels, crenellated`, `tower: ..., crenellated on polished diorite corbels`, `walk: parapet on deepslate brick corbels`, steps 112 to 112b) | #252 |
| Solid towers and roofs | done (`tower: ..., solid`, `roof: ..., spire, drum 14 tall, solid`, steps 115 to 115b): both banks' towers, the keep's spire, the watch tower's pyramid, the apothecary's roof | #253 |
| Merlons on the world's even columns | done (`walk: crenellated, merlons on even blocks`, step 116): the curtain, the gatehouse's stubs | #254 |
| A roof's eaves above the walls | done (`roof: gable, ..., eaves above the walls`, step 117): the lighthouse's cottage, the cliff dock's boathouse | #255 |
| A crenellated yard wall under a coping | done (`yard: ..., walled, 3 tall, crenellated, polished diorite coping`, step 118): the watch tower | #256 |
| A spire's rows a ring | done (`roof: spire, ..., 1 row a ring`, steps 119 to 119b): the lighthouse's lantern cap | #257 |
| Bands at every set-back, with a plinth | done (`walls: ..., polished diorite then deepslate brick band at every set-back, with a plinth`, YAML `set-back bands: [...]`, step 132): the ward keep | #271 |
| A frontispiece with towers and a gate passage | done (`frontispiece: 12 wide, 14 tall, flush, deepslate brick band, parapet, crenellated, polished diorite coping, towers 3 wide by 20 tall, ..., passage 4 wide by 5 tall, polished diorite arch ring, ..., portcullis lowered, doors 3 in`, YAML a `frontispiece:` mapping, steps 133 to 133b): sayable for the ward keep's gatehouse, not yet in `keep.mason.yaml` | #274 |
| Belfry openings in a spire's drum, its rings and corners | done (`roof: flat, ..., spire, drum 14 tall, 2 thick, belfry openings 2 wide by 8 tall, polished diorite belfry sills, deepslate brick drum corners, ...`, steps 131 to 131b): the ward keep | #270 |
| Trees | done (`trees: oak, 6 from left, 17 from front, seed 3`, YAML a list of `{kind, left, front, seed}`, step 130, the castle kit's trees cell for cell): the stable, the cliff dock | #269 |
| Recessed panels between corner pilasters, a foot 2 high | done (`walls: ..., cobblestone 2 high at the foot, 3 thick, panels recessed 1 between pilasters 3 wide`, YAML `pilasters: 3, recessed: 1, foot rows: 2`, steps 129 to 129b): the ward keep | #266 |
| Corner pinnacles on a parapet | done (`roof: flat, ..., parapet, crenellated, corner pinnacles of polished diorite with lanterns`, step 128): the ward keep | #263 |
| A finial on a spire | done (`roof: spire, ..., topped with polished diorite then amethyst block`, step 127): the ward keep's iron and beacons, the enchanting tower's finial | #262 |
| A roof on a flat roof's deck | done (`roof: flat, ..., parapet, crenellated, hip of deepslate tiles`, step 126): the gatehouse | #261 |
| A spire's drum 2 thick | done (`roof: flat, ..., spire, drum 14 tall, 2 thick`, step 125): the ward keep | #260 |
| A spire in stages | done (`roof: spire, ..., in stages of 1, 2 and 3 rows, the first 1 out, chamfers 4, 3 and 3`, YAML `stages:`, steps 124 to 124b): the ward keep's pyramid, the enchanting tower's spire | #259 |
| Windows at chosen blocks and rows, between the columns, a row higher, slits in the towers | done (`windows: front at 3 and 8, back at 5`, `2 up`, `between the columns`, `left at rows 2 and 7`, `slits in the towers at rows 15, 21 and 26`, steps 120 to 123b; in YAML `windows: {front: [3, 8], back: [5]}`): both banks, the keep, the tall tower house, the stonemason, the Nether portal hall, the logging hut, the lighthouse, the armory, the apothecary, the kitchen house, the butcher, the stable, the lava house and the cottage | #258, #215 |
| A battered foot | done (`walls: battered`, `battered 3 high`, `tower: ..., battered 1 high`, step 94): the watch tower, the curtain wall and the mini gate written with it; the barracks' base | #233 |

The rest are one module each: a pentice (butcher), sails (windmill), a hoist (cliff dock, now its own kind's word);
the river and banks under the bridges are written (`ground: river 57 wide, 3 deep, banks 8 high, sloping`, step 105); the path's river can now be said as ground (not yet written).

## Next to move

Done: the cottage, the **tavern**, the **armory**, the **kitchen
house** and the **lava house**; what each still lacks is in its
"Toward greymantle" section of the [reference](mason.md).

Crenellations (#193) are now a word (`roof: flat, parapet,
crenellated`), so the watch tower, barracks, gatehouse and curtain
lack one thing fewer.

Set-back tiers (#196) are a word too (`storeys: 6, set back 2 every 2
storeys`): the **ward keep** is written in its basic form
(`scenes/greymantle/ward-keep/keep.mason.yaml`), all but its spire and
gatehouse.

The **stonemason** is written: step 73 dug its vault under the whole
plot (`cellar: 4 tall, under the whole site`), and its refinement gave
the vault deepslate bricks of its own. The **logging hut** is written
too, with words of its own: the `hut:` kind, its `log yard:` (a lean-to over a log yard) and
the `storage cellar:` under the whole plot (switch-over batch 12).

The yard (#171) is a word now (`yard: grass, dirt path to the door,
gravel lane 2 wide, spruce fence, gate`, or `walled, 3 tall`): the
tavern and the cottage have their lanes, paths and pickets, and the
**watch tower** is written in its basic form with its walled yard. The
ward keep has its spire on a drum (`roof: flat, ..., spire, drum 14
tall`).

Two buildings on one site (#195: lines named for the building, `shed
box: ...`, `smokehouse at: right of the house`) and open walls on posts
(#199: `walls: open`, `open at the front`) are words now: the watch
tower has its shed and the **butcher** is written, shop and smokehouse.
The **stable** is written: posts in its open front only, counted from
the right (step 64), and its paddock's fence on the front and left sides,
ending where it meets the range (step 65). The **apiary** is written
too: its fence runs to the lean-to (`fence to the lean-to`, step 66),
whose roof rises to its open front (`high at the front`, step 66b).

Steps 68 to 72 closed five gaps found in those modules: a yard set in
from the site's edge with no lane (the stable's paddock fence), a
gate at a place and width of its own (#207: the stable's pair, the
apiary's off the middle), a roof flush at some sides only (#208: the
stable, the butcher's shop, the watch tower's shed), posts on piers under
a beam of another wood (#206: the apiary) and a corbelled deck (#205: the
watch tower's platform). New gaps found on the way: lantern posts beside
a gate (#209), a taller parapet with a coping (#210), and worn ground
and paths beyond the front door (#211).

A building on the roof (`lookout at: on the roof`, step 67) with its roof
on its posts alone (`walls: open, no beam`, step 67b) gave the **watch
tower** its lookout roof; it lacks only the corbelling and its battered
foot.

Steps 73 to 75 closed three gaps: a cellar under the whole plot (#170,
`cellar: 4 tall, under the whole site, deepslate bricks`), a patio at a
side (`patio: left, 3 deep, roofed, steep`, since step 137 `pitch normal`) and towers at several
corners (#200, `tower: every corner`, `the front corners`). The
**stonemason** and the **logging hut** are written. New gaps found on
the way: a side patio's roof past the house's front (#212), a door of
its own width on a shared line (#213), a wall plate at the walls' top
(#214), windows a row higher over a base course (#215), a stair down
into the cellar (#216, the rest of #170), patio posts of another block
(#217) and corner towers standing out of the walls (#218, the banks).

Steps 76 to 78 closed three more: a cross wing joined to the middle of
the back wall, of a height of its own (`wing: back, 7 wide, 4 deep, 11
tall`), crow-stepped gables (`roof: gable, crow-stepped`) and turrets
corbelled out of the corners (#185, `tower: front left, front right and
back left, 3 wide, 6 tall, corbelled on deepslate bricks, spire`). The
**Nether portal hall** and the **tall tower house** are written. New
gaps found on the way: windows in a wing's own walls (#219), floors 2
thick (#220) and a crown and corbel course at the walls' head (#221).

Steps 79 to 81 closed four more: floors 2 thick and a floor under the
roof (#220, `floor: ..., 2 thick, under the roof`), a band at the top of
the walls on corbels (#221, #214, `polished diorite band 2 high at the
top, on deepslate brick corbels`, `stripped spruce log plate`) and
towers standing out of the walls (#218, `tower: every corner, 3 wide, 4
storeys, standing out, crenellated`). The tall tower house, the lava
house and the kitchen house now sit on their slabs; the tall tower house
has its crown, the lava house its eaves course, the logging hut and the
tavern their plates; the **small bank**'s massing is written. New gaps
found on the way: a flat roof's deck on the floor under the roof (#222,
the ward keep), a tower's height in rows (#223) and a band at every
floor (#224, the small bank).

Steps 84 to 87 closed those three and the porch: a flat roof's deck on
the floor under the roof (#222, step 84; the ward keep now on its
2-thick slabs), a tower's height in rows (#223, `tower: ..., 23 tall`),
a band at every floor (#224, `deepslate brick band 1 high at every
floor`, round towers standing out too) and a porch or portico in the
middle of the wall (#155, `patio: front, 1 deep, 4 wide, on the ground,
roofed flat with stone bricks, 2 storeys tall, polished diorite
columns`). The **small bank** has its towers' height, its bands and its
portico.

Steps 88 to 90b gave Mason round and octagonal plans (#194, `plan:
round`, `plan: octagon`: walls, floors, windows, doors, bands, set-back
tiers, flat roofs, parapets and crenellations follow the plan; a cone
for a spire), winding stairs (#202, `stairs: winding`, `winding round a
newel`, through tiers set back, `to the roof`) and a top storey of its
own height (`box: ..., 6 tall at the top`). The **enchanting tower**,
the **apothecary** with its kiln, the **lighthouse** with its lantern
and cottage, and the **windmill**'s body are written. Gaps found on the
way: windows in a plan's slants, a cone's own rows and a finial, a
sloped skirt round a set back, a band at a chosen floor, slab landings
and windows that follow the stair, and a building on the roof that may
overhang its deck.

Steps 91 to 93b gave Mason a wall run (#201, `wall run: 27 long, 4
thick, 6 tall`, or round a square, `68 wide, 68 deep`), its walk
(`walk: crenellated, corbelled 1 out, railed`), towers on it at its
corners, ends, sides or middle, standing out by a number of blocks
(`tower: every corner, 8 wide, 2 storeys, standing 2 out`), a gate
passage through a wall run or a box (`passage: 4 wide, 4 tall, arched,
portcullis`) and stepped buttresses on a wall run's field face or a
box's walls (#197, `walls: buttresses every 8`). The **curtain wall**,
the **gatehouse** and the **mini gate** are written in their basic form.
Gaps found on the way: a battered plinth at a wall's foot, towers
standing out at the front only, corbelled tower tops, a stone wall rail
with lantern posts, and buttresses spaced on the world's grid rather
than from the wall's end.

Step 94 gave Mason a battered foot (#233, `walls: stone bricks,
cobblestone at the foot, battered`, `battered 3 high`; along a wall
run's field face a block clear of each tower; `tower: ..., battered 1
high` for a ring of stairs round each tower). The **watch tower** is now
`yes`, its battered foot cell for cell; the **curtain wall** and the
**mini gate** have their plinth, the curtain's corner towers their stair
ring. The barracks' base is a word now; it still needs set-backs that
differ side by side and outside stairs.

Step 95 gave Mason a bridge (#203, `bridge: 45 long, 5 wide, 4 high`, on
`arches: 3, 17 wide` or `piers: 2, 3 thick`, `walk:` on its edges, a
covered bridge's sides and roof a building `on the bridge`). The **stone
arch bridge** and the **timber bridge** are written. Gaps found on the
way: a river and banks under a bridge (ground that isn't flat), buttresses
and posts on a grid of their own, and an open building's gables closed.
Both are on the docs site with `mason build` pictures: the iso, the
front elevation and a comparison with the Python bridge (in front, the
Mason one behind it), whose differences are the gaps above and the
stone arches' steps where the Python has the chosen smoothed profile.
Switch-over batch 15 made the stone arch bridge the module itself: the
`arch bridge:` kind, with its drawn arches, cutwaters, buttresses on the
20s, posts on the 10s and 5s and its river banks, builds every block, and
the Python bridge and its comparison are gone.

Steps 96 to 97 gave Mason what goes inside a yard (#234): crop plots in
pairs round water (`plots: 2 wide, 8 deep, 3 from left, 4 from front, a
path every 4 plots, wheat, carrots, ...`), fenced pens one behind the
other (`pens: 9 wide, 7, 11 and 19 deep, ..., gates on the left`) and
straight paths with edge rows and lantern posts (`paths: 5 wide, ...,
across 8 from front`), on a site with no building. The **food farm** is
written and the **animal pens** nearly (its coop is a building on posts
in a yard with no house). Gaps found on the way: paths that bend, curve
and climb; two gates in an airlock; a building in a yard with no house.
Both yards are on the docs site with their iso, front elevation and a
comparison with the Python build (no section: a yard has no storey).

Steps 98 to 98b gave Mason set-backs that differ side by side (#235,
`storeys: 3, set back 4 then 3 at the sides, 1 at the front`), a height
for each storey (`box: 26 wide, 10 deep, 6, 4 and 5 tall`) and outside
stairs up a set-back tier (#236, `stairs: stone bricks, outside at the
sides`). The **barracks**' tiers, battered base, outside stairs and
terrace doors land cell for cell; its kit tier of another block with walls
2 thick, its rooms and its fittings came with Greymantle 101, and the
module itself is now its Mason file.

Steps 99 to 99b gave Mason corner towers standing out of each wall by
its own amount (#237, `tower: every corner, 5 wide, 31 tall, standing 1
out, 2 out at the front`; `flush at the sides` too, the gatehouse's gap)
and a colonnade (#238, `patio: ..., 6 polished diorite columns`), the
attic a storey set back at the sides (step 98's word). The **large bank**
is written, `nearly`: its body, attic, towers and colonnade land cell for
cell. The gatehouse now says its towers 2 out at the front and flush at
the sides (Greymantle 64). The large bank is on the docs site with its
iso, front elevation, section and a comparison with the Python bank;
writing it moved the ladder out of the back-left tower's corner, where
it had been buried.

Steps 100 to 100b gave `paths:` paths laid leg by leg (#239: `starting
at 22 from left and 44 from front, then 20 to the front, then 6 to the
front right`, `rising 3`, `falling 3`) and stairs and junctions (#240: a
leg climbing a block a block is a flight; a path starting on another a
crossing or a tee, with its posts). The **path** is written, `nearly`.
Gaps found on the way: a landing pad at a path's end, a walk of mixed
blocks, and the mound round a climb (ground that isn't flat). The path
is on the docs site with its iso (a label for each path, at its middle),
front elevation and a comparison with the Python showcase.


Steps 101 to 101b gave the yard a fountain (#241, `fountain: 4 wide, 4
deep, 10 from left, 6 from front, stone bricks, polished diorite
coping`), stores (#242, `stores: 2 wide, 3 deep, 2 from left, 8 from
front, barrels and hay`, said more than once) and lantern posts at places
of their own (`lantern posts: at 3 and 12 from left, at 5 and 12 from
front`). The **gate court** is written, `yes`, and on the docs site with
its iso, front elevation and a comparison with the court on its ward
plot (the ward's pad, lane and route with it).

Steps 102 to 104 gave Mason ground that isn't flat (`ground: cliff 7
high, 16 back from the front, water 3 deep in front`), a path cut down
into it (`falling 2`, `in a tunnel`) and a dock (`dock: 3 wide, 46 long,
..., 4 slips 3 wide, 9 long`). The **cliff dock** is written, `nearly`,
and on the docs site with its iso, front elevation, the cut close up, a
section along the path, a cut along the walkway and a comparison with
`dock.py` moved onto its site, the cliff, water and seabed whole. Inside
the Python's cliff, 0.99 of Mason's blocks stand where the Python has
one; the dock, piles and stair notch match cell for cell, the boathouse
about two thirds (its roof a row lower, no loading bay or hoist). Its
pictures label the cliff and water (the ground line, at the end of the
cliff the iso sees), the stair, the parapet on the face and the tunnel,
the dock's walkway, fingers, slips, piles and rail, the lantern posts and
the paths line, which no longer repeats its width in brackets.
Switch-over batch 15 made the cliff dock the module itself: the `cliff
dock:` kind, with its stair, walkway, slips and boats, boathouse, hoist and
trees, builds every block (its lettering variant too, with `lettering:`),
and the Python scenes, the comparison and the general-word file (now a
test fixture) are gone.

Steps 105 to 105b gave `ground:` a river (#246, `ground: river 57 wide, 3
deep, banks 8 high, sloping`): a channel running front to back under a
bridge's middle, sheer or sloping banks either side, the bridge standing
on the riverbed with its ends in the banks. Both bridges are written over
their rivers: the stone bridge's river and banks share 0.91 of their
cells with the Python's.

Step 106 gave `arches:` smooth arches (#247, `arches: 3, 17 wide,
polished diorite, smooth`): each opening stepped in half blocks, runs of
slabs and blocks from the crown, then stairs to the springing line. The
stone bridge's openings are now the drawn arch, block for block but the
springers and keystones; 0.92 of its built cells are shared.

Steps 107 to 107b gave `corners:` quoins (#248, `corners: polished
diorite, quoins 3 high`: long and short, the corner stone and one beside
it along each wall in turn; `every other row`: the corner stone alone in
every other row), on each tier's and each tower's corners. The tall tower
house's quoins land cell for cell, and both banks' towers have theirs.

Steps 108 to 108b gave a patio's columns bases and capitals and its flat
roof a cornice (#249, `patio: ..., polished diorite columns, chiseled stone
brick bases and capitals, cornice`), the walls' band carried along the
beam where level with it. Both banks have them.

Step 109 gave the walls a thickness (#250, `walls: stone bricks, 3
thick`): inward from the face on every storey and tier, the openings
through, the floors inside, the ladder on the inside face. The ward
keep's shell is 3 thick: 0.66 of its cells shared with the Python's, from
0.39.

Step 110 gave a wall run's walk ward 1's stone wall rail (#251, `walk:
parapet, rail on the parapet, posts every 5, lantern posts every 10,
starting 1 from the left`). The mini gate has it, its tower crenellated on
a stone deck and its stretch the Python's length.

Steps 111 to 111b gave parapets and merlons their copings (#210, `roof:
flat, stone bricks, parapet, crenellated, polished diorite coping`; on a
tower, `crenellated, stone brick coping`; on a walk the same) and a
parapet a height in rows (`parapet 2 tall`). Both banks, the keep, the
watch tower's lookout, the curtain (its walk and its towers' merlon caps)
and the mini gate's tower have their copings.
