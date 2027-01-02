"""Block shapes -> textured quads.

A shape function takes (world, pos, block, material, camera) and yields Quads
in world space. Most shapes are unions of axis-aligned boxes; textures are
mapped Minecraft-style from block-local coordinates, so a slab shows the
bottom half of its texture, a stair step the matching quarter, etc.

Add a shape by writing a function and registering it in SHAPES.
"""
from __future__ import annotations

from .lazy import lazy_module

np = lazy_module('numpy')   # imported on first use (lazy.py): the viewer's hand_boxes imports this module

from .world import DIRS


class Quad:
    """Parallelogram p0 + s*e1 + t*e2 (s,t in [0,1]) with texture rect uv.

    s runs along texture u (left->right), t along texture v (top->bottom).
    """
    __slots__ = ('p0', 'e1', 'e2', 'tex', 'uv', 'normal', 'emissive', 'outline',
                 'translucent', 'two_sided', 'glow', 'ao', 'sprite')

    def __init__(self, p0, e1, e2, tex, uv=(0, 0, 1, 1), normal=None, emissive=0.0,
                 outline=True, translucent=False, two_sided=False, glow=None):
        self.p0 = np.asarray(p0, float)
        self.e1 = np.asarray(e1, float)
        self.e2 = np.asarray(e2, float)
        self.tex = tex
        self.uv = uv
        self.normal = normal          # '+x', '-z', ... or None for sprites
        self.emissive = emissive
        self.outline = outline
        self.translucent = translucent
        self.two_sided = two_sided
        self.glow = glow
        self.ao = None                # (s0, s1, t0, t1) edges next to a solid block
        self.sprite = False           # built along the camera's screen right (billboard)


def full_neighbor(world, pos, d):
    """True if the neighbour in direction d is a full opaque block."""
    from .palette import material
    dx, dy, dz = DIRS[d]
    n = world.get(pos[0] + dx, pos[1] + dy, pos[2] + dz)
    if n is None:
        return False
    m = material(n.name)
    if n.get('shape', m.shape) not in ('full', 'lava') or not m.opaque:
        return False
    return True


def box(world, pos, mat, b, lo, hi, tex=None, face_tex=None, emissive=0.0, flip_u=False,
        cull=True, outline=None, skip=()):
    """Quads for an axis-aligned box lo..hi in block-local units (0..1).

    Faces lying on the block boundary are culled when the neighbour there is a
    full opaque block. `tex` overrides the material texture for all faces;
    `face_tex` maps face keys to texture arrays.
    """
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    bx, by, bz = pos
    o = np.array([bx, by, bz], float)
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    faces = {
        # key: (p0, e1, e2, uv, on_boundary)
        '-z': ((x0, y1, z0), (dx, 0, 0), (0, -dy, 0), (x0, 1 - y1, x1, 1 - y0), z0 == 0),
        '+z': ((x1, y1, z1), (-dx, 0, 0), (0, -dy, 0), (1 - x1, 1 - y1, 1 - x0, 1 - y0), z1 == 1),
        '-x': ((x0, y1, z1), (0, 0, -dz), (0, -dy, 0), (1 - z1, 1 - y1, 1 - z0, 1 - y0), x0 == 0),
        '+x': ((x1, y1, z0), (0, 0, dz), (0, -dy, 0), (z0, 1 - y1, z1, 1 - y0), x1 == 1),
        '+y': ((x0, y1, z1), (dx, 0, 0), (0, 0, -dz), (x0, 1 - z1, x1, 1 - z0), y1 == 1),
        '-y': ((x0, y0, z0), (dx, 0, 0), (0, 0, dz), (x0, z0, x1, z1), y0 == 0),
    }
    out = []
    full_box = tuple(lo) == (0, 0, 0) and tuple(hi) == (1, 1, 1)
    for key, (p0, e1, e2, uv, edge) in faces.items():
        if key in skip:
            continue
        if cull and edge and full_neighbor(world, pos, key):
            continue
        if face_tex and key in face_tex:
            t = face_tex[key]
        elif tex is not None:
            t = tex
        else:
            t = mat.texture(key)
        if flip_u:
            uv = (uv[2], uv[1], uv[0], uv[3])
        q = Quad(o + p0, e1, e2, t, uv, key, emissive,
                 mat.outline if outline is None else outline, mat.translucent)
        if full_box:
            q.ao = _ao_flags(world, pos, key, e1, e2)
        out.append(q)
    return out


def _solid(world, x, y, z):
    from .palette import material
    b = world.get(x, y, z)
    if b is None:
        return False
    m = material(b.name)
    return m.opaque and b.get('shape', m.shape) in ('full', 'lava', 'slab', 'stairs')


def _ao_flags(world, pos, key, e1, e2):
    """Which edges of a full-block face touch a solid block standing in front
    of the face (the inside corner of a recess or a ledge)."""
    n = np.array(DIRS[key])
    out = []
    for vec in (e1, e2):
        d = np.sign(np.asarray(vec, float)).astype(int)
        for sgn in (-1, 1):
            q = np.array(pos) + n + sgn * d
            out.append(_solid(world, *q))
    s0, s1, t0, t1 = out[0], out[1], out[2], out[3]
    return (s0, s1, t0, t1)


def billboard(camera, center, w, h, tex, emissive=0.0, glow=None):
    """A camera-facing upright sprite quad (used for flames)."""
    r = camera.right_world()
    c = np.asarray(center, float)
    p0 = c - r * (w / 2) + np.array([0, h / 2, 0])
    q = Quad(p0, r * w, (0, -h, 0), tex, (0, 0, 1, 1), None, emissive,
             outline=False, two_sided=True, glow=glow)
    q.sprite = True
    return q


# ------------------------------------------------------------------ shapes
def _rotated(mat, key):
    """Material face texture turned 90 degrees (cached), for lying logs."""
    ck = 'rot90:' + key
    if ck not in mat._cache:
        mat._cache[ck] = np.ascontiguousarray(np.rot90(mat.texture(key)))
    return mat._cache[ck]


def _axis_tex(mat, axis):
    """face_tex for a pillar block (log, barrel) lying along `axis` ('x' or
    'z'): the end texture on the two faces across the axis, the side texture
    turned so its grain runs along the axis on the other four."""
    end = mat.texture('+y')
    side, rot = mat.texture('+x'), _rotated(mat, '+x')
    if axis == 'x':
        return {'+x': end, '-x': end, '+y': rot, '-y': rot, '+z': rot, '-z': rot}
    return {'+z': end, '-z': end, '+y': side, '-y': side, '+x': rot, '-x': rot}


def s_full(world, pos, b, mat, cam):
    """Full block. axis='x' or 'z' lays a pillar block (log, barrel) on its side."""
    axis = b.get('axis')
    ft = _axis_tex(mat, axis) if axis in ('x', 'z') else None
    return box(world, pos, mat, b, (0, 0, 0), (1, 1, 1), emissive=mat.emissive, face_tex=ft)


def s_slab(world, pos, b, mat, cam):
    if b.get('half', 'bottom') == 'top':
        return box(world, pos, mat, b, (0, .5, 0), (1, 1, 1))
    return box(world, pos, mat, b, (0, 0, 0), (1, .5, 1))


def _half_box(facing):
    """(lo, hi) of the half-block on the `facing` side, full height range 0..1."""
    return {
        '+z': ((0, 0, .5), (1, 1, 1)), '-z': ((0, 0, 0), (1, 1, .5)),
        '+x': ((.5, 0, 0), (1, 1, 1)), '-x': ((0, 0, 0), (.5, 1, 1)),
    }[facing]


_PERP = {'+x': ('-z', '+z'), '-x': ('+z', '-z'), '+z': ('+x', '-x'), '-z': ('-x', '+x')}


def _stair_at(world, pos, d):
    from .palette import material
    dx, dy, dz = DIRS[d]
    n = world.get(pos[0] + dx, pos[1] + dy, pos[2] + dz)
    if n is None:
        return None
    m = material(n.name)
    return n if n.get('shape', m.shape) == 'stairs' else None


def stair_shape(world, pos, b):
    """Corner shape of a stair, following Minecraft's auto-connect rule.

    Returns ('straight', None), ('outer', side) or ('inner', side), where
    side is the perpendicular direction the corner turns toward. An explicit
    corner=('outer'|'inner', side) property overrides the automatic result.
    """
    if b.get('corner'):
        return tuple(b.get('corner'))
    facing = b.get('facing', '+z')
    half = b.get('half', 'bottom')

    def can_take(d):
        n = _stair_at(world, pos, d)
        return n is None or n.get('facing', '+z') != facing or n.get('half', 'bottom') != half

    behind = _stair_at(world, pos, facing)
    if behind is not None and behind.get('half', 'bottom') == half:
        bf = behind.get('facing', '+z')
        if bf in _PERP[facing] and can_take(OPP[bf]):
            return ('outer', bf)
    front = _stair_at(world, pos, OPP[facing])
    if front is not None and front.get('half', 'bottom') == half:
        ff = front.get('facing', '+z')
        if ff in _PERP[facing] and can_take(ff):
            return ('inner', ff)
    return ('straight', None)


OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z', '+y': '-y', '-y': '+y'}


def _xz_range(d):
    """(x-range, z-range) of the half of a cell on side d."""
    return {'+x': ((.5, 1), (0, 1)), '-x': ((0, .5), (0, 1)),
            '+z': ((0, 1), (.5, 1)), '-z': ((0, 1), (0, .5))}[d]


def s_stairs(world, pos, b, mat, cam):
    """Stairs. `facing` is the side of the tall back (the way you walk up),
    as in Minecraft. half='bottom' is a normal stair, 'top' upside-down.
    Corners (inner/outer) are formed automatically from neighbouring stairs
    like in the game, or forced with corner=('outer'|'inner', side).
    """
    facing = b.get('facing', '+z')
    top = b.get('half', 'bottom') == 'top'
    kind, side = stair_shape(world, pos, b)
    (fx, fz) = _xz_range(facing)
    parts = []
    if kind == 'straight':
        parts = [(fx, fz)]
    elif kind == 'outer':
        sx, sz = _xz_range(side)
        parts = [((max(fx[0], sx[0]), min(fx[1], sx[1])), (max(fz[0], sz[0]), min(fz[1], sz[1])))]
    else:  # inner: back half plus the quarter on `side` at the front
        sx, sz = _xz_range(side)
        ox, oz = _xz_range(OPP[facing])
        parts = [(fx, fz),
                 ((max(ox[0], sx[0]), min(ox[1], sx[1])), (max(oz[0], sz[0]), min(oz[1], sz[1])))]
    if top:
        q = box(world, pos, mat, b, (0, .5, 0), (1, 1, 1))
        ylo, yhi, skip = 0, .5, ('+y',)
    else:
        q = box(world, pos, mat, b, (0, 0, 0), (1, .5, 1))
        ylo, yhi, skip = .5, 1, ('-y',)
    for (xr, zr) in parts:
        q += box(world, pos, mat, b, (xr[0], ylo, zr[0]), (xr[1], yhi, zr[1]), skip=skip)
    return q


DOOR_T = 3 / 16


def s_door(world, pos, b, mat, cam):
    """Thin door panel flush with its `facing` side of the cell."""
    facing = b.get('facing', '-z')
    half = b.get('half', 'lower')
    face = mat.texture(half)
    edge = mat.texture('side')
    if b.get('open'):
        # swing 90 degrees onto the hinge side
        hinge_right = b.get('hinge', 'left') == 'right'
        facing = {('-z', False): '-x', ('-z', True): '+x', ('+z', False): '+x',
                  ('+z', True): '-x', ('-x', False): '+z', ('-x', True): '-z',
                  ('+x', False): '-z', ('+x', True): '+z'}[(facing, hinge_right)]
    t = DOOR_T
    lo, hi = {'-z': ((0, 0, 0), (1, 1, t)), '+z': ((0, 0, 1 - t), (1, 1, 1)),
              '-x': ((0, 0, 0), (t, 1, 1)), '+x': ((1 - t, 0, 0), (1, 1, 1))}[facing]
    big = {'-z', '+z'} if facing in ('-z', '+z') else {'-x', '+x'}
    ft = {k: (face if k in big else edge) for k in DIRS}
    # the handle stands on the side away from the hinge: the texture's u is
    # turned round with the hinge, and once more on a right-handed camera
    # (which turns every texture round, see render._raster_quad), so the
    # handle stays opposite the hinge as the door's geometry is drawn
    flip = (b.get('hinge', 'left') == 'right') == bool(cam is None or cam.mirrored)
    return box(world, pos, mat, b, lo, hi, face_tex=ft, flip_u=flip, cull=False)


def _wall_offset(b, amount):
    w = b.get('wall')
    if not w:
        return np.zeros(3)
    return np.array(DIRS[w], float) * amount


def s_candle(world, pos, b, mat, cam):
    """Small candle; with wall='<dir>' it sits on a bracket against that wall."""
    off = _wall_offset(b, 0.30)
    q = []
    if b.get('wall'):
        # bracket arm from the wall to under the candle
        w = b.get('wall')
        d = np.array(DIRS[w], float)
        c = np.array([.5, .2, .5]) + off
        lo = np.minimum(c - .09, np.where(d > 0, 1, np.where(d < 0, 0, c - .09)))
        hi = np.maximum(c + .09, np.where(d > 0, 1, np.where(d < 0, 0, c + .09)))
        lo[1], hi[1] = .14, .22
        q += box(world, pos, mat, b, tuple(lo), tuple(hi), tex=mat.texture('bracket'), cull=False)
        y0 = .22
    else:
        y0 = 0
    c = np.array([.5, 0, .5]) + off
    lo = (c[0] - .07, y0, c[2] - .07)
    hi = (c[0] + .07, y0 + .38, c[2] + .07)
    q += box(world, pos, mat, b, lo, hi, cull=False, outline=True)
    if b.get('lit', True):
        ctr = np.array(pos, float) + (c[0], y0 + .38 + .11, c[2])
        q.append(billboard(cam, ctr, .16, .24, mat.texture('flame'), 1.0, glow=mat.emissive))
    return q


def s_torch(world, pos, b, mat, cam):
    off = _wall_offset(b, 0.32)
    c = np.array([.5, 0, .5]) + off
    y0 = .2 if b.get('wall') else 0
    q = box(world, pos, mat, b, (c[0] - .06, y0, c[2] - .06), (c[0] + .06, y0 + .6, c[2] + .06),
            cull=False)
    ctr = np.array(pos, float) + (c[0], y0 + .6 + .14, c[2])
    q.append(billboard(cam, ctr, .26, .32, mat.texture('flame'), 1.0, glow=mat.emissive))
    return q


def s_lantern(world, pos, b, mat, cam):
    hang = b.get('hanging', False)
    y0 = .3 if hang else 0
    q = box(world, pos, mat, b, (.31, y0, .31), (.69, y0 + .45, .69), emissive=0.8, cull=False)
    q += box(world, pos, mat, b, (.37, y0 + .45, .37), (.63, y0 + .56, .63),
             tex=mat.texture('cap'), cull=False)
    for qq in q[:6]:
        qq.glow = None
    if q:
        ctr = np.array(pos, float) + (.5, y0 + .22, .5)
        q.append(billboard(cam, ctr, 0.01, 0.01, mat.texture('all'), 1.0, glow=mat.emissive))
    return q


# campfire parts in 16ths, for facing '+z' / '-z' (as the game's model: the
# bottom logs run front to back, the upper logs cross on top of them):
# (lo, hi, axis the log runs along, kind). Facing '+x' / '-x' swaps x and z.
# Shared with the 3D viewer (export.state_boxes).
CAMPFIRE_PARTS = [((1, 0, 0), (5, 4, 16), 'z', 'log'),        # bottom logs
                  ((11, 0, 0), (15, 4, 16), 'z', 'log'),
                  ((0, 3, 1), (16, 7, 5), 'x', 'log'),        # upper logs
                  ((0, 3, 11), (16, 7, 15), 'x', 'log'),
                  ((5, 0, 0), (11, 1, 16), 'z', 'ember')]     # the ember log between
CAMPFIRE_FIRE_CENTRE = (.5, .5)     # (x, z) where the two fire planes cross
CAMPFIRE_FIRE_WIDTH = 14.4 / 16     # across each fire plane, as in the game's model


def campfire_parts(facing='-z'):
    """CAMPFIRE_PARTS turned to `facing`, in block units: [(lo, hi, axis, kind)]."""
    out = []
    for lo, hi, ax, kind in CAMPFIRE_PARTS:
        lo, hi = tuple(v / 16 for v in lo), tuple(v / 16 for v in hi)
        if facing in ('+x', '-x'):
            lo, hi, ax = (lo[2], lo[1], lo[0]), (hi[2], hi[1], hi[0]), 'z' if ax == 'x' else 'x'
        out.append((lo, hi, ax, kind))
    return out


# rows of the campfire log sheet (blockrender/textures.py, "campfire")
_LOG_ROWS = {'outer': 0, 'top': 4, 'inner': 8}


