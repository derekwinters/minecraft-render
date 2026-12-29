"""A wall run's field face, its gap and its railed towers: the castle
curtain's dressing (wallrun.py builds the wall and its walk).

`field face:` dresses the run's outside, the field face, run by run
between its towers (and a gap):

    field face: cobblestone foundation, plinth 1 high,
                polished diorite band over the foot,
                deepslate brick buttresses under the lantern posts,
                polished diorite quoins over the band,
                polished diorite where the buttresses meet the corbels,
                slits 3 tall in every bay over the band, slits 2 deep,
                chiseled stone brick slit heads

- `cobblestone foundation`: a row of that block under the ground (y -1)
  under the wall and everything on its face that stands on the ground;
- `plinth 1 high`: the foot's block a block out of the face, that many
  rows, no stair on it (`stair on the plinth`: a stair of the foot's block
  on it, facing the wall; `stone brick stair on the plinth` of that block), stopping a block short of each run's ends
  and of each tower (`plinth 1 high to the ends`: on to the run's own
  ends, for a stretch cut from a longer wall; `to the left end`, `to the
  right end` one of them);
- `polished diorite band over the foot`: the face's row over the foot
  that block, flush;
- `deepslate brick buttresses under the lantern posts`: a buttress under
  each lantern post of the walk's rail (`lantern posts every 10`) that
  stands at least a block in from its run's ends: a block out from the
  foot up to the corbels, solid, and 2 out for its lowest 2 rows, a
  stair of its block on that, the foot's block in the bottom row of
  both; `polished diorite quoins over the band` sets that block in the
  buttress's front and in the face either side of it in the row over
  the band, and `polished diorite where the buttresses meet the corbels`
  makes the corbel over each buttress a full block of it;
- `slits 3 tall in every bay over the band`: a slit a block wide, that
  many rows from the row over the band, midway between each two
  buttresses of a run and in the middle of each end bay at least 3
  wide (from the run's end to its first buttress), or `slits 3 tall at 7
  and 26 over the band` at those columns, counted from the run's left
  end; `slits 2 deep` cuts
  it that far into the wall, `chiseled stone brick slit heads` a block
  of that over each.

`gap: 12 wide, 8 right of the middle` leaves that many columns of the
front out of the wall from the foundation up, for a gatehouse to stand
in: the runs either side end there.

A tower on the run said `railed on polished diorite corbels` is a
castle's railed tower in place of a crenellated one (railed_tower): a
hollow shell `13 tall` with `floors at 7 and 12` (the floors' tops, the
floor line's thickness under each) and a deck in its top row, the walk
going through by doorways in the walk's middle rows; on its top a corbel
course of that block a block out, a parapet of the walls on it and the
walk's rail on that, a post of the walk's post block at each corner and
on it a lantern post (two of the rail and a lantern), its foot the post
block too; a curtain lantern right under its corbels gives way to the
rail. And, each when said:

- `skirt of smooth stone`: a block of it and a slab on that round its
  foot, a block out, where the wall leaves room and outside the wall's
  yard (its foundation then a block out too);
- `polished diorite band level with the corbels`: its walls' row level
  with the walk's corbels that block;
- `slits 2 tall at rows 2 and 8` in the middle of each face outside the
  wall, through, `polished diorite sills` a block of that under each;
- `ladder in the front right corner on the front wall`: inside, up
  through every floor to the deck (`... from the first floor`: from the
  first floor's top up, the floor under it solid);
- `door in the inner corner facing right`: a door in the corner nearest
  the yard, opening that way, the wall behind it opened into the tower;
  `door double on the ward side`: a pair in the middle of the face toward
  the yard; `chiseled stone brick lintel` a block over each;
- `walk doors framed in polished diorite`: a jamb on the field side of
  each walk doorway and a head over it and the doorway;
- `red banner on the field face at row 9`: in the middle of its outer face
  (`left of the middle` on an even face: the left one of its two middle
  blocks);
- `cobblestone at the foot`: its walls' bottom row that block.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _move, _phrases

FIELD_FACE = ('field face: cobblestone foundation, plinth 1 high, polished diorite band over the foot, '
              'deepslate brick buttresses under the lantern posts, slits 3 tall in every bay over the band')
GAP = 'gap: 12 wide, 8 right of the middle'
BUTTRESS_FOOT = 2         # rows of a buttress's second step, 2 out: the foot's block, then a stair
DIRS = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
INV = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
GROUND = ('grass_block', 'dirt')   # the site's own ground under y 0
WAYS = {'right': '+x', 'left': '-x', 'front': '-z', 'back': '+z'}   # a door's facing, as the site's sides


@dataclass
class FieldFace:
    """What dresses a wall run's field face (all optional)."""
    foundation: str = ''      # a row under the ground under the wall and its face's foot
    plinth: int = 0           # rows of the foot's block a block out of the face, no stair; 0 none
    band: str = ''            # the face's row over the foot, flush
    buttresses: str = ''      # under the walk's lantern posts, of this block
    quoins: str = ''          # in the buttress's front and the face either side, the row over the band
    join: str = ''            # the corbel over each buttress a full block of this
    slits: int = 0            # rows of a slit in every bay; 0 none
    slit_deep: int = 1        # into the wall
    slit_head: str = ''       # a block over each slit
    plinth_ends: tuple = ()   # the run's ends the plinth runs on to ('left', 'right'): a stretch cut from a longer wall
    slit_at: tuple = ()       # slits at these columns, counted from the run's left end, in place of every bay
    plinth_stair: str = ''    # a stair of this block on the plinth, facing the wall ('foot': the foot's)


