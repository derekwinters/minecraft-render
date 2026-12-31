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


# ------------------------------------------------------------------ the warped family
# The user leaned toward Warped and asked for more combinations around it,
# including warped with blackstone added (USER). These mixes use the roles of
# the style's own buildings (roles.py) so they re-skin the real house
# (house/house.py), not the stand-in. Each is a set of overrides on the
# working 'verdigris' table in roles.py; furnishing, greenery and setting
# roles stay as they are. Every mix is a PROPOSAL.

def _wood(stem='warped_stem'):
    """The warped woodwork every mix of the family shares."""
    return {
        'post': stem,
        'wood': 'warped_planks', 'wood_stairs': 'warped_stairs', 'wood_slab': 'warped_slab',
        'fence': 'warped_fence', 'door': 'warped_door', 'trapdoor': 'warped_trapdoor',
        'roof': 'warped_planks', 'roof_stairs': 'warped_stairs', 'roof_slab': 'warped_slab',
        'eave': 'warped_planks', 'eave_stairs': 'warped_stairs', 'eave_slab': 'warped_slab',
    }


WARPED_FAMILY = {
    # 0. The reference: the stand-in's Warped mapped onto the house roles.
    'warped': dict(_wood(), **{
        'base': 'tuff_bricks', 'base_stairs': 'tuff_brick_stairs', 'base_slab': 'tuff_brick_slab',
        'wall': 'diorite', 'wall_smooth': 'diorite',
        'trim': 'quartz_block', 'trim_stairs': 'quartz_stairs', 'trim_slab': 'quartz_slab',
        'rib': 'quartz_pillar', 'keystone': 'chiseled_quartz_block',
        'gold': 'warped_stem', 'finial': 'warped_fence',
        'glass': 'cyan_stained_glass_pane', 'light': 'soul_lantern',
    }),
    # 1. Onyx: white walls drawn in black. Polished blackstone brick plinth,
    # polished blackstone bands, arch surrounds and sills, gilded blackstone
    # keystones, a gold collar under a white needle, teal roofs. The arch heads
    # and corbels stay smooth quartz: in blackstone too they striped the walls.
    'onyx': dict(_wood('stripped_warped_stem'), **{
        'base': 'polished_blackstone_bricks', 'base_stairs': 'polished_blackstone_brick_stairs',
        'base_slab': 'polished_blackstone_brick_slab',
        'wall': 'calcite', 'wall_smooth': 'smooth_quartz',
        'trim': 'polished_blackstone', 'trim_stairs': 'smooth_quartz_stairs',
        'trim_slab': 'polished_blackstone_slab',
        'rib': 'quartz_pillar', 'keystone': 'gilded_blackstone',
        'gold': 'gold_block', 'finial': 'end_rod',
        'glass': 'cyan_stained_glass_pane', 'light': 'soul_lantern',
    }),
    # 2. Nightstone: a dark blackstone brick ground storey under a white
    # calcite upper storey, quartz brick bands and arches, teal stripped-stem
    # ribs, gilded keystones. The most blackstone of the family.
    'nightstone': dict(_wood(), **{
        'base': 'blackstone', 'base_stairs': 'blackstone_stairs', 'base_slab': 'blackstone_slab',
        'wall': 'polished_blackstone_bricks', 'wall_smooth': 'calcite',
        'trim': 'quartz_bricks', 'trim_stairs': 'smooth_quartz_stairs', 'trim_slab': 'smooth_quartz_slab',
        'rib': 'stripped_warped_stem', 'keystone': 'gilded_blackstone',
        'gold': 'gold_block', 'finial': 'end_rod',
        'glass': 'cyan_stained_glass_pane', 'light': 'soul_lantern',
    }),
    # 3. Tuff: a grey-green tuff brick ground storey under a white calcite
    # upper storey, a deepslate brick plinth, polished tuff bands and arches,
    # chiseled tuff keystones, teal stripped-stem ribs; warm lanterns. (All
    # tuff and deepslate read too dark and gloomy, so the upper storey is calcite.)
    'tuff': dict(_wood(), **{
        'base': 'deepslate_bricks', 'base_stairs': 'deepslate_brick_stairs', 'base_slab': 'deepslate_brick_slab',
        'wall': 'tuff_bricks', 'wall_smooth': 'calcite',
        'trim': 'polished_tuff', 'trim_stairs': 'polished_tuff_stairs',
        'trim_slab': 'tuff_brick_slab',
        'rib': 'stripped_warped_stem', 'keystone': 'chiseled_tuff',
        'gold': 'gold_block', 'finial': 'end_rod',
        'glass': 'light_blue_stained_glass_pane', 'light': 'lantern',
    }),
    # 4. Clay: a warm packed mud ground storey under a white calcite upper
    # storey, mud brick bands and arches, a polished deepslate plinth, warped
    # stem ribs, warped wart keystones and collar: the warmest of the family.
    # (Stripped warped trim made the walls teal on teal under teal roofs.)
    'clay': dict(_wood('stripped_warped_stem'), **{
        'base': 'polished_deepslate', 'base_stairs': 'polished_deepslate_stairs',
        'base_slab': 'polished_deepslate_slab',
        'wall': 'packed_mud', 'wall_smooth': 'calcite',
        'trim': 'mud_bricks', 'trim_stairs': 'mud_brick_stairs', 'trim_slab': 'mud_brick_slab',
        'rib': 'warped_stem', 'keystone': 'warped_wart_block',
        'gold': 'warped_wart_block', 'finial': 'end_rod',
        'glass': 'cyan_stained_glass_pane', 'light': 'lantern',
    }),
    # 5. Patina: the white stone of the working palette (calcite, smooth
    # quartz, quartz bricks) on a stone brick plinth with warped wood and
    # roofs, and oxidized copper at the eaves and spire flares.
    'patina': dict(_wood('stripped_warped_stem'), **{
        'base': 'stone_bricks', 'base_stairs': 'stone_brick_stairs', 'base_slab': 'stone_brick_slab',
        'wall': 'calcite', 'wall_smooth': 'smooth_quartz',
        'trim': 'quartz_bricks', 'trim_stairs': 'smooth_quartz_stairs', 'trim_slab': 'smooth_quartz_slab',
        'rib': 'stripped_warped_stem', 'keystone': 'chiseled_quartz_block',
        'eave': 'oxidized_cut_copper', 'eave_stairs': 'oxidized_cut_copper_stairs',
        'eave_slab': 'oxidized_cut_copper_slab',
        'gold': 'gold_block', 'finial': 'end_rod',
        'glass': 'cyan_stained_glass_pane', 'light': 'lantern',
    }),
}

