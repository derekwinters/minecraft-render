"""Enchanting bell tower, option F = "E revised".

Derek picked option E ("Posts on every storey") and asked (USER): "Let's see E
with more glass, and put the room at the top level not middle."

F keeps E's 12 polished diorite posts (8 octagon vertices + 4 mid-faces) from
the base course to the cornice, with amethyst caps at the top, and changes:
  * MORE GLASS: every bay between the posts is purple glass, full bay width.
    Lower storeys: 3 rows of purple panes (blocks on the chamfers) over a
    1-row sill; only the 2-thick floor band (stone + diorite string course)
    and the sill row stay stone. Enchanting storey: full-height purple glass
    BLOCKS, 5 rows, walk level to ceiling.
  * ENCHANTING ROOM ON TOP: the enchanting room is the topmost storey,
    directly under the spire; there is no bell stage. The bell hangs in an
    open 5 x 5 belfry lantern (4 diorite corner posts, amethyst trim) set on
    the spire, so it is still a bell tower.
  * One storey added (a library) so the body keeps E's height (y 0-25) with
    the bell stage gone.
All F-specific sizes are PROPOSALS (ESTIMATE) unless marked USER.

Run: python -m blockrender scenes/modular-castle/enchant_tower_f.py
Writes out/enchant_tower_optF_iso.png, _closeup.png, _cutaway.png,
_elevation.png, out/enchant_tower_E_vs_F.png and the option F section of
scenes/modular-castle/enchant_tower_options.md.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enchant_tower as ET                               # noqa: E402
from enchant_tower import (K, X0, X1, Z0, Z1, XM, ZM, CHAMFER, CELL, GROUND,  # noqa: E402
                           FLOOR_T, STOREY, HEADROOM, EDGE, INNER, CELLS, POSTS,
                           POST_SET, LADDER, DIO, DIO_STAIRS, AMETHYST, CLUSTER,
                           PGLASS, PPANE, floor_y, walk_y, outward, pane_axis)
from blockrender import World, L, iso, ortho, render     # noqa: E402
from blockrender.render import BG, INK, font             # noqa: E402
from blockrender.world import chamfered, ring            # noqa: E402

OUT = 'out'
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- dimensions
# Shared with A-E (enchant_tower.py): plot 16 x 16 (USER), floors 2 thick
# (USER), storey 6 = 2 floor + 4 headroom (USER 6; split ESTIMATE), tower
# 13 x 13 octagon, chamfer 3 (ESTIMATE).
STOREYS = ('Ground floor: entrance hall',
           'First floor: store room',
           'Second floor: library',                 # added in F (ESTIMATE)
           'Top floor: enchanting room')            # top storey (USER: "room at the top")
ENCH = len(STOREYS) - 1         # index of the enchanting storey (3)
TOP_HEADROOM = 5                # enchanting-room headroom rows (ESTIMATE: one more than 4)
CEILING_T = 1                   # ceiling / top-course row over the enchanting room (ESTIMATE)
LOW_GLASS_H = 3                 # glass rows per lower-storey bay, over a 1-row sill (ESTIMATE)
SILL_H = HEADROOM - LOW_GLASS_H  # 1 (from the above)
SPIRE_STAGES = ET.SPIRE_STAGES[:4]   # spire stages below the belfry (E's first 4, ESTIMATE)
LANTERN_W = 5                   # belfry lantern, square, outer width (ESTIMATE)
LANTERN_OPEN = 4                # open rows between the lantern posts (ESTIMATE)
LANTERN_ROOF = ((3, 2, 1), (4, 1, 1), (5, 1, 2))   # (inset k, chamfer, rows) (ESTIMATE)
ISO_YAW = 24                    # F iso / close-up yaw: off the diagonal so the bell is not
                                # hidden behind the lantern's front corner post (render setting)
ELEV_SCALE = 24                 # elevation px per block (render setting)
CUT_SCALE = 34                  # cutaway px per block (render setting)
CLOSE_Y0 = floor_y(ENCH)        # close-up keeps the rows from here up (render setting)
# E vs F sheet (render settings)
PAIR_SCALE = 21
PAIR_MARGIN = 50
PAIR_GAP = 60
PAIR_HEAD = 200

# derived levels
EY = walk_y(ENCH)                         # enchanting walk level = table y (20)
CEIL = EY + TOP_HEADROOM                  # ceiling / top-course row (25)
TOP = CEIL + CEILING_T - 1                # top row of the tower walls (25)
TABLE = (XM, EY, ZM)
GAP = (XM, ZM - ET.SHELF_RING)
CAP_ROW = TOP                             # amethyst caps, 1 block proud, cornice row
LANTERN_X = (XM - LANTERN_W // 2, XM + LANTERN_W // 2)
LANTERN_Z = (ZM - LANTERN_W // 2, ZM + LANTERN_W // 2)


def _glass(w, c, y, pane):
    ax = pane_axis(c)
    if pane and ax:
        w.put(c[0], y, c[1], PPANE, axis=ax)
    else:
        w.put(c[0], y, c[1], PGLASS)          # chamfer cells: glass block


DOOR_BAY = {(XM - 1, Z0), (XM, Z0), (XM + 1, Z0)}


def exterior(w):
    # base course: cobblestone row (it is the ground-floor sill), diorite row
    for x, z in EDGE:
        w.put(x, GROUND + 2, z, K.BASE)
        w.put(x, GROUND + 3, z, DIO)
    # floor bands: stone row + diorite string course at every upper floor
    for k in range(1, ENCH + 1):
        for x, z in EDGE:
            w.put(x, floor_y(k) + 1, z, DIO)
    for x, z in EDGE:                         # top course
        w.put(x, TOP, z, DIO)
    # glass bays (lower storeys): 3 rows of panes over the 1-row sill
    for k in range(ENCH):
        y0 = walk_y(k) + SILL_H
        for c in EDGE:
            if c in POST_SET or (k == 0 and c in DOOR_BAY):
                continue
            for y in range(y0, y0 + LOW_GLASS_H):
                _glass(w, c, y, pane=True)
    # enchanting storey: full-height purple glass BLOCKS, walk level to ceiling
    for c in EDGE:
        if c not in POST_SET:
            for y in range(EY, CEIL):
                _glass(w, c, y, pane=False)
    # 12 posts, base course to the top course
    for c in POSTS:
        ET._post_column(w, c, GROUND + 3, TOP)
    # door (as A-E): diorite jambs, amethyst keystone, lantern posts
    g = walk_y(0)
    w.clear(XM, g, Z0, XM, g + 1, Z0)
    w.door(XM, g, Z0, K.DOOR, facing='-z')
    for y in range(g, g + 3):
        w.put(XM - 1, y, Z0, DIO)
        w.put(XM + 1, y, Z0, DIO)
    w.put(XM, ET.DOOR_HEAD, Z0, AMETHYST)
    for sx in (-2, 2):
        w.put(XM + sx, g + 2, Z0 - 1, 'lantern')
        w.put(XM + sx, g + 1, Z0 - 1, 'diorite_wall')
        w.put(XM + sx, g, Z0 - 1, 'diorite_wall')
    # amethyst caps, one block proud of each post in the cornice row (as E)
    for c in POSTS:
        ox, oz = outward(c)
        w.put(c[0] + ox, CAP_ROW, c[1] + oz, AMETHYST)
    # cornice: diorite corbels one block out under the spire eaves
    for x, z in EDGE:
        for dx, dz, f in ((0, -1, '+z'), (0, 1, '-z'), (-1, 0, '+x'), (1, 0, '-x')):
            q = (x + dx, z + dz)
            if q not in CELLS and w.get(q[0], TOP, q[1]) is None:
                w.put(q[0], TOP, q[1], DIO_STAIRS, facing=f, half='top')


def stages(w, y, stage_list, last_edge_stairs=True):
    """Octagonal deepslate stages (inset k, chamfer, rows) from row y; the edge of
    each stage's last row is stairs rising to the centre. Returns the next row."""
    for k, c, rows in stage_list:
        x0, x1, z0, z1 = X0 + k, X1 - k, Z0 + k, Z1 - k
        fp = chamfered(x0, x1, z0, z1, c)
        edge = set(ring(fp))
        for r in range(rows):
            for x, z in fp:
                if r == rows - 1 and (x, z) in edge and len(fp) > 5 and last_edge_stairs:
                    dx, dz = XM - x, ZM - z
                    f = ('+x' if dx > 0 else '-x') if abs(dx) > abs(dz) else \
                        ('+z' if dz > 0 else '-z')
                    w.put(x, y, z, K.ROOF, facing=f)
                else:
                    w.put(x, y, z, K.SLATE)
            y += 1
    return y


