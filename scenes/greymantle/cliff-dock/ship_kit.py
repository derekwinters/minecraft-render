"""Ship kit for the cliff dock: helpers that draw block ships (hulls, masts,
sails, castles) into a World. Code only; every dimension lives in ships.py.

Ships are drawn in ship-local coordinates and mapped to the world by a
ShipFrame:

    u  along the length, 0 at the stern, growing toward the bow
    v  across the beam, 0 on the centreline
    h  up, h = 0 is the first row above the water (world y = water surface),
       so h = -1 is the top water row and a ship of draught D has its keel
       row at h = -D

Directions are '+u' (toward the bow), '-u', '+v', '-v'; axes 'u' and 'v'.
"""


class ShipFrame:
    """Maps ship-local (u, h, v) to world (x, y, z).

    bow: the world direction the bow points ('-x' or '+x').
    x_stern: world x of the stern row u = 0. zc: world z of the centreline.
    ws: water surface y (h = 0 is world y = ws).
    """

    def __init__(self, world, x_stern, zc, ws, bow='-x'):
        assert bow in ('-x', '+x')
        self.w, self.x_stern, self.zc, self.ws, self.bow = world, x_stern, zc, ws, bow
        self.sx = -1 if bow == '-x' else 1

    # ---- coordinates ---------------------------------------------------
    def xyz(self, u, h, v):
        return self.x_stern + self.sx * u, self.ws + h, self.zc + v

    def pt(self, u, h, v):
        """World point (float ok) for labels: the centre of the local cell."""
        return (self.x_stern + self.sx * u + 0.5, self.ws + h + 0.5, self.zc + v + 0.5)

    def dir(self, d):
        if d is None or d[1] in 'xyz':
            return d
        if d[1] == 'u':
            return self.bow if d[0] == '+' else ('+x' if self.bow == '-x' else '-x')
        return '+z' if d[0] == '+' else '-z'

    def _props(self, props):
        p = dict(props)
        for k in ('facing', 'wall'):
            if k in p:
                p[k] = self.dir(p[k])
        if p.get('axis') in ('u', 'v'):
            p['axis'] = 'x' if p['axis'] == 'u' else 'z'
        return p

    # ---- blocks --------------------------------------------------------
    def put(self, u, h, v, name, **props):
        self.w.put(*self.xyz(u, h, v), name, **self._props(props))

    def remove(self, u, h, v):
        self.w.remove(*self.xyz(u, h, v))

    def get(self, u, h, v):
        return self.w.get(*self.xyz(u, h, v))


# ---------------------------------------------------------------- hull
def halfwidth(u, u0, u1, hb, bow_len, stern_len, stern_hb, bow_pow, stern_pow):
    """Half-beam of a waterline row at u (None outside u0..u1). The bow tapers
    to a point over bow_len rows (t ** bow_pow: < 1 is bluff, 1 is straight),
    the stern to stern_hb (0 = pointed, > 0 = a flat transom) over stern_len."""
    if u < u0 or u > u1:
        return None
    w = hb
    if bow_len and u1 - u < bow_len:
        t = (u1 - u) / bow_len
        w = min(w, round(hb * t ** bow_pow))
    if stern_len and u - u0 < stern_len:
        t = (u - u0) / stern_len
        w = min(w, stern_hb + round((hb - stern_hb) * t ** stern_pow))
    return max(w, 0)


