"""The Greymantle food farm: 15 crop plots in one row plus the sweet berry bed on the
back wall (16 plots, 16 different crops), on the 1 x 3 chunk strip 166..168, -11.

    python -m blockrender scenes/modular-castle/food_farm.py

Writes, in out/: food_farm_iso_front.png, _iso_back.png, _iso_gate.png, _iso_west.png, _iso_east.png,
_plan_top.png (crops as stand-in colours), _front.png, _section.png.
3D files: food_farm_export.py.

FRAME. Library frame = the plot's local frame = the world's, shifted: x east (0..47), y up
(0 = ground layer, world Y 92; walking level Y 93), z into the farm = south (0 = north edge).
The gate faces north (z = 0 side); the back (south) wall is z = 14..15. World X = 2656 + x,
Y = 92 + y, Z = -176 + z (Placement, no rotation or mirror). So the renders' left is WEST,
as in the game (the 2D renders draw +x to the right).

SOURCES: USER = stated by the user or the approved plan D, WARD = ward_map.md,
RULE = Minecraft rule, ESTIMATE = my proposal (change freely, they are all up here).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out/food_farm'

# ---------------------------------------------------------------- site
CHUNKS = ((166, -11), (167, -11), (168, -11))     # WARD: 1 x 3 strip, plots (1,3)+(2,3)+(3,3)
FARM_W = 48               # WARD: footprint X, 3 chunks
FARM_D = 16               # WARD: footprint Z, 1 chunk
PASTE = (2656, 92, -176)  # WARD: paste corner (min X, Y, Z) = x 0, y 0, z 0
WALK_Y = 93               # WARD: walking level (ground layer Y 92 below it)
BORDER = 2                # USER: 2-block lane round the plot (usable 44 x 12)
CURTAIN_T = 2             # ESTIMATE: curtain 4 thick centred on the seam: 2 inside the plot
CURTAIN_H = 5             # ESTIMATE: context only, curtain height shown in the renders
TOWER_H = 8              # ESTIMATE: context only
CORNER_TOWER = (44, 47, 12, 15)   # WARD: corner_br footprint X 2700..2707 -> x 44..47, z 12..15
SEAM_TOWER = (14, 17, 14, 15)     # WARD: seam_back X 2670..2673 -> x 14..17 (z 14..15 is in the plot)
NOTCH = (44, 45, 12, 13)          # USER/WARD: 2 x 2 left empty where the corner tower stands in the usable area

IX0, IX1 = BORDER, FARM_W - 1 - BORDER            # usable x 2..45
IZ0, IZ1 = BORDER, FARM_D - 1 - BORDER            # usable z 2..13

# ---------------------------------------------------------------- layout (x across, z deep)
PLOT_W = 2                # USER: each crop plot 2 wide ...
PLOT_L = 8                # USER: ... and 8 long (16 cells)
PATH_Z = (2, 3)           # USER: 2-wide main path (east-west) behind the gate fence
PLOT_Z = (4, 11)          # ESTIMATE: the 8-long plots, z 4..11
SOUTH_Z = (12, 13)        # ESTIMATE: south strip: service bay, south walk, berry bed (2 deep)
GATE_X = (23, 24)         # USER: 2-wide gate in the middle of the north side
FENCE_Z = 1               # WARD plan D: oak fence row on the inner lane row (north) ...
FENCE_X = 1               # ... and column (west)
WATER_W = 1               # ESTIMATE: 1-wide water channels
HYDRATE = 4               # RULE: water hydrates farmland up to 4 blocks away (square, same level)
CANE_H = 3                # ESTIMATE: sugar cane stalk height
BAMBOO_H = 8              # ESTIMATE: bamboo height (it keeps growing in play, up to 12 to 16)
COCOA_POSTS = ((0, 1), (1, 2), (0, 5), (1, 6))    # USER: 4 jungle posts, (column, row) in the plot
COCOA_POST_H = 3          # ESTIMATE: 3-high posts, a pod on each of 2 sides per level = 24 pods
LANTERN_POST = 2          # ESTIMATE: oak fence rows under a lantern (as the wards' lantern posts)
PITCHER_H = 2             # RULE: pitcher plant is 2 tall

# Strips across x: (kind, x0, x1). 'P' plots (name from PLOTS), 'W' water, 'G' path.
# Eight channels; the plots flank them. WARD/USER: 16 crops, each its own plot.
COLS = [
    ('W', 2, 2),          # west-edge channel: cane's west water
    ('P', 3, 4), ('W', 5, 5), ('P', 6, 7),       # sugar cane (water both sides) | cactus
    ('P', 8, 9), ('W', 10, 10), ('P', 11, 12),   # wheat | carrots
    ('G', 13, 13),
    ('P', 14, 15), ('W', 16, 16), ('P', 17, 18),  # potatoes | beetroot
    ('P', 19, 20), ('W', 21, 21), ('P', 22, 23),  # torchflower | pitcher plant
    ('G', 24, 24),
    ('P', 25, 26), ('W', 27, 27), ('P', 28, 29),  # pumpkin | melon
    ('P', 30, 31), ('W', 32, 32), ('P', 33, 34),  # dye flowers | nether wart
    ('G', 35, 35),
    ('P', 36, 37), ('W', 38, 38), ('P', 39, 40),  # mushrooms | cocoa
    ('G', 41, 42),        # 2-wide path down to the berry bed
    ('W', 43, 43), ('P', 44, 45),                 # bamboo, by the east curtain
]
PLOTS = ['sugar_cane', 'cactus', 'wheat', 'carrots', 'potatoes', 'beetroots', 'torchflower',
         'pitcher_plant', 'pumpkin', 'melon', 'flowers', 'nether_wart', 'mushrooms', 'cocoa', 'bamboo']
BERRY_BED = (36, 43, 12, 13)   # USER: sweet berries 8 x 2 along the back (south) wall
SERVICE = (3, 12, 12, 13)      # ESTIMATE: service bay: composters, chest, barrel, crafting table
SOUTH_WALK = (14, 35, 12, 13)  # ESTIMATE: 2-wide south walk between the service bay and the berries

TITLE = {'sugar_cane': 'Sugar cane', 'cactus': 'Cactus', 'wheat': 'Wheat', 'carrots': 'Carrots',
         'potatoes': 'Potatoes', 'beetroots': 'Beetroot', 'torchflower': 'Torchflower',
         'pitcher_plant': 'Pitcher plant', 'pumpkin': 'Pumpkin', 'melon': 'Melon',
         'flowers': 'Dye flowers', 'nether_wart': 'Nether wart', 'mushrooms': 'Mushrooms',
         'cocoa': 'Cocoa', 'bamboo': 'Bamboo', 'sweet_berries': 'Sweet berries'}
GROUND = {'sugar_cane': 'sand', 'cactus': 'sand', 'wheat': 'farmland', 'carrots': 'farmland',
          'potatoes': 'farmland', 'beetroots': 'farmland', 'torchflower': 'farmland',
          'pitcher_plant': 'farmland', 'pumpkin': 'farmland', 'melon': 'farmland',
          'flowers': 'dirt', 'nether_wart': 'soul_sand', 'mushrooms': 'podzol', 'cocoa': 'dirt',
          'bamboo': 'dirt', 'sweet_berries': 'dirt'}
FLOWER_MIX = ['poppy', 'dandelion', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy',
              'red_tulip', 'blue_orchid']

STYLE = Style(label_size=26)
ISO_SCALE = 34
PLAN_SCALE = 44


def in_notch(x, z):
    return NOTCH[0] <= x <= NOTCH[1] and NOTCH[2] <= z <= NOTCH[3]


def plot_boxes():
    """{crop: (x0, x1)} for the 15 row plots, in COLS order."""
    ps = [c for c in COLS if c[0] == 'P']
    assert len(ps) == len(PLOTS) == 15
    return {n: (c[1], c[2]) for n, c in zip(PLOTS, ps)}


def check():
    """Layout assertions: columns tile the usable width, water hydrates every crop plot."""
    xs = []
    for _, a, b in COLS:
        xs += list(range(a, b + 1))
    assert xs == list(range(IX0, IX1 + 1)), 'columns must tile x 2..45 exactly'
    for k, a, b in COLS:
        if k == 'P':
            assert b - a + 1 == PLOT_W
    assert PLOT_Z[1] - PLOT_Z[0] + 1 == PLOT_L
    assert len(PLOTS) + 1 == 16 and len(set(PLOTS)) == 15, '16 plots, each a different crop'
    assert COLS[0][0] == 'W' and PATH_Z[1] + 1 == PLOT_Z[0] and PLOT_Z[1] + 1 == SOUTH_Z[0]
    assert SOUTH_Z[1] == IZ1 and GATE_X[1] - GATE_X[0] + 1 == 2
    assert GATE_X[0] + GATE_X[1] == FARM_W - 1, 'gate is in the middle of the north side'
    water = {(x, z) for k, a, b in COLS if k == 'W' for x in range(a, b + 1)
             for z in range(PLOT_Z[0], PLOT_Z[1] + 1)}
    cells = {}
    for name, (a, b) in plot_boxes().items():
        cells[name] = [(x, z) for x in range(a, b + 1) for z in range(PLOT_Z[0], PLOT_Z[1] + 1)]
    cells['sweet_berries'] = [(x, z) for x in range(BERRY_BED[0], BERRY_BED[1] + 1)
                              for z in range(BERRY_BED[2], BERRY_BED[3] + 1)]
    for name, cs in cells.items():
        assert len(cs) == 16, (name, len(cs))
        for x, z in cs:
            d = min(max(abs(x - wx), abs(z - wz)) for wx, wz in water)
            assert d <= HYDRATE, f'{name} cell {x},{z}: nearest water {d} blocks (max {HYDRATE})'
    # sugar cane: water next to every column (cane needs water on a side of its base block)
    a, b = plot_boxes()['sugar_cane']
    assert (a - 1, PLOT_Z[0]) in water and (b + 1, PLOT_Z[0]) in water
    assert not any(in_notch(x, z) for cs in cells.values() for x, z in cs)
    assert BERRY_BED[1] < NOTCH[0] and SERVICE[1] < SOUTH_WALK[0] and SOUTH_WALK[1] < BERRY_BED[0]
    return water, cells


def build():
    """(world, info). info: 'water', 'cells', 'ctx' (context positions: curtain and towers)."""
    water, cells = check()
    w = World()
    ctx = set()
    Y = 1   # crops sit on the ground layer, y 1

    # ---- ground layer: gravel lanes, paths, plots
    for x in range(FARM_W - CURTAIN_T):
        for z in range(FARM_D - CURTAIN_T):
            if in_notch(x, z):
                continue
            w.put(x, 0, z, 'gravel')                       # the 2-wide lane border (and default)
    for x in range(IX0, IX1 + 1):
        for z in range(IZ0, IZ1 + 1):
            if not in_notch(x, z):
                w.put(x, 0, z, 'dirt_path')
    for z in range(0, BORDER):                             # gate path through the lane
        for x in range(GATE_X[0], GATE_X[1] + 1):
            w.put(x, 0, z, 'dirt_path')
    for x, z in water:
        w.put(x, 0, z, 'water')
    box = plot_boxes()
    for name, (a, b) in box.items():
        for x in range(a, b + 1):
            for z in range(PLOT_Z[0], PLOT_Z[1] + 1):
                w.put(x, 0, z, GROUND[name])
    # farmland stays dirt-coloured under dye flowers / cocoa / bamboo: plain dirt (not tilled)

    def row(name):
        a, b = box[name]
        return [(x, z) for z in range(PLOT_Z[0], PLOT_Z[1] + 1) for x in range(a, b + 1)]

    # ---- crops (ages are mature: the library defaults)
    for name in ('wheat', 'carrots', 'potatoes', 'beetroots'):
        for x, z in row(name):
            w.put(x, Y, z, name)
    for name in ('torchflower',):
        for x, z in row(name):
            w.put(x, Y, z, 'torchflower')
    for x, z in row('pitcher_plant'):
        w.put(x, Y, z, 'pitcher_plant')
        w.put(x, Y + 1, z, 'pitcher_plant', half='upper')
    for name, stem, fruit in (('pumpkin', 'pumpkin_stem', 'pumpkin'), ('melon', 'melon_stem', 'melon')):
        a, _ = box[name]
        for x, z in row(name):                              # stems on every other cell, dirt between
            if (x - a + z - PLOT_Z[0]) % 2 == 0:
                w.put(x, Y, z, stem)
            else:
                w.put(x, 0, z, 'dirt')                      # free dirt for the fruit (it grows on dirt)
    for i, (x, z) in enumerate(row('flowers')):
        w.put(x, Y, z, FLOWER_MIX[(x + 2 * z) % len(FLOWER_MIX)])
    for x, z in row('nether_wart'):
        w.put(x, Y, z, 'nether_wart')
    a, _ = box['cactus']
    for x, z in row('cactus'):                              # 8 cacti, staggered: none touch sideways
        if (x - a + z - PLOT_Z[0]) % 2 == 0:
            w.put(x, Y, z, 'cactus')
    a, _ = box['mushrooms']
    for x, z in row('mushrooms'):
        w.put(x, Y, z, 'red_mushroom' if (x - a + z - PLOT_Z[0]) % 2 == 0 else 'brown_mushroom')
    a, _ = box['sugar_cane']
    for x, z in row('sugar_cane'):
        for h in range(CANE_H):
            w.put(x, Y + h, z, 'sugar_cane')
    a, _ = box['bamboo']
    for x, z in row('bamboo'):
        for h in range(BAMBOO_H):
            w.put(x, Y + h, z, 'bamboo')
    a, _ = box['cocoa']
    for c, r in COCOA_POSTS:
        x, z = a + c, PLOT_Z[0] + r
        for h in range(COCOA_POST_H):
            w.put(x, Y + h, z, 'jungle_log')
            for dz in (-1, 1):                              # pods N and S, facing the log
                w.put(x, Y + h, z + dz, 'cocoa', facing='+z' if dz < 0 else '-z', age=2)
    for x in range(BERRY_BED[0], BERRY_BED[1] + 1):
        for z in range(BERRY_BED[2], BERRY_BED[3] + 1):
            w.put(x, 0, z, 'dirt')
            w.put(x, Y, z, 'sweet_berry_bush')

    # ---- service bay (south-west): composters, chest, barrel, crafting table, lantern post
    sx0, _, sz0, sz1 = SERVICE
    for i, name in enumerate(('composter', 'composter')):
        w.put(sx0 + i, 0, sz1, 'oak_planks')
        w.put(sx0 + i, Y, sz1, name)
    w.put(sx0 + 3, Y, sz1, 'chest', facing='-z')
    w.put(sx0 + 4, Y, sz1, 'barrel')
    w.put(sx0 + 5, Y, sz1, 'crafting_table')
    for x in range(sx0, SERVICE[1] + 1):
        for z in range(sz0, sz1 + 1):
            if w.get(x, 0, z) is not None and w.get(x, 0, z).name == 'dirt_path':
                w.put(x, 0, z, 'coarse_dirt')

    # ---- fence: north row (gate gap) and west column
    for x in range(FENCE_X, FARM_W - CURTAIN_T):
        if GATE_X[0] <= x <= GATE_X[1]:
            w.put(x, Y, FENCE_Z, 'oak_fence_gate', axis='x', facing='-z')
        else:
            w.put(x, Y, FENCE_Z, 'oak_fence')
    for z in range(FENCE_Z + 1, FARM_D - CURTAIN_T):
        w.put(FENCE_X, Y, z, 'oak_fence')

    # ---- lantern posts on the path columns (N and S ends) and at the gate
    posts = [(13, PLOT_Z[0]), (13, PLOT_Z[1]), (24, PLOT_Z[0]), (24, PLOT_Z[1]),
             (35, PLOT_Z[0]), (35, PLOT_Z[1]), (41, PLOT_Z[0]), (42, PLOT_Z[1]),
             (GATE_X[0] - 1, FENCE_Z), (GATE_X[1] + 1, FENCE_Z)]
    for x, z in posts:
        for h in range(LANTERN_POST):
            w.put(x, Y + h, z, 'oak_fence')
        w.put(x, Y + LANTERN_POST, z, 'lantern')

    # ---- context (not exported): back and east curtain, corner tower, seam tower
    def ctx_box(x0, x1, z0, z1, h):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(0, h):
                    w.put(x, y, z, 'stone_bricks')
                    ctx.add((x, y, z))
    ctx_box(0, FARM_W - 1, FARM_D - CURTAIN_T, FARM_D - 1, CURTAIN_H)       # south wall, z 14..15
    ctx_box(FARM_W - CURTAIN_T, FARM_W - 1, 0, FARM_D - 1, CURTAIN_H)       # east wall, x 46..47
    ctx_box(CORNER_TOWER[0], CORNER_TOWER[1], CORNER_TOWER[2], CORNER_TOWER[3], TOWER_H)
    ctx_box(SEAM_TOWER[0], SEAM_TOWER[1], SEAM_TOWER[2], SEAM_TOWER[3], TOWER_H)
    return w, {'water': water, 'cells': cells, 'ctx': ctx}


def farm_only(w, ctx):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if p not in ctx}
    return out


# ================================================================ renders
def P(x, y, z):
    return (x, y, z)


def mid(name):
    a, b = plot_boxes()[name]
    return (a + b + 1) / 2


def labels_iso():
    zc = PLOT_Z[0] + 4
    return [
        L('Service bay', P(5, 1.5, 13.5), 'left'),
        L('Sugar cane, cactus, wheat, carrots (west end)', P(mid('wheat'), 1.5, zc), 'left'),
        L('Water channel, hydrates 4 each side', P(16.5, 0.8, zc), 'left'),
        L('Gate (north fence, 2 wide)', P(24, 1.5, FENCE_Z + .5), 'left'),
        L('Pumpkin and melon, stems on every other cell', P(mid('pumpkin'), 1.5, zc), 'right'),
        L('Nether wart on soul sand', P(mid('nether_wart'), 1.5, zc), 'right'),
        L('Cocoa on 4 jungle posts', P(mid('cocoa'), 3.5, zc), 'right'),
        L('Bamboo, by the east curtain', P(mid('bamboo'), 6, zc), 'right'),
        L('Sweet berry bed, back wall', P(40, 2, 12.5), 'right'),
        L('Corner tower (context); 2 x 2 notch empty', P(46, 7, 14), 'right'),
    ]


def labels_half(lo, hi):
    """Labels for the plots whose middle lies in x lo..hi (west half: left side, east: right)."""
    zc = PLOT_Z[0] + 4
    out = []
    names = [n for n in PLOTS if lo <= mid(n) <= hi]
    names.sort(key=lambda n: mid(n))
    for k, n in enumerate(names):
        h = {'sugar_cane': 3.2, 'pitcher_plant': 2.6, 'bamboo': 6, 'cocoa': 3.5}.get(n, 1.5)
        out.append(L(TITLE[n], P(mid(n), h, PLOT_Z[0] + 1 + k * 6 / max(len(names) - 1, 1)),
                     'left' if lo < 20 else 'right'))
    if lo < 20:
        out += [L('Service bay', P(5, 1.5, 13.5), 'left'),
                L('Water channels', P(10.5, 0.8, zc), 'left')]
    else:
        out += [L('Sweet berry bed 8 x 2', P(40, 2, 12.5), 'right'),
                L('Gap path (1 wide)', P(35.5, 0.1, 10), 'right')]
    return out


def labels_back():
    zc = PLOT_Z[0] + 4
    return [
        L('Service bay: composters, chest, barrel, crafting table', P(5, 1.5, 13.5), 'left'),
        L('South walk, 2 wide', P(24, 0.3, 13), 'left'),
        L('Gap path (1 wide)', P(13.5, 0.3, 10), 'left'),
        L('Mushrooms on podzol', P(mid('mushrooms'), 1.5, zc), 'right'),
        L('Sweet berry bed 8 x 2', P(40, 2, 12.5), 'right'),
        L('2-wide path down to the berries', P(41.5, 0.3, 10), 'right'),
    ]


def labels_gate():
    zc = PLOT_Z[0] + 4
    return [
        L('Gate, 2-wide oak fence gate (north)', P(24, 1.5, FENCE_Z + .5), 'left'),
        L('North fence row', P(8, 1.5, FENCE_Z + .5), 'left'),
        L('Lantern post at the gate', P(GATE_X[0] - .5, 3.5, FENCE_Z + .5), 'left'),
        L('Gate path through the lane, 2 wide', P(24, 0.3, 0.5), 'right'),
        L('Main path, 2 wide', P(30, 0.3, 3), 'right'),
        L('Gap path (1 wide) between plot groups', P(24.5, 0.3, 8), 'right'),
        L('Potatoes', P(mid('potatoes'), 1.5, zc), 'left'),
        L('Torchflower', P(mid('torchflower'), 1.5, zc), 'left'),
        L('Pumpkin', P(mid('pumpkin'), 1.5, zc), 'right'),
        L('Melon', P(mid('melon'), 1.5, zc), 'right'),
        L('Gravel lane, 2 wide', P(40, 0, 0.5), 'right'),
    ]


STAND_IN = {'sugar_cane': 'oak_leaves', 'cactus': 'green_wool', 'wheat': 'hay_block',
            'carrots': 'copper_block', 'potatoes': 'yellow_wool', 'beetroots': 'red_terracotta',
            'torchflower': 'gold_block', 'pitcher_plant': 'purple_wool', 'pumpkin': 'pumpkin',
            'melon': 'melon', 'flowers': 'white_wool', 'nether_wart': 'red_wool',
            'mushrooms': 'mud_bricks', 'bamboo': 'green_carpet', 'sweet_berries': 'spruce_leaves'}


def plan_world(w, info):
    """Copy for the plan: crops as flat stand-in colours (crop sprites vanish seen from above)."""
    out = World()
    out.blocks = dict(w.blocks)
    for name, cs in info['cells'].items():
        if name == 'cocoa':
            continue
        for x, z in cs:
            if (x, 1, z) in out.blocks:
                out.put(x, 1, z, STAND_IN[name])
            if (x, 2, z) in out.blocks:
                out.remove(x, 2, z)
    return out


def labels_plan():
    """Leaders fan out without crossing: on each side, the farther plot gets the higher target."""
    boxes = plot_boxes()
    order = sorted(PLOTS, key=lambda n: boxes[n][0])
    half = len(order) // 2 + 1
    left, right = order[:half], order[half:]
    out = []
    z0, z1 = PLOT_Z[0] + .5, PLOT_Z[1] + .5
    for i, name in enumerate(left):
        out.append(L(TITLE[name], P(mid(name), 1.2, z0 + (z1 - z0) * i / (len(left) - 1)), 'left'))
    for i, name in enumerate(right):
        out.append(L(TITLE[name], P(mid(name), 1.2, z1 - (z1 - z0) * i / (len(right) - 1)), 'right'))
    out += [
        L('Sweet berries 8 x 2, back wall', P(40, 1.2, 12.5), 'right'),
        L('Corner tower notch, 2 x 2 left empty', P(45, 0.2, 13), 'right'),
        L('Service bay: composters, chest, barrel, crafting table', P(5.5, 1.2, 12.5), 'left'),
        L('Gate (2 wide)', P(24, 1.2, FENCE_Z + .5), 'left'),
        L('Main path, 2 wide', P(18, 0.2, 3), 'left'),
        L('South walk, 2 wide', P(25, 0.2, 12.5), 'left'),
    ]
    return out


def main():
    w, info = build()
    os.makedirs('out', exist_ok=True)
    pre = OUT
    print(f'{len(farm_only(w, info["ctx"]))} farm blocks, {len(info["ctx"])} context blocks')
    render(w, iso('front-left'), f'{pre}_iso_west.png', clip={'x': (0, 26)}, labels=labels_half(0, 26),
           style=STYLE, scale=60, min_long_side=2400,
           title='Food farm, west half (front-left view): sugar cane, cactus, wheat to pumpkin')
    render(w, iso('front-left'), f'{pre}_iso_east.png', clip={'x': (26, 47)}, labels=labels_half(26, 47),
           style=STYLE, scale=60, min_long_side=2400,
           title='Food farm, east half (front-left view): pumpkin to bamboo, berry bed')
    render(w, iso('front-left'), f'{pre}_iso_front.png', labels=labels_iso(), style=STYLE,
           scale=ISO_SCALE, min_long_side=2400,
           title='Food farm: 48 x 16, gate on the north side (front-left view; west is left)')
    render(farm_only(w, info['ctx']), iso('back-right'), f'{pre}_iso_back.png', labels=labels_back(), style=STYLE,
           scale=ISO_SCALE, min_long_side=2400,
           title='Food farm from the back (south-east), curtain and towers left out')
    render(w, iso('front-right'), f'{pre}_iso_gate.png', labels=labels_gate(), style=STYLE,
           scale=ISO_SCALE, min_long_side=2400,
           title='Food farm: gate and plot rows (front-right view)')
    render(plan_world(w, info), ortho('top'), f'{pre}_plan_top.png', clip={'y': (0, 1)},
           labels=labels_plan(), ruler=True, grid=True, style=STYLE, scale=PLAN_SCALE,
           ruler_every=2, ruler_major=8,
           ruler_hmap=lambda x: PASTE[0] + x, ruler_vmap=lambda z: PASTE[2] + z,
           ruler_htitle='world X', ruler_vtitle='world Z',
           title='Food farm plan: 15 crop plots + sweet berries, crops drawn as stand-in colours; gate (north) at the bottom')
    render(w, ortho('front'), f'{pre}_front.png', clip={'z': (0, 2)}, labels=[
        L('Oak fence row and 2-wide gate', P(24, 1.5, 1), 'left'),
        L('Lantern posts at the gate', P(GATE_X[0] - .5, 3.5, 1), 'right'),
        L('Gate path', P(24, 0.2, 0), 'right'),
        L('Curtain wall, east end (context)', P(46.5, 5, 0.5), 'right')],
        ruler=True, grid=True, style=STYLE, scale=40,
        ruler_hmap=lambda x: PASTE[0] + x, ruler_htitle='world X',
        title='Food farm: front elevation (north side, looking south) with the context curtain at the east end')
    zs = PLOT_Z[0] + 3
    render(farm_only(w, info['ctx']), ortho('front'), f'{pre}_section.png', clip={'z': (zs, None)}, labels=[
        L('Water channels, hydrate 4 blocks each side', P(10.5, 0.8, zs + .5), 'left'),
        L('Sugar cane, 3 high', P(mid('sugar_cane'), 3, zs + .5), 'left'),
        L('Pitcher plant, 2 tall', P(mid('pitcher_plant'), 3, zs + .5), 'left'),
        L('Cocoa pods on jungle posts', P(mid('cocoa'), 3, zs + .5), 'right'),
        L('Bamboo, 8 high', P(mid('bamboo'), 8, zs + .5), 'right'),
        L('Cactus, staggered', P(mid('cactus'), 1.5, zs + .5), 'left'),
        L('Gap path, 1 wide', P(13.5, 0.2, zs + .5), 'left')],
        ruler=True, grid=True, style=STYLE, scale=40,
        ruler_hmap=lambda x: PASTE[0] + x, ruler_htitle='world X',
        ruler_vfmt=lambda y: f'{y + PASTE[1]}', ruler_vtitle='world Y',
        title=f'Food farm: section through the plots at z = {zs} (world Z {PASTE[2] + zs}), looking south')


if __name__ == '__main__':
    main()
