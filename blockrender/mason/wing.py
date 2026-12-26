"""The word `wing:`: a second, smaller box joined to one side.

`wing: right, 5 wide, 3 deep` joins a box to the right side of the house,
sticking out 5 blocks, 3 deep, its back wall in line with the box's: an
L-shaped plan. It shares the box's side wall (opened up inside, storey by
storey) and has the box's height, walls, corners and floor, and a roof of
the same style running out from the box. `1 storey` makes it lower than
a taller box; `shed on the wing` on the roof line gives a lower wing a
lean-to against the box's wall instead.

`wing: back, 7 wide, 4 deep` is a cross wing: 7 wide along the box's back
wall, in its middle, sticking out 4 behind it, a T-shaped plan. Its roof
runs out from the box, so a gable's ridge crosses the box's ridge, and its
front gable stands on the shared wall, over the box's roof where it is
higher.
"""
import dataclasses
import re
from dataclasses import dataclass

from ..world import World
from .box import Box
from .geometry import _lean_to
from .reading import FACING, _err, _phrases, _place, _sizes
from .roof import _roof_on, crenellate

SIDES = ('left', 'right', 'back')   # where a wing joins the box


@dataclass
class Wing:
    """A second, smaller box joined to one side of the box, its back wall in
    line with the box's, sharing the box's side wall; or a cross wing out of
    the middle of the box's back wall, sharing a stretch of it."""
    side: str             # 'left', 'right' or 'back' (a cross wing)
    wide: int             # along x: how far a side wing sticks out; a cross wing's width
    deep: int             # along z: a side wing's depth; how far a cross wing sticks out
    storeys: int = 0      # fewer storeys than the box; 0 means as many
    tall: int = 0         # a cross wing's walls' own height; 0 means the box's
    box: Box | None = None   # the wing as a box (the shared wall included), set when built
    roof_y: int = 0       # y of its roof's ridge (a shed's high side), set when built
    shed_y: tuple = ()    # (low, high): y of a shed's outer and inner rows, set when built

    right = property(lambda self: self.side == 'right')
    cross = property(lambda self: self.side == 'back')   # out of the back wall, its roof crossing the box's
    joined = property(lambda self: {'left': 'right', 'right': 'left', 'back': 'front'}[self.side])   # its wall shared with the box

    def keep_out(self, box):
        """Where the box's roof stops for a cross wing -> keep_out(x, z): over
        the wing behind the shared wall, between its side walls."""
        b = self.box
        return lambda x, z: self.cross and b.height >= box.height and b.x0 <= x <= b.x1 and z > box.z1


# ------------------------------------------------------------------ reading
def read_wing(src, n, value):
    """'right, 5 wide, 3 deep, 1 storey' (any order; the storeys may be left
    out: as many as the box), or 'back, 7 wide, 4 deep, 11 tall' -> a Wing."""
    storeys, tall, rest, example = 0, 0, [], 'wing: right, 5 wide, 3 deep, 1 storey'
    for p in _phrases(value):
        t = re.fullmatch(r'(\d+)(?: blocks?)? (?:tall|high)', p)
        if t and tall:
            _err(src, n, f"'{p}' is extra: say how tall once, like 'wing: back, 7 wide, 4 deep, 11 tall'")
        if t:
            tall = int(t[1])
            continue
        if re.search(r'\b(roof|shed|lean-to|gable|hip|flat)\b', p):
            _err(src, n, "the wing's roof goes on the roof line, like 'roof: gable, oak, shed on the wing'")
        m = re.fullmatch(r'(\d+)[\s-]+(storey|story|stories|storeys)( tall| high)?', p)
        if not m and re.search(r'\b(storey|story|stories|storeys|floors?|lower)\b|\d+ (tall|high)', p):
            _err(src, n, f"a wing's storeys are as tall as the box's; for a lower wing, say how many "
                         f"storeys, like '{example}', or for a wing at the back, how tall its walls are, "
                         f"like 'wing: back, 7 wide, 4 deep, 11 tall'")
        if m and storeys:
            _err(src, n, f"'{p}' is extra: say how many storeys once, like '{example}'")
        if _place(p, ('front',)) == 'front':
            _err(src, n, "a wing goes on the left, the right or the back so far: write it like "
                         "'wing: back, 7 wide, 4 deep'")
        storeys, rest = (int(m[1]), rest) if m else (storeys, rest + [_place(p, SIDES)])
    if tall and 'back' not in rest:
        _err(src, n, f"a wing's storeys are as tall as the box's; for a lower wing, say how many storeys, "
                     f"like '{example}'. Only a wing at the back has walls of its own height so far")
    size, side = _sizes(src, n, ', '.join(rest), 'wing: right, 5 wide, 3 deep', ('wide', 'deep'), SIDES)
    return Wing(side, size['wide'], size['deep'], storeys, tall)