def spire(w):
    """Spire, belfry lantern with the bell, lantern roof and finial."""
    y = TOP + 1
    for x, z in chamfered(X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, CHAMFER + 1):   # eaves
        w.put(x, y, z, K.SLATE)
    spire_base = y + 1
    y = stages(w, spire_base, SPIRE_STAGES)
    # purple lucarnes on the first stage (as A-E)
    k0 = SPIRE_STAGES[1][0]
    ly = spire_base + SPIRE_STAGES[0][2]
    for x, z in ((XM, Z0 + k0), (XM, Z1 - k0), (X0 + k0, ZM), (X1 - k0, ZM)):
        w.put(x, ly + 1, z, PGLASS)
        w.put(x, ly, z, DIO)
    # ---- belfry lantern: 5 x 5 diorite platform, 4 corner posts, open bays
    lx0, lx1 = LANTERN_X
    lz0, lz1 = LANTERN_Z
    base = y
    corners = {(lx0, lz0), (lx0, lz1), (lx1, lz0), (lx1, lz1)}
    for x in range(lx0, lx1 + 1):
        for z in range(lz0, lz1 + 1):
            edge = x in (lx0, lx1) or z in (lz0, lz1)
            w.put(x, base, z, DIO if edge else K.SLATE)
    for x, z in corners:
        w.fill(x, base + 1, z, x, base + LANTERN_OPEN, z, DIO)
    head = base + LANTERN_OPEN + 1
    for x in range(lx0, lx1 + 1):            # head ring: diorite lintels, amethyst trim
        for z in range(lz0, lz1 + 1):
            edge = x in (lx0, lx1) or z in (lz0, lz1)
            if not edge:
                w.put(x, head, z, 'spruce_log' if z == ZM else K.SLATE)   # bell beam
            elif (x, z) in corners or x == XM or z == ZM:
                w.put(x, head, z, AMETHYST)  # post caps + mid-side keystones
            else:
                w.put(x, head, z, DIO)
    w.put(XM, head - 1, ZM, 'spruce_fence')  # 2-block hanger from the beam
    w.put(XM, head - 2, ZM, 'spruce_fence')
    w.put(XM, head - 3, ZM, 'bell')          # bell hangs low in the open bays (visible)
    # amethyst sill trim: one stair-free amethyst block centred on each side
    for x, z in ((XM, lz0), (XM, lz1), (lx0, ZM), (lx1, ZM)):
        w.put(x, base, z, AMETHYST)
    # lantern roof and finial
    y = stages(w, head + 1, LANTERN_ROOF)
    w.put(XM, y, ZM, DIO)
    w.put(XM, y + 1, ZM, AMETHYST)
    w.put(XM, y + 2, ZM, CLUSTER)
    return dict(spire_base=spire_base, spire_top=y + 2, lucarne=ly, lantern=base,
                lantern_head=head, bell=head - 3)


