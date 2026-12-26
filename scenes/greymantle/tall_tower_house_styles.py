"""The tall tower house re-skinned: eighteen material and colour styles (a palette study).

Same module, same form, same blocks in the same places as wards/v10_ward.json builds it
(castlekit form crow_stepped, buildings/tall_tower_house.json, plot (2, 2)); only the
style's ROLES change, through castlekit.style.overrides: the wall block and its
weathering mix, the quoins and turret band (accent_a), the corbels under the turrets
and bands (accent_b), the roof, the plinth (base), the carved block over the door
(feature), the turret finials (fence), the door, the banners, the chimney cap, the
torches and the floors. Furniture, the stair and the plot pad stay as built.

The earlier rounds (tower_house_materials / _accents / _mix) tried diorite, andesite,
tuff and stone with diorite, brick and deepslate accents on the concept-6 cluster; none
of those wall materials is used again here.

    A. Sandstone and granite     desert: layered sandstone, polished granite quoins,
                                 corbels and roof
    B. Brick and dark oak        townhouse: red brick, dark oak quoins and corbels,
                                 spruce roof
    C. Calcite and cherry        white calcite walls, cherry quoins and a pink cherry roof
    D. Deepslate and copper      deepslate bricks, polished deepslate quoins, weathered
                                 copper corbels, oxidised copper roof
    E. Blackstone and gold       polished blackstone bricks, gold block quoins and band
                                 (about 240 gold blocks), blackstone roof
    F. Prismarine coastal        prismarine bricks, pale oak quoins, dark prismarine roof
    G. Mud brick and mangrove    mud bricks, mangrove log quoins, mangrove corbels and roof,
                                 packed mud plinth
    H. Nether brick and crimson  nether bricks, red nether brick quoins, crimson roof

Second round (Derek: "Add 10 more"):

    I. Terracotta and acacia     white terracotta walls, orange terracotta quoins, acacia
                                 corbels and roof
    J. End stone and warped      end stone bricks, warped plank quoins, corbels and roof
    K. Purpur and end stone      purpur walls, end stone brick quoins and corbels, purpur roof
    L. Birch and spruce          birch plank walls, spruce log quoins, spruce roof
    M. Bamboo                    bamboo plank walls, bamboo block quoins, bamboo mosaic roof
    N. Mossy cobble ruin         mossy cobblestone, mossy stone brick quoins, mossy cobble roof
    O. Blue terracotta seaside   light blue terracotta, white concrete quoins, quartz
                                 corbels, spruce roof
    P. Resin brick and pale oak  resin bricks, stripped pale oak quoins, pale oak roof
    Q. Quartz and dark oak       quartz bricks, dark oak log quoins and corbels, dark oak roof
    R. Lapis and quartz          lapis walls, quartz pillar quoins, quartz corbels and roof

Every palette is a PROPOSAL (ESTIMATE): Claude's picks, not Derek's. The weathering
mixes are ESTIMATE. Block counts exclude the plot pad (grass, gravel lane and its
plinth stays in the style's base block), the furniture, the stair and the hearths,
which are the same in every style.

    python -m blockrender scenes/greymantle/tall_tower_house_styles.py

Writes out/tall_tower_house_styles_<key>_iso.png (labelled, from the north-west),
out/tall_tower_house_styles_<key>_front.png (north elevation), the sheets
out/tall_tower_house_styles_compare.png (as built + A to H),
out/tall_tower_house_styles_compare_2.png (as built + I to R) and
out/tall_tower_house_styles.md (block counts per style). Sheet tiles go under
out/_tall_tower_house_styles/.
"""
import json
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import tall_tower_house_stair as T                    # noqa: E402  the module as the ward builds it
from blockrender import render, iso, ortho, Style    # noqa: E402
from blockrender.render import BG, INK, font         # noqa: E402
from castlekit import handed as H                    # noqa: E402
from castlekit.handed import L                       # noqa: E402  label points mirrored
from castlekit.style import overrides                # noqa: E402

OUT = 'out'
NAME = 'tall_tower_house_styles'
TILES = f'{OUT}/_{NAME}'
STYLE_FILE = os.path.join(HERE, 'styles', 'greymantle.json')

