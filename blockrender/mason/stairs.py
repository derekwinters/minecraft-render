"""The word `stairs:` (or `staircase:`), and the ladder it replaces.

With more than one storey, a ladder against the back wall, in the inside
back-left corner, climbs through a hole in each floor above (`ladder:
back right` in the other back corner; `ladder: front left` against the left
wall in the inside front-left corner). `stairs: oak`
puts a straight flight of oak stairs there instead: one stair per block of
storey height, then one block of floor to step off onto, along the inside
of the back wall when it is long enough, else along the left wall.
`turning` bends the flight round an inside corner, with a one-block
landing in the corner, so a tall storey fits on short walls. `winding`
goes round and round just inside the walls through every floor, a stair
where the way runs straight and a landing where it turns; `winding round
a newel` round a column in the middle of the room. `curved` is one flight
a storey round the inside of the wall from beside the front door, a stair
on every cell (a round plan's way up); `with barrels under it, 2 high`
fills under its treads, `railed with spruce fence` rails the opening over
it on the floor above. A flight is
never in front of a door, a hearth or the cellar's ladder; `over the
door` lets a straight flight pass over the block just inside a door or in
front of a hearth once a stair is 3 rows or more over the floor;
`climbing to the left` runs it along the back wall from the right, its top
at the left wall; `switching back` runs the first storey's flight along
the back wall climbing to the right (`2 from the left`: its first stair
that far in from the left wall), and each next one a row in front of the
last, climbing the other way from beside its top stair (`from storey 3`:
the first from that storey, a stair tower the way up below it); and `over the stairs down` lets it stand over the
cellar's flight down, a scissor stair sharing one strip. The floor above
is open over it. `outside at the sides` puts the stairs outside instead:
on each terrace of storeys set back, against the sides of the tier
standing on it, climbing to the terrace above toward the front, solid
under, onto a landing through a gap in the parapet, a door out of the
tier under the landing; the ladder stays the way up inside.
"""
import math
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .plan import inside as room_of, ladder_spot
from .walls import inner
from .reading import FACING, MasonError, _block, _err, _flag, _no_stray_not, _phrases, _spot, _stair_block

LADDER_BLOCK = 'ladder'       # the way up between storeys, when there are no stairs
TURNING = ('turning', 'l-shaped', 'with a landing')   # the mark, and its other names
WINDING = ('winding', 'wound', 'winding round the walls', 'round the walls')   # the mark, and its other names
TO_ROOF = ('up to the roof', 'to the roof', 'onto the roof', 'up onto the roof')   # winding on up through the deck
LEFTWARD = ('climbing to the left', 'climbing toward the left', 'rising to the left')   # a straight flight's way
OVER_DOWN = ('over the stairs down', 'over the cellar stairs')   # a flight over the cellar's flight down: a scissor stair
TOP_IN_FLOOR = ('top step in the floor', 'top stair in the floor', 'its top step in the floor')   # one stair more: the top one in the floor's row
OVER_DOOR = ('over the door', 'over the doors', 'over a door')   # a straight flight passing over a door once high enough
SWITCHBACK = ('switching back', 'switchback', 'doubling back', 'a switchback')   # each storey's flight the other way, a row in front
CURVED = ('curved', 'curving', 'a curved flight', 'curving round the wall')   # one flight round the wall, a stair on every cell
NEWEL = ('round a newel', 'around a newel', 'with a newel', 'on a newel', 'spiral', 'newel')   # winding round a column
CORNERS = ('back left', 'back right', 'front left', 'front right')   # the order a turning flight tries them
OUTSIDE = (r'(?:up )?(?:the )?outside(?: stairs?)?(?:,? (?:at|on|against|up) (?:the |each |both )?'
           r'(sides?|ends?|left|right)(?: sides?| ends?| walls?)?)?|outside stairs?')   # 'outside at the sides'


