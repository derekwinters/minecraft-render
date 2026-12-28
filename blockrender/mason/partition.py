"""The word `partition:`: an inner wall dividing a storey into rooms.

`partition: 3 from left` stands a wall front to back across the ground
storey's room, on its fourth column from the inside of the left wall
(counted as furniture is, from 0), from the floor to the ceiling, with a
doorway 1 wide and 2 tall in its middle. `2 from front` stands it left to
right instead, on the third row from the inside of the front wall.

- `doorway 1 from front` (or `from left`, along the wall) puts the
  doorway there; `door 1 from front` hangs a door in it, the building's
  door block (`oak door`, any door block, says another); `no doorway`
  leaves the wall whole.
- `upstairs` or `on storey 3` stands it on that storey; `on every storey`
  on each.
- `in the loft` stands it on the floor under the roof, up to the roof.
- `0 to 3 from front` (`from left`, for one from the front) stands a short
  wall, along those blocks only, as round a room in a corner.
- `posts at its ends` sets a post of the walls' posts (`dark oak log posts
  at its ends` names one) in the outside wall where it meets the wall, as
  a timber frame's posts stand at its inner walls.
- `spruce doors at 1, 4 and 6 from left` opens a doorway at each, a door
  of that wood hung in each (`doorways at ...` leaves them open).
- A block on the line is the wall's; else the storey's walls' block.

A partition is said once a line, as many lines as it takes
(`partition 2`, ...). It stands on air alone: a ladder, a stair, a
chimney or a door's clear block in its way is a mistake that names it.
"""
import re
from dataclasses import dataclass, field

from .reading import _block, _err, _phrases

PARTITION = 'partition: 3 from left, door 1 from front, spruce planks'
LOFT = 'loft'          # the storeys word for the loft, on the floor under the roof


@dataclass
class Partition:
    """An inner wall across a storey's room."""
    across: str            # 'x': at a column `at` from the inside left wall, running front to back; 'z': a row from the front
    at: int
    doorway: int | None    # where the doorway is along it, from the front (across 'x') or the left; None: its middle
    door: str = ''         # the door block hung in the doorway; '' an open doorway
    whole: bool = False    # no doorway
    storeys: tuple = (0,)  # the storeys it stands on; () every storey
    block: str = ''        # '' the storey's walls' block
    span: tuple = ()       # (a, b): from a to b along it (from the front, or the left), inclusive; () the whole room
    posts: str = ''        # 'posts at its ends': the outside wall's column where it meets one, of this block ('post': the walls' posts')
    more: tuple = ()       # more doorways along it, as `doorway` counts ('doors at 1, 4 and 6 from left')
    cells: list = field(default_factory=list)   # (x, y, z) of each block, once built
    opening: list = field(default_factory=list)  # (x, y, z) of the doorway's two cells, once built


