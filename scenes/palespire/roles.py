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
        # ---- the workshops (workshops/): ESTIMATE unless marked
        'door': 'spruce_door',                     # hall doors
        'ceiling': 'spruce_planks',                # USER (tower hall): 4 rows of air, the ceiling on row 5
        'glass_red': 'red_stained_glass',          # the glassmaker's coloured gothic windows, its only glass
        'glass_blue': 'blue_stained_glass',
        'glass_yellow': 'yellow_stained_glass',
        'glass_green': 'green_stained_glass',
        'glass_purple': 'purple_stained_glass',
        'glass_orange': 'orange_stained_glass',
        'glass_light_blue': 'light_blue_stained_glass',
        'glass_magenta': 'magenta_stained_glass',
        'kiln': 'stone_bricks',                    # the glassmaker's kiln bodies and their stacks
        'kiln_stairs': 'stone_brick_stairs',       # the kilns' domed shoulders
        'kiln_fire': 'blast_furnace',              # lit stoking mouth of each kiln (subtle glow)
        'hearth': 'campfire',                      # hidden fire under a flue: its smoke rises out of the stack
        'furnace': 'furnace',                      # the glassmaker's working furnaces
        'barrel': 'barrel',                        # the brewery's casks
        'cauldron': 'water_cauldron',              # the brewery's mash and wort coppers
        'brewing': 'brewing_stand',                # the brewery's job block (cleric)
        'lectern': 'lectern',                      # the glassmaker's job block (librarian: sells glass)
        'cutter': 'stonecutter',                   # the stonemason's job block (mason)
        'timber': 'spruce_log',                    # the stonemason's crane posts and beam
        'timber_stairs': 'spruce_stairs',          # the crane's knee braces
        'hoist': 'chain',                          # the crane's hoist chain
        'yard_wall': 'stone_brick_wall',           # the low wall round the stone yard
        'yard': 'gravel',                          # the stone yard's floor
        'path': 'dirt_path',                       # the street in the lineup
        'stock_stone': 'stone',                    # stacks in the stone yard
        'stock_bricks': 'stone_bricks',
        'stock_cobble': 'cobblestone',
        'stock_deepslate': 'cobbled_deepslate',
        'stock_smooth': 'smooth_stone',
        'stock_slab': 'stone_brick_slab',          # partly cut blocks
        'stock_stairs': 'stone_stairs',
        'stock_deep_slab': 'polished_deepslate_slab',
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
