"""Block shapes -> textured quads.

A shape function takes (world, pos, block, material, camera) and yields Quads
in world space. Most shapes are unions of axis-aligned boxes; textures are
mapped Minecraft-style from block-local coordinates, so a slab shows the
bottom half of its texture, a stair step the matching quarter, etc.

Add a shape by writing a function and registering it in SHAPES.
"""
from __future__ import annotations

import numpy as np

from .world import DIRS


class Quad:
    """Parallelogram p0 + s*e1 + t*e2 (s,t in [0,1]) with texture rect uv.

    s runs along texture u (left->right), t along texture v (top->bottom).
    """
    __slots__ = ('p0', 'e1', 'e2', 'tex', 'uv', 'normal', 'emissive', 'outline',
                 'translucent', 'two_sided', 'glow', 'ao')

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
    return Quad(p0, r * w, (0, -h, 0), tex, (0, 0, 1, 1), None, emissive,
                outline=False, two_sided=True, glow=glow)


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
    return box(world, pos, mat, b, lo, hi, face_tex=ft,
               flip_u=b.get('hinge', 'left') == 'right', cull=False)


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


def s_campfire(world, pos, b, mat, cam):
    log = mat.texture('all')
    q = []
    q += box(world, pos, mat, b, (.06, 0, .25), (.94, .25, .44), tex=log, cull=False)
    q += box(world, pos, mat, b, (.06, 0, .56), (.94, .25, .75), tex=log, cull=False)
    q += box(world, pos, mat, b, (.25, .19, .06), (.44, .44, .94), tex=log, cull=False)
    q += box(world, pos, mat, b, (.56, .19, .06), (.75, .44, .94), tex=log, cull=False)
    q += box(world, pos, mat, b, (.3, .05, .3), (.7, .2, .7), tex=mat.texture('ash'), cull=False)
    if b.get('lit', True):
        ctr = np.array(pos, float) + (.5, .44 + .38, .5)
        q.append(billboard(cam, ctr, .8, .76, mat.texture('flame'), 1.0, glow=mat.emissive))
    return q


def _connects(world, pos, d, kinds):
    from .palette import material
    dx, dy, dz = DIRS[d]
    n = world.get(pos[0] + dx, pos[1] + dy, pos[2] + dz)
    if n is None:
        return False
    m = material(n.name)
    return m.shape in kinds or (m.shape == 'full' and m.opaque)


def s_wall(world, pos, b, mat, cam):
    q = box(world, pos, mat, b, (.25, 0, .25), (.75, 1, .75))
    for d, (lo, hi) in {'-x': ((0, 0, .31), (.25, .81, .69)), '+x': ((.75, 0, .31), (1, .81, .69)),
                        '-z': ((.31, 0, 0), (.69, .81, .25)), '+z': ((.31, 0, .75), (.69, .81, 1))}.items():
        if _connects(world, pos, d, ('wall',)):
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
        if _connects(world, pos, d, ('fence',)):
            for y0, y1 in ((.375, .5625), (.75, .9375)):
                q += box(world, pos, mat, b, (xr[0], y0, zr[0]), (xr[1], y1, zr[1]))
    return q


def s_cross(world, pos, b, mat, cam):
    """Plant sprite: two crossed vertical quads (alpha-tested texture)."""
    o = np.array(pos, float)
    t = mat.texture('all')
    h = float(b.get('height', 1.0))
    return [Quad(o + (0, h, 0), (1, 0, 1), (0, -h, 0), t, outline=False, two_sided=True),
            Quad(o + (1, h, 0), (-1, 0, 1), (0, -h, 0), t, outline=False, two_sided=True)]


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