# ------------------------------------------------------------------ laying out
def check_wing_size(site, box, wing, fail):
    """A wing no deeper than the box (a cross wing no wider), and room on the
    site for both."""
    wide = wing.wide if wing and not wing.cross else 0
    if wing and wing.cross and not 3 <= wing.wide <= box.width:
        fail('wing', f'a wing at the back is 3 wide or more, and as wide as the box ({box.width}) but no wider')
    if wing and wing.cross and box.depth + wing.deep > site.depth:
        fail('wing', f'the box and its wing ({box.depth + wing.deep} deep) do not fit on the site ({site.depth} blocks)')
    if wing and not wing.cross and wing.deep > box.depth:
        fail('wing', f'a wing can be as deep as the box ({box.depth}) but no deeper')
    if box.width + wide > site.width:
        fail('wing', f'the box and its wing ({box.width + wide} wide) do not fit '
                     f'on the site ({site.width} blocks)')


def join_wing(site, box, wing, fail):
    """The wing as a box of its own, beside the box's back corner, sharing
    its side wall (a cross wing: behind the middle of its back wall, sharing
    that); no more storeys than the box, and on the site."""
    if wing.storeys > box.storeys:
        fail('wing', f"a wing can have as many storeys as the box ({box.storeys}) but no more")
    if wing.tall and (box.storeys > 1 or box.setback):
        fail('wing', "a wing of its own height goes on a house of one storey so far: leave out 'tall', "
                     "or say how many storeys")
    if wing.cross:
        wing.box = dataclasses.replace(box, width=wing.wide, depth=wing.deep + 1, z0=box.z1, height=wing.tall or box.height,
                                       x0=box.x0 + (box.width - wing.wide) // 2,
                                       storeys=wing.storeys or box.storeys, jetty=0)
    else:
        wing.box = dataclasses.replace(box, width=wing.wide + 1, depth=wing.deep, z0=box.z1 - wing.deep + 1,
                                       x0=box.x1 if wing.right else box.x0 - wing.wide,
                                       storeys=wing.storeys or box.storeys, jetty=0)
    if wing.box.z1 >= site.depth:
        fail('wing', 'the wing runs off the back of the site: move the box with at:')
    if not 0 <= wing.box.x0 <= wing.box.x1 < site.width:
        fail('wing', 'the wing runs off the site: move the box with at:')


# ------------------------------------------------------------------ building
def open_into_wing(w, box, wing):
    """The shared wall opened up, storey by storey, all but its corners."""
    if wing.cross:
        b = wing.box
        for i in range(b.storeys):
            w.clear(b.x0 + 1, box.storey_base(i), box.z1, b.x1 - 1,
                    box.storey_base(i) + min(box.height_of(i), b.height_of(i)) - 1, box.z1)
        return
    shared = box.x1 if wing.right else box.x0
    for i in range(wing.box.storeys):
        w.clear(shared, box.storey_base(i), wing.box.z0 + 1,
                shared, box.storey_base(i) + box.height_of(i) - 1, wing.box.z1 - 1)


def build_wing_roof(src, n, w, box, wing, roof):
    """The wing's roof: the box's style, running out from the box and
    stopping at it; or, for a shed on the wing, a lean-to over the wing and
    a block past its walls, its high side against the box's wall just under
    the storey above, its low side over the wing's outer wall. The wing's
    walls stop under the lean-to, or go up to meet it. A cross wing's
    roof runs back from the shared wall, its gable there standing over the
    box's roof wherever it is higher."""
    b, out = wing.box, 1 if wing.right else -1
    if wing.cross:
        if roof.wing_shed:
            _err(src, n, "a shed on the wing leans against a side wall so far: put the wing on the left or right")
        r, scratch = dataclasses.replace(roof), World()
        _roof_on(scratch, b, r, along_x=False if roof.style in ('gable', 'hip') else None,
                 keep_out=lambda x, z: z < box.z1)
        for (x, y, z), blk in scratch.items():          # over the box's roof on the shared wall
            w.put(x, y, z, blk.name, **blk.props)
        for x in range(b.x0, b.x1 + 1):                 # a taller wing's walls up through the box's roof
            for y in range(box.top + 1, b.top + 1):
                w.put(x, y, box.z1, b.corners_of(0) if x in (b.x0, b.x1) else b.walls_of(0))
        wing.roof_y = r.ridge_y
        if roof.crenellated:
            crenellate(w, b, r.ridge_y + 1, b.walls_of(b.storeys - 1), lambda x, z: z <= box.z1)
        return
    if not roof.wing_shed:
        r = dataclasses.replace(roof)
        keep = (lambda x, z: x <= box.x1) if wing.right else (lambda x, z: x >= box.x0)
        _roof_on(w, b, r, along_x=True, keep_out=keep)
        wing.roof_y = r.ridge_y
        if roof.crenellated:                            # its parapet's merlons; the box's wall has its own
            crenellate(w, b, r.ridge_y + 1, b.walls_of(b.storeys - 1), keep)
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
