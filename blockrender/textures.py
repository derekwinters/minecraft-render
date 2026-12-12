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

import numpy as np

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


def shade_rect(t, r0, c0, r1, c1, delta):
    """Brighten (delta>0) or darken a rect (inclusive rows/cols)."""
    t[r0:r1 + 1, c0:c1 + 1, :3] += delta


# ---------------------------------------------------------------- patterns
def bricks(base, mortar, rng, row_h=4, brick_w=8, offset=4, amp=6, hi=16, lo=-10,
           first_offset=0):
    """Running-bond bricks. Each row is row_h px: (row_h-1) brick + 1 mortar."""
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
            tone = rng.uniform(-7, 7)
            t[r0:r0 + row_h - 1, a:b + 1, :3] += tone
            t[r0, a:b + 1, :3] += hi
            t[r0 + row_h - 2, a:b + 1, :3] += lo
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
    return done(bricks(DS, DS_MORTAR, rng_for('deepslate_bricks')))


def cracked_deepslate_bricks():
    rng = rng_for('cracked')
    t = bricks((72, 72, 78), DS_MORTAR, rng)
    crack(t, rng, (30, 30, 35), n=3)
    return done(t)


def deepslate_tiles():
    return done(tiles((62, 62, 68), (32, 32, 37), rng_for('deepslate_tiles')))


def polished_deepslate():
    return done(bordered((92, 92, 98), rng_for('polished_deepslate')))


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
    return done(t)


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
    return done(t)


# ---------------------------------------------------------------- tuff
TUFF = (112, 114, 104)


def tuff_bricks():
    rng = rng_for('tuff_bricks')
    t = bricks((118, 121, 110), (66, 68, 62), rng, row_h=4, brick_w=8, offset=4,
               amp=5, hi=14, lo=-10, first_offset=2)
    return done(t)


def polished_tuff():
    return done(bordered((122, 125, 115), rng_for('polished_tuff'), edge=-24))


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
    return done(t)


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


# ---------------------------------------------------------------- gold
def gold_block():
    rng = rng_for('gold_block')
    t = bordered((246, 200, 58), rng, edge=-40, inner_hi=22, amp=4)
    for _ in range(5):
        r, c = rng.integers(2, 13, 2)
        t[r, c:c + 3, :3] += 22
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


def stone_bricks():
    return done(bricks((128, 128, 128), (82, 82, 84), rng_for('stone_bricks'),
                       row_h=8, brick_w=16, offset=8, amp=6, hi=14, lo=-12))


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
    return done(t)


def blackstone_top():
    rng = rng_for('blackstone_top')
    t = blobs(BS, [(40, 35, 42), (58, 51, 60)], rng, count=10, rmin=1.5, rmax=3)
    noise(t, rng, 5)
    return done(t)


def polished_blackstone():
    return done(bordered((56, 50, 58), rng_for('polished_blackstone'), edge=-18, inner_hi=12))


def polished_blackstone_bricks():
    return done(bricks((54, 48, 56), BS_MORTAR, rng_for('pbs_bricks'), row_h=4, brick_w=8,
                       offset=4, amp=4, hi=14, lo=-8, first_offset=4))


def cracked_polished_blackstone_bricks():
    rng = rng_for('cracked_pbs')
    t = bricks((50, 44, 52), BS_MORTAR, rng, row_h=4, brick_w=8, offset=4, amp=4, hi=12,
               lo=-8, first_offset=4)
    crack(t, rng, (18, 15, 20), n=3)
    return done(t)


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
    return done(_flecked_polished((214, 214, 216), [(150, 150, 154), (176, 176, 180),
                                                     (120, 120, 126)], 'polished_diorite',
                                  edge=-34))


def polished_granite():
    """Warm pinkish-tan with darker red-brown and pale flecks."""
    return done(_flecked_polished((176, 120, 98), [(140, 88, 70), (204, 152, 128),
                                                   (120, 74, 60)], 'polished_granite',
                                  edge=-30))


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
    return done(t)


def deepslate_top():
    """Natural deepslate top: concentric-ish blotches."""
    rng = rng_for('deepslate_top')
    t = blobs((78, 78, 84), [(66, 66, 72), (92, 92, 98), (58, 58, 64)], rng, count=12,
              rmin=1.2, rmax=2.8)
    noise(t, rng, 5)
    return done(t)


