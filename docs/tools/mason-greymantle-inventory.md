# Mason: the greymantle inventory

Which greymantle modules Mason can write today, and what each still
needs. One row per module in `scenes/greymantle/style.toml`. "Can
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
| Farmhouse cottage | 8 x 6, a half storey with dormers, porch on posts, inside chimney | yes (done: `cottage.mason`, with its yard, its back windows at the Python's blocks, Greymantle 74) | decor: shutters #167, sills #168, a campfire cap, flowers; its cellar under the whole plot (a word now, #170, not yet used) |
| Tavern | 10 x 8 stone storey, plaster storey jettied over the front, gable, chimney with hearth, cellar | yes (done: `tavern.mason`, #136) | the gables' posts at z 9 (Mason's every 3), a log plate, corbels, the cap's campfire |
| Armory | one-storey stone hall, gable along x, double door, forge chimney | yes (done: `armory.mason`, its forge stack inside against the forge wall, Greymantle 73, its windows at the Python's blocks 2 up, Greymantle 74: 0.69 of its cells shared, 255 the same block, 248 before) | the forge stack in the wall's plane above the eaves (Mason's from the ground, a block in), forge hood, buttresses (textured variant) |
| Lava house | two-storey hall, hipped roof, heat-vent stack | yes (done: `lava_house.mason`, its slab and roof deck 2 thick, its eaves course, its upper windows at the Python's blocks, Greymantle 74: 764 of its blocks the same, 760 before) | the stack a block in from the wall from the deck up, its campfire cap, viewing holes, the cauldrons and smelting hall |
| Kitchen house | one storey and loft, steep gable, front and back doors, chimney breast in the gable | yes (done: `kitchen_house.mason`, its loft slab 2 thick under the roof, its windows at the Python's blocks, Greymantle 74: 442 of its blocks the same, 436 before) | door surrounds and sills, the cap's campfire |
| Stonemason | 12 x 12 workshop, steep gable, 2-wide door, over a vault under the whole plot | yes (done: `stonemason/stonemason.mason`, its vault under the whole plot, its windows at the Python's blocks, Greymantle 74: 0.90 of its cells shared, 459 the same block, 446 before) | the vault's stair down, its course and band, the golem storage, the door surround, lintels without sills |
| Logging hut | 9 x 9 timber-framed hut, gable, basement, covered log yard at the side | yes (done: `logging-hut/logging_hut.mason`, its log yard a patio at the side, its wall plate, its windows at the Python's blocks 2 up, steps 120 and 121: 325 of its blocks the same, 315 before) | the log yard's roof past the hut's front, a door pair beside a single door, log posts, the cellar's stair, decor |
| Butcher | 7 x 7 front-gabled shop with loft and cellar, taller hipped smokehouse beside | yes (done: `butcher/butcher.mason`, the smokehouse a second building, its west window at the Python's block, Greymantle 74) | the 3-wide open shop window and stall, the pentice, a door each moved on its own, the walled back yard, the 3 x 3 stack over both roofs |
| Nether portal hall | 9 x 6 hall crossed by a taller 7 x 5 bay | yes (done: `nether-portal/nether_portal.mason`, the bay a taller cross wing, its windows at the Python's blocks 2 up, steps 120 and 121: 0.77 of its cells shared, 258 the same block, 248 before) | buttresses #197, lancets in the bay's walls #219, full ridges, bands, the portal and decor |
| Watch tower | 7 x 7 stone tower 31 tall, corbelled lookout, roof on posts, walled yard | yes (the module itself since switch-over batch 1: `watch-tower/watch_tower.mason.yaml`, the Python gone, 0.996 of its cells shared; before: its walled yard, its shed open on posts, the lookout's roof on posts on its corbelled deck, its battered foot cell for cell, the lookout parapet's polished diorite coping, step 111, its floors 2 thick and its deck at the Python's level, Greymantle 67, its pyramid solid, step 115, its yard wall crenellated under a coping, step 118: 0.91 of its cells shared) | the shed's front eave slab |
| Stable | 12 x 5 range, open timber front, low gable, loft; paddock | yes (done: `stable/stable.mason`, its paddock fenced on two sides, its windows over the stalls' first blocks, Greymantle 74) | the loft's plank front, the tack door in the open front, the trampled ground (its shade oaks done, step 130: 0.85 of its cells shared, 0.60 before) |
| Tall tower house | four storeys, crow-stepped gables, corner turrets | yes (done: `tall-tower-house/tall_tower_house.mason`, crow-stepped, its turrets corbelled out, its long and short quoins cell for cell, step 107, its windows at the Python's blocks, Greymantle 74: 0.83 of its cells shared, 1074 the same block, 1043 before) | the stair and rooms (floors 2 thick and the crown on its corbel course done) |
| Bank (small) | tall square block, four 3 x 3 corner towers, two-column portico | nearly (`bank/bank_small.mason`: its massing, the towers standing out, 23 tall, crenellated, bands at every floor, the portico, its towers' quoins every other row, step 107b, its columns' bases and capitals, cornice and entablature band, step 108, its parapet's and merlons' stone brick copings, step 111, its towers solid, step 115, its barred windows at the Python's rows and its towers' slits, steps 123 and 123b: 0.91 of its cells shared, 1221 the same block, 1193 before) | the portico's entablature from tower to tower |
| Bank (large) | long block, four 5 x 5 corner towers, colonnade, attic | nearly (`bank/bank_large.mason`: its body, attic, towers 2 out at the front and 1 at the sides, colonnade of six and entablature cell for cell, its towers' quoins every other row, step 107b, its columns' bases and capitals, cornice and entablature band, step 108, its parapets' and merlons' stone brick copings, step 111, its towers solid, step 115 (the Python's back-left tower is hollow round its spiral stair; a box has one tower line, and hollow it shares fewer cells), the ladder in the hall clear of the towers, its barred windows between the columns and its towers' slits with their trim, steps 122 to 123b, every iron bar cell for cell: 0.86 of its cells shared, 3549 the same block, 3397 before) | the buttresses on the back (a word, not yet placed as the Python's) |
| Ward keep | 24 x 24 base in three set-back tiers, Gothic windows, spire | nearly (`ward-keep/keep.mason`: the tiers and the spire on its drum, its walls 3 thick, step 109, the walks' polished diorite coping, step 111, its spire solid, step 115, its pyramid in 4 stages of 3 rows to the Python's y 97, step 124, its drum 2 thick, step 125, its iron and beacons, step 127, its corner pinnacles with lanterns, step 128, its Gothic pairs at the Python's blocks and rows, step 123, its panels recessed between its corner pilasters and its base course 2 rows, steps 129 and 129b, its drum's belfry openings, rings and corners, steps 131 and 131b, its string courses, deck edges and plinths, step 132, the gatehouse as its frontispiece, steps 133 and 133b, its base tier's open arrow slits at the Python's 288 cells, step 134: 0.96 of its cells shared, 9938 the same block, 0.73 before steps 123 and 129 to 134) | the pilasters' quoins, the Gothic tracery, the gatehouse's middle merlons (Mason counts them from both ends) |
| Barracks | stepped crenellated block on a battered base, outside stairs | nearly (`barracks/barracks.mason`: its three tiers set back by side, each its own height, on its battered base, crenellated, its outside stairs and terrace doors cell for cell) | the kit block with no windows (Mason's slits are in every tier), its walls 2 thick, iron bands and straps; the ladder to the watch platform, slit lintels, portal, banners |
| Apothecary | round stone kiln under a cone, joined to a hipped shop range | yes (done: `apothecary/apothecary.mason`, the kiln a round second building, its hipped roof solid, step 115, its windows at the Python's blocks, 2 tall, Greymantle 74: 0.65 of its cells shared) | the cone's rows and cowl, slit windows, the herb garden, the open doorway, decor |
| Enchanting tower | 11 x 11 octagon, bell spire | yes (done: `enchant_tower.mason`, an octagon with a taller top storey, its spire in the Python's stages and chamfers to y 41, step 124, its finial, step 127: 0.87 of its cells shared, 607 the same block, 457 before) | the bell chamber in the spire, the corbel ring, quoins on the vertices, windows in the slants |
| Windmill | octagon base and tower, cap, sails | nearly (`windmill/windmill.mason`: the body, its three tiers cell for cell, the cap on the deck) | sails; the sloped skirt, course, band and curb; the cap overhanging its deck |
| Bakery | 7 x 6 stone shop with loft and dormer, brick bakehouse beside with its oven chimney | yes (done: `bakery/bakery.mason.yaml`, a new building written in YAML first, its `.mason` written from it by `to-mason`, Greymantle 89; furnished from the YAML, Greymantle 91: oven, counter, loft room, sign and banner; no Python form) | the flour hoist |
| Lighthouse | round tower 38 tall, spiral stair, lantern, keeper's cottage | yes (done: `lighthouse/lighthouse.mason`, its stair round a newel up to the lantern on the roof, its cottage's eaves above the walls, step 117, its lantern cap a row a ring, step 119, its windows at the Python's slit rows on each face, step 123: 0.77 of its cells shared, 384 the same block, 360 before) | the skirt, ledge and bands, the slits across a floor or with the stair inside, slab landings, the lamp and finial |
| Apiary | open timber shed over hives, lean-to shed, fenced yard | yes (the module itself since switch-over batch 1: `apiary/apiary.mason.yaml`, the lean-to a second building, the hives, flowers and fittings `things:` and `flowers:`, the Python gone, every one of its blocks in place) | none |
| Animal pens | fenced pens with airlock gates, raised coop | nearly (`animal_pens.mason`: the yard, its paths and the three pens with their gates) | the coop on stilts (a building on posts in a yard with no house), airlocks, pergolas |
| Gatehouse | twin towers flanking a gate passage in the curtain | nearly (`gatehouse.mason`: the body with its arched passage and portcullis, towers at the front corners a storey taller, 2 out at the front and flush at the sides, curtain stubs as wall runs, their walks coped in polished diorite, step 111, the body's parapet and the towers' tops on polished diorite corbels, step 112, its stubs' merlons on the site's even blocks, step 116, the small hip roof on its deck, step 126: 0.95 of its cells shared) | the diorite surround, banners and torches |
| Curtain wall | 4-thick wall round the ward, corner and seam towers | nearly (`curtain.mason`: the ring as a wall run, its corbelled crenellated walk and rail, buttresses every 8, corner and seam towers 2 out, the gate passage, its towers' floors and decks in stone, step 110, the walk's polished diorite coping and the towers' merlon caps (diorite or deepslate brick on the corners, stone brick on the seams), step 111, the walk's merlons on the site's even blocks, step 116: 0.92 of its cells shared) | the seam towers' top bands, the stone wall rail and lantern posts in ward 1's current face (a word now, step 110; its Python is the crenellated face) (its battered plinth and the corner towers' stair ring done, step 94; the Python's towers have no corbelled tops) |
| Mini gate | passage through the curtain | nearly (`mini-gate/mini_gate.mason`, form A: a stretch of wall run, its seam tower opened as an arched passage with a portcullis) | the arch rings, the tower's diorite top band (its battered plinth done, step 94; its merlons' stone brick copings, step 111; its wall rail and lantern posts, crenellated tower on a stone deck and the Python's length, step 110: 0.94 of its cells shared) |
| Gate court | paved court with a fountain and stores | yes (done: `gate_court.mason`, a yard on its own: its route, lantern posts, basin and stores cell for cell) | the hitching rail, the stores stacked in the Python's pattern, the basin's stone floor |
| Food farm | sixteen crop plots in a strip | yes (done: `food_farm.mason`, fifteen plots in pairs round water, a yard on its own) | the berry bed, service bay, lantern posts, cocoa posts |
| Cliff dock | four slips at a cliff's foot, a stair cut in the face, a boathouse with a hoist on top | nearly (`cliff-dock/cliff_dock.mason`: the cliff and water, the boathouse, the stair cut down the face with its landings, parapet and foot tunnel, the walkway, fingers, slips and piles cell for cell; its eaves above the walls, step 117: 0.97 of all blocks shared, 0.69 of the built ones) | the hoist (post, jib, chain and crate), the loading bay 3 wide and 3 tall, boats, crates and lanterns in the tunnel (its clifftop trees done, step 130: 0.92 of the built blocks shared, 0.69 before) |
| Stone arch bridge | 5-wide deck on 20-block arched bays | yes (done: `bridges/stone-arch/stone_arch_bridge.mason`, its deck on three arches 17 wide, over its river between sloping banks, step 105, the drawn arch in slabs and stairs, step 106) | the springers and keystones, buttresses on the 20s, lantern and block posts, cornice, kerbs |
| Timber bridge | covered bridge on stone piers | yes (the module itself since switch-over batch 1: `bridges/timber/timber_bridge.mason.yaml` and its short spans, on two piers or none, sills, stringer, braces, ties, lantern posts, the Python gone, 0.999 of its blocks in place) | the posts dropped to the sills, the portal gable infill |
| Path | 5-wide path network with posts | nearly (`path/path.mason`: the showcase's six paths leg by leg, 45 degree bends, the climb with its half steps, the gate stairs, crossing and tee posts, 598 of 618 cells at the Python's level) | the landing pad, the chevron walk's mix, inlays, the mound beyond the path, the gate stub, river and bridge (ground that isn't flat) |

**20 yes, 11 nearly, 0 no** (31 modules). Written in Mason so far: every module, all twenty of the `yes` and all eleven `nearly` in their basic form (the ward keep, the small bank's massing, the windmill's body, the gatehouse, the curtain wall, the mini gate, the animal pens, the barracks, the large bank, the path and the cliff dock).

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
| A frontispiece with towers and a gate passage | done (`frontispiece: 12 wide, 14 tall, flush, deepslate brick band, parapet, crenellated, polished diorite coping, towers 3 wide by 20 tall, ..., passage 4 wide by 5 tall, polished diorite arch ring, ..., portcullis lowered, doors 3 in`, YAML a `frontispiece:` mapping, steps 133 to 133b): sayable for the ward keep's gatehouse, not yet in `keep.mason` | #274 |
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

The rest are one module each: a pentice (butcher), sails (windmill), a hoist (cliff dock);
the river and banks under the bridges are written (`ground: river 57 wide, 3 deep, banks 8 high, sloping`, step 105); the path's river can now be said as ground (not yet written).

## Next to move

Done: the cottage, the **tavern**, the **armory**, the **kitchen
house** and the **lava house**, each a `.mason` file beside its Python
module; what each still lacks is in its "Toward greymantle" section of
the [reference](mason.md).

Crenellations (#193) are now a word (`roof: flat, parapet,
crenellated`), so the watch tower, barracks, gatehouse and curtain
lack one thing fewer.

Set-back tiers (#196) are a word too (`storeys: 6, set back 2 every 2
storeys`): the **ward keep** is written in its basic form
(`scenes/greymantle/ward-keep/keep.mason`), all but its spire and
gatehouse.

The **stonemason** is written: step 73 dug its vault under the whole
plot (`cellar: 4 tall, under the whole site`), and its refinement gave
the vault deepslate bricks of its own. The **logging hut** is written
too: step 74 laid its log yard as a patio along its side (`patio: left,
3 deep, roofed`), its refinement pitched the lean-to steep.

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
from the site's edge with no lane (the stable has no lane of its own), a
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
side (`patio: left, 3 deep, roofed, steep`) and towers at several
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
sides`). The **barracks** is written, `nearly`: its tiers, battered base,
outside stairs and terrace doors land cell for cell. Gaps found on the
way: a tier with no windows, and a tier of another block with walls 2
thick (its kit block). It is on the docs site with its iso, front
elevation, section and a comparison with the Python barracks (0.97 of
Mason's blocks where the Python has one).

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

Steps 105 to 105b gave `ground:` a river (#246, `ground: river 57 wide, 3
deep, banks 8 high, sloping`): a channel running front to back under a
bridge's middle, sheer or sloping banks either side, the bridge standing
on the riverbed with its ends in the banks. Both bridges are written over
their rivers: the stone bridge's river and banks share 0.91 of their
cells with the Python's, the timber bridge's 0.89.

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
