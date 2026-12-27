"""Animal pens, top-down plan: the 1x3 west plot of the ward (chunks 165,-11..-13).

Flat top view in the plan orientation used for these plans, as the food farm plans: NORTH (gate) at the BOTTOM,
EAST on the LEFT. A block at local (lx, lz) goes on library x = X_MAX - lx, z = lz - Z_MIN.
Local frame: lx 0 = world X 2640 (grows east), lz 0 = world Z -208 (grows south).
Source tags: USER = stated by the user, MAP = ward map, MC = Minecraft rule,
CHOSEN = design choice made for this plan, ESTIMATE = guessed.
"""
import os

from blockrender import World, render, ortho, L, Style

# ---------------------------------------------------------------- site
PLOT_X = (0, 15)            # plot width, lx (USER: chunk 165)
PLOT_Z = (0, 47)            # plot length, lz (USER: chunks -11..-13, 1x3)
WORLD_X0 = 2640             # world X of lx 0 (USER / MAP)
WORLD_Z0 = -208             # world Z of lz 0 (USER / MAP)
PASTE = (2640, 92, -208)    # paste corner (USER)
PAD_Y, WALK_Y = 92, 93      # (USER / MAP)
X_MIN, X_MAX = -4, 21       # drawn lx range: seam tower outer face .. east neighbours (CHOSEN)
Z_MIN, Z_MAX = -6, 51       # drawn lz range: street .. corner tower outer face (CHOSEN)
CHUNK_LX = (0, 16)          # world X 2640 and 2656 (MAP)
CHUNK_LZ = (0, 16, 32, 48)  # world Z -208, -192, -176, -160 (MAP)

USABLE = (2, 13, 2, 45)     # x0, x1, z0, z1 inside the 2-block lane border (USER)
NOTCH = (2, 3, 44, 45)      # corner tower inside the usable box, stays empty (USER / MAP)
CURTAIN_W = (-2, 1, Z_MIN, 49)    # wall_left X 2638..2641, 4 thick (MAP, 4-thick ASSUMPTION)
CURTAIN_S = (X_MIN, X_MAX, 46, 49)  # wall_back Z -162..-159 (MAP)
CORNER_TOWER = (-4, 3, 44, 51)    # corner_bl X 2636..2643 Z -164..-157 (MAP)
SEAM_TOWER = (-4, 1, 14, 17)      # seam_left X 2636..2641 Z -194..-191 (MAP)
CURTAIN_H, TOWER_H = 3, 4         # drawn heights, context only (ESTIMATE)

# ---------------------------------------------------------------- layout
GATE_X = (7, 8)             # 2-wide main oak fence gate in the north fence, lz 1 (USER, centred)
FENCE_N_Z = 1               # north fence row (USER)
FENCE_E_X = 14              # east fence column (USER)
MAIN_EW = ((2, 13), (2, 3))     # main path, 2 wide (USER)
KEEPER_NS = ((2, 3), (4, 43))   # keeper path, 2 wide, ends at the notch (USER)
YARD = (4, 13, 4, 7)        # keeper yard reserve 10 x 4 (USER)
FENCE_ROWS = (8, 15, 22, 29, 36, 43)   # fence rows between pens (USER)
PEN_FIRST = (9, 16, 23, 30, 37)        # first interior lz of each pen (USER)
PEN_ROWS = 6                # interior rows per pen (USER)
PEN_X = (5, 13)             # interior lx, 9 wide (USER)
PEN_W_FENCE_X = 4           # west pen fence column (USER)
PEN_GATE_V = 1              # pen gate: row index v of the interior (CHOSEN)
STALL_U, STALL_V = (6, 8), (0, 2)   # 3x3 stall in the NE corner, pen-relative u = lx-5, v = lz-first (USER)
STALL_GATE_U = 7            # stall gate in its south fence, u (CHOSEN)
STRIP_Z = (44, 45)          # spare grass strip south of pen 5, lx 4..13 (left over by the layout)
CAULDRON_H = 0              # trough cells use water cauldrons (CHOSEN)
HORSE_WALL_H = 1            # cobblestone wall under the oak fence: horse fence 2 blocks high (MC: horses jump 1.5+)