# ---------------------------------------------------------------- view knobs (ESTIMATE, view only)
ISO_VIEW = 'front-right'    # ESTIMATE: from the north-west (world-true, castlekit.handed)
LABEL_SIZE = 22             # ESTIMATE: label font px
TILE_W = 520                # ESTIMATE: sheet tile width, px
TILE_SCALE = 14             # ESTIMATE: px per block for the sheet tiles
TITLE_H = 118               # ESTIMATE: tile title + two subtitle lines, px
GAP = 26                    # ESTIMATE: sheet gaps, px
MARGIN = 40                 # ESTIMATE: sheet margin, px
COLS = 3                    # ESTIMATE: sheet 1 columns (as built + A-H = 3 x 3)
COLS_2 = 4                  # ESTIMATE: sheet 2 columns (as built + I-R = 11 tiles, 4 x 3)
HEADER = 'Tall tower house: material and colour styles (proposals)'
HEADER_2 = 'Tall tower house: material and colour styles I to R (proposals)'

# Roles that are furniture, stair or hearth, or the plot round the tower: left as built
# and left out of the block counts (CODE: styles/greymantle.json roles, castlekit fitouts).
FIXED_ROLES = ('pad', 'lane', 'cask', 'chest', 'bed', 'bunk', 'rug', 'table_top', 'seat',
               'desk', 'wardrobe', 'wardrobe_door', 'lectern', 'crafting_table', 'ender_chest',
               'shulker_box', 'item_frame', 'candle', 'hearth_fire', 'hay', 'bench', 'lantern',
               'timber_fence', 'stair_tread', 'stair_newel', 'rail', 'trim_stairs',
               'chimney_fire', 'ground_floor', 'ground_floor_base')


def fam(full, stairs, slab, name):
    """An accent family (styles/greymantle.json accent_families)."""
    return {'full': full, 'stairs': stairs, 'slab': slab, 'name': name, 'short': name}


