"""The word `chimney:`: a stack, outside the box or inside it.

`chimney: back right, bricks` stands a column of bricks beside the right
wall at the back corner; `chimney: left` stands it against the middle of
the left wall. It runs from the ground to 2 blocks above the top of the
roof. `with a hearth` (for a chimney in the middle of a wall) puts a
fire in the wall at floor level, the chimney behind it. An outside
chimney can't go inside the wing, in a wall's middle where a door is, or
off the site. `3 wide` makes a chimney in a wall's middle a stack that many
blocks along the wall (`chimney: left, stone bricks, 3 wide, with a
hearth`), centred as a door pair is; its hearth is in front of the middle
block, and no window opens behind the stack. `1 back of the middle` moves
a chimney in a wall's middle along it, as a door's move does. `capped`
puts a slab of the chimney's block on top of every column (`capped with
deepslate bricks`, a slab of that), and `1 above the ridge` stops the
stack a block above the roof's top instead of 2. `campfire on top` stands a lit
campfire on the stack (on the wall carried up behind a breast), in a ring
of open dark oak trapdoors (`campfire on top in spruce trapdoors`), in
place of the cap's slabs there, the stack's top row then of the cap's block;
`campfire between the slabs` sets it on the middle column of a capped stack
instead, between the slabs. `hearth of deepslate bricks` dresses a hearth in
a wall: its mouth 2 tall, a jamb of that block each side and a lintel over
it, a hearthstone 3 wide in the floor in front; `with a mantel` sets the
chimney's stairs upside down over it inside. `cobblestone at the foot`
makes the stack's foot of that block, from the ground's row up through the
walls' foot. `3 deep above the roof` (with a hearth) carries the stack that
deep into the house over the walls, the flue open in the wall from the
fire up and a column round it inside over the mantel (`hood`, the same as
`with a mantel`); `deepslate brick band at the top` makes the stack's top
row of it; `fire on hay` sets the hearth's fire on a hay bale.

`chimney: inside, back right` stands the stack in the room instead, one
block in from both walls at that corner (the corner itself stays free
for a ladder or stairs), from the floor up through every floor and the
roof. `chimney: inside, right` stands it in the room against the middle
of the right wall (a chimney breast; it may be wide and moved, as outside),
the wall behind it carried up with it through the roof (`down through the
foot`: of its block in the walls' foot's rows too). `with a hearth`
puts a fire in its foot, open above it.
"""
import re
from dataclasses import dataclass, field

from .geometry import _door_spot, _pair
from ..palette import PALETTE, STAIRS_FOR
from .reading import OUT, _block, _err, _flag, _no_stray_not, _move, _parts, _phrases, _spot, _stair_block

HEARTH_BLOCK = 'campfire'     # the fire in a hearth


@dataclass
class Chimney:
    """A column (or a stack of them along a wall): outside the box, beside a side wall at one corner
    or against the middle of a wall, with a hearth in the wall if asked;
    or inside, a block in from both walls at a corner, with a fire in its foot."""
    place: str            # a wall ('left': against its middle) or a corner ('back right')
    block: str | None     # None until the theme gives it
    hearth: bool = False  # a fire at floor level: in the wall in front of it, or in its foot inside
    inside: bool = False  # in the room, up through the floors and the roof
    fire: tuple = ()      # (x, y, z) of the fire, set when built
    x: int = 0            # the column, set when built
    z: int = 0
    top: int = 0          # y of its top block
    wide: int = 1         # blocks along its wall, for a chimney in a wall's middle
    cells: list = field(default_factory=list)   # (x, z) of every column of the stack, set when built
    shift: tuple = (0, 0) # (x, z) blocks it is moved along its wall from the middle
    capped: bool = False  # a slab on top of every column
    cap: str | None = None   # the cap's block, as written; None: the chimney's own
    campfire: str = ''    # a lit campfire on top, in a ring of open trapdoors of this block; '' none
    above: int = 2        # rows its top stands above the roof's top
    between: bool = False # a lit campfire on the middle column, between the cap's slabs
    hearth_block: str = ''   # a hearth's jambs, lintel and hearthstone of this block; '' none: the fire alone in the wall
    mantel: bool = False  # a mantel of the chimney's stairs, upside down, over the hearth inside
    foot: str = ''        # the stack's foot, from the ground's row up through the walls' foot, of this block
    deep: int = 1         # above the walls the stack reaches this deep into the house, the flue open in its middle
    band: str = ''        # the stack's top row of this block
    on: str = ''          # a block under the hearth's fire (a hay bale under a campfire)
    through_foot: bool = False   # inside: the wall behind it of its block in the walls' foot's rows too
    eaves: bool = False   # inside: the stack from over the walls' top only, the room under it free (over a forge hood)
    hollow: bool = False  # its inside open, walls a block thick, the cap open over it: a flue

    wall = property(lambda self: self.place if self.place in OUT else '')
    against = property(lambda self: [(x - self.out * OUT[self.wall][0], z - self.out * OUT[self.wall][1])
                                     for x, z in self.cells] if self.wall else [])   # the wall it stands against
    out = property(lambda self: -1 if self.inside else 1)   # which side of its wall: outside, or in the room
    back = property(lambda self: 'back' in self.place)
    right = property(lambda self: 'right' in self.place)


