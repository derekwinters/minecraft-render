"""Modular castle: the vision. One walled ward on the shared hill.

v9: **a 4 x 4 ward (64 x 64) with plots left open** (USER). Derek: "Let's
replace the short tower with a kitchen", "Make the stable a little smaller,
maybe 3 or 4 stalls, so there is more open space for the horses too.", "No
garden and well on workshop. Let's make a separate fountain plot instead of
the well." and "Let's make the starting build 64x64 but leave a few plots
open." v10 (stable only): "for the stable I want more open space. the
stables can be relatively small." -> a compact 3-stall range along the back
edge of the stable module, one open paddock in front. The v8 rules stay (USER):

- Every 16 x 16 plot has a **2-block border** on each side (local 0..1 and
  14..15) round a **12 x 12 usable area** (local 2..13).
- **Walls stand only in borders.** The 4-thick curtain is centred on the
  plot seam: 2 rows in the edge plots' borders, 2 in the next plots'.
  Between two plots of the ward the two borders make a **4-wide lane**.
- Every building lies inside one plot's usable area or takes **two whole
  plots** (no seam inside a two-plot module: usable 12 x 28).
- Corner towers (8 x 8) centred on the corner seam crossings (2 x 2 notch
  in each corner plot's usable area, kept clear).
- New (v9, ESTIMATE): the ring is 68 field face to field face, so the
  corner towers stand 64 apart: more than 48 (spec: towers at most 48
  apart). On the left, right and back sides a **seam tower** stands
  centred on the middle seam (4 wide, in the 2 + 2 borders of the lane it
  closes, projecting 2: in borders only, like the curtain). On the front
  the gatehouse (centred on the gate plot) splits the side instead.

Plot map (PLOT_MAP; i = left..right, j = front..back):

    |       | Left      | Centre-left    | Centre-right       | Right            |
    | Back  | Open      | Enchanting     | Open               | Open             |
    |       |           | tower (J, 11)  |                    |                  |
    | 2     | Open      | Kitchen house  | Tall tower house   | Open             |
    | 1     | Open      | Workshop (U12) | Fountain           | Stable (3 st.) =|
    | Front | Open      | Open           | Gate court         | Horse paddock  =|

8 plots built (gate court, workshop, fountain, stable + paddock as one
two-plot module, kitchen, tall tower house, enchanting tower), 8 open.

Everything here is a PROPOSAL; every number is ESTIMATE unless marked USER.

    python -m blockrender scenes/modular-castle/vision.py      (--check: checks only)

Writes out/vision_plots_exploded.png, out/vision_plots_map.png,
out/vision_iso.png (main view), out/vision_rear.png, out/vision_styles.png,
out/vision_gatehouse.png, out/vision_towers.png, out/vision_kitchen.png,
out/vision_fountain.png, out/vision_stable.png, out/vision_enchant.png,
out/vision_front.png and out/vision_materials.md.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
import rooms as R                             # noqa: E402
import enchant_tower_j11 as EJ                # noqa: E402  (option J, 11 x 11, one plot)
import workshop_vault_kit as WV               # noqa: E402
import vision_modules as VM                   # noqa: E402  (v9 one-plot modules)
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

ET = EJ.ET                  # the 11-wide enchant-tower constants

# ---------------------------------------------------------------- plots and wall
PLOT = S.MOD                # USER: plots are 16 x 16
BORDER = 2                  # USER: a 2-block border on every side ...
USABLE = (BORDER, PLOT - 1 - BORDER)   # ... so the usable area is local 2..13 (12 x 12)
RING_OUT = K.WALL_THICK // 2    # USER (v8): the curtain is centred on the plot seam
PLOT_CELL0 = (1, 1)         # castle_site cell of plot (0, 0): the plot grid x/z 24..87
N_PLOTS = 4                 # USER (v9): "make the starting build 64x64" = 4 x 4 plots
PAD_G = 9                   # ESTIMATE: every plot's pad level (one level, lanes level)
PLOT_G = {}                 # per-plot exceptions
LANE = 'gravel'
# plot -> (module key, position name, what). A two-plot module has the same key on
# both plots (a 1 x 2 or 2 x 1 rectangle). Swap entries to rearrange the ward.
PLOT_MAP = {
    (0, 0): ('open_fl', 'Front-left', 'open'),
    (1, 0): ('open_fcl', 'Front, centre-left', 'open'),
    (2, 0): ('court', 'Front, centre-right', 'Gate court behind the gatehouse'),
    (3, 0): ('stable', 'Front-right', 'Horse paddock (stable module)'),
    (0, 1): ('open_l1', 'Row 2, left', 'open'),
    (1, 1): ('workshop', 'Row 2, centre-left', 'Workshop over vault U (12 x 12)'),
    (2, 1): ('fountain', 'Row 2, centre-right', 'Fountain'),
    (3, 1): ('stable', 'Row 2, right', 'Paddock + stable range, 3 stalls'),
    (0, 2): ('open_l2', 'Row 3, left', 'open'),
    (1, 2): ('kitchen', 'Row 3, centre-left', 'Kitchen house'),
    (2, 2): ('tall', 'Row 3, centre-right', 'Tall tower house'),
    (3, 2): ('open_r2', 'Row 3, right', 'open'),
    (0, 3): ('open_bl', 'Back-left', 'open'),
    (1, 3): ('enchant', 'Back, centre-left', 'Enchanting tower (J, 11 x 11)'),
    (2, 3): ('open_bcr', 'Back, centre-right', 'open'),
    (3, 3): ('open_br', 'Back-right', 'open'),
}
MODULE_TITLE = {'court': 'Gate court', 'workshop': 'Workshop over vault U (blacksmith)',
                'fountain': 'Fountain plot', 'stable': 'Stable range (3 stalls) + open paddock',
                'kitchen': 'Kitchen house', 'tall': 'Tall tower house',
                'enchant': 'Enchanting tower (J, 11 x 11)'}
OPEN_IDEAS = {              # ESTIMATE: what an open plot could take later (labels only)
    'open_fl': 'lava house', 'open_fcl': 'store house by the gate',
    'open_l1': 'barracks (left: the push-out side)', 'open_l2': 'great hall (2 plots, with row 4)',
    'open_bl': 'golem vault / storage', 'open_bcr': 'chapel',
    'open_r2': 'armoury or a second stable', 'open_br': 'orchard / bee yard'}
OPEN_KEYS = [k for k in OPEN_IDEAS]
BUILDING_KEYS = ['workshop', 'kitchen', 'tall', 'enchant', 'stable']
DRESS_KEYS = ['court', 'fountain'] + OPEN_KEYS
CW = {'workshop': 'dark', 'kitchen': VM.KITCHEN_CW, 'tall': 'light', 'enchant': '-',
      'stable': '-', 'fountain': VM.FOUNTAIN_CW}


def plot_box(pi, pj):
    """World footprint (x0, x1, z0, z1) of plot (pi, pj), borders included."""
    return S.cell(PLOT_CELL0[0] + pi, PLOT_CELL0[1] + pj)


def plot_g(pi, pj):
    return PLOT_G.get((pi, pj), PAD_G)


def plots_of(key):
    return sorted(p for p, v in PLOT_MAP.items() if v[0] == key)


def union_box(boxes):
    return (min(b[0] for b in boxes), max(b[1] for b in boxes),
            min(b[2] for b in boxes), max(b[3] for b in boxes))


def module_box(key):
    return union_box([plot_box(*p) for p in plots_of(key)])


def usable_box(key):
    """A module's usable area: its plots' box less the 2-block border round
    the outside (a two-plot module has no seam inside: 12 x 28)."""
    x0, x1, z0, z1 = module_box(key)
    return x0 + BORDER, x1 - BORDER, z0 + BORDER, z1 - BORDER


def module_keys():
    out = []
    for p in sorted(PLOT_MAP, key=lambda q: (q[1], q[0])):
        k = PLOT_MAP[p][0]
        if k not in out:
            out.append(k)
    return out


GRID = union_box([plot_box(i, j) for i in range(N_PLOTS) for j in range(N_PLOTS)])
RING = (GRID[0] - RING_OUT, GRID[1] + RING_OUT, GRID[2] - RING_OUT, GRID[3] + RING_OUT)
SIDE_N = RING[1] - RING[0] + 1          # 68: field face to field face
CORNER_PROJ = K.CORNER_SIZE // 2 - RING_OUT     # 2
CORNER_INN = K.CORNER_SIZE // 2 + RING_OUT - 1  # 5
OVERHEAD = 4                # eaves / turrets this far above the pad do not block a lane
TOWER_GROUND_DOOR = True

WALL_G = {'front': 9, 'left': 9, 'right': 9, 'back': 9}   # one g all round
CORNERS = {
    'fl': ([('front', 'start'), ('left', 'start')], 'light'),
    'fr': ([('front', 'end'), ('right', 'start')], 'dark'),
    'br': ([('right', 'end'), ('back', 'end')], 'light'),
    'bl': ([('back', 'start'), ('left', 'end')], 'dark'),
}
MAX_TOWER_GAP = K.MAX_TOWER_GAP     # spec (v4/v5): towers at most 48 apart along a side
SEAM_SIDES = {'left': 'light', 'right': 'dark', 'back': 'dark'}   # seam towers + colourway
SEAM_W = 2 * BORDER         # ESTIMATE: 4 wide = the lane it closes (2 + 2 borders)
SEAM_PROJ = RING_OUT        # ESTIMATE: projects 2 past the field face (the next plots'
                            # borders, like the corner towers), inner face = curtain's
SEAM_AT = N_PLOTS // 2      # on the middle seam of each side (between plots 1 and 2)
CURTAIN_CW = 'light'
GATE_CW = 'light'
GATE_PLOT = (2, 0)          # ESTIMATE: the gatehouse is centred on this plot (front,
                            # centre-right: the left is the push-out side)


def side_cell(side):
    """Origin of the kit frame for a whole side of the ring: u 0..SIDE_N-1
    along the side, d 0..3 the curtain, field face at d 0."""
    rx0, rx1, rz0, rz1 = RING
    return {'front': (rx0, rz0), 'left': (rx0, rz0), 'back': (rx0, rz1 - K.MOD_N + 1),
            'right': (rx1 - K.MOD_N + 1, rz0)}[side]


def corner_cell(key):
    rx0, rx1, rz0, rz1 = RING
    x = rx0 if key[1] == 'l' else rx1 - K.MOD_N + 1
    z = rz0 if key[0] == 'f' else rz1 - K.MOD_N + 1
    return x, z


def corner_walls(key):
    c = corner_cell(key)
    return [(*c, side, end, WALL_G[side]) for side, end in CORNERS[key][0]]


def corner_box(key):
    side, end = CORNERS[key][0][0]
    return K.corner_box(*corner_cell(key), side, end, CORNER_INN, CORNER_PROJ)


def seam_u(side):
    """u of the middle seam along a side (the first column of plot SEAM_AT)."""
    base = RING[0] if side in ('front', 'back') else RING[2]
    return GRID[0 if side in ('front', 'back') else 2] + SEAM_AT * PLOT - base


def seam_box(side):
    P, _ = K.frame(*side_cell(side), side)
    u = seam_u(side)
    return K._bbox([P(uu, d) for uu in (u - BORDER, u + BORDER - 1)
                    for d in (-SEAM_PROJ, K.WALL_THICK - 1)])


def gate_cell():
    return plot_box(*GATE_PLOT)[0], RING[2]


def tower_centres(side):
    """Positions along the side (u) of every tower on it: the two corners,
    a seam tower, the gatehouse."""
    us = [CORNER_INN - (CORNER_INN + CORNER_PROJ + 1) / 2 + 0.5,
          SIDE_N - 1 - (CORNER_INN - (CORNER_INN + CORNER_PROJ + 1) / 2 + 0.5)]
    if side in SEAM_SIDES:
        us.append(seam_u(side) - 0.5)          # centre of u - 2 .. u + 1
    if side == 'front':
        gb = K.gatehouse_box(*gate_cell())
        us.append((gb[0] + gb[1]) / 2 + 0.5 - RING[0])
    return sorted(us)


def spacing():
    """{side: (centres, largest gap)}; the spec's limit is MAX_TOWER_GAP."""
    out = {}
    for side in ('front', 'left', 'right', 'back'):
        us = tower_centres(side)
        out[side] = (us, max(b - a for a, b in zip(us, us[1:])))
    return out


