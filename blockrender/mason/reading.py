"""Reading a line: the helpers every word's reader shares.

A Mason line is a word, a colon, then parts split by commas (or 'and').
These helpers pull those parts apart: a block named in plain words
('stone bricks'), a number with its unit ('3 deep'), a size ('7 wide,
5 deep, 4 tall'), a place ('the left wall'), or a word that marks the
whole line ('steep', 'weathered'). Each word's own file uses them to read
its line; when something is wrong they stop with the file name, the line
number and a message saying how to write it.
"""
import difflib
import re

from ..palette import PALETTE, STAIRS_FOR

OUT = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}   # the way each wall faces
FACING = {(0, -1): '-z', (0, 1): '+z', (-1, 0): '-x', (1, 0): '+x'}


class MasonError(Exception):
    """A mistake in a Mason file, with the file name and line number."""


def _err(src, n, msg):
    raise MasonError(f'{src}:{n}: {msg}')


def _hint(word, choices):
    near = difflib.get_close_matches(word, choices, n=1)
    return f" Did you mean '{near[0]}'?" if near else ''


def _phrases(value):
    """A line's parts: split at commas, or at 'and' ('front and back')."""
    return [p.strip() for p in re.split(r',|\band\b', value) if p.strip()]


def _flag(src, n, value, words):
    """Take a mark (any of `words`) out of a line's parts, as a part of its
    own or in front of one ('steep gable'). `not` in front turns it off
    ('not steep'), over a theme's -> (True, False or None when the line
    doesn't say; the rest)."""
    found, rest = None, []
    for p in _phrases(value):
        off = p.startswith('not ')
        q = p.removeprefix('not ')
        w = max((w for w in words if q == w or q.startswith(w + ' ')), key=len, default='')   # the longest
        if w and found is not None:
            _err(src, n, f"'{words[0]}' is said twice on this line" if found != off else
                 f"the line says both '{words[0]}' and 'not {words[0]}': keep one")
        if w:
            found = not off
        rest += [q[len(w):].strip()] if w and q != w else [] if w else [p]
    return found, ', '.join(rest)


MERLONS = r'(?:with )?(?:the )?merlons? on (?:the )?(even|odd)(?: numbered)? (blocks?|columns?|rows?|squares?)(?: of the site)?'


def _merlons(src, n, value):
    """Take 'merlons on even blocks' out of a line -> (0 for the site's even
    blocks, 1 for its odd ones, 2 for its even squares (x + z even, a
    checkerboard, a merlon on every corner too), 3 for its odd squares, None
    when the line doesn't say; the rest)."""
    got, rest = None, []
    for p in _phrases(value):
        m = re.fullmatch(MERLONS, p)
        if m and got is not None:
            _err(src, n, f"'{p}': say once which blocks the merlons stand on")
        if m:
            got = 2 if m[2].startswith('square') and m[1] == 'even' else 3 if m[2].startswith('square') \
                else 0 if m[1] == 'even' else 1
        else:
            rest.append(p)
    return got, ', '.join(rest)


COPING = r'(?:with |under )?(?:an? )?(?:(.+?) )?coping(?: (?:of|in) (.+))?|coped(?: (?:with|in) (.+))?'


def _coping(src, n, value):
    """Take a coping out of a line: 'polished diorite coping', 'coping',
    'coped with polished diorite' -> (its block, 'yes' for the walls' own,
    '' when the line doesn't say; the rest of the line)."""
    got, rest = '', []
    for p in _phrases(value):
        m = re.fullmatch(COPING, p)
        if not m:
            rest.append(p)
            continue
        if got:
            _err(src, n, f"'{p}': say the coping once")
        words = m[1] or m[2] or m[3]
        got = _block(src, n, words) if words else 'yes'
    return got, ', '.join(rest) if got else value


def _parapet_rows(src, n, value):
    """A parapet's height: 'parapet 2 tall', 'a 2 high parapet' -> (its
    rows, 1 when not said; the line with 'parapet' alone in its place)."""
    rows, out, said = 1, [], False
    for p in _phrases(value):
        m = re.fullmatch(r'(?:an? |with an? )?(?:parapet (\d+)(?: blocks?| rows?)? (?:tall|high)|'
                         r'(\d+)(?: blocks?| rows?)?[- ](?:tall|high) parapet)', p)
        if m:
            rows = int(m[1] or m[2])
            if not 1 <= rows <= 4:
                _err(src, n, f"'{p}': a parapet is 1 to 4 rows tall")
            p, said = 'parapet', True
        out.append(p)
    return rows, ', '.join(out) if said else value


def _no_stray_not(src, n, value, marks):
    """Stop on a 'not' left over once a line's marks are taken out: it is in
    front of something that is not one of `marks` ('not stepp')."""
    for p in _phrases(value):
        if p == 'not' or p.startswith('not '):
            _err(src, n, f"'{p}': 'not' goes in front of a mark this line can have: {', '.join(marks)}."
                         f"{_hint(p.removeprefix('not '), marks)}")


def _place(p, places):
    """'the left wall', 'left side' -> 'left' when that is one of `places`."""
    bare = re.sub(r'^the |\s(wall|side)$', '', p)
    return bare if bare in places else p


