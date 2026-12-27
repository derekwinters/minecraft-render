"""Enchanting bell tower: a large octagonal bell tower for the modular castle
whose top storey is a full enchanting room (enchanting table + 15 bookshelves).

Based on the chapel bell tower in kit.py (octagonal stone-brick body mixed
with cracked / mossy, cobblestone base, deepslate-tile octagonal spire,
polished diorite accents), with this tower's own accent set, which the user
already likes: polished diorite used heavily, PURPLE STAINED GLASS windows
and AMETHYST accents.

Every size is a PROPOSAL (ESTIMATE) unless marked USER.

Renders (python -m blockrender scenes/greymantle/enchant_tower.py):
    out/enchant_tower_iso.png            3D exterior
    out/enchant_tower_cutaway.png        front half removed: storeys, floors, ladder
    out/enchant_tower_enchant_plan.png   plan of the enchanting room
    out/enchant_tower_elevation.png      front elevation with storey heights
and the notes file scenes/greymantle/enchant_tower_notes.md (block bill).

build(option) takes a facade option from OPTIONS ('A' = this design, the
default); enchant_tower_options.py renders and compares the options.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kit as K                                         # noqa: E402
from blockrender import World, L, iso, ortho, render    # noqa: E402
from blockrender.world import chamfered, ring          # noqa: E402

OUT = 'out'
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- dimensions
CELL = 16                 # module plot 16 x 16 (USER)
TOWER = 13                # octagonal tower, outer width in x and z (ESTIMATE)
CHAMFER = 3               # chamfer of the octagon corners, blocks (ESTIMATE)
TOWER_X0 = 1              # tower corner inside the cell, x (ESTIMATE: 1 left, 2 right)
TOWER_Z0 = 2              # tower corner inside the cell, z (ESTIMATE: 2 yard in front)
WALL = 1                  # wall thickness (ESTIMATE, as the chapel tower)
FLOOR_T = 2               # floor thickness, blocks (USER: floors are 2 thick)
STOREY = 6                # floor-to-floor height (USER: 6). Interpreted as a 2-block
                          # floor + 4 rows of clear headroom (ESTIMATE interpretation)
HEADROOM = STOREY - FLOOR_T
STOREYS = ('Ground floor: entrance hall',
           'First floor: store room',
           'Second floor: enchanting room')   # 3 storeys under the bell stage (ESTIMATE)
GROUND = 0                # y of the bottom row of the ground floor (plinth top = y 1)
BELL_STAGE = 6            # bell stage wall rows above its floor (ESTIMATE)
ARCH_W, ARCH_H = 3, 4     # bell-stage openings, one per cardinal face (ESTIMATE)
ENCH_WIN_W, ENCH_WIN_H = 3, 3   # enchanting-room windows, per cardinal face (ESTIMATE)
LOW_WIN_H = 2             # lower-storey windows, 1 wide (ESTIMATE)
SPIRE_STAGES = ((0, 3, 2), (1, 3, 3), (2, 2, 3), (3, 2, 3), (4, 1, 3), (5, 1, 3))
                          # (inset k, chamfer, rows) per spire stage (ESTIMATE)
SHELF_RING = 2            # bookshelves 2 blocks from the table (USER / game rule)
CUT_SCALE = 40              # cutaway px per block (render setting)
CUT_YAW, CUT_PITCH = 22, 16  # cutaway camera: looking almost straight into the cut
SHELVES = 15              # bookshelves for max level 30 (USER / game rule)

# ---------------------------------------------------------------- this tower's accents
DIO = 'polished_diorite'
DIO_STAIRS = 'polished_diorite_stairs'
DIO_SLAB = 'polished_diorite_slab'
AMETHYST = 'amethyst_block'
CLUSTER = 'amethyst_cluster'
PGLASS = 'purple_stained_glass'
PPANE = 'purple_stained_glass_pane'

# derived coordinates
X0, Z0 = TOWER_X0, TOWER_Z0
X1, Z1 = X0 + TOWER - 1, Z0 + TOWER - 1
XM, ZM = X0 + TOWER // 2, Z0 + TOWER // 2         # centre column (7, 8)


def floor_y(k):
    """Bottom row of floor k (k = 0 ground, len(STOREYS) = bell-stage floor)."""
    return GROUND + k * STOREY


def walk_y(k):
    return floor_y(k) + FLOOR_T


ENCH = len(STOREYS) - 1                 # index of the enchanting storey
EY = walk_y(ENCH)                       # enchanting-room walking level (table y)
BELL_FLOOR = floor_y(len(STOREYS))
BY = BELL_FLOOR + FLOOR_T               # bell-stage walking level
TOP = BY + BELL_STAGE - 1               # top row of the bell-stage walls
LADDER = (X1 - 3, Z1 - 1)               # ladder column, against the back wall
TABLE = (XM, EY, ZM)
GAP = (XM, ZM - SHELF_RING)             # entrance gap in the shelf ring (front middle)

CELLS = chamfered(X0, X1, Z0, Z1, CHAMFER)
EDGE = set(ring(CELLS))
INNER = set(CELLS) - EDGE
# the 8 vertices of the octagon (where a flat face meets a chamfer)
VERTS = [(X0 + CHAMFER, Z0), (X1 - CHAMFER, Z0), (X0 + CHAMFER, Z1), (X1 - CHAMFER, Z1),
         (X0, Z0 + CHAMFER), (X0, Z1 - CHAMFER), (X1, Z0 + CHAMFER), (X1, Z1 - CHAMFER)]
# cardinal faces: (centre cell, axis along the face, outward direction)
FACES = [((XM, Z0), 'x', '-z'), ((XM, Z1), 'x', '+z'),
         ((X0, ZM), 'z', '-x'), ((X1, ZM), 'z', '+x')]
# chamfer faces: the two middle cells of each diagonal
DIAG = [(X0 + 1, Z0 + 2), (X0 + 2, Z0 + 1), (X1 - 1, Z0 + 2), (X1 - 2, Z0 + 1),
        (X0 + 1, Z1 - 2), (X0 + 2, Z1 - 1), (X1 - 1, Z1 - 2), (X1 - 2, Z1 - 1)]


def along(c, ax, d):
    x, z = c
    return (x + d, z) if ax == 'x' else (x, z + d)


# ---------------------------------------------------------------- enchanting layout
def shelf_layout(table=None):
    """15 bookshelves on the ring 2 blocks from the table, no corners (valid in
    both editions): 11 at table level (12 ring sides minus the entrance gap)
    plus 4 one block up on the outer cells of the left and right sides.
    table: (x, y, z) of the table (default TABLE); the gap is the front middle."""
    tx, ty, tz = table or TABLE
    gap = (tx, tz - SHELF_RING)
    r = SHELF_RING
    low = [(tx + dx, ty, tz + dz) for dx in range(-r, r + 1) for dz in range(-r, r + 1)
           if max(abs(dx), abs(dz)) == r and min(abs(dx), abs(dz)) < r]
    low = [p for p in low if (p[0], p[2]) != gap]
    high = [(tx + sx * r, ty + 1, tz + sz) for sx in (-1, 1) for sz in (-1, 1)]
    return low + high


def check_enchanting(w, table=None):
    """Count valid shelves with the game rule: a shelf at horizontal offset
    (dx, dz) with max(|dx|, |dz|) = 2 and dy in {0, 1} counts if the block
    halfway toward the table (offset rounded toward it) is air. Also check
    the 3 x 3 x 2 'between' ring is completely empty and the gap is walkable.
    table: (x, y, z) of the table (default TABLE)."""
    tx, ty, tz = table or TABLE
    gap = (tx, tz - SHELF_RING)
    assert w.get(tx, ty, tz).name == 'enchanting_table'
    valid, corner = 0, 0
    for dy in (0, 1):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) != 2:
                    continue
                b = w.get(tx + dx, ty + dy, tz + dz)
                if b is None or b.name != 'bookshelf':
                    continue
                mx, mz = tx + (dx // 2 if dx > 0 else -((-dx) // 2)), \
                    tz + (dz // 2 if dz > 0 else -((-dz) // 2))
                if w.get(mx, ty + dy, mz) is None:
                    valid += 1
                    corner += abs(dx) == 2 and abs(dz) == 2
    for dy in (0, 1):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0):
                    assert w.get(tx + dx, ty + dy, tz + dz) is None, \
                        f'between block not air at {(tx + dx, ty + dy, tz + dz)}'
        assert w.get(gap[0], ty + dy, gap[1]) is None, 'entrance gap blocked'
    assert valid == SHELVES, f'{valid} valid bookshelves, expected {SHELVES}'
    assert corner == 0, 'corner shelves used'
    assert w.get(tx, ty + 2, tz) is None, 'block on top of the table'
    return valid


# ---------------------------------------------------------------- facade options
# The tower body, floors, ladder, enchanting room, bell and spire are shared;
# only the facade treatment changes. Option A is the original design. The
# post-and-glass options follow the user's brief (USER): "diorite posts with
# purple glass in between; amethyst for post caps, roof trim". Their exact
# layout is a PROPOSAL.
#   lower:  'windows' 1 x 2 pane windows on the flat faces (A)
#           'twin'    twin 1 x 2 lancets either side of a mid-face post (E)
#   ench:   'windows' 3 x 3 windows in a stone wall (A)
#           'posts'   posts at the 8 vertices + 4 mid-faces, glass in every bay
#   glass:  'pane' or 'block' (purple glass in the enchanting bays)
#   pilaster: posts project 1 block out on the enchanting storey
#   quoins: how far up the vertex posts run: 'top' (to the cornice) or 'ench'
#           (stop under the amethyst caps on top of the enchanting storey)
#   caps:   amethyst post caps: 'ench' (on the enchanting-storey cornice),
#           'top' (one block proud of each post in the cornice row) or None
#   bell:   'arches' 3 x 4 arches (A), 'open' every bay open between the posts
#           (belvedere), 'twin' twin 1 x 4 openings beside a mid post
#   eaves:  amethyst trim ring on the spire eaves; hips: an amethyst stud on
#           every step of the spire's 8 hip lines
OPTIONS = {
    'A': dict(title='A. Current', lower='windows', ench='windows', glass='pane',
              pilaster=False, quoins='top', caps=None, bell='arches', eaves=False,
              hips=False),
    'B': dict(title='B. Post and glass band', lower='windows', ench='posts', glass='pane',
              pilaster=False, quoins='ench', caps='ench', bell='arches', eaves=False,
              hips=False),
    'C': dict(title='C. Lantern crown', lower='windows', ench='posts', glass='block',
              pilaster=True, quoins='ench', caps='ench', bell='arches', eaves=True,
              hips=False),
    'D': dict(title='D. Tall glass belvedere', lower='windows', ench='posts', glass='pane',
              pilaster=False, quoins='top', caps=None, bell='open', eaves=True,
              hips=True),
    'E': dict(title='E. Posts on every storey', lower='twin', ench='posts', glass='pane',
              pilaster=False, quoins='top', caps='top', bell='twin', eaves=False,
              hips=False),
    # F ("E revised", the user: "E with more glass, and put the room at the top
    # level"): a different section (enchanting room on top, bell in a lantern on
    # the spire), so it has its own builder in enchant_tower_f.py.
    'F': dict(title='F. E revised: glass storeys, room on top', layout='top',
              lower='bays', ench='posts', glass='block', pilaster=False, quoins='top',
              caps='top', bell='lantern', eaves=False, hips=False),
    # G (The user: "I like the roof on E, I just wanted the room moved up a level
    # to be on the 4th level"): F's body under E's roof (roof() above), bell in
    # a chamber hollowed out of the lowest spire stages; enchant_tower_g.py.
    'G': dict(title="G. F's glass body, E's roof", layout='top', builder='enchant_tower_g',
              lower='bays', ench='posts', glass='block', pilaster=False, quoins='top',
              caps='top', bell='spire', eaves=False, hips=False),
    # H (The user: "Limited glass except level 4. Keep 1-3 less accents, like just
    # the base blocks."): G with a plain stone body on levels 1-3 (one small
    # window per flat face per storey) and furnished lower rooms;
    # enchant_tower_h.py.
    'H': dict(title='H. Plain stone body, glass crown', layout='top',
              builder='enchant_tower_h', lower='plain', ench='posts', glass='block',
              pilaster=False, quoins='none', caps='top', bell='spire', eaves=False,
              hips=False),
    # I (The user on H: a worker's room, a potion room, more diorite colour on
    # levels 1-3): H with diorite quoins / bands / window surrounds below level 4
    # and a bedroom on level 1; enchant_tower_i.py.
    'I': dict(title='I. H + diorite, worker room', layout='top',
              builder='enchant_tower_i', lower='plain', ench='posts', glass='block',
              pilaster=False, quoins='none', caps='top', bell='spire', eaves=False,
              hips=False),
}
SECTION_OPTIONS = [k for k, o in OPTIONS.items() if o.get('layout') != 'top']   # A-E
MIDS = [c for c, _, _ in FACES]          # the 4 mid-face cells
POSTS = VERTS + MIDS                     # 12 posts
POST_SET = set(POSTS)
CAP_Y = BELL_FLOOR                       # cap row: the bottom row of the bell floor
DOOR_HEAD = walk_y(0) + 2                # amethyst keystone row over the door


def outward(c):
    """Outward unit step of a flat-face cell (vertex or mid-face)."""
    x, z = c
    if z == Z0:
        return 0, -1
    if z == Z1:
        return 0, 1
    return (-1, 0) if x == X0 else (1, 0)


def pane_axis(c):
    x, z = c
    if z in (Z0, Z1):
        return 'x'
    if x in (X0, X1):
        return 'z'
    return None                          # chamfer (diagonal) cell: use a glass block


def _post_column(w, c, y0, y1):
    x, z = c
    if (x, z) == (XM, Z0):               # front mid post stands on the door keystone
        y0 = max(y0, DOOR_HEAD + 1)
    w.fill(x, y0, z, x, y1, z, DIO)


def exterior(w, o):
    """Base course, posts / quoins, string courses, lower windows, door and the
    enchanting-storey wall for facade option `o`."""
    # base course: cobblestone row, then a polished diorite row
    for x, z in EDGE:
        w.put(x, GROUND + 2, z, K.BASE)
        w.put(x, GROUND + 3, z, DIO)
    # diorite quoins / posts on the 8 octagon vertices
    qtop = TOP if o['quoins'] == 'top' else CAP_Y - 1
    for c in VERTS:
        _post_column(w, c, GROUND + 3, qtop)
    if o['lower'] == 'twin':             # E: mid-face posts from the base course up
        for c in MIDS:
            _post_column(w, c, GROUND + 3, TOP)
    # floor string courses (diorite) at the top row of every floor
    for k in range(1, len(STOREYS) + 1):
        for x, z in EDGE:
            w.put(x, floor_y(k) + 1, z, DIO)
    # top course of the bell stage
    for x, z in EDGE:
        w.put(x, TOP, z, DIO)

    # ---- lower storey windows (purple glass panes) and door
    for k in range(ENCH):
        y = walk_y(k) + 1
        for c, ax, out in FACES:
            if k == 0 and out == '-z':
                continue
            cells = [c] if o['lower'] == 'windows' else [along(c, ax, -1), along(c, ax, 1)]
            for p in cells:
                for dy in range(LOW_WIN_H):
                    w.put(p[0], y + dy, p[1], PPANE, axis=ax)
                w.put(p[0], y + LOW_WIN_H, p[1], DIO)    # diorite head
                w.put(p[0], y - 1, p[1], DIO)            # diorite sill
        for x, z in DIAG[::2]:                           # slit on each chamfer
            w.put(x, y, z, PGLASS)
    # door, front centre, with diorite surround and an amethyst keystone
    g = walk_y(0)
    w.clear(XM, g, Z0, XM, g + 1, Z0)
    w.door(XM, g, Z0, K.DOOR, facing='-z')
    for y in range(g, g + 3):
        w.put(XM - 1, y, Z0, DIO)
        w.put(XM + 1, y, Z0, DIO)
    w.put(XM, DOOR_HEAD, Z0, AMETHYST)
    for sx in (-2, 2):
        w.put(XM + sx, g + 2, Z0 - 1, 'lantern')
        w.put(XM + sx, g + 1, Z0 - 1, 'diorite_wall')
        w.put(XM + sx, g, Z0 - 1, 'diorite_wall')

    if o['ench'] == 'windows':
        ench_windows(w)
    else:
        ench_posts(w, o)


def ench_windows(w):
    """Option A: 3 x 3 purple glass, diorite jambs, amethyst sills and keystone."""
    half = ENCH_WIN_W // 2
    for c, ax, out in FACES:
        for d in range(-half, half + 1):
            for dy in range(ENCH_WIN_H):
                p = along(c, ax, d)
                w.put(p[0], EY + 1 + dy, p[1], PPANE, axis=ax)
            p = along(c, ax, d)
            w.put(p[0], EY, p[1], AMETHYST)                       # amethyst sill
        for d in (-half - 1, half + 1):
            p = along(c, ax, d)
            for dy in range(ENCH_WIN_H + 1):
                w.put(p[0], EY + dy, p[1], DIO)                   # jambs
        for d in range(-half - 1, half + 2):                      # diorite head
            p = along(c, ax, d)
            w.put(p[0], EY + ENCH_WIN_H + 1, p[1], DIO)
        w.put(c[0], EY + ENCH_WIN_H + 1, c[1], AMETHYST)          # amethyst keystone
    for x, z in DIAG:                                             # chamfer lights
        for dy in (1, 2):
            w.put(x, EY + dy, z, PGLASS)
        w.put(x, EY, z, AMETHYST)
    # projecting diorite sill ledge outside, amethyst clusters on its ends
    for c, ax, out in FACES:
        ox, oz = outward(c)
        for d in range(-half, half + 1):
            p = along(c, ax, d)
            w.put(p[0] + ox, EY, p[1] + oz, DIO_STAIRS,
                  facing={'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[out], half='top')
            if d:
                w.put(p[0] + ox, EY + 1, p[1] + oz, CLUSTER)


def ench_posts(w, o):
    """Options B-E: 12 full-height diorite posts round the enchanting storey
    (8 vertices + 4 mid-faces) and purple glass filling every bay between
    them, floor to ceiling (walk level to the row under the bell floor)."""
    y0, y1 = EY, CAP_Y - 1
    for c in POSTS:
        _post_column(w, c, floor_y(ENCH) + 1, y1)
    for c in EDGE:
        if c in POST_SET:
            continue
        ax = pane_axis(c)
        for y in range(y0, y1 + 1):
            if ax and o['glass'] == 'pane':
                w.put(c[0], y, c[1], PPANE, axis=ax)
            else:
                w.put(c[0], y, c[1], PGLASS)
    if o['pilaster']:                    # C: posts stand 1 block proud of the wall
        for c in POSTS:
            ox, oz = outward(c)
            x, z = c[0] + ox, c[1] + oz
            back = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(ox, oz)]
            w.put(x, floor_y(ENCH), z, DIO_STAIRS, facing=back, half='top')   # corbel
            w.fill(x, floor_y(ENCH) + 1, z, x, y1, z, DIO)
            w.put(x, CAP_Y, z, AMETHYST)                                    # cap
    if o['caps'] == 'ench':
        for c in POSTS:
            w.put(c[0], CAP_Y, c[1], AMETHYST)


def upper(w, o):
    """Bell stage, cornice and spire for facade option `o`; returns view info."""
    ha = ARCH_W // 2
    if o['bell'] == 'arches':
        # open arches with diorite surrounds and amethyst keystones
        for c, ax, out in FACES:
            for d in range(-ha, ha + 1):
                p = along(c, ax, d)
                for dy in range(ARCH_H):
                    w.remove(p[0], BY + dy, p[1])
                w.put(p[0], BY + ARCH_H, p[1], DIO)               # arch head
            for d in (-ha - 1, ha + 1):
                p = along(c, ax, d)
                for dy in range(ARCH_H + 1):
                    w.put(p[0], BY + dy, p[1], DIO)               # jambs
            w.put(c[0], BY + ARCH_H, c[1], AMETHYST)              # keystone
            # inside corners: polished diorite upside-down stairs round the arch top
            for d, f in ((-ha, '-' + ax), (ha, '+' + ax)):
                p = along(c, ax, d)
                w.put(p[0], BY + ARCH_H - 1, p[1], DIO_STAIRS, facing=f, half='top')
    elif o['bell'] == 'open':
        # D: belvedere - every bay between the 12 posts open, diorite head band
        for c in POSTS:
            _post_column(w, c, BY, TOP)
        for c in EDGE:
            if c in POST_SET:
                continue
            for dy in range(ARCH_H):
                w.remove(c[0], BY + dy, c[1])
            w.put(c[0], BY + ARCH_H, c[1], DIO)
    else:
        # E: twin 1-wide openings either side of the mid post, diorite heads
        for c, ax, out in FACES:
            for d in (-1, 1):
                p = along(c, ax, d)
                for dy in range(ARCH_H):
                    w.remove(p[0], BY + dy, p[1])
                w.put(p[0], BY + ARCH_H, p[1], DIO)
            for d in (-2, 2):
                p = along(c, ax, d)
                for dy in range(ARCH_H + 1):
                    w.put(p[0], BY + dy, p[1], DIO)               # outer jambs
    # bell beam (spruce log) across the tower and the bell under it
    for x in range(X0 + 1, X1):
        w.put(x, BY + ARCH_H, ZM, 'spruce_log')
    w.put(XM, BY + ARCH_H - 1, ZM, 'bell')
    w.put(X0 + 2, BY, Z1 - 3, 'lantern')
    return roof(w, o, TOP)


def roof(w, o, top):
    """Post caps, corbel cornice, octagonal slate spire, lucarnes and finial on
    a tower whose walls end in row `top` (A-E: TOP; option G reuses it on the
    F body). Returns view info (spire_base, spire_top, lucarne)."""
    if o['caps'] == 'top':               # E: amethyst caps project under the eaves
        for c in POSTS:
            ox, oz = outward(c)
            w.put(c[0] + ox, top, c[1] + oz, AMETHYST)
    # cornice: diorite corbels one block out under the spire eaves
    for x, z in EDGE:
        for dx, dz, f in ((0, -1, '+z'), (0, 1, '-z'), (-1, 0, '+x'), (1, 0, '-x')):
            q = (x + dx, z + dz)
            if q not in CELLS and w.get(q[0], top, q[1]) is None:
                w.put(q[0], top, q[1], DIO_STAIRS, facing=f, half='top')

    # ---- octagonal slate spire
    y = top + 1
    eaves = chamfered(X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, CHAMFER + 1)
    eaves_edge = set(ring(eaves))
    for x, z in eaves:
        w.put(x, y, z, AMETHYST if o['eaves'] and (x, z) in eaves_edge else K.SLATE)
    y += 1
    spire_base = y
    for k, c, rows in SPIRE_STAGES:
        x0, x1, z0, z1 = X0 + k, X1 - k, Z0 + k, Z1 - k
        fp = chamfered(x0, x1, z0, z1, c)
        edge = set(ring(fp))
        hips = {(x0 + c, z0), (x1 - c, z0), (x0 + c, z1), (x1 - c, z1),
                (x0, z0 + c), (x0, z1 - c), (x1, z0 + c), (x1, z1 - c)}
        for r in range(rows):
            for x, z in fp:
                if r == rows - 1 and (x, z) in edge and len(fp) > 5:
                    if o['hips'] and (x, z) in hips:
                        w.put(x, y, z, AMETHYST)     # amethyst stud on each hip step
                        continue
                    dx, dz = XM - x, ZM - z          # stair rises toward the centre
                    f = ('+x' if dx > 0 else '-x') if abs(dx) > abs(dz) else \
                        ('+z' if dz > 0 else '-z')
                    w.put(x, y, z, K.ROOF, facing=f)
                else:
                    w.put(x, y, z, K.SLATE)
            y += 1
    # small purple lucarnes on the first spire stage
    k0 = SPIRE_STAGES[1][0]
    ly = spire_base + SPIRE_STAGES[0][2]
    for x, z in ((XM, Z0 + k0), (XM, Z1 - k0), (X0 + k0, ZM), (X1 - k0, ZM)):
        w.put(x, ly + 1, z, PGLASS)
        w.put(x, ly, z, DIO)
    # finial: diorite, amethyst block, amethyst cluster
    w.put(XM, y, ZM, DIO)
    w.put(XM, y + 1, ZM, AMETHYST)
    w.put(XM, y + 2, ZM, CLUSTER)
    return dict(spire_base=spire_base, spire_top=y + 2, lucarne=ly)


# ---------------------------------------------------------------- build
def build(option='A'):
    """Build the tower with facade option `option` (a key of OPTIONS)."""
    o = OPTIONS[option]
    if o.get('layout') == 'top':             # F, G: own section, own builder
        import importlib
        return importlib.import_module(o.get('builder', 'enchant_tower_f')).build()
    w = World()
    # terrain and plinth (the yard): cobble plinth across the whole cell,
    # top at y GROUND + 1 so the yard walks at the ground-floor level
    for x in range(-3, CELL + 3):
        for z in range(-4, CELL + 3):
            w.put(x, GROUND - 1, z, 'grass_block')
    for x in range(CELL):
        for z in range(CELL):
            edge = x in (0, CELL - 1) or z in (0, CELL - 1)
            w.put(x, GROUND, z, K.BASE)
            w.put(x, GROUND + 1, z, K.BASE if edge else 'gravel')
    for x in range(CELL):                       # diorite coping on the plinth edge
        for z in range(CELL):
            if (x in (0, CELL - 1) or z in (0, CELL - 1)):
                w.put(x, GROUND + 1, z, DIO)
    # front steps: two steps down to the grass in front of the door
    for x in range(XM - 1, XM + 2):
        w.put(x, GROUND, -1, K.BASE)
        w.put(x, GROUND + 1, -1, K.TRIM_STAIRS, facing='+z')
        w.put(x, GROUND, -2, K.TRIM_STAIRS, facing='+z')
    for x in range(XM - 1, XM + 2):             # path from the steps to the door
        for z in range(0, Z0):
            w.put(x, GROUND + 1, z, 'smooth_stone')

    # tower shell, full height, then hollow the storeys
    for x, z in EDGE:
        w.fill(x, GROUND, z, x, TOP, z, K.BODY)
    for k in range(len(STOREYS) + 1):           # 2-thick floors (k = len: bell floor)
        y0 = floor_y(k)
        for x, z in INNER:
            w.put(x, y0, z, K.BODY)                         # underside / ceiling
            w.put(x, y0 + 1, z, DIO if (x + z) % 2 else 'smooth_stone')
    # enchanting-room floor: amethyst inlay under the 3 x 3 ring round the table
    tx, ty, tz = TABLE
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            w.put(tx + dx, ty - 1, tz + dz, AMETHYST if (dx, dz) != (0, 0) else DIO)
    # ladder route: a 1 x 1 opening through every 2-thick floor, ladder the whole way
    lx, lz = LADDER
    for y in range(walk_y(0), BY):
        w.put(lx, y, lz, 'ladder', wall='+z')

    exterior(w, o)

    # ---- enchanting room contents
    w.put(tx, ty, tz, 'enchanting_table')
    for p in shelf_layout():
        w.put(*p, 'bookshelf')
    for sx in (-2, 2):                       # ring corners: amethyst + cluster (not shelves)
        for sz in (-2, 2):
            if (tx + sx, tz + sz) == GAP:
                continue
            w.put(tx + sx, ty, tz + sz, AMETHYST)
            w.put(tx + sx, ty + 1, tz + sz, CLUSTER)
    for sx in (-2, 2):                       # candles on the side shelves' middle
        w.put(tx + sx, ty + 1, tz, 'candle')
    w.put(tx, ty + 1, tz + 2, 'candle')
    w.put(tx, ty, tz + 4, 'lectern')                       # behind the ring
    w.put(X0 + 2, ty, tz + 4, 'chest', facing='+x')
    w.put(X0 + 2, ty, tz - 3, 'chest', facing='+x')
    for x, z in ((tx - 3, tz - 3), (tx + 3, tz - 3), (tx - 3, tz + 3), (tx + 3, tz + 3)):
        w.put(x, EY + HEADROOM - 1, z, 'lantern', hanging=True)
    w.put(tx, EY + HEADROOM - 1, tz, 'lantern', hanging=True)

    # ---- lower storey dressing
    g0, g1 = walk_y(0), walk_y(1)
    w.put(XM, g0 + HEADROOM - 1, ZM, 'lantern', hanging=True)
    w.put(X0 + 2, g0, ZM - 1, 'barrel')
    w.put(X0 + 2, g0, ZM, 'barrel')
    w.put(X0 + 2, g0, ZM + 1, 'chest', facing='+x')
    K.banner(w, XM, g0 + 3, Z1 - 1, '+z')
    w.put(XM, g1 + HEADROOM - 1, ZM, 'lantern', hanging=True)
    for z in range(ZM - 2, ZM + 3):
        w.put(X0 + 2, g1, z, 'barrel' if z % 2 else 'chest', facing='+x')
    w.put(X1 - 2, g1, ZM - 2, 'barrel')
    w.put(X1 - 2, g1, ZM - 1, 'barrel')
    w.put(X1 - 2, g1 + 1, ZM - 2, 'barrel')

    info = upper(w, o)

    K.weather(w)
    n = check_enchanting(w)
    info['shelves'] = n
    info['option'] = option
    return w, info


# ---------------------------------------------------------------- views
def iso_labels(info):
    sb = info['spire_base']
    return [
        L('Octagonal deepslate-tile spire', (XM + 0.5, sb + 6, Z0 + 4), 'left'),
        L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right'),
        L('Purple glass lucarnes', (XM + 0.5, info['lucarne'] + 1.5, Z0 + 1), 'right'),
        L('Polished diorite corbel cornice', (X0 + 0.5, TOP + 0.6, Z0 + 3), 'left'),
        L('Bell stage: open arches, bell', (XM + 0.5, BY + 2, Z0), 'right'),
        L('Diorite arch surround, amethyst keystone', (XM - 1, BY + ARCH_H + 0.5, Z0),
          'left'),
        L('Enchanting room: 3 x 3 purple glass', (XM + 1.5, EY + 2.5, Z0), 'right'),
        L('Amethyst sill + clusters', (XM - 0.5, EY + 0.5, Z0), 'left'),
        L('Purple glass on the chamfers', (X0 + 2.5, EY + 1.5, Z0 + 1), 'left'),
        L('Polished diorite quoins (8 vertices)', (X1 - CHAMFER + 0.5, walk_y(1) + 2, Z0),
          'right'),
        L('Diorite string course at each floor', (X0 + 0.5, floor_y(1) + 1.5, Z0 + 4.5),
          'left'),
        L('Purple glass panes, diorite sill + head', (X0, walk_y(1) + 1.5, ZM + 0.5),
          'left'),
        L('Base course: cobblestone + diorite', (X0 + 0.5, GROUND + 3, Z0 + 5), 'left'),
        L('Door: diorite jambs, amethyst keystone', (XM + 0.5, walk_y(0) + 1, Z0),
          'right'),
        L('Cobblestone plinth, diorite coping (16 x 16)', (CELL - 1, GROUND + 1.5, 2),
          'right'),
    ]


def cut_labels(info):
    tx, ty, tz = TABLE
    labs = [
        L('Bell stage + bell', (XM + 0.5, BY + ARCH_H + 0.3, ZM + 0.5), 'right'),
        L('Bell floor: 2 thick', (X0 + 1.5, BELL_FLOOR + 1, ZM), 'left'),
        L(STOREYS[2] + ' (4 rows headroom)', (X0 + 2, EY + 3, ZM + 2), 'left'),
        L('Enchanting table', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bookshelf ring: 15 in all (back half shown)', (tx - 1.5, ty + 2, tz + 1.5), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(2) + 1, ZM), 'left'),
        L(STOREYS[1], (X0 + 3, walk_y(1) + 2, ZM + 2), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(1) + 1, ZM), 'left'),
        L(STOREYS[0], (X0 + 3, walk_y(0) + 2, ZM + 2), 'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        L('Ladder through 1 x 1 floor openings', (LADDER[0] + 0.5, walk_y(1) + 2,
                                                   LADDER[1] + 0.9), 'right'),
    ]
    return labs


def plan_labels():
    tx, ty, tz = TABLE
    return [
        L('Enchanting table', (tx + 0.5, ty + 0.75, tz + 0.5), 'right'),
        L('15 bookshelves (11 at table level + 4 one up)', (tx + 1.5, ty + 1, tz - 1.5),
          'right'),
        L('Shelf one block up', (tx - 1.5, ty + 2, tz - 0.5), 'left'),
        L('Shelf one block up', (tx + 2.5, ty + 2, tz + 1.5), 'right'),
        L('Air gap: 3 x 3 ring round the table', (tx - 0.5, ty, tz + 1.5), 'left'),
        L('Entrance gap (1 wide)', (GAP[0] + 0.5, ty, GAP[1] + 0.5), 'left'),
        L('Amethyst block + cluster (ring corner)', (tx + 2.5, ty + 1, tz + 2.5), 'right'),
        L('Lectern', (tx + 0.5, ty + 1, tz + 4.5), 'right'),
        L('Ladder in a 1 x 1 floor opening', (LADDER[0] + 0.5, ty + 1, LADDER[1] + 0.5), 'right'),
        L('Chests', (X0 + 2.5, ty + 1, tz + 4.5), 'left'),
        L('Purple glass windows (3 wide)', (X0 + 0.5, ty + 2, ZM + 0.5), 'left'),
        L('Purple glass on the chamfers', (X1 - 0.5, ty + 2, Z0 + 2.5), 'right'),
    ]


def elev_labels(info):
    labs = []
    names = ('Ground floor (hall)', 'First floor (store)', 'Second floor (enchanting)')
    for k, name in enumerate(names):
        labs.append(L(f'{name}: floor y {floor_y(k)}-{floor_y(k) + 1}, walk y {walk_y(k)}',
                      (X1 + 0.5, walk_y(k) + 1.5, Z0), 'right'))
    labs.append(L(f'Bell stage: floor y {BELL_FLOOR}-{BELL_FLOOR + 1}, walk y {BY}',
                  (X1 + 0.5, BY + 1.5, Z0), 'right'))
    labs.append(L(f'Spire: y {TOP + 1}-{info["spire_top"]}', (XM - 1.5, TOP + 8, Z0),
                  'left'))
    labs.append(L(f'Storey = {FLOOR_T} floor + {HEADROOM} headroom = {STOREY}',
                  (X0 + 0.5, floor_y(1) + 1, Z0), 'left'))
    labs.append(L(f'Tower {TOWER} x {TOWER}, chamfer {CHAMFER}',
                  (X0 + 0.5, walk_y(0) + 0.5, Z0 + 4), 'left'))
    return labs


# ---------------------------------------------------------------- notes
GROUPS = [
    ('Stone bricks (stone / cracked / mossy)', ('stone_bricks', 'cracked_stone_bricks',
                                                'mossy_stone_bricks')),
    ('Polished diorite (+ stairs, slab)', (DIO, DIO_STAIRS, DIO_SLAB)),
    ('Diorite wall', ('diorite_wall',)),
    ('Cobblestone', ('cobblestone',)),
    ('Deepslate tiles (spire)', ('deepslate_tiles', 'deepslate_tile_stairs')),
    ('Purple stained glass panes', (PPANE,)),
    ('Purple stained glass blocks', (PGLASS,)),
    ('Amethyst blocks', (AMETHYST,)),
    ('Amethyst clusters', (CLUSTER,)),
    ('Smooth stone (floor checker, path)', ('smooth_stone',)),
    ('Stone-brick stairs (front steps)', ('stone_brick_stairs',)),
    ('Bookshelves', ('bookshelf',)),
    ('Enchanting table', ('enchanting_table',)),
    ('Lectern', ('lectern',)),
    ('Ladders', ('ladder',)),
    ('Bell', ('bell',)),
    ('Spruce log (bell beam)', ('spruce_log',)),
    ('Dark oak door', ('dark_oak_door',)),
    ('Chests', ('chest',)),
    ('Barrels', ('barrel',)),
    ('Lanterns', ('lantern',)),
    ('Candles', ('candle',)),
    ('Red banner', ('red_banner',)),
    ('Gravel (yard)', ('gravel',)),
]


def notes(w, info):
    c = K.count(w)
    rows, seen = [], set()
    for name, names in GROUPS:
        n = sum(c[x] for x in names)
        seen |= set(names)
        if n:
            rows.append((name, n, ', '.join(f'{x} {c[x]}' for x in names if c[x])))
    other = {k: v for k, v in c.items() if k not in seen}
    assert not other, f'blocks missing from the bill groups: {other}'
    total = sum(c.values())
    tx, ty, tz = TABLE
    md = f"""# Enchanting bell tower

