"""Greymantle path kit: a 5-wide path in the stone arch bridge's materials, laid from
centreline waypoints. 5 wide = a 3-wide walk with a 1-block outer edge row each side,
every row FLUSH (no curb, no kerb step, no fences). The light posts stand ON the edge
rows. Built in one of three stages on the SAME cells, so an upgrade is a block swap
(STAGES, ORDERS; Derek leans "one go", order A):

    1 dirt + torches            dirt path walk (a little coarse dirt and gravel), coarse
                                dirt edge rows with grass creeping in, a torch on one
                                cobblestone on every cell a light post will take
    2 cobblestone + light posts cobblestone walk (mossy cobblestone, andesite, a little
                                gravel, never 3 of one block in a row), the weathered
                                stone-brick edge rows, and the final lantern posts
    3 finished chevron          the randomised chevron walk and chiseled inlays on the
                                5s; edge rows and posts as stage 2

Order B (comparison only) puts the lantern posts on the dirt first ('dirt_posts'), then
goes straight to the finished stone.

The finished path is Derek's pick of the ten proposals (proposals.py), proposal 10, the
chevron walk, made more random as he asked: "The closest to my vision is the chevron
one. I don't want straight lines of blocks like the others. I'll probably be more random
with the interior texturing than Chevron though." Across it from one side to the other:

    edge row   stone bricks (weathered)    the final bridge deck's face row (PR 114:
               chiseled on the 5s           Derek's 20-block-bay bridge, flush, 5 wide),
                                           the row its rail and posts stand on; a flush
                                           chiseled stone-brick inlay where the path
                                           crosses an in-game line ending in 5
    walk       a hashed per-block mix      3 wide, no straight lines: stone bricks,
               with a faint chevron        polished andesite, a little cracked and mossy
                                           stone brick, andesite and cobblestone, picked
                                           per block by world position; every 2 blocks
                                           along, the chevron band (a V across the walk,
                                           bending with the path) leans the
                                           mix toward andesite or toward stone brick,
                                           and never 3 of one block or 4 of one look
                                           (brick, smooth andesite, cobble) in a row
                                           along x or z (RULES)
    edge row   stone bricks (weathered), chiseled on the 5s

The bridge deck is 5 wide with a 3-wide walk too, so a path meeting it lines up row for
row (no taper). The light posts are the bridge's grid lantern posts, block for block
(one stone brick, two stone-brick walls, a lantern on top, level with the bridge's
bank-end lanterns: the castle wall's lantern post), standing on the edge rows on the
in-game 0-lines, a pair across the path as the bridge has one on each face. The bridge's
block posts (x ending in 5) and its wall rail are its railing, so the path has neither;
the path marks its 5s with the flush chiseled inlays instead.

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
3. Walk (finished stage; the rough stages pick from one flat mix, stage 2 with the
   same-block rule only). Every walk block is picked from the walk mix by its world
   position, leaning toward andesite or stone brick by its chevron band (along the
   centreline in steps of 2, less one per block out from it, so the bands bend into Vs
   and turn with the path; round a corner square they ring the corner), then any three
   the same in a row along x or z have their middle block re-picked. `walk_blocks()`.
4. Heights. Every path cell takes the ground height of its own cell; slopes only on
   straight runs, at most one block up per two along. A half step is a row of slabs
   right across all 5 rows (the edge rows step with the walk, so they stay flush).
5. Posts (stages 2 and 3; stage 1 stands a torch on a cobblestone on the same cells).
   Where a run crosses an in-game line ending in 0 (x = ..0
   heading east-west or at 45 degrees, z = ..0 heading north-south), walk across from
   the centreline along that line to each edge row and stand a lantern post on it: a
   pair, one each side, as the bridge's lantern posts on both its faces (POST_PAIRS;
   off, one post on the -z / -x side when the tens digit is even, +z / +x when odd).
   `Layout.post_cells()`. Where it crosses a line ending in 5, the edge block on that
   line each side is chiseled stone bricks, flush (`Layout.inlay_cells()`; stage 3).

Coordinates as everywhere in the repo: x left to right, y up, z into the picture. A
cell's "height" h is the walking level: its surface block sits at y = h - 1.

The kit knows no scene layout; path.py lays out the showcase and renders it.
"""
from __future__ import annotations

