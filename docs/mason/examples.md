# Examples

Every greymantle building below is written in Mason's YAML form, so any
of them is a file to copy from. Each sits in `scenes/greymantle/`, and
most were written from a Python module of the same style; the note at the
top of each file says which, and the notes on its lines say where each
size comes from. Most also have a `.mason` twin in the line form beside
them, which builds the same blocks.

Build any of them with

```
python -m blockrender.mason build scenes/greymantle/chapel/chapel.mason.yaml
```

Their full render sets, and their pictures beside the Python buildings
they were written from, are on the [Greymantle](../styles/greymantle/index.md)
page. The steps of the language ladder, one feature each, are on the
[Examples style](../styles/examples/index.md) page; the newer steps are
in YAML too (`scenes/examples/mason/*.mason.yaml`), such as step 113,
`step113_yaml.mason.yaml`.

<div class="grid cards" markdown>

-   **Tall tower house**

    ![Tall tower house in Mason](../styles/greymantle/tall-tower-house/tall_tower_house_rooms_cutaway.png){ loading=lazy }

    Four storeys with crow-stepped gables and corbelled corner turrets, a switchback stair and furnished rooms. The module itself, written in Mason; the floor 2 workshop is `tower_workshop.mason.yaml`.

    `scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml`

-   **Small bank**

    ![Small bank in Mason](../styles/greymantle/bank-small/bank_small_iso_front.png){ loading=lazy }

    Three storeys on a podium with a parapet, a tower at every corner and a two-storey portico; a banking hall with villager tellers, storage and a counting room, and a vault behind a redstone-locked door. The module itself, written in Mason.

    `scenes/greymantle/bank/bank_small.mason.yaml`

-   **Watch tower**

    ![Watch tower in Mason](../styles/greymantle/watch-tower/watch_tower_iso.png){ loading=lazy }

    A 7 x 7 stone tower 31 tall with three furnished storeys and a ladder, a corbelled lookout with a bell and a brazier under its roof on posts, and a walled yard with a well and a shed. The module itself, written in Mason.

    `scenes/greymantle/watch-tower/watch_tower.mason.yaml`

-   **Farmhouse cottage**

    ![Farmhouse cottage in Mason](../styles/greymantle/cottage/spruce/cottage_kit_base_iso_front.png){ loading=lazy }

    A spruce cottage with a half storey, dormers, a porch on posts, an inside chimney and a golem storage vault under the whole plot, with a white pale oak variant. The module itself, written in Mason.

    `scenes/greymantle/farmhouse_ranch/cottage.mason.yaml`

-   **Wayside chapel**

    ![Wayside chapel in Mason](../styles/greymantle/chapel-mason/chapel_mason_iso.png){ loading=lazy }

    A stone nave and chancel, a bell tower with a spire, and a walled garden; written in YAML first.

    `scenes/greymantle/chapel/chapel.mason.yaml`

-   **Bakery**

    ![Bakery in Mason](../styles/greymantle/bakery-mason/bakery_mason_iso.png){ loading=lazy }

    A baker's shop with dormers and a bakehouse against it, furnished inside; written in YAML first.

    `scenes/greymantle/bakery/bakery.mason.yaml`

-   **Large bank**

    ![Large bank in Mason](../styles/greymantle/bank-large/bank_large_iso_front.png){ loading=lazy }

    Four storeys on two plots with corner towers, a colonnade, buttresses on the back and an attic strongroom over the vault; six villager tellers and a stair tower. The module itself, written in Mason.

    `scenes/greymantle/bank/bank_large.mason.yaml`

-   **Ward keep**

    ![Ward keep in Mason](../styles/greymantle/ward-keep/ward_keep_iso.png){ loading=lazy }

    A 100-block keep: three tiers of two storeys set back, Gothic windows, a gatehouse, and a belfry drum under a stepped spire with beacons on top. The module itself, with its 75-block variant.

    `scenes/greymantle/ward-keep/keep.mason.yaml`

-   **Tavern**

    ![Tavern in Mason](../styles/greymantle/tavern/tavern_iso_front.png){ loading=lazy }

    A stone storey with a plaster storey of guest rooms jettied over the front, a hearth and chimney, a bar and a barrel cellar. The module itself, written in Mason.

    `scenes/greymantle/tavern/tavern.mason.yaml`

-   **Armory**

    ![Armory in Mason](../styles/greymantle/armory/armory_plain_iso_ward.png){ loading=lazy }

    A one-storey stone hall with a double door, a forge hood with lava pots and a forge chimney, with a textured variant. The module itself, written in Mason.

    `scenes/greymantle/armory/armory.mason.yaml`

-   **Kitchen house**

    ![Kitchen house in Mason](../styles/greymantle/kitchen/kitchen_iso.png){ loading=lazy }

    A storey and a loft under a steep gable, with a chimney breast in the gable, a smoker column, a worker's room in the loft and a kitchen yard. The module itself, written in Mason.

    `scenes/greymantle/kitchen_house/kitchen_house.mason.yaml`

