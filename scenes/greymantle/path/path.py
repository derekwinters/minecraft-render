"""Greymantle path, 5 wide: a 3-wide walk between two flush 1-block edge rows, in the
stone of Derek's final stone arch bridge (PR 114), with the bridge's lantern posts as
light posts on the edge rows. The finished walk is Derek's pick of the ten proposals,
the chevron walk, made more random (path_kit.walk_blocks: a hashed per-block mix with a
faint chevron, no straight lines); the edge rows keep flush chiseled inlays on the 5s.
Shown in its three stages on one showcase layout (the same cells every stage, so an
upgrade is a block swap): 1 dirt + torches, 2 cobblestone + the final light posts (Derek
leans "one go"), 3 the finished chevron; and the other order he asked about (posts on the
dirt first) beside it for comparison.

The showcase: the castle gate (4 wide) and the 4-wide staircase down the hill in front of
it, the landing at the stairs' foot, a straight run, a 4-way crossing, a 45-degree bend,
a smooth 90-degree curve (two 45-degree bends), a climb over a mound and back down, a T
junction, and the final stone arch bridge's short span (the castle-wall body on 20-block
bays with Derek's arch, 5 wide throughout; built by its own, unchanged builder,
bridges/stone-arch/arch_kit.py, in grid mode with its west bank-end post on x 50) with
the path carried on across the far bank.

Renders (out/):
  path_finished_iso.png        the showcase, finished, labelled
  path_finished_plan.png       the showcase from above, with block rulers
  path_finished_closeup.png    a straight stretch close up: the randomised chevron walk
  path_compare.png             the three stages on the same stretch, stacked
  path_stage_orders.png        the two upgrade orders, A (one go, default) and B
  path_section.png             the path's cross-section beside the bridge deck's
  path_bridge_head.png         the path meeting the bridge
  path_landing.png             the landing at the foot of the 4-wide gate stairs
  path_crossing.png            the 4-way crossing
  path_tee.png                 the T junction
  path_slope_stages.png        the climb, cut along the centre line, per stage
  path_curve_layout.png        how the curves are laid (plan, in marker colours)
3D (out/path_3d/): path_finished.litematic, path_finished_viewer.html and the placement
note. Sheet tiles go to out/_path/ (scratch, not renders). The kit (rules, stages) is
path_kit.py; README.md explains it for building in game.

Sources: USER = stated by Derek; matched to bridge PR 114 = the value of Derek's final
stone arch bridge on the world grid (PR 114); ESTIMATE = a proposal of this design. The
showcase layout (where the crossing, the mound and the bridge are) is a demonstration,
not a site.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'bridges', 'stone-arch'))

import path_kit as K                                      # noqa: E402
import arch_kit as A                                      # noqa: E402  (the stone arch bridge, unchanged)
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
LANDING_MARGIN = 1    # ESTIMATE: the pad is one edge row wider each side than the path:
                      # 7 across (x -1..5): a 5-wide walk (x 0..4) inside an edge ring
LANDING_D = 5         # ESTIMATE: landing 5 deep
EXIT_SIDE = +1        # ESTIMATE: the path's centreline is the stairs' centre rounded half a
                      # block toward the side it turns to first (+x): x 2. The 3-wide walk
                      # (x 1..3) and its edge rows (x 0, x 4) cover all four stair columns
                      # and one more; 4 to 5 cannot be symmetric

# ------------------------------------------------------------------ the bridge
# Derek's final stone arch bridge (PR 114: "yup that's the bridge"): the castle-wall body
# on 20-block bays with Derek's arch, 5 wide throughout (flush parapet), on the world grid:
# arch_kit.build(openings, grid=True, west_x=..., body='wall', bay=20, parapet_out='flush',
# arch20='derek'), built by its own, unchanged builder.
BRIDGE_KW = dict(body='wall', bay=A.WALL_BODY_BAY_20, parapet_out=A.PARAPET_OUT_FLUSH,
                 arch20=A.ARCH_20_DEREK)   # USER (Derek, PR 114): the final bridge
BRIDGE_ARCHES = A.short(body='wall', bay=A.WALL_BODY_BAY_20)   # matched to bridge PR 114: the
                      # short span, one 17-clear arch, 41 long (the long span, three arches
                      # 90..170, is 81 long: too long for the showcase; the path meets either
                      # the same way, at a bank end)
BRIDGE_WEST_X = 50    # ESTIMATE (layout): the west bank-end post on in-game x 50 (the bridge's
                      # bank ends land on the odd 10-lines, 10 short of a buttress on a 20-line;
                      # its example is 90), so the deck runs 50..90, its buttresses stand on 60
                      # and 80, its lantern posts on 60, 70, 80, its block posts on the 5s
BRIDGE_X0 = A.grid_origin(BRIDGE_ARCHES, west_x=BRIDGE_WEST_X, body='wall',
                          bay=A.WALL_BODY_BAY_20)   # derived: 62, the channel's first column
                      # (the bridge's local x 0) in world x
BRIDGE_WALK = A.WATER_SURFACE + A.ARCH_STYLES[A.ARCH_STYLE]['deck_h']   # its deck's walking
                                  # level, y 71 in its frame: the path's ground level 0 here
BRIDGE_Y0 = -BRIDGE_WALK          # its frame's y + BRIDGE_Y0 = the showcase's y
APPROACH = A.ARCH_STYLES[A.ARCH_STYLE]['deck_h']   # its banks slope 1:1 for 8 from the water up
                                  # to the deck (the abutment carries the deck 4 further, to
                                  # the bank-end post on a 0-line)
BRIDGE_ABUT = A.wall_body_layout(bay=A.WALL_BODY_BAY_20)['abut']   # 12: channel to bank end

# ------------------------------------------------------------------ the showcase layout
LANDING_Z1 = 27                                  # landing's back row (stairs start at 28)
LANDING_Z0 = LANDING_Z1 - LANDING_D + 1          # 23
STAIR_Z0 = LANDING_Z1 + 1                        # 28: the bottom stair
PATH_X = GATE_X0 + (STAIR_W - 1 + (EXIT_SIDE > 0)) // 2   # centreline x = 2
CROSS = (PATH_X, 16)       # ESTIMATE (layout): the 4-way crossing
CURVE_IN = (PATH_X, 4)     # ESTIMATE (layout): start of the 90-degree curve (heading -z)
CURVE_OUT = (8, -2)        # ESTIMATE (layout): end of it (heading +x): a 6-step 45 run
RUN_Z = CURVE_OUT[1]       # the east run's centreline z (the bridge's deck centre, its z 2)
TEE = (32, RUN_Z)          # ESTIMATE (layout): the T junction, branch going +z
TEE_END = 9                # ESTIMATE (layout): the T branch runs to z 9
WEST_END = -12             # ESTIMATE (layout): the crossing's west branch runs to x -12
BEND = (12, 16)            # ESTIMATE (layout): the east branch's 45-degree bend
BEND_END = (18, 22)        # ESTIMATE (layout): the east branch's diagonal ends here
MOUND_X = (14, 25)         # ESTIMATE (layout): a terraced mound the east run climbs over
MOUND_Z = (-10, 6)
MOUND_H = 3                # ESTIMATE: 3 blocks high, one block up every 2 along
SLOPE_RUN = 2              # ESTIMATE (rule): at most 1 up per 2 along the path
FAR_RUN = 12               # ESTIMATE (layout): the path carries on 12 blocks past the bridge,
                           # over x 95 (an inlay pair) and x 100, where its lantern pair carries
                           # on the bridge's 60, 70, 80
HILL_X1 = 16               # ESTIMATE (layout): the castle hill's east edge
EXTENT_X = (-15, 106)       # view only: the ground laid round the showcase
EXTENT_Z = (-12, 40)


def _bridge_x():
    """World x of the bridge's deck ends (its deck runs XA..XB, bank-end posts on both)
    and the clear span of its channel."""
    span = A.layout(BRIDGE_ARCHES, A.wall_body_layout(bay=A.WALL_BODY_BAY_20)['pier'])[2]
    return BRIDGE_X0 - BRIDGE_ABUT, BRIDGE_X0 + span + BRIDGE_ABUT - 1, span


BRIDGE_XA, BRIDGE_XB, BRIDGE_SPAN = _bridge_x()   # 50, 90, 17
PATH_END_X = BRIDGE_XA - 1   # the path runs up to the bridge's end-post column
DECK_Z0 = RUN_Z - A.DECK_W // 2   # the bridge's z 0 (its downstream deck edge row)
RIVER_BED = A.BED + 1 + BRIDGE_Y0   # walking level on the river bed (-11)
WATER = (A.BED + 1 + BRIDGE_Y0, A.WATER_SURFACE - 1 + BRIDGE_Y0)   # water rows y -11..-9

# ------------------------------------------------------------------ view
LABEL_SIZE = 26            # view only: label font px
TILE_SCALE = 22            # view only: px per block in sheet tiles
SHOW_YAW = 30              # view only: the showcase isos turn toward the front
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
    if BRIDGE_X0 <= x < BRIDGE_X0 + BRIDGE_SPAN:          # the river bed
        return RIVER_BED
    d = BRIDGE_X0 - 1 - x if x < BRIDGE_X0 else x - BRIDGE_X0 - BRIDGE_SPAN
    if 0 <= d < APPROACH:                                 # the bank, 1:1 (arch_kit.terrain)
        return min(A.WATER_SURFACE + d, BRIDGE_WALK) + BRIDGE_Y0
    if z >= STAIR_Z0 and x <= HILL_X1:           # the castle hill, one up per block,
        return max(0, min(z - STAIR_Z0 + 1, STAIR_RISE, HILL_X1 - x + 1))  # and down east
    return min(MOUND_H, _terrace(x, *MOUND_X), _terrace(z, *MOUND_Z))


def stair_cells():
    return {(x, z) for x in range(GATE_X0, GATE_X0 + STAIR_W)
            for z in range(STAIR_Z0, STAIR_Z0 + STAIR_RISE)}


def deck_cells():
    return {(x, z) for x in range(BRIDGE_XA, BRIDGE_XB + 1)
            for z in range(DECK_Z0, DECK_Z0 + A.DECK_W)}


def end_post_cells():
    """The bridge's four bank-end lantern posts, on its deck edge rows."""
    return [(x, z) for x in (BRIDGE_XA, BRIDGE_XB) for z in (DECK_Z0, DECK_Z0 + A.DECK_W - 1)]


