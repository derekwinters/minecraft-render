"""Farm plots and animal pens for the modular castle: shared builders.

Optional-plot modules in the castle style: kit.py material list and
colourways, kit.py vertical standard (storey = 6 rows: 2-row slab + 4 clear
rows; floors 2 thick), connection rules in connections_and_foundations.md.
The catalogue entry is the "Farm and pen modules" section of catalog.md;
kit.MODULES / kit.module() list these builders next to the castle ones. Everything here is a PROPOSAL;
every size is ESTIMATE unless marked USER (16 x 16 plot = USER; 16 x 32 and
32 x 32 multi-plot footprints = USER request, layouts ESTIMATE).

Every builder takes the module's corner (x0, z0) (local 0, 0 = front-left,
the plot's lowest x and z), the datum g (walking surface; the ground block
sits at g - 1) and a colourway p (kit.PALETTES[...]), the same signature as
the castle builders in kit.py. Size is given in plots: nx across (x), nz deep
(z). Builders return an info dict with the kit keys
    {'at': main label point, 'accents': [(text, point, side), ...]}
plus {'name', 'size', 'labels': [(text, (x, y, z), side), ...], 'mechanics'}.

FARM BUILDINGS on the vertical standard (kit.STOREY etc.):
- outbuildings (tool shed, hen house, granary body): one ground storey of
  kit.CLEAR = 4 rows, open to the slate roof (no slab: the roof is the lid);
- barns, stable range, windmill: whole storeys of kit.STOREY = 6 rows; an
  upper floor (hay loft, mill floor) is a 2-row slab at storey k's
  kit.slab_rows, so lofts walk at g + 6;
- the granary's raised floor is a 2-row spruce slab on 1-row staddle stones.

FARM STYLE (where the accents go): accent A ONLY on the caps of the corner
piers and the gate piers (like the wall bay's coping); everything else is
stone body, cobblestone base, stone-brick trim and slate roofs.

ENCLOSURE RULES (from the connection spec)
- The enclosure stands in the module's own edge rows (local 0 and 15, or 31
  on a two-plot side), so two neighbouring plots make a 2-thick seam.
- Corner piers 2 x 2 rise one row above the wall and are capped (no raw
  ends). A 32-long side gets a 2-wide seam pier where its two plots meet.
- Reserved seam slots at local 7-8 of each 16 segment: on a low enclosure
  they are a knock-out panel (cobblestone in a stone wall, flanked by piers
  with a chiseled marker). The main gate goes on the outward face.
- Gate: piers either side of local 7-8, stone-brick stair springers, a
  chiseled keystone pair, accent caps and lanterns; oak fence gates.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import castle_site as S                     # noqa: E402
import kit as K                             # noqa: E402
from blockrender.world import chamfered, ring  # noqa: E402

PLOT = 16                   # USER: plot 16 x 16
WALL_H = 3                  # ESTIMATE: low yard wall rows (cobble + stone + slab cap) =
                            # kit.barmkin(h=3) with a cobble base row
FENCE_PIER_EVERY = 3        # ESTIMATE: fence enclosure, stone pier every 3 blocks
CORNER = 2                  # ESTIMATE: corner piers 2 x 2
GATE = (7, 8)               # spec: reserved seam slot / gate at local 7-8 of a 16 segment
HYDRATE = 4                 # MC rule: water hydrates farmland up to 4 blocks away
LANTERN_POST = 2            # oak fence rows under a post lantern (kit.lantern_post)
SHED_H = K.CLEAR            # outbuilding wall rows: 4 clear rows, open to the roof
BARN_STOREYS = 1            # tithe barn: one storey (6 rows), open to the roof, like the nave
GREAT_BARN_STOREYS = 2      # grange barn: two storeys (12 rows), hay loft slab at 4..5
STABLE_STOREYS = 1          # stable range: one storey (6 rows), open to the roof
MILL_STOREYS = 2            # windmill tower: 12 rows, mill floor slab 4..5, cap deck 10..11
STADDLE = 1                 # granary: staddle-stone row, then a 2-row floor slab (K.SLAB)


# ---------------------------------------------------------------- local frame
class Plot:
    """Local coordinates for a module: P.put(lx, dy, lz, ...) puts a block
    at (x0 + lx, g + dy, z0 + lz)."""

    def __init__(self, w, x0, z0, g, nx=1, nz=1):
        self.w, self.x0, self.z0, self.g = w, x0, z0, g
        self.W, self.D = PLOT * nx, PLOT * nz

    def at(self, lx, dy, lz):
        return (self.x0 + lx, self.g + dy, self.z0 + lz)

    def put(self, lx, dy, lz, name, **k):
        self.w.put(*self.at(lx, dy, lz), name, **k)

    def fill(self, lx0, dy0, lz0, lx1, dy1, lz1, name, **k):
        self.w.fill(*self.at(lx0, dy0, lz0), *self.at(lx1, dy1, lz1), name, **k)

    def clear(self, lx0, dy0, lz0, lx1, dy1, lz1):
        self.w.clear(*self.at(lx0, dy0, lz0), *self.at(lx1, dy1, lz1))

    def get(self, lx, dy, lz):
        return self.w.get(*self.at(lx, dy, lz))

    def pt(self, lx, dy, lz):
        """World point for a label (floats allowed)."""
        return (self.x0 + lx, self.g + dy, self.z0 + lz)


def ground(P, top='grass_block'):
    """2-thick ground slab over the whole plot (USER: floors 2 thick): top
    block at g - 1, dirt at g - 2. Only where nothing is placed yet."""
    for lx in range(P.W):
        for lz in range(P.D):
            if P.get(lx, -1, lz) is None or P.get(lx, -1, lz).name == 'grass_block':
                P.put(lx, -1, lz, top)
            if P.get(lx, -2, lz) is None:
                P.put(lx, -2, lz, 'dirt')


def surface(P, lx0, lx1, lz0, lz1, name):
    P.fill(lx0, -1, lz0, lx1, -1, lz1, name)


def lantern_post(P, lx, lz, dy=0):
    K.lantern_post(P.w, *P.at(lx, dy, lz), h=LANTERN_POST)


# ---------------------------------------------------------------- enclosure
def _edges(P):
    """Edge-row cells with their side: '-z' front, '+z' back, '-x', '+x'."""
    out = []
    for lx in range(P.W):
        out.append((lx, 0, '-z'))
        out.append((lx, P.D - 1, '+z'))
    for lz in range(1, P.D - 1):
        out.append((0, lz, '-x'))
        out.append((P.W - 1, lz, '+x'))
    return out


def _xz(P, lx, lz):
    """World (x, z) of a local cell, as kit's x0, x1 / z0, z1 arguments."""
    x, _, z = P.at(lx, 0, lz)
    return x, z


