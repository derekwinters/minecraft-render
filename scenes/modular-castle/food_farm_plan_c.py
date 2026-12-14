"""Food farm, plan C: three ward plots (an L), 16 plots of 2 x 8, one crop each.

The farm grows from plots (2,3)+(3,3) to also take the free plot (3,2)
(open_r2, chunk 168,-12) north of its east half. Every plot is 2 x 8 with a
different crop, and every plot has room around it.

View: flat top-down plan in Derek's orientation, the same as plans A/B
(food_farm_plan.py): NORTH (gate) at the BOTTOM, EAST on the LEFT. A block at
local (lx, lz) goes on library x = X_MAX - lx, z = lz - Z_MIN.

Local frame (ward map): lx 0 = world X 2672 (x grows east), lz 0 = world Z
-176 (z grows south). Plot (2,3) is lx 0..15 lz 0..15, plot (3,3) lx 16..31
lz 0..15, plot (3,2) lx 16..31 lz -16..-1; the tall tower house plot (2,2)
is lx 0..15 lz -16..-1.

Layout:
- Gate: 2-wide oak fence gate in the NORTH fence of the new plot (lx 23..24,
  lz -15), onto the street by the stable. A 2-wide main path runs south from
  it (the spine, lx 23..24), then turns into a 2-wide east-west main path
  along the north edge of the south part (lz 2..3).
- New north part (lx 18..29, lz -14..1): two rows of north-south plots
  (lz -14..-7 and -6..1) on 1-wide side paths (lx 20, lx 27) and the spine:
  the crops that need no farmland, plus the service corner at the bend.
- South part (lx 2..29, lz 2..13): nine north-south plots (lz 4..11) in
  pairs around water channels, 1-wide side paths between the pairs, a
  1-wide south walk (lz 12) along the curtain and a grass strip (lz 13).

Crops can't be seen from straight above in the library's crop shapes, so a
planted cell is drawn as one coloured block (TOP below; stand-in colours,
the library is unchanged).

Sources: site from the ward map (ward-layout/ward_map.md) and the user's
plan-C brief (USER); curtain thickness and tower overlaps as in plans A/B
(ESTIMATE); crop rules are Minecraft rules (MC).
"""
import os

from blockrender import World, render, ortho, L, Style

# ---------------------------------------------------------------- site
X_MIN, X_MAX = 0, 31      # drawn local x range (ward map: plots 2..3 = world X 2672..2703)
Z_MIN, Z_MAX = -18, 15    # drawn local z range: street by the stable (lz -18..-17) to the south curtain
WORLD_X0 = 2672           # world X of local x 0 (ward map)
WORLD_Z0 = -176           # world Z of local z 0 (ward map)
WORLD_Y_GROUND = 92       # ground / farmland / water layer, pad Y; walk Y 93 (ward map)
PASTE = (2672, 92, -192)  # min X, pad Y, min Z of the L's bounding box (USER)
CHUNK_LINE_LX = 16        # world X 2688, chunk 168 starts (ward map)
CHUNK_LINE_LZ = 0         # world Z -176, chunk -11 starts (ward map)

USABLE_S = (2, 29, 2, 13)     # x0, x1, z0, z1: south part, plots (2,3)+(3,3) (USER)
USABLE_N = (18, 29, -14, 1)   # new north part, plot (3,2) (USER)
NOTCH = (28, 29, 12, 13)      # corner tower notch, stays empty (USER / ward map)
LANE = 2                      # lane border on the outer sides (USER)

CURTAIN_X = (30, 31)          # east curtain footprint, whole east side (ESTIMATE, as plans A/B)
CURTAIN_Z = (14, 15)          # south curtain footprint (ESTIMATE, as plans A/B)
CURTAIN_H = 3                 # drawn height, context only (ESTIMATE)
TOWER_H = 4                   # drawn height of towers, context only (ESTIMATE)
CORNER_TOWER = (28, 31, 12, 15)   # corner_br inside the plot (ESTIMATE, as plans A/B)
SEAM_TOWER = (0, 1, 14, 15)       # seam_back inside the plot (ESTIMATE, as plans A/B)
SEAM_RIGHT = (30, 35, -18, -15)   # seam_right, world X 2702..2707 Z -194..-191 (ward map)
TALL_PLOT = (0, 15, -16, -1)      # plot (2,2), tall tower house (ward map)
TALL_HOUSE = (2, 13, -14, -3)     # its usable 12 x 12 (ward map border rule)
TALL_H = 5                        # drawn height, context only (ESTIMATE)

