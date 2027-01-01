"""The word `ground:`: ground that isn't flat, a cliff and water, or a river.

`ground: cliff 7 high, 16 back from the front, water 3 deep in front`
raises the site's ground 7 blocks at 16 back from its front edge: rock
from the bottom up (the cliff's block, stone, or one named, `andesite
cliff`), a row of earth under the grass on top, its face the row at
z = 16. In front of the face the ground is low, and with `water 3 deep
in front` it is water 3 blocks deep on a gravel bed. Left out, the site
is one flat layer of grass, as before.

`ground: river 33 wide, 3 deep, banks 7 high` runs a river across the
site front to back instead: a channel 33 wide along x, water 3 deep in it
on a gravel bed (`sand bed` for another block), and a bank either side 7
high, rock under two rows of earth and the grass, its face sheer, or
`sloping` a block up for every block back from the water's edge. The
river lies under a bridge's middle (or the site's middle), or `22 from
left` puts its left edge there. y = 0 is the water's surface, so a
bridge's walking level is its height over the water; a bridge stands on
the riverbed, its ends on the banks.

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

from ..world import World, site_ground
from .reading import _block, _err, _phrases

GROUND = 'ground: cliff 7 high, 16 back from the front, water 3 deep in front'
RIVER = 'ground: river 33 wide, 3 deep, banks 7 high'
EARTH_ROWS = 1            # a row of dirt under the grass on the clifftop (the Python dock's soil)
BANK_EARTH_ROWS = 2       # two rows of dirt under the grass on a river's banks (both Python bridges' banks)
BED = 'gravel'            # under the water
EARTH = 'dirt'


@dataclass
class Ground:
    """A cliff `cliff` high whose face is the row `back` from the site's
    front, the ground in front of it low, with water `water` deep there
    (0: dry); or a river `river` wide along x from x = `left`, running
    front to back, water `water` deep in it, its banks `banks` high either
    side, `sloping` 1:1 up from the water's edge or sheer. `bed`: the
    block under the water. `datum`: the height y = 0 stands at (the
    house's ground; a bridge's, the water's), set when the house is placed."""
    cliff: int = 0
    back: int = 0
    water: int = 0
    block: str = 'stone'
    datum: int = 0
    river: int = 0
    left: int = None      # the river's left edge, set when laid out unless said
    banks: int = 0
    sloping: bool = False
    bed: str = BED
    dry: bool = False     # a river's channel dry: a gully, grass on earth where the water would be

    @property
    def right(self):
        """A river's right edge."""
        return self.left + self.river - 1

    @property
    def earth(self):
        """Rows of earth under the grass."""
        return BANK_EARTH_ROWS if self.river else EARTH_ROWS

    def height(self, x, z):
        """The ground's walking level at (x, z), the low ground's (the water's) 0."""
        if self.river:
            back = self.left - 1 - x if x < self.left else x - self.right - 1 if x > self.right else None
            return 0 if back is None else min(back, self.banks) if self.sloping else self.banks
        return self.cliff if z >= self.back else 0

    def wet(self, x, z):
        """Is (x, z) water?"""
        if self.river:
            return self.left <= x <= self.right
        return bool(self.water) and z < self.back


def level(site, x, z):
    """The walking level at (x, z): the top of the ground there, the
    house's ground y = 0 (0 everywhere on a flat site)."""
    g = getattr(site, 'ground', None)
    return g.height(x, z) - g.datum if g else 0


# ------------------------------------------------------------------ reading
def read_ground(src, n, value):
    """'cliff 7 high, 16 back from the front, water 3 deep in front' or
    'river 33 wide, 3 deep, banks 7 high, sloping' -> a Ground."""
    cliff = back = river = left = None
    water, block, banks, sloping, bed, dry = 0, 'stone', None, False, BED, False
    for p in _phrases(value.replace(';', ',')):
        if p in ('dry', 'dry bed', 'a dry gully', 'gully', 'dry gully', 'no water'):
            dry = True
        elif m := re.fullmatch(r'(?:a )?river,? (\d+)(?: blocks?)? wide', p):
            river = int(m[1])
        elif m := re.fullmatch(r'(?:its |the )?(?:(sloping|sheer) )?(?:(.+?) )?banks,? (\d+)(?: blocks?)? (?:high|tall)'
                               r'(?:,? (sloping|sheer))?', p):
            banks, sloping = int(m[3]), sloping or 'sloping' in (m[1], m[4])
            block = _block(src, n, m[2]) if m[2] else block
        elif p in ('sloping', 'sloping banks', 'the banks sloping', 'banks sloping'):
            sloping = True
        elif m := re.fullmatch(r'(?:its left edge |its left bank )?(\d+)(?: blocks?)? from (?:the )?left', p):
            left = int(m[1])
        elif m := re.fullmatch(r'(?:on )?(?:a |an )?(.+?) bed|bed of (.+)', p):
            bed = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(?:a )?(?:(.+?) )?cliff,? (\d+)(?: blocks?)? (?:high|tall)', p):
            cliff = int(m[2])
            block = _block(src, n, m[1]) if m[1] else block
        elif m := re.fullmatch(r'(?:its face |the face )?(\d+)(?: blocks?)? (?:back )?from (?:the )?front', p):
            back = int(m[1])
        elif m := re.fullmatch(r'(?:water,? )?(\d+)(?: blocks?)? deep(?: in front)?', p):
            water = int(m[1])
        else:
            _err(src, n, f"'{p}' is not a part of the ground: write it like '{GROUND}' or '{RIVER}'")
    if river is not None:
        if cliff or back is not None:
            _err(src, n, f"the ground is a cliff or a river, not both: keep one, like '{GROUND}' or '{RIVER}'")
        if not river or not water or not banks:
            _err(src, n, f"say how wide the river is, how deep its water and how high its banks, like '{RIVER}'")
        return Ground(water=water, block=block, river=river, left=left, banks=banks, sloping=sloping, bed=bed,
                      dry=dry)
    if dry:
        _err(src, n, f"'dry' is a river's channel with no water, a gully: write it like '{RIVER}, dry'")
    if left is not None or sloping or banks:
        _err(src, n, f"'from left', 'banks' and 'sloping' are a river's: write it like '{RIVER}'")
    if not cliff or back is None:
        _err(src, n, f"say how high the cliff is and how far back its face stands, like '{GROUND}'")
    if back < 1:
        _err(src, n, "the cliff's face stands at least 1 back from the front, so there is ground in front of it")
    return Ground(cliff, back, water, block, bed=bed)


# ------------------------------------------------------------------ laying out
def check_level(src, n, site, boxes, what):
    """Every column under a building (`boxes`: (x0, x1, z0, z1) each)
    stands on one level, on dry ground -> that height."""
    g = site.ground
    heights = {g.height(x, z) for x0, x1, z0, z1 in boxes for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    wet = [(x, z) for x0, x1, z0, z1 in boxes for x in (x0, x1) for z in (z0, z1) if g.wet(x, z)]
    if g.river and (len(heights) > 1 or wet):
        _err(src, n, f"the {what} stands " + ("in the river" if wet else "on the slope of a bank" if g.sloping and
                     g.banks in heights else "across the river's edge") + f" (x {g.left} to {g.right}): move it "
                     f"onto a bank, where it is level, or make it a bridge")
    if len(heights) > 1:
        _err(src, n, f"the {what} stands across the cliff's edge (its face is {g.back} from the front): "
                     f"move it all onto the clifftop or all in front")
    if wet:
        _err(src, n, f"the {what} stands in the water (at x = {wet[0][0]}, z = {wet[0][1]}): move it onto the "
                     f"clifftop, {g.back} or more from the front")
    return heights.pop()


def place_river(src, n, site, bridge=None):
    """Where a river lies, unless its line says: under the bridge's
    middle (`bridge`: the deck's box), or the site's. It runs on the site,
    a bank's column at least each side, and under a bridge between its
    ends, so the ends stand on the banks."""
    g = site.ground
    if g.left is None:
        x0, wide = (bridge.x0, bridge.width) if bridge else (0, site.width)
        g.left = x0 + (wide - g.river) // 2
    if g.left < 1 or g.right > site.width - 2:
        _err(src, n, f"the river (x {g.left} to {g.right}) runs off the site, {site.width} wide: leave a bank "
                     f"each side, make it narrower or move it")
    if bridge and not bridge.x0 < g.left <= g.right < bridge.x1:
        _err(src, n, f"the bridge (x {bridge.x0} to {bridge.x1}) doesn't cross the river (x {g.left} to "
                     f"{g.right}): make it longer than the river, an end on each bank")


# ------------------------------------------------------------------ building
def lay_land(w, site):
    """Under each column's top: the cliff's (or bank's) rock with earth
    under its grass, or the water on its bed. The top itself is the flat site's,
    set on its level by `reshape`."""
    g = site.ground
    with site_ground():
        bottom = -g.water - 1 - g.datum                     # the bed's row, or the low ground's top
        for x in range(site.width):
            for z in range(site.depth):
                top = g.height(x, z) - g.datum - 1          # the grass's row
                if g.wet(x, z) and g.dry:                   # a gully: grass on earth, at the water's bottom row
                    w.put(x, bottom, z, EARTH)
                    w.put(x, bottom + 1, z, 'grass_block')
                elif g.wet(x, z):
                    w.put(x, bottom, z, g.bed)
                    w.fill(x, bottom + 1, z, x, top, z, 'water')
                elif top > bottom:
                    earth = max(bottom, top - g.earth)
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
