"""Highneedle kit: shared builders of the Highneedle style.

Every builder takes the World `w` and a role palette `P` (roles.palette()) and
places only roles, never block names, so a re-skin is a change in roles.py.

Shape language (README, "What makes it Highneedle"): tall narrow masses,
steep gables (each roof course one block in and two up), slender flared
spires with a gold collar and a white needle, pointed arches, fluted rib
corners, corbelled rings, small balconies, vines and planters.

Coordinates as everywhere in the repo: x left to right across the front, y up,
z into the build, z = 0 the front face plane; box ranges inclusive.
"""
import math

from blockrender.world import ring, site_ground


def disc(d, cx, cz):
    """Cells of a round footprint `d` (any real number) across, centred on the
    block-edge point (cx, cz): every cell whose centre lies within d / 2 (as
    blockrender.world.disc, which takes whole d only)."""
    r = d / 2
    return [(x, z) for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2)
            for z in range(math.floor(cz - r) - 1, math.ceil(cz + r) + 2)
            if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r + 1e-9]

OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}


# ------------------------------------------------------------------ wall faces
class Face:
    """One flat wall face: `axis` 'x' runs along x at z = plane, 'z' along z
    at x = plane; `out` is the outside direction ('-z', '+z', '-x', '+x').
    Positions on it are (u, y): u is x on an 'x' face and z on a 'z' face."""

    def __init__(self, axis, plane, out):
        self.axis, self.plane, self.out = axis, plane, out
        self.n = -1 if out[0] == '-' else 1

    def at(self, u, y, depth=0):
        """World cell at (u, y), `depth` cells out of the wall (negative: inward)."""
        p = self.plane + self.n * depth
        return (u, y, p) if self.axis == 'x' else (p, y, u)

    def u_dir(self, sign):
        """Direction along the face toward +u (sign > 0) or -u."""
        return ('+' if sign > 0 else '-') + self.axis

    @property
    def inward(self):
        return OPP[self.out]


def mat(P, role):
    """The block a role is in this palette, as label text ('smooth quartz')."""
    name = P[role]
    for long, short in (('_stained_glass_pane', '_glass'), ('_stained_glass', '_glass'),
                        ('gold_block', 'gold')):
        name = name.replace(long, short)
    return name.replace('_', ' ')


def put(w, cell, block, **props):
    w.put(*cell, block, **props)


# ------------------------------------------------------------------ openings
def arch(w, P, face, u0, y0, width, height, fill=None, frame=True, sill=False,
         keystone=True, door=None, hinge='left', vine=False, seed=0, middle=None):
    """A pointed-arch opening `width` (1 to 3) wide and `height` tall with its
    bottom-left cell at (u0, y0) on `face`.

    The top row is pointed with upside-down trim stairs: for width 1 the wall
    cells either side of the head, for widths 2 and 3 the outer cells of the
    head itself, each with its solid lower half away from the opening. A
    quartz brick frame runs round the jambs and over the head (frame=True),
    with a chiseled quartz keystone over the point. `fill` puts a role (glass)
    in the open cells; `door` a door in the bottom two cells (the rest then
    gets `fill`; the middle of a 3-wide doorway stays open unless `middle`
    names a role for it). sill=True adds a slab sill outside under the opening and
    vine=True drapes vines down from the sill."""
    top = y0 + height - 1
    us = range(u0, u0 + width)
    for u in us:
        for y in range(y0, top + 1):
            w.remove(*face.at(u, y))
    if frame:
        for y in range(y0, top + 1):
            put(w, face.at(u0 - 1, y), P['trim'])
            put(w, face.at(u0 + width, y), P['trim'])
        for u in range(u0 - 1, u0 + width + 1):
            put(w, face.at(u, top + 1), P['trim'])
    if width == 1:
        put(w, face.at(u0 - 1, top), P['trim_stairs'], facing=face.u_dir(-1), half='top')
        put(w, face.at(u0 + 1, top), P['trim_stairs'], facing=face.u_dir(+1), half='top')
    else:
        put(w, face.at(u0, top), P['trim_stairs'], facing=face.u_dir(-1), half='top')
        put(w, face.at(u0 + width - 1, top), P['trim_stairs'], facing=face.u_dir(+1), half='top')
    if keystone and frame:
        mid = u0 + (width - 1) // 2
        put(w, face.at(mid, top + 1), P['keystone'])
        if width == 2:
            put(w, face.at(mid + 1, top + 1), P['keystone'])
    open_cells = [(u, y) for u in us for y in range(y0, top + 1)
                  if face.at(u, y) not in w]
    if door:
        if width == 1:
            w.door(*face.at(u0, y0), P[door], facing=face.out, hinge=hinge)
        else:
            # two leaves at the jambs
            w.door(*face.at(u0, y0), P[door], facing=face.out, hinge='left')
            w.door(*face.at(u0 + width - 1, y0), P[door], facing=face.out, hinge='right')
        open_cells = [(u, y) for (u, y) in open_cells if y >= y0 + 2]
        if width == 3 and middle:
            for y in (y0, y0 + 1):
                put(w, face.at(u0 + 1, y), P[middle])
    if fill:
        for (u, y) in open_cells:
            if face.at(u, y) not in w:
                put(w, face.at(u, y), P[fill])
    if sill:
        for u in us:
            put(w, face.at(u, y0 - 1, 1), P['trim_slab'], half='top')
            if vine:
                for k in range(1, 3 + (u + seed) % 2):
                    if y0 - 1 - k >= 1:           # stop a row above the ground
                        put(w, face.at(u, y0 - 1 - k, 1), P['vine'], wall=face.inward)


