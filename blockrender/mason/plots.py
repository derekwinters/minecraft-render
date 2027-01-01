"""The words `plots:`, `pens:` and `paths:`: what is laid out inside a yard.

Each is said once for the whole site, as the yard is, and a site may have
them with no building at all: a farm, a paddock or a path on its own
(`yard:` then says the ground, the lane, the fence and the gate).

`plots: 2 wide, 8 deep, 3 from left, 4 from front, wheat, carrots, potatoes`
lays a strip of crop plots, one for each crop named, left to right from
that corner (counted from the site's edges, as `at:` is), each 2 wide
and 8 deep, in pairs on either side of a channel of water a block wide,
so water reaches every plot; a lone last plot has its channel on its
left. `a path every 4 plots` puts a path a block wide between them after
every 4 (the yard's path block, dirt path). Each crop grows on the ground
it needs (sand under sugar cane and cactus, soul sand under nether wart,
podzol under mushrooms, farmland under the rest, dirt where it isn't
tilled), as tall as it grows (sugar cane 3, bamboo 8), and cactus,
pumpkins and melons only on every other block.
A crop may be a mix, `poppy + dandelion`, planted in turn row by row;
`path` leaves a plot a walk; `cocoa` grows pods on jungle log posts.
`water both sides of the cane` gives a sugar cane plot a channel on its
outer side too, when that column is free.

`pens: 9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the
left` stands fenced pens one behind the other, each 9 wide inside, the
first 7 deep, then 11, then 19, sharing the fence between two; the fence's
front-left corner there; each pen's gate in its left fence at its front
row (`on the right`, or `at the front`: in the middle of its front fence).
The fence is the yard's (`oak fence` names it), the gates of its wood.

`paths: 5 wide, across 8 from front, back 20 from left` lays straight
paths across the yard (left to right, inside its edge, their front row 8
from the site's front) and back (front to back, their left column 20 from
the site's left), each 5 wide (`2 wide across 10 from front` one of its
own width; `back 12 from left from 0 to 5` only that far, from the
front's 0 to 5), of the yard's path block or the one named
(`polished andesite`); `stone brick edges` makes their outer rows of that
block, and `lantern posts every 10` stands a pair of posts with a lantern
on top on the edges, one each side, every 10 blocks along, counted from
the site's edge (the posts 2 rows of oak fence, or `stone brick wall
lantern posts every 10`).

`fountain: 4 wide, 4 deep, 10 from left, 6 from front` stands a basin
there: a rim a block high round its edge (the theme's walls' block, or
the one named), a coping of slabs on the rim (the rim's, or `polished
diorite coping`), water inside on a floor of the rim's block.
`stores: 2 wide, 3 deep, 2 from left, 8 from front, barrels and hay`
stacks yard stores on that patch, the two named in turn like a
chequerboard (`stacked 2 high` for two rows); a site may say `stores:`
more than once. `lantern posts: at 3 and 12 from left, at 5 and 12 from
front` stands a lantern post at every pair of those places, as the
paths' posts are (`1 high` for a shorter post).

`stakes: 2 to 13, oak fence posts 2 high, dirt path marks` stakes out a
plot left for later on the square from 2 to 13 (from the site's left and
front, both ways): a post of that block, that many rows, at each of its
corners, and on its edge a mark of that block in the ground's row on
every other block (where x + z is even), the corners too.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from ..world import site_ground
from .site import natural
from .reading import _block, _err, _phrases

PLOTS = 'plots: 2 wide, 8 deep, 3 from left, 4 from front, wheat, carrots, potatoes'
PENS = 'pens: 9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the left'
PATHS = 'paths: 5 wide, across 8 from front, back 20 from left'
ROUTE = ('paths: 5 wide, starting at 4 from left and 10 from front, then 12 to the right, then 6 to the back right, '
         'then 8 to the right, rising 4')
CROPS = {                 # a crop: (the ground it grows on, its rows, only on every other block)
    'wheat': ('farmland', 1, False), 'carrots': ('farmland', 1, False), 'potatoes': ('farmland', 1, False),
    'beetroots': ('farmland', 1, False), 'torchflower': ('farmland', 1, False),
    'pitcher_plant': ('farmland', 2, False), 'pumpkin_stem': ('farmland', 1, True),
    'melon_stem': ('farmland', 1, True), 'sugar_cane': ('sand', 3, False), 'cactus': ('sand', 1, True),
    'nether_wart': ('soul_sand', 1, False), 'red_mushroom': ('podzol', 1, False),
    'brown_mushroom': ('podzol', 1, False), 'bamboo': ('dirt', 8, False), 'sweet_berry_bush': ('dirt', 1, False),
    'cocoa': ('dirt', 3, False),
}
COCOA_POST = 'jungle_log'   # what cocoa grows on
CROP_NAMES = {'pumpkin': 'pumpkin_stem', 'pumpkins': 'pumpkin_stem', 'melon': 'melon_stem', 'melons': 'melon_stem',
              'beetroot': 'beetroots', 'carrot': 'carrots', 'potato': 'potatoes', 'mushrooms': 'red_mushroom',
              'sweet berries': 'sweet_berry_bush', 'berries': 'sweet_berry_bush', 'cane': 'sugar_cane',
              'pitcher plants': 'pitcher_plant'}
POST_ROWS = 2             # a lantern post's rows under its lantern
POST_BLOCK = 'oak_fence'  # a lantern post's block when the line names none
FROM = r'(\d+)(?: blocks?)? from (?:the )?(left|front)(?: edge)?'
FOUNTAIN = 'fountain: 4 wide, 4 deep, 10 from left, 6 from front'
STORES = 'stores: 2 wide, 3 deep, 2 from left, 8 from front, barrels and hay'
LANTERNS = 'lantern posts: at 3 and 12 from left, at 5 and 12 from front'
STAKES = 'stakes: 2 to 13, oak fence posts 2 high, dirt path marks'
TREES = 'trees: oak, 6 from left, 17 from front, seed 3'
TREE_KINDS = {'oak': ('oak_log', 'oak_leaves', 0), 'birch': ('birch_log', 'birch_leaves', 1)}   # log, leaves, taller
STORE_NAMES = {'hay': 'hay_block', 'hay bales': 'hay_block', 'hay bale': 'hay_block', 'bales': 'hay_block',
               'barrels': 'barrel', 'crates': 'barrel', 'chests': 'chest', 'logs': 'oak_log',
               'firewood': 'oak_log', 'pumpkins': 'pumpkin', 'melons': 'melon'}


@dataclass
class Plots:
    """A strip of crop plots, each `wide` x `deep`, in pairs round water."""
    wide: int
    deep: int
    x: int                # the strip's front-left corner, from the site's edges
    z: int
    crops: list           # each plot's crop, left to right
    path_every: int = 0   # a path a block wide after every so many plots; 0 none
    cane_water: bool = False   # a sugar cane plot gets a channel on its outer side too, when free
    cells: dict = field(default_factory=dict)   # {crop index: [(x, z)]}, set when built
    water: list = field(default_factory=list)   # (x, z) of each water block, set when built
    paths: list = field(default_factory=list)   # (x, z) of each path block, set when built


@dataclass
class Pens:
    """Fenced pens one behind the other, `wide` inside, each its own depth."""
    wide: int
    deeps: list
    x: int                # the fence's front-left corner
    z: int
    gates: str = 'left'   # 'left', 'right' or 'front': where each pen's gate hangs
    fence: str = ''       # '' : the yard's fence block, else oak
    boxes: list = field(default_factory=list)   # (x0, x1, z0, z1) of each pen's inside, set when built
    gate_cells: list = field(default_factory=list)


@dataclass
class Fountain:
    """A basin in the yard: a rim, a coping on it, water inside."""
    wide: int
    deep: int
    x: int                # its front-left corner, from the site's edges
    z: int
    rim: str = ''         # '' : the theme's walls' block
    coping: str = ''      # its slabs; '' : the rim's
    floor: str = ''       # the block under the water; '' : the rim's
    water: list = field(default_factory=list)   # (x, z) of each water block, set when built


@dataclass
class Stores:
    """Yard stores on a patch: blocks in turn like a chequerboard."""
    wide: int
    deep: int
    x: int
    z: int
    blocks: list          # the blocks in turn
    high: int = 1         # rows in each stack
    cells: list = field(default_factory=list)   # (x, z) of each stack, set when built
    rows: list = field(default_factory=list)    # laid cell by cell: rows front to back of (block, high) or None


@dataclass
class Garden:
    """A kitchen garden: rows of crops front to back, a hurdle round it."""
    wide: int
    deep: int
    x: int
    z: int
    crops: list           # the rows' crops, left to right in turn
    hurdle: str = ''      # the hurdle's fence; '' none
    sides: tuple = ('front', 'back', 'left', 'right')   # the sides it runs along
    gap: int | None = None   # the opening in the front hurdle, blocks from its left end; None: none
    ground: str = ''      # 'on grass': the block the crops stand on; '' each crop's own (dirt, farmland, soul sand)
    checker: bool = False # 'in a checkerboard': the crops in turn along each row too, not one a column
    cells: list = field(default_factory=list)   # (x, z) of each block of the garden, set when built


@dataclass
class Lanterns:
    """Lantern posts at every pair of the places said."""
    xs: list
    zs: list
    block: str = POST_BLOCK
    cells: list = field(default_factory=list)   # (x, z) of each, set when built
    high: int = 0         # the posts' height; 0: POST_ROWS


@dataclass
class Stakes:
    """A plot staked out for later: posts at the square's corners, marks on every other block of its edge."""
    lo: int               # the square from lo to hi, from the site's left and front
    hi: int
    post: str             # the posts' block
    high: int             # the posts' rows
    mark: str             # the marks' block, in the ground's row
    cells: list = field(default_factory=list)   # (x, z) of each post, set when built


