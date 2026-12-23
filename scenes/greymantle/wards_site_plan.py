"""Greymantle wards 1 to 4: a site plan PROPOSAL (flat top-down, plus a low-detail iso).

Ward 1 is the settled ward (wards/v10_ward.json, read through ward_map.py); wards 2, 3
and 4 are planned around it on the same 16 x 16 plot grid. This is a plan only: the ward
file and every building stay as they are.

- Ward 2 (logging): 3 x 4 plots west of ward 1, behind ward 1's west curtain. One tree
  grove per plot (one species each) and the logging hut in the centre plot.
- Ward 3: 7 x 2 plots behind (south of) wards 2 and 1: the ward keep (2 x 2), the tavern,
  the apothecary, the watch tower and free plots.
- Ward 4 (farms): 2 x 6 plots east of wards 1 and 3: the animal pens and the food farm
  moved out of ward 1, an expansion pen, the apiary, the windmill and a second field.
- Ward 1 is drawn with its PROPOSED uses once ward 4 exists; the plots that change are
  outlined in yellow and say so in their labels.

View: as ward_plan_top.py, NORTH (the gate) at the BOTTOM, EAST on the LEFT (a true top
view turned 180 degrees). A block at world (X, Z) goes on library x = X_HI - X,
z = Z - Z_LO.

Sources: ward 1's grid, ring, towers and gatehouse come from the ward file (USER) via
ward_map.Geo (tower footprints from the building forms, CODE). Every other plot box, wall,
tower and gate below is this plan (ESTIMATE unless noted); plot uses were stated in the
planning thread (USER proposal). Heights are drawing choices.
"""
import os
import sys

from blockrender import World, render, ortho, iso, L, Style

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ward_map as WM  # noqa: E402
import ward_plan_top as WPT  # noqa: E402

# ---------------------------------------------------------------- grid (world blocks)
PLOT = 16                 # plot side (USER: ward file grid)
LANE = 2                  # plot border each side, so 4-wide lanes (USER: ward file grid)
W1_X0, W1_Z0 = 2640, -224  # ward 1 plot grid origin, 4 x 4 plots (USER: ward file via ward_map.py)
W2_X0, W2_Z0, W2_COLS, W2_ROWS = 2592, -224, 3, 4   # ward 2, west of ward 1 (ESTIMATE: this plan)
W3_X0, W3_Z0, W3_COLS, W3_ROWS = 2592, -160, 7, 2   # ward 3, behind wards 2 and 1 (ESTIMATE: this plan)
W4_X0, W4_Z0, W4_COLS, W4_ROWS = 2704, -224, 2, 6   # ward 4, east of wards 1 and 3 (ESTIMATE: this plan)

# ---------------------------------------------------------------- walls and towers
WALL_T = 4                # curtain thickness, centred on a plot seam (USER/ward_map.py ASSUMPTION, as ward 1)
OUTER_X = (2592, 2736)    # outer ring seams, west / east (ESTIMATE: this plan)
OUTER_Z = (-224, -128)    # outer ring seams, front (north) / back (south) (ESTIMATE: this plan)
INNER_WALLS = [           # (axis, seam, from, to): inner walls on shared seams (ESTIMATE: this plan)
    ('x', 2640, -224, -160),   # ward 2 | ward 1 (ward 1's west curtain, as built)
    ('x', 2704, -224, -128),   # ward 1 | ward 4 and ward 3 | ward 4
    ('z', -160, 2592, 2704),   # wards 2 and 1 | ward 3
]
CORNER_T = 8              # new outer corner towers, 8 x 8 centred on the corner seam point (as ward 1's corners)
JUNCTION_T = 6            # simple square towers where an inner wall meets the outer ring (ESTIMATE)
NEW_CORNERS = [(2592, -224), (2736, -224), (2736, -128), (2592, -128)]
JUNCTIONS = [(2592, -160), (2704, -128)]   # ward 1's corner towers already stand on its 4 corners