# neighbours as context (MAP plot grid; usable boxes 12 x 12, lane 2)
ARMORY = (2, 13, -14, -3)   # plot (0,0) across the street, lz -16..-1 (MAP)
ENCHANT = (18, 21, 2, 13)   # plot (1,1) enchant tower, usable lx 18..29, only 4 columns drawn (MAP)
KITCHEN = (18, 21, 18, 29)  # plot (1,2) kitchen (MAP)
FOODFARM = (18, 21, 34, 45)  # plot (1,3) food farm (MAP)

# (name, label, animals, count, breeding items, extra kinds)
PENS = [
    dict(key='cow', name='Cows', n=6, item='wheat'),
    dict(key='sheep', name='Sheep', n=8, item='wheat'),
    dict(key='pig', name='Pigs', n=6, item='carrots / potatoes / beetroot'),
    dict(key='chicken', name='Chickens', n=10, item='seeds'),
    dict(key='horse', name='Horses', n=2, item='golden apple / golden carrot, hay'),
]
ANIMAL_BLOCK = {'cow': 'cow', 'sheep': 'sheep', 'pig': 'pig', 'chicken': 'chicken', 'horse': 'horse'}
FEED_BLOCK = {'cow': 'hay_block', 'sheep': 'hay_block', 'horse': 'hay_block'}
FEED_CELLS = {'cow': [(4, 5), (5, 5)], 'sheep': [(4, 5), (5, 5)], 'horse': [(4, 5), (5, 5)]}
SHADE_UV = (0, 2, 3, 5)     # 3x3 canopy in the SW corner of the pen (u0,u1,v0,v1) (CHOSEN)
SHADE_UV_CHICKEN = (3, 4, 3, 5)  # chickens: coop takes the SW corner, 2x3 canopy beside it (stall fence at u5)
TROUGH = [(0, 0), (1, 0)]   # 1x2 trough (CHOSEN)
LANTERN_UV = [(-1, 5), (9, 2)]   # fence posts: west fence (lx 4) and east fence (lx 14) (CHOSEN)
MUD_UV = [(u, v) for u in (2, 3, 4) for v in (1, 2)]    # pig wallow (CHOSEN)
DUST_UV = [(u, v) for u in (3, 4) for v in (1, 2)]   # chicken dust bath (CHOSEN)
COOP_UV = (0, 2, 3, 5)      # chicken coop 3x3 (USER)
HITCH_UV = [(7, 5), (8, 5)] # horse 2x1 hitching rail (USER)
YARD_ITEMS = {(13, 4): 'water_cauldron', (13, 5): 'water_cauldron', (12, 4): 'barrel',
              (12, 5): 'chest', (11, 4): 'composter', (10, 4): 'composter',
              (11, 5): 'crafting_table', (13, 7): 'hay_block', (12, 7): 'hay_block'}
YARD_LANTERN = (13, 6)      # lantern post at the yard's east edge (CHOSEN)
PLAN_SCALE = 44             # px per block (layout only)

# top-view stand-ins (library unchanged, as in the food farm plan)
TOP = {'carrot_trough': 'copper_block'}


# ---------------------------------------------------------------- helpers
def rng(a, b):
    return range(a, b + 1)


def in_box(x, z, b):
    return b[0] <= x <= b[1] and b[2] <= z <= b[3]


def lib(lx, lz):
    return X_MAX - lx, lz - Z_MIN


def pt(lx, y, lz):
    return (X_MAX - lx + 0.5, y, lz - Z_MIN + 0.5)


def pen_cell(i, u, v):
    return PEN_X[0] + u, PEN_FIRST[i] + v