def s_armor_stand(world, pos, b, mat, cam):
    """Armour stand wearing plate: about 2 blocks tall (leave the cell above
    empty). `facing` is the way it looks."""
    facing = b.get('facing', '-z')
    wood, plate = mat.texture('stand'), mat.texture('all')
    parts = [((.12, 0, .12), (.88, 1 / 16, .88), wood),                    # base plate
             ((.3, 1 / 16, .44), (.42, .85, .56), wood),                   # legs
             ((.58, 1 / 16, .44), (.7, .85, .56), wood),
             ((.24, .8, .36), (.76, 1.42, .64), plate),                    # breastplate
             ((.08, .9, .42), (.24, 1.36, .58), plate),                    # arms
             ((.76, .9, .42), (.92, 1.36, .58), plate),
             ((.34, 1.46, .34), (.66, 1.82, .66), plate)]                  # helmet
    face = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[facing]
    q = []
    for lo, hi, tex in parts:
        lo, hi = _turn(lo, hi, face)
        q += box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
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


# ------------------------------------------------------------------ working blocks
def _boxes(world, pos, b, mat, parts, facing='+z'):
    """parts: [(lo, hi, texture or None)] given for facing '+z'; turned to
    `facing` about the cell centre."""
    q = []
    for lo, hi, tex in parts:
        lo, hi = _turn(lo, hi, facing)
        q += box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
    return q


def s_copper_golem(world, pos, b, mat, cam):
    """Copper golem stand-in: a small figure about 1 block tall (body, legs,
    big head with a face on the `facing` side, lightning-rod antenna)."""
    facing = b.get('facing', '-z')
    body, face = mat.texture('all'), mat.texture('face')
    parts = [((.30, 0, .38), (.45, .25, .62), body),                       # legs
             ((.55, 0, .38), (.70, .25, .62), body),
             ((.26, .25, .32), (.74, .62, .68), body),                     # body
             ((.14, .30, .44), (.26, .58, .56), body),                     # arms
             ((.74, .30, .44), (.86, .58, .56), body),
             ((.20, .62, .24), (.80, 1.0, .76), body),                     # head
             ((.46, 1.0, .46), (.54, 1.22, .54), body),                    # rod
             ((.42, 1.22, .42), (.58, 1.32, .58), body)]
    look = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[facing]
    q = []
    for i, (lo, hi, tex) in enumerate(parts):
        lo, hi = _turn(lo, hi, look)
        ft = {facing: face} if i == 5 else None
        q += box(world, pos, mat, b, lo, hi, tex=tex, face_tex=ft, cull=False)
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
    lv = int(b.get('level', 0))
    if lv:
        h = {1: 9 / 16, 2: 12 / 16}.get(lv, 15 / 16)
        q += box(world, pos, mat, b, (t, 4 / 16, t), (1 - t, h, 1 - t),
                 tex=mat.texture(b.get('fill', 'water')), cull=False, outline=False)
    return q


def _wall_side(b):
    """The cell side a flat wall block hangs on: `wall`, or (trapdoor style)
    `facing` when placed with open=True."""
    if 'wall' in b.props:
        return b.get('wall')
    return b.get('facing', '+z') if b.get('open') else '+z'


def s_item_frame(world, pos, b, mat, cam):
    """Item frame on the `wall` side of its cell (or open=True, facing=side;
    wall='-y' lies flat on the block below, e.g. a barrel lid), showing icon
    `item` (a texture key 'item:<name>' of the material).
    item='map' fills the frame with a map, like a filled map in the game."""
    w = _wall_side(b)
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
        o = np.array(pos, float)
        s0, s1 = 3 / 16, 13 / 16
        e = s1 - s0
        off = th + 0.01
        if w == '-y':
            q.append(Quad(o + (s0, off, s1), (e, 0, 0), (0, 0, -e),
                          mat.texture('item:' + item), outline=False, two_sided=True))
            return q
        if w == '+z':
            p0, e1 = (s0, s1, 1 - off), (e, 0, 0)
        elif w == '-z':
            p0, e1 = (s1, s1, off), (-e, 0, 0)
        elif w == '+x':
            p0, e1 = (1 - off, s1, s1), (0, 0, -e)
        else:
            p0, e1 = (off, s1, s0), (0, 0, e)
        q.append(Quad(o + p0, e1, (0, -e, 0), mat.texture('item:' + item), outline=False,
                      two_sided=True))
    return q