@dataclass
class Tree:
    """A broadleaf tree standing on the ground at (x, z)."""
    x: int
    z: int
    seed: int = 1
    kind: str = 'oak'
    cells: list = field(default_factory=list)   # (x, z) of its trunk, set when built
    top: int = 0          # its highest row of leaves, set when built


@dataclass
class Paths:
    """Straight paths `wide` across or back through the yard."""
    wide: int
    across: list          # the front row of each path running left to right
    back: list            # the left column of each path running front to back
    block: str = ''       # '' : the yard's path block
    edge: str = ''        # the outer rows' block; '' : the path's
    posts: int = 0        # a pair of lantern posts every so many blocks along; 0 none
    post_block: str = POST_BLOCK
    cells: list = field(default_factory=list)   # (x, z) of each path block, set when built
    lanterns: list = field(default_factory=list)   # (x, z) of each post, set when built
    routes: list = field(default_factory=list)  # Route of each path that bends or climbs
    heights: dict = field(default_factory=dict) # {(x, z): walking level} of each route's cell, set when built
    steps: dict = field(default_factory=dict)   # {(x, z): 'slab' or 'stair'} of each half step or stair, set when built
    cuts: list = field(default_factory=list)    # (x, z) of each path cell cut into the ground, set when built
    rails: list = field(default_factory=list)   # (x, z) of each parapet (or tunnel mouth) on a cliff's face, set when built
    spans: dict = field(default_factory=dict)   # {('across' or 'back', its index): (lo, hi)}: a path only that far along
    wides: dict = field(default_factory=dict)   # {('across' or 'back', its index): wide}: a path of its own width


@dataclass
class Route:
    """A path laid leg by leg from a start: each leg a way (one of
    WAYS), a length in blocks (a diagonal's in steps of one across and
    one back), and how far it climbs (less for down)."""
    x: int                # the start's centre, from the site's edges
    z: int
    legs: list = field(default_factory=list)    # (way, blocks, rise) of each leg
    cells: list = field(default_factory=list)   # (x, z) of each centre cell in walking order, set when built
    levels: list = field(default_factory=list)  # each centre cell's walking level, set when built
    steep: list = field(default_factory=list)   # each centre cell in a flight of stairs (a leg climbing 1 a block)
    tunnels: set = field(default_factory=set)   # the index of each leg in a tunnel, under the ground


WAYS = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0), 'front left': (-1, -1),
        'front right': (1, -1), 'back left': (-1, 1), 'back right': (1, 1)}


# ------------------------------------------------------------------ reading
def _crop(src, n, words):
    if '+' in words:                                    # a mix, planted in turn: 'poppy + dandelion'
        return tuple(_crop(src, n, w.strip()) for w in words.split('+') if w.strip())
    if words in ('path', 'a path', 'walk'):             # a plot left a walk
        return 'path'
    name = CROP_NAMES.get(words, words)
    if name in CROPS:
        return name
    return _block(src, n, name)


CANE_WATER = ('water both sides of the cane', 'water both sides of sugar cane', 'cane between water')


def read_plots(src, n, value):
    """'2 wide, 8 deep, 3 from left, 4 from front, a path every 4 plots, wheat, carrots' -> Plots."""
    size, at, crops, every, cane = {}, {}, [], 0, False
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep|long)', p):
            size[{'long': 'deep'}.get(m[2], m[2])] = int(m[1])
        elif p in CANE_WATER:
            cane = True
        elif m := re.fullmatch(FROM, p):
            at[m[2]] = int(m[1])
        elif m := re.fullmatch(r'(?:with )?an? (?:\w+ )?path (?:after |every )(\d+)(?: plots)?', p):
            every = int(m[1])
        elif re.fullmatch(r'(?:in pairs )?(?:round|around|either side of) (?:the )?water(?: channels?)?|in pairs', p):
            continue
        else:
            crops.append(_crop(src, n, p))
    if 'wide' not in size or 'deep' not in size:
        _err(src, n, f"say how wide and deep each plot is, like '{PLOTS}'")
    if not crops:
        _err(src, n, f"name each plot's crop, left to right, like '{PLOTS}'")
    if every and every % 2:
        _err(src, n, "plots go in pairs round their water: put a path after an even number of plots, like 'a path "
                     "every 4 plots'")
    return Plots(size['wide'], size['deep'], at.get('left', 0), at.get('front', 0), crops, every, cane)


