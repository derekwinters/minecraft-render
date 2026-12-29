"""Style candidates: twelve new whole-style looks, each a board of the same four
building types written in Mason, and one overview sheet of all twelve.

    python -m blockrender scenes/style-candidates/boards.py

    out/style_candidates_overview.png      every candidate on one sheet, a tile each
    out/style_candidates_<slug>.png        one board per candidate, labelled
    out/_style_candidates/<slug>.png       the overview's tiles (intermediate)

Every candidate is a folder `<slug>/` here with its Mason theme `<slug>.theme`
and four building files in the YAML form: `house.mason.yaml` (a house),
`tower.mason.yaml` (a tall tower), `hall.mason.yaml` (a hall) and
`gate.mason.yaml` (a wall run with a gate). The building types are the same on
every board so the boards compare; their forms differ, which is the point. Each
building is stamped from its file without its site's grass (blockrender/mason/
stamp.py), the fronts on z 0, side by side, on a strip of the candidate's ground.

The names are working names, invented here. Sources: ESTIMATE = proposed here
(every size below and in the building files is an estimate; nothing was stated
by the user beyond the brief: new whole styles, distinct from greymantle,
palespire and dwarven, written in Mason).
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
NAME = 'style_candidates'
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

# ---------------------------------------------------------------- the candidates
# slug: (name, one-line look, library theme it starts from, ground block,
#        labels: (building, text, blocks to point at, where on the face, side))
# 'where' picks the block among the visible front faces: 'top', 'low' or 'mid'.
CANDIDATES = {
    'sunreach': (
        'Sunreach', 'Sun-baked sandstone: flat roofs, terraces, colonnades and a domed tower.',
        'sandstone', 'sand', [
            ('house', 'House: upper storey set back for a roof terrace', ('smooth_sandstone_slab', 'smooth_sandstone'), 'top', 'left'),
            ('house', 'Porch of cut sandstone columns', ('cut_sandstone',), 'low', 'left'),
            ('house', 'Corners: orange terracotta', ('orange_terracotta',), 'mid', 'left'),
            ('tower', 'Tower: octagon, low dome of smooth sandstone', ('smooth_sandstone_stairs', 'smooth_sandstone_slab'), 'top', 'left'),
            ('tower', 'Walls: sandstone, open window holes', ('sandstone',), 'mid', 'left'),
            ('hall', 'Hall: two-storey portico, flat roof', ('cut_sandstone',), 'top', 'right'),
            ('hall', 'Parapet coped in orange terracotta', ('orange_terracotta_slab', 'orange_terracotta'), 'top', 'right'),
            ('gate', 'Gate: battered wall, crenellated walk', ('sandstone',), 'top', 'right'),
            ('gate', 'Arched passage', ('sandstone_stairs',), 'low', 'right'),
        ]),
    'saltmere': (
        'Saltmere', 'Harbour town: blue and white walls, gables to the water, stone quays.',
        'seaside', 'gravel', [
            ('house', 'House: gable to the water, on a stone quay', ('spruce_stairs',), 'top', 'left'),
            ('house', 'Upper storey: white concrete', ('white_concrete',), 'mid', 'left'),
            ('house', 'Railed birch balcony and porch', ('birch_fence',), 'mid', 'left'),
            ('tower', 'Tower: round harbour light, spruce cone', ('spruce_stairs', 'spruce_slab'), 'top', 'left'),
            ('tower', 'Light blue terracotta band at every floor', ('light_blue_terracotta',), 'mid', 'left'),
            ('hall', 'Hall: boathouse, open to the water', ('birch_log',), 'low', 'right'),
            ('hall', 'Steep spruce gable', ('spruce_stairs',), 'top', 'right'),
            ('gate', 'Gate: sea wall, birch-railed walk', ('birch_fence',), 'mid', 'right'),
            ('gate', 'Towers coped in white concrete', ('white_concrete_slab', 'white_concrete'), 'top', 'right'),
        ]),
    'hearthholm': (
        'Hearthholm', 'Northern timber: spruce and dark oak on cobblestone, steep turf roofs.',
        'birch', 'grass_block', [
            ('house', 'House: half storey, dormers in a turf roof', ('mossy_cobblestone_stairs',), 'top', 'left'),
            ('house', 'Dark oak log posts every 3', ('dark_oak_log',), 'mid', 'left'),
            ('house', 'Fat cobblestone chimney', ('cobblestone',), 'top', 'left'),
            ('tower', 'Tower: jettied timber watch tower, hip roof', ('mossy_cobblestone_stairs',), 'top', 'left'),
            ('tower', 'Walls: spruce planks', ('spruce_planks',), 'mid', 'left'),
            ('hall', 'Hall: longhouse under one huge steep roof', ('mossy_cobblestone_stairs',), 'top', 'right'),
            ('hall', 'Porch on posts along the front', ('spruce_slab', 'spruce_stairs'), 'low', 'right'),
            ('gate', 'Gate: spruce log palisade, fenced walk', ('spruce_log',), 'mid', 'right'),
            ('gate', 'Towers with turf spires', ('mossy_cobblestone_stairs',), 'top', 'right'),
        ]),
    'blossomvale': (
        'Blossomvale', 'Garden style: white calcite, cherry wood, low pink hip roofs, open pavilions.',
        'cherry', 'grass_block', [
            ('house', 'House: one wide storey, railed veranda', ('cherry_fence',), 'mid', 'left'),
            ('house', 'Low cherry hip roof', ('cherry_stairs',), 'top', 'left'),
            ('tower', 'Tower: pagoda, set back every storey', ('cherry_stairs', 'cherry_slab'), 'top', 'left'),
            ('tower', 'Cherry log corners, calcite walls', ('cherry_log',), 'mid', 'left'),
            ('hall', 'Hall: open pavilion on cherry log posts', ('cherry_log',), 'low', 'right'),
            ('hall', 'Quartz podium', ('quartz_block',), 'low', 'right'),
            ('gate', 'Gate: low garden wall, cherry coping', ('cherry_slab',), 'mid', 'right'),
            ('gate', 'Calcite walls', ('calcite',), 'mid', 'right'),
        ]),
    'embergate': (
        'Embergate', 'Ember fortress: nether brick on blackstone, battered, buttressed, crenellated.',
        'nether', 'netherrack', [
            ('house', 'House: battered and buttressed block house', ('red_nether_bricks',), 'low', 'left'),
            ('house', 'Corner pinnacles with lanterns', ('lantern',), 'top', 'left'),
            ('tower', 'Tower: battered keep tower, top on corbels', ('red_nether_brick_stairs', 'red_nether_bricks'), 'top', 'left'),
            ('tower', 'Blackstone foot', ('blackstone',), 'low', 'left'),
            ('hall', 'Hall: towered gate front, portcullis', ('iron_bars',), 'low', 'right'),
            ('hall', 'Crenellated flat roof, polished blackstone deck', ('polished_blackstone_brick_slab',), 'top', 'right'),
            ('gate', 'Gate: big towers, crenellated on corbels', ('nether_bricks',), 'top', 'right'),
            ('gate', 'Red nether brick buttresses', ('red_nether_bricks',), 'low', 'right'),
        ]),
    'mirehollow': (
        'Mirehollow', 'Marsh style: round mud-brick huts on mangrove roots, steep mangrove cones.',
        'mud', 'mud', [
            ('house', 'House: round hut, mangrove cone', ('mangrove_stairs',), 'top', 'left'),
            ('house', 'Raised on mangrove roots', ('mangrove_roots',), 'low', 'left'),
            ('tower', 'Tower: round granary, tall cone', ('mangrove_stairs',), 'top', 'left'),
            ('tower', 'Mud bricks, mangrove band at every floor', ('mangrove_planks',), 'mid', 'left'),
            ('hall', 'Hall: stilt hall, railed deck', ('mangrove_fence',), 'mid', 'right'),
            ('hall', 'Mangrove log posts every 3', ('mangrove_log',), 'mid', 'right'),
            ('gate', 'Gate: mud wall, mangrove-railed walk', ('mangrove_fence',), 'top', 'right'),
            ('gate', 'Towers with mangrove cones', ('mangrove_stairs',), 'top', 'right'),
        ]),
    'kettleford': (
        'Kettleford', 'Copper-and-brick town: tall brick houses, stone bands, green copper roofs.',
        'brick', 'grass_block', [
            ('house', 'House: tall narrow townhouse, three storeys', ('bricks',), 'mid', 'left'),
            ('house', 'Oxidised copper hip roof', ('oxidized_cut_copper_stairs',), 'top', 'left'),
            ('house', 'Quartz window trim', ('quartz_block',), 'mid', 'left'),
            ('tower', 'Tower: clock tower, copper spire on a belfry', ('oxidized_cut_copper_stairs', 'oxidized_cut_copper_slab'), 'top', 'left'),
            ('tower', 'Stone brick band at every floor', ('stone_bricks',), 'mid', 'left'),
            ('hall', 'Hall: market hall, brick colonnade', ('bricks',), 'low', 'right'),
            ('hall', 'Dormers in a copper roof', ('oxidized_cut_copper_stairs',), 'top', 'right'),
            ('gate', 'Gate: brick wall, stone-coped parapet', ('stone_brick_slab',), 'top', 'right'),
            ('gate', 'Towers with copper spires', ('oxidized_cut_copper_stairs',), 'top', 'right'),
        ]),
    'voidcrest': (
        'Voidcrest', 'Arcane style: pale end stone, purpur pillars, octagons, needle spires, a dome.',
        'purpur', 'end_stone', [
            ('house', 'House: octagon, purpur needle spire', ('purpur_stairs',), 'top', 'left'),
            ('house', 'Walls: end stone bricks', ('end_stone_bricks',), 'mid', 'left'),
            ('tower', 'Tower: amethyst finial', ('amethyst_block',), 'top', 'left'),
            ('tower', 'Purpur pillars standing out', ('purpur_pillar',), 'mid', 'left'),
            ('hall', 'Hall: domed temple, drum with openings', ('purpur_block',), 'top', 'right'),
            ('hall', 'Pointed arched windows', ('glass_pane',), 'mid', 'right'),
            ('gate', 'Gate: purpur-coped parapet walk', ('purpur_slab',), 'top', 'right'),
            ('gate', 'Towers with purpur spires', ('purpur_stairs',), 'top', 'right'),
        ]),
    'patinholt': (
        'Patinholt', 'Copper spires: clean deepslate brick, very steep green copper roofs, tall narrow forms.',
        'copper', 'grass_block', [
            ('house', 'House: tall and narrow, gable to the street', ('oxidized_cut_copper_stairs',), 'top', 'left'),
            ('house', 'Dormers in a very steep copper roof', ('oxidized_cut_copper_stairs',), 'mid', 'left'),
            ('house', 'Weathered copper corner strips', ('weathered_cut_copper',), 'mid', 'left'),
            ('tower', 'Tower: slender, copper needle spire', ('oxidized_cut_copper_stairs', 'oxidized_cut_copper_slab'), 'top', 'left'),
            ('tower', 'Copper band at every floor', ('oxidized_cut_copper',), 'mid', 'left'),
            ('hall', 'Hall: copper pilasters standing out', ('weathered_cut_copper',), 'low', 'right'),
            ('hall', 'Slim corner tower with its own spire', ('weathered_cut_copper',), 'top', 'right'),
            ('gate', 'Gate: deepslate wall, square passage', ('deepslate_bricks',), 'low', 'right'),
            ('gate', 'Towers with copper spires', ('oxidized_cut_copper_stairs',), 'top', 'right'),
        ]),
    'sablecourt': (
        'Sablecourt', 'Ceremonial black and gold: polished blackstone, gold quoins and bands, colonnades, tiers.',
        'blackstone', 'smooth_stone', [
            ('house', 'House: symmetrical, gold quoins', ('gold_block',), 'mid', 'left'),
            ('house', 'Gold band at the upper floor', ('gold_block',), 'low', 'left'),
            ('tower', 'Tower: ziggurat, set back every storey', ('polished_blackstone_bricks',), 'top', 'left'),
            ('tower', 'Gold corner pinnacles with lanterns', ('lantern',), 'top', 'left'),
            ('hall', 'Hall: giant colonnade, two storeys tall', ('polished_blackstone',), 'low', 'right'),
            ('hall', 'Gold quoins at the corners', ('gold_block',), 'mid', 'right'),
            ('gate', 'Gate: smooth blackstone wall, coped walk', ('polished_blackstone_brick_slab',), 'top', 'right'),
            ('gate', 'Gold keystone over the gate', ('gold_block',), 'mid', 'right'),
        ]),
    'azurhold': (
        'Azurhold', 'Royal palace: lapis blue and quartz white, porticoes, pediments, tiered domed towers.',
        'lapis', 'grass_block', [
            ('house', 'House: villa with a quartz portico', ('quartz_pillar',), 'low', 'left'),
            ('house', 'Low quartz hip roof', ('quartz_stairs',), 'top', 'left'),
            ('tower', 'Tower: tiered, set back every 2 storeys', ('lapis_block',), 'mid', 'left'),
            ('tower', 'Quartz cone dome, gold finial', ('gold_block',), 'top', 'left'),
            ('hall', 'Hall: temple front, quartz pediment', ('quartz_stairs',), 'top', 'right'),
            ('hall', 'Two-storey portico of quartz pillars', ('quartz_pillar',), 'low', 'right'),
            ('gate', 'Gate: lapis wall, quartz-ringed arch', ('quartz_block', 'quartz_stairs'), 'low', 'right'),
            ('gate', 'Towers with quartz caps', ('quartz_stairs',), 'top', 'right'),
        ]),
    'capwold': (
        'Capwold', 'Fungal style: cream end stone stalks under wide flat teal warped caps.',
        'endstone', 'end_stone', [
            ('house', 'House: round, under a wide warped cap', ('warped_stairs', 'warped_slab', 'warped_planks'), 'top', 'left'),
            ('house', 'Raised on a warped plinth', ('warped_planks',), 'low', 'left'),
            ('tower', 'Tower: thin round stalk, mushroom cap', ('warped_stairs', 'warped_slab', 'warped_planks'), 'top', 'left'),
            ('tower', 'End stone bricks, warped bands', ('end_stone_bricks',), 'mid', 'left'),
            ('hall', 'Hall: low warped hip on corbels', ('warped_slab', 'warped_planks'), 'top', 'right'),
            ('hall', 'Warped posts every 3', ('warped_planks',), 'mid', 'right'),
            ('gate', 'Gate: end stone wall, warped-railed walk', ('warped_fence',), 'top', 'right'),
            ('gate', 'Towers with warped caps', ('warped_stairs',), 'top', 'right'),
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
    return [L(text, face_point(w, spans[kind], names, where), side=side)
            for kind, text, names, where, side in CANDIDATES[slug][4]]


def cam():
    return iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)


def board(slug):
    name, line, base, *_ = CANDIDATES[slug]
    w, spans = board_world(slug)
    note = (f'Left to right: house, tower, hall, gate (the same four types on every board). '
            f'Mason theme {slug}.theme, starting from the library theme {base}; '
            f'files in scenes/style-candidates/{slug}/.')
    render(w, cam(), f'{OUT}/{NAME}_{slug}.png', title=f'{name} (style candidate): {line}', note=note,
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
    d.text((SHEET_MARGIN, SHEET_MARGIN), 'Style candidates: twelve new whole-style looks', font=font(54), fill=INK)
    d.text((SHEET_MARGIN, SHEET_MARGIN + 70),
           'Each tile: house, tower, hall and gate, written in Mason in that style. '
           'Working names; one board per candidate follows.',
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