@dataclass
class Stairs:
    """A flight up to each floor above, in place of the ladder: straight
    along one inside wall, or turning at a landing in an inside corner."""
    block: str | None     # a stairs block; None until the theme gives it
    turning: bool = False # round an inside corner, with a landing there
    winding: bool = False # round and round inside the walls, a landing at each turn, through every floor
    newel: bool = False   # winding round a column in the middle of the room, not the walls
    to_roof: bool = False # winding on up through the floor under the roof, onto a flat roof's deck
    newel_at: tuple = ()  # (x, z) of the newel, set when built
    outside: tuple = ()   # the tiers' sides a flight climbs outside, against ('left', 'right'); () inside
    over_door: bool = False   # may pass over a door's or hearth's clear block 3 rows up
    leftward: bool = False    # a straight flight along the back wall climbing toward the left
    over_down: bool = False   # may stand over the cellar's stairs down (a scissor stair)
    top_in_floor: bool = False   # one stair more, the top one in the floor's row ('top step in the floor')
    stringers: str = ''   # 'on stringers of spruce planks': the block filling under each stair, over solid floor
    stringers_high: int = 0   # 'with barrels under it, 2 high': the fill under each stair at most this many rows; 0 up to it
    switchback: bool = False   # a straight flight a storey, each a row in front of the last, climbing the other way
    start: int = 0        # a switching-back flight's first stair this far in from the left wall
    first: int = 1        # the storey (from 1) its first flight climbs from; below it no way up (a stair tower's)
    curved: bool = False  # one flight a storey round the inside of the wall from beside the front door, a stair on every cell
    railing: str = ''     # 'railed with spruce fence': a fence on the floor above round the opening over the flight
    way: str = ''         # where it runs, set when built: 'along the back wall', 'turning in the back left corner'
    cells: list = field(default_factory=list)   # (x, y, z) of each stair (and landing), set when built
    opened: list = field(default_factory=list)  # (x, y, z) of each floor block taken out over them, set when built

    along = property(lambda self: self.way.split()[2] if self.way.startswith('along') else '')   # 'back', 'left'


LADDER = 'ladder: back right'


@dataclass
class Ladder:
    """A `ladder:` line: where the ladder climbs, and how far."""
    right: bool = False           # the inside back-right corner, not back-left
    front: bool = False           # the inside front-left corner, against the left wall
    to_roof: bool = False         # on up through the floor under a flat roof, onto its deck
    side: bool = False            # in its back corner, hung on the side wall there, not the back wall
    outside: object = None        # flights.OutsideLadder: up the top storey's outside face, not inside


def read_ladder(src, n, value):
    """'back right, to the roof' -> Ladder: in the inside back-right corner
    ('back left', where it climbs when not said), and on up onto a flat
    roof's deck."""
    got = Ladder()
    if m := re.fullmatch(r'\s*outside,? (?:on |up )?(?:the )?(left|right|back)(?: face| wall)?,? (\d+) from (?:the )?'
                         r'(front|left)(?: corner)?\s*', value):
        from .flights import OutsideLadder
        if (m[1] == 'back') != (m[3] == 'left'):
            _err(src, n, f"a ladder on the {m[1]} face is counted from its {'left' if m[1] == 'back' else 'front'} "
                         f"corner, like 'ladder: outside, right, 4 from the front'")
        got.outside = OutsideLadder(m[1], int(m[2]))
        return got
    for p in _phrases(value):
        v = re.sub(r'^(?:in )?(?:the )?(?:inside )?', '', p).removesuffix(' corner')
        if v in ('front left', 'left front'):
            got.front = True
        elif v in ('back right', 'right back', 'right'):
            got.right = True
        elif v in ('back left', 'left back', 'left'):
            got.right = False
        elif v in ('to the roof', 'up to the roof', 'onto the roof', 'to the deck', 'onto the deck'):
            got.to_roof = True
        elif v in ('on the side wall', 'against the side wall', 'on the left wall', 'against the left wall',
                   'on the right wall', 'against the right wall'):
            got.side = True
        else:
            _err(src, n, f"'{p}': the ladder climbs against the back wall, in its 'back left' corner (when not "
                         f"said) or its 'back right', or against the left wall in the 'front left'; 'on the side wall' hangs it in its back corner on the side wall; 'to the roof' takes it on up onto a flat roof's deck, like "
                         f"'{LADDER}, to the roof'")
    return got


