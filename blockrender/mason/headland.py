"""The word `headland:`: the site's ground as a rocky sea cliff with a point
of land standing out into the sea, in place of the flat grass.

    headland: 39 wide, 35 deep, cliff 7 high, land 14 deep at the back,
              point 21 wide 13 out at 8 from left with chamfers of 3,
              sea 2 deep on gravel, stone then andesite then cobblestone at 66 and 86 percent,
              faces recessed 12 percent, seed 11 placed at -16 70 -21
              boulder at 6 12 2 high, boulder at 9 7 1 high, oak tree at 5 27, oak tree at 11 31

Any building may stand on it: the clifftop is the site's ground, its grass
at y -1 with a row of dirt under it, y 0 the walking level, as on flat
grass. The land runs the whole width (`39 wide`) along the back of the site
(`14 deep at the back`, of a site `35 deep` from the front), its face a
cliff `7 high` from the sea's surface to the walking level; the `point`
stands out of the cliff's foot of land toward the front, `21 wide` and `13
out`, `8 from left`, its front corners cut back (`chamfers of 3`: a cell
stays when its distance in from the nearer side plus its distance back from
the point's front is 3 or more). In front of the land and round the point
lies the sea, `2 deep` over a bed of gravel, its surface a row under the
cliff's foot.

The rock under the grass and dirt down to the bed is the first block, the
second or the third (`stone then andesite then cobblestone at 66 and 86
percent`: a cell is the first where its number is under 0.66, the second
under 0.86, else the third), each cell's number a hash of its place and the
`seed`; `faces recessed 12 percent` takes that share of the cells on the
cliff's open faces (above the sea and under the top three rows) back one
block, by a second hash. `placed at -16 70 -21` fixes the hash to the world:
the site's front-left corner, at the walking level, is that place, so the
same rock comes out wherever the file puts its corner (left out: 0 0 0).

`boulder at 6 12 2 high` sets a rock in the sea at (6, 12) counted from
the site's front-left corner, 2 rows high with its top at the surface, its
rows the third rock and the second in turn. `oak tree at 5 27` grows a
broadleaf tree on the clifftop there (a trunk 4 to 6 tall by its seed,
ragged leaf layers), the trees' seeds 1, 2, 3 ... in the order named.

In the YAML form:

    headland:
      wide: 39
      deep: 35
      cliff: 7
      land: 14
      point: {wide: 21, out: 13, left: 8, chamfers: 3}
      sea: {deep: 2, bed: gravel}
      rock: {blocks: [stone, andesite, cobblestone], at: [66, 86]}
      faces recessed: 12
      seed: {seed: 11, at: -16 70 -21}
      boulders: [{left: 6, front: 12, high: 2}, {left: 9, front: 7, high: 1}]
      trees: [{wood: oak, left: 5, front: 27}, {wood: oak, left: 11, front: 31}]
"""
import re
import zlib
from dataclasses import dataclass, field

from .reading import _block, _err, _phrases

EXAMPLE = 'headland: 39 wide, 35 deep, cliff 7 high, land 14 deep at the back'
SOIL = 'dirt'
GRASS = 'grass_block'


@dataclass
class Headland:
    wide: int = 0
    deep: int = 0
    cliff: int = 0
    land: int = 0
    point: tuple = ()         # (x0, wide, out, chamfer)
    water: int = 2
    bed: str = 'gravel'
    rock: tuple = ('stone', 'andesite', 'cobblestone')
    cuts: tuple = (0.66, 0.86)
    recess: float = 0.0
    seed: int = 0
    world: tuple = (0, 0, 0)  # the site's front-left corner at the walking level, in the hash's frame
    boulders: list = field(default_factory=list)   # [(x, z, high)]
    trees: list = field(default_factory=list)      # [(x, z, seed, wood)]


def _ns(s):
    return [int(k) for k in re.findall(r'-?\d+', s)]


