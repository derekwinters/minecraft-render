"""Järngård wards 1 to 4 (greymantle style): the site plan (flat top-down, plus a low-detail iso).

    python -m blockrender scenes/jarngard/wards_site_plan.py [--current]

With --current (as the docs site renders it) only the approved plan, 'stagger'
(core and offshoots, out/wards_site_plan_stagger.png), is drawn.

Ward 1 is the settled ward (wards/v10_ward.json, read through ward_map.py); wards 2, 3
and 4 are planned around it on the same 16 x 16 plot grid. This is a plan only: the ward
file and every building stay as they are.

- Ward 2 (logging): 3 x 4 plots west of ward 1, behind ward 1's west curtain. One tree
  grove per plot (one species each) and the logging hut in the centre plot.
  That spot is now taken by Färgargården, the dye ward (162..164, -14..-11; USER, Dec 2026):
  the notes under both plans say so; ward 2 is not redrawn.
- Ward 3: 7 x 2 plots behind (south of) wards 2 and 1: the ward keep (2 x 2), the
  apothecary, the watch tower and free plots (the tavern moves to ward 1, on the bank's plot).
- Ward 4 (farms): 2 x 6 plots east of wards 1 and 3: the animal pens and the food farm
  moved out of ward 1, an expansion pen, the apiary, the windmill and a second field
  ('stagger' instead has one 3 x 2 farm field in place of the food farm).
- Ward 1 is drawn with its PROPOSED uses once ward 4 exists; the plots that change are
  outlined in yellow, and so are their legend swatches. The tavern takes the plot the small
  bank had (167,-13; USER, Dec 2026: "The bank will be replaced with the tavern"), so the
  bank is not placed. The Nether portal hall goes in the back-west corner plot, 165,-11
  (USER, Dec 2026: "swap the nether portal hall into 165,-11, in the corner"); 165,-13 and
  165,-12 are freed.

Two variants come from one description each (VARIANTS: wards -> plot grid and uses, gates,
text): 'rect', the clean-rectangle plan above (out/wards_site_plan.png, plus the iso), and
'stagger' (out/wards_site_plan_stagger.png, top view only), core and offshoots, as
requested (each expansion a little offset or uniquely shaped or placed; ward 3 a 4 x 4 ward
like 1, wards 2 and 4 offshoots): ward 3 is a 4 x 4 core ward behind
ward 1 (165..168, -10..-7; its keep on 166..167, -10..-9, as requested (the tall tower
moved to 166, 167 instead of 165, 166), so G2 is a plain wall gate at the 165 | 166 seam), ward 2 is set back two chunks on the west (162..164, -12..-9) and
ward 4 skips row -14 on the east (169..170, -13..-11 plus 169..171, -10..-9, that last
3 x 2 block one farm field, the user's own crop layout, in place of ward 1's food farm); the other
chunks of the bounding box are open grass outside the walls. Ward 3's outer back wall gets a
seam tower at its midpoint shaped as ward 1's (`seam_towers`).
Walls and new towers are derived from each variant's ward chunk sets (ward_walls,
ward_towers): a wall on every chunk edge between two wards or a ward and the outside, a
corner tower on every outline corner and a junction tower where three regions meet,
except where ward 1 already has a tower or its gatehouse.

Top view text: as requested (the plan is read on a phone) the top view has no leader-line
labels. Every plot shows its chunk id, drawn at the plot's projected world centre through
render's overlay hook; ward names and gate codes sit on the plan; and a legend below the
plan lists each building by chunk id, ward by ward. The iso keeps ordinary L() labels.

View: as ward_plan_top.py, NORTH (the gate) at the BOTTOM, EAST on the LEFT (a true top
view turned 180 degrees). A block at world (X, Z) goes on library x = X_HI - X,
z = Z - Z_LO: x runs west, the world's frame mirrored, so both views are drawn with a
mirrored camera (blockrender.mirrored) and show the world as built.

Sources: ward 1's grid, ring, towers and gatehouse come from the ward file (USER) via
ward_map.Geo (tower footprints from the building forms, CODE). Every other plot box, wall,
tower and gate below is this plan (ESTIMATE unless noted); plot uses were stated in the
planning thread (USER proposal). Heights are drawing choices.
"""
import os
import sys