Scene: `enchant_tower.py` (builder in the same file). A large octagonal bell
tower for the modular castle whose top storey is a full enchanting room.
Based on the chapel bell tower in `kit.py`, with this tower's accent set:
**polished diorite** used heavily, **purple stained glass** windows and
**amethyst** accents. Every size is a proposal (ESTIMATE) unless marked USER.

## Dimensions

| Item | Value | Source |
|---|---|---|
| Module plot | {CELL} x {CELL} | USER |
| Floors | {FLOOR_T} blocks thick | USER |
| Storey, floor to floor | {STOREY} = {FLOOR_T} floor + {HEADROOM} rows headroom | USER (6); the split is an interpretation |
| Tower, outer | {TOWER} x {TOWER} octagon, chamfer {CHAMFER}, walls {WALL} thick | ESTIMATE |
| Interior | {TOWER - 2} x {TOWER - 2} less the chamfers | from the above |
| Tower in the plot | x {X0}-{X1}, z {Z0}-{Z1} (2-block yard in front, 1 behind) | ESTIMATE |
| Plinth / yard | {CELL} x {CELL} cobblestone, 2 rows, diorite coping, gravel yard | ESTIMATE |
| Enchanting-room windows | {ENCH_WIN_W} x {ENCH_WIN_H} purple panes on the 4 flat faces | ESTIMATE |
| Lower windows | 1 x {LOW_WIN_H} purple panes | ESTIMATE |
| Bell stage | {BELL_STAGE} rows, arches {ARCH_W} wide x {ARCH_H} tall on 4 faces | ESTIMATE |
| Spire | octagonal, eaves overhang 1, {len(SPIRE_STAGES)} stages, y {TOP + 1}-{info['spire_top']} | ESTIMATE |
| Overall height | {info['spire_top'] + 1} blocks above the plinth bottom (y {GROUND}) | from the above |
| Bookshelves | {SHELVES}, 2 blocks from the table | USER / game rule |

