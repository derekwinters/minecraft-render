"""The word `windmill:`: a tower mill, a building of its own kind, with its
`sails:` and `machinery:` lines; its rooms take `furniture:` lines.

    windmill: base 9 across with chamfers of 2, 4 tall, raised 1, skirt of deepslate tiles,
              tower 7 across with chamfers of 1, stepping in to 5 across at row 11 on a course,
              polished andesite band, dark oak planks curb,
              floors at rows 7, 13 and 19, windows 2 tall on the four faces of each storey,
              base windows on the left and back, doors front and right,
              chiseled stone bricks lintels, cobblestone steps,
              cap 5 wide 6 deep 3 tall, panes in its sides 3 from the front
    sails: 4, 6 long, cloth 2 wide from 2 out, hub 2 in front of the cap, turning anticlockwise
    machinery: millstones in front of the shaft under a hopper chute, spur wheel at row 10, ...

Everything stands round the mill's axis, the middle of its `at:` square
(`base 9 across`: the square 9 x 9). Rows count from the ground (row 0
the ground's top row); a floor `at row 7` is walked on at row 7, its
slabs (the `floor:` line's thickness) under it.

The base is an octagon `9 across` (`chamfers of 2`: |x| + |z| <= its
half-width + 2 round the axis), its walls the `walls:` line's foot (the
walls' block upstairs) `4 tall` from the ground; `raised 1` lays its
floor at row 0, walked on at row 1. `skirt of deepslate tiles` slopes its
roof: the tiles' stairs on the wall's top row (a full tile on the
chamfers, so the hips close) and a second ring of stairs a row up round
the tower's foot. The `tower 7 across with chamfers of 1` rises out of the
skirt in the walls' block; `stepping in to 5 across at row 11 on a
course` tops the wide part with a course of the walls' stairs and goes on
5 across up to the band (`polished andesite band`) and the curb the cap
turns on (`dark oak planks curb`), the cap floor's two rows. `floors at
rows 7, 13 and 19` lays the storeys' floors, each inside the ring round
it. `windows 2 tall on the four faces of each storey` glazes the middle
of each face, a row over each floor; `base windows on the left and back`
two more in the base, a row over its floor. `doors front and right` sets
a door in the middle of those faces of the base (the theme's door), a
lintel over each (`chiseled stone bricks lintels`) and a step outside on
the ground (`cobblestone steps`: its stair).

The cap (`cap 5 wide 6 deep 3 tall`) stands on the curb, its front a
block behind the tower's front: walls of the `cap:` blocks (the `walls`
of `cap walls: dark oak planks`), posts at its corners, a deck over the
curb where it overhangs the tower, a gable at front and back and a roof
of the theme's tiles, ridge front to back, flush at the front and a block
over at the back; `panes in its sides 3 from the front`.

`sails: 4, 6 long, cloth 2 wide from 2 out, hub 2 in front of the cap,
turning anticlockwise` turns a windshaft out of the cap's front gable at
its walls' middle row to a hub `2 in front of the cap`, four stocks `6
long` from it, the cloth `2 wide` on each stock's trailing side `from 2
out` a block behind them, and a lattice in the stocks' plane on the
cloth's outer edge, every other bar and the tip (the `sails:` blocks:
`spruce log stocks, white wool cloth, spruce fence lattice, dark oak
hub`).

`machinery:` puts the works: `upright shaft from row 7` up the axis to
the windshaft, `spur wheel at row 10` and `wallower under the
windshaft` (trapdoors round the shaft: left, right and behind, or left,
right and in front), `brake wheel 2 behind the axis` (a ring round the
windshaft), `millstones 1 in front of the axis` (a bed stone and a
runner) `under a hopper chute` up to the next floor and the bin over it,
`sack hoist 1 left and 1 in front of the axis` (a sack on the base's
floor, a chain up through every floor to under the ridge), and
`ladders` ('at 0 right and 2 behind on a post behind', one for each floor
in turn: through the floor over it, its post up to that floor's slabs).

`stone bricks chimney 4 right and 2 behind of the axis rising 5` (on the
`windmill:` line) stands a stack of that block on the base's wall, from
the skirt's eaves row up 5 rows, a wall of the block on top (or, in a
corner of the base outside the tower's walls, from the skirt's upper
ring); an oven's hood against it inside is furniture (`stone bricks,
..., floor +1, 3 high`).

`cellar: 3 tall, cobblestone, stone brick floor, stone brick stairs down,
along the left wall, railed with spruce fence, closed with cobblestone`
digs a cellar under the base's octagon with 3 rows of headroom under the
base's floor, which is its ceiling: its walls (the line's block, else the
base's foot) under the base's walls, its floor inside them. `stairs down`
is a straight flight, a stair a row, its top stair in the base floor's
row: `along the left wall` down the inside of the left wall from the
front end of its straight (stepped off sideways, toward the room, from
the top stair's high half), descending toward the back to a block of
the cellar's floor straight on; otherwise along the inside of the back
wall, climbing toward the right (`climbing to the left`). The floor is
open over every stair, `railed with` a fence on the room's side of the
opening (not beside the top stair, where it is stepped off) and across
its far end, and `closed with` a block under each stair. Furniture `in the cellar` stands
on its floor, counted from the inside of the base's front-left corner.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import MasonError, _block, _err, _phrases

EXAMPLE = 'windmill: base 9 across with chamfers of 2, 4 tall, tower 7 across with chamfers of 1'
MILL_WORDS = ('theme', 'site', 'yard', 'at', 'windmill', 'walls', 'floor', 'windows', 'door', 'roof',
              'sails', 'machinery', 'furniture', 'cellar')
STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
SIDES = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
WAY = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}


@dataclass
class Mill:
    base: int = 0             # across
    base_chamfer: int = 0
    base_tall: int = 0
    raised: int = 0
    skirt: str = ''
    tower: int = 0
    chamfer: int = 0
    upper: int = 0            # the narrow part's across
    step_row: int = 0         # the course's row, where it steps in
    band: str = ''
    curb: str = ''
    floors: tuple = ()        # walking rows
    window_tall: int = 0
    base_windows: tuple = ()  # sides
    doors: tuple = ()         # sides
    lintel: str = ''
    step: str = ''
    cap: tuple = ()           # (wide, deep, tall)
    cap_panes: int = 0        # from the cap's front
    cap_walls: str = 'dark_oak_planks'
    cap_posts: str = 'dark_oak_log'
    cap_deck: str = 'spruce_planks'
    cap_roof: str = ''        # '' the theme's roof
    chimney: tuple = ()       # (block, (dx, dz), rows over the skirt's upper ring)
    cellar: object = None     # a cellar.Cellar under the base, or None
    cells: dict = field(default_factory=dict)


@dataclass
class Sails:
    count: int = 4
    long: int = 0
    cloth_wide: int = 0
    cloth_from: int = 0
    ahead: int = 0            # the hub in front of the cap
    anticlockwise: bool = True
    stock: str = 'spruce_log'
    cloth: str = 'white_wool'
    lattice: str = 'spruce_fence'
    hub: str = 'dark_oak_log'


@dataclass
class Machinery:
    shaft_from: int = 0
    shaft: str = 'dark_oak_log'
    gear: str = 'spruce_trapdoor'
    spur: int = 0
    wallower: bool = False
    wheel_behind: int = 0
    wheel: str = 'spruce_planks'
    stones: tuple = ()        # (dx, dz) from the axis
    chute: bool = False
    hoist: tuple = ()         # (dx, dz)
    ladders: list = field(default_factory=list)   # [((dx, dz), wall way, post?)]
    post: str = 'dark_oak_log'


def _ns(s):
    return tuple(int(k) for k in re.findall(r'\d+', s))


def _offset(s):
    """'1 left and 1 in front' -> (dx, dz) from the axis."""
    dx = dz = 0
    for k, w in re.findall(r'(\d+) (left|right|in front|behind)', s):
        if w == 'left':
            dx = -int(k)
        elif w == 'right':
            dx = int(k)
        elif w == 'in front':
            dz = -int(k)
        else:
            dz = int(k)
    return dx, dz


def read_windmill(src, n, value):
    m = Mill()
    value = re.sub(r'floors at rows? ([\d, and]+?)(?=, (?!\d)|$)', lambda g: 'floors at rows ' + g[1].replace(',', ''), value)
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        if g := re.fullmatch(r'(?:(.+?) )?chimney (.+?) of the axis rising (\d+)', p):
            m.chimney = (_block(src, n, g[1]) if g[1] else 'stone_bricks', _offset(g[2]), int(g[3]))
        elif g := re.fullmatch(r'base (\d+) across with chamfers of (\d+)', p):
            m.base, m.base_chamfer = int(g[1]), int(g[2])
        elif g := re.fullmatch(r'(\d+) (?:tall|high)', p):
            m.base_tall = int(g[1])
        elif g := re.fullmatch(r'raised (\d+)', p):
            m.raised = int(g[1])
        elif g := re.fullmatch(r'skirt of (.+)', p):
            m.skirt = _block(src, n, g[1])
        elif g := re.fullmatch(r'tower (\d+) across with chamfers of (\d+)', p):
            m.tower, m.chamfer = int(g[1]), int(g[2])
        elif g := re.fullmatch(r'stepping in to (\d+) across at row (\d+) on a course', p):
            m.upper, m.step_row = int(g[1]), int(g[2])
        elif g := re.fullmatch(r'(.+?) band', p):
            m.band = _block(src, n, g[1])
        elif g := re.fullmatch(r'(.+?) curb', p):
            m.curb = _block(src, n, g[1])
        elif g := re.fullmatch(r'floors at rows ([\d and]+)', p):
            m.floors = _ns(g[1])
        elif g := re.fullmatch(r'windows (\d+) (?:tall|high) on the four faces of each storey', p):
            m.window_tall = int(g[1])
        elif g := re.fullmatch(r'base windows on the (\w+) and (\w+)', p):
            m.base_windows = (g[1], g[2])
        elif g := re.fullmatch(r'doors (\w+) and (\w+)', p):
            m.doors = (g[1], g[2])
        elif g := re.fullmatch(r'(.+?) lintels?', p):
            m.lintel = _block(src, n, g[1])
        elif g := re.fullmatch(r'(.+?) steps', p):
            m.step = _block(src, n, g[1])
        elif g := re.fullmatch(r'cap (\d+) wide (\d+) deep (\d+) (?:tall|high)', p):
            m.cap = (int(g[1]), int(g[2]), int(g[3]))
        elif g := re.fullmatch(r'(.+?) cap (walls|posts|deck|roof)', p):
            setattr(m, 'cap_' + g[2], _block(src, n, g[1]))
        elif g := re.fullmatch(r'panes in its sides (\d+) from the front', p):
            m.cap_panes = int(g[1])
        else:
            _err(src, n, f"'{p}' is not part of a windmill: write it like '{EXAMPLE}'")
    if not (m.base and m.tower and m.base_tall):
        _err(src, n, f"say the base, how tall it is and the tower, like '{EXAMPLE}'")
    if m.tower >= m.base:
        _err(src, n, f"the tower rises out of the base: make it less than {m.base} across")
    if m.upper and (m.upper >= m.tower or not m.step_row):
        _err(src, n, f"it steps in to less than {m.tower} across, at a row: like 'stepping in to 5 across at row 11 on a course'")
    if len(m.floors) < 2:
        _err(src, n, "say the floors' rows, the base's first, like 'floors at rows 7, 13 and 19'")
    if not m.cap:
        _err(src, n, "a windmill has its cap: like 'cap 5 wide 6 deep 3 tall'")
    return m


def read_sails(src, n, value):
    s = Sails()
    for p in _phrases(value):
        if re.fullmatch(r'\d+', p):
            s.count = int(p)
        elif g := re.fullmatch(r'(\d+) long', p):
            s.long = int(g[1])
        elif g := re.fullmatch(r'cloth (\d+) wide from (\d+) out', p):
            s.cloth_wide, s.cloth_from = int(g[1]), int(g[2])
        elif g := re.fullmatch(r'hub (\d+) in front of the cap', p):
            s.ahead = int(g[1])
        elif p in ('turning anticlockwise', 'turning clockwise'):
            s.anticlockwise = p.endswith('anticlockwise')
        elif g := re.fullmatch(r'(.+?) (stocks|cloth|lattice|hub)', p):
            setattr(s, g[2] if g[2] != 'stocks' else 'stock', _block(src, n, g[1]))
        else:
            _err(src, n, f"'{p}' is not part of the sails: write it like 'sails: 4, 6 long, cloth 2 wide from 2 out, "
                         f"hub 2 in front of the cap, turning anticlockwise'")
    if s.count != 4:
        _err(src, n, "a mill turns 4 sails so far")
    if not s.long or not s.cloth_wide:
        _err(src, n, "say how long the stocks are and how wide the cloth, like '6 long, cloth 2 wide from 2 out'")
    return s


def read_machinery(src, n, value):
    k = Machinery()
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        if g := re.fullmatch(r'(?:(.+?) )?upright shaft from row (\d+)', p):
            k.shaft_from = int(g[2])
            k.shaft = _block(src, n, g[1]) if g[1] else k.shaft
        elif g := re.fullmatch(r'spur wheel at row (\d+)', p):
            k.spur = int(g[1])
        elif p == 'wallower under the windshaft':
            k.wallower = True
        elif g := re.fullmatch(r'(.+?) gears', p):
            k.gear = _block(src, n, g[1])
        elif g := re.fullmatch(r'(?:(.+?) )?brake wheel (\d+) behind the axis', p):
            k.wheel_behind = int(g[2])
            k.wheel = _block(src, n, g[1]) if g[1] else k.wheel
        elif g := re.fullmatch(r'millstones (.+?) of the axis( under a hopper chute)?', p):
            k.stones = _offset(g[1])
            k.chute = bool(g[2])
        elif g := re.fullmatch(r'sack hoist (.+?) of the axis', p):
            k.hoist = _offset(g[1])
        elif g := re.fullmatch(r'ladder at (.+?) on (?:a post (\w+)|the (\w+) wall)', p):
            way = g[2] or g[3]
            k.ladders.append((_offset(g[1].replace('0 right', '')), WAY[{'behind': 'back'}.get(way, way)], bool(g[2])))
        elif g := re.fullmatch(r'(.+?) posts', p):
            k.post = _block(src, n, g[1])
        else:
            _err(src, n, f"'{p}' is not part of a mill's machinery: write it like 'machinery: upright shaft from row 7, "
                         f"millstones 1 in front of the axis under a hopper chute'")
    return k


# ------------------------------------------------------------------ geometry
def octagon(r, chamfer):
    return {(dx, dz) for dx in range(-r, r + 1) for dz in range(-r, r + 1) if abs(dx) + abs(dz) <= r + chamfer}


def ring(r, chamfer):
    return octagon(r, chamfer) - octagon(r - 1, chamfer)


def inward(dx, dz):
    if abs(dx) >= abs(dz):
        return '+x' if dx < 0 else '-x'
    return '+z' if dz < 0 else '-z'


def _stairs(block):
    s = STAIRS_FOR.get(block, block.removesuffix('s') + '_stairs')
    return s if s in PALETTE else block + '_stairs'


def _slab(block):
    s = block.removesuffix('s') + '_slab'
    return s if s in PALETTE else block + '_slab'


def build_mill(w, box, m, s, k, walls, foot, floor, roof, door, glass):
    """Lay the mill on the ground (row 0) round the middle of its box."""
    cap_walls, cap_posts, cap_deck, roof = m.cap_walls, m.cap_posts, m.cap_deck, m.cap_roof or roof
    xc, zc = box.x0 + m.base // 2, box.z0 + m.base // 2
    rb, rl = m.base // 2, m.tower // 2
    rh = (m.upper or m.tower) // 2
    put = lambda dx, y, dz, b, **pr: w.put(xc + dx, y, zc + dz, b, **pr)   # noqa: E731
    f0, f_up = m.floors[0], m.floors[1:]
    slab = box.thick
    wall_top = m.base_tall - 1
    skirt_stairs = _stairs(m.skirt)
    # the base
    for dx, dz in octagon(rb - 1, m.base_chamfer):
        put(dx, f0 - 1, dz, floor)
    for dx, dz in ring(rb, m.base_chamfer):
        for y in range(0, wall_top + 1):
            put(dx, y, dz, foot)
        if max(abs(dx), abs(dz)) < rb:
            put(dx, wall_top + 1, dz, m.skirt)
        else:
            put(dx, wall_top + 1, dz, skirt_stairs, facing=inward(dx, dz), half='bottom')
    for dx, dz in octagon(rb - 1, m.base_chamfer) - octagon(rl - 1, m.chamfer):
        put(dx, wall_top + 2, dz, skirt_stairs, facing=inward(dx, dz), half='bottom')
    for side in m.base_windows:
        sx, sz = SIDES[side]
        for y in (f0 + 1, f0 + 2):
            put(sx * rb, y, sz * rb, glass)
    if m.chimney:                                     # a stack in a corner of the base, beside the tower
        block, (cx, cz), rows = m.chimney
        if (cx, cz) in ring(rb, m.base_chamfer):      # on the base's wall, from the skirt's eaves row
            low = wall_top + 1
        elif (cx, cz) in octagon(rb - 1, m.base_chamfer) - octagon(rl, m.chamfer):   # beside the tower
            low = wall_top + 2
        else:
            raise MasonError('chimney: it rises from the base\'s wall or a corner of the base outside the '
                             'tower\'s walls, where the skirt is: like \'4 right and 2 behind of the axis\'')
        for y in range(low, low + rows):
            put(cx, y, cz, block)
        cap = block.removesuffix('s') + '_wall'
        if cap in PALETTE:
            put(cx, low + rows, cz, cap)
    if m.cellar:
        _cellar(put, w, xc, zc, m, rb, f0, foot, floor)
    # the tower
    foot_row = wall_top + 3
    course = m.step_row or (m.floors[-1] - slab)
    for dx, dz in ring(rl, m.chamfer):
        for y in range(foot_row, course):
            put(dx, y, dz, walls)
        put(dx, course, dz, _stairs(walls), facing=inward(dx, dz), half='bottom')
    for dx, dz in octagon(rl - 1, m.chamfer):
        for y in (f_up[0] - 2, f_up[0] - 1):
            put(dx, y, dz, floor)
    band_row, curb_row = f_up[-1] - slab, f_up[-1] - 1
    for dx, dz in ring(rh, m.chamfer):
        for y in range(course, band_row):
            put(dx, y, dz, walls)
        put(dx, band_row, dz, m.band)
        put(dx, curb_row, dz, m.curb)
    for dx, dz in octagon(rh - 1, m.chamfer):
        for lv in f_up[1:]:
            for y in (lv - 2, lv - 1):
                put(dx, y, dz, floor)
    for ((dx, dz), _, _), hi in zip(k.ladders, f_up):
        for y in (hi - 2, hi - 1):
            w.remove(xc + dx, y, zc + dz)
    if k.hoist:
        for lv in f_up:
            for y in (lv - 2, lv - 1):
                w.remove(xc + k.hoist[0], y, zc + k.hoist[1])
    for r, lv in ((rl, f_up[0]), (rh, f_up[1])):
        for sx, sz in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            for y in range(lv + 1, lv + 1 + m.window_tall):
                put(sx * r, y, sz * r, glass)
    # the doors
    for side in m.doors:
        sx, sz = SIDES[side]
        way = WAY[side]
        for half, dy in (('lower', 0), ('upper', 1)):
            put(sx * rb, f0 + dy, sz * rb, door, facing=way, hinge='left', open=False, half=half)
        put(sx * rb, f0 + 2, sz * rb, m.lintel)
        back = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[way]
        put(sx * (rb + 1), 0, sz * (rb + 1), _stairs(m.step), facing=back, half='bottom')
    # the cap
    cw, cd, ct = m.cap
    x0, x1, z0, z1 = -(cw // 2), cw // 2, -rh, -rh + cd - 1
    cells = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    capring = {(x, z) for x, z in cells if x in (x0, x1) or z in (z0, z1)}
    top = f_up[-1] + ct - 1
    for dx, dz in cells - octagon(rh, m.chamfer):
        put(dx, curb_row, dz, cap_deck)
    for dx, dz in capring:
        for y in range(f_up[-1], top + 1):
            corner = dx in (x0, x1) and dz in (z0, z1)
            if corner:
                put(dx, y, dz, cap_posts, axis='y')
            else:
                put(dx, y, dz, cap_walls)
    if m.cap_panes:
        for dx in (x0, x1):
            put(dx, f_up[-1] + 1, z0 + m.cap_panes, glass)
    for dz in (z0, z1):
        for dx in range(x0 + 1, x1):
            put(dx, top + 1, dz, cap_walls)
    tiles = _stairs(roof)
    half = cw // 2 + 1
    for dz in range(z0, z1 + 2):
        for i in range(half):
            put(x0 - 1 + i, top + i, dz, tiles, facing='+x', half='bottom')
            put(x1 + 1 - i, top + i, dz, tiles, facing='-x', half='bottom')
        put(0, top + half - 1, dz, roof)
        put(0, top + half, dz, _slab(roof), half='bottom')
    ridge = top + half
    # the sails
    hub_y = f_up[-1] + 2
    sail_z = z0 - s.ahead
    for dz in range(sail_z, z1):
        put(0, hub_y, dz, k.shaft if dz > sail_z else s.hub, axis='z')
    arms = (((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((0, -1), (-1, 0)), ((1, 0), (0, -1)))
    if not s.anticlockwise:
        arms = tuple(((ax, ay), (-cx, -cy)) for (ax, ay), (cx, cy) in arms)
    stock, cloth, lattice = [], [], []
    for (ax, ay), (cx, cy) in arms:
        for a in range(1, s.long + 1):
            stock.append((ax * a, hub_y + ay * a, 'x' if ax else 'y'))
            if a < s.cloth_from:
                continue
            for b in range(1, s.cloth_wide + 1):
                p = (ax * a + cx * b, hub_y + ay * a + cy * b)
                cloth.append(p)
                if b == s.cloth_wide or a % 2 == 0 or a == s.long:
                    lattice.append(p)
    for dx, y, axis in stock:
        put(dx, y, sail_z, s.stock, axis=axis)
    for dx, y in cloth:
        put(dx, y, sail_z + 1, s.cloth)
    for dx, y in lattice:
        put(dx, y, sail_z, s.lattice)
    # the machinery
    if k.wheel_behind:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if max(abs(dx), abs(dy)) == 1:
                    put(dx, hub_y + dy, k.wheel_behind, k.wheel)
    if k.shaft_from:
        for y in range(k.shaft_from, hub_y):
            put(0, y, 0, k.shaft, axis='y')
    sx, sz = k.stones or (0, -1)
    if k.wallower:
        for dx, dz in ((-1, 0), (1, 0), (sx, sz)):
            put(dx, hub_y - 1, dz, k.gear, half='top', facing='+z')
    if k.spur:
        for dx, dz in ((-1, 0), (1, 0), (-sx, -sz)):
            put(dx, k.spur, dz, k.gear, half='top', facing='+z')
    m.cells = dict(m.cells, axis=(xc, zc), ridge=ridge, hub=hub_y, rooms=_rooms(xc, zc, m, rb, rl, rh, x0, x1, z0, z1),
                   sails=sail_z)
    return m


def cellar_floor(m):
    """The row of a windmill cellar's floor blocks: its headroom under the
    base's floor."""
    return m.floors[0] - 2 - m.cellar.height


