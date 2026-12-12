"""Modular castle: the vision. One walled ward on the shared hill.

v7 (PROPOSED, pending Derek's pick): **the wall outside the plots.**
Derek: "What 9 plots are we using in the ward?" and "Show me the ward
without the wall, and each plot separately on one view with spacing between
them." Under the v5 wall rules the 4-thick curtain sat inside the edge cells'
outer rows, so it ate 4..6 rows of 8 of the 9 plots and buildings straddled
plot seams. Here (WALL_OUTSIDE = True) the ward's interior is exactly 3 x 3
whole 16 x 16 plots (48 x 48, x/z 24..71) and the curtain (the v5 profile:
parapet row 0, 2-wide walk rows 1..2 at g+6, inner railing row 3) runs in a
4-wide BAND outside the plot grid, so the ring is 56 x 56 (x/z 20..75). The
8 x 8 corner towers sit on the band corners and project 4 outward (local
-4..3, flush with the band's inner face, so they take nothing from the
plots; entered from the walk). The gatehouse is in the front band over the
gate plot's front edge (its body's inner 2 rows stand on the gate plot).
Every building lies inside its own plot(s) with a margin; wall-attached
buildings attach to the band's inner face. WALL_OUTSIDE = False brings back
the v5 inside-the-cells ring (48 outer) with the same plot placements; the
plot check then reports what no longer fits.

Plot map (i = left..right, j = front..back; front = gate side, downhill):

    |        | Left                    | Middle                      | Right            |
    | Back   | Enchanting tower (J)    | Short tower house, built    | Stable part 2    |
    |        |                         | into the back wall          |                  |
    | Middle | Garden and well         | Tall tower house (crown 13) | Stable part 1    |
    | Front  | Workshop over vault (U) | Gate court                  | Horse paddock    |

The stable is one 16 x 32 two-plot module (right-middle + right-back),
abutting the right band: rooms.stable_wall_a refitted to 30 long (6
stalls; 7 need 34), loft closed with 2 walk doors, roof at walk + 3 (the
approved exception). Every plot is one pad: 9 (the gate's level) except the
tall tower house's plot on the crown at 13; flights at the plot edges.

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

# ---------------------------------------------------------------- plots and wall (v7)
WALL_OUTSIDE = True         # PROPOSED (v7): the curtain in a band OUTSIDE the 3 x 3 plots.
                            # False: the v5 ring inside the edge cells' outer rows
BAND = K.WALL_THICK if WALL_OUTSIDE else 0   # band width outside the plot grid (= the
                            # curtain's 4 rows: parapet, walk 1..2, railing)
PLOT = S.MOD                # USER: plots are 16 x 16
PLOT_CELL0 = (1, 1)         # castle_site cell of plot (0, 0): the plot grid x/z 24..71
N_PLOTS = 3                 # USER: a 3 x 3 first ward
PLOT_MARGIN = 1             # ESTIMATE: a building keeps 1 clear to its plot's edge (paths
                            # run on the seams), so buildings in different plots are 2+ apart
PAD_G = 9                   # ESTIMATE: every plot's pad level = the gate's g ...
PLOT_G = {(1, 1): 13}       # ... except the tall tower house's plot on the crown (ground 13..15)
# plot -> (module key, position name, what stands there). The stable is one
# module over two plots (key 'stable' on both).
PLOT_MAP = {
    (0, 0): ('front', 'Front-left', 'Workshop over vault (U, blacksmith)'),
    (1, 0): ('court', 'Front-middle', 'Gate court behind the gatehouse'),
    (2, 0): ('paddock', 'Front-right', 'Horse paddock (fenced, water trough, hay)'),
    (0, 1): ('garden', 'Middle-left', 'Garden and well'),
    (1, 1): ('tall', 'Centre', 'Tall tower house'),
    (2, 1): ('stable', 'Middle-right', 'Stable part 1'),
    (0, 2): ('enchant', 'Back-left', 'Enchanting tower (option J)'),
    (1, 2): ('short', 'Back-middle', 'Short tower house, built into the back wall'),
    (2, 2): ('stable', 'Back-right', 'Stable part 2'),
}
WALL_SIDE = {'short': 'back', 'stable': 'right'}   # wall-attached: the band they attach to


def plot_box(pi, pj):
    """World footprint (x0, x1, z0, z1) of plot (pi, pj)."""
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


GRID = union_box([plot_box(i, j) for i in range(N_PLOTS) for j in range(N_PLOTS)])
RING = (GRID[0] - BAND, GRID[1] + BAND, GRID[2] - BAND, GRID[3] + BAND)   # curtain outer faces
SIDE_N = RING[1] - RING[0] + 1          # 56 (outside) / 48 (inside)
# Corner towers 8 x 8 at local -PROJ..INN from the ring's outer corner on both axes:
# outside: -4..3 (project 4, flush with the band's inner face, no ground door: the
# inner corner meets only curtain); inside (v5): -3..4 (1 proud, ground door).
CORNER_INN, CORNER_PROJ = ((K.WALL_THICK - 1, K.CORNER_SIZE - K.WALL_THICK) if WALL_OUTSIDE
                           else (K.CORNER_IN, K.CORNER_OUT))
TOWER_GROUND_DOOR = not WALL_OUTSIDE

# Curtain g per side (v7: one g, 9, all round: every plot next to the band is at 9, so
# the walk is 6 above them on every side and there is no step in the corner towers; the
# back curtain stands on a plinth up to 7 high. v5 inside mode: back 3, as before)
WALL_G = {'front': 9, 'left': 9, 'right': 9, 'back': 9 if WALL_OUTSIDE else 3}
# Corner towers: key -> ([(side, end)], colourway); storeys = 2 + the step / 6
CORNERS = {
    'fl': ([('front', 'start'), ('left', 'start')], 'light'),
    'fr': ([('front', 'end'), ('right', 'start')], 'dark'),
    'br': ([('back', 'end'), ('right', 'end')], 'light'),
    'bl': ([('back', 'start'), ('left', 'end')], 'dark'),
}
CURTAIN_CW = 'light'        # one colourway for the whole curtain ring (diorite coping)
GATE_CW = 'light'
GATE_PLOT = (1, 0)          # the gatehouse sits in the front band over this plot's front edge


def side_cell(side):
    """Origin of the kit frame for a whole side of the ring: kit.frame(cx0, cz0,
    side) with u 0..SIDE_N-1 along the side and d 0..3 the band, outer face
    at d 0."""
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
FRONT_LEFT = 'workshop'     # front-left plot: 'workshop' (workshop over material vault,
                            # variant U, the default), 'kitchen' (kitchen house), 'lava'
                            # (lava house) or 'yard' (open yard). Derek may still pick.
WORKSHOP_KEY = 'ore'        # ESTIMATE: which U workshop: 'ore' (blacksmith), 'stone'
                            # (stonemason) or 'portal' (nether portal room)
FRONT_NAMES = {'workshop': 'Workshop over material vault (U)', 'kitchen': 'Kitchen house',
               'lava': 'Lava house', 'yard': 'Open yard'}
# The front-left module is turned a quarter so its door faces +x onto the gate court
# (world x = plot x1 - local z, z = plot z0 + local x). Its own layout puts the
# building 14 x 14 at local x 1..14, z 2..15 (front strip 2, BACK 0), so it stands
# flush with the plot's -x edge (against the left band) with 1 on the sides and the
# 2-wide front strip on the gate-court side. Eaves past the plot are trimmed.
ENCHANT_AT = (0, 0)         # enchanting tower module origin in its plot: local x 1..13,
                            # z 1..14 (lantern posts z 1, octagon z 2..14) -> plot 1..13 x
                            # 1..14: margins 1 left / 2 right, 1 front / 1 back
TALL_AT = (0, 0)            # tall tower house cell = its plot: body at local (4, 3), 8 x 10
SHORT_U = 4                 # short tower house at plot-local x 4..11 (centred), 'into' the
                            # back band: back wall on the field face, 4 rows in the plot
STABLE_X1 = R.WS_X0 + 29    # USER (v7): the stable is a 16 x 32 two-plot module; refit to
                            # 30 long (1 margin each end): 34 -> 30
STABLE_STALLS = 6           # 7 stalls need 4 + 1 + 7 x 3 + 6 = 32 inside (34 long); 30 long
                            # has 28 inside = tack 4 + partition 1 + 6 x 3 + 5 dividers
STABLE_POSTS = (7, 14, 21)  # ESTIMATE: roof posts on the loft's walk edge (refit)
STABLE_WAGON = ((10, 12), (18, 20))   # ESTIMATE: the two 3-wide wagon doors (refit)
STABLE_LOFT_DOORS = (4, 22)   # ESTIMATE: the 2 loft doors from the walk (tack end, by the
                            # groom's room ix 24..27)
STABLE_WINDOWS = (2, 6, 15, 24, 26)   # ESTIMATE: ward-wall windows (refit)
STABLE_LIGHTS = (4, 11, 18, 25)       # ESTIMATE: aisle lanterns (refit)
STABLE_W = STABLE_X1 - R.WS_X0 + 1    # 30
STABLE_D = R.WS_DEPTH       # 8 (rooms.py, ESTIMATE)
STABLE_CLOSED = True        # USER (v6): the loft's walk side is walled, not open
STABLE_RAIL_GAP = ([(1 + ix, 1 + ix) for ix in STABLE_LOFT_DOORS] if STABLE_CLOSED else
                   (1, STABLE_W - 2))
STABLE_Z_MARGIN = PLOT_MARGIN   # 1 clear to the paddock and to the back band
ATTACHED_SIZE = {'short': (K.SHORT['W'], K.SHORT['D']), 'stable': (STABLE_W, STABLE_D)}
DOORS = {'tall': '-z', 'short': '-z'}    # ground doors: the tall house onto the flight from
                            # the gate court, the short one into its plot
NAMES = {'front': None, 'tall': 'Tall tower house', 'short': 'Short tower house',
         'enchant': 'Enchanting tower', 'stable': 'Stable'}
CW = {'front': 'dark', 'tall': 'light', 'short': 'dark', 'enchant': '-', 'stable': '-'}
NAMES['front'] = FRONT_NAMES[FRONT_LEFT]
BUILDING_KEYS = ['front', 'tall', 'short', 'enchant', 'stable'] if FRONT_LEFT != 'yard' else \
    ['tall', 'short', 'enchant', 'stable']

# ---------------------------------------------------------------- yard (plot-local, ESTIMATE)
GARDEN = (2, 9, 2, 13)      # garden beds (fenced), plot-local x0, x1, z0, z1 in plot (0, 1)
WELL = (11, 6)              # well corner (3 x 3), plot-local, in plot (0, 1)
PADDOCK_FENCE = 1           # paddock fence 1 in from its plot edge
PADDOCK_GATES = [('-x', 7), ('+z', 7)]   # fence gates (side, local position, 2 wide):
                            # to the gate court, and to the stable yard
FLIGHT_X = (6, 8)           # 3-wide flights in the middle column (plot-local x 6..8 =
                            # the gate passage's line), at the tall plot's front and back
LANE_X = 14                 # left column lane: plot-local x 14..15 of the left plots
                            # (the workshop's front strip, then past the garden and the
                            # enchanting tower), level at 9
FARM = ('crop', 24, -2, 4, 'dark')  # farm_kit module outside, corner (x, z), g, colourway
PUSH_SIDE = 'left'          # spec growth: push one side out ...
PUSH = 2 * PLOT             # ... by 2 plots (32): the new plots stay on the 16 grid
                            # (x -8..23), the old left band becomes part of them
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
MAP_SCALE = 22              # px per block, plot map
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


def attach_u0(key):
    """Kit u0 along the side frame for each wall-attached building."""
    if key == 'short':
        x, _ = P2W(plots_of('short')[0], SHORT_U, 0)
        return x - side_cell('back')[0]
    z0 = module_box('stable')[2] + STABLE_Z_MARGIN
    return z0 - side_cell('right')[1]


def bbox_of(key):
    """Ground footprint (x0, x1, z0, z1) of a building (walls; eaves not included)."""
    if key in WALL_SIDE:
        side = WALL_SIDE[key]
        mode = 'into' if key == 'short' else 'abut'
        return K.wall_attached_box(*side_cell(side), side, attach_u0(key),
                                   *ATTACHED_SIZE[key], mode)
    if key == 'enchant':
        x, z = P2W(plots_of('enchant')[0], ENCHANT_AT[0], ENCHANT_AT[1])
        return x + 1, x + 13, z + 1, z + 14
    if key == 'tall':
        x, z = P2W(plots_of('tall')[0], *TALL_AT)
        x0, z0 = x + K.TOWER_OFF[0], z + K.TOWER_OFF[1]
        return x0, x0 + K.TALL['W'] - 1, z0, z0 + K.TALL['D'] - 1
    if key == 'front':
        px0, px1, pz0, pz1 = module_box('front')
        if FRONT_LEFT == 'lava':
            return px1 - 13, px1 - 2, pz0 + 2, pz0 + 13
        return px1 - 15, px1 - 2, pz0 + 1, pz0 + 14       # local z 2..15, x 1..14, turned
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
    """Enchanting tower, option J (enchant_tower_j.build), in place: the
    module's own 16 x 16 plinth, gravel yard, front steps and grass are left
    out (the plot pad replaces them); kept: the octagon (13 x 13, local x
    1..13, z 2..14) from the floor up, and everything from its walking level
    up inside the plot (the door's diorite lantern posts at z 1, the eaves)."""
    src, info = EJ.build()
    gl = ET.walk_y(0)                             # the module's walking level (2)
    dy = g - gl
    cells = set(ET.CELLS)
    at0 = P2W(plots_of('enchant')[0], *ENCHANT_AT)

    def keep(p, b):
        x, y, z = p
        if b.name in TERRAIN or z < 1 or not (0 <= x < PLOT and z < PLOT):
            return False
        return (x, z) in cells or y >= gl
    pos = place(w, src, at0, dy, keep=keep)
    at = lambda q: local_pt(q, at0, dy, False)   # noqa: E731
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
                return False                      # eaves past the plot trimmed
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
    px0, px1, pz0, pz1 = module_box('front')
    at = (px1, pz0)
    lo = min(p[1] for p in src.blocks if keep(p, src.get(*p))) + dy
    if k == 'workshop':                           # room for the vault under the pad
        w.clear(px0, lo, pz0, px1, g - 1, pz1)
    pos = place(w, src, at, dy, rotate=True, keep=keep)
    for x in range(px0, px1 + 1):                 # pad surface wherever the module left none
        for z in range(pz0, pz1 + 1):
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, 'grass_block')
    top = max(p[1] for p in pos)
    pt = lambda q: local_pt(q, at, dy, True)      # noqa: E731
    door_x = R.KITCHEN_OFF[0] + 1 + R.KITCHEN_DOOR + 0.5 if k == 'kitchen' else 8.0
    return dict(info, g=g, top=top, box=bbox_of('front'), pt=pt, key=k,
                door=pt((door_x, g0 + 1, 2)), low=lo)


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


