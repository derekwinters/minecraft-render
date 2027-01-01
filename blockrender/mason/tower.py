"""The word `tower:` (or `turret:`): a square corner of the box rising higher.

`tower: front left, 3 wide, 3 storeys` takes the front-left 3 x 3 of the
box, its two outer walls the box's, and carries it up through the roof
to 3 storeys counted from the ground. Its storeys are built as the box's
are, it gets windows by the windows line, and a small hip roof of the
roof's block on top (`spire`: a spire of it). It must have more storeys than the box, leave 2
blocks of the box beside it, and stay clear of a corner chimney, the
wing's roof and a jetty.

`outside` stands the tower beside the box instead: against that corner's
side wall, its front (or back) in line with the box's, from the ground
up, with walls of its own and a doorway into the house on each of the
box's storeys.

`tower: front left and back right, 3 wide, 3 storeys` (or `every corner`,
`the front corners`) raises one in each corner named, all alike.

`standing out` stands each tower a block out of both walls instead, from
the ground, the box's corner in its middle (as the greymantle banks'
corner towers); `crenellated` gives a tower a flat top with merlons on its
rim in place of a roof.

`tower: front left, 3 wide, 6 tall, corbelled, spire` hangs a turret off
the corner instead (a bartizan): a block out of both walls, its walls 6
rows from 3 under the eaves to 3 over them, on a ring of corbels.
"""
import dataclasses
import itertools
import re
from dataclasses import dataclass, field

from .box import Box, build_shell
from .geometry import _door_spot, _glaze, _spread, _storey, _walls
from .walls import BATTER, band_floors, band_rows, battered_rows, build_band
from .reading import FACING, OUT, _block, _coping, _err, _merlons, _flag, _no_stray_not, _phrases, _sizes, _spot
from ..palette import PALETTE, STAIRS_FOR
from .roof import (CRENELLATED, SOLID, Roof, _roof_on, _spire_on, check_spire, cope, coping_slab, corbel_course, crenellate,
                   parapet_on_corbels, rim)


CORNERS = ('front left', 'front right', 'back left', 'back right')
EVERY = r'(?:(?:at|in) )?(?:every|each|all(?: four)?|the four|four) corners?'    # 'every corner'
PAIR = r'(?:(?:at|in) )?(?:the |both )?(front|back|left|right) (?:two )?corners'   # 'the front corners'
OUTSIDE = ('outside', 'outside the box', 'outside the house', 'beside the box', 'beside the house')   # the mark, other names
CORBELLED = ('corbelled', 'corbelled out', 'corbelled out 1', 'on corbels', 'corbelled out of the corner')
ENDS = r'(?:at )?(?:(?:both|each|either|the two|the) ends|(?:the )?(left|right) end)(?: of the (?:wall|run))?'   # a straight wall run's
MIDDLE = r'(?:in )?(?:the )?middle(?: of the (?:wall|run))?'      # a straight wall run's middle
SIDES = ('front', 'back', 'left', 'right')          # a side alone: its middle, on a wall run
PLACES = CORNERS + SIDES + ('middle', 'left end', 'right end')   # in the order they are said back
STANDING_OUT = ('standing out', 'sticking out', 'standing proud', 'proud of the walls', 'standing out of the walls')

TOP_BAND = ('band at the top', 'banded at the top', 'a band at the top')   # its top row of the band's block
BANDED_THROUGH = ('banded through', 'the bands through it', 'bands through it')   # a solid tower's band through its middle
FLOORS_IN = ('floors into the inside corner', 'floors through the inside corner', 'floors into its inside corner')

