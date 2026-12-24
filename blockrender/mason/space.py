"""Directions, boxes and named anchors.

Mason uses the repo's coordinates (x left -> right across the front, y up,
z into the build) but lets a file name its own FRONT (`front: +z`), so a
build can say "front", "back", "left", "right" (the house vocabulary)
instead of "+z" / "-x". An optional COMPASS (`compass: north -z`) adds
"north", "east", ... as aliases.

The viewer stands at the front looking into the build: "left" and "right" are
theirs. A plan grid is a top view with the front at the bottom, so "left" is
on the grid's left: the grid's rows run from the back to the front and its
columns from the viewer's left to their right.
"""
from .syntax import MasonError, suggest

VEC = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
DIR = {v: k for k, v in VEC.items()}
OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z', '+y': '-y', '-y': '+y'}
CW = {'-z': '+x', '+x': '+z', '+z': '-x', '-x': '-z'}       # quarter turn clockwise from above


def right_of(look):
    """The viewer's right hand when looking along `look` (repo coordinates:
    looking +z, the right hand is +x)."""
    dx, dz = VEC[look]
    return DIR[(dz, -dx)]


class Frame:
    """The file's orientation words -> '+x' / '-z' / ..."""

    def __init__(self, front='-z', north=None):
        self.front = front
        look = OPP[front]
        self.right = right_of(look)
        self.left = OPP[self.right]
        self.words = {'front': front, 'back': look, 'right': self.right, 'left': self.left,
                      'forward': front, 'up': '+y', 'down': '-y',
                      '+x': '+x', '-x': '-x', '+z': '+z', '-z': '-z', '+y': '+y', '-y': '-y'}
        self.compass = {}
        if north:
            east = CW[north]
            south = CW[east]
            west = CW[south]
            self.compass = {'north': north, 'east': east, 'south': south, 'west': west}
            self.words.update(self.compass)

    def dir(self, word, where=None, flat=False):
        w = word.lower()
        if w in self.words and not (flat and w in ('up', 'down', '+y', '-y')):
            return self.words[w]
        if w in ('north', 'south', 'east', 'west'):
            msg = f'"{word}" needs a compass line first, e.g. "compass: north -z"'
        else:
            msg = f'unknown direction "{word}"{suggest(w, self.words)}'
        raise (where.error(msg) if where is not None else MasonError(msg))

    def name(self, d):
        """The house word for a direction: front, back, left, right (then compass)."""
        for k in ('front', 'back', 'left', 'right'):
            if self.words[k] == d:
                return k
        for k, v in self.compass.items():
            if v == d:
                return k
        return d

    def rose(self):
        """{'+x': 'E', ...} for render(compass=...) when a compass is set."""
        return {v: k[0].upper() for k, v in self.compass.items()} or None


class Box:
    """Inclusive cell box."""

    def __init__(self, x0, x1, y0, y1, z0, z1):
        self.x0, self.x1 = min(x0, x1), max(x0, x1)
        self.y0, self.y1 = min(y0, y1), max(y0, y1)
        self.z0, self.z1 = min(z0, z1), max(z0, z1)

    def __repr__(self):
        return (f'x {self.x0}..{self.x1}, y {self.y0}..{self.y1}, z {self.z0}..{self.z1}')

    def __eq__(self, o):
        return isinstance(o, Box) and self.t() == o.t()

    def t(self):
        return (self.x0, self.x1, self.y0, self.y1, self.z0, self.z1)

    def cells(self):
        for x in range(self.x0, self.x1 + 1):
            for y in range(self.y0, self.y1 + 1):
                for z in range(self.z0, self.z1 + 1):
                    yield (x, y, z)

    def size(self):
        return (self.x1 - self.x0 + 1, self.y1 - self.y0 + 1, self.z1 - self.z0 + 1)

    def replace(self, **kw):
        d = dict(x0=self.x0, x1=self.x1, y0=self.y0, y1=self.y1, z0=self.z0, z1=self.z1)
        d.update(kw)
        return Box(**d)

    def face(self, d):
        """The 1-thick slab of the box on side d."""
        return {'+x': self.replace(x0=self.x1), '-x': self.replace(x1=self.x0),
                '+z': self.replace(z0=self.z1), '-z': self.replace(z1=self.z0),
                '+y': self.replace(y0=self.y1), '-y': self.replace(y1=self.y0)}[d]

    def inset(self, n=1):
        b = Box(self.x0 + n, self.x1 - n, self.y0, self.y1, self.z0 + n, self.z1 - n)
        if self.x1 - self.x0 < 2 * n or self.z1 - self.z0 < 2 * n:
            raise ValueError(f'box {self} is too small to inset by {n}')
        return b

    def shift(self, d, n):
        if d in ('+y', '-y'):
            k = n if d == '+y' else -n
            return Box(self.x0, self.x1, self.y0 + k, self.y1 + k, self.z0, self.z1)
        dx, dz = VEC[d]
        return Box(self.x0 + dx * n, self.x1 + dx * n, self.y0, self.y1,
                   self.z0 + dz * n, self.z1 + dz * n)

    def centre(self):
        """The middle column on the floor row (rounding down on even sizes)."""
        cx, cz = (self.x0 + self.x1) // 2, (self.z0 + self.z1) // 2
        return Box(cx, cx, self.y0, self.y0, cz, cz)

    def point(self):
        """Continuous centre (for labels)."""
        return ((self.x0 + self.x1 + 1) / 2, (self.y0 + self.y1 + 1) / 2,
                (self.z0 + self.z1 + 1) / 2)

    def perimeter(self):
        """Rim cells (x, z) in a fixed order."""
        return [(x, z) for x in range(self.x0, self.x1 + 1) for z in range(self.z0, self.z1 + 1)
                if x in (self.x0, self.x1) or z in (self.z0, self.z1)]


# 'floor' (a room's floor layer) and 'roof' (the box round its roof) need the
# place, so the compiler reads them; the rest are pure box arithmetic
SELECTORS = ('inside', 'centre', 'center', 'floor', 'roof', 'top', 'bottom', 'front', 'back', 'left',
             'right', 'north', 'south', 'east', 'west', 'front-left', 'front-right',
             'back-left', 'back-right')


def select(box, sel, frame, where):
    """box.sel -> box."""
    s = sel.lower()
    try:
        if s == 'inside':
            return box.inset(1)
        if s in ('centre', 'center'):
            return box.centre()
        if s == 'top':
            return box.face('+y')
        if s == 'bottom':
            return box.face('-y')
        if '-' in s and s not in ('+x', '-x', '+z', '-z'):
            a, b = s.split('-', 1)
            c = box.face(frame.dir(a, where, flat=True)).face(frame.dir(b, where, flat=True))
            return c
        return box.face(frame.dir(s, where, flat=True))
    except ValueError as e:
        raise where.error(str(e)) from None


def grid_map(box, frame):
    """(rows, cols, cell(r, c) -> (x, z)) for a top-view grid over the box's
    footprint: rows from the back to the front, columns from the viewer's
    left to their right."""
    fdx, fdz = VEC[frame.front]
    rdx, rdz = VEC[frame.right]
    # the back-left corner
    sx = box.x0 if (fdx > 0 or rdx > 0) else box.x1
    sz = box.z0 if (fdz > 0 or rdz > 0) else box.z1
    rows = box.x1 - box.x0 + 1 if fdx else box.z1 - box.z0 + 1
    cols = box.x1 - box.x0 + 1 if rdx else box.z1 - box.z0 + 1

    def cell(r, c):
        return (sx + fdx * r + rdx * c, sz + fdz * r + rdz * c)
    return rows, cols, cell
