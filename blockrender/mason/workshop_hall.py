"""The workshop hall words: a compact stone hall on a stone brick foot, a
pilaster on its corners, a corbel table under its eaves and a gable roof,
with the trade that makes it a workshop: kilns, a round tower with a
smoking spire, a stone yard and its gantry crane.

    workshop hall: 11 wide, 9 deep, walls 5 tall, pilasters 2 wide at every corner,
        corbels every 2 along the left and right, ridge front to back, 45-degree roof,
        eaves 1, finials 2 tall, weathered to row 1 seed 11
    hall opening: front, at 4 to 6, rows 1 to 3, ring frame, sidelights blue then red, door
    hall opening: right, at 2 and 4 and 6, rows 1 to 4, stained glass green then yellow then red
    quatrefoil: front, centred at 5 8, orange bottom, blue sides, yellow middle, red top
    wall kilns: against the left wall, at 2 and 6, 3 wide, bodies 3 rows tall, mouths at row 1, stacks to row 10
    round tower: 7 across, centred at 0 0, walls to row 11, upper floor on row 5, ...
    stone yard: across 12 to 20, back -1 to 8, gravel floor, stone brick wall 1 high
    gantry crane: across 16, posts at 1 and 7, beam on row 7, hoist at 4 holding stone bricks on row 2
    hall blocks: lectern at 4 1 5, facing front

In place of `box:`, `workshop hall:` stands a hall in its `at:` square.
Every place on these lines is counted from the hall's front-left corner
(x across the front, z into the hall; negative x and z are outside it, to
the left and in front), y up from the ground the hall stands on: the
floor course is y 0 (the walking surface inside is y 1) and the site's
grass y -1. The hall: a course of the theme's foot at y 0, the theme's
walls up to row `walls N tall`, the theme's floor at y 0 inside and as a
ceiling on the top row, a pilaster `2 wide` of the foot block standing
out of each corner named (`every corner`, or `front right, back left and
back right`), a corbel (an upside-down stair of the theme's stairs) every
2nd block under the eaves along two sides, and a gable roof of the
theme's roof `eaves 1` out on every side, its ridge `front to back` or
`along the front`: a `45-degree roof` of stairs with a full block ridge,
or a `half-pitch roof`, a stair lip then slabs rising half a block a
block; the gable walls are the walls' block up to it, and a `finials 2
tall` puts the roof's wall block and a chain on each end of the ridge.
`weathered to row 1 seed 11` mixes moss and cracks into the walls' and
the foot's blocks up to that row only, as the Palespire castle's shares
(after `hall blocks:`, so it reaches the stone among them too).

Each `hall opening:` line cuts openings through one wall (`front`, `back`,
`left`, `right`; across it from its right-hand end as seen from outside): `at 4 to
6` one 3 wide, pointed (the full width to the top of its `rows`, then a
head row with an upside-down stair of the walls' block in each side cell
and the middle open), or `at 2 and 8` one 1 wide at each place,
square-headed; framed with the theme's trim over it (a lintel, the
default), round it (`ring frame`) or not (`no frame`). `stained glass
green then yellow` glazes a 1-wide one, a colour a row, bottom up;
`sidelights blue then red` the side columns of a 3-wide one and `head
glass yellow then purple` its middle column (over the door). `door` hangs
the theme's door in the middle with a step of the theme's stairs up to it
outside; `step` sets the step across the whole opening (an open doorway or
arch). The lines are cut in order, before the roof.

`quatrefoil:` sets stained glass in a gable wall, a plus of 5 cells
centred at (across, row). `wall kilns:` stand against a side wall, one centred
at each place along it (from the front): a square body of their block (3
wide by default) from y 0, `bodies 3 rows tall`, a domed shoulder of its
stairs over it and a stack of four arms round an open 1 x 1 flue to
`stacks to row 10`; a lit blast furnace is the mouth in the outer face at
`mouths at row 1`, and a lit campfire closed in the body under the flue
smokes up it (`smoke 4 puffs`: the picture's puffs, not exported).

`round tower:` stands a round stone tower `7 across` centred on a block of
the hall (`centred at 0 0`, its front-left corner): the hall leaves out
its walls, floor and corbels inside the tower's circle, the tower clears
its column, then raises its ring of walls (the foot's course at y 0) to
`walls to row 11`, its floor at y 0 and `upper floor on row 5`, an
`opening into the hall at 2 2 3 and 2 tall` (the wall block on the
diagonal, open 3 rows over the ground floor and 2 over the upper), `slits
to the front and left at rows 2 to 4 and 8 to 10` (the wall block on the
axis line toward each, the trim over it), a corbel ring on its top row,
the top row solid, and a round cone spire of the roof's stairs and blocks,
one row a radius (`spire radii 4.5 3.8 3.2`), with a `flue 2 tall` of four
arms of the trim round an open shaft over a lit campfire closed in the
spire's top row.

`stone yard:` is a yard of gravel `across 12 to 20, back -1 to 8` with a
low wall of its block on the right and the back, open to the street; its
stock goes in `blocks:` lines, after the weathering, so it stays clean.
`gantry crane:` stands two log posts `across 16` at the `posts at 1 and
7` places back, a log beam along z on `beam on row 7` with an upside-down
stair brace inside each post, and a chain from its middle (`hoist at 4`)
holding a block (`holding stone bricks on row 2`).

`hall blocks:` lines are read as `blocks:` lines (blockrender/mason/blocks.py),
from the hall's front-left corner, but set as the hall is built, after the
trade and before the weathering: the trade's fittings (a lectern, the
furnaces, the casks, the stonecutters and the blocks being worked).
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from ..world import World, disc as round_cells, ring as round_ring
from .blocks import read_blocks, set_blocks
from .reading import _block, _err

WORDS = ('theme', 'site', 'at', 'workshop hall', 'hall opening', 'quatrefoil', 'wall kilns', 'round tower',
         'stone yard', 'gantry crane', 'hall blocks', 'blocks')
REPEATED = ('hall opening', 'hall blocks')
HALL = ('workshop hall: 11 wide, 9 deep, walls 5 tall, pilasters 2 wide at every corner, '
        'corbels every 2 along the left and right, ridge front to back, 45-degree roof')
OPENING = 'hall opening: front, at 4 to 6, rows 1 to 3, ring frame, door'
QUATREFOIL = 'quatrefoil: front, centred at 5 8, orange bottom, blue sides, yellow middle, red top'
KILNS = 'wall kilns: against the left wall, at 2 and 6, 3 wide, bodies 3 rows tall, mouths at row 1, stacks to row 10'
TOWER = 'round tower: 7 across, centred at 0 0, walls to row 11, upper floor on row 5'
YARD = 'stone yard: across 12 to 20, back -1 to 8, gravel floor, stone brick wall 1 high'
CRANE = 'gantry crane: across 16, posts at 1 and 7, beam on row 7, hoist at 4 holding stone bricks on row 2'

FACES = {'front': '-z', 'right': '+x', 'back': '+z', 'left': '-x'}
OPP = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
UDIR = {'-z': '+x', '+x': '+z', '+z': '-x', '-x': '-z'}    # +u along each face (right to left seen from outside)
LEFT = {'-z': '-x', '+x': '-z', '+z': '+x', '-x': '+z'}    # -u along each face
STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
CORNERS = ('front left', 'front right', 'back left', 'back right')
# the low weathering: (block, what it becomes, share), the Palespire castle's (scenes/palespire/roles.py)
LOW_WEATHERING = (('stone', 'mossy_stone_bricks', 0.06), ('stone_bricks', 'mossy_stone_bricks', 0.25),
                  ('stone_bricks', 'cracked_stone_bricks', 0.10))
FINIAL = 'chain'                # the thin top of each finial
SMOKE = 4                       # puffs drawn over a smoking stack (the picture only)
N = r'(-?\d+)'


@dataclass
class Hall:
    wide: int = 11
    deep: int = 9
    tall: int = 5                       # the walls' top row (the ceiling's); the foot is y 0
    pilaster: int = 2
    pilasters: tuple = ('fl', 'fr', 'bl', 'br')
    corbel_every: int = 2
    corbels: tuple = ('-z', '+z')
    axis: str = 'z'                     # the ridge's way
    run: int = 1                        # 1: 45 degrees; 2: a half pitch
    eaves: int = 1
    finials: int = 0
    weather_to: int = None              # None: not weathered
    seed: int = 0


@dataclass
class Opening:
    face: str
    spans: list                         # [(u0, u1)]
    rows: tuple
    frame: str = 'head'
    glass: tuple = ()
    sides: tuple = ()
    head: tuple = ()
    door: bool = False
    step: bool = False


@dataclass
class Quatrefoil:
    face: str
    at: tuple
    colours: dict = field(default_factory=dict)   # bottom, sides, middle, top -> block


@dataclass
class Kilns:
    side: str = '-x'
    at: tuple = ()
    wide: int = 3
    body: int = 3
    mouth: int = 1
    top: int = 10
    smoke: int = SMOKE
    block: str = 'stone_bricks'


@dataclass
class RoundTower:
    across: int = 7
    at: tuple = (0, 0)
    top: int = 11
    upper: int = 5
    door_at: tuple = None
    door_tall: tuple = (3, 2)
    slits: list = field(default_factory=list)     # [(face, (y0, y1))]
    spire: tuple = ()
    flue: int = 2
    smoke: int = SMOKE


@dataclass
class StoneYard:
    x: tuple = (0, 0)
    z: tuple = (0, 0)
    floor: str = 'gravel'
    wall: str = 'stone_brick_wall'
    wall_high: int = 1


@dataclass
class Crane:
    x: int = 0
    posts: tuple = (0, 0)
    top: int = 7
    hoist: int = 0
    load: str = 'stone_bricks'
    load_y: int = 2
    log: str = 'spruce_log'
    stairs: str = 'spruce_stairs'
    chain: str = 'chain'


# ------------------------------------------------------------------ reading
def _read(src, n, value, word, table, example):
    """Each comma-separated part of `value` by the first pattern of `table` it matches."""
    for p in (p.strip() for p in value.split(',') if p.strip()):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _ints(s):
    return tuple(int(v) for v in re.findall(r'-?\d+', s))


def _colours(src, n, s):
    """'blue then light blue' -> the stained glass blocks, in turn."""
    return tuple(_block(src, n, c.strip() + ' stained glass') for c in s.split(' then '))


def _corners(src, n, s):
    if s == 'every corner':
        return ('fl', 'fr', 'bl', 'br')
    got = [c.strip() for c in re.split(r', | and ', s)]
    bad = [c for c in got if c not in CORNERS]
    if bad:
        _err(src, n, f"'{bad[0]}' is not a corner: say front left, front right, back left or back right")
    return tuple(c.split()[0][0] + c.split()[1][0] for c in got)


def read_hall(src, n, value):
    k = Hall()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a workshop hall', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'walls (\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'pilasters (\d+) wide at (.+)', lambda g: put(pilaster=int(g[1]), pilasters=_corners(src, n, g[2]))),
        (r'corbels every (\d+) along the (front and back|left and right)',
         lambda g: put(corbel_every=int(g[1]), corbels=('-z', '+z') if g[2] == 'front and back' else ('-x', '+x'))),
        (r'ridge (front to back|along the front)', lambda g: put(axis='z' if g[1] == 'front to back' else 'x')),
        (r'(45-degree|half-pitch) roof', lambda g: put(run=1 if g[1] == '45-degree' else 2)),
        (r'eaves (\d+)', lambda g: put(eaves=int(g[1]))),
        (r'finials (\d+) tall', lambda g: put(finials=int(g[1]))),
        (r'weathered to row (\d+) seed (\d+)', lambda g: put(weather_to=int(g[1]), seed=int(g[2]))),
    ], HALL)
    if (k.wide + 2 * k.eaves if k.axis == 'z' else k.deep + 2 * k.eaves) % 2 == 0:
        _err(src, n, 'the roof needs an odd span across its slopes, so the ridge is one block: '
                     'make the hall a block wider or narrower across the ridge')
    return k


def read_opening(src, n, value):
    got = {}
    _read(src, n, value, 'a hall opening', [
        (r'(front|back|left|right)', lambda g: got.update(face=FACES[g[1]])),
        (r'at (\d+) to (\d+)', lambda g: got.update(spans=[(int(g[1]), int(g[2]))])),
        (r'at ([\d ]+(?: and [\d ]+)*)', lambda g: got.update(spans=[(u, u) for u in _ints(g[1])])),
        (r'rows (\d+) to (\d+)', lambda g: got.update(rows=(int(g[1]), int(g[2])))),
        (r'(ring|head|no) frame', lambda g: got.update(frame=None if g[1] == 'no' else g[1])),
        (r'stained glass (.+)', lambda g: got.update(glass=_colours(src, n, g[1]))),
        (r'sidelights (.+)', lambda g: got.update(sides=_colours(src, n, g[1]))),
        (r'head glass (.+)', lambda g: got.update(head=_colours(src, n, g[1]))),
        (r'door', lambda g: got.update(door=True)),
        (r'step', lambda g: got.update(step=True)),
    ], OPENING)
    if not {'face', 'spans', 'rows'} <= set(got):
        _err(src, n, f"a hall opening is a wall, where across it and its rows, like '{OPENING}'")
    if any(u1 - u0 not in (0, 2) for u0, u1 in got['spans']):
        _err(src, n, 'an opening is 1 wide (square-headed) or 3 wide (pointed)')
    rows = got['rows'][1] - got['rows'][0] + 1
    for key, what in (('glass', 'stained glass'), ('sides', 'sidelights')):
        if got.get(key) and len(got[key]) != rows:
            _err(src, n, f"'{what}' gives a colour for each of its {rows} rows, bottom up: it has {len(got[key])}")
    return Opening(**got)


def read_quatrefoil(src, n, value):
    got, colours = {}, {}
    _read(src, n, value, 'a quatrefoil', [
        (r'(front|back|left|right)', lambda g: got.update(face=FACES[g[1]])),
        (r'centred at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'(.+?) (bottom|sides|middle|top)', lambda g: colours.update({g[2]: _colours(src, n, g[1])[0]})),
    ], QUATREFOIL)
    if len(got) < 2 or len(colours) < 4:
        _err(src, n, f"a quatrefoil is a wall, its middle and the colour of each of its parts, like '{QUATREFOIL}'")
    return Quatrefoil(got['face'], got['at'], colours)


def read_kilns(src, n, value):
    k = Kilns()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the kilns', [
        (r'against the (left|right) wall', lambda g: put(side=FACES[g[1]])),
        (r'at ([\d ]+(?: and [\d ]+)*)', lambda g: put(at=_ints(g[1]))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'bodies (\d+) rows tall', lambda g: put(body=int(g[1]))),
        (r'mouths at row (\d+)', lambda g: put(mouth=int(g[1]))),
        (r'stacks to row (\d+)', lambda g: put(top=int(g[1]))),
        (r'smoke (\d+) puffs', lambda g: put(smoke=int(g[1]))),
        (r'(.+)', lambda g: put(block=_block(src, n, g[1]))),
    ], KILNS)
    if not k.at:
        _err(src, n, f"say where each kiln stands along the wall, like '{KILNS}'")
    return k


def read_tower(src, n, value):
    k = RoundTower()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731

    def slits(g):
        for face in g[1].split(' and '):
            for a, b in re.findall(r'(\d+) to (\d+)', g[2]):
                k.slits.append((FACES[face], (int(a), int(b))))
    _read(src, n, value, 'a round tower', [
        (r'(\d+) across', lambda g: put(across=int(g[1]))),
        (rf'centred at {N} {N}', lambda g: put(at=(int(g[1]), int(g[2])))),
        (r'walls to row (\d+)', lambda g: put(top=int(g[1]))),
        (r'upper floor on row (\d+)', lambda g: put(upper=int(g[1]))),
        (r'opening into the hall at (\d+) (\d+) (\d+) and (\d+) tall',
         lambda g: put(door_at=(int(g[1]), int(g[2])), door_tall=(int(g[3]), int(g[4])))),
        (r'slits to the ((?:front|back|left|right)(?: and (?:front|back|left|right))*) at rows '
         r'(\d+ to \d+(?: and \d+ to \d+)*)', slits),
        (r'spire radii ([\d. ]+)', lambda g: put(spire=tuple(float(v) for v in g[1].split()))),
        (r'flue (\d+) tall', lambda g: put(flue=int(g[1]))),
        (r'smoke (\d+) puffs', lambda g: put(smoke=int(g[1]))),
    ], TOWER)
    if not k.spire:
        _err(src, n, f"say the spire's row radii, bottom up, like 'spire radii 4.5 3.8 3.2 2.6 2 1.5 1'")
    return k


def read_yard(src, n, value):
    k = StoneYard()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a stone yard', [
        (rf'across {N} to {N}', lambda g: put(x=(int(g[1]), int(g[2])))),
        (rf'back {N} to {N}', lambda g: put(z=(int(g[1]), int(g[2])))),
        (r'(.+?) floor', lambda g: put(floor=_block(src, n, g[1]))),
        (r'(.+?) wall (\d+) high', lambda g: put(wall=_block(src, n, g[1]), wall_high=int(g[2]))),
    ], YARD)
    return k


def read_crane(src, n, value):
    k = Crane()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a gantry crane', [
        (rf'across {N}', lambda g: put(x=int(g[1]))),
        (rf'posts at {N} and {N}', lambda g: put(posts=(int(g[1]), int(g[2])))),
        (r'beam on row (\d+)', lambda g: put(top=int(g[1]))),
        (rf'hoist at {N} holding (.+?) on row (\d+)',
         lambda g: put(hoist=int(g[1]), load=_block(src, n, g[2]), load_y=int(g[3]))),
        (r'(.+?) wood', lambda g: put(log=_block(src, n, g[1] + ' log'), stairs=_block(src, n, g[1] + ' stairs'))),
    ], CRANE)
    return k


def parts():
    """The words' parts for the YAML form (yaml_parts.PARTS)."""
    from .yaml_parts import BLOCK, DEEP, P, WIDE, flag
    side = r'(?:front|back|left|right)'
    return {
        'workshop hall': [WIDE, DEEP, P('walls', 'walls {n} tall'), P('pilasters', 'pilasters {wide=n} wide at {at=p}'),
                          P('corbels', 'corbels every {every=n} along the {along=~front and back|left and right}'),
                          P('ridge', 'ridge {~front to back|along the front}'), P('roof', '{~45-degree|half-pitch} roof'),
                          P('eaves', 'eaves {n}'), P('finials', 'finials {n} tall'),
                          P('weathered', 'weathered to row {row=n} seed {seed=n}')],
        'hall opening': [P('wall', '{~front|back|left|right}'), P('at', 'at {~\\d+ to \\d+}', 'at {each}'),
                         P('rows', 'rows {~\\d+ to \\d+}'), P('frame', '{~ring|head|no} frame'),
                         P('stained glass', 'stained glass {then}'), P('sidelights', 'sidelights {then}'),
                         P('head glass', 'head glass {then}'), flag(('door',)), flag(('step',))],
        'quatrefoil': [P('wall', '{~front|back|left|right}'), P('centred at', 'centred at {~\\d+ \\d+}'),
                       P('bottom', '{t} bottom'), P('sides', '{t} sides'), P('middle', '{t} middle'), P('top', '{t} top')],
        'wall kilns': [P('against', 'against the {~left|right} wall'), P('at', 'at {each}'), WIDE,
                  P('bodies', 'bodies {n} rows tall'), P('mouths', 'mouths at row {n}'),
                  P('stacks', 'stacks to row {n}'), P('smoke', 'smoke {n} puffs'), BLOCK],
        'round tower': [P('across', '{n} across'), P('centred at', 'centred at {~-?\\d+ -?\\d+}'),
                        P('walls', 'walls to row {n}'), P('upper floor', 'upper floor on row {n}'),
                        P('opening', 'opening into the hall at {at=~\\d+ \\d+} {low=n} and {high=n} tall'),
                        P('slits', f'slits to the {{sides=~{side}(?: and {side})*}} at rows '
                                   '{rows=~\\d+ to \\d+(?: and \\d+ to \\d+)*}'),
                        P('spire radii', 'spire radii {~[\\d. ]+}'), P('flue', 'flue {n} tall'),
                        P('smoke', 'smoke {n} puffs')],
        'stone yard': [P('across', 'across {~-?\\d+ to -?\\d+}'), P('back', 'back {~-?\\d+ to -?\\d+}'),
                       P('floor', '{t} floor'), P('wall', '{block=t} wall {high=n} high')],
        'gantry crane': [P('across', 'across {~-?\\d+}'), P('posts', 'posts at {~-?\\d+ and -?\\d+}'),
                         P('beam', 'beam on row {n}'),
                         P('hoist', 'hoist at {at=~-?\\d+} holding {load=t} on row {row=n}'), P('wood', '{t} wood')],
    }


