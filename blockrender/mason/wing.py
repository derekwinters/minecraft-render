"""The word `wing:`: a second, smaller box joined to one side.

`wing: right, 5 wide, 3 deep` joins a box to the right side of the house,
sticking out 5 blocks, 3 deep, its back wall in line with the box's: an
L-shaped plan. It shares the box's side wall (opened up inside, storey by
storey) and has the box's height, walls, corners and floor, and a roof of
the same style running out from the box. `1 storey` makes it lower than
a taller box; `shed on the wing` on the roof line gives a lower wing a
lean-to against the box's wall instead.
"""
import dataclasses
import re
from dataclasses import dataclass

from .box import Box
from .geometry import _lean_to
from .reading import FACING, _err, _phrases, _sizes
from .roof import _roof_on, crenellate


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


# ------------------------------------------------------------------ reading
def read_wing(src, n, value):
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


# ------------------------------------------------------------------ laying out
def check_wing_size(site, box, wing, fail):
    """A wing no deeper than the box, and room on the site for both."""
    wide = wing.wide if wing else 0
    if wing and wing.deep > box.depth:
        fail('wing', f'a wing can be as deep as the box ({box.depth}) but no deeper')
    if box.width + wide > site.width:
        fail('wing', f'the box and its wing ({box.width + wide} wide) do not fit '
                     f'on the site ({site.width} blocks)')


def join_wing(site, box, wing, fail):
    """The wing as a box of its own, beside the box's back corner, sharing
    its side wall; no more storeys than the box, and on the site."""
    if wing.storeys > box.storeys:
        fail('wing', f"a wing can have as many storeys as the box ({box.storeys}) but no more")
    wing.box = dataclasses.replace(box, width=wing.wide + 1, depth=wing.deep, z0=box.z1 - wing.deep + 1,
                                   x0=box.x1 if wing.right else box.x0 - wing.wide,
                                   storeys=wing.storeys or box.storeys, jetty=0)
    if not 0 <= wing.box.x0 <= wing.box.x1 < site.width:
        fail('wing', 'the wing runs off the site: move the box with at:')


# ------------------------------------------------------------------ building
def open_into_wing(w, box, wing):
    """The shared wall opened up, storey by storey, all but its corners."""
    shared = box.x1 if wing.right else box.x0
    for i in range(wing.box.storeys):
        w.clear(shared, box.storey_base(i), wing.box.z0 + 1,
                shared, box.storey_base(i) + box.height_of(i) - 1, wing.box.z1 - 1)


def build_wing_roof(src, n, w, box, wing, roof):
    """The wing's roof: the box's style, running out from the box and
    stopping at it; or, for a shed on the wing, a lean-to over the wing and
    a block past its walls, its high side against the box's wall just under
    the storey above, its low side over the wing's outer wall. The wing's
    walls stop under the lean-to, or go up to meet it."""
    b, out = wing.box, 1 if wing.right else -1
    if not roof.wing_shed:
        r = dataclasses.replace(roof)
        keep = (lambda x: x <= box.x1) if wing.right else (lambda x: x >= box.x0)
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
