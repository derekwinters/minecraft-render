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


def _grate_holes(t):
    """Cut a copper-grate lattice into t: 1 px bars, 3x3 see-through holes."""
    t[..., 3] = 255
    for r in range(1, N, 4):
        for c in range(1, N, 4):
            t[r:r + 3, c:c + 3, 3] = 0
            t[r - 1, c:c + 3, :3] += 16               # lit top edge of each bar
            if r + 3 < N:
                t[r + 3, c:c + 3, :3] -= 22           # shadowed bar under each hole
    return t


def copper_grate():
    rng = rng_for('copper_grate')
    t = solid((196, 112, 78))
    noise(t, rng, 6)
    _grate_holes(t)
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


# ---------------------------------------------------------------- aged copper
# Copper oxidation stages: fresh (orange), weathered (orange with green
# patches), oxidized (blue-green). The patina is drawn as blotches over the
# base colour, so every aged copper block shares the same look.
COPPER_STAGES = {
    'weathered': ((112, 150, 108), [(150, 112, 78), (92, 160, 128), (128, 132, 96)]),
    'oxidized': ((82, 160, 136), [(66, 140, 118), (104, 182, 156), (76, 150, 124)]),
}


def _patina(stage, rng):
    base, spots = COPPER_STAGES[stage]
    t = blobs(base, spots, rng, count=12, rmin=0.8, rmax=2.2)
    noise(t, rng, 5)
    return t


def _aged_copper_grate(stage):
    rng = rng_for(stage + '_copper_grate')
    t = _patina(stage, rng)
    _grate_holes(t)
    return done(t)


def weathered_copper_grate():
    return _aged_copper_grate('weathered')


def oxidized_copper_grate():
    return _aged_copper_grate('oxidized')


def _aged_copper_door(stage, half):
    """Copper door: heavy frame, riveted panel, a 2x2 window grid on top."""
    rng = rng_for(stage + '_copper_door' + half)
    t = _patina(stage, rng)
    frame = np.array(COPPER_STAGES[stage][0], np.float32) - 34
    t[:, 0:2, :3] = frame; t[:, 14:16, :3] = frame
    if half == 'upper':
        t[0:2, :, :3] = frame
        for r0 in (3, 8):
            for c0 in (3, 9):
                t[r0:r0 + 4, c0:c0 + 4, :3] = (34, 40, 40)       # dark glazing
                t[r0, c0:c0 + 4, :3] += 22
        t[13, 2:14, :3] = frame
    else:
        t[14:16, :, :3] = frame
        t[2, 2:14, :3] = frame
        t[7, 2:14, :3] = frame
        for (r, c) in ((4, 4), (4, 11), (10, 4), (10, 11)):
            t[r, c, :3] = frame - 10                              # rivets
            t[r - 1, c, :3] += 30
        t[8:10, 12:14, :3] = (40, 44, 44)                         # handle
    return done(t)


def weathered_copper_door(half='lower'):
    return _aged_copper_door('weathered', half)


def oxidized_copper_door(half='lower'):
    return _aged_copper_door('oxidized', half)


def _rod(base):
    t = solid(base)
    t[:, 0:5, :3] += 24                         # lit edge
    t[:, 11:16, :3] -= 26
    t[::4, :, :3] += 10                         # faint segment rings
    return t


def lightning_rod():
    return done(_rod((214, 122, 80)))


def weathered_lightning_rod():
    return done(_rod(COPPER_STAGES['weathered'][0]))


def oxidized_lightning_rod():
    return done(_rod(COPPER_STAGES['oxidized'][0]))


# ---------------------------------------------------------------- obsidian
OBS = (22, 16, 34)


def obsidian():
    """Near-black glassy block with faint violet sheen and conchoidal streaks."""
    rng = rng_for('obsidian')
    t = blobs(OBS, [(30, 22, 48), (16, 12, 26), (40, 30, 62)], rng, count=14, rmin=1, rmax=2.6)
    noise(t, rng, 3)
    for _ in range(5):                       # short bright glassy glints
        r, c = rng.integers(1, 15, 2)
        t[r, c:c + 2, :3] = (78, 62, 110)
    return done(t)


def crying_obsidian():
    """Obsidian with glowing violet tears running down."""
    rng = rng_for('crying_obsidian')
    t = obsidian().astype(np.float32)
    for c in (2, 6, 11, 13):
        r0 = int(rng.integers(0, 6))
        n = int(rng.integers(4, 10))
        t[r0:r0 + n, c, :3] = (150, 60, 230)
        t[r0 + n - 1:r0 + n + 1, c, :3] = (210, 140, 255)       # drop at the end
    for _ in range(4):
        r, c = rng.integers(1, 15, 2)
        t[r, c, :3] = (176, 90, 240)
    return done(t)


# ---------------------------------------------------------------- gem blocks
def emerald_block():
    """Bright green, bevelled border, inset faceted lozenges."""
    rng = rng_for('emerald_block')
    t = bordered((52, 196, 98), rng, edge=-56, inner_hi=30, amp=4)
    for r0, c0 in ((3, 3), (3, 9), (9, 3), (9, 9)):
        t[r0:r0 + 4, c0:c0 + 4, :3] = (30, 150, 70)
        t[r0, c0:c0 + 4, :3] = (150, 250, 176)
        t[r0:r0 + 4, c0, :3] = (110, 236, 146)
        t[r0 + 3, c0:c0 + 4, :3] = (18, 110, 52)
        t[r0 + 1, c0 + 1, :3] = (220, 255, 230)                 # glint
    return done(t)


def lapis_block():
    """Deep blue with lighter flecks and a bevelled border."""
    rng = rng_for('lapis_block')
    t = blobs((32, 64, 168), [(44, 84, 196), (24, 48, 132), (56, 96, 210)], rng, count=14,
              rmin=1, rmax=2.4)
    noise(t, rng, 5)
    for _ in range(7):
        r, c = rng.integers(2, 14, 2)
        t[r, c, :3] = (200, 190, 120)            # pale gold flecks
    t[0, :, :3] -= 30; t[-1, :, :3] -= 34; t[:, 0, :3] -= 26; t[:, -1, :3] -= 30
    t[1, 1:15, :3] += 24; t[1:15, 1, :3] += 14
    return done(t)


def cracked_deepslate_tiles():
    rng = rng_for('cracked_deepslate_tiles')
    t = tiles((58, 58, 64), (32, 32, 37), rng)
    crack(t, rng, (18, 18, 22), n=4)
    shade_rect(t, 4, 8, 7, 11, -10)          # one sunken broken tile
    return done(t)
