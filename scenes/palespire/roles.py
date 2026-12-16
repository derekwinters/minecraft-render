"""Palespire material roles: which block plays which part of a palespire build.

Scenes and builders ask for a role (P['wall'], P['frame'], ...), never a block
name, so a colour alternative of a module is one more palette here. The
default is 'pale'; see the style README for why these blocks.

Sources: the reference picture (two pale stone gothic towers joined by a
crenellated curtain wall). The picture is lit by a low warm sun, so its stone
reads pale pinkish beige; the blocks are an ESTIMATE (see the style README).
"""

PALETTES = {
    # The default: the pale look of the reference. Warm off-white quartz bricks
    # with calcite and mossy stone brick weathering, a grey stone brick plinth
    # and parapet, deepslate arch frames and cornices, deepslate tile spires and
    # yellow-lit belfry slits.
    'pale': {
        'wall': 'quartz_bricks',                   # shaft, belfry, curtain wall face
        'corner': 'calcite',                       # thin corner strips up the shaft edges
        'base': 'stone_bricks',                    # plinth with the small openings
        'ledge': 'polished_andesite',              # course on top of the plinth
        'frame': 'deepslate_bricks',               # pointed-arch frames, belfry seams, cornice band
        'corbel': 'deepslate_brick_stairs',        # upside-down corbels under the belfry
        'trim': 'calcite',                         # curtain wall band over the corbels
        'trim_corbel': 'deepslate_brick_stairs',   # curtain wall machicolation corbels (dark, as in the reference)
        'parapet': 'stone_bricks',                 # darker crenellated parapet
        'buttress_cap': 'stone_brick_stairs',      # sloped buttress steps
        'roof': 'deepslate_tiles',                 # spire bodies, roof decks
        'roof_stairs': 'deepslate_tile_stairs',    # spire flares, eaves
        'finial': 'chain',                         # thin dark spike on each spire tip
        'window_dark': 'tinted_glass',             # arch quatrefoil, lancets, slits, plinth openings
        'window_lit': 'yellow_stained_glass',      # belfry slits, lit from inside
        'floor': 'spruce_planks',                  # interior floors
        'ladder': 'ladder',
        'growth': 'oak_leaves',                    # leafy growth at the foot of the walls
        'ground': 'grass_block',
    },
    # Variant: grey stone bricks. The reference's shaded faces are neutral grey,
    # so in game it may well be plain stone bricks in warm evening light; this
    # is that reading, with tuff at the base.
    'grey': {
        'wall': 'stone_bricks',
        'corner': 'polished_andesite',
        'base': 'tuff_bricks',
        'ledge': 'polished_tuff',
        'frame': 'deepslate_bricks',
        'corbel': 'deepslate_brick_stairs',
        'trim': 'polished_andesite',
        'trim_corbel': 'stone_brick_stairs',
        'parapet': 'cobblestone',
        'buttress_cap': 'stone_brick_stairs',
        'roof': 'deepslate_tiles',
        'roof_stairs': 'deepslate_tile_stairs',
        'finial': 'chain',
        'window_dark': 'tinted_glass',
        'window_lit': 'yellow_stained_glass',
        'floor': 'spruce_planks',
        'ladder': 'ladder',
        'growth': 'oak_leaves',
        'ground': 'grass_block',
    },
}

# Weathering per palette: (block to swap, replacement, share, highest y it reaches or None).
WEATHERING = {
    'pale': [
        ('quartz_bricks', 'mossy_stone_bricks', 0.22, 4),
        ('quartz_bricks', 'mossy_stone_bricks', 0.06, 9),
        ('quartz_bricks', 'calcite', 0.10, None),
        ('stone_bricks', 'mossy_stone_bricks', 0.25, 2),
    ],
    'grey': [
        ('stone_bricks', 'mossy_stone_bricks', 0.35, 4),
        ('stone_bricks', 'mossy_stone_bricks', 0.12, 9),
        ('stone_bricks', 'cracked_stone_bricks', 0.10, None),
    ],
}


def palette(name='pale'):
    """The role -> block dict of one palette (a copy, safe to edit)."""
    return dict(PALETTES[name])
