"""The word `theme:`: a whole look, set in one line.

`theme: greymantle` reads the file greymantle.theme: Mason lines that say
what each part is made of, such as

    walls: stone bricks, cobblestone at the foot
    corners: dark oak logs
    roof: deepslate tiles

A theme gives blocks, never parts: its `roof:` line says what a roof is
made of, but a house gets a roof only from a `roof:` line of its own. A
block the house's file names wins over the theme's, part by part
(`roof: hip` takes the theme's block; `roof: hip, oak` is oak). A part the
theme leaves out is plain's, and a file without `theme:` is built in plain
(themes/plain.theme), Mason's own blocks.

A theme line may also say how its part looks: the mark `weathered` on the
walls line (MARKS), and a pitch on the roof line (`roof: deepslate tiles,
pitch steep`: low, normal or steep, as roof.py reads it), every sloping
roof's pitch where the house's line says none (a `pitch low` only on a hip
or gable; a shed keeps the normal pitch). The house's own line wins here
too: `walls: not weathered` turns a theme's mark off, and `roof: gable,
pitch normal` is the normal pitch under a steep theme.

Mason looks for <name>.theme in the house file's own folder, then in each
style's folder (scenes/<style>/), then in themes/ here.

A theme file may start from another theme: `theme: seaside` in it reads
seaside first (in place of plain), and its own lines win over seaside's.
It may also swap blocks (`swap: white concrete with pale oak`, swap.py):
the swaps change every block the theme gives, the one it starts from
included, once its own lines are read.
"""
import glob
import os
import re

from .doors import door_block
from .foundation import read_theme_foundation
from .reading import _block, _err, _flag, _hint, _phrases, _stair_block
from .roof import read_pitch, roof_block
from .swap import read_swap, swap_blocks, swapped_text
from .walls import STANDING_OUT, WEATHERED, read_floor, read_walls
from .windows import window_block

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
PLACES = (os.path.join(ROOT, 'scenes', '*'), os.path.join(HERE, 'themes'))
LOOKS = {                 # the words a theme can set, in the order of the word table, and how each is read
    'stairs': _stair_block,
    'foundation': read_theme_foundation,   # 'cobblestone': what a raised box stands on
    'walls': read_walls,
    'corners': _block,
    'floor': read_floor,
    'door': door_block,
    'patio': _block,
    'balcony': _block,
    'windows': window_block,
    'trim': _block,
    'roof': roof_block,
    'chimney': _block,
}
EXAMPLE = {'foundation': 'cobblestone', 'corners': 'oak logs', 'stairs': 'spruce', 'door': 'dark oak',
           'patio': 'spruce', 'balcony': 'spruce', 'windows': 'glass panes', 'trim': 'polished diorite',
           'roof': 'deepslate tiles', 'chimney': 'cobblestone'}   # a block for each, for messages
MARKS = {'walls': ('weathered', WEATHERED)}   # how a part looks, the one mark a theme may carry on a
                          # line; the rest of a line's marks are parts
PITCH = 'pitch'           # the theme's roof pitch: (the pitch, 'pitch steep' as written), under this key
LACKING = 'lacking'    # {block: message}: what the theme's swaps couldn't make (swap.py), a mistake if built
SPLIT = ('walls', 'floor')    # lines read part by part: the theme's upstairs stays under the file's block


def read_theme(src, n, value):
    """'greymantle' -> 'greymantle'. Which file it is comes later (find_theme)."""
    if not re.fullmatch(r'[a-z0-9_-]+', value):
        _err(src, n, f"a theme is one name, like 'theme: greymantle', not '{value}'; a block of your "
                     f"own goes on its part's line, like 'roof: gable, oak'")
    return value


def find_theme(src, n, name, folder):
    """The path of the theme called `name`: in `folder` (the house file's),
    else in a style's folder or themes/ here, where only one may have it."""
    shared = {}                                         # the style folders' themes and the library's
    for path in [p for place in PLACES for p in sorted(glob.glob(os.path.join(place, '*.theme')))]:
        shared.setdefault(os.path.basename(path)[:-6], []).append(path)
    found = {k: paths[0] for k, paths in shared.items()}
    for path in sorted(glob.glob(os.path.join(folder, '*.theme'))) if folder else []:
        found[os.path.basename(path)[:-6]] = path       # the house's own folder comes first
    if len(shared.get(name, ())) > 1 and found[name] == shared[name][0]:   # not settled by the house's folder
        _err(src, n, f"two themes are called '{name}': "
                     f"{' and '.join(os.path.relpath(p, ROOT) for p in shared[name])}; rename one")
    if name not in found:
        _err(src, n, f"there is no theme called '{name}'.{_hint(name, found)} Themes: {', '.join(sorted(found))}")
    return found[name]


