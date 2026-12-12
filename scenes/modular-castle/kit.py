"""Modular castle kit: one small material list, two colourways, five styles.

Shared builders for the vision scene (vision.py). Everything here is a
PROPOSAL; every size is ESTIMATE unless marked USER.

MATERIAL LIST (the whole castle uses only these; terrain and yard dressing
such as hay, barrels, fences and lanterns are extra)

    Body      1. stone_bricks, mixed with cracked_stone_bricks and
                 mossy_stone_bricks (one block family, three textures)
    Base      2. cobblestone               (plinths, base courses, well)
    Trim      3. stone_brick_stairs / _slab / _wall, chiseled_stone_bricks
    Accent A  4. polished_diorite (+ stairs, slab)
    Accent B  5. deepslate_bricks (+ stairs, slab)
    Roof      6. deepslate_tiles (+ stairs)  - every roof, same slate
    Openings  7. glass_pane, iron_bars (portcullis)
              8. dark_oak_door

COLOURWAYS (swap only inside the list; body, trim and roofs never change)

    light: primary accent = polished diorite, secondary = deepslate bricks
    dark:  primary accent = deepslate bricks, secondary = polished diorite

    Two buildings of the same style always get different colourways.

STYLES (each style puts its accents in its own place; that is the rule)

    Tower house (tall / short)  primary on the QUOINS and the CROWN (top two
                                rows of wall and turret heads); secondary on
                                the corbel course under the crown.
    Gatehouse                   primary on the ARCH (voussoirs round both
                                gate faces) and the MACHICOLATION corbels at
                                the top; secondary on the arch springers.
    Great hall                  primary as horizontal BANDS (sill course and
                                eaves course) and the SURROUNDS of the tall
                                windows; no secondary (buttresses stay stone).
    Wall bay                    primary ONLY on the COPING (merlon and crenel
                                tops) and the CAP PIERS' caps.
    Chapel / bell tower         primary on the BASE COURSE (two rows, tower
                                and nave) and the BELL STAGE; secondary on the
                                bell-stage sills.

VERTICAL STANDARD (shared with the interiors thread; see catalog.md)

    Every storey is 6 blocks floor-to-floor: a 2-block floor slab (USER) + 4
    clear rows. Storey k walks at g + 6k. Windows are 2 rows at floor + 1 and
    floor + 2, lintel at floor + 3. Tower houses: tall 4 storeys (24 rows),
    short 3 storeys (18 rows); the top two wall rows are the garret floor.
    Chimney stack over a breast inside the +x wall of both tower houses.

Builders take the module cell origin (cx0, cz0) (cell = 16 x 16, USER) and
the walking level g, and return an info dict:
    {'at': (x, y, z) main label point, 'accents': [(text, point, side), ...]}
MODULES / modules() at the bottom list every builder (farm and pen modules
come from farm_kit.py, which uses this file's materials and standard).
"""
import functools
import os
import random
import sys
import zlib
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import castle_site as S                     # noqa: E402
from blockrender.world import chamfered, ring  # noqa: E402

# ---------------------------------------------------------------- material list
BODY = 'stone_bricks'
BODY_MIX = (('stone_bricks', 0.70), ('cracked_stone_bricks', 0.18),
            ('mossy_stone_bricks', 0.12))   # ESTIMATE: as tower-house rounds 2 and 3
BASE = 'cobblestone'
TRIM_STAIRS = 'stone_brick_stairs'
TRIM_SLAB = 'stone_brick_slab'
TRIM_WALL = 'stone_brick_wall'
FEATURE = 'chiseled_stone_bricks'
ROOF = 'deepslate_tile_stairs'
SLATE = 'deepslate_tiles'
GLASS = 'glass_pane'
BARS = 'iron_bars'
DOOR = 'dark_oak_door'

DIORITE = dict(full='polished_diorite', stairs='polished_diorite_stairs',
               slab='polished_diorite_slab', name='polished diorite', short='diorite')
DEEPSLATE = dict(full='deepslate_bricks', stairs='deepslate_brick_stairs',
                 slab='deepslate_brick_slab', name='deepslate bricks',
                 short='deepslate brick')
PALETTES = {
    'light': dict(key='light', a=DIORITE, b=DEEPSLATE),
    'dark': dict(key='dark', a=DEEPSLATE, b=DIORITE),
}
BANNER = 'red_banner'       # one heraldic colour for the whole castle

MATERIAL_LIST = [
    ('Body', 'stone bricks + cracked + mossy'),
    ('Base', 'cobblestone'),
    ('Trim', 'stone-brick stairs, slabs, walls; chiseled stone bricks'),
    ('Accent A', 'polished diorite (+ stairs, slab)'),
    ('Accent B', 'deepslate bricks (+ stairs, slab)'),
    ('Roof', 'deepslate tiles (+ stairs)'),
    ('Openings', 'glass panes, iron bars, dark oak doors'),
]

# ---------------------------------------------------------------- vertical standard
# Every storey is 6 blocks floor-to-floor: a 2-block floor slab + 4 clear rows.
# Storey k walks at g + STOREY * k; its slab blocks are at g + 6k - 2 and g + 6k - 1.
SLAB = 2                    # USER: floors are 2 blocks thick
CLEAR = 4                   # agreed with the interiors thread: 4 clear rows per storey
STOREY = SLAB + CLEAR       # = 6, agreed with the interiors thread
WIN_UP = 1                  # agreed: windows start at floor + 1 ...
WIN_H = 2                   # agreed: ... are 2 rows tall (floor + 1, + 2) ...
LINTEL_UP = WIN_UP + WIN_H  # ... with the lintel at floor + 3 (last clear row)
FLOOR_MAT = BODY            # ESTIMATE: slab material inside the shells (interiors may refine)