# ---------------------------------------------------------------- outside (ESTIMATE)
HILL = dict(CREST_X=(44, 68), CREST_Z=58, HILL_R=58)   # ESTIMATE: castle_site's hill moved
                            # under the 4 x 4 ward and widened (crown 14 above the foot)
SITE = (-20, 108, -6, 108)  # site ground x0, x1, z0, z1 (towers, farm, ramp, staked push)
FARM = ('crop', 24, -2, 4, 'dark')  # farm_kit module outside the front-left, by the road
PUSH_SIDE = 'left'          # spec growth: push one side out ...
PUSH = 2 * PLOT             # ... by 2 plots (32)
STAKE_EVERY = 8
RAMP_W = K.ARCH_W              # approach ramp as wide as the gate passage (v2: 4)
TREES = [(-14, 4), (-6, -2), (8, 2), (44, -4), (84, 2), (98, 6), (104, 20), (102, 44),
         (104, 70), (100, 96), (84, 104), (60, 106), (30, 104), (6, 100), (-16, 96),
         (-17, 80), (-8, 10), (96, -3), (104, 102), (14, 104)]
COURT_PATH_X = (6, 5 + K.ARCH_W)   # main route: gate passage straight back through the court
                            # (plot-local x; v2: 6..9 = the 4-wide passage)

# ---------------------------------------------------------------- render settings
SCALE = 16                  # px per block, main and rear views
MAIN_PITCH = 46
MAIN_CLIP = {'x': (SITE[0], SITE[1]), 'z': (SITE[2], SITE[3])}
REAR_CLIP = {'x': (12, SITE[1]), 'z': (12, SITE[3])}
CLOSE_SCALE = 26
EXPLODE_GAP = 8
EXPLODE_DEPTH = 4
EXPLODE_SCALE = 20
MAP_SCALE = 30
BIG_LABEL = 40
MAIN_LABEL = 32
PAD = 2
TILE_W = 1500
TILE_RENDER = 2600
TILE_LABEL = 40
STYLE_WORKSHOP_SCALE = 30
OUT = 'out'


def pal(cw):
    return K.PALETTES[cw]


def P2W(p, lx, lz):
    x0, _, z0, _ = plot_box(*p)
    return x0 + lx, z0 + lz


def M2W(key, lx, lz):
    x0, _, z0, _ = module_box(key)
    return x0 + lx, z0 + lz


def gap(a, b):
    dx = max(a[0] - b[1], b[0] - a[1]) - 1
    dz = max(a[2] - b[3], b[2] - a[3]) - 1
    return max(dx, dz)


class Owner:
    """Attribute every block to the module whose builder placed it last."""

    def __init__(self, w):
        self.w, self.of = w, {}

    def run(self, key, fn, *a, **k):
        before = dict(self.w.blocks)
        out = fn(*a, **k)
        for pos, b in self.w.blocks.items():
            if before.get(pos) is not b:
                self.of[pos] = key
        return out


# ---------------------------------------------------------------- placing modules
TERRAIN = ('grass_block', 'dirt', 'dirt_path', 'gravel', 'farmland', 'water', 'coarse_dirt')


def put_module(w, key, src, g0, keep=None):
    """Copy a module drawn in its module-local frame (x 0..15 / 0..31 from the
    module's -x / -z corner, walking level g0) onto its plot(s). Blocks low
    in a border (pad level up to OVERHEAD above it) are trimmed: borders are
    lanes. Returns (map local point -> world point, trimmed count)."""
    x0, x1, z0, z1 = module_box(key)
    ux0, ux1, uz0, uz1 = [v - o for v, o in zip(usable_box(key), (x0, x0, z0, z0))]
    g = plot_g(*plots_of(key)[0])
    dy = g - g0
    trimmed = 0
    for (x, y, z), b in src.items():
        if keep is not None and not keep((x, y, z), b):
            continue
        inside = ux0 <= x <= ux1 and uz0 <= z <= uz1
        if not inside and (g0 - 1 <= y < g0 + OVERHEAD):
            trimmed += 1
            continue
        w.put(x0 + x, y + dy, z0 + z, b.name, **b.props)

    def pt(q):
        return (x0 + q[0], q[1] + dy, z0 + q[2])
    return pt, trimmed


WORKSHOP_KEY = 'ore'        # which workshop_vault_kit variant the workshop plot takes:
                            # 'ore' (blacksmith, the v10 vision) or 'stone' (stonemason)


def workshop_module(w, g, key=None):
    """The 12 x 12 workshop (vision_modules.workshop12, variant key, default
    WORKSHOP_KEY) on its plot, door -z onto the lane by the gate court's
    crossroads; its 16 x 16 vault fills the plot underground."""
    src, info = VM.workshop12(WORKSHOP_KEY if key is None else key)
    lines, bad = VM.check_workshop12(src, info)
    g0 = info['g']
    lo = min(p[1] for p in src.blocks) + g - g0
    x0, x1, z0, z1 = module_box('workshop')
    w.clear(x0, lo, z0, x1, g - 1, z1)
    pt, trimmed = put_module(w, 'workshop', src, g0)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, 'grass_block')
    return dict(info, g=g, pt=pt, trimmed=trimmed, low=lo, check=(lines, bad),
                box=_wbox(pt, info['box']), door=pt(info['door']),
                vault=(x0, x1, z0, z1), ridge_w=info['ridge'] + g - g0,
                top=max(p[1] for p in src.blocks) + g - g0)


def _wbox(pt, b):
    a, c = pt((b[0], 0, b[2])), pt((b[1], 0, b[3]))
    return a[0], c[0], a[2], c[2]


def kitchen_module(w, g):
    src, info = VM.kitchen_house()
    pt, trimmed = put_module(w, 'kitchen', src, info['g'])
    return dict(info, g=g, pt=pt, trimmed=trimmed, box=_wbox(pt, info['box']),
                door=pt(info['door']), top=info['ridge'] + g - info['g'])


def stable_module(w, g):
    src, info = VM.stable_paddock()
    pt, trimmed = put_module(w, 'stable', src, info['g'])
    return dict(info, g=g, pt=pt, trimmed=trimmed, box=_wbox(pt, info['box']),
                door=pt(info['door']), top=info['ridge'] + g - info['g'],
                fence_w=_wbox(pt, info['fence']))


def fountain_module(w, g):
    src, info = VM.fountain_plot()
    pt, trimmed = put_module(w, 'fountain', src, info['g'])
    return dict(info, g=g, pt=pt, trimmed=trimmed)


def open_module(w, key, g):
    notch = notch_cells()
    p = plots_of(key)[0]
    skip = {(x - plot_box(*p)[0], z - plot_box(*p)[2]) for x, z in notch}
    src, info = VM.open_plot(skip=skip)
    pt, trimmed = put_module(w, key, src, info['g'])
    return dict(info, g=g, pt=pt, notch=bool(skip & {(x, z) for x in range(2, 14)
                                                     for z in range(2, 14)}))


ENCHANT_SHIFT = (1, 1)      # module (x, z) -> plot local: octagon x 2..12, z 3..13,
                            # the door's lantern posts at z 2


def enchant_module(w, g):
    """Enchanting tower J, 11 x 11 (enchant_tower_j11.build), door -z onto
    the lane in front of its plot: its own 16 x 16 plinth, yard, steps and
    grass are left out (the pad replaces them); kept: the octagon from its
    footing up and everything from the walking level up (door posts, eaves)."""
    src, info = EJ.build()
    gl = ET.walk_y(0)
    cells = set(ET.CELLS)
    sx, sz = ENCHANT_SHIFT
    sub = World()
    for (x, y, z), b in src.items():
        if b.name in TERRAIN or z < 1:
            continue
        if (x, z) in cells or (y >= gl and ET.X0 - 1 <= x <= ET.X1 + 1 and z <= ET.Z1 + 1):
            sub.put(x + sx, y, z + sz, b.name, **b.props)
    pt, trimmed = put_module(w, 'enchant', sub, gl)

    def at(q):
        return pt((q[0] + sx, q[1], q[2] + sz))
    top = max(p[1] for p in sub.blocks) + g - gl
    x0, x1 = ET.X0 + sx, ET.X1 + sx
    z0, z1 = ET.Z0 + sz, ET.Z1 + sz
    a, c = pt((x0, 0, z0)), pt((x1, 0, z1))
    return dict(info, g=g, at=at, top=top, dy=g - gl, trimmed=trimmed,
                box=(a[0], c[0], a[2], c[2]),
                door=at((ET.XM + 0.5, gl + 1, ET.Z0)),
                table=at((EJ.TABLE[0] + 0.5, EJ.TABLE[1] + 0.5, EJ.TABLE[2] + 0.5)))


# ---------------------------------------------------------------- site, ring, plots
def build_site():
    """castle_site's hill (natural_ground), its crest moved under the 4 x 4
    ward and widened (HILL), on the whole SITE."""
    for k, v in HILL.items():
        setattr(S, k, v)
    w = World()
    ground = {}
    x0, x1, z0, z1 = SITE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g = S.natural_ground(x, z)
            ground[(x, z)] = g
            S._column(w, x, z, g)
    return w, ground


def stake_push(w, ground):
    """Stake the next growth step: the left side pushed out PUSH. Dashed
    strips where the lengthened front and back curtains and the new left
    curtain will stand, dashed 8 x 8 outlines with fence posts for the two
    new corner towers, posts along the new field faces."""
    rx0, rx1, rz0, rz1 = RING
    X0 = rx0 - PUSH
    lo, hi = -CORNER_PROJ, CORNER_INN
    old_l = rx0 + lo
    T = K.WALL_THICK

    def mark(x, z, post=False):
        g = ground.get((x, z))
        if g is None:
            return
        b = w.get(x, g - 1, z)
        if b is None or b.name not in ('grass_block', S.GRID_MARK) or w.get(x, g, z) is not None:
            return
        w.put(x, g - 1, z, S.GRID_MARK)
        if post:
            w.put(x, g, z, 'oak_fence')
            w.put(x, g + 1, z, 'oak_fence')
    strip = set()
    for x in range(X0 + hi + 1, old_l):
        for d in range(T):
            strip |= {(x, rz0 + d), (x, rz1 - d)}
    for z in range(rz0 + hi + 1, rz1 - hi):
        for d in range(T):
            strip.add((X0 + d, z))
    for x, z in strip:
        mark(x, z)
    towers = []
    for zc in (rz0, rz1):
        tx0, tx1 = X0 + lo, X0 + hi
        tz0, tz1 = (zc + lo, zc + hi) if zc == rz0 else (zc - hi, zc - lo)
        towers.append((tx0, tx1, tz0, tz1))
        for x, z in K.perimeter(tx0, tx1, tz0, tz1):
            mark(x, z, post=x in (tx0, tx1) and z in (tz0, tz1))
    for x in range(X0 + hi + STAKE_EVERY, old_l, STAKE_EVERY):
        for z in (rz0, rz1):
            mark(x, z, post=True)
    for z in range(rz0 + hi + STAKE_EVERY, rz1 - hi, STAKE_EVERY):
        mark(X0, z, post=True)
    return dict(X0=X0, towers=towers)


def ring_skip():
    return [corner_box(k) for k in CORNERS] + [seam_box(s) for s in SEAM_SIDES] + \
        [K.gatehouse_box(*gate_cell())]