# fences on the lane side of the usable L (USER); inclusive runs
FENCE_RUNS = [((1, 17), (1, 1)),      # north of S, west part (lz 1)
              ((1, 1), (1, 13)),      # west of S (lx 1)
              ((17, 17), (-15, 1)),   # west of N (lx 17), meets the S fence at (17, 1)
              ((17, 29), (-15, -15))] # north of N (lz -15)
GATE = [(23, -15), (24, -15)]         # 2-wide oak fence gate, north fence of N (chosen)

HYDRATE = 4               # farmland hydration reach, square, same level (MC)
PLOT_W, PLOT_L = 2, 8     # every plot (USER)
COCOA_POST_H = 3          # jungle log posts, 3 high (ESTIMATE)

# ---------------------------------------------------------------- layout (designed here)
MAIN_SPINE = ((23, 24), (-14, 1))     # 2-wide main path from the gate, south
MAIN_EW = ((2, 29), (2, 3))           # 2-wide main path along the north edge of S
N_SIDE_PATHS = [((20, 20), (-14, 1)), ((27, 27), (-14, 1))]
S_SIDE_PATHS = [((2, 2), (4, 11)), ((8, 8), (4, 11)), ((14, 14), (4, 11)),
                ((20, 20), (4, 11)), ((29, 29), (4, 11))]
S_WALK = ((2, 27), (12, 12))          # south walk along the curtain
S_GRASS = ((2, 27), (13, 13))         # grass strip under the curtain
WATER = [((x, x), (4, 11)) for x in (5, 11, 17, 23, 26)]   # channels in S
N_ROWS = [(-14, -7), (-6, 1)]
S_ROW = (4, 11)

# (crop, x range, z range); plot numbers follow this list
PLOTS = [
    ('wheat',       (27, 28), S_ROW),
    ('carrots',     (21, 22), S_ROW),
    ('potatoes',    (18, 19), S_ROW),
    ('beetroot',    (15, 16), S_ROW),
    ('torchflower', (12, 13), S_ROW),
    ('pitcher',     (9, 10), S_ROW),
    ('pumpkin',     (3, 4), S_ROW),
    ('melon',       (6, 7), S_ROW),
    ('cane',        (24, 25), S_ROW),
    ('cactus',      (21, 22), N_ROWS[1]),
    ('cocoa',       (25, 26), N_ROWS[0]),
    ('wart',        (28, 29), N_ROWS[1]),
    ('berries',     (18, 19), N_ROWS[0]),
    ('bamboo',      (28, 29), N_ROWS[0]),
    ('mushrooms',   (21, 22), N_ROWS[0]),
    ('flowers',     (18, 19), N_ROWS[1]),
]
SERVICE_AREA = ((25, 26), N_ROWS[1])  # open service corner at the bend
SERVICE = {(26, -5): 'composter', (26, -4): 'composter', (26, -2): 'chest',
           (26, -1): 'barrel', (26, 0): 'crafting_table'}
LANTERNS = [(5, 7), (11, 7), (17, 7), (26, 7),      # on fence posts in the channels
            (26, -6),                               # on a post in the service corner
            (22, -15), (25, -15)]                   # on the fence posts beside the gate

FARMLAND_CROPS = ('wheat', 'carrots', 'potatoes', 'beetroot', 'torchflower',
                  'pitcher', 'pumpkin', 'melon')
