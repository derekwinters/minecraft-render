"""The word `yard:`: the ground round the house, within the site.

`yard: grass, dirt path to the door, gravel lane 2 wide, spruce fence, gate`
says what the site round the house is: its ground (grass if left out), a
path from the yard's front edge to the front door's steps, a lane of
another block round the site's edge (the yard is inside it; `2 in from
the edge` sets the yard in as far with no lane, its ground all round;
`gravel lane 2 wide along the front and left` paves those sides only, under
the yard's edge, setting nothing in; `worn with coarse dirt` scatters a
trodden patch of it on each row of the yard's free ground, each 2 to the
left of the last), and a fence
round the yard (`along the front`: on its front edge only; `along the
front and left`: those sides), open where the path comes in, running
from there round each way until it meets a building (`fence to the
lean-to`: its back edge along that building's front); `gate` hangs a fence gate there
(`gate 2 wide, 9 from left`: that wide, its left block 9 from the site's
left edge, the path coming in through it; `gate at the back` hangs it in
the yard's back edge instead, the wall running from it round each way
until it meets a building or anything standing in its way: a walled back
yard). Each part is a noun with its block in front (`spruce fence`) or
after `of` (`fence of spruce`), and a size (`3 wide path`, `lane 2 wide`).
`walled` in place of a fence is a wall of the house's walls, its foot the
bottom row, 2 tall unless the line says (`walled with stone bricks, 3
tall`); `crenellated` stands merlons on its top every other block,
counted from each corner, and `polished diorite coping` caps every column
with a slab, merlon or not. Left out, the path is dirt path and as wide as the front door,
the lane gravel, the fence of the patio's wood (the theme's) and the gate
of the same wood.
"""
import re
from contextlib import nullcontext
from dataclasses import dataclass, field

from ..palette import PALETTE
from ..world import site_ground
from .geometry import _fence
from .reading import _block, _coping, _err, _flag, _phrases
from .walls import SIDES

NOUNS = ('path', 'lane', 'fence', 'wall', 'gate')
SAME = {'walk': 'path', 'track': 'path', 'border': 'lane', 'picket fence': 'fence', 'fencing': 'fence',
        'pickets': 'fence'}   # other names for a part
GROUNDS = {'grass': 'grass_block', 'lawn': 'grass_block'}   # a ground written as the game doesn't name it
SIDE = r'(?:front|back|left|right|sides?)(?: side)?(?:\+(?:front|back|left|right|sides?)(?: side)?)*'
ALONG = rf'(?:along|at|across|on) the ({SIDE})'       # a fence or wall on these sides of the yard only
TAILS = {'path': r'(?:up )?to the (?:front )?door|to the front( steps)?|to the steps',
         'lane': rf'round (?:it|the edge|the site|the yard|the plot)|all round|at the edge|along the edges?|{ALONG}',
         'fence': rf'round (?:it|the yard|the house)|all round|{ALONG}',
         'wall': rf'round (?:it|the yard|the house)|all round|{ALONG}',
         'gate': r'at the (?:front|path|back)|where the path comes in|in the (?:fence|wall)'}
TALL = {'fence': 1, 'wall': 2}    # rows when the line gives none
TO = (r'(?:(.*\b(?:fence|fenced|wall|walled|fencing|pickets)\b.*?) )?'
      r'(?:running |that runs |runs )?(?:up to|as far as|into|meeting|to) the (.+)')   # a fence to a building
IN_FROM = r"(?:the yard |set )?(\d+)(?: blocks?)? in from the (?:site's |plot's )?edges?"   # no lane, the yard set in
FROM = r'(\d+)(?: blocks?)? from (?:the )?(left|right)(?: edge| side)?'   # where the gate hangs
DOOR = ('door', 'front door', 'front', 'steps', 'front steps')   # where a path goes, not a fence
LANE = 2                  # a lane's width when the line gives none: greymantle's plot border
EXAMPLE = 'yard: grass, dirt path to the door, gravel lane 2 wide, spruce fence, gate'