class Hull:
    """A block hull. Rows from the keel (h = -draught) up to the gunwale
    (h = gunwale). The deck is at h = deck (walking level deck + 1); rows
    above it to the gunwale are the bulwark. Below the waterline each row is
    shortened by rake_bow / rake_stern and narrowed by bilge[d - 1] (d = rows
    below h = 0)."""

    def __init__(self, f, length, hb, draught, deck, gunwale, bow_len, stern_len,
                 stern_hb=0, bow_pow=0.6, stern_pow=0.6, rake_bow=1, rake_stern=1,
                 bilge=None):
        self.f, self.length, self.hb = f, length, hb
        self.draught, self.deck, self.gunwale = draught, deck, gunwale
        self.args = (bow_len, stern_len, stern_hb, bow_pow, stern_pow)
        self.rake_bow, self.rake_stern = rake_bow, rake_stern
        self.bilge = bilge or [0] * draught
        assert len(self.bilge) >= draught

    def row(self, h):
        """{u: half-width} of row h."""
        d = max(0, -h)
        u0 = d * self.rake_stern
        u1 = self.length - 1 - d * self.rake_bow
        inset = self.bilge[d - 1] if d else 0
        out = {}
        for u in range(u0, u1 + 1):
            w = halfwidth(u, u0, u1, self.hb, *self.args)
            if h == -self.draught:
                w = min(w, max(0, self.hb - inset))
            else:
                w = max(0, w - inset)
            out[u] = w
        return out

    def inside(self, u, h, v):
        r = self.row(h)
        return u in r and abs(v) <= r[u]

    def top(self):
        """{u: half-width} of the gunwale row (the deck outline)."""
        return self.row(self.gunwale)

    def build(self, hull, deck, wale=None, wale_h=None, bulwark=None, below=None):
        """Hull planks `hull` (and `below` under the waterline), deck planks
        `deck`, a wale strake of `wale` at row wale_h, bulwark rows above the
        deck of `bulwark` (default `hull`). Cells inside the hull below the
        deck are emptied (no water inside)."""
        f = self.f
        rows = {h: self.row(h) for h in range(-self.draught, self.gunwale + 1)}
        for h, r in rows.items():
            below_row = rows.get(h - 1, {})
            for u, w in r.items():
                for v in range(-w, w + 1):
                    edge = (abs(v) == w or u - 1 not in r or u + 1 not in r
                            or abs(v) > r[u - 1] or abs(v) > r[u + 1])
                    under = h == -self.draught or u not in below_row or abs(v) > below_row[u]
                    if h > self.deck:
                        if edge:
                            m = bulwark or hull
                            f.put(u, h, v, wale if (wale and h == wale_h) else m)
                        else:
                            f.remove(u, h, v)
                    elif h == self.deck:
                        f.put(u, h, v, (wale if (wale and h == wale_h) else hull) if edge else deck)
                    elif edge or under:
                        m = below if (below and h < 0) else hull
                        f.put(u, h, v, wale if (wale and h == wale_h) else m)
                    else:
                        f.remove(u, h, v)

    def side_v(self, u, sign=1, h=None):
        """v of the hull side at u on the +v (sign 1) or -v side, at row h
        (default the gunwale row)."""
        r = self.row(self.gunwale if h is None else h)
        return sign * r[u]


# ---------------------------------------------------------------- rig
def mast(f, u, h0, h1, block='spruce_log'):
    for h in range(h0, h1 + 1):
        f.put(u, h, 0, block)


