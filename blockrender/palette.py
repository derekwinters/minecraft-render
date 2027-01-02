"""Block palette: block name -> material (textures, shape, light).

Adding a block is one line at the bottom of this file, e.g.

    block('mossy_stone_bricks', T.mossy_stone_bricks)
    block('blackstone_stairs', T.blackstone, shape='stairs')
    block('glowstone', T.glowstone, emissive=1.0, glow=(255, 210, 120))

`tex` is either a texture generator (used on every face) or a dict with any of
the keys 'all', 'top', 'bottom', 'side' (plus shape-specific keys such as
'lower'/'upper' for doors and 'flame' for light sources). Values are
generator functions returning a 16x16 RGBA uint8 array (see textures.py) and
are evaluated lazily, once.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import textures as T


@dataclass
class Material:
    name: str
    tex: dict
    shape: str = 'full'
    emissive: float = 0.0          # glow strength of the block's own faces
    glow: tuple = (255, 170, 80)   # glow colour
    translucent: bool = False      # blended after opaque geometry (glass)
    opaque: bool = True            # hides neighbouring faces when full
    outline: bool = True
    _cache: dict = field(default_factory=dict, repr=False)

    def texture(self, key):
        """Texture array for a face key with sensible fallbacks."""
        if key in self._cache:
            return self._cache[key]
        order = {
            '+y': ['top', 'all', 'side'], '-y': ['bottom', 'top', 'all', 'side'],
        }.get(key, [key, 'side', 'all'])
        for k in order:
            if k in self.tex:
                arr = self.tex[k]()
                self._cache[key] = arr
                return arr
        raise KeyError(f'{self.name}: no texture for {key!r}')

    @property
    def full(self):
        return self.shape in ('full', 'lava')


PALETTE: dict[str, Material] = {}


def block(name, tex, shape='full', **kw):
    """Register a block. `tex` is a generator function or a dict of them."""
    if callable(tex):
        tex = {'all': tex}
    PALETTE[name] = Material(name, dict(tex), shape, **kw)
    return PALETTE[name]


def material(name) -> Material:
    try:
        return PALETTE[name]
    except KeyError:
        raise KeyError(f'unknown block {name!r}; add it with block(...) in palette.py') from None


def lower(f):
    return lambda: f('lower')


def upper(f):
    return lambda: f('upper')


FIRE = (255, 176, 84)
LAVA = (255, 120, 30)

# --------------------------------------------------------------- deepslate
block('deepslate_bricks', T.deepslate_bricks)
block('cracked_deepslate_bricks', T.cracked_deepslate_bricks)
block('deepslate_tiles', T.deepslate_tiles)
block('polished_deepslate', T.polished_deepslate)
block('chiseled_deepslate', T.chiseled_deepslate)
block('cobbled_deepslate', T.cobbled_deepslate)
block('deepslate_brick_stairs', T.deepslate_bricks, shape='stairs')
block('deepslate_tile_stairs', T.deepslate_tiles, shape='stairs')
block('polished_deepslate_stairs', T.polished_deepslate, shape='stairs')
block('deepslate_brick_slab', T.deepslate_bricks, shape='slab')
block('deepslate_tile_slab', T.deepslate_tiles, shape='slab')
block('polished_deepslate_slab', T.polished_deepslate, shape='slab')
block('deepslate_brick_wall', T.deepslate_bricks, shape='wall')
block('cobbled_deepslate_wall', T.cobbled_deepslate, shape='wall')
block('deepslate_tile_wall', T.deepslate_tiles, shape='wall')

# --------------------------------------------------------------- tuff
block('tuff_bricks', T.tuff_bricks)
block('chiseled_tuff', {'side': T.chiseled_tuff, 'top': T.polished_tuff})
block('polished_tuff', T.polished_tuff)
block('tuff_brick_stairs', T.tuff_bricks, shape='stairs')
block('tuff_brick_slab', T.tuff_bricks, shape='slab')
block('tuff_brick_wall', T.tuff_bricks, shape='wall')

# --------------------------------------------------------------- wood / metal
block('dark_oak_planks', T.dark_oak_planks)
block('spruce_planks', T.spruce_planks)
block('dark_oak_slab', T.dark_oak_planks, shape='slab')
block('iron_door', {'lower': lower(T.iron_door), 'upper': upper(T.iron_door),
                    'side': lower(T.iron_door)}, shape='door', opaque=False)
block('dark_oak_door', {'lower': lower(T.dark_oak_door), 'upper': upper(T.dark_oak_door),
                        'side': T.dark_oak_planks}, shape='door', opaque=False)
block('oak_door', {'lower': lower(T.oak_door), 'upper': upper(T.oak_door), 'side': T.oak_planks}, shape='door', opaque=False)
block('spruce_door', {'lower': lower(T.spruce_door), 'upper': upper(T.spruce_door), 'side': T.spruce_planks}, shape='door', opaque=False)
block('pale_oak_door', {'lower': lower(T.pale_oak_door), 'upper': upper(T.pale_oak_door), 'side': lower(T.pale_oak_door)}, shape='door', opaque=False)

# --------------------------------------------------------------- gold
block('gold_block', T.gold_block)
block('raw_gold_block', T.raw_gold_block)
block('iron_block', T.iron_block)
block('gilded_blackstone', T.gilded_blackstone)

# --------------------------------------------------------------- fluid / light
block('lava', T.lava, shape='lava', emissive=0.55, glow=LAVA)
block('candle', {'all': T.candle, 'bracket': T.iron_dark, 'flame': T.flame},
      shape='candle', opaque=False, emissive=2.6, glow=FIRE)
block('torch', {'all': T.stick, 'flame': T.flame}, shape='torch', opaque=False,
      emissive=2.2, glow=FIRE)
block('lantern', {'all': T.lantern_body, 'cap': T.iron_dark}, shape='lantern',
      opaque=False, emissive=1.2, glow=FIRE)
block('campfire', {'all': T.campfire_bark, 'log': T.campfire_log, 'ember': T.campfire_ember,
                   'fire': T.campfire_fire, 'smoke': T.smoke}, shape='campfire',
      opaque=False, emissive=1.6, glow=FIRE)
block('soul_campfire', {'all': T.campfire_bark, 'log': T.soul_campfire_log, 'ember': T.soul_campfire_ember,
                        'fire': T.soul_campfire_fire, 'smoke': T.smoke}, shape='campfire',
      opaque=False, emissive=1.6, glow=(120, 220, 230))

# --------------------------------------------------------------- other
block('glass', T.glass, translucent=True, opaque=False, outline=False)
block('glass_pane', T.glass, shape='pane', translucent=True, opaque=False, outline=False)
block('iron_bars', T.iron_bars, shape='pane', opaque=False, outline=False)
block('grass_block', {'top': T.grass_top, 'side': T.grass_side, 'bottom': T.dirt})
block('dirt', T.dirt)
block('snow_block', T.snow)
block('stone_bricks', T.stone_bricks)
block('copper_block', T.copper_block)
block('shroomlight', T.shroomlight, emissive=0.6, glow=FIRE)
block('beacon', T.beacon, emissive=0.5, glow=(170, 235, 255))
block('sea_lantern', T.sea_lantern, emissive=0.55, glow=(200, 235, 240))

# --------------------------------------------------------------- blackstone / basalt / misc
block('blackstone', {'side': T.blackstone, 'top': T.blackstone_top})
block('polished_blackstone', T.polished_blackstone)
block('polished_blackstone_bricks', T.polished_blackstone_bricks)
block('cracked_polished_blackstone_bricks', T.cracked_polished_blackstone_bricks)
block('polished_basalt', {'side': T.polished_basalt_side, 'top': T.polished_basalt_top})
block('weathered_cut_copper', T.weathered_cut_copper)
block('copper_grate', T.copper_grate, opaque=False)
block('magma_block', T.magma_block, emissive=0.35, glow=LAVA)

# --------------------------------------------------------------- extra stair variants
block('polished_blackstone_brick_stairs', T.polished_blackstone_bricks, shape='stairs')
block('polished_blackstone_stairs', T.polished_blackstone, shape='stairs')
block('polished_blackstone_brick_wall', T.polished_blackstone_bricks, shape='wall')
block('polished_tuff_stairs', T.polished_tuff, shape='stairs')
block('cobbled_deepslate_stairs', T.cobbled_deepslate, shape='stairs')
block('blackstone_stairs', T.blackstone, shape='stairs')

# full block -> matching stair block (used by role-based palettes)
STAIRS_FOR = {
    'deepslate_bricks': 'deepslate_brick_stairs',
    'deepslate_tiles': 'deepslate_tile_stairs',
    'polished_deepslate': 'polished_deepslate_stairs',
    'cobbled_deepslate': 'cobbled_deepslate_stairs',
    'tuff_bricks': 'tuff_brick_stairs',
    'polished_tuff': 'polished_tuff_stairs',
    'polished_blackstone_bricks': 'polished_blackstone_brick_stairs',
    'polished_blackstone': 'polished_blackstone_stairs',
    'blackstone': 'blackstone_stairs',
}


def stairs_for(name):
    """Stair block matching a full block (or the name itself if already stairs)."""
    if material(name).shape == 'stairs':
        return name
    try:
        return STAIRS_FOR[name]
    except KeyError:
        raise KeyError(f'no stair variant registered for {name!r}; add one to STAIRS_FOR') from None

# full block -> its cracked variant (role palettes with a cracked ratio)
CRACKED_FOR = {
    'deepslate_bricks': 'cracked_deepslate_bricks',
    'polished_blackstone_bricks': 'cracked_polished_blackstone_bricks',
}


def cracked_for(name):
    return CRACKED_FOR.get(name)

# --------------------------------------------------------------- diorite / granite
block('polished_diorite', T.polished_diorite)
block('polished_granite', T.polished_granite)
block('polished_diorite_stairs', T.polished_diorite, shape='stairs')
block('polished_granite_stairs', T.polished_granite, shape='stairs')
STAIRS_FOR.update({'polished_diorite': 'polished_diorite_stairs',
                   'polished_granite': 'polished_granite_stairs'})

# natural deepslate (no stair variant in vanilla)
block('deepslate', {'side': T.deepslate_side, 'top': T.deepslate_top})

# --------------------------------------------------------------- overworld basics
block('oak_planks', T.oak_planks)
block('oak_stairs', T.oak_planks, shape='stairs')
block('oak_slab', T.oak_planks, shape='slab')
block('oak_fence', T.oak_planks, shape='fence', opaque=False)
block('spruce_stairs', T.spruce_planks, shape='stairs')
block('spruce_slab', T.spruce_planks, shape='slab')
block('spruce_fence', T.spruce_planks, shape='fence', opaque=False)
block('dark_oak_stairs', T.dark_oak_planks, shape='stairs')
block('oak_log', {'side': T.oak_log_side, 'top': T.oak_log_top})
block('spruce_log', {'side': T.spruce_log_side, 'top': T.spruce_log_top})
block('cobblestone', T.cobblestone)
block('cobblestone_stairs', T.cobblestone, shape='stairs')
block('cobblestone_slab', T.cobblestone, shape='slab')
block('cobblestone_wall', T.cobblestone, shape='wall')
block('stone', T.stone)
block('stone_stairs', T.stone, shape='stairs')
block('stone_brick_stairs', T.stone_bricks, shape='stairs')
block('stone_brick_slab', T.stone_bricks, shape='slab')
block('stone_brick_wall', T.stone_bricks, shape='wall')
block('water', T.water, outline=False)
block('oak_leaves', T.oak_leaves)
block('cherry_leaves', T.cherry_leaves)
block('gravel', T.gravel)
block('dirt_path', {'top': T.dirt_path_top, 'side': T.dirt})
block('farmland', {'top': T.farmland_top, 'side': T.dirt})
block('wheat', T.wheat, shape='cross', opaque=False, outline=False)
block('sunflower', T.sunflower, shape='cross', opaque=False, outline=False)
block('hay_block', {'side': T.hay_side, 'top': T.hay_top})
block('white_wool', T.white_wool)
block('red_terracotta', T.red_terracotta)
block('red_terracotta_stairs', T.red_terracotta, shape='stairs')
block('light_blue_terracotta', T.light_blue_terracotta)
STAIRS_FOR.update({'oak_planks': 'oak_stairs', 'spruce_planks': 'spruce_stairs',
                   'dark_oak_planks': 'dark_oak_stairs', 'cobblestone': 'cobblestone_stairs',
                   'stone': 'stone_stairs', 'stone_bricks': 'stone_brick_stairs',
                   'red_terracotta': 'red_terracotta_stairs'})

# --------------------------------------------------------------- stone-brick variants / andesite / calcite
block('cracked_stone_bricks', T.cracked_stone_bricks)
block('mossy_stone_bricks', T.mossy_stone_bricks)
block('mossy_stone_brick_slab', T.mossy_stone_bricks, shape='slab')
block('mossy_cobblestone', T.mossy_cobblestone)
block('andesite', T.andesite)
block('andesite_slab', T.andesite, shape='slab')
block('polished_andesite', T.polished_andesite)
block('calcite', T.calcite)
block('polished_andesite_stairs', T.polished_andesite, shape='stairs')
block('polished_andesite_slab', T.polished_andesite, shape='slab')
block('andesite_wall', T.andesite, shape='wall')
STAIRS_FOR.update({'polished_andesite': 'polished_andesite_stairs'})
CRACKED_FOR.update({'stone_bricks': 'cracked_stone_bricks'})

# --------------------------------------------------------------- clay / mud bricks, cut stone
block('bricks', T.red_bricks)
block('brick_stairs', T.red_bricks, shape='stairs')
block('brick_slab', T.red_bricks, shape='slab')
block('brick_wall', T.red_bricks, shape='wall')
block('mud_bricks', T.mud_bricks)
block('mud_brick_stairs', T.mud_bricks, shape='stairs')
block('mud_brick_slab', T.mud_bricks, shape='slab')
block('packed_mud', T.packed_mud)
block('chiseled_stone_bricks', T.chiseled_stone_bricks)
block('smooth_stone', T.smooth_stone)
block('smooth_stone_slab', {'all': T.smooth_stone, 'side': T.smooth_stone_slab_side}, shape='slab')
block('polished_diorite_slab', T.polished_diorite, shape='slab')
block('polished_deepslate_wall', T.polished_deepslate, shape='wall')
STAIRS_FOR.update({'bricks': 'brick_stairs', 'mud_bricks': 'mud_brick_stairs'})

# --------------------------------------------------------------- interiors / furniture
block('dark_oak_log', {'side': T.dark_oak_log_side, 'top': T.dark_oak_log_top})
block('red_wool', T.red_wool)
block('blue_wool', T.blue_wool)
block('red_carpet', T.red_wool, shape='carpet', opaque=False)
block('blue_carpet', T.blue_wool, shape='carpet', opaque=False)
block('red_bed', {'all': T.red_wool, 'frame': T.oak_planks, 'pillow': T.white_wool},
      shape='bed', opaque=False)
block('blue_bed', {'all': T.blue_wool, 'frame': T.spruce_planks, 'pillow': T.white_wool},
      shape='bed', opaque=False)
block('white_bed', {'all': T.white_wool, 'frame': T.oak_planks, 'pillow': T.white_wool}, shape='bed', opaque=False)
block('green_bed', {'all': T.green_wool, 'frame': T.spruce_planks, 'pillow': T.white_wool}, shape='bed', opaque=False)
block('chest', {'side': T.chest_side, 'front': T.chest_front, 'top': T.chest_top},
      shape='chest', opaque=False)
block('bookshelf', {'side': T.bookshelf, 'top': T.oak_planks})
block('crafting_table', {'side': T.crafting_table_side, 'top': T.crafting_table_top,
                         'bottom': T.oak_planks})
block('spruce_trapdoor', T.spruce_trapdoor, shape='trapdoor', opaque=False)
block('armor_stand', {'all': T.iron_armour, 'stand': T.oak_planks}, shape='armor_stand',
      opaque=False)

# --------------------------------------------------------------- concrete (flat colours, for plans and markers)
for _c in ('white', 'yellow', 'orange', 'lime', 'light_blue', 'magenta', 'red'):
    block(f'{_c}_concrete', getattr(T, f'{_c}_concrete'))

# --------------------------------------------------------------- banners / storage
block('red_banner', {'upper': upper(T.red_banner), 'lower': lower(T.red_banner),
                     'bar': T.log_side}, shape='banner', opaque=False)
block('blue_banner', {'upper': upper(T.blue_banner), 'lower': lower(T.blue_banner),
                      'bar': T.log_side}, shape='banner', opaque=False)
block('black_banner', {'upper': upper(T.black_banner), 'lower': lower(T.black_banner),
                       'bar': T.log_side}, shape='banner', opaque=False)

# --------------------------------------------------------------- working blocks (job sites)
block('smoker', {'side': T.smoker_side, 'front': T.smoker_front, 'front_lit': T.smoker_front_lit,
                 'top': T.smoker_top}, shape='oriented', emissive=0.3, glow=FIRE)
block('dispenser', {'all': T.cobblestone, 'front': T.dispenser_front}, shape='oriented')
block('loom', {'side': T.loom_side, 'front': T.loom_front, 'top': T.loom_top}, shape='oriented')
block('cartography_table', {'side': T.cartography_side, 'top': T.cartography_top,
                            'bottom': T.dark_oak_planks})
block('smithing_table', {'side': T.smithing_side, 'top': T.smithing_top,
                         'bottom': T.dark_oak_planks})
block('fletching_table', {'side': T.fletching_side, 'top': T.fletching_top})
block('hopper', {'all': T.hopper_iron, 'top': T.hopper_inside}, shape='hopper', opaque=False)
block('brewing_stand', {'base': T.brewing_base, 'rod': T.blaze_rod, 'bottle': T.potion_bottle},
      shape='brewing_stand', opaque=False)
block('cauldron', {'side': T.cauldron_side, 'inner': T.cauldron_inner, 'water': T.water,
                   'potion': T.potion_liquid}, shape='cauldron', opaque=False)
block('anvil', T.anvil_iron, shape='anvil', opaque=False)
block('grindstone', {'wheel': T.grindstone_wheel, 'leg': T.dark_oak_planks}, shape='grindstone',
      opaque=False)
block('ender_chest', {'side': T.ender_side, 'front': T.ender_front, 'top': T.ender_side},
      shape='chest', opaque=False)
block('purple_shulker_box', {'side': T.shulker_purple_side, 'top': T.shulker_purple_top})
block('soul_sand', T.soul_sand)
block('packed_ice', T.packed_ice)
block('blue_ice', T.blue_ice)
block('nether_wart_block', T.nether_wart_block)
block('nether_wart', T.nether_wart, shape='cross', opaque=False, outline=False)
block('item_frame', dict({'frame': T.frame_wood, 'map': T.filled_map},
                         **{'item:' + n: (lambda n=n: T.icon(n)) for n in T.ICONS}),
      shape='item_frame', opaque=False)
block('cake', {'top': T.cake_top, 'side': T.cake_side, 'bottom': T.cake_side}, shape='cake',
      opaque=False)
block('yellow_wool', T.yellow_wool)
block('green_wool', T.green_wool)
block('purple_wool', T.purple_wool)
block('black_wool', T.black_wool)
block('white_carpet', T.white_wool, shape='carpet', opaque=False)
block('purple_carpet', T.purple_wool, shape='carpet', opaque=False)
block('green_carpet', T.green_wool, shape='carpet', opaque=False)
block('yellow_carpet', T.yellow_wool, shape='carpet', opaque=False)
block('barrel', {'side': T.barrel_side, 'top': T.barrel_top})
block('lever', {'base': T.cobblestone, 'handle': T.stick}, shape='lever', opaque=False)
block('chain', T.iron_dark, shape='chain', opaque=False)
block('rail', T.rail, shape='rail', opaque=False, outline=False)
block('minecart', {'all': T.minecart_body, 'wheel': T.minecart_wheel}, shape='minecart', opaque=False)
block('chest_minecart', {'all': T.minecart_body, 'wheel': T.minecart_wheel, 'chest': T.chest_side},
      shape='minecart', opaque=False)
block('iron_ore', T.iron_ore)
block('coal_ore', T.coal_ore)

# --------------------------------------------------------------- enchanting room / bell tower
block('purple_stained_glass', T.purple_glass, translucent=True, opaque=False, outline=False)
block('purple_stained_glass_pane', T.purple_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('tinted_glass', T.tinted_glass, translucent=True, opaque=False, outline=False)
block('yellow_stained_glass', T.yellow_glass, translucent=True, opaque=False, outline=False)
block('yellow_stained_glass_pane', T.yellow_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('red_stained_glass', T.red_glass, translucent=True, opaque=False, outline=False)
block('red_stained_glass_pane', T.red_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('orange_stained_glass', T.orange_glass, translucent=True, opaque=False, outline=False)
block('orange_stained_glass_pane', T.orange_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('green_stained_glass', T.green_glass, translucent=True, opaque=False, outline=False)
block('green_stained_glass_pane', T.green_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('blue_stained_glass', T.blue_glass, translucent=True, opaque=False, outline=False)
block('blue_stained_glass_pane', T.blue_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('light_blue_stained_glass', T.light_blue_glass, translucent=True, opaque=False, outline=False)
block('light_blue_stained_glass_pane', T.light_blue_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('magenta_stained_glass', T.magenta_glass, translucent=True, opaque=False, outline=False)
block('magenta_stained_glass_pane', T.magenta_glass, shape='pane', translucent=True,
      opaque=False, outline=False)
block('amethyst_block', T.amethyst_block)
block('amethyst_cluster', T.amethyst_cluster, shape='cross', opaque=False, outline=False,
      emissive=0.35, glow=(190, 120, 255))
block('obsidian', T.obsidian)
block('enchanting_table', {'top': T.enchanting_table_top, 'side': T.enchanting_table_side,
                           'bottom': T.obsidian, 'book': T.enchanting_book},
      shape='enchanting_table', opaque=False)
block('bell', {'all': T.bell, 'beam': T.dark_oak_log_side}, shape='bell', opaque=False)
block('lectern', {'side': T.dark_oak_planks, 'top': T.lectern_top}, shape='lectern',
      opaque=False)
# --------------------------------------------------------------- farm: crops, flowers, produce
block('carrots', T.carrots, shape='crop', opaque=False, outline=False)
block('potatoes', T.potatoes, shape='crop', opaque=False, outline=False)
block('beetroots', T.beetroots, shape='crop', opaque=False, outline=False)
block('pumpkin_stem', T.pumpkin_stem, shape='cross', opaque=False, outline=False)
block('poppy', T.poppy, shape='cross', opaque=False, outline=False)
block('dandelion', T.dandelion, shape='cross', opaque=False, outline=False)
block('cornflower', T.cornflower, shape='cross', opaque=False, outline=False)
block('pumpkin', {'side': T.pumpkin_side, 'top': T.pumpkin_top})
block('carved_pumpkin', {'side': T.pumpkin_side, 'top': T.pumpkin_top, 'front': T.carved_pumpkin_face},
      shape='oriented')
block('scaffolding', {'side': T.scaffolding_side, 'top': T.scaffolding_top}, opaque=False)
block('melon', {'side': T.melon_side, 'top': T.melon_top})
block('mud', T.mud)
block('red_tulip', T.red_tulip, shape='cross', opaque=False, outline=False)
block('orange_tulip', T.orange_tulip, shape='cross', opaque=False, outline=False)
block('pink_tulip', T.pink_tulip, shape='cross', opaque=False, outline=False)
block('white_tulip', T.white_tulip, shape='cross', opaque=False, outline=False)
block('allium', T.allium, shape='cross', opaque=False, outline=False)
block('oxeye_daisy', T.oxeye_daisy, shape='cross', opaque=False, outline=False)
block('lily_of_the_valley', T.lily_of_the_valley, shape='cross', opaque=False, outline=False)
block('azure_bluet', T.azure_bluet, shape='cross', opaque=False, outline=False)
block('blue_orchid', T.blue_orchid, shape='cross', opaque=False, outline=False)

# --------------------------------------------------------------- farm: utility blocks
block('composter', {'all': T.composter_side, 'fill': T.compost}, shape='composter', opaque=False)
block('beehive', {'side': T.beehive_side, 'front': T.beehive_front, 'top': T.beehive_top},
      shape='front')
block('oak_fence_gate', T.oak_planks, shape='fence_gate', opaque=False)
block('spruce_fence_gate', T.spruce_planks, shape='fence_gate', opaque=False)
block('oak_trapdoor', T.oak_trapdoor, shape='trapdoor', opaque=False)
block('dark_oak_trapdoor', T.dark_oak_trapdoor, shape='trapdoor', opaque=False)
block('pale_oak_trapdoor', T.pale_oak_trapdoor, shape='trapdoor', opaque=False)
block('weathered_copper_trapdoor', T.weathered_copper_trapdoor, shape='trapdoor', opaque=False)
block('waxed_weathered_copper_trapdoor', T.weathered_copper_trapdoor, shape='trapdoor',
      opaque=False)                                         # waxed: keeps its colour
block('oxidized_copper_trapdoor', T.oxidized_copper_trapdoor, shape='trapdoor', opaque=False)
block('waxed_oxidized_copper_trapdoor', T.oxidized_copper_trapdoor, shape='trapdoor',
      opaque=False)
block('water_cauldron', {'side': T.cauldron_side, 'inner': T.cauldron_inner, 'water': T.water},
      shape='cauldron', opaque=False)                       # full by default
block('ladder', T.ladder, shape='ladder', opaque=False, outline=False)
block('bee_nest', {'side': T.bee_nest_side, 'front': T.bee_nest_front, 'top': T.bee_nest_top},
      shape='front')
block('honey_block', T.honey_block, translucent=True, opaque=False)
block('honeycomb_block', T.honeycomb_block)

# --------------------------------------------------------------- farm animals (block figures)
block('cow', {'body': T.cow_coat, 'head': T.cow_coat, 'face': T.cow_face, 'leg': T.cow_coat,
              'horn': T.calcite}, shape='animal', opaque=False)
block('sheep', {'body': T.sheep_wool, 'head': T.sheep_face, 'leg': T.sheep_face},
      shape='animal', opaque=False)
block('pig', {'body': T.pig_skin, 'head': T.pig_skin, 'face': T.pig_snout, 'leg': T.pig_skin},
      shape='animal', opaque=False)
block('chicken', {'body': T.chicken_feathers, 'head': T.chicken_feathers, 'face': T.beak,
                  'horn': T.wattle, 'leg': T.beak}, shape='animal', opaque=False)
block('horse', {'body': T.horse_coat, 'head': T.horse_coat, 'face': T.horse_mane,
                'leg': T.horse_coat}, shape='animal', opaque=False)
block('black_sheep', {'body': T.black_wool_coat, 'head': T.horse_mane, 'leg': T.horse_mane}, shape='animal', opaque=False)
block('bee', {'body': T.bee_body, 'face': T.horse_mane, 'wing': T.bee_wing},
      shape='animal', opaque=False)

# --------------------------------------------------------------- forestry: logs, leaves, saplings
block('birch_log', {'side': T.birch_log_side, 'top': T.birch_log_top})
block('jungle_log', {'side': T.jungle_log_side, 'top': T.jungle_log_top})
block('cherry_log', {'side': T.cherry_log_side, 'top': T.cherry_log_top})
block('stripped_oak_log', {'side': T.stripped_oak_log_side, 'top': T.stripped_oak_log_top})
block('stripped_spruce_log', {'side': T.stripped_spruce_log_side, 'top': T.stripped_spruce_log_top})
block('birch_leaves', T.birch_leaves)
block('spruce_leaves', T.spruce_leaves)
block('dark_oak_leaves', T.dark_oak_leaves)
block('jungle_leaves', T.jungle_leaves)
block('oak_sapling', T.oak_sapling, shape='cross', opaque=False, outline=False)
block('birch_sapling', T.birch_sapling, shape='cross', opaque=False, outline=False)
block('spruce_sapling', T.spruce_sapling, shape='cross', opaque=False, outline=False)
block('dark_oak_sapling', T.dark_oak_sapling, shape='cross', opaque=False, outline=False)
block('jungle_sapling', T.jungle_sapling, shape='cross', opaque=False, outline=False)
block('cherry_sapling', T.cherry_sapling, shape='cross', opaque=False, outline=False)
block('podzol', {'top': T.podzol_top, 'side': T.podzol_side, 'bottom': T.dirt})
block('coarse_dirt', T.coarse_dirt)
block('log_pile', {'side': T.log_pile_side, 'top': T.log_pile_side, 'end': T.log_pile_end},
      shape='log_pile')
block('chopping_block', {'side': T.oak_log_side, 'top': T.oak_log_top, 'handle': T.oak_planks,
                         'head': T.iron_axe_head}, shape='chopping_block', opaque=False)
block('flower_pot', T.flower_pot, shape='pot', opaque=False)

block('diorite', T.diorite)
block('diorite_wall', T.diorite, shape='wall')
block('potion_bottles', {'a': T.potion_red, 'b': T.potion_blue, 'c': T.potion_green,
                         'neck': T.candle}, shape='bottles', opaque=False)
block('sand', T.sand)
block('sugar_cane', T.sugar_cane, shape='cross', opaque=False, outline=False)
block('bed', {'all': T.red_wool, 'frame': T.oak_planks, 'pillow': T.white_wool},
      shape='bed', opaque=False)                  # plain red bed (same as red_bed)

block('stonecutter', {'side': T.stonecutter_side, 'top': T.stonecutter_top,
                      'bottom': T.furnace_top, 'blade': T.saw_blade}, shape='stonecutter',
      opaque=False)
block('crying_obsidian', T.crying_obsidian, emissive=0.15, glow=(170, 80, 255))
block('nether_portal', T.nether_portal, shape='portal', opaque=False, emissive=0.35,
      glow=(170, 80, 255))
block('waxed_cut_copper_stairs', T.cut_copper, shape='stairs')
block('cherry_stairs', T.cherry_planks, shape='stairs')
block('sulfur_brick_stairs', T.sulfur_bricks, shape='stairs')
block('prismarine_brick_stairs', T.prismarine_bricks, shape='stairs')
block('lime_concrete_stairs', T.lime_concrete, shape='stairs')
block('red_nether_brick_stairs', T.red_nether_bricks, shape='stairs')
block('purple_concrete_stairs', T.purple_concrete, shape='stairs')
block('copper_chest', {'side': T.copper_chest_side, 'front': T.copper_chest_front,
                       'top': T.copper_chest_top}, shape='chest', opaque=False)
block('copper_golem', {'all': T.copper_golem_body, 'face': T.copper_golem_face},
      shape='copper_golem', opaque=False)
block('furnace', {'side': T.furnace_side, 'top': T.furnace_top, 'front': T.furnace_front,
                  'front_lit': T.furnace_front_lit}, shape='oriented', emissive=0.3, glow=FIRE)
block('blast_furnace', {'side': T.blast_furnace_side, 'top': T.blast_furnace_top,
                        'front': T.blast_furnace_front, 'front_lit': T.blast_furnace_front_lit},
      shape='oriented', emissive=0.3, glow=FIRE)
block('stone_button', T.stone, shape='button', opaque=False)
block('polished_blackstone_button', T.polished_blackstone, shape='button', opaque=False)

block('dripstone_block', T.dripstone_block)
block('pointed_dripstone', T.pointed_dripstone, shape='dripstone', opaque=False)
block('lava_cauldron', {'side': T.cauldron_side, 'top': T.cauldron_top,
                        'inner': T.cauldron_inner, 'fill': T.lava},
      shape='cauldron', opaque=False, emissive=0.5, glow=LAVA)

# food-farm plants (cross sprites; cactus and cocoa have their own shapes)
block('cactus', {'side': T.cactus_side, 'top': T.cactus_top}, shape='cactus')
block('bamboo', T.bamboo, shape='cross', opaque=False, outline=False)
block('torchflower', T.torchflower, shape='cross', opaque=False, outline=False)
block('pitcher_plant', T.pitcher_plant, shape='cross', opaque=False, outline=False)
block('sweet_berry_bush', T.sweet_berry_bush, shape='cross', opaque=False, outline=False)
block('red_mushroom', T.red_mushroom, shape='cross', opaque=False, outline=False)
block('brown_mushroom', T.brown_mushroom, shape='cross', opaque=False, outline=False)
block('melon_stem', T.melon_stem, shape='cross', opaque=False, outline=False)
block('cocoa', T.cocoa, shape='cocoa', opaque=False)


# --------------------------------------------------------------- more woods
block('acacia_log', {'side': T.acacia_log_side, 'top': T.acacia_log_top})
for _w in ('dark_oak', 'birch', 'jungle', 'acacia'):
    block(f'stripped_{_w}_log', {'side': getattr(T, f'stripped_{_w}_log_side'),
                                 'top': getattr(T, f'stripped_{_w}_log_top')})
for _w in ('birch', 'jungle', 'acacia'):
    block(f'{_w}_planks', getattr(T, f'{_w}_planks'))
block('cherry_planks', T.cherry_planks)
block('birch_slab', T.birch_planks, shape='slab')
block('birch_fence', T.birch_planks, shape='fence', opaque=False)
block('acacia_stairs', T.acacia_planks, shape='stairs')
block('acacia_slab', T.acacia_planks, shape='slab')
block('acacia_fence', T.acacia_planks, shape='fence', opaque=False)
block('mangrove_planks', T.mangrove_planks)
block('mangrove_stairs', T.mangrove_planks, shape='stairs')
block('mangrove_slab', T.mangrove_planks, shape='slab')
STAIRS_FOR.update({'mangrove_planks': 'mangrove_stairs'})
block('pale_oak_planks', T.pale_oak_planks)
block('pale_oak_stairs', T.pale_oak_planks, shape='stairs')
block('pale_oak_slab', T.pale_oak_planks, shape='slab')
block('pale_oak_fence', T.pale_oak_planks, shape='fence', opaque=False)
block('pale_oak_fence_gate', T.pale_oak_planks, shape='fence_gate', opaque=False)
block('pale_oak_log', {'side': T.pale_oak_log_side, 'top': T.pale_oak_log_top})
block('stripped_pale_oak_log', {'side': T.stripped_pale_oak_log_side,
                                'top': T.stripped_pale_oak_log_top})
STAIRS_FOR.update({'pale_oak_planks': 'pale_oak_stairs'})

# --------------------------------------------------------------- more forestry (acacia, mangrove, pale oak, poplar)
block('acacia_leaves', T.acacia_leaves)
block('acacia_sapling', T.acacia_sapling, shape='cross', opaque=False, outline=False)
block('mangrove_log', {'side': T.mangrove_log_side, 'top': T.mangrove_log_top})
block('mangrove_leaves', T.mangrove_leaves)
block('mangrove_roots', T.mangrove_roots)
block('mangrove_propagule', T.mangrove_propagule, shape='cross', opaque=False, outline=False)
block('pale_oak_leaves', T.pale_oak_leaves)
block('pale_oak_sapling', T.pale_oak_sapling, shape='cross', opaque=False, outline=False)
block('pale_moss_block', T.pale_moss_block)
block('poplar_log', {'side': T.poplar_log_side, 'top': T.poplar_log_top})   # Minecraft 26.3 / Bedrock 26.50
for _c in ('red', 'orange', 'yellow'):
    block(f'poplar_leaves_{_c}', getattr(T, f'poplar_leaves_{_c}'))   # exported as <colour>_poplar_leaves
block('poplar_sapling', T.poplar_sapling, shape='cross', opaque=False, outline=False)

# --------------------------------------------------------------- nether materials
block('netherrack', T.netherrack)
block('nether_bricks', T.nether_bricks)
block('quartz_block', {'side': T.quartz_block_side, 'top': T.quartz_block_top})
block('ancient_debris', {'side': T.ancient_debris_side, 'top': T.ancient_debris_top})
block('netherite_block', T.netherite_block)
block('glowstone', T.glowstone, emissive=0.5, glow=(255, 210, 120))
block('soul_lantern', {'all': T.soul_lantern_body, 'cap': T.iron_dark}, shape='lantern',
      opaque=False, emissive=0.9, glow=(120, 220, 230))
block('spruce_hanging_sign', {'all': T.spruce_planks, 'chain': T.iron_dark}, shape='hanging_sign',
      opaque=False)
block('spruce_wall_sign', {'all': T.spruce_sign_board}, shape='wall_sign', opaque=False)
block('oak_wall_sign', {'all': T.oak_sign_board}, shape='wall_sign', opaque=False)
block('cobweb', T.cobweb, shape='cross', opaque=False, outline=False)
block('hanging_roots', T.hanging_roots, shape='cross', opaque=False, outline=False)

# --------------------------------------------------------------- treasury
block('diamond_block', T.diamond_block)
block('emerald_block', T.emerald_block)
block('villager', {'body': T.villager_robe, 'head': T.villager_face, 'face': T.villager_face,
                   'leg': T.villager_robe}, shape='animal', opaque=False)

# --------------------------------------------------------------- tall flowers and azaleas
# 2-tall flowers: put the lower half, then the same name with half='upper' on top
# (the 'upper' texture draws the blossoms; states.py exports both halves)
block('lilac', {'all': T.lilac_lower, 'upper': T.lilac_upper}, shape='cross', opaque=False,
      outline=False)
block('peony', {'all': T.peony_lower, 'upper': T.peony_upper}, shape='cross', opaque=False,
      outline=False)
block('rose_bush', {'all': T.rose_bush_lower, 'upper': T.rose_bush_upper}, shape='cross',
      opaque=False, outline=False)
block('azalea', {'side': T.azalea_side, 'top': T.azalea_top, 'bottom': T.dirt}, opaque=False)
block('flowering_azalea', {'side': T.flowering_azalea_side, 'top': T.flowering_azalea_top,
                           'bottom': T.dirt}, opaque=False)

# --------------------------------------------------------------- the 16 dye colours
# Every colour's wool, carpet, concrete, terracotta, glazed terracotta, stained glass
# (and pane), bed, banner and a sheep figure (white = 'sheep', black = 'black_sheep').
# Blocks registered above keep their own textures.
def _dye_block(name, tex, **kw):
    if name not in PALETTE:
        block(name, tex, **kw)


for _c in T.DYE_COLOURS:
    _w = getattr(T, f'{_c}_wool')
    _g = getattr(T, f'{_c}_glass')
    _b = getattr(T, f'{_c}_banner')
    _dye_block(f'{_c}_wool', _w)
    _dye_block(f'{_c}_carpet', _w, shape='carpet', opaque=False)
    _dye_block(f'{_c}_concrete', getattr(T, f'{_c}_concrete'))
    _dye_block(f'{_c}_terracotta', getattr(T, f'{_c}_terracotta'))
    _dye_block(f'{_c}_glazed_terracotta', getattr(T, f'{_c}_glazed_terracotta'))
    _dye_block(f'{_c}_stained_glass', _g, translucent=True, opaque=False, outline=False)
    _dye_block(f'{_c}_stained_glass_pane', _g, shape='pane', translucent=True, opaque=False,
               outline=False)
    _dye_block(f'{_c}_bed', {'all': _w, 'frame': T.oak_planks, 'pillow': T.white_wool},
               shape='bed', opaque=False)
    _dye_block(f'{_c}_banner', {'upper': upper(_b), 'lower': lower(_b), 'bar': T.log_side},
               shape='banner', opaque=False)
    if _c not in ('white', 'black'):
        _dye_block(f'{_c}_sheep', {'body': getattr(T, f'{_c}_sheep_wool'), 'head': T.sheep_face,
                                   'leg': T.sheep_face}, shape='animal', opaque=False)
block('terracotta', T.terracotta)
block('red_sand', T.red_sand)
block('clay', T.clay)

# --------------------------------------------------------------- sandstone, prismarine, copper, nether, extra woods
block('sandstone', {'side': T.sandstone_side, 'top': T.sandstone_top})
block('cut_sandstone', {'side': T.cut_sandstone, 'top': T.sandstone_top})
block('smooth_sandstone', T.smooth_sandstone)
block('chiseled_sandstone', {'side': T.chiseled_sandstone, 'top': T.sandstone_top})
block('sandstone_stairs', {'side': T.sandstone_side, 'top': T.sandstone_top}, shape='stairs')
block('sandstone_slab', {'side': T.sandstone_side, 'top': T.sandstone_top}, shape='slab')
block('sandstone_wall', {'side': T.sandstone_side, 'top': T.sandstone_top}, shape='wall')
block('smooth_sandstone_stairs', T.smooth_sandstone, shape='stairs')
block('smooth_sandstone_slab', T.smooth_sandstone, shape='slab')
block('polished_granite_slab', T.polished_granite, shape='slab')
block('prismarine_bricks', T.prismarine_bricks)
block('prismarine_brick_slab', T.prismarine_bricks, shape='slab')
block('dark_prismarine', T.dark_prismarine)
block('dark_prismarine_stairs', T.dark_prismarine, shape='stairs')
block('dark_prismarine_slab', T.dark_prismarine, shape='slab')
block('oxidized_cut_copper', T.oxidized_cut_copper)
block('oxidized_cut_copper_stairs', T.oxidized_cut_copper, shape='stairs')
block('oxidized_cut_copper_slab', T.oxidized_cut_copper, shape='slab')
block('weathered_cut_copper_stairs', T.weathered_cut_copper, shape='stairs')
block('weathered_cut_copper_slab', T.weathered_cut_copper, shape='slab')
block('red_nether_bricks', T.red_nether_bricks)
block('red_nether_brick_slab', T.red_nether_bricks, shape='slab')
block('nether_brick_stairs', T.nether_bricks, shape='stairs')
block('nether_brick_slab', T.nether_bricks, shape='slab')
block('nether_brick_fence', T.nether_bricks, shape='fence', opaque=False)
block('crimson_planks', T.crimson_planks)
block('crimson_stairs', T.crimson_planks, shape='stairs')
block('crimson_slab', T.crimson_planks, shape='slab')
block('crimson_fence', T.crimson_planks, shape='fence', opaque=False)
block('cherry_slab', T.cherry_planks, shape='slab')
block('cherry_fence', T.cherry_planks, shape='fence', opaque=False)
block('birch_stairs', T.birch_planks, shape='stairs')
block('mangrove_fence', T.mangrove_planks, shape='fence', opaque=False)
block('dark_oak_fence', T.dark_oak_planks, shape='fence', opaque=False)
block('blackstone_slab', {'side': T.blackstone, 'top': T.blackstone_top}, shape='slab')
block('polished_blackstone_brick_slab', T.polished_blackstone_bricks, shape='slab')
block('quartz_stairs', {'side': T.quartz_block_side, 'top': T.quartz_block_top}, shape='stairs')
block('quartz_slab', {'side': T.quartz_block_side, 'top': T.quartz_block_top}, shape='slab')
STAIRS_FOR.update({'sandstone': 'sandstone_stairs', 'smooth_sandstone': 'smooth_sandstone_stairs',
                   'dark_prismarine': 'dark_prismarine_stairs',
                   'oxidized_cut_copper': 'oxidized_cut_copper_stairs',
                   'crimson_planks': 'crimson_stairs', 'cherry_planks': 'cherry_stairs',
                   'birch_planks': 'birch_stairs', 'quartz_block': 'quartz_stairs'})

# --------------------------------------------------------------- end, purpur, bamboo, moss, resin, lapis, quartz
block('end_stone', T.end_stone)
block('end_stone_bricks', T.end_stone_bricks)
block('end_stone_brick_stairs', T.end_stone_bricks, shape='stairs')
block('end_stone_brick_slab', T.end_stone_bricks, shape='slab')
block('warped_planks', T.warped_planks)
block('warped_stairs', T.warped_planks, shape='stairs')
block('warped_slab', T.warped_planks, shape='slab')
block('warped_fence', T.warped_planks, shape='fence', opaque=False)
block('purpur_block', T.purpur_block)
block('purpur_pillar', {'side': T.purpur_pillar_side, 'top': T.purpur_pillar_top})
block('purpur_stairs', T.purpur_block, shape='stairs')
block('purpur_slab', T.purpur_block, shape='slab')
block('bamboo_planks', T.bamboo_planks)
block('bamboo_stairs', T.bamboo_planks, shape='stairs')
block('bamboo_slab', T.bamboo_planks, shape='slab')
block('bamboo_fence', T.bamboo_planks, shape='fence', opaque=False)
block('bamboo_mosaic', T.bamboo_mosaic)
block('bamboo_mosaic_stairs', T.bamboo_mosaic, shape='stairs')
block('bamboo_mosaic_slab', T.bamboo_mosaic, shape='slab')
block('bamboo_block', {'side': T.bamboo_block_side, 'top': T.bamboo_block_top})
block('moss_block', T.moss_block)
block('mossy_cobblestone_stairs', T.mossy_cobblestone, shape='stairs')
block('mossy_cobblestone_slab', T.mossy_cobblestone, shape='slab')
block('mossy_stone_brick_stairs', T.mossy_stone_bricks, shape='stairs')
block('resin_bricks', T.resin_bricks)
block('resin_brick_stairs', T.resin_bricks, shape='stairs')
block('resin_brick_slab', T.resin_bricks, shape='slab')
block('chiseled_resin_bricks', T.chiseled_resin_bricks)
block('resin_block', T.resin_block)
block('lapis_block', T.lapis_block)
block('quartz_bricks', T.quartz_bricks)
block('quartz_pillar', {'side': T.quartz_pillar_side, 'top': T.quartz_block_top})
block('smooth_quartz', T.smooth_quartz)
block('smooth_quartz_stairs', T.smooth_quartz, shape='stairs')
block('smooth_quartz_slab', T.smooth_quartz, shape='slab')
block('chiseled_quartz_block', {'side': T.chiseled_quartz_side, 'top': T.chiseled_quartz_top})
block('vine', T.vine, shape='ladder', opaque=False, outline=False)   # flat on the `wall` side
block('end_rod', T.end_rod, shape='rod', opaque=False, emissive=0.6, glow=(255, 244, 220))
STAIRS_FOR.update({'smooth_quartz': 'smooth_quartz_stairs'})
STAIRS_FOR.update({'end_stone_bricks': 'end_stone_brick_stairs', 'warped_planks': 'warped_stairs',
                   'purpur_block': 'purpur_stairs', 'bamboo_planks': 'bamboo_stairs',
                   'bamboo_mosaic': 'bamboo_mosaic_stairs',
                   'mossy_cobblestone': 'mossy_cobblestone_stairs',
                   'mossy_stone_bricks': 'mossy_stone_brick_stairs',
                   'resin_bricks': 'resin_brick_stairs'})
block('warped_stem', {'side': T.warped_stem_side, 'top': T.warped_stem_top})
block('birch_door', {'lower': lower(T.birch_door), 'upper': upper(T.birch_door), 'side': T.birch_planks}, shape='door', opaque=False)
block('cherry_door', {'lower': lower(T.cherry_door), 'upper': upper(T.cherry_door), 'side': T.cherry_planks}, shape='door', opaque=False)
block('warped_door', {'lower': lower(T.warped_door), 'upper': upper(T.warped_door), 'side': T.warped_planks}, shape='door', opaque=False)
block('stripped_cherry_log', {'side': T.stripped_cherry_log_side, 'top': T.stripped_cherry_log_top})
block('warped_wart_block', T.warped_wart_block)
block('stripped_warped_stem', {'side': T.stripped_warped_stem_side, 'top': T.stripped_warped_stem_top})
block('warped_trapdoor', T.warped_trapdoor, shape='trapdoor', opaque=False)
block('polished_blackstone_slab', T.polished_blackstone, shape='slab')
block('chiseled_polished_blackstone', T.chiseled_polished_blackstone)
block('target', {'side': T.target_face, 'top': T.target_top})   # archery target (redstone target block)
