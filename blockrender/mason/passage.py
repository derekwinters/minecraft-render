"""The word `passage:`: a gate passage through a wall run or a box.

`passage: 4 wide, 4 tall` opens a way through, front to back, in the
middle of the front: through a wall run's thickness (and a tower standing
there), the walk carried over it on the wall; through a box's ground
storey, its front and back walls opened, the room between the gate hall.
`arched` steps the opening's top corners in with upside-down stairs of
the walls' block on both faces, and `portcullis` hangs a row of iron bars
across its top row a block in from the front (raised). `2 left of the
middle` moves it along the wall; on a wall round a square, `back`,
`left` or `right` puts it in that side's middle instead.
"""
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _flag, _move, _no_stray_not, _phrases, _place

EXAMPLE = 'passage: 4 wide, 4 tall, arched, portcullis'
PORTCULLIS = 'iron_bars'  # a raised portcullis's block
ARCHED = ('arched', 'pointed', 'with an arch')


@dataclass
class Passage:
    wide: int             # across the way
    tall: int             # rows from the ground
    side: str = 'front'   # the side it opens on: front, or on a wall round a square any side
    shift: tuple = (0, 0) # (dx, dz) along the wall from its middle
    arched: bool = False  # its top corners stepped in on both faces
    portcullis: bool = False   # iron bars across its top row, a block in from the front
    cells: list = None    # (x, z) of each column it opens, set when built
    voussoirs: str = ''   # an arch of this block round it on both faces (gatehouse.build_arch); '' none
    keystones: str = ''   # in the arch's top, its middle
    springers: str = ''   # stairs of this block in the opening's top corners
    teeth: str = ''       # between the springers
    torches: str = ''     # 'both': a torch either side on both faces, 'front': on the front only


def read_passage(src, n, value):
    """'4 wide, 4 tall, arched, portcullis, 2 left of the middle' (any order) -> a Passage."""
    arched, value = _flag(src, n, value, ARCHED)
    portcullis, value = _flag(src, n, value, ('portcullis', 'with a portcullis', 'a portcullis'))
    _no_stray_not(src, n, value, ['arched', 'portcullis'])
    size, side, shift, arch = {}, 'front', (0, 0), {}
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(wide|tall|high)', p)
        a = re.fullmatch(r'(.+?) (voussoirs|keystones?|springers|teeth)', p)
        t = re.fullmatch(r'torches either side(?: (in front|on both faces))?', p)
        if a:
            arch[{'keystone': 'keystones'}.get(a[2], a[2])] = _block(src, n, a[1])
        elif t:
            arch['torches'] = 'front' if t[1] == 'in front' else 'both'
        elif m:
            word = 'tall' if m[2] == 'high' else m[2]
            if word in size or not int(m[1]):
                _err(src, n, f"'{p}': say the passage's width and height once, like '{EXAMPLE}'")
            size[word] = int(m[1])
        elif _move(p):
            shift = _move(p)
        elif _place(p, ('front', 'back', 'left', 'right')) in ('front', 'back', 'left', 'right'):
            side = _place(p, ('front', 'back', 'left', 'right'))
        elif p in ('through', 'front to back', 'through the wall', 'through the middle'):
            continue
        else:
            _err(src, n, f"'{p}' is not part of a passage: write it like '{EXAMPLE}'")
    if 'wide' not in size or 'tall' not in size:
        _err(src, n, f"say how wide and how tall the passage is, like '{EXAMPLE}'")
    if arched and (size['wide'] < 2 or size['tall'] < 2):
        _err(src, n, "an arched passage is at least 2 wide and 2 tall")
    if arch and arched:
        _err(src, n, "an arch of voussoirs frames the passage in place of 'arched': keep one")
    return Passage(size['wide'], size['tall'], side, shift, bool(arched), bool(portcullis), **arch)


def columns(box, passage, near, far):
    """The passage's columns -> [(along, across)] as (x, z) from the front
    face at `near` back to `far` (a side's: x from the outside in)."""
    p = passage
    if p.side in ('front', 'back'):
        x0 = box.x0 + (box.width - p.wide) // 2 + p.shift[0]
        return [(x, z) for x in range(x0, x0 + p.wide) for z in range(min(near, far), max(near, far) + 1)]
    z0 = box.z0 + (box.depth - p.wide) // 2 + p.shift[1]
    return [(x, z) for z in range(z0, z0 + p.wide) for x in range(min(near, far), max(near, far) + 1)]


def check_passage(box, passage, fail, run=None):
    """It fits along its wall and under the wall's top (or the storey's)."""
    p = passage
    along = box.width if p.side in ('front', 'back') else box.depth
    if p.side != 'front' and not (run and run.ring):
        fail('passage', "a passage goes through the front so far (round a square, any side): leave out the side")
    start = (along - p.wide) // 2 + (p.shift[0] if p.side in ('front', 'back') else p.shift[1])
    if start < 1 or start + p.wide > along - 1:
        fail('passage', f"the passage runs off its wall: keep it within the {along} blocks along it, a block of "
                        f"wall each side")
    room = run.height - 1 if run else box.height_of(0)
    if p.tall > room:
        fail('passage', f"the passage is at most {room} tall here, under the "
                        f"{'walk' if run else 'floor over the ground storey'}")


def build_passage(w, box, passage, walls, near, far, ways):
    """Open the passage's columns from `near` (the field face, or as far
    out as a tower stands) to `far` (the inner face): a wall run's every
    block there, a box's front and back walls; then the arch's corners on
    both faces and the portcullis a block in from the front."""
    p = passage
    cols = columns(box, p, near, far)
    p.cells = cols
    for x, z in cols:
        if ways(x, z):
            w.clear(x, box.base, z, x, box.base + p.tall - 1, z)
    along = sorted({c[0] if p.side in ('front', 'back') else c[1] for c in cols})
    stairs = STAIRS_FOR.get(walls, walls + '_stairs')
    y = box.base + p.tall - 1
    sign = 1 if far > near else -1

    def at(a, d):                                      # (along, depth) -> (x, z)
        return (a, d) if p.side in ('front', 'back') else (d, a)
    for d in (near, far) if p.arched else ():
        for a, inward in ((along[0], 1), (along[-1], -1)):
            x, z = at(a, d)
            facing = ('+x' if inward > 0 else '-x') if p.side in ('front', 'back') else ('+z' if inward > 0 else '-z')
            w.put(x, y, z, stairs if stairs in PALETTE else walls,
                  **({'facing': facing, 'half': 'top'} if stairs in PALETTE else {}))
    if p.voussoirs or p.keystones or p.springers or p.teeth or p.torches:   # an arch on both faces
        from .gatehouse import arch_faces
        arch_faces(w, p, along[0], along[-1], ((near, -sign), (far, sign)))
    if p.portcullis:
        lo, hi = (along[1], along[-2]) if p.arched else (along[0], along[-1])
        for a in range(lo, hi + 1):
            x, z = at(a, near + sign)
            w.put(x, y, z, PORTCULLIS)