import math
import os
import random
import zlib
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

# ------------------------------------------------------------------ the finished walk
WALK = 'chevron'     # STAGES marker: the walk's blocks come from walk_blocks()
CHEVRON_BAND = 2     # ESTIMATE (proposal 10 had bands 1 long, which on a 3-wide walk read
                     # as a checkerboard): each chevron band is 2 blocks along the
                     # centreline, so a V is 2 dark, 2 light
WALK_MIX = {         # USER (Derek: chevron, "more random with the interior texturing"):
                     # weights per chevron band; the blocks are the final bridge's walk and
                     # masonry blocks (PR 114: paving stone bricks, kerb polished andesite,
                     # its weathering mix cracked / mossy, its footing cobblestone) plus
                     # plain andesite; the weights are ESTIMATE: about 70 % of a band's
                     # blocks are its own look (smooth andesite or brick), enough for the
                     # Vs to show through the mix but not as lines
    'dark': (('polished_andesite', 50), ('andesite', 20), ('stone_bricks', 14),
             ('cracked_stone_bricks', 6), ('mossy_stone_bricks', 3), ('cobblestone', 7)),
    'light': (('stone_bricks', 46), ('cracked_stone_bricks', 15), ('mossy_stone_bricks', 10),
              ('polished_andesite', 13), ('andesite', 8), ('cobblestone', 8)),
    'plain': (('stone_bricks', 32), ('polished_andesite', 30), ('andesite', 12),
              ('cracked_stone_bricks', 11), ('mossy_stone_bricks', 7), ('cobblestone', 8)),
}                    # 'plain': walk with no chevron band (the landing pad's sides)
LOOKS = {            # what reads as "the same block" from a few blocks off: the three
                     # looks of the walk mix (the chiseled centres stand alone)
    'stone_bricks': 'brick', 'cracked_stone_bricks': 'brick', 'mossy_stone_bricks': 'brick',
    'polished_andesite': 'smooth', 'andesite': 'smooth', 'cobblestone': 'cobble',
}
WALK_MAX_RUN = 2     # USER (Derek: "I don't want straight lines of blocks"): at most 2 of
                     # one block in a row along x or z anywhere on the walk
WALK_MAX_LOOK_RUN = 3   # ESTIMATE (from the same): at most 3 of one look (LOOKS: brick,
                     # smooth andesite, cobble) in a row; stricter (2) runs out of looks on
                     # a 3-wide walk and floods it with cobblestone
WALK_SALT = 'greymantle-path-walk'   # the hash salt (any fixed text; changing it reshuffles)
SLAB_FOR = {         # the half step on a walk cell is its own block's slab (no cracked
                     # stone-brick slab exists in game: stone-brick slab)
    'stone_bricks': 'stone_brick_slab', 'cracked_stone_bricks': 'stone_brick_slab',
    'mossy_stone_bricks': 'mossy_stone_brick_slab', 'polished_andesite': 'polished_andesite_slab',
    'andesite': 'andesite_slab', 'cobblestone': 'cobblestone_slab',
    'chiseled_stone_bricks': 'stone_brick_slab',
    'mossy_cobblestone': 'mossy_cobblestone_slab',
    'gravel': 'cobblestone_slab',       # no gravel slab in game: the cobblestone slab
}
INLAY_EVERY = 10     # USER (via proposal 10 and the bridge's block posts, PR 114): a chiseled
INLAY_AT = 5         # inlay in each edge row where the path crosses an in-game line ending in 5


def _hash01(c, salt):
    return random.Random(zlib.crc32(f'{c}{salt}'.encode())).random()


