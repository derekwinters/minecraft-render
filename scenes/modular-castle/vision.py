"""Modular castle: the vision. One walled ward on the shared hill.

v8: **the wall on the plot borders** (USER). Derek: "You already decided
the walls would be on the border so the build expands without becoming
deformed. That's part of why the plots of a 2 block border so a 4 block
wall connects between them." and "The buildings should always be inside a
plot. If a building straddles a plot it needs to take up two plots
instead." (v7, the wall in a band outside the plots, is withdrawn; it is in
the git history.)

- Every 16 x 16 plot has a **2-block border** on each side (local 0..1 and
  14..15) round a **12 x 12 usable area** (local 2..13).
- **Walls stand only in borders.** The 4-thick curtain is the 2-block
  border of one plot plus the 2-block border of the next, so it is
  CENTRED on the plot seam: the ward's curtain has its inner 2 rows (walk
  row 2, railing row 3) in the edge plots' borders and its outer 2 rows
  (parapet row 0, walk row 1) in the borders of the next, future plots.
  When the ward grows, the old curtain comes down and both borders are
  free again: nothing deforms.
- Between two plots of the ward the two borders make a **4-wide lane**:
  the lanes are the routes (gravel). From the gate the route runs through
  the gate court onto the lanes, never through a building.
- Every building lies inside one plot's usable area or takes **two whole
  plots** (one module: no seam inside it, so its usable area is 12 x 28,
  catalog "Multi-plot modules: seam rules"). Wall-attached buildings build
  into their wall's border (the short tower house) or abut it (the stable).
- **Corner towers** (8 x 8) stand centred on the seam crossing, 4 each way:
  in the borders of the 4 plots that meet there plus a 2 x 2 notch at the
  corner of each plot's usable area (local 2..3 x 2..3), kept clear. The
  gatehouse stands in the front curtain, centred on the gate plot; its
  inner 2 rows stand on that plot's usable area and count as its building.

Plot map (PLOT_MAP, one table to swap; i = left..right, j = front..back):

    |        | Left                      | Middle                 | Right                |
    | Back   | Enchanting tower J  ======= (2 plots) + forecourt  | Short tower house,   |
    |        |                                                    | into the back wall   |
    | Middle | Workshop U + garden, well | Tall tower house       | Stable + horse run   |
    |        |   (2 plots, left column)  |                        |   (2 plots, right    |
    | Front  |                           | Gate court (gatehouse) |    column, 26 long)  |

Three two-plot modules (workshop, enchanting tower, stable) + tall tower
house + short tower house + gate court = 9 plots. One pad level, 9, for
the whole ward (the crown is cut down 4..6) so every lane is level.

Everything here is a PROPOSAL; every number is ESTIMATE unless marked USER.

    python -m blockrender scenes/modular-castle/vision.py

Writes out/vision_plots_exploded.png, out/vision_plots_map.png,
out/vision_iso.png (main view), out/vision_rear.png, out/vision_styles.png,
out/vision_gatehouse.png, out/vision_towers.png, out/vision_wallhouse.png,
out/vision_stable.png, out/vision_enchant.png, out/vision_front.png and
out/vision_materials.md.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
import rooms as R                             # noqa: E402  (stable_wall_a, function-rooms thread)
import enchant_tower as ET                    # noqa: E402  (enchant-tower thread: option J,
import enchant_tower_j as EJ                  # noqa: E402   built on options F / H / I)
import workshop_vault_kit as WV               # noqa: E402  (workshop-vaults thread, variant U)
import lava_house as LH                       # noqa: E402  (lava-house thread)
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- plots and wall (v8)
PLOT = S.MOD                # USER: plots are 16 x 16
BORDER = 2                  # USER: each plot has a 2-block border on every side ...
USABLE = (BORDER, PLOT - 1 - BORDER)   # ... so the usable area is local 2..13 (12 x 12)
RING_OUT = K.WALL_THICK // 2    # USER (v8): the 4-thick curtain is centred on the plot seam:
                            # 2 rows in the edge plots' borders, 2 in the next plots' borders
PLOT_CELL0 = (1, 1)         # castle_site cell of plot (0, 0): the plot grid x/z 24..71
N_PLOTS = 3                 # USER: a 3 x 3 first ward
PAD_G = 9                   # ESTIMATE: every plot's pad level = the gate's g ...
PLOT_G = {}                 # ... per-plot exceptions (v7 had the centre at 13 on the crown;
                            # one level keeps every 4-wide lane level, so the crown is cut)
LANE = 'gravel'             # the borders = the lanes between plots, shown in gravel
# plot -> (module key, position name, what stands there). A module over two plots
# has the same key on both (it must be a 1 x 2 rectangle of plots). Swap entries
# here to rearrange the ward; the placements below are module-local.
PLOT_MAP = {
    (0, 0): ('front', 'Front-left', 'Workshop over vault (U), part 1'),
    (0, 1): ('front', 'Middle-left', 'Workshop part 2: garden and well'),
    (1, 0): ('court', 'Front-middle', 'Gate court behind the gatehouse'),
    (1, 1): ('tall', 'Centre', 'Tall tower house'),
    (2, 0): ('stable', 'Front-right', 'Stable part 1 (horse run in front)'),
    (2, 1): ('stable', 'Middle-right', 'Stable part 2'),
    (0, 2): ('enchant', 'Back-left', 'Enchanting tower (option J)'),
    (1, 2): ('enchant', 'Back-middle', 'Enchanting tower part 2: forecourt'),
    (2, 2): ('short', 'Back-right', 'Short tower house, built into the back wall'),
}
MODULE_TITLE = {'front': 'Workshop over vault (U) + garden and well',
                'court': 'Gate court (gatehouse inner rows)',
                'tall': 'Tall tower house', 'stable': 'Stable + horse run',
                'enchant': 'Enchanting tower (J) + forecourt',
                'short': 'Short tower house (into the back wall)'}
WALL_SIDE = {'short': 'back', 'stable': 'right'}   # wall-attached: the curtain they attach to
DRESS_IN = {'garden': 'front', 'paddock': 'stable', 'court': 'court', 'forecourt': 'enchant'}


def plot_box(pi, pj):
    """World footprint (x0, x1, z0, z1) of plot (pi, pj), borders included."""
    return S.cell(PLOT_CELL0[0] + pi, PLOT_CELL0[1] + pj)


def plot_g(pi, pj):
    return PLOT_G.get((pi, pj), PAD_G)


def plots_of(key):
    return sorted(p for p, v in PLOT_MAP.items() if v[0] == DRESS_IN.get(key, key))


def union_box(boxes):
    return (min(b[0] for b in boxes), max(b[1] for b in boxes),
            min(b[2] for b in boxes), max(b[3] for b in boxes))


def module_box(key):
    return union_box([plot_box(*p) for p in plots_of(key)])


def usable_box(key):
    """A module's usable area: its plots' box less the 2-block border round
    the outside (a two-plot module has no seam inside, so the two borders
    between its plots are usable: 12 x 28)."""
    x0, x1, z0, z1 = module_box(key)
    return x0 + BORDER, x1 - BORDER, z0 + BORDER, z1 - BORDER


def module_span(key):
    """(n_x, n_z) plots of a module (1 x 1, 1 x 2 or 2 x 1)."""
    ps = plots_of(key)
    return (len({p[0] for p in ps}), len({p[1] for p in ps}))


GRID = union_box([plot_box(i, j) for i in range(N_PLOTS) for j in range(N_PLOTS)])
RING = (GRID[0] - RING_OUT, GRID[1] + RING_OUT, GRID[2] - RING_OUT, GRID[3] + RING_OUT)
SIDE_N = RING[1] - RING[0] + 1          # 52: curtain outer faces, field face to field face
# Corner towers 8 x 8 centred on the corner seam crossing: 4 each way, i.e. local
# -PROJ..INN from the ring's outer corner = -2..5 (project 2 past the field faces,
# stand 2 proud of the curtain's inner face: the 2 x 2 usable notch of the corner plot)
CORNER_PROJ = K.CORNER_SIZE // 2 - RING_OUT     # 2
CORNER_INN = K.CORNER_SIZE // 2 + RING_OUT - 1  # 5
OVERHEAD = 4                # eaves / turrets this far above the pad do not block a lane
TOWER_GROUND_DOOR = True    # the inner corner block opens into the corner plot's usable area

WALL_G = {'front': 9, 'left': 9, 'right': 9, 'back': 9}   # one g all round (the pads' level)
# Corner towers: key -> ([(side, end)], colourway); storeys = 2 + the step / 6
CORNERS = {
    'fl': ([('front', 'start'), ('left', 'start')], 'light'),
    'fr': ([('front', 'end'), ('right', 'start')], 'dark'),
    'br': ([('right', 'end'), ('back', 'end')], 'light'),   # door faces -z along the right
    'bl': ([('back', 'start'), ('left', 'end')], 'dark'),
}
CURTAIN_CW = 'light'        # one colourway for the whole curtain ring (diorite coping)
GATE_CW = 'light'
GATE_PLOT = (1, 0)          # the gatehouse sits in the front curtain, centred on this plot


def side_cell(side):
    """Origin of the kit frame for a whole side of the ring: kit.frame(cx0, cz0,
    side) with u 0..SIDE_N-1 along the side and d 0..3 the curtain, outer face
    at d 0 (d 0..1 outside the plot grid, d 2..3 in the edge plots' borders)."""
    rx0, rx1, rz0, rz1 = RING
    return {'front': (rx0, rz0), 'left': (rx0, rz0), 'back': (rx0, rz1 - K.MOD_N + 1),
            'right': (rx1 - K.MOD_N + 1, rz0)}[side]


def corner_cell(key):
    """Kit cell whose 'start' / 'end' corner is this ring corner."""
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


def gate_cell():
    return plot_box(*GATE_PLOT)[0], RING[2]


# ---------------------------------------------------------------- buildings (ESTIMATE)
FRONT_LEFT = 'workshop'     # the workshop module: 'workshop' (workshop over material vault,
                            # variant U, the default), 'kitchen' (kitchen house), 'lava'
                            # (lava house) or 'yard' (open yard). Derek may still pick.
WORKSHOP_KEY = 'ore'        # ESTIMATE: which U workshop: 'ore' (blacksmith), 'stone'
                            # (stonemason) or 'portal' (nether portal room)
FRONT_NAMES = {'workshop': 'Workshop over material vault (U)', 'kitchen': 'Kitchen house',
               'lava': 'Lava house', 'yard': 'Open yard'}
# The workshop module is turned a quarter so its door faces +x onto the lane by the gate
# court (world x = AT x - local z, z = AT z + local x). Its 14 x 14 building (module
# local x 1..14, z 2..15) is 2 wider than a usable area (12), so in its two plots it
# stands at module-local x 2..15 (walls; the 2 extra columns in the lane-side border)
# and z 4..17 (row 3 left clear for the FL tower's door); its vault comes with it.
WORKSHOP_AT = (17, 3)       # module-local (x, z) of the turned module's origin
# Enchanting tower J (13 x 13 octagon + lantern posts) turned the same way, door +x onto
# its forecourt: octagon module-local x 6..18, z 1..13 (13 > 12: 1 row in the front
# border, 7 blocks of chamfered face), posts at x 19. Clear of the BL tower's door.
ENCHANT_AT = (20, 0)        # module-local (x, z) of the turned module's origin
ENCHANT_KEEP_X = (ET.X0, ET.X1)   # the tower's own module x range kept (octagon width)
TALL_AT = (0, 0)            # tall tower house cell = its plot: body at local (4, 3), 8 x 10
SHORT_U = 2                 # short tower house at plot-local x 2..9, 'into' the back wall
                            # (2 clear of the BR tower's face for the walk)
STABLE_Z0 = 4               # USER rule: stable inside its two plots: module-local z 4..29
                            # (usable 2..29, less the FR tower's 2 x 2 notch rows 2..3)
STABLE_X1 = R.WS_X0 + 25    # 26 long (v7: 30): what fits in 12 x 28 past the tower notch
STABLE_STALLS = 5           # 26 long has 24 inside = tack 4 + partition 1 + 5 x 3 + 4 dividers
STABLE_POSTS = (7, 12, 16)  # ESTIMATE: roof posts on the loft's walk edge (refit)
STABLE_WAGON = ((9, 11), (17, 19))    # ESTIMATE: the two 3-wide wagon doors (refit)
STABLE_LOFT_DOORS = (4, 18)   # ESTIMATE: the 2 loft doors from the walk (tack end, by the
                            # groom's room ix 20..23)
STABLE_WINDOWS = (2, 6, 14, 22)       # ESTIMATE: ward-wall windows (refit)
STABLE_LIGHTS = (4, 10, 16, 22)       # ESTIMATE: aisle lanterns (refit)
STABLE_W = STABLE_X1 - R.WS_X0 + 1    # 26
STABLE_D = R.WS_DEPTH       # 8 (rooms.py, ESTIMATE): module-local x 6..13 against the wall
STABLE_CLOSED = True        # USER (v6): the loft's walk side is walled, not open
STABLE_RAIL_GAP = ([(1 + ix, 1 + ix) for ix in STABLE_LOFT_DOORS] if STABLE_CLOSED else
                   (1, STABLE_W - 2))
ATTACHED_SIZE = {'short': (K.SHORT['W'], K.SHORT['D']), 'stable': (STABLE_W, STABLE_D)}
DOORS = {'tall': '-z', 'short': '-z'}    # ground doors: both face the front lane
NAMES = {'front': None, 'tall': 'Tall tower house', 'short': 'Short tower house',
         'enchant': 'Enchanting tower', 'stable': 'Stable'}
CW = {'front': 'dark', 'tall': 'light', 'short': 'dark', 'enchant': '-', 'stable': '-'}
NAMES['front'] = FRONT_NAMES[FRONT_LEFT]
BUILDING_KEYS = ['front', 'tall', 'short', 'enchant', 'stable'] if FRONT_LEFT != 'yard' else \
    ['tall', 'short', 'enchant', 'stable']
# Which modules fit one plot as built, and what a single-plot (12 x 12) version needs
FIT_NOTES = {
    'front': 'workshop U is 14 x 14: needs a 12-wide redesign (12 x 14 fits two plots, '
             '12 x 12 one plot; the vault may stay 14 x 14 underground)',
    'enchant': 'octagon 13 x 13: needs an 11 x 11 octagon (or 12 x 12 with a 2-wide door) '
               'for one plot',
    'stable': '26 x 8 lean-to: two plots by length; a one-plot stable would be 12 long '
              '(2 stalls)',
}

# ---------------------------------------------------------------- yard (module-local, ESTIMATE)
GARDEN = (2, 9, 20, 29)     # garden beds (fenced) in the workshop module, x0, x1, z0, z1
WELL = (11, 21)             # well corner (3 x 3) in the workshop module
RUN_X = (2, 5)              # horse run in the stable module: fence at x 2, the stable's
                            # ward wall (x 6) closes it; z = the stable's length
RUN_GATES = (8, 23)         # 2-wide fence gates in the run's lane-side fence (module z)
COURT_PATH_X = (6, 8)       # main route: gate passage straight back through the court
FARM = ('crop', 24, -2, 4, 'dark')  # farm_kit module outside, corner (x, z), g, colourway
PUSH_SIDE = 'left'          # spec growth: push one side out ...
PUSH = 2 * PLOT             # ... by 2 plots (32): the new curtain on the new seam (x -8)
STAKE_EVERY = 8             # cosmetic: a stake post every 8 along the new field faces
SITE = (-20, 85, -6, 85)    # site ground x0, x1, z0, z1 (the hill extended so the
                            # towers, the farm and the staked push fit)
RAMP_W = 3

# ---------------------------------------------------------------- render settings
SCALE = 20                  # px per block, main and rear views
MAIN_PITCH = 48             # main view looks down a little more than iso, into the ward
MAIN_CLIP = {'x': (SITE[0], SITE[1]), 'z': (SITE[2], SITE[3])}
REAR_CLIP = {'x': (12, SITE[1]), 'z': (12, SITE[3])}
CLOSE_SCALE = 28            # px per block, close-ups
EXPLODE_GAP = 8             # exploded plot view: blocks between the plots
EXPLODE_DEPTH = 4           # ... each plot's ground slab, blocks below its pad surface
EXPLODE_SCALE = 28          # px per block
MAP_SCALE = 44              # px per block, plot map
BIG_LABEL = 40              # label font size, exploded view and plot map (readable when shared)
MAIN_LABEL = 32             # label font size, main and rear views
PAD = 2                     # grass round each style-sheet module
TILE_W = 1500               # style-sheet tile width, px (2 columns)
TILE_RENDER = 2600          # tile render long side before it is scaled to TILE_W
TILE_LABEL = 40             # tile label font size before scaling
STYLE_WORKSHOP_SCALE = 30   # px per block for the workshop tile
STYLE_SHORT_U = 4           # style sheet: short tower house at local u 4..11 of a 14-long curtain
OUT = 'out'


def pal(cw):
    return K.PALETTES[cw]


def P2W(p, lx, lz):
    """World (x, z) of plot-local (lx, lz) in plot p."""
    x0, _, z0, _ = plot_box(*p)
    return x0 + lx, z0 + lz


def M2W(key, lx, lz):
    """World (x, z) of module-local (lx, lz): from the module's -x / -z corner
    (0..15 or 0..31 on a two-plot side)."""
    x0, _, z0, _ = module_box(key)
    return x0 + lx, z0 + lz


def attach_u0(key):
    """Kit u0 along the side frame for each wall-attached building."""
    if key == 'short':
        x, _ = P2W(plots_of('short')[0], SHORT_U, 0)
        return x - side_cell('back')[0]
    _, z0 = M2W('stable', 0, STABLE_Z0)
    return z0 - side_cell('right')[1]


def bbox_of(key):
    """Ground footprint (x0, x1, z0, z1) of a building (walls; eaves not included)."""
    if key in WALL_SIDE:
        side = WALL_SIDE[key]
        mode = 'into' if key == 'short' else 'abut'
        return K.wall_attached_box(*side_cell(side), side, attach_u0(key),
                                   *ATTACHED_SIZE[key], mode)
    if key == 'enchant':
        ax, az = M2W('enchant', *ENCHANT_AT)
        return ax - ET.Z1, ax - ET.Z0, az + ET.X0, az + ET.X1
    if key == 'tall':
        x, z = P2W(plots_of('tall')[0], *TALL_AT)
        x0, z0 = x + K.TOWER_OFF[0], z + K.TOWER_OFF[1]
        return x0, x0 + K.TALL['W'] - 1, z0, z0 + K.TALL['D'] - 1
    if key == 'front':
        ax, az = M2W('front', *WORKSHOP_AT)
        if FRONT_LEFT == 'lava':
            return ax - 13, ax - 2, az + 2, az + 13
        return ax - WV.U_BZ[1], ax - WV.U_BZ[0], az + WV.U_BX[0], az + WV.U_BX[1]
    raise KeyError(key)


def gap(a, b):
    """Clear blocks between two boxes (the larger of the x and z gaps)."""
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


def stable_canonical(tw, g):
    """kit.wall_attached builder for the stable: rooms.stable_wall_a (function
    rooms thread, option A, refitted to STABLE_W long) drawn in its own frame
    and shifted to the kit's canonical frame (x 0..W-1, ward face z 0, curtain
    side z D-1; the eave overhangs to z -1)."""
    s = World()
    t, items, info = R.stable_wall_a(s, STABLE_D, g, closed=STABLE_CLOSED, x1=STABLE_X1,
                                     stalls=STABLE_STALLS, posts=STABLE_POSTS,
                                     wagon=STABLE_WAGON, loft_doors=STABLE_LOFT_DOORS,
                                     windows=STABLE_WINDOWS, lights=STABLE_LIGHTS)
    assert t.z0 == 0 and info['loft'] == g + K.WALL_WALK
    for (x, y, z), b in s.items():
        tw.put(x - R.WS_X0, y, z, b.name, **b.props)
    info = dict(info, frame=t)
    info.pop('under', None)
    return info


def attach_pt(key, q):
    """World point of a canonical point q = (x, y, z) of a wall-attached
    building (same map as kit.wall_attached)."""
    side = WALL_SIDE[key]
    mode = 'into' if key == 'short' else 'abut'
    W, D = ATTACHED_SIZE[key]
    f, (a, b, cc, e) = K._attach_map(*side_cell(side), side, attach_u0(key), W, D, mode)
    X, Z = f(0, 0)
    dx, dz = q[0] - 0.5, q[2] - 0.5
    return (X + a * dx + b * dz + 0.5, q[1], Z + cc * dx + e * dz + 0.5)


def stable_pt(ix, y, iz):
    """World point at the centre of stable cell (ix, iz) of rooms' frame
    (interior ix 0..27 from the tack-room end wall, iz 0..6 from the ward wall)."""
    return attach_pt('stable', (1 + ix + 0.5, y, 1 + iz + 0.5))


# ---------------------------------------------------------------- placed modules
TERRAIN = ('grass_block', 'dirt', 'dirt_path', 'gravel', 'farmland', 'water', 'coarse_dirt')
ROT = {'+x': '+z', '-x': '-z', '+z': '-x', '-z': '+x'}   # local -> world, front turned to +x


def place(w, src, at, dy, rotate=False, keep=None):
    """Copy module world `src` into w: local (x, y, z) -> world (at[0] + x,
    y + dy, at[1] + z), or with rotate=True (front turned to face +x):
    (at[0] - z, y + dy, at[1] + x), a quarter turn that keeps hands (doors,
    stairs). keep(pos, block) filters. Returns the placed world positions."""
    out = []
    for (x, y, z), b in src.items():
        if keep is not None and not keep((x, y, z), b):
            continue
        props = dict(b.props)
        if rotate:
            X, Z = at[0] - z, at[1] + x
            for k in ('facing', 'wall'):
                if k in props:
                    props[k] = ROT.get(props[k], props[k])
            if 'axis' in props:
                props['axis'] = {'x': 'z', 'z': 'x'}.get(props['axis'], props['axis'])
            if 'corner' in props:
                props['corner'] = (props['corner'][0], ROT.get(props['corner'][1],
                                                               props['corner'][1]))
        else:
            X, Z = at[0] + x, at[1] + z
        w.put(X, y + dy, Z, b.name, **props)
        out.append((X, y + dy, Z))
    return out


def local_pt(q, at, dy, rotate):
    """World point of a module's local point q (block-centre convention)."""
    x, y, z = q
    if rotate:
        return (at[0] - (z - 0.5) + 0.5, y + dy, at[1] + x)
    return (at[0] + x, y + dy, at[1] + z)


def enchant_tower(w, g):
    """Enchanting tower, option J (enchant_tower_j.build), turned a quarter so
    its door faces +x onto its forecourt: the module's own 16 x 16 plinth,
    gravel yard, front steps and grass are left out (the pad replaces them);
    kept: the octagon (13 x 13, module x 1..13, z 2..14) from the floor up,
    and everything from its walking level up within the octagon's width (the
    door's diorite lantern posts at module z 1, the eaves)."""
    src, info = EJ.build()
    gl = ET.walk_y(0)                             # the module's walking level (2)
    dy = g - gl
    cells = set(ET.CELLS)
    at0 = M2W('enchant', *ENCHANT_AT)
    kx0, kx1 = ENCHANT_KEEP_X

    def keep(p, b):
        x, y, z = p
        if b.name in TERRAIN or z < 1 or not (kx0 <= x <= kx1 and z < PLOT):
            return False
        return (x, z) in cells or y >= gl
    pos = place(w, src, at0, dy, rotate=True, keep=keep)
    at = lambda q: local_pt(q, at0, dy, True)    # noqa: E731
    xs = [p[0] for p in pos]; zs = [p[2] for p in pos]
    top = max(p[1] for p in pos)
    return dict(info, g=g, top=top, box=bbox_of('enchant'), at=at,
                door=at((ET.XM + 0.5, ET.walk_y(0) + 1, ET.Z0)),
                table=at((EJ.TABLE[0] + 0.5, EJ.TABLE[1] + 0.5, EJ.TABLE[2] + 0.5)),
                extent=(min(xs), max(xs), min(zs), max(zs)), top_world=top, dy=dy)


def front_module(w, g):
    """The front-left module (FRONT_LEFT) on its plot, turned so its front
    door faces +x onto the gate court. Nothing is placed outside the plot."""
    k = FRONT_LEFT
    if k == 'workshop':
        src, info = WV.build(WORKSHOP_KEY, 'U', WV.U_G)
        terr = World()
        WV.u_terrain(terr, WV.U_G)
        g0 = WV.U_G
        low = g0 - WV.STOREY - WV.SLAB - 1        # g-9: the deepest slab / ring row

        def keep(p, b):
            x, y, z = p
            t = terr.get(x, y, z)
            if t is not None and t.name == b.name:
                return False                      # the scene's terrain, not the module
            if b.name in TERRAIN or not (0 <= x < WV.PLOT and 0 <= z < WV.PLOT):
                return False                      # eaves past the module trimmed
            if y >= g0 and z < WV.U_BZ[0]:
                return False                      # front eave / door torches over the lane
            return y >= low
    elif k == 'lava':
        src = World()
        info = LH.lava_house(src, 0, 0, 0, pal('light'))
        g0 = 0

        def keep(p, b):
            return b.name not in TERRAIN and 0 <= p[0] < PLOT and 0 <= p[2] < PLOT
    else:                                         # kitchen house (rooms.kitchen)
        src = World()
        t, items, info = R.kitchen(src, 0, 0, 0)
        info = dict(info, frame=t, items=items)
        g0 = 0

        def keep(p, b):
            return b.name not in ('grass_block',) and p[1] >= -1 and \
                0 <= p[0] < PLOT and 0 <= p[2] < PLOT
    dy = g - g0
    at = M2W('front', *WORKSHOP_AT)
    lo = min(p[1] for p in src.blocks if keep(p, src.get(*p))) + dy
    vx0, vx1, vz0, vz1 = at[0] - (PLOT - 1), at[0], at[1], at[1] + PLOT - 1   # module 16 x 16
    if k == 'workshop':                           # room for the vault under the pad
        w.clear(vx0, lo, vz0, vx1, g - 1, vz1)
    pos = place(w, src, at, dy, rotate=True, keep=keep)
    for x in range(vx0, vx1 + 1):                 # pad surface wherever the module left none
        for z in range(vz0, vz1 + 1):
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, 'grass_block')
    top = max(p[1] for p in pos)
    pt = lambda q: local_pt(q, at, dy, True)      # noqa: E731
    door_x = R.KITCHEN_OFF[0] + 1 + R.KITCHEN_DOOR + 0.5 if k == 'kitchen' else 8.0
    return dict(info, g=g, top=top, box=bbox_of('front'), pt=pt, key=k,
                door=pt((door_x, g0 + 1, 2)), low=lo, vault=(vx0, vx1, vz0, vz1))


