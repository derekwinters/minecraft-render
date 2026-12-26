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

`pens: 9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the
left` stands fenced pens one behind the other, each 9 wide inside, the
first 7 deep, then 11, then 19, sharing the fence between two; the fence's
front-left corner there; each pen's gate in its left fence at its front
row (`on the right`, or `at the front`: in the middle of its front fence).
The fence is the yard's (`oak fence` names it), the gates of its wood.

`paths: 5 wide, across 8 from front, back 20 from left` lays straight
paths across the yard (left to right, inside its edge, their front row 8
from the site's front) and back (front to back, their left column 20 from
the site's left), each 5 wide, of the yard's path block or the one named
(`polished andesite`); `stone brick edges` makes their outer rows of that
block, and `lantern posts every 10` stands a pair of posts with a lantern
on top on the edges, one each side, every 10 blocks along, counted from
the site's edge (the posts 2 rows of oak fence, or `stone brick wall
lantern posts every 10`).
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from .reading import _block, _err, _phrases

PLOTS = 'plots: 2 wide, 8 deep, 3 from left, 4 from front, wheat, carrots, potatoes'
PENS = 'pens: 9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the left'
PATHS = 'paths: 5 wide, across 8 from front, back 20 from left'
CROPS = {                 # a crop: (the ground it grows on, its rows, only on every other block)
    'wheat': ('farmland', 1, False), 'carrots': ('farmland', 1, False), 'potatoes': ('farmland', 1, False),
    'beetroots': ('farmland', 1, False), 'torchflower': ('farmland', 1, False),
    'pitcher_plant': ('farmland', 2, False), 'pumpkin_stem': ('farmland', 1, True),
    'melon_stem': ('farmland', 1, True), 'sugar_cane': ('sand', 3, False), 'cactus': ('sand', 1, True),
    'nether_wart': ('soul_sand', 1, False), 'red_mushroom': ('podzol', 1, False),
    'brown_mushroom': ('podzol', 1, False), 'bamboo': ('dirt', 8, False), 'sweet_berry_bush': ('dirt', 1, False),
}
CROP_NAMES = {'pumpkin': 'pumpkin_stem', 'pumpkins': 'pumpkin_stem', 'melon': 'melon_stem', 'melons': 'melon_stem',
              'beetroot': 'beetroots', 'carrot': 'carrots', 'potato': 'potatoes', 'mushrooms': 'red_mushroom',
              'sweet berries': 'sweet_berry_bush', 'berries': 'sweet_berry_bush', 'cane': 'sugar_cane',
              'pitcher plants': 'pitcher_plant'}
POST_ROWS = 2             # a lantern post's rows under its lantern
POST_BLOCK = 'oak_fence'  # a lantern post's block when the line names none
FROM = r'(\d+)(?: blocks?)? from (?:the )?(left|front)(?: edge)?'


@dataclass
class Plots:
    """A strip of crop plots, each `wide` x `deep`, in pairs round water."""
    wide: int
    deep: int
    x: int                # the strip's front-left corner, from the site's edges
    z: int
    crops: list           # each plot's crop, left to right
    path_every: int = 0   # a path a block wide after every so many plots; 0 none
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


# ------------------------------------------------------------------ reading
def _crop(src, n, words):
    name = CROP_NAMES.get(words, words)
    if name in CROPS:
        return name
    return _block(src, n, name)


def read_plots(src, n, value):
    """'2 wide, 8 deep, 3 from left, 4 from front, a path every 4 plots, wheat, carrots' -> Plots."""
    size, at, crops, every = {}, {}, [], 0
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|deep|long)', p):
            size[{'long': 'deep'}.get(m[2], m[2])] = int(m[1])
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
    return Plots(size['wide'], size['deep'], at.get('left', 0), at.get('front', 0), crops, every)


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


def read_paths(src, n, value):
    """'5 wide, polished andesite, stone brick edges, lantern posts every 10, across 8 from front, back 20 from left'."""
    pa = Paths(0, [], [])
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? wide', p):
            pa.wide = int(m[1])
        elif m := re.fullmatch(r'(?:one )?across(?: the yard)?,? (\d+)(?: blocks?)? from (?:the )?front', p):
            pa.across.append(int(m[1]))
        elif m := re.fullmatch(r'(?:one )?(?:back|front to back),? (\d+)(?: blocks?)? from (?:the )?left', p):
            pa.back.append(int(m[1]))
        elif m := re.fullmatch(r'(?:(.+?) )?lantern posts? every (\d+)', p):
            pa.posts, pa.post_block = int(m[2]), _block(src, n, m[1]) if m[1] else POST_BLOCK
        elif m := re.fullmatch(r'(?:(.+?) edges?|edges? of (.+))', p):
            pa.edge = _block(src, n, m[1] or m[2])
        else:
            name = '_'.join(p.split())
            pa.block = name + '_path' if name + '_path' in PALETTE else _block(src, n, p)
    if pa.wide < 1 or not (pa.across or pa.back):
        _err(src, n, f"say how wide the paths are and where each runs, like '{PATHS}'")
    if pa.posts and pa.posts < 2:
        _err(src, n, "lantern posts stand at least 2 apart")
    return pa


# ------------------------------------------------------------------ building
def build_plots(w, plots, path_block, keep_out):
    """The strip, left to right: each pair a plot, water, a plot; a path after every so many."""
    x, k, crops = plots.x, 0, plots.crops
    zs = range(plots.z, plots.z + plots.deep)

    def plot(i, x0):
        name = crops[i]
        ground, rows, sparse = CROPS.get(name, ('dirt', 1, False))
        plots.cells[i] = [(px, pz) for px in range(x0, x0 + plots.wide) for pz in zs]
        for px, pz in plots.cells[i]:
            keep_out(px, pz)
            w.put(px, -1, pz, ground)
            if sparse and (px - x0 + pz - plots.z) % 2:
                if ground == 'farmland':
                    w.put(px, -1, pz, 'dirt')       # free dirt for the fruit to grow on
                continue
            for y in range(rows):
                w.put(px, y, pz, name, **({'half': 'upper'} if y and name == 'pitcher_plant' else {}))

    def column(kind, x0):
        for pz in zs:
            keep_out(x0, pz)
            w.put(x0, -1, pz, 'water' if kind == 'water' else path_block)
            (plots.water if kind == 'water' else plots.paths).append((x0, pz))

    while k < len(crops):
        if k and plots.path_every and k % plots.path_every == 0:
            column('path', x)
            x += 1
        if k + 1 < len(crops):                          # a pair round its water
            plot(k, x)
            column('water', x + plots.wide)
            plot(k + 1, x + plots.wide + 1)
            x, k = x + 2 * plots.wide + 1, k + 2
        else:                                           # a lone plot, its water on its left
            column('water', x)
            plot(k, x + 1)
            x, k = x + plots.wide + 1, k + 1
    return x - 1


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
    runs = [(range(lo, xe + 1), range(z, z + paths.wide), 'x') for z in paths.across] + \
           [(range(x, x + paths.wide), range(lo, ze + 1), 'z') for x in paths.back]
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
    for x, z in sorted(cells):
        edge = (x, z) in edges and (x, z) not in crossing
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
