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
  outlined in yellow, and so are their legend swatches.

Top view text: at Derek's request (he reads on a phone) the top view has no leader-line
labels. Every plot shows its chunk id, drawn at the plot's projected world centre through
render's overlay hook; ward names and gate codes sit on the plan; and a legend below the
plan lists each building by chunk id, ward by ward. The iso keeps ordinary L() labels.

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

from PIL import Image, ImageDraw

from blockrender import World, render, ortho, iso, L, Style
from blockrender.render import font, INK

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
PLAN_SCALE = 14           # px per block, top view (layout only)
ISO_SCALE = 9             # px per block, iso (layout only)
CHANGED = 'yellow_wool'   # outline drawn round a ward 1 plot whose use changes (chosen)
LANE_BLOCK = 'dirt_path'  # every lane is a dirt path (USER for ward 2; drawn the same everywhere)
GATE_BLOCK = 'copper_block'  # marks a gate passage on the ground, so it reads at plan scale (chosen)

# ---------------------------------------------------------------- top view text (layout only, chosen)
# Derek reads the plan on a phone: no leader lines; a chunk id on every plot, ward names
# and gate codes on the plan, and a legend below it (portrait suits a phone).
TITLE_PX = 64             # title and compass font (render's label size)
RULER_PX = 34             # ruler font; numbers only on chunk lines
RULER_EVERY = 16          # ruler numbers and major ticks every chunk line
ID_PX_MAX = 90            # chunk id font cap; shrunk until the id fits ID_FILL of a pad
ID_FILL = 0.9             # widest id line (with its halo) may fill this share of a pad
ID_HALO = 0.09            # white halo round the id text, in font sizes (no box: the pad shows)
ID_PAD = 12               # px inside the ward / gate tag boxes
ID_LINE_H = 1.08          # line height of the two-line id, in font sizes
WARD_PX = 44              # ward names on the lanes and gate codes
TAG_BOX, TAG_INK = (40, 40, 52), (255, 255, 255)
SWATCH_INSET, SWATCH_N = 2, 2   # pad colour sampled from a 2 x 2 patch 2 in from the pad corner
LEGEND_FRAC = 0.025       # legend font target, as a share of the image width; shrunk to fit
LEGEND_MARGIN = 60        # px round the legend panel
LEGEND_COL_GAP = 80       # px between legend columns
LEGEND_GAP_EM = 0.45      # gaps swatch | id | name, in font sizes
LEGEND_LINE_H = 1.38      # legend line height, in font sizes
SWATCH_EM = 1.0           # swatch side, in font sizes
HEADER_SCALE, HEADER_LINE_H = 1.08, 1.5   # ward headers
HEADER_GAP_EM = 0.7       # space above a ward header that follows another ward block
NOTE_SCALE, NOTE_LINE_H = 0.8, 1.35       # footnotes
CHANGED_RGB, CHANGED_W = (232, 190, 32), 6   # yellow outline round a changed plot's swatch
RULE_INK, NOTE_INK = (150, 146, 138), (70, 70, 78)
# ward name tags: (text, world (X, Z) on a lane seam between two rows of the ward)
WARD_TAGS = [('WARD 1', (2680, -192)), ('WARD 2', (2616, -192)),
             ('WARD 3', (2616, -144)), ('WARD 4', (2728, -176))]
WARD_HEADS = [(1, 'WARD 1 — proposed uses'), (2, 'WARD 2 — logging'),
              (3, 'WARD 3'), (4, 'WARD 4 — farms')]