def read_pens(src, n, value):
    """'9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the left, oak fence' -> Pens."""
    wide, deeps, at, gates, fence = 0, [], {}, 'left', ''
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? wide', p):
            wide = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)?(?: deep)?', p):
            deeps.append(int(m[1]))
        elif m := re.fullmatch(FROM, p):
            at[m[2]] = int(m[1])
        elif m := re.fullmatch(r'(?:with )?(?:the )?gates? (?:on|in|at) the (left|right|front)(?: sides?)?', p):
            gates = m[1]
        elif m := re.fullmatch(r'(?:an? )?(.+?) fenced?|fence of (.+)', p):
            fence = _block(src, n, (m[1] or m[2]) + ' fence') if m[1] else _block(src, n, m[2] + ' fence')
        else:
            _err(src, n, f"'{p}' is not part of the pens: write them like '{PENS}'")
    if wide < 1 or not deeps or min(deeps) < 1:
        _err(src, n, f"say how wide the pens are inside and how deep each is, front to back, like '{PENS}'")
    return Pens(wide, deeps, at.get('left', 0), at.get('front', 0), gates, fence)


def _span(pa, key, wide, lo, hi):
    """A straight path's own width and how far along it runs, when said."""
    if wide:
        pa.wides[key] = int(wide)
    if lo is not None:
        pa.spans[key] = (min(int(lo), int(hi)), max(int(lo), int(hi)))


def read_paths(src, n, value):
    """'5 wide, polished andesite, stone brick edges, lantern posts every 10, across 8 from front, back 20 from left'."""
    pa = Paths(0, [], [])
    route, want_z = None, False
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:a path |one )?(?:starting|from|beginning) (?:at )?(\d+)(?: blocks?)? from (?:the )?left'
                             r'(?: (\d+)(?: blocks?)? from (?:the )?front)?', p):
            route = Route(int(m[1]), int(m[2]) if m[2] else -1)
            pa.routes.append(route)
            want_z = not m[2]
            continue
        if want_z and (m := re.fullmatch(r'(\d+)(?: blocks?)? from (?:the )?front', p)):
            route.z, want_z = int(m[1]), False
            continue
        if m := re.fullmatch(r'then (\d+)(?: blocks?)? (?:to the |toward the |towards the )?'
                             r'(front left|front right|back left|back right|front|back|left|right)'
                             r'(?: (rising|climbing|up|falling|down|descending) (\d+))?', p):
            if not route or want_z:
                _err(src, n, f"say where a path starts before its legs, like '{ROUTE}'")
            rise = int(m[4] or 0) * (-1 if m[3] in ('falling', 'down', 'descending') else 1)
            route.legs.append((m[2], int(m[1]), rise))
            continue
        if re.fullmatch(r'tunnell?ed|in a tunnel|through a tunnel|under the (?:rock|ground)', p):
            if not route or not route.legs:
                _err(src, n, f"'{p}' is a leg's: put it after one, like 'then 2 to the right, in a tunnel'")
            route.tunnels.add(len(route.legs) - 1)
            continue
        if m := re.fullmatch(r'(rising|climbing|up|falling|down|descending) (\d+)', p):
            if not route or not route.legs or route.legs[-1][2]:
                _err(src, n, f"'{p}' climbs a leg: put it after one, like 'then 6 to the right, rising 3'")
            way, k, _ = route.legs[-1]
            route.legs[-1] = (way, k, int(m[2]) * (-1 if m[1] in ('falling', 'down', 'descending') else 1))
            continue
        if m := re.fullmatch(r'(\d+)(?: blocks?)? wide', p):
            pa.wide = int(m[1])
        elif m := re.fullmatch(r'(?:one )?(?:(\d+) wide )?across(?: the yard)?,? (\d+)(?: blocks?)? from (?:the )?front'
                               r'(?: from (\d+) to (\d+)(?: from (?:the )?left)?)?', p):
            pa.across.append(int(m[2]))
            _span(pa, ('across', len(pa.across) - 1), m[1], m[3], m[4])
        elif m := re.fullmatch(r'(?:one )?(?:(\d+) wide )?(?:back|front to back),? (\d+)(?: blocks?)? from (?:the )?left'
                               r'(?: from (\d+) to (\d+)(?: from (?:the )?front)?)?', p):
            pa.back.append(int(m[2]))
            _span(pa, ('back', len(pa.back) - 1), m[1], m[3], m[4])
        elif m := re.fullmatch(r'(?:(.+?) )?lantern posts? every (\d+)', p):
            pa.posts, pa.post_block = int(m[2]), _block(src, n, m[1]) if m[1] else POST_BLOCK
        elif m := re.fullmatch(r'(?:(.+?) edges?|edges? of (.+))', p):
            pa.edge = _block(src, n, m[1] or m[2])
        else:
            name = '_'.join(p.split())
            pa.block = name + '_path' if name + '_path' in PALETTE else _block(src, n, p)
    if pa.wide < 1 and (any(('across', i) not in pa.wides for i in range(len(pa.across))) or
                        any(('back', i) not in pa.wides for i in range(len(pa.back)))):
        _err(src, n, f"say how wide the paths are and where each runs, like '{PATHS}'")
    if pa.wide < 1 and not (pa.across or pa.back) or not (pa.across or pa.back or pa.routes):
        _err(src, n, f"say how wide the paths are and where each runs, like '{PATHS}'")
    for r in pa.routes:
        if r.z < 0:
            _err(src, n, f"say how far from the front the path starts, like '{ROUTE}'")
        if not r.legs:
            _err(src, n, f"say which way the path goes from its start, like '{ROUTE}'")
        for way, k, rise in r.legs:
            if not k:
                _err(src, n, "a leg 0 long goes nowhere: leave it out")
            if abs(rise) > k:
                _err(src, n, f"a leg {k} long climbs at most {k} (a flight of stairs, 1 up a block): "
                             f"make it longer or climb less")
    if pa.posts and pa.posts < 2:
        _err(src, n, "lantern posts stand at least 2 apart")
    return pa