from PIL import Image, ImageDraw

from blockrender import World, render, ortho, iso, mirrored, L, Style
from blockrender.render import font, INK

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.join(os.path.dirname(HERE), 'greymantle')   # the greymantle style: kits and data
sys.path.insert(0, GREY)
sys.path.insert(0, HERE)
import ward_map as WM  # noqa: E402
import ward_plan_top as WPT  # noqa: E402

# ---------------------------------------------------------------- grid (world blocks)
PLOT = 16                 # plot side = one chunk (USER: ward file grid)
LANE = 2                  # plot border each side, so 4-wide lanes (USER: ward file grid)
W1_X0, W1_Z0 = 2640, -224  # ward 1 plot grid origin, 4 x 4 plots (USER: ward file via ward_map.py)

# ---------------------------------------------------------------- walls and towers (both variants)
WALL_T = 4                # curtain thickness, centred on a plot seam (USER/ward_map.py ASSUMPTION, as ward 1)
CORNER_T = 8              # new outer corner towers, 8 x 8 centred on the corner seam point (as ward 1's corners)
JUNCTION_T = 6            # simple square towers where an inner wall meets the outer ring (ESTIMATE)

# ---------------------------------------------------------------- gates (both variants)
GATE_SIDE_Z = -192        # seam of ward 1's west and east seam towers (USER: ward file, seam 2)
GATE_BACK_X = 2672        # seam of ward 1's back seam tower (USER: ward file, seam 2)
GATE_W3_X = 2656          # 'stagger' G2: seam between chunks 165 and 166 (ESTIMATE: this plan)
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
# The plan is read on a phone: no leader lines; a chunk id on every plot, ward names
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
WARD_HEADS = [(1, 'WARD 1 — proposed uses'), (2, 'WARD 2 — logging'),
              (3, 'WARD 3'), (4, 'WARD 4 — farms')]
LEGEND_NAME = {'Free plot': 'Free', 'Gate court + fountain': 'Gate court'}
OUTSIDE_BLOCK = 'grass_block'   # open ground outside the walls (USER: "outside the walls", grass)
OUTSIDE_TAG_BOX = (150, 146, 138)   # lighter tag for the open ground, so it reads as not a ward (chosen)
RANGE_EG = ('170,-9..-11', '-9 to -11')   # footnote range example unless a variant sets range_eg
FOOTNOTES = [
    'Order: in each ward, front row (north, gate side) first, each row west to east, '
    'i.e. by chunk z, then chunk x.',
    'Each plot is one chunk; the plan shows chunk x over chunk z. A range such as {eg} '
    'is one building on chunks z {eg_z}.',
    'Yellow outline = ward 1 plot whose use changes: a building moves in, or the plot is freed. '
    'The animal pens move from ward 1 to ward 4 and the food farm leaves ward 1; the tavern takes the bank\'s plot.',
    'Lanes are dirt paths; grey = walls and towers; copper = gate passages ({wall} wall gates; '
    '{tower} through seam towers). The ward file is not changed yet.',
    'North (main gate) at the bottom, east on the left: the view walking in through the gate, '
    'as in ward_plan_top.',
]