# ------------------------------------------------------------------ reading
def read_chimney(src, n, value):
    """'back right, bricks' or 'left, stone bricks, with a hearth' (any
    order; the block may be left out) -> a Chimney."""
    hb = re.search(r'(?:^|,)\s*(?:with )?(?:a )?(?:hearth|fireplace) of ([^,]+)', value)
    value = value[:hb.start()] + value[hb.end():] if hb else value
    hearth, value = _flag(src, n, value, ('with a hearth', 'hearth', 'with a fireplace', 'fireplace'))
    hearth = hearth or bool(hb)
    inside, value = _flag(src, n, value, ('inside', 'indoors', 'in the house', 'inside the house'))
    through, value = _flag(src, n, value, ('down through the foot', 'through the foot'))
    eaves, value = _flag(src, n, value, ('from the eaves', 'over the walls only', 'from the walls\' top'))
    hollow, value = _flag(src, n, value, ('hollow', 'with an open flue'))
    _no_stray_not(src, n, value, ['with a hearth', 'inside', 'down through the foot'])
    if (eaves or hollow) and not inside:
        _err(src, n, "'from the eaves' and 'hollow' are for a stack inside, over a forge hood: write it like "
                     "'chimney: inside, back, 4 wide, 3 deep, from the eaves, hollow'")
    if through and not inside:
        _err(src, n, "'down through the foot' is for a chimney breast, inside: write it like "
                     "'chimney: inside, right, stone bricks, down through the foot'")
    wide, rest, shift, cap, above, fire = 1, [], None, None, None, ''
    between, hearth_block, mantel, foot = False, (_block(src, n, hb[1].strip()) if hb else ''), False, ''
    deep, band, on = 1, '', ''
    for p in _phrases(value):
        if p in ('campfire between the slabs', 'a campfire between the slabs', 'campfire between the caps',
                 'campfire on top between the slabs'):
            between = True
            continue
        if p in ('mantel', 'with a mantel', 'a mantel', 'mantelpiece', 'hood', 'with a hood', 'a hood'):
            mantel = True
            continue
        if m := re.fullmatch(r'(\d+)(?: blocks?)? deep above the (?:roof|walls)', p):
            deep = int(m[1])
            continue
        if (m := re.fullmatch(r'(\d+)(?: blocks?)? deep', p)) and eaves:   # a stack from the eaves: its own depth
            deep = int(m[1])
            continue
        if m := re.fullmatch(r'(.+?) band at the top', p):
            band = _block(src, n, m[1])
            continue
        if m := re.fullmatch(r'(?:the )?fire on (?:an? )?(.+)', p):
            on = _block(src, n, m[1].removesuffix(' bale'))
            continue
        if m := re.fullmatch(r'(.+?) at the (?:foot|bottom)', p):
            foot = _block(src, n, m[1])
            continue
        if f := re.fullmatch(r'(?:with )?(?:a )?(?:lit )?campfire on (?:the )?top(?: (?:in|ringed with|with) (?:a ring of )?'
                             r'(.+?)(?: trapdoors?)?)?', p):
            fire = _block(src, n, (f[1] or 'dark oak') + ' trapdoor')
            continue
        c = re.fullmatch(r'(?:capped|with a cap|a cap)(?:\s+(?:with|of|in)\s+(.+))?', p)
        a = re.fullmatch(r'(?:(?:its )?top\s+)?(\d+)(?:\s+blocks?)?\s+(?:above|over)\s+(?:the\s+)?(?:ridge|roof)', p)
        if c or a:
            if (cap if c else above) is not None:
                _err(src, n, f"'{p}' is extra: say it once, like 'chimney: left, stone bricks, capped'")
            if a and not int(a[1]):
                _err(src, n, "a chimney stands at least 1 above the ridge, so its smoke clears the roof")
            cap, above = (c[1] or '') if c else cap, int(a[1]) if a else above
            continue
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(?:wide|across)', p)
        if m and wide != 1:
            _err(src, n, f"'{p}' is extra: say how wide once, like 'chimney: left, stone bricks, 3 wide'")
        if re.fullmatch(r'\d+(\s+blocks?)?\s+(deep|thick)', p):
            _err(src, n, f"'{p}': a chimney against a wall is one block deep; say how far along the wall, "
                         f"like 'chimney: left, stone bricks, 3 wide'")
        if re.search(r'\b(breast|forge)\b', p):
            _err(src, n, f"'{p}': a chimney breast is a chimney inside, against its wall: write it like "
                         f"'chimney: inside, left, stone bricks, 2 wide, with a hearth'")
        if _move(p) and shift:
            _err(src, n, f"'{p}' is extra: say once how far from the middle, like 'chimney: left, 1 back of the middle'")
        if _move(p):
            shift = _move(p)
        elif m:
            wide = int(m[1])
        else:
            rest.append(p)
    if not wide:
        _err(src, n, "a chimney is at least 1 wide: write it like 'chimney: left, stone bricks, 3 wide'")
    value = ', '.join(rest)
    where, block = _parts(src, n, value, _spot, 'chimney: left, stone bricks, with a hearth')
    if where is None:
        _err(src, n, "where? An inside chimney stands at a corner, like 'chimney: inside, back right', or against "
                     "a wall's middle, like 'chimney: inside, right, 2 wide'" if inside
             else "where? Write a wall ('left', 'right', 'back') or a corner ('back right')")
    if hearth and where not in OUT and not inside:
        _err(src, n, "a hearth is in the middle of a wall: write it like 'chimney: left, with a hearth', "
                     "or put the chimney inside, like 'chimney: inside, back right, with a hearth'")
    if wide > 1 and where not in OUT:
        _err(src, n, "a wide chimney stands against the middle of a wall so far: write it like "
                     "'chimney: left, stone bricks, 3 wide'")
    if shift and where not in OUT:
        _err(src, n, "a chimney at a corner stands at it: only a chimney in the middle of a wall moves along it, "
                     "like 'chimney: left, 1 back of the middle'")
    if (between and cap is None) or (between and fire):
        _err(src, n, "'campfire between the slabs' sits on a capped stack, in place of the ring of trapdoors: write it "
                     "like 'chimney: left, stone bricks, 3 wide, capped, campfire between the slabs'")
    if eaves and (hearth or where not in OUT):
        _err(src, n, "a stack from the eaves stands against a wall's middle over the room, its fire below in the "
                     "room: leave out 'with a hearth', and say the wall, like 'chimney: inside, back, 4 wide, "
                     "from the eaves'")
    if (deep > 1 or on) and not eaves and (inside or not hearth or where not in OUT):
        _err(src, n, "a stack deep above the roof, and a fire on a block, go with a hearth in the wall: write it "
                     "like 'chimney: right, 3 wide, with a hearth, 3 deep above the roof'")
    if (hearth_block or mantel) and (inside or not hearth):
        _err(src, n, "a hearth's block and mantel dress a hearth in the wall: write it like 'chimney: left, "
                     "hearth of deepslate bricks, with a mantel'")
    return Chimney(where, _block(src, n, block), bool(hearth), bool(inside), wide=wide, shift=shift or (0, 0),
                   capped=cap is not None, cap=cap or None, above=2 if above is None else above, campfire=fire,
                   between=between, hearth_block=hearth_block, mantel=mantel, foot=foot, deep=deep, band=band, on=on,
                   through_foot=bool(through), eaves=bool(eaves), hollow=bool(hollow))


