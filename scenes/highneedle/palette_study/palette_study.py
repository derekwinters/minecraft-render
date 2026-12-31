"""Highneedle palette study: one small elvish house in three material mixes.

The house is a STAND-IN (a separate design thread is working out the real
highneedle buildings): a slender octagonal tower with a tall needle spire, a
front balcony and a lower gabled annex beside it. Its shape is identical in
every mix; only the role palette (../palettes.py) changes, so the mixes can
be compared side by side.

    python -m blockrender scenes/highneedle/palette_study/palette_study.py

Writes, for each mix (verdigris, blossom, warped):
    out/highneedle_palette_<mix>_iso.png     from the front-left, every role labelled
    out/highneedle_palette_<mix>_front.png   front elevation with block rulers
and out/highneedle_palette_compare.png, the three iso views side by side.

Every dimension is an ESTIMATE (a proposal for a small, pretty stand-in);
the user's brief only fixed the size, roughly 7 to 11 blocks wide (USER).
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import palettes as PAL                                   # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402
from blockrender.world import chamfered, ring           # noqa: E402

# ---------------------------------------------------------------- tower (ESTIMATE)
TOWER_W = 7             # ESTIMATE: tower width and depth, x 0..6, z 0..6 (USER: 7-11 wide overall)
TOWER_CUT = 1           # ESTIMATE: corners cut by one block, filled with a 3-log corner column
PLINTH_H = 2            # ESTIMATE: plinth rows y 0..1, so the ground floor top is y 2
PLINTH_OUT = 1          # ESTIMATE: plinth reaches one block past the walls
WALL_TOP = 13           # ESTIMATE: tower walls y 2..13 (12 rows)
BAND_Y = 8              # ESTIMATE: belt course and upper floor
LOW_WIN = (3, 6)        # ESTIMATE: ground floor windows, glass rows y 3..6 (head on y 7)
HIGH_WIN = (9, 11)      # ESTIMATE: upper windows y 9..11 (head on y 12)
# Spire tiers, bottom up: (width, corner cut, rows); the top row of each tier
# is stairs, the rest full roof blocks. ESTIMATE: about twice as tall as wide.
SPIRE_TIERS = [(7, 0, 1), (5, 1, 3), (3, 0, 4), (1, 0, 5)]
SPIRE_EAVE = 7          # ESTIMATE: no extra eave ring (a 9-wide one read as a flat hat brim); >7 adds one
# Square eave and first tier: stair rings on a cut octagon leave diagonal steps
# that read as teeth; square rings form proper outer corners.

# ---------------------------------------------------------------- balcony (ESTIMATE)
BALC_X = (1, 5)         # ESTIMATE: balcony spans the whole tower front
BALC_DEPTH = 2          # ESTIMATE: deck z -2..-1 on y = BAND_Y

# ---------------------------------------------------------------- annex (ESTIMATE)
ANNEX_X = (7, 11)       # ESTIMATE: 5 wide, right of the tower: 12 wide overall
ANNEX_Z = (1, 6)        # ESTIMATE: set back one block from the tower front
ANNEX_TOP = 5           # ESTIMATE: annex walls y 2..5
ANNEX_RISE = 2          # ESTIMATE: steep gable, 2 up for every 1 across
ANNEX_EAVE_BACK = 1     # ESTIMATE: roof overhangs the back wall by one; flush at the front so the gable shows
DOOR_X = 9              # ESTIMATE: annex door, centred

OUT = 'out'
TILE_DIR = f'{OUT}/_highneedle_palette_study'
VIEW = 'front-right'    # shows the tower front, the annex gable and its side
SKY = Style(sky=0.6)    # dark window interiors (sky light, docs/tools/blockrender.md)

# comparison sheet layout
TILE_W = 760            # px per tile
TITLE_H = 104           # tile caption band
GAP = 28
MARGIN = 40
HEADER = 'Highneedle: three material mixes on the same small house'
SUB = 'Stand-in building; identical shape in every mix. Every mix is a proposal.'


def cx(n):
    """Centre offset of an n-wide footprint inside the tower's 0..TOWER_W-1."""
    return (TOWER_W - n) // 2