def pad_box():
    """The landing pad (x0, x1, z0, z1): the path's 5 columns plus an edge row each side."""
    x0 = PATH_X - K.HALF - LANDING_MARGIN
    return (x0, x0 + K.WIDTH + 2 * LANDING_MARGIN - 1, LANDING_Z0, LANDING_Z1)


# ================================================================== layout
def layout():
    main = K.Path('main', [(PATH_X, LANDING_Z0 + 1), CURVE_IN, CURVE_OUT, (PATH_END_X, RUN_Z)],
                  open_end=False)
    west = K.Path('west', [CROSS, (WEST_END, CROSS[1])])
    east = K.Path('east', [CROSS, BEND, BEND_END])
    north = K.Path('tee', [TEE, (TEE[0], TEE_END)])
    far = K.Path('far', [(BRIDGE_XB + 1, RUN_Z), (BRIDGE_XB + FAR_RUN, RUN_Z)])
    x0, x1, z0, _ = pad_box()
    return K.Layout(paths=[main, west, east, north, far],
                    junctions={CROSS: 'cross', TEE: 'tee'}, tee_branch={TEE: (0, 1)},
                    pad=pad_box(), pad_posts=((x0, z0), (x1, z0)),
                    fixed=stair_cells() | deck_cells(), blockers=tuple(end_post_cells()))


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