def s_lectern(world, pos, b, mat, cam):
    """Lectern: base, post and a desk top; book=True puts an open book on it.
    `facing` is the side the reader stands on."""
    wood = mat.texture('all')
    parts = [((0, 0, 0), (1, 2 / 16, 1), wood),
             ((4 / 16, 2 / 16, 4 / 16), (12 / 16, 13 / 16, 12 / 16), wood),
             ((0, 13 / 16, 1 / 16), (1, 1, 15 / 16), wood)]
    if b.get('book', True):
        parts.append(((2 / 16, 1, 4 / 16), (14 / 16, 1 + 1 / 16, 13 / 16), mat.texture('book')))
    return _boxes(world, pos, b, mat, parts, b.get('facing', '-z'))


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


def s_fence_gate(world, pos, b, mat, cam):
    """Fence gate across its cell; `facing` is the way it opens
    ('+z' / '-z': the gate runs along x). open=True swings both leaves."""
    f = b.get('facing', '+z')
    parts = [((0, 5 / 16, 7 / 16), (2 / 16, 1, 9 / 16), None),
             ((14 / 16, 5 / 16, 7 / 16), (1, 1, 9 / 16), None)]
    if b.get('open'):
        for x0 in (0, 14 / 16):
            parts += [((x0, 6 / 16, 9 / 16), (x0 + 2 / 16, 9 / 16, 1), None),
                      ((x0, 12 / 16, 9 / 16), (x0 + 2 / 16, 15 / 16, 1), None),
                      ((x0, 6 / 16, 13 / 16), (x0 + 2 / 16, 15 / 16, 15 / 16), None)]
    else:
        parts += [((2 / 16, 6 / 16, 7 / 16), (14 / 16, 9 / 16, 9 / 16), None),
                  ((2 / 16, 12 / 16, 7 / 16), (14 / 16, 15 / 16, 9 / 16), None),
                  ((6 / 16, 6 / 16, 7 / 16), (8 / 16, 15 / 16, 9 / 16), None),
                  ((8 / 16, 6 / 16, 7 / 16), (10 / 16, 15 / 16, 9 / 16), None)]
    return _boxes(world, pos, b, mat, parts, f)


def s_cake(world, pos, b, mat, cam):
    return box(world, pos, mat, b, (1 / 16, 0, 1 / 16), (15 / 16, 8 / 16, 15 / 16), cull=False)


def s_horse(world, pos, b, mat, cam):
    """Placeholder horse standing on its cell, head toward `facing`. About
    1.4 long and 1.7 tall, so it reaches into the cells ahead and behind."""
    coat, mane = mat.texture('all'), mat.texture('mane')
    parts = [((.22, .78, -.25), (.78, 1.36, 1.05), coat),                 # body
             ((.24, 0, -.15), (.4, .8, .01), coat), ((.6, 0, -.15), (.76, .8, .01), coat),
             ((.24, 0, .8), (.4, .8, .96), coat), ((.6, 0, .8), (.76, .8, .96), coat),
             ((.36, 1.1, .85), (.64, 1.75, 1.18), coat),                  # neck
             ((.35, 1.45, 1.0), (.65, 1.78, 1.62), coat),                 # head
             ((.44, 1.2, .8), (.56, 1.86, 1.0), mane),                    # mane
             ((.44, .62, -.42), (.56, 1.3, -.25), mane)]                  # tail
    return _boxes(world, pos, b, mat, parts, b.get('facing', '+z'))