def floor_level(g, k):
    """Walking level of storey k (k = 0 is the ground floor at g)."""
    return g + STOREY * k


def slab_rows(g, k):
    """The two block rows of the slab under storey k (k >= 1)."""
    f = floor_level(g, k)
    return list(range(f - SLAB, f))


# ---------------------------------------------------------------- style sizes (ESTIMATE unless noted)
# Tower houses: walls H rows = storeys * STOREY (agreed); the top SLAB rows of
# wall are the garret floor under the roof and carry the crown.
TALL = dict(W=8, D=10, storeys=4, axis='z', turrets=('fl', 'fr', 'bl'))   # tall tower house
SHORT = dict(W=8, D=8, storeys=3, axis='x', turrets=('fr', 'bl'))        # short tower house
for _s in (TALL, SHORT):
    _s['H'] = _s['storeys'] * STOREY        # TALL 24 rows, SHORT 18 rows (agreed)
TOWER_OFF = (4, 3)          # tower corner inside its cell (x, z)
TURRET = 3                  # corbelled corner turret, 3 x 3
TURRET_H = 6                # turret walls, rows (from wall head - 3)
CROWN_ROWS = SLAB           # crown = top 2 rows of wall = the garret floor slab (agreed)
QUOIN_ROWS = 3              # rows per quoin stone: half a storey, so long / short
                            # stones change on every floor line and mid-storey
CHIMNEY_W = 2               # stack 1 (x) by 2 (z), over the chimney breast inside the
                            # +x wall (agreed: +x side wall of both tower houses)

GATE_W, GATE_D = 13, 7      # gatehouse body (x by z), set back 1 from the cell front
GATE_X = 1                  # body starts at cell x + 1
GATE_RECESS = 1             # flanking towers project 1 in front of the gate face
GATE_STOREYS = 2            # agreed: 2 storeys
GATE_H = GATE_STOREYS * STOREY   # body wall rows = 12; roof deck walks at g + 12
GATE_TOWER = 3              # flanking towers 3 wide ...
GATE_TOWER_UP = STOREY      # ... one whole storey taller than the body (deck g + 18)
ARCH_W, ARCH_H = 3, CLEAR   # gate passage 3 wide, 4 tall (= the ground storey's clear rows)

HALL_L, HALL_D = 13, 8      # great hall (x by z), at cell (1, 1)
HALL_H = 2 * STOREY         # agreed: one double-height storey, 12 wall rows
HALL_WIN = (2, 6, 10)       # window x offsets from the hall corner
HALL_WIN_Y, HALL_WIN_H = 2, 7   # tall windows: g + 2 .. g + 8, head at g + 9
HALL_BUTT = (0, 4, 8, 12)   # buttress x offsets (front and back)
HALL_BUTT_H = 8             # buttress rows (stair cap on top)

WALL_THICK = 3              # wall bay: 16 long (USER module), 3 thick
WALL_WALK = STOREY          # walk surface at g + 6 (one storey up)
PIER = (3, 5)               # cap pier footprint (x by z), 3 rows taller than the walk

CHAPEL_TOWER = 7            # octagonal bell tower 7 x 7, chamfer 2
CHAPEL_CH = 2
CHAPEL_STOREYS = 3          # agreed: bell tower 18 rows = 3 storeys, bell stage on top
CHAPEL_H = CHAPEL_STOREYS * STOREY
NAVE = (7, 12, STOREY)      # nave width (x), length (z), wall rows (one storey)
SPIRE_ROWS = 3              # rows per spire stage (3 stages: 5, 3, 1 wide)


def accent_text(text, p):
    """Fill the {A} / {B} placeholders of a builder's accent label."""
    return text.format(A=p['a']['short'], B=p['b']['short'])


# ---------------------------------------------------------------- small helpers
def _pick(mix, pos, salt=''):
    r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
    acc = 0.0
    for name, f in mix:
        acc += f
        if r < acc:
            return name
    return mix[-1][0]


def weather(w):
    """Body stone mix: every plain stone brick becomes stone / cracked / mossy
    by a fixed hash of its position (stable between runs)."""
    for pos, b in list(w.items()):
        if b.name == BODY:
            w.put(*pos, _pick(BODY_MIX, pos, 'kit'), **b.props)


def window(w, x, y, z, h=2, axis='x'):
    for k in range(h):
        w.put(x, y + k, z, GLASS, axis=axis)


def slit(w, x, y, z, h=2):
    for k in range(h):
        w.remove(x, y + k, z)


def course(w, x0, x1, z0, z1, y, mat, skip_taken=True):
    """Projecting upside-down stair ring one block out of a rectangle."""
    cells = [(x, z0 - 1, '+z') for x in range(x0 - 1, x1 + 2)] + \
            [(x, z1 + 1, '-z') for x in range(x0 - 1, x1 + 2)] + \
            [(x0 - 1, z, '+x') for z in range(z0, z1 + 1)] + \
            [(x1 + 1, z, '-x') for z in range(z0, z1 + 1)]
    for x, z, f in cells:
        if skip_taken and w.get(x, y, z) is not None:
            continue
        w.put(x, y, z, mat, facing=f, half='top')


def perimeter(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
            if x in (x0, x1) or z in (z0, z1)]


def band(w, x0, x1, z0, z1, y, mat, only=None):
    """Flush course on the rectangle's perimeter at y (over existing wall)."""
    for x, z in perimeter(x0, x1, z0, z1):
        b = w.get(x, y, z)
        if b is not None and b.name == (only or BODY):
            w.put(x, y, z, mat)


