"""Sparse voxel world.

Coordinates: x is left->right across the build's front, y is up, z increases
going INTO the build (z=0 is the front face plane, negative z is outside).
A block at integer (x, y, z) fills the unit cube [x, x+1] x [y, y+1] x [z, z+1].
All box/range helpers take INCLUSIVE block coordinates.
"""
from __future__ import annotations

import random
from contextlib import contextmanager
from dataclasses import dataclass, field

# Direction names used for `facing`, `wall`, etc.
DIRS = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0),
        '+z': (0, 0, 1), '-z': (0, 0, -1)}


@dataclass
class Block:
    """A placed block: palette name plus optional properties.

    Common properties: facing ('+x','-x','+z','-z'), half ('bottom'/'top' for
    slabs and stairs, 'lower'/'upper' for doors), open (doors), lit (candles,
    campfires, lanterns), hinge ('left'/'right' doors), wall (wall-mounted
    candles/torches: the side the wall is on), shape (override the palette
    shape, e.g. shape='stairs' on polished_deepslate).

    `site` marks a block of the site the build stands on, not of the build:
    the ground, its lanes and paths, the earth and water under it (see
    `site_ground`). It rides along when the block is copied or moved and is
    not part of the block's identity (two blocks compare equal either way).
    """
    name: str
    props: dict = field(default_factory=dict)
    site: bool = field(default=False, compare=False, repr=False)

    def get(self, key, default=None):
        return self.props.get(key, default)


_SITE = [0]                  # > 0 while a `site_ground()` block is open


@contextmanager
def site_ground():
    """Every block put while this is open (in any World) is the site's:
    the ground the build stands on, not the build. The 3D viewer and its
    materials list leave site blocks out (export.py); the schematics keep
    them. A block put later over a site block, outside this, is the
    build's again.

        with site_ground():
            w.fill(0, -1, 0, 15, -1, 15, 'grass_block')
    """
    _SITE[0] += 1
    try:
        yield
    finally:
        _SITE[0] -= 1


def _rng(lo, hi):
    lo, hi = (lo, hi) if lo <= hi else (hi, lo)
    return range(lo, hi + 1)


