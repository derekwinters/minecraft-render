"""Procedural 16x16 block textures, drawn in a Minecraft-like pixel style.

Every generator returns a uint8 numpy array of shape (16, 16, 4) (RGBA), with
row 0 at the top of the face. Generators are deterministic (seeded from their
name) so renders are stable between runs. Nothing here is copied from real
Minecraft assets; the patterns are written from scratch.

Readability rules of thumb: keep per-pixel noise small (+-6..10), make the
structural lines (mortar, seams, borders) clearly darker, and give each brick
or tile a 1 px highlight on its top/left edge so the pattern survives being
drawn at 2-3 screen pixels per texel.
"""
from __future__ import annotations

import zlib

from .lazy import lazy_module

np = lazy_module('numpy')   # imported on first use (lazy.py): palette.py imports this module

N = 16


def rng_for(name: str) -> np.random.Generator:
    return np.random.default_rng(zlib.crc32(name.encode()))


def solid(color, alpha=255):
    t = np.zeros((N, N, 4), np.float32)
    t[..., :3] = color
    t[..., 3] = alpha
    return t


def noise(t, rng, amp, mask=None):
    """Add per-pixel brightness noise (same offset on r, g, b)."""
    n = rng.uniform(-amp, amp, (N, N, 1)).astype(np.float32)
    if mask is not None:
        n = n * mask[..., None]
    t[..., :3] += n
    return t


def done(t):
    return np.clip(t, 0, 255).astype(np.uint8)


# Mean colour of each vanilla block, averaged over its block model's textures
# (Java Edition 1.20.4). Source: the published table blockmodel_avgs.csv in the
# open-source project RandomGamingDev/mc_block_color_mapper on GitHub. Only these
# averages are used; the textures themselves are drawn from scratch. calibrate()
# scales a generated texture so its mean matches, so the renders' brightness and
# the contrast between blocks (e.g. polished diorite against stone bricks) match
# the game. tests/test_texture_brightness.py checks every entry.
REFERENCE_MEANS = {
    'stone': (126, 126, 126),
    'stone_bricks': (122, 122, 122),
    'cracked_stone_bricks': (118, 118, 118),
    'mossy_stone_bricks': (116, 121, 106),
    'chiseled_stone_bricks': (120, 119, 120),
    'cobblestone': (128, 127, 127),
    'mossy_cobblestone': (109, 118, 93),
    'smooth_stone': (161, 161, 161),
    'gravel': (132, 128, 127),
    'andesite': (136, 136, 137),
    'polished_andesite': (132, 135, 134),
    'diorite': (189, 189, 190),
    'polished_diorite': (195, 195, 197),
    'polished_granite': (155, 107, 89),
    'calcite': (224, 225, 221),
    'tuff_bricks': (98, 103, 95),
    'polished_tuff': (98, 104, 100),
    'chiseled_tuff': (90, 95, 88),
    'deepslate': (83, 83, 86),
    'cobbled_deepslate': (77, 77, 80),
    'deepslate_bricks': (71, 71, 71),
    'cracked_deepslate_bricks': (64, 64, 65),
    'deepslate_tiles': (56, 55, 56),
    'polished_deepslate': (72, 72, 73),
    'chiseled_deepslate': (55, 55, 56),
    'blackstone': (42, 36, 42),
    'polished_blackstone': (53, 49, 57),
    'polished_blackstone_bricks': (48, 43, 50),
    'cracked_polished_blackstone_bricks': (44, 38, 44),
}


LUMA = (0.299, 0.587, 0.114)     # luma weights (calibrate)


def calibrate(t, name, hue=True):
    """Scale float texture t so the mean colour of its opaque pixels matches
    REFERENCE_MEANS[name]; keeps the pattern, fixes the level. With hue=True
    each channel is scaled (fixing a colour cast too); with hue=False only the
    brightness is, for textures that mix two materials (stone and moss) in
    other proportions than the game, where a per-channel scale would tint both."""
    ref = np.array(REFERENCE_MEANS[name], np.float32)
    t = np.clip(t, 0, 255).astype(np.float32)
    op = t[..., 3] > 0
    luma = np.array(LUMA, np.float32)
    for _ in range(3):           # repeat: clipping at 255 can leave a small shortfall
        mean = t[..., :3][op].mean(axis=0)
        if hue:
            k = ref / np.maximum(mean, 1.0)
        else:
            k = float(ref @ luma) / max(float(mean @ luma), 1.0)
        t[..., :3] = np.clip(t[..., :3] * k, 0, 255)
    return t


def shade_rect(t, r0, c0, r1, c1, delta):
    """Brighten (delta>0) or darken a rect (inclusive rows/cols)."""
    t[r0:r1 + 1, c0:c1 + 1, :3] += delta


# ---------------------------------------------------------------- patterns
def bricks(base, mortar, rng, row_h=4, brick_w=8, offset=4, amp=6, hi=16, lo=-10,
           first_offset=0, left_hi=0, right_lo=0, tone=7):
    """Running-bond bricks. Each row is row_h px: (row_h-1) brick + 1 mortar.
    hi/lo brighten the top and darken the bottom pixel row of each brick;
    left_hi/right_lo do the same for its left and right pixel columns."""
    t = solid(base)
    noise(t, rng, amp)
    for r0 in range(0, N, row_h):
        row = r0 // row_h
        off = (first_offset + row * offset) % brick_w
        row_h = min(row_h, N - r0)
        # mortar line at the bottom of each row
        t[r0 + row_h - 1, :, :3] = mortar
        # vertical joints
        for c in range(off - brick_w, N, brick_w):
            if 0 <= c < N:
                t[r0:r0 + row_h - 1, c, :3] = mortar
        # per-brick tone, highlight top edge, shadow bottom edge
        for c0 in range(off - brick_w, N, brick_w):
            a, b = max(c0 + 1, 0), min(c0 + brick_w - 1, N - 1)
            if a > b:
                continue
            t[r0:r0 + row_h - 1, a:b + 1, :3] += rng.uniform(-tone, tone)
            t[r0, a:b + 1, :3] += hi
            t[r0 + row_h - 2, a:b + 1, :3] += lo
            if left_hi or right_lo:
                if c0 + 1 >= 0:          # a brick cut by the tile edge has no own left side
                    t[r0 + 1:r0 + row_h - 2, a, :3] += left_hi
                if c0 + brick_w - 1 <= N - 1:
                    t[r0 + 1:r0 + row_h - 2, b, :3] += right_lo
    noise(t, rng, 3)
    return t


def tiles(base, gap, rng, size=4, amp=6, hi=14, lo=-12):
    t = solid(base)
    noise(t, rng, amp)
    for r0 in range(0, N, size):
        for c0 in range(0, N, size):
            tone = rng.uniform(-8, 8)
            t[r0:r0 + size, c0:c0 + size, :3] += tone
            t[r0, c0:c0 + size - 1, :3] += hi
            t[r0:r0 + size - 1, c0, :3] += hi * 0.5
            t[r0 + size - 2, c0 + 1:c0 + size - 1, :3] += lo * 0.6
        t[r0 + size - 1, :, :3] = gap
    for c0 in range(0, N, size):
        t[:, c0 + size - 1, :3] = gap
    return t


def bordered(base, rng, edge=-22, inner_hi=10, amp=5, inset=1):
    """Polished-stone look: smooth face with a darker bevelled border."""
    t = solid(base)
    noise(t, rng, amp)
    t[0, :, :3] += edge; t[-1, :, :3] += edge
    t[:, 0, :3] += edge; t[:, -1, :3] += edge
    i = inset
    t[i, i:N - i, :3] += inner_hi
    t[i:N - i, i, :3] += inner_hi * 0.6
    t[N - 1 - i, i:N - i, :3] += -inner_hi * 0.8
    t[i:N - i, N - 1 - i, :3] += -inner_hi * 0.5
    return t


def draw_mask(t, rows, color=None, delta=None, origin=(0, 0)):
    """Paint a small ascii mask ('#' = on) onto t at origin (row, col)."""
    r0, c0 = origin
    for dr, line in enumerate(rows):
        for dc, ch in enumerate(line):
            r, c = r0 + dr, c0 + dc
            if ch == '#' and 0 <= r < N and 0 <= c < N:
                if color is not None:
                    t[r, c, :3] = color
                if delta is not None:
                    t[r, c, :3] += delta
    return t


def crack(t, rng, color, n=2):
    for _ in range(n):
        r, c = rng.integers(2, 14), rng.integers(2, 14)
        for _ in range(rng.integers(5, 9)):
            t[r, c, :3] = color
            r = int(np.clip(r + rng.integers(-1, 2), 0, N - 1))
            c = int(np.clip(c + rng.choice([-1, 1]), 0, N - 1))
    return t


def blobs(base, colors, rng, count=10, rmin=1, rmax=3):
    t = solid(base)
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(count):
        cy, cx = rng.uniform(0, N, 2)
        r = rng.uniform(rmin, rmax)
        col = colors[rng.integers(len(colors))]
        for oy in (-N, 0, N):
            for ox in (-N, 0, N):
                m = (yy - cy - oy) ** 2 + (xx - cx - ox) ** 2 <= r * r
                t[m, :3] = col
    return t


# ---------------------------------------------------------------- deepslate
DS = (78, 78, 84)
DS_MORTAR = (38, 38, 44)


def deepslate_bricks():
    return done(calibrate(bricks(DS, DS_MORTAR, rng_for('deepslate_bricks')), 'deepslate_bricks'))


def cracked_deepslate_bricks():
    rng = rng_for('cracked')
    t = bricks((72, 72, 78), DS_MORTAR, rng)
    crack(t, rng, (30, 30, 35), n=3)
    return done(calibrate(t, 'cracked_deepslate_bricks'))


def deepslate_tiles():
    return done(calibrate(tiles((62, 62, 68), (32, 32, 37), rng_for('deepslate_tiles')), 'deepslate_tiles'))


def polished_deepslate():
    return done(calibrate(bordered((92, 92, 98), rng_for('polished_deepslate')), 'polished_deepslate'))


def chiseled_deepslate():
    t = bordered((88, 88, 94), rng_for('chiseled_deepslate'))
    draw_mask(t, ['##########',
                  '#........#',
                  '#.######.#',
                  '#.#....#.#',
                  '#.#.##.#.#',
                  '#.#.##.#.#',
                  '#.#....#.#',
                  '#.######.#',
                  '#........#',
                  '##########'], color=(52, 52, 58), origin=(3, 3))
    return done(calibrate(t, 'chiseled_deepslate'))


def cobbled_deepslate():
    rng = rng_for('cobbled_deepslate')
    t = solid((44, 44, 50))
    yy, xx = np.mgrid[0:N, 0:N]
    pts = rng.uniform(0, N, (9, 2))
    d = np.full((N, N), 1e9); d2 = np.full((N, N), 1e9); idx = np.zeros((N, N), int)
    for i, (py, px) in enumerate(pts):
        for oy in (-N, 0, N):
            for ox in (-N, 0, N):
                dd = (yy - py - oy) ** 2 + (xx - px - ox) ** 2
                closer = dd < d
                d2 = np.where(closer, d, np.minimum(d2, dd))
                idx = np.where(closer, i, idx)
                d = np.minimum(d, dd)
    edge = (np.sqrt(d2) - np.sqrt(d)) < 1.1
    tones = rng.uniform(70, 96, len(pts))
    for i in range(len(pts)):
        m = (idx == i) & ~edge
        t[m, :3] = tones[i]
    noise(t, rng, 6, mask=(~edge).astype(np.float32))
    return done(calibrate(t, 'cobbled_deepslate'))


# ---------------------------------------------------------------- tuff
TUFF = (112, 114, 104)


def tuff_bricks():
    rng = rng_for('tuff_bricks')
    t = bricks((118, 121, 110), (66, 68, 62), rng, row_h=4, brick_w=8, offset=4,
               amp=5, hi=14, lo=-10, first_offset=2)
    return done(calibrate(t, 'tuff_bricks'))


def polished_tuff():
    return done(calibrate(bordered((122, 125, 115), rng_for('polished_tuff'), edge=-24), 'polished_tuff'))


# One period (8 px) of a greek key / meander, 7 rows tall.
MEANDER = ['#######.',
           '......#.',
           '.####.#.',
           '.#..#.#.',
           '.#....#.',
           '.######.',
           '........']


def chiseled_tuff():
    rng = rng_for('chiseled_tuff')
    t = bordered((124, 127, 117), rng, edge=-26)
    # meander band in rows 4..11 on a slightly darker ground
    shade_rect(t, 4, 1, 11, 14, -10)
    t[3, 1:15, :3] = (78, 80, 74)
    t[12, 1:15, :3] = (78, 80, 74)
    for rep in range(2):
        draw_mask(t, MEANDER, color=(62, 64, 58), origin=(5, 1 + rep * 8 - 0))
    t[4, 1:15, :3] += 12  # highlight under the upper rule
    return done(calibrate(t, 'chiseled_tuff'))


# ---------------------------------------------------------------- wood
def planks(base, seam, rng, board=4):
    t = solid(base)
    noise(t, rng, 5)
    # grain streaks
    for _ in range(10):
        r = rng.integers(0, N); c = rng.integers(0, N - 4); L = rng.integers(3, 7)
        t[r, c:c + L, :3] += rng.choice([-12, 10])
    for i, r0 in enumerate(range(0, N, board)):
        t[r0 + board - 1, :, :3] = seam
        t[r0, :, :3] += 8
        c = (5 + i * 7) % N
        t[r0:r0 + board - 1, c, :3] = seam
    return t


def dark_oak_planks():
    return done(planks((72, 47, 24), (38, 24, 12), rng_for('dark_oak')))


def spruce_planks():
    return done(planks((116, 84, 50), (64, 44, 24), rng_for('spruce')))


def _door(frame, panel, dark, half, rng, window_color=None):
    t = solid(panel)
    noise(t, rng, 5)
    t[:, 0:2, :3] = frame; t[:, 14:16, :3] = frame
    if half == 'upper':
        t[0:2, :, :3] = frame
        if window_color is not None:
            # two small windows
            for c0 in (3, 9):
                t[3:8, c0:c0 + 4, :3] = window_color
                t[3, c0:c0 + 4, :3] += 25
            t[9, 2:14, :3] = dark
        else:
            t[8, 2:14, :3] = dark
    else:
        t[14:16, :, :3] = frame
        t[2, 2:14, :3] = dark
        t[3:13, 7:9, :3] = dark
        t[3:13, 3, :3] += 12; t[3:13, 9, :3] += 12
    return t


def iron_door(half='lower'):
    rng = rng_for('iron_door' + half)
    t = _door((150, 150, 156), (205, 205, 210), (120, 120, 126), half, rng,
              window_color=(70, 72, 78))
    for (r, c) in ((3, 3), (3, 12), (12, 3), (12, 12)):
        t[r, c, :3] = (110, 110, 116)
    if half == 'lower':
        t[7:9, 12:14, :3] = (90, 90, 96)  # handle
    return done(t)


def dark_oak_door(half='lower'):
    rng = rng_for('dark_oak_door' + half)
    t = _door((46, 30, 15), (82, 55, 30), (40, 26, 13), half, rng,
              window_color=(40, 30, 22))
    if half == 'lower':
        t[7:9, 12:14, :3] = (30, 30, 34)
    return done(t)


def oak_door(half='lower'):
    rng = rng_for('oak_door' + half)
    t = _door((132, 102, 58), (170, 136, 84), (100, 76, 42), half, rng,
              window_color=(92, 110, 120))
    if half == 'lower':
        t[7:9, 12:14, :3] = (40, 40, 44)
    return done(t)


def spruce_door(half='lower'):
    rng = rng_for('spruce_door' + half)
    t = _door((84, 60, 34), (114, 82, 48), (62, 42, 22), half, rng)
    if half == 'lower':
        t[7:9, 12:14, :3] = (34, 34, 38)
    return done(t)


def pale_oak_door(half='lower'):
    rng = rng_for('pale_oak_door' + half)
    t = _door((178, 168, 162), (220, 213, 207), (160, 150, 144), half, rng,
              window_color=(120, 130, 136))
    if half == 'lower':
        t[7:9, 12:14, :3] = (70, 70, 74)
    return done(t)


# ---------------------------------------------------------------- gold
def gold_block():
    rng = rng_for('gold_block')
    t = bordered((246, 200, 58), rng, edge=-40, inner_hi=22, amp=4)
    for _ in range(5):
        r, c = rng.integers(2, 13, 2)
        t[r, c:c + 3, :3] += 22
    return done(t)


def iron_block():
    rng = rng_for('iron_block')
    t = bordered((214, 216, 218), rng, edge=-34, inner_hi=16, amp=3)
    for r in (5, 10):
        t[r, 2:14, :3] -= 12
    return done(t)


def beacon():
    """Glassy shell (pale cyan frame) round a bright cyan-white core."""
    rng = rng_for('beacon')
    t = solid((150, 214, 222))
    noise(t, rng, 4)
    t[0, :, :3] = t[-1, :, :3] = (232, 248, 250)
    t[:, 0, :3] = t[:, -1, :3] = (232, 248, 250)
    t[1, 1:15, :3] += 18
    t[4:12, 4:12, :3] = (70, 92, 104)          # obsidian base glimpsed through the glass
    t[5:11, 5:11, :3] = (178, 246, 250)        # the core
    t[6:10, 6:10, :3] = (236, 255, 255)
    return done(t)


def sea_lantern():
    """Pale blue-white glowing block: a light frame, four bright panes and a
    soft cross between them."""
    rng = rng_for('sea_lantern')
    t = solid((196, 222, 216))
    noise(t, rng, 5)
    t[0, :, :3] = t[-1, :, :3] = (150, 184, 182)
    t[:, 0, :3] = t[:, -1, :3] = (150, 184, 182)
    for r0, c0 in ((2, 2), (2, 9), (9, 2), (9, 9)):
        t[r0:r0 + 5, c0:c0 + 5, :3] = (232, 246, 240)
        t[r0 + 1:r0 + 4, c0 + 1:c0 + 4, :3] = (250, 255, 252)
    t[7:9, 1:15, :3] = (176, 208, 204)
    t[1:15, 7:9, :3] = (176, 208, 204)
    return done(t)


def raw_gold_block():
    rng = rng_for('raw_gold')
    t = blobs((214, 158, 40), [(240, 196, 70), (178, 120, 30), (250, 220, 110)], rng, count=14)
    noise(t, rng, 6)
    return done(t)


def gilded_blackstone():
    rng = rng_for('gilded')
    t = blobs((42, 36, 44), [(30, 26, 32), (56, 48, 56)], rng, count=10)
    for _ in range(9):
        r, c = rng.integers(0, 16, 2)
        t[r, c, :3] = (232, 180, 50)
        if c + 1 < N:
            t[r, c + 1, :3] = (196, 140, 36)
    noise(t, rng, 4)
    return done(t)


# ---------------------------------------------------------------- fluids / light
def lava():
    rng = rng_for('lava')
    t = blobs((222, 98, 18), [(250, 150, 30), (255, 196, 60), (196, 70, 14), (240, 120, 24)],
              rng, count=22, rmin=1, rmax=2.6)
    noise(t, rng, 8)
    return done(t)


def candle():
    rng = rng_for('candle')
    t = solid((232, 216, 176))
    noise(t, rng, 6)
    t[:, 0, :3] -= 18
    t[0, :, :3] += 10
    return done(t)


def stick():
    t = solid((110, 80, 44))
    t[:, ::5, :3] -= 18
    return done(t)


def lantern_body():
    t = solid((255, 196, 92))
    t[:, 0:2, :3] = (52, 52, 60); t[:, 14:16, :3] = (52, 52, 60)
    t[0:2, :, :3] = (52, 52, 60); t[14:16, :, :3] = (52, 52, 60)
    t[5:11, 6:10, :3] = (255, 236, 160)
    return done(t)


def iron_dark():
    rng = rng_for('iron_dark')
    t = solid((60, 60, 68))
    noise(t, rng, 6)
    return done(t)


def log_side():
    rng = rng_for('log')
    t = solid((88, 64, 40))
    for c in range(0, N, 3):
        t[:, c, :3] -= 20
    noise(t, rng, 6)
    return done(t)


def ash():
    rng = rng_for('ash')
    t = solid((70, 64, 60))
    noise(t, rng, 10)
    return done(t)


