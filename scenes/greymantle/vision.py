"""Modular castle: the vision. One walled ward on the shared hill.

v9: **a 4 x 4 ward (64 x 64) with plots left open** (USER): the short
tower replaced by a kitchen; a smaller stable, 3 or 4 stalls, with more open
space for the horses; no garden and well on the workshop, a separate fountain
plot instead of the well; the starting build 64 x 64 with a few plots left
open. v10 (stable only, USER): more open space, a relatively small stable -> a compact 3-stall range along the back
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

The v10 ward's builder (build(), its plot modules and the checks): the
reference the castle kit's identity checks (check_identity.py,
module_export.py) rebuild the ward from. Its pictures are gone: ward 1 is
drawn from its ward file (scenes/jarngard/ward1_scene.py).
"""
import os
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
import rooms as R                             # noqa: E402
import enchant_tower_j11 as EJ                # noqa: E402  (option J, 11 x 11, one plot)
import vision_modules as VM                   # noqa: E402  (v9 one-plot modules)
from blockrender import World                 # noqa: E402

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
