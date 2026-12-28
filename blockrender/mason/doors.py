"""The word `door:` (or `doors:`): two-high doors in the middle of walls.

`door: front, oak` puts an oak door in the middle of the front wall.
`doors: front and back` puts one in each; the places are `front`, `back`,
`left`, `right` and, with a wing, `wing front`. `2 wide` makes each a pair
side by side, and `1 right of the middle` moves each along its wall
(`left` and `right` along a front or back wall, `front` and `back` along a
side wall); `left 1 back` moves that door alone, and `left open` leaves
its doorway open, no door in it. `dark oak log head` lays that block over
each door (a log along its wall); `back polished andesite head` over that
door alone; `front polished andesite stairs beside the head` an upside-down
stair either side of that door's head, facing in. `polished diorite portal 5
high` stands a column of that block a block out in front of the wall either
side of the front door, from the ground 5 rows up, a lintel of it across
them and a slab of it on that. `arched` puts a pointed arch over each pair. A place marked
`upstairs` (`doors: front and back upstairs`) is a door in that wall of
every storey above the ground one, opening onto a ledge: the floor
between storeys carried a block out under it, as a loading door has. A raised or sunk box gets steps outside every door. A door
can't go in the wall shared with the wing, or a wall too short for it.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from .geometry import ARCHED, _arch, _door_spot, _no_round_arch, _pair
from .raised_and_sunk import _steps
from .reading import FACING, OUT, _block, _err, _flag, _hint, _move, _parts, _phrases, _place, _stair_block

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
    up: list = field(default_factory=list)      # the walls with a door upstairs: 'back', ...
    up_at: dict = field(default_factory=dict)   # {(place, storey): (x, y, z) of its (first) lower half}, set when built
    ledges: list = field(default_factory=list)  # (x, y, z) of each ledge block under a door upstairs, set when built
    jambs: str = ''       # a column of this block either side of each ground-storey door, its height and the head's row
    head: str = ''        # a block over each ground-storey door, in place of the wall
    heads: dict = field(default_factory=dict)   # {place: block}: that door's own head ('back polished andesite head')
    shoulders: dict = field(default_factory=dict)   # {place or '': stairs}: upside-down stairs either side of the head
    threshold: str = ''   # the floor's row under each ground-storey door of this block; '' as built
    torches: int = 0      # a torch on the wall either side, this far from the door (2, or 1 beside it), in the head's row
    moves: dict = field(default_factory=dict)   # {place: (x, z)}: that door's own move from the middle, over `shift`
    opens: tuple = ()     # the places whose doorway is open, no door hung in it
    portal: tuple = ()    # (block, rows): jambs a block out from the wall either side of the front door, from the
                          # ground, a lintel across them and a slab of it on that

    @property
    def cells(self):
        """(x, y, z) of every door's lower half, the second of a pair next along its wall."""
        at = [(place, xyz) for place, xyz in self.at.items()] + [(p, xyz) for (p, _), xyz in self.up_at.items()]
        return [(cx, y, cz) for place, (x, y, z) in at for cx, cz in _pair(place, x, z, self.wide)]


