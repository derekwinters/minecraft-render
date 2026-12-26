"""The word `swap:`: one block for another, everywhere it is used.

    swap: white concrete with pale oak
    swap: white concrete with pale oak, oak with spruce

A swap changes a block wherever it is used, and the blocks made from it
with it: `swap: oak with spruce` turns oak stairs, slabs, walls, fences,
fence gates, doors, trapdoors and panes into spruce ones too (each kind
both blocks have; `family`). A block that is a kind of another (`oak
stairs`) swaps alone. Swaps on one line are not chained: each maps from
the block as it was.

Weathered walls weather the new block: Mason notes each block it
weathers (walls.weather), and a swap puts the new block's weathered kind
for that place there, as if the house had been built of it.

A theme file may have a swap line too. Its swaps change only the theme's
blocks, the parts a house takes from the theme (theme.py); a theme built
on another swaps after the one it starts from. The house's own swaps
change every block of the build, then the command line's (`--swap`,
`python -m blockrender.mason render`). A later swap of the same block
wins: the house's over its theme's, `--swap` over the house's.
"""
import re

from ..palette import CRACKED_FOR, PALETTE, STAIRS_FOR
from ..world import Block
from .reading import MasonError, _block, _err, _phrases

KINDS = {'stairs': 'stairs', 'slab': 'slabs', 'wall': 'walls', 'fence': 'fences', 'fence_gate': 'fence gates',
         'door': 'doors', 'trapdoor': 'trapdoors', 'pane': 'panes'}   # the kinds of a block a swap takes with it
WORN = ('cracked', 'mossy')   # weathered kinds: the new block's, or the new block itself (when not noted as weathered)
SOLID = ('full', 'oriented', 'front')   # a whole block: the shapes a block with kinds has
EXAMPLE = "swap: white concrete with pale oak"


def nice(block):
    """'dark_oak_planks' -> 'dark oak', as a Mason line says it."""
    return block.removesuffix('_planks').replace('_', ' ')


def family(block):
    """'oak_planks' -> {'stairs': 'oak_stairs', 'slab': 'oak_slab', ...,
    'cracked': ...}: the blocks made from `block` that the game has."""
    if PALETTE[block].shape not in SOLID:
        return {}
    stems = [block, block.removesuffix('s'), block.removesuffix('_planks'), block.removesuffix('_block')]
    if block in STAIRS_FOR:
        stems.insert(0, STAIRS_FOR[block].removesuffix('_stairs'))
    got = {}
    for kind in KINDS:
        for stem in stems:
            name = f'{stem}_{kind}'
            if name in PALETTE and PALETTE[name].shape == kind:
                got[kind] = name
                break
    worn = {'cracked': CRACKED_FOR.get(block) or 'cracked_' + block, 'mossy': 'mossy_' + block}
    got.update({k: v for k, v in worn.items() if v in PALETTE})
    return got


def read_swap(src, n, value):
    """'white concrete with pale oak, oak with spruce' -> ((file, line, old
    block, new block), ...), each old block once."""
    out, seen = [], {}
    for p in _phrases(value):
        m = re.fullmatch(r'(.+?)\s+with\s+(.+)', p)
        if not m:
            _err(src, n, f"'{p}': write a swap as the block and what it becomes, like '{EXAMPLE}'; more "
                         f"than one with commas, like '{EXAMPLE}, oak with spruce'")
        old, new = _block(src, n, m[1]), _block(src, n, m[2])
        if old == new:
            _err(src, n, f"'{p}' swaps '{nice(old)}' with itself, which changes nothing: leave it out")
        if old in seen:
            _err(src, n, f"'{nice(old)}' is swapped twice on this line ('{seen[old]}' and '{p}'): keep one")
        a, b = PALETTE[old].shape, PALETTE[new].shape
        if a != b and not (a in SOLID and b in SOLID):
            _err(src, n, f"'{p}': '{nice(old)}' is {_shape(old)} and '{nice(new)}' {_shape(new)}: swap like "
                         f"for like, or swap the whole blocks, like 'swap: oak with spruce', and their stairs "
                         f"and slabs go with them")
        seen[old] = p
        out.append((src, n, old, new))
    return tuple(out)


def _shape(block):
    shape = PALETTE[block].shape
    return 'a whole block' if shape in SOLID else KINDS.get(shape, shape.replace('_', ' ') + 's')