def steep_gable(w, x0, x1, z0, z1, y, axis, gable, eaves=0, verge=0, crow=None):
    """Steep slate roof (two rows per step) over x0..x1, z0..z1 from y.
    axis = ridge direction. Gable ends are `gable`; with verge > 0 the roof
    runs past the gables; with eaves > 0 it hangs past the side walls.
    crow = material for crow steps on the gables (tower houses).
    Returns the y just above the ridge."""
    if axis == 'x':
        lo, hi, a0, a1 = z0, z1, x0, x1
        def P(u, yy, v):
            return (v, yy, u)
        up, dn = '+z', '-z'
    else:
        lo, hi, a0, a1 = x0, x1, z0, z1
        def P(u, yy, v):
            return (u, yy, v)
        up, dn = '+x', '-x'
    top = y
    for i in range(-eaves, (hi - lo) // 2 + 1):
        l, r = lo + i, hi - i
        if l > r:
            break
        rows = [(y + 2 * i + 1, True)] if i < 0 else [(y + 2 * i, False), (y + 2 * i + 1, True)]
        for yy, stair_row in rows:
            top = max(top, yy + 1)
            for v in range(a0 - verge, a1 + verge + 1):
                on_gable = v in (a0, a1) and not verge and lo <= l
                for u, f in ((l, up), (r, dn)):
                    if on_gable:
                        w.put(*P(u, yy, v), gable)
                    elif l == r or not stair_row:
                        w.put(*P(u, yy, v), SLATE)
                    else:
                        w.put(*P(u, yy, v), ROOF, facing=f)
                if v in (a0, a1):
                    for u in range(max(l + 1, lo), min(r - 1, hi) + 1):
                        w.put(*P(u, yy, v), gable)
    if crow:
        for v in (a0, a1):
            for u in range(lo, hi + 1):
                d = min(u - lo, hi - u)
                yy = y + 2 * d + 2
                if yy <= top:
                    w.put(*P(u, yy, v), crow)
    return top


def banner(w, x, y, z, wall):
    """Banner hanging on the wall at side `wall` of cell (x, y, z)."""
    w.put(x, y, z, BANNER, wall=wall)


def lantern_post(w, x, y, z, h=2):
    w.fill(x, y, z, x, y + h - 1, z, 'oak_fence')
    w.put(x, y + h, z, 'lantern')


# ---------------------------------------------------------------- tower house
def turret(w, x0, z0, y0, p):
    """Corbelled corner turret: secondary-colour corbels, stone walls, the
    top two rows in the primary accent (part of the crown), slate spire."""
    a, b = p['a'], p['b']
    x1, z1 = x0 + TURRET - 1, z0 + TURRET - 1
    course(w, x0 + 1, x1 - 1, z0 + 1, z1 - 1, y0 - 1, b['stairs'], skip_taken=False)
    w.put(x0 + 1, y0 - 1, z0 + 1, BODY)
    S.box(w, x0, x1, z0, z1, y0, y0 + TURRET_H - 1, BODY)
    for y in range(y0 + TURRET_H - CROWN_ROWS, y0 + TURRET_H):
        for x, z in perimeter(x0, x1, z0, z1):
            w.put(x, y, z, a['full'])
    w.put(x0 + 1, y0 + 2, z0, GLASS)
    w.put(x0, y0 + 2, z0 + 1, GLASS, axis='z')
    S.spire(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, y0 + TURRET_H, ROOF, SLATE, steep=2)


def tower_house(w, cx0, cz0, g, p, size=TALL):
    """Tower house: accents on the QUOINS and the CROWN.
    Storeys walk at g + 6k; the top two wall rows are the garret floor."""
    a, b = p['a'], p['b']
    W, D, H, n = size['W'], size['D'], size['H'], size['storeys']
    x0, z0 = cx0 + TOWER_OFF[0], cz0 + TOWER_OFF[1]
    x1, z1 = x0 + W - 1, z0 + D - 1
    top = g + H - 1
    S.box(w, x0, x1, z0, z1, g, top, BODY)
    for k in range(1, n + 1):                              # 2-thick floor slabs
        for y in slab_rows(g, k):                          # (k = n: garret floor)
            w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, FLOOR_MAT)
    band(w, x0, x1, z0, z1, g, BASE)                       # cobble base course
    # quoins (long / short, half a storey each), primary accent, from the
    # base course up to the row under the corbel course
    for i, x in enumerate((x0, x1)):
        for j, z in enumerate((z0, z1)):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(g + 1, top - CROWN_ROWS):
                k = ((y - g) // QUOIN_ROWS) % 2
                pts = [(x, y, z), (x + dx, y, z) if k == 0 else (x, y, z + dz)]
                for q in pts:
                    w.put(*q, a['full'])
    # chimney breast is inside the +x wall, centred at zc - 1 .. zc
    zc = z0 + D // 2
    chim_z = list(range(zc - CHIMNEY_W + 1, zc + 1))
    side_z = (zc - CHIMNEY_W, zc + 1)                      # side windows flank the breast
    # windows: 2 rows at floor + 1, + 2, lintel at floor + 3, every upper storey;
    # the ground floor has the door and slits at the same rows
    xm = x0 + W // 2
    for k in range(1, n):
        y = floor_level(g, k) + WIN_UP
        for x in (x0 + 2, x1 - 2):
            window(w, x, y, z0, h=WIN_H)
            window(w, x, y, z1, h=WIN_H)
        for z in side_z:
            window(w, x0, y, z, h=WIN_H, axis='z')
            window(w, x1, y, z, h=WIN_H, axis='z')
    for z in side_z:
        slit(w, x0, g + WIN_UP, z, h=WIN_H)
        slit(w, x1, g + WIN_UP, z, h=WIN_H)
    w.clear(xm - 1, g, z0, xm, g + 1, z0)
    w.door(xm - 1, g, z0, DOOR, facing='-z', hinge='left')
    w.door(xm, g, z0, DOOR, facing='-z', hinge='right')
    w.put(xm - 1, g + 2, z0, FEATURE)
    w.put(xm, g + 2, z0, FEATURE)
    w.put(xm - 2, g + 2, z0 - 1, 'torch', wall='+z')
    w.put(xm + 1, g + 2, z0 - 1, 'torch', wall='+z')
    # turrets on the chosen corners (they replace the quoins up there)
    feet = {'fl': (x0 - 1, z0 - 1), 'fr': (x1 - 1, z0 - 1),
            'bl': (x0 - 1, z1 - 1), 'br': (x1 - 1, z1 - 1)}
    for t in size['turrets']:
        turret(w, *feet[t], top - 3, p)
    # crown: corbel course (secondary) then the top rows of wall (primary)
    course(w, x0, x1, z0, z1, top - CROWN_ROWS, b['stairs'])
    for y in range(top - CROWN_ROWS + 1, top + 1):
        for x, z in perimeter(x0, x1, z0, z1):
            if w.get(x, y, z) is not None and w.get(x, y, z).name in (BODY, a['full']):
                w.put(x, y, z, a['full'])
    # banners on the front, under the crown
    banner(w, xm - 1, top - 3, z0 - 1, '+z')
    banner(w, xm, top - 3, z0 - 1, '+z')
    # steep crow-stepped slate roof over the garret
    ridge = steep_gable(w, x0, x1, z0, z1, top + 1, size['axis'], BODY, crow=BODY)
    # garret windows in the gables that do not carry the chimney
    gables = [('z', z0), ('z', z1)] if size['axis'] == 'z' else [('x', x0)]
    for ax, v in gables:
        if ax == 'z':
            for x in (xm - 1, xm):
                window(w, x, top + 2, v, h=WIN_H)
        else:
            for z in (zc - 1, zc):
                window(w, v, top + 2, z, h=WIN_H, axis='z')
    # chimney stack over the breast inside the +x wall, through the roof
    cx = x1 - 1
    for cz in chim_z:
        w.fill(cx, top + 1, cz, cx, ridge + 1, cz, BODY)
        w.put(cx, ridge + 2, cz, TRIM_SLAB)
    return dict(
        at=(x0 + W / 2, top - 4, z0),
        top=top, ridge=ridge, box=(x0, x1, z0, z1),
        chimney=(cx, chim_z[0], chim_z[-1]), side_z=side_z,
        accents=[('Quoins ({A})', (x0, g + 6.5, z0), 'left'),
                 ('Crown = garret floor, top 2 rows ({A})', (x0 + W / 2, top + 0.5, z0),
                  'right'),
                 ('Turret heads ({A})', (x1 + 0.5, top + 1.5, z0 - 1), 'right'),
                 ('Corbel course ({B})', (x0 + 3.5, top - CROWN_ROWS + 0.7, z0 - 1),
                  'right'),
                 ('Chimney stack, +x wall', (cx + 0.5, ridge + 1.5, chim_z[0]), 'right'),
                 ('Crow-stepped slate roof', (x0 + W / 2, ridge - 3, z0 + D / 2), 'left'),
                 ('Stone body + cobble base', (x1 - 1.5, g + 3.5, z0), 'right')])


# ---------------------------------------------------------------- gatehouse
def gatehouse(w, cx0, cz0, g, p):
    """Gatehouse: accents on the ARCH and the MACHICOLATION band."""
    a, b = p['a'], p['b']
    x0, x1 = cx0 + GATE_X, cx0 + GATE_X + GATE_W - 1
    bz0, bz1 = cz0 + GATE_RECESS, cz0 + GATE_RECESS + GATE_D - 1
    T = g + GATE_H - 1                  # top wall row; the roof deck walks at g + 12
    xm = (x0 + x1) // 2
    S.box(w, x0, x1, bz0, bz1, g, T, BODY)
    for k in range(1, GATE_STOREYS + 1):                   # 2-thick slabs: upper
        for y in slab_rows(g, k):                          # floor and roof deck
            w.fill(x0 + 1, y, bz0 + 1, x1 - 1, y, bz1 - 1, FLOOR_MAT)
    band(w, x0, x1, bz0, bz1, g, BASE)
    # flanking towers, 3 wide, from the cell front back into the body
    TT = T + GATE_TOWER_UP
    towers = [(x0, x0 + GATE_TOWER - 1), (x1 - GATE_TOWER + 1, x1)]
    for tx0, tx1 in towers:
        S.box(w, tx0, tx1, cz0, bz0, g, TT, BODY)
        band(w, tx0, tx1, cz0, bz0, g, BASE)
        for k in range(GATE_STOREYS + 1):                  # one slit per storey
            y = floor_level(g, k) + WIN_UP
            slit(w, tx0 + 1, y, cz0, h=WIN_H)
            slit(w, tx0 if tx0 == x0 else tx1, y, cz0 + 1, h=WIN_H)
    # gate passage through the body
    ax0, ax1 = xm - ARCH_W // 2, xm + ARCH_W // 2
    w.clear(ax0, g, bz0, ax1, g + ARCH_H - 1, bz1)
    for z in range(bz0, bz1 + 1):
        w.put(ax0 - 1, g + ARCH_H, z, BODY)
    for zf, out in ((bz0, -1), (bz1, 1)):
        # voussoirs: the ring round the opening, plus a pointed tip
        ringc = [(ax0 - 1, y) for y in range(g + 1, g + ARCH_H + 1)] + \
                [(ax1 + 1, y) for y in range(g + 1, g + ARCH_H + 1)] + \
                [(x, g + ARCH_H) for x in range(ax0, ax1 + 1)] + [(xm, g + ARCH_H + 1)]
        for x, y in ringc:
            w.put(x, y, zf, a['full'])
        w.put(xm, g + ARCH_H, zf, FEATURE)                     # keystone
        # springers (secondary) round the top corners of the opening
        w.put(ax0, g + ARCH_H - 1, zf, b['stairs'], facing='-x', half='top')
        w.put(ax1, g + ARCH_H - 1, zf, b['stairs'], facing='+x', half='top')
        w.put(xm, g + ARCH_H - 1, zf, BARS)
        w.put(ax0 - 1, g + 2, zf + out, 'torch', wall='+z' if out < 0 else '-z')
        w.put(ax1 + 1, g + 2, zf + out, 'torch', wall='+z' if out < 0 else '-z')
    for x in range(ax0, ax1 + 1):                               # raised portcullis
        w.put(x, g + ARCH_H - 1, bz0 + 1, BARS)
    # upper floor windows and a banner over the gate (front and back)
    yw = floor_level(g, 1) + WIN_UP
    for zf in (bz0, bz1):
        for x in (xm - 2, xm + 2):
            window(w, x, yw, zf, h=WIN_H)
    banner(w, xm, yw + WIN_H, bz0 - 1, '+z')
    banner(w, xm, yw + WIN_H, bz1 + 1, '-z')
    # machicolation: accent corbels one block out, stone parapet on top
    for (cx0_, cx1_, cz0_, cz1_, yy) in [(x0, x1, bz0, bz1, T)] + \
            [(tx0, tx1, cz0, bz0, TT) for tx0, tx1 in towers]:
        course(w, cx0_, cx1_, cz0_, cz1_, yy, a['stairs'])
        for x, z in perimeter(cx0_ - 1, cx1_ + 1, cz0_ - 1, cz1_ + 1):
            if w.get(x, yy + 1, z) is None:
                w.put(x, yy + 1, z, BODY)
        S.crenellate(w, cx0_ - 1, cx1_ + 1, cz0_ - 1, cz1_ + 1, yy + 2)
    # hipped slate roof inside the body parapet
    S.pyramid_roof(w, x0, x1, bz0 + 1, bz1, T + 1, ROOF, SLATE)
    return dict(
        at=(xm + 0.5, T, bz0 - 1), gate=(ax0, ax1, bz0, bz1), T=T, TT=TT,
        accents=[('Arch voussoirs ({A})', (ax0 - 0.5, g + ARCH_H + 0.5, bz0), 'left'),
                 ('Keystone (chiseled)', (xm + 0.5, g + ARCH_H + 0.5, bz0), 'left'),
                 ('Springers ({B})', (ax1 + 0.5, g + ARCH_H - 0.4, bz0), 'right'),
                 ('Machicolation corbels ({A})', (xm + 0.5, T + 0.7, bz0 - 1), 'right'),
                 ('Tower machicolations ({A})', (x0 + 1.5, TT + 0.7, cz0 - 1), 'left'),
                 ('Hipped slate roof', (xm + 3.5, T + 3.5, bz0 + GATE_D / 2), 'left')])


# ---------------------------------------------------------------- great hall
def great_hall(w, cx0, cz0, g, p):
    """Great hall: accents as horizontal BANDS and WINDOW SURROUNDS."""
    a, b = p['a'], p['b']
    x0, x1 = cx0 + 1, cx0 + HALL_L
    z0, z1 = cz0 + 1, cz0 + HALL_D
    top = g + HALL_H - 1
    S.box(w, x0, x1, z0, z1, g, top, BODY)
    band(w, x0, x1, z0, z1, g, BASE)
    band(w, x0, x1, z0, z1, g + 1, a['full'])                 # sill course
    band(w, x0, x1, z0, z1, top, a['full'])                   # eaves course
    # tall windows with surrounds (jambs + head), front and back
    wy0, wy1 = g + HALL_WIN_Y, g + HALL_WIN_Y + HALL_WIN_H     # glass rows, head at wy1
    for dx in HALL_WIN:
        x = x0 + dx
        for zf in (z0, z1):
            window(w, x, wy0, zf, h=HALL_WIN_H)
            for y in range(wy0, wy1):
                w.put(x - 1, y, zf, a['full'])
                w.put(x + 1, y, zf, a['full'])
            for xx in (x - 1, x, x + 1):
                w.put(xx, wy1, zf, a['full'])
    # buttresses, all stone (the hall keeps its accents to bands and windows)
    for dx in HALL_BUTT:
        x = x0 + dx
        for zb, f in ((z0 - 1, '+z'), (z1 + 1, '-z')):
            w.fill(x, g, zb, x, g + HALL_BUTT_H - 1, zb, BODY)
            w.put(x, g, zb, BASE)
            w.put(x, g + HALL_BUTT_H, zb, TRIM_STAIRS, facing=f)
    # east gable: double door, window above it with a surround
    zm = (z0 + z1) // 2
    w.clear(x1, g, zm, x1, g + 1, zm + 1)
    w.door(x1, g, zm, DOOR, facing='+x', hinge='right')
    w.door(x1, g, zm + 1, DOOR, facing='+x', hinge='left')
    w.put(x1, g + 2, zm, FEATURE)
    w.put(x1, g + 2, zm + 1, FEATURE)
    w.put(x1 + 1, g + 2, zm - 1, 'torch', wall='-x')
    w.put(x1 + 1, g + 2, zm + 2, 'torch', wall='-x')
    ridge = steep_gable(w, x0, x1, z0, z1, top + 1, 'x', BODY, eaves=1, verge=1)
    band(w, x0, x1, z0, z1, top, a['full'])          # eaves band again: the eaves row
                                                      # of the roof fills the gable walls
    # gable windows with surrounds, both ends (after the roof fills the gables)
    for xg in (x0, x1):
        for z in (zm, zm + 1):
            window(w, xg, top + 2, z, h=3, axis='z')
        for y in range(top + 2, top + 5):
            w.put(xg, y, zm - 1, a['full'])
            w.put(xg, y, zm + 2, a['full'])
        for z in range(zm - 1, zm + 3):
            w.put(xg, top + 5, z, a['full'])
    w.fill(x1 - 3, top + 1, z1 - 1, x1 - 3, ridge + 1, z1 - 1, BODY)     # chimney
    w.put(x1 - 3, ridge + 2, z1 - 1, TRIM_SLAB)
    w.fill(x0 + 3, top + 1, z1 - 1, x0 + 3, ridge + 1, z1 - 1, BODY)
    w.put(x0 + 3, ridge + 2, z1 - 1, TRIM_SLAB)
    return dict(
        at=(x0 + 4.5, top, z0), top=top, ridge=ridge, box=(x0, x1, z0, z1),
        accents=[('Sill band ({A})', (x0 + 11.5, g + 1.5, z0), 'right'),
                 ('Eaves band ({A})', (x0, top + 0.5, z0 + 2.5), 'left'),
                 ('Window surrounds ({A})', (x0 + HALL_WIN[0] + 1.5, g + 5.5, z0),
                  'left'),
                 ('Stone buttresses', (x0 + 4.5, g + 4.5, z0 - 1), 'left'),
                 ('Steep slate roof', (x0 + 6, ridge - 3, z0 + 2), 'left')])


# ---------------------------------------------------------------- wall bay
def wall_bay(w, cx0, cz0, g, p, ground=None):
    """Wall bay, 16 long, with capped end piers: accents ONLY on the coping
    and the pier caps."""
    a = p['a']
    x0, x1 = cx0, cx0 + 15
    z0, z1 = cz0, cz0 + WALL_THICK - 1
    walk = g + WALL_WALK                                      # walking surface
    w.fill(x0, g, z0, x1, walk - 1, z1, BODY)
    for x in range(x0, x1 + 1):
        w.put(x, g, z0, BASE)
        w.put(x, g, z1, BASE)
    # parapet on the field side, crenels, accent coping
    for x in range(x0, x1 + 1):
        w.put(x, walk, z0, BODY)
        if x % 2 == 0:
            w.put(x, walk + 1, z0, BODY)
            w.put(x, walk + 2, z0, a['slab'])
        else:
            w.put(x, walk + 1, z0, a['slab'])
        w.put(x, walk, z1, TRIM_WALL)                         # yard-side rail
    # cap piers at both ends
    pw, pd = PIER
    pt = walk + 3
    for px0 in (x0, x1 - pw + 1):
        px1 = px0 + pw - 1
        pz0, pz1 = z0 - 1, z0 - 1 + pd - 1
        for x in range(px0, px1 + 1):
            for z in range(pz0, pz1 + 1):
                gg = ground.get((x, z), g) if ground else g
                w.fill(x, min(gg, g) - 1, z, x, g - 1, z, BASE)
        w.fill(px0, g, pz0, px1, pt - 1, pz1, BODY)
        band(w, px0, px1, pz0, pz1, g, BASE)
        w.fill(px0, pt, pz0, px1, pt, pz1, a['full'])          # cap course
        S.pyramid_roof(w, px0, px1, pz0, pz1, pt + 1, a['stairs'], a['slab'])
        slit(w, px0 + 1, g + 2, pz0)
        slit(w, px0 + 1, walk, pz0)
        banner(w, px0 + 1, pt - 1, pz0 - 1, '+z')
        w.put(px0 + 1, g + 3, pz1 + 1, 'torch', wall='-z')
    # stair up to the walk on the yard side
    for k in range(WALL_WALK):
        x = x0 + 4 + k
        if k:
            w.fill(x, g, z1 + 1, x, g + k - 1, z1 + 1, BODY)
        w.put(x, g + k, z1 + 1, TRIM_STAIRS, facing='+x')
    for x in range(x0 + 4, x0 + 4 + WALL_WALK + 1):
        w.remove(x, walk, z1)
    return dict(
        at=(x0 + 7.5, walk + 1, z0), walk=walk,
        accents=[('Coping on merlons and crenels ({A})', (x0 + 6.5, walk + 2.3, z0),
                  'right'),
                 ('Cap pier cap ({A})', (x0 + 1.5, pt + 0.5, z0 - 1), 'left'),
                 ('Cap pier, stone', (x1 - 1, g + 3.5, z0 - 1), 'right'),
                 ('Wall walk + stair', (x0 + 7.5, walk - 1, z1 + 1), 'right')])


# ---------------------------------------------------------------- chapel
def chapel(w, cx0, cz0, g, p):
    """Chapel with octagonal bell tower: accents on the BASE COURSE and the
    BELL STAGE."""
    a, b = p['a'], p['b']
    n = CHAPEL_TOWER
    nw, nl, nh = NAVE
    nx0, nz0 = cx0 + 1, cz0 + 3                 # nave on the left, tower front right
    nx1, nz1 = nx0 + nw - 1, nz0 + nl - 1
    tx0, tz0 = nx1 + 1, cz0 + 1
    tx1, tz1 = tx0 + n - 1, tz0 + n - 1
    T = g + CHAPEL_H - 1
    ntop = g + nh - 1
    # nave
    S.box(w, nx0, nx1, nz0, nz1, g, ntop, BODY)
    for y in (g, g + 1):
        band(w, nx0, nx1, nz0, nz1, y, a['full'])
    for z in range(nz0 + 3, nz1 - 1, 3):
        window(w, nx0, g + 2, z, h=3, axis='z')
        if z > tz1 + 1:
            window(w, nx1, g + 2, z, h=3, axis='z')
    xm = nx0 + nw // 2
    w.clear(xm, g, nz0, xm, g + 1, nz0)
    w.door(xm, g, nz0, DOOR, facing='-z')
    w.put(xm, g + 2, nz0, FEATURE)
    w.put(xm - 1, g + 2, nz0 - 1, 'torch', wall='+z')
    w.put(xm + 1, g + 2, nz0 - 1, 'torch', wall='+z')
    ridge_n = steep_gable(w, nx0, nx1, nz0, nz1, ntop + 1, 'z', BODY, eaves=1, verge=1)
    for zf in (nz0, nz1):                                       # rose window
        window(w, xm, ntop + 2, zf, h=2)
        w.put(xm - 1, ntop + 2, zf, GLASS)
        w.put(xm + 1, ntop + 2, zf, GLASS)
    # octagonal bell tower
    cells = chamfered(tx0, tx1, tz0, tz1, CHAPEL_CH)
    edge = ring(cells)
    inner = set(cells) - set(edge)
    for x, z in edge:
        w.fill(x, g, z, x, T, z, BODY)
    for x, z in inner:
        w.clear(x, g, z, x, T - 1, z)
        w.put(x, T, z, BODY)
        for k in range(1, CHAPEL_STOREYS + 1):             # 2-thick floors; k = 3 is
            for y in slab_rows(g, k):                      # the deck under the spire
                w.put(x, y, z, FLOOR_MAT)
    for y in (g, g + 1):                                         # base course
        for x, z in edge:
            w.put(x, y, z, a['full'])
    # bell stage = top storey: sill course at its floor (secondary), framed
    # openings at floor + 1, + 2 and a lintel course at floor + 3 (primary),
    # top course (primary)
    fb = floor_level(g, CHAPEL_STOREYS - 1)
    mid, midz = tx0 + n // 2, tz0 + n // 2
    sides = [(mid, tz0, 'x'), (mid, tz1, 'x'), (tx0, midz, 'z'), (tx1, midz, 'z')]
    for x, z in edge:
        w.put(x, fb, z, b['full'])
        w.put(x, fb + LINTEL_UP, z, a['full'])
        w.put(x, T, z, a['full'])
    for x, z, ax in sides:
        for y in range(fb + WIN_UP, fb + WIN_UP + WIN_H):
            if ax == 'x':
                w.put(x - 1, y, z, a['full'])
                w.put(x + 1, y, z, a['full'])
            else:
                w.put(x, y, z - 1, a['full'])
                w.put(x, y, z + 1, a['full'])
            w.remove(x, y, z)
    # lower windows in the tower: storey 1 at floor + 1; the ground storey's
    # sit one row higher (g + 2) so the 2-row base course stays unbroken
    for y in (g + 2, floor_level(g, 1) + WIN_UP):
        window(w, mid, y, tz0, h=WIN_H)
        window(w, tx1, y, midz, h=WIN_H, axis='z')
    # octagonal slate spire: flush eaves ring, then three slim stages
    y = T + 1
    for x, z in cells:
        w.put(x, y, z, SLATE)
    y += 1
    for k, c, rows in ((1, 1, SPIRE_ROWS), (2, 1, SPIRE_ROWS), (3, 0, SPIRE_ROWS)):
        lo_x, hi_x, lo_z, hi_z = tx0 + k, tx1 - k, tz0 + k, tz1 - k
        fp = chamfered(lo_x, hi_x, lo_z, hi_z, c)
        for r in range(rows):
            for x, z in fp:
                w.put(x, y, z, SLATE)
            y += 1
    w.put(mid, y, midz, FEATURE)
    w.put(mid, y + 1, midz, 'oak_fence')
    w.put(mid, y + 2, midz, 'oak_fence')
    return dict(
        at=(mid + 0.5, T - 1, tz0), box=(tx0, nx1, tz0, nz1),
        door=(xm, nz0),
        accents=[('Base course, tower + nave ({A})', (mid + 0.5, g + 1, tz0), 'right'),
                 ('Bell stage ({A})', (mid + 0.5, T + 0.5, tz0), 'right'),
                 ('Bell-stage sill ({B})', (tx0 + 1, fb + 0.5, tz0 + 1), 'left'),
                 ('Octagonal slate spire', (mid + 0.5, T + 5, midz), 'right'),
                 ('Nave, steep slate roof', (nx0 + 1, ridge_n - 3, nz0 + 4), 'left')])


# ---------------------------------------------------------------- yard pieces
def barmkin(w, x0, x1, z0, z1, g, h=3):
    """Low yard wall: stone rows with a slab cap (no accents)."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            w.fill(x, g, z, x, g + h - 2, z, BODY)
            w.put(x, g + h - 1, z, TRIM_SLAB)


def well(w, x, z, g):
    """3 x 3 cobblestone well with water, posts and a small dark-oak roof."""
    for dx in range(3):
        for dz in range(3):
            if (dx, dz) == (1, 1):
                w.put(x + 1, g - 1, z + 1, 'water')
                continue
            w.put(x + dx, g, z + dz, BASE)
    for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
        w.fill(x + dx, g + 1, z + dz, x + dx, g + 2, z + dz, 'oak_fence')
    for dx in range(-0, 3):
        w.put(x + dx, g + 3, z, 'dark_oak_stairs', facing='+z')
        w.put(x + dx, g + 3, z + 2, 'dark_oak_stairs', facing='-z')
        w.put(x + dx, g + 3, z + 1, 'dark_oak_slab')
    w.put(x + 1, g + 2, z + 1, 'lantern', hanging=True)


def garden(w, x0, x1, z0, z1, g):
    """Fenced kitchen garden: wheat rows on farmland with a water channel."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if edge:
                w.put(x, g, z, 'oak_fence')
            elif z == (z0 + z1) // 2:
                w.put(x, g - 1, z, 'water')
            else:
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, 'wheat' if (x + z) % 5 else 'sunflower')
    w.remove((x0 + x1) // 2, g, z0)                           # gate gap


def stores(w, x, z, g, pattern):
    """Yard stores: pattern rows of 'h' (hay), 'b' (barrel), 'H' (hay x2)."""
    for dz, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch == 'h':
                w.put(x + dx, g, z + dz, 'hay_block')
            elif ch == 'H':
                w.put(x + dx, g, z + dz, 'hay_block')
                w.put(x + dx, g + 1, z + dz, 'hay_block')
            elif ch == 'b':
                w.put(x + dx, g, z + dz, 'barrel')
            elif ch == 'B':
                w.put(x + dx, g, z + dz, 'barrel')
                w.put(x + dx, g + 1, z + dz, 'barrel')


def flight(w, x0, x1, z, y_lo, y_hi, facing):
    """Stair flight climbing toward `facing` from walking level y_lo to y_hi.
    (x0..x1, z) is the cell of the first (lowest) step; for +x / -x facing,
    x0..x1 is read as the z range and z as the x of the first step."""
    d = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}[facing]
    for k in range(y_hi - y_lo):
        y = y_lo + k
        for s in range(x0, x1 + 1):
            if facing in ('+z', '-z'):
                px, pz = s, z + d[1] * k
            else:
                px, pz = z + d[0] * k, s
            if k:
                w.fill(px, y_lo - 1, pz, px, y - 1, pz, BASE)
            w.put(px, y, pz, TRIM_STAIRS, facing=facing)
            w.clear(px, y + 1, pz, px, y + 4, pz)


