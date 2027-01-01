"""The word `portal hall:`: a stone hall with a taller portal bay behind it,
a Nether portal on a dais in the bay and a storage vault under the
whole site, a building of its own kind. Its lines:

    portal hall: 9 wide, 6 deep, walls 7 tall, plinth 2 rows,
                 polished diorite quoins every 2 rows, polished diorite band, overhang 1,
                 windows 2 tall from row 2 under chiseled stone bricks heads,
                 front windows at 1 and 7, side windows at 2 and 3, gable windows from row 7,
                 door hood at row 3, polished diorite door surround, torches beside the door,
                 dark oak beams at 2 and 6 with lanterns 3 in, stone brick wall rail
    portal bay: 7 wide, 5 deep, walls 10 tall, polished blackstone bricks band,
                lancets 4 tall from row 2 at 2, purple stained glass pane rose windows at row 12,
                arch 5 tall on deepslate brick springers,
                side buttresses 7 and 4 tall at 3, back buttresses 6 tall at 1 and 5
    portal: 3 wide, 4 tall, crying obsidian corners, polished blackstone bricks dais,
            gilded blackstone key, soul lanterns on the dais corners, lantern on a chain at row 9
    storage vault: 6 deep, deepslate bricks, deepslate tiles foot, polished deepslate floor,
                stone bricks slab, stair at 3 9 climbing to the front, headroom 3,
                wall beside the stair 3 thick, pillars at 6 2 and 10 2, polished diorite pillar caps
    apron: cobblestone, stone bricks ends, polished andesite path 3 wide on to the lane,
           spruce fence lantern posts 2 tall
    display: at 7 5, row of netherrack then blackstone then magma block then nether bricks,
             row of nether wart on soul sand, ...

The hall stands where `at:` puts it (`at: 3 from left, 3 from front`), its
door in the middle of its front wall; rows count from the ground (row 0
the main floor's walking row, its floor in the ground's row). Its walls
(`walls 7 tall`: rows 0 to 6) are the `walls:` line's block on its foot
(`plinth 2 rows`), with quoins on the corners (`every 2 rows`: two rows
on, two off, above the plinth) and a band on the top row. Its roof is a
45-degree gable along x (eaves front and back, `overhang 1`) of the
theme's roof, the side gables filled, a window in each. Windows (`2 tall
from row 2`) have a head block over them; front windows are counted from
the hall's left corner, side windows from its front corner. The door has
jambs and a head of the door surround round a key of the heads' block, a
small gabled hood of the roof (`door hood at row 3`) on two corbels of the
surround's stairs, and `torches beside the door` two blocks either side.
`dark oak beams at 2 and 6` tie the hall front to back on its top row,
counted from its left corner, `with lanterns 3 in`: a lantern under each,
3 from the front wall.

The portal bay (`7 wide, 5 deep`, its front wall the hall's back wall)
stands centred behind the hall, `walls 10 tall` under a 45-degree gable
along z crossing the hall's ridge, its band on its top row and across its
front gable. `lancets 4 tall from row 2 at 2` cuts a lancet in each side
wall, 2 from the bay's front; a rose (a plus of panes) is set in each
gable, centred `at row 12`. `arch 5 tall` opens the hall into the bay, a
ring of the door surround round it, a key of the heads' block, springers
in its top corners. `side buttresses 7 and 4 tall at 3` stands a two-step
buttress out of each side wall, 3 from the bay's front; `back buttresses 6
tall at 1 and 5` one-step buttresses on its back wall, counted from its
left corner; each of the walls' block on the foot's, capped with the
band's stairs.

The portal (`3 wide, 4 tall` inside an obsidian frame, `crying obsidian
corners`) stands against the bay's back wall on a dais of its block over
the floor of the bay, a row of its stairs in the arch up onto it; a
pointed arch of the dais's block round the frame, `gilded blackstone key`
at its point; `soul lanterns on the dais corners` on posts of the dais's
block; `lantern on a chain at row 9` hangs one in the bay's front, its
chain up to the ridge.

The storage vault (`6 deep`: its walk 6 rows down) is the site's cellar: a
ring of its walls (`deepslate bricks`, `deepslate tiles foot` on its walk
row) on the site's edge, a floor 2 thick (`polished deepslate floor` on a
`stone bricks slab`, the slab its ceiling too), the ground's row the main
floor's. `stair at 3 9 climbing to the front` climbs from the walk at that
place (counted from the inside of the storage vault's walls) to the hall's
floor in a straight flight of the pillar caps' stairs, filled under with
its walls' block, `headroom 3` clear over every tread, a wall beside its
open side (a rail of the hall's rail where it is low), the hall's floor
open over it with a rail round the opening; `wall beside the stair 3
thick` fills the strip on its other side under the hall's left wall.
`pillars at 6 2 and 10 2` stands pillars of its walls on its foot's block
up to its ceiling, `polished diorite pillar caps` on top.

`apron: cobblestone` lays a strip of that block along the hall's front,
a block out, from a block past its left corner to a block past its right
(`stone bricks ends`), a `path 3 wide` to the door across it `on to the
lane`, and `lantern posts` on its ends.

`display:` sets a block island on the storage vault's walk, `at 7 5`
(counted from the inside of its walls): each `row of` a row of blocks
left to right, from the front; `nether wart on soul sand` plants the row
in soul sand set in the floor.

Things stand in the hall (counted from the inside of its front-left
corner) or `in the cellar` (from the inside of the storage vault's walls) by
`furniture:` lines.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases

HALL = 'portal hall: 9 wide, 6 deep, walls 7 tall, plinth 2 rows'
BAY = 'portal bay: 7 wide, 5 deep, walls 10 tall'
PORTAL = 'portal: 3 wide, 4 tall, crying obsidian corners, polished blackstone bricks dais'
UNDER = 'storage vault: 6 deep, stair at 3 9 climbing to the front'
APRON = 'apron: cobblestone, stone bricks ends, polished andesite path 3 wide on to the lane'
DISPLAY = 'display: at 7 5, row of netherrack then blackstone'
PORTAL_WORDS = ('theme', 'site', 'yard', 'at', 'portal hall', 'walls', 'floor', 'windows', 'door', 'roof',
                'portal bay', 'portal', 'storage vault', 'apron', 'display', 'furniture')
WAY = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
STEP = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}
UPRIGHT = ('polished_basalt', 'basalt', 'bone_block', 'quartz_pillar')


@dataclass
class Hall:
    wide: int = 0
    deep: int = 0
    tall: int = 0             # wall rows from 0
    plinth: int = 2
    quoin: str = 'polished_diorite'
    quoin_rows: int = 2
    band: str = 'polished_diorite'
    overhang: int = 1
    win_tall: int = 2
    win_up: int = 2
    head: str = 'chiseled_stone_bricks'
    front_windows: tuple = ()
    side_windows: tuple = ()
    gable_up: int = 0
    hood: int = 0
    surround: str = 'polished_diorite'
    torches: bool = False
    beam: str = 'dark_oak_log'
    beams: tuple = ()
    beam_lanterns: int = 0
    rail: str = 'stone_brick_wall'


@dataclass
class Bay:
    wide: int = 0
    deep: int = 0
    tall: int = 0
    band: str = 'polished_blackstone_bricks'
    lancet_tall: int = 0
    lancet_up: int = 0
    lancet_at: int = 0
    rose: str = 'purple_stained_glass_pane'
    rose_row: int = 0
    arch: int = 0
    springer: str = 'deepslate_brick_stairs'
    side_buttresses: tuple = ()
    side_at: int = 0
    back_tall: int = 0
    back_at: tuple = ()


@dataclass
class Portal:
    wide: int = 0
    tall: int = 0
    corners: str = 'obsidian'
    dais: str = 'polished_blackstone_bricks'
    key: str = 'gilded_blackstone'
    soul_lanterns: bool = False
    chain_row: int = 0


@dataclass
class Undercroft:
    deep: int = 0
    walls: str = 'deepslate_bricks'
    foot: str = 'deepslate_tiles'
    floor: str = 'polished_deepslate'
    slab: str = 'stone_bricks'
    stair: tuple = ()         # (left, front) of the foot tread, inside the walls
    climbing: str = '-z'
    headroom: int = 3
    beside: int = 0           # the wall on the stair's other side, thick
    pillars: tuple = ()
    cap: str = 'polished_diorite'


@dataclass
class Apron:
    block: str = 'cobblestone'
    ends: str = 'stone_bricks'
    path: str = 'polished_andesite'
    path_wide: int = 3
    to_lane: bool = False
    post: str = 'spruce_fence'
    post_tall: int = 0


@dataclass
class Display:
    at: tuple = ()
    rows: list = field(default_factory=list)   # [[blocks] or ('wart', soil, plant)]


def _ns(s):
    return tuple(int(k) for k in re.findall(r'\d+', s))


def _pairs(s):
    k = _ns(s)
    return tuple(zip(k[::2], k[1::2]))


def _read(src, n, value, obj, table, example, what):
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        for pat, do in table:
            if g := re.fullmatch(pat, p):
                do(obj, g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {what}: write it like '{example}'")
    return obj


def _set(**kw):
    """A table entry's action: set each field from a group (int for a number, a block for words)."""
    def do(o, g):
        for k, (i, kind) in kw.items():
            v = g[i]
            setattr(o, k, int(v) if kind == 'n' else _ns(v) if kind == 'ns' else v)
    return do