@dataclass
class Tower:
    """A square box in a corner of the box, its two outer walls in line
    with the box's, rising through the roof with storeys of its own."""
    place: str            # a corner: 'front left', 'back right', ...
    wide: int             # along both sides
    storeys: int          # counted from the ground, more than the box's
    box: Box | None = None   # the tower as a box, set when built
    roof_y: int = 0       # y of its roof's top, set when built
    spire: bool = False   # a spire on top, not a hip roof
    outside: bool = False # beside the box, against its side wall, not in its corner
    doorway: tuple = ()   # outside: (x of the box's wall, x of the tower's, z) of the doorway between, set when laid out
    places: tuple = ()    # every corner it stands in ('front left', 'back right'); () means `place` alone
    boxes: list = None    # each tower as a box, set when built
    corbelled: bool = False   # a turret hung off the corner on corbels, a block out of both walls
    tall: int = 0         # a corbelled turret's walls, in rows: half under the eaves, half over; any
                          # other tower's walls in rows from its foot (its storeys then worked out)
    corbel_block: str = ''   # its corbels' block; '' : the walls'
    out: bool = False     # standing a block out of both walls, from the ground: the corner in its middle
    crenellated: bool = False   # a flat top with merlons on its rim, not a hip roof or a spire
    out_by: int = 1       # standing out this many blocks (`standing 2 out`; on a wall run only so far)
    batter: int = 0       # a battered foot a block out round it, this many rows, a stair on top; 0 none
    out_at: dict = field(default_factory=dict)   # {'front', 'back', 'sides': blocks out} where a box's tower stands
                          # out by its own amount there (`2 out at the front`, `flush at the sides`); {} : out_by all round
    coping: str = ''      # a crenellated top's slabs on each merlon: a block, 'yes' the walls', '' none
    top_corbels: str = '' # a crenellated top standing a block out on corbels: their block, 'yes' the walls', '' none
    merlons: int | None = None   # merlons on the site's even (0) or odd (1) blocks; None: counted from each corner
    solid: bool = False   # filled with its walls' block from its foot to its top, no rooms or windows; its spire too
    top_band: bool = False   # its top row (under the merlons) all of the walls' band's block
    rooms: tuple = ()        # solid: storeys (from 1) hollowed into a room each, a doorway from the house
    stair: tuple | None = None   # (corner, storey): that one a stair tower, a stair round a newel up to that storey
    through: bool = False    # solid: the walls' band through it too, not just round it, and its top band
    floors_in: bool = False  # standing out: the house's floors through its inside corner, the cell in the room's corner
    railed: str = ''         # on a wall run: a railed top on corbels of this block (rampart.railed_tower); '' none
    skirt: str = ''          # railed: a block of this and its slab on it round its foot, a block out
    band: str = ''           # railed: its walls' row level with the walk's corbels this block
    slit_rows: tuple = ()    # railed: a slit in the middle of each outer face at each of these rows
    slit_tall: int = 2
    sills: str = ''          # railed: a block of this under each slit
    floors_at: tuple = ()    # railed: the floors' tops, the floor line's thickness under each
    ladder: tuple = ()       # railed: (corner, wall[, 'first floor']) of the ladder inside, up to the deck
    door: tuple = ()         # railed: ('corner', facing) in the corner nearest the yard, or ('double', '') toward the yard
    lintel: str = ''         # railed: a block over each door
    frame: str = ''          # railed: a jamb and head of this round each walk doorway
    banner: tuple = ()       # railed: (colour, row) on its outer face
    banner_face: str = ''    # railed: the outer face the banner hangs on ('front', ...); '' the first outside
    foot_band: str = ''      # railed: its walls' bottom row this block
    capped: bool = False     # railed: a curtain lantern right under its corbels gives way to the rail
    shift: int = 0           # on a wall run: blocks along its wall from the middle, right or back (+), left or front (-)
    solid_below: bool = False   # storeyed: solid from the ground to its first floor (a passage cuts through)
    top_course: str = ''     # storeyed: its walls' top row this block
    torch: tuple = ()        # storeyed: (corner, wall, row) of a torch inside

    def out_of(self, side):
        """How far a box's tower standing out stands out of the `side` wall ('front', 'back', 'left', 'right')."""
        return self.out_at.get('sides' if side in ('left', 'right') else side, self.out_by)

    right = property(lambda self: 'right' in self.place)
    back = property(lambda self: 'back' in self.place)

    def beside(self, box):
        """Outside: the cells of the box's wall the tower stands against (no windows there)."""
        if self.out:                                    # standing out: the box's walls inside it
            return {(x, y, z) for x, z in self.footprint(box) for y in range(box.base, box.top + 1)}
        if not self.outside:
            return set()
        x = box.x1 if self.right else box.x0
        return {(x, y, z) for z in range(self.box.z0, self.box.z1 + 1) for y in range(box.base, box.top + 1)}

    def footprint(self, box):
        """Standing out: the (x, z) of each corner's tower, a block out of both walls."""
        return {(x + i, z + j) for place in self.places or (self.place,)
                for x, z in [self.corner(box, place)] for i in range(self.wide) for j in range(self.wide)}

    def corner(self, box, place):
        """Standing out: (x0, z0) of the tower at `place`, out of each wall by its own amount."""
        t = self.wide
        return (box.x1 - t + 1 + self.out_of('right') if 'right' in place else box.x0 - self.out_of('left'),
                box.z1 - t + 1 + self.out_of('back') if 'back' in place else box.z0 - self.out_of('front'))


RAILED_EXAMPLE = 'tower: every corner, 8 wide, 13 tall, standing 2 out, railed on polished diorite corbels'
ROWS = r'(\d+(?:(?:, | and )\d+)*)'                    # '2 and 8', '2, 8 and 14'


def _railed_parts(src, n, value):
    """Take a railed tower's parts out of a line -> ({field: value}, the rest)."""
    got = {}
    for key, pattern in (('slit_rows', rf'slits (\d+) (?:tall|high) at rows? {ROWS}'), ('floors_at', rf'floors at {ROWS}')):
        m = re.search(rf'(?:^|, ){pattern}(?=, (?!\d)|$)', value)
        if m:
            nums = tuple(int(k) for k in re.findall(r'\d+', m.group(m.lastindex)))
            got[key] = nums
            if key == 'slit_rows':
                got['slit_tall'] = int(m[1])
            value = (value[:m.start()] + value[m.end():]).strip(', ')
    rest = []
    for p in [q.strip() for q in value.split(',') if q.strip()]:   # split on commas only: 'storeys 2 and 3' stays whole
        if m := re.fullmatch(r'railed(?: top)? on (?:an? )?(.+?) corbels?', p):
            got['railed'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:a )?skirt of (.+)', p):
            got['skirt'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:an? )?(.+?) band level with the corbels', p):
            got['band'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) sills', p):
            got['sills'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:a )?ladder in the ((?:front|back) (?:left|right)) corner on the (front|back|left|right) wall( from the first floor)?', p):
            got['ladder'] = (m[1], m[2]) + (('first floor',) if m[3] else ())
        elif m := re.fullmatch(r'(?:a )?door in the inner corner facing (front|back|left|right)', p):
            got['door'] = ('corner', m[1])
        elif re.fullmatch(r'(?:a )?door double on the ward side|(?:a )?double door on the ward side', p):
            got['door'] = ('double', '')
        elif m := re.fullmatch(r'(?:an? )?(.+?) lintels?', p):
            got['lintel'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'walk doors framed (?:in|with) (.+)', p):
            got['frame'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:an? )?(\w+) banner on the (field|front|back|left|right) face at row (\d+)'
                               r'(?: (left|right) of the middle)?', p):
            got['banner'] = (m[1], int(m[3])) + ((m[4],) if m[4] else ())
            if m[2] != 'field':
                got['banner_face'] = m[2]
        elif m := re.fullmatch(r'(.+?) at the foot', p):
            got['foot_band'] = _block(src, n, m[1])
        elif p == 'lanterns under its corbels capped':
            got['capped'] = True
        elif m := re.fullmatch(r'(\d+) (left|right|front|back) of the middle', p):
            got['shift'] = int(m[1]) * (1 if m[2] in ('right', 'back') else -1)
        elif p == 'solid below the first floor':
            got['solid_below'] = True
        elif (m := re.fullmatch(r'(?:an? )?(.+?) band at the top', p)) and m[1] not in ('a', 'the'):
            got['top_course'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:a )?torch in the ((?:front|back) (?:left|right)) corner on the (front|back|left|right) wall at row (\d+)', p):
            got['torch'] = (m[1], m[2], int(m[3]))
        else:
            rest.append(p)
    if got and 'railed' not in got and 'floors_at' not in got and set(got) != {'shift'}:
        _err(src, n, f"'{next(iter(got))}' is a railed or storeyed tower's (on a wall run): add 'railed on "
                     f"polished diorite corbels' or 'floors at 7 and 12', like '{RAILED_EXAMPLE}'")
    return got, ', '.join(rest)


