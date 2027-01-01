"""Walkability: can a player cross a World from one point to another without jumping?

A small, generic check over the block grid, for routes through a build (bridges,
terraces, stairs between floors). It follows how a player moves in the game,
on a half-block grid:

- Every block cell is split into 2 x 2 quarters, each with the solid height
  ranges the block fills there: a full block fills its whole cell, a bottom
  slab the lower half, a stair its lower half plus the back half (or the
  quarters of an inner or outer corner, as the stair connects in the game).
  Walls, fences and fence gates stand 1.5 high and are never stood on.
  Plants, torches, ladders, doors (the player opens them), carpets and signs
  do not get in the way; anything else (lanterns, panes, beds) fills its cell.
- The player is a square window of quarters: 2 x 2 (one block, a little wider
  than a real player, 0.6) or, with wide=True, 4 x 4 (two blocks: a path at
  least two blocks wide). Its feet stand on the highest solid top under the
  window, and it needs `headroom` blocks of clear space above them over the
  whole window.
- The window moves half a block at a time in x or z, rising or falling at most
  half a block per move (the game's step height is 0.6): a bare full-block step
  cannot be climbed, a slab step or a stair can. Moves are symmetric, so every
  route can be walked both ways, with no jumps up and no drops down.
- With wide=True every quarter under the window must also carry a solid top,
  neighbouring quarters differing by at most half a block: a continuous
  surface two blocks wide (a slope of stairs or slabs is fine; a gap, a ledge
  or a one-wide stair beside a lower floor is not). Posts and merlons on the
  path fail the headroom.

Points are (x, y, z): the cell (x, z) and the floor top y (a half for a slab,
e.g. 230.5). Coordinates follow the library: x right, y up, z into the build.

    from blockrender.walk import Walker
    wk = Walker(world, box=((x0, y0, z0), (x1, y1, z1)))
    wk.connected((ax, 230, az), (bx, 230, bz), wide=True)   # True / False
"""
from __future__ import annotations

from collections import deque

from .palette import material

# shapes a player walks through (no collision, or a door the player opens)
PASSABLE = frozenset({'cross', 'torch', 'candle', 'ladder', 'door', 'banner', 'hanging_sign', 'wall_sign',
                      'item_frame', 'lever', 'button', 'crop', 'carpet', 'rail', 'portal', 'cocoa',
                      'lava'})
TALL = frozenset({'wall', 'fence', 'fence_gate'})      # collide 1.5 high, never stood on
QUARTERS = ((0, 0), (1, 0), (0, 1), (1, 1))           # (i, j): x half, z half of a cell
SIDE = {'+x': lambda i, j: i == 1, '-x': lambda i, j: i == 0,
        '+z': lambda i, j: j == 1, '-z': lambda i, j: j == 0}


def quarter_solids(world, pos, b):
    """{(i, j): [(lo, hi, standable)]} in half blocks, block-local, for a placed block."""
    shape = b.get('shape', material(b.name).shape)
    if shape in PASSABLE:
        return {}
    if shape in TALL:
        return {q: [(0, 3, False)] for q in QUARTERS}
    if shape == 'slab':
        if b.get('half', 'bottom') == 'top':
            return {q: [(1, 2, True)] for q in QUARTERS}
        return {q: [(0, 1, True)] for q in QUARTERS}
    if shape == 'stairs':
        from .shapes import stair_shape, OPP
        facing = b.get('facing', '+z')
        kind, side = stair_shape(world, pos, b)
        back = SIDE[facing]
        if kind == 'outer':
            high = [q for q in QUARTERS if back(*q) and SIDE[side](*q)]
        elif kind == 'inner':
            high = [q for q in QUARTERS if back(*q) or SIDE[side](*q)]
        else:
            high = [q for q in QUARTERS if back(*q)]
        if b.get('half', 'bottom') == 'top':          # upside down: the top half is whole
            return {q: [(1, 2, True)] + ([(0, 1, False)] if q in high else []) for q in QUARTERS}
        return {q: [(0, 2, True)] if q in high else [(0, 1, True)] for q in QUARTERS}
    if shape == 'full':
        return {q: [(0, 2, True)] for q in QUARTERS}
    return {q: [(0, 2, False)] for q in QUARTERS}     # lanterns, panes, beds...: in the way


