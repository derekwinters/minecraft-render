"""Castle v3: the whole castle front, faithful to the in-game build.

Every dimension is registered with its source through C(...):
  USER     - the user stated it
  COUNT    - counted from the user's screenshots
  ESTIMATE - unknown; rendered in out/v3_sources.png so the user can correct it

Height reference (COUNT, user-confirmed): the user counts rows from 1, where row 1
is the first block above the walkway (world Y 63). Scene y = user row - 1; the
walkway top is scene y = 0. World Y = scene y + 63.

Coordinates otherwise as in CLAUDE.md (x right, y up, z into the castle, z = 0
main front face). Ranges inclusive.

    python -m blockrender scenes/dwarven_castle/castle_v3.py      # variant A and B
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import World, render, iso, ortho, L, Style, chamfered, ring  # noqa: E402
from blockrender.render import font, BG, INK, LOW_SUN  # noqa: E402
import entrance as E  # noqa: E402

SOURCES = []   # (name, value, source, note)


def C(name, value, source, note=''):
    assert source in ('USER', 'COUNT', 'ESTIMATE'), source
    SOURCES.append((name, value, source, note))
    return value


def row(y):
    """User's 1-based row for scene y."""
    return y + 1


WORLD_Y0 = C('WORLD_Y0', 63, 'COUNT', 'walkway top = world Y 63 = scene y 0 (user-confirmed)')

# ---------------------------------------------------------------- materials
WALL = 'deepslate_bricks'
CRACKED = C('CRACKED', 0.12, 'ESTIMATE', 'cracked brick share (palette B)')
FRAME = 'polished_tuff'                                   # USER (frame built in polished tuff)
BRACKET = 'deepslate_brick_stairs'                        # USER: upside-down brackets
CORNICE = 'deepslate_brick_stairs'                        # USER: crown overhang from before
BASE = C('BASE', 'cobbled_deepslate', 'ESTIMATE', 'tower base rows y 0..1, as in v2')
GLOW = 'shroomlight'                                      # USER intent
BARS = 'iron_bars'                                        # USER intent
METAL = 'gold_block'                                      # USER: gold tops
ROOF_FIELD = ('polished_granite', 'polished_deepslate')   # round 5 roofs
ROOF_BORDER = 'polished_deepslate'
OUTSIDE_FLOOR = 'deepslate_tiles'                         # round 5 outside

# ---------------------------------------------------------------- tower (left; right = mirror)
CENTRE_X2 = C('CENTRE_X2', 7, 'USER', 'towers mirror about the entrance centre x = 3.5')
TOWER_FACE_W = C('TOWER_FACE_W', 9, 'USER', 'front face incl. 1-wide frame columns; panel 7')
CHAMFER = C('CHAMFER', 1, 'ESTIMATE', 'corners look chamfered 1 in the screenshots')
TOWER_X0 = C('TOWER_X0', -14, 'ESTIMATE', 'left tower x -14..-4 (as v2), touching the main face')
TOWER_X = (TOWER_X0, TOWER_X0 + TOWER_FACE_W + 2 * CHAMFER - 1)
PROJECTION = C('PROJECTION', 3, 'ESTIMATE', 'tower projects in front of the main face (not countable)')
TOWER_DEPTH = C('TOWER_DEPTH', 11, 'ESTIMATE', 'tower depth (z), as v2')
TOWER_Z = (-PROJECTION, -PROJECTION + TOWER_DEPTH - 1)
PANEL_INSET = C('PANEL_INSET', 1, 'ESTIMATE', 'panels behind the frame (looks like 1)')

BASE_Y = C('BASE_Y', (0, 1), 'ESTIMATE', 'cobbled base rows 1-2')
LOWER_LEDGES = C('LOWER_LEDGES', (2, 13, 20, 27), 'COUNT', 'rows 3, 14, 21, 28 (user-confirmed)')
LOWER_BRACKETS = C('LOWER_BRACKETS', (12, 19, 26), 'USER', 'upside-down stairs under ledges')
SETBACK_Y = LOWER_LEDGES[-1]
UPPER_STEP = C('UPPER_STEP', 1, 'ESTIMATE', 'upper section stepped in per side')
UPPER_Y = (SETBACK_Y + 1, 35)
UPPER_LEDGE = C('UPPER_LEDGE', 35, 'COUNT', 'row 36, approximate')
UPPER_BRACKETS = C('UPPER_BRACKETS', (34,), 'ESTIMATE', 'bracket row seen under the top ledge')
CORNICE_Y = C('CORNICE_Y', 36, 'USER', 'crown overhang, upside-down stairs, 1 out')
PARAPET_Y = C('PARAPET_Y', 37, 'ESTIMATE', 'parapet wall row')
MERLON_Y = C('MERLON_Y', 38, 'ESTIMATE', 'merlons on alternate blocks')
PILLAR_Y = C('PILLAR_Y', (37, 40), 'ESTIMATE', 'corner pillars rows 38-41')
GOLD_Y = C('GOLD_Y', 41, 'USER', 'row 42 = user total; one gold cap per corner')
PILLAR_CELLS = C('PILLAR_CELLS', 'front/back chamfer cell', 'ESTIMATE',
                 'which of the 2 chamfer cells carries the pillar')

