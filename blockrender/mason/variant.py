"""A material variant: one building file built again with its blocks swapped.

A variant is a small TOML file beside the building it varies,
`<name>.variant.toml`:

    of = "cottage.mason.yaml"                  # the building, from this folder
    swap = { "oak planks" = "spruce planks", "cobblestone" = "mossy cobblestone" }
    title = "Cottage, spruce and mossy cobblestone"
    files = { iso = "cottage_spruce_iso" }     # keep an old picture's name

`of` names the building file (the source every variant shares, edited
once); `swap` maps each block to what it becomes, after the file's own
`swap:` line, as `--swap` does on the command line (swap.py): the stairs,
slabs, walls, doors and the rest made of a block follow it. A `[[within]]`
table gives a box (`box = { x = [5, 10], y = [-1, -1], z = [7, 10] }`,
inclusive, in the site's frame) its own swaps in place of the variant's:
`swap = {}` keeps the blocks there as the building has them, `swap = {
"dark oak" = "pale oak" }` turns them to that instead. Every other
key is a sidecar key (load.KEYS): the variant's pictures take the
building's own sidecar (`cottage.mason.toml`: its views, labels, cuts,
placement), then the variant's keys over it, but never the building's
`name`, `title` or `files`, which are the building's own pictures; so a
variant's pictures are out/<name>_<view>.png from the folder's
`mason.toml` name pattern with the variant's stem ('cottage_spruce'),
unless it says `name`.

A `[house]` table says some of the house's lines again, in Mason's
words, each in place of the building's own line (or added, when it has
none): `roof = "gable, not steep, flush at the sides, eaves on stone brick
corbels"`, `plinth = "cobblestone, at the back and sides"`. It is for a
variant that dresses the same building (a plinth, buttresses, corbelled
eaves), every other line still the building's. A word said again and
again takes its number: `"tower 3"` says the third tower again, `"tower 8"`
on a ring of seven adds one (a city's copy of a ward's ring with a gate
tower in it, which the city stamps; scenes/jarngard/ward2/). A variant that changes the
shape (a taller tower, a round lighthouse for a square one) is its own
building file, not a variant: a `.mason.yaml` of its own, which may say
`builds_on` in its sidecar so its pictures label only what it changes.

`build` reads a variant as it reads a building file (load.LOADERS), and a
folder's variants are built with its buildings (load.sources).
"""
import os
import tomllib

from .reading import MasonError

ENDING = '.variant.toml'
OWN = {'of', 'swap', 'within', 'house'}                  # the variant's own keys; the rest are sidecar keys
NOT_INHERITED = {'name', 'title', 'files'}   # the building's own pictures' names, never a variant's
EXAMPLE = 'of = "cottage.mason.yaml"\nswap = { "oak planks" = "spruce planks" }'
HOUSE = '[house]\nplinth = "cobblestone, at the back and sides"'
WITHIN = '[[within]]\nbox = { x = [5, 10], y = [-1, -1], z = [7, 10] }\nswap = {}'


def read(path):
    """The variant file at `path` -> its keys, `of` made absolute and
    `swap` made the 'old=new' strings compile_file takes."""
    try:
        with open(path, 'rb') as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise MasonError(f'{path}: {e}') from None
    except OSError as e:
        raise MasonError(f'{path}: {e.strerror}') from None
    if not isinstance(data.get('of'), str):
        raise MasonError(f"{path}: a variant names the building it varies and its swaps, like\n{EXAMPLE}")
    of = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(path)), data['of']))
    if not os.path.isfile(of):
        raise MasonError(f"{path}: of = {data['of']!r}: no such file beside it")
    if of.endswith(ENDING):
        raise MasonError(f"{path}: of = {data['of']!r}: a variant varies a building file, not another variant")
    swap = data.get('swap', {})
    if not isinstance(swap, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in swap.items()):
        raise MasonError(f"{path}: swap maps each block to what it becomes, like swap = "
                         f"{{ \"oak planks\" = \"spruce planks\" }}")
    within = []
    for k, part in enumerate(data.get('within', []), 1):   # [[within]]: a box with swaps of its own
        bx, sw = part.get('box') if isinstance(part, dict) else None, part.get('swap', {}) if isinstance(part, dict) else None
        if not isinstance(bx, dict) or not bx or not set(bx) <= set('xyz') or not isinstance(sw, dict) or \
                not all(isinstance(v, list) and len(v) == 2 and all(isinstance(i, int) for i in v) for v in bx.values()):
            raise MasonError(f"{path}: within #{k}: a box and its own swaps, like\n{WITHIN}")
        within.append(({a: tuple(v) for a, v in bx.items()}, tuple(f'{old}={new}' for old, new in sw.items())))
    house = data.get('house', {})
    from .words import REPEATS, WORDS
    if not isinstance(house, dict) or not all(isinstance(v, str) for v in house.values()):
        raise MasonError(f"{path}: [house] says the house's lines again, each a word and its words, like\n{HOUSE}")
    for word in house:
        base, _, k = word.rpartition(' ')
        if word not in WORDS and not (k.isdigit() and base in REPEATS):   # 'tower 8': a wall run's eighth tower
            raise MasonError(f"{path}: [house] {word}: Mason has no word '{word}'")
    return dict(data, of=of, swap=tuple(f'{old}={new}' for old, new in swap.items()), within=tuple(within),
                house=tuple(house.items()))


def sidecar_keys(path):
    """The variant's keys that are sidecar keys (not `of` or `swap`)."""
    return {k: v for k, v in read(path).items() if k not in OWN}


def compile_variant(path):
    """The Build of the variant at `path`: its building compiled with its swaps."""
    from .compiler import compile_file
    v = read(path)
    try:
        return compile_file(v['of'], v['swap'], v['within'], v['house'])
    except MasonError as e:
        raise MasonError(f'{path} (a variant of {os.path.basename(v["of"])}): {e}') from None