@dataclass
class Yard:
    """The site round the house: its ground, a path, a lane round the edge, a fence or wall."""
    ground: str = GROUNDS['grass']
    path: bool = False    # a path from the yard's front edge to the front steps
    path_block: str = 'dirt_path'
    path_wide: int = 0    # 0: as wide as the front door
    lane: int = 0         # blocks wide round the site's edge, outside the yard; 0: none
    lane_block: str = 'gravel'   # '' : the yard's own ground (the yard set in from the site's edge, no lane)
    lane_sides: tuple = ()       # a lane along these sides only ('front', 'left')
    paved: tuple = ()            # (block, wide): that lane, its ground along those sides only
    worn: str = ''               # trodden patches of this block in the yard's free ground; '' none
    fence: str = ''       # 'fence', 'wall' or '' for none
    fence_block: str = '' # '' : a fence of the patio's wood, a wall of the house's walls
    tall: int = 0         # rows of fence or wall
    sides: tuple = ()     # the yard's sides the fence or wall stands on ('front', 'left', ...); () all four
    gate: bool = False    # a fence gate where the path comes in
    gate_back: bool = False   # the gate in the yard's back edge, the fence or wall running from it
    wall_from: int = -1   # a fence or wall not along the front: from this z back; -1 behind every building
    gate_block: str = ''  # '' : of the fence's wood
    gate_wide: int = 0    # blocks wide; 0: as wide as the path (or the front door)
    gate_at: tuple = ()   # ('left' or 'right', blocks from that edge of the site) of its outer block; (): the door's line
    behind: list = field(default_factory=list)   # the buildings' footprints, for wear
    clear: dict = field(default_factory=dict)   # {'right': 2, 'back': 2}: the yard stops that far short of those edges
    paths: list = field(default_factory=list)    # (x, z) of each block of path, set when built
    ring: list = field(default_factory=list)     # (x, z) of each block of fence or wall, set when built
    walks: list = field(default_factory=list)    # the fence's two runs from the gap, each [(x, z)], laid out
    gap: list = field(default_factory=list)      # (x, z) where the path comes in, set when built
    to: str = ''          # the building whose front the fence's back edge runs along ('lean-to'); '' none
    crenellated: bool = False   # a wall's merlons on its top row, every other block from each corner
    gate_posts: str = ''  # a post of this block either side of the gate, `gate_tall` rows from the ground
    gate_tall: int = 0    # 0: a row over the wall
    gate_lintel: str = '' # a beam of this block over the gate and its posts
    gate_lanterns: bool = False   # a lantern over each gate post
    pinnacles: str = ''   # a crenellated wall's corners: the wall up the merlon's row, this block on it
    pinnacle_lanterns: bool = False   # a lantern on each corner's block
    coping: str = ''      # a wall's slabs on every column, merlon or not: a block, 'yes' the wall's, '' none


# ------------------------------------------------------------------ reading
def _noun_phrase(p):
    """'2 wide gravel lane round the edge', 'path of gravel to the door' ->
    (noun, block words or '', size or 0, size word or ''); anything with no
    noun -> None."""
    p = re.sub(r'\blane border\b', 'lane', p)
    for other, noun in SAME.items():
        p = re.sub(rf'\b{other}\b', noun, p)
    m = re.fullmatch(rf'(fenced|walled)(?: in)?(?: with (.+?))?(?: ({TAILS["wall"]}))?', p)
    if m:                                               # 'walled with stone bricks': a wall of them
        p = f"{m[2] or ''} {'fence' if m[1] == 'fenced' else 'wall'} {m[3] or ''}".strip()
    if re.fullmatch(r'(?:with )?(?:an? )?gated?', p):
        p = 'gate'
    nouns = '|'.join(NOUNS)
    tails = '|'.join(t for t in TAILS.values())
    rest = rf'({nouns})(?: of (.+?))?(?: (\d+) (wide|tall|high))?(?: ({tails}))?'
    m = next(filter(None, (re.fullmatch(rf'(?:an? |the )?(?:(\d+)[- ](wide|tall|high) )?{block}{rest}', p)
                           for block in ('()', '(?:(.+?) )'))), None)   # 'path of dirt path': the noun first
    if not m:
        return None
    size, unit = (m[1], m[2]) if m[1] else (m[6], m[7])
    return m[4], m[3] or m[5] or '', int(size or 0), {'high': 'tall'}.get(unit, unit or ''), m[8] or ''