def read_cli(said):
    """`--swap 'white concrete=quartz'` (each one given) -> swaps as
    read_swap gives them; a mistake names the flag."""
    out = []
    for k, text in enumerate(said, 1):
        old, eq, new = text.partition('=')
        if not eq or not old.strip() or not new.strip():
            raise MasonError(f"--swap '{text}': write it as the block, '=', and what it becomes, like "
                             f"--swap 'white concrete=quartz'")
        out += read_swap('--swap', k, f'{old.strip().lower()} with {new.strip().lower()}')
    olds = [s[2] for s in out]
    for old in {o for o in olds if olds.count(o) > 1}:
        raise MasonError(f"--swap: '{nice(old)}' is swapped twice: keep one")
    return tuple(out)


def merge(*layers):
    """Swaps said in turn (a theme's, the house's, the command line's) ->
    one set: a later swap of the same block wins."""
    got = {}
    for layer in layers:
        got.update({sw[2]: sw for sw in layer})
    return tuple(got.values())


def table(swaps):
    """Swaps -> ({block: (what it becomes, its swap)}, {block: (its swap, the
    kind the new block lacks)}). A block named in a swap wins over one a
    swap takes with it (`oak with cherry, oak slab with spruce slab`)."""
    to, missing = {sw[2]: (sw[3], sw) for sw in swaps}, {}
    for sw in swaps:
        _, _, old, new = sw
        mine, theirs = family(old), family(new)
        for kind, block in mine.items():
            if block in to or block in missing:
                continue
            if kind in theirs:
                to[block] = (theirs[kind], sw)
            elif kind in WORN:
                to[block] = (new, sw)
            else:
                missing[block] = (sw, kind)
    return to, missing


def lacks(block, missing):
    """The message for `block`, which its swap's new block has no kind of."""
    (src, n, old, new), kind = missing[block]
    return (f"{src}:{n}: there are no {KINDS[kind]} of '{nice(new)}', and the build has {nice(block)} (from "
            f"swapping '{nice(old)}'): swap them on their own too, like 'swap: {nice(old)} with {nice(new)}, "
            f"{nice(block)} with ...', or pick a block that has {KINDS[kind]}")


def swap_world(w, swaps, lacking=None, aged=None):
    """Swap every block of World `w` (the house's swaps and the command
    line's, merged). First, stop on a block of `lacking` ({block:
    message}, a theme's swaps that the build turned out to need). A block
    noted in `aged` ({id: (the block, what it was before weathering, its
    place)}, walls.weather) is weathered again from its swapped block."""
    from .walls import _weather
    for blk in w.blocks.values() if lacking else ():
        if blk.name in lacking:
            raise MasonError(lacking[blk.name])
    if not swaps:
        return
    to, missing = table(swaps)
    aged = aged or {}
    for pos, blk in list(w.blocks.items()):
        was = aged.get(id(blk))
        weathered = was is not None and was[0] is blk
        name = was[1] if weathered else blk.name        # weathered: the block it was
        if name in missing:
            raise MasonError(lacks(name, missing))
        if name in to:
            new = to[name][0]
            w.blocks[pos] = Block(_weather(new, *was[2]) if weathered else new, dict(blk.props))


def swap_blocks(src, value, swaps, needs=(), lacking=None):
    """Swap each block name in a theme's look (a block, or a tuple of them
    and marks) -> the look, swapped. `needs` are kinds a part builds from
    its block ('slab' for a roof's stairs: its slabs). A block the swap
    can't make (no doors of the new block) stays, and goes in `lacking`
    ({block as it will be in the build: message}): a mistake only if the
    house has that part (swap_world)."""
    to, missing = table(swaps)

    def one(v):
        if isinstance(v, tuple):
            return tuple(one(x) for x in v)
        if not isinstance(v, str) or v not in PALETTE:
            return v
        if v in missing:
            lacking[v] = lacks(v, missing)
            return v
        new = to[v][0] if v in to else v
        for kind in needs:                              # a roof's stairs: their slabs come along
            made = re.sub(r'_stairs$', '_' + kind, v)
            if made != v and made in missing:
                lacking[re.sub(r'_stairs$', '_' + kind, new)] = lacks(made, missing)
        return new
    return one(value)


def swapped_text(text, swaps):
    """A theme line as written, its swapped blocks renamed ('calcite,
    stone bricks at the foot' -> 'white concrete, stone bricks at the foot'),
    for labels that say what the theme gave."""
    to, _ = table(swaps)
    out = []
    for p in _phrases(text):
        lead = 'on ' if p.startswith('on ') else ''     # 'on cobblestone', a raised line
        words = p.removeprefix(lead).split()
        for k in range(len(words), 0, -1):              # the longest block at the front of the part
            try:
                got = _block('', 0, ' '.join(words[:k]))
            except MasonError:
                continue
            if got in to:
                p = lead + ' '.join([nice(to[got][0])] + words[k:])
            break
        out.append(p)
    return ', '.join(out)