def _at(src, n, p, at, example):
    """'10 from left' into at {'left': 10}."""
    m = re.fullmatch(FROM, p)
    if not m:
        return False
    if m[2] in at:
        _err(src, n, f"'{p}': say how far from the {m[2]} once, like '{example}'")
    at[m[2]] = int(m[1])
    return True


def read_fountain(src, n, value):
    """'4 wide, 4 deep, 10 from left, 6 from front, stone bricks, polished diorite coping' -> Fountain."""
    size, at, rim, coping, floor = {}, {}, '', '', ''
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep)', p):
            size[m[2]] = int(m[1])
        elif _at(src, n, p, at, FOUNTAIN):
            continue
        elif m := re.fullmatch(r'(?:an? |with an? )?(?:(.+?) coping|coping of (.+))', p):
            coping = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(?:on an? )?(.+?) floor', p):
            floor = _block(src, n, m[1])
        elif re.fullmatch(r'(?:a )?(?:basin|pool|fountain)', p):
            continue
        else:
            rim = _block(src, n, p)
    if 'wide' not in size or 'deep' not in size or len(at) < 2:
        _err(src, n, f"say how wide and deep the fountain is and where it stands, like '{FOUNTAIN}'")
    if min(size.values()) < 3:
        _err(src, n, "a fountain is at least 3 wide and 3 deep: its rim round water")
    return Fountain(size['wide'], size['deep'], at['left'], at['front'], rim, coping, floor)


def read_stores(src, n, value):
    """'2 wide, 3 deep, 2 from left, 8 from front, barrels and hay, stacked 2 high' -> Stores."""
    size, at, blocks, high, rows = {}, {}, [], 1, []
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep)', p):
            size[m[2]] = int(m[1])
        elif m := re.fullmatch(r'rows (.+)', p):
            rows.append(_store_row(src, n, m[1]))
        elif rows and re.fullmatch(r'(?:[a-z]\d?|-)(?: (?:[a-z]\d?|-))*', p):
            rows.append(_store_row(src, n, p))
        elif _at(src, n, p, at, STORES):
            continue
        elif m := re.fullmatch(r'(?:stacked )?(\d+)(?: blocks?)? (?:high|tall)', p):
            high = int(m[1])
        else:
            blocks.append(STORE_NAMES.get(p) or _block(src, n, p))
    if rows:                                            # laid cell by cell: the patch is the rows'
        size.setdefault('wide', max(len(r) for r in rows))
        size.setdefault('deep', len(rows))
        blocks = blocks or [c[0] for r in rows for c in r if c]
    if 'wide' not in size or 'deep' not in size or len(at) < 2 or not blocks:
        _err(src, n, f"say the stores' patch, where it is and what is stored, like '{STORES}'")
    return Stores(size['wide'], size['deep'], at['left'], at['front'], blocks, high, rows=rows)


STORE_CELLS = {'b': 'barrel', 'h': 'hay_block'}


def _store_row(src, n, text):
    """'b2 h -' -> [('barrel', 2), ('hay_block', 1), None]: a row of the
    stores, left to right: b a barrel, h a hay bale, a number its stack's
    height, - nothing."""
    out = []
    for cell in text.split():
        if cell == '-':
            out.append(None)
        elif (m := re.fullmatch(r'([a-z])(\d?)', cell)) and m[1] in STORE_CELLS:
            out.append((STORE_CELLS[m[1]], int(m[2] or 1)))
        else:
            _err(src, n, f"'{cell}' is not a stores cell: b a barrel, h a hay bale, b2 two high, - nothing, "
                         f"like 'rows b2 h, h b, b2 -'")
    return out


GARDEN = 'garden: 4 wide, 2 deep, 3 from left, 12 from front, carrots, beetroots, oak hurdle, gap 1 from left'


def read_garden(src, n, value):
    """'4 wide, 2 deep, 3 from left, 12 from front, carrots, beetroots, oak
    hurdle along the front and sides, gap 1 from left' -> Garden."""
    size, at, crops, hurdle, sides, gap = {}, {}, [], '', ('front', 'back', 'left', 'right'), None
    ground, checker = '', False
    value = re.sub(r'\balong the ([a-z]+) and (?:the )?([a-z]+)', r'along the \1+\2', value)
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep)', p):
            size[m[2]] = int(m[1])
        elif _at(src, n, p, at, GARDEN):
            continue
        elif m := re.fullmatch(r'(?:an? )?(?:gap|opening|way in) (\d+)(?: blocks?)? from (?:the )?left', p):
            gap = int(m[1])
        elif re.fullmatch(r'(?:in )?(?:a )?checkerboard|checkered|chequered', p):
            checker = True
        elif m := re.fullmatch(r'(?:on|in) (.+)', p):
            ground = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:(.+?) hurdle|hurdle of (.+?))(?: along the (.+))?', p):
            hurdle = _block(src, n, (m[1] or m[2]) + ' fence')
            if m[3]:
                got = set()
                for part in m[3].split('+'):
                    got |= {'sides': {'left', 'right'}}.get(part, {part})
                if not got <= {'front', 'back', 'left', 'right'}:
                    _err(src, n, f"'{p}': a hurdle runs along the front, back, left, right or sides")
                sides = tuple(k for k in ('front', 'back', 'left', 'right') if k in got)
        else:
            crops.append(_crop(src, n, p))
    if 'wide' not in size or 'deep' not in size or len(at) < 2 or not crops:
        _err(src, n, f"say the garden's size, where it is and its crops, like '{GARDEN}'")
    if gap is not None and (not hurdle or 'front' not in sides or not 0 <= gap <= size['wide'] + 1):
        _err(src, n, f"the gap is in the front hurdle, 0 to {size['wide'] + 1} from its left end")
    return Garden(size['wide'], size['deep'], at['left'], at['front'], crops, hurdle, sides, gap, ground, checker)


def build_garden(w, g, keep_out):
    """The garden's ground and rows, each column front to back one crop, the
    crops in turn left to right; its hurdle a block outside it on its sides,
    the corners where two sides meet (a side alone stops at the garden's
    end), open at the gap. `in a checkerboard`: the crops in turn along
    each row too; `on grass`: that block under them, not each crop's own
    ground."""
    for i, x in enumerate(range(g.x, g.x + g.wide)):
        for j, z in enumerate(range(g.z, g.z + g.deep)):
            crop = g.crops[(i + j * g.checker) % len(g.crops)]
            ground, rows, _ = CROPS.get(crop, ('dirt', 1, False))
            keep_out(x, z)
            w.put(x, -1, z, g.ground or ground)
            for y in range(rows):
                w.put(x, y, z, crop)
            g.cells.append((x, z))
    if not g.hurdle:
        return
    x0, x1, z0, z1 = g.x - 1, g.x + g.wide, g.z - 1, g.z + g.deep
    ring = set()
    for x in range(x0, x1 + 1):
        if 'front' in g.sides:
            ring.add((x, z0))
        if 'back' in g.sides:
            ring.add((x, z1))
    lo, hi = (z0 if 'front' in g.sides else z0 + 1), (z1 if 'back' in g.sides else z1 - 1)
    for z in range(lo, hi + 1):                         # a side's end corner only where another side meets it
        if 'left' in g.sides:
            ring.add((x0, z))
        if 'right' in g.sides:
            ring.add((x1, z))
    if g.gap is not None:
        ring.discard((x0 + g.gap, z0))
    for x, z in sorted(ring):
        keep_out(x, z)
        w.put(x, 0, z, g.hurdle)
        g.cells.append((x, z))