# ward 1 proposed uses: (name, pad block, plots (i, j), change note, spec now in the ward file)
W1_USES = [
    ('Stable', 'stable', [(0, 0), (1, 0)], '', 'stable'),
    ('Gate court + fountain', 'gate_court', [(2, 0)], '', 'gate_court'),
    ('Stonemason', 'stonemason', [(3, 0)], '', 'stonemason'),
    ('Free plot', 'open_plot', [(0, 1)], 'freed', 'animal_farm'),
    ('Enchanting tower', 'enchant_tower', [(1, 1)], '', 'enchant_tower'),
    ('Tavern', 'red_terracotta', [(2, 1)], 'moves in', 'open_plot'),   # replaces the bank (USER, Dec 2026)
    ('Lava house', 'lava_house', [(3, 1)], '', 'lava_house'),
    ('Free plot', 'open_plot', [(0, 2)], 'freed', 'animal_farm'),
    ('Kitchen', 'kitchen_house', [(1, 2)], '', 'kitchen_house'),
    ('Tall tower house', 'tall_tower_house', [(2, 2)], '', 'tall_tower_house'),
    ('Farmhouse', 'farmhouse_cottage', [(3, 2)], '', 'farmhouse_cottage'),
    # back-west corner, 165,-11 (USER, Dec 2026: "swap the nether portal hall into 165,-11, in the corner")
    ('Nether portal hall', 'obsidian', [(0, 3)], 'moves in', 'animal_farm'),
    ('Armory', 'armory', [(1, 3)], 'moves in', 'food_farm'),
    ('Barracks', 'oak_planks', [(2, 3), (3, 3)], 'moves in', 'food_farm'),
]
# ward 2: every plot a grove except the hut (col, row from the west / front)
W2_GROVE, W2_HUT_PAD = 'oak_leaves', 'stripped_oak_log'
W2_USES = [('Logging hut', W2_HUT_PAD, [(1, 1)], '')]   # centre plot (USER: hut in the centre)
# ward 4 uses: (name, pad, plots (c, r), note)
W4_USES = [
    ('Animal pens', 'grass_block', [(1, 0), (1, 1), (1, 2)], 'from ward 1'),
    ('Expansion pen', 'podzol', [(0, 0)], ''),         # pigs, goats, rabbits
    ('Apiary', 'honeycomb_block', [(0, 1)], ''),
    ('Windmill', 'white_wool', [(0, 2)], ''),
    ('Food farm', 'farmland', [(0, 3), (0, 4), (0, 5)], 'from ward 1'),   # runs front to back
    ('Second field', 'hay_block', [(1, 3), (1, 4), (1, 5)], ''),          # bulk crops
]
WARD1 = dict(ward=1, x0=W1_X0, z0=W1_Z0, cols=4, rows=4, uses=W1_USES, rest=None, ring_changed=True)
WARD4 = dict(ward=4, x0=2704, z0=-224, cols=2, rows=6, uses=W4_USES, rest=None)   # east of wards 1 and 3 (ESTIMATE)

