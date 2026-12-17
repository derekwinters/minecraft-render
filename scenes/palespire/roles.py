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
    # corbels, band and parapet, deepslate brick roofs and spires (USER),
    # tinted glass windows and yellow-lit belfry slits.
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
        'parapet': 'stone_bricks',                 # crenellated parapets
        'buttress_cap': 'stone_brick_stairs',      # stepped buttress feet and caps
        'roof': 'deepslate_bricks',                # USER: eave band, roof decks, spire bodies
        'roof_stairs': 'deepslate_brick_stairs',   # USER: the round spire rows and the eaves
        'roof_slab': 'deepslate_brick_slab',       # USER: caps on the central storey's parapet
        'roof_wall': 'deepslate_brick_wall',       # USER: the thin top of every spire
        'finial': 'chain',                         # thin dark spike on each spire tip
        'window_dark': 'tinted_glass',             # quatrefoils, lancets, slits, plinth openings
        'window_lit': 'yellow_stained_glass',      # belfry slits, lit from inside
        'floor': 'spruce_planks',                  # interior floors
        'ladder': 'ladder',
        'growth': 'oak_leaves',                    # leafy growth at the foot of the walls
        'ground': 'grass_block',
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