def read_stairs(src, n, value):
    """'oak' (or 'oak stairs', 'stone bricks'; nothing: the theme's), and
    'turning' -> Stairs."""
    turning, value = _flag(src, n, value, TURNING)
    winding, value = _flag(src, n, value, WINDING)
    newel, value = _flag(src, n, value, NEWEL)
    to_roof, value = _flag(src, n, value, TO_ROOF)
    over_door, value = _flag(src, n, value, OVER_DOOR)
    leftward, value = _flag(src, n, value, LEFTWARD)
    over_down, value = _flag(src, n, value, OVER_DOWN)
    top_in_floor, value = _flag(src, n, value, TOP_IN_FLOOR)
    curved, value = _flag(src, n, value, CURVED)
    switchback, value = _flag(src, n, value, SWITCHBACK)
    stringers, high, railing, rest, start, first = '', 0, '', [], 0, 1
    for p in _phrases(value):                           # 'on stringers of spruce planks', 'with barrels under it'
        if m := re.fullmatch(r'(?:starting )?(\d+) (?:in )?from the left(?: wall)?', p):
            start = int(m[1])
        elif m := re.fullmatch(r'(?:only )?from storey (\d+)(?: up)?', p):
            first = int(m[1])
        elif m := re.fullmatch(r'(?:on |with )?stringers of (.+)|(?:on |with )?(.+?) stringers'
                             r'|(?:with )?(.+?) under (?:it|them|the stairs|each stair)', p):
            stringers = _block(src, n, m[1] or m[2] or m[3])
        elif m := re.fullmatch(r'(\d+) (?:high|rows? high|tall)', p):
            high = int(m[1])
        elif m := re.fullmatch(r'(?:railed with|(?:with )?(?:a )?railing of) (.+)|(?:with )?(?:a )?(.+?) railing', p):
            railing = _block(src, n, m[1] or m[2])
        else:
            rest.append(p)
    value = ', '.join(rest)
    if high and not stringers:
        _err(src, n, f"'{high} high' is how high the fill under the stairs goes: say the block too, like "
                     f"'stairs: spruce, with barrels under it, {high} high'")
    outside, rest = (), []
    for p in _phrases(value):                           # 'outside at the sides', 'outside on the left'
        m = re.fullmatch(OUTSIDE, p)
        if m and outside:
            _err(src, n, "say where the outside stairs go once, like 'stairs: stone bricks, outside at the sides'")
        if m:
            side = (m[1] or 'sides').removesuffix('s')
            outside = ('left', 'right') if side in ('side', 'end') else (side,)
        elif outside and re.fullmatch(r'(?:and )?(?:on |at )?(?:the )?(left|right)(?: sides?)?', p):
            outside = tuple(sorted(set(outside) | {re.fullmatch(r'(?:and )?(?:on |at )?(?:the )?(left|right).*', p)[1]}))
        else:
            rest.append(p)
    value = ', '.join(rest)
    if outside and (turning or winding or to_roof):
        _err(src, n, "outside stairs climb straight up a tier's side: leave out 'turning', 'winding' and 'to the roof'")
    _no_stray_not(src, n, value, ['turning', 'winding', 'round a newel', 'to the roof', 'over the door'])
    if (leftward or over_down) and (turning or winding or outside):
        _err(src, n, "'climbing to the left' and 'over the stairs down' are for a straight flight inside")
    if (top_in_floor or stringers or railing) and (turning or winding or outside):
        _err(src, n, "'top step in the floor', stringers and a railing are for a straight or curved flight inside")
    if (switchback or start) and (turning or winding or outside or curved or leftward or over_down):
        _err(src, n, "'switching back' is a straight flight along the back wall, the next a row in front of it "
                     "climbing the other way: leave out the other ways")
    if first > 1 and not switchback:
        _err(src, n, "'from storey 3' starts a switching-back flight on that storey (a stair tower is the way up "
                     "below it): add 'switching back'")
    if start and not switchback:
        _err(src, n, "'1 from the left' starts a switching-back flight in from the left wall: add 'switching back'")
    if curved and (turning or winding or newel or outside or leftward or over_down or over_door):
        _err(src, n, "a curved flight goes round the wall from beside the front door: leave out 'turning', "
                     "'winding', 'climbing to the left', 'over the stairs down', 'over the door' and 'outside'")
    if over_door and (turning or winding or outside):
        _err(src, n, "'over the door' is for a straight flight inside, like 'stairs: spruce, over the door'")
    winding = winding or newel                          # 'spiral' alone: winding round a newel
    if to_roof and not winding:
        _err(src, n, "only winding stairs go on up to the roof so far, like 'stairs: winding, oak, to the roof'")
    if turning and winding:
        _err(src, n, "winding stairs turn at every corner already: keep 'winding' or 'turning'")
    for p in _phrases(value):
        if _spot(re.sub(r'^(in|at|along|up) ', '', p)) or re.match(r'(in|at|along|up) the ', p):
            _err(src, n, f"Mason picks where the stairs go, keeping them clear of the doors: leave out '{p}'")
        if re.fullmatch(r'(round|circular|helical)( stairs| staircase)?', p):
            _err(src, n, f"stairs that go round and round are 'winding', like 'stairs: winding, stone bricks'; "
                         f"one flight round the wall is 'curved'")
    return Stairs(value and _stair_block(src, n, value) or None, bool(turning), bool(winding), bool(newel),
                  bool(to_roof), outside=outside, over_door=bool(over_door), leftward=bool(leftward),
                  over_down=bool(over_down), top_in_floor=bool(top_in_floor), stringers=stringers,
                  stringers_high=high, curved=bool(curved), railing=railing, switchback=bool(switchback),
                  start=start, first=first)