def plot_pads(w, ground, own):
    """One pad per plot (castle_site.plinth: cut where the hill is higher,
    cobble plinth where lower, a stone-brick edge row that shows the plot's
    border). The higher plots first, so the lower ones face the bank between
    them with a retaining wall."""
    order = sorted(PLOT_MAP, key=lambda p: -plot_g(*p))
    for p in order:
        x0, x1, z0, z1 = plot_box(*p)
        own.run('pads', S.plinth, w, ground, x0, x1, z0, z1, plot_g(*p), top='grass_block',
                buttress=0)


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
    # stable: abuts the right band, loft floor = the right walk; closed loft (v6):
    # the railing is left out only in front of its 2 doors
    info['stable'] = own.run('stable', K.wall_attached, w, *side_cell('right'), 'right',
                             attach_u0('stable'), WALL_G['right'], stable_canonical,
                             STABLE_W, STABLE_D, mode='abut', walk_door=False,
                             ground=ground, rail_gap=STABLE_RAIL_GAP)

    # ---- the plots' own dressing
    own.run('garden', garden_plot, w, ground, info)
    info['paddock'] = own.run('paddock', paddock_plot, w, ground, info)
    own.run('court', court_plot, w, ground, info)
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


# ---------------------------------------------------------------- plot dressing
def lp(p, lx, lz):
    return P2W(p, lx, lz)


