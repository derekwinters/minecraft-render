"""The word `frontispiece:`: a block standing out of the middle of the
front wall, from the ground, as a gatehouse front, a porch tower or a
keep's forebuilding.

`frontispiece: 12 wide, 14 tall, 1 out` stands a block of the walls' 12
wide and 14 rows tall a block out of the front face, in its middle (`2
left of the middle` moves it); `flush` stands it in the face itself,
filling the recess of panels between pilasters, as the greymantle ward
keep's gatehouse. On the line, in any order:

- `deepslate brick band` (`band at the top`): its top row of that block;
- `parapet`, `crenellated`, `polished diorite coping`: a row round its
  top, merlons on that, the coping on merlons and gaps, as a flat roof's;
- `towers 3 wide by 20 tall`: its end columns rising to that row, a
  `polished diorite tower band` in their top row, crenellated and coped
  as it is; `slits 3 tall in the towers at rows 6 and 12` cuts a slit up
  the middle of each, through it and the wall behind;
- `passage 4 wide by 5 tall`: a way through it and the front wall into
  the room, `arched` (stairs in its top corners on the front face) and
  with a `portcullis` (raised: iron bars in its top row a block in;
  `portcullis lowered`: every row); `polished diorite arch ring`,
  `chiseled stone brick keystones` and `deepslate brick springers` ring
  it as the castle kit's arches, its teeth between the springers;
  `doors 3 in` hangs a row of the theme's doors across it 3 blocks in.
"""
import re
from dataclasses import dataclass, field
from types import SimpleNamespace

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _coping, _err, _flag, _move, _no_stray_not, _phrases
from .roof import cope, coping_slab, crenellate, rim

EXAMPLE = 'frontispiece: 12 wide, 14 tall, 1 out, parapet, crenellated'
PORTCULLIS = 'iron_bars'
SLITS = (r'(?:with )?(?:arrow )?slits(?: (\d+)(?: blocks?| rows?)? (?:tall|high))? in (?:the |its )?towers '
         r'at rows? (\d+(?:(?:\s*,\s*|\s+and\s+)\d+)*)')
BY = r'(\d+)(?: blocks?)? wide by (\d+)(?: blocks?| rows?)? (?:tall|high)'


@dataclass
class Frontispiece:
    wide: int                 # along the front
    tall: int                 # its rows from the ground storey's floor
    out: int = 1              # blocks out of the wall's face; 0 is flush, in the face
    shift: int = 0            # blocks along the wall from its middle (+ right)
    band: str = ''            # a row of this block in its top row; '' none
    parapet: bool = False     # a row round its top
    crenellated: bool = False # merlons on its top (on the parapet when it has one), and on its towers'
    coping: str = ''          # a slab on each merlon and gap: the block's, 'yes' the walls'; '' none
    tower_wide: int = 0       # its end columns rising as towers this wide; 0 none
    tower_tall: int = 0       # their rows from the floor
    tower_band: str = ''      # a row of this block in the towers' top row
    slits: tuple = ()         # rows (from the floor) of a slit up the middle of each tower
    slit_tall: int = 1
    passage: tuple = ()       # (wide, tall) of a way through it and the wall behind; () none
    arched: bool = False      # stairs in the passage's top corners on the front face
    portcullis: str = ''      # 'raised' (its top row) or 'lowered' (every row), a block in; '' none
    ring: str = ''            # an arch ring of this block round the passage; '' none
    keystones: str = ''       # the ring's keystones' block; '' the ring's
    springers: str = ''       # the springers' block (as stairs); '' the walls'
    doors_in: int = 0         # a row of doors across the passage this many blocks in; 0 none
    cells: dict = field(default_factory=dict)   # set when built: 'x' (x0, x1), 'z' (front, back), 'passage' [...]


def _rows(text):
    return tuple(int(r) for r in re.split(r'\s*,\s*|\s+and\s+', text))


