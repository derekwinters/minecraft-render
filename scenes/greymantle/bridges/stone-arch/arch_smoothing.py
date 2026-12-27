"""Arch smoothing study: stairs only (the bridge as built) against stairs and slabs.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_smoothing.py

    out/arch_smoothing_17.png    front elevation: the 17-wide four-centred arch (the 20-block bay's),
                                 stairs only (current), stairs and slabs, slabs only
    out/arch_smoothing_7.png     front elevation: the 7-wide pointed arch (the 10-block bay's), same three
    out/arch_smoothing_iso.png   the 17-wide arch's three versions from below, so the soffit shows

The user: "Just render me a few arches. I'm curious about using slabs and stairs to help
smooth out the arch instead of just stairs." Only arch close-ups: each arch is built on
its own in a short piece of the bridge's spandrel (DECK_W deep, solid masonry each side,
rows above the keystone), with the bridge's materials: diorite voussoir ring on the
faces, chiseled keystone, deepslate-brick springers, stone-brick soffit. The bridge
builds are not changed.

The masonry outline (the first solid row per column) is the bridge's, unchanged, so
every version has exactly the same opening; only the top open cell of a column may
hold a half-block piece:

    stairs only    the bridge's treatment (arch_kit.build_bridge): an upside-down stair in
                   every column whose neighbour is lower, facing it; a deepslate-brick springer
                   in each jamb column on the faces
    stairs+slabs   half-block steps: walking from each jamb to the crown, where the outline
                   climbs one row into a run of two or more level columns, the first column of
                   the run gets a top slab (one whole-row step becomes two half steps); where it
                   climbs one row into a single column, or two or more rows (the steep haunch),
                   that column gets an upside-down stair facing down the slope; a lone apex
                   column a row above both neighbours gets a top slab (a half-block point);
                   springers as on the bridge
    slabs only     the same plan with every stair (springers too) a top slab; a jamb slab only
                   where it stays on or above the half-block curve

Faces: polished diorite slabs and stairs (deepslate-brick at the jambs); between the faces
stone-brick slabs and stairs. Every half-block piece the smoothing places sits on or above
the arch's ideal curve rounded down to the half block (checked as it is built; the bridge's
springers are kept as they are).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                        # noqa: E402
from arch_bridge import OUT, style                          # noqa: E402
from blockrender import World, render, iso, ortho, L        # noqa: E402

P = 'arch_smoothing'

# ---------------------------------------------------------------- the arches (the bridge's, unchanged)
ARCH_17 = K.WALL_BODY_OPENING_20          # COUNT (K): the 20-block bay's 17-clear four-centred arch
ARCH_7 = K.WALL_BODY_OPENING              # COUNT (K): the 10-block bay's 7-clear pointed arch
CROWN_TOP = (K.WATER_SURFACE + K.ARCH_STYLES['pointed']['deck_h'] - 2
             - K.ARCH_STYLES['pointed']['crown'])   # COUNT (K): y=68, the crown's top open row under
                                          # the flat deck (walk y=71), as on the bridge
DEPTH = K.DECK_W                          # COUNT (K): 5 deep (z 0..4), the deck's width; faces z 0 and 4

# ---------------------------------------------------------------- the study piece
SIDE = 3                                  # ESTIMATE (coordinator: "a couple of blocks of solid masonry
                                          # each side"): columns of masonry each side of the opening,
                                          # the jamb ring column included
ABOVE = 2                                 # ESTIMATE (coordinator: "a couple of rows above the crown"):
                                          # masonry rows above the keystone row
JAMB_ROWS = 2                             # ESTIMATE (view only): open rows below the springing line,
                                          # so the jambs read as the pier faces
GAP = 4                                   # ESTIMATE (view only): empty columns between the versions (iso)
ROW_GAP = 3                               # ESTIMATE (view only): empty rows between the versions stacked
                                          # in the front elevations (top to bottom as MODES)

MODES = ('stairs', 'mixed', 'slabs')      # COUNT: the three versions, left to right
MODE_NAME = {'stairs': 'Stairs only (current)', 'mixed': 'Stairs and slabs', 'slabs': 'Slabs only'}

# ---------------------------------------------------------------- blocks
FACE_SLAB = 'polished_diorite_slab'       # ESTIMATE (the ring's diorite): face slabs
FACE_STAIRS = K.PALETTE['accent_a_stairs']   # COUNT (K): polished diorite stairs, as on the bridge
SOFFIT_SLAB = K.PALETTE['pave_slab']      # COUNT (K): stone-brick slab (the soffit's stone brick)
SOFFIT_STAIRS = K.PALETTE['trim_stairs']  # COUNT (K): stone-brick stairs, as on the bridge
SPRINGER = K.PALETTE['accent_b_stairs']   # COUNT (K): deepslate-brick stairs, as on the bridge
SPRINGER_SLAB = 'deepslate_brick_slab'    # ESTIMATE (the springer's deepslate brick): slabs only
SPRINGER_MIN = 2                          # COUNT (K, build_bridge): a springer where the jamb column
                                          # has 2 or more open rows above the springing

# ---------------------------------------------------------------- views
SC_FRONT = 44                             # ESTIMATE (view only): px per block, front elevations
SC_ISO = 34                               # ESTIMATE (view only): px per block, the view from below
ISO_YAW = 30                              # ESTIMATE (view only): turned toward the front face
ISO_PITCH = -24                           # ESTIMATE (view only): looking up into the soffits
EPS = 1e-9


# ---------------------------------------------------------------- the ideal curves
def curve_pointed(n, ratio=K.ARCH_STYLES['pointed']['ratio']):
    """The two-centred arch arch_kit.profile('pointed', n) rounds: height above the
    springing at u (0..n across the opening)."""
    r = ratio * n

    def f(u):
        u = u if u <= n / 2 else n - u
        return math.sqrt(max(0.0, r * r - (u - r) ** 2))
    return f


def curve_four_centred(n, rise=K.ARCH_20_RISE, r1=K.ARCH_20_HAUNCH_R, phi=K.ARCH_20_PHI):
    """The four-centred arch arch_kit.four_centred(n, rise) rounds."""
    a = n / 2
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    d = ((a - r1) ** 2 + rise * rise - r1 * r1) / (2 * ((a - r1) * c - rise * s + r1))
    big, cx, cy = d + r1, r1 + d * c, -d * s
    tu = r1 - r1 * c

    def f(u):
        u = u if u <= a else n - u
        if u <= tu:
            return math.sqrt(max(0.0, r1 * r1 - (u - r1) ** 2))
        return cy + math.sqrt(max(0.0, big * big - (u - cx) ** 2))
    return f


ARCHES = {   # COUNT (K): width -> (title, whole-row profile as the bridge builds it, ideal curve)
    ARCH_17: ('17-wide four-centred (Tudor) arch, the 20-block bay',
              K.four_centred(ARCH_17, K.ARCH_20_RISE), curve_four_centred(ARCH_17)),
    ARCH_7: ('7-wide pointed arch, the 10-block bay', K.profile('pointed', ARCH_7), curve_pointed(ARCH_7)),
}


def half_floor(v):
    return math.floor(2 * v + EPS) / 2


def curve_floor(f, i, half):
    """The ideal curve over one half of column i (half 0 left, 1 right), its lowest
    point rounded down to the half block: no smoothing piece may reach below it."""
    lo = i + 0.5 * half
    return half_floor(min(f(lo + 0.5 * k / 40) for k in range(41)))


# ---------------------------------------------------------------- the smoothing plan
def plan(prof, mode):
    """Per column of one arch: None (open), 'slab' or a stair facing '-x' / '+x' (its
    full half toward the lower side), for the top open cell. The jamb columns are left
    to the springers (springers())."""
    n = len(prof)
    out = [None] * n
    if mode == 'stairs':                  # the bridge: a stair wherever a neighbour is lower
        for i in range(n):
            for nb, toward in ((i - 1, '-x'), (i + 1, '+x')):
                if 0 <= nb < n and prof[nb] < prof[i]:
                    out[i] = toward
        return out
    left = list(range((n + 1) // 2))
    for idx, down in ((left, '-x'), ([n - 1 - k for k in left], '+x')):
        step = 1 if down == '-x' else -1
        for k in range(1, len(idx)):
            i, prev = idx[k], idx[k - 1]
            d = prof[i] - prof[prev]
            if d <= 0:
                continue
            run, j = 0, i
            while 0 <= j < n and prof[j] == prof[i]:
                run, j = run + 1, j + step
            if d >= 2:
                shape = down
            elif run == 1:                # one column: a lone apex, or a 1:1 slope
                shape = 'slab' if (i + step < n and i + step >= 0 and prof[i + step] < prof[i]) else down
            elif run == 2 and min(i, i + step) == n // 2 - 1 and n % 2 == 0:
                shape = None              # an even arch's two-column crown stays level
            else:
                shape = 'slab'
            if mode == 'slabs' and shape is not None:
                shape = 'slab'
            out[i] = shape
    return out


def bottoms(shape, h):
    """The soffit height of the left and right half of a column with this piece."""
    if shape is None:
        return (h, h)
    if shape == 'slab':
        return (h - 0.5, h - 0.5)
    return (h - 1, h - 0.5) if shape == '-x' else (h - 0.5, h - 1)


def springers(prof, f, mode):
    """The jamb pieces on the faces: {column: shape}. Stairs only and stairs and slabs:
    the bridge's deepslate-brick springer stair facing the jamb; slabs only: a
    deepslate-brick top slab where it stays on or above the half-block curve."""
    n, out = len(prof), {}
    for i, toward in ((0, '-x'), (n - 1, '+x')):
        if prof[i] < SPRINGER_MIN:
            continue
        if mode != 'slabs':
            out[i] = toward
        elif all(prof[i] - 0.5 >= curve_floor(f, i, hf) - EPS for hf in (0, 1)):
            out[i] = 'slab'
    return out


# ---------------------------------------------------------------- one arch piece
def arch_piece(w, x0, width, mode, dy=0):
    """One arch in its piece of spandrel; x0 = the first open column, dy shifts it up
    (view only). Returns info."""
    _, prof, f = ARCHES[width]
    n = width
    spring = CROWN_TOP + dy - max(prof) + 1
    top = {x0 + i: spring + h for i, h in enumerate(prof)}
    ylo, yhi = spring - JAMB_ROWS, CROWN_TOP + dy + 1 + ABOVE
    xa, xb = x0 - SIDE, x0 + n - 1 + SIDE
    for x in range(xa, xb + 1):
        for z in range(DEPTH):
            for y in range(top.get(x, ylo), yhi + 1):
                K._wall(w, x, y, z)
    # the ring, keystone and (stairs only) soffit stairs: build_bridge's face loop, verbatim
    b0, b1 = x0, x0 + n - 1
    mid = sorted({b0 + (n - 1) // 2, b0 + n // 2})
    p = K.PALETTE
    shapes = plan(prof, mode)
    jambs = springers(prof, f, mode)
    for z in range(DEPTH):
        face = z in (0, DEPTH - 1)
        for x in range(b0, b1 + 1):
            if face:
                w.put(x, top[x], z, p['feature'] if x in mid else p['accent_a'])
            for nb in (x - 1, x + 1):
                if nb in top and top[nb] < top[x] and face:
                    for y in range(top[nb], top[x]):
                        w.put(nb, y, z, p['accent_a'])
            s = shapes[x - x0]
            if s is None:
                continue
            h = prof[x - x0]
            if mode != 'stairs':
                for hf, bot in enumerate(bottoms(s, h)):
                    assert bot >= curve_floor(f, x - x0, hf) - EPS, (width, mode, x - x0, hf)
            if s == 'slab':
                w.put(x, top[x] - 1, z, FACE_SLAB if face else SOFFIT_SLAB, half='top')
            else:
                w.put(x, top[x] - 1, z, FACE_STAIRS if face else SOFFIT_STAIRS, facing=s, half='top')
        if face:
            for x, nb in ((b0, b0 - 1), (b1, b1 + 1)):
                for y in range(spring, top[x] + 1):           # jamb ring up the support
                    w.put(nb, y, z, p['accent_a'])
            for i, s in jambs.items():
                x = x0 + i
                if s == 'slab':
                    w.put(x, top[x] - 1, z, SPRINGER_SLAB, half='top')
                else:
                    w.put(x, top[x] - 1, z, SPRINGER, facing=s, half='top')
    return dict(x0=x0, n=n, spring=spring, top=top, prof=prof, shapes=shapes, jambs=jambs,
                xa=xa, xb=xb, ylo=ylo, yhi=yhi, mid=mid)


def sheet(width, stacked=False):
    """The three versions of one arch: side by side, left to right as MODES, or stacked
    (top to bottom as MODES)."""
    w, pieces, x0, dy = World(), {}, SIDE, 0
    height = max(ARCHES[width][1]) + JAMB_ROWS + 1 + ABOVE   # rows per piece
    for mode in MODES:
        pieces[mode] = arch_piece(w, x0, width, mode, dy)
        if stacked:
            dy -= height + ROW_GAP
        else:
            x0 += width + 2 * SIDE + GAP
    return w, pieces


def counts(info):
    s = list(info['shapes'])
    return sum(v == 'slab' for v in s), sum(v in ('-x', '+x') for v in s)


def _first(info, kind):
    for i, s in enumerate(info['shapes']):
        if (kind == 'slab' and s == 'slab') or (kind == 'stair' and s in ('-x', '+x')):
            return i
    return None


def _labels(pieces, z):
    labs = []
    for mode, info in pieces.items():
        slabs, stairs = counts(info)
        jamb = ', deepslate springers' if any(v != 'slab' for v in info['jambs'].values()) else (
            ', deepslate slabs at the jambs' if info['jambs'] else '')
        what = {'stairs': f'{stairs} stairs per face', 'mixed': f'{slabs} slabs, {stairs} stairs per face',
                'slabs': f'{slabs} slabs per face'}[mode] + jamb
        x = info['xa']
        labs.append(L(f'{MODE_NAME[mode]}: {what}', (x + 0.5, (info['ylo'] + info['yhi']) / 2 + 0.5, z),
                      'left'))
    st, m, s = pieces['stairs'], pieces['mixed'], pieces['slabs']
    k = st['mid'][-1]
    labs.append(L('Diorite ring, chiseled keystone', (k + 0.5, st['top'][k] + 0.5, z), 'right'))
    i = _first(st, 'stair')
    x = st['x0'] + st['n'] - 1 - i               # its mirror on the right half
    labs.append(L('Upside-down diorite stair in each step', (x + 0.5, st['top'][x] - 0.5, z), 'right'))
    if st['jambs']:
        x = st['x0'] + st['n'] - 1
        labs.append(L('Deepslate-brick springer', (x + 0.5, st['top'][x] - 0.5, z), 'right'))
    for info in (m, s):
        i = _first(info, 'slab')
        if i is not None:
            x = info['x0'] + info['n'] - 1 - i
            labs.append(L('Diorite top slab: half a block under the ring', (x + 0.5, info['top'][x] - 0.25, z),
                          'right'))
    i = _first(m, 'stair')
    if i is not None:
        x = m['x0'] + m['n'] - 1 - i
        labs.append(L('Upside-down diorite stair on the steep haunch', (x + 0.5, m['top'][x] - 0.5, z), 'right'))
    if s['jambs']:
        x = s['x0'] + s['n'] - 1
        labs.append(L('Deepslate-brick slab at the jamb', (x + 0.5, s['top'][x] - 0.25, z), 'right'))
    return labs


def main():
    os.makedirs(OUT, exist_ok=True)
    for width in (ARCH_17, ARCH_7):
        w, pieces = sheet(width, stacked=True)
        title = ARCHES[width][0]
        render(w, ortho('front'), f'{OUT}/{P}_{width}.png', style=style, scale=SC_FRONT,
               title=f'Arch smoothing: {title}',
               note='The same opening in all three (the bridge\'s whole-row outline); only the top open cell '
                    'of a column changes.',
               labels=_labels(pieces, 0))
    w, pieces = sheet(ARCH_17)
    labs = []
    for mode, info in pieces.items():
        c = info['x0'] + info['n'] / 2
        labs.append(L(MODE_NAME[mode], (c, info['top'][int(c)] - 0.5, DEPTH / 2),
                      'left' if mode != 'slabs' else 'right'))
    m = pieces['mixed']
    i = _first(m, 'slab')
    x = m['x0'] + i
    labs.append(L('Stone-brick top slabs across the soffit', (x + 0.5, m['top'][x] - 0.5, DEPTH / 2), 'left'))
    labs.append(L('Stone-brick upside-down stairs across the soffit',
                  (pieces['stairs']['x0'] + 1.5, pieces['stairs']['top'][pieces['stairs']['x0'] + 1] - 0.5,
                   DEPTH / 2), 'left'))
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_iso.png', style=style,
           scale=SC_ISO, title='Arch smoothing: the 17-wide arch from below, the soffits',
           note='Left to right: stairs only (current), stairs and slabs, slabs only.', labels=labs)


if __name__ == '__main__':
    main()