def round_window(w, P, face, uc, yc, fill='glass_warm', frame=True):
    """A small round window (a 'rose'): a plus-shaped opening of five cells
    round (uc, yc), quartz brick round it, a chiseled quartz heart in the
    middle and upside-down / upright smooth quartz stairs rounding the corners."""
    for du, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        w.remove(*face.at(uc + du, yc + dy))
    put(w, face.at(uc, yc), P['keystone'])
    for du, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        put(w, face.at(uc + du, yc + dy), P[fill])
    for su in (-1, 1):
        put(w, face.at(uc + su, yc + 1), P['trim_stairs'], facing=face.u_dir(su), half='top')
        put(w, face.at(uc + su, yc - 1), P['trim_stairs'], facing=face.u_dir(su), half='bottom')
    if not frame:
        return
    for du in (-2, 2):
        for dy in (-1, 0, 1):
            put(w, face.at(uc + du, yc + dy), P['trim'])
    for du in (-1, 0, 1):
        put(w, face.at(uc + du, yc + 2), P['trim'])
        put(w, face.at(uc + du, yc - 2), P['trim'])


# ------------------------------------------------------------------ roofs
def steep_roof(w, P, a0, a1, b0, b1, y_eave, ridge='z', rise=2, over=1, gable=True,
               gable_block='wall', finials=True, kick=True, ends=None):
    """A steep gable roof over the walls a0..a1 (across the slopes) and b0..b1
    (along the ridge): each course steps one block in and `rise` blocks up, a
    stair on top of full roof blocks, with 'eave_stairs'
    overhanging the walls by `over` and a slab crest on the ridge. ridge='z'
    runs the ridge front to back (gables to the front and back), ridge='x'
    left to right (eaves to the front). gable=True fills the two gable walls
    in `gable_block` up under the roof. finials=True puts a needle on each end
    of the ridge. kick=True lets the first course over the eave rise only one,
    so the roof flares out at its foot (a bell-cast eave). Returns
    {a: lowest roof block y} for the columns over the walls. ends=(b, ...)
    limits the gable walls and finials to those ends (b0 or b1), for a
    cross gable that runs into a bigger roof."""
    ends = (b0, b1) if ends is None else ends

    def cell(a, y, b):
        return (a, y, b) if ridge == 'z' else (b, y, a)

    lo_dir, hi_dir = ('+x', '-x') if ridge == 'z' else ('+z', '-z')
    bs = range(b0 - over, b1 + over + 1)
    lowest = {}
    i = 0
    crest = []
    while True:
        la, ra = a0 - over + i, a1 + over - i
        if la > ra:
            break
        k = 1 if kick and i >= 1 else 0
        y_st = y_eave + rise * i - k
        base = y_eave + rise * (i - 1) + 1 - (k if i >= 2 else 0)
        if ra - la <= 1:                      # the ridge: one or two cells
            for a in range(la, ra + 1):
                for b in bs:
                    for y in range(base, base + 1):
                        w.put(*cell(a, y, b), P['roof'])
                    w.put(*cell(a, base + 1, b), P['roof_slab'])
                lowest[a] = base
                crest.append((a, base + 1))
            break
        for a, f in ((la, lo_dir), (ra, hi_dir)):
            stairs = P['eave_stairs'] if i == 0 else P['roof_stairs']
            for b in bs:
                if i > 0:
                    for y in range(base, y_st):
                        w.put(*cell(a, y, b), P['roof'])
                w.put(*cell(a, y_st, b), stairs, facing=f)
            lowest[a] = base if i > 0 else y_st
        i += 1
    if gable:
        for a in range(a0, a1 + 1):
            for b in ends:
                for y in range(y_eave, lowest[a]):
                    w.put(*cell(a, y, b), P[gable_block])
    if finials and crest:
        a, y = crest[len(crest) // 2]
        for b in ends:
            b = b - over if b == b0 else b + over
            w.put(*cell(a, y + 1, b), P['finial'])
    return lowest


def spire(w, P, cx, cz, y0, d0, height, power=1.6, square=False, flare=True,
          collar=True, hollow=True, keep=None, needle=True):
    """A slender spire cap: layers from `d0` across at y0 narrowing to one
    block at y0 + height - 1, the radius following (1 - t) ** power, so the
    sides curve in like a flared needle (power > 1). Round (disc) or square
    footprints centred on the block-edge point (cx, cz). Stairs face the
    axis wherever the next layer steps in; flare=True adds a ring of
    'eave_stairs' one wider at the foot. On top: a gold
    collar, one more 'roof' block and the white needle (finial); needle=False
    stops at the cone. keep(x, z) -> bool limits it to some cells (a half
    cone for an apse). Returns the y of the needle."""
    keep = keep or (lambda x, z: True)

    def cells(d):
        if square:
            h = d / 2
            return [(x, z) for x in range(math.floor(cx - h), math.ceil(cx + h))
                    for z in range(math.floor(cz - h), math.ceil(cz + h))]
        return disc(d, cx, cz)

    def facing(x, z):
        dx, dz = x + 0.5 - cx, z + 0.5 - cz
        if abs(dx) >= abs(dz):
            return '-x' if dx > 0 else '+x'
        return '-z' if dz > 0 else '+z'

    ds = []
    for k in range(height):
        t = k / max(1, height - 1)
        ds.append(max(1.0, 1 + (d0 - 1) * (1 - t) ** power))
    ds[-1] = 1.0
    if flare:
        fl = set(cells(d0 + 2)) - set(cells(d0))
        for (x, z) in fl:
            if keep(x, z):
                w.put(x, y0, z, P['eave_stairs'], facing=facing(x, z))
    for k, d in enumerate(ds):
        y = y0 + k
        here = set(cells(d))
        nxt = set(cells(ds[k + 1])) if k + 1 < len(ds) else set()
        rim = set(ring(sorted(nxt))) if nxt else set()
        for (x, z) in here:
            if not keep(x, z):
                continue
            if (x, z) not in nxt:
                if d == 1:
                    w.put(x, y, z, P['roof'])
                else:
                    w.put(x, y, z, P['roof_stairs'], facing=facing(x, z))
            elif (x, z) in rim or not hollow:
                w.put(x, y, z, P['roof'])
    (x, z), = cells(1)
    ytop = y0 + height
    if not needle or not keep(x, z):
        return ytop - 1
    if collar:
        w.put(x, ytop, z, P['gold'])
        w.put(x, ytop + 1, z, P['roof'])
        ytop += 2
    w.put(x, ytop, z, P['finial'])
    return ytop


def corbel_ring(w, P, cells_inner, cells_outer, y):
    """Upside-down trim stairs on the cells of `cells_outer` not in
    `cells_inner`, each with its solid lower half toward the axis: the
    stepped corbel under a projecting ring."""
    inner = set(cells_inner)
    cx = sum(x + .5 for x, _ in cells_outer) / len(cells_outer)
    cz = sum(z + .5 for _, z in cells_outer) / len(cells_outer)
    for (x, z) in cells_outer:
        if (x, z) in inner:
            continue
        dx, dz = x + .5 - cx, z + .5 - cz
        f = ('-x' if dx > 0 else '+x') if abs(dx) >= abs(dz) else ('-z' if dz > 0 else '+z')
        w.put(x, y, z, P['trim_stairs'], facing=f, half='top')


# ------------------------------------------------------------------ details
def rib(w, P, x, z, y0, y1):
    """A fluted quartz pillar rib from y0 to y1."""
    w.fill(x, y0, z, x, y1, z, P['rib'])


def buttress(w, P, face, u, y0, y1):
    """A slender buttress standing one block out of `face` at u: a 'base'
    step at the foot, a quartz pillar shaft to y1 and a smooth quartz stair
    cap leaning on the wall."""
    put(w, face.at(u, y0, 1), P['base'])
    for y in range(y0 + 1, y1 + 1):
        put(w, face.at(u, y, 1), P['rib'])
    put(w, face.at(u, y1 + 1, 1), P['trim_stairs'], facing=face.inward)


def vines(w, P, face, u, y_top, length):
    """Vines hanging down `face` at u from y_top, `length` cells long."""
    for k in range(length):
        put(w, face.at(u, y_top - k, 1), P['vine'], wall=face.inward)


def planter(w, P, cells, y):
    """A raised planter: a moss bed at y edged by nothing (the bed is a
    block), an azalea bush on it."""
    for i, (x, z) in enumerate(cells):
        w.put(x, y, z, P['moss'])
        w.put(x, y + 1, z, P['bush'] if i % 2 == 0 else P['bush_plain'])


def table(w, P, x, y, z):
    """A small table: a top-half 'wood_slab' (its top at floor + 1, like a table)."""
    w.put(x, y, z, P['wood_slab'], half='top')


# ------------------------------------------------------------------ setting and pictures
def ground(w, P, x0, x1, z0, z1, y=-1):
    """A grass pad at y (the ground surface y + 1) under and round a building:
    the site's ground (site_ground), drawn but left off the module's materials."""
    with site_ground():
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, y, z) not in w:
                    w.put(x, y, z, P['ground'])


