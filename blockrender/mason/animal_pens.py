"""The pen yard words: animal pens behind a gated fence, one behind the
other along a keeper's spur, each with a double-gate airlock.

    animal pens: inside 2 to 13 from left and 2 to 45 from front, corner kept clear 2 to 3 from left
        and 44 to 45 from front, fence along the front at 2, fence along the right at 13,
        gate 2 wide at 7 between piers 3 high, entry lane 3 to 4, airlock gate at 6,
        keeper spur at 2, gravel lanes on the front and right
    animal pen: chickens, 9 wide, 7 deep, at 4 6, 12 animals, coop
    animal pen: sheep, 9 wide, 11 deep, at 4 14, shade
    service spot: 3 wide, 2 deep, at 10 3, water cauldrons at 12 3 and 12 4, barrel at 11 3,
        chest at 11 4 facing left, composter at 10 3, hay block at 10 4

Every place is counted from the site's front-left corner, x from the left
and z from the front. `animal pens:` stands on the site in place of a
house: a dirt path over the ground `inside` its square (a `corner kept
clear` left as it is, for a tower), a single oak fence along the front
and the right, the main `gate` (2 oak fence gates) in the front fence
between stone brick `piers` with a lantern on each, the `entry lane`
under it closed by a second pair of gates (`airlock gate at 6`, the x
of its column), and the `keeper spur`, the path along the left the pens'
gates open onto. `gravel lanes` lays gravel on the site's border
outside the square on the sides named.

Each `animal pen:` (in the order written, front to back) is a pen of
grass `wide` by `deep` inside its fence ring, its corner `at`: its gate
in the left fence at its front row, inside it a double-gate airlock (two
cells of path, the inner gate in its back wall a cell along); a trough of
two water cauldrons in its front right corner, lanterns on the ring's
right-hand corner posts; with `shade` a pergola of oak log posts under an
oak slab roof in its back left corner and two hay bales beside it; with
`coop` a raised spruce hen house on stilts in the back left corner with a
slab ramp to its pop hole, two nest hoppers feeding an egg chest, perch
rails, a composter and a barrel for seed and a dust bath of gravel and
coarse dirt. Its animals (`12 animals`, or as many as the floor allows at
a cow's 5 cells each, a sheep's or a chicken's 3) stand spread over the
free floor; they are entities, left out of the 3D files.

`service spot:` lays gravel on its square and stands the things named.
"""
import re
from dataclasses import dataclass, field

from ..world import site_ground
from .keep import _read
from .reading import _err

YARD = ('animal pens: inside 2 to 13 from left and 2 to 45 from front, fence along the front at 2, '
        'gate 2 wide at 7 between piers 3 high, entry lane 3 to 4, keeper spur at 2')
PEN = 'animal pen: sheep, 9 wide, 11 deep, at 4 14, shade'
SERVICE = 'service spot: 3 wide, 2 deep, at 10 3, barrel at 11 3, chest at 11 4 facing left'
WORDS = ('site', 'animal pens', 'animal pen', 'service spot')
SPECIES = {'cows': ('cow', 5), 'sheep': ('sheep', 3), 'chickens': ('chicken', 3)}   # stand-in block, cells each
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
DIRS = ('+x', '-x', '+z', '-z')
FENCE_H = 1                 # one oak fence: its 1.5 collision height stops a jump
POST_H, PERGOLA_ROOF = 3, 3
COOP_FLOOR, COOP_WALL_TOP, COOP_ROOF = 1, 3, 4


@dataclass
class Yard:
    inside: tuple = (2, 13, 2, 45)
    clear: tuple = None
    front: int = None
    right: int = None
    gate_wide: int = 2
    gate_at: int = 7
    piers: int = 3
    lane: tuple = (3, 4)
    airlock: int = None
    spur: int = 2
    lanes: tuple = ()


@dataclass
class Pen:
    kind: str
    wide: int
    deep: int
    at: tuple
    n: int = None
    shade: bool = False
    coop: bool = False


@dataclass
class Service:
    wide: int = 3
    deep: int = 2
    at: tuple = (0, 0)
    things: list = field(default_factory=list)   # (block, x, z, facing)


