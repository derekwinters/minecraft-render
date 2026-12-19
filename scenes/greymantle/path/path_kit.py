"""Greymantle path kit: a path (3 wide by default, or 5) laid from centreline waypoints,
built in one of three stages (dirt, paved, finished) on the SAME cells, so an upgrade is a
block swap.

How a path is laid (the same rule is in README.md, written for laying it in game):

1. Centreline. Waypoints are block cells (x, z). Between two waypoints the centreline
   walks one block at a time and never steps diagonally: a 45-degree run is a staircase
   of single steps that alternate x and z. `centreline()` does this.
2. Brush. At every centreline block, lay that block and HALF blocks either side (1 for
   a 3-wide path, 2 for 5 wide), across the direction of the step that arrived at it
   (the first block uses the step out). Straight runs come out exactly the width; a
   45-degree run comes out as rows of width + 1 (4 or 6) that shift one block per row.
   At every corner waypoint (where the direction changes) also fill the width x width
   square centred on it, which fills the outside of the bend. `brush()` does this.
3. Heights. Every path cell takes the ground height of its own cell (the terrain the
   path is laid on); slopes are taken only on straight runs, at most one block up per
   two blocks along, so each step is a riser cell followed by at least one flat cell.
4. Posts (stage 3). Where a run crosses a world line ending in 0 (x = ..0 heading
   east-west or at 45 degrees, z = ..0 heading north-south), walk across from the
   centreline along that line to the first block off the path and put the post there:
   the -z / -x side when the tens digit is even, the +z / +x side when odd.
   `Layout.post_cells()` does this.
5. Surfaces are a per-cell mix (MIXES), fixed by the cell's world position.

Coordinates as everywhere in the repo: x left to right, y up, z into the picture. A
cell's "height" h is the walking level: its surface block sits at y = h - 1.

The kit knows no scene layout; path.py lays out the showcase and renders it.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import post_grid as G                                     # noqa: E402  (scenes/greymantle)

# ------------------------------------------------------------------ dimensions
WIDTH = 3            # USER: "3 is good for the path, it is also what the bridge width is"
WIDTHS = (3, 5)      # USER: 3 is the default; 5 offered as "Maybe 5 wide". Any odd width
                     # works: the brush lays (width - 1) / 2 blocks either side
HALF = WIDTH // 2    # derived: blocks either side of the centreline
POST_EVERY = 10      # USER: "a lightpost on coordinates that are divisible by 10 in the
                     # direction the path goes": a post on every line x = ..0 of a run
                     # heading east-west (and of a 45-degree run), z = ..0 heading north-south
POST_PAIRS = False   # ESTIMATE: one post per line, its side set by the tens digit (even
                     # tens: the -z / -x side, odd tens: the +z / +x side), so they alternate.
                     # True puts a pair, one each side, on every line
POST_GAP = 2         # ESTIMATE: no line post within 2 blocks (either way) of another post;
                     # junction and landing posts are placed first and win
POST_REACH = 4       # rule: a post is the first block off the path walking across from the
                     # centreline along its 10-line; give up past 4 blocks (a junction fill)
POST_H = 2           # ESTIMATE: post of 2 stone-brick walls, the lantern on top (y + 2)
# No line post within (half width + 2) of a junction centre, i.e. 3 for a 3-wide path and 4
# for 5 wide (ESTIMATE): the junction's own corner posts light it.
MIX_SEED = 7         # view only: salt of the per-cell block hash (cell_rand)

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
FACING = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


# ------------------------------------------------------------------ texture mixes
# USER: "Maybe more random texture less consistency." Every surface is a weighted mix,
# picked per cell from a hash of its world position (cell_rand): the same cell always
# gets the same block, whatever the layout or the order it is laid in. Weights are
# ESTIMATES and sum to 1.
MIXES = {
    'dirt': [('dirt_path', 0.85), ('coarse_dirt', 0.10), ('gravel', 0.05)],
    'paved': [('cobblestone', 0.85), ('mossy_cobblestone', 0.08), ('andesite', 0.04),
              ('gravel', 0.03)],
    'paved_mossy': [('cobblestone', 0.60), ('mossy_cobblestone', 0.35), ('gravel', 0.05)],
    'gravel': [('gravel', 1.0)],
    'finished': [('stone_bricks', 0.50), ('cracked_stone_bricks', 0.12),
                 ('mossy_stone_bricks', 0.10), ('cobblestone', 0.08), ('andesite', 0.08),
                 ('polished_andesite', 0.08), ('gravel', 0.04)],
    'deepslate': [('deepslate_bricks', 0.55), ('cracked_deepslate_bricks', 0.20),
                  ('deepslate_tiles', 0.15), ('cobbled_deepslate', 0.10)],
}
# The stair a mixed stage-3 riser uses: the nearest stair to the block it replaces (there
# are no mossy stone brick or andesite stairs in the palette; gravel has none at all).
RISER_OF = {
    'stone_bricks': 'stone_brick_stairs', 'cracked_stone_bricks': 'stone_brick_stairs',
    'mossy_stone_bricks': 'stone_brick_stairs', 'cobblestone': 'cobblestone_stairs',
    'gravel': 'cobblestone_stairs', 'andesite': 'polished_andesite_stairs',
    'polished_andesite': 'polished_andesite_stairs',
    'deepslate_bricks': 'deepslate_brick_stairs',
    'cracked_deepslate_bricks': 'deepslate_brick_stairs',
    'deepslate_tiles': 'deepslate_tile_stairs', 'cobbled_deepslate': 'cobbled_deepslate_stairs',
}

_M64 = (1 << 64) - 1


def cell_rand(x, z, salt=MIX_SEED):
    """A number in [0, 1) fixed by the cell (x, z) alone (a splitmix64 hash)."""
    h = (x * 0x9E3779B97F4A7C15 + z * 0xC2B2AE3D27D4EB4F + salt * 0x165667B19E3779F9) & _M64
    h = ((h ^ (h >> 30)) * 0xBF58476D1CE4E5B9) & _M64
    h = ((h ^ (h >> 27)) * 0x94D049BB133111EB) & _M64
    h ^= h >> 31
    return (h >> 11) / float(1 << 53)


def pick(mix, x, z, salt=MIX_SEED):
    """The block of a mix (a MIXES key or a [(block, weight), ...] list) at cell (x, z)."""
    mix = MIXES[mix] if isinstance(mix, str) else mix
    r, acc = cell_rand(x, z, salt), 0.0
    for b, wgt in mix:
        acc += wgt
        if r < acc:
            return b
    return mix[-1][0]


# ------------------------------------------------------------------ stages
# One role table per stage. Every stage uses the same cells; only the blocks change, and
# the finished stage adds the edging (EDGINGS) and posts round the path. 'mix' names the
# surface mix (MIXES); 'riser' is the half step on a climb ('mix': RISER_OF the block it
# stands on).
STAGES = {
    'dirt': dict(
        title='Stage 1: dirt path', mix='dirt', riser=None,
        pad_border=None, pad_centre=None, junction_centre=None,
        edging=None, post=None, light=None),
    'paved': dict(
        title='Stage 2: cobblestone', mix='paved', riser='cobblestone_slab',
        pad_border=None, pad_centre=None, junction_centre=None,
        edging=None, post=None, light=None),
    'finished': dict(
        title='Stage 3: finished', mix='finished', riser='mix',
        pad_border='polished_andesite', pad_centre='chiseled_stone_bricks',
        junction_centre='chiseled_stone_bricks',
        edging='slab', post='deepslate_brick_wall', light='lantern'),
}

# ------------------------------------------------------------------ edgings
# How the finished path's edge is treated, swappable: build(..., edging='kerb'). Every
# option keeps the walking width exactly the path's width and leaves the light posts as
# they are (except G, posts='grid': the 10-line posts only, the bridge's gatepost).
# 'kind' says where it goes:
#   curb     a block on every cell just outside the path (on the grass, at walking level)
#   border   the path's own outer rows in another mix, flush (nothing outside)
#   shoulder the ground's top block just outside the path swapped, flush
#   verge    plants on some of the cells just outside the path
#   None     nothing: the path meets the grass
# The default for stage 3 stays 'slab' until one is chosen.
EDGINGS = {
    'slab': dict(
        letter='0', title='Slab curb (current)', kind='curb', block='deepslate_brick_slab',
        blocks='deepslate brick slabs on the grass just outside'),
    'none': dict(
        letter='A', title='No curb', kind=None,
        blocks='path meets the grass; lantern posts only'),
    'border': dict(
        letter='B', title='Flush inlaid border', kind='border', mix='deepslate',
        pad_border='border',
        blocks='outer rows a deepslate mix (bricks, cracked, tiles, cobbled), all flush'),
    'shoulder': dict(
        letter='C', title='Gravel shoulder', kind='shoulder', block='gravel',
        blocks='a 1-wide flush strip of gravel outside, grass beyond'),
    'kerb': dict(
        letter='D', title='Full-block kerb', kind='curb', block='stone_bricks',
        mix=[('stone_bricks', 0.7), ('mossy_stone_bricks', 0.3)],
        blocks='a 1-high row of stone bricks, about a third mossy'),
    'stairs': dict(
        letter='E', title='Bevelled stair curb', kind='curb', block='stone_brick_stairs',
        blocks='stone brick stairs, the slope facing away from the path'),
    'verge': dict(
        letter='F', title='Planted verge', kind='verge', block='azalea',
        every=3, flowers=('poppy', 'dandelion', 'cornflower'),
        blocks='azalea bushes every 3 blocks, flowers between'),
    # USER: "I don't want fences on the side of the path because we couldn't jump over
    # it. But we could use a similar material like stone at ground level to keep the
    # pattern and style consistent." The approved ward stone bridge's post grid
    # (post_grid.py) at ground level: the border rows are the bridge deck's kerb block
    # (polished andesite), a polished diorite block (the gatepost's cap, the bridge's
    # accent) is inlaid in the border on every world line ending in 0 or 5 (along the
    # run, as the light posts), and the lantern posts are the bridge's bank-end gatepost
    # (cobblestone, stone bricks, polished diorite, lantern), on the 10-lines only: no
    # landing or junction posts.
    'matched': dict(
        letter='G', title='Bridge-matched border', kind='border', mix=[(G.BORDER, 1.0)],
        pad_border='border', mark=G.MARK, mark_every=G.POST_EVERY, posts='grid',
        blocks='flush polished andesite border, polished diorite on every 5-line; '
               'the bridge\'s gatepost with its lantern on the 10-lines'),
}
EDGE_SALT = 11       # view only: hash salt for the kerb's mossy mix

# Paved alternatives: the same stage 2 with another surface (cheap swaps).
PAVED_ALTERNATIVES = {
    'cobblestone': dict(STAGES['paved']),
    'mossy': dict(STAGES['paved'], title='Stage 2 option: mossy cobblestone mix',
                  mix='paved_mossy'),
    # gravel has no slab and falls: it needs a block under it (the dirt is there) and
    # cobblestone slabs for the half steps.
    'gravel': dict(STAGES['paved'], title='Stage 2 option: gravel', mix='gravel'),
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


def brush(cells, corners=(), half=HALF, narrow=0, narrow_half=1):
    """Centreline -> {cell: index of the centreline cell that laid it}: every centreline
    block plus `half` blocks either side across its arrival step, and the full square
    (2 half + 1 each way) round every corner waypoint, which fills the outside of a bend.
    The last `narrow` centreline blocks are laid `narrow_half` either side instead (the
    taper to a narrower bridge)."""
    out = {}
    n = len(cells)
    for i, ((x, z), (dx, dz)) in enumerate(zip(cells, steps(cells))):
        hw = narrow_half if i >= n - narrow else half
        px, pz = -dz, dx                       # across the step
        for k in range(-hw, hw + 1):
            out.setdefault((x + k * px, z + k * pz), i)
    index = {c: i for i, c in enumerate(cells)}
    for cx, cz in corners:
        for i in range(-half, half + 1):
            for k in range(-half, half + 1):
                out.setdefault((cx + i, cz + k), index[(cx, cz)])
    return out


def _cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


# ------------------------------------------------------------------ layout
@dataclass
class Path:
    """One path: waypoints and which ends are open (carry on beyond the picture).
    `narrow_end` blocks at the end are laid `narrow_width` wide (a taper to a bridge)."""
    name: str
    waypoints: list
    open_start: bool = False
    open_end: bool = True
    posts: bool = True
    width: int = WIDTH
    narrow_end: int = 0
    narrow_width: int = 3

    def __post_init__(self):
        self.cells = centreline(self.waypoints)
        self.steps = steps(self.cells)
        self.corners = [tuple(c) for c in self.waypoints[1:-1]]
        self.half = self.width // 2
        # the axis each centreline cell is measured along for the post rule: 0 (x) on a
        # run heading east-west or at 45 degrees, 1 (z) heading north-south
        self.axes = []
        for a, b in zip(self.waypoints, self.waypoints[1:]):
            ax = 0 if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 1
            if not self.axes:
                self.axes.append(ax)
            self.axes += [ax] * len(_line(tuple(a), tuple(b)))

    def brushed(self):
        return brush(self.cells, self.corners, self.half, self.narrow_end,
                     self.narrow_width // 2)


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
    width: int = WIDTH

    @property
    def half(self):
        return self.width // 2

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
        h = self.half
        return {(cx + i, cz + k) for cx, cz in self.junctions
                for i in range(-h, h + 1) for k in range(-h, h + 1)}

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
                for k in range(-p.half - 1, p.half + 2):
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

    def post_cells(self, grid_only=False):
        """Line posts on the world's 10-lines (see post_lines; one side by the tens digit,
        or a pair with POST_PAIRS), away from junctions and other posts, plus the
        junctions' corner posts and the landing's posts. grid_only: the 10-line posts
        alone (edging G): no landing or junction posts, and none skipped near a
        junction."""
        curbs = self.curb_cells()
        walk = set(self.path_cells()) | self.pad_cells()
        posts = set()
        if not grid_only:
            posts |= set(self.pad_posts)
            for jc, kind in self.junctions.items():
                posts |= set(self.junction_posts(jc, kind))
        clear = self.half + 2
        for c, axis in self.post_lines():
            if not grid_only and any(_cheb(c, j) <= clear for j in self.junctions):
                continue
            tens = (c[axis] // POST_EVERY) % 2
            sides = (-1, 1) if POST_PAIRS else ((-1,) if tens == 0 else (1,))
            across = 1 - axis
            for s in sides:
                q = None
                for k in range(1, POST_REACH + 1):
                    t = list(c)
                    t[across] += s * k
                    if tuple(t) not in walk:
                        q = tuple(t)
                        break
                if q in curbs and all(_cheb(q, o) > POST_GAP for o in posts):
                    posts.add(q)
        return posts & curbs

    def junction_posts(self, centre, kind):
        """A crossing gets a post on each of its four outer corners; a tee on the two
        corners of the branch mouth and one on the far curb, facing the branch."""
        cx, cz = centre
        r = self.half + 1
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


def build(w, layout, stage, height, roles=None, edging=None):
    """Lay `layout` in stage `stage` ('dirt' | 'paved' | 'finished', or a role dict) on a
    World whose ground is already laid with height(x, z) as the walking level. `edging`
    names an entry of EDGINGS (default: the stage's own). Returns a dict of the cell sets
    used (for labels and tests) and `surface`, the block laid on every cell."""
    R = roles or STAGES[stage]
    ek = edging or R['edging']
    E = EDGINGS[ek] if ek else {'kind': None}
    cells = layout.path_cells()
    pad = layout.pad_cells()
    rise = risers(layout, height)
    outside = layout.curb_cells()
    walk = set(cells) | pad
    border = set()
    if E['kind'] == 'border':
        border = {(x, z) for (x, z) in walk
                  if any((x + i, z + k) in outside for i in (-1, 0, 1) for k in (-1, 0, 1))}
    if layout.pad:
        x0, x1, z0, z1 = layout.pad
        pad_mid = ({(x0 + x1) // 2, (x0 + x1 + 1) // 2}, (z0 + z1) // 2)
    marks = set()
    if E.get('mark'):
        marks = mark_cells(layout, border, E['mark_every'])

    def surface(x, z):
        if R['junction_centre'] and (x, z) in layout.junctions:
            return R['junction_centre']
        if (x, z) in marks:
            return E['mark']
        if (x, z) in border:
            return pick(E['mix'], x, z)
        if (x, z) in pad:
            if R['pad_centre'] and x in pad_mid[0] and z == pad_mid[1]:
                return R['pad_centre']
            if R['pad_border'] and (x in (x0, x1) or z in (z0, z1)):
                if E.get('pad_border') == 'border':
                    return pick(E['mix'], x, z)
                return R['pad_border']
        return pick(R['mix'], x, z)

    laid = {}
    for (x, z) in sorted(walk):
        laid[(x, z)] = b = surface(x, z)
        w.put(x, height(x, z) - 1, z, b)
    for (x, z), d in sorted(rise.items()):
        if R['riser'] is None:
            continue
        b = R['riser']
        if b == 'mix':
            b = RISER_OF.get(laid[(x, z)], 'stone_brick_stairs')
        h = height(x, z)
        if b.endswith('_stairs'):
            w.put(x, h, z, b, facing=FACING[d], half='bottom')
        else:
            w.put(x, h, z, b, half='bottom')
    grid = E.get('posts') == 'grid'
    posts = layout.post_cells(grid_only=grid) if R['post'] else set()
    edge = _edging(w, E, outside - posts, walk, height)
    for (x, z) in sorted(posts):
        h = height(x, z)
        if grid:                                  # the bridge's gatepost (post_grid.py)
            G.put_post(w.put, x, h, z, lit=True)
        else:
            w.fill(x, h, z, x, h + POST_H - 1, z, R['post'])
            w.put(x, h + POST_H, z, R['light'])
    return dict(cells=cells, centre=layout.centre_cells(), pad=pad, risers=rise,
                posts=posts, curbs=edge, border=border, marks=marks, edging=E, surface=laid,
                lantern_dy=G.GATEPOST_H if grid else POST_H,
                post_block=G.GATEPOST[0] if grid else R['post'])


def mark_cells(layout, border, every):
    """The border cells on a world line (along the run) that is a multiple of `every`:
    x on a run heading east-west or at 45 degrees, z heading north-south (the light
    posts' rule, post_lines). On the landing pad's border, x along its front and back
    rows and z along its sides."""
    out = set()
    for c, (p, i) in layout.path_cells().items():
        if c in border and c[p.axes[i]] % every == 0:
            out.add(c)
    if layout.pad:
        x0, x1, z0, z1 = layout.pad
        for (x, z) in border & layout.pad_cells():
            if (z in (z0, z1) and x % every == 0) or (x in (x0, x1) and z % every == 0):
                out.add((x, z))
    return out


def _edging(w, E, outside, walk, height):
    """Put edging E on the cells just outside the path (posts excluded); returns the
    cells it changed outside the path."""
    kind, out = E['kind'], set()
    for (x, z) in sorted(outside):
        h = height(x, z)
        if kind == 'curb':
            b = pick(E['mix'], x, z, EDGE_SALT) if E.get('mix') else E['block']
            if b.endswith('_slab'):
                w.put(x, h, z, b, half='bottom')
            elif b.endswith('_stairs'):
                # the high back toward the path: the slope faces away from it
                d = next((d for d in DIRS if (x + d[0], z + d[1]) in walk), None)
                if d is None:            # an outer corner, only diagonal to the path
                    d = next((a, b2) for a in (-1, 1) for b2 in (-1, 1)
                             if (x + a, z + b2) in walk)
                    d = (d[0], 0) if (x, z + d[1]) in outside else (0, d[1])
                w.put(x, h, z, b, facing=FACING[d], half='bottom')
            else:
                w.put(x, h, z, b)
        elif kind == 'shoulder':
            w.put(x, h - 1, z, E['block'])
        elif kind == 'verge':
            k = (x * 7 + z * 13) % E['every']
            if k == 0:
                w.put(x, h, z, E['block'])
            elif k == 1:
                fl = E['flowers']
                w.put(x, h, z, fl[(x * 3 + z * 5) % len(fl)])
            else:
                continue
        else:
            continue
        out.add((x, z))
    return out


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
