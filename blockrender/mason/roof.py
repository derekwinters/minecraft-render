"""The word `roof:`: a roof on top of the box.

`roof: gable, oak` builds a gable roof of oak stairs and slabs. The styles
are `gable` (two slopes and a ridge), `hip` (all four sides slope), `shed`
(one slope, high at the back) and `flat` (one layer of slabs). All four
follow one rule: rings, or rows from front to back, of stairs climbing
one block per block inward from a one-block overhang, the walls filled up
to meet them. On the same line: `steep` climbs twice as fast, `parapet`
puts a low wall round a flat roof, `ridge front to back` turns a gable to
face the front, and `shed on the wing` gives a lower wing a lean-to.
"""
import difflib
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .reading import _err, _flag, _no_stray_not, _hint, _parts, _phrases, _stair_block

ROOF_STYLES = ('gable', 'hip', 'shed', 'flat')
STEEP = ('steep', 'steeply pitched')   # the mark, and its other name
ROOF_SAME_AS = {'hipped': 'hip', 'lean-to': 'shed', 'lean to': 'shed'}   # other names for a style


@dataclass
class Roof:
    style: str            # 'gable', 'hip', 'shed' or 'flat'
    block: str | None     # a stairs block; None until the theme gives it, when the file names none
    ridge_y: int = 0      # y of the top roof layer (a shed's back edge), set when built
    ridge_along: str = '' # 'x' or 'z', set when built
    parapet: bool = False # a flat roof's edge: a ring of wall in place of the overhang
    steep: bool | None = None   # climbs twice as fast, full blocks under the stairs; None: as the theme says
    ridge: str = ''       # 'x' (side to side) or 'z' (front to back) when the file says; '' means the longer side
    wing_shed: bool = False   # the wing gets a lean-to against the box's wall, not the box's style


# ------------------------------------------------------------------ reading
def read_roof(src, n, value):
    """'gable, oak' (either order; the block may be left out) -> a Roof. A
    shed may say which side is high ('shed, high at the back'), a flat roof
    may have a parapet ('flat, oak, parapet'), a sloping one may be steep,
    and a gable or hip may say which way its ridge runs ('ridge front to back')."""
    def style(p):
        p = ROOF_SAME_AS.get(p, p)
        if p not in ROOF_STYLES and difflib.get_close_matches(p, ROOF_STYLES, n=1, cutoff=0.75):
            _err(src, n, f"unknown roof style '{p}'.{_hint(p, ROOF_STYLES)}")
        return p if p in ROOF_STYLES else None
    wing_shed, value = _flag(src, n, value, ('shed on the wing', 'shed over the wing', 'lean-to on the wing'))
    parapet, value = _flag(src, n, value, ('parapet', 'with a parapet'))
    steep, value = _flag(src, n, value, STEEP)
    _no_stray_not(src, n, value, ['steep', 'parapet', 'shed on the wing'])
    parts, high, ridge = [], None, ''
    for p in _phrases(value):
        m = re.fullmatch(r'(?:high|rising) (?:at|to) (?:the )?(front|back|left|right)', p)
        r = re.fullmatch(r'(?:the )?ridge (?:runs )?(?:from )?(front to back|back to front|side to side|'
                         r'left to right|right to left)', p.replace('-', ' '))
        if not r and re.match(r'(the )?ridge\b', p):
            _err(src, n, "say which way the ridge runs: 'ridge front to back' or 'ridge side to side'")
        if m and m[1] != 'back':
            _err(src, n, "a shed roof can only be high at the back so far: write 'high at the back'")
        high = high or bool(m)
        if r:
            ridge = 'z' if 'front' in r[1] else 'x'
        elif not m:
            parts.append(p)
    kind, block = _parts(src, n, ', '.join(parts), style, 'roof: gable, oak')
    if kind is None:
        _err(src, n, "which roof for the house? Write it like 'roof: gable, oak, shed on the wing'" if wing_shed
             else f"which roof? Roof styles: {', '.join(ROOF_STYLES)}.")
    if high and kind != 'shed':
        _err(src, n, f"only a shed roof has a high side; a {kind} roof is the same height all round")
    if parapet and kind != 'flat':
        _err(src, n, f"only a flat roof has a parapet; a {kind} roof sheds its rain over the eaves")
    if steep and kind == 'flat':
        _err(src, n, "a flat roof doesn't slope: leave out 'steep'")
    if ridge and kind in ('shed', 'flat'):
        _err(src, n, f"a {kind} roof has no ridge" + (": it is high at the back" if kind == 'shed' else '')
             + "; only a gable or hip roof says which way its ridge runs")
    return Roof(kind, block and roof_block(src, n, block), parapet=bool(parapet), steep=steep, ridge=ridge,
                wing_shed=bool(wing_shed))