def read_yard(src, n, value):
    """'grass, dirt path to the door, gravel lane 2 wide, spruce fence, gate'
    (any order; every part may be left out) -> a Yard."""
    yard, said, ground, sizes, margin = Yard(), {}, None, [], 0
    value = re.sub(r'\s+with an? ((?:\w+ )?gate)\b', r', \1', value)   # 'fence with a gate': two parts
    sides = r'(front|back|left|right|sides?)(?: side)?'
    while re.search(rf'\b(along|at|across|on) the ([a-z+]+) and (?:the )?{sides}\b', value):   # one part
        value = re.sub(rf'\b(along|at|across|on) the ([a-z+]+) and (?:the )?{sides}\b', r'\1 the \2+\3', value)
    from .roof import CRENELLATED
    yard.coping, value = _coping(src, n, value)
    crenellated, value = _flag(src, n, value, CRENELLATED)
    yard.crenellated = bool(crenellated)
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:the ground )?worn(?: with| to| in patches of)? (.+)', p):
            yard.worn = _block(src, n, m[1])
            continue
        if m := re.fullmatch(r'(?:with )?(.+?)(?: (\d+)(?: blocks?)? (?:tall|high))? gate ?posts?'
                             r'(?: (\d+)(?: blocks?)? (?:tall|high))?( with lanterns?)?', p):
            yard.gate_posts, yard.gate_tall = _block(src, n, m[1]), int(m[2] or m[3] or 0)
            yard.gate_lanterns = yard.gate_lanterns or bool(m[4])
            continue
        if m := re.fullmatch(r'(?:an? )?(?:(.+?) lintel over the gate|gate lintel of (.+))', p):
            yard.gate_lintel = _block(src, n, m[1] or m[2])
            continue
        if p in ('lanterns on the gate', 'lanterns over the gate', 'gate lanterns'):
            yard.gate_lanterns = True
            continue
        if m := re.fullmatch(r'(?:with )?corner pinnacles?(?: of (.+?))?( with lanterns?)?', p):
            yard.pinnacles, yard.pinnacle_lanterns = (_block(src, n, m[1]) if m[1] else 'yes'), bool(m[2])
            continue
        m = re.fullmatch(TO, p)
        if m and m[2] not in DOOR:                      # 'spruce fence to the lean-to': its back edge
            if yard.to:
                _err(src, n, f"'{p}': the fence runs to one building, said once")
            yard.to, p = m[2].removeprefix('the '), m[1] or ''
            if not p:
                continue
        if m := re.fullmatch(r'(?:running )?from (\d+)(?: blocks?)? from (?:the )?front(?: back)?', p):
            yard.wall_from = int(m[1])                  # a back yard's wall: from there back
            continue
        if m := re.fullmatch(rf'(\d+)(?: blocks?)? clear (?:at|along|of|on) the ({SIDE})', p):   # '2 clear at the right'
            for part in m[2].split('+'):
                for side in SIDES[part.removesuffix(' side')]:
                    yard.clear[side] = int(m[1])
            continue
        if m := re.fullmatch(IN_FROM, p):              # '2 in from the edge': the fence's line, no lane
            margin = int(m[1])
            continue
        if m := re.search(r'(?:,? )(\d+)(?: blocks?)? in from the (?:site.s |plot.s )?edges?$', p):
            _err(src, n, f"'{p}': the yard's edge is a part of its own, for the fence, the wall and the "
                         f"path alike: write it like 'oak fence, {m[1]} in from the edge'")
        if m := re.fullmatch(rf'(?:(.*\bgated?\b.*?),? )?{FROM}', p):   # 'gate 9 from left', or on its own
            if yard.gate_at:
                _err(src, n, f"'{p}': the gate hangs in one place, said once")
            yard.gate_at, p = (m[3], int(m[2])), m[1] or ''
            if not p:
                continue
        if re.search(r'\bgated?\b.*\b\d+(?: blocks?)? from (?:the )?(?:front|back)\b', p):
            _err(src, n, f"'{p}': the gate hangs in the yard's front edge, so count it from the left or "
                         f"right edge of the site, like 'gate 2 wide, 9 from left'")
        got = _noun_phrase(p)
        if re.fullmatch(r'\d+ (wide|tall|high)', p):    # a size on its own: said for a part below
            sizes.append(p)
            continue
        if got is None:
            if re.search(r'\b(back|side|left|right) door\b|\bto the back\b', p):
                _err(src, n, "a path goes to the front door so far: write 'path to the door'")
            if ground is not None:
                _err(src, n, f"'{p}' is extra: the yard has one ground, like '{EXAMPLE}'")
            ground = p
            continue
        noun, words, size, unit, tail = got
        if noun == 'gate' and tail == 'at the back':
            yard.gate_back = True
        if noun in said:
            _err(src, n, f"the {noun} is said twice on this line")
        if tail and not re.fullmatch(TAILS[noun], tail):
            _err(src, n, f"'{p}': write it like '{EXAMPLE}'")
        if size and (unit == 'wide') != (noun in ('path', 'lane', 'gate')):
            _err(src, n, f"'{p}': a path, lane or gate is so many wide, a fence or wall so many tall")
        said[noun] = (words, size, p)
        if noun == 'lane' and (m := re.fullmatch(ALONG, tail)):
            got = {w for part in m[1].split('+') for w in SIDES[part.removesuffix(' side')]}
            yard.lane_sides = tuple(w for w in ('front', 'back', 'left', 'right') if w in got)
        if noun in ('fence', 'wall') and (m := re.fullmatch(ALONG, tail)):
            got = {w for part in m[1].split('+') for w in SIDES[part.removesuffix(' side')]}
            yard.sides = tuple(w for w in ('front', 'back', 'left', 'right') if w in got)
    if 'fence' in said and 'wall' in said:
        _err(src, n, "the yard has a fence or a wall round it, not both: keep one")
    for p in sizes:
        k, unit = int(p.split()[0]), {'high': 'tall'}.get(p.split()[1], p.split()[1])
        whose = [noun for noun in (('path', 'lane', 'gate') if unit == 'wide' else ('fence', 'wall')) if noun in said]
        if len(whose) != 1 or said[whose[0]][1]:
            _err(src, n, f"say what is {p} in its own part, like '3 wide path to the door', "
                         f"'gravel lane 2 wide' or 'wall of stone bricks 2 tall'")
        said[whose[0]] = (said[whose[0]][0], k, said[whose[0]][2])
    if margin and 'lane' in said and not yard.lane_sides:
        _err(src, n, "the yard is inside the lane already: say the lane ('gravel lane 2 wide') or how far "
                     "in the yard is with no lane ('2 in from the edge'), not both")
    if not ground and not said and not margin:
        _err(src, n, f"say what is in the yard, like '{EXAMPLE}'")
    if 'gate' in said and not ({'fence', 'wall'} & set(said)):
        _err(src, n, "a gate hangs in the yard's fence or wall: add one, like 'spruce fence, gate'")
    if yard.gate_at and 'gate' not in said:
        _err(src, n, f"say what hangs there, like 'gate, {yard.gate_at[1]} from {yard.gate_at[0]}'")
    if yard.to and not ({'fence', 'wall'} & set(said)):
        _err(src, n, f"say what runs to the {yard.to}, like 'spruce fence to the {yard.to}'")
    if (yard.crenellated or yard.coping) and 'wall' not in said:
        _err(src, n, f"only a wall has {'merlons' if yard.crenellated else 'a coping'}: write it like 'yard: grass, "
                     f"walled, 3 tall, crenellated, polished diorite coping'")
    if (yard.gate_posts or yard.gate_lintel or yard.gate_lanterns) and 'gate' not in said:
        _err(src, n, "gate posts, a lintel and lanterns stand at the gate: add 'gate'")
    if (yard.gate_lintel or yard.gate_lanterns) and not yard.gate_posts:
        _err(src, n, "the lintel and lanterns stand on the gate posts: say them, like 'deepslate brick gate posts'")
    if yard.pinnacles and not (yard.crenellated and 'wall' in said):
        _err(src, n, "corner pinnacles stand on a crenellated wall's corners: write it like 'yard: grass, walled, "
                     "crenellated, corner pinnacles of polished diorite with lanterns'")
    if yard.gate_back and yard.sides and 'back' not in yard.sides:
        _err(src, n, "a gate at the back hangs in the back edge: put the wall 'along the back' too")
    if 'gate' in said and yard.sides and 'front' not in yard.sides and not yard.gate_back:
        _err(src, n, "the gate hangs where the path comes in, at the front: put the fence 'along the front' too")
    if ground:
        yard.ground = GROUNDS.get(ground) or _block(src, n, ground)
    if 'path' in said:
        words, yard.path_wide, _ = said['path']
        yard.path = True
        yard.path_block = path_block(src, n, words) if words else yard.path_block
    if 'lane' in said and yard.lane_sides:              # along some sides: under the yard's edge there, no inset
        words, wide, _ = said['lane']
        yard.paved = (_block(src, n, words) if words else yard.lane_block, wide or LANE)
    elif 'lane' in said:
        words, wide, _ = said['lane']
        yard.lane, yard.lane_block = wide or LANE, _block(src, n, words) if words else yard.lane_block
    if margin:
        yard.lane, yard.lane_block = margin, ''
    for noun in ('fence', 'wall'):
        if noun in said:
            words, tall, _ = said[noun]
            yard.fence, yard.tall = noun, tall or TALL[noun]
            yard.fence_block = words and (fence_of(src, n, words) if noun == 'fence' else _block(src, n, words))
    if 'gate' in said:
        yard.gate = True
        yard.gate_block = said['gate'][0] and gate_of(src, n, said['gate'][0])
        yard.gate_wide = said['gate'][1]
    if yard.gate_wide and yard.path_wide > yard.gate_wide:
        _err(src, n, f"the path comes in through the gate: make the gate {yard.path_wide} wide, or the path narrower")
    return yard