## Storeys (y = block rows; the plinth bottom row is y {GROUND})

| Storey | Floor rows | Walk level | Headroom | Contents |
|---|---|---|---|---|
| {STOREYS[0]} | {floor_y(0)}-{floor_y(0) + 1} | {walk_y(0)} | {walk_y(0)}-{walk_y(0) + HEADROOM - 1} | door, barrels, chest, banner, lantern |
| {STOREYS[1]} | {floor_y(1)}-{floor_y(1) + 1} | {walk_y(1)} | {walk_y(1)}-{walk_y(1) + HEADROOM - 1} | chests and barrels, lantern |
| {STOREYS[2]} | {floor_y(2)}-{floor_y(2) + 1} | {walk_y(2)} | {walk_y(2)}-{walk_y(2) + HEADROOM - 1} | enchanting table, 15 shelves, lectern, 2 chests, 5 lanterns |
| Bell stage | {BELL_FLOOR}-{BELL_FLOOR + 1} | {BY} | {BY}-{TOP - 1} | open arches, bell under a spruce beam |
| Spire | | | | eaves y {TOP + 1}, stages from y {info['spire_base']}, finial to y {info['spire_top']} |

Route: one ladder column at x {LADDER[0]}, z {LADDER[1]} against the back
wall, from the ground floor (y {walk_y(0)}) to the bell stage (y {BY}),
through a 1 x 1 opening in every 2-thick floor.

