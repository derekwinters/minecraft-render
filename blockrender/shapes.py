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
def s_full(world, pos, b, mat, cam):
    return box(world, pos, mat, b, (0, 0, 0), (1, 1, 1), emissive=mat.emissive)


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
    """Enchanting table: a 3/4-height block with a small book hovering above."""
    q = box(world, pos, mat, b, (0, 0, 0), (1, .75, 1), cull=False)
    q += box(world, pos, mat, b, (.3, .86, .38), (.7, .98, .62), tex=mat.texture('book'),
             cull=False)
    return q


def s_ladder(world, pos, b, mat, cam):
    """Ladder: a thin rail-and-rung panel against the `wall` side of its cell."""
    w = b.get('wall', '+z')
    t = 1 / 16
    lo, hi = {'+z': ((0, 0, 1 - t), (1, 1, 1)), '-z': ((0, 0, 0), (1, 1, t)),
              '+x': ((1 - t, 0, 0), (1, 1, 1)), '-x': ((0, 0, 0), (t, 1, 1))}[w]
    return box(world, pos, mat, b, lo, hi, cull=False, outline=False)


def s_bell(world, pos, b, mat, cam):
    """Bell hanging from the block above: crown, flared body and lip."""
    q = box(world, pos, mat, b, (.44, .8, .44), (.56, 1, .56), tex=mat.texture('beam'),
            cull=False)
    q += box(world, pos, mat, b, (.31, .3, .31), (.69, .8, .69), cull=False)
    q += box(world, pos, mat, b, (.25, .18, .25), (.75, .32, .75), cull=False)
    return q


def s_lectern(world, pos, b, mat, cam):
    """Lectern: base plate, post and a reading top with an open book."""
    q = box(world, pos, mat, b, (0, 0, 0), (1, .125, 1))
    q += box(world, pos, mat, b, (.3, .125, .3), (.7, .78, .7), cull=False)
    q += box(world, pos, mat, b, (0, .78, .06), (1, .92, .94), cull=False)
    q += box(world, pos, mat, b, (.12, .92, .2), (.88, .98, .8), tex=mat.texture('book'),
             cull=False)
    return q


def s_chest(world, pos, b, mat, cam):
    """Chest: slightly inset box; the latch texture goes on the `facing` side."""
    f = b.get('facing', '-z')
    ft = {k: mat.texture('front' if k == f else ('top' if k in ('+y', '-y') else 'side'))
          for k in DIRS}
    return box(world, pos, mat, b, (1 / 16, 0, 1 / 16), (15 / 16, 14 / 16, 15 / 16),
               face_tex=ft, cull=False)


def _ax(b, lo, hi):
    """Swap x and z of a box given for axis 'x' when the block's axis is 'z'."""
    if b.get('axis', 'x') == 'z':
        return (lo[2], lo[1], lo[0]), (hi[2], hi[1], hi[0])
    return lo, hi


def s_anvil(world, pos, b, mat, cam):
    """Anvil: wide foot, narrow waist and a long face along `axis` ('x' or 'z')."""
    top = mat.texture('top')
    q = []
    for lo, hi, t in (((.125, 0, .125), (.875, .25, .875), None),
                      ((.25, .25, .3125), (.75, .625, .6875), None),
                      ((0, .625, .1875), (1, 1, .8125), None)):
        lo, hi = _ax(b, lo, hi)
        q += box(world, pos, mat, b, lo, hi, face_tex={'+y': top}, cull=False)
    return q


def s_grindstone(world, pos, b, mat, cam):
    """Grindstone: a stone wheel between two wooden legs; the wheel turns about `axis`."""
    q = []
    wheel = mat.texture('wheel')
    lo, hi = _ax(b, (.3125, .25, .125), (.6875, 1, .875))
    side = {'+x', '-x'} if b.get('axis', 'x') == 'x' else {'+z', '-z'}
    q += box(world, pos, mat, b, lo, hi, face_tex={k: wheel for k in side}, cull=False)
    for x0 in (.125, .6875):
        lo, hi = _ax(b, (x0, 0, .375), (x0 + .1875, .75, .625))
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture('leg'), cull=False)
    return q


def s_armor_stand(world, pos, b, mat, cam):
    """Armour stand (about 2 blocks tall: it reaches into the cell above) with a
    suit of armour. `facing` is the side the stand looks toward; `armor` picks the
    armour texture key ('iron', 'gold', 'chain'), armor=None for a bare stand."""
    wood, plate = mat.texture('wood'), mat.texture('plate')
    face_x = b.get('facing', '-z') in ('+x', '-x')

    def bx(lo, hi, tex):
        if face_x:
            lo, hi = (lo[2], lo[1], lo[0]), (hi[2], hi[1], hi[0])
        return box(world, pos, mat, b, lo, hi, tex=tex, cull=False)
    q = bx((.06, 0, .06), (.94, .0625, .94), plate)
    q += bx((.44, .0625, .44), (.56, 1.45, .56), wood)
    q += bx((.12, 1.32, .44), (.88, 1.42, .56), wood)          # shoulder bar
    arm = b.get('armor', 'iron')
    if arm:
        t = mat.texture(arm)
        q += bx((.25, .82, .36), (.75, 1.46, .64), t)            # chestplate
        q += bx((.27, .1, .4), (.47, .8, .6), t)                 # leggings
        q += bx((.53, .1, .4), (.73, .8, .6), t)
        q += bx((.32, 1.5, .32), (.68, 1.86, .68), t)            # helmet
        q += bx((.12, .9, .4), (.25, 1.4, .6), t)                # arms
        q += bx((.75, .9, .4), (.88, 1.4, .6), t)
    return q