def load_theme(path, within=(), later=frozenset()):
    """Read a .theme file over plain's (or over the theme its `theme:` line
    names) -> {word: (what its line says, read; as written)}. Each line is
    a Mason line for one of LOOKS, or `theme:` or `swap:`. `within` are the
    theme files that start from this one, to stop on a ring of them;
    `later` the blocks swapped after this theme's swaps (by a theme built
    on it, the house or the command line), whose later swap wins."""
    from .words import lines                            # words.py lists theme: among the words
    src = os.path.basename(path)
    with open(path, encoding='utf-8') as f:
        text = f.read()
    read = list(lines(text, src))
    said = {}
    first = next(((n, value) for n, word, value, _, name in read if word == 'swap' and not name), None)
    mine = read_swap(src, *first) if first else ()
    swaps = tuple(sw for sw in mine if sw[2] not in later)   # a later swap of the same block wins
    later = later | {sw[2] for sw in mine}
    base = next(((n, value) for n, word, value, _, name in read if word == 'theme' and not name), None)
    if base:                                            # 'theme: seaside': start from seaside's blocks
        n, value = base
        other = os.path.abspath(find_theme(src, n, read_theme(src, n, value), os.path.dirname(os.path.abspath(path))))
        if other in within + (os.path.abspath(path),):
            ring = [os.path.basename(p) for p in within + (os.path.abspath(path), other)]
            _err(src, n, f"themes can't start from each other in a ring: {' -> '.join(ring)}; "
                         f"one of them starts from plain, its 'theme:' line left out")
        got = load_theme(other, within + (os.path.abspath(path),), later)
    else:
        got = {} if src == 'plain.theme' else load_theme(os.path.join(HERE, 'themes', 'plain.theme'))
    for n, word, value, written, name in read:
        if name:
            _err(src, n, f"a theme says what parts are made of, for every building: write '{word}:', "
                         f"not '{written}:'")
        if word in ('theme', 'swap') and word in said:
            _err(src, n, f"'{word}' is already set on line {said[word]}")
        if word == 'theme':                             # read above, first
            said[word] = n
            continue
        if word == 'swap':                              # done once every line is read
            said[word] = n                              # read above, first
            continue
        if word not in LOOKS:
            _err(src, n, f"a theme says what parts are made of, and '{word}:' is not one of them. "
                         f"A theme can set: {', '.join(LOOKS)}, and start from another theme "
                         f"('theme: timber') or swap a block ('swap: oak with spruce')")
        if word in said:
            _err(src, n, f"'{word}' is already set on line {said[word]}")
        if value == 'yes':
            _err(src, n, f"a theme names the block itself, like '{word}: {EXAMPLE.get(word, 'stone bricks')}'")
        said[word] = n
        if word in MARKS:                               # 'walls: stone bricks, weathered'
            mark, names = MARKS[word]
            on, value = _flag(src, n, value, names)
            if on is not None:
                got[mark] = (on, mark if on else 'not ' + mark)
            if not value:                               # 'walls: weathered': plain's blocks, weathered
                continue
        if word == 'roof':                              # 'roof: deepslate tiles, pitch steep'
            pitch, value = read_pitch(src, n, value, 'roof: deepslate tiles, pitch steep')
            if pitch is not None:
                got[PITCH] = (pitch, f'pitch {pitch}')
            if not value:                               # 'roof: pitch steep': plain's block, steep
                continue
        if word == 'corners' and _flag(src, n, value, STANDING_OUT)[0] is not None:
            _err(src, n, "a theme gives the corners' block, and the house says what it has: "
                         "'standing out' goes in the house's own 'corners:' line")
        if word not in SPLIT and len(_phrases(value)) > 1:   # 'roof: gable, oak': the style is the house's
            more = MARKS[word][0] if word in MARKS else 'pitch steep' if word == 'roof' else ''
            mark = f" and may add '{more}'" if more else ''
            _err(src, n, f"a theme line says one block{mark}, like '{word}: {EXAMPLE[word]}"
                         f"{', ' + more if more else ''}'; the rest goes in the house's own '{word}:' line")
        look = LOOKS[word](src, n, value)
        if word == 'walls' and look[6]:
            _err(src, n, "a theme gives the walls' blocks, and the house says what it has: 'open' goes in "
                         "the house's own 'walls:' line")
        if word == 'walls' and look[9]:
            _err(src, n, "a theme gives the walls' blocks, and the house says what it has: the band at the "
                         "top goes in the house's own 'walls:' line")
        if word == 'walls' and look[10]:
            _err(src, n, "a theme gives the walls' blocks, and the house says what it has: buttresses go in the "
                         "house's own 'walls:' line")
        if word == 'walls' and look[11]:
            _err(src, n, "a theme gives the walls' blocks, and the house says what it has: a batter goes in the "
                         "house's own 'walls:' line")
        if word == 'walls' and (look[4] or look[5]):
            _err(src, n, f"a theme gives the walls' blocks, and the house says what it has: the "
                         f"{'band' if look[4] else 'posts'} go{'es' if look[4] else ''} in the house's own 'walls:' line")
        if word == 'floor' and (look[2] > 1 or look[3] is not None):
            _err(src, n, "a theme gives the floors' blocks, and the house says what it has: how thick they are "
                         "and a floor under the roof go in the house's own 'floor:' line")
        if word in SPLIT:                               # part by part: the foot alone keeps plain's walls
            look = tuple(a or b for a, b in zip(look[:3 if word == 'walls' else 2], got.get(word, ((None,) * 3,))[0]))
        got[word] = (look, value)
    if swaps:                                           # every block the theme gives, its start's too
        lacking = dict(got.get(LACKING, ({}, ''))[0])
        got = {word: (look, value) if word not in LOOKS else
               (swap_blocks(src, look, swaps, ('slab',) if word in ('roof', 'stairs') else (), lacking),
                swapped_text(value, swaps)) for word, (look, value) in got.items()}
        if lacking:
            got[LACKING] = (lacking, '')
    return got