# ---------------------------------------------------------------- overworld basics
def oak_planks():
    return done(planks((166, 132, 80), (96, 72, 40), rng_for('oak')))


def _log_side(base, dark, name):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 6)
    for c in range(0, N, 3):
        t[:, c, :3] = dark
        t[:, c, :3] += rng.uniform(-6, 6)
    for _ in range(5):
        r, c = rng.integers(0, N - 3), rng.integers(0, N)
        t[r:r + 3, c, :3] -= 14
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
    return done(t)


def stone():
    rng = rng_for('stone')
    t = solid((126, 126, 126))
    noise(t, rng, 10)
    for _ in range(6):
        r, c = rng.integers(0, N, 2)
        t[r, c:c + rng.integers(2, 5), :3] -= 16
    return done(t)


def water():
    rng = rng_for('water')
    t = solid((58, 104, 176))
    noise(t, rng, 6)
    for _ in range(7):   # light ripple streaks
        r, c = rng.integers(0, N), rng.integers(0, N - 5)
        t[r, c:c + rng.integers(3, 6), :3] += 30
    return done(t)


def _leaves(base, colors, name):
    rng = rng_for(name)
    t = blobs(base, colors, rng, count=26, rmin=0.8, rmax=1.8)
    noise(t, rng, 10)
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
    return done(t)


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
    """Crop sprite (alpha-tested): golden stalks with heads."""
    rng = rng_for('wheat')
    t = np.zeros((N, N, 4), np.float32)
    for c in range(1, N, 3):
        top = rng.integers(1, 5)
        t[top:, c, :3] = (150, 160, 60)
        t[top:, c, 3] = 255
        t[top:top + 5, c - 1:c + 2, :3] = (214, 180, 76)
        t[top:top + 5, max(c - 1, 0):c + 2, 3] = 255
    noise(t, rng, 8)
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


def red_terracotta():
    rng = rng_for('red_terracotta')
    t = solid((176, 64, 48))
    noise(t, rng, 6)
    return done(t)


# ---------------------------------------------------------------- stone-brick variants / andesite / calcite
def cracked_stone_bricks():
    rng = rng_for('cracked_stone_bricks')
    t = bricks((124, 124, 124), (82, 82, 84), rng_for('stone_bricks'),
               row_h=8, brick_w=16, offset=8, amp=6, hi=14, lo=-12)
    crack(t, rng, (70, 70, 72), n=3)
    return done(t)


def mossy_stone_bricks():
    rng = rng_for('mossy_stone_bricks')
    t = bricks((128, 128, 128), (82, 82, 84), rng_for('stone_bricks'),
               row_h=8, brick_w=16, offset=8, amp=6, hi=14, lo=-12)
    yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(7):                      # moss patches, heavier toward the bottom
        cy, cx = rng.uniform(4, N), rng.uniform(0, N)
        r = rng.uniform(1.5, 3.2)
        m = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
        t[m, :3] = np.array([(88, 112, 58), (104, 128, 66), (76, 98, 50)][rng.integers(3)])
    noise(t, rng, 4)
    return done(t)


def andesite():
    """Natural andesite: mid grey with lighter and darker speckle."""
    rng = rng_for('andesite')
    t = blobs((134, 134, 136), [(150, 150, 152), (114, 114, 116), (124, 124, 126),
                                (160, 160, 160)], rng, count=16, rmin=0.8, rmax=1.8)
    noise(t, rng, 6)
    return done(t)


def polished_andesite():
    """Smooth mid grey with a darker bevelled border and faint flecks."""
    return done(_flecked_polished((140, 143, 142), [(118, 120, 120), (156, 158, 158),
                                                     (126, 128, 128)], 'polished_andesite',
                                  edge=-30, count=18))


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
    return done(t)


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
    return done(t)


def smooth_stone():
    """Smooth stone: flat light grey with a darker edge band."""
    rng = rng_for('smooth_stone')
    t = solid((158, 158, 158))
    noise(t, rng, 3)
    t[0, :, :3] -= 30; t[-1, :, :3] -= 30
    t[:, 0, :3] -= 30; t[:, -1, :3] -= 30
    return done(t)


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


# ---------------------------------------------------------------- diorite / amethyst / purple glass
def diorite():
    """Natural diorite: off-white with dark grey speckle (no border)."""
    rng = rng_for('diorite')
    t = blobs((206, 206, 208), [(150, 150, 154), (176, 176, 180), (226, 226, 228),
                                (128, 128, 132)], rng, count=22, rmin=0.6, rmax=1.4)
    noise(t, rng, 5)
    return done(t)