def read_headland(src, n, value):
    h = Headland()
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        if g := re.fullmatch(r'(\d+) wide', p):
            h.wide = int(g[1])
        elif g := re.fullmatch(r'(\d+) deep', p):
            h.deep = int(g[1])
        elif g := re.fullmatch(r'cliff (\d+) (?:high|tall)', p):
            h.cliff = int(g[1])
        elif g := re.fullmatch(r'land (\d+) deep at the back', p):
            h.land = int(g[1])
        elif g := re.fullmatch(r'point (\d+) wide (\d+) out at (\d+) from left with chamfers of (\d+)', p):
            h.point = (int(g[3]), int(g[1]), int(g[2]), int(g[4]))
        elif g := re.fullmatch(r'sea (\d+) deep on (.+)', p):
            h.water, h.bed = int(g[1]), _block(src, n, g[2])
        elif g := re.fullmatch(r'(.+?) then (.+?) then (.+?) at (\d+) and (\d+) percent', p):
            h.rock = tuple(_block(src, n, g[k]) for k in (1, 2, 3))
            h.cuts = (int(g[4]) / 100, int(g[5]) / 100)
        elif g := re.fullmatch(r'faces recessed (\d+) percent', p):
            h.recess = int(g[1]) / 100
        elif g := re.fullmatch(r'seed (\d+)(?: placed at (-?\d+) (-?\d+) (-?\d+))?', p):
            h.seed = int(g[1])
            if g[2] is not None:
                h.world = (int(g[2]), int(g[3]), int(g[4]))
        elif g := re.fullmatch(r'boulder at (\d+) (\d+) (\d+) high', p):
            h.boulders.append((int(g[1]), int(g[2]), int(g[3])))
        elif g := re.fullmatch(r'(.+?) tree at (\d+) (\d+)', p):
            h.trees.append((int(g[2]), int(g[3]), len(h.trees) + 1, g[1].replace(' ', '_')))
        else:
            _err(src, n, f"'{p}' is not part of a headland: write it like '{EXAMPLE}'")
    if not (h.wide and h.deep and h.cliff and h.land):
        _err(src, n, f"say how wide and deep it is, how high the cliff and how deep the land, like '{EXAMPLE}'")
    if h.land > h.deep:
        _err(src, n, f"the land is part of the site: at most {h.deep} deep")
    return h


def _hash(h, x, y, z, salt=''):
    """A number in [0, 1) for a cell, from its place in the world and the seed."""
    wx, wy, wz = x + h.world[0], y + h.world[1], z + h.world[2]
    return (zlib.crc32(f'{(wx, wy, wz)}{salt}{h.seed}'.encode()) % 10000) / 10000.0


def cells(h):
    """The ground's cells (x, z): the land at the back and the point."""
    z_land = h.deep - h.land
    land = {(x, z) for x in range(h.wide) for z in range(z_land, h.deep)}
    point = set()
    if h.point:
        x0, wide, out, ch = h.point
        z0 = z_land - out
        for x in range(x0, x0 + wide):
            for z in range(z0, z_land):
                if min(x - x0, x0 + wide - 1 - x) + (z - z0) >= ch:
                    point.add((x, z))
    return land | point


def build_headland(w, h):
    """Lay the rock, soil, grass, sea, boulders and trees."""
    ground = cells(h)
    surface = -h.cliff                                   # the sea's surface: its top water at surface - 1
    bed = surface - h.water - 1
    for x, z in ground:
        for y in range(bed, 0):
            if y == -1:
                w.put(x, y, z, GRASS)
            elif y == -2:
                w.put(x, y, z, SOIL)
            else:
                r = _hash(h, x, y, z)
                w.put(x, y, z, h.rock[0] if r < h.cuts[0] else h.rock[1] if r < h.cuts[1] else h.rock[2])
    for x in range(h.wide):
        for z in range(h.deep - h.land):
            if (x, z) in ground:
                continue
            w.put(x, bed, z, h.bed)
            for y in range(bed + 1, surface):
                w.put(x, y, z, 'water')
    for x, z in ground:                                  # the open faces, a few cells recessed
        if all((x + dx, z + dz) in ground for dx, dz in ((1, 0), (-1, 0), (0, -1))):
            continue
        for y in range(surface + 1, -3):
            if _hash(h, x, y, z, salt='face') < h.recess:
                w.remove(x, y, z)
    for x, z, high in h.boulders:
        for y in range(surface - high, surface):
            w.put(x, y, z, h.rock[2] if (x + h.world[0] + y + h.world[1]) % 2 else h.rock[1])
    for x, z, seed, wood in h.trees:
        tree(w, h, x, z, seed, wood)


def tree(w, h, x, z, seed, wood):
    """castlekit's broadleaf tree on the walking level, its leaf pattern by
    the world's place and the seed."""
    log, leaves = f'{wood}_log', f'{wood}_leaves'
    tall = 4 + (seed * 2654435761 >> 7) % 3
    for y in range(tall):
        w.put(x, y, z, log)
    ox, oy, oz = h.world
    for dy in range(tall - 3, tall + 1):
        r = 2 if dy < tall - 1 else 1
        for lx in range(x - r, x + r + 1):
            for lz in range(z - r, z + r + 1):
                if abs(lx - x) == r and abs(lz - z) == r and r > 0:
                    if r == 1 or ((lx + ox) * 7 + (lz + oz) * 13 + dy + oy + seed) % 3:
                        continue
                if w.get(lx, dy, lz) is None:
                    w.put(lx, dy, lz, leaves)