# ---------------------------------------------------------------- site, ring, plots
def build_site():
    """castle_site's hill, extended to SITE so the towers, the farm and the
    staked push fit on it."""
    w, ground = S.build_site()
    x0, x1, z0, z1 = SITE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) in ground:
                continue
            g = S.natural_ground(x, z)
            ground[(x, z)] = g
            S._column(w, x, z, g)
    return w, ground


def stake_push(w, ground):
    """Stake the next growth step (spec section 5): the left side pushed
    out PUSH. Dashed strips where the lengthened front and back curtains and
    the new left curtain will stand, dashed 8 x 8 outlines with fence posts
    for the two new corner towers, posts along the new field faces. The old
    left curtain then comes down; the old FL / BL corner towers stay as
    mid-wall towers (on the front / back band, outside every plot)."""
    rx0, rx1, rz0, rz1 = RING
    X0 = rx0 - PUSH                                # new left field face
    lo, hi = -CORNER_PROJ, CORNER_INN
    old_l = rx0 + lo                               # old corner towers start here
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
    for x in range(X0 + hi + 1, old_l):            # lengthened front + back curtains
        for d in range(T):
            strip |= {(x, rz0 + d), (x, rz1 - d)}
    for z in range(rz0 + hi + 1, rz1 - hi):        # new left curtain
        for d in range(T):
            strip.add((X0 + d, z))
    for x, z in strip:
        mark(x, z)
    towers = []
    for zc in (rz0, rz1):                          # new corner towers
        tx0, tx1 = X0 + lo, X0 + hi
        tz0, tz1 = (zc + lo, zc + hi) if zc == rz0 else (zc - hi, zc - lo)
        towers.append((tx0, tx1, tz0, tz1))
        for x, z in K.perimeter(tx0, tx1, tz0, tz1):
            corner = x in (tx0, tx1) and z in (tz0, tz1)
            mark(x, z, post=corner)
    for x in range(X0 + hi + STAKE_EVERY, old_l, STAKE_EVERY):   # posts on the field face
        for z in (rz0, rz1):
            mark(x, z, post=True)
    for z in range(rz0 + hi + STAKE_EVERY, rz1 - hi, STAKE_EVERY):
        mark(X0, z, post=True)
    return dict(X0=X0, towers=towers)


