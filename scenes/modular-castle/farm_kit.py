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
- the granary's raised floor is a 2-row spruce slab on 1-row staddle stones;
- animal shelters (corner byre / sty) and the honey hut: 4 wall rows open to
  the roof, like the outbuildings;
- the raised hen house: 1 row of short spruce posts (USER: the coop floor
  only 1 block off the ground), a 1-row spruce floor (light timber floor, not
  a 2-row slab; ESTIMATE), then 4 wall rows to the roof.

CROP BEDS (USER: "multiples of 8 for each crop, 8 or 16 of each"): every crop
row is 8 or 16 farmland long; each crop gets 8 or 16 blocks. Pumpkins and
melons have a stem on every other block with free dirt between for the fruit,
so a row of 8 holds 4 stems and a row of 16 holds 8. check_crops counts the
farmland per crop, asserts the multiples (8, or 4 for stems), the hydration
(water within 4) and a free fruit block beside every stem.

ANIMAL PLOTS (cow / sheep pasture, pig pen, chicken coop, livestock yard):
- an airlock behind the main gate: outer gate, vestibule AIRLOCK rows deep,
  inner fence gates; only one gate is ever open, so the herd can't escape;
- the field is open grass for a large herd; the shelter stands in the
  back-right corner (SHELTER x SHELTER incl. the edge rows), so it is the
  far corner from the camera and the gate and leaves the rest open.

