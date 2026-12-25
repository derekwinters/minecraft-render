"""Arch text: a flat front-view arch drawing defined in a short text file.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_text.py

    out/arch_text_<name>.png   each arches/<name>.arch alone, front elevation
    out/arch_text_runs_17.png  the 17-wide files stacked: arch_17_final (Derek's final
                               arch, the lead row), then runs_reference, runs_gentle and
                               runs_steep (the earlier rows of arch_runs_17.png)

Derek: "I want a way to use mason, or maybe a new system, to define these 2D renders
as well." The format (one fact per line, `word: value`), for Derek's final arch
(arch_runs.py):

    arch: 17 wide
    ring: diorite
    wall: stone bricks
    keystone: chiseled, above 9
    8-10: slab
    6-7: block, down 1/2
    4-5: slab, down 1/2
    3: stair, down 1/2
    2: stair, down 1
    1: stair, down 3

`arch: N wide` numbers the opening's columns 1..N left to right. Each run line gives
the piece under the ring for those columns, crown outward, and how far its underside
is below the run inside it (`down`; the crown run sits under the keystone row). The
right half mirrors the left (column c is column N+1-c) unless `mirror: off`. Pieces:
`slab` (a top slab, its underside half a block under the ring), `block` (the ring
itself, nothing under it) and `stair` (an upside-down stair facing into the opening;
its underside is its lower, outer half, and the run outside it measures from there).
The full description is in README.md ("Arch drawings from text"). The builder is
arch_runs.soffit_piece, so a file draws exactly what the hand-coded arches draw.
"""
import os
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                        # noqa: E402
import arch_runs as R                                       # noqa: E402
import arch_smoothing as S                                  # noqa: E402
from arch_bridge import OUT, style                          # noqa: E402
from blockrender import World, render, ortho, L             # noqa: E402
from blockrender.palette import PALETTE                     # noqa: E402

P = 'arch_text'
ARCHES = os.path.join(HERE, 'arches')     # the .arch files this scene renders

# ---------------------------------------------------------------- defaults
RING = 'polished diorite'                 # COUNT (K): the bridge's voussoir ring
WALL = 'stone bricks'                     # COUNT (K): the spandrel, weathered as on the bridge
JAMB = 'deepslate bricks'                 # COUNT (K): the springers' deepslate brick
KEYSTONE = 'chiseled'                     # COUNT (K): chiseled stone bricks
KEY_ROW = S.CROWN_TOP + 1                 # COUNT (S): y=69, the keystone row (the crown's ring)
RISE = KEY_ROW - R.SPRING                 # COUNT (S): 6, keystone row above the springing line y=63

# ---------------------------------------------------------------- views
SC_FRONT = 40                             # ESTIMATE (view only): px per block, as arch_runs_17
ROW_GAP = 3                               # ESTIMATE (view only): empty rows between stacked arches
SHEET = ('arch_17_final', 'runs_reference', 'runs_gentle', 'runs_steep')   # COUNT: Derek's final arch
                                          # first, then arch_runs_17's earlier rows, top to bottom


class ArchTextError(ValueError):
    """A problem in an .arch file; the message names the file and line."""


@dataclass
class Run:
    line: int                             # line number in the file (1-based)
    cols: tuple                           # columns (1..N), sorted, mirrors included
    ranges: tuple                         # contiguous (first, last) ranges, mirrors included
    piece: str                            # 'slab', 'block' or 'stair'
    down: Fraction                        # below the run inside it (negative: up)
    text: str                             # the columns as written


@dataclass
class ArchSpec:
    name: str
    width: int
    runs: list
    ring: str = RING
    wall: str = WALL
    jamb: str = JAMB
    keystone: str = KEYSTONE              # '' for none
    key_cols: tuple = ()                  # 1-based; default the middle column
    title: str = ''
    mirror: bool = True
    rise: int = RISE
    jamb_faces_only: bool = False         # jamb pieces on the faces only, open between
    bots: list = field(default_factory=list)      # per column (left half, right half) underside
    lows: dict = field(default_factory=dict)      # run index -> its lowest underside