def _campfire_log(world, pos, mat, lo, hi, ax, tex, glow):
    """One campfire log: bark along its length (outer side and top), the
    sheet's inner rows on the faces toward the fire and underneath (ember
    cracks, glowing a little), end grain on its two ends."""
    o = np.array(pos, float)
    lo, hi = np.array(lo, float), np.array(hi, float)
    a = 0 if ax == 'x' else 2                     # axis index the log runs along
    c = 2 - a                                     # the horizontal axis across it
    q = []
    for key, (p0, e1, e2) in _box_faces(lo, hi).items():
        n = DIRS[key]
        k = {'+x': 0, '-x': 0, '+y': 1, '-y': 1, '+z': 2, '-z': 2}[key]
        if k == a:                                # an end: 4 x 4 end grain
            uv, part = (0, 12 / 16, 4 / 16, 1), 'end'
        else:
            if k == 1:
                part = 'top' if n[1] > 0 else 'inner'
            else:                                 # a side: toward the fire or away
                mid = (lo[c] + hi[c]) / 2
                part = 'inner' if (n[c] > 0) == (mid < .5) else 'outer'
            # lay the face out with u along the log, as the sheet is drawn
            ea = np.zeros(3); ea[a] = hi[a] - lo[a]
            other = (e1 if abs(e1[a]) < 1e-9 else e2)
            p0 = np.array(p0, float)
            if np.dot(e1, ea) < 0 or np.dot(e2, ea) < 0:
                p0 = p0 - ea
            r = _LOG_ROWS[part]
            e1, e2 = ea, np.asarray(other, float)
            uv = (lo[a], r / 16, hi[a], (r + 4) / 16)
        on_edge = {'+x': hi[0] == 1, '-x': lo[0] == 0, '+y': hi[1] == 1, '-y': lo[1] == 0,
                   '+z': hi[2] == 1, '-z': lo[2] == 0}[key]
        if on_edge and full_neighbor(world, pos, key):
            continue
        qq = Quad(o + p0, e1, e2, tex, uv, key, outline=mat.outline)
        if part == 'inner':
            qq.emissive, qq.glow = .35, glow
        q.append(qq)
    return q


def _box_faces(lo, hi):
    """The six faces of box lo..hi: {key: (p0, e1, e2)} as box() lays them out."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    return {'-z': ((x0, y1, z0), (dx, 0, 0), (0, -dy, 0)),
            '+z': ((x1, y1, z1), (-dx, 0, 0), (0, -dy, 0)),
            '-x': ((x0, y1, z1), (0, 0, -dz), (0, -dy, 0)),
            '+x': ((x1, y1, z0), (0, 0, dz), (0, -dy, 0)),
            '+y': ((x0, y1, z1), (dx, 0, 0), (0, 0, -dz)),
            '-y': ((x0, y0, z0), (dx, 0, 0), (0, 0, dz))}


def crossed_quads(pos, center, width, y0, y1, tex, emissive=0.0, glow=None):
    """Two upright double-sided quads crossed in an X along the cell's
    diagonals (fixed in the world, unlike a billboard): `width` across each,
    from y0 to y1 in block units, centred on `center` (x, z). For crossed
    sprites such as campfire flames; the texture is alpha-tested."""
    o = np.array(pos, float)
    cx, cz = center
    d = width / 2 / np.sqrt(2)
    h = y1 - y0
    return [Quad(o + (cx - d, y1, cz - d), (2 * d, 0, 2 * d), (0, -h, 0), tex, emissive=emissive,
                 outline=False, two_sided=True, glow=glow),
            Quad(o + (cx + d, y1, cz - d), (-2 * d, 0, 2 * d), (0, -h, 0), tex, emissive=emissive,
                 outline=False, two_sided=True, glow=glow)]


def s_campfire(world, pos, b, mat, cam):
    """Campfire, as the game's model: two bottom logs on the ground, two
    upper logs crossing on top of them (which pair is on top follows
    `facing`), an ember log on the ground between, and fire on two crossed
    planes, the logs' inner faces and the embers glowing a little. A
    campfire always burns: a `lit` property is ignored."""
    facing = b.get('facing', '-z')
    log = mat.texture('log')
    q = []
    for lo, hi, ax, kind in campfire_parts(facing):
        if kind == 'ember':
            q += box(world, pos, mat, b, lo, hi, tex=mat.texture('ember'), emissive=.6)
        else:
            q += _campfire_log(world, pos, mat, lo, hi, ax, log, .35)
    # the fire: two crossed planes as wide as the logs, a block high, as in the game
    q += crossed_quads(pos, CAMPFIRE_FIRE_CENTRE, CAMPFIRE_FIRE_WIDTH, 1 / 16, 17 / 16,
                       mat.texture('fire'), 1.0, glow=mat.emissive)
    # smoke=N (render only, not exported): N soft puffs rising over the fire;
    # smoke_lift=H starts them H blocks higher (a fire under a chimney: the
    # puffs leave the stack's top, not the hearth)
    lift = float(b.get('smoke_lift', 0))
    for k in range(int(b.get('smoke', 0))):
        s = .6 + .1 * k
        c = np.array(pos, float) + (.5 + .1 * np.sin(k * 1.7), 1.1 + lift + .5 * k, .5)
        p = billboard(cam, c, s, s, mat.texture('smoke'))
        p.translucent = True
        q.append(p)
    return q


def _connects(world, pos, d, kinds):
    from .palette import material
    dx, dy, dz = DIRS[d]
    n = world.get(pos[0] + dx, pos[1] + dy, pos[2] + dz)
    if n is None:
        return False
    m = material(n.name)
    if m.shape == 'fence_gate' and 'fence_gate' in kinds:
        # as in the game, a gate joins only the neighbours in its own line: a closed gate
        # running along x (facing +z / -z) links to its -x / +x sides, and vice versa
        f = n.get('facing')
        ax = n.get('axis', 'z' if f in ('+x', '-x') else 'x')
        return (ax == 'x') == (d in ('+x', '-x'))
    return m.shape in kinds or (m.shape == 'full' and m.opaque)


def s_wall(world, pos, b, mat, cam):
    q = box(world, pos, mat, b, (.25, 0, .25), (.75, 1, .75))
    for d, (lo, hi) in {'-x': ((0, 0, .31), (.25, .81, .69)), '+x': ((.75, 0, .31), (1, .81, .69)),
                        '-z': ((.31, 0, 0), (.69, .81, .25)), '+z': ((.31, 0, .75), (.69, .81, 1))}.items():
        if _connects(world, pos, d, ('wall', 'fence_gate')):
            q += box(world, pos, mat, b, lo, hi)
    return q


def s_pane(world, pos, b, mat, cam):
    t0, t1 = 7 / 16, 9 / 16
    con = {d: _connects(world, pos, d, ('pane',)) for d in ('-x', '+x', '-z', '+z')}
    if not any(con.values()):
        axis = b.get('axis', 'x')
        con = {'-x': axis == 'x', '+x': axis == 'x', '-z': axis == 'z', '+z': axis == 'z'}
    q = box(world, pos, mat, b, (t0, 0, t0), (t1, 1, t1), cull=False)
    arms = {'-x': ((0, 0, t0), (t0, 1, t1)), '+x': ((t1, 0, t0), (1, 1, t1)),
            '-z': ((t0, 0, 0), (t1, 1, t0)), '+z': ((t0, 0, t1), (t1, 1, 1))}
    for d, (lo, hi) in arms.items():
        if con[d]:
            q += box(world, pos, mat, b, lo, hi, cull=False)
    return q


def s_fence(world, pos, b, mat, cam):
    """Fence: a thin post plus two rails toward neighbouring fences or full blocks."""
    q = box(world, pos, mat, b, (.375, 0, .375), (.625, 1, .625))
    rails = {'-x': ((0, .4375), (.375, .5625)), '+x': ((.625, 1), (.4375, .5625)),
             '-z': ((.4375, .5625), (0, .375)), '+z': ((.4375, .5625), (.625, 1))}
    for d, (xr, zr) in rails.items():
        if _connects(world, pos, d, ('fence', 'fence_gate')):
            for y0, y1 in ((.375, .5625), (.75, .9375)):
                q += box(world, pos, mat, b, (xr[0], y0, zr[0]), (xr[1], y1, zr[1]))
    return q


def s_cross(world, pos, b, mat, cam):
    """Plant sprite: two crossed vertical quads (alpha-tested texture)."""
    o = np.array(pos, float)
    # the upper half of a 2-tall plant draws its 'upper' texture (falls back to 'all')
    t = mat.texture('upper') if b.get('half') == 'upper' else mat.texture('all')
    h = float(b.get('height', 1.0))
    e = mat.emissive                     # crystal sprites may glow faintly
    return [Quad(o + (0, h, 0), (1, 0, 1), (0, -h, 0), t, emissive=e, outline=False,
                 two_sided=True),
            Quad(o + (1, h, 0), (-1, 0, 1), (0, -h, 0), t, emissive=e, outline=False,
                 two_sided=True)]


def s_carpet(world, pos, b, mat, cam):
    """Carpet: a 1/16-thick layer on the floor."""
    return box(world, pos, mat, b, (0, 0, 0), (1, 1 / 16, 1))


def _turn(lo, hi, facing):
    """Map a box given for facing '+z' (local u = x, w = z) to another facing,
    turning about the cell centre."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    if facing == '+z':
        return lo, hi
    if facing == '-z':
        return (1 - x1, y0, 1 - z1), (1 - x0, y1, 1 - z0)
    if facing == '+x':
        return (z0, y0, 1 - x1), (z1, y1, 1 - x0)
    return (1 - z1, y0, x0), (1 - z0, y1, x1)          # '-x'


