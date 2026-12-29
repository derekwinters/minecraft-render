"""The word `lava house:`: a two-storey stone hall over an infinite lava
supply, a building of its own kind, with its `lava strips:`, `smelting
hall:`, `heat vent:` and `dripstone:` lines.

    lava house: 12 wide, 12 deep, 2 storeys of 6 rows, slabs 2 thick, dripstone block upper floor,
                polished diorite band at the upper floor, deepslate bricks eaves course,
                iron double door 3 tall at 5, iron bars transom, chiseled stone bricks lintel,
                deepslate bricks jambs, lanterns on brackets at 4 and 7 at row 5,
                iron bars windows 2 tall from row 1, ground windows at 3 and 8,
                upper side windows at 2 to 4 and 8 to 9, upper end windows at 5 to 6,
                polished diorite window jambs, chiseled stone bricks heads, lanterns at 5 3 and 5 8,
                stone brick stair on a dripstone block core along the back from 2, hipped roof
    lava strips: rows 2 wide at 2 and 8, 5 long, from 1, cauldrons half full, polished deepslate curb,
                 railed with stone brick wall, dripstone block posts with stalagmites 2 tall
    smelting hall: blast furnace then furnace then blast furnace then furnace from 2 at row 8,
                   chain at row 9
    heat vent: 2 wide, at 5 row 9, up to row 18, campfire in pale oak trapdoors, campfire facing right
    dripstone: benches at 1 8 and 1 9 and 10 8 and 10 9 upstairs, stalagmites 2 tall at 10 10,
               stalagmites 2 tall at 1 10 and 10 10 upstairs

Every place is counted from the hall's front-left corner (x from its left
wall, z from its front wall).

The hall (`12 wide, 12 deep`, an even width: the double door in its
middle) stands where `at:` puts it, its walls of the walls line's block on
a course of its foot, `2 storeys of 6 rows`: the cauldron hall on the
ground, a gallery over it walking at row 6 on a slab `2 thick` (its top
row the `upper floor`'s block), a roof deck as thick under a hipped roof
of the theme's roof, flush with the walls. A `band` on the upper slab's
two rows, an `eaves course` on the top row. The door: two halves of that
block `3 tall`, the left at `5`, a `transom`
of bars over them, a `lintel` over that, `jambs` beside; `lanterns on
brackets` (upside-down stairs of the walls) out over the lane at `row 5`,
a lantern hung under each. `ground windows` (on the side walls, counted
from the hall's front corner) and the upper ones are panes of the windows'
block `2 tall from row 1` over each floor, the upper ones with `jambs` of
their own block beside them and `heads` over them. `lanterns at 5 3` hang
under each ceiling. The stair climbs along the back wall to the right
`from 2`, a tread a row, its core under it, two clear rows over every
step, the slab opened over it, a rail round the opening.

`lava strips`: the cauldron rows (`2 wide`, the left at `2` and `8`),
`5 long` front to back `from 1`; over each cell from the floor up a
cauldron (`half full`: lava in a fixed half of them, spread by the site's cells), ONE pointed
dripstone hanging, a dripstone block, and the lava source at row 3 in a
`curb` round the strip (the front wall closes its front end); the upper
slab is open over each strip (the viewing hole), `railed with` that wall
block on the gallery, the hole's corners `posts` of dripstone block with
upright `stalagmites` on them.

`smelting hall`: on the ground floor at `row 8`, from `2` to the right, a furnace each two blocks, facing the
aisle: an ore chest over a hopper into its top, a fuel chest over a hopper
into its side, an output hopper under it into a `chain` of hoppers at
`row 9` in the floor, to an ingot-out chest at its end.

`heat vent`: a stack `2 wide` of the walls' block over a grate of bars in
the roof deck, `up to row 18`, the right cell capped with a block, the left
a lit campfire `in` a ring of open `trapdoors` (`campfire facing
right`: its front that way; left out, the front).

`dripstone`: dripstone-block `benches` and upright pointed dripstone
`stalagmites`, on the ground floor or `upstairs`.
"""
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .reading import _block, _err, _phrases