def build():
    """Return dict cell -> list of (layer, block, kwargs); layer 0 floor, 1 above, 2 lantern/top."""
    c = {}
    info = {}

    def put(x, z, y, name, **k):
        c.setdefault((x, z), {})[y] = (name, k)

    def floor(x, z, name):
        assert in_box(x, z, USABLE), (x, z)
        assert not in_box(x, z, NOTCH), (x, z)
        put(x, z, 0, name)

    for x in rng(USABLE[0], USABLE[1]):
        for z in rng(USABLE[2], USABLE[3]):
            if not in_box(x, z, NOTCH):
                floor(x, z, 'dirt_path')
    # main + keeper paths already dirt_path; pens/yard/strip overwrite the floor below
    for x in rng(YARD[0], YARD[1]):
        for z in rng(YARD[2], YARD[3]):
            floor(x, z, 'gravel' if (x + z) % 2 else 'dirt_path')
    for (x, z), b in YARD_ITEMS.items():
        put(x, z, 1, b)
    put(*YARD_LANTERN, 1, 'oak_fence')
    put(*YARD_LANTERN, 2, 'lantern')
    for x in rng(4, 13):
        for z in rng(*STRIP_Z):
            floor(x, z, 'grass_block')

    # fences
    fence = set()
    for x in rng(USABLE[0], FENCE_E_X):
        fence.add((x, FENCE_N_Z))
    for z in rng(FENCE_N_Z, USABLE[3]):
        fence.add((FENCE_E_X, z))
    for r in FENCE_ROWS:
        for x in rng(PEN_W_FENCE_X, FENCE_E_X):
            fence.add((x, r))
    for z in rng(FENCE_ROWS[0], FENCE_ROWS[-1]):
        fence.add((PEN_W_FENCE_X, z))
    gates = {(x, FENCE_N_Z): 'x' for x in GATE_X}
    for i in range(5):
        gates[(PEN_W_FENCE_X, PEN_FIRST[i] + PEN_GATE_V)] = 'z'
    tall = set()   # horse pen: 2-high fence
    for x in rng(PEN_W_FENCE_X, FENCE_E_X):
        tall |= {(x, FENCE_ROWS[4]), (x, FENCE_ROWS[5])}
    for z in rng(FENCE_ROWS[4], FENCE_ROWS[5]):
        tall |= {(PEN_W_FENCE_X, z), (FENCE_E_X, z)}

    lanterns = []
    for i, pen in enumerate(PENS):
        a = PEN_FIRST[i]
        key = pen['key']
        uv_all = [(u, v) for u in range(9) for v in range(PEN_ROWS)]
        used = {}
        for u, v in uv_all:
            floor(*pen_cell(i, u, v), 'grass_block')
        # stall: fence on its west (u5, v0..3) and south (v3, u5..8) sides, gate in the south
        stall_fence = [(5, v) for v in range(0, 4)] + [(u, 3) for u in range(5, 9)]
        for u, v in stall_fence:
            x, z = pen_cell(i, u, v)
            fence.add((x, z))
            used[(u, v)] = 'sf'
            if (u, v) == (STALL_GATE_U, 3):
                gates[(x, z)] = 'x'
        for u in rng(*STALL_U):
            for v in rng(*STALL_V):
                used[(u, v)] = 'stall'
        for u, v in TROUGH:
            put(*pen_cell(i, u, v), 1, 'water_cauldron')
            used[(u, v)] = 'trough'
        if key == 'chicken':
            for u, v in DUST_UV:
                x, z = pen_cell(i, u, v)
                floor(x, z, ['gravel', 'coarse_dirt', 'dirt'][(u + v) % 3])
                used[(u, v)] = 'dust'
            for u in rng(COOP_UV[0], COOP_UV[1]):
                for v in rng(COOP_UV[2], COOP_UV[3]):
                    put(*pen_cell(i, u, v), 1, 'spruce_planks')
                    used[(u, v)] = 'coop'
            sh = SHADE_UV_CHICKEN
            feed = [((7, 5), 'barrel'), ((8, 5), 'hopper')]
        else:
            sh = SHADE_UV
            feed = []
        for u in rng(sh[0], sh[1]):
            for v in rng(sh[2], sh[3]):
                put(*pen_cell(i, u, v), 1, 'oak_leaves')
                used[(u, v)] = 'shade'
        if key == 'pig':
            for u, v in MUD_UV:
                floor(*pen_cell(i, u, v), 'mud')
                used[(u, v)] = 'mud'
            feed = [((3, 5), 'composter'), ((4, 5), TOP['carrot_trough']), ((5, 5), TOP['carrot_trough'])]
        for uv in FEED_CELLS.get(key, []):
            feed.append((uv, FEED_BLOCK[key]))
        for (u, v), b in feed:
            x, z = pen_cell(i, u, v)
            if b == TOP['carrot_trough']:
                floor(x, z, 'dirt')
            put(x, z, 1, b)
            used[(u, v)] = 'feed'
        if key == 'horse':
            for u, v in HITCH_UV:
                put(*pen_cell(i, u, v), 1, 'oak_fence')
                used[(u, v)] = 'hitch'
        # lanterns on the fence posts of the pen
        for lu, lv in LANTERN_UV:
            lanterns.append((PEN_X[0] + lu, a + lv))
        # animals on free grass, evenly spread
        free = [(u, v) for v in range(PEN_ROWS) for u in range(9)
                if (u, v) not in used and (u, v) != (0, PEN_GATE_V)
                and not (v == PEN_GATE_V and u == 0)]
        n = pen['n']
        step = len(free) / n
        picks = [free[int(step * k + step / 2)] for k in range(n)]
        for u, v in picks:
            put(*pen_cell(i, u, v), 1, ANIMAL_BLOCK[key])
        def is_grass(u, v):
            lay = c[pen_cell(i, u, v)]
            fenced = pen_cell(i, u, v) in fence
            top = lay.get(1, ('',))[0]
            return lay[0][0] == 'grass_block' and not fenced and top in ('', 'oak_leaves') \
                or lay[0][0] == 'grass_block' and not fenced and top in tuple(ANIMAL_BLOCK.values())
        grass = sum(1 for u, v in uv_all if is_grass(u, v))
        pen['grass'] = grass
        info[key] = dict(used=used, picks=picks)
    return c, fence, gates, tall, lanterns, info