def bridge_world():
    """Derek's final stone arch bridge (short span) and its banks, exactly as
    arch_kit.build lays them in grid mode: in world x (its west bank-end post on
    BRIDGE_WEST_X), its own y and z."""
    return A.build(BRIDGE_ARCHES, grid=True, west_x=BRIDGE_WEST_X, **BRIDGE_KW)


def to_showcase(x, y, z):
    """The bridge's World (world x, its own y and z) -> the showcase's: its deck walking
    level on the path's ground level 0, its deck z 0 on DECK_Z0."""
    return x, y + BRIDGE_Y0, z + DECK_Z0


def river_and_bridge(w):
    """The river (the bridge's own bed and water levels) across the showcase, then every
    block of the bridge (and its banks) moved into place: its deck centred on the path's
    run and its walking level on the path's ground level."""
    for x in range(BRIDGE_X0, BRIDGE_X0 + BRIDGE_SPAN):
        for z in range(EXTENT_Z[0], EXTENT_Z[1] + 1):
            w.put(x, RIVER_BED - 1, z, 'gravel')
            w.fill(x, WATER[0], z, x, WATER[1], z, 'water')
    b, info = bridge_world()
    for pos, blk in b.items():
        w.put(*to_showcase(*pos), blk.name, **blk.props)
    return info