def s_bed(world, pos, b, mat, cam):
    """One half of a bed (see World.bed). `facing` points from the foot to
    the head; part='head' gets the headboard and pillow."""
    facing = b.get('facing', '+z')
    head = b.get('part', 'foot') == 'head'
    frame, pillow = mat.texture('frame'), mat.texture('pillow')
    parts = [(((0, 3 / 16, 0), (1, 9 / 16, 1)), None)]
    legs = [(0, 0), (13 / 16, 0)] if not head else [(0, 13 / 16), (13 / 16, 13 / 16)]
    for (lx, lz) in legs:
        parts.append((((lx, 0, lz), (lx + 3 / 16, 3 / 16, lz + 3 / 16)), frame))
    if head:
        parts.append((((0, 0, 14 / 16), (1, 13 / 16, 1)), frame))          # headboard
        parts.append((((2 / 16, 9 / 16, 8 / 16), (14 / 16, 11 / 16, 14 / 16)), pillow))
    q = []
    for (lo, hi), tex in parts:
        lo, hi = _turn(lo, hi, facing)
        q += box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
    return q


def s_chest(world, pos, b, mat, cam):
    """Chest: a slightly inset box; the latch face is on the `facing` side."""
    facing = b.get('facing', '-z')
    ft = {k: mat.texture('front' if k == facing else k) for k in DIRS}
    return box(world, pos, mat, b, (1 / 16, 0, 1 / 16), (15 / 16, 14 / 16, 15 / 16), face_tex=ft,
               cull=False)


TRAP_T = 3 / 16


def s_trapdoor(world, pos, b, mat, cam):
    """Trapdoor: closed it lies flat at the bottom (half='bottom') or top of
    the cell; open=True stands it against its `facing` side (like a door)."""
    t = TRAP_T
    if b.get('open'):
        lo, hi = {'-z': ((0, 0, 0), (1, 1, t)), '+z': ((0, 0, 1 - t), (1, 1, 1)),
                  '-x': ((0, 0, 0), (t, 1, 1)), '+x': ((1 - t, 0, 0), (1, 1, 1))}[
            b.get('facing', '-z')]
    elif b.get('half', 'bottom') == 'top':
        lo, hi = (0, 1 - t, 0), (1, 1, 1)
    else:
        lo, hi = (0, 0, 0), (1, t, 1)
    return box(world, pos, mat, b, lo, hi)


# armour stand parts (lo, hi, texture key), given for a stand looking -z;
# shared with the 3D viewer (export.hand_boxes)
ARMOR_STAND_PARTS = [((.12, 0, .12), (.88, 1 / 16, .88), 'stand'),        # base plate
                     ((.3, 1 / 16, .44), (.42, .85, .56), 'stand'),       # legs
                     ((.58, 1 / 16, .44), (.7, .85, .56), 'stand'),
                     ((.24, .8, .36), (.76, 1.42, .64), 'all'),           # breastplate
                     ((.08, .9, .42), (.24, 1.36, .58), 'all'),           # arms
                     ((.76, .9, .42), (.92, 1.36, .58), 'all'),
                     ((.34, 1.46, .34), (.66, 1.82, .66), 'all')]         # helmet


def s_armor_stand(world, pos, b, mat, cam):
    """Armour stand wearing plate: about 2 blocks tall (leave the cell above
    empty). `facing` is the way it looks."""
    facing = b.get('facing', '-z')
    face = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[facing]
    q = []
    for lo, hi, key in ARMOR_STAND_PARTS:
        lo, hi = _turn(lo, hi, face)
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture(key), cull=False)
    return q


def s_banner(world, pos, b, mat, cam):
    """Wall banner: a cloth panel hanging flat against the `wall` side of
    its cell, two blocks tall (it hangs down through the cell below), with
    a dark hanging bar at the top. Textures 'upper' and 'lower'."""
    w = b.get('wall', '+z')
    t0, t1 = 0.03, 0.10                  # distance of the cloth from the wall
    a0, a1 = 0.08, 0.92                  # cloth width across the wall
    def span(lo, hi):
        if w in ('+z', '-z'):
            z0, z1 = (1 - t1, 1 - t0) if w == '+z' else (t0, t1)
            return (a0, lo, z0), (a1, hi, z1)
        x0, x1 = (1 - t1, 1 - t0) if w == '+x' else (t0, t1)
        return (x0, lo, a0), (x1, hi, a1)
    x, y, z = pos
    q = box(world, pos, mat, b, *span(0, .9), tex=mat.texture('upper'), cull=False)
    q += box(world, (x, y - 1, z), mat, b, *span(.05, 1), tex=mat.texture('lower'),
             cull=False)
    lo, hi = span(.9, 1)
    if w in ('+z', '-z'):
        lo, hi = (0.02, lo[1], lo[2] - 0.02), (0.98, hi[1], hi[2])
    else:
        lo, hi = (lo[0] - 0.02, lo[1], 0.02), (hi[0], hi[1], 0.98)
    q += box(world, pos, mat, b, lo, hi, tex=mat.texture('bar'), cull=False)
    return q


def s_enchanting_table(world, pos, b, mat, cam):
    """Enchanting table: a 12/16-tall block (obsidian sides, red cover on
    top) with a small open book floating above it."""
    q = box(world, pos, mat, b, (0, 0, 0), (1, 12 / 16, 1), cull=False)
    q += box(world, pos, mat, b, (.3, .86, .36), (.7, .92, .64), tex=mat.texture('book'),
             cull=False)
    return q


def s_bell(world, pos, b, mat, cam):
    """Bell hanging under a timber beam at the top of its cell. The beam runs
    along `axis` ('x' or 'z') across the whole cell; the bell is a crown,
    a body and a wider lip."""
    beam = mat.texture('beam')
    if b.get('axis', 'x') == 'x':
        q = box(world, pos, mat, b, (0, .84, .38), (1, 1, .62), tex=beam, cull=False)
    else:
        q = box(world, pos, mat, b, (.38, .84, 0), (.62, 1, 1), tex=beam, cull=False)
    for lo, hi in (((.42, .74, .42), (.58, .84, .58)),        # crown / yoke strap
                   ((.26, .3, .26), (.74, .74, .74)),         # body
                   ((.2, .14, .2), (.8, .3, .8))):            # lip
        q += box(world, pos, mat, b, lo, hi, cull=False)
    return q


def s_lectern(world, pos, b, mat, cam):
    """Lectern: base plate, square post and a book rest on top ('top' face)."""
    q = box(world, pos, mat, b, (0, 0, 0), (1, 2 / 16, 1), cull=False)
    q += box(world, pos, mat, b, (.3, 2 / 16, .3), (.7, .78, .7), cull=False)
    q += box(world, pos, mat, b, (.06, .78, .06), (.94, .94, .94), cull=False)
    return q


def s_crop(world, pos, b, mat, cam):
    """Crop rows: four vertical sprite planes in a '#' (like farm crops),
    `height` (default 0.6) tall."""
    o = np.array(pos, float)
    t = mat.texture('all')
    h = float(b.get('height', 0.6))
    q = []
    for u in (.25, .75):
        q.append(Quad(o + (0, h, u), (1, 0, 0), (0, -h, 0), t, outline=False, two_sided=True))
        q.append(Quad(o + (u, h, 0), (0, 0, 1), (0, -h, 0), t, outline=False, two_sided=True))
    return q


def s_front(world, pos, b, mat, cam):
    """Full block whose `facing` side shows the 'front' texture (beehive,
    furnace-like blocks)."""
    f = b.get('facing', '-z')
    return box(world, pos, mat, b, (0, 0, 0), (1, 1, 1), face_tex={f: mat.texture('front')})


