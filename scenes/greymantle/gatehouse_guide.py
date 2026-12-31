"""Gatehouse build guide: the v10 ward's gatehouse, stage by stage, in
Minecraft WORLD coordinates (the user's site).

Builds the gatehouse exactly as `kit.gatehouse` builds it (the kit is called,
nothing is re-implemented) at the place vision.py puts it (gate plot (2, 0),
front curtain, g 9), with its foundation (`kit.foundation`) and a short stub
of curtain (`kit.curtain`) on each side for context, on FLAT ground whose top
is the floor level (a real site: the foundation is one layer where the ground
is level). Every coordinate printed is a world coordinate, from
gatehouse_world.py (the one place that maps design -> world: gate chunk,
facing, walking Y). Renders, for the build guide PDF (gatehouse_guide_pdf.py):

    out/gatehouse_guide_site.png           v10 ward site plan, chunks + world coordinates
    out/gatehouse_guide_iso.png            finished gatehouse, field side
    out/gatehouse_guide_iso_ward.png       finished gatehouse, ward side
    out/gatehouse_guide_stage<N>.png       cumulative build stages 1..7
    out/gatehouse_guide_plan_y<YY>.png     one-layer plans with a block grid (YY = design y)
    out/gatehouse_guide_front.png          front elevation (field side)
    out/gatehouse_guide_section_x.png      section through the passage
    out/gatehouse_guide_section_z.png      section through the walk doors
    out/gatehouse_guide_bom.json / .md     bill of materials per stage + check + world data

The bill of materials is counted from the built World, per stage and in
total, and checked against the published v10 total (1,457, vision.py on its
crowned hill, `vision_materials.md`) by rebuilding vision.py's ward and
counting the blocks it attributes to the gatehouse.

    python -m blockrender scenes/greymantle/gatehouse_guide.py
    (or the one-step driver: scenes/greymantle/gatehouse_guide_world.py)

Design frame (internal only): vision.py's x, y, z. The renders are drawn in
it (front of the build at the bottom of plans); rulers and labels print
world X / Y / Z through gatehouse_world.
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                               # noqa: E402
import vision as V                            # noqa: E402
import gatehouse_world as GW                  # noqa: E402
from blockrender import World, render as _render, iso, ortho, L, Style  # noqa: E402

OUT = 'out'
PREFIX = f'{OUT}/gatehouse_guide'

# ---------------------------------------------------------------- placement (v10)
G = V.WALL_G['front']           # CODE (vision.py v10): front wall and gatehouse at g 9
CX0, CZ0 = V.gate_cell()        # CODE: front wall cell origin (56, 22) on gate plot (2, 0)
COLOURWAY = V.GATE_CW           # CODE: 'light' (accent A diorite, accent B deepslate bricks)
PUBLISHED_TOTAL = 1457          # vision_materials.md / kit_building_materials.pdf (v10)
STUB = 6                        # ESTIMATE (view only): curtain shown 6 blocks past each side
TERRAIN_PAD = 5                 # ESTIMATE (view only): terrain drawn this far round the footprint
LABEL_SIZE = 38                 # ESTIMATE (view only): label font px, sized for the PDF pages
PLAN_SCALE = 62                 # ESTIMATE (view only): px per block in the plans
ISO_SCALE = 30                  # ESTIMATE (view only): px per block in the iso views
TERRAIN_ROWS = 2                # ESTIMATE (view only): grass + dirt rows drawn under the surface
FLAT_GROUND = True              # ASSUMPTION (real site): ground level with the floor blocks (Y 63);
                                # False = the v10 design hill (original guide)
SITE_SCALE = 26                 # ESTIMATE (view only): px per block in the ward site plan
SITE_LABEL = 48                 # ESTIMATE (view only): label font px in the site plan
RULER_PX = 26                   # ESTIMATE (view only): ruler font px (4-digit world numbers)
SITE_RULER_PX = 44              # ESTIMATE (view only): ruler font px in the site plan

# ---------------------------------------------------------------- derived sizes (from kit)
X0 = CX0 + K.GATE_X                         # 58: body west wall (v2; was 57)
X1 = X0 + K.GATE_W - 1                      # 69: body east wall (12 wide, CODE)
BZ0 = CZ0 + K.GATE_FRONT                    # 21: body front wall (1 outside the field face)
BZ1 = BZ0 + K.GATE_D - 1                    # 27: body back wall (7 deep, CODE)
TZ0 = CZ0 - K.GATE_PROJECT                  # 19: flanking towers' front face
T = G + K.GATE_H - 1                        # 20: top wall row of the body (g + 11)
TT = T + K.GATE_TOWER_UP                    # 26: top wall row of the towers (g + 17)
XM = (X0 + X1) // 2                         # 63: west of the two centre columns
MID = sorted({XM, X0 + X1 - XM})            # [63, 64]: the centre pair (one column if odd)
XC = (X0 + X1 + 1) / 2                      # 64.0: the centre line, between x 63 | 64
AX0 = X0 + (K.GATE_W - K.ARCH_W) // 2       # 62 ...
AX1 = AX0 + K.ARCH_W - 1                    # ... 65: passage, 4 wide (USER)
WALK = G + K.WALL_WALK                      # 15: wall walk / upper floor
TOWERS = [(X0, X0 + K.GATE_TOWER - 1), (X1 - K.GATE_TOWER + 1, X1)]   # x 58..60, 67..69
RZ0 = V.RING[2]                             # 22: curtain field face
WALK_Z = (CZ0 + K.WALK_ROWS[0], CZ0 + K.WALK_ROWS[1])   # 23..24
FOOT = (X0, X1, TZ0, BZ1)                   # 12 x 9 footprint incl. the towers
FOOT_D = BZ1 - TZ0 + 1                      # 9
FOOT_N = K.GATE_W * FOOT_D                  # 108 foundation columns


def render(*a, **k):
    """blockrender.render with the guide's larger labels (readable on a PDF
    page) and the world compass rose on every view."""
    k.setdefault('style', Style(label_size=LABEL_SIZE, label_gap=16))
    k.setdefault('compass', GW.rose())
    return _render(*a, **k)


# world-coordinate text (gatehouse_world does the mapping)
X_, Z_, Y_, XZ = GW.tx, GW.tz, GW.ty, GW.txz
YW = GW.Y
CP = GW.compass
FIELD, WARD = CP('-z'), CP('+z')            # 'north' / 'south' for a north-facing gate
VIEW_FRONT_LEFT = GW.diag('-z', '-x')       # where the 'front-left' camera stands
VIEW_BACK_RIGHT = GW.diag('+z', '+x')


# ---------------------------------------------------------------- stages
STAGES = [
    (1, 'Foundation (cobblestone plinth)'),
    (2, 'Ground storey walls, towers and the passage arch'),
    (3, 'First floor slab (passage ceiling)'),
    (4, 'Upper storey, windows and wall-walk doors'),
    (5, 'Roof deck slab, machicolations and parapet'),
    (6, 'Flanking tower tops'),
    (7, 'Roof, portcullis, banners and torches'),
]
ROOF_BLOCKS = {K.SLATE, K.ROOF}
DETAIL_BLOCKS = {'torch', K.BANNER}


def stage_of(x, y, z, name):
    """Build stage (1..7) of a gatehouse block. Stages are cumulative and
    follow the build order a player would use: by height, with the arch
    ring in stage 2 and the roof and small details last."""
    if name in ROOF_BLOCKS or name in DETAIL_BLOCKS:
        return 7
    if name == K.BARS and z == BZ0 + 1:            # raised portcullis row
        return 7
    if y < G:
        return 1
    if y <= G + K.ARCH_H - 1:
        return 2
    if y <= G + K.STOREY - 1:                      # g+4..g+5: slab rows
        arch = z in (BZ0, BZ1) and AX0 - 1 <= x <= AX1 + 1 and \
            name in (K.DIORITE['full'], K.FEATURE)
        return 2 if arch else 3
    if y <= G + 2 * K.STOREY - 3:                  # g+6..g+9
        return 4
    if y <= T + 2:                                 # g+10..g+13
        return 5
    return 6


# ---------------------------------------------------------------- build
def natural_ground(flat=FLAT_GROUND):
    """Ground under and around the gatehouse. flat: level with the floor
    blocks (top block at g - 1 = world Y 63), a real site's best case.
    Otherwise the v10 design hill (vision.build_site, before the plot pads)."""
    if flat:
        return {(x, z): G for x in range(V.SITE[0], V.SITE[1] + 1)
                for z in range(V.SITE[2], V.SITE[3] + 1)}
    _, ground = V.build_site()
    return ground


def build(flat=FLAT_GROUND):
    """Fresh World: foundation + kit.gatehouse + curtain stubs, as vision.py
    places them. Returns (world, gate positions, curtain positions, info, ground)."""
    ground = natural_ground(flat)
    ground0 = dict(ground)
    w = World()
    p = K.PALETTES[COLOURWAY]
    # curtain stubs first (as in vision.build_ring), skipping the gatehouse box
    side_x0, side_z0 = V.side_cell('front')
    skip = [K.gatehouse_box(CX0, CZ0)]
    u_l = (X0 - STUB - side_x0, X0 - 1 - side_x0)
    u_r = (X1 + 1 - side_x0, X1 + STUB - side_x0)
    cur = set()
    for u0, u1 in (u_l, u_r):
        before = set(w.blocks)
        K.curtain(w, side_x0, side_z0, G, K.PALETTES[V.CURTAIN_CW], 'front', u0=u0, u1=u1,
                  skip=skip, ground=ground)
        cur |= set(w.blocks) - before
    before = set(w.blocks)
    K.foundation(w, ground, [(x, z) for x in range(FOOT[0], FOOT[1] + 1)
                             for z in range(FOOT[2], FOOT[3] + 1)], G)
    info = K.gatehouse(w, CX0, CZ0, G, p)
    gate = set(w.blocks) - before
    cur -= gate
    K.weather(w)
    return w, gate, cur, info, ground0


def terrain(w, ground0, taken):
    """View-only terrain round the gatehouse (flat site, or the v10 hill with
    the gate plot's pad at g behind the field face). Not counted in any bill."""
    ter = World()
    for x in range(FOOT[0] - STUB - 1, FOOT[1] + STUB + 2):
        for z in range(FOOT[2] - TERRAIN_PAD, FOOT[3] + TERRAIN_PAD + 1):
            gr = ground0[(x, z)]
            if z >= V.GRID[2]:
                gr = max(gr, G)
            for k in range(TERRAIN_ROWS + 1):
                y = gr - 1 - k
                if (x, y, z) in taken or any((x, yy, z) in taken for yy in range(y, G)):
                    continue
                ter.put(x, y, z, 'grass_block' if k == 0 else 'dirt')
    return ter


def vision_check():
    """Rebuild vision.py's ward and count what it attributes to the gatehouse."""
    w, ground, info, own = V.build()

    def mine(x, y, z):
        return own.of.get((x, y, z)) == 'gate' and w.get(x, y, z).name != V.LANE
    c = K.count(w, keep=mine)
    pos = {p for p in w.blocks if mine(*p)}
    pads_under = {p for p, k in own.of.items() if k == 'pads' and p[1] == G - 1 and
                  FOOT[0] <= p[0] <= FOOT[1] and FOOT[2] <= p[2] <= FOOT[3]}
    # block extents of the wall pieces (with corbels, parapets, plinths)
    ext = {}
    for q, k in own.of.items():
        if q not in w.blocks or not (k in ('curtain', 'gate') or k.startswith(('seam_', 'corner_'))):
            continue
        e = ext.setdefault(k, [q[0], q[0], q[1], q[1], q[2], q[2]])
        e[0], e[1] = min(e[0], q[0]), max(e[1], q[0])
        e[2], e[3] = min(e[2], q[1]), max(e[3], q[1])
        e[4], e[5] = min(e[4], q[2]), max(e[5], q[2])
    return c, pos, w, pads_under, own, ext


# ---------------------------------------------------------------- bill of materials
def bom(w, gate):
    per = {s: Counter() for s, _ in STAGES}
    for (x, y, z) in gate:
        b = w.get(x, y, z)
        if b is None:
            continue
        if b.name.endswith('_door') and b.get('half') == 'upper':
            continue
        per[stage_of(x, y, z, b.name)][b.name] += 1
    return per


def stacks(n):
    s, r = divmod(n, 64)
    if s == 0:
        return f'{r}'
    return f'{s} x 64' + (f' + {r}' if r else '')


# ---------------------------------------------------------------- render helpers
def sub(w, keep):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if keep(p)}
    return out