WORD_READERS = {'workshop hall': read_hall, 'hall opening': read_opening, 'quatrefoil': read_quatrefoil,
                'wall kilns': read_kilns, 'round tower': read_tower, 'stone yard': read_yard,
                'gantry crane': read_crane, 'hall blocks': read_blocks}


# ------------------------------------------------------------------ the blocks
def form(src, n, block, shape):
    """'deepslate_bricks', 'slab' -> 'deepslate_brick_slab'; 'stone', 'stairs' -> 'stone_stairs'."""
    if PALETTE.get(block) is not None and PALETTE[block].shape == shape:
        return block
    stem = block.removesuffix('_stairs').removesuffix('s') if block.endswith(('bricks', 'tiles', '_stairs')) else block
    for guess in (f'{stem}_{shape}', f'{stem}s_{shape}'):
        if guess in PALETTE:
            return guess
    _err(src, n, f"there is no {shape} of {block.replace('_', ' ')} for the workshop hall")


class Frame:
    """A hall's faces: x0..x1, z0..z1 its outer walls. A face's cells are
    (u, y, d): u across the face from its right-hand end as seen from outside, d into
    the wall (0 the wall plane, -1 one block outside it)."""

    def __init__(self, w, d):
        self.x0, self.z0, self.w, self.d = 0, 0, w, d
        self.x1, self.z1 = w - 1, d - 1

    def width(self, face):
        return self.w if face in ('-z', '+z') else self.d

    def xz(self, face, u, d=0):
        if face == '-z':
            return self.x0 + u, self.z0 + d
        if face == '+z':
            return self.x1 - u, self.z1 - d
        if face == '-x':
            return self.x0 + d, self.z1 - u
        return self.x1 - d, self.z0 + u

    def at(self, face, u, y, d=0):
        x, z = self.xz(face, u, d)
        return x, y, z

    def mid(self, face):
        return (self.width(face) - 1) // 2