-   **Lava house**

    ![Lava house in Mason](../styles/greymantle/lava-house/lava_house_iso_ward.png){ loading=lazy }

    A two-storey hall over 20 lava cauldrons under dripstone, a smelting hall and a heat-vent stack under a hipped roof. The module itself, which ward 1 stamps on its plot.

    `scenes/greymantle/lava_house/lava_house.mason.yaml`

-   **Butcher**

    ![Butcher in Mason](../styles/greymantle/butcher/butcher_iso_front.png){ loading=lazy }

    A front-gabled shop with a loft and a cold store, a taller hipped smokehouse with a deep chimney beside it, and a walled back yard. The module itself, written in Mason.

    `scenes/greymantle/butcher/butcher.mason.yaml`

-   **Stable**

    ![Stable in Mason](../styles/greymantle/stable/stable_iso_court.png){ loading=lazy }

    A long range with an open timber front, three stalls, a tack corner and a loft, and a fenced paddock. The module itself, written in Mason.

    `scenes/greymantle/stable/stable.mason.yaml`

-   **Apiary**

    ![Apiary in Mason](../styles/greymantle/apiary/apiary_iso.png){ loading=lazy }

    Twelve hives on campfires under an open shelter on dark oak posts, flower beds, a fenced yard and the beekeeper's stone lean-to. The module itself, written in Mason.

    `scenes/greymantle/apiary/apiary.mason.yaml`

-   **Stonemason**

    ![Stonemason in Mason](../styles/greymantle/stonemason/stonemason_spec_iso.png){ loading=lazy }

    A 12 x 12 stone workshop with a steep gable and a furnace bank, over a golem storage vault under the whole plot. The module itself.

    `scenes/greymantle/stonemason/stonemason.mason.yaml`

-   **Logging hut**

    ![Logging hut in Mason](../styles/greymantle/logging-hut/logging_hut_iso_front_left.png){ loading=lazy }

    A timber-framed hut with a hearth and a sawmill, a covered log yard at the side, and a golem-sorted storage cellar under the whole plot. The module itself; ward 2 stamps it on its centre plot.

    `scenes/greymantle/logging-hut/logging_hut.mason.yaml`

-   **Nether portal hall**

    ![Nether portal hall in Mason](../styles/greymantle/nether-portal/nether_portal_iso.png){ loading=lazy }

    A stone hall crossed by a taller portal bay, a working Nether portal on its dais, a storage vault under the plot.

    `scenes/greymantle/nether-portal/nether_portal.mason.yaml`

-   **Enchanting tower**

    ![Enchanting tower in Mason](../styles/greymantle/enchanting-tower/enchant_tower_short_iso.png){ loading=lazy }

    An octagon of three storeys under a bell spire, the enchanting room in its ring of bookshelves, and a stair winding round the wall. The module itself.

    `scenes/greymantle/enchanting-tower/enchant_tower.mason.yaml`

-   **Apothecary**

    ![Apothecary in Mason](../styles/greymantle/apothecary/apothecary_iso_front.png){ loading=lazy }

    A low rubble shop under a low hipped roof, a round kiln under a cone with a slatted drying floor, and a walled herb garden. The module itself, written in Mason.

    `scenes/greymantle/apothecary/apothecary.mason.yaml`

-   **Lighthouse**

    ![Lighthouse in Mason](../styles/greymantle/lighthouse/lighthouse_round_iso_sea.png){ loading=lazy }

    A round tower on a sea-cliff headland, its newel stair up into a glass lantern, and the keeper's cottage. The module itself, the headland under it included.

    `scenes/greymantle/lighthouse/lighthouse_round.mason.yaml`

-   **Windmill**

    ![Windmill in Mason](../styles/greymantle/windmill/windmill_iso_front.png){ loading=lazy }

    A slender tower mill on a low octagonal store: the tower stepping in, the dark oak cap, four sails, the millstones, shafts and sack hoist inside. The module itself, written in Mason.

    `scenes/greymantle/windmill/windmill.mason.yaml`

-   **Barracks**

    ![Barracks in Mason](../styles/greymantle/barracks/barracks_iso_front.png){ loading=lazy }

    Three crenellated tiers set back on a battered base on two plots: the mess hall with its hearth and long tables, the bunk room, and the iron-banded kit room whose lid is the watch platform, a ladder up its outside. The module itself, written in Mason.

    `scenes/greymantle/barracks/barracks.mason.yaml`

-   **Curtain wall**

    ![Curtain wall in Mason](../styles/greymantle/curtain/curtain_iso_field.png){ loading=lazy }

    Ward 1's ring: a railed wall with a buttress under each lantern post and a slit in every bay, its corner and seam towers railed to match. The module itself, written in Mason.

    `scenes/greymantle/curtain.mason.yaml`

