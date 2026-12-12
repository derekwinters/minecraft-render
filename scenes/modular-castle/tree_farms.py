"""Tree farms for the modular castle: three options (proposals).

Derek's request (USER): "A large 32x32 or rows of 16x32 plots for tree farms
with a central logging hut. Or maybe I make tree plots outside the main
castle for different species of trees."

    A  32 x 32 tree farm (four plots): one species per quadrant round a
       central logging hut (farm_kit.tree_farm, key 'trees').
    B  a row of 16 x 32 tree plots (oak, spruce, dark oak) with a 16 x 16
       logging-hut plot at the end of the row (farm_kit.tree_plot_*,
       farm_kit.hut_plot; keys 'tree_oak', 'tree_spruce', 'tree_dark_oak',
       'tree_birch', 'hut').
    C  species groves outside the castle, further out than the farm plots,
       on the foot of the east slope: no plot module, a loose stone-and-fence kerb, marker
       posts and a lantern path from the castle approach (this file).

Bedrock growth rules, checked by script for every sapling: light 9+ from a
lantern (15 - Manhattan distance), nothing solid in the 3 x 3 column above
a sapling up to its headroom, and 2 x 2 species planted as four saplings on
one level. Trees are drawn grown, cut (stump) or freshly replanted.

    python -m blockrender scenes/modular-castle/tree_farms.py

Writes, in out/:
    tree_farm_a_iso.png       option A, labelled
    tree_farm_b_iso.png       option B, labelled
    tree_groves_site_iso.png  option C on the castle site (with the farm plots)
    tree_groves_close.png     option C close-up
    tree_farm_compare.png     the three options side by side, one scale
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import farm_modules as FM                     # noqa: E402
import kit as K                               # noqa: E402
from blockrender import World, render, iso, L  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

OUT = 'out'
PAD = 2                     # grass round the standalone layouts
PITCH = 42                  # as farm_modules.MODULE_PITCH: see over the low walls
RENDER_PX = 2400            # long side of the option A / B renders
COMPARE_SCALE = 12          # px per block on the compare sheet (all tiles 1:1)

# ---------------------------------------------------------------- option B row (ESTIMATE)
# hut plot first (left, nearest the camera), then the three tree plots
ROW_B = [('hut', 0, 0, 'light'), ('tree_oak', 16, 0, 'dark'), ('tree_spruce', 32, 0, 'light'),
         ('tree_dark_oak', 48, 0, 'dark')]
ROW_B_JOIN = [15, 31, 47]   # seams whose z 7..8 slots are knocked out (x of the -x neighbour)
FREE_CELL = (0, 15, 16, 31)  # the free 16 x 16 behind the hut plot (staked out)

# ---------------------------------------------------------------- option C groves (ESTIMATE)
SITE_X1 = 149               # site extended east to x 149 (natural ground formula)
# v3 ward (vision.py): x 24..71, its towers to x 75; the first ring of cells
# (to x 87) is the tower apron, the farm plots stand in front (farm_modules.SITE,
# coop at x 88..103, z -8..7). The groves go further out, on the foot of the
# east slope, north of the farm lane: x 90..145, z 12..57.
GROVE_COLS = [(90, 105), (110, 125), (130, 145)]   # x ranges, from the slope outward
GROVE_ROWS = [(12, 31), (38, 57)]                 # z ranges: front row, back row
GROVES = [  # (species, column, row): small trees in front, tall ones behind them
    ('birch', 0, 0), ('cherry', 1, 0), ('oak', 2, 0),
    ('dark_oak', 0, 1), ('giant_spruce', 1, 1), ('jungle', 2, 1),
]
GROVE_SPACING = {'oak': 4, 'birch': 4, 'cherry': 5, 'dark_oak': 6, 'giant_spruce': 6,
                 'jungle': 6}   # trunk pitch (gap = pitch - 1, or - 2 for 2 x 2)
TRAIL_X0 = 106              # lantern path: from the east end of the farm lane
                            # (farm_modules.LANE_A) north at x 106..107 ...
TRAIL_Z = 34                # ... then east along z 34..35 between the grove rows
TRAIL_X1 = 146
TRAIL_LAMP_EVERY = 8        # lantern posts along the paths (ESTIMATE)
SITE_SCALE = 8
SITE_CLIP = {'x': (FM.SITE_AREA[0], SITE_X1), 'z': (FM.SITE_AREA[2], FM.SITE_AREA[3])}
CLOSE_CLIP = {'x': (86, SITE_X1), 'z': (-14, 62)}
CLOSE_SCALE = 20

# raw-count ordering for farm_materials.md
BLOCK_ORDER = {n: i for i, n in enumerate([
    'oak_log', 'birch_log', 'spruce_log', 'dark_oak_log', 'jungle_log', 'cherry_log',
    'oak_leaves', 'birch_leaves', 'spruce_leaves', 'dark_oak_leaves', 'jungle_leaves',
    'cherry_leaves', 'oak_sapling', 'birch_sapling', 'spruce_sapling', 'dark_oak_sapling',
    'jungle_sapling', 'cherry_sapling', 'podzol', 'coarse_dirt', 'dirt_path',
    'log_pile', 'stripped_oak_log', 'stripped_spruce_log', 'chopping_block',
    'crafting_table', 'chest', 'barrel', 'flower_pot', 'oak_slab', 'composter', 'lantern',
    'oak_fence', 'oak_fence_gate'])}


def ground_pad(w, x0, x1, z0, z1):
    for x in range(x0 - PAD, x1 + PAD + 1):
        for z in range(z0 - PAD, z1 + PAD + 1):
            if w.get(x, -1, z) is None:
                w.put(x, -1, z, 'grass_block')
            if w.get(x, -2, z) is None:
                w.put(x, -2, z, 'dirt')


def check_inside(w, x0, x1, z0, z1, what):
    """Script check: every block stays inside the plot footprint."""
    bad = [(p, b.name) for p, b in w.items() if not (x0 <= p[0] <= x1 and z0 <= p[2] <= z1)]
    assert not bad, f'{what}: {len(bad)} blocks outside, e.g. {bad[:3]}'


# ================================================================ option A
def option_a():
    w = World()
    p = K.PALETTES['dark']
    info = F.tree_farm(w, 0, 0, 0, p)
    check_inside(w, 0, 31, 0, 31, 'tree farm 32 x 32')
    ground_pad(w, 0, 31, 0, 31)
    K.weather(w)
    return w, info, p


# ================================================================ option B
def option_b():
    w = World()
    infos = {}
    for key, x0, z0, cw in ROW_B:
        fn, (nx, nz), _ = F.MODULES[key]
        sub = World()
        infos[key] = fn(sub, x0, z0, 0, K.PALETTES[cw])
        check_inside(sub, x0, x0 + 16 * nx - 1, z0, z0 + 16 * nz - 1, key)
        for pos, b in sub.items():
            w.put(*pos, b.name, **b.props)
    # knock out the facing seam slots at z 7..8 so the lane runs through the row
    for x in ROW_B_JOIN:
        for xx in (x, x + 1):
            for z in F.TP_LANE:
                w.clear(xx, 0, z, xx, F.WALL_H + 2, z)
                w.put(xx, -1, z, 'dirt_path')
    # the free cell behind the hut plot: grass, staked out with a dashed edge
    fx0, fx1, fz0, fz1 = FREE_CELL
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            w.put(x, -1, z, 'grass_block')
            w.put(x, -2, z, 'dirt')
            edge = x in (fx0, fx1) or z in (fz0, fz1)
            if edge and (x + z) % 2 == 0:
                w.put(x, -1, z, 'dirt_path')
    for x, z in ((fx0, fz1), (fx1, fz1), (fx0, fz0 + 1)):
        w.fill(x, 0, z, x, 1, z, 'oak_fence')
    ground_pad(w, 0, 63, 0, 31)
    K.weather(w)
    return w, infos


# ================================================================ option C
def extend_site(w, ground):
    """Natural hill ground out to SITE_X1 over the farm site's z range."""
    FM.extend_site(w, ground, (FM.SITE_AREA[0], SITE_X1, FM.SITE_AREA[2], FM.SITE_AREA[3]))