# windows: (y0, y1) per pair; columns at panel centre -1 and +1 (wall, wall, win, gap, win, wall, wall)
WINDOW_PAIRS = C('WINDOW_PAIRS', ((4, 7), (10, 11), (14, 17), (21, 24)), 'COUNT',
                 'ground lower + upper pair, level 2, level 3')
UPPER_WINDOW = C('UPPER_WINDOW', (28, 31), 'COUNT', 'single centred, 4 rows from the setback (approx.)')
WINDOW_SIDES = C('WINDOW_SIDES', 'front face only', 'ESTIMATE', 'side faces not visible in screenshots')
GLOW_TOP_ONLY = C('GLOW_TOP_ONLY', False, 'ESTIMATE',
                  'screenshots show glow only in the top cell; USER intent is glow behind bars')

# ---------------------------------------------------------------- main face
MAIN_X = C('MAIN_X', (-3, 10), 'ESTIMATE', 'between the towers, as v2')
MAIN_Z = C('MAIN_Z', (0, 6), 'ESTIMATE', 'wall thickness, as v2')
MAIN_BAND = C('MAIN_BAND', 13, 'COUNT', 'row 14, aligned with the tower band')
MAIN_LINE = C('MAIN_LINE', 20, 'USER', 'row 21: tuff line from the 3rd level floor')
MAIN_BRACKETS = (12, 19)                                    # USER (under the band and line)
MAIN_TOP = C('MAIN_TOP', 27, 'ESTIMATE', 'face reaches the setback line (row 28), tuff ledge on top')
MAIN_INSET = C('MAIN_INSET', 0, 'ESTIMATE', 'main face is a plain brick field, not inset')
MAIN_MERLON_Y = C('MAIN_MERLON_Y', 28, 'ESTIMATE', 'merlons on alternate blocks')
MAIN_END_PILLARS = C('MAIN_END_PILLARS', (28, 29), 'ESTIMATE', 'end pillars, gold cap at y 30')
FALL_TOP = C('FALL_TOP', 14, 'COUNT', 'lava source row 15, pours over the band')
# Variant B lava top, top-down in each 2-wide fall column (USER; reading of "row 19
# cutout stairs, source row 18" is an interpretation of the user's words):
#   row 21 (y 20) tuff line, row 20 (y 19) brackets (full width, also above the falls),
#   row 19 (y 18) cutout stairs (solid part at the outer edges), row 18 (y 17) lava source.
FALL_TOP_B = C('FALL_TOP_B', 17, 'USER', 'variant B: source row 18 (y 17), cutout stairs row 19')

GROUND_X = C('GROUND_X', (-18, 25), 'ESTIMATE', 'ground extent (context)')
GROUND_Z = C('GROUND_Z', (-11, 10), 'ESTIMATE', 'ground extent (context)')

OUT = 'out'


# ---------------------------------------------------------------- helpers
def corner_cells(x0, x1, z0, z1, c):
    return {(x0 + c, z0), (x0, z0 + c), (x1 - c, z0), (x1, z0 + c),
            (x0 + c, z1), (x0, z1 - c), (x1 - c, z1), (x1, z1 - c)}


def outward(foot, x, z):
    s = set(foot)
    return [(dx, dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, z + dz) not in s]