def read_frontispiece(src, n, value):
    """'12 wide, 14 tall, flush, deepslate brick band, parapet, crenellated, polished diorite coping,
    towers 3 wide by 20 tall, ...' (any order) -> a Frontispiece."""
    f = {}
    m = re.search(SLITS, value)
    if m:
        f['slit_tall'] = int(m[1]) if m[1] else 1
        f['slits'] = _rows(m[2])
        value = value[:m.start()] + value[m.end():]
        if re.search(SLITS, value):
            _err(src, n, "say the towers' slits once, like 'slits 3 tall in the towers at rows 6 and 12'")
    coping, value = _coping(src, n, value)
    flags = {}
    for name, words in (('parapet', ('parapet', 'a parapet', 'with a parapet')),
                        ('crenellated', ('crenellated', 'battlemented', 'castellated')),
                        ('arched', ('arched', 'pointed')), ('flush', ('flush', 'flush with the face'))):
        flags[name], value = _flag(src, n, value, words)
    _no_stray_not(src, n, value, ['parapet', 'crenellated', 'arched', 'flush'])
    size = {}
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|tall|high)', p):
            word = 'tall' if m[2] == 'high' else m[2]
            if word in size or not int(m[1]):
                _err(src, n, f"'{p}': say the frontispiece's width and height once, like '{EXAMPLE}'")
            size[word] = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? out(?: of the (?:face|wall))?', p):
            f['out'] = int(m[1])
        elif m := re.fullmatch(r'(?:with )?(?:two )?towers? ' + BY + r'(?: at (?:the |its |both )?ends?)?', p):
            f['tower_wide'], f['tower_tall'] = int(m[1]), int(m[2])
        elif m := re.fullmatch(r'(?:with )?(?:an? )?(?:gate )?passage ' + BY, p):
            f['passage'] = (int(m[1]), int(m[2]))
        elif m := re.fullmatch(r'(?:with )?(?:an? )?portcullis(?: (lowered|down|closed|raised|up|open))?', p):
            f['portcullis'] = 'lowered' if m[1] in ('lowered', 'down', 'closed') else 'raised'
        elif m := re.fullmatch(r'(.+?) tower bands?(?: at (?:the |their )?tops?)?', p):
            f['tower_band'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) bands?(?: at (?:the |its )?top)?', p):
            f['band'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) arch rings?', p):
            f['ring'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) keystones?', p):
            f['keystones'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) springers?', p):
            f['springers'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:a row of )?(?:gate )?doors? (\d+)(?: blocks?)? in', p):
            f['doors_in'] = int(m[1])
        elif (mv := _move(p)) and mv[1] == 0:
            f['shift'] = mv[0]
        elif p in ('front', 'the front', 'front wall', 'the front wall', 'in the middle', 'middle'):
            continue
        else:
            _err(src, n, f"'{p}' is not part of a frontispiece: write it like '{EXAMPLE}', "
                         f"'towers 3 wide by 20 tall' or 'passage 4 wide by 5 tall, arched, portcullis'")
    if 'wide' not in size or 'tall' not in size:
        _err(src, n, f"say how wide and how tall the frontispiece is, like '{EXAMPLE}'")
    if flags['flush'] and f.get('out'):
        _err(src, n, "a frontispiece stands out or is flush with the face: keep one")
    if flags['flush']:
        f['out'] = 0
    fr = Frontispiece(size['wide'], size['tall'], coping=coping, parapet=bool(flags['parapet']),
                      crenellated=bool(flags['crenellated']), **f)
    fr.arched = bool(flags['arched']) or bool(fr.ring)  # a ring has springers in its corners
    _check_parts(src, n, fr)
    return fr