def check_cap(src, n, ch):
    """The cap's slab: of the block the line names for it, else the chimney's own."""
    words = ch.cap or ch.block.replace('_', ' ')
    stairs = _stair_block(src, n, words)
    slab = stairs.replace('_stairs', '_slab')
    if slab not in PALETTE:
        _err(src, n, f"there are no slabs of '{words}' for the chimney's cap: name another block, like "
                     f"'capped with stone bricks'")
    return slab


# ------------------------------------------------------------------ laying out
def place_chimney(site, box, wing, ch, places, fail):
    """Where the column goes: outside its wall's middle, or beside a corner;
    not inside the wing, not where a door is, and on the site. A hearth is
    in the wall in front of it, at floor level."""
    if ch.inside and not ch.wall:                   # a block in from both walls at its corner
        if box.width < 5 or box.depth < 5:
            fail('chimney', 'an inside chimney stands a block in from both walls: the box must be at least '
                            '5 wide and 5 deep')
        ch.x, ch.z = box.x1 - 2 if ch.right else box.x0 + 2, box.z1 - 2 if ch.back else box.z0 + 2
        ch.fire = (ch.x, box.base, ch.z) if ch.hearth else ()
        ch.cells = [(ch.x, ch.z)]
        return
    side = ch.wall or ('right' if ch.right else 'left')
    if wing and side == wing.side:
        fail('chimney', "the chimney would be inside the wing: put it on another wall" if wing.cross else
             f"the chimney would be inside the wing: put it on the {wing.joined}")
    if ch.wall in places:
        fail('chimney', f"the {ch.wall} wall has a door in its middle: put the chimney on another wall")
    if ch.wall:                                     # along the wall, its middle block in front of the fire
        x, z, (dx, dz) = _door_spot(box, ch.wall, ch.wide)
        sx, sz = ch.shift
        if (sx and dx) or (sz and dz):                  # across its wall, not along it
            fail('chimney', f"the {ch.wall} wall runs {'front to back' if dx else 'left to right'}: move the "
                            f"chimney {'to the front or back' if dx else 'left or right'} of the middle")
        wall = _pair(ch.wall, x + sx, z + sz, ch.wide)
        if any(not (box.x0 < cx < box.x1 or box.z0 < cz < box.z1) for cx, cz in wall):
            fail('chimney', f'the chimney is moved past the {ch.wall} wall\'s corner' if ch.shift != (0, 0) else
                 f'the {ch.wall} wall is too short for a chimney {ch.wide} wide between its corners')
        k = ch.out                                  # outside the wall, or in the room against it
        ch.cells = [(cx + k * dx, cz + k * dz) for cx, cz in wall]
        x, z = wall[(ch.wide - 1) // 2]
        ch.x, ch.z = x + k * dx, z + k * dz
    else:
        ch.x, ch.z = box.x1 + 1 if ch.right else box.x0 - 1, box.z1 if ch.back else box.z0
        ch.cells = [(ch.x, ch.z)]
    if not all(0 <= cx < site.width and 0 <= cz < site.depth for cx, cz in ch.cells):
        fail('chimney', 'there is no room on the site beside the box for the chimney: move the box with at:')
    if ch.hearth:                                   # in the wall at floor level; inside, in its foot
        ch.fire = (ch.x, box.base, ch.z) if ch.inside else (x, box.base, z)


def _into(box, ch):
    """The way from an outside chimney into the house."""
    fx, _, fz = ch.fire if ch.fire else (ch.x, 0, ch.z)
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}.get((fx - ch.x, fz - ch.z), '+x')