def check_stairs(box, stairs, fail, roof=None):
    """Stairs need a storey to go up to; stairs up to the roof, a deck to
    step out on."""
    if stairs and box.storeys < 2:
        fail('stairs', "stairs go up to a second storey: add 'storeys: 2'")
    if stairs and stairs.outside:
        if not box.setback or box.storeys < 2 * box.setback_every + 1:
            fail('stairs', "outside stairs climb from a terrace to the terrace above it: they need storeys set back "
                           "with a terrace over a tier, like 'storeys: 3, set back 4 then 3 at the sides, 1 at the front'")
        for i, side, why in outside_fits(box, stairs):
            if why:
                fail('stairs', f"the outside stairs on the {side} of tier {i // box.setback_every + 1} {why}")
    if stairs and stairs.to_roof and not (roof and roof.style == 'flat' and box.lid):
        fail('stairs', "stairs up to the roof come out on a flat roof's deck, through the floor under it: "
                       "give the house 'roof: flat' and 'floor: <block>, <block> under the roof'")


def build_way_up(src, n, w, box, stairs, inside, roof_room=False, avoid=()):
    """The way up between storeys: a ladder against the back wall, in the
    inside back-left corner, through a hole in each floor above (storeys
    set back: the upper storey's corner, a pier of wall behind the ladder
    where the wall isn't there below); or, with
    `stairs`, a flight (see _flight), the floor above open over every
    stair but the lowest. With a floor under the roof and room over it
    (`roof_room`), the ladder climbs through that floor too. Returns the
    ladder's blocks. `avoid`: towers standing in the room's corners (see
    ladder_spot)."""
    if stairs and stairs.winding:
        _winding(src, n, w, box, stairs, inside)
        return []
    if stairs and stairs.curved:
        _curved(src, n, w, box, stairs, inside)
        return []
    if stairs and stairs.switchback and stairs.first >= box.storeys:
        _err(src, n, f"'from storey {stairs.first}': the flights climb from that storey to the one above, and the "
                     f"house has {box.storeys}: say a lower storey")
    run, cells = _flight(src, n, box, stairs, inside) if stairs and not stairs.switchback else None, []
    end = None
    landing = {s: b for b, s in STAIRS_FOR.items()}.get(stairs.block, stairs.block) if stairs else ''
    for i in range(1, box.storeys):
        y, below = box.storey_base(i) - 1, box.storey_base(i - 1)
        if not stairs:                              # set back: in the upper tier's corner, on a pier below it
            b = box.storey_box(i) if box.setback else box
            b = inner(b, box.wall_thick - 1)            # on the walls' inside face
            (lx, lz), (cx, cz), side = _ladder_at(b, avoid, box)   # the wall it hangs on, the ladder
            for yy in range(below, y + 1):
                if not w.get(lx, yy, lz):
                    w.put(lx, yy, lz, box.walls_of(i - 1))
                w.put(cx, yy, cz, LADDER_BLOCK, wall=side)
                cells.append((cx, yy, cz))
            continue
        if stairs.switchback and i < stairs.first:   # a stair tower is the way up below it
            continue
        if stairs.switchback:                       # along the back wall, then a row in front the other way
            run, end = _switchback(src, n, box, stairs, i - stairs.first + 1, end, i)
            top = box.storey_box(i) if box.setback else box     # a set-back tier: its top step inside it
            if not all(top.x0 < x < top.x1 for x, _, _ in run):
                _err(src, n, f"the switching-back stairs to storey {i + 1} climb outside its walls, "
                             f"x {top.x0 + 1} to {top.x1 - 1}: start them further in")
            stairs.way = 'switching back along the back wall'
        for k, (x, z, way) in enumerate(run[:_rise(box, stairs, i)]):   # the last cell is the floor above
            if way:
                w.put(x, below + k, z, stairs.block, facing=FACING[way])
            else:                                   # the landing: a full block
                w.put(x, below + k, z, landing)
            stairs.cells.append((x, below + k, z))
            for yy in range(y - box.thick + 1, y + 1):   # the floor open over it, a storey's height up
                if 0 < yy - (below + k) < (min(box.height, HEADROOM + 1) if stairs.top_in_floor else box.height):
                    w.remove(x, yy, z)
                    stairs.opened.append((x, yy, z))
    if box.lid and not stairs and (roof_room or box.ladder_up):   # up through the floor under the roof, too
        b, y = inner(box.storey_box(box.storeys - 1), box.wall_thick - 1), box.top
        _, (cx, cz), side = _ladder_at(b, avoid, box)
        for yy in range(box.storey_base(box.storeys - 1), y + 1):
            w.put(cx, yy, cz, LADDER_BLOCK, wall=side)
            cells.append((cx, yy, cz))
    return cells


def _switchback(src, n, box, stairs, i, end, storey):
    """Storey i's flight of a switching-back stair -> (its cells (x, z,
    way), its top stair's x): the first along the back wall from `start`
    in from the left, climbing to the right; each next a row in front of
    the last, climbing the other way, its first stair beside the last's
    top one."""
    h, xi, z = _rise(box, stairs, storey), (box.x0 + 1, box.x1 - 1), box.z1 - 1 - (i - 1)
    right = i % 2 == 1
    x0 = xi[0] + stairs.start if end is None else end + (1 if right else -1)
    cells = [(x0 + (k if right else -k), z, (1, 0) if right else (-1, 0)) for k in range(h)]
    if z <= box.z0 or not all(xi[0] <= x <= xi[1] for x, _, _ in cells):
        _err(src, n, f"the switching-back stairs don't fit: {h} stairs a storey need {h} blocks along the back "
                     f"wall from {stairs.start} in, the inside {xi[1] - xi[0] + 1} long")
    return cells, cells[-1][0]