def read_animal_pens(src, n, value):
    k = Yard()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'animal pens', [
        (r'inside (\d+) to (\d+) from left and (\d+) to (\d+) from front',
         lambda g: put(inside=tuple(int(g[i]) for i in range(1, 5)))),
        (r'corner kept clear (\d+) to (\d+) from left and (\d+) to (\d+) from front',
         lambda g: put(clear=tuple(int(g[i]) for i in range(1, 5)))),
        (r'fence along the front at (\d+)', lambda g: put(front=int(g[1]))),
        (r'fence along the right at (\d+)', lambda g: put(right=int(g[1]))),
        (r'gate (\d+) wide at (\d+) between piers (\d+) high',
         lambda g: put(gate_wide=int(g[1]), gate_at=int(g[2]), piers=int(g[3]))),
        (r'entry lane (\d+) to (\d+)', lambda g: put(lane=(int(g[1]), int(g[2])))),
        (r'airlock gate at (\d+)', lambda g: put(airlock=int(g[1]))),
        (r'keeper spur at (\d+)', lambda g: put(spur=int(g[1]))),
        (r'gravel lanes on the (front|back|left|right)(?: and (front|back|left|right))?',
         lambda g: put(lanes=tuple(s for s in (g[1], g[2]) if s))),
    ], YARD)
    if k.front is None:
        _err(src, n, f"say where its front fence stands, like '{YARD}'")
    return k


def read_animal_pen(src, n, value):
    got = {}
    _read(src, n, value, 'an animal pen', [
        (r'(cows|sheep|chickens)', lambda g: got.update(kind=g[1])),
        (r'(\d+) wide', lambda g: got.update(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: got.update(deep=int(g[1]))),
        (r'at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'(\d+) animals', lambda g: got.update(n=int(g[1]))),
        (r'shade', lambda g: got.update(shade=True)),
        (r'coop', lambda g: got.update(coop=True)),
    ], PEN)
    for need in ('kind', 'wide', 'deep', 'at'):
        if need not in got:
            _err(src, n, f"an animal pen has its animals, its size and its corner, like '{PEN}'")
    return Pen(**got)


def read_service_spot(src, n, value):
    k = Service()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a service spot', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'at (\d+) (\d+)', lambda g: put(at=(int(g[1]), int(g[2])))),
        (r'water cauldrons at ((?:\d+ \d+)(?: and \d+ \d+)*)',
         lambda g: k.things.extend(('water_cauldron', int(a), int(b), '')
                                   for a, b in re.findall(r'(\d+) (\d+)', g[1]))),
        (r'([a-z ]+?) at (\d+) (\d+)(?: facing (front|back|left|right))?',
         lambda g: k.things.append((g[1].replace(' ', '_'), int(g[2]), int(g[3]), FACE.get(g[4] or '', '')))),
    ], SERVICE)
    return k


def _rng(a, b):
    return range(min(a, b), max(a, b) + 1)