def read_portal_hall(src, n, value):
    b = lambda s: _block(src, n, s)                      # noqa: E731
    h = _read(src, n, value, Hall(), [
        (r'(\d+) wide', _set(wide=(1, 'n'))),
        (r'(\d+) deep', _set(deep=(1, 'n'))),
        (r'walls (\d+) (?:tall|high)', _set(tall=(1, 'n'))),
        (r'plinth (\d+) rows?', _set(plinth=(1, 'n'))),
        (r'(.+?) quoins every (\d+) rows', lambda o, g: (setattr(o, 'quoin', b(g[1])), setattr(o, 'quoin_rows', int(g[2])))),
        (r'(.+?) band', lambda o, g: setattr(o, 'band', b(g[1]))),
        (r'overhang (\d+)', _set(overhang=(1, 'n'))),
        (r'windows (\d+) (?:tall|high) from row (\d+) under (.+?) heads', lambda o, g: (
            setattr(o, 'win_tall', int(g[1])), setattr(o, 'win_up', int(g[2])), setattr(o, 'head', b(g[3])))),
        (r'front windows at ([\d and]+)', _set(front_windows=(1, 'ns'))),
        (r'side windows at ([\d and]+)', _set(side_windows=(1, 'ns'))),
        (r'gable windows from row (\d+)', _set(gable_up=(1, 'n'))),
        (r'door hood at row (\d+)', _set(hood=(1, 'n'))),
        (r'(.+?) door surround', lambda o, g: setattr(o, 'surround', b(g[1]))),
        (r'torches beside the door', lambda o, g: setattr(o, 'torches', True)),
        (r'(.+?) beams at ([\d and]+) with lanterns (\d+) in', lambda o, g: (
            setattr(o, 'beam', _log(b(g[1]))), setattr(o, 'beams', _ns(g[2])), setattr(o, 'beam_lanterns', int(g[3])))),
        (r'(.+?) rail', lambda o, g: setattr(o, 'rail', b(g[1]))),
    ], HALL, 'a portal hall')
    if not (h.wide and h.deep and h.tall):
        _err(src, n, f"say how wide and deep the hall is and how tall its walls, like '{HALL}'")
    if h.wide % 2 == 0:
        _err(src, n, "the hall's door, bay and portal stand on its middle: make it an odd number wide")
    return h


