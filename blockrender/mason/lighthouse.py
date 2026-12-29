"""The word `lighthouse:`: a round stone lighthouse with a newel stair up
through its rooms into a glass lantern, a building of its own kind, with
its `keeper's cottage:` against one flat.

    lighthouse: base rows 3 7 7 9 9 9 7 7 3, rooms rows 3 5 5 5 3, skirt rows 3 7 9 9 11 11 11 9 9 7 3,
                shaft rows 3 5 7 7 7 5 3, lantern rows 3 5 7 7 7 5 3,
                cap rows 3 5 7 7 7 5 3 then 3 5 5 5 3 then 3 3 3,
                3 storeys of 5 rows, shaft 14 tall, plinth 2 tall, lantern 4 tall,
                deepslate bricks band at row 9, polished diorite bands at rows 14 and 22,
                door at the back, watch windows 1 wide 2 tall on storey 3, slits 2 tall,
                polished andesite treads, polished andesite slab landings, deepslate bricks newel,
                stair from the front left corner, 2 sea lanterns on polished diorite,
                deepslate bricks sill, deepslate brick wall finial, path 2 wide to the back
    keeper's cottage: 7 long, 5 deep, on the right flat, 3 stone rows, door in the back at 3,
                      windows at 2 and 5, chimney in the far gable

Every footprint is a round plan given by its rows (top row to bottom row,
each odd, the same both ways: a Minecraft circle), centred on the middle of
the `at:` square (the base's). The base (`rows 3 7 7 9 ...`) holds the
rooms (`rooms rows 3 5 5 5 3`) round a 3 x 3 well in its middle: the stair
winds round a newel up the well. `3 storeys of 5 rows`: rooms walked on at
rows 0, 5 and 10, each a floor round the well (the first the whole
inside); the walls are solid from the outline in to the rooms, the
`plinth` of the walls line's foot. Over the base the `shaft` steps in (a
ledge of the walls' stairs on the base's top row of it), `14 tall` up to a
sill (`deepslate bricks sill`), its inside the well; on it the `lantern`, `4
tall` of the theme's glass round its outline, a floor inside, its lamp (`2
sea lanterns on polished diorite`, the pedestal on the newel, a chain up to
the cap); the `cap`'s rows, one row each, stairs round each edge rising to
the middle, and the `finial` on top. The skirt is a ring of the foot's
stairs round the base's foot, facing in. Bands are rows of a block round
the walls.

The newel stair (`polished andesite treads`, top-half `slab landings` on
the well's corners, `from the front left corner`) climbs a row each tread
anticlockwise from the first floor to the lantern floor, three rows clear
over every step; a `slit 2 tall` of glass on the flat behind each tread at
the climber's height, through the whole wall, where it cuts no band, no
ledge, no window and no roof. `door at the back`: the theme's door in the
outer cell of the back flat, a passage through the wall behind it, a head
of chiseled stone bricks; `watch windows 1 wide 2 tall on storey 3` glaze
the four flats. `path 2 wide to the back` lays dirt path from the door to
the site's back edge, a branch to the cottage's door, and a lantern post
by the door.

The keeper's cottage (`7 long, 5 deep, on the right flat`) stands against
that flat, its walls `3 stone rows` (the foot's block, then the walls')
under a gable of the theme's roof along its length, an overhang of a block
at its far end; a door to the land (`door in the back at 3`, counted from
its near end) and an inner door through the tower's wall; panes `at 2 and
5`; a chimney stack in the far gable to two rows over the ridge, capped
with a slab of the walls' stairs' block. Things stand in the tower and the
cottage by `furniture:` lines, counted from the inside of the tower's
rooms' front-left corner (`on storey 2`, `on storey 3` upstairs).
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases

EXAMPLE = 'lighthouse: base rows 3 7 7 9 9 9 7 7 3, rooms rows 3 5 5 5 3, shaft rows 3 5 7 7 7 5 3'
LIGHTHOUSE_WORDS = ('theme', 'site', 'headland', 'at', 'lighthouse', "keeper's cottage", 'walls', 'windows',
                    'door', 'roof', 'furniture')
FACE = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
WAY = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
LOOP = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]   # the well, anticlockwise from above
CORNER = {'front left': (-1, -1), 'front right': (1, -1), 'back left': (-1, 1), 'back right': (1, 1)}
N4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]


@dataclass
class Tower:
    base: tuple = ()
    rooms: tuple = ()
    skirt: tuple = ()
    shaft: tuple = ()
    lantern: tuple = ()
    cap: tuple = ()           # (rows, rows, ...)
    storeys: int = 0
    rise: int = 0
    shaft_rows: int = 0
    plinth: int = 2
    lantern_rows: int = 0
    bands: list = field(default_factory=list)    # [(row, block)]
    door: str = '+z'
    watch: tuple = ()         # (wide, tall, storey index)
    slit: int = 0
    tread: str = 'polished_andesite_stairs'
    landing: str = 'polished_andesite_slab'
    newel: str = 'deepslate_bricks'
    start: tuple = (-1, -1)
    lamps: int = 0
    lamp: str = 'sea_lantern'
    pedestal: str = 'polished_diorite'
    finial: str = 'deepslate_brick_wall'
    sill: str = 'deepslate_bricks'
    path: int = 0
    store_floor: str = 'smooth_stone'
    room_floor: str = 'spruce_planks'
    lantern_floor: str = 'polished_deepslate'
    cells: dict = field(default_factory=dict)


@dataclass
class Cottage:
    long: int = 0
    deep: int = 0
    side: str = '+x'
    stone: int = 3
    door: int = 0
    windows: tuple = ()
    chimney: bool = False
    floor: str = 'spruce_planks'


def _rows(s):
    return tuple(int(k) for k in s.split())


def read_lighthouse(src, n, value):
    t = Tower()
    b = lambda s: _block(src, n, s)                      # noqa: E731
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        if g := re.fullmatch(r'(base|rooms|skirt|shaft|lantern) rows ([\d ]+)', p):
            setattr(t, g[1], _rows(g[2]))
        elif g := re.fullmatch(r'cap rows ([\d ]+(?: then [\d ]+)*)', p):
            t.cap = tuple(_rows(r) for r in g[1].split(' then '))
        elif g := re.fullmatch(r'(\d+) storeys of (\d+) rows', p):
            t.storeys, t.rise = int(g[1]), int(g[2])
        elif g := re.fullmatch(r'shaft (\d+) tall', p):
            t.shaft_rows = int(g[1])
        elif g := re.fullmatch(r'plinth (\d+) tall', p):
            t.plinth = int(g[1])
        elif g := re.fullmatch(r'lantern (\d+) tall', p):
            t.lantern_rows = int(g[1])
        elif g := re.fullmatch(r'(.+?) bands? at rows? ([\d and]+)', p):
            t.bands += [(int(k), b(g[1])) for k in re.findall(r'\d+', g[2])]
        elif g := re.fullmatch(r'door at the (front|back|left|right)', p):
            t.door = WAY[g[1]]
        elif g := re.fullmatch(r'watch windows (\d+) wide (\d+) tall on storey (\d+)', p):
            t.watch = (int(g[1]), int(g[2]), int(g[3]) - 1)
        elif g := re.fullmatch(r'slits (\d+) tall', p):
            t.slit = int(g[1])
        elif g := re.fullmatch(r'(.+?) slab landings', p):
            t.landing = b(g[1]) + ('' if b(g[1]).endswith('_slab') else '_slab')
            t.landing = t.landing if t.landing in PALETTE else b(g[1])
        elif g := re.fullmatch(r'(.+?) treads', p):
            t.tread = STAIRS_FOR.get(b(g[1]), b(g[1]) + '_stairs')
        elif g := re.fullmatch(r'(.+?) newel', p):
            t.newel = b(g[1])
        elif g := re.fullmatch(r'stair from the (front left|front right|back left|back right) corner', p):
            t.start = CORNER[g[1]]
        elif g := re.fullmatch(r'(\d+) (.+?)s on (.+)', p):
            t.lamps, t.lamp, t.pedestal = int(g[1]), b(g[2]), b(g[3])
        elif g := re.fullmatch(r'(.+?) sill', p):
            t.sill = b(g[1])
        elif g := re.fullmatch(r'(.+?) finial', p):
            t.finial = b(g[1])
        elif g := re.fullmatch(r'path (\d+) wide to the back', p):
            t.path = int(g[1])
        elif g := re.fullmatch(r'(.+?) (store|room|lantern) floors?', p):
            setattr(t, g[2] + '_floor', b(g[1]))
        else:
            _err(src, n, f"'{p}' is not part of a lighthouse: write it like '{EXAMPLE}'")
    for name in ('base', 'rooms', 'shaft', 'lantern', 'cap'):
        if not getattr(t, name):
            _err(src, n, f"say the lighthouse's {name} rows, like '{EXAMPLE}'")
    if not (t.storeys and t.rise and t.shaft_rows and t.lantern_rows):
        _err(src, n, "say its storeys, its shaft and its lantern, like '3 storeys of 5 rows, shaft 14 tall, lantern 4 tall'")
    for name in ('base', 'rooms', 'skirt', 'shaft', 'lantern'):
        rows = getattr(t, name)
        if rows and (len(rows) % 2 == 0 or any(r % 2 == 0 for r in rows)):
            _err(src, n, f"a round plan's rows are odd in number and each odd: the {name}'s are {' '.join(map(str, rows))}")
    return t


def read_cottage(src, n, value):
    c = Cottage()
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        if g := re.fullmatch(r'(\d+) long', p):
            c.long = int(g[1])
        elif g := re.fullmatch(r'(\d+) deep', p):
            c.deep = int(g[1])
        elif g := re.fullmatch(r'on the (left|right) flat', p):
            c.side = WAY[g[1]]
        elif g := re.fullmatch(r'(\d+) stone rows', p):
            c.stone = int(g[1])
        elif g := re.fullmatch(r'door in the back at (\d+)', p):
            c.door = int(g[1])
        elif g := re.fullmatch(r'windows at ([\d and]+)', p):
            c.windows = tuple(int(k) for k in re.findall(r'\d+', g[1]))
        elif p == 'chimney in the far gable':
            c.chimney = True
        elif g := re.fullmatch(r'(.+?) floor', p):
            c.floor = _block(src, n, g[1])
        else:
            _err(src, n, f"'{p}' is not part of a keeper's cottage: write it like \"keeper's cottage: 7 long, 5 deep, on "
                         f"the right flat, 3 stone rows, door in the back at 3\"")
    if not (c.long and c.deep) or c.deep % 2 == 0:
        _err(src, n, "say how long the cottage is and how deep (an odd number, its ridge in the middle), "
                     "like '7 long, 5 deep, on the right flat'")
    if c.side != '+x':
        _err(src, n, "the cottage stands on the right flat so far")
    return c


# ------------------------------------------------------------------ plans
def circle(rows, cx, cz):
    h = len(rows) // 2
    return {(cx - w // 2 + i, cz - h + r) for r, w in enumerate(rows) for i in range(w)}


def ring(cells, n=N4):
    s = set(cells)
    return {(x, z) for x, z in s if any((x + dx, z + dz) not in s for dx, dz in n)}


N8 = N4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def _stairs(block):
    s = STAIRS_FOR.get(block, block.removesuffix('s') + '_stairs')
    return s if s in PALETTE else block


def _slab(block):
    s = block.removesuffix('s') + '_slab'
    return s if s in PALETTE else block + '_slab'


def build_lighthouse(w, box, t, k, walls, foot, roof, door_block, glass):
    """Lay the lighthouse (and its cottage) round the middle of its box,
    on the walking level (row 0)."""
    TX, TZ = box.x0 + len(t.base) // 2, box.z0 + len(t.base) // 2
    base, base_in = circle(t.base, TX, TZ), circle(t.rooms, TX, TZ)
    shaft = circle(t.shaft, TX, TZ)
    well = {(TX + dx, TZ + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    lantern = circle(t.lantern, TX, TZ)
    lantern_ring = ring(lantern, N8)
    lantern_in = lantern - lantern_ring
    skirt = circle(t.skirt, TX, TZ) - base if t.skirt else set()
    base_wall, shaft_wall = base - base_in, shaft - well
    base_w, shaft_w = len(t.base), len(t.shaft)
    floors = [t.rise * i for i in range(t.storeys)]
    setback = t.rise * t.storeys
    sill = setback + t.shaft_rows
    f_lantern = sill + 1
    roof_y = f_lantern + t.lantern_rows
    bands = dict(t.bands)
    trim_stairs = _stairs(walls)
    foot_stairs = _stairs(foot)
    roof_stairs = _stairs(roof)

    def to_centre(x, z):
        dx, dz = TX - x, TZ - z
        if abs(dx) >= abs(dz):
            return '+x' if dx > 0 else '-x'
        return '+z' if dz > 0 else '-z'

    def wall_at(y):
        return (base_wall, base_in, base_w // 2) if y < setback else (shaft_wall, well, shaft_w // 2)

    def face_cell(side, y, along=0):
        h = wall_at(y)[2]
        dx, dz = FACE[side]
        return (TX + dx * h, TZ + along) if dx else (TX + along, TZ + dz * h)

    def through(side, y, along=0):
        wall = wall_at(y)[0]
        dx, dz = FACE[side]
        x, z = face_cell(side, y, along)
        out = []
        while (x, z) in wall:
            out.append((x, z))
            x, z = x - dx, z - dz
        return out

    def glaze(cells, y):
        w.put(cells[0][0], y, cells[0][1], glass)
        for x, z in cells[1:]:
            w.remove(x, y, z)

    # the helix: treads and corner landings from the first floor to the lantern floor
    i = LOOP.index(t.start)
    level, hx = 0, []
    while level < f_lantern:
        i = (i + 1) % 8
        dx, dz = LOOP[i]
        if dx and dz:
            hx.append((TX + dx, level - 1, TZ + dz, 'landing', None))
        else:
            nx, nz = LOOP[(i + 1) % 8]
            f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - dx, nz - dz)]
            hx.append((TX + dx, level, TZ + dz, 'tread', f))
            level += 1
    i = (i + 1) % 8
    dx, dz = LOOP[i]
    hx.append((TX + dx, level - 1, TZ + dz, 'landing', None))
    keep = {(x, y + d, z) for x, y, z, _, _ in hx for d in range(1, 4)}

    # cottage footprint (the skirt and the slits keep off it)
    cz0, cz1 = TZ - k.deep // 2, TZ + k.deep // 2
    cx0 = TX + base_w // 2
    cx1 = cx0 + k.long - 1

    # ---- shell
    for y in range(0, setback):
        blk = foot if y < t.plinth else bands.get(y, walls)
        for x, z in base_wall:
            w.put(x, y, z, blk)
    gx, gz = face_cell(t.door, 0)
    for x, z in skirt:
        if x == gx and z > gz or (cx0 <= x <= cx1 and cz0 <= z <= cz1):
            continue
        w.put(x, 0, z, foot_stairs, facing=to_centre(x, z))
    for x, z in base - shaft:
        w.put(x, setback, z, trim_stairs, facing=to_centre(x, z))
    for y in range(setback, sill + 1):
        blk = t.sill if y == sill else bands.get(y, walls)
        for x, z in shaft_wall:
            w.put(x, y, z, blk)
    # ---- floors
    for x, z in base_in:
        w.put(x, -1, z, t.store_floor)
    for f in floors[1:]:
        for x, z in base_in - well:
            w.put(x, f - 1, z, t.room_floor)
    for x, z in lantern_in:
        if (x, z) != (TX, TZ):
            w.put(x, sill, z, t.lantern_floor)
    # ---- newel stair
    for y in range(0, sill + 1):
        w.put(TX, y, TZ, t.newel)
    for x, y, z, kind, f in hx:
        if kind == 'tread':
            w.put(x, y, z, t.tread, facing=f, half='bottom')
        else:
            w.put(x, y, z, t.landing, half='top')
    for q in keep:
        w.remove(*q)
    # ---- lantern and cap
    for x, z in lantern_ring:
        for y in range(f_lantern, roof_y):
            w.put(x, y, z, glass)
    w.put(TX, f_lantern, TZ, t.pedestal)
    for j in range(t.lamps):
        w.put(TX, f_lantern + 1 + j, TZ, t.lamp)
    for y in range(f_lantern + 1 + t.lamps, roof_y):
        w.put(TX, y, TZ, 'chain')
    y = roof_y
    for rows in t.cap:
        cells = circle(rows, TX, TZ)
        wd = len(rows)
        edge = ring(cells) if wd > 1 else set()
        for x, z in cells:
            if (x, z) in edge and wd > 3 or (wd == 3 and (x, z) != (TX, TZ)):
                w.put(x, y, z, roof_stairs, facing=to_centre(x, z))
            else:
                w.put(x, y, z, roof)
        y += 1
    w.put(TX, y, TZ, t.finial)
    # ---- the door, the watch windows, the slits
    door = through(t.door, 0)
    gx, gz = door[0]
    for x, z in door:
        w.put(x, -1, z, t.store_floor)
    w.door(gx, 0, gz, door_block, facing=t.door, hinge='left')
    for x, z in door[1:]:
        for yy in (0, 1):
            w.remove(x, yy, z)
    w.put(gx, 2, gz, 'chiseled_stone_bricks')
    ww, wh, ws = t.watch or (0, 0, 0)
    fw = floors[ws] if t.watch else 0
    if t.watch:
        for side in FACE:
            for a in range(-(ww // 2), ww // 2 + 1):
                cells = through(side, fw, a)
                for yy in range(fw + 1, fw + 1 + wh):
                    glaze(cells, yy)
    ridge = k.stone + (cz1 - cz0) // 2 + 1
    if t.slit:
        side_of = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
        no_rows = set(bands) | {setback} | set(range(0, t.plinth)) | set(range(fw + 1, fw + 1 + wh))
        for x, y, z, kind, _ in hx:
            if kind != 'tread':
                continue
            side = side_of[(x - TX, z - TZ)]
            rows = range(y + 1, y + 1 + t.slit)
            if any(r in no_rows or r >= sill for r in rows):
                continue
            if wall_at(rows[0])[2] != wall_at(rows[-1])[2]:
                continue
            depth = through(side, rows[0])
            ok = True
            for r in rows:
                for fx, fz in depth:
                    blk = w.get(fx, r, fz)
                    if blk is None or blk.name.endswith('_door'):
                        ok = False
                fx, fz = depth[0]
                ddx, ddz = FACE[side]
                if w.get(fx + ddx, r, fz + ddz) is not None \
                        or cx0 <= fx + ddx <= cx1 + 1 and cz0 - 1 <= fz + ddz <= cz1 + 1 and r < ridge + 1:
                    ok = False
            if ok:
                for r in rows:
                    glaze(depth, r)
    # ---- the keeper's cottage
    zm = TZ

    def free(x, y, z, blk, **pr):
        if (x, z) in base and y < setback:
            return
        w.put(x, y, z, blk, **pr)

    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            free(x, -1, z, k.floor)
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if x in (cx0, cx1) or z in (cz0, cz1):
                for r in range(k.stone):
                    free(x, r, z, foot if r == 0 else walls)
    rows = [(z, ridge - abs(z - zm), '+z' if z < zm else '-z' if z > zm else None) for z in range(cz0 - 1, cz1 + 2)]
    for z, yy, f in rows:
        for x in range(cx0, cx1 + 2):
            free(x, yy, z, roof) if f is None else free(x, yy, z, roof_stairs, facing=f)
    for x in (cx0, cx1):
        for z, yy, _ in rows:
            if cz0 <= z <= cz1:
                for y2 in range(k.stone, yy):
                    free(x, y2, z, walls)
    if k.chimney:
        for y2 in range(0, ridge + 2):
            w.put(cx1, y2, zm, walls if y2 > 0 else foot)
        w.put(cx1, ridge + 2, zm, _slab(walls))
    dx_ = cx0 + k.door
    w.door(dx_, 0, cz1, door_block, facing='+z', hinge='left')
    w.put(dx_, 2, cz1, 'chiseled_stone_bricks')
    w.put(cx0, -1, zm, k.floor)
    w.door(cx0, 0, zm, door_block, facing='+x', hinge='left')
    for x, z in through('+x', 0)[1:]:
        w.put(x, -1, z, t.store_floor)
        for yy in (0, 1):
            w.remove(x, yy, z)
    for a in k.windows:
        for z in (cz0, cz1):
            if not (z == cz1 and cx0 + a == dx_):
                w.put(cx0 + a, 1, z, glass, axis='x')
    w.fill(dx_ + 2, 0, cz1 + 1, dx_ + 2, 1, cz1 + 1, 'spruce_fence')
    w.put(dx_ + 2, 2, cz1 + 1, 'lantern')
    t.cells = dict(centre=(TX, TZ), helix=hx, floors=floors, rooms=(TX - 2, TZ - 2), cottage=(cx0, cx1, cz0, cz1),
                   door=(gx, gz), cottage_door=dx_, sill=sill, roof=roof_y, top=y)


def lay_path(w, t, k, depth):
    """The dirt path from the site's back edge to the tower door, its branch
    to the cottage door, a lantern post by the tower door."""
    if not t.path:
        return
    TX, TZ = t.cells['centre']
    gx, gz = t.cells['door']
    dx_ = t.cells['cottage_door']
    _, _, _, cz1 = t.cells['cottage']
    xs = range(TX, TX + t.path)
    cells = {(x, z) for x in xs for z in range(gz + 1, depth)}
    cells |= {(x, z) for x in range(xs[-1] + 1, dx_ + 2) for z in (gz + 1, gz + 2)}
    cells |= {(x, z) for z in range(cz1 + 1, gz + 1) for x in (dx_ - 1, dx_, dx_ + 1)}
    for x, z in cells:
        g = w.get(x, -1, z)
        if g is not None and g.name == 'grass_block' and w.get(x, 0, z) is None:
            w.put(x, -1, z, 'dirt_path')
    w.fill(TX - 1, 0, gz + 1, TX - 1, 1, gz + 1, 'spruce_fence')
    w.put(TX - 1, 2, gz + 1, 'lantern')


def furnish(w, t, things, fail):
    from .furniture import thing_cells
    x0, z0 = t.cells['rooms']
    for key, th in things:
        y0 = t.cells['floors'][th.storey]
        x, z = x0 + th.left, z0 + th.front
        if th.what == 'lantern' and not th.standing:
            y = y0
            while w.get(x, y + 1, z) is None and y < y0 + 40:
                y += 1
            w.put(x, y, z, 'lantern', hanging=True)
            th.cells.append((x, y, z))
            continue
        for (px, py, pz), v in sorted(thing_cells(w, th, x, y0, z, key, fail).items()):
            if v is not None:
                w.put(px, py, pz, v[0], **v[1])
                th.cells.append((px, py, pz))
