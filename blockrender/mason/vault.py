"""The storage vault words: a vault of chests dug under the whole site.

    vault: 6 deep
    chest walls: [left 4 to 11, back 4 to 11, right 5 to 12, front 3 to 8]
    chest spine: 5 from left, 5 to 12 from front
    vault stair: 10 from left, 4 to 10 from front, door on the left
    sorting: [3 3 facing back, 7 10 facing back fed from above]
    vault lanterns: 3 8, 5 4, 7 7

Every place is counted from the site's front-left corner, x from the left
and z from the front, as `blocks:` lines in a yard are.

`vault: 6 deep` digs a storage vault under the whole site, its walk 6 rows
under the ground the buildings stand on (y -6). Its ring of walls stands
on the site's edge, from 3 rows under the walk to the ground, of the
walls' block (deepslate bricks; `of stone bricks` names another), with a
course of the trim (deepslate tiles; `deepslate tile trim`) at the walk
and the cornice and a band (polished diorite; `polished diorite band`)
between them. Its floor is 2 thick, a top of polished deepslate (`polished
deepslate floor`) on a slab of stone bricks (`stone brick slab`), the slab
its ceiling's block too, a row under the ground. Under each building's
rooms the row between the ceiling and the floor is the building's walls'
block.

`chest walls: left 4 to 11` stands a run of chests against that wall, in
the row just inside the ring, along it from 4 to 11 (x along the front and
back walls, z along the left and right ones): two chests, a post of the
trim, two chests, and so on, each column of chests 3 high (`2 high`)
facing the room from a row under the walk, an item frame on the wall over
it (`frames holding potato, wheat, ...`, an item in each frame in turn,
`spare` for an empty one),
the posts up to the cornice. A run ending 3 blocks or fewer from a corner
fills the rest of the row to that corner with posts. In front of the
chests the walk is sunk a row, of the band's block, from the first chest
to the last (on to the corner past corner posts), an item frame in it
under the left chest of each pair (`strip frames holding sugar, paper`: an
item in each in turn), a step of the band's stairs up out of it
by the last post.

`chest spine: 5 from left, 5 to 12 from front` stands a spine of chests
down the vault: a core of the walls' block along x 5, z 5 to 12, chests 2
high (`3 high`) on both sides facing out, in pairs between posts of the
trim, the band over the core, a frame over each column of chests
(`right frames holding potato, beetroot`: an item in each of that face's
frames in turn along the spine, `left`, or `front` and `back` across;
`spare` leaves one empty).
`across 5 from front, 3 to 10 from left` runs one left to right.

`vault stair: 10 from left, 4 to 10 from front, door on the left` climbs
from the walk to the building over it in a straight flight of the band's
stairs along x 10: the first tread at z 4 on the walk, a stair a row up at
each block, the top step at z 10 in the building's floor (of the walls'
block's stairs), the floor and ceiling open over the flight. A core 3 wide
holds it, from 3 blocks before the first tread to 1 past the top step, in
the ring's courses; at its foot a landing with a lantern, and in the core's
wall beside the landing one iron door (`door on the right`), a button
either side of it. `10 to 4` climbs toward the front, and `across 6 from
front, 3 to 9 from left` left to right.

`sorting: 3 3 facing back` sets a copper chest on the walk at (3, 3),
facing back, a copper golem in front of it facing the same way (`golem on
the left`, `on the right`, seen from behind the chest); `fed from above`
drops a line of hoppers into the chest from the floor over it.
`sorting: column at 6 8 and 6 9, facing right, fed at 6 9, barrel at 7 1
10, line ...` puts the copper chest at the foot of that chest column
instead, fed from behind (copper_column.py: the greymantle vault rule).

`vault lanterns: 3 8, 5 4` hangs a lantern from the cornice's row over each
place named.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import MasonError, _block, _err

VAULT = 'vault: 6 deep'
RUN = 'chest walls: left 4 to 11'
SPINE = 'chest spine: 5 from left, 5 to 12 from front'
STAIR = 'vault stair: 10 from left, 4 to 10 from front, door on the left'
SORTING = 'sorting: 3 3 facing back'
LANTERNS = 'vault lanterns: 3 8, 5 4'
WALLS, TRIM, BAND, FLOOR, SLAB = 'deepslate_bricks', 'deepslate_tiles', 'polished_diorite', \
    'polished_deepslate', 'stone_bricks'
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
STEP = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}
BACK = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
LEFT = {'+z': '-x', '-x': '-z', '-z': '+x', '+x': '+z'}   # seen from behind a thing facing that way
RIGHT = {v: k for k, v in LEFT.items()}
WORDS = ('vault', 'chest wall', 'chest spine', 'vault stair', 'sorting', 'vault lanterns')
REPEATED = ('chest wall', 'chest spine', 'sorting')
CEILING = -2                                              # the ceiling's row, a row under the ground's


@dataclass
class Vault:
    """A storage vault under the whole site."""
    deep: int = 6
    walls: str = WALLS
    trim: str = TRIM
    band: str = BAND
    floor: str = FLOOR
    slab: str = SLAB


@dataclass
class ChestRun:
    """A run of chests along a wall of the vault."""
    wall: str                     # 'front', 'back', 'left', 'right'
    a: int
    b: int
    high: int = 3
    holding: tuple = ()           # the items in the frames over the columns, in turn
    strip_holding: tuple = ()     # the items in the sunk strip's frames, in turn


@dataclass
class Spine:
    """A spine of chests down the vault."""
    at: int                       # the core's x (z when across)
    a: int
    b: int
    across: bool = False
    high: int = 2
    holding: dict = field(default_factory=dict)   # a face ('-x' ...) -> the items in its frames, in turn


@dataclass
class VaultStair:
    """The flight from the walk up into the building over it."""
    at: int                       # the flight's x (z when across)
    a: int                        # the first tread's z (x when across), on the walk
    b: int                        # the top step's, in the building's floor
    door: str = 'left'
    across: bool = False
    cells: list = field(default_factory=list)   # (x, y, z) of each tread, once built


@dataclass
class Sorting:
    """A copper chest, its copper golem, maybe fed from above."""
    x: int
    z: int
    facing: str
    golem: str = 'front'          # 'front', 'left', 'right'
    fed: bool = False


def _phr(value):
    return [p.strip() for p in str(value).split(',') if p.strip()]


def read_vault(src, n, value):
    """'6 deep, of stone bricks, deepslate tile trim' -> Vault."""
    v = Vault()
    for p in _phr(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? deep', p):
            v.deep = int(m[1])
        elif re.fullmatch(r'(?:under )?(?:the )?whole (?:site|plot)', p):
            continue
        elif m := re.fullmatch(r'(.+) (trim|band|floor|slab)', p):
            setattr(v, m[2], _block(src, n, m[1]))
        else:
            v.walls = _block(src, n, p.removeprefix('of '))
    if v.deep < 4:
        _err(src, n, f"a vault is at least 4 deep, for its chests and cornice: like '{VAULT}'")
    return v


def read_chest_run(src, n, value):
    """'left 4 to 11' (', 2 high', ', frames holding potato, wheat', ', strip
    frames holding sugar, paper') -> ChestRun."""
    value, _, low = str(value).partition('strip frames holding')
    head, _, items = value.partition('frames holding')
    m = re.fullmatch(r'(front|back|left|right)(?: wall)?,? (?:from )?(\d+) to (\d+)(?:,? (\d+) high)?,?',
                     head.strip())
    if not m:
        _err(src, n, f"say the wall and where the run goes along it, like '{RUN}'")
    a, b = sorted((int(m[2]), int(m[3])))
    def item(i):
        return None if i == 'spare' else '_'.join(i.split())
    holding = tuple(item(i) for i in _phr(items))
    return ChestRun(m[1], a, b, int(m[4] or 3), holding, tuple(item(i) for i in _phr(low)))


def read_spine(src, n, value):
    """'5 from left, 5 to 12 from front' or 'across 6 from front, 3 to 10 from left'
    (', right frames holding potato, beetroot', ', left frames holding pumpkin')."""
    head, *rest = re.split(r',\s*(left|right|front|back) frames holding\s+', str(value).strip())
    m = re.fullmatch(r'(across )?(\d+) from (left|front), (\d+) to (\d+) from (left|front)(?:, (\d+) high)?',
                     head.strip())
    if not m or m[3] == m[6] or bool(m[1]) != (m[3] == 'front'):
        _err(src, n, f"say the spine's core and its ends, like '{SPINE}'")
    a, b = sorted((int(m[4]), int(m[5])))
    holding = {}
    for side, items in zip(rest[::2], rest[1::2]):
        if (side in ('front', 'back')) != bool(m[1]):
            _err(src, n, f"a spine along z has left and right faces, one across front and back, like "
                         f"'{SPINE}, right frames holding potato, beetroot'")
        holding[{'left': '-x', 'right': '+x', 'front': '-z', 'back': '+z'}[side]] = tuple(
            None if i == 'spare' else '_'.join(i.split()) for i in _phr(items))
    return Spine(int(m[2]), a, b, bool(m[1]), int(m[7] or 2), holding)


def read_vault_stair(src, n, value):
    """'10 from left, 4 to 10 from front, door on the left' -> VaultStair."""
    m = re.fullmatch(r'(across )?(\d+) from (left|front), (\d+) to (\d+) from (left|front)'
                     r'(?:, (?:iron )?door on the (left|right))?', str(value).strip())
    if not m or m[3] == m[6] or bool(m[1]) != (m[3] == 'front') or m[4] == m[5]:
        _err(src, n, f"say the flight's line and its first and top steps, like '{STAIR}'")
    return VaultStair(int(m[2]), int(m[4]), int(m[5]), m[7] or 'left', bool(m[1]))


def read_sorting(src, n, value):
    """'3 3 facing back' (', golem on the left', ', fed from above') -> Sorting;
    'column at 6 8 and 6 9, facing right, ...' -> a CopperColumn (copper_column.py)."""
    if str(value).strip().startswith('column '):
        from .copper_column import read_copper_column
        return read_copper_column(src, n, value, 'sorting: column at 6 8 and 6 9, facing right, fed at 6 9, '
                                                 'barrel at 7 1 10, line 7 0 10 then 7 -1 10 then 5 -1 10 then 5 -1 9')
    m = re.fullmatch(r'(\d+) (\d+),? facing (front|back|left|right)(?:,? golem (in front|on the left|on the right))?'
                     r'(,? fed from above)?', str(value).strip())
    if not m:
        _err(src, n, f"say where the copper chest stands, x z from the site's corner, and its facing, "
                     f"like '{SORTING}'")
    return Sorting(int(m[1]), int(m[2]), FACE[m[3]], (m[4] or 'in front').split()[-1], bool(m[5]))


def read_vault_lanterns(src, n, value):
    """'3 8, 5 4' -> [(3, 8), (5, 4)]."""
    out = []
    for p in _phr(value):
        m = re.fullmatch(r'(\d+) (\d+)', p)
        if not m:
            _err(src, n, f"say each lantern's x z from the site's corner, like '{LANTERNS}'")
        out.append((int(m[1]), int(m[2])))
    return out


# ---------------------------------------------------------------- building
def _row(run, w, d):
    """The run's row just inside the ring: (its cells from its corner at the
    low end to the one at the high end, the axis along it, the way its chests
    face, the row in front of it's offset)."""
    if run.wall in ('front', 'back'):
        z = 1 if run.wall == 'front' else d - 2
        return [(x, z) for x in range(1, w - 1)], 0, ('+z' if run.wall == 'front' else '-z')
    x = 1 if run.wall == 'left' else w - 2
    return [(x, z) for z in range(1, d - 1)], 1, ('+x' if run.wall == 'left' else '-x')


def _pattern(n):
    """'c' (a chest) or 'p' (a post) for each of n cells: pair, post, pair, ..."""
    return ['p' if i % 3 == 2 else 'c' for i in range(n)]


def lay_out(w, d, runs):
    """{(x, z): (facing, high, item)} of the walls' chests, the set of
    posts, and the sunk strip: {(x, z): facing of its wall's chests},
    the frames in it {(x, z): facing}, and its steps {(x, z): facing}."""
    chests, posts, strip, frames, steps = {}, set(), {}, {}, {}
    for run in runs:
        row, ax, face = _row(run, w, d)
        cells = [q for q in row if run.a <= q[ax] <= run.b]
        kinds = _pattern(len(cells))
        items = iter(run.holding)
        for q, k in zip(cells, kinds):
            if k == 'c':
                chests[q] = (face, run.high, next(items, None))
            else:
                posts.add(q)
        lo = [q for q in row if q[ax] < run.a]
        hi = [q for q in row if q[ax] > run.b]
        to_lo, to_hi = 0 < len(lo) <= 3, 0 < len(hi) <= 3
        posts.update((lo if to_lo else []) + (hi if to_hi else []))
        sx, sz = STEP[face]
        ends = [q[ax] for q, k in zip(cells, kinds) if k == 'c']
        first = min(row[0][ax] + 1, ends[0]) if to_lo else ends[0]
        last = max(row[-1][ax] - 1, ends[-1]) if to_hi else ends[-1]
        mine = [(q[0] + sx, q[1] + sz) for q in row if first <= q[ax] <= last]
        for q in mine:
            strip[q] = face
        left = LEFT[BACK[face]]          # seen from the room, facing the wall: its left
        low = iter(run.strip_holding)
        for q, k in zip(cells, kinds):  # a frame in the strip under each pair's left chest
            nxt = (q[0] + STEP[left][0], q[1] + STEP[left][1])
            if k == 'c' and chests.get(nxt, (None,))[0] != face:
                frames[(q[0] + sx, q[1] + sz)] = (BACK[face], next(low, None))
        lit = [q for q, k in zip(cells, kinds) if k == 'p' and (q[0] + sx, q[1] + sz) in mine]
        if lit:
            q = lit[-1]
            steps[(q[0] + sx, q[1] + sz)] = face
    for q in list(strip):
        if q in chests or q in posts:
            del strip[q]
    return chests, posts, strip, frames, steps


def build_vault(world, w, d, v, runs=(), spines=(), stair=None, sortings=(), lanterns=(), under=(), under_block=None):
    """Dig the vault and build it into `world`, in the site's frame (y 0 the
    ground): `under` are the (x, z) of the buildings' rooms over it, where
    the row over the ceiling is `under_block`."""
    B = -v.deep
    put = world.put
    for x in range(w):
        for z in range(d):
            for y in range(B - 3, CEILING + 1):
                world.remove(x, y, z)
    for x in range(w):                                    # the ring
        for z in range(d):
            if x not in (0, w - 1) and z not in (0, d - 1):
                continue
            corner = x in (0, w - 1) and z in (0, d - 1)
            for y in range(B - 3, CEILING + 1):
                blk = v.walls
                if y == B:
                    blk = v.trim
                elif y == B + 2 and not corner:
                    blk = v.band
                elif y == B + 3 and not corner:
                    blk = v.trim
                put(x, y, z, blk)
    chests, posts, strip, frames, steps = lay_out(w, d, runs)
    for x in range(1, w - 1):                             # the floor and the ceiling
        for z in range(1, d - 1):
            put(x, CEILING, z, v.slab)
            if (x, z) in chests or (x, z) in posts:
                put(x, B - 3, z, v.slab)
                put(x, B - 2, z, v.floor)
            elif (x, z) in strip:
                put(x, B - 3, z, v.slab)
                put(x, B - 2, z, v.band)
            else:
                put(x, B - 2, z, v.slab)
                put(x, B - 1, z, v.floor)
    if under_block:                                       # the row over the ceiling under the rooms
        for x, z in under:
            put(x, CEILING + 1, z, under_block)
    for (x, z), (face, high, item) in chests.items():     # the chest walls
        for y in range(B - 1, B - 1 + high):
            put(x, y, z, 'chest', facing=face)
        props = {'item': item} if item else {}
        put(x, B - 1 + high, z, 'item_frame', **props, wall=BACK[face])
    for x, z in posts:
        for y in range(B - 1, B + 4):
            put(x, y, z, v.trim)
    for (x, z), (wall, item) in frames.items():
        put(x, B - 1, z, 'item_frame', wall=wall, **({'item': item} if item else {}))
    for (x, z), face in steps.items():
        put(x, B - 1, z, STAIRS_FOR.get(v.band, v.band), facing=face)
    for sp in spines:
        _spine(world, v, sp, B)
    if stair:
        _stair(world, v, stair, B, under_block or v.walls)
    from .copper_column import CopperColumn, fit
    for s in sortings:
        if isinstance(s, CopperColumn):                  # a chest column's foot, fed from behind
            try:
                fit(world, s, (B - 1, B))
            except ValueError as e:
                raise MasonError(f'sorting: {e}') from None
            continue
        put(s.x, B, s.z, 'copper_chest', facing=s.facing)
        way = {'front': s.facing, 'left': LEFT[s.facing], 'right': RIGHT[s.facing]}[s.golem]
        put(s.x + STEP[way][0], B, s.z + STEP[way][1], 'copper_golem', facing=s.facing)
        if s.fed:
            for y in range(B + 1, 1 if (s.x, s.z) in under else 0):
                put(s.x, y, s.z, 'hopper', facing='-y')
    for x, z in lanterns:
        put(x, B + 3, z, 'lantern', hanging=True)


def _spine(world, v, sp, B):
    items = {f: iter(sp.holding.get(f, ())) for f in ('-x', '+x', '-z', '+z')}
    for i, kind in enumerate(_pattern(sp.b - sp.a + 1)):
        k = sp.a + i
        core = (sp.at, k) if not sp.across else (k, sp.at)
        sides = ([((sp.at - 1, k), '-x'), ((sp.at + 1, k), '+x')] if not sp.across
                 else [((k, sp.at - 1), '-z'), ((k, sp.at + 1), '+z')])
        for y in range(B, B + sp.high):
            world.put(core[0], y, core[1], v.walls)
        world.put(core[0], B + sp.high, core[1], v.band)
        for (x, z), face in sides:
            if kind == 'c':
                for y in range(B, B + sp.high):
                    world.put(x, y, z, 'chest', facing=face)
                item = next(items[face], None)
                world.put(x, B + sp.high, z, 'item_frame', wall=BACK[face], **({'item': item} if item else {}))
            else:
                for y in range(B, B + sp.high + 1):
                    world.put(x, y, z, v.trim)


def _stair(world, v, st, B, under_block):
    """The flight in its core, its landing, door and buttons."""
    put = world.put
    s = 1 if st.b > st.a else -1
    up = ('+z' if s > 0 else '-z') if not st.across else ('+x' if s > 0 else '-x')
    side = LEFT[up] if st.door == 'left' else RIGHT[up]
    off = 1 if side in ('+x', '+z') else -1

    def at(c, k):
        return (c, k) if not st.across else (k, c)
    rise = {st.a + s * i: B + i for i in range(abs(st.b - st.a) + 1)}
    first, end, landing = st.a - 3 * s, st.b + s, st.a - s
    for k in range(first, end + s, s):                    # the core, its middle solid under the flight
        for c in (st.at - 1, st.at, st.at + 1):
            x, z = at(c, k)
            for y in range(B, CEILING):
                if c != st.at or k == end:                # its walls (and its end) in the ring's courses
                    blk = {B: v.trim, B + 2: v.band, B + 3: v.trim}.get(y, v.walls)
                else:
                    blk = v.trim if y == B and (k - landing) * s < 0 else v.walls
                if c == st.at and k in rise and y >= rise[k]:
                    break
                put(x, y, z, blk)
            if c == st.at and k in rise and rise[k] > CEILING:
                put(x, CEILING, z, v.walls)
    x, z = at(st.at, landing)                             # the landing
    for y in range(B, B + 3):
        world.remove(x, y, z)
    put(x, B + 2, z, 'polished_blackstone_button', facing=BACK[up])
    put(x, B + 3, z, 'lantern', hanging=True)
    for k, y in rise.items():                             # the treads, and the headroom over them
        x, z = at(st.at, k)
        top = y >= CEILING + 2
        put(x, y, z, STAIRS_FOR.get(under_block, under_block) if top else STAIRS_FOR.get(v.band, v.band), facing=up)
        st.cells.append((x, y, z))
        for h in range(y + 1, min(y + 4, 1)):
            world.remove(x, h, z)
    dx, dz = at(st.at + off, landing)                     # the door, a button either side
    put(dx, B, dz, 'iron_door', facing=BACK[side], half='lower', hinge='left')
    put(dx, B + 1, dz, 'iron_door', facing=BACK[side], half='upper', hinge='left')
    bx, bz = at(st.at + 2 * off, landing)
    put(bx, B + 2, bz, 'polished_blackstone_button', facing=BACK[side])


def build(b, words):
    """Build the site's vault from its words ({word: value}) into the Build `b`."""
    v = words.get('vault')
    if not v:
        if words:
            raise MasonError(f"{b.name}: '{next(iter(words))}:' stands in a storage vault: add one, like '{VAULT}'")
        return
    box = None if b.__dict__.get('site_only') else getattr(b, 'box', None)
    under = set()
    under_block = None
    for o in [b, *b.__dict__.get('others', {}).values()]:
        k = None if o.__dict__.get('site_only') else getattr(o, 'box', None)
        if k is not None:
            under |= {(x, z) for x in range(k.x0 + 1, k.x1) for z in range(k.z0 + 1, k.z1)}
            under_block = under_block or (k.walls if k.walls in PALETTE else None)
    st = words.get('vault stair')
    if st and abs(st.b - st.a) != v.deep:
        raise MasonError(f"{b.name}: the vault stair climbs a row a block, so from the walk {v.deep} under the "
                         f"ground its top step is {v.deep} blocks from its first: '{st.a} to "
                         f"{st.a + v.deep if st.b > st.a else st.a - v.deep}'")
    b.vault = v
    build_vault(b.world, b.site.width, b.site.depth, v, words.get('chest wall', []), words.get('chest spine', []),
                words.get('vault stair'), words.get('sorting', []), words.get('vault lanterns', []),
                under if box is not None else set(), under_block)