def labels_finished(p):
    labs = [L(K.accent_text(t, p).replace('(g+6)', f'(Y {YW(WALK)})'), pt, side)
            for t, pt, side in INFO['accents'] if not t.startswith('Hipped')]
    labs += [
        L(f'Body {K.GATE_W} x {K.GATE_D}: {X_(X0, X1)}, {Z_(BZ0, BZ1)}', (X1 + 0.5, G + 6, BZ0), 'left'),
        L(f'Flanking towers 3 x 3 to {Z_(TZ0)}; tower deck Y {YW(TT + 1)}',
          (X1 - 0.5, TT + 1, TZ0), 'left'),
        L(f'Passage {K.ARCH_W} wide x {K.ARCH_H} high: {X_(AX0, AX1)}, {Y_(G, G + 3)}', (AX1 + 0.5, G + 1, BZ0),
          'left'),
        L('Hipped slate roof inside the parapet', (XM + 3.5, T + 2.5, BZ0 + 4), 'left'),
        L('Curtain stub (context, built with the wall)', (X1 + STUB - 1, WALK + 1, RZ0), 'left'),
        L(f'Cobblestone foundation, top at Y {YW(G - 1)}', (X0 + 2, G - 0.5, TZ0), 'right'),
    ]
    return labs


def right(labs):
    """All labels in the right column (ortho views: keeps the rulers clear)."""
    return [L(l.text, l.at, 'left') for l in labs]


