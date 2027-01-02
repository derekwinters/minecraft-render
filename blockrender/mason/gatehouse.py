"""The word `gatehouse:`: a twin-tower gatehouse, a building of its own kind.

    gatehouse: 12 wide, 7 deep, 12 tall, floors at 7 and 12,
               towers 3 wide 2 out 18 tall, tower slits 2 tall at rows 1, 8 and 13,
               walk doors 2 wide at row 7 2 from the front,
               windows 2 tall over the jambs at row 8, red banners over the passage at row 10,
               railed on polished diorite corbels, deepslate brick wall rail, deepslate brick posts
    passage: 4 wide, 4 tall, polished diorite voussoirs, chiseled stone brick keystones,
             deepslate brick springers, iron bar teeth, portcullis, torches either side

The body is a hollow box `12 wide, 7 deep, 12 tall` (rows from the
ground), the walls' foot round its bottom row, a deck in its top row and
`floors at 7 and 12` (each floor's top, the floor line's thickness under
it). A tower stands at each front corner, `towers 3 wide` along the
front, `2 out` in front of the body and back into its front wall, `18
tall`, hollow with a deck on top, the foot round it too; `tower slits 2
tall at rows 1, 8 and 13` cuts a slit at each row in the middle of each
tower's front and outer side. `walk doors 2 wide at row 7 2 from the
front` opens each side wall where a wall's walk comes in, 3 rows high.

The passage (the `passage:` line: wide, tall) goes through the body in
the middle of its front, the walls left over it; an arch frames it on
both faces: `polished diorite voussoirs` up each side and across the top
with a point of one block (two for an even width) over it, `chiseled
stone brick keystones` in the top's middle, `deepslate brick springers`
(its stairs) in the opening's top corners and `iron bar teeth` between
them; `portcullis` hangs bars across its top row a block in from the
front; `torches either side` a torch on the face beside each jamb, 2 up.
`windows 2 tall over the jambs at row 8` glazes the wall over each jamb,
front and back (the theme's windows); `red banners over the passage at
row 10` hangs a banner over each keystone, front and back.

`railed on polished diorite corbels` tops the body and both towers as a
castle's railed tower (rampart.railed_head): a corbel course a block out
in the top row, a parapet of the walls on it, the rail (`deepslate brick
wall rail`) with a post (`deepslate brick posts`) at each corner and a
lantern post on each but the body's front two (against the towers); the
body's parapet and rail stop at the towers.

`machicolated on polished diorite corbels` tops them crenellated in place
of railed (the earlier gatehouse, castlekit's roofed top): the corbel
course a block out in each top row, a parapet of the walls on it and
merlons on that, each corner and every other block from the nearer
corner; `hip of deepslate tiles` lays a low hipped roof of that block on
the body's deck behind its front row (the towers' back row), a ring of
stairs a row stepping in, the last rows full blocks.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .rampart import corbel_course, railed_head, rim
from .reading import _block, _err, _phrases

EXAMPLE = 'gatehouse: 12 wide, 7 deep, 12 tall, towers 3 wide 2 out 18 tall'
GATE_WORDS = ('theme', 'site', 'at', 'gatehouse', 'walls', 'floor', 'passage', 'windows')
POST_ROWS = 2             # a lantern post's rows of the rail over its post, under the lantern
DOORWAY = 3               # rows of a walk door


@dataclass
class Gatehouse:
    wide: int
    deep: int
    tall: int
    floors_at: tuple = ()
    tower_wide: int = 0
    tower_out: int = 0
    tower_tall: int = 0
    slit_tall: int = 2
    slit_rows: tuple = ()
    walk_wide: int = 0        # walk doors through the side walls: wide, at row, from the front
    walk_row: int = 0
    walk_from: int = 0
    window_tall: int = 0
    window_row: int = 0
    banner: tuple = ()        # (colour, row)
    railed: str = ''          # the corbels' block
    rail: str = ''
    post: str = ''
    foundation: str = ''      # a row of this under the ground under it all
    machicolated: str = ''    # the corbels' block of a crenellated top on corbels (in place of railed)
    hip: str = ''             # a low hipped roof of this on the body's deck behind the towers
    cells: dict = field(default_factory=dict)   # set when built: 'towers' [(x0, x1, z0, z1)], 'passage' (x0, x1)


def read_gatehouse(src, n, value):
    """'12 wide, 7 deep, 12 tall, towers 3 wide 2 out 18 tall, ...' -> a Gatehouse."""
    got = {}
    for key, pattern in (('slits', r'tower slits (\d+) (?:tall|high) at rows? (\d+(?:(?:, | and )\d+)*)'),
                         ('floors', r'floors at (\d+(?:(?:, | and )\d+)*)')):
        m = re.search(rf'(?:^|, ){pattern}(?=, (?!\d)|$)', value)
        if m:
            got[key] = [int(k) for k in re.findall(r'\d+', m.group(m.lastindex))]
            if key == 'slits':
                got['slit_tall'] = int(m[1])
            value = (value[:m.start()] + value[m.end():]).strip(', ')
    g = Gatehouse(0, 0, 0)
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+) (wide|deep|tall|high)', p):
            setattr(g, {'high': 'tall'}.get(m[2], m[2]), int(m[1]))
        elif m := re.fullmatch(r'towers (\d+) wide (\d+) out (\d+) (?:tall|high)', p):
            g.tower_wide, g.tower_out, g.tower_tall = int(m[1]), int(m[2]), int(m[3])
        elif m := re.fullmatch(r'walk doors (\d+) wide at row (\d+) (\d+) from the front', p):
            g.walk_wide, g.walk_row, g.walk_from = int(m[1]), int(m[2]), int(m[3])
        elif m := re.fullmatch(r'windows (\d+) (?:tall|high) over the jambs at row (\d+)', p):
            g.window_tall, g.window_row = int(m[1]), int(m[2])
        elif m := re.fullmatch(r'(\w+) banners over the passage at row (\d+)', p):
            g.banner = (m[1], int(m[2]))
        elif m := re.fullmatch(r'railed(?: top)? on (?:an? )?(.+?) corbels?', p):
            g.railed = _block(src, n, m[1])
        elif m := re.fullmatch(r'machicolated(?: top)? on (?:an? )?(.+?) corbels?', p):
            g.machicolated = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:an? )?(?:low )?hip(?:ped roof)? of (.+)', p):
            g.hip = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:on )?(?:an? )?(.+?) foundation', p):
            g.foundation = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) rail', p):
            g.rail = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) posts', p):
            g.post = _block(src, n, m[1])
        else:
            _err(src, n, f"'{p}' is not part of a gatehouse: write it like '{EXAMPLE}'")
    g.floors_at = tuple(got.get('floors', ()))
    g.slit_rows = tuple(got.get('slits', ()))
    g.slit_tall = got.get('slit_tall', 2)
    if not (g.wide and g.deep and g.tall):
        _err(src, n, f"say how wide, deep and tall the gatehouse's body is, like '{EXAMPLE}'")
    if not g.tower_wide:
        _err(src, n, f"a gatehouse has its two towers: say them like 'towers 3 wide 2 out 18 tall', as in '{EXAMPLE}'")
    if g.tower_tall <= g.tall:
        _err(src, n, f"the towers rise over the body: make them more than {g.tall} tall")
    if 2 * g.tower_wide + 2 > g.wide:
        _err(src, n, f"two towers {g.tower_wide} wide and a passage need the body at least {2 * g.tower_wide + 2} wide")
    if g.railed and g.machicolated:
        _err(src, n, "a gatehouse's top is railed or machicolated: keep one")
    if g.hip and not g.machicolated:
        _err(src, n, "the hipped roof stands in the machicolated parapet: add 'machicolated on polished diorite corbels'")
    if g.hip and _stairs(g.hip) == g.hip:
        _err(src, n, f"a hipped roof is made of stairs: there are no stairs of '{g.hip.replace('_', ' ')}'")
    if (g.rail or g.post) and not g.railed:
        _err(src, n, "the rail and its posts go with a railed top: add 'railed on polished diorite corbels'")
    return g


def _stairs(block):
    s = STAIRS_FOR.get(block, block + '_stairs')
    return s if s in PALETTE else block


def build_arch(w, x0, x1, h, z, ring, key, springer, teeth, side=False):
    """The arch round an opening x0..x1, rows 0..h-1, on the face z
    (castlekit parts.arch): the voussoirs up both jambs and across the top,
    a point of one block (a pair for an even width) over its middle, the
    keystones in the top's middle, springers in its top corners and teeth
    between them -> the middle columns. `side`: a passage through a side
    wall, the opening along z (x0..x1 its z) on the face x = `z`."""
    def put(a, y, d, block, **props):
        w.put(*((d, y, a) if side else (a, y, d)), block, **props)
    along = 'z' if side else 'x'
    xm = (x0 + x1) // 2
    mid = sorted({xm, x0 + x1 - xm})
    if ring:
        pts = [(x0 - 1, y) for y in range(1, h + 1)] + [(x1 + 1, y) for y in range(1, h + 1)] + \
              [(x, h) for x in range(x0, x1 + 1)] + [(x, h + 1) for x in mid]
        for x, y in pts:
            put(x, y, z, ring)
    if key:
        for x in mid:
            put(x, h, z, key)
    if springer:
        s = _stairs(springer)
        props = (lambda f: {'facing': f, 'half': 'top'}) if s != springer else (lambda f: {})
        put(x0, h - 1, z, s, **props('-' + along))
        put(x1, h - 1, z, s, **props('+' + along))
    if teeth:
        for x in range(x0 + 1, x1):
            put(x, h - 1, z, teeth)
    return mid


def arch_faces(w, passage, x0, x1, faces):
    """The passage's arch (its voussoirs, keystones, springers and teeth)
    on each face z in `faces` (z, outward dz), and a torch either side
    on both faces (`torches either side`) or the front's (`in front`: the
    field face, the first in `faces`, whichever way it looks), on the front
    of a buttress where one stands beside the jamb; a passage through a
    side wall: along z, each face an x."""
    p = passage
    side = p.side in ('left', 'right')
    across = 'x' if side else 'z'
    for i, (z, dz) in enumerate(faces):
        build_arch(w, x0, x1, p.tall, z, p.voussoirs, p.keystones, p.springers, p.teeth, side)
        if p.torches == 'both' or p.torches == 'front' and i == 0:
            wall = ('+' if dz < 0 else '-') + across
            for x in (x0 - 1, x1 + 1):
                out = z + dz                           # a buttress beside the jamb: on its front
                for _ in range(3):
                    if w.get(*((out, 2, x) if side else (x, 2, out))) is None:
                        break
                    out += dz
                w.put(*((out, 2, x) if side else (x, 2, out)), 'torch', wall=wall)


def machicolate(w, x0, x1, z0, z1, top, corbel, walls):
    """A crenellated top on corbels over a body whose top row is `top`
    (castlekit parts.machicolation): the corbel course there a block out,
    a parapet of the walls on it, and merlons on that counted from the
    nearer corner of each side (each corner, then every other block)."""
    corbel_course(w, x0, x1, z0, z1, top, corbel)
    a, b, c, d = x0 - 1, x1 + 1, z0 - 1, z1 + 1
    for x, z in rim(a, b, c, d):
        if w.get(x, top + 1, z) is None:
            w.put(x, top + 1, z, walls)
    for x, z in rim(a, b, c, d):
        k = min(x - a, b - x) if z in (c, d) else min(z - c, d - z)
        if k % 2 == 0:
            w.put(x, top + 2, z, walls)


def hip_roof(w, x0, x1, z0, z1, y, block):
    """A low hipped roof over x0..x1, z0..z1 from row y: a ring of the
    block's stairs a row, each facing in, stepping in a block a row, the
    last one or two rows full blocks (castlekit parts.hip_roof)."""
    stairs = _stairs(block)
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            w.fill(x0, y, z0, x1, y, z1, block)
            return
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, stairs, facing='+z')
            w.put(x, y, z1, stairs, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(x0, y, z, stairs, facing='+x')
            w.put(x1, y, z, stairs, facing='-x')
        x0, x1, z0, z1, y = x0 + 1, x1 - 1, z0 + 1, z1 - 1, y + 1


def build_gatehouse(w, box, g, passage, walls, foot, floor, glass):
    """The gatehouse on the box (its body): see the module's docstring."""
    x0, x1, z0, z1 = box.x0, box.x1, box.z0, box.z1
    T, TT = g.tall - 1, g.tower_tall - 1
    tz0 = z0 - g.tower_out
    towers = [(x0, x0 + g.tower_wide - 1), (x1 - g.tower_wide + 1, x1)]
    g.cells['towers'] = [(a, b, tz0, z0) for a, b in towers]
    if g.foundation:
        for x in range(x0, x1 + 1):
            for z in range(tz0, z1 + 1):
                w.put(x, -1, z, g.foundation)

    def shell(a, b, c, d, top):
        for x, z in rim(a, b, c, d):
            w.fill(x, 0, z, x, top, z, walls)
        w.clear(a + 1, 0, c + 1, b - 1, top - 1, d - 1)
        w.fill(a, top, c, b, top, d, walls)
    shell(x0, x1, z0, z1, T)
    for top in g.floors_at:
        w.fill(x0 + 1, top - box.thick, z0 + 1, x1 - 1, top - 1, z1 - 1, floor)
    if foot:
        for x, z in rim(x0, x1, z0, z1):
            if w.get(x, 0, z) is not None and w.get(x, 0, z).name == walls:
                w.put(x, 0, z, foot)
    for a, b in towers:                                 # the towers, their slits on the front and the outer side
        shell(a, b, tz0, z0, TT)
        if foot:
            for x, z in rim(a, b, tz0, z0):
                if w.get(x, 0, z) is not None and w.get(x, 0, z).name == walls:
                    w.put(x, 0, z, foot)
        for y in g.slit_rows:
            for x, z in ((a + 1, tz0), (a if a == x0 else b, tz0 + 1)):
                for k in range(g.slit_tall):
                    w.remove(x, y + k, z)
    if g.walk_wide:                                     # the walk comes in through both side walls
        za = z0 + g.walk_from
        for x in (x0, x1):
            w.clear(x, g.walk_row, za, x, g.walk_row + DOORWAY - 1, za + g.walk_wide - 1)
    ax0 = x0 + (box.width - passage.wide) // 2 + passage.shift[0]
    ax1 = ax0 + passage.wide - 1
    g.cells['passage'] = (ax0, ax1)
    w.clear(ax0, 0, z0, ax1, passage.tall - 1, z1)
    for z in range(z0, z1 + 1):                         # the walls over its jambs, its whole depth
        for x in (ax0 - 1, ax1 + 1):
            w.put(x, passage.tall, z, walls)
    arch_faces(w, passage, ax0, ax1, ((z0, -1), (z1, 1)))
    if passage.portcullis:
        for x in range(ax0, ax1 + 1):
            w.put(x, passage.tall - 1, z0 + 1, 'iron_bars')
    xm = (ax0 + ax1) // 2
    mid = sorted({xm, ax0 + ax1 - xm})
    if g.window_tall:
        for z in (z0, z1):
            for x in (ax0 - 1, ax1 + 1):
                for k in range(g.window_tall):
                    w.put(x, g.window_row + k, z, glass, axis='x')
    if g.banner:
        colour, row = g.banner
        for x in mid:
            w.put(x, row, z0 - 1, colour + '_banner', wall='+z')
            w.put(x, row, z1 + 1, colour + '_banner', wall='-z')
    if g.machicolated:                                  # the body's top, then each tower's, then the roof
        for a, b, c, d, top in [(x0, x1, z0, z1, T)] + [(a, b, tz0, z0, TT) for a, b in towers]:
            machicolate(w, a, b, c, d, top, g.machicolated, walls)
        if g.hip:
            hip_roof(w, x0, x1, z0 + 1, z1, T + 1, g.hip)
    if g.railed:                                        # the body's top, then each tower's
        rail, post = g.rail, g.post or walls
        in_tower = {(x, z) for a, b in towers for x in range(a, b + 1) for z in range(tz0, z0 + 1)}
        railed_head(w, x0, x1, z0, z1, T, g.railed, walls, rail, post, POST_ROWS,
                    lamps=[(x0 - 1, z1 + 1), (x1 + 1, z1 + 1)], skip=in_tower)
        for a, b in towers:
            railed_head(w, a, b, tz0, z0, TT, g.railed, walls, rail, post, POST_ROWS)