def make_world(c, fence, gates, tall, lanterns):
    w = World()

    def put(lx, y, lz, name, **k):
        if X_MIN <= lx <= X_MAX and Z_MIN <= lz <= Z_MAX:
            x, z = lib(lx, lz)
            w.put(x, y, z, name, **k)

    for lx in rng(X_MIN, X_MAX):
        for lz in rng(Z_MIN, 49):
            put(lx, 0, lz, 'dirt_path')
    for box, name in ((ARMORY, 'deepslate_bricks'), (ENCHANT, 'polished_andesite'),
                      (KITCHEN, 'bricks'), (FOODFARM, 'farmland')):
        for lx in rng(box[0], box[1]):
            for lz in rng(box[2], box[3]):
                if Z_MIN <= lz:
                    put(lx, 0, lz, name)
    for box, h, name in ((CURTAIN_W, CURTAIN_H, 'stone'), (CURTAIN_S, CURTAIN_H, 'stone'),
                         (CORNER_TOWER, TOWER_H, 'stone_bricks'), (SEAM_TOWER, TOWER_H, 'stone_bricks')):
        for lx in rng(box[0], box[1]):
            for lz in rng(box[2], box[3]):
                for y in range(h):
                    put(lx, y, lz, name)

    def p2(lx, y, lz, name, **k):
        put(lx, y, lz, name, **k)
    for (x, z), layers in c.items():
        for y, (name, k) in sorted(layers.items()):
            p2(x, y, z, name, **k)
    for x, z in fence:
        if (x, z) in tall:
            if (x, z) in gates:
                put(x, 1, z, 'oak_fence_gate', axis=gates[(x, z)])
                put(x, 2, z, 'oak_fence_gate', axis=gates[(x, z)])
            else:
                put(x, 1, z, 'cobblestone_wall')
                put(x, 2, z, 'oak_fence')
        elif (x, z) in gates:
            put(x, 1, z, 'oak_fence_gate', axis=gates[(x, z)])
        else:
            put(x, 1, z, 'oak_fence')
    for x, z in lanterns:
        assert (x, z) in fence, (x, z)
        put(x, 3 if (x, z) in tall else 2, z, 'lantern')
    return w