def path_block(src, n, words):
    """A path's block: 'dirt' or 'dirt path' -> dirt_path; 'gravel' -> gravel."""
    name = '_'.join(words.split())
    return name + '_path' if name + '_path' in PALETTE else _block(src, n, words)


def fence_of(src, n, words):
    """A fence's block: 'spruce', 'spruce fence', 'spruce planks' -> spruce_fence."""
    block = _block(src, n, words)
    wood = block.removesuffix('_fence').removesuffix('_planks')
    if wood + '_fence' not in PALETTE:
        fences = sorted(k[:-6].replace('_', ' ') for k in PALETTE if k.endswith('_fence'))
        _err(src, n, f"there is no fence of '{words}': the fences are {', '.join(fences)}")
    return wood + '_fence'


def gate_of(src, n, words):
    """A gate's block: 'spruce' -> spruce_fence_gate."""
    wood = fence_of(src, n, words).removesuffix('_fence')
    if wood + '_fence_gate' not in PALETTE:
        gates = sorted(k[:-11].replace('_', ' ') for k in PALETTE if k.endswith('_fence_gate'))
        _err(src, n, f"there is no gate of '{words}': the gates are {', '.join(gates)}")
    return wood + '_fence_gate'


# ------------------------------------------------------------------ laying out
def far_edges(site, yard):
    """(x, z) of the yard's right and back edges: the site's, in by the lane
    (or the inset), or by `2 clear at the right and back` on those sides."""
    return (site.width - 1 - max(yard.lane, yard.clear.get('right', 0)),
            site.depth - 1 - max(yard.lane, yard.clear.get('back', 0)))