def build_hall(w, R, k, hall, skip):
    """Foot, walls, floor, ceiling, pilasters and corbels."""
    x0, x1, z0, z1 = hall.x0, hall.x1, hall.z0, hall.z1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if skip(x, z):
                continue
            if x in (x0, x1) or z in (z0, z1):
                for y in range(0, k.tall + 1):
                    w.put(x, y, z, R['base'] if y < 1 else R['wall'])
            else:
                w.put(x, 0, z, R['floor'])
                w.put(x, k.tall, z, R['ceiling'])
    corners = {'fl': (x0, z0, -1, -1), 'fr': (x1, z0, 1, -1), 'bl': (x0, z1, -1, 1), 'br': (x1, z1, 1, 1)}
    for key in k.pilasters:
        cx, cz, sx, sz = corners[key]
        for dx in range(k.pilaster):
            for dz in range(k.pilaster):
                for y in range(0, k.tall + 1):
                    w.put(cx + sx * dx, y, cz + sz * dz, R['base'])
    for face in k.corbels:
        for u in range(1, hall.width(face) - 1, k.corbel_every):
            x, z = hall.xz(face, u, -1)
            if skip(x, z) or skip(*hall.xz(face, u, 0)):
                continue
            w.put(x, k.tall, z, R['corbel'], facing=OPP[face], half='top')