@dataclass
class Gap:
    """Columns of a wall run's side left out of it (a gatehouse's room)."""
    wide: int
    side: str = 'front'
    shift: tuple = (0, 0)
    cells: set = field(default_factory=set)   # (x, z) left out, set when laid out


def read_field_face(src, n, value):
    """'cobblestone foundation, plinth 1 high, polished diorite band over the foot, ...' -> a FieldFace."""
    f = FieldFace()
    value = re.sub(r'(slits \d+ (?:tall|high) at )(\d+(?:(?:, | and )\d+)*)( over the band)',
                   lambda m: m[1] + '+'.join(re.split(r', | and ', m[2])) + m[3], value)   # one part, its places
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:on )?(?:an? )?(.+?) foundation', p):
            f.foundation = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:a )?plinth (\d+)(?: rows?)? (?:high|tall)(?: to the (ends|left end|right end))?', p):
            f.plinth = int(m[1])
            f.plinth_ends = ('left', 'right') if m[2] == 'ends' else (m[2].split()[0],) if m[2] else ()
        elif m := re.fullmatch(r'(?:an? )?(?:(.+?) )?stairs? on (?:the|its) plinth', p):
            f.plinth_stair = _block(src, n, m[1]) if m[1] else 'foot'
        elif m := re.fullmatch(r'(?:an? )?(.+?) band over the foot', p):
            f.band = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) buttress(?:es)? under the lantern posts', p):
            f.buttresses = _block(src, n, m[1])
        elif m := re.fullmatch(r'(?:long )?(.+?) quoins? over the band', p):
            f.quoins = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) where the buttress(?:es)? meets? the corbels', p):
            f.join = _block(src, n, m[1])
        elif m := re.fullmatch(r'slits (\d+) (?:tall|high) in every bay over the band', p):
            f.slits = int(m[1])
        elif m := re.fullmatch(r'slits (\d+) (?:tall|high) at (\d+(?:\+\d+)*) over the band', p):
            f.slits, f.slit_at = int(m[1]), tuple(int(v) for v in m[2].split('+'))
        elif m := re.fullmatch(r'slits (\d+) deep', p):
            f.slit_deep = int(m[1])
        elif m := re.fullmatch(r'(.+?) slit heads', p):
            f.slit_head = _block(src, n, m[1])
        else:
            _err(src, n, f"'{p}' is not part of a field face: write it like '{FIELD_FACE}'")
    if (f.quoins or f.join) and not f.buttresses:
        _err(src, n, "the quoins and the joins are the buttresses': add 'deepslate brick buttresses under the "
                     "lantern posts'")
    if (f.slit_deep > 1 or f.slit_head) and not f.slits:
        _err(src, n, "how deep the slits go and their heads go with the slits: add 'slits 3 tall in every bay over "
                     "the band'")
    if f.plinth_stair and not f.plinth:
        _err(src, n, "the stair stands on the plinth: add 'plinth 1 high'")
    if f.slits and not f.band:
        _err(src, n, "the slits start over the band: add 'polished diorite band over the foot'")
    return f


