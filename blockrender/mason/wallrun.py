"""The words `wall run:` and `walk:`: a building that is a wall.

`wall run: 24 long, 4 thick, 6 tall` is a solid wall 24 blocks along x,
4 deep, 6 high, in place of a box: its front is the field face, its back
the inner face. `wall run: 68 wide, 68 deep, 4 thick, 6 tall` is a wall
round a square instead, a ring 68 x 68 outside, 4 thick, the yard inside
open to the sky: its outside is the field face all round.

`walk: crenellated, railed` makes the wall's top row a walk: a parapet a
row high on the field face, merlons on it every other block
(`crenellated`; `parapet` alone for none), and a rail on the inner face
(`railed`, of the walls' wall block, or `railed with spruce fence`).
`corbelled 1 out` stands the parapet a block out of the field face on a
course of upside-down stairs, so the walk is a block wider.

The walls line gives the blocks (`walls: stone bricks, cobblestone at the
foot, weathered`; the foot is the field face's bottom row), and towers
stand along it: in a ring's corners, in the middle of a side (`left`,
`back`), in the middle of a straight run (`middle`) or at its ends
(`both ends`), each `standing 2 out` of the field face or flush with it,
its storeys as tall as the wall, a floor at the top of each (the floor
line's), the walk going through it by a doorway 3 high. A tower in the
middle of a side is as wide as it says along the wall and reaches from
the field face (or as far out as it stands) to the inner face; any other
is square.
"""
import dataclasses
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .box import Box, build_shell
from .reading import _block, _coping, _err, _merlons, _parapet_rows, _flag, _no_stray_not, _phrases
from .roof import CRENELLATED, Roof, _spire_on, cope, coping_slab, crenellate, parapet_on_corbels
from .tower import crenellate_top
from . import rampart as R
from .walls import UPPER_FLOOR_BLOCK, buttress, weather

EXAMPLE = 'wall run: 24 long, 4 thick, 6 tall'
RING = 'wall run: 40 wide, 30 deep, 4 thick, 6 tall'
WALK = 'walk: crenellated, railed'
DOORWAY = 3               # rows of a doorway where the walk goes through a tower: a person's height and one
RUN_WORDS = ('theme', 'site', 'at', 'wall run', 'walls', 'floor', 'walk', 'tower', 'passage', 'field face', 'gap')   # what a wall run may have
CORNERS = ('front left', 'front right', 'back left', 'back right')


@dataclass
class Run:
    """A wall run: straight along x (`long`) or a ring round a square
    (`wide` and `deep`), `thick` deep through, `tall` high."""
    width: int            # along x: a straight run's length, a ring's outside width
    depth: int            # along z: a straight run's thickness, a ring's outside depth
    height: int           # rows from the ground to the walk's floor, its top row
    thick: int            # blocks through, field face to inner face
    ring: bool = False    # round a square, not straight


@dataclass
class Walk:
    """The walk on a wall's top: a parapet on the field face (merlons on
    it when crenellated), a rail on the inner face, the parapet perhaps
    corbelled a block out."""
    parapet: bool = False
    crenellated: bool = False
    rail: str = ''        # the rail's block; '' none; 'wall': the walls' wall block
    corbel: int = 0       # the parapet stands this far out of the field face, on corbels
    corbel_block: str = ''   # the corbels' block; '' : the walls'
    top_rail: str = ''    # a rail along the parapet's top, of this block; '' none; 'wall': the walls' wall block
    posts: int = 0        # a block of the walls in that rail every so many blocks; 0 none
    lanterns: int = 0     # a lantern post (two of the rail's block on a post, a lantern on top) every so many; 0 none
    start: int = 0        # the first post this many blocks from the run's left end (a side's left or front corner)
    start_side: int | None = None   # on a ring's left and right sides, the first post this many from the front; None: `start`
    post_block: str = ''  # the posts' block (a lantern post's foot in the parapet too); '' : the walls'
    tiers: int = 1        # corbels under the parapet in this many tiers: a second under every other one, on even blocks
    tier_odd: bool = False   # the second tier on the site's odd blocks
    coping: str = ''      # slabs on the parapet, on each merlon and between them: a block, 'yes' the walls', '' none
    rows: int = 1         # the parapet's rows of wall, under its merlons, rail or coping
    merlons: int | None = None   # merlons on the site's even (0) or odd (1) blocks; None: counted from each corner


