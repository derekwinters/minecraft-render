"""Food farm (chunks 167-168, -11): two top-down plan options for Derek.

Plan A: 16 plots of 2 x 8, tight (ten north-south plots in water-channel
groups, six east-west plots below them).
Plan B: 12 plots of 2 x 8 with a path beside every plot line.

View: flat top-down plan, rotated 180 degrees from north-up, the way Derek
reads maps: NORTH (street side, gate) at the BOTTOM, EAST on the LEFT, so the
west lane / animal-farm side is on the RIGHT. To get that from the library's
top view (x to the right, z = 0 at the bottom) the scene places a block at
local (lx, lz) on library x = FARM_W - 1 - lx, z = lz. World X / Z rulers
are drawn along the edges.

Crops can't be seen from straight above in the library's crop shapes, so
each planted cell is drawn as one coloured block (CROP_BLOCK below). Pumpkin
and melon plots: stems (drawn as the fruit block) on every other cell,
staggered, with plain dirt in the gaps for the fruit (Derek's rule).

Sources: site numbers from the ward map (ward-layout/ward_map.md, row
"2,3+3,3 food_farm"), border/lane rule and plot layouts from the user
(USER), curtain thickness and tower overlap assumed (ESTIMATE).
"""
import os

from PIL import Image

from blockrender import World, render, ortho, L, Style

# ---------------------------------------------------------------- site
FARM_W = 32            # local x 0..31, west -> east (ward map)
FARM_D = 16            # local z 0..15, north -> south (ward map)
WORLD_X0 = 2672        # world X of local x 0 (ward map)
WORLD_Z0 = -176        # world Z of local z 0 (ward map)
WORLD_Y_GROUND = 92    # ground / farmland / water layer; walking level Y 93 (ward map)
CHUNK_LINE_LX = 16     # local x where chunk 168 starts, world X 2688 (ward map)

BORDER = 2             # lane kept around each plot (USER)
IN_W = 28              # interior ix 0..27 -> local x = ix + 2 (USER)
IN_D = 12              # interior iz 0..11 -> local z = iz + 2 (USER)

CURTAIN_T = 2          # curtain footprint inside the plot: z 14..15 and x 30..31 (ESTIMATE, 4 thick wall assumed)
CURTAIN_H = 3          # drawn height of the curtain (context only, ESTIMATE)
TOWER_H = 4            # drawn height of the towers (context only, ESTIMATE)
CORNER_TOWER = (28, 31, 12, 15)   # local x0, x1, z0, z1 of the back-right corner tower (ESTIMATE)
SEAM_TOWER = (0, 1, 14, 15)       # local x0, x1, z0, z1 of the back seam tower (ESTIMATE)
NOTCH = (26, 27, 10, 11)          # interior ix0, ix1, iz0, iz1 cut out by the corner tower

FENCE_N_Z = 1          # north fence row, local x 1..29 (USER)
FENCE_W_X = 1          # west fence column, local z 1..13 (USER)
GATE_LX = (27, 28)     # 2-wide oak fence gate in the north fence (USER)

HYDRATE = 4            # farmland hydration reach, square, same level (Minecraft)
PLOT_CELLS = 16        # 2 x 8 plot (USER)
STEMS_PER_PLOT = 8     # stems on every other cell (USER, Derek's rule)

CROP_BLOCK = {         # top-view colour for each crop
    'wheat': 'hay_block',
    'carrots': 'copper_block',
    'potatoes': 'sand',
    'beetroot': 'red_terracotta',
    'pumpkin': 'pumpkin',
    'melon': 'melon',
}
CROP_NAME = {'wheat': 'Wheat', 'carrots': 'Carrots', 'potatoes': 'Potatoes',
             'beetroot': 'Beetroot', 'pumpkin': 'Pumpkin', 'melon': 'Melon'}
STEM_CROPS = ('pumpkin', 'melon')
LABEL_STAGGER = 0.9    # blocks between leader targets of neighbouring long plots (layout only)
PLAN_SCALE = 52        # px per block, so the farm itself is ~1650 px wide (layout only)