def read_partition(src, n, value):
    """'3 from left, door 1 from front, spruce planks' -> Partition."""
    across = at = doorway = None
    door, whole, storeys, block, span, more, posts = '', False, (0,), [], None, (), ''
    value = re.sub(r'\b(doors?|doorways?) at ((?:\d+(?:, | and ))*\d+)',
                   lambda m: m[1] + ' at ' + '+'.join(re.findall(r'[0-9]+', m[2])), value)
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:(.+?) )?(doors|doorways|door|doorway) at ([\d+]+)(?: blocks?)? from (?:the )?(left|front)', p):
            got = [int(v) for v in m[3].split('+')]
            doorway, more = (got[0], m[4]), tuple(got[1:])
            if m[2].startswith('door') and not m[2].startswith('doorway'):
                door = _block(src, n, m[1] + ' door') if m[1] else 'door'
            continue
        if m := re.fullmatch(r'(\d+)(?: blocks?)? from (?:the )?(left|front)(?: wall)?', p):
            if across:
                _err(src, n, f"'{p}': a partition is at one place, from the left or from the front, like '{PARTITION}'")
            across, at = ('x' if m[2] == 'left' else 'z'), int(m[1])
        elif m := re.fullmatch(r'(door|doorway)(?: (\d+)(?: blocks?)? from (?:the )?(left|front))?(?: of (.+))?', p):
            if m[2] is not None:
                doorway = (int(m[2]), m[3])
            if m[1] == 'door':
                door = _block(src, n, m[4]) if m[4] else 'door'
        elif m := re.fullmatch(r'((?:[a-z]+ )+door)(?: (\d+)(?: blocks?)? from (?:the )?(left|front))?', p):
            door = _block(src, n, m[1])
            if m[2] is not None:
                doorway = (int(m[2]), m[3])
        elif m := re.fullmatch(r'(?:with )?(?:(.+?) )?posts? at (?:its|both|the) ends', p):
            posts = _block(src, n, m[1]) if m[1] else 'post'
        elif p in ('no doorway', 'no door', 'whole', 'solid'):
            whole = True
        elif p == 'upstairs':
            storeys = (1,)
        elif m := re.fullmatch(r'on (?:the )?storey (\d+)', p):
            if int(m[1]) < 1:
                _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
            storeys = (int(m[1]) - 1,)
        elif p in ('on every storey', 'every storey', 'on each storey'):
            storeys = ()
        elif p in ('in the loft', 'loft', 'under the roof'):
            storeys = (LOFT,)
        elif m := re.fullmatch(r'(?:from )?(\d+) to (\d+)(?: blocks?)? from (?:the )?(left|front)', p):
            span = (min(int(m[1]), int(m[2])), max(int(m[1]), int(m[2])), m[3])
        else:
            block.append(p)
    if across is None:
        _err(src, n, f"say where the partition stands, from the left or from the front, like '{PARTITION}'")
    if doorway and doorway[1] == ('left' if across == 'x' else 'front'):
        _err(src, n, f"the doorway is along the wall: a partition {at} from {'left' if across == 'x' else 'front'} "
                     f"takes a doorway from the {'front' if across == 'x' else 'left'}")
    if len(block) > 1:
        _err(src, n, f"'{', '.join(block)}': a partition is one block, like '{PARTITION}'")
    if span and span[2] == ('left' if across == 'x' else 'front'):
        _err(src, n, f"a partition {at} from {'left' if across == 'x' else 'front'} runs from the "
                     f"{'front' if across == 'x' else 'left'}: say how far along it that way, like "
                     f"'0 to 3 from {'front' if across == 'x' else 'left'}'")
    return Partition(across, at, doorway[0] if doorway else None, door, whole, storeys,
                     _block(src, n, block[0]) if block else '', span[:2] if span else (), posts, more)


LOFT_ROWS = 8          # the rows a loft's partition may rise, up to the roof over it


def room_box(box, storey):
    """(x0, x1, z0, z1, floor y, rows) of a storey's room inside its walls."""
    sb, t = box.storey_box(storey), box.wall_thick
    return sb.x0 + t, sb.x1 - t, sb.z0 + t, sb.z1 - t, box.storey_base(storey), box.height_of(storey)


