"""The word `tiers:`: a storey's walls of their own.

    tiers:
      - storey 2, deepslate bricks at the foot
      - storey 3, deepslate bricks, 2 thick, iron block bands at rows 1 and 4,
        iron block corners up to the merlons, polished deepslate lid over the walls

Each line names a storey (counted from 1, the ground storey) and what its
walls have that the others' don't: their block (from the storey's floor up;
the floor's rows under it stay the storey below's), a foot (`deepslate
bricks at the foot`, `2 high`), a thickness inward from the face (`2
thick`: the room inside smaller, the furniture counted from its walls'
inside face), bands of a block round the face at rows counted up from the
storey's floor (`iron block bands at rows 1 and 4`), posts of a block up
its corners from its floor to the top of the parapet over it (`iron block
corners up to the merlons`; a strap of iron round a strongbox's edges),
and the floor under the roof laid over the walls too, of its own block
(`polished deepslate lid over the walls`: a stone lid on a box, the
parapet on its edge). Most useful on storeys set back, where each tier is
a block of its own: a battered hall, a bunk tier and an iron-banded kit
room on top.
"""
import re
from dataclasses import dataclass, field

from .reading import _block, _err, _phrases

EXAMPLE = 'tiers: storey 3, deepslate bricks, 2 thick, iron block bands at rows 1 and 4'


@dataclass
class Tier:
    """What one storey's walls have of their own."""
    storey: int                   # from 0, the ground storey
    block: str = ''               # its walls' block, from its floor up; '' the house's
    foot: str = ''                # its walls' bottom rows of this block; '' none
    foot_rows: int = 1
    thick: int = 0                # its walls' thickness, inward from the face; 0 the house's
    bands: list = field(default_factory=list)   # [(block, row up from its floor)]
    corners: str = ''             # posts of this block up its corners to the top of the parapet over it
    lid: str = ''                 # the floor under the roof over its walls too, of this block


def read_tiers(src, n, value):
    """'storey 3, deepslate bricks, 2 thick, ...' (or a YAML list of such
    lines, joined by ';') -> {storey from 0: Tier}."""
    out = {}
    for line in [v for v in str(value).split(';') if v.strip()]:
        line = re.sub(r'(rows?) ((?:\d+(?:, | and ))*\d+)',
                      lambda m: f"{m[1]} {'+'.join(re.findall(r'[0-9]+', m[2]))}", line)
        t = None
        for p in _phrases(line):
            if m := re.fullmatch(r'(?:on )?(?:the )?storey (\d+)', p):
                if t is not None:
                    _err(src, n, f"'{p}': one storey a line, like '{EXAMPLE}'")
                k = int(m[1])
                if k < 1:
                    _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
                if k - 1 in out:
                    _err(src, n, f"storey {k} is said twice: say each storey's walls once")
                t = Tier(k - 1)
                continue
            if t is None:
                _err(src, n, f"'{p}': say which storey first, like '{EXAMPLE}'; a set-back goes on the storeys line, "
                             f"like 'storeys: 3, set back 2'")
            if m := re.fullmatch(r'(.+?) (?:(\d+) high )?at the (?:foot|bottom)(?: (\d+) high)?', p):
                t.foot, t.foot_rows = _block(src, n, m[1]), int(m[2] or m[3] or 1)
            elif m := re.fullmatch(r'(\d+)(?: blocks?)? thick', p):
                t.thick = int(m[1])
                if not 1 <= t.thick <= 3:
                    _err(src, n, f"'{p}': a tier's walls are 1 to 3 thick")
            elif m := re.fullmatch(r'(.+?) bands? at rows? ([\d+]+)', p):
                b = _block(src, n, m[1])
                t.bands += [(b, int(r)) for r in m[2].split('+')]
            elif m := re.fullmatch(r'(.+?) corners? (?:up )?to the (?:merlons|top|parapet)', p):
                t.corners = _block(src, n, m[1])
            elif m := re.fullmatch(r'(.+?) lid over the walls', p):
                t.lid = _block(src, n, m[1])
            elif t.block:
                _err(src, n, f"'{p}': what is it? A tier's walls take a block, a foot ('deepslate bricks at the "
                             f"foot'), '2 thick', bands ('iron block bands at rows 1 and 4'), corners ('iron block "
                             f"corners up to the merlons') and a lid ('polished deepslate lid over the walls'), "
                             f"like '{EXAMPLE}'")
            else:
                t.block = _block(src, n, p)
        if t is None:
            _err(src, n, f"say which storey, like '{EXAMPLE}'")
        out[t.storey] = t
    return out


def check_tiers(box, tiers, fail):
    """Each storey said is one the house has; a lid over the walls is the top one's, with a floor under the roof."""
    for k, t in tiers.items():
        if k >= box.storeys:
            fail('tiers', f"there is no storey {k + 1}: the house has {box.storeys}")
        if t.lid and (k != box.storeys - 1 or not box.lid):
            fail('tiers', "a lid over the walls is the floor under the roof, over the top storey: say it on the top "
                          "storey, with 'floor: ..., under the roof'")
        if t.thick and 2 * t.thick >= min(box.storey_box(k).width, box.storey_box(k).depth) - 1:
            fail('tiers', f"walls {t.thick} thick leave storey {k + 1} no room inside: make them thinner")


def build_tier_walls(w, box):
    """After the shell: each tier's foot and its walls thickened inward."""
    for k, t in sorted(box.tiers.items()):
        b, y0 = box.storey_box(k), box.storey_base(k)
        y1 = y0 + box.height_of(k) - 1
        if t.foot:
            for y in range(y0, min(y0 + t.foot_rows, y1 + 1)):
                for x, z in _ring(b, 0):
                    w.put(x, y, z, t.foot)
        for d in range(1, t.thick):
            for x, z in _ring(b, d):
                for y in range(y0, y1 + 1):
                    w.put(x, y, z, t.block or box.walls_of(k))


def dress_tiers(w, box, roof_top):
    """Last, over the walls: each tier's bands, its lid over the walls, and
    its corner posts up to `roof_top` (the top of the parapet over the top
    storey; over a lower tier, its terrace's parapet)."""
    for k, t in sorted(box.tiers.items()):
        b, y0 = box.storey_box(k), box.storey_base(k)
        for block, row in t.bands:
            for x, z in _ring(b, 0):
                w.put(x, y0 + row, z, block)
        if t.lid:
            ly = box.storey_base(k) + box.height_of(k)
            for y in range(ly, ly + box.thick):
                for x in range(b.x0, b.x1 + 1):
                    for z in range(b.z0, b.z1 + 1):
                        w.put(x, y, z, t.lid)
        if t.corners:
            top = roof_top if k == box.storeys - 1 else box.storey_base(k + 1) + 1
            for x in (b.x0, b.x1):
                for z in (b.z0, b.z1):
                    for y in range(y0, top + 1):
                        w.put(x, y, z, t.corners)


def thick_of(box, k):
    """Storey k's walls' thickness: its tier's, else the house's."""
    t = box.tiers.get(k)
    return t.thick if t and t.thick else box.wall_thick


def _ring(b, d):
    """The cells d in from box b's edge, round it."""
    x0, x1, z0, z1 = b.x0 + d, b.x1 - d, b.z0 + d, b.z1 - d
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]