# ---------------------------------------------------------------- plan A (USER)
A_TOP_PLOTS = [(0, 1), (3, 4), (5, 6), (8, 9), (10, 11), (13, 14), (15, 16),
               (18, 19), (20, 21), (23, 24)]          # ix ranges, iz 0..7
A_TOP_CROPS = ['wheat'] * 4 + ['carrots'] * 3 + ['potatoes'] * 3
A_WATER_IX = (2, 7, 12, 17, 22)                       # channels, iz 0..7
A_TOP_IZ = (0, 7)
A_BOT_PLOTS = [((0, 7), (8, 9), 'beetroot'), ((8, 15), (8, 9), 'pumpkin'),
               ((16, 23), (8, 9), 'melon'), ((0, 7), (10, 11), 'beetroot'),
               ((8, 15), (10, 11), 'pumpkin'), ((16, 23), (10, 11), 'melon')]
A_PATH = [((25, 27), (0, 7)), ((24, 27), (8, 9)), ((24, 25), (10, 11))]
A_STORE = {(26, 9): 'composter', (27, 9): 'composter', (27, 8): 'chest', (26, 8): 'barrel'}
A_LANTERNS = [(7, 3), (17, 3)]                        # on fence posts in the channels

# ---------------------------------------------------------------- plan B (USER)
B_LINES = [(1, 2), (4, 5), (7, 8), (10, 11)]          # plot lines, iz ranges
B_COLS = [(0, 7), (9, 16), (18, 25)]                  # plot columns, ix ranges
B_CROPS = [['wheat', 'wheat', 'wheat'],
           ['carrots', 'carrots', 'carrots'],
           ['potatoes', 'potatoes', 'beetroot'],
           ['beetroot', 'pumpkin', 'melon']]
B_WATER_IZ = (3, 9)
B_PATH_IZ = (0, 6)                                    # full-width east-west paths
B_CROSS_IX = (8, 17)                                  # cross paths, iz 0..11
B_EAST_PATH = ((26, 27), (0, 9))
B_STORE = {(27, 9): 'chest', (26, 9): 'composter', (27, 8): 'composter'}
B_LANTERNS = [(4, 3), (21, 3), (12, 9)]               # on fence posts in the water rows


# ---------------------------------------------------------------- helpers
def lib(lx, lz):
    """Local (lx, lz) -> library (x, z): east on the left, north at the bottom."""
    return FARM_W - 1 - lx, lz


def lib_pt(lx, y, lz):
    """Centre point of local cell (lx, lz) at height y, in library coordinates."""
    x, z = lib(lx, lz)
    return (x + 0.5, y, z + 0.5)


def in_pt(ix, y, iz):
    return lib_pt(ix + BORDER, y, iz + BORDER)


def in_notch(ix, iz):
    return NOTCH[0] <= ix <= NOTCH[1] and NOTCH[2] <= iz <= NOTCH[3]


class Plan:
    """Interior layout grid: cell -> kind, plus the plot list."""

    def __init__(self):
        self.cells = {}
        self.plots = []            # dict(crop, ix, iz, n)

    def set(self, ix, iz, kind):
        assert 0 <= ix < IN_W and 0 <= iz < IN_D, (ix, iz)
        assert not in_notch(ix, iz), f'cell {ix},{iz} is on the tower notch'
        assert (ix, iz) not in self.cells, f'cell {ix},{iz} used twice'
        self.cells[(ix, iz)] = kind

    def area(self, ixr, izr, kind, skip_used=False):
        for ix in range(ixr[0], ixr[1] + 1):
            for iz in range(izr[0], izr[1] + 1):
                if skip_used and (ix, iz) in self.cells:
                    continue
                self.set(ix, iz, kind)

    def plot(self, ixr, izr, crop):
        n = len(self.plots) + 1
        cells = [(ix, iz) for ix in range(ixr[0], ixr[1] + 1)
                 for iz in range(izr[0], izr[1] + 1)]
        assert len(cells) == PLOT_CELLS, (ixr, izr)
        for ix, iz in cells:
            u, v = ix - ixr[0], iz - izr[0]
            if crop in STEM_CROPS and (u + v) % 2:
                self.set(ix, iz, ('dirt', n))           # free dirt for the fruit
            else:
                self.set(ix, iz, ('farm', crop, n))
        self.plots.append(dict(crop=crop, ix=ixr, iz=izr, n=n))


