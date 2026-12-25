"""Arch runs: Derek's column runs for the 17-wide arch, beside the smoothing study's.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_runs.py

    out/arch_runs_17.png    front elevation, stacked: the study's slabs-only arch (reference),
                            Derek's runs (half a block lower each run), the alternative
                            (the same columns, a whole block lower each run)
    out/arch_runs_iso.png   Derek's runs and the alternative from below, so the soffit shows

Derek, earlier, on the slabs-only arch of the smoothing study (marked up: "3" at the
slab under the keystone, "2" at the next step, "Stair" at the deepslate slab at the
jamb): "I want to move the arches more left. Make a 3 slab middle. Then 3 blocks, then
2 slabs, etc." Then, exactly, counting columns 1..17 across the opening (9 under the
keystone): "For the arch. 8-10 is slab, 6-7 / 11-12 is block, 4-5 / 13-14 is slab".

Reading (coordinator): level runs going outward from the crown, mirrored about column
9, each run half a block lower than the one inside it, so slab and block alternate.
Derek left out 1-3 and 15-17; they continue the alternation: 2-3 and 15-16 block, and
1 and 17 the deepslate-brick jamb stair (upside-down, facing into the opening) from his
earlier "Stair", half a block lower again (inner half), its outer half half a block
under that.

The alternative uses the same column runs, each run a whole block lower. A whole row
of drop is split into two half steps inside the run's first (inner) column, an
upside-down stair: its inner half level with the run before, its outer half half a
block lower; the run's other column is a top slab a whole block under the run before.
The jamb column is the deepslate-brick springer stair, the head of one more run.

Both keep the study's crown (the keystone row y=69, the middle slabs under it) and
springing line (y=63); the jambs run straight down from the jamb stair. Faces:
polished diorite ring, slabs, blocks and stairs, deepslate-brick stairs at the jambs;
between the faces stone-brick slabs and stairs; chiseled keystone above column 9. The
bridge builds are not changed; every block stays inside the study's masonry box.
"""
import math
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
COLUMNS = (                               # the runs, crown outward: (first, last column, piece);
    ((8, 10), 'slab'),                    # USER (Derek): 8-10 slab, 6-7/11-12 block, 4-5/13-14 slab
    ((6, 7), 'block'),                    # USER (Derek): 6-7 / 11-12 block
    ((4, 5), 'slab'),                     # USER (Derek): 4-5 / 13-14 slab
    ((2, 3), 'block'),                    # ESTIMATE (continued alternation): 2-3 / 15-16 block
    ((1, 1), 'stair'),                    # ESTIMATE (continued alternation; Derek's earlier "Stair"):
)                                         # 1 / 17 the deepslate-brick jamb stair
GIVEN = 3                                 # USER (Derek): the first 3 runs are his; the rest continued
HALF_STEP = 0.5                           # STATED (Derek: slab, block, slab ...): drop per run, his version
WHOLE_STEP = 1.0                          # ESTIMATE (coordinator: the comparison reading): drop per run
CROWN_SOFFIT = S.CROWN_TOP + 0.5          # COUNT (S): 68.5, the middle slabs' underside, under the
                                          # keystone row y=69 as in the study
SPRING = S.CROWN_TOP - max(S.ARCHES[WIDTH][1]) + 1   # COUNT (S): y=63, the study's springing line

