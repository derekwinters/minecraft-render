"""The words `box:` and `storeys:`: the building itself.

`box: 7 wide, 5 deep, 4 tall` is a hollow box of walls 7 blocks across,
5 back and 4 high above its floor, standing on the ground (its floor level
with the grass). `storeys: 2` stacks a second storey of the same height on
top, with a floor between them (one block thick, or as many as the
floor line says: walls.py). `2 tall upstairs` on the box
line makes the storey above a half storey: its walls are 2 high (a knee
wall) and its room is under the roof. `set back 2 every 2 storeys` on the
storeys line steps the storeys in, tier by tier: every 2 storeys the walls
stand 2 blocks further in on every side, the floor between left open as a
terrace. The box is the only line a file must have; everything else is
added to it.
"""
import dataclasses
import re
from dataclasses import dataclass, field

from .geometry import _storey
from .plan import cells, inside, rim as plan_rim
from .reading import _count, _err, _phrases, _sizes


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
    upper_corners: str = ''   # the corner posts above the ground storey; '' means the corners'
    x0: int = 0           # front-left corner, set once the site is known
    z0: int = 0
    base: int = 0         # y of the lowest wall layer (the floor is at base - 1)
    storeys: int = 1      # storeys stacked, each `height` tall, with a floor between
    jetty: int = 0        # blocks the storeys above the ground one stick out at the front
    jetty_sides: bool = False   # and at both sides
    jetty_corbels: str = ''  # an upside-down stair of this block under the jetty at each post
    cellar: int = 0       # rows of headroom in a cellar under the ground floor; 0 means none
    cellar_whole: bool = False   # the cellar under the whole site, not the box alone
    cellar_walls: str = ''   # the cellar's walls' block, set with the cellar
    cellar_floor_block: str = ''   # the cellar's floor's block, set with the cellar
    cellar_stairs: str = ''   # the stairs block of a flight down into the cellar ('yes': its walls'); '' a ladder
    cellar_inner_floor: str = ''   # the cellar's floor inside its walls, when said
    cellar_courses: str = ''   # the cellar walls' bottom and top rows, when said
    cellar_beams: tuple = ()   # (block, columns) of the beams under the ground floor
    cellar_left: bool = False   # the stairs down climb toward the left
    cellar_side: bool = False   # the stairs down along the left wall, from the front left corner
    cellar_low: bool = False    # the stairs down start a row under the floor ('first step under the floor')
    cellar_rail: str = ''   # a fence along the opening over the stairs down
    cellar_under: str = ''  # the stairs down closed underneath with this block
    weathered: bool = False   # cracked and mossy blocks mixed into the walls
    mixed: tuple = ()     # rubble: the blocks mixed with the walls' block
    mix_seed: int = 0
    own_shared: bool = False   # 'the shared wall its own': a second building's walls win where it shares one
    crown_corners: bool = False   # 'band over the corners': the band at the top over the corner posts too     # 'pattern 93': which fixed pattern the mixed blocks fall in
    ladder_right: bool = False   # the ladder in the inside back-right corner (`ladder: back right`), not back-left
    ladder_front: bool = False   # the ladder in the inside front-left corner, against the left wall
    ladder_up: bool = False      # the ladder on up through the floor under a flat roof (`ladder: ..., to the roof`)
    ladder_side: bool = False    # the ladder in its back corner hung on the side wall (`ladder: on the side wall`)
    braces: str = ''      # open walls: upside-down stairs of this wood beside each post under the beam ("yes": the posts')
    ties: bool = False    # open walls: a beam across over each pair of posts, a row over the beam
    boarded: str = ''     # open walls: the upper storeys' runs boarded with this block between the posts ("yes": the posts' planks)
    upper: int = 0        # the walls' height upstairs, a half storey under the roof; 0 means `height`
    corners_out: bool = False   # corner posts standing out of the walls, 2 x 2 pilasters
    wall_thick: int = 1   # the walls' thickness in blocks, inward from the face (`walls: ..., 3 thick`)
    foot_rows: int = 1    # the foot's rows (`cobblestone 2 high at the foot`)
    panels: int = 0       # the walls between the corner pilasters recessed this many blocks; 0 none
    pilasters: int = 0    # the pilasters' width along each face, the corner in it
    quoins: str = ''      # quoins of this block set in the walls' corners in place of posts; '' none
    quoin_way: str = ''   # 'long and short' (the corner and a stone beside it, along each wall in turn) or 'every other row'
    quoin_rows: int = 0   # rows in each course of quoins
    quoin_above: bool = False   # the courses counted from the row over the foot, not the walls' lowest
    quoin_skip: tuple = ()      # 'none at the back right': corners left without quoins
    floor_lines: tuple = ()     # (block, every): diagonal lines across the ground floor
    quoin_over_bands: bool = False   # the quoins in the bands' rows too ('over the bands')
    band_below: bool = False    # at a set-back floor, the band round the tier below ('band below the set-backs')
    unlined: set = field(default_factory=set)   # (x, z) of floor under a tower's doorways: the plain floor
    tower_rooms: dict = field(default_factory=dict)   # {(place, storey from 0): (x0, x1, z0, z1)} inside a tower's room
    pier: str = ''        # the block each corner post stands on, its lowest block; '' none
    beam_block: str = ''  # an open wall's beam; '' : the posts' (or the corners') block
    band: str = ''        # a row of another block round the walls at the upper floor; '' means none
    band_at: str = ''     # 'at' the upper floor, or 'under' it (the ground storey's top row)
    band_every: bool = False   # the band at every floor (and the floor under the roof), not the upper one only
    band_more: tuple = () # a band at every set-back: its blocks after the first, a row each, bottom up
    band_plinth: bool = False   # and its last block round the tier above in its lowest row
    band_high: int = 0    # its rows; 0: as thick as the floor (at it), or 1 (under it)
    posts: str = ''       # a post of this block every `posts_every` blocks along each wall; '' means none
    posts_every: int = 0
    posts_up: bool = False   # the posts on the walls upstairs only
    posts_at: tuple = ()  # the walls the posts stand in ('front', ...); () means every wall
    posts_from: str = ''  # 'right' or 'back': counted from that corner, not the left or front one
    setback: int = 0      # blocks each tier stands in from the one below, on every side; 0 means none
    setback_every: int = 1   # storeys in each tier
    open: tuple = ()      # the walls left open, on posts: 'front', 'back', 'left', 'right'
    beam: bool = True     # a beam along the top of each open wall; False for 'no beam'
    crown: str = ''       # a band of this block round the walls' top rows; '' means none
    crown_high: int = 0   # its rows
    corbels: str = ''     # a course of corbels of this block under it, a block out; '' means none
    thick: int = 1        # rows in each floor between storeys (and under the roof)
    lid: str = ''         # a floor over the top storey, the roof on it, of this block; '' means none
    floor_inside: bool = False   # the ground floor inside the walls only, the walls on the ground
    ceiling: bool = False        # the top storey's top row a ceiling of the floors' block, at the plate
    slatted: bool = False        # the floors between storeys of a wood's trapdoors and slabs, row by row
    footing: str = ''            # the ground floor's row under the walls of this block; '' the floor's
    rows: int = 0         # the walls' rows from the base, the top storey cut off there (a tower's `23 tall`); 0: by storeys
    last: int = 0         # the top storey's wall height when it has its own (`6 tall at the top`); 0 means `height`
    buttresses: str = ''  # a stepped buttress of this block every `buttress_every` blocks along each wall; '' none
    buttress_every: int = 0
    batter: int = 0       # a battered foot a block out round the walls, this many rows, a stair on top; 0 none
    shape: str = ''       # the plan seen from above: 'round', 'octagon', or '' for the box's square (plan.py)
    heights: tuple = ()   # each storey's wall height in turn, bottom up (`6, 4 and 5 tall`); () means by `height`
    terrace_floor: str = ''   # the terraces round storeys set back paved with this block; '' the floors upstairs'
    tiers: dict = field(default_factory=dict)   # {storey from 0: tiers.Tier}: a storey's walls of their own
    setback_sides: dict = field(default_factory=dict)   # {'front', 'back', 'left', 'right': (blocks in for each
                          # tier in turn, the last again for any more)} when the sides differ; {} means `setback` all round

    def height_of(self, i):
        """Storey i's wall height."""
        if self.heights:
            return self.heights[min(i, len(self.heights) - 1)]
        if self.last and i == self.storeys - 1:
            return self.last
        return self.upper if i and self.upper else self.height

    def storey_base(self, i):
        """y of the lowest wall layer of storey i (0 is the ground storey)."""
        return self.base + sum(self.height_of(k) + self.thick for k in range(i))

    def storey_box(self, i):
        """Storey i's walls as a box of their own: above the ground storey,
        as much bigger as the jetty sticks out."""
        j = self.jetty if i else 0
        s = j if self.jetty_sides else 0
        t = i // self.setback_every                     # tiers under it
        if self.setback_sides:                          # each side in by its own amounts, tier by tier
            f, b, l, r = (sum(self.setback_sides.get(side, (0,))[min(k, len(self.setback_sides.get(side, (0,))) - 1)]
                              for k in range(t)) for side in ('front', 'back', 'left', 'right'))
            return dataclasses.replace(self, x0=self.x0 - s + l, width=self.width + 2 * s - l - r,
                                       z0=self.z0 - j + f, depth=self.depth + j - f - b)
        k = -self.setback * t                           # a tier set back: smaller on every side
        return dataclasses.replace(self, x0=self.x0 - s - k, width=self.width + 2 * (s + k), z0=self.z0 - j - k,
                                   depth=self.depth + j + 2 * k)

    def walls_of(self, i):
        """The block of storey i's walls (its tier's own, when said)."""
        t = self.tiers.get(i)
        if t and t.block:
            return t.block
        return self.upstairs if i and self.upstairs else self.walls

    def corners_of(self, i):
        """The block of storey i's corner posts."""
        return self.upper_corners if i and self.upper_corners else self.corners

    top = property(lambda self: self.base + self.rows - 1 if self.rows else
                   self.storey_base(self.storeys) - 1 - (0 if self.lid else self.thick))   # the highest wall
                          # layer: the top storey's, or with a floor under the roof, that floor's, or the rows said
    cellar_floor = property(lambda self: self.base - 2 - self.cellar)   # y of the cellar's floor
    x1 = property(lambda self: self.x0 + self.width - 1)               # the back-right corner
    z1 = property(lambda self: self.z0 + self.depth - 1)