# ---------------------------------------------------------------- words
PIECES = {'slab': 'slab', 'slabs': 'slab', 'top slab': 'slab', 'top slabs': 'slab',
          'block': 'block', 'blocks': 'block', 'full block': 'block',
          'stair': 'stair', 'stairs': 'stair', 'upside-down stair': 'stair',
          'upside down stair': 'stair'}
WORDS = ('arch', 'ring', 'wall', 'jamb', 'keystone', 'title', 'mirror', 'rise')
NUMBER_WORDS = {'zero': 0, 'none': 0, 'one': 1, 'a': 1, 'a block': 1, 'two': 2, 'three': 3,
                'four': 4, 'half': Fraction(1, 2), 'a half': Fraction(1, 2),
                'half a block': Fraction(1, 2), 'one and a half': Fraction(3, 2)}
RING_ALIASES = {'diorite': 'polished diorite', 'andesite': 'polished andesite',
                'granite': 'polished granite'}   # the bridge's arches use the polished stones


def _err(name, line, msg):
    raise ArchTextError(f'{name}, line {line}: {msg}' if line else f'{name}: {msg}')


def parse_amount(text):
    """'1/2', 'half', '1', '1 1/2', '1.5', '1½', '2 blocks' -> Fraction; None if not one."""
    t = text.strip().lower().replace('\u00bd', ' 1/2').replace('-', ' ')
    t = re.sub(r'\s+(blocks?|lower|higher)$', '', t).strip()
    t = re.sub(r'\s+', ' ', t)
    if t in NUMBER_WORDS:
        return Fraction(NUMBER_WORDS[t])
    m = re.fullmatch(r'(\d+)(?: (\d+)/(\d+))?', t) or re.fullmatch(r'()(\d+)/(\d+)', t)
    if m:
        whole, a, b = m.groups()
        v = Fraction(int(whole)) if whole else Fraction(0)
        if a is not None:
            if int(b) == 0:
                return None
            v += Fraction(int(a), int(b))
        return v
    m = re.fullmatch(r'\d*\.\d+|\d+\.', t)
    if m:
        return Fraction(t)
    return None


def amount_text(v):
    """Fraction -> '½', '1', '1½'."""
    whole, half = int(v), v - int(v)
    s = '' if (whole == 0 and half) else str(whole)
    return s + ('\u00bd' if half == Fraction(1, 2) else (str(half) if half else ''))


def _names(base):
    """Block, slab and stairs names for a material: polished_diorite ->
    (polished_diorite, polished_diorite_slab, polished_diorite_stairs);
    stone_bricks -> (stone_bricks, stone_brick_slab, stone_brick_stairs)."""
    stem = base[:-1] if base.endswith(('bricks', 'tiles')) else base
    try:
        from blockrender.palette import stairs_for
        stairs = stairs_for(base)
    except KeyError:
        stairs = stem + '_stairs'
    return base, stem + '_slab', stairs


def material(name, line, word, words, need_shapes=True, prefix=None):
    """Resolve a plain material name to a palette block ('stone bricks' -> stone_bricks).
    need_shapes: the slab and stairs must exist too. prefix: try '<word>_<prefix>' as
    well ('chiseled' with the stone-brick wall -> chiseled_stone_bricks)."""
    t = words.strip().lower()
    t = RING_ALIASES.get(t, t) if word == 'ring' else t
    base = re.sub(r'[\s-]+', '_', t)
    cands = [base, base + 's', 'polished_' + base]
    if prefix:
        cands.append(f'{base}_{prefix}')
    for c in cands:
        if c not in PALETTE:
            continue
        if not need_shapes or all(n in PALETTE for n in _names(c)[1:]):
            return c
    want = ' with a slab and stairs' if need_shapes else ''
    _err(name, line, f'"{word}: {words}" is not a block in the palette{want} '
                     f'(try a name like "stone bricks" or "polished diorite")')


RANGE = re.compile(r'^\s*(\d+)\s*(?:[-\u2013]\s*(\d+))?\s*$')