def seam_tower(w, side, g, p, ground):
    """Seam tower on the middle seam of a side (v9, ESTIMATE): 4 wide (the 2
    + 2 borders of the lane it closes), from 2 past the field face to the
    curtain's inner face (local d -2..3), so in borders only. 2 storeys,
    deck at g + 12 with merlons; the walk passes through 2 x 3 doors; a
    2-wide ground door in its inner face at the end of the lane. Accents
    as the kit's interval tower: A on the door surrounds, B a string course
    at the deck."""
    a, b = p['a'], p['b']
    P, out = K.frame(*side_cell(side), side)
    box = seam_box(side)
    x0, x1, z0, z1 = box
    K.foundation(w, ground, [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)],
                 g, batter=K._VEC[out])
    top = K._tower_shell(w, box, g, K.TOWER_STOREYS, out)
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    K.band(w, x0, x1, z0, z1, top, b['full'])
    S.crenellate(w, x0, x1, z0, z1, top + 1)
    for x, z in K.perimeter(x0, x1, z0, z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, K.TRIM_SLAB)
    u = seam_u(side)
    walk = g + K.WALL_WALK
    doors = []
    for uf, st in ((u - BORDER, -1), (u + BORDER - 1, 1)):
        K._walk_door(w, P, uf, g)
        jx, jz = P(uf, 0)
        for y in range(walk, walk + K.WALK_DOOR_H):
            w.put(jx, y, jz, a['full'])
        for d in (0, 1, 2):
            hx, hz = P(uf, d)
            w.put(hx, walk + K.WALK_DOOR_H, hz, a['full'])
        dx_, dz_ = P(uf + 0.5 * st, 1.5)
        doors.append((dx_ + 0.5, walk + 1.5, dz_ + 0.5))
    inner = K.WALL_THICK - 1
    fdir = K._INV[out]
    for uu, hinge in ((u - 1, 'left'), (u, 'right')):
        x, z = P(uu, inner)
        w.clear(x, g, z, x, g + 1, z)
        w.door(x, g, z, K.DOOR, facing=fdir, hinge=hinge)
        w.put(x, g + 2, z, a['full'])
    ox, oz = K._VEC[out]
    fx, fz = P(u, -SEAM_PROJ)
    K.banner(w, fx + ox, top - 2, fz + oz, K._INV[out])
    gx, gz = P(u, inner)
    lx, lz = P(u, inner + 1)
    return dict(box=box, top=top, g=g, doors=doors, side=side,
                ground_door=(gx + 0.5 - (0.5 if side in ('front', 'back') else 0), g + 1,
                             gz + 0.5 - (0.5 if side in ('left', 'right') else 0)),
                lane=(lx, lz), inward=(-ox, -oz), at=(fx + 0.5, top - 3, fz + 0.5))


def build_ring(w, ground, own, info):
    cp = pal(CURTAIN_CW)
    skip = ring_skip()
    info['curtain'] = {}
    for side in ('front', 'back', 'left', 'right'):
        info['curtain'][side] = own.run('curtain', K.curtain, w, *side_cell(side),
                                        WALL_G[side], cp, side, u0=0, u1=SIDE_N - 1,
                                        skip=skip, ground=ground)
    gx0, gz0 = gate_cell()
    gbox = K.gatehouse_box(gx0, gz0)
    gg = WALL_G['front']
    own.run('gate', K.foundation, w, ground,
            [(x, z) for x in range(gbox[0], gbox[1] + 1) for z in range(gbox[2], gbox[3] + 1)],
            gg)
    info['gate'] = own.run('gate', K.gatehouse, w, gx0, gz0, gg, pal(GATE_CW))
    for side, cw in SEAM_SIDES.items():
        info[f'seam_{side}'] = own.run(f'seam_{side}', seam_tower, w, side, WALL_G[side],
                                       pal(cw), ground)
    bcs = border_cells()
    for k, (walls, cw) in CORNERS.items():
        ws = corner_walls(k)
        gs = [wl[4] for wl in ws]
        n = K.TOWER_STOREYS + (max(gs) - min(gs)) // K.STOREY
        info[f'corner_{k}'] = own.run(f'corner_{k}', K.corner_tower, w, ws, pal(cw), n=n,
                                      ground=ground, inn=CORNER_INN, proj=CORNER_PROJ,
                                      ground_door=TOWER_GROUND_DOOR)
        bx = corner_box(k)       # the base batter's stair ring stops at the usable areas
        for (x, y, z), kk in list(own.of.items()):
            if kk == f'corner_{k}' and not in_box(x, z, bx) and y >= PAD_G and \
                    plot_at(x, z) is not None and (x, z) not in bcs:
                w.remove(x, y, z)


def border_cells():
    """{(x, z): plot} of every border cell (lane or under a wall), less the
    borders between two plots of the same module (usable)."""
    out = {}
    for p, (key, _, _) in PLOT_MAP.items():
        x0, x1, z0, z1 = plot_box(*p)
        ux0, ux1, uz0, uz1 = usable_box(key)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (ux0 <= x <= ux1 and uz0 <= z <= uz1):
                    out[(x, z)] = p
    return out


def plot_pads(w, ground, own):
    for p in sorted(PLOT_MAP, key=lambda q: -plot_g(*q)):
        x0, x1, z0, z1 = plot_box(*p)
        own.run('pads', S.plinth, w, ground, x0, x1, z0, z1, plot_g(*p), top='grass_block',
                band='grass_block', buttress=0)
    own.run('pads', paint_lanes, w, ground)


def paint_lanes(w, ground):
    for (x, z), p in border_cells().items():
        g = plot_g(*p)
        b = w.get(x, g - 1, z)
        if (b is None or b.name in ('grass_block', 'dirt_path')) and w.get(x, g, z) is None:
            w.put(x, g - 1, z, LANE)


def build():
    w, ground = build_site()
    own = Owner(w)
    info = {}
    plot_pads(w, ground, own)
    build_ring(w, ground, own, info)
    g = PAD_G
    x, z = P2W(plots_of('tall')[0], 0, 0)
    info['tall'] = own.run('tall', K.tower_house, w, x, z, g, pal(CW['tall']), K.TALL,
                           door='-z')
    info['workshop'] = own.run('workshop', workshop_module, w, g)
    info['kitchen'] = own.run('kitchen', kitchen_module, w, g)
    info['enchant'] = own.run('enchant', enchant_module, w, g)
    info['stable'] = own.run('stable', stable_module, w, g)
    info['fountain'] = own.run('fountain', fountain_module, w, g)
    for k in OPEN_KEYS:
        info[k] = own.run(k, open_module, w, k, g)
    info['court'] = own.run('court', court_plot, w, ground, info)
    own.run('pads', paint_lanes, w, ground)
    own.run('yard', yard, w, ground, info)

    def outside():
        gbox = info['gate']['box']
        zend = S.ramp(w, ground, info['gate']['gate'][0], gbox[2] - 1, WALL_G['front'],
                      width=RAMP_W, path_to=SITE[2] + 2)
        ax = info['gate']['gate'][0]
        for x in (ax - 1, ax + RAMP_W):
            for z in (zend - 1, 4):
                gg = ground[(x, z)]
                if w.get(x, gg, z) is None:
                    K.lantern_post(w, x, gg, z)
        info['push'] = stake_push(w, ground)
    own.run('site', outside)
    key, fx, fz, fg, fcw = FARM
    own.run('farm', S.plinth, w, ground, fx, fx + 15, fz, fz + 15, fg, top='grass_block')
    info['farm'] = own.run('farm', F.MODULES[key][0], w, fx, fz, fg, pal(fcw))
    rx0, rx1, rz0, rz1 = RING
    keep = [(rx0 - 6, rx1 + 6, rz0 - 6, rz1 + 6), (fx - 2, fx + 17, SITE[2], rz0),
            (SITE[0], rx0, rz0 - 6, rz1 + 6)]
    for i, (tx, tz) in enumerate(TREES):
        if any(a - 3 <= tx <= b + 3 and c - 3 <= tz <= d + 3 for a, b, c, d in keep):
            continue
        gg = ground.get((tx, tz))
        b = w.get(tx, gg - 1, tz) if gg is not None else None
        if b is None or b.name != 'grass_block':
            continue
        S.tree(w, tx, gg, tz, trunk=4 + i % 2, r=2)
    K.weather(w)
    return w, ground, info, own


# ---------------------------------------------------------------- dressing
def court_plot(w, ground, info):
    """Gate plot: the gate court behind the gatehouse (lantern posts, stores,
    hitching rail, the 3-wide main route from the passage to the lane)."""
    g = plot_g(*GATE_PLOT)
    gz1 = info['gate']['box'][3]
    for lx, lz in ((3, 5), (12, 5), (3, 12), (12, 12)):    # symmetric about the gate (v2)
        x, z = M2W('court', lx, lz)
        K.lantern_post(w, x, g, z)
    K.stores(w, *M2W('court', 2, 8), g, ['Bh', 'hb', 'B.'])
    K.stores(w, *M2W('court', 12, 8), g, ['bB', 'hH'])
    for lx in (3, 4, 5):
        x, z = M2W('court', lx, 13)
        w.put(x, g, z, 'oak_fence')
    x0, _ = M2W('court', COURT_PATH_X[0], 0)
    zl = usable_box('court')[3]
    S.path(w, ground, [(x0, gz1 + 1), (x0, zl - 1)], width=COURT_PATH_X[1] - COURT_PATH_X[0] + 1)
    return dict(path=(x0 + 1.5, g, zl - 3.5))


def yard(w, ground, info):
    """Short paths from the doors to the lane in front."""
    t = info['tall']
    tx = int(t['door'][0]) if t.get('door') else t['box'][0] + 3
    S.path(w, ground, [(tx - 1, t['box'][2] - 1), (tx - 1, usable_box('tall')[2])], width=2)
    k = info['kitchen']
    S.path(w, ground, [(int(k['door'][0]), k['box'][2] - 1),
                       (int(k['door'][0]), usable_box('kitchen')[2])], width=1)


# ---------------------------------------------------------------- checks
RING_KEYS = ['curtain', 'gate'] + [f'corner_{k}' for k in CORNERS] + \
    [f'seam_{s}' for s in SEAM_SIDES]
CHECK_KEYS = BUILDING_KEYS + DRESS_KEYS


def plot_at(x, z):
    for p in PLOT_MAP:
        x0, x1, z0, z1 = plot_box(*p)
        if x0 <= x <= x1 and z0 <= z <= z1:
            return p
    return None


def in_box(x, z, b):
    return b[0] <= x <= b[1] and b[2] <= z <= b[3]