class Layout:
    """The yard's cells (floors and the things over them), fences, gates and
    lanterns, before anything is set: the pens' places depend on what is
    already marked."""

    def __init__(self, skip):
        self.cells, self.fence, self.gates, self.lanterns, self.pens, self.vest = {}, set(), {}, [], [], []
        self.skip = skip

    def put(self, x, z, y, name):
        self.cells.setdefault((x, z), {})[y] = name

    def lane(self, box, name='dirt_path'):
        for x in _rng(box[0], box[1]):
            for z in _rng(box[2], box[3]):
                if not self.skip(x, z):
                    self.put(x, z, 0, name)

    def fence_line(self, x0, z0, x1, z1):
        for x in _rng(x0, x1):
            for z in _rng(z0, z1):
                if not self.skip(x, z):
                    self.fence.add((x, z))

    def gate(self, x, z, axis):
        self.fence.add((x, z))
        self.gates[(x, z)] = axis

    def pen(self, p):
        key, per = SPECIES[p.kind]
        x0, z0 = p.at
        x1, z1 = x0 + p.wide - 1, z0 + p.deep - 1
        w, h = p.wide, p.deep
        self.fence_line(x0 - 1, z0 - 1, x1 + 1, z0 - 1)
        self.fence_line(x0 - 1, z1 + 1, x1 + 1, z1 + 1)
        self.fence_line(x0 - 1, z0 - 1, x0 - 1, z1 + 1)
        self.fence_line(x1 + 1, z0 - 1, x1 + 1, z1 + 1)
        self.gate(x0 - 1, z0, 'z')
        vest_cells = [(x0, z0), (x0 + 1, z0)]          # the airlock in the pen's front-left corner
        vest_walls = [(x0 + 2, z0), (x0, z0 + 1), (x0 + 2, z0 + 1)]
        for c in vest_walls:
            self.fence.add(c)
        for c in vest_cells:
            self.put(c[0], c[1], 0, 'dirt_path')
        for c in vest_walls:
            self.put(c[0], c[1], 0, 'grass_block')
        self.gate(x0 + 1, z0 + 1, 'x')                 # the inner gate, a cell along from the outer
        self.vest.append(dict(cells=vest_cells, outer=(x0 - 1, z0), inner=(x0 + 1, z0 + 1)))
        blocked = set(vest_cells) | set(vest_walls) | {(x0 + 1, z0 + 1)}
        used = {}
        cells = [(x, z) for x in _rng(x0, x1) for z in _rng(z0, z1) if (x, z) not in blocked and not self.skip(x, z)]
        for x, z in cells:
            self.put(x, z, 0, 'grass_block')

        def mark(x, z, name, what, y=1):
            self.put(x, z, y, name)
            used[(x, z)] = what
        s = 3 if (w >= 8 and h >= 6) else 2
        if p.shade and w >= 4 and h >= 4:
            for x in range(x0, x0 + s):
                for z in range(z1 - s + 1, z1 + 1):
                    mark(x, z, 'oak_leaves', 'shade')
        if w >= 4:
            for x in (x1 - 1, x1):
                mark(x, z0, 'water_cauldron', 'trough')
        elif w == 3:
            mark(x1, z0, 'water_cauldron', 'trough')
        fx = x0 + (s + 1 if p.shade else 1)
        if key in ('cow', 'sheep'):
            for x in (fx, fx + 1):
                mark(x, z1, 'hay_block', 'feed')
        if p.coop:
            self.coop(x0, x1, z0, z1, used, mark)
        floor = [c for c in cells if used.get(c) in (None, 'shade', 'under', 'dust')]
        n = p.n or len(floor) // per
        free = sorted((c for c in cells if c not in used), key=lambda c: (c[1], c[0]))
        step = len(free) / n
        picks = [free[int(step * k + step / 2)] for k in range(n)]
        self.pens.append(dict(key=key, n=n, box=(x0, x1, z0, z1), used=used, picks=picks, shade=p.shade))
        for c in ((x1 + 1, z0 - 1), (x1 + 1, z1 + 1)):
            if c in self.fence:
                self.lanterns.append(c)

    def coop(self, x0, x1, z0, z1, used, mark):
        for x in range(x0 + 1, x0 + 4):
            for z in range(z1 - 2, z1 + 1):
                if x in (x0 + 1, x0 + 3) and z in (z1 - 2, z1):
                    mark(x, z, 'spruce_fence', 'stilt')
                else:
                    used[(x, z)] = 'under'
        for z in (z1 - 1, z1):
            mark(x0 + 4, z, 'spruce_slab', 'ramp')
            used[(x0 + 4, z)] = 'dust'
        mark(x0 + 1, z1 - 3, 'hopper', 'nest')
        mark(x0 + 2, z1 - 3, 'chest', 'egg chest')
        mark(x0 + 3, z1 - 3, 'hopper', 'nest')
        for z in range(z1 - 2, z1 + 1):
            mark(x1 - 2, z, 'spruce_fence', 'perch')
        mark(x1 - 1, z1, 'composter', 'feed')
        mark(x1, z1, 'barrel', 'feed')
        if z1 - z0 >= 6:
            for x in (x0 + 5, x0 + 6):
                mark(x, z1 - 4, 'spruce_fence', 'perch')
        rows = (z1 - 4, z1 - 3, z1 - 2, z1 - 1) if z1 - z0 >= 6 else (z1 - 2, z1 - 1)
        for x in (x1 - 1, x1):
            for z in rows:
                used[(x, z)] = 'dust'
                self.put(x, z, 0, ['gravel', 'coarse_dirt'][(x + z) % 2])