def _cellar(put, w, xc, zc, m, rb, f0, foot, floor):
    """The cellar under the base's octagon and the flight down into it."""
    c = m.cellar
    cf, top = cellar_floor(m), f0 - 2                 # its floor's row; its top row, under the base's floor
    walls = c.block or foot
    inner = octagon(rb - 1, m.base_chamfer)
    for dx, dz in ring(rb, m.base_chamfer):
        for y in range(cf, top + 1):
            put(dx, y, dz, walls)
    for dx, dz in inner:
        put(dx, cf, dz, c.floor or c.block or floor)
        for y in range(cf + 1, top + 1):
            w.remove(xc + dx, y, zc + dz)
    stairs = []
    if c.stairs:
        block = c.stairs if c.stairs != 'yes' else _stairs(walls)
        rise, ch, r = f0 - (cf + 1), m.base_chamfer, rb - 1
        if rise > 2 * ch:                             # the foot's landing inside the straight too
            raise MasonError(f"cellar: the stairs down climb {rise} rows, a block along for each, and step off: "
                             f"a straight side of the base is {2 * ch + 1} long inside; make the cellar lower")
        for i in range(rise):
            if c.side:                                # down the left wall, descending toward the back
                dx, dz, facing, rail = -r, -ch + i, '-z', (1, 0)
            elif c.left:                              # along the back wall, climbing toward the left
                dx, dz, facing, rail = -ch + i, r, '-x', (0, -1)
            else:                                     # along the back wall, climbing toward the right
                dx, dz, facing, rail = ch - i, r, '+x', (0, -1)
            y = f0 - 1 - i
            for yy in range(y + 1, f0):               # the floor open over the stair
                w.remove(xc + dx, yy, zc + dz)
            put(dx, y, dz, block, facing=facing, half='bottom')
            stairs.append((xc + dx, y, zc + dz))
            for yy in range(cf + 1, y) if c.under else ():
                put(dx, yy, dz, c.under)
            ex, ez = dx + rail[0], dz + rail[1]
            if c.rail and i and w.get(xc + ex, f0, zc + ez) is None and w.get(xc + ex, f0 - 1, zc + ez) is not None:
                put(ex, f0, ez, c.rail)
        if c.rail:                                    # across the opening's far end, over the foot's landing
            ax, az = (dx, dz + 1) if c.side else (dx + (1 if c.left else -1), dz)
            if w.get(xc + ax, f0, zc + az) is None and w.get(xc + ax, f0 - 1, zc + az) is not None:
                put(ax, f0, az, c.rail)
    m.cells['cellar'] = (xc - rb + 1, xc + rb - 1, zc - rb + 1, zc + rb - 1, cf + 1)
    m.cells['stairs_down'] = stairs


