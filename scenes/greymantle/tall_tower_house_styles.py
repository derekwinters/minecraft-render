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

Third step (Derek: "I want to create all of these as themes, and I'd like to make it easy
to swap materials. Like instead of white concrete use pale oak or quartz"): each look's
blocks now live in a generic Mason theme, blockrender/mason/themes/<key>.theme, read here by
castlekit.themes (theme parts -> castlekit roles); only what a theme cannot hold stays in
STYLES as each look's `extras`. A swap ({block: block}) changes a block after the theme, with
its stairs, slab, fence, door and trapdoor; SWAP_DEMO shows look O with its white concrete as
quartz block and as pale oak planks.

Every palette is a PROPOSAL (ESTIMATE): Claude's picks, not Derek's. The weathering
mixes are ESTIMATE. Block counts exclude the plot pad (grass, gravel lane and its
plinth stays in the style's base block), the furniture, the stair and the hearths,
which are the same in every style.

    python -m blockrender scenes/greymantle/tall_tower_house_styles.py

Writes out/tall_tower_house_styles_<key>_iso.png (labelled, from the north-west),
out/tall_tower_house_styles_<key>_front.png (north elevation), the sheets
out/tall_tower_house_styles_compare.png (as built + all eighteen, A to R) and
out/tall_tower_house_styles.md (block counts per style), and for SWAP_DEMO
out/tall_tower_house_styles_seaside_swap_<tag>_iso.png and the sheet
out/tall_tower_house_styles_swap_compare.png (as themed + each swap). Sheet tiles go under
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
from castlekit import themes                         # noqa: E402  Mason themes -> roles
from castlekit.style import overrides                # noqa: E402

OUT = 'out'
NAME = 'tall_tower_house_styles'
TILES = f'{OUT}/_{NAME}'
STYLE_FILE = os.path.join(HERE, 'styles', 'greymantle.json')

# ---------------------------------------------------------------- view knobs (ESTIMATE, view only)
ISO_VIEW = 'front-right'    # ESTIMATE: from the north-west (world-true, castlekit.handed)
LABEL_SIZE = 22             # ESTIMATE: label font px
TILE_W = 600                # ESTIMATE: sheet tile width, px
TILE_SCALE = 18             # ESTIMATE: px per block for the sheet tiles
TITLE_H = 136               # ESTIMATE: tile title + two subtitle lines, px
TITLE_FONT = 36             # ESTIMATE: tile title font px (legible with the sheet at screen width)
SUB_FONT = 24               # ESTIMATE: tile subtitle font px
SUB_CHARS = 40              # ESTIMATE: subtitle line length, characters (fits TILE_W at SUB_FONT)
GAP = 26                    # ESTIMATE: sheet gaps, px
MARGIN = 40                 # ESTIMATE: sheet margin, px
COLS = 5                    # ESTIMATE: sheet columns (as built + A-R = 19 tiles, 5 x 4)
HEADER = 'Tall tower house: eighteen material and colour themes, A to R (proposals)'
HEADER_NOTE = 'Each look is a Mason theme, blockrender/mason/themes/<name>.theme'

# ---------------------------------------------------------------- material swap demo (PROPOSAL)
# Derek: "make it easy to swap materials. Like instead of white concrete use pale oak or
# quartz." A swap changes a block after the theme, with its stairs, slab, fence, door and
# trapdoor where both blocks have them (castlekit.themes.swap_map). The look, then
# (file tag, tile title, swaps) for each swap; the sheet puts the look as themed first.
SWAP_DEMO = ('seaside', [
    ('quartz', 'Quartz block', {'white_concrete': 'quartz_block'}),        # USER: "quartz"
    ('pale_oak', 'Pale oak planks', {'white_concrete': 'pale_oak_planks'}),  # USER: "pale oak"
])
HEADER_SWAP = 'Tall tower house, style O: swapping its white concrete'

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
# Each look's blocks come from its Mason theme, blockrender/mason/themes/<key>.theme (the
# single source of truth; castlekit.themes maps the theme's parts to castlekit roles).
# Here, per look: key (the theme's name), title, one-line look, the label texts, and the
# CASTLEKIT-ONLY EXTRAS a theme cannot hold: the carved block over the door (feature),
# the turret finials (fence), the chimney's trapdoor ring, the banners, and the wall's
# weathering mix with its second block (mix; default: the wall alone).
STYLES = [
    dict(key='sandstone', title='A. Sandstone and granite',
         look='Desert: layered sandstone, polished granite quoins, corbels and roof',
         extras=dict(feature='chiseled_sandstone', fence='acacia_fence',
                     chimney_trapdoor='oak_trapdoor', banner='blue_banner',
                     mix=[['sandstone', 0.8], ['cut_sandstone', 0.2]]),
         text=dict(wall='Sandstone walls, 1 in 5 cut sandstone',
                   quoin='Polished granite quoins and band',
                   corbel='Polished granite corbels',
                   roof='Polished granite roof',
                   base='Cut sandstone plinth',
                   feature='Chiseled sandstone over an oak door, blue banners')),
    dict(key='brick', title='B. Brick and dark oak',
         look='Townhouse: red brick, dark oak quoins and corbels, spruce roof',
         extras=dict(feature='chiseled_stone_bricks', fence='dark_oak_fence',
                     chimney_trapdoor='dark_oak_trapdoor'),
         text=dict(wall='Red brick walls',
                   quoin='Stripped dark oak quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Spruce shingle roof',
                   base='Stone brick plinth',
                   feature='Chiseled stone over a dark oak door')),
    dict(key='cherry', title='C. Calcite and cherry',
         look='White calcite walls, cherry quoins and corbels, pink cherry roof',
         extras=dict(feature='quartz_block', fence='cherry_fence',
                     chimney_trapdoor='pale_oak_trapdoor'),
         text=dict(wall='Calcite walls',
                   quoin='Cherry plank quoins and band',
                   corbel='Cherry stair corbels',
                   roof='Cherry roof (pink)',
                   base='Quartz plinth',
                   feature='Quartz over a pale oak door')),
    dict(key='copper', title='D. Deepslate and copper',
         look='Deepslate bricks, polished deepslate quoins, oxidised copper roof',
         extras=dict(feature='chiseled_deepslate', fence='spruce_fence',
                     chimney_trapdoor='oxidized_copper_trapdoor',
                     mix=[['deepslate_bricks', 0.8], ['cracked_deepslate_bricks', 0.2]]),
         text=dict(wall='Deepslate bricks, 1 in 5 cracked',
                   quoin='Polished deepslate quoins and band',
                   corbel='Weathered cut copper corbels',
                   roof='Oxidised cut copper roof',
                   base='Cobbled deepslate plinth',
                   feature='Chiseled deepslate over an iron door')),
    dict(key='blackstone', title='E. Blackstone and gold',
         look='Polished blackstone bricks, gold block quoins and band, blackstone roof',
         extras=dict(feature='gilded_blackstone', fence='spruce_fence',
                     mix=[['polished_blackstone_bricks', 0.85],
                          ['cracked_polished_blackstone_bricks', 0.15]]),
         text=dict(wall='Polished blackstone bricks, some cracked',
                   quoin='Gold block quoins and band (costly)',
                   corbel='Polished blackstone corbels',
                   roof='Blackstone roof',
                   base='Blackstone plinth',
                   feature='Gilded blackstone over the door')),
    dict(key='prismarine', title='F. Prismarine coastal',
         look='Prismarine bricks, white pale oak quoins and corbels, dark prismarine roof',
         extras=dict(feature='sea_lantern', fence='pale_oak_fence',
                     chimney_trapdoor='pale_oak_trapdoor', banner='blue_banner'),
         text=dict(wall='Prismarine brick walls',
                   quoin='Pale oak plank quoins and band',
                   corbel='Pale oak stair corbels',
                   roof='Dark prismarine roof',
                   base='Dark prismarine plinth',
                   feature='Sea lanterns over a pale oak door, blue banners')),
    dict(key='mud', title='G. Mud brick and mangrove',
         look='Earthy: mud bricks, mangrove log quoins, mangrove corbels and roof',
         extras=dict(feature='packed_mud', fence='mangrove_fence',
                     chimney_trapdoor='spruce_trapdoor'),
         text=dict(wall='Mud brick walls',
                   quoin='Mangrove log quoins and band',
                   corbel='Mangrove stair corbels',
                   roof='Mangrove roof',
                   base='Packed mud plinth',
                   feature='Packed mud over a spruce door')),
    dict(key='nether', title='H. Nether brick and crimson',
         look='Bold: nether bricks, red nether brick quoins, crimson roof',
         extras=dict(feature='red_nether_bricks', fence='nether_brick_fence'),
         text=dict(wall='Nether brick walls',
                   quoin='Red nether brick quoins and band',
                   corbel='Red nether brick corbels',
                   roof='Crimson roof',
                   base='Blackstone plinth',
                   feature='Red nether brick over the door')),
    dict(key='terracotta', title='I. Terracotta and acacia',
         look='Mesa: white terracotta walls, orange terracotta quoins, acacia corbels and roof',
         extras=dict(feature='orange_terracotta', fence='acacia_fence',
                     chimney_trapdoor='oak_trapdoor', banner='cyan_banner'),
         text=dict(wall='White terracotta walls',
                   quoin='Orange terracotta quoins and band',
                   corbel='Acacia stair corbels',
                   roof='Acacia roof',
                   base='Terracotta plinth',
                   feature='Orange terracotta over an oak door, cyan banners')),
    dict(key='endstone', title='J. End stone and warped',
         look='Teal on cream: end stone bricks, warped plank quoins, corbels and roof',
         extras=dict(feature='warped_planks', fence='warped_fence',
                     chimney_trapdoor='dark_oak_trapdoor', banner='purple_banner',
                     mix=[['end_stone_bricks', 0.85], ['end_stone', 0.15]]),
         text=dict(wall='End stone bricks, some plain end stone',
                   quoin='Warped plank quoins and band',
                   corbel='Warped stair corbels',
                   roof='Warped roof (teal)',
                   base='End stone plinth',
                   feature='Warped planks over the door, purple banners')),
    dict(key='purpur', title='K. Purpur and end stone',
         look='Lilac: purpur walls, end stone brick quoins and corbels, purpur roof',
         extras=dict(feature='purpur_pillar', fence='birch_fence',
                     chimney_trapdoor='pale_oak_trapdoor', banner='yellow_banner'),
         text=dict(wall='Purpur block walls',
                   quoin='End stone brick quoins and band',
                   corbel='End stone brick corbels',
                   roof='Purpur roof',
                   base='End stone brick plinth',
                   feature='Purpur pillar over a pale oak door, yellow banners')),
    dict(key='birch', title='L. Birch and spruce',
         look='Nordic: birch plank walls, spruce log quoins, spruce corbels and roof',
         extras=dict(feature='stripped_spruce_log', fence='spruce_fence',
                     chimney_trapdoor='spruce_trapdoor', banner='red_banner'),
         text=dict(wall='Birch plank walls',
                   quoin='Spruce log quoins and band',
                   corbel='Spruce stair corbels',
                   roof='Spruce roof',
                   base='Cobblestone plinth',
                   feature='Stripped spruce over a spruce door, red banners')),
    dict(key='bamboo', title='M. Bamboo',
         look='Bamboo plank walls, green bamboo block quoins, bamboo mosaic roof',
         extras=dict(feature='bamboo_mosaic', fence='bamboo_fence',
                     chimney_trapdoor='oak_trapdoor', banner='red_banner'),
         text=dict(wall='Bamboo plank walls',
                   quoin='Bamboo block quoins and band (green)',
                   corbel='Bamboo stair corbels',
                   roof='Bamboo mosaic roof',
                   base='Bamboo block plinth',
                   feature='Bamboo mosaic over an oak door, red banners')),
    dict(key='moss', title='N. Mossy cobble ruin',
         look='Overgrown: mossy cobblestone, mossy stone brick quoins, mossy cobble roof',
         extras=dict(feature='moss_block', fence='dark_oak_fence',
                     chimney_trapdoor='spruce_trapdoor', banner='green_banner',
                     mix=[['mossy_cobblestone', 0.7], ['cobblestone', 0.3]]),
         text=dict(wall='Mossy cobblestone, 3 in 10 plain cobble',
                   quoin='Mossy stone brick quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Mossy cobblestone roof',
                   base='Moss block plinth',
                   feature='Moss block over a spruce door, green banners')),
    dict(key='seaside', title='O. Blue terracotta seaside',
         look='Dusty blue terracotta walls, white concrete quoins, quartz corbels, spruce roof',
         extras=dict(feature='white_concrete', fence='birch_fence',
                     chimney_trapdoor='pale_oak_trapdoor', banner='white_banner'),
         text=dict(wall='Light blue terracotta walls',
                   quoin='White concrete quoins and band',
                   corbel='Quartz stair corbels',
                   roof='Spruce roof',
                   base='Smooth stone plinth',
                   feature='White concrete over a pale oak door, white banners')),
    dict(key='resin', title='P. Resin brick and pale oak',
         look='Bright orange resin bricks, stripped pale oak quoins, pale oak roof',
         extras=dict(feature='chiseled_resin_bricks', fence='pale_oak_fence',
                     chimney_trapdoor='pale_oak_trapdoor', banner='black_banner'),
         text=dict(wall='Resin brick walls',
                   quoin='Stripped pale oak quoins and band',
                   corbel='Resin brick stair corbels',
                   roof='Pale oak roof',
                   base='Resin block plinth',
                   feature='Chiseled resin bricks over the door, black banners')),
    dict(key='quartz', title='Q. Quartz and dark oak',
         look='Manor: quartz brick walls, dark oak log quoins and corbels, dark oak roof',
         extras=dict(feature='quartz_pillar', fence='dark_oak_fence',
                     chimney_trapdoor='dark_oak_trapdoor', banner='blue_banner',
                     mix=[['quartz_bricks', 0.85], ['quartz_block', 0.15]]),
         text=dict(wall='Quartz bricks, some quartz block',
                   quoin='Dark oak log quoins and band',
                   corbel='Dark oak stair corbels',
                   roof='Dark oak roof',
                   base='Stone brick plinth',
                   feature='Quartz pillar over a dark oak door, blue banners')),
    dict(key='lapis', title='R. Lapis and quartz',
         look='Royal blue: lapis walls, quartz pillar quoins, quartz corbels and roof',
         extras=dict(feature='gold_block', fence='pale_oak_fence',
                     chimney_trapdoor='pale_oak_trapdoor', banner='white_banner'),
         text=dict(wall='Lapis block walls',
                   quoin='Quartz pillar quoins and band',
                   corbel='Quartz stair corbels',
                   roof='Quartz roof (white)',
                   base='Quartz brick plinth',
                   feature='Gold block over an iron door, white banners')),
]
AS_BUILT = dict(key='as_built', title='As built (greymantle)',
                look='Stone bricks (weathered), diorite quoins, deepslate tile roof')


def style_overrides(s, swaps=None):
    """castlekit.style.overrides kwargs for a style dict: its theme, its extras and
    any swaps ({block: block}, castlekit.themes.swap_map)."""
    return themes.look(s['key'], s['extras'], swaps=swaps)


def build(s=None, swaps=None):
    """The module as the ward builds it, in style s (None: as built)."""
    if s is None:
        return T.build()[1]
    with overrides(**style_overrides(s, swaps)):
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
def sheet(tiles, out, cols=COLS, header=HEADER, note=None):
    rows_n = (len(tiles) + cols - 1) // cols
    tile_h = max(im.height for im, *_ in tiles) + TITLE_H
    head_h = 120 if note else 80
    W = 2 * MARGIN + cols * TILE_W + (cols - 1) * GAP
    Hh = 2 * MARGIN + head_h + rows_n * tile_h + (rows_n - 1) * GAP
    sh = Image.new('RGB', (W, Hh), BG)
    d = ImageDraw.Draw(sh)
    d.text((MARGIN, MARGIN), header, font=font(52), fill=INK)
    if note:
        d.text((MARGIN, MARGIN + 66), note, font=font(SUB_FONT + 3, bold=False),
               fill=(90, 88, 84))
    for i, (im, title, sub1, sub2) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = MARGIN + c * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 12, y + 8), title, font=font(TITLE_FONT), fill=INK)
        d.text((x + 12, y + 58), sub1, font=font(SUB_FONT, bold=False), fill=(70, 68, 64))
        d.text((x + 12, y + 92), sub2, font=font(SUB_FONT, bold=False), fill=(70, 68, 64))
        sh.paste(im, (x + (TILE_W - im.width) // 2, y + tile_h - im.height))
    sh.save(out)
    print(f'wrote {out}  {W}x{Hh}')


def pretty(block):
    """'white_concrete' -> 'white concrete'."""
    return block.replace('_', ' ')


def swapped_text(text, swaps):
    """Label texts with each swapped block's name changed to its new block's."""
    out = {}
    for k, t in text.items():
        for old, new in swaps.items():
            for a, b in ((pretty(old).capitalize(), pretty(new).capitalize()),
                         (pretty(old), pretty(new))):
                t = t.replace(a, b)
        out[k] = t
    return out


def tile(w, key):
    """A small iso of w for a sheet, at most TILE_W wide (intermediate, under TILES)."""
    tmp = f'{TILES}/{key}.png'
    render(H.world(w), iso(ISO_VIEW), tmp, scale=TILE_SCALE, style=Style(margin=12))
    im = Image.open(tmp).convert('RGB')
    if im.width > TILE_W:
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
    return im


def split_look(look, width=SUB_CHARS):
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
        a, b = split_look(s['look'])
        tiles.append((tile(w, s['key']), s['title'], a, b))
    sheet(tiles, f'{OUT}/{NAME}_compare.png', note=HEADER_NOTE)

    # ---- material swap demo: the look as themed, then each swap
    key, swaps_list = SWAP_DEMO
    s = next(x for x in STYLES if x['key'] == key)
    i = next(i for i, (x, *_) in enumerate(results) if x is s)
    swap_tiles = [(tiles[i][0], f'{s["title"][:1]}. As themed', f'{key}.theme, no swaps',
                   'White concrete quoins, band and over the door')]
    for tag, title, swaps in swaps_list:
        w = build(s, swaps)
        c = count(w, rmap)
        said = ', '.join(f'{pretty(a)} -> {pretty(b)}' for a, b in swaps.items())
        sw = dict(s, text=swapped_text(s['text'], swaps))
        render(H.world(w), iso(ISO_VIEW), f'{OUT}/{NAME}_{key}_swap_{tag}_iso.png',
               labels=labels(w, rmap, sw, info, g), style=st,
               title=f'Tall tower house, style {s["title"]}, swapped: {said} (proposal)',
               note=f'theme: {key} with swaps {{{", ".join(f"{a!r}: {b!r}" for a, b in swaps.items())}}}. '
                    f'{fmt(sum(c.values()))} blocks in the shell.')
        swap_tiles.append((tile(w, f'{key}_swap_{tag}'), title, f'Swap: {said}',
                           'its stairs and slabs follow'))
    sheet(swap_tiles, f'{OUT}/{NAME}_swap_compare.png', cols=len(swap_tiles), header=HEADER_SWAP)


if __name__ == '__main__':
    main()
