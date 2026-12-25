"""Palespire material roles: which block plays which part of a palespire build.

Scenes and builders ask for a role (P['wall'], P['roof'], ...), never a block
name, so a colour alternative of a module is one more palette here. There is
one palette, 'stone'; see the style README for why these blocks.

Sources: the user (USER): "The picture is mostly pure stone and deep slate
brick for the roofs." So the walls are plain stone with stone brick trim and
the roofs and spires deepslate bricks. Which trim goes where follows the
reference picture (ESTIMATE).
"""

PALETTES = {
    # The one palette: plain stone walls (USER), stone brick plinth, ledges,
    # corbels and band, deepslate brick roofs, spires and curtain parapet (USER),
    # open windows (no glass, USER) and yellow-lit belfry slits.
    'stone': {
        'wall': 'stone',                           # USER: shafts, pilasters, belfries, central storeys, curtain wall
        'wall_stairs': 'stone_stairs',             # USER: the quatrefoil's corner cells ("stairs in the corners not blocks")
        'base': 'stone_bricks',                    # plinth with the small openings
        'ledge': 'stone_brick_slab',               # the thin course on top of the plinth
        'frame': 'stone_bricks',                   # the outer step of the pointed-arch reveal
        'corbel': 'stone_brick_stairs',            # upside-down steps under the corner turrets
        'corbel_block': 'stone_bricks',            # the full blocks of the turret corbels
        'trim': 'stone_bricks',                    # curtain wall band over the corbels
        'trim_corbel': 'stone_brick_stairs',       # curtain wall machicolation corbels
        'parapet': 'deepslate_bricks',             # USER: the curtain wall's parapet base and merlons
        'foot_stairs': 'stone_brick_stairs',       # the curtain wall's stepped bay sills and pier plinths
        'roof': 'deepslate_bricks',                # USER: eave band, roof decks, spire bodies
        'roof_stairs': 'deepslate_brick_stairs',   # USER: the round spire rows and the eaves
        'roof_slab': 'deepslate_brick_slab',       # USER: caps on the central storey's parapet
        'roof_wall': 'deepslate_brick_wall',       # USER: the thin top of every spire
        'finial': 'chain',                         # thin dark spike on each spire tip
        'window_lit': 'yellow_stained_glass',      # belfry slits, lit from inside
        'floor': 'spruce_planks',                  # interior floors
        'ladder': 'ladder',
        'growth': 'oak_leaves',                    # leafy growth at the foot of the walls
        'ground': 'grass_block',
        # ---- the store (store/store.py): shop fittings and goods (ESTIMATE: design choices)
        'shop_floor': 'smooth_stone',              # the shop's pale stone floor
        'threshold': 'stone_bricks',               # the step and threshold under the entrance
        'step': 'stone_brick_stairs',              # the step up to the entrance
        'tower_stair': 'stone_brick_stairs',       # the spiral stair in the corner tower
        'counter': 'spruce_stairs',                # upside-down: the counter tops along the aisle
        'counter_end': 'chiseled_stone_bricks',    # the counter's stone ends between the bays
        'partition': 'stone_brick_wall',           # the low walls between the goods bays
        'ledger': 'lectern',                       # the shopkeeper's ledger
        'till': 'chest',                           # the shopkeeper's till and the stockroom chests
        'bulk_bin': 'barrel',                      # bulk goods: netherrack, cobblestone, dirt
        'display_frame': 'item_frame',             # goods shown on the walls (placed by hand in game)
        'smithing': 'smithing_table',              # netherite upgrades: the smithing tables
        'netherite': 'netherite_block',            # netherite upgrades: the display block
        'debris': 'ancient_debris',                # netherite upgrades: the ore display
        'netherrack': 'netherrack',                # netherrack: display blocks
        'cobble': 'cobblestone',                   # cobblestone and dirt: display blocks
        'dirt': 'dirt',
        'copper_0': 'copper_block',                # copper: the four oxidation stages on display
        'copper_1': 'exposed_copper',
        'copper_2': 'weathered_copper',
        'copper_3': 'oxidized_copper',
        'copper_rod': 'lightning_rod',             # copper: lightning rods on the display
        'lantern': 'lantern',                      # subtle light, hung from the ceiling
        'candle': 'candle',                        # on the counters
        'sign': 'spruce_hanging_sign',             # the shop sign at the entrance
        'beam': 'spruce_log',                      # the hoist beam and the stockroom tie beams
        'hoist_chain': 'chain',                    # the hoist's chain
        'hatch': 'spruce_trapdoor',                # the goods hatch in the stockroom floor
        'loading_gate': 'spruce_fence_gate',       # the rail across the loading door
    },
}

DEFAULT = 'stone'

# Weathering: (block to swap, replacement, share, highest y it reaches or None).
# The reference shows moss and a few cracked blocks low down only.
WEATHERING = {
    'stone': [
        ('stone', 'mossy_stone_bricks', 0.06, 5),
        ('stone_bricks', 'mossy_stone_bricks', 0.25, 3),
        ('stone_bricks', 'cracked_stone_bricks', 0.10, 3),
    ],
}


def palette(name=DEFAULT):
    """The role -> block dict of one palette (a copy, safe to edit)."""
    return dict(PALETTES[name])