# ================================================================== world
def build(stage, edge=None):
    lay = layout()
    w = World()
    K.ground(w, EXTENT_X[0], EXTENT_X[1], EXTENT_Z[0], EXTENT_Z[1], height, skip=stair_cells())
    gate_and_stairs(w)
    river_and_bridge(w)
    info = K.build(w, lay, stage, height, edge=edge)
    return w, lay, info


def P(x, z, dy=0.0, y=None):
    """A label point on top of cell (x, z)."""
    return (x + 0.5, (height(x, z) if y is None else y) + dy, z + 0.5)


def post_top(c):
    return P(*c, K.POST_H + 0.5)


# ================================================================== labels
def showcase_labels(info):
    posts = sorted(info['posts'])
    line = [c for c in posts if c[0] == 20] or posts
    return [
        L(f'Castle gate, {GATE_W} wide (stub)', (GATE_X0 + 2, STAIR_RISE + GATE_H, STAIR_Z0 + STAIR_RISE + 2), 'left'),
        L(f'Existing {STAIR_W}-wide stairs down the hill', P(GATE_X0 + 1, STAIR_Z0 + 3, 0.5, y=3), 'left'),
        L(f'Landing {K.WIDTH + 2} x {LANDING_D}', P(GATE_X0 + 2, LANDING_Z0 + 3), 'left'),
        L('4-way crossing', P(CROSS[0], CROSS[1]), 'left'),
        L('Straight run: 3-wide walk, flush edge row each side', P(WEST_END + 3, CROSS[1] - 1), 'left'),
        L('45° bend', P(BEND[0], BEND[1]), 'left'),
        L('Smooth 90° curve: two 45° bends', P(CURVE_IN[0] + 3, CURVE_IN[1] - 3), 'left'),
        L(f'Light posts on the edge rows, on lines x or z = ..0 (here x = {line[0][0]})', post_top(line[0]), 'right'),
        L('Walk: randomised chevron, no straight lines', P(11, RUN_Z), 'right'),
        L('Chiseled inlay in each edge row on the 5s (here x = 25)', P(25, RUN_Z - K.HALF), 'right'),
        L(f'Climb over a mound: slab half steps, 1 up per {SLOPE_RUN} along', P(15, RUN_Z), 'right'),
        L('T junction (its branch)', P(TEE[0], TEE_END - 2), 'right'),
        L('Final stone arch bridge (unchanged): deck rows line up with the path', (BRIDGE_X0 + 4.5, 0.5, RUN_Z + 0.5), 'right'),
        L('Path carries on past the far bank', P(BRIDGE_XB + 4, RUN_Z), 'right'),
    ]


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
def showcase(w, info):
    render(w, iso('front-left', yaw=SHOW_YAW), f'{OUT}/path_finished_iso.png', labels=showcase_labels(info),
           title='Greymantle path, 5 wide: a randomised chevron walk between flush stone-brick edge rows, in the stone arch bridge\'s stone',
           min_long_side=3600, style=st(),
           note='Showcase layout (a demonstration, not a site). No curb, no railing: all five rows at one level; the bridge\'s lantern posts stand in pairs on the edge rows on the 0s, chiseled inlays mark the 5s.')
    render(w, ortho('top'), f'{OUT}/path_finished_plan.png', ruler=True, grid=True, min_long_side=2800,
           title='Plan, finished: 5 wide everywhere (edge, 3-wide walk, edge)', style=st(),
           note='One square = one block, the rulers are in-game x and z. The castle gate at the top; posts on the edge rows where the path crosses x or z = ..0, chiseled inlays where it crosses ..5.')


STAGE_CLIP = {'x': (-8, 19), 'z': (9, 23)}   # view only: the crossing, its west branch to
                             # x -8, the 45-degree bend east and the main path north of it
STAGE_SCALE = 44             # view only: px per block in the stage tiles (phone-legible)
ORDER_CLIP = {'x': (-5, 11), 'z': (9, 22)}   # view only: the crossing and the 0-line x 10
ORDER_SCALE = 40


