"""Arch runs: Derek's run-length outline for the 17-wide arch, beside the smoothing study's.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_runs.py

    out/arch_runs_17.png    front elevation, stacked: the study's slabs-only arch (reference),
                            Derek's runs (half a block lower each run), the alternative
                            (a whole block lower each run)
    out/arch_runs_iso.png   Derek's runs and the alternative from below, so the soffit shows

Derek, on the slabs-only arch of the smoothing study (marked up: "3" at the slab under
the keystone, "2" at the next step, "Stair" at the deepslate slab at the jamb): "I want
to move the arches more left. Make a 3 slab middle. Then 3 blocks, then 2 slabs, etc.
try that."

Reading (coordinator): the outline is built as level runs going outward from the crown,
mirrored about the centre column: a run of 3 top slabs in the middle (the centre column
and one each side), then 3 full blocks each side, then 2 slabs, then 2 blocks. Each run
is half a block lower than the one before, so the runs alternate slab, block, slab,
block. "More left" = the steps spread outward, the runs longer; the arch stays centred.
17 columns = 1 centre + 8 each side, and 8 = 1 (the middle run's side column) + 3 + 2 + 2,
so the continuing sequence stops at the second "2"; the next runs (1 slab, 1 block)
have no columns left. At each jamb the outermost column gets a deepslate-brick stair
(upside-down, facing the jamb) under its block: the last half-block step (Derek's
"Stair").

The alternative uses the same run lengths but each run a whole block lower. A whole
row of drop is split into two half steps inside the run's first (inner) column, an
upside-down stair: its inner half level with the run before, its outer half half a
block lower; the rest of the run is top slabs a whole block under the run before. The
jamb column, the last run's outer column, is the deepslate-brick springer stair.

Both keep the study's crown (the keystone row y=69, the middle slabs under it) and
springing line (y=63); the jambs run straight down from the lowest step. Faces:
polished diorite ring, slabs, blocks and stairs; between the faces stone-brick slabs and
stairs; chiseled keystone at the centre above the middle run. The bridge builds are not
changed; every block stays inside the study's masonry box.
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
MIDDLE = 3                                # STATED (Derek: "Make a 3 slab middle"): the crown run
RUNS = (3, 2, 2)                          # STATED (Derek: "Then 3 blocks, then 2 slabs, etc."): the
                                          # runs each side going outward; the second 2 is the "etc."
                                          # (coordinator: 3, 3, 2, 2, 1, 1 ...), cut where 17 runs out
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
def side_widths():
    """Columns per run on one side, centre outward, the centre column counted in the
    middle run: (2, 3, 2, 2) = 9 = 8 + 1."""
    widths = (MIDDLE // 2 + 1,) + tuple(RUNS)
    assert sum(widths) == WIDTH // 2 + 1, widths
    return widths


def soffits(step, n=WIDTH, crown=CROWN_SOFFIT):
    """Per column (left to right): the underside (left half, right half) of the
    soffit, and the run index (0 the middle run). Runs go outward from the centre,
    each `step` lower than the one before; with a whole-block step the run's inner
    column is an upside-down stair (inner half level with the run before); the
    jamb column is a stair, its outer half half a block below its inner half."""
    left = []                             # centre (index 0) outward to the jamb
    for k, wd in enumerate(side_widths()):
        lev = crown - k * step
        for j in range(wd):
            if k and j == 0 and step > HALF_STEP:
                left.append(((lev + step / 2, lev + step), k))     # (outer, inner)
            else:
                left.append(((lev, lev), k))
    (outer, inner), k = left[-1]
    c = math.ceil(inner - S.EPS)
    left[-1] = ((c - 1, c - 0.5), k)      # the stair at the jamb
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


def run_text(info, version):
    """Run descriptions, centre outward (right half)."""
    pcs = info['pieces']
    txt = []
    for k, a, b in run_spans(info):
        wd = MIDDLE if k == 0 else b - a + 1
        kinds = [pcs[i][0] for i in range(a, b + 1)]
        if b == info['n'] - 1:
            kinds[-1] = 'jamb'
        if k == 0:
            txt.append(f'{wd} slabs in the middle, keystone above')
            continue
        drop = 'half a block' if version == 'half' else 'a whole block'
        if version == 'half':
            if 'jamb' in kinds:          # the jamb column's ring block sits over the stair
                parts = f'{wd} blocks, a deepslate stair under the outer one'
            else:
                parts = f'{wd} blocks' if kinds[0] == 'block' else f'{wd} slabs'
        else:
            names = {'stair': 'stair', 'slab': 'slab', 'jamb': 'jamb stair'}
            parts = ' + '.join(names[t] for t in kinds)
        txt.append(f'{wd}: {parts}, {drop} lower')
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
        runs = ', '.join(str(MIDDLE if k == 0 else b - a + 1) for k, a, b in run_spans(info))
        labs.append(L(f'{NAME[v]} ({runs}, stair at the jamb)',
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
           title='Arch runs: the 17-wide arch built as level runs from the crown',
           note='Top to bottom: the study\'s slabs only (reference), Derek\'s runs (3 slabs, 3 blocks, 2 slabs, '
                '2 blocks, each run half a block lower, a deepslate stair at each jamb), the same runs a whole '
                'block lower each. Same crown and springing line; columns numbered across the opening.',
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
    labs.append(L('Stone-brick blocks and slabs across the soffit',
                  (x + 0.5, h['top'][x], S.DEPTH / 2), 'left'))
    x = h['x0']
    labs.append(L('Stair at the jamb (deepslate on the faces)', (x + 0.5, h['top'][x] - 0.5, 0), 'left'))
    wh = out['whole']
    x = wh['x0'] + wh['n'] - 1 - 6
    labs.append(L('Stair at the head of each run', (x + 0.5, wh['top'][x] - 0.5, S.DEPTH / 2), 'right'))
    render(w, iso('front-left', yaw=S.ISO_YAW, pitch=S.ISO_PITCH), f'{OUT}/{P}_iso.png', style=style,
           scale=SC_ISO, title='Arch runs: the two run versions from below, the soffits',
           note='Left: Derek\'s runs, half a block lower each run. Right: the same runs a whole block lower each.',
           labels=labs)


if __name__ == '__main__':
    main()