def build_a():
    p = Plan()
    for (i0, i1), crop in zip(A_TOP_PLOTS, A_TOP_CROPS):
        p.plot((i0, i1), A_TOP_IZ, crop)
    for ixr, izr, crop in A_BOT_PLOTS:
        p.plot(ixr, izr, crop)
    for ix in A_WATER_IX:
        p.area((ix, ix), A_TOP_IZ, 'water')
    for (ix, iz), kind in A_STORE.items():
        p.set(ix, iz, kind)
    for ixr, izr in A_PATH:
        p.area(ixr, izr, 'path', skip_used=True)
    return p


def build_b():
    p = Plan()
    for li, izr in enumerate(B_LINES):
        for ci, ixr in enumerate(B_COLS):
            p.plot(ixr, izr, B_CROPS[li][ci])
    for iz in B_WATER_IZ:
        for ixr in B_COLS:
            p.area(ixr, (iz, iz), 'water')
    for (ix, iz), kind in B_STORE.items():
        p.set(ix, iz, kind)
    for iz in B_PATH_IZ:
        p.area((0, IN_W - 1), (iz, iz), 'path', skip_used=True)
    for ix in B_CROSS_IX:
        p.area((ix, ix), (0, IN_D - 1), 'path', skip_used=True)
    p.area(*B_EAST_PATH, 'path', skip_used=True)
    return p


# ---------------------------------------------------------------- checks
def check(p, name):
    water = [c for c, k in p.cells.items() if k == 'water']
    farm = [c for c, k in p.cells.items() if isinstance(k, tuple) and k[0] == 'farm']
    for (ix, iz) in farm:
        assert any(max(abs(ix - wx), abs(iz - wz)) <= HYDRATE for wx, wz in water), \
            f'{name}: farmland {ix},{iz} not hydrated'
    for c in p.cells:
        assert not in_notch(*c)
    empty = [(ix, iz) for ix in range(IN_W) for iz in range(IN_D)
             if (ix, iz) not in p.cells and not in_notch(ix, iz)]
    assert not empty, f'{name}: unassigned interior cells {empty}'
    totals = {}
    for pl in p.plots:
        n = pl['n']
        f = sum(1 for k in p.cells.values() if isinstance(k, tuple) and k[0] == 'farm' and k[2] == n)
        d = sum(1 for k in p.cells.values() if isinstance(k, tuple) and k[0] == 'dirt' and k[1] == n)
        assert f + d == PLOT_CELLS
        if pl['crop'] in STEM_CROPS:
            assert f == STEMS_PER_PLOT and d == PLOT_CELLS - STEMS_PER_PLOT
        else:
            assert f == PLOT_CELLS and d == 0
        t = totals.setdefault(pl['crop'], [0, 0, 0])
        t[0] += 1
        t[1] += f
        t[2] += f if pl['crop'] in STEM_CROPS else 0
    print(f'{name}: {len(p.plots)} plots, {len(farm)} farmland, {len(water)} water; '
          f'all farmland within {HYDRATE} of water: OK; notch empty: OK')
    for crop, (n, f, s) in totals.items():
        extra = f', {s} stems + {n * PLOT_CELLS - s} dirt' if crop in STEM_CROPS else ''
        print(f'  {CROP_NAME[crop]:9s} {n} plots, {f} farmland{extra}')
    return totals