def lower_rooms(w):
    """F's furniture on the three lower storeys."""
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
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
    # library: a 2-high bookcase along the back wall, lectern, chest, lantern
    for x in range(XM - 3, XM + 2):
        w.put(x, g2, Z1 - 1, 'bookshelf')
        w.put(x, g2 + 1, Z1 - 1, 'bookshelf')
    w.put(XM, g2, ZM, 'lectern')
    w.put(X0 + 2, g2, ZM, 'chest', facing='+x')
    w.put(XM, g2 + HEADROOM - 1, ZM, 'lantern', hanging=True)


def build(roof=None, facade=None, rooms=None):
    """Option F. roof(w) -> view info replaces the belfry-lantern spire (option G
    passes option E's roof, enchant_tower_g.py). facade(w) replaces F's
    exterior() and rooms(w) replaces the furniture of the three lower storeys
    (option H, enchant_tower_h.py)."""
    w = World()
    # terrain, plinth, steps, path (as A-E)
    for x in range(-3, CELL + 3):
        for z in range(-4, CELL + 3):
            w.put(x, GROUND - 1, z, 'grass_block')
    for x in range(CELL):
        for z in range(CELL):
            edge = x in (0, CELL - 1) or z in (0, CELL - 1)
            w.put(x, GROUND, z, K.BASE)
            w.put(x, GROUND + 1, z, DIO if edge else 'gravel')
    for x in range(XM - 1, XM + 2):
        w.put(x, GROUND, -1, K.BASE)
        w.put(x, GROUND + 1, -1, K.TRIM_STAIRS, facing='+z')
        w.put(x, GROUND, -2, K.TRIM_STAIRS, facing='+z')
        for z in range(0, Z0):
            w.put(x, GROUND + 1, z, 'smooth_stone')
    # shell, 2-thick floors, ceiling
    for x, z in EDGE:
        w.fill(x, GROUND, z, x, TOP, z, K.BODY)
    for k in range(ENCH + 1):
        y0 = floor_y(k)
        for x, z in INNER:
            w.put(x, y0, z, K.BODY)
            w.put(x, y0 + 1, z, DIO if (x + z) % 2 else 'smooth_stone')
    for x, z in INNER:                           # enchanting-room ceiling
        w.put(x, CEIL, z, 'dark_oak_planks')
    tx, ty, tz = TABLE
    for dx in (-1, 0, 1):                        # amethyst inlay under the air ring
        for dz in (-1, 0, 1):
            w.put(tx + dx, ty - 1, tz + dz, AMETHYST if (dx, dz) != (0, 0) else DIO)
    # ladder: ground floor up through every 2-thick floor into the enchanting room
    lx, lz = LADDER
    for y in range(walk_y(0), EY + 1):
        w.put(lx, y, lz, 'ladder', wall='+z')

    (facade or exterior)(w)

    # ---- enchanting room
    w.put(tx, ty, tz, 'enchanting_table')
    for p in ET.shelf_layout(TABLE):
        w.put(*p, 'bookshelf')
    for sx in (-2, 2):
        for sz in (-2, 2):
            if (tx + sx, tz + sz) == GAP:
                continue
            w.put(tx + sx, ty, tz + sz, AMETHYST)
            w.put(tx + sx, ty + 1, tz + sz, CLUSTER)
    for sx in (-2, 2):
        w.put(tx + sx, ty + 1, tz, 'candle')
    w.put(tx, ty + 1, tz + 2, 'candle')
    w.put(tx, ty, tz + 4, 'lectern')
    w.put(X0 + 2, ty, tz + 4, 'chest', facing='+x')
    w.put(X0 + 2, ty, tz - 3, 'chest', facing='+x')
    for x, z in ((tx - 3, tz - 3), (tx + 3, tz - 3), (tx - 3, tz + 3), (tx + 3, tz + 3),
                 (tx, tz)):
        w.put(x, CEIL - 1, z, 'lantern', hanging=True)

    (rooms or lower_rooms)(w)

    info = spire(w) if roof is None else roof(w)
    K.weather(w)
    info['shelves'] = ET.check_enchanting(w, TABLE)
    info['option'] = 'F'
    return w, info


