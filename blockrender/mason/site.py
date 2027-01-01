"""The words `site:` and `at:`: the plot, and where the house stands on it.

`site: 2x1 chunks` is a plot of grass 2 chunks across and 1 back (a chunk
is 16 x 16 blocks); left out, it is one chunk. `site: 28x20 blocks` is a
plot that many blocks across and back, for a piece cut from something
bigger (a stretch of a ward's wall). `at: 2 from left, 3 from
front` puts the house's front-left corner there; left out (or `at:
middle`), the house stands in the middle of the plot. `at: back right`
stands it in that corner of the plot (`at: back`: the middle of its back
edge), inside the lane; a second building may stand `against the house,
back right`: against the house's back wall, sharing it, at its right end.
The house must fit: Mason says so when the box runs off the plot.

The site's ground is the block layer y = -1, with earth under the grass
as deep as a sunk box or a cellar needs.
"""
import re
from dataclasses import dataclass

from .foundation import plinth_and_sunk
from ..world import site_ground
from .reading import OUT, _err, _phrases, _spot

CHUNK = 16                    # blocks along one side of a Minecraft chunk
GROUND = 'grass_block'        # the site's ground
EARTH = 'dirt'                # under the ground, as deep as a sunk box needs
# blocks of earth, not paving: a yard's ground, a path or a door path of one of these is the
# site's ground (world.site_ground), left out of a module's viewer and materials; of any other
# block (smooth stone, cobblestone) it is laid paving, the building's
NATURAL_GROUND = frozenset({'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'mycelium', 'moss_block',
                            'mud', 'sand', 'red_sand', 'gravel', 'dirt_path', 'snow_block'})


def natural(block):
    """site_ground() when `block` is earth (NATURAL_GROUND), else a context that changes nothing."""
    from contextlib import nullcontext
    return site_ground() if block in NATURAL_GROUND else nullcontext()


@dataclass(frozen=True)
class OnLot:
    """'at: back right': a corner of the plot ('back right'), the middle of
    one of its edges ('back'), inside the lane."""
    spot: str


@dataclass(frozen=True)
class Against:
    """'at: against the house, back right': against a wall of another
    building (`who`: 'house' or its name), sharing it, at one end of it
    ('right') or in its middle ('')."""
    who: str
    wall: str
    end: str = ''


@dataclass
class Site:
    width: int            # in blocks: chunks across x 16
    depth: int
    ground: object = None # ground that isn't flat (`ground:`, ground.Ground); None: one flat layer at y = -1
    headland: object = None   # a rocky sea cliff in place of the flat grass (`headland:`, headland.Headland)


# ------------------------------------------------------------------ reading
def read_site(src, n, value):
    """'1x1 chunks' (or '28x20 blocks') -> a Site."""
    if b := re.fullmatch(r'(\d+)\s*x\s*(\d+)\s+blocks?', value):
        return Site(int(b[1]), int(b[2]))
    m = re.fullmatch(r'(\d+)\s*x\s*(\d+)\s+chunks?', value)
    if not m and re.search(r'\bin from the (?:site.s |plot.s )?edges?\b', value):
        _err(src, n, "how far in the yard stands goes on the yard line: write it like "
                     "'yard: grass, 2 in from the edge, oak fence'")
    if not m:
        _err(src, n, f"site should look like '1x1 chunks' or '28x20 blocks', not '{value}'")
    return Site(int(m[1]) * CHUNK, int(m[2]) * CHUNK)


BESIDE = (r"(?:on the )?(right|left) of the house|(behind) the house|against the house'?s? (right|left|back) wall"
          r"|beside the house,? (?:on the )?(right|left)|at the back of the house")


ON_ROOF = (r"on (?:the |top of the )?(?:house'?s? |bridge'?s? )?(?:flat )?(?:roof|deck)(?:'?s deck| deck)?|on top of the house"
           r"|on (?:the |top of the )?bridge")   # on a bridge, its deck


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
    if re.match(r'against\b', value):                  # 'against the house, back right'
        return read_against(src, n, value)
    if re.match(r'over\b', value):                     # 'over the house, back right': a storey over the plan
        from .over import read_over
        return read_over(src, n, value)
    lot = re.sub(r'\s+(?:of|on|in) the (?:site|lot|plot|yard)$', '', value)
    if spot := _spot(lot):                              # 'back right': a corner of the plot
        return OnLot(spot)
    spot = {}
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)\s+from\s+(left|front)', p)
        if not m:
            _err(src, n, f"'{p}' is not a place: write '4 from left' or '5 from front'")
        spot[m[2]] = int(m[1])
    if len(spot) != 2:
        _err(src, n, "at needs both, like 'at: 4 from left, 5 from front'")
    return spot['left'], spot['front']