# ---------------------------------------------------------------- the variants
# One description per plan: wards (plot grid origin, size, uses (name, pad, plots (c, r),
# note); `rest` = (name, pad) for every plot no use names; optional `plots` = the (c, r)
# that belong to the ward, default the full grid), gates, text, output. Walls and new towers
# are derived from the ward chunk sets (ward_walls, ward_towers). Optional: `seam_towers`
# (id, ward 1 tower to copy, its seam point, new seam point), `heads` (legend ward order and
# headers, default WARD_HEADS), `range_eg` (footnote range example, default RANGE_EG).
# Gate kinds: ('wall', axis, seam, at) = plain wall gate GATE_WALL wide centred on `at`;
# ('tower', ward 1 tower id, axis of passage, at) = passage GATE_PASS wide through a seam tower.
VARIANTS = {
    # the clean-rectangle plan (ESTIMATE: this plan; uses USER proposal)
    'rect': dict(
        out='out/wards_site_plan.png',
        title='Järngård wards 1 to 4: site plan (proposal)',
        wards=[
            WARD1,
            dict(ward=2, x0=2592, z0=-224, cols=3, rows=4, uses=W2_USES,          # west of ward 1
                 rest=('Tree grove', W2_GROVE)),
            dict(ward=3, x0=2592, z0=-160, cols=7, rows=2, rest=('Free plot', 'gravel'),  # behind wards 2 and 1
                 uses=[('Ward keep', 'deepslate_bricks', [(3, 0), (4, 0), (3, 1), (4, 1)], ''),
                       ('Apothecary', 'light_blue_terracotta', [(6, 0)], ''),
                       ('Watch tower', 'cobblestone', [(0, 1)], '')]),
            WARD4,
        ],
        gates={   # code, legend text, kind
            'main': ('MG', 'Main gate (north)', None),
            # west curtain's first seam, on the lane between the stable and plot (0,1) (USER: ward 2 plan)
            'w1w2': ('G1', 'Ward 1 – ward 2', ('wall', 'x', 2640, -208)),
            'w1w3': ('G2', 'Ward 1 – ward 3', ('tower', 'seam_back', 'x', GATE_BACK_X)),
            'w1w4': ('G3', 'Ward 1 – ward 4', ('tower', 'seam_right', 'z', GATE_SIDE_Z)),
            # between ward 2 cols 1 and 2 (ESTIMATE: chosen)
            'w2w3': ('G4', 'Ward 2 – ward 3', ('wall', 'z', -160, 2624)),
        },
        # ward name tags: (text, world (X, Z) on a lane seam between two rows of the ward)
        tags=[('WARD 1', (2680, -192)), ('WARD 2', (2616, -192)),
              ('WARD 3', (2616, -144)), ('WARD 4', (2728, -176))],
        notes=['Now taken: Färgargården, the dye ward, stands on ward 2\'s spot west of ward 1 '
               '(162..164, -14..-11; USER, Dec 2026). Ward 2 is not moved here (its new place is open).'],
    ),
    # core and offshoots (USER): each expansion a little offset or uniquely shaped or placed,
    # no row -14 in ward 4, ward 3 a 4 x 4 ward like 1, wards 2 and 4 offshoots; the exact chunks below are ESTIMATE (this plan). Walls and
    # corner / junction towers come from the ward chunk sets (ward_walls / ward_towers).
    'stagger': dict(
        out='out/wards_site_plan_stagger.png',
        title='Järngård wards 1 to 4: core and offshoots',
        wards=[
            WARD1,
            # core ward, 4 x 4 like ward 1, directly behind it: chunks 165..168, -10..-7
            dict(ward=3, x0=2640, z0=-160, cols=4, rows=4, rest=('Free plot', 'gravel'),
                 # keep on 166..167, -10..-9 (USER, Dec 2026: "Move tall tower to 166,167 instead
                 # of 165,166"); 165,-10 and 165,-9 are free
                 uses=[('Ward keep', 'deepslate_bricks', [(1, 0), (2, 0), (1, 1), (2, 1)], ''),
                       ('Apothecary', 'light_blue_terracotta', [(3, 0)], ''),
                       ('Watch tower', 'cobblestone', [(0, 3)], '')]),   # back-west corner, 165,-7
            # logging offshoot, west: chunks 162..164, -12..-9; logging hut on 163,-11
            dict(ward=2, x0=2592, z0=-192, cols=3, rows=4, uses=W2_USES,
                 rest=('Tree grove', W2_GROVE)),
            # farm offshoot, east, skipping row -14: chunks 169..170, -13..-11 plus 169..171, -10..-9
            dict(ward=4, x0=2704, z0=-208, cols=3, rows=5, rest=('Free plot', 'gravel'),
                 plots=[(c, r) for c in (0, 1) for r in range(3)] + [(c, r) for c in range(3) for r in (3, 4)],
                 uses=[('Expansion pen', 'podzol', [(0, 0)], ''),
                       ('Animal pens', 'grass_block', [(1, 0), (1, 1), (1, 2)], 'from ward 1'),
                       ('Apiary', 'honeycomb_block', [(0, 1)], ''),
                       ('Windmill', 'white_wool', [(0, 2)], ''),
                       # one 3 x 2 field, 169..171, -10..-9 (USER, Dec 2026: "use the whole farm
                       # plot ... at once. I have a different layout I'm gonna try for the crops")
                       ('Farm field (3 x 2)', 'farmland',
                        [(c, r) for r in (3, 4) for c in range(3)], 'replaces food farm')]),
        ],
        gates={
            'main': ('MG', 'Main gate (north)', None),
            # between ward 1 plots (0,2) (freed) and (0,3) (Nether portal hall)
            'w1w2': ('G1', 'Ward 1 – ward 2', ('wall', 'x', 2640, -176)),
            # plain wall gate on the -160 wall at the 165 | 166 seam: the lane between the Nether
            # portal hall and the armory, into the lane between 165 and the keep (ward 1's back
            # seam tower, X 2672, would open into the keep, so it stays whole)
            'w1w3': ('G2', 'Ward 1 – ward 3', ('wall', 'z', -160, GATE_W3_X)),
            'w1w4': ('G3', 'Ward 1 – ward 4', ('tower', 'seam_right', 'z', GATE_SIDE_Z)),
            'w2w3': ('G4', 'Ward 2 – ward 3', ('wall', 'x', 2640, -144)),
            'w3w4': ('G5', 'Ward 3 – ward 4', ('wall', 'x', 2704, -144)),
        },
        # ward 3's outer back wall gets a seam tower at its midpoint, as ward 1's back wall
        # (same form as ward 1's seam_back); its west and east midpoints get corner towers
        # from ward_towers, where the offshoots end
        seam_towers=[('w3_seam_back', 'seam_back', (GATE_BACK_X, -160), (GATE_BACK_X, -96))],
        tags=[('WARD 1', (2680, -192)), ('WARD 2', (2616, -160)),
              ('WARD 3', (2672, -112)), ('WARD 4', (2728, -176))],   # ward 3 tag clear of the keep
        outside_tag=('OUTSIDE THE WALLS', (2616, -208)),
        heads=[(1, 'WARD 1 — core'), (3, 'WARD 3 — core'),
               (2, 'WARD 2 — logging offshoot'), (4, 'WARD 4 — farm offshoot')],
        range_eg=('170,-11..-13', '-11 to -13'),
        notes=['Ward 3 is a 4 x 4 core ward behind ward 1 (165..168, -10..-7); ward 2 (logging, '
               '162..164, -12..-9) and ward 4 (farms, 169..170, -13..-11 plus 169..171, -10..-9) are '
               'offshoots on the west and east; ward 4 skips row -14. Other chunks are open grass '
               'outside the walls.',
               'The food farm module from ward 1 is not moved: it is replaced by one 3 x 2 farm '
               'field on 169..171, -10..-9, laid out with a custom crop layout.',
               'Now taken: Färgargården, the dye ward, stands west of ward 1 on 162..164, -14..-11 (USER, '
               'Dec 2026), the spot ward 2 had in the first plan; it overlaps this ward 2 on rows -12..-11. '
               'Ward 2 is not moved here (its new place is open).'],
    ),
}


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