def stage_labels(stage, info):
    """One stage tile's labels: its walk, its edge rows and its lights."""
    cz = CROSS[1]
    R = K.STAGES[stage]
    walk = {'dirt': 'Walk: dirt path, some coarse dirt and gravel',
            'paved': 'Walk: cobblestone, mossy cobble, andesite, a little gravel; no 3 in a row',
            'finished': 'Walk: the randomised chevron',
            'dirt_posts': 'Walk: dirt path, as step 1'}[stage]
    edge = ('Edge rows: coarse dirt, grass creeping in' if not isinstance(R['edge'], str)
            else 'Edge rows: weathered stone bricks, chiseled inlay on x -5' if R['inlay']
            else 'Edge rows: weathered stone bricks')
    lit = info['torches'] or info['posts']
    light = ('Torch on a cobblestone, on a future post spot' if info['torches']
             else 'Lantern post (final), where the torch stood')
    return [L(walk, P(-5, cz), 'left'),
            L(edge, P(-5, cz - K.HALF), 'left'),
            L(light, P(10, cz + K.HALF, 1.5 if info['torches'] else K.POST_H + 0.5), 'right')] \
        if (10, cz + K.HALF) in lit else []


def compare(worlds, infos):
    rows = [[tile(worlds[s], iso('front-left', yaw=SHOW_YAW, pitch=40), f'{TILES}/cmp_{s}.png',
                  K.STAGES[s]['title'], clip=STAGE_CLIP, labels=stage_labels(s, infos[s]),
                  scale=STAGE_SCALE)] for s in STAGE_NAMES]
    sheet(rows, f'{OUT}/path_compare.png', 'Greymantle path: three stages on the same 5-wide cells',
          'Derek leans "one go": the light posts arrive with the stone. Same cells in every stage; the torches stand where the posts go.\n'
          '1: dirt track lit by torches. 2: cobblestone walk, stone-brick edge rows and the final lantern posts. 3: the chevron walk and chiseled inlays.')


def stage_orders(worlds, infos):
    rows = []
    for key, o in K.ORDERS.items():
        row = []
        for n, s in enumerate(o['stages'], 1):
            lit = infos[s]['torches'] or infos[s]['posts']
            c = (10, CROSS[1] + K.HALF)
            dy = 1.5 if infos[s]['torches'] else K.POST_H + 0.5
            lab = [L('Torch on a cobblestone' if infos[s]['torches'] else 'Lantern post',
                     P(*c, dy), 'right')] if c in lit else []
            row.append(tile(worlds[s], iso('front-left', yaw=SHOW_YAW, pitch=40),
                            f'{TILES}/order_{key}{n}.png',
                            f'{key}{n}: {K.STAGES[s]["short"]}', clip=ORDER_CLIP, labels=lab,
                            scale=ORDER_SCALE))
        rows.append(row)
    a, b = K.ORDERS['A'], K.ORDERS['B']
    sheet(rows, f'{OUT}/path_stage_orders.png', 'Two upgrade orders: A, one go (recommended), or B, posts on the dirt first',
          f'Top row {a["title"]}: {a["note"]}.\n'
          f'Bottom row {b["title"]}: {b["note"]}. Same cells and post spots either way.')


SECTION_Y = (-3, 5)        # view only: rows shown in the cross-sections
BRIDGE_LANTERN_X = BRIDGE_WEST_X + K.POST_EVERY   # derived: 60, the bridge's first lantern posts
BRIDGE_CROWN_X = BRIDGE_X0 + BRIDGE_SPAN // 2     # derived: 70, the lantern pair over its keystone