STEM_CROPS = ('pumpkin', 'melon')
NAME = {'wheat': 'Wheat', 'carrots': 'Carrots', 'potatoes': 'Potatoes',
        'beetroot': 'Beetroot', 'torchflower': 'Torchflower', 'pitcher': 'Pitcher plant',
        'pumpkin': 'Pumpkin', 'melon': 'Melon', 'cane': 'Sugar cane', 'cactus': 'Cactus',
        'cocoa': 'Cocoa', 'wart': 'Nether wart', 'berries': 'Sweet berries',
        'bamboo': 'Bamboo', 'mushrooms': 'Mushrooms', 'flowers': 'Dye flowers'}
GROUND = {'cane': 'sand', 'cactus': 'sand', 'wart': 'soul_sand', 'berries': 'grass_block',
          'bamboo': 'dirt', 'mushrooms': 'podzol', 'flowers': 'grass_block',
          'cocoa': 'grass_block'}
TOP = {                    # top-view stand-in colour per crop
    'wheat': 'hay_block', 'carrots': 'copper_block', 'potatoes': 'sand',
    'beetroot': 'red_terracotta', 'torchflower': 'honey_block',
    'pitcher': 'weathered_cut_copper', 'pumpkin': 'pumpkin', 'melon': 'melon',
    'cane': 'jungle_leaves', 'cactus': 'spruce_leaves', 'wart': 'red_nether_brick_stairs',
    'berries': 'dark_oak_leaves', 'bamboo': 'green_wool',
    'mushroom_red': 'red_wool', 'mushroom_brown': 'dripstone_block',
    'cocoa_log': 'jungle_log', 'cocoa_pod': 'polished_granite',
}
FLOWER_TOPS = ['yellow_wool', 'blue_wool', 'purple_wool', 'white_wool']  # dandelion, cornflower, allium, lily of the valley
PLAN_SCALE = 52            # px per block (layout only)


# ---------------------------------------------------------------- helpers
def rng(r):
    return range(r[0], r[1] + 1)


def in_box(x, z, b):
    return b[0] <= x <= b[1] and b[2] <= z <= b[3]


def in_L(x, z):
    return in_box(x, z, USABLE_S) or in_box(x, z, USABLE_N)


def lib(lx, lz):
    return X_MAX - lx, lz - Z_MIN


def pt(lx, y, lz):
    """Centre of local cell (lx, lz) at height y, library coordinates (lx, lz may be fractional)."""
    return (X_MAX - lx + 0.5, y, lz - Z_MIN + 0.5)


class Plan:
    def __init__(self):
        self.cells = {}      # (x, z) -> dict(kind=..., ...)
        self.plots = []

    def set(self, x, z, **k):
        assert in_L(x, z), f'cell {x},{z} outside the usable L'
        assert not in_box(x, z, NOTCH), f'cell {x},{z} on the tower notch'
        assert (x, z) not in self.cells, f'cell {x},{z} used twice'
        self.cells[(x, z)] = k

    def area(self, xr, zr, skip_used=False, **k):
        for x in rng(xr):
            for z in rng(zr):
                if skip_used and (x, z) in self.cells:
                    continue
                self.set(x, z, **k)

    def plot(self, crop, xr, zr):
        n = len(self.plots) + 1
        w, l = xr[1] - xr[0] + 1, zr[1] - zr[0] + 1
        assert (w, l) == (PLOT_W, PLOT_L), (crop, xr, zr)
        for x in rng(xr):
            for z in rng(zr):
                u, v = x - xr[0], z - zr[0]
                self.set(x, z, kind='plot', n=n, crop=crop, role=role_of(crop, u, v, xr))
        self.plots.append(dict(n=n, crop=crop, x=xr, z=zr))


def role_of(crop, u, v, xr):
    if crop in STEM_CROPS:
        return 'stem' if (u + v) % 2 == 0 else 'fruit'
    if crop == 'cactus':
        return 'cactus' if (u + v) % 2 == 0 else 'sand'
    if crop == 'cocoa':
        # posts on the east column (u = 1, next to the side path), every other cell;
        # pods on the free sides of each post, inside the plot
        if u == 1:
            return 'log' if v % 2 else 'pod'
        return 'pod' if v % 2 else 'empty'
    return 'crop'


