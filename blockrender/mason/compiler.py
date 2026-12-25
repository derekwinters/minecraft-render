"""Mason: compile a small plain-text build file into a blockrender World.

A Mason file is a list of lines, one fact per line: a word, a colon, then
what it says:

    box: 7 wide, 5 deep, 4 tall
    doors: front and left, oak
    roof: gable, oak

The language reference is docs/tools/mason.md. This file follows it top
to bottom: the parts a house is made of, how each line is read (word by
word, in the order of the reference's table), then how a house is built,
from the ground up.

Coordinates follow the repo: x left to right, y up, z into the build. The
site's ground is the block layer y = -1, so a box's floor is level with the
ground and its walls start at y = 0, unless it is raised or sunk.
"""
import dataclasses
import difflib
import os
import re
from dataclasses import dataclass, field

from ..palette import CRACKED_FOR, PALETTE, STAIRS_FOR
from ..world import World

CHUNK = 16                    # blocks along one side of a Minecraft chunk
GROUND = 'grass_block'        # the site's ground
EARTH = 'dirt'                # under the ground, as deep as a sunk box needs
WALL_BLOCK = 'stone_bricks'   # what each part is made of when the file names nothing
UPPER_FLOOR_BLOCK = 'oak_planks'   # the floors between storeys
PLINTH_BLOCK = 'cobblestone'
DOOR_BLOCK = 'oak_door'
PATIO_BLOCK = 'oak_planks'    # a patio's or balcony's
WINDOW_BLOCK = 'glass_pane'
ROOF_BLOCK = 'oak'
CHIMNEY_BLOCK = 'bricks'
HEARTH_BLOCK = 'campfire'     # the fire in a hearth
LADDER_BLOCK = 'ladder'       # the way up between storeys, when there are no stairs
PATIO_DEPTH = 3               # a patio's depth (and a balcony's on posts) when the file gives none
ROOF_STYLES = ('gable', 'hip', 'shed', 'flat')
OUT = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}   # the way each wall faces
FACING = {(0, -1): '-z', (0, 1): '+z', (-1, 0): '-x', (1, 0): '+x'}


class MasonError(Exception):
    """A mistake in a Mason file, with the file name and line number."""


# -------------------------------------------------------------------- parts
@dataclass
class Site:
    width: int            # in blocks: chunks across x 16
    depth: int


@dataclass
class Box:
    width: int            # along x
    depth: int            # along z
    height: int           # wall height of one storey in blocks, above its floor
    walls: str = ''       # block names, filled in from 'walls:', 'floor:' and 'corners:'
    upstairs: str = ''    # the walls' block above the ground storey; '' means the walls'
    foot: str = ''        # the ground storey's bottom row of wall; '' means the walls'
    floor: str = ''
    upper_floor: str = '' # the floors between storeys
    corners: str = ''     # corner posts; '' means the walls' block
    x0: int = 0           # front-left corner, set once the site is known
    z0: int = 0
    base: int = 0         # y of the lowest wall layer (the floor is at base - 1)
    storeys: int = 1      # storeys stacked, each `height` tall, with a floor between
    jetty: int = 0        # blocks the storeys above the ground one stick out at the front
    jetty_sides: bool = False   # and at both sides
    cellar: int = 0       # rows of headroom in a cellar under the ground floor; 0 means none
    weathered: bool = False   # cracked and mossy blocks mixed into the walls

    def storey_base(self, i):
        """y of the lowest wall layer of storey i (0 is the ground storey)."""
        return self.base + i * (self.height + 1)

    def storey_box(self, i):
        """Storey i's walls as a box of their own: above the ground storey,
        as much bigger as the jetty sticks out."""
        j = self.jetty if i else 0
        s = j if self.jetty_sides else 0
        return dataclasses.replace(self, x0=self.x0 - s, width=self.width + 2 * s, z0=self.z0 - j,
                                   depth=self.depth + j)

    def walls_of(self, i):
        """The block of storey i's walls."""
        return self.upstairs if i and self.upstairs else self.walls

    top = property(lambda self: self.storey_base(self.storeys) - 2)    # y of the highest wall layer
    cellar_floor = property(lambda self: self.base - 2 - self.cellar)   # y of the cellar's floor
    x1 = property(lambda self: self.x0 + self.width - 1)               # the back-right corner
    z1 = property(lambda self: self.z0 + self.depth - 1)


@dataclass
class Stairs:
    """A straight flight up to each floor above, in place of the ladder."""
    block: str            # a stairs block
    along: str = ''       # the inside wall it climbs along: 'back' or 'left', set when built
    cells: list = field(default_factory=list)   # (x, y, z) of each stair, set when built


@dataclass
class Plinth:
    """What a raised box stands on: a solid block under its footprint."""
    height: int           # blocks above the ground
    block: str


@dataclass
class Wing:
    """A second, smaller box joined to one side of the box, its back wall in
    line with the box's, sharing the box's side wall."""
    right: bool           # on the box's right (else its left)
    wide: int             # blocks it sticks out from the box's side wall
    deep: int
    storeys: int = 0      # fewer storeys than the box; 0 means as many
    box: Box | None = None   # the wing as a box (the shared wall included), set when built
    roof_y: int = 0       # y of its roof's ridge (a shed's high side), set when built
    shed_y: tuple = ()    # (low, high): y of a shed's outer and inner rows, set when built


@dataclass
class Door:
    """Two-high doors, one or two blocks wide, each in the middle of a wall:
    the box's front, back, left or right wall, or the wing's front wall."""
    block: str            # a door block
    places: list = field(default_factory=lambda: ['front'])   # 'front', 'back', 'left', 'right', 'wing front'
    wide: int = 1         # 2: a pair of doors side by side
    at: dict = field(default_factory=dict)      # {place: (x, y, z) of its (first) lower half}, set when built

    @property
    def cells(self):
        """(x, y, z) of every door's lower half, the second of a pair next along its wall."""
        return [(cx, y, cz) for place, (x, y, z) in self.at.items() for cx, cz in _pair(place, x, z, self.wide)]


@dataclass
class Patio:
    """A deck across the whole front of the box, level with its floor."""
    depth: int            # blocks out from the front wall
    block: str
    roofed: bool = False  # a lean-to roof over it, on two posts
    z0: int = 0           # its front edge, set when built
    roof_y: tuple = ()    # (low, high): y of its roof's front and back rows, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built


@dataclass
class Balcony:
    """The upper storey's floor carried out over the patio (or, on posts,
    over the ground), with a fence round its edge and a door onto it."""
    block: str
    on_posts: bool = False   # a post under each outer corner
    fence: str = ''       # set when built
    door: tuple = ()      # (x, y, z) of its door's lower half, set when built
    z0: int = 0           # its front edge, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built


@dataclass
class Windows:
    """The same number of windows in every wall, each one block wide or a
    pair; the storeys above the ground one may have a number or size of their own."""
    per_wall: int
    block: str
    tall: int = 1         # blocks high, up from one block above the floor
    upstairs: dict = field(default_factory=dict)   # {'per_wall': 1, 'tall': 1}: above the ground storey
    wide: int = 1         # 2: a pair side by side
    cells: list = field(default_factory=list)   # (x, y, z) of each window's lowest blocks, set when built

    def of(self, storey, what):
        """Storey `storey`'s 'per_wall', 'tall' or 'wide'."""
        return self.upstairs.get(what, getattr(self, what)) if storey else getattr(self, what)


@dataclass
class Roof:
    style: str            # 'gable', 'hip', 'shed' or 'flat'
    block: str            # a stairs block
    ridge_y: int = 0      # y of the top roof layer (a shed's back edge), set when built
    ridge_along: str = '' # 'x' or 'z', set when built
    parapet: bool = False # a flat roof's edge: a ring of wall in place of the overhang
    steep: bool = False   # climbs twice as fast, full blocks under the stairs
    ridge: str = ''       # 'x' (side to side) or 'z' (front to back) when the file says; '' means the longer side
    wing_shed: bool = False   # the wing gets a lean-to against the box's wall, not the box's style


@dataclass
class Tower:
    """A square box in a corner of the box, its two outer walls in line
    with the box's, rising through the roof with storeys of its own."""
    place: str            # a corner: 'front left', 'back right', ...
    wide: int             # along both sides
    storeys: int          # counted from the ground, more than the box's
    box: Box | None = None   # the tower as a box, set when built
    roof_y: int = 0       # y of its roof's top, set when built


@dataclass
class Chimney:
    """A one-block column outside the box: beside a side wall at one corner,
    or against the middle of a wall, with a hearth in the wall if asked."""
    place: str            # a wall ('left': against its middle) or a corner ('back right')
    block: str
    hearth: bool = False  # a fire in the wall at floor level, the chimney behind it
    fire: tuple = ()      # (x, y, z) of the fire, set when built
    x: int = 0            # the column, set when built
    z: int = 0
    top: int = 0          # y of its top block

    wall = property(lambda self: self.place if self.place in OUT else '')
    back = property(lambda self: 'back' in self.place)
    right = property(lambda self: 'right' in self.place)