AGAINST = "at: against the house, back right"


def read_against(src, n, value):
    """'against the house, back right' -> Against('house', 'back', 'right'):
    the wall first, then which end of it; the wall alone is its middle."""
    first, *rest = _phrases(value)
    who = re.sub(r"^against\b\s*(?:the\s+)?|'s?$", '', first).strip()
    if not who or who in OUT:
        _err(src, n, f"say which building it stands against, then which wall, like '{AGAINST}'")
    words = [w for p in rest for w in p.replace('-', ' ').split() if w not in ('the', 'wall', 'side', 'end', 'at', 'its', 'of')]
    if not words or len(words) > 2 or any(w not in OUT for w in words):
        _err(src, n, f"say which wall of the {who} it stands against, then which end of it, like '{AGAINST}' "
                     f"(the back wall, at its right end), or the wall alone for its middle")
    wall, end = words[0], words[1] if len(words) > 1 else ''
    if end and (wall in ('front', 'back')) == (end in ('front', 'back')):
        ends = 'left or right' if wall in ('front', 'back') else 'front or back'
        _err(src, n, f"the ends of the {who}'s {wall} wall are its {ends}: write the wall first, then the end, "
                     f"like '{AGAINST}'")
    return Against(who, wall, end)


# ------------------------------------------------------------------ laying out
def against(other, box, at):
    """Where a building stands 'against the house, back right' (`at`):
    against that wall of `other`'s box, sharing it, at that end of the wall
    (its side in line with `other`'s) or in its middle -> (x, z) of its
    front-left corner."""
    h = other.storey_box(0)
    if at.wall in ('front', 'back'):
        z = h.z1 if at.wall == 'back' else h.z0 - box.depth + 1
        return {'left': h.x0, 'right': h.x1 - box.width + 1, '': h.x0 + (h.width - box.width) // 2}[at.end], z
    x = h.x1 if at.wall == 'right' else h.x0 - box.width + 1
    return x, {'front': h.z0, 'back': h.z1 - box.depth + 1, '': h.z0 + (h.depth - box.depth) // 2}[at.end]


def on_lot(site, yard, box, got, spot):
    """Where a building stands 'at: back right' (`spot`): in that corner of
    the plot, inside the lane (or a yard set in), or in the middle of one
    edge, with room for what stands out of its box (the eaves, a patio and
    the steps off it, a chimney, corners or towers standing out) -> (x, z) of its
    front-left corner, as `at: 4 from left, 5 from front` gives it."""
    wing, tower, patio, door, ch = (got.get(k) for k in ('wing', 'tower', 'patio', 'door', 'chimney'))
    plinth, sunk = plinth_and_sunk(got.get('foundation'))
    wide = (wing.wide if wing and not wing.cross else 0) + (tower.wide if tower and tower.outside else 0)
    deep = wing.deep if wing and wing.cross else 0
    rise = plinth.height if plinth else sunk
    out = dict.fromkeys(OUT, 1 if box.corners_out or (tower and (tower.out or tower.corbelled)) else 0)
    places = door.places if door else []
    fp = patio.depth if patio and patio.side == 'front' else 0
    steps = rise if plinth or 'front' in places or fp else 0   # the front steps, off the patio
    out['front'] = max(out['front'], fp + steps)
    if patio and patio.side != 'front':
        out[patio.side] = max(out[patio.side], patio.depth)
    for place in places:
        if place in ('back', 'left', 'right') and rise:
            out[place] = max(out[place], rise)
    if ch and not ch.inside:
        side = ch.wall or ('right' if ch.right else 'left')
        out[side] = max(out[side], 1)
    roof = got.get('roof')
    for side in OUT if roof else ():                    # the eaves, on the plot too
        out[side] = max(out[side], roof.corbel if roof.parapet else 0 if side in roof.flush else 1)
    lane, words = yard.lane if yard else 0, spot.split()
    across, back = box.width + wide, box.depth + deep
    x = (lane + out['left'] if 'left' in words else site.width - lane - out['right'] - across if 'right' in words
         else (site.width - across) // 2)
    z = (lane + out['front'] if 'front' in words else site.depth - lane - out['back'] - back if 'back' in words
         else (site.depth - back) // 2)
    return x, z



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
    the grass down to the lowest floor. A site with a `headland:` lays the
    headland instead."""
    with site_ground():
        if site.headland:
            from .headland import build_headland
            build_headland(w, site.headland)
            return
        w.fill(0, -1, 0, site.width - 1, -1, site.depth - 1, GROUND)
        if sunk or box.cellar:
            low = box.cellar_floor if box.cellar else box.base - 1
            w.fill(0, low, 0, site.width - 1, -2, site.depth - 1, EARTH)