def build():
    p = Plan()
    for crop, xr, zr in PLOTS:
        p.plot(crop, xr, zr)
    for xr, zr in WATER:
        p.area(xr, zr, kind='water')
    for (x, z), b in SERVICE.items():
        p.set(x, z, kind='obj', block=b)
    p.area(*MAIN_SPINE, kind='path', main=True)
    p.area(*MAIN_EW, kind='path', main=True, skip_used=True)
    for xr, zr in N_SIDE_PATHS + S_SIDE_PATHS + [S_WALK]:
        p.area(xr, zr, kind='path', skip_used=True)
    p.area(*SERVICE_AREA, kind='path', skip_used=True)
    p.area(*S_GRASS, kind='grass')
    return p


def fence_cells():
    out = set()
    for xr, zr in FENCE_RUNS:
        out |= {(x, z) for x in rng(xr) for z in rng(zr)}
    return out


def lane_cells():
    """The 2-block outer lane ring around the usable L, inside the farm's three plots."""
    out = set()
    for x in range(X_MIN, X_MAX + 1):
        for z in range(-16, 16):
            in_farm = (0 <= z <= 15) or (16 <= x <= 31)
            if not in_farm or in_L(x, z) or in_box(x, z, NOTCH):
                continue
            if x >= CURTAIN_X[0] or z >= CURTAIN_Z[0]:
                continue
            out.add((x, z))
    return out


# ---------------------------------------------------------------- checks
def check(p):
    cells = p.cells
    fences = fence_cells()
    lanes = lane_cells()
    posts = set(LANTERNS)

    # plots: 16, 2 x 8, one crop each, no overlaps (set() refuses doubles)
    assert len(p.plots) == 16, len(p.plots)
    crops = [pl['crop'] for pl in p.plots]
    assert len(set(crops)) == 16, 'a crop appears twice'
    for pl in p.plots:
        own = [c for c, k in cells.items() if k.get('n') == pl['n']]
        assert len(own) == PLOT_W * PLOT_L
    print('16 plots, each 2 x 8, 16 different crops, no overlaps: OK')

    # everything inside the L; fences and gate only in lanes; notch empty
    assert all(in_L(*c) for c in cells)
    assert all(c in lanes for c in fences | set(GATE)), 'fence outside the lanes'
    assert set(GATE) <= fences
    assert not any(in_box(*c, NOTCH) for c in cells)
    for x, z in posts:
        assert (x, z) in fences or cells.get((x, z), {}).get('kind') in ('water', 'path'), (x, z)
    print('all cells inside the usable L, fences/gate in lanes, notch empty: OK')

    # hydration
    water = [c for c, k in cells.items() if k['kind'] == 'water']
    farmland = [c for c, k in cells.items()
                if k['kind'] == 'plot' and k['crop'] in FARMLAND_CROPS and k['role'] in ('crop', 'stem')]
    for x, z in farmland:
        assert any(max(abs(x - wx), abs(z - wz)) <= HYDRATE for wx, wz in water), \
            f'farmland {x},{z} dry'
    print(f'{len(farmland)} farmland, all within {HYDRATE} of water ({len(water)} water): OK')

    # sugar cane beside water
    cane = [c for c, k in cells.items() if k.get('crop') == 'cane']
    for x, z in cane:
        assert any(cells.get((x + dx, z + dz), {}).get('kind') == 'water'
                   for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))), f'cane {x},{z} dry'
    print(f'{len(cane)} sugar cane, each orthogonally beside water: OK')

    # cactus spacing
    def blocks_cactus(c):
        if c in fences or c in posts:
            return 'fence/post'
        if in_box(*c, CORNER_TOWER) or c[0] >= CURTAIN_X[0] or c[1] >= CURTAIN_Z[0]:
            return 'curtain/tower'
        if in_box(*c, TALL_HOUSE):
            return 'house'
        k = cells.get(c)
        if not k:
            return None
        if k['kind'] == 'obj':
            return k['block']
        if k['kind'] == 'plot':
            if k['role'] in ('cactus', 'fruit', 'log', 'pod', 'stem'):
                return k['role']
            if k['crop'] == 'bamboo':
                return 'bamboo'
        return None

    cactus = [c for c, k in cells.items() if k.get('role') == 'cactus']
    for x, z in cactus:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            bad = blocks_cactus((x + dx, z + dz))
            assert not bad, f'cactus {x},{z} touches {bad} at {x + dx},{z + dz}'
    print(f'{len(cactus)} cactus, none beside a solid block, cactus, fence, log or fruit cell: OK')

    # every plot has a path along a long side (cane: see note)
    for pl in p.plots:
        long_sides = [(pl['x'][0] - 1, z) for z in rng(pl['z'])] + \
                     [(pl['x'][1] + 1, z) for z in rng(pl['z'])]
        ends = [(x, pl['z'][0] - 1) for x in rng(pl['x'])] + \
               [(x, pl['z'][1] + 1) for x in rng(pl['x'])]
        on_long = any(cells.get(c, {}).get('kind') == 'path' for c in long_sides)
        if pl['crop'] == 'cane':
            assert not on_long and all(cells[c]['kind'] == 'path' for c in ends)
            print(f"  plot {pl['n']} sugar cane: water on both long sides, paths at both "
                  f"short ends (main path north, south walk south)")
        else:
            assert on_long, f"plot {pl['n']} {pl['crop']} has no path on a long side"
    print('every other plot touches a path along a long side: OK')

    # sweet berries off the main path
    pl = next(q for q in p.plots if q['crop'] == 'berries')
    for x in (pl['x'][0] - 1, pl['x'][1] + 1):
        for z in rng(pl['z']):
            assert not cells.get((x, z), {}).get('main')
    print('sweet berries not beside the main path: OK')

    # counts
    print('per-crop counts:')
    for pl in p.plots:
        own = [k for k in cells.values() if k.get('n') == pl['n']]
        roles = {}
        for k in own:
            roles[k['role']] = roles.get(k['role'], 0) + 1
        print(f"  {pl['n']:2d}. {NAME[pl['crop']]:14s} x {pl['x'][0]}..{pl['x'][1]} "
              f"z {pl['z'][0]}..{pl['z'][1]}  {count_text(pl['crop'], roles)}")
    return water