@dataclass
class Build:
    """What a Mason file compiled to: the parts, and their blocks."""
    name: str
    site: Site
    box: Box
    world: World
    roof: Roof | None = None
    plinth: Plinth | None = None
    sunk: int = 0         # blocks the floor is below the ground
    door: Door | None = None
    windows: Windows | None = None
    chimney: Chimney | None = None
    ladder: list = field(default_factory=list)  # (x, y, z) of each ladder block
    patio: Patio | None = None
    steps: list = field(default_factory=list)   # (x, y, z) of each step outside a door
    stairs: Stairs | None = None
    wing: Wing | None = None
    said: dict = field(default_factory=dict)   # {word: what its line says, as written}
    words: dict = field(default_factory=dict)  # {word: the word as written ('doors')}
    balcony: Balcony | None = None
    cellar_ladder: list = field(default_factory=list)   # (x, y, z) of each block of the ladder down
    trim: list = field(default_factory=list)   # (x, y, z) of each lintel and sill
    tower: Tower | None = None


# ------------------------------------------------------------ reading a line
def _err(src, n, msg):
    raise MasonError(f'{src}:{n}: {msg}')


def _hint(word, choices):
    near = difflib.get_close_matches(word, choices, n=1)
    return f" Did you mean '{near[0]}'?" if near else ''


def _phrases(value):
    """A line's parts: split at commas, or at 'and' ('front and back')."""
    return [p.strip() for p in re.split(r',|\band\b', value) if p.strip()]


def _flag(value, words):
    """Take any of `words` out of a line's parts, as a part of its own or in
    front of one ('steep gable') -> (whether one was there, the rest)."""
    found, rest = False, []
    for p in _phrases(value):
        w = next((w for w in words if p == w or p.startswith(w + ' ')), '')
        found, rest = found or bool(w), rest + ([p[len(w):].strip()] if p != w else [])
    return found, ', '.join(rest)


def _place(p, places):
    """'the left wall', 'left side' -> 'left' when that is one of `places`."""
    bare = re.sub(r'^the |\s(wall|side)$', '', p)
    return bare if bare in places else p


def _parts(src, n, value, read, example):
    """Split a line into its parts, in any order: one that `read` knows (it
    returns None for anything else) and a block, in plain words. Either may
    be left out (None). Anything more is a mistake; `example` shows the line."""
    known, block = None, None
    for p in _phrases(value):
        got = read(p)
        if got is not None and known is None:
            known = got
        elif got is None and block is None:
            block = p
        else:
            _err(src, n, f"'{p}' is extra: write it like '{example}'")
    return known, block


def _number(pattern):
    """A `read` for _parts: a phrase matching `pattern` -> its first number."""
    def read(p):
        m = re.fullmatch(pattern, p)
        return int(m[1]) if m and int(m[1]) else None
    return read


def _front(src, n, value, example, read=lambda p: None):
    """_parts of a line for a part that goes only at the front so far (a
    patio or balcony): 'front' may be written or left out."""
    parts, what = [_place(p, OUT) for p in _phrases(value)], example.split(':')[0]
    if {'back', 'left', 'right'} & set(parts):
        _err(src, n, f"a {what} can only go at the front so far: write '{what}: front'")
    return _parts(src, n, ', '.join(p for p in parts if p != 'front'), read, example)


def _block(src, n, words, default=None):
    """A block written in plain words ('stone bricks', 'oak logs', 'stone
    brick') -> its palette name. A wood alone ('oak') means its planks.
    No words: `default`."""
    if not words:
        return default
    name = '_'.join(words.split())
    for guess in (name, name.removesuffix('s'), name + 's', name + '_planks'):
        if guess in PALETTE:
            return guess
    _err(src, n, f"there is no block called '{words}'.{_hint(name, PALETTE).replace('_', ' ')}")


def _stair_block(src, n, words):
    """A roof's or stairs' block: 'oak', 'oak stairs', 'oak slabs', 'stone
    bricks' -> a stairs block."""
    name = re.sub(r'_slabs?$', '_stairs', '_'.join(words.split()))
    for guess in (name, name + '_stairs', name + '_planks'):
        if guess in PALETTE and PALETTE[guess].shape == 'stairs':
            return guess
        if guess in STAIRS_FOR:
            return STAIRS_FOR[guess]
    if name in PALETTE:
        _err(src, n, f"there are no stairs or slabs of '{words}'")
    return _block(src, n, words)                 # raises, with a suggestion


def _count(word, unit, example, then=''):
    """A reader for a line that is one number, its unit optional: for
    'sunk: 1 block', _count('sunk', 'block', 1) reads 1. `then` is a
    pattern for words that may follow ('tall')."""
    def read(src, n, value):
        got = _number(rf'(\d+)(\s+{unit}s?)?{then}')(value)
        if not got:
            _err(src, n, f"{word} should be how many {unit}s, like '{word}: {example}', not '{value}'")
        return got
    return read


def _sizes(src, n, value, example, words=('wide', 'deep', 'tall'), sides=()):
    """'7 wide, 5 deep, 4 tall' (any order; 'per storey' may follow 'tall'),
    with one of `sides` when given -> ({'wide': 7, ...}, side)."""
    size, side, what = {}, None, example.split(':')[0]
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)\s+([a-z]+)(\s+(per|each) storey)?', p)
        if p in sides and side is None:
            side = p
        elif m and m[2] == 'tall' and 'tall' not in words:
            _err(src, n, f"a {what} is as tall as the box: leave out '{p}'")
        elif not m or m[2] not in words or (m[3] and m[2] != 'tall') or not int(m[1]):
            _err(src, n, f"'{p}' is not a size: write it like '{example}'")
        elif m[2] in size:
            _err(src, n, f"'{m[2]}' is given twice")
        else:
            size[m[2]] = int(m[1])
    missing = [f'how {k}' for k in words if k not in size] + (['which side'] if sides and not side else [])
    if missing:
        _err(src, n, f"say {' and '.join(missing)} the {what} is, like '{example}'")
    return size, side


# ------------------------------------------------------- the words, in order
def _site(src, n, value):
    """'1x1 chunks' -> a Site."""
    m = re.fullmatch(r'(\d+)\s*x\s*(\d+)\s+chunks?', value)
    if not m:
        _err(src, n, f"site should look like '1x1 chunks', not '{value}'")
    return Site(int(m[1]) * CHUNK, int(m[2]) * CHUNK)


def _box(src, n, value):
    """'7 wide, 5 deep, 4 tall' -> a Box."""
    size, _ = _sizes(src, n, value, 'box: 7 wide, 5 deep, 4 tall')
    return Box(size['wide'], size['deep'], size['tall'])


def _storeys(src, n, value):
    """'2' -> 2. A cellar is not counted here: it has a line of its own."""
    if 'cellar' in value or 'basement' in value:
        _err(src, n, "the cellar goes on a line of its own, like 'cellar: 3 tall'")
    return _count('storeys', 'storey', 2)(src, n, value)


def _at(src, n, value):
    """'4 from left, 5 from front' -> (4, 5); 'middle' -> None (centred)."""
    if value in ('middle', 'centre', 'center'):
        return None
    spot = {}
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)\s+from\s+(left|front)', p)
        if not m:
            _err(src, n, f"'{p}' is not a place: write '4 from left' or '5 from front'")
        spot[m[2]] = int(m[1])
    if len(spot) != 2:
        _err(src, n, "at needs both, like 'at: 4 from left, 5 from front'")
    return spot['left'], spot['front']


def _raised(src, n, value):
    """'1 block on cobblestone' (or '1, cobblestone'; the block may be left out) -> a Plinth."""
    height, block = _parts(src, n, re.sub(r'\bon\b', ',', value), _number(r'(\d+)(\s+blocks?)?'),
                           'raised: 1 block on cobblestone')
    if not height:
        _err(src, n, "how high? Write it like 'raised: 1 block on cobblestone'")
    return Plinth(height, _block(src, n, block, PLINTH_BLOCK))


def _aged(block):
    """A block's (cracked, mossy) kinds, each None when the game has none."""
    return CRACKED_FOR.get(block), PALETTE.get('mossy_' + block) and 'mossy_' + block


def _wall_blocks(src, n, value):
    """'stone bricks, cobblestone at the foot, spruce upstairs, weathered'
    (any order; each may be left out) -> (the walls' block, the bottom row's
    or '', the block above the ground storey or '', whether weathered)."""
    weathered, value = _flag(value, ('weathered', 'worn'))
    marks = {'foot': r'(.+) at the (?:foot|bottom|base)', 'upstairs': r'upstairs (.+)|(.+) upstairs',
             'walls': r'(.+)'}
    got = {}
    for p in _phrases(value):
        kind, m = next((k, m) for k, pat in marks.items() if (m := re.fullmatch(pat, p)))
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like "
                         f"'walls: stone bricks, cobblestone at the foot, spruce upstairs'")
        got[kind] = m[1] or m[2]
    blocks = (_block(src, n, got.get('walls'), WALL_BLOCK), _block(src, n, got.get('foot'), ''),
              _block(src, n, got.get('upstairs'), ''))
    if weathered and not any(any(_aged(b)) for b in blocks):
        can = [k for k in PALETTE if any(_aged(k))]
        _err(src, n, f"{' and '.join(b for b in blocks if b).replace('_', ' ')} can't weather: "
                     f"only {', '.join(can).replace('_', ' ')} have cracked or mossy kinds")
    return (*blocks, weathered)