def s_fence_gate(world, pos, b, mat, cam):
    """Fence gate. `axis` ('x' or 'z') is the direction the closed gate runs
    along (it connects to fences on those sides); or give `facing`, the way
    it opens ('+z'/'-z': the gate runs along x). open=True swings both
    leaves back against the posts."""
    f = b.get('facing')                # facing (the way it opens) also sets the axis
    ax = b.get('axis', 'z' if f in ('+x', '-x') else 'x')
    def bx(u0, u1, y0, y1, w0, w1):            # u along the gate, w across it
        if ax == 'x':
            return box(world, pos, mat, b, (u0, y0, w0), (u1, y1, w1), cull=False)
        return box(world, pos, mat, b, (w0, y0, u0), (w1, y1, u1), cull=False)
    w0, w1 = .4375, .5625
    q = bx(0, .125, .3125, 1, w0, w1) + bx(.875, 1, .3125, 1, w0, w1)
    if b.get('open'):
        for u0, u1 in ((0, .125), (.875, 1)):
            for y0, y1 in ((.375, .5625), (.75, .9375)):
                q += bx(u0, u1, y0, y1, w1, 1)
            q += bx(u0, u1, .375, .9375, .875, 1)
        return q
    for y0, y1 in ((.375, .5625), (.75, .9375)):
        q += bx(.125, .875, y0, y1, w0, w1)
    q += bx(.375, .5, .375, .9375, w0, w1) + bx(.5, .625, .375, .9375, w0, w1)
    return q


def _vessel(world, pos, b, mat, wall, floor, fill_key, level):
    """Open-topped box: 4 walls `wall` thick, a floor, contents at `level`."""
    q = []
    w = wall
    for lo, hi in (((0, floor, 0), (1, 1, w)), ((0, floor, 1 - w), (1, 1, 1)),
                   ((0, floor, w), (w, 1, 1 - w)), ((1 - w, floor, w), (1, 1, 1 - w))):
        q += box(world, pos, mat, b, lo, hi, cull=False)
    q += box(world, pos, mat, b, (0, 0, 0), (1, floor, 1), cull=False,
             skip=('+y',) if fill_key else ())
    if fill_key and fill_key in mat.tex:
        q += box(world, pos, mat, b, (w, floor, w), (1 - w, level, 1 - w),
                 tex=mat.texture(fill_key), cull=False, outline=False)
    return q


def s_composter(world, pos, b, mat, cam):
    """Composter: slatted open box, compost filled to `level` (default .8)."""
    lv = float(b.get('level', .8))
    if lv >= 1:                       # game-style level 1..3
        lv = {1: 9 / 16, 2: 12 / 16}.get(int(lv), 15 / 16)
    return _vessel(world, pos, b, mat, 2 / 16, 2 / 16, 'fill', lv)


def s_cauldron(world, pos, b, mat, cam):
    """Cauldron (or composter): open box with 2/16 walls; level 0..3 of the
    'water', 'potion' or 'compost' texture (fill=...)."""
    t = 2 / 16
    side, inner = mat.texture('side'), mat.texture('inner')
    q = []
    for lo, hi in (((0, 0, 0), (1, 1, t)), ((0, 0, 1 - t), (1, 1, 1)),
                   ((0, 0, t), (t, 1, 1 - t)), ((1 - t, 0, t), (1, 1, 1 - t))):
        q += box(world, pos, mat, b, lo, hi, tex=side)
    q += box(world, pos, mat, b, (t, 3 / 16, t), (1 - t, 4 / 16, 1 - t), tex=inner, cull=False)
    lv = int(b.get('level', 3 if mat.name.startswith('water_') else 0))
    if lv:
        h = {1: 9 / 16, 2: 12 / 16}.get(lv, 15 / 16)
        q += box(world, pos, mat, b, (t, 4 / 16, t), (1 - t, h, 1 - t),
                 tex=mat.texture(b.get('fill', 'water')), cull=False, outline=False)
    return q


def s_ladder(world, pos, b, mat, cam):
    """Ladder: a flat rail-and-rung panel against the `wall` side of its cell
    (default '+z'), drawn two-sided with an alpha-tested texture."""
    w = b.get('wall', '+z')
    e = 1 / 16
    o = np.array(pos, float)
    t = mat.texture('all')
    p0, e1 = {'+z': ((0, 1, 1 - e), (1, 0, 0)), '-z': ((1, 1, e), (-1, 0, 0)),
              '+x': ((1 - e, 1, 1), (0, 0, -1)), '-x': ((e, 1, 0), (0, 0, 1))}[w]
    return [Quad(o + p0, e1, (0, -1, 0), t, outline=False, two_sided=True)]


def s_hopper(world, pos, b, mat, cam):
    """Hopper: wide bowl on top, narrow body, spout pointing `facing`
    ('down' or a side '+x' '-x' '+z' '-z'), as in the game."""
    iron, inside = mat.texture('all'), mat.texture('top')
    ft = {'+y': inside}
    q = box(world, pos, mat, b, (0, 10 / 16, 0), (1, 1, 1), face_tex=ft)
    q += box(world, pos, mat, b, (4 / 16, 4 / 16, 4 / 16), (12 / 16, 10 / 16, 12 / 16), tex=iron,
             cull=False)
    f = b.get('facing', 'down')
    if f == 'down':
        q += box(world, pos, mat, b, (6 / 16, 0, 6 / 16), (10 / 16, 4 / 16, 10 / 16), tex=iron,
                 cull=False)
    else:
        q += _boxes(world, pos, b, mat, [((6 / 16, 4 / 16, 12 / 16), (10 / 16, 8 / 16, 1), iron)], f)
    return q


def _vessel_walls(world, pos, b, mat, w, y0, y1):
    q = []
    for lo, hi in (((0, y0, 0), (1, y1, w)), ((0, y0, 1 - w), (1, y1, 1)),
                   ((0, y0, w), (w, y1, 1 - w)), ((1 - w, y0, w), (1, y1, 1 - w))):
        q += box(world, pos, mat, b, lo, hi, cull=False)
    return q


# farm animals as low-poly block figures, in block units, facing +z (head at
# +z). Each part: (texture key, (u0, y0, w0), (u1, y1, w1)); u across, w along.
ANIMALS = {
    'cow': [('body', (.05, .7, -.25), (.95, 1.45, 1.05)),
            ('head', (.2, 1.05, 1.05), (.8, 1.6, 1.45)),
            ('face', (.32, 1.08, 1.45), (.68, 1.3, 1.5)),
            ('horn', (.12, 1.5, 1.2), (.24, 1.68, 1.3)),
            ('horn', (.76, 1.5, 1.2), (.88, 1.68, 1.3)),
            ('leg', (.1, 0, -.2), (.35, .7, .05)), ('leg', (.65, 0, -.2), (.9, .7, .05)),
            ('leg', (.1, 0, .75), (.35, .7, 1.0)), ('leg', (.65, 0, .75), (.9, .7, 1.0))],
    'sheep': [('body', (.08, .55, -.15), (.92, 1.25, .95)),
              ('head', (.28, .9, .95), (.72, 1.35, 1.3)),
              ('leg', (.15, 0, -.1), (.35, .55, .1)), ('leg', (.65, 0, -.1), (.85, .55, .1)),
              ('leg', (.15, 0, .7), (.35, .55, .9)), ('leg', (.65, 0, .7), (.85, .55, .9))],
    'pig': [('body', (.12, .35, -.1), (.88, .9, 1.0)),
            ('head', (.2, .4, 1.0), (.8, .95, 1.4)),
            ('face', (.36, .5, 1.4), (.64, .7, 1.48)),
            ('leg', (.18, 0, -.05), (.38, .35, .15)), ('leg', (.62, 0, -.05), (.82, .35, .15)),
            ('leg', (.18, 0, .75), (.38, .35, .95)), ('leg', (.62, 0, .75), (.82, .35, .95))],
    'chicken': [('body', (.3, .25, .25), (.7, .62, .75)),
                ('head', (.38, .55, .62), (.62, .92, .82)),
                ('face', (.42, .7, .82), (.58, .78, .94)),
                ('horn', (.44, .56, .82), (.56, .68, .88)),
                ('leg', (.38, 0, .45), (.44, .25, .51)), ('leg', (.56, 0, .45), (.62, .25, .51))],
    'horse': [('body', (.08, .95, -.4), (.92, 1.7, 1.1)),
              ('head', (.28, 1.45, 1.0), (.72, 2.05, 1.35)),
              ('head', (.3, 1.55, 1.35), (.7, 1.9, 1.7)),
              ('face', (.38, 2.05, 1.0), (.62, 2.25, 1.3)),
              ('face', (.4, .95, -.55), (.6, 1.55, -.4)),
              ('leg', (.12, 0, -.35), (.34, .95, -.13)), ('leg', (.66, 0, -.35), (.88, .95, -.13)),
              ('leg', (.12, 0, .8), (.34, .95, 1.02)), ('leg', (.66, 0, .8), (.88, .95, 1.02))],
    # a bee hovers: small striped body, dark face, two pale wings
    'bee': [('body', (.36, .55, .3), (.64, .8, .7)),
            ('face', (.38, .57, .7), (.62, .78, .76)),
            ('wing', (.18, .8, .42), (.46, .83, .62)), ('wing', (.54, .8, .42), (.82, .83, .62))],
}
# a villager stands two blocks tall: robe, arms folded across the front, head and nose
ANIMALS['villager'] = [('body', (.25, 0, .35), (.75, 1.35, .65)),
                       ('leg', (.2, .75, .6), (.8, 1.0, .8)),
                       ('head', (.28, 1.35, .3), (.72, 1.9, .7)),
                       ('face', (.44, 1.42, .7), (.56, 1.62, .8))]