def _move(p):
    """'1 right of the middle', '2 back' -> (dx, dz) blocks along a wall; anything else -> None."""
    m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:to the\s+)?(left|right|front|back)'
                     r'(?:\s+of(?:\s+the)?\s+(?:middle|centre|center))?', p)
    return m and (OUT[m[2]][0] * int(m[1]), OUT[m[2]][1] * int(m[1]))


def _spot(p):
    """'the left wall' -> 'left'; 'right back corner' -> 'back right'; anything else -> None."""
    words = set(p.replace('-', ' ').split()) - {'the', 'corner', 'wall', 'side'}
    if len(words) == 1 and words <= set(OUT):           # the middle of a wall
        return words.pop()
    if len(words) == 2 and words <= set(OUT) and len(words & {'front', 'back'}) == 1:
        return ' '.join(sorted(words, key=['front', 'back', 'left', 'right'].index))
    return None


def _parts(src, n, value, read, example):
    """Split a line into its parts, in any order: one that `read` knows (it
    returns None for anything else) and a block, in plain words. Either may
    be left out (None). Anything more is a mistake; `example` shows the line."""
    known, block = None, None
    for p in _phrases(value):
        got = read(p)
        if got is not None and known is None:
            known = got
        elif got is None and block is None:
            block = p
        else:
            _err(src, n, f"'{p}' is extra: write it like '{example}'")
    return known, block


def _number(pattern):
    """A `read` for _parts: a phrase matching `pattern` -> its first number."""
    def read(p):
        m = re.fullmatch(pattern, p)
        return int(m[1]) if m and int(m[1]) else None
    return read


def _front(src, n, value, example, read=lambda p: None):
    """_parts of a line for a part that goes only at the front so far (a
    patio or balcony): 'front' may be written or left out."""
    parts, what = [_place(p, OUT) for p in _phrases(value)], example.split(':')[0]
    if {'back', 'left', 'right'} & set(parts):
        _err(src, n, f"a {what} can only go at the front so far: write '{what}: front'")
    return _parts(src, n, ', '.join(p for p in parts if p != 'front'), read, example)


def _block(src, n, words, default=None):
    """A block written in plain words ('stone bricks', 'oak logs', 'stone
    brick') -> its palette name. A wood alone ('oak') means its planks,
    and 'quartz' its block.
    No words: `default`."""
    if not words:
        return default
    if words.split()[0] == 'not':
        _err(src, n, f"'{words}': 'not' goes only in front of a mark, like 'walls: not weathered' "
                     f"or 'roof: gable, not steep'")
    name = '_'.join(words.split())
    for guess in (name, name.removesuffix('s'), name + 's', name + '_planks', name + '_block'):
        if guess in PALETTE:
            return guess
    _err(src, n, f"there is no block called '{words}'.{_hint(name, PALETTE).replace('_', ' ')}")


def _stair_block(src, n, words):
    """A roof's or stairs' block: 'oak', 'oak stairs', 'oak slabs', 'stone
    bricks' -> a stairs block."""
    name = re.sub(r'_slabs?$', '_stairs', '_'.join(words.split()))
    for guess in (name, name + '_stairs', name + '_planks'):
        if guess in PALETTE and PALETTE[guess].shape == 'stairs':
            return guess
        if guess in STAIRS_FOR:
            return STAIRS_FOR[guess]
    if name in PALETTE:
        _err(src, n, f"there are no stairs or slabs of '{words}'")
    return _block(src, n, words)                 # raises, with a suggestion


def _count(word, unit, example, then=''):
    """A reader for a line that is one number, its unit optional: for
    'storeys: 2 storeys', _count('storeys', 'storey', 2) reads 2. `then` is a
    pattern for words that may follow ('tall')."""
    def read(src, n, value):
        got = _number(rf'(\d+)(\s+{unit}s?)?{then}')(value)
        if not got:
            _err(src, n, f"{word} should be how many {unit}s, like '{word}: {example}', not '{value}'")
        return got
    return read


def _sizes(src, n, value, example, words=('wide', 'deep', 'tall'), sides=()):
    """'7 wide, 5 deep, 4 tall' (any order; 'per storey' may follow 'tall'),
    with one of `sides` when given -> ({'wide': 7, ...}, side)."""
    size, side, what = {}, None, example.split(':')[0]
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)\s+([a-z]+)(\s+(per|each) storey)?', p)
        if p in sides and side is None:
            side = p
        elif m and m[2] == 'tall' and 'tall' not in words:
            _err(src, n, f"a {what} is as tall as the box: leave out '{p}'")
        elif not m or m[2] not in words or (m[3] and m[2] != 'tall') or not int(m[1]):
            _err(src, n, f"'{p}' is not a size: write it like '{example}'")
        elif m[2] in size:
            _err(src, n, f"'{m[2]}' is given twice")
        else:
            size[m[2]] = int(m[1])
    missing = [f'how {k}' for k in words if k not in size] + (['which side'] if sides and not side else [])
    if missing:
        _err(src, n, f"say {' and '.join(missing)} the {what} is, like '{example}'")
    return size, side
