"""Shapes more than one word builds with.

- a storey: one floor's hollow walls, corner posts and the floor under it
  (the box, the wing and a tower are all built storey by storey);
- where a door goes in the middle of a wall, and the blocks of a pair;
- a wall's run of blocks between its corners, and windows spread evenly
  along it (the windows and a tower's windows), glazed or open, and a
  pointed arch over a pair (windows and doors);
- a lean-to: rows of stairs and slabs climbing one block for every two
  (the roof over a patio, a shed roof on the wing);
- posts at the front corners and the fence of a wood (a patio's roof and
  a balcony).
"""
import re

from ..palette import PALETTE
from .plan import faces, inside, rim as plan_rim
from .reading import OUT, _err

OPEN = 'open'             # a window's block when it is an open hole: no glass
ARCHED = ('arched', 'pointed arch', 'pointed', 'with a pointed arch', 'with an arch', 'with arches')   # the mark, other names


def _storey(w, box, i):
    """Storey i of a box: its walls' block round the edge (with other walls
    upstairs, a beam of its corners' block round its foot) and corner posts.
    Above the ground storey, a storey starts with the floor under it, the
    floor's block inside its walls (a thick floor: the walls' block under
    its top row). The top storey may have a floor over it too, under the
    roof (`box.lid`), its walls carried up round it."""
    b = box.storey_box(i)
    x0, x1, z0, z1 = b.x0, b.x1, b.z0, b.z1
    lid = box.thick if box.lid and i == box.storeys - 1 else 0
    y0 = box.storey_base(i) - (box.thick if i else 0)
    y1 = box.storey_base(i) + box.height_of(i) - 1 + lid
    cap = box.top if box.rows else y1               # walls said in rows: cut off at their top row
    if y0 > cap:
        return
    lid_y, y1 = y1 - lid + 1, min(y1, cap)          # the floor over it from its natural top
    if b.shape:                                     # round or an octagon (plan.py)
        _plan_storey(w, box, i, b, y0, y1, lid_y if lid else None, cap)
        return
    w.hollow(x0, y0, z0, x1, y1, z1, box.walls_of(i))
    if i and i in box.tiers and box.tiers[i].block:   # a tier's own walls from its floor up; the floor's rows the one's below
        w.hollow(x0, y0, z0, x1, box.storey_base(i) - 1, z1, box.walls_of(i - 1))
    room = x1 - x0 > 1 and z1 - z0 > 1              # a box 2 deep (or wide) has no room inside
    if room:
        w.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1, z1 - 1)
    floors = [(y0, box.upper_floor)] if i else []   # the floor under it, by its top row, and over it
    floors += [(lid_y, box.lid)] if lid else []
    for y, top in floors if room else ():
        for k in range(min(box.thick, cap - y + 1)):
            w.fill(x0 + 1, y + k, z0 + 1, x1 - 1, y + k, z1 - 1, top if k == box.thick - 1 else box.walls)
    posts = box.corners_of(i)
    for x, z in ((x0, z0), (x1, z1)) if i and box.upstairs else ():   # the beam round its foot
        w.fill(x0 + 1, y0, z, x1 - 1, y0, z, posts, axis='x')
        w.fill(x, y0, z0 + 1, x, y0, z1 - 1, posts, axis='z')
    for x in (x0, x1):                              # corner posts
        for z in (z0, z1):
            w.fill(x, y0, z, x, y1, z, posts)
    if not i and box.foot:                          # a band round the lowest row that shows
        yf = max(y0, 0)                             # (on a sunk box, the one at the grass)
        yt = min(yf + box.foot_rows - 1, y1)        # 'cobblestone 2 high at the foot': its rows
        w.hollow(x0, yf, z0, x1, yt, z1, box.foot)
        if room:
            w.clear(x0 + 1, yf, z0 + 1, x1 - 1, yt, z1 - 1)
    for x, z in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)) if not i and box.pier else ():   # each post on its pier
        w.put(x, max(y0, 0), z, box.pier)


def _plan_storey(w, box, i, b, y0, y1, lid_y, cap):
    """Storey i of a box with a plan (its box b, rows y0..y1): the walls'
    block round the plan's ring, the room inside cleared, the floor under
    it (above the ground storey) and the floor over it (`lid_y`) inside the
    ring, and on the ground storey the foot round the ring's lowest row."""
    room, wall = inside(b), [(x, z) for x, z, _ in plan_rim(b)]
    for x, z in wall:
        w.fill(x, y0, z, x, y1, z, box.walls_of(i))
    for x, z in room:
        for y in range(y0, y1 + 1):
            w.remove(x, y, z)
    floors = [(y0, box.upper_floor)] if i else []
    floors += [(lid_y, box.lid)] if lid_y is not None else []
    for y, top in floors:
        for k in range(min(box.thick, cap - y + 1)):
            w.put_cells(sorted(room), y + k, top if k == box.thick - 1 else box.walls)
    if not i and box.foot:                          # the lowest row that shows, or rows
        for y in range(max(y0, 0), min(max(y0, 0) + box.foot_rows, y1 + 1)):
            w.put_cells(wall, y, box.foot)