def step(w, R, hall, face, u0, u1):
    """A stair outside a doorway, from the ground up to the floor."""
    for u in range(u0, u1 + 1):
        w.put(*hall.at(face, u, 0, -1), R['foot_stairs'], facing=OPP[face], half='bottom')


def cut_opening(w, R, hall, o, u0, u1):
    """One opening of a `hall opening:` line, its glass, door and step."""
    face, (y0, spring) = o.face, o.rows
    cells = [(u, y) for u in range(u0, u1 + 1) for y in range(y0, spring + 1)]
    if u1 - u0 == 2:
        cells.append((u0 + 1, spring + 1))
    top = max(y for _, y in cells)
    mid = (u0 + u1) // 2

    def fill(u, y):
        if u1 == u0:
            return o.glass[y - y0] if o.glass else None
        if u != mid:
            return o.sides[y - y0] if o.sides else None
        k = y - y0 - (2 if o.door else 0)
        return o.head[k] if o.head and 0 <= k < len(o.head) else None
    if o.frame == 'ring':
        for y in range(y0, top + 1):
            for u in (u0 - 1, u1 + 1):
                w.put(*hall.at(face, u, y), R['frame'])
        for u in range(u0 - 1, u1 + 2):
            w.put(*hall.at(face, u, top + 1), R['frame'])
    elif o.frame == 'head':
        for u in range(u0, u1 + 1):
            w.put(*hall.at(face, u, top + 1), R['frame'])
    for u, y in cells:
        b = fill(u, y)
        if b:
            w.put(*hall.at(face, u, y), b)
        else:
            w.remove(*hall.at(face, u, y))
    if u1 - u0 == 2:
        w.put(*hall.at(face, u0, spring + 1), R['wall_stairs'], facing=LEFT[face], half='top')
        w.put(*hall.at(face, u1, spring + 1), R['wall_stairs'], facing=UDIR[face], half='top')
    if o.door:
        w.door(*hall.at(face, mid, 1), R['door'], facing=face, hinge='left')
        step(w, R, hall, face, mid, mid)
    elif o.step:
        step(w, R, hall, face, u0, u1)