# ---------------------------------------------------------------- the styles (all PROPOSAL / ESTIMATE)
# key, title, one-line look, role overrides, accent_a (quoins, turret band), accent_b
# (corbels), weathering mix of the wall block, and the label texts.
STYLES = [
    dict(key='sandstone', title='A. Sandstone and granite',
         look='Desert: layered sandstone, polished granite quoins, corbels and roof',
         roles=dict(wall='sandstone', base='cut_sandstone', roof='polished_granite',
                    roof_stairs='polished_granite_stairs', feature='chiseled_sandstone',
                    floor='acacia_planks', fence='acacia_fence', door='oak_door',
                    chimney_trapdoor='oak_trapdoor', banner='blue_banner'),
         a=fam('polished_granite', 'polished_granite_stairs', 'polished_granite_slab',
               'polished granite'),
         b=fam('polished_granite', 'polished_granite_stairs', 'polished_granite_slab',
               'polished granite'),
         mix=[['sandstone', 0.8], ['cut_sandstone', 0.2]],
         text=dict(wall='Sandstone walls, 1 in 5 cut sandstone',
                   quoin='Polished granite quoins and band',
                   corbel='Polished granite corbels',
                   roof='Polished granite roof',
                   base='Cut sandstone plinth',
                   feature='Chiseled sandstone over an oak door, blue banners')),
    dict(key='brick', title='B. Brick and dark oak',
         look='Townhouse: red brick, dark oak quoins and corbels, spruce roof',
         roles=dict(wall='bricks', base='stone_bricks', roof='spruce_planks',
                    roof_stairs='spruce_stairs', feature='chiseled_stone_bricks',
                    floor='dark_oak_planks', fence='dark_oak_fence', door='dark_oak_door',
                    chimney_trapdoor='dark_oak_trapdoor'),
         a=fam('stripped_dark_oak_log', 'dark_oak_stairs', 'dark_oak_slab', 'dark oak'),
         b=fam('dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab', 'dark oak'),
         mix=[['bricks', 1.0]],
         text=dict(wall='Red brick walls',
                   quoin='Stripped dark oak quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Spruce shingle roof',
                   base='Stone brick plinth',
                   feature='Chiseled stone over a dark oak door')),
    dict(key='cherry', title='C. Calcite and cherry',
         look='White calcite walls, cherry quoins and corbels, pink cherry roof',
         roles=dict(wall='calcite', base='quartz_block', roof='cherry_planks',
                    roof_stairs='cherry_stairs', feature='quartz_block',
                    floor='pale_oak_planks', fence='cherry_fence', door='pale_oak_door',
                    chimney_trapdoor='pale_oak_trapdoor'),
         a=fam('cherry_planks', 'cherry_stairs', 'cherry_slab', 'cherry'),
         b=fam('cherry_planks', 'cherry_stairs', 'cherry_slab', 'cherry'),
         mix=[['calcite', 1.0]],
         text=dict(wall='Calcite walls',
                   quoin='Cherry plank quoins and band',
                   corbel='Cherry stair corbels',
                   roof='Cherry roof (pink)',
                   base='Quartz plinth',
                   feature='Quartz over a pale oak door')),
    dict(key='copper', title='D. Deepslate and copper',
         look='Deepslate bricks, polished deepslate quoins, oxidised copper roof',
         roles=dict(wall='deepslate_bricks', base='cobbled_deepslate',
                    roof='oxidized_cut_copper', roof_stairs='oxidized_cut_copper_stairs',
                    feature='chiseled_deepslate', floor='spruce_planks', fence='spruce_fence',
                    door='iron_door', chimney_trapdoor='oxidized_copper_trapdoor'),
         a=fam('polished_deepslate', 'polished_deepslate_stairs', 'polished_deepslate_slab',
               'polished deepslate'),
         b=fam('weathered_cut_copper', 'weathered_cut_copper_stairs',
               'weathered_cut_copper_slab', 'weathered copper'),
         mix=[['deepslate_bricks', 0.8], ['cracked_deepslate_bricks', 0.2]],
         text=dict(wall='Deepslate bricks, 1 in 5 cracked',
                   quoin='Polished deepslate quoins and band',
                   corbel='Weathered cut copper corbels',
                   roof='Oxidised cut copper roof',
                   base='Cobbled deepslate plinth',
                   feature='Chiseled deepslate over an iron door')),
    dict(key='blackstone', title='E. Blackstone and gold',
         look='Polished blackstone bricks, gold block quoins and band, blackstone roof',
         roles=dict(wall='polished_blackstone_bricks', base='blackstone', roof='blackstone',
                    roof_stairs='blackstone_stairs', feature='gilded_blackstone',
                    floor='dark_oak_planks', fence='spruce_fence', door='dark_oak_door'),
         a=fam('gold_block', 'polished_blackstone_stairs', 'polished_blackstone_slab', 'gold'),
         b=fam('polished_blackstone', 'polished_blackstone_stairs', 'polished_blackstone_slab',
               'polished blackstone'),
         mix=[['polished_blackstone_bricks', 0.85], ['cracked_polished_blackstone_bricks', 0.15]],
         text=dict(wall='Polished blackstone bricks, some cracked',
                   quoin='Gold block quoins and band (costly)',
                   corbel='Polished blackstone corbels',
                   roof='Blackstone roof',
                   base='Blackstone plinth',
                   feature='Gilded blackstone over the door')),
    dict(key='prismarine', title='F. Prismarine coastal',
         look='Prismarine bricks, white pale oak quoins and corbels, dark prismarine roof',
         roles=dict(wall='prismarine_bricks', base='dark_prismarine', roof='dark_prismarine',
                    roof_stairs='dark_prismarine_stairs', feature='sea_lantern',
                    floor='birch_planks', fence='pale_oak_fence', door='pale_oak_door',
                    chimney_trapdoor='pale_oak_trapdoor', banner='blue_banner'),
         a=fam('pale_oak_planks', 'pale_oak_stairs', 'pale_oak_slab', 'pale oak'),
         b=fam('pale_oak_planks', 'pale_oak_stairs', 'pale_oak_slab', 'pale oak'),
         mix=[['prismarine_bricks', 1.0]],
         text=dict(wall='Prismarine brick walls',
                   quoin='Pale oak plank quoins and band',
                   corbel='Pale oak stair corbels',
                   roof='Dark prismarine roof',
                   base='Dark prismarine plinth',
                   feature='Sea lanterns over a pale oak door, blue banners')),
    dict(key='mud', title='G. Mud brick and mangrove',
         look='Earthy: mud bricks, mangrove log quoins, mangrove corbels and roof',
         roles=dict(wall='mud_bricks', base='packed_mud', roof='mangrove_planks',
                    roof_stairs='mangrove_stairs', feature='packed_mud',
                    floor='mangrove_planks', fence='mangrove_fence', door='spruce_door',
                    chimney_trapdoor='spruce_trapdoor'),
         a=fam('mangrove_log', 'mangrove_stairs', 'mangrove_slab', 'mangrove log'),
         b=fam('mangrove_planks', 'mangrove_stairs', 'mangrove_slab', 'mangrove'),
         mix=[['mud_bricks', 1.0]],
         text=dict(wall='Mud brick walls',
                   quoin='Mangrove log quoins and band',
                   corbel='Mangrove stair corbels',
                   roof='Mangrove roof',
                   base='Packed mud plinth',
                   feature='Packed mud over a spruce door')),
    dict(key='nether', title='H. Nether brick and crimson',
         look='Bold: nether bricks, red nether brick quoins, crimson roof',
         roles=dict(wall='nether_bricks', base='blackstone', roof='crimson_planks',
                    roof_stairs='crimson_stairs', feature='red_nether_bricks',
                    floor='crimson_planks', fence='nether_brick_fence', door='dark_oak_door'),
         a=fam('red_nether_bricks', 'red_nether_brick_stairs', 'red_nether_brick_slab',
               'red nether brick'),
         b=fam('red_nether_bricks', 'red_nether_brick_stairs', 'red_nether_brick_slab',
               'red nether brick'),
         mix=[['nether_bricks', 1.0]],
         text=dict(wall='Nether brick walls',
                   quoin='Red nether brick quoins and band',
                   corbel='Red nether brick corbels',
                   roof='Crimson roof',
                   base='Blackstone plinth',
                   feature='Red nether brick over the door')),
    dict(key='terracotta', title='I. Terracotta and acacia',
         look='Mesa: white terracotta walls, orange terracotta quoins, acacia corbels and roof',
         roles=dict(wall='white_terracotta', base='terracotta', roof='acacia_planks',
                    roof_stairs='acacia_stairs', feature='orange_terracotta',
                    floor='acacia_planks', fence='acacia_fence', door='oak_door',
                    chimney_trapdoor='oak_trapdoor', banner='cyan_banner'),
         a=fam('orange_terracotta', 'acacia_stairs', 'acacia_slab', 'orange terracotta'),
         b=fam('acacia_planks', 'acacia_stairs', 'acacia_slab', 'acacia'),
         mix=[['white_terracotta', 1.0]],
         text=dict(wall='White terracotta walls',
                   quoin='Orange terracotta quoins and band',
                   corbel='Acacia stair corbels',
                   roof='Acacia roof',
                   base='Terracotta plinth',
                   feature='Orange terracotta over an oak door, cyan banners')),
    dict(key='endstone', title='J. End stone and warped',
         look='Teal on cream: end stone bricks, warped plank quoins, corbels and roof',
         roles=dict(wall='end_stone_bricks', base='end_stone', roof='warped_planks',
                    roof_stairs='warped_stairs', feature='warped_planks',
                    floor='warped_planks', fence='warped_fence', door='dark_oak_door',
                    chimney_trapdoor='dark_oak_trapdoor', banner='purple_banner'),
         a=fam('warped_planks', 'warped_stairs', 'warped_slab', 'warped'),
         b=fam('warped_planks', 'warped_stairs', 'warped_slab', 'warped'),
         mix=[['end_stone_bricks', 0.85], ['end_stone', 0.15]],
         text=dict(wall='End stone bricks, some plain end stone',
                   quoin='Warped plank quoins and band',
                   corbel='Warped stair corbels',
                   roof='Warped roof (teal)',
                   base='End stone plinth',
                   feature='Warped planks over the door, purple banners')),
    dict(key='purpur', title='K. Purpur and end stone',
         look='Lilac: purpur walls, end stone brick quoins and corbels, purpur roof',
         roles=dict(wall='purpur_block', base='end_stone_bricks', roof='purpur_block',
                    roof_stairs='purpur_stairs', feature='purpur_pillar',
                    floor='birch_planks', fence='birch_fence', door='pale_oak_door',
                    chimney_trapdoor='pale_oak_trapdoor', banner='yellow_banner'),
         a=fam('end_stone_bricks', 'end_stone_brick_stairs', 'end_stone_brick_slab',
               'end stone brick'),
         b=fam('end_stone_bricks', 'end_stone_brick_stairs', 'end_stone_brick_slab',
               'end stone brick'),
         mix=[['purpur_block', 1.0]],
         text=dict(wall='Purpur block walls',
                   quoin='End stone brick quoins and band',
                   corbel='End stone brick corbels',
                   roof='Purpur roof',
                   base='End stone brick plinth',
                   feature='Purpur pillar over a pale oak door, yellow banners')),
    dict(key='birch', title='L. Birch and spruce',
         look='Nordic: birch plank walls, spruce log quoins, spruce corbels and roof',
         roles=dict(wall='birch_planks', base='cobblestone', roof='spruce_planks',
                    roof_stairs='spruce_stairs', feature='stripped_spruce_log',
                    floor='spruce_planks', fence='spruce_fence', door='spruce_door',
                    chimney_trapdoor='spruce_trapdoor', banner='red_banner'),
         a=fam('spruce_log', 'spruce_stairs', 'spruce_slab', 'spruce log'),
         b=fam('spruce_planks', 'spruce_stairs', 'spruce_slab', 'spruce'),
         mix=[['birch_planks', 1.0]],
         text=dict(wall='Birch plank walls',
                   quoin='Spruce log quoins and band',
                   corbel='Spruce stair corbels',
                   roof='Spruce roof',
                   base='Cobblestone plinth',
                   feature='Stripped spruce over a spruce door, red banners')),
    dict(key='bamboo', title='M. Bamboo',
         look='Bamboo plank walls, green bamboo block quoins, bamboo mosaic roof',
         roles=dict(wall='bamboo_planks', base='bamboo_block', roof='bamboo_mosaic',
                    roof_stairs='bamboo_mosaic_stairs', feature='bamboo_mosaic',
                    floor='bamboo_planks', fence='bamboo_fence', door='oak_door',
                    chimney_trapdoor='oak_trapdoor', banner='red_banner'),
         a=fam('bamboo_block', 'bamboo_stairs', 'bamboo_slab', 'bamboo block'),
         b=fam('bamboo_planks', 'bamboo_stairs', 'bamboo_slab', 'bamboo'),
         mix=[['bamboo_planks', 1.0]],
         text=dict(wall='Bamboo plank walls',
                   quoin='Bamboo block quoins and band (green)',
                   corbel='Bamboo stair corbels',
                   roof='Bamboo mosaic roof',
                   base='Bamboo block plinth',
                   feature='Bamboo mosaic over an oak door, red banners')),
    dict(key='moss', title='N. Mossy cobble ruin',
         look='Overgrown: mossy cobblestone, mossy stone brick quoins, mossy cobble roof',
         roles=dict(wall='mossy_cobblestone', base='moss_block', roof='mossy_cobblestone',
                    roof_stairs='mossy_cobblestone_stairs', feature='moss_block',
                    floor='oak_planks', fence='dark_oak_fence', door='spruce_door',
                    chimney_trapdoor='spruce_trapdoor', banner='green_banner'),
         a=fam('mossy_stone_bricks', 'mossy_stone_brick_stairs', 'mossy_stone_brick_slab',
               'mossy stone brick'),
         b=fam('dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab', 'dark oak'),
         mix=[['mossy_cobblestone', 0.7], ['cobblestone', 0.3]],
         text=dict(wall='Mossy cobblestone, 3 in 10 plain cobble',
                   quoin='Mossy stone brick quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Mossy cobblestone roof',
                   base='Moss block plinth',
                   feature='Moss block over a spruce door, green banners')),
    dict(key='seaside', title='O. Blue terracotta seaside',
         look='Dusty blue terracotta walls, white concrete quoins, quartz corbels, spruce roof',
         roles=dict(wall='light_blue_terracotta', base='smooth_stone', roof='spruce_planks',
                    roof_stairs='spruce_stairs', feature='white_concrete',
                    floor='birch_planks', fence='birch_fence', door='pale_oak_door',
                    chimney_trapdoor='pale_oak_trapdoor', banner='white_banner'),
         a=fam('white_concrete', 'quartz_stairs', 'quartz_slab', 'white concrete'),
         b=fam('quartz_block', 'quartz_stairs', 'quartz_slab', 'quartz'),
         mix=[['light_blue_terracotta', 1.0]],
         text=dict(wall='Light blue terracotta walls',
                   quoin='White concrete quoins and band',
                   corbel='Quartz stair corbels',
                   roof='Spruce roof',
                   base='Smooth stone plinth',
                   feature='White concrete over a pale oak door, white banners')),
    dict(key='resin', title='P. Resin brick and pale oak',
         look='Bright orange resin bricks, stripped pale oak quoins, pale oak roof',
         roles=dict(wall='resin_bricks', base='resin_block', roof='pale_oak_planks',
                    roof_stairs='pale_oak_stairs', feature='chiseled_resin_bricks',
                    floor='pale_oak_planks', fence='pale_oak_fence', door='pale_oak_door',
                    chimney_trapdoor='pale_oak_trapdoor', banner='black_banner'),
         a=fam('stripped_pale_oak_log', 'pale_oak_stairs', 'pale_oak_slab', 'pale oak'),
         b=fam('resin_bricks', 'resin_brick_stairs', 'resin_brick_slab', 'resin brick'),
         mix=[['resin_bricks', 1.0]],
         text=dict(wall='Resin brick walls',
                   quoin='Stripped pale oak quoins and band',
                   corbel='Resin brick stair corbels',
                   roof='Pale oak roof',
                   base='Resin block plinth',
                   feature='Chiseled resin bricks over the door, black banners')),
    dict(key='quartz', title='Q. Quartz and dark oak',
         look='Manor: quartz brick walls, dark oak log quoins and corbels, dark oak roof',
         roles=dict(wall='quartz_bricks', base='stone_bricks', roof='dark_oak_planks',
                    roof_stairs='dark_oak_stairs', feature='quartz_pillar',
                    floor='dark_oak_planks', fence='dark_oak_fence', door='dark_oak_door',
                    chimney_trapdoor='dark_oak_trapdoor', banner='blue_banner'),
         a=fam('dark_oak_log', 'dark_oak_stairs', 'dark_oak_slab', 'dark oak log'),
         b=fam('dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab', 'dark oak'),
         mix=[['quartz_bricks', 0.85], ['quartz_block', 0.15]],
         text=dict(wall='Quartz bricks, some quartz block',
                   quoin='Dark oak log quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Dark oak roof',
                   base='Stone brick plinth',
                   feature='Quartz pillar over a dark oak door, blue banners')),
    dict(key='lapis', title='R. Lapis and quartz',
         look='Royal blue: lapis walls, quartz pillar quoins, quartz corbels and roof',
         roles=dict(wall='lapis_block', base='quartz_bricks', roof='quartz_block',
                    roof_stairs='quartz_stairs', feature='gold_block',
                    floor='birch_planks', fence='pale_oak_fence', door='iron_door',
                    chimney_trapdoor='pale_oak_trapdoor', banner='white_banner'),
         a=fam('quartz_pillar', 'quartz_stairs', 'quartz_slab', 'quartz pillar'),
         b=fam('quartz_block', 'quartz_stairs', 'quartz_slab', 'quartz'),
         mix=[['lapis_block', 1.0]],
         text=dict(wall='Lapis block walls',
                   quoin='Quartz pillar quoins and band',
                   corbel='Quartz stair corbels',
                   roof='Quartz roof (white)',
                   base='Quartz brick plinth',
                   feature='Gold block over an iron door, white banners')),
]
AS_BUILT = dict(key='as_built', title='As built (greymantle)',
                look='Stone bricks (weathered), diorite quoins, deepslate tile roof')