# ---------------------------------------------------------------- world
def make_world(p):
    w = World()

    def put(lx, y, lz, name, **k):
        x, z = lib(lx, lz)
        w.put(x, y, z, name, **k)

    # context: lanes, fences, curtain, towers (local coordinates)
    for lx in range(FARM_W):
        for lz in range(FARM_D):
            put(lx, 0, lz, 'grass_block')
    for lx in range(0, FARM_W - CURTAIN_T):
        put(lx, 0, 0, 'dirt_path')
    for lz in range(0, FARM_D - CURTAIN_T):
        put(0, 0, lz, 'dirt_path')
    for lx in range(FENCE_W_X, FARM_W - CURTAIN_T):
        if lx in GATE_LX:
            put(lx, 1, FENCE_N_Z, 'oak_fence_gate', axis='x')
        else:
            put(lx, 1, FENCE_N_Z, 'oak_fence')
    for lz in range(FENCE_N_Z, FARM_D - CURTAIN_T):
        put(FENCE_W_X, 1, lz, 'oak_fence')
    for lx in range(FARM_W):
        for lz in range(FARM_D):
            if lz >= FARM_D - CURTAIN_T or lx >= FARM_W - CURTAIN_T:
                for y in range(CURTAIN_H):
                    put(lx, y, lz, 'stone')
    for x0, x1, z0, z1 in (CORNER_TOWER, SEAM_TOWER):
        for lx in range(x0, x1 + 1):
            for lz in range(z0, z1 + 1):
                for y in range(TOWER_H):
                    put(lx, y, lz, 'stone_bricks')

    # interior
    for (ix, iz), k in p.cells.items():
        lx, lz = ix + BORDER, iz + BORDER
        if k == 'water':
            put(lx, 0, lz, 'water')
        elif k == 'path':
            put(lx, 0, lz, 'dirt_path')
        elif k in ('composter', 'chest', 'barrel'):
            put(lx, 0, lz, 'dirt_path')
            put(lx, 1, lz, k)
        elif k[0] == 'dirt':
            put(lx, 0, lz, 'dirt')
        else:
            put(lx, 0, lz, 'farmland')
            put(lx, 1, lz, CROP_BLOCK[k[1]])
    return w


def labels_for(p, lanterns, plan):
    labs = []
    for pl in p.plots:
        cx = (pl['ix'][0] + pl['ix'][1] + 1) / 2
        cz = (pl['iz'][0] + pl['iz'][1] + 1) / 2
        side = 'left' if pl['ix'][0] + pl['ix'][1] >= IN_W - 1 else 'right'
        if pl['iz'][1] - pl['iz'][0] == 7:
            # long north-south plot: stagger the leader targets so plots nearer
            # their label column point further south (higher on the image) and
            # the leader lines don't run through each other's dots
            dist = (IN_W - 1 - pl['ix'][1]) if side == 'left' else pl['ix'][0]
            cz = A_TOP_IZ[1] + 0.5 - LABEL_STAGGER * (dist / 2.5) - 1.0
        elif side == 'right' and pl['ix'][0] > 0:
            cz -= 0.5          # inner plot of a line: point at its north row, so the
        elif side == 'right':  # leader doesn't cross the outer plot's leader
            cz += 0.5
        pt = (FARM_W - BORDER - cx, 2, BORDER + cz)        # plot point, library coords
        if pl['crop'] in STEM_CROPS:
            txt = f"{pl['n']}. {CROP_NAME[pl['crop']]} 2x8, 8 stems + 8 dirt"
        else:
            txt = f"{pl['n']}. {CROP_NAME[pl['crop']]} 2x8, 16"
        labs.append(L(txt, pt, side=side))
    if plan == 'A':
        labs += [
            L('Water channel (hydrates 4 each side)', in_pt(2, 1, 0.5), side='right'),
            L('Path (dirt path)', in_pt(26, 1, 4), side='left'),
            L('Composters, chest, barrel', in_pt(26.5, 2, 8.5), side='left'),
            L('Lantern on post in channel', in_pt(17, 2, 3), side='left'),
        ]
    else:
        labs += [
            L('Path to every plot line (iz 0)', in_pt(23, 1, 0), side='left'),
            L('Middle path (iz 6)', in_pt(25, 1, 6), side='left'),
            L('Cross path', in_pt(17, 1, 6), side='left'),
            L('Water row (hydrates 4 each side)', in_pt(24, 1, 9), side='left'),
            L('Path (dirt path)', in_pt(26.5, 1, 4), side='left'),
            L('Chest, composters', in_pt(26.5, 2, 8.5), side='left'),
            L('Lantern on post in water row', in_pt(21, 2, 3), side='left'),
        ]
    labs += [
        L('Gate, north (2-wide oak fence gate)', lib_pt(27.5, 2, FENCE_N_Z), side='left'),
        L('North / gate side: ward street', lib_pt(20, 1, 0), side='left'),
        L('East: curtain wall', lib_pt(31, CURTAIN_H, 6), side='left'),
        L('Corner tower (cuts 2x2 notch)', lib_pt(29.5, TOWER_H, 13.5), side='left'),
        L('Curtain wall (south)', lib_pt(22, CURTAIN_H, 15), side='left'),
        L('Seam tower', lib_pt(0.5, TOWER_H, 14.5), side='right'),
        L('West lane (animal farm beyond)', lib_pt(0, 1, 12.5), side='right'),
        L('Oak fence (north and west sides)', lib_pt(6, 2, FENCE_N_Z), side='right'),
        L('Chunk line X 2688', (FARM_W - CHUNK_LINE_LX, 3, 0.2), side='right'),
    ]
    return labs