def gable_roof(w, R, k, hall):
    """The gable roof over the hall and its gable walls -> the ridge's top y."""
    eave_y, out = k.tall + 1, k.eaves
    if k.axis == 'z':
        a0, a1, b0, b1 = hall.x0 - out, hall.x1 + out, hall.z0 - out, hall.z1 + out
        gables, lo, hi = (hall.z0, hall.z1), '+x', '-x'
    else:
        a0, a1, b0, b1 = hall.z0 - out, hall.z1 + out, hall.x0 - out, hall.x1 + out
        gables, lo, hi = (hall.x0, hall.x1), '+z', '-z'
    n = a1 - a0 + 1
    ridge_top = eave_y
    for i in range(n):
        a = a0 + i
        j = min(i, n - 1 - i)
        facing = lo if i < n - 1 - i else hi
        ridge = i == n - 1 - i
        if k.run == 1:
            y = eave_y + max(0, j - 1)
            kind = ('block', None) if ridge else ('stairs', 'bottom')
        elif j == 0:
            y, kind = eave_y, ('stairs', 'bottom')
        else:
            y, kind = eave_y + (j - 1) // 2, ('slab', 'bottom' if (j - 1) % 2 == 0 else 'top')
        ridge_top = max(ridge_top, y + (0.5 if kind == ('slab', 'bottom') else 1))
        in_walls = (hall.x0 <= a <= hall.x1) if k.axis == 'z' else (hall.z0 <= a <= hall.z1)
        for b in range(b0, b1 + 1):
            x, z = (a, b) if k.axis == 'z' else (b, a)
            on_gable = b in gables
            if kind[0] == 'block':
                w.put(x, y, z, R['roof'])
            elif kind[0] == 'stairs':
                w.put(x, y, z, R['roof_stairs'], facing=facing, half='bottom')
            elif on_gable and kind[1] == 'top':
                w.put(x, y, z, R['roof'])               # closes the half gap under a top slab at the gable
            else:
                w.put(x, y, z, R['roof_slab'], half=kind[1])
            if on_gable and in_walls:
                for yy in range(k.tall + 1, y):
                    w.put(x, yy, z, R['wall'])
    return ridge_top