def style_overrides(s):
    """castlekit.style.overrides kwargs for a style dict."""
    return dict(roles=s['roles'],
                accent_families={'style_a': s['a'], 'style_b': s['b']},
                colourways={'light': {'accent_a': 'style_a', 'accent_b': 'style_b'}},
                weathering={'mix': s['mix']})


def build(s=None):
    """The module as the ward builds it, in style s (None: as built)."""
    if s is None:
        return T.build()[1]
    with overrides(**style_overrides(s)):
        return T.build()[1]


def role_map():
    """{pos: role} from a build where every role is its own marker block."""
    with open(STYLE_FILE) as f:
        roles = json.load(f)['roles']
    mark = {k: f'role:{k}' for k in roles}
    fa = fam('role:accent_a', 'role:accent_a_stairs', 'role:accent_a_slab', 'a')
    fb = fam('role:accent_b', 'role:accent_b_stairs', 'role:accent_b_slab', 'b')
    with overrides(roles=mark, accent_families={'style_a': fa, 'style_b': fb},
                   colourways={'light': {'accent_a': 'style_a', 'accent_b': 'style_b'}},
                   weathering={'mix': [['role:wall', 1.0]]}):
        w = T.build()[1]
    return {p: b.name[5:] for p, b in w.items()}


def count(w, rmap):
    return Counter(b.name for p, b in w.items() if rmap.get(p) not in FIXED_ROLES)


