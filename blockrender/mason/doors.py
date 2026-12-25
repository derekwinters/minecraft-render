"""The word `door:` (or `doors:`): two-high doors in the middle of walls.

`door: front, oak` puts an oak door in the middle of the front wall.
`doors: front and back` puts one in each; the places are `front`, `back`,
`left`, `right` and, with a wing, `wing front`. `2 wide` makes each a pair
side by side, and `1 right of the middle` moves each along its wall
(`left` and `right` along a front or back wall, `front` and `back` along a
side wall). `arched` puts a pointed arch over each pair. A raised or sunk box gets steps outside every door. A door
can't go in the wall shared with the wing, or a wall too short for it.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from .geometry import ARCHED, _arch, _door_spot, _no_round_arch, _pair
from .raised_and_sunk import _steps
from .reading import FACING, OUT, _err, _flag, _hint, _parts, _phrases, _place

DOOR_PLACES = {'front': 'front', 'back': 'back', 'left': 'left', 'right': 'right',
               'wing front': 'wing front', 'wing': 'wing front', 'front of the wing': 'wing front'}


@dataclass
class Door:
    """Two-high doors, one or two blocks wide, each in the middle of a wall:
    the box's front, back, left or right wall, or the wing's front wall."""
    block: str | None     # a door block; None until the theme gives it
    places: list = field(default_factory=lambda: ['front'])   # 'front', 'back', 'left', 'right', 'wing front'
    wide: int = 1         # 2: a pair of doors side by side
    shift: tuple = (0, 0) # (x, z) blocks each door is moved from the middle of its wall
    at: dict = field(default_factory=dict)      # {place: (x, y, z) of its (first) lower half}, set when built
    arched: bool | None = None   # a pointed arch over each pair
    arch: str = ''        # the arch's stairs block, set when laid out

    @property
    def cells(self):
        """(x, y, z) of every door's lower half, the second of a pair next along its wall."""
        return [(cx, y, cz) for place, (x, y, z) in self.at.items() for cx, cz in _pair(place, x, z, self.wide)]


# ------------------------------------------------------------------ reading
def read_door(src, n, value):
    """'front and back, oak, 2 wide' (any order; places, block and width
    may be left out) -> a Door."""
    places, rest, wide, shift = [], [], 0, (0, 0)
    _no_round_arch(src, n, value, 'door: front, 2 wide, arched')
    arched, value = _flag(src, n, value, ARCHED)
    for p in _phrases(value):
        p, m = _place(p, DOOR_PLACES), re.fullmatch(r'(\d+)(\s+blocks?)?\s+wide', p)
        if p in DOOR_PLACES:
            places.append(DOOR_PLACES[p])
        elif m and not wide:
            wide = int(m[1])
            if wide not in (1, 2):
                _err(src, n, f"a door is 1 or 2 wide (a pair), not {wide}: write it like 'door: front, oak, 2 wide'")
        elif off := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:to the\s+)?(left|right|front|back)'
                                 r'(?:\s+of(?:\s+the)?\s+(?:middle|centre|center))?', p):
            if shift != (0, 0):
                _err(src, n, f"'{p}' is extra: say once how far from the middle, like "
                             f"'door: front, 1 right of the middle'")
            dx, dz = OUT[off[2]]
            shift = (dx * int(off[1]), dz * int(off[1]))
        elif m or re.fullmatch(r'double( doors?)?|pair( of doors)?', p):
            _err(src, n, f"'{p}' is extra: say how wide once, like 'door: front, oak, 2 wide'" if m else
                         "for a pair of doors, say how wide, like 'door: front, oak, 2 wide'")
        elif re.fullmatch(r'off[\s-]+(centre|center|middle)|(not )?(in the )?(middle|centred|centered)', p):
            _err(src, n, "say which way and how far from the middle, like 'door: front, 1 right of the middle'")
        elif re.fullmatch(r'\d+(\s+blocks?)?\s+(tall|high)', p):
            _err(src, n, "a door is always 2 high: leave out the height, like 'door: front, oak, 2 wide'")
        elif p.startswith('wing '):
            _err(src, n, "a door can go in the front, back, left or right wall, or the wing front, "
                         "so far: write 'doors: front and left' or 'doors: front and wing front'")
        else:
            rest.append(p)
    _, p = _parts(src, n, ', '.join(rest), lambda p: None, 'door: front, oak')
    places, wide = list(dict.fromkeys(places)) or ['front'], wide or 1
    return Door(p and door_block(src, n, p), places, wide, shift, arched=arched)