def disc(r):
    """(dx, dz) offsets within distance r of the axis cell."""
    n = int(r)
    return {(dx, dz) for dx in range(-n, n + 1) for dz in range(-n, n + 1) if dx * dx + dz * dz <= r * r + 1e-9}


def disc_row(r):
    """One round row: [(dx, dz, kind, props)], an edge cell a stair with its
    tall back toward the axis (an outer corner stair where two sides are
    open), the rest full blocks (as the Palespire castle's spires)."""
    cells = disc(r)
    out = []
    for dx, dz in sorted(cells):
        open_ = [d for d, (sx, sz) in STEP.items() if (dx + sx, dz + sz) not in cells]
        if len(open_) == 1:
            out.append((dx, dz, 'stairs', {'facing': OPP[open_[0]]}))
        elif len(open_) == 3:
            out.append((dx, dz, 'stairs', {'facing': next(d for d in STEP if d not in open_)}))
        elif len(open_) == 2 and open_[0] != OPP[open_[1]]:
            a, b = sorted(open_, key=lambda d: -abs(dx if d in ('+x', '-x') else dz))
            out.append((dx, dz, 'stairs', {'facing': OPP[a], 'corner': ('outer', OPP[b])}))
        else:
            out.append((dx, dz, 'block', {}))
    return out


def spire(w, R, cx, cz, y, radii):
    """A round cone, a row a radius from y, blocks already there kept -> its tip y."""
    for i, r in enumerate(radii):
        above = disc(radii[i + 1]) if i + 1 < len(radii) else set()
        for dx, dz, kind, props in disc_row(r):
            x, z = cx + dx, cz + dz
            if (x, y, z) in w:
                continue
            if kind == 'stairs' and (dx, dz) not in above:
                w.put(x, y, z, R['roof_stairs'], half='bottom', **props)
            else:
                w.put(x, y, z, R['roof'])
        y += 1
    return y - 1


def smoke(w, R, x, y, z, top, puffs):
    """A lit campfire whose smoke the picture draws rising from `top`."""
    w.put(x, y, z, R['hearth'], lit=True, smoke=puffs, smoke_lift=top - y)