def build(w, yard, pens, service, site_w, site_d):
    """Lay the yard on the World `w` (walking level y 0) -> its info."""
    ux0, ux1, uz0, uz1 = yard.inside
    clear = set()
    if yard.clear:
        cx0, cx1, cz0, cz1 = yard.clear
        clear = {(x, z) for x in _rng(cx0, cx1) for z in _rng(cz0, cz1)}
    lay = Layout(lambda x, z: (x, z) in clear)
    lay.lane(yard.inside)
    fz, gx = yard.front, yard.gate_at
    gates = list(range(gx, gx + yard.gate_wide))
    lay.fence_line(ux0, fz, yard.right if yard.right is not None else ux1, fz)
    for x in gates:
        lay.gate(x, fz, 'x')
    if yard.airlock is not None:
        for z in _rng(*yard.lane):
            lay.gate(yard.airlock, z, 'z')
    if yard.right is not None:
        lay.fence_line(yard.right, fz, yard.right, uz1)
    if service:
        sx, sz = service.at
        lay.lane((sx, sx + service.wide - 1, sz, sz + service.deep - 1), 'gravel')
    for p in pens:
        lay.pen(p)
    # ---- set it: the border lanes, the floors, the fences, gates and lanterns, the piers, each pen
    with site_ground():
        for side in yard.lanes:
            box = {'front': (ux0, site_w - 1, 0, uz0 - 1), 'right': (ux1 + 1, site_w - 1, uz0, uz1),
                   'left': (0, ux0 - 1, uz0, uz1), 'back': (ux0, site_w - 1, uz1 + 1, site_d - 1)}[side]
            for x in _rng(box[0], box[1]):
                for z in _rng(box[2], box[3]):
                    w.put(x, -1, z, 'gravel')
        for (x, z), layers in lay.cells.items():
            if 0 in layers and ux0 <= x <= ux1 and uz0 <= z <= uz1:
                w.put(x, -1, z, layers[0])
    for x, z in lay.fence:
        if (x, z) in lay.gates:
            w.put(x, 0, z, 'oak_fence_gate', axis=lay.gates[(x, z)])
            continue
        for k in range(FENCE_H):
            w.put(x, k, z, 'oak_fence')
    for x, z in sorted(set(lay.lanterns)):
        w.put(x, FENCE_H, z, 'lantern')
    for x in (gates[0] - 1, gates[-1] + 1):
        for k in range(yard.piers):
            w.put(x, k, fz, 'stone_bricks')
        w.put(x, yard.piers, fz, 'lantern')
    for pen in lay.pens:
        used = pen['used']
        for (x, z), what in sorted(used.items()):
            if what == 'trough':
                w.put(x, 0, z, 'water_cauldron', level=3, fill='water')
            elif what == 'feed':
                w.put(x, 0, z, lay.cells[(x, z)][1])
        _pergola(w, used)
        if any(v == 'stilt' for v in used.values()):
            _coop(w, used, lay)
        for x, z in pen['picks']:
            w.put(x, 0, z, pen['key'], facing=DIRS[(x * 7 + z * 13) % 4])
    if service:
        for name, x, z, facing in service.things:
            if name == 'water_cauldron':
                w.put(x, 0, z, name, level=3, fill='water')
            elif facing:
                w.put(x, 0, z, name, facing=facing)
            else:
                w.put(x, 0, z, name)
    return dict(pens=lay.pens, vest=lay.vest, gates=dict(lay.gates), fence=set(lay.fence))


def _pergola(w, used):
    cells = sorted(q for q, what in used.items() if what == 'shade')
    if not cells:
        return
    xs, zs = [q[0] for q in cells], [q[1] for q in cells]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for x in (x0, x1):
        for z in (z0, z1):
            for k in range(POST_H):
                w.put(x, k, z, 'oak_log')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.put(x, PERGOLA_ROOF, z, 'oak_slab', half='bottom')


def _coop(w, used, lay):
    stilts = sorted(q for q, v in used.items() if v == 'stilt')
    xs, zs = [q[0] for q in stilts], [q[1] for q in stilts]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    fy, wt, ry = COOP_FLOOR, COOP_WALL_TOP, COOP_ROOF
    zm = (z0 + z1) // 2
    for x, z in stilts:
        for y in range(0, fy):
            w.put(x, y, z, 'oak_log')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            hole = (x, z) == (x1, zm)                  # the pop hole on the ramp's side
            if hole or not edge:
                w.put(x, fy, z, 'spruce_slab', half='bottom')
            else:
                for y in range(fy, wt + 1):
                    w.put(x, y, z, 'spruce_planks')
            if hole:
                w.put(x, wt, z, 'spruce_planks')
    for x in range(x0, x1 + 1):
        w.put(x, ry, z0, 'spruce_stairs', facing='+z')
        w.put(x, ry, z1, 'spruce_stairs', facing='-z')
        w.put(x, ry, zm, 'spruce_planks')
        w.put(x, ry + 1, zm, 'spruce_slab', half='bottom')
    for z in (z1 - 1, z1):
        w.put(x1 + 1, 0, z, 'spruce_slab', half='top')
        w.put(x1 + 2, 0, z, 'spruce_slab', half='bottom')
    nest = sorted((q for q, v in used.items() if v in ('nest', 'egg chest')), key=lambda q: q[0])
    for i, (x, z) in enumerate(nest):
        if used[(x, z)] == 'egg chest':
            w.put(x, 0, z, 'chest', facing='-z')
        else:
            w.put(x, 0, z, 'hopper', facing='+x' if i == 0 else '-x')
    for x, z in sorted(q for q, v in used.items() if v == 'perch'):
        w.put(x, 0, z, 'spruce_fence')
    for q, v in sorted(used.items()):
        if v == 'feed' and lay.cells[q][1] in ('composter', 'barrel'):
            w.put(q[0], 0, q[1], lay.cells[q][1])
