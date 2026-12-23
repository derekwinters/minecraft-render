"""Greymantle path kit: a 5-wide path in the stone arch bridge's materials, laid from
centreline waypoints. 5 wide = a 3-wide walk with a 1-block outer edge row each side,
every row FLUSH (no curb, no kerb step, no fences). The light posts stand ON the edge
rows. Built in one of three stages (dirt, paved, finished) on the SAME cells, so an
upgrade is a block swap.

The finished path is the stone arch bridge's deck as it is on the world grid (Derek's
chosen bridge with the castle wall's parapet, PR 114: scenes/greymantle/bridges/stone-arch/
arch_kit.py, build(..., grid=True)) with its railing left off, so every row is flush.
Across it from one side to the other:

    edge row   stone bricks (weathered)    the bridge deck's face row, the row its
                                           rail and posts stand on
    kerb       polished andesite           the bridge's deck kerbs ('kerb')
    centre     stone bricks (weathered)    the bridge's deck paving ('pave')
    kerb       polished andesite
    edge row   stone bricks (weathered)

The bridge deck is 5 wide with a 3-wide walk too, so a path meeting it lines up row for
row (no taper). The light posts are the bridge's grid lantern posts, block for block
(one stone brick, two stone-brick walls, a lantern on top, level with the bridge's
bank-end lanterns: the castle wall's lantern post), standing on the edge rows on the in-game 0-lines, a pair across the path as the
bridge has one on each face. The bridge's block posts (x ending in 5) and its wall rail
are its railing, so the path has neither.

How a path is laid (the same rule is in README.md, written for laying it in game):

1. Centreline. Waypoints are block cells (x, z). Between two waypoints the centreline
   walks one block at a time and never steps diagonally: a 45-degree run is a staircase
   of single steps that alternate x and z. `centreline()` does this.
2. Brush. At every centreline block, lay that block and 2 blocks either side, across the
   direction of the step that arrived at it (the first block uses the step out). The
   two outermost blocks are the edge rows, the middle three the walk. At every corner
   waypoint (where the direction changes) also fill the 5 x 5 square centred on it,
   whose outer ring is edge. Where two pieces overlap (a junction, a bend, a pad), walk
   wins over edge, so the walk stays open and the edge rows turn the corners.
   `brush()` and `Layout.offsets()` do this.
3. Kerbs. A walk block next to an edge block (8 neighbours) is a kerb (polished
   andesite); the rest of the walk is the centre (stone bricks).
4. Heights. Every path cell takes the ground height of its own cell; slopes only on
   straight runs, at most one block up per two along. A half step is a row of slabs
   right across all 5 rows (the edge rows step with the walk, so they stay flush).
5. Posts (finished stage). Where a run crosses an in-game line ending in 0 (x = ..0
   heading east-west or at 45 degrees, z = ..0 heading north-south), walk across from
   the centreline along that line to each edge row and stand a lantern post on it: a
   pair, one each side, as the bridge's lantern posts on both its faces (POST_PAIRS;
   off, one post on the -z / -x side when the tens digit is even, +z / +x when odd).
   `Layout.post_cells()`.

Coordinates as everywhere in the repo: x left to right, y up, z into the picture. A
cell's "height" h is the walking level: its surface block sits at y = h - 1.

The kit knows no scene layout; path.py lays out the showcase and renders it.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
GREYMANTLE = os.path.dirname(HERE)
sys.path.insert(0, GREYMANTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(GREYMANTLE)))
sys.path.insert(0, os.path.join(GREYMANTLE, 'bridges', 'stone-arch'))

from blockrender import World          # noqa: E402
from castlekit import Style            # noqa: E402
import arch_kit as A                   # noqa: E402  (the stone arch bridge: its post and palette)

# ------------------------------------------------------------------ dimensions
WALK_W = 3           # USER: "The inner walkable area should still be 3 wide"
EDGE_W = 1           # USER: "an outer edge so it's 5 blocks wide": one row each side
WIDTH = WALK_W + 2 * EDGE_W   # USER: 5 wide overall (matches the stone arch deck, DECK_W 5)
HALF = WIDTH // 2    # derived: 2 blocks either side of the centreline
WALK_HALF = WALK_W // 2       # derived: 1; a block |offset| > 1 from the centreline is edge
POST_EVERY = 10      # USER (from the earlier path, PR 108): a light post where the path
                     # crosses an in-game x (east-west and 45-degree runs) or z (north-south
                     # runs) line ending in 0
POST_PAIRS = True    # matched to bridge PR 114: a pair, one on each edge row, on every line,
                     # as the bridge's lantern posts stand on both its faces at every x ending
                     # in 0. False: one post per line, its side set by the tens digit (even
                     # tens: the -z / -x side, odd tens: +z / +x), so they alternate
POST_GAP = 2         # ESTIMATE: no line post within 2 blocks (either way) of another post or
                     # of a bridge end post; junction and landing posts are placed first
POST_REACH = HALF    # derived: the post is the edge block on its line, at most 2 across
POST_H = A.LANTERN_POST_BODY + A.LANTERN_POST_TOP_N   # matched to bridge PR 114 (arch_kit
                     # LANTERN_POST_BODY 1 + LANTERN_POST_TOP_N 2): 1 stone brick and 2 stone-brick
                     # walls, the lantern on top at walking level + 3
JUNCTION_CLEAR = HALF + 2   # ESTIMATE: no line post within 4 (Chebyshev) of a junction centre

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

# ------------------------------------------------------------------ stages
# One role table per stage; every stage lays the same cells. Roles: 'edge' (the outer
# rows), 'kerb' (walk next to the edge), 'centre' (the rest of the walk), the junction
# and pad centres, and the half step ('*_slab', None = whole-block steps).
STAGES = {
    'dirt': dict(
        title='Stage 1: dirt path',
        edge='coarse_dirt', kerb='dirt_path', centre='dirt_path',
        junction_centre=None, pad_centre=None,
        edge_slab=None, kerb_slab=None, centre_slab=None,
        posts=False, weather=False),
    'paved': dict(
        title='Stage 2: paved',
        edge='stone_bricks', kerb='cobblestone', centre='cobblestone',
        junction_centre=None, pad_centre=None,
        edge_slab='stone_brick_slab', kerb_slab='cobblestone_slab',
        centre_slab='cobblestone_slab',
        posts=False, weather=True),
    'finished': dict(
        title='Stage 3: finished',
        # matched to bridge PR 114 (arch_kit.PALETTE): deck paving 'pave' = stone bricks,
        # kerbs 'kerb' = polished andesite, the edge its deck face row ('wall', stone
        # bricks, EDGE), keystone 'feature' = chiseled stone bricks; half steps as its
        # stepped deck ('pave_slab' stone-brick slabs on the centre and the edge rows,
        # 'kerb_slab' polished-andesite slabs on the kerbs)
        edge='stone_bricks', kerb='polished_andesite', centre='stone_bricks',
        junction_centre='chiseled_stone_bricks', pad_centre='chiseled_stone_bricks',
        edge_slab='stone_brick_slab', kerb_slab='polished_andesite_slab',
        centre_slab='stone_brick_slab',
        posts=True, weather=True),
}

# The stone arch bridge's grid lantern post (PR 114), bottom to top: LANTERN_POST_BODY
# stone bricks (weathered as the bridge's), LANTERN_POST_TOP_N of its LANTERN_POST_TOP
# (stone-brick walls), then the lantern. build() lays it with the bridge's own
# arch_kit._lantern_post, so the two cannot drift apart. The wall blocks are a lone post
# shaft, never a railing.
POST = ((A.PALETTE['wall'],) * A.LANTERN_POST_BODY
        + (A.PALETTE[A.LANTERN_POST_TOP],) * A.LANTERN_POST_TOP_N)
LIGHT = A.PALETTE['light']

# Edge row material options (stages 2 and 3) (all the stone arch bridge's blocks):
# build(..., edge='stone').
EDGES = {
    'stone': dict(letter='A', title='Stone bricks (default)', block='stone_bricks',
                  slab='stone_brick_slab',
                  blocks="the bridge deck's face row, the row its rail and posts stand on"),
    'diorite': dict(letter='B', title='Polished diorite', block='polished_diorite',
                    slab='polished_diorite_slab',
                    blocks="the bridge's light trim: arch ring, bank-end post heads"),
    'deepslate': dict(letter='C', title='Deepslate bricks', block='deepslate_bricks',
                      slab='deepslate_brick_slab',
                      blocks="the bridge's dark accent: arch springers, cutwater caps"),
}
EDGE = 'stone'       # matched to bridge PR 114: the bridge deck's weathered stone-brick face
                     # row, on which its rail and its lantern posts stand; the path's lantern
                     # posts stand on its edge rows the same way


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


def brush(cells, corners=(), half=HALF):
    """Centreline -> {cell: offset}: every centreline block plus `half` blocks either
    side across its arrival step, and the square (2 half + 1 each way) round every
    corner waypoint. The offset is the smallest |distance across| any piece laid the
    cell at (Chebyshev distance for a corner square): offset <= WALK_HALF is walk,
    larger is edge, so where pieces overlap the walk wins."""
    out = {}
    for (x, z), (dx, dz) in zip(cells, steps(cells)):
        px, pz = -dz, dx                       # across the step
        for k in range(-half, half + 1):
            c = (x + k * px, z + k * pz)
            out[c] = min(out.get(c, 99), abs(k))
    for cx, cz in corners:
        for i in range(-half, half + 1):
            for k in range(-half, half + 1):
                c = (cx + i, cz + k)
                out[c] = min(out.get(c, 99), max(abs(i), abs(k)))
    return out


def _cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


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
    """A path network: paths, junction centres, a landing pad, fixed cells (stairs,
    bridge deck) that the path meets but does not pave, and `blockers`, posts that are
    already there (a bridge's end posts) which line posts keep their distance from."""
    paths: list
    junctions: dict = field(default_factory=dict)    # (x, z) -> 'tee' | 'cross'
    tee_branch: dict = field(default_factory=dict)   # tee centre -> (dx, dz) of its branch
    pad: tuple | None = None                         # (x0, x1, z0, z1) inclusive
    pad_posts: tuple = ()                            # cells of the landing's posts
    fixed: set = field(default_factory=set)          # cells the path stops at
    blockers: tuple = ()                             # existing posts (bridge end posts)

    def pad_cells(self):
        if not self.pad:
            return set()
        x0, x1, z0, z1 = self.pad
        return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}

    def offsets(self):
        """{cell: offset} over every path and the pad; offset > WALK_HALF is edge. The
        pad's outer ring is edge, except where it meets a fixed cell (the stairs land
        on walk)."""
        out = {}
        for p in self.paths:
            for c, k in p.brushed().items():
                out[c] = min(out.get(c, 99), k)
        if self.pad:
            x0, x1, z0, z1 = self.pad
            for (x, z) in self.pad_cells():
                ring = x in (x0, x1) or z in (z0, z1)
                at_fixed = any((x + a, z + b) in self.fixed for a, b in DIRS)
                k = HALF if ring and not at_fixed else 0
                out[(x, z)] = min(out.get((x, z), 99), k)
        for c in self.fixed:
            out.pop(c, None)
        return out

    def cells(self):
        return set(self.offsets())

    def edge_cells(self):
        return {c for c, k in self.offsets().items() if k > WALK_HALF}

    def walk_cells(self):
        return {c for c, k in self.offsets().items() if k <= WALK_HALF}

    def kerb_cells(self):
        """Walk cells with an edge cell among their 8 neighbours."""
        edge = self.edge_cells()
        return {(x, z) for (x, z) in self.walk_cells()
                if any((x + i, z + k) in edge for i in (-1, 0, 1) for k in (-1, 0, 1))}

    def centre_cells(self):
        return {c for p in self.paths for c in p.cells}

    def post_lines(self):
        """Every (centreline cell, axis) where a run crosses a world line ..0: axis 0 is a
        line x = 10 n (runs heading east-west, and 45-degree runs), axis 1 a line z = 10 n
        (runs heading north-south). One entry per line per run."""
        out = []
        for p in self.paths:
            if not p.posts:
                continue
            for a, b in zip(p.waypoints, p.waypoints[1:]):
                a, b = tuple(a), tuple(b)
                axis = 0 if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 1
                seen = set()
                for c in [a] + _line(a, b):
                    v = c[axis]
                    if v % POST_EVERY == 0 and v not in seen:
                        seen.add(v)
                        out.append((c, axis))
        return out

    def junction_posts(self, centre, kind):
        """On the edge rows' inner corners: a crossing gets all four; a tee the two
        corners of the branch mouth and one on the far edge row, facing the branch."""
        cx, cz = centre
        r = HALF
        if kind == 'cross':
            return [(cx + i * r, cz + k * r) for i in (-1, 1) for k in (-1, 1)]
        bx, bz = self.tee_branch[centre]
        px, pz = -bz, bx
        mouth = [(cx + bx * r + s * px * r, cz + bz * r + s * pz * r) for s in (-1, 1)]
        return mouth + [(cx - bx * r, cz - bz * r)]

    def post_cells(self):
        """Light posts, all on edge cells: the landing's and the junctions' posts, then
        a line post on every world 10-line (one side by the tens digit, or a pair with
        POST_PAIRS), away from junctions, other posts and the blockers."""
        edge = self.edge_cells()
        posts = set(self.pad_posts)
        for jc, kind in self.junctions.items():
            posts |= set(self.junction_posts(jc, kind))
        posts &= edge
        for c, axis in self.post_lines():
            if any(_cheb(c, j) <= JUNCTION_CLEAR for j in self.junctions):
                continue
            tens = (c[axis] // POST_EVERY) % 2
            sides = (-1, 1) if POST_PAIRS else ((-1,) if tens == 0 else (1,))
            across = 1 - axis
            for s in sides:
                q = None
                for k in range(1, POST_REACH + 1):
                    t = list(c)
                    t[across] += s * k
                    if tuple(t) in edge:
                        q = tuple(t)
                        break
                if q and all(_cheb(q, o) > POST_GAP for o in posts | set(self.blockers)):
                    posts.add(q)
        return posts


# ------------------------------------------------------------------ building
def risers(layout, height):
    """{cell: (dx, dz)} for every path cell with a 4-neighbour one block higher that is
    also path: the cell holds the half step (a bottom slab)."""
    cells = layout.cells()
    out = {}
    for (x, z) in cells:
        h = height(x, z)
        for d in DIRS:
            n = (x + d[0], z + d[1])
            if n in cells and height(*n) == h + 1:
                out[(x, z)] = d
    return out


def build(w, layout, stage, height, edge=None):
    """Lay `layout` in stage `stage` ('dirt' | 'paved' | 'finished') on a World whose
    ground is already laid with height(x, z) as the walking level. `edge` names an entry
    of EDGES (stages 2 and 3; default EDGE). Returns the cell sets (for labels and
    tests) and `surface`, the block laid on every cell before weathering."""
    R = dict(STAGES[stage])
    if stage != 'dirt':             # the edge rows go in at stage 2 and stay
        E = EDGES[edge or EDGE]
        R['edge'], R['edge_slab'] = E['block'], E['slab']
    off = layout.offsets()
    edges = {c for c, k in off.items() if k > WALK_HALF}
    kerbs = layout.kerb_cells()
    pad = layout.pad_cells() - layout.fixed
    if layout.pad:
        x0, x1, z0, z1 = layout.pad
        pad_mid = ((x0 + x1) // 2, (z0 + z1) // 2)

    def role(c):
        if c in edges:
            return 'edge'
        if R['junction_centre'] and c in layout.junctions:
            return 'junction_centre'
        if R['pad_centre'] and layout.pad and c == pad_mid:
            return 'pad_centre'
        return 'kerb' if c in kerbs else 'centre'

    laid, roles = {}, {}
    surf = World()
    for c in sorted(off):
        roles[c] = r = role(c)
        laid[c] = R[r]
        surf.put(c[0], height(*c) - 1, c[1], R[r])
    if R['weather']:                # the style's mix, on the surface only (as the bridge)
        Style('greymantle').weather(surf)
    for pos, b in surf.items():
        w.put(*pos, b.name, **b.props)
    rise = risers(layout, height)
    slabs = {}
    for c in sorted(rise):
        r = roles[c]
        key = 'edge_slab' if r == 'edge' else 'kerb_slab' if r == 'kerb' else 'centre_slab'
        if R[key]:
            slabs[c] = R[key]
            w.put(c[0], height(*c), c[1], R[key], half='bottom')
    posts = layout.post_cells() if R['posts'] else set()
    for (x, z) in sorted(posts):           # the bridge's own lantern post builder
        A._lantern_post(w, x, height(x, z), z)
    return dict(cells=set(off), edge=edges, walk=set(off) - edges, kerb=kerbs,
                centre=layout.centre_cells(), pad=pad, risers=rise, slabs=slabs,
                posts=posts, surface=laid, roles=roles)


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
            if h - 2 >= lo:
                w.fill(x, lo, z, x, h - 2, z, fill)
            w.put(x, h - 1, z, top)