def lay_out_yard(src, n, site, yard, xs, end, patio_block):
    """The path's blocks, from the yard's front edge to `end` (the z of the
    block in front of the lowest front step), centred on `xs` (the front
    steps' x); where it comes into the yard (the opening in a fence), and
    the fence's blocks round the yard's edge; and the blocks a fence or
    gate is made of, when the line gives none."""
    lo, (x1, z1) = yard.lane, far_edges(site, yard)
    wide = yard.gate_wide or yard.path_wide or len(xs)  # the opening
    x0 = min(xs) - (wide - len(xs) + 1) // 2           # can't be centred: the extra block on the left
    if yard.gate_at and yard.gate_back:                 # a gate at the back: the path still to the front door
        edge, k = yard.gate_at
        g0 = k if edge == 'left' else site.width - 1 - k - (wide - 1)
        yard.gap = [(x, z1) for x in range(g0, g0 + wide)]
        wide = yard.path_wide or len(xs)
        x0 = min(xs) - (wide - len(xs) + 1) // 2
    elif yard.gate_at:                                  # 'gate 9 from left': its outer block there
        edge, k = yard.gate_at
        x0 = k if edge == 'left' else site.width - 1 - k - (wide - 1)
        if x0 <= lo or x0 + wide - 1 >= x1:
            _err(src, n, f"the gate hangs in the yard's front edge, between its corners: from left, "
                         f"{lo + 1} to {x1 - wide}")
    if not (yard.gate_at and yard.gate_back):
        yard.gap = [(x, z1 if yard.gate_back else lo) for x in range(x0, x0 + wide)]
    if yard.path:
        if end < lo:
            _err(src, n, "there is no room for the path: the front steps reach the yard's edge; "
                         "move the house back with at:, or make the lane narrower")
        pw = yard.path_wide or (len(xs) if yard.gate_wide else wide)   # through the gate, from its left
        px = x0 + (wide - pw) // 2 if (yard.gate_at or yard.gate_wide) and not yard.gate_back else x0
        yard.paths = [(x, z) for x in range(px, px + pw) for z in range(lo, end + 1)]
    if yard.fence:
        lay_out_walks(site, yard, z1)
    if yard.fence == 'fence' and not yard.fence_block:
        yard.fence_block = _fence(patio_block)
    if yard.gate and not yard.gate_block:
        wood = (yard.fence_block if yard.fence == 'fence' else _fence(patio_block)).removesuffix('_fence')
        yard.gate_block = wood + '_fence_gate' if wood + '_fence_gate' in PALETTE else 'oak_fence_gate'


