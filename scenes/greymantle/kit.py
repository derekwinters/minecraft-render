"""Modular castle kit: one small material list, two colourways, five building
styles and three wall pieces (curtain segment, corner tower, interval tower).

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
    Curtain segment             primary ONLY on the COPING (merlon and crenel
                                tops).
    Corner tower                primary on the BASE BATTER (stair ring + base
                                course) and the MERLON CAPS; no secondary.
    Interval tower              primary on the DOOR SURROUNDS (walk doors and
                                ground door); secondary on the STRING COURSE
                                at the deck.

LAYOUT (v3, connections_and_foundations.md): one walled ward; curtain in the
wall cells' outer edge rows, corner and interval towers, gatehouse in one
segment; buildings free-standing inside (no walls join buildings), except
WALL-ATTACHED buildings (wall_attached / wall_tower_house): back wall in or
against the curtain, the walk at their walk storey (catalog.md).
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
from blockrender.world import World as _World, chamfered, ring  # noqa: E402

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

GATE_W, GATE_D = 12, 7      # gatehouse body (x by z). Width 12 (v2, was 13): DERIVED from the
                            # USER's 4-wide opening centred between two blocks (an even
                            # passage needs an even body to stay symmetric) and = the gate
                            # plot's 12-wide usable area, so nothing spills into the lanes
GATE_X = 2                  # DERIVED: body x local 2..13 = the plot's usable columns; centre
                            # line between local 7 | 8 (the plot's and the chunk's centre)
GATE_FRONT = -1             # spec: body front 1 row outside the curtain's field face
GATE_PROJECT = 3            # spec: flanking towers project 3 outside the field face
                            # (2 in front of the body front)
GATE_STOREYS = 2            # agreed: 2 storeys
GATE_H = GATE_STOREYS * STOREY   # body wall rows = 12; roof deck walks at g + 12
GATE_TOWER = 3              # flanking towers 3 wide ...
GATE_TOWER_UP = STOREY      # ... one whole storey taller than the body (deck g + 18)
ARCH_W, ARCH_H = 4, CLEAR   # USER (v2): gate opening 4 wide, centred between two blocks;
                            # 4 tall (= the ground storey's clear rows, unchanged)
assert (GATE_W - ARCH_W) % 2 == 0, 'passage and body widths must have the same parity'

HALL_L, HALL_D = 13, 8      # great hall (x by z), at cell (1, 1)
HALL_H = 2 * STOREY         # agreed: one double-height storey, 12 wall rows
HALL_WIN = (2, 6, 10)       # window x offsets from the hall corner
HALL_WIN_Y, HALL_WIN_H = 2, 7   # tall windows: g + 2 .. g + 8, head at g + 9
HALL_BUTT = (0, 4, 8, 12)   # buttress x offsets (front and back)
HALL_BUTT_H = 8             # buttress rows (stair cap on top)
HALL_CHIMNEY_W = 4          # west stack x offset (local x 5), in line with the
                            # interiors thread's fire at x 5 (stated by the interiors thread)

# Curtain and wall towers: connections_and_foundations.md (v5); all ESTIMATE
# unless marked USER. kit.py is the canonical builder for the vision;
# outer_wall.py (connections thread) draws the same rules on flat ground with
# its own spiral-stair builders. Every depth below derives from WALL_THICK and
# CORNER_IN / CORNER_OUT.
WALL_THICK = 4              # USER (v5, over 3): curtain 4 thick, local rows 0..3 of the wall
                            # cell's outer edge: row 0 parapet, rows 1..2 the walk, row 3 railing
WALK_ROWS = (1, 2)          # the walk, 2 wide (local rows 1..2)
RAIL_ROW = WALL_THICK - 1   # USER (v5): inner railing on the city-face row ...
RAIL = TRIM_WALL           # ... a stone-brick wall block at walk level (g + 6)
WALL_GAP = 2                # v5 (USER chose the lane cut to 2): clear from the wall's inner
                            # face (and a corner tower's proud row) to any free building
ZONE_FROM = WALL_THICK + WALL_GAP   # = 6: building zone on a wall side starts at local 6
WALL_WALK = STOREY          # walk surface at g + 6 (one storey up)
WALK_DOOR_H = 3             # walk passes through towers by 2-wide, 3-high doors
BATTER_EVERY = 4            # plinths step out 1 every 4 rows going down
CORNER_IN, CORNER_OUT = WALL_THICK, 3   # v5: corner tower 8 x 8 at local -3..4 on both axes
                               # (3 out, row 4 = 1 row proud of the curtain's inner face)
CORNER_SIZE = CORNER_IN + CORNER_OUT + 1    # = 8
INTERVAL_W = 5              # interval tower 5 wide (local 14..15 + 0..2 of the next cell)
INTERVAL_OUT = 3            # ... 7 deep: local -3..3 (WALL_THICK - 1), projecting 3
MAX_TOWER_GAP = 48          # v4/v5: towers at most 48 apart, so a 3 x 3 ring needs corners only
TOWER_STOREYS = 2           # wall towers: walls to g + 11, deck at g + 12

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


def tower_house(w, cx0, cz0, g, p, size=TALL, door='-z'):
    """Tower house: accents on the QUOINS and the CROWN.
    Storeys walk at g + 6k; the top two wall rows are the garret floor.
    door: the wall the 2-wide ground door is in: '-z' (front, centred;
    default) or '-x' (left side wall, front half, at local z 1..2, so it
    misses the chimney breast and the back third, which a wall-attached
    tower house gives to the wall-walk)."""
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
    if door == '-z':
        w.clear(xm - 1, g, z0, xm, g + 1, z0)
        w.door(xm - 1, g, z0, DOOR, facing='-z', hinge='left')
        w.door(xm, g, z0, DOOR, facing='-z', hinge='right')
        w.put(xm - 1, g + 2, z0, FEATURE)
        w.put(xm, g + 2, z0, FEATURE)
        w.put(xm - 2, g + 2, z0 - 1, 'torch', wall='+z')
        w.put(xm + 1, g + 2, z0 - 1, 'torch', wall='+z')
        door_pt = (xm, g + 1, z0)
    else:                                                  # '-x': left side wall
        dz0 = z0 + 1
        w.clear(x0, g, dz0, x0, g + 1, dz0 + 1)
        w.door(x0, g, dz0, DOOR, facing='-x', hinge='right')
        w.door(x0, g, dz0 + 1, DOOR, facing='-x', hinge='left')
        w.put(x0, g + 2, dz0, FEATURE)
        w.put(x0, g + 2, dz0 + 1, FEATURE)
        w.put(x0 - 1, g + 2, dz0 + 2, 'torch', wall='+x')
        door_pt = (x0, g + 1, dz0 + 1)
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
        top=top, ridge=ridge, box=(x0, x1, z0, z1), g=g, door=door_pt,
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
    """Gatehouse in the curtain: it replaces the curtain on the front side of
    wall cell (cx0, cz0) (field face at z = cz0). Body front 1 row outside the
    field face, body running back into the ward; flanking towers project
    GATE_PROJECT outside the field face. The wall walk (g + 6) enters the upper
    floor through both side walls. Accents on the ARCH and the MACHICOLATIONS."""
    a, b = p['a'], p['b']
    x0, x1 = cx0 + GATE_X, cx0 + GATE_X + GATE_W - 1
    bz0 = cz0 + GATE_FRONT
    bz1 = bz0 + GATE_D - 1
    tz0 = cz0 - GATE_PROJECT            # flanking towers' front face
    T = g + GATE_H - 1                  # top wall row; the roof deck walks at g + 12
    # symmetric about the body's centre line: for an even width it runs
    # BETWEEN the two middle columns (mid = both), for an odd one through mid
    xm = (x0 + x1) // 2
    mid = sorted({xm, x0 + x1 - xm})
    xc = (x0 + x1 + 1) / 2              # the centre line itself (block edge if even)
    S.box(w, x0, x1, bz0, bz1, g, T, BODY)
    for k in range(1, GATE_STOREYS + 1):                   # 2-thick slabs: upper
        for y in slab_rows(g, k):                          # floor and roof deck
            w.fill(x0 + 1, y, bz0 + 1, x1 - 1, y, bz1 - 1, FLOOR_MAT)
    band(w, x0, x1, bz0, bz1, g, BASE)
    # flanking towers, 3 wide, from GATE_PROJECT outside the field face back
    # into its front wall
    TT = T + GATE_TOWER_UP
    towers = [(x0, x0 + GATE_TOWER - 1), (x1 - GATE_TOWER + 1, x1)]
    for tx0, tx1 in towers:
        S.box(w, tx0, tx1, tz0, bz0, g, TT, BODY)
        band(w, tx0, tx1, tz0, bz0, g, BASE)
        for k in range(GATE_STOREYS + 1):                  # one slit per storey
            y = floor_level(g, k) + WIN_UP
            slit(w, tx0 + 1, y, tz0, h=WIN_H)
            slit(w, tx0 if tx0 == x0 else tx1, y, tz0 + 1, h=WIN_H)
    # wall walk enters the upper floor (g + 6) through both side walls, in
    # the curtain's walk rows (local 1..2)
    walk = g + WALL_WALK
    for xs in (x0, x1):
        w.clear(xs, walk, cz0 + 1, xs, walk + WALK_DOOR_H - 1, cz0 + 2)
    # gate passage through the body, ARCH_W wide on the centre line
    ax0 = x0 + (GATE_W - ARCH_W) // 2
    ax1 = ax0 + ARCH_W - 1
    w.clear(ax0, g, bz0, ax1, g + ARCH_H - 1, bz1)
    for z in range(bz0, bz1 + 1):
        for x in (ax0 - 1, ax1 + 1):
            w.put(x, g + ARCH_H, z, BODY)
    for zf, out in ((bz0, -1), (bz1, 1)):
        # voussoirs: jambs, the head row over the opening, a pointed tip
        # over the centre (1 block for an odd passage, a pair for an even one)
        ringc = [(ax0 - 1, y) for y in range(g + 1, g + ARCH_H + 1)] + \
                [(ax1 + 1, y) for y in range(g + 1, g + ARCH_H + 1)] + \
                [(x, g + ARCH_H) for x in range(ax0, ax1 + 1)] + \
                [(x, g + ARCH_H + 1) for x in mid]
        for x, y in ringc:
            w.put(x, y, zf, a['full'])
        for x in mid:
            w.put(x, g + ARCH_H, zf, FEATURE)                  # keystone(s)
        # springers (secondary) round the top corners of the opening
        w.put(ax0, g + ARCH_H - 1, zf, b['stairs'], facing='-x', half='top')
        w.put(ax1, g + ARCH_H - 1, zf, b['stairs'], facing='+x', half='top')
        for x in range(ax0 + 1, ax1):                          # portcullis teeth
            w.put(x, g + ARCH_H - 1, zf, BARS)
        w.put(ax0 - 1, g + 2, zf + out, 'torch', wall='+z' if out < 0 else '-z')
        w.put(ax1 + 1, g + 2, zf + out, 'torch', wall='+z' if out < 0 else '-z')
    for x in range(ax0, ax1 + 1):                               # raised portcullis
        w.put(x, g + ARCH_H - 1, bz0 + 1, BARS)
    # upper floor windows over the jambs and banner(s) over the gate's
    # centre (front and back)
    yw = floor_level(g, 1) + WIN_UP
    for zf in (bz0, bz1):
        for x in (ax0 - 1, ax1 + 1):
            window(w, x, yw, zf, h=WIN_H)
    for x in mid:
        banner(w, x, yw + WIN_H, bz0 - 1, '+z')
        banner(w, x, yw + WIN_H, bz1 + 1, '-z')
    # machicolation: accent corbels one block out, stone parapet on top
    for (cx0_, cx1_, cz0_, cz1_, yy) in [(x0, x1, bz0, bz1, T)] + \
            [(tx0, tx1, tz0, bz0, TT) for tx0, tx1 in towers]:
        course(w, cx0_, cx1_, cz0_, cz1_, yy, a['stairs'])
        for x, z in perimeter(cx0_ - 1, cx1_ + 1, cz0_ - 1, cz1_ + 1):
            if w.get(x, yy + 1, z) is None:
                w.put(x, yy + 1, z, BODY)
        crenellate_sym(w, cx0_ - 1, cx1_ + 1, cz0_ - 1, cz1_ + 1, yy + 2)
    # hipped slate roof inside the body parapet
    S.pyramid_roof(w, x0, x1, bz0 + 1, bz1, T + 1, ROOF, SLATE)
    return dict(
        at=(xc, T, bz0 - 1), gate=(ax0, ax1, bz0, bz1), T=T, TT=TT, mid=mid, xc=xc,
        box=(x0, x1, tz0, bz1), walk=walk,
        accents=[('Arch voussoirs ({A})', (ax0 - 0.5, g + ARCH_H + 0.5, bz0), 'left'),
                 ('Keystone (chiseled)' if len(mid) == 1 else 'Keystones (chiseled, a pair)',
                  (xc, g + ARCH_H + 0.5, bz0), 'left'),
                 ('Springers ({B})', (ax1 + 0.5, g + ARCH_H - 0.4, bz0), 'right'),
                 ('Machicolation corbels ({A})', (xc, T + 0.7, bz0 - 1), 'right'),
                 ('Tower machicolations ({A})', (x0 + 1.5, TT + 0.7, tz0 - 1), 'left'),
                 ('Wall walk enters the upper floor (g+6)', (x0, walk + 1.5, cz0 + 2),
                  'left'),
                 ('Hipped slate roof', (xc + 3, T + 3.5, bz0 + GATE_D / 2), 'left')])


def crenellate_sym(w, x0, x1, z0, z1, y, mat=BODY):
    """Merlons on the rim of x0..x1, z0..z1 at y, counted from the nearer
    corner of each edge (corners solid, then every other block), so the
    pattern is mirror-symmetric on every edge whatever its length; an
    even-length edge gets a 2-wide merlon in its middle."""
    for x, z in perimeter(x0, x1, z0, z1):
        d = min(x - x0, x1 - x) if z in (z0, z1) else min(z - z0, z1 - z)
        if d % 2 == 0:
            w.put(x, y, z, mat)


def gatehouse_box(cx0, cz0):
    """Footprint (x0, x1, z0, z1) of the gatehouse in front wall cell (cx0, cz0)."""
    bz0 = cz0 + GATE_FRONT
    return (cx0 + GATE_X, cx0 + GATE_X + GATE_W - 1, cz0 - GATE_PROJECT, bz0 + GATE_D - 1)


# ---------------------------------------------------------------- great hall
def great_hall(w, cx0, cz0, g, p, door='+x'):
    """Great hall: accents as horizontal BANDS and WINDOW SURROUNDS.
    door: the gable that carries the double door ('+x' east, '-x' west)."""
    a, b = p['a'], p['b']
    x0, x1 = cx0 + 1, cx0 + HALL_L
    z0, z1 = cz0 + 1, cz0 + HALL_D
    top = g + HALL_H - 1
    S.box(w, x0, x1, z0, z1, g, top, BODY)
    w.clear(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1)        # no cap: open to the roof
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
    xd, sx = (x1, 1) if door == '+x' else (x0, -1)
    w.clear(xd, g, zm, xd, g + 1, zm + 1)
    w.door(xd, g, zm, DOOR, facing=door, hinge='right' if sx > 0 else 'left')
    w.door(xd, g, zm + 1, DOOR, facing=door, hinge='left' if sx > 0 else 'right')
    w.put(xd, g + 2, zm, FEATURE)
    w.put(xd, g + 2, zm + 1, FEATURE)
    w.put(xd + sx, g + 2, zm - 1, 'torch', wall='-x' if sx > 0 else '+x')
    w.put(xd + sx, g + 2, zm + 2, 'torch', wall='-x' if sx > 0 else '+x')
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
    xw = x0 + HALL_CHIMNEY_W                      # west stack, over the fire
    w.fill(xw, top + 1, z1 - 1, xw, ridge + 1, z1 - 1, BODY)
    w.put(xw, ridge + 2, z1 - 1, TRIM_SLAB)
    return dict(
        at=(x0 + 4.5, top, z0), top=top, ridge=ridge, box=(x0, x1, z0, z1),
        door=(xd, zm),
        accents=[('Sill band ({A})', (x0 + 11.5, g + 1.5, z0), 'right'),
                 ('Eaves band ({A})', (x0, top + 0.5, z0 + 2.5), 'left'),
                 ('Window surrounds ({A})', (x0 + HALL_WIN[0] + 1.5, g + 5.5, z0),
                  'left'),
                 ('Stone buttresses', (x0 + 4.5, g + 4.5, z0 - 1), 'left'),
                 ('Steep slate roof', (x0 + 6, ridge - 3, z0 + 2), 'left')])


# ---------------------------------------------------------------- foundations
def foundation(w, ground, cells, g, batter=None):
    """Spec foundations for wall pieces: every column of `cells` is built up
    in cobblestone from the terrain to g - 1 (plinth) or cut down to g (cut);
    ground is updated. batter = (dx, dz) outward step: below g - 4 the plinth
    steps out 1, below g - 8 out 2 (one step every BATTER_EVERY rows)."""
    cells = [(x, z) for x, z in cells if not any(
        (b := w.get(x, y, z)) is not None and b.name not in TERRAIN
        for y in range(g - 1, g + 2))]              # leave pieces already built alone
    for x, z in cells:
        gr = ground.get((x, z))
        if gr is None:
            continue
        if gr <= g:
            w.fill(x, gr - 1, z, x, g - 1, z, BASE)
        else:
            w.clear(x, g, z, x, gr - 1, z)
            w.put(x, g - 1, z, BASE)
        ground[(x, z)] = g
    if not batter:
        return
    have = set(cells)
    dx, dz = batter
    for x, z in cells:
        for k in (1, 2):
            px, pz = x + dx * k, z + dz * k
            if (px, pz) in have:
                break
            gr = ground.get((px, pz))
            top = g - 1 - BATTER_EVERY * k
            if gr is None or gr - 1 > top:
                break
            w.fill(px, gr - 1, pz, px, top, pz, BASE)


# ---------------------------------------------------------------- curtain + wall towers
_OUT = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
_INV = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
_VEC = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}


def frame(cx0, cz0, side):
    """Local frame of a wall cell side: (u, d) -> (x, z), with u along the side
    (0..15 in the cell, increasing with x or z) and d the depth from the
    cell's outer edge into the ward (0..WALL_THICK-1 is the curtain, negative
    is outside).
    Returns (to_xz, outward direction)."""
    if side == 'front':
        return (lambda u, d: (cx0 + u, cz0 + d)), '-z'
    if side == 'back':
        return (lambda u, d: (cx0 + u, cz0 + MOD_N - 1 - d)), '+z'
    if side == 'left':
        return (lambda u, d: (cx0 + d, cz0 + u)), '-x'
    return (lambda u, d: (cx0 + MOD_N - 1 - d, cz0 + u)), '+x'


MOD_N = 16                  # USER: module cell 16 x 16


def _bbox(pts):
    xs = [x for x, _ in pts]
    zs = [z for _, z in pts]
    return min(xs), max(xs), min(zs), max(zs)


def _inside(x, z, boxes):
    return any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in boxes)


def curtain(w, cx0, cz0, g, p, side='front', u0=0, u1=MOD_N - 1, skip=(), ground=None,
            rail=True):
    """Curtain segment on one side of wall cell (cx0, cz0): WALL_THICK (4)
    rows from the cell's outer edge (local 0..3, outer face on the cell edge),
    solid to the walk at g + 6. Row 0: field-side parapet with merlons on
    even blocks; rows 1..2: the 2-wide walk; row 3 (RAIL_ROW): the inner
    railing, a stone-brick wall block at walk level along the city face (v5,
    USER). Accent A ONLY on the coping. Columns u whose walk cell lies in a
    `skip` box (towers, gatehouse, buildings built into the wall) are left to
    that piece. A building that opens onto the walk (an 'abut' building's
    walk door or open loft) takes the railing out in front of that opening
    itself (wall_attached), so build the curtain first. With `ground`, builds
    its own plinth / cut and batter."""
    a = p['a']
    P, out = frame(cx0, cz0, side)
    walk = g + WALL_WALK
    us = [u for u in range(u0, u1 + 1) if not _inside(*P(u, WALK_ROWS[0]), skip)]
    if ground is not None:
        foundation(w, ground, [P(u, d) for u in us for d in range(WALL_THICK)], g,
                   batter=_VEC[out])
    for u in us:
        cols = [P(u, d) for d in range(WALL_THICK)]
        for x, z in cols:
            w.fill(x, g, z, x, walk - 1, z, BODY)
        fx, fz = cols[0]
        w.put(fx, g, fz, BASE)                                # cobble foot, field face
        along = fx if side in ('front', 'back') else fz
        w.put(fx, walk, fz, BODY)                             # parapet
        if along % 2 == 0:                                    # merlon + coping
            w.put(fx, walk + 1, fz, BODY)
            w.put(fx, walk + 2, fz, a['slab'])
        else:                                                 # crenel coping
            w.put(fx, walk + 1, fz, a['slab'])
        if rail:
            rx, rz = cols[RAIL_ROW]
            w.put(rx, walk, rz, RAIL)                         # inner railing (v5)
    if not us:
        return dict(walk=walk, accents=[])
    um = us[len(us) // 2]
    mx, mz = P(um, 0)
    rx, rz = P(um, RAIL_ROW)
    wx, wz = P(um, WALK_ROWS[1])
    return dict(
        at=(mx + 0.5, walk + 1, mz), walk=walk, us=us, rail=(rx + 0.5, walk + 0.6, rz + 0.5),
        accents=[('Coping on merlons and crenels ({A})', (mx + 0.5, walk + 2.3, mz),
                  'right'),
                 ('2-wide walk at g+6 (rows 1..2)', (wx + 0.5, walk, wz + 0.5), 'right'),
                 ('Inner railing: stone-brick wall on row 3', (rx + 0.5, walk + 0.6, rz + 0.5),
                  'left'),
                 ('Cobble foot + plinth (field face)', (mx + 0.5, g + 0.5, mz), 'left')])


def _tower_shell(w, box, gb, n, ladder_wall):
    """Hollow tower x0..x1, z0..z1 from gb: n storeys (walls to gb + 6n - 1),
    2-thick floors at every storey, the top one the roof deck; ladder inside."""
    x0, x1, z0, z1 = box
    top = gb + STOREY * n - 1
    S.box(w, x0, x1, z0, z1, gb, top, BODY)
    for k in range(1, n + 1):
        for y in slab_rows(gb, k):
            w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, FLOOR_MAT)
    # internal stair (ladder) in an inner corner, through every floor and the
    # deck slab, so it comes out on the deck
    lx, lz = {'-x': (x0 + 1, z0 + 1), '+x': (x1 - 1, z1 - 1),
              '-z': (x1 - 1, z0 + 1), '+z': (x0 + 1, z1 - 1)}[ladder_wall]
    for y in range(gb, top + 1):
        w.put(lx, y, lz, 'ladder', wall=ladder_wall)
    return top


def _walk_door(w, P, u, g_wall):
    walk = g_wall + WALL_WALK
    for d in WALK_ROWS:
        x, z = P(u, d)
        w.clear(x, walk, z, x, walk + WALK_DOOR_H - 1, z)


def corner_box(cx0, cz0, side, end, inn=CORNER_IN, out=CORNER_OUT):
    """Footprint of a corner tower at local -out..inn on both axes (v5 default
    -3..4; the 'wall outside the plots' layout uses -4..3, flush with the
    curtain's inner face, so the tower takes nothing from the plots)."""
    P, _ = frame(cx0, cz0, side)
    us = range(-out, inn + 1) if end == 'start' else \
        range(MOD_N - 1 - inn, MOD_N + out)
    return _bbox([P(u, d) for u in (us[0], us[-1]) for d in (-out, inn)])


def interval_box(cx0, cz0, side):
    P, _ = frame(cx0, cz0, side)
    return _bbox([P(u, d) for u in (MOD_N - 2, MOD_N - 2 + INTERVAL_W - 1)
                  for d in (-INTERVAL_OUT, WALL_THICK - 1)])


def corner_tower(w, walls, p, n=TOWER_STOREYS, ground=None, inn=CORNER_IN, proj=CORNER_OUT,
                 ground_door=True):
    """Corner tower 8 x 8 at a ward corner (v5): local -CORNER_OUT..CORNER_IN
    = -3..4 on both axes, so it projects 3 outward on both faces and its row 4
    stands 1 row proud of the curtain's inner face (row 3, the railing row);
    only its inner corner block (4, 4) meets the ward.
    walls = two (cx0, cz0, side, end, g) entries: the curtain segments that
    meet here ('start' / 'end' = which end of that cell side). The tower
    stands from the lower g; n storeys above it (deck at g_low + 6n). The
    walk of each wall passes through a 2 x 3 door at its own g + 6. The
    ground door (1 wide, at the lower g) is in the inner corner block, facing
    along the lower curtain's lane; a 1-block passage in the proud wall row
    leads to the stair landing. Accents (A): BASE BATTER (accent stair ring
    and base course) and MERLON CAPS. No secondary accent.
    inn / proj: the tower's extent at local -proj..inn (default -3..4). With
    ground_door=False (the 'wall outside the plots' layout, -4..3: the tower
    touches no plot, so a ground door would open onto the curtain) the tower
    is entered from the walk only; the ladder still runs down to its ground
    storey."""
    a = p['a']
    cx0, cz0, side, end, _ = walls[0]
    box = corner_box(cx0, cz0, side, end, inn, proj)
    x0, x1, z0, z1 = box
    gb = min(wl[4] for wl in walls)
    if ground is not None:
        foundation(w, ground, [(x, z) for x in range(x0 - 1, x1 + 2)
                               for z in range(z0 - 1, z1 + 2)], gb)
    out = frame(cx0, cz0, side)[1]
    top = _tower_shell(w, box, gb, n, out)
    # ground door: inner corner block (u = tower face, d = CORNER_IN) of the
    # lower wall's frame, facing along that wall's lane into the ward
    lc = next(wl for wl in walls if wl[4] == gb)
    LP, _ = frame(lc[0], lc[1], lc[2])
    luf = inn if lc[3] == 'start' else MOD_N - 1 - inn
    lst = 1 if lc[3] == 'start' else -1
    door_at = LP(luf, inn)
    step_in = LP(luf + lst, inn)               # first lane block in front of it
    inner = LP(luf + lst, inn + 1)             # the ward block diagonal to the inner corner
    # base batter (A): flush base course plus an accent stair ring one out
    band(w, x0, x1, z0, z1, gb, a['full'])
    for x, z in perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if w.get(x, gb, z) is not None or (x, z) == step_in or \
                (not ground_door and (x, z) == inner):
            continue
        f = '+z' if z == z0 - 1 else '-z' if z == z1 + 1 else '+x' if x == x0 - 1 else '-x'
        w.put(x, gb, z, a['stairs'], facing=f)
    # merlons with accent caps
    S.crenellate(w, x0, x1, z0, z1, top + 1)
    for x, z in perimeter(x0, x1, z0, z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, a['slab'])
    # walk doors
    doors = []
    for cx, cz, sd, en, gw in walls:
        P, _ = frame(cx, cz, sd)
        uf = inn if en == 'start' else MOD_N - 1 - inn    # tower face
        _walk_door(w, P, uf, gw)
        st_ = 1 if en == 'start' else -1          # point on the door's face toward the run
        dx_, dz_ = P(uf + 0.5 * st_, sum(WALK_ROWS) / 2)
        doors.append((dx_ + 0.5, gw + WALL_WALK + 1.5, dz_ + 0.5))
    # ground door, 1 wide, in the inner corner block; passage through the
    # proud wall row beside it to the landing (the ladder is elsewhere)
    lx, lz = door_at
    if ground_door:
        passage = LP(luf - lst, inn)
        for x, z in (door_at, passage):
            w.clear(x, gb, z, x, gb + 1, z)
        fdir = {(1, 'front'): '+x', (1, 'back'): '+x', (-1, 'front'): '-x',
                (-1, 'back'): '-x', (1, 'left'): '+z', (1, 'right'): '+z',
                (-1, 'left'): '-z', (-1, 'right'): '-z'}[(lst, lc[2])]
        w.door(door_at[0], gb, door_at[1], DOOR, facing=fdir, hinge='left')
        w.put(door_at[0], gb + 2, door_at[1], FEATURE)            # lintel stone
    # banner on the outermost face
    fx, fz = ((x0 + x1) // 2, z0 - 1) if out in ('-z',) else \
        ((x0 + x1) // 2, z1 + 1) if out == '+z' else \
        (x0 - 1, (z0 + z1) // 2) if out == '-x' else (x1 + 1, (z0 + z1) // 2)
    banner(w, fx, top - 2, fz, _INV[out])
    xc = (x0 + x1) / 2 + 0.5
    zc = (z0 + z1) / 2 + 0.5
    ox, oz = _VEC[out]
    face = (xc + ox * (x1 - x0 + 1) / 2, zc + oz * (z1 - z0 + 1) / 2)
    acc = [('Merlon caps ({A})', (x0 + 0.5, top + 2.5, z0), 'left'),
           ('Base batter + base course ({A})', (x0 + 2.5, gb + 0.5, z0 - 1), 'left'),
           ('Deck at g+12 (walls to g+11)', (x1 - 1.5, top + 1, z0 + 2), 'right'),
           ('Walk door 2 x 3 at g+6', doors[0], 'right')]
    if ground_door:
        acc.append(('Ground door 1 wide in the inner corner', (lx + 0.5, gb + 1, lz + 0.5),
                    'right'))
    return dict(
        at=(face[0], top - 3, face[1]), box=box, top=top, g=gb, doors=doors,
        ground_door=(lx + 0.5, gb + 1, lz + 0.5) if ground_door else None,
        lane=step_in if ground_door else None, accents=acc)


def interval_tower(w, cx0, cz0, side, g, p, ground=None, g_next=None):
    """Interval tower on the seam after cell (cx0, cz0) along `side`: 5 wide
    (local 14..15 of this cell + 0..2 of the next), 7 deep (local
    -3..WALL_THICK-1 = -3..3, projecting 3; its inner face flush with the
    curtain's inner face, so the railing runs up to it). Walls
    to g + 11, deck at g + 12 with plain merlons. The walk passes through
    2 x 3 doors on both sides; ground door on the ward side. Accents: A on
    the DOOR SURROUNDS (walk doors and ground door), B on a STRING COURSE at
    the deck (top wall row). g_next: the next segment's g when the curtain
    steps here (0 or +-6, spec); the tower then stands from the lower g and
    rises one storey more, so both walks meet it."""
    a, b = p['a'], p['b']
    g_next = g if g_next is None else g_next
    g_seg = (g, g_next)
    g = min(g_seg)
    n = TOWER_STOREYS + (max(g_seg) - g) // STOREY
    P, out = frame(cx0, cz0, side)
    box = interval_box(cx0, cz0, side)
    x0, x1, z0, z1 = box
    if ground is not None:
        foundation(w, ground, [(x, z) for x in range(x0, x1 + 1)
                               for z in range(z0, z1 + 1)], g, batter=_VEC[out])
    top = _tower_shell(w, box, g, n, out)
    band(w, x0, x1, z0, z1, g, BASE)
    band(w, x0, x1, z0, z1, top, b['full'])                  # string course (B)
    S.crenellate(w, x0, x1, z0, z1, top + 1)
    for x, z in perimeter(x0, x1, z0, z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, TRIM_SLAB)
    ua, ub = MOD_N - 2, MOD_N - 2 + INTERVAL_W - 1           # side faces
    for uf, gs in zip((ua, ub), g_seg):
        _walk_door(w, P, uf, gs)
        walk = gs + WALL_WALK
        # surround (A): jamb on the parapet row and head over the door
        jx, jz = P(uf, 0)
        for y in range(walk, walk + WALK_DOOR_H):
            w.put(jx, y, jz, a['full'])
        for d in (0, 1, 2):
            hx, hz = P(uf, d)
            w.put(hx, walk + WALK_DOOR_H, hz, a['full'])
    # ground door, 2 wide, centred on the inner face, with an accent surround
    um = ua + INTERVAL_W // 2
    for u in (um - 1, um):
        x, z = P(u, WALL_THICK - 1)
        w.clear(x, g, z, x, g + 1, z)
    fdir = _INV[out]
    for u, hinge in ((um - 1, 'left'), (um, 'right')):
        x, z = P(u, WALL_THICK - 1)
        w.door(x, g, z, DOOR, facing=fdir, hinge=hinge)
    for u in (um - 2, um + 1):
        for y in (g, g + 1):
            x, z = P(u, WALL_THICK - 1)
            w.put(x, y, z, a['full'])
    for u in range(um - 2, um + 2):
        x, z = P(u, WALL_THICK - 1)
        w.put(x, g + 2, z, a['full'])
    ox, oz = _VEC[out]
    fx, fz = P(um, -INTERVAL_OUT)
    banner(w, fx + ox, top - 2, fz + oz, _INV[out])
    dx_, dz_ = P(ua, 1)
    gx, gz = P(um, WALL_THICK - 1)
    walk = g_seg[0] + WALL_WALK
    return dict(
        at=(fx + 0.5, top - 3, fz + 0.5), box=box, top=top, g=g, n=n,
        accents=[('Walk-door surround ({A})', (dx_ + 0.5, walk + WALK_DOOR_H + 0.5, dz_ + 0.5),
                  'left'),
                 ('String course at the deck ({B})', (fx + 0.5, top + 0.5, fz), 'right'),
                 ('Plain merlons, stone caps', (x1 - 0.5, top + 2, z0), 'right'),
                 ('Ground door, ward side ({A} surround)', (gx + 0.5, g + 1, gz + 0.5),
                  'right')])


# ---------------------------------------------------------------- chapel
# ---------------------------------------------------------------- wall-attached buildings
# A building whose back stands in or against the curtain instead of free in
# the ward (catalog.md, "Wall-attached buildings"). Reusable by any module
# (short tower house here; the stable thread's stable next).
WALL_MODES = {'into': 0, 'abut': WALL_THICK}   # depth d of the building's back wall
ATTACH_ROT = {'back': (1, 0, 0, 1), 'front': (-1, 0, 0, -1),    # (a, b, c, e): canonical
              'right': (0, 1, -1, 0), 'left': (0, -1, 1, 0)}    # (x, z) -> (ax + bz, cx + ez)


def wall_attached_g(g_wall, walk_storey=1):
    """Walking level g of a wall-attached building so that its storey
    `walk_storey` walks at the curtain's walk (g_wall + 6). walk_storey=1
    (default) puts g at the curtain's own g, the first floor on the walk."""
    return g_wall + WALL_WALK - STOREY * walk_storey


def _attach_map(cx0, cz0, side, u0, W, D, mode):
    """Block map canonical (x, z) -> world (x, z), and the rotation."""
    P, _ = frame(cx0, cz0, side)
    d0 = WALL_MODES[mode]
    flip_u = side in ('front', 'right')

    def f(x, z):
        u = u0 + (W - 1 - x if flip_u else x)
        return P(u, d0 + D - 1 - z)
    return f, ATTACH_ROT[side]


def wall_attached_box(cx0, cz0, side, u0, W, D, mode='into'):
    """World footprint (x0, x1, z0, z1) of a W x D wall-attached building on
    `side` of wall cell (cx0, cz0), spanning local u0 .. u0 + W - 1 along the
    side (it may run past 15 into the next cell). mode 'into': back wall on
    the curtain's field face (local d 0 .. D-1; it replaces the curtain rows
    there, so pass this box in the curtain's `skip`), so it protrudes
    D - WALL_THICK into the plot. mode 'abut': back wall against the inner
    face (d WALL_THICK .. D + WALL_THICK - 1 = 4 .. D+3); the curtain stays
    whole."""
    f, _ = _attach_map(cx0, cz0, side, u0, W, D, mode)
    return _bbox([f(0, 0), f(W - 1, D - 1)])


def _rot_dir(v, rot):
    if v not in _VEC:
        return v
    a, b, c, e = rot
    dx, dz = _VEC[v]
    r = (a * dx + b * dz, c * dx + e * dz)
    return next(k for k, vv in _VEC.items() if vv == r)


def wall_attached(w, cx0, cz0, side, u0, g_wall, build, W, D, mode='into',
                  walk_storey=1, walk_door=True, ground=None, rail_gap=None):
    """Build a wall-attached building.

    Inputs: the wall cell (cx0, cz0) and its curtain `side`; u0, the first
    local column along that side; g_wall, that curtain segment's g (walk at
    g_wall + 6); `build(tw, g)`, a builder that draws the building into a
    scratch World in CANONICAL orientation: footprint x 0..W-1, z 0..D-1,
    ward face (front) at z = 0, back wall (curtain side) at z = D-1, ground
    walking level g, returning an info dict in those coordinates. The kit
    turns it so the back faces the curtain (a rotation, so doors, stairs and
    chimneys keep their hands; the canonical +x / -x walls become the two
    walls along the curtain's run).

    What it does: g = wall_attached_g(g_wall, walk_storey), so storey
    `walk_storey` floors at the walk; with `ground`, a foundation under the
    footprint (cut / plinth, batter on the field side). mode 'into': the
    building replaces the curtain over its width (build the curtain with
    wall_attached_box in `skip`), its back wall is the field face and the
    walk runs THROUGH the walk storey: 2 x 3 walk doors in both end walls on
    the walk rows (local d 1..2). mode 'abut': the curtain stays whole; one
    2 x 3 door from the walk into the back wall at walk level (walk_door=
    False for low buildings whose roof stays under the walk, like a lean-to).

    Railing (v5): the curtain's inner railing (row 3, at the walk) would stand
    between the walk and anything an 'abut' building opens onto it, so the
    kit takes it out there: in front of the 2 x 3 walk door, and over
    `rail_gap` = (xa, xb), a canonical x range of the building that is open
    to the walk, or a list of such ranges (the stable's loft doors). Build the
    curtain before the building. Elsewhere the railing stays, also along a
    building whose roof stays under the walk. 'into' buildings replace the
    railing row with their own walls; the walk doors in their end walls are
    on the walk rows 1..2, beside it.
    Returns the builder's info with every point turned into world
    coordinates, plus box, g, walk, walk_doors and mode."""
    g = wall_attached_g(g_wall, walk_storey)
    walk = g_wall + WALL_WALK
    tw = _World()
    info = build(tw, g) or {}
    doors = []
    if walk_door and mode == 'into':
        for x in (0, W - 1):                       # walk rows d 1..2 -> z D-2, D-3
            tw.clear(x, walk, D - 1 - 2, x, walk + WALK_DOOR_H - 1, D - 1 - 1)
            doors.append((x + 0.5, walk + 1.5, D - 1 - 1.0))
        for x in range(0, W):                      # walk floor solid through the storey
            for z in (D - 3, D - 2):
                if tw.get(x, walk - 1, z) is None:
                    tw.put(x, walk - 1, z, FLOOR_MAT)
    elif walk_door:
        xm = W // 2
        tw.clear(xm - 1, walk, D - 1, xm, walk + WALK_DOOR_H - 1, D - 1)
        doors.append((xm, walk + 1.5, D - 0.5))
    f, rot = _attach_map(cx0, cz0, side, u0, W, D, mode)
    a, b, c, e = rot
    box = _bbox([f(0, 0), f(W - 1, D - 1)])
    if ground is not None:
        foundation(w, ground, [(x, z) for x in range(box[0], box[1] + 1)
                               for z in range(box[2], box[3] + 1)], g,
                   batter=_VEC[frame(cx0, cz0, side)[1]])
    for (x, y, z), blk in tw.items():
        props = dict(blk.props)
        for k in ('facing', 'wall'):
            if k in props:
                props[k] = _rot_dir(props[k], rot)
        if 'axis' in props and b != 0:
            props['axis'] = {'x': 'z', 'z': 'x'}.get(props['axis'], props['axis'])
        if 'corner' in props:
            props['corner'] = (props['corner'][0], _rot_dir(props['corner'][1], rot))
        X, Z = f(x, z)
        w.put(X, y, Z, blk.name, **props)

    def pt(q):
        x, y, z = q
        X, Z = f(0, 0)
        dx, dz = x - 0.5, z - 0.5
        return (X + a * dx + b * dz + 0.5, y, Z + c * dx + e * dz + 0.5)
    out = dict(info)
    for k in ('at', 'door'):
        if k in out and out[k] is not None:
            out[k] = pt(out[k])
    out['accents'] = [(t.replace('+x wall', 'side wall'), pt(q) if q else q, sd)
                      for t, q, sd in info.get('accents', [])]
    # railing out in front of what opens onto the walk ('abut' only)
    rail_open = []
    if mode == 'abut':
        xs = set()
        if walk_door:
            xs |= {W // 2 - 1, W // 2}
        gaps = [] if rail_gap is None else (
            [rail_gap] if isinstance(rail_gap[0], int) else list(rail_gap))
        for xa, xb in gaps:
            xs |= set(range(xa, xb + 1))
        for x in sorted(xs):
            X, Z = f(x, D)                         # canonical z D = curtain row d0 - 1
            b = w.get(X, walk, Z)
            if b is not None and b.name == RAIL:
                w.remove(X, walk, Z)
            rail_open.append((X, Z))
    out.update(box=box, g=g, walk=walk, walk_doors=[pt(q) for q in doors], mode=mode,
               side=side, rail_open=rail_open)
    return out


def wall_tower_house(w, cx0, cz0, side, u0, g_wall, p, size=SHORT, mode='into',
                     walk_storey=1, door='-z', ground=None):
    """Tower house attached to the curtain (wall_attached): back wall on the
    curtain, ground door into the ward ('-z' = the ward face, '-x' = the side
    wall to the left as seen from the ward), chimney on the canonical +x
    side wall (never the curtain side). With the default mode 'into' and
    walk_storey 1 the tower stands at the curtain's g and the walk passes
    through its first floor; the crown and turrets stay above the parapet."""
    def build(tw, g):
        return tower_house(tw, -TOWER_OFF[0], -TOWER_OFF[1], g, p, size, door=door)
    return wall_attached(w, cx0, cz0, side, u0, g_wall, build, size['W'], size['D'],
                         mode=mode, walk_storey=walk_storey, ground=ground)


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
    w.clear(nx0 + 1, ntop, nz0 + 1, nx1 - 1, ntop, nz1 - 1)   # no cap: open to the roof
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
    # door from the nave into the tower: through the nave's east wall and the
    # tower's west face at the tower's middle row (2 thick), chiseled lintel
    mid, midz = tx0 + n // 2, tz0 + n // 2
    w.clear(nx1, g, midz, tx0, g + 1, midz)
    w.door(tx0, g, midz, DOOR, facing='-x', hinge='left')
    w.put(tx0, g + 2, midz, FEATURE)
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
    'curtain': (curtain, (1, 1), 'Curtain segment (one cell side)'),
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
DRESSING = {'ladder', 'oak_fence', 'lantern', 'torch', 'red_banner', 'blue_banner', 'hay_block',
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