def _ladder_at(b, avoid, box):
    """((x, z) of the wall the ladder hangs on, (x, z) of the ladder, the
    side its wall is on): against the back wall (ladder_spot), or in the
    inside front-left corner against the left wall (`ladder: front left`);
    `on the side wall`: in its back corner, on the side wall there."""
    if box.ladder_front:
        return (b.x0, b.z0 + 1), (b.x0 + 1, b.z0 + 1), '-x'
    lx, lz = ladder_spot(b, avoid, box.ladder_right)
    if box.ladder_side and lx in (b.x0 + 1, b.x1 - 1):  # in the corner: on the side wall beside it
        k = 1 if box.ladder_right else -1
        return (lx + k, lz - 1), (lx, lz - 1), '+x' if k > 0 else '-x'
    return (lx, lz), (lx, lz - 1), '+z'


def _rise(box, stairs=None, storey=None):
    """Stairs in a flight: one per block from a floor to the top row of the
    floor above, less the one stepped off onto (with `top step in the
    floor`, that one too); given the storey it climbs to, that storey's
    rise (storeys of other heights)."""
    up = box.storey_base(storey) - box.storey_base(storey - 1) if storey else box.height + box.thick
    return up - 1 + bool(stairs and stairs.top_in_floor)


def _runs(box, stairs):
    """Every place a flight could go, in the order Mason tries them ->
    [(where, [(x, z, the way it climbs, or None for the landing)])], bottom
    first. A cell outside the room makes a run that doesn't fit: []."""
    h, xi, zi = _rise(box, stairs), (box.x0 + 1, box.x1 - 1), (box.z0 + 1, box.z1 - 1)

    def run(start, moves, landing=None):            # a cell, then one per move: the last is the floor above
        out = [start]
        for dx, dz in moves:
            out.append((out[-1][0] + dx, out[-1][1] + dz))
        if not all(xi[0] <= x <= xi[1] and zi[0] <= z <= zi[1] for x, z in out):
            return []
        return [(x, z, None if k in (landing, h) else moves[min(k, len(moves) - 1)]) for k, (x, z) in enumerate(out)]
    if not stairs.turning and stairs.leftward:      # from the right, its top at the left wall
        return [('along the back wall', run((xi[0] + h, zi[1]), [(-1, 0)] * h))] + (
            [('along the back wall', run((xi[0] + h - 1, zi[1]), [(-1, 0)] * (h - 1)))] if stairs.top_in_floor else [])
    if not stairs.turning:                          # with its top step in the floor, it may end at the wall
        return [('along the back wall', run((xi[0], zi[1]), [(1, 0)] * h)),
                ('along the left wall', run((xi[0], zi[0]), [(0, 1)] * h))] + (
            [('along the back wall', run((xi[1] - h + 1, zi[1]), [(1, 0)] * (h - 1))),
             ('along the left wall', run((xi[0], zi[1] - h + 1), [(0, 1)] * (h - 1)))] if stairs.top_in_floor else [])
    up = h // 2                                     # stairs up to the landing; the rest after it
    out = []
    for corner in CORNERS:
        for first in ('side', 'end'):                # up the side wall first, or along the back or front
            tx, tz = (1 if 'right' in corner else -1), (1 if 'back' in corner else -1)
            cx, cz = xi[tx > 0], zi[tz > 0]
            a, b = ((0, tz), (-tx, 0)) if first == 'side' else ((tx, 0), (0, -tz))   # towards the corner, then away
            out.append((f'turning in the {corner} corner',
                        run((cx - a[0] * up, cz - a[1] * up), [a] * up + [b] * (h - up), up)))
    return out