# ---------------------------------------------------------------- labels
VX = X0 + CHAMFER                     # front-left vertex post, x


def iso_labels(info, close=False):
    lt, hd = info['lantern'], info['lantern_head']
    labs = [
        L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right'),
        L('Belfry lantern: 4 diorite posts, open bays', (LANTERN_X[0] + 0.5, lt + 2,
                                                        LANTERN_Z[0]), 'left'),
        L('Bell hanging inside the lantern', (XM + 0.5, info['bell'] + 0.5, ZM + 0.5),
          'right'),
        L('Amethyst caps + keystones on the lantern head', (LANTERN_X[1] + 0.5, hd + 0.5,
                                                            LANTERN_Z[0]), 'right'),
        L('Octagonal deepslate-tile spire', (XM - 2.5, info['spire_base'] + 6, Z0 + 3),
          'left'),
        L('Purple glass lucarnes', (XM + 0.5, info['lucarne'] + 1.5, Z0 + 1), 'right'),
        L('Amethyst post caps (top only)', (VX + 0.5, CAP_ROW + 0.5, Z0 - 1), 'left'),
        L('Enchanting room (top): full-height glass blocks', (XM + 2, EY + 2.5, Z0),
          'right'),
        L('Polished diorite post (vertex)', (VX + 0.5, EY + 3, Z0), 'left'),
        L('Mid-face post', (XM + 0.5, EY + 4, Z0), 'right'),
        L('Purple glass blocks on the chamfer bays', (X0 + 2.5, EY + 1.5, Z0 + 1), 'left'),
    ]
    if close:
        labs.append(L('Floor band: stone + diorite string course',
                      (X0, floor_y(ENCH) + 1.5, Z0 + CHAMFER + 1.5), 'left'))
        return labs
    labs += [
        L('Lower bays: 3 rows of purple panes, full width', (XM + 2, walk_y(2) + 2, Z0),
          'right'),
        L('Floor band: stone + diorite string course',
          (X0, floor_y(2) + 1.5, Z0 + CHAMFER + 1.5), 'left'),
        L('Diorite posts from the base course up', (X0, walk_y(1) + 1, ZM + 0.5), 'left'),
        L('Door: diorite jambs, amethyst keystone', (XM + 0.5, walk_y(0) + 1, Z0), 'right'),
        L('Cobblestone base course = ground-floor sill', (X0, GROUND + 2.5, Z0 + 4.5),
          'left'),
        L('Cobblestone plinth (16 x 16)', (CELL - 1, GROUND + 1.5, 2), 'right'),
    ]
    return labs