def check(c, fence, gates, tall, lanterns, info):
    assert all(in_box(x, z, USABLE) for x, z in c), 'cell outside usable area'
    assert not any(in_box(x, z, NOTCH) for x, z in list(c) + list(fence)), 'notch not empty'
    lanes = lambda x, z: not in_box(x, z, USABLE)           # noqa: E731
    assert all(in_box(x, z, USABLE) or lanes(x, z) for x, z in fence)
    assert all(g in fence for g in gates)
    assert len({(x, z) for x, z in lanterns}) == len(lanterns)
    for x, z in lanterns:
        assert (x, z) in fence
    pw = PEN_X[1] - PEN_X[0] + 1
    assert pw * PEN_ROWS == 54
    for i, pen in enumerate(PENS):
        a = PEN_FIRST[i]
        assert a - 1 == FENCE_ROWS[i] and a + PEN_ROWS == FENCE_ROWS[i + 1]
        n_fence_stall = len([1 for k in info[pen['key']]['used'].values() if k == 'sf'])
        used = info[pen['key']]['used']
        assert len(set(info[pen['key']]['picks'])) == pen['n']
        assert pen['n'] <= 24
        print(f"pen {i + 1} {pen['name']:9s} lz {a}..{a + PEN_ROWS - 1} (Z {WORLD_Z0 + a}..{WORLD_Z0 + a + PEN_ROWS - 1}) "
              f"animals {pen['n']} grass {pen['grass']} ({pen['grass'] / pen['n']:.1f} each) stall-fence {n_fence_stall}")
    # each animal pen's free grass must give at least 4 per animal
    for pen in PENS:
        # chickens are tiny and also use the coop and dust bath; others need about 5+ grass each
        assert pen['grass'] / pen['n'] >= (2.5 if pen['key'] == 'chicken' else 5), pen
    print('checks OK')


def pen_label(i):
    p = PENS[i]
    base = f"{i + 1}. {p['name']} x{p['n']}, 9x6 = 54, grass {p['grass']}"
    if p['key'] == 'horse':
        return base + ' (+1 foal; llamas can swap in). 2-high fence: cobble wall + oak fence (horses jump)'
    return base + f", breed with {p['item']}. Fence 1.5 high is enough"


def labels(info):
    labs = []
    for i, p in enumerate(PENS):
        a = PEN_FIRST[i]
        labs.append(L(pen_label(i), pt(10, 1, a + 4.2), side='left'))
    for i, p in enumerate(PENS):
        a = PEN_FIRST[i]
        if i == 0:
            labs.append(L("Pen gate: 1-wide fence gate onto the keeper path (every pen)", pt(4, 2, a + PEN_GATE_V), side='right'))
            labs.append(L("Water trough: 2 water cauldrons (every pen)", pt(5.5, 2, a), side='right'))
            labs.append(L("Shade: oak tree canopy over grass", pt(6, 2, a + 4), side='right'))
            labs.append(L("Lantern on fence post (2 per pen)", pt(14, 3.2, a + 2), side='left'))
            labs.append(L(f"Breeding / holding stall 3x3, own gate (every pen)", pt(12, 1, a + 1), side='left'))
        if p['key'] in ('cow', 'sheep', 'horse'):
            labs.append(L(f"{i + 1}. Feed: hay bales", pt(9.5, 2, a + 5), side='right'))
        if p['key'] == 'pig':
            labs.append(L("3. Feed: composter + carrot trough", pt(8, 2, a + 5), side='right'))
            labs.append(L("3. Mud wallow", pt(8, 1, a + 1.5), side='right'))
        if p['key'] == 'chicken':
            labs.append(L("4. Coop 3x3, spruce, nest boxes", pt(6, 2, a + 4), side='right'))
            labs.append(L("4. Seed feeder: barrel + hopper", pt(12.5, 2, a + 5), side='right'))
            labs.append(L("4. Dust bath: gravel / dirt", pt(8.5, 1, a + 1.5), side='right'))
        if p['key'] == 'horse':
            labs.append(L("5. Hitching / tack rail 2x1", pt(12.5, 2, a + 5), side='right'))
    labs += [
        L('Main gate, 2-wide oak fence gate (north)', pt(7.5, 2, FENCE_N_Z), side='right'),
        L('Main path, 2 wide (east-west)', pt(11, 1, 2.5), side='right'),
        L('Keeper path, 2 wide (pen gates open from here)', pt(3, 1, 12), side='right'),
        L('Yard reserve (farmhouse yard, to be placed later)', pt(7, 1, 5.5), side='right'),
        L('Yard service spot: trough, hay, barrel, chest, composters, bench', pt(12, 2, 5), side='left'),
        L('Lantern post in the yard', pt(13.5, 3.2, 6), side='left'),
        L('Corner tower; its 2x2 notch stays empty', pt(2.5, 1, 44.5), side='right'),
        L('Spare grass strip (lz 44..45)', pt(8, 1, 44.5), side='left'),
        L('Seam tower (west)', pt(-2, TOWER_H, 15.5), side='right'),
        L('West curtain wall', pt(-1, CURTAIN_H, 30), side='right'),
        L('South curtain wall', pt(10, CURTAIN_H, 47.5), side='left'),
        L('East fence (lx 14)', pt(14, 2, 30.5), side='left'),
        L('Armory plot (0,0) across the street', pt(8, 1, -4), side='right'),
        L('Street (lanes)', pt(8, 1, -1), side='left'),
        L('Enchant plot (1,1) to the east', pt(20, 1, 8), side='left'),
        L('Kitchen plot (1,2) to the east', pt(20, 1, 24), side='left'),
        L('Food farm plot (1,3) to the east', pt(20, 1, 40), side='left'),
        L('Chunk line X 2656', pt(16, 5, 25), side='left'),
        L('Chunk line X 2640', pt(0, 5, 25), side='right'),
    ]
    return [lb for lb in labs if lb.text]


