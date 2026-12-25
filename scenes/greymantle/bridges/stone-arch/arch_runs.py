"""Arch runs: Derek's column runs for the 17-wide arch, stairs at columns 2-3 and 15-16.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_runs.py

    out/arch_runs_17.png    front elevation, stacked: the study's slabs-only arch (reference),
                            then Derek's runs (columns 4-14) with stairs at 2-3 / 15-16,
                            gentle, and steep
    out/arch_runs_iso.png   both from below, so the soffit shows

Derek, earlier, on the slabs-only arch of the smoothing study (marked up: "3" at the
slab under the keystone, "2" at the next step, "Stair" at the deepslate slab at the
jamb): "I want to move the arches more left. Make a 3 slab middle. Then 3 blocks, then
2 slabs, etc." Then, exactly, counting columns 1..17 across the opening (9 under the
keystone): "For the arch. 8-10 is slab, 6-7 / 11-12 is block, 4-5 / 13-14 is slab".
Then, on the version that continued the half-block alternation out to the jambs: "The
arch should get steeper after the pattern I stated." Then, on two steeper endings
(3 stair or slab, 2 block): "2,3 and 15,16 should be a stair."

Reading (coordinator): columns 4-14 are Derek's level runs going outward from the
crown, mirrored about column 9, each run half a block lower than the one inside it
(slab, block, slab). Columns 2, 3, 15 and 16 are each an upside-down stair, its low
half outward (facing down the slope); 1 and 17 stay the deepslate-brick jamb stair.
Column 3's inner half is level with column 4's slabs; the drops below it are
estimates, two side by side:

gentle  every half column half a block lower: 3 at 67/67.5, 2 at 66/66.5, the jamb
        stair at 65/65.5, then 2 rows of straight jamb.
steep   2 blocks per column: 3 at 67/67.5, 2 at 65/65.5, the jamb stair at 63/63.5,
        its outer half on the springing line.

Both keep the study's crown (the keystone row y=69, the middle slabs under it) and
springing line (y=63); the jambs run straight down from the jamb stair. Faces:
polished diorite ring, slabs, blocks and stairs, deepslate-brick stairs at the jambs;
between the faces stone-brick slabs, blocks and stairs; chiseled keystone above column
9. The bridge builds are not changed; every block stays inside the study's masonry box.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                        # noqa: E402
import arch_smoothing as S                                  # noqa: E402
from arch_bridge import OUT, style                          # noqa: E402
from blockrender import World, render, iso, ortho, L        # noqa: E402

P = 'arch_runs'

# ---------------------------------------------------------------- the outline
WIDTH = S.ARCH_17                         # COUNT (S): 17 clear, the 20-block bay's opening
COLUMNS = (                               # Derek's runs, crown outward: (first, last column), piece
    ((8, 10), 'slab'),                    # USER (Derek): 8-10 slab
    ((6, 7), 'block'),                    # USER (Derek): 6-7 / 11-12 block
    ((4, 5), 'slab'),                     # USER (Derek): 4-5 / 13-14 slab
)
HALF_STEP = 0.5                           # USER (Derek: slab, block, slab): drop per run of his
CROWN_SOFFIT = S.CROWN_TOP + 0.5          # COUNT (S): 68.5, the middle slabs' underside, under the
                                          # keystone row y=69 as in the study
SPRING = S.CROWN_TOP - max(S.ARCHES[WIDTH][1]) + 1   # COUNT (S): y=63, the study's springing line

# The ends, columns 3, 2, 1 on the left (15, 16, 17 mirrored): the soffit underside
# (outer half, inner half), y, and the label. Derek: "2,3 and 15,16 should be a stair", so
# each is an upside-down stair (halves half a block apart), its low half outward, facing down
# the slope; column 1 the deepslate-brick jamb stair. Two drop sequences:
STEEP = {
    'gentle': (
        ((67, 67.5), 'stair, inner half level with 4'),  # USER (Derek): 2, 3, 15, 16 stairs; level ESTIMATE
        ((66, 66.5), 'stair, a block lower'),            # USER (Derek): 2, 3, 15, 16 stairs; level ESTIMATE
        ((65, 65.5), 'jamb stair, a block lower'),       # ESTIMATE: the jamb stair, as before
    ),
    'steep': (
        ((67, 67.5), 'stair, inner half level with 4'),  # USER (Derek): 2, 3, 15, 16 stairs; level ESTIMATE
        ((65, 65.5), 'stair, 2 blocks lower'),           # USER (Derek): 2, 3, 15, 16 stairs; level ESTIMATE
        ((63, 63.5), 'jamb stair, 2 lower, on the springing line'),  # ESTIMATE: the jamb stair
    ),
}

VERSIONS = ('gentle', 'steep')            # COUNT: the two drop sequences for columns 1-3
NAME = {'gentle': 'Stairs at 2\u20133, gentle: half a block per half column',
        'steep': 'Stairs at 2\u20133, steep: 2 blocks per column'}

# ---------------------------------------------------------------- views
SC_FRONT = 40                             # ESTIMATE (view only): px per block, the front elevation
SC_ISO = 34                               # ESTIMATE (view only): px per block, the view from below
GAP = 4                                   # ESTIMATE (view only): empty columns between the two (iso)
ROW_GAP = 3                               # ESTIMATE (view only): empty rows between the stacked arches


# ---------------------------------------------------------------- the runs builder
def mirror(col, n=WIDTH):
    """The column (1..n) mirrored about the centre: 8 -> 10, 1 -> 17."""
    return n + 1 - col


def side_widths():
    """Columns per run on the left side, centre outward, the centre column counted in
    the middle run, then one per steep column: (2, 2, 2, 1, 1, 1) = 9; checked
    against COLUMNS and STEEP."""
    c = WIDTH // 2 + 1
    widths, nxt = [], c
    for (a, b), _ in COLUMNS:
        if a <= c <= b:                   # the middle run, mirrored about the centre
            assert mirror(a) == b, (a, b)
            a, b = a, c
        assert b == nxt, (a, b, nxt)
        widths.append(b - a + 1)
        nxt = a - 1
    for v in VERSIONS:
        assert len(STEEP[v]) == nxt, (v, nxt)
    widths += [1] * nxt
    assert sum(widths) == WIDTH // 2 + 1, widths
    return tuple(widths)


def soffits(version, n=WIDTH, crown=CROWN_SOFFIT):
    """Per column (left to right): the underside (left half, right half) of the
    soffit, and the run index (0 the middle run; each steep column its own run).
    Derek's runs go outward from the centre, each half a block lower than the one
    before; columns 1-3 follow from STEEP."""
    left = []                             # centre (index 0) outward to the jamb: ((outer, inner), k)
    widths = side_widths()
    for k in range(len(COLUMNS)):
        lev = crown - k * HALF_STEP
        left += [((lev, lev), k)] * widths[k]
    for j, (bot, _) in enumerate(STEEP[version]):
        left.append((tuple(bot), len(COLUMNS) + j))
    half = n // 2
    out = [None] * n
    for d, ((o, i), k) in enumerate(left):
        out[half - d] = ((o, i), k)       # left side: the outer half is the left half
        out[half + d] = ((i, o), k)       # its mirror
    return out


def piece_of(bot):
    """The piece that gives this soffit pair: (kind, first solid row, cell, facing).
    kind 'block' (cell None), 'slab' (top slab in cell) or 'stair' (upside-down)."""
    a, b = bot
    if a == b:
        if float(a).is_integer():
            return 'block', int(a), None, None
        return 'slab', int(a + 0.5), int(a - 0.5), None
    lo, hi = min(a, b), max(a, b)
    assert float(lo).is_integer() and hi == lo + 0.5, bot
    return 'stair', int(lo) + 1, int(lo), '-x' if a < b else '+x'


# The materials runs_piece builds with (arch_text.py passes others from a text file).
MATERIALS = dict(
    wall=K._wall,                         # COUNT (K): the weathered stone bricks
    ring=K.PALETTE['accent_a'],           # COUNT (K): polished diorite
    keystone=K.PALETTE['feature'],        # COUNT (K): chiseled stone bricks
    face_slab=S.FACE_SLAB, face_stairs=S.FACE_STAIRS,
    soffit_slab=S.SOFFIT_SLAB, soffit_stairs=S.SOFFIT_STAIRS,
    jamb_slab=S.FACE_SLAB,                # COUNT: as built, a slab at the jamb stays diorite
    jamb_stairs=S.SPRINGER,               # COUNT (S): deepslate-brick stairs at the jambs
    jamb_through=True,                    # COUNT: the jamb piece runs through the depth (stone
                                          # brick between the faces); False: on the faces only,
                                          # as the study's springers
)


def runs_piece(w, x0, version, dy=0):
    """One run-length arch with ending `version` (columns 1-3) in the study's piece of
    spandrel; x0 = the first open column, dy shifts it up (view only). Returns info."""
    cols = soffits(version)
    info = soffit_piece(w, x0, [bot for bot, _ in cols], dy=dy)
    info.update(cols=cols, version=version)
    return info


def soffit_piece(w, x0, bots, dy=0, spring=SPRING, mats=None, key_cols=None):
    """Any arch given as its soffit undersides, one (left half, right half) pair per
    column left to right, in the study's piece of spandrel; x0 = the first open column,
    dy shifts it up (view only), mats overrides MATERIALS (keystone None for none),
    key_cols the keystone's columns (0-based; default the middle one). Returns info."""
    m = dict(MATERIALS, **(mats or {}))
    n = len(bots)
    pieces = [piece_of(bot) for bot in bots]
    top = {x0 + i: p[1] + dy for i, p in enumerate(pieces)}
    spring = spring + dy
    ylo, yhi = spring - S.JAMB_ROWS, S.CROWN_TOP + dy + 1 + S.ABOVE
    xa, xb = x0 - S.SIDE, x0 + n - 1 + S.SIDE
    for x in range(xa, xb + 1):
        for z in range(S.DEPTH):
            for y in range(top.get(x, ylo), yhi + 1):
                m['wall'](w, x, y, z)
    b0, b1 = x0, x0 + n - 1
    mid = [b0 + i for i in (key_cols if key_cols is not None else [n // 2])]
    for z in range(S.DEPTH):
        face = z in (0, S.DEPTH - 1)
        for x in range(b0, b1 + 1):
            if face:
                key = x in mid and m['keystone']
                w.put(x, top[x], z, m['keystone'] if key else m['ring'])
                for nb in (x - 1, x + 1):                     # the ring down each riser
                    if nb in top and top[nb] < top[x]:
                        for y in range(top[nb], top[x]):
                            w.put(nb, y, z, m['ring'])
            kind, _, cell, facing = pieces[x - x0]
            jamb = x in (b0, b1)
            if jamb and not face and not m['jamb_through']:
                continue
            if kind == 'slab':
                blk = (m['jamb_slab'] if jamb else m['face_slab']) if face else m['soffit_slab']
                w.put(x, cell + dy, z, blk, half='top')
            elif kind == 'stair':
                blk = (m['jamb_stairs'] if jamb else m['face_stairs']) if face else m['soffit_stairs']
                w.put(x, cell + dy, z, blk, facing=facing, half='top')
        if face:
            for x, nb in ((b0, b0 - 1), (b1, b1 + 1)):
                for y in range(spring, top[x] + 1):           # jamb ring up the support
                    w.put(nb, y, z, m['ring'])
    return dict(x0=x0, n=n, spring=spring, top=top, bots=list(bots), pieces=pieces,
                xa=xa, xb=xb, ylo=ylo, yhi=yhi, mid=mid, dy=dy)


def run_spans(info):
    """[(run index, first column, last column)] on the right half, centre outward."""
    out, n = [], info['n']
    for i in range(n // 2, n):
        k = info['cols'][i][1]
        if out and out[-1][0] == k:
            out[-1] = (k, out[-1][1], i)
        else:
            out.append((k, i, i))
    return out


def cols_text(k):
    """Run k's columns, both sides: '8–10', '6–7 / 11–12', '3 / 15'."""
    if k < len(COLUMNS):
        (a, b), _ = COLUMNS[k]
    else:
        a = b = WIDTH // 2 + 1 - sum(side_widths()[:k])
    if mirror(a) == b:
        return f'{a}\u2013{b}'
    if a == b:
        return f'{a} / {mirror(a)}'
    return f'{a}\u2013{b} / {mirror(b)}\u2013{mirror(a)}'


def run_text(version):
    """Run descriptions naming the columns, centre outward."""
    txt = []
    for k, (_, piece) in enumerate(COLUMNS):
        extra = ', keystone above 9' if k == 0 else ''
        txt.append(f'{cols_text(k)} {piece} (Derek){extra}')
    for j, (_, text) in enumerate(STEEP[version]):
        txt.append(f'{cols_text(len(COLUMNS) + j)} {text}')
    return txt


def sheet(stacked=False):
    """The reference (the study's slabs only) and the two endings stacked, or
    the two endings side by side (iso)."""
    w, out = World(), {}
    height = max(S.ARCHES[WIDTH][1]) + S.JAMB_ROWS + 1 + S.ABOVE
    if stacked:
        out['ref'] = S.arch_piece(w, S.SIDE, WIDTH, 'slabs', 0)
        dy = -(height + ROW_GAP)
        for v in VERSIONS:
            out[v] = runs_piece(w, S.SIDE, v, dy)
            dy -= height + ROW_GAP
    else:
        x0 = S.SIDE
        for v in VERSIONS:
            out[v] = runs_piece(w, x0, v)
            x0 += WIDTH + 2 * S.SIDE + GAP
    return w, out


def _front_labels(out, z=0):
    """Derek's runs labelled on the right (at their right-hand columns), the steep
    ending on the left (at columns 1-3)."""
    labs = []
    ref = out['ref']
    labs.append(L('Reference: the study\'s slabs only (marked up)',
                  (ref['xa'] + 0.5, (ref['ylo'] + ref['yhi']) / 2 + 0.5, z), 'left'))
    x = ref['x0'] + ref['n'] - 1
    labs.append(L('Deepslate slab at the jamb (Derek: "Stair")', (x + 0.5, ref['top'][x] - 0.25, z), 'right'))
    for v in VERSIONS:
        info = out[v]
        labs.append(L(NAME[v], (info['xa'] + 0.5, info['yhi'] - 0.5, z), 'left'))   # above the steep labels
        for (k, a, b), text in zip(run_spans(info), run_text(v)):
            if k < len(COLUMNS):         # right side, a run's outer column
                i, side = (a if k == 0 else b), 'right'
            else:                         # left side, the steep column
                i, side = info['n'] - 1 - a, 'left'
            x = info['x0'] + i
            bot = min(info['cols'][i][0])
            labs.append(L(text, (x + 0.5, bot + info['dy'] - 0.25, z), side))
    return labs


def main():
    os.makedirs(OUT, exist_ok=True)
    w, out = sheet(stacked=True)
    x0 = out['ref']['x0']
    render(w, ortho('front'), f'{OUT}/{P}_17.png', style=style, scale=SC_FRONT,
           title='Arch runs: Derek\'s column runs, stairs at 2\u20133 and 15\u201316',
           note='Top to bottom: the study\'s slabs only (reference); Derek\'s runs (8\u201310 slab, '
                '6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab, each half a block lower), then '
                'upside-down stairs at 2, 3, 15, 16 and the jamb stairs at 1 and 17: gentle (half a block '
                'per half column) and steep (2 blocks per column, the jamb stair on the springing line). '
                'Same crown and springing line; columns numbered 1\u201317 across the opening.',
           labels=_front_labels(out), ruler=True, grid=True,
           ruler_hfmt=lambda x: str(x - x0 + 1) if 0 <= x - x0 < WIDTH else '',
           ruler_hmap=lambda x: x - x0 + 1,
           ruler_htitle='column across the 17-wide opening', ruler_vfmt=lambda y: '', ruler_vtitle=' ')
    w, out = sheet()
    labs = []
    a = out['gentle']
    labs.append(L(NAME['gentle'], (a['xa'] + 0.5, a['yhi'] + 0.5, 0), 'left'))    # top of the left list
    b = out['steep']
    c = b['x0'] + b['n'] // 2
    labs.append(L(NAME['steep'], (c + 0.5, b['top'][c] - 0.5, S.DEPTH / 2), 'right'))
    for col in (3, 2):
        x = a['x0'] + col - 1
        labs.append(L(f'Gentle, column {col}: stair', (x + 0.5, a['top'][x] - 0.5, 0), 'left'))
    x = a['x0']
    labs.append(L('Gentle, column 1: jamb stair (deepslate on the faces)', (x + 0.5, a['top'][x] - 0.5, 0), 'left'))
    x = b['x0'] + 11
    labs.append(L('Stone-brick stairs, blocks and slabs across the soffit (column 12)',
                  (x + 0.5, b['top'][x], S.DEPTH / 2), 'right'))
    for col in (15, 16):
        x = b['x0'] + col - 1
        labs.append(L(f'Steep, column {col}: stair', (x + 0.5, b['top'][x] - 0.5, S.DEPTH / 2), 'right'))
    x = b['x0'] + b['n'] - 1
    labs.append(L('Steep, column 17: jamb stair on the springing line', (x + 0.5, b['top'][x] - 0.5, 0), 'right'))
    render(w, iso('front-left', yaw=S.ISO_YAW, pitch=S.ISO_PITCH), f'{OUT}/{P}_iso.png', style=style,
           scale=SC_ISO, title='Arch runs: stairs at 2\u20133 and 15\u201316 from below, the soffits',
           note='Both: Derek\'s runs 8\u201310 slab, 6\u20137 block, 4\u20135 slab, then stairs at 3 and 2 '
                'and the jamb stair at 1. Left (gentle): half a block per half column. Right (steep): '
                '2 blocks per column, the jamb stair on the springing line.',
           labels=labs)


if __name__ == '__main__':
    main()
