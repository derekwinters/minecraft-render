"""Renderer: cameras, z-buffered textured rasterizer, glow, outlines, labels.

The geometry pass is a small numpy rasterizer: every visible face is a
parallelogram (Quad) that is affine-mapped onto the screen, so textures are
mapped with an exact affine transform and partial shapes (slabs, stairs,
doors) are depth-correct without painter's-algorithm sorting hacks.

Public entry point: render(world, camera, path, labels=..., ...).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

from .lazy import lazy_module

# numpy and Pillow are imported on first use (lazy.py): `import blockrender`
# reaches this module, and building a World or compiling Mason needs neither.
np = lazy_module('numpy')
Image = lazy_module('PIL.Image')
ImageDraw = lazy_module('PIL.ImageDraw')
ImageFilter = lazy_module('PIL.ImageFilter')
ImageFont = lazy_module('PIL.ImageFont')

from .shapes import block_quads
from .world import DIRS, World

BG = (236, 233, 226)
INK = (34, 34, 40)
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
# Tried in order after FONT_BOLD / FONT_REG: bare names are looked up in the system font
# folders by Pillow (Linux, macOS, Windows). All of them draw accented Latin letters (å, ä,
# ö, é ...); Pillow's built-in fallback font does not (it draws a box), so it comes last.
FONT_FALLBACKS = {
    True: ('DejaVuSans-Bold.ttf', 'Arial Bold.ttf', 'arialbd.ttf', 'LiberationSans-Bold.ttf'),
    False: ('DejaVuSans.ttf', 'Arial.ttf', 'arial.ttf', 'LiberationSans-Regular.ttf'),
}
COS30 = math.cos(math.radians(30))


def font(size, bold=True):
    bold = bool(bold)
    for path in ((FONT_BOLD if bold else FONT_REG),) + FONT_FALLBACKS[bold]:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


# ======================================================================
# Cameras
# ======================================================================
@dataclass
class Camera:
    """Orthographic camera.

    screen_x = p . right, screen_y = p . down (block units, y grows downward),
    depth = p . far (bigger = farther from the viewer).

    The library's cameras are right-handed, as the game's: right = far x up
    (screen up), so a still shows a build as it stands in the world, the way
    the game and the 3D viewer show its export, never its mirror image.
    Seen from the front (looking along +z), +x runs to the LEFT. A camera
    whose (right, down, far) is mirrored would draw every texture mirrored:
    `mirrored` tells the rasterizer, which then turns the textures round
    (see _raster_quad).
    """
    name: str
    right: np.ndarray
    down: np.ndarray
    far: np.ndarray
    iso: bool = False
    side_shade: float = 0.96   # ortho: brightness of the faces facing the camera
    # top, screen-right side, screen-left side, bottom. The lit side sits close to an ortho
    # front so a wall reads as light in 3D as in its elevation; the shadow side stays distinct.
    tones: tuple = (1.0, 0.94, 0.76, 0.56)

    @property
    def mirrored(self):
        """True for a left-handed camera (mirror-image pictures)."""
        return float(np.dot(np.cross(self.right, self.down), self.far)) < 0

    def project(self, p):
        p = np.asarray(p, float)
        return p @ self.right, p @ self.down, p @ self.far

    def right_world(self):
        r = self.right.copy(); r[1] = 0
        return r / (np.linalg.norm(r) or 1)

    def visible(self, normal):
        return float(np.dot(DIRS[normal], -self.far)) > 1e-6

    def shade(self, normal):
        """Three-tone shading: top brightest, then the two side faces."""
        if normal is None:
            return 1.0
        n = np.array(DIRS[normal], float)
        top, right, left, bottom = self.tones
        if normal == '+y':
            return top
        if normal == '-y':
            return bottom
        if not self.iso:
            return self.side_shade
        # the side face on the screen-right is lighter than the screen-left one
        return right if np.dot(n, self.right_world()) > 0 else left


ISO_VIEWS = {  # horizontal direction from the scene toward the viewer
    'front-left': (-1, -1), 'front-right': (1, -1),
    'back-left': (-1, 1), 'back-right': (1, 1),
}
ISO_PITCH = math.degrees(math.atan(1 / math.sqrt(2)))   # 35.26 deg: true isometric


# Tone presets for Camera.tones (top, screen-right, screen-left, bottom).
LOW_SUN = (0.86, 0.96, 0.42, 0.40)   # raking light from the right: recesses read strongly


def axo(view='front-left', yaw=45.0, pitch=ISO_PITCH, tones=None):
    """General axonometric camera.

    `view` picks the quadrant the viewer stands in. `yaw` is the angle in
    degrees between the viewer direction and the front/back axis (z): 45 is
    the classic isometric diagonal, smaller values turn the camera toward
    looking straight at the front/back face (useful to see into recesses).
    `pitch` is how far the camera looks down (35.26 = isometric).
    """
    sx, sz = ISO_VIEWS[view]
    a, p = math.radians(yaw), math.radians(pitch)
    vx, vz = sx * math.sin(a), sz * math.cos(a)          # toward the viewer
    far = np.array([-math.cos(p) * vx, -math.sin(p), -math.cos(p) * vz])
    right = np.cross(far, [0.0, 1.0, 0.0])               # forward x up = screen right (right-handed, as the game)
    right /= np.linalg.norm(right)
    up = np.cross(far, right)
    up /= np.linalg.norm(up)
    if up[1] < 0:
        up = -up
    cam = Camera(f'axo-{view}-{yaw:g}', right, -up, far, iso=True)
    if tones:
        cam.tones = tuple(tones)
    return cam


def iso(view='front-left', yaw=45.0, pitch=ISO_PITCH, tones=None):
    """Isometric camera from one of the 4 diagonals ('front-left' stands
    outside the build, at negative x and negative z). Left and right in the
    names mean -x and +x: the build's left and right as seen from inside it,
    looking out through its front; seen from outside, 'front-left' stands at
    the front's right-hand corner. Pass `yaw` < 45 to turn toward the front
    face (see axo)."""
    return axo(view, yaw, pitch, tones)


def ortho(view='front'):
    """Orthographic elevation: 'front' (from -z), 'back', 'left' (from -x),
    'right' (from +x) or 'top' (plan, front of the build at the bottom).

    Drawn as the game shows it (right-handed): on 'front' and 'top', +x runs
    from right to left; on 'left' the front (z=0) is at the left, on
    'right' at the right."""
    v = {   # (screen right, screen down, into the picture)
        'front': ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
        'back': ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
        'left': ((0, 0, 1), (0, -1, 0), (1, 0, 0)),
        'right': ((0, 0, -1), (0, -1, 0), (-1, 0, 0)),
        'top': ((-1, 0, 0), (0, 0, -1), (0, -1, 0)),
    }[view]
    return Camera('ortho-' + view, *(np.array(a, float) for a in v),
                  side_shade=1.0 if view == 'top' else 0.96)


def mirrored(camera):
    """`camera` drawing the mirror image (screen right turned round).

    For a World built in a frame that is the game's mirrored, x running
    west (a design placed into the world with Placement(mirror_x=True), or
    a site plan laid out with x = X_max - X): drawn with the mirrored
    camera, the picture still shows the build as it stands in the world.
    Textures stay the right way round (Camera.mirrored)."""
    return Camera(camera.name + '-mirrored', -np.asarray(camera.right, float), camera.down, camera.far,
                  camera.iso, camera.side_shade, camera.tones)


# ======================================================================
# Labels
# ======================================================================
@dataclass
class Label:
    text: str
    at: tuple                  # world point the leader line points to
    side: str = 'auto'         # 'left', 'right' or 'auto'
    free: bool = False         # with render(refine=True): may move to the other column (refine_sides)


def L(text, at, side='auto'):
    return Label(text, tuple(at), side)


@dataclass
class Leader:
    """One drawn label: its box (x0, y0, x1, y1) on the canvas, the column
    it stands in, and its leader line from `start` (the box's inner edge)
    to `end` (the world point, in canvas pixels)."""
    text: str
    side: str
    box: tuple
    start: tuple
    end: tuple
    over: int = 0              # pixels of the leader drawn over the picture


def point_hidden(world, camera, p, skip=0.6, step=0.25):
    """Whether a block stands between the world point `p` and the viewer of
    `camera`: a ray from `p` toward the viewer meets a block more than
    `skip` blocks from `p` (the block the point marks does not count)."""
    if not len(world):
        return False
    d = -np.asarray(camera.far, float)
    d /= np.linalg.norm(d)
    lo, hi = (np.asarray(v, float) for v in world.bounds())
    p = np.asarray(p, float)
    t = skip
    while True:
        q = p + t * d
        if (q < lo).any() or (q > hi + 1).any():
            return False
        if tuple(int(v) for v in np.floor(q)) in world:
            return True
        t += step


def _cross(p, q, r, s):
    """Whether the segments p-q and r-s cross at a point inside both (a
    shared end, or touching at an end, does not count)."""
    def orient(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    return (orient(p, q, r) * orient(p, q, s) < 0) and (orient(r, s, p) * orient(r, s, q) < 0)


def leader_crossings(leaders):
    """How many pairs of leader lines cross each other: the measure of a
    tidy label layout (0 is best). Leaders to one point (a label split in
    pieces) meet there and do not count."""
    n = 0
    for i, a in enumerate(leaders):
        for b in leaders[i + 1:]:
            if a.end != b.end and _cross(a.start, a.end, b.start, b.end):
                n += 1
    return n


# ======================================================================
# Rasterizer
# ======================================================================
@dataclass
class Style:
    background: tuple = BG
    outline: float = 0.70          # darkening of creases: where faces of different planes meet
    silhouette: float = 0.42       # darkening of depth discontinuities
    glow: float = 0.55             # overall glow strength (0 = off)
    glow_radius: float = 0.55      # in blocks
    ss: int = 2                    # supersampling factor
    ao: float = 0.0                # edge ambient occlusion strength (0 = off, ~0.35 subtle)
    ao_width: float = 0.45         # AO falloff, in blocks from the occluded edge
    sky: float = 0.0               # sky-light darkening (0 = off, ~0.6): faces deep in openings and
    #                                rooms, lit only through windows, darken (see sky_light)
    sky_full: int = 13             # sky light level (0-15) at and above which a face keeps full brightness
    sky_span: int = 3              # levels below sky_full over which the darkening reaches `sky`
    margin: int = 32               # px around everything
    label_size: int = 24
    label_gap: int = 14            # vertical gap between stacked labels


class Raster:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.color = np.empty((h, w, 3), np.float32); self.color[:] = bg
        self.depth = np.full((h, w), np.inf, np.float32)
        self.plane = np.full((h, w), -1, np.int32)   # surface plane id per pixel (see _plane_ids)
        self.outl = np.zeros((h, w), bool)
        self.glow = np.zeros((h, w, 3), np.float32)


def _plane_ids(quads):
    """One id per surface plane: quads that face the same way and lie in the
    same plane (e.g. the fronts of two stone brick blocks side by side, or the
    two parts of a stair's front) share an id, so no outline is drawn between
    them; in the game such blocks blend into one surface. Sprites and
    diagonal quads get an id of their own."""
    keys, out = {}, []
    for i, q in enumerate(quads):
        key = ('q', i)
        if q.normal is not None:
            n = np.asarray(DIRS[q.normal], float)
            if abs(np.dot(q.e1, n)) < 1e-6 and abs(np.dot(q.e2, n)) < 1e-6:
                key = (q.normal, round(float(np.dot(q.p0, n)), 4))
        out.append(keys.setdefault(key, len(keys)))
    return out


def _raster_quad(R: Raster, q, qid, cam, scale, ox, oy, translucent_pass=False,
                 ao=0.0, ao_width=0.45, light=1.0, plane=-1):
    pts = np.array([q.p0, q.p0 + q.e1, q.p0 + q.e2])
    sx, sy, dz = cam.project(pts)
    sx = sx * scale + ox
    sy = sy * scale + oy
    a = np.array([sx[1] - sx[0], sy[1] - sy[0]])
    b = np.array([sx[2] - sx[0], sy[2] - sy[0]])
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-6:
        return
    xs = [sx[0], sx[1], sx[2], sx[1] + b[0]]
    ys = [sy[0], sy[1], sy[2], sy[1] + b[1]]
    x0 = max(int(math.floor(min(xs))), 0); x1 = min(int(math.ceil(max(xs))), R.w)
    y0 = max(int(math.floor(min(ys))), 0); y1 = min(int(math.ceil(max(ys))), R.h)
    if x0 >= x1 or y0 >= y1:
        return
    px = np.arange(x0, x1, dtype=np.float32) + 0.5 - sx[0]
    py = np.arange(y0, y1, dtype=np.float32)[:, None] + 0.5 - sy[0]
    s = (px * b[1] - py * b[0]) / det
    t = (py * a[0] - px * a[1]) / det
    eps = 1e-3
    inside = (s >= -eps) & (s <= 1 + eps) & (t >= -eps) & (t <= 1 + eps)
    if not inside.any():
        return
    depth = dz[0] + s * (dz[1] - dz[0]) + t * (dz[2] - dz[0])
    sub = (slice(y0, y1), slice(x0, x1))
    inside &= depth < R.depth[sub] - 1e-5
    if not inside.any():
        return
    u0, v0, u1, v1 = q.uv
    if not q.sprite and not cam.mirrored:
        # Face uvs are laid out so a texture reads the right way round with
        # its u along e1 on a mirrored (left-handed) screen; on the library's
        # right-handed cameras e1 runs the other way across the screen, so u
        # is turned round and textures read as in the game. Camera-facing
        # sprites are built along the screen's right: they keep their u.
        u0, u1 = u1, u0
    sc = np.clip(s, 0, 0.99999); tc = np.clip(t, 0, 0.99999)
    tex = q.tex
    th, tw = tex.shape[:2]
    ui = np.clip(((u0 + sc * (u1 - u0)) * tw).astype(int), 0, tw - 1)
    vi = np.clip(((v0 + tc * (v1 - v0)) * th).astype(int), 0, th - 1)
    texel = tex[vi, ui].astype(np.float32)
    alpha = texel[..., 3] / 255.0
    shade = cam.shade(q.normal) * light
    e = min(q.emissive, 1.0)
    shade = shade + (1 - shade) * e * 0.75
    rgb = texel[..., :3] * shade
    if ao > 0 and q.ao and any(q.ao):
        occ = np.zeros(s.shape, np.float32)
        for flag, d in zip(q.ao, (sc, 1 - sc, tc, 1 - tc)):
            if flag:
                occ = np.maximum(occ, np.clip(1 - d / ao_width, 0, 1) ** 2)
        rgb = rgb * (1 - ao * occ)[..., None]
    if q.translucent:
        m = inside & (alpha > 0.02)
        if translucent_pass:
            cur = R.color[sub]
            cur[m] = cur[m] * (1 - alpha[m, None]) + rgb[m] * alpha[m, None]
            if q.outline:
                pass
        return
    if translucent_pass:
        return
    m = inside & (alpha >= 0.5)
    if not m.any():
        return
    R.color[sub][m] = rgb[m]
    R.depth[sub][m] = depth[m]
    R.plane[sub][m] = plane
    R.outl[sub][m] = q.outline
    gw = q.glow if q.glow is not None else (q.emissive if q.emissive > 0 else 0)
    g = R.glow[sub]
    g[m] = 0
    if gw:
        g[m] = rgb[m] * gw


def _light_blocker(b):
    from .palette import material
    m = material(b.name)
    return m.opaque and b.get('shape', m.shape) in ('full', 'lava')


def sky_light(world: World):
    """Minecraft-style sky light of every empty cell near the build.

    Returns (levels, origin): an int array over the build's bounds grown by
    one cell on every side, and the world cell at index (0, 0, 0). A cell
    open to the sky straight above is 15; light then spreads to the six
    neighbours, one level less per step, through every cell that is not a
    full opaque block (stairs, slabs, glass and leaves pass it). Full opaque
    cells are 0. Cells outside the array count as 15.
    """
    from collections import deque
    (x0, y0, z0), (x1, y1, z1) = world.bounds()
    org = (x0 - 1, y0 - 1, z0 - 1)
    shape = (x1 - x0 + 3, y1 - y0 + 3, z1 - z0 + 3)
    solid = np.zeros(shape, bool)
    for (x, y, z), b in world.items():
        if _light_blocker(b):
            solid[x - org[0], y - org[1], z - org[2]] = True
    # open to the sky: no solid cell anywhere above in the column
    above = np.flip(np.logical_or.accumulate(np.flip(solid, 1), 1), 1)
    lit = ~above
    lvl = np.where(lit, 15, -1).astype(np.int16)
    lvl[solid] = 0
    q = deque(zip(*np.nonzero(lit)))
    nx, ny, nz = shape
    steps = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    while q:
        i, j, k = q.popleft()
        v = lvl[i, j, k] - 1
        if v <= 0:
            continue
        for di, dj, dk in steps:
            a, b, c = i + di, j + dj, k + dk
            if 0 <= a < nx and 0 <= b < ny and 0 <= c < nz and lvl[a, b, c] < 0:
                lvl[a, b, c] = v
                q.append((a, b, c))
    lvl[lvl < 0] = 0
    return lvl, org


def _quad_light(q, levels, org, style):
    """Brightness factor of a quad from the sky light of the cell its face looks into."""
    if q.normal is None or q.emissive > 0:
        return 1.0
    c = q.p0 + (q.e1 + q.e2) / 2 + np.asarray(DIRS[q.normal], float) * 0.01
    i, j, k = (int(math.floor(c[n])) - org[n] for n in range(3))
    if not (0 <= i < levels.shape[0] and 0 <= j < levels.shape[1] and 0 <= k < levels.shape[2]):
        return 1.0
    dark = (style.sky_full - int(levels[i, j, k])) / max(style.sky_span, 1)
    return 1.0 - style.sky * min(max(dark, 0.0), 1.0)


def collect_quads(world: World, cam: Camera):
    quads = []
    for pos, b in world.items():
        for q in block_quads(world, pos, b, cam):
            if q.normal is not None and not q.two_sided and not cam.visible(q.normal):
                continue
            quads.append(q)
    return quads


def _bounds(quads, cam):
    pts = []
    for q in quads:
        pts += [q.p0, q.p0 + q.e1, q.p0 + q.e2, q.p0 + q.e1 + q.e2]
    sx, sy, _ = cam.project(np.array(pts))
    return sx.min(), sy.min(), sx.max(), sy.max()


def rasterize(world, cam, scale, style: Style, light_world=None):
    """Render geometry to an RGB image (final resolution, tight + padding).

    Returns (PIL image, to_screen) where to_screen(world_point) -> (x, y)
    pixel position in that image.
    """
    quads = collect_quads(world, cam)
    if not quads:
        raise ValueError('nothing to render')
    ss = style.ss
    S = scale * ss
    minx, miny, maxx, maxy = _bounds(quads, cam)
    pad = int(math.ceil(style.glow_radius * scale * 2.5)) + 4   # room for halos
    W = int(math.ceil((maxx - minx) * scale)) + 2 * pad
    H = int(math.ceil((maxy - miny) * scale)) + 2 * pad
    ox, oy = (pad - minx * scale) * ss, (pad - miny * scale) * ss
    R = Raster(W * ss, H * ss, style.background)
    if style.sky > 0:
        levels, org = sky_light(light_world if light_world is not None else world)
        light = [_quad_light(q, levels, org, style) for q in quads]
    else:
        light = [1.0] * len(quads)
    planes = _plane_ids(quads)
    for i, q in enumerate(quads):
        _raster_quad(R, q, i, cam, S, ox, oy, ao=style.ao, ao_width=style.ao_width, light=light[i],
                     plane=planes[i])

    # outlines where the surface plane changes between neighbours (both sides
    # marked -> 1 px final): creases (a wall's corner, a step's nose) and, with
    # a depth jump, silhouettes. Seams between coplanar faces are not drawn,
    # even across a change of block: in the game a wall of stone bricks reads
    # as one surface. Real block borders are baked into the textures.
    col = R.color
    pid, dep = R.plane, R.depth
    edge = np.zeros(pid.shape, bool)
    sil = np.zeros(pid.shape, bool)
    for axis in (0, 1):
        a = [slice(None)] * 2; b = [slice(None)] * 2
        a[axis] = slice(0, -1); b[axis] = slice(1, None)
        a, b = tuple(a), tuple(b)
        diff = (pid[a] != pid[b]) & ((pid[a] >= 0) | (pid[b] >= 0))
        ok = R.outl[a] | R.outl[b]
        d = diff & ok
        da, db = dep[a], dep[b]
        with np.errstate(invalid='ignore'):
            jump = d & ((~np.isfinite(da)) | (~np.isfinite(db)) | (np.abs(da - db) > 0.35 * ss / ss))
        for m, tgt in ((d, edge), (jump, sil)):
            tgt[a] |= m; tgt[b] |= m
    geo = pid >= 0
    col[edge & geo & ~sil] *= style.outline
    col[sil & geo] *= style.silhouette

    # translucent pass (glass) over the opaque result
    for i, q in enumerate(quads):
        if q.translucent:
            _raster_quad(R, q, i, cam, S, ox, oy, translucent_pass=True, light=light[i])

    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    img = img.resize((W, H), Image.LANCZOS)

    # glow: blur the emissive buffer, add it as a soft warm halo
    if style.glow > 0 and R.glow.any():
        g = Image.fromarray(np.clip(R.glow, 0, 255).astype(np.uint8)).resize((W, H), Image.BOX)
        out = np.asarray(img, np.float32)
        acc = np.zeros_like(out)
        for rad, w in ((style.glow_radius * scale, 1.0), (style.glow_radius * scale * 0.35, 0.6)):
            blurred = np.asarray(g.filter(ImageFilter.GaussianBlur(rad)), np.float32)
            acc += blurred * w
        acc *= style.glow * 2.2
        out = 255 - (255 - out) * (1 - np.clip(acc / 255, 0, 1))   # screen blend
        img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    def to_screen(p):
        x, y, _ = cam.project(p)
        return float((x - minx) * scale + pad), float((y - miny) * scale + pad)
    return img, to_screen, (minx, miny, maxx, maxy, pad)


# ======================================================================
# Annotations: ruler / grid
# ======================================================================
def _axis(vec):
    i = int(np.argmax(np.abs(vec)))
    return i, float(np.sign(vec[i]))


def _ruler_step(every, px, need):
    """How often a ruler prints its numbers: `every`, or the first of 2, 5,
    10, 20, 50, ... times it whose numbers `need` px apart fit blocks `px` wide."""
    k = 1
    while every * k * px < need and k < 10 ** 6:
        k = next(m for m in (2, 5, 10, 20, 50, 100, 200, 500, 1000, 10 ** 6) if m > k)
    return every * k


def draw_ruler(canvas, cam, to_screen, world, scale, grid=True, img_off=(0, 0), fnt=None,
               geo_box=None, vfmt=None, vtitle=None, hfmt=None, htitle=None, hmap=None,
               vmap=None, every=1, major=5, size=None):
    """Block ruler along the bottom and left edge of an ortho view.

    Numbers are world block coordinates (each number sits in the middle of
    its block); every 5th tick is longer. `grid` draws faint block lines over
    the drawing. hmap / vmap map a block coordinate to the number shown
    (e.g. a site's world coordinates); ticks are major where the shown
    number is a multiple of `major`, and numbers are printed only where it
    is a multiple of `every`. hfmt / vfmt (raw coordinate -> text) override
    the text; an empty string prints nothing.
    """
    hmap = hmap or (lambda v: v)
    vmap = vmap or (lambda v: v)
    major_n = major
    fs = size or max(11, int(scale * 0.42))
    fnt = fnt or font(fs, bold=False)
    draw = ImageDraw.Draw(canvas)
    fb = font(fs, bold=True)
    hi_axis, hs = _axis(cam.right)
    vi_axis, vs = _axis(-cam.down)
    (lo, hi) = world.bounds()
    names = 'xyz'
    gx0, gy0, gx1, gy1 = geo_box
    offx, offy = img_off

    def sp(p):
        x, y = to_screen(p)
        return x + offx, y + offy
    base = np.zeros(3)
    # depth coordinate does not matter for an ortho view
    hvals = range(lo[hi_axis], hi[hi_axis] + 1)
    vvals = range(lo[vi_axis], hi[vi_axis] + 1)

    def pt(h, v):
        p = base.copy(); p[hi_axis] = h; p[vi_axis] = v
        return sp(p)
    h_edges = [pt(h, 0)[0] for h in range(lo[hi_axis], hi[hi_axis] + 2)]
    v_edges = [pt(0, v)[1] for v in range(lo[vi_axis], hi[vi_axis] + 2)]
    left, right = min(h_edges), max(h_edges)
    top, bottom = min(v_edges), max(v_edges)
    line = (60, 60, 70)
    if grid:
        overlay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        for x in h_edges:
            od.line([(x, top), (x, bottom)], fill=(255, 255, 255, 46), width=1)
        for y in v_edges:
            od.line([(left, y), (right, y)], fill=(255, 255, 255, 46), width=1)
        canvas.alpha_composite(overlay)
        draw = ImageDraw.Draw(canvas)
    # bottom ruler
    by = bottom + 10
    draw.line([(left, by), (right, by)], fill=line, width=2)
    for i, h in enumerate(range(lo[hi_axis], hi[hi_axis] + 2)):
        x = pt(h, 0)[0]
        major = hmap(h) % major_n == 0
        draw.line([(x, by), (x, by + (12 if major else 6))], fill=line, width=2 if major else 1)
    wide = max([draw.textlength(str(hmap(h)), font=fb) for h in hvals] or [0])
    h_every = _ruler_step(every, abs(pt(1, 0)[0] - pt(0, 0)[0]), wide + 6)
    for h in hvals:
        xa, xb = pt(h, 0)[0], pt(h + 1, 0)[0]
        if hfmt:
            s = hfmt(h)
        else:
            s = str(hmap(h)) if hmap(h) % h_every == 0 else ''
        if not s:
            continue
        f = fb if hmap(h) % major_n == 0 else fnt
        tw = draw.textlength(s, font=f)
        draw.text(((xa + xb) / 2 - tw / 2, by + 14), s, font=f, fill=INK)
    lab = htitle or f'{names[hi_axis]} (blocks)'
    tw = draw.textlength(lab, font=fnt)
    draw.text(((left + right) / 2 - tw / 2, by + 16 + fb.size * 1.3), lab, font=fnt,
              fill=(90, 90, 98))
    # left ruler
    lx = left - 10
    draw.line([(lx, top), (lx, bottom)], fill=line, width=2)
    for v in range(lo[vi_axis], hi[vi_axis] + 2):
        y = pt(0, v)[1]
        major = vmap(v) % major_n == 0
        draw.line([(lx - (12 if major else 6), y), (lx, y)], fill=line, width=2 if major else 1)
    v_every = _ruler_step(every, abs(pt(0, 1)[1] - pt(0, 0)[1]), fb.size * 1.1)
    for v in vvals:
        ya, yb = pt(0, v)[1], pt(0, v + 1)[1]
        if vfmt:
            s = vfmt(v)
        else:
            s = str(vmap(v)) if vmap(v) % v_every == 0 else ''
        if not s:
            continue
        f = fb if vmap(v) % major_n == 0 else fnt
        tw = draw.textlength(s, font=f)
        draw.text((lx - 16 - tw, (ya + yb) / 2 - f.size * 0.6), s, font=f, fill=INK)
    vt = vtitle or names[vi_axis]
    draw.text((lx - 16 - draw.textlength(vt, font=fnt), top - fnt.size * 2),
              vt, font=fnt, fill=(90, 90, 98))


def _draw_guides(canvas, segs, off, dash=14, gap=9):
    """Dashed guide lines (screen segments, offset by the picture origin)."""
    overlay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for seg in segs:
        (ax, ay), (bx, by) = seg[0], seg[1]
        col = tuple(seg[2]) if len(seg) > 2 else (40, 40, 120)
        ax, ay, bx, by = ax + off[0], ay + off[1], bx + off[0], by + off[1]
        n = max(abs(bx - ax), abs(by - ay))
        if n < 1:
            continue
        t = 0.0
        while t < n:
            t1 = min(n, t + dash)
            p0 = (ax + (bx - ax) * t / n, ay + (by - ay) * t / n)
            p1 = (ax + (bx - ax) * t1 / n, ay + (by - ay) * t1 / n)
            od.line([p0, p1], fill=(255, 255, 255, 210), width=9)
            od.line([p0, p1], fill=col + (240,), width=5)
            t += dash + gap
    canvas.alpha_composite(overlay)


def _draw_compass(canvas, cam, compass, c, r, fnt):
    """Small direction rose: one arm per {'+x': 'E', ...} entry, drawn along
    the direction's screen projection (arms seen end-on are skipped)."""
    d = ImageDraw.Draw(canvas)
    cx, cy = c
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(196, 192, 184),
              width=2)
    o = cam.project(np.zeros(3))
    first = True
    for key, text in compass.items():
        v = np.zeros(3)
        v['xyz'.index(key[1])] = 1.0 if key[0] == '+' else -1.0
        p = cam.project(v)
        sx, sy = float(p[0] - o[0]), float(p[1] - o[1])
        n = (sx * sx + sy * sy) ** 0.5
        if n < 0.25:
            continue
        sx, sy = sx / n, sy / n
        arm = r * 0.52
        d.line([(cx, cy), (cx + sx * arm, cy + sy * arm)], fill=INK if first else (90, 90, 98),
               width=4 if first else 2)
        tw = d.textlength(text, font=fnt)
        tx, ty = cx + sx * r * 0.76, cy + sy * r * 0.76
        d.text((tx - tw / 2, ty - fnt.size * 0.62), text, font=fnt, fill=INK)
        first = False
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)


# ======================================================================
# Label layout
# ======================================================================
def _stack(order, items, top, bottom, h, gap, sizes=None):
    """Box top y of each item stacked in `order` (top first), each as near
    its target y (`items`, the middle of its rows) as the others allow."""
    n = len(items)
    sizes = sizes or [1] * n
    tall = [sizes[i] * (h + gap) - gap for i in range(n)]
    ys = [items[i] - tall[i] / 2 for i in order]
    for k in range(len(order)):
        lo = top if k == 0 else ys[k - 1] + tall[order[k - 1]] + gap
        ys[k] = max(ys[k], lo)
    over = ys[-1] + tall[order[-1]] - bottom if order else 0
    if over > 0:
        ys[-1] -= over
        for k in range(len(order) - 2, -1, -1):
            ys[k] = min(ys[k], ys[k + 1] - tall[order[k]] - gap)
    out = [0.0] * n
    for k, i in enumerate(order):
        out[i] = ys[k]
    return out


def label_groups(labels, sides=None):
    """The labels as groups of indices: a run of labels at one point on one
    side (a long label split in pieces) stays together, in its order."""
    sides = sides or [lb.side for lb in labels]
    groups = []
    for i, lb in enumerate(labels):
        if groups and labels[groups[-1][-1]].at == lb.at and sides[groups[-1][-1]] == sides[i]:
            groups[-1].append(i)
        else:
            groups.append([i])
    return groups


def choose_sides(labels, camera, cx, gw, slack=2):
    """The column ('left' or 'right') of each label: a label's own side if
    it says one, else by where its point falls on the screen (left of the
    middle `cx` of a picture `gw` wide -> left). Then, while one column has
    more than `slack` rows over the other, the 'auto' group nearest the
    middle on the longer side moves across, so neither column runs long."""
    sides = [lb.side for lb in labels]
    groups = label_groups(labels, sides)
    free = []
    for g in groups:
        if sides[g[0]] in ('left', 'right'):
            continue
        x = float(camera.project(np.asarray(labels[g[0]].at, float))[0])
        side = 'left' if x < cx - gw * 0.08 else 'right'
        for i in g:
            sides[i] = side
        free.append((g, x))
    while True:
        rows = {s: sides.count(s) for s in ('left', 'right')}
        long_, short = ('left', 'right') if rows['left'] > rows['right'] else ('right', 'left')
        diff = rows[long_] - rows[short]
        if diff <= slack:
            return sides
        movable = [(g, x) for g, x in free if sides[g[0]] == long_ and abs(diff - 2 * len(g)) < diff]
        if not movable:
            return sides
        g, _ = (max if long_ == 'left' else min)(movable, key=lambda gx: gx[1])
        for i in g:
            sides[i] = short


def _column_order(groups, targets, col_x, tie, top, bottom, h, gap, heights=None):
    """The order (top first) and box top y of each group of one column:
    first by the height of its point, then one group at a time moves to
    another place in the column while that leaves fewer leader lines
    crossing (each move must lower the count, so it ends); if any still
    cross, the whole column is tried a quarter row to a row up or down, and
    the place with the fewest crossings kept. `col_x[i]` is where the
    leader of label i leaves its box; `heights[i]` is label i's box height
    (default `h`: one line)."""
    n = len(groups)
    hs = heights or [h] * len(targets)
    off = {}                                       # each label's top below its group's top
    tall = []
    for g in groups:
        o = 0
        for i in g:
            off[i] = o
            o += hs[i] + gap
        tall.append(o - gap)
    want = [targets[g[0]][1] for g in groups]
    pitch = h + gap
    sizes = [(t + gap) / pitch for t in tall]

    def place(order, shift=0.0):
        ys = _stack(order, [w + shift for w in want], top, bottom, h, gap, sizes)
        return ys, [Leader('', '', None, (col_x[i], ys[k] + off[i] + hs[i] / 2), targets[i])
                    for k, g in enumerate(groups) for i in g]

    order = sorted(range(n), key=lambda k: (round(want[k] / 4), tie[groups[k][0]]))
    ys, leaders = place(order)
    best = leader_crossings(leaders)
    for _ in range(2 * n):
        if not best:
            break
        better = False
        for k in range(n):                          # each group, tried at every other place
            rest = order[:k] + order[k + 1:]
            for j in range(n):
                if j == k:
                    continue
                o = rest[:j] + [order[k]] + rest[j:]
                ys2, lead2 = place(o)
                c = leader_crossings(lead2)
                if c < best:
                    order, ys, best, better = o, ys2, c, True
                    break
            if better:
                break
        if not better:
            break
    if best:                                        # still crossing: the whole column a little up or down
        for f in (0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0, -1.0):
            ys2, lead2 = place(order, f * pitch)
            c = leader_crossings(lead2)
            if c < best:
                ys, best = ys2, c
                if not c:
                    break
    return ys


CROSS_COST = 600                 # px of leader over the picture one crossing is worth (refine_sides)


def refine_sides(labels, sides, targets, mask, col_x, top, bottom, h, gap, rows_max, edge=None,
                 fewer=False, heights=None):
    """Move the free labels (Label.free) between the columns while that lowers
    the layout's cost: CROSS_COST for each pair of crossing leaders, plus each
    pixel of leader over the picture (`mask` true). A side the first pass
    chose by where its point falls is kept unless the other is cheaper: a
    leader that would cross the building to reach its column goes to the
    other. Neither column grows past `rows_max` rows. `targets[i]`: label
    i's point on the canvas; `col_x`: {side: x where its leaders leave the
    column}; `edge(i, side)`: label i's point when it stands on `side`
    (default its target); with `fewer`, a move must also leave fewer
    crossings (for sides a scene chose on purpose: they change only to
    untangle leaders). `heights[i]`: label i's box height (default `h`); a
    column's rows are counted in one-line rows. Moves one group at a time, the best move first;
    while leaders cross and no move alone helps, a group from each column
    may swap places, if that leaves fewer crossings. Groups and sides go in order,
    so the result is the same every time -> sides."""
    sides = list(sides)
    groups = [g for g in label_groups(labels, sides) if all(labels[i].free for i in g)]
    if not groups:
        return sides
    edge = edge or (lambda i, side: targets[i])
    hs = heights or [h] * len(labels)
    unit = [(x + gap) / (h + gap) for x in hs]
    rows = lambda sd, side: sum(u for u, s_ in zip(unit, sd) if s_ == side)   # noqa: E731
    tie = lambda sd: [-targets[i][0] if sd[i] == 'right' else targets[i][0] for i in range(len(labels))]   # noqa: E731

    def cost(sd):
        """(the layout's cost, its crossings)."""
        leaders, over = [], 0
        tgt = [edge(i, sd[i]) for i in range(len(labels))]
        tb = tie(sd)
        for side in ('left', 'right'):
            gs = [g for g in label_groups(labels, sd) if sd[g[0]] == side]
            if not gs:
                continue
            cx = [col_x[side]] * len(labels)
            ys = _column_order(gs, tgt, cx, tb, top, bottom, h, gap, hs)
            for g, y0 in zip(gs, ys):
                o = 0
                for i in g:
                    a = (col_x[side], y0 + o + hs[i] / 2)
                    o += hs[i] + gap
                    leaders.append(Leader('', side, None, a, tgt[i]))
                    over += _over(mask, a, tgt[i])
        n = leader_crossings(leaders)
        return CROSS_COST * n + over, n

    best, crossed = cost(sides)
    if fewer and not crossed:
        return sides
    for _ in range(2 * len(groups)):
        pick = None
        for g in groups:
            to = 'left' if sides[g[0]] == 'right' else 'right'
            if rows(sides, to) + sum(unit[i] for i in g) > rows_max + 1e-9:
                continue
            sd = list(sides)
            for i in g:
                sd[i] = to
            c, n = cost(sd)
            if c < best - 1e-9 and (not fewer or n < crossed) and (pick is None or c < pick[0]):
                pick = (c, n, sd)
        if pick is None and crossed:                 # no move alone helps: a group from each side, swapped
            for a in groups:
                for g in groups:
                    if sides[a[0]] != 'left' or sides[g[0]] != 'right':
                        continue
                    ua, ug = sum(unit[i] for i in a), sum(unit[i] for i in g)
                    if (rows(sides, 'left') - ua + ug > rows_max + 1e-9
                            or rows(sides, 'right') - ug + ua > rows_max + 1e-9):
                        continue
                    sd = list(sides)
                    for i in a:
                        sd[i] = 'right'
                    for i in g:
                        sd[i] = 'left'
                    c, n = cost(sd)
                    if n < crossed and c < best - 1e-9 and (pick is None or c < pick[0]):
                        pick = (c, n, sd)
        if pick is None:
            break
        best, crossed, sides = pick
    return sides


def _over(mask, a, b):
    """How many pixels of the line a-b lie on the picture (`mask` true)."""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    xs = np.linspace(a[0], b[0], n).round().astype(int)
    ys = np.linspace(a[1], b[1], n).round().astype(int)
    ok = (xs >= 0) & (ys >= 0) & (xs < mask.shape[1]) & (ys < mask.shape[0])
    return int(mask[ys[ok], xs[ok]].sum())


# ======================================================================
# Canvas layout
# ======================================================================
MIN_FILL = 0.9     # a picture with an automatic scale is at least this share of min_long_side long
COL_GAP = 36       # px between a label column and the drawing (or its ruler): room for the leaders
CROP_PAD = 8       # px of background kept round the drawing (its blocks, glow and label points)
LABEL_MAX_W = 320  # px: a label's text wraps to lines no wider than this (a box of several lines)
MIN_TEXT_W = 600   # px: a title or note wraps at the content's width, but never narrower than this
MIN_CANVAS_LONG = 1600   # px: a fixed-scale render the earlier layout made at least this long is drawn
#                          bigger, not padded, when the tighter layout would make it shorter


def wrap_text(text, fnt, width, draw=None):
    """`text` as lines no wider than `width` px in `fnt`, broken at spaces
    (a word wider than that stands on a line of its own); a newline in
    `text` always starts a new line."""
    draw = draw or ImageDraw.Draw(Image.new('RGB', (1, 1)))
    out = []
    for para in text.split('\n'):
        if draw.textlength(para, font=fnt) <= width:   # kept as written, spaces and all
            out.append(para)
            continue
        cur = ''
        for word in para.split(' '):
            if cur and draw.textlength(cur + ' ' + word, font=fnt) > width:
                out.append(cur)
                cur = word
            else:
                cur = cur + ' ' + word if cur else word
        out.append(cur)
    return out


def _tight(geo, to_screen, points, background, top=CROP_PAD):
    """The picture cut to what it draws (every pixel off the background) and
    the canvas points in `points` (label targets, guide ends), with CROP_PAD
    round it (`top` above): the glow room rasterize leaves round the blocks
    is mostly empty. -> (picture, to_screen for the cut picture)."""
    a = np.asarray(geo, np.int16)
    on = np.abs(a - np.asarray(background, np.int16)).max(axis=2) > 0
    ys, xs = np.nonzero(on)
    if not len(xs):
        return geo, to_screen
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    for px, py in points:
        x0, x1 = min(x0, math.floor(px)), max(x1, math.ceil(px))
        y0, y1 = min(y0, math.floor(py)), max(y1, math.ceil(py))
    x0, y0 = max(0, int(x0) - CROP_PAD), max(0, int(y0) - top)
    x1, y1 = min(geo.size[0], int(x1) + CROP_PAD), min(geo.size[1], int(y1) + CROP_PAD)
    if (x0, y0, x1, y1) == (0, 0) + geo.size:
        return geo, to_screen

    def cut(p):
        x, y = to_screen(p)
        return x - x0, y - y0
    return geo.crop((x0, y0, x1, y1)), cut


# ======================================================================
# Public entry point
# ======================================================================
def render(world: World, camera: Camera, path, labels=(), title=None, note=None,
           scale=None, min_long_side=1800, ruler=False, grid=False, clip=None,
           ruler_vfmt=None, ruler_vtitle=None, ruler_hfmt=None, ruler_htitle=None,
           ruler_hmap=None, ruler_vmap=None, ruler_every=1, ruler_major=5, ruler_size=None,
           compass=None, guides=(), style: Style | None = None, light_world=None,
           overlay=None, layout=None, refine=False, min_canvas=None):
    """Render `world` with `camera` to the PNG at `path`.

    labels: list of Label / L(text, (x, y, z)) anchored to world points.
    scale:  pixels per block; by default chosen so the image's long side is
            about `min_long_side` px.
    ruler:  block ruler along bottom/left (ortho views). grid: faint block grid.
    clip:   dict like {'x': (4, None), 'y': (None, 11)} - keep only blocks in
            these inclusive ranges (cutaways).
    light_world: with Style(sky=...), the world whose sky light shades the
            faces (default: the world as drawn, after `clip`); pass the whole
            build to keep its lighting in a close-up of a part of it.
    ruler_hmap / ruler_vmap / ruler_every / ruler_major / ruler_hfmt /
    ruler_htitle: see draw_ruler (e.g. show a site's world coordinates);
            ruler_size: ruler font px (default from the scale).
    compass: {'+x': 'E', '-z': 'N', ...} draws a small direction rose in the
            top right corner (directions seen end-on are left out).
    guides: [((x, y, z), (x, y, z)[, (r, g, b)]), ...] dashed lines between
            world points drawn over the picture (e.g. chunk or plot boundaries).
    overlay: optional callable(canvas, to_canvas), called after the picture,
            rulers, guides and compass are drawn and before the labels;
            to_canvas((x, y, z)) maps a world point to canvas pixels, so a
            scene can draw its own marks at world points (e.g. text on a plan).
    layout: optional list; each drawn label is appended to it as a Leader
            (see leader_crossings), to measure how tidy the labels are.
    min_canvas: with a fixed `scale`, the long side (px) below which the
            drawing is drawn bigger to reach it (default: MIN_CANVAS_LONG,
            but only for a picture the earlier, looser layout made that long;
            0 under an `_`-named folder, an intermediate tile a scene lays
            out on a sheet of its own). No canvas is padded with background.
    refine: move free labels (Label.free) to the other column when that
            leaves fewer crossing leaders and less leader over the picture
            (refine_sides); 'crossings': only when that leaves fewer
            crossings. The canvas grows no taller for it. With a ruler,
            a label moved to the left points at a whole y (a block edge), so
            its leader passes between the ruler's numbers.
    """
    style = style or Style()
    if clip:
        world = world.clipped(**clip)
    auto_scale = scale is None
    fl = font(style.label_size)
    ft = font(int(style.label_size * 1.25))
    fn = font(int(style.label_size * 0.85), bold=False)
    tmp = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    box_pad = 12
    lab_h = style.label_size + 2 * box_pad
    labels = list(labels)

    # first pass at unit scale to learn geometry size and label sides
    quads = collect_quads(world, camera)
    minx, miny, maxx, maxy = _bounds(quads, camera)
    gw, gh = maxx - minx, maxy - miny
    cx = (minx + maxx) / 2
    sides = choose_sides(labels, camera, cx, gw)
    m = style.margin
    line_h = int(style.label_size * 1.25)           # a label's further lines
    wraps = {}

    def lines_of(text):
        if text not in wraps:
            wraps[text] = wrap_text(text, fl, LABEL_MAX_W, tmp)
        return wraps[text]

    def label_sizes():
        """Each label's box text width and box height: wrapped at LABEL_MAX_W."""
        ws = [max(tmp.textlength(t, font=fl) for t in lines_of(lb.text)) for lb in labels]
        hs = [lab_h + line_h * (len(lines_of(lb.text)) - 1) for lb in labels]
        return ws, hs
    widths, heights = label_sizes()

    def col_widths():
        return {s: max([w for w, sd in zip(widths, sides) if sd == s], default=0) for s in ('left', 'right')}

    def col_room():
        """The room each label column takes beside the drawing."""
        return {s: (colw[s] + 2 * box_pad + COL_GAP) if colw[s] else 0 for s in colw}
    colw = col_widths()
    colw_raw = {s: max([tmp.textlength(lb.text, font=fl) for lb, sd in zip(labels, sides) if sd == s],
                       default=0) for s in ('left', 'right')}   # unwrapped, as the earlier layout had them
    extra_w = sum(col_room().values()) + 2 * m
    ruler_extra = 120 if ruler else 0
    if scale is None:
        scale_w = (min_long_side - extra_w - ruler_extra) / gw
        scale_h = (min_long_side - 2 * m - ruler_extra) / gh
        scale = max(scale_w, scale_h) if gw >= gh else scale_h
        scale = max(12, min(scale, 120))
        # keep the long side at the target: a wider picture shows smaller on a page
        while (gw * scale + extra_w + ruler_extra) > min_long_side and \
                (gh * scale) < (gw * scale + extra_w):
            scale *= 0.95
    scale = float(scale)

    def ruler_font_px(scale):
        return ruler_size or max(11, int(scale * 0.42))

    def picture(scale):
        """The drawing at `scale`, cut to what it draws -> (picture, to_screen,
        the uncut picture's size)."""
        img, to_scr, _ = rasterize(world, camera, scale, style, light_world)
        pts = [to_scr(lb.at) for lb in labels] + [to_scr(p) for g in guides for p in g[:2]]
        top = max(CROP_PAD, int(ruler_font_px(scale) * 2.3)) if ruler else CROP_PAD   # the ruler's axis title
        img2, to_scr2 = _tight(img, to_scr, pts, style.background, top)
        return img2, to_scr2, img.size
    geo, to_screen, full = picture(scale)
    GW, GH = geo.size

    # canvas layout
    title_h1 = int(ft.size * 1.9) if title else 0       # one line of title
    rose = int(ft.size * 3.6) if compass else 0

    def ruler_room(scale, fit=False):
        """The ruler's room at the left and bottom, at this scale: at the left
        as wide as its widest number or title (with `fit`, the earlier
        layout's fixed 70 px unless the numbers are formatted)."""
        r_left = 70 if ruler else 0
        if ruler and (not fit or ruler_vfmt or ruler_vtitle or ruler_vmap):
            rf = font(ruler_font_px(scale), bold=True)
            (lo, hi) = world.bounds()
            vi = _axis(-camera.down)[0]
            texts = [ruler_vfmt(v) if ruler_vfmt else str((ruler_vmap or (lambda q: q))(v))
                     for v in range(lo[vi], hi[vi] + 1)]
            texts.append(ruler_vtitle or ('' if fit else 'xyz'[vi]))
            r_left = int(max(tmp.textlength(t, font=rf) for t in texts) + 40)
        r_bot = max(100, int(ruler_font_px(scale) * 3.4) + 24) if ruler else 0
        return r_left, r_bot
    r_left, r_bot = ruler_room(scale)
    pitch = lab_h + style.label_gap

    def column_h(side):
        return sum(hh + style.label_gap for hh, sd in zip(heights, sides) if sd == side)
    if refine and any(lb.free for lb in labels):
        vert = ruler and abs(abs(float(camera.down[1])) - 1) < 1e-9   # an elevation: y runs up the ruler

        def at(i, side):
            lb = labels[i]
            if vert and lb.free and side == 'left' and lb.side != 'left':
                return (lb.at[0], round(lb.at[1]), lb.at[2])
            return lb.at
        mask = np.abs(np.asarray(geo, np.int16) - np.asarray(style.background, np.int16)).max(axis=2) > 6
        stack0 = max(column_h('left'), column_h('right'))
        rows0 = stack0 / pitch
        top0 = -max(0, (stack0 - GH - r_bot) // 2)
        bot0 = top0 + max(GH + r_bot, stack0)
        rows_max = max(rows0, (GH + r_bot) // pitch)
        col0 = {'left': -(COL_GAP + r_left), 'right': GW + COL_GAP}
        scr = {}

        def edge(i, side):
            p = at(i, side)
            if p not in scr:
                scr[p] = tuple(to_screen(p))
            return scr[p]
        tg = [edge(i, sides[i]) for i in range(len(labels))]
        sides = refine_sides(labels, sides, tg, mask, col0, top0, bot0, lab_h, style.label_gap, rows_max, edge,
                             fewer=refine == 'crossings', heights=heights)
        labels = [Label(lb.text, at(i, sides[i]), sides[i], lb.free) for i, lb in enumerate(labels)]
        colw = col_widths()
        colw_raw = {s: max([tmp.textlength(lb.text, font=fl) for lb, sd in zip(labels, sides) if sd == s],
                           default=0) for s in ('left', 'right')}
    stack_h = max(column_h('left'), column_h('right'))
    room = col_room()
    left_w, right_w = room['left'], room['right']

    def text_block(content_w):
        """The title's and note's lines wrapped to the content's width (at least
        MIN_TEXT_W), and the heights of their bands."""
        text_max = max(content_w, MIN_TEXT_W)
        tl = wrap_text(title, ft, text_max - (rose + 40 if rose else 0), tmp) if title else []
        nl = wrap_text(note, fn, text_max, tmp) if note else []
        th = int(ft.size * (1.9 + 1.3 * (len(tl) - 1))) if tl else 0
        if compass:
            th = max(th, rose + 16)
        nh = int(fn.size * (0.6 + 1.4 * len(nl))) if nl else 0
        tw = max([tmp.textlength(t, font=ft) + (rose + 40 if rose else 0) for t in tl] +
                 [tmp.textlength(t, font=fn) for t in nl] + [0])
        return tl, nl, th, nh, tw

    def canvas_size():
        cw = int(left_w + r_left + GW + right_w)
        _, _, th, nh, tw = text_block(cw)
        return int(2 * m + max(cw, math.ceil(tw))), int(2 * m + th + max(GH + r_bot, stack_h) + nh)

    def legacy_long():
        """The long side the earlier, looser layout gave this picture (labels
        on one line, wider gaps and margins, the canvas as wide as its title)."""
        fit = {s: (colw_raw[s] + 2 * box_pad + 70) if colw_raw[s] else 0 for s in colw_raw}
        FW, FH = full
        lw = 2 * 48 + fit['left'] + ruler_room(scale, fit=True)[0] + FW + fit['right']
        raw = note.split('\n') if note else []
        tw = max(([tmp.textlength(title, font=ft) + (rose + 40 if rose else 0)] if title else [0]) +
                 [tmp.textlength(t, font=fn) for t in raw])
        lw = max(lw, tw + 2 * 48)
        th = max(title_h1, rose + 16) if compass else title_h1
        rows = max(sides.count('left'), sides.count('right'))
        lh = 2 * 48 + th + max(FH + r_bot, rows * pitch) + (int(fn.size * (0.6 + 1.4 * len(raw))) if raw else 0)
        return max(lw, lh)

    # the long side to reach: with an automatic scale about min_long_side
    # (the first guess can miss it once refine has moved labels between the
    # columns); a fixed scale is kept unless the earlier layout made the
    # picture at least MIN_CANVAS_LONG long and the tighter one would not:
    # then the drawing is drawn bigger to fill it (no empty padding)
    hi = math.inf
    if auto_scale:
        want, hi = MIN_FILL * min_long_side, min_long_side * 1.04
    elif min_canvas is None:
        tile = any(part.startswith('_') for part in os.path.normpath(os.path.dirname(str(path))).split(os.sep))
        want = MIN_CANVAS_LONG if not tile and legacy_long() >= MIN_CANVAS_LONG else 0
    else:
        want = min_canvas
    W, H = canvas_size()
    if (max(W, H) < want and scale < 120) or max(W, H) > hi:
        goal = want if max(W, H) < want else min_long_side
        kw = (goal - (W - GW)) / GW
        kh = (goal - (H - GH)) / GH if GH + r_bot >= stack_h else math.inf
        k = min(kw, kh)
        if (max(W, H) < want and k > 1.01) or (max(W, H) > hi and 0 < k < 0.99):
            scale = max(12.0, min(120.0, scale * k))
            geo, to_screen, full = picture(scale)
            GW, GH = geo.size
            r_left, r_bot = ruler_room(scale)
    body_h = max(GH + r_bot, stack_h)
    content_w = int(left_w + r_left + GW + right_w)
    title_lines, note_lines, title_h, note_h, text_w = text_block(content_w)
    inner_w = max(content_w, int(math.ceil(text_w)))
    W = int(m + inner_w + m)
    H = int(m + title_h + body_h + note_h + m)
    cx0 = m + (inner_w - content_w) // 2              # the content, centred under a wider title
    gx = cx0 + left_w + r_left
    gy = m + title_h + max(0, (stack_h - GH - r_bot) // 2)
    canvas = Image.new('RGBA', (W, H), style.background + (255,))
    canvas.paste(geo, (int(gx), int(gy)))
    d = ImageDraw.Draw(canvas)

    if ruler:
        draw_ruler(canvas, camera, to_screen, world, scale, grid=grid, img_off=(gx, gy),
                   geo_box=(gx, gy, gx + GW, gy + GH), vfmt=ruler_vfmt, vtitle=ruler_vtitle,
                   hfmt=ruler_hfmt, htitle=ruler_htitle, hmap=ruler_hmap, vmap=ruler_vmap,
                   every=ruler_every, major=ruler_major, size=ruler_size)
    if guides:
        _draw_guides(canvas, [(to_screen(g[0]), to_screen(g[1])) + tuple(g[2:]) for g in guides],
                     (gx, gy))
    if compass:
        _draw_compass(canvas, camera, compass, (W - m - rose / 2, m + rose / 2), rose / 2, fl)

    if overlay:
        overlay(canvas, lambda p: tuple(a + b for a, b in zip(to_screen(p), (gx, gy))))
    d = ImageDraw.Draw(canvas)
    for i, line in enumerate(title_lines):
        d.text((m, m + ft.size * 1.3 * i), line, font=ft, fill=INK)
    for i, line in enumerate(note_lines):
        d.text((m, H - m - fn.size * (1 + 1.4 * (len(note_lines) - 1 - i))), line, font=fn,
               fill=(70, 70, 78))

    # labels
    targets = []
    for lb in labels:
        x, y = to_screen(lb.at)
        targets.append((x + gx, y + gy))
    top_lim = m + title_h
    bot_lim = H - m - note_h
    boxes = []                       # drawn after every leader, so no line crosses a box
    right_x0 = cx0 + content_w - colw['right'] - 2 * box_pad
    left_x1 = cx0 + colw['left'] + 2 * box_pad     # the left column is right-aligned: every
    col_x = [right_x0 if sides[i] == 'right' else left_x1 for i in range(len(labels))]   # leader starts on one line
    # on one row, the point nearest the label column gets the top label
    tie = [-targets[i][0] if sides[i] == 'right' else targets[i][0] for i in range(len(labels))]
    mask = None
    if layout is not None:           # the picture's pixels, to measure leaders over it
        mask = np.zeros((H, W), bool)
        bgd = np.abs(np.asarray(geo, np.int16) - np.asarray(style.background, np.int16)).max(axis=2) > 6
        mask[int(gy):int(gy) + GH, int(gx):int(gx) + GW] = bgd[:H - int(gy), :W - int(gx)]
    for side in ('left', 'right'):
        groups = [g for g in label_groups(labels, sides) if sides[g[0]] == side]
        if not groups:
            continue
        ys = _column_order(groups, targets, col_x, tie, top_lim, bot_lim, lab_h, style.label_gap, heights)
        for g, y0 in zip(groups, ys):
            y = y0
            for i in g:
                lb = labels[i]
                bh = heights[i]
                bx0 = right_x0 if side == 'right' else left_x1 - widths[i] - 2 * box_pad
                bx1 = bx0 + widths[i] + 2 * box_pad
                tx, ty = targets[i]
                anchor = (bx0, y + bh / 2) if side == 'right' else (bx1, y + bh / 2)
                d.line([anchor, (tx, ty)], fill=(255, 255, 255, 255), width=5)
                d.line([anchor, (tx, ty)], fill=INK, width=2)
                d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=INK, outline=(255, 255, 255), width=2)
                boxes.append((bx0, y, bx1, bh, lines_of(lb.text)))
                if layout is not None:
                    layout.append(Leader(lb.text, side, (bx0, y, bx1, y + bh), anchor, (tx, ty),
                                         _over(mask, anchor, (tx, ty))))
                y += bh + style.label_gap
    for bx0, y, bx1, bh, lines in boxes:
        d.rounded_rectangle([bx0, y, bx1, y + bh], 9, fill=(255, 255, 255),
                            outline=(196, 192, 184), width=2)
        for k, line in enumerate(lines):
            d.text((bx0 + box_pad, y + box_pad - 2 + k * line_h), line, font=fl, fill=INK)

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    canvas.convert('RGB').save(path)
    print(f'wrote {path}  {W}x{H}  ({scale:.1f} px/block)')
    return path