# ------------------------------------------------------------------ reading
def read_box(src, n, value):
    """'7 wide, 5 deep, 4 tall' -> a Box; '2 tall upstairs' may follow."""
    example, upper, last, rest = 'box: 8 wide, 6 deep, 4 tall, 2 tall upstairs', 0, 0, []
    heights, lone = [], []                              # '6, 4 and 5 tall': a height for each storey in turn
    for p in _phrases(value):
        if re.fullmatch(r'\d+', p):
            lone.append(int(p))
            continue
        t = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:tall|high)(?:\s+per storey)?', p)
        if lone and t:
            if heights:
                _err(src, n, f"say the storeys' heights once, like 'box: 26 wide, 10 deep, 6, 4 and 5 tall'")
            heights, lone = lone + [int(t[1])], []
            if not all(heights):
                _err(src, n, "a storey 0 tall is no storey: say each storey's height, like "
                             "'box: 26 wide, 10 deep, 6, 4 and 5 tall'")
            rest.append(f'{heights[0]} tall')
            continue
        if lone:
            _err(src, n, f"'{lone[0]}' what? Say a height for each storey in turn, like "
                         f"'box: 26 wide, 10 deep, 6, 4 and 5 tall'")
        t = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:tall|high) (?:at|on) the top(?: storey)?|'
                         r'(?:the )?top storey,? (\d+)(?:\s+blocks?)?\s+(?:tall|high)', p)
        if t:                                           # 'box: 11 wide, 11 deep, 4 tall, 5 tall at the top'
            if last or not int(t[1] or t[2]):
                _err(src, n, f"'{p}': say the top storey's height once, like 'box: 11 wide, 11 deep, 4 tall, "
                             f"5 tall at the top'")
            last = int(t[1] or t[2])
            continue
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:tall|high)\s+upstairs|upstairs:?\s+(\d+)(?:\s+blocks?)?\s+(?:tall|high)', p)
        if not m and re.search(r'\b(knee|half|attic)\b', p):
            _err(src, n, f"say how tall the half storey's walls are, like '{example}'")
        if m and upper:
            _err(src, n, f"'{p}' is extra: say it once, like '{example}'")
        upper, rest = (int(m[1] or m[2]), rest) if m else (upper, rest + [p])
    if lone:
        _err(src, n, f"'{lone[0]}' what? Say what each number is, like 'box: 7 wide, 5 deep, 4 tall', or a height "
                     f"for each storey in turn, like 'box: 26 wide, 10 deep, 6, 4 and 5 tall'")
    size, _ = _sizes(src, n, ', '.join(rest), 'box: 7 wide, 5 deep, 4 tall')
    if upper and not 0 < upper < size['tall']:
        _err(src, n, f"a half storey is lower than the storey under it: '{upper} tall upstairs' must be "
                     f"less than {size['tall']} tall, like '{example}'")
    if upper and last:
        _err(src, n, "a half storey is the top storey, its height said 'upstairs': leave out 'at the top'")
    if heights and (upper or last):
        _err(src, n, f"the storeys' heights are said in turn: leave out '{'upstairs' if upper else 'at the top'}'")
    return Box(size['wide'], size['deep'], size['tall'], upper=upper, last=last, heights=tuple(heights))


