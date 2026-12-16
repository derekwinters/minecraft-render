"""World handedness for the library's renders of the ward.

The ward's design frame is the world's (wards/v10_ward.json faces north: design x is
world X, east; design z is world Z, south; Ward.placement() only turns and shifts).
Minecraft's frame is right-handed: facing south (+Z), east (+X) is on your LEFT. The
library draws +x to the RIGHT while looking along +z, so a render straight from the
design frame is a mirror image of the world (seen from above its compass reads N, W,
S, E clockwise).

Render a world-true picture by mirroring the design frame in x for the view only:
the blocks with `world(w)`, every label point with `pt(q)` (or `L(...)` here), clip
ranges with `clip(c)` and the compass with `rose(r)`. After the mirror, library -x is
design +x (east), so iso('front-right') looks from the north-WEST, iso('front-left')
from the north-east, iso('back-left') from the south-east and iso('back-right') from
the south-west. The data, the exports and the world mapping are not touched.
"""
from blockrender import L as _L
from blockrender.export import Placement

MIRROR = Placement(mirror_x=True)        # x -> -1 - x (blocks), facings and hinges mirrored
_FLIP = {'+x': '-x', '-x': '+x'}


def world(w):
    """The design-frame World mirrored in x: drawn by the library, it reads as the world."""
    return MIRROR.apply(w)


def pt(q):
    """A continuous design point (label anchor) in the mirrored frame."""
    return (-q[0], q[1], q[2])


def L(text, at, side='auto'):
    """blockrender.L with its point in the mirrored frame."""
    return _L(text, pt(at), side)


def clip(c):
    """A render clip dict with its inclusive x block range mirrored."""
    if not c or 'x' not in c:
        return c
    a, b = c['x']
    return dict(c, x=(None if b is None else -1 - b, None if a is None else -1 - a))


def rose(r):
    """A Ward.rose() compass dict for the mirrored frame."""
    return {_FLIP.get(k, k): v for k, v in r.items()}
