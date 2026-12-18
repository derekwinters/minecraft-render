"""Greymantle path kit: a 3-wide path laid from centreline waypoints, built in one of
three stages (dirt, paved, finished) on the SAME cells, so an upgrade is a block swap.

How a path is laid (the same rule is in README.md, written for laying it in game):

1. Centreline. Waypoints are block cells (x, z). Between two waypoints the centreline
   walks one block at a time and never steps diagonally: a 45-degree run is a staircase
   of single steps that alternate x and z. `centreline()` does this.
2. Brush. At every centreline block, lay that block and one block either side, across
   the direction of the step that arrived at it (the first block uses the step out).
   Straight runs come out exactly 3 wide; a 45-degree run comes out as rows of 4 that
   shift one block per row (true width about 2.8). At every corner waypoint (where the
   direction changes) also fill the 3 x 3 square centred on it, which fills the outside
   of the bend. `brush()` does this.
3. Heights. Every path cell takes the ground height of its own cell (the terrain the
   path is laid on); slopes are taken only on straight runs, at most one block up per
   two blocks along, so each step is a riser cell followed by at least one flat cell.

Coordinates as everywhere in the repo: x left to right, y up, z into the picture. A
cell's "height" h is the walking level: its surface block sits at y = h - 1.

The kit knows no scene layout; path.py lays out the showcase and renders it.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

# ------------------------------------------------------------------ dimensions
WIDTH = 3            # USER: "3 is good for the path, it is also what the bridge width is"
HALF = WIDTH // 2    # derived: blocks either side of the centreline
POST_SPACING = 9     # ESTIMATE: a light post every 9 centreline blocks ...
POST_FIRST = 4       # ESTIMATE: ... the first one 4 blocks from the path's start
POST_H = 2           # ESTIMATE: post of 2 stone-brick walls, the lantern on top (y + 2)
JUNCTION_CLEAR = 3   # ESTIMATE: no spacing post within 3 blocks of a junction centre
                     # (the junction's own corner posts light it)
SPECKLE_SEED = 7     # view only: seed for the coarse dirt / mossy / cracked speckle

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
FACING = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


# ------------------------------------------------------------------ stages
# One role table per stage. Every stage uses the same cells; only the blocks change, and
# the finished stage adds the curbs and posts on the cells just outside the path.
STAGES = {
    'dirt': dict(
        title='Stage 1: dirt path',
        surface='dirt_path', speckle=('coarse_dirt', 0.12),
        centre=None, riser=None, centre_riser=None,
        pad='dirt_path', pad_border=None, pad_centre=None, junction_centre=None,
        curb=None, post=None, light=None),
    'paved': dict(
        title='Stage 2: cobblestone',
        surface='cobblestone', speckle=('mossy_cobblestone', 0.0),
        centre=None, riser='cobblestone_slab', centre_riser=None,
        pad='cobblestone', pad_border=None, pad_centre=None, junction_centre=None,
        curb=None, post=None, light=None),
    'finished': dict(
        title='Stage 3: finished',
        surface='stone_bricks', speckle=('cracked_stone_bricks', 0.06),
        centre='polished_andesite', riser='stone_brick_stairs',
        centre_riser='polished_andesite_stairs',
        pad='stone_bricks', pad_border='polished_andesite', pad_centre='chiseled_stone_bricks',
        junction_centre='chiseled_stone_bricks',
        curb='deepslate_brick_slab', post='deepslate_brick_wall', light='lantern'),
}

# Paved alternatives: the same stage 2 with another surface (cheap swaps).
PAVED_ALTERNATIVES = {
    'cobblestone': dict(STAGES['paved']),
    'mossy': dict(STAGES['paved'], title='Stage 2 option: mossy cobblestone mix',
                  speckle=('mossy_cobblestone', 0.35)),
    # gravel has no slab and falls: it needs a block under it (the dirt is there) and
    # cobblestone slabs for the half steps.
    'gravel': dict(STAGES['paved'], title='Stage 2 option: gravel', surface='gravel',
                   pad='gravel', speckle=('cobblestone', 0.0)),
}


# ------------------------------------------------------------------ centreline
def _line(a, b):
    """4-connected cells from a to b (a excluded, b included): one block per step, the
    step (x or z) that keeps closest to the true line; ties alternate, so an exact 45
    degree run is a staircase x, z, x, z ..."""
    (x0, z0), (x1, z1) = a, b
    dx, dz = x1 - x0, z1 - z0
    sx, sz = (dx > 0) - (dx < 0), (dz > 0) - (dz < 0)
    n = math.hypot(dx, dz)
    out, x, z, last = [], x0, z0, None

    def off(px, pz):          # distance from the true line
        return abs((px - x0) * dz - (pz - z0) * dx) / n

    while (x, z) != (x1, z1):
        cands = []
        if x != x1:
            cands.append(('x', x + sx, z))
        if z != z1:
            cands.append(('z', x, z + sz))
        cands.sort(key=lambda c: (round(off(c[1], c[2]), 6), c[0] == last))
        last, x, z = cands[0]
        out.append((x, z))
    return out


def centreline(waypoints):
    """Waypoints [(x, z), ...] -> the 4-connected centreline cells, in walking order."""
    cells = [tuple(waypoints[0])]
    for a, b in zip(waypoints, waypoints[1:]):
        cells += _line(tuple(a), tuple(b))
    return cells


def steps(cells):
    """The arrival step (dx, dz) at every centreline cell (the first uses the step out)."""
    out = []
    for i in range(len(cells)):
        j = max(i, 1)
        out.append((cells[j][0] - cells[j - 1][0], cells[j][1] - cells[j - 1][1]))
    return out


def brush(cells, corners=()):
    """Centreline -> {cell: index of the centreline cell that laid it}: every centreline
    block plus HALF blocks either side across its arrival step, and the full square
    (WIDTH x WIDTH) round every corner waypoint, which fills the outside of a bend."""
    out = {}
    for i, ((x, z), (dx, dz)) in enumerate(zip(cells, steps(cells))):
        px, pz = -dz, dx                       # across the step
        for k in range(-HALF, HALF + 1):
            out.setdefault((x + k * px, z + k * pz), i)
    index = {c: i for i, c in enumerate(cells)}
    for cx, cz in corners:
        for i in range(-HALF, HALF + 1):
            for k in range(-HALF, HALF + 1):
                out.setdefault((cx + i, cz + k), index[(cx, cz)])
    return out


# ------------------------------------------------------------------ layout
@dataclass
class Path:
    """One path: waypoints and which ends are open (carry on beyond the picture)."""
    name: str
    waypoints: list
    open_start: bool = False
    open_end: bool = True
    posts: bool = True

    def __post_init__(self):
        self.cells = centreline(self.waypoints)
        self.steps = steps(self.cells)
        self.corners = [tuple(c) for c in self.waypoints[1:-1]]

    def brushed(self):
        return brush(self.cells, self.corners)


@dataclass
class Layout:
    """A path network: paths, junction centres, a landing pad and fixed cells (stairs,
    bridge) that the path meets but does not pave."""
    paths: list
    junctions: dict = field(default_factory=dict)    # (x, z) -> 'tee' | 'cross'
    tee_branch: dict = field(default_factory=dict)   # tee centre -> (dx, dz) of its branch
    pad: tuple | None = None                         # (x0, x1, z0, z1) inclusive
    pad_posts: tuple = ()                            # cells of the landing's posts
    fixed: set = field(default_factory=set)          # cells the path stops at (stairs, bridge)

    def path_cells(self):
        cells = {}
        for p in self.paths:
            for c, i in p.brushed().items():
                cells.setdefault(c, (p, i))
        return cells

    def centre_cells(self):
        return {c for p in self.paths for c in p.cells}

    def pad_cells(self):
        if not self.pad:
            return set()
        x0, x1, z0, z1 = self.pad
        return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}

    def junction_cells(self):
        return {(cx + i, cz + k) for cx, cz in self.junctions
                for i in range(-HALF, HALF + 1) for k in range(-HALF, HALF + 1)}

    def end_caps(self):
        """Cells just beyond each open end, across the full width plus the curb: kept
        free of curbs so the path visibly carries on."""
        out = set()
        for p in self.paths:
            ends = []
            if p.open_end:
                ends.append((p.cells[-1], p.steps[-1]))
            if p.open_start:
                s = p.steps[0]
                ends.append((p.cells[0], (-s[0], -s[1])))
            for (x, z), (dx, dz) in ends:
                px, pz = -dz, dx
                for k in range(-HALF - 1, HALF + 2):
                    out.add((x + dx + k * px, z + dz + k * pz))
        return out

    def curb_cells(self):
        """Cells next to the path or the pad (8 neighbours), outside both, not fixed and
        not beyond an open end."""
        inside = set(self.path_cells()) | self.pad_cells()
        out = set()
        for x, z in inside:
            for i in (-1, 0, 1):
                for k in (-1, 0, 1):
                    out.add((x + i, z + k))
        return out - inside - self.fixed - self.end_caps()

    def post_cells(self):
        """Spacing posts along every path (alternating sides, straight runs only, away
        from junctions), the junctions' corner posts and the landing's posts."""
        curbs = self.curb_cells()
        posts = set(self.pad_posts)
        for jc, kind in self.junctions.items():
            posts |= set(self.junction_posts(jc, kind))
        for p in self.paths:
            if not p.posts:
                continue
            n = 0
            for i in range(POST_FIRST, len(p.cells), POST_SPACING):
                # nudge forward to the next straight cell that is clear of junctions
                for j in range(i, min(i + 3, len(p.cells) - 1)):
                    x, z = p.cells[j]
                    st = p.steps[j]
                    straight = p.steps[j - 1] == st == p.steps[j + 1] and 0 in st
                    clear = all(max(abs(x - a), abs(z - b)) > JUNCTION_CLEAR
                                for a, b in self.junctions)
                    if straight and clear:
                        side = 1 if n % 2 == 0 else -1
                        px, pz = -st[1] * side, st[0] * side
                        c = (x + (HALF + 1) * px, z + (HALF + 1) * pz)
                        if c in curbs and not any(max(abs(c[0] - a), abs(c[1] - b)) <= 2
                                                  for a, b in posts):
                            posts.add(c)
                            n += 1
                        break
        return posts & curbs

    def junction_posts(self, centre, kind):
        """A crossing gets a post on each of its four outer corners; a tee on the two
        corners of the branch mouth and one on the far curb, facing the branch."""
        cx, cz = centre
        r = HALF + 1
        if kind == 'cross':
            return [(cx + i * r, cz + k * r) for i in (-1, 1) for k in (-1, 1)]
        bx, bz = self.tee_branch[centre]
        px, pz = -bz, bx
        mouth = [(cx + bx * r + s * px * r, cz + bz * r + s * pz * r) for s in (-1, 1)]
        return mouth + [(cx - bx * r, cz - bz * r)]


# ------------------------------------------------------------------ building
def risers(layout, height):
    """{cell: (dx, dz)} for every path or pad cell with a 4-neighbour one block higher
    that is also path or pad: the cell holds the half step (slab) or stair, facing up."""
    walk = set(layout.path_cells()) | layout.pad_cells()
    out = {}
    for (x, z) in walk:
        h = height(x, z)
        for d in DIRS:
            n = (x + d[0], z + d[1])
            if n in walk and height(*n) == h + 1:
                out[(x, z)] = d
    return out


def build(w, layout, stage, height, roles=None):
    """Lay `layout` in stage `stage` ('dirt' | 'paved' | 'finished', or a role dict) on a
    World whose ground is already laid with height(x, z) as the walking level. Returns
    a dict of the cell sets used (for labels and tests)."""
    R = roles or STAGES[stage]
    rnd = random.Random(SPECKLE_SEED)
    cells = layout.path_cells()
    centre = layout.centre_cells()
    pad = layout.pad_cells()
    junc = layout.junction_cells()
    rise = risers(layout, height)
    sp_block, sp_frac = R['speckle']

    def surf(block, x, z):
        h = height(x, z)
        if sp_frac and rnd.random() < sp_frac and block == R['surface']:
            block = sp_block
        w.put(x, h - 1, z, block)

    for (x, z) in sorted(cells):
        if (x, z) in pad:
            continue
        b = R['surface']
        if R['centre'] and (x, z) in centre and (x, z) not in junc:
            b = R['centre']
        if R['junction_centre'] and (x, z) in layout.junctions:
            b = R['junction_centre']
        surf(b, x, z)
    if layout.pad:
        x0, x1, z0, z1 = layout.pad
        for (x, z) in sorted(pad):
            b = R['pad']
            if R['pad_border'] and (x in (x0, x1) or z in (z0, z1)):
                b = R['pad_border']
            if R['pad_centre'] and x in ((x0 + x1) // 2, (x0 + x1 + 1) // 2) and z == (z0 + z1) // 2:
                b = R['pad_centre']
            surf(b, x, z)
    for (x, z), d in sorted(rise.items()):
        h = height(x, z)
        if R['riser'] is None:
            continue
        b = R['riser']
        if R['centre_riser'] and (x, z) in centre:
            b = R['centre_riser']
        if b.endswith('_stairs'):
            w.put(x, h, z, b, facing=FACING[d], half='bottom')
        else:
            w.put(x, h, z, b, half='bottom')
    posts = set()
    if R['curb']:
        posts = layout.post_cells()
        for (x, z) in sorted(layout.curb_cells()):
            h = height(x, z)
            if (x, z) in posts:
                w.fill(x, h, z, x, h + POST_H - 1, z, R['post'])
                w.put(x, h + POST_H, z, R['light'])
            else:
                w.put(x, h, z, R['curb'], half='bottom')
    return dict(cells=cells, centre=centre, pad=pad, risers=rise, posts=posts,
                curbs=layout.curb_cells() if R['curb'] else set())


def ground(w, x0, x1, z0, z1, height, depth=2, top='grass_block', fill='dirt',
           skip=(), floor=0):
    """Terrain: for every column a top block at height - 1 and dirt under it, down to
    floor - depth at least and deep enough to close the side of every step down to a
    neighbour (so a cut through a mound is solid)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) in skip:
                continue
            h = height(x, z)
            lo = min([h, floor] + [height(x + a, z + b) for a, b in DIRS]) - depth
            w.fill(x, lo, z, x, h - 2, z, fill) if h - 2 >= lo else None
            w.put(x, h - 1, z, top)