def _level(w, ground, cells, top):
    """Raise cells to their highest ground (2 x 2 saplings need one level)."""
    gmax = max(ground[c] for c in cells)
    for x, z in cells:
        g = ground[(x, z)]
        if g < gmax:
            w.fill(x, g - 1, z, x, gmax - 2, z, 'dirt')
            ground[(x, z)] = gmax
        w.put(x, gmax - 1, z, top)
    return gmax


def grove(w, ground, sp, x0, x1, z0, z1, door):
    """One species grove on natural ground. Loose edge: a cobblestone kerb
    with oak fence on top following the slope, open 2 wide on the `door`
    side ('-x' or '+x') between two marker posts (stone-brick wall posts
    capped with the species' log and a lantern). Trees on a staggered grid
    (2 x 2 squares levelled), mixed grown / stump / sapling; low lanterns
    placed by farm_kit.lamp_cover, light checked in 3D (slope included).
    Returns an info dict."""
    S_ = F.SPECIES[sp]
    big, reach, pitch = S_['big'], S_['reach'], GROVE_SPACING[sp]
    n = 2 if big else 1
    top = 'podzol' if sp == 'giant_spruce' else 'grass_block'
    xm = (x0 + x1) // 2
    dz = z0 if door == '-z' else z1
    # floor
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            g = ground[(x, z)]
            if sp == 'giant_spruce' or (sp == 'dark_oak' and (x * 5 + z * 3) % 7 == 0):
                w.put(x, g - 1, z, top if sp == 'giant_spruce' else 'coarse_dirt')
    # trees: staggered rows, all inside the kerb by reach + 1
    lo_x, hi_x = x0 + 1 + reach, x1 - 1 - reach - (n - 1)
    lo_z, hi_z = z0 + 1 + reach, z1 - 1 - reach - (n - 1)
    spots, r = [], 0
    z = lo_z
    while z <= hi_z:
        off = (pitch // 2) if (r % 2 and not big) else 0
        x = lo_x + off
        while x <= hi_x:
            spots.append((x, z))
            x += pitch
        z += pitch
        r += 1
    states = ('grown', 'grown', 'stump', 'sapling', 'grown') if not big else \
             ('grown', 'sapling', 'grown', 'stump')
    trees = []
    for i, (x, z) in enumerate(spots):
        cells = [(x + a, z + b) for a in range(n) for b in range(n)]
        g = _level(w, ground, cells, top) if big else ground[(x, z)]
        st = states[i % len(states)]
        F.grow(w, x, g, z, sp, st, seed=i * 5 + x + z)
        trees.append((x, z, st, g))
    # low lanterns covering every sapling cell (3D distance)
    cells = [(x + a, z + b, g) for x, z, _, g in trees for a in range(n) for b in range(n)]
    cand = [(x, z) for x in range(x0 + 2, x1 - 1) for z in range(z0 + 2, z1 - 1)
            if (x, ground[(x, z)], z) not in w]
    reach_l = 15 - F.LIGHT_MIN

    def dist(c, s):
        return abs(c[0] - s[0]) + abs(c[1] - s[1]) + abs(ground[c] + F.TREE_LANTERN - s[2])
    cand = [c for c in cand if all(max(abs(c[0] - s[0]), abs(c[1] - s[1])) >= 2 for s in cells)]
    left, lamps = set(cells), []
    while left:
        best = max(cand, key=lambda c: (sum(dist(c, s) <= reach_l for s in left), -c[1], -c[0]))
        hit = {s for s in left if dist(best, s) <= reach_l}
        assert hit, f'{sp} grove: no lantern spot left'
        lamps.append(best)
        left -= hit
    for x, z in lamps:
        K.lantern_post(w, x, ground[(x, z)], z, h=F.TREE_LANTERN)
    worst = min(15 - min(dist(c, s) for c in lamps) for s in cells)
    # headroom: nothing solid in the 3 x 3 column above any sapling
    own = {S_['log'], S_['sapling']} | F.SOFT
    for sx, sz, g in cells:
        for dy in range(1, min(S_['headroom'], 24) + 1):
            for ax in (-1, 0, 1):
                for az in (-1, 0, 1):
                    b = w.get(sx + ax, g + dy, sz + az)
                    assert b is None or b.name in own or b.name in ('grass_block', 'dirt',
                                                                    'podzol', 'stone'), \
                        f'{sp} grove sapling ({sx}, {sz}): {b.name} at +{dy}'
    # kerb: cobblestone on the ground, oak fence on top, opening on the door side
    gap = {(xm, dz), (xm + 1, dz)}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)) or (x, z) in gap:
                continue
            g = ground[(x, z)]
            if w.get(x, g, z) is not None:
                continue
            w.put(x, g, z, 'cobblestone')
            w.put(x, g + 1, z, 'oak_fence')
    for x in (xm - 1, xm + 2):                      # marker posts at the opening
        g = ground[(x, dz)]
        w.clear(x, g, dz, x, g + 1, dz)
        w.fill(x, g, dz, x, g + 1, dz, K.TRIM_WALL)
        w.put(x, g + 2, dz, S_['log'])
        w.put(x, g + 3, dz, 'lantern')
    for x in (xm, xm + 1):
        g = ground[(x, dz)]
        w.put(x, g - 1, dz, 'dirt_path')
    return dict(sp=sp, name=S_['name'], trees=trees, lamps=lamps, light=worst,
                box=(x0, x1, z0, z1), door=(xm, dz))