def build_partitions(w, box, parts, door_block, keep_clear, fail):
    """Stand each Partition ((key, Partition) pairs) in its storeys' rooms.
    `door_block`: the building's door, for 'door'; `keep_clear`: [(what,
    (x, z))] of the ground floor's blocks that stay open (inside each door,
    before a hearth, over the cellar's way down); `fail(key, msg)` stops."""
    clear = {xz: what for what, xz in keep_clear}
    for key, p in parts:
        storeys = p.storeys or tuple(range(box.storeys))
        for s in storeys:
            loft = s == LOFT
            if loft and not box.lid:
                fail(key, "there is no loft: add a floor under the roof, like 'floor: 2 thick, under the roof'")
            if not loft and s >= box.storeys:
                fail(key, f"the building has {box.storeys} storey{'s' if box.storeys > 1 else ''}: say a lower storey")
            x0, x1, z0, z1, y0, rows = room_box(box, box.storeys - 1 if loft else s)
            if loft:                                    # on the floor under the roof, up to the roof
                y0, rows, s = box.storey_base(box.storeys), LOFT_ROWS, box.storeys - 1
            run = (z0, z1) if p.across == 'x' else (x0, x1)
            if p.span:                                  # a short wall: from a to b along it
                lo = run[0]
                run = (lo + p.span[0], lo + p.span[1])
                if run[1] > (z1 if p.across == 'x' else x1):
                    fail(key, f"it runs past the room's far wall: the room is {x1 - x0 + 1} wide and {z1 - z0 + 1} "
                              f"deep inside its walls")
            fixed = (x0 if p.across == 'x' else z0) + p.at
            if not (x0 < fixed < x1 if p.across == 'x' else z0 < fixed < z1):
                fail(key, f"it stands against an outside wall: the room is {x1 - x0 + 1} wide and {z1 - z0 + 1} deep "
                          f"inside its walls, so a partition is 1 to {(x1 - x0 if p.across == 'x' else z1 - z0) - 1} "
                          f"from the {'left' if p.across == 'x' else 'front'}")
            gap = None if p.whole else run[0] + (p.doorway if p.doorway is not None else (run[1] - run[0]) // 2)
            gaps = [] if gap is None else [gap] + [run[0] + d for d in p.more]
            if any(not run[0] <= g <= run[1] for g in gaps):
                fail(key, f"the doorway is past the end of the wall: it is {run[1] - run[0] + 1} long")
            block = p.block or box.walls_of(s)
            for u in range(run[0], run[1] + 1):
                x, z = (fixed, u) if p.across == 'x' else (u, fixed)
                for y in range(y0, y0 + rows):
                    if u in gaps and y < y0 + 2:
                        p.opening.append((x, y, z))
                        continue
                    have = w.get(x, y, z)
                    if have is not None and loft:   # in the loft: up to the roof
                        break
                    if have is not None:
                        fail(key, f"there is already {have.name.replace('_', ' ')} at x = {x}, y = {y}, z = {z}: "
                                  f"move the partition")
                    if s == 0 and not loft and y == y0 and (x, z) in clear:
                        fail(key, f"it stands on the block {clear[(x, z)]} keeps clear (x = {x}, z = {z}): move it")
                    w.put(x, y, z, block)
                    p.cells.append((x, y, z))
            if p.posts:                                 # a post in the outside wall at each end it meets
                post = box.posts or box.corners if p.posts == 'post' else p.posts
                wall = box.walls_of(s)
                for u in (run[0] - 1, run[1] + 1):
                    x, z = (fixed, u) if p.across == 'x' else (u, fixed)
                    if not (x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)):   # an inner wall's end: no post
                        continue
                    for y in range(y0, y0 + rows):
                        have = w.get(x, y, z)
                        if have is not None and have.name == wall:
                            w.put(x, y, z, post, axis='y')
            if gaps:
                mine = p.opening[-2 * len(gaps):]
                for x, y, z in mine:
                    if w.get(x, y, z) is not None:
                        fail(key, f"the doorway is blocked by {w.get(x, y, z).name.replace('_', ' ')} at "
                                  f"x = {x}, y = {y}, z = {z}: move it")
                if p.door:
                    for x, y, z in mine[::2]:
                        w.door(x, y, z, door_block if p.door == 'door' else p.door,
                               facing='+x' if p.across == 'x' else '+z')
    return [(key, p) for key, p in parts]


def doorway_clear(parts):
    """[(what, (x, z))]: the block either side of each ground-storey doorway,
    which furniture keeps clear of."""
    out = []
    for _, p in parts:
        for x, y, z in p.opening[::2]:
            dx, dz = (1, 0) if p.across == 'x' else (0, 1)
            out += [('beside a doorway', (x - dx, z - dz)), ('beside a doorway', (x + dx, z + dz))]
    return out