GATES = {                 # gate code drawn on the plan, and its legend text
    'main': ('MG', 'Main gate (north)'),
    'w1w2': ('G1', 'Ward 1 – ward 2'),     # wall gate, west curtain's first seam
    'w1w3': ('G2', 'Ward 1 – ward 3'),     # through the back seam tower
    'w1w4': ('G3', 'Ward 1 – ward 4'),     # through the east seam tower
    'w2w3': ('G4', 'Ward 2 – ward 3'),     # wall gate on seam X 2624
}
LEGEND_NAME = {'Free plot': 'Free', 'Gate court + fountain': 'Gate court'}
FOOTNOTES = [
    'Order: in each ward, front row (north, gate side) first, each row west to east, '
    'i.e. by chunk z, then chunk x.',
    'Each plot is one chunk; the plan shows chunk x over chunk z. A range such as 170,-9..-11 '
    'is one building on chunks z -9 to -11.',
    'Yellow outline = ward 1 plot whose use changes: a building moves in, or the plot is freed. '
    'The animal pens and food farm in ward 4 move out of ward 1.',
    'Lanes are dirt paths; grey = walls and towers; copper = gate passages (G1, G4 wall gates; '
    'G2, G3 through seam towers). PROPOSAL: the ward file is not changed.',
    'North (main gate) at the bottom, east on the left: the view walking in through the gate, '
    'as in ward_plan_top.',
]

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
    ('Animal pens', 'grass_block', [(1, 0), (1, 1), (1, 2)], 'from ward 1'),
    ('Expansion pen', 'podzol', [(0, 0)], ''),         # pigs, goats, rabbits
    ('Apiary', 'honeycomb_block', [(0, 1)], ''),
    ('Windmill', 'white_wool', [(0, 2)], ''),
    ('Food farm', 'farmland', [(0, 3), (0, 4), (0, 5)], 'from ward 1'),   # runs front to back
    ('Second field', 'hay_block', [(1, 3), (1, 4), (1, 5)], ''),          # bulk crops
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

    marks = {}       # filled by the overlay: pad colours, sampled from the drawing
    os.makedirs('out', exist_ok=True)
    out = 'out/wards_site_plan.png'
    render(w, ortho('top'), out, title='Greymantle wards 1 to 4: site plan (proposal)',
           ruler=True, grid=False,
           ruler_hmap=lambda v: X_HI - v, ruler_htitle='world X',
           ruler_vmap=lambda v: Z_LO + v, ruler_vtitle='world Z',
           ruler_every=RULER_EVERY, ruler_major=RULER_EVERY,
           compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           style=Style(glow=0.2, label_size=TITLE_PX), scale=PLAN_SCALE, ruler_size=RULER_PX,
           overlay=lambda canvas, to_canvas: plan_overlay(canvas, to_canvas, pt, mods, towers, gates,
                                                          marks))
    add_legend(out, mods, marks)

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


def chunk_id(wb):
    """World box -> its chunk id as Derek writes it, e.g. '167,-13' or '170,-9..-11'."""
    return WPT.chunk_text(wb).split(' ', 1)[1]


def text_chip(d, centre, lines, fnt, fill, ink, pad, radius, halo=0):
    """Centred lines of text on a canvas point: in a rounded box (fill), or with a white
    halo `halo` px wide and no box (fill None), so the pad colour shows round it."""
    lh = fnt.size * ID_LINE_H
    tw = max(d.textlength(t, font=fnt) for t in lines)
    w, h = tw + 2 * pad, lh * len(lines) + pad
    x0, y0 = centre[0] - w / 2, centre[1] - h / 2
    if fill:
        d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius, fill=fill)
    for i, t in enumerate(lines):
        d.text((centre[0], y0 + pad / 2 + lh * (i + 0.5)), t, font=fnt, fill=ink, anchor='mm',
               stroke_width=halo, stroke_fill=(255, 255, 255))


def plan_overlay(canvas, to_canvas, pt, mods, towers, gates, marks):
    """Draw the chunk id on every plot, ward names on lanes and gate codes on the plan;
    record each module's pad colour (sampled from the drawing) for the legend swatches."""
    def px(X, Z, y=1):
        return to_canvas(pt(X, y, Z))

    def mid(wb, y=1):
        return px((wb[0] + wb[1]) / 2, (wb[2] + wb[3]) / 2, y)

    def sample(X0, Z0, n):
        xs, ys = zip(px(X0, Z0), px(X0 + n, Z0 + n))
        patch = canvas.crop((int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))).convert('RGB')
        return tuple(int(v) for v in patch.resize((1, 1), Image.BOX).getpixel((0, 0)))

    for ward, name, wb, u, note in mods:
        marks[wb] = sample(u[0] + SWATCH_INSET, u[2] + SWATCH_INSET, SWATCH_N)
    for k, gb in gates.items():
        marks[k] = sample(gb[0], gb[2], 1)
    marks['main'] = sample(towers['gatehouse'][0] + 1, towers['gatehouse'][2] + 1, 1)

    d = ImageDraw.Draw(canvas)
    # one id per chunk: "x," over "z", as big as the pad allows
    pad_px = abs(px(0, 0)[0] - px(PLOT - 2 * LANE, 0)[0])
    chunks = [(X, Z) for _, _, wb, _, _ in mods
              for X in range(wb[0], wb[1], PLOT) for Z in range(wb[2], wb[3], PLOT)]
    texts = [(f'{X // PLOT},', f'{Z // PLOT}') for X, Z in chunks]
    size = ID_PX_MAX
    def halo(n):
        return max(2, round(n * ID_HALO))
    while size > 8 and max(font(size).getlength(t) for tt in texts for t in tt) + 2 * halo(size) > ID_FILL * pad_px:
        size -= 1
    fid = font(size)
    for (X, Z), tt in zip(chunks, texts):
        text_chip(d, px(X + PLOT / 2 - 0.5, Z + PLOT / 2 - 0.5), tt, fid, None, INK, 0, 0, halo(size))
    marks['id_px'] = size
    # ward names on a lane of each ward, gate codes on the gates
    fw = font(WARD_PX)
    for text, (X, Z) in WARD_TAGS:
        text_chip(d, px(X, Z, TOWER_H), [text], fw, TAG_BOX, TAG_INK, ID_PAD, ID_PAD)
    for k, gb in list(gates.items()) + [('main', towers['gatehouse'])]:
        text_chip(d, mid(gb, TOWER_H), [GATES[k][0]], fw, TAG_BOX, TAG_INK, ID_PAD, ID_PAD)