def s_item_frame(world, pos, b, mat, cam):
    """Item frame flat against the `wall` side of its cell, showing `item`
    (a texture key such as 'sword', 'axe', 'bow', 'shield')."""
    w = b.get('wall', '+z')
    t0, t1 = 0, 1 / 16
    a0, a1 = .125, .875

    def span(d0, d1, s0=a0, s1=a1):
        if w in ('+z', '-z'):
            z0, z1 = (1 - d1, 1 - d0) if w == '+z' else (d0, d1)
            return (s0, s0, z0), (s1, s1, z1)
        x0, x1 = (1 - d1, 1 - d0) if w == '+x' else (d0, d1)
        return (x0, s0, s0), (x1, s1, s1)
    q = box(world, pos, mat, b, *span(t0, t1), cull=False)
    item = b.get('item')
    if item:
        lo, hi = span(t1, t1 + .01, .15, .85)
        q += box(world, pos, mat, b, lo, hi, tex=mat.texture(item), cull=False,
                 outline=False)
    return q


def s_brewing_stand(world, pos, b, mat, cam):
    """Brewing stand: three small stone feet, a blaze-rod post and three bottles."""
    q = []
    base, rod = mat.texture('base'), mat.texture('rod')
    for cx, cz in ((.3, .25), (.3, .75), (.78, .5)):
        q += box(world, pos, mat, b, (cx - .15, 0, cz - .15), (cx + .15, .125, cz + .15),
                 tex=base, cull=False)
    q += box(world, pos, mat, b, (.44, 0, .44), (.56, .875, .56), tex=rod, cull=False)
    for (cx, cz), k in zip(((.3, .25), (.3, .75), (.78, .5)), ('bottle_a', 'bottle_b',
                                                               'bottle_c')):
        q += box(world, pos, mat, b, (cx - .09, .125, cz - .09), (cx + .09, .42, cz + .09),
                 tex=mat.texture(k), cull=False)
    return q


def s_cauldron(world, pos, b, mat, cam):
    """Cauldron: four walls on short legs; with level=1..3 a water surface inside."""
    t = 2 / 16
    q = []
    for lo, hi in (((0, .1875, 0), (1, 1, t)), ((0, .1875, 1 - t), (1, 1, 1)),
                   ((0, .1875, t), (t, 1, 1 - t)), ((1 - t, .1875, t), (1, 1, 1 - t)),
                   ((t, .1875, t), (1 - t, .3125, 1 - t))):
        q += box(world, pos, mat, b, lo, hi, cull=False)
    for x0, z0 in ((0, 0), (.75, 0), (0, .75), (.75, .75)):
        q += box(world, pos, mat, b, (x0, 0, z0), (x0 + .25, .1875, z0 + .25), cull=False)
    lvl = int(b.get('level', 0))
    if lvl:
        y = .3125 + .2 * lvl
        q += box(world, pos, mat, b, (t, y - .02, t), (1 - t, y, 1 - t),
                 tex=mat.texture('water'), cull=False, outline=False, skip=('-y',))
    return q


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


def s_carpet(world, pos, b, mat, cam):
    """Carpet: a 1/16 high sheet."""
    return box(world, pos, mat, b, (0, 0, 0), (1, 1 / 16, 1), cull=False)


def s_bed(world, pos, b, mat, cam):
    """One half of a bed: wooden frame plus a blanketed mattress. `facing` is the
    direction the head points; part='head' puts the pillow on that half's
    top, part='foot' (default) is the plain blanket."""
    f = b.get('facing', '-z')
    top = mat.texture('head_' + f) if b.get('part') == 'head' else mat.texture('top')
    q = box(world, pos, mat, b, (0, 0, 0), (1, .1875, 1), tex=mat.texture('frame'),
            cull=False)
    q += box(world, pos, mat, b, (0, .1875, 0), (1, .5625, 1), tex=mat.texture('side'),
             face_tex={'+y': top}, cull=False)
    return q


SHAPES = {
    'full': s_full, 'lava': s_full, 'slab': s_slab, 'stairs': s_stairs, 'door': s_door,
    'candle': s_candle, 'torch': s_torch, 'lantern': s_lantern, 'campfire': s_campfire,
    'wall': s_wall, 'pane': s_pane, 'fence': s_fence, 'cross': s_cross,
    'banner': s_banner, 'enchanting_table': s_enchanting_table, 'ladder': s_ladder,
    'bell': s_bell, 'lectern': s_lectern, 'chest': s_chest,
    'anvil': s_anvil, 'grindstone': s_grindstone, 'armor_stand': s_armor_stand,
    'item_frame': s_item_frame, 'brewing_stand': s_brewing_stand, 'cauldron': s_cauldron,
    'bottles': s_bottles, 'carpet': s_carpet, 'bed': s_bed,
}


def block_quads(world, pos, b, cam):
    from .palette import material
    mat = material(b.name)
    shape = b.get('shape', mat.shape)
    if mat.shape == 'full' and shape == 'full':
        # fast path: fully enclosed blocks emit nothing
        pass
    return SHAPES[shape](world, pos, b, mat, cam)