def _flight(src, n, box, stairs, inside):
    """Where the flight goes: the first of _runs that fits in the room and
    keeps clear of the block just inside each door, a hearth and the cellar's
    ladder (`inside`: [(what, (x, z))]). Returns its cells (x, z, way),
    bottom first."""
    runs = [(where, cells) for where, cells in _runs(box, stairs) if cells]

    def blocks(cells, what, cell):                  # the top cell is the floor above: clear of the cellar
        if stairs.over_door and ('door' in what or what == 'hearth'):   # 3 rows up it passes over the clear block
            cells = cells[:HEADROOM]
        if stairs.over_down and what == 'stairs down':  # a scissor stair: over the flight down
            return False
        return cell in [(x, z) for x, z, _ in (cells[:-1] if what == 'cellar ladder' else cells)]
    for where, cells in runs:
        if not any(blocks(cells, what, cell) for what, cell in inside):
            stairs.way = where
            return cells
    h, up = _rise(box, stairs), _rise(box, stairs) // 2
    storey = f'a storey {box.height} tall' + (f' on floors {box.thick} thick' if box.thick > 1 else '')
    turn = '' if stairs.turning or not _flight_fits(box, inside) else \
        "; add 'turning' to bend them round a corner, like 'stairs: oak, turning'"
    for what, cell in inside:
        if any(blocks(cells, what, cell) for _, cells in runs):
            _err(src, n, f'the stairs would block the {what} in every corner they fit' if stairs.turning else
                 f'the stairs would block the {what}, and no other inside wall is long enough for them: '
                 f'{storey} needs {h + 1} blocks along one' + turn)
    if stairs.turning:
        _err(src, n, f'there is no room for turning stairs: {storey} needs {up + 1} blocks along one '
                     f'inside wall and {h - up + 1} along the next, the corner in both')
    _err(src, n, f'there is no room for stairs: {storey} needs {h + 1} blocks '
                 f'along an inside wall, and the longest is {max(box.width, box.depth) - 2}' + turn)


def _flight_fits(box, inside):
    """Whether a turning flight would go where a straight one won't."""
    try:
        _flight('', 0, box, Stairs('oak_stairs', True), inside)
    except MasonError:
        return False
    return True


HEADROOM = 3              # clear rows over a winding stair, under the stair a lap above it


def _curved(src, n, w, box, stairs, inside):
    """A curved flight: one a storey, on the cells just inside the wall
    (round_the), from the block beside the front door going round to the
    right, a stair on every cell facing the next, one row up each, to the
    floor above (`top step in the floor`: its top stair in the floor's
    row); the floor above open over it where a stair has fewer than 4 rows
    clear. It keeps clear of the block inside each door, a hearth and the
    cellar's way down."""
    keep = {cell: what for what, cell in inside}
    h, at = _rise(box, stairs), None
    for i in range(1, box.storeys):
        below, y = box.storey_base(i - 1), box.storey_base(i) - 1
        way = round_the(box.storey_box(i - 1))
        if len(way) < h + 1:
            _err(src, n, f"there is no room for a curved flight: it needs {h + 1} blocks round the inside of the "
                         f"wall, and there are {len(way)}")
        k = _start(way, {c: v for c, v in keep.items() if v == 'front door'}, at)
        run = [way[(k + j) % len(way)] for j in range(h + 1)]
        for x, z in run[:h]:
            if (x, z) in keep and 'upstairs' not in keep[(x, z)]:
                _err(src, n, f"the curved stairs would block the {keep[(x, z)]}: move it or the front door")
        for j, (x, z) in enumerate(run[:h]):
            nx, nz = run[j + 1]
            w.put(x, below + j, z, stairs.block, facing=FACING[(nx - x, nz - z)])
            stairs.cells.append((x, below + j, z))
            for yy in range(y - box.thick + 1, y + 1):  # the floor open over it
                if 0 < yy - (below + j) < min(box.height, HEADROOM + 1) and w.get(x, yy, z) is not None:
                    w.remove(x, yy, z)
                    stairs.opened.append((x, yy, z))
        at = run[h]
    stairs.way = 'curving round the wall'


def build_stair_railing(w, box, stairs):
    """`railed with spruce fence`: on the floor above, a fence on each
    block of floor beside the opening over the flight (not on a stair in
    the floor's row, the way off, nor where something stands)."""
    tops = {(x, z): y for x, y, z in stairs.opened if not any(y + 1 == y2 and (x, z) == (x2, z2) for x2, y2, z2 in stairs.opened)}
    steps = set(stairs.cells)
    for (x, z), y in tops.items():
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cx, cz = x + dx, z + dz
            if (cx, cz) in tops or (cx, y, cz) in steps:   # the top stair, in the floor's row: the way off
                continue
            under = w.get(cx, y, cz)
            if under is not None and under.name != box.walls and w.get(cx, y + 1, cz) is None:
                w.put(cx, y + 1, cz, stairs.railing)