def _ring_stairs(w, cells, y, block, c):
    """Stairs on every cell of `cells` at height y, tall half toward centre c."""
    for x, z in cells:
        dx, dz = x + .5 - c, z + .5 - c
        if abs(dz) >= abs(dx):
            f = '+z' if dz < 0 else '-z'
        else:
            f = '+x' if dx < 0 else '-x'
        w.put(x, y, z, block, facing=f)


def build(P):
    """The study house in role palette P (palettes.palette(name))."""
    w = World()
    T = TOWER_W - 1
    c = TOWER_W / 2

    # ---- plinth: tower octagon one block wider, the annex terrace beside it
    for x, z in chamfered(-PLINTH_OUT, T + PLINTH_OUT, -PLINTH_OUT, T + PLINTH_OUT,
                          TOWER_CUT + PLINTH_OUT):
        w.fill(x, 0, z, x, PLINTH_H - 1, z, P['plinth'])
    w.fill(ANNEX_X[0], 0, ANNEX_Z[0] - 1, ANNEX_X[1] + 1, PLINTH_H - 1, ANNEX_Z[1] + 1, P['plinth'])
    for x in range(DOOR_X - 1, DOOR_X + 2):                       # front steps
        w.put(x, 0, ANNEX_Z[0] - 2, P['plinth_stair'], facing='+z')
    g = PLINTH_H                                                  # ground floor top

    # ---- tower walls with log corner columns
    foot = chamfered(0, T, 0, T, TOWER_CUT)
    edge = ring(foot)
    for x, z in edge:
        w.fill(x, g, z, x, WALL_TOP, z, P['wall'])
    corners = [(1, 1), (T - 1, 1), (1, T - 1), (T - 1, T - 1)]
    for x0, z0 in corners:
        sx = -1 if x0 == 1 else 1
        sz = -1 if z0 == 1 else 1
        for x, z in ((x0, z0), (x0 + sx, z0), (x0, z0 + sz)):
            w.fill(x, g, z, x, WALL_TOP, z, P['pillar'])
    for x, z in edge:                                             # belt course, cornice
        for y in (BAND_Y, WALL_TOP):
            if w.get(x, y, z) and w.get(x, y, z).name == P['wall']:
                w.put(x, y, z, P['trim'])
    inner = [(x, z) for x, z in foot if (x, z) not in edge and (x, z) not in corners]
    w.put_cells(inner, BAND_Y, P['wood'])                         # upper floor

    # windows: front lower, three sides upper, left and back lower
    def window(x, z, y0, y1, face):
        for y in range(y0, y1 + 1):
            w.put(x, y, z, P['glass'])
        w.put(x, y1 + 1, z, P['trim'])
    m = T // 2
    window(m, 0, *LOW_WIN, '-z')
    window(0, m, *LOW_WIN, '-x')
    window(m, T, *LOW_WIN, '+z')
    window(0, m, *HIGH_WIN, '-x')
    window(T, m, *HIGH_WIN, '+x')
    window(m, T, *HIGH_WIN, '+z')
    # balcony door on the front, with a glass transom
    w.door(m, BAND_Y + 1, 0, P['door'], facing='-z')
    w.put(m, HIGH_WIN[1], 0, P['glass'])
    w.put(m, HIGH_WIN[1] + 1, 0, P['trim'])

    # ---- balcony
    by = BAND_Y
    zs = range(-BALC_DEPTH, 0)
    for x in range(BALC_X[0], BALC_X[1] + 1):
        for z in zs:
            w.put(x, by, z, P['wood'])
        w.put(x, by - 1, -1, P['wood_stair'], facing='+z', half='top')    # corbels
        w.put(x, by + 1, -BALC_DEPTH, P['fence'])
    for z in zs:
        w.put(BALC_X[0], by + 1, z, P['fence'])
        w.put(BALC_X[1], by + 1, z, P['fence'])
    for x in BALC_X:
        w.put(x, by + 2, -BALC_DEPTH, P['light'])

    # ---- spire: flared eave, stepped octagon tiers, accent collar and finial
    y = WALL_TOP + 1
    e = (SPIRE_EAVE - TOWER_W) // 2
    if e > 0:
        _ring_stairs(w, ring(chamfered(-e, T + e, -e, T + e, 0)), y, P['roof_stair'], c)
    for n, cut, rows in SPIRE_TIERS:
        o = cx(n)
        cells = chamfered(o, o + n - 1, o, o + n - 1, cut)
        for yy in range(y, y + rows - 1):
            w.put_cells(cells, yy, P['roof'])
        top = y + rows - 1
        if n > 1:
            w.put_cells(cells, top, P['roof'])
            _ring_stairs(w, ring(cells), top, P['roof_stair'], c)
        else:
            w.put_cells(cells, top, P['roof'])
        y = top + 1
    w.put(m, y, m, P['accent'])
    w.put(m, y + 1, m, P['finial'])
    spire_tip = y + 1

    # ---- annex: walls, timber posts, door and windows
    ax0, ax1 = ANNEX_X
    az0, az1 = ANNEX_Z
    w.hollow(ax0, g, az0, ax1, ANNEX_TOP, az1, P['wall'])
    w.clear(ax0 + 1, g, az0 + 1, ax1 - 1, ANNEX_TOP, az1 - 1)
    for x in (ax0, ax1):
        for z in (az0, az1):
            w.fill(x, g, z, x, ANNEX_TOP, z, P['timber'])
    w.door(DOOR_X, g, az0, P['door'], facing='-z')
    w.put(DOOR_X, g + 2, az0, P['trim'])
    for x in (DOOR_X - 1, DOOR_X + 1):
        w.fill(x, g + 1, az0, x, g + 2, az0, P['glass'])
        w.put(x, g + 3, az0, P['trim'])
    w.fill(ax1, g + 1, az0 + 2, ax1, g + 2, az1 - 2, P['glass'])       # side window

    # steep gable roof, ridge along z: a two-block shell stepping 2 up per block
    eave = ANNEX_TOP + 1
    half = (ax1 - ax0 + 2) // 2                                   # 3 steps each side
    ridge_x = (ax0 + ax1) // 2
    for k in range(half + 1):
        top = eave + ANNEX_RISE * k
        for x, f in ((ax0 - 1 + k, '+x'), (ax1 + 1 - k, '-x')):
            for z in range(az0, az1 + 1 + ANNEX_EAVE_BACK):
                if k == half:                                     # ridge
                    w.put(x, top - 1, z, P['roof'])
                    continue
                if w.get(x, top, z) is None:
                    w.put(x, top, z, P['roof_stair'], facing=f)
                if k and w.get(x, top - 1, z) is None:
                    w.put(x, top - 1, z, P['roof'])
            if ax0 <= x <= ax1:                                   # gable walls
                for z in (az0, az1):
                    for yy in range(eave, top - 1):
                        w.put(x, yy, z, P['wall'])
    w.put(ridge_x, eave + 2, az0, P['accent'])                    # gable oculus

    # ---- a little greenery and a lantern on the terrace
    w.put(ax1 + 1, g, az0 - 1, P['light'])
    for z in (az1, az1 + 1):
        w.put(ax1 + 1, g, z, P['growth'])
    for z in range(m - 1, m + 2):
        w.put(-PLINTH_OUT, g, z, P['growth'])

    w.meta = {'spire_tip': spire_tip, 'ridge_x': ridge_x}
    return w