def read_lanterns(src, n, value):
    """'at 3 and 12 from left, at 5 and 12 from front, oak fence' -> Lanterns."""
    got, waiting, block, high = {'left': [], 'front': []}, [], POST_BLOCK, 0
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+) (?:high|tall)', p):   # '1 high': the posts' height, the lantern on top
            high = int(m[1])
        elif m := re.fullmatch(r'(?:at )?(\d+)', p):
            waiting.append(int(m[1]))
        elif m := re.fullmatch(r'(?:at )?' + FROM, p):
            got[m[2]] += waiting + [int(m[1])]
            waiting = []
        else:
            block = _block(src, n, p)
    if waiting or not got['left'] or not got['front']:
        _err(src, n, f"say where the posts stand, from the left and from the front, like '{LANTERNS}'")
    return Lanterns(got['left'], got['front'], block, high=high)


def read_stakes(src, n, value):
    """'2 to 13, oak fence posts 2 high, dirt path marks' -> Stakes."""
    got = {}
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:from )?(\d+) to (\d+)', p):
            got['lo'], got['hi'] = sorted((int(m[1]), int(m[2])))
        elif m := re.fullmatch(r'(.+?) posts? (\d+) (?:high|tall)', p):
            got['post'], got['high'] = _block(src, n, m[1]), int(m[2])
        elif m := re.fullmatch(r'(.+?) marks?', p):
            got['mark'] = _block(src, n, m[1])
        else:
            _err(src, n, f"'{p}': say the square, the posts and the marks, like '{STAKES}'")
    if len(got) < 5:
        _err(src, n, f"say the square, the posts and the marks, like '{STAKES}'")
    return Stakes(**got)


def read_trees(src, n, value):
    """'oak, 6 from left, 17 from front, seed 3' -> Tree."""
    at, seed, kind = {}, 1, 'oak'
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:at )?' + FROM, p):
            if m[2] in at:
                _err(src, n, f"'{p}': a tree stands at one place; say each tree on a line of its own, like '{TREES}'")
            at[m[2]] = int(m[1])
        elif m := re.fullmatch(r'(?:seed|pattern|number|no\.?) (\d+)', p):
            seed = int(m[1])
        elif p.removesuffix(' trees').removesuffix(' tree').removesuffix('s') in TREE_KINDS:
            kind = p.removesuffix(' trees').removesuffix(' tree').removesuffix('s')
        else:
            _err(src, n, f"'{p}': a tree is {' or '.join(TREE_KINDS)}, at a place from the left and the front, "
                         f"with a seed for its height and leaves, like '{TREES}'")
    if set(at) != {'left', 'front'}:
        _err(src, n, f"say where the tree stands, from the left and from the front, like '{TREES}'")
    return Tree(at['left'], at['front'], seed, kind)


def tree_height(seed, taller=0):
    """A tree's trunk rows: 4 to 6 by its seed (the greymantle castle kit's oak), a row more for a birch."""
    return 4 + (seed * 2654435761 >> 7) % 3 + taller


def tree_cells(t):
    """A tree's blocks -> [(x, y, z, 'log' or 'leaves')], the trunk on the
    ground (y 0) as tall as its seed says; its leaves in the trunk's top
    four rows, 5 x 5 for two and 3 x 3 for the top two, the corners of the
    3 x 3s left out and of the 5 x 5s in a ragged pattern by the seed and
    the place (castlekit's parts.tree)."""
    h = tree_height(t.seed, TREE_KINDS[t.kind][2])
    out = [(t.x, y, t.z, 'log') for y in range(h)]
    for dy in range(h - 3, h + 1):
        r = 2 if dy < h - 1 else 1
        for x in range(t.x - r, t.x + r + 1):
            for z in range(t.z - r, t.z + r + 1):
                if abs(x - t.x) == r and abs(z - t.z) == r and (r == 1 or (x * 7 + z * 13 + dy + t.seed) % 3):
                    continue
                out.append((x, dy, z, 'leaves'))
    return out


# ------------------------------------------------------------------ building
def build_tree(w, t, keep_out):
    """The trunk, then leaves where nothing stands yet."""
    log, leaves, _ = TREE_KINDS[t.kind]
    keep_out(t.x, t.z)
    for x, y, z, part in tree_cells(t):
        if part == 'log':
            w.put(x, y, z, log)
        elif w.get(x, y, z) is None:
            w.put(x, y, z, leaves)
        t.top = max(t.top, y)
    t.cells.append((t.x, t.z))


def build_fountain(w, f, rim, keep_out):
    """The rim a block high round the edge with its coping on it; inside,
    water on a floor of the rim's block (or the floor said)."""
    coping = slab_of(f.coping or rim) or f.coping or rim   # a coping of slabs, of the block named
    for x in range(f.x, f.x + f.wide):
        for z in range(f.z, f.z + f.deep):
            keep_out(x, z)
            if x in (f.x, f.x + f.wide - 1) or z in (f.z, f.z + f.deep - 1):
                w.put(x, 0, z, rim)
                w.put(x, 1, z, coping, **({'half': 'bottom'} if coping.endswith('_slab') else {}))
            else:
                w.put(x, -1, z, f.floor or rim)
                w.put(x, 0, z, 'water')
                f.water.append((x, z))


def build_stores(w, st, keep_out):
    """The stores' blocks in turn like a chequerboard, each stack as high as
    said; or laid cell by cell, rows front to back."""
    if st.rows:
        for dz, row in enumerate(st.rows):
            for dx, cell in enumerate(row):
                if cell:
                    keep_out(st.x + dx, st.z + dz)
                    for y in range(cell[1]):
                        w.put(st.x + dx, y, st.z + dz, cell[0])
                    st.cells.append((st.x + dx, st.z + dz))
        return
    for x in range(st.x, st.x + st.wide):
        for z in range(st.z, st.z + st.deep):
            keep_out(x, z)
            blk = st.blocks[(x - st.x + z - st.z) % len(st.blocks)]
            for y in range(st.high):
                w.put(x, y, z, blk)
            st.cells.append((x, z))