VERSIONS = ('half', 'whole')              # COUNT: Derek's runs, the alternative
STEP = {'half': HALF_STEP, 'whole': WHOLE_STEP}
NAME = {'half': "Derek's runs: each run half a block lower",
        'whole': 'Alternative: each run a whole block lower'}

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
    the middle run: (2, 2, 2, 2, 1) = 9; checked against COLUMNS."""
    c = WIDTH // 2 + 1
    widths, nxt = [], c
    for (a, b), _ in COLUMNS:
        if a <= c <= b:                   # the middle run, mirrored about the centre
            assert mirror(a) == b, (a, b)
            a, b = a, c
        assert b == nxt, (a, b, nxt)
        widths.append(b - a + 1)
        nxt = a - 1
    assert nxt == 0 and sum(widths) == WIDTH // 2 + 1, widths
    return tuple(widths)


def soffits(step, n=WIDTH, crown=CROWN_SOFFIT):
    """Per column (left to right): the underside (left half, right half) of the
    soffit, and the run index (0 the middle run). Runs go outward from the centre,
    each `step` lower than the one before; with a whole-block step the run's inner
    column is an upside-down stair (inner half level with the run before). The last
    run, the jamb column, is a stair: its inner half half a block under the run
    before (half step) or level with it (whole step), its outer half half a block
    lower."""
    left = []                             # centre (index 0) outward to the jamb
    widths = side_widths()
    for k, wd in enumerate(widths[:-1]):
        lev = crown - k * step
        for j in range(wd):
            if k and j == 0 and step > HALF_STEP:
                left.append(((lev + step / 2, lev + step), k))     # (outer, inner)
            else:
                left.append(((lev, lev), k))
    (outer, inner), k = left[-1]
    c = math.ceil(outer - S.EPS)
    left.append(((c - 1, c - 0.5), k + 1))  # the stair at the jamb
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


def runs_piece(w, x0, step, dy=0):
    """One run-length arch in the study's piece of spandrel; x0 = the first open
    column, dy shifts it up (view only). Returns info."""
    n = WIDTH
    cols = soffits(step)
    pieces = [piece_of(bot) for bot, _ in cols]
    top = {x0 + i: p[1] + dy for i, p in enumerate(pieces)}
    spring = SPRING + dy
    ylo, yhi = spring - S.JAMB_ROWS, S.CROWN_TOP + dy + 1 + S.ABOVE
    xa, xb = x0 - S.SIDE, x0 + n - 1 + S.SIDE
    for x in range(xa, xb + 1):
        for z in range(S.DEPTH):
            for y in range(top.get(x, ylo), yhi + 1):
                K._wall(w, x, y, z)
    b0, b1 = x0, x0 + n - 1
    mid = [b0 + n // 2]
    p = K.PALETTE
    for z in range(S.DEPTH):
        face = z in (0, S.DEPTH - 1)
        for x in range(b0, b1 + 1):
            if face:
                w.put(x, top[x], z, p['feature'] if x in mid else p['accent_a'])
                for nb in (x - 1, x + 1):                     # the ring down each riser
                    if nb in top and top[nb] < top[x]:
                        for y in range(top[nb], top[x]):
                            w.put(nb, y, z, p['accent_a'])
            kind, _, cell, facing = pieces[x - x0]
            if kind == 'slab':
                w.put(x, cell + dy, z, S.FACE_SLAB if face else S.SOFFIT_SLAB, half='top')
            elif kind == 'stair':
                jamb = x in (b0, b1)
                blk = (S.SPRINGER if jamb else S.FACE_STAIRS) if face else S.SOFFIT_STAIRS
                w.put(x, cell + dy, z, blk, facing=facing, half='top')
        if face:
            for x, nb in ((b0, b0 - 1), (b1, b1 + 1)):
                for y in range(spring, top[x] + 1):           # jamb ring up the support
                    w.put(nb, y, z, p['accent_a'])
    return dict(x0=x0, n=n, spring=spring, top=top, cols=cols, pieces=pieces,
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
    """Run k's columns, both sides: '8–10', '6–7 / 11–12', '1 / 17'."""
    (a, b), _ = COLUMNS[k]
    if mirror(a) == b:
        return f'{a}–{b}'
    if a == b:
        return f'{a} / {mirror(a)}'
    return f'{a}–{b} / {mirror(b)}–{mirror(a)}'


def run_text(info, version):
    """Run descriptions naming the columns, centre outward (right half)."""
    pcs = info['pieces']
    txt = []
    for k, a, b in run_spans(info):
        cont = '' if k < GIVEN else ' (continued)'
        kinds = [pcs[i][0] for i in range(b, a - 1, -1)]    # the left side's order, outer first
        piece = COLUMNS[k][1]
        if k == len(COLUMNS) - 1:
            txt.append(f'{cols_text(k)} stair at the jamb{cont}')
        elif version == 'half':
            extra = ', keystone above 9' if k == 0 else ', half a block lower'
            txt.append(f'{cols_text(k)} {piece}{extra}{cont}')
        elif k == 0:
            txt.append(f'{cols_text(k)} slab, keystone above 9')
        else:
            parts = ' + '.join(kinds[::-1])
            txt.append(f'{cols_text(k)}: {parts}, a whole block lower{cont}')
    return txt