def _log(block):
    wood = block.removesuffix('_planks')
    return wood + '_log' if wood + '_log' in PALETTE else block


def read_portal_bay(src, n, value):
    b = lambda s: _block(src, n, s)                      # noqa: E731
    y = _read(src, n, value, Bay(), [
        (r'(\d+) wide', _set(wide=(1, 'n'))),
        (r'(\d+) deep', _set(deep=(1, 'n'))),
        (r'walls (\d+) (?:tall|high)', _set(tall=(1, 'n'))),
        (r'(.+?) band', lambda o, g: setattr(o, 'band', b(g[1]))),
        (r'lancets (\d+) (?:tall|high) from row (\d+) at (\d+)', _set(lancet_tall=(1, 'n'), lancet_up=(2, 'n'),
                                                                     lancet_at=(3, 'n'))),
        (r'(.+?) rose windows at row (\d+)', lambda o, g: (setattr(o, 'rose', b(g[1])), setattr(o, 'rose_row', int(g[2])))),
        (r'arch (\d+) (?:tall|high) on (.+?) springers', lambda o, g: (
            setattr(o, 'arch', int(g[1])), setattr(o, 'springer', _stairs(b(g[2]))))),
        (r'side buttresses (\d+) and (\d+) (?:tall|high) at (\d+)', lambda o, g: (
            setattr(o, 'side_buttresses', (int(g[1]), int(g[2]))), setattr(o, 'side_at', int(g[3])))),
        (r'back buttresses (\d+) (?:tall|high) at ([\d and]+)', _set(back_tall=(1, 'n'), back_at=(2, 'ns'))),
    ], BAY, 'a portal bay')
    if not (y.wide and y.deep and y.tall and y.arch):
        _err(src, n, f"say how wide and deep the bay is, how tall its walls and its arch, like '{BAY}, arch 5 tall on "
                     f"deepslate brick springers'")
    return y