SET_BACK = (r'(?:set back|set in|stepping in|stepped in|steps? in)\s+(\d+)(?:\s+blocks?)?'
            r'(?:\s+(?:on each side|each side|all round|all around))?'
            r'(?:\s+(?:every|each)\s+(\d+\s+)?storeys?)?')


SIDE_BACK = (r'(?:(?:set back|set in|stepping in|stepped in|steps? in)\s+)?(none|\d+(?:\s+then\s+\d+)*)(?:\s+blocks?)?'
             r'\s+(?:at|on) the (front|back|sides|left|right)(?: sides?| walls?)?')
SIDES = {'front': ('front',), 'back': ('back',), 'left': ('left',), 'right': ('right',), 'sides': ('left', 'right')}


def read_storeys(src, n, value):
    """'2' -> (2, 0, 1, {}); '6, set back 2 every 2 storeys' -> (6, 2, 2, {}):
    how many, how far each tier stands in, how many storeys a tier holds,
    and, when the sides differ ('set back 4 then 3 at the sides, 1 at the
    front'), each side's amounts tier by tier. A cellar is not counted
    here: it has a line of its own."""
    example = "storeys: 6, set back 2 every 2 storeys"
    sides_example = "storeys: 3, set back 4 then 3 at the sides, 1 at the front"
    back, rest, sides, every = None, [], {}, None
    for p in _phrases(value):
        e = re.fullmatch(r'(?:every|each)\s+(\d+\s+)?storeys?', p)
        if e and (sides or back):                       # 'set back 2 at the sides, every 2 storeys'
            every = int(e[1] or 1)
            continue
        q = re.fullmatch(SIDE_BACK + r'(?:\s+(?:every|each)\s+(\d+\s+)?storeys?)?', p)
        if q and (sides or re.match(r'(set back|set in|stepping in|stepped in|steps? in)\b', p)):
            amounts = (0,) if q[1] == 'none' else tuple(int(a) for a in q[1].split('then'))
            for side in SIDES[q[2]]:
                if side in sides:
                    _err(src, n, f"the {side} is set back twice: say each side once, like '{sides_example}'")
                sides[side] = amounts
            every = int(q[3] or 1) if q[3] else every
            continue
        m = re.fullmatch(SET_BACK, p)
        if not m and re.search(r'\b(set ?back|setback|step|stepping|stepped|tiers?)\b', p):
            _err(src, n, f"say how far each tier stands in and how many storeys it holds, like '{example}', "
                         f"or each side's, like '{sides_example}'")
        if m and (back or sides):
            _err(src, n, f"'{p}' is extra: say it once, like '{example}'")
        if m and not int(m[1]):
            _err(src, n, f"a tier set back 0 is no set-back: leave it out, or write it like '{example}'")
        back, rest = ((int(m[1]), int(m[2] or 1)), rest) if m else (back, rest + [p])
    count = _storeys(src, n, ', '.join(rest))
    if sides:
        if not any(any(a) for a in sides.values()):
            _err(src, n, f"every side is set back 0, which is no set-back: write it like '{sides_example}'")
        back = (max(max(a) for a in sides.values()), every or 1)
    if back and back[1] >= count:
        _err(src, n, f"with {count} storeys, a tier of {back[1]} has nothing above it to set back: "
                     f"write it like '{example}'")
    return (count, *(back or (0, 1)), sides)


