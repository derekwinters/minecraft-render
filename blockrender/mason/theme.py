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

Mason looks for <name>.theme in the house file's own folder, then in each
style's folder (scenes/<style>/), then in themes/ here.
"""
import glob
import os
import re

from .doors import door_block
from .reading import _block, _err, _hint, _phrases, _stair_block
from .roof import roof_block
from .walls import read_floor, read_walls

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = (os.path.join(HERE, '..', '..', 'scenes', '*'), os.path.join(HERE, 'themes'))
LOOKS = {                 # the words a theme can set, in the order of the word table, and how each is read
    'stairs': _stair_block,
    'raised': lambda src, n, value: _block(src, n, value.removeprefix('on ')),   # 'on cobblestone'
    'walls': read_walls,
    'corners': _block,
    'floor': read_floor,
    'door': door_block,
    'patio': _block,
    'balcony': _block,
    'windows': _block,
    'trim': _block,
    'roof': roof_block,
    'chimney': _block,
}
EXAMPLE = {'raised': 'on cobblestone', 'corners': 'oak logs', 'stairs': 'spruce', 'door': 'dark oak',
           'patio': 'spruce', 'balcony': 'spruce', 'windows': 'glass panes', 'trim': 'polished diorite',
           'roof': 'deepslate tiles', 'chimney': 'cobblestone'}   # a block for each, for messages
SPLIT = ('walls', 'floor')    # lines read part by part: the theme's upstairs stays under the file's block


def read_theme(src, n, value):
    """'greymantle' -> 'greymantle'. Which file it is comes later (find_theme)."""
    if not re.fullmatch(r'[a-z0-9_-]+', value):
        _err(src, n, f"a theme is one name, like 'theme: greymantle', not '{value}'; a block of your "
                     f"own goes on its part's line, like 'roof: gable, oak'")
    return value


def find_theme(src, n, name, folder):
    """The path of the theme called `name`: in `folder` (the house file's),
    a style's folder or themes/ here, the first found."""
    found = {}
    for place in ([folder] if folder else []) + list(PLACES):
        for path in sorted(glob.glob(os.path.join(place, '*.theme'))):
            found.setdefault(os.path.basename(path)[:-6], path)
    if name not in found:
        _err(src, n, f"there is no theme called '{name}'.{_hint(name, found)} Themes: {', '.join(sorted(found))}")
    return found[name]


def load_theme(path):
    """Read a .theme file over plain's -> {word: (what its line says, read;
    as written)}. Each line is a Mason line for one of LOOKS."""
    from .words import lines                            # words.py lists theme: among the words
    src = os.path.basename(path)
    with open(path, encoding='utf-8') as f:
        text = f.read()
    got = {} if src == 'plain.theme' else load_theme(os.path.join(HERE, 'themes', 'plain.theme'))
    said = {}
    for n, word, value, _ in lines(text, src):
        if word not in LOOKS:
            _err(src, n, f"a theme says what parts are made of, and '{word}:' is not one of them. "
                         f"A theme can set: {', '.join(LOOKS)}")
        if word in said:
            _err(src, n, f"'{word}' is already set on line {said[word]}")
        if value == 'yes':
            _err(src, n, f"a theme names the block itself, like '{word}: {EXAMPLE.get(word, 'stone bricks')}'")
        if word not in SPLIT and len(_phrases(value)) > 1:   # 'roof: gable, oak': the style is the house's
            _err(src, n, f"a theme line says one block, like '{word}: {EXAMPLE[word]}'; "
                         f"the rest goes in the house's own '{word}:' line")
        look = LOOKS[word](src, n, value)
        if word == 'walls' and look[3]:
            _err(src, n, "a theme sets blocks only: write 'weathered' in the house's own walls line")
        if word in SPLIT:                               # part by part: the foot alone keeps plain's walls
            look = tuple(a or b for a, b in zip(look[:len(look) - (word == 'walls')],
                                                got.get(word, ((None,) * 3,))[0]))
        said[word], got[word] = n, (look, value)
    return got