def read_tower(src, n, value):
    """'front left, 3 wide, 3 storeys' (any order) -> a Tower."""
    example, where, storeys, rest = 'tower: front left, 3 wide, 3 storeys', [], 0, []
    railed, value = _railed_parts(src, n, value)
    value = re.sub(r'\bstoreys (\d+) and (\d+)', r'storeys \1+\2', value)
    coping, value = _coping(src, n, value)
    top_corbels, value = parapet_on_corbels(src, n, value, 'crenellated')
    solid, value = _flag(src, n, value, SOLID)
    if solid is False:
        _err(src, n, "a tower is hollow already: leave out 'not solid'")
    top_band, value = _flag(src, n, value, TOP_BAND)
    through, value = _flag(src, n, value, BANDED_THROUGH)
    floors_in, value = _flag(src, n, value, FLOORS_IN)
    rooms, stair, kept = (), None, []
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:with )?rooms on storeys? ([\d+]+)', p):
            rooms = tuple(int(k) for k in m[1].split('+'))
        elif m := re.fullmatch(r'(?:the )?((?:front|back) (?:left|right)) (?:one )?a stair tower to storey (\d+)', p):
            stair = (m[1], int(m[2]))
        else:
            kept.append(p)
    value = ', '.join(kept)
    merlons, value = _merlons(src, n, value)
    spire, value = _flag(src, n, value, ('spire', 'with a spire', 'a spire', 'spire roof', 'cone', 'spired'))
    outside, value = _flag(src, n, value, OUTSIDE)
    out_by, parts, batter, out_at = 1, [], 0, {}
    for p in _phrases(value):                          # 'battered 2 high': a sloped foot round it
        if m := re.fullmatch(BATTER, p):
            if batter:
                _err(src, n, f"'{p}' is extra: say the batter once, like 'tower: every corner, 8 wide, 2 storeys, "
                             f"standing 2 out, battered'")
            batter = battered_rows(src, n, p, m)
            continue
        parts.append(p)
    value, parts = ', '.join(parts), []
    for p in _phrases(value):                          # 'standing 2 out': how far
        m = re.fullmatch(r'(?:standing|sticking) (\d+)(?: blocks?)? out(?: of the walls?| of the field face)?', p)
        if m and not int(m[1]):
            _err(src, n, f"'{p}': a tower standing out stands at least 1 out; leave it out for none")
        side = re.fullmatch(r'(\d+|flush)(?: blocks?)?(?: out)? (?:at|on|of) the (front|back|sides)(?: walls?)?', p)
        if side:                                        # '2 out at the front', 'flush at the sides'
            if side[2] in out_at:
                _err(src, n, f"how far the towers stand out at the {side[2]} is said twice: say it once")
            out_at[side[2]] = 0 if side[1] == 'flush' else int(side[1])
            continue
        out_by, p = (int(m[1]), 'standing out') if m else (out_by, p)
        parts.append(p)
    out, value = _flag(src, n, ', '.join(parts), STANDING_OUT)
    crenellated, value = _flag(src, n, value, CRENELLATED)
    corbel_block, parts = '', []
    for p in _phrases(value):       # 'on deepslate brick corbels', 'corbelled on deepslate bricks'
        m = re.fullmatch(r'(?:corbell?ed(?: out)? )?on (?:an? )?(.+?)(?: corbels?)?', p)
        if m and (p.startswith('corbel') or p.endswith('corbels') or p.endswith('corbel')) and m[1] != 'corbels':
            corbel_block, p = _block(src, n, m[1]), 'corbelled'
        parts.append(p)
    corbelled, value = _flag(src, n, ', '.join(parts), CORBELLED)
    _no_stray_not(src, n, value, ['spire', 'outside', 'corbelled', 'standing out', 'crenellated'])
    if solid and (outside or corbelled):
        _err(src, n, f"a solid tower stands on the ground in its corner or out of it: {'a tower outside has doorways into the house' if outside else 'a corbelled turret hangs off the wall'}, so leave out 'solid'")
    tall = 0
    for p in _phrases(value):                          # a turret's rows, or a tower's from its foot
        t = re.fullmatch(r'(\d+)(?: blocks?| rows?)? (?:tall|high)', p)
        if t:
            tall, value = int(t[1]), ', '.join(q for q in _phrases(value) if q != p)
    for p in _phrases(value):
        if re.search(r'\b(against|in front|next to)\b', p):
            _err(src, n, "name the corner: a tower outside stands at it, against that side wall, like "
                         "'tower: front left, 5 wide, 3 storeys, outside'")
        if re.search(r'\b(doors?|doorways?|entrance)\b', p):
            _err(src, n, "a tower outside has a doorway into the house on each storey, with no word for it: "
                         "write 'tower: front left, 5 wide, 3 storeys, outside'")
        m = re.fullmatch(r'(\d+)[\s-]+(storey|story|stories|storeys)', p)
        if re.search(r'\b(above|higher|over|tall|high)\b', p) or m and storeys:
            _err(src, n, f"count the tower's storeys once, from the ground, like '{example}'")
        pair, end = re.fullmatch(PAIR, p), re.fullmatch(ENDS, p)
        spots = list(CORNERS) if re.fullmatch(EVERY, p) else [c for c in CORNERS if pair[1] in c] if pair else \
            [f'{end[1]} end'] if end and end[1] else ['left end', 'right end'] if end else \
            ['middle'] if re.fullmatch(MIDDLE, p) else \
            [_spot(re.sub(r'^(at|in) ', '', p))] if _spot(re.sub(r'^(at|in) ', '', p)) else []
        if set(spots) & set(where):
            _err(src, n, f"'{p}' is extra: name each corner once, like 'tower: front left and back right, "
                         f"3 wide, 3 storeys'" if spots[0] in where else
                         f"which corner? 'front left', 'front right', 'back left' or 'back right', like '{example}'")
        where, storeys = (where + spots, storeys) if spots else (where, int(m[1]) if m else storeys)
        rest += [] if spots or m else [p]
    if not where:
        _err(src, n, f"which corner? 'front left', 'front right', 'back left' or 'back right', like '{example}'")
    if outside and len(where) > 1:
        _err(src, n, "a tower outside stands at one corner so far: name one, or leave out 'outside'")
    if corbelled and (storeys or outside):
        _err(src, n, "a corbelled turret hangs off the corner, half under the eaves and half over: say how tall its "
                     "walls are, like 'tower: front left, 3 wide, 6 tall, corbelled'" if storeys else
                     "a tower is corbelled out of its corner or stands outside the box, not both")
    if corbelled and tall < 2:
        _err(src, n, "how tall are the turret's walls? Write it like 'tower: front left, 3 wide, 6 tall, corbelled'")
    if out and (outside or corbelled):
        _err(src, n, f"a tower stands out of its corner from the ground, or is {'outside the box' if outside else 'corbelled'}"
                     f": keep one")
    if out_at and not out:
        _err(src, n, "how far a tower stands out at a side goes with 'standing out', like 'tower: every corner, "
                     "5 wide, 31 tall, standing 1 out, 2 out at the front'")
    if crenellated and spire:
        _err(src, n, "a tower has a crenellated top or a spire: keep one")
    if merlons is not None and not crenellated:
        _err(src, n, "which blocks the merlons stand on goes with merlons: write it like 'tower: every corner, "
                     "3 wide, 3 storeys, crenellated, merlons on even blocks'")
    if coping and not crenellated:
        _err(src, n, "a coping caps the merlons of a crenellated top: write it like 'tower: every corner, 3 wide, "
                     "3 storeys, crenellated, stone brick coping'")

    if top_corbels and corbelled:
        _err(src, n, "a corbelled turret hangs on its own corbels: its top is crenellated on them or it is a turret, "
                     "keep one")
    if corbel_block and not corbelled:
        _err(src, n, "the corbels carry a corbelled turret: write it like 'tower: front left, 3 wide, 6 tall, corbelled'")
    if tall and storeys:
        _err(src, n, f"say how high the tower is once: in storeys ('{storeys} storeys') or in rows from its foot "
                     f"('{tall} tall')")
    if not storeys and not corbelled and not tall:
        _err(src, n, f"how many storeys, counted from the ground? Write it like '{example}', or its rows from "
                     f"its foot, like 'tower: every corner, 3 wide, 23 tall, standing out'")
    where = sorted(where, key=PLACES.index)
    return Tower(where[0], _sizes(src, n, ', '.join(rest), example, ('wide',))[0]['wide'], storeys, spire=bool(spire),
                 outside=bool(outside), places=tuple(where) if len(where) > 1 else (), corbelled=bool(corbelled),
                 tall=tall, corbel_block=corbel_block, out=bool(out), crenellated=bool(crenellated), out_by=out_by,
                 batter=batter, out_at=out_at, coping=coping, top_corbels=top_corbels, solid=bool(solid), merlons=merlons,
                 top_band=bool(top_band), floors_in=bool(floors_in), through=bool(through), rooms=rooms, stair=stair,
                 **railed)