# ------------------------------------------------------------------ reading
def read_wall_run(src, n, value):
    """'24 long, 4 thick, 6 tall' -> a straight Run; '68 wide, 68 deep, 4
    thick, 6 tall' -> a ring round a square."""
    size = {}
    for p in _phrases(value):
        if p in ('round', 'all round', 'a ring', 'ring', 'round a square', 'round the yard'):
            size['round'] = 1
            continue
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(long|wide|deep|thick|tall|high)', p)
        if not m:
            _err(src, n, f"'{p}' is not a size: write it like '{EXAMPLE}', or round a square, like '{RING}'")
        word = {'high': 'tall'}.get(m[2], m[2])
        if word in size or not int(m[1]):
            _err(src, n, f"'{p}': say each size once, more than 0, like '{EXAMPLE}'")
        size[word] = int(m[1])
    ring = 'wide' in size or 'deep' in size or 'round' in size
    if ring and 'long' in size:
        _err(src, n, f"a wall run is straight, '24 long', or round a square, '40 wide, 30 deep': write one, like "
                     f"'{EXAMPLE}' or '{RING}'")
    need = ('wide', 'deep', 'thick', 'tall') if ring else ('long', 'thick', 'tall')
    missing = [k for k in need if k not in size]
    if missing:
        _err(src, n, f"say how {' and '.join(missing)} the wall run is, like '{RING if ring else EXAMPLE}'")
    t = size['thick']
    if ring and 2 * t + 1 > min(size['wide'], size['deep']):
        _err(src, n, f"a wall {t} thick round a square needs it at least {2 * t + 1} wide and deep, with a yard "
                     f"inside")
    if not ring and size['long'] < t:
        _err(src, n, f"a wall run is longer than it is thick: make it at least {t} long")
    if size['tall'] < 2:
        _err(src, n, "a wall run is at least 2 tall")
    return Run(size['wide'], size['deep'], size['tall'], t, True) if ring else \
        Run(size['long'], t, size['tall'], t)


