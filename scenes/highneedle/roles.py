"""Highneedle material roles: which block plays which part of a Highneedle build.

Every builder and scene of the style asks for a role (P['wall'], P['roof'],
...), never a block name, so the whole style is re-skinned by editing (or
adding) one table here. Scenes pick the palette with palette(); the default is
DEFAULT.

The style's palette is 'nightstone_moon' (DEFAULT), the user's pick from the
palette studies (palettes.py, palette_study/, warped_study/). 'verdigris', below,
was the WORKING palette before it, picked to fit the user's words; it stays as a
named palette for the comparisons:

- USER: "Quartz is an option for white too. Nether quartz isn't hard to get."
- USER: "We can pivot from purple too or mix in colors. It needs to be a little
  easier to get though, purpur would take a while. Definitely not just grey
  and purple though."
- USER: "It doesn't only need to be quartz. I'd like some variety in textures
  and colors but keep a solid theme."
- USER: the feel is "elvish or even Zelda like".

So: white walls that mix textures (matte calcite fields, seamless smooth quartz
shafts, quartz brick trim, fluted quartz pillar ribs, chiseled quartz keystones,
a polished diorite plinth), pale birch woodwork, teal-green verdigris copper
roofs and spire caps (oxidized cut copper, with weathered cut copper eaves for
a second green), a sparing warm accent (gold collars, lanterns), and greenery
(azaleas, vines, moss). No purpur; no grey + purple. Every entry is a working
choice (ESTIMATE) pending the palette decision. All are survival-easy:
calcite (geodes), diorite, nether quartz, birch, copper (oxidizes by itself,
wax to keep it), a little gold.
"""

PALETTES = {
    'verdigris': {
        # --- white stone: several textures, one colour family
        'wall': 'calcite',                        # main wall fields: matte white, faint grey flecks
        'wall_smooth': 'smooth_quartz',           # round shafts and upper storeys: seamless creamy white
        'trim': 'quartz_bricks',                  # arch surrounds, band courses, gable verges
        'trim_stairs': 'smooth_quartz_stairs',    # arch heads, corbels, flares, buttress caps
        'trim_slab': 'smooth_quartz_slab',        # sills, copings
        'rib': 'quartz_pillar',                   # corner ribs, buttresses, columns (fluted)
        'keystone': 'chiseled_quartz_block',      # keystones, capitals, the altar
        'base': 'polished_diorite',               # plinth course
        'base_stairs': 'polished_diorite_stairs', # plinth steps and the foot of buttresses
        'base_slab': 'polished_diorite_slab',     # thresholds and paving edges
        # --- pale wood
        'post': 'stripped_birch_log',             # timber posts of the half-timbered storeys
        'wood': 'birch_planks',                   # floors, balcony decks, jetty beams
        'wood_stairs': 'birch_stairs',            # stairs, pews, chairs, brackets
        'wood_slab': 'birch_slab',                # balcony decks, shelves, counters
        'fence': 'birch_fence',                   # balcony rails, table legs
        'door': 'pale_oak_door',                  # no birch door in the library: pale oak, near in colour
        'trapdoor': 'pale_oak_trapdoor',          # shutters, table tops, the loft hatch
        # --- verdigris copper roofs
        'roof': 'oxidized_cut_copper',            # roof decks and spire bodies (wax it to keep the green)
        'roof_stairs': 'oxidized_cut_copper_stairs',
        'roof_slab': 'oxidized_cut_copper_slab',
        'eave': 'weathered_cut_copper',           # a second, warmer green at the eaves
        'eave_stairs': 'weathered_cut_copper_stairs',
        'eave_slab': 'weathered_cut_copper_slab',
        'finial': 'end_rod',                      # the white glowing needle on every spire tip
        # --- warm accent, glass and light
        'gold': 'gold_block',                     # spire collars only (sparing)
        'glass': 'light_blue_stained_glass_pane', # house and shop windows: a pale blue that reads against white
        'glass_holy': 'blue_stained_glass_pane',  # chapel lancets
        'glass_warm': 'yellow_stained_glass_pane',       # chapel lancet heads and the rose
        'light': 'lantern',
        'chain': 'chain',                         # lanterns and the bell hang from it
        'candle': 'candle',
        # --- greenery
        'bush': 'flowering_azalea',               # planters and the foot of walls
        'bush_plain': 'azalea',
        'moss': 'moss_block',                     # planter soil, mossy foot of walls
        'vine': 'vine',                           # vines down the walls
        'leaves': 'birch_leaves',
        # --- furnishing
        'bed': 'green_bed',
        'carpet': 'green_carpet',
        'carpet_alt': 'white_carpet',
        'shelf': 'bookshelf',
        'chest': 'chest',
        'barrel': 'barrel',
        'craft': 'crafting_table',
        'stove': 'smoker',
        'pot': 'flower_pot',
        'lectern': 'lectern',
        'bell': 'bell',
        'map_table': 'cartography_table',
        'sign': 'spruce_hanging_sign',            # the only hanging sign in the library
        'ladder': 'ladder',
        # --- setting
        'ground': 'grass_block',
        'path': 'dirt_path',
    },
}

# Nightstone Moon: the chosen palette (USER: "Nightstone Moon", after the palette
# studies in palettes.py). The verdigris table with the stone, wood, roofs and
# lights swapped: a polished blackstone brick ground storey on a rough blackstone
# plinth, a smooth quartz upper storey, quartz brick bands and smooth quartz arches,
# fluted quartz pillar ribs, chiseled polished blackstone keystones, warped wood and
# teal warped roofs, a gold collar under a white end-rod needle, cyan glass and soul
# lanterns. palettes.warped_palette('nightstone_moon') builds the same table (a test
# checks they agree).
PALETTES['nightstone_moon'] = dict(PALETTES['verdigris'], **{
    'base': 'blackstone', 'base_stairs': 'blackstone_stairs', 'base_slab': 'blackstone_slab',
    'wall': 'polished_blackstone_bricks',        # ground storeys, lower shafts: dark
    'wall_smooth': 'smooth_quartz',               # upper storeys, turrets, gables: light
    'trim': 'quartz_bricks', 'trim_stairs': 'smooth_quartz_stairs', 'trim_slab': 'smooth_quartz_slab',
    'rib': 'quartz_pillar', 'keystone': 'chiseled_polished_blackstone',
    'post': 'warped_stem',
    'wood': 'warped_planks', 'wood_stairs': 'warped_stairs', 'wood_slab': 'warped_slab',
    'fence': 'warped_fence', 'door': 'warped_door', 'trapdoor': 'warped_trapdoor',
    'roof': 'warped_planks', 'roof_stairs': 'warped_stairs', 'roof_slab': 'warped_slab',
    'eave': 'warped_planks', 'eave_stairs': 'warped_stairs', 'eave_slab': 'warped_slab',
    'gold': 'gold_block', 'finial': 'end_rod',
    'glass': 'cyan_stained_glass_pane', 'light': 'soul_lantern',
})

DEFAULT = 'nightstone_moon'   # the style's palette (USER); 'verdigris' was the working one before it


def palette(name=DEFAULT):
    """The role -> block dict of one palette (a copy, safe to edit)."""
    return dict(PALETTES[name])