def rows_of(tower):
    """A tower's rows from its foot, when said so (not a turret's); 0: by storeys."""
    return 0 if tower.corbelled else tower.tall


def tower_storeys(box, tower):
    """A tower said in rows (`23 tall`): its storeys, the box's, as many as
    reach its top row (the last cut off there)."""
    if tower.tall and not tower.corbelled and not tower.storeys:
        top, s = box.base + tower.tall - 1, 1
        while dataclasses.replace(box, storeys=s, rows=0).top < top:
            s += 1
        tower.storeys = s


def check_tower(box, tower, fail):
    """What every tower needs: more storeys than the box, and no jetty or half storey."""
    if tower.tall and not tower.corbelled and box.base + tower.tall - 1 <= box.top:
        fail('tower', f'a tower rises above the box: make it more than {box.top - box.base + 1} tall, its rows '
                      f'counted from its foot')
    if tower.storeys <= box.storeys:
        fail('tower', f'a tower rises above the box: give it more storeys than the box ({box.storeys})')
    if box.jetty or box.upper:
        fail('tower', f"a {'jettied house' if box.jetty else 'house with a half storey'} can't have a tower "
                      f"so far: leave out one or the other")


def check_standing_out(site, box, tower, fail):
    """Towers standing out need a block of the site round the box."""
    if any(not (0 <= x < site.width and 0 <= z < site.depth) for x, z in tower.footprint(box)):
        fail('tower', 'there is no room on the site for the towers standing out: move the box with at:')


