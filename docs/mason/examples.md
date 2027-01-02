# Examples

Every greymantle building below is written in Mason's YAML form, so any
of them is a file to copy from. Each sits in `scenes/greymantle/`, and
most were written from a Python module of the same style; the note at the
top of each file says which, and the notes on its lines say where each
size comes from. `python -m blockrender.mason to-mason <file>` prints
any of them in the line form, which builds the same blocks.

Build any of them with

```
python -m blockrender.mason build scenes/greymantle/chapel/chapel.mason.yaml
```

Each card links to its module's page in the
[Greymantle](../styles/greymantle/index.md) style: its full render set,
its 3D viewer and downloads and, for a module written in Mason, the file
itself under *Mason source*. The steps of the language ladder, one
feature each, are on the [Examples style](../styles/examples/index.md)
page, each a YAML file too (`scenes/examples/mason/*.mason.yaml`), such
as step 113, `step113_yaml.mason.yaml`.

<div class="grid cards" markdown>

-   **[Tall tower house](../styles/greymantle/tall-tower-house/index.md)**

    [![Tall tower house](../styles/greymantle/tall-tower-house/ward_tall_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/tall-tower-house/index.md)

    Four storeys with crow-stepped gables and corbelled corner turrets, a switchback stair and furnished rooms. The module itself, written in Mason; the floor 2 workshop is `tower_workshop.mason.yaml`.

    `scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml`

-   **[Small bank](../styles/greymantle/bank-small/index.md)**

    [![Small bank](../styles/greymantle/bank-small/bank_small_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/bank-small/index.md)

    Three storeys on a podium with a parapet, a tower at every corner and a two-storey portico; a banking hall with villager tellers, storage and a counting room, and a vault behind a redstone-locked door. The module itself, written in Mason.

    `scenes/greymantle/bank/bank_small.mason.yaml`

-   **[Watch tower](../styles/greymantle/watch-tower/index.md)**

    [![Watch tower](../styles/greymantle/watch-tower/watch_tower_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/watch-tower/index.md)

    A 7 x 7 stone tower 31 tall with three furnished storeys and a ladder, a corbelled lookout with a bell and a brazier under its roof on posts, and a walled yard with a well and a shed. The module itself, written in Mason.

    `scenes/greymantle/watch-tower/watch_tower.mason.yaml`

-   **[Farmhouse cottage](../styles/greymantle/cottage/index.md)**

    [![Farmhouse cottage](../styles/greymantle/cottage/spruce/cottage_kit_base_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/cottage/index.md)

    A spruce cottage with a half storey, dormers, a porch on posts, an inside chimney and a golem storage vault under the whole plot, with a white pale oak variant. The module itself, written in Mason.

    `scenes/greymantle/farmhouse_ranch/cottage.mason.yaml`

-   **[Wayside chapel](../styles/greymantle/chapel/index.md)**

    [![Wayside chapel](../styles/greymantle/chapel/chapel_mason_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/chapel/index.md)

    A stone nave and chancel, a bell tower with a spire, and a walled garden; written in YAML first.

    `scenes/greymantle/chapel/chapel.mason.yaml`

-   **[Bakery](../styles/greymantle/bakery/index.md)**

    [![Bakery](../styles/greymantle/bakery/bakery_mason_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/bakery/index.md)

    A baker's shop with dormers and a bakehouse against it, furnished inside; written in YAML first.

    `scenes/greymantle/bakery/bakery.mason.yaml`

-   **[Large bank](../styles/greymantle/bank-large/index.md)**

    [![Large bank](../styles/greymantle/bank-large/bank_large_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/bank-large/index.md)

    Four storeys on two plots with corner towers, a colonnade, buttresses on the back and an attic strongroom over the vault; six villager tellers and a stair tower. The module itself, written in Mason.

    `scenes/greymantle/bank/bank_large.mason.yaml`

-   **[Ward keep](../styles/greymantle/ward-keep/index.md)**

    [![Ward keep](../styles/greymantle/ward-keep/ward_keep_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/ward-keep/index.md)

    A 100-block keep: three tiers of two storeys set back, Gothic windows, a gatehouse, and a belfry drum under a stepped spire with beacons on top. The module itself, with its 75-block variant.

    `scenes/greymantle/ward-keep/keep.mason.yaml`

-   **[Tavern](../styles/greymantle/tavern/index.md)**

    [![Tavern](../styles/greymantle/tavern/tavern_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/tavern/index.md)

    A stone storey with a plaster storey of guest rooms jettied over the front, a hearth and chimney, a bar and a barrel cellar. The module itself, written in Mason.

    `scenes/greymantle/tavern/tavern.mason.yaml`

-   **[Armory](../styles/greymantle/armory/index.md)**

    [![Armory](../styles/greymantle/armory/armory_plain_iso_ward.webp){ loading=lazy .no-lightbox }](../styles/greymantle/armory/index.md)

    A one-storey stone hall with a double door, a forge hood with lava pots and a forge chimney, with a textured variant. The module itself, written in Mason.

    `scenes/greymantle/armory/armory.mason.yaml`

-   **[Kitchen house](../styles/greymantle/kitchen/index.md)**

    [![Kitchen house](../styles/greymantle/kitchen/kitchen_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/kitchen/index.md)

    A storey and a loft under a steep gable, with a chimney breast in the gable, a smoker column, a worker's room in the loft and a kitchen yard. The module itself, written in Mason.

    `scenes/greymantle/kitchen_house/kitchen_house.mason.yaml`

-   **[Lava house](../styles/greymantle/lava-house/index.md)**

    [![Lava house](../styles/greymantle/lava-house/lava_house_iso_ward.webp){ loading=lazy .no-lightbox }](../styles/greymantle/lava-house/index.md)

    A two-storey hall over 20 lava cauldrons under dripstone, a smelting hall and a heat-vent stack under a hipped roof. The module itself, which ward 1 stamps on its plot.

    `scenes/greymantle/lava_house/lava_house.mason.yaml`

-   **[Butcher](../styles/greymantle/butcher/index.md)**

    [![Butcher](../styles/greymantle/butcher/butcher_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/butcher/index.md)

    A front-gabled shop with a loft and a cold store, a taller hipped smokehouse with a deep chimney beside it, and a walled back yard. The module itself, written in Mason.

    `scenes/greymantle/butcher/butcher.mason.yaml`

-   **[Stable](../styles/greymantle/stable/index.md)**

    [![Stable](../styles/greymantle/stable/stable_iso_court.webp){ loading=lazy .no-lightbox }](../styles/greymantle/stable/index.md)

    A long range with an open timber front, three stalls, a tack corner and a loft, and a fenced paddock. The module itself, written in Mason.

    `scenes/greymantle/stable/stable.mason.yaml`

-   **[Apiary](../styles/greymantle/apiary/index.md)**

    [![Apiary](../styles/greymantle/apiary/apiary_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/apiary/index.md)

    Twelve hives on campfires under an open shelter on dark oak posts, flower beds, a fenced yard and the beekeeper's stone lean-to. The module itself, written in Mason.

    `scenes/greymantle/apiary/apiary.mason.yaml`

-   **[Stonemason](../styles/greymantle/stonemason/index.md)**

    [![Stonemason](../styles/greymantle/stonemason/stonemason_spec_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/stonemason/index.md)

    A 12 x 12 stone workshop with a steep gable and a furnace bank, over a golem storage vault under the whole plot. The module itself.

    `scenes/greymantle/stonemason/stonemason.mason.yaml`

-   **[Logging hut](../styles/greymantle/logging-hut/index.md)**

    [![Logging hut](../styles/greymantle/logging-hut/logging_hut_iso_front_left.webp){ loading=lazy .no-lightbox }](../styles/greymantle/logging-hut/index.md)

    A timber-framed hut with a hearth and a sawmill, a covered log yard at the side, and a golem-sorted storage cellar under the whole plot. The module itself; ward 2 stamps it on its centre plot.

    `scenes/greymantle/logging-hut/logging_hut.mason.yaml`

-   **[Nether portal hall](../styles/greymantle/nether-portal/index.md)**

    [![Nether portal hall](../styles/greymantle/nether-portal/nether_portal_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/nether-portal/index.md)

    A stone hall crossed by a taller portal bay, a working Nether portal on its dais, a storage vault under the plot.

    `scenes/greymantle/nether-portal/nether_portal.mason.yaml`

-   **[Enchanting tower](../styles/greymantle/enchanting-tower/index.md)**

    [![Enchanting tower](../styles/greymantle/enchanting-tower/enchant_tower_short_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/enchanting-tower/index.md)

    An octagon of three storeys under a bell spire, the enchanting room in its ring of bookshelves, and a stair winding round the wall. The module itself.

    `scenes/greymantle/enchanting-tower/enchant_tower.mason.yaml`

-   **[Apothecary](../styles/greymantle/apothecary/index.md)**

    [![Apothecary](../styles/greymantle/apothecary/apothecary_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/apothecary/index.md)

    A low rubble shop under a low hipped roof, a round kiln under a cone with a slatted drying floor, and a walled herb garden. The module itself, written in Mason.

    `scenes/greymantle/apothecary/apothecary.mason.yaml`

-   **[Lighthouse](../styles/greymantle/lighthouse/index.md)**

    [![Lighthouse](../styles/greymantle/lighthouse/lighthouse_round_iso_sea.webp){ loading=lazy .no-lightbox }](../styles/greymantle/lighthouse/index.md)

    A round tower on a sea-cliff headland, its newel stair up into a glass lantern, and the keeper's cottage. The module itself, the headland under it included.

    `scenes/greymantle/lighthouse/lighthouse_round.mason.yaml`

-   **[Windmill](../styles/greymantle/windmill/index.md)**

    [![Windmill](../styles/greymantle/windmill/windmill_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/windmill/index.md)

    A slender tower mill on a low octagonal store: the tower stepping in, the dark oak cap, four sails, the millstones, shafts and sack hoist inside, a bake oven corner with its chimney in the base and a cool cellar under it down a railed flight (the windmill's `cellar:` line). The module itself, written in Mason.

    `scenes/greymantle/windmill/windmill.mason.yaml`

-   **[Barracks](../styles/greymantle/barracks/index.md)**

    [![Barracks](../styles/greymantle/barracks/barracks_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/barracks/index.md)

    Three crenellated tiers set back on a battered base on two plots: the mess hall with its hearth and long tables, the bunk room, and the iron-banded kit room whose lid is the watch platform, a ladder up its outside. The module itself, written in Mason.

    `scenes/greymantle/barracks/barracks.mason.yaml`

-   **[Curtain wall](../styles/greymantle/curtain/index.md)**

    [![Curtain wall](../styles/greymantle/curtain/curtain_iso_field.webp){ loading=lazy .no-lightbox }](../styles/greymantle/curtain/index.md)

    Ward 1's ring: a railed wall with a buttress under each lantern post and a slit in every bay, its corner and seam towers railed to match. The module itself, written in Mason. Järngård's ward 2 and dye ward build the same ring round their own plots (`ward2/ward2_curtain.mason.yaml`, `ward_dye/ward_dye_curtain.mason.yaml`, the dye ward's with a wall gate).

    `scenes/greymantle/curtain.mason.yaml`

-   **[Gatehouse](../styles/greymantle/gatehouse/index.md)**

    [![Gatehouse](../styles/greymantle/gatehouse/gatehouse_spec_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/gatehouse/index.md)

    Twin towers either side of a passage framed by a diorite arch, a portcullis behind it, the railed top over the body and both towers. The module itself, written in Mason; its plain-arch form is `gatehouse_plain_arch.mason.yaml`, and the roofed gatehouse laid out for the dye ward (which now has a wall gate), machicolated under a low hipped roof, is `gatehouse_roofed.mason.yaml`.

    `scenes/greymantle/gatehouse.mason.yaml`

-   **[Mini gate](../styles/greymantle/mini-gate/index.md)**

    [![Mini gate](../styles/greymantle/mini-gate/mini_gate_a_iso_ward2.webp){ loading=lazy .no-lightbox }](../styles/greymantle/mini-gate/index.md)

    A stretch of ward 1's curtain with its seam tower opened as a gate (form A). The module itself, written in Mason; its gate tower and wall gate forms are `mini_gate_b.mason.yaml` and `mini_gate_b2.mason.yaml`.

    `scenes/greymantle/mini-gate/mini_gate.mason.yaml`

-   **[Stone arch bridge](../styles/greymantle/stone-arch-bridge/index.md)**

    [![Stone arch bridge](../styles/greymantle/stone-arch-bridge/arch_bridge_long_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/stone-arch-bridge/index.md)

    A bridge on three drawn arches with buttresses on the 20s and lantern posts on the 0s, over its river. The module itself, written in Mason.

    `scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml`

-   **[Timber covered bridge](../styles/greymantle/timber-bridge/index.md)**

    [![Timber covered bridge](../styles/greymantle/timber-bridge/timber_bridge_long_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/timber-bridge/index.md)

    A bridge on piers with cutwaters and a braced, covered building on its deck; its short span and the short span over dry land are files beside it. The module itself, written in Mason.

    `scenes/greymantle/bridges/timber/timber_bridge.mason.yaml`

-   **[Cliff dock](../styles/greymantle/cliff-dock/index.md)**

    [![Cliff dock](../styles/greymantle/cliff-dock/cliff_dock_iso_water.webp){ loading=lazy .no-lightbox }](../styles/greymantle/cliff-dock/index.md)

    A boathouse with a hoist on a cliff, a stair cut down its face and a dock with slips and boats at its foot; its lettering variant is a file beside it. The module itself, written in Mason.

    `scenes/greymantle/cliff-dock/cliff_dock.mason.yaml`

-   **[Ship at the crane berth](../styles/greymantle/ship-options/index.md)**

    [![Ship at the crane berth](../styles/greymantle/ship-options/ship_options_g1_berth.webp){ loading=lazy .no-lightbox }](../styles/greymantle/ship-options/index.md)

    A caravel in dark oak with a pirate-flag sail, decorated inside and on deck, moored at the cliff dock's crane berth; the berth view is a file beside it, stamping the dock round the ship. The module itself, written in Mason.

    `scenes/greymantle/cliff-dock/ship_g1.mason.yaml`

-   **[Dyehouse](../styles/greymantle/dyehouse/index.md)**

    [![Dyehouse](../styles/greymantle/dyehouse/dyehouse_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/dyehouse/index.md)

    The dye ward's workshop: a dye room, a textile room and a loft of single chests under a flush gable hung with the 16 banners, over two standard chunk vaults side by side, joined by their hall, eight deposit barrels feeding them. The module itself, written in Mason.

    `scenes/greymantle/dyehouse/dyehouse.mason.yaml`

-   **[Kiln house](../styles/greymantle/kiln-house/index.md)**

    [![Kiln house](../styles/greymantle/kiln-house/kiln_house_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/kiln-house/index.md)

    The dye ward's kiln beside the wall shared with ward 1: two furnaces under a brick chimney, barrel stacks and one deposit barrel at the stair top feeding the standard chunk vault's one copper chest. The module itself, written in Mason.

    `scenes/greymantle/kiln_house/kiln_house.mason.yaml`

-   **[Standard chunk vault](../styles/greymantle/standard-vault/index.md)**

    [![Standard chunk vault](../styles/greymantle/standard-vault/standard_vault_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/standard-vault/index.md)

    The vault under every chunk: halls on its outer rows, a ring, a golem vault round a stair core in any of seven positions and eight turns, one copper chest in a chest column the building picks. A variant for each core, the copper column menu, the example feed, a section, the network and the farmhouse cottage stamped over its vault are files beside it; their sheets are kept in the sidecars but not drawn (the site shows the plan, the cutaway and the lifted farmhouse). The module itself, written in Mason.

    `scenes/greymantle/vault/standard_vault.mason.yaml`

-   **[Food farm](../styles/greymantle/food-farm/index.md)**

    [![Food farm](../styles/greymantle/food-farm/food_farm_iso_front.webp){ loading=lazy .no-lightbox }](../styles/greymantle/food-farm/index.md)

    A yard on its own: fifteen crop plots in pairs round water, the berry bed and the service bay. The module itself, written in Mason.

    `scenes/greymantle/food_farm.mason.yaml`

-   **[Animal pens](../styles/greymantle/animal-pens/index.md)**

    [![Animal pens](../styles/greymantle/animal-pens/animal_pen_iso_gate.webp){ loading=lazy .no-lightbox }](../styles/greymantle/animal-pens/index.md)

    Chicken, sheep and cow pens behind a gated fence, each with a double-gate airlock off the keeper's spur, a raised coop, pergolas and troughs. The module itself.

    `scenes/greymantle/animal-pens/animal_pens.mason.yaml`

-   **[Gate court](../styles/greymantle/gate-court/index.md)**

    [![Gate court](../styles/greymantle/gate-court/gate_court_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/gate-court/index.md)

    A yard on its own with a route, a fountain, stores, a hitching rail and lantern posts. The module itself, written in Mason; ward 1 stamps it.

    `scenes/greymantle/gate_court.mason.yaml`

-   **[Path](../styles/greymantle/path/index.md)**

    [![Path](../styles/greymantle/path/path_finished_iso.webp){ loading=lazy .no-lightbox }](../styles/greymantle/path/index.md)

    A path network: a randomised chevron walk between edge rows, posts on the 0s, a landing, a crossing, curves, a climb, a tee and a stamped bridge. The module itself, written in Mason.

    `scenes/greymantle/path/path.mason.yaml`

</div>

The palespire style's castle and its tower are Mason YAML files too, in
`scenes/palespire/castle/`; the castle builds both its towers from the
tower's file. Their render sets are on the
[Palespire](../styles/palespire/index.md) page.

<div class="grid cards" markdown>

-   **[Twin-tower castle](../styles/palespire/twin-tower-castle/index.md)**

    [![Twin-tower castle in Mason](../styles/palespire/twin-tower-castle/palespire_castle_iso.webp){ loading=lazy .no-lightbox }](../styles/palespire/twin-tower-castle/index.md)

    Two tall gothic towers with corbelled corner turrets, lit belfries and nine round spires each, joined by a crenellated curtain wall with inset arched bays. The module itself, written in Mason.

    `scenes/palespire/castle/castle.mason.yaml`

-   **[Palespire tower](../styles/palespire/tower/index.md)**

    [![Palespire tower in Mason](../styles/palespire/tower/palespire_tower_iso.webp){ loading=lazy .no-lightbox }](../styles/palespire/tower/index.md)

    One tower on its own, 11 x 11 and 54 tall: corner pilasters, a pointed-arch recess with a quatrefoil, lancets and stair-pair slits. The file the castle builds its towers from.

    `scenes/palespire/castle/tower.mason.yaml`

</div>

The Palespire workshops are written in Mason too, with the workshop hall
words (`workshop hall:`, `hall opening:`, `wall kilns:`, `round tower:`,
`stone yard:`, `gantry crane:`; [the reference](../tools/mason.md#how-a-workshop-hall-is-built)),
each in `scenes/palespire/workshops/`:

<div class="grid cards" markdown>

-   **[Glassmaker](../styles/palespire/glassmaker/index.md)**

    [![Glassmaker](../styles/palespire/glassmaker/palespire_glassmaker_iso.webp){ loading=lazy .no-lightbox }](../styles/palespire/glassmaker/index.md)

    A stone hall with its gable to the street, a stained glass portal, lancets and quatrefoil, and two kilns smoking up their stacks. The module itself.

    `scenes/palespire/workshops/glassmaker.mason.yaml`

-   **[Brewery](../styles/palespire/brewery/index.md)**

    [![Brewery](../styles/palespire/brewery/palespire_brewery_iso.webp){ loading=lazy .no-lightbox }](../styles/palespire/brewery/index.md)

    A brewhouse hall with a round two-storey tower on its corner under a cone spire, a campfire smoking up its flue. The module itself.

    `scenes/palespire/workshops/brewery.mason.yaml`

-   **[Stonemason](../styles/palespire/stonemason/index.md)**

    [![Stonemason](../styles/palespire/stonemason/palespire_stonemason_iso.webp){ loading=lazy .no-lightbox }](../styles/palespire/stonemason/index.md)

    An open work bay of two pointed arches under a half-pitch roof, beside a stone yard with stacks and a gantry crane. The module itself.

    `scenes/palespire/workshops/stonemason.mason.yaml`

</div>