def ring_skip():
    """Boxes the curtain leaves to other pieces: corner towers, the gatehouse
    and the building built into the curtain."""
    boxes = [corner_box(k) for k in CORNERS]
    boxes.append(K.gatehouse_box(*gate_cell()))
    boxes.append(bbox_of('short'))                 # 'into': it replaces the curtain there
    return boxes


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
    for k, (walls, cw) in CORNERS.items():
        ws = corner_walls(k)
        gs = [wl[4] for wl in ws]
        n = K.TOWER_STOREYS + (max(gs) - min(gs)) // K.STOREY
        info[f'corner_{k}'] = own.run(f'corner_{k}', K.corner_tower, w, ws, pal(cw), n=n,
                                      ground=ground, inn=CORNER_INN, proj=CORNER_PROJ,
                                      ground_door=TOWER_GROUND_DOOR)
        # the base batter's stair ring stops at the plots' usable areas (towers keep to
        # their footprint there: the 2 x 2 notch, no more)
        bx, bcs = corner_box(k), border_cells()
        for (x, y, z), kk in list(own.of.items()):
            if kk == f'corner_{k}' and not in_box(x, z, bx) and y >= PAD_G and \
                    plot_at(x, z) is not None and (x, z) not in bcs:
                w.remove(x, y, z)


def border_cells():
    """{(x, z): plot} of every border cell that is a lane or under a wall: the
    2-block border of every plot, less the borders between two plots of the
    same module (those are usable)."""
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
    """One pad per plot (castle_site.plinth: cut where the hill is higher,
    cobble plinth where lower), grass on the usable area and gravel on the
    2-block border (the lanes; under the walls the curtain covers it)."""
    order = sorted(PLOT_MAP, key=lambda p: -plot_g(*p))
    for p in order:
        x0, x1, z0, z1 = plot_box(*p)
        own.run('pads', S.plinth, w, ground, x0, x1, z0, z1, plot_g(*p), top='grass_block',
                band='grass_block', buttress=0)
    own.run('pads', paint_lanes, w, ground)


def paint_lanes(w, ground):
    """Gravel on every open border cell (grass or a path at the pad top, nothing on it)."""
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

    # ---- buildings, each inside its own plot(s)
    x, z = P2W(plots_of('tall')[0], *TALL_AT)
    info['tall'] = own.run('tall', K.tower_house, w, x, z, plot_g(*plots_of('tall')[0]),
                           pal(CW['tall']), K.TALL, door=DOORS['tall'])
    info['short'] = own.run('short', K.wall_tower_house, w, *side_cell('back'), 'back',
                            attach_u0('short'), WALL_G['back'], pal(CW['short']), K.SHORT,
                            mode='into', door=DOORS['short'], ground=ground)
    info['enchant'] = own.run('enchant', enchant_tower, w, plot_g(*plots_of('enchant')[0]))
    if FRONT_LEFT != 'yard':
        info['front'] = own.run('front', front_module, w, plot_g(*plots_of('front')[0]))
    # stable: abuts the right curtain, loft floor = the right walk; closed loft (v6):
    # the railing is left out only in front of its 2 doors
    info['stable'] = own.run('stable', K.wall_attached, w, *side_cell('right'), 'right',
                             attach_u0('stable'), WALL_G['right'], stable_canonical,
                             STABLE_W, STABLE_D, mode='abut', walk_door=False,
                             ground=ground, rail_gap=STABLE_RAIL_GAP)

    # ---- the modules' own dressing, then the lanes
    own.run('garden', garden_plot, w, ground, info)
    info['paddock'] = own.run('paddock', paddock_plot, w, ground, info)
    own.run('court', court_plot, w, ground, info)
    info['forecourt'] = own.run('forecourt', forecourt_plot, w, ground, info)
    own.run('pads', paint_lanes, w, ground)
    own.run('yard', yard, w, ground, info)

    # ---- outside: approach ramp, farm module, staked next ward, trees
    def outside():
        gbox = info['gate']['box']
        zend = S.ramp(w, ground, info['gate']['gate'][0], gbox[2] - 1, WALL_G['front'],
                      width=RAMP_W, path_to=SITE[2] + 2)
        ax = info['gate']['gate'][0]
        for x in (ax - 1, ax + RAMP_W):
            for z in (zend - 1, 4):
                g = ground[(x, z)]
                if w.get(x, g, z) is None:
                    K.lantern_post(w, x, g, z)
        info['push'] = stake_push(w, ground)
    own.run('site', outside)
    key, fx, fz, fg, fcw = FARM
    own.run('farm', S.plinth, w, ground, fx, fx + 15, fz, fz + 15, fg, top='grass_block')
    info['farm'] = own.run('farm', F.MODULES[key][0], w, fx, fz, fg, pal(fcw))
    rx0, rx1, rz0, rz1 = RING
    S.trees(w, ground, keep_out=[(rx0 - 6, rx1 + 6, rz0 - 6, rz1 + 6),
                                 (fx - 2, fx + 17, SITE[2], rz0),
                                 (SITE[0], rx0, rz0 - 6, rz1 + 6)])
    K.weather(w)
    return w, ground, info, own


# ---------------------------------------------------------------- module dressing
def lp(key, lx, lz):
    return M2W(key, lx, lz)