def _storeys(src, n, value):
    """'2' -> 2."""
    if 'cellar' in value or 'basement' in value:
        _err(src, n, "the cellar goes on a line of its own, like 'cellar: 3 tall'")
    if re.search(r'\.5|half|½', value):
        _err(src, n, "for a half storey, write 'storeys: 2' and say how tall it is on the box line, "
                     "like 'box: 8 wide, 6 deep, 4 tall, 2 tall upstairs'")
    return _count('storeys', 'storey', 2)(src, n, value)


def check_set_back(box, got, fail):
    """Each tier fits inside the one below, and nothing so far meets a wall
    that steps in."""
    if not box.setback:
        return
    top = box.storey_box(box.storeys - 1)
    if top.width < 3 or top.depth < 3:
        fail('storeys', f'the top tier would be {top.width} x {top.depth}: set back less, or make the box bigger')
    for word, what in (('jetty', 'a jetty'), ('wing', 'a wing'), ('tower', 'a tower in a corner'), ('balcony', 'a balcony'),
                       ('chimney', 'a chimney'), ('stairs', 'stairs (the ladder climbs each tier)')):
        if word in got and not (word == 'stairs' and (got[word].winding or got[word].outside or got[word].switchback)) \
                and not (word == 'tower' and got[word].out):   # winding stairs go round each tier; towers standing out rise from the ground
            fail('storeys', f"storeys set back can't have {what} so far: leave out one or the other")
    if box.corners_out:
        fail('storeys', "storeys set back can't have corners standing out so far: leave out one or the other")
    if box.upper:
        fail('storeys', "a half storey is the room under the roof; storeys set back are whole storeys: "
                        "leave out one or the other")