def read_walk(src, n, value):
    """'crenellated, railed' -> a Walk; 'parapet, corbelled 1 out, railed
    with spruce fence' (any order)."""
    coping, value = _coping(src, n, value)
    rows, value = _parapet_rows(src, n, value)
    merlons, value = _merlons(src, n, value)
    on_corbels, value = parapet_on_corbels(src, n, value, 'parapet')   # 'parapet on corbels': corbelled 1 out
    crenellated, value = _flag(src, n, value, CRENELLATED)
    parapet, value = _flag(src, n, value, ('parapet', 'with a parapet', 'a parapet'))
    _no_stray_not(src, n, value, ['crenellated', 'parapet'])
    walk = Walk(parapet=bool(parapet or crenellated), crenellated=bool(crenellated), coping=coping,
                rows=rows, corbel=1 if on_corbels else 0, merlons=merlons,
                corbel_block='' if on_corbels in ('', 'yes') else on_corbels)
    for p in _phrases(value):
        top = re.fullmatch(r'(?:with )?(?:an? )?(?:(.+?) )?rail (?:on|along) (?:the )?(?:top of the )?parapet', p)
        if top:                                         # 'rail on the parapet', 'spruce fence rail on the parapet'
            if walk.top_rail:
                _err(src, n, f"'{p}': there is one rail on the parapet")
            walk.top_rail = _block(src, n, top[1]) if top[1] else 'wall'
            continue
        every = re.fullmatch(r'(lantern )?posts every (\d+)(?: blocks?)?', p)
        if every:                                       # 'posts every 5', 'lantern posts every 10'
            kind = 'lanterns' if every[1] else 'posts'
            if getattr(walk, kind) or int(every[2]) < 2:
                _err(src, n, f"'{p}': " + (f"say the {'lantern ' if every[1] else ''}posts once" if getattr(walk, kind)
                                           else "posts stand at least 2 apart"))
            setattr(walk, kind, int(every[2]))
            continue
        first = re.fullmatch(r'(?:the first |starting |first )(\d+)(?: blocks?)? (?:from|in from) the (?:left|end|corner)', p)
        if first:                                       # 'starting 1 from the left': where the posts are counted from
            walk.start = int(first[1])
            continue
        side = re.fullmatch(r'(\d+)(?: blocks?)? from the front(?: on the sides)?', p)
        if side:                                        # 'starting 2 from the left and 6 from the front': on the sides
            walk.start_side = int(side[1])
            continue
        block = re.fullmatch(r'(.+?) posts', p)
        if block and not block[1].startswith(('lantern', 'every')):   # 'deepslate brick posts': the posts' block
            walk.post_block = _block(src, n, block[1])
            continue
        if tier := re.fullmatch(r'(?:the )?second tier on (even|odd) blocks', p):
            walk.tier_odd = tier[1] == 'odd'            # on the site's odd blocks
            continue
        tiers = re.fullmatch(r'(?:in )?(\d+) tiers(?: of corbels)?', p)
        if tiers:                                       # 'corbelled on polished diorite, in 2 tiers'
            walk.tiers = int(tiers[1])
            if walk.tiers not in (1, 2):
                _err(src, n, f"'{p}': corbels come in 1 or 2 tiers")
            continue
        corbel = re.fullmatch(r'corbell?ed(?: out)?(?: (\d+))?(?: out)?(?: on (?:an? )?(.+?)(?: corbels?)?)?'
                              r'|on (?:an? )?(.+?) corbels?', p)
        rail = re.fullmatch(r'(?:railed|with a rail|a rail)(?: (?:with|of) (.+))?|(?:an? )?(.+?) rail', p)
        if corbel:
            walk.corbel = int(corbel[1] or 1)
            walk.corbel_block = _block(src, n, corbel[2] or corbel[3]) or ''
            if walk.corbel != 1:
                _err(src, n, f"'{p}': a parapet is corbelled 1 out so far")
        elif rail:
            walk.rail = _block(src, n, rail[1] or rail[2]) if rail[1] or rail[2] else 'wall'
        elif p not in ('on top', 'along the top', 'yes'):
            _err(src, n, f"'{p}' is not part of a walk: write it like '{WALK}', or 'walk: parapet, corbelled 1 out, "
                         f"railed'")
    if walk.top_rail and not walk.parapet:
        _err(src, n, "the rail stands on the parapet: write it like 'walk: parapet, rail on the parapet'")
    if walk.top_rail and walk.crenellated:
        _err(src, n, "a rail on the parapet stands in place of merlons: leave out 'crenellated' or the rail")
    if (walk.posts or walk.lanterns) and not walk.top_rail:
        _err(src, n, "the posts stand in the rail on the parapet: add it, like 'walk: parapet, rail on the "
                     "parapet, posts every 5, lantern posts every 10'")
    if walk.tier_odd and walk.tiers < 2:
        _err(src, n, "the second tier goes with 2 tiers: write it like 'walk: ..., in 2 tiers, second tier on odd blocks'")
    if walk.tiers > 1 and not walk.corbel:
        _err(src, n, "the tiers are the corbels': write it like 'walk: parapet, corbelled on polished diorite, in 2 tiers'")
    if (walk.post_block or walk.start_side is not None) and not (walk.posts or walk.lanterns):
        _err(src, n, "the posts' block and where they start go with posts: add 'posts every 5' or 'lantern posts every 10'")
    if walk.start and not (walk.posts or walk.lanterns):
        _err(src, n, "where the posts start is for posts: add 'posts every 5' or 'lantern posts every 10'")
    if walk.coping and not walk.parapet:
        _err(src, n, "a coping caps the parapet: write it like 'walk: crenellated, polished diorite coping'")
    if walk.coping and walk.top_rail:
        _err(src, n, "a rail on the parapet stands in place of a coping: leave out the coping or the rail")
    if walk.corbel and not walk.parapet:
        _err(src, n, "the corbels carry the parapet: write it like 'walk: crenellated, corbelled 1 out'")
    if walk.merlons is not None and not walk.crenellated:
        _err(src, n, "which blocks the merlons stand on goes with merlons: write it like 'walk: crenellated, "
                     "merlons on even blocks'")
    return walk