def build_groves(w, ground):
    infos = []
    for sp, c, r in GROVES:
        x0, x1 = GROVE_COLS[c]
        z0, z1 = GROVE_ROWS[r]
        infos.append(grove(w, ground, sp, x0, x1, z0, z1, '+z' if r == 0 else '-z'))
    # lantern path: from the farm lane's east end north, then east between the rows
    za = FM.LANE_A[2]
    S.path(w, ground, [(TRAIL_X0, za), (TRAIL_X0, TRAIL_Z)], width=2)
    S.path(w, ground, [(TRAIL_X0, TRAIL_Z), (TRAIL_X1, TRAIL_Z)], width=2)
    for gi in infos:                                    # spurs to the grove openings
        xm, dz = gi['door']
        rng = range(dz + 1, TRAIL_Z) if dz < TRAIL_Z else range(TRAIL_Z + 2, dz)
        for z in rng:
            for x in (xm, xm + 1):
                g = ground[(x, z)]
                if w.get(x, g, z) is None:
                    w.put(x, g - 1, z, 'dirt_path')
    lamps = [(TRAIL_X0 + 2, z) for z in range(za + 4, TRAIL_Z, TRAIL_LAMP_EVERY)]
    for i, x in enumerate(range(TRAIL_X0 + 6, TRAIL_X1, TRAIL_LAMP_EVERY)):
        lamps.append((x, TRAIL_Z - 1 if i % 2 else TRAIL_Z + 2))
    for x, z in lamps:
        g = ground[(x, z)]
        b = w.get(x, g - 1, z)
        if w.get(x, g, z) is None and b is not None and b.name == 'grass_block':
            K.lantern_post(w, x, g, z)
    return infos