def nice(block):
    return block.replace('_', ' ')


def labels(P, w, front=False):
    """One label per role, naming its block. front=True for the elevation."""
    T = TOWER_W - 1
    m = T // 2
    tip = w.meta['spire_tip']
    rx = w.meta['ridge_x']
    ax0, ax1 = ANNEX_X
    az0 = ANNEX_Z[0]
    zf = 0 if front else .5
    out = [
        L(f'Finial: {nice(P["finial"])}', (m + .5, tip + .5, m + zf), side='right'),
        L(f'Accent: {nice(P["accent"])}', (m + .5, tip - .5, m + zf), side='right'),
        L(f'Roofs: {nice(P["roof"])}', (m + .5, WALL_TOP + 6, 1.6 if not front else 1), side='right'),
        L(f'Trim: {nice(P["trim"])}', (m + .5, HIGH_WIN[1] + 1.5, 0), side='right'),
        L(f'Pillars: {nice(P["pillar"])}', (1.5, LOW_WIN[1], 0), side='right'),
        L(f'Lanterns: {nice(P["light"])}', (BALC_X[0] + .5, BAND_Y + 2.4, -BALC_DEPTH + .5), side='right'),
        L(f'Balcony: {nice(P["wood"])}, {nice(P["fence"])}', (BALC_X[0] + 1.5, BAND_Y + 1, -BALC_DEPTH), side='right'),
        L(f'Windows: {nice(P["glass"])}', (m + .5, LOW_WIN[0] + 1.5, 0), side='right'),
        L(f'Walls: {nice(P["wall"])}', (2.5, LOW_WIN[0] + .5, 0), side='right'),
        L(f'Plinth: {nice(P["plinth"])}', (2.5, 1, -1), side='right'),
        L(f'Accent: {nice(P["accent"])}', (rx + .5, ANNEX_TOP + 3.5, az0), side='left'),
        L(f'Gable roof: {nice(P["roof_stair"])}', (ax1 + .5, ANNEX_TOP + 3, 1) if front else (ax1 + .5, ANNEX_TOP + 4, 3.5), side='left'),
        L(f'Posts: {nice(P["timber"])}', (ax1 + .5, ANNEX_TOP + .3, az0), side='left'),
        L(f'Doors: {nice(P["door"])}', (DOOR_X + .5, PLINTH_H + .6, az0), side='left'),
        L(f'Greenery: {nice(P["growth"])}', (ax1 + 1.5, PLINTH_H + .85, ANNEX_Z[1]) if front else (ax1 + 2, PLINTH_H + .5, ANNEX_Z[1] + .5), side='left'),
        L(f'Steps: {nice(P["plinth_stair"])}', (DOOR_X + 1.5, .5, az0 - 2), side='left'),
    ]
    return out