def fmt(n):
    return f'{n:,}'


# ---------------------------------------------------------------- label points
def exposed(w, p, d):
    """Is the face of block p toward direction d (a unit offset) open to the air?"""
    q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
    b = w.get(*q)
    return b is None or b.name.endswith(('pane', 'door', 'banner', 'torch', 'lantern'))


def anchor(w, rmap, roles, target, faces=((0, 0, -1), (-1, 0, 0), (0, 1, 0))):
    """Face centre of the block of one of `roles` nearest `target` whose face toward
    the camera (north -z, west -x, or up) is open; the point label leaders go to."""
    best = None
    for p, r in rmap.items():
        if r not in roles:
            continue
        for d in faces:
            if not exposed(w, p, d):
                continue
            c = tuple(p[i] + 0.5 + 0.5 * d[i] for i in range(3))
            dist = sum((c[i] - target[i]) ** 2 for i in range(3))
            if best is None or dist < best[0]:
                best = (dist, c)
            break
    return best[1]


def labels(w, rmap, s, info, g):
    """Six labels: walls, quoins, corbels, roof, plinth, door feature (design points)."""
    fx0, fx1, fz0, fz1 = info['footprint']
    top = g + info['top']
    t = s['text']
    # the iso looks from the north-west: north face (-z) on the left, west face (-x)
    # on the right of the picture (castlekit.handed)
    pts = [
        ('wall', ('wall',), (fx0 + 1, g + 10, fz0 + 6), 'right'),
        ('quoin', ('accent_a',), (fx0 + 1, g + 6, fz0 + 1), 'left'),
        ('corbel', ('accent_b_stairs', 'accent_b'), (fx0 + 4.5, top - 1.5, fz0), 'left'),
        ('roof', ('roof', 'roof_stairs'), (fx0 + 4, top + 5, fz0 + 5), 'right'),
        ('base', ('base',), (fx0 - 3, g - 2, fz0 + 6), 'right'),
        ('feature', ('feature',), ((fx0 + fx1) / 2, g + 2, fz0), 'left'),
    ]
    return [L(t[k], anchor(w, rmap, roles, target), side) for k, roles, target, side in pts]