def _floor(src, n, value):
    """The floors' block. A number here is most likely meant as storeys."""
    if re.fullmatch(r'\d+', value):
        _err(src, n, f"'floor:' is what the floors are made of; for how many storeys, "
                     f"write 'storeys: {value}'")
    return _block(src, n, value)


def _wing(src, n, value):
    """'right, 5 wide, 3 deep, 1 storey' (any order; the storeys may be left
    out: as many as the box) -> a Wing."""
    storeys, rest, example = 0, [], 'wing: right, 5 wide, 3 deep, 1 storey'
    for p in _phrases(value):
        if re.search(r'\b(roof|shed|lean-to|gable|hip|flat)\b', p):
            _err(src, n, "the wing's roof goes on the roof line, like 'roof: gable, oak, shed on the wing'")
        m = re.fullmatch(r'(\d+)[\s-]+(storey|story|stories|storeys)( tall| high)?', p)
        if not m and re.search(r'\b(storey|story|stories|storeys|floors?|lower)\b|\d+ (tall|high)', p):
            _err(src, n, f"a wing's storeys are as tall as the box's; for a lower wing, say how many "
                         f"storeys, like '{example}'")
        if m and storeys:
            _err(src, n, f"'{p}' is extra: say how many storeys once, like '{example}'")
        storeys, rest = (int(m[1]), rest) if m else (storeys, rest + [p])
    size, side = _sizes(src, n, ', '.join(rest), 'wing: right, 5 wide, 3 deep', ('wide', 'deep'), ('left', 'right'))
    return Wing(side == 'right', size['wide'], size['deep'], storeys)


DOOR_PLACES = {'front': 'front', 'back': 'back', 'left': 'left', 'right': 'right',
               'wing front': 'wing front', 'wing': 'wing front', 'front of the wing': 'wing front'}


def _door(src, n, value):
    """'front and back, oak, 2 wide' (any order; places, block and width
    may be left out) -> a Door."""
    places, rest, wide = [], [], 0
    for p in _phrases(value):
        p, m = _place(p, DOOR_PLACES), re.fullmatch(r'(\d+)(\s+blocks?)?\s+wide', p)
        if p in DOOR_PLACES:
            places.append(DOOR_PLACES[p])
        elif m and not wide:
            wide = int(m[1])
            if wide not in (1, 2):
                _err(src, n, f"a door is 1 or 2 wide (a pair), not {wide}: write it like 'door: front, oak, 2 wide'")
        elif m or re.fullmatch(r'double( doors?)?|pair( of doors)?', p):
            _err(src, n, f"'{p}' is extra: say how wide once, like 'door: front, oak, 2 wide'" if m else
                         "for a pair of doors, say how wide, like 'door: front, oak, 2 wide'")
        elif re.fullmatch(r'\d+(\s+blocks?)?\s+(tall|high)', p):
            _err(src, n, "a door is always 2 high: leave out the height, like 'door: front, oak, 2 wide'")
        elif p.startswith('wing '):
            _err(src, n, "a door can go in the front, back, left or right wall, or the wing front, "
                         "so far: write 'doors: front and left' or 'doors: front and wing front'")
        else:
            rest.append(p)
    _, p = _parts(src, n, ', '.join(rest), lambda p: None, 'door: front, oak')
    places, wide = list(dict.fromkeys(places)) or ['front'], wide or 1
    name = '_'.join(p.split()) if p else DOOR_BLOCK
    for guess in (name, name + '_door'):
        if guess in PALETTE and PALETTE[guess].shape == 'door':
            return Door(guess, places, wide)
    doors = [k[:-5] for k, m in PALETTE.items() if m.shape == 'door' and k.endswith('_door')]
    hint = _hint(name.removesuffix('_door'), doors).replace('_', ' ')
    _err(src, n, f"there is no door of '{p}'.{hint} Doors: {', '.join(doors).replace('_', ' ')}")


def _jetty(src, n, value):
    """'1 block at the front' or 'front and sides' (the number may be left
    out: 1 block) -> (blocks out, whether at the sides too)."""
    depth, sides = None, False
    for p in _phrases(re.sub(r'\bat\b', ',', value)):
        p, m = _place(p, ('front', 'sides')), re.fullmatch(r'(\d+)(\s+blocks?)?', p)
        if m and int(m[1]) and depth is None:
            depth = int(m[1])
        elif p in ('sides', 'both sides'):
            sides = True
        elif p in ('back', 'left', 'right', 'left side', 'right side'):
            _err(src, n, "a jetty is at the front, or the front and sides, so far: "
                         "write 'jetty: 1 block at the front' or 'jetty: front and sides'")
        elif p != 'front':
            _err(src, n, f"'{p}' is extra: write it like 'jetty: 1 block at the front'")
    return depth or 1, sides


def _patio(src, n, value):
    """'front, 3 deep, oak, roofed' (any order; each part may be left out) -> a Patio."""
    roofed, value = _flag(value, ('roofed', 'covered', 'with a roof'))
    depth, block = _front(src, n, value, 'patio: front, 3 deep, oak',
                          _number(r'(\d+)(\s+blocks?)?(\s+deep)?'))
    return Patio(depth or PATIO_DEPTH, _block(src, n, block, PATIO_BLOCK), roofed)


def _balcony(src, n, value):
    """'front, oak, on posts' (any order; each may be left out) -> a Balcony."""
    on_posts, value = _flag(value, ('on posts', 'posts'))
    _, block = _front(src, n, value, 'balcony: front, oak')
    return Balcony(_block(src, n, block, PATIO_BLOCK), on_posts)


def _windows(src, n, value):
    """'2 per wall, glass panes, 2 tall, 2 wide' (any order; the block and
    the sizes may be left out: glass panes, 1 tall, 1 wide) -> Windows. A
    number or size marked 'upstairs' is for the storeys above the ground one."""
    example = 'windows: 2 per wall, glass panes, 2 tall, 2 wide'
    count = _number(r'(\d+)\s+(?:windows?\s+)?(?:per|in each|each)\s+wall')
    ground, upstairs, rest = {}, {}, []
    for p in _phrases(value):
        if re.search(r'\b(downstairs|ground (floor|storey))\b', p):
            _err(src, n, "what isn't marked 'upstairs' is for the ground storey: write it like "
                         "'windows: 2 per wall, 1 per wall upstairs'")
        up = re.fullmatch(r'upstairs:? (.+)|(.+) upstairs|upstairs', p)
        q, into = (up[1] or up[2] or '', upstairs) if up else (p, ground)
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(tall|high|wide|across)', q)
        what, got = (('wide' if m[2] in ('wide', 'across') else 'tall'), int(m[1])) if m else \
            ('per_wall', count(q)) if up else (None, None)
        if up and not got:
            _err(src, n, "upstairs, the windows can change how many, how tall and how wide: write it "
                         "like 'windows: 2 per wall, glass panes, 1 per wall upstairs'")
        if what in into:
            _err(src, n, f"'{p}' is extra: say it once, like '{example}'")
        if what == 'wide' and got not in (1, 2):
            _err(src, n, f"a window is 1 or 2 wide (a pair), not {got}: write it like '{example}'")
        if m and not got or q in ('tall', 'high'):
            _err(src, n, f"how tall, in blocks? Write it like '{example}'")
        if re.fullmatch(r'(double|paired|in pairs|pairs?)( (of )?windows?)?', p):
            _err(src, n, f"for paired windows, say how wide, like '{example}'")
        if what:
            into[what] = got
        else:
            rest.append(p)
    per_wall, block = _parts(src, n, ', '.join(rest), count, example)
    if not per_wall:
        _err(src, n, "how many on the ground storey? Write it like 'windows: 2 per wall, 1 per wall upstairs'"
             if upstairs else "how many? Write it like 'windows: 2 per wall'")
    return Windows(per_wall, _block(src, n, block, WINDOW_BLOCK), ground.get('tall', 1), upstairs,
                   ground.get('wide', 1))


ROOF_SAME_AS = {'hipped': 'hip', 'lean-to': 'shed', 'lean to': 'shed'}   # other names for a style