# ---------------------------------------------------------------- module registry
# key -> (builder, footprint in 16 x 16 cells (x, z), catalog.md entry).
# Every builder takes (w, cx0, cz0, g, p) and returns the info dict above
# ('at', 'accents'). Farm and pen modules live in farm_kit.py (catalog.md,
# "Farm and pen modules") and join the registry through modules().
MODULES = {
    'tower_tall': (functools.partial(tower_house, size=TALL), (1, 1), 'Tall tower house'),
    'tower_short': (functools.partial(tower_house, size=SHORT), (1, 1),
                    'Short tower house'),
    'gatehouse': (gatehouse, (1, 1), 'Gatehouse'),
    'great_hall': (great_hall, (1, 1), 'Great hall'),
    'wall_bay': (wall_bay, (1, 1), 'Wall bay with capped ends'),
    'chapel': (chapel, (1, 1), 'Chapel with octagonal bell tower'),
}


def modules():
    """Castle modules plus the farm / pen / multi-plot modules of farm_kit.py
    (imported here, not at the top: farm_kit imports kit)."""
    import farm_kit
    out = dict(MODULES)
    out.update(farm_kit.MODULES)
    return out


# ---------------------------------------------------------------- counting
TERRAIN = {'stone', 'dirt', 'grass_block', 'dirt_path', 'oak_leaves', 'oak_log',
           'farmland', 'wheat', 'sunflower', 'water',
           # trees and forest floor (tree farms): grown, not built. spruce_log stays
           # out (hen-house stilts); farm_modules.py drops it for the tree farms
           'birch_log', 'dark_oak_log', 'jungle_log', 'cherry_log',
           'birch_leaves', 'spruce_leaves', 'dark_oak_leaves', 'jungle_leaves',
           'cherry_leaves', 'oak_sapling', 'birch_sapling', 'spruce_sapling',
           'dark_oak_sapling', 'jungle_sapling', 'cherry_sapling', 'podzol', 'coarse_dirt'}