def ward_plots(wd):
    """The ward's plots as (c, r) from its grid origin: `plots` if given, else the full grid."""
    return wd.get('plots') or [(c, r) for r in range(wd['rows']) for c in range(wd['cols'])]


def ward_chunks(v):
    """{ward: set of chunks (cx, cz)} for variant `v`."""
    return {wd['ward']: {(wd['x0'] // PLOT + c, wd['z0'] // PLOT + r) for c, r in ward_plots(wd)}
            for wd in v['wards']}


def _region(chunks):
    owner = {q: k for k, qs in chunks.items() for q in qs}
    return lambda q: owner.get(q)        # None = outside the walls


def ward_walls(chunks):
    """A wall (axis, seam, from, to) on every chunk edge whose two sides are in different
    wards, or one side is outside."""
    reg, walls = _region(chunks), set()
    for cx, cz in set().union(*chunks.values()):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if reg((cx + dx, cz + dz)) != reg((cx, cz)):
                if dx:
                    walls.add(('x', PLOT * (cx + max(dx, 0)), PLOT * cz, PLOT * (cz + 1)))
                else:
                    walls.add(('z', PLOT * (cz + max(dz, 0)), PLOT * cx, PLOT * (cx + 1)))
    return sorted(walls)


def ward_towers(chunks, keep_clear):
    """(corners, junctions) as world seam points: a corner tower at every corner of the
    outline (convex or re-entrant), a junction tower where three or more regions meet
    ('outside' counts as one); no tower on a point inside a box of `keep_clear`."""
    reg = _region(chunks)
    pts = {(cx + dx, cz + dz) for cx, cz in set().union(*chunks.values()) for dx in (0, 1) for dz in (0, 1)}
    corners, junctions = [], []
    for px, pz in sorted(pts, key=lambda p: (p[1], p[0])):
        X, Z = PLOT * px, PLOT * pz
        if any(b[0] <= X <= b[1] and b[2] <= Z <= b[3] for b in keep_clear):
            continue
        a, b, c, d = (reg((px - 1, pz - 1)), reg((px, pz - 1)), reg((px - 1, pz)), reg((px, pz)))
        n_in = sum(r is not None for r in (a, b, c, d))
        straight = (a is None) == (b is None) and (c is None) == (d is None) or \
                   (a is None) == (c is None) and (b is None) == (d is None)
        if 0 < n_in < 4 and not (n_in == 2 and straight):
            corners.append((X, Z))
        elif len({a, b, c, d}) >= 3:
            junctions.append((X, Z))
    return corners, junctions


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


def build(v, curtain_h, tower_h, rows, geo):
    """Variant `v` as world-coordinate draw calls; returns (world, extent, mods, towers, gates)."""
    chunks = ward_chunks(v)
    walls = ward_walls(chunks)
    xs = [s for a, s, *_ in walls if a == 'x'] + [e for a, _, *ab in walls if a == 'z' for e in ab]
    zs = [s for a, s, *_ in walls if a == 'z'] + [e for a, _, *ab in walls if a == 'x' for e in ab]
    X_LO, X_HI = min(xs) - CORNER_T // 2 - MARGIN, max(xs) + CORNER_T // 2 - 1 + MARGIN
    Z_LO, Z_HI = min(zs) - CORNER_T // 2 - MARGIN - 2, max(zs) + CORNER_T // 2 - 1 + MARGIN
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

    # open ground outside the walls: every chunk of the wards' bounding box in no ward
    inside = set().union(*chunks.values())
    cxs, czs = [q[0] for q in inside], [q[1] for q in inside]
    for cx in range(min(cxs), max(cxs) + 1):
        for cz in range(min(czs), max(czs) + 1):
            if (cx, cz) not in inside:
                fill(plot_box(PLOT * cx, PLOT * cz, 0, 0), 0, 0, OUTSIDE_BLOCK)
    # lanes: every ward plot as path
    for wd in v['wards']:
        for c, r in ward_plots(wd):
            fill(plot_box(wd['x0'], wd['z0'], c, r), 0, 0, LANE_BLOCK)

    mods = []          # (ward, name, wb, pad, note)
    for wd in v['wards']:
        used = set()
        for name, pad, plots, note, *_ in wd['uses']:
            wb = module_box(wd['x0'], wd['z0'], plots)
            u = pad_of(wb)
            fill(u, 0, 0, WPT.PAD.get(pad, pad))
            if pad == 'gate_court':
                fb = WPT.court_fountain()           # court frame, from the court's "fountain" variant
                px0, _, pz0, _ = geo.plot_box(*plots[0])
                rim = geo.wbox((px0 + fb[0], px0 + fb[1], pz0 + fb[2], pz0 + fb[3]))
                fill(rim, 0, 0, 'stone_bricks')
                fill((rim[0] + 1, rim[1] - 1, rim[2] + 1, rim[3] - 1), 0, 0, 'water')
            if note and wd.get('ring_changed'):
                ring(u, CHANGED)
            used |= set(plots)
            mods.append((wd['ward'], name, wb, u, note))
        if wd['rest']:
            for c, r in sorted(ward_plots(wd)):
                if (c, r) not in used:
                    wb = plot_box(wd['x0'], wd['z0'], c, r)
                    fill(pad_of(wb), 0, 0, wd['rest'][1])
                    mods.append((wd['ward'], wd['rest'][0], wb, pad_of(wb), ''))

    # walls: ward 1's ring as built, then the variant's outer and inner walls
    for _, _, wb, _ in (r for r in rows if r[1] == 'curtain wall'):
        fill(wb, 0, curtain_h - 1, 'stone')
    for spec in walls:
        fill(wall_box(*spec), 0, curtain_h - 1, 'stone')
    towers = {}
    for bid, kind, wb, _ in (r for r in rows if r[1] in ('corner tower', 'seam tower', 'gatehouse')):
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[bid] = wb
    # extra seam towers: a copy of a ward 1 seam tower moved from its seam point (lx, lz) to
    # (cx, cz), so it sits on its wall as the original does (flush inside, standing proud outside)
    for tid, like, (lx, lz), (cx, cz) in v.get('seam_towers', []):
        lb = towers[like]
        wb = (lb[0] - lx + cx, lb[1] - lx + cx, lb[2] - lz + cz, lb[3] - lz + cz)
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[tid] = wb
    corners, junctions = ward_towers(chunks, list(towers.values()))
    for i, (cx, cz) in enumerate(corners):
        wb = square(cx, cz, CORNER_T)
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[f'new_corner{i}'] = wb
    for i, (cx, cz) in enumerate(junctions):
        wb = square(cx, cz, JUNCTION_T)
        fill(wb, 0, tower_h - 1, 'stone_bricks')
        towers[f'junction{i}'] = wb

    # gates: passages cut through as path (the lane carried on through the wall)
    gates = {}
    for k, (_, _, kind) in v['gates'].items():
        if kind is None:
            continue
        if kind[0] == 'wall':
            _, axis, seam, at = kind
            wb = wall_box(axis, seam, 0, 0)
            span = (at - GATE_WALL // 2, at + GATE_WALL // 2 - 1)
            gates[k] = (wb[0], wb[1], *span) if axis == 'x' else (*span, wb[2], wb[3])
        else:
            _, tid, axis, at = kind
            tb = towers[tid]
            span = (at - GATE_PASS // 2, at + GATE_PASS // 2 - 1)
            gates[k] = (*span, tb[2], tb[3]) if axis == 'x' else (tb[0], tb[1], *span)
    for gb in gates.values():
        for X in range(gb[0], gb[1] + 1):
            for Z in range(gb[2], gb[3] + 1):
                for y in range(tower_h):
                    w.remove(X_HI - X, y, Z - Z_LO)
                put(X, 0, Z, GATE_BLOCK)
    return w, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates


def site_plan(v, rows, geo):
    """Top view of variant `v` with chunk ids and the legend below."""
    w, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates = build(v, CURTAIN_H, TOWER_H, rows, geo)

    def pt(X, y, Z):
        return (X_HI - X + 0.5, y, Z - Z_LO + 0.5)

    marks = {}       # filled by the overlay: pad colours, sampled from the drawing
    os.makedirs('out', exist_ok=True)
    out = v['out']
    render(w, mirrored(ortho('top')), out, title=v['title'],
           ruler=True, grid=False,
           ruler_hmap=lambda q: X_HI - q, ruler_htitle='world X',
           ruler_vmap=lambda q: Z_LO + q, ruler_vtitle='world Z',
           ruler_every=RULER_EVERY, ruler_major=RULER_EVERY,
           compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           style=Style(glow=0.2, label_size=TITLE_PX), scale=PLAN_SCALE, ruler_size=RULER_PX,
           overlay=lambda canvas, to_canvas: plan_overlay(canvas, to_canvas, pt, v, mods, towers, gates,
                                                          marks))
    add_legend(out, v, mods, marks)


CURRENT = 'stagger'          # USER (Dec 2026): the approved plan, core and offshoots


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    current = '--current' in args
    files, branches = [WM.BASE], WM.DEFAULT_BRANCHES
    d = WM.load(files, branches)
    geo = WM.Geo(d, files[0])
    rows = WM.address_rows(d, geo)
    plot_rows = [r for r in rows if r[3] is not None and 'plots' in r[3]]
    assert geo.wbox(geo.grid_box)[::2] == (W1_X0, W1_Z0), 'ward 1 grid moved in the ward file'
    check_ward1(plot_rows)

    world = WPT.world_line(geo.w)     # seed and gate position, from the ward file's world block
    for k, v in VARIANTS.items():
        if current and k != CURRENT:
            continue
        site_plan(dict(v, notes=[world] + v['notes']), rows, geo)
    if current:
        return

    # low-detail iso of the clean-rectangle plan's pads and walls, from outside the gate (north-west)
    wi, (X_LO, X_HI, Z_LO, Z_HI), mods, towers, gates = build(VARIANTS['rect'], ISO_CURTAIN_H, ISO_TOWER_H,
                                                              rows, geo)

    def pt(X, y, Z):
        return (X_HI - X + 0.5, y, Z - Z_LO + 0.5)
    labs = [L(t, pt(*p), side=s) for t, p, s in iso_labels(towers)]
    render(wi, mirrored(iso('front-right')), 'out/wards_site_plan_iso.png',
           title='Järngård wards 1 to 4 (proposal): pads and walls from outside the gate',
           note='Low detail: plot pads coloured as in the site plan, walls and towers as blocks. '
                'Seen from the north-west, outside ward 1\'s gate.\n' + world,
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
    """World box -> its chunk id as the user writes it, e.g. '167,-13' or '170,-9..-11'."""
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


def plan_overlay(canvas, to_canvas, pt, v, mods, towers, gates, marks):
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
    for text, (X, Z) in v['tags']:
        text_chip(d, px(X, Z, TOWER_H), [text], fw, TAG_BOX, TAG_INK, ID_PAD, ID_PAD)
    if v.get('outside_tag'):
        text, (X, Z) = v['outside_tag']
        text_chip(d, px(X, Z, TOWER_H), [text], fw, OUTSIDE_TAG_BOX, TAG_INK, ID_PAD, ID_PAD)
    for k, gb in list(gates.items()) + [('main', towers['gatehouse'])]:
        text_chip(d, mid(gb, TOWER_H), [v['gates'][k][0]], fw, TAG_BOX, TAG_INK, ID_PAD, ID_PAD)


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


def legend_blocks(v, mods):
    """[(header, [(id text, name, note, swatch key, changed)])] in reading order."""
    blocks = []
    for ward, head in v.get('heads', WARD_HEADS):
        ms = sorted((m for m in mods if m[0] == ward), key=lambda m: (m[2][2], m[2][0]))
        rows = []
        for _, name, wb, _, note in ms:
            name = 'Freed' if note == 'freed' else LEGEND_NAME.get(name, name)
            rows.append((chunk_id(wb), name, note, wb, ward == 1 and bool(note)))
        blocks.append((head, rows))
    blocks.append(('GATES', [(code, text, '', k, False) for k, (code, text, _) in v['gates'].items()]))
    return blocks


def add_legend(path, v, mods, marks):
    """Append the legend panel below the plan: one line per building, ward by ward."""
    plan = Image.open(path).convert('RGB')
    W, H = plan.size
    d = ImageDraw.Draw(plan)
    blocks = legend_blocks(v, mods)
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
    kinds = {k: ', '.join(c for c, _, g in v['gates'].values() if g and g[0] == k) for k in ('wall', 'tower')}
    kinds['eg'], kinds['eg_z'] = v.get('range_eg', RANGE_EG)
    notes = [ln for t in v['notes'] + [f.format(**kinds) for f in FOOTNOTES]
             for ln in wrap(d, '• ' + t, fn, W - 2 * m)]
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