# ------------------------------------------------------------------ laying out
def cells(box, run):
    """The (x, z) of every column of the wall."""
    t = run.thick
    return [(x, z) for x in range(box.x0, box.x1 + 1) for z in range(box.z0, box.z1 + 1)
            if not run.ring or x < box.x0 + t or x > box.x1 - t or z < box.z0 + t or z > box.z1 - t]


def faces(box, run, grow=0):
    """(field face, inner face): the (x, z) of each column on the wall's
    outside and inside; `grow` blocks further out for the field face."""
    if not run.ring:
        return ([(x, box.z0 - grow) for x in range(box.x0, box.x1 + 1)],
                [(x, box.z1) for x in range(box.x0, box.x1 + 1)])
    g, t = grow, run.thick
    out = [(x, z) for x in range(box.x0 - g, box.x1 + g + 1) for z in range(box.z0 - g, box.z1 + g + 1)
           if x in (box.x0 - g, box.x1 + g) or z in (box.z0 - g, box.z1 + g)]
    a0, a1, c0, c1 = box.x0 + t - 1, box.x1 - t + 1, box.z0 + t - 1, box.z1 - t + 1
    inner = [(x, z) for x in range(a0, a1 + 1) for z in range(c0, c1 + 1) if x in (a0, a1) or z in (c0, c1)]
    return out, inner


def outward(box, run, x, z):
    """The way out of the field face at its column (x, z) -> (dx, dz)."""
    if not run.ring or z < box.z0:
        return 0, -1
    if z > box.z1:
        return 0, 1
    return (-1, 0) if x < box.x0 else (1, 0) if x > box.x1 else (0, -1)


def lane(box, run, walk):
    """The (x, z) of the walk's columns: between the parapet and the rail
    (the field face too when the parapet stands out on corbels)."""
    out, inner = faces(box, run)
    keep = set(inner) if walk and walk.rail else set()
    keep |= set(out) if walk and walk.parapet and not walk.corbel else set()
    return [c for c in cells(box, run) if c not in keep]


def rail_block(walls):
    """The walls' own wall block ('stone_bricks' -> 'stone_brick_wall'), or the walls'."""
    for guess in (walls.removesuffix('s') + '_wall', walls + '_wall'):
        if guess in PALETTE:
            return guess
    return walls