def count_text(crop, roles):
    if crop in STEM_CROPS:
        return f"{roles['stem']} stems + {roles['fruit']} dirt"
    if crop == 'cactus':
        return f"{roles['cactus']} cactus on sand"
    if crop == 'cocoa':
        pods = (roles['pod']) * COCOA_POST_H
        return f"{roles['log']} posts x {COCOA_POST_H} high, {roles['pod']} pod spots per layer = {pods} pods"
    if crop == 'mushrooms':
        return f"{roles['crop']} ({roles['crop'] // 2} red + {roles['crop'] // 2} brown)"
    return f"{roles['crop']}"


# ---------------------------------------------------------------- world
def make_world(p):
    w = World()

    def put(lx, y, lz, name, **k):
        if X_MIN <= lx <= X_MAX and Z_MIN <= lz <= Z_MAX:
            x, z = lib(lx, lz)
            w.put(x, y, z, name, **k)

    # base: streets and lanes as path, the farm's open ground as grass
    for lx in range(X_MIN, X_MAX + 1):
        for lz in range(Z_MIN, Z_MAX + 1):
            put(lx, 0, lz, 'dirt_path')
    # tall tower house (context)
    for lx in rng(TALL_HOUSE[:2]):
        for lz in rng(TALL_HOUSE[2:]):
            edge = lx in TALL_HOUSE[:2] or lz in TALL_HOUSE[2:]
            for y in range(TALL_H if edge else 1):
                put(lx, y, lz, 'polished_andesite')
    # curtain, towers
    for lx in range(X_MIN, X_MAX + 1):
        for lz in range(Z_MIN, Z_MAX + 1):
            if lx >= CURTAIN_X[0] or lz >= CURTAIN_Z[0]:
                for y in range(CURTAIN_H):
                    put(lx, y, lz, 'stone')
    for x0, x1, z0, z1 in (CORNER_TOWER, SEAM_TOWER, SEAM_RIGHT):
        for lx in range(x0, x1 + 1):
            for lz in range(z0, z1 + 1):
                for y in range(TOWER_H):
                    put(lx, y, lz, 'stone_bricks')
    # fences and gate
    for lx, lz in fence_cells():
        if (lx, lz) in GATE:
            put(lx, 1, lz, 'oak_fence_gate', axis='x')
        else:
            put(lx, 1, lz, 'oak_fence')

    # interior
    for (lx, lz), k in p.cells.items():
        kind = k['kind']
        if kind == 'water':
            put(lx, 0, lz, 'water')
        elif kind == 'path':
            put(lx, 0, lz, 'dirt_path')
        elif kind == 'grass':
            put(lx, 0, lz, 'grass_block')
        elif kind == 'obj':
            put(lx, 0, lz, 'dirt_path')
            put(lx, 1, lz, k['block'])
        else:
            crop, role = k['crop'], k['role']
            if crop in FARMLAND_CROPS:
                if role == 'fruit':
                    put(lx, 0, lz, 'dirt')
                else:
                    put(lx, 0, lz, 'farmland')
                    put(lx, 1, lz, TOP[crop])
                continue
            put(lx, 0, lz, GROUND[crop])
            if crop == 'cactus':
                if role == 'cactus':
                    put(lx, 1, lz, TOP['cactus'])
            elif crop == 'cocoa':
                if role == 'log':
                    for y in range(1, COCOA_POST_H + 1):
                        put(lx, y, lz, TOP['cocoa_log'], axis='y')
                elif role == 'pod':
                    put(lx, 1, lz, TOP['cocoa_pod'])
            elif crop == 'mushrooms':
                red = (lx + lz) % 2 == 0
                put(lx, 1, lz, TOP['mushroom_red' if red else 'mushroom_brown'])
            elif crop == 'flowers':
                put(lx, 1, lz, FLOWER_TOPS[(lx + 2 * lz) % len(FLOWER_TOPS)])
            else:
                put(lx, 1, lz, TOP[crop])
    for lx, lz in LANTERNS:
        if (lx, lz) not in fence_cells():
            put(lx, 1, lz, 'oak_fence')
        put(lx, 2, lz, 'lantern')
    return w