def _check_parts(src, n, f):
    """What the line says agrees with itself."""
    if f.tall < 2 or f.wide < 3:
        _err(src, n, "a frontispiece is at least 3 wide and 2 tall")
    if f.out > 4:
        _err(src, n, "a frontispiece stands at most 4 out")
    if f.coping and not f.crenellated and not f.parapet:
        _err(src, n, "a coping goes on merlons or a parapet: add 'crenellated' or 'parapet'")
    if f.tower_wide:
        if 2 * f.tower_wide + 1 > f.wide:
            _err(src, n, f"two towers {f.tower_wide} wide leave nothing between them in {f.wide}: make them "
                         f"narrower or the frontispiece wider")
        if f.tower_tall <= f.tall:
            _err(src, n, f"its towers rise above it: make them taller than {f.tall}")
    for what, said in (('tower band', f.tower_band), ('slits', f.slits)):
        if said and not f.tower_wide:
            _err(src, n, f"the {what} goes with towers: add 'towers 3 wide by 20 tall'")
    for r in f.slits:
        if r < 1 or r + f.slit_tall > f.tower_tall - (2 if f.tower_band else 1):
            _err(src, n, f"the slit at row {r} is out of the towers (rows 1 to "
                         f"{f.tower_tall - (2 if f.tower_band else 1) - f.slit_tall} for one {f.slit_tall} tall): "
                         f"move it")
    passage_parts = (('arch ring', f.ring), ('keystones', f.keystones), ('springers', f.springers),
                     ('arched', f.arched), ('portcullis', f.portcullis), ('doors', f.doors_in))
    for what, said in passage_parts:
        if said and not f.passage:
            _err(src, n, f"'{what}' goes with a passage through it: add 'passage 4 wide by 5 tall'")
    if not f.passage:
        return
    pw, pt = f.passage
    if (f.arched or f.ring) and (pw < 2 or pt < 2):
        _err(src, n, "an arched passage is at least 2 wide and 2 tall")
    if (f.keystones or f.springers) and not f.ring:
        _err(src, n, "keystones and springers go with an arch ring: add 'polished diorite arch ring'")
    middle = f.wide - 2 * f.tower_wide - (2 if f.ring else 0)
    if pw > middle:
        _err(src, n, f"the passage {pw} wide{' and its ring' if f.ring else ''} must fit between the "
                     f"{'towers' if f.tower_wide else 'sides'}: {middle} at most")
    top = pt + (2 if f.ring else 0)
    if top > f.tall - 1:
        _err(src, n, f"the passage{' and its ring' if f.ring else ''} must stay under the frontispiece's top "
                     f"row: at most {f.tall - 1 - (2 if f.ring else 0)} tall")
    if f.doors_in and f.portcullis and f.doors_in == 1:
        _err(src, n, "the portcullis hangs a block in: put the doors further in, like 'doors 3 in'")


def span(box, f):
    """(x0, x1) of the frontispiece along the front."""
    x0 = box.x0 + (box.width - f.wide) // 2 + f.shift
    return x0, x0 + f.wide - 1


def depth(box, f):
    """(front, back) z of its rows: from `out` in front of the face back to
    the face (out 0, flush: the face's own row), through any recess."""
    front = box.z0 - f.out
    return front, max(front, box.z0 - 1 + box.panels)


def check_frontispiece(box, f, fail, door=None, passage=None):
    """It stands on a square box's front, clear of a door it would cover."""
    if box.shape or box.open:
        fail('frontispiece', f"a frontispiece stands on a square box's front wall so far: leave out the "
                             f"{'plan' if box.shape else 'open walls'}")
    x0, x1 = span(box, f)
    if x0 < box.x0 or x1 > box.x1:
        fail('frontispiece', f"the frontispiece runs off the front wall: keep it within its {box.width} blocks")
    if passage:
        fail('frontispiece', "the frontispiece's passage is the way in: leave out the 'passage:' line, and say it "
                             "on the frontispiece's, like 'passage 4 wide by 5 tall'")
    if door and 'front' in door.places:
        fail('frontispiece', "the frontispiece stands in front of the front door: leave out the front door"
             + ('' if f.passage else ", and give it a way in, like 'passage 4 wide by 5 tall'"))


def _put_stairs(w, x, y, z, block, walls, facing):
    stairs = STAIRS_FOR.get(block or walls, (block or walls) + '_stairs')
    if stairs in PALETTE:
        w.put(x, y, z, stairs, facing=facing, half='top')
    else:
        w.put(x, y, z, block or walls)


def wall_up(w, box, f, windows):
    """Each window of the front wall the frontispiece stands in front of,
    its lowest row under its top there, walled up behind it: its rows the
    walls' block through the wall, and no longer a window."""
    x0, x1 = span(box, f)
    _, zb = depth(box, f)
    tw = f.tower_wide
    for c in list(windows.cells):
        wx, wy, wz = c
        tall = f.tower_tall if tw and (wx < x0 + tw or wx > x1 - tw) else f.tall
        if wz != box.z0 or not x0 <= wx <= x1 or wy >= box.base + tall:
            continue
        s = max(i for i in range(box.storeys) if box.storey_base(i) <= wy)
        w.fill(wx, wy, zb + 1, wx, wy + windows.of(s, 'tall') - 1, box.z0 + box.wall_thick - 1, box.walls)
        windows.cells.remove(c)