# ---------------------------------------------------------------- gates
GATE_SIDE_Z = -192        # seam of ward 1's west and east seam towers (USER: ward file, seam 2)
GATE_W1W2_Z = -208        # ward 1 -> ward 2 wall gate, west curtain's first seam, on the lane between the
                          # stable (0,0)+(1,0) and plot (0,1) (USER: ward 2 plan); west seam tower stays intact
GATE_BACK_X = 2672        # seam of ward 1's back seam tower (USER: ward file, seam 2)
GATE_W2W3_X = 2624        # ward 2 -> ward 3 wall gate seam, between ward 2 cols 1 and 2 (ESTIMATE: chosen)
GATE_PASS = 2             # passage width through a converted seam tower (mini gate form A)
GATE_WALL = 4             # passage width of a plain wall gate (mini gate form B2)

# ---------------------------------------------------------------- drawing
CURTAIN_H = 2             # drawn curtain height, top view (ESTIMATE)
TOWER_H = 3               # drawn tower / gatehouse height, top view (ESTIMATE)
ISO_CURTAIN_H = 4         # drawn curtain height, iso (ESTIMATE, low detail)
ISO_TOWER_H = 6           # drawn tower / gatehouse height, iso (ESTIMATE, low detail)
MARGIN = 3                # empty ground drawn round the compound (chosen)
PLAN_SCALE = 18           # px per block, top view (layout only)
ISO_SCALE = 9             # px per block, iso (layout only)
RULER_PX = 20             # ruler font size (layout only)
CHANGED = 'yellow_wool'   # outline drawn round a ward 1 plot whose use changes (chosen)
LANE_BLOCK = 'dirt_path'  # every lane is a dirt path (USER for ward 2; drawn the same everywhere)
GATE_BLOCK = 'copper_block'  # marks a gate passage on the ground, so it reads at plan scale (chosen)

# ward 1 proposed uses: (name, pad block, plots (i, j), change note, spec now in the ward file)
W1_USES = [
    ('Stable', 'stable', [(0, 0), (1, 0)], '', 'stable'),
    ('Gate court + fountain', 'gate_court', [(2, 0)], '', 'gate_court'),
    ('Stonemason', 'stonemason', [(3, 0)], '', 'stonemason'),
    ('Nether portal hall', 'obsidian', [(0, 1)], 'moves in', 'animal_farm'),
    ('Enchanting tower', 'enchant_tower', [(1, 1)], '', 'enchant_tower'),
    ('Bank (small)', 'polished_granite', [(2, 1)], 'moves in', 'open_plot'),
    ('Lava house', 'lava_house', [(3, 1)], '', 'lava_house'),
    ('Free plot', 'open_plot', [(0, 2)], 'freed', 'animal_farm'),
    ('Kitchen', 'kitchen_house', [(1, 2)], '', 'kitchen_house'),
    ('Tall tower house', 'tall_tower_house', [(2, 2)], '', 'tall_tower_house'),
    ('Farmhouse', 'farmhouse_cottage', [(3, 2)], '', 'farmhouse_cottage'),
    ('Free plot', 'open_plot', [(0, 3)], 'freed', 'animal_farm'),
    ('Armory', 'armory', [(1, 3)], 'moves in', 'food_farm'),
    ('Barracks', 'oak_planks', [(2, 3), (3, 3)], 'moves in', 'food_farm'),
]
# ward 2: every plot a grove except the hut (col, row from the west / front)
W2_HUT = (1, 1)
W2_GROVE, W2_HUT_PAD = 'oak_leaves', 'stripped_oak_log'
# ward 3 uses: (name, pad, plots (c, r)); every other ward 3 plot is free
W3_USES = [
    ('Ward keep', 'deepslate_bricks', [(3, 0), (4, 0), (3, 1), (4, 1)]),
    ('Tavern', 'red_terracotta', [(5, 0)]),
    ('Apothecary', 'light_blue_terracotta', [(6, 0)]),
    ('Watch tower', 'cobblestone', [(0, 1)]),
]
# ward 4 uses: (name, pad, plots (c, r), note)
W4_USES = [
    ('Animal pens', 'grass_block', [(1, 0), (1, 1), (1, 2)], 'moved from ward 1'),
    ('Expansion pen (pigs, goats, rabbits)', 'podzol', [(0, 0)], ''),
    ('Apiary', 'honeycomb_block', [(0, 1)], ''),
    ('Windmill', 'white_wool', [(0, 2)], ''),
    ('Food farm', 'farmland', [(0, 3), (0, 4), (0, 5)], 'moved from ward 1, runs front to back'),
    ('Second field (bulk crops)', 'hay_block', [(1, 3), (1, 4), (1, 5)], ''),
]