def smoke():
    """Soft grey smoke puff with a translucent round edge (campfire smoke)."""
    rng = rng_for('smoke')
    t = np.zeros((N, N, 4), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(xx - 7.5, yy - 7.5) / 7.5
    t[..., :3] = (205, 203, 200)
    t[..., :3] += rng.normal(0, 8, (N, N, 1))
    t[..., 3] = np.clip(1.0 - d, 0, 1) ** 0.8 * 190
    return done(t)


# ---------------------------------------------------------------- misc
def glass():
    t = solid((210, 232, 240), alpha=50)
    t[0, :, 3] = t[-1, :, 3] = 220
    t[:, 0, 3] = t[:, -1, 3] = 220
    t[0, :, :3] = t[-1, :, :3] = (240, 250, 255)
    t[:, 0, :3] = t[:, -1, :3] = (240, 250, 255)
    for i in range(4):
        t[3 + i, 9 - i, 3] = 200; t[3 + i, 9 - i, :3] = 255
        t[9 + i, 12 - i, 3] = 180; t[9 + i, 12 - i, :3] = 255
    return done(t)


def iron_bars():
    t = np.zeros((N, N, 4), np.float32)
    for c in (1, 5, 9, 13):
        t[:, c:c + 2, :3] = (92, 92, 98)
        t[:, c, :3] = (130, 130, 136)
        t[:, c:c + 2, 3] = 255
    for r in (1, 14):
        t[r:r + 1, :, :3] = (100, 100, 106)
        t[r:r + 1, :, 3] = 255
    return done(t)


def dirt():
    rng = rng_for('dirt')
    t = blobs((122, 86, 58), [(100, 70, 46), (140, 102, 70), (86, 60, 40)], rng, count=16,
              rmin=0.6, rmax=1.4)
    noise(t, rng, 6)
    return done(t)


GRASS = (104, 150, 72)


def grass_top():
    rng = rng_for('grass_top')
    t = solid(GRASS)
    noise(t, rng, 14)
    return done(t)


def grass_side():
    rng = rng_for('grass_side')
    t = dirt().astype(np.float32)
    depth = rng.integers(2, 5, N)
    for c in range(N):
        t[:depth[c], c, :3] = GRASS
        t[:depth[c], c, :3] += rng.uniform(-12, 12)
    return done(t)


def _stone_brick_face(base=(128, 128, 128)):
    """Stone bricks as in the game: two courses of large speckled bricks, each
    with a bright bevel on its top and left edge and a dark one on its bottom
    and right, in thin mortar. The parameters are fitted so the spread of
    brightness (5th, 25th, 50th, 75th, 95th percentile over the mean: about
    0.79, 0.91, 1.00, 1.09, 1.22) matches a plain stone brick wall in an
    in-game screenshot; the bright bevels are what make it read light."""
    return bricks(base, (100, 100, 101), rng_for('stone_bricks'), row_h=8, brick_w=16,
                  offset=8, amp=10, hi=20, lo=-10, left_hi=22, right_lo=-22, tone=5)


def stone_bricks():
    return done(calibrate(_stone_brick_face(), 'stone_bricks'))


def copper_block():
    rng = rng_for('copper')
    t = bordered((196, 108, 76), rng, edge=-34, inner_hi=18, amp=6)
    for _ in range(6):
        r, c = rng.integers(2, 13, 2)
        t[r, c:c + 2, :3] += 20
    return done(t)


def flame():
    """Flame sprite with transparent background (alpha-tested)."""
    t = np.zeros((N, N, 4), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    # teardrop: wide at the bottom, pointed at the top
    w = np.clip((yy - 1) / 14.0, 0, 1) * 7.5
    m = np.abs(xx - 7.5) <= w * np.sqrt(np.clip((15.5 - yy) / 6.0, 0, 1))
    t[m, :3] = (255, 150, 40)
    t[m, 3] = 255
    core = m & (np.abs(xx - 7.5) <= w * 0.45) & (yy > 6)
    t[core, :3] = (255, 236, 150)
    return done(t)


# ---------------------------------------------------------------- campfire
# A campfire log is 4 x 4 px across and 16 px long. Its faces are cut from one
# 16 x 16 sheet (blockrender/shapes.py s_campfire maps them):
#   rows 0-3   the outer long side (bark, grain along the log)
#   rows 4-7   the top (bark)
#   rows 8-11  the inner face, toward the fire (charred, with ember cracks)
#   rows 12-15 columns 0-3: the end grain (charred rim, pale rings); the rest bark
CAMPFIRE_BARK = (104, 80, 48)
CAMPFIRE_GRAIN = (66, 50, 30)


def _campfire_bark(rng, rows=N):
    """Lying-log bark: grain streaks running along the log (along u)."""
    t = np.zeros((rows, N, 4), np.float32)
    t[..., :3] = CAMPFIRE_BARK
    t[..., 3] = 255
    for r in range(rows):                       # broken dark grain streaks
        if r % 2 == 0:
            start = int(rng.integers(0, 4))
            for c0 in range(start, N, int(rng.integers(5, 8))):
                ln = int(rng.integers(2, 5))
                t[r, c0:c0 + ln, :3] = CAMPFIRE_GRAIN
    for _ in range(rows // 2):                  # a few light knots
        r, c = int(rng.integers(0, rows)), int(rng.integers(0, N))
        t[r, c, :3] = (134, 104, 64)
    t[..., :3] += rng.uniform(-6, 6, (rows, N, 1))
    return t


def campfire_bark():
    """Plain lying-log bark (the campfire's 'all' texture: the 3D viewer's tile)."""
    return done(_campfire_bark(rng_for('campfire_bark')))


def _campfire_log(soul=False):
    name = 'campfire_log' + ('_soul' if soul else '')
    rng = rng_for(name)
    t = _campfire_bark(rng_for('campfire_log'))         # the same bark on both fires
    # inner face (rows 8-11): charred toward the fire, with glowing ember cracks
    inner = t[8:12]
    inner[..., :3] = (46, 36, 30)
    inner[..., :3] += rng.uniform(-6, 6, (4, N, 1))
    hot, core = ((64, 214, 226), (190, 252, 255)) if soul else ((236, 112, 28), (255, 204, 84))
    r = 1                                               # a zigzag crack along the log
    for c in range(N):
        if rng.random() < 0.35:
            r = int(np.clip(r + rng.choice((-1, 1)), 0, 3))
        if rng.random() < 0.8:
            inner[r, c, :3] = hot
            if rng.random() < 0.3:
                inner[r, c, :3] = core
    for _ in range(4):                                  # loose glowing flecks
        inner[int(rng.integers(0, 4)), int(rng.integers(0, N)), :3] = hot
    # end grain (rows 12-15, columns 0-3): charred rim round pale rings
    end = t[12:16, 0:4]
    end[..., :3] = (52, 40, 30)
    end[1:3, 1:3, :3] = (168, 132, 82)
    end[1, 1, :3] = (184, 148, 96)
    end[2, 2, :3] = (120, 92, 56)                       # the heart of the rings
    end[3, 1:3, :3] = (40, 120, 130) if soul else (150, 80, 30)   # warm char at the base
    return done(t)


def campfire_log():
    return _campfire_log()


def soul_campfire_log():
    return _campfire_log(soul=True)


def _campfire_ember(soul=False):
    """Coals of the ember log between the bottom logs: dark coal with glowing
    pixels."""
    rng = rng_for('campfire_ember')
    t = solid((40, 32, 28))
    glowing = rng.random((N, N)) < 0.45
    hot, core = ((40, 176, 200), (170, 250, 255)) if soul else ((226, 98, 24), (255, 190, 70))
    t[glowing, :3] = hot
    t[glowing & (rng.random((N, N)) < 0.35), :3] = core
    t[..., :3] += rng.uniform(-5, 5, (N, N, 1))
    return done(t)


def campfire_ember():
    return _campfire_ember()


def soul_campfire_ember():
    return _campfire_ember(soul=True)


# flame tongues of the fire sheet: (centre column, height px, half width px);
# the sheet's height in each column is the tallest tongue there
_FIRE_TONGUES = [(3.0, 11, 3.6), (7.5, 16, 4.6), (12.5, 13, 4.0)]
_FIRE_BASE = 4                                           # the solid bed of flame along the bottom
_FIRE_SPARKS = [(2, 3), (0, 12), (4, 10)]               # (row, column) loose flickers
_FIRE_HOLES = [(7, 5), (8, 10), (12, 1)]                 # (row, column) gaps where the tongues flicker


def _fire(colours):
    """Campfire fire sheet: several flickering tongues rising from a solid
    base, transparent between them (alpha-tested), coloured in four bands
    from the edge in: `colours` = (edge, outer, inner, core)."""
    t = np.zeros((N, N, 4), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    x = np.arange(N) + 0.5
    h = np.where((x > 1) & (x < N - 1), _FIRE_BASE, 0).astype(float)
    for c, ht, w in _FIRE_TONGUES:
        h = np.maximum(h, ht * np.clip(1 - np.abs(x - c - .5) / w, 0, 1))
    m = (N - 1 - yy) < np.round(h)[xx]
    for r, c in _FIRE_SPARKS:
        m[r, c] = True
    for r, c in _FIRE_HOLES:
        m[r, c] = False

    def erode(a):
        p = np.pad(a, 1, constant_values=False)
        p[-1, :] = True                                  # the base runs on below the sheet
        return a & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    layers = [m]
    for _ in range(3):
        layers.append(erode(layers[-1]))
    for k, col in enumerate(colours):
        band = layers[k] & ~layers[k + 1] if k < 3 else layers[3]
        t[band, :3] = col
    t[m, 3] = 255
    return done(t)


def campfire_fire():
    return _fire(((214, 70, 16), (246, 138, 30), (255, 198, 64), (255, 240, 168)))


def soul_campfire_fire():
    return _fire(((20, 104, 150), (36, 176, 214), (110, 232, 242), (214, 255, 255)))


def shroomlight():
    """Warm glowing block (window fill)."""
    rng = rng_for('shroomlight')
    t = blobs((240, 150, 60), [(255, 196, 96), (226, 120, 44), (255, 222, 140)], rng,
              count=14, rmin=1, rmax=2.2)
    noise(t, rng, 6)
    return done(t)


# ---------------------------------------------------------------- blackstone / basalt
BS = (48, 42, 50)            # warm, slightly purple near-black (vs neutral grey deepslate)
BS_MORTAR = (24, 20, 26)


def blackstone():
    rng = rng_for('blackstone')
    t = blobs(BS, [(38, 33, 40), (60, 53, 62), (30, 26, 32)], rng, count=16, rmin=1, rmax=2.4)
    noise(t, rng, 5)
    for _ in range(6):                       # faint lighter speckles
        r, c = rng.integers(0, 16, 2)
        t[r, c, :3] += 22
    return done(calibrate(t, 'blackstone'))


def blackstone_top():
    rng = rng_for('blackstone_top')
    t = blobs(BS, [(40, 35, 42), (58, 51, 60)], rng, count=10, rmin=1.5, rmax=3)
    noise(t, rng, 5)
    return done(calibrate(t, 'blackstone'))


def polished_blackstone():
    return done(calibrate(bordered((56, 50, 58), rng_for('polished_blackstone'), edge=-18, inner_hi=12), 'polished_blackstone'))


def polished_blackstone_bricks():
    return done(calibrate(bricks((54, 48, 56), BS_MORTAR, rng_for('pbs_bricks'), row_h=4, brick_w=8,
                       offset=4, amp=4, hi=14, lo=-8, first_offset=4), 'polished_blackstone_bricks'))


def cracked_polished_blackstone_bricks():
    rng = rng_for('cracked_pbs')
    t = bricks((50, 44, 52), BS_MORTAR, rng, row_h=4, brick_w=8, offset=4, amp=4, hi=12,
               lo=-8, first_offset=4)
    crack(t, rng, (18, 15, 20), n=3)
    return done(calibrate(t, 'cracked_polished_blackstone_bricks'))


def polished_basalt_side():
    """Vertical grain: dark grey streaks running top to bottom."""
    rng = rng_for('polished_basalt')
    t = solid((88, 88, 94))
    for c in range(N):
        t[:, c, :3] += rng.uniform(-14, 14)
    for c in rng.choice(N, 5, replace=False):
        t[:, c, :3] -= 18
    noise(t, rng, 4)
    t[0, :, :3] += 10
    t[-1, :, :3] -= 14
    return done(t)


def polished_basalt_top():
    rng = rng_for('polished_basalt_top')
    t = bordered((92, 92, 98), rng, edge=-20, inner_hi=8)
    yy, xx = np.mgrid[0:N, 0:N]
    rr = np.sqrt((yy - 7.5) ** 2 + (xx - 7.5) ** 2)
    t[(rr > 3.2) & (rr < 4.4), :3] -= 16
    return done(t)


# ---------------------------------------------------------------- copper / magma
def weathered_cut_copper():
    rng = rng_for('weathered_cut_copper')
    t = solid((108, 150, 112))
    t = blobs((108, 150, 112), [(96, 160, 128), (150, 120, 84), (118, 140, 100)], rng,
              count=10, rmin=1, rmax=2.5)
    noise(t, rng, 5)
    for r0 in (0, 8):
        t[r0 + 7, :, :3] -= 30
        t[r0, :, :3] += 14
        for c0 in (0, 8):
            t[r0:r0 + 7, c0, :3] += 8
            t[r0:r0 + 7, c0 + 7, :3] -= 22
    return done(t)


def copper_grate():
    t = np.zeros((N, N, 4), np.float32)
    rng = rng_for('copper_grate')
    base = np.array((196, 112, 78), np.float32)
    t[..., :3] = base
    t[..., 3] = 255
    for r in range(1, N, 4):
        for c in range(1, N, 4):
            t[r:r + 2, c:c + 2, 3] = 0           # see-through holes
    t[0, :, :3] += 20; t[:, 0, :3] += 12
    t[-1, :, :3] -= 30; t[:, -1, :3] -= 24
    noise(t, rng, 6)
    return done(t)


def magma_block():
    rng = rng_for('magma')
    t = solid((120, 40, 18))
    yy, xx = np.mgrid[0:N, 0:N]
    pts = rng.uniform(0, N, (7, 2))
    d = np.full((N, N), 1e9); d2 = np.full((N, N), 1e9)
    for (py, px) in pts:
        for oy in (-N, 0, N):
            for ox in (-N, 0, N):
                dd = np.sqrt((yy - py - oy) ** 2 + (xx - px - ox) ** 2)
                d2 = np.minimum(d2, np.maximum(dd, d))
                d = np.minimum(d, dd)
    crack_m = (d2 - d) < 1.0
    t[~crack_m, :3] = (92, 30, 16)
    t[crack_m, :3] = (255, 140, 40)
    noise(t, rng, 6, mask=(~crack_m).astype(np.float32))
    return done(t)


# ---------------------------------------------------------------- diorite / granite
def _flecked_polished(base, flecks, name, edge=-26, inner_hi=10, count=26):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 5)
    for _ in range(count):
        r, c = rng.integers(1, 15, 2)
        col = flecks[rng.integers(len(flecks))]
        t[r, c, :3] = col
        if rng.random() < 0.4 and c + 1 < 15:
            t[r, c + 1, :3] = col
    t[0, :, :3] += edge; t[-1, :, :3] += edge
    t[:, 0, :3] += edge; t[:, -1, :3] += edge
    t[1, 1:15, :3] += inner_hi
    t[14, 1:15, :3] -= inner_hi * 0.8
    return t


def polished_diorite():
    """Near-white with grey flecks."""
    return done(calibrate(_flecked_polished((214, 214, 216), [(150, 150, 154), (176, 176, 180),
                                                     (120, 120, 126)], 'polished_diorite',
                                  edge=-34), 'polished_diorite'))


def polished_granite():
    """Warm pinkish-tan with darker red-brown and pale flecks."""
    return done(calibrate(_flecked_polished((176, 120, 98), [(140, 88, 70), (204, 152, 128),
                                                   (120, 74, 60)], 'polished_granite',
                                  edge=-30), 'polished_granite'))


def deepslate_side():
    """Natural deepslate: dark grey with fine horizontal layering."""
    rng = rng_for('deepslate_side')
    t = solid((80, 80, 86))
    for r in range(N):
        t[r, :, :3] += rng.uniform(-9, 9)
    for _ in range(9):                       # short darker streaks along the layers
        r, c = rng.integers(0, 16), rng.integers(0, 12)
        t[r, c:c + rng.integers(3, 6), :3] -= 20
    for _ in range(5):
        r, c = rng.integers(0, 16), rng.integers(0, 13)
        t[r, c:c + 3, :3] += 14
    noise(t, rng, 4)
    return done(calibrate(t, 'deepslate'))


def deepslate_top():
    """Natural deepslate top: concentric-ish blotches."""
    rng = rng_for('deepslate_top')
    t = blobs((78, 78, 84), [(66, 66, 72), (92, 92, 98), (58, 58, 64)], rng, count=12,
              rmin=1.2, rmax=2.8)
    noise(t, rng, 5)
    return done(calibrate(t, 'deepslate'))


# ---------------------------------------------------------------- overworld basics
def oak_planks():
    return done(planks((166, 132, 80), (96, 72, 40), rng_for('oak')))


def _log_side(base, dark, name):
    """Bark: irregular vertical furrows that wander by a pixel, lit ridges beside them
    and a knot."""
    rng = rng_for(name)
    base = np.array(base, np.float32); dark = np.array(dark, np.float32)
    t = solid(base)
    noise(t, rng, 6)
    for c in range(1, N, 3):
        cc = c
        for r in range(N):
            if rng.random() < .18:
                cc = (cc + int(rng.choice([-1, 1]))) % N
            t[r, cc, :3] = dark + rng.uniform(-5, 5)
            t[r, (cc + 1) % N, :3] += 9                  # lit ridge
    for _ in range(4):
        r, c = rng.integers(0, N - 3), rng.integers(0, N)
        t[r:r + 3, c, :3] -= 16
    r, c = rng.integers(3, N - 3), rng.integers(2, N - 3)  # knot
    t[r:r + 2, c:c + 2, :3] = dark * 0.8
    return done(t)


def _log_top(bark, inner, ring, name):
    rng = rng_for(name)
    t = solid(inner)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.maximum(np.abs(yy - 7.5), np.abs(xx - 7.5))
    for r in (2, 4.5):
        t[(d > r - 0.5) & (d < r + 0.5), :3] = ring
    t[d > 6.5, :3] = bark
    noise(t, rng, 5)
    return done(t)


def oak_log_side():
    return _log_side((108, 84, 52), (76, 58, 34), 'oak_log')


def oak_log_top():
    return _log_top((100, 78, 48), (176, 142, 90), (140, 110, 66), 'oak_log_top')


def spruce_log_side():
    return _log_side((76, 52, 30), (52, 34, 18), 'spruce_log')


def spruce_log_top():
    return _log_top((70, 48, 28), (128, 92, 56), (98, 68, 40), 'spruce_log_top')


def cobblestone():
    return done(calibrate(_cobbles(), 'cobblestone'))


def _cobbles():
    """Cobblestone's stones and seams, before done()."""
    rng = rng_for('cobblestone')
    t = blobs((118, 118, 118), [(140, 140, 140), (96, 96, 98), (128, 128, 130), (152, 152, 150)],
              rng, count=18, rmin=1.4, rmax=2.8)
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(9):   # dark mortar seams between stones
        r, c = rng.integers(0, N, 2)
        for _ in range(rng.integers(3, 7)):
            t[r % N, c % N, :3] = (66, 66, 68)
            if rng.random() < .5:
                r += 1
            else:
                c += 1
    noise(t, rng, 6)
    return t


def mossy_cobblestone():
    """Cobblestone with patches of moss, heavier toward the bottom."""
    t, rng = _cobbles(), rng_for('mossy_cobblestone')
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(7):
        cy, cx, r = rng.uniform(4, N), rng.uniform(0, N), rng.uniform(1.5, 3.2)
        t[(yy - cy) ** 2 + (xx - cx) ** 2 <= r * r, :3] = np.array(
            [(88, 112, 58), (104, 128, 66), (76, 98, 50)][rng.integers(3)])
    noise(t, rng, 4)
    return done(calibrate(t, 'mossy_cobblestone', hue=False))


def stone():
    rng = rng_for('stone')
    t = solid((126, 126, 126))
    noise(t, rng, 10)
    for _ in range(6):
        r, c = rng.integers(0, N, 2)
        t[r, c:c + rng.integers(2, 5), :3] -= 16
    return done(calibrate(t, 'stone'))


def water():
    """Water: deep blue with soft diagonal wave bands, pale crests and a few dark troughs."""
    rng = rng_for('water')
    yy, xx = np.mgrid[0:N, 0:N]
    t = solid((52, 98, 172))
    wave = np.sin((xx + 0.6 * yy) * 2 * np.pi / 8.0) + 0.6 * np.sin((yy - 0.5 * xx) * 2 * np.pi / 16.0 + 1)
    t[..., :3] += (wave * 7)[..., None]
    noise(t, rng, 4)
    for _ in range(6):                      # pale crest streaks
        r, c = rng.integers(0, N), rng.integers(0, N)
        for k in range(rng.integers(3, 6)):
            t[r, (c + k) % N, :3] += (34, 36, 30)
            if k in (1, 2):
                t[(r + 1) % N, (c + k) % N, :3] += (10, 12, 10)
    for _ in range(4):                      # dark troughs
        r, c = rng.integers(0, N), rng.integers(0, N)
        t[r, c:c + 2, :3] -= (14, 18, 22)
    return done(t)


def _leaves(base, colors, name):
    """Leaf block: overlapping small leaf clusters, each with a lit upper-left edge, plus
    dark gaps (shadowed holes) so it reads as foliage rather than flat noise."""
    rng = rng_for(name)
    b = np.array(base, np.float32)
    t = solid(b * 0.62)                      # deep shade between the leaves
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(34):
        cy, cx = rng.uniform(0, N, 2)
        r = rng.uniform(1.3, 2.3)
        col = np.array(colors[rng.integers(len(colors))], np.float32)
        for oy in (-N, 0, N):
            for ox in (-N, 0, N):
                dy, dx = yy - cy - oy, xx - cx - ox
                m = dy * dy + dx * dx <= r * r
                if not m.any():
                    continue
                t[m, :3] = col
                lit = m & (dy + dx < -r * 0.5)
                t[lit, :3] = col * 1.16 + 6
                dk = m & (dy + dx > r * 0.9)
                t[dk, :3] = col * 0.86
    noise(t, rng, 7)
    return done(t)


def oak_leaves():
    return _leaves((62, 118, 44), [(46, 92, 32), (80, 140, 56), (36, 76, 28)], 'oak_leaves')


def cherry_leaves():
    return _leaves((236, 160, 196), [(250, 190, 216), (214, 128, 172), (244, 178, 206)],
                   'cherry_leaves')


def gravel():
    rng = rng_for('gravel')
    t = blobs((130, 124, 120), [(98, 92, 90), (156, 150, 146), (116, 104, 100), (84, 80, 80)],
              rng, count=40, rmin=0.5, rmax=1.3)
    noise(t, rng, 6)
    return done(calibrate(t, 'gravel'))


def dirt_path_top():
    rng = rng_for('dirt_path')
    t = blobs((150, 122, 70), [(132, 104, 58), (166, 138, 86), (120, 96, 54)], rng,
              count=18, rmin=0.6, rmax=1.6)
    noise(t, rng, 6)
    return done(t)


def farmland_top():
    rng = rng_for('farmland')
    t = solid((92, 60, 36))
    noise(t, rng, 8)
    for r in range(0, N, 4):
        t[r, :, :3] -= 22
    return done(t)


def wheat():
    """Crop sprite (alpha-tested): dense green-gold stalks with grain heads and
    angled leaves, varying in height."""
    rng = rng_for('wheat')
    t = np.zeros((N, N, 4), np.float32)

    def px(r, c, col):
        if 0 <= r < N and 0 <= c < N:
            t[r, c, :3] = col
            t[r, c, 3] = 255
    for c in range(0, N, 2):
        top = int(rng.integers(2, 6))
        lean = int(rng.integers(-1, 2))
        for r in range(top + 3, N):
            px(r, c, (118, 142, 52) if r > 10 else (160, 156, 60))
        for k in range(5):                              # grain head: zig-zag kernels
            r = top + k
            px(r, c, (224, 188, 82))
            px(r, c + (1 if k % 2 == 0 else -1), (196, 156, 56))
        px(top - 1, c + lean, (236, 206, 110))
        if rng.random() < .6:                           # blade leaf
            r = int(rng.integers(8, 13))
            d = 1 if rng.random() < .5 else -1
            px(r, c + d, (104, 140, 48)); px(r - 1, c + 2 * d, (104, 140, 48))
    noise(t, rng, 7)
    return done(t)


def sunflower():
    """Sunflower sprite: green stem and leaves, big yellow head on top."""
    t = np.zeros((N, N, 4), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    stem = (np.abs(xx - 7.5) <= 0.6) & (yy >= 6)
    t[stem, :3] = (70, 130, 44); t[stem, 3] = 255
    leaf = ((yy - 11) ** 2 / 2.0 + (xx - 4.5) ** 2 / 6.0 <= 1) | \
           ((yy - 13) ** 2 / 2.0 + (xx - 10.5) ** 2 / 6.0 <= 1)
    t[leaf, :3] = (84, 148, 52); t[leaf, 3] = 255
    head = (yy - 4) ** 2 + (xx - 7.5) ** 2 <= 16
    t[head, :3] = (250, 204, 40); t[head, 3] = 255
    core = (yy - 4) ** 2 + (xx - 7.5) ** 2 <= 4
    t[core, :3] = (110, 70, 30)
    return done(t)


def hay_side():
    rng = rng_for('hay_side')
    t = solid((206, 166, 52))
    noise(t, rng, 12)
    t[3:5, :, :3] = (150, 60, 40)
    t[11:13, :, :3] = (150, 60, 40)
    return done(t)


def hay_top():
    rng = rng_for('hay_top')
    t = solid((214, 176, 60))
    noise(t, rng, 14)
    return done(t)


def white_wool():
    rng = rng_for('white_wool')
    t = solid((232, 232, 228))
    noise(t, rng, 7)
    return done(t)


def snow():
    """Snow block: near white with a faint cold tint and soft drifts of shade."""
    rng = rng_for('snow')
    t = blobs((240, 245, 248), [(226, 233, 240), (250, 252, 253), (232, 238, 244)], rng,
              count=10, rmin=1.0, rmax=2.4)
    noise(t, rng, 4)
    return done(t)


def red_terracotta():
    rng = rng_for('red_terracotta')
    t = solid((176, 64, 48))
    noise(t, rng, 6)
    return done(t)


def light_blue_terracotta():
    """Dusty grey-blue (the in-game colour is muted, not sky blue)."""
    rng = rng_for('light_blue_terracotta')
    t = solid((116, 112, 142))
    noise(t, rng, 6)
    return done(t)


# ---------------------------------------------------------------- stone-brick variants / andesite / calcite
def cracked_stone_bricks():
    rng = rng_for('cracked_stone_bricks')
    t = _stone_brick_face()
    crack(t, rng, (78, 78, 80), n=3)
    return done(calibrate(t, 'cracked_stone_bricks'))


def mossy_stone_bricks():
    rng = rng_for('mossy_stone_bricks')
    t = _stone_brick_face()
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(7):                      # moss patches, heavier toward the bottom
        cy, cx = rng.uniform(4, N), rng.uniform(0, N)
        r = rng.uniform(1.5, 3.2)
        m = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
        t[m, :3] = np.array([(88, 112, 58), (104, 128, 66), (76, 98, 50)][rng.integers(3)])
    noise(t, rng, 4)
    return done(calibrate(t, 'mossy_stone_bricks', hue=False))


def andesite():
    """Natural andesite: mid grey with lighter and darker speckle."""
    rng = rng_for('andesite')
    t = blobs((134, 134, 136), [(150, 150, 152), (114, 114, 116), (124, 124, 126),
                                (160, 160, 160)], rng, count=16, rmin=0.8, rmax=1.8)
    noise(t, rng, 6)
    return done(calibrate(t, 'andesite'))


def polished_andesite():
    """Smooth mid grey with a darker bevelled border and faint flecks."""
    return done(calibrate(_flecked_polished((140, 143, 142), [(118, 120, 120), (156, 158, 158),
                                                     (126, 128, 128)], 'polished_andesite',
                                  edge=-30, count=18), 'polished_andesite'))


def calcite():
    """Near-white with soft grey veins (no border)."""
    rng = rng_for('calcite')
    t = solid((224, 226, 222))
    noise(t, rng, 5)
    for _ in range(4):
        r, c = rng.integers(0, N, 2)
        for _ in range(rng.integers(4, 9)):
            t[r % N, c % N, :3] -= 22
            r += rng.integers(0, 2)
            c += 1
    return done(calibrate(t, 'calcite'))


# ---------------------------------------------------------------- clay / mud bricks, cut stone
def red_bricks():
    """Clay bricks: small red-brown bricks in pale grey mortar, 4 rows."""
    rng = rng_for('red_bricks')
    t = bricks((150, 74, 60), (176, 166, 156), rng, row_h=4, brick_w=8, offset=4,
               amp=7, hi=14, lo=-14)
    return done(t)


def mud_bricks():
    """Packed mud bricks: warm tan, long bricks, darker mortar."""
    return done(bricks((140, 110, 82), (104, 80, 60), rng_for('mud_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=5, hi=10, lo=-10))


def chiseled_stone_bricks():
    """Stone with a carved ring motif inside a raised border."""
    t = bordered((126, 126, 126), rng_for('chiseled_stone_bricks'), edge=-30)
    draw_mask(t, ['..######..',
                  '.#......#.',
                  '#..####..#',
                  '#.#....#.#',
                  '#.#....#.#',
                  '#.#....#.#',
                  '#.#....#.#',
                  '#..####..#',
                  '.#......#.',
                  '..######..'], color=(84, 84, 86), origin=(3, 3))
    return done(calibrate(t, 'chiseled_stone_bricks'))


def smooth_stone():
    """Smooth stone: flat light grey with a darker edge band."""
    rng = rng_for('smooth_stone')
    t = solid((158, 158, 158))
    noise(t, rng, 3)
    t[0, :, :3] -= 30; t[-1, :, :3] -= 30
    t[:, 0, :3] -= 30; t[:, -1, :3] -= 30
    return done(calibrate(t, 'smooth_stone'))


def smooth_stone_slab_side():
    """Smooth stone slab side: each half framed by the edge band, so a slab
    shows a whole frame and a double slab a line across its middle."""
    rng = rng_for('smooth_stone_slab_side')
    t = solid((158, 158, 158))
    noise(t, rng, 3)
    for r0 in (0, N // 2):
        t[r0, :, :3] -= 30; t[r0 + N // 2 - 1, :, :3] -= 30
    t[:, 0, :3] -= 30; t[:, -1, :3] -= 30
    return done(calibrate(t, 'smooth_stone'))


# ---------------------------------------------------------------- furniture / interiors
def dark_oak_log_side():
    return _log_side((62, 44, 26), (40, 28, 16), 'dark_oak_log')


def dark_oak_log_top():
    return _log_top((56, 40, 24), (104, 74, 44), (78, 54, 32), 'dark_oak_log_top')


def _wool(color, name):
    rng = rng_for(name)
    t = solid(color)
    noise(t, rng, 6)
    for _ in range(14):   # soft fibre flecks
        r, c = rng.integers(0, N, 2)
        t[r, c:c + 2, :3] += rng.choice([-10, 8])
    return t


def red_wool():
    return done(_wool((160, 38, 34), 'red_wool'))


def blue_wool():
    return done(_wool((52, 66, 150), 'blue_wool'))


# ---------------------------------------------------------------- concrete (flat colours)
def _concrete(name, rgb):
    def gen():
        rng = rng_for(name)
        t = solid(rgb)
        noise(t, rng, 3)
        return done(t)
    gen.__name__ = name
    return gen


white_concrete = _concrete('white_concrete', (207, 213, 214))
yellow_concrete = _concrete('yellow_concrete', (240, 175, 21))
orange_concrete = _concrete('orange_concrete', (224, 97, 1))
lime_concrete = _concrete('lime_concrete', (94, 169, 24))
light_blue_concrete = _concrete('light_blue_concrete', (36, 137, 199))
magenta_concrete = _concrete('magenta_concrete', (169, 48, 159))
red_concrete = _concrete('red_concrete', (142, 33, 33))

# ---------------------------------------------------------------- banners / barrel
def banner(base, emblem, half='upper', name='banner'):
    """Hanging cloth banner, two blocks tall: `half` is 'upper' or 'lower'.
    Plain field with a darker edge, a pale chevron and a central lozenge;
    the lower half ends in a swallowtail notch (transparent)."""
    rng = rng_for(name + half)
    t = np.zeros((2 * N, N, 4), np.float32)
    t[..., :3] = base
    t[..., 3] = 255
    t[..., :3] += rng.uniform(-5, 5, (2 * N, N, 1))
    for r in range(0, 2 * N, 3):                       # faint weave
        t[r, :, :3] -= 6
    t[:, 0:1, :3] -= 34; t[:, N - 1:, :3] -= 34       # hem
    t[0:2, :, :3] -= 26
    t[27:29, :, :3] -= 20
    em = np.array(emblem, np.float32)
    for c in range(N):                                 # chevron
        r = 12 + abs(c - 7.5) * -0.9 + 6
        for rr in range(int(r), int(r) + 3):
            if 2 <= c <= N - 3 and 0 <= rr < 2 * N:
                t[rr, c, :3] = em + rng.uniform(-6, 6)
    yy, xx = np.mgrid[0:2 * N, 0:N]
    loz = (abs(yy - 7.5) / 3.8 + abs(xx - 7.5) / 2.8) <= 1   # lozenge
    t[loz, :3] = em
    for c in range(N):                                 # swallowtail notch
        depth = max(0, 4 - abs(c - 7.5))
        if depth > 0:
            t[2 * N - int(round(depth)):, c, 3] = 0
    t = np.clip(t, 0, 255).astype(np.uint8)
    return t[:N] if half == 'upper' else t[N:]


def red_banner(half='upper'):
    return banner((168, 38, 36), (232, 214, 150), half, 'red_banner')


def blue_banner(half='upper'):
    return banner((44, 64, 140), (226, 222, 206), half, 'blue_banner')


def black_banner(half='upper'):
    return banner((28, 28, 32), (226, 222, 206), half, 'black_banner')


def barrel_side():
    """Upright staves with two dark iron hoops."""
    rng = rng_for('barrel_side')
    t = solid((112, 78, 44))
    noise(t, rng, 6)
    for c in range(0, N, 4):
        t[:, c, :3] -= 26
        t[:, c + 1, :3] += 8
    for r0 in (2, 12):
        t[r0:r0 + 2, :, :3] = (58, 56, 60)
        t[r0, :, :3] += 16
    return done(t)


def barrel_top():
    """Round lid: plank disc inside a hoop ring."""
    rng = rng_for('barrel_top')
    t = solid((112, 78, 44))
    noise(t, rng, 5)
    for r in range(0, N, 4):
        t[r, :, :3] -= 22
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(yy - 7.5, xx - 7.5)
    t[(d > 5.6) & (d <= 7.2), :3] = (62, 58, 60)
    t[(d > 5.6) & (d <= 6.2), :3] += 18
    t[(d > 7.2)] = t[(d > 7.2)] * 0.85
    t[7:9, 7:9, :3] = (40, 28, 18)
    return done(t)


def _chest_base(rng):
    t = planks((150, 104, 52), (90, 60, 28), rng, board=4)
    t[0, :, :3] = (70, 46, 22); t[-1, :, :3] = (70, 46, 22)
    t[:, 0, :3] = (70, 46, 22); t[:, -1, :3] = (70, 46, 22)
    return t


def chest_side():
    t = _chest_base(rng_for('chest_side'))
    t[5, :, :3] = (70, 46, 22)            # lid seam
    return done(t)


def chest_front():
    t = _chest_base(rng_for('chest_front'))
    t[5, :, :3] = (70, 46, 22)
    t[4:8, 7:9, :3] = (196, 196, 204)     # latch
    t[7, 7:9, :3] = (120, 120, 128)
    return done(t)


def chest_top():
    return done(_chest_base(rng_for('chest_top')))


def bookshelf():
    """Two rows of book spines between plank shelves."""
    rng = rng_for('bookshelf')
    t = planks((166, 132, 80), (96, 72, 40), rng, board=4)
    cols = [(150, 40, 36), (52, 74, 140), (64, 120, 60), (180, 150, 70), (110, 60, 110),
            (60, 50, 40), (190, 180, 160)]
    for r0 in (1, 9):
        t[r0:r0 + 6, 0, :3] = (96, 72, 40); t[r0:r0 + 6, 15, :3] = (96, 72, 40)
        c = 1
        while c < 15:
            w = int(rng.integers(1, 3))
            h = int(rng.integers(4, 7))
            col = np.array(cols[rng.integers(len(cols))], np.float32)
            t[r0 + 6 - h:r0 + 6, c:min(c + w, 15), :3] = col
            t[r0 + 6 - h, c:min(c + w, 15), :3] = col + 30
            c += w
        t[r0 - 1 if r0 else 0, :, :3] = (110, 82, 46)
        t[r0 + 6, :, :3] = (96, 72, 40)
    return done(t)


def crafting_table_top():
    rng = rng_for('crafting_top')
    t = planks((160, 112, 62), (96, 64, 32), rng, board=4)
    t[0, :, :3] = t[-1, :, :3] = (88, 58, 30)
    t[:, 0, :3] = t[:, -1, :3] = (88, 58, 30)
    for i in (5, 10):                      # 3x3 grid
        t[2:14, i, :3] = (88, 58, 30)
        t[i, 2:14, :3] = (88, 58, 30)
    return done(t)


def crafting_table_side():
    rng = rng_for('crafting_side')
    t = planks((150, 104, 56), (90, 60, 28), rng, board=4)
    t[0:3, :, :3] = (110, 76, 40)          # thick top board
    t[2, :, :3] = (80, 52, 26)
    t[5:11, 3:5, :3] = (130, 130, 138)     # saw blade + hammer outlines
    t[5:7, 9:13, :3] = (130, 130, 138)
    t[7:12, 10:12, :3] = (96, 66, 34)
    return done(t)


def spruce_trapdoor():
    """Framed spruce panel with two dark slots."""
    rng = rng_for('spruce_trapdoor')
    t = planks((112, 80, 46), (64, 44, 24), rng, board=4)
    t[0:2, :, :3] = (72, 50, 28); t[14:16, :, :3] = (72, 50, 28)
    t[:, 0:2, :3] = (72, 50, 28); t[:, 14:16, :3] = (72, 50, 28)
    t[4:12, 4:6, :3] = (46, 32, 18); t[4:12, 10:12, :3] = (46, 32, 18)
    return done(t)


def iron_armour():
    """Dull steel plate for an armour-stand figure."""
    rng = rng_for('iron_armour')
    t = bordered((176, 178, 184), rng, edge=-40, inner_hi=18, amp=5)
    return done(t)


# ---------------------------------------------------------------- enchanting / bell tower
def purple_glass():
    """Purple stained glass: a tinted, fairly opaque pane with a darker frame."""
    t = solid((150, 82, 196), alpha=120)
    t[0, :, 3] = t[-1, :, 3] = 230
    t[:, 0, 3] = t[:, -1, 3] = 230
    t[0, :, :3] = t[-1, :, :3] = (104, 52, 148)
    t[:, 0, :3] = t[:, -1, :3] = (104, 52, 148)
    for i in range(4):
        t[3 + i, 9 - i, :3] = (214, 180, 240); t[3 + i, 9 - i, 3] = 190
        t[9 + i, 12 - i, :3] = (214, 180, 240); t[9 + i, 12 - i, 3] = 170
    return done(t)


def tinted_glass():
    """Tinted glass: near-black smoky glass with a slightly lighter frame."""
    t = solid((38, 34, 44), alpha=225)
    t[0, :, 3] = t[-1, :, 3] = 245
    t[:, 0, 3] = t[:, -1, 3] = 245
    t[0, :, :3] = t[-1, :, :3] = (62, 58, 70)
    t[:, 0, :3] = t[:, -1, :3] = (62, 58, 70)
    for i in range(4):
        t[3 + i, 9 - i, :3] = (86, 82, 96)
        t[9 + i, 12 - i, :3] = (76, 72, 86)
    return done(t)


def yellow_glass():
    """Yellow stained glass: a warm, fairly opaque pane with a darker frame."""
    t = solid((232, 196, 92), alpha=200)
    t[0, :, 3] = t[-1, :, 3] = 240
    t[:, 0, 3] = t[:, -1, 3] = 240
    t[0, :, :3] = t[-1, :, :3] = (176, 138, 52)
    t[:, 0, :3] = t[:, -1, :3] = (176, 138, 52)
    for i in range(4):
        t[3 + i, 9 - i, :3] = (252, 236, 170)
        t[9 + i, 12 - i, :3] = (250, 228, 150)
    return done(t)


def _stained_glass(fill, frame, streak, alpha=170):
    """A stained glass block: a tinted pane, a darker frame and a pale streak."""
    t = solid(fill, alpha=alpha)
    t[0, :, 3] = t[-1, :, 3] = 235
    t[:, 0, 3] = t[:, -1, 3] = 235
    t[0, :, :3] = t[-1, :, :3] = frame
    t[:, 0, :3] = t[:, -1, :3] = frame
    for i in range(4):
        t[3 + i, 9 - i, :3] = streak; t[3 + i, 9 - i, 3] = 200
        t[9 + i, 12 - i, :3] = streak; t[9 + i, 12 - i, 3] = 185
    return done(t)


def red_glass():
    """Red stained glass."""
    return _stained_glass((176, 52, 48), (118, 30, 28), (232, 150, 140))


def orange_glass():
    """Orange stained glass."""
    return _stained_glass((222, 124, 44), (156, 80, 24), (250, 200, 140))


def green_glass():
    """Green stained glass."""
    return _stained_glass((92, 128, 44), (58, 84, 26), (176, 210, 130))


def blue_glass():
    """Blue stained glass."""
    return _stained_glass((56, 76, 172), (34, 46, 116), (150, 168, 236))


def light_blue_glass():
    """Light blue stained glass."""
    return _stained_glass((104, 160, 214), (62, 110, 160), (200, 226, 248))


def magenta_glass():
    """Magenta stained glass."""
    return _stained_glass((178, 74, 176), (122, 44, 120), (236, 170, 232))


def amethyst_block():
    """Faceted purple crystal: shards in two tones with pale highlights."""
    rng = rng_for('amethyst_block')
    t = solid((134, 92, 188))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(9):
        r, c = rng.integers(0, N, 2)
        a = rng.uniform(1.5, 3.5)
        m = (np.abs(yy - r) + np.abs(xx - c) * 0.7) <= a
        t[m, :3] += rng.choice([-26, -14, 18, 30])
    for _ in range(10):
        r, c = rng.integers(0, N, 2)
        t[r, c, :3] = (226, 200, 250)
    return done(t)


def amethyst_cluster():
    """Crystal-cluster sprite (alpha-tested): pointed purple shards."""
    t = np.zeros((N, N, 4), np.float32)
    for c, top, w in ((3, 6, 1.6), (7, 1, 2.2), (11, 4, 1.8), (5, 9, 1.2), (13, 9, 1.0)):
        for r in range(top, N):
            half = w * (r - top) / (N - top) + 0.4
            lo, hi = int(round(c - half)), int(round(c + half))
            t[r, max(lo, 0):min(hi, N - 1) + 1, :3] = (160, 110, 220)
            t[r, max(lo, 0):min(hi, N - 1) + 1, 3] = 255
            t[r, max(lo, 0), :3] = (110, 66, 170)
        t[top:top + 3, c, :3] = (236, 214, 255)
    return done(t)


def obsidian():
    rng = rng_for('obsidian')
    t = solid((26, 18, 40))
    noise(t, rng, 5)
    for _ in range(8):
        r, c = rng.integers(0, N, 2)
        t[r:r + 2, c:c + 2, :3] = (58, 36, 86)
    return done(t)


def enchanting_table_top():
    """Red cloth cover with diamond corner studs on an obsidian rim."""
    rng = rng_for('enchanting_top')
    t = solid((26, 18, 40))
    t[2:14, 2:14, :3] = (150, 28, 34)
    noise(t, rng, 6)
    t[2, 2:14, :3] = t[13, 2:14, :3] = (110, 18, 24)
    t[2:14, 2, :3] = t[2:14, 13, :3] = (110, 18, 24)
    for r, c in ((0, 0), (0, 14), (14, 0), (14, 14)):
        t[r:r + 2, c:c + 2, :3] = (120, 232, 226)
    return done(t)


def enchanting_table_side():
    """Obsidian base under a band of the red cover; cyan flecks."""
    rng = rng_for('enchanting_side')
    t = solid((26, 18, 40))
    noise(t, rng, 5)
    t[4:7, :, :3] = (150, 28, 34)
    t[6, :, :3] = (100, 16, 22)
    for c in (3, 12):
        t[10:12, c:c + 2, :3] = (120, 232, 226)
    return done(t)


def enchanting_book():
    """Open book: pale pages with a red binding edge."""
    t = solid((232, 222, 196))
    t[:, 7:9, :3] = (150, 28, 34)
    t[0, :, :3] = t[-1, :, :3] = (150, 28, 34)
    for r in range(3, 14, 2):
        t[r, 2:6, :3] = (150, 140, 120); t[r, 10:14, :3] = (150, 140, 120)
    return done(t)


def bell():
    """Polished gold bell metal with a soft vertical sheen."""
    rng = rng_for('bell')
    t = solid((214, 168, 58))
    noise(t, rng, 6)
    t[:, 3:5, :3] += 34
    t[:, 11:13, :3] -= 30
    t[13:15, :, :3] -= 24
    return done(t)


def lectern_top():
    """Lectern book rest: dark planks with an open book."""
    rng = rng_for('lectern_top')
    t = planks((112, 80, 46), (64, 44, 24), rng, board=4)
    t[3:13, 3:13, :3] = (232, 222, 196)
    t[3:13, 7:9, :3] = (110, 70, 40)
    return done(t)


# ---------------------------------------------------------------- farm: crops and flowers
def _sprite():
    return np.zeros((N, N, 4), np.float32)


def _leafy(t, rng, top_row, color, dark):
    """Low leafy crop tufts from top_row down to the ground."""
    for c in range(1, N - 1, 3):
        top = top_row + rng.integers(0, 3)
        t[top:, c, :3] = dark
        t[top:, c, 3] = 255
        for r in range(top, N, 2):
            for cc in (c - 1, c + 1):
                if 0 <= cc < N:
                    t[r, cc, :3] = color
                    t[r, cc, 3] = 255
    return t


def carrots():
    """Carrot crop: feathery green tops with orange shoulders at the soil."""
    rng = rng_for('carrots')
    t = _leafy(_sprite(), rng, 5, (88, 160, 52), (62, 122, 38))
    for c in range(1, N - 1, 3):
        t[13:N, c - 1:c + 2, :3] = (232, 122, 32)
        t[13:N, c - 1:c + 2, 3] = 255
    noise(t, rng, 7)
    return done(t)


def potatoes():
    """Potato crop: broad dark-green leaves, a few pale flowers."""
    rng = rng_for('potatoes')
    t = _leafy(_sprite(), rng, 6, (70, 140, 48), (48, 104, 34))
    for c in range(1, N - 1, 6):
        t[6:8, c:c + 2, :3] = (236, 232, 214)
        t[6:8, c:c + 2, 3] = 255
    noise(t, rng, 7)
    return done(t)


def beetroots():
    """Beetroot crop: green leaves on red stems, red root tops at the soil."""
    rng = rng_for('beetroots')
    t = _leafy(_sprite(), rng, 5, (72, 150, 56), (150, 36, 48))
    for c in range(1, N - 1, 3):
        t[14:N, c - 1:c + 2, :3] = (128, 24, 40)
        t[14:N, c - 1:c + 2, 3] = 255
    noise(t, rng, 6)
    return done(t)


def pumpkin_stem():
    """Attached stem / vine: low curling green runners."""
    rng = rng_for('pumpkin_stem')
    t = _sprite()
    for r in range(8, N):
        c = int(7 + 4 * np.sin(r * 0.7))
        t[r, c:c + 2, :3] = (92, 138, 44)
        t[r, c:c + 2, 3] = 255
    for r0, c0 in ((9, 3), (12, 10), (14, 5)):
        t[r0:r0 + 2, c0:c0 + 3, :3] = (70, 124, 40)
        t[r0:r0 + 2, c0:c0 + 3, 3] = 255
    noise(t, rng, 6)
    return done(t)


def _flower(head, centre, name):
    rng = rng_for(name)
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    for cx, top in ((4, 5), (11, 7)):
        stem = (np.abs(xx - cx) <= 0.5) & (yy >= top)
        t[stem, :3] = (64, 128, 40); t[stem, 3] = 255
        h = (yy - top) ** 2 + (xx - cx) ** 2 <= 5
        t[h, :3] = head; t[h, 3] = 255
        t[top, cx, :3] = centre
    leaf = (yy >= 12) & (np.abs(xx - 7.5) <= (yy - 11) * 1.2)
    t[leaf, :3] = (76, 140, 48); t[leaf, 3] = 255
    noise(t, rng, 6)
    return done(t)


def poppy():
    return _flower((206, 32, 34), (30, 24, 20), 'poppy')


def dandelion():
    return _flower((246, 214, 40), (220, 160, 20), 'dandelion')


def cornflower():
    return _flower((70, 106, 214), (40, 60, 150), 'cornflower')


def pumpkin_side():
    """Pumpkin: orange with darker vertical ribs."""
    rng = rng_for('pumpkin_side')
    t = solid((214, 124, 28))
    noise(t, rng, 6)
    for c in (0, 4, 8, 12):
        t[:, c, :3] -= 36
        t[:, c + 1, :3] += 12
    t[0, :, :3] -= 18; t[-1, :, :3] -= 24
    return done(t)


def pumpkin_top():
    rng = rng_for('pumpkin_top')
    t = solid((206, 118, 26))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.maximum(np.abs(yy - 7.5), np.abs(xx - 7.5))
    t[d > 6.5, :3] -= 24
    t[6:10, 6:10, :3] = (96, 120, 40)
    t[7:9, 7:9, :3] = (70, 92, 30)
    return done(t)


def carved_pumpkin_face():
    """Carved pumpkin front: the ribbed side with two triangle eyes and a jagged mouth, cut dark."""
    t = pumpkin_side().astype(np.float32)
    dark = (44, 22, 6)
    for r, (c0, c1) in zip(range(4, 7), ((3, 5), (3, 5), (4, 4))):      # left eye, point down
        t[r, c0:c1 + 1, :3] = dark
    for r, (c0, c1) in zip(range(4, 7), ((10, 12), (10, 12), (11, 11))):  # right eye
        t[r, c0:c1 + 1, :3] = dark
    t[9:12, 3:13, :3] = dark                                           # mouth
    for c in (5, 10):                                                  # two teeth
        t[9, c, :3] = (214, 124, 28)
    t[11, 7:9, :3] = (214, 124, 28)
    return done(t)


def _scaffold_frame(name):
    rng = rng_for(name)
    t = solid((196, 170, 92))
    noise(t, rng, 7)
    return t, rng


def scaffolding_side():
    """Scaffolding side: a bamboo-yellow frame with a top rail and an open middle (cut out)."""
    t, _ = _scaffold_frame('scaffolding_side')
    t[3:14, 2:14, 3] = 0                       # open between the poles
    t[0:3, :, :3] += 10                        # top rail a touch lighter
    t[2, :, :3] -= 30                          # its shadow line
    t[:, 0, :3] -= 26; t[:, 15, :3] -= 26       # pole edges
    t[15, :, :3] -= 30
    return done(t)


def scaffolding_top():
    """Scaffolding top: three boards inside the frame, with gaps between them."""
    t, _ = _scaffold_frame('scaffolding_top')
    for r in (5, 10):
        t[r, 2:14, 3] = 0                      # gaps between boards
    t[0, :, :3] -= 24; t[15, :, :3] -= 24; t[:, 0, :3] -= 24; t[:, 15, :3] -= 24
    t[1, 1:15, :3] += 14; t[:, 1, :3] += 8
    return done(t)


def melon_side():
    """Melon: green with pale lighter stripes."""
    rng = rng_for('melon_side')
    t = solid((84, 140, 40))
    noise(t, rng, 6)
    for c in range(1, N, 4):
        t[:, c:c + 2, :3] = (150, 186, 70)
        t[:, c:c + 2, :3] += rng.uniform(-6, 6)
    t[0, :, :3] -= 16; t[-1, :, :3] -= 22
    return done(t)


def melon_top():
    rng = rng_for('melon_top')
    t = solid((96, 150, 46))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(yy - 7.5, xx - 7.5)
    t[(d > 3) & (d < 4.5), :3] = (150, 186, 70)
    t[(d > 6) & (d < 7.5), :3] = (150, 186, 70)
    return done(t)


def mud():
    rng = rng_for('mud')
    t = blobs((70, 58, 52), [(60, 50, 46), (82, 68, 60), (56, 46, 42)], rng, count=14,
              rmin=1.0, rmax=2.4)
    noise(t, rng, 4)
    return done(t)


def packed_mud():
    """Packed mud: warm light-brown earth with darker clods and pale straw flecks."""
    rng = rng_for('packed_mud')
    t = blobs((152, 112, 80), [(136, 98, 70), (166, 124, 90), (128, 92, 66)], rng, count=16,
              rmin=0.8, rmax=2.2)
    noise(t, rng, 5)
    for _ in range(7):                       # straw flecks: short pale strokes
        x, y = int(rng.integers(0, 15)), int(rng.integers(0, 16))
        t[y, x:x + 2, :3] = (196, 170, 110)
    return done(t)

# ---------------------------------------------------------------- farm: utility blocks
def compost():
    rng = rng_for('compost')
    t = blobs((86, 62, 34), [(64, 46, 26), (106, 80, 44), (74, 96, 40)], rng, count=20,
              rmin=0.6, rmax=1.4)
    noise(t, rng, 6)
    return done(t)


def composter_side():
    """Composter: vertical oak slats with dark gaps and a top/bottom rail."""
    rng = rng_for('composter_side')
    t = solid((150, 112, 62))
    noise(t, rng, 5)
    for c in range(0, N, 4):
        t[:, c, :3] = (82, 58, 30)
    t[0:2, :, :3] = (120, 88, 48); t[-2:, :, :3] = (120, 88, 48)
    t[0, :, :3] += 16
    return done(t)


def beehive_side():
    """Beehive: light planks with a darker honey-coloured band."""
    rng = rng_for('beehive_side')
    t = planks((196, 160, 96), (130, 98, 54), rng)
    t[6:10, :, :3] = (210, 156, 52)
    t[6, :, :3] += 14
    t[9, :, :3] -= 26
    return done(t)


def beehive_front():
    t = beehive_side().astype(np.float32)
    t[8:12, 5:11, :3] = (40, 28, 16)                 # entrance hole
    t[8, 5:11, :3] = (24, 16, 10)
    return done(t)


def beehive_top():
    rng = rng_for('beehive_top')
    t = solid((182, 146, 84))
    noise(t, rng, 5)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.maximum(np.abs(yy - 7.5), np.abs(xx - 7.5))
    for r in (2.5, 5):
        t[(d > r - 0.5) & (d < r + 0.5), :3] = (140, 106, 56)
    t[d > 7, :3] -= 20
    return done(t)


def trapdoor(base, dark, name):
    """Plank trapdoor: framed boards with two small window holes."""
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 5)
    t[0, :, :3] = dark; t[-1, :, :3] = dark; t[:, 0, :3] = dark; t[:, -1, :3] = dark
    for r in (5, 10):
        t[r, :, :3] = dark
    t[2:4, 3:6, 3] = 0
    t[2:4, 10:13, 3] = 0
    return done(t)


def oak_trapdoor():
    return trapdoor((166, 132, 80), (96, 72, 40), 'oak_trapdoor')


def dark_oak_trapdoor():
    return trapdoor((72, 47, 24), (38, 24, 12), 'dark_oak_trapdoor')


def pale_oak_trapdoor():
    """Pale oak trapdoor (1.21.4+): near-white grey boards in a frame, drawn
    solid (no see-through pixels)."""
    rng = rng_for('pale_oak_trapdoor')
    t = planks((214, 206, 200), (164, 154, 148), rng, board=4)
    t[0:2, :, :3] = (174, 164, 158); t[14:16, :, :3] = (174, 164, 158)
    t[:, 0:2, :3] = (174, 164, 158); t[:, 14:16, :3] = (174, 164, 158)
    t[7:9, 2:14, :3] = (184, 174, 168)
    return done(t)


def _copper_trapdoor(base, dark, spots, name):
    """Copper trapdoor (1.21+): riveted plate frame with four small slots."""
    rng = rng_for(name)
    t = blobs(base, spots, rng, count=8, rmin=1, rmax=2.5)
    noise(t, rng, 4)
    t[0:2, :, :3] = dark; t[14:16, :, :3] = dark
    t[:, 0:2, :3] = dark; t[:, 14:16, :3] = dark
    t[7:9, :, :3] = dark; t[:, 7:9, :3] = dark
    for r, c in ((3, 3), (3, 10), (10, 3), (10, 10)):
        t[r:r + 3, c:c + 3, 3] = 0
    return done(t)


def weathered_copper_trapdoor():
    return _copper_trapdoor((108, 150, 112), (72, 104, 78),
                            [(96, 160, 128), (150, 120, 84)], 'weathered_copper_trapdoor')


def oxidized_copper_trapdoor():
    return _copper_trapdoor((82, 162, 132), (52, 116, 94),
                            [(96, 176, 146), (70, 140, 116)], 'oxidized_copper_trapdoor')


def cauldron():
    """Dark iron with a lighter rim and rivets."""
    rng = rng_for('cauldron')
    t = solid((62, 62, 66))
    noise(t, rng, 6)
    t[0:2, :, :3] = (88, 88, 94)
    t[13:16, 4:12, 3] = 0                            # gap between the feet
    for c in (3, 12):
        t[4, c, :3] = (110, 110, 116)
    return done(t)


# ---------------------------------------------------------------- farm animals (block figures)
def _coat(base, spots, name, count=6, rmin=1.5, rmax=3.2):
    rng = rng_for(name)
    t = blobs(base, spots, rng, count=count, rmin=rmin, rmax=rmax) if spots else solid(base)
    noise(t, rng, 6)
    return done(t)


def cow_coat():
    return _coat((70, 50, 36), [(226, 222, 214)], 'cow_coat', count=5)


def cow_face():
    return _coat((236, 232, 224), [(70, 50, 36)], 'cow_face', count=2, rmin=2, rmax=3)


def sheep_wool():
    return _coat((228, 226, 218), [(208, 206, 198), (240, 238, 232)], 'sheep_wool',
                 count=14, rmin=0.8, rmax=1.6)


def sheep_face():
    return _coat((156, 128, 106), None, 'sheep_face')


def pig_skin():
    return _coat((236, 152, 150), [(222, 136, 136)], 'pig_skin', count=4, rmin=1, rmax=2)


def pig_snout():
    t = solid((214, 112, 118))
    t[6:10, 4:6, :3] = (120, 52, 60); t[6:10, 10:12, :3] = (120, 52, 60)
    return done(t)


def chicken_feathers():
    return _coat((242, 242, 238), [(226, 226, 220)], 'chicken', count=6, rmin=1, rmax=2)


def beak():
    return done(solid((232, 166, 40)))


def wattle():
    return done(solid((204, 34, 34)))


def horse_coat():
    return _coat((132, 82, 44), [(118, 72, 38)], 'horse_coat', count=6)


def horse_mane():
    return _coat((52, 36, 24), None, 'horse_mane')


def hoof():
    return done(solid((58, 50, 44)))


# ---------------------------------------------------------------- more flowers
def _stem_leaves(t, cx, top, rng, leaf=(76, 140, 48)):
    yy, xx = np.mgrid[0:N, 0:N]
    stem = (np.abs(xx - cx) <= 0.5) & (yy >= top)
    t[stem, :3] = (64, 128, 40); t[stem, 3] = 255
    lf = (yy >= 11) & (np.abs(xx - cx) <= (yy - 10) * 0.9)
    t[lf, :3] = leaf; t[lf, 3] = 255
    return t


def _tulip(petal, name):
    """Tulip: one cup-shaped head with a notched top on a tall stem."""
    rng = rng_for(name)
    t = _stem_leaves(_sprite(), 7.5, 6, rng)
    t[3:7, 6:10, :3] = petal; t[3:7, 6:10, 3] = 255
    t[2, 6, :3] = petal; t[2, 6, 3] = 255
    t[2, 9, :3] = petal; t[2, 9, 3] = 255
    t[2, 7:9, 3] = 0
    t[3:7, 6, :3] = np.array(petal) * 0.78
    t[3, 7:9, :3] = np.minimum(np.array(petal) + 40, 255)
    noise(t, rng, 5)
    return done(t)


def red_tulip():
    return _tulip((214, 40, 36), 'red_tulip')


def orange_tulip():
    return _tulip((236, 128, 34), 'orange_tulip')


def pink_tulip():
    return _tulip((236, 150, 190), 'pink_tulip')


def white_tulip():
    return _tulip((236, 236, 228), 'white_tulip')


def allium():
    """Allium: a round purple ball of florets on a tall bare stem."""
    rng = rng_for('allium')
    t = _stem_leaves(_sprite(), 7.5, 5, rng)
    yy, xx = np.mgrid[0:N, 0:N]
    ball = (yy - 3.5) ** 2 + (xx - 7.5) ** 2 <= 9
    t[ball, :3] = (168, 96, 206); t[ball, 3] = 255
    for r, c in ((2, 6), (3, 9), (5, 7), (4, 5)):
        t[r, c, :3] = (206, 150, 236)
    noise(t, rng, 6)
    return done(t)


def oxeye_daisy():
    """Oxeye daisy: white petals round a yellow centre."""
    rng = rng_for('oxeye_daisy')
    t = _stem_leaves(_sprite(), 7.5, 7, rng)
    yy, xx = np.mgrid[0:N, 0:N]
    d = (yy - 4.5) ** 2 + (xx - 7.5) ** 2
    t[d <= 10, :3] = (240, 240, 232); t[d <= 10, 3] = 255
    t[d <= 2.2, :3] = (236, 190, 40)
    noise(t, rng, 5)
    return done(t)


def lily_of_the_valley():
    """Lily of the valley: broad leaves and an arched stem with white bells."""
    rng = rng_for('lily_of_the_valley')
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    lf = (yy >= 7) & (np.abs(xx - 5) <= (yy - 6) * 0.45)
    t[lf, :3] = (60, 136, 52); t[lf, 3] = 255
    lf2 = (yy >= 9) & (np.abs(xx - 11) <= (yy - 8) * 0.4)
    t[lf2, :3] = (70, 150, 58); t[lf2, 3] = 255
    for c, r in ((6, 3), (7, 3), (8, 3), (9, 4), (10, 5)):
        t[r, c, :3] = (64, 128, 40); t[r, c, 3] = 255
    for c, r in ((7, 4), (9, 5), (10, 6), (11, 7)):
        t[r:r + 2, c, :3] = (246, 246, 240); t[r:r + 2, c, 3] = 255
    noise(t, rng, 5)
    return done(t)


def azure_bluet():
    """Azure bluet: a low tuft with small pale four-petal flowers."""
    rng = rng_for('azure_bluet')
    t = _sprite()
    for cx in (3, 7, 12):
        top = 7 + cx % 3
        t[top:, cx, :3] = (70, 132, 44); t[top:, cx, 3] = 255
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            t[top - 1 + dr, cx + dc, :3] = (226, 232, 240); t[top - 1 + dr, cx + dc, 3] = 255
        t[top - 1, cx, :3] = (230, 200, 60); t[top - 1, cx, 3] = 255
    noise(t, rng, 5)
    return done(t)


def blue_orchid():
    """Blue orchid: sky-blue star flowers on a leafy stem."""
    return _flower((60, 170, 224), (30, 110, 170), 'blue_orchid')


# ---------------------------------------------------------------- storage / redstone-free utility
def ladder():
    """Ladder: two side rails and five rungs; transparent between."""
    rng = rng_for('ladder')
    t = np.zeros((N, N, 4), np.float32)
    wood = (150, 114, 64)
    t[:, 1:3, :3] = wood; t[:, 1:3, 3] = 255
    t[:, 13:15, :3] = wood; t[:, 13:15, 3] = 255
    for r in (1, 5, 9, 13):
        t[r:r + 2, 3:13, :3] = (166, 128, 74); t[r:r + 2, 3:13, 3] = 255
        t[r + 1, 3:13, :3] = (112, 84, 44)
    t[:, 1, :3] += 14; t[:, 14, :3] -= 18
    noise(t, rng, 5)
    return done(t)


def rail():
    """Rail: two iron rails running along the texture's height on spruce-dark
    sleepers across it; transparent between the sleepers."""
    rng = rng_for('rail')
    t = np.zeros((N, N, 4), np.float32)
    for r in (1, 5, 9, 13):                          # sleepers across
        t[r:r + 2, 1:15, :3] = (104, 78, 48); t[r:r + 2, 1:15, 3] = 255
        t[r + 1, 1:15, :3] = (78, 56, 34)
    for c in (2, 12):                                # the two rails along
        t[:, c:c + 2, :3] = (150, 150, 158); t[:, c:c + 2, 3] = 255
        t[:, c, :3] = (186, 186, 194)
    noise(t, rng, 5)
    return done(t)


def _ore(name, spot, dark):
    """Stone with clusters of mineral in it (iron, coal): each cluster a few
    pixels of `spot` with a `dark` rim on their lower right."""
    rng = rng_for(name)
    t = stone().astype(np.float32)
    for cy, cx in ((3, 3), (4, 11), (9, 6), (12, 12), (12, 2)):
        for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1), (-1, 1), (1, 2)):
            if rng.random() < 0.85:
                y, x = (cy + dy) % N, (cx + dx) % N
                t[y, x, :3] = spot
                yy, xx = (y + 1) % N, (x + 1) % N
                if tuple(t[yy, xx, :3]) != tuple(spot):
                    t[yy, xx, :3] = dark
    noise(t, rng, 4)
    return done(t)


def iron_ore():
    return _ore('iron_ore', (216, 175, 147), (150, 110, 86))


def coal_ore():
    return _ore('coal_ore', (46, 46, 48), (28, 28, 30))


def minecart_body():
    """A minecart's iron tub: grey plates with darker riveted seams."""
    rng = rng_for('minecart_body')
    t = solid((122, 124, 130))
    t[0, :, :3] = (88, 90, 96); t[-1, :, :3] = (70, 72, 78)
    t[:, 0, :3] = (88, 90, 96); t[:, -1, :3] = (70, 72, 78)
    for r in (2, 13):
        for c in (2, 7, 13):
            t[r, c, :3] = (176, 178, 184)
    noise(t, rng, 5)
    return done(t)


def minecart_wheel():
    t = solid((44, 44, 50))
    t[6:10, 6:10, :3] = (96, 96, 104)
    return done(t)


def _chest_wood(name):
    rng = rng_for(name)
    t = solid((160, 110, 48))
    noise(t, rng, 6)
    for r in (4, 9, 14):
        t[r, :, :3] = (110, 72, 30)
    t[0, :, :3] = (82, 54, 24); t[-1, :, :3] = (82, 54, 24)
    t[:, 0, :3] = (82, 54, 24); t[:, -1, :3] = (82, 54, 24)
    return t


def hopper():
    """Hopper: dark iron plates with rivet dots and a lighter rim."""
    rng = rng_for('hopper')
    t = solid((70, 70, 76))
    noise(t, rng, 5)
    t[0:2, :, :3] = (96, 96, 104)
    t[:, 0, :3] -= 16; t[:, -1, :3] -= 16
    for c in (3, 8, 12):
        t[4, c, :3] = (120, 120, 128)
    return done(t)


def hopper_inside():
    t = _iron((72, 72, 78), 'hopper_in')
    t[2:14, 2:14, :3] = (34, 34, 38)
    t[6:10, 6:10, :3] = (22, 22, 26)
    return done(t)


def bee_nest_side():
    """Bee nest: straw-yellow comb layers with darker bands."""
    rng = rng_for('bee_nest_side')
    t = solid((214, 170, 70))
    noise(t, rng, 7)
    for r in (3, 8, 13):
        t[r, :, :3] = (166, 116, 40)
    for r, c in ((5, 3), (6, 11), (10, 6), (11, 13), (1, 8)):
        t[r, c, :3] = (240, 206, 110)
    return done(t)


def bee_nest_front():
    t = bee_nest_side().astype(np.float32)
    t[7:11, 5:11, :3] = (52, 34, 16)
    t[7, 5:11, :3] = (30, 20, 10)
    return done(t)


def bee_nest_top():
    rng = rng_for('bee_nest_top')
    t = solid((200, 158, 64))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(yy - 7.5, xx - 7.5)
    t[(d > 2.5) & (d < 3.5), :3] = (150, 106, 40)
    t[(d > 5.5) & (d < 6.5), :3] = (150, 106, 40)
    return done(t)


def honey_block():
    """Honey block: translucent amber with a lighter inner square."""
    t = solid((236, 158, 36), 215)
    t[2:14, 2:14, :3] = (248, 186, 60)
    t[0, :, :3] = (200, 120, 20); t[-1, :, :3] = (200, 120, 20)
    t[:, 0, :3] = (200, 120, 20); t[:, -1, :3] = (200, 120, 20)
    return done(t)



def honeycomb_block():
    """Honeycomb block: orange-gold cells in offset rows (a hex-like comb),
    darker wax walls, a lighter fleck in each cell."""
    rng = rng_for('honeycomb_block')
    t = solid((226, 146, 34))
    noise(t, rng, 6)
    wall = (176, 98, 18)
    for r0 in range(0, N, 4):                     # four rows of cells, 4 px tall
        off = 0 if (r0 // 4) % 2 == 0 else 2
        t[r0, :, :3] = wall                       # the wax wall above each row
        for c in range(off, N, 4):
            t[r0:r0 + 4, c, :3] = wall            # the wall between two cells
            t[r0 + 1, (c + 1) % N, :3] = (250, 196, 78)   # the cell's lit top-left
    return done(t)

# ---------------------------------------------------------------- more animals
def black_wool_coat():
    return _coat((44, 42, 46), [(34, 32, 36), (58, 56, 60)], 'black_wool_coat',
                 count=14, rmin=0.8, rmax=1.6)


def bee_body():
    """Bee: yellow with black stripes."""
    t = solid((238, 192, 50))
    for c in (4, 5, 10, 11):
        t[:, c, :3] = (40, 30, 24)
    return done(t)


def bee_wing():
    return done(solid((226, 238, 246), 200))


# ---------------------------------------------------------------- forestry: logs, leaves, saplings
def birch_log_side():
    """Birch bark: off-white with short black horizontal dashes."""
    rng = rng_for('birch_log')
    t = solid((218, 214, 200))
    noise(t, rng, 6)
    for _ in range(9):
        r, c = rng.integers(0, N), rng.integers(0, N - 3)
        n = rng.integers(2, 5)
        t[r, c:c + n, :3] = (44, 42, 38)
        if rng.random() < .5 and r + 1 < N:
            t[r + 1, c + 1:c + n - 1, :3] = (70, 66, 60)
    return done(t)


def birch_log_top():
    return _log_top((214, 210, 196), (200, 176, 128), (170, 146, 100), 'birch_log_top')


def jungle_log_side():
    """Jungle bark: warm brown with a few green moss flecks."""
    rng = rng_for('jungle_log')
    t = _log_side((120, 92, 48), (84, 62, 30), 'jungle_log').astype(np.float32)
    for _ in range(6):
        r, c = rng.integers(0, N, 2)
        t[r, c, :3] = (88, 110, 44)
    return done(t)


def jungle_log_top():
    return _log_top((110, 84, 44), (178, 130, 84), (150, 104, 64), 'jungle_log_top')


def cherry_log_side():
    return _log_side((62, 36, 40), (40, 22, 28), 'cherry_log')


def cherry_log_top():
    return _log_top((58, 34, 38), (220, 156, 150), (186, 120, 118), 'cherry_log_top')


def stripped_oak_log_side():
    rng = rng_for('stripped_oak_log')
    t = solid((182, 146, 90))
    noise(t, rng, 5)
    for c in range(1, N, 4):
        t[:, c, :3] -= 16
    return done(t)


def stripped_oak_log_top():
    return _log_top((170, 136, 82), (190, 154, 98), (156, 122, 72), 'stripped_oak_log_top')


def stripped_spruce_log_side():
    rng = rng_for('stripped_spruce_log')
    t = solid((142, 104, 62))
    noise(t, rng, 5)
    for c in range(1, N, 4):
        t[:, c, :3] -= 14
    return done(t)


def stripped_spruce_log_top():
    return _log_top((132, 96, 58), (150, 112, 70), (118, 84, 50), 'stripped_spruce_log_top')


def birch_leaves():
    return _leaves((112, 150, 70), [(92, 128, 56), (136, 170, 86), (80, 112, 50)], 'birch_leaves')


def spruce_leaves():
    return _leaves((48, 84, 56), [(36, 66, 44), (62, 100, 68), (28, 54, 36)], 'spruce_leaves')


def dark_oak_leaves():
    return _leaves((46, 96, 30), [(34, 74, 22), (60, 116, 40), (26, 60, 18)], 'dark_oak_leaves')


def jungle_leaves():
    t = _leaves((54, 136, 36), [(40, 112, 26), (76, 160, 50), (34, 96, 22)], 'jungle_leaves')
    t = t.astype(np.float32)
    rng = rng_for('jungle_leaves_fruit')
    for _ in range(2):                         # a few cocoa-brown specks
        r, c = rng.integers(1, N - 1, 2)
        t[r:r + 2, c, :3] = (150, 92, 40)
    return done(t)


def _sapling(stem, leaf, dark, name, shape='round'):
    """Sapling sprite: a thin stem with a small crown. shape: 'round',
    'cone' (spruce), 'fan' (jungle), 'blossom' (cherry: pink buds)."""
    rng = rng_for(name)
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    st = (np.abs(xx - 7.5) <= 0.6) & (yy >= 8)
    t[st, :3] = stem; t[st, 3] = 255
    if shape == 'cone':
        m = (yy >= 2) & (yy <= 11) & (np.abs(xx - 7.5) <= (yy - 1) * 0.55)
    elif shape == 'fan':
        m = ((yy - 6) ** 2 / 9 + (xx - 7.5) ** 2 / 36 <= 1) & (yy >= 3)
    else:
        m = (yy - 5.5) ** 2 + (xx - 7.5) ** 2 <= 16
    t[m, :3] = leaf; t[m, 3] = 255
    d = m & (rng.random((N, N)) < 0.3)
    t[d, :3] = dark
    if shape == 'blossom':
        b = m & (rng.random((N, N)) < 0.35)
        t[b, :3] = (244, 170, 204)
    noise(t, rng, 6)
    return done(t)


def oak_sapling():
    return _sapling((104, 78, 44), (72, 132, 46), (48, 98, 30), 'oak_sapling')


def birch_sapling():
    return _sapling((206, 202, 190), (118, 160, 70), (88, 128, 52), 'birch_sapling')


def spruce_sapling():
    return _sapling((76, 52, 30), (50, 92, 58), (34, 68, 42), 'spruce_sapling', 'cone')


def dark_oak_sapling():
    return _sapling((60, 42, 24), (52, 104, 32), (32, 74, 20), 'dark_oak_sapling')


def jungle_sapling():
    return _sapling((120, 92, 48), (60, 146, 40), (40, 112, 26), 'jungle_sapling', 'fan')


def cherry_sapling():
    return _sapling((62, 36, 40), (96, 150, 64), (70, 120, 48), 'cherry_sapling', 'blossom')


def podzol_top():
    """Podzol: rusty brown needle litter with dark flecks."""
    rng = rng_for('podzol_top')
    t = blobs((122, 84, 40), [(96, 62, 28), (146, 104, 54), (84, 54, 26)], rng, count=22,
              rmin=0.5, rmax=1.3)
    noise(t, rng, 6)
    return done(t)


def podzol_side():
    rng = rng_for('podzol_side')
    t = dirt().astype(np.float32)
    depth = rng.integers(2, 4, N)
    for c in range(N):
        t[:depth[c], c, :3] = (112, 76, 36)
    return done(t)


def coarse_dirt():
    rng = rng_for('coarse_dirt')
    t = blobs((112, 80, 54), [(90, 64, 42), (134, 98, 66), (110, 104, 98), (80, 56, 38)], rng,
              count=26, rmin=0.5, rmax=1.2)
    noise(t, rng, 7)
    return done(t)


def log_pile_end():
    """Stacked log ends: four round ends with rings on dark bark gaps."""
    rng = rng_for('log_pile_end')
    t = solid((56, 40, 24))
    yy, xx = np.mgrid[0:N, 0:N]
    for cy, cx in ((4, 4), (4, 11.5), (11.5, 4), (11.5, 11.5)):
        d = np.hypot(yy - cy + .5, xx - cx + .5)
        t[d <= 3.6, :3] = (98, 72, 42)
        t[d <= 2.9, :3] = (176, 140, 88)
        t[(d > 1.4) & (d <= 1.9), :3] = (140, 108, 64)
    noise(t, rng, 6)
    return done(t)


def log_pile_side():
    """Logs lying along the face: horizontal bark stripes."""
    t = _log_side((108, 84, 52), (76, 58, 34), 'log_pile_side')
    t = np.transpose(t, (1, 0, 2)).copy()
    t[7:9, :, :3] = (52, 38, 22)
    return t


def flower_pot():
    rng = rng_for('flower_pot')
    t = solid((150, 76, 50))
    noise(t, rng, 6)
    t[0:2, :, :3] = (172, 92, 62)
    return done(t)


def iron_axe_head():
    return done(solid((182, 182, 190)))


# ---------------------------------------------------------------- working blocks (job sites)
IRON_D = (52, 52, 58)


def _iron(base=(70, 70, 76), name='iron'):
    rng = rng_for(name)
    return bordered(base, rng, edge=-24, inner_hi=12, amp=5)


def smoker_side():
    """Smoked stone sides with a dark iron band."""
    rng = rng_for('smoker_side')
    t = solid((98, 92, 86))
    noise(t, rng, 10)
    t[0:3, :, :3] = (72, 60, 48)              # log-wood cap
    t[13:16, :, :3] = (72, 60, 48)
    t[3, :, :3] -= 20; t[12, :, :3] -= 20
    for c in (2, 7, 12):
        t[4:12, c, :3] -= 18
    return done(t)


def _smoker_front(lit):
    t = solid((98, 92, 86)); rng = rng_for('smoker_front')
    noise(t, rng, 10)
    t[0:3, :, :3] = (72, 60, 48); t[13:16, :, :3] = (72, 60, 48)
    t[5:12, 3:13, :3] = (30, 28, 28)          # fire mouth
    for c in range(4, 13, 2):                 # grate bars
        t[5:12, c, :3] = (60, 60, 64)
    if lit:
        t[8:12, 4:12, :3] = (240, 150, 60)
        t[10:12, 5:11, :3] = (255, 210, 110)
    return t


def smoker_front():
    return done(_smoker_front(False))


def smoker_front_lit():
    return done(_smoker_front(True))


def smoker_top():
    rng = rng_for('smoker_top')
    t = _iron((70, 68, 66), 'smoker_top')
    t[4:12, 4:12, :3] = (34, 32, 32)          # smoke vent
    for r in (5, 7, 9):
        t[r, 4:12, :3] = (70, 70, 74)
    noise(t, rng, 3)
    return done(t)


def hopper_iron():
    return done(_iron((72, 72, 78), 'hopper'))


def cauldron_side():
    t = _iron((62, 62, 68), 'cauldron')
    t[12:16, 4:12, :3] = (44, 44, 50)         # gap between the legs (darker)
    return done(t)


def cauldron_inner():
    return done(_iron((46, 46, 52), 'cauldron_in'))


def _liquid(color, name, amp=8):
    rng = rng_for(name)
    t = solid(color)
    noise(t, rng, amp)
    for _ in range(5):
        r, c = rng.integers(0, N, 2)
        t[r, c:c + 4, :3] += 18
    return t


def potion_liquid():
    return done(_liquid((150, 60, 170), 'potion_liquid'))


def brewing_base():
    return done(_iron((96, 96, 102), 'brewing_base'))


def blaze_rod():
    rng = rng_for('blaze_rod')
    t = solid((236, 178, 50))
    noise(t, rng, 14)
    return done(t)


def potion_bottle():
    t = solid((170, 64, 196))
    noise(t, rng_for('bottle'), 8)
    t[0:3, :, :3] = (210, 220, 226)           # neck
    t[0, :, :3] = (150, 110, 70)              # cork
    return done(t)


def loom_side():
    rng = rng_for('loom_side')
    t = planks((150, 108, 64), (92, 62, 32), rng, board=4)
    t[0:3, :, :3] = (176, 140, 92)
    return done(t)


def loom_front():
    rng = rng_for('loom_front')
    t = planks((150, 108, 64), (92, 62, 32), rng, board=4)
    t[3:13, 2:14, :3] = (226, 222, 210)       # warp threads on the frame
    for c in range(3, 14, 2):
        t[3:13, c, :3] = (176, 60, 52)
    t[2, 1:15, :3] = (96, 66, 34); t[13, 1:15, :3] = (96, 66, 34)
    return done(t)


def loom_top():
    rng = rng_for('loom_top')
    t = planks((160, 118, 72), (96, 66, 34), rng, board=4)
    t[5:11, 3:13, :3] = (226, 222, 210)
    t[7:9, 3:13, :3] = (60, 90, 170)          # a strip of woven cloth
    return done(t)


def cartography_top():
    rng = rng_for('carto_top')
    t = planks((88, 64, 40), (56, 38, 22), rng, board=4)
    t[2:14, 2:14, :3] = (226, 210, 160)       # paper
    t[4:8, 4:9, :3] = (110, 150, 80)          # land
    t[8:12, 7:12, :3] = (90, 130, 190)        # sea
    t[2:14, 2, :3] -= 30; t[13, 2:14, :3] -= 30
    return done(t)


def cartography_side():
    rng = rng_for('carto_side')
    t = planks((88, 64, 40), (56, 38, 22), rng, board=4)
    t[0:2, :, :3] = (226, 210, 160)
    t[5:11, 4:12, :3] = (210, 196, 150)       # pinned chart
    t[7, 5:11, :3] = (120, 100, 70)
    return done(t)


def anvil_iron():
    return done(_iron((64, 64, 70), 'anvil'))


def grindstone_wheel():
    rng = rng_for('grindstone')
    t = solid((150, 150, 146))
    noise(t, rng, 10)
    t[7:9, 7:9, :3] = (80, 80, 80)
    return done(t)


def smithing_top():
    rng = rng_for('smith_top')
    t = _iron((50, 50, 58), 'smith_top')
    t[2:4, 2:14, :3] = (140, 140, 150)
    t[12:14, 2:14, :3] = (140, 140, 150)
    noise(t, rng, 3)
    return done(t)


def smithing_side():
    rng = rng_for('smith_side')
    t = planks((60, 44, 30), (36, 26, 16), rng, board=4)
    t[0:4, :, :3] = (50, 50, 58)
    t[0, :, :3] = (110, 110, 120)
    t[8:11, 5:11, :3] = (150, 150, 160)       # tongs
    return done(t)


def fletching_top():
    rng = rng_for('fletch_top')
    t = planks((200, 180, 130), (150, 130, 90), rng, board=4)
    draw_mask(t, ['  #     ', ' ###    ', '#####   ', '  #     ', '  #     ', '  #     '],
              color=(240, 240, 236), origin=(3, 5))
    return done(t)


def fletching_side():
    rng = rng_for('fletch_side')
    t = planks((200, 180, 130), (150, 130, 90), rng, board=4)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(yy - 8, xx - 8)
    t[(d < 6), :3] = (230, 226, 210)
    t[(d < 4.2), :3] = (190, 50, 40)
    t[(d < 2.2), :3] = (230, 226, 210)
    return done(t)


def ender_side():
    rng = rng_for('ender_side')
    t = bordered((32, 46, 44), rng, edge=-14, inner_hi=10, amp=5)
    t[5, :, :3] = (20, 28, 28)
    return done(t)


def ender_front():
    t = ender_side().astype(np.float32)
    t[4:8, 7:9, :3] = (60, 180, 150)           # eye latch
    return done(t)


def shulker_purple_side():
    rng = rng_for('shulker_side')
    t = bordered((130, 86, 150), rng, edge=-26, inner_hi=12, amp=5)
    t[9, :, :3] = (80, 50, 96)                 # lid seam
    return done(t)


def shulker_purple_top():
    rng = rng_for('shulker_top')
    t = bordered((140, 94, 160), rng, edge=-26, inner_hi=12, amp=5)
    t[6:10, 6:10, :3] = (100, 64, 118)
    return done(t)


def packed_ice():
    """Packed ice: pale opaque blue with a few lighter, nearly white fractures."""
    rng = rng_for('packed_ice')
    t = solid((150, 184, 236))
    noise(t, rng, 6)
    for _ in range(5):                       # thin light fractures
        r, c = rng.integers(0, N, 2)
        for _ in range(rng.integers(4, 10)):
            t[r % N, c % N, :3] += 34
            r += rng.integers(-1, 2)
            c += 1
    return done(t)


def blue_ice():
    """Blue ice: a deeper, clearer blue than packed ice, with pale streaks."""
    rng = rng_for('blue_ice')
    t = blobs((112, 162, 244), [(96, 146, 236), (132, 180, 250), (88, 136, 228)], rng,
              count=12, rmin=1, rmax=2.6)
    noise(t, rng, 4)
    for _ in range(4):                       # pale streaks
        r, c = rng.integers(0, N, 2)
        for _ in range(rng.integers(3, 7)):
            t[r % N, c % N, :3] += 46
            c += 1
            r += rng.integers(0, 2)
    return done(t)


def nether_wart_block():
    """Nether wart block: deep fleshy red with darker and brighter knots."""
    rng = rng_for('nether_wart_block')
    t = blobs((128, 18, 20), [(98, 8, 12), (160, 34, 32), (112, 12, 14)], rng,
              count=16, rmin=1, rmax=2.4)
    noise(t, rng, 7)
    return done(t)


def soul_sand():
    rng = rng_for('soul_sand')
    t = solid((84, 64, 50))
    noise(t, rng, 10)
    for (r, c) in ((3, 3), (9, 10), (11, 3)):  # faint faces
        t[r, c, :3] -= 30; t[r, c + 2, :3] -= 30
        t[r + 2, c:c + 3, :3] -= 26
    return done(t)


def _crop(stem, head, name, head_rows=4):
    rng = rng_for(name)
    t = np.zeros((N, N, 4), np.float32)
    for c in range(1, N, 3):
        top = 4 + rng.integers(0, 4)
        t[top:, c, :3] = stem; t[top:, c, 3] = 255
        t[top - 2:top + 1, max(c - 1, 0):c + 2, :3] = stem
        t[top - 2:top + 1, max(c - 1, 0):c + 2, 3] = 255
        hr = N - head_rows
        t[hr:, c, :3] = head; t[hr:, c, 3] = 255
    noise(t, rng, 8)
    return done(t)


def nether_wart():
    rng = rng_for('wart')
    t = np.zeros((N, N, 4), np.float32)
    for c in (2, 6, 10, 13):
        top = 5 + rng.integers(0, 4)
        t[top:, c:c + 2, :3] = (130, 24, 30); t[top:, c:c + 2, 3] = 255
        t[top:top + 3, c - 1:c + 3, :3] = (170, 40, 44); t[top:top + 3, c - 1:c + 3, 3] = 255
    noise(t, rng, 10)
    return done(t)


def frame_wood():
    rng = rng_for('frame')
    t = solid((120, 86, 50))
    noise(t, rng, 8)
    t[0, :, :3] -= 30; t[-1, :, :3] -= 30; t[:, 0, :3] -= 30; t[:, -1, :3] -= 30
    t[2:14, 2:14, :3] = (130, 98, 66)          # leather back
    return done(t)


def sign_board(base=(116, 84, 50), ink=(44, 30, 18), name='sign'):
    """A wooden sign's board: planks of the wood's colour with a darker rim
    and four short rows of dark 'writing' (no letters) in the middle rows,
    the part a wall sign's front face shows (rows 4..11)."""
    rng = rng_for(name)
    t = planks(base, tuple(c - 30 for c in base), rng, board=16)
    t[4, :, :3] -= 24; t[11, :, :3] -= 24; t[4:12, 0, :3] -= 24; t[4:12, -1, :3] -= 24
    for r, (c0, c1) in zip((5, 7, 9, 10), ((3, 13), (2, 14), (4, 12), (5, 11))):
        if r == 10:
            continue
        cols = [c for c in range(c0, c1) if rng.random() > 0.18]
        t[r, cols, :3] = ink
    return done(t)


def spruce_sign_board():
    return sign_board((116, 84, 50), (40, 26, 14), 'spruce_sign')


def oak_sign_board():
    return sign_board((170, 136, 82), (52, 36, 20), 'oak_sign')


def filled_map():
    rng = rng_for('map')
    t = solid((222, 206, 156))
    noise(t, rng, 6)
    t[1:15, 1:15, :3] = (100, 140, 190)        # sea
    land = blobs((0, 0, 0), [(1, 1, 1)], rng, count=9, rmin=1.5, rmax=3.5)[..., 0] > 0
    t[land & (np.arange(N)[:, None] > 0) & (np.arange(N)[:, None] < 15), :3] = (120, 160, 80)
    t[3:6, 9:12, :3] = (100, 120, 70)
    t[0, :, :3] = t[-1, :, :3] = (160, 140, 100)
    t[:, 0, :3] = t[:, -1, :3] = (160, 140, 100)
    return done(t)


def cake_top():
    rng = rng_for('cake_top')
    t = solid((244, 240, 236)); noise(t, rng, 4)
    for (r, c) in ((3, 4), (6, 11), (10, 6), (12, 12)):
        t[r:r + 2, c:c + 2, :3] = (200, 40, 40)
    return done(t)


def cake_side():
    rng = rng_for('cake_side')
    t = solid((180, 120, 70)); noise(t, rng, 6)
    t[0:4, :, :3] = (244, 240, 236)
    t[4, ::3, :3] = (244, 240, 236)
    return done(t)


def dispenser_front():
    t = cobblestone().astype(np.float32)
    t[5:11, 5:11, :3] = (40, 40, 42)
    t[7:9, 7:9, :3] = (20, 20, 22)
    return done(t)


def yellow_wool():
    return done(_wool((222, 186, 46), 'yellow_wool'))


def green_wool():
    return done(_wool((84, 110, 30), 'green_wool'))


def purple_wool():
    return done(_wool((122, 50, 164), 'purple_wool'))


def black_wool():
    return done(_wool((30, 30, 36), 'black_wool'))


# ---- item-frame icons (alpha sprites, 16x16) ----------------------------
def _icon():
    return np.zeros((N, N, 4), np.float32)


def _paint(t, rows, color, origin=(0, 0)):
    r0, c0 = origin
    for dr, line in enumerate(rows):
        for dc, ch in enumerate(line):
            if ch != ' ':
                col = np.array(color, np.float32) + {'#': 0, '+': 40, '-': -40}.get(ch, 0)
                t[r0 + dr, c0 + dc, :3] = col
                t[r0 + dr, c0 + dc, 3] = 255
    return t


ICON_SHAPES = {
    'axe': ['    ####   ', '   #####+  ', '   ####+#  ', '   ### #   ', '      #    ', '     #     ',
            '    #      ', '   #       ', '  #        '],
    'saw': ['  #       ', ' ###      ', '#####     ', ' ## ##    ', '  #  ###  ', '      ### ',
            '        ##'],
    'sword': ['           +#', '          +#-', '         +#- ', '        +#-  ', '       +#-   ',
              '      +#-    ', '  #  +#-     ', '   #+#-      ', '    #-       ', '   # #       ',
              '  #   #      ', ' #           '],
    'bow': ['      ###', '    ##   #', '   #     #', '  #      #', ' #      # ', ' #     #  ',
            '#     #   ', '#    #    ', '#  ##     ', ' ##       '],
    'trident': ['#  #  #', '#  #  #', '#######', '   #   ', '   #   ', '   #   ', '   #   ',
                '   #   ', '   #   ', '   #   ', '   #   ', '   #   '],
    'bottle': ['  ##  ', '  ##  ', ' #### ', '######', '######', '######', '######', ' #### '],
    'dust': ['   ##   ', '  ####  ', ' ###### ', '########', '########'],
    'square': ['########'] * 8,
    # wood items: a log end (bark ring, growth rings), a stripped log end, a plank
    'log': ['  ----  ', ' -####- ', '-##++##-', '-#+##+#-', '-#+##+#-', '-##++##-',
            ' -####- ', '  ----  '],
    'stripped_log': ['  ####  ', ' #++++# ', '#+####+#', '#+#++#+#', '#+#++#+#', '#+####+#',
                     ' #++++# ', '  ####  '],
    'planks': ['###-####', '###-####', '--------', '#######-', '#######-', '--------',
               '####-###', '####-###'],
    'blob': ['  ####  ', ' ###### ', '########', '########', '########', ' ###### ', '  ####  '],
    'rod': ['  ##', ' ## ', ' ## ', '##  ', '##  ', '#   '],
    'carrot': ['    ##', '   ## ', '  ### ', ' #### ', '####  ', '###   ', '##    ', '#     '],
    'saddle': ['  ######  ', ' ######## ', '##########', '##  ##  ##', '#   ##   #', '    ##    '],
    'armor': ['## ## ##', '########', ' ###### ', ' ###### ', ' ###### ', ' ###### ', '  ####  '],
    'horse_armor': ['     ####', '    ######', '#########', '######## ', '### ###  ', '##   ##  '],
    'lead': [' ###   ', '#   #  ', '#   #  ', ' ###   ', '    #  ', '     # ', '      #'],
    'arrow': ['        ##', '       ###', '      ##  ', '     #    ', '    #     ', '   #      ',
              '## #      ', '###       ', ' #        '],
    'compass': ['  ####  ', ' #----# ', '#--+---#', '#--#---#', '#---#--#', '#------#', ' #----# ',
                '  ####  '],
    'paper': ['#######', '#-----#', '#-----#', '#-----#', '#-----#', '#######'],
    'banner_pattern': ['######', '#-##-#', '##--##', '##--##', '#-##-#', '######'],
    'dye': ['  ##  ', ' #### ', '######', '######', ' #### '],
    'shears': ['#     #', ' #   # ', '  # #  ', '   #   ', ' ## ## ', '#  #  #', ' ##  ## '],
    'food': ['  ####  ', ' #+++### ', '#++#####', '########', ' ###### ', '   ## '],
    'ear': ['   +#  ', '  +#+# ', ' +#+#  ', '  +#+# ', ' +#+#  ', '  +#+# ', '   #   ', '   #   ',
            '   #   '],
    'egg': ['  ++  ', ' ++## ', '+#####', '######', '######', '######', ' #### '],
    'pickaxe': [' #######', '##     ##', '#   +#   #', '    #+', '    #+', '    #+', '    #+', '    #+'],
    'axe': ['   ###   ', '  ######', '  #######', '  ## #+#', '     #+', '     #+', '     #+', '     #+'],
    'shovel': ['   ##', '  ####', '  ####', '  ####', '   #+', '   #+', '   #+', '   #+', '   #+'],
    'hoe': ['  ####### ', ' ##     ##', '#    #+', '     #+', '     #+', '     #+', '     #+'],
    'fish': ['      # ', '  #### ##', ' ##+####', '#########', ' ####### ', '  #### ##', '      # '],
    'ingot': ['    ####', '  ##++###', ' #+++####', '#########', '########-', ' ######- ', '  ####-  '],
    'lump': ['  ## #  ', ' ####### ', '##+####-', '#+###+##', '######-#', ' ##-###  ', '  ###   '],
    'gem': ['  ####  ', ' #++### ', '#++#####', '########', ' ###### ', '  ####  ', '   ##   '],
    'helmet': ['  ####  ', ' ###### ', '########', '##    ##', '##    ##', '#      #'],
    'leggings': ['########', '########', '###  ###', '##    ##', '##    ##', '##    ##', '##    ##'],
    'boots': ['##    ##', '##    ##', '##    ##', '###   ###', '####  ####'],
    'feather': ['      ##', '     ###', '    ### ', '   ###  ', '  ###   ', ' ###    ', '###     ',
                '#       '],
}


ICONS = {   # name: (shape, colour)
    'axe': ('axe', (150, 156, 166)), 'saw': ('saw', (190, 194, 200)),
    'sword': ('sword', (210, 214, 222)), 'bow': ('bow', (130, 90, 50)),
    'crossbow': ('bow', (90, 64, 40)), 'trident': ('trident', (70, 160, 150)),
    'potion': ('bottle', (170, 64, 196)), 'bottle': ('bottle', (200, 220, 230)),
    'blaze_powder': ('dust', (240, 170, 40)), 'nether_wart': ('blob', (150, 30, 36)),
    'glowstone': ('dust', (250, 220, 120)), 'redstone': ('dust', (190, 20, 20)),
    'gunpowder': ('dust', (90, 90, 90)), 'spider_eye': ('blob', (130, 60, 70)),
    'sugar': ('dust', (240, 240, 240)), 'magma_cream': ('blob', (230, 120, 40)),
    'ghast_tear': ('bottle', (200, 230, 240)), 'golden_carrot': ('carrot', (240, 200, 50)),
    'carrot': ('carrot', (230, 120, 30)), 'saddle': ('saddle', (130, 70, 30)),
    'horse_armor': ('horse_armor', (210, 214, 222)),
    'diamond_horse_armor': ('horse_armor', (90, 220, 220)),
    'gold_horse_armor': ('horse_armor', (240, 200, 60)), 'lead': ('lead', (150, 110, 70)),
    'arrow': ('arrow', (180, 170, 150)), 'compass': ('compass', (150, 150, 160)),
    'paper': ('paper', (240, 236, 220)), 'banner_pattern': ('banner_pattern', (230, 210, 160)),
    'shears': ('shears', (200, 200, 210)), 'food': ('food', (170, 90, 60)),
    'chestplate': ('armor', (210, 214, 222)), 'shield': ('armor', (150, 110, 60)),
    'wool_white': ('square', (232, 232, 228)), 'wool_red': ('square', (160, 38, 34)),
    'wool_blue': ('square', (52, 66, 150)), 'wool_yellow': ('square', (222, 186, 46)),
    'wool_green': ('square', (84, 110, 30)), 'wool_black': ('square', (30, 30, 36)),
    'dye_red': ('dye', (190, 40, 40)), 'dye_blue': ('dye', (50, 70, 170)),
    'dye_yellow': ('dye', (240, 200, 40)), 'dye_green': ('dye', (90, 130, 40)),
    'dye_white': ('dye', (236, 236, 236)), 'dye_black': ('dye', (30, 30, 36)),
    # farm goods
    'pickaxe': ('pickaxe', (150, 150, 160)), 'axe': ('axe', (150, 150, 160)),
    'shovel': ('shovel', (150, 150, 160)), 'hoe': ('hoe', (150, 150, 160)),
    'wheat': ('ear', (214, 178, 66)), 'wheat_seeds': ('dust', (126, 150, 52)),
    'beetroot_seeds': ('dust', (150, 110, 70)), 'pumpkin_seeds': ('dust', (226, 220, 170)),
    'potato': ('blob', (196, 150, 86)), 'beetroot': ('blob', (140, 28, 52)),
    'egg': ('egg', (218, 190, 150)), 'feather': ('feather', (236, 236, 232)),
    'leather': ('square', (150, 92, 50)), 'raw_meat': ('food', (200, 90, 90)),
    'raw_chicken': ('food', (232, 190, 160)), 'bone_meal': ('dust', (238, 238, 226)),
    'cod': ('fish', (176, 150, 110)), 'salmon': ('fish', (170, 70, 60)),
    'cooked_cod': ('fish', (214, 186, 130)), 'porkchop': ('food', (226, 140, 140)),
    'beef': ('food', (180, 50, 50)),
    # smithing goods
    'iron_ingot': ('ingot', (214, 214, 218)), 'gold_ingot': ('ingot', (242, 200, 60)),
    'copper_ingot': ('ingot', (214, 122, 80)), 'netherite_ingot': ('ingot', (76, 66, 70)),
    'raw_iron': ('lump', (200, 170, 140)), 'raw_gold': ('lump', (230, 180, 60)),
    'coal': ('lump', (48, 48, 52)), 'charcoal': ('lump', (74, 62, 50)),
    'diamond': ('gem', (100, 226, 220)), 'emerald': ('gem', (60, 190, 90)),
    'helmet': ('helmet', (210, 214, 222)), 'leggings': ('leggings', (210, 214, 222)),
    'boots': ('boots', (210, 214, 222)),
}
# wood goods: <wood>_log, stripped_<wood>_log and <wood>_planks for each wood, in the
# wood's plank colour (the log's bark ring is drawn darker)
WOOD_ICON_COLOURS = {
    'oak': (184, 148, 92), 'spruce': (122, 90, 52), 'birch': (214, 198, 138),
    'jungle': (180, 128, 90), 'acacia': (176, 92, 52), 'dark_oak': (86, 58, 32),
    'cherry': (226, 178, 172), 'mangrove': (118, 54, 48), 'pale_oak': (226, 216, 208),
}
for _w, _c in WOOD_ICON_COLOURS.items():
    ICONS[f'{_w}_log'] = ('log', _c)
    ICONS[f'stripped_{_w}_log'] = ('stripped_log', _c)
    ICONS[f'{_w}_planks'] = ('planks', _c)
del _w, _c


def icon(name):
    shape, color = ICONS[name]
    rows = ICON_SHAPES[shape]
    h, w = len(rows), max(len(r) for r in rows)
    t = _icon()
    _paint(t, rows, color, ((N - h) // 2, (N - w) // 2))
    return done(t)


def diorite():
    """Natural diorite: off-white with dark grey speckle (no border)."""
    rng = rng_for('diorite')
    t = blobs((206, 206, 208), [(150, 150, 154), (176, 176, 180), (226, 226, 228),
                                (128, 128, 132)], rng, count=22, rmin=0.6, rmax=1.4)
    noise(t, rng, 5)
    return done(calibrate(t, 'diorite'))


def _potion(color, name):
    """Glass bottle: pale neck over a coloured liquid body."""
    t = solid((214, 226, 236))
    t[5:, :, :3] = color
    t[5, :, :3] = np.array(color, np.float32) + 50
    t[:, 2:4, :3] += 40
    return done(t)


def potion_red():
    return _potion((196, 40, 60), 'potion_red')


def potion_blue():
    return _potion((52, 82, 200), 'potion_blue')


def potion_green():
    return _potion((70, 170, 60), 'potion_green')


def sand():
    rng = rng_for('sand')
    t = blobs((220, 206, 160), [(206, 190, 142), (232, 220, 178), (196, 180, 134)], rng,
              count=30, rmin=0.5, rmax=1.2)
    noise(t, rng, 5)
    return done(t)


def sugar_cane():
    """Sugar cane sprite: three jointed green stalks with leaves."""
    t = np.zeros((N, N, 4), np.float32)
    for c in (3, 8, 12):
        t[:, c:c + 2, :3] = (130, 196, 90); t[:, c:c + 2, 3] = 255
        t[:, c, :3] = (164, 220, 120)
        for r in (3, 9, 14):
            t[r, c:c + 2, :3] = (92, 150, 62)
    for r, c, d in ((5, 2, -1), (11, 10, 1), (7, 7, -1)):
        for k in range(3):
            cc = c + d * k
            if 0 <= cc < N:
                t[r - k // 2, cc, :3] = (96, 160, 64); t[r - k // 2, cc, 3] = 255
    return done(t)


def stonecutter_side():
    """Stone base with a dark band under the deck."""
    rng = rng_for('stonecutter_side')
    t = solid((130, 130, 132))
    noise(t, rng, 7)
    t[0, :, :3] -= 22; t[-1, :, :3] -= 22
    t[:, 0, :3] -= 22; t[:, -1, :3] -= 22
    t[0:3, :, :3] = (96, 74, 50)             # wooden deck edge (top of the side)
    t[3, :, :3] = (60, 46, 32)
    return done(t)


def stonecutter_top():
    rng = rng_for('stonecutter_top')
    t = solid((112, 86, 58))
    noise(t, rng, 6)
    t[0, :, :3] -= 20; t[-1, :, :3] -= 20; t[:, 0, :3] -= 20; t[:, -1, :3] -= 20
    t[7:9, 1:15, :3] = (40, 40, 44)          # blade slot
    return done(t)


def saw_blade():
    """Round steel saw blade with teeth (alpha sprite)."""
    t = np.zeros((N, N, 4), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    r = np.hypot(yy - 7.5, xx - 7.5)
    m = r <= 7.4
    t[m, :3] = (176, 178, 186); t[m, 3] = 255
    teeth = (r > 6.2) & m & (((np.arctan2(yy - 7.5, xx - 7.5) * 8 / np.pi) % 2) > 1)
    t[teeth, 3] = 0
    t[(r > 5.2) & (r <= 6.2), :3] = (140, 142, 150)
    t[(r <= 1.6), :3] = (70, 70, 76)
    noise(t, rng_for('saw_blade'), 4)
    return done(t)


OBS = (22, 16, 34)


def crying_obsidian():
    """Obsidian with bright violet tear streaks running down."""
    rng = rng_for('crying_obsidian')
    t = blobs(OBS, [(30, 22, 48), (16, 12, 26), (40, 30, 62)], rng, count=14, rmin=1, rmax=2.6)
    noise(t, rng, 3)
    for _ in range(5):
        r, c = rng.integers(0, 10), rng.integers(1, 15)
        n = rng.integers(3, 7)
        t[r:r + n, c, :3] = (150, 70, 230)
        t[r + n - 1:r + n, c, :3] = (190, 120, 255)
    return done(t)


def nether_portal():
    """Swirling violet portal sheet."""
    rng = rng_for('nether_portal')
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    a = np.sin((xx * 0.55 + yy * 0.9)) + np.sin((xx * 1.1 - yy * 0.45) + 1.7)
    t = solid((112, 40, 190))
    t[..., 0] += a * 22; t[..., 1] += a * 10; t[..., 2] += a * 26
    noise(t, rng, 8)
    for _ in range(6):
        r, c = rng.integers(0, 16, 2)
        t[r, c, :3] = (214, 150, 255)
    return done(t)


def _cut_grid(base, name, hi=14, lo=-30):
    """Cut-block look: four 8x8 panels with a light top/left and dark bottom/right edge."""
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 5)
    for r0 in (0, 8):
        t[r0 + 7, :, :3] += lo
        t[r0, :, :3] += hi
        for c0 in (0, 8):
            t[r0:r0 + 7, c0, :3] += hi * 0.6
            t[r0:r0 + 7, c0 + 7, :3] += lo * 0.7
    return t


def cut_copper():
    """Fresh (waxed) cut copper: warm orange panels."""
    return done(_cut_grid((198, 112, 78), 'cut_copper'))


def cherry_planks():
    """Pale pink planks."""
    return done(planks((228, 180, 174), (176, 120, 118), rng_for('cherry')))


def mangrove_planks():
    """Deep red-brown planks."""
    return done(planks((122, 56, 50), (78, 32, 30), rng_for('mangrove')))


def pale_oak_planks():
    """Pale oak planks (1.21.4+): near off-white with a faint warm grey, grey seams so
    the boards still read on a white wall."""
    return done(planks((224, 217, 210), (160, 150, 144), rng_for('pale_oak'), board=4))


def pale_oak_log_side():
    """Pale oak bark: dark warm grey-brown with lighter vertical furrows."""
    return _log_side((92, 82, 76), (64, 56, 52), 'pale_oak_log')


def pale_oak_log_top():
    return _log_top((92, 82, 76), (222, 214, 206), (196, 186, 178), 'pale_oak_log_top')


def stripped_pale_oak_log_side():
    return _stripped_side((226, 218, 210), 'stripped_pale_oak_log', 14)


def stripped_pale_oak_log_top():
    return _log_top((214, 206, 198), (230, 222, 214), (200, 190, 182), 'stripped_pale_oak_log_top')


def sulfur_bricks():
    """Approximation of the modded/new sulfur bricks: mustard-yellow bricks."""
    return done(bricks((204, 176, 46), (140, 116, 26), rng_for('sulfur_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=6, hi=14, lo=-12))


def prismarine_bricks():
    """Teal-green bricks with darker joints."""
    return done(bricks((98, 168, 150), (58, 112, 100), rng_for('prismarine_bricks'),
                       row_h=8, brick_w=8, offset=4, amp=6, hi=14, lo=-12))


def red_nether_bricks():
    """Small dark-red bricks."""
    return done(bricks((112, 20, 22), (58, 6, 10), rng_for('red_nether_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=5, hi=12, lo=-10))


purple_concrete = _concrete('purple_concrete', (102, 34, 156))   # was a broken call; now the factory


def _copper_chest_base(name):
    """Copper chest: copper plates with darker riveted edges."""
    rng = rng_for(name)
    t = bordered((200, 112, 74), rng, edge=-46, inner_hi=16, amp=5)
    t[:, 7:9, :3] -= 18                  # vertical plate seam
    for r, c in ((2, 2), (2, 13), (13, 2), (13, 13)):
        t[r, c, :3] = (236, 170, 120)    # rivets
    return t


def copper_chest_side():
    t = _copper_chest_base('copper_chest_side')
    t[5, :, :3] = (110, 58, 36)          # lid seam
    return done(t)


def copper_chest_front():
    t = _copper_chest_base('copper_chest_front')
    t[5, :, :3] = (110, 58, 36)
    t[4:8, 7:9, :3] = (226, 214, 200)    # latch
    t[7, 7:9, :3] = (140, 120, 104)
    return done(t)


def copper_chest_top():
    return done(_copper_chest_base('copper_chest_top'))


def copper_golem_body():
    """Copper golem stand-in: plain warm copper with a light top edge."""
    rng = rng_for('copper_golem_body')
    t = solid((206, 118, 78))
    noise(t, rng, 6)
    t[0, :, :3] += 24
    t[-1, :, :3] -= 30
    return done(t)


def copper_golem_face():
    """Head front: two dark eyes and a nose ridge."""
    t = solid((206, 118, 78))
    noise(t, rng_for('copper_golem_face'), 5)
    t[0, :, :3] += 24
    t[5:9, 3:6, :3] = (40, 34, 30)
    t[5:9, 10:13, :3] = (40, 34, 30)
    t[6:7, 4:5, :3] = (120, 220, 210)    # eye glint
    t[6:7, 11:12, :3] = (120, 220, 210)
    t[8:13, 7:9, :3] -= 26               # nose
    return done(t)


def _furnace_stone(name):
    """Furnace body: grey cobble-like stone with a lighter rim."""
    rng = rng_for(name)
    t = blobs((122, 122, 122), [(138, 138, 138), (104, 104, 106), (130, 130, 132)],
              rng, count=14, rmin=1.2, rmax=2.4)
    noise(t, rng, 5)
    t[0, :, :3] += 14; t[:, 0, :3] += 8
    t[-1, :, :3] -= 26; t[:, -1, :3] -= 18
    return t


def furnace_side():
    return done(_furnace_stone('furnace_side'))


def furnace_top():
    """Top: smooth stone plate with a darker frame."""
    rng = rng_for('furnace_top')
    t = solid((146, 146, 146))
    noise(t, rng, 4)
    t[0:2, :, :3] -= 28; t[14:16, :, :3] -= 28
    t[:, 0:2, :3] -= 28; t[:, 14:16, :3] -= 28
    return done(t)


def furnace_front():
    """Front: stone with a dark fire mouth, a low orange glow inside it."""
    t = _furnace_stone('furnace_front')
    t[2:4, 3:13, :3] = (84, 84, 86)                  # lintel shadow over the mouth
    t[8:14, 3:13, :3] = (34, 32, 32)                 # fire mouth
    t[11:14, 4:12, :3] = (226, 118, 36)              # embers
    t[12:14, 5:11, :3] = (252, 190, 80)
    t[14, 2:14, :3] = (88, 88, 90)                   # sill
    return done(t)


def _blast_body(name):
    """Blast furnace body: dark iron-grey smooth stone with riveted bands."""
    rng = rng_for(name)
    t = solid((96, 98, 104))
    noise(t, rng, 4)
    for r in (0, 1, 14, 15):
        t[r, :, :3] = (64, 66, 72)
    for c in (0, 15):
        t[:, c, :3] -= 22
    for c in (2, 7, 12):
        t[0, c, :3] = (150, 152, 160); t[15, c, :3] = (150, 152, 160)
    return t


def blast_furnace_side():
    t = _blast_body('blast_furnace_side')
    t[6:10, 1:15, :3] = (136, 138, 144)              # light iron band
    t[7, 1:15, :3] = (114, 116, 122)
    return done(t)


def blast_furnace_top():
    t = _blast_body('blast_furnace_top')
    t[4:12, 4:12, :3] = (44, 44, 48)                 # flue
    t[5:11, 5:11, :3] = (60, 60, 66)
    return done(t)


def blast_furnace_front():
    """Front: iron grate over a glowing slot."""
    t = _blast_body('blast_furnace_front')
    t[3:13, 3:13, :3] = (38, 38, 42)
    t[8:12, 4:12, :3] = (232, 126, 40)
    t[10:12, 5:11, :3] = (255, 196, 86)
    for c in (5, 8, 11):                             # grate bars
        t[3:13, c, :3] = (124, 126, 132)
    t[5, 3:13, :3] = (124, 126, 132)
    return done(t)


def furnace_front_lit():
    """Lit furnace front: the mouth full of flame (furnace_front has embers only)."""
    t = _furnace_stone('furnace_front_lit')
    t[2:4, 3:13, :3] = (84, 84, 86)
    t[8:14, 3:13, :3] = (60, 40, 30)
    t[9:14, 4:12, :3] = (236, 130, 40)
    t[11:14, 5:11, :3] = (255, 206, 96)
    t[10, 6:8, :3] = (255, 226, 140)
    t[14, 2:14, :3] = (88, 88, 90)
    return done(t)


def blast_furnace_front_lit():
    """Lit blast furnace front: the slot behind the grate glows brighter."""
    t = _blast_body('blast_furnace_front_lit')
    t[3:13, 3:13, :3] = (60, 42, 34)
    t[6:12, 4:12, :3] = (240, 136, 44)
    t[8:12, 5:11, :3] = (255, 210, 100)
    for c in (5, 8, 11):
        t[3:13, c, :3] = (124, 126, 132)
    t[5, 3:13, :3] = (124, 126, 132)
    return done(t)


DRIP = [(150, 116, 92), (132, 101, 80), (166, 132, 106), (120, 90, 72)]


def dripstone_block():
    """Warm brown-beige stone in wavy horizontal bands."""
    rng = rng_for('dripstone_block')
    t = solid(DRIP[0])
    phase = rng.uniform(0, 6.3)
    for r in range(N):
        tone = DRIP[int((r + 1) // 3) % len(DRIP)]
        for c in range(N):
            rr = r + int(round(0.9 * np.sin(c * 0.7 + phase)))
            t[r, c, :3] = DRIP[int(rr // 3) % len(DRIP)] if 0 <= rr < N else tone
    noise(t, rng, 6)
    for _ in range(5):                                   # small dark pits
        r, c = rng.integers(0, N, 2)
        t[r, c, :3] -= 28
    t[0, :, :3] += 8
    return done(t)


def pointed_dripstone():
    """Spike texture: the dripstone colours in vertical streaks."""
    rng = rng_for('pointed_dripstone')
    t = solid(DRIP[0])
    for c in range(N):
        t[:, c, :3] = DRIP[(c // 2 + int(rng.integers(0, 2))) % len(DRIP)]
    noise(t, rng, 6)
    for r in range(0, N, 4):
        t[r, :, :3] -= 10
    return done(t)


def cauldron_top():
    rng = rng_for('cauldron_top')
    t = solid((96, 96, 104))
    noise(t, rng, 5)
    return done(t)


# ---------------------------------------------------------------- food-farm plants
def _px(t, r, c, col):
    if 0 <= r < N and 0 <= c < N:
        t[r, c, :3] = col
        t[r, c, 3] = 255


def cactus_side():
    """Green ribbed body with pale spine dots."""
    rng = rng_for('cactus_side')
    t = solid((38, 120, 48))
    for c in (3, 7, 11):
        t[:, c, :3] = (30, 98, 40)
    t[:, 0, :3] = (24, 80, 34); t[:, -1, :3] = (24, 80, 34)
    for r in range(1, N, 4):
        for c in (1, 5, 9, 13):
            _px(t, r + (c // 4) % 2 * 2, c, (226, 224, 170))
    noise(t, rng, 6)
    return done(t)


def cactus_top():
    rng = rng_for('cactus_top')
    t = solid((52, 140, 58))
    t[0:2, :, :3] = (30, 98, 40); t[-2:, :, :3] = (30, 98, 40)
    t[:, 0:2, :3] = (30, 98, 40); t[:, -2:, :3] = (30, 98, 40)
    t[5:11, 5:11, :3] = (78, 168, 76)
    noise(t, rng, 6)
    return done(t)


def bamboo():
    """Two slim jointed green canes with small leaves."""
    rng = rng_for('bamboo')
    t = _sprite()
    for c, off in ((4, 0), (10, 3)):
        for r in range(N):
            for k in range(2):
                _px(t, r, c + k, (126, 170, 56) if k == 0 else (96, 140, 40))
        for r in range(2 + off, N, 6):
            for k in range(-1, 3):
                _px(t, r, c + k, (70, 104, 30))
    for r, c, d in ((3, 5, 1), (7, 9, -1), (11, 5, 1)):
        for k in range(1, 4):
            _px(t, r + k // 2, c + d * k, (86, 150, 52))
            _px(t, r + k // 2 - 1, c + d * k, (110, 176, 66))
    noise(t, rng, 6)
    return done(t)


def torchflower():
    """Orange torch-shaped blooms on green stems."""
    rng = rng_for('torchflower')
    t = _sprite()
    for cx, top in ((4, 4), (11, 6)):
        for r in range(top + 3, N):
            _px(t, r, cx, (64, 128, 40))
        for r in range(top, top + 4):
            for c in range(cx - 1, cx + 2):
                _px(t, r, c, (236, 120, 24) if r > top else (250, 196, 60))
        _px(t, top - 1, cx, (252, 224, 90))
    leaf = [(13, 6), (13, 7), (12, 8), (14, 7), (14, 9)]
    for r, c in leaf:
        _px(t, r, c, (58, 118, 40))
    noise(t, rng, 6)
    return done(t)


def pitcher_plant():
    """Blue-green pitcher pods with a pink lip."""
    rng = rng_for('pitcher_plant')
    t = _sprite()
    for cx, top in ((5, 3), (11, 7)):
        for r in range(top + 4, N):
            _px(t, r, cx, (60, 122, 74))
        for r in range(top, top + 5):
            w = 2 if r < top + 3 else 1
            for c in range(cx - w, cx + w + 1):
                _px(t, r, c, (64, 150, 168) if r > top else (222, 120, 170))
        _px(t, top, cx, (110, 40, 70))
    for r, c in ((13, 3), (13, 4), (12, 8), (13, 8), (14, 9), (13, 13)):
        _px(t, r, c, (54, 112, 66))
    noise(t, rng, 6)
    return done(t)


def sweet_berry_bush():
    """Dense green bush with red berries."""
    rng = rng_for('sweet_berry_bush')
    t = _sprite()
    for r in range(3, N):
        half = min(7, 2 + (r - 3))
        for c in range(8 - half, 8 + half):
            _px(t, r, c, (48, 112, 52) if (r + c) % 3 else (62, 132, 60))
    for r, c in ((6, 5), (8, 10), (9, 4), (11, 8), (12, 12), (13, 3), (5, 9), (10, 6)):
        _px(t, r, c, (196, 36, 44)); _px(t, r, c + 1, (150, 24, 36))
    noise(t, rng, 8)
    return done(t)


def _mushroom(cap, dark, name):
    rng = rng_for(name)
    t = _sprite()
    for cx, top in ((5, 8), (11, 5)):
        for r in range(top + 3, N):
            _px(t, r, cx, (226, 220, 200)); _px(t, r, cx + 1, (196, 188, 168))
        for r in range(top, top + 3):
            w = 3 if r > top else 2
            for c in range(cx - w, cx + w + 2):
                _px(t, r, c, cap if r > top else dark)
        if name == 'red_mushroom':
            _px(t, top + 1, cx - 1, (244, 240, 230)); _px(t, top + 1, cx + 2, (244, 240, 230))
    noise(t, rng, 6)
    return done(t)


def red_mushroom():
    return _mushroom((200, 36, 38), (160, 24, 30), 'red_mushroom')


def brown_mushroom():
    return _mushroom((150, 110, 78), (118, 84, 58), 'brown_mushroom')


def melon_stem():
    """Attached stem / vine, a paler green than the pumpkin's."""
    rng = rng_for('melon_stem')
    t = _sprite()
    for r in range(8, N):
        c = int(6 + 4 * np.sin(r * 0.6 + 1))
        t[r, c:c + 2, :3] = (110, 158, 60)
        t[r, c:c + 2, 3] = 255
    for r0, c0 in ((9, 10), (12, 3), (14, 8)):
        t[r0:r0 + 2, c0:c0 + 3, :3] = (84, 140, 52)
        t[r0:r0 + 2, c0:c0 + 3, 3] = 255
    noise(t, rng, 6)
    return done(t)


def cocoa():
    """Cocoa pod: orange-brown ribbed pod with a green stalk."""
    rng = rng_for('cocoa')
    t = solid((176, 104, 40))
    for c in (3, 8, 12):
        t[:, c, :3] = (136, 78, 28)
    t[0:3, :, :3] = (88, 132, 44)
    noise(t, rng, 8)
    return done(t)


# ---------------------------------------------------------------- more woods: logs, stripped logs, planks
def acacia_log_side():
    """Acacia bark: grey-brown with orange-ish streaks."""
    t = _log_side((104, 94, 86), (72, 64, 58), 'acacia_log').astype(np.float32)
    rng = rng_for('acacia_log_streak')
    for _ in range(5):
        r, c = rng.integers(0, N - 2), rng.integers(0, N)
        t[r:r + 2, c, :3] = (150, 92, 54)
    return done(t)


def acacia_log_top():
    return _log_top((98, 90, 82), (186, 106, 62), (154, 84, 48), 'acacia_log_top')


def _stripped_side(base, name, step=16):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 5)
    for c in range(1, N, 4):
        t[:, c, :3] -= step
    return done(t)


def stripped_dark_oak_log_side():
    return _stripped_side((84, 60, 34), 'stripped_dark_oak_log', 12)


def stripped_dark_oak_log_top():
    return _log_top((76, 54, 30), (96, 70, 40), (68, 48, 26), 'stripped_dark_oak_log_top')


def stripped_birch_log_side():
    return _stripped_side((196, 176, 122), 'stripped_birch_log')


def stripped_birch_log_top():
    return _log_top((186, 166, 114), (204, 184, 130), (170, 150, 100), 'stripped_birch_log_top')


def stripped_jungle_log_side():
    return _stripped_side((172, 132, 86), 'stripped_jungle_log')


def stripped_jungle_log_top():
    return _log_top((160, 120, 76), (182, 142, 96), (146, 108, 66), 'stripped_jungle_log_top')


def stripped_acacia_log_side():
    return _stripped_side((172, 96, 58), 'stripped_acacia_log')


def stripped_acacia_log_top():
    return _log_top((160, 88, 52), (180, 106, 66), (142, 78, 46), 'stripped_acacia_log_top')


def birch_planks():
    return done(planks((198, 178, 122), (140, 120, 78), rng_for('birch')))


def jungle_planks():
    return done(planks((172, 128, 90), (112, 78, 52), rng_for('jungle')))


def acacia_planks():
    return done(planks((176, 94, 52), (116, 58, 30), rng_for('acacia')))


def cobweb():
    """Cobweb sprite (alpha-tested): radial threads and a few rings, pale grey."""
    t = _sprite()
    col = (226, 228, 232)
    for k in range(N):                                   # radial threads
        for r, c in ((k, k), (k, N - 1 - k), (k, 7), (7, k)):
            _px(t, r, c, col)
    for rad in (3, 6):                                   # rings (diamond-shaped)
        for k in range(-rad, rad + 1):
            for r, c in ((7 + k, 7 + rad - abs(k)), (7 + k, 7 - rad + abs(k))):
                _px(t, r, c, (200, 202, 208))
    return done(t)


def hanging_roots():
    """Hanging roots sprite (alpha-tested): tan strands hanging from the top
    edge, longer in the middle; reads as a bundle of drying herbs."""
    rng = rng_for('hanging_roots')
    t = _sprite()
    for c, ln in ((2, 6), (4, 10), (6, 13), (8, 14), (10, 12), (12, 9), (14, 5)):
        for r in range(0, ln):
            _px(t, r, c, (150, 116, 76) if r % 3 else (120, 92, 58))
        _px(t, ln - 1, c, (176, 140, 96))
    t[0:2, 1:15, :3] = (104, 80, 52); t[0:2, 1:15, 3] = 255     # tied at the top
    noise(t, rng, 6)
    return done(t)


# ---------------------------------------------------------------- nether materials
def netherrack():
    """Rough dark-red rock: blotches of deeper and lighter red, a few dark pits."""
    rng = rng_for('netherrack')
    t = blobs((110, 40, 40), [(92, 30, 32), (130, 52, 50), (78, 24, 28)], rng, count=18, rmin=1, rmax=2.4)
    noise(t, rng, 7)
    for _ in range(7):
        r, c = rng.integers(0, 16, 2)
        t[r, c, :3] = (58, 16, 20)
    return done(t)


def nether_bricks():
    """Small, very dark red-brown bricks (darker and browner than red nether bricks)."""
    return done(bricks((64, 30, 36), (30, 14, 18), rng_for('nether_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=4, hi=12, lo=-8))


def quartz_block_side():
    """Smooth off-white quartz with a soft bevel."""
    rng = rng_for('quartz_block_side')
    t = bordered((232, 226, 218), rng, edge=-18, inner_hi=8, amp=3)
    return done(t)


def quartz_block_top():
    rng = rng_for('quartz_block_top')
    t = bordered((238, 233, 226), rng, edge=-22, inner_hi=10, amp=2, inset=2)
    return done(t)


def ancient_debris_side():
    """Brown-grey rock wrapped in darker curved bands, a pale core streak."""
    rng = rng_for('ancient_debris_side')
    t = solid((96, 72, 64))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for cy, cx in ((4.5, 4.5), (11.5, 10.5)):
        d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        ring = (np.abs(d - 3.2) < 0.7) | (np.abs(d - 5.6) < 0.6)
        t[ring, :3] = (64, 46, 42)
        t[d < 1.4, :3] = (168, 140, 126)
    t[0, :, :3] -= 20; t[:, 0, :3] -= 14
    return done(t)


def ancient_debris_top():
    rng = rng_for('ancient_debris_top')
    t = solid((88, 66, 58))
    noise(t, rng, 6)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    d = np.sqrt((yy - 7.5) ** 2 + (xx - 7.5) ** 2)
    for r in (2.5, 5.0, 7.2):
        t[np.abs(d - r) < 0.6, :3] = (60, 42, 38)
    t[d < 1.2, :3] = (160, 132, 118)
    return done(t)


def netherite_block():
    """Very dark brown-grey metal block in four plates."""
    rng = rng_for('netherite_block')
    t = bordered((66, 60, 62), rng, edge=-24, inner_hi=14, amp=3)
    t[7:9, 1:15, :3] -= 16
    t[1:15, 7:9, :3] -= 16
    t[2, 2:7, :3] += 10; t[9, 9:14, :3] += 10
    return done(t)


def glowstone():
    """Warm yellow glowing lumps on a darker amber ground."""
    rng = rng_for('glowstone')
    t = blobs((170, 120, 60), [(236, 196, 120), (252, 226, 160), (206, 156, 82)], rng,
              count=16, rmin=1, rmax=2.2)
    noise(t, rng, 6)
    return done(t)


def soul_lantern_body():
    """Lantern body with a pale cyan soul flame."""
    t = solid((120, 220, 226))
    t[:, 0:2, :3] = (52, 52, 60); t[:, 14:16, :3] = (52, 52, 60)
    t[0:2, :, :3] = (52, 52, 60); t[14:16, :, :3] = (52, 52, 60)
    t[5:11, 6:10, :3] = (210, 250, 252)
    return done(t)


# --------------------------------------------------------------- treasury: gem blocks, valuables, villager
def diamond_block():
    """Pale cyan polished block: a light frame round faceted cyan panes."""
    rng = rng_for('diamond_block')
    t = bordered((112, 218, 214), rng, edge=-34, inner_hi=26, amp=4)
    for r, c in ((3, 3), (3, 9), (9, 3), (9, 9)):
        t[r:r + 4, c:c + 4, :3] += 14
        t[r, c:c + 4, :3] += 22
    return done(t)


def emerald_block():
    """Bright green polished block with a darker lattice of facets."""
    rng = rng_for('emerald_block')
    t = bordered((60, 196, 96), rng, edge=-40, inner_hi=24, amp=5)
    for k in (5, 10):
        t[k, 1:15, :3] -= 26
        t[1:15, k, :3] -= 26
    return done(t)


def villager_robe():
    """A villager's plain brown robe."""
    return _coat((116, 82, 58), [(98, 68, 48), (132, 96, 68)], 'villager_robe', count=8, rmin=1, rmax=2)


def villager_face():
    """A villager's tan face and big nose (the nose is a separate box)."""
    return _coat((190, 140, 108), [(170, 122, 92)], 'villager_face', count=4, rmin=1, rmax=2)


ICON_SHAPES.update({
    'gem': ['  ####  ', ' #++++# ', '#++####+', '#+#####-', ' #####- ', '  ###-  ', '   #-   '],
    'emerald': ['   ##   ', '  #++#  ', ' #+##-# ', ' #+##-# ', ' #+##-# ', ' #+##-# ', '  #--#  ',
                '   ##   '],
    'ingot': ['   ######', '  #++++##', ' #+#####-', '#######- ', '#####--  '],
    'book': ['########', '#+++++-#', '#+---+-#', '#+++++-#', '#+---+-#', '#+++++-#', '#+++++-#',
             '########'],
    'elytra': ['##      ##', '###    ###', '+###  ###+', '+###  ###+', ' +##  ##+ ', ' +##  ##+ ',
               '  +#  #+  ', '   #  #   '],
    'totem': ['  ####  ', '  #--#  ', '  ####  ', '########', ' ###### ', '  ####  ', '  #  #  ',
              '  #  #  '],
    'star': ['   #   ', '   #   ', '  ###  ', '#######', ' ##### ', '  ###  ', ' ## ## ', '#     #'],
})
ICONS.update({
    'diamond': ('gem', (90, 220, 214)), 'emerald': ('emerald', (50, 190, 90)),
    'gold_ingot': ('ingot', (240, 196, 56)), 'iron_ingot': ('ingot', (210, 210, 214)),
    'netherite_ingot': ('ingot', (80, 72, 74)), 'enchanted_book': ('book', (130, 60, 190)),
    'elytra': ('elytra', (150, 150, 176)), 'totem': ('totem', (226, 196, 70)),
    'nether_star': ('star', (236, 240, 220)), 'lapis': ('gem', (40, 70, 190)),
})

# ---------------------------------------------------------------- tall flowers and azaleas
def _tall_flower_lower(name, leaf=(70, 138, 46), dark=(50, 108, 36)):
    """Lower half of a 2-tall flower: a dense clump of stems and broad leaves
    that fills the cell, so the plant reads as one tall bush with its top."""
    rng = rng_for(name + '_lower')
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    clump = (np.abs(xx - 7.5) <= 6.5 - (N - 1 - yy) * 0.08)
    t[clump, :3] = leaf; t[clump, 3] = 255
    for _ in range(40):
        r, c = int(rng.integers(0, N)), int(rng.integers(1, N - 1))
        if t[r, c, 3]:
            _px(t, r, c, dark)
    for _ in range(14):
        r, c = int(rng.integers(0, N)), int(rng.integers(0, N))
        t[r, c, 3] = 0
    for cx in (4, 8, 11):
        for r in range(N - 4, N):
            _px(t, r, cx, dark)
    noise(t, rng, 6)
    return done(t)


def _tall_flower_upper(name, petals, centre=None, cone=False):
    """Upper half of a 2-tall flower: leafy stems rising from the bottom edge
    to a crown of large blossoms (petals: colours drawn at random)."""
    rng = rng_for(name + '_upper')
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    leaves = (yy >= 10) & (np.abs(xx - 7.5) <= 2 + (yy - 10) * 0.9)
    t[leaves, :3] = (70, 138, 46); t[leaves, 3] = 255
    for _ in range(18):
        r, c = int(rng.integers(9, N)), int(rng.integers(1, N - 1))
        _px(t, r, c, (50, 108, 36))
    for cx in (4, 8, 11):                            # stems up into the crown
        for r in range(5, N):
            _px(t, r, cx, (56, 116, 38))
    if cone:                                         # lilac: narrow-topped florets
        heads = [((3.5, 2), (4.5, 10)), ((8, 0), (8.5, 9)), ((12, 2), (12, 10))]
        for (cx0, r0), (cx1, r1) in heads:
            for r in range(int(r0), int(r1) + 1):
                w = 0.3 + (r - r0) * 0.18
                cx = cx0 + (cx1 - cx0) * (r - r0) / max(1, r1 - r0)
                for c in range(int(np.floor(cx - w)), int(np.ceil(cx + w)) + 1):
                    _px(t, r, c, petals[rng.integers(len(petals))])
    else:
        for cx, cy, rad in ((4, 5, 2.6), (11, 4, 2.6), (8, 8.5, 2.2)):
            m = (yy - cy) ** 2 + (xx - cx) ** 2 <= rad * rad
            for r, c in zip(*np.nonzero(m)):
                _px(t, r, c, petals[rng.integers(len(petals))])
            if centre is not None:
                _px(t, int(round(cy)), int(round(cx)), centre)
    noise(t, rng, 5)
    return done(t)


def lilac_lower():
    return _tall_flower_lower('lilac')


def lilac_upper():
    """Lilac: tall cones of small pale purple florets."""
    return _tall_flower_upper('lilac', [(196, 150, 214), (176, 124, 200), (218, 184, 230)],
                              cone=True)


def peony_lower():
    return _tall_flower_lower('peony')


def peony_upper():
    """Peony: big round soft-pink blooms."""
    return _tall_flower_upper('peony', [(236, 170, 206), (220, 146, 190), (248, 196, 222)],
                              centre=(206, 120, 170))


def rose_bush_lower():
    return _tall_flower_lower('rose_bush', leaf=(56, 118, 40), dark=(40, 92, 30))


def rose_bush_upper():
    """Rose bush: a dense dark-green bush dotted with red roses."""
    rng = rng_for('rose_bush_upper')
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    bush = ((yy - 10) ** 2 / 81.0 + (xx - 7.5) ** 2 / 56.0 <= 1) & (yy >= 2)
    t[bush, :3] = (54, 116, 40); t[bush, 3] = 255
    for _ in range(26):
        r, c = int(rng.integers(3, N)), int(rng.integers(0, N))
        if t[r, c, 3]:
            _px(t, r, c, (40, 92, 30))
    for r, c in ((4, 5), (5, 10), (8, 3), (8, 8), (10, 12), (12, 6), (6, 7), (11, 9)):
        if t[r, c, 3]:
            _px(t, r, c, (196, 28, 36)); _px(t, r, c + 1, (168, 20, 30))
            _px(t, r - 1, c, (228, 60, 64))
    noise(t, rng, 5)
    return done(t)


def azalea_side():
    """Azalea bush side: leafy top over a woody under-frame (the stems show
    through the lower part)."""
    rng = rng_for('azalea_side')
    t = _leaves((92, 130, 48), [(84, 124, 42), (104, 146, 54), (70, 106, 36)], 'azalea_side')
    t = t.astype(np.float32)
    for c in (3, 8, 12):
        t[9:, c, :3] = (110, 84, 52)
    t[12:, :, :3] = t[12:, :, :3] * 0.8
    noise(t, rng, 3)
    return done(t)


def azalea_top():
    return _leaves((92, 130, 48), [(84, 124, 42), (104, 146, 54), (70, 106, 36)], 'azalea_top')


def _azalea_flowers(t, name):
    rng = rng_for(name)
    t = t.astype(np.float32)
    for _ in range(11):
        r, c = int(rng.integers(0, 11)), int(rng.integers(0, N))
        _px(t, r, c, (214, 108, 196)); _px(t, r, (c + 1) % N, (236, 150, 220))
        _px(t, (r + 1) % N, c, (186, 80, 170))
    return done(t)


def flowering_azalea_side():
    """Flowering azalea side: the azalea with pink-magenta blossoms."""
    return _azalea_flowers(azalea_side(), 'flowering_azalea_side')


def flowering_azalea_top():
    return _azalea_flowers(azalea_top(), 'flowering_azalea_top')


# ---------------------------------------------------------------- more forestry: acacia, mangrove, pale oak, poplar
def acacia_leaves():
    """Acacia leaves: dry olive green."""
    return _leaves((92, 118, 40), [(74, 98, 30), (112, 138, 52), (62, 84, 26)], 'acacia_leaves')


def acacia_sapling():
    return _sapling((104, 94, 86), (110, 136, 48), (80, 104, 34), 'acacia_sapling', 'fan')


def mangrove_log_side():
    """Mangrove bark: dark red-brown with darker furrows."""
    return _log_side((96, 46, 38), (64, 30, 26), 'mangrove_log')


def mangrove_log_top():
    return _log_top((90, 44, 36), (124, 58, 48), (100, 46, 38), 'mangrove_log_top')


def mangrove_leaves():
    """Mangrove leaves: deep saturated green."""
    return _leaves((50, 112, 38), [(38, 92, 28), (70, 136, 52), (30, 76, 22)], 'mangrove_leaves')


def mangrove_roots():
    """Mangrove roots: a tangle of thin brown roots over dark gaps."""
    rng = rng_for('mangrove_roots')
    t = solid((44, 32, 26))
    yy, xx = np.mgrid[0:N, 0:N]
    for k in range(6):
        a = rng.uniform(-0.9, 0.9)
        c0 = rng.uniform(0, N)
        m = np.abs((xx - c0) - a * (yy - 7.5)) <= 0.8
        t[m, :3] = (96, 70, 46) if k % 2 else (82, 58, 38)
    noise(t, rng, 6)
    return done(t)


def mangrove_propagule():
    """Mangrove propagule: a hanging green seed pod sprite with a small leaf top."""
    rng = rng_for('mangrove_propagule')
    t = _sprite()
    yy, xx = np.mgrid[0:N, 0:N]
    pod = (np.abs(xx - 7.5) <= 1.2) & (yy >= 6) & (yy <= 15)
    t[pod, :3] = (96, 140, 56); t[pod, 3] = 255
    top = (yy - 4) ** 2 / 4 + (xx - 7.5) ** 2 / 16 <= 1
    t[top, :3] = (60, 120, 40); t[top, 3] = 255
    noise(t, rng, 6)
    return done(t)


def pale_oak_leaves():
    """Pale oak leaves: washed-out grey green."""
    return _leaves((150, 158, 140), [(128, 136, 120), (172, 178, 162), (112, 120, 106)],
                   'pale_oak_leaves')


def pale_oak_sapling():
    return _sapling((92, 82, 76), (160, 166, 150), (124, 132, 116), 'pale_oak_sapling')


def pale_moss_block():
    """Pale moss: soft grey-green carpet of small tufts."""
    rng = rng_for('pale_moss_block')
    t = blobs((150, 156, 136), [(132, 140, 120), (170, 174, 156), (122, 128, 110)], rng,
              count=24, rmin=0.6, rmax=1.6)
    noise(t, rng, 6)
    return done(t)


def poplar_log_side():
    """Poplar bark (proposal, Minecraft 26.3): warm grey like pale oak, with dark eye
    marks across the grain."""
    t = _log_side((128, 118, 108), (96, 88, 80), 'poplar_log').astype(np.float32)
    rng = rng_for('poplar_log_eyes')
    for _ in range(3):
        r, c = rng.integers(1, N - 1), rng.integers(0, N - 3)
        t[r, c:c + 3, :3] = (62, 56, 52)
    return done(t)


def poplar_log_top():
    return _log_top((124, 114, 104), (214, 204, 190), (186, 174, 160), 'poplar_log_top')


def poplar_leaves_red():
    return _leaves((176, 52, 36), [(146, 38, 28), (204, 76, 50), (122, 30, 24)], 'poplar_leaves_red')


def poplar_leaves_orange():
    return _leaves((212, 116, 38), [(184, 92, 28), (232, 144, 58), (160, 76, 24)],
                   'poplar_leaves_orange')


def poplar_leaves_yellow():
    return _leaves((222, 188, 56), [(196, 160, 40), (240, 210, 88), (170, 136, 34)],
                   'poplar_leaves_yellow')


def poplar_sapling():
    return _sapling((128, 118, 108), (214, 150, 48), (186, 96, 36), 'poplar_sapling', 'cone')


# ---------------------------------------------------------------- the 16 dye colours
# One generator per colour and kind (wool, concrete, terracotta, glazed terracotta,
# stained glass, banner, sheep coat), drawn procedurally from an approximate colour.
# Generators that already exist above (red_wool, white_concrete, ...) are kept.
DYE_COLOURS = ('white', 'light_gray', 'gray', 'black', 'brown', 'red', 'orange', 'yellow',
               'lime', 'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink')
DYE_WOOL = {'white': (232, 232, 228), 'light_gray': (142, 142, 134), 'gray': (64, 68, 72),
            'black': (30, 30, 36), 'brown': (114, 72, 42), 'red': (160, 38, 34),
            'orange': (236, 118, 22), 'yellow': (222, 186, 46), 'lime': (112, 184, 28),
            'green': (84, 110, 30), 'cyan': (22, 136, 144), 'light_blue': (60, 172, 214),
            'blue': (52, 66, 150), 'purple': (122, 50, 164), 'magenta': (188, 70, 178),
            'pink': (234, 142, 172)}
DYE_CONCRETE = {'white': (207, 213, 214), 'light_gray': (125, 125, 115), 'gray': (54, 57, 61),
                'black': (12, 14, 18), 'brown': (96, 59, 31), 'red': (142, 33, 33),
                'orange': (224, 97, 1), 'yellow': (240, 175, 21), 'lime': (94, 169, 24),
                'green': (73, 91, 36), 'cyan': (21, 119, 136), 'light_blue': (36, 137, 199),
                'blue': (44, 46, 143), 'purple': (102, 34, 156), 'magenta': (169, 48, 159),
                'pink': (213, 101, 142)}
DYE_TERRACOTTA = {'white': (209, 178, 161), 'light_gray': (135, 107, 98), 'gray': (58, 42, 36),
                  'black': (37, 23, 16), 'brown': (77, 51, 36), 'red': (176, 64, 48),
                  'orange': (161, 83, 37), 'yellow': (186, 133, 35), 'lime': (103, 117, 52),
                  'green': (76, 83, 42), 'cyan': (86, 91, 91), 'light_blue': (116, 112, 142),
                  'blue': (74, 59, 91), 'purple': (118, 70, 86), 'magenta': (149, 88, 108),
                  'pink': (161, 78, 78)}


def _shade(rgb, k):
    return tuple(max(0, min(255, int(c * k))) for c in rgb)


def _dye_wool(c):
    def gen():
        return done(_wool(DYE_WOOL[c], f'{c}_wool'))
    gen.__name__ = f'{c}_wool'
    return gen


def _dye_terracotta(name, rgb):
    def gen():
        rng = rng_for(name)
        t = solid(rgb)
        noise(t, rng, 6)
        return done(t)
    gen.__name__ = name
    return gen


def _dye_glazed(c):
    """Glazed terracotta: a glossy tile with a pale border and a corner-to-corner swirl."""
    name = f'{c}_glazed_terracotta'

    def gen():
        rng = rng_for(name)
        base = DYE_CONCRETE[c]
        light = _shade(base, 1.35) if sum(base) < 360 else _shade(base, 0.72)
        t = solid(base)
        noise(t, rng, 4)
        t[0, :, :3] = t[-1, :, :3] = light
        t[:, 0, :3] = t[:, -1, :3] = light
        yy, xx = np.mgrid[0:N, 0:N]
        ring = np.abs(np.hypot(yy - 3.5, xx - 3.5) - 6) < 1.1      # quarter arc round one corner
        ring |= np.abs(np.hypot(yy - 11.5, xx - 11.5) - 6) < 1.1   # and the opposite corner
        t[ring, :3] = light
        t[7:9, 7:9, :3] = _shade(light, 1.1)
        return done(t)
    gen.__name__ = name
    return gen


def _dye_glass(c):
    """Stained glass: a tinted, fairly opaque pane with a darker frame and a glint."""
    name = f'{c}_glass'

    def gen():
        rgb = DYE_WOOL[c]
        t = solid(_shade(rgb, 1.1), alpha=150)
        frame = _shade(rgb, 0.7)
        t[0, :, 3] = t[-1, :, 3] = 230
        t[:, 0, 3] = t[:, -1, 3] = 230
        t[0, :, :3] = t[-1, :, :3] = frame
        t[:, 0, :3] = t[:, -1, :3] = frame
        glint = tuple(min(255, v + 70) for v in rgb)
        for i in range(4):
            t[3 + i, 9 - i, :3] = glint
            t[3 + i, 9 - i, 3] = 190
        return done(t)
    gen.__name__ = name
    return gen


def _dye_banner(c):
    name = f'{c}_banner'

    def gen(half='upper'):
        rgb = DYE_WOOL[c]
        emblem = (226, 222, 206) if sum(rgb) < 420 else (40, 40, 46)
        return banner(rgb, emblem, half, name)
    gen.__name__ = name
    return gen


def _dye_coat(c):
    name = f'{c}_sheep_wool'

    def gen():
        rgb = DYE_WOOL[c]
        return _coat(rgb, [_shade(rgb, 0.9), _shade(rgb, 1.06)], name, count=14, rmin=0.8, rmax=1.6)
    gen.__name__ = name
    return gen


for _c in DYE_COLOURS:
    globals().setdefault(f'{_c}_wool', _dye_wool(_c))
    globals().setdefault(f'{_c}_concrete', _concrete(f'{_c}_concrete', DYE_CONCRETE[_c]))
    globals().setdefault(f'{_c}_terracotta', _dye_terracotta(f'{_c}_terracotta', DYE_TERRACOTTA[_c]))
    globals().setdefault(f'{_c}_glazed_terracotta', _dye_glazed(_c))
    globals().setdefault(f'{_c}_glass', _dye_glass(_c))
    globals().setdefault(f'{_c}_banner', _dye_banner(_c))
    globals().setdefault(f'{_c}_sheep_wool', _dye_coat(_c))
terracotta = _dye_terracotta('terracotta', (152, 94, 67))
red_sand = _dye_terracotta('red_sand', (190, 102, 33))
clay = _dye_terracotta('clay', (160, 166, 179))


# ---------------------------------------------------------------- sandstone / prismarine / copper / crimson
SAND = (214, 198, 150)


def sandstone_side():
    """Layered sandstone: tan with a pale top band, faint strata and a darker foot."""
    rng = rng_for('sandstone_side')
    t = solid(SAND)
    noise(t, rng, 5)
    t[0:3, :, :3] += 12
    t[3, :, :3] -= 10
    for r in (7, 11):
        t[r, :, :3] -= 6
    t[13:, :, :3] -= 12
    t[15, :, :3] -= 10
    return done(t)


def sandstone_top():
    rng = rng_for('sandstone_top')
    t = solid((222, 208, 160))
    noise(t, rng, 4)
    return done(t)


def smooth_sandstone():
    """Plain pale tan, barely any grain."""
    rng = rng_for('smooth_sandstone')
    t = solid((226, 212, 166))
    noise(t, rng, 3)
    return done(t)


def cut_sandstone():
    """Two smooth horizontal courses with a light top and dark bottom edge each."""
    rng = rng_for('cut_sandstone')
    t = solid((218, 202, 154))
    noise(t, rng, 4)
    for r0 in (0, 8):
        t[r0, :, :3] += 14
        t[r0 + 7, :, :3] -= 26
    t[:, 0, :3] += 6
    t[:, -1, :3] -= 12
    return done(t)


def chiseled_sandstone():
    """Sandstone panel with a carved stepped-diamond motif between two plain bands."""
    t = solid((216, 200, 152))
    noise(t, rng_for('chiseled_sandstone'), 4)
    t[0:2, :, :3] += 10
    t[2, :, :3] -= 22
    t[13, :, :3] -= 22
    t[14:, :, :3] += 6
    draw_mask(t, ['....##....',
                  '...#..#...',
                  '..#.##.#..',
                  '.#.#..#.#.',
                  '..#.##.#..',
                  '...#..#...',
                  '....##....'], color=(160, 138, 92), origin=(4, 3))
    return done(t)


def dark_prismarine():
    """Dark sea-green plates: 8 x 8 panels with dark seams and lighter rims."""
    rng = rng_for('dark_prismarine')
    t = tiles((54, 96, 80), (30, 58, 48), rng, size=8, amp=5, hi=12, lo=-10)
    return done(t)


def oxidized_cut_copper():
    """Fully oxidised cut copper: pale verdigris panels with a few bluer spots."""
    rng = rng_for('oxidized_cut_copper')
    t = blobs((86, 160, 132), [(74, 146, 124), (104, 176, 150), (80, 150, 140)], rng,
              count=10, rmin=1, rmax=2.5)
    noise(t, rng, 4)
    for r0 in (0, 8):
        t[r0 + 7, :, :3] -= 30
        t[r0, :, :3] += 14
        for c0 in (0, 8):
            t[r0:r0 + 7, c0, :3] += 8
            t[r0:r0 + 7, c0 + 7, :3] -= 22
    return done(t)


def crimson_planks():
    """Crimson (nether) planks: purplish maroon boards."""
    return done(planks((112, 52, 76), (64, 28, 44), rng_for('crimson')))


# ---------------------------------------------------------------- end / purpur / bamboo / resin / lapis
def end_stone():
    """Pale yellow-cream stone with darker pocks."""
    rng = rng_for('end_stone')
    t = blobs((220, 222, 160), [(206, 208, 146), (230, 232, 174), (198, 200, 138)], rng,
              count=14, rmin=0.8, rmax=1.8)
    noise(t, rng, 5)
    return done(t)


def end_stone_bricks():
    """Small cream bricks with grey-yellow mortar."""
    return done(bricks((222, 226, 166), (176, 176, 126), rng_for('end_stone_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=4, hi=10, lo=-10))


def warped_planks():
    """Warped (nether) planks: teal boards."""
    return done(planks((44, 106, 98), (24, 62, 58), rng_for('warped')))


def purpur_block():
    """Lilac-purple 8 x 8 tiles with dark seams."""
    rng = rng_for('purpur_block')
    return done(tiles((170, 124, 170), (120, 84, 120), rng, size=8, amp=4, hi=14, lo=-12))


def purpur_pillar_side():
    """Purpur with vertical flutes."""
    rng = rng_for('purpur_pillar')
    t = solid((172, 128, 172))
    noise(t, rng, 4)
    for c in range(1, N, 4):
        t[:, c, :3] -= 26
        t[:, c + 1, :3] += 10
    t[0, :, :3] += 12; t[-1, :, :3] -= 24
    return done(t)


def purpur_pillar_top():
    rng = rng_for('purpur_pillar_top')
    return done(bordered((176, 132, 176), rng, edge=-30, inner_hi=12, amp=3, inset=2))


def bamboo_planks():
    """Bamboo planks: yellow vertical slats with dark seams."""
    t = planks((198, 176, 84), (138, 116, 44), rng_for('bamboo_planks'), board=4)
    return done(np.ascontiguousarray(t.transpose(1, 0, 2)))


def bamboo_mosaic():
    """Bamboo mosaic: short slats laid in alternating 8 x 8 squares (basketweave)."""
    rng = rng_for('bamboo_mosaic')
    t = solid((190, 166, 76))
    noise(t, rng, 4)
    for r0 in (0, 8):
        for c0 in (0, 8):
            vert = (r0 + c0) % 16 == 0
            for k in range(0, 8, 2):
                if vert:
                    t[r0:r0 + 8, c0 + k, :3] -= 22
                else:
                    t[r0 + k, c0:c0 + 8, :3] -= 22
            t[r0, c0:c0 + 8, :3] += 10
            t[r0 + 7, c0:c0 + 8, :3] = (112, 92, 36)
            t[r0:r0 + 8, c0 + 7, :3] = (112, 92, 36)
    return done(t)


def bamboo_block_side():
    """Bundle of green bamboo stalks with pale nodes."""
    rng = rng_for('bamboo_block')
    t = solid((104, 132, 44))
    noise(t, rng, 5)
    for c in range(0, N, 4):
        t[:, c, :3] = (62, 84, 24)
        t[:, c + 1, :3] += 14
        node = int(rng.integers(2, 14))
        t[node, c + 1:c + 4, :3] = (170, 178, 96)
    return done(t)


def bamboo_block_top():
    rng = rng_for('bamboo_block_top')
    t = solid((150, 160, 76))
    noise(t, rng, 5)
    yy, xx = np.mgrid[0:N, 0:N]
    for cy, cx in ((4, 4), (4, 11), (11, 4), (11, 11)):
        d = (yy - cy) ** 2 + (xx - cx) ** 2
        t[(d >= 5) & (d <= 9), :3] = (90, 116, 36)
    return done(t)


def moss_block():
    """Soft green moss: mottled light and dark greens."""
    rng = rng_for('moss_block')
    t = blobs((90, 116, 48), [(78, 102, 40), (106, 134, 56), (96, 124, 46)], rng,
              count=22, rmin=1, rmax=2.2)
    noise(t, rng, 6)
    return done(t)


RESIN = (204, 96, 34)


def resin_bricks():
    """Resin bricks: glossy orange bricks, darker amber mortar."""
    return done(bricks(RESIN, (132, 54, 18), rng_for('resin_bricks'),
                       row_h=4, brick_w=8, offset=4, amp=5, hi=22, lo=-14))


def chiseled_resin_bricks():
    """Resin panel carved with a ringed eye between two plain courses."""
    t = solid((198, 92, 32))
    noise(t, rng_for('chiseled_resin_bricks'), 4)
    t[0:2, :, :3] += 16; t[2, :, :3] -= 30
    t[13, :, :3] -= 30; t[14:, :, :3] += 10
    draw_mask(t, ['..####..',
                  '.#....#.',
                  '#..##..#',
                  '#..##..#',
                  '.#....#.',
                  '..####..'], color=(122, 48, 14), origin=(5, 4))
    return done(t)


def resin_block():
    """Clumped resin: orange blobs with bright glints."""
    rng = rng_for('resin_block')
    t = blobs((196, 88, 30), [(214, 108, 40), (176, 74, 24), (228, 130, 56)], rng,
              count=16, rmin=1, rmax=2.4)
    noise(t, rng, 5)
    return done(t)


def lapis_block():
    """Deep blue block with lighter blue and a few gold specks."""
    rng = rng_for('lapis_block')
    t = blobs((34, 66, 150), [(28, 54, 128), (52, 90, 176), (40, 76, 162)], rng,
              count=20, rmin=0.8, rmax=2.2)
    noise(t, rng, 5)
    for _ in range(5):
        r, c = rng.integers(0, N, 2)
        t[r, c, :3] = (214, 186, 90)
    t[0, :, :3] += 10; t[-1, :, :3] -= 18
    t[:, 0, :3] += 6; t[:, -1, :3] -= 12
    return done(t)


def quartz_bricks():
    """Off-white quartz bricks, faint grey joints."""
    return done(bricks((232, 226, 218), (196, 190, 182), rng_for('quartz_bricks'),
                       row_h=8, brick_w=16, offset=8, amp=3, hi=8, lo=-8))


def quartz_pillar_side():
    """Quartz with vertical flutes and a rim at each end."""
    rng = rng_for('quartz_pillar')
    t = solid((232, 226, 218))
    noise(t, rng, 3)
    for c in range(2, N - 1, 4):
        t[1:15, c, :3] -= 20
        t[1:15, c + 1, :3] += 6
    t[0, :, :3] += 6; t[-1, :, :3] -= 22
    return done(t)


# ---------------------------------------------------------------- warped stem, birch / cherry / warped doors
def warped_stem_side():
    """Warped stem: dark blue-teal bark with bright cyan streaks running up it."""
    rng = rng_for('warped_stem')
    t = _log_side((58, 58, 76), (36, 34, 52), 'warped_stem').astype(np.float32)
    for _ in range(7):
        c, r = rng.integers(0, N), rng.integers(0, N - 4)
        t[r:r + rng.integers(2, 5), c, :3] = (40, 150, 138)
    return done(t)


def warped_stem_top():
    return _log_top((58, 58, 76), (52, 120, 112), (40, 96, 90), 'warped_stem_top')


def birch_door(half='lower'):
    rng = rng_for('birch_door' + half)
    t = _door((214, 206, 178), (198, 178, 122), (150, 130, 86), half, rng,
              window_color=(150, 164, 158))
    if half == 'lower':
        t[7:9, 12:14, :3] = (60, 60, 64)
    return done(t)


def cherry_door(half='lower'):
    rng = rng_for('cherry_door' + half)
    t = _door((196, 140, 136), (228, 180, 174), (170, 112, 112), half, rng,
              window_color=(186, 150, 156))
    if half == 'lower':
        t[7:9, 12:14, :3] = (80, 50, 54)
    return done(t)


def warped_door(half='lower'):
    rng = rng_for('warped_door' + half)
    t = _door((30, 76, 72), (44, 106, 98), (24, 58, 56), half, rng,
              window_color=(30, 140, 130))
    if half == 'lower':
        t[7:9, 12:14, :3] = (24, 30, 34)
    return done(t)


def stripped_cherry_log_side():
    """Stripped cherry: soft rose-pink wood with faint vertical grain."""
    return _stripped_side((214, 140, 140), 'stripped_cherry_log', 14)


def stripped_cherry_log_top():
    return _log_top((204, 130, 132), (226, 162, 160), (190, 120, 122), 'stripped_cherry_log_top')


# ---------------------------------------------------------------- smooth / chiseled quartz, vine, end rod
def smooth_quartz():
    """Smooth quartz: plain creamy white with almost no grain and no border,
    so a wall of it reads as one seamless surface (as in the game)."""
    rng = rng_for('smooth_quartz')
    t = solid((236, 231, 224))
    noise(t, rng, 2)
    return done(t)


def chiseled_quartz_side():
    """Chiseled quartz: a framed face with a carved inner panel and a
    horizontal band through the middle."""
    rng = rng_for('chiseled_quartz_side')
    t = bordered((232, 226, 218), rng, edge=-24, inner_hi=8, amp=2)
    t[3, 3:13, :3] -= 22; t[12, 3:13, :3] += 8
    t[3:13, 3, :3] -= 18; t[3:13, 12, :3] += 6
    t[7, 4:12, :3] -= 16; t[8, 4:12, :3] += 6
    return done(t)


def chiseled_quartz_top():
    """Chiseled quartz top: a framed face with a carved ring."""
    rng = rng_for('chiseled_quartz_top')
    t = bordered((236, 231, 224), rng, edge=-22, inner_hi=8, amp=2, inset=1)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    d = np.sqrt((yy - 7.5) ** 2 + (xx - 7.5) ** 2)
    t[(d > 3.6) & (d < 4.6), :3] -= 22
    t[(d > 4.6) & (d < 5.4), :3] += 6
    return done(t)


def vine():
    """Vine sprite (alpha-tested): leafy green tendrils that hang down a wall,
    with gaps between them."""
    rng = rng_for('vine')
    t = _sprite()
    for c in (1, 5, 9, 13):
        c0 = c + int(rng.integers(0, 2))
        ln = int(rng.integers(10, 17))
        for r in range(ln):
            cc = c0 + (1 if (r // 3) % 2 else 0)
            _px(t, r, cc, (58, 104, 40))
            if r % 3 == 1:
                _px(t, r, cc - 1, (76, 128, 50))
                _px(t, r, cc + 1, (70, 120, 46))
                _px(t, r + 1, cc - 1, (48, 90, 34))
    for _ in range(10):
        r, c = rng.integers(0, 12), rng.integers(0, 16)
        _px(t, r, c, (84, 138, 56))
    noise(t, rng, 5)
    return done(t)


def end_rod():
    """End rod: a white glowing rod (the shape draws it thin, on a small base)."""
    rng = rng_for('end_rod')
    t = solid((244, 240, 232))
    noise(t, rng, 3)
    t[:, 0, :3] -= 30; t[:, -1, :3] -= 30
    return done(t)


# ---------------------------------------------------------------- warped wart, stripped warped stem, warped trapdoor, chiseled blackstone
def warped_wart_block():
    """Warped wart block: bright teal-cyan with darker and paler knots."""
    rng = rng_for('warped_wart_block')
    t = blobs((22, 120, 118), [(14, 92, 92), (40, 150, 142), (18, 106, 104)], rng,
              count=16, rmin=1, rmax=2.4)
    noise(t, rng, 7)
    return done(t)


def stripped_warped_stem_side():
    """Stripped warped stem: smooth teal wood with faint vertical grain."""
    return _stripped_side((52, 128, 118), 'stripped_warped_stem', 14)


def stripped_warped_stem_top():
    return _log_top((48, 120, 112), (62, 140, 128), (40, 104, 98), 'stripped_warped_stem_top')


def warped_trapdoor():
    return trapdoor((44, 106, 98), (24, 62, 58), 'warped_trapdoor')


def chiseled_polished_blackstone():
    """Polished blackstone with a carved, lighter diamond motif in the middle."""
    rng = rng_for('chiseled_polished_blackstone')
    t = bordered((56, 50, 58), rng, edge=-18, inner_hi=12)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.abs(yy - 7.5) + np.abs(xx - 7.5)
    t[(d > 3.5) & (d < 5.0), :3] += 22
    t[d < 2.0, :3] -= 12
    return done(calibrate(t, 'polished_blackstone'))


def target_face():
    """Target block (archery): concentric red and white rings on a pale straw ground, a red bullseye."""
    rng = rng_for('target_face')
    t = solid((226, 214, 190))
    yy, xx = np.mgrid[0:N, 0:N]
    r = np.hypot(xx - 7.5, yy - 7.5)
    red, white = (186, 40, 40), (238, 232, 222)
    for lo, hi, c in ((0, 1.9, red), (1.9, 3.6, white), (3.6, 5.3, red), (5.3, 7.0, white), (7.0, 8.0, red)):
        m = (r >= lo) & (r < hi)
        t[m, :3] = c
    noise(t, rng, 8)
    return done(t)


def target_top():
    """Target block top: straw with a faint ring."""
    rng = rng_for('target_top')
    t = solid((220, 190, 120))
    noise(t, rng, 12)
    yy, xx = np.mgrid[0:N, 0:N]
    r = np.hypot(xx - 7.5, yy - 7.5)
    t[(r >= 5.0) & (r < 6.4), :3] = (186, 40, 40)
    t[r < 1.6, :3] = (186, 40, 40)
    return done(t)