def _parse_ranges(name, line, key, width):
    """'6-7, 11-12' or '6-7 / 11-12' -> [(6, 7), (11, 12)]."""
    out = []
    for part in re.split(r'[,/]', key):
        m = RANGE.match(part)
        if not m:
            _err(name, line, f'"{part.strip()}" is not a column or range like 6-7')
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if a > b:
            a, b = b, a
        if a < 1 or b > width:
            _err(name, line, f'column {b if b > width else a} is outside the opening (1-{width})')
        out.append((a, b))
    return out


def _contiguous(cols):
    out = []
    for c in sorted(cols):
        if out and out[-1][1] == c - 1:
            out[-1] = (out[-1][0], c)
        else:
            out.append((c, c))
    return tuple(out)


def parse(text, name='<text>'):
    """Read an .arch file's text into an ArchSpec with each column's soffit worked
    out (spec.bots). Raises ArchTextError naming the line for any problem."""
    facts, raw_runs = {}, []
    for no, raw in enumerate(text.splitlines(), 1):
        ln = raw.split('#', 1)[0].strip()
        if not ln:
            continue
        if ':' not in ln:
            _err(name, no, f'"{ln}" has no colon; write "word: value"')
        key, val = (s.strip() for s in ln.split(':', 1))
        k = key.lower()
        if re.match(r'^[\d\s,/\-\u2013]+$', k):
            raw_runs.append((no, key, val))
        elif k in WORDS:
            if k in facts:
                _err(name, no, f'"{k}" is given twice (also on line {facts[k][0]})')
            facts[k] = (no, val)
        else:
            _err(name, no, f'unknown word "{key}" (known: {", ".join(WORDS)}, or columns like "6-7")')
    if 'arch' not in facts:
        _err(name, 0, 'no "arch: N wide" line')
    no, val = facts['arch']
    m = re.fullmatch(r'(\d+)(?:\s+(?:wide|columns?|blocks?(?: wide)?))?', val.strip().lower())
    if not m or int(m.group(1)) < 1:
        _err(name, no, f'"arch: {val}" should be the opening\'s width, like "arch: 17 wide"')
    n = int(m.group(1))
    spec = ArchSpec(name=name, width=n, runs=[])
    if 'mirror' in facts:
        no, val = facts['mirror']
        v = val.strip().lower()
        if v not in ('on', 'off', 'yes', 'no'):
            _err(name, no, f'"mirror: {val}" should be on or off')
        spec.mirror = v in ('on', 'yes')
    if 'title' in facts:
        spec.title = facts['title'][1]
    if 'rise' in facts:
        no, val = facts['rise']
        if not re.fullmatch(r'\d+', val.strip()):
            _err(name, no, f'"rise: {val}" should be whole rows, like "rise: 6"')
        spec.rise = int(val)
    rno, rval = facts.get('ring', (0, RING))
    spec.ring = material(name, rno, 'ring', rval)
    wno, wval = facts.get('wall', (0, WALL))
    spec.wall = material(name, wno, 'wall', wval)
    jno, jval = facts.get('jamb', (0, JAMB))
    jparts = [p.strip() for p in jval.split(',')]
    jval = jparts[0]
    for p in jparts[1:]:
        if re.sub(r'\s+', ' ', p.lower()) not in ('faces only', 'on the faces only', 'faces'):
            _err(name, jno, f'"{p}" in the jamb line; the only extra word is "faces only"')
        spec.jamb_faces_only = True
    spec.jamb = spec.ring if jval.strip().lower() in ('ring', 'same', 'none') else \
        material(name, jno, 'jamb', jval)
    kno, kval = facts.get('keystone', (0, KEYSTONE))
    parts = [p.strip() for p in kval.split(',')]
    spec.key_cols = (n // 2 + 1,)          # arch_runs: the column right of centre on an even arch
    if parts[0].lower() in ('none', 'no', 'off'):
        spec.keystone = ''
    else:
        spec.keystone = material(name, kno, 'keystone', parts[0], need_shapes=False, prefix=spec.wall)
        for p in parts[1:]:
            mm = re.fullmatch(r'(?:above|over)\s+(.+)', p.lower())
            if not mm:
                _err(name, kno, f'"{p}" in the keystone line; write e.g. "keystone: chiseled, above 9"')
            spec.key_cols = tuple(c for a, b in _parse_ranges(name, kno, mm.group(1), n)
                                  for c in range(a, b + 1))

    # the run lines
    if not raw_runs:
        _err(name, 0, 'no run lines (like "8-10: slab")')
    seen = {}
    for no, key, val in raw_runs:
        parts = [p.strip() for p in val.split(',')]
        piece = PIECES.get(re.sub(r'\s+', ' ', parts[0].lower()))
        if piece is None:
            _err(name, no, f'unknown piece "{parts[0]}" (slab, block or stair)')
        down = Fraction(0)
        for p in parts[1:]:
            mm = re.fullmatch(r'(down|up|lower|higher)\s+(.+)', p.lower())
            if not mm:
                _err(name, no, f'"{p}": write "down 1/2", "down 1", "down 1 1/2" after the piece')
            v = parse_amount(mm.group(2))
            if v is None:
                _err(name, no, f'"{mm.group(2)}" is not an amount (1/2, 1, 1 1/2, 1.5, half)')
            if v * 2 != int(v * 2):
                _err(name, no, f'"{mm.group(2)}" is not a whole or half block')
            down = v if mm.group(1) in ('down', 'lower') else -v
        ranges = _parse_ranges(name, no, key, n)
        cols = set()
        for a, b in ranges:
            for c in range(a, b + 1):
                if c in cols:
                    _err(name, no, f'column {c} is listed twice in "{key}"')
                cols.add(c)
        if spec.mirror:
            mir = {n + 1 - c for c in cols}
            left = {c for c in cols if c <= n + 1 - c}
            right = cols - left
            if left and right and cols != cols | mir:
                miss = sorted((cols | mir) - cols)
                _err(name, no, f'"{key}" is not mirrored about the middle: '
                               f'missing column{"s" if len(miss) > 1 else ""} {_cols_text(miss)}')
            cols |= mir
        for c in sorted(cols):
            if c in seen:
                _err(name, no, f'column {c} is already given on line {seen[c]}')
            seen[c] = no
        spec.runs.append(Run(no, tuple(sorted(cols)), _contiguous(cols), piece, down, key))
    missing = [c for c in range(1, n + 1) if c not in seen]
    if missing:
        hint = '' if spec.mirror else ' (mirror is off, so give both sides)'
        _err(name, 0, f'no run line gives column{"s" if len(missing) > 1 else ""} '
                      f'{_cols_text(missing)}{hint}')
    _levels(spec)
    return spec


def _cols_text(cols):
    return ', '.join(f'{a}' if a == b else f'{a}-{b}' for a, b in _contiguous(cols))


def _levels(spec):
    """Each column's soffit underside (left half, right half), y. The first run line
    is the crown, under the keystone row; every other run's range measures `down`
    from the column just inside it (toward the crown), at that run's lowest point."""
    n, name = spec.width, spec.name
    crown = spec.runs[0]
    lo, hi = crown.cols[0], crown.cols[-1]
    if len(crown.ranges) != 1:
        _err(name, crown.line, f'the crown run (the first run line) must be one block of columns, '
                               f'not "{crown.text}"')
    if crown.piece == 'stair':
        _err(name, crown.line, 'the crown run (the first run line) cannot be a stair')
    if crown.down:
        _err(name, crown.line, 'the crown run (the first run line) has nothing inside it to be '
                               'lower than; leave out "down"')
    low = {}                                  # column -> lowest underside
    bots = [None] * n
    for c in crown.cols:
        u = KEY_ROW - (Fraction(1, 2) if crown.piece == 'slab' else 0)
        bots[c - 1] = (u, u)
        low[c] = u
    spec.lows[0] = KEY_ROW - (Fraction(1, 2) if crown.piece == 'slab' else 0)
    for k, run in enumerate(spec.runs[1:], 1):
        lows = []
        for a, b in run.ranges:
            if b < lo:
                inner, outer_left = b + 1, True
            elif a > hi:
                inner, outer_left = a - 1, False
            else:
                _err(name, run.line, f'columns {a}-{b} overlap the crown run\'s middle; '
                                     f'write run lines from the crown outward')
            if inner not in low:
                _err(name, run.line, f'column {inner}, just inside {a if b < lo else b}, has no run '
                                     f'above this line; write run lines from the crown outward')
            u = low[inner] - run.down
            if run.piece == 'slab' and u.denominator != 2:
                _err(name, run.line, f'a slab\'s underside sits half a block under a row; "down '
                                     f'{amount_text(run.down)}" puts it on a whole row (try a block, '
                                     f'or another half block)')
            if run.piece in ('block', 'stair') and u.denominator != 1:
                _err(name, run.line, f'a {run.piece}\'s underside sits on a whole row; "down '
                                     f'{amount_text(run.down)}" puts it half a block off (try a slab, '
                                     f'or another half block)')
            for c in range(a, b + 1):
                if run.piece == 'stair':      # the outer (lower) half away from the crown
                    pair = (u, u + Fraction(1, 2)) if outer_left else (u + Fraction(1, 2), u)
                else:
                    pair = (u, u)
                bots[c - 1] = pair
                low[c] = u
            lows.append(u)
        spec.lows[k] = min(lows)
    spring = KEY_ROW - spec.rise
    for i, (a, b) in enumerate(bots):
        if min(a, b) < spring:
            run = next(r for r in spec.runs if i + 1 in r.cols)
            _err(name, run.line, f'column {i + 1} reaches below the springing line '
                                 f'({spec.rise} rows under the keystone row); raise it or add "rise:"')
        if max(a, b) > KEY_ROW:
            run = next(r for r in spec.runs if i + 1 in r.cols)
            _err(name, run.line, f'column {i + 1} rises above the keystone row')
    spec.bots = [(float(a), float(b)) for a, b in bots]


def load(path):
    with open(path, encoding='utf-8') as f:
        return parse(f.read(), os.path.basename(path))


# ---------------------------------------------------------------- the builder
def _wall_fn(name):
    if name == K.PALETTE['wall']:
        return K._wall                         # the bridge's weathered stone bricks
    return lambda w, x, y, z: w.put(x, y, z, name)


def materials(spec):
    """arch_runs.soffit_piece's materials for this file."""
    ring, ring_slab, ring_stairs = _names(spec.ring)
    _, wall_slab, wall_stairs = _names(spec.wall)
    _, jamb_slab, jamb_stairs = _names(spec.jamb)
    return dict(wall=_wall_fn(spec.wall), ring=ring, keystone=spec.keystone or None,
                face_slab=ring_slab, face_stairs=ring_stairs,
                soffit_slab=wall_slab, soffit_stairs=wall_stairs,
                jamb_slab=jamb_slab, jamb_stairs=jamb_stairs,
                jamb_through=not spec.jamb_faces_only)


def build(w, spec, x0=S.SIDE, dy=0):
    """Draw the file's arch in the study's piece of spandrel (arch_runs.soffit_piece);
    x0 = the first open column, dy shifts it up. Returns info (with the spec)."""
    info = R.soffit_piece(w, x0, spec.bots, dy=dy, spring=KEY_ROW - spec.rise,
                          mats=materials(spec), key_cols=[c - 1 for c in spec.key_cols])
    info['spec'] = spec
    return info


# ---------------------------------------------------------------- labels
def _pretty(name):
    return name.replace('_', ' ')


def cols_label(run):
    """'8–10', '6–7 / 11–12', '3 / 15'."""
    return ' / '.join(f'{a}' if a == b else f'{a}\u2013{b}' for a, b in run.ranges)


def run_label(spec, k):
    """'8–10 slab, keystone above 9', '6–7 / 11–12 block, half a block lower'."""
    run, n = spec.runs[k], spec.width
    piece = run.piece
    ends = {1, n} & set(run.cols)
    if ends and piece in ('slab', 'stair') and spec.jamb != spec.ring:
        piece = f'jamb {piece}'
    txt = f'{cols_label(run)} {piece}'
    if k:
        d = run.down
        if d == 0:
            txt += ', level with the run inside'
        else:
            word = 'lower' if d > 0 else 'higher'
            a = abs(d)
            amt = {Fraction(1, 2): 'half a block', Fraction(1): 'a block'}.get(
                a, f'{amount_text(a)} blocks')
            txt += f', {amt} {word}'
    if spec.keystone and set(spec.key_cols) & set(run.cols):
        txt += f', keystone above {"/".join(str(c) for c in spec.key_cols)}'
    return txt


def labels(info, z=0, title=True):
    """A title at the top left of the arch, then one label per run line: the inner
    half of the lines (the crown first) on the right at their right-hand outer
    column, the outer half on the left at their left-hand outer column."""
    spec, x0, dy = info['spec'], info['x0'], info['dy']
    labs = []
    if title:
        labs.append(L(spec.title or _pretty(os.path.splitext(spec.name)[0]),
                      (info['xa'] + 0.5, info['yhi'] - 0.5, z), 'left'))
    nr = len(spec.runs)
    split = (nr + 1) // 2
    for k, run in enumerate(spec.runs):
        right = k < split
        if k == 0:
            c = run.cols[len(run.cols) // 2] if not right else run.cols[-1]
            c = spec.key_cols[-1] if spec.keystone and right and spec.mirror else c
        else:
            c = run.cols[-1] if right else run.cols[0]
        x = x0 + c - 1
        bot = min(spec.bots[c - 1])
        labs.append(L(run_label(spec, k), (x + 0.5, bot + dy - 0.25, z), 'right' if right else 'left'))
    return labs


def _ruler(x0, n):
    return dict(ruler=True, grid=True,
                ruler_hfmt=lambda x: str(x - x0 + 1) if 0 <= x - x0 < n else '',
                ruler_hmap=lambda x: x - x0 + 1,
                ruler_htitle=f'column across the {n}-wide opening',
                ruler_vfmt=lambda y: '', ruler_vtitle=' ')


def files(folder=ARCHES):
    return sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.arch'))


def render_one(path):
    spec = load(path)
    stem = os.path.splitext(os.path.basename(path))[0]
    w = World()
    info = build(w, spec)
    render(w, ortho('front'), f'{OUT}/{P}_{stem}.png', style=style, scale=SC_FRONT,
           title=f'Arch from text: arches/{stem}.arch',
           note=f'{spec.width} wide; ring {_pretty(spec.ring)}, wall {_pretty(spec.wall)}, '
                f'jambs {_pretty(spec.jamb)}; each label is one run line of the file, the right half '
                f'mirrored' + ('' if spec.mirror else ' (mirror off: every column given)') + '.',
           labels=labels(info), **_ruler(info['x0'], spec.width))
    return spec


def sheet(names=SHEET, folder=ARCHES):
    """The files stacked top to bottom (SHEET: Derek's final arch first)."""
    w, out, dy = World(), [], 0
    for nm in names:
        spec = load(os.path.join(folder, nm + '.arch'))
        info = build(w, spec, dy=dy)
        out.append(info)
        dy -= (info['yhi'] - info['ylo'] + 1) + ROW_GAP
    return w, out


def main():
    os.makedirs(OUT, exist_ok=True)
    for path in files():
        render_one(path)
    w, out = sheet()
    labs = [lab for info in out for lab in labels(info)]
    x0 = out[0]['x0']
    n = out[0]['spec'].width
    render(w, ortho('front'), f'{OUT}/{P}_runs_17.png', style=style, scale=SC_FRONT,
           title='Arch runs from text: Derek\'s final arch, then the reference, gentle and steep',
           note='Each arch drawn from its .arch file; each label is one run line (crown outward, the '
                'right half mirrored). Top: arches/arch_17_final, Derek\'s final arch, block for block '
                'arch_runs.py. Below: runs_reference (the study\'s slabs only), runs_gentle and '
                'runs_steep (the two earlier stair endings).',
           labels=labs, **_ruler(x0, n))


if __name__ == '__main__':
    main()
