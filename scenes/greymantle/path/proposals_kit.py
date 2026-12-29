"""Greymantle path proposals kit: the shared test piece and the block helpers the ten
path proposals (proposals.py) are laid with.

Every proposal keeps the standing path spec (USER): 5 blocks wide (a 3-wide walk between
two 1-block outer edge rows), every row flush at one level (no curb, no raised kerb),
no fence or wall railing, light posts standing on the edge rows. What they vary is the
blocks of the edge rows and the walk, where the posts and markers go, and how the side
of the path reads where the ground falls away below it. Every block is one the stone
arch bridge (bridges/stone-arch/arch_kit.py, PR 114) already uses.

The test piece is the same for all ten (so they compare cell for cell):

    a straight run heading east along z = 0 over world x -3 .. 25 (so the 0-lines
    x 0, 10, 20 and the 5-lines x 5, 15, 25 are all on it), a 90-degree bend round
    the corner waypoint (28, 0), and a short run heading +z (south) to z 13 (its
    0-line z 10 and 5-line z 5); grass on both sides, level with the path behind it
    (+z) and falling away FALL blocks in front of it (-z), so the path's side shows.

The path cells are laid by path_kit's own rule (centreline, brush, walk wins), so the
piece is the real 5-wide path, not a drawing of one. Walking level 0: the surface
blocks sit at y = -1, posts stand from y = 0.

Coordinates as everywhere in the repo: x left to right, y up, z into the picture.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import path_kit as K                   # noqa: E402  (the path's laying rule)
import arch_kit as A                   # noqa: E402  (the stone arch bridge: posts, palette)
from blockrender import World          # noqa: E402

# ------------------------------------------------------------------ dimensions
WIDTH = K.WIDTH        # USER: 5 wide overall
WALK_W = K.WALK_W      # USER: the walkable centre 3 wide
RUN_X0 = -3            # ESTIMATE (test piece): the run starts 3 before x 0 (open end)
CORNER = (28, 0)       # ESTIMATE (test piece): the bend's corner waypoint; its 5 x 5
                       # square (x 26..30) starts just past the 5-line x 25
BRANCH_Z1 = 13         # ESTIMATE (test piece): the run after the bend ends at z 13, past
                       # its 0-line z 10 (open end)
WAYPOINTS = [(RUN_X0, 0), CORNER, (CORNER[0], BRANCH_Z1)]
FALL = 2               # ESTIMATE (test piece): the ground in front falls 2 blocks, so the
                       # top 2 blocks of the path's side show
FALL_Z = -K.HALF - 1   # derived: the fallen ground starts right against the front edge row
EXTENT_X = (-4, 32)    # view only: grass laid round the piece
EXTENT_Z = (-4, 14)
POST_EVERY = 10        # USER (via the bridge, PR 114): lantern posts on world lines ending in 0
MARK_EVERY = 5         # USER (via the bridge, PR 114): block posts on lines ending in 5
WALK = 0               # walking level; surface blocks at WALK - 1

# The bridge's blocks, by its own palette names (arch_kit.PALETTE), so a proposal names
# what it borrows. Weathered stone bricks use the bridge's mix (arch_kit.WEATHER).
P = A.PALETTE
BRICK = P['wall']                 # stone bricks (weathered by the bridge's mix)
KERB = P['kerb']                  # polished andesite: the bridge's deck kerbs
PAVE = P['pave']                  # stone bricks: the bridge's deck paving
COBBLE = P['base']                # cobblestone: the bridge's plinth and footings
COBBLE_STAIRS = P['base_stairs']  # cobblestone stairs: its footing step
TRIM_STAIRS = P['trim_stairs']    # stone-brick stairs: its corbel course / cornice
CHISELED = P['feature']           # chiseled stone bricks: its keystones
DIORITE = P['accent_a']           # polished diorite: its voussoir rings
DEEPSLATE = P['accent_b']         # deepslate bricks: springers, buttress and cutwater caps
DEEPSLATE_STAIRS = P['accent_b_stairs']
MOSSY_MIX = (('mossy_stone_bricks', 45), ('stone_bricks', 35), ('cracked_stone_bricks', 20))
#                                 ESTIMATE (proposal 9): a heavier moss mix than the bridge's


def bricks(x, y, z, mix=A.WEATHER, salt=0):
    """The weathered stone brick for this position (the bridge's mix by default)."""
    return A._pick(mix, x, y, z, salt)


# ------------------------------------------------------------------ the test piece
def height(x, z):
    """Walking level of the ground: 0 on and behind the path, -FALL in front of it."""
    if z <= FALL_Z:
        return WALK - FALL
    return WALK


def layout():
    return K.Layout(paths=[K.Path('piece', WAYPOINTS, open_start=True, open_end=True,
                                  posts=False)])


@dataclass
class Piece:
    """The test piece in one World with the cell roles a proposal lays from, and the
    record of what it put where (posts, markers, the side treatment), for labels and
    tests."""
    w: World = field(default_factory=World)
    posts: set = field(default_factory=set)      # lantern posts (edge cells)
    markers: set = field(default_factory=set)    # one-block posts (edge cells)
    side: dict = field(default_factory=dict)     # (x, y, z) -> block, below grade

    def __post_init__(self):
        self.lay = layout()
        off = self.lay.offsets()
        self.cells = set(off)
        self.edge = {c for c, k in off.items() if k > K.WALK_HALF}
        self.walk = self.cells - self.edge
        self.kerb = self.lay.kerb_cells()
        self.centre = self.walk - self.kerb
        self.line = set(self.lay.centre_cells())
        K.ground(self.w, EXTENT_X[0], EXTENT_X[1], EXTENT_Z[0], EXTENT_Z[1], height,
                 depth=2, floor=-FALL)

    # ---- where a cell is
    def where(self, c):
        """(section, along, across) for cell c: section 'run' (heading +x, along = x,
        across = z), 'branch' (heading +z, along = z, across = x - corner x) or 'corner'
        (the 5 x 5 square round the bend, along None)."""
        x, z = c
        cx, cz = CORNER
        if x < cx - K.HALF:
            return 'run', x, z - cz
        if z > cz + K.HALF:
            return 'branch', z, x - cx
        return 'corner', None, None

    def on_line(self, c, every):
        _, along, _ = self.where(c)
        return along is not None and along % every == 0

    def lines(self, every, offset=0):
        """[(section, along value, [cells across the path on that line])] for every world
        line along % every == offset that crosses a straight part of the piece."""
        out = {}
        for c in self.cells:
            sec, along, _ = self.where(c)
            if along is not None and along % every == offset:
                out.setdefault((sec, along), []).append(c)
        return [(s, a, sorted(v)) for (s, a), v in sorted(out.items())]

    def edges_on(self, every, offset=0):
        """Edge cells on the lines (both sides)."""
        return [c for _, _, cs in self.lines(every, offset) for c in cs if c in self.edge]

    def front_edge(self):
        """Edge cells with fallen ground right in front of them (their side shows)."""
        return sorted(c for c in self.edge
                      if (c[0], c[1] - 1) not in self.cells and height(c[0], c[1] - 1) < WALK)

    def side_of(self, c):
        """-1 for the front / outer-corner side, +1 for the back / inner side."""
        sec, _, across = self.where(c)
        if sec == 'corner':
            return -1 if (c[1] < CORNER[1] or c[0] > CORNER[0]) else 1
        if sec == 'run':
            return -1 if across < 0 else 1
        return -1 if across > 0 else 1        # the branch's outer side is +x

    def outer_corner(self):
        cx, cz = CORNER
        return (cx + K.HALF, cz - K.HALF)

    # ---- laying
    def surface(self, c, name):
        self.w.put(c[0], WALK - 1, c[1], name)

    def under(self, c, name, dy=1, **props):
        """A block below the surface of cell c (dy = 1: the course right under it)."""
        pos = (c[0], WALK - 1 - dy, c[1])
        self.w.put(*pos, name, **props)
        self.side[pos] = name

    def outside(self, c, name, dy=1, **props):
        """A block in front of front-edge cell c (one -z), dy below the surface: on the
        fallen ground, below walking level, so the path stays 5 wide where you walk."""
        pos = (c[0], WALK - 1 - dy, c[1] - 1)
        self.w.put(*pos, name, **props)
        self.side[pos] = name

    def lantern(self, c, body=None):
        """The bridge's lantern post on edge cell c (arch_kit._lantern_post): a stone
        brick at walking level, two stone-brick walls, the lantern at walk + 3. `body`
        replaces the bottom brick (a proposal's variation)."""
        A._lantern_post(self.w, c[0], WALK, c[1])
        if body:
            self.w.put(c[0], WALK, c[1], body)
        self.posts.add(c)

    def marker(self, c, name=None):
        """The bridge's block post (arch_kit._block_post): one weathered stone brick at
        walking level on edge cell c. `name` replaces it."""
        A._block_post(self.w, c[0], WALK, c[1])
        if name:
            self.w.put(c[0], WALK, c[1], name)
        self.markers.add(c)

    def pave(self, edge, kerb=KERB, centre=PAVE, weather=A.WEATHER):
        """The base pattern: every cell's surface by role. Each role is a block name or a
        function (piece, cell) -> name. Stone bricks weather with `weather`."""
        for c in sorted(self.cells):
            spec = edge if c in self.edge else kerb if c in self.kerb else centre
            name = spec(self, c) if callable(spec) else spec
            if name == 'stone_bricks' and weather:
                name = bricks(c[0], WALK - 1, c[1], weather)
            self.surface(c, name)

    def lantern_pairs(self, body=None, corner=True):
        """Lantern posts on both edge rows on every 0-line (as the bridge's on both its
        faces), and one on the bend's outer corner."""
        for c in self.edges_on(POST_EVERY):
            self.lantern(c, body)
        if corner:
            self.lantern(self.outer_corner(), body)

    def top(self, c):
        """A label point on top of cell c's surface."""
        return (c[0] + 0.5, WALK, c[1] + 0.5)

    def mark_top(self, c):
        """A label point on top of a block post on cell c."""
        return (c[0] + 0.5, WALK + 1, c[1] + 0.5)

    def post_top(self, c):
        return (c[0] + 0.5, WALK + 3.5, c[1] + 0.5)

    def face(self, c, dy=1):
        """A label point on the front face of front-edge cell c, dy courses down."""
        return (c[0] + 0.5, WALK - dy + 0.5, c[1])