def cut_labels(info):
    tx, ty, tz = TABLE
    return [
        L('Dark oak ceiling under the spire', (X0 + 2, CEIL, ZM + 1), 'left'),
        L(f'{STOREYS[3]} ({TOP_HEADROOM} rows headroom)', (X0 + 1.5, EY + 3.5, ZM + 1),
          'left'),
        L('Purple glass blocks, full height', (XM + 2, EY + 3, Z1), 'right'),
        L('Enchanting table', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bookshelf ring: 15 in all (back half shown)', (tx - 1.5, ty + 2, tz + 1.5),
          'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(3) + 1, ZM), 'left'),
        L(STOREYS[2] + ' (bookcase)', (XM - 1.5, walk_y(2) + 1, Z1 - 1), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(2) + 1, ZM), 'left'),
        L(STOREYS[1], (X0 + 2.5, walk_y(1) + 1.5, ZM + 1), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(1) + 1, ZM), 'left'),
        L(STOREYS[0], (X0 + 3, walk_y(0) + 2, ZM + 2), 'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        L('Ladder: ground floor to the enchanting room', (LADDER[0] + 0.5, walk_y(2) + 2,
                                                          LADDER[1] + 0.9), 'right'),
        L('3 rows of purple panes per lower storey', (XM + 2, walk_y(1) + 1.5, Z1), 'right'),
    ]


def elev_labels(info):
    labs = []
    for k, name in enumerate(STOREYS):
        h = TOP_HEADROOM if k == ENCH else HEADROOM
        labs.append(L(f'{name}: floor y {floor_y(k)}-{floor_y(k) + 1}, walk y {walk_y(k)}, '
                      f'{h} rows headroom', (X1 + 0.5, walk_y(k) + 1.5, Z0), 'right'))
    labs.append(L(f'Ceiling + top course: y {CEIL}', (X1 + 0.5, CEIL + 0.5, Z0), 'right'))
    labs.append(L(f'Belfry lantern: y {info["lantern"]}-{info["lantern_head"]}, bell y '
                  f'{info["bell"]}', (LANTERN_X[1] + 0.5, info['lantern'] + 2, Z0), 'right'))
    labs.append(L(f'Spire: y {TOP + 1}-{info["spire_top"]}', (XM - 2.5, TOP + 6, Z0),
                  'left'))
    labs.append(L(f'Storey = {FLOOR_T} floor + {HEADROOM} headroom = {STOREY}',
                  (X0 + 0.5, floor_y(1) + 1, Z0), 'left'))
    labs.append(L(f'Top storey = {FLOOR_T} floor + {TOP_HEADROOM} headroom + '
                  f'{CEILING_T} ceiling', (X0 + 0.5, floor_y(ENCH) + 1, Z0), 'left'))
    labs.append(L(f'Tower {ET.TOWER} x {ET.TOWER}, chamfer {CHAMFER}',
                  (X0 + 0.5, walk_y(0) + 0.5, Z0 + 4), 'left'))
    return labs


# ---------------------------------------------------------------- counts / notes
DIORITE = (DIO, DIO_STAIRS, ET.DIO_SLAB, 'diorite_wall')


def counts(w):
    c = K.count(w)
    return dict(diorite=sum(c[n] for n in DIORITE), pane=c[PPANE], block=c[PGLASS],
                glass=c[PPANE] + c[PGLASS], amethyst=c[AMETHYST], cluster=c[CLUSTER],
                bookshelf=c['bookshelf'], total=sum(c.values()), c=c)