def tile(name, world):
    os.makedirs(TILE_DIR, exist_ok=True)
    path = f'{TILE_DIR}/{name}.png'
    render(world, iso(VIEW), path, min_long_side=1400, style=SKY)
    im = Image.open(path).convert('RGB')
    bg = Image.new('RGB', im.size, BG)
    box = ImageChops.difference(im, bg).getbbox()               # trim the empty margin
    pad = 24
    return im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0),
                    min(box[2] + pad, im.width), min(box[3] + pad, im.height)))


def sheet(tiles):
    th = max(round(im.height * TILE_W / im.width) for im, *_ in tiles)
    head_h = 120
    W = 2 * MARGIN + len(tiles) * TILE_W + (len(tiles) - 1) * GAP
    H = 2 * MARGIN + head_h + TITLE_H + th
    s = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(s)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    d.text((MARGIN, MARGIN + 58), SUB, font=font(24, bold=False), fill=(90, 88, 84))
    for i, (im, title, cap) in enumerate(tiles):
        x = MARGIN + i * (TILE_W + GAP)
        y = MARGIN + head_h
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + TITLE_H + th + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), title, font=font(36), fill=INK)
        words, lines, cur = cap.split(), [], ''
        f = font(20, bold=False)
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if d.textlength(t, font=f) > TILE_W - 28:
                lines.append(cur)
                cur = wd
            else:
                cur = t
        lines.append(cur)
        for j, ln in enumerate(lines[:2]):
            d.text((x + 14, y + 52 + j * 24), ln, font=f, fill=(90, 88, 84))
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        s.paste(im, (x, y + TITLE_H + th - im.height))
    path = f'{OUT}/highneedle_palette_compare.png'
    s.save(path)
    print('wrote', path, s.size)


def main():
    tiles = []
    for name in PAL.ORDER:
        P = PAL.palette(name)
        w = build(P)
        title = PAL.TITLES[name]
        render(w, iso(VIEW), f'{OUT}/highneedle_palette_{name}_iso.png',
               labels=labels(P, w), title=f'Highneedle palette study: {title}',
               note='Stand-in house; same shape in every mix', style=SKY, refine='crossings')
        render(w, ortho('front'), f'{OUT}/highneedle_palette_{name}_front.png',
               labels=labels(P, w, front=True), ruler=True,
               title=f'Highneedle palette study: {title}, front elevation', style=SKY,
               refine='crossings')
        print('wrote', name)
        tiles.append((tile(name, w), title, PAL.CAPTIONS[name]))
    sheet(tiles)


if __name__ == '__main__':
    main()