def main():
    os.makedirs('out', exist_ok=True)
    c, fence, gates, tall, lanterns, info = build()
    check(c, fence, gates, tall, lanterns, info)
    w = make_world(c, fence, gates, tall, lanterns)
    guides = [((X_MAX + 1 - cx, 5.1, 0), (X_MAX + 1 - cx, 5.1, Z_MAX - Z_MIN + 1)) for cx in CHUNK_LX]
    guides += [((0, 5.1, cz - Z_MIN), (X_MAX - X_MIN + 1, 5.1, cz - Z_MIN)) for cz in CHUNK_LZ]
    x0, x1 = NOTCH[0], NOTCH[1] + 1
    z0, z1 = NOTCH[2], NOTCH[3] + 1
    xa, xb = X_MAX + 1 - x0, X_MAX + 1 - x1
    za, zb = z0 - Z_MIN, z1 - Z_MIN
    guides += [((xa, 5.1, za), (xb, 5.1, za)), ((xa, 5.1, zb), (xb, 5.1, zb)),
               ((xa, 5.1, za), (xa, 5.1, zb)), ((xb, 5.1, za), (xb, 5.1, zb))]
    note = (f'Animal pens: plot (0,1..3) = chunks 165,-11..-13, X {WORLD_X0}..{WORLD_X0 + 15} Z {WORLD_Z0}..{WORLD_Z0 + 47}. '
            f'Paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}. North (gate) at the bottom, east on the left. Dashed = chunk lines and tower notch.\n'
            'Breeding items: cows and sheep wheat; pigs carrots, potatoes or beetroot; chickens seeds; horses golden apple or golden carrot (hay to feed); llamas hay bales. '
            'All pens below the 24-entity cramming limit; stall holds the breeding pair + baby.')
    render(w, ortho('top'), 'out/animal_pen_plan_top.png', title='Animal pens: five pens on the 1x3 west plot',
           note=note, labels=labels(info), ruler=True, grid=False,
           ruler_hmap=lambda v: WORLD_X0 + X_MAX - v, ruler_htitle='world X',
           ruler_vmap=lambda v: WORLD_Z0 + Z_MIN + v, ruler_vtitle='world Z',
           ruler_every=2, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=guides, style=Style(glow=0.25), scale=PLAN_SCALE)


if __name__ == '__main__':
    main()