WARPED_ORDER = ['warped', 'onyx', 'nightstone', 'tuff', 'clay', 'patina']

WARPED_TITLES = {
    'warped': 'Warped (reference)', 'onyx': 'Warped Onyx', 'nightstone': 'Warped Nightstone',
    'tuff': 'Warped Tuff', 'clay': 'Warped Clay', 'patina': 'Warped Patina',
}

WARPED_CAPTIONS = {
    'warped': 'Diorite walls, tuff brick plinth, quartz trim and pillars, warped roofs, soul lanterns',
    'onyx': 'Calcite and smooth quartz walls, polished blackstone plinth and bands, gilded keystones, gold collar',
    'nightstone': 'Blackstone brick ground storey, calcite upper storey, quartz brick trim, stripped warped ribs',
    'tuff': 'Tuff brick ground storey, calcite upper storey, polished tuff trim, deepslate plinth, warm lanterns',
    'clay': 'Packed mud and calcite walls, mud brick trim, polished deepslate plinth, warped wart accents',
    'patina': 'Calcite and smooth quartz walls, quartz brick trim, stone brick plinth, oxidized copper eaves',
}


def warped_palette(name):
    """Full house role table (roles.py vocabulary) of one warped-family mix."""
    import roles
    P = roles.palette('verdigris')
    P.update(WARPED_FAMILY[name])
    return P


