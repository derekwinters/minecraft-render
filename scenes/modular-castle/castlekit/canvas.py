"""A building's local frame on a shared World.

Forms and parts draw in the building's own frame:
    x  along the wall the building connects to (left -> right seen from the field)
    y  up, 0 = the building's walking level (floor surface)
    z  into the ward, 0 = the field face of the curtain it connects to
       (negative z is outside, toward the field)
The ward places that frame with an origin and a quarter-turn rotation, so a
form never knows which wall, plot or world it is on. Direction properties
(facing, wall, axis) are turned with the blocks.

Ring pieces (curtain, wall towers) use the castle kit's side frames instead
(`Canvas.side`): u along the side, increasing with ward x (front, back) or
ward z (left, right), and d from the field face into the ward. On the back
and left sides that frame is a mirror image, as in kit.frame(); door hinges
are then kept as written (the kit names them in the ward's sense).
"""
from blockrender.world import Block

CW = {'+x': '+z', '+z': '-x', '-x': '-z', '-z': '+x'}   # quarter turn clockwise from above
VEC = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
DIR = {v: k for k, v in VEC.items()}
# kit side frames: (ward dx, dz) = (a u + b d, c u + e d) -> axes (a, b, c, e)
SIDE_AXES = {'front': (1, 0, 0, 1), 'back': (1, 0, 0, -1),
             'left': (0, 1, 1, 0), 'right': (0, -1, 1, 0)}


def _rng(a, b):
    lo, hi = (a, b) if a <= b else (b, a)
    return range(lo, hi + 1)


class Canvas:
    def __init__(self, world, origin=(0, 0, 0), rotate=0, roles=None, axes=None):
        self.world = world
        self.origin = tuple(origin)
        self.rotate = rotate % 4
        self.axes = axes                     # kit side frame (a, b, c, e), or None
        self.R = roles                       # role resolver (style.Roles)

    @classmethod
    def side(cls, world, ring, side, y0, roles):
        """The kit's frame of one side of a ring (x0, x1, z0, z1, field faces):
        local (u, y, d) with u 0 at the ring's low corner and d 0 the field face."""
        rx0, rx1, rz0, rz1 = ring
        o = {'front': (rx0, rz0), 'back': (rx0, rz1), 'left': (rx0, rz0),
             'right': (rx1, rz0)}[side]
        return cls(world, (o[0], y0, o[1]), roles=roles, axes=SIDE_AXES[side])

    def with_roles(self, roles):
        return Canvas(self.world, self.origin, self.rotate, roles, self.axes)

    # ------------------------------------------------------------ mapping
    def pos(self, x, y, z):
        if self.axes:
            a, b, c, e = self.axes
            ox, oy, oz = self.origin
            return ox + a * x + b * z, oy + y, oz + c * x + e * z
        for _ in range(self.rotate):
            x, z = -1 - z, x
        ox, oy, oz = self.origin
        return x + ox, y + oy, z + oz

    def point(self, x, y, z):
        """Continuous point (for labels) -> ward frame."""
        if self.axes:
            a, b, c, e = self.axes
            ox, oy, oz = self.origin
            px = ox + a * x + b * z + (1 if a + b < 0 else 0)
            pz = oz + c * x + e * z + (1 if c + e < 0 else 0)
            return px, oy + y, pz
        for _ in range(self.rotate):
            x, z = -z, x
        ox, oy, oz = self.origin
        return x + ox, y + oy, z + oz

    def box(self, x0, x1, z0, z1):
        """Local footprint -> ward footprint (x0, x1, z0, z1), sorted."""
        a, c = self.pos(x0, 0, z0), self.pos(x1, 0, z1)
        return min(a[0], c[0]), max(a[0], c[0]), min(a[2], c[2]), max(a[2], c[2])

    def dir(self, d):
        if self.axes:
            if d not in VEC:
                return d
            a, b, c, e = self.axes
            u, v = VEC[d]
            return DIR[(a * u + b * v, c * u + e * v)]
        for _ in range(self.rotate):
            d = CW.get(d, d)
        return d

    def _turns_axes(self):
        return self.axes[1] != 0 if self.axes else self.rotate % 2

    def _props(self, props):
        if not self.rotate and (not self.axes or self.axes == (1, 0, 0, 1)):
            return props
        p = dict(props)
        for k in ('facing', 'wall'):
            if k in p:
                p[k] = self.dir(p[k])
        if self._turns_axes() and p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
        return p

    # ------------------------------------------------------------ drawing (roles)
    def put(self, x, y, z, role, **props):
        """Place the block of `role` (a role name, resolved by the style)."""
        self.world.blocks[self.pos(x, y, z)] = Block(self.R(role), self._props(props))

    def put_block(self, x, y, z, block, **props):
        """Place a literal block id (only for things that are not style roles)."""
        self.world.blocks[self.pos(x, y, z)] = Block(block, self._props(props))

    def door(self, x, y, z, role='door', facing='-z', hinge='left'):
        """2-tall door, lower half at (x, y, z) (as World.door)."""
        for half, dy in (('lower', 0), ('upper', 1)):
            self.put(x, y + dy, z, role, facing=facing, hinge=hinge, open=False, half=half)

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