E_HEIGHT = ET.TOP + 2 + sum(r for _, _, r in ET.SPIRE_STAGES) + 3 - GROUND   # E, rows
MD_MARKER = '<!-- option F (generated by enchant_tower_f.py) -->'


def md_section(w=None, info=None, e_counts=None):
    if w is None:
        w, info = build()
    c = counts(w)
    if e_counts is None:
        e_counts = counts(ET.build('E')[0])
    e = e_counts
    tx, ty, tz = TABLE
    rows = [(f'{STOREYS[k]}', f'{floor_y(k)}-{floor_y(k) + 1}', walk_y(k),
             f'{walk_y(k)}-{walk_y(k) + (TOP_HEADROOM if k == ENCH else HEADROOM) - 1}')
            for k in range(len(STOREYS))]
    contents = ('door, barrels, chest, banner, lantern', 'chests and barrels, lantern',
                'bookcase (10 shelves) on the back wall, lectern, chest, lantern',
                'enchanting table, 15 shelves, lectern, 2 chests, 5 lanterns')
    st = '\n'.join(f'| {a} | {b} | {cw} | {d} | {e_} |'
                   for (a, b, cw, d), e_ in zip(rows, contents))
    return f"""{MD_MARKER}
## Option F: E revised (more glass, enchanting room on top)

Derek picked E and asked (USER): "Let's see E with more glass, and put the room
at the top level not middle." Scene: `enchant_tower_f.py` (`enchant_tower.build('F')`
delegates to it). Renders: `enchant_tower_optF_iso.png`,
`enchant_tower_optF_closeup.png`, `enchant_tower_optF_cutaway.png`,
`enchant_tower_optF_elevation.png`, `enchant_tower_E_vs_F.png`.

What changes from E:

- **More glass.** E's 12 diorite posts still run from the base course to the
  cornice, but every bay between them is now purple glass across its full
  width. Lower storeys: {LOW_GLASS_H} rows of purple **panes** over a {SILL_H}-row stone
  sill (glass **blocks** on the chamfer cells, where panes cannot sit
  diagonally); only the 2-thick floor band (stone row + diorite string course)
  and the sill stay solid. On the ground floor the cobblestone base course is
  the sill and the glass replaces the diorite base row inside the bays. The
  door bay (door + diorite jambs + amethyst keystone) is unchanged.
- **Enchanting room at the top.** It is the topmost storey, directly under the
  spire, with full-height purple glass **blocks** in every bay ({TOP_HEADROOM} rows, walk
  level to ceiling) and amethyst caps on the 12 posts in the cornice row.
- **No bell stage.** The bell hangs in an open {LANTERN_W} x {LANTERN_W} belfry lantern on the
  spire: diorite platform, 4 diorite corner posts, {LANTERN_OPEN}-row open bays on all
  sides, a head ring with amethyst caps on the posts and amethyst keystones
  mid-side, amethyst sill blocks mid-side, a spruce bell beam with the bell on a spruce-fence hanger, then a small
  deepslate roof and the amethyst finial.
- **One storey added** (second floor: library) so the body keeps E's height
  (walls y {GROUND}-{TOP}) now that the bell stage is gone; without it the tower would
  be 6 blocks shorter and stubby under the spire.

### Dimensions

| Item | Value | Source |
|---|---|---|
| Module plot | {CELL} x {CELL} (tower and plinth stay on it) | USER |
| Floors | {FLOOR_T} blocks thick | USER |
| Lower storeys, floor to floor | {STOREY} = {FLOOR_T} floor + {HEADROOM} headroom | USER (6); split ESTIMATE |
| Enchanting storey | {FLOOR_T} floor + {TOP_HEADROOM} headroom + {CEILING_T} ceiling / top course = {FLOOR_T + TOP_HEADROOM + CEILING_T} | ESTIMATE (headroom raised from 4 to 5) |
| Storeys | {len(STOREYS)} (one more than E) | ESTIMATE |
| Tower | {ET.TOWER} x {ET.TOWER} octagon, chamfer {CHAMFER}, x {X0}-{X1}, z {Z0}-{Z1} | ESTIMATE (as A-E) |
| Posts | 12: 8 octagon vertices + 4 mid-faces, base course to cornice | USER (E) |
| Lower glass | {LOW_GLASS_H} rows x full bay width, over a {SILL_H}-row sill | USER ("more glass"); rows ESTIMATE |
| Enchanting glass | {TOP_HEADROOM} rows, glass blocks | USER ("more glass"); blocks ESTIMATE |
| Spire | eaves y {TOP + 1}, {len(SPIRE_STAGES)} stages y {info['spire_base']}-{info['lantern'] - 1} | ESTIMATE (E's first 4 stages) |
| Belfry lantern | {LANTERN_W} x {LANTERN_W}, platform y {info['lantern']}, open y {info['lantern'] + 1}-{info['lantern'] + LANTERN_OPEN}, head y {info['lantern_head']} | ESTIMATE |
| Lantern roof + finial | y {info['lantern_head'] + 1}-{info['spire_top']} | ESTIMATE |
| Overall height | {info['spire_top'] + 1} blocks (y {GROUND}-{info['spire_top']}); E is {E_HEIGHT} | from the above |
| Bookshelves | {ET.SHELVES}, 2 blocks from the table | USER / game rule |

### Storeys (y = block rows; plinth bottom row y {GROUND})

| Storey | Floor rows | Walk level | Headroom rows | Contents |
|---|---|---|---|---|
{st}
| Ceiling / top course | {CEIL} | | | dark oak ceiling inside, diorite top course + amethyst caps outside |
| Spire + belfry | | | | eaves y {TOP + 1}, lantern y {info['lantern']}-{info['lantern_head']} (bell y {info['bell']}), finial to y {info['spire_top']} |

Route: the ladder at x {LADDER[0]}, z {LADDER[1]} (against the back vertex post) runs
from the ground floor (y {walk_y(0)}) through a 1 x 1 opening in each 2-thick floor up
into the enchanting room (top rung y {EY}). It does **not** reach the belfry: the
spire is modelled solid and the lantern is reached from outside (or by a
hatch/ladder inside a hollow spire if built that way).

### Enchanting room (top floor)

- Enchanting table at x {tx}, y {ty}, z {tz} (tower centre), walk level y {EY}.
- 15 bookshelves on the ring 2 blocks from the table, no corners: 11 at table
  level (every ring side except the front middle, the 1-wide entrance gap at
  x {GAP[0]}, z {GAP[1]}) + 4 one block up at x {tx - 2} and {tx + 2}, z {tz - 1} and {tz + 1} (y {ty + 1}).
- The 3 x 3 ring round the table and the gap are air at y {ty} and {ty + 1};
  `check_enchanting()` counts **{info['shelves']} valid shelves** (asserted on every build).
- Ring corners: amethyst block + cluster; candles on the side shelves; amethyst
  floor inlay; lectern behind the ring; 2 chests; 5 lanterns hanging from the
  dark oak ceiling (y {CEIL - 1}).

### Key block counts (whole module, terrain excluded)

| Block | F | E | F - E |
|---|---|---|---|
| Polished diorite (+ stairs, wall) | {c['diorite']} | {e['diorite']} | {c['diorite'] - e['diorite']:+d} |
| Purple glass (panes + blocks) | {c['glass']} ({c['pane']} + {c['block']}) | {e['glass']} ({e['pane']} + {e['block']}) | {c['glass'] - e['glass']:+d} |
| Amethyst blocks | {c['amethyst']} | {e['amethyst']} | {c['amethyst'] - e['amethyst']:+d} |
| Amethyst clusters | {c['cluster']} | {e['cluster']} | {c['cluster'] - e['cluster']:+d} |
| Bookshelves | {c['bookshelf']} | {e['bookshelf']} | {c['bookshelf'] - e['bookshelf']:+d} |
| **Total blocks** | **{c['total']:,}** | **{e['total']:,}** | {c['total'] - e['total']:+,d} |

The spire is modelled solid; built as a shell it needs far fewer deepslate
tiles. Totals include the plinth, floors, spire and furniture.
"""