def build_terraces(w, box, parapet=None):
    """Where a tier is set back, the floor under it carried out to the walls
    of the tier below, a terrace, edged with that tier's walls; with the
    roof's `parapet` (the parapet's block, a merlon maker or None, a
    coping maker or None, its rows, and a pinnacle maker or None), a
    parapet round it too."""
    rows = parapet[3] if parapet and len(parapet) > 3 else 1   # the parapet's rows
    for i in range(box.setback_every, box.storeys, box.setback_every):
        lo, up, y = box.storey_box(i - 1), box.storey_box(i), box.storey_base(i) - 1
        rim = {(x, z) for x, z, _ in plan_rim(lo)}
        for x, z in sorted(cells(lo) - cells(up)):      # not where the tier above stands
            edge = (x, z) in rim
            for yy in range(y - box.thick + 1, y):  # a thick floor's rows under its top one
                w.put(x, yy, z, box.walls_of(i - 1))
            w.put(x, y, z, box.walls_of(i - 1) if edge else box.terrace_floor or box.upper_floor)
            if edge and parapet:
                w.fill(x, y + 1, z, x, y + rows, z, box.walls_of(i - 1))
        if parapet and parapet[1]:
            parapet[1](w, lo, y + 1 + rows, box.walls_of(i - 1))
        if parapet and len(parapet) > 2 and parapet[2]:  # on the parapet and its merlons
            parapet[2](w, sorted(rim - cells(up)), y + 1, box.walls_of(i - 1))
        if parapet and len(parapet) > 4 and parapet[4]:  # on its corners, over the merlons
            parapet[4](w, lo, y + 1, box.walls_of(i - 1))


def check_half_storey(box, fail):
    """A half storey is the storey above the ground one, under the roof;
    a top storey of its own height has storeys under it; a height for
    each storey, as many as there are."""
    if box.heights and len(box.heights) != box.storeys:
        fail('box', f"the box line gives {len(box.heights)} storeys' heights and the storeys line says "
                    f"{box.storeys}: give one height for each storey")
    if box.last and box.storeys < 2:
        fail('box', f"the top storey is the only one: say its height as the box's, like 'box: {box.width} wide, "
                    f"{box.depth} deep, {box.last} tall', or add 'storeys: 2'")
    if box.upper and box.storeys != 2:
        fail('box', "there is no upstairs: add 'storeys: 2'" if box.storeys < 2 else
             f"a half storey is the top one, under the roof: with '{box.upper} tall upstairs', "
             f"write 'storeys: 2'")


# ------------------------------------------------------------------ building
def build_shell(w, box, plinth):
    """A box's plinth (if raised), floor, and each storey's hollow walls and
    corner posts (see geometry._storey)."""
    if box.shape:                                       # round or an octagon: the plan's cells
        for x, z in cells(box):
            if plinth:
                w.fill(x, -plinth.into, z, x, box.base - 1, z, plinth.block)
            if box.floor and (not plinth or (x, z) in inside(box)):
                w.put(x, box.base - 1, z, box.floor)
    elif plinth:                                        # solid under the footprint
        w.fill(box.x0, -plinth.into, box.z0, box.x1, box.base - 1, box.z1, plinth.block)
    p = bool(plinth)                                    # the plinth's block under the walls
    if box.floor and not box.shape:                     # none: open all round, on the ground
        if box.floor_inside and not p:                  # 'inside the walls': the walls on the ground, the
            o = {k: 0 if k in box.open else 1 for k in ('front', 'back', 'left', 'right')}   # floor out under an open wall
            w.fill(box.x0 + o['left'], box.base - 1, box.z0 + o['front'], box.x1 - o['right'], box.base - 1,
                   box.z1 - o['back'], box.floor)
        else:
            w.fill(box.x0 + p, box.base - 1, box.z0 + p, box.x1 - p, box.base - 1, box.z1 - p, box.floor)
    for i in range(box.storeys):
        _storey(w, box, i)