# ------------------------------------------------------------------ Onyx and Nightstone variants
# The user narrowed it to "Warped onyx or nightstone. Try a few more variants of
# those." (USER). Each variant keeps its family's identity:
# Onyx: white walls drawn in polished blackstone bands, gilded keystones, a gold collar.
# Nightstone: a blackstone ground storey under a light upper storey.
# Each is the parent mix with a few roles changed. Every variant is a PROPOSAL.
VARIANT_CHANGES = {
    # Onyx Gilt: the warm one. Honey-gold windows and plain lanterns glow
    # against the black and white; gilded keystones and the gold collar stay.
    'onyx_gilt': ('onyx', {
        'glass': 'yellow_stained_glass_pane', 'light': 'lantern',
    }),
    # Onyx Brick: more texture. Quartz brick walls in both storeys, polished
    # blackstone brick bands, a rough blackstone plinth and chiseled polished
    # blackstone keystones in place of the gilded ones.
    'onyx_brick': ('onyx', {
        'wall': 'quartz_bricks', 'wall_smooth': 'quartz_bricks',
        'trim': 'polished_blackstone_bricks', 'trim_slab': 'polished_blackstone_brick_slab',
        'base': 'blackstone', 'base_stairs': 'blackstone_stairs', 'base_slab': 'blackstone_slab',
        'keystone': 'chiseled_polished_blackstone',
    }),
    # Onyx Grove: more warped. Teal stripped warped stem ribs in place of the
    # quartz pillars, matte calcite in both storeys, dark warped stem posts.
    'onyx_grove': ('onyx', {
        'rib': 'stripped_warped_stem', 'wall_smooth': 'calcite', 'post': 'warped_stem',
    }),
    # Nightstone Moon: silver and black. A rough blackstone plinth under the
    # polished blackstone brick storey, smooth quartz above, fluted quartz
    # pillar ribs, chiseled polished blackstone keystones.
    'nightstone_moon': ('nightstone', {
        'wall_smooth': 'smooth_quartz', 'rib': 'quartz_pillar',
        'keystone': 'chiseled_polished_blackstone',
    }),
    # Nightstone Gilt: gold-flecked. A gilded blackstone plinth under the
    # blackstone brick storey, warm windows and lanterns. (Gilded blackstone
    # as the trim covered every window surround and turned the light upper
    # storey black, so the gold went to the plinth.)
    'nightstone_gilt': ('nightstone', {
        'base': 'gilded_blackstone', 'base_stairs': 'polished_blackstone_stairs',
        'base_slab': 'polished_blackstone_slab',
        'light': 'lantern', 'glass': 'yellow_stained_glass_pane',
    }),
    # Nightstone Dusk: the darker one. A grey-green tuff brick upper storey,
    # a deepslate tile plinth, polished tuff arch heads and warped wart
    # keystones and collar.
    'nightstone_dusk': ('nightstone', {
        'wall_smooth': 'tuff_bricks',
        'trim_stairs': 'polished_tuff_stairs', 'trim_slab': 'tuff_brick_slab',
        'base': 'deepslate_tiles', 'base_stairs': 'deepslate_tile_stairs', 'base_slab': 'deepslate_tile_slab',
        'keystone': 'warped_wart_block', 'gold': 'warped_wart_block',
    }),
}

for _k, (_parent, _changes) in VARIANT_CHANGES.items():
    WARPED_FAMILY[_k] = dict(WARPED_FAMILY[_parent], **_changes)

WARPED_TITLES.update({
    'onyx_gilt': 'Onyx Gilt', 'onyx_brick': 'Onyx Brick', 'onyx_grove': 'Onyx Grove',
    'nightstone_moon': 'Nightstone Moon', 'nightstone_gilt': 'Nightstone Gilt',
    'nightstone_dusk': 'Nightstone Dusk',
})

WARPED_CAPTIONS.update({
    'onyx_gilt': 'The warm Onyx: honey-gold windows and plain lanterns against the black and white',
    'onyx_brick': 'Textured Onyx: quartz brick walls, polished blackstone brick bands, rough blackstone plinth',
    'onyx_grove': 'More warped: teal stripped stem ribs, matte calcite in both storeys',
    'nightstone_moon': 'Silver and black: smooth quartz upper storey, quartz pillar ribs, carved keystones',
    'nightstone_gilt': 'Gold-flecked: a gilded blackstone plinth, warm windows and lanterns',
    'nightstone_dusk': 'Darker: tuff brick upper storey, deepslate tile plinth, warped wart accents',
})

# The Onyx / Nightstone sheet: each family's parent first, then its variants.
ONYX_NIGHTSTONE_GROUPS = [
    ('Onyx: white walls, polished blackstone bands, gilded keystones, gold collar',
     ['onyx', 'onyx_gilt', 'onyx_brick', 'onyx_grove']),
    ('Nightstone: a blackstone ground storey under a light upper storey',
     ['nightstone', 'nightstone_moon', 'nightstone_gilt', 'nightstone_dusk']),
]