def build_lanterns(w, la, keep_out):
    """A post of its block POST_ROWS high (or la.high) and a lantern on top at each pair of places."""
    rows = la.high or POST_ROWS
    for x in la.xs:
        for z in la.zs:
            keep_out(x, z)
            w.fill(x, 0, z, x, rows - 1, z, la.block)
            w.put(x, rows, z, 'lantern')
            la.cells.append((x, z))


def build_stakes(w, st, keep_out):
    """The marks on every other block of the square's edge (x + z even) in
    the ground's row, then a post at each corner."""
    lo, hi = st.lo, st.hi
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            if (x in (lo, hi) or z in (lo, hi)) and (x + z) % 2 == 0:
                w.put(x, -1, z, st.mark)
    for x in (lo, hi):
        for z in (lo, hi):
            keep_out(x, z)
            w.fill(x, 0, z, x, st.high - 1, z, st.post)
            st.cells.append((x, z))


def build_plots(w, plots, path_block, keep_out):
    """The strip, left to right: each pair a plot, water, a plot; a path after every so many."""
    x, k, crops = plots.x, 0, plots.crops
    zs = range(plots.z, plots.z + plots.deep)

    def plot(i, x0, outer=None):
        name = crops[i]
        kinds = name if isinstance(name, tuple) else (name,)
        ground, rows, sparse = CROPS.get(kinds[0], ('dirt', 1, False))
        plots.cells[i] = [(px, pz) for px in range(x0, x0 + plots.wide) for pz in zs]
        used.update(range(x0, x0 + plots.wide))
        if name == 'path':                              # a walk, nothing growing
            for px, pz in plots.cells[i]:
                keep_out(px, pz)
                w.put(px, -1, pz, path_block)
                plots.paths.append((px, pz))
            return
        if name == 'sugar_cane' and plots.cane_water and outer is not None and outer not in used:   # cane grows only beside water:
            column('water', outer)                      # a channel on its other side too
        stagger = len(kinds) > 1 and plots.wide % len(kinds) == 0
        for px, pz in plots.cells[i]:
            keep_out(px, pz)
            w.put(px, -1, pz, ground)
            col, row = px - x0, pz - plots.z
            if sparse and (col + row) % 2:
                if ground == 'farmland':
                    w.put(px, -1, pz, 'dirt')       # free dirt for the fruit to grow on
                continue
            if name == 'cocoa':
                _cocoa(w, px, pz, col, row, rows)
                continue
            kind = kinds[(row * plots.wide + col + (row if stagger else 0)) % len(kinds)]
            for y in range(CROPS.get(kind, ('dirt', 1, False))[1]):
                w.put(px, y, pz, kind, **({'half': 'upper'} if y and kind == 'pitcher_plant' else {}))

    used = set()                                        # the columns laid so far

    def column(kind, x0):
        used.add(x0)
        for pz in zs:
            keep_out(x0, pz)
            w.put(x0, -1, pz, 'water' if kind == 'water' else path_block)
            (plots.water if kind == 'water' else plots.paths).append((x0, pz))

    while k < len(crops):
        if k and plots.path_every and k % plots.path_every == 0:
            column('path', x)
            x += 1
        if k + 1 < len(crops):                          # a pair round its water
            plot(k, x, x - 1)
            column('water', x + plots.wide)
            plot(k + 1, x + plots.wide + 1)
            x, k = x + 2 * plots.wide + 1, k + 2
        else:                                           # a lone plot, its water on its left
            column('water', x)
            plot(k, x + 1, x + plots.wide + 1)
            x, k = x + plots.wide + 1, k + 1
    return x - 1


def _cocoa(w, x, z, col, row, rows):
    """Cocoa on jungle log posts `rows` high, a post every 4 rows down each
    column, the next column's 2 rows on (staggered), a pod on its front and
    back the whole height, facing the post."""
    at = (row - 1 - col % 2) % 4                        # 0: a post; 3 or 1: the pod in front of or behind one
    for y in range(rows):
        if at == 0:
            w.put(x, y, z, COCOA_POST)
        elif at in (1, 3):
            w.put(x, y, z, 'cocoa', age=2, facing='-z' if at == 1 else '+z')