def amethyst_block():
    """Faceted purple crystal: diagonal facets in light and dark violet."""
    rng = rng_for('amethyst_block')
    t = solid((140, 96, 196))
    yy, xx = np.mgrid[0:N, 0:N]
    facet = ((xx + yy) // 4 + (xx - yy) // 5) % 3
    t[..., :3] += np.where(facet[..., None] == 0, 22, np.where(facet[..., None] == 1, -4, -20))
    noise(t, rng, 6)
    for _ in range(7):
        r, c = rng.integers(0, N, 2)
        t[r, c, :3] = (214, 186, 246)
    t[0, :, :3] -= 18; t[:, 0, :3] -= 12
    return done(t)


def amethyst_cluster():
    """Crystal spikes on a clear background (cross sprite)."""
    t = np.zeros((N, N, 4), np.float32)
    for c0, h, w in ((3, 9, 2), (7, 13, 3), (11, 8, 2), (5, 6, 1), (13, 5, 1)):
        for r in range(N - h, N):
            k = max(1, round(w * (r - (N - h) + 2) / (h + 2)))
            for c in range(c0 - k // 2, c0 - k // 2 + k):
                if 0 <= c < N:
                    t[r, c, :3] = (176, 130, 230) if c == c0 - k // 2 else (128, 82, 186)
                    t[r, c, 3] = 255
        t[N - h, c0, :3] = (232, 210, 252)
    return done(t)


def purple_glass():
    """Purple stained glass: tinted translucent field with a bright frame."""
    t = solid((150, 70, 200), alpha=120)
    t[0, :, 3] = t[-1, :, 3] = 230
    t[:, 0, 3] = t[:, -1, 3] = 230
    t[0, :, :3] = t[-1, :, :3] = (196, 140, 236)
    t[:, 0, :3] = t[:, -1, :3] = (196, 140, 236)
    for i in range(4):
        t[3 + i, 9 - i, 3] = 200; t[3 + i, 9 - i, :3] = (232, 206, 255)
        t[9 + i, 12 - i, 3] = 180; t[9 + i, 12 - i, :3] = (232, 206, 255)
    return done(t)


# ---------------------------------------------------------------- enchanting furniture
def bookshelf_side():
    """Two shelves of coloured book spines in an oak frame."""
    rng = rng_for('bookshelf_side')
    t = solid((162, 130, 78))
    noise(t, rng, 5)
    t[0, :, :3] = t[-1, :, :3] = (110, 82, 46)
    t[7:9, :, :3] = (126, 96, 56)
    cols = [(150, 46, 40), (52, 80, 140), (60, 120, 64), (170, 140, 70), (110, 60, 120),
            (90, 64, 44)]
    for r0, r1 in ((1, 6), (9, 14)):
        c = 1
        while c < 15:
            w = int(rng.integers(1, 3))
            col = np.array(cols[rng.integers(len(cols))], np.float32)
            top = r0 + int(rng.integers(0, 2))
            t[top:r1 + 1, c:min(c + w, 15), :3] = col + rng.uniform(-10, 10)
            t[top, c:min(c + w, 15), :3] += 30
            c += w + (1 if rng.random() < 0.25 else 0)
    t[:, 0, :3] = t[:, -1, :3] = (110, 82, 46)
    return done(t)


def enchanting_table_top():
    """Red cloth top with dark corners and a pale centre diamond."""
    rng = rng_for('enchanting_table_top')
    t = solid((150, 30, 36))
    noise(t, rng, 6)
    t[0, :, :3] = t[-1, :, :3] = t[:, 0, :3] = t[:, -1, :3] = (30, 22, 40)
    for r, c in ((1, 1), (1, 13), (13, 1), (13, 13)):
        t[r:r + 2, c:c + 2, :3] = (40, 30, 52)
    yy, xx = np.mgrid[0:N, 0:N]
    t[(abs(yy - 7.5) + abs(xx - 7.5)) <= 3, :3] = (110, 220, 210)
    t[(abs(yy - 7.5) + abs(xx - 7.5)) <= 1.5, :3] = (220, 250, 245)
    return done(t)


def enchanting_table_side():
    """Obsidian base with a red cloth band along the top."""
    rng = rng_for('enchanting_table_side')
    t = solid((30, 22, 42))
    noise(t, rng, 6)
    for _ in range(10):
        r, c = rng.integers(6, 16), rng.integers(0, 16)
        t[r, c, :3] = (84, 56, 120)
    t[4:8, :, :3] = (150, 30, 36)
    t[4, :, :3] += 24
    t[7, :, :3] -= 30
    return done(t)


def book():
    """Closed book: red-brown cover with pale page edge."""
    t = solid((120, 46, 30))
    t[6:10, :, :3] = (236, 226, 196)
    t[:, 0:2, :3] = (90, 32, 22)
    return done(t)


def ladder():
    """Two rails and four rungs on a clear background."""
    t = np.zeros((N, N, 4), np.float32)
    for c in (2, 3, 12, 13):
        t[:, c, :3] = (130, 98, 54) if c in (2, 12) else (104, 76, 40)
        t[:, c, 3] = 255
    for r in (1, 5, 9, 13):
        t[r:r + 2, 4:12, :3] = (150, 116, 66)
        t[r + 1, 4:12, :3] = (112, 84, 46)
        t[r:r + 2, 4:12, 3] = 255
    return done(t)


def bell_body():
    """Polished gold bell metal with a darker band."""
    rng = rng_for('bell_body')
    t = solid((224, 182, 64))
    noise(t, rng, 5)
    t[:, 2:4, :3] += 24
    t[11:13, :, :3] -= 40
    return done(t)


def chest_side():
    """Oak chest side: planks with a dark lid seam."""
    rng = rng_for('chest_side')
    t = solid((160, 112, 52))
    noise(t, rng, 6)
    for r in (4, 9, 14):
        t[r, :, :3] -= 22
    t[0, :, :3] = t[-1, :, :3] = t[:, 0, :3] = t[:, -1, :3] = (84, 56, 28)
    t[5:7, :, :3] = (70, 48, 26)
    return done(t)


def chest_front():
    """Chest side with an iron latch on the lid seam."""
    t = chest_side().astype(np.float32)
    t[4:9, 6:10, :3] = (170, 170, 176)
    t[4, 6:10, :3] = (210, 210, 214)
    t[8, 6:10, :3] = (96, 96, 102)
    return done(t)


# ---------------------------------------------------------------- workshop / alchemy / study
def _metal(base, name, amp=5):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, amp)
    t[0, :, :3] += 18; t[:, 0, :3] += 10
    t[-1, :, :3] -= 22; t[:, -1, :3] -= 14
    return t


def anvil():
    """Dark forged iron with a few lighter hammer marks."""
    rng = rng_for('anvil')
    t = _metal((70, 70, 76), 'anvil')
    for _ in range(6):
        r, c = rng.integers(1, 15, 2)
        t[r, c:c + 2, :3] += 22
    return done(t)


def anvil_top():
    """Anvil face: polished iron strip with a darker border."""
    t = _metal((104, 104, 112), 'anvil_top', amp=4)
    t[2:14, 3:13, :3] += 16
    t[2:14, 7:9, :3] -= 10
    return done(t)


def grindstone_wheel():
    """Grindstone wheel face: pale round stone with a dark hub."""
    rng = rng_for('grindstone_wheel')
    t = solid((150, 148, 144))
    noise(t, rng, 7)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(yy - 7.5, xx - 7.5)
    t[d > 7.0, :3] -= 26
    t[(d > 5.2) & (d < 6.2), :3] -= 12
    t[d < 2.0, :3] = (82, 62, 40)
    return done(t)


def grindstone_edge():
    rng = rng_for('grindstone_edge')
    t = solid((140, 138, 134))
    noise(t, rng, 6)
    t[::3, :, :3] -= 12
    return done(t)


def smithing_table_top():
    """Dark planks with two iron plates and a black anvil strip."""
    t = planks((66, 48, 36), (40, 28, 20), rng_for('smithing_top'))
    t[2:7, 2:14, :3] = (70, 70, 78); t[2, 2:14, :3] += 24
    t[9:14, 2:14, :3] = (52, 52, 60); t[9, 2:14, :3] += 20
    return done(t)


def smithing_table_side():
    """Dark wood with an iron band across the top and a hammer outline."""
    t = planks((84, 58, 40), (48, 32, 22), rng_for('smithing_side'))
    t[0:3, :, :3] = (62, 62, 70); t[0, :, :3] += 24
    draw_mask(t, ['.####.', '.####.', '..##..', '..##..', '..##..', '..##..'],
              color=(150, 150, 158), origin=(6, 5))
    return done(t)


def armor_iron():
    """Iron armour plate: light grey with darker plate seams."""
    t = _metal((178, 180, 186), 'armor_iron', amp=6)
    t[5, :, :3] -= 34; t[10, :, :3] -= 34
    t[:, 7:9, :3] -= 16
    return done(t)


def armor_gold():
    t = _metal((222, 182, 60), 'armor_gold', amp=6)
    t[5, :, :3] -= 40; t[10, :, :3] -= 40
    return done(t)


def armor_chain():
    """Chainmail: dark grey with a ring pattern."""
    t = _metal((110, 112, 120), 'armor_chain', amp=4)
    t[::2, ::2, :3] += 30
    t[1::2, 1::2, :3] -= 18
    return done(t)


def item_frame():
    """Item frame: oak border around a brown leather backing."""
    rng = rng_for('item_frame')
    t = solid((122, 84, 52))
    noise(t, rng, 6)
    t[0:2, :, :3] = (150, 112, 66); t[-2:, :, :3] = (150, 112, 66)
    t[:, 0:2, :3] = (150, 112, 66); t[:, -2:, :3] = (150, 112, 66)
    t[0, :, :3] += 20; t[:, 0, :3] += 12
    return done(t)


def _item(rows, colors):
    t = np.zeros((N, N, 4), np.float32)
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch in colors:
                t[r, c, :3] = colors[ch]
                t[r, c, 3] = 255
    return done(t)


_BLADE = {'#': (214, 216, 224), 'o': (150, 152, 162), 'h': (110, 78, 44), 'g': (70, 52, 30)}


def item_sword():
    return _item(['', '            ##', '           #o#', '          #o#', '         #o#',
                  '        #o#', '       #o#', '  g   #o#', '   g #o#', '    gh#',
                  '    hgg', '   hh  g', '  hh', ' gg'], _BLADE)


def item_axe():
    return _item(['', '      ###', '     ##oo#', '     #oohh', '      ##hh',
                  '        hh', '       hh', '      hh', '     hh', '    hh', '   hh',
                  '  hh', ' gg'], _BLADE)


def item_bow():
    return _item(['', '        hhh', '      hh  s', '     h   s', '    h   s',
                  '   h   s', '   h  s', '  h  s', '  h s', '  hs', ' hs', ' s'],
                 {'h': (122, 86, 46), 's': (226, 226, 216)})


def item_shield():
    t = solid((0, 0, 0), alpha=0)
    t[2:13, 3:13, :3] = (124, 90, 52); t[2:13, 3:13, 3] = 255
    t[13:15, 5:11, :3] = (124, 90, 52); t[13:15, 5:11, 3] = 255
    t[2:15, 7:9, :3] = (150, 152, 160)
    t[2, 3:13, :3] = (150, 152, 160)
    return done(t)


def blaze_rod():
    t = solid((236, 176, 40))
    t[:, ::3, :3] = (250, 216, 96)
    t[::4, :, :3] -= 30
    return done(t)


def brewing_base():
    rng = rng_for('brewing_base')
    t = solid((96, 94, 92))
    noise(t, rng, 10)
    t[0, :, :3] += 20
    return done(t)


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


def potion_purple():
    return _potion((150, 70, 200), 'potion_purple')


def cauldron():
    """Cauldron iron: dark grey with rivet highlights."""
    rng = rng_for('cauldron')
    t = _metal((62, 62, 68), 'cauldron', amp=5)
    for r, c in ((3, 3), (3, 12), (12, 3), (12, 12)):
        t[r, c, :3] = (120, 120, 128)
    t[7, 1:15, :3] -= 12
    noise(t, rng, 3)
    return done(t)


def soul_sand():
    """Soul sand: dark brown grains with faint pale face marks."""
    rng = rng_for('soul_sand')
    t = blobs((84, 64, 50), [(70, 52, 40), (100, 78, 62), (60, 44, 34)], rng, count=24,
              rmin=0.6, rmax=1.5)
    noise(t, rng, 6)
    for r, c in ((4, 3), (10, 9)):
        t[r, c, :3] = t[r, c + 2, :3] = (128, 104, 84)
        t[r + 2, c:c + 3, :3] = (52, 38, 30)
    return done(t)


def nether_wart():
    """Crop sprite: dark red stalks with round red caps."""
    rng = rng_for('nether_wart')
    t = np.zeros((N, N, 4), np.float32)
    for c0, top in ((3, 5), (8, 3), (12, 6)):
        t[top + 2:, c0, :3] = (120, 24, 30); t[top + 2:, c0, 3] = 255
        for dr in range(3):
            for dc in range(-1, 2):
                r, c = top + dr, c0 + dc
                if 0 <= c < N:
                    t[r, c, :3] = (176, 36, 44) if dr else (214, 70, 70)
                    t[r, c, 3] = 255
    noise(t, rng, 6)
    return done(t)


def cartography_table_top():
    """Cartography table: a pale map with a dark route on a wood frame."""
    t = planks((108, 78, 50), (70, 50, 32), rng_for('carto_top'))
    t[2:14, 2:14, :3] = (226, 214, 176)
    t[4:7, 3:8, :3] = (120, 170, 110)
    t[9:12, 8:13, :3] = (110, 150, 196)
    for i in range(3, 13):
        t[13 - i // 1 if i < 12 else 3, i, :3] = (120, 60, 40)
    return done(t)


def cartography_table_side():
    """Dark wood with a paper sheet hanging over the edge."""
    t = planks((84, 60, 40), (50, 34, 24), rng_for('carto_side'))
    t[0:5, 3:13, :3] = (226, 214, 176)
    t[4, 3:13, :3] -= 30
    return done(t)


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


# ---------------------------------------------------------------- bedroom
def _blanket(name, base=(168, 48, 52)):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 6)
    for r in range(0, N, 4):
        t[r, :, :3] += 7
    return t


def bed_blanket():
    """Red wool blanket (also used for the bed's sides)."""
    t = _blanket('bed_blanket')
    t[-2:, :, :3] -= 22                      # darker hem at the bottom of the sides
    return done(t)


def _bed_top(head):
    """Blanket top; head in '+z','-z','+x','-x' = side with the white pillow."""
    t = _blanket('bed_top')
    t[:, 0, :3] -= 18; t[:, -1, :3] -= 18    # border seams
    t[0, :, :3] -= 18; t[-1, :, :3] -= 18
    if head:                                 # pillow: rows 0-5 (the +z side) before rotation
        t[1:6, 2:14, :3] = (232, 230, 224)
        t[1, 2:14, :3] += 10
        t[5, 2:14, :3] -= 24
        t[1:6, 2, :3] -= 14; t[1:6, 13, :3] -= 14
        k = {'+z': 0, '+x': 3, '-z': 2, '-x': 1}[head]   # quarter turns (counter-clockwise)
        # +z: rows 0-5 as drawn; -z flips to the bottom; +x: columns 10-15; -x: columns 0-5
        t = np.rot90(t, k, axes=(0, 1)).copy()
    return done(t)


def bed_top_foot():
    return _bed_top(None)


def bed_top_head_pz():
    return _bed_top('+z')


def bed_top_head_nz():
    return _bed_top('-z')


def bed_top_head_px():
    return _bed_top('+x')


def bed_top_head_nx():
    return _bed_top('-x')


def _carpet(name, base):
    rng = rng_for(name)
    t = solid(base)
    noise(t, rng, 5)
    t[0, :, :3] += 10; t[:, 0, :3] += 6
    return done(t)


def red_carpet():
    return _carpet('red_carpet', (158, 40, 44))


def blue_carpet():
    return _carpet('blue_carpet', (52, 70, 150))


def crafting_table_top():
    """Planks with a 3 x 3 crafting grid."""
    t = planks((150, 112, 66), (84, 58, 32), rng_for('crafting_top'))
    t[3:13, 3:13, :3] = (96, 68, 38)
    for i in (3, 6, 9, 12):
        t[i, 3:13, :3] = (52, 36, 20)
        t[3:13, i, :3] = (52, 36, 20)
    t[4:6, 4:6, :3] = (190, 150, 90)
    return done(t)


def crafting_table_side():
    """Planks with a saw and hammer silhouette."""
    t = planks((140, 104, 60), (80, 54, 30), rng_for('crafting_side'))
    t[0:2, :, :3] = (96, 64, 36)
    draw_mask(t, ['#####.', '.#....', '.#....', '.#....'], color=(190, 190, 196), origin=(5, 2))
    draw_mask(t, ['.####.', '.####.', '..##..', '..##..', '..##..'], color=(60, 60, 66),
              origin=(5, 9))
    return done(t)