class World:
    def __init__(self):
        self.blocks: dict[tuple[int, int, int], Block] = {}

    # ---- basic access -------------------------------------------------
    def put(self, x, y, z, name, **props):
        self.blocks[(x, y, z)] = Block(name, dict(props), _SITE[0] > 0)

    def put_block(self, x, y, z, blk):
        """Put a copy of the Block `blk` at (x, y, z): its name, properties
        and site mark (moving blocks from one frame to another)."""
        self.blocks[(x, y, z)] = Block(blk.name, dict(blk.props), blk.site)

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    def remove(self, x, y, z):
        self.blocks.pop((x, y, z), None)

    def __contains__(self, pos):
        return pos in self.blocks

    def __len__(self):
        return len(self.blocks)

    def items(self):
        return self.blocks.items()

    # ---- boxes (inclusive) --------------------------------------------
    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        for x in _rng(x0, x1):
            for y in _rng(y0, y1):
                for z in _rng(z0, z1):
                    self.put(x, y, z, name, **props)

    def hollow(self, x0, y0, z0, x1, y1, z1, name, **props):
        """Fill only the outer shell of the box (interior left as is)."""
        xs, ys, zs = _rng(x0, x1), _rng(y0, y1), _rng(z0, z1)
        for x in xs:
            for y in ys:
                for z in zs:
                    if x in (xs[0], xs[-1]) or y in (ys[0], ys[-1]) or z in (zs[0], zs[-1]):
                        self.put(x, y, z, name, **props)

    def clear(self, x0, y0, z0, x1, y1, z1):
        for x in _rng(x0, x1):
            for y in _rng(y0, y1):
                for z in _rng(z0, z1):
                    self.blocks.pop((x, y, z), None)

    def replace(self, old, new, fraction=1.0, seed=0, where=None, **props):
        """Replace blocks named `old` with `new` (randomly, `fraction` of them).

        `where` is an optional predicate (x, y, z) -> bool.
        """
        r = random.Random(seed)
        for pos, b in sorted(self.blocks.items()):
            if b.name == old and (where is None or where(*pos)) and r.random() < fraction:
                self.blocks[pos] = Block(new, {**b.props, **props}, b.site)

    def put_cells(self, cells, y, name, **props):
        """Put `name` at every (x, z) in `cells` at height y."""
        for (x, z) in cells:
            self.put(x, y, z, name, **props)

    def door(self, x, y, z, name, facing='-z', hinge='left', open=False):
        """Place a 2-tall door with its lower half at (x, y, z).

        `facing` is the side of the cell the panel sits flush with (its
        outward face). `hinge` is left/right as seen looking at that face.
        """
        for half, dy in (('lower', 0), ('upper', 1)):
            self.put(x, y + dy, z, name, facing=facing, hinge=hinge, open=open, half=half)

    def bed(self, x, y, z, name, facing='+z'):
        """Place a 2-long bed: the foot at (x, y, z), the head one block
        toward `facing` (the pillow end)."""
        dx, _, dz = DIRS[facing]
        self.put(x, y, z, name, facing=facing, part='foot')
        self.put(x + dx, y, z + dz, name, facing=facing, part='head')

    # ---- transforms ---------------------------------------------------
    def mirror_x(self, plane):
        """Copy every block with x < plane to its mirror image across x=plane.

        `plane` is in block-edge coordinates: plane=4 maps x=3 -> 4, x=0 -> 7.
        Facing / wall / hinge properties are mirrored.
        """
        flip = {'+x': '-x', '-x': '+x'}
        for (x, y, z), b in list(self.blocks.items()):
            if x + 0.5 < plane:
                p = dict(b.props)
                for k in ('facing', 'wall'):
                    if k in p:
                        p[k] = flip.get(p[k], p[k])
                if 'hinge' in p:
                    p['hinge'] = 'right' if p['hinge'] == 'left' else 'left'
                self.blocks[(int(2 * plane - 1 - x), y, z)] = Block(b.name, p, b.site)

    def clipped(self, x=None, y=None, z=None):
        """Return a new World keeping only blocks inside the inclusive ranges.

        Each range is (lo, hi) with None for open ends, e.g. x=(4, None).
        """
        def ok(v, r):
            if r is None:
                return True
            lo, hi = r
            return (lo is None or v >= lo) and (hi is None or v <= hi)
        w = World()
        w.blocks = {p: b for p, b in self.blocks.items()
                    if ok(p[0], x) and ok(p[1], y) and ok(p[2], z)}
        return w

    def building(self):
        """A new World of the build alone: every block but the site's."""
        w = World()
        w.blocks = {p: b for p, b in self.blocks.items() if not b.site}
        return w

    def bounds(self):
        xs, ys, zs = zip(*self.blocks) if self.blocks else ((0,), (0,), (0,))
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


# ---- 2D cell helpers (x, z footprints) ---------------------------------
def rect(x0, x1, z0, z1):
    return [(x, z) for x in _rng(x0, x1) for z in _rng(z0, z1)]


def chamfered(x0, x1, z0, z1, c):
    """Cells of an x0..x1 / z0..z1 rectangle with c-block chamfered corners."""
    out = []
    for x in _rng(x0, x1):
        for z in _rng(z0, z1):
            if min(x - x0, x1 - x) + min(z - z0, z1 - z) >= c:
                out.append((x, z))
    return out


def ring(cells):
    """Edge cells of a footprint (cells with a 4-neighbour outside it)."""
    s = set(cells)
    return [(x, z) for (x, z) in cells
            if any((x + dx, z + dz) not in s for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]


def disc(d, cx, cz):
    """Cells of a round footprint `d` blocks across, centred on the point
    (cx, cz) in block-edge coordinates: every cell whose centre lies within
    d / 2 of it. An even d centres on a block corner (disc(12, 8, 8) covers
    x, z 2..13, rows 4-8-10-10-12-12-12-12-10-10-8-4), an odd d on a block
    centre (disc(7, 8.5, 8.5): rows 3-5-7-7-7-5-3). Combine with `ring` for
    the wall of a round tower or drum.
    """
    r = d / 2
    lo_x, lo_z = int(cx - r) - 1, int(cz - r) - 1
    return [(x, z) for x in range(lo_x, lo_x + d + 3) for z in range(lo_z, lo_z + d + 3)
            if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r]


def span(width, center):
    """Inclusive (lo, hi) of `width` blocks centred on block-edge coordinate `center`.

    span(8, 4) -> (0, 7); span(2, 4) -> (3, 4).
    """
    lo = center - width // 2
    return lo, lo + width - 1