# ------------------------------------------------------------------ reading
def read_door(src, n, value):
    """'front and back, oak, 2 wide' (any order; places, block and width
    may be left out) -> a Door."""
    places, up, rest, wide, shift, dressed = [], [], [], 0, (0, 0), {}
    moves, opens = {}, []
    _no_round_arch(src, n, value, 'door: front, 2 wide, arched')
    arched, value = _flag(src, n, value, ARCHED)
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:the )?(?:(front|back|left|right)(?: door)? )?(?:with )?(.+? stairs) '
                             r'(?:beside|either side of|by) the head', p):
            dressed.setdefault('shoulders', {})[m[1] or ''] = _stair_block(src, n, m[2])
            continue
        if m := re.fullmatch(r'(?:the )?(front|back|left|right)(?: door)? (?:with )?(?:an? )?(?:(.+?) head|head of (.+))', p):
            dressed.setdefault('heads', {})[m[1]] = _block(src, n, m[2] or m[3])
            continue
        upper = re.fullmatch(r'(.+?)\s+upstairs|upstairs\s+(?:(?:at|on|in)\s+)?(.+)', p)
        if upper or p == 'upstairs':
            where = _place((upper[1] or upper[2]) if upper else '', OUT)
            if where not in OUT:
                _err(src, n, "'upstairs' goes on the place it marks, like 'door: back upstairs' (a door in "
                             "the front, back, left or right wall), or 'doors: front and back upstairs'")
            up.append(where)
            continue
        if (m := re.fullmatch(r'(?:the )?(front|back|left|right)(?: door)? (.+)', p)) and _move(m[2]):
            moves[m[1]] = _move(m[2])                   # 'left 1 back': that door's own move
            continue
        if m := re.fullmatch(r'(?:the )?(front|back|left|right)(?: door(?:way)?)? open|open (?:at|on|in) the '
                             r'(front|back|left|right)', p):
            opens.append(m[1] or m[2])                  # 'left open': a doorway, no door in it
            continue
        p, m = _place(p, DOOR_PLACES), re.fullmatch(r'(\d+)(\s+blocks?)?\s+wide', p)
        if p in DOOR_PLACES:
            places.append(DOOR_PLACES[p])
        elif m and not wide:
            wide = int(m[1])
            if wide not in (1, 2):
                _err(src, n, f"a door is 1 or 2 wide (a pair), not {wide}: write it like 'door: front, oak, 2 wide'")
        elif off := _move(p):
            if shift != (0, 0):
                _err(src, n, f"'{p}' is extra: say once how far from the middle, like "
                             f"'door: front, 1 right of the middle'")
            shift = off
        elif m or re.fullmatch(r'double( doors?)?|pair( of doors)?', p):
            _err(src, n, f"'{p}' is extra: say how wide once, like 'door: front, oak, 2 wide'" if m else
                         "for a pair of doors, say how wide, like 'door: front, oak, 2 wide'")
        elif re.fullmatch(r'off[\s-]+(centre|center|middle)|(not )?(in the )?(middle|centred|centered)', p):
            _err(src, n, "say which way and how far from the middle, like 'door: front, 1 right of the middle'")
        elif re.search(r'\b(floor|storey|story|level)\b', p):
            _err(src, n, "a door on the storeys above the ground one is marked 'upstairs', like "
                         "'doors: front and back upstairs'")
        elif re.fullmatch(r'\d+(\s+blocks?)?\s+(tall|high)', p):
            _err(src, n, "a door is always 2 high: leave out the height, like 'door: front, oak, 2 wide'")
        elif m := re.fullmatch(r'(?:with )?(?:an? )?(?:(.+?) threshold|threshold of (.+))', p):
            dressed['threshold'] = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(?:with )?(?:an? )?(.+?) portal(?: (\d+)(?: blocks?)? (?:high|tall))?', p):
            dressed['portal'] = (_block(src, n, m[1]), int(m[2] or 5))
        elif m := re.fullmatch(r'(?:with )?(?:(.+?) jambs|jambs of (.+))', p):
            dressed['jambs'] = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(?:with )?(?:an? )?(?:(.+?) head|head of (.+))', p):
            dressed['head'] = _block(src, n, m[1] or m[2])
        elif re.fullmatch(r'(?:with )?(?:a )?torch(?:es)? (?:either|each|on each|on either) side', p):
            dressed['torches'] = 2
        elif re.fullmatch(r'(?:with )?(?:a )?torch(?:es)? (?:beside|next to) (?:it|the door)', p):
            dressed['torches'] = 1
        elif p.startswith('wing '):
            _err(src, n, "a door can go in the front, back, left or right wall, or the wing front, "
                         "so far: write 'doors: front and left' or 'doors: front and wing front'")
        else:
            rest.append(p)
    _, p = _parts(src, n, ', '.join(rest), lambda p: None, 'door: front, oak')
    places, wide = list(dict.fromkeys(places)) or ([] if up else ['front']), wide or 1
    for k in list(moves) + opens + list(dressed.get('heads', {})) + [k for k in dressed.get('shoulders', {}) if k]:
        if k not in places:
            _err(src, n, f"there is no {k} door to move or leave open: name it first, like 'doors: back and left, "
                         f"left 1 back, left open'")
    return Door(p and door_block(src, n, p), places, wide, shift, arched=arched, up=list(dict.fromkeys(up)),
                moves=moves, opens=tuple(opens), **dressed)


