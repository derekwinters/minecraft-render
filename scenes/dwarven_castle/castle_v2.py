"""Castle front v2: two matching towers in a polished tuff frame system.

Coordinates as everywhere (CLAUDE.md): x left->right, y up, z into the castle,
z = 0 = main front face. Ranges inclusive. Every constant is tagged
"user-given" or "estimate".

Frame system: corner columns and ledges sit in the outer (frame) plane and
the wall fields between them are panels set back PANEL_INSET. Palette B,
round 5 floors (deepslate tiles outside; bordered granite / polished
deepslate checker on the roofs). The entrance comes from
entrance.build_entrance; the right tower is the mirror of the left tower
about the entrance centre.

    python -m blockrender scenes/dwarven_castle/castle_v2.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, render, iso, ortho, L, Style, chamfered, ring  # noqa: E402
from blockrender.render import LOW_SUN  # noqa: E402
import entrance as E  # noqa: E402
from frame_study import corner_cells, outward  # noqa: E402

# ---------------------------------------------------------------- materials
WALL = 'deepslate_bricks'                    # palette B wall
CRACKED = 0.12                               # palette B: 12% cracked
FRAME = 'polished_tuff'                      # user-given: frame built in polished tuff
FRAME_STAIRS = 'polished_tuff_stairs'
PLINTH = 'cobbled_deepslate'                 # user-given: y 0..1 cobbled deepslate
DECK = 'polished_deepslate'                  # setback / crown decks under the floor rule
STRUCT_STAIRS = 'polished_deepslate_stairs'  # crown cornice (upside-down)
SETBACK_STAIRS = 'deepslate_brick_stairs'    # user-given: normal stairs at the setback
WINDOW = 'shroomlight'                       # user-given: glowing fill
MULLION = 'chiseled_tuff'                    # user-given
SILL = 'polished_tuff'                       # user-given
HEAD_STAIRS = 'deepslate_brick_stairs'       # user-given: upside-down, angled inward
METAL = 'gold_block'                         # user-given: gold caps
OUTSIDE_FLOOR = 'deepslate_tiles'            # round 5: path, step, recess floor, threshold
ROOF_FIELD = ('polished_granite', 'polished_deepslate')   # round 5 roof checker
ROOF_BORDER = 'polished_deepslate'

# ---------------------------------------------------------------- layout
CENTRE_X2 = 7                   # user-given: mirror plane x = 3.5 (stored doubled)
PANEL_INSET = 1                 # estimate
PLINTH_Y = (0, 1)               # user-given

# Towers (left tower; the right one is its mirror)
TOWER_FACE_W = 9                # user-given: flat front face 9 wide
TOWER_CHAMFER = 1               # user-given
TOWER_X = (-14, -4)             # user-given (9 + 2 chamfers = 11)
TOWER_Z = (-3, 7)               # estimate: projects 3, 11 deep
LOWER_Y = (0, 22)               # user-given
TOWER_LEDGES = (2, 8, 15, 22)   # user-given
SETBACK_Y = 23                  # user-given: aligns with the main face top
UPPER_Y = (24, 33)              # user-given: stepped in 1 per side (7-wide flat face)
UPPER_LEDGES = (33,)            # user-given
CROWN_Y = 34                    # user-given: cornice of upside-down stairs, 1 out
PARAPET_Y = 35                  # estimate
MERLON_Y = 36                   # estimate
CORNER_MERLON_TOP = 37          # estimate: taller corner merlons on the chamfer cells
GOLD_Y = 38                     # estimate

# Windows (panel rows: floor 1 = y 3..7, floor 2 = y 9..14, floor 3 = y 16..21)
SLIT_Y = (4, 6)                 # user-given: floor 1 single slit, 3 tall
# Paired windows, 4 tall including the stair head (estimate layout):
#   sill row, 3 glow rows, 1 head row; mullion over the glow + head rows.
PAIR_ROWS = {                   # floor: (sill_y, glow_y0, glow_y1, head_y)
    2: (10, 11, 13, 14),        # estimate: y 9 stays wall, head under the y 15 ledge
    3: (17, 18, 20, 21),        # estimate: y 16 stays wall, head under the y 22 ledge
}
UPPER_WINDOW = (26, 29, 30)     # estimate: glow y 26..29 + head y 30 (5 tall), centred in 24..32

# Main face
MAIN_X = (-3, 10)               # user-given
MAIN_Z = (0, 6)                 # estimate
MAIN_TOP = 23                   # user-given
MAIN_MERLON_Y = 24              # user-given
MAIN_COLUMNS = (-3, 0, 7, 10)   # user-given: 3 bays
MAIN_LEDGES = (2, 15, 23)       # user-given
FALL_TOP = 14                   # user-given: falls start at y 14 (cutout stairs at y 15)

# Ground
GROUND_X = (-18, 25)            # estimate
GROUND_Z = (-11, 10)            # estimate

OUT = 'out'


def mirror_x(x):
    return CENTRE_X2 - x


# ---------------------------------------------------------------- helpers
def face_dirs(foot, x, z):
    return outward(foot, x, z)


def build_framed_section(w, foot, y_range, ledges, frame_cells_extra=(), hidden=()):
    """Solid section with a frame on its edge ring and inset panels.

    Corner (chamfer) cells and ledge rows are frame in the outer plane; the
    other exposed edge cells are removed so the panel surface sits
    PANEL_INSET behind. `frame_cells_extra` are (x, z) edge cells forced to
    frame; `hidden` are (x, z) edge cells that stay plain wall.
    Returns {face direction: [panel cells ordered along the face]}.
    """
    x0 = min(x for x, _ in foot); x1 = max(x for x, _ in foot)
    z0 = min(z for _, z in foot); z1 = max(z for _, z in foot)
    corners = corner_cells(x0, x1, z0, z1, TOWER_CHAMFER)
    edge = ring(foot)
    for y in range(y_range[0], y_range[1] + 1):
        w.put_cells(foot, y, WALL)
    for y in range(y_range[0], y_range[1] + 1):
        for (x, z) in edge:
            if (x, z) in hidden:
                continue
            if y <= PLINTH_Y[1]:
                w.put(x, y, z, PLINTH)
            elif (x, z) in corners or (x, z) in frame_cells_extra or y in ledges:
                w.put(x, y, z, FRAME)
            else:
                for dx, dz in face_dirs(foot, x, z):
                    for k in range(PANEL_INSET):
                        w.remove(x - dx * k, y, z - dz * k)
    # panel cells per face, ordered along the face
    faces = {}
    for (x, z) in edge:
        if (x, z) in corners or (x, z) in frame_cells_extra or (x, z) in hidden:
            continue
        for d in face_dirs(foot, x, z):
            faces.setdefault(d, []).append((x, z))
    for d, cells in faces.items():
        cells.sort(key=lambda c: (c[0], c[1]))
    return faces


def put_window_column(w, cells, d, glow, head=None, head_facing=None):
    """Glow blocks (and an optional upside-down stair head) in the panel plane."""
    dx, dz = d
    for (x, z) in cells:
        px, pz = x - dx * PANEL_INSET, z - dz * PANEL_INSET
        for y in range(glow[0], glow[1] + 1):
            w.put(px, y, pz, WINDOW)
        if head is not None:
            w.put(px, head, pz, HEAD_STAIRS, facing=head_facing, half='top')


def dir_name(dx, dz):
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(dx, dz)]


def add_windows(w, faces, lower=True):
    """Windows on every panelled face that is listed in `faces`."""
    for (dx, dz), cells in faces.items():
        n = len(cells)
        mid = cells[n // 2]
        inward = dir_name(-dx, -dz)
        along = (0, 1) if dx else (1, 0)              # face axis (sorted ascending)
        neg, pos = dir_name(-along[0], -along[1]), dir_name(*along)
        px = lambda c: (c[0] - dx * PANEL_INSET, c[1] - dz * PANEL_INSET)  # noqa: E731
        if lower:
            # floor 1: single slit, centred, no head
            put_window_column(w, [mid], (dx, dz), SLIT_Y)
            # floors 2 and 3: wall, wall, window, mullion, window, wall, wall
            if n >= 5:
                left, mull, right = cells[n // 2 - 1], mid, cells[n // 2 + 1]
                for floor, (sill, g0, g1, head) in PAIR_ROWS.items():
                    put_window_column(w, [left], (dx, dz), (g0, g1), head, neg)
                    put_window_column(w, [right], (dx, dz), (g0, g1), head, pos)
                    mx, mz = px(mull)
                    for y in range(g0, head + 1):
                        w.put(mx, y, mz, MULLION)
                    for c in (left, mull, right):        # sill flush with the frame plane
                        for k in range(PANEL_INSET + 1):
                            w.put(c[0] - dx * k, sill, c[1] - dz * k, SILL)
        else:
            g0, g1, head = UPPER_WINDOW
            put_window_column(w, [mid], (dx, dz), (g0, g1), head, inward)


def paint_floor(w, cells, y):
    """Round 5 roof rule: polished deepslate border, granite / deepslate checker field."""
    s = set(cells)
    for (x, z) in cells:
        edge = any((x + dx, z + dz) not in s for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        w.put(x, y, z, ROOF_BORDER if edge else ROOF_FIELD[(x + z) % 2])


# ---------------------------------------------------------------- tower
def build_tower(w):
    x0, x1 = TOWER_X
    z0, z1 = TOWER_Z
    lower = chamfered(x0, x1, z0, z1, TOWER_CHAMFER)
    upper = chamfered(x0 + 1, x1 - 1, z0 + 1, z1 - 1, TOWER_CHAMFER)
    # inner side (x = x1) is covered by the main face for z >= MAIN_Z[0]: plain wall;
    # its visible strip in front of the main face is frame (clean junction).
    hidden = {(x1, z) for z in range(MAIN_Z[0], z1 + 1)}
    junction = {(x1, z) for z in range(z0 + 1, MAIN_Z[0])}
    faces = build_framed_section(w, lower, LOWER_Y, TOWER_LEDGES, junction, hidden)
    add_windows(w, faces, lower=True)

    # setback at main face height: deck + ring of normal stairs facing in (step down out)
    w.put_cells(lower, SETBACK_Y, DECK)
    edge = ring(lower)
    for (x, z) in edge:
        f = '+z' if z == z0 else '-z' if z == z1 else '+x' if x == x0 else '-x'
        w.put(x, SETBACK_Y, z, SETBACK_STAIRS, facing=f, half='bottom')

    # upper section
    ufaces = build_framed_section(w, upper, UPPER_Y, UPPER_LEDGES)
    add_windows(w, ufaces, lower=False)

    # crown: deck, cornice of upside-down stairs one out, parapet, merlons, gold
    w.put_cells(upper, CROWN_Y, DECK)
    for (x, z) in edge:
        f = '+z' if z == z0 else '-z' if z == z1 else '+x' if x == x0 else '-x'
        w.put(x, CROWN_Y, z, STRUCT_STAIRS, facing=f, half='top')
    w.put_cells(edge, PARAPET_Y, WALL)
    corners = corner_cells(x0, x1, z0, z1, TOWER_CHAMFER)
    for (x, z) in edge:
        if (x, z) in corners:
            w.fill(x, MERLON_Y, z, x, CORNER_MERLON_TOP, z, WALL)
            w.put(x, GOLD_Y, z, METAL)
        elif (x + z) % 2 == 0:
            w.put(x, MERLON_Y, z, WALL)
    paint_floor(w, upper, CROWN_Y)
    # setback corner cells visible between the stair ring and the upper section
    for (x, z) in lower:
        if (x, z) not in edge and (x, z) not in set(upper):
            w.put(x, SETBACK_Y, z, ROOF_BORDER)


def mirrored_tower():
    t = World()
    build_tower(t)
    m = World()
    flip = {'+x': '-x', '-x': '+x'}
    for (x, y, z), b in t.items():
        p = dict(b.props)
        if 'facing' in p:
            p['facing'] = flip.get(p['facing'], p['facing'])
        m.put(mirror_x(x), y, z, b.name, **p)
    return t, m


# ---------------------------------------------------------------- main face
def build_main_face(w):
    x0, x1 = MAIN_X
    z0, z1 = MAIN_Z
    w.fill(x0, 0, z0, x1, MAIN_TOP, z1, WALL)
    w.fill(x0, PLINTH_Y[0], z0, x1, PLINTH_Y[1], z0, PLINTH)
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            w.fill(x, MAIN_MERLON_Y, z0, x, MAIN_MERLON_Y, z0 + 1, WALL)


def frame_main_face(w):
    """3-bay tuff frame on the main face (as frame study C), falls in the outer bays."""
    x0, x1 = MAIN_X
    fall_x = {x for a, b in E.LAVAFALL_X for x in range(a, b + 1)}
    ex0, ex1 = MAIN_COLUMNS[1], MAIN_COLUMNS[2]
    # the old falls in front of the face go; they now run in the panel plane
    for x in fall_x:
        for y in range(0, FALL_TOP + 1):
            w.remove(x, y, E.LAVAFALL_Z)
    for y in range(0, MAIN_TOP + 1):
        for x in range(x0, x1 + 1):
            if x in fall_x and y <= FALL_TOP:
                w.put(x, y, 0, 'lava')
            elif x in fall_x and y == E.BAND_Y:
                b = w.get(x, y, 0)
                w.put(x, y, 0, FRAME_STAIRS, **b.props)     # cutout stairs in the ledge
            elif ex0 < x < ex1 and y <= E.LINTEL_Y:
                continue                                     # opening + lintel trim
            elif x in MAIN_COLUMNS and (y > PLINTH_Y[1] or (x in (ex0, ex1) and y >= 1)):
                w.put(x, y, 0, FRAME)
            elif y in MAIN_LEDGES:
                w.put(x, y, 0, FRAME)
            elif y <= PLINTH_Y[1]:
                continue
            else:
                for k in range(PANEL_INSET):
                    w.remove(x, y, k)
    for x in fall_x:                                         # falls reach the channels
        w.put(x, -1, 0, 'lava')
    # wall-walk (behind the y 23 ledge, between the merlons)
    walk = [(x, z) for x in range(x0, x1 + 1) for z in range(1, MAIN_Z[1] + 1)
            if w.get(x, MAIN_TOP + 1, z) is None]
    paint_floor(w, walk, MAIN_TOP)


def build():
    w = World()
    w.fill(GROUND_X[0], -1, GROUND_Z[0], GROUND_X[1], -1, GROUND_Z[1], 'grass_block')
    build_main_face(w)
    E.build_entrance(w, fall_top=FALL_TOP, roles={
        'wall': WALL, 'cracked': 0.0, 'structure': 'polished_deepslate',
        'foundation': OUTSIDE_FLOOR, 'path': OUTSIDE_FLOOR,
        'arch': 'tuff_bricks', 'arch_accent': 'chiseled_tuff',
        'cutout_stairs': FRAME_STAIRS})
    frame_main_face(w)
    left, right = mirrored_tower()
    for part in (left, right):
        for (x, y, z), b in part.items():
            w.put(x, y, z, b.name, **b.props)
    w.replace(WALL, 'cracked_deepslate_bricks', CRACKED, seed=21)
    return w


world = build()

if __name__ == '__main__':
    x0, x1 = TOWER_X
    z0, _ = TOWER_Z
    cx = (x0 + x1) / 2 + 0.5
    st = Style(ao=0.38)
    render(world, iso('front-left'), f'{OUT}/v2_iso.png', style=st, min_long_side=2200,
           title='Castle v2: front-left',
           note='Two mirrored towers (9-wide faces) and a 3-bay main face in a polished tuff '
                'frame; panels set back 1. Palette B, round 5 floors.',
           labels=[
               L('Crown with gold caps (y 34-38)', (x0 + 1.5, GOLD_Y + 1, z0 + 0.5), side='left'),
               L('Upper section, 7-wide face (y 24-33)', (x0 + 2, 28, z0 + 1), side='left'),
               L('Setback at main face height (y 23)', (x0 + 0.5, SETBACK_Y + 0.6, z0 + 3), side='left'),
               L('Paired windows, chiseled tuff mullion', (cx, 19.5, z0 + 1), side='left'),
               L('Tower: 9-wide front face', (cx - 2, 11, z0), side='left'),
               L('Polished tuff frame', (x0 + 1, 5, z0), side='left'),
               L('Floor ledges y 2 / 8 / 15 / 22', (x0 + 0.5, 8.5, z0 + 3), side='left'),
               L('Single slit window', (cx, 5, z0 + 1), side='left'),
               L('3-bay main face', (8.5, 19, 0.5), side='right'),
               L('Lavafall bays', (9, 10, 0.5), side='right'),
               L('Entrance', (3.5, 7, 0), side='right'),
           ])
    render(world, ortho('front'), f'{OUT}/v2_elevation.png', ruler=True, grid=True,
           style=Style(ao=0.45, glow=0.3), scale=30,
           title='Castle v2: front elevation (1 square = 1 block)')
    render(world, iso('front-right'), f'{OUT}/v2_iso_right.png', style=st, min_long_side=2200,
           title='Castle v2: front-right')
    render(world, iso('front-left', yaw=40, pitch=22, tones=LOW_SUN),
           f'{OUT}/v2_window_closeup.png', style=st, scale=60,
           clip={'x': (x0 - 1, x1), 'y': (7, 22), 'z': (z0 - 1, TOWER_Z[1])},
           title='Castle v2: left tower floors 2 and 3, paired windows',
           note='Low sun from the right. Sill, chiseled tuff mullion and upside-down '
                'stair heads sit in the panel plane, 1 behind the frame.')