ANIMALS['black_sheep'] = ANIMALS['sheep']     # same figure, black wool coat
for _c in ('light_gray', 'gray', 'brown', 'red', 'orange', 'yellow', 'lime', 'green', 'cyan',
           'light_blue', 'blue', 'purple', 'magenta', 'pink'):
    ANIMALS[f'{_c}_sheep'] = ANIMALS['sheep']  # the dyed sheep: same figure, own coat


def s_animal(world, pos, b, mat, cam):
    """Farm animal drawn as a few textured boxes (kind = the material's
    'kind' texture key set; parts in ANIMALS). `facing` = where the head
    points. The figure may overhang its cell a little, like a real mob."""
    kind = b.get('kind') or mat.name
    f = b.get('facing', '+z')
    q = []
    for key, (u0, y0, w0), (u1, y1, w1) in ANIMALS[kind]:
        if f == '+z':
            lo, hi = (u0, y0, w0), (u1, y1, w1)
        elif f == '-z':
            lo, hi = (1 - u1, y0, 1 - w1), (1 - u0, y1, 1 - w0)
        elif f == '+x':
            lo, hi = (w0, y0, 1 - u1), (w1, y1, 1 - u0)
        else:
            lo, hi = (1 - w1, y0, u0), (1 - w0, y1, u1)
        tex = mat.texture(key) if key in mat.tex else mat.texture('body')
        q += box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
    return q


def s_log_pile(world, pos, b, mat, cam):
    """Stacked logs lying along `axis` ('x' or 'z'): the 'end' texture
    (log ends) on the two faces across the axis, 'side' (bark) elsewhere."""
    ax = b.get('axis', 'x')
    ends = ('-x', '+x') if ax == 'x' else ('-z', '+z')
    return box(world, pos, mat, b, (0, 0, 0), (1, 1, 1),
               face_tex={k: mat.texture('end') for k in ends})


def s_chopping_block(world, pos, b, mat, cam):
    """Chopping block: a short log stump (log 'side' / 'top' textures) with
    an axe bedded in its top (handle 'handle', head 'head')."""
    q = []
    for lo, hi, key in CHOPPING_BLOCK_PARTS:
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture(key) if key else None, cull=False)
    return q


# chopping block parts (lo, hi, texture key; None = the block's own faces),
# shared with the 3D viewer
CHOPPING_BLOCK_PARTS = [((.1, 0, .1), (.9, .62, .9), None),               # stump
                        ((.47, .62, .3), (.55, 1.05, .38), 'handle'),
                        ((.44, .55, .38), (.58, .8, .62), 'head')]


def s_pot(world, pos, b, mat, cam):
    """Flower pot, optionally with a `plant` (a block name; its 'all'
    texture is drawn as a small cross sprite in the pot)."""
    from .palette import material
    q = []
    for lo, hi in (((5 / 16, 0, 5 / 16), (11 / 16, 6 / 16, 6 / 16)),
                   ((5 / 16, 0, 10 / 16), (11 / 16, 6 / 16, 11 / 16)),
                   ((5 / 16, 0, 6 / 16), (6 / 16, 6 / 16, 10 / 16)),
                   ((10 / 16, 0, 6 / 16), (11 / 16, 6 / 16, 10 / 16))):
        q += box(world, pos, mat, b, lo, hi, cull=False)
    q += box(world, pos, mat, b, (6 / 16, 4 / 16, 6 / 16), (10 / 16, 5 / 16, 10 / 16),
             tex=material('dirt').texture('all'), cull=False)
    plant = b.get('plant')
    if plant:
        t = material(plant).texture('all')
        o = np.array(pos, float)
        h, a, c = .8, 2 / 16, 14 / 16
        top = 5 / 16 + h
        q += [Quad(o + (a, top, a), (c - a, 0, c - a), (0, -h, 0), t, outline=False,
                   two_sided=True),
              Quad(o + (c, top, a), (a - c, 0, c - a), (0, -h, 0), t, outline=False,
                   two_sided=True)]
    return q


# ------------------------------------------------------------------ working blocks
def _boxes(world, pos, b, mat, parts, facing='+z'):
    """parts: [(lo, hi, texture or None)] given for facing '+z'; turned to
    `facing` about the cell centre."""
    q = []
    for lo, hi, tex in parts:
        lo, hi = _turn(lo, hi, facing)
        q += box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
    return q


def s_oriented(world, pos, b, mat, cam):
    """Full block with a 'front' texture on its `facing` side (smoker,
    loom, dispenser). lit=True uses 'front_lit' and glows a little."""
    facing = b.get('facing', '-z')
    lit = b.get('lit', False) and 'front_lit' in mat.tex
    ft = {facing: mat.texture('front_lit' if lit else 'front')}
    q = box(world, pos, mat, b, (0, 0, 0), (1, 1, 1), face_tex=ft)
    if lit:
        for qq in q:
            if qq.normal == facing:
                qq.emissive = 0.5
                qq.glow = mat.emissive
    return q


def s_brewing_stand(world, pos, b, mat, cam):
    """Brewing stand: blaze-rod post on three base plates, a bottle on each."""
    base, rod, bottle = mat.texture('base'), mat.texture('rod'), mat.texture('bottle')
    parts = [((7 / 16, 0, 7 / 16), (9 / 16, 14 / 16, 9 / 16), rod)]
    for (x0, z0) in ((9 / 16, 5 / 16), (1 / 16, 1 / 16), (1 / 16, 9 / 16)):
        parts.append(((x0, 0, z0), (x0 + 6 / 16, 2 / 16, z0 + 6 / 16), base))
        parts.append(((x0 + 1.5 / 16, 2 / 16, z0 + 1.5 / 16),
                      (x0 + 4.5 / 16, 8 / 16, z0 + 4.5 / 16), bottle))
    return _boxes(world, pos, b, mat, parts)


def s_item_frame(world, pos, b, mat, cam):
    """Item frame on the `wall` side of its cell (wall='-y' lies flat on the
    block below, e.g. a barrel lid), showing icon `item` (a texture key
    'item:<name>' of the material, else a block's own face: a block item,
    such as cobblestone). item='map' fills the frame with a map, like a
    filled map in the game."""
    w = b.get('wall', '+z')
    th = 1 / 16
    a0, a1 = 2 / 16, 14 / 16
    item = b.get('item')
    if item == 'map':
        a0, a1 = 0, 1
    if w == '-y':
        lo, hi = (a0, 0, a0), (a1, th, a1)
    elif w in ('+z', '-z'):
        z0, z1 = (1 - th, 1) if w == '+z' else (0, th)
        lo, hi = (a0, a0, z0), (a1, a1, z1)
    else:
        x0, x1 = (1 - th, 1) if w == '+x' else (0, th)
        lo, hi = (x0, a0, a0), (x1, a1, a1)
    q = box(world, pos, mat, b, lo, hi, tex=mat.texture('map' if item == 'map' else 'frame'),
            cull=False)
    if item and item != 'map':
        icon = _item_icon(mat, item)
        o = np.array(pos, float)
        s0, s1 = 3 / 16, 13 / 16
        e = s1 - s0
        off = th + 0.01
        if w == '-y':
            q.append(Quad(o + (s0, off, s1), (e, 0, 0), (0, 0, -e),
                          icon, outline=False, two_sided=True))
            return q
        if w == '+z':
            p0, e1 = (s0, s1, 1 - off), (e, 0, 0)
        elif w == '-z':
            p0, e1 = (s1, s1, off), (-e, 0, 0)
        elif w == '+x':
            p0, e1 = (1 - off, s1, s1), (0, 0, -e)
        else:
            p0, e1 = (off, s1, s0), (0, 0, e)
        q.append(Quad(o + p0, e1, (0, -e, 0), icon, outline=False, two_sided=True))
    return q


def _item_icon(mat, item):
    """The texture an item frame shows for `item`: its icon, else the block's own side face."""
    try:
        return mat.texture('item:' + item)
    except KeyError:
        from .palette import material
        return material(item).texture('side')