def square_sail(f, u, h0, h1, half_w, colors=('white_wool',), stripe=1, yard='spruce_log',
                belly=False, yard_over=1):
    """A square sail hanging forward of the mast at u: yard across the beam at
    h1 + 1, cloth rows h0..h1 at u + 1 (the middle bellies out to u + 2).
    colors cycle across the sail in stripes `stripe` blocks wide."""
    for v in range(-half_w - yard_over, half_w + yard_over + 1):
        if v:
            f.put(u, h1 + 1, v, yard, axis='v')
    for h in range(h0, h1 + 1):
        for v in range(-half_w, half_w + 1):
            c = colors[((v + half_w) // stripe) % len(colors)]
            mid = belly and abs(v) <= half_w - 2 and h0 < h < h1
            f.put(u + (2 if mid else 1), h, v, c)


def pattern_sail(f, u, h_bottom, pattern, inks, yard='spruce_log'):
    """A square sail carrying a picture, forward of the mast at u: `pattern`
    is a list of equal-length strings, top row first, one character per
    block across the beam (centred on v = 0); `inks` maps characters to
    blocks. A yard across the top. The sail is one block thick, so both
    faces show the picture (mirrored on the far face: use a symmetric one)."""
    rows, width = len(pattern), len(pattern[0])
    hw = width // 2
    h_top = h_bottom + rows - 1
    for v in range(-hw, hw + 1):
        if v:
            f.put(u, h_top + 1, v, yard, axis='v')
    for r, row in enumerate(pattern):
        assert len(row) == width, row
        for c, ch in enumerate(row):
            f.put(u + 1, h_top - r, c - hw, inks[ch])


def gaff_sail(f, u_mast, h_boom, length, h_luff_top, rise, color='white_wool',
              spar='spruce_log'):
    """A fore-and-aft sail in the centreline plane, aft of the mast: boom at
    h_boom - 1, cloth from the mast aft `length` rows, its head rising from
    h_luff_top at the mast by one row every `rise` rows aft, a gaff spar on top."""
    for i in range(1, length + 1):
        u = u_mast - i
        top = h_luff_top + (i - 1) // rise
        f.put(u, h_boom - 1, 0, spar, axis='u')
        for h in range(h_boom, top + 1):
            f.put(u, h, 0, color)
        f.put(u, top + 1, 0, spar, axis='u')


def jib(f, u_mast, u_tip, h_foot, h_head, color='white_wool'):
    """A triangular head sail in the centreline plane between the mast (head
    at h_head) and the bowsprit tip u_tip (foot at h_foot)."""
    n = u_tip - u_mast
    for i in range(1, n):
        u = u_mast + i
        top = h_head - round((h_head - h_foot) * i / n)
        for h in range(h_foot, top + 1):
            f.put(u, h, 0, color)


def pennant(f, u, h, block='red_banner', side='+v'):
    """A banner hanging beside the masthead at (u, h), on the `side` of the mast."""
    v = 1 if side == '+v' else -1
    f.put(u, h, v, block, wall='-v' if v > 0 else '+v')


# ---------------------------------------------------------------- superstructure
def castle(f, hull, u0, u1, h0, rows, wall='dark_oak_planks', floor='spruce_planks',
           rail='spruce_fence', windows=(), window='glass_pane', post='spruce_log',
           inset=0):
    """A raised castle over the hull between u0..u1: walls on the gunwale
    outline (pulled in by `inset`) for rows h0..h0 + rows - 1, its floor
    (walking deck) on the top row, a fence rail around the edge above it.
    windows: (u, h, v) cells in the walls that get `window`. Returns the
    walking level (h of the rail row)."""
    top = hull.top()
    hf = h0 + rows - 1
    cells = {(u, v) for u in range(u0, u1 + 1) for v in range(-top[u] + inset, top[u] - inset + 1)}
    for (u, v) in cells:
        edge = any(n not in cells for n in ((u - 1, v), (u + 1, v), (u, v - 1), (u, v + 1)))
        for h in range(h0, hf):
            if edge:
                corner = u in (u0, u1) and abs(v) == top[u] - inset
                f.put(u, h, v, post if corner else wall)
            else:
                f.remove(u, h, v)
        f.put(u, hf, v, floor)
        if edge:
            f.put(u, hf + 1, v, rail)
    for (u, h, v) in windows:
        f.put(u, h, v, window)
    return hf + 1


def deck_rail(f, hull, h, block='spruce_fence', skip=()):
    """A fence rail on top of the gunwale outline at row h (gunwale + 1)."""
    top = hull.top()
    for u, w in top.items():
        for v in (-w, w) if w else (0,):
            if (u, v) not in skip:
                f.put(u, h, v, block)
    for u in (min(top), max(top)):
        for v in range(-top[u], top[u] + 1):
            if (u, v) not in skip:
                f.put(u, h, v, block)


def shields(f, hull, h, us, blocks=('spruce_trapdoor', 'dark_oak_trapdoor')):
    """Round shields hung on the outside of the gunwale at row h: open
    trapdoors on both sides at each u in us, alternating blocks."""
    top = hull.row(h)
    for i, u in enumerate(us):
        w = top[u]
        b = blocks[i % len(blocks)]
        f.put(u, h, w + 1, b, open=True, facing='-v')
        f.put(u, h, -w - 1, b, open=True, facing='+v')


def lateen(f, u_mast, fwd, aft, h_foot, color='white_wool', spar='spruce_stairs'):
    """A triangular lateen sail in the centreline plane: foot along h_foot
    from u_mast - aft to u_mast + fwd, the yard rising one row per row aft
    from the forward tip to the peak over the aft end (h_foot + fwd + aft),
    vertical leech aft. The yard is a line of stairs, so it reads as one
    smooth diagonal spar. The mast column is left standing through the sail."""
    for i in range(fwd + aft + 1):
        u = u_mast + fwd - i
        top = h_foot + i - 1
        if u != u_mast:
            for h in range(h_foot, top + 1):
                f.put(u, h, 0, color)
        f.put(u, top + 1, 0, spar, facing='-u', half='bottom')