-   **Gatehouse**

    ![Gatehouse in Mason](../styles/greymantle/gatehouse/gatehouse_spec_iso.png){ loading=lazy }

    Twin towers either side of a passage framed by a diorite arch, a portcullis behind it, the railed top over the body and both towers. The module itself, written in Mason; its plain-arch form is `gatehouse_plain_arch.mason.yaml`.

    `scenes/greymantle/gatehouse.mason.yaml`

-   **Mini gate**

    ![Mini gate in Mason](../styles/greymantle/mini-gate/mini_gate_a_iso_ward2.png){ loading=lazy }

    A stretch of ward 1's curtain with its seam tower opened as a gate (form A). The module itself, written in Mason; its gate tower and wall gate forms are `mini_gate_b.mason.yaml` and `mini_gate_b2.mason.yaml`.

    `scenes/greymantle/mini-gate/mini_gate.mason.yaml`

-   **Stone arch bridge**

    ![Stone arch bridge in Mason](../styles/greymantle/stone-arch-bridge/arch_bridge_long_iso.png){ loading=lazy }

    A bridge on three drawn arches with buttresses on the 20s and lantern posts on the 0s, over its river. The module itself, written in Mason.

    `scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml`

-   **Timber covered bridge**

    ![Timber covered bridge in Mason](../styles/greymantle/timber-bridge/timber_bridge_long_iso.png){ loading=lazy }

    A bridge on piers with cutwaters and a braced, covered building on its deck; its short span and the short span over dry land are files beside it. The module itself, written in Mason.

    `scenes/greymantle/bridges/timber/timber_bridge.mason.yaml`

-   **Cliff dock**

    ![Cliff dock in Mason](../styles/greymantle/cliff-dock/cliff_dock_iso_water.png){ loading=lazy }

    A boathouse with a hoist on a cliff, a stair cut down its face and a dock with slips and boats at its foot; its lettering variant is a file beside it. The module itself, written in Mason.

    `scenes/greymantle/cliff-dock/cliff_dock.mason.yaml`

-   **Ship at the crane berth**

    ![Ship at the crane berth in Mason](../styles/greymantle/ship-options/ship_options_g1_berth.png){ loading=lazy }

    A caravel in dark oak with a pirate-flag sail, decorated inside and on deck, moored at the cliff dock's crane berth; the berth view is a file beside it, stamping the dock round the ship. The module itself, written in Mason.

    `scenes/greymantle/cliff-dock/ship_g1.mason.yaml`

-   **Dyehouse**

    ![Dyehouse in Mason](../styles/greymantle/dyehouse/dyehouse_iso_front.png){ loading=lazy }

    The dye ward's workshop: a dye room, a textile room and a loft of single chests under a flush gable hung with the 16 banners, over two standard chunk vaults joined by their hall, eight deposit barrels feeding them. The module itself, written in Mason.

    `scenes/greymantle/dyehouse/dyehouse.mason.yaml`

-   **Kiln house**

    ![Kiln house in Mason](../styles/greymantle/kiln-house/kiln_house_iso_front.png){ loading=lazy }

    The dye ward's kiln on its corner plot: two furnaces under a brick chimney, barrel stacks and four deposit barrels feeding the standard chunk vault under the whole plot. The module itself, written in Mason.

    `scenes/greymantle/kiln_house/kiln_house.mason.yaml`

-   **Food farm**

    ![Food farm in Mason](../styles/greymantle/food-farm/food_farm_iso_front.png){ loading=lazy }

    A yard on its own: fifteen crop plots in pairs round water, the berry bed and the service bay. The module itself, written in Mason.

    `scenes/greymantle/food_farm.mason.yaml`

-   **Animal pens**

    ![Animal pens in Mason](../styles/greymantle/animal-pens/animal_pen_iso_gate.png){ loading=lazy }

    Chicken, sheep and cow pens behind a gated fence, each with a double-gate airlock off the keeper's spur, a raised coop, pergolas and troughs. The module itself.

    `scenes/greymantle/animal-pens/animal_pens.mason.yaml`

-   **Gate court**

    ![Gate court in Mason](../styles/greymantle/gate-court/gate_court_iso.png){ loading=lazy }

    A yard on its own with a route, a fountain, stores, a hitching rail and lantern posts. The module itself, written in Mason; ward 1 stamps it.

    `scenes/greymantle/gate_court.mason.yaml`

-   **Path**

    ![Path in Mason](../styles/greymantle/path/path_finished_iso.png){ loading=lazy }

    A path network: a randomised chevron walk between edge rows, posts on the 0s, a landing, a crossing, curves, a climb, a tee and a stamped bridge. The module itself, written in Mason.

    `scenes/greymantle/path/path.mason.yaml`

</div>
