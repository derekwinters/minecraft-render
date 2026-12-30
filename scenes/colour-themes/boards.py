"""Colour theme ideas: twelve palettes kept for future styles, each a Mason theme
shown on the same four placeholder buildings, and one overview sheet of all twelve.

    python -m blockrender scenes/colour-themes/boards.py

    out/colour_themes_overview.png      every theme on one sheet, a tile each
    out/colour_themes_<slug>.png        one board per theme, its materials labelled
    out/_colour_themes/<slug>.png       the overview's tiles (intermediate)

Every theme is a folder `<slug>/` here with its Mason theme `<slug>.theme` and
four building files in the YAML form: `house.mason.yaml`, `tower.mason.yaml`,
`hall.mason.yaml` and `gate.mason.yaml` (a wall run with a gate). The buildings
only show the colours; their shapes are placeholders, not settled building
styles. Each is stamped from its file without its site's grass
(blockrender/mason/stamp.py), the fronts on z 0, side by side, on a strip of
the theme's ground.

The names are working names, invented here. Sources: ESTIMATE = proposed here
(every size below and in the building files is an estimate).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, L, Style   # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402
from blockrender.mason.stamp import stamp, stamped     # noqa: E402

OUT = 'out'
NAME = 'colour_themes'
TILES = f'{OUT}/_{NAME}'

# ---------------------------------------------------------------- layout (ESTIMATE, view only)
BUILDINGS = ('house', 'tower', 'hall', 'gate')   # the same four types on every board, left to right
GAP = 5                  # ESTIMATE: blocks of ground between neighbours
MARGIN = 3               # ESTIMATE: ground round the row
ISO_YAW = 38             # ESTIMATE: turned a little toward the front, so the fronts read
ISO_PITCH = 26           # ESTIMATE
BOARD_SCALE = 20         # ESTIMATE: px per block on a board
MIN_LONG = 2000          # px on a board's long side
LABEL_SIZE = 22          # ESTIMATE: label font px
TILE_W = 980             # ESTIMATE: overview tile width, px
SHEET_COLS = 3           # ESTIMATE: overview columns (12 tiles, 3 x 4)
SHEET_GAP = 28           # ESTIMATE: px
SHEET_MARGIN = 44        # ESTIMATE: px
TILE_HEAD = 136          # ESTIMATE: px for a tile's name and its look (up to two lines)
STYLE = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30)

# ---------------------------------------------------------------- the colour themes
# slug: (name, the colours in one line, library theme it starts from, ground block,
#        labels: (text, blocks to point at, where on the face[, building]))
# Each label names a material of the palette; it points at the first building
# (house, tower, hall, gate) that shows that block, in the order the labels are
# given, house and tower labels on the left, hall and gate labels on the right.
# 'where' picks the block among the visible faces: 'top', 'low' or 'mid'.
CANDIDATES = {
    'sunreach': (
        'Sunreach', 'Warm sand: sandstone, smooth sandstone and orange terracotta.',
        'sandstone', 'sand', [
            ('Walls: sandstone', ('sandstone',), 'mid'),
            ('Corners: orange terracotta', ('orange_terracotta',), 'mid', 'house'),
            ('Roofs: smooth sandstone', ('smooth_sandstone_stairs', 'smooth_sandstone_slab'), 'top'),
            ('Foot and trim: cut sandstone', ('cut_sandstone',), 'low'),
            ('Coping: orange terracotta', ('orange_terracotta',), 'top', 'hall'),
        ]),
    'saltmere': (
        'Saltmere', 'Harbour blue and white: light blue terracotta, white concrete, spruce.',
        'seaside', 'gravel', [
            ('Walls: light blue terracotta', ('light_blue_terracotta',), 'mid'),
            ('White concrete corners and upper storeys', ('white_concrete',), 'mid'),
            ('Roofs: spruce', ('spruce_stairs',), 'top'),
            ('Railings and posts: birch', ('birch_fence', 'birch_log'), 'mid'),
            ('Foot: smooth stone', ('smooth_stone',), 'low'),
        ]),
    'hearthholm': (
        'Hearthholm', 'Dark timber and turf: spruce, dark oak, cobblestone, mossy green roofs.',
        'birch', 'grass_block', [
            ('Walls: spruce planks', ('spruce_planks',), 'mid'),
            ('Posts: dark oak logs', ('dark_oak_log',), 'mid'),
            ('Roofs: mossy cobblestone (turf)', ('mossy_cobblestone_stairs',), 'top'),
            ('Foot and chimneys: cobblestone', ('cobblestone',), 'low'),
            ('Palisade: spruce logs', ('spruce_log',), 'mid'),
        ]),
    'blossomvale': (
        'Blossomvale', 'Blossom white and pink: calcite, quartz and cherry.',
        'cherry', 'grass_block', [
            ('Walls: calcite', ('calcite',), 'mid'),
            ('Posts and corners: cherry logs', ('cherry_log',), 'mid'),
            ('Roofs: cherry', ('cherry_stairs', 'cherry_slab'), 'top'),
            ('Podium and foot: quartz', ('quartz_block',), 'low'),
            ('Railings: cherry fence', ('cherry_fence',), 'mid'),
        ]),
    'embergate': (
        'Embergate', 'Ember red and black: nether bricks, red nether bricks, blackstone.',
        'nether', 'netherrack', [
            ('Walls: nether bricks', ('nether_bricks',), 'mid'),
            ('Accents: red nether bricks', ('red_nether_bricks',), 'mid'),
            ('Foot: blackstone', ('blackstone',), 'low'),
            ('Roof decks: polished blackstone bricks', ('polished_blackstone_brick_slab',), 'top'),
            ('Lanterns (glow kept subtle)', ('lantern',), 'top'),
        ]),
    'mirehollow': (
        'Mirehollow', 'Marsh brown and red: mud bricks, packed mud, mangrove.',
        'mud', 'mud', [
            ('Walls: mud bricks', ('mud_bricks',), 'mid'),
            ('Roofs: mangrove', ('mangrove_stairs',), 'top'),
            ('Plinths: mangrove roots', ('mangrove_roots',), 'low'),
            ('Bands and trim: mangrove planks', ('mangrove_planks',), 'mid'),
            ('Posts: mangrove logs', ('mangrove_log',), 'mid'),
        ]),
    'kettleford': (
        'Kettleford', 'Red brick and green copper: bricks, stone bricks, quartz, oxidised copper.',
        'brick', 'grass_block', [
            ('Walls: bricks', ('bricks',), 'mid'),
            ('Roofs: oxidised cut copper', ('oxidized_cut_copper_stairs',), 'top'),
            ('Trim: quartz', ('quartz_block',), 'mid'),
            ('Bands and foot: stone bricks', ('stone_bricks',), 'mid'),
            ('Corners: polished andesite', ('polished_andesite',), 'mid'),
        ]),
    'voidcrest': (
        'Voidcrest', 'Pale yellow and lilac: end stone bricks and purpur.',
        'purpur', 'end_stone', [
            ('Walls: end stone bricks', ('end_stone_bricks',), 'mid'),
            ('Roofs: purpur', ('purpur_stairs',), 'top'),
            ('Corners: purpur pillars', ('purpur_pillar',), 'mid'),
            ('Foot and bands: purpur blocks', ('purpur_block',), 'low'),
            ('Finial: amethyst', ('amethyst_block',), 'top'),
        ]),
    'patinholt': (
        'Patinholt', 'Dark slate and verdigris: deepslate bricks and oxidised copper.',
        'copper', 'grass_block', [
            ('Walls: deepslate bricks', ('deepslate_bricks',), 'mid'),
            ('Roofs: oxidised cut copper', ('oxidized_cut_copper_stairs',), 'top'),
            ('Corners and trim: weathered cut copper', ('weathered_cut_copper',), 'mid'),
            ('Foot: polished deepslate', ('polished_deepslate',), 'low'),
            ('Bands: oxidised cut copper', ('oxidized_cut_copper',), 'mid'),
        ]),
    'sablecourt': (
        'Sablecourt', 'Black and gold: polished blackstone bricks and gold blocks.',
        'blackstone', 'smooth_stone', [
            ('Walls: polished blackstone bricks', ('polished_blackstone_bricks',), 'mid'),
            ('Quoins and bands: gold blocks', ('gold_block',), 'mid'),
            ('Foot: blackstone', ('blackstone',), 'low'),
            ('Columns and trim: polished blackstone', ('polished_blackstone',), 'low'),
            ('Lanterns (glow kept subtle)', ('lantern',), 'top'),
        ]),
    'azurhold': (
        'Azurhold', 'Royal blue and white: lapis, quartz and a touch of gold.',
        'lapis', 'grass_block', [
            ('Walls: lapis', ('lapis_block',), 'mid'),
            ('Corners and columns: quartz pillars', ('quartz_pillar',), 'mid'),
            ('Roofs: quartz', ('quartz_stairs',), 'top'),
            ('Foot: quartz bricks', ('quartz_bricks',), 'low'),
            ('Finial: gold', ('gold_block',), 'top'),
        ]),
    'capwold': (
        'Capwold', 'Teal on cream: end stone bricks and warped wood.',
        'endstone', 'end_stone', [
            ('Walls: end stone bricks', ('end_stone_bricks',), 'mid'),
            ('Roofs: warped', ('warped_stairs', 'warped_slab'), 'top'),
            ('Plinths, posts and bands: warped planks', ('warped_planks',), 'low'),
            ('Railings: warped fence', ('warped_fence',), 'mid'),
            ('Foot: end stone', ('end_stone',), 'low'),
        ]),
}


def board_world(slug):
    """The four buildings of a candidate side by side, fronts on z 0, on its
    ground -> (World, {building: (x0, x1)})."""
    ground = CANDIDATES[slug][3]
    w = World()
    spans, cursor = {}, 0
    for kind in BUILDINGS:
        path = os.path.join(HERE, slug, f'{kind}.mason.yaml')
        bw, b = stamped(path)
        (x0, _, z0), (x1, _, _) = bw.bounds()
        front = min(z for (_, y, z) in bw.blocks if y >= 0)
        dx = cursor - x0
        stamp(w, path, at=(dx, 0, -front))
        spans[kind] = (cursor, cursor + x1 - x0)
        cursor += x1 - x0 + 1 + GAP
    (bx0, _, bz0), (bx1, _, bz1) = w.bounds()
    for x in range(bx0 - MARGIN, bx1 + MARGIN + 1):
        for z in range(min(bz0, 0) - MARGIN, bz1 + MARGIN + 1):
            if (x, -1, z) not in w:
                w.put(x, -1, z, ground)
    return w, spans


def face_point(w, span, names, where):
    """A world point on a visible face of one of `names` within the building's
    x span. 'top': the top face of the highest block with nothing over it,
    the front-most of those; 'low' and 'mid': the front face (nothing in front
    of it) of a low block or one at the middle height."""
    x0, x1 = span
    cands = [(x, y, z) for (x, y, z), b in w.items()
             if b.name in names and x0 <= x <= x1 and y >= 0]
    if not cands:
        raise SystemExit(f'no {names} in x {x0}..{x1}')
    cx = (x0 + x1) / 2
    if where == 'top':
        tops = [p for p in cands if (p[0], p[1] + 1, p[2]) not in w] or cands
        x, y, z = min(tops, key=lambda p: (-p[1], p[2], abs(p[0] - cx)))
        return (x + 0.5, y + 1, z + 0.5)
    front = [p for p in cands if (p[0], p[1], p[2] - 1) not in w] or cands
    ys = sorted(p[1] for p in front)
    target = ys[0] if where == 'low' else ys[len(ys) // 2]
    x, y, z = min(front, key=lambda p: (abs(p[1] - target), p[2], abs(p[0] - cx)))
    return (x + 0.5, y + 0.5, z)


def labels(slug, w, spans):
    """One label per material: pointed at a building that shows the block,
    the buildings taken in turn so the labels spread along the row."""
    out = []
    for i, (text, names, where, *only) in enumerate(CANDIDATES[slug][4]):
        order = only or BUILDINGS[i % len(BUILDINGS):] + BUILDINGS[:i % len(BUILDINGS)]
        for kind in order:
            x0, x1 = spans[kind]
            if any(b.name in names and x0 <= x <= x1 and y >= 0 for (x, y, z), b in w.items()):
                break
        side = 'left' if kind in ('house', 'tower') else 'right'
        out.append(L(text, face_point(w, spans[kind], names, where), side=side))
    return out


def cam():
    return iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)


def board(slug):
    name, line, base, *_ = CANDIDATES[slug]
    w, spans = board_world(slug)
    note = (f'Mason theme {slug}.theme (from the library theme {base}), shown on a house, tower, hall and '
            f'gate. The shapes are placeholders, not a building style. Files in scenes/colour-themes/{slug}/.')
    render(w, cam(), f'{OUT}/{NAME}_{slug}.png', title=f'{name} (colour theme idea): {line}', note=note,
           scale=BOARD_SCALE, min_long_side=MIN_LONG, style=STYLE, labels=labels(slug, w, spans), refine=True)
    return w


def tile(slug, w):
    path = f'{TILES}/{slug}.png'
    render(w, cam(), path, scale=BOARD_SCALE, style=Style(margin=10, ao=0.30))
    im = Image.open(path).convert('RGB')
    if im.width != TILE_W:
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
    return im


def overview(tiles):
    rows = (len(tiles) + SHEET_COLS - 1) // SHEET_COLS
    tile_h = max(im.height for im, *_ in tiles) + TILE_HEAD
    head = 128
    W = 2 * SHEET_MARGIN + SHEET_COLS * TILE_W + (SHEET_COLS - 1) * SHEET_GAP
    H = 2 * SHEET_MARGIN + head + rows * tile_h + (rows - 1) * SHEET_GAP
    sh = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sh)
    d.text((SHEET_MARGIN, SHEET_MARGIN), 'Colour theme ideas: twelve palettes for future styles', font=font(54), fill=INK)
    d.text((SHEET_MARGIN, SHEET_MARGIN + 70),
           'Each tile: one Mason theme shown on a house, tower, hall and gate; the shapes are placeholders. '
           'Working names.',
           font=font(26, bold=False), fill=(90, 88, 84))
    for i, (im, title, line) in enumerate(tiles):
        r, c = divmod(i, SHEET_COLS)
        x = SHEET_MARGIN + c * (TILE_W + SHEET_GAP)
        y = SHEET_MARGIN + head + r * (tile_h + SHEET_GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), title, font=font(40), fill=INK)
        sub = font(24, bold=False)
        words, rows = line.split(' '), ['']
        for word in words:                       # wrap the look to the tile's width
            test = (rows[-1] + ' ' + word).strip()
            if d.textlength(test, font=sub) > TILE_W - 28 and rows[-1]:
                rows.append(word)
            else:
                rows[-1] = test
        for k, row in enumerate(rows[:2]):
            d.text((x + 14, y + 62 + 32 * k), row, font=sub, fill=(70, 68, 64))
        sh.paste(im, (x, y + tile_h - im.height))
    out = f'{OUT}/{NAME}_overview.png'
    sh.save(out)
    print(f'wrote {out}  {W}x{H}')


def main():
    os.makedirs(TILES, exist_ok=True)
    tiles = []
    for slug, (name, line, *_rest) in CANDIDATES.items():
        w = board(slug)
        tiles.append((tile(slug, w), name, line))
    overview(tiles)


if __name__ == '__main__':
    main()