def dress_hearth(w, box, ch):
    """A hearth in a wall dressed in its block: the mouth 2 tall, a jamb each
    side of it 2 tall and a lintel over it, a hearthstone 3 wide in the floor
    in front, and with a mantel, the chimney's stairs upside down over it
    inside, 3 wide."""
    fx, fy, fz = ch.fire
    ix, iz = fx - ch.x, fz - ch.z                   # into the room
    ax, az = (0, 1) if ix else (1, 0)               # along the wall
    w.remove(fx, fy + 1, fz)
    for s in (-1, 1):
        for y in (fy, fy + 1):
            w.put(fx + s * ax, y, fz + s * az, ch.hearth_block)
    w.put(fx, fy + 2, fz, ch.hearth_block)
    for s in (-1, 0, 1):
        w.put(fx + ix + s * ax, fy - 1, fz + iz + s * az, ch.hearth_block)


def build_mantel(w, box, ch):
    """The chimney's stairs upside down over the hearth inside, 3 wide."""
    fx, fy, fz = ch.fire
    ix, iz = fx - ch.x, fz - ch.z
    ax, az = (0, 1) if ix else (1, 0)
    stairs = STAIRS_FOR.get(ch.block, 'stone_brick_stairs')
    for s in (-1, 0, 1):
        w.put(fx + ix + s * ax, fy + 2, fz + iz + s * az, stairs,
              facing={'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[_into(box, ch)], half='top')


def eaves_cells(ch):
    """An eaves stack's columns: its cells, the wall behind them, and `deep`
    - 2 rows more inward -> (all, the open flue's: the middle when hollow)."""
    ox, oz = (ch.cells[0][0] - ch.against[0][0], ch.cells[0][1] - ch.against[0][1])   # inward
    rows = [ch.against, ch.cells] + [[(x + ox * d, z + oz * d) for x, z in ch.cells] for d in range(1, ch.deep - 1)]
    cells = [c for row in rows for c in row]
    xs, zs = [x for x, _ in cells], [z for _, z in cells]
    flue = [(x, z) for x, z in cells if min(xs) < x < max(xs) and min(zs) < z < max(zs)] if ch.hollow else []
    return cells, flue


def build_eaves_stack(w, box, ch, cap):
    """From the row over the walls' top to its top: the stack's columns
    (eaves_cells), the flue open through it and its cap when hollow."""
    cells, flue = eaves_cells(ch)
    for x, z in cells:
        for y in range(box.top + 1, ch.top + 1):
            if (x, z) in flue:
                w.remove(x, y, z)
            else:
                w.put(x, y, z, ch.block)
        if cap and (x, z) not in flue:
            w.put(x, ch.top + 1, z, cap)


def build_deep_stack(w, box, ch):
    """Above the walls, the stack reaches `deep` blocks into the house over
    its whole width, the flue open over the fire up through the wall from
    the hearth to the top (beside its middle, inside the walls, from over
    the roof there); inside, a row of it over the mantel, and the stack's
    middle a column on the wall from there up to the walls' top, round the
    flue."""
    fx, fy, fz = ch.fire
    ix, iz = fx - ch.x, fz - ch.z
    for x, z in ch.cells:
        for d in range(1, ch.deep):
            cx, cz = x + ix * d, z + iz * d
            low = box.top + 1
            if d > 1 and (x, z) != (ch.x, ch.z):       # inside the walls, beside the middle: over the roof there
                low = max([low] + [y + 1 for y in range(box.top + 1, ch.top + 1) if w.get(cx, y, cz)])
            for y in range(low, ch.top + 1):
                w.put(cx, y, cz, ch.block)
    for y in range(fy + 1, ch.top + 1):             # the flue, in the wall over the fire
        w.remove(fx, y, fz)
    for y in range(fy + 3, box.top + 1):            # the flue's inner side, over the mantel
        w.put(fx + ix, y, fz + iz, ch.block)
    ax, az = (0, 1) if ix else (1, 0)
    for s in (-1, 1):                               # the breast's lintel over the mantel, its whole width
        w.put(fx + ix + s * ax, fy + 3, fz + iz + s * az, ch.block)


def clearance(ch):
    """What the stairs must keep clear of -> [(what, (x, z))]: the block in
    front of a hearth in a wall; an inside stack, and with a hearth every
    block round it. (An inside stack is two blocks from every wall, so
    never just inside a door.)"""
    if ch.eaves:                                    # over the walls only: the room under it free
        return []
    if not ch.inside:
        return [('hearth', (2 * ch.fire[0] - ch.x, 2 * ch.fire[2] - ch.z))] if ch.hearth else []
    return [('chimney', c) for c in ch.cells] + [('hearth', (ch.x + dx, ch.z + dz)) for dx, dz in OUT.values()
                                                 if ch.hearth]


# ------------------------------------------------------------------ building
def build_chimney(w, box, ch, roof, cap=None):
    """The column, from the ground (inside: the floor) to 2 blocks (or as
    many as the line says) above the roof's top (or the walls' top), a
    `cap` slab on top of every column, and the hearth's fire (inside: in
    its foot, open above)."""
    ch.top = (roof.ridge_y if roof else box.top) + ch.above
    if ch.eaves:                                    # over the walls only: a stack against its wall, `deep` into the house
        build_eaves_stack(w, box, ch, cap)
        return
    for x, z in ch.cells:
        w.fill(x, box.base if ch.inside else 0, z, x, ch.top, z, ch.block)
    for x, z in ch.against if ch.inside else ():     # a breast inside: the wall behind it carried up too
        w.fill(x, box.top + 1, z, x, ch.top, z, ch.block)
        for y in range(box.base, box.base + box.foot_rows) if box.foot and ch.through_foot else ():   # its block in the foot's rows
            if w.get(x, y, z) is not None:
                w.put(x, y, z, ch.block)
    for x, z in (ch.cells + (ch.against if ch.inside else [])) if cap else ():
        w.put(x, ch.top + 1, z, cap)
        full = cap.replace('_slab', 's')
        if ch.campfire and full in PALETTE:          # under a campfire, the stack's top of the cap's block
            w.put(x, ch.top, z, full)
    if ch.campfire:                                 # a campfire on top, in a ring of open trapdoors facing it
        fx, fz = (ch.against or ch.cells)[0] if ch.inside else ch.cells[0]
        w.put(fx, ch.top + 1, fz, 'campfire', facing='-z', lit=True)
        for (dx, dz), way in (((0, -1), '+z'), ((-1, 0), '+x'), ((1, 0), '-x'), ((0, 1), '-z')):
            w.put(fx + dx, ch.top + 1, fz + dz, ch.campfire, facing=way, half='bottom', open=True)
    if ch.foot and not ch.inside:                   # its foot: from the ground's row up through the walls' foot
        for x, z in ch.cells:
            for y in range(-1, box.base + max(box.foot_rows, 1)):
                w.put(x, y, z, ch.foot)
    if ch.between and cap:                          # a lit campfire between the cap's slabs, facing in
        w.put(ch.x, ch.top + 1, ch.z, 'campfire', lit=True, facing=_into(box, ch))
    if ch.hearth:
        w.put(*ch.fire, HEARTH_BLOCK, **({'facing': _into(box, ch)} if ch.hearth_block else {}))
    if ch.hearth and ch.hearth_block and not ch.inside:   # jambs, a lintel, the mouth 2 tall, a hearthstone
        dress_hearth(w, box, ch)
    if ch.hearth and ch.mantel and not ch.inside:
        build_mantel(w, box, ch)
    if ch.deep > 1:
        build_deep_stack(w, box, ch)
    if ch.on:                                       # under the fire
        w.put(ch.fire[0], ch.fire[1] - 1, ch.fire[2], ch.on)
    if ch.band:                                     # the stack's top row
        for x, z in ch.cells:
            for d in range(ch.deep):
                fx, _, fz = ch.fire if ch.hearth else (x, 0, z)
                p = (x + (fx - ch.x) * d, ch.top, z + (fz - ch.z) * d)
                if w.get(*p) is not None:
                    w.put(*p, ch.band)
    if ch.hearth and ch.inside:                     # the fireplace's mouth
        w.remove(ch.x, box.base + 1, ch.z)