FARM STYLE (where the accents go): accent A ONLY on the caps of the corner
piers and the gate piers (like the wall bay's coping); everything else is
stone body, cobblestone base, stone-brick trim and slate roofs.

TREE FARMS (tree_farm 32 x 32, tree_plot_* 16 x 32, hut_plot 16 x 16; scene
tree_farms.py): Bedrock growth rules are asserted for every sapling spot
(check_growth: light 9+ from a low lantern, clear 3 x 3 headroom, 2 x 2
squares for dark oak); the logging hut follows the outbuilding standard.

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
import math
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
AIRLOCK = 2                 # ESTIMATE: airlock vestibule depth (rows behind the outer gate)
SHELTER = 6                 # ESTIMATE: corner byre / sty, 6 x 6 incl. the two edge rows
FOLD_W = 4                  # ESTIMATE: sheep shearing fold x 1..4 on the -x side ...
FOLD_Z = 5                  # ESTIMATE: ... z 5..8, fences round it, gate on its +x side
COOP = 5                    # ESTIMATE: raised hen house body 5 x 5
COOP_LEGS = 1               # USER: floor 1 block off the ground (posts y 0, floor y 1, walk y 2)
CROP_ROW = 8                # USER: 8 or 16 of each crop -> crop rows 8 (or 16) long
CROP_Z = (2, 9)             # ESTIMATE: crop farm rows of 8, z 2..9
FIELD_Z = (2, 17)           # ESTIMATE: crop field (16 x 32) rows of 16, z 2..17
GRANGE_Z = (2, 9)           # ESTIMATE: grange field rows of 8, z 2..9
COOP_AT = (9, 9)            # ESTIMATE: coop corner in the chicken-coop plot
HUT = (10, 13, 9, 13)       # ESTIMATE: honey-and-candle hut x0, x1, z0, z1 (bee garden)
YARD_AISLE = (14, 17)       # ESTIMATE: livestock yard aisle x range (4 wide, on the seam)
YARD_GATES = (7, 19)        # ESTIMATE: paddock gates off the aisle (z): front, back
YARD_DIVIDE = 14            # ESTIMATE: fence between front and back paddocks (z)
YARD_BYRE = (12, 19, 23)    # ESTIMATE: shared byre x0, x1, z0 (back wall in the edge row)
YARD_SIDE_GATE = 27         # ESTIMATE: byre side gates into the back paddocks (z)
YARD_COOP = (25, 16)        # ESTIMATE: raised coop corner in the chicken paddock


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
def shed(P, lx0, lx1, lz0, lz1, door, axis='z', windows=(), overhang=1):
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
    return S.gable_roof(w, x0, x1, z0, z1, y0 + SHED_H, K.ROOF, K.BODY, axis=axis,
                        overhang=overhang, ridge=K.SLATE)


STEMS = {'pumpkin_stem': 'pumpkin', 'melon_stem': 'melon'}
CROP_LABEL = {'wheat': 'Wheat', 'carrots': 'Carrots', 'potatoes': 'Potatoes',
              'beetroots': 'Beetroot', 'pumpkin_stem': 'Pumpkins', 'melon_stem': 'Melons'}
FRUIT_GROUND = ('dirt', 'farmland', 'grass_block')


def crop_rows(P, lz0, lz1, cols):
    """Crop rows along z, lz0..lz1 (a multiple of CROP_ROW long), farmland at
    y -1. cols: [(lx, kind), ...]; kind 'water' (channel), 'dirt' (a free
    fruit row), a crop (wheat, carrots, potatoes, beetroots: one per block) or
    a stem (pumpkin_stem, melon_stem: a stem on every other block from lz0,
    free dirt between for the fruit; a few fruit drawn grown)."""
    assert (lz1 - lz0 + 1) % CROP_ROW == 0, 'crop rows must be 8 or 16 long'
    for lx, kind in cols:
        for lz in range(lz0, lz1 + 1):
            k = lz - lz0
            if kind in ('water', 'dirt'):
                P.put(lx, -1, lz, kind)
            elif kind in STEMS:
                if k % 2 == 0:
                    P.put(lx, -1, lz, 'farmland')
                    P.put(lx, 0, lz, kind)
                else:
                    P.put(lx, -1, lz, 'dirt')
                    if k % 4 == 1:
                        P.put(lx, 0, lz, STEMS[kind])
            else:
                P.put(lx, -1, lz, 'farmland')
                P.put(lx, 0, lz, kind)


def check_crops(P):
    """Script check of a module's crop beds. Counts farmland per crop (the
    block on it); asserts each crop has a multiple of 8 (stems: of 4), no bare
    farmland, every farmland block within HYDRATE (4, square) of water on the
    same level, and a free fruit block (dirt / farmland / grass with nothing
    or a grown fruit on it) beside every stem. Returns {crop: count}."""
    cells = {(lx, lz) for lx in range(P.W) for lz in range(P.D)}
    name = {c: (P.get(c[0], -1, c[1]).name if P.get(c[0], -1, c[1]) else None)
            for c in cells}
    water = [c for c in cells if name[c] == 'water']
    counts = {}
    for (lx, lz) in sorted(cells):
        if name[(lx, lz)] != 'farmland':
            continue
        top = P.get(lx, 0, lz)
        assert top is not None, f'bare farmland at ({lx}, {lz})'
        crop = top.name
        assert crop in CROP_LABEL, f'{crop} on farmland at ({lx}, {lz})'
        counts[crop] = counts.get(crop, 0) + 1
        assert any(max(abs(wx - lx), abs(wz - lz)) <= HYDRATE for wx, wz in water), \
            f'farmland ({lx}, {lz}) out of hydration range'
        if crop in STEMS:
            free = []
            for nx, nz in ((lx + 1, lz), (lx - 1, lz), (lx, lz + 1), (lx, lz - 1)):
                up = P.get(nx, 0, nz)
                if name.get((nx, nz)) in FRUIT_GROUND and (up is None or up.name in
                                                          STEMS.values()):
                    free.append((nx, nz))
            assert free, f'{crop} at ({lx}, {lz}) has no free block for the fruit'
    for crop, n in counts.items():
        step = CROP_ROW // 2 if crop in STEMS else CROP_ROW
        assert n % step == 0, f'{crop}: {n} farmland, not a multiple of {step}'
    return counts


def crop_text(counts, crop):
    n = counts[crop]
    return f'{CROP_LABEL[crop]} x{n}' + (' (stems)' if crop in STEMS else '')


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
CROP_COLS = [(1, 'wheat'), (2, 'wheat'), (3, 'water'), (4, 'carrots'), (5, 'carrots'),
             (6, 'pumpkin_stem'), (9, 'melon_stem'), (10, 'potatoes'), (11, 'potatoes'),
             (12, 'water'), (13, 'beetroots'), (14, 'beetroots')]   # 16 x 16 crop farm and grange


def crop_farm(w, x0, z0, g, p):
    """Field plot: rows of 8 (USER: 8 or 16 of each crop) either side of the
    central path, z 2..9: wheat, carrots, potatoes and beetroot 2 rows each
    (16), a pumpkin row and a melon row by the path (4 stems each), water
    channels at x 3 and x 12. Tool shed with slate roof, composters, stores."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall')
    surface(P, 7, 8, 1, 14, 'dirt_path')                 # central path
    surface(P, 1, 6, 11, 11, 'dirt_path')                # cross path to the stores
    za, zb = CROP_Z
    crop_rows(P, za, zb, CROP_COLS)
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
    c = check_crops(P)
    return dict(
        name='Crop farm', size='16 x 16', crops=c,
        herd=f'4 crops x{c["wheat"]}, pumpkin + melon x{c["pumpkin_stem"]} stems',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                (crop_text(c, 'wheat'), P.pt(2.5, 0.5, 5.5), 'left'),
                (crop_text(c, 'carrots'), P.pt(4.5, 0.5, 6.5), 'left'),
                (crop_text(c, 'pumpkin_stem'), P.pt(6.5, 0.3, 8.5), 'left'),
                (crop_text(c, 'melon_stem'), P.pt(9.5, 0.3, 6.5), 'right'),
                (crop_text(c, 'potatoes'), P.pt(11.5, 0.5, 6.5), 'right'),
                (crop_text(c, 'beetroots'), P.pt(14.5, 0.5, 5.5), 'right'),
                ('Water channels (hydrate 4 each side)', P.pt(12.5, 0, 9.5), 'right'),
                ('Tool shed, slate roof', P.pt(11.5, ridge - g - 1.5, 12), 'right'),
                ('Composters (bone meal)', P.pt(3.5, 1, 12), 'left'),
                ('Corner pier, accent cap', P.pt(1, WALL_H + 2, P.D - 1), 'left'),
                ('Seam slot (knock-out panel)', P.pt(0, 0.3, 7.5), 'left'),
                ('Low stone wall, slab cap', P.pt(13, 2.5, 0), 'right')],
        mechanics=['Rows of 8: 16 farmland per crop, 4 pumpkin and 4 melon stems',
                   'Farmland hydration: every farmland block within 4 of water',
                   'Pumpkin / melon stems on every other block: the fruit grows on '
                   'the free dirt between',
                   'Light 9+ for growth at night: lanterns on posts in the channels',
                   'Composters turn surplus crops into bone meal'],
        enc=enc, **kit_keys(P, enc))


FIELD_COLS = [(2, 'dirt'), (3, 'pumpkin_stem'), (4, 'water'), (5, 'melon_stem'), (6, 'dirt'),
              (10, 'wheat'), (11, 'carrots'), (12, 'water'), (13, 'potatoes'),
              (14, 'beetroots')]   # stems on the -x side, the four crops on the +x side


def crop_field(w, x0, z0, g, p):
    """16 x 32 (two plots deep): the large crop module. Rows of 16 (USER: 16
    of each crop), z 2..17: wheat, carrots, potatoes and beetroot 16 each on
    the right (+x); a pumpkin row and a melon row (8 stems each) either side
    of a channel, with free dirt rows outside them, on the left. A farm store behind: tool and seed shed,
    composters, hay, barrels, the harvest of pumpkins and melons."""
    P = Plot(w, x0, z0, g, nx=1, nz=2)
    ground(P)
    enc = enclosure(P, p, 'wall')
    za, zb = FIELD_Z
    surface(P, 7, 8, 1, P.D - 2, 'dirt_path')            # central path
    surface(P, 1, 14, zb + 2, zb + 2, 'dirt_path')        # cross path behind the rows
    crop_rows(P, za, zb, FIELD_COLS)
    # store yard behind the rows
    ridge = shed(P, 9, 13, 25, 29, ('-x', 9, 27), axis='z', windows=[(11, 25, 'x')])
    for lx in (2, 3, 4):
        P.put(lx, 0, 22, 'composter')
    P.put(1, 0, 28, 'hay_block'); P.put(2, 0, 28, 'hay_block'); P.put(1, 1, 28, 'hay_block')
    P.put(1, 0, 27, 'barrel'); P.put(1, 0, 26, 'barrel'); P.put(1, 1, 27, 'barrel')
    P.put(5, 0, 29, 'chest', facing='+x')
    for lx, lz, f in ((10, 21, 'pumpkin'), (11, 21, 'pumpkin'), (10, 22, 'pumpkin'),
                      (12, 21, 'melon'), (13, 21, 'melon'), (12, 22, 'melon')):
        P.put(lx, 0, lz, f)                               # the harvest, stacked by the shed
    P.put(10, 1, 21, 'pumpkin'); P.put(12, 1, 21, 'melon')
    for lz in (5, 10, 15):                                # lanterns on the verge (x 9)
        lantern_post(P, 9, lz)
    lantern_post(P, 9, 1)
    lantern_post(P, 6, 24)
    for lx, lz in ((4, 9), (12, 9)):                      # lanterns on posts in the channels
        P.put(lx, 0, lz, 'oak_fence')
        P.put(lx, 1, lz, 'oak_fence')
        P.put(lx, 2, lz, 'lantern')
    c = check_crops(P)
    return dict(
        name='Crop field', size='16 x 32 (two plots deep)', crops=c,
        herd=f'4 crops x{c["wheat"]}, pumpkin + melon x{c["pumpkin_stem"]} stems',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                (crop_text(c, 'wheat'), P.pt(10.5, 0.5, 17.5), 'right'),
                (crop_text(c, 'carrots'), P.pt(11.5, 0.5, 12.5), 'right'),
                (crop_text(c, 'beetroots'), P.pt(14.5, 0.5, 7.5), 'right'),
                (crop_text(c, 'potatoes'), P.pt(13.5, 0.5, 4.5), 'right'),
                (crop_text(c, 'pumpkin_stem'), P.pt(3.5, 0.4, 12.5), 'left'),
                (crop_text(c, 'melon_stem'), P.pt(5.5, 0.4, 8.5), 'left'),
                ('Free dirt rows for the fruit', P.pt(6.5, 0, 5.5), 'left'),
                ('Water channels (hydrate 4 each side)', P.pt(4.5, 0, 14.5), 'left'),
                ('Tool + seed shed, slate roof', P.pt(11.5, ridge - g - 1.5, 27), 'right'),
                ('Harvest: pumpkins, melons', P.pt(11.5, 1, 21.5), 'right'),
                ('Composters, hay, barrels', P.pt(3, 1, 22.5), 'left'),
                ('Seam pier between the two plots', P.pt(0, 3, 16), 'left')],
        mechanics=['Rows of 16: 16 farmland per crop, 8 pumpkin and 8 melon stems',
                   'Farmland hydration: every farmland block within 4 of water',
                   'Stems on every other block; fruit grows on the dirt between and '
                   'on the free dirt rows',
                   'Light 9+ for growth at night: lanterns on the verge and in the channels'],
        enc=enc, **kit_keys(P, enc))


# ---------------------------------------------------------------- livestock helpers
def airlock(P, u0=GATE[0], lo=None, hi=None):
    """Double-gate entrance behind the main gate at local u0, u0 + 1 of the
    front: a vestibule between fences at lo and hi (default u0 - 1, u0 + 2),
    AIRLOCK rows deep, closed by an inner pair of fence gates. Only one gate
    is ever open, so the herd can't slip out. Returns label points."""
    lo = u0 - 1 if lo is None else lo
    hi = u0 + 2 if hi is None else hi
    surface(P, lo + 1, hi - 1, 1, AIRLOCK, 'dirt_path')
    for lx in (lo, hi):
        fence_line(P, lx, 1, lx, AIRLOCK)
    inner = AIRLOCK + 1
    fence_line(P, lo, inner, hi, inner, gate_at=[(u0, inner), (u0 + 1, inner)])
    return dict(inner=P.pt(u0 + 1, 0.9, inner + 0.5), vest=P.pt(u0 + 1, 0.2, 1.5))


def shelter_skip(P):
    """Edge-row cells taken by the corner shelter's back and side walls."""
    return ([(lx, P.D - 1) for lx in range(P.W - SHELTER, P.W - CORNER)] +
            [(P.W - 1, lz) for lz in range(P.D - SHELTER, P.D - CORNER)])


def corner_shelter(P):
    """Open-fronted byre in the back-right corner (SHELTER x SHELTER, edge rows
    included): stone back and side walls in the edge rows (cobble base, SHED_H
    rows, the 2 x 2 corner pier is its corner), open on the two inner sides
    under an oak beam on one oak-log post, slate gable along x from y SHED_H
    with no overhang. Returns the ridge height (world y)."""
    w = P.w
    x0, z0, xe, ze = P.W - SHELTER, P.D - SHELTER, P.W - 1, P.D - 1
    for lx, lz in shelter_skip(P):
        P.put(lx, 0, lz, K.BASE)
        P.fill(lx, 1, lz, lx, SHED_H - 1, lz, K.BODY)
    P.fill(x0, 0, z0, x0, SHED_H - 2, z0, 'oak_log')               # corner post
    P.fill(x0, SHED_H - 1, z0, xe - 1, SHED_H - 1, z0, 'oak_log')   # beams
    P.fill(x0, SHED_H - 1, z0, x0, SHED_H - 1, ze - 1, 'oak_log')
    P.put(x0 + 2, SHED_H - 2, z0 + 2, 'lantern', hanging=True)
    ax0, y0, az0 = P.at(x0, SHED_H, z0)
    ax1, _, az1 = P.at(xe, SHED_H, ze)
    return S.gable_roof(w, ax0, ax1, az0, az1, y0, K.ROOF, K.BODY, axis='x', overhang=0,
                        ridge=K.SLATE)


def herd(P, kind, spots):
    """Place a herd: spots = [(lx, lz, facing), ...]; every cell must be free."""
    for lx, lz, f in spots:
        assert P.get(lx, 0, lz) is None, f'{kind} at ({lx}, {lz}) on {P.get(lx, 0, lz).name}'
        animal(P, lx, lz, kind, f)
    return len(spots)


def raised_coop(P, lx0, lz0):
    """Hen house raised 1 block (USER) on short spruce-log posts. Body
    COOP x COOP at lx0.., lz0..: posts y 0..COOP_LEGS-1, a spruce floor row at
    y COOP_LEGS (walks at COOP_LEGS + 1), stone walls (cobble base) for SHED_H
    rows above it, slate gable with a 1-block overhang. A 2-wide ramp of
    2 * walk - 1 slab half-steps climbs +x to the pop hole on the -x face (the
    floor is the last half-step); a ladder on the -z face reaches the keeper's
    door; the nest boxes project from the -z face over hoppers, with the egg
    chests under the hoppers on the ground. Returns label points."""
    w = P.w
    n = COOP - 1
    lx1, lz1 = lx0 + n, lz0 + n
    fl = COOP_LEGS                                        # floor row; walks at fl + 1
    for lx in (lx0, lx0 + n // 2, lx1):
        for lz in (lz0, lz0 + n // 2, lz1):
            if lx == lx0 + n // 2 and lz == lz0 + n // 2:
                continue
            P.fill(lx, 0, lz, lx, fl - 1, lz, 'spruce_log')
    P.fill(lx0 + 1, 0, lz0, lx0 + 1, fl - 1, lz0, 'spruce_log')           # ladder post
    P.fill(lx0, fl, lz0, lx1, fl, lz1, 'spruce_planks')
    wy = fl + 1
    x0, y0, z0 = P.at(lx0, wy, lz0)
    x1, _, z1 = P.at(lx1, wy, lz1)
    S.box(w, x0, x1, z0, z1, y0, y0 + SHED_H - 1, K.BODY, deck=False)
    K.band(w, x0, x1, z0, z1, y0, K.BASE)
    for lz in (lz0 + 2, lz0 + 3):                          # pop hole, 2 wide, 1 high
        P.clear(lx0, wy, lz, lx0, wy, lz)
    # slab ramp up to the pop hole: half a block per step, fence trestles below;
    # the floor in the pop hole is the last half-step
    steps = 2 * wy - 1
    for k in range(steps):
        lx = lx0 - steps + k
        h = (k + 1) / 2                                    # top surface after this step
        dy = math.ceil(h) - 1
        half = 'top' if h == int(h) else 'bottom'
        for lz in (lz0 + 2, lz0 + 3):
            P.put(lx, dy, lz, 'oak_slab', half=half)
            if dy >= 1:
                P.fill(lx, 0, lz, lx, dy - 1, lz, 'spruce_fence')
    # keeper's door on the -z face, ladder below it against the post and floor
    dlx = lx0 + 1
    P.clear(dlx, wy, lz0, dlx, wy + 1, lz0)
    w.door(*P.at(dlx, wy, lz0), K.DOOR, facing='-z')
    P.put(dlx, wy + 2, lz0, K.FEATURE)
    for dy in range(wy):
        P.put(dlx, dy, lz0 - 1, 'ladder', wall='+z')
    # nest boxes: hens sit on hoppers (eggs fall in), egg chest below
    nl = (lx0 + 3, lx0 + 4)
    for lx in nl:
        P.clear(lx, wy, lz0, lx, wy, lz0)                  # opening into the nest box
        P.put(lx, fl, lz0 - 1, 'hopper')
        P.put(lx, fl - 1, lz0 - 1, 'chest', facing='-z')
        if fl >= 2:
            P.fill(lx, 0, lz0 - 1, lx, fl - 2, lz0 - 1, K.BASE)
        P.put(lx, wy + 1, lz0 - 1, K.TRIM_SLAB)            # nest-box lid
    for lx in (nl[0] - 1, nl[1] + 1):                      # nest-box side walls
        P.put(lx, wy, lz0 - 1, K.BODY)
        P.put(lx, wy + 1, lz0 - 1, K.TRIM_SLAB)
    P.put(nl[0], wy, lz0 - 1, 'chicken', facing='-z')       # a hen on the nest
    K.window(w, *P.at(lx0, wy + K.WIN_UP, lz0 + 1), h=1, axis='z')
    ridge = S.gable_roof(w, x0, x1, z0, z1, y0 + SHED_H, K.ROOF, K.BODY, axis='x',
                         overhang=1, ridge=K.SLATE)
    return dict(ridge=ridge, nest=P.pt(nl[0] + 0.5, wy + 0.5, lz0 - 1),
                chest=P.pt(nl[1] + 0.5, fl - 0.5, lz0 - 1),
                ramp=P.pt(lx0 - steps / 2, wy / 2 + 0.2, lz0 + 3),
                ladder=P.pt(dlx + 0.5, 0.7, lz0 - 0.15),
                stilts=P.pt(lx0 + 0.5, fl / 2, lz0), roof=P.pt(lx0 + 2.5, ridge - P.g - 1.5, lz0 + 1))


# ================================================================ 16 x 16 livestock modules
def cow_pasture(w, x0, z0, g, p):
    """Single-species pasture: the whole plot is open grass for a herd of
    cows. Airlock entrance on the front, water trough, corner byre with the
    hay store."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'fence', skip=shelter_skip(P))
    al = airlock(P)
    ridge = corner_shelter(P)
    trough(P, 2, 12, 4)                                    # water trough: 4 cauldrons
    P.put(10, 0, 14, 'hay_block'); P.put(11, 0, 14, 'hay_block'); P.put(12, 0, 14, 'hay_block')
    P.put(10, 1, 14, 'hay_block'); P.put(11, 1, 14, 'hay_block')
    P.put(13, 0, 14, 'barrel'); P.put(14, 0, 13, 'barrel'); P.put(14, 0, 12, 'chest', facing='-x')
    lantern_post(P, 4, 7)
    lantern_post(P, 11, 6)
    n = herd(P, 'cow', [(2, 3, '+z'), (4, 2, '-x'), (12, 2, '-x'), (13, 4, '-z'),
                        (3, 9, '+x'), (6, 6, '+z'), (8, 8, '-x'), (13, 8, '-z'),
                        (6, 11, '+x'), (9, 13, '-z'), (11, 11, '-x')])
    return dict(
        name='Cow pasture', size='16 x 16', herd=f'{n} cows',
        labels=[('Outer gate (keystones, lanterns)', P.pt(8, 4.5, 0), 'right'),
                ('Airlock: inner gates, 2 x 2 vestibule', al['inner'], 'right'),
                (f'Herd: {n} cows on open grass', P.pt(13.5, 1.5, 4.5), 'right'),
                ('Corner byre, slate roof (open 2 sides)', P.pt(13, ridge - g - 1.5, 12.5),
                 'right'),
                ('Hay store + barrels in the byre', P.pt(11, 2, 14), 'right'),
                ('Water trough (cauldrons)', P.pt(3, 0.9, 12.5), 'left'),
                ('Lantern posts (no mob spawns)', P.pt(4.5, 2.5, 7.5), 'left'),
                ('Stone piers + oak fence on cobble sill', P.pt(0, 1.5, 4.5), 'left'),
                ('Corner pier, accent cap', P.pt(0, WALL_H + 2, 0), 'left')],
        mechanics=['Airlock: outer gate, vestibule, inner gate; close one before opening '
                   'the other',
                   'Breed with wheat; milk with a bucket; the byre keeps the herd dry',
                   'Fence on a 1-block sill: 2.5 high, nothing jumps it',
                   f'Room for a large herd: about 170 grass blocks for {n} cows'],
        enc=enc, **kit_keys(P, enc))


def sheep_pasture(w, x0, z0, g, p):
    """Sheep pasture: all grass (sheep regrow wool by eating it), airlock
    entrance, shearing fold in the front-right corner off the vestibule,
    water trough and corner byre with hay."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'fence', skip=shelter_skip(P))
    al = airlock(P)
    # shearing fold on the -x side: x 1..FOLD_W, z FOLD_Z..FOLD_Z+3, gate to the field
    fz0, fz1 = FOLD_Z, FOLD_Z + 3
    fence_line(P, 1, fz0 - 1, FOLD_W + 1, fz0 - 1)
    fence_line(P, 1, fz1 + 1, FOLD_W + 1, fz1 + 1)
    fence_line(P, FOLD_W + 1, fz0, FOLD_W + 1, fz1, gate_at=[(FOLD_W + 1, fz0 + 2)])
    P.put(1, 0, fz0, 'chest', facing='+x'); P.put(1, 0, fz0 + 1, 'barrel')
    P.put(1, 0, fz1, 'white_wool'); P.put(1, 1, fz1, 'white_wool'); P.put(2, 0, fz1, 'white_wool')
    ridge = corner_shelter(P)
    trough(P, 2, 12, 4)
    P.put(10, 0, 14, 'hay_block'); P.put(11, 0, 14, 'hay_block'); P.put(10, 1, 14, 'hay_block')
    P.put(12, 0, 14, 'barrel')
    lantern_post(P, 6, 10)
    lantern_post(P, 11, 7)
    n = herd(P, 'sheep', [(3, fz0 + 1, '+x'), (2, 2, '+z'), (4, 2, '-x'), (11, 2, '-x'),
                          (13, 3, '-z'), (8, 5, '+x'), (13, 6, '-z'), (8, 8, '-x'),
                          (4, 11, '+z'), (11, 11, '-x'), (14, 9, '-z'), (8, 13, '-x')])
    P.put(10, 0, 6, 'black_sheep', facing='+x')
    n += 1
    return dict(
        name='Sheep pasture', size='16 x 16', herd=f'{n} sheep',
        labels=[('Outer gate (keystones, lanterns)', P.pt(8, 4.5, 0), 'right'),
                ('Airlock: inner gates, 2 x 2 vestibule', al['inner'], 'right'),
                (f'Herd: {n} sheep on all-grass pasture', P.pt(8.5, 1.3, 8.5), 'left'),
                ('Corner byre, slate roof, hay', P.pt(13, ridge - g - 1.5, 12.5), 'right'),
                ('Water trough (cauldrons)', P.pt(3, 0.9, 12.5), 'left'),
                ('Wool chest, barrel, wool', P.pt(2.5, 1.0, fz1 + 0.5), 'left'),
                ('Shearing fold, gate to the field', P.pt(FOLD_W + 1.5, 0.9, fz0 + 2.5), 'left'),
                ('Lantern posts (no mob spawns)', P.pt(11.5, 2.5, 7.5), 'right'),
                ('Stone piers + oak fence on cobble sill', P.pt(0, 1.5, 2.5), 'left')],
        mechanics=['Sheep eat grass to regrow wool: the field is all grass, no paths',
                   'Shearing fold: lead a sheep in with wheat, shear, wool to the chest',
                   'Airlock: outer gate, vestibule, inner gate',
                   'Breed with wheat; dye a sheep to grow coloured wool'],
        enc=enc, **kit_keys(P, enc))


def pig_pen(w, x0, z0, g, p):
    """Pig pen: low stone wall, a mud wallow with a water hole, a feed
    trough, water cauldrons and a corner sty; airlock entrance."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall', skip=shelter_skip(P))
    al = airlock(P)
    ridge = corner_shelter(P)
    # mud wallow x 2..7, z 7..12 with a water hole; trodden dirt round it
    for lx in range(1, 9):
        for lz in range(6, 14):
            if (lx + 2 * lz) % 5 == 0:
                P.put(lx, -1, lz, 'dirt')
    surface(P, 2, 7, 7, 12, 'mud')
    P.put(1, -1, 9, 'mud'); P.put(8, -1, 10, 'mud'); P.put(5, -1, 13, 'mud')
    P.put(4, -1, 9, 'water'); P.put(5, -1, 9, 'water'); P.put(4, -1, 10, 'water')
    # feed trough: composters along a stone kerb, water cauldrons
    for lx in (11, 12, 13):
        P.put(lx, 0, 6, 'composter', level=.7)
    P.fill(10, 0, 6, 10, 0, 6, K.TRIM_SLAB); P.put(14, 0, 6, K.TRIM_SLAB)
    trough(P, 11, 9, 2)
    P.put(10, 0, 14, 'hay_block'); P.put(11, 0, 14, 'barrel'); P.put(12, 0, 14, 'barrel')
    P.put(11, 1, 14, 'barrel'); P.put(14, 0, 12, 'chest', facing='-x')
    lantern_post(P, 9, 9)
    lantern_post(P, 4, 2)
    n = herd(P, 'pig', [(3, 8, '+x'), (6, 8, '-z'), (5, 11, '-x'), (3, 12, '+z'),
                        (7, 10, '+z'), (12, 5, '+z'), (11, 3, '-x'), (13, 9, '-z'),
                        (10, 11, '+x'), (12, 12, '-x'), (2, 5, '+x')])
    return dict(
        name='Pig pen', size='16 x 16', herd=f'{n} pigs',
        labels=[('Outer gate (keystones, lanterns)', P.pt(8, 4.5, 0), 'right'),
                ('Airlock: inner gates', al['inner'], 'right'),
                ('Feed trough (composters)', P.pt(12.5, 1, 6.5), 'right'),
                ('Corner sty, slate roof (open 2 sides)', P.pt(13, ridge - g - 1.5, 12.5),
                 'right'),
                ('Hay, barrels, chest in the sty', P.pt(10.5, 1, 14.5), 'right'),
                (f'Herd: {n} pigs', P.pt(6.5, 0.8, 8.5), 'left'),
                ('Mud wallow + water hole', P.pt(4.5, 0, 10.5), 'left'),
                ('Water cauldrons', P.pt(12, 0.9, 9.5), 'right'),
                ('Low stone wall, slab cap', P.pt(0, 2.5, 4.5), 'left')],
        mechanics=['Breed with carrots, potatoes or beetroot (feed trough by the gate)',
                   'Low wall 2.5 high: pigs cannot get out; airlock at the gate',
                   'Mud is decoration (pigs do not need it); the sty keeps them dry'],
        enc=enc, **kit_keys(P, enc))


def chicken_coop(w, x0, z0, g, p):
    """Chicken coop plot: a stone hen house raised 1 block on short spruce posts
    with a short slab ramp and a keeper's ladder, nest boxes over hoppers into an egg chest, the
    whole plot a fenced chicken run with a dust bath, feeder and water;
    airlock entrance."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'fence')
    al = airlock(P)
    c = raised_coop(P, *COOP_AT)
    surface(P, 5, 7, 6, 8, 'gravel')                         # dust bath
    P.put(12, 0, 3, 'composter', level=.6)                   # feeder (seeds)
    P.put(13, 0, 3, 'barrel')
    trough(P, 12, 5, 2)
    lantern_post(P, 4, 8)
    n = herd(P, 'chicken', [(2, 4, '+z'), (4, 3, '-x'), (3, 6, '+x'), (6, 7, '-z'),
                            (10, 4, '-x'), (11, 7, '-z'), (14, 11, '+x'), (2, 9, '+z'),
                            (6, 13, '-x'), (10, 10, '+z'), (12, 11, '-x'), (2, 13, '+x')])
    n += 1                                                   # the hen in the nest box
    return dict(
        name='Chicken coop', size='16 x 16', herd=f'{n} chickens',
        labels=[('Outer gate + airlock', P.pt(8, 4.5, 0), 'right'),
                ('Raised hen house, slate roof', c['roof'], 'right'),
                ('Nest boxes on hoppers', c['nest'], 'right'),
                ('Egg chests on the ground under the hoppers', c['chest'], 'right'),
                ('Keeper\'s ladder + door', c['ladder'], 'right'),
                ('Water trough (feeder beside it)', P.pt(13.5, 1, 5.5), 'right'),
                ('Slab ramp to the pop hole', c['ramp'], 'left'),
                ('Short spruce posts: floor 1 block up', c['stilts'], 'left'),
                ('Dust bath (gravel)', P.pt(5.5, 0, 8), 'left'),
                (f'Run: {n} chickens', P.pt(6.5, 0.6, 7.5), 'left'),
                ('Stone piers + oak fence on cobble sill', P.pt(0, 1.5, 4.5), 'left')],
        mechanics=['Hens lay eggs where they stand: on the hoppers in the nest boxes the '
                   'eggs drop straight into the chest',
                   'Floor 1 block up: a ramp of 3 slab half-steps for the hens; the '
                   'keeper uses the 2-rung ladder and door',
                   'Breed with seeds; the fence on a sill (2.5) keeps them in',
                   'Airlock at the gate as in the pens'],
        enc=enc, **kit_keys(P, enc))


def bee_garden(w, x0, z0, g, p):
    """Bees and flowers: a flower meadow in striped beds (twelve flower types)
    on a gravel cross of paths, six beehives over campfires and a bee nest,
    a bench, and a small honey-and-candle hut. No trees."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'fence')            # see-through, so the beds show
    surface(P, 7, 8, 1, 14, 'gravel')
    surface(P, 1, 14, 7, 8, 'gravel')
    surface(P, 1, 6, 13, 13, 'gravel')                     # path in front of the hive row
    hx0, hx1, hz0, hz1 = HUT
    ridge = shed(P, hx0, hx1, hz0, hz1, ('-x', hx0, 11), axis='z',
                 windows=[(11, hz0, 'x')], overhang=0)
    # flower beds: two-row stripes per type
    beds = [((1, 6), (1, 6), ['red_tulip', 'orange_tulip', 'pink_tulip']),
            ((9, 14), (1, 6), ['white_tulip', 'allium', 'oxeye_daisy']),
            ((1, 6), (9, 12), ['dandelion', 'cornflower'])]
    for (a0, a1), (b0, b1), kinds in beds:
        for lz in range(b0, b1 + 1):
            kind = kinds[(lz - b0) // 2]
            for lx in range(a0, a1 + 1):
                if P.get(lx, 0, lz) is None and not _is_corner(P, lx, lz):
                    P.put(lx, 0, lz, kind)
    for lz in range(hz0, hz1 + 1):                          # strips round the hut
        P.put(14, 0, lz, 'blue_orchid')
    for lx in range(hx0, hx1 + 1):
        P.put(lx, 0, 14, 'azure_bluet' if lx % 2 else 'lily_of_the_valley')
    # hives over campfires: smoke keeps the bees calm at harvest
    hives = [(6, 6, '+z'), (9, 6, '+z'), (6, 9, '-z'), (1, 14, '-z'), (3, 14, '-z'),
             (5, 14, '-z')]
    for lx, lz, f in hives:
        P.put(lx, 0, lz, 'campfire')
        P.put(lx, 1, lz, 'beehive', facing=f)
        P.put(lx, 2, lz, K.TRIM_SLAB)
    for lx in (2, 4, 6):
        P.put(lx, 0, 14, 'poppy')
    P.put(14, 0, 8, 'campfire'); P.put(14, 1, 8, 'bee_nest', facing='-x')
    P.put(14, 2, 8, K.TRIM_SLAB)
    P.put(14, 0, 7, 'lily_of_the_valley')
    # bench on the edge of the back-left bed, facing the main path
    P.put(6, 0, 10, 'oak_stairs', facing='-x'); P.put(6, 0, 11, 'oak_stairs', facing='-x')
    # honey and candle store at the hut door
    P.put(9, 0, 13, 'honey_block'); P.put(9, 0, 9, 'barrel'); P.put(9, 1, 9, 'candle')
    P.put(9, 0, 10, 'barrel'); P.put(9, 1, 10, 'candle'); P.put(9, 0, 12, 'chest', facing='-x')
    lantern_post(P, 6, 1)
    lantern_post(P, 9, 1)
    bees = [(3, 3), (11, 3), (5, 10), (12, 5), (2, 11), (4, 5)]
    for k, (lx, lz) in enumerate(bees):
        P.put(lx, 1, lz, 'bee', facing=('-x', '+z', '-z', '+x')[k % 4])
    return dict(
        name='Bees + flowers', size='16 x 16', herd=f'{len(hives)} hives + 1 nest',
        labels=[('Gate: chiseled keystones, lantern piers', P.pt(8, 4.5, 0), 'right'),
                ('White tulip, allium, oxeye daisy', P.pt(12.5, 0.6, 4.5), 'right'),
                ('Red, orange, pink tulips', P.pt(5.5, 0.6, 3.5), 'left'),
                ('Beehive over a campfire (6)', P.pt(9.5, 1.5, 6), 'right'),
                ('Bee nest over a campfire', P.pt(14.5, 1.5, 8), 'right'),
                ('Honey + candle hut, slate roof', P.pt(11, ridge - g - 1.5, 11.5), 'right'),
                ('Hive row on the back wall', P.pt(3.5, 2.5, 14), 'left'),
                ('Dandelion, cornflower beds', P.pt(2.5, 0.6, 10.5), 'left'),
                ('Bench (oak stairs)', P.pt(6.5, 0.5, 11), 'left'),
                ('Gravel paths between the beds', P.pt(4, 0, 7.5), 'left'),
                ('Bees', P.pt(4.5, 1.7, 5.5), 'left')],
        mechanics=['A campfire under each hive calms the bees: take honey bottles and '
                   'honeycomb (shears) safely; a full hive drips honey',
                   'Bees fly up to about 22 blocks to flowers and back; twelve flower '
                   'types in the beds (single flowers can be bone-mealed to spread)',
                   'Honeycomb makes candles: the hut stores honey, combs and candles'],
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
                ('Barn back wall = edge row', P.pt(2.5, 5.5, 15.5), 'left')],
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
    # fields: x 1..13, rows of 8 (z 2..9), as the crop farm with a 1-wide walk
    # at x 7 in place of the 2-wide path
    za, zb = GRANGE_Z
    crop_rows(P, za, zb, [(lx - 1 if lx > 8 else lx, k) for lx, k in CROP_COLS])
    surface(P, 7, 7, 1, 14, 'dirt_path')
    for lx in (3, 11):                     # lanterns on posts in the channels
        P.fill(lx, 0, 6, lx, 1, 6, 'oak_fence')
        P.put(lx, 2, 6, 'lantern')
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
    c = check_crops(P)
    return dict(
        name='Grange (manor farmstead)', size='32 x 32 (four plots)', crops=c,
        herd=f'fields: 4 crops x{c["wheat"]}, pumpkin + melon x{c["pumpkin_stem"]} stems',
        labels=[('Main gate on the outward face', P.pt(16, 4.5, 0), 'right'),
                (crop_text(c, 'wheat'), P.pt(2.5, 0.5, 5.5), 'left'),
                (crop_text(c, 'carrots'), P.pt(4.5, 0.5, 6.5), 'left'),
                (crop_text(c, 'pumpkin_stem'), P.pt(6.5, 0.3, 8.5), 'left'),
                (crop_text(c, 'melon_stem'), P.pt(8.5, 0.3, 6.5), 'right'),
                (crop_text(c, 'potatoes'), P.pt(10.5, 0.5, 6.5), 'right'),
                (crop_text(c, 'beetroots'), P.pt(13.5, 0.5, 5.5), 'right'),
                ('Granary: staddles, 2-row floor', P.pt(20, 0.5, 6.5), 'right'),
                ('Paddock: cows + sheep', P.pt(23.5, 1.2, 18.5), 'right'),
                ('Farmyard + covered well', P.pt(15.5, 3.5, 18), 'left'),
                ('Tower windmill, slate cap', P.pt(8, MILL_H - 2, 26), 'left'),
                ('Sails (wool on oak arms)', P.pt(2, HUB + 0.5, hz), 'left'),
                ('Great barn, 2 storeys, hay loft at +6', P.pt(26, ridge - g - 4, 25),
                 'right'),
                ('Seam piers mark the four plots', P.pt(0, 3, 16), 'left')],
        mechanics=['Fields: rows of 8, 16 farmland per crop, 4 pumpkin and 4 melon '
                   'stems; farmland within 4 of the two channels',
                   'Windmill and granary are dressing/storage (no vanilla milling)',
                   'Paddock with gate off the farmyard; well = infinite water source '
                   '(2 x 2 in the game; drawn 1 x 1 here)'],
        enc=enc, **kit_keys(P, enc, [('Windmill top band ({B})',
                                       P.pt(tx0 + 2.5, MILL_H - 0.5, tz0), 'left')]))


def livestock_yard(w, x0, z0, g, p):
    """32 x 32 special (four plots): combined livestock yard. A central aisle
    from the shared airlock gate to a shared stone byre at the back; four
    paddocks off it with their own fence gates: cows front left, pigs front
    right, sheep back left, chickens back right (with a raised coop). No seam
    walls inside; seam piers on the outer sides."""
    P = Plot(w, x0, z0, g, nx=2, nz=2)
    ground(P)
    bx0, bx1, bz0 = YARD_BYRE
    back = [(lx, P.D - 1) for lx in range(bx0, bx1 + 1)]
    enc = enclosure(P, p, 'fence', gates=('-z',), skip=back)
    a0, a1 = YARD_AISLE                                     # aisle x a0..a1 (4 wide)
    al = airlock(P, a0 + 1, a0 - 1, a1 + 1)                 # vestibule = the aisle's first rows
    surface(P, a0, a1, 1, bz0 - 1, 'dirt_path')
    # aisle fences with paddock gates; dividers between front and back paddocks
    ga, gb = YARD_GATES
    fence_line(P, a0 - 1, AIRLOCK + 1, a0 - 1, bz0 - 1, gate_at=[(a0 - 1, ga), (a0 - 1, gb)])
    fence_line(P, a1 + 1, AIRLOCK + 1, a1 + 1, bz0 - 1, gate_at=[(a1 + 1, ga), (a1 + 1, gb)])
    dz = YARD_DIVIDE
    fence_line(P, 1, dz, a0 - 2, dz)
    fence_line(P, a1 + 2, dz, P.W - 2, dz)
    # shared byre: back wall in the edge row, gable facing the aisle, cart door
    top, ridge = _barn(P, bx0, bx1, bz0, P.D - 1, BARN_STOREYS, a0, axis='z')
    for lx, f in ((bx0, '-x'), (bx1, '+x')):               # side gates into the back paddocks
        P.clear(lx, 0, YARD_SIDE_GATE, lx, 1, YARD_SIDE_GATE)
        P.put(lx, 0, YARD_SIDE_GATE, 'oak_fence_gate', axis='z')
        P.put(lx, 2, YARD_SIDE_GATE, K.FEATURE)
    for lz in (P.D - 3, P.D - 2):                          # hay store at the back
        for lx in (bx0 + 1, bx0 + 2, bx1 - 2, bx1 - 1):
            P.put(lx, 0, lz, 'hay_block')
        P.put(bx0 + 1, 1, lz, 'hay_block'); P.put(bx1 - 1, 1, lz, 'barrel')
    # cows, front left
    trough(P, 2, 12, 3)
    P.put(11, 0, 2, 'hay_block'); P.put(12, 0, 2, 'hay_block')
    nc = herd(P, 'cow', [(3, 3, '+x'), (6, 2, '-x'), (9, 5, '-z'), (3, 7, '+z'),
                         (6, 8, '+x'), (10, 9, '-x'), (5, 11, '-z'), (11, 12, '-x')])
    # pigs, front right: mud wallow, feed trough
    surface(P, 24, 29, 8, 12, 'mud')
    P.put(26, -1, 10, 'water'); P.put(27, -1, 10, 'water')
    for lx in (20, 21, 22):
        P.put(lx, 0, 6, 'composter', level=.7)
    trough(P, 29, 6, 2, axis='z')
    npg = herd(P, 'pig', [(21, 4, '+z'), (24, 3, '-x'), (28, 5, '-z'), (21, 8, '+x'),
                          (25, 8, '-x'), (28, 11, '-z'), (22, 12, '+x'), (25, 12, '-z')])
    # sheep, back left: all grass
    trough(P, 2, 28, 3)
    P.put(2, 0, dz + 1, 'hay_block'); P.put(3, 0, dz + 1, 'hay_block')
    ns = herd(P, 'sheep', [(4, 17, '+x'), (8, 16, '-x'), (11, 19, '-z'), (3, 21, '+z'),
                           (7, 20, '+x'), (5, 25, '-x'), (9, 24, '-z'), (8, 28, '+x')])
    P.put(2, 0, 24, 'black_sheep', facing='+z'); ns += 1
    # chickens, back right: raised coop
    c = raised_coop(P, *YARD_COOP)
    trough(P, 21, 16, 2)
    P.put(23, 0, 16, 'composter', level=.6)
    nh = herd(P, 'chicken', [(20, 22, '+x'), (23, 22, '-x'), (27, 23, '-z'), (29, 25, '-x'),
                             (21, 26, '+z'), (24, 28, '-z'), (28, 29, '-x'), (20, 29, '+x'),
                             (27, 18, '-x')])
    nh += 1
    for lx, lz in ((4, 5), (8, 13), (26, 6), (5, 23)):
        lantern_post(P, lx, lz)
    return dict(
        name='Livestock yard', size='32 x 32 (four plots)',
        herd=f'{nc} cows, {npg} pigs, {ns} sheep, {nh} chickens',
        labels=[('Shared gate + airlock (2 x 4 vestibule)', P.pt(16, 4.5, 0), 'right'),
                ('Central aisle, paddock gates off it', P.pt(a1 + 1.5, 0.9, ga + 0.5), 'right'),
                (f'Pigs ({npg}): mud wallow, water', P.pt(26.5, 0.5, 11), 'right'),
                ('Pig feed trough (composters)', P.pt(21.5, 1, 6.5), 'right'),
                (f'Chickens ({nh}) + raised coop', c['roof'], 'right'),
                ('Shared stone byre, hay inside, cart door', P.pt(bx0 + 2, ridge - g - 2, 27),
                 'left'),
                (f'Cows ({nc})', P.pt(9.5, 1.4, 5.5), 'right'),
                ('Water troughs (cauldrons)', P.pt(3, 0.9, 12.5), 'left'),
                (f'Sheep ({ns}) on grass', P.pt(4.5, 1.2, 17.5), 'left'),
                ('Byre side gates to the back paddocks', P.pt(bx0, 1, YARD_SIDE_GATE + 0.5),
                 'left'),
                ('Seam piers mark the four plots', P.pt(0, 3, 16), 'left')],
        mechanics=['One airlock serves the whole yard: every paddock opens off the aisle, '
                   'so a stray only ever reaches the aisle',
                   'Each species has its own paddock (no mixing at breeding time)',
                   'The byre is the shared shelter and hay store, with gates into the '
                   'sheep and chicken paddocks'],
        enc=enc, **kit_keys(P, enc))


# ================================================================ tree farms
# Tree farms (Derek's request: a 32 x 32 tree farm or rows of 16 x 32 plots
# with a central logging hut; or species groves outside the castle). Growth
# rules are Minecraft Bedrock: saplings need light 9+ (sky light by day,
# lanterns at night), clear headroom above, and the 2 x 2 species (dark oak,
# giant spruce, jungle) only grow from four saplings planted in a square on
# one level. Grown trees, cut stumps and fresh saplings are mixed so the farm
# reads as worked: a cut tree leaves its bottom log (break it and replant).
TREE_SPACING = 4            # USER: 2-3 blocks between 1 x 1 saplings -> trunks every 4 (gap 3)
BIG_SPACING = 6             # ESTIMATE: 2 x 2 spots every 6 (gap 4 between the squares)
TREE_LANTERN = 1            # ESTIMATE: oak-fence rows under a tree-farm lantern (low, under the
                            # canopy; light 15 - distance, so a lantern lights 9+ within 5 steps)
LIGHT_MIN = 9               # MC rule: saplings grow at light 9 or more
HUT_W, HUT_D = 8, 6         # ESTIMATE: logging hut body 8 (x) by 6 (z), 4 wall rows to the roof
TF_HUT = (12, 13)           # ESTIMATE: 32 x 32 tree farm: hut corner (x 12..19, z 13..18)
TF_YARD = (10, 21, 11, 20)  # ESTIMATE: coarse-dirt work yard round the hut x0, x1, z0, z1
TF_ARMS = (15, 16)          # paths from the hut to the four sides (x 15..16 / z 15..16)
TP_PATH = (1, 2)            # ESTIMATE: 16 x 32 tree plot: walk along the -x side, x 1..2
TP_LANE = (7, 8)            # cross lane at z 7..8, lined up with the opened seam slots
TP_COLS = tuple(range(4, 13, TREE_SPACING))   # (4, 8, 12) ESTIMATE: 1 x 1 tree columns (x) in a 16 x 32 plot
TP_ROWS = (4, 11, 15, 19, 23, 27)    # ESTIMATE: 1 x 1 tree rows (z)
TP_BIG_COLS = (4, 4 + BIG_SPACING)          # (4, 10) ESTIMATE: 2 x 2 squares (lower corner x) in a 16 x 32 plot
TP_BIG_ROWS = (3, 12, 18, 24)        # ESTIMATE: 2 x 2 squares (lower corner z)
HUT_PLOT = (4, 9)           # ESTIMATE: hut corner in the 16 x 16 hut plot (x 4..11, z 9..14)

# species: log, leaves, sapling, 2 x 2?, headroom (MC: clear rows a sapling needs
# above it, ESTIMATE from the Bedrock tree sizes), canopy reach from the trunk
SPECIES = {
    'oak': dict(name='Oak', log='oak_log', leaves='oak_leaves', sapling='oak_sapling',
                big=False, headroom=7, reach=2),
    'birch': dict(name='Birch', log='birch_log', leaves='birch_leaves',
                  sapling='birch_sapling', big=False, headroom=8, reach=2),
    'spruce': dict(name='Spruce', log='spruce_log', leaves='spruce_leaves',
                   sapling='spruce_sapling', big=False, headroom=10, reach=2),
    'cherry': dict(name='Cherry', log='cherry_log', leaves='cherry_leaves',
                   sapling='cherry_sapling', big=False, headroom=9, reach=3),
    'dark_oak': dict(name='Dark oak', log='dark_oak_log', leaves='dark_oak_leaves',
                     sapling='dark_oak_sapling', big=True, headroom=9, reach=3),
    'giant_spruce': dict(name='Giant spruce', log='spruce_log', leaves='spruce_leaves',
                         sapling='spruce_sapling', big=True, headroom=30, reach=3),
    'jungle': dict(name='Jungle', log='jungle_log', leaves='jungle_leaves',
                   sapling='jungle_sapling', big=True, headroom=32, reach=3),
}
STATES = ('grown', 'grown', 'stump', 'grown', 'sapling', 'grown', 'sapling', 'stump')
SOFT = {'oak_leaves', 'birch_leaves', 'spruce_leaves', 'dark_oak_leaves', 'jungle_leaves',
        'cherry_leaves'}


def _h(seed, lo, hi):
    """Deterministic pseudo-random int in lo..hi from a seed."""
    return lo + (seed * 2654435761 >> 7) % (hi - lo + 1)


def _leaf(w, x, y, z, leaves):
    if (x, y, z) not in w:
        w.put(x, y, z, leaves)


def _blob(w, x0, x1, z0, z1, y, r, leaves, cut=True, seed=0):
    """One leaf layer: everything within r of the trunk square x0..x1, z0..z1,
    the r-by-r corners cut (some kept at random for a ragged edge)."""
    for x in range(x0 - r, x1 + r + 1):
        for z in range(z0 - r, z1 + r + 1):
            dx = max(0, x0 - x, x - x1)
            dz = max(0, z0 - z, z - z1)
            if cut and dx == r and dz == r and r > 0:
                if r == 1 or (x * 7 + z * 13 + y + seed) % 3:
                    continue
            _leaf(w, x, y, z, leaves)


def grow(w, x, y, z, sp, state='grown', seed=0):
    """A tree of species sp (SPECIES key) with its trunk (or the lower-left
    of its 2 x 2 trunk) at (x, z), standing on ground whose top is y - 1.
    state 'grown', 'stump' (bottom log left after felling) or 'sapling'.
    Returns the top y of the tree."""
    S_ = SPECIES[sp]
    log, lv, big = S_['log'], S_['leaves'], S_['big']
    n = 1 if big else 0
    if state == 'sapling':
        w.fill(x, y, z, x + n, y, z + n, S_['sapling'])
        return y
    if state == 'stump':
        w.fill(x, y, z, x + n, y, z + n, log)
        return y
    if sp in ('oak', 'birch'):
        h = _h(seed, 4, 6) + (1 if sp == 'birch' else 0)
        w.fill(x, y, z, x, y + h - 1, z, log)
        for dy in range(h - 3, h + 1):
            r = 2 if dy < h - 1 else 1
            _blob(w, x, x, z, z, y + dy, r, lv, seed=seed)
        return y + h
    if sp == 'spruce':
        h = _h(seed, 7, 9)
        w.fill(x, y, z, x, y + h - 1, z, log)
        _leaf(w, x, y + h, z, lv)
        _leaf(w, x, y + h + 1, z, lv)
        for k, dy in enumerate(range(h - 1, 1, -1)):
            r = [1, 1, 2, 1, 2, 1, 2, 2][min(k, 7)]
            if k == 1:
                r = 0
            _blob(w, x, x, z, z, y + dy, r, lv, seed=seed)
        return y + h + 1
    if sp == 'cherry':
        h = _h(seed, 4, 5)
        w.fill(x, y, z, x, y + h - 1, z, log)
        bx = 1 if seed % 2 else -1                     # a short leaning branch
        w.put(x + bx, y + h - 1, z, log)
        w.put(x + bx, y + h, z, log)
        for dy, r in ((h, 3), (h + 1, 3), (h + 2, 2)):
            for xx in range(x - r, x + r + 1):
                for zz in range(z - r, z + r + 1):
                    if abs(xx - x) + abs(zz - z) <= r + 1 - (dy == h + 2):
                        _leaf(w, xx, y + dy, zz, lv)
        for xx, zz in ((x - 2, z + 1), (x + 2, z - 1), (x + 1, z + 2), (x - 1, z - 2)):
            _leaf(w, xx, y + h - 1, zz, lv)             # hanging blossom
        return y + h + 2
    if sp == 'dark_oak':
        h = _h(seed, 6, 7)
        w.fill(x, y, z, x + 1, y + h - 1, z + 1, log)
        w.put(x - 1, y + h - 2, z, log)                 # stubby root branches
        w.put(x + 2, y + h - 3, z + 1, log)
        for dy, r in ((h - 2, 3), (h - 1, 3), (h, 2), (h + 1, 1)):
            _blob(w, x, x + 1, z, z + 1, y + dy, r, lv, seed=seed)
        return y + h + 1
    if sp == 'giant_spruce':
        h = _h(seed, 17, 20)
        w.fill(x, y, z, x + 1, y + h - 1, z + 1, log)
        for dy in range(h + 1, 5, -1):
            k = h + 1 - dy
            r = min(3, (k + 2) // 3) - (1 if k % 3 == 0 and k > 3 else 0)
            _blob(w, x, x + 1, z, z + 1, y + dy, max(r, 0), lv, seed=seed)
        return y + h + 1
    if sp == 'jungle':
        h = _h(seed, 15, 17)
        w.fill(x, y, z, x + 1, y + h - 1, z + 1, log)
        for dy, r in ((h - 2, 3), (h - 1, 3), (h, 2), (h + 1, 1)):
            _blob(w, x, x + 1, z, z + 1, y + dy, r, lv, seed=seed)
        for bx, bz, by in ((-1, 0, h - 6), (2, 1, h - 9)):   # side branches with leaf tufts
            w.put(x + bx, y + by, z + bz, log)
            w.put(x + bx * 2 - (bx > 0), y + by + 1, z + bz, log)
            ex = x + bx * 2 - (bx > 0)
            _blob(w, ex, ex, z + bz, z + bz, y + by + 2, 1, lv, cut=False)
            _blob(w, ex, ex, z + bz, z + bz, y + by + 3, 1, lv)
        return y + h + 1
    raise KeyError(sp)


def plant(P, spots, sp, states=STATES, offset=0):
    """Plant species sp at local spots [(lx, lz), ...] in a mix of states.
    Returns [(lx, lz, state), ...]."""
    out = []
    for i, (lx, lz) in enumerate(spots):
        st = states[(i + offset) % len(states)]
        grow(P.w, *P.at(lx, 0, lz), sp, st, seed=i * 7 + lx * 3 + lz + offset)
        out.append((lx, lz, st))
    return out


def lamp_cover(cells, candidates):
    """Greedy set of lantern spots (from candidates) that lights every
    sapling cell to LIGHT_MIN, keeping out of each sapling's 3 x 3 column."""
    reach = 15 - LIGHT_MIN - TREE_LANTERN
    cand = [c for c in candidates
            if all(max(abs(c[0] - x), abs(c[1] - z)) >= 2 for x, z in cells)]
    left, out = set(cells), []
    while left:
        best = max(cand, key=lambda c: (sum(abs(c[0] - x) + abs(c[1] - z) <= reach
                                            for x, z in left), -c[1], -c[0]))
        hit = {(x, z) for x, z in left if abs(best[0] - x) + abs(best[1] - z) <= reach}
        assert hit, 'no lantern spot lights the remaining saplings'
        out.append(best)
        left -= hit
    return out


def tree_lanterns(P, spots):
    for lx, lz in spots:
        K.lantern_post(P.w, *P.at(lx, 0, lz), h=TREE_LANTERN)


def sapling_cells(trees, sp):
    """Every sapling cell a spot needs (4 for a 2 x 2 species)."""
    n = 2 if SPECIES[sp]['big'] else 1
    return [(lx + a, lz + b) for lx, lz, _ in trees for a in range(n) for b in range(n)]


def check_growth(P, trees, sp, lamps, dy=0):
    """Assert the Minecraft growth rules for every spot as if it held a sapling:
    block light 15 - (Manhattan distance to the nearest lantern) >= LIGHT_MIN
    (lanterns at y TREE_LANTERN), and no solid block (anything but leaves,
    logs of a felled tree, saplings) in the 3 x 3 column above the sapling up to
    the species' headroom (hut roofs, lantern posts, walls). Returns the
    worst light level."""
    worst = 15
    hr = SPECIES[sp]['headroom']
    own = {SPECIES[sp]['log'], SPECIES[sp]['sapling']} | SOFT
    for cx, cz in sapling_cells(trees, sp):
        d = min(abs(cx - lx) + abs(cz - lz) + TREE_LANTERN for lx, lz in lamps)
        light = 15 - d
        assert light >= LIGHT_MIN, f'{sp} sapling at ({cx}, {cz}): light {light}'
        worst = min(worst, light)
        for ddy in range(1, hr + 1):
            for ax in (-1, 0, 1):
                for az in (-1, 0, 1):
                    b = P.get(cx + ax, dy + ddy, cz + az)
                    assert b is None or b.name in own, \
                        f'{sp} at ({cx}, {cz}): {b.name} blocks growth at +{ddy}'
    return worst


def logging_hut(P, lx0, lz0, doors=('-x', '+x', '+z')):
    """Logging hut, HUT_W x HUT_D, castle style: stone walls (cobble base)
    4 rows to a slate gable along z (overhang 1, so the eaves shelter a
    woodpile on the -x side), stripped-oak timber: posts and a lintel beam
    across the open front bay, a beam and king post in the front gable.
    Inside the bay: a crafting table, two double chests, barrels.
    doors: other faces with a dark oak door (middle of the face).
    Returns label points."""
    w = P.w
    lx1, lz1 = lx0 + HUT_W - 1, lz0 + HUT_D - 1
    x0, y0, z0 = P.at(lx0, 0, lz0)
    x1, _, z1 = P.at(lx1, 0, lz1)
    S.box(w, x0, x1, z0, z1, y0, y0 + SHED_H - 1, K.BODY, deck=False)
    K.band(w, x0, x1, z0, z1, y0, K.BASE)
    P.clear(lx0 + 1, SHED_H - 1, lz0 + 1, lx1 - 1, SHED_H - 1, lz1 - 1)   # open to the roof
    P.fill(lx0 + 1, -1, lz0 + 1, lx1 - 1, -1, lz1 - 1, 'spruce_planks')   # plank floor
    # open front bay between timber posts, timber lintel beam
    P.clear(lx0 + 2, 0, lz0, lx1 - 2, SHED_H - 2, lz0)
    for lx in (lx0 + 1, lx1 - 1):
        P.fill(lx, 0, lz0, lx, SHED_H - 2, lz0, 'stripped_oak_log')
    P.fill(lx0 + 1, SHED_H - 1, lz0, lx1 - 1, SHED_H - 1, lz0, 'stripped_oak_log')
    mid_x, mid_z = lx0 + HUT_W // 2 - 1, lz0 + HUT_D // 2 - 1
    for side in doors:
        if side == '-x':
            c = (lx0, mid_z)
        elif side == '+x':
            c = (lx1, mid_z)
        else:
            c = (mid_x, lz1)
        P.clear(c[0], 0, c[1], c[0], 1, c[1])
        w.door(*P.at(c[0], 0, c[1]), K.DOOR, facing=side)
        P.put(c[0], 2, c[1], K.FEATURE)
    if '+z' not in doors:
        K.window(w, *P.at(mid_x, K.WIN_UP, lz1), h=K.WIN_H)
    # inside: work bench and storage, visible through the open bay
    P.put(lx0 + 2, 0, lz0 + 1, 'crafting_table')
    P.put(lx0 + 1, 0, lz1 - 1, 'chest', facing='+x')
    P.put(lx0 + 2, 0, lz1 - 1, 'chest', facing='-z')
    P.put(lx1 - 2, 0, lz1 - 1, 'chest', facing='-z')
    P.put(lx1 - 1, 0, lz1 - 1, 'chest', facing='-x')
    P.put(lx1 - 1, 0, lz0 + 1, 'barrel'); P.put(lx1 - 1, 1, lz0 + 1, 'barrel')
    P.put(lx1 - 1, 0, lz0 + 2, 'barrel')
    P.put(mid_x, SHED_H - 1, mid_z, 'lantern', hanging=True)
    ridge = S.gable_roof(w, x0, x1, z0, z1, y0 + SHED_H, K.ROOF, K.BODY, axis='z',
                         overhang=1, ridge=K.SLATE)
    # timber in the front gable: a beam on the wall head and a king post
    for lx in range(lx0, lx1 + 1):
        b = P.get(lx, SHED_H, lz0)
        if b is not None and b.name == K.BODY:
            P.put(lx, SHED_H, lz0, 'stripped_oak_log')
    for dy in range(SHED_H + 1, ridge - P.g):
        for lx in (mid_x, mid_x + 1):
            b = P.get(lx, dy, lz0)
            if b is not None and b.name == K.BODY:
                P.put(lx, dy, lz0, 'stripped_oak_log')
    return dict(ridge=ridge, bay=P.pt(lx0 + 2.5, 1.2, lz0), roof=P.pt(mid_x + 1, ridge - P.g - 1.5,
                lz0 + 2), table=P.pt(lx0 + 2.5, 1, lz0 + 1.5), chests=P.pt(lx1 - 1.5, 1, lz1 - 1),
                gable=P.pt(mid_x + 1, SHED_H + 1.5, lz0))


def woodpile(P, lx, lz0, lz1, h=2, axis='x'):
    """Stacked log piles (ends facing along axis) lx, lz0..lz1, h high,
    the top row stepped back at the ends."""
    for lz in range(lz0, lz1 + 1):
        top = h if lz0 < lz < lz1 else h - 1
        for dy in range(top):
            P.put(lx, dy, lz, 'log_pile', axis=axis)


def nursery(P, lx0, lz, kinds, facing='-z'):
    """Sapling nursery: a bench of top oak slabs with potted saplings of
    every species (stock for replanting; potted saplings never grow)."""
    for k, sp in enumerate(kinds):
        P.put(lx0 + k, 0, lz, 'oak_slab', half='top')
        P.put(lx0 + k, 1, lz, 'flower_pot', plant=SPECIES[sp]['sapling'])


# ---------------------------------------------------------------- option A: 32 x 32 tree farm
TF_JUST_CUT = ('stump', 'sapling', 'sapling', 'grown', 'stump', 'sapling', 'sapling',
               'stump')   # harvest rotation: the front-left quadrant was just felled
TF_QUADS = {   # quadrant -> species (one per quadrant)
    'fl': 'oak', 'fr': 'birch', 'bl': 'spruce', 'br': 'dark_oak'}


def tree_farm(w, x0, z0, g, p):
    """32 x 32 special (four plots): tree farm round a central logging hut.
    One species per quadrant (oak front left, birch front right, spruce back
    left, dark oak back right, 2 x 2), trunks every 4 (gap 3) for the 1 x 1
    species and three 2 x 2 squares for the dark oak. Paths from the hut's
    work yard to all four sides; low lanterns between the trees keep every
    sapling at light 9+. Low stone wall, gate on the front, no seam walls
    inside, seam piers and seam slots on the outer sides."""
    P = Plot(w, x0, z0, g, nx=2, nz=2)
    ground(P)
    enc = enclosure(P, p, 'wall', gates=('-z',))
    a0, a1 = TF_ARMS
    yx0, yx1, yz0, yz1 = TF_YARD
    surface(P, yx0, yx1, yz0, yz1, 'coarse_dirt')
    surface(P, a0, a1, 1, yz0 - 1, 'dirt_path')                  # gate -> hut
    surface(P, a0, a1, yz1 + 1, P.D - 2, 'dirt_path')            # hut -> back
    surface(P, 1, yx0 - 1, a0, a1, 'dirt_path')                  # hut -> -x side
    surface(P, yx1 + 1, P.W - 2, a0, a1, 'dirt_path')            # hut -> +x side
    surface(P, a0, a1, yz0, TF_HUT[1] - 1, 'dirt_path')
    hx, hz = TF_HUT
    hut = logging_hut(P, hx, hz)
    # woodpiles under the -x eaves (either side of the door) and on the +x side
    woodpile(P, hx - 1, hz, hz + 1, h=2)
    woodpile(P, hx - 1, hz + 4, hz + 5, h=2)
    woodpile(P, hx + HUT_W, hz + 4, hz + 5, h=2)
    P.put(hx + 1, 0, hz - 2, 'chopping_block')
    P.put(hx, 0, hz - 2, 'log_pile', axis='z')
    P.put(hx + 2, 0, hz - 1, 'stripped_oak_log')
    nursery(P, hx + 3 + 2, hz - 2, ['oak', 'birch', 'spruce'])
    P.put(hx + HUT_W, 0, hz - 2, 'composter', level=.6)
    P.put(hx + HUT_W - 1, 0, hz - 1, 'flower_pot', plant='dark_oak_sapling')
    # trees: 1 x 1 grid {3, 7, 11} mirrored per quadrant, minus the yard corner
    trees, lamps, worst = {}, {}, {}
    grid = range(3, 12, TREE_SPACING)                            # 3, 7, 11
    base = [(x, z) for z in grid for x in grid if (x, z) != (11, 11)]
    lamp = [(5, 5), (9, 5), (5, 9), (9, 9)]
    m = P.W - 1

    def mir(pts, q):
        return [(m - x if q[1] == 'r' else x, m - z if q[0] == 'b' else z) for x, z in pts]
    for k, q in enumerate(('fl', 'fr', 'bl')):
        tree_lanterns(P, mir(lamp, q))
        lamps[q] = mir(lamp, q)
    big = [(26, 20), (20, 26), (26, 26)]
    lamps['br'] = [(29, 21), (29, 26), (20, 29), (23, 23)]
    tree_lanterns(P, lamps['br'])
    for k, q in enumerate(('fl', 'fr', 'bl')):
        st = TF_JUST_CUT if q == 'fl' else STATES
        trees[q] = plant(P, mir(base, q), TF_QUADS[q], states=st, offset=k * 3)
    trees['br'] = plant(P, big, 'dark_oak', states=('grown', 'sapling', 'grown'))
    for q in trees:
        worst[q] = check_growth(P, trees[q], TF_QUADS[q], lamps[q])
    for lx, lz in ((a0 - 1, 1), (a1 + 1, 1), (a0 - 1, P.D - 2)):
        lantern_post(P, lx, lz)
    n = {q: len(t) for q, t in trees.items()}
    sap_fl = max((x + z, (x + .5, .8, z + .5)) for x, z, st in trees['fl'] if st == 'sapling')[1]
    stump_fl = max(((x - z, x + z), (x + .5, 1, z + .5))             # not behind the grown oak
                   for x, z, st in trees['fl'] if st == 'stump')[1]
    return dict(
        name='Tree farm (four plots)', size='32 x 32 (four plots)',
        herd=f'{n["fl"]} oak, {n["fr"]} birch, {n["bl"]} spruce, {n["br"]} dark oak (2 x 2)',
        trees=trees, light=min(worst.values()),
        labels=[('Main gate on the outward face', P.pt(16, 4.5, 0), 'right'),
                ('Oak quadrant, just felled + replanted (8 spots)', P.pt(*sap_fl), 'left'),
                ('Birch quadrant: grown, stumps, saplings (8)', P.pt(24, 7, 3), 'right'),
                ('Spruce quadrant (8 spots)', P.pt(7, 9, 24), 'left'),
                ('Dark oak: three 2 x 2 squares', P.pt(27, 8, 27), 'right'),
                ('Logging hut: slate roof, timber gable', hut['roof'], 'right'),
                ('Open bay: crafting table, chests, barrels', hut['bay'], 'right'),
                ('Woodpile under the eaves', P.pt(hx - 1, 1.5, hz + 0.5), 'left'),
                ('Sapling nursery (potted stock)', P.pt(hx + 6.5, 1.4, hz - 2), 'right'),
                ('Chopping block', P.pt(hx + 1.5, 0.8, hz - 1.5), 'left'),
                ('Cut stump: break it, replant', P.pt(*stump_fl), 'left'),
                ('Low lanterns between the trees: light 9+', P.pt(5.5, 1.5, 5.5), 'left'),
                ('Seam piers mark the four plots', P.pt(0, 3, 16), 'left')],
        mechanics=['Saplings need light 9+: a lantern within 5 steps of every sapling '
                   f'(lowest {min(worst.values())}, checked by script)',
                   'Gap of 3 between 1 x 1 trunks; 2 x 2 dark oak needs four saplings in a '
                   'square, with 4 blocks between squares',
                   'Headroom checked by script: nothing solid within 1 block of a sapling, up '
                   'to 7 (oak), 8 (birch), 10 (spruce), 9 (dark oak) rows',
                   'A felled tree leaves its bottom log in the drawing: break it and replant; '
                   'bone meal from the composter speeds growth'],
        enc=enc, **kit_keys(P, enc))


# ---------------------------------------------------------------- option B: 16 x 32 plots
def tree_plot(w, x0, z0, g, p, sp):
    """16 x 32 tree plot (one plot wide, two deep), one species. Fence
    enclosure (light, so the trees show), gate on the front. A path runs from
    the gate along the -x side (x 1..2) to the back; a cross lane at z 7..8
    lines up with the side seam slots, which open into the neighbours (and the
    logging-hut plot). 1 x 1 species: trunks on a 4-grid, 3 columns by 6
    rows; 2 x 2 species: 2 columns by 4 rows of squares."""
    P = Plot(w, x0, z0, g, nx=1, nz=2)
    ground(P)
    enc = enclosure(P, p, 'fence', gates=('-z',))
    S_ = SPECIES[sp]
    p0, p1 = TP_PATH
    l0, l1 = TP_LANE
    surface(P, p0, p1, 1, P.D - 2, 'dirt_path')
    surface(P, p0, 8, 1, 2, 'dirt_path')                        # gate -> side path
    surface(P, 1, P.W - 2, l0, l1, 'dirt_path')                 # cross lane
    if S_['big']:
        spots = [(x, z) for z in TP_BIG_ROWS for x in TP_BIG_COLS]
        lamps = lamp_cover([(x + a, z + b) for x, z in spots for a in (0, 1) for b in (0, 1)],
                           [(x, z) for x in range(3, P.W - 1) for z in range(3, P.D - 1)
                            if z not in TP_LANE])
        states = ('grown', 'sapling', 'stump', 'grown')
    else:
        spots = [(x, z) for z in TP_ROWS for x in TP_COLS]
        lamps = [(6, 6), (10, 6), (6, 13), (10, 13), (6, 21), (10, 21), (6, 29), (10, 29)]
        states = STATES
    tree_lanterns(P, lamps)
    trees = plant(P, spots, sp, states=states, offset=len(sp))
    worst = check_growth(P, trees, sp, lamps)
    P.put(14, 0, 1, 'chest', facing='-x'); P.put(13, 0, 1, 'composter', level=.6)
    big = S_['big']
    lab = f'{S_["name"]}: {len(trees)} ' + ('2 x 2 squares' if big else 'spots, trunks every 4')
    return dict(
        name=f'{S_["name"]} plot', size='16 x 32 (two plots deep)', herd=lab, trees=trees,
        light=worst,
        labels=[(lab, P.pt(8, 7, 16), 'right'),
                ('Gate on the front', P.pt(8, 4.5, 0), 'right'),
                ('Walk along the -x side', P.pt(1.5, 0.2, 20), 'left'),
                ('Cross lane to the seam slots', P.pt(14, 0.2, 7.5), 'right'),
                ('Low lanterns (light 9+)', P.pt(6.5, 1.5, 13.5), 'left')],
        mechanics=[f'Light 9+ at every sapling (lowest {worst}); headroom '
                   f'{S_["headroom"]} rows checked'],
        enc=enc, **kit_keys(P, enc))


def tree_plot_oak(w, x0, z0, g, p):
    return tree_plot(w, x0, z0, g, p, 'oak')


def tree_plot_birch(w, x0, z0, g, p):
    return tree_plot(w, x0, z0, g, p, 'birch')


def tree_plot_spruce(w, x0, z0, g, p):
    return tree_plot(w, x0, z0, g, p, 'spruce')


def tree_plot_dark_oak(w, x0, z0, g, p):
    return tree_plot(w, x0, z0, g, p, 'dark_oak')


def hut_plot(w, x0, z0, g, p):
    """16 x 16 logging-hut plot for the end of a row of tree plots: the
    logging hut (door to the back field, open bay onto the cross lane),
    woodpiles, chopping block, sapling nursery bench with every species,
    composters (bone meal), a sapling chest. Wall enclosure, gate on the
    front, the +x seam slot opens onto the first tree plot's lane."""
    P = Plot(w, x0, z0, g)
    ground(P)
    enc = enclosure(P, p, 'wall', gates=('-z',))
    hx, hz = HUT_PLOT
    l0, l1 = TP_LANE
    surface(P, 1, 14, 1, hz - 1, 'coarse_dirt')                 # work yard in front
    surface(P, 7, 8, 1, l1, 'dirt_path')
    surface(P, 1, 14, l0, l1, 'dirt_path')                      # lane to the +x slot
    hut = logging_hut(P, hx, hz, doors=('-x', '+x'))
    woodpile(P, hx - 1, hz + 1, hz + 4, h=3)                    # under the -x eaves
    for lz in (1, 2, 3):                                        # log stacks, front right
        for lx in (11, 12, 13):
            for dy in range(3 if lz < 3 else 2):
                P.put(lx, dy, lz, 'log_pile', axis='z')
    P.put(10, 0, 5, 'chopping_block')
    P.put(11, 0, 5, 'stripped_oak_log'); P.put(12, 0, 5, 'stripped_spruce_log')
    kinds = ['oak', 'birch', 'spruce', 'cherry', 'dark_oak', 'jungle']
    nursery(P, 3, 3, kinds[:3])
    nursery(P, 3, 5, kinds[3:])
    for lz in (3, 5):
        P.put(6, 0, lz, 'composter', level=.6)
    P.put(1, 0, 1, 'chest', facing='+z'); P.put(2, 0, 1, 'barrel')
    lantern_post(P, 6, 2)
    lantern_post(P, 9, 2)
    lantern_post(P, 13, 12)
    lantern_post(P, 2, 12)
    return dict(
        name='Logging hut plot', size='16 x 16',
        herd='hut, woodpiles, nursery of 6 species',
        hut=hut,
        labels=[('Logging hut: slate roof, timber gable', hut['roof'], 'right'),
                ('Open bay: crafting table, 4 chests, barrels', hut['bay'], 'right'),
                ('Woodpile under the eaves', P.pt(hx - 1, 2, hz + 2.5), 'left'),
                ('Log stacks + chopping block', P.pt(12, 3, 2), 'right'),
                ('Sapling nursery: potted stock, 6 species', P.pt(4, 1.5, 5.5), 'left'),
                ('Composters (bone meal)', P.pt(6.5, 1, 3.5), 'left')],
        mechanics=['Potted saplings never grow: they are the replanting stock',
                   'Composters turn leaves and saplings into bone meal'],
        enc=enc, **kit_keys(P, enc))


MODULES_16 = [('crop', crop_farm), ('cows', cow_pasture), ('sheep', sheep_pasture),
              ('pigs', pig_pen), ('coop', chicken_coop), ('bees', bee_garden)]
MODULES_MULTI = [('field', crop_field, (1, 2)), ('barn', tithe_barn, (2, 1)),
                 ('grange', grange, (2, 2)),
                 ('yard', livestock_yard, (2, 2))]
# kit.MODULES format: key -> (builder, footprint in 16 x 16 cells (x, z), catalog entry)
MODULES = {
    'crop': (crop_farm, (1, 1), 'Crop farm'),
    'field': (crop_field, (1, 2), 'Crop field, 16 x 32'),
    'cows': (cow_pasture, (1, 1), 'Cow pasture'),
    'sheep': (sheep_pasture, (1, 1), 'Sheep pasture'),
    'pigs': (pig_pen, (1, 1), 'Pig pen'),
    'coop': (chicken_coop, (1, 1), 'Chicken coop'),
    'bees': (bee_garden, (1, 1), 'Bees + flowers'),
    'barn': (tithe_barn, (2, 1), 'Tithe barn + stable yard'),
    'grange': (grange, (2, 2), 'Grange'),
    'yard': (livestock_yard, (2, 2), 'Livestock yard'),
    'trees': (tree_farm, (2, 2), 'Tree farm, 32 x 32'),
    'tree_oak': (tree_plot_oak, (1, 2), 'Tree plot, 16 x 32'),
    'tree_birch': (tree_plot_birch, (1, 2), 'Tree plot, 16 x 32'),
    'tree_spruce': (tree_plot_spruce, (1, 2), 'Tree plot, 16 x 32'),
    'tree_dark_oak': (tree_plot_dark_oak, (1, 2), 'Tree plot, 16 x 32'),
    'hut': (hut_plot, (1, 1), 'Logging hut plot'),
}
TREE_KEYS = ('trees', 'tree_oak', 'tree_birch', 'tree_spruce', 'tree_dark_oak', 'hut')