def _door_spot(b, place, wide=1):
    """Where a door goes: the middle of its wall (for a pair, the two blocks
    nearest it, the lower x or z when they can't be centred) -> (x, z of
    the first, the way the wall faces)."""
    dx, dz = OUT['front' if place == 'wing front' else place]
    x = (b.x0 + b.x1 + 1 - wide) // 2 if not dx else b.x0 if dx < 0 else b.x1
    z = (b.z0 + b.z1 + 1 - wide) // 2 if not dz else b.z0 if dz < 0 else b.z1
    return x, z, (dx, dz)


def _pair(place, x, z, wide):
    """A door's blocks along its wall from the first at (x, z) -> [(x, z)]."""
    dx, dz = OUT['front' if place == 'wing front' else place]
    return [(x + i * abs(dz), z + i * abs(dx)) for i in range(wide)]


def _walls(box, doors, shut):
    """A box's walls as [(name, cells, axis)]: the cells between its corners, less
    each door (`doors`: [(x, z)]) and a block either side of it. The `shut`
    wall ('left' or 'right') is left out: it is shared with a wing."""
    walls = faces(box)                              # between the corners, or a plan's flat faces
    return [(name, [(x, z) for x, z in cells if all(max(abs(x - dx), abs(z - dz)) > 1 for dx, dz in doors)],
             'x' if name in ('front', 'back') else 'z') for name, cells in walls.items() if name != shut]


def _beside(a, b):
    """Whether blocks (x, z) a and b are next to each other along a wall."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def _spread(w, windows, s, wall, cells, axis, y, blocked, k=None):
    """Storey s's windows in one wall (`wall`: its name; `cells`: [(x, z)] between its
    corners and clear of doors), from row y up: the wall shared out into
    equal stretches, a window (its panes nearest the middle) in each; as
    many as fit with wall either side of each (`k` of them, or the wall's
    number). A window where blocked(panes, rows) is left as wall."""
    wide = windows.of(s, 'wide', wall)
    ends = [0] + [i for i in range(1, len(cells)) if not _beside(cells[i - 1], cells[i])] + [len(cells)]
    fit = sum((b - a + 1) // (wide + 1) for a, b in zip(ends, ends[1:]))
    k = min(windows.count(s, wall) if k is None else k, fit)
    return _panes(w, windows, s, [cells[at:at + wide] for at in
                                  (int((i + 0.5) * len(cells) / k + 0.5 - wide / 2) for i in range(k))],
                  axis, y, blocked)


def _panes(w, windows, s, panes, axis, y, blocked):
    """Storey s's windows, each its panes ([(x, z)] along a wall) from row y
    up, as tall as the storey's windows; one where blocked(panes, rows) is
    left as wall, and so is a pair split by a door -> [(pane, why)] of the
    ones left as wall, `why` what blocked(...) said (or 'a door')."""
    left = []
    for pane in panes:
        rows = range(y, y + windows.of(s, 'tall'))
        why = 'a door' if len(pane) == 2 and not _beside(*pane) else blocked(pane, rows)
        if why:
            left.append((pane, why))
            continue                                    # (a pair split by a door)
        for x, z in pane:
            for yy in rows[:-1] if windows.arched else rows:   # an arch's row is its own
                _glaze(w, x, yy, z, windows.block, axis)
                windows.holes += [(x, yy, z)] if windows.block == OPEN else []
            windows.cells.append((x, y, z))
            windows.heights[(x, y, z)] = len(rows)
        if windows.arched:
            _arch(w, pane, rows[-1], windows.arch, axis)
    return left


def _glaze(w, x, y, z, block, axis):
    """One block of a window: its pane, or for an open window, nothing."""
    w.remove(x, y, z) if block == OPEN else w.put(x, y, z, block, axis=axis)


def _no_round_arch(src, n, value, example):
    """Stop on a round arch: Mason's one arch is pointed."""
    if re.search(r'\b(round|rounded|semicircular)( arch(es|ed)?)?\b', value):
        _err(src, n, f"Mason's arch is a pointed one, stepped in from stairs: write it like '{example}'")


def _arch(w, pair, y, block, axis):
    """A pointed arch in row y of a pair of blocks along a wall: an
    upside-down stair in each, its lower step at the outer side, so the
    opening steps in to a point in the middle."""
    for (x, z), way in zip(pair, '-+'):
        w.put(x, y, z, block, facing=way + axis, half='top')


def _lean_to(w, rows, high, stairs, facing, steep=False):
    """A lean-to roof: rows of (x, z), from the low edge to the high one,
    stairs (facing up the slope) and slabs in turn, climbing one block for
    every two, the last row at y = high; `steep`: all stairs, climbing a
    block for every one. Returns each row's y."""
    n = len(rows)
    ys = [high - (n - 1 - k) if steep else high - n // 2 + (k + 1) // 2 for k in range(n)]
    for k, (row, y) in enumerate(zip(rows, ys)):
        for x, z in row:
            if k % 2 and not steep:
                w.put(x, y, z, stairs.replace('_stairs', '_slab'))
            else:
                w.put(x, y, z, stairs, facing=facing)
    return ys


def _posts(w, box, z, y0, y1, block):
    """A post at each front corner of a patio or balcony -> [(x, z)]."""
    for x in (box.x0, box.x1):
        w.fill(x, y0, z, x, y1, z, block)
    return [(box.x0, z), (box.x1, z)]


def _fence(block):
    """The fence of a wood's block ('spruce_planks' -> 'spruce_fence'); oak for any other block."""
    wood = block.removesuffix('_planks')
    return wood + '_fence' if wood + '_fence' in PALETTE else 'oak_fence'
