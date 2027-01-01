"""The word `plan:`: the box's shape seen from above.

`plan: round` makes the box a round tower or drum: the cells of the box's
square whose middles lie within half its width of the middle, as a
Minecraft circle is built (7 wide: rows 3, 5, 7, 7, 7, 5, 3). `plan:
octagon` cuts the square's corners at 45 degrees instead, as far in as a
regular octagon's (11 wide: 3 in, rows 5, 7, 9, 11, ..., 9, 7, 5). Its
walls are the cells with a side outside, one block thick, meeting corner
to corner on the slants. Everything built round the walls follows the
plan: each storey's walls and the floors inside them, the foot, a band
and a band at the top, weathering, a plinth, storeys set back (each tier
the same shape, smaller), a flat roof (its slabs, parapet and merlons)
and a spire, which becomes a cone of rings of the same shape. Doors and
windows go in the four flat faces, front, back, left and right. A word
that can't follow the plan yet stops with a message.

`box:` still says the size: the square the plan fills (`box: 7 wide, 7
deep, 5 tall`). Left out, the plan is the box's square.
"""
import math
import re
from dataclasses import dataclass

from .reading import _err, _phrases

SHAPES = {'round': 'round', 'circle': 'round', 'circular': 'round', 'a circle': 'round',
          'octagon': 'octagon', 'octagonal': 'octagon', 'an octagon': 'octagon', 'eight-sided': 'octagon',
          'square': '', 'rectangle': '', 'rectangular': '', 'a square': ''}
EXAMPLE = 'plan: round'


@dataclass
class Plan:
    shape: str            # 'round', 'octagon', or '' for the box's square


# ------------------------------------------------------------------ reading
def read_plan(src, n, value):
    """'round' (or 'circle', 'circular'), 'octagon' (or 'octagonal'),
    'square' -> a Plan."""
    parts = _phrases(value)
    shape = [SHAPES[p] for p in parts if p in SHAPES]
    rest = [p for p in parts if p not in SHAPES]
    if rest:
        cut = next((p for p in rest if re.search(r'\b(cut|chamfer(ed)?|corners?)\b', p)), None)
        _err(src, n, f"'{cut}': an octagon's corners are cut as a regular octagon's, as far in as its width "
                     f"says: write 'plan: octagon'" if cut else
                     f"'{rest[0]}': a plan is round, octagon or square, like '{EXAMPLE}' or 'plan: octagon'")
    if len(shape) != 1:
        _err(src, n, f"say one shape, like '{EXAMPLE}'")
    return Plan(shape[0])


# ------------------------------------------------------------------ shapes
def cut(width):
    """How far in an octagon `width` across cuts its corners: a regular
    octagon's, width / (2 + sqrt 2), to the nearest block (7: 2, 9 and
    11: 3)."""
    return int(width / (2 + math.sqrt(2)) + 0.5)


def shape_cells(shape, x0, z0, width, depth, chamfer=None):
    """The cells (x, z) of a plan filling the box x0.. (width), z0..
    (depth): the whole box for a square (''); an octagon's corners cut
    `chamfer` in when given, else as a regular octagon's (`cut`)."""
    xs, zs = range(x0, x0 + width), range(z0, z0 + depth)
    if not shape:
        return {(x, z) for x in xs for z in zs}
    if shape == 'round':                                # a cell's middle within width / 2 of the box's
        cx, cz, r = x0 + width / 2, z0 + depth / 2, width / 2
        return {(x, z) for x in xs for z in zs if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r}
    c, x1, z1 = cut(min(width, depth)) if chamfer is None else chamfer, x0 + width - 1, z0 + depth - 1
    return {(x, z) for x in xs for z in zs if min(x - x0, x1 - x) + min(z - z0, z1 - z) >= c}


def cells(b, grow=0):
    """The cells of box b's plan, `grow` blocks bigger on every side (a
    roof's overhang; less than 0, smaller)."""
    return shape_cells(b.shape, b.x0 - grow, b.z0 - grow, b.width + 2 * grow, b.depth + 2 * grow)


