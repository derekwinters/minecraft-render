"""The word `tower:` (or `turret:`): a square corner of the box rising higher.

`tower: front left, 3 wide, 3 storeys` takes the front-left 3 x 3 of the
box, its two outer walls the box's, and carries it up through the roof
to 3 storeys counted from the ground. Its storeys are built as the box's
are, it gets windows by the windows line, and a small hip roof of the
roof's block on top (`spire`: a spire of it). It must have more storeys than the box, leave 2
blocks of the box beside it, and stay clear of a corner chimney, the
wing's roof and a jetty.
"""
import dataclasses
import re
from dataclasses import dataclass

from .box import Box
from .geometry import _spread, _storey, _walls
from .reading import OUT, _err, _flag, _phrases, _sizes, _spot
from .roof import Roof, _roof_on, _spire_on, check_spire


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


def read_tower(src, n, value):
    """'front left, 3 wide, 3 storeys' (any order) -> a Tower."""
    example, where, storeys, rest = 'tower: front left, 3 wide, 3 storeys', None, 0, []
    spire, value = _flag(src, n, value, ('spire', 'with a spire', 'a spire', 'spire roof', 'cone', 'spired'))
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)[\s-]+(storey|story|stories|storeys)', p)
        if re.search(r'\b(above|higher|over|tall|high)\b', p) or m and storeys:
            _err(src, n, f"count the tower's storeys once, from the ground, like '{example}'")
        if _spot(p) and where:
            _err(src, n, f"'{p}' is extra: a tower stands in one corner, like '{example}'")
        where, storeys = (where or _spot(p), storeys) if _spot(p) else (where, int(m[1]) if m else storeys)
        rest += [] if _spot(p) or m else [p]
    if not where or ' ' not in where:
        _err(src, n, f"which corner? 'front left', 'front right', 'back left' or 'back right', like '{example}'")
    if not storeys:
        _err(src, n, f"how many storeys, counted from the ground? Write it like '{example}'")
    return Tower(where, _sizes(src, n, ', '.join(rest), example, ('wide',))[0]['wide'], storeys, spire=bool(spire))


def build_tower(src, n, w, box, tower, roof, windows, wing, ch):
    """A tower in a corner of the box: the box's roof cleared over it (and
    the overhang on its outer sides), then its storeys above the box's,
    each built as a storey of the box is, the first standing on a floor at
    the box's eaves; windows in its walls where the box's roof is not in
    front of them; and a hip roof of the box's roof block on top."""
    right, back, t = 'right' in tower.place, 'back' in tower.place, tower.wide
    if tower.storeys <= box.storeys:
        _err(src, n, f'a tower rises above the box: give it more storeys than the box ({box.storeys})')
    if not 3 <= t <= min(box.width, box.depth) - 2:
        _err(src, n, f'a tower is at least 3 wide and leaves 2 blocks of the box beside it: here 3 to '
                     f'{min(box.width, box.depth) - 2}')
    if box.jetty or box.upper:
        _err(src, n, f"a {'jettied house' if box.jetty else 'house with a half storey'} can't have a tower "
                     f"so far: leave out one or the other")
    if ch and ch.place == tower.place:
        _err(src, n, f'the chimney is in the {tower.place} corner: put the tower in another corner')
    tb = tower.box = dataclasses.replace(box, x0=box.x1 - t + 1 if right else box.x0, width=t, depth=t,
                                         z0=box.z1 - t + 1 if back else box.z0, storeys=tower.storeys)
    if wing and wing.right == right and wing.box.z0 - 1 <= tb.z1:
        _err(src, n, f"the wing's roof would run into the tower: put the tower in a front corner on that "
                     f"side, or make the wing less deep")
    y = (roof.ridge_y if roof else box.top) + 1
    w.clear(tb.x0 - (not right), box.top + 1, tb.z0 - (not back), tb.x1 + right, y, tb.z1 + back)
    for i in range(box.storeys, tower.storeys):
        _storey(w, tb, i)
    if roof and tb.top < roof.ridge_y:
        _err(src, n, f"the tower's top (y = {tb.top}) is under the roof's ridge (y = {roof.ridge_y}): "
                     f"give it more storeys")
    for s in range(box.storeys, tower.storeys) if windows else ():
        for name, cells, axis in _walls(tb, [], None):
            dx, dz = OUT[name]
            _spread(w, windows, s, name, cells, axis, tb.storey_base(s) + 1, lambda pane, rows:
                    any(w.get(x + dx, yy, z + dz) for x, z in pane for yy in rows))
    if tower.spire and not roof:
        _err(src, n, "a spire is made of the roof's block: add a 'roof:' line, like 'roof: gable, deepslate tiles'")
    if tower.spire:
        check_spire(tb, None, lambda _, msg: _err(src, n, msg), what='tower')
    if roof:
        r = Roof('spire' if tower.spire else 'hip', roof.block, steep=roof.steep)
        (_spire_on if tower.spire else _roof_on)(w, tb, r)
        tower.roof_y = r.ridge_y
