"""A building's local frame on a shared World.

Forms and parts draw in the building's own frame:
    x  along the wall the building connects to (left -> right seen from the field)
    y  up, 0 = the building's walking level (floor surface)
    z  into the ward, 0 = the field face of the curtain it connects to
       (negative z is outside, toward the field)
The ward places that frame with an origin and a quarter-turn rotation, so a
form never knows which wall, plot or world it is on. Direction properties
(facing, wall, axis) are turned with the blocks.
"""
from blockrender.world import Block

CW = {'+x': '+z', '+z': '-x', '-x': '-z', '-z': '+x'}   # quarter turn clockwise from above


def _rng(a, b):
    lo, hi = (a, b) if a <= b else (b, a)
    return range(lo, hi + 1)


class Canvas:
    def __init__(self, world, origin=(0, 0, 0), rotate=0, roles=None):
        self.world = world
        self.origin = tuple(origin)
        self.rotate = rotate % 4
        self.R = roles                       # role resolver (style.Roles)

    # ------------------------------------------------------------ mapping
    def pos(self, x, y, z):
        for _ in range(self.rotate):
            x, z = -1 - z, x
        ox, oy, oz = self.origin
        return x + ox, y + oy, z + oz

    def point(self, x, y, z):
        """Continuous point (for labels) -> ward frame."""
        for _ in range(self.rotate):
            x, z = -z, x
        ox, oy, oz = self.origin
        return x + ox, y + oy, z + oz

    def box(self, x0, x1, z0, z1):
        """Local footprint -> ward footprint (x0, x1, z0, z1), sorted."""
        a, c = self.pos(x0, 0, z0), self.pos(x1, 0, z1)
        return min(a[0], c[0]), max(a[0], c[0]), min(a[2], c[2]), max(a[2], c[2])

    def dir(self, d):
        for _ in range(self.rotate):
            d = CW.get(d, d)
        return d

    def _props(self, props):
        if not self.rotate:
            return props
        p = dict(props)
        for k in ('facing', 'wall'):
            if k in p:
                p[k] = self.dir(p[k])
        if self.rotate % 2 and p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
        return p

    # ------------------------------------------------------------ drawing (roles)
    def put(self, x, y, z, role, **props):
        """Place the block of `role` (a role name, resolved by the style)."""
        self.world.blocks[self.pos(x, y, z)] = Block(self.R(role), self._props(props))

    def put_block(self, x, y, z, block, **props):
        """Place a literal block id (only for things that are not style roles)."""
        self.world.blocks[self.pos(x, y, z)] = Block(block, self._props(props))

    def get(self, x, y, z):
        return self.world.blocks.get(self.pos(x, y, z))

    def is_role(self, x, y, z, role):
        b = self.get(x, y, z)
        return b is not None and b.name == self.R(role)

    def remove(self, x, y, z):
        self.world.blocks.pop(self.pos(x, y, z), None)

    def fill(self, x0, y0, z0, x1, y1, z1, role, **props):
        for x in _rng(x0, x1):
            for y in _rng(y0, y1):
                for z in _rng(z0, z1):
                    self.put(x, y, z, role, **props)

    def hollow(self, x0, y0, z0, x1, y1, z1, role, **props):
        xs, ys, zs = _rng(x0, x1), _rng(y0, y1), _rng(z0, z1)
        for x in xs:
            for y in ys:
                for z in zs:
                    if x in (xs[0], xs[-1]) or y in (ys[0], ys[-1]) or z in (zs[0], zs[-1]):
                        self.put(x, y, z, role, **props)

    def clear(self, x0, y0, z0, x1, y1, z1):
        for x in _rng(x0, x1):
            for y in _rng(y0, y1):
                for z in _rng(z0, z1):
                    self.remove(x, y, z)