def notch_cells():
    out = set()
    for k in CORNERS:
        x0, x1, z0, z1 = corner_box(k)
        out |= {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    return out


def check_plots(w, own, info):
    """Plot check. For every module, each block above the pad is sorted:
    usable (the rule) / own border / overhang (own border, OVERHEAD+ up) /
    another plot's border / another plot's usable area / outside the grid;
    underground blocks against the module's plots. Ring pieces: walls only
    in borders (corner towers' notches noted). Lanes clear, 3 clear in front
    of every tower ground door, the walk all round, tower spacing.
    Returns (rows, fails, warns, notes)."""
    fails, warns, notes, rows = [], [], [], []
    for key in CHECK_KEYS:
        ps = plots_of(key)
        g = plot_g(*ps[0])
        ub, mb = usable_box(key), module_box(key)
        blocks = [p for p, k in own.of.items() if k == key and w.get(*p) is not None]
        if not blocks:
            continue
        cat = {'usable': [], 'border': [], 'overhang': [], 'nb_border': [], 'nb_usable': [],
               'out': [], 'under_out': []}
        low = {(x, z) for (x, y, z) in blocks if g <= y < g + OVERHEAD}
        for (x, y, z) in blocks:
            if y < g - 2:
                if not in_box(x, z, mb):
                    cat['under_out'].append((x, y, z))
                continue
            if y < g:
                continue
            if in_box(x, z, ub):
                cat['usable'].append((x, y, z))
            elif in_box(x, z, mb):
                cat['overhang' if (x, z) not in low else 'border'].append((x, y, z))
            else:
                p = plot_at(x, z)
                if p is None:
                    cat['out'].append((x, y, z))
                else:
                    px0, px1, pz0, pz1 = plot_box(*p)
                    inner = (px0 + BORDER <= x <= px1 - BORDER and
                             pz0 + BORDER <= z <= pz1 - BORDER)
                    cat['nb_usable' if inner else 'nb_border'].append((x, y, z))
        rows.append((key, ps, {k: len(v) for k, v in cat.items() if v}))

        def cols(v):
            c = sorted({(x, z) for x, _, z in v})
            return f'{len(c)} columns {c[:4]}{" ..." if len(c) > 4 else ""}'
        if cat['nb_usable']:
            fails.append(f'{key}: {len(cat["nb_usable"])} blocks in ANOTHER plot\'s usable area '
                         f'({cols(cat["nb_usable"])})')
        if cat['nb_border']:
            warns.append(f'{key}: {len(cat["nb_border"])} blocks in another plot\'s border '
                         f'({cols(cat["nb_border"])})')
        if cat['border']:
            warns.append(f'{key}: {len(cat["border"])} blocks in its own border, outside the '
                         f'usable area ({cols(cat["border"])})')
        if cat['out']:
            fails.append(f'{key}: {len(cat["out"])} blocks outside the plot grid '
                         f'({cols(cat["out"])})')
        if cat['overhang']:
            notes.append(f'{key}: {len(cat["overhang"])} blocks of eaves / turrets overhang its '
                         f'own border at {OVERHEAD}+ above the pad ({cols(cat["overhang"])}); '
                         'nothing stands in the lane')
        if cat['under_out']:
            warns.append(f'{key}: {len(cat["under_out"])} blocks underground outside its plots '
                         f'({cols(cat["under_out"])})')
        tr = info.get(key, {}).get('trimmed') if isinstance(info.get(key), dict) else None
        if tr:
            notes.append(f'{key}: {tr} blocks of the module trimmed off its border at lane '
                         'level (door torches, aprons)')
    bc = border_cells()
    notch = notch_cells()
    gp = plot_box(*GATE_PLOT)
    for k in RING_KEYS:
        cs = {(x, z) for (x, y, z), kk in own.of.items() if kk == k and y >= PAD_G and
              plot_at(x, z) is not None and w.get(x, y, z) is not None}
        bad = sorted(c for c in cs if c not in bc)
        if not bad:
            if k.startswith('seam_'):
                notes.append(f'{k}: {len(cs)} columns, all in borders')
            continue
        if k.startswith('corner_'):
            nb = [c for c in bad if c not in notch]
            notes.append(f'{k}: {len(bad) - len(nb)} columns in the 2 x 2 usable notch of the '
                         'corner plot (kept clear)')
            bad = nb
        elif k == 'gate':
            ins = [c for c in bad if in_box(*c, gp)]
            zs = sorted({z for _, z in ins})
            notes.append(f'gate: {len(ins)} columns of the body\'s inner rows (z {zs[0]}..'
                         f'{zs[-1]}) on the gate plot\'s usable area: the gate plot\'s building')
            bad = [c for c in bad if c not in ins]
        if bad:
            fails.append(f'{k}: {len(bad)} columns outside the borders {bad[:5]}')
    for key in BUILDING_KEYS + DRESS_KEYS:
        hit = {(x, z) for (x, y, z), kk in own.of.items() if kk == key and (x, z) in notch
               and y >= PAD_G and w.get(x, y, z) is not None}
        if hit:
            fails.append(f'{key}: {len(hit)} columns in a corner tower\'s footprint')
    gx0, gx1, gz0, gz1 = GRID
    lane_hits = {}
    for (x, z), p in bc.items():
        if not (gx0 + BORDER <= x <= gx1 - BORDER and gz0 + BORDER <= z <= gz1 - BORDER):
            continue
        g = plot_g(*p)
        for y in range(g, g + 3):
            b = w.get(x, y, z)
            if b is not None:
                lane_hits.setdefault(own.of.get((x, y, z), '?'), set()).add((x, z))
                break
    for k, v in sorted(lane_hits.items()):
        if k == 'site':
            continue
        warns.append(f'lane blocked by {k}: {len(v)} columns {sorted(v)[:4]}'
                     f'{" ..." if len(v) > 4 else ""}')
    for k in CORNERS:
        ci = info[f'corner_{k}']
        lx, lz = ci['lane']
        dx, dz = lx - int(ci['ground_door'][0]), lz - int(ci['ground_door'][2])
        if not all(w.get(lx + i * dx, y, lz + i * dz) is None for i in range(3)
                   for y in (ci['g'], ci['g'] + 1)):
            fails.append(f'corner_{k}: not 3 clear in front of its ground door ({lx}, {lz})')
    for s in SEAM_SIDES:
        si = info[f'seam_{s}']
        lx, lz = si['lane']
        dx, dz = si['inward']
        P, _ = K.frame(*side_cell(s), s)
        u = seam_u(s)
        cellsd = [P(uu, K.WALL_THICK + i) for uu in (u - 1, u) for i in range(3)]
        if not all(w.get(x, y, z) is None for x, z in cellsd for y in (si['g'], si['g'] + 1)):
            fails.append(f'seam_{s}: not 3 clear in front of its ground door')
    tb = [corner_box(k) for k in CORNERS] + [info['gate']['box']] + \
        [seam_box(s) for s in SEAM_SIDES]
    for side in ('front', 'back', 'left', 'right'):
        P, _ = K.frame(*side_cell(side), side)
        walk = WALL_G[side] + K.WALL_WALK
        for u in range(SIDE_N):
            for d in K.WALK_ROWS:
                x, z = P(u, d)
                if K._inside(x, z, tb):
                    continue
                if w.get(x, walk - 1, z) is None or not all(
                        R.passable(w, (x, y, z)) for y in (walk, walk + 1)):
                    fails.append(f'walk blocked at {(x, walk, z)} ({side})')
    doors = [q for k in CORNERS for q in info[f'corner_{k}']['doors']] + \
        [q for s in SEAM_SIDES for q in info[f'seam_{s}']['doors']]
    for q in doors:
        x, y, z = int(q[0]), int(q[1] - 1.5), int(q[2])
        if not all(R.passable(w, (x, yy, z)) for yy in range(y, y + K.WALK_DOOR_H)):
            fails.append(f'walk door blocked at {(x, y, z)}')
    for s in SEAM_SIDES:                          # the walk passes through each seam tower
        P, _ = K.frame(*side_cell(s), s)
        walk = WALL_G[s] + K.WALL_WALK
        u = seam_u(s)
        for uu in range(u - BORDER, u + BORDER):
            for d in K.WALK_ROWS:
                x, z = P(uu, d)
                if w.get(x, walk - 1, z) is None or not all(
                        R.passable(w, (x, y, z)) for y in (walk, walk + 1, walk + 2)):
                    fails.append(f'seam_{s}: walk blocked inside at {(x, walk, z)}')
    for side, (us, mx) in spacing().items():
        line = f'{side}: towers at u {[round(u, 1) for u in us]}, largest gap {mx:g}'
        (notes if mx <= MAX_TOWER_GAP else fails).append(
            f'tower spacing {line} (limit {MAX_TOWER_GAP})')
    return rows, fails, warns, notes


def check_modules(w, info):
    """Module checks: the workshop's chains / vault (workshop_vault_kit.check_u
    on the 12 x 12 layout), the stable's stalls and footprint, the paddock
    fence clear of the corner tower's door path, the enchanting tower
    (enchant_tower_j11.check ran in build), the fountain and kitchen in their
    usable areas. Returns failures."""
    fails = []
    lines, bad = info['workshop']['check']
    print('workshop (12 x 12 over vault U):')
    print('\n'.join(lines))
    fails += [f'workshop: {b}' for b in bad]
    st = info['stable']
    ub = usable_box('stable')
    pb = plot_box(*plots_of('stable')[1])
    x0, x1, z0, z1 = st['box']
    ok = pb[0] + BORDER <= x0 and x1 <= pb[1] - BORDER and pb[2] + BORDER <= z0 and \
        z1 <= pb[3] - BORDER
    fx0, fx1, fz0, fz1 = st['fence_w']
    fr = info['corner_fr']
    door_z = int(fr['ground_door'][2])
    print(f'stable: {x1 - x0 + 1} x {z1 - z0 + 1} at x {x0}..{x1}, z {z0}..{z1} '
          f'({"inside" if ok else "NOT inside"} one plot\'s usable area {pb}); '
          f'{st["n_stalls"]} stalls; paddock fence x {fx0}..{fx1}, z {fz0}..{fz1} '
          f'(corner tower door row z {door_z} {"clear" if door_z < fz0 else "INSIDE"})')
    if not ok:
        fails.append('stable: building not inside one plot\'s usable area')
    if st['n_stalls'] != VM.ST_STALLS:
        fails.append(f'stable: {st["n_stalls"]} stalls')
    if door_z >= fz0:
        fails.append('stable: paddock fence over the corner tower\'s door path')
    if not (ub[0] <= fx0 and fx1 <= ub[1] and ub[2] <= fz0 and fz1 <= ub[3]):
        fails.append('stable: paddock outside the module\'s usable area')
    e = info['enchant']
    eb = e['box']
    pe = usable_box('enchant')
    print(f'enchanting tower: octagon {eb[1] - eb[0] + 1} x {eb[3] - eb[2] + 1} at x '
          f'{eb[0]}..{eb[1]}, z {eb[2]}..{eb[3]} in usable {pe}; {e["shelves"]} shelves')
    if not (pe[0] <= eb[0] and eb[1] <= pe[1] and pe[2] <= eb[2] and eb[3] <= pe[3]):
        fails.append('enchant: octagon outside the usable area')
    return fails


# ---------------------------------------------------------------- labels
ACCENT_RULE = {
    'tower house': 'quoins + crown',
    'gatehouse': 'arch + machicolations',
    'curtain': 'coping only',
    'corner tower': 'base batter + merlon caps',
    'seam tower': 'door surrounds (A) + deck string course (B)',
    'stable': 'base course + stone gable ends (no accents)',
    'enchanting tower': 'diorite vertex quoins, string courses, sills; purple glass + amethyst',
    'workshop': 'corner quoins + window lintels',
    'kitchen': 'door surrounds + chimney cap (A), window sills (B)',
    'fountain': 'basin and bowl coping (A)',
}


def main_labels(info, ground):
    t, en, gt, st, ws, kt, fo = (info[k] for k in ('tall', 'enchant', 'gate', 'stable',
                                                    'workshop', 'kitchen', 'fountain'))
    fl, fr = info['corner_fl'], info['corner_fr']
    sl = info['seam_left']
    push = info['push']
    nt = push['towers'][0]
    farm = info['farm']
    X0 = push['X0']
    rx0, rx1, rz0, rz1 = RING
    gx0, gx1, gz0, gz1 = GRID
    walk = WALL_G['front'] + K.WALL_WALK
    o1, o2 = info['open_fl'], info['open_fcl']
    zmid = (rz0 + rz1) // 2
    return [
        L('Corner tower 8 x 8 centred on the corner seam crossing',
          (fl['box'][0] + 2, fl['top'] - 2, fl['box'][2]), 'left'),
        L(f'Curtain 4 thick centred on the plot seams; ring {SIDE_N} x {SIDE_N}, walk at {walk}',
          (rx0 + 10.5, walk + 2, rz0), 'left'),
        L(f'Growth staked: left side pushed out {PUSH} (2 plots)',
          (X0 + 1.5, ground[(X0 + 1, zmid + 10)] + 0.1, zmid + 10.5), 'left'),
        L('New corner tower staked (8 x 8)',
          ((nt[0] + nt[1]) / 2 + 0.5, ground[(nt[0] + 3, nt[2])] + 1, nt[2]), 'left'),
        L('Seam tower on the left side\'s middle seam (4 wide, in borders only)',
          (sl['box'][0], sl['top'] - 3, (sl['box'][2] + sl['box'][3]) / 2 + 0.5), 'left'),
        L('Enchanting tower J, 11 x 11: 1 plot', en['at']((ET.XM + 0.5, EJ.J.TOP + 2, ET.Z0 + 2)),
          'left'),
        L('Kitchen house: 1 plot (replaces the short tower house)',
          (kt['box'][0] + 0.5, kt['top'] - 3, (kt['box'][2] + kt['box'][3]) / 2), 'left'),
        L('Workshop over vault U, 12 x 12: 1 plot', (ws['box'][0], ws['g'] + 3,
                                                     ws['box'][2] + 4.5), 'left'),
        L('Open plot (staked): lava house later?', (*o1['pt']((8.0, PAD_G, 8.0))[:1], PAD_G,
                                                    o1['pt']((8.0, 0, 8.0))[2]), 'left'),
        L('Open plot: store house by the gate?', (o2['pt']((8.0, 0, 8.0))[0], PAD_G,
                                                  o2['pt']((8.0, 0, 8.0))[2]), 'right'),
        L('Lanes: the plots\' 2-block borders, 4 wide (gravel)',
          (gx0 + PLOT + 0.5, PAD_G, gz0 + PLOT - 6.5), 'left'),
        L('Crop farm module outside, by the gate road',
          farm['at'] if farm.get('at') else (FARM[1] + 8, FARM[3], FARM[2]), 'left'),
        L('Approach ramp', (gt['gate'][0] + 1.5, 6, gt['box'][2] - 4), 'right'),
        L('Gatehouse, centred on the gate plot (front, centre-right)',
          (gt['box'][1] - 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L('Gate court: the route runs on to the fountain', info['court']['path'], 'right'),
        L('Fountain plot (replaces the well)', fo['pt'](fo['bowl']), 'right'),
        L('Tall tower house: 1 plot, on the main axis', (t['box'][0] + 4, t['top'] + 0.5,
                                                         t['box'][2]), 'right'),
        L(f'Stable range, 3 stalls ({VM.ST_W} x {VM.ST_D}), on the back edge of a 2-plot module',
          st['pt'](st['roof']), 'right'),
        L('Open horse paddock: trough, hay rack, shade trees, gate to the lane',
          st['pt'](st['tree']), 'right'),
        L('Corner tower (dark)', (fr['box'][1], fr['top'] - 2, fr['box'][2] + 3.5), 'right'),
    ]


def rear_labels(info, ground):
    """Points on faces seen from the back right (+x and +z faces). In this view
    the right side runs down the lower left, the back down the lower right."""
    t, en, st, kt = info['tall'], info['enchant'], info['stable'], info['kitchen']
    br, bl = info['corner_br'], info['corner_bl']
    sb, sr = info['seam_back'], info['seam_right']
    rx0, rx1, rz0, rz1 = RING
    walk = WALL_G['back'] + K.WALL_WALK
    ob, orr = info['open_br'], info['open_bcr']
    return [
        L('Corner tower (light), back right', (br['box'][1] + 1, br['top'] - 3,
                                               br['box'][2] + 3.5), 'left'),
        L('Seam tower on the right side\'s middle seam', (sr['box'][1] + 1, sr['top'] - 3,
                                                          (sr['box'][2] + sr['box'][3]) / 2 + .5),
          'left'),
        L('Stable range: back wall on the lane', st['pt'](st['back']), 'left'),
        L('Tall tower house (light)', (t['box'][1] + 1, t['top'] - 4, t['box'][2] + 5), 'left'),
        L('Open plot (back right): orchard / bee yard?', (ob['pt']((8.0, 0, 8.0))[0], PAD_G,
                                                          ob['pt']((8.0, 0, 8.0))[2]), 'left'),
        L(f'Seam tower on the back\'s middle seam: a 64-long side needs one (towers at most '
          f'{MAX_TOWER_GAP} apart)', ((sb['box'][0] + sb['box'][1]) / 2 + 0.5, sb['top'] - 3,
                                      sb['box'][3] + 1), 'right'),
        L('Back curtain on a plinth with batter', (rx0 + 10.5, walk - 4, rz1 + 1), 'right'),
        L('Corner tower (dark), back left', (bl['box'][0] + 3.5, bl['top'] - 3, bl['box'][3] + 1),
          'right'),
        L('Enchanting tower J, 11 x 11: enchanting room on level 4 (purple glass)',
          (en['box'][0] + 5.5, EJ.EY + en['dy'] + 2, en['box'][3] + 1), 'right'),
        L('Kitchen house: yard behind (herbs, woodpile)', kt['pt']((11.5, 0.6, 13.5)), 'right'),
        L('Open plot (back, centre-right): chapel?', (orr['pt']((8.0, 0, 8.0))[0], PAD_G,
                                                      orr['pt']((8.0, 0, 8.0))[2]), 'right'),
    ]


# ---------------------------------------------------------------- counting
MOD_NAMES = {
    'curtain': ('Curtain (the whole ring, on the plot seams)', CURTAIN_CW),
    'gate': ('Gatehouse', GATE_CW),
    'corner_fl': ('Corner tower, front left', CORNERS['fl'][1]),
    'corner_fr': ('Corner tower, front right', CORNERS['fr'][1]),
    'corner_br': ('Corner tower, back right', CORNERS['br'][1]),
    'corner_bl': ('Corner tower, back left', CORNERS['bl'][1]),
    'seam_left': ('Seam tower, left side', SEAM_SIDES['left']),
    'seam_right': ('Seam tower, right side', SEAM_SIDES['right']),
    'seam_back': ('Seam tower, back', SEAM_SIDES['back']),
    'tall': ('Tall tower house', CW['tall']),
    'kitchen': ('Kitchen house (rooms.kitchen + yard)', CW['kitchen']),
    'workshop': ('Workshop over vault U, 12 x 12 (ore / blacksmith)', CW['workshop']),
    'enchant': ('Enchanting tower J, 11 x 11', 'own accents'),
    'stable': ('Stable range (3 stalls) + open paddock, 2 plots', '-'),
    'fountain': ('Fountain plot', CW['fountain']),
    'court': ('Gate court dressing', '-'),
    'open': ('Open plots (8): stakes', '-'),
    'pads': ('Plot pads (16 pads: plinths, retaining faces)', '-'),
    'yard': ('Door paths', '-'),
    'farm': ('Crop farm module (outside)', FARM[4]),
    'site': ('Approach + stake (ramp, posts, staked push)', '-'),
}
RING_MODS = [k for k in MOD_NAMES if k in ('curtain', 'gate') or k.startswith(('corner',
                                                                                  'seam'))]


def materials_md(w, own):
    keys = list(MOD_NAMES)

    def built(x, y, z):
        return w.get(x, y, z).name != LANE

    def owner(p):
        k = own.of.get(p)
        return 'open' if k in OPEN_KEYS else k
    per = {k: K.count(w, keep=lambda x, y, z, k=k: owner((x, y, z)) == k and built(x, y, z))
           for k in keys}
    tot = K.count(w, keep=lambda x, y, z: (x, y, z) in own.of and built(x, y, z))
    cols = [n for n, _ in K.GROUPS] + ['Dressing', 'Other', 'Total']
    rows = ['| Module | Colourway | ' + ' | '.join(cols) + ' |',
            '|---|---|' + '---:|' * len(cols)]
    sub = {c: 0 for c in cols}
    for k in keys:
        gr = K.grouped(per[k])
        name, cw = MOD_NAMES[k]
        rows.append(f'| {name} | {cw} | ' + ' | '.join(f'{gr[c]:,}' for c in cols) + ' |')
        if k in RING_MODS:
            for c in cols:
                sub[c] += gr[c]
    gt = K.grouped(tot)
    rows.append('| **Wall ring (curtain + towers + gatehouse)** | | ' +
                ' | '.join(f'**{sub[c]:,}**' for c in cols) + ' |')
    rows.append('| **Whole castle** | | ' + ' | '.join(f'**{gt[c]:,}**' for c in cols) + ' |')
    names = sorted(tot, key=lambda n: -tot[n])
    full = ['| Block | ' + ' | '.join(MOD_NAMES[k][0] for k in keys) + ' | Total |',
            '|---|' + '---:|' * (len(keys) + 1)]
    for n in names:
        full.append(f'| {n} | ' + ' | '.join(f'{per[k][n]:,}' if per[k][n] else '-'
                                             for k in keys) + f' | {tot[n]:,} |')
    md = ['# Modular castle vision: bill of materials', '',
          'Block counts for the walled ward (vision.py v9: 4 x 4 plots of 16 x 16 = 64 x 64, '
          f'the 4-thick curtain centred on the plot seams, ring {SIDE_N} x {SIDE_N} field face '
          'to field face, 8 x 8 corner towers on the corner seam crossings, 4-wide seam towers '
          'on the left, right and back middle seams; 8 plots built, 8 open), per module and '
          'in total. Terrain is excluded (natural stone, dirt, grass, gravel lanes, paths, '
          'trees, farmland, crops, water). Each module includes its own foundation; "Plot '
          'pads" is the 16 plot pads\' plinths and retaining faces. The workshop includes its '
          'golem vault (chests, hoppers, copper golems). A door counts once. "Stone bricks '
          '(all kinds)" is plain + cracked + mossy. "Dressing" is hay, barrels, fences, '
          'lanterns, torches, banners, ladders. All sizes are proposals (ESTIMATE).', '',
          '\n'.join(rows), '', '## Every block', '', '\n'.join(full), '']
    with open(f'{OUT}/vision_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/vision_materials.md')
    print('\n'.join(rows))
    return per, tot, sub


# ---------------------------------------------------------------- style sheet
STYLE_TILES = [   # (key, title, style, colourway, view)
    ('tall', 'Tower house, tall', 'tower house', 'light', 'front-left'),
    ('kitchen', 'Kitchen house (12 x 8, loft), one plot', 'kitchen', VM.KITCHEN_CW,
     'front-left'),
    ('workshop', 'Workshop over vault U, 12 x 12 (blacksmith), one plot', 'workshop', 'dark',
     'front-left'),
    ('enchant', 'Enchanting tower J, 11 x 11, one plot', 'enchanting tower', 'light',
     'front-left'),
    ('stable', 'Stable range, 3 stalls, + open paddock (two plots)', 'stable', '-', 'front-left'),
    ('fountain', 'Fountain plot', 'fountain', VM.FOUNTAIN_CW, 'front-left'),
    ('gate', 'Gatehouse in the curtain', 'gatehouse', GATE_CW, 'front-left'),
    ('curtain', 'Curtain segment (16 long)', 'curtain', CURTAIN_CW, 'front-left'),
    ('corner', f'Corner tower 8 x 8 on the seam crossing (local -{CORNER_PROJ}..{CORNER_INN})',
     'corner tower', 'light', 'front-right'),
    ('seam', 'Seam tower 4 wide on a middle seam (v9)', 'seam tower', 'dark', 'back-right'),
]


def _pad(w, y=-1):
    (x0, _, z0), (x1, _, z1) = w.bounds()
    for x in range(x0 - PAD, x1 + PAD + 1):
        for z in range(z0 - PAD, z1 + PAD + 1):
            if w.get(x, y, z) is None:
                w.put(x, y, z, 'grass_block')
            w.put(x, y - 1, z, 'dirt')


def standalone(key, cw):
    """One module alone on a grass pad. Returns (world, info, palette)."""
    w = World()
    p = pal(cw) if cw in K.PALETTES else pal('light')
    cp = pal(CURTAIN_CW)
    if key == 'tall':
        info = K.tower_house(w, 0, 0, 0, p, K.TALL)
    elif key == 'kitchen':
        w, inf = VM.kitchen_house(cw)
        a, b = p['a']['name'], p['b']['name']
        info = dict(labels=[
            L(f'Door surround ({a})', inf['door'], 'right'),
            L(f'Window sills ({b})', (inf['windows'][0][0] + 0.5, 0.5, inf['windows'][0][1]),
              'left'),
            L(f'Chimney cap ({a}) on the big kitchen chimney', inf['chimney'], 'right'),
            L('Steep slate gable, loft (worker room) under it', (7.0, inf['ridge'] - 3, 6.0),
              'left'),
            L('Kitchen yard: herb beds, woodpile', inf['yard']['herbs'], 'left')],
            scale=40)
    elif key == 'workshop':
        w, inf = VM.workshop12()
        g = inf['g']
        a_name, b_name = p['a']['name'], p['b']['name']
        info = dict(labels=[
            L('Golem vault, the whole plot underground (cut at x 0)', (0, g - 4.0, 5.0), 'left'),
            L(f'Quoins ({a_name})', (2, g + 2.5, 2), 'left'),
            L('Door x 7-8', (8.0, g + 1.0, 2), 'right'),
            L(f'Window lintel ({b_name})', (4.5, g + 3.0, 2), 'right'),
            L('Forge chimney', inf['room']['chimney'], 'right')],
            clip={'x': (0, 16)}, scale=STYLE_WORKSHOP_SCALE)
        _pad(w, g - 1)
        return w, info, p
    elif key == 'enchant':
        w, inf = EJ.build()
        info = dict(labels=EJ.iso_labels(inf)[:8], cam=EJ.CAM)
        return w, info, p
    elif key == 'stable':
        w, inf = VM.stable_paddock()
        info = dict(labels=[
            L('Cobblestone base course, stone-brick gable', (2, 0.5, VM.ST_Z0 + 2.5), 'left'),
            L('Low slate gable, eave over the stall gates', inf['roof'], 'right'),
            L('Hay door (west gable)', inf['hay_door'], 'left'),
            L('Stall gates open onto the paddock', inf['door'], 'right'),
            L('Open paddock: trough, hay rack, shade oaks', inf['tree'], 'left')])
    elif key == 'fountain':
        w, inf = VM.fountain_plot(cw)
        info = dict(labels=[L(f'Basin coping ({p["a"]["name"]})', inf['rim'], 'left'),
                            L(f'Upper bowl rim ({p["a"]["name"]})', inf['bowl'], 'right'),
                            L('Stair benches', inf['bench'], 'left'),
                            L('Raised flower beds', inf['planter'], 'left'),
                            L('Lantern posts', inf['post'], 'right')])
    elif key == 'gate':
        skip = [K.gatehouse_box(0, 0)]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=-3, u1=18, skip=skip)
        info = K.gatehouse(w, 0, 0, 0, p)
    elif key == 'curtain':
        info = K.curtain(w, 0, 0, 0, p, 'front')
        info['accents'].append(('Ends always meet a tower or the gatehouse',
                                (15.5, 4, 1.5), 'right'))
    elif key == 'seam':
        info = _seam_standalone(w, p, cp)
    else:
        walls = [(0, 0, 'front', 'start', 0), (0, 0, 'left', 'start', 0)]
        skip = [K.corner_box(0, 0, 'front', 'start', CORNER_INN, CORNER_PROJ)]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=0, u1=9, skip=skip)
        K.curtain(w, 0, 0, 0, cp, 'left', u0=0, u1=9, skip=skip)
        info = K.corner_tower(w, walls, p, inn=CORNER_INN, proj=CORNER_PROJ,
                              ground_door=TOWER_GROUND_DOOR)
        info['accents'] = [t for t in info['accents'] if not t[0].startswith('Ground door')]
    _pad(w)
    K.weather(w)
    return w, info, p


def _seam_standalone(w, p, cp):
    """A 16-long piece of back curtain with a seam tower at u 6..9."""
    a, b = p['a'], p['b']
    P, out = K.frame(0, 0, 'back')
    box = K._bbox([P(u, d) for u in (6, 9) for d in (-SEAM_PROJ, K.WALL_THICK - 1)])
    K.curtain(w, 0, 0, 0, cp, 'back', u0=0, u1=15, skip=[box])
    x0, x1, z0, z1 = box
    top = K._tower_shell(w, box, 0, K.TOWER_STOREYS, out)
    K.band(w, x0, x1, z0, z1, 0, K.BASE)
    K.band(w, x0, x1, z0, z1, top, b['full'])
    S.crenellate(w, x0, x1, z0, z1, top + 1)
    for x, z in K.perimeter(x0, x1, z0, z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, K.TRIM_SLAB)
    walk = K.WALL_WALK
    for uf in (6, 9):
        K._walk_door(w, P, uf, 0)
        jx, jz = P(uf, 0)
        for y in range(walk, walk + K.WALK_DOOR_H):
            w.put(jx, y, jz, a['full'])
        for d in (0, 1, 2):
            hx, hz = P(uf, d)
            w.put(hx, walk + K.WALK_DOOR_H, hz, a['full'])
    for uu, hinge in ((7, 'left'), (8, 'right')):
        x, z = P(uu, 3)
        w.clear(x, 0, z, x, 1, z)
        w.door(x, 0, z, K.DOOR, facing='-z', hinge=hinge)
        w.put(x, 2, z, a['full'])
    fx, fz = P(8, -SEAM_PROJ)
    K.banner(w, fx, top - 2, fz + 1, '-z')
    gx, gz = P(8, 3)
    return dict(labels=[
        L(f'String course at the deck ({b["name"]})', (x0 + 2.0, top + 0.5, z0), 'right'),
        L(f'Ground door, 2 wide, at the end of the lane ({a["name"]} head)', (gx, 1.0, gz),
          'right'),
        L(f'Walk-door surround ({a["name"]})', (x1 + 1, walk + 3.5, z0 + 3.5), 'left'),
        L('4 wide = the 2 + 2 borders of the lane it closes', (x0 + 2.0, 4, z0), 'left')],
        scale=40)


def style_sheet():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for key, title, style, cw, view in STYLE_TILES:
        w, info, p = standalone(key, cw)
        if 'labels' in info:
            labels = info['labels']
        else:
            labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in info['accents']
                      if pt is not None]
        tmp = f'{OUT}/_tiles/vision_style_{key}.png'
        render(w, info.get('cam', iso(view)), tmp, labels=labels, min_long_side=TILE_RENDER,
               style=Style(label_size=TILE_LABEL), clip=info.get('clip'),
               scale=info.get('scale'))
        im = Image.open(tmp).convert('RGB')
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        c = K.grouped(K.count(w))
        if key == 'enchant':
            sub = ('own accent set (enchant-tower thread): polished diorite, purple stained '
                   f'glass, amethyst.  {c["Polished diorite"]:,} diorite, '
                   f'{c["Stone bricks (all kinds)"]:,} stone brick')
        elif cw == '-':
            sub = f'no accent colourway.  {c["Stone bricks (all kinds)"]:,} stone brick'
        else:
            sub = (f'{cw} colourway: accent A {p["a"]["name"]}, accent B {p["b"]["name"]}.  '
                   f'{c["Polished diorite"]:,} diorite, {c["Deepslate bricks"]:,} deepslate '
                   f'brick, {c["Stone bricks (all kinds)"]:,} stone brick')
        tiles.append((im, f'{title}: accents on {ACCENT_RULE[style]}', sub))
    cols, margin, gap_, title_h, head_h = 2, 40, 28, 104, 92
    rows_n = (len(tiles) + cols - 1) // cols
    row_h = [max(t.height for t, *_ in tiles[r * cols:(r + 1) * cols]) + title_h
             for r in range(rows_n)]
    foot = ['One material list for every module:'] + \
        [f'{role}: {what}' for role, what in K.MATERIAL_LIST] + \
        ['Colourways swap only the two accents: light = diorite A / deepslate B, '
         'dark = deepslate A / diorite B. Same style, different colourway; different '
         'style, accents in a different place.',
         'v9: 4 x 4 plots; the curtain on the plot borders, centred on the seam; corner towers '
         'on the corner seam crossings; seam towers (4 wide) on the 64-long sides\' middle seams.']
    foot_h = 40 + 36 * len(foot)
    W = 2 * margin + cols * TILE_W + (cols - 1) * gap_
    H = 2 * margin + head_h + sum(row_h) + (rows_n - 1) * gap_ + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Modular castle kit (v9): buildings and wall pieces, two '
           'colourways, one material list', font=font(46), fill=INK)
    for i, (im, title, sub) in enumerate(tiles):
        r, cc = divmod(i, cols)
        x = margin + cc * (TILE_W + gap_)
        y = margin + head_h + sum(row_h[:r]) + r * gap_
        tile_h = row_h[r]
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        tf = 34
        while d.textlength(title, font=font(tf)) > TILE_W - 28 and tf > 20:
            tf -= 1
        d.text((x + 14, y + 10), title, font=font(tf), fill=INK)
        sf = 22
        while d.textlength(sub, font=font(sf, bold=False)) > TILE_W - 28 and sf > 14:
            sf -= 1
        d.text((x + 14, y + 58), sub, font=font(sf, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + title_h + (tile_h - title_h - im.height) // 2))
    fy = H - margin - foot_h + 20
    d.line((margin, fy - 14, W - margin, fy - 14), fill=(200, 196, 188), width=2)
    for i, line in enumerate(foot):
        d.text((margin, fy + 36 * i), line, font=font(26, bold=(i == 0)), fill=INK)
    sheet.save(f'{OUT}/vision_styles.png')
    print(f'wrote {OUT}/vision_styles.png  {W}x{H}')


# ---------------------------------------------------------------- close-ups
def stack(paths, out, title):
    ims = [Image.open(p).convert('RGB') for p in paths]
    margin, gap_, head = 30, 24, 80
    W = 2 * margin + max(i.width for i in ims)
    H = 2 * margin + head + sum(i.height for i in ims) + gap_ * (len(ims) - 1)
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), title, font=font(44), fill=INK)
    y = margin + head
    for i in ims:
        sheet.paste(i, (margin + (W - 2 * margin - i.width) // 2, y))
        y += i.height + gap_
    sheet.save(out)
    print(f'wrote {out}  {sheet.size}')


def closeups(w, info, own):
    gt = info['gate']
    p = pal(GATE_CW)
    walk = WALL_G['front'] + K.WALL_WALK
    labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in gt['accents']]
    gb = gt['box']
    rz0 = RING[2]
    gpz = plot_box(*GATE_PLOT)[2]
    labels.append(L('Curtain coping (diorite)', (gb[1] + 4.5, walk + 2.3, rz0), 'right'))
    labels.append(L(f'Plot seam at z {gpz}: the curtain is 2 rows each side of it',
                    (gb[1] + 6.5, walk, gpz), 'right'))
    labels.append(L(f'Inner rows of the body on the gate plot (z {gpz + BORDER}..{gb[3]}): '
                    'the gate plot\'s building', (gb[0], gt['T'] - 1, gb[3] - 0.5), 'left'))
    render(w, iso('front-left', yaw=35), f'{OUT}/vision_gatehouse.png', labels=labels,
           scale=CLOSE_SCALE, clip={'x': (gb[0] - 8, gb[1] + 8), 'z': (gb[2] - 3, gb[3] + 2),
                                    'y': (3, None)},
           title='Gatehouse (light) in the front curtain, centred on the gate plot '
                 '(front, centre-right)')
    # corner tower FL from outside and from the ward; the right seam tower from the ward
    fl = info['corner_fl']
    pl = pal(CORNERS['fl'][1])
    fx0, fx1, fz0, fz1 = fl['box']
    gx0, _, gz0, _ = GRID
    outside = [L('Corner: ' + K.accent_text(t, pl), pt, side)
               for t, pt, side in fl['accents'][:3]] + \
              [L(f'8 x 8 centred on the seam crossing ({gx0}, {gz0}): 4 each way, projects '
                 f'{CORNER_PROJ}', (fx0, fl['g'] + 6, fz0 + 1.5), 'left')]
    render(w, iso('front-left'), f'{OUT}/_tiles/towers_out.png', labels=outside,
           scale=CLOSE_SCALE, clip={'x': (fx0 - 4, gx0 + 1), 'z': (fz0 - 4, fz1 + 14),
                                    'y': (2, None)})
    nx, nz = gx0 + BORDER, gz0 + BORDER
    inside = [L('Walk door 2 x 3 at g+6 (front)', fl['doors'][0], 'left'),
              L('Walk door 2 x 3 at g+6 (left)', fl['doors'][1], 'right'),
              L('Ground door 1 wide in the inner corner, 3 clear in front',
                fl['ground_door'], 'right'),
              L('The tower\'s 2 x 2 notch in the corner plot (an open plot here)',
                (nx + 2.0, fl['g'] + 1.0, nz + 1.0), 'right'),
              L('Open plot: staked corners, dashed edge', (nx + 6.5, PAD_G, nz + 6.5), 'left')]
    render(w, iso('back-right', pitch=42), f'{OUT}/_tiles/towers_in.png', labels=inside,
           scale=CLOSE_SCALE, clip={'x': (fx0 + 2, gx0 + 12), 'z': (fz0 + 2, gz0 + 12),
                                    'y': (PAD_G - 1, None)})
    sr = info['seam_right']
    sx0, sx1, sz0, sz1 = sr['box']
    ps = pal(SEAM_SIDES['right'])
    seam = [L(f'Seam tower 4 wide on the right side\'s middle seam (z {sz0}..{sz1}): the '
              '2 + 2 borders of the lane', (sx0, sr['top'] - 2, sz0 + 2.0), 'left'),
            L(f'Ground door 2 wide at the end of the lane ({ps["a"]["name"]} head)',
              sr['ground_door'], 'left'),
            L(f'Walk doors with {ps["a"]["name"]} surrounds', sr['doors'][0], 'right'),
            L(f'String course at the deck ({ps["b"]["name"]})', (sx0, sr['top'] + 0.5,
                                                                 sz1 - 0.5), 'right'),
            L('Lane between the stable (cut away) and the open plot behind',
              (sx0 - 3.5, PAD_G, sz0 + 2.0), 'left')]
    render(w, iso('front-left', pitch=36), f'{OUT}/_tiles/towers_seam.png', labels=seam,
           scale=CLOSE_SCALE, clip={'x': (sx0 - 10, RING[1] + 4), 'z': (sz0, sz1 + 10),
                                    'y': (PAD_G - 2, None)})
    stack([f'{OUT}/_tiles/towers_out.png', f'{OUT}/_tiles/towers_in.png',
           f'{OUT}/_tiles/towers_seam.png'], f'{OUT}/vision_towers.png',
          'Towers: corner tower (front left) from outside and from the ward; seam tower on the '
          'right side\'s middle seam')


def kitchen_closeup(w, info):
    k = info['kitchen']
    pt, g = k['pt'], k['g']
    x0, x1, z0, z1 = module_box('kitchen')
    pa = pal(k['cw'])
    out = [L('Kitchen house (rooms.kitchen, 12 x 8): one storey + loft, 1 plot',
             (k['box'][0] + 0.5, k['top'] - 4, k['box'][2] + 3.5), 'left'),
           L(f'Door surround ({pa["a"]["name"]}), door onto the lane', k['door'], 'left'),
           L(f'Window sills ({pa["b"]["name"]})', pt((4.5, 0.6, 2.0)), 'left'),
           L(f'Big chimney on the gable, cap ({pa["a"]["name"]})', pt(k['chimney']), 'right'),
           L('Lane in front (the plots\' 2 + 2 borders)', (x0 + 4.5, g, z0 + 0.5), 'left')]
    render(w, iso('front-right', pitch=34), f'{OUT}/_tiles/kitchen_out.png', labels=out,
           scale=CLOSE_SCALE, clip={'x': (x0 - 1, x1 + 1), 'z': (z0 - 2, z1 + 1),
                                    'y': (g - 2, None)})
    back = [L('Kitchen yard: herb beds (low hurdle), rain cauldron', pt((4.5, 0.6, 12.5)),
              'left'),
            L('Woodpile, chopping block, barrels, composter', pt((11.5, 0.6, 13.5)), 'right'),
            L('Back door onto the yard', pt((R.KITCHEN_OFF[0] + 1 + R.KITCHEN_DOOR + 0.5, 1.0,
                                             10.0)), 'right'),
            L('Yard inside the usable area (z to local 13); border behind is lane',
              pt((7.5, 0, 14.5)), 'left')]
    render(w, iso('back-right', pitch=34), f'{OUT}/_tiles/kitchen_back.png', labels=back,
           scale=CLOSE_SCALE, clip={'x': (x0 - 1, x1 + 1), 'z': (z0 + 1, z1 + 1),
                                    'y': (g - 2, None)})
    src, inf = VM.kitchen_house()
    t = inf['frame']
    labs = [L(it.text, (t.X(0) + it.at[0] + 0.5 - 0.5, it.at[1], t.Z(0) + it.at[2]), it.side)
            for it in inf['items'] if it.only != 'plan'][:10]
    labs += [L(it.text, (t.X(0) + it.at[0], inf['loft'] + it.at[1], t.Z(0) + it.at[2]),
               it.side) for it in inf['loft_items']][:4]
    render(src, iso('front-left', yaw=24, pitch=30), f'{OUT}/_tiles/kitchen_cut.png',
           labels=labs, scale=44, clip={'z': (t.Z(1), None), 'y': (-2, inf['loft'] + 3)})
    stack([f'{OUT}/_tiles/kitchen_out.png', f'{OUT}/_tiles/kitchen_back.png',
           f'{OUT}/_tiles/kitchen_cut.png'],
          f'{OUT}/vision_kitchen.png',
          'Kitchen house (replaces the short tower house): front, yard behind, cutaway of the '
          'kitchen and the loft')


def fountain_closeup(w, info):
    fo = info['fountain']
    pt, g = fo['pt'], fo['g']
    x0, x1, z0, z1 = module_box('fountain')
    pa = pal(fo['cw'])
    labs = [L(f'Stone-brick basin 6 x 6 with cut corners, {pa["a"]["name"]} coping',
              pt(fo['rim']), 'left'),
            L(f'Pedestal + upper bowl ({pa["a"]["name"]} rim), water', pt(fo['bowl']), 'right'),
            L('Stair benches on three sides, facing the fountain', pt(fo['bench']), 'left'),
            L('Raised flower beds in the corners', pt(fo['planter']), 'left'),
            L('Lantern posts', pt(fo['post']), 'right'),
            L('Paving: stone brick, an andesite band round the basin', pt((11.5, 0, 3.5)),
              'right'),
            L('Front open: the route from the gate court comes in here', pt((8.0, 0, 2.5)),
              'right'),
            L('Tall tower house behind, across the lane', (x0 + 8, g + 10, z1 + 6), 'left')]
    render(w, iso('front-left', pitch=40), f'{OUT}/vision_fountain.png', labels=labs,
           scale=CLOSE_SCALE + 10, clip={'x': (x0 - 1, x1 + 1), 'z': (z0 - 3, z1 + 8),
                                         'y': (g - 2, g + 14)},
           title='Fountain plot (one plot, replaces the well): on the main route from the gate')


def stable_closeup(w, info):
    st = info['stable']
    pt, g = st['pt'], st['g']
    mx0, mx1, mz0, mz1 = module_box('stable')
    ward = [L(f'Stable range {VM.ST_W} x {VM.ST_D}: {VM.ST_STALLS} stalls, low slate gable',
              pt(st['roof']), 'left'),
            L('Hay loft over the stalls; hay door in the west gable', pt(st['hay_door']), 'left'),
            L('Tack bay: door, ladder to the loft', pt(st['tack']), 'left'),
            L('Gate (2 wide) to the lane', pt(st['gate']), 'left'),
            L(f'Open paddock {st["paddock"][1] - st["paddock"][0] + 1} x '
              f'{st["paddock"][3] - st["paddock"][2] + 1} inside the fence',
              pt((5.5, 0, 9.5)), 'left'),
            L('Hay rack (covered) on the front fence', pt(st['rack']), 'left'),
            L('Stall gates open straight onto the paddock', st['door'], 'right'),
            L('Shade oaks', pt(st['tree']), 'right'),
            L('Water trough (cauldrons)', pt(st['trough']), 'right'),
            L('Corner tower door path stays clear, outside the fence',
              info['corner_fr']['ground_door'], 'right'),
            L('Right curtain closes the east side', (RING[1] - 2, g + 6, mz0 + 10.5), 'right')]
    render(w, iso('front-left', pitch=50), f'{OUT}/_tiles/stable_ward.png', labels=ward,
           scale=CLOSE_SCALE, clip={'x': (mx0, RING[1] + 3), 'z': (mz0 + BORDER, mz1 + 1),
                                    'y': (g - 3, None)})   # front curtain + gatehouse cut away
    src, inf = VM.stable_paddock()
    gg = inf['g']
    z0, z1 = VM.ST_Z0, VM.ST_Z1
    s0, s1, s2 = VM.ST_STALL_X
    plan = [L('Stall 2 x 3 clear: hay bale, water cauldron', (s0[0] + 0.5, gg + 1, z1 - 0.5),
              'left'),
            L('Tack bay: ladder, armour stand, chest + barrel', (VM.ST_TACK_X + 0.5, gg + 1,
                                                                z0 + 2.5), 'left'),
            L('Horse in its stall', (s0[0] + 0.5, gg + 1.2, z0 + 1.5), 'left'),
            L('Two fence gates per stall (half-doors) onto the paddock',
              (s1[1] + 0.5, gg + 1, z0 + 0.5), 'right'),
            L('Fence dividers between the stalls', (VM.ST_DIVIDERS[1] + 0.5, gg + 1, z0 + 2.5),
              'right'),
            L(f'{VM.ST_STALLS} stalls in one row along the back wall',
              (s2[1] + 0.5, gg + 1, z1 - 0.5), 'right')]
    render(src, iso('front-left', pitch=55), f'{OUT}/_tiles/stable_plan.png', labels=plan,
           scale=48, clip={'z': (z0 - 1, None), 'y': (gg - 1, gg + 1)})
    stack([f'{OUT}/_tiles/stable_ward.png', f'{OUT}/_tiles/stable_plan.png'],
          f'{OUT}/vision_stable.png',
          f'Stable range ({VM.ST_STALLS} stalls, {VM.ST_W} x {VM.ST_D}) + open paddock '
          '(2 plots): curtain cut away; stall plan')


ENCHANT_SCALE = 18
FRONT_SCALE = 24


def enchant_closeup(w, info):
    en = info['enchant']
    f = en['at']
    g = en['g']
    ex0, ex1, ez0, ez1 = en['box']
    mx0, mx1, mz0, mz1 = module_box('enchant')
    ux0, ux1, uz0, uz1 = usable_box('enchant')
    out = [L(f'Enchanting tower J, 11 x 11 octagon (was 13 x 13), {en["top"] - g + 1} high',
             f((ET.XM + 0.5, EJ.J.TOP + 3, ET.Z0 + 2)), 'left'),
           L(f'Octagon x {ex0}..{ex1}, z {ez0}..{ez1} + the door\'s lantern posts at z '
             f'{ez0 - 1}: the whole usable area (x {ux0}..{ux1}, z {uz0}..{uz1})',
             (ex0 + 3.5, g + 1, ez0), 'left'),
           L('Door + diorite-wall lantern posts, onto the lane', en['door'], 'right'),
           L('Level 4 enchanting room: full-height purple glass',
             f((ET.XM + 2, EJ.EY + 2.5, ET.Z0)), 'right'),
           L('Diorite vertex quoins, string courses, sills (J)',
             f((ET.X1 - ET.CHAMFER + 0.5, ET.walk_y(1) + 2.5, ET.Z0)), 'right'),
           L('Back curtain + the back seam tower (in the borders)',
             (mx1 + 1.0, PAD_G + K.WALL_WALK + 2, mz1 + 1), 'right')]
    render(w, iso('front-right', pitch=30), f'{OUT}/_tiles/enchant_out.png', labels=out,
           scale=ENCHANT_SCALE, clip={'x': (mx0 - 1, mx1 + 4), 'z': (mz0 - 2, mz1),
                                      'y': (g - 4, None)})
    src, inf = EJ.build()
    render(src, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/_tiles/enchant_cut.png', labels=EJ.cut_labels(inf), scale=EJ.J.CUT_SCALE,
           clip={'x': (ET.X0 - 1, ET.X1 + 1), 'z': (ET.ZM, ET.Z1 + 1),
                 'y': (ET.walk_y(0) - 3, EJ.J.TOP)})
    stack([f'{OUT}/_tiles/enchant_out.png', f'{OUT}/_tiles/enchant_cut.png'],
          f'{OUT}/vision_enchant.png',
          'Enchanting tower J, 11 x 11 (9 x 9 inside): on its plot; cutaway of the four levels')


def front_closeup(w, info):
    """The workshop on its plot and a section through its door and vault."""
    px0, px1, pz0, pz1 = module_box('workshop')
    fr = info['workshop']
    pt, g = fr['pt'], fr['g']
    g0 = WV.U_G
    bx0, bx1, bz0, bz1 = fr['box']
    pa = fr['palette']
    out = [L('Workshop over vault U, blacksmith (dark): 12 x 12, the whole usable area',
             (bx1 + 1, g + 3, bz0 + 2.5), 'right'),
           L('Double door on the lane by the crossroads (gate court, fountain)', fr['door'],
             'right'),
           L(f'Quoins ({pa["a"]["name"]}), window lintels ({pa["b"]["name"]})',
             (bx0, g + 2.5, bz0), 'left'),
           L('Forge chimney stack', pt(fr['room']['chimney']), 'left'),
           L('No garden, no well (the fountain plot is across the lane)',
             (bx1 + 1.5, g, bz1 - 3.5), 'right')]
    render(w, iso('front-right', yaw=50, pitch=30), f'{OUT}/_tiles/front_out.png', labels=out,
           scale=FRONT_SCALE, clip={'x': (px0 - 1, px1 + 1), 'z': (pz0 - 2, pz1 + 1),
                                    'y': (g - 2, None)})
    zc = int(pt((0, 0, 7.0))[2])
    st = fr['stair']
    c = lambda y, xl: pt((xl, y, 7.0))     # noqa: E731
    cut = [L(f'Workshop at g {g}: blast furnaces (x 4), anvil row, quench cauldron',
             c(g0 + 1, 5.5), 'left'),
           L('Floor = the vault\'s ceiling slab (2 thick)', c(g0 - 1.5, 9.5), 'left'),
           L('Golem vault 16 x 16: the whole plot underground, chests 3 high round the walls',
             c(g0 - 6, 8.5), 'left'),
           L('Vault ring under the plot\'s border (underground, in its own plot)',
             c(g0 - 6, 0.5), 'left'),
           L('Steep slate gable', c(fr['ridge'] - 3, 8.0), 'right'),
           L('Furnace output line -> bay 1\'s hopper column', pt((4.5, g0 - 0.5, 9.5)),
             'right')]
    render(w, iso('front-right', pitch=24, yaw=20), f'{OUT}/_tiles/front_cut.png',
           labels=cut, scale=FRONT_SCALE + 8,
           clip={'x': (px0, px1 + 1), 'z': (zc, pz1 + 1), 'y': (fr['low'], fr['ridge_w'] + 1)})
    sx = int(pt((st['landing'][0], 0, 0))[0])
    sec = [L('Cellar stair: along z 14 (under the back border) at g-3, then up through the '
             'back wall row', pt((st['treads'][4][0] + 0.5, st['treads'][4][1] + 1.5, 14.5)),
             'left'),
           L('Lands in the room at (7, 11), fence rail either side',
             pt((st['landing'][0] + 0.5, st['landing'][1] + 0.5, st['landing'][2] + 0.5)),
             'right'),
           L('The back border\'s ground stays whole (no hole in the lane)',
             pt((st['landing'][0] + 0.5, g0 - 0.5, 15.0)), 'right'),
           L('Iron door + button: the vestibule into the vault', pt((1.5, g0 - 5.0, 13.5)),
             'left')]
    render(w, iso('front-right', pitch=24), f'{OUT}/_tiles/front_stair.png',
           labels=sec, scale=FRONT_SCALE + 14,
           clip={'x': (px0, sx), 'z': (pz0 + 9, pz1), 'y': (fr['low'], g + 3)})
    stack([f'{OUT}/_tiles/front_out.png', f'{OUT}/_tiles/front_cut.png',
           f'{OUT}/_tiles/front_stair.png'], f'{OUT}/vision_front.png',
          'Workshop over vault U, 12 x 12 on one plot: outside, section, cellar stair')


# ---------------------------------------------------------------- the plots on their own
def pieces():
    """One piece per module (a two-plot module as one piece):
    [(key, plots, box, (dx, dz))]."""
    out = []
    for key in module_keys():
        ps = plots_of(key)
        i0, j0 = min(q[0] for q in ps), min(q[1] for q in ps)
        out.append((key, ps, module_box(key), (i0 * EXPLODE_GAP, j0 * EXPLODE_GAP)))
    return out


def exploded_world(w, own, info):
    """Each module's plot(s) cut out of the assembled ward and moved apart by
    EXPLODE_GAP, on a fresh slab EXPLODE_DEPTH deep (grass usable area, gravel
    border). Left out: the curtain, the towers, the gatehouse and everything
    outside the plots; the workshop's vault hangs under its piece."""
    out = World()
    ring = set(RING_KEYS) | {'site', 'farm'}
    bc = border_cells()
    placed = {}
    off = {key: d for key, _, _, d in pieces()}
    boxes = {key: box for key, _, box, _ in pieces()}
    lows = {}
    vb = info['workshop']['vault']
    for key, ps, (x0, x1, z0, z1), (dx, dz) in pieces():
        g = min(plot_g(*p) for p in ps)
        ylo = g - 1 - EXPLODE_DEPTH
        lows[key] = ylo
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(ylo, g - 1):
                    if key != 'workshop' or not in_box(x, z, vb):
                        out.put(x + dx, y, z + dz, 'dirt')
                out.put(x + dx, g - 1, z + dz, LANE if (x, z) in bc else 'grass_block')
        placed[key] = 0
    for (x, y, z), b in w.items():
        k = own.of.get((x, y, z))
        if k in ring or b.name in ('oak_log', 'oak_leaves'):
            continue
        mod = k if k in boxes else None
        if mod is None:
            mod = next((m for m, bx in boxes.items() if in_box(x, z, bx)), None)
            if mod is None:
                continue
            g = plot_g(*plots_of(mod)[0])
            if y < g - 1 or (y == g - 1 and b.name in ('grass_block', LANE, 'cobblestone',
                                                       'stone_bricks', 'stone', 'dirt')):
                continue
        elif y < lows[mod] and mod != 'workshop':
            continue
        dx, dz = off[mod]
        out.put(x + dx, y, z + dz, b.name, **b.props)
        placed[mod] += 1
    return out, placed


def exploded_labels(info):
    lab = []
    off = {key: d for key, _, _, d in pieces()}

    def at(key, q):
        dx, dz = off[key]
        return (q[0] + dx, q[1], q[2] + dz)
    t, en, st, ws, kt, fo = (info[k] for k in ('tall', 'enchant', 'stable', 'workshop',
                                               'kitchen', 'fountain'))
    pts = {
        'court': (info['court']['path'], 'right'),
        'workshop': ((ws['box'][0], ws['g'] + 3, ws['box'][2] + 4.5), 'left'),
        'fountain': (fo['pt'](fo['bowl']), 'right'),
        'stable': (st['pt'](st['roof']), 'right'),
        'kitchen': ((kt['box'][0], kt['top'] - 3, kt['box'][2] + 3.0), 'left'),
        'tall': ((t['box'][0] + 4, t['top'] + 0.5, t['box'][2]), 'right'),
        'enchant': (en['at']((ET.XM + 0.5, EJ.J.TOP + 2, ET.Z0 + 2)), 'left'),
    }
    for key, ps, (x0, x1, z0, z1), _ in pieces():
        n = len(ps)
        if key in OPEN_KEYS:
            q = info[key]['pt']((8.0, 0, 8.0))
            side = 'left' if ps[0][0] - ps[0][1] <= 0 else 'right'   # screen x ~ x - z
            lab.append(L(f'Open, 1 plot: {OPEN_IDEAS[key]}?', at(key, (q[0], PAD_G, q[2])),
                         side))
            continue
        pt, side = pts[key]
        lab.append(L(f'{MODULE_TITLE[key]}: {n} plot{"s" if n > 1 else ""}', at(key, pt), side))
    sb = module_box('stable')
    lab.append(L('Two-plot module: no seam inside, usable 12 x 28', at('stable', (
        sb[0] + 8.0, PAD_G, sb[2] + PLOT + 0.5)), 'right'))
    tb = plot_box(*plots_of('open_l1')[0])
    lab.append(L('2-block border round every plot (gravel)', at('open_l1', (tb[0] + 0.5, PAD_G,
                                                                             tb[2] + 4.5)), 'left'))
    return lab


def plot_map(info):
    """Top-down plan: usable areas (grass; open plots hatched), borders
    (gravel / sand alternating per plot), the curtain on the seams, the
    towers, the gatehouse, the buildings' footprints, the fountain, the
    paddock fence."""
    m = World()
    rx0, rx1, rz0, rz1 = RING
    gate = info['gate']['box']
    towers = [corner_box(k) for k in CORNERS] + [seam_box(s) for s in SEAM_SIDES]
    bc = border_cells()
    for p, (key, _, _) in PLOT_MAP.items():
        x0, x1, z0, z1 = plot_box(*p)
        alt = LANE if (p[0] + p[1]) % 2 == 0 else 'sand'
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) in bc:
                    m.put(x, 0, z, alt)
                elif key in OPEN_KEYS and (x + z) % 4 == 0:
                    m.put(x, 0, z, 'dirt_path')        # hatched: open
                else:
                    m.put(x, 0, z, 'grass_block')
    for x in range(rx0 - CORNER_PROJ, rx1 + CORNER_PROJ + 1):
        for z in range(rz0 - CORNER_PROJ, rz1 + CORNER_PROJ + 1):
            if K._inside(x, z, towers):
                m.fill(x, 0, z, x, 3, z, 'polished_andesite')
            elif K._inside(x, z, [gate]):
                m.fill(x, 0, z, x, 3, z, 'chiseled_stone_bricks')
            elif rx0 <= x <= rx1 and rz0 <= z <= rz1 and not (
                    rx0 + K.WALL_THICK <= x <= rx1 - K.WALL_THICK and
                    rz0 + K.WALL_THICK <= z <= rz1 - K.WALL_THICK):
                m.fill(x, 0, z, x, 1, z, 'stone_bricks')
    mats = {'workshop': 'spruce_planks', 'tall': 'polished_diorite', 'kitchen': 'bricks',
            'enchant': 'amethyst_block', 'stable': 'oak_planks'}
    for k in BUILDING_KEYS:
        x0, x1, z0, z1 = info[k]['box']
        if k == 'enchant':
            for cx, cz in ET.CELLS:
                q = info['enchant']['at']((cx, 0, cz))
                m.fill(int(q[0]), 1, int(q[2]), int(q[0]), 2, int(q[2]), mats[k])
            continue
        m.fill(x0, 1, z0, x1, 2, z1, mats[k])
    fo = info['fountain']
    b0, b1 = VM.BASIN
    a, c = fo['pt']((b0, 0, b0)), fo['pt']((b1, 0, b1))
    m.fill(a[0], 1, a[2], c[0], 1, c[2], 'stone_bricks')
    m.fill(a[0] + 1, 1, a[2] + 1, c[0] - 1, 1, c[2] - 1, 'water')
    fx0, fx1, fz0, fz1 = info['stable']['fence_w']
    for x, z in K.perimeter(fx0, fx1, fz0, fz1):
        if z < fz1 or x == fx0:
            m.put(x, 1, z, 'oak_fence')
    return m


