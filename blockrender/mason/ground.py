"""The word `ground:`: ground that isn't flat, a cliff and water.

`ground: cliff 7 high, 16 back from the front, water 3 deep in front`
raises the site's ground 7 blocks at 16 back from its front edge: rock
from the bottom up (the cliff's block, stone, or one named, `andesite
cliff`), a row of earth under the grass on top, its face the row at
z = 16. In front of the face the ground is low, and with `water 3 deep
in front` it is water 3 blocks deep on a gravel bed. Left out, the site
is one flat layer of grass, as before.

Every building, yard part and path stands on the ground where it is:
`level(site, x, z)` is the walking level there. The house's level is
y = 0, so a house on the clifftop builds as it does on a flat site and
the low ground in front is 7 below it; with no house, the low ground in
front is y = 0. A building stands on one level: Mason says so when its
box runs over the cliff's edge.

How it is built: the site is first built flat, as it always was; then
`reshape` sets the ground's blocks (and the yard's fence, laid on it)
each on its column's level, under the buildings where they stand, and
lays the rock, earth and water under them. Yard parts after that are laid
on the ground where they are (`on_ground`).
"""
import re
from dataclasses import dataclass

from ..world import World
from .reading import _block, _err, _phrases

GROUND = 'ground: cliff 7 high, 16 back from the front, water 3 deep in front'
EARTH_ROWS = 1            # a row of dirt under the grass on the clifftop (the Python dock's soil)
BED = 'gravel'            # under the water
EARTH = 'dirt'


@dataclass
class Ground:
    """A cliff `cliff` high whose face is the row `back` from the site's
    front, the ground in front of it low, with water `water` deep there
    (0: dry). `datum`: the height y = 0 stands at (the house's ground),
    set when the house is placed."""
    cliff: int
    back: int
    water: int = 0
    block: str = 'stone'
    datum: int = 0

    def height(self, x, z):
        """The ground's walking level at (x, z), the low ground's 0."""
        return self.cliff if z >= self.back else 0

    def wet(self, x, z):
        """Is (x, z) water?"""
        return bool(self.water) and z < self.back


def level(site, x, z):
    """The walking level at (x, z): the top of the ground there, the
    house's ground y = 0 (0 everywhere on a flat site)."""
    g = getattr(site, 'ground', None)
    return g.height(x, z) - g.datum if g else 0


# ------------------------------------------------------------------ reading
def read_ground(src, n, value):
    """'cliff 7 high, 16 back from the front, water 3 deep in front' -> a Ground."""
    cliff = back = None
    water, block = 0, 'stone'
    for p in _phrases(value.replace(';', ',')):
        if m := re.fullmatch(r'(?:a )?(?:(.+?) )?cliff,? (\d+)(?: blocks?)? (?:high|tall)', p):
            cliff = int(m[2])
            block = _block(src, n, m[1]) if m[1] else block
        elif m := re.fullmatch(r'(?:its face |the face )?(\d+)(?: blocks?)? (?:back )?from (?:the )?front', p):
            back = int(m[1])
        elif m := re.fullmatch(r'water,? (\d+)(?: blocks?)? deep(?: in front)?', p):
            water = int(m[1])
        else:
            _err(src, n, f"'{p}' is not a part of the ground: write it like '{GROUND}'")
    if not cliff or back is None:
        _err(src, n, f"say how high the cliff is and how far back its face stands, like '{GROUND}'")
    if back < 1:
        _err(src, n, "the cliff's face stands at least 1 back from the front, so there is ground in front of it")
    return Ground(cliff, back, water, block)


# ------------------------------------------------------------------ laying out
def check_level(src, n, site, boxes, what):
    """Every column under a building (`boxes`: (x0, x1, z0, z1) each)
    stands on one level, on dry ground -> that height."""
    g = site.ground
    heights = {g.height(x, z) for x0, x1, z0, z1 in boxes for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    if len(heights) > 1:
        _err(src, n, f"the {what} stands across the cliff's edge (its face is {g.back} from the front): "
                     f"move it all onto the clifftop or all in front")
    wet = [(x, z) for x0, x1, z0, z1 in boxes for x in (x0, x1) for z in (z0, z1) if g.wet(x, z)]
    if wet:
        _err(src, n, f"the {what} stands in the water (at x = {wet[0][0]}, z = {wet[0][1]}): move it onto the "
                     f"clifftop, {g.back} or more from the front")
    return heights.pop()


# ------------------------------------------------------------------ building
def lay_land(w, site):
    """Under each column's top: the cliff's rock with earth under its
    grass, or the water on its bed. The top itself is the flat site's,
    set on its level by `reshape`."""
    g = site.ground
    bottom = -g.water - 1 - g.datum                     # the bed's row, or the low ground's top
    for x in range(site.width):
        for z in range(site.depth):
            top = g.height(x, z) - g.datum - 1          # the grass's row
            if g.wet(x, z):
                w.put(x, bottom, z, BED)
                w.fill(x, bottom + 1, z, x, top, z, 'water')
            elif top > bottom:
                earth = max(bottom, top - EARTH_ROWS)
                if earth > bottom:
                    w.fill(x, bottom, z, x, earth - 1, z, g.block)
                w.fill(x, earth, z, x, top - 1, z, EARTH)


def reshape(w, site, flat, before):
    """Set a site built flat on its ground: each block of the flat ground
    (`flat`, as laid, with the yard's lane and paths) on its column's
    level, but none on water; each block laid after the buildings (in
    `w` but not in `before`: the yard's fence) on its column's level too,
    none on water;
    each building's block where it is, the building on the level y = 0
    stands at. A ground block a building dug out (a cellar) stays dug.
    The rock, earth and water go under the ground's top."""
    g, new = site.ground, World()
    lay_land(new, site)
    for (x, y, z), blk in flat.items():
        if g.wet(x, z):
            continue
        up = level(site, x, z)
        if w.blocks.get((x, y, z)) is blk:
            new.blocks[(x, y + up, z)] = blk
        elif (x, y, z) not in w.blocks:                 # dug out by a building
            new.remove(x, y + up, z)
    for (x, y, z), blk in w.blocks.items():
        if flat.get((x, y, z)) is blk:
            continue
        if before.get((x, y, z)) is blk:                # a building's
            new.blocks[(x, y, z)] = blk
        elif not g.wet(x, z):                           # the fence ends at the water's edge
            new.blocks[(x, y + level(site, x, z), z)] = blk
    w.blocks = new.blocks


def on_ground(w, site, build):
    """Run `build` (which lays blocks on a flat site, ground at y = -1)
    and set what it lays on the ground where it is, each column on its
    level -> what `build` returns. On a flat site it builds in `w` as is."""
    if not getattr(site, 'ground', None):
        return build(w)
    flat = World()
    out = build(flat)
    for (x, y, z), blk in flat.items():
        w.blocks[(x, y + level(site, x, z), z)] = blk
    return out