def build_kilns(w, R, k, hall):
    """The kilns against a side wall -> [(x, z) of each kiln's flue]."""
    h = k.wide // 2
    out = []
    for kz in k.at:
        kx = hall.x0 - 1 - h if k.side == '-x' else hall.x1 + 1 + h
        w.fill(kx - h, 0, kz - h, kx + h, k.body - 1, kz + h, k.block)
        y = k.body
        for dx, dz, kind, props in disc_row(k.wide / 2):
            if kind == 'stairs':
                w.put(kx + dx, y, kz + dz, R['kiln_stairs'], half='bottom', **props)
            else:
                w.put(kx + dx, y, kz + dz, k.block)
        for yy in range(y + 1, k.top + 1):
            for sx, sz in STEP.values():
                w.put(kx + sx, yy, kz + sz, k.block)
        for yy in range(k.mouth + 1, k.top + 1):
            w.remove(kx, yy, kz)
        mx = kx - h if k.side == '-x' else kx + h
        w.put(mx, k.mouth, kz, R['kiln_fire'], facing=k.side, lit=True)
        smoke(w, R, kx, k.mouth, kz, k.top, k.smoke)
        out.append((kx, kz))
    return out


def tower_cells(t):
    cx, cz = t.at
    cells = set(round_cells(t.across, cx + 0.5, cz + 0.5))
    return cells, set(round_ring(list(cells)))


def build_round_tower(w, R, t):
    """The round tower over the hall's corner -> (spire tip y, flue top y)."""
    cx, cz = t.at
    cells, wall = tower_cells(t)
    for x, z in cells:
        for y in range(0, t.top + 1):
            w.remove(x, y, z)
    for x, z in wall:
        for y in range(0, t.top + 1):
            w.put(x, y, z, R['base'] if y < 1 else R['wall'])
    for x, z in cells - wall:
        w.put(x, 0, z, R['floor'])
        w.put(x, t.upper, z, R['floor'])
    if t.door_at:
        for y in list(range(1, 1 + t.door_tall[0])) + list(range(t.upper + 1, t.upper + 1 + t.door_tall[1])):
            w.remove(t.door_at[0], y, t.door_at[1])
    r = t.across // 2
    for face, (ya, yb) in t.slits:
        sx, sz = {'-z': (cx, cz - r), '+z': (cx, cz + r), '-x': (cx - r, cz), '+x': (cx + r, cz)}[face]
        for y in range(ya, yb + 1):
            w.remove(sx, y, sz)
        w.put(sx, yb + 1, sz, R['frame'])
    ring_out = disc(t.spire[0]) - {(x - cx, z - cz) for x, z in cells}
    for dx, dz in sorted(ring_out):
        facing = (('+x' if dx < 0 else '-x') if abs(dx) >= abs(dz) else ('+z' if dz < 0 else '-z'))
        w.put(cx + dx, t.top, cz + dz, R['corbel'], facing=facing, half='top')
    for x, z in cells:
        w.put(x, t.top, z, R['wall'])
    tip = spire(w, R, cx, cz, t.top + 1, t.spire)
    for k in range(1, t.flue + 1):
        for sx, sz in STEP.values():
            w.put(cx + sx, tip + k, cz + sz, R['frame'])
    smoke(w, R, cx, tip, cz, tip + t.flue, t.smoke)
    return tip, tip + t.flue


def weather_low(w, k):
    """Moss and cracks in the walls' and foot's blocks up to row `weather_to`."""
    for i, (old, new, share) in enumerate(LOW_WEATHERING):
        w.replace(old, new, share, seed=k.seed + i, where=lambda x, y, z: y <= k.weather_to)


def build_yard(w, y):
    x0, x1 = y.x
    z0, z1 = y.z
    w.fill(x0, -1, z0, x1, -1, z1, y.floor)
    for z in range(z0, z1 + 1):
        for yy in range(y.wall_high):
            w.put(x1, yy, z, y.wall)
    for x in range(x0, x1):
        for yy in range(y.wall_high):
            w.put(x, yy, z1, y.wall)


def build_crane(w, c):
    z0, z1 = c.posts
    for z in (z0, z1):
        for y in range(0, c.top):
            w.put(c.x, y, z, c.log)
    for z in range(z0, z1 + 1):
        w.put(c.x, c.top, z, c.log, axis='z')
    w.put(c.x, c.top - 1, z0 + 1, c.stairs, facing='-z', half='top')
    w.put(c.x, c.top - 1, z1 - 1, c.stairs, facing='+z', half='top')
    for y in range(c.load_y + 1, c.top):
        w.put(c.x, y, c.hoist, c.chain)
    w.put(c.x, c.load_y, c.hoist, c.load)