def plot_map_labels(info):
    lab = []
    for key, ps, box, _ in pieces():
        n = len(ps)
        ux0, ux1, uz0, uz1 = usable_box(key)
        names = ' + '.join(f'({p[0]}, {p[1]})' for p in ps)
        if key in OPEN_KEYS:
            text = f'{names} open: {OPEN_IDEAS[key]}?'
            pt = ((ux0 + ux1) / 2 + 0.5, 2, (uz0 + uz1) / 2 + 0.5 - 0.75 * ps[0][0])   # staggered so
                                                                                # leaders don't cross
        else:
            text = f'{names} {MODULE_TITLE[key]} ({n} plot{"s" if n > 1 else ""})'
            pt = ((ux0 + ux1) / 2 + 0.5, 2, (uz0 + uz1) / 2 + 0.5)
        if key in BUILDING_KEYS:
            bx0, bx1, bz0, bz1 = info[key]['box']
            pt = ((bx0 + bx1) / 2 + 0.5, 3, (bz0 + bz1) / 2 + 0.5)
        side = 'left' if min(p[0] for p in ps) < 2 else 'right'
        lab.append(L(text, pt, side))
    rx0, rx1, rz0, rz1 = RING
    gb = info['gate']['box']
    sb = seam_box('right')
    lab += [L(f'Curtain 4 thick centred on the seams; ring {SIDE_N} x {SIDE_N}',
              (rx1 - 1.5, 2, rz0 + 15.5), 'right'),
            L('Seam tower 4 wide (in the lane\'s 2 + 2 borders)',
              ((sb[0] + sb[1]) / 2 + 0.5, 4, (sb[2] + sb[3]) / 2 + 0.5), 'right'),
            L('Gatehouse, centred on the gate plot', ((gb[0] + gb[1]) / 2 + 0.5, 4, gb[2] + 1.5),
              'right')]
    return lab