def sheet(stacked=False):
    """The reference (the study's slabs only) and the two run versions stacked, or
    the two run versions side by side (iso)."""
    w, out = World(), {}
    height = max(S.ARCHES[WIDTH][1]) + S.JAMB_ROWS + 1 + S.ABOVE
    if stacked:
        out['ref'] = S.arch_piece(w, S.SIDE, WIDTH, 'slabs', 0)
        dy = -(height + ROW_GAP)
        for v in VERSIONS:
            out[v] = runs_piece(w, S.SIDE, STEP[v], dy)
            dy -= height + ROW_GAP
    else:
        x0 = S.SIDE
        for v in VERSIONS:
            out[v] = runs_piece(w, x0, STEP[v])
            x0 += WIDTH + 2 * S.SIDE + GAP
    return w, out


def _front_labels(out, z=0):
    labs = []
    ref = out['ref']
    labs.append(L('Reference: the study\'s slabs only (marked up)',
                  (ref['xa'] + 0.5, (ref['ylo'] + ref['yhi']) / 2 + 0.5, z), 'left'))
    x = ref['x0'] + ref['n'] - 1
    labs.append(L('Deepslate slab at the jamb (Derek: "Stair")', (x + 0.5, ref['top'][x] - 0.25, z), 'right'))
    for v in VERSIONS:
        info = out[v]
        labs.append(L(NAME[v],
                      (info['xa'] + 0.5, (info['ylo'] + info['yhi']) / 2 + 0.5, z), 'left'))
        for (k, a, b), text in zip(run_spans(info), run_text(info, v)):
            i = b if k else a                # a run's outer column, lowest first down the list
            x = info['x0'] + i
            bot = min(info['cols'][i][0])
            labs.append(L(text, (x + 0.5, bot + info['dy'] - 0.25, z), 'right'))
    return labs


def main():
    os.makedirs(OUT, exist_ok=True)
    w, out = sheet(stacked=True)
    x0 = out['ref']['x0']
    render(w, ortho('front'), f'{OUT}/{P}_17.png', style=style, scale=SC_FRONT,
           title='Arch runs: the 17-wide arch built from Derek\'s column runs',
           note='Top to bottom: the study\'s slabs only (reference); Derek\'s runs (8\u201310 slab, '
                '6\u20137 / 11\u201312 block, 4\u20135 / 13\u201314 slab; continued: 2\u20133 / 15\u201316 block, '
                '1 / 17 a deepslate stair at the jamb), each run half a block lower; the same columns a whole '
                'block lower each. Same crown and springing line; columns numbered 1\u201317 across the opening.',
           labels=_front_labels(out), ruler=True, grid=True,
           ruler_hfmt=lambda x: str(x - x0 + 1) if 0 <= x - x0 < WIDTH else '',
           ruler_hmap=lambda x: x - x0 + 1,
           ruler_htitle='column across the 17-wide opening', ruler_vfmt=lambda y: '', ruler_vtitle=' ')
    w, out = sheet()
    labs = []
    for v, side in zip(VERSIONS, ('left', 'right')):
        info = out[v]
        c = info['x0'] + info['n'] // 2
        labs.append(L(NAME[v], (c + 0.5, info['top'][c] - 0.5, S.DEPTH / 2), side))
    h = out['half']
    x = h['x0'] + 5
    labs.append(L('Stone-brick blocks and slabs across the soffit (column 6)',
                  (x + 0.5, h['top'][x], S.DEPTH / 2), 'left'))
    x = h['x0']
    labs.append(L('Column 1: stair at the jamb (deepslate on the faces)', (x + 0.5, h['top'][x] - 0.5, 0), 'left'))
    wh = out['whole']
    x = wh['x0'] + wh['n'] - 1 - 6
    labs.append(L('Stair at the head of each run', (x + 0.5, wh['top'][x] - 0.5, S.DEPTH / 2), 'right'))
    render(w, iso('front-left', yaw=S.ISO_YAW, pitch=S.ISO_PITCH), f'{OUT}/{P}_iso.png', style=style,
           scale=SC_ISO, title='Arch runs: Derek\'s column runs from below, the soffits',
           note='Left: Derek\'s runs (8\u201310 slab, 6\u20137 block, 4\u20135 slab, 2\u20133 block, 1 stair), half a '
                'block lower each run. Right: the same columns a whole block lower each.',
           labels=labs)


if __name__ == '__main__':
    main()