def fence_to(src, n, yard, house, others):
    """`fence to the lean-to`: the z of that building's front (the house's
    for 'the house'), where the fence's back edge runs."""
    b = house if yard.to == 'house' else others.get(yard.to)
    if b is None:
        names = ', '.join(['house'] + list(others))
        _err(src, n, f"there is no building called {yard.to} for the fence to run to: the buildings are {names}")
    if b.box.z0 <= yard.lane:
        _err(src, n, f"the {yard.to} stands at the yard's front edge: the fence can't run to it")
    return b.box.z0


def lay_out_walks(site, yard, z1):
    """The fence's two runs from the opening, each all the way round the
    yard's edge (its back edge at z1: the yard's, or a building's front for
    `fence to the lean-to`) to the opening's other side: one leftwards,
    one rightwards, each block with its side."""
    lo, x1 = yard.lane, far_edges(site, yard)[0]
    g0, g1 = (yard.gap[0][0], yard.gap[-1][0]) if yard.gate or not (yard.sides and 'front' not in yard.sides) \
        else (lo + 1, lo)                               # a wall at the back with no gate: no opening
    if yard.gate_back or yard.sides and 'front' not in yard.sides:   # from the back edge, round each way
        loop = [(x, z1, 'back') for x in range(g0 - 1, lo - 1, -1)] + [(lo, z, 'left') for z in range(z1 - 1, lo - 1, -1)] + \
               [(x, lo, 'front') for x in range(lo + 1, x1)] + [(x1, z, 'right') for z in range(lo, z1)] + \
               [(x, z1, 'back') for x in range(x1, g1, -1)]
        loop = [c for c in loop if lo <= c[0] <= x1]
        yard.walks = [loop, loop[::-1]]
        return
    loop = [(x, lo, 'front') for x in range(g0 - 1, lo - 1, -1)] + [(lo, z, 'left') for z in range(lo + 1, z1 + 1)] + \
           [(x, z1, 'back') for x in range(lo + 1, x1)] + [(x1, z, 'right') for z in range(z1, lo, -1)] + \
           [(x, lo, 'front') for x in range(x1, g1, -1)]
    loop = [c for c in loop if lo <= c[0] <= x1]
    yard.walks = [loop, loop[::-1]]