DRESSING = {'oak_fence', 'lantern', 'torch', 'red_banner', 'blue_banner', 'hay_block',
            'barrel', 'dark_oak_stairs', 'dark_oak_slab'}
GROUPS = [   # (column, block names)
    ('Polished diorite', ('polished_diorite', 'polished_diorite_stairs',
                          'polished_diorite_slab')),
    ('Deepslate bricks', ('deepslate_bricks', 'deepslate_brick_stairs',
                          'deepslate_brick_slab')),
    ('Stone bricks (all kinds)', ('stone_bricks', 'cracked_stone_bricks',
                                  'mossy_stone_bricks')),
    ('Cobblestone', ('cobblestone',)),
    ('Stone trim', ('stone_brick_stairs', 'stone_brick_slab', 'stone_brick_wall',
                    'chiseled_stone_bricks')),
    ('Slate roof', ('deepslate_tiles', 'deepslate_tile_stairs')),
    ('Openings', ('glass_pane', 'iron_bars', 'dark_oak_door')),
]


def count(w, keep=None):
    """Counter of placed blocks, terrain excluded. A door counts once.
    keep: optional predicate (x, y, z) -> bool."""
    c = Counter()
    for (x, y, z), b in w.items():
        if b.name in TERRAIN or (keep and not keep(x, y, z)):
            continue
        if b.name.endswith('_door') and b.get('half') == 'upper':
            continue
        c[b.name] += 1
    return c


def grouped(c):
    out = {name: sum(c[n] for n in names) for name, names in GROUPS}
    out['Dressing'] = sum(c[n] for n in DRESSING)
    known = {n for _, names in GROUPS for n in names} | DRESSING
    out['Other'] = sum(k for n, k in c.items() if n not in known)
    out['Total'] = sum(c.values())
    return out
