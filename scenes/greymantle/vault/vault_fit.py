"""Fit standard chunk vaults (vault_kit) under a greymantle module: turn, place and feed them.

A module that stands on one or more plots digs every chunk it uses and fits each with the
standard vault (README.md here): the module's cellar is always the full chunk(s). This
helper does not change the vault; it wraps vault_kit:

  * `chunk(turn, slots)` builds one vault with vault_kit.build() and returns it in one of
    the 8 rotations and mirrors (README: "every option works in any of the 8 rotations and
    mirrors"); `turn` maps plot-local (x, z) and every facing, wall, axis and hinge.
  * `place(dst, vault, origin, g)` copies a turned vault into a module World: plot-local
    (x, z) -> module (x + ox, z + oz), vault y (relative to g) -> world Y g + y.
  * `expand(...)`, `lay(...)`, `hidden(...)`: a deposit barrel's hopper line from under the
    barrel to a copper chest slot, laid from its corner waypoints, and the vault's feed rule
    (hidden where a solid block covers it above and below, otherwise the USER-approved open
    feed: a hopper chain seen in a ceiling).
  * `seal_row(...)` fills a hall row with a 1-thick wall (the ward-edge rule: a hall row
    under a curtain is sealed).

Sources: as vault_kit (USER / MODEL / RESEARCH / ESTIMATE).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import vault_kit as V                                          # noqa: E402
from blockrender import World                                  # noqa: E402

N = V.CHUNK - 1

# The 8 turns: (x, z) -> (x', z') inside 0..15, as (swap x and z, mirror x, mirror z) applied
# in that order. 'id' is the vault as drawn in the README (core at the front-west corner).
TURNS = {
    'id': (False, False, False),
    'mirror_x': (False, True, False),     # core at the front-east corner
    'mirror_z': (False, False, True),     # core at the back-west corner
    'rot180': (False, True, True),
    'swap': (True, False, False),         # transposed: stair along the front wall, climbing east
    'swap_mx': (True, True, False),
    'swap_mz': (True, False, True),
    'swap_rot': (True, True, True),
}
_D = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
_N = {v: k for k, v in _D.items()}


def tx(turn, x, z):
    """Plot-local cell (x, z) of the vault as drawn -> the turned vault."""
    sw, mx, mz = TURNS[turn]
    if sw:
        x, z = z, x
    if mx:
        x = N - x
    if mz:
        z = N - z
    return x, z


def tdir(turn, d):
    """A direction name ('+x', '-z', '-y', ...) through the turn."""
    if d not in _D:
        return d
    sw, mx, mz = TURNS[turn]
    a, b = _D[d]
    if sw:
        a, b = b, a
    if mx:
        a = -a
    if mz:
        b = -b
    return _N[(a, b)]


def mirrored(turn):
    sw, mx, mz = TURNS[turn]
    return (sw + mx + mz) % 2 == 1


def _props(turn, props):
    p = dict(props)
    for k in ('facing', 'wall'):
        if k in p:
            p[k] = tdir(turn, p[k])
    if p.get('axis') in ('x', 'z') and TURNS[turn][0]:
        p['axis'] = 'z' if p['axis'] == 'x' else 'x'
    if 'hinge' in p and mirrored(turn):
        p['hinge'] = 'right' if p['hinge'] == 'left' else 'left'
    return p


def chunk(turn='id', opt='corner', slots=V.RECOMMENDED, golems=True):
    """One standard vault (vault_kit.build), turned. Returns (World, info, problems): plot-local
    x, z after the turn, y relative to g; info gains 'turn' and 't' (the
    kit's cells turned, (x, z) or (x, y, z)) and the
    kit's own rule check (run on the vault as drawn, before the turn)."""
    w0, info = V.build(opt, slots=list(slots), golems=golems)
    probs = V.check(w0, info)
    w = World()
    for (x, y, z), b in w0.blocks.items():
        a, c = tx(turn, x, z)
        w.put(a, y, c, b.name, **_props(turn, b.props))
    t = lambda q: tx(turn, *q)                                     # noqa: E731
    t3 = lambda x, y, z: (tx(turn, x, z)[0], y, tx(turn, x, z)[1])  # noqa: E731
    core = info['core']
    info['turn'] = turn
    info['t'] = dict(
        treads=[t3(*p) for p in info['treads']],
        entry=t(core['entry']), approach=t(core['approach']), door=t(core['door'][0]),
        landing=[t(q) for q in core['landing']], arches=[t(q) for q in core['arches']],
        slab_open=[t3(*p) for p in core['slab_open']],
        walls={t(q) for q in core['walls']}, stair={t(q) for q in core['stair']},
        pillars={t(q) for q in info['pillar_set']}, strip={t(q) for q in info['strip']},
        room={t(q) for q in info['room']},
        columns=[dict(bay=c['bay'], cells=[t(q) for q in c['cells']], face=tdir(turn, c['face']))
                 for c in info['columns']],
        coppers={n: dict(at=t(s['at']), y=s['y'], face=tdir(turn, s['face']), golem=t(s['golem']),
                         golem_y=s['golem_y'], col=[t3(*p) for p in s['col']])
                 for n, s in info['coppers'].items()})
    return w, info, probs


def place(dst, w, origin, g, skip=()):
    """Copy a (turned) vault World into dst: plot-local (x, z) + origin, y + g. Cells in `skip`
    (module (x, y, z)) are left out (e.g. the g-1 row under a curtain)."""
    ox, oz = origin
    skip = set(skip)
    for (x, y, z), b in w.blocks.items():
        p = (x + ox, y + g, z + oz)
        if p not in skip:
            dst.blocks[p] = b


def seal_row(dst, cells, g, mat):
    """A 1-thick wall filling a hall row (module (x, z) cells) over its clear height
    (walk g-6, 4 clear rows g-6..g-3): the ward-edge seal under a curtain."""
    for x, z in cells:
        for y in range(V.B, V.CORNICE + 1):
            dst.put(x, g + y, z, mat)


def expand(waypoints, g):
    """A hopper line from waypoints (x, level, z), level 1 = g-1 (the floor row), 2 = g-2 (the
    ceiling slab): the corners of the line, joined by straight runs. The first waypoint sits
    under the deposit barrel, the last is the top of the copper chest's column."""
    pts = [(x, g - lv, z) for x, lv, z in waypoints]
    cells = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = tuple((j > i) - (j < i) for i, j in zip(a, b))
        if sum(abs(v) for v in d) != 1 or d[1] > 0:
            raise ValueError(f'waypoints {a} -> {b}: not a straight run that never climbs')
        p = a
        while p != b:
            p = tuple(i + j for i, j in zip(p, d))
            cells.append(p)
    return cells


SOLID_SKIP = ('hopper', 'lantern', 'item_frame', 'copper_golem', 'barrel', 'chest', 'copper_chest')


def hidden(w, p, g, roofed=()):
    """Is a hopper at p (x, Y, z) hidden from every room, hall and the ground? At g-1 it needs a
    solid block over it (a wall or a barrel); at g-2 a solid block under it (a pillar, wall or
    ring) and the g-1 row over it (or a cell in `roofed`, (x, z) covered by
    something outside the module, such as a curtain's foundation)."""
    x, y, z = p

    def solid(q):
        b = w.blocks.get(q)
        return b is not None and b.name not in SOLID_SKIP and not b.name.endswith(
            ('_door', '_trapdoor', '_button', '_wall'))
    if y == g - 1:
        b = w.blocks.get((x, g, z))
        return b is not None and (solid((x, g, z)) or b.name == 'barrel')
    return solid((x, g - 3, z)) and (w.blocks.get((x, g - 1, z)) is not None or (x, z) in roofed)


def lay(w, cells, column):
    """Hoppers along `cells` then `column` (the copper chest's column below the line's end),
    each pointing at the next; the last points down into the chest."""
    chain = list(cells) + [c for c in column if c not in cells]
    for i, p in enumerate(chain):
        if i + 1 < len(chain):
            n = chain[i + 1]
            d = (n[0] - p[0], n[1] - p[1], n[2] - p[2])
            f = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z'}.get(d, '-y')
        else:
            f = '-y'
        w.put(*p, 'hopper', facing=f)
    return chain


def chain_problems(w, chain, chest):
    """Every cell a hopper, each next to the one after it, each pointing at it, the last over
    the copper chest (module x, y, z)."""
    probs = []
    names = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z', (0, -1, 0): '-y'}
    for a, b in zip(chain, chain[1:] + [chest]):
        d = tuple(j - i for i, j in zip(a, b))
        blk = w.blocks.get(a)
        if blk is None or blk.name != 'hopper':
            probs.append(f'no hopper at {a}')
        elif d not in names or blk.props.get('facing') != names[d]:
            probs.append(f'hopper {a} does not feed {b}')
    if w.blocks.get(chest) is None or w.blocks[chest].name != 'copper_chest':
        probs.append(f'no copper chest at {chest}')
    return probs


# ---------------------------------------------------------------- a module's cellar
def module_vault(turn, origin, g, slots=V.RECOMMENDED):
    """One turned standard vault in a module's frame. Returns (World of the vault in plot-local
    x, z and relative y, info, kit problems, m): m holds the vault's cells in the module
    frame (x, z) or world (x, Y, z): coppers {n: chest, face, golem, column (g-1 down), slot},
    columns [bay, cells, face], slab_open, treads, entry, approach, door, arches, landing,
    stair, pillars, strip, room."""
    w, info, probs = chunk(turn, slots=slots)
    ox, oz = origin
    t = info['t']
    m2 = lambda q: (q[0] + ox, q[1] + oz)                          # noqa: E731
    m3 = lambda p: (p[0] + ox, p[1] + g, p[2] + oz)                # noqa: E731
    m = dict(
        origin=origin, turn=turn,
        coppers={n: dict(chest=m3((s['at'][0], s['y'], s['at'][1])), face=s['face'], golem=m2(s['golem']),
                         golem_y=s['golem_y'] + g, column=[m3(p) for p in s['col']], slot=m2(s['at']))
                 for n, s in t['coppers'].items()},
        columns=[dict(bay=c['bay'], cells=[m2(q) for q in c['cells']], face=c['face']) for c in t['columns']],
        slab_open=[m3(p) for p in t['slab_open']], treads=[m3(p) for p in t['treads']],
        entry=m2(t['entry']), approach=m2(t['approach']), door=m2(t['door']),
        arches=[m2(q) for q in t['arches']], landing=[m2(q) for q in t['landing']],
        stair={m2(q) for q in t['stair']}, pillars={m2(q) for q in t['pillars']},
        strip={m2(q) for q in t['strip']}, room={m2(q) for q in t['room']},
        chunk=(ox, ox + N, oz, oz + N))
    return w, info, probs, m


def ordered_columns(m):
    """The vault's double-chest columns in walking order round the room from the iron door:
    front wall (C), east wall (A) front to back, back wall (B), core face (D), as drawn in
    the README (the turn moves them, the order stays)."""
    order = {'C': 0, 'A': 1, 'B': 2, 'D': 3, 'E': 4, 'F': 5}
    return sorted(m['columns'], key=lambda c: order.get(c['bay'], 9))


def fit_feeds(w, g, feeds, vaults, barrel=None, roofed=()):
    """Lay a module's deposit barrels and hopper lines. feeds: {(plot, slot): (barrel (x, z),
    waypoints or None)}; None = the barrel stands straight over its copper chest's column.
    vaults: {plot: module_vault m}. barrel(w, x, z) places the barrel (and its label frame).
    Returns ({'(plot) slot n': dict(plot, slot, barrel, line, chain, seen, chest)}, problems):
    seen = the line's cells a player can see (the USER-approved open feed)."""
    out, probs = {}, []
    for (plot, n), (bxz, way) in feeds.items():
        cop = vaults[plot]['coppers'][n]
        col = cop['column']
        if way is None:
            line, column = [], col
            if tuple(bxz) != (col[0][0], col[0][2]):
                probs.append(f'{plot} slot {n}: the barrel is not over its column')
        else:
            line = expand(way, g)
            if line[-1] != col[1]:
                probs.append(f'{plot} slot {n}: the line ends at {line[-1]}, not on {col[1]}')
            line, column = line[:-1], col[1:]
        clash = [p for p in line if w.blocks.get(p) is not None and w.blocks[p].name in
                 ('hopper', 'chest', 'copper_chest', 'barrel')]
        if clash:
            probs.append(f'{plot} slot {n}: the line runs into {clash}')
        chain = lay(w, line, column)
        if barrel:
            barrel(w, *bxz)
        else:
            w.put(bxz[0], g, bxz[1], 'barrel')
        seen = [p for p in line if not hidden(w, p, g, roofed=roofed)]
        out[f'{plot} slot {n}'] = dict(plot=plot, slot=n, barrel=(bxz[0], g, bxz[1]), line=line,
                                       chain=chain, seen=seen, chest=cop['chest'])
        probs += chain_problems(w, chain, cop['chest'])
    return out, probs


def fit_cellar(w, g, chunks, skip_g1, yard, roles, seal=()):
    """Place a module's vaults: chunks [dict(plot, origin, turn)]; skip_g1: module (x, z) cells
    whose g-1 row belongs to something else (a curtain or tower foundation); yard(x, z): grass
    (True) or lane gravel (False) on the g-1 row; roles: dict(yard, lane, seal); seal: module
    (x, z) hall cells to fill with a 1-thick wall. Returns ([m per vault], kit problems)."""
    ms, probs = [], []
    skip = {(x, g - 1, z) for x, z in skip_g1}
    for c in chunks:
        vw, vinfo, p, m = module_vault(c['turn'], c['origin'], g)
        place(w, vw, c['origin'], g, skip=skip)
        m['plot'] = c['plot']
        ms.append(m)
        probs += p
    for m in ms:
        x0, x1, z0, z1 = m['chunk']
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) not in skip_g1:
                    w.put(x, g - 1, z, roles['yard'] if yard(x, z) else roles['lane'])
    seal_row(w, seal, g, roles['seal'])
    return ms, probs
