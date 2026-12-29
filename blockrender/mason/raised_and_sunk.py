"""The words `raised:` and `sunk:`: how high the floor sits, and the steps.

`raised: 1 block on cobblestone` lifts the box onto a solid plinth one
block above the grass (`set into the ground`: the ground's row under it
of the plinth's block too, a podium); `sunk: 1 block` sets its floor one block below the
grass, dug out. A box is one or the other, not both. Either way the walls
keep their height above the floor, so the whole house moves up or down.

Steps join the floor to the grass, one per block raised or sunk: at the
front (under the front door, or the middle of the patio's edge), and at
every other door. A raised box's steps go down, in the plinth's block,
solid underneath (`stone brick steps`: of that block's stairs); a sunk box's
go up, in the walls' block, cut into the ground.
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR
from .geometry import _pair
from .reading import FACING, _block, _count, _err, _flag, _number, _parts


@dataclass
class Plinth:
    """What a raised box stands on: a solid block under its footprint."""
    height: int           # blocks above the ground
    block: str | None     # None until the theme gives it
    into: bool = False    # set a row into the ground too: the ground's row under the footprint of its block
    steps: str = ''       # the steps' block ('stone brick steps'); '' the plinth's


INTO = ('set into the ground', 'into the ground', 'down into the ground')   # the ground's row under it too


# ------------------------------------------------------------------ reading
def read_raised(src, n, value):
    """'1 block on cobblestone' (or '1, cobblestone'; the block may be left out) -> a Plinth."""
    into, value = _flag(src, n, value, INTO)
    steps = ''
    if m := re.search(r',?\s*(?:with )?(?:steps (?:of|in) ([a-z ]+?)|([a-z ]+?) steps)\s*(?=,|$)', value):
        steps, value = _block(src, n, m[1] or m[2]), (value[:m.start()] + value[m.end():]).strip(' ,')
    height, block = _parts(src, n, re.sub(r'\bon\b', ',', value), _number(r'(\d+)(\s+blocks?)?'),
                           'raised: 1 block on cobblestone')
    if not height:
        _err(src, n, "how high? Write it like 'raised: 1 block on cobblestone'")
    return Plinth(height, _block(src, n, block), bool(into), steps)


read_sunk = _count('sunk', 'block', 1)    # '1 block' -> 1


# ------------------------------------------------------------------ laying out
def set_floor_level(box, wing, plinth, sunk, line, fail):
    """Raised or sunk, not both; the box's (and wing's) lowest wall layer."""
    if plinth and sunk:
        fail('sunk', f"a box can be raised or sunk, not both (raised is on line {line['raised']})")
    for b in (box, wing.box) if wing else (box,):
        b.base = plinth.height if plinth else -sunk


def check_front_steps(front, n_front, patio, plinth, fail):
    """Room on the site in front of the box (or its patio) for the front steps."""
    if front - n_front < 0:
        what, word = ('patio', 'patio') if patio and front < 0 else ('front step', 'raised' if plinth else 'sunk')
        fail(word, f'there is no room on the site for the {what}: move the box back with at:')


# ------------------------------------------------------------------ building
def _steps(w, box, x, z, out, count, plinth):
    """Steps from the floor out to the ground, one per block raised or sunk,
    starting next to (x, z) (a door, or the middle of the patio's edge) and
    going `out` (dx, dz) from the wall. Returns where they are."""
    block = plinth.block if plinth else box.walls
    step = STAIRS_FOR.get(plinth.steps, plinth.steps) if plinth and plinth.steps else STAIRS_FOR.get(block, block)
    up = (-out[0], -out[1]) if plinth else out          # the way you walk up them
    props = {'facing': FACING[up]} if step != block else {}
    cells = []
    for k in range(1, count + 1):                       # k blocks out from the wall
        cx, cz, y = x + out[0] * k, z + out[1] * k, box.base - k if plinth else box.base + k - 1
        if not plinth:
            w.clear(cx, y, cz, cx, -1, cz)              # cut into the ground
        elif y > 0:
            w.fill(cx, 0, cz, cx, y - 1, cz, block)     # solid under the step
        w.put(cx, y, cz, step, **props)
        cells.append((cx, y, cz))
    return cells


def front_xs(box, spots, door):
    """The x of each front step: under the front door, or the middle of the box."""
    return [x for x, _ in _pair('front', *spots['front'][1:3], door.wide)] if 'front' in spots else \
        [(box.x0 + box.x1) // 2]


def build_front_steps(w, box, spots, door, front, n_front, plinth):
    """The front steps: under the front door, or the middle of the patio.
    Returns where they are."""
    steps = []
    for x in front_xs(box, spots, door):
        steps += _steps(w, box, x, front, (0, -1), n_front, plinth)
    return steps