def _roof(src, n, value):
    """'gable, oak' (either order; the block may be left out) -> a Roof. A
    shed may say which side is high ('shed, high at the back'), a flat roof
    may have a parapet ('flat, oak, parapet'), a sloping one may be steep,
    and a gable or hip may say which way its ridge runs ('ridge front to back')."""
    def style(p):
        p = ROOF_SAME_AS.get(p, p)
        if p not in ROOF_STYLES and difflib.get_close_matches(p, ROOF_STYLES, n=1, cutoff=0.75):
            _err(src, n, f"unknown roof style '{p}'.{_hint(p, ROOF_STYLES)}")
        return p if p in ROOF_STYLES else None
    wing_shed, value = _flag(value, ('shed on the wing', 'shed over the wing', 'lean-to on the wing'))
    parapet, value = _flag(value, ('parapet', 'with a parapet'))
    steep, value = _flag(value, ('steep', 'steeply pitched'))
    parts, high, ridge = [], None, ''
    for p in _phrases(value):
        m = re.fullmatch(r'(?:high|rising) (?:at|to) (?:the )?(front|back|left|right)', p)
        r = re.fullmatch(r'(?:the )?ridge (?:runs )?(?:from )?(front to back|back to front|side to side|'
                         r'left to right|right to left)', p.replace('-', ' '))
        if not r and re.match(r'(the )?ridge\b', p):
            _err(src, n, "say which way the ridge runs: 'ridge front to back' or 'ridge side to side'")
        if m and m[1] != 'back':
            _err(src, n, "a shed roof can only be high at the back so far: write 'high at the back'")
        high = high or bool(m)
        if r:
            ridge = 'z' if 'front' in r[1] else 'x'
        elif not m:
            parts.append(p)
    kind, block = _parts(src, n, ', '.join(parts), style, 'roof: gable, oak')
    if kind is None:
        _err(src, n, "which roof for the house? Write it like 'roof: gable, oak, shed on the wing'" if wing_shed
             else f"which roof? Roof styles: {', '.join(ROOF_STYLES)}.")
    if high and kind != 'shed':
        _err(src, n, f"only a shed roof has a high side; a {kind} roof is the same height all round")
    if parapet and kind != 'flat':
        _err(src, n, f"only a flat roof has a parapet; a {kind} roof sheds its rain over the eaves")
    if steep and kind == 'flat':
        _err(src, n, "a flat roof doesn't slope: leave out 'steep'")
    if ridge and kind in ('shed', 'flat'):
        _err(src, n, f"a {kind} roof has no ridge" + (": it is high at the back" if kind == 'shed' else '')
             + "; only a gable or hip roof says which way its ridge runs")
    stairs = _stair_block(src, n, block or ROOF_BLOCK)
    if stairs.replace('_stairs', '_slab') not in PALETTE:     # every style needs both
        both = [k[:-7] for k in PALETTE if k.endswith('_stairs') and k[:-7] + '_slab' in PALETTE]
        _err(src, n, f"there are no slabs of '{block}': a roof is made of stairs and slabs."
                     f"{_hint(stairs[:-7], both).replace('_', ' ')}")
    return Roof(kind, stairs, parapet=parapet, steep=steep, ridge=ridge, wing_shed=wing_shed)


def _spot(p):
    """'the left wall' -> 'left'; 'right back corner' -> 'back right'; anything else -> None."""
    words = set(p.replace('-', ' ').split()) - {'the', 'corner', 'wall', 'side'}
    if len(words) == 1 and words <= set(OUT):           # the middle of a wall
        return words.pop()
    if len(words) == 2 and words <= set(OUT) and len(words & {'front', 'back'}) == 1:
        return ' '.join(sorted(words, key=['front', 'back', 'left', 'right'].index))
    return None


def _tower(src, n, value):
    """'front left, 3 wide, 3 storeys' (any order) -> a Tower."""
    example, where, storeys, rest = 'tower: front left, 3 wide, 3 storeys', None, 0, []
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)[\s-]+(storey|story|stories|storeys)', p)
        if re.search(r'\b(above|higher|over|tall|high)\b', p) or m and storeys:
            _err(src, n, f"count the tower's storeys once, from the ground, like '{example}'")
        if _spot(p) and where:
            _err(src, n, f"'{p}' is extra: a tower stands in one corner, like '{example}'")
        where, storeys = (where or _spot(p), storeys) if _spot(p) else (where, int(m[1]) if m else storeys)
        rest += [] if _spot(p) or m else [p]
    if not where or ' ' not in where:
        _err(src, n, f"which corner? 'front left', 'front right', 'back left' or 'back right', like '{example}'")
    if not storeys:
        _err(src, n, f"how many storeys, counted from the ground? Write it like '{example}'")
    return Tower(where, _sizes(src, n, ', '.join(rest), example, ('wide',))[0]['wide'], storeys)


def _chimney(src, n, value):
    """'back right, bricks' or 'left, stone bricks, with a hearth' (any
    order; the block may be left out) -> a Chimney."""
    hearth, value = _flag(value, ('with a hearth', 'hearth', 'with a fireplace', 'fireplace'))
    where, block = _parts(src, n, value, _spot, 'chimney: left, stone bricks, with a hearth')
    if where is None:
        _err(src, n, "where? Write a wall ('left', 'right', 'back') or a corner ('back right')")
    if hearth and where not in OUT:
        _err(src, n, "a hearth is in the middle of a wall: write it like 'chimney: left, with a hearth'")
    return Chimney(where, _block(src, n, block, CHIMNEY_BLOCK), hearth)


WORDS = {                 # in the order a file is read: ground up
    'site': _site,
    'box': _box,
    'storeys': _storeys,
    'stairs': lambda src, n, value: Stairs(_stair_block(src, n, value)),
    'at': _at,
    'raised': _raised,
    'sunk': _count('sunk', 'block', 1),
    'cellar': _count('cellar', 'block', '3 tall', r'(\s+tall)?'),
    'walls': _wall_blocks,
    'corners': _block,
    'floor': _floor,
    'wing': _wing,
    'door': _door,
    'jetty': _jetty,
    'patio': _patio,
    'balcony': _balcony,
    'windows': _windows,
    'trim': _block,
    'roof': _roof,
    'tower': _tower,
    'chimney': _chimney,
}
SAME_AS = {'story': 'storeys', 'stories': 'storeys', 'staircase': 'stairs', 'deck': 'patio',
           'overhang': 'jetty', 'basement': 'cellar', 'turret': 'tower'}
PART_OF = {word: say for words, say in {   # words that are a part of another word's line
    ('upstairs',): "the walls upstairs go on the walls line, like 'walls: stone bricks, spruce upstairs'",
    ('beam',): "the beam is the corners' block: set it with 'corners: oak logs'",
    ('foot', 'base', 'base course', 'footing'):
        "the foot of the walls goes on the walls line, like 'walls: stone bricks, cobblestone at the foot'",
    ('hearth', 'fireplace'): "the hearth goes on the chimney line, like 'chimney: left, stone bricks, with a hearth'",
    ('wing roof', 'shed'): "the wing's roof goes on the roof line, like 'roof: gable, oak, shed on the wing'",
    ('ridge',): "the ridge goes on the roof line, like 'roof: gable, oak, ridge front to back'",
    ('weathering',): "weathering goes on the walls line, like 'walls: stone bricks, weathered'",
    ('lintel', 'sill'): "lintels and sills are the trim: write it like 'trim: deepslate bricks'",
}.items() for word in words}


def parse(text, src='<text>'):
    """Read Mason text into {word: (line number, value, value as written, word as written)}."""
    facts = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0].strip().lower()
        if not line:
            continue
        written, colon, value = line.partition(':')
        written, value = written.strip(), value.strip()
        if not colon:
            _err(src, n, f"'{line}' needs a colon, like 'box: ...'")
        word = SAME_AS.get(written, written)                # 'stories:' is 'storeys:'
        for other in (word + 's', word.removesuffix('s')):   # 'window:' is 'windows:', 'sills:' 'sill:'
            if word not in WORDS and word not in PART_OF and (other in WORDS or other in PART_OF):
                word = other
        if word in PART_OF:
            _err(src, n, PART_OF[word])
        if word not in WORDS:
            _err(src, n, f"unknown word '{word}'.{_hint(word, WORDS)} "
                         f"Words Mason knows: {', '.join(WORDS)}")
        if word in facts:
            _err(src, n, f"'{word}' is already set on line {facts[word][0]}")
        if not value:
            _err(src, n, f"'{word}:' needs something after the colon")
        facts[word] = (n, WORDS[word](src, n, value), value, written)
    return facts