# ---------------------------------------------------------------- site plan (whole ward)
SITE_CLIP = (V.RING[0] - 4, V.RING[1] + 4, V.RING[2] - 5, V.RING[3] + 4)   # view only


def site_plan(vw):
    """Top view of vision.py's whole v10 ward with world coordinates, chunk
    boundaries (dashed blue) and the gate chunk (dashed red)."""
    x0, x1, z0, z1 = SITE_CLIP
    world = vw.clipped(x=(x0, x1), z=(z0, z1))
    ytop = 60
    guides = []
    def edge(f, v):
        """True if a chunk edge runs between design blocks v - 1 and v."""
        return (f(v) // GW.CHUNK) != (f(v - 1) // GW.CHUNK)
    for x in range(x0, x1 + 2):
        if edge(GW.fx, x):
            guides.append(((x, ytop, z0), (x, ytop, z1 + 1)))
    for z in range(z0, z1 + 2):
        if edge(GW.fz, z):
            guides.append(((x0, ytop, z), (x1 + 1, ytop, z)))
    px0, px1, pz0, pz1 = GW.DESIGN_PLOT
    red = (200, 40, 40)
    for a, b in (((px0, pz0), (px1 + 1, pz0)), ((px1 + 1, pz0), (px1 + 1, pz1 + 1)),
                 ((px1 + 1, pz1 + 1), (px0, pz1 + 1)), ((px0, pz1 + 1), (px0, pz0))):
        guides.append(((a[0], ytop, a[1]), (b[0], ytop, b[1]), red))

    def rfmt(f):
        def fmt(v):
            w = f(v)
            if w % GW.CHUNK == 0:
                return str(w)
            if w % GW.CHUNK == GW.CHUNK // 2:
                return f'ch {w // GW.CHUNK}'
            return ''
        return fmt
    boxes = {k: (n, b, wb) for k, n, b, wb in GW.site_boxes()}
    labs = []

    def lab(key, text, at, side=None):
        side = side or ('right' if at[0] < (V.GRID[0] + V.GRID[1]) / 2 else 'left')   # low x on the right
        labs.append(L(text, (at[0], ytop, at[1]), side))

    def abbr(name):
        name = name.split(' (')[0]
        for a, b in (('North-west', 'NW'), ('North-east', 'NE'), ('South-west', 'SW'),
                     ('South-east', 'SE'), ('North', 'N'), ('South', 'S'), ('West', 'W'),
                     ('East', 'E'), (' corner tower', ' tower')):
            name = name.replace(a, b)
        return name

    def wtxt(key):
        wb = boxes[key][2]
        return f'X {wb[0]}..{wb[1]}, Z {wb[2]}..{wb[3]}'
    gp = boxes['gate_plot'][1]
    lab('gate_plot', f'GATE CHUNK {GW.GATE_CHUNK[0]}, {GW.GATE_CHUNK[1]}: {wtxt("gate_plot")}', ((gp[0] + gp[1]) / 2 + 3, (gp[2] + gp[3]) / 2 + 2), 'left')
    gb = boxes['gate'][1]
    lab('gate', f'Gatehouse {wtxt("gate")}', (gb[1] + 0.5, gb[2] + 1.5), 'left')
    pb = boxes['passage'][1]
    lab('passage', f'Passage centre line {X_((pb[0] + pb[1]) // 2)}',
        ((pb[0] + pb[1]) / 2 + 0.5, pb[2] - 2), 'left')
    wd = boxes['ward'][1]
    lab('ward', f'Ward (plot grid) {wtxt("ward")}', (wd[0] + 6, wd[2] + 0.2), 'right')
    rg = boxes['ring'][1]
    lab('ring', f'Curtain outer face {wtxt("ring")}', (rg[0] + 0.2, (rg[2] + rg[3]) / 2 + 8),
        'right')
    for key in ('corner_fl', 'corner_bl'):
        b = boxes[key][1]
        lab(key, f'{abbr(boxes[key][0])} {wtxt(key)}', ((b[0] + b[1]) / 2 + 0.5,
                                                                  (b[2] + b[3]) / 2 + 0.5), 'right')
    for key in ('corner_fr', 'corner_br'):
        b = boxes[key][1]
        lab(key, f'{abbr(boxes[key][0])} {wtxt(key)}', ((b[0] + b[1]) / 2 + 0.5,
                                                                  (b[2] + b[3]) / 2 + 0.5), 'left')
    for key in ('seam_left', 'seam_right', 'seam_back'):
        b = boxes[key][1]
        lab(key, f'{abbr(boxes[key][0])} {wtxt(key)}', ((b[0] + b[1]) / 2 + 0.5, (b[2] + b[3]) / 2 + 0.5),
            'right' if key == 'seam_left' else 'left')
    title = (f'v10 ward on the site: world X / Z, chunk boundaries dashed blue, gate chunk '
             f'({GW.GATE_CHUNK[0]}, {GW.GATE_CHUNK[1]}) dashed red')
    note = (f'Top view, {FIELD} (outside the gate) at the bottom. Rulers: world {GW.AX_X} / '
            f'{GW.AX_Z} at each chunk edge ("ch" = chunk number in the middle of each chunk).\n'
            'Drawn as in game (Minecraft axes, as the 3D viewer shows it); the coordinates and the compass name every side.')
    render(world, ortho('top'), f'{PREFIX}_site.png', labels=labs, ruler=True, grid=False,
           scale=SITE_SCALE, guides=guides, ruler_hfmt=rfmt(GW.fx), ruler_vfmt=rfmt(GW.fz),
           ruler_hmap=GW.fx, ruler_vmap=GW.fz, ruler_major=GW.CHUNK, ruler_size=SITE_RULER_PX,
           ruler_htitle=f'{GW.AX_X} (world)', ruler_vtitle=f'{GW.AX_Z} (world)',
           style=Style(label_size=SITE_LABEL, label_gap=14), title=title, note=note)


def world_data(ext):
    """World coordinates of the ward pieces, chunks touched, staking list."""
    boxes = []
    touched = set()
    for k, n, b, wb in GW.site_boxes():
        ch = GW.chunks(wb)
        boxes.append(dict(key=k, name=n, design=b, world=wb, chunks=ch))
    ext_w = {}
    for k, e in ext.items():
        wb = GW.wbox((e[0], e[1], e[4], e[5]))
        ext_w[k] = dict(world=wb, y=(YW(e[2]), YW(e[3])), chunks=GW.chunks(wb))
        ch = GW.chunks(wb)
        for cx in range(ch[0], ch[1] + 1):
            for cz in range(ch[2], ch[3] + 1):
                # only chunks a wall block actually stands in (the ring is hollow)
                touched.add((cx, cz))
    return dict(summary=GW.summary(), gate_chunk=GW.GATE_CHUNK, facing=GW.GATE_FACING,
                walk_y=GW.WALK_Y, dy=GW.DY, dx=GW.DX, dz=GW.DZ, ax_x=GW.AX_X, ax_z=GW.AX_Z,
                field=FIELD, ward=WARD, boxes=boxes, extents=ext_w,
                compass={d: GW.compass(d) for d in ('-x', '+x', '-z', '+z')},
                view_front_left=VIEW_FRONT_LEFT, view_back_right=VIEW_BACK_RIGHT)


def wall_chunks(vw, own):
    """Chunks that hold at least one block of the curtain, towers or gatehouse."""
    out = {}
    for q, k in own.of.items():
        if q not in vw.blocks or not (k in ('curtain', 'gate') or k.startswith(('seam_', 'corner_'))):
            continue
        X, Z = GW.xz(q[0], q[2])
        out.setdefault((X // GW.CHUNK, Z // GW.CHUNK), set()).add(k)
    return out


def main():
    global INFO
    os.makedirs(OUT, exist_ok=True)
    w, gate, cur, info, ground0 = build()
    INFO = info
    p = K.PALETTES[COLOURWAY]
    full = sub(w, lambda q: q in gate or q in cur)
    ter = terrain(w, ground0, set(full.blocks))

    def with_ter(world):
        out = World()
        out.blocks = dict(ter.blocks)
        out.blocks.update(world.blocks)
        return out

    # ---------------- check: the structure is block-for-block vision.py's
    vc, vpos, vw, pads_under, own, ext = vision_check()
    above = {q for q in gate if q[1] >= G}
    v_above = {q for q in vpos if q[1] >= G}
    same = above == v_above and all(w.get(*q).name == vw.get(*q).name for q in above)

    # ---------------- bill of materials
    per = bom(w, gate)
    total = Counter()
    for c in per.values():
        total.update(c)
    found = sum(per[1].values())
    struct = sum(total.values()) - found
    v_found = sum(1 for q in vpos if q[1] < G)
    hw, hgate, _, _, hground = build(flat=False)            # the v10 design hill, for the check
    hill_found = sum(bom(hw, hgate)[1].values())
    wc = wall_chunks(vw, own)
    data = dict(
        g=G, cell=(CX0, CZ0), colourway=COLOURWAY, body=(X0, X1, BZ0, BZ1), towers=TOWERS,
        tz0=TZ0, T=T, TT=TT, passage=(AX0, AX1), walk=WALK, walk_z=WALK_Z, footprint=FOOT,
        stages=[dict(n=s, name=nm, blocks=dict(per[s].most_common()),
                     total=sum(per[s].values())) for s, nm in STAGES],
        total=dict(total.most_common()), grand_total=sum(total.values()),
        structure_above_g=struct, foundation=found, flat_ground=FLAT_GROUND,
        hill_foundation=hill_found,
        vision=dict(total=sum(vc.values()), blocks=dict(vc.most_common()),
                    foundation=v_found, structure_above_g=sum(vc.values()) - v_found,
                    structure_identical=same, pads_under=len(pads_under)),
        published_total=PUBLISHED_TOTAL,
        level_ground_total=struct + (FOOT[1] - FOOT[0] + 1) * (FOOT[3] - FOOT[2] + 1),
        hill_terrain=dict(min=min(hground[(x, z)] for x in range(FOOT[0], FOOT[1] + 1)
                                  for z in range(FOOT[2], FOOT[3] + 1)),
                          max=max(hground[(x, z)] for x in range(FOOT[0], FOOT[1] + 1)
                                  for z in range(FOOT[2], FOOT[3] + 1))),
        world=world_data(ext),
        wall_chunks=sorted([list(k) + [sorted(v)] for k, v in wc.items()]),
    )
    with open(f'{PREFIX}_bom.json', 'w') as f:
        json.dump(data, f, indent=1)
    names = [n for n, _ in total.most_common()]
    rows = ['| Block | ' + ' | '.join(f'Stage {s}' for s, _ in STAGES) + ' | Total | Stacks |',
            '|---|' + '---:|' * (len(STAGES) + 2)]
    for n in names:
        rows.append(f'| {n} | ' + ' | '.join(str(per[s][n] or '-') for s, _ in STAGES) +
                    f' | {total[n]} | {stacks(total[n])} |')
    rows.append('| **Total** | ' + ' | '.join(str(sum(per[s].values())) for s, _ in STAGES) +
                f' | **{sum(total.values())}** | |')
    with open(f'{PREFIX}_bom.md', 'w') as f:
        f.write('# Gatehouse: bill of materials per build stage (level ground at Y '
                f'{YW(G - 1)})\n\n' + '\n'.join(rows) + '\n\n' +
                f'vision.py v10 count: {sum(vc.values())} (published {PUBLISHED_TOTAL}); '
                f'structure above the floor identical: {same}\n')
    print(f'{GW.summary()}')
    print(f'BOM: guide build {sum(total.values())} (structure {struct} + foundation {found}); '
          f'vision.py v10 {sum(vc.values())} (structure {sum(vc.values()) - v_found} + '
          f'foundation {v_found}); hill foundation {hill_found}; published {PUBLISHED_TOTAL}; '
          f'structure identical: {same}')

    # ---------------- site plan
    site_plan(vw)

    # ---------------- finished views
    render(with_ter(full), iso('front-left', yaw=30), f'{PREFIX}_iso.png', labels=labels_finished(p),
           scale=ISO_SCALE,
           title=f'Gatehouse (light colourway): {FIELD} (field) side, seen from the {VIEW_FRONT_LEFT}')
    wl = [L(f'Walk door 2 x 3 ({X_(X1)}, {Z_(*WALK_Z)})', (X1 + 0.5, WALK + 1.5, WALK_Z[0] + 1),
            'right'),
          L(f'Back arch ({Z_(BZ1)})', (XC, G + 4.5, BZ1 + 1), 'left'),
          L('Banner over the gate', (XC, G + 9.5, BZ1 + 1), 'right'),
          L(f'Windows {X_(AX0 - 1)} / {fx_(AX1 + 1)}, {Y_(G + 7, G + 8)}',
            (AX0 - 0.5, G + 7.5, BZ1 + 1), 'left'),
          L('Inner railing (curtain row 3)', (X1 + 3.5, WALK + 0.5, RZ0 + 3.5), 'right')]
    render(with_ter(full), iso('back-right', yaw=40), f'{PREFIX}_iso_ward.png', labels=wl,
           scale=ISO_SCALE, title=f'Gatehouse, {WARD} (ward) side, seen from the {VIEW_BACK_RIGHT}')

    # ---------------- stages
    stage_labels = {
        1: [L(f'Cobblestone, all {FOOT_N} columns of the {K.GATE_W} x {FOOT_D} footprint, top at Y {YW(G - 1)}',
              (XC, G, BZ0 + 2), 'left'),
            L(f'Footprint corners {XZ(X0, TZ0)} .. {XZ(X1, BZ1)}', (X0 + 0.5, G - 0.5, TZ0),
              'right'),
            L('Curtain stubs (context only, not in this bill)', (X0 - 3, WALK, RZ0), 'right')],
        2: [L(f'Cobblestone base course, Y {YW(G)}', (X0 + 0.5, G + 0.5, BZ0 + 3), 'right'),
            L('Arch: diorite jambs and head, chiseled keystone pair', (AX0 - 0.5, G + 4.5, BZ0), 'right'),
            L(f'Springers (deepslate brick stairs) + {K.ARCH_W - 2} iron bars, Y {YW(G + 3)}',
              (AX1 + 0.5, G + 3.5, BZ0), 'left'),
            L(f'Arrow slits: towers, Y {YW(G + 1)}..{YW(G + 2)}', (X1 - 1 + 0.5, G + 1.5, TZ0),
              'left'),
            L(f'Passage {X_(AX0, AX1)} left open, 4 high', (XC, G, BZ0 + 3), 'left')],
        3: [L(f'Slab: 2 solid rows {Y_(G + 4, G + 5)} over the whole body',
              (XM + 3.5, G + 6, BZ0 + 3), 'left'),
            L('Tower walls keep rising (hollow 1 x 1 shaft)', (X0 + 1.5, G + 6, TZ0), 'right')],
        4: [L(f'Walk door 2 wide x 3 high, {Z_(*WALK_Z)} (both side walls)',
              (X0, WALK + 1.5, WALK_Z[0] + 1), 'right'),
            L(f'Glass panes {X_(AX0 - 1)} / {fx_(AX1 + 1)}, {Y_(G + 7, G + 8)}, both faces',
              (AX1 + 1.5, G + 7.5, BZ0), 'left'),
            L(f'Second tower slits, {Y_(G + 7, G + 8)}', (X1 - 0.5, G + 7.5, TZ0), 'left')],
        5: [L(f'Roof deck slab {Y_(G + 10, G + 11)}', (XM + 4.5, T + 1, BZ0 + 4), 'left'),
            L(f'Machicolation corbels: diorite stairs upside down, Y {YW(T)}',
              (XC, T + 0.5, BZ0 - 1), 'left'),
            L(f'Parapet Y {YW(T + 1)}, merlons Y {YW(T + 2)}', (X0 - 0.5, T + 2.5, BZ0 + 3), 'right'),
            L(f'Deck walk: 1-wide strip {Z_(BZ0)}, {X_(TOWERS[0][1] + 1, TOWERS[1][0] - 1)}',
              (XC, T + 1, BZ0 + 0.5), 'right')],
        6: [L(f'Tower walls up to Y {YW(TT - 1)}, solid deck row Y {YW(TT)}',
              (X0 + 1.5, TT - 2, TZ0), 'right'),
            L(f'Tower corbels Y {YW(TT)}, parapet Y {YW(TT + 1)}, merlons Y {YW(TT + 2)}',
              (X1 - 0.5, TT + 2.5, TZ0 - 1), 'left')],
        7: [L(f'Hipped slate roof from Y {YW(T + 1)}', (XM + 3.5, T + 2.5, BZ0 + 3), 'left'),
            L(f'Raised portcullis: {K.ARCH_W} iron bars, {Z_(BZ0 + 1)}, Y {YW(G + 3)}',
              (XC, G + 3.5, BZ0 + 1), 'left'),
            L(f'Red banners ({len(MID)}) over the gate, Y {YW(G + 9)}', (XC, G + 9.5, BZ0 - 1), 'right'),
            L('Torches either side of both arches', (AX0 - 1 + 0.5, G + 2.5, BZ0 - 1), 'right')],
    }
    for s, nm in STAGES:
        keep = {q for q in gate if stage_of(*q, w.get(*q).name) <= s} | cur
        sw = sub(w, lambda q: q in keep)
        render(with_ter(sw), iso('front-left', yaw=30), f'{PREFIX}_stage{s}.png', scale=ISO_SCALE,
               labels=stage_labels[s], title=f'Stage {s}: {nm}  (seen from the {VIEW_FRONT_LEFT})')

    # ---------------- plans (one layer each, block grid)
    for y, title, labs in plan_specs():
        lw = sub(w, lambda q, y=y: q[1] == y and (q in gate or q in cur))
        render(lw, ortho('top'), f'{PREFIX}_plan_y{y:02d}.png', labels=right(labs), ruler=True,
               scale=PLAN_SCALE, grid=True, ruler_size=RULER_PX, **GW.ruler_kwargs('top'),
               title=f'Layer Y {YW(y)}: {title}',
               note=f'One layer only; curtain stubs either side are context. Rulers: world '
                    f'{GW.AX_X} / {GW.AX_Z}. {FIELD.capitalize()} (field side) at the bottom; '
                    f'drawn as in game; the numbers and the compass name every side.')

    # ---------------- elevation and sections
    fl = [L(f'Body walls {Y_(G, T)}', (X0 + 3.5, G + 8.5, BZ0), 'right'),
          L(f'Tower walls to Y {YW(TT)}, merlons Y {YW(TT + 2)}', (X0, TT + 2.5, TZ0), 'right'),
          L(f'Passage {K.ARCH_W} x {K.ARCH_H} ({X_(AX0, AX1)})', (XC, G + 2, BZ0), 'left'),
          L(f'Curtain walk Y {YW(WALK)}', (X1 + 3.5, WALK + 1, RZ0), 'left'),
          L(f'Ground = foundation top Y {YW(G - 1)} (foundation hidden behind it)',
            (X0 + 3.5, G - 0.5, TZ0), 'right')]
    render(with_ter(full).clipped(z=(None, BZ1)), ortho('front'), f'{PREFIX}_front.png',
           labels=right(fl), ruler=True, grid=True, scale=56, ruler_size=RULER_PX,
           **GW.ruler_kwargs('front'),
           title=f'Front elevation: {FIELD} (field) face, seen from outside the gate')
    sx = sub(with_ter(full), lambda q: q[0] == XM and q[2] <= BZ1 + 2)
    sxl = [L(f'Passage floor = foundation top Y {YW(G - 1)}', (XM, G - 0.5, BZ0 + 3), 'right'),
           L(f'Raised portcullis, {Z_(BZ0 + 1)}', (XM, G + 3.5, BZ0 + 1.5), 'right'),
           L(f'Slab {Y_(G + 4, G + 5)}', (XM, G + 5, BZ0 + 4.5), 'left'),
           L(f'Upper floor {Y_(WALK, WALK + 3)} (4 clear)', (XM, WALK + 1.5, BZ0 + 3.5), 'left'),
           L(f'Roof deck slab {Y_(G + 10, G + 11)}', (XM, G + 10.5, BZ0 + 1.5), 'left'),
           L('Hipped roof', (XM, T + 2.5, BZ0 + 3.5), 'left'),
           L(f'Deck walk {Z_(BZ0)} behind the parapet', (XM, T + 1.2, BZ0 + 0.5), 'right'),
           L(f'Machicolation corbel + parapet, {FIELD} face', (XM, T + 0.5, BZ0 - 0.5), 'right'),
           L('Banner over the gate', (XM, G + 9.5, BZ1 + 1.5), 'left')]
    render(sx, ortho('right'), f'{PREFIX}_section_x.png', labels=right(sxl), ruler=True, grid=True,
           scale=58, ruler_size=RULER_PX, **GW.ruler_kwargs('right'),
           title=f'Section: one slice at {X_(XM)} (passage, west of the centre line); {FIELD} (field side) left',
           note=f'Only the blocks in the slice are drawn (the towers stand outside it, at '
                f'{X_(*TOWERS[0])} / {fx_(TOWERS[1][0])}..{fx_(TOWERS[1][1])}).')
    sz = sub(full, lambda q: q[2] == WALK_Z[0])
    szl = [L(f'Upper floor: one room {K.GATE_W - 2} x {K.GATE_D - 2} ({X_(X0 + 1, X1 - 1)}), {Y_(WALK, WALK + 3)}',
             (X1 - 2.5, WALK + 2.5, WALK_Z[0]), 'left'),
           L(f'Walk doors 2 x 3 in both side walls ({X_(X0)} and {fx_(X1)}, '
             f'{Y_(WALK, WALK + 2)})', (X1 + 0.5, WALK + 1, WALK_Z[0]), 'left'),
           L('No stair, ladder or hatch between the floors in the kit',
             (X1 - 2.5, G + 4.5, WALK_Z[0]), 'left'),
           L(f'Ground floor one open space; the passage ({X_(AX0, AX1)}) runs through it',
             (X1 - 2.5, G + 1.5, WALK_Z[0]), 'left')]
    render(sz, ortho('front'), f'{PREFIX}_section_z.png', labels=right(szl), ruler=True, grid=True,
           scale=56, ruler_size=RULER_PX, **GW.ruler_kwargs('front'),
           title=f'Section: one slice at {Z_(WALK_Z[0])} (through the wall-walk doors), '
                 f'looking {WARD} into the ward',
           note=f'Only the blocks in the slice are drawn. Either side: the curtain stubs, cut '
                f'(solid to Y {YW(WALK - 1)}, walk on top at Y {YW(WALK)}).')


def fx_(x):
    """Bare world number of design column x (for 'X 2677 / 2681' lists)."""
    return GW.fx(x)


def plan_specs():
    """(y, title, labels) for each one-layer plan. Few labels per plan (all on
    the right, clear of the rulers); the guide's steps carry the rest."""
    mx = XC
    T1, T2 = TOWERS

    def P(text, x, z):
        return (text, x, z)

    specs = [
        (G - 1, f'top of the foundation: solid {K.GATE_W} x {FOOT_D} cobblestone pad', [
            P(f'Cobblestone pad {K.GATE_W} x {FOOT_D} = {FOOT_N} ({X_(X0, X1)}, {Z_(TZ0, BZ1)})', X1 - 0.5, BZ0 + 3.5)]),
        (G, 'base course: cobblestone ring, passage open', [
            P(f'Passage {X_(AX0, AX1)}, open front to back', mx, BZ1 + 0.5),
            P(f'Ground floor: one open space {X_(X0 + 1, X1 - 1)}, {Z_(BZ0 + 1, BZ1 - 1)}',
              X1 - 1.5, BZ0 + 2.5),
            P(f'Tower shaft {XZ(X1 - 1, TZ0 + 1)}: hollow, no way in', X1 - 0.5, TZ0 + 1.5)]),
        (G + 1, f'ground storey wall course (same for Y {YW(G + 2)}), arch jambs, slits', [
            P(f'Arch jamb, polished diorite ({X_(AX0 - 1)} and {fx_(AX1 + 1)}, both faces)',
              AX1 + 1.5, BZ1 + 0.5),
            P(f'Slit: {CP("+x")} face {XZ(X1, TZ0 + 1)}', X1 + 0.5, TZ0 + 1.5),
            P(f'Slit: {FIELD} face {XZ(X1 - 1, TZ0)}', X1 - 0.5, TZ0 + 0.5)]),
        (G + 3, 'top course of the ground storey: springers, portcullis', [
            P(f'Iron bars {X_(AX0 + 1, AX1 - 1)} between the springers, both faces', mx, BZ1 + 0.5),
            P(f'Springers, upside down: {X_(AX0)} back {CP("-x")}, {X_(AX1)} back {CP("+x")}',
              AX1 + 0.5, BZ1 + 0.5),
            P(f'Raised portcullis: iron bars {X_(AX0, AX1)}, {Z_(BZ0 + 1)}', AX1 + 0.5,
              BZ0 + 1.5)]),
        (G + 4, 'first slab, lower row: solid body, arch head on both faces', [
            P(f'Solid {K.GATE_W} x {K.GATE_D} body (slab rows {Y_(G + 4, G + 5)})', X1 - 1.5, BZ0 + 3.5),
            P(f'Arch head: diorite {X_(AX0 - 1, AX1 + 1)}, chiseled keystones {X_(MID[0], MID[-1])}', mx,
              BZ0 + 0.5)]),
        (WALK, 'upper floor, first row: wall-walk doors in both side walls', [
            P(f'Upper room, inside {K.GATE_W - 2} x {K.GATE_D - 2} ({X_(X0 + 1, X1 - 1)}, {Z_(BZ0 + 1, BZ1 - 1)})',
              mx, BZ0 + 3.5),
            P(f'Walk doors: {X_(X0)} and {fx_(X1)}, {Z_(*WALK_Z)}, 3 high', X1 + 0.5,
              WALK_Z[0] + 1)]),
        (G + 7, f'upper floor window rows (same for Y {YW(G + 8)})', [
            P(f'Glass panes {X_(AX0 - 1)} and {fx_(AX1 + 1)}, {WARD} wall {Z_(BZ1)}', AX1 + 1.5,
              BZ1 + 0.5),
            P(f'Glass panes {X_(AX0 - 1)} and {fx_(AX1 + 1)}, {FIELD} wall {Z_(BZ0)}', AX1 + 1.5,
              BZ0 + 0.5),
            P(f'Tower slits again ({XZ(X1, TZ0 + 1)} / {XZ(X1 - 1, TZ0)})', X1 + 0.5,
              TZ0 + 1.5)]),
        (T, 'top wall row: deck slab + machicolation corbels', [
            P(f'Corbels: diorite stairs upside down, 1 out ({X_(X0 - 1, X1 + 1)}, '
              f'{Z_(BZ0 - 1, BZ1 + 1)})', X1 + 1.5, BZ0 + 3.5),
            P(f'Hidden extra corbel inside each tower shaft ({XZ(X1 - 1, TZ0 + 1)})',
              X1 - 0.5, TZ0 + 1.5)]),
        (T + 1, 'roof deck: parapet, first roof ring, deck walk', [
            P(f'Parapet ring on the corbels ({X_(X0 - 1, X1 + 1)}, {Z_(BZ0 - 1, BZ1 + 1)})',
              X1 + 1.5, BZ1 + 1.5),
            P(f'Roof ring 1: slate stairs {X_(X0, X1)}, {Z_(BZ0 + 1, BZ1)}', X1 - 0.5,
              BZ0 + 3.5),
            P(f'Deck walk: {Z_(BZ0)}, {X_(T1[1] + 1, T2[0] - 1)} ({T2[0] - T1[1] - 1} x 1)', mx, BZ0 + 0.5)]),
        (T + 2, 'merlons and roof ring 2 (slate cap one row up)', [
            P('Merlons on alternate blocks, corners solid', X1 + 1.5, BZ1 + 1.5),
            P(f'Roof ring 2: {X_(X0 + 1, X1 - 1)}, {Z_(BZ0 + 2, BZ1 - 1)}', X1 - 1.5,
              BZ0 + 3.5)]),
        (TT, 'tower top wall row: solid deck + corbel ring', [
            P(f'Solid 3 x 3 deck ({X_(T2[0], X1)}, {Z_(TZ0, BZ0)})', X1 - 0.5, TZ0 + 1.5),
            P(f'Corbels: diorite stairs, ring 5 x 5 ({X_(T2[0] - 1, X1 + 1)})',
              X1 + 1.5, TZ0 + 0.5)]),
        (TT + 1, f'tower deck: parapet (merlons on top at Y {YW(TT + 2)})', [
            P('Parapet ring 5 x 5 on the corbels', X1 + 1.5, TZ0 + 2.5),
            P('Standing area 3 x 3 (no hatch or stair up to it)', X1 - 0.5, TZ0 + 1.5)]),
    ]
    return [(y, title, [L(t, (x, y + 1, z), 'left') for t, x, z in lst])
            for y, title, lst in specs]


if __name__ == '__main__':
    main()