class Walker:
    """The solid quarters of a World inside `box` ((x0, y0, z0), (x1, y1, z1), inclusive block
    coordinates; None: all of it) and the player's moves over them."""

    def __init__(self, world, box=None, headroom=2.0):
        self.head = int(round(headroom * 2))
        self.cols = {}                    # (qx, qz) -> [(lo, hi, standable)] in half blocks, world y
        for (x, y, z), b in world.blocks.items():
            if box is not None:
                (x0, y0, z0), (x1, y1, z1) = box
                if not (x0 <= x <= x1 and y0 - 2 <= y <= y1 + 4 and z0 <= z <= z1):
                    continue
            for (i, j), parts in quarter_solids(world, (x, y, z), b).items():
                col = self.cols.setdefault((2 * x + i, 2 * z + j), [])
                col.extend((2 * y + lo, 2 * y + hi, st) for lo, hi, st in parts)
        self._cache = {}

    # ---- the player window
    def _top(self, qx, qz, h):
        """The highest standable solid top at or below h + 1 (half a block up) in quarter column
        (qx, qz), or None."""
        best = None
        for lo, hi, st in self.cols.get((qx, qz), ()):
            if st and hi <= h + 1 and (best is None or hi > best):
                best = hi
        return best

    def _clear(self, qx, qz, h):
        """No solid in quarter column (qx, qz) between h and h + headroom."""
        top = h + self.head
        return not any(lo < top and hi > h for lo, hi, _ in self.cols.get((qx, qz), ()))

    def settle(self, qx, qz, h, n, wide):
        """Where an n x n window at quarter (qx, qz) comes to rest when the feet were at h: the new
        feet height (within half a block of h), or None when the player cannot stand there."""
        key = (qx, qz, h, n, wide)
        if key in self._cache:
            return self._cache[key]
        cells = [(qx + a, qz + c) for a in range(n) for c in range(n)]
        tops = [self._top(x, z, h) for x, z in cells]
        known = [t for t in tops if t is not None]
        out = None
        if known:
            h2 = max(known)
            if h2 >= h - 1 and all(self._clear(x, z, h2) for x, z in cells):
                if not wide or self._smooth(tops, n):
                    out = h2
        self._cache[key] = out
        return out

    @staticmethod
    def _smooth(tops, n):
        """Wide: every quarter under the window has a top and neighbouring quarters differ by at most
        half a block (a continuous surface: a slope of stairs or slabs, no gap, ledge or post)."""
        if any(t is None for t in tops):
            return False
        for a in range(n):
            for c in range(n):
                t = tops[a * n + c]
                if a + 1 < n and abs(t - tops[(a + 1) * n + c]) > 1:
                    return False
                if c + 1 < n and abs(t - tops[a * n + c + 1]) > 1:
                    return False
        return True

    def positions(self, p, wide=False):
        """The player positions standing on the cell of point p, feet at its y: the window on the
        cell, or, when wide, every 2 x 2 window that covers it."""
        x, y, z = p
        h = int(round(y * 2))
        if not wide:
            return [(2 * x, 2 * z, h)] if self.settle(2 * x, 2 * z, h, 2, False) == h else []
        return [(2 * x - a, 2 * z - c, h) for a in (1, 0, 2) for c in (1, 0, 2)
                if self.settle(2 * x - a, 2 * z - c, h, 4, True) == h]

    def _moves(self, s, wide):
        qx, qz, h = s
        n = 4 if wide else 2
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            h2 = self.settle(qx + dx, qz + dz, h, n, wide)
            if h2 is not None and self.settle(qx, qz, h2, n, wide) == h:    # and back again
                yield (qx + dx, qz + dz, h2)

    # ---- routes
    def can_stand(self, p, wide=False):
        """Can the player stand on the cell of point (x, y, z), feet at y?"""
        return bool(self.positions(p, wide))

    def nearest(self, p, radius=6, wide=False):
        """The point (x, y, z) nearest (x, z) within `radius` blocks where the player stands at
        height y, or None: snaps a route's target point to a floor built over in places."""
        x, y, z = p
        best = None
        for dx in range(-radius, radius + 1):
            for dz in range(-radius, radius + 1):
                d = dx * dx + dz * dz
                if d > radius * radius or (best and d >= best[0]):
                    continue
                if self.can_stand((x + dx, y, z + dz), wide):
                    best = (d, (x + dx, y, z + dz))
        return best[1] if best else None

    def path(self, a, b, wide=False, limit=2_000_000):
        """The player's positions (qx, qz, feet in half blocks) from point a to point b, or None
        when b cannot be reached without jumping."""
        starts, ends = self.positions(a, wide), set(self.positions(b, wide))
        if not starts or not ends:
            return None
        prev = {s: None for s in starts}
        q = deque(starts)
        while q and len(prev) < limit:
            c = q.popleft()
            if c in ends:
                out = []
                while c is not None:
                    out.append(c)
                    c = prev[c]
                return out[::-1]
            for m in self._moves(c, wide):
                if m not in prev:
                    prev[m] = c
                    q.append(m)
        return None

    def connected(self, a, b, wide=False):
        return self.path(a, b, wide) is not None

    def reach(self, a, wide=False, limit=2_000_000):
        """Every position (qx, qz, feet in half blocks) the player reaches from point a."""
        seen = set(self.positions(a, wide))
        q = deque(seen)
        while q and len(seen) < limit:
            for m in self._moves(q.popleft(), wide):
                if m not in seen:
                    seen.add(m)
                    q.append(m)
        return seen


_STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def stair_turns(world, box=None, names=None):
    """Corners of stair flights with no landing: pairs (p, q) of stair blocks where q stands one
    block above a 4-neighbour of p but not straight ahead of p's climb (p's facing), or faces
    another way. A flight that turns must do it on a landing (a level floor at least as wide as
    the flight) before it climbs on; a stair that steps up sideways or round a corner is the
    kind a player stumbles on. names: only stairs with these block names; box as in Walker."""
    out = []
    for (x, y, z), b in world.blocks.items():
        if names is not None and b.name not in names:
            continue
        if box is not None:
            (x0, y0, z0), (x1, y1, z1) = box
            if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1):
                continue
        if b.get('shape', material(b.name).shape) != 'stairs' or b.get('half', 'bottom') == 'top':
            continue
        f = b.get('facing', '+z')
        for d, (dx, dz) in _STEP.items():
            q = (x + dx, y + 1, z + dz)
            c = world.blocks.get(q)
            if c is None or c.get('shape', material(c.name).shape) != 'stairs' or c.get('half', 'bottom') == 'top':
                continue
            if names is not None and c.name not in names:
                continue
            if d != f or c.get('facing', '+z') != f:
                out.append(((x, y, z), q))
    return out
