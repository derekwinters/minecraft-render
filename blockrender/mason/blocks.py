"""The word `blocks:`: blocks set one by one, where no other word says them.

    blocks: hopper at 6 0 6, facing down
    blocks: spruce slab at 3 0 4 to 3 0 7, half top
    blocks: water cauldron at 3 0 3, level 3
    blocks: air at 4 6 7 to 4 7 7

Each line sets a block (or every block of a box, `to` its far corner,
both corners inclusive) at x y z from the house's front-left corner (x
across the front, y up from the ground the house stands on, z into the
house; negative x and z are outside it, to the left and in front; a
yard with no building counts from the site's front-left corner), after everything else is built, so it wins over what is there;
`air` takes a block away. The phrases after the place set the block's
properties: `facing front` (`back`, `left`, `right`, `up`, `down`) the
way it faces, and any property by its name and value (`half top`, `level
3`, `axis x`, `hinge right`), or a name alone for one that is on (`lit`,
`hanging`, `open`). The file's swaps, a variant's too, apply to these
blocks as to every other. A line is said once for each block or box (in
YAML a list of lines). It is for the odd block: a part with a word of
its own is said with that word.
"""
import re
from dataclasses import dataclass, field

from .reading import _block, _err, _phrases

BLOCKS = 'blocks: hopper at 2 0 2, facing down'
FACINGS = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x', 'up': 'up', 'down': 'down'}
INT = re.compile(r'-?\d+')


@dataclass
class Blocks:
    """One `blocks:` line: a block (None for air) over a box, with its properties."""
    what: str | None                                  # the block, None for air ('block' would be the theme's to give)
    lo: tuple
    hi: tuple
    props: dict = field(default_factory=dict)


def read_blocks(src, n, value):
    """'hopper at 6 0 6, facing down' -> Blocks."""
    parts = _phrases(value)
    m = re.fullmatch(r'(.+?) at (-?\d+) (-?\d+) (-?\d+)(?: to (-?\d+) (-?\d+) (-?\d+))?', parts[0]) if parts else None
    if not m:
        _err(src, n, f"say the block and where it goes, x y z from the house's front-left corner, like '{BLOCKS}'")
    name = m[1]
    block = None if name == 'air' else _block(src, n, name)
    lo = tuple(int(v) for v in m.group(2, 3, 4))
    hi = tuple(int(v) for v in m.group(5, 6, 7)) if m[5] is not None else lo
    lo, hi = tuple(map(min, lo, hi)), tuple(map(max, lo, hi))
    props = {}
    for p in parts[1:]:
        if f := re.fullmatch(r'facing (front|back|left|right|up|down)', p):
            props['facing'] = FACINGS[f[1]]
        elif f := re.fullmatch(r'([a-z_]+) (.+)', p):
            v = f[2].strip()
            props[f[1]] = int(v) if INT.fullmatch(v) else {'yes': True, 'no': False}.get(v, v)
        elif re.fullmatch(r'[a-z_]+', p):
            props[p] = True
        else:
            _err(src, n, f"'{p}': a block's property is its name and value, like 'half top' or 'level 3'")
    if block is None and props:
        _err(src, n, "air has no properties: leave them out")
    return Blocks(what=block, lo=lo, hi=hi, props=props)


def cells(lines, at=(0, 0, 0)):
    """Every (x, y, z) the Blocks lines set a block at (air left out), from `at`."""
    return {(at[0] + x, at[1] + y, at[2] + z) for b in lines if b.what is not None
            for x in range(b.lo[0], b.hi[0] + 1) for y in range(b.lo[1], b.hi[1] + 1)
            for z in range(b.lo[2], b.hi[2] + 1)}


def set_blocks(w, lines, at=(0, 0, 0)):
    """Set each Blocks line in the World `w`, in order, its x y z from `at`
    (the house's front-left corner on its ground)."""
    for b in lines:
        for x in range(at[0] + b.lo[0], at[0] + b.hi[0] + 1):
            for y in range(at[1] + b.lo[1], at[1] + b.hi[1] + 1):
                for z in range(at[2] + b.lo[2], at[2] + b.hi[2] + 1):
                    if b.what is None:
                        if w.get(x, y, z) is not None:
                            w.remove(x, y, z)
                    else:
                        w.put(x, y, z, b.what, **b.props)