def lay_out_outside_tower(site, box, tower, wing, ch, door, fail):
    """Where a tower outside the box stands: against its corner's side
    wall, its front or back in line with the box's; on the site, clear of
    the wing, a chimney and a side door; and the doorway between, in the
    middle of the wall they share."""
    t, side = tower.wide, 'right' if tower.right else 'left'
    tower_storeys(box, tower)
    check_tower(box, tower, fail)
    if not 3 <= t <= box.depth:
        fail('tower', f'a tower outside is at least 3 wide and no deeper than the box: here 3 to {box.depth}')
    if wing and wing.side == side:
        fail('tower', f'the wing is on the {side}: put the tower outside on the {wing.joined}')
    tb = tower.box = dataclasses.replace(box, x0=box.x1 + 1 if tower.right else box.x0 - t, width=t, depth=t,
                                         z0=box.z1 - t + 1 if tower.back else box.z0, storeys=tower.storeys,
                                         rows=rows_of(tower))
    if tb.x0 < 0 or tb.x1 >= site.width:
        fail('tower', 'there is no room on the site for the tower beside the box: move the box with at:')
    if ch and not ch.inside and any(tb.x0 <= x <= tb.x1 and tb.z0 <= z <= tb.z1 for x, z in ch.cells):
        fail('tower', f'the chimney stands where the tower would: put the tower in another corner')
    dz = door and _door_spot(box, side, door.wide)[1] + door.shift[1]   # a side door's z, moved
    if door and side in door.places + door.up and tb.z0 - 1 <= dz and dz + door.wide - 1 <= tb.z1 + 1:
        fail('tower', f'the {side} door would open into the tower: put the door or the tower somewhere else')
    zs = range(max(tb.z0, box.z0 + 1), min(tb.z1, box.z1 - 1) + 1)
    z = zs[(len(zs) - 1) // 2]                          # the middle of the shared wall
    tower.doorway = (box.x1, tb.x0, z) if tower.right else (box.x0, tb.x1, z)


def build_tower(src, n, w, box, tower, roof, windows, wing, ch, plinth=None):
    """A tower in a corner of the box: the box's roof cleared over it (and
    the overhang on its outer sides), then its storeys above the box's,
    each built as a storey of the box is, the first standing on a floor at
    the box's eaves; windows in its walls where the box's roof is not in
    front of them; and a hip roof of the box's roof block on top. A tower
    in several corners is one built in each."""
    tower_storeys(box, tower)
    if tower.places:
        for a, b in itertools.combinations(tower.places, 2):
            (af, al), (bf, bl) = a.split(), b.split()
            gain = (tower.out_of('left') + tower.out_of('right') if af == bf else
                    tower.out_of('front') + tower.out_of('back')) if tower.out and tower.out_at else 0
            if 2 * tower.wide + 1 > (box.width if af == bf else box.depth if al == bl else 2 * tower.wide + 1) + gain:
                _err(src, n, f"the towers in the {a} and {b} corners would meet: make them narrower, "
                             f"leaving a block of the box between")
        one = [dataclasses.replace(tower, place=place, places=()) for place in tower.places]
        for t in one:
            build_tower(src, n, w, box, t, roof, windows, wing, ch, plinth)
        tower.boxes, tower.box, tower.roof_y = [t.box for t in one], one[0].box, one[0].roof_y
        return
    right, back, t = tower.right, tower.back, tower.wide
    fail = lambda _, msg: _err(src, n, msg)
    if tower.corbelled:
        if windows and 'towers' in windows.rows:
            _err(src, n, "slits at rows go in a tower from the ground or in a corner so far, not a corbelled "
                         "turret: leave out 'in the towers at rows'")
        build_turret(src, n, w, box, tower, roof, windows)
        return
    if tower.out:                                       # from the ground, a block out of both walls
        check_tower(box, tower, fail)
        top = min(box.width - 2 * t + tower.out_of('left') + tower.out_of('right'),
                  box.depth - 2 * t + tower.out_of('front') + tower.out_of('back'))
        if not tower.out_at and not 3 <= t <= min(box.width, box.depth) - 3:
            _err(src, n, f'a tower standing out is at least 3 wide and leaves a block of the wall beside it: here 3 '
                         f'to {min(box.width, box.depth) - 3}')
        if tower.out_at and (t < 3 or top < 1):
            _err(src, n, 'a tower standing out is at least 3 wide and leaves a block of the wall between two: '
                         'make it narrower, or stand it further out')
        x0, z0 = tower.corner(box, tower.place)
        tb = tower.box = dataclasses.replace(box, x0=x0, width=t, depth=t, z0=z0, storeys=tower.storeys,
                                             rows=rows_of(tower), setback=0, setback_sides={})
        build_shell(w, tb, plinth)
    elif tower.outside:                                 # from the ground, beside the box
        tb = tower.box
        build_shell(w, tb, plinth)
        bx, tx, z = tower.doorway
        for i in range(box.storeys):                    # a doorway through both walls on each storey
            w.clear(min(bx, tx), box.storey_base(i), z, max(bx, tx), box.storey_base(i) + 1, z)
    else:
        check_tower(box, tower, fail)
        if not 3 <= t <= min(box.width, box.depth) - 2:
            _err(src, n, f'a tower is at least 3 wide and leaves 2 blocks of the box beside it: here 3 to '
                         f'{min(box.width, box.depth) - 2}')
        if ch and ch.place == tower.place:
            _err(src, n, f'the chimney is in the {tower.place} corner: put the tower in another corner')
        tb = tower.box = dataclasses.replace(box, x0=box.x1 - t + 1 if right else box.x0, width=t, depth=t,
                                             z0=box.z1 - t + 1 if back else box.z0, storeys=tower.storeys,
                                             rows=rows_of(tower))
        near = lambda x, z: tb.x0 - 1 <= x <= tb.x1 + 1 and tb.z0 - 1 <= z <= tb.z1 + 1   # noqa: E731
        if ch and ch.inside and ch.wall and any(near(x, z) for x, z in ch.cells + ch.against):
            _err(src, n, f'the chimney breast stands where the tower rises: put the tower in a corner away '
                         f'from the {ch.wall} wall\'s middle, or make the tower narrower')
        wb = wing and wing.box
        if wing and wing.cross and back and wb.x0 - 1 <= tb.x1 and tb.x0 <= wb.x1 + 1:
            _err(src, n, "the wing's roof would run into the tower: put the tower in a front corner, or make "
                         "the wing narrower")
        if wing and wing.side == ('right' if right else 'left') and wing.box.z0 - 1 <= tb.z1:
            _err(src, n, f"the wing's roof would run into the tower: put the tower in a front corner on that "
                         f"side, or make the wing less deep")
        y = (roof.ridge_y if roof else box.top) + 1
        w.clear(tb.x0 - (not right), box.top + 1, tb.z0 - (not back), tb.x1 + right, y, tb.z1 + back)
        for i in range(box.storeys, tower.storeys):
            _storey(w, tb, i)
    if tower.solid:                                     # filled inside, from its foot to its top
        fill_tower(w, box, tb, tower)
        if tower.out and plinth:                        # no floor inside it: the plinth's block under it
            w.fill(tb.x0 + 1, box.base - 1, tb.z0 + 1, tb.x1 - 1, box.base - 1, tb.z1 - 1, plinth.block)
        if tower.stair and tower.stair[0] == tower.place:   # the way up, round a newel inside it
            stair_tower(src, n, w, box, tb, tower.stair[1])
        elif tower.rooms:
            tower_rooms(src, n, w, box, tb, tower, tower.place)
    if box.band and (tower.out or tower.outside):       # the walls' band round it too, at the same rows
        build_band(w, box, None, [tb])
    if tower.top_band:                                  # its top row of the band's block, under the merlons
        if not box.band:
            _err(src, n, "'band at the top' is of the walls' band's block: add a band, like 'walls: stone bricks, "
                         "deepslate brick band at every floor'")
        for x in range(tb.x0, tb.x1 + 1):
            for z in range(tb.z0, tb.z1 + 1):
                if tower.through or x in (tb.x0, tb.x1) or z in (tb.z0, tb.z1):   # round it, or through it
                    w.put(x, tb.top, z, box.band)
    if tower.floors_in and not tower.out:               # built with the quoins (compiler), after them
        _err(src, n, "'floors into the inside corner' is for a tower standing out of its corner: add "
                     "'standing out'")
    if roof and tb.top < roof.ridge_y:
        _err(src, n, f"the tower's top (y = {tb.top}) is under the roof's ridge (y = {roof.ridge_y}): "
                     f"give it more storeys")
    for s in range(0 if tower.outside else box.storeys, tower.storeys) \
            if windows and not tower.solid and 'towers' not in windows.rows else ():
        if tb.storey_base(s) + windows.of(s, 'up') - 1 + windows.of(s, 'tall') > tb.top:   # cut off under its top row
            continue
        for name, cells, axis in _walls(tb, [], None):
            dx, dz = OUT[name]
            _spread(w, windows, s, name, cells, axis, tb.storey_base(s) + windows.of(s, 'up'), lambda pane, rows:
                    any(w.get(x + dx, yy, z + dz) for x, z in pane for yy in rows), windows.count(s, name, False))
    if windows and 'towers' in windows.rows:          # slits at rows, in the middle of its outer faces
        slits_in(src, n, w, box, tb, tower, windows)
    if tower.spire and not roof:
        _err(src, n, "a spire is made of the roof's block: add a 'roof:' line, like 'roof: gable, deepslate tiles'")
    if tower.spire:
        check_spire(tb, None, lambda _, msg: _err(src, n, msg), what='tower')
    if tower.crenellated:                               # a flat top, merlons on its rim
        crenellate_top(w, tb, tower, tb.walls_of(tower.storeys - 1))
    elif roof:
        r = Roof('spire' if tower.spire else 'hip', roof.block, pitch='steep' if roof.pitch == 'steep' else 'normal', flush=roof.flush and not tower.spire,
                 solid=tower.solid)
        (_spire_on if tower.spire else _roof_on)(w, tb, r)
        tower.roof_y = r.ridge_y


def _toward_house(box, tb, x, z):
    """The tower's wall cell beside (x, z), inside it, with the house's room
    on its other side, or None."""
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        wx, wz, ox, oz = x + dx, z + dz, x + 2 * dx, z + 2 * dz
        if (wx in (tb.x0, tb.x1) or wz in (tb.z0, tb.z1)) and box.x0 < ox < box.x1 and box.z0 < oz < box.z1 and \
                not (tb.x0 <= ox <= tb.x1 and tb.z0 <= oz <= tb.z1):
            return wx, wz
    return None


def _doorway(w, box, x, y, z, lintel=True):
    """A doorway 2 high through a tower's wall at (x, z) from floor row y,
    the floor's block under it, a quoin over it (`lintel`)."""
    w.remove(x, y, z)
    w.remove(x, y + 1, z)
    w.put(x, y - 1, z, box.floor)
    box.unlined.add((x, z))
    if lintel and box.quoins:
        w.put(x, y + 2, z, box.quoins)


def tower_rooms(src, n, w, box, tb, tower, place):
    """`rooms on storeys 2 and 3`: a solid tower hollowed into a room on each
    of those storeys (its floors the house's), a doorway into each from the
    house in its wall facing the next tower along the side, beside its inner
    corner."""
    left, front = tb.x0 < (box.x0 + box.x1) / 2, tb.z0 < (box.z0 + box.z1) / 2
    x, z = (tb.x1 - 1 if left else tb.x0 + 1), (tb.z1 if front else tb.z0)
    for s in tower.rooms:
        if not 2 <= s <= box.storeys:
            _err(src, n, f"rooms on storey {s}: the house has storeys 1 to {box.storeys}, and the first is the "
                         f"tower's solid foot")
        y = box.storey_base(s - 1)
        w.clear(tb.x0 + 1, y, tb.z0 + 1, tb.x1 - 1, y + box.height_of(s - 1) - 1, tb.z1 - 1)
        box.tower_rooms[(place, s - 1)] = (tb.x0 + 1, tb.x1 - 1, tb.z0 + 1, tb.z1 - 1)
        w.remove(x, y, z)
        w.remove(x, y + 1, z)
        w.put(x, y - 1, z, box.floor)
        box.unlined.add((x, z))


NEWEL_EVERY = 4           # a chiseled block in a stair tower's newel every this many rows from the floor


def stair_tower(src, n, w, box, tb, top):
    """`the back left one a stair tower to storey 3`: the tower 5 wide
    hollow from the ground up through that storey, a stair on every cell
    round a newel in its middle (the walls' block, a chiseled one every 4
    rows), climbing from the middle of its side toward the house (its
    floor there the floor's block) front to back, right to left, a stair a
    row; at each storey's floor a doorway onto it from the cell the stair
    stops on, a quoin over it."""
    if tb.width != 5 or tb.depth != 5:
        _err(src, n, "a stair tower is 5 wide so far: a stair on each of the 8 cells round its newel")
    if not 2 <= top <= box.storeys:
        _err(src, n, f"a stair tower climbs to storey 2 to {box.storeys}: the house's storeys")
    x0, z0 = tb.x0 + 1, tb.z0 + 1
    cycle = [(x0, z0), (x0 + 1, z0), (x0 + 2, z0), (x0 + 2, z0 + 1), (x0 + 2, z0 + 2), (x0 + 1, z0 + 2),
             (x0, z0 + 2), (x0, z0 + 1)]
    k = 3 if tb.x0 < (box.x0 + box.x1) / 2 else 7       # the middle of the side toward the house
    shaft_top = box.storey_base(top) - box.thick - 1 if top < box.storeys or box.lid else tb.top
    w.clear(x0, box.base, z0, x0 + 2, shaft_top, z0 + 2)
    newel, chiseled = (x0 + 1, z0 + 1), 'chiseled_' + box.walls
    for y in range(box.base, shaft_top + 1):
        w.put(newel[0], y, newel[1], chiseled if (y - box.base) % NEWEL_EVERY == 0 and chiseled in PALETTE
              else box.walls)
    w.put(cycle[k][0], box.base - 1, cycle[k][1], box.floor)
    treads, level = [], box.base
    stands = {level: cycle[k]}
    for s in range(1, top):
        target = box.storey_base(s)
        while level < target:
            k += 1
            treads.append((k, level))
            level += 1
        stands[level] = cycle[k % 8]
    for k_, y in treads:
        x, z = cycle[k_ % 8]
        nx, nz = cycle[(k_ + 1) % 8]
        w.put(x, y, z, STAIRS_FOR.get(box.walls, box.walls + '_stairs'), facing=FACING[(nx - x, nz - z)], half='bottom')
    for k_, y in treads:                                # head room: 3 rows over each
        x, z = cycle[k_ % 8]
        for yy in range(y + 1, y + 4):
            if (x, z) != newel and (x, yy, z) not in {(cycle[a % 8][0], b, cycle[a % 8][1]) for a, b in treads}:
                w.remove(x, yy, z)
    for y, (x, z) in stands.items():                    # a doorway onto each floor
        door = _toward_house(box, tb, x, z)
        if door is None:
            _err(src, n, "the stair tower's stair stops where no wall faces the house: make the house deeper")
        _doorway(w, box, door[0], y, door[1])


def floors_into_corner(w, box, tb):
    """The tower's cell in the room's corner (inside the box's walls):
    in each floor's rows (the ground floor's, each floor between storeys
    and the one under the roof) the block the floor has beside it, along
    the wall."""
    cells = [(x, z) for x in range(tb.x0, tb.x1 + 1) for z in range(tb.z0, tb.z1 + 1)
             if box.x0 < x < box.x1 and box.z0 < z < box.z1]
    rows = [box.base - 1] + [y for i in range(1, box.storeys + bool(box.lid))
                             for y in range(box.storey_base(i) - box.thick, box.storey_base(i))]
    for x, z in cells:
        nx = x + (1 if x < (box.x0 + box.x1) / 2 else -1)   # the floor's next cells along the two walls
        nz = z + (1 if z < (box.z0 + box.z1) / 2 else -1)
        for y in rows:
            beside = [b for b in (w.get(nx, y, z), w.get(x, y, nz)) if b is not None]
            floor = next((b for b in beside if not b.name.endswith('_stairs')), None)   # not a stair in it
            if floor is not None:
                w.put(x, y, z, floor.name, **floor.props)
    return cells


def fill_tower(w, box, tb, tower):
    """A solid tower: inside its walls, every row from its foot (over the
    box's, in the box's corner) to its top filled with that storey's walls'
    block, its floors and the house's ladder too, as the greymantle large
    bank's corner towers are."""
    foot = box.base if tower.out else box.top + 1
    banded = {y for i in band_floors(box) for y in band_rows(box, i)} if box.band and tower.through else set()
    for y in range(foot, tb.top + 1):
        i = max([k for k in range(tower.storeys) if tb.storey_base(k) - (k > 0) * tb.thick <= y] or [0])
        for x in range(tb.x0 + 1, tb.x1):
            for z in range(tb.z0 + 1, tb.z1):
                w.put(x, y, z, box.band if y in banded else tb.walls_of(i))   # the band through it, at its rows


def crenellate_top(w, tb, tower, walls):
    """A tower's crenellated top: merlons on its rim over its top row, a
    coping on each when said; on corbels, a parapet a block out all round
    on a course of them in its top row, the merlons on that, as the
    greymantle gatehouse's `machicolation`."""
    if tower.top_corbels:
        big = corbel_course(w, tb, tower.top_corbels, walls)
        for x, z in rim(big):
            if not w.get(x, tb.top + 1, z):
                w.put(x, tb.top + 1, z, walls)
        crenellate(w, big, tb.top + 2, walls, parity=tower.merlons)
        if tower.coping:
            cope(w, rim(big), tb.top + 1, coping_slab(tower.coping, walls))
        tower.roof_y = tb.top + 2
        return
    crenellate(w, tb, tb.top + 1, walls, parity=tower.merlons)
    if tower.coping:
        cope(w, rim(tb), tb.top + 1, coping_slab(tower.coping, walls), 1)
    tower.roof_y = tb.top + 1


def slits_in(src, n, w, box, tb, tower, windows):
    """The windows line's `in the towers at rows 15, 21 and 26`: a window
    in the middle of each of the tower's two outer faces (the sides its
    corner names) at each row, counted up from the box's walking level to
    its lowest block; one block wide when they are slits, else as wide as
    the windows upstairs, as tall as those. Cut into the walls, a solid
    tower's too."""
    wide, tall = 1 if windows.slits else windows.of(1, 'wide'), windows.of(1, 'tall')
    for row in windows.rows['towers']:
        y = box.base + row
        if y < tb.base or y + tall - 1 > tb.top:
            _err(src, n, f"the towers' window at row {row} is out of the tower (rows {tb.base - box.base} to "
                         f"{tb.top - box.base - tall + 1} for one {tall} tall): move it")
        for name in (('right' if tower.right else 'left'), ('back' if tower.back else 'front')):
            along = name in ('front', 'back')
            x = (tb.x0 + (tb.width - wide) // 2) if along else (tb.x0 if name == 'left' else tb.x1)
            z = (tb.z0 + (tb.depth - wide) // 2) if not along else (tb.z0 if name == 'front' else tb.z1)
            for i in range(wide):
                for yy in range(y, y + tall):
                    _glaze(w, x + i * along, yy, z + i * (not along), windows.block, 'x' if along else 'z')


def build_turret(src, n, w, box, tower, roof, windows=None):
    """A corbelled turret: a square a block out of both walls at its corner,
    the rest over the box's corner, its walls (the top storey's block) from
    half their height under the box's top row (that row counted with the
    half under) to half over, on a ring of
    upside-down stairs under them (as the greymantle tower houses'
    `parts.turret`), windows by the windows line's upstairs number and size
    in its two outer walls, in the middle of its height, the walls' band at
    the top in as many rows of its own top, and a hip roof or a spire of
    the roof's block."""
    t, top = tower.wide, box.storey_box(box.storeys - 1)
    if not 3 <= t <= min(top.width, top.depth) - 2:
        _err(src, n, f'a corbelled turret is at least 3 wide and leaves 2 blocks of the wall beside it: here 3 to '
                     f'{min(top.width, top.depth) - 2}')
    if box.jetty or box.upper:
        _err(src, n, f"a {'jettied house' if box.jetty else 'house with a half storey'} can't have a turret so far")
    x0 = top.x1 - t + 2 if tower.right else top.x0 - 1
    z0 = top.z1 - t + 2 if tower.back else top.z0 - 1
    tb = tower.box = dataclasses.replace(box, x0=x0, z0=z0, width=t, depth=t, base=box.top - tower.tall // 2,
                                         height=tower.tall, storeys=1, upper=0, jetty=0, setback=0, thick=1, lid='')
    walls = box.walls_of(box.storeys - 1)
    block = tower.corbel_block or walls
    stairs = STAIRS_FOR.get(block, block + '_stairs')
    for x in range(tb.x0, tb.x1 + 1):
        for z in range(tb.z0, tb.z1 + 1):
            if x in (tb.x0, tb.x1) or z in (tb.z0, tb.z1):
                facing = '+z' if z == tb.z0 else '-z' if z == tb.z1 else '+x' if x == tb.x0 else '-x'
                w.put(x, tb.base - 1, z, stairs if stairs in PALETTE else block,
                      **({'facing': facing, 'half': 'top'} if stairs in PALETTE else {}))
                w.fill(x, tb.base, z, x, tb.top, z, walls)
                for y in range(tb.top - box.crown_high + 1, tb.top + 1) if box.crown else ():   # the walls' band at the top
                    w.put(x, y, z, box.crown)
    for name, cells, axis in _walls(tb, [], None) if windows else ():
        if name in (('right' if tower.right else 'left'), ('back' if tower.back else 'front')):   # its outer walls
            _spread(w, windows, 1, name, cells, axis, tb.base + (tb.height - windows.of(1, 'tall')) // 2,
                    lambda pane, rows: False, windows.count(1, name, False))
    if tower.spire:
        check_spire(tb, None, lambda _, msg: _err(src, n, msg), what='turret')
    if roof:
        r = Roof('spire' if tower.spire else 'hip', roof.block, pitch='steep' if roof.pitch == 'steep' else 'normal')
        (_spire_on if tower.spire else _roof_on)(w, tb, r)
        tower.roof_y = r.ridge_y