# ------------------------------------------------------------------ building
NATURAL_GROUND = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'mycelium', 'moss_block', 'mud',
                  'sand', 'red_sand', 'gravel', 'dirt_path', 'snow_block'}   # a yard's ground that is the site's


def build_yard_ground(w, site, yard):
    """The lane round the site's edge and the yard's ground inside it, in the
    ground's layer. The lane is the site's (world.site_ground), and the yard's
    ground too when it is earth (NATURAL_GROUND: grass, dirt, gravel...); a
    paved yard (`yard: cobblestone`) is the building's, counted as laid."""
    xr, zb = site.width - 1 - yard.clear.get('right', 0), site.depth - 1 - yard.clear.get('back', 0)   # the lane's
    for x in range(site.width):
        for z in range(site.depth):
            within = x <= xr and z <= zb                # not in the strip kept clear
            lane = min(x, z, xr - x, zb - z) < yard.lane and within
            with site_ground() if lane and yard.lane_block or yard.ground in NATURAL_GROUND else nullcontext():
                w.put(x, -1, z, yard.lane_block if lane and yard.lane_block else yard.ground)
            if yard.paved and within:                   # a lane along some sides only
                off = {'front': z, 'back': zb - z, 'left': x, 'right': xr - x}
                if min(off[k] for k in yard.lane_sides) < yard.paved[1]:
                    with site_ground():
                        w.put(x, -1, z, yard.paved[0])


def wear(w, site, yard, level):
    """Trodden patches of yard.worn in the yard's free ground inside its
    edge: one a row, front to back, the first 2 in from the left, each the
    next 2 to the left, wrapping round the yard's width; only on the yard's
    own ground with nothing standing on it, and none behind a building
    (yard.behind: each one's (x0, x1, z0, z1))."""
    lo = yard.lane + 1 if yard.fence else yard.lane
    (x1, z1), x0, z0 = far_edges(site, yard), lo, lo
    wide = x1 - x0 + 1
    for k, z in enumerate(range(z0, z1 + 1)):
        x = x0 + (2 - 2 * k) % wide
        y = level(site, x, z)
        got = w.get(x, y - 1, z)
        if any(bx0 <= x <= bx1 and z > bz1 for bx0, bx1, _, bz1 in yard.behind):
            continue
        with site_ground():
            if got and got.name == yard.ground and not any(w.get(x, y + d, z) for d in range(3)):
                w.put(x, y - 1, z, yard.worn)


def build_path(w, yard):
    """The path, in the ground's layer."""
    for x, z in yard.paths:
        w.put(x, -1, z, yard.path_block)