def plot_box(x0, z0, c, r):
    return (x0 + PLOT * c, x0 + PLOT * c + PLOT - 1, z0 + PLOT * r, z0 + PLOT * r + PLOT - 1)


def module_box(x0, z0, plots):
    bs = [plot_box(x0, z0, c, r) for c, r in plots]
    return (min(b[0] for b in bs), max(b[1] for b in bs), min(b[2] for b in bs), max(b[3] for b in bs))


def pad_of(wb):
    return (wb[0] + LANE, wb[1] - LANE, wb[2] + LANE, wb[3] - LANE)


def wall_box(axis, seam, a, b):
    h = WALL_T // 2
    if axis == 'x':
        return (seam - h, seam + h - 1, a - h, b + h - 1)
    return (a - h, b + h - 1, seam - h, seam + h - 1)


def square(cx, cz, side):
    h = side // 2
    return (cx - h, cx - h + side - 1, cz - h, cz - h + side - 1)


def check_ward1(plot_rows):
    """Every ward 1 plot in W1_USES must name the spec the ward file has there now, so the
    plan cannot drift from the settled layout."""
    now = {}
    for _, _, _, b in plot_rows:
        for q in b['plots']:
            now[tuple(q)] = b['spec']
    for name, _, plots, _, spec in W1_USES:
        for q in plots:
            assert now.get(q) == spec, f'ward 1 plot {q}: file has {now.get(q)}, plan expects {spec} ({name})'
    assert len({q for u in W1_USES for q in u[2]}) == 16