## Enchanting room

- Enchanting table at x {tx}, y {ty}, z {tz} (the tower's centre).
- {SHELVES} bookshelves on the ring 2 blocks from the table, **no corner
  positions** (so the layout is valid however the corners are treated):
  - 11 at table level: all 12 side cells of the 5 x 5 ring except the front
    middle, which is the 1-wide entrance gap;
  - 4 one block up, on the outer cells of the left and right sides
    (x {tx - 2} and x {tx + 2}, z {tz - 1} and z {tz + 1}).
- The 3 x 3 ring round the table is air at table level and one above; the
  entrance gap is air at both levels. `check_enchanting()` asserts all of
  this and counts {info['shelves']} valid shelves every time the scene runs.
- Ring corners hold amethyst blocks with amethyst clusters (decoration, not
  shelves); candles sit on the middle shelves; the floor under the 3 x 3 air
  ring is amethyst inlay.
- Lectern behind the ring, chests on the left wall, lanterns hang from the
  ceiling (row {EY + HEADROOM - 1}), above the air ring, never inside it.

## Accents

- Polished diorite: base course row over a cobblestone row, quoins on all 8
  octagon vertices (full height), a string course at every floor, window
  sills / heads / jambs, door jambs, bell-stage arch surrounds and top
  course, corbel cornice under the spire, lucarne sills, finial, plinth
  coping, floor checker inside.
- Purple stained glass: panes in every window, glass blocks on the chamfer
  faces and the spire lucarnes.
- Amethyst: enchanting-room sills, keystones over the door, the 3 x 3
  windows and the bell arches, clusters on the sills, finial, the floor
  inlay and ring corners inside.

## Block bill (whole module, terrain excluded)

| Block | Count | Detail |
|---|---|---|
""" + '\n'.join(f'| {a} | {n:,} | {d} |' for a, n, d in rows) + f"""
| **Total** | **{total:,}** | |

The spire is modelled solid; built as a 1-block shell it needs far fewer
deepslate tiles. Diorite walls are the two lantern posts at the door.

Library blocks added for this module: diorite, diorite wall, amethyst block,
amethyst cluster, purple stained glass (+ pane), bookshelf, enchanting
table, lectern, ladder, bell, chest.
"""
    with open(os.path.join(HERE, 'enchant_tower_notes.md'), 'w') as f:
        f.write(md)
    print('wrote enchant_tower_notes.md')


def main():
    w, info = build()
    render(w, iso('front-left'), f'{OUT}/enchant_tower_iso.png', labels=iso_labels(info),
           title='Enchanting bell tower: diorite, purple glass, amethyst')
    render(w, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH),
           f'{OUT}/enchant_tower_cutaway.png',
           labels=cut_labels(info), clip={'z': (ZM, None), 'y': (None, TOP)}, scale=CUT_SCALE,
           title='Enchanting bell tower: cutaway (front half removed)')
    render(w, ortho('top'), f'{OUT}/enchant_tower_enchant_plan.png', labels=plan_labels(),
           clip={'y': (EY - FLOOR_T, EY + 1), 'x': (X0, X1), 'z': (Z0, Z1)},
           title=f'Enchanting room plan (y {EY}-{EY + 1}): 15 bookshelves, all valid',
           note=(f'Table at x {TABLE[0]}, z {TABLE[2]}. Shelves 2 blocks out, no corners: '
                 f'11 at table level (every ring side except the entrance gap) + 4 one '
                 f'block up\n(x {TABLE[0] - 2} and {TABLE[0] + 2}, z {TABLE[2] - 1} and '
                 f'{TABLE[2] + 1}). The 3 x 3 ring round the table and the gap are air at '
                 f'both levels (asserted in code). Front of the tower at the bottom.'))
    render(w, ortho('front'), f'{OUT}/enchant_tower_elevation.png',
           labels=elev_labels(info), ruler=True,
           title='Enchanting bell tower: front elevation and storey heights')
    notes(w, info)


if __name__ == '__main__':
    main()