def dress_doors(w, box, door):
    """Round each ground-storey door: `jambs`, a column of that block either
    side from the floor up through the row over the door; `head`, that
    block over it; `threshold`, that block under it in the floor's row;
    `torches`, a torch on the wall's face either side, 2
    from the door (`torches beside it`: right next to it), in the head's
    row. Jambs and head take the place of
    the walls' blocks (the foot's, a quoin's, a band's), never an opening.
    A head said for one place (`back polished andesite head`) is that
    door's; `polished andesite stairs beside the head` (or `front ...`, that
    door's alone) sets a stair upside down either side of the head, facing
    in toward it."""
    out = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0), 'wing front': (0, -1)}
    for place, (x, y, z) in door.at.items():
        dx, dz = out[place]
        ax, az = (abs(dz), abs(dx))                      # along the wall
        cells = _pair(place, x, z, door.wide)
        first, last = cells[0], cells[-1]
        lo = min(first, last, key=lambda c: c[0] * ax + c[1] * az)
        hi = max(first, last, key=lambda c: c[0] * ax + c[1] * az)
        sides = [(lo[0] - ax, lo[1] - az), (hi[0] + ax, hi[1] + az)]
        if door.threshold:                              # under the door, in the floor's row
            for cx, cz in cells:
                w.put(cx, y - 1, cz, door.threshold)
        if door.jambs:
            for sx, sz in sides:
                for yy in range(y, y + 3):
                    if w.get(sx, yy, sz) is not None:
                        w.put(sx, yy, sz, door.jambs)
        head = door.heads.get(place, door.head)
        if head:
            log = PALETTE[head].shape == 'log' or head.endswith(('_log', '_wood'))
            for cx, cz in cells:
                if w.get(cx, y + 2, cz) is not None:
                    w.put(cx, y + 2, cz, head, **({'axis': 'x' if ax else 'z'} if log else {}))
        shoulder = door.shoulders.get(place, door.shoulders.get(''))
        if shoulder:                                    # upside down, either side of the head, facing in
            for (sx, sz), k in zip(sides, (1, -1)):
                if w.get(sx, y + 2, sz) is not None:
                    w.put(sx, y + 2, sz, shoulder, facing=FACING[(ax * k, az * k)], half='top')
        if door.portal and place == 'front':            # standing out in front of the wall, from the ground
            block, rows = door.portal
            px = [lo[0] - ax, hi[0] + ax] if ax else [lo[0]]
            pz = [lo[1] - az, hi[1] + az] if az else [lo[1]]
            jambs = [(sx + dx, sz + dz) for sx, sz in sides]
            for jx, jz in jambs:
                for yy in range(0, rows):
                    w.put(jx, yy, jz, block)
            slab = block.removesuffix('s') + '_slab' if block.removesuffix('s') + '_slab' in PALETTE else block + '_slab'
            (ax0, az0), (ax1, az1) = jambs
            for cx in range(min(ax0, ax1), max(ax0, ax1) + 1):
                for cz in range(min(az0, az1), max(az0, az1) + 1):
                    w.put(cx, rows, cz, block)
                    if slab in PALETTE:
                        w.put(cx, rows + 1, cz, slab, half='bottom')
        if door.torches:
            wall = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(dx, dz)]
            t = door.torches
            for sx, sz in ((lo[0] - t * ax, lo[1] - t * az), (hi[0] + t * ax, hi[1] + t * az)):
                tx, tz = sx + dx, sz + dz
                if w.get(tx, y + 2, tz) is None and w.get(sx, y + 2, sz) is not None:
                    w.put(tx, y + 2, tz, 'torch', wall=wall)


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
        if wing and place == wing.side:
            fail('door', "the back wall's middle opens into the wing: put the door in another wall" if wing.cross
                 else f"the {place} wall is shared with the wing: put the door on the {wing.joined}")
        if wing and wing.cross and place == 'wing front':
            fail('door', "a wing at the back has the box's back wall for its front: put the door in another wall")
        b = wing.box if place == 'wing front' else box
        x, z, (dx, dz) = _door_spot(b, place, door.wide)
        sx, sz = door.moves.get(place, door.shift)
        if (sx and dx) or (sz and dz):                  # across its wall, not along it
            fail('door', f"the {place} wall runs {'front to back' if dx else 'left to right'}: move its door "
                         f"{'to the front or back' if dx else 'left or right'} of the middle")
        spots[place] = (b, x + sx, z + sz, (dx, dz))
        x, z = x + sx, z + sz
        if any(not (b.x0 < cx < b.x1 or b.z0 < cz < b.z1) for cx, cz in _pair(place, x, z, door.wide)):
            fail('door', f'the {place} door is moved past its wall\'s corner' if (sx, sz) != (0, 0) else
                 f'the {place} wall is too short for a door {door.wide} wide between its corners')
        if place != 'front' and not (0 <= x + dx * rise < site.width and 0 <= z + dz * rise < site.depth):
            fail('door', f'there is no room on the site for the {place} step: move the box with at:')
    return spots