DIRN = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def paint_floor(w, cells, y):
    s = set(cells)
    for (x, z) in cells:
        edge = any((x + dx, z + dz) not in s for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        w.put(x, y, z, ROOF_BORDER if edge else ROOF_FIELD[(x + z) % 2])


def framed_section(w, foot, y_range, ledges, brackets, hidden=lambda x, y, z: False,
                   frame_extra=()):
    """Solid section; frame (corners + ledges) in the outer plane; panels set back."""
    x0 = min(x for x, _ in foot); x1 = max(x for x, _ in foot)
    z0 = min(z for _, z in foot); z1 = max(z for _, z in foot)
    corners = corner_cells(x0, x1, z0, z1, CHAMFER)
    for y in range(y_range[0], y_range[1] + 1):
        w.put_cells(foot, y, WALL)
    for y in range(y_range[0], y_range[1] + 1):
        for (x, z) in ring(foot):
            if hidden(x, y, z):
                continue
            if BASE_Y[0] <= y <= BASE_Y[1]:
                w.put(x, y, z, BASE)
            elif (x, z) in corners or (x, z) in frame_extra or y in ledges:
                w.put(x, y, z, FRAME)
            else:
                for dx, dz in outward(foot, x, z):
                    for k in range(PANEL_INSET):
                        w.remove(x - dx * k, y, z - dz * k)
                    if y in brackets:          # corbel in the recess, tall back on the panel
                        w.put(x, y, z, BRACKET, facing=DIRN[(-dx, -dz)], half='top')


def window(w, x, z, d, y_range):
    """Iron bars in the panel plane, shroomlight one block deeper."""
    dx, dz = d
    px, pz = x - dx * PANEL_INSET, z - dz * PANEL_INSET
    for y in range(y_range[0], y_range[1] + 1):
        w.put(px, y, pz, BARS)
        glow = GLOW if (not GLOW_TOP_ONLY or y == y_range[1]) else WALL
        w.put(px - dx, y, pz - dz, glow)


# ---------------------------------------------------------------- tower
def build_tower(w):
    x0, x1 = TOWER_X
    z0, z1 = TOWER_Z
    lower = chamfered(x0, x1, z0, z1, CHAMFER)
    s = UPPER_STEP
    upper = chamfered(x0 + s, x1 - s, z0 + s, z1 - s, CHAMFER)

    def hidden(x, y, z):                      # inner side behind the main face
        return x == x1 and MAIN_Z[0] <= z and y <= MAIN_TOP
    junction = {(x1, z) for z in range(z0 + 1, MAIN_Z[0])}
    framed_section(w, lower, (0, SETBACK_Y), LOWER_LEDGES, LOWER_BRACKETS, hidden, junction)
    framed_section(w, upper, UPPER_Y, (UPPER_LEDGE,), UPPER_BRACKETS)

    # windows, front face only (WINDOW_SIDES)
    cx = (x0 + x1) // 2
    for (y0, y1) in WINDOW_PAIRS:
        for x in (cx - 1, cx + 1):
            window(w, x, z0, (0, -1), (y0, y1))
    window(w, cx, z0 + s, (0, -1), UPPER_WINDOW)

    # crown: deck, cornice 1 out, parapet, merlons, corner pillars, gold
    edge = ring(lower)
    w.put_cells(upper, CORNICE_Y, WALL)
    for (x, z) in edge:
        f = '+z' if z == z0 else '-z' if z == z1 else '+x' if x == x0 else '-x'
        w.put(x, CORNICE_Y, z, CORNICE, facing=f, half='top')
    w.put_cells(edge, PARAPET_Y, WALL)
    pillars = {(x0 + CHAMFER, z0), (x1 - CHAMFER, z0), (x0 + CHAMFER, z1), (x1 - CHAMFER, z1)}
    for (x, z) in edge:
        if (x, z) in pillars:
            w.fill(x, PILLAR_Y[0], z, x, PILLAR_Y[1], z, WALL)
            w.put(x, GOLD_Y, z, METAL)
        elif (x + z) % 2 == 0:
            w.put(x, MERLON_Y, z, WALL)
    paint_floor(w, upper, CORNICE_Y)


def mirrored(src):
    m = World()
    flip = {'+x': '-x', '-x': '+x'}
    for (x, y, z), b in src.items():
        p = dict(b.props)
        if 'facing' in p:
            p['facing'] = flip.get(p['facing'], p['facing'])
        m.put(CENTRE_X2 - x, y, z, b.name, **p)
    return m


# ---------------------------------------------------------------- main face
def is_brick(b):
    return b is not None and b.name in (WALL, 'cracked_deepslate_bricks')


def build_main_face(w, variant):
    x0, x1 = MAIN_X
    z0, z1 = MAIN_Z
    w.fill(x0, 0, z0, x1, MAIN_TOP, z1, WALL)
    w.fill(x0, BASE_Y[0], z0, x1, BASE_Y[1], z0, BASE)
    fall_top = FALL_TOP if variant == 'A' else FALL_TOP_B
    E.build_entrance(w, fall_top=fall_top, roles={
        'wall': WALL, 'cracked': 0.0, 'structure': 'polished_deepslate',
        'foundation': OUTSIDE_FLOOR, 'path': OUTSIDE_FLOOR,
        'arch': 'tuff_bricks', 'arch_accent': 'chiseled_tuff',
        'cutout_stairs': 'deepslate_brick_stairs'},
        shoulder_facing=('-x', '+x'),        # USER: flipped, matches the screenshot
        cutout=True)
    # tuff lines and brackets in the face plane (only over plain brick)
    for x in range(x0, x1 + 1):
        for y in (MAIN_BAND, MAIN_LINE, MAIN_TOP):
            if is_brick(w.get(x, y, z0)):
                w.put(x, y, z0, FRAME)
        for y in MAIN_BRACKETS:
            if is_brick(w.get(x, y, z0)):
                w.put(x, y, z0, BRACKET, facing='+z', half='top')
    # top: wall-walk behind the y 27 ledge, merlons, gold-capped end pillars
    walk = [(x, z) for x in range(x0, x1 + 1) for z in range(z0 + 1, z1 + 1)]
    paint_floor(w, walk, MAIN_TOP)
    for x in range(x0, x1 + 1):
        if x in (x0, x1):
            w.fill(x, MAIN_END_PILLARS[0], z0, x, MAIN_END_PILLARS[1], z0, WALL)
            w.put(x, MAIN_END_PILLARS[1] + 1, z0, METAL)
        elif (x - x0) % 2 == 0:
            w.put(x, MAIN_MERLON_Y, z0, WALL)


def build(variant='A'):
    w = World()
    w.fill(GROUND_X[0], -1, GROUND_Z[0], GROUND_X[1], -1, GROUND_Z[1], 'grass_block')
    build_main_face(w, variant)
    t = World()
    build_tower(t)
    for part in (t, mirrored(t)):
        for (x, y, z), b in part.items():
            w.put(x, y, z, b.name, **b.props)
    w.replace(WALL, 'cracked_deepslate_bricks', CRACKED, seed=31)
    return w


# ---------------------------------------------------------------- sources legend
def sources_panel(path):
    est = [s for s in SOURCES if s[2] == 'ESTIMATE']
    fh, fb, fr = font(34), font(22), font(21, bold=False)
    W = 1900
    row_h = 40
    H = 170 + row_h * (len(est) + 1) + 90
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((40, 30), 'Castle v3: values to confirm (ESTIMATE)', font=fh, fill=INK)
    n = {k: sum(1 for s in SOURCES if s[2] == k) for k in ('USER', 'COUNT', 'ESTIMATE')}
    d.text((40, 82), f"{n['USER']} USER (stated by you),  {n['COUNT']} COUNT (counted from "
                     f"screenshots),  {n['ESTIMATE']} ESTIMATE (listed below).  "
                     'Rows are your 1-based rows; scene y = row - 1; world Y = y + 63.',
           font=fr, fill=(70, 70, 78))
    cols = (40, 360, 760)
    y = 140
    d.rounded_rectangle([28, y - 8, W - 28, y + row_h - 8], 8, fill=(255, 255, 255))
    for c, t in zip(cols, ('Constant', 'Value', 'What it is')):
        d.text((c, y), t, font=fb, fill=INK)
    y += row_h
    for i, (name, val, _, note) in enumerate(est):
        if i % 2 == 0:
            d.rectangle([28, y - 8, W - 28, y + row_h - 8], fill=(228, 224, 216))
        d.text((cols[0], y), name, font=fb, fill=INK)
        d.text((cols[1], y), str(val), font=fr, fill=INK)
        d.text((cols[2], y), note, font=fr, fill=(60, 60, 68))
        y += row_h
    d.text((40, y + 20), 'Edit these in scenes/dwarven_castle/castle_v3.py (constants registered with C(..., '
                         "'ESTIMATE', ...)) and re-run python -m blockrender scenes/dwarven_castle/castle_v3.py",
           font=fr, fill=(90, 90, 98))
    im.save(path)
    print(f'wrote {path}  {im.width}x{im.height}')


if __name__ == '__main__':
    st = Style(ao=0.38)
    x0, x1 = TOWER_X
    z0 = TOWER_Z[0]
    cx = (x0 + x1) / 2 + 0.5
    vfmt = lambda v: f'{row(v)} | Y {v + WORLD_Y0}'  # noqa: E731
    for variant in ('A', 'B'):
        w = build(variant)
        stem = 'v3' if variant == 'A' else 'v3B'
        ft = FALL_TOP if variant == 'A' else FALL_TOP_B
        if variant == 'A':
            render(w, iso('front-left'), f'{OUT}/{stem}_iso.png', style=st, min_long_side=2200,
                   title='Castle v3 (A): front-left, ledge rows are your 1-based rows',
                   note='Tags: USER / COUNT / ESTIMATE in scenes/dwarven_castle/castle_v3.py; '
                        'estimates listed in v3_sources.png.',
                   labels=[
                       L(f'Gold caps, row {row(GOLD_Y)}', (x0 + 1.5, GOLD_Y + 1, z0 + 0.5), side='left'),
                       L(f'Crown overhang, row {row(CORNICE_Y)}', (x0 + 0.5, CORNICE_Y + 0.5, z0 + 2), side='left'),
                       L(f'Top ledge, row {row(UPPER_LEDGE)}', (cx - 2, UPPER_LEDGE + 0.5, z0 + 1), side='left'),
                       L(f'Setback ledge, row {row(SETBACK_Y)}', (x0 + 0.5, SETBACK_Y + 0.5, z0 + 3), side='left'),
                       L(f'Third-floor ledge, row {row(20)}', (x0 + 0.5, 20.5, z0 + 3), side='left'),
                       L(f'Main band, row {row(13)}', (x0 + 0.5, 13.5, z0 + 3), side='left'),
                       L('Paired windows: shroomlight behind iron bars', (cx - 1, 15.5, z0 + 1), side='left'),
                       L(f'Bottom ledge, row {row(2)}', (x0 + 0.5, 2.5, z0 + 3), side='left'),
                       L(f'Main face top ledge, row {row(MAIN_TOP)}', (6.5, MAIN_TOP + 0.5, 0), side='right'),
                       L(f'Main face tuff line, row {row(MAIN_LINE)}', (6.5, MAIN_LINE + 0.5, 0), side='right'),
                       L(f'Brackets, rows {row(19)} and {row(12)}', (5.5, 19.5, 0), side='right'),
                       L(f'Lavafall source, row {row(ft)}', (9, ft + 0.5, 0), side='right'),
                       L(f'Main band, row {row(MAIN_BAND)}', (6.5, MAIN_BAND + 0.5, 0), side='right'),
                       L('Entrance', (3.5, 6, 2), side='right'),
                   ])
            render(w, iso('front-right'), f'{OUT}/{stem}_iso_right.png', style=st,
                   min_long_side=2200, title='Castle v3 (A): front-right')
        else:
            render(w, iso('front-left'), f'{OUT}/{stem}_iso.png', style=st, min_long_side=2200,
                   title='Castle v3 (B): lavafalls start under the row 21 tuff line',
                   labels=[
                       L(f'Tuff line, row {row(MAIN_LINE)}', (6.5, MAIN_LINE + 0.5, 0), side='right'),
                       L(f'Brackets, row {row(MAIN_BRACKETS[1])} (also over the falls)',
                         (9.5, MAIN_BRACKETS[1] + 0.5, 0), side='right'),
                       L(f'Cutout stairs, row {row(FALL_TOP_B + 1)}', (9, FALL_TOP_B + 1.6, 0), side='right'),
                       L(f'Lava source, row {row(FALL_TOP_B)}', (9, FALL_TOP_B + 0.5, -0.5), side='right'),
                   ])
            # straight-on the notch is backed by the same bricks and vanishes, so look
            # slightly up from the front-left with raking light
            render(w, iso('front-left', yaw=18, pitch=-14, tones=LOW_SUN),
                   f'{OUT}/{stem}_fall_top.png', scale=110,
                   style=Style(ao=0.6, ao_width=0.5, glow=0.35),
                   clip={'x': (-4, 1), 'y': (14, 22), 'z': (-2, 3)},
                   title='Castle v3 (B): left lavafall top, front (slightly from below-left)',
                   note=f'Rows {row(MAIN_LINE)} tuff line, {row(MAIN_BRACKETS[1])} brackets, '
                        f'{row(FALL_TOP_B + 1)} cutout stairs, {row(FALL_TOP_B)} lava source.')
        render(w, ortho('front'), f'{OUT}/{stem}_elevation.png', ruler=True, grid=True, scale=30,
               style=Style(ao=0.45, glow=0.3), ruler_vfmt=vfmt, ruler_vtitle='row | world Y',
               title=f'Castle v3 ({variant}): front elevation, your rows and world Y on the left')
    sources_panel(f'{OUT}/v3_sources.png')
