"""Greymantle path: an evolving path (3 wide; 5 wide as an option), shown in its three stages on one showcase
layout (the same waypoints every stage, so an upgrade is a block swap).

The showcase: the castle gate (4 wide) and the 4-wide staircase down the hill in front of
it, the landing at the stairs' foot where the path narrows to 3, a straight run, a 4-way
crossing, a 45-degree bend, a smooth 90-degree curve (two 45-degree bends), a climb over
a mound and back down, a T junction and the head of a 3-wide bridge over a river.

Renders (out/):
  path_<stage>_iso.png, path_<stage>_plan.png   the showcase, per stage
  path_compare.png                              the three stages side by side
  path_landing_stages.png                       the landing in each stage
  path_slope_stages.png                         the climb, cut along the centre, per stage
  path_paved_alternatives.png                   stage 2 in cobblestone, mossy mix, gravel
  path_edging_compare.png                       stage 3 edging options (path_kit.EDGINGS)
  path_curve_layout.png                         how the curves are laid (plan, by rule)
  path_finished_landing.png                     close-ups of the finished stage
  path_finished_crossing.png
  path_finished_tee.png
  path_finished_options.png                     stage 3 edging A, B or G, 3 or 5 wide
  path_finished_landing_5wide.png               the landing for a 5-wide path
  path_finished_taper_5wide.png                 a 5-wide path narrowing to a 3-wide bridge
  path_finished_matched_iso.png                 the showcase with edging G (bridge-matched)
Sheet tiles go to out/_path/ (scratch, not renders). The kit (rules, stages) is
path_kit.py; README.md explains it for building in game.

Sources: USER = stated by Derek; ESTIMATE = a proposal of this design. The showcase
layout (where the crossing, the mound and the bridge are) is a demonstration, not a site.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import path_kit as K                                      # noqa: E402
import post_grid as G                                     # noqa: E402  (via path_kit)
from PIL import Image, ImageDraw                          # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import font                       # noqa: E402

OUT = 'out'
TILES = 'out/_path'

# ------------------------------------------------------------------ the gate end
GATE_W = 4            # USER: "the castle gate is 4 blocks wide"
STAIR_W = 4           # USER: "a 4 wide staircase going down the hill in front of the gate"
GATE_X0 = 0           # layout: the gate and stairs fill x 0..3
STAIR_RISE = 6        # ESTIMATE: the hill is 6 blocks high, one stair per block
GATE_H = 5            # ESTIMATE: the gate opening is 5 high (only drawn as a stub)
LANDING_MARGIN = 1    # ESTIMATE: the landing is 1 block wider each side than the wider of
                      # the stairs and the path: 6 across for a 3-wide path (centred on
                      # the 4-wide stairs), 7 across for 5 wide (centred on the path)
LANDING_D = 5         # ESTIMATE: landing 5 deep (odd, so a side exit could be centred)
EXIT_SIDE = +1        # ESTIMATE: the path's centreline is the stairs' centre rounded half a
                      # block toward the side the path turns to first (+x): x 2. 3 wide it
                      # leaves flush with the stairs' +x three columns (x 1..3), the
                      # left-over column (x 0) ending in a light post; 5 wide it covers all
                      # four stair columns plus x 4 (4 to 3 or 5 cannot be symmetric).
BRIDGE_W = 3          # USER: the bridges are 3 wide
TAPER_LEN = 2         # ESTIMATE: a path wider than the bridge narrows to 3 for its last 2
                      # blocks: one block off each side, a single step (5 to 3 is symmetric)

# ------------------------------------------------------------------ the showcase layout
LANDING_Z1 = 27                                  # landing's back row (stairs start at 28)
LANDING_Z0 = LANDING_Z1 - LANDING_D + 1          # 23
STAIR_Z0 = LANDING_Z1 + 1                        # 28: the bottom stair
PATH_X = GATE_X0 + (STAIR_W - 1 + (EXIT_SIDE > 0)) // 2   # centreline x = 2
CROSS = (PATH_X, 16)       # ESTIMATE (layout): the 4-way crossing (z 16, so the run from
                           # the landing crosses the post line z = 10 clear of its posts)
CURVE_IN = (PATH_X, 4)     # ESTIMATE (layout): start of the 90-degree curve (heading -z)
CURVE_OUT = (8, -2)        # ESTIMATE (layout): end of it (heading +x): a 6-step 45 run
RUN_Z = CURVE_OUT[1]       # the east run's centreline z
TEE = (32, RUN_Z)          # ESTIMATE (layout): the T junction, branch going +z
TEE_END = 9                # ESTIMATE (layout): the T branch runs to z 9
WEST_END = -12             # ESTIMATE (layout): the crossing's west branch runs to x -12
BEND = (12, 16)            # ESTIMATE (layout): the east branch's 45-degree bend
BEND_END = (18, 22)        # ESTIMATE (layout): the east branch's diagonal ends here
MOUND_X = (14, 25)         # ESTIMATE (layout): a terraced mound the east run climbs over
MOUND_Z = (-10, 6)
MOUND_H = 3                # ESTIMATE: 3 blocks high, one block up every 2 along
SLOPE_RUN = 2              # ESTIMATE (rule): at most 1 up per 2 along the path
RIVER_X = (42, 47)         # ESTIMATE (layout): the river under the bridge
RIVER_BED = -4             # ESTIMATE: river bed walking level (water y -4..-3)
BRIDGE_X = (41, 48)        # ESTIMATE (layout): the bridge stub, bank to bank
PATH_END_X = BRIDGE_X[0] - 1   # the path runs to the bridge's first deck block

HILL_X1 = 16           # ESTIMATE (layout): the castle hill's east edge (it falls 1 per block
                       # east of here)
EXTENT_X = (-15, 51)       # view only: the ground laid round the showcase
EXTENT_Z = (-12, 40)

# ------------------------------------------------------------------ view
LABEL_SIZE = 26            # view only: label font px
TILE_SCALE = 22            # view only: px per block in sheet tiles
SHOW_YAW = 30              # view only: the showcase isos turn toward the front, so a
                           # 45-degree run does not line up with the view
SECTION_SCALE = 56         # view only: px per block, the slope sections
SHEET_W = 3600             # view only: sheets are scaled down to this width
BG = (236, 233, 226)
STAGE_NAMES = ['dirt', 'paved', 'finished']


def st():
    return Style(label_size=LABEL_SIZE, label_gap=12)


# ================================================================== terrain
def _terrace(v, lo, hi):
    """Terrace level across [lo, hi]: 1 at the ends, +1 every SLOPE_RUN blocks inwards."""
    if v < lo or v > hi:
        return 0
    return min((v - lo) // SLOPE_RUN + 1, (hi - v) // SLOPE_RUN + 1)


def height(x, z):
    """Walking level (top of the ground) of every column of the showcase."""
    if RIVER_X[0] <= x <= RIVER_X[1]:
        return RIVER_BED
    if z >= STAIR_Z0 and x <= HILL_X1:           # the castle hill, one up per block,
        return max(0, min(z - STAIR_Z0 + 1, STAIR_RISE, HILL_X1 - x + 1))  # and down east
    return min(MOUND_H, _terrace(x, *MOUND_X), _terrace(z, *MOUND_Z))


def stair_cells():
    return {(x, z) for x in range(GATE_X0, GATE_X0 + STAIR_W)
            for z in range(STAIR_Z0, STAIR_Z0 + STAIR_RISE)}


def bridge_cells():
    bh = BRIDGE_W // 2
    return {(x, z) for x in range(BRIDGE_X[0], BRIDGE_X[1] + 1)
            for z in range(RUN_Z - bh - 1, RUN_Z + bh + 2)}


def landing_w(width=K.WIDTH):
    return max(STAIR_W, width) + 2 * LANDING_MARGIN


def pad_box(width=K.WIDTH):
    """The landing pad (x0, x1, z0, z1): centred on the stairs when the path is narrower
    than them, on the path when it is wider."""
    lw = landing_w(width)
    if width > STAIR_W:
        x0 = PATH_X - width // 2 - LANDING_MARGIN
    else:
        x0 = GATE_X0 - (lw - STAIR_W) // 2
    return (x0, x0 + lw - 1, LANDING_Z0, LANDING_Z1)


# ================================================================== layout
def layout(width=K.WIDTH):
    taper = TAPER_LEN if width > BRIDGE_W else 0
    main = K.Path('main', [(PATH_X, LANDING_Z0 - 1), CURVE_IN, CURVE_OUT, (PATH_END_X, RUN_Z)],
                  open_end=False, width=width, narrow_end=taper, narrow_width=BRIDGE_W)
    west = K.Path('west', [CROSS, (WEST_END, CROSS[1])], width=width)
    east = K.Path('east', [CROSS, BEND, BEND_END], width=width)
    north = K.Path('tee', [TEE, (TEE[0], TEE_END)], width=width)
    # the landing's two posts flank the exit, just in front of the pad: 3 wide, one in
    # line with the left-over stair column and one on the pad's far edge; 5 wide, one in
    # line with each of the pad's outer columns
    h = width // 2
    pad_posts = (PATH_X - h - 1, LANDING_Z0 - 1), (PATH_X + h + 1, LANDING_Z0 - 1)
    return K.Layout(paths=[main, west, east, north],
                    junctions={CROSS: 'cross', TEE: 'tee'}, tee_branch={TEE: (0, 1)},
                    pad=pad_box(width), pad_posts=pad_posts,
                    fixed=stair_cells() | bridge_cells(), width=width)


# ================================================================== fixed parts
def gate_and_stairs(w):
    """The existing 4-wide stairs up the hill and a stub of the gate (stone bricks on a
    cobblestone footing): the same in every stage."""
    for x, z in stair_cells():
        k = z - STAIR_Z0
        if k > 0:
            w.fill(x, -2, z, x, k - 1, z, 'cobblestone')
        w.put(x, k, z, 'stone_brick_stairs', facing='+z', half='bottom')
    top = STAIR_RISE
    zp = STAIR_Z0 + STAIR_RISE                   # the gate platform, 2 deep
    w.fill(GATE_X0 - 1, top - 1, zp, GATE_X0 + GATE_W, top - 1, zp + 1, 'stone_bricks')
    zw0, zw1 = zp + 2, zp + 4                    # the wall stub, 3 thick
    x0, x1 = GATE_X0 - 5, GATE_X0 + GATE_W + 4
    wall_top = top + GATE_H + 3
    w.fill(x0, top - 1, zw0, x1, top, zw1, 'cobblestone')
    w.fill(x0, top + 1, zw0, x1, wall_top - 1, zw1, 'stone_bricks')
    for x in range(x0, x1 + 1, 2):
        w.put(x, wall_top, zw0, 'stone_bricks')
    w.clear(GATE_X0, top, zw0, GATE_X0 + GATE_W - 1, top + GATE_H - 1, zw1)
    w.fill(GATE_X0, top - 1, zw0, GATE_X0 + GATE_W - 1, top - 1, zw1, 'stone_bricks')
    w.fill(GATE_X0 - 1, top + GATE_H, zw0 - 1, GATE_X0 + GATE_W, top + GATE_H, zw0 - 1,
           'polished_andesite')
    w.replace('stone_bricks', 'cracked_stone_bricks', 0.06, seed=3)


def river_and_bridge(w):
    """Water in the river and a 3-wide stone bridge deck with low parapets (the path's
    width carried straight over; a stub of whichever bridge design is chosen)."""
    for x in range(RIVER_X[0], RIVER_X[1] + 1):
        for z in range(EXTENT_Z[0], EXTENT_Z[1] + 1):
            w.fill(x, RIVER_BED, z, x, RIVER_BED + 1, z, 'water')
    zs = (RUN_Z - BRIDGE_W // 2 - 1, RUN_Z + BRIDGE_W // 2 + 1)
    for x in range(BRIDGE_X[0], BRIDGE_X[1] + 1):
        w.fill(x, -1, zs[0], x, -1, zs[1], 'stone_bricks')
        for z in zs:
            w.put(x, 0, z, 'stone_brick_wall')
    for x in (BRIDGE_X[0], BRIDGE_X[1]):         # abutments down to the bed
        w.fill(x, RIVER_BED - 1, zs[0], x, -2, zs[1], 'cobblestone')
    w.fill(RIVER_X[0] + 2, RIVER_BED - 1, zs[0], RIVER_X[0] + 3, -2, zs[1], 'stone_bricks')


# ================================================================== world
def build(stage, roles=None, lay=None, edging=None, width=K.WIDTH):
    lay = lay or layout(width)
    w = World()
    skip = stair_cells()
    K.ground(w, EXTENT_X[0], EXTENT_X[1], EXTENT_Z[0], EXTENT_Z[1], height, skip=skip)
    gate_and_stairs(w)
    river_and_bridge(w)
    info = K.build(w, lay, stage, height, roles=roles, edging=edging)
    return w, lay, info


def P(x, z, dy=0.0, y=None):
    """A label point on top of cell (x, z)."""
    return (x + 0.5, (height(x, z) if y is None else y) + dy, z + 0.5)


# ================================================================== labels
def showcase_labels(stage, lay, info):
    tz = TEE[1]
    labs = [
        L(f'Castle gate, {GATE_W} wide (stub)', (GATE_X0 + 2, STAIR_RISE + GATE_H, STAIR_Z0 + STAIR_RISE + 2), 'left'),
        L(f'Existing {STAIR_W}-wide stairs down the hill', P(GATE_X0 + 1, STAIR_Z0 + 3, 0.5, y=3), 'left'),
        L(f'Landing {landing_w()} x {LANDING_D}: {STAIR_W} wide in, {K.WIDTH} wide out', P(GATE_X0 + 1, LANDING_Z0 + 2), 'left'),
        L('4-way crossing', P(CROSS[0] - 1, CROSS[1]), 'left'),
        L('Branch: straight run', P(WEST_END + 2, CROSS[1] + 1), 'left'),
        L('45° bend', P(BEND[0], BEND[1]), 'left'),
        L('Smooth 90° curve: two 45° bends', P(CURVE_IN[0] + 3, CURVE_IN[1] - 3), 'left'),
        L(f'Climb over a mound: 1 up per {SLOPE_RUN} along', P(15, RUN_Z), 'right'),
        L('Down the other side', P(23, RUN_Z), 'right'),
        L('T junction', P(TEE[0], tz + 1), 'right'),
        L('3-wide bridge (stub)', (BRIDGE_X[0] + 4.5, 0.5, RUN_Z + 0.5), 'right'),
    ]
    if stage == 'finished':
        line = [c for c in info['posts'] if c[0] == 20 and c[1] < RUN_Z] or sorted(info['posts'])
        labs.append(L(f'Light posts on lines x or z = ..0 (here x = {line[0][0]})', P(*line[0], K.POST_H + 0.5), 'right'))
        labs.append(L('Curb: deepslate brick slabs', P(-2, CROSS[1] - 2, 0.4), 'left'))
    return labs


# ================================================================== sheets
def tile(w, cam, path, title, clip=None, labels=None, ruler=False, grid=False, scale=TILE_SCALE,
         note=None):
    os.makedirs(TILES, exist_ok=True)
    render(w, cam, path, title=title, scale=scale, style=st(), clip=clip, labels=labels or [],
           ruler=ruler, grid=grid, note=note)
    return path


def sheet(rows, out, title, note):
    """rows: [[path, ...], ...] -> one image, every tile in a row scaled to its height."""
    ims = [[Image.open(p).convert('RGB') for p in r] for r in rows]
    h = max(i.height for r in ims for i in r)
    ims = [[i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in r] for r in ims]
    lines = note.split('\n')
    gap, head = 24, 100 + 40 * len(lines)
    W = max(sum(i.width for i in r) + gap * (len(r) - 1) for r in ims)
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    W = int(max([W, probe.textlength(title, font=font(46)) + 60]
                + [probe.textlength(t, font=font(28, bold=False)) + 60 for t in lines]))
    S = Image.new('RGB', (W, head + len(ims) * (h + gap)), BG)
    d = ImageDraw.Draw(S)
    d.text((30, 20), title, fill=(30, 30, 30), font=font(46))
    for k, t in enumerate(lines):
        d.text((30, 80 + 40 * k), t, fill=(70, 70, 70), font=font(28, bold=False))
    y = head
    for r in ims:
        x = (W - sum(i.width for i in r) - gap * (len(r) - 1)) // 2
        for i in r:
            S.paste(i, (x, y))
            x += i.width + gap
        y += h + gap
    if S.width > SHEET_W:
        S = S.resize((SHEET_W, round(S.height * SHEET_W / S.width)), Image.LANCZOS)
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')


# ================================================================== views
LANDING_CLIP = {'x': (GATE_X0 - 6, GATE_X0 + STAIR_W + 5), 'z': (LANDING_Z0 - 7, None)}
CROSS_CLIP = {'x': (CROSS[0] - 7, CROSS[0] + 7), 'z': (CROSS[1] - 6, CROSS[1] + 6)}
TEE_CLIP = {'x': (TEE[0] - 7, TEE[0] + 7), 'z': (TEE[1] - 5, TEE[1] + 7)}
SLOPE_CLIP = {'x': (MOUND_X[0] - 4, MOUND_X[1] + 4), 'z': (RUN_Z, RUN_Z)}


def stage_views(stage):
    w, lay, info = build(stage)
    R = K.STAGES[stage]
    render(w, iso('front-left', yaw=SHOW_YAW), f'{OUT}/path_{stage}_iso.png', labels=showcase_labels(stage, lay, info),
           title=f'Greymantle path, {R["title"]}', min_long_side=2400, style=st(),
           note='Showcase layout (a demonstration, not a site). Every stage is laid on the same cells.')
    render(w, ortho('top'), f'{OUT}/path_{stage}_plan.png', ruler=True, grid=True, min_long_side=2600,
           title=f'Plan, {R["title"]}', style=st(),
           note=f'One square = one block. The castle gate at the top; the path is {K.WIDTH} wide everywhere.')
    return w, lay, info


def compare(worlds):
    rows = [[tile(worlds[s], iso('front-left', yaw=SHOW_YAW), f'{TILES}/cmp_{s}.png', K.STAGES[s]['title'])
             for s in STAGE_NAMES]]
    sheet(rows, f'{OUT}/path_compare.png', 'Greymantle path: the three stages',
          'Same waypoints, same cells: stage 2 swaps the surface; stage 3 swaps it again and adds the curbs and light posts')


def landing_views(worlds, infos):
    rows = [[tile(worlds[s], iso('front-left', yaw=35), f'{TILES}/landing_{s}.png', K.STAGES[s]['title'],
                  clip=LANDING_CLIP) for s in STAGE_NAMES]]
    sheet(rows, f'{OUT}/path_landing_stages.png', f'The landing: {STAIR_W}-wide stairs to the {K.WIDTH}-wide path',
          f'A {landing_w()} x {LANDING_D} pad; the path leaves flush with three of the four stair columns; in stage 3 a post stands in line with the fourth')
    w = worlds['finished']
    x0, x1 = PATH_X - K.HALF, PATH_X + K.HALF
    labs = [
        L(f'Existing stairs, {STAIR_W} wide', P(GATE_X0 + 2, STAIR_Z0 + 2, 0.5, y=2), 'left'),
        L(f'Landing pad {landing_w()} x {LANDING_D}: stone mix, polished andesite border', P(GATE_X0 - 1, LANDING_Z0 + 2), 'left'),
        L('Chiseled centre pair, on the stairs\' axis', P(GATE_X0 + 1, LANDING_Z0 + 2), 'left'),
        L(f'Path {K.WIDTH} wide, flush with stair columns x {x0}..{x1}', P(PATH_X, LANDING_Z0 - 4), 'right'),
        L('Post in line with the left-over stair column', P(x0 - 1, LANDING_Z0 - 1, K.POST_H + 0.5), 'left'),
        L('Post on the pad\'s far edge', P(x1 + 1, LANDING_Z0 - 1, K.POST_H + 0.5), 'right'),
        L('Deepslate brick slab curb round the pad', P(GATE_X0 + STAIR_W + 1, LANDING_Z0 + 2, 0.4), 'right'),
        L('Mixed surface: half stone bricks, cracked, mossy, cobble, andesite', P(PATH_X, LANDING_Z0 - 6), 'right'),
    ]
    render(w, iso('front-left', yaw=35), f'{OUT}/path_finished_landing.png', clip=LANDING_CLIP, labels=labs,
           title=f'The landing, finished: {STAIR_W} wide down to {K.WIDTH} wide', style=st(), min_long_side=2000,
           note='4 to 3 cannot be symmetric: the path keeps to the side it turns to first, and the post masks the odd column')


def junction_views(worlds):
    w = worlds['finished']
    cx, cz = CROSS
    labs = [
        L('Chiseled stone bricks at the crossing centre', P(cx, cz), 'right'),
        L('Corner posts on all four outer corners', P(cx - 2, cz + 2, K.POST_H + 0.5), 'left'),
        L('Curbs stop at the corners; the 3 x 3 centre stays open', P(cx + 2, cz + 2, 0.4), 'right'),
    ]
    render(w, iso('front-left', yaw=30, pitch=50), f'{OUT}/path_finished_crossing.png', clip=CROSS_CLIP, labels=labs,
           title='4-way crossing, finished', style=st(), min_long_side=2000,
           note='The four paths meet on a 3 x 3 square; nothing is added at stages 1 and 2')
    tx, tz = TEE
    labs = [
        L('Posts on the two corners of the branch mouth', P(tx - 2, tz + 2, K.POST_H + 0.5), 'left'),
        L('A third post on the far curb, facing the branch', P(tx, tz - 2, K.POST_H + 0.5), 'right'),
        L('Chiseled stone bricks at the junction centre', P(tx, tz), 'right'),
        L('Branch', P(tx, tz + 5), 'right'),
    ]
    render(w, iso('front-left', yaw=30, pitch=50), f'{OUT}/path_finished_tee.png', clip=TEE_CLIP, labels=labs,
           title='T junction, finished', style=st(), min_long_side=2000)


def slope_views(worlds):
    notes = {'dirt': 'whole-block steps (one jump each); dirt path has no slab',
             'paved': 'a cobblestone slab on the low cell of each step: a half step, no jump',
             'finished': 'a stair on the low cell, matching the block it stands in for'}
    rows = [[tile(worlds[s], ortho('front'), f'{TILES}/slope_{s}.png', f'{K.STAGES[s]["title"]}: {notes[s]}',
                  clip=SLOPE_CLIP, ruler=True, scale=SECTION_SCALE)] for s in STAGE_NAMES]
    sheet(rows, f'{OUT}/path_slope_stages.png', 'Climbing: the mound cut along the path\'s centre line',
          f'At most 1 block up per {SLOPE_RUN} blocks along, on straight runs only: every step is a riser cell then a flat cell')


def paved_alternatives():
    rows = [[]]
    for key, roles in K.PAVED_ALTERNATIVES.items():
        w, _, _ = build('paved', roles=roles)
        rows[0].append(tile(w, iso('front-left'), f'{TILES}/paved_{key}.png', roles['title'], clip=CROSS_CLIP))
    sheet(rows, f'{OUT}/path_paved_alternatives.png', 'Stage 2 options on the same cells',
          'Cobblestone, a mossy cobblestone mix (about a third mossy), or gravel.\nGravel falls: it needs the dirt under it, and cobblestone slabs for the half steps.')


EDGE_CLIP = {'x': (-3, 12), 'z': (-4, 18)}   # view only: the curve, the straight and the
                                             # crossing behind it
EDGE_YAW = 25                                # view only
EDGE_SCALE = 32                              # view only: px per block, edging tiles


def edging_compare():
    tiles = []
    for key, E in K.EDGINGS.items():
        w, lay, info = build('finished', edging=key)
        tiles.append(tile(w, iso('front-left', yaw=EDGE_YAW), f'{TILES}/edging_{key}.png',
                          f'{E["letter"]}. {E["title"]}', clip=EDGE_CLIP, note=E['blocks'], scale=EDGE_SCALE))
    rows = [tiles[:4], tiles[4:]]
    sheet(rows, f'{OUT}/path_edging_compare.png', 'Stage 3 edging options on the same stretch',
          f'A straight, a 4-way crossing and the 45° curve. The path is {K.WIDTH} wide in every option; the lantern posts are the same in 0 to F (G keeps only the 10-line posts, the bridge\'s gatepost).\n'
          "Choose one with build(..., edging='<name>') in path_kit.py: " + ', '.join(f"{E['letter']} '{k}'" for k, E in K.EDGINGS.items()) + '.')


def curve_layout():
    """Plan of the curves in marker blocks: yellow = the centreline (walk it one block at a
    time), white = one block either side of it, light blue = the corner square fill."""
    lay = layout()
    tiles = []
    regions = [('curve90', 'Smooth 90° curve: south, a 6-step 45° run, east',
                {'x': (-3, 13), 'z': (-6, 9)}, ['main']),
               ('bend45', '45° bend on the east branch, and the crossing',
                {'x': (-4, 20), 'z': (11, 24)}, ['main', 'west', 'east'])]
    for key, title, clip, names in regions:
        w = World()
        for p in lay.paths:
            if p.name not in names:
                continue
            plain = K.brush(p.cells)
            for (x, z) in p.brushed():
                b = 'white_wool' if (x, z) in plain else 'red_wool'
                if w.get(x, -1, z) is None:
                    w.put(x, -1, z, b)
            for (x, z) in p.cells:
                w.put(x, -1, z, 'yellow_wool')
        for x in range(clip['x'][0], clip['x'][1] + 1):
            for z in range(clip['z'][0], clip['z'][1] + 1):
                if w.get(x, -1, z) is None:
                    w.put(x, -1, z, 'grass_block')
        tiles.append(tile(w, ortho('top'), f'{TILES}/layout_{key}.png', title, clip=clip, ruler=True,
                          grid=True, scale=40))
    sheet([tiles], f'{OUT}/path_curve_layout.png', 'Laying a curve: centreline first, then one block either side',
          'Yellow: the centreline, one block at a time (a 45° run is a staircase). White: one block either side across the step. Red: the 3 x 3 square round a corner waypoint fills the outside of the bend.')


# ================================================================== finished options
OPT_CLIP = {'x': (-5, 23), 'z': (-6, 20)}   # view only: the curve, the east run over x 10
                                            # and x 20, the main run over z 10, the crossing
OPT_SCALE = 30                              # view only: px per block, option tiles
OPT_YAW = 25                                # view only
OPTIONS = [('none', 3), ('border', 3), ('matched', 3), ('none', 5), ('border', 5), ('matched', 5)]


def mark_lines(w, clip, walk):
    """Ruler for the 10-rule (view only, not part of the build): every line x = ..0 and
    z = ..0 in the clip drawn as a dashed line of white wool in the grass. Returns the
    cells where each line meets the clip's front row (x lines) or west column (z lines),
    for the ruler labels."""
    (x0, x1), (z0, z1) = clip['x'], clip['z']
    xs = [x for x in range(x0, x1 + 1) if x % K.POST_EVERY == 0]
    zs = [z for z in range(z0, z1 + 1) if z % K.POST_EVERY == 0]
    dash = [(x, z) for x in xs for z in range(z0, z1 + 1) if z % 2 == 0]
    dash += [(x, z) for z in zs for x in range(x0, x1 + 1) if x % 2 == 0]
    for (x, z) in dash:
        if (x, z) not in walk:
            w.put(x, height(x, z) - 1, z, 'white_wool')
    return [(x, z0) for x in xs] + [(x0, z) for z in zs]


def finished_options():
    tiles = []
    for key, width in OPTIONS:
        E = K.EDGINGS[key]
        w, lay, info = build('finished', edging=key, width=width)
        walk = set(info['cells']) | info['pad']
        marks = mark_lines(w, OPT_CLIP, walk)
        labs = [L(f'x = {x}' if z == OPT_CLIP['z'][0] else f'z = {z}', P(x, z),
                  'right' if z == OPT_CLIP['z'][0] else 'left') for (x, z) in marks]
        tiles.append(tile(w, iso('front-left', yaw=OPT_YAW), f'{TILES}/opt_{key}_{width}.png',
                          f'{E["letter"]}. {E["title"]}, {width} wide', clip=OPT_CLIP, labels=labs,
                          scale=OPT_SCALE, note=E['blocks']))
    sheet([tiles[:3], tiles[3:]], f'{OUT}/path_finished_options.png',
          'Stage 3: A, B or G, 3 or 5 wide, posts on the 10-lines',
          'A lantern post where the path crosses a world line ending in 0 (dashed white: x = 0, 10, 20 and z = 0, 10): x for east-west and 45° runs, z for north-south runs.\n'
          'Even tens on the -z / -x side, odd tens on the +z / +x side. A and B: none within reach of a junction, whose corner posts light it. G: the 10-line posts only (the bridge\'s gatepost), and a polished diorite block in the border on every 5-line.')


LANDING5_CLIP = {'x': (GATE_X0 - 4, GATE_X0 + STAIR_W + 4), 'z': (LANDING_Z0 - 6, STAIR_Z0 + 2)}
# view only: the pad, the bottom three stairs and the start of the path


def landing_5wide():
    w, lay, info = build('finished', edging='border', width=5)
    x0, x1, z0, z1 = lay.pad
    labs = [
        L(f'Existing stairs, {STAIR_W} wide (x {GATE_X0}..{GATE_X0 + STAIR_W - 1})', P(GATE_X0 + 1, STAIR_Z0 + 1, 0.5, y=1), 'left'),
        L(f'Landing pad {x1 - x0 + 1} x {LANDING_D}, centred on the path', P(x0, z0 + 2), 'left'),
        L('Stairs land half a block off centre: 1 spare column here ...', P(x0, z1), 'left'),
        L('... and 2 on the side the path turns to', P(x1, z1), 'right'),
        L('Chiseled centre on the path\'s axis', P(PATH_X, (z0 + z1) // 2), 'right'),
        L(f'Path 5 wide, x {PATH_X - 2}..{PATH_X + 2}: all four stair columns and one more', P(PATH_X, z0 - 4), 'right'),
        L('Posts in line with the pad\'s outer columns', P(x0, z0 - 1, K.POST_H + 0.5), 'left'),
        L('Deepslate mix border (option B), round the pad too', P(x1, z0 + 2), 'right'),
    ]
    render(w, iso('front-left', yaw=35, pitch=40), f'{OUT}/path_finished_landing_5wide.png', clip=LANDING5_CLIP, labels=labs,
           title=f'The landing, 5 wide: {STAIR_W}-wide stairs widen to a 5-wide path', style=st(), min_long_side=2000,
           note='Shown with edging B. 4 to 5 cannot be symmetric either: the path covers the stairs and adds a column on its turn side')


TAPER_CLIP = {'x': (34, 46), 'z': (-7, 3)}   # view only: the bridge head


def taper_5wide():
    w, lay, info = build('finished', edging='border', width=5)
    e = PATH_END_X
    labs = [
        L('Path 5 wide', P(e - 4, RUN_Z), 'left'),
        L(f'Taper: the last {TAPER_LEN} blocks 3 wide, one off each side', P(e - 1, RUN_Z + 2), 'left'),
        L(f'Bridge deck {BRIDGE_W} wide (stub)', (BRIDGE_X[0] + 2.5, 0, RUN_Z + 0.5), 'right'),
        L('Parapets in line with the 5-wide path\'s outer rows', (BRIDGE_X[0] + 3.5, 1, RUN_Z + 2.5), 'right'),
    ]
    post = [c for c in info['posts'] if c[0] == 40]
    if post:
        labs.append(L('Post on x = 40, beside the bridge head', P(*post[0], K.POST_H + 0.5), 'left'))
    render(w, iso('front-left', yaw=30, pitch=45), f'{OUT}/path_finished_taper_5wide.png', clip=TAPER_CLIP,
           labels=labs, title='A 5-wide path meeting a 3-wide bridge', style=st(), min_long_side=2000,
           note='5 to 3 is symmetric: the outer row each side stops 2 blocks short of the deck (shown with edging B)')


MATCHED_CLIP = {'x': (-4, 41), 'z': (-9, 10)}   # view only: the curve, the east run over
                                              # the mound to the bridge head
MATCHED_SCALE = 34                            # view only: px per block


def matched_view():
    """The showcase with edging G, the bridge-matched border (post_grid.py)."""
    w, lay, info = build('finished', edging='matched')
    r = RUN_Z
    labs = [
        L('Flush border: polished andesite (the bridge deck\'s kerb)', P(33, r - K.HALF), 'right'),
        L('Polished diorite in the border on x = 35 (every 5-line)', P(35, r + K.HALF), 'right'),
        L('Lantern post on x = 30 (odd tens, +z side): the bridge\'s gatepost, cobble, brick, diorite', P(30, r + K.HALF + 1, G.GATEPOST_H + 0.5), 'right'),
        L('x = 20: even tens, -z side', P(20, r - K.HALF - 1, G.GATEPOST_H + 0.5), 'right'),
        L('On the 45° run the marks follow x too', P(5, 1), 'left'),
        L('North-south run: marks and posts on z = ..0 and ..5', P(PATH_X + K.HALF, 5), 'left'),
        L('Nothing raised beside the path but the lantern posts', P(PATH_X - K.HALF - 1, 8), 'left'),
    ]
    render(w, iso('front-left', yaw=SHOW_YAW), f'{OUT}/path_finished_matched_iso.png', labels=labs,
           clip=MATCHED_CLIP, scale=MATCHED_SCALE, style=st(),
           title='Greymantle path, stage 3 with edging G: matched to the bridge',
           note='The approved bridge\'s post grid at ground level: a polished diorite mark on every world line ending in 0 or 5, '
                'the bridge\'s gatepost with a lantern on every line ending in 0 (alternating sides by the tens digit); no landing or junction posts.')


def main():
    worlds, infos = {}, {}
    for s in STAGE_NAMES:
        worlds[s], _, infos[s] = stage_views(s)
    compare(worlds)
    landing_views(worlds, infos)
    junction_views(worlds)
    slope_views(worlds)
    paved_alternatives()
    edging_compare()
    curve_layout()
    finished_options()
    landing_5wide()
    taper_5wide()
    matched_view()


if __name__ == '__main__':
    main()