def _rooms(xc, zc, m, rb, rl, rh, x0, x1, z0, z1):
    """Each floor's room (x0, x1, z0, z1, walking row): the base's, the
    storeys', the cap's."""
    out = [(xc - rb + 1, xc + rb - 1, zc - rb + 1, zc + rb - 1, m.floors[0]),
           (xc - rl + 1, xc + rl - 1, zc - rl + 1, zc + rl - 1, m.floors[1])]
    for lv in m.floors[2:-1]:
        out.append((xc - rh + 1, xc + rh - 1, zc - rh + 1, zc + rh - 1, lv))
    out.append((xc + x0 + 1, xc + x1 - 1, zc + z0 + 1, zc + z1 - 1, m.floors[-1]))
    return out


def build_works(w, m, k, furniture, fail):
    """The works through the floors (the stones, chute and bin, the hoist,
    the ladders) and the furniture standing in each floor's room, from the
    base up."""
    from .furniture import thing_cells
    xc, zc = m.cells['axis']
    f = m.floors
    put = lambda dx, y, dz, b, **pr: w.put(xc + dx, y, zc + dz, b, **pr)   # noqa: E731
    rooms = m.cells['rooms']
    if 'cellar' in m.cells:                           # the cellar's things, on its floor
        rooms = rooms + [m.cells['cellar']]
        down = [(k_, t) for k_, t in furniture if t.cellar]
        for _, t in down:
            t.storey = len(rooms) - 1
        _furnish(w, rooms, [ft for ft in down if ft[1].what != 'lantern'], thing_cells, fail)
        _furnish(w, rooms, [ft for ft in down if ft[1].what == 'lantern'], thing_cells, fail)
        for _, t in down:
            t.storey = -1
        furniture = [ft for ft in furniture if not ft[1].cellar]
    elif any(t.cellar for _, t in furniture):
        fail('furniture', "there is no cellar under the windmill: add one, like 'cellar: 3 tall, stairs down'")
    for i, lv in enumerate(f):
        mine = [ft for ft in furniture if ft[1].storey == i]
        if i == 0:
            _furnish(w, rooms, [ft for ft in mine if ft[1].what != 'lantern'], thing_cells, fail)
            if k.hoist:                                 # a sack on the hoist, its chain up to under the ridge
                hx, hz = k.hoist
                put(hx, lv, hz, 'barrel', facing='+y')
                for y in range(lv + 1, m.cells['ridge'] - 1):
                    put(hx, y, hz, 'chain')
            mine = [ft for ft in mine if ft[1].what == 'lantern']
        if i == 1 and k.stones:                         # the stones, the chute from the bin over them
            sx, sz = k.stones
            put(sx, lv, sz, 'smooth_stone')
            put(sx, lv + 1, sz, 'smooth_stone_slab', half='bottom')
            if k.chute:
                for y in range(lv + 2, f[2]):
                    put(sx, y, sz, 'hopper', facing='down')
        if i == 2 and k.stones and k.chute:             # the grain bin over the chute
            put(k.stones[0], lv, k.stones[1], 'barrel', facing='+y')
        if i < len(k.ladders) and i + 1 < len(f):       # up through the floor over it
            (dx, dz), wall, post = k.ladders[i]
            _ladder(w, xc + dx, zc + dz, lv, f[i + 1], wall, post, k.post, 2)
        _furnish(w, rooms, mine, thing_cells, fail)


def _furnish(w, rooms, things, thing_cells, fail):
    for key, t in things:
        x0, x1, z0, z1, y0 = rooms[t.storey]
        x, z = x0 + t.left, z0 + t.front
        if t.what == 'lantern' and not t.standing:     # hung under whatever is over it, or `floor +N`
            y = y0 + t.up
            while not t.up and w.get(x, y + 1, z) is None and y < y0 + 40:
                y += 1
            w.put(x, y, z, 'lantern', hanging=True)
            t.cells.append((x, y, z))
            continue
        for (px, py, pz), v in sorted(thing_cells(w, t, x, y0 + t.up, z, key, fail).items()):
            if v is not None:
                w.put(px, py, pz, v[0], **v[1])
                t.cells.append((px, py, pz))


def _ladder(w, x, z, lo, hi, wall, post, post_block, slab):
    dx, dz = STEP[wall]
    for y in range(lo, hi):
        w.put(x, y, z, 'ladder', wall=wall)
    if post:
        for y in range(lo, hi - slab):
            w.put(x + dx, y, z + dz, post_block, axis='y')