def door_block(src, n, p):
    """A door's block in plain words ('oak', 'oak door') -> its door block."""
    name = '_'.join(p.split())
    for guess in (name, name + '_door'):
        if guess in PALETTE and PALETTE[guess].shape == 'door':
            return guess
    doors = [k[:-5] for k, m in PALETTE.items() if m.shape == 'door' and k.endswith('_door')]
    hint = _hint(name.removesuffix('_door'), doors).replace('_', ' ')
    _err(src, n, f"there is no door of '{p}'.{hint} Doors: {', '.join(doors).replace('_', ' ')}")


# ------------------------------------------------------------------ laying out
def check_wing_door(places, wing, fail):
    """A 'wing front' door needs a wing."""
    if 'wing front' in places and not wing:
        fail('door', "there is no wing for a 'wing front' door: add a 'wing:' line")


def lay_out_doors(site, box, wing, door, places, rise, fail):
    """Where each door goes -> {place: (its box, x, z, the way out)}: not in
    the wall shared with the wing, not into a corner, and with room on the
    site for its step."""
    spots = {}
    for place in places:
        if wing and place == ('right' if wing.right else 'left'):
            fail('door', f"the {place} wall is shared with the wing: put the door "
                         f"on the {'left' if wing.right else 'right'}")
        b = wing.box if place == 'wing front' else box
        x, z, (dx, dz) = _door_spot(b, place, door.wide)
        sx, sz = door.shift
        if (sx and dx) or (sz and dz):                  # across its wall, not along it
            fail('door', f"the {place} wall runs {'front to back' if dx else 'left to right'}: move its door "
                         f"{'to the front or back' if dx else 'left or right'} of the middle")
        spots[place] = (b, x + sx, z + sz, (dx, dz))
        x, z = x + sx, z + sz
        if any(not (b.x0 < cx < b.x1 or b.z0 < cz < b.z1) for cx, cz in _pair(place, x, z, door.wide)):
            fail('door', f'the {place} door is moved past its wall\'s corner' if door.shift != (0, 0) else
                 f'the {place} wall is too short for a door {door.wide} wide between its corners')
        if place != 'front' and not (0 <= x + dx * rise < site.width and 0 <= z + dz * rise < site.depth):
            fail('door', f'there is no room on the site for the {place} step: move the box with at:')
    return spots


# ------------------------------------------------------------------ building
def build_doors(w, box, door, spots, steps, rise, plinth):
    """Each door (a pair hinged at its outer sides), and its own step when
    raised or sunk (the front steps are already built; these go in front
    of them in `steps`). Returns [(what, (x, z))]: the block just inside
    each door of the box, which the stairs must keep clear."""
    inside = []
    for place, (b, x, z, out) in spots.items():
        door.at[place] = (x, box.base, z)
        pair = _pair(place, x, z, door.wide)
        for i, (x, z) in enumerate(pair):               # a pair hinged at its outer sides
            hinge = 'left' if len(pair) == 1 or (i == 0) == (out[1] - out[0] < 0) else 'right'
            w.door(x, box.base, z, door.block, facing=FACING[out], hinge=hinge)
            if place != 'front':                        # its own step, when raised or sunk
                steps[:0] = _steps(w, b, x, z, out, rise, plinth)
            if b is box:
                inside.append((f'{place} door', (x - out[0], z - out[1])))
        if door.arched:                                 # over the pair, the row above the door
            _arch(w, pair, box.base + 2, door.arch, 'z' if out[0] else 'x')
    return inside
