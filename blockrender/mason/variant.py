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
slabs, walls, doors and the rest made of a block follow it. Every other
key is a sidecar key (load.KEYS): the variant's pictures take the
building's own sidecar (`cottage.mason.toml`: its views, labels, cuts,
placement), then the variant's keys over it, but never the building's
`name`, `title` or `files`, which are the building's own pictures; so a
variant's pictures are out/<name>_<view>.png from the folder's
`mason.toml` name pattern with the variant's stem ('cottage_spruce'),
unless it says `name`.

A variant that changes the shape (a taller tower, a round lighthouse
for a square one) is its own building file, not a variant: a
`.mason.yaml` of its own, which may say `builds_on` in its sidecar so its
pictures label only what it changes.

`build` reads a variant as it reads a building file (load.LOADERS), and a
folder's variants are built with its buildings (load.sources).
"""
import os
import tomllib

from .reading import MasonError

ENDING = '.variant.toml'
OWN = {'of', 'swap'}                  # the variant's own keys; the rest are sidecar keys
NOT_INHERITED = {'name', 'title', 'files'}   # the building's own pictures' names, never a variant's
EXAMPLE = 'of = "cottage.mason.yaml"\nswap = { "oak planks" = "spruce planks" }'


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
    return dict(data, of=of, swap=tuple(f'{old}={new}' for old, new in swap.items()))


def sidecar_keys(path):
    """The variant's keys that are sidecar keys (not `of` or `swap`)."""
    return {k: v for k, v in read(path).items() if k not in OWN}


def compile_variant(path):
    """The Build of the variant at `path`: its building compiled with its swaps."""
    from .compiler import compile_file
    v = read(path)
    try:
        return compile_file(v['of'], v['swap'])
    except MasonError as e:
        raise MasonError(f'{path} (a variant of {os.path.basename(v["of"])}): {e}') from None