def read_portal(src, n, value):
    b = lambda s: _block(src, n, s)                      # noqa: E731
    p = _read(src, n, value, Portal(), [
        (r'(\d+) wide', _set(wide=(1, 'n'))),
        (r'(\d+) (?:tall|high)', _set(tall=(1, 'n'))),
        (r'soul lanterns on the dais corners', lambda o, g: setattr(o, 'soul_lanterns', True)),
        (r'(.+?) corners', lambda o, g: setattr(o, 'corners', b(g[1]))),
        (r'(.+?) dais', lambda o, g: setattr(o, 'dais', b(g[1]))),
        (r'(.+?) key', lambda o, g: setattr(o, 'key', b(g[1]))),
        (r'lantern on a chain at row (\d+)', _set(chain_row=(1, 'n'))),
    ], PORTAL, 'a portal')
    if p.wide < 2 or p.tall < 3:
        _err(src, n, "a Nether portal is 2 wide and 3 tall inside or more: say how big, like '3 wide, 4 tall'")
    return p


def read_storage_vault(src, n, value):
    b = lambda s: _block(src, n, s)                      # noqa: E731
    u = _read(src, n, value, Undercroft(), [
        (r'(\d+) deep', _set(deep=(1, 'n'))),
        (r'stair at (\d+) (\d+) climbing to the (front|back|left|right)', lambda o, g: (
            setattr(o, 'stair', (int(g[1]), int(g[2]))), setattr(o, 'climbing', WAY[g[3]]))),
        (r'headroom (\d+)', _set(headroom=(1, 'n'))),
        (r'wall beside the stair (\d+) thick', _set(beside=(1, 'n'))),
        (r'pillars at ([\d and]+)', lambda o, g: setattr(o, 'pillars', _pairs(g[1]))),
        (r'(.+?) pillar caps', lambda o, g: setattr(o, 'cap', b(g[1]))),
        (r'(.+?) foot', lambda o, g: setattr(o, 'foot', b(g[1]))),
        (r'(.+?) floor', lambda o, g: setattr(o, 'floor', b(g[1]))),
        (r'(.+?) slab', lambda o, g: setattr(o, 'slab', b(g[1]))),
        (r'(.+)', lambda o, g: setattr(o, 'walls', b(g[1]))),
    ], UNDER, 'a storage vault')
    if u.deep < 3 or not u.stair:
        _err(src, n, f"say how deep it is and where its stair climbs from, like '{UNDER}'")
    if u.climbing not in ('-z', '+z'):
        _err(src, n, "its stair climbs to the front or the back so far")
    return u


def read_apron(src, n, value):
    b = lambda s: _block(src, n, s)                      # noqa: E731
    return _read(src, n, value, Apron(), [
        (r'(.+?) ends', lambda o, g: setattr(o, 'ends', b(g[1]))),
        (r'(.+?) path (\d+) wide( on to the lane)?', lambda o, g: (
            setattr(o, 'path', b(g[1])), setattr(o, 'path_wide', int(g[2])), setattr(o, 'to_lane', bool(g[3])))),
        (r'(.+?) lantern posts (\d+) (?:tall|high)', lambda o, g: (
            setattr(o, 'post', b(g[1])), setattr(o, 'post_tall', int(g[2])))),
        (r'(.+)', lambda o, g: setattr(o, 'block', b(g[1]))),
    ], APRON, 'an apron')


def read_display(src, n, value):
    d = Display()
    for p in _phrases(value):
        if g := re.fullmatch(r'at (\d+) (\d+)', p):
            d.at = (int(g[1]), int(g[2]))
        elif g := re.fullmatch(r'row of (.+?) on (.+)', p):
            d.rows.append(('on', _block(src, n, g[1]), _block(src, n, g[2])))
        elif g := re.fullmatch(r'row of (.+)', p):
            d.rows.append([_block(src, n, s.removeprefix('upright ')) for s in g[1].split(' then ')])
        else:
            _err(src, n, f"'{p}' is not part of a display: write it like '{DISPLAY}'")
    if not d.at or not d.rows:
        _err(src, n, f"say where the display stands and its rows, like '{DISPLAY}'")
    return d