def plot_label(pl):
    crop = pl['crop']
    txt = {
        'pumpkin': 'Pumpkin 2x8, 8 stems + 8 dirt',
        'melon': 'Melon 2x8, 8 stems + 8 dirt',
        'cane': 'Sugar cane 2x8, 16 (water both sides)',
        'cactus': 'Cactus 2x8, 8 on sand',
        'cocoa': 'Cocoa 2x8, 4 jungle posts, 24 pods',
        'wart': 'Nether wart 2x8, 16 on soul sand',
        'berries': 'Sweet berries 2x8, 16 (scratch: off main path)',
        'bamboo': 'Bamboo 2x8, 16 (tall, by curtain)',
        'mushrooms': 'Mushrooms 2x8, 8 red + 8 brown, podzol',
        'flowers': 'Dye flowers 2x8, 16 mixed',
    }.get(crop, f'{NAME[crop]} 2x8, 16')
    return f"{pl['n']}. {txt}"


# leader target row (local z) per plot: staggered so leaders don't cross
# (plots nearer their label column point further north, lower on the image)
LABEL_Z = {'wheat': 5.5, 'cane': 6.5, 'carrots': 7.5, 'potatoes': 8.5,
           'pumpkin': 5, 'melon': 8.5, 'pitcher': 9.3, 'torchflower': 10.1, 'beetroot': 10.8,
           'bamboo': -13, 'cocoa': -11.5, 'mushrooms': -9, 'berries': -7.5,
           'wart': -5.5, 'cactus': -1.5, 'flowers': 0}


