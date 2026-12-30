"""Highneedle material roles: which block plays which part of a highneedle build.

Builders ask for a role (P['wall'], P['roof'], ...), never a block name, so a
material mix is one more palette here. Three mixes are under study
(palette_study/), none chosen yet. Every mix is a PROPOSAL.

The user's brief (USER): blocks fairly easy to get in survival, no purpur;
quartz welcome as one ingredient but not the base of every mix; variety of
textures and colours inside a mix with one solid theme; not just grey and
purple; an elvish, light, slightly Zelda-like feel. Amethyst at most a small
accent.

Roles
    plinth, plinth_stair, plinth_slab   the base the building stands on, its steps
    wall                                main wall fill
    pillar                              the tower's corner columns
    trim, trim_stair, trim_slab         belt course, cornice, sills, window heads
    roof, roof_stair, roof_slab         roofs (the spire and the annex gable)
    timber                              upright posts of the annex
    wood, wood_stair, fence, door       balcony deck, its corbels and railing, doors
    glass                               window panes
    accent                              the small coloured note (spire collar, gable oculus)
    finial                              the thin tip on the spire
    light                               lanterns
    growth                              a little greenery in the planters
"""

PALETTES = {
    # 1. Verdigris: white calcite walls with grey andesite bands, pale birch
    # posts and green (oxidized) copper roofs; amethyst as the one small note.
    'verdigris': {
        'plinth': 'stone_bricks',
        'plinth_stair': 'stone_brick_stairs',
        'plinth_slab': 'stone_brick_slab',
        'wall': 'calcite',
        'pillar': 'birch_log',
        'trim': 'polished_andesite',
        'trim_stair': 'polished_andesite_stairs',
        'trim_slab': 'polished_andesite_slab',
        'roof': 'oxidized_cut_copper',
        'roof_stair': 'oxidized_cut_copper_stairs',
        'roof_slab': 'oxidized_cut_copper_slab',
        'timber': 'stripped_birch_log',
        'wood': 'birch_planks',
        'wood_stair': 'birch_stairs',
        'fence': 'birch_fence',
        'door': 'birch_door',
        'glass': 'light_blue_stained_glass_pane',
        'accent': 'amethyst_block',
        'finial': 'amethyst_cluster',
        'light': 'lantern',
        'growth': 'birch_leaves',
    },
    # 2. Blossom: quartz brick walls on a warm mud brick base, cherry posts,
    # pink granite trim and dark deepslate tile roofs; pink glass and blossom.
    # Columns stripped cherry (pink), posts cherry log (dark bark) for contrast.
    'blossom': {
        'plinth': 'mud_bricks',
        'plinth_stair': 'mud_brick_stairs',
        'plinth_slab': 'mud_brick_slab',
        'wall': 'quartz_bricks',
        'pillar': 'stripped_cherry_log',
        'trim': 'polished_granite',
        'trim_stair': 'polished_granite_stairs',
        'trim_slab': 'polished_granite_slab',
        'roof': 'deepslate_tiles',
        'roof_stair': 'deepslate_tile_stairs',
        'roof_slab': 'deepslate_tile_slab',
        'timber': 'cherry_log',
        'wood': 'cherry_planks',
        'wood_stair': 'cherry_stairs',
        'fence': 'cherry_fence',
        'door': 'cherry_door',
        'glass': 'pink_stained_glass_pane',
        'accent': 'pink_concrete',
        'finial': 'cherry_fence',
        'light': 'lantern',
        'growth': 'cherry_leaves',
    },
    # 3. Warped: speckled diorite walls on a tuff base, fluted quartz columns
    # and trim, warped (teal) wood roofs, stems and doors; soul lanterns.
    'warped': {
        'plinth': 'tuff_bricks',
        'plinth_stair': 'tuff_brick_stairs',
        'plinth_slab': 'tuff_brick_slab',
        'wall': 'diorite',
        'pillar': 'quartz_pillar',
        'trim': 'quartz_block',
        'trim_stair': 'quartz_stairs',
        'trim_slab': 'quartz_slab',
        'roof': 'warped_planks',
        'roof_stair': 'warped_stairs',
        'roof_slab': 'warped_slab',
        'timber': 'warped_stem',
        'wood': 'warped_planks',
        'wood_stair': 'warped_stairs',
        'fence': 'warped_fence',
        'door': 'warped_door',
        'glass': 'cyan_stained_glass_pane',
        'accent': 'warped_stem',
        'finial': 'warped_fence',
        'light': 'soul_lantern',
        'growth': 'moss_block',
    },
}

ORDER = ['verdigris', 'blossom', 'warped']

TITLES = {'verdigris': 'Verdigris', 'blossom': 'Blossom', 'warped': 'Warped'}

# One line per mix, used as the comparison sheet's caption.
CAPTIONS = {
    'verdigris': 'Calcite walls, andesite bands, birch posts, green copper roofs, amethyst tip',
    'blossom': 'Quartz brick walls, mud brick base, stripped cherry columns, granite trim, deepslate tile roofs',
    'warped': 'Diorite walls, tuff base, quartz columns and trim, warped wood roofs, soul lanterns',
}


def palette(name):
    """The role -> block dict of one mix (a copy, safe to edit)."""
    return dict(PALETTES[name])
