"""The word `chimney:`: a one-block stack, outside the box or inside it.

`chimney: back right, bricks` stands a column of bricks beside the right
wall at the back corner; `chimney: left` stands it against the middle of
the left wall. It runs from the ground to 2 blocks above the top of the
roof. `with a hearth` (for a chimney in the middle of a wall) puts a
fire in the wall at floor level, the chimney behind it. An outside
chimney can't go inside the wing, in a wall's middle where a door is, or
off the site.

`chimney: inside, back right` stands the stack in the room instead, one
block in from both walls at that corner (the corner itself stays free
for a ladder or stairs), from the floor up through every floor and the
roof. `with a hearth` puts a fire in its foot, open above it.
"""
from dataclasses import dataclass

from .geometry import _door_spot
from .reading import OUT, _block, _err, _flag, _no_stray_not, _parts, _spot

HEARTH_BLOCK = 'campfire'     # the fire in a hearth


@dataclass
class Chimney:
    """A one-block column: outside the box, beside a side wall at one corner
    or against the middle of a wall, with a hearth in the wall if asked;
    or inside, a block in from both walls at a corner, with a fire in its foot."""
    place: str            # a wall ('left': against its middle) or a corner ('back right')
    block: str | None     # None until the theme gives it
    hearth: bool = False  # a fire at floor level: in the wall in front of it, or in its foot inside
    inside: bool = False  # in the room, up through the floors and the roof
    fire: tuple = ()      # (x, y, z) of the fire, set when built
    x: int = 0            # the column, set when built
    z: int = 0
    top: int = 0          # y of its top block

    wall = property(lambda self: self.place if self.place in OUT else '')
    back = property(lambda self: 'back' in self.place)
    right = property(lambda self: 'right' in self.place)


# ------------------------------------------------------------------ reading
def read_chimney(src, n, value):
    """'back right, bricks' or 'left, stone bricks, with a hearth' (any
    order; the block may be left out) -> a Chimney."""
    hearth, value = _flag(src, n, value, ('with a hearth', 'hearth', 'with a fireplace', 'fireplace'))
    inside, value = _flag(src, n, value, ('inside', 'indoors', 'in the house', 'inside the house'))
    _no_stray_not(src, n, value, ['with a hearth', 'inside'])
    where, block = _parts(src, n, value, _spot, 'chimney: left, stone bricks, with a hearth')
    if where is None:
        _err(src, n, "which corner? An inside chimney stands at one, like 'chimney: inside, back right'" if inside
             else "where? Write a wall ('left', 'right', 'back') or a corner ('back right')")
    if inside and where in OUT:
        _err(src, n, "an inside chimney stands at a corner so far: write it like 'chimney: inside, back right'")
    if hearth and where not in OUT and not inside:
        _err(src, n, "a hearth is in the middle of a wall: write it like 'chimney: left, with a hearth', "
                     "or put the chimney inside, like 'chimney: inside, back right, with a hearth'")
    return Chimney(where, _block(src, n, block), bool(hearth), bool(inside))


# ------------------------------------------------------------------ laying out
def place_chimney(site, box, wing, ch, places, fail):
    """Where the column goes: outside its wall's middle, or beside a corner;
    not inside the wing, not where a door is, and on the site. A hearth is
    in the wall in front of it, at floor level."""
    if ch.inside:                                   # a block in from both walls at its corner
        if box.width < 5 or box.depth < 5:
            fail('chimney', 'an inside chimney stands a block in from both walls: the box must be at least '
                            '5 wide and 5 deep')
        ch.x, ch.z = box.x1 - 2 if ch.right else box.x0 + 2, box.z1 - 2 if ch.back else box.z0 + 2
        ch.fire = (ch.x, box.base, ch.z) if ch.hearth else ()
        return
    side = ch.wall or ('right' if ch.right else 'left')
    if wing and side in ('left', 'right') and ch.right == wing.right:
        fail('chimney', f"the chimney would be inside the wing: put it on the "
                        f"{'left' if wing.right else 'right'}")
    if ch.wall in places:
        fail('chimney', f"the {ch.wall} wall has a door in its middle: put the chimney on another wall")
    if ch.wall:
        x, z, (dx, dz) = _door_spot(box, ch.wall)
        ch.x, ch.z = x + dx, z + dz
    else:
        ch.x, ch.z = box.x1 + 1 if ch.right else box.x0 - 1, box.z1 if ch.back else box.z0
    if not (0 <= ch.x < site.width and 0 <= ch.z < site.depth):
        fail('chimney', 'there is no room on the site beside the box for the chimney: move the box with at:')
    if ch.hearth:                                   # in the wall, at floor level
        ch.fire = (x, box.base, z)


def clearance(ch):
    """What the stairs must keep clear of -> [(what, (x, z))]: the block in
    front of a hearth in a wall; an inside stack, and with a hearth every
    block round it. (An inside stack is two blocks from every wall, so
    never just inside a door.)"""
    if not ch.inside:
        return [('hearth', (2 * ch.fire[0] - ch.x, 2 * ch.fire[2] - ch.z))] if ch.hearth else []
    return [('chimney', (ch.x, ch.z))] + [('hearth', (ch.x + dx, ch.z + dz)) for dx, dz in OUT.values()
                                          if ch.hearth]


# ------------------------------------------------------------------ building
def build_chimney(w, box, ch, roof):
    """The column, from the ground (inside: the floor) to 2 blocks above the
    roof's top (or the walls' top), and the hearth's fire (inside: in its
    foot, open above)."""
    ch.top = (roof.ridge_y if roof else box.top) + 2
    w.fill(ch.x, box.base if ch.inside else 0, ch.z, ch.x, ch.top, ch.z, ch.block)
    if ch.hearth:
        w.put(*ch.fire, HEARTH_BLOCK)
    if ch.hearth and ch.inside:                     # the fireplace's mouth
        w.remove(ch.x, box.base + 1, ch.z)