def section(w, info):
    """The path's cross-section at a pair of its line posts beside the bridge deck's at a
    pair of its lantern posts: the same five rows, the same post."""
    run = sorted(c for c in info['posts'] if c[1] in (RUN_Z - K.HALF, RUN_Z + K.HALF)
                 and CURVE_OUT[0] < c[0] < MOUND_X[0])
    px = run[0][0]
    bx = BRIDGE_LANTERN_X
    zr = (RUN_Z - K.HALF - 3, RUN_Z + K.HALF + 3)
    z0, z4 = RUN_Z - K.HALF, RUN_Z + K.HALF
    labs_p = [
        L('Edge row: stone bricks', P(px, z0, -0.2, y=0), 'left'),
        L('Walk: 3 wide, each block from the random chevron mix', P(px, RUN_Z, -0.5, y=0), 'right'),
        L('Edge row, all five flush', P(px, z4, -0.2, y=0), 'right'),
        L('Lantern post on each edge row', post_top((px, z0)), 'left'),
    ]
    bx = BRIDGE_CROWN_X
    labs_b = [
        L('Kerb: polished andesite', (bx + 0.5, -0.5, z0 + 1.5), 'left'),
        L('Paving: stone bricks', (bx + 0.5, -0.5, RUN_Z + 0.5), 'right'),
        L('Deck face row: stone bricks, the posts stand on it', (bx + 0.5, -0.3, z0 + 0.5), 'left'),
        L('Keystone course: chiseled stone bricks', (bx + 0.5, -1.5, z4 + 0.5), 'right'),
        L('Lantern post: stone brick, 2 stone-brick walls, lantern', (bx + 0.5, K.POST_H + 0.5, z4 + 0.5), 'right'),
    ]
    a = tile(w, ortho('right'), f'{TILES}/section_path.png', f'Path at x = {px}, looking west',
             clip={'x': (px, px), 'z': zr, 'y': SECTION_Y}, labels=labs_p, scale=SECTION_SCALE)
    b = tile(w, ortho('right'), f'{TILES}/section_bridge.png', f'Stone arch bridge over its crown, x = {bx}, looking west',
             clip={'x': (bx, bx), 'z': zr, 'y': SECTION_Y}, labels=labs_b, scale=SECTION_SCALE)
    sheet([[a, b]], f'{OUT}/path_section.png', 'Cross-sections: the path has the final bridge deck\'s five rows, with the railing left off',
          f'5 wide = a 1-block edge row, a {K.WALK_W}-wide walk, an edge row. Same five rows as the bridge deck (5 wide throughout), so they line up at the bridge head.\n'
          'The edge rows are the bridge\'s stone-brick face rows; the walk mixes the bridge\'s stones at random with a faint chevron; the light posts are its lantern posts. No curb, no railing.')