def _winding(src, n, w, box, stairs, inside):
    """Winding stairs: round and round the room, on the cells just inside
    its walls (stepping on the slants of a plan), front, right, back,
    left, from the block beside the front door, a stair up wherever the
    way runs straight and a landing (a full block) wherever it turns, so a
    round plan's slants and a square's corners are flat; up through every
    floor, open over the way the height of a storey, to the top storey's
    floor ('to the roof': on up through the floor under the roof, onto
    the deck). A storey set back: the way goes on round its smaller room
    from the nearest block. It needs a lap of 4 stairs at least, so there are 3
    clear rows under the lap above, and the block inside each door clear
    of a stair under head height."""
    landing = {s: b for b, s in STAIRS_FOR.items()}.get(stairs.block, stairs.block)
    keep = {cell: what for what, cell in inside}
    levels = [(k, box.storey_base(k)) for k in range(1, box.storeys)]   # (the storey round whose room, the floor)
    if stairs.to_roof:                                  # and the deck, over the floor under the roof
        levels.append((box.storeys - 1, box.top + 1))
    top, t, at = levels[-1][1], box.base, None          # t: the walking level the way has reached
    for i, level in levels:
        way = round_newel(box.storey_box(i)) if stairs.newel else round_the(box.storey_box(i))
        if len(way) < 4:
            _err(src, n, "there is no room for stairs round a newel: the room needs a middle block, an odd width, "
                         "and a block all round it" if stairs.newel else
                         "there is no room for winding stairs: the room needs a way round it inside its walls")
        lap = sum(1 for k in range(len(way)) if _straight(way, k))
        if lap < HEADROOM + 1:
            _err(src, n, f"there is no room for winding stairs: a lap round this room is {lap} stairs, and "
                         f"a stair needs {HEADROOM} clear rows under the lap above it: make the box bigger")
        k = _start(way, keep, at)
        while t < level - 1:                            # up to a stair under the floor's top row
            x, z = way[k]
            nxt = way[(k + 1) % len(way)]
            if _straight(way, k):
                w.put(x, t, z, stairs.block, facing=FACING[(nxt[0] - x, nxt[1] - z)])
                y, t = t, t + 1
            else:
                y = t - 1
                if y >= box.base:                       # (on the ground floor: the floor itself)
                    w.put(x, y, z, landing)
            stairs.cells.append((x, y, z))
            f = _floor_under(box, y)                    # under head height in front of a door of this storey
            if (x, z) in keep and y < f + 2 and ('upstairs' in keep[(x, z)]) == (f > box.base):
                _err(src, n, f"the winding stairs would pass in front of the {keep[(x, z)]} under head height: "
                             f"make the storeys taller or the box bigger")
            for yy in range(y + 1, y + 1 + box.height):  # open over it: no floor in the way
                got = w.get(x, yy, z)
                if got and got.name in (box.upper_floor, box.walls, box.lid) and \
                        (_in_floor(box, yy) or stairs.to_roof and yy == box.top):
                    w.remove(x, yy, z)
                    stairs.opened.append((x, yy, z))
            at, k = (x, z), (k + 1) % len(way)
        at, t = way[k], level                           # the next block is the floor: stepped off onto
    stairs.way = 'winding round the walls'
    if stairs.newel:                                    # the column in the middle, up to the top floor
        b = box.storey_box(box.storeys - 1)
        cx, cz = b.x0 + b.width // 2, b.z0 + b.depth // 2
        w.fill(cx, box.base, cz, cx, top - 1, cz, landing)
        stairs.way, stairs.newel_at = 'winding round a newel', (cx, cz)


def deck_hole(box, stairs):
    """The blocks of the roof's deck taken out over stairs up to the roof."""
    return [c for c in stairs.opened if c[1] >= box.top] if stairs and stairs.to_roof else []


def _floor_under(box, y):
    """The walking level of the storey a row y is in."""
    return max([box.storey_base(i) for i in range(box.storeys) if box.storey_base(i) <= y] or [box.base])


def _in_floor(box, y):
    """Whether row y is a floor between storeys (or the floor under the roof)."""
    return any(box.storey_base(i) - box.thick <= y < box.storey_base(i) for i in range(1, box.storeys))