EXAMPLE = 'lava house: 12 wide, 12 deep, 2 storeys of 6 rows, slabs 2 thick'
LAVA_WORDS = ('theme', 'site', 'yard', 'at', 'lava house', 'lava strips', 'smelting hall', 'heat vent', 'dripstone',
              'walls', 'floor', 'furniture')
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
FULL = ((2, 3, 4, 2))           # a cauldron (x, z) is full where (2 x + 3 z) % 4 < 2: half of them, spread


def _door(block):
    """'iron' (the iron block) or 'iron door' -> 'iron_door'."""
    return block if block.endswith('_door') else block.removesuffix('_block').removesuffix('_planks') + '_door'


def _stairs(block):
    return STAIRS_FOR.get(block, block.removesuffix('s') + '_stairs')


def _cells(s):
    """'7 5 and 7 10' -> [(7, 5), (7, 10)]."""
    k = [int(v) for v in re.findall(r'\d+', s)]
    return [tuple(k[i:i + 2]) for i in range(0, len(k) - 1, 2)]


def _spans(s):
    """'4 to 6 and 10 to 11' -> [(4, 6), (10, 11)]."""
    return [(int(a), int(b)) for a, b in re.findall(r'(\d+) to (\d+)', s)]


@dataclass
class Hall:
    wide: int = 0
    deep: int = 0
    storeys: int = 2
    rows: int = 6
    slab: int = 2
    upper_floor: str = 'dripstone_block'
    band: str = ''
    eaves: str = ''
    door: str = 'iron_door'
    door_tall: int = 3
    door_at: int = 0
    transom: str = 'iron_bars'
    lintel: str = 'chiseled_stone_bricks'
    jambs: str = 'deepslate_bricks'
    brackets: tuple = ()
    bracket_row: int = 5
    bars: str = 'iron_bars'
    win_tall: int = 2
    win_up: int = 1
    ground_windows: tuple = ()
    side_windows: tuple = ()
    end_windows: tuple = ()
    window_jambs: str = 'polished_diorite'
    heads: str = 'chiseled_stone_bricks'
    lanterns: tuple = ()
    tread: str = 'stone_brick_stairs'
    core: str = 'dripstone_block'
    stair_from: int = 0
    hipped: bool = False


@dataclass
class Strips:
    wide: int = 2
    at: tuple = ()
    long: int = 0
    front: int = 0
    half_full: bool = False
    curb: str = 'polished_deepslate'
    rail: str = 'stone_brick_wall'
    post: str = 'dripstone_block'
    stalagmites: int = 0


@dataclass
class Smelting:
    kinds: tuple = ()
    left: int = 0
    row: int = 0
    chain: int = 0


@dataclass
class Vent:
    wide: int = 2
    at: int = 0
    row: int = 0
    top: int = 0
    trapdoor: str = 'pale_oak_trapdoor'
    facing: str = '-z'


@dataclass
class Dripstone:
    benches: list = field(default_factory=list)       # [(x, z, upstairs)]
    stalagmites: list = field(default_factory=list)   # [(x, z, tall, upstairs)]


def _read(src, n, value, word, table, example):
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of a {word}: write it like '{example}'")