def labels(p):
    labs = []
    for pl in p.plots:
        cx = (pl['x'][0] + pl['x'][1]) / 2
        cz = LABEL_Z.get(pl['crop'], (pl['z'][0] + pl['z'][1]) / 2)
        side = 'left' if cx >= CHUNK_LINE_LX else 'right'
        labs.append(L(plot_label(pl), pt(cx, 2, cz), side=side))
    labs += [
        L('Gate, north (2-wide oak fence gate)', pt(23.5, 2, GATE[0][1]), side='left'),
        L('Main path, 2 wide (spine from the gate)', pt(23.5, 1, -10), side='left'),
        L('Main path, 2 wide (east-west)', pt(10, 1, 2.5), side='right'),
        L('Water channel (hydrates 4 each side)', pt(17, 1, 11.4), side='right'),
        L('Service corner: composters, chest, barrel, crafting table', pt(26, 2, -2), side='left'),
        L('Lantern on post (in each channel)', pt(5, 3, 7), side='right'),
        L('East: curtain wall', pt(30.5, CURTAIN_H, 4), side='left'),
        L('Curtain wall (south)', pt(20, CURTAIN_H, 14.5), side='left'),
        L('Corner tower (2x2 notch stays empty)', pt(29.5, TOWER_H, 13.5), side='left'),
        L('East seam tower (seam_right)', pt(30.5, TOWER_H, -18), side='left'),
        L('Stable (plot 3,1) beyond the street', pt(25, 1, -17.5), side='left'),
        L('New third plot (3,2), chunk 168,-12', pt(17.5, 1, -12), side='right'),
        L('Tall tower house (plot 2,2)', pt(8, TALL_H, -8), side='right'),
        L('Oak fence (lane side of the farm)', pt(9, 2, 1), side='right'),
        L('South walk (path)', pt(10, 1, 12), side='right'),
        L('Seam tower', pt(0.5, TOWER_H, 14.5), side='right'),
        L('West lane (animal farm beyond)', pt(0, 1, 3), side='right'),
    ]
    return labs


def main():
    os.makedirs('out', exist_ok=True)
    p = build()
    print('Plan C:')
    check(p)
    w = make_world(p)
    path = 'out/food_farm_plan_C_top.png'
    note = (f'Farm L: plots (2,3) X {WORLD_X0}..{WORLD_X0 + 15}, (3,3) X {WORLD_X0 + 16}..{WORLD_X0 + 31} '
            f'Z {WORLD_Z0}..{WORLD_Z0 + 15}; new (3,2) X {WORLD_X0 + 16}..{WORLD_X0 + 31} '
            f'Z {WORLD_Z0 - 16}..{WORLD_Z0 - 1}. Corners: NW X {WORLD_X0} Z {WORLD_Z0 - 16}, '
            f'NE X {WORLD_X0 + 31} Z {WORLD_Z0 - 16}, SW X {WORLD_X0} Z {WORLD_Z0 + 15}, '
            f'SE X {WORLD_X0 + 31} Z {WORLD_Z0 + 15}. Paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; '
            f'walk Y {WORLD_Y_GROUND + 1}. North (gate) at the bottom, east on the left.')
    cx = X_MAX + 1 - CHUNK_LINE_LX
    cz = CHUNK_LINE_LZ - Z_MIN
    render(w, ortho('top'), path, title='Food farm, plan C: 3 plots, 16 crops', note=note,
           labels=labels(p), ruler=True, grid=False,
           ruler_hmap=lambda v: WORLD_X0 + X_MAX - v, ruler_htitle='world X',
           ruler_vmap=lambda v: WORLD_Z0 + Z_MIN + v, ruler_vtitle='world Z',
           ruler_every=2, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=[((cx, 5.1, 0), (cx, 5.1, Z_MAX - Z_MIN + 1)),
                   ((0, 5.1, cz), (X_MAX + 1, 5.1, cz))],
           style=Style(glow=0.25), scale=PLAN_SCALE)


main()