def round_the(b):
    """The way round box b's room, just inside its walls -> [(x, z)] in
    order, front, right, back, left, each a side away from the last: every
    cell inside with a block of wall beside it or at its corner."""
    room = room_of(b)
    edge = {(x, z) for x, z in room if any((x + dx, z + dz) not in room
                                          for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
    cx, cz = b.x0 + b.width / 2, b.z0 + b.depth / 2
    way = sorted(edge, key=lambda c: (math.atan2(c[1] + 0.5 - cz, c[0] + 0.5 - cx), c))
    for a, c in zip(way, way[1:] + way[:1]):
        if abs(a[0] - c[0]) + abs(a[1] - c[1]) != 1:
            return []
    return way


def round_newel(b):
    """The way round a newel in the middle of box b's room -> the 8 cells
    round its middle block, in order front, right, back, left; [] when the
    box has no middle block or no room round it."""
    if b.width % 2 == 0 or b.depth % 2 == 0:
        return []
    cx, cz = b.x0 + b.width // 2, b.z0 + b.depth // 2
    ring = [(cx - 1, cz - 1), (cx, cz - 1), (cx + 1, cz - 1), (cx + 1, cz), (cx + 1, cz + 1), (cx, cz + 1),
            (cx - 1, cz + 1), (cx - 1, cz)]
    return ring if set(ring) <= room_of(b) else []


def _straight(way, k):
    """Whether the way runs straight through its k-th cell (a stair), not
    turning (a landing)."""
    a, b, c = way[k - 1], way[k], way[(k + 1) % len(way)]
    return (b[0] - a[0], b[1] - a[1]) == (c[0] - b[0], c[1] - b[1])


def _start(way, keep, at):
    """Where the way starts: the cell after the one nearest `at` (where it
    left off below), or the one after the block inside the front door, or
    the first."""
    if at is not None:
        near = min(range(len(way)), key=lambda k: (abs(way[k][0] - at[0]) + abs(way[k][1] - at[1]), k))
        return near if way[near] != at else (near + 1) % len(way)
    door = [c for c, what in keep.items() if what == 'front door']
    if not door:
        return 0
    near = min(range(len(way)), key=lambda k: (abs(way[k][0] - door[0][0]) + abs(way[k][1] - door[0][1]), k))
    return (near + 1) % len(way)                        # beside the door, going round to the right


# ------------------------------------------------------------------ outside stairs
def outside_tiers(box):
    """The storeys starting a tier that stands on a terrace and has a terrace
    of its own over it: an outside stair climbs its sides."""
    e = box.setback_every
    return [i for i in range(e, box.storeys, e) if i + e < box.storeys]


def outside_flight(box, i, side):
    """Tier i's outside stair on `side` -> (x, landing z, the terrace's
    walking level, rise): against the tier's side wall on the terrace,
    a stair per block of rise from the back toward the front, a landing
    at the front a block in from the tier's front wall."""
    lo, up = box.storey_box(i - 1), box.storey_box(i)
    x = up.x0 - 1 if side == 'left' else up.x1 + 1
    rise = box.storey_base(i + box.setback_every) - box.storey_base(i)
    return x, up.z0 + 1, box.storey_base(i), rise


def outside_fits(box, stairs):
    """(storey, side, what is wrong or '') for each outside flight."""
    out = []
    for i in outside_tiers(box):
        lo = box.storey_box(i - 1)
        for side in stairs.outside:
            x, zl, _, rise = outside_flight(box, i, side)
            why = ''
            if not lo.x0 < x < lo.x1:
                why = "has no terrace to stand on: set that side back 2 or more"
            elif zl + rise > lo.z1 - 1:
                why = (f"needs {rise + 1} blocks from the tier's front to the terrace's back wall: set the front "
                       f"back less, or make the box deeper")
            out.append((i, side, why))
    return out


def build_outside(w, box, stairs, door_block):
    """Each outside stair: a stair of the line's block per block of rise,
    from the terrace's back toward the front, each solid under with the
    tier's walls' block; a landing at the top as thick as the floor, level
    with the terrace above; the parapet beside it open; and a door out of
    the tier under the landing. Fills stairs.cells."""
    landing = {s: b for b, s in STAIRS_FOR.items()}.get(stairs.block, stairs.block)
    stairs.way = 'outside, against the ' + ' and '.join(stairs.outside) + (' sides' if len(stairs.outside) > 1 else ' side')
    for i in outside_tiers(box):
        up = box.storey_box(i)
        for side in stairs.outside:
            x, zl, y0, rise = outside_flight(box, i, side)
            for k in range(rise):
                z = zl + rise - k
                for yy in range(y0, y0 + k):
                    w.put(x, yy, z, box.walls_of(i))
                w.put(x, y0 + k, z, stairs.block, facing='-z')
                stairs.cells.append((x, y0 + k, z))
            top = y0 + rise - 1                         # the landing's top: the terrace above's floor
            for yy in range(top - box.thick + 1, top + 1):
                w.put(x, yy, zl, (box.terrace_floor or landing) if yy == top else box.walls_of(i))   # paved as the terraces
            stairs.cells.append((x, top, zl))
            wx = up.x0 if side == 'left' else up.x1     # the parapet over the tier's wall, open beside it
            for yy in (top + 1, top + 2):
                w.remove(wx, yy, zl)
            if up.z0 > box.storey_box(i - 1).z0:        # a door out under the landing, onto the terrace
                w.door(wx, y0, zl, door_block, facing='-x' if side == 'left' else '+x')


def build_stringers(w, box, stairs):
    """`on stringers of spruce planks`: under each stair of a straight
    flight, the block from the floor up to the stair, where nothing stands
    and the floor under it is solid; last, after the furniture."""
    for x, y, z in stairs.cells:
        if y >= box.storey_base(1) or w.get(x, box.base - 1, z) is None:   # the ground storey's flight
            continue
        for yy in range(box.base, min(y, box.base + stairs.stringers_high) if stairs.stringers_high else y):
            if w.get(x, yy, z) is None:
                w.put(x, yy, z, stairs.stringers)