BRIDGE_CLIP = {'x': (BRIDGE_XA - 12, BRIDGE_X0 + BRIDGE_SPAN // 2 + 3), 'z': (RUN_Z - 7, RUN_Z + 7)}   # view only:
                             # the west bank end and the bridge to just past its crown


def bridge_head(w, info):
    xa, xb = BRIDGE_XA, BRIDGE_XB
    labs = [
        L('Edge rows run into the deck face rows', P(xa - 1, RUN_Z - K.HALF), 'left'),
        L('3-wide walk runs onto the 3-wide deck walk, level', P(xa - 2, RUN_Z), 'left'),
        L(f'Bridge bank-end lantern post on x {xa} (the bridge\'s, unchanged)', (xa + 0.5, K.POST_H + 0.5, DECK_Z0 + 0.5), 'left'),
        L(f'Bridge lantern posts on x {BRIDGE_LANTERN_X}, {BRIDGE_LANTERN_X + 10} (and {BRIDGE_LANTERN_X + 20}): the path\'s post', (BRIDGE_LANTERN_X + 0.5, K.POST_H + 0.5, DECK_Z0 + 0.5), 'right'),
        L('Bridge railing: wall rail, block posts on the 5s (the path has inlays instead)', (BRIDGE_WEST_X + 5.5, 1.0, DECK_Z0 + 0.5), 'right'),
        L('Final bridge: 20-block bays, Derek\'s arch, 5 wide throughout (unchanged)', (BRIDGE_X0 + BRIDGE_SPAN / 2, -3.0, DECK_Z0 + 0.0), 'right'),
        L('Buttress on a 20-line', (BRIDGE_LANTERN_X + 0.5, -4.0, DECK_Z0 - 0.5), 'right'),
        L('Banks slope 1:1 down to the water; the path meets the deck level', P(BRIDGE_X0 - 6, RUN_Z - K.HALF - 3), 'left'),
        L(f'Path lantern pair on x {xa - 10}: the bridge\'s 0-line rhythm', post_top((xa - 10, RUN_Z + K.HALF)), 'left'),
        L(f'Path inlays on x {xa - 5}', P(xa - 5, RUN_Z - K.HALF), 'left'),
    ]
    render(w, iso('front-left', yaw=35, pitch=35), f'{OUT}/path_bridge_head.png', clip=BRIDGE_CLIP,
           labels=labs, title='Bridge head: the 5-wide path meets the final stone arch bridge\'s 5-wide deck row for row',
           style=st(), min_long_side=3000,
           note='No taper: the deck is 5 wide with a 3-wide walk, the same as the path. Lantern posts on every in-game x ending in 0, on the bridge and the path alike; none within 2 of a bank-end post.')


LANDING_CLIP = {'x': (GATE_X0 - 6, GATE_X0 + STAIR_W + 6), 'z': (LANDING_Z0 - 7, STAIR_Z0 + 3)}


def landing(w, lay):
    x0, x1, z0, z1 = lay.pad
    labs = [
        L(f'Existing stairs, {STAIR_W} wide (x {GATE_X0}..{GATE_X0 + STAIR_W - 1})', P(GATE_X0 + 1, STAIR_Z0 + 1, 0.5, y=1), 'left'),
        L(f'Landing pad {x1 - x0 + 1} x {LANDING_D}: a 5-wide walk inside an edge ring', P(x0, z0 + 2), 'left'),
        L('The stairs land on walk: no edge row across their foot', P(GATE_X0 + 2, z1), 'right'),
        L('Spare column on the side the path turns to', P(x1 - 1, z1 - 2), 'right'),
        L('Chiseled stone bricks at the pad\'s centre', P((x0 + x1) // 2, (z0 + z1) // 2), 'right'),
        L(f'Path: edge x {PATH_X - 2}, walk x {PATH_X - 1}..{PATH_X + 1}, edge x {PATH_X + 2}', P(PATH_X, z0 - 4), 'right'),
        L('Posts on the pad\'s front corners', post_top((x0, z0)), 'left'),
    ]
    render(w, iso('front-left', yaw=35, pitch=40), f'{OUT}/path_landing.png', clip=LANDING_CLIP, labels=labs,
           title=f'The landing: {STAIR_W}-wide gate stairs to the 5-wide path', style=st(), min_long_side=2800,
           note='4 to 5 cannot be symmetric: the path covers all four stair columns and one more on its turn side (+x)')


CROSS_CLIP = {'x': (CROSS[0] - 8, CROSS[0] + 8), 'z': (CROSS[1] - 7, CROSS[1] + 7)}
TEE_CLIP = {'x': (TEE[0] - 8, TEE[0] + 8), 'z': (TEE[1] - 6, TEE[1] + 8)}


def junctions(w):
    cx, cz = CROSS
    labs = [
        L('Chiseled stone bricks at the centre', P(cx, cz), 'left'),
        L('Posts on the edge rows\' four inner corners', post_top((cx - 2, cz + 2)), 'left'),
        L('Edge rows turn the corners; the walks stay open', P(cx + 4, cz - 2), 'right'),
        L('The random walk carries through: no straight lines', P(cx - 1, cz - 6), 'left'),
    ]
    render(w, iso('front-left', yaw=30, pitch=50), f'{OUT}/path_crossing.png', clip=CROSS_CLIP, labels=labs,
           title='4-way crossing, finished', style=st(), min_long_side=2000,
           note='Where two paths overlap, walk wins over edge: each path\'s walk carries straight through')
    tx, tz = TEE
    labs = [
        L('Posts on the branch mouth\'s corners', post_top((tx - 2, tz + 2)), 'left'),
        L('A third post on the far edge row', post_top((tx, tz - 2)), 'right'),
        L('Chiseled stone bricks at the junction centre', P(tx, tz), 'right'),
        L('Branch', P(tx, tz + 6), 'right'),
    ]
    render(w, iso('front-left', yaw=30, pitch=50), f'{OUT}/path_tee.png', clip=TEE_CLIP, labels=labs,
           title='T junction, finished', style=st(), min_long_side=2000)


SLOPE_CLIP = {'x': (MOUND_X[0] - 4, MOUND_X[1] + 4), 'z': (RUN_Z, RUN_Z)}


def slope_views(worlds):
    notes = {'dirt': 'whole-block steps (dirt path has no slab)',
             'paved': 'slab half steps, each cell its own block\'s slab (gravel: cobblestone slab)',
             'finished': 'slab half steps, each cell its own block\'s slab'}
    rows = [[tile(worlds[s], ortho('front'), f'{TILES}/slope_{s}.png', f'{K.STAGES[s]["title"]}: {notes[s]}',
                  clip=SLOPE_CLIP, ruler=True, scale=SECTION_SCALE)] for s in STAGE_NAMES]
    sheet(rows, f'{OUT}/path_slope_stages.png', 'Climbing: the mound cut along the path\'s centre line',
          f'At most 1 block up per {SLOPE_RUN} along, on straight runs only. The half step is a row of slabs right across all five rows, so the edge rows stay flush with the walk.')


def curve_layout():
    """Plan of the curves in marker blocks: yellow = the centreline, white = the rest of
    the walk (one block either side), red = the edge rows."""
    lay = layout()
    tiles = []
    regions = [('curve90', 'Smooth 90° curve: south, a 6-step 45° run, east',
                {'x': (-3, 14), 'z': (-7, 10)}, ['main']),
               ('bend45', '45° bend on the east branch, and the crossing',
                {'x': (-5, 22), 'z': (10, 26)}, ['main', 'west', 'east'])]
    for key, title, clip, names in regions:
        sub = K.Layout(paths=[p for p in lay.paths if p.name in names])
        w = World()
        off = sub.offsets()
        for (x, z), k in off.items():
            w.put(x, -1, z, 'red_wool' if k > K.WALK_HALF else 'white_wool')
        for p in sub.paths:
            for (x, z) in p.cells:
                w.put(x, -1, z, 'yellow_wool')
        for x in range(clip['x'][0], clip['x'][1] + 1):
            for z in range(clip['z'][0], clip['z'][1] + 1):
                if w.get(x, -1, z) is None:
                    w.put(x, -1, z, 'grass_block')
        tiles.append(tile(w, ortho('top'), f'{TILES}/layout_{key}.png', title, clip=clip, ruler=True,
                          grid=True, scale=40))
    sheet([tiles], f'{OUT}/path_curve_layout.png', 'Laying a curve: centreline first, then two blocks either side',
          'Yellow: the centreline, one block at a time (a 45° run is a staircase). White: the rest of the 3-wide walk. Red: the edge rows,\n'
          'the outermost block either side across the step, and the outer ring of the 5 x 5 square round a corner waypoint. Walk wins where they overlap.')


CLOSE_CLIP = {'x': (WEST_END, CROSS[0] - 5), 'z': (CROSS[1] - 3, CROSS[1] + 3)}   # view only:
                             # the crossing's straight west branch, 0-line x -10 and 5-line x -5
CLOSE_SCALE = 120            # view only: px per block (the texture readable on a phone)


def closeup(w, info):
    cz = CROSS[1]
    x5 = -5
    labs = [
        L('Walk: each block picked at random from the bridge\'s stones', P(-8, cz), 'left'),
        L('Faint chevron bands, 2 blocks along: andesite-leaning, then brick-leaning', P(-3, cz + 1), 'right'),
        L('Never three of one block in a row along or across', P(-11, cz - 1), 'left'),
        L(f'Chiseled inlay in each edge row on x {x5}', P(x5, cz - K.HALF), 'right'),
        L('Edge row: weathered stone bricks, flush', P(-7, cz - K.HALF), 'left'),
        L('Lantern pair on x -10', post_top((-10, cz + K.HALF)), 'left'),
    ]
    render(w, iso('front-left', yaw=20, pitch=50), f'{OUT}/path_finished_closeup.png', clip=CLOSE_CLIP,
           labels=labs, scale=CLOSE_SCALE, style=st(), min_long_side=2400,
           title='Finished path close up: the randomised chevron walk',
           note=f'Derek\'s pick, the chevron walk, made more random. Walk mix: {walk_mix_note()}.')


def walk_mix_note():
    """'stone bricks / polished andesite / ...' in the order of the light band's mix."""
    return ', '.join(n.replace('_', ' ') for n, _ in K.WALK_MIX['light'])


EXPORT_OFFSET = (0, 64, 0)   # ESTIMATE: ground level 0 at in-game Y 64; x and z as drawn,
                             # so the posts land on in-game lines ending in 0


def export_3d(w):
    from blockrender.export import export, Placement
    export(w, f'{OUT}/path_3d/path_finished', formats=('litematic', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name='path_finished',
           title='Greymantle path, 5 wide (showcase)',
           note=f'Showcase layout, not a site; the final stone arch bridge (short span, 20-block bays, Derek\'s arch, 5 wide, grid mode, west bank-end post on x {BRIDGE_WEST_X}) is included unchanged.')


def main():
    worlds, infos = {}, {}
    for s in STAGE_NAMES + ['dirt_posts']:
        worlds[s], lay, infos[s] = build(s)
    w, info = worlds['finished'], infos['finished']
    showcase(w, info)
    compare(worlds, infos)
    stage_orders(worlds, infos)
    section(w, info)
    bridge_head(w, info)
    landing(w, lay)
    junctions(w)
    slope_views(worlds)
    curve_layout()
    closeup(w, info)
    export_3d(w)


if __name__ == '__main__':
    main()