# --------------------------------------------------------- building a house
def compile_text(text, src='<text>'):
    """Compile Mason text into a Build (the parts and a World of blocks)."""
    facts = parse(text, src)
    got = {word: fact[1] for word, fact in facts.items()}   # what each line says, read
    line = {word: fact[0] for word, fact in facts.items()}  # its line number

    def fail(word, msg):
        _err(src, line[word], msg)

    # The site, the box and its wing, and where they stand.
    if 'box' not in facts:
        raise MasonError(f"{src}: needs a 'box:' line, like 'box: 7 wide, 5 deep, 4 tall'")
    site, box, wing = got.get('site', Site(CHUNK, CHUNK)), got['box'], got.get('wing')
    box.walls, box.foot, box.upstairs, box.weathered = got.get('walls', (WALL_BLOCK, '', '', False))
    box.floor = got.get('floor', box.walls)
    box.upper_floor = got.get('floor', UPPER_FLOOR_BLOCK)
    box.corners = got.get('corners', box.walls)
    box.storeys = got.get('storeys', 1)
    if box.upstairs and box.storeys < 2:
        fail('walls', "there is no upstairs: add 'storeys: 2'")
    box.jetty, box.jetty_sides = got.get('jetty', (0, False))
    if box.jetty and box.storeys < 2:
        fail('jetty', "a jetty is the upper storey sticking out: add 'storeys: 2'")
    ch = got.get('chimney')
    clash = {'wing': box.jetty_sides, 'balcony': True, 'chimney': box.jetty_sides or ch and ch.wall == 'front',
             'patio': 'patio' in got and got['patio'].roofed}   # parts that meet the jettied wall
    for word in WORDS:
        if box.jetty and word in got and clash.get(word):
            fail('jetty', f"a jettied house can't have a {'roofed ' * (word == 'patio')}{word} so far: "
                          f"leave out one or the other")
    if box.width > site.width or box.depth > site.depth:
        fail('box', f'the box ({box.width} x {box.depth}) does not fit on the site '
                    f'({site.width} x {site.depth} blocks)')
    wide = wing.wide if wing else 0                     # the house: the box and its wing
    if wing and wing.deep > box.depth:
        fail('wing', f'a wing can be as deep as the box ({box.depth}) but no deeper')
    if box.width + wide > site.width:
        fail('wing', f'the box and its wing ({box.width + wide} wide) do not fit '
                     f'on the site ({site.width} blocks)')
    spot = got.get('at') or ((site.width - box.width - wide) // 2, (site.depth - box.depth) // 2)
    box.x0, box.z0 = spot[0] + (wide if wing and not wing.right else 0), spot[1]
    up = box.storey_box(1)
    if box.jetty and (up.x0 < 0 or up.x1 >= site.width or up.z0 < 0):
        fail('jetty', 'the upper storey sticks out off the site: move the box with at:')
    if box.x1 >= site.width or box.z1 >= site.depth:
        _err(src, line.get('at', line['box']), f'the box runs off the site there (it ends at '
             f'{box.x1 + 1} from left, {box.z1 + 1} from front; the site is {site.width} x {site.depth})')
    if wing:
        if wing.storeys > box.storeys:
            fail('wing', f"a wing can have as many storeys as the box ({box.storeys}) but no more")
        wing.box = dataclasses.replace(box, width=wing.wide + 1, depth=wing.deep, z0=box.z1 - wing.deep + 1,
                                       x0=box.x1 if wing.right else box.x0 - wing.wide,
                                       storeys=wing.storeys or box.storeys, jetty=0)
        if not 0 <= wing.box.x0 <= wing.box.x1 < site.width:
            fail('wing', 'the wing runs off the site: move the box with at:')
    plinth, sunk = got.get('raised'), got.get('sunk', 0)
    if plinth and sunk:
        fail('sunk', f"a box can be raised or sunk, not both (raised is on line {line['raised']})")
    for b in (box, wing.box) if wing else (box,):
        b.base = plinth.height if plinth else -sunk
    box.cellar = got.get('cellar', 0)
    if box.cellar and sunk:
        fail('cellar', f"a box can be sunk or have a cellar, not both (sunk is on line {line['sunk']})")

    # Room on the site for the patio and every step.
    patio, door = got.get('patio'), got.get('door')
    places = door.places if door else []
    rise = plinth.height if plinth else sunk            # steps at a door: one per block raised or sunk
    front = box.z0 - (patio.depth if patio else 0)      # where the front steps start
    if 'wing front' in places and not wing:
        fail('door', "there is no wing for a 'wing front' door: add a 'wing:' line")
    n_front = rise if plinth or 'front' in places or patio else 0
    if front - n_front < 0:
        what, word = ('patio', 'patio') if patio and front < 0 else ('front step', 'raised' if plinth else 'sunk')
        fail(word, f'there is no room on the site for the {what}: move the box back with at:')
    spots = {}                                          # {place: (its box, x, z, the way out)}
    for place in places:
        if wing and place == ('right' if wing.right else 'left'):
            fail('door', f"the {place} wall is shared with the wing: put the door "
                         f"on the {'left' if wing.right else 'right'}")
        b = wing.box if place == 'wing front' else box
        spots[place] = (b, *_door_spot(b, place, door.wide))
        _, x, z, (dx, dz) = spots[place]
        if any(cx in (b.x0, b.x1) and cz in (b.z0, b.z1) for cx, cz in _pair(place, x, z, door.wide)):
            fail('door', f'the {place} wall is too short for a door {door.wide} wide between its corners')
        if place != 'front' and not (0 <= x + dx * rise < site.width and 0 <= z + dz * rise < site.depth):
            fail('door', f'there is no room on the site for the {place} step: move the box with at:')
    if ch:                                              # outside its wall's middle, or beside a corner
        side = ch.wall or ('right' if ch.right else 'left')
        if wing and side in ('left', 'right') and ch.right == wing.right:
            fail('chimney', f"the chimney would be inside the wing: put it on the "
                            f"{'left' if wing.right else 'right'}")
        if ch.wall in places:
            fail('chimney', f"the {ch.wall} wall has a door in its middle: put the chimney on another wall")
        if ch.wall:
            x, z, (dx, dz) = _door_spot(box, ch.wall)
            ch.x, ch.z = x + dx, z + dz
        else:
            ch.x, ch.z = box.x1 + 1 if ch.right else box.x0 - 1, box.z1 if ch.back else box.z0
        if not (0 <= ch.x < site.width and 0 <= ch.z < site.depth):
            fail('chimney', 'there is no room on the site beside the box for the chimney: move the box with at:')
        if ch.hearth:                                   # in the wall, at floor level
            ch.fire = (x, box.base, z)

    # The blocks, from the ground up.
    w = World()
    w.fill(0, -1, 0, site.width - 1, -1, site.depth - 1, GROUND)
    if sunk or box.cellar:                              # earth under the grass, down to the lowest floor
        low = box.cellar_floor if box.cellar else box.base - 1
        w.fill(0, low, 0, site.width - 1, -2, site.depth - 1, EARTH)
    if patio:                                           # level with the floor, across the front
        patio.z0, y = front, box.base - 1
        if sunk:                                        # dug out
            w.clear(box.x0, box.base, front, box.x1, -1, box.z0 - 1)
        if plinth and plinth.height > 1:                # solid under the deck
            w.fill(box.x0, 0, front, box.x1, y - 1, box.z0 - 1, plinth.block)
        w.fill(box.x0, y, front, box.x1, y, box.z0 - 1, patio.block)
    steps = []                                          # under the front door, or the middle of the patio
    for x, _ in _pair('front', *spots['front'][1:3], door.wide) if 'front' in spots else [((box.x0 + box.x1) // 2, 0)]:
        steps += _steps(w, box, x, front, (0, -1), n_front, plinth)
    for b in (box, wing.box) if wing else (box,):
        _shell(w, b, plinth)
    if wing:                                            # open into the wing, storey by storey
        shared = box.x1 if wing.right else box.x0
        for i in range(wing.box.storeys):
            w.clear(shared, box.storey_base(i), wing.box.z0 + 1,
                    shared, box.storey_base(i) + box.height - 1, wing.box.z1 - 1)
    cellar_ladder = _cellar(w, box) if box.cellar else []
    stairs = got.get('stairs')
    if stairs and box.storeys < 2:
        fail('stairs', "stairs go up to a second storey: add 'storeys: 2'")
    inside = []                                         # the block just inside each door of the box
    for place, (b, x, z, out) in spots.items():
        door.at[place] = (x, box.base, z)
        pair = _pair(place, x, z, door.wide)
        for i, (x, z) in enumerate(pair):               # a pair hinged at its outer sides
            hinge = 'left' if len(pair) == 1 or (i == 0) == (out[1] - out[0] < 0) else 'right'
            w.door(x, box.base, z, door.block, facing=FACING[out], hinge=hinge)
            if place != 'front':                        # its own step, when raised or sunk
                steps[:0] = _steps(w, b, x, z, out, rise, plinth)
            if b is box:
                inside.append((f'{place} door', (x - out[0], z - out[1])))
    if ch and ch.hearth:                                # nothing in front of the fire
        inside.append(('hearth', (2 * ch.fire[0] - ch.x, 2 * ch.fire[2] - ch.z)))
    ladder = _upper_floors(src, line.get('stairs', 0), w, box, stairs, inside)
    balcony = got.get('balcony')
    if balcony:
        _balcony_on(src, line['balcony'], w, box, balcony, patio, door)
    windows = got.get('windows')
    doors = (door.cells if door else []) + ([balcony.door] if balcony else [])   # (x, y, z) of each lower half
    fire = [ch.fire] if ch and ch.hearth else []
    if windows:                                         # no windows beside a door or a hearth
        if windows.upstairs and box.storeys < 2:
            fail('windows', "there is no upstairs: add 'storeys: 2'")
        tall = max(windows.of(s, 'tall') for s in range(box.storeys))
        if tall >= box.height:                          # a row of wall under each, from the floor
            fail('windows', f'a window {tall} tall needs a storey at least {tall + 1} tall: '
                            f'windows start 1 block above the floor')
        keep = [(x, z) for x, _, z in doors + fire]
        if windows.upstairs:                            # upstairs: clear of its own doors and the chimney
            behind = [(ch.x - OUT[ch.wall][0], ch.z - OUT[ch.wall][1])] if ch and ch.wall else []
            up_keep = [(x, z) for x, y, z in doors if y > box.base] + behind
        hidden = set()                                  # the box's wall behind a lower wing's roof
        roof = got.get('roof')
        if wing and wing.box.storeys < box.storeys and roof:
            scratch, shared, out = World(), box.x1 if wing.right else box.x0, 1 if wing.right else -1
            _wing_roof(src, line['roof'], scratch, box, wing, roof)
            hidden = {(shared, y, z) for (x, y, z), _ in scratch.items() if x == shared + out}
        _windows_in(w, box, windows, keep, wing, stairs, up_keep if windows.upstairs else keep, hidden)
    trim, trimmed = got.get('trim'), []
    if trim:                                            # over each opening, under each window: wall only
        holes = windows.cells if windows else []
        trimmed = [(x, y + 2, z) for x, y, z in doors] + [(x, y + 1, z) for x, y, z in fire] + \
                  [(x, y + windows.of(y > box.base + 1, 'tall'), z) for x, y, z in holes] + \
                  [(x, y - 1, z) for x, y, z in holes]
        if not trimmed:
            fail('trim', "there is nothing to trim: add a 'door:' or 'windows:' line")
        trimmed = [p for p in trimmed if w.get(*p) and w.get(*p).name in (box.walls, box.foot, box.upstairs)]
        for p in trimmed:
            w.put(*p, trim)
    roof = got.get('roof')
    if roof:
        _roof_on(w, box.storey_box(box.storeys - 1), roof)
        if wing:
            _wing_roof(src, line['roof'], w, box, wing, roof)
        elif roof.wing_shed:
            fail('roof', "there is no wing for the shed: add a 'wing:' line")
    tower = got.get('tower')
    if tower:
        _tower_on(src, line['tower'], w, box, tower, roof, windows, wing, ch)
    if patio and patio.roofed:
        _patio_roof(src, line['patio'], w, box, patio)
    if ch:
        ch.top = (roof.ridge_y if roof else box.top) + 2
        w.fill(ch.x, 0, ch.z, ch.x, ch.top, ch.z, ch.block)
        if ch.hearth:
            w.put(*ch.fire, HEARTH_BLOCK)
    if box.weathered:                                   # the walls' blocks round the house's edge
        rims = [box.storey_box(i) for i in range(box.storeys)] + ([wing.box] if wing else [])
        rim = {(x, z) for b in rims for x in range(b.x0, b.x1 + 1) for z in range(b.z0, b.z1 + 1)
               if x in (b.x0, b.x1) or z in (b.z0, b.z1)}
        for (x, y, z), blk in list(w.items()):
            if (x, z) in rim and blk.name in (box.walls, box.foot, box.upstairs):
                w.put(x, y, z, _weather(blk.name, x, y, z))
    return Build(src, site, box, w, roof, plinth, sunk, door, windows, ch, ladder, patio, steps,
                 stairs, wing, said={word: fact[2] for word, fact in facts.items()},
                 words={word: fact[3] for word, fact in facts.items()}, balcony=balcony,
                 cellar_ladder=cellar_ladder, trim=trimmed, tower=tower)


def _shell(w, box, plinth):
    """A box's plinth (if raised), floor, and each storey's hollow walls and
    corner posts. Above the ground storey, a storey starts with the floor
    under it: its walls' block round the edge (with other walls upstairs,
    a beam of the corners' block) and the floor's block inside."""
    if plinth:                                          # solid under the footprint
        w.fill(box.x0, 0, box.z0, box.x1, box.base - 1, box.z1, plinth.block)
    p = bool(plinth)                                    # the plinth's block under the walls
    w.fill(box.x0 + p, box.base - 1, box.z0 + p, box.x1 - p, box.base - 1, box.z1 - p, box.floor)
    for i in range(box.storeys):
        _storey(w, box, i)


def _storey(w, box, i):
    """Storey i of a box: see _shell."""
    b = box.storey_box(i)
    x0, x1, z0, z1 = b.x0, b.x1, b.z0, b.z1
    y0, y1 = box.storey_base(i) - (i > 0), box.storey_base(i) + box.height - 1
    w.hollow(x0, y0, z0, x1, y1, z1, box.walls_of(i))
    w.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1, z1 - 1)
    if i:                                           # the floor under it
        w.fill(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1, box.upper_floor)
    for x, z in ((x0, z0), (x1, z1)) if i and box.upstairs else ():   # the beam round its foot
        w.fill(x0 + 1, y0, z, x1 - 1, y0, z, box.corners, axis='x')
        w.fill(x, y0, z0 + 1, x, y0, z1 - 1, box.corners, axis='z')
    for x in (x0, x1):                              # corner posts
        for z in (z0, z1):
            w.fill(x, y0, z, x, y1, z, box.corners)
    if not i and box.foot:                          # a band round the lowest row that shows
        yf = max(y0, 0)                             # (on a sunk box, the one at the grass)
        w.hollow(x0, yf, z0, x1, yf, z1, box.foot)
        w.clear(x0 + 1, yf, z0 + 1, x1 - 1, yf, z1 - 1)


def _weather(block, x, y, z):
    """The block at (x, y, z) of weathered walls: by a fixed pattern (the
    same every time), about 18 in 100 cracked and 12 mossy, where the
    block has those kinds."""
    n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    cracked, mossy = _aged(block)
    k = (n ^ (n >> 16)) % 100
    return (cracked if k < 18 else mossy if k < 30 else None) or block


def _cellar(w, box):
    """A cellar under the box's ground floor: its floor, the walls' block
    round it below the ground (a plinth keeps its own block above), and a
    ladder in the inside back-right corner up through the ground floor.
    Returns the ladder's blocks."""
    y0, y1 = box.cellar_floor, box.base - 2
    w.fill(box.x0, y0, box.z0, box.x1, y0, box.z1, box.floor)
    w.hollow(box.x0, y0 + 1, box.z0, box.x1, min(y1, -1), box.z1, box.walls)
    w.clear(box.x0 + 1, y0 + 1, box.z0 + 1, box.x1 - 1, y1, box.z1 - 1)
    x, z = box.x1 - 1, box.z1 - 1
    for y in range(y0 + 1, box.base):
        w.put(x, y, z, LADDER_BLOCK, wall='+z')
    return [(x, y, z) for y in range(y0 + 1, box.base)]


def _steps(w, box, x, z, out, count, plinth):
    """Steps from the floor out to the ground, one per block raised or sunk,
    starting next to (x, z) (a door, or the middle of the patio's edge) and
    going `out` (dx, dz) from the wall. A raised box's go down, in the
    plinth's block, solid underneath; a sunk box's go up, in the walls'
    block, cut into the ground. Returns where they are."""
    block = plinth.block if plinth else box.walls
    step = STAIRS_FOR.get(block, block)
    up = (-out[0], -out[1]) if plinth else out          # the way you walk up them
    props = {'facing': FACING[up]} if step != block else {}
    cells = []
    for k in range(1, count + 1):                       # k blocks out from the wall
        cx, cz, y = x + out[0] * k, z + out[1] * k, box.base - k if plinth else box.base + k - 1
        if not plinth:
            w.clear(cx, y, cz, cx, -1, cz)              # cut into the ground
        elif y > 0:
            w.fill(cx, 0, cz, cx, y - 1, cz, block)     # solid under the step
        w.put(cx, y, cz, step, **props)
        cells.append((cx, y, cz))
    return cells


def _door_spot(b, place, wide=1):
    """Where a door goes: the middle of its wall (for a pair, the two blocks
    nearest it, the lower x or z when they can't be centred) -> (x, z of
    the first, the way the wall faces)."""
    dx, dz = OUT['front' if place == 'wing front' else place]
    x = (b.x0 + b.x1 + 1 - wide) // 2 if not dx else b.x0 if dx < 0 else b.x1
    z = (b.z0 + b.z1 + 1 - wide) // 2 if not dz else b.z0 if dz < 0 else b.z1
    return x, z, (dx, dz)


def _pair(place, x, z, wide):
    """A door's blocks along its wall from the first at (x, z) -> [(x, z)]."""
    dx, dz = OUT['front' if place == 'wing front' else place]
    return [(x + i * abs(dz), z + i * abs(dx)) for i in range(wide)]


def _upper_floors(src, n, w, box, stairs, inside):
    """The way up between storeys: a ladder against the back wall, in the
    inside back-left corner, through a hole in each floor above; or, with
    `stairs`, a straight flight (see _flight), the floor above open over
    every stair but the lowest. Returns the ladder's blocks."""
    run, cells = _flight(src, n, box, stairs, inside) if stairs else None, []
    for i in range(1, box.storeys):
        y, below = box.storey_base(i) - 1, box.storey_base(i - 1)
        if not stairs:
            for yy in range(below, y + 1):
                w.put(box.x0 + 1, yy, box.z1 - 1, LADDER_BLOCK, wall='+z')
                cells.append((box.x0 + 1, yy, box.z1 - 1))
            continue
        for k, (x, z) in enumerate(run[:box.height]):   # the last cell is the floor above
            w.put(x, below + k, z, stairs.block, facing='+x' if stairs.along == 'back' else '+z')
            stairs.cells.append((x, below + k, z))
            if k:
                w.remove(x, y, z)
    return cells


def _flight(src, n, box, stairs, inside):
    """Where a straight flight goes: one stair per block of storey height,
    climbing one block per block along, then one block of floor to step
    off onto. Along the inside of the back wall from the left when it is
    long enough, else along the left wall from the front; never over the
    block just inside a door (`inside`: [(place, (x, z))]). Returns the
    cells (x, z), bottom first."""
    need = box.height + 1
    runs = {'back': [(box.x0 + 1 + k, box.z1 - 1) for k in range(need)] if box.width - 2 >= need else [],
            'left': [(box.x0 + 1, box.z0 + 1 + k) for k in range(need)] if box.depth - 2 >= need else []}
    for along, run in runs.items():
        if run and not any(cell in run for _, cell in inside):
            stairs.along = along
            return run
    for place, cell in inside:
        if any(cell in run for run in runs.values()):
            _err(src, n, f'the stairs would block the {place}, and no other inside wall is long '
                         f'enough for them: a storey {box.height} tall needs {need} blocks along one')
    _err(src, n, f'there is no room for stairs: a storey {box.height} tall needs {need} blocks '
                 f'along an inside wall, and the longest is {max(box.width, box.depth) - 2}')


def _posts(w, box, z, y0, y1, block):
    """A post at each front corner of a patio or balcony -> [(x, z)]."""
    for x in (box.x0, box.x1):
        w.fill(x, y0, z, x, y1, z, block)
    return [(box.x0, z), (box.x1, z)]


def _fence(block):
    """The fence of a wood's block ('spruce_planks' -> 'spruce_fence'); oak for any other block."""
    wood = block.removesuffix('_planks')
    return wood + '_fence' if wood + '_fence' in PALETTE else 'oak_fence'


def _patio_roof(src, n, w, box, patio):
    """A lean-to roof over the whole patio, of the patio's wood: rows of
    stairs and slabs in turn, climbing one block for every two towards the
    house, the top row against the front wall at the eaves (one storey) or
    just under the upper windows. Its front edge stands on a fence post at
    each outer corner, from the deck up."""
    high = box.top if box.storeys == 1 else box.storey_base(1)
    low = high - patio.depth // 2
    if low - box.base < 2:
        _err(src, n, f'the roof over the patio would be {low - box.base} block(s) above the deck at '
                     f'its edge; it needs 2: make the patio less deep')
    rows = [[(x, patio.z0 + k) for x in range(box.x0, box.x1 + 1)] for k in range(patio.depth)]
    _lean_to(w, rows, high, STAIRS_FOR.get(patio.block, 'oak_stairs'), '+z')
    patio.roof_y = (low, high)
    patio.posts = _posts(w, box, patio.z0, box.base, low - 1, _fence(patio.block))


def _lean_to(w, rows, high, stairs, facing):
    """A lean-to roof: rows of (x, z), from the low edge to the high one,
    stairs (facing up the slope) and slabs in turn, climbing one block for
    every two, the last row at y = high. Returns each row's y."""
    ys = [high - len(rows) // 2 + (k + 1) // 2 for k in range(len(rows))]
    for k, (row, y) in enumerate(zip(rows, ys)):
        for x, z in row:
            w.put(x, y, z, stairs.replace('_stairs', '_slab')) if k % 2 else w.put(x, y, z, stairs, facing=facing)
    return ys


def _wing_roof(src, n, w, box, wing, roof):
    """The wing's roof: the box's style, running out from the box and
    stopping at it; or, for a shed on the wing, a lean-to over the wing and
    a block past its walls, its high side against the box's wall just under
    the storey above, its low side over the wing's outer wall. The wing's
    walls stop under the lean-to, or go up to meet it."""
    b, out = wing.box, 1 if wing.right else -1
    if not roof.wing_shed:
        r = dataclasses.replace(roof)
        _roof_on(w, b, r, along_x=True, keep_out=(lambda x: x <= box.x1) if wing.right else (lambda x: x >= box.x0))
        wing.roof_y = r.ridge_y
        return
    if b.storeys >= box.storeys:
        _err(src, n, "a shed on the wing leans against the box's wall above it: give the wing fewer "
                     "storeys, like 'wing: left, 5 wide, 3 deep, 1 storey'")
    shared, high = box.x1 if wing.right else box.x0, box.storey_base(b.storeys)
    rows = [[(shared + out * k, z) for z in range(b.z0 - 1, b.z1 + 2)] for k in range(wing.wide + 1, 0, -1)]
    if high - len(rows) // 2 + 1 - b.base < 3:          # the outer wall's row
        _err(src, n, f'the shed on the wing would be {high - len(rows) // 2 + 1 - b.base} block(s) above '
                     f'the floor at its outer wall; it needs 3: make the wing narrower')
    ys = _lean_to(w, rows, high, roof.block, FACING[(-out, 0)])
    for row, y in zip(rows, ys):                        # the walls under each row, cut or filled to it
        for x, z in row:
            if b.x0 <= x <= b.x1 and z in (b.z0, b.z1) or x == (b.x1 if wing.right else b.x0) and b.z0 <= z <= b.z1:
                for yy in range(y + 1, b.top + 1):
                    w.remove(x, yy, z)
                for yy in range(b.top + 1, y):
                    w.put(x, yy, z, b.walls)
    wing.roof_y, wing.shed_y = high, (ys[0], high)


def _tower_on(src, n, w, box, tower, roof, windows, wing, ch):
    """A tower in a corner of the box: the box's roof cleared over it (and
    the overhang on its outer sides), then its storeys above the box's,
    each built as a storey of the box is, the first standing on a floor at
    the box's eaves; windows in its walls where the box's roof is not in
    front of them; and a hip roof of the box's roof block on top."""
    right, back, t = 'right' in tower.place, 'back' in tower.place, tower.wide
    if tower.storeys <= box.storeys:
        _err(src, n, f'a tower rises above the box: give it more storeys than the box ({box.storeys})')
    if not 3 <= t <= min(box.width, box.depth) - 2:
        _err(src, n, f'a tower is at least 3 wide and leaves 2 blocks of the box beside it: here 3 to '
                     f'{min(box.width, box.depth) - 2}')
    if box.jetty:
        _err(src, n, "a jettied house can't have a tower so far: leave out one or the other")
    if ch and ch.place == tower.place:
        _err(src, n, f'the chimney is in the {tower.place} corner: put the tower in another corner')
    tb = tower.box = dataclasses.replace(box, x0=box.x1 - t + 1 if right else box.x0, width=t, depth=t,
                                         z0=box.z1 - t + 1 if back else box.z0, storeys=tower.storeys)
    if wing and wing.right == right and wing.box.z0 - 1 <= tb.z1:
        _err(src, n, f"the wing's roof would run into the tower: put the tower in a front corner on that "
                     f"side, or make the wing less deep")
    y = (roof.ridge_y if roof else box.top) + 1
    w.clear(tb.x0 - (not right), box.top + 1, tb.z0 - (not back), tb.x1 + right, y, tb.z1 + back)
    for i in range(box.storeys, tower.storeys):
        _storey(w, tb, i)
    if roof and tb.top < roof.ridge_y:
        _err(src, n, f"the tower's top (y = {tb.top}) is under the roof's ridge (y = {roof.ridge_y}): "
                     f"give it more storeys")
    for s in range(box.storeys, tower.storeys) if windows else ():
        for name, cells, axis in _walls(tb, [], None):
            dx, dz = OUT[name]
            _spread(w, windows, s, cells, axis, tb.storey_base(s) + 1, lambda pane, rows:
                    any(w.get(x + dx, yy, z + dz) for x, z in pane for yy in rows))
    if roof:
        r = Roof('hip', roof.block, steep=roof.steep)
        _roof_on(w, tb, r)
        tower.roof_y = r.ridge_y


def _balcony_on(src, n, w, box, balcony, patio, door):
    """The floor between the ground and upper storeys, carried out over the
    whole patio (or as far as a patio's default depth, on posts); a fence
    along its front and sides; a door from the upper storey above the
    front door."""
    if box.storeys < 2:
        _err(src, n, "a balcony is on the upper storey: add 'storeys: 2'")
    if not patio and not balcony.on_posts:
        _err(src, n, "a balcony stands over the patio or on posts: add 'patio: front' "
                     "or write 'balcony: front, on posts'")
    if patio and patio.roofed:
        _err(src, n, "a roofed patio can't have a balcony over it: leave out 'roofed' or the balcony")
    y, z0 = box.storey_base(1) - 1, patio.z0 if patio else box.z0 - PATIO_DEPTH
    if z0 < 0:
        _err(src, n, 'there is no room on the site for the balcony: move the box back with at:')
    balcony.fence, balcony.z0 = _fence(balcony.block), z0
    if balcony.on_posts:                                # from the ground (or the deck) up
        balcony.posts = _posts(w, box, z0, box.base if patio else 0, y - 1, balcony.fence)
    w.fill(box.x0, y, z0, box.x1, y, box.z0 - 1, balcony.block)
    w.fill(box.x0, y + 1, z0, box.x1, y + 1, z0, balcony.fence)
    for x in (box.x0, box.x1):
        w.fill(x, y + 1, z0, x, y + 1, box.z0 - 1, balcony.fence)
    balcony.door = ((box.x0 + box.x1) // 2, y + 1, box.z0)
    w.door(*balcony.door, door.block if door else DOOR_BLOCK, facing='-z')


def _windows_in(w, box, windows, keep, wing, stairs, up_keep, hidden=()):
    """The same number of windows in each outside wall of the box and its
    wing, from one block up from the floor (a one-block window is level
    with the top of the door) up as tall as they are, spread evenly; a wall too short for that many gets as many as fit. The
    corners, each of `keep` (a door or hearth, (x, z)) and the blocks either
    side of it are left as wall, and so is a window that would open onto a
    stair just inside it. Each storey gets the same windows, one above the
    other, unless the windows upstairs are set apart: then the storeys above
    keep clear of `up_keep` (their own doors and a chimney) instead. Above
    a lower wing, the wall the box shares with it is an outside wall: it gets
    windows, but not where they would be `hidden` behind the wing's roof."""
    keeps = [keep if not s else up_keep for s in range(box.storeys)]
    walls = []                                          # [storey][(name, cells, axis)]
    for s in range(box.storeys):
        winged = wing and s < wing.box.storeys          # the side shared with the wing: shut
        shut = ('right' if wing.right else 'left') if winged else None
        walls.append(_walls(box.storey_box(s), keeps[s], shut) +
                     ([('wing ' + n, c, a) for n, c, a in _walls(wing.box, keeps[s], 'left' if wing.right else 'right')]
                      if winged else []))
    names = list(dict.fromkeys(n for ws in walls for n, _, _ in ws))   # each wall, each storey up
    on_stairs = set(stairs.cells) if stairs else set()
    for name in names:
        for s in range(box.storeys):
            if name not in [n for n, _, _ in walls[s]]:
                continue
            _, cells, axis = next(wall for wall in walls[s] if wall[0] == name)
            _spread(w, windows, s, cells, axis, box.storey_base(s) + 1, lambda pane, rows:
                    on_stairs & {(x + dx, yy, z + dz) for x, z in pane for yy in rows for dx, dz in OUT.values()}
                    or {(x, yy, z) for x, z in pane for yy in rows} & set(hidden))


def _spread(w, windows, s, cells, axis, y, blocked):
    """Storey s's windows in one wall (`cells`: [(x, z)] between its
    corners and clear of doors), from row y up: the wall shared out into
    equal stretches, a window (its panes nearest the middle) in each; as
    many as fit with wall either side of each. A window where
    blocked(panes, rows) is left as wall."""
    wide = windows.of(s, 'wide')
    ends = [0] + [i for i in range(1, len(cells)) if not _beside(cells[i - 1], cells[i])] + [len(cells)]
    fit = sum((b - a + 1) // (wide + 1) for a, b in zip(ends, ends[1:]))
    k = min(windows.of(s, 'per_wall'), fit)
    for i in range(k):
        at = int((i + 0.5) * len(cells) / k + 0.5 - wide / 2)
        pane, rows = cells[at:at + wide], range(y, y + windows.of(s, 'tall'))
        if len(pane) == 2 and not _beside(*pane) or blocked(pane, rows):
            continue                                    # (a pair split by a door)
        for x, z in pane:
            for yy in rows:
                w.put(x, yy, z, windows.block, axis=axis)
            windows.cells.append((x, y, z))


def _beside(a, b):
    """Whether blocks (x, z) a and b are next to each other along a wall."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def _walls(box, doors, shut):
    """A box's walls as [(name, cells, axis)]: the cells between its corners, less
    each door (`doors`: [(x, z)]) and a block either side of it. The `shut`
    wall ('left' or 'right') is left out: it is shared with a wing."""
    xs, zs = range(box.x0 + 1, box.x1), range(box.z0 + 1, box.z1)
    walls = {'front': [(x, box.z0) for x in xs], 'back': [(x, box.z1) for x in xs],
             'left': [(box.x0, z) for z in zs], 'right': [(box.x1, z) for z in zs]}
    return [(name, [(x, z) for x, z in cells if all(max(abs(x - dx), abs(z - dz)) > 1 for dx, dz in doors)],
             'x' if name in ('front', 'back') else 'z') for name, cells in walls.items() if name != shut]


def _roof_on(w, box, roof, keep_out=lambda x: False, along_x=None):
    """Any roof style, by one rule: rings (or, for a shed or flat roof,
    rows from front to back) of stairs that climb one block per block
    inward, from a one-block overhang (none with a parapet, whose edge row
    is the walls' block). A shed climbs one block for every two, stairs
    and slabs in turn; a flat roof doesn't climb and is all slabs; an odd
    gable or hip span gets slabs on the ridge. Wherever a row passes over
    a wall, the wall is filled up to it. Nothing goes in a column x where
    keep_out(x), and along_x=True runs the ridge along x whatever the
    box's shape (a wing's roof runs out from the box and stops at it)."""
    if along_x is None:                                 # as the file says, else along the longer side
        along_x = roof.style in ('shed', 'flat') or roof.ridge == 'x' or not roof.ridge and box.width >= box.depth
    roof.ridge_along = 'x' if along_x else 'z'
    # u runs along the ridge, v across it (from the low front side up).
    u0, u1 = (box.x0, box.x1) if along_x else (box.z0, box.z1)
    v0, v1 = (box.z0, box.z1) if along_x else (box.x0, box.x1)
    up, down, right, left = ('+z', '-z', '+x', '-x') if along_x else ('+x', '-x', '+z', '-z')
    hip, shed, flat = roof.style == 'hip', roof.style == 'shed', roof.style == 'flat'
    one_way = shed or flat                              # rows from front to back, no ridge
    cap = roof.block.replace('_stairs', '_slab')        # on the ridge, a flat roof, a shed's half rows

    def at(u, y, v):
        return (u, y, v) if along_x else (v, y, u)

    def put(u, y, v, name, **props):
        if keep_out(at(u, y, v)[0]):
            return
        on_wall = (u in (u0, u1) and v0 <= v <= v1) or (v in (v0, v1) and u0 <= u <= u1)
        if roof.parapet and on_wall:                    # the walls go on up one block
            name, props = box.walls_of(box.storeys - 1), {}
        w.put(*at(u, y, v), name, **props)
        if on_wall:
            for yy in range(box.top + 1, y):            # the wall under it, filled up
                w.put(*at(u, yy, v), box.walls_of(box.storeys - 1))

    eave = not roof.parapet                             # the overhang
    ulo, uhi, vlo, vhi, k = u0 - eave, u1 + eave, v0 - eave, v1 + eave, 0
    full = {s: b for b, s in STAIRS_FOR.items()}.get(roof.block, roof.block)   # under a steep roof's stairs

    def rise(k):                                        # row k's height: a shed climbs half as fast,
        return (k * (1 + roof.steep) + shed) // (1 + shed)   # a steep roof twice as fast

    while vlo <= vhi and ulo <= uhi:
        y = box.top + (1 if flat else rise(k))
        under = range(box.top + 1 + rise(max(k - 1, 0)), y)   # filled with full blocks, up from the row below
        row = [(u, vlo, None if flat or rise(k) == rise(k + 1) else up) for u in range(ulo, uhi + 1)]   # level: slabs
        if vlo == vhi and not one_way:                  # the ridge: a slab
            row = [(u, vlo, None) for u in range(ulo, uhi + 1)]
        elif not one_way:
            row += [(u, vhi, down) for u in range(ulo, uhi + 1)]
        if hip and vlo < vhi:                           # the sloping ends
            row += [(u, v, f) for u, f in ((ulo, right), (uhi, left)) for v in range(vlo + 1, vhi)]
        for u, v, facing in row:
            put(u, y, v, cap) if facing is None else put(u, y, v, roof.block, facing=facing)
            for yy in under:
                put(u, yy, v, full)
        roof.ridge_y = y
        vlo, vhi, k = vlo + 1, vhi - (not one_way), k + 1
        ulo, uhi = ulo + hip, uhi - hip


def compile_file(path):
    """Compile a .mason file; errors name the file and line."""
    with open(path, encoding='utf-8') as f:
        return compile_text(f.read(), os.path.basename(path))