def wrap(d, text, fnt, width):
    out, line = [], ''
    for word in text.split():
        t = (line + ' ' + word).strip()
        if line and d.textlength(t, font=fnt) > width:
            out.append(line)
            line = word
        else:
            line = t
    return out + [line]


def legend_blocks(mods):
    """[(header, [(id text, name, note, swatch key, changed)])] in reading order."""
    blocks = []
    for ward, head in WARD_HEADS:
        ms = sorted((m for m in mods if m[0] == ward), key=lambda m: (m[2][2], m[2][0]))
        rows = []
        for _, name, wb, _, note in ms:
            name = 'Freed' if note == 'freed' else LEGEND_NAME.get(name, name)
            rows.append((chunk_id(wb), name, note, wb, ward == 1 and bool(note)))
        blocks.append((head, rows))
    blocks.append(('GATES', [(code, text, '', k, False) for k, (code, text) in GATES.items()]))
    return blocks


def add_legend(path, mods, marks):
    """Append the legend panel below the plan: one line per building, ward by ward."""
    plan = Image.open(path).convert('RGB')
    W, H = plan.size
    d = ImageDraw.Draw(plan)
    blocks = legend_blocks(mods)
    # split into columns at ward boundaries, as evenly as the blocks allow
    sizes = [1 + len(r) for _, r in blocks]
    best = min(range(1, len(blocks)), key=lambda i: abs(sum(sizes[:i]) - sum(sizes[i:])))
    cols = [blocks[:best], blocks[best:]]
    m = LEGEND_MARGIN
    col_w = (W - 2 * m - LEGEND_COL_GAP) / len(cols)

    def block_w(size, head, rows):
        # ids align within a ward block, so one long id does not widen every block
        fb, fr = font(size), font(size, bold=False)
        idw = max(fb.getlength(r[0]) for r in rows)
        return max([font(int(size * HEADER_SCALE)).getlength(head)] +
                   [size * (SWATCH_EM + LEGEND_GAP_EM * 2) + idw + fr.getlength(r[1]) for r in rows])

    size = int(W * LEGEND_FRAC)
    while size > 10 and max(block_w(size, h, rs) for h, rs in blocks) > col_w:
        size -= 1
    fb, fr, fh = font(size), font(size, bold=False), font(int(size * HEADER_SCALE))
    lh = size * LEGEND_LINE_H
    hh = fh.size * HEADER_LINE_H
    col_h = [sum(hh + lh * len(rs) for _, rs in c) + size * HEADER_GAP_EM * (len(c) - 1) for c in cols]
    fn = font(int(size * NOTE_SCALE), bold=False)
    notes = [ln for t in FOOTNOTES for ln in wrap(d, '• ' + t, fn, W - 2 * m)]
    note_h = fn.size * NOTE_LINE_H * len(notes)
    LH = int(m + max(col_h) + m / 2 + note_h + m)
    out = Image.new('RGB', (W, H + LH), plan.getpixel((0, 0)))
    out.paste(plan, (0, 0))
    d = ImageDraw.Draw(out)
    d.line([(m, H), (W - m, H)], fill=RULE_INK, width=3)
    for ci, col in enumerate(cols):
        x0, y = m + ci * (col_w + LEGEND_COL_GAP), H + m
        for bi, (head, rows) in enumerate(col):
            y += size * HEADER_GAP_EM if bi else 0
            idw = max(fb.getlength(r[0]) for r in rows)
            d.text((x0, y), head, font=fh, fill=INK)
            y += hh
            for idt, name, note, key, changed in rows:
                sw = size * SWATCH_EM
                sy = y + (lh - sw) / 2
                d.rectangle([x0, sy, x0 + sw, sy + sw], fill=marks[key], outline=RULE_INK, width=2)
                if changed:
                    d.rectangle([x0 - CHANGED_W, sy - CHANGED_W, x0 + sw + CHANGED_W, sy + sw + CHANGED_W],
                                outline=CHANGED_RGB, width=CHANGED_W)
                tx = x0 + sw + size * LEGEND_GAP_EM
                d.text((tx, y + lh / 2), idt, font=fb, fill=INK, anchor='lm')
                tx += idw + size * LEGEND_GAP_EM
                d.text((tx, y + lh / 2), name, font=fr, fill=INK, anchor='lm')
                y += lh
    y = H + m + max(col_h) + m / 2
    for ln in notes:
        d.text((m, y), ln, font=fn, fill=NOTE_INK)
        y += fn.size * NOTE_LINE_H
    out.save(path)
    print(f'legend: {size} px text, chunk ids {marks["id_px"]} px; final {out.size[0]}x{out.size[1]}')


if __name__ == '__main__':
    main()
