"""The word `foundation:`: how high the floor sits, and the steps.

    foundation:
      type: raised        # or sunk
      height: 1           # blocks up (raised) or down (sunk)
      block: cobblestone  # raised only; left out, the theme's foundation block
      steps: stone brick  # raised only; left out, steps of the block
      set into ground: yes   # raised only

or on one line, `foundation: {type: raised, height: 1, block: cobblestone}`
(a Mason line: `foundation: raised, 1 high, cobblestone`; sunk, `foundation:
sunk, 1 deep`). A raised box
stands on a solid plinth `height` blocks above the grass (`set into
ground`: the ground's row under it of the plinth's block too, a podium); a
sunk box has its floor `height` blocks below the grass, dug out. Either
way the walls keep their height above the floor, so the whole house moves
up or down. A theme's `foundation:` line names the block alone
(`foundation: cobblestone`).

Steps join the floor to the grass, one per block raised or sunk: at the
front (under the front door, or the middle of the patio's edge), and at
every other door. A raised box's steps go down, in the plinth's block,
solid underneath (`steps: stone brick`: of that block's stairs); a sunk
box's go up, in the walls' block, cut into the ground.
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR
from .geometry import _pair
from .reading import FACING, MasonError, _block, _err


@dataclass
class Foundation:
    """What a box stands on: raised on a solid block under its footprint,
    or sunk into the ground."""
    type: str             # 'raised' or 'sunk'
    height: int           # blocks above the ground (raised) or below it (sunk)
    block: str | None     # a raised box's plinth; None until the theme gives it ('' when sunk)
    into: bool = False    # set a row into the ground too: the ground's row under the footprint of its block
    steps: str = ''       # the steps' block ('stone brick'); '' the plinth's

    @property
    def raised(self):
        return self.type == 'raised'

    @property
    def sunk(self):
        return self.type == 'sunk'


TYPES = ('raised', 'sunk')
INTO = ('set into the ground', 'set into ground', 'into the ground', 'down into the ground')
EXAMPLE = 'foundation: {type: raised, height: 1, block: cobblestone}'
OLD = {'raised': "'raised:' is now 'foundation:': write it like '" + EXAMPLE + "' "
                 "(in a theme, the block alone: 'foundation: cobblestone')",
       'sunk': "'sunk:' is now 'foundation:': write it like 'foundation: {type: sunk, height: 1}'"}


# ------------------------------------------------------------------ reading
def read_foundation(src, n, value):
    """'raised, 1 high, cobblestone, stone brick steps, set into the ground'
    (the text of a `foundation:` mapping, its parts in any order) -> a Foundation."""
    got = {}

    def put(key, v, p):
        if key in got:
            _err(src, n, f"the foundation's {key} is said twice ('{p}'): keep one")
        got[key] = v

    for p in [p.strip() for p in value.split(',') if p.strip()]:
        if p in TYPES or p.startswith('type '):
            kind = p.removeprefix('type ')
            if kind not in TYPES:
                _err(src, n, f"a foundation's type is raised or sunk, not '{kind}': write it like '{EXAMPLE}'")
            put('type', kind, p)
        elif m := re.fullmatch(r'(?:height )?(\d+)(?: high| deep| blocks?)?', p):
            put('height', int(m[1]), p)
        elif p in INTO:
            put('set into ground', True, p)
        elif m := re.fullmatch(r'(?:with )?(?:steps (?:of|in) ([a-z ]+)|([a-z ]+?) steps)', p):
            put('steps', _block(src, n, m[1] or m[2]), p)
        elif re.match(r'\d+ blocks? on ', p):
            _err(src, n, f"say the height and the block as parts of their own: write it like '{EXAMPLE}'")
        else:
            try:
                block = _block(src, n, p.removeprefix('on '))
            except MasonError as e:
                raise MasonError(f"{e} (a foundation says its type, raised or sunk; its height; and, "
                                 f"raised, its block: write it like '{EXAMPLE}')") from None
            put('block', block, p)
    kind = got.get('type')
    if kind is None:
        _err(src, n, f"is the foundation raised or sunk? Give it a type: write it like '{EXAMPLE}' "
                     f"or 'foundation: {{type: sunk, height: 1}}'")
    if not got.get('height'):
        _err(src, n, f"how {'high' if kind == 'raised' else 'deep'} is the foundation? Give it a height, in blocks: write it like "
                     f"'foundation: {{type: {kind}, height: 1{', block: cobblestone' if kind == 'raised' else ''}}}'")
    if kind == 'sunk':
        for key, said in (('block', 'block'), ('steps', 'steps'), ('set into ground', 'set into ground')):
            if key in got:
                why = "its steps are cut in the walls' block" if key == 'steps' else 'it is dug out of the ground'
                _err(src, n, f"a sunk foundation has no {said} ({why}): leave out '{said}:', like "
                             f"'foundation: {{type: sunk, height: {got['height']}}}'")
        return Foundation('sunk', got['height'], '')
    return Foundation('raised', got['height'], got.get('block'), got.get('set into ground', False),
                      got.get('steps', ''))


def worded(text):
    """A foundation line's text, a sunk one's height said as its depth:
    'sunk, 1 high' -> 'sunk, 1 deep' (a raised one stays '1 high')."""
    parts = [p.strip() for p in text.split(',')]
    if 'sunk' not in parts:
        return text
    return ', '.join(re.sub(r'^(\d+) high$', r'\1 deep', p) for p in parts)


def read_theme_foundation(src, n, value):
    """A theme's 'foundation: cobblestone' -> the block a raised box stands on."""
    return _block(src, n, value)


def plinth_and_sunk(f):
    """A Foundation (or None) -> (the plinth when raised, else None; the
    blocks the floor is sunk, else 0)."""
    return (f if f and f.raised else None), (f.height if f and f.sunk else 0)


# ------------------------------------------------------------------ laying out
def set_floor_level(box, wing, plinth, sunk):
    """The box's (and wing's) lowest wall layer."""
    for b in (box, wing.box) if wing else (box,):
        b.base = plinth.height if plinth else -sunk


def check_front_steps(front, n_front, patio, plinth, fail):
    """Room on the site in front of the box (or its patio) for the front steps."""
    if front - n_front < 0:
        what, word = ('patio', 'patio') if patio and front < 0 else ('front step', 'foundation')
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