def tower_box(box, run, tower, place, fail):
    """Where one tower of the run stands -> its (x0, z0, width, depth)."""
    t, wide, out = run.thick, tower.wide, tower.out_by if tower.out else 0
    if place in CORNERS:
        if not run.ring:
            fail("a straight wall run has ends, not corners: write 'left end', 'right end' or 'both ends'")
        return (box.x1 - wide + 1 + out if 'right' in place else box.x0 - out,
                box.z1 - wide + 1 + out if 'back' in place else box.z0 - out, wide, wide)
    if place.endswith(' end'):
        if run.ring:
            fail("a wall run round a square has corners, not ends: write 'every corner' or 'front left'")
        return box.x1 - wide + 1 if place == 'right end' else box.x0, box.z0 - out, wide, wide
    if place == 'middle' and run.ring:
        fail("which side's middle? Write 'front', 'back', 'left' or 'right'")
    side = 'front' if place == 'middle' else place
    if not run.ring and side != 'front':
        fail(f"a straight wall run has one side for a tower to stand in: write 'middle', not '{place}'")
    deep = out + t
    if side in ('front', 'back'):
        return (box.x0 + (box.width - wide) // 2 + tower.shift, box.z0 - out if side == 'front' else box.z1 - t + 1, wide, deep)
    return (box.x0 - out if side == 'left' else box.x1 - t + 1, box.z0 + (box.depth - wide) // 2 + tower.shift, deep, wide)


def lay_out_towers(site, box, run, towers, fail):
    """Each tower's box: storeys as tall as the wall, a floor at the top of
    each, on the site and clear of the others -> [Box]."""
    boxes = []
    for tower, n in towers:
        say = lambda msg, n=n: fail(n, msg)             # noqa: E731
        if not 3 <= tower.wide:
            say("a tower is at least 3 wide")
        if tower.corbelled or tower.outside:
            say(f"a tower on a wall run stands in it from the ground: leave out "
                f"'{'corbelled' if tower.corbelled else 'outside'}'")
        rows = tower.tall or tower.storeys * box.height
        if rows <= box.height:
            say(f"a tower rises above the wall: make it more than {box.height} tall, or 2 storeys or more")
        storeys = -(-rows // box.height)
        for place in tower.places or (tower.place,):
            x0, z0, wd, dp = tower_box(box, run, tower, place, say)
            tb = dataclasses.replace(box, x0=x0, z0=z0, width=wd, depth=dp, height=box.height - box.thick,
                                     storeys=storeys, rows=rows if tower.tall else 0, lid=box.upper_floor,
                                     corners=box.walls, upper_corners='')
            if tb.x0 < 0 or tb.z0 < 0 or tb.x1 >= site.width or tb.z1 >= site.depth:
                say("there is no room on the site for the tower: move the wall run with at:")
            for other, _ in boxes:
                if tb.x0 <= other.x1 and other.x0 <= tb.x1 and tb.z0 <= other.z1 and other.z0 <= tb.z1:
                    say("two towers would meet: make them narrower, or stand them elsewhere")
            boxes.append((tb, tower))
    return boxes


def passage_ends(box, run, passage, towers):
    """Where a passage through the wall starts and ends -> (near, far): the
    field face (or as far out as a tower standing over it stands) and the
    inner face, in z (front, back) or x (left, right)."""
    from .passage import columns
    t, side = run.thick, passage.side
    cols = set(columns(box, passage, 0, 0))
    along = {c[0] if side in ('front', 'back') else c[1] for c in cols}
    over = [tb for tb, _ in towers if any((tb.x0 <= a <= tb.x1) if side in ('front', 'back') else (tb.z0 <= a <= tb.z1)
                                          for a in along)]
    if side == 'front':
        return min([box.z0] + [tb.z0 for tb in over if tb.z0 < box.z0 + t]), box.z0 + t - 1
    if side == 'back':
        return max([box.z1] + [tb.z1 for tb in over if tb.z1 > box.z1 - t]), box.z1 - t + 1
    if side == 'left':
        return min([box.x0] + [tb.x0 for tb in over if tb.x0 < box.x0 + t]), box.x0 + t - 1
    return max([box.x1] + [tb.x1 for tb in over if tb.x1 > box.x1 - t]), box.x1 - t + 1


def clear_before(w, box, run, passage, near):
    """Nothing standing out of the field face (a buttress) in front of a passage."""
    from .passage import columns
    a, b = (near + 1, near + 2) if passage.side in ('back', 'right') else (near - 2, near - 1)
    top = box.height - (2 if passage.below_corbels else 1)   # the corbels' row kept, when said
    for x, z in columns(box, passage, a, b):
        w.clear(x, 0, z, x, top, z)


# ------------------------------------------------------------------ building
POST_ROWS = 2             # a lantern post's rows of the rail's block over its post, under the lantern


def parapet_rail(w, box, ring, y, walk, skip=frozenset()):
    """A rail along the parapet's top (row y), of the walls' wall block or
    its own; every `posts` blocks a post in it (the walls' block, or the
    walk's post block), every `lanterns` that post carrying two more of
    the rail's block and a lantern, its foot in the parapet the post block
    too when the walk names one; counted from `start` blocks along each
    side from its left (or front) corner (`start_side` on a ring's sides).
    Cells in `skip` (a tower's, a gap's) are left."""
    rail = rail_block(box.walls) if walk.top_rail == 'wall' else walk.top_rail
    post = walk.post_block or box.walls
    side_start = walk.start if walk.start_side is None else walk.start_side
    for x, z in ring:
        if (x, z) in skip:
            continue
        along = x - box.x0 - walk.start if box.z0 > z or z > box.z1 else z - box.z0 - side_start
        lamp = walk.lanterns and along % walk.lanterns == 0
        if lamp or walk.posts and along % walk.posts == 0:
            w.put(x, y, z, post)
            if lamp:
                if walk.post_block:
                    w.put(x, y - 1, z, post)
                w.fill(x, y + 1, z, x, y + POST_ROWS, z, rail)
                w.put(x, y + POST_ROWS + 1, z, 'lantern')
        else:
            w.put(x, y, z, rail)


def _faces_out_any(box, run, tb):
    """A tower stands out of the wall's outer faces somewhere."""
    return tb.z0 < box.z0 or (run.ring and (tb.z1 > box.z1 or tb.x0 < box.x0 or tb.x1 > box.x1))


def _before(tb, x, z, k):
    """(x, z) is within k in front of, behind or beside a tower's box (not off its corners)."""
    along_x = tb.x0 <= x <= tb.x1 and tb.z0 - k <= z <= tb.z1 + k
    along_z = tb.z0 <= z <= tb.z1 and tb.x0 - k <= x <= tb.x1 + k
    return along_x or along_z


def build_run(w, box, run, walk, towers, roof_block=None, face=None, gap=None, door_block='oak_door'):
    """The wall: solid from the ground to its top row, the foot on the field
    face, its dressing (rampart.py), the walk on top, then each tower: the
    wall cleared inside it, its hollow storeys, its top, and a doorway where
    the walk goes through (a railed tower: rampart.railed_tower); a gap
    left out last."""
    top = box.height - 1
    segs = R.segments(box, run, towers, gap)
    for x, z in cells(box, run):
        w.fill(x, 0, z, x, top, z, box.walls)
    out, inner = faces(box, run)
    for x, z in out if box.foot else ():
        w.put(x, 0, z, box.foot)
    if box.buttresses:                                  # along the field face, from each corner or end
        every = box.buttress_every
        sides = [('front', (0, -1))] + ([('back', (0, 1)), ('left', (-1, 0)), ('right', (1, 0))] if run.ring else [])
        for side, (dx, dz) in sides:
            along = range(box.x0 + every, box.x1, every) if dz else range(box.z0 + every, box.z1, every)
            for a in along:
                x, z = (a, box.z0 if dz < 0 else box.z1) if dz else (box.x0 if dx < 0 else box.x1, a)
                buttress(w, x, z, (dx, dz), box.height, box.buttresses, box.foot)
    if face:
        R.build_face(w, box, run, face, segs, walk)
    if walk and walk.parapet:
        k = walk.corbel
        block = walk.corbel_block or box.walls
        stairs = STAIRS_FOR.get(block, block + '_stairs')
        ring, _ = faces(box, run, k)
        flush = [tb for tb, _ in towers if not _faces_out_any(box, run, tb)]
        ring = [(x, z) for x, z in ring if not any(_before(tb, x, z, k) for tb in flush)]   # none in front of a flush tower
        for x, z in ring:
            w.fill(x, top + 1, z, x, top + walk.rows, z, box.walls)
            if k and stairs in PALETTE:                 # under it, a corbel facing the wall
                dx, dz = outward(box, run, x, z)
                facing = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(dx, dz)]
                w.put(x, top, z, stairs, facing=facing, half='top')
            elif k:
                w.put(x, top, z, block)
        if k and walk.tiers > 1 and stairs in PALETTE:  # a second tier under every other corbel, on even blocks
            for x, z in ring:
                dx, dz = outward(box, run, x, z)
                if (x if dz else z) % 2 == walk.tier_odd and w.get(x, top - 1, z) is None:
                    facing = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(dx, dz)]
                    w.put(x, top - 1, z, stairs, facing=facing, half='top')
        if face:
            R.join_corbels(w, box, segs, face, walk)
        if walk.top_rail:                               # a rail along its top, posts in it
            skip = {(x, z) for x, z in ring if any(tb.x0 <= x <= tb.x1 and tb.z0 <= z <= tb.z1 for tb, _ in towers)
                    or gap and x in {gx for gx, _ in gap.cells} and z < box.z0 + run.thick} if (face or gap) else set()
            parapet_rail(w, box, ring, top + 1 + walk.rows, walk, skip)
        if walk.crenellated:
            pb = dataclasses.replace(box, x0=box.x0 - k, z0=box.z0 - k, width=box.width + 2 * k,
                                     depth=(box.depth + 2 * k) if run.ring else 1, shape='')
            if not run.ring:
                pb = dataclasses.replace(pb, z0=box.z0 - k)
            crenellate(w, pb, top + 1 + walk.rows, box.walls, parity=walk.merlons)
    if walk and walk.rail:
        rail = rail_block(box.walls) if walk.rail == 'wall' else walk.rail
        for x, z in inner:
            w.put(x, top + 1, z, rail)
    walkway = set(lane(box, run, walk))
    built = []                                          # each tower's blocks, as it left them (a ward's owner)
    for tb, tower in towers:
        before = dict(w.blocks)
        w.clear(tb.x0, 0, tb.z0, tb.x1, top + 1 + (walk.rows if walk else 1), tb.z1)
        if tower.railed or tower.floors_at:
            rail = rail_block(box.walls) if not walk or walk.top_rail in ('', 'wall') else walk.top_rail
            R.railed_tower(w, box, run, tb, tower, walk, box.walls, box.floor, box.upper_floor,
                           face.foundation if face else '', rail, (walk.post_block if walk else '') or box.walls,
                           POST_ROWS, segs, door_block)
            built.append((tb, {p for p, b in w.blocks.items() if before.get(p) is not b}))
            continue
        build_shell(w, tb, None)
        if tower.crenellated:
            crenellate_top(w, tb, tower, box.walls)
        elif tower.spire and roof_block:
            _spire_on(w, tb, Roof('spire', roof_block))
        inside = lambda x, z: tb.x0 <= x <= tb.x1 and tb.z0 <= z <= tb.z1   # noqa: E731
        for x, z in walkway if walk else ():            # the walk goes through its walls
            if inside(x, z) and (x in (tb.x0, tb.x1) or z in (tb.z0, tb.z1)) and any(
                    (x + dx, z + dz) in walkway and not inside(x + dx, z + dz)
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                w.clear(x, top + 1, z, x, top + DOORWAY, z)
    if walk and walk.coping:                            # on the parapet and its merlons, but in a tower
        ring, _ = faces(box, run, walk.corbel)
        cope(w, [(x, z) for x, z in ring if not any(tb.x0 <= x <= tb.x1 and tb.z0 <= z <= tb.z1 for tb, _ in towers)],
             top + 1, coping_slab(walk.coping, box.walls), walk.rows + 1)
    if gap:
        R.clear_gap(w, box, run, gap)
    if box.weathered:
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    return built