def ring(shape):
    """A plan's wall: its cells with a side outside it."""
    return {(x, z) for x, z in shape if any((x + dx, z + dz) not in shape for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def inward(b, x, z):
    """The way from a wall cell toward box b's middle, along the axis it is
    further out on ('+z' from the front; the front and back first where
    both are as far): a stair on it faces that way."""
    dx, dz = x + 0.5 - (b.x0 + b.width / 2), z + 0.5 - (b.z0 + b.depth / 2)
    if abs(dz) * b.width >= abs(dx) * b.depth:
        return '+z' if dz < 0 else '-z'
    return '+x' if dx < 0 else '-x'


def rim(b):
    """Box b's wall cells -> [(x, z, axis)], the axis the wall runs along
    there: for a square, its edge (the front and back x, the sides z); for
    a plan, its ring, each cell along the face it is nearest."""
    if not b.shape:
        return [(x, z, 'x') for x in range(b.x0, b.x1 + 1) for z in (b.z0, b.z1)] + \
               [(x, z, 'z') for x in (b.x0, b.x1) for z in range(b.z0 + 1, b.z1)]
    return [(x, z, 'x' if inward(b, x, z)[1] == 'z' else 'z') for x, z in sorted(ring(cells(b)))]


def inside(b):
    """The cells inside box b's walls."""
    if not b.shape:
        return {(x, z) for x in range(b.x0 + 1, b.x1) for z in range(b.z0 + 1, b.z1)}
    c = cells(b)
    return c - ring(c)


def faces(b):
    """Box b's four flat faces -> {wall: [(x, z)]}: for a square, each wall
    between its corners; for a plan, the straight run at its edge
    (round 7: 3 blocks, octagon 11: 5)."""
    if not b.shape:
        return {'front': [(x, b.z0) for x in range(b.x0 + 1, b.x1)], 'back': [(x, b.z1) for x in range(b.x0 + 1, b.x1)],
                'left': [(b.x0, z) for z in range(b.z0 + 1, b.z1)], 'right': [(b.x1, z) for z in range(b.z0 + 1, b.z1)]}
    c = cells(b)
    return {'front': sorted((x, z) for x, z in c if z == b.z0), 'back': sorted((x, z) for x, z in c if z == b.z1),
            'left': sorted((x, z) for x, z in c if x == b.x0), 'right': sorted((x, z) for x, z in c if x == b.x1)}


# ------------------------------------------------------------------ laying out
NOT_YET = (('wing', 'a wing'), ('jetty', 'a jetty'), ('patio', 'a patio'), ('balcony', 'a balcony'),
           ('tower', 'a tower'), ('chimney', 'a chimney'), ('dormers', 'dormers'), ('cellar', 'a cellar'),
           ('open to', 'an opening into another building'))


def check_plan(box, got, fail):
    """A round box is as wide as it is deep, and big enough for a room; and
    nothing it can't have yet: a word that doesn't follow the plan."""
    if not box.shape:
        return
    what = 'round' if box.shape == 'round' else 'an octagon'
    if box.width != box.depth:
        fail('plan', f"a {box.shape} plan is as wide as it is deep: make the box {box.width} wide and "
                     f"{box.width} deep" if box.shape == 'round' else
                     f"an octagon is as wide as it is deep so far: make the box {box.width} wide and {box.width} deep")
    if box.width < 5:
        fail('plan', f"a {box.shape} plan needs a box at least 5 wide, for a room inside its walls")
    for word, thing in NOT_YET:
        if word in got:
            fail(word, f"a plan {what} can't have {thing} so far: leave out one or the other")
    if got.get('foundation') and got['foundation'].sunk:
        fail('foundation', f"a plan {what} can't have a sunk foundation so far: leave out one or the other")
    if 'corners' in got:
        fail('corners', f"a plan {what} has no corners for posts: leave out the corners line")
    if box.posts or box.open or box.corners_out:
        fail('walls', f"a plan {what} can't have {'posts' if box.posts else 'open walls'} along its walls so far: "
                      f"leave them out")
    roof = got.get('roof')
    if roof and roof.style not in ('flat', 'spire'):
        fail('roof', f"a plan {what} takes a flat roof or a spire (a cone) so far, not a {roof.style} roof")
    if roof and roof.corbel:
        fail('roof', f"a corbelled deck steps out round a square box so far: leave out the corbels")
    if roof and roof.spire:
        fail('roof', f"a spire on the deck stands on a square box so far: make the roof the spire, "
                     f"like 'roof: spire, deepslate tiles'")
    stairs = got.get('stairs')
    if stairs and not (getattr(stairs, 'winding', False) or getattr(stairs, 'curved', False)):
        fail('stairs', f"straight stairs don't fit a plan {what}: make them 'curved' or 'winding', or leave "
                       f"them out for the ladder")


def check_plan_door(box, door, spots, fail):
    """Each door in a flat face of the plan, clear of its slants."""
    if not box.shape or not door:
        return
    flat = faces(box)
    from .geometry import _pair
    for place, (b, x, z, _) in spots.items():
        if any((cx, cz) not in flat[place] for cx, cz in _pair(place, x, z, door.wide)):
            fail('door', f"the {place} door is off its flat face, {len(flat[place])} blocks wide: "
                         f"move it less, or make the box wider")


def ladder_spot(b, avoid=(), right=False):
    """Where the ladder climbs in box b: against the back wall, at the
    left end of its flat face (a square: the inside back-left corner), or
    with `right` its right end ('ladder: back right') -> (x, z) of the wall
    behind it; the ladder is a block in front. `avoid`: (x0, x1, z0, z1) of
    towers standing in the room's corners, the ladder the first block along
    clear of them."""
    back = faces(b)['back']
    if right:
        back = back[::-1]
    for x, z in back:
        if not any(x0 <= x <= x1 and z0 <= z - 1 <= z1 for x0, x1, z0, z1 in avoid):
            return x, z
    return back[0]