def render_plan(p, plan, title, path):
    w = make_world(p)
    (lo, hi) = w.bounds()
    assert lo[0] >= 0 and lo[2] >= 0 and hi[0] < FARM_W and hi[2] < FARM_D, (lo, hi)
    lanterns = A_LANTERNS if plan == 'A' else B_LANTERNS
    for ix, iz in lanterns:
        assert p.cells[(ix, iz)] == 'water'
        x, z = lib(ix + BORDER, iz + BORDER)
        w.put(x, 1, z, 'lantern')
    corners = (f'Corners: NW X {WORLD_X0} Z {WORLD_Z0}, NE X {WORLD_X0 + FARM_W - 1} Z {WORLD_Z0}, '
               f'SW X {WORLD_X0} Z {WORLD_Z0 + FARM_D - 1}, SE X {WORLD_X0 + FARM_W - 1} '
               f'Z {WORLD_Z0 + FARM_D - 1}. Paste corner {WORLD_X0}, {WORLD_Y_GROUND}, {WORLD_Z0}; '
               f'walk Y {WORLD_Y_GROUND + 1}. North (gate) at the bottom, east on the left.')
    cx = FARM_W - CHUNK_LINE_LX
    render(w, ortho('top'), path, title=title, note=corners,
           labels=labels_for(p, lanterns, plan), ruler=True, grid=False,
           ruler_hmap=lambda v: WORLD_X0 + FARM_W - 1 - v, ruler_htitle='world X',
           ruler_vmap=lambda v: WORLD_Z0 + v, ruler_vtitle='world Z',
           ruler_every=2, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=[((cx, 3.1, 0), (cx, 3.1, FARM_D))],
           style=Style(glow=0.25), scale=PLAN_SCALE)


def main():
    os.makedirs('out', exist_ok=True)
    a, b = build_a(), build_b()
    check(a, 'Plan A')
    check(b, 'Plan B')
    pa, pb = 'out/food_farm_plan_A_top.png', 'out/food_farm_plan_B_top.png'
    render_plan(a, 'A', 'Food farm, plan A: 16 plots of 2 x 8', pa)
    render_plan(b, 'B', 'Food farm, plan B: 12 plots of 2 x 8, path to every plot', pb)
    ia, ib = Image.open(pa), Image.open(pb)
    wd = max(ia.width, ib.width)
    sheet = Image.new('RGB', (wd, ia.height + ib.height), (236, 233, 226))
    sheet.paste(ia, ((wd - ia.width) // 2, 0))
    sheet.paste(ib, ((wd - ib.width) // 2, ia.height))
    sheet.save('out/food_farm_plan_compare.png')
    print('wrote out/food_farm_plan_compare.png', sheet.size)


main()
