"""Färgargården, the dye ward (PROPOSAL): the builders for ward_dye_scene.py and test_ward_dye.py.

A 3 x 4 plot ward for everything made with dye (USER, Dec 2026: wool, banners, carpets,
beds, stained glass, terracotta): a dye garden across the front row, 16 small sheep pens
on the west two columns, the Dyehouse on two plots of the east column and the Kiln house
on the back-east corner plot. Its place in Järngård is not chosen (USER: "Ignore placement
for now"), and no ward number is assigned yet, so it is drawn in its own design frame.

Frame: x 0..47 across the front (+x = east), y up (walking level g = 9 = world Y 93, as
ward 1), z 0..63 into the ward (+z = south, the gate faces north). The curtain, its corner
towers and the gatehouse come from ward 1's ward file and kits (castlekit.Ward, the
greymantle curtain spec, variant buttressed_wallrail): the curtain is 4 thick centred on
the outer plot seams (x -2..1 and 46..49, z -2..1 and 62..65), the 8 x 8 corner towers
are centred on the corner seam points (x -4..3 / 44..51, z -4..3 / 60..67) and the
gatehouse stands on the front wall, centred on plot (1, 0) (x 24). The geometry tests
read these from the built World, not from these notes.

Derek's rule (USER, verbatim): "I want there to be room around the buildings so even when
they are in the corner, they are not touching the wall or the corner towers." Every
building keeps WALL_CLEARANCE open blocks to the curtain's inner face and to every tower,
and no cellar reaches under them; the sheep pens follow the same rule.

Source tags: USER (Derek), PLAN (the agreed plan v3), FILE / CODE (ward 1's data and
kits), COUNT (derived), ESTIMATE (a proposal made here).
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'greymantle')   # the style
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.join(CASTLE, 'dyehouse'))
sys.path.insert(0, os.path.join(CASTLE, 'kiln_house'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from castlekit import Ward                            # noqa: E402
import dyehouse_kit as DK                             # noqa: E402
import kiln_house_kit as KK                           # noqa: E402

# ---------------------------------------------------------------- grid
WARD = 'v10_ward'           # FILE: ward 1's ward file: plot size, curtain spec and variant, towers
PLOT = 16                   # USER: 16 x 16 plots
BORDER = 2                  # USER: 2-block plot border (4-wide lanes)
PLOTS = (3, 4)              # USER: "make the ward 3x4"
GATE_PLOT = (1, 0)          # PLAN: the gatehouse centred on the front wall (x 24)
WALL_CLEARANCE = DK.WALL_CLEARANCE   # ESTIMATE (USER rule): open blocks between a building and
#                             the curtain's inner face or a tower
DY = None                   # set in build(): world Y 93 -> design g (9)
COLOURS = DK.COLOURS

# ---------------------------------------------------------------- front row j 0: the dye garden (PLAN)
GARDEN = (2, 45, 2, 13)     # PLAN: plots (0..2, 0) merged, usable x 2..45, z 2..13
GATE_PATH_X = (22, 25)      # PLAN: 4-wide path from the gate through the garden to the lane
STRIP_W, STRIP_L = 2, 8     # USER: 2 x 8 strips
STRIP_Z = (5, 12)           # ESTIMATE: z 5..12 (the plan's z 4..11 moved 1 back: the gatehouse's
#                             inner face stands at z 4 for x 17..30, and two strips sit in front of it)
SLOTS_X = (3, 6, 9, 12, 15, 18, 27, 30, 33, 36, 39, 42)   # PLAN: strip x0, west then east of the path
REGROW = (('Rose bush', 'red', 'rose_bush'), ('Beetroot', 'red', 'beetroots'),
          ('Sunflower', 'yellow', 'sunflower'), ('Peony', 'pink', 'peony'),
          ('Lilac', 'magenta', 'lilac'), ('Cactus', 'green', 'cactus'),
          ('Cocoa on jungle logs', 'brown', 'cocoa'))       # PLAN: 7 regrowing strips, then 5 spare
COMPOSTERS = (27, 43, 13)   # PLAN: composters on the garden's back edge, east of the path
LIGHT_POSTS = ((14, 13), (31, 13))   # ESTIMATE: two lanterns on posts at the garden's back edge

# ---------------------------------------------------------------- sheep pens: plots (0..1, 1..3) (PLAN)
PEN_AREA = (2, 29, 18, 61)  # PLAN: usable x 2..29, z 18..61 (28 x 44)
FENCE_CLEARANCE = 2         # ESTIMATE: fences stay 2 open blocks off the curtain and the towers
#                             (USER: the 2-block rule is for buildings; the fences only have to
#                             stay off the wall and the tower, kept at 2 for consistency)
PEN_X = (4, 29)             # COUNT: west back fence x 4 (2 clear of the west curtain's inner face
#                             x 1), east back fence x 29 (the usable edge, on the lane)
PEN_Z = (18, 58)            # COUNT: front fence z 18 on the lane's edge (no entrance apron: the
#                             4-wide lane z 14..17 in front serves), back fence z 58 (3 clear of
#                             the back curtain z 62; z 59..61 left as a grass strip)
TOWER_BW = (3, 60)          # FILE: the back-west corner tower's inner corner (x <= 3, z >= 60).
#                             Only the last west pen's back corner comes near it, so only that
#                             corner is cut back to keep FENCE_CLEARANCE (2 cells less grass)
WALK_W = 4                  # USER: 4-wide walkway down the middle
PEN_IN_X = 9                # COUNT: (26 - 4 fences - 4 walkway) / 2 = 9 inside across
PEN_PITCH = 5               # COUNT: fences every 5, 4 inside along z: 8 pens from z 18 to z 58
PENS_PER_ROW = 8            # USER: 16 colours, two rows of 8
# The "double gate" is an airlock (USER, verbatim: "double gate is the lock style entrance. so I
# can close one before opening another, in case a sheep follows me out."). One vestibule is shared
# by two neighbouring pens: on the fence between them, at the walkway, 1 wide x 2 deep inside
# (ESTIMATE), with ONE outer gate on the walkway fence and an inner gate into each of the two pens.
# It costs each pen 2 cells (its inner gate and the fence beside it); a 1 x 1 vestibule would cost
# the same, because its inner gates need the same fence beside them, so the 2-deep one gives room
# to step in with a sheep on a lead.
VESTIBULE = (1, 2)          # ESTIMATE: inside, wide (along z) x deep (along x, into the row)
FENCE = 'spruce_fence'
FENCE_GATE = 'spruce_fence_gate'
PEN_SHEEP = 2               # ESTIMATE: sheep drawn per pen (Derek: 2 to 8 per colour)
PEN_LAMPS_EVERY = 2         # ESTIMATE: a lantern on the walkway fence post of every 2nd divider
#                             (the dividers without a vestibule)

# ---------------------------------------------------------------- buildings on the east column (PLAN, cleared)
DYEHOUSE_AT = (DK.WARD_X0, DK.WARD_Z0)   # PLAN: x 34, z 18 (plots (2, 1) + (2, 2))
KILN_AT = (KK.WARD_X0, KK.WARD_Z0)       # PLAN: x 34, z 50 (plot (2, 3))


def _too_near_tower(x, z):
    """True if a fence on (x, z) would come closer than FENCE_CLEARANCE to the back-west tower."""
    tx, tz = TOWER_BW
    return max(max(0, x - tx), max(0, tz - z)) - 1 < FENCE_CLEARANCE


def pen_geometry():
    """Fences, airlock vestibules, gates and pens of the two rows (ward design x, z).

    Each pen: colour, rect (its fence rectangle before any cut), cells (the grass inside),
    gate (its inner gate), vestibule (index into vestibules). Each vestibule: cells, outer
    (the gate on the walkway fence), inner (the two inner gates), pens."""
    x0, x1 = PEN_X
    wf = x0 + 1 + PEN_IN_X                    # west row's walkway fence (x 14)
    walk = (wf + 1, wf + WALK_W)              # walkway x 15..18
    ef = walk[1] + 1                          # east row's walkway fence (x 19)
    assert ef + PEN_IN_X + 1 == x1, (ef, x1)
    z_f = [PEN_Z[0] + PEN_PITCH * n for n in range(PENS_PER_ROW + 1)]
    assert z_f[-1] == PEN_Z[1], z_f
    rows, vests, fences, gates = [], [], set(), set()
    for r, (near, far, cols) in enumerate(((wf, x0, COLOURS[:8]), (ef, x1, COLOURS[8:]))):
        lo, hi = min(near, far), max(near, far)
        s = -1 if near > far else 1           # into the row from the walkway
        pens = []
        for n in range(PENS_PER_ROW):
            za, zb = z_f[n], z_f[n + 1]
            cells = {(x, z) for x in range(lo + 1, hi) for z in range(za + 1, zb)}
            pens.append(dict(colour=cols[n], rect=(lo, hi, za, zb), cells=cells))
        for n in range(1, PENS_PER_ROW, 2):   # a vestibule on every 2nd divider
            zf = z_f[n]
            vc = [(near + s * k, zf) for k in range(1, VESTIBULE[1] + 1)]
            inner = [(near + s, zf - 1), (near + s, zf + 1)]
            side = [(near + s * k, zf + d) for k in range(2, VESTIBULE[1] + 1) for d in (-1, 1)]
            for pn, cell in ((n - 1, inner[0]), (n, inner[1])):
                p = pens[pn]
                p['cells'] -= set(inner) | set(side)
                p['gate'] = cell
                p['vestibule'] = len(vests)
            vests.append(dict(cells=vc, outer=(near, zf), inner=inner, pens=(cols[n - 1], cols[n]),
                              row=r))
        for p in pens:                        # keep the fences off the back-west tower
            p['cells'] = {(x, z) for (x, z) in p['cells']
                          if not any(_too_near_tower(x + dx, z + dz)
                                     for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
        rows.append(dict(near=near, far=far, lo=lo, hi=hi, pens=pens))
    inside = set().union(*(p['cells'] for r in rows for p in r['pens']))
    open_ = inside | {c for v in vests for c in v['cells']}
    for (x, z) in inside:                     # the fence: every cell round the grass (8 ways)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = (x + dx, z + dz)
                if c not in open_:
                    fences.add(c)
    for v in vests:
        gates.add(v['outer'])
        gates.update(v['inner'])
    fences -= gates
    for r in rows:
        for p in r['pens']:
            p['inside'] = (min(c[0] for c in p['cells']), max(c[0] for c in p['cells']),
                           min(c[1] for c in p['cells']), max(c[1] for c in p['cells']))
    return dict(walk=walk, z_f=z_f, rows=rows, vestibules=vests, fences=fences, gates=gates,
                back_strip=(z_f[-1] + 1, PEN_AREA[3]))


# ================================================================= the ward
def ward():
    """The dye ward as a castlekit Ward on ward 1's data: 3 x 4 plots from (0, 0), the curtain
    on all four sides, the four corner towers and the gatehouse on plot (1, 0). No seam towers:
    with 3 plots across, the front and back walls have no middle seam, and a seam tower in
    the middle of the east side would stand at the Dyehouse (ESTIMATE, see README)."""
    wd = Ward(WARD)
    w2 = copy.copy(wd)
    w2.data = copy.deepcopy(wd.data)
    ni, nj = PLOTS
    w2.origin = (0, 0)
    w2.n = (ni, nj)
    w2.grid_box = (0, PLOT * ni - 1, 0, PLOT * nj - 1)
    out = w2.data['curtain']['offset_out']
    gb = w2.grid_box
    w2.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
    w2.data['grid']['plots'] = [ni, nj]
    w2.data['grid']['origin'] = [0, 0]
    keep = ('gatehouse', 'corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
    w2.data['buildings'] = [dict(b, plot=list(GATE_PLOT)) if b['id'] == 'gatehouse' else dict(b)
                            for b in wd.data['buildings'] if b['id'] in keep]
    w2.placements = {p['id']: p for p in w2.data['buildings']}
    w2.__dict__.pop('_tower_boxes', None)
    return w2


def place(w, src, at, dy):
    """Copy a module World into the ward World at (x0, z0), world Y -> design y by dy."""
    x0, z0 = at
    for (x, y, z), b in src.blocks.items():
        w.blocks[(x + x0, y + dy, z + z0)] = b


def ground(w, g):
    """Grass over the merged areas (their inner lanes dropped), the gate path."""
    gx0, gx1, gz0, gz1 = GARDEN
    w.fill(gx0, g - 1, gz0, gx1, g - 1, gz1, 'grass_block')
    a, b, c, d = PEN_AREA
    w.fill(a, g - 1, c, b, g - 1, d, 'grass_block')
    w.fill(DYEHOUSE_AT[0], g - 1, DYEHOUSE_AT[1], 45, g - 1, 45, 'grass_block')
    w.fill(KILN_AT[0], g - 1, KILN_AT[1], 45, g - 1, 61, 'grass_block')
    w.fill(GATE_PATH_X[0], g - 1, 2, GATE_PATH_X[1], g - 1, PLOT + 1, 'dirt_path')


def garden(w, g, info):
    strips = []
    for k, x0 in enumerate(SLOTS_X):
        cells = [(x, z) for x in range(x0, x0 + STRIP_W) for z in range(STRIP_Z[0], STRIP_Z[1] + 1)]
        if k < len(REGROW):
            name, colour, plant = REGROW[k]
        else:
            name, colour, plant = 'Spare', None, None
        for x, z in cells:
            if plant == 'cactus':
                w.put(x, g - 1, z, 'sand')
                if (x + z) % 2 == 0:                               # cactus needs a free cell round it
                    w.put(x, g, z, 'cactus')
            elif plant == 'cocoa':
                w.put(x, g - 1, z, 'grass_block')
                if x == x0:                                        # a jungle log post, cocoa on its east face
                    if z % 2 == 1:
                        for y in (g, g + 1):
                            w.put(x, y, z, 'jungle_log')
                        w.put(x + 1, g + 1, z, 'cocoa', facing='-x')
            elif plant in ('rose_bush', 'sunflower', 'peony', 'lilac'):
                w.put(x, g - 1, z, 'grass_block')
                if plant == 'sunflower':
                    w.put(x, g, z, 'sunflower')
                else:
                    w.put(x, g, z, plant)
                    w.put(x, g + 1, z, plant, half='upper')
            elif plant == 'beetroots':
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, 'beetroots')
            else:
                w.put(x, g - 1, z, 'farmland')
        strips.append(dict(name=name, colour=colour, x=(x0, x0 + STRIP_W - 1), z=STRIP_Z))
    for k, x0 in enumerate(SLOTS_X):                               # 1-wide walks between the strips
        xw = x0 + STRIP_W
        if xw not in GATE_PATH_X and xw < GARDEN[1] and k not in (5, 11):
            w.fill(xw, g - 1, STRIP_Z[0], xw, g - 1, STRIP_Z[1], 'dirt_path')
    for k, x0 in enumerate(SLOTS_X):                               # water for the farmland strips
        plant = REGROW[k][2] if k < len(REGROW) else None
        if plant in (None, 'beetroots'):
            w.put(x0, g - 1, (STRIP_Z[0] + STRIP_Z[1]) // 2, 'water')
            w.remove(x0, g, (STRIP_Z[0] + STRIP_Z[1]) // 2)
    cx0, cx1, cz = COMPOSTERS
    w.fill(cx0, g, cz, cx1, g, cz, 'composter')
    for x, z in LIGHT_POSTS:
        w.put(x, g, z, 'spruce_fence')
        w.put(x, g + 1, z, 'lantern')
    info['strips'] = strips


def pens(w, g, info):
    pg = pen_geometry()
    wx0, wx1 = pg['walk']
    w.fill(wx0, g - 1, PEN_Z[0], wx1, g - 1, PEN_Z[1], 'dirt_path')   # walkway
    for (x, z) in pg['fences']:
        w.put(x, g, z, FENCE)
    for v in pg['vestibules']:
        x, z = v['outer']
        w.put(x, g, z, FENCE_GATE, facing='+x')            # on the walkway fence (runs along z)
        for (x, z) in v['inner']:
            w.put(x, g, z, FENCE_GATE, facing='+z')        # in a short fence along x
        for (x, z) in [v['outer']] + v['cells'] + v['inner']:
            w.put(x, g - 1, z, 'dirt_path')
    for r in pg['rows']:
        inward = 1 if r['far'] == r['lo'] else -1
        for p in r['pens']:
            ia, ib, ic, idd = p['inside']
            sheep = 'sheep' if p['colour'] == 'white' else 'black_sheep' if p['colour'] == 'black' \
                else f"{p['colour']}_sheep"
            for k in range(PEN_SHEEP):
                w.put(ia + 2 + 4 * k, g, ic + 2, sheep, facing='+z' if k else '-z')
            cz = idd if (r['far'] + inward, idd) in p['cells'] else ic
            p['cauldron'] = (r['far'] + inward, cz)
            w.put(p['cauldron'][0], g, cz, 'water_cauldron')   # a drink at the back fence
    for k, z in enumerate(pg['z_f']):
        if k % PEN_LAMPS_EVERY == 0:
            for r in pg['rows']:
                w.put(r['near'], g + 1, z, 'lantern')
    info['pens'] = pg
    def grass(x, z):                          # a grass block with nothing on it but sheep
        top = w.blocks.get((x, g, z))
        return w.blocks[(x, g - 1, z)].name == 'grass_block' and (top is None or top.name.endswith('sheep'))
    info['pen_grass'] = {p['colour']: sum(grass(x, z) for (x, z) in p['cells'])
                         for r in pg['rows'] for p in r['pens']}


def build(modules=True):
    """The dye ward. Returns dict(world, wd, own, infos, dye, kiln, g, dy)."""
    wd = ward()
    w, own, infos, blds = wd.build(pads=True, curtain=True)
    g = wd.g
    dy = g - DK.GROUND
    info = {}
    ground(w, g)
    garden(w, g, info)
    pens(w, g, info)
    res = dict(world=w, wd=wd, own=own, infos=infos, g=g, dy=dy, info=info)
    if modules:
        dw, dinfo = DK.build(context=False)
        kw, kinfo = KK.build(context=False)
        place(w, dw, DYEHOUSE_AT, dy)
        place(w, kw, KILN_AT, dy)
        res.update(dye=(dw, dinfo), kiln=(kw, kinfo))
    return res


# ================================================================= clearance
def ring_cells(res, above=True):
    """Design (x, z) cells of the curtain, towers and gatehouse at or above the walking level
    (above=True) or anywhere (above=False, the foundations too)."""
    g = res['g']
    out = set()
    for k in ('curtain', 'corner_fl', 'corner_fr', 'corner_br', 'corner_bl', 'gatehouse'):
        for (x, y, z) in res['own'].get(k, ()):
            if y >= g or not above:
                out.add((x, z))
    return out


def tower_cells(res):
    g = res['g']
    return {(x, z) for k in ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
            for (x, y, z) in res['own'].get(k, ()) if y >= g}


def module_cells(src, at, y_min=None, y_max=None):
    x0, z0 = at
    return {(x + x0, z + z0) for (x, y, z) in src.blocks
            if (y_min is None or y >= y_min) and (y_max is None or y <= y_max)}


def gap(cells, obstacles):
    """Smallest number of open blocks between two cell sets along x or z (Chebyshev distance
    minus 1: two cells touching at a corner have a gap of 0)."""
    best = None
    for (x, z) in cells:
        for (a, b) in obstacles:
            d = max(abs(x - a), abs(z - b)) - 1
            if best is None or d < best:
                best = d
    return best


def clearances(res):
    """{name: (gap to the curtain / towers above ground, gap to them at any depth,
    footprint box)} for the Dyehouse, the Kiln house and the sheep pens."""
    wall = ring_cells(res)
    deep = ring_cells(res, above=False)
    out = {}
    for name, key, at in (('Dyehouse', 'dye', DYEHOUSE_AT), ('Kiln house', 'kiln', KILN_AT)):
        src = res[key][0]
        above = module_cells(src, at, y_min=DK.GROUND)
        below = module_cells(src, at, y_max=DK.GROUND - 1)
        east = {c for c in above if c[0] >= 30}                    # the side facing the curtain
        xs, zs = [c[0] for c in above], [c[1] for c in above]
        bx = (min(c[0] for c in below), max(c[0] for c in below), min(c[1] for c in below), max(c[1] for c in below))
        out[name] = dict(gap=gap(east, wall), gap_below=gap(below, deep),
                         box=(min(xs), max(xs), min(zs), max(zs)), cellar=bx)
    pg = res['info']['pens']
    g = res['g']
    pen = {(x, z) for (x, y, z), b in res['world'].blocks.items()
           if y == g and b.name in (FENCE, FENCE_GATE) and x <= PEN_X[1] and z >= PEN_AREA[2]}
    out['Sheep pens'] = dict(gap=gap(pen, wall), gap_below=None,
                             box=(min(c[0] for c in pen), max(c[0] for c in pen),
                                  min(c[1] for c in pen), max(c[1] for c in pen)), cellar=None)
    return out