def read_lava_house(src, n, value):
    h = Hall()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: h.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'lava house', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'(\d+) storeys of (\d+) rows', lambda g: put(storeys=int(g[1]), rows=int(g[2]))),
        (r'slabs (\d+) thick', lambda g: put(slab=int(g[1]))),
        (r'(.+?) band at the upper floor', lambda g: put(band=b(g[1]))),
        (r'(.+?) upper floor', lambda g: put(upper_floor=b(g[1]))),
        (r'(.+?) eaves course', lambda g: put(eaves=b(g[1]))),
        (r'(.+?) double door (\d+) tall at (\d+)',
         lambda g: put(door=_door(b(g[1])), door_tall=int(g[2]),
                       door_at=int(g[3]))),
        (r'(.+?) transom', lambda g: put(transom=b(g[1]))),
        (r'(.+?) window jambs', lambda g: put(window_jambs=b(g[1]))),
        (r'(.+?) lintel', lambda g: put(lintel=b(g[1]))),
        (r'(.+?) jambs', lambda g: put(jambs=b(g[1]))),
        (r'lanterns on brackets at ([\d and]+) at row (\d+)',
         lambda g: put(brackets=tuple(int(k) for k in re.findall(r'\d+', g[1])), bracket_row=int(g[2]))),
        (r'(.+?) windows (\d+) tall from row (\d+)', lambda g: put(bars=b(g[1]), win_tall=int(g[2]), win_up=int(g[3]))),
        (r'ground windows at ([\d and]+)', lambda g: put(ground_windows=tuple(int(k) for k in re.findall(r'\d+', g[1])))),
        (r'upper side windows at ([\d to and]+)', lambda g: put(side_windows=tuple(_spans(g[1])))),
        (r'upper end windows at ([\d to and]+)', lambda g: put(end_windows=tuple(_spans(g[1])))),
        (r'(.+?) heads', lambda g: put(heads=b(g[1]))),
        (r'lanterns at ([\d and]+)', lambda g: put(lanterns=tuple(_cells(g[1])))),
        (r'(.+?) stair on an? (.+?) core along the back from (\d+)',
         lambda g: put(tread=b(g[1]) if b(g[1]).endswith('_stairs') else _stairs(b(g[1])), core=b(g[2]),
                       stair_from=int(g[3]))),
        (r'hipped roof', lambda g: put(hipped=True)),
    ], EXAMPLE)
    if not (h.wide and h.deep) or h.wide % 2:
        _err(src, n, f"say how wide (an even number: the double door in the middle) and how deep, like '{EXAMPLE}'")
    if not h.door_at:
        _err(src, n, "say where its double door is, like 'iron double door 3 tall at 5'")
    return h


def read_lava_strips(src, n, value):
    s = Strips()
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    b = lambda v: _block(src, n, v)                     # noqa: E731
    _read(src, n, value, 'lava strips', [
        (r'rows (\d+) wide at ([\d and]+)', lambda g: put(wide=int(g[1]), at=tuple(int(k) for k in re.findall(r'\d+', g[2])))),
        (r'(\d+) long', lambda g: put(long=int(g[1]))),
        (r'from (\d+)', lambda g: put(front=int(g[1]))),
        (r'cauldrons half full', lambda g: put(half_full=True)),
        (r'(.+?) curb', lambda g: put(curb=b(g[1]))),
        (r'railed with (.+)', lambda g: put(rail=b(g[1]))),
        (r'(.+?) posts with stalagmites (\d+) tall', lambda g: put(post=b(g[1]), stalagmites=int(g[2]))),
    ], 'lava strips: rows 2 wide at 2 and 8, 5 long, from 1')
    if not (s.at and s.long):
        _err(src, n, "say where the rows are and how long, like 'rows 2 wide at 2 and 8, 5 long, from 1'")
    return s


def read_smelting_hall(src, n, value):
    s = Smelting()
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'smelting hall', [
        (r'(.+?) from (\d+) at row (\d+)',
         lambda g: put(kinds=tuple(_block(src, n, k) for k in g[1].split(' then ')), left=int(g[2]), row=int(g[3]))),
        (r'chain at row (\d+)', lambda g: put(chain=int(g[1]))),
    ], 'smelting hall: blast furnace then furnace from 2 at row 8, chain at row 9')
    if not (s.kinds and s.chain):
        _err(src, n, "say its furnaces and its chain, like 'blast furnace then furnace from 2 at row 8, chain at row 9'")
    return s