def build_pens(w, pens, fence, gate, keep_out):
    """The pens one behind the other, a fence round each shared with the next, a gate in each."""
    x0, x1, z = pens.x, pens.x + pens.wide + 1, pens.z
    for deep in pens.deeps:
        z1 = z + deep + 1
        pens.boxes.append((x0 + 1, x1 - 1, z + 1, z1 - 1))
        for px in range(x0, x1 + 1):
            for pz in range(z, z1 + 1):
                if px in (x0, x1) or pz in (z, z1):
                    keep_out(px, pz)
                    w.put(px, 0, pz, fence)
        g = {'left': (x0, z + 1, 'z'), 'right': (x1, z + 1, 'z'),
             'front': ((x0 + x1) // 2, z, 'x')}[pens.gates]
        w.put(g[0], 0, g[1], gate, axis=g[2])
        pens.gate_cells.append(g[:2])
        z = z1


def build_paths(w, site, paths, block, inside):
    """Each path across or back through the yard (`inside` (lo, x1, z1):
    the yard's inner edges), its edge rows, then the posts on them."""
    lo, xe, ze = inside
    def run(key, a, end):                               # its own span and width, else the yard's inside and the paths'
        s, wd = paths.spans.get(key, (lo, end)), paths.wides.get(key, paths.wide)
        return range(s[0], s[1] + 1), range(a, a + wd)
    runs = [(xs, zs, 'x') for i, z in enumerate(paths.across) for xs, zs in [run(('across', i), z, xe)]] + \
           [(xs, zs, 'z') for i, x in enumerate(paths.back) for zs, xs in [run(('back', i), x, ze)]]
    cells, edges = set(), set()
    for xs, zs, along in runs:
        for x in xs:
            for z in zs:
                cells.add((x, z))
                if (along == 'x' and z in (zs[0], zs[-1])) or (along == 'z' and x in (xs[0], xs[-1])):
                    edges.add((x, z))
    crossing = set()                                    # where two paths cross, all walk
    for xs, zs, along in runs:
        for xs2, zs2, along2 in runs:
            if along != along2:
                crossing |= {(x, z) for x in xs for z in zs if x in xs2 and z in zs2}
    for x, z in sorted(cells):                          # paving: the building's; earth (gravel): the site's
        edge = (x, z) in edges and (x, z) not in crossing
        with natural((paths.edge or block) if edge else block):
            w.put(x, -1, z, (paths.edge or block) if edge else block)
    paths.cells = sorted(cells)
    if paths.posts:
        for xs, zs, along in runs:
            for a in (xs if along == 'x' else zs):
                if a % paths.posts:
                    continue
                for b in ((zs[0], zs[-1]) if along == 'x' else (xs[0], xs[-1])):
                    x, z = (a, b) if along == 'x' else (b, a)
                    if (x, z) in crossing or any((x + dx, z + dz) in crossing for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                        continue
                    w.fill(x, 0, z, x, POST_ROWS - 1, z, paths.post_block)
                    w.put(x, POST_ROWS, z, 'lantern')
                    paths.lanterns.append((x, z))


# ------------------------------------------------------------------ paths that bend and climb
def _line(a, b):
    """Cells from a to b (a left out, b in), one step at a time in x or z,
    the step that keeps nearest the true line; a 45 degree run steps x, z,
    x, z, a staircase (as the greymantle path kit's centreline)."""
    (x0, z0), (x1, z1) = a, b
    dx, dz = x1 - x0, z1 - z0
    sx, sz = (dx > 0) - (dx < 0), (dz > 0) - (dz < 0)
    n = (dx * dx + dz * dz) ** 0.5
    out, x, z, last = [], x0, z0, None
    while (x, z) != (x1, z1):
        cands = ([('x', x + sx, z)] if x != x1 else []) + ([('z', x, z + sz)] if z != z1 else [])
        cands.sort(key=lambda c: (round(abs((c[1] - x0) * dz - (c[2] - z0) * dx) / n, 6), c[0] == last))
        last, x, z = cands[0]
        out.append((x, z))
    return out


def lay_out_route(r, start=0):
    """A route's corners, centre cells, each cell's walking level and which
    cells are stairs -> its corners [(x, z)] (where one leg turns into the
    next). Going up, a leg's cells climb as evenly as they can, its last at
    the top; going down, the same climb walked the other way, so a leg up
    and a leg down make a mound alike on both sides."""
    at, level, corners = (r.x, r.z), start, []         # from the ground's level at its start
    r.cells, r.levels, r.steep = [at], [start], [False]
    for i, (way, k, rise) in enumerate(r.legs):
        dx, dz = WAYS[way]
        end = (at[0] + dx * k, at[1] + dz * k)
        cells = _line(at, end)
        m = len(cells)
        for j, c in enumerate(cells, 1):
            if rise >= 0:
                h = level + -(-j * rise // m)
            else:
                h = level + rise + -(-(m - j + 1) * -rise // m)
            r.cells.append(c)
            r.levels.append(h)
            r.steep.append(abs(rise) * (1 if dx == 0 or dz == 0 else 2) >= m)
        if i and r.legs[i - 1][0] != way:
            corners.append(at)
        at, level = end, level + rise
    return corners


def build_routes(w, paths, block, keep_out=lambda x, z: None, ground=lambda x, z: 0):
    """Each route laid across its arrival step, half the width either side
    of its centre, a square round each corner; the walk wins where two
    overlap, the outer row the edge; each cell on the ground at its walking
    level, earth under it down to the ground; a half step (the block's
    slab) on a cell whose neighbour along the path is a block higher, or in
    a flight the cell itself a stair; then the posts."""
    half = paths.wide // 2
    lo, even = (paths.wide - 1) // 2, 1 - paths.wide % 2   # an even width's extra row on the walker's right
    off, level, steep, stepdir, tunnel = {}, {}, {}, {}, {}
    ends = []
    for r in paths.routes:
        corners = lay_out_route(r, ground(r.x, r.z))
        ends += [r.cells[0], r.cells[-1]]
        leg_of = [-1] + [i for i, (way, k, _) in enumerate(r.legs)   # the leg each centre cell is on
                         for _ in _line((0, 0), (WAYS[way][0] * k, WAYS[way][1] * k))]
        for i, (x, z) in enumerate(r.cells):
            j = max(i, 1)
            dx, dz = r.cells[j][0] - r.cells[j - 1][0], r.cells[j][1] - r.cells[j - 1][1]
            for k in range(-lo, half + 1):
                c, d = (x - k * dz, z + k * dx), abs(2 * k - even)   # twice the distance out from the middle
                if d < off.get(c, 99):
                    off[c], level[c], steep[c] = d, r.levels[i], r.steep[i]
                    tunnel[c] = leg_of[i] in r.tunnels
                    h, n_ = r.levels[i], len(r.levels)   # a stair faces up the flight
                    stepdir[c] = (dx, dz) if i and r.levels[i - 1] == h - 1 else \
                        (-dx, -dz) if i + 1 < n_ and r.levels[i + 1] == h - 1 else None
        for cx, cz in corners:
            i = r.cells.index((cx, cz))
            for a in range(-lo, half + 1):
                for b in range(-lo, half + 1):
                    c, d = (cx + a, cz + b), max(abs(2 * a - even), abs(2 * b - even))
                    if d < off.get(c, 99):
                        off[c], level[c], steep[c], stepdir[c] = d, r.levels[i], r.steep[i], None
                        tunnel[c] = False
    edge = {c for c, k in off.items() if k == paths.wide - 1 and paths.wide >= 3}
    cut_into(w, paths, off, level, tunnel, ground, (paths.edge or block))
    stair_of = STAIRS_FOR.get
    flight = {c for c in off if stepdir[c] and steep[c] and stair_of(paths.edge or block if c in edge else block)}
    for (x, z) in sorted(off):                           # paving and its steps: the building's; earth: the site's
        keep_out(x, z)
        h, blk = level[(x, z)], (paths.edge or block) if (x, z) in edge else block
        with site_ground():                              # earth under it, down to the ground: the site's
            for y in range(ground(x, z) - 1, h - 1):
                w.put(x, y, z, 'dirt')
        d = stepdir[(x, z)]
        if (x, z) in flight:                             # a flight: the top block a stair
            w.put(x, h - 1, z, stair_of(blk), facing=FACE[d], half='bottom')
            paths.steps[(x, z)] = 'stair'
            continue
        with natural(blk):
            w.put(x, h - 1, z, blk)
        up = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if level.get((x + a, z + b), -99) == h + 1 and (x + a, z + b) not in flight]
        if up and slab_of(blk):                          # a half step up to the next
            w.put(x, h, z, slab_of(blk), half='bottom')
            paths.steps[(x, z)] = 'slab'
    paths.heights = level
    paths.cells = sorted(set(paths.cells) | set(off))
    if paths.posts:
        _route_posts(w, paths, edge - flight, level)


FACE = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
HEADROOM = 3              # clear rows over a path in a tunnel


def cut_into(w, paths, off, level, tunnel, ground, block):
    """Where a path runs below the ground, cut the ground away over it:
    open to the sky, or in a tunnel `HEADROOM` rows high; where the cut
    leaves a strip a block wide between the path and a drop (a cliff's
    face), cut it down to a parapet a block high of the path's wall (or
    open, the floor the path's, at a tunnel's mouth)."""
    rail = (STAIRS_FOR.get(block) or '').replace('_stairs', '_wall')
    rail = rail if rail in PALETTE else block
    for (x, z) in sorted(off):
        h, g = level[(x, z)], ground(x, z)
        if h >= g:
            continue
        top = h + HEADROOM - 1 if tunnel[(x, z)] else g - 1
        w.clear(x, h, z, x, top, z)
        paths.cuts.append((x, z))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n, m = (x + a, z + b), (x + 2 * a, z + 2 * b)
            gn = ground(*n)
            if n in off or gn <= h or ground(*m) >= gn or n in paths.rails:
                continue
            if tunnel[(x, z)]:                          # the tunnel's mouth
                w.clear(n[0], h, n[1], n[0], h + HEADROOM - 1, n[1])
                w.put(n[0], h - 1, n[1], block)
            else:                                       # a parapet on the face
                w.clear(n[0], h, n[1], n[0], gn - 1, n[1])
                w.put(n[0], h, n[1], rail)
            paths.rails.append(n)


def slab_of(block):
    """The block's slab, or '' when the game has none."""
    stairs = STAIRS_FOR.get(block, '')
    slab = stairs.replace('_stairs', '_slab') if stairs else ''
    return slab if slab in PALETTE else ''


def meetings(routes):
    """Where a path starts or ends on another -> {(x, z): (kind, branch)}:
    'cross' where four ways meet, 'tee' where three, its branch the way the
    third leaves (dx, dz)."""
    out = {}
    for r in routes:
        for end, nxt in ((r.cells[0], r.cells[1]), (r.cells[-1], r.cells[-2])):
            arms = sum(2 if c in o.cells[1:-1] else (o.cells[0] == c) + (o.cells[-1] == c)
                       for o in routes for c in [end])
            if arms >= 3 and end not in out:
                out[end] = ('cross' if arms >= 4 else 'tee', (nxt[0] - end[0], nxt[1] - end[1]))
    return out


def _route_posts(w, paths, edge, level):
    """Lantern posts on a route's edge rows: at each crossing on the inner
    corners of its edge rows, at a tee either side of its branch's mouth and
    one across from it; then a pair where a route's centre crosses a line
    every so many blocks (x for a leg mostly across, z for one mostly back,
    a diagonal's x), none within 4 of where paths meet, nor within 2 of
    another post; none on stairs."""
    every, half = paths.posts, paths.wide // 2
    meets = meetings(paths.routes)
    posts = set(paths.lanterns)

    def post(q):
        h = level[q]
        w.fill(q[0], h, q[1], q[0], h + POST_ROWS - 1, q[1], paths.post_block)
        w.put(q[0], h + POST_ROWS, q[1], 'lantern')
        posts.add(q)
        paths.lanterns.append(q)
    for (cx, cz), (kind, (bx, bz)) in sorted(meets.items()):
        if kind == 'cross':
            corners = [(cx + i * half, cz + k * half) for i in (-1, 1) for k in (-1, 1)]
        else:
            px, pz = -bz, bx
            corners = [(cx + bx * half + t * px * half, cz + bz * half + t * pz * half) for t in (-1, 1)] + \
                [(cx - bx * half, cz - bz * half)]
        for q in corners:
            if q in edge and q not in posts:
                post(q)
    for r in paths.routes:
        a = (r.x, r.z)
        for way, k, _ in r.legs:
            dx, dz = WAYS[way]
            b = (a[0] + dx * k, a[1] + dz * k)
            axis = 0 if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 1
            seen = set()
            for c in [a] + _line(a, b):
                v = c[axis]
                if v % every or v in seen:
                    continue
                seen.add(v)
                if any(max(abs(c[0] - m[0]), abs(c[1] - m[1])) <= half + 2 for m in meets):
                    continue
                for s in (-1, 1):
                    for t in range(1, half + 1):
                        q = (c[0] + (s * t if axis == 1 else 0), c[1] + (s * t if axis == 0 else 0))
                        if q in edge:
                            if all(max(abs(q[0] - o[0]), abs(q[1] - o[1])) > 2 for o in posts):
                                post(q)
                            break
            a = b


# ------------------------------------------------------------------ flower beds
FLOWERS = 'flowers: 3 from left, 3 from front, 10 wide, 8 deep, dandelion, poppy, cornflower, 2 each'


@dataclass
class Flowers:
    """A `flowers:` line: a bed of flowers on every free grass block of a rectangle."""
    x: int
    z: int
    wide: int
    deep: int
    kinds: tuple          # the flowers, in turn
    each: int = 1         # blocks of each kind before the next
    cells: list = field(default_factory=list)   # (x, z) of each flower, set when planted


def read_flowers(src, n, value):
    """'3 from left, 3 from front, 10 wide, 8 deep, dandelion, poppy, 2 each' -> Flowers."""
    at, size, kinds, each = {}, {}, [], 1
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:at )?' + FROM, p):
            at[m[2]] = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep)', p):
            size[m[2]] = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? (?:each|of each|a kind|of a kind)', p):
            each = int(m[1])
        else:
            for word in re.split(r'\s+and\s+', p):
                name = _block(src, n, word)
                if PALETTE[name].shape != 'cross':
                    _err(src, n, f"'{word}' is not a flower: a bed is of flowers, like '{FLOWERS}'")
                kinds.append(name)
    if set(at) != {'left', 'front'} or set(size) != {'wide', 'deep'}:
        _err(src, n, f"say where the bed is, from the left and the front, and how wide and deep, like '{FLOWERS}'")
    if not kinds:
        _err(src, n, f"say which flowers, in turn, like '{FLOWERS}'")
    if each < 1:
        _err(src, n, "each kind fills a block at least")
    return Flowers(at['left'], at['front'], size['wide'], size['deep'], tuple(kinds), each)


def plant_flowers(w, site, beds, ground, level, fail):
    """Each bed (Flowers): a flower on every block of its rectangle, row by
    row from the front and left to right, whose ground is grass (`ground`:
    the yard's; `level(site, x, z)` the walking row) and with nothing
    standing on it, the kinds in turn, `each`
    blocks of a kind; a later bed carries the turn on where the last
    left off (one mix across the beds)."""
    n = 0
    for key, bed in beds:
        if bed.x < 0 or bed.z < 0 or bed.x + bed.wide > site.width or bed.z + bed.deep > site.depth:
            fail(key, f"the bed runs off the site ({site.width} x {site.depth}): move it, or make it smaller")
        for z in range(bed.z, bed.z + bed.deep):
            for x in range(bed.x, bed.x + bed.wide):
                y = level(site, x, z)
                under = w.get(x, y - 1, z)
                if w.get(x, y, z) is not None or under is None or under.name != ground:
                    continue
                w.put(x, y, z, bed.kinds[(n // bed.each) % len(bed.kinds)])
                bed.cells.append((x, z))
                n += 1
        if not bed.cells:
            fail(key, "there is no free grass in the bed: move it")