def _along(side, lx, lz):
    return lx if side in ('-z', '+z') else lz


def _is_corner(P, lx, lz):
    return (lx < CORNER or lx >= P.W - CORNER) and (lz < CORNER or lz >= P.D - CORNER)


def enclosure(P, p, kind='wall', gates=('-z',), skip=()):
    """Low enclosure in the edge rows.
    kind 'wall': stone wall, cobble base row, slab cap (WALL_H rows).
    kind 'fence': cobble sill, oak fence on top, stone piers every
    FENCE_PIER_EVERY with slab caps (animals can't jump 1 + 1.5).
    gates: sides with a main gate at the middle slot (local 7-8 of each
    16 segment for a one-plot side; the middle of a 32 side).
    skip: (lx, lz) cells left for a building that stands in the edge row."""
    a = p['a']
    piers = set()
    for lx, lz, side in _edges(P):
        if (lx, lz) in skip:
            continue
        u = _along(side, lx, lz)
        n = P.W if side in ('-z', '+z') else P.D
        k = u % PLOT
        seam_pier = n > PLOT and u in (PLOT - 1, PLOT)
        if _is_corner(P, lx, lz):
            continue
        is_pier = seam_pier or (kind == 'fence' and k % FENCE_PIER_EVERY == 0)
        if kind == 'fence' and k == PLOT - 1:
            is_pier = True
        if is_pier:
            piers.add((lx, lz))
            P.put(lx, 0, lz, K.BASE)
            P.fill(lx, 1, lz, lx, WALL_H - 1, lz, K.BODY)
            P.put(lx, WALL_H, lz, K.TRIM_SLAB)
        elif kind == 'fence':
            P.put(lx, 0, lz, K.BASE)
            P.put(lx, 1, lz, 'oak_fence')
        else:                                   # kit yard wall + cobble base row
            x, z = _xz(P, lx, lz)
            K.barmkin(P.w, x, x, z, z, P.g, h=WALL_H)
            P.put(lx, 0, lz, K.BASE)
    # corner piers: 2 x 2, one row above the wall, accent cap
    for cx in (0, P.W - CORNER):
        for cz in (0, P.D - CORNER):
            P.fill(cx, 0, cz, cx + 1, 0, cz + 1, K.BASE)
            P.fill(cx, 1, cz, cx + 1, WALL_H, cz + 1, K.BODY)
            P.fill(cx, WALL_H + 1, cz, cx + 1, WALL_H + 1, cz + 1, a['slab'])
    # reserved seam slots and gates, per 16 segment of each side
    out = {'gates': [], 'slots': []}
    for side in ('-z', '+z', '-x', '+x'):
        n = P.W if side in ('-z', '+z') else P.D
        segs = [s * PLOT for s in range(n // PLOT)]
        mids = [n // 2 - 1] if side in gates else []
        for s0 in segs:
            u0 = s0 + GATE[0]
            if side in gates and n > PLOT:
                continue                       # long side: one gate in the middle
            if side in gates:
                continue
            out['slots'].append((side, u0))
            _slot(P, side, u0, kind, skip)
        for u0 in mids:
            out['gates'].append((side, u0))
            _gate(P, p, side, u0, skip)
    return out


def _cell(P, side, u):
    """(lx, lz) of position u along side."""
    return {'-z': (u, 0), '+z': (u, P.D - 1), '-x': (0, u), '+x': (P.W - 1, u)}[side]


def _slot(P, side, u0, kind, skip):
    """Reserved seam slot (2 wide): knock-out panel in cobblestone (wall) or
    plain fence (fence enclosure); flanking piers carry a chiseled marker."""
    if any(_cell(P, side, u) in skip for u in (u0 - 1, u0, u0 + 1, u0 + 2)):
        return
    for u in (u0, u0 + 1):
        lx, lz = _cell(P, side, u)
        if kind == 'wall':
            P.fill(lx, 0, lz, lx, WALL_H - 2, lz, K.BASE)
    for u in (u0 - 1, u0 + 2):
        lx, lz = _cell(P, side, u)
        P.put(lx, 0, lz, K.BASE)
        P.fill(lx, 1, lz, lx, WALL_H - 1, lz, K.BODY)
        P.put(lx, 1, lz, K.FEATURE)
        P.put(lx, WALL_H, lz, K.TRIM_SLAB)


def _gate(P, p, side, u0, skip):
    """Main gate, 2 wide at u0, u0 + 1: piers, springers, keystones,
    accent caps, lanterns, closed oak fence gates."""
    a = p['a']
    axis = 'x' if side in ('-z', '+z') else 'z'
    lo, hi = ('-x', '+x') if axis == 'x' else ('-z', '+z')
    for u in (u0 - 1, u0 + 2):
        lx, lz = _cell(P, side, u)
        P.put(lx, 0, lz, K.BASE)
        P.fill(lx, 1, lz, lx, WALL_H, lz, K.BODY)
        P.put(lx, WALL_H + 1, lz, a['full'])
        P.put(lx, WALL_H + 2, lz, 'lantern')
    for u, f in ((u0, lo), (u0 + 1, hi)):
        lx, lz = _cell(P, side, u)
        P.clear(lx, 0, lz, lx, WALL_H - 1, lz)
        P.put(lx, 0, lz, 'oak_fence_gate', axis=axis)
        P.put(lx, WALL_H, lz, K.TRIM_STAIRS, facing=f, half='top')
        P.put(lx, WALL_H + 1, lz, K.FEATURE)
        P.put(lx, WALL_H + 2, lz, K.TRIM_SLAB)
        P.put(lx, -1, lz, 'dirt_path')


def kit_keys(P, enc, extra=()):
    """The kit.py info keys: 'at' (main gate) and 'accents' (farm style: A only
    on the corner-pier caps and the gate-pier caps), with {A} / {B} placeholders
    as in kit.accent_text."""
    side, u0 = enc['gates'][0] if enc['gates'] else ('-z', GATE[0])
    lx, lz = _cell(P, side, u0)
    return dict(at=P.pt(lx + 1, WALL_H + 2, lz),
                accents=[('Corner pier caps ({A})', P.pt(0, WALL_H + 2, 0), 'left'),
                         ('Gate pier caps ({A})', P.pt(lx - 0.5, WALL_H + 2, lz), 'left')]
                + list(extra))


# ---------------------------------------------------------------- small buildings
def shed(P, lx0, lx1, lz0, lz1, door, axis='z', windows=()):
    """Small stone outbuilding: SHED_H (= kit.CLEAR, 4) wall rows with a cobble
    base course, open to a slate gable. Windows on the kit standard (2 rows at
    floor + 1, + 2; the wall head at floor + 3 is the lintel).
    door = (side, lx, lz) of a single dark oak door."""
    w = P.w
    x0, y0, z0 = P.at(lx0, 0, lz0)
    x1, _, z1 = P.at(lx1, 0, lz1)
    S.box(w, x0, x1, z0, z1, y0, y0 + SHED_H - 1, K.BODY, deck=False)
    K.band(w, x0, x1, z0, z1, y0, K.BASE)
    side, dlx, dlz = door
    P.clear(dlx, 0, dlz, dlx, 1, dlz)
    w.door(*P.at(dlx, 0, dlz), K.DOOR, facing=side)
    P.put(dlx, 2, dlz, K.FEATURE)
    for wlx, wlz, ax in windows:
        K.window(w, *P.at(wlx, K.WIN_UP, wlz), h=K.WIN_H, axis=ax)
    return S.gable_roof(w, x0, x1, z0, z1, y0 + SHED_H, K.ROOF, K.BODY, axis=axis, overhang=1,
                        ridge=K.SLATE)


def bed(P, lx0, lx1, lz0, lz1, water_lx, crops):
    """Field bed: farmland on both sides of a water channel running along z
    at water_lx. crops: list of (lz0, lz1, crop) bands. Checks hydration."""
    for lx in range(lx0, lx1 + 1):
        assert abs(lx - water_lx) <= HYDRATE, 'farmland out of hydration range'
        for lz in range(lz0, lz1 + 1):
            if lx == water_lx:
                P.put(lx, -1, lz, 'water')
                continue
            P.put(lx, -1, lz, 'farmland')
            for c0, c1, crop in crops:
                if c0 <= lz <= c1:
                    P.put(lx, 0, lz, crop)


def animal(P, lx, lz, kind, facing='-z', dy=0):
    P.put(lx, dy, lz, kind, facing=facing)


def trough(P, lx, lz, n=2, axis='x'):
    for k in range(n):
        if axis == 'x':
            P.put(lx + k, 0, lz, 'water_cauldron')
        else:
            P.put(lx, 0, lz + k, 'water_cauldron')


def fence_line(P, lx0, lz0, lx1, lz1, gate_at=(), gate_axis=None):
    for lx in range(min(lx0, lx1), max(lx0, lx1) + 1):
        for lz in range(min(lz0, lz1), max(lz0, lz1) + 1):
            if (lx, lz) in gate_at:
                ax = gate_axis or ('x' if lz0 == lz1 else 'z')
                P.put(lx, 0, lz, 'oak_fence_gate', axis=ax)
            else:
                P.put(lx, 0, lz, 'oak_fence')


# ================================================================ 16 x 16 modules
def crop_farm(w, x0, z0, g, p):
    """Field plot: two hydrated beds (wheat, carrots, potatoes, beetroot),
    central path, tool shed with slate roof, composters."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall')
    surface(P, 7, 8, 1, 14, 'dirt_path')                 # central path
    surface(P, 1, 6, 11, 11, 'dirt_path')                # cross path to the stores
    bed(P, 1, 6, 2, 10, 3, [(2, 6, 'wheat'), (7, 10, 'carrots')])
    bed(P, 9, 14, 2, 10, 12, [(2, 6, 'potatoes'), (7, 10, 'beetroots')])
    ridge = shed(P, 9, 13, 11, 14, ('-x', 9, 12), axis='z', windows=[(11, 11, 'x')])
    for lx in (2, 3, 4):
        P.put(lx, 0, 12, 'composter')
    P.put(5, 0, 13, 'barrel'); P.put(2, 0, 13, 'barrel'); P.put(3, 0, 13, 'hay_block')
    P.put(4, 0, 13, 'hay_block'); P.put(4, 1, 13, 'hay_block')
    lantern_post(P, 6, 1)
    lantern_post(P, 9, 1)
    lantern_post(P, 6, 11)
    for lx in (3, 12):                     # lanterns over the channels, on posts in the water
        P.put(lx, 0, 6, 'oak_fence')
        P.put(lx, 1, 6, 'oak_fence')
        P.put(lx, 2, 6, 'lantern')
    return dict(
        name='Crop farm', size='16 x 16',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                ('Wheat', P.pt(5.5, 0.5, 5.5), 'left'),
                ('Carrots', P.pt(5.5, 0.5, 9.5), 'left'),
                ('Water channel (hydrates 4 each side)', P.pt(3.5, 0, 8.5), 'left'),
                ('Potatoes', P.pt(10.5, 0.5, 5.5), 'right'),
                ('Beetroot', P.pt(10.5, 0.5, 9.5), 'right'),
                ('Tool shed, slate roof', P.pt(11.5, ridge - g - 1.5, 12), 'right'),
                ('Composters (bone meal)', P.pt(3.5, 1, 12), 'left'),
                ('Corner pier, accent cap', P.pt(0, WALL_H + 2, 0), 'left'),
                ('Seam slot (knock-out panel)', P.pt(0, 2.6, 7.5), 'left'),
                ('Low stone wall, slab cap', P.pt(13, 2.5, 0), 'right')],
        mechanics=['Farmland hydration: every farmland block within 4 of water',
                   'Light 9+ for growth at night: lanterns on posts in the channels',
                   'Composters turn surplus crops into bone meal',
                   'Closed fence gates keep mobs out; trampling is blocked by the wall'],
        enc=enc, **kit_keys(P, enc))


def animal_pen(w, x0, z0, g, p):
    """Paddocks: cows, sheep, pigs, chickens off a central aisle with a
    double-gate airlock; slate lean-to shelter along the back wall."""
    P = Plot(w, x0, z0, g)
    ground(P)
    back = [(lx, P.D - 1) for lx in range(CORNER, P.W - CORNER)]
    enc = enclosure(P, p, 'fence', skip=back)
    # shelter: back wall in the edge row, lean-to slate roof on log posts
    for lx in range(CORNER, P.W - CORNER):
        P.put(lx, 0, 15, K.BASE)
        P.fill(lx, 1, 15, lx, 4, 15, K.BODY)
        P.put(lx, 5, 15, K.TRIM_SLAB)
    for lx in (1, 14):                                     # closed gable ends
        P.fill(lx, 0, 13, lx, 3, 14, K.BODY)
        P.put(lx, 0, 13, K.BASE); P.put(lx, 0, 14, K.BASE)
        P.put(lx, 4, 14, K.BODY)
    for lx in range(1, 15):
        P.put(lx, 3, 12, K.ROOF, facing='+z')
        P.put(lx, 4, 13, K.ROOF, facing='+z')
        P.put(lx, 5, 14, K.ROOF, facing='+z')
    for lx in (1, 14):
        P.put(lx, 3, 12, K.ROOF, facing='+z')
    for lx in (4, 7, 8, 11):
        P.fill(lx, 0, 12, lx, 2, 12, 'oak_log')
    # aisle (airlock) x 7-8: outer gate in the wall, inner gate at z 3
    surface(P, 7, 8, 1, 14, 'dirt_path')
    fence_line(P, 6, 1, 6, 11, gate_at=[(6, 5), (6, 9)])
    fence_line(P, 9, 1, 9, 11, gate_at=[(9, 5), (9, 9)])
    fence_line(P, 7, 3, 8, 3, gate_at=[(7, 3), (8, 3)])
    # paddock dividers (front / back)
    fence_line(P, 1, 7, 5, 7)
    fence_line(P, 10, 7, 14, 7)
    # feed store at the aisle end, under the roof
    P.put(7, 0, 14, 'hay_block'); P.put(8, 0, 14, 'hay_block'); P.put(7, 1, 14, 'hay_block')
    P.put(8, 0, 13, 'barrel')
    # shelter dividers under the roof (continue the aisle fences)
    fence_line(P, 6, 12, 6, 14)
    fence_line(P, 9, 12, 9, 14)
    # paddock dressing
    trough(P, 4, 6, 2)                           # cows
    trough(P, 10, 6, 2)                          # pigs
    trough(P, 4, 8, 2)                           # sheep
    surface(P, 11, 14, 2, 5, 'mud')              # pig wallow
    P.put(2, 0, 13, 'hay_block'); P.put(3, 0, 14, 'hay_block'); P.put(2, 0, 14, 'hay_block')
    for lx in (12, 13):                          # hen roost: trapdoor perches, nest barrels
        P.put(lx, 0, 14, 'barrel')
        P.put(lx, 1, 14, 'oak_trapdoor', half='bottom')
    P.put(11, 0, 14, 'composter', level=.4)
    animal(P, 5, 4, 'cow', '-x'); animal(P, 3, 5, 'cow', '+x')
    animal(P, 2, 9, 'sheep', '+x'); animal(P, 4, 10, 'sheep', '-z'); animal(P, 3, 12, 'sheep', '-x')
    animal(P, 12, 3, 'pig', '-x'); animal(P, 11, 5, 'pig', '+x')
    animal(P, 11, 9, 'chicken', '-z'); animal(P, 13, 10, 'chicken', '-x')
    animal(P, 12, 11, 'chicken', '+x')
    P.put(7, 3, 13, 'lantern', hanging=True)
    return dict(
        name='Animal pen', size='16 x 16',
        labels=[('Outer gate (keystones, lanterns)', P.pt(8, 4.5, 0), 'right'),
                ('Inner gate: 2 x 2 airlock', P.pt(8, 0.9, 3.5), 'left'),
                ('Cows', P.pt(5.5, 1.3, 4.5), 'left'),
                ('Water troughs (cauldrons)', P.pt(5, 0.9, 8.5), 'left'),
                ('Sheep', P.pt(2.5, 1.2, 9.5), 'left'),
                ('Pigs + mud wallow', P.pt(11.5, 0.8, 5.5), 'right'),
                ('Chickens, nest barrels + perches', P.pt(11.5, 0.8, 9.5), 'right'),
                ('Paddock gates off the aisle', P.pt(9.5, 0.8, 5.5), 'right'),
                ('Lean-to shelter, slate roof', P.pt(10.5, 4.5, 13.5), 'right'),
                ('Hay under the shelter', P.pt(2.5, 0.8, 13), 'left'),
                ('Stone piers + oak fence on cobble sill', P.pt(0, 2.5, 4.5), 'left')],
        mechanics=['Airlock: outer gate, 2 x 2 vestibule, inner gate; animals that '
                   'slip out of a paddock only reach the aisle',
                   'Fence on a 1-block sill: 2.5 high, nothing jumps it',
                   'Breeding: wheat (cows, sheep), carrots (pigs), seeds (chickens)',
                   'Sheep regrow wool on the grass paddock'],
        enc=enc, **kit_keys(P, enc))


def apiary(w, x0, z0, g, p):
    """Orchard and bee garden: four apple (oak) trees, four beehives over
    campfires, flower beds along a cross path, honey bench."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall')
    surface(P, 7, 8, 1, 14, 'gravel')
    surface(P, 1, 14, 7, 8, 'gravel')
    trees = [(12, 3), (3, 12), (12, 12)]           # front-left left open (camera side)
    for lx, lz in trees:
        S.tree(w, *P.at(lx, 0, lz), trunk=3, r=1)       # small fruit trees
    hives = [(5, 6, '+z'), (10, 6, '+z'), (5, 9, '-z'), (10, 9, '-z')]
    for lx, lz, f in hives:
        P.put(lx, 0, lz, 'campfire')
        P.put(lx, 1, lz, 'beehive', facing=f)
        P.put(lx, 2, lz, K.TRIM_SLAB)
    flowers = ['poppy', 'dandelion', 'cornflower']
    k = 0
    for lx in range(1, 15):
        for lz in (6, 9):
            if lx in (5, 7, 8, 10):
                continue
            if lx < 2 and lz != 9 or (lx in (1,) and lz == 6):
                continue
            P.put(lx, 0, lz, flowers[k % 3]); k += 1
    for lz in list(range(2, 6)) + list(range(10, 14)):
        for lx in (6, 9):
            P.put(lx, 0, lz, flowers[k % 3]); k += 1
    # honey bench by the back gate: barrels, cauldron
    P.put(10, 0, 11, 'barrel'); P.put(11, 0, 11, 'barrel'); P.put(12, 0, 10, 'cauldron')
    P.put(2, 0, 10, 'composter'); P.put(3, 0, 10, 'composter', level=.5)
    lantern_post(P, 6, 1)
    lantern_post(P, 9, 1)
    return dict(
        name='Orchard + apiary', size='16 x 16',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                ('Apple trees (oak)', P.pt(3.5, 4.5, 12), 'left'),
                ('Beehive over a campfire', P.pt(10.5, 1.5, 9), 'right'),
                ('Flower beds (bees need flowers)', P.pt(3.5, 0.5, 9.5), 'left'),
                ('Gravel cross path', P.pt(8, 0, 7.5), 'right'),
                ('Honey bench: barrels, cauldron', P.pt(11, 1, 11), 'right'),
                ('Low stone wall, slab cap', P.pt(14, 2.5, 0), 'right'),
                ('Seam slot (knock-out panel)', P.pt(0, 1.5, 8), 'left')],
        mechanics=['Campfire under each hive: smoke calms the bees, so honey '
                   '(bottles) and honeycomb (shears) can be taken safely',
                   'Bees pollinate the flowers and grow nearby crops',
                   'Oak leaves drop apples; saplings replant the orchard'],
        enc=enc, **kit_keys(P, enc))


def kitchen_garden(w, x0, z0, g, p):
    """Kitchen garden and hen house: pumpkin and melon rows, a raised
    herb/veg bed, a fenced chicken run and a small slate-roofed hen house."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall')
    surface(P, 7, 8, 1, 14, 'dirt_path')
    # pumpkin / melon rows: fruit spot, stem farmland, water, farmland, fruit spot
    for lz in range(2, 11):
        P.put(3, -1, lz, 'water')
        for lx in (2, 4):
            P.put(lx, -1, lz, 'farmland')
            P.put(lx, 0, lz, 'pumpkin_stem')
        for lx in (1, 5):
            P.put(lx, -1, lz, 'dirt')
    for lz in (2, 4, 5):
        P.put(1, 0, lz, 'pumpkin'); P.put(5, 0, lz + 1, 'pumpkin')
    for lz in (7, 8, 10):
        P.put(1, 0, lz, 'melon'); P.put(5, 0, lz - 1, 'melon')
    # raised bed (farmland one up, water in the middle), stone kerb
    for lx in range(1, 7):
        for lz in range(12, 15):
            edge = lx in (1, 6) or lz in (12, 14)
            if (lx, lz) in ((1, 14),):
                continue
            if edge:
                P.put(lx, 0, lz, K.TRIM_SLAB, half='top')
            elif lx == 3:
                P.put(lx, 0, lz, 'water')
            else:
                P.put(lx, 0, lz, 'farmland')
                P.put(lx, 1, lz, 'carrots' if lx < 3 else 'beetroots')
    # chicken run and hen house
    fence_line(P, 9, 2, 9, 9, gate_at=[(9, 5)])
    fence_line(P, 10, 2, 14, 2)
    ridge = shed(P, 10, 14, 10, 14, ('-z', 12, 10), axis='x', windows=[(10, 12, 'z')])
    P.clear(11, 0, 10, 11, 0, 10)                 # pop hole for the hens
    P.put(11, -1, 10, 'dirt_path')
    fence_line(P, 9, 10, 9, 10)
    for lx, lz, f in ((11, 4, '-x'), (13, 6, '-z'), (12, 8, '+x'), (10, 7, '+z')):
        animal(P, lx, lz, 'chicken', f)
    P.put(14, 0, 3, 'composter', level=.6); P.put(13, 0, 3, 'hay_block')
    lantern_post(P, 6, 1)
    lantern_post(P, 9, 1)
    lantern_post(P, 6, 11)
    return dict(
        name='Kitchen garden + hen house', size='16 x 16',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                ('Pumpkins (fruit beside the stem)', P.pt(5.5, 0.6, 5.5), 'left'),
                ('Melons', P.pt(5.5, 0.6, 7.5), 'left'),
                ('Water between the stem rows', P.pt(3.5, 0, 9.5), 'left'),
                ('Raised bed, slab kerb, water centre', P.pt(2.5, 1, 13.5), 'left'),
                ('Chicken run', P.pt(12.5, 0.5, 8.5), 'right'),
                ('Hen house, slate roof, pop hole', P.pt(12.5, ridge - g - 1, 12), 'right'),
                ('Low stone wall, slab cap', P.pt(13, 2.5, 0), 'right')],
        mechanics=['Pumpkin and melon stems need hydrated farmland and a free '
                   'dirt/grass block beside them for the fruit',
                   'Raised bed: farmland one up, water source in the middle',
                   'Chickens lay eggs; fence gate into the run from the path'],
        enc=enc, **kit_keys(P, enc))


# ================================================================ multi-plot modules
def _cart_door(P, lx0, lz, h=K.CLEAR, w=4):
    """Big barn door: dark oak doors below, plank leaves above, stone stair
    springers and a chiseled keystone pair over the opening."""
    P.clear(lx0, 0, lz, lx0 + w - 1, h - 1, lz)
    for i in range(0, w, 2):
        P.w.door(*P.at(lx0 + i, 0, lz), K.DOOR, facing='-z', hinge='left')
        P.w.door(*P.at(lx0 + i + 1, 0, lz), K.DOOR, facing='-z', hinge='right')
    P.fill(lx0, 2, lz, lx0 + w - 1, h - 1, lz, 'dark_oak_planks')
    P.put(lx0, h, lz, K.TRIM_STAIRS, facing='-x', half='top')
    P.put(lx0 + w - 1, h, lz, K.TRIM_STAIRS, facing='+x', half='top')
    P.fill(lx0 + 1, h, lz, lx0 + w - 2, h, lz, K.FEATURE)


def _barn(P, lx0, lx1, lz0, lz1, storeys, door_lx, axis='x'):
    """Stone barn on the kit vertical standard: storeys x kit.STOREY wall rows,
    open to the slate roof; with 2 storeys a hay loft slab (2 rows, kit.slab_rows)
    walks at g + 6. Cobble base, buttresses on the front, stone gables, cart
    door (kit.CLEAR = 4 tall, fits under the loft slab) on the front face."""
    w = P.w
    x0, y0, z0 = P.at(lx0, 0, lz0)
    x1, _, z1 = P.at(lx1, 0, lz1)
    wall_h = storeys * K.STOREY
    top = y0 + wall_h - 1
    S.box(w, x0, x1, z0, z1, y0, top, K.BODY, deck=False)
    for k in range(1, storeys):                        # hay loft: 2-row slab
        for y in K.slab_rows(y0, k):
            w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, K.FLOOR_MAT)
        for lx in range(lx0 + 2, lx1 - 1, 4):          # loft windows, kit rows
            if not door_lx - 1 <= lx <= door_lx + 4:
                K.window(w, *P.at(lx, K.STOREY * k + K.WIN_UP, lz0), h=K.WIN_H)
    K.band(w, x0, x1, z0, z1, y0, K.BASE)
    for lx in range(lx0, lx1 + 1, 4):
        if door_lx - 1 <= lx <= door_lx + 4:
            continue
        P.fill(lx, 0, lz0 - 1, lx, wall_h - 3, lz0 - 1, K.BODY)
        P.put(lx, 0, lz0 - 1, K.BASE)
        P.put(lx, wall_h - 2, lz0 - 1, K.TRIM_STAIRS, facing='+z')
    for lx in range(lx0 + 2, lx1 - 1, 4):            # ventilation slits
        if door_lx - 1 <= lx <= door_lx + 4:
            continue
        P.clear(lx, 2, lz0, lx, 3, lz0)
    _cart_door(P, door_lx, lz0)
    # no overhang: the back wall stands in the edge row and eaves may not cross a seam
    ridge = S.gable_roof(w, x0, x1, z0, z1, top + 1, K.ROOF, K.BODY, axis=axis, overhang=0,
                         ridge=K.SLATE)
    return top, ridge


def tithe_barn(w, x0, z0, g, p):
    """16 x 32 special (two plots side by side, 32 across x 16 deep): stone
    tithe barn with a cart door, a stable range with three horse stalls and
    a tack room, and a front stable yard. No seam wall at the internal seam;
    the outer edges follow the seam rules (slots at local 7-8 and 23-24)."""
    P = Plot(w, x0, z0, g, nx=2, nz=1)
    ground(P)
    back = [(lx, P.D - 1) for lx in list(range(2, 20)) + list(range(21, 30))]
    enc = enclosure(P, p, 'wall', gates=('-z',), skip=back)
    # barn: back wall in the edge row (z 15), x 2..19
    top, ridge = _barn(P, 2, 19, 7, 15, BARN_STOREYS, 9)
    # stable range: x 21..29, z 7..15, open stall fronts with fence gates
    sx0, sx1 = 21, 29
    bx0, _, bz0 = P.at(sx0, 0, 7)
    bx1, _, bz1 = P.at(sx1, 0, 15)
    stable_top = g + STABLE_STOREYS * K.STOREY - 1
    S.box(w, bx0, bx1, bz0, bz1, g, stable_top, K.BODY, deck=False)
    K.band(w, bx0, bx1, bz0, bz1, g, K.BASE)
    stalls = [(22, 23), (24, 25), (26, 27)]
    for a0, a1 in stalls:
        P.clear(a0, 0, 7, a1, 2, 14)
        for lx in (a0, a1):
            P.put(lx, 0, 7, 'oak_fence_gate', axis='x')
        P.fill(a0, -1, 8, a1, -1, 14, 'dirt_path')
        P.put(a0, 0, 14, 'hay_block')
        P.put(a1, 0, 14, 'water_cauldron')
        animal(P, a0, 9, 'horse', '-z')
    for lx in (24, 26):                             # stall dividers
        P.fill(lx, 0, 9, lx, 1, 13, 'oak_fence')
    # tack room x 28 (door on the front)
    P.clear(28, 0, 8, 28, 2, 14)
    w.door(*P.at(28, 0, 7), K.DOOR, facing='-z')
    P.put(28, 2, 7, K.FEATURE)
    P.put(28, 0, 14, 'barrel'); P.put(28, 0, 13, 'barrel'); P.put(28, 1, 14, 'barrel')
    S.gable_roof(w, bx0, bx1, bz0, bz1, stable_top + 1, K.ROOF, K.BODY, axis='x', overhang=0,
                 ridge=K.SLATE)
    # stable yard: path from the gate, trough, hay, lanterns, a horse tied up
    surface(P, 15, 16, 1, 6, 'dirt_path')
    surface(P, 9, 28, 5, 6, 'dirt_path')
    trough(P, 10, 3, 3)
    P.put(4, 0, 4, 'hay_block'); P.put(5, 0, 4, 'hay_block'); P.put(4, 1, 4, 'hay_block')
    P.put(4, 0, 5, 'barrel'); P.put(24, 0, 2, 'barrel'); P.put(25, 0, 2, 'barrel')
    animal(P, 21, 3, 'horse', '-x')
    lantern_post(P, 13, 4)
    lantern_post(P, 18, 4)
    return dict(
        name='Tithe barn + stable yard', size='32 x 16 (two plots)',
        labels=[('Main gate on the outward face', P.pt(16, 4.5, 0), 'right'),
                ('Tithe barn, 18 x 9, one storey (6 rows)', P.pt(6, ridge - g - 3, 10), 'left'),
                ('Cart door: chiseled keystones', P.pt(10.5, 4.5, 7), 'left'),
                ('Buttresses on the front', P.pt(2, 3, 6), 'left'),
                ('Horse stalls, fence-gate fronts', P.pt(24, 1.5, 7), 'right'),
                ('Tack room', P.pt(28.5, 2, 7), 'right'),
                ('Water trough (cauldrons)', P.pt(11.5, 0.9, 3.5), 'left'),
                ('Horse tied up in the yard', P.pt(21.5, 1.6, 3.5), 'right'),
                ('Barn back wall = edge row', P.pt(19.5, 3, 15.5), 'right')],
        mechanics=['Horses: tame, saddle; stalls with fence-gate fronts keep them in',
                   'Barn = bulk storage (barrels, hay) and a covered cart floor',
                   'Hay bales breed and heal horses'],
        enc=enc, **kit_keys(P, enc))


def grange(w, x0, z0, g, p):
    """32 x 32 special (four plots): manor farmstead. Fields front left,
    raised granary front right, paddock right, farmyard with a well in the
    middle, stone tower windmill back left, great barn back right."""
    P = Plot(w, x0, z0, g, nx=2, nz=2)
    ground(P)
    back = [(lx, P.D - 1) for lx in range(12, 30)]
    enc = enclosure(P, p, 'wall', gates=('-z',), skip=back)
    # fields: x 2..13, two hydrated beds
    bed(P, 2, 7, 2, 13, 4, [(2, 7, 'wheat'), (8, 13, 'carrots')])
    bed(P, 8, 13, 2, 13, 11, [(2, 7, 'wheat'), (8, 13, 'potatoes')])
    # central path and farmyard
    surface(P, 15, 16, 1, 21, 'dirt_path')
    surface(P, 11, 20, 15, 21, 'gravel')
    wlx, _, wlz = P.at(14, 0, 17)
    K.well(w, wlx, wlz, g)
    surface(P, 1, 13, 15, 15, 'dirt_path')
    # granary on staddle stones: x 20..28, z 3..9
    gx0, gx1, gz0, gz1 = 20, 28, 3, 9
    for lx in range(gx0, gx1 + 1, 2):
        for lz in (gz0, gz1):
            P.put(lx, 0, lz, K.TRIM_WALL)
    for lz in range(gz0 + 2, gz1, 2):
        for lx in (gx0, gx1):
            P.put(lx, 0, lz, K.TRIM_WALL)
    gf = STADDLE + K.SLAB                      # granary walking level: g + 3
    P.fill(gx0, STADDLE, gz0, gx1, gf - 1, gz1, 'spruce_planks')   # 2-row floor slab
    wx0, wy, wz0 = P.at(gx0, gf, gz0)
    wx1, _, wz1 = P.at(gx1, gf, gz1)
    S.box(w, wx0, wx1, wz0, wz1, wy, wy + SHED_H - 1, K.BODY, deck=False)
    K.band(w, wx0, wx1, wz0, wz1, wy, K.BASE)
    P.clear(24, gf, gz0, 24, gf + 1, gz0)
    w.door(*P.at(24, gf, gz0), K.DOOR, facing='-z')
    P.put(24, gf + 2, gz0, K.FEATURE)
    for wlx in (21, 27):                       # windows on the kit rows
        K.window(w, *P.at(wlx, gf + K.WIN_UP, gz0), h=K.WIN_H)
    sx, _, sz = P.at(21, 0, gz0 - 1)           # kit stair flight up to a landing
    K.flight(w, sz, sz, sx, g, g + gf, '+x')
    P.put(24, gf - 1, gz0 - 1, K.BASE)
    P.fill(24, 0, gz0 - 1, 24, gf - 2, gz0 - 1, K.BASE)
    S.gable_roof(w, wx0, wx1, wz0, wz1, wy + SHED_H, K.ROOF, K.BODY, axis='x', overhang=1,
                 ridge=K.SLATE)
    # paddock: x 21..29, z 12..19 with cows and sheep
    fence_line(P, 21, 12, 29, 12)
    fence_line(P, 21, 20, 29, 20)
    fence_line(P, 21, 13, 21, 19, gate_at=[(21, 16)])
    fence_line(P, 29, 13, 29, 19)
    trough(P, 27, 13, 2)
    P.put(28, 0, 18, 'hay_block'); P.put(28, 0, 19, 'hay_block')
    animal(P, 24, 14, 'cow', '+x'); animal(P, 26, 17, 'cow', '-x')
    animal(P, 23, 18, 'sheep', '+z'); animal(P, 25, 15, 'sheep', '-z')
    # great barn: back wall in the edge row, x 12..29, z 23..31
    top, ridge = _barn(P, 12, 29, 23, 31, GREAT_BARN_STOREYS, 15)
    # windmill: octagonal stone tower x 2..8, z 22..28
    tx0, tx1, tz0, tz1 = 2, 8, 22, 28
    MILL_H = MILL_STOREYS * K.STOREY           # 12 rows
    cells = chamfered(P.at(tx0, 0, 0)[0], P.at(tx1, 0, 0)[0], P.at(0, 0, tz0)[2],
                      P.at(0, 0, tz1)[2], 2)
    edge = ring(cells)
    for x, z in edge:
        w.fill(x, g, z, x, g + MILL_H - 1, z, K.BODY)
        w.put(x, g, z, K.BASE)
        w.put(x, g + MILL_H - 1, z, p['b']['full'])
    for x, z in set(cells) - set(edge):        # 2-row slabs: mill floor (g + 6),
        for k in range(1, MILL_STOREYS + 1):   # cap deck (g + 12)
            for y in K.slab_rows(g, k):
                w.put(x, y, z, K.FLOOR_MAT)
    for x, z in cells:
        w.put(x, g + MILL_H, z, K.SLATE)
    mx, mz = P.at(5, 0, 0)[0], P.at(0, 0, 25)[2]
    y = g + MILL_H + 1
    for k, c in ((1, 1), (2, 1), (3, 0)):
        for x, z in chamfered(P.at(tx0 + k, 0, 0)[0], P.at(tx1 - k, 0, 0)[0],
                       P.at(0, 0, tz0 + k)[2], P.at(0, 0, tz1 - k)[2], c):
            w.put(x, y, z, K.SLATE)
            w.put(x, y + 1, z, K.SLATE)
        y += 2
    w.put(mx, y, mz, 'oak_fence')
    P.clear(5, 0, tz0, 5, 1, tz0)
    w.door(*P.at(5, 0, tz0), K.DOOR, facing='-z')
    P.put(5, 2, tz0, K.FEATURE)
    for k in range(MILL_STOREYS):              # side windows on the kit rows
        K.window(w, *P.at(tx0, K.STOREY * k + K.WIN_UP, 25), h=K.WIN_H, axis='z')
    # sails on the front face: hub at (5, g + 9, z 21), four arms of 5
    HUB = 9
    hz = tz0 - 1
    P.put(5, HUB, hz, 'oak_log')
    for k in range(1, 6):
        for lx, dy, cl in ((5 - k, HUB, (0, -1)), (5 + k, HUB, (0, 1)),
                           (5, HUB + k, (1, 0)), (5, HUB - k, (-1, 0))):
            P.put(lx, dy, hz, 'oak_fence')
            if k >= 2:
                P.put(lx + cl[0], dy + cl[1], hz, 'white_wool')
    # farmyard dressing
    P.put(12, 0, 20, 'hay_block'); P.put(13, 0, 20, 'hay_block'); P.put(12, 1, 20, 'hay_block')
    P.put(19, 0, 20, 'barrel'); P.put(20, 0, 20, 'barrel'); P.put(19, 1, 20, 'barrel')
    for k in range(3):
        P.put(9 + k, 0, 21, 'composter')
    animal(P, 18, 18, 'chicken', '-x'); animal(P, 12, 17, 'chicken', '+z')
    animal(P, 17, 16, 'horse', '-z')
    lantern_post(P, 14, 2)
    lantern_post(P, 17, 2)
    lantern_post(P, 20, 15)
    lantern_post(P, 11, 15)
    return dict(
        name='Grange (manor farmstead)', size='32 x 32 (four plots)',
        labels=[('Main gate on the outward face', P.pt(16, 4.5, 0), 'right'),
                ('Fields: two hydrated beds', P.pt(7, 0.5, 8), 'left'),
                ('Granary: staddles, 2-row floor', P.pt(20, 0.5, 6.5), 'right'),
                ('Paddock: cows + sheep', P.pt(23.5, 1.2, 18.5), 'right'),
                ('Farmyard + covered well', P.pt(15.5, 3.5, 18), 'left'),
                ('Tower windmill, slate cap', P.pt(8, MILL_H - 2, 26), 'left'),
                ('Sails (wool on oak arms)', P.pt(2, HUB + 0.5, hz), 'left'),
                ('Great barn, 2 storeys, hay loft at +6', P.pt(26, ridge - g - 4, 25),
                 'right'),
                ('Seam piers mark the four plots', P.pt(0, 3, 16), 'left')],
        mechanics=['Fields: farmland within 4 of the two channels',
                   'Windmill and granary are dressing/storage (no vanilla milling)',
                   'Paddock with gate off the farmyard; well = infinite water source '
                   '(2 x 2 in the game; drawn 1 x 1 here)'],
        enc=enc, **kit_keys(P, enc, [('Windmill top band ({B})',
                                       P.pt(tx0 + 2.5, MILL_H - 0.5, tz0), 'left')]))


MODULES_16 = [('crop', crop_farm), ('pen', animal_pen), ('apiary', apiary),
              ('garden', kitchen_garden)]
MODULES_MULTI = [('barn', tithe_barn, (2, 1)), ('grange', grange, (2, 2))]
# kit.MODULES format: key -> (builder, footprint in 16 x 16 cells (x, z), catalog entry)
MODULES = {
    'crop': (crop_farm, (1, 1), 'Crop farm'),
    'pen': (animal_pen, (1, 1), 'Animal pen'),
    'apiary': (apiary, (1, 1), 'Orchard + apiary'),
    'garden': (kitchen_garden, (1, 1), 'Kitchen garden + hen house'),
    'barn': (tithe_barn, (2, 1), 'Tithe barn + stable yard'),
    'grange': (grange, (2, 2), 'Grange'),
}