def build(src, n, got, theme):
    """The workshop hall and its trade in the hall's own frame (its
    front-left corner x 0, z 0) -> (World, info)."""
    k = got['workshop hall']
    walls = theme['walls']
    roof_stairs = theme.get('roof') or 'deepslate_brick_stairs'
    roof_stairs = roof_stairs[0] if isinstance(roof_stairs, tuple) else roof_stairs
    roof = roof_stairs.removesuffix('_stairs') + 's' if roof_stairs.endswith('_brick_stairs') else \
        roof_stairs.removesuffix('_stairs')
    stairs = theme.get('stairs') or 'stone_brick_stairs'
    floor = theme.get('floor') or ('spruce_planks',)
    floor = floor[0] if isinstance(floor, tuple) else floor
    door = theme.get('door') or 'spruce_door'
    door = door if door.endswith('_door') else door + '_door'
    kilns = got.get('wall kilns')
    R = dict(wall=walls[0], base=walls[1] or walls[0], frame=theme.get('trim') or walls[1] or walls[0],
             corbel=stairs, foot_stairs=stairs, wall_stairs=form(src, n, walls[0], 'stairs'),
             floor=floor, ceiling=floor, door=door, roof=roof, roof_stairs=roof_stairs,
             roof_slab=form(src, n, roof, 'slab') if k.run == 2 else None,
             roof_wall=form(src, n, roof, 'wall') if k.finials else None, finial=FINIAL,
             kiln_stairs=form(src, n, kilns.block, 'stairs') if kilns else None,
             kiln_fire='blast_furnace', hearth='campfire')
    w = World()
    hall = Frame(k.wide, k.deep)
    tower = got.get('round tower')
    inside = tower_cells(tower)[0] if tower else set()
    build_hall(w, R, k, hall, lambda x, z: (x, z) in inside)
    for key in [kk for kk in got if kk == 'hall opening' or kk.startswith('hall opening ')]:
        o = got[key]
        for u0, u1 in o.spans:
            cut_opening(w, R, hall, o, u0, u1)
    ridge_top = gable_roof(w, R, k, hall)
    ridge_y = int(ridge_top) - 1
    info = {'ridge_top': ridge_top, 'ridge_y': ridge_y}
    q = got.get('quatrefoil')
    if q:
        u, y = q.at
        c = q.colours
        for (du, dy), part in (((0, -1), 'bottom'), ((-1, 0), 'sides'), ((0, 0), 'middle'), ((1, 0), 'sides'),
                               ((0, 1), 'top')):
            w.put(*hall.at(q.face, u + du, y + dy), c[part])
    if k.finials:
        ends = ((hall.x0 + hall.mid('-z'), hall.z0 - k.eaves), (hall.x0 + hall.mid('-z'), hall.z1 + k.eaves)) \
            if k.axis == 'z' else ((hall.x0 - k.eaves, hall.z0 + hall.mid('-x')), (hall.x1 + k.eaves, hall.z0 + hall.mid('-x')))
        for x, z in ends:
            w.put(x, ridge_y + 1, z, R['roof_wall'])
            for j in range(1, k.finials):
                w.put(x, ridge_y + 1 + j, z, R['finial'])
        info['finial_top'] = ridge_y + k.finials
    if kilns:
        info['kilns'], info['stack_top'], info['mouth'] = build_kilns(w, R, kilns, hall), kilns.top, kilns.mouth
    if tower:
        info['spire_tip'], info['flue_top'] = build_round_tower(w, R, tower)
        info.update(tower_c=tower.at, tower_across=tower.across, tower_top=tower.top, upper=tower.upper,
                    fire_y=info['spire_tip'])
    set_blocks(w, [got[kk] for kk in got if kk == 'hall blocks' or kk.startswith('hall blocks ')])
    if k.weather_to is not None:
        weather_low(w, k)
    if got.get('stone yard'):
        build_yard(w, got['stone yard'])
    if got.get('gantry crane'):
        build_crane(w, got['gantry crane'])
        info['crane_x'], info['crane_top'] = got['gantry crane'].x, got['gantry crane'].top
    return w, info


def compile_hall(src, facts, got, line, theme, themed, name, site, title, fail):
    """The compiler's hook (compiler._house): build the hall and its trade,
    and stand it on the site at its `at:` -> (its Build, the site's ground blocks)."""
    from .box import Box
    from .compiler import Build, captions_of
    from .site import lay_ground
    for word in got:
        if word not in WORDS and not word.startswith(tuple(f'{r} ' for r in REPEATED + ('blocks',))):
            fail(word, f"a workshop hall has no {word} so far: it has {', '.join(WORDS[3:])}")
    k = got['workshop hall']
    at = got.get('at')
    if not isinstance(at, tuple):
        fail('workshop hall', "say where the hall's front-left corner stands, like 'at: 4 from left, 2 from front'")
    local, info = build(src, line['workshop hall'], got, theme)
    w = World()
    box = Box(k.wide, k.deep, k.tall)
    box.x0, box.z0 = at
    if not title:
        lay_ground(w, site, box, 0)                     # the site's grass, under the hall and its yard
    for (x, y, z), b in local.items():
        if not (0 <= x + at[0] < site.width and 0 <= z + at[1] < site.depth):
            fail('at', f'the hall and its trade run off the site there ({x + at[0]} from left, '
                       f'{z + at[1]} from front; the site is {site.width} x {site.depth})')
        w.blocks[(x + at[0], y, z + at[1])] = b
    box.walls, box.foot = theme['walls'][0], theme['walls'][1] or ''
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at)
    b.workshop_hall = info
    return b, {}