def build(curtain_h, tower_h, rows, plot_rows, geo):
    """The whole compound as world-coordinate draw calls; returns (put, fill, extent, data)."""
    X_LO, X_HI = OUTER_X[0] - CORNER_T // 2 - MARGIN, OUTER_X[1] + CORNER_T // 2 - 1 + MARGIN
    Z_LO, Z_HI = OUTER_Z[0] - CORNER_T // 2 - MARGIN - 2, OUTER_Z[1] + CORNER_T // 2 - 1 + MARGIN
    w = World()

    def put(X, y, Z, name):
        if X_LO <= X <= X_HI and Z_LO <= Z <= Z_HI:
            w.put(X_HI - X, y, Z - Z_LO, name)

    def fill(wb, y0, y1, name):
        for X in range(wb[0], wb[1] + 1):
            for Z in range(wb[2], wb[3] + 1):
                for y in range(y0, y1 + 1):
                    put(X, y, Z, name)

    def ring(u, name):
        for X in range(u[0], u[1] + 1):
            for Z in range(u[2], u[3] + 1):
                if X in (u[0], u[1]) or Z in (u[2], u[3]):
                    put(X, 0, Z, name)

    mods = []          # (ward, name, wb, pad, note)
    # lanes: every ward's plot grid as path
    for x0, z0, nc, nr in ((W1_X0, W1_Z0, 4, 4), (W2_X0, W2_Z0, W2_COLS, W2_ROWS),
                           (W3_X0, W3_Z0, W3_COLS, W3_ROWS), (W4_X0, W4_Z0, W4_COLS, W4_ROWS)):
        fill((x0, x0 + PLOT * nc - 1, z0, z0 + PLOT * nr - 1), 0, 0, LANE_BLOCK)

    # ward 1, proposed uses
    for name, pad, plots, note, _ in W1_USES:
        wb = module_box(W1_X0, W1_Z0, plots)
        u = pad_of(wb)
        fill(u, 0, 0, WPT.PAD.get(pad, pad))
        if pad == 'gate_court':
            fb = WPT.court_fountain()           # court frame, from the court's "fountain" variant
            px0, _, pz0, _ = geo.plot_box(*plots[0])
            rim = geo.wbox((px0 + fb[0], px0 + fb[1], pz0 + fb[2], pz0 + fb[3]))
            fill(rim, 0, 0, 'stone_bricks')
            fill((rim[0] + 1, rim[1] - 1, rim[2] + 1, rim[3] - 1), 0, 0, 'water')
        if note:
            ring(u, CHANGED)
        mods.append((1, name, wb, u, note))
    # ward 2
    for c in range(W2_COLS):
        for r in range(W2_ROWS):
            wb = plot_box(W2_X0, W2_Z0, c, r)
            u = pad_of(wb)
            hut = (c, r) == W2_HUT
            fill(u, 0, 0, W2_HUT_PAD if hut else W2_GROVE)
            mods.append((2, 'Logging hut' if hut else 'Tree grove', wb, u, ''))
    # ward 3
    used = set()
    for name, pad, plots in W3_USES:
        wb = module_box(W3_X0, W3_Z0, plots)
        fill(pad_of(wb), 0, 0, pad)
        used |= set(plots)
        mods.append((3, name, wb, pad_of(wb), ''))
    for c in range(W3_COLS):
        for r in range(W3_ROWS):
            if (c, r) not in used:
                wb = plot_box(W3_X0, W3_Z0, c, r)
                fill(pad_of(wb), 0, 0, 'gravel')
                mods.append((3, 'Free plot', wb, pad_of(wb), ''))
    # ward 4
    for name, pad, plots, note in W4_USES:
        wb = module_box(W4_X0, W4_Z0, plots)
        fill(pad_of(wb), 0, 0, pad)
        mods.append((4, name, wb, pad_of(wb), note))

    # walls: ward 1's ring as built, then the new outer ring and inner walls
    for _, _, wb, _ in (r for r in rows if r[1] == 'curtain wall'):
        fill(wb, 0, curtain_h - 1, 'stone')
    outer = [('z', OUTER_Z[0], OUTER_X[0], OUTER_X[1]), ('z', OUTER_Z[1], OUTER_X[0], OUTER_X[1]),
             ('x', OUTER_X[0], OUTER_Z[0], OUTER_Z[1]), ('x', OUTER_X[1], OUTER_Z[0], OUTER_Z[1])]
    for spec in outer + INNER_WALLS:
        fill(wall_box(*spec), 0, curtain_h - 1, 'stone')
    towers = {}
    for bid, kind, wb, _ in (r for r in rows if r[1] in ('corner tower', 'seam tower', 'gatehouse')):
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[bid] = wb
    for i, (cx, cz) in enumerate(NEW_CORNERS):
        wb = square(cx, cz, CORNER_T)
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[f'new_corner{i}'] = wb
    for i, (cx, cz) in enumerate(JUNCTIONS):
        wb = square(cx, cz, JUNCTION_T)
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[f'junction{i}'] = wb

    # gates: passages cut through as path (the lane carried on through the wall)
    gates = {}
    sr, sb = towers['seam_right'], towers['seam_back']
    g = (GATE_SIDE_Z - GATE_PASS // 2, GATE_SIDE_Z + GATE_PASS // 2 - 1)
    wx = wall_box('x', 2640, 0, 0)
    gates['w1w2'] = (wx[0], wx[1], GATE_W1W2_Z - GATE_WALL // 2, GATE_W1W2_Z + GATE_WALL // 2 - 1)
    gates['w1w4'] = (sr[0], sr[1], *g)
    gates['w1w3'] = (GATE_BACK_X - GATE_PASS // 2, GATE_BACK_X + GATE_PASS // 2 - 1, sb[2], sb[3])
    wz = wall_box('z', -160, 0, 0)
    gates['w2w3'] = (GATE_W2W3_X - GATE_WALL // 2, GATE_W2W3_X + GATE_WALL // 2 - 1, wz[2], wz[3])
    for gb in gates.values():
        for X in range(gb[0], gb[1] + 1):
            for Z in range(gb[2], gb[3] + 1):
                for y in range(tower_h):
                    w.remove(X_HI - X, y, Z - Z_LO)
                put(X, 0, Z, GATE_BLOCK)
    return w, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates


def main():
    files, branches = [WM.BASE], WM.DEFAULT_BRANCHES
    d = WM.load(files, branches)
    geo = WM.Geo(d, files[0])
    rows = WM.address_rows(d, geo)
    plot_rows = [r for r in rows if r[3] is not None and 'plots' in r[3]]
    assert geo.wbox(geo.grid_box)[::2] == (W1_X0, W1_Z0), 'ward 1 grid moved in the ward file'
    check_ward1(plot_rows)

    w, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates = build(CURTAIN_H, TOWER_H, rows, plot_rows, geo)

    def pt(X, y, Z):
        return (X_HI - X + 0.5, y, Z - Z_LO + 0.5)

    def centre(wb, y):
        return pt((wb[0] + wb[1]) / 2, y, (wb[2] + wb[3]) / 2)

    mid_x = (OUTER_X[0] + OUTER_X[1]) / 2
    labs = labels(mods, towers, gates, pt, centre, mid_x, TOWER_H)

    gy = TOWER_H + 1.1
    guides = []
    for X in range(X_LO, X_HI + 2):
        if X % 16 == 0:
            lx = X_HI + 1 - X
            guides.append(((lx, gy, 0), (lx, gy, Z_HI - Z_LO + 1)))
    for Z in range(Z_LO, Z_HI + 2):
        if Z % 16 == 0:
            lz = Z - Z_LO
            guides.append(((0, gy, lz), (X_HI - X_LO + 1, gy, lz)))

    note = ('PROPOSAL, not the ward file: ward 1 (settled grid, ring and towers) with its proposed uses once '
            'ward 4 exists (yellow outline = use changes), and planned wards 2, 3 and 4 on the same 16 x 16 grid.\n'
            f'Compound ring seams X {OUTER_X[0]}/{OUTER_X[1]}, Z {OUTER_Z[0]}/{OUTER_Z[1]}; inner walls on seams '
            'X 2640, X 2704 and Z -160; walls 4 thick, centred on seams. Gates (copper) carry a lane on through the wall. '
            'Dashed lines = chunk lines (each plot is one chunk). North (gate) at the bottom, east on the left.')
    os.makedirs('out', exist_ok=True)
    render(w, ortho('top'), 'out/wards_site_plan.png', title='Greymantle wards 1 to 4: site plan (proposal)',
           note=note, labels=labs, ruler=True, grid=False,
           ruler_hmap=lambda v: X_HI - v, ruler_htitle='world X',
           ruler_vmap=lambda v: Z_LO + v, ruler_vtitle='world Z',
           ruler_every=8, ruler_major=2, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=guides, style=Style(glow=0.2), scale=PLAN_SCALE, ruler_size=RULER_PX)

    # low-detail iso of the same pads and walls, from outside the gate (north-west)
    wi, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates = build(ISO_CURTAIN_H, ISO_TOWER_H, rows, plot_rows, geo)
    labs = [L(t, pt(*p), side=s) for t, p, s in iso_labels(towers)]
    render(wi, iso('front-right'), 'out/wards_site_plan_iso.png',
           title='Greymantle wards 1 to 4 (proposal): pads and walls from outside the gate',
           note='Low detail: plot pads coloured as in the site plan, walls and towers as blocks. '
                'Seen from the north-west, outside ward 1\'s gate.',
           labels=labs, style=Style(glow=0.2), scale=ISO_SCALE)


def iso_labels(towers):
    gh = towers['gatehouse']
    return [
        ('Ward 1 gatehouse', ((gh[0] + gh[1]) / 2, ISO_TOWER_H, gh[2]), 'right'),
        ('Ward 2: logging', (2616, 1, -200), 'right'),
        ('Ward 1', (2680, 1, -184), 'right'),
        ('Ward 3', (2620, 1, -136), 'right'),
        ('Ward 4: farms', (2720, 1, -150), 'left'),
    ]


def labels(mods, towers, gates, pt, centre, mid_x, tower_h):
    labs = []

    def side_of(wb):
        return 'left' if (wb[0] + wb[1]) / 2 > mid_x else 'right'

    for ward, name, wb, u, note in mods:
        if name in ('Free plot', 'Tree grove'):
            continue
        txt = name + shape_text_box(wb) + f', {WPT.chunk_text(wb)}'
        if note:
            txt += f' ({note})'
        labs.append(L(txt, centre(u, 1), side=side_of(wb)))
    # one label per ward for its free plots / groves
    free1 = [m for m in mods if m[0] == 1 and m[1] == 'Free plot']
    f1 = free1[0][3]
    labs.append(L('Ward 1 free plots x2 (freed by the pens moving out)',
                   pt((f1[0] + f1[1]) / 2, 1, W1_Z0 + 3 * PLOT - 0.5), side=side_of(free1[0][2])))
    free3 = [m for m in mods if m[0] == 3 and m[1] == 'Free plot']
    f3 = free3[0][3]
    labs.append(L(f'Ward 3 free plots x{len(free3)} (gravel)', centre(f3, 1), side='right'))
    groves = [m for m in mods if m[1] == 'Tree grove']
    g0 = next(m for m in groves if m[2][0] == W2_X0 and m[2][2] == W2_Z0 + 2 * PLOT)
    labs.append(L(f'Tree groves x{len(groves)} (one species per plot)', centre(g0[3], 1), side='right'))
    # ward names, each pointing at a lane in its ward
    labs += [
        L('WARD 1 (settled grid; proposed uses)', pt(2672, 1, -176), side='left'),
        L('WARD 2: logging (planned, 3x4)', pt(2608, 1, -176), side='right'),
        L('WARD 3 (planned, 7x2)', pt(2624, 1, -144), side='right'),
        L('WARD 4: farms (planned, 2x6)', pt(2720, 1, -176), side='left'),
    ]
    gh = towers['gatehouse']
    labs.append(L(f'Ward 1 gatehouse (main gate, north), {WPT.chunk_text(gh)}',
                   pt((gh[0] + gh[1]) / 2, tower_h, gh[2] + 1), side='right'))
    gtxt = {
        'w1w2': ('Gate ward 1 - ward 2 (wall gate, seam Z -208)', 'right'),
        'w1w4': ('Gate ward 1 - ward 4 (east seam tower, mini gate form A, seam Z -192)', 'left'),
        'w1w3': ('Gate ward 1 - ward 3 (back seam tower, seam X 2672)', 'left'),
        'w2w3': ('Gate ward 2 - ward 3 (wall gate, seam X 2624)', 'right'),
    }
    for k, gb in gates.items():
        t, s = gtxt[k]
        labs.append(L(t, centre(gb, 0.5), side=s))
    labs.append(L('Corner towers (new, 8x8) at the compound corners', centre(towers['new_corner3'], tower_h),
                   side='right'))
    return labs


def shape_text_box(wb):
    nc, nr = (wb[1] - wb[0] + 1) // PLOT, (wb[3] - wb[2] + 1) // PLOT
    if nc == nr == 1:
        return ''
    if nc > 1 and nr > 1:
        return f' {nc}x{nr}'
    return f' 1x{max(nc, nr)}'


if __name__ == '__main__':
    main()
