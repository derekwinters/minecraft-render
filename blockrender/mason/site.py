"""The words `site:` and `at:`: the plot, and where the house stands on it.

`site: 2x1 chunks` is a plot of grass 2 chunks across and 1 back (a chunk
is 16 x 16 blocks); left out, it is one chunk. `at: 2 from left, 3 from
front` puts the house's front-left corner there; left out (or `at:
middle`), the house stands in the middle of the plot. The house must fit:
Mason says so when the box runs off the plot.

The site's ground is the block layer y = -1, with earth under the grass
as deep as a sunk box or a cellar needs.
"""
import re
from dataclasses import dataclass

from .reading import _err, _phrases

CHUNK = 16                    # blocks along one side of a Minecraft chunk
GROUND = 'grass_block'        # the site's ground
EARTH = 'dirt'                # under the ground, as deep as a sunk box needs


@dataclass
class Site:
    width: int            # in blocks: chunks across x 16
    depth: int


# ------------------------------------------------------------------ reading
def read_site(src, n, value):
    """'1x1 chunks' -> a Site."""
    m = re.fullmatch(r'(\d+)\s*x\s*(\d+)\s+chunks?', value)
    if not m and re.search(r'\bin from the (?:site.s |plot.s )?edges?\b', value):
        _err(src, n, "how far in the yard stands goes on the yard line: write it like "
                     "'yard: grass, 2 in from the edge, oak fence'")
    if not m:
        _err(src, n, f"site should look like '1x1 chunks', not '{value}'")
    return Site(int(m[1]) * CHUNK, int(m[2]) * CHUNK)


BESIDE = (r"(?:on the )?(right|left) of the house|(behind) the house|against the house'?s? (right|left|back) wall"
          r"|beside the house,? (?:on the )?(right|left)|at the back of the house")


ON_ROOF = r"on (?:the |top of the )?(?:house'?s? )?(?:flat )?(?:roof|deck)(?:'?s deck| deck)?|on top of the house"


def read_at(src, n, value):
    """'4 from left, 5 from front' -> (4, 5); 'middle' -> None (centred);
    for a second building, 'right of the house' -> 'right': against that
    wall of the house, sharing it; 'on the roof' -> 'roof': on the house's
    flat roof, in the middle of its deck."""
    if value in ('middle', 'centre', 'center'):
        return None
    if re.fullmatch(ON_ROOF, value):                    # 'on the roof': on the house's deck
        return 'roof'
    if m := re.fullmatch(BESIDE, value):
        side = next(filter(None, m.groups()), 'back')
        return {'behind': 'back'}.get(side, side)
    spot = {}
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)\s+from\s+(left|front)', p)
        if not m:
            _err(src, n, f"'{p}' is not a place: write '4 from left' or '5 from front'")
        spot[m[2]] = int(m[1])
    if len(spot) != 2:
        _err(src, n, "at needs both, like 'at: 4 from left, 5 from front'")
    return spot['left'], spot['front']


# ------------------------------------------------------------------ laying out
def beside(house, box, side):
    """Where a second building stands 'right of the house' (`side`):
    against that wall of the house, sharing it, its front (or, behind the
    house, its left side) in line with the house's -> (x, z) of its
    front-left corner."""
    if side == 'roof':                                  # in the middle of the top storey's deck
        h = house.storey_box(house.storeys - 1)
        return h.x0 + (h.width - box.width) // 2, h.z0 + (h.depth - box.depth) // 2
    h = house.storey_box(0)
    return {'right': (h.x1, h.z0), 'left': (h.x0 - box.width + 1, h.z0), 'back': (h.x0, h.z1)}[side]


def check_box_fits(site, box, fail):
    """The box is no bigger than the site."""
    if box.width > site.width or box.depth > site.depth:
        fail('box', f'the box ({box.width} x {box.depth}) does not fit on the site '
                    f'({site.width} x {site.depth} blocks)')


def place_house(site, box, wing, spot, tower=None):
    """Set the box's front-left corner: at `spot` (the house's corner, so a
    wing or a tower outside on the left comes first), or with the house in
    the middle."""
    wide = wing.wide if wing and not wing.cross else 0
    deep = wing.deep if wing and wing.cross else 0      # a cross wing behind the box
    beside = tower.wide if tower and tower.outside else 0
    spot = spot or ((site.width - box.width - wide - beside) // 2, (site.depth - box.depth - deep) // 2)
    left = (wide if wing and wing.side == 'left' else 0) + (beside if tower and not tower.right else 0)
    box.x0, box.z0 = spot[0] + left, spot[1]


def check_box_on_site(src, n, site, box):
    """The box doesn't run off the site where `at:` (line n) put it."""
    if box.x1 >= site.width or box.z1 >= site.depth:
        _err(src, n, f'the box runs off the site there (it ends at '
             f'{box.x1 + 1} from left, {box.z1 + 1} from front; the site is {site.width} x {site.depth})')


# ------------------------------------------------------------------ building
def lay_ground(w, site, box, sunk):
    """Grass over the whole site; with a sunk box or a cellar, earth under
    the grass down to the lowest floor."""
    w.fill(0, -1, 0, site.width - 1, -1, site.depth - 1, GROUND)
    if sunk or box.cellar:
        low = box.cellar_floor if box.cellar else box.base - 1
        w.fill(0, low, 0, site.width - 1, -2, site.depth - 1, EARTH)