def render_views(w, name, title, views, out='out'):
    """Render a module's views. `views` is a list of dicts with keys
    view (the file suffix), cam, and optional labels, clip, ruler, note,
    title; each writes out/<name>_<view>.png."""
    from blockrender import render
    for v in views:
        kw = dict(labels=v.get('labels', []), title=f"{title}: {v['title']}")
        if v.get('clip'):
            kw['clip'] = v['clip']
        if v.get('ruler'):
            kw['ruler'] = True
            kw['grid'] = True
        if v.get('note'):
            kw['note'] = v['note']
        if v.get('refine'):
            kw['refine'] = True
        render(w, v['cam'], f"{out}/{name}_{v['view']}.png", **kw)


def export_module(w, name, title, note, offset=(0, 64, 0), out='out'):
    """The module's 3D files: out/<name>_3d/<name>.litematic, .nbt and the
    browser viewer, with the placement note; the viewer draws the grass pad
    (the site's ground) but leaves it off its materials list."""
    import os
    from blockrender.export import export, Placement
    folder = os.path.join(out, f'{name}_3d')
    os.makedirs(folder, exist_ok=True)
    return export(w, os.path.join(folder, name), formats=('litematic', 'nbt', 'html'),
                  placement=Placement(offset=offset), name=name, title=title, note=note, site=False)