def s_ladder(world, pos, b, mat, cam):
    """Ladder flat against the `wall` side of its cell (or open=True, facing=side)."""
    w = _wall_side(b)
    th = 1 / 16
    lo, hi = {'+z': ((0, 0, 1 - th), (1, 1, 1)), '-z': ((0, 0, 0), (1, 1, th)),
              '+x': ((1 - th, 0, 0), (1, 1, 1)), '-x': ((0, 0, 0), (th, 1, 1))}[w]
    return box(world, pos, mat, b, lo, hi, cull=False)


def s_sheep(world, pos, b, mat, cam):
    """Placeholder sheep, head toward `facing`."""
    wool, face = mat.texture('all'), mat.texture('face')
    parts = [((.2, .4, .05), (.8, .95, .95), wool),
             ((.25, 0, .12), (.38, .45, .25), face), ((.62, 0, .12), (.75, .45, .25), face),
             ((.25, 0, .75), (.38, .45, .88), face), ((.62, 0, .75), (.75, .45, .88), face),
             ((.32, .7, .9), (.68, 1.05, 1.2), face)]
    return _boxes(world, pos, b, mat, parts, b.get('facing', '+z'))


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


def s_hopper(world, pos, b, mat, cam):
    """Hopper: a wide bowl on top, a narrower body, and a spout pointing
    `facing` ('-y' = down, the default, or '+x', '-x', '+z', '-z')."""
    facing = b.get('facing', '-y')
    if facing == 'down':
        facing = '-y'                                                  # older scenes
    iron, inside = mat.texture('all'), mat.texture('inside')
    q = box(world, pos, mat, b, (0, 10 / 16, 0), (1, 1, 1), tex=iron,
            face_tex={'+y': inside}, cull=False)                       # bowl
    q += box(world, pos, mat, b, (4 / 16, 4 / 16, 4 / 16), (12 / 16, 10 / 16, 12 / 16), tex=iron,
             cull=False)                                               # body
    spout = {'-y': ((6 / 16, 0, 6 / 16), (10 / 16, 4 / 16, 10 / 16)),
             '-x': ((0, 4 / 16, 6 / 16), (4 / 16, 8 / 16, 10 / 16)),
             '+x': ((12 / 16, 4 / 16, 6 / 16), (1, 8 / 16, 10 / 16)),
             '-z': ((6 / 16, 4 / 16, 0), (10 / 16, 8 / 16, 4 / 16)),
             '+z': ((6 / 16, 4 / 16, 12 / 16), (10 / 16, 8 / 16, 1))}[facing]
    q += box(world, pos, mat, b, spout[0], spout[1], tex=iron, cull=False)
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


SHAPES = {
    'full': s_full, 'lava': s_full, 'slab': s_slab, 'stairs': s_stairs, 'door': s_door,
    'candle': s_candle, 'torch': s_torch, 'lantern': s_lantern, 'campfire': s_campfire,
    'wall': s_wall, 'pane': s_pane, 'fence': s_fence, 'cross': s_cross,
    'carpet': s_carpet, 'bed': s_bed, 'chest': s_chest, 'trapdoor': s_trapdoor,
    'armor_stand': s_armor_stand,
    'banner': s_banner,
    'oriented': s_oriented, 'hopper': s_hopper, 'brewing_stand': s_brewing_stand,
    'cauldron': s_cauldron, 'item_frame': s_item_frame, 'lectern': s_lectern, 'anvil': s_anvil,
    'grindstone': s_grindstone, 'fence_gate': s_fence_gate, 'cake': s_cake, 'horse': s_horse,
    'ladder': s_ladder, 'sheep': s_sheep,
    'portal': s_portal, 'stonecutter': s_stonecutter, 'button': s_button, 'copper_golem': s_copper_golem,
}


def block_quads(world, pos, b, cam):
    from .palette import material
    mat = material(b.name)
    shape = b.get('shape', mat.shape)
    if mat.shape == 'full' and shape == 'full':
        # fast path: fully enclosed blocks emit nothing
        pass
    return SHAPES[shape](world, pos, b, mat, cam)