def roof_block(src, n, block):
    """A roof's block in plain words ('oak', 'deepslate tiles') -> its stairs
    block; the game must have slabs of it too."""
    stairs = _stair_block(src, n, block)
    if stairs.replace('_stairs', '_slab') not in PALETTE:     # every style needs both
        both = [k[:-7] for k in PALETTE if k.endswith('_stairs') and k[:-7] + '_slab' in PALETTE]
        same = [k for k in both if k.startswith(stairs[:-7] + '_')]   # 'stone' -> 'stone brick'
        _err(src, n, f"there are no slabs of '{block}': a roof is made of stairs and slabs."
                     f"{_hint(stairs[:-7], same or both).replace('_', ' ')}")
    return stairs


# ------------------------------------------------------------------ building
def _roof_on(w, box, roof, keep_out=lambda x: False, along_x=None):
    """Any roof style, by one rule: rings (or, for a shed or flat roof,
    rows from front to back) of stairs that climb one block per block
    inward, from a one-block overhang (none with a parapet, whose edge row
    is the walls' block). A shed climbs one block for every two, stairs
    and slabs in turn; a flat roof doesn't climb and is all slabs; an odd
    gable or hip span gets slabs on the ridge. Wherever a row passes over
    a wall, the wall is filled up to it. Nothing goes in a column x where
    keep_out(x), and along_x=True runs the ridge along x whatever the
    box's shape (a wing's roof runs out from the box and stops at it)."""
    if along_x is None:                                 # as the file says, else along the longer side
        along_x = roof.style in ('shed', 'flat') or roof.ridge == 'x' or not roof.ridge and box.width >= box.depth
    roof.ridge_along = 'x' if along_x else 'z'
    # u runs along the ridge, v across it (from the low front side up).
    u0, u1 = (box.x0, box.x1) if along_x else (box.z0, box.z1)
    v0, v1 = (box.z0, box.z1) if along_x else (box.x0, box.x1)
    up, down, right, left = ('+z', '-z', '+x', '-x') if along_x else ('+x', '-x', '+z', '-z')
    hip, shed, flat = roof.style == 'hip', roof.style == 'shed', roof.style == 'flat'
    one_way = shed or flat                              # rows from front to back, no ridge
    cap = roof.block.replace('_stairs', '_slab')        # on the ridge, a flat roof, a shed's half rows

    def at(u, y, v):
        return (u, y, v) if along_x else (v, y, u)

    def put(u, y, v, name, **props):
        if keep_out(at(u, y, v)[0]):
            return
        on_wall = (u in (u0, u1) and v0 <= v <= v1) or (v in (v0, v1) and u0 <= u <= u1)
        if roof.parapet and on_wall:                    # the walls go on up one block
            name, props = box.walls_of(box.storeys - 1), {}
        w.put(*at(u, y, v), name, **props)
        if on_wall:
            for yy in range(box.top + 1, y):            # the wall under it, filled up round a window
                if not w.get(*at(u, yy, v)):
                    w.put(*at(u, yy, v), box.walls_of(box.storeys - 1))

    eave = not roof.parapet                             # the overhang
    ulo, uhi, vlo, vhi, k = u0 - eave, u1 + eave, v0 - eave, v1 + eave, 0
    full = {s: b for b, s in STAIRS_FOR.items()}.get(roof.block, roof.block)   # under a steep roof's stairs

    def rise(k):                                        # row k's height: a shed climbs half as fast,
        return (k * (1 + roof.steep) + shed) // (1 + shed)   # a steep roof twice as fast

    while vlo <= vhi and ulo <= uhi:
        y = box.top + (1 if flat else rise(k))
        under = range(box.top + 1 + rise(max(k - 1, 0)), y)   # filled with full blocks, up from the row below
        row = [(u, vlo, None if flat or rise(k) == rise(k + 1) else up) for u in range(ulo, uhi + 1)]   # level: slabs
        if vlo == vhi and not one_way:                  # the ridge: a slab
            row = [(u, vlo, None) for u in range(ulo, uhi + 1)]
        elif not one_way:
            row += [(u, vhi, down) for u in range(ulo, uhi + 1)]
        if hip and vlo < vhi:                           # the sloping ends
            row += [(u, v, f) for u, f in ((ulo, right), (uhi, left)) for v in range(vlo + 1, vhi)]
        for u, v, facing in row:
            put(u, y, v, cap) if facing is None else put(u, y, v, roof.block, facing=facing)
            for yy in under:
                put(u, yy, v, full)
        roof.ridge_y = y
        vlo, vhi, k = vlo + 1, vhi - (not one_way), k + 1
        ulo, uhi = ulo + hip, uhi - hip


def build_roof(w, box, roof):
    """The roof on the box's top storey (a jettied one's, as far out as it sticks)."""
    _roof_on(w, box.storey_box(box.storeys - 1), roof)