def garden_plot(w, ground, info):
    """Middle-left: fenced kitchen garden and the well, at the plot's pad."""
    p = plots_of('garden')[0]
    g = plot_g(*p)
    x0, z0 = lp(p, GARDEN[0], GARDEN[2])
    x1, z1 = lp(p, GARDEN[1], GARDEN[3])
    K.garden(w, x0, x1, z0, z1, g)
    wx, wz = lp(p, *WELL)
    K.well(w, wx, wz, g)
    S.path(w, ground, [((x0 + x1) // 2, z0 - 1), (lp(p, LANE_X, 0)[0], z0 - 1)], width=1)
    S.path(w, ground, [(wx + 1, wz + 3), (wx + 1, wz + 4), (lp(p, LANE_X, 0)[0], wz + 4)],
           width=1)
    lx, lz = lp(p, 12, 2)
    K.lantern_post(w, lx, g, lz)
    K.stores(w, *lp(p, 12, 12), g, ['bH', 'Hb'])


def paddock_plot(w, ground, info):
    """Front-right: a fenced horse paddock with a water trough and hay."""
    p = plots_of('paddock')[0]
    g = plot_g(*p)
    m = PADDOCK_FENCE
    x0, z0 = lp(p, m, m)
    x1, z1 = lp(p, PLOT - 1 - m, PLOT - 1 - m)
    gates = set()
    for side, at in PADDOCK_GATES:
        for k in (0, 1):
            gates.add({'-x': (x0, z0 + at + k), '+x': (x1, z0 + at + k),
                       '-z': (x0 + at + k, z0), '+z': (x0 + at + k, z1)}[side])
    for x, z in K.perimeter(x0, x1, z0, z1):
        if (x, z) in gates:
            f = '+x' if x in (x0, x1) else '+z'
            w.put(x, g, z, 'oak_fence_gate', facing=f)
        else:
            w.put(x, g, z, 'oak_fence')
    for x in range(x0 + 1, x1):                    # grazed ground
        for z in range(z0 + 1, z1):
            if (x * 7 + z * 3) % 5 == 0:
                w.put(x, g - 1, z, 'coarse_dirt')
    # water trough: 4 water in a stone-brick rim, against the far (+x) fence
    tx, tz = x1 - 2, z0 + 3
    for z in range(tz - 1, tz + 5):
        for x in (tx - 1, tx + 1):
            w.put(x, g, z, K.TRIM_SLAB)
    for z in (tz - 1, tz + 4):
        w.put(tx, g, z, K.TRIM_SLAB)
    for z in range(tz, tz + 4):
        w.put(tx, g - 1, z, 'water')
        w.put(tx, g, z, 'water')
    K.stores(w, x1 - 3, z1 - 3, g, ['Hh', 'hH'])                  # hay in the far corner
    for (lx, lz), f in (((5, 5), '+x'), ((9, 10), '-z'), ((6, 11), '+z')):
        hx, hz = lp(p, lx, lz)
        w.put(hx, g, hz, 'horse', facing=f)
    for x, z in ((x0, z0), (x1, z1)):
        w.put(x, g + 1, z, 'lantern')
    return dict(trough=(tx + 0.5, g, tz + 2), fence=(x0, x1, z0, z1))


def court_plot(w, ground, info):
    """Front-middle: the gate court behind the gatehouse, at the gate's g."""
    p = GATE_PLOT
    g = plot_g(*p)
    x0, x1, z0, z1 = plot_box(*p)
    for lx, lz in ((2, 4), (13, 4), (2, 14), (13, 14)):
        x, z = lp(p, lx, lz)
        K.lantern_post(w, x, g, z)
    K.stores(w, *lp(p, 1, 10), g, ['Bh', 'hb', 'B.'])                # stores by the west edge
    K.stores(w, *lp(p, 12, 10), g, ['bB', 'hH'])
    for lx in (3, 4, 5):                                            # hitching rail
        x, z = lp(p, lx, 13)
        w.put(x, g, z, 'oak_fence')


def yard(w, ground, info):
    """Flights between the plots and the paths along the plot seams."""
    tall = plots_of('tall')[0]
    tg = plot_g(*tall)
    tx0, tx1, tz0, tz1 = plot_box(*tall)
    fx0, fx1 = tx0 + FLIGHT_X[0], tx0 + FLIGHT_X[1]
    court_g = plot_g(*GATE_PLOT)
    short_g = plot_g(*plots_of('short')[0])
    # up from the gate court onto the crown (in the gate court's last rows) ...
    rise = tg - court_g
    K.flight(w, fx0, fx1, tz0 - rise, court_g, tg, '+z')
    for k in range(rise):
        for x in range(fx0, fx1 + 1):
            ground[(x, tz0 - rise + k)] = court_g + k + 1
    # ... and down from it into the back-middle plot (its first rows)
    rise_b = tg - short_g
    K.flight(w, fx0, fx1, tz1 + rise_b, short_g, tg, '-z')
    for k in range(rise_b):
        for x in range(fx0, fx1 + 1):
            ground[(x, tz1 + rise_b - k)] = short_g + k + 1
    gt = info['gate']
    ax0 = gt['gate'][0]
    gz1 = gt['box'][3]
    S.path(w, ground, [(ax0, gz1 + 1), (ax0, tz0 - rise - 1)], width=3)       # gate -> flight
    S.path(w, ground, [(fx0, tz0), (fx0, info['tall']['box'][2] - 1)], width=3)  # -> tall door
    lane = lp(plots_of('garden')[0], LANE_X, 0)[0]
    if FRONT_LEFT != 'yard':                                                 # -> front-left door
        dz = int(info['front']['door'][2]) - 1
        S.path(w, ground, [(lane, dz), (ax0 - 1, dz)], width=2)
    S.path(w, ground, [(lane, plot_box(*GATE_PLOT)[2] + 9), (lane, GRID[3] - 2)], width=2)
    en = info['enchant']                                                     # -> enchanting door
    ez = plot_box(*plots_of('enchant')[0])[2]
    S.path(w, ground, [(lane, ez), (int(en['door'][0]), ez), (int(en['door'][0]), ez + 1)],
           width=1)
    # east: gate court -> paddock gate; the seam path up the stable yard; the back row
    pd = plots_of('paddock')[0]
    gx, gz = lp(pd, 0, PADDOCK_FENCE + PADDOCK_GATES[0][1])
    S.path(w, ground, [(ax0 + 3, gz), (gx, gz)], width=2)
    st = info['stable']
    yx = plot_box(*plots_of('stable')[0])[0]
    S.path(w, ground, [(yx - 1, gz), (yx - 1, module_box('stable')[2] - 1),
                       (yx + 2, module_box('stable')[2] - 1), (yx + 2, GRID[3] - 3)], width=2)
    sh = info['short']
    bz = sh['box'][2] - 3
    S.path(w, ground, [(lane, bz), (yx + 2, bz)], width=2)
    S.path(w, ground, [(int(sh['door'][0]), bz), (int(sh['door'][0]), sh['box'][2] - 1)],
           width=2)
    # stable yard dressing: hay and a trough by the wagon doors, lantern posts
    sx0 = st['box'][0]
    sg = st['g']
    for z in range(st['box'][2] + 1, st['box'][2] + 4):
        w.put(sx0 - 3, sg, z, 'hay_block')
    wz = int(stable_pt(STABLE_WAGON[1][0] + 1, 0, 0)[2])
    for z in (wz - 5, wz + 4):
        if w.get(sx0 - 4, sg, z) is None:
            w.put(sx0 - 4, sg, z, 'cauldron', level=3, fill='water')
    for z in (module_box('stable')[2] + 2, (module_box('stable')[2] + GRID[3]) // 2,
              GRID[3] - 4):
        x = yx + 1
        if w.get(x, ground[(x, z)], z) is None:
            K.lantern_post(w, x, ground[(x, z)], z)


# ---------------------------------------------------------------- checks
CHECK_KEYS = BUILDING_KEYS + ['garden', 'paddock', 'court']
RING_KEYS = ['curtain', 'gate'] + [f'corner_{k}' for k in CORNERS]


def key_plot(key):
    """The module key's plots (the dressing keys 'court' etc. by PLOT_MAP)."""
    return plots_of(key)


def check_plots(w, own, info):
    """v7 plot check (replaces check_gaps): every block a building or a plot's
    dressing places lies inside its own plot(s), with PLOT_MARGIN clear to
    the plot edge above the pad (wall-attached buildings: no margin on their
    wall side, and an 'into' building may stand in the band behind its plot).
    Also: what the wall ring puts inside the plot grid, the clear between
    buildings in different plots, and the walk all round the ring.
    Margins are measured on the walls (the two rows above the pad); eaves
    and turrets may overhang the margin but not leave the plot.
    Returns (rows, fails, notes, gaps, ext): rows = per key (key, plots,
    spill count, wall margin per side -x/+x/-z/+z, overall margin); fails =
    rule breaks; notes = expected exceptions; gaps = clear between buildings;
    ext = each key's extent above its pad."""
    fails, notes, rows = [], [], []
    ext = {}
    for key in CHECK_KEYS:
        ps = key_plot(key)
        if not ps:
            continue
        x0, x1, z0, z1 = module_box(key)
        g = plot_g(*ps[0])
        side = WALL_SIDE.get(key)
        bx0, bx1, bz0, bz1 = x0, x1, z0, z1        # allowed area
        if side == 'back' and key == 'short':
            bz1 = RING[3]
        blocks = [p for p, k in own.of.items() if k == key and w.get(*p) is not None]
        spill = [p for p in blocks if not (bx0 <= p[0] <= bx1 and bz0 <= p[2] <= bz1)]
        if key == 'short':                         # its back turret corbels out over the
            over = [p for p in spill if p[2] > RING[3] and x0 <= p[0] <= x1]   # field face
            if over:
                notes.append(f'short: {len(over)} blocks of its foundation batter and back '
                             'turret stand out past the field face (allowed: it is part of '
                             'the wall)')
            spill = [p for p in spill if p not in over]
        inplot = [p for p in blocks if x0 <= p[0] <= x1 and z0 <= p[2] <= z1]
        foot = [p for p in inplot if g <= p[1] <= g + 1]       # the ground rows: walls
        above = [p for p in inplot if p[1] >= g]
        if not foot:
            continue

        def margins(ps):
            return {'-x': min(p[0] for p in ps) - x0, '+x': x1 - max(p[0] for p in ps),
                    '-z': min(p[2] for p in ps) - z0, '+z': z1 - max(p[2] for p in ps)}
        m, me = margins(foot), margins(above)
        ext[key] = (min(p[0] for p in above), max(p[0] for p in above),
                    min(p[2] for p in above), max(p[2] for p in above))
        wall_dir = {'back': '+z', 'right': '+x', 'left': '-x', 'front': '-z'}.get(side)
        rows.append((key, ps, len(spill), m, me))
        if spill:
            sx = sorted({(p[0], p[2]) for p in spill})
            fails.append(f'{key}: {len(spill)} blocks outside its plot(s), columns {sx[:6]}'
                         f'{" ..." if len(sx) > 6 else ""}')
        for d, v in m.items():
            if d == wall_dir or key not in BUILDING_KEYS:
                continue
            if v < PLOT_MARGIN:
                msg = f'{key}: walls {v} from its {d} plot edge (< {PLOT_MARGIN})'
                if key == 'front' and d == '-x' and FRONT_LEFT == 'workshop':
                    notes.append(msg + ': the workshop module\'s own layout (building local '
                                 'z 2..15, back flush); its back stands against the left band')
                else:
                    fails.append(msg)
            elif me[d] < PLOT_MARGIN:
                notes.append(f'{key}: eaves / roof overhang to {me[d]} from its {d} plot edge '
                             '(walls 1+; inside the plot)')
    for key in WALL_SIDE:                          # wall-attached: walking level = its pad
        if info[key]['g'] != plot_g(*plots_of(key)[0]):
            fails.append(f'{key}: g {info[key]["g"]} (from the wall\'s g) != its plot pad '
                         f'{plot_g(*plots_of(key)[0])}')
    # ring pieces inside the plot grid
    gx0, gx1, gz0, gz1 = GRID
    for k in RING_KEYS:
        cols = sorted({(x, z) for (x, y, z), kk in own.of.items() if kk == k and
                       gx0 <= x <= gx1 and gz0 <= z <= gz1 and y >= PAD_G})
        if not cols:
            continue
        inside = {p: v for p, v in PLOT_MAP.items()
                  if any(plot_box(*p)[0] <= x <= plot_box(*p)[1] and
                         plot_box(*p)[2] <= z <= plot_box(*p)[3] for x, z in cols)}
        zs = sorted({z for _, z in cols})
        msg = (f'{k} stands {len(cols)} columns into plot(s) '
               f'{[v[1] for v in inside.values()]} (z {zs[0]}..{zs[-1]})')
        if k == 'gate' and list(inside) == [GATE_PLOT]:
            notes.append(msg + ': the gatehouse body\'s inner rows, part of the gate plot')
        elif WALL_OUTSIDE:
            fails.append(msg)
        else:
            notes.append(msg + ' (v5 inside mode)')
    # clear between buildings in different plots (above the pads)
    keys = [k for k in BUILDING_KEYS if k in ext]
    gaps = []
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            gp = gap(ext[keys[a]], ext[keys[b]])
            gaps.append((keys[a], keys[b], gp))
            if gp < 2 * PLOT_MARGIN:
                fails.append(f'{keys[a]} - {keys[b]}: {gp} clear < {2 * PLOT_MARGIN}')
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
    return rows, fails, notes, gaps, ext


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
            return (f'Front-left plot: {name}, {WORKSHOP_KEY} ({cw}); golem vault under '
                    'the whole 16 x 16 plot; door on the gate court')
        return f'Front-left plot: {name} ({cw}); door on the gate court'
    if short:
        return f'{name} ({cw})'
    return f'{name} - {cw}: {pal(cw)["a"]["short"]} {ACCENT_RULE[STYLE[k]]}'


def front_label_pt(info):
    """A point on the front-left building's upper part, seen from the front."""
    if FRONT_LEFT == 'yard':
        x0, x1, z0, z1 = module_box('front')
        return ((x0 + x1) / 2 + 0.5, PAD_G, (z0 + z1) / 2 + 0.5)
    f = info['front']
    bx0, bx1, bz0, bz1 = f['box']
    return ((bx0 + bx1) / 2 + 0.5, f['g'] + 9, bz0 + 1)


def main_labels(info, ground):
    t, en, gt, sh, st = (info[k] for k in ('tall', 'enchant', 'gate', 'short', 'stable'))
    fl, fr = info['corner_fl'], info['corner_fr']
    cf = info['curtain']['front']
    push = info['push']
    nt = push['towers'][0]
    farm = info['farm']
    X0 = push['X0']
    rx0, rx1, rz0, rz1 = RING
    walk = WALL_G['front'] + K.WALL_WALK
    gp = plots_of('garden')[0]
    gx, gz = lp(gp, (GARDEN[0] + GARDEN[1]) // 2, (GARDEN[2] + GARDEN[3]) // 2)
    cb = plot_box(*GATE_PLOT)
    pd = info.get('paddock') or {}
    labels = [
        L(f'Corner tower 8 x 8 (light) on the band corner: projects {CORNER_PROJ} out, flush '
          'inside, so no plot loses a block; entered from the walk',
          (fl['box'][0] + 2, fl['top'] - 2, fl['box'][2]), 'left'),
        L(f'Curtain in a {BAND}-wide band OUTSIDE the plots: parapet, 2-wide walk at {walk}, '
          'inner railing; diorite coping only',
          (rx0 + 10.5, walk + 2, rz0), 'left'),
        L(f'Left band at g {WALL_G["left"]}: cut into the crown, retains the plots',
          (rx0, walk - 1.5, 46.5), 'left'),
        L(f'Growth staked: left side pushed out {PUSH} (2 plots); the new plots keep the 16 '
          'grid and take in the old left band',
          (X0 + 1.5, ground[(X0 + 1, 52)] + 0.1, 52.5), 'left'),
        L('New corner tower staked (8 x 8)', ((nt[0] + nt[1]) / 2 + 0.5,
                                              ground[(nt[0] + 3, nt[2])] + 1, nt[2]), 'left'),
        L('Back-left plot: ' + building_label('enchant'),
          en['at']((ET.XM + 0.5, EJ.EY + 2, ET.Z0)), 'left'),
        L(building_label('front'), front_label_pt(info), 'left'),
        L(f'Middle-left plot: kitchen garden and well (pad {plot_g(*gp)})',
          (gx + 0.5, plot_g(*gp) + 1, gz + 0.5), 'left'),
        L('Crop farm module (farm_kit): outside the ward by the gate road',
          farm['at'] if farm.get('at') else (FARM[1] + 8, FARM[3], FARM[2]), 'left'),
        L('Approach ramp from the foot of the hill',
          (gt['gate'][0] + 1.5, 6, gt['box'][2] - 4), 'left'),
        L('Gatehouse (light) in the front band; its body\'s inner 2 rows stand on the gate '
          'plot', (gt['box'][0] + 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L(f'Centre plot on the crown (pad {plot_g(*plots_of("tall")[0])}): ' +
          building_label('tall'), (t['box'][0] + 4, t['top'] + 0.5, t['box'][2]), 'right'),
        L(f'Front-middle plot: gate court (pad {plot_g(*GATE_PLOT)}); flight up to the crown',
          (cb[0] + 6.5, plot_g(*GATE_PLOT), cb[2] + 9.5), 'right'),
        L('Front-right plot: horse paddock, fenced, water trough, hay',
          pd.get('trough', (64.5, PAD_G, 30.5)), 'right'),
        L(f'Right plots: stable, one 16 x 32 module against the right band ({STABLE_STALLS} '
          'stalls, closed loft, roof at walk + 3)',
          stable_pt(STABLE_W - 4, st['roof_top'] + 1, 6), 'right'),
        L('Back-middle plot: short tower house built into the back band',
          (sh['box'][0] + 4, sh['top'] + 0.5, sh['box'][2]), 'right'),
        L('Corner tower (dark): 48 clear to the next, so no interval towers',
          (fr['box'][0] + 3, fr['top'] - 2, fr['box'][2]), 'right'),
        L('Curtain plinth with batter on the slope',
          (rx1 - 6.5, walk - 9, rz0), 'right'),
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
        L(f'Back band at g {WALL_G["back"]} on a plinth with batter: the back plots are at '
          f'{PAD_G}', (rx0 + 14.5, walk - 4, rz1 + 1), 'right'),
        L('Right band, 48 clear between the corner towers: no interval tower',
          (rx1 + 1, walk - 2, 30.5), 'left'),
        L('Corner tower (dark)', (bl['box'][0] + 3.5, bl['top'] - 3, bl['box'][3] + 1),
          'right'),
        L(building_label('tall', True), (t['box'][0] + 4, t['top'] - 4, t['box'][3] + 1),
          'left'),
        L('Short tower house (dark) built into the back band: its back wall is the '
          'field face, the walk runs through its first floor',
          (sh['box'][0] + 2.5, sh['top'] - 4, sh['box'][3] + 1), 'right'),
        L('Stable loft closed on the walk side: stone-brick wall, 2 doors, railing back on',
          (st['box'][1] + 1, st['walk'] + 1.5, stable_pt(12, 0, 6)[2]), 'left'),
        L(building_label('enchant', True) + ': enchanting room on level 4 (purple glass), '
          'spire with the bell chamber', (en['box'][1] + 1, EJ.EY + en['dy'] + 2,
                                         en['at']((0, 0, ET.ZM + 0.5))[2]), 'left'),
    ]


# ---------------------------------------------------------------- counting
MOD_NAMES = {
    'curtain': ('Curtain (the whole band)', CURTAIN_CW),
    'gate': ('Gatehouse', GATE_CW),
    'corner_fl': ('Corner tower, front left', CORNERS['fl'][1]),
    'corner_fr': ('Corner tower, front right', CORNERS['fr'][1]),
    'corner_br': ('Corner tower, back right', CORNERS['br'][1]),
    'corner_bl': ('Corner tower, back left', CORNERS['bl'][1]),
    'tall': ('Tall tower house (centre plot)', CW['tall']),
    'short': ('Short tower house (back-middle plot, in the back band)', CW['short']),
    'enchant': ('Enchanting tower (option J, back-left plot)', 'own accents'),
    'front': (FRONT_NAMES[FRONT_LEFT] + (f' ({WORKSHOP_KEY})' if FRONT_LEFT == 'workshop' else '')
              + ', front-left plot', CW['front']),
    'stable': (f'Stable (right plots, 16 x 32, {STABLE_STALLS} stalls + closed loft)', CW['stable']),
    'garden': ('Garden and well (middle-left plot)', '-'),
    'paddock': ('Horse paddock (front-right plot)', '-'),
    'court': ('Gate court dressing (front-middle plot)', '-'),
    'pads': ('Plot pads (9 pads: plinths, retaining faces, edge rows)', '-'),
    'yard': ('Flights and stable-yard dressing', '-'),
    'farm': ('Crop farm module (outside)', FARM[4]),
    'site': ('Approach + stake (ramp, posts, staked push)', '-'),
}

RING_MODS = [k for k in MOD_NAMES if k in ('curtain', 'gate') or k.startswith('corner')]


def materials_md(w, own):
    keys = list(MOD_NAMES)
    per = {k: K.count(w, keep=lambda x, y, z, k=k: own.of.get((x, y, z)) == k) for k in keys}
    tot = K.count(w, keep=lambda x, y, z: (x, y, z) in own.of)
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
          'Block counts for the walled ward (vision.py v7, PROPOSED: the wall OUTSIDE the '
          f'plots; ward interior 3 x 3 plots of 16 x 16 = 48 x 48, ring {rx1 - rx0 + 1} x '
          f'{rz1 - rz0 + 1} with the 4-thick curtain in a band round them and 8 x 8 corner '
          'towers on the band corners; the short tower house built into the back band, the '
          'stable a 16 x 32 module against the right band), per module and in total. '
          'Terrain is excluded (natural stone, dirt, grass, paths, trees, farmland, crops, '
          'water). Each module includes its own foundation (plinth, cut facing, batter, '
          'buttresses); "Plot pads" is the 9 plot pads\' plinths, retaining faces and '
          'stone-brick edge rows. A door counts once. "Stone bricks (all kinds)" is plain + '
          'cracked + mossy (about 70 / 18 / 12). "Dressing" is hay, barrels, fences, '
          'lanterns, torches, banners, the well roof and ladders. The farm module\'s own '
          'extras (composters, animals, flowers ...) are in "Other". All sizes are '
          'proposals (ESTIMATE).', '',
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
    ('corner', f'Corner tower 8 x 8 (local -{CORNER_PROJ}..{CORNER_INN}) with curtain stubs', 'corner tower', 'light',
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
         'v7 (proposed): the curtain runs in a 4-wide band outside the 16 x 16 plots; corner '
         'towers project 4 out and stand flush inside. (Interval towers only once a side '
         'passes 48.)']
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
    labels.append(L('Curtain coping (diorite)', (gb[1] + 4.5, walk + 2.3, rz0), 'right'))
    labels.append(L(f'Inner 2 rows of the body stand on the gate plot (z {plot_box(*GATE_PLOT)[2]}'
                    f'..{gb[3]})', (gb[0], gt['T'] - 1, gb[3] - 0.5), 'left'))
    render(w, iso('front-left', yaw=35), f'{OUT}/vision_gatehouse.png', labels=labels,
           scale=CLOSE_SCALE, clip={'x': (gb[0] - 8, gb[1] + 8), 'z': (gb[2] - 3, gb[3] + 2),
                                    'y': (3, None)},
           title='Gatehouse (light) in the front band: front 1 outside the field face, '
                 'towers project 3')
    # corner towers: FL from outside and from the ward, BR from the back
    fl, br = info['corner_fl'], info['corner_br']
    pl = pal(CORNERS['fl'][1])
    fx0, fx1, fz0, fz1 = fl['box']
    gx0, _, gz0, _ = GRID
    outside = [L('Corner: ' + K.accent_text(t, pl), pt, side)
               for t, pt, side in fl['accents'][:3]] + \
              [L(f'8 x 8 on the band corner: projects {CORNER_PROJ} on both faces '
                 f'(local -{CORNER_PROJ}..{CORNER_INN})',
                 (fx0, fl['g'] + 6, fz0 + 1.5), 'left'),
               L('Curtain coping (diorite), no interval towers on the run',
                 (RING[0], walk + 2.3, fz1 + 5.5), 'right')]
    render(w, iso('front-left'), f'{OUT}/_tiles/towers_out.png', labels=outside,
           scale=CLOSE_SCALE, clip={'x': (fx0 - 4, gx0 - 1), 'z': (fz0 - 4, fz1 + 10),
                                    'y': (2, None)})   # x < the plots: the band and tower only
    inside = [L('Walk door 2 x 3 at g+6 (front)', fl['doors'][0], 'left'),
              L('Walk door 2 x 3 at g+6 (left)', fl['doors'][1], 'right'),
              L('Tower flush with the band\'s inner face: no ground door (it would open onto '
                'the curtain); in from the walk, ladder down inside', (fx1 + 1, fl['g'] + 3,
                                                                     fz1 - 2.5), 'right'),
              L(f'Plot corner ({gx0}, {gz0}) stays free: the plot is a whole 16 x 16',
                (gx0 + 0.5, PAD_G, gz0 + 0.5), 'right'),
              L('Inner railing (stone-brick wall) on row 3; walk 2 wide on rows 1..2',
                (gx0 + 4.5, walk + 0.6, RING[2] + K.RAIL_ROW + 0.5), 'left')]
    wi = World()                                   # the front-left building left out
    for pos, b in w.items():
        if own.of.get(pos) != 'front':
            wi.put(*pos, b.name, **b.props)
        elif pos[1] == PAD_G - 1:
            wi.put(*pos, 'grass_block')
    render(wi, iso('back-right', pitch=42), f'{OUT}/_tiles/towers_in.png', labels=inside,
           scale=CLOSE_SCALE, clip={'x': (fx0 + 2, gx0 + 8), 'z': (fz0 + 2, gz0 + 8),
                                    'y': (PAD_G - 1, None)})
    bx0, bx1, bz0, bz1 = br['box']
    back = [L(f'Back band at g {WALL_G["back"]}, same as every side: no step in the towers',
              (bx0 - 6.5, WALL_G['back'] + K.WALL_WALK + 1, RING[3] + 1), 'left'),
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
          f'Corner towers 8 x 8 on the band corners (local -{CORNER_PROJ}..{CORNER_INN}): front '
          'left outside and from the ward; back right from behind')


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
            L(f'Back-middle plot, pad {g}: the house stands 4 rows into it, '
              f'{x0 - px0} clear each side', (px0 + 1.5, g, pz1 - 1.5), 'left'),
            L('Flight down from the crown (13) into this plot',
              (px0 + FLIGHT_X[0] + 1.5, g + 2, pz0 + 2.5), 'left'),
            L('Crown and turrets stand clear above the parapet',
              (x0 + 4, sh['top'] + 0.5, z0), 'right'),
            L(f'g {g} = the back band\'s g, so the first floor ({walk}) is the walk level',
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
            L('Back walk continues to the corner tower, railing on the city face',
              (x1 + 5.5, walk + 0.6, RING[3] - K.RAIL_ROW + 0.5), 'right')]
    render(w, iso('front-right', pitch=40), f'{OUT}/_tiles/wallhouse_east.png', labels=east,
           scale=CLOSE_SCALE, clip={'x': (px0, px1 + 6), 'z': (pz0 + 6, RING[3] + 3),
                                    'y': (g - 4, sh['ridge'] + 3)})
    outside = [L('Back wall = the curtain\'s field face: the curtain is continuous',
                 (x0 + 2.5, walk - 3, z1 + 1), 'left'),
               L('Parapet stops at the tower walls, like at any wall tower',
                 (x1 + 3.5, walk + 1.5, z1 + 1), 'right'),
               L('Turret corbelled out over the field face', (x0, sh['top'] + 2, z1 + 2),
                 'left')]
    render(w, iso('back-right', pitch=34), f'{OUT}/_tiles/wallhouse_out.png',
           labels=outside, scale=CLOSE_SCALE,
           clip={'x': (px0, px1 + 4), 'z': (z0 - 4, RING[3] + 6), 'y': (0, sh['ridge'] + 3)})
    stack([f'{OUT}/_tiles/wallhouse_in.png', f'{OUT}/_tiles/wallhouse_east.png',
           f'{OUT}/_tiles/wallhouse_out.png'], f'{OUT}/vision_wallhouse.png',
          'Short tower house in the back band, on the back-middle plot: from the ward and '
          'from outside')


STABLE_SECTION_SCALE = 64   # px per block on the section (so it matches the iso panels)
STABLE_SECTION_IX = 13      # section through stall 3 and the near wagon door (rooms frame ix)


def stable_closeup(w, info):
    st = info['stable']
    g, walk, top, loft = st['g'], st['walk'], st['roof_top'], st['loft']
    x0, x1, z0, z1 = st['box']
    mx0, mx1, mz0, mz1 = module_box('stable')
    wa, wb = STABLE_WAGON
    stall = R.A_TACK + 1 + 2 * (R.STALL + 1) + 1          # stall 3, middle cell
    clip = {'x': (mx0 - 1, RING[1] + 5), 'z': (mz0 - 18, RING[3] + 5)}
    ward = [L('Roof exception: tops out at walk + 3', stable_pt(16, top + 1, 6), 'left'),
            L(f'Ward wall 6 high (g {g} to the loft floor), then the roof falls to it',
              stable_pt(20, g + 4, -1.5), 'left'),
            L('Wagon door to the yard: 3 fence gates, 3 high', stable_pt(wb[0] + 1, g + 1.2,
                                                                         -1.5), 'left'),
            L(f'Stable yard (x {mx0}..{x0 - 2}) at g {g}, level with the gate court and the '
              'paddock: horses never climb', (mx0 + 2.5, g, mz0 + 10.5), 'left'),
            L('Second wagon door', stable_pt(wa[0] + 1, g + 1.2, -1.5), 'left'),
            L(f'One 16 x 32 module over two plots: {STABLE_W} long, 1 clear at each end',
              stable_pt(STABLE_W - 2.5, loft + 1.5, 3), 'right'),
            L('Front-right plot: the paddock, its gate onto the stable yard',
              (mx0 + PADDOCK_FENCE + PADDOCK_GATES[1][1] + 1, g + 1, mz0 - 2), 'right'),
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
           L('Curtain 4 thick (the right band): the stable\'s back wall',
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
           L(f'Stable yard (g {g})', (mx0 + 3.5, g, zs), 'left')]
    render(w, ortho('front'), f'{OUT}/_tiles/stable_section.png', labels=sec,
           scale=STABLE_SECTION_SCALE,
           clip={'x': (mx0 - 2, x1 + 5), 'z': (zs, zs), 'y': (g - 3, top + 2)}, ruler=True,
           grid=True)
    stack([f'{OUT}/_tiles/stable_ward.png', f'{OUT}/_tiles/stable_back.png',
           f'{OUT}/_tiles/stable_loft.png', f'{OUT}/_tiles/stable_stalls.png',
           f'{OUT}/_tiles/stable_section.png'],
          f'{OUT}/vision_stable.png',
          f'Stable, one 16 x 32 module on the right plots, against the right band ({STABLE_W} '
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
    px0, px1, pz0, pz1 = plot_box(*plots_of('enchant')[0])
    lane = lp(plots_of('garden')[0], LANE_X, 0)[0]
    out = [L('Enchanting tower, option J (enchant-tower thread), 13 x 13 octagon, 47 high',
             f((ET.XM + 0.5, EJ.TOP + 3, ET.Z0 + 2)), 'left'),
           L(f'Door on the plot\'s front margin (z {pz0}), diorite-wall lantern posts',
             en['door'], 'left'),
           L(f'Back-left plot 16 x 16, pad {g}: walls 1 or 2 clear of every plot edge',
             (px0 + 0.5, g, pz0 + 6.5), 'left'),
           L('Level 4 enchanting room: full-height purple glass',
             f((ET.XM + 2, EJ.EY + 2.5, ET.Z0)), 'right'),
           L('Diorite vertex quoins every other step, string courses, window sills (J)',
             f((ET.X1 - ET.CHAMFER + 0.5, ET.walk_y(1) + 2.5, ET.Z0)), 'right'),
           L(f'Lane x {lane}..{lane + 1} along the left plots, level at {g}',
             (lane + 1, g, pz0 + 0.5), 'right')]
    render(w, iso('front-left', pitch=30), f'{OUT}/_tiles/enchant_out.png', labels=out,
           scale=ENCHANT_SCALE, clip={'x': (px0, px1 + 2), 'z': (pz0 - 5, pz1), 'y': (g - 4, None)})
    zc = int(f((0, 0, ET.ZM + 0.5))[2])
    cut = [moved(lab, f) for lab in EJ.cut_labels(en)]
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/_tiles/enchant_cut.png', labels=cut, scale=EJ.CUT_SCALE,
           clip={'x': (ex0 - 1, ex1 + 1), 'z': (zc, ez1 + 1), 'y': (g - 3, EJ.TOP + dy)})
    stack([f'{OUT}/_tiles/enchant_out.png', f'{OUT}/_tiles/enchant_cut.png'],
          f'{OUT}/vision_enchant.png',
          'Enchanting tower (option J) on the back-left plot; cutaway of its four levels')


def front_closeup(w, info):
    px0, px1, pz0, pz1 = module_box('front')
    clip = {'x': (px0, px1 + 1), 'z': (pz0, pz1 + 1), 'y': (PAD_G - 2, None)}
    if FRONT_LEFT == 'yard':
        render(w, iso('front-right', pitch=40), f'{OUT}/vision_front.png',
               labels=[L('Open yard', front_label_pt(info), 'left')],
               scale=FRONT_SCALE, clip=clip, title='Front-left plot: open yard')
        return
    fr = info['front']
    pt, g = fr['pt'], fr['g']
    g0 = WV.U_G if FRONT_LEFT == 'workshop' else 0
    bx0, bx1, bz0, bz1 = fr['box']
    out = [L(building_label('front'), (bx1 + 1, g + 3, bz0 + 2.5), 'right'),
           L('Door on the gate court (turned to face +x)', fr['door'], 'right'),
           L(f'Front-left plot 16 x 16, pad {g}: 2-wide front strip on the gate-court side '
             f'(x {bx1 + 1}..{px1}), 1 clear on the -z and +z edges', (bx1 + 2, g, bz0 + 1.5),
             'right'),
           L('Left edge: the back wall stands flush with the plot edge, against the left '
             'band (the module\'s own layout)', (bx0 + 0.5, g + 1, bz0), 'left')]
    if FRONT_LEFT == 'workshop' and 'chimney' in fr['room']:
        out.append(L('Forge chimney stack', pt(fr['room']['chimney']), 'left'))
    render(w, iso('front-right', yaw=60, pitch=30), f'{OUT}/_tiles/front_out.png', labels=out,
           scale=FRONT_SCALE, clip=clip)
    paths = [f'{OUT}/_tiles/front_out.png']
    if FRONT_LEFT == 'workshop':
        zc = pz0 + 7                               # cut through the door (local x 7)
        c = lambda y, zl: pt((7.0, y, zl))         # noqa: E731  (points on the cut face)
        cut = [L(f'Workshop (drop room) at g {g}: forge, anvils, deposit barrels', c(g0, 9.5),
                 'left'),
               L('Workshop floor = the vault\'s ceiling slab (g-2, g-1)', c(g0 - 1.5, 5.5),
                 'left'),
               L('Golem vault, one room, chests 3 high round the walls (cellar walk g-6)',
                 c(g0 - 6, 8.5), 'left'),
               L('Vault perimeter wall, 1 thick, down to g-9, under the whole plot',
                 c(g0 - 7, 15.5), 'left'),
               L('Front strip on the gate court: the vault runs under it', c(g0 - 3, 0.5),
                 'right'),
               L('Door from the gate court', fr['door'], 'right'),
               L('Steep slate gable', c(fr['ridge'] - 2, 8.5), 'right')]
        render(w, iso('front-right', pitch=24, yaw=20), f'{OUT}/_tiles/front_cut.png',
               labels=cut, scale=FRONT_SCALE + 8,
               clip={'x': (px0, px1 + 1), 'z': (zc, pz1 + 1),
                     'y': (fr['low'], fr['ridge'] + g - g0 + 1)})
        paths.append(f'{OUT}/_tiles/front_cut.png')
    stack(paths, f'{OUT}/vision_front.png',
          f'Front-left plot: {FRONT_NAMES[FRONT_LEFT]}'
          + ('; section through its door and vault' if FRONT_LEFT == 'workshop' else ''))


# ---------------------------------------------------------------- the plots on their own
def pieces():
    """The exploded view's pieces: one per plot, the stable's two plots as one.
    Returns [(key, plots, box, (dx, dz))]."""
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
    """Each plot (the stable's two as one piece) cut out of the assembled ward
    with its pad and EXPLODE_DEPTH of ground under it, moved apart by
    EXPLODE_GAP. Left out: the curtain band, the towers, the gatehouse and
    everything outside the plots; a wall-attached building keeps its blocks
    in the band (the short tower house's back 4 rows)."""
    out = World()
    ring = set(RING_KEYS) | {'site', 'farm'}
    placed = {}
    for key, ps, (x0, x1, z0, z1), (dx, dz) in pieces():
        g = min(plot_g(*p) for p in ps)
        ylo = g - 1 - EXPLODE_DEPTH
        if key == 'front' and FRONT_LEFT == 'workshop':
            ylo = min(ylo, info['front']['low'] - 1)       # the vault under the whole plot
        n = 0
        for (x, y, z), b in w.items():
            k = own.of.get((x, y, z))
            inside = x0 <= x <= x1 and z0 <= z <= z1
            if not inside and not (k == key and key in WALL_SIDE):
                continue
            if y < ylo or b.name in ('oak_log', 'oak_leaves'):
                continue
            if k in ring and y >= plot_g(*ps[0]):
                continue
            if not inside and y < g - 1 - EXPLODE_DEPTH:
                continue
            out.put(x + dx, y, z + dz, b.name, **b.props)
            n += 1
        placed[key] = n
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
        if key == 'stable':
            text = (f'Right-middle + right-back: Stable, one 16 x 32 two-plot module '
                    f'({STABLE_STALLS} stalls)')
            pt = stable_pt(STABLE_W - 6, st['roof_top'] + 1, 6)
            side = 'right'
        else:
            text = plot_title(ps[0])
            side = 'left' if ps[0][0] == 0 else 'right'
            if key == 'front':
                text = 'Front-left: Workshop over vault (vault under the whole plot)'
                pt = front_label_pt(info)
            elif key == 'tall':
                text += f' (pad {g}, on the crown)'
                pt = (t['box'][0] + 4, t['top'] + 0.5, t['box'][2])
                side = 'right'
            elif key == 'short':
                text = 'Back-middle: Short tower house (back 4 rows in the wall band)'
                pt = (sh['box'][0] + 4, sh['top'] + 0.5, sh['box'][2])
                side = 'right'
            elif key == 'enchant':
                pt = en['at']((ET.XM + 0.5, EJ.EY + 2, ET.Z0))
            elif key == 'court':
                text = 'Front-middle: Gate court (the gatehouse\'s back 2 rows on its edge)'
                pt = (x0 + 6.5, g, z0 + 9.5)
                side = 'left'
            elif key == 'paddock':
                pt = info['paddock']['trough']
            elif key == 'garden':
                pt = (lp(ps[0], 5, GARDEN[2])[0] + 0.5, g + 0.5, lp(ps[0], 5, GARDEN[2])[1])
        lab.append(L(text, at(key, pt), side))
    return lab


def plot_map(info):
    """Top-down plan of the plot grid: the band, towers and gatehouse, each
    plot's edge, the buildings' wall footprints and the paths."""
    m = World()
    rx0, rx1, rz0, rz1 = RING
    gate = info['gate']['box']
    towers = [corner_box(k) for k in CORNERS]
    for x in range(rx0 - CORNER_PROJ, rx1 + CORNER_PROJ + 1):
        for z in range(rz0 - CORNER_PROJ, rz1 + CORNER_PROJ + 1):
            if K._inside(x, z, towers):
                m.fill(x, 0, z, x, 2, z, 'polished_andesite')
            elif K._inside(x, z, [gate]):
                m.fill(x, 0, z, x, 2, z, 'chiseled_stone_bricks')
            elif rx0 <= x <= rx1 and rz0 <= z <= rz1 and not K._inside(x, z, [GRID]):
                m.fill(x, 0, z, x, 1, z, 'stone_bricks')
    for p in PLOT_MAP:
        x0, x1, z0, z1 = plot_box(*p)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                m.put(x, 0, z, 'smooth_stone' if edge else 'grass_block')
    mats = {'front': 'spruce_planks', 'tall': 'polished_diorite', 'short': 'deepslate_tiles',
            'enchant': 'amethyst_block', 'stable': 'oak_planks'}
    for k in BUILDING_KEYS:
        x0, x1, z0, z1 = info[k]['box']
        m.fill(x0, 1, z0, x1, 2, z1, mats[k])
    gp = plots_of('garden')[0]
    gx0, gz0 = lp(gp, GARDEN[0], GARDEN[2])
    gx1, gz1 = lp(gp, GARDEN[1], GARDEN[3])
    m.fill(gx0, 0, gz0, gx1, 0, gz1, 'farmland')
    m.fill(gx0, 1, gz0, gx1, 1, gz1, 'wheat')
    wx, wz = lp(gp, *WELL)
    m.fill(wx, 1, wz, wx + 2, 1, wz + 2, 'cobblestone')
    m.put(wx + 1, 1, wz + 1, 'water')
    fx0, fx1, fz0, fz1 = info['paddock']['fence']
    for x, z in K.perimeter(fx0, fx1, fz0, fz1):
        m.put(x, 1, z, 'oak_fence')
    return m


def plot_map_labels(info):
    lab = []
    for p, (key, pos, what) in sorted(PLOT_MAP.items(), key=lambda q: (-q[0][1], q[0][0])):
        x0, x1, z0, z1 = plot_box(*p)
        side = 'left' if p[0] == 0 else 'right' if p[0] == 2 else ('left' if p[1] == 2 else 'right')
        text = f'{pos} plot ({x0}..{x1}, {z0}..{z1}), pad {plot_g(*p)}: {what}'
        if key == 'stable':
            text += ' (one 16 x 32 module with the other right plot)'
        if key in BUILDING_KEYS:
            bx0, bx1, bz0, bz1 = info[key]['box']
            pt = ((bx0 + bx1) / 2 + 0.5, 3, (bz0 + bz1) / 2 + 0.5)
            if key == 'stable':
                pt = ((bx0 + bx1) / 2 + 0.5, 3, (z0 + z1) / 2 + 0.5)
        else:
            pt = ((x0 + x1) / 2 + 0.5, 2, (z0 + z1) / 2 + 0.5)
        lab.append(L(text, pt, side))
    rx0, rx1, rz0, rz1 = RING
    fl = corner_box('fl')
    gb = info['gate']['box']
    lab += [L(f'Wall band {BAND} wide OUTSIDE the plots (curtain); ring {rx1 - rx0 + 1} x '
              f'{rz1 - rz0 + 1}', (rx1 - 1.5, 2, (rz0 + rz1) / 2), 'right'),
            L(f'Corner tower 8 x 8 on the band corner, projects {CORNER_PROJ}',
              ((fl[0] + fl[1]) / 2 + 0.5, 3, (fl[2] + fl[3]) / 2 + 0.5), 'left'),
            L('Gatehouse in the front band (inner 2 rows on the gate plot)',
              ((gb[0] + gb[1]) / 2 + 0.5, 3, gb[2] + 1.5), 'right'),
            L('Plots 3 x 3 = 48 x 48, each 16 x 16 (edge row in grey)',
              (GRID[0] + 0.5, 1, GRID[2] + 0.5), 'left')]
    return lab


def main():
    w, ground, info, own = build()
    fails = check_stable(w, info)
    rows, f2, notes, gaps, ext = check_plots(w, own, info)
    print('plot check (key, plots, spill, wall margins, overall margins):')
    for r in rows:
        print('  ', *r)
    print('clear between buildings:', gaps)
    for n in notes:
        print('note:', n)
    fails += f2
    print('checks:', 'ALL OK' if not fails else 'FAIL\n  ' + '\n  '.join(fails))
    rx0, rx1, rz0, rz1 = RING
    ex, placed = exploded_world(w, own, info)
    print('exploded pieces (blocks):', placed)
    render(ex, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_plots_exploded.png',
           labels=exploded_labels(info), scale=EXPLODE_SCALE,
           style=Style(label_size=BIG_LABEL),
           title=f'The 9 plots of the ward, {EXPLODE_GAP} apart: no wall, towers or gatehouse; '
                 'the stable is one 16 x 32 piece')
    render(plot_map(info), ortho('top'), f'{OUT}/vision_plots_map.png',
           labels=plot_map_labels(info), scale=MAP_SCALE, ruler=True,
           style=Style(label_size=BIG_LABEL),
           title=f'Plot map: 3 x 3 plots of 16 x 16 inside a {BAND}-wide wall band '
                 f'(ring {rx1 - rx0 + 1} x {rz1 - rz0 + 1}); front (gate) at the bottom')
    render(w, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_iso.png',
           labels=main_labels(info, ground), scale=SCALE, clip=MAIN_CLIP,
           style=Style(label_size=MAIN_LABEL),
           title='Modular castle v7 (proposed): the wall outside the plots, 9 whole 16 x 16 '
                 'plots inside, one building per plot (the stable on two)')
    render(w, iso('back-right'), f'{OUT}/vision_rear.png', labels=rear_labels(info, ground),
           scale=SCALE, clip=REAR_CLIP, style=Style(label_size=MAIN_LABEL),
           title='Modular castle v7: from the back right')
    closeups(w, info, own)
    wallhouse_closeup(w, info)
    stable_closeup(w, info)
    enchant_closeup(w, info)
    front_closeup(w, info)
    style_sheet()
    materials_md(w, own)


if __name__ == '__main__':
    main()