def build_fence(src, n, w, site, box, yard, boxes=()):
    """Nothing of the house in the lane's walking room; then the fence (or
    wall) round the yard's edge, from the opening round each way until it
    meets a building (`boxes`: each building's (x0, x1, z0, z1)), the
    house's foot under a wall of its walls, and a gate in the opening ->
    the wall's blocks, for weathering."""
    for (x, y, z), _ in w.items():
        if 0 <= y <= 2 and min(x, z, site.width - 1 - x, site.depth - 1 - z) < yard.lane:
            _err(src, n, f"the house stands in the lane (at x = {x}, z = {z}): move it with at:, "
                         f"or make the lane narrower" if yard.lane_block else
                         f"the house stands outside the yard (at x = {x}, z = {z}): move it with at:, "
                         f"or bring the yard nearer the site's edge")
    inside = lambda x, z: any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in boxes)   # noqa: E731
    yard.ring, on = [], yard.sides or ('front', 'back', 'left', 'right')
    back = yard.gate_back or 'front' not in on
    for walk in yard.walks:                             # each run ends where it meets a building
        stop = (lambda x, z, side: w.get(x, 0, z) or side not in on) if back else \
            (lambda x, z, side: inside(x, z))           # a back wall: at what stands in its way, or past its sides
        run = next((walk[:k] for k, (x, z, side) in enumerate(walk) if stop(x, z, side)), walk)
        behind = (yard.wall_from - 1 if yard.wall_from >= 0 else max((b[3] for b in boxes), default=-1)) \
            if back else -1                             # behind every building, or from where it says
        yard.ring += [(x, z) for x, z, side in run if side in on and (x, z) not in yard.ring and z > behind]
    rows = range(0, yard.tall)
    for x, z in yard.ring + (yard.gap if yard.gate else []):
        if any(w.get(x, y, z) for y in rows):
            _err(src, n, f"the {yard.fence} would run into the house at x = {x}, z = {z}: move the house "
                         f"with at:, or make the lane narrower")
    walled = []
    for x, z in yard.ring:
        for y in rows:
            if yard.fence == 'fence':
                w.put(x, y, z, yard.fence_block)
            else:
                w.put(x, y, z, yard.fence_block or (box.foot if y == 0 and box.foot else box.walls))
                walled.append((x, z))
    if yard.fence == 'wall' and (yard.crenellated or yard.coping):
        top_of_wall(w, box, yard)
    for x, z in yard.gap if yard.gate else []:
        w.put(x, 0, z, yard.gate_block, axis='x')
    if yard.gate and yard.gate_posts:
        dress_gate(w, yard)
    return walled


def dress_gate(w, yard):
    """A post of yard.gate_posts either side of the gate, from the ground up
    `gate_tall` rows (a row over the wall when not said), the wall's blocks
    and anything over them there taken out; a lintel across the posts and
    the gate on them; a lantern over each post (on the lintel)."""
    xs, z = sorted(x for x, _ in yard.gap), yard.gap[0][1]
    tall = yard.gate_tall or yard.tall + 1
    posts = (xs[0] - 1, xs[-1] + 1)
    for x in posts:
        for y in range(0, tall + 3):
            w.remove(x, y, z)
        w.fill(x, 0, z, x, tall - 1, z, yard.gate_posts)
    top = tall
    if yard.gate_lintel:
        w.fill(posts[0], tall, z, posts[1], tall, z, yard.gate_lintel, axis='x')
        top = tall + 1
    if yard.gate_lanterns:
        for x in posts:
            w.put(x, top, z, 'lantern')


def top_of_wall(w, box, yard):
    """A yard wall's top: merlons on its row over the wall, every other block
    counted from the nearer corner of the yard's edge along each side (as a
    parapet's, roof.crenellate), and a coping slab on every column, on a
    merlon or on the wall between them, as the greymantle watch tower's yard."""
    from types import SimpleNamespace
    from .roof import cope, coping_slab, crenellate
    block = yard.fence_block or box.walls
    loop = [(x, z) for x, z, _ in yard.walks[0]] if yard.walks else yard.ring
    xs, zs = [x for x, _ in loop], [z for _, z in loop]
    edge = SimpleNamespace(x0=min(xs), x1=max(xs), z0=min(zs), z1=max(zs), shape='')
    ring = set(yard.ring)
    if yard.crenellated:
        crenellate(w, edge, yard.tall, block, lambda x, z: (x, z) not in ring)
    if yard.coping:
        cope(w, yard.ring, yard.tall - 1, coping_slab(yard.coping, block))
    if yard.pinnacles:                                  # each corner: the wall up the merlon's row, the block on it
        for x, z in ((edge.x0, edge.z0), (edge.x1, edge.z0), (edge.x0, edge.z1), (edge.x1, edge.z1)):
            if (x, z) not in ring:
                continue
            w.put(x, yard.tall, z, block)
            w.put(x, yard.tall + 1, z, block if yard.pinnacles == 'yes' else yard.pinnacles)
            if yard.pinnacle_lanterns:
                w.put(x, yard.tall + 2, z, 'lantern')