def update_md(text, marker=MD_MARKER, name='F'):
    """Replace (or append) the generated section that starts with `marker` in
    enchant_tower_options.md, keeping any later generated option sections."""
    p = os.path.join(HERE, 'enchant_tower_options.md')
    with open(p) as f:
        s = f.read()
    tail = ''
    if marker in s:
        head, rest = s[:s.index(marker)], s[s.index(marker) + len(marker):]
        nxt = rest.find('<!-- option ')
        tail = rest[nxt:] if nxt >= 0 else ''
        s = head
    s = s.rstrip('\n') + '\n\n' + text.rstrip('\n') + '\n'
    if tail:
        s += '\n' + tail
    with open(p, 'w') as f:
        f.write(s)
    print(f'updated enchant_tower_options.md (option {name})')


# ---------------------------------------------------------------- E vs F sheet
def pair_sheet(we, wf, ce, cf, key='F', title=None, heads=None, cam=None, left='E'):
    """Option `left` (default E) vs option `key` (right), same camera;
    heads: [(title, lines)] x 2."""
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for k, w in ((left, we), (key, wf)):
        p = f'{OUT}/_tiles/enchant_pair_{key}_{k}.png'
        render(w, cam or iso('front-left'), p, scale=PAIR_SCALE)
        t = Image.open(p).convert('RGB')
        diff = ImageChops.difference(t, Image.new('RGB', t.size, BG)).getbbox()
        tiles.append(t.crop((0, max(diff[1] - 20, 0), t.width,
                             min(diff[3] + 20, t.height))))
    th = max(t.height for t in tiles)
    tw = max(t.width for t in tiles)
    W = 2 * PAIR_MARGIN + 2 * tw + PAIR_GAP
    H = PAIR_MARGIN + 80 + PAIR_HEAD + th + PAIR_MARGIN
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((PAIR_MARGIN, PAIR_MARGIN), title or 'Enchanting bell tower: option E vs '
           'option F (E revised)', font=font(46), fill=INK)
    heads = heads or [
        (ET.OPTIONS['E']['title'],
         ['Enchanting room in the middle, bell stage on top',
          'Lower storeys: twin 1 x 2 lancets per face',
          f"Diorite {ce['diorite']}  Purple glass {ce['glass']}  Amethyst {ce['amethyst']}"]),
        ('F. E revised: more glass, room on top',
         ['Enchanting room is the top storey, bell in a spire lantern',
          'Lower storeys: 3-row purple glass in every bay',
          f"Diorite {cf['diorite']}  Purple glass {cf['glass']}  Amethyst {cf['amethyst']}"]),
    ]
    for i, (t, (title, sub)) in enumerate(zip(tiles, heads)):
        x = PAIR_MARGIN + i * (tw + PAIR_GAP)
        y = PAIR_MARGIN + 80
        d.rounded_rectangle((x - 8, y - 8, x + tw + 8, H - PAIR_MARGIN + 8), 16, fill=BG,
                            outline=(200, 196, 188), width=2)
        d.text((x + 16, y + 10), title, font=font(36), fill=INK)
        for j, line in enumerate(sub):
            d.text((x + 16, y + 66 + j * 40), line, font=font(28, bold=False), fill=INK)
        im.paste(t, (x + (tw - t.width) // 2, y + PAIR_HEAD + th - t.height))
    path = f'{OUT}/enchant_tower_{left}_vs_{key}.png'
    im.save(path)
    print(f'wrote {path}  {W}x{H}')


def main():
    w, info = build()
    title = 'Enchanting bell tower, option F (E revised)'
    render(w, iso('front-left', yaw=ISO_YAW), f'{OUT}/enchant_tower_optF_iso.png',
           labels=iso_labels(info), title=f'{title}: more glass, enchanting room on top')
    render(w, iso('front-left', yaw=ISO_YAW), f'{OUT}/enchant_tower_optF_closeup.png',
           labels=iso_labels(info, close=True), clip={'y': (CLOSE_Y0, None)},
           title=f'{title}: enchanting room, spire, belfry lantern')
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/enchant_tower_optF_cutaway.png', labels=cut_labels(info),
           clip={'z': (ZM, None), 'y': (None, TOP)}, scale=CUT_SCALE,
           title=f'{title}: cutaway (front half removed)')
    render(w, ortho('front'), f'{OUT}/enchant_tower_optF_elevation.png',
           labels=elev_labels(info), ruler=True, scale=ELEV_SCALE,
           title=f'{title}: front elevation and storey heights')
    we, _ = ET.build('E')
    ce, cf = counts(we), counts(w)
    pair_sheet(we, w, ce, cf)
    update_md(md_section(w, info, ce))
    print(f"F: shelves {info['shelves']}, diorite {cf['diorite']}, glass {cf['glass']} "
          f"({cf['pane']} panes + {cf['block']} blocks), amethyst {cf['amethyst']}, "
          f"clusters {cf['cluster']}, total {cf['total']}")


if __name__ == '__main__':
    main()