def grove_counts():
    """Raw block counts of what option C adds to the hill (for farm_materials.md)."""
    w0, ground0 = S.build_site()
    extend_site(w0, ground0)
    before = {p: b.name for p, b in w0.items()}
    build_groves(w0, ground0)
    c = {}
    for p, b in w0.items():
        if before.get(p) != b.name:
            c[b.name] = c.get(b.name, 0) + 1
    return c


def option_c():
    w, ground, info, placed = FM.site_world()
    extend_site(w, ground)
    groves = build_groves(w, ground)
    return w, ground, info, groves, placed


# ================================================================ renders
def render_a(w, info, p):
    labels = [L(t, pt, side) for t, pt, side in info['labels']]
    render(w, iso('front-left', pitch=PITCH), f'{OUT}/tree_farm_a_iso.png', labels=labels,
           title=f'Option A: tree farm 32 x 32 (four plots), {p["key"]} colourway: '
                 f'{info["herd"]}', min_long_side=RENDER_PX)


def render_b(w, infos):
    hut = infos['hut']
    oak, spr, dko = infos['tree_oak'], infos['tree_spruce'], infos['tree_dark_oak']
    def front_tree(info, x0, dy):
        """Label point on a grown tree in the middle of a plot."""
        x, z = min(((x, z) for x, z, s in info['trees'] if s == 'grown'),
                   key=lambda t: (abs(t[1] - 15), -t[0]))
        return (x0 + x + 0.5, dy, z + 0.5)
    st = [(x, z) for x, z, s in oak['trees'] if s == 'stump']   # a real stump in the oak plot
    labels = [
        L('Logging hut plot 16 x 16: hut, woodpiles, nursery', hut['hut']['roof'], 'left'),
        L('Open bay: crafting table, 4 chests, barrels', hut['hut']['bay'], 'left'),
        L('Sapling nursery: potted stock, 6 species', (4, 1.5, 5.5), 'left'),
        L('Log stacks + chopping block', (12, 3, 2), 'right'),
        L('Free 16 x 16 behind the hut (next plot)', (8, 0, 24), 'left'),
        L('Cut stump (break, replant)', (16 + st[0][0] + 0.5, 1, st[0][1] + 0.5), 'left'),
        L(f'Oak plot 16 x 32: {len(oak["trees"])} spots', front_tree(oak, 16, 6), 'right'),
        L(f'Spruce plot 16 x 32: {len(spr["trees"])} spots', front_tree(spr, 32, 8), 'right'),
        L(f'Dark oak plot 16 x 32: {len(dko["trees"])} squares (2 x 2)',
          front_tree(dko, 48, 8), 'right'),
        L('Seam slots knocked out: lane at z 7..8 through the row', (31.5, 0.3, 7.5), 'right'),
        L('Gate on each plot front', (40, 4.5, 0), 'right'),
        L('Path along the -x side of each plot', (17.5, 0.2, 10), 'right'),
        L('Low lanterns: light 9+ at every sapling', (16 + 10.5, 1.5, 6.5), 'right'),
    ]
    render(w, iso('front-left', pitch=PITCH), f'{OUT}/tree_farm_b_iso.png', labels=labels,
           title='Option B: a row of 16 x 32 tree plots (oak, spruce, dark oak) with a '
                 '16 x 16 logging-hut plot at the end', min_long_side=RENDER_PX)