def main():
    w, ground, info, own = build()
    fails = check_modules(w, info)
    rows, f2, warns, notes = check_plots(w, own, info)
    print('plot check (key, plots, blocks above the pad by where they stand):')
    for r in rows:
        print('  ', *r)
    for n in notes:
        print('note:', n)
    for n in warns:
        print('SPILL:', n)
    fails += f2
    print('checks:', 'ALL OK' if not fails else 'FAIL\n  ' + '\n  '.join(fails))
    info['check'] = dict(rows=rows, warns=warns, notes=notes, fails=fails)
    if '--check' in sys.argv:
        return
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    rx0, rx1, rz0, rz1 = RING
    ex, placed = exploded_world(w, own, info)
    print('exploded pieces (blocks):', placed)
    render(ex, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_plots_exploded.png',
           labels=exploded_labels(info), scale=EXPLODE_SCALE,
           style=Style(label_size=BIG_LABEL),
           title=f'The 16 plots of the 64 x 64 ward, {EXPLODE_GAP} apart (no wall or towers): '
                 '8 built, 8 open; each plot a 12 x 12 usable area in a 2-block border')
    render(plot_map(info), ortho('top'), f'{OUT}/vision_plots_map.png',
           labels=plot_map_labels(info), scale=MAP_SCALE, ruler=True,
           style=Style(label_size=BIG_LABEL),
           title=f'Plot map: 4 x 4 plots of 16 x 16 (x/z {GRID[0]}..{GRID[1]}), plot (i, j) '
                 'from the front left; gate at the bottom; open plots hatched')
    render(w, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_iso.png',
           labels=main_labels(info, ground), scale=SCALE, clip=MAIN_CLIP,
           style=Style(label_size=MAIN_LABEL),
           title='Modular castle v9: a 64 x 64 ward (4 x 4 plots), 8 plots built, 8 left open')
    render(w, iso('back-right'), f'{OUT}/vision_rear.png', labels=rear_labels(info, ground),
           scale=SCALE, clip=REAR_CLIP, style=Style(label_size=MAIN_LABEL),
           title='Modular castle v9: from the back right')
    closeups(w, info, own)
    kitchen_closeup(w, info)
    fountain_closeup(w, info)
    stable_closeup(w, info)
    enchant_closeup(w, info)
    front_closeup(w, info)
    style_sheet()
    materials_md(w, own)


if __name__ == '__main__':
    main()