def read_gap(src, n, value):
    """'12 wide, 8 right of the middle' -> a Gap in the front."""
    wide, shift, side = 0, (0, 0), 'front'
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? wide', p):
            wide = int(m[1])
        elif _move(p):
            shift = _move(p)
        elif p in ('front', 'in the front', 'at the front'):
            side = 'front'
        else:
            _err(src, n, f"'{p}' is not part of a gap: write it like '{GAP}'")
    if wide < 1:
        _err(src, n, f"say how wide the gap is, like '{GAP}'")
    return Gap(wide, side, shift)


# ------------------------------------------------------------------ laying out
def sides(box, run):
    """[(side, [(x, z) of the field face along it], (dx, dz) inward)]."""
    out = [('front', [(x, box.z0) for x in range(box.x0, box.x1 + 1)], (0, 1))]
    if run.ring:
        out += [('back', [(x, box.z1) for x in range(box.x0, box.x1 + 1)], (0, -1)),
                ('left', [(box.x0, z) for z in range(box.z0, box.z1 + 1)], (1, 0)),
                ('right', [(box.x1, z) for z in range(box.z0, box.z1 + 1)], (-1, 0))]
    return out


def lay_out_gap(box, run, gap, fail):
    """The gap's columns, its whole depth through the wall."""
    start = (box.width - gap.wide) // 2 + gap.shift[0]
    if start < 1 or start + gap.wide > box.width - 1:
        fail('gap', f"the gap runs off its wall: keep it within the {box.width} blocks along it, a block of wall "
                    f"each side")
    gap.cells = {(box.x0 + start + i, box.z0 + d) for i in range(gap.wide) for d in range(run.thick)}


def segments(box, run, towers, gap):
    """Each side's runs of wall between its towers and the gap ->
    [(side, [(x, z) of the field face], (dx, dz) inward)], a side's runs
    in order along it."""
    out = []
    for side, face, (ix, iz) in sides(box, run):
        seg = []
        for x, z in face:
            wx, wz = x + ix, z + iz                     # its walk's first row decides
            if any(tb.x0 <= wx <= tb.x1 and tb.z0 <= wz <= tb.z1 for tb, _ in towers) or \
                    gap and (wx, wz) in gap.cells:
                if seg:
                    out.append((side, seg, (ix, iz)))
                seg = []
                continue
            seg.append((x, z))
        if seg:
            out.append((side, seg, (ix, iz)))
    return out


def along(box, side, x, z, walk):
    """How far along its side a column is, from where the walk's posts are
    counted (with no walk, from the side's start)."""
    if walk is None:
        return x - box.x0 if side in ('front', 'back') else z - box.z0
    if side in ('front', 'back'):
        return x - box.x0 - walk.start
    return z - box.z0 - (walk.start_side if walk.start_side is not None else walk.start)


def buttress_columns(box, side, seg, walk):
    """The run's columns under a lantern post, a block in from its ends."""
    if not walk or not walk.lanterns:
        return []
    return [c for c in seg[1:-1] if along(box, side, *c, walk) % walk.lanterns == 0]