def s_anvil(world, pos, b, mat, cam):
    """Anvil with its long top along `axis` ('x' or 'z')."""
    parts = [((2 / 16, 0, 2 / 16), (14 / 16, 4 / 16, 14 / 16), None),
             ((4 / 16, 4 / 16, 5 / 16), (12 / 16, 10 / 16, 11 / 16), None),
             ((0, 10 / 16, 3 / 16), (1, 1, 13 / 16), None)]
    return _boxes(world, pos, b, mat, parts, '+z' if b.get('axis', 'x') == 'x' else '+x')


def s_grindstone(world, pos, b, mat, cam):
    """Grindstone: stone wheel between two wooden legs along `axis`."""
    wheel, leg = mat.texture('wheel'), mat.texture('leg')
    parts = [((4 / 16, 4 / 16, 2 / 16), (12 / 16, 1, 14 / 16), wheel),
             ((0, 0, 6 / 16), (2 / 16, 12 / 16, 10 / 16), leg),
             ((14 / 16, 0, 6 / 16), (1, 12 / 16, 10 / 16), leg),
             ((2 / 16, 7 / 16, 7 / 16), (4 / 16, 10 / 16, 9 / 16), leg),
             ((12 / 16, 7 / 16, 7 / 16), (14 / 16, 10 / 16, 9 / 16), leg)]
    return _boxes(world, pos, b, mat, parts, '+z' if b.get('axis', 'x') == 'x' else '+x')


def s_cake(world, pos, b, mat, cam):
    return box(world, pos, mat, b, (1 / 16, 0, 1 / 16), (15 / 16, 8 / 16, 15 / 16), cull=False)


def s_lever(world, pos, b, mat, cam):
    """Lever on the `wall` side of its cell (default '+z'): a small cobble
    base plate on the wall and a handle tilted up out of it (on=True tilts
    it down)."""
    w = b.get('wall', '+z')
    th = 3 / 16
    up = not b.get('on', False)
    base = {'+z': ((5 / 16, 4 / 16, 1 - th), (11 / 16, 12 / 16, 1)),
            '-z': ((5 / 16, 4 / 16, 0), (11 / 16, 12 / 16, th)),
            '+x': ((1 - th, 4 / 16, 5 / 16), (1, 12 / 16, 11 / 16)),
            '-x': ((0, 4 / 16, 5 / 16), (th, 12 / 16, 11 / 16))}[w]
    q = box(world, pos, mat, b, *base, tex=mat.texture('base'), cull=False)
    d = np.array(DIRS[w], float)
    h = mat.texture('handle')
    # handle: three short steps out from the plate and up (or down)
    for k in range(3):
        c = np.array([.5, .5, .5]) + d * (.5 - th - (k + .5) * .1)
        c[1] = .5 + (1 if up else -1) * (k + .5) * .1
        lo, hi = c - (.04, .06, .04), c + (.04, .06, .04)
        q += box(world, pos, mat, b, tuple(lo), tuple(hi), tex=h, cull=False)
    return q


def s_chain(world, pos, b, mat, cam):
    """Chain: a thin vertical run of iron links through the cell (hangs a
    lantern or a chandelier from a beam)."""
    q = []
    for k in range(4):
        y0 = k / 4
        if k % 2:
            q += box(world, pos, mat, b, (.44, y0, .47), (.56, y0 + .25, .53), cull=False)
        else:
            q += box(world, pos, mat, b, (.47, y0, .44), (.53, y0 + .25, .56), cull=False)
    return q


def s_hanging_sign(world, pos, b, mat, cam):
    """Ceiling hanging sign: a board hanging on two chains from the block
    above (a fence arm or a beam). `facing` is the side the board's face
    looks toward: '+x' / '-x' boards stand across the x axis (in the y-z
    plane), '+z' / '-z' boards across the z axis."""
    across_x = b.get('facing', '+z') in ('+x', '-x')
    chain = mat.texture('chain')
    q = []
    if across_x:
        q += box(world, pos, mat, b, (.44, .08, .06), (.56, .62, .94), cull=False)
        for c in (.2, .8):
            q += box(world, pos, mat, b, (.47, .62, c - .03), (.53, 1, c + .03), tex=chain,
                     cull=False, outline=False)
    else:
        q += box(world, pos, mat, b, (.06, .08, .44), (.94, .62, .56), cull=False)
        for c in (.2, .8):
            q += box(world, pos, mat, b, (c - .03, .62, .47), (c + .03, 1, .53), tex=chain,
                     cull=False, outline=False)
    return q


def s_wall_sign(world, pos, b, mat, cam):
    """Wall sign: a board 2/16 thick flat on the `wall` side of its cell
    (default '+z'), full width, from 4.5/16 to 12.5/16 up, as the game's;
    its face looks away from the wall."""
    w = b.get('wall', '+z')
    th, y0, y1 = 2 / 16, 4.5 / 16, 12.5 / 16
    if w in ('+z', '-z'):
        z0, z1 = (1 - th, 1) if w == '+z' else (0, th)
        lo, hi = (0, y0, z0), (1, y1, z1)
    else:
        x0, x1 = (1 - th, 1) if w == '+x' else (0, th)
        lo, hi = (x0, y0, 0), (x1, y1, 1)
    return box(world, pos, mat, b, lo, hi, cull=False)


SHAPES = {
    'full': s_full, 'lava': s_full, 'slab': s_slab, 'stairs': s_stairs, 'door': s_door,
    'candle': s_candle, 'torch': s_torch, 'lantern': s_lantern, 'campfire': s_campfire,
    'wall': s_wall, 'pane': s_pane, 'fence': s_fence, 'cross': s_cross,
    'carpet': s_carpet, 'bed': s_bed, 'chest': s_chest, 'trapdoor': s_trapdoor,
    'armor_stand': s_armor_stand,
    'banner': s_banner, 'enchanting_table': s_enchanting_table, 'bell': s_bell,
    'lectern': s_lectern,
    'crop': s_crop, 'front': s_front, 'fence_gate': s_fence_gate, 'composter': s_composter,
    'cauldron': s_cauldron, 'animal': s_animal, 'ladder': s_ladder, 'hopper': s_hopper,
    'log_pile': s_log_pile, 'chopping_block': s_chopping_block, 'pot': s_pot,
    'oriented': s_oriented, 'brewing_stand': s_brewing_stand, 'item_frame': s_item_frame,
    'anvil': s_anvil, 'grindstone': s_grindstone, 'cake': s_cake,
    'lever': s_lever, 'chain': s_chain, 'hanging_sign': s_hanging_sign,
    'wall_sign': s_wall_sign,
}


def block_quads(world, pos, b, cam):
    from .palette import material
    mat = material(b.name)
    shape = b.get('shape', mat.shape)
    if mat.shape == 'full' and shape == 'full':
        # fast path: fully enclosed blocks emit nothing
        pass
    return SHAPES[shape](world, pos, b, mat, cam)


def _ax(b, lo, hi):
    """Swap x and z of a box given for axis 'x' when the block's axis is 'z'."""
    if b.get('axis', 'x') == 'z':
        return (lo[2], lo[1], lo[0]), (hi[2], hi[1], hi[0])
    return lo, hi


def s_bottles(world, pos, b, mat, cam):
    """Decor: up to three small potion bottles standing in a row along `axis`."""
    q = []
    n = int(b.get('count', 3))
    keys = ('a', 'b', 'c')[:n]
    for i, k in enumerate(keys):
        c = (i + 1) / (n + 1)
        lo, hi = _ax(b, (c - .09, 0, .41), (c + .09, .32, .59))
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture(k), cull=False)
        lo, hi = _ax(b, (c - .04, .32, .46), (c + .04, .42, .54))
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture('neck'), cull=False)
    return q


SHAPES['bottles'] = s_bottles


def s_copper_golem(world, pos, b, mat, cam):
    """Copper golem stand-in: a small figure about 1 block tall (body, legs,
    big head with a face on the `facing` side, lightning-rod antenna)."""
    facing = b.get('facing', '-z')
    body, face = mat.texture('all'), mat.texture('face')
    look = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[facing]
    q = []
    for i, (lo, hi) in enumerate(COPPER_GOLEM_PARTS):
        lo, hi = _turn(lo, hi, look)
        ft = {facing: face} if i == 5 else None
        q += box(world, pos, mat, b, lo, hi, tex=body, face_tex=ft, cull=False)
    return q


# copper golem parts (lo, hi), given for a golem looking -z; part 5 (the head)
# shows the 'face' texture on its `facing` side. Shared with the 3D viewer.
COPPER_GOLEM_PARTS = [((.30, 0, .38), (.45, .25, .62)),                   # legs
                      ((.55, 0, .38), (.70, .25, .62)),
                      ((.26, .25, .32), (.74, .62, .68)),                 # body
                      ((.14, .30, .44), (.26, .58, .56)),                 # arms
                      ((.74, .30, .44), (.86, .58, .56)),
                      ((.20, .62, .24), (.80, 1.0, .76)),                 # head
                      ((.46, 1.0, .46), (.54, 1.22, .54)),                # rod
                      ((.42, 1.22, .42), (.58, 1.32, .58))]