def build_frontispiece(w, box, f, door_block):
    """Its blocks: the walls' (the foot's in the foot's rows) from the
    floor up, its band, the towers, the parapet, merlons and coping, the
    slits, then the passage through it and the wall behind, its arch,
    portcullis and doors. -> the (x, z) of every column it stands on."""
    x0, x1 = span(box, f)
    zf, zb = depth(box, f)
    base, walls, foot = box.base, box.walls, box.foot or box.walls
    tw = f.tower_wide
    towers = [(x0, x0 + tw - 1), (x1 - tw + 1, x1)] if tw else []

    def in_tower(x):
        return any(a <= x <= b for a, b in towers)
    for x in range(x0, x1 + 1):
        rows = f.tower_tall if in_tower(x) else f.tall
        band = f.tower_band if in_tower(x) else f.band
        for z in range(zf, zb + 1):
            for y in range(base, base + rows):
                w.put(x, y, z, foot if y - base < box.foot_rows and box.foot else walls)
            if band:
                w.put(x, base + rows - 1, z, band)
    slab = coping_slab(f.coping, walls) if f.coping else ''
    mx0, mx1 = (x0 + tw, x1 - tw)
    mid = SimpleNamespace(x0=mx0, x1=mx1, z0=zf, z1=zb, shape='')
    ring = rim(mid)
    top = base + f.tall                                  # the row over its top row
    if f.parapet:
        for x, z in ring:
            w.put(x, top, z, walls)
    if f.crenellated:
        crenellate(w, mid, top + (1 if f.parapet else 0), walls)
    if slab:
        cope(w, ring, top if f.parapet else top - 1, slab, 2)
    for a, b in towers:
        tb = SimpleNamespace(x0=a, x1=b, z0=zf, z1=zb, shape='')
        ttop = base + f.tower_tall
        if f.crenellated:
            crenellate(w, tb, ttop, walls)
        if slab:
            cope(w, rim(tb), ttop - 1, slab, 2)
        sx = a + tw // 2
        for r in f.slits:                               # through it and the wall behind, into the room
            w.clear(sx, base + r, zf, sx, base + r + f.slit_tall - 1, box.z0 + box.wall_thick - 1)
    f.cells = {'x': (x0, x1), 'z': (zf, zb), 'towers': towers, 'passage': []}
    if f.passage:
        _passage(w, box, f, x0, x1, zf, door_block)
    return {(x, z) for x in range(x0, x1 + 1) for z in range(zf, zb + 1)}


def _passage(w, box, f, x0, x1, zf, door_block):
    """The way through: open from its front back through the wall (to the
    doors' row when deeper), then the springers, the ring, the portcullis
    and the doors."""
    pw, pt = f.passage
    px0 = x0 + (f.wide - pw) // 2
    px1 = px0 + pw - 1
    base, walls = box.base, box.walls
    back = max(box.z0 + box.wall_thick - 1, zf + f.doors_in)
    w.clear(px0, base, zf, px1, base + pt - 1, back)
    f.cells['passage'] = [(x, z) for x in range(px0, px1 + 1) for z in range(zf, back + 1)]
    y = base + pt - 1                                   # its top row
    if f.ring:                                          # jambs from its second row, the head over it, the tip
        head = base + pt
        for x in (px0 - 1, px1 + 1):
            for yy in range(base + 1, head + 1):
                w.put(x, yy, zf, f.ring)
        mids = sorted({(px0 + px1) // 2, px0 + px1 - (px0 + px1) // 2})
        for x in range(px0, px1 + 1):
            w.put(x, head, zf, f.keystones or f.ring if x in mids else f.ring)
        for x in mids:
            w.put(x, head + 1, zf, f.ring)
    if f.arched:                                        # its top corners stepped in on the front face
        _put_stairs(w, px0, y, zf, f.springers, walls, '-x')
        _put_stairs(w, px1, y, zf, f.springers, walls, '+x')
    if f.ring and f.portcullis:                         # its teeth, between the springers
        for x in range(px0 + 1, px1):
            w.put(x, y, zf, PORTCULLIS)
    if f.portcullis:                                    # a block in
        rows = range(base, y + 1) if f.portcullis == 'lowered' else [y]
        lo, hi = (px0 + 1, px1 - 1) if f.arched and f.portcullis == 'raised' else (px0, px1)
        for x in range(lo, hi + 1):
            for yy in rows:
                w.put(x, yy, zf + 1, PORTCULLIS)
    if f.doors_in:
        for i, x in enumerate(range(px0, px1 + 1)):
            w.door(x, base, zf + f.doors_in, door_block, facing='-z', hinge='left' if i % 2 == 0 else 'right')