def garden_plot(w, ground, info):
    """Workshop module, second plot: fenced kitchen garden, the well, stores."""
    g = plot_g(*plots_of('garden')[0])
    x0, z0 = lp('garden', GARDEN[0], GARDEN[2])
    x1, z1 = lp('garden', GARDEN[1], GARDEN[3])
    K.garden(w, x0, x1, z0, z1, g)
    wx, wz = lp('garden', *WELL)
    K.well(w, wx, wz, g)
    lane_x = usable_box('garden')[1] + 1
    S.path(w, ground, [((x0 + x1) // 2, z0 - 1), (lane_x - 1, z0 - 1)], width=1)   # from its gate
    S.path(w, ground, [(wx + 1, wz + 3), (wx + 1, wz + 4), (lane_x - 1, wz + 4)], width=1)
    lx, lz = lp('garden', 13, 18)
    K.lantern_post(w, lx, g, lz)
    K.stores(w, *lp('garden', 12, 28), g, ['bH', 'Hb'])


def paddock_plot(w, ground, info):
    """Stable module: the horse run between the stable's ward wall and the
    lane, fenced on the lane side and the ends, 2 fence gates to the lane."""
    st = info['stable']
    g = st['g']
    sx0 = st['box'][0]                             # the stable's ward wall
    x0 = lp('paddock', RUN_X[0], 0)[0]
    z0, z1 = st['box'][2], st['box'][3]
    gates = {lp('paddock', 0, zz)[1] + k for zz in RUN_GATES for k in (0, 1)}
    for z in range(z0, z1 + 1):
        if z in gates:
            w.put(x0, g, z, 'oak_fence_gate', facing='+x')
        else:
            w.put(x0, g, z, 'oak_fence')
    for x in range(x0 + 1, sx0):
        for z in (z0, z1):
            w.put(x, g, z, 'oak_fence')
    for x in range(x0 + 1, sx0):                   # grazed ground
        for z in range(z0 + 1, z1):
            if (x * 7 + z * 3) % 5 == 0:
                w.put(x, g - 1, z, 'coarse_dirt')
    trough = (x0 + 1, z0 + 12)
    for z in (trough[1], trough[1] + 7):
        w.put(x0 + 1, g, z, 'cauldron', level=3, fill='water')
    K.stores(w, x0 + 1, z1 - 3, g, ['H', 'h'])
    for z, f in ((z0 + 5, '+z'), (z0 + 17, '-z')):
        w.put(x0 + 2, g, z, 'horse', facing=f)
    for z in (z0, z1):
        w.put(x0, g + 1, z, 'lantern')
    return dict(trough=(trough[0] + 0.5, g, trough[1] + 0.5), fence=(x0, sx0 - 1, z0, z1))


def court_plot(w, ground, info):
    """Gate plot: the gate court behind the gatehouse."""
    g = plot_g(*GATE_PLOT)
    gz1 = info['gate']['box'][3]
    for lx, lz in ((3, 5), (11, 5), (3, 12), (11, 12)):
        x, z = lp('court', lx, lz)
        K.lantern_post(w, x, g, z)
    K.stores(w, *lp('court', 2, 8), g, ['Bh', 'hb', 'B.'])
    K.stores(w, *lp('court', 12, 8), g, ['bB', 'hH'])
    for lx in (3, 4, 5):                                            # hitching rail
        x, z = lp('court', lx, 13)
        w.put(x, g, z, 'oak_fence')
    x0, z0 = lp('court', COURT_PATH_X[0], 0)
    zl = usable_box('court')[3]
    S.path(w, ground, [(x0, gz1 + 1), (x0, zl - 2)], width=3)      # main route to the lane


def forecourt_plot(w, ground, info):
    """Enchanting tower module, second plot: the forecourt in front of its
    door (lantern posts, a path from the door to the lanes, stores)."""
    en = info['enchant']
    g = en['g']
    dx, dz = int(en['door'][0]), int(en['door'][2])
    ux0, ux1, uz0, uz1 = usable_box('forecourt')
    S.path(w, ground, [(dx + 2, dz - 1), (ux1 - 1, dz - 1)], width=3)   # door -> east lane
    S.path(w, ground, [(dx + 6, dz - 1), (dx + 6, uz0)], width=3)       # -> front lane
    for x, z in ((dx + 5, dz - 3), (dx + 5, dz + 3), (ux1 - 1, dz - 3), (ux1 - 1, dz + 3)):
        if w.get(x, g, z) is None:
            K.lantern_post(w, x, g, z)
    K.stores(w, ux1 - 2, uz1 - 2, g, ['bB', 'Hb'])
    return dict(path=(dx + 7.5, g, dz + 0.5))


def yard(w, ground, info):
    """Short paths from the doors to the nearest lane (the lanes themselves
    are the gravel borders)."""
    t = info['tall']
    tx = int(t['door'][0]) if t.get('door') else t['box'][0] + 3
    S.path(w, ground, [(tx - 1, t['box'][2] - 1), (tx - 1, usable_box('tall')[2])], width=2)
    sh = info['short']
    sx = int(sh['door'][0])
    S.path(w, ground, [(sx - 1, sh['box'][2] - 1), (sx - 1, usable_box('short')[2])], width=2)


# ---------------------------------------------------------------- checks
CHECK_KEYS = BUILDING_KEYS + ['garden', 'paddock', 'court', 'forecourt']
RING_KEYS = ['curtain', 'gate'] + [f'corner_{k}' for k in CORNERS]


def plot_at(x, z):
    """The plot (i, j) holding world column (x, z), or None outside the grid."""
    for p in PLOT_MAP:
        x0, x1, z0, z1 = plot_box(*p)
        if x0 <= x <= x1 and z0 <= z <= z1:
            return p
    return None


def in_box(x, z, b):
    return b[0] <= x <= b[1] and b[2] <= z <= b[3]


def notch_cells():
    """The corner towers' 2 x 2 notches in the usable areas (and the tower
    footprints in general), as a set of columns."""
    out = set()
    for k in CORNERS:
        x0, x1, z0, z1 = corner_box(k)
        out |= {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    return out


def check_plots(w, own, info):
    """v8 plot check. For every building and every module's dressing, each
    block above ground (y >= g) is sorted by where it stands:
      usable  - in its own module's usable area (the rule);
      border  - in its own plots' 2-block border (a lane, or under a wall);
                allowed only for a wall-attached building on its wall side;
      nb_border / nb_usable - in another plot's border / usable area;
      out     - outside the plot grid (allowed for an 'into' building in the
                curtain's outer rows; its turret corbels past the field face).
    Underground (below the pad) blocks are checked against the module's
    plots (the vault rule: an underground section stays in its cells).
    Walls: every curtain / tower / gatehouse block inside the grid must be
    in a border, except the corner towers' 2 x 2 notches and the
    gatehouse's inner rows on the gate plot (its building).
    Also: lanes clear (every open border cell free above the pad), 3 clear
    in front of each corner tower's ground door, and the walk all round.
    Returns (rows, fails, warns, notes)."""
    fails, warns, notes, rows = [], [], [], []
    for key in CHECK_KEYS:
        ps = plots_of(key)
        if not ps or (key not in BUILDING_KEYS and key not in DRESS_IN):
            continue
        g = plot_g(*ps[0])
        ub = usable_box(key)
        mb = module_box(key)
        side = WALL_SIDE.get(key)
        blocks = [p for p, k in own.of.items() if k == key and w.get(*p) is not None]
        if not blocks:
            continue
        cat = {'usable': [], 'border': [], 'overhang': [], 'nb_border': [], 'nb_usable': [],
               'out': [], 'under_out': []}
        low = {(x, z) for (x, y, z) in blocks if g <= y < g + OVERHEAD}
        for (x, y, z) in blocks:
            if y < g - 2:                          # underground: stays in the module's plots
                if not in_box(x, z, mb):
                    cat['under_out'].append((x, y, z))
                continue
            if y < g:
                continue                           # the pad / foundation rows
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
        rows.append((key, ps, {k: len(v) for k, v in cat.items()}))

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
            wb = cat['border']
            if side:                               # its wall side is allowed
                gx0, gx1, gz0, gz1 = GRID
                d = {'back': lambda q: q[2] > ub[3], 'right': lambda q: q[0] > ub[1]}[side]
                wb = [q for q in wb if not d(q)]
                if len(wb) < len(cat['border']):
                    notes.append(f'{key}: {len(cat["border"]) - len(wb)} blocks in its '
                                 f'{side} border, in / against the curtain (wall-attached)')
            if wb:
                warns.append(f'{key}: {len(wb)} blocks in its own border, outside the usable '
                             f'area ({cols(wb)})')
        if cat['out']:
            if side == 'back' and key == 'short':
                ins = [q for q in cat['out'] if q[2] <= RING[3]]
                over = [q for q in cat['out'] if q[2] > RING[3]]
                notes.append(f'short: {len(ins)} blocks in the back curtain\'s outer 2 rows (the '
                             f'next plots\' border, where the wall is); {len(over)} of its back '
                             'turret and batter past the field face')
            else:
                fails.append(f'{key}: {len(cat["out"])} blocks outside the plot grid '
                             f'({cols(cat["out"])})')
        if cat['overhang']:
            notes.append(f'{key}: {len(cat["overhang"])} blocks of eaves / turrets overhang its own '
                         f'border at {OVERHEAD}+ above the pad ({cols(cat["overhang"])}); nothing '
                         'stands in the lane')
        if cat['under_out'] and side:
            ins = [q for q in cat['under_out'] if in_box(q[0], q[2], RING)]
            bat = [q for q in cat['under_out'] if q not in ins]
            notes.append(f'{key}: {len(ins)} foundation blocks under the curtain\'s outer rows, '
                         f'{len(bat)} of its plinth batter past the field face (as the curtain\'s)')
            cat['under_out'] = []
        if cat['under_out']:
            warns.append(f'{key}: {len(cat["under_out"])} blocks underground outside its plots '
                         f'({cols(cat["under_out"])})')
    for key in WALL_SIDE:                          # wall-attached: walking level = its pad
        if info[key]['g'] != plot_g(*plots_of(key)[0]):
            fails.append(f'{key}: g {info[key]["g"]} (from the wall\'s g) != its plot pad '
                         f'{plot_g(*plots_of(key)[0])}')
    # walls only in borders
    bc = border_cells()
    notch = notch_cells()
    gb = info['gate']['box']
    gp = plot_box(*GATE_PLOT)
    for k in RING_KEYS:
        cs = {(x, z) for (x, y, z), kk in own.of.items() if kk == k and y >= PAD_G and
              plot_at(x, z) is not None and w.get(x, y, z) is not None}
        bad = sorted(c for c in cs if c not in bc)
        if not bad:
            continue
        if k.startswith('corner_'):
            nb = [c for c in bad if c not in notch]
            notes.append(f'{k}: {len(bad) - len(nb)} columns in the 2 x 2 usable notches of the '
                         'plots at its crossing (kept clear)')
            bad = nb
        elif k == 'gate':
            ins = [c for c in bad if in_box(*c, gp)]
            zs = sorted({z for _, z in ins})
            notes.append(f'gate: {len(ins)} columns of the body\'s inner rows (z {zs[0]}..{zs[-1]}) '
                         'on the gate plot\'s usable area: the gate plot\'s building')
            bad = [c for c in bad if c not in ins]
        if bad:
            fails.append(f'{k}: {len(bad)} columns outside the borders {bad[:5]}')
    # building blocks in a tower notch
    for key in BUILDING_KEYS:
        hit = {(x, z) for (x, y, z), kk in own.of.items() if kk == key and (x, z) in notch
               and y >= PAD_G and w.get(x, y, z) is not None}
        if hit:
            fails.append(f'{key}: {len(hit)} columns in a corner tower\'s footprint')
    # lanes: open border cells clear above the pad
    gx0, gx1, gz0, gz1 = GRID
    lane_hits = {}
    for (x, z), p in bc.items():
        if not (gx0 + BORDER <= x <= gx1 - BORDER and gz0 + BORDER <= z <= gz1 - BORDER):
            continue                               # the ward's edge borders: under the curtain
        g = plot_g(*p)
        for y in range(g, g + 3):
            b = w.get(x, y, z)
            if b is not None:
                k = own.of.get((x, y, z), '?')
                lane_hits.setdefault(k, set()).add((x, z))
                break
    lanes_ok = {k: v for k, v in lane_hits.items() if k not in ('site',)}
    for k, v in sorted(lanes_ok.items()):
        warns.append(f'lane blocked by {k}: {len(v)} columns {sorted(v)[:4]}'
                     f'{" ..." if len(v) > 4 else ""}')
    # 3 clear in front of every corner tower's ground door
    for k in CORNERS:
        ci = info[f'corner_{k}']
        if not ci.get('lane'):
            continue
        lx, lz = ci['lane']
        dx, dz = lx - int(ci['ground_door'][0]), lz - int(ci['ground_door'][2])
        g = ci['g']
        clear = all(w.get(lx + i * dx, y, lz + i * dz) is None for i in range(3)
                    for y in (g, g + 1))
        if not clear:
            fails.append(f'corner_{k}: not 3 clear in front of its ground door ({lx}, {lz})')
    # the walk (rows 1..2 at g + 6) all round, through every walk door
    tb = [corner_box(k) for k in CORNERS] + [info['gate']['box']]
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
    for k in CORNERS:
        for q in info[f'corner_{k}']['doors']:
            x, y, z = int(q[0]), int(q[1] - 1.5), int(q[2])
            if not all(R.passable(w, (x, yy, z)) for yy in range(y, y + K.WALK_DOOR_H)):
                fails.append(f'corner_{k} walk door blocked at {(x, y, z)}')
    return rows, fails, warns, notes


def check_stable(w, info):
    """The right walk stays continuous past the stable, the loft floor is
    flush with it, the railing (row 3) is out only in front of the loft
    doors, the loft's walk side is closed, and the roof tops out at walk + 3.
    Returns a list of failures."""
    st = info['stable']
    walk, x0, x1, z0, z1 = st['walk'], *st['box']
    P, _ = K.frame(*side_cell('right'), 'right')
    xs = sorted({P(0, d)[0] for d in K.WALK_ROWS})
    zr = range(z0 - 2, z1 + 3)
    bad = [(x, z) for x in xs for z in zr
           if w.get(x, walk - 1, z) is None
           or not all(R.passable(w, (x, y, z)) for y in range(walk, walk + 3))]
    loft = all(w.get(x1, walk - 1, z) is not None and R.passable(w, (x1, walk, z))
               for z in range(z0 + 1, z1) if w.get(x1, walk, z) is None)
    top = max(y for (x, y, z) in w.blocks if x0 - 1 <= x <= x1 and z0 <= z <= z1)
    rx = P(0, K.RAIL_ROW)[0]
    opening = {z for _, z in st['rail_open']}
    lo = corner_box('fr')[3] + 1
    hi = corner_box('br')[2] - 1
    rail_in = [z for z in range(lo, hi + 1) if z not in opening
               and (w.get(rx, walk, z) is None or w.get(rx, walk, z).name != K.RAIL)]
    rail_out = [z for z in opening if w.get(rx, walk, z) is not None]
    fails = []
    if bad:
        fails.append(f'walk blocked {bad[:5]}')
    if not loft:
        fails.append('loft not flush')
    if top - walk != 3:
        fails.append(f'roof top walk + {top - walk}')
    if rail_in:
        fails.append(f'railing missing at z {rail_in[:6]}')
    if rail_out:
        fails.append(f'railing blocks the loft at z {rail_out[:6]}')
    holes, doors = [], []
    if STABLE_CLOSED:
        for z in range(z0 + 1, z1):
            for y in range(walk, walk + R.A_ROOF_UP):
                b = w.get(x1, y, z)
                if b is None:
                    holes.append((x1, y, z))
                elif b.name.endswith('_door') and y == walk:
                    doors.append(z)
        if holes:
            fails.append(f'loft wall open at {holes[:6]}')
        if len(doors) != len(STABLE_LOFT_DOORS) or sorted(doors) != sorted(opening):
            fails.append(f'loft doors {doors} do not match the railing gaps {sorted(opening)}')
    stalls = len(info['stable'].get('starts', []))
    print(f'stable: {STABLE_W} long (x {x0}..{x1}, z {z0}..{z1}), {stalls} stalls; walk x {xs}, '
          f'z {zr.start}..{zr.stop - 1} at {walk}: '
          f'{"clear end to end" if not bad else f"BLOCKED {bad[:5]}"}; loft flush: '
          f'{"yes" if loft else "NO"}; roof top {top} = walk + {top - walk}; railing (x {rx}) '
          f'out at z {sorted(opening)}, in on z {lo}..{hi} elsewhere: '
          f'{"OK" if not (rail_in or rail_out) else "FAIL"}; loft wall (x {x1}) '
          f'{"closed, doors at z " + str(sorted(doors)) if STABLE_CLOSED and not holes else "OPEN"}')
    return fails


# ---------------------------------------------------------------- labels
ACCENT_RULE = {             # where each style puts its accents (for labels)
    'tower house': 'quoins + crown',
    'gatehouse': 'arch + machicolations',
    'curtain': 'coping only',
    'corner tower': 'base batter + merlon caps',
    'stable': 'base course + stone gable ends',
    'enchanting tower': 'diorite vertex quoins, string courses, sills; purple glass + amethyst',
    'workshop': 'corner quoins + window lintels',
    'kitchen': 'kitchen-house trim',
    'lava': 'lava-house trim',
}
STYLE = {'tall': 'tower house', 'short': 'tower house', 'enchant': 'enchanting tower',
         'stable': 'stable', 'front': FRONT_LEFT}


def plot_title(p):
    key, pos, what = PLOT_MAP[p]
    return f'{pos}: {what}'


def building_label(k, short=False):
    name, cw = NAMES[k], CW[k]
    if k == 'enchant':
        return name + (' (option J)' if short else
                       ' (option J): stone brick, ' + ACCENT_RULE['enchanting tower'])
    if k == 'front':
        if short:
            return f'{name} ({cw})'
        if FRONT_LEFT == 'workshop':
            return (f'{name}, {WORKSHOP_KEY} ({cw}): 14 x 14 on a 16 x 16 golem vault; door '
                    'on the lane by the gate court')
        return f'{name} ({cw}); door on the lane by the gate court'
    if short:
        return f'{name} ({cw})'
    return f'{name} - {cw}: {pal(cw)["a"]["short"]} {ACCENT_RULE[STYLE[k]]}'


def front_label_pt(info):
    """A point on the workshop's upper part, seen from the front."""
    if FRONT_LEFT == 'yard':
        x0, x1, z0, z1 = usable_box('front')
        return ((x0 + x1) / 2 + 0.5, PAD_G, z0 + 6.5)
    f = info['front']
    bx0, bx1, bz0, bz1 = f['box']
    return ((bx0 + bx1) / 2 + 0.5, f['g'] + 9, bz0)


def main_labels(info, ground):
    t, en, gt, sh, st = (info[k] for k in ('tall', 'enchant', 'gate', 'short', 'stable'))
    fl, fr = info['corner_fl'], info['corner_fr']
    push = info['push']
    nt = push['towers'][0]
    farm = info['farm']
    X0 = push['X0']
    rx0, rx1, rz0, rz1 = RING
    gx0, gx1, gz0, gz1 = GRID
    walk = WALL_G['front'] + K.WALL_WALK
    gx, gz = lp('garden', (GARDEN[0] + GARDEN[1]) // 2, (GARDEN[2] + GARDEN[3]) // 2)
    cb = plot_box(*GATE_PLOT)
    pd = info['paddock']
    fc = info['forecourt']
    labels = [
        L('Corner tower 8 x 8 centred on the corner seam: 4 each way (the 4 plots\' borders '
          '+ a 2 x 2 notch); ground door into the corner plot',
          (fl['box'][0] + 2, fl['top'] - 2, fl['box'][2]), 'left'),
        L(f'Curtain 4 thick CENTRED on the plot seam: parapet + walk row 1 in the next plots\' '
          f'border, walk row 2 + railing in the edge plots\' border; walk at {walk}',
          (rx0 + 10.5, walk + 2, rz0), 'left'),
        L(f'Growth staked: left side pushed out {PUSH} (2 plots); the new curtain stands on '
          'the new seam, the old one comes down and frees both borders',
          (X0 + 1.5, ground[(X0 + 1, 52)] + 0.1, 52.5), 'left'),
        L('New corner tower staked (8 x 8, on the new seam crossing)',
          ((nt[0] + nt[1]) / 2 + 0.5, ground[(nt[0] + 3, nt[2])] + 1, nt[2]), 'left'),
        L('Enchanting tower J + forecourt: 2 plots (octagon 13 wide: 1 row in its front '
          'border)', en['at']((ET.XM + 0.5, EJ.EY + 2, ET.Z0 + 3)), 'left'),
        L('Workshop over vault U (14 x 14) + garden and well: 2 plots (2 columns in its '
          'lane border)', front_label_pt(info), 'left'),
        L('Kitchen garden and well, in the workshop\'s second plot',
          (gx + 0.5, PAD_G + 1, gz + 0.5), 'left'),
        L('Lanes: the plots\' 2-block borders, 4 wide between plots (gravel)',
          (gx0 + 2 * PLOT, PAD_G, gz0 + PLOT + 6.5), 'left'),
        L('Crop farm module (farm_kit): outside the ward by the gate road',
          farm['at'] if farm.get('at') else (FARM[1] + 8, FARM[3], FARM[2]), 'left'),
        L('Approach ramp from the foot of the hill',
          (gt['gate'][0] + 1.5, 6, gt['box'][2] - 4), 'left'),
        L('Gatehouse (light) in the front curtain, centred on the gate plot',
          (gt['box'][0] + 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L('Tall tower house: 1 plot (centre)', (t['box'][0] + 4, t['top'] + 0.5, t['box'][2]),
          'right'),
        L('Gate court: 1 plot; the main route runs through it onto the lanes',
          (cb[0] + COURT_PATH_X[0] + 1.5, PAD_G, cb[3] - 2.5), 'right'),
        L('Horse run: fenced, between the stable and the lane', pd['trough'], 'right'),
        L(f'Stable, 2 plots against the right curtain ({STABLE_W} long, {STABLE_STALLS} '
          'stalls, closed loft, roof at walk + 3)',
          stable_pt(STABLE_W - 4, st['roof_top'] + 1, 6), 'right'),
        L('Short tower house: 1 plot, built into the back curtain\'s border',
          (sh['box'][0] + 4, sh['top'] + 0.5, sh['box'][2]), 'right'),
        L('Corner tower (dark): 52 between field faces, so no interval towers',
          (fr['box'][0] + 3, fr['top'] - 2, fr['box'][2]), 'right'),
        L('Curtain plinth with batter on the slope',
          (rx1 - 8.5, walk - 9, rz0), 'right'),
    ]
    return labels


def rear_labels(info, ground):
    """Points on faces seen from the back right (+x and +z faces)."""
    t, en, sh, st = info['tall'], info['enchant'], info['short'], info['stable']
    br, bl = info['corner_br'], info['corner_bl']
    rx0, rx1, rz0, rz1 = RING
    walk = WALL_G['back'] + K.WALL_WALK
    return [
        L('Corner tower (light), 2 storeys: one g all round, so no step',
          (br['box'][1] + 1, br['top'] - 3, br['box'][2] + 3.5), 'right'),
        L(f'Back curtain at g {WALL_G["back"]} on a plinth with batter (back ground 1..3)',
          (rx0 + 14.5, walk - 4, rz1 + 1), 'right'),
        L('Right curtain on the right seam: outer 2 rows in the next plots\' border',
          (rx1 + 1, walk - 2, 40.5), 'left'),
        L('Corner tower (dark)', (bl['box'][0] + 3.5, bl['top'] - 3, bl['box'][3] + 1),
          'right'),
        L(building_label('tall', True), (t['box'][0] + 4, t['top'] - 4, t['box'][3] + 1),
          'left'),
        L('Short tower house (dark) built into the back curtain: its back wall is the '
          'field face, the walk runs through its first floor',
          (sh['box'][0] + 2.5, sh['top'] - 4, sh['box'][3] + 1), 'right'),
        L('Stable loft closed on the walk side: stone-brick wall, 2 doors, railing back on',
          (st['box'][1] + 1, st['walk'] + 1.5, stable_pt(12, 0, 6)[2]), 'left'),
        L(building_label('enchant', True) + ': enchanting room on level 4 (purple glass), '
          'spire with the bell chamber',
          (en['box'][0] + 6.5, EJ.EY + en['dy'] + 2, en['box'][3] + 1), 'left'),
    ]


# ---------------------------------------------------------------- counting
MOD_NAMES = {
    'curtain': ('Curtain (the whole ring, on the plot seams)', CURTAIN_CW),
    'gate': ('Gatehouse', GATE_CW),
    'corner_fl': ('Corner tower, front left', CORNERS['fl'][1]),
    'corner_fr': ('Corner tower, front right', CORNERS['fr'][1]),
    'corner_br': ('Corner tower, back right', CORNERS['br'][1]),
    'corner_bl': ('Corner tower, back left', CORNERS['bl'][1]),
    'tall': ('Tall tower house (centre plot)', CW['tall']),
    'short': ('Short tower house (back-right plot, into the back curtain)', CW['short']),
    'enchant': ('Enchanting tower (option J, back-left + back-middle plots)', 'own accents'),
    'front': (FRONT_NAMES[FRONT_LEFT] + (f' ({WORKSHOP_KEY})' if FRONT_LEFT == 'workshop' else '')
              + ', front-left + middle-left plots', CW['front']),
    'stable': (f'Stable (right plots, {STABLE_W} long, {STABLE_STALLS} stalls + closed loft)',
               CW['stable']),
    'garden': ('Garden and well (workshop module, 2nd plot)', '-'),
    'paddock': ('Horse run (stable module)', '-'),
    'court': ('Gate court dressing (gate plot)', '-'),
    'forecourt': ('Enchanting forecourt (enchanting module, 2nd plot)', '-'),
    'pads': ('Plot pads (9 pads: plinths, retaining faces)', '-'),
    'yard': ('Door paths', '-'),
    'farm': ('Crop farm module (outside)', FARM[4]),
    'site': ('Approach + stake (ramp, posts, staked push)', '-'),
}

RING_MODS = [k for k in MOD_NAMES if k in ('curtain', 'gate') or k.startswith('corner')]


def materials_md(w, own):
    keys = list(MOD_NAMES)
    def built(x, y, z):                            # gravel lanes are ground, like paths
        return w.get(x, y, z).name != LANE
    per = {k: K.count(w, keep=lambda x, y, z, k=k: own.of.get((x, y, z)) == k and built(x, y, z))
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
    rx0, rx1, rz0, rz1 = RING
    md = ['# Modular castle vision: bill of materials', '',
          'Block counts for the walled ward (vision.py v8: the wall on the plot borders; '
          f'3 x 3 plots of 16 x 16 = 48 x 48, the 4-thick curtain centred on the plot seams, '
          f'ring {rx1 - rx0 + 1} x {rz1 - rz0 + 1} field face to field face, 8 x 8 corner towers '
          'on the corner seam crossings; workshop, enchanting tower and stable as two-plot '
          'modules, the short tower house built into the back curtain), per module and in '
          'total. Terrain is excluded (natural stone, dirt, grass, gravel lanes, paths, trees, '
          'farmland, crops, water). Each module includes its own foundation (plinth, cut '
          'facing, batter, buttresses); "Plot pads" is the 9 plot pads\' plinths and retaining '
          'faces. A door counts once. "Stone bricks (all kinds)" is plain + cracked + mossy '
          '(about 70 / 18 / 12). "Dressing" is hay, barrels, fences, lanterns, torches, '
          'banners, the well roof and ladders. The farm module\'s own extras (composters, '
          'animals, flowers ...) are in "Other". All sizes are proposals (ESTIMATE).', '',
          '\n'.join(rows), '', '## Every block', '', '\n'.join(full), '']
    with open(f'{OUT}/vision_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/vision_materials.md')
    print('\n'.join(rows))
    return per, tot, sub


# ---------------------------------------------------------------- style sheet
STYLE_TILES = [   # (key, title, style, colourway, view)
    ('tall', 'Tower house, tall', 'tower house', 'light', 'front-left'),
    ('short', 'Tower house, short, built into the curtain', 'tower house', 'dark',
     'front-left'),
    ('gate', 'Gatehouse in the curtain', 'gatehouse', GATE_CW, 'front-left'),
    ('workshop', f'Workshop over material vault, U ({WORKSHOP_KEY})', 'workshop', 'dark',
     'front-left'),
    ('enchant', 'Enchanting tower, option J', 'enchanting tower', 'light', 'front-left'),
    ('curtain', 'Curtain segment (one cell side, 16 long)', 'curtain', CURTAIN_CW,
     'front-left'),
    ('corner', f'Corner tower 8 x 8 on the seam crossing (local -{CORNER_PROJ}..{CORNER_INN}) with curtain stubs', 'corner tower', 'light',
     'front-right'),
]


def standalone(key, cw):
    """One module alone on a flat grass pad (cell origin 0, 0; walking level 0)."""
    w = World()
    p = pal(cw)
    cp = pal(CURTAIN_CW)
    if key == 'tall':
        info = K.tower_house(w, 0, 0, 0, p, K.TALL)
    elif key == 'short':                          # as placed: built into a curtain
        side, mode, door = 'back', 'into', DOORS['short']
        skip = [K.wall_attached_box(0, 0, side, STYLE_SHORT_U, K.SHORT['W'], K.SHORT['D'], mode)]
        K.curtain(w, 0, 0, 0, cp, side, u0=0, u1=13, skip=skip)
        info = K.wall_tower_house(w, 0, 0, side, STYLE_SHORT_U, 0, p, K.SHORT, mode=mode,
                                  door=door)
        info['accents'] = [t for t in info['accents'] if not t[0].startswith('Chimney')] + \
            [('Walk door 2 x 3 at g+6',
              info['walk_doors'][0], 'left')]
    elif key == 'gate':
        skip = [K.gatehouse_box(0, 0)]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=-3, u1=18, skip=skip)
        info = K.gatehouse(w, 0, 0, 0, p)
    elif key == 'enchant':                        # the thread's own module, as built there
        w, info = EJ.build()
        info = dict(info, labels=EJ.iso_labels(info), cam=EJ.CAM, own=True)
        return w, info, p
    elif key == 'workshop':                       # the thread's own module (cut pad, vault)
        w, info = WV.build(WORKSHOP_KEY, 'U', WV.U_G)
        g, gl = info['g'], info['g'] - WV.STOREY
        x0, z0 = WV.U_BX[0], WV.U_BZ[0]
        a_name, b_name = info['palette']['a']['name'], info['palette']['b']['name']
        labs = [L('Golem vault, whole plot (cut at x 0)', (0, gl + 2.0, 5.0), 'left'),
                L('Vault ceiling = workshop floor', (0, g - 1.5, 5.0), 'left'),
                L(f'Quoins ({a_name})', (x0, g + 2.5, z0), 'left'),
                L('Door x 7-8', (8.0, g + 1.0, z0), 'right'),
                L(f'Window lintel ({b_name})', (WV.U_SHOP_WIN_X[0] + .5, g + 2.0, z0), 'right'),
                L('Steep slate gable', (8.5, info['ridge'] - 4, 6.5), 'right')]
        if 'chimney' in info['room']:
            labs.append(L('Forge chimney', info['room']['chimney'], 'right'))
        info = dict(info, labels=labs, clip={'x': (WV.U_VAULT[0], WV.PLOT + WV.TER_SIDE)},
                    own=True, scale=STYLE_WORKSHOP_SCALE)
        return w, info, info['palette']
    elif key == 'curtain':
        info = K.curtain(w, 0, 0, 0, p, 'front')
        info['accents'].append(('Ends always meet a tower or the gatehouse',
                                (15.5, 4, 1.5), 'right'))
    else:
        walls = [(0, 0, 'front', 'start', 0), (0, 0, 'left', 'start', 0)]
        skip = [K.corner_box(0, 0, 'front', 'start', CORNER_INN, CORNER_PROJ)]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=0, u1=9, skip=skip)
        K.curtain(w, 0, 0, 0, cp, 'left', u0=0, u1=9, skip=skip)
        info = K.corner_tower(w, walls, p, inn=CORNER_INN, proj=CORNER_PROJ,
                              ground_door=TOWER_GROUND_DOOR)
        # the 1-wide ground door is in the inner corner, out of sight from the
        # field side: it is shown in vision_towers.png instead
        info['accents'] = [t for t in info['accents'] if not t[0].startswith('Ground door')]
    (x0, _, z0), (x1, _, z1) = w.bounds()
    for x in range(x0 - PAD, x1 + PAD + 1):           # small grass pad round it
        for z in range(z0 - PAD, z1 + PAD + 1):
            if w.get(x, -1, z) is None:
                w.put(x, -1, z, 'grass_block')
            w.put(x, -2, z, 'dirt')
    K.weather(w)
    return w, info, p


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
         'Wall pieces: curtain = coping only (plain stone-brick railing on the city face); '
         'corner tower = base batter + merlon caps; gatehouse = arch + machicolations.',
         'v8: the curtain stands on the plot borders, centred on the seam (2 rows each side); '
         'corner towers 8 x 8 centred on the seam crossings. (Interval towers only once a side '
         'passes 48 between towers.)']
    foot_h = 40 + 36 * len(foot)
    W = 2 * margin + cols * TILE_W + (cols - 1) * gap_
    H = 2 * margin + head_h + sum(row_h) + (rows_n - 1) * gap_ + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Modular castle kit: buildings and wall pieces, two colourways, '
           'one material list', font=font(46), fill=INK)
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
    """Stack renders vertically on one sheet under a title."""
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
    labels.append(L(f'Inner 2 rows of the body on the gate plot\'s usable area (z {gpz + BORDER}'
                    f'..{gb[3]}): the gate plot\'s building', (gb[0], gt['T'] - 1, gb[3] - 0.5),
                    'left'))
    render(w, iso('front-left', yaw=35), f'{OUT}/vision_gatehouse.png', labels=labels,
           scale=CLOSE_SCALE, clip={'x': (gb[0] - 8, gb[1] + 8), 'z': (gb[2] - 3, gb[3] + 2),
                                    'y': (3, None)},
           title='Gatehouse (light) in the front curtain, centred on the gate plot: front 1 '
                 'outside the field face, towers project 3')
    # corner towers: FL from outside and from the ward, BR from the back
    fl, br = info['corner_fl'], info['corner_br']
    pl = pal(CORNERS['fl'][1])
    fx0, fx1, fz0, fz1 = fl['box']
    gx0, _, gz0, _ = GRID
    outside = [L('Corner: ' + K.accent_text(t, pl), pt, side)
               for t, pt, side in fl['accents'][:3]] + \
              [L(f'8 x 8 centred on the seam crossing ({gx0}, {gz0}): 4 blocks each way, '
                 f'projects {CORNER_PROJ} past both field faces',
                 (fx0, fl['g'] + 6, fz0 + 1.5), 'left'),
               L('Curtain coping (diorite), no interval towers on the run',
                 (RING[0], walk + 2.3, fz1 + 8.5), 'right')]
    render(w, iso('front-left'), f'{OUT}/_tiles/towers_out.png', labels=outside,
           scale=CLOSE_SCALE, clip={'x': (fx0 - 4, gx0 + 1), 'z': (fz0 - 4, fz1 + 14),
                                    'y': (2, None)})   # the curtain and tower only
    nx, nz = gx0 + BORDER, gz0 + BORDER
    inside = [L('Walk door 2 x 3 at g+6 (front)', fl['doors'][0], 'left'),
              L('Walk door 2 x 3 at g+6 (left)', fl['doors'][1], 'right'),
              L('Ground door 1 wide in the inner corner, 3 clear in front of it',
                fl['ground_door'], 'right'),
              L(f'The tower\'s 2 x 2 notch in the corner plot\'s usable area (local 2..3)',
                (nx + 2.0, fl['g'] + 1.0, nz + 1.0), 'right'),
              L('The plot\'s border here is under the curtain: the usable area starts at '
                'its inner face', (nx + 6.5, PAD_G, nz), 'left'),
              L('Inner railing (stone-brick wall) on row 3; walk 2 wide on rows 1..2',
                (gx0 + 6.5, walk + 0.6, RING[2] + K.RAIL_ROW + 0.5), 'left')]
    wi = World()                                   # the workshop left out
    for pos, b in w.items():
        if own.of.get(pos) != 'front':
            wi.put(*pos, b.name, **b.props)
        elif pos[1] == PAD_G - 1:
            wi.put(*pos, 'grass_block')
    render(wi, iso('back-right', pitch=42), f'{OUT}/_tiles/towers_in.png', labels=inside,
           scale=CLOSE_SCALE, clip={'x': (fx0 + 2, gx0 + 10), 'z': (fz0 + 2, gz0 + 10),
                                    'y': (PAD_G - 1, None)})
    bx0, bx1, bz0, bz1 = br['box']
    sh = info['short']
    back = [L(f'Back curtain at g {WALL_G["back"]}, same as every side: no step in the towers; '
              'here 2 long, to the short tower house',
              (bx0 - 1.0, WALL_G['back'] + K.WALL_WALK - 2, RING[3] + 1), 'left'),
            L('Short tower house built into the back curtain', (sh['box'][0] + 3.5,
                                                                 sh['top'] - 4, RING[3] + 1),
              'left'),
            L('Plinth with batter down to the back slope (ground 1..3)',
              (bx0 - 10.5, 4, RING[3] + 2), 'left'),
            L(f'Corner tower (light), 2 storeys: deck at {br["top"] + 1}',
              (bx1 + 1, br['top'] - 2, bz0 + 3.5), 'right'),
            L('Merlon caps (diorite)', (bx1 + 0.5, br['top'] + 2.5, bz1 - 0.5), 'right')]
    render(w, iso('back-right', pitch=30), f'{OUT}/_tiles/towers_back.png', labels=back,
           scale=CLOSE_SCALE, clip={'x': (bx0 - 18, bx1 + 3), 'z': (bz0 - 3, bz1 + 4),
                                    'y': (0, None)})
    stack([f'{OUT}/_tiles/towers_out.png', f'{OUT}/_tiles/towers_in.png',
           f'{OUT}/_tiles/towers_back.png'], f'{OUT}/vision_towers.png',
          'Corner towers 8 x 8 centred on the corner seam crossings: front left from outside '
          'and from the ward; back right from behind')


def wallhouse_closeup(w, info):
    sh = info['short']
    x0, x1, z0, z1 = sh['box']
    g, walk = sh['g'], sh['walk']
    dl, dr = sh['walk_doors']
    p = plots_of('short')[0]
    px0, px1, pz0, pz1 = plot_box(*p)
    ward = [L(f'Walk door 2 x 3 at {walk} (back walk): the walk runs through the first floor',
              dl, 'left'),
            L(f'Ground door at g {g}, into its plot', sh['door'], 'left'),
            L(f'Back-right plot, pad {g}: the house stands in its usable area (local '
              f'{x0 - px0}..{x1 - px0}, 4 rows deep) and its back border, where the curtain is',
              (x0, g + 1, z0 + 0.5), 'left'),
            L('Lane (the plot\'s 2-block border) along its west side', (px0 + 1.0, g, pz0 + 6.5),
              'left'),
            L('Crown and turrets stand clear above the parapet',
              (x0 + 4, sh['top'] + 0.5, z0), 'right'),
            L(f'g {g} = the back curtain\'s g, so the first floor ({walk}) is the walk level',
              (x0 + 5.5, walk + 2, z0), 'right'),
            L('Chimney on the side wall, not the curtain side', sh['accents'][4][1], 'right')]
    render(w, iso('front-left', pitch=45), f'{OUT}/_tiles/wallhouse_in.png', labels=ward,
           scale=CLOSE_SCALE, clip={'x': (px0 - 1, px1 + 1), 'z': (pz0 - 1, RING[3] + 3),
                                    'y': (g - 4, sh['ridge'] + 3)})
    east = [L(f'Walk door 2 x 3 at {walk} (other side): walk in one door, out the other',
              dr, 'left'),
            L('Chimney stack over the side wall', sh['accents'][4][1], 'left'),
            L('Front: banners, windows from the first floor up', (x0 + 3.5, walk + 2, z0),
              'left'),
            L('Back walk: 2 to the corner tower\'s walk door, railing on the city face',
              (x1 + 1.5, walk + 0.6, RING[3] - K.RAIL_ROW + 0.5), 'right')]
    render(w, iso('front-right', pitch=40), f'{OUT}/_tiles/wallhouse_east.png', labels=east,
           scale=CLOSE_SCALE, clip={'x': (px0, px1 + 6), 'z': (pz0 + 6, RING[3] + 3),
                                    'y': (g - 4, sh['ridge'] + 3)})
    outside = [L('Back wall = the curtain\'s field face: the curtain is continuous',
                 (x0 + 2.5, walk - 3, z1 + 1), 'right'),
               L('Parapet stops at the house walls, like at any wall tower',
                 (x1 + 1.5, walk + 1.5, z1 + 1), 'left'),
               L('Turret corbelled out over the field face', (x0, sh['top'] + 2, z1 + 2),
                 'left')]
    render(w, iso('back-right', pitch=34), f'{OUT}/_tiles/wallhouse_out.png',
           labels=outside, scale=CLOSE_SCALE,
           clip={'x': (px0, px1 + 4), 'z': (z0 - 4, RING[3] + 6), 'y': (0, sh['ridge'] + 3)})
    stack([f'{OUT}/_tiles/wallhouse_in.png', f'{OUT}/_tiles/wallhouse_east.png',
           f'{OUT}/_tiles/wallhouse_out.png'], f'{OUT}/vision_wallhouse.png',
          'Short tower house built into the back curtain, on the back-right plot: from the '
          'ward and from outside')


STABLE_SECTION_SCALE = 64   # px per block on the section (so it matches the iso panels)
STABLE_SECTION_IX = 13      # section through stall 3 and the near wagon door (rooms frame ix)


def stable_closeup(w, info):
    st = info['stable']
    g, walk, top, loft = st['g'], st['walk'], st['roof_top'], st['loft']
    x0, x1, z0, z1 = st['box']
    mx0, mx1, mz0, mz1 = module_box('stable')
    wa, wb = STABLE_WAGON
    stall = R.A_TACK + 1 + 2 * (R.STALL + 1) + 1          # stall 3, middle cell
    clip = {'x': (mx0 - 1, RING[1] + 5), 'z': (mz0 - 8, mz1 + 6)}
    pd = info['paddock']
    ward = [L('Roof exception: tops out at walk + 3', stable_pt(16, top + 1, 6), 'left'),
            L(f'Ward wall 6 high (g {g} to the loft floor), then the roof falls to it',
              stable_pt(20, g + 4, -1.5), 'left'),
            L('Wagon door onto the horse run: 3 fence gates, 3 high',
              stable_pt(wb[0] + 1, g + 1.2, -1.5), 'left'),
            L(f'Horse run (x {pd["fence"][0] + 1}..{pd["fence"][1]}): fenced, 2 gates to the lane',
              pd['trough'], 'left'),
            L(f'Lane: the plots\' 2-block border (x {mx0}..{mx0 + 1}) + the next plots\' 2',
              (mx0 + 0.5, g, mz0 + 20.5), 'left'),
            L('Second wagon door', stable_pt(wa[0] + 1, g + 1.2, -1.5), 'left'),
            L(f'Two plots, usable 12 x 28: stable {STABLE_W} long (z {z0}..{z1}), clear of the '
              'corner tower\'s notch and door', stable_pt(STABLE_W - 2.5, loft + 1.5, 3), 'right'),
            L('Corner tower\'s ground door: 3 clear in front (row z ' f'{z0 - 1})',
              info['corner_fr']['ground_door'], 'right'),
            L('Corner tower: the walk door is not touched',
              (x1 + 2, walk + 4, info['corner_fr']['box'][3] + 0.5), 'right')]
    render(w, iso('front-left', pitch=35), f'{OUT}/_tiles/stable_ward.png', labels=ward,
           scale=CLOSE_SCALE, clip=clip)
    lw = st['walk']
    da, db = STABLE_LOFT_DOORS
    loftv = [L('Hay loft floor = wall-walk level (g+6)', stable_pt(10, loft, 4), 'left'),
             L('Loft closed on the walk side: stone-brick wall up to the roof (posts kept)',
               (x1 + 1, lw + 1.5, stable_pt(12, 0, 6)[2]), 'right'),
             L('Door from the walk into the loft (1 of 2)',
               (x1 + 1, lw + 1, stable_pt(da, 0, 6)[2]), 'right'),
             L('Second loft door, by the groom\'s room',
               (x1 + 1, lw + 1, stable_pt(db, 0, 6)[2]), 'right'),
             L('Railing back on along the stable; out only at the 2 doors',
               (x1 + 1.5, lw + 0.6, stable_pt(18, 0, 6)[2]), 'right'),
             L('Hay bales under the low eaves', stable_pt(13, loft + 1, 1), 'left'),
             L('Roof posts on the walk edge carry the high side',
               stable_pt(STABLE_POSTS[1], loft + 1.5, 6), 'right'),
             L("Groom's room: bed, chest, lantern", stable_pt(STABLE_W - 5, loft + 1, 4), 'left'),
             L('Ladder up from the tack room', stable_pt(st['ladder'][0], loft + 0.5,
                                                         st['ladder'][1]), 'left')]
    render(w, iso('front-left', pitch=52), f'{OUT}/_tiles/stable_loft.png', labels=loftv,
           scale=CLOSE_SCALE, clip=dict(clip, z=(mz0 - 2, mz1 + 3), y=(0, loft)))
    back = [L('Loft wall on the walk side: stone brick, 3 high, up to the roof\'s high edge',
              (x1 + 1, lw + 2, stable_pt(16, 0, 6)[2] + 2), 'left'),
            L('Loft doors (2): dark oak, 1 wide, from the walk',
              (x1 + 1, lw + 1, stable_pt(db, 0, 6)[2]), 'left'),
            L('Inner railing (row 3) back on in front of the wall',
              (x1 + 1.5, lw + 0.6, stable_pt(8, 0, 6)[2]), 'right'),
            L(f'Wall walk 2 wide at {lw} (field parapet cut away in this view)',
              (x1 + 2.5, lw, stable_pt(24, 0, 6)[2]), 'right')]
    render(w, iso('back-right', pitch=35), f'{OUT}/_tiles/stable_back.png', labels=back,
           scale=CLOSE_SCALE, clip={'x': (mx0 - 1, RING[1] - 1), 'z': (mz0 - 3, mz1 + 1),
                                    'y': (0, top + 3)})
    ground_v = [L(f'{STABLE_STALLS} stalls, 3 x 3 each: gate, hay bale, water trough',
                  stable_pt(stall, g + 1, 5), 'left'),
                L('Curtain = back wall of every stall', (x1 + 1, g + 2.5, (z0 + z1) / 2), 'right'),
                L('Aisle 3 wide along the ward wall', stable_pt(16, g, 1), 'left'),
                L('Tack room: chests, golden-carrot barrel, lectern, item frames',
                  stable_pt(1.5, g + 0.5, 4.5), 'right'),
                L('Wagon doors in the ward wall', stable_pt(wb[0] + 1, g + 0.5, -1), 'left')]
    render(w, iso('front-left', pitch=55), f'{OUT}/_tiles/stable_stalls.png', labels=ground_v,
           scale=CLOSE_SCALE, clip=dict(clip, z=(mz0 - 2, mz1 + 3), y=(0, g + 2)))
    zs = int(stable_pt(STABLE_SECTION_IX, 0, 0)[2])
    sec = [L(f'Roof exception: tops out at walk + 3 ({top}, walk {walk})',
             stable_pt(STABLE_SECTION_IX, top + 1, 6), 'left'),
           L(f'Wall walk {walk} = loft floor', (RING[1] - 1.5, walk, zs), 'right'),
           L('Field parapet + merlon', (RING[1] + 0.5, walk + 1.5, zs), 'right'),
           L('Curtain 4 thick on the seam: the stable\'s back wall',
             (x1 + 2.5, walk - 4, zs), 'right'),
           L('Railing row 3 (out only at the 2 loft doors)', (x1 + 1.5, walk + 0.5, zs),
             'right'),
           L('Loft wall on the walk side, up to the roof', (x1 + 0.5, walk + 2.5, zs), 'right'),
           L('Hay loft (closed)', stable_pt(STABLE_SECTION_IX, loft + 0.5, 3), 'left'),
           L('Stall: hay bale and trough against the curtain',
             stable_pt(STABLE_SECTION_IX, g + 0.5, 5), 'right'),
           L('Aisle', stable_pt(STABLE_SECTION_IX, g + 0.5, 1), 'left'),
           L('Wagon door in the ward wall (3 high)', stable_pt(STABLE_SECTION_IX, g + 2, -1),
             'left'),
           L(f'Horse run and lane (g {g})', (mx0 + 3.5, g, zs), 'left')]
    render(w, ortho('front'), f'{OUT}/_tiles/stable_section.png', labels=sec,
           scale=STABLE_SECTION_SCALE,
           clip={'x': (mx0 - 2, x1 + 5), 'z': (zs, zs), 'y': (g - 3, top + 2)}, ruler=True,
           grid=True)
    stack([f'{OUT}/_tiles/stable_ward.png', f'{OUT}/_tiles/stable_back.png',
           f'{OUT}/_tiles/stable_loft.png', f'{OUT}/_tiles/stable_stalls.png',
           f'{OUT}/_tiles/stable_section.png'],
          f'{OUT}/vision_stable.png',
          f'Stable, one two-plot module on the right plots, against the right curtain ({STABLE_W} '
          f'long, {STABLE_STALLS} stalls): from the ward, from the walk, the loft, the stalls, '
          'a section')


ENCHANT_SCALE = 18          # px per block (the tower is 47 high)
FRONT_SCALE = 24


def moved(lab, f):
    """A module label moved into the ward with point map f."""
    return L(lab.text, f(lab.at), lab.side)


def enchant_closeup(w, info):
    en = info['enchant']
    f = en['at']
    g, dy = en['g'], en['dy']
    ex0, ex1, ez0, ez1 = en['box']
    mx0, mx1, mz0, mz1 = module_box('enchant')
    ux0, ux1, uz0, uz1 = usable_box('enchant')
    out = [L('Enchanting tower, option J (enchant-tower thread), 13 x 13 octagon, 47 high',
             f((ET.XM + 0.5, EJ.TOP + 3, ET.Z0 + 2)), 'left'),
           L(f'Octagon 13 wide in a 12-deep usable area: its front face (7 blocks) stands in the '
             f'front border (z {mz0 + 1}), the lane there is 3 wide',
             (ex0 + 6.5, g + 1, ez0), 'left'),
           L(f'Back-left + back-middle plots, one module (usable 28 x 12, x {ux0}..{ux1}): '
             'tower turned to face +x onto its forecourt', (ux1 - 2.5, g, uz0 + 0.5), 'right'),
           L('Door + diorite-wall lantern posts, onto the forecourt', en['door'], 'right'),
           L('Level 4 enchanting room: full-height purple glass',
             f((ET.XM + 2, EJ.EY + 2.5, ET.Z0)), 'right'),
           L('Diorite vertex quoins every other step, string courses, window sills (J)',
             f((ET.X1 - ET.CHAMFER + 0.5, ET.walk_y(1) + 2.5, ET.Z0)), 'right'),
           L('Back curtain in the plots\' back border', (mx0 + 26.5, PAD_G + K.WALL_WALK + 0.6,
                                                        mz1 - K.RAIL_ROW + RING_OUT + 0.5),
             'right')]
    render(w, iso('front-right', pitch=30), f'{OUT}/_tiles/enchant_out.png', labels=out,
           scale=ENCHANT_SCALE, clip={'x': (mx0 + 2, mx1 + 1), 'z': (mz0, mz1),
                                      'y': (g - 4, None)})
    # the cutaway in the tower's own frame (as drawn in the enchant-tower thread)
    src, inf = EJ.build()
    render(src, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/_tiles/enchant_cut.png', labels=EJ.cut_labels(inf), scale=EJ.CUT_SCALE,
           clip={'x': (ET.X0 - 1, ET.X1 + 1), 'z': (ET.ZM, ET.Z1 + 1),
                 'y': (ET.walk_y(0) - 3, EJ.TOP)})
    stack([f'{OUT}/_tiles/enchant_out.png', f'{OUT}/_tiles/enchant_cut.png'],
          f'{OUT}/vision_enchant.png',
          'Enchanting tower (option J), a two-plot module at the back left; cutaway of its four '
          'levels (in its own frame)')


def front_closeup(w, info):
    px0, px1, pz0, pz1 = module_box('front')
    if FRONT_LEFT == 'yard':
        render(w, iso('front-right', pitch=40), f'{OUT}/vision_front.png',
               labels=[L('Open yard', front_label_pt(info), 'left')],
               scale=FRONT_SCALE, clip={'x': (px0, px1 + 1), 'z': (pz0 + 2, pz1 + 1)},
               title='Workshop plots: open yard')
        return
    fr = info['front']
    pt, g = fr['pt'], fr['g']
    g0 = WV.U_G if FRONT_LEFT == 'workshop' else 0
    bx0, bx1, bz0, bz1 = fr['box']
    ux0, ux1, uz0, uz1 = usable_box('front')
    clip = {'x': (px0, px1 + 2), 'z': (pz0 + BORDER, pz1 - BORDER), 'y': (PAD_G - 2, None)}
    out = [L(building_label('front'), (bx1 + 1, g + 3, bz0 + 2.5), 'right'),
           L('Door on the lane by the gate court (turned to face +x)', fr['door'], 'right'),
           L(f'Building 14 wide in a 12-wide usable area: its 2 east columns (x {ux1 + 1}..'
             f'{px1}) stand in its border, the lane beside it is 2 wide',
             (bx1 + 1, g + 1, bz1 - 2.5), 'right'),
           L(f'Kitchen garden and well in the second plot (z {pz0 + PLOT}..{pz1})',
             (lp('garden', 5, GARDEN[2])[0] + 0.5, g + 1, lp('garden', 5, GARDEN[2])[1]),
             'right'),
           L(f'Back wall at x {bx0}: the usable area\'s edge, against the left curtain\'s inner '
             'face (the border there is under the wall)', (bx0 + 0.5, g + 1, bz0), 'left')]
    if FRONT_LEFT == 'workshop' and 'chimney' in fr['room']:
        out.append(L('Forge chimney stack', pt(fr['room']['chimney']), 'left'))
    render(w, iso('front-right', yaw=60, pitch=30), f'{OUT}/_tiles/front_out.png', labels=out,
           scale=FRONT_SCALE, clip=clip)
    paths = [f'{OUT}/_tiles/front_out.png']
    if FRONT_LEFT == 'workshop':
        zc = int(pt((7.0, 0, 0))[2])               # cut through the door (module x 7)
        vx0, vx1, vz0, vz1 = fr['vault']
        c = lambda y, zl: pt((7.0, y, zl))         # noqa: E731  (points on the cut face)
        cut = [L(f'Workshop (drop room) at g {g}: forge, anvils, deposit barrels', c(g0, 9.5),
                 'left'),
               L('Workshop floor = the vault\'s ceiling slab (g-2, g-1)', c(g0 - 1.5, 5.5),
                 'left'),
               L('Golem vault, one room, chests 3 high round the walls (cellar walk g-6)',
                 c(g0 - 6, 8.5), 'left'),
               L(f'Vault 16 x 16 moved with the building (x {vx0}..{vx1}): its east 2 columns '
                 'run under the gate plot\'s border', c(g0 - 7, 0.5), 'right'),
               L('Door from the lane', fr['door'], 'right'),
               L('Steep slate gable', c(fr['ridge'] - 2, 8.5), 'right')]
        render(w, iso('front-right', pitch=24, yaw=20), f'{OUT}/_tiles/front_cut.png',
               labels=cut, scale=FRONT_SCALE + 8,
               clip={'x': (px0, vx1 + 1), 'z': (zc, bz1 + 2),
                     'y': (fr['low'], fr['ridge'] + g - g0 + 1)})
        paths.append(f'{OUT}/_tiles/front_cut.png')
    stack(paths, f'{OUT}/vision_front.png',
          f'Workshop module (2 plots, left column): {FRONT_NAMES[FRONT_LEFT]}'
          + ('; section through its door and vault' if FRONT_LEFT == 'workshop' else ''))


# ---------------------------------------------------------------- the plots on their own
def pieces():
    """The exploded view's pieces: one per module (a two-plot module as one
    piece). Returns [(key, plots, box, (dx, dz))]."""
    out, seen = [], set()
    for p in sorted(PLOT_MAP, key=lambda q: (q[1], q[0])):
        key = PLOT_MAP[p][0]
        if key in seen:
            continue
        seen.add(key)
        ps = plots_of(key)
        i0, j0 = min(q[0] for q in ps), min(q[1] for q in ps)
        out.append((key, ps, module_box(key), (i0 * EXPLODE_GAP, j0 * EXPLODE_GAP)))
    return out


def exploded_world(w, own, info):
    """Each module's plot(s) cut out of the assembled ward and moved apart by
    EXPLODE_GAP, on a fresh ground slab EXPLODE_DEPTH deep: grass on the
    usable area, gravel on the 2-block border (a two-plot module's inner
    borders are usable, so grass). Left out: the curtain, the towers, the
    gatehouse and everything outside the plots. A module's own blocks go
    with it even where they stand past its plots (the short tower house's
    rows in the curtain, the workshop vault's 2 east columns)."""
    out = World()
    ring = set(RING_KEYS) | {'site', 'farm'}
    bc = border_cells()
    owner_mod = {k: DRESS_IN.get(k, k) for k in CHECK_KEYS}
    placed = {}
    off = {key: d for key, _, _, d in pieces()}
    boxes = {key: box for key, _, box, _ in pieces()}
    lows = {}
    for key, ps, (x0, x1, z0, z1), (dx, dz) in pieces():
        g = min(plot_g(*p) for p in ps)
        ylo = g - 1 - EXPLODE_DEPTH
        lows[key] = ylo
        vb = info['front']['vault'] if key == 'front' and FRONT_LEFT == 'workshop' else None
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(ylo, g - 1):
                    if vb is None or not in_box(x, z, vb):
                        out.put(x + dx, y, z + dz, 'dirt')
                out.put(x + dx, g - 1, z + dz, LANE if (x, z) in bc else 'grass_block')
        placed[key] = 0
    for (x, y, z), b in w.items():
        k = own.of.get((x, y, z))
        if k in ring or b.name in ('oak_log', 'oak_leaves'):
            continue
        mod = owner_mod.get(k)
        if mod is None:                            # pads, paths, terrain: by position
            mod = next((m for m, bx in boxes.items() if in_box(x, z, bx)), None)
            if mod is None:
                continue
            g = plot_g(*plots_of(mod)[0])
            if y < g - 1 or (y == g - 1 and b.name in ('grass_block', LANE, 'cobblestone',
                                                       'stone_bricks', 'stone', 'dirt')):
                continue                           # the fresh slab is already there
        else:
            g = plot_g(*plots_of(mod)[0])
            if y < lows[mod] and not (mod == 'front' and FRONT_LEFT == 'workshop'):
                continue
        dx, dz = off[mod]
        out.put(x + dx, y, z + dz, b.name, **b.props)
        placed[mod] += 1
    return out, placed


def exploded_labels(info):
    lab = []
    sh, st, t, en = info['short'], info['stable'], info['tall'], info['enchant']
    off = {key: d for key, _, _, d in pieces()}

    def at(key, q):
        dx, dz = off[key]
        return (q[0] + dx, q[1], q[2] + dz)
    for key, ps, (x0, x1, z0, z1), (dx, dz) in pieces():
        g = plot_g(*ps[0])
        n = len(ps)
        names = ' + '.join(PLOT_MAP[p][1].lower() for p in ps)
        text = f'{MODULE_TITLE[key]}: {n} plot{"s" if n > 1 else ""} ({names})'
        if key == 'stable':
            pt, side = stable_pt(STABLE_W - 6, st['roof_top'] + 1, 6), 'right'
        elif key == 'front':
            pt, side = front_label_pt(info), 'left'
        elif key == 'tall':
            pt, side = (t['box'][0] + 4, t['top'] + 0.5, t['box'][2]), 'right'
        elif key == 'short':
            pt, side = (sh['box'][0] + 4, sh['top'] + 0.5, sh['box'][2]), 'right'
        elif key == 'enchant':
            pt, side = en['at']((ET.XM + 0.5, EJ.EY + 2, ET.Z0 + 3)), 'left'
        else:                                      # court
            pt, side = (x0 + COURT_PATH_X[0] + 1.5, g, z0 + 9.5), 'left'
        lab.append(L(text, at(key, pt), side))
    # the border and the merged seam
    tb = plot_box(*plots_of('tall')[0])
    lab.append(L('2-block border round every plot (gravel): lanes inside the ward, the '
                 'curtain\'s place on the ward\'s edge', at('tall', (tb[0] + 8.5, PAD_G, tb[2] + 0.5)),
                 'right'))
    eb = module_box('enchant')
    lab.append(L('Two-plot module: no seam inside, the 2 + 2 borders between its plots are '
                 'usable (28 x 12)', at('enchant', (eb[0] + PLOT + 6.5, PAD_G, eb[2] + 3.5)),
                 'left'))
    ux0, ux1, uz0, uz1 = usable_box('court')
    lab.append(L('Usable area 12 x 12 (local 2..13), grass', at('court', (ux1 - 0.5, PAD_G,
                                                                         uz0 + 2.5)), 'right'))
    return lab


def plot_map(info):
    """Top-down plan: each plot's usable area (grass) and 2-block border
    (gravel / path, alternating per plot so the seams show; a two-plot
    module's inner borders grass), the curtain on the seams, the towers, the
    gatehouse, the buildings' wall footprints, the garden, the well and the
    horse run."""
    m = World()
    rx0, rx1, rz0, rz1 = RING
    gate = info['gate']['box']
    towers = [corner_box(k) for k in CORNERS]
    bc = border_cells()
    for p, (key, _, _) in PLOT_MAP.items():
        x0, x1, z0, z1 = plot_box(*p)
        alt = LANE if (p[0] + p[1]) % 2 == 0 else 'sand'
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                m.put(x, 0, z, alt if (x, z) in bc else 'grass_block')
    for x in range(rx0 - CORNER_PROJ, rx1 + CORNER_PROJ + 1):
        for z in range(rz0 - CORNER_PROJ, rz1 + CORNER_PROJ + 1):
            if K._inside(x, z, towers):
                m.fill(x, 0, z, x, 3, z, 'polished_andesite')
            elif K._inside(x, z, [gate]):
                m.fill(x, 0, z, x, 3, z, 'chiseled_stone_bricks')
            elif rx0 <= x <= rx1 and rz0 <= z <= rz1 and not (
                    rx0 + K.WALL_THICK <= x <= rx1 - K.WALL_THICK and
                    rz0 + K.WALL_THICK <= z <= rz1 - K.WALL_THICK):
                if K._inside(x, z, [info['short']['box']]):
                    continue
                m.fill(x, 0, z, x, 1, z, 'stone_bricks')
    mats = {'front': 'spruce_planks', 'tall': 'polished_diorite', 'short': 'deepslate_tiles',
            'enchant': 'amethyst_block', 'stable': 'bricks'}
    for k in BUILDING_KEYS:
        x0, x1, z0, z1 = info[k]['box']
        if k == 'enchant':                         # the octagon's own cells, turned
            ax, az = M2W('enchant', *ENCHANT_AT)
            for cx, cz in ET.CELLS:
                m.fill(ax - cz, 1, az + cx, ax - cz, 2, az + cx, mats[k])
            continue
        m.fill(x0, 1, z0, x1, 2, z1, mats[k])
    gx0, gz0 = lp('garden', GARDEN[0], GARDEN[2])
    gx1, gz1 = lp('garden', GARDEN[1], GARDEN[3])
    m.fill(gx0, 0, gz0, gx1, 0, gz1, 'green_wool')
    wx, wz = lp('garden', *WELL)
    m.fill(wx, 1, wz, wx + 2, 1, wz + 2, 'cobblestone')
    m.put(wx + 1, 1, wz + 1, 'water')
    fx0, fx1, fz0, fz1 = info['paddock']['fence']
    for x, z in K.perimeter(fx0, fx1, fz0, fz1):
        m.put(x, 1, z, 'oak_fence')
    return m


def plot_map_labels(info):
    lab = []
    for key, ps, box, _ in pieces():
        n = len(ps)
        ux0, ux1, uz0, uz1 = usable_box(key)
        names = ' + '.join(PLOT_MAP[p][1] for p in ps)
        text = (f'{names}: {MODULE_TITLE[key]} ({n} plot{"s" if n > 1 else ""}, usable '
                f'{ux1 - ux0 + 1} x {uz1 - uz0 + 1})')
        if key in BUILDING_KEYS:
            bx0, bx1, bz0, bz1 = info[key]['box']
            pt = ((bx0 + bx1) / 2 + 0.5, 3, (bz0 + bz1) / 2 + 0.5)
        else:
            pt = ((ux0 + ux1) / 2 + 0.5, 1, (uz0 + uz1) / 2 + 0.5)
        side = 'left' if min(p[0] for p in ps) == 0 and n > 1 or ps[0][0] == 0 else 'right'
        if key == 'court':
            side = 'left'
        lab.append(L(text, pt, side))
    rx0, rx1, rz0, rz1 = RING
    gx0, gx1, gz0, gz1 = GRID
    fl = corner_box('fl')
    gb = info['gate']['box']
    lab += [L(f'Curtain 4 thick centred on the seam: 2 rows in the edge plots\' border, 2 in '
              f'the next plots\'; {rx1 - rx0 + 1} x {rz1 - rz0 + 1} field face to field face',
              (rx1 - 1.5, 2, (rz0 + rz1) / 2 - 6), 'right'),
            L('Corner tower 8 x 8 centred on the seam crossing (2 x 2 notch in the corner plot)',
              ((fl[0] + fl[1]) / 2 + 0.5, 4, (fl[2] + fl[3]) / 2 + 0.5), 'left'),
            L('Gatehouse in the front curtain, centred on the gate plot (inner 2 rows on it)',
              ((gb[0] + gb[1]) / 2 + 0.5, 4, gb[2] + 1.5), 'right'),
            L('Lane 4 wide = 2 + 2 border on a seam (gravel / sand alternate per plot)',
              (gx0 + 2 * PLOT + 0.5, 1, gz0 + PLOT + 8.5), 'right')]
    return lab


def main():
    w, ground, info, own = build()
    fails = check_stable(w, info)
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
    rx0, rx1, rz0, rz1 = RING
    ex, placed = exploded_world(w, own, info)
    print('exploded pieces (blocks):', placed)
    render(ex, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_plots_exploded.png',
           labels=exploded_labels(info), scale=EXPLODE_SCALE,
           style=Style(label_size=BIG_LABEL),
           title=f'The 9 plots of the ward, {EXPLODE_GAP} apart (no wall, towers or gatehouse): '
                 'each plot a 12 x 12 usable area in a 2-block border; two-plot modules in one '
                 'piece')
    render(plot_map(info), ortho('top'), f'{OUT}/vision_plots_map.png',
           labels=plot_map_labels(info), scale=MAP_SCALE, ruler=True,
           style=Style(label_size=BIG_LABEL),
           title=f'Plot map: 3 x 3 plots of 16 x 16 (x/z {GRID[0]}..{GRID[1]}), the curtain on '
                 f'the plot borders (ring {rx1 - rx0 + 1} x {rz1 - rz0 + 1}); gate at the bottom')
    render(w, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_iso.png',
           labels=main_labels(info, ground), scale=SCALE, clip=MAIN_CLIP,
           style=Style(label_size=MAIN_LABEL),
           title='Modular castle v8: the wall on the plot borders, 9 plots of 16 x 16 inside, '
                 'every building inside its plot(s)')
    render(w, iso('back-right'), f'{OUT}/vision_rear.png', labels=rear_labels(info, ground),
           scale=SCALE, clip=REAR_CLIP, style=Style(label_size=MAIN_LABEL),
           title='Modular castle v8: from the back right')
    closeups(w, info, own)
    wallhouse_closeup(w, info)
    stable_closeup(w, info)
    enchant_closeup(w, info)
    front_closeup(w, info)
    style_sheet()
    materials_md(w, own)


if __name__ == '__main__':
    main()