def s_portal(world, pos, b, mat, cam):
    """Nether portal sheet filling its cell, thin across `axis` ('x': the
    sheet runs along x; 'z': along z). Glows a little (material emissive)."""
    lo, hi = ((0, 0, 6 / 16), (1, 1, 10 / 16)) if b.get('axis', 'x') == 'x' else \
        ((6 / 16, 0, 0), (10 / 16, 1, 1))
    return box(world, pos, mat, b, lo, hi, emissive=mat.emissive, cull=False, outline=False)


def s_stonecutter(world, pos, b, mat, cam):
    """Stonecutter: a 9/16-high block with a saw blade along `axis`."""
    q = box(world, pos, mat, b, (0, 0, 0), (1, 9 / 16, 1))
    blade = mat.texture('blade')
    lo, hi = ((1 / 16, 9 / 16, 7.5 / 16), (15 / 16, 1, 8.5 / 16)) if b.get('axis', 'x') == 'x' \
        else ((7.5 / 16, 9 / 16, 1 / 16), (8.5 / 16, 1, 15 / 16))
    q += box(world, pos, mat, b, lo, hi, tex=blade, cull=False, outline=False)
    return q


def s_button(world, pos, b, mat, cam):
    """Button: a small pad on the wall at its `facing` side (like an open
    trapdoor or item frame), centred at mid height."""
    t = 2 / 16
    lo, hi = {'-z': ((5 / 16, 6 / 16, 0), (11 / 16, 10 / 16, t)),
              '+z': ((5 / 16, 6 / 16, 1 - t), (11 / 16, 10 / 16, 1)),
              '-x': ((0, 6 / 16, 5 / 16), (t, 10 / 16, 11 / 16)),
              '+x': ((1 - t, 6 / 16, 5 / 16), (1, 10 / 16, 11 / 16))}[b.get('facing', '-z')]
    return box(world, pos, mat, b, lo, hi, cull=False)


SHAPES['portal'] = s_portal
SHAPES['stonecutter'] = s_stonecutter
SHAPES['button'] = s_button
SHAPES['copper_golem'] = s_copper_golem


DRIP_R = {'base': (.34, .28), 'middle': (.28, .23), 'frustum': (.23, .15), 'tip': (.15, .03)}


DRIP_STEPS = {'base': 2, 'middle': 2, 'frustum': 3, 'tip': 4}


def _drip_thickness(world, pos, b):
    """Minecraft's segment rule for a column of pointed dripstone: the end
    is the tip, then the frustum, the root end of a column of 3 or more is
    the base, and anything between is middle."""
    if b.get('thickness'):
        return b.get('thickness')
    d = b.get('direction', 'down')
    tip_dy = -1 if d == 'down' else 1

    def same(y):
        n = world.get(pos[0], y, pos[2])
        return n is not None and n.name == b.name and n.get('direction', 'down') == d
    to_tip = 0
    while same(pos[1] + tip_dy * (to_tip + 1)):
        to_tip += 1
    to_root = 0
    while same(pos[1] - tip_dy * (to_root + 1)):
        to_root += 1
    n = to_tip + to_root + 1
    if to_tip == 0:
        return 'tip'
    if to_tip == 1:
        return 'frustum'
    if to_root == 0 and n >= 3:
        return 'base'
    return 'middle'


def s_dripstone(world, pos, b, mat, cam):
    """Pointed dripstone: a square spike of stacked boxes that narrow
    toward the tip. direction='down' hangs from the block above,
    'up' stands on the block below."""
    seg = _drip_thickness(world, pos, b)
    r0, r1 = DRIP_R[seg]
    k = DRIP_STEPS[seg]
    down = b.get('direction', 'down') == 'down'
    q = []
    for i in range(k):
        r = r0 + (r1 - r0) * i / max(k - 1, 1)
        a0, a1 = i / k, (i + 1) / k              # distance from the root end
        y0, y1 = (1 - a1, 1 - a0) if down else (a0, a1)
        q += box(world, pos, mat, b, (.5 - r, y0, .5 - r), (.5 + r, y1, .5 + r),
                 cull=False, skip=('+y', '-y') if 0 < i < k - 1 else ())
    return q


SHAPES['dripstone'] = s_dripstone


def s_cactus(world, pos, b, mat, cam):
    """Cactus: a full-height column inset 1/16 on its four sides."""
    return box(world, pos, mat, b, (1 / 16, 0, 1 / 16), (15 / 16, 1, 15 / 16), cull=False)


def s_cocoa(world, pos, b, mat, cam):
    """Cocoa pod hanging on the log at its `facing` side (the direction toward
    the log), as Minecraft's age 2 pod: 6 wide, 7 tall, 6 deep."""
    lo, hi = {'-z': ((5 / 16, 5 / 16, 0), (11 / 16, 12 / 16, 6 / 16)),
              '+z': ((5 / 16, 5 / 16, 10 / 16), (11 / 16, 12 / 16, 1)),
              '-x': ((0, 5 / 16, 5 / 16), (6 / 16, 12 / 16, 11 / 16)),
              '+x': ((10 / 16, 5 / 16, 5 / 16), (1, 12 / 16, 11 / 16))}[b.get('facing', '-z')]
    return box(world, pos, mat, b, lo, hi, cull=False)


SHAPES['cactus'] = s_cactus


def s_rod(world, pos, b, mat, cam):
    """Rod (end rod): a thin upright rod on a small square base, standing on
    the block below, as an end rod facing up."""
    q = box(world, pos, mat, b, (.31, 0, .31), (.69, .06, .69), cull=False)
    q += box(world, pos, mat, b, (.44, .06, .44), (.56, 1, .56), emissive=0.6, cull=False)
    return q


SHAPES['rod'] = s_rod
SHAPES['cocoa'] = s_cocoa


def s_rail(world, pos, b, mat, cam):
    """Rail: a flat sleepers-and-rails panel just above the floor, running
    along `axis` ('x' or 'z', default 'z'), alpha-tested like a ladder."""
    o = np.array(pos, float)
    h = 1 / 16
    t = mat.texture('all')
    if b.get('axis', 'z') == 'x':
        return [Quad(o + (0, h, 0), (0, 0, 1), (1, 0, 0), t, normal='+y', outline=False, two_sided=True)]
    return [Quad(o + (0, h, 1), (1, 0, 0), (0, 0, -1), t, normal='+y', outline=False, two_sided=True)]


# minecart parts (lo, hi, texture key), given for a cart running along z;
# shared with the 3D viewer (export.hand_boxes). The tub sits on four wheels
# a little above the rail, open at the top.
MINECART_PARTS = [((.14, .12, .04), (.86, .2, .96), 'all'),               # floor
                  ((.14, .12, .04), (.86, .7, .1), 'all'),                # end plates
                  ((.14, .12, .9), (.86, .7, .96), 'all'),
                  ((.1, .12, .04), (.16, .7, .96), 'all'),                # side plates
                  ((.84, .12, .04), (.9, .7, .96), 'all'),
                  ((.06, 0, .16), (.14, .16, .32), 'wheel'),              # wheels
                  ((.86, 0, .16), (.94, .16, .32), 'wheel'),
                  ((.06, 0, .68), (.14, .16, .84), 'wheel'),
                  ((.86, 0, .68), (.94, .16, .84), 'wheel')]
MINECART_CHEST = ((.2, .2, .18), (.8, .86, .82))       # a chest minecart's chest, in the tub


def s_minecart(world, pos, b, mat, cam):
    """Minecart on a rail running along `axis` ('x' or 'z', default 'z'): an
    open iron tub on four wheels. A material with a 'chest' texture (the
    chest minecart) carries a chest in the tub; load=<block> heaps that
    block's texture in the tub (a cart of ore, drawn only: the game's carts
    carry no blocks). It stands on a rail along the same axis, drawn with it
    (rail=False: on the bare floor)."""
    from .palette import material
    facing = '+x' if b.get('axis', 'z') == 'x' else '+z'
    parts = [(lo, hi, mat.texture(k)) for lo, hi, k in MINECART_PARTS]
    if 'chest' in mat.tex:
        lo, hi = MINECART_CHEST
        parts.append((lo, hi, mat.texture('chest')))
    elif b.get('load'):
        parts.append(((.18, .2, .1), (.82, .62, .9), material(b.get('load')).texture('+y')))
    q = _boxes(world, pos, b, mat, parts, facing)
    if b.get('rail', True):                            # the rail it stands on (the cell holds the cart)
        q += s_rail(world, pos, b, material('rail'), cam)
    return q


SHAPES['rail'] = s_rail
SHAPES['minecart'] = s_minecart