def slit_columns(seg, cols):
    """Midway between each two buttresses, and in each end bay at least 3 wide."""
    if not cols:
        return []
    at = {c: i for i, c in enumerate(seg)}
    idx = [at[c] for c in cols]
    out = [(a + b) // 2 for a, b in zip(idx, idx[1:])]
    for a, b in ((0, idx[0] - 1), (idx[-1] + 1, len(seg) - 1)):
        if b - a + 1 >= 3:
            out.append((a + b) // 2)
    return [seg[i] for i in sorted(out)]


# ------------------------------------------------------------------ building
def _stairs(block):
    s = STAIRS_FOR.get(block, block + '_stairs')
    return s if s in PALETTE else ''


def build_face(w, box, run, face, segs, walk):
    """The field face's dressing before the walk's parapet: foundation,
    plinth, buttresses and their quoins, slits and the band."""
    top = box.height - 1                                # the walk's floor, its corbels' row
    foot = box.foot or box.walls
    for side, seg, (ix, iz) in segs:
        ox, oz = -ix, -iz
        facing = {(0, 1): '+z', (0, -1): '-z', (1, 0): '+x', (-1, 0): '-x'}[(ix, iz)]
        cols = buttress_columns(box, side, seg, walk) if face.buttresses else []
        if face.foundation:
            for x, z in seg:
                for d in range(run.thick):
                    w.put(x + ix * d, -1, z + iz * d, face.foundation)
        for x, z in cols:                               # a block out to the corbels, 2 out at the foot
            for k, high in ((1, top), (2, BUTTRESS_FOOT)):
                bx, bz = x + ox * k, z + oz * k
                if face.foundation:
                    w.put(bx, -1, bz, face.foundation)
                for y in range(high):
                    if y == 0:
                        w.put(bx, y, bz, foot)
                    elif y == high - 1 and k == 2 and _stairs(face.buttresses):
                        w.put(bx, y, bz, _stairs(face.buttresses), facing=facing)
                    else:
                        w.put(bx, y, bz, face.buttresses)
            if face.quoins:
                q = 2 if face.band else 1
                w.put(x + ox, q, z + oz, face.quoins)
                for sx, sz in ((x + iz, z + ix), (x - iz, z - ix)):   # the face either side
                    if w.get(sx, q, sz) is not None:
                        w.put(sx, q, sz, face.quoins)
        if face.plinth:
            ends = {seg[0], seg[-1]}                    # a block short of each end, or of a tower's (to the ends)
            edge = {'left': 0, 'right': box.width - 1}
            ends -= {c for c in ends if along(box, side, *c, None) in [edge[e] for e in face.plinth_ends]}
            for x, z in (c for c in seg if c not in ends):
                if w.get(x + ox, 0, z + oz) is not None:
                    continue
                if face.foundation:
                    w.put(x + ox, -1, z + oz, face.foundation)
                for y in range(face.plinth):
                    w.put(x + ox, y, z + oz, foot)
                if face.plinth_stair:
                    s = _stairs(foot if face.plinth_stair == 'foot' else face.plinth_stair)
                    if s and w.get(x + ox, face.plinth, z + oz) is None:
                        w.put(x + ox, face.plinth, z + oz, s, facing=facing)
        y0 = 2 if face.band else 1
        slit_cols = [c for c in seg if along(box, side, *c, None) in face.slit_at] if face.slit_at else \
            slit_columns(seg, cols)
        for x, z in slit_cols if face.slits else ():
            for d in range(face.slit_deep):
                w.clear(x + ix * d, y0, z + iz * d, x + ix * d, y0 + face.slits - 1, z + iz * d)
            if face.slit_head:
                w.put(x, y0 + face.slits, z, face.slit_head)
        if face.band:
            for x, z in seg:
                w.put(x, 1, z, face.band)


def join_corbels(w, box, segs, face, walk):
    """The corbel over each buttress a full block of the join's."""
    if not face.join:
        return
    top = box.height - 1
    for side, seg, (ix, iz) in segs:
        for x, z in buttress_columns(box, side, seg, walk):
            w.put(x - ix, top, z - iz, face.join)


def clear_gap(w, box, run, gap):
    """The gap's columns emptied, foundation to the walk's lanterns, and a
    block out of the face (its corbels and parapet)."""
    xs = sorted({x for x, _ in gap.cells})
    for x in xs:
        w.clear(x, -1, box.z0 - 2, x, box.height + 8, box.z0 + run.thick - 1)


# ------------------------------------------------------------------ railed towers
def rim(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def corbel_course(w, x0, x1, z0, z1, y, block):
    """Upside-down stairs a block out round x0..x1, z0..z1 at y, each
    facing the wall, where nothing is (castlekit parts.course)."""
    stairs = _stairs(block) or block
    ring = [(x, z0 - 1, '+z') for x in range(x0 - 1, x1 + 2)] + \
           [(x, z1 + 1, '-z') for x in range(x0 - 1, x1 + 2)] + \
           [(x0 - 1, z, '+x') for z in range(z0, z1 + 1)] + \
           [(x1 + 1, z, '-x') for z in range(z0, z1 + 1)]
    for x, z, f in ring:
        if w.get(x, y, z) is None:
            w.put(x, y, z, stairs, **({'facing': f, 'half': 'top'} if stairs != block else {}))


def rail_head(w, x0, x1, z0, z1, y, rail, post, rows, lamps=None, skip=()):
    """The walk's rail round the rim of x0..x1, z0..z1 at y: a post at each
    corner and a lantern post on it (`rows` of the rail, a lantern on top,
    its foot under it the post block too) at the corners in `lamps`
    (default all four); cells in `skip`, or taken, left."""
    corners = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]
    lamps = corners if lamps is None else [q for q in corners if q in lamps]
    for x, z in rim(x0, x1, z0, z1):
        if (x, z) in skip or w.get(x, y, z) is not None:
            continue
        w.put(x, y, z, post if (x, z) in corners else rail)
    for x, z in lamps:
        if (x, z) in skip:
            continue
        if w.get(x, y - 1, z) is not None:
            w.put(x, y - 1, z, post)
        w.fill(x, y + 1, z, x, y + rows, z, rail)
        w.put(x, y + rows + 1, z, 'lantern')


def railed_head(w, x0, x1, z0, z1, top, corbel, walls, rail, post, rows, lamps=None, skip=()):
    """A railed top over a body whose top row is `top`: the corbel course
    there, a parapet of the walls on it and the rail with its posts on that."""
    corbel_course(w, x0, x1, z0, z1, top, corbel)
    for x, z in rim(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if (x, z) not in skip and w.get(x, top + 1, z) is None:
            w.put(x, top + 1, z, walls)
    rail_head(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 2, rail, post, rows, lamps, skip)


def _depth(box, run, x, z):
    """A wall cell's depth from the field face (0 the face)."""
    if not run.ring:
        return z - box.z0
    return min(x - box.x0, box.x1 - x, z - box.z0, box.z1 - z)


def _in_yard(box, run, x, z):
    """Inside the ring's outer faces (the wall or its yard)."""
    return run.ring and box.x0 <= x <= box.x1 and box.z0 <= z <= box.z1


def railed_tower(w, box, run, tb, tower, walk, walls, floor, deck, foundation, rail, post, rows, segs, door_block):
    """One railed tower of the run (the module's docstring)."""
    x0, x1, z0, z1 = tb.x0, tb.x1, tb.z0, tb.z1
    T = tower.tall - 1
    t = run.thick
    walk_y = box.height
    if foundation:
        g = 1 if tower.skirt or (tower.batter and not tower.railed) else 0
        for x in range(x0 - g, x1 + g + 1):
            for z in range(z0 - g, z1 + g + 1):
                b = w.get(x, -1, z)
                if b is None or b.name in GROUND:           # not under the wall, which has its own
                    w.put(x, -1, z, foundation)
    for x, z in rim(x0, x1, z0, z1):                    # the shell, a deck on top
        w.fill(x, 0, z, x, T, z, walls)
    w.clear(x0 + 1, 0, z0 + 1, x1 - 1, T, z1 - 1)
    for top in tower.floors_at:
        w.fill(x0 + 1, top - box.thick, z0 + 1, x1 - 1, top - 1, z1 - 1, floor)
    if tower.solid_below and tower.floors_at:            # solid up to the first floor
        w.fill(x0 + 1, 0, z0 + 1, x1 - 1, tower.floors_at[0] - box.thick - 1, z1 - 1, walls)
    w.fill(x0 + 1, T, z0 + 1, x1 - 1, T, z1 - 1, deck)
    if tower.ladder:
        corner, wall = tower.ladder[:2]
        lx = x1 - 1 if 'right' in corner else x0 + 1
        lz = z1 - 1 if 'back' in corner else z0 + 1
        y0 = tower.floors_at[0] if len(tower.ladder) > 2 and tower.floors_at else 0
        w.fill(lx, y0, lz, lx, T, lz, 'ladder', wall=WAYS[wall])
    if tower.foot_band:
        for x, z in rim(x0, x1, z0, z1):
            if w.get(x, 0, z) is not None and w.get(x, 0, z).name == walls:
                w.put(x, 0, z, tower.foot_band)
    if tower.skirt:
        slab = tower.skirt + '_slab' if tower.skirt + '_slab' in PALETTE else tower.skirt.removesuffix('s') + '_slab'
        for x, z in rim(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
            if w.get(x, 0, z) is not None or _in_yard(box, run, x, z):
                continue
            w.put(x, 0, z, tower.skirt)
            if slab in PALETTE:
                w.put(x, 1, z, slab, type='bottom')
    if tower.band:
        y = box.height - 1
        for x, z in rim(x0, x1, z0, z1):
            if w.get(x, y, z) is not None and w.get(x, y, z).name == walls:
                w.put(x, y, z, tower.band)
    outs = [(s, d) for s, d in (('front', (0, -1)), ('back', (0, 1)), ('left', (-1, 0)), ('right', (1, 0)))
            if _faces_out(box, run, tb, s)]
    if tower.slit_rows:
        xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
        for s, (dx, dz) in outs:
            fx, fz = {'front': (xm, z0), 'back': (xm, z1), 'left': (x0, zm), 'right': (x1, zm)}[s]
            for r in tower.slit_rows:
                for k in range(tower.slit_tall):
                    w.remove(fx, r + k, fz)
                    b = w.get(fx - dx, r + k, fz - dz)
                    if b is not None and b.name != 'ladder':
                        w.remove(fx - dx, r + k, fz - dz)
                if tower.sills:
                    w.put(fx, r - 1, fz, tower.sills)
    for door in _walk_doors(box, run, tb, segs):        # the walk's doorways, its middle rows
        for x, z in door['cells']:
            w.clear(x, walk_y, z, x, walk_y + 2, z)
        if tower.frame:
            jx, jz = door['jamb']
            w.fill(jx, walk_y, jz, jx, walk_y + 2, jz, tower.frame)
            for x, z in [door['jamb']] + door['cells']:
                w.put(x, walk_y + 3, z, tower.frame)
    if tower.door:
        _ground_door(w, box, run, tb, tower, door_block)
    if tower.banner:
        colour, row, *lean = tower.banner
        less = 1 if lean == ['left'] and tb.width % 2 == 0 else 0     # left of the middle of an even face
        less_z = 1 if lean == ['left'] and tb.depth % 2 == 0 else 0   # on a side face, toward the front
        for s, (dx, dz) in [o for o in outs if o[0] == tower.banner_face] if tower.banner_face else outs[:1]:
            fx, fz = {'front': (x0 + tb.width // 2 - less, z0), 'back': (x0 + tb.width // 2 - less, z1),
                      'left': (x0, z0 + tb.depth // 2 - less_z), 'right': (x1, z0 + tb.depth // 2 - less_z)}[s]
            wall = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(dx, dz)]
            w.put(fx + dx, row, fz + dz, colour + '_banner', wall=wall)
    if tower.top_course:
        for x, z in rim(x0, x1, z0, z1):
            if w.get(x, T, z) is not None and w.get(x, T, z).name == walls:
                w.put(x, T, z, tower.top_course)
    if tower.torch:
        corner, wall, row = tower.torch
        tx = x1 - 1 if 'right' in corner else x0 + 1
        tz = z1 - 1 if 'back' in corner else z0 + 1
        w.put(tx, row, tz, 'torch', wall=WAYS[wall])
    if not tower.railed:                                # a storeyed tower: its own top
        from .tower import crenellate_top
        if tower.crenellated:
            crenellate_top(w, tb, tower, walls)
        if tower.batter:
            batter_ring(w, box, run, tb, tower)
        return
    for x, z in rim(x0 - 1, x1 + 1, z0 - 1, z1 + 1) if tower.capped else ():   # a lantern under the corbels: the rail
        b = w.get(x, T - 1, z)
        if b is not None and b.name == 'lantern':
            w.put(x, T - 1, z, rail)
    railed_head(w, x0, x1, z0, z1, T, tower.railed, walls, rail, post, rows)


def batter_ring(w, box, run, tb, tower):
    """A storeyed tower's battered foot (`battered 1 high`), the tower's
    own: a ring of stairs a block out round its foot, of the block at its
    foot (else the run's foot), their backs to the tower, on its
    foundation; a cell taken, in front of its ground door or in the wall's
    yard, left (the greymantle corner tower's base batter)."""
    from .batter import ring
    block = tower.foot_band or box.foot or box.walls
    stairs = _stairs(block) or block
    door = None
    if tower.door and tower.door[0] == 'corner':
        cx, cz = (box.x0 + box.x1) / 2, (box.z0 + box.z1) / 2
        x = tb.x1 if abs(tb.x1 - cx) < abs(tb.x0 - cx) else tb.x0
        z = tb.z1 if abs(tb.z1 - cz) < abs(tb.z0 - cz) else tb.z0
        dx, dz = DIRS[WAYS[tower.door[1]]]
        door = (x + dx, z + dz)
    to_wall = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}
    for x, z, out in ring(tb.x0, tb.x1, tb.z0, tb.z1):
        if (x, z) == door or w.get(x, 0, z) is not None or _in_yard(box, run, x, z):
            continue
        rows = tower.batter
        if rows > 1:
            w.fill(x, 0, z, x, rows - 2, z, block)
        w.put(x, rows - 1, z, stairs, **({'facing': to_wall[out]} if stairs != block else {}))


def _faces_out(box, run, tb, side):
    """A tower's face on that side stands outside the wall (on the field)."""
    if side == 'front':
        return tb.z0 < box.z0
    if side == 'back':
        return run.ring and tb.z1 > box.z1
    if side == 'left':
        return run.ring and tb.x0 < box.x0
    return run.ring and tb.x1 > box.x1


def _walk_doors(box, run, tb, segs):
    """Where the walk enters the tower: for each run ending at it, the
    rim cells next to the run's walk rows (between its field-face row and
    its inner rail), and the rim cell next to its field face (the jamb)."""
    t = run.thick
    out = []
    for side, seg, (ix, iz) in segs:
        for end in (seg[0], seg[-1]):
            ax, az = end
            step = (iz, ix) if side in ('left', 'right') else (1, 0)
            for sgn in (1, -1):                           # the tower's rim beyond the run's end
                nx, nz = ax + step[0] * sgn, az + step[1] * sgn
                if (nx, nz) in seg or not (tb.x0 <= nx <= tb.x1 and tb.z0 <= nz <= tb.z1):
                    continue
                cells = [(nx + ix * d, nz + iz * d) for d in range(1, t - 1)]
                out.append({'cells': cells, 'jamb': (nx, nz)})
    return out


def _ground_door(w, box, run, tb, tower, door_block):
    kind, way = tower.door
    lintel = tower.lintel
    if kind == 'corner':                                 # the corner nearest the yard's middle
        cx, cz = (box.x0 + box.x1) / 2, (box.z0 + box.z1) / 2
        x = tb.x1 if abs(tb.x1 - cx) < abs(tb.x0 - cx) else tb.x0
        z = tb.z1 if abs(tb.z1 - cz) < abs(tb.z0 - cz) else tb.z0
        dx, dz = DIRS[WAYS[way]]
        for cx_, cz_ in ((x, z), (x - dx, z - dz)):
            w.clear(cx_, 0, cz_, cx_, 1, cz_)
        w.door(x, 0, z, door_block, facing=WAYS[way], hinge='left')
        if lintel:
            w.put(x, 2, z, lintel)
        return
    # a pair in the middle of the face toward the yard
    if tb.z0 < box.z0 or tb.z1 > box.z1:                 # a front or back tower: its face along x
        z = tb.z1 if tb.z0 < box.z0 else tb.z0
        facing = '+z' if tb.z0 < box.z0 else '-z'
        cells = [(tb.x0 + tb.width // 2 - 1, z), (tb.x0 + tb.width // 2, z)]
    else:
        x = tb.x1 if tb.x0 < box.x0 else tb.x0
        facing = '+x' if tb.x0 < box.x0 else '-x'
        cells = [(x, tb.z0 + tb.depth // 2 - 1), (x, tb.z0 + tb.depth // 2)]
    for (x, z), hinge in zip(cells, ('left', 'right')):
        w.clear(x, 0, z, x, 1, z)
        w.door(x, 0, z, door_block, facing=facing, hinge=hinge)
        if lintel:
            w.put(x, 2, z, lintel)