# ---------------------------------------------------------------- sheet
def sheet(tiles, out, cols=COLS, header=HEADER):
    rows_n = (len(tiles) + cols - 1) // cols
    tile_h = max(im.height for im, *_ in tiles) + TITLE_H
    head_h = 80
    W = 2 * MARGIN + cols * TILE_W + (cols - 1) * GAP
    Hh = 2 * MARGIN + head_h + rows_n * tile_h + (rows_n - 1) * GAP
    sh = Image.new('RGB', (W, Hh), BG)
    d = ImageDraw.Draw(sh)
    d.text((MARGIN, MARGIN), header, font=font(44), fill=INK)
    for i, (im, title, sub1, sub2) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = MARGIN + c * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 12, y + 8), title, font=font(32), fill=INK)
        d.text((x + 12, y + 52), sub1, font=font(19, bold=False), fill=(90, 88, 84))
        d.text((x + 12, y + 80), sub2, font=font(19, bold=False), fill=(90, 88, 84))
        sh.paste(im, (x + (TILE_W - im.width) // 2, y + tile_h - im.height))
    sh.save(out)
    print(f'wrote {out}  {W}x{Hh}')


def split_look(look, width=44):
    """The look line in two lines for a sheet tile."""
    words, a = look.split(' '), ''
    while words and len(a) + len(words[0]) + 1 <= width:
        a = (a + ' ' + words.pop(0)).strip()
    return a, ' '.join(words)


def count_table(results):
    """Markdown table of block counts, one column per style."""
    names = sorted({n for *_, c in results for n in c},
                   key=lambda n: (-max(c[n] for *_, c in results), n))
    rows = ['| Block | ' + ' | '.join(s['title'] for s, *_ in results) + ' |',
            '|---|' + '---:|' * len(results)]
    for n in names:
        rows.append(f'| {n} | ' + ' | '.join(fmt(c[n]) if c[n] else '-' for *_, c in results)
                    + ' |')
    rows.append('| **Total** | ' + ' | '.join(f'**{fmt(sum(c.values()))}**'
                                              for *_, c in results) + ' |')
    return '\n'.join(rows)


def main():
    os.makedirs(TILES, exist_ok=True)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    wd, _, info = T.build()
    g = wd.g
    rmap = role_map()
    results = []
    for s in [AS_BUILT] + STYLES:
        w = build(None if s is AS_BUILT else s)
        c = count(w, rmap)
        results.append((s, w, c))
        if s is AS_BUILT:
            continue
        p = f'{OUT}/{NAME}_{s["key"]}_iso.png'
        render(H.world(w), iso(ISO_VIEW), p, labels=labels(w, rmap, s, info, g), style=st,
               title=f'Tall tower house, style {s["title"]} (proposal)',
               note=f'{s["look"]}. {fmt(sum(c.values()))} blocks in the shell.')
        p = f'{OUT}/{NAME}_{s["key"]}_front.png'
        render(H.world(w), ortho('front'), p, style=st,
               title=f'{s["title"]}: north (door) elevation')

    # ---- block counts (stdout + markdown): one table per round, each beside the as-built
    tables = [count_table(results[:9]), count_table(results[:1] + results[9:])]
    for t in tables:
        print(t)
    md = ['# Tall tower house: material and colour styles', '',
          'The ward\'s tall tower house (plot (2, 2)) with the same blocks in the same '
          'places, re-skinned by role in eighteen proposed styles (A to H, then I to R). '
          'Every palette is a proposal (estimate), not yet chosen by Derek; weathering '
          'mixes are estimates.', '',
          'Counts cover the shell: walls, quoins and bands, corbels, roof, plinth, '
          'floors, door, windows, banners, finials, chimney. The plot pad, the furniture, '
          'the stair and the hearths are left out (the same in every style).', '']
    md += [f'- **{s["title"]}**: {s["look"]}.' for s, *_ in results]
    md += ['', '## Block counts, A to H', '', tables[0], '',
           '## Block counts, I to R', '', tables[1], '']
    with open(f'{OUT}/{NAME}.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/{NAME}.md')

    # ---- comparison sheet
    tiles = []
    for s, w, c in results:
        tmp = f'{TILES}/{s["key"]}.png'
        render(H.world(w), iso(ISO_VIEW), tmp, scale=TILE_SCALE, style=Style(margin=12))
        im = Image.open(tmp).convert('RGB')
        if im.width > TILE_W:
            im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        a, b = split_look(s['look'])
        tiles.append((im, s['title'], a, b))
    sheet(tiles[:9], f'{OUT}/{NAME}_compare.png')
    sheet(tiles[:1] + tiles[9:], f'{OUT}/{NAME}_compare_2.png', cols=COLS_2, header=HEADER_2)


if __name__ == '__main__':
    main()