def grove_label(gi, short=False):
    n = len(gi['trees'])
    big = F.SPECIES[gi['sp']]['big']
    unit = '2 x 2 squares' if big else 'trees'
    return f'{gi["name"]} grove: {n} {unit}'


def render_c(w, ground, info, groves, placed):
    def at(gi, dy=8):
        x0, x1, z0, z1 = gi['box']
        tops = [t for t in gi['trees'] if t[2] == 'grown']
        x, z, _, g = max(tops, key=lambda t: t[0] - t[1])   # the side facing the camera
        return (x + 0.5, g + dy, z + 0.5)
    tall = {'giant_spruce': 18, 'jungle': 15, 'dark_oak': 7, 'cherry': 6}
    site_dy = dict(tall, dark_oak=9)
    labels = [L(grove_label(gi), at(gi, site_dy.get(gi['sp'], 6)), 'right') for gi in groves]
    za = FM.LANE_A[2]
    labels += [
        L('Lantern path from the farm lane to the groves',
          (TRAIL_X0 + 1, ground[(TRAIL_X0, -7)] + .2, -7), 'right'),
        L('Gatehouse (v3 ward)', (info['gate']['box'][0] + 1.5, info['gate']['TT'] + 1,
                                  info['gate']['box'][2]), 'left'),
        L('Great hall', (info['hall']['box'][0] + 6.5, info['hall']['ridge'] - 1,
                         info['hall']['box'][2]), 'left'),
        L('Farm plots in front of the ward (farm_modules.py)', placed['sheep']['at'], 'left'),
        L('Farm lane from the gate, lantern posts', (20, ground[(20, za)] + .2, za), 'left'),
        L('Tithe barn + stable yard', placed['barn']['at'], 'right'),
        L('Chicken coop', placed['coop']['at'], 'right'),
        L('Grange: outer farmstead', placed['grange']['at'], 'right'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/tree_groves_site_iso.png', labels=labels,
           scale=SITE_SCALE, clip=SITE_CLIP,
           title='Option C: species groves further out, on the foot of the east slope beyond '
                 'the farm plots (site extended east to x 149)')
    gm = {gi['sp']: gi for gi in groves}
    b = gm['birch']
    bx, bz = b['door']
    stump = [t for t in gm['oak']['trees'] if t[2] == 'stump'][0]
    sap = [t for t in gm['dark_oak']['trees'] if t[2] == 'sapling'][0]
    lamp = gm['birch']['lamps'][0]
    right = {'oak', 'cherry', 'jungle'}
    close = [L(grove_label(gi), at(gi, tall.get(gi['sp'], 6)),
               'right' if gi['sp'] in right else 'left') for gi in groves]
    close += [
        L('Marker post: species log + lantern', (bx - 0.5, ground[(bx - 1, bz)] + 3,
                                                  bz + 0.5), 'left'),
        L('Kerb: cobblestone + oak fence, follows the slope', (90, ground[(90, 47)] +
                                                              1.5, 47), 'left'),
        L('Lantern path from the farm lane, on between the grove rows',
          (TRAIL_X0 + 1, ground[(TRAIL_X0, -7)] + .2, -7), 'right'),
        L('Podzol floor (giant spruce)', (114, ground[(114, 45)] + 0.2, 45), 'left'),
        L('Cut oak stump', (stump[0] + 0.5, stump[3] + 1, stump[1] + 0.5), 'right'),
        L('Dark oak: 4 saplings on one level', (sap[0] + 1, sap[3] + 0.6, sap[1] + 1), 'left'),
        L('Low lantern in the grove (light 9+)', (lamp[0] + 0.5,
                                                   ground[lamp] + 1.5,
                                                   lamp[1] + 0.5), 'left'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/tree_groves_close.png', labels=close,
           scale=CLOSE_SCALE, clip=CLOSE_CLIP,
           title='Option C close-up: six species groves, loose stone-and-fence edges, '
                 'marker posts, lantern path')


def compare_sheet(wa, ia, wb, ib, wc, groves):
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for key, w, cam, clip in (('a', wa, iso('front-left', pitch=PITCH), None),
                              ('b', wb, iso('front-left', pitch=PITCH), None),
                              ('c', wc, iso(**S.CAMERA), CLOSE_CLIP)):
        tmp = f'{OUT}/_tiles/tree_{key}.png'
        render(w, cam, tmp, scale=COMPARE_SCALE, clip=clip)
        tiles.append(Image.open(tmp).convert('RGB'))
    nb = {k: len(v['trees']) for k, v in ib.items() if 'trees' in v}
    gtxt = ', '.join(f'{gi["name"].lower()} {len(gi["trees"])}' for gi in groves)
    heads = [
        ('A: Tree farm, 32 x 32 (four plots)',
         [ia['herd'],
          'Central logging hut: crafting table, 4 chests, barrels,',
          'woodpiles, chopping block, potted-sapling nursery']),
        ('B: Row of 16 x 32 tree plots + 16 x 16 hut plot',
         [f'Oak {nb["tree_oak"]}, spruce {nb["tree_spruce"]}, dark oak '
          f'{nb["tree_dark_oak"]} (2 x 2) per 16 x 32',
          'Hut plot at the row end: same hut, log stacks,',
          'nursery of all 6 species; lane through the seam slots']),
        ('C: Species groves outside the castle',
         [f'Foot of the east slope, beyond the farm plots: {gtxt}',
          '(2 x 2 squares for dark oak, giant spruce, jungle)',
          'Kerb + fence edge, marker posts, lantern path']),
    ]
    margin, gap, head_h = 40, 40, 190
    W = 2 * margin + sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    th = max(t.height for t in tiles)
    foot = ['Same scale on all three. Bedrock growth rules checked by script for every sapling: '
            'light 9+ from a lantern within 5 steps (sky light by day), nothing solid in the',
            '3 x 3 column above a sapling up to its headroom, 2 x 2 species as four saplings on '
            'one level. Trees drawn grown, cut (stump left) or replanted, so the farms read as '
            'worked.']
    foot_h = 30 + 34 * len(foot)
    H = 2 * margin + 90 + head_h + th + 40 + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Tree farms: three options (same scale)', font=font(44), fill=INK)
    x, y = margin, margin + 90
    for im, (title, lines) in zip(tiles, heads):
        d.rounded_rectangle((x - 8, y - 8, x + im.width + 8, y + head_h + th + 8), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 10), title, font=font(30), fill=INK)
        for i, ln in enumerate(lines):
            d.text((x + 14, y + 58 + 34 * i), ln, font=font(23, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + head_h + th - im.height))
        x += im.width + gap
    fy = H - margin - foot_h + 16
    d.line((margin, fy - 12, W - margin, fy - 12), fill=(200, 196, 188), width=2)
    for i, ln in enumerate(foot):
        d.text((margin, fy + 34 * i), ln, font=font(24, bold=False), fill=INK)
    sheet.save(f'{OUT}/tree_farm_compare.png')
    print(f'wrote {OUT}/tree_farm_compare.png  {W}x{H}')


def main():
    os.makedirs(OUT, exist_ok=True)
    wa, ia, pa = option_a()
    render_a(wa, ia, pa)
    wb, ib = option_b()
    render_b(wb, ib)
    wc, ground, info, groves, placed = option_c()
    render_c(wc, ground, info, groves, placed)
    compare_sheet(wa, ia, wb, ib, wc, groves)
    print('option A:', ia['herd'], 'lowest light', ia['light'])
    for k, v in ib.items():
        if 'trees' in v:
            print('option B', k, len(v['trees']), 'lowest light', v['light'])
    for gi in groves:
        print('option C', gi['sp'], len(gi['trees']), [t[2] for t in gi['trees']],
              'lamps', len(gi['lamps']), 'lowest light', gi['light'], 'box', gi['box'])


if __name__ == '__main__':
    main()