# ------------------------------------------------------------------ building
def _stairs(block):
    s = STAIRS_FOR.get(block, block.removesuffix('s') + '_stairs')
    return s if s in PALETTE else block


def _slab(block):
    s = block.removesuffix('s') + '_slab'
    return s if s in PALETTE else block + '_slab'


def _rim(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def build_portal_hall(w, site, box, h, y, p, u, a, d, walls, foot, floor, roof, door, glass):
    """Lay the hall, its bay, the portal, the storage vault and the apron on
    the site (its front-left corner at x, z 0), the hall at its box ->
    {name: cells} for the furniture and the pictures."""
    W, D = site.width, site.depth
    HX0, HZ0 = box.x0, box.z0
    HX1, HZ1 = HX0 + h.wide - 1, HZ0 + h.deep - 1
    MID = (HX0 + HX1) // 2
    IX0, IX1, IZ0, IZ1 = HX0 + 1, HX1 - 1, HZ0 + 1, HZ1 - 1
    top = h.tall - 1
    BX0 = HX0 + (h.wide - y.wide) // 2
    BX1, BZ0 = BX0 + y.wide - 1, HZ1
    BZ1 = BZ0 + y.deep - 1
    btop = y.tall - 1
    roof_stairs = _stairs(roof)
    ground = {(x, z): w.get(x, -1, z) for x in range(W) for z in range(D)}

    def in_bay(x, z):
        return BX0 <= x <= BX1 and BZ0 <= z <= BZ1

    # ---- the apron and its lantern posts (the yard laid the ground)
    az = HZ0 - 1
    ax0, ax1 = HX0 - 1, HX1 + 1
    half = a.path_wide // 2
    for x in range(ax0, ax1 + 1):
        on_path = abs(x - MID) <= half
        w.put(x, -1, az, a.path if on_path else a.ends if x in (ax0, ax1) else a.block)
    if a.to_lane:                                       # the path on across the grass to the lane
        pad = ground[(MID, az - 1)].name
        z = az - 1
        while z >= 0 and ground[(MID, z)].name == pad:
            for x in range(MID - half, MID + half + 1):
                w.put(x, -1, z, a.path)
            z -= 1
    if a.post_tall:
        for x in (ax0, ax1):
            w.fill(x, 0, az, x, a.post_tall - 1, az, a.post)
            w.put(x, a.post_tall, az, 'lantern')
    ground = {(x, z): w.get(x, -1, z) for x in range(W) for z in range(D)}

    # ---- the storage vault under the whole site, its stair, the walls beside it and the pillars
    B = -u.deep
    for yy in range(B - 2, 0):
        blk = foot if yy == -1 else (u.foot if yy == B else u.walls)
        for x, z in _rim(0, W - 1, 0, D - 1):
            w.put(x, yy, z, blk)
    w.fill(1, B - 2, 1, W - 2, B - 2, D - 2, u.slab)
    w.fill(1, B - 1, 1, W - 2, B - 1, D - 2, u.floor)
    w.clear(1, B, 1, W - 2, -3, D - 2)
    w.fill(1, -2, 1, W - 2, -2, D - 2, u.slab)
    sx, s0 = 1 + u.stair[0], 1 + u.stair[1]
    dz = STEP[u.climbing][1]
    step = _stairs(u.cap)
    treads = []
    for k in range(u.deep):
        yy, z = B + k, s0 + dz * k
        if k:
            w.fill(sx, B - 1, z, sx, yy - 1, z, u.walls)
        w.put(sx, yy, z, step, facing=u.climbing)
        w.clear(sx, yy + 1, z, sx, yy + u.headroom, z)
        treads.append((sx, yy, z))
    vtop = -3
    for x, yy, z in treads:                              # close the flight's open side in the storage vault
        if yy - B >= 2:
            w.fill(sx + 1, B, z, sx + 1, vtop, z, u.walls)
        elif yy - B == 1:
            w.put(sx + 1, B, z, u.walls)
            w.put(sx + 1, B + 1, z, h.rail)
    ztop = treads[-1][2]
    w.fill(sx, B, ztop + dz, sx + 1, vtop, ztop + dz, u.walls)   # the nook under the top landing
    if u.beside:
        za, zb = sorted((ztop + dz, s0))
        w.fill(1, B, za, u.beside, vtop, zb, u.walls)
        w.fill(1, B, za, u.beside, B, zb, u.foot)
    for px, pz in u.pillars:
        px, pz = px + 1, pz + 1
        w.put(px, B, pz, u.foot)
        w.fill(px, B + 1, pz, px, vtop - 1, pz, u.walls)
        w.put(px, vtop, pz, u.cap)
    for x, z in _rim(0, W - 1, 0, D - 1):                # the ring's top row goes back under the ground round the hall
        if not ((HX0 <= x <= HX1 and HZ0 <= z <= HZ1) or in_bay(x, z)):
            w.put_block(x, -1, z, ground[(x, z)])

    # ---- walls: the bay's, then the hall's (the shared wall is the hall's back wall)
    def shell(x0, x1, z0, z1, t, band):
        for x, z in _rim(x0, x1, z0, z1):
            w.fill(x, 0, z, x, t, z, walls)
            w.fill(x, 0, z, x, h.plinth - 1, z, foot)
            w.put(x, t, z, band)
        for x in (x0, x1):
            for z in (z0, z1):
                for yy in range(h.plinth, t):
                    if ((yy - h.plinth) // h.quoin_rows) % 2 == 0:
                        w.put(x, yy, z, h.quoin)
        for x, z in _rim(x0, x1, z0, z1):               # its footing on the storage vault's ceiling
            w.put(x, -1, z, foot)

    shell(BX0, BX1, BZ0, BZ1, btop, y.band)
    shell(HX0, HX1, HZ0, HZ1, top, h.band)
    AX0, AX1 = BX0 + 1, BX1 - 1
    on_stair = {(x, z) for x, yy, z in treads if yy == -1}
    cells = [(x, z) for x in range(IX0, IX1 + 1) for z in range(IZ0, IZ1 + 1)]
    cells += [(x, z) for x in range(AX0, AX1 + 1) for z in range(BZ0, BZ1)]
    for x, z in cells:
        if (x, z) not in on_stair:
            w.put(x, -1, z, floor)
    keep = {(x, yy + k, z) for x, yy, z in treads for k in range(1, u.headroom + 1)}
    for q in keep:
        w.remove(*q)
    open_z = sorted(z for x, yy, z in keep if yy == -1 and z <= IZ1)
    for z in open_z:                                     # the rail round the opening
        w.put(sx + 1, 0, z, h.rail)
    if open_z and open_z[-1] + 1 <= IZ1:
        w.put(sx, 0, open_z[-1] + 1, h.rail)
    # the arch into the bay
    w.clear(AX0, 0, BZ0, AX1, y.arch - 1, BZ0)
    xm = (AX0 + AX1) // 2
    mid = sorted({xm, AX0 + AX1 - xm})
    ring = [(AX0 - 1, yy) for yy in range(1, y.arch + 1)] + [(AX1 + 1, yy) for yy in range(1, y.arch + 1)] + \
           [(x, y.arch) for x in range(AX0, AX1 + 1)] + [(x, y.arch + 1) for x in mid]
    for x, yy in ring:
        w.put(x, yy, BZ0, h.surround)
    for x in mid:
        w.put(x, y.arch, BZ0, h.head)
    w.put(AX0, y.arch - 1, BZ0, y.springer, facing='-x', half='top')
    w.put(AX1, y.arch - 1, BZ0, y.springer, facing='+x', half='top')

    def window(x, z, y0, tall, axis):
        w.fill(x, y0, z, x, y0 + tall - 1, z, glass, axis=axis)
        w.put(x, y0 + tall, z, h.head)

    for k in h.front_windows:
        window(HX0 + k, HZ0, h.win_up, h.win_tall, 'x')
    for k in h.side_windows:
        for x in (HX0, HX1):
            window(x, HZ0 + k, h.win_up, h.win_tall, 'z')
    if y.lancet_tall:
        for x in (BX0, BX1):
            window(x, BZ0 + y.lancet_at, y.lancet_up, y.lancet_tall, 'z')
    # the door in its surround, the hood on two corbels, torches either side
    for x in (MID - 1, MID + 1):
        w.fill(x, 0, HZ0, x, 2, HZ0, h.surround)
    w.put(MID, 2, HZ0, h.head)
    if h.hood:
        for x in (MID - 1, MID + 1):
            w.put(x, h.hood - 1, HZ0 - 1, _stairs(h.surround), facing='+z', half='top')
    w.door(MID, 0, HZ0, door, facing='-z', hinge='left')
    if h.hood:
        w.put(MID - 1, h.hood, HZ0 - 1, roof_stairs, facing='+x')
        w.put(MID + 1, h.hood, HZ0 - 1, roof_stairs, facing='-x')
        w.put(MID, h.hood, HZ0 - 1, roof)
        w.put(MID, h.hood + 1, HZ0 - 1, _slab(roof), type='bottom')
    if h.torches:
        for x in (MID - 2, MID + 2):
            w.put(x, 2, HZ0 - 1, 'torch', wall='+z')
    for k in h.beams:                                    # tie beams front to back, a lantern under each
        w.fill(HX0 + k, top, IZ0, HX0 + k, top, IZ1, h.beam, axis='z')
        if h.beam_lanterns:
            w.put(HX0 + k, top - 1, HZ0 + h.beam_lanterns, 'lantern', hanging=True)
    # buttresses
    band_stairs = _stairs(y.band)

    def pier(x, z, tall, toward):
        w.put(x, 0, z, foot)
        for yy in range(1, tall - 1):
            w.put(x, yy, z, walls)
        w.put(x, tall - 1, z, band_stairs, facing=toward)

    for sgn, xw, toward in ((-1, BX0, '+x'), (1, BX1, '-x')):
        for k, t in enumerate(y.side_buttresses):
            pier(xw + sgn * (k + 1), BZ0 + y.side_at, t, toward)
    for k in y.back_at:
        pier(BX0 + k, BZ1 + 1, y.back_tall, '-z')
    # the hall's roof
    ov = h.overhang
    eave = top + 1
    ridge = eave + (HZ1 - HZ0 + 2 * ov - 1) // 2

    def hall_y(z):
        return eave + min(z - (HZ0 - ov), (HZ1 + ov) - z)

    zr = (HZ0 + HZ1) / 2
    for z in range(HZ0 - ov, HZ1 + ov + 1):
        yy = hall_y(z)
        for x in range(HX0 - ov, HX1 + ov + 1):
            if in_bay(x, z) and z >= BZ0:
                continue
            if yy == ridge:
                w.put(x, yy, z, roof)
            else:
                w.put(x, yy, z, roof_stairs, facing='+z' if z < zr else '-z')
    for x in (HX0, HX1):
        for z in range(HZ0, HZ1 + 1):
            for yy in range(top + 1, hall_y(z)):
                w.put(x, yy, z, walls)
        if h.gable_up:
            for k in h.side_windows:
                window(x, HZ0 + k, h.gable_up, h.win_tall, 'z')
    for z in (HZ0, HZ1):
        for x in range(HX0, HX1 + 1):
            if not in_bay(x, z):
                for yy in range(top + 1, hall_y(z)):
                    w.put(x, yy, z, walls)
    # the bay's roof
    beave = btop + 1

    def bay_y(x):
        return beave + min(x - (BX0 - ov), (BX1 + ov) - x)

    for x in range(BX0 - ov, BX1 + ov + 1):
        yy = bay_y(x)
        for z in range(BZ0, BZ1 + ov + 1):
            if x == MID:
                w.put(x, yy, z, roof)
            else:
                w.put(x, yy, z, roof_stairs, facing='+x' if x < MID else '-x')
    for z in (BZ0, BZ1):
        y_from = top + 1 if z == BZ0 else btop + 1
        for x in range(BX0, BX1 + 1):
            for yy in range(y_from, bay_y(x)):
                w.put(x, yy, z, walls)
        if z == BZ0:
            for x in range(BX0, BX1 + 1):
                w.put(x, btop, z, y.band)
        g = y.rose_row
        if g:
            for x, yy in ((MID, g - 1), (MID, g), (MID, g + 1), (MID - 1, g), (MID + 1, g)):
                w.put(x, yy, z, y.rose, axis='x')
    for x in (BX0, BX1):
        for z in range(BZ0, BZ1 + 1):
            for yy in range(btop + 1, bay_y(x)):
                w.put(x, yy, z, walls)

    # ---- the portal on its dais, its arch, its lanterns
    PZ = BZ1 - 1
    fw, fh = p.wide + 2, p.tall + 2
    FX0 = MID - fw // 2
    FX1 = FX0 + fw - 1
    FY1 = fh - 1
    dais_stairs = _stairs(p.dais)
    for x in range(AX0, AX1 + 1):
        for z in range(BZ0 + 1, PZ + 1):
            w.put(x, 0, z, p.dais)
        w.put(x, 0, BZ0, dais_stairs, facing='+z')
    for x in range(FX0, FX1 + 1):
        for yy in range(0, FY1 + 1):
            ex, ey = x in (FX0, FX1), yy in (0, FY1)
            if ex and ey:
                w.put(x, yy, PZ, p.corners)
            elif ex or ey:
                w.put(x, yy, PZ, 'obsidian')
            else:
                w.put(x, yy, PZ, 'nether_portal', axis='x')
    sl, sr = FX0 - 1, FX1 + 1
    for x in (sl, sr):
        for yy in range(1, FY1 + 1):
            w.put(x, yy, PZ, p.dais)
    yy = FY1 + 1
    w.put(sl, yy, PZ, dais_stairs, facing='+x')
    w.put(sr, yy, PZ, dais_stairs, facing='-x')
    for x in (FX0, FX1):
        w.put(x, yy, PZ, p.dais)
    w.put(FX0 + 1, yy, PZ, dais_stairs, facing='-x', half='top')
    w.put(FX1 - 1, yy, PZ, dais_stairs, facing='+x', half='top')
    yy += 1
    w.put(FX0, yy, PZ, dais_stairs, facing='+x')
    w.put(FX1, yy, PZ, dais_stairs, facing='-x')
    w.put(FX0 + 1, yy, PZ, p.dais)
    w.put(FX1 - 1, yy, PZ, p.dais)
    yy += 1
    w.put(FX0 + 1, yy, PZ, dais_stairs, facing='+x')
    w.put(FX1 - 1, yy, PZ, dais_stairs, facing='-x')
    w.put(MID, yy, PZ, p.key)
    if p.soul_lanterns:
        for x in (AX0, AX1):
            w.put(x, 1, BZ0 + 1, p.dais)
            w.put(x, 2, BZ0 + 1, 'soul_lantern')
    if p.chain_row:
        for k in range(p.chain_row + 1, bay_y(MID)):
            w.put(MID, k, BZ0 + 1, 'chain', axis='y')
        w.put(MID, p.chain_row, BZ0 + 1, 'lantern', hanging=True)

    return dict(treads=treads, walk=B, hall=(IX0, IX1, IZ0, IZ1), cellar=(1, W - 2, 1, D - 2),
                bay=(BX0, BX1, BZ0, BZ1), mid=MID, portal_z=PZ, ridge=ridge, bay_ridge=bay_y(MID),
                frame=(FX0, FX1, FY1), apron=(ax0, ax1, az))


def build_display(w, cells, d):
    """The display island on the storage vault's walk, its rows from the front."""
    x0, _, z0, _ = cells['cellar']
    B = cells['walk']
    x, z = x0 + d.at[0], z0 + d.at[1]
    for j, row in enumerate(d.rows):
        if isinstance(row, tuple):                       # a crop on its soil set in the floor
            _, plant, soil = row
            for i in range(len(d.rows[0])):
                w.put(x + i, B - 1, z + j, soil)
                w.put(x + i, B, z + j, plant)
            continue
        for i, blk in enumerate(row):
            w.put(x + i, B, z + j, blk, **({'axis': 'y'} if blk in UPRIGHT else {}))


def furnish(w, cells, things, fail):
    """Each furniture line in the hall (from the inside of its front-left
    corner) or in the cellar (the storage vault, from the inside of its walls);
    a lantern hangs under whatever is over it."""
    from .furniture import thing_cells
    for key, t in things:
        x0, _, z0, _ = cells['cellar' if t.cellar else 'hall']
        y0 = cells['walk'] if t.cellar else 0
        x, z = x0 + t.left, z0 + t.front
        if t.what == 'lantern' and not t.standing:
            yy = y0
            while w.get(x, yy + 1, z) is None and yy < y0 + 40:
                yy += 1
            w.put(x, yy, z, 'lantern', hanging=True)
            t.cells.append((x, yy, z))
            continue
        for (px, py, pz), v in sorted(thing_cells(w, t, x, y0, z, key, fail).items()):
            if v is not None:
                w.put(px, py, pz, v[0], **v[1])
                t.cells.append((px, py, pz))