def pick(mix, c, salt='', exclude=()):
    """A fixed choice from (name, weight) pairs by cell c's world position (and salt),
    leaving out the names in `exclude`."""
    mix = [(n, f) for n, f in mix if n not in exclude]
    r = _hash01(c, salt) * sum(f for _, f in mix)
    for name, f in mix:
        if r < f:
            return name
        r -= f
    return mix[-1][0]


def band(along, across):
    """The chevron band of a walk cell: 'dark' or 'light', from its distance along the
    centreline less its distance out from it, in bands of CHEVRON_BAND."""
    return ('dark', 'light')[((along - abs(across)) // CHEVRON_BAND) % 2]


def look(name):
    """The look of a walk block (LOOKS), or the block itself."""
    return LOOKS.get(name, name)


def _same(name):
    return name


RULES = ((_same, WALK_MAX_RUN + 1), (look, WALK_MAX_LOOK_RUN + 1))   # (key, run length)


def runs(blocks, cells=None, rules=RULES):
    """Every straight run (along x or z) in `cells` that breaks a rule: n cells in a row
    whose blocks in `blocks` ({cell: name}) all have the same key (by default 3 of one
    block or 4 of one look): [(first cell, (dx, dz), key function, key)]."""
    cells = set(blocks) if cells is None else cells
    out = []
    for key, n in rules:
        for (x, z) in sorted(cells):
            for dx, dz in ((1, 0), (0, 1)):
                line = [(x + k * dx, z + k * dz) for k in range(n)]
                if all(c in cells for c in line) and len({key(blocks[c]) for c in line}) == 1:
                    out.append(((x, z), (dx, dz), key, key(blocks[(x, z)])))
    return out


def _makes_run(blocks, c, name, rules=RULES):
    """Would block `name` on cell c complete a run that breaks a rule?"""
    for key, n in rules:
        k = key(name)
        for dx, dz in ((1, 0), (0, 1)):
            for s in range(-(n - 1), 1):
                line = [(c[0] + (s + i) * dx, c[1] + (s + i) * dz) for i in range(n)]
                if all(q == c or (q in blocks and key(blocks[q]) == k) for q in line):
                    return True
    return False


def walk_blocks(cells, bands, fixed=None, salt=WALK_SALT, mixes=None, rules=RULES):
    """{cell: block} for the walk cells: each picked from mixes[its band] (default
    WALK_MIX; bands: {cell: 'dark' | 'light'}, missing = 'plain') by world position,
    then, until none is left, the second cell of every run that breaks a rule (RULES: 3
    of one block, 4 of one look, along x or z) re-picked from the mix without any block
    that would still make a run there. `fixed` ({cell: block}, the junction and pad
    centres) are set and kept. The rough stages pass their own mix and rules."""
    fixed = fixed or {}
    mixes = mixes or WALK_MIX
    out = {c: fixed.get(c) or pick(mixes[bands.get(c, 'plain')], c, salt) for c in cells}
    for k in range(1, 50):
        found = runs(out, set(out), rules)
        if not found:
            return out
        for (x, z), (dx, dz), key, val in found:
            mid = (x + dx, z + dz)
            if mid in fixed or key(out[mid]) != val:
                continue
            mix = mixes[bands.get(mid, 'plain')]
            ex = {n for n, _ in mix if key(n) == val or _makes_run(out, mid, n, rules)}
            if len(ex) == len(mix):
                ex = {n for n, _ in mix if key(n) == val}
            out[mid] = pick(mix, mid, f'{salt}/{k}', exclude=ex)
    raise RuntimeError('walk_blocks: runs left after 50 passes')


# ------------------------------------------------------------------ stages
# Derek: "I still want to have a transition from dirt path to stone path and maybe even a
# 3rd major transition. Should the path transition from dirt and torches to dirt and light
# posts then stone path, or dirt to stone path with light posts in one go? I'm leaning one
# go". So the default progression (ORDERS 'A', one go) is dirt + torches, then cobblestone
# + the final light posts together, then the finished chevron; order B (posts on the dirt
# first, 'dirt_posts') is drawn only for comparison. Every stage lays the same cells, the
# torches stand where the posts will (post_cells()), so an upgrade is a block swap.
DIRT_WALK = (('dirt_path', 70), ('coarse_dirt', 20), ('gravel', 10))   # ESTIMATE (task:
                     # "light mix: dirt path, coarse dirt, a little gravel"); dirt path is
                     # most of it, so no run rule: a worn track may have runs
DIRT_EDGE = (('coarse_dirt', 70), ('grass_block', 18), ('dirt', 12))   # ESTIMATE: rough
                     # coarse-dirt edge rows with grass creeping in, so the track's side
                     # reads ragged but its 5-wide footprint stays clear
COBBLE_WALK = (('cobblestone', 48), ('mossy_cobblestone', 23), ('andesite', 23),
               ('gravel', 6))   # ESTIMATE (task: "mix cobblestone, mossy cobblestone,
                     # andesite, a little gravel")
COBBLE_RULES = ((_same, WALK_MAX_RUN + 1),)   # USER (Derek: "I don't want straight lines
                     # of blocks"): never 3 of one block in a row along x or z, as the
                     # finished walk; no look rule (cobble and mossy cobble are one look
                     # and most of the mix)
TORCH_BASE = 'cobblestone'   # ESTIMATE: stage 1's light is a torch on one cobblestone on
                     # the edge row, on the cell its lantern post will take (the post's
                     # stone brick replaces the cobblestone, the walls and lantern the torch)
TORCH = 'torch'

# One table per stage. edge: a block or a (name, weight) mix picked per cell; walk: the
# walk's mix (a (name, weight) list), or WALK for the randomised chevron (walk_blocks()
# with WALK_MIX and the chevron bands); walk_rules: the no-straight-lines rules for that
# mix (() = none); the junction and pad centres (None = the walk's own pick); inlay: the
# edge cells on the 5-lines (None = plain edge); edge_slab / walk_slab: the half step
# (None = whole-block steps; SLAB_FOR = each walk cell's own block's slab); lights:
# 'torch' (a torch on a cobblestone on every post cell), 'post' (the bridge's lantern
# post) or None; weather: the edge rows' stone bricks weather by the style's mix.
STAGES = {
    'dirt': dict(
        title='1 Dirt + torches', short='dirt + torches',
        edge=DIRT_EDGE, walk=DIRT_WALK, walk_rules=(),
        junction_centre=None, pad_centre=None, inlay=None,
        edge_slab=None, walk_slab=None, lights='torch', weather=False),
    'paved': dict(
        title='2 Cobblestone + light posts', short='cobblestone + light posts',
        edge='stone_bricks', walk=COBBLE_WALK, walk_rules=COBBLE_RULES,
        junction_centre=None, pad_centre=None, inlay=None,
        edge_slab='stone_brick_slab', walk_slab=SLAB_FOR, lights='post', weather=True),
    'finished': dict(
        title='3 Finished chevron', short='finished chevron',
        # USER (Derek picked proposal 10, the chevron walk, "more random"): the edge rows
        # are the final bridge deck's weathered stone-brick face rows (PR 114, arch_kit
        # PALETTE 'wall') with chiseled stone-brick inlays ('feature') on the 5-lines; the
        # walk is the randomised chevron (WALK_MIX, walk_blocks()), every block one the
        # bridge's walk and masonry use; half steps are the slab of each cell's own block
        # (SLAB_FOR), stone-brick slabs on the edge rows
        edge='stone_bricks', walk=WALK, walk_rules=RULES,
        junction_centre='chiseled_stone_bricks', pad_centre='chiseled_stone_bricks',
        inlay='chiseled_stone_bricks',
        edge_slab='stone_brick_slab', walk_slab=SLAB_FOR, lights='post', weather=True),
    # Order B's middle step only (a comparison, not the default): the dirt track of
    # stage 1 with the final lantern posts in place of the torches
    'dirt_posts': dict(
        title='Dirt + light posts', short='dirt + light posts',
        edge=DIRT_EDGE, walk=DIRT_WALK, walk_rules=(),
        junction_centre=None, pad_centre=None, inlay=None,
        edge_slab=None, walk_slab=None, lights='post', weather=False),
}
ORDERS = {           # the two upgrade orders Derek asked about
    'A': dict(title='A: one go (default)', stages=('dirt', 'paved', 'finished'),
              note='dirt + torches, then cobblestone and the light posts together, then the chevron'),
    'B': dict(title='B: posts on the dirt first', stages=('dirt', 'dirt_posts', 'finished'),
              note='dirt + torches, then light posts on the dirt, then stone (the chevron)'),
}
ORDER = 'A'          # USER (Derek: "I'm leaning one go")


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

    def post_lines(self, every=POST_EVERY, at=0):
        """Every (centreline cell, axis) where a run crosses a world line ..0 (with
        every, at: lines v % every == at): axis 0 is a line x = 10 n (runs heading
        east-west, and 45-degree runs), axis 1 a line z = 10 n (runs heading
        north-south). One entry per line per run."""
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
                    if v % every == at and v not in seen:
                        seen.add(v)
                        out.append((c, axis))
        return out

    def _across(self, c, axis, s, cells):
        """The first cell of `cells` walking from centreline cell c across the run (along
        its line) to side s, at most POST_REACH out."""
        for k in range(1, POST_REACH + 1):
            t = list(c)
            t[1 - axis] += s * k
            if tuple(t) in cells:
                return tuple(t)
        return None

    def bands(self):
        """{walk cell: 'dark' | 'light'}, the chevron band of every walk cell a path laid:
        along = its centreline cell's index, across = its offset, from the piece that laid
        it closest to a centreline (the walk wins, as in brush()); a corner square's own
        cells take the corner's index and their ring round it. The landing pad's other
        cells have none ('plain')."""
        best = {}
        for p in self.paths:
            idx = {c: i for i, c in enumerate(p.cells)}
            for i, ((x, z), (dx, dz)) in enumerate(zip(p.cells, p.steps)):
                for k in range(-WALK_HALF, WALK_HALF + 1):
                    c = (x - k * dz, z + k * dx)
                    if abs(k) < best.get(c, (99,))[0]:
                        best[c] = (abs(k), i, k)
            for cx, cz in p.corners:
                i = idx[(cx, cz)]
                for a in range(-WALK_HALF, WALK_HALF + 1):
                    for b in range(-WALK_HALF, WALK_HALF + 1):
                        c, d = (cx + a, cz + b), max(abs(a), abs(b))
                        if d < best.get(c, (99,))[0]:
                            best[c] = (d, i, d)
        walk = self.walk_cells()
        return {c: band(i, k) for c, (_, i, k) in best.items() if c in walk}

    def inlay_cells(self):
        """Chiseled inlays: the edge cell each side on every world line ending in 5 a run
        crosses, away from junctions (as the line posts), off the landing pad, not under
        a post and not within POST_GAP of another inlay (where a bend's two runs both
        cross the same line)."""
        edge, pad, posts = self.edge_cells(), self.pad_cells(), self.post_cells()
        out = set()
        for c, axis in self.post_lines(INLAY_EVERY, INLAY_AT):
            if any(_cheb(c, j) <= JUNCTION_CLEAR for j in self.junctions):
                continue
            for s in (-1, 1):
                q = self._across(c, axis, s, edge)
                if (q and q not in pad and q not in posts
                        and all(_cheb(q, o) > POST_GAP for o in out)):
                    out.add(q)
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
            for s in sides:
                q = self._across(c, axis, s, edge)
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
    """Lay `layout` in stage `stage` (a key of STAGES) on a World whose ground is already
    laid with height(x, z) as the walking level. `edge` names an entry of EDGES (the
    stone-edged stages; default EDGE). Returns the cell sets (for labels and tests),
    `surface`, the block laid on every cell (the edge rows before weathering), `bands`,
    the finished walk's chevron bands, `posts` (lantern posts) and `torches`."""
    R = dict(STAGES[stage])
    if isinstance(R['edge'], str):  # the stone edge rows go in at stage 2 and stay
        E = EDGES[edge or EDGE]
        R['edge'], R['edge_slab'] = E['block'], E['slab']
    off = layout.offsets()
    edges = {c for c, k in off.items() if k > WALK_HALF}
    walk = set(off) - edges
    kerbs = layout.kerb_cells()
    pad = layout.pad_cells() - layout.fixed
    lit = layout.post_cells() if R['lights'] else set()
    posts = lit if R['lights'] == 'post' else set()
    torches = lit if R['lights'] == 'torch' else set()
    inlays = layout.inlay_cells() if R['inlay'] else set()
    special = {}                    # the junction and pad centres
    if R['junction_centre']:
        special.update({c: R['junction_centre'] for c in layout.junctions if c in walk})
    if R['pad_centre'] and layout.pad:
        x0, x1, z0, z1 = layout.pad
        mid = ((x0 + x1) // 2, (z0 + z1) // 2)
        if mid in walk:
            special[mid] = R['pad_centre']
    roles = {}
    for c in off:
        roles[c] = ('inlay' if c in inlays else 'edge' if c in edges
                    else 'junction_centre' if c in layout.junctions and c in special
                    else 'pad_centre' if c in special
                    else 'kerb' if c in kerbs else 'centre')
    bands = {}
    if R['walk'] == WALK:           # the finished walk: the randomised chevron
        bands = layout.bands()
        laid = walk_blocks(walk, bands, special)
    else:                           # a rough stage: one flat mix, its own rules
        laid = walk_blocks(walk, {}, special, salt=f'{WALK_SALT}/{R["walk"][0][0]}',
                           mixes={'plain': R['walk']}, rules=R['walk_rules'])
    for c in edges:
        laid[c] = (R['inlay'] if c in inlays else R['edge'] if isinstance(R['edge'], str)
                   else pick(R['edge'], c, f'{WALK_SALT}/edge'))
    surf = World()                  # the edge rows' stone bricks weather by the style's
    for c in sorted(off):           # mix (as the bridge's); the walk is mixed already
        if roles[c] == 'edge':
            surf.put(c[0], height(*c) - 1, c[1], laid[c])
    if R['weather']:
        Style('greymantle').weather(surf)
    for c in sorted(off):
        if roles[c] != 'edge':
            surf.put(c[0], height(*c) - 1, c[1], laid[c])
    for pos, b in surf.items():
        w.put(*pos, b.name, **b.props)
    rise = risers(layout, height)
    slabs = {}
    for c in sorted(rise):
        slab = R['edge_slab'] if c in edges else R['walk_slab']
        if isinstance(slab, dict):
            slab = slab[laid[c]]
        if slab:
            slabs[c] = slab
            w.put(c[0], height(*c), c[1], slab, half='bottom')
    for (x, z) in sorted(posts):           # the bridge's own lantern post builder
        A._lantern_post(w, x, height(x, z), z)
    for (x, z) in sorted(torches):         # stage 1: a torch on a cobblestone
        w.put(x, height(x, z), z, TORCH_BASE)
        w.put(x, height(x, z) + 1, z, TORCH)
    return dict(cells=set(off), edge=edges, walk=walk, kerb=kerbs,
                centre=layout.centre_cells(), pad=pad, risers=rise, slabs=slabs,
                posts=posts, torches=torches, inlays=inlays, surface=laid, roles=roles,
                bands=bands)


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