def read_heat_vent(src, n, value):
    v = Vent()
    put = lambda **kw: v.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'heat vent', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'at (\d+) row (\d+)', lambda g: put(at=int(g[1]), row=int(g[2]))),
        (r'up to row (\d+)', lambda g: put(top=int(g[1]))),
        (r'campfire in (.+?) trapdoors', lambda g: put(trapdoor=_block(src, n, g[1] + ' trapdoor'))),
        (r'campfire facing (front|back|left|right)',
         lambda g: put(facing={'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}[g[1]])),
    ], 'heat vent: 2 wide, at 5 row 9, up to row 18')
    if not (v.at and v.top) or v.wide != 2:
        _err(src, n, "say where the stack stands and how high, 2 wide, like '2 wide, at 5 row 9, up to row 18'")
    return v


def read_dripstone(src, n, value):
    d = Dripstone()
    _read(src, n, value, 'dripstone', [
        (r'benches at ([\d and]+?)( upstairs)?', lambda g: d.benches.extend((x, z, bool(g[2])) for x, z in _cells(g[1]))),
        (r'stalagmites (\d+) tall at ([\d and]+?)( upstairs)?',
         lambda g: d.stalagmites.extend((x, z, int(g[1]), bool(g[3])) for x, z in _cells(g[2]))),
    ], 'dripstone: benches at 1 8 upstairs, stalagmites 2 tall at 10 10')
    return d


# ------------------------------------------------------------------ building
def _rim(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def build_lava_house(w, box, h, s, sm, v, d, walls, foot, floor, roof):
    """Lay the lava house in its box (row 0 the walking level) -> its cells,
    for labels and checks."""
    x0, z0 = box.x0, box.z0
    x1, z1 = x0 + h.wide - 1, z0 + h.deep - 1
    ix0, ix1, iz0, iz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    upper = h.rows * (h.storeys - 1)
    top = h.rows * h.storeys - 1
    deck = (top - 1, top)
    drow = (upper - h.slab, upper - 1)
    stairs = _stairs(walls)

    def is_(x, y, z, name):
        blk = w.get(x, y, z)
        return blk is not None and blk.name == name
    # ---- shell: walls, the floor, the upper slab and the roof deck, 2 thick
    for x, z in _rim(x0, x1, z0, z1):
        w.put(x, -1, z, foot)
        for y in range(0, top + 1):
            w.put(x, y, z, walls)
    for x in range(ix0, ix1 + 1):
        for z in range(iz0, iz1 + 1):
            w.put(x, -1, z, floor)
            for y in drow + deck:
                w.put(x, y, z, walls)
            w.put(x, drow[1], z, h.upper_floor)
    for x, z in _rim(x0, x1, z0, z1):                   # the course of the foot, the band, the eaves course
        for y, blk in ((0, foot), *((y, h.band) for y in drow if h.band), (top, h.eaves)):
            if blk and is_(x, y, z, walls):
                w.put(x, y, z, blk)
    # ---- the lava strips
    rows = [(box.x0 + a, box.x0 + a + s.wide - 1) for a in s.at]
    rz0, rz1 = box.z0 + s.front, box.z0 + s.front + s.long - 1
    hole_back = rz1 + 1
    columns = []
    a, bb, mod, lt = FULL
    for rx0, rx1 in rows:
        for x in range(rx0, rx1 + 1):
            for z in range(rz0, rz1 + 1):
                full = s.half_full and (a * x + bb * z) % mod < lt     # by the site's cells
                if full:
                    w.put(x, 0, z, 'lava_cauldron', level=3, fill='fill')
                else:
                    w.put(x, 0, z, 'cauldron')
                w.put(x, 1, z, 'pointed_dripstone', direction='down')
                w.put(x, 2, z, 'dripstone_block')
                w.put(x, 3, z, 'lava')
                for y in drow:
                    w.remove(x, y, z)
                columns.append((x, z))
    curb = []
    for rx0, rx1 in rows:
        for x in range(rx0 - 1, rx1 + 2):
            for z in range(rz0, hole_back + 1):
                if rx0 <= x <= rx1 and z <= rz1:
                    continue
                w.put(x, 3, z, s.curb)
                curb.append((x, z))
    # ---- the stair along the back wall, climbing to the right
    sz, sx0 = iz1, box.x0 + h.stair_from
    stair = []
    for k in range(h.rows):
        x = sx0 + k
        for y in range(0, k):
            w.put(x, y, sz, h.core)
        w.put(x, k, sz, h.tread, facing='+x')
        stair.append((x, k, sz))
        for y in (k + 1, k + 2):
            if y in drow and w.get(x, y, sz) is not None:
                w.remove(x, y, sz)
    for k in range(h.rows):                             # the slab 2 thick or open, never a shelf
        x = sx0 + k
        have = [y for y in drow if w.get(x, y, sz) is not None]
        if len(have) == 1 and w.get(x, have[0], sz).name != h.tread:
            w.remove(x, have[0], sz)
    well = [(sx0 + k, sz) for k in range(h.rows) if w.get(sx0 + k, drow[1], sz) is None]
    # ---- the gallery's rails and the holes' corner posts
    aisle = (rows[0][1] + 1, rows[1][0] - 1) if len(rows) > 1 else (rows[0][1] + 1, rows[0][1] + 1)
    posts = [(ix0, rz0), (ix1, rz0), (ix0, hole_back), (ix1, hole_back)]
    rails = set()
    for x in (aisle[0], aisle[1], ix0, ix1):
        for z in range(rz0, hole_back + 1):
            rails.add((x, z))
    for x in list(range(ix0, aisle[0] + 1)) + list(range(aisle[1], ix1 + 1)):
        rails.add((x, hole_back))
    top_tread = (stair[-1][0], stair[-1][2])
    for hx, hz in well:
        for dx, dz in NB4:
            q = (hx + dx, hz + dz)
            if (q not in well and q != top_tread and ix0 <= q[0] <= ix1 and iz0 <= q[1] <= iz1
                    and w.get(q[0], drow[1], q[1]) is not None):
                rails.add(q)
    rails -= set(posts)
    for x, z in rails:
        w.put(x, upper, z, s.rail)
    for x, z in posts:
        w.put(x, upper, z, s.post)
        for k in range(s.stalagmites):
            w.put(x, upper + 1 + k, z, 'pointed_dripstone', direction='up')
    # ---- dripstone benches and stalagmites, the hanging lanterns
    for up in (False, True):
        fl = upper if up else 0
        for x, z, u in d.benches if d else ():
            if u == up:
                w.put(box.x0 + x, fl, box.z0 + z, 'dripstone_block')
        for x, z, tall, u in d.stalagmites if d else ():
            if u == up:
                for k in range(tall):
                    w.put(box.x0 + x, fl + k, box.z0 + z, 'pointed_dripstone', direction='up')
    for fl, ceiling in ((0, drow[0]), (upper, deck[0])):
        for x, z in h.lanterns:
            w.put(box.x0 + x, ceiling - 1, box.z0 + z, 'lantern', hanging=True)
    # ---- the smelting hall
    hall = _smelting(w, box, sm) if sm else None
    # ---- the double door, its transom, lintel and jambs; the lanterns on brackets
    dxs = (box.x0 + h.door_at, box.x0 + h.door_at + 1)
    for y in range(h.door_tall):
        w.put(dxs[0] - 1, y, z0, h.jambs)
        w.put(dxs[1] + 1, y, z0, h.jambs)
    for x in dxs:
        w.remove(x, 0, z0)
        w.remove(x, 1, z0)
        w.put(x, h.door_tall - 1, z0, h.transom)
        w.put(x, h.door_tall, z0, h.lintel)
    for x, hinge in zip(dxs, ('left', 'right')):
        for half, dy in (('lower', 0), ('upper', 1)):
            w.put(x, dy, z0, h.door, facing='-z', hinge=hinge, open=False, half=half)
    for x in h.brackets:
        w.put(box.x0 + x, h.bracket_row, z0 - 1, stairs, facing='+z', half='top')
        w.put(box.x0 + x, h.bracket_row - 1, z0 - 1, 'lantern', hanging=True)
    # ---- the windows: panes of bars
    wy = [h.win_up + k for k in range(h.win_tall)]
    uy = [upper + h.win_up + k for k in range(h.win_tall)]
    for xs in (x0, x1):
        for z in h.ground_windows:
            for y in wy:
                w.put(xs, y, box.z0 + z, h.bars, axis='z')
        for a0, a1 in h.side_windows:
            for z in range(box.z0 + a0, box.z0 + a1 + 1):
                for y in uy:
                    w.put(xs, y, z, h.bars, axis='z')
                w.put(xs, uy[-1] + 1, z, h.heads)
            for y in uy:
                w.put(xs, y, box.z0 + a0 - 1, h.window_jambs)
                w.put(xs, y, box.z0 + a1 + 1, h.window_jambs)
    for zs in (z0, z1):
        for a0, a1 in h.end_windows:
            for x in range(box.x0 + a0, box.x0 + a1 + 1):
                for y in uy:
                    w.put(x, y, zs, h.bars)
                w.put(x, uy[-1] + 1, zs, h.heads)
            for y in uy:
                w.put(box.x0 + a0 - 1, y, zs, h.window_jambs)
                w.put(box.x0 + a1 + 1, y, zs, h.window_jambs)
    # ---- the hipped roof, flush with the walls
    ridge = _hip(w, x0, x1, z0, z1, top + 1, roof) if h.hipped else top + 1
    # ---- the heat vent: a grate in the deck, the stack over it, a campfire in trapdoors on top
    fire = None
    if v:
        vx0, vx1, vz = box.x0 + v.at, box.x0 + v.at + 1, box.z0 + v.row
        for x in (vx0, vx1):
            w.put(x, deck[0], vz, h.bars)
            for y in range(deck[1], v.top + 1):
                w.put(x, y, vz, walls)
        w.put(vx1, v.top + 1, vz, walls)
        fire = (vx0, v.top + 1, vz)
        w.put(*fire, 'campfire', lit=True, facing=v.facing)
        for dx, dz in NB4:
            blk = w.get(vx0 + dx, v.top + 1, vz + dz)
            if blk is not None:
                continue
            face = {(1, 0): '-x', (-1, 0): '+x', (0, 1): '-z', (0, -1): '+z'}[(dx, dz)]
            w.put(vx0 + dx, v.top + 1, vz + dz, v.trapdoor, facing=face, half='bottom', open=True)
    return dict(box=(x0, x1, z0, z1), inner=(ix0, ix1, iz0, iz1), upper=upper, top=top, ridge=ridge, drow=drow,
                rows=[(r0, r1, rz0, rz1) for r0, r1 in rows], columns=columns, curb=curb, stair=stair, well=well,
                rails=rails, door=dxs, hall=hall, fire=fire, vent=None if not v else (box.x0 + v.at, box.z0 + v.row))


def _hip(w, x0, x1, z0, z1, y, roof):
    """A hipped roof of stair rings from y up -> the row over its top."""
    stairs, cap = _stairs(roof), roof
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    w.put(x, y, z, cap)
            break
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, stairs, facing='+z')
            w.put(x, y, z1, stairs, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(x0, y, z, stairs, facing='+x')
            w.put(x1, y, z, stairs, facing='-x')
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        y += 1
    return y


def _smelting(w, box, sm):
    """The furnace row, its hoppers and chests -> its cells."""
    x0, rz, cz = box.x0 + sm.left, box.z0 + sm.row, box.z0 + sm.chain
    units = []
    for i, kind in enumerate(sm.kinds):
        x = x0 + 2 * i
        w.put(x, 0, rz, kind, facing='-z')
        w.put(x, 1, rz, 'hopper', facing='down')
        w.put(x, 2, rz, 'chest', facing='-z')
        w.put(x + 1, 0, rz, 'hopper', facing='-x')
        w.put(x + 1, 1, rz, 'chest', facing='-z')
        w.put(x, -1, rz, 'hopper', facing='+z')
        units.append((x, kind))
    last = x0 + 2 * len(sm.kinds) - 1
    for x in range(x0, last + 1):
        w.put(x, -1, cz, 'hopper', facing='+x')
    out = (last + 1, -1, cz)
    w.put(*out, 'chest', facing='-z')
    return dict(units=units, x0=x0, last=last, row=rz, chain=cz, out=out)