def lay_out_upper_doors(site, box, wing, door, balcony, patio, fail):
    """Where each door upstairs goes -> {(place, storey): (its storey's box,
    x, z, the way out)}: in a full storey above the ground one, not in the
    wall shared with the wing, nor in front over a balcony or a patio's
    roof, and with room on the site for its ledge."""
    if not door.up:
        return {}
    if box.storeys < 2:
        fail('door', "there is no upstairs: add 'storeys: 2'")
    if box.upper:
        fail('door', 'a door upstairs goes in a full storey so far, not a half storey under the roof')
    if 'front' in door.up and (balcony or patio and patio.roofed):
        fail('door', f"{'the balcony has a door upstairs at the front already' if balcony else 'the patio roof runs across the front wall upstairs'}: "
                     f"leave out 'front upstairs'")
    spots = {}
    for place in door.up:
        if wing and place == wing.side:
            fail('door', f"the {place} wall is shared with the wing: put the door upstairs on "
                         + ("another wall" if wing.cross else f"the {wing.joined}"))
        for i in range(1, box.storeys):
            b = box.storey_box(i)
            x, z, out = _door_spot(b, place, door.wide)
            x, z = x + door.shift[0], z + door.shift[1]
            if any(not (b.x0 < cx < b.x1 or b.z0 < cz < b.z1) or
                   not (0 <= cx + out[0] < site.width and 0 <= cz + out[1] < site.depth)
                   for cx, cz in _pair(place, x, z, door.wide)):
                fail('door', f'there is no room for the {place} door upstairs: its wall is too short, '
                             f'or there is no room on the site for its ledge')
            spots[(place, i)] = (b, x, z, out)
    return spots


# ------------------------------------------------------------------ building
def _hang(w, place, x, y, z, out, door):
    """A door (a pair hinged at its outer sides) at (x, y, z), facing out of
    its wall, under its arch when arched -> its blocks [(x, z)]."""
    pair = _pair(place, x, z, door.wide)
    for i, (px, pz) in enumerate(pair):
        hinge = 'left' if len(pair) == 1 or (i == 0) == (out[1] - out[0] < 0) else 'right'
        w.door(px, y, pz, door.block, facing=FACING[out], hinge=hinge)
    if door.arched:                                     # over the pair, the row above the door
        _arch(w, pair, y + 2, door.arch, 'z' if out[0] else 'x')
    return pair


def build_upper_doors(w, box, door, spots):
    """Each door upstairs, and its ledge: the floor's block a block out
    under it. Returns [(what, (x, z))]: the block just inside each, which
    the stairs keep clear of (so no stairwell opens there)."""
    inside = []
    for (place, i), (b, x, z, out) in spots.items():
        y = box.storey_base(i)
        door.up_at[(place, i)] = (x, y, z)
        for px, pz in _hang(w, place, x, y, z, out, door):
            w.put(px + out[0], y - 1, pz + out[1], box.upper_floor)
            door.ledges.append((px + out[0], y - 1, pz + out[1]))
            inside.append((f'{place} door upstairs', (px - out[0], pz - out[1])))
    return inside


def build_doors(w, box, door, spots, steps, rise, plinth):
    """Each door (a pair hinged at its outer sides), and its own step when
    raised or sunk (the front steps are already built; these go in front
    of them in `steps`). Returns [(what, (x, z))]: the block just inside
    each door of the box, which the stairs must keep clear."""
    inside = []
    for place, (b, x, z, out) in spots.items():
        door.at[place] = (x, box.base, z)
        for x, z in _hang(w, place, x, box.base, z, out, door):
            if place in door.opens:                     # a doorway: the door taken out
                w.remove(x, box.base, z)
                w.remove(x, box.base + 1, z)
            if place != 'front':                        # its own step, when raised or sunk
                steps[:0] = _steps(w, b, x, z, out, rise, plinth)
            if b is box:
                inside.append((f'{place} door', (x - out[0], z - out[1])))
    return inside
