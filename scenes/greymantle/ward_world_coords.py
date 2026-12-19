#!/usr/bin/env python3
"""Ward 1 in WORLD coordinates: every building, wall, tower, gate, lane and path, built
or planned, plus the lanes against a 5-block world grid. Writes WARD1_WORLD_COORDS.md.

    python scenes/greymantle/ward_world_coords.py            # rewrite the Markdown file
    python scenes/greymantle/ward_world_coords.py --stdout   # print it instead

The geometry is ward_map.py's (imported, not copied): the ward file wards/v10_ward.json
and its design -> world transform (Geo.xz), the tower and gatehouse footprints from the
building forms (castlekit), and the lanes from castlekit's Ward.border_cells() (the
cells vision.plot_pads / paint_lanes turn into gravel lanes). ward_world_grid.py draws
the same data as a map.

Every number below that is not computed from the ward file names its source.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, REPO]
import ward_map as WM  # noqa: E402

OUT_MD = os.path.join(HERE, 'WARD1_WORLD_COORDS.md')

# ---------------------------------------------------------------- grid rules
POST_GRID = 5        # USER (Derek): paths and posts on world coordinates divisible by 5
LIGHT_GRID = 10      # USER (Derek): lights on posts whose coordinate ends in 0
CHUNK = WM.CHUNK     # 16 (Minecraft)
CURTAIN_T = 4        # ward_map.py ASSUMPTION: the curtain is 4 thick, centred on the plot seam

# ---------------------------------------------------------------- Derek's anchors
# USER: two blocks Derek gave from the world (Dec 2026); checked against the transform below.
ANCHORS = [
    ((2694, 93, -218), 'stonemason', 'inside the stonemason plot (3, 0), chunk 168,-14: one chunk '
     'east of the gate chunk 167,-14 in the same Z chunk, which only the north facing gives'),
    ((2671, 93, -209), 'stable', 'the stable\'s south-east corner block (max X, max Z), '
     'next to the gate court: the stable covers plots (0, 0) + (1, 0)'),
]

# ---------------------------------------------------------------- what is built
# Status per item id: 'built', 'to confirm' or 'planned'. Only the two USER notes below
# say a building stands in the world; everything else is an ASSUMPTION for Derek to confirm.
BUILT = {
    'stable': 'USER (Dec 2026): "stable built in-game" (v10_ward.json; commit "Derek built the '
              'stable in-game where the armory and fountain were")',
    'stonemason': 'USER (Dec 2026, PR 110): "Derek built the stonemason in-game on the '
                  'front-east corner plot (3, 0)"',
}
TO_CONFIRM = {
    # The repo's "as built" / "as first built" (curtain.json, mini-gate) means as the kit
    # builds it, not in the world; no USER note says these stand in-game.
    'wall_front': 'no in-game record; "as first built" in curtain.json means the kit\'s plain wall',
    'wall_back': 'no in-game record; "as first built" in curtain.json means the kit\'s plain wall',
    'wall_left': 'no in-game record; "as first built" in curtain.json means the kit\'s plain wall',
    'wall_right': 'no in-game record; the mini gate keeps this wall "as built" (the kit\'s)',
    'seam_right': 'no in-game record; the mini gate converts it "as built" (the kit\'s)',
    'gatehouse': 'no in-game record; Derek calls chunk 167,-14 "the castle entrance / gate"',
}

NAMES = {
    'stable': 'Stable (3 stalls + paddock)', 'court': 'Gate court + fountain basin',
    'stonemason': 'Stonemason (workshop + golem vault)', 'animal_farm': 'Animal pens',
    'enchant': 'Enchanting tower', 'open_cr1': 'Free plot (open_cr1)',
    'lava_house': 'Lava house (smelting hall)', 'kitchen': 'Kitchen house',
    'tall': 'Tall tower house', 'farmhouse': 'Farmhouse cottage (white pale oak)',
    'food_farm': 'Food farm', 'gatehouse': 'Gatehouse',
    'seam_left': 'West seam tower', 'seam_right': 'East seam tower',
    'seam_back': 'South seam tower', 'corner_fl': 'NW corner tower',
    'corner_fr': 'NE corner tower', 'corner_br': 'SE corner tower', 'corner_bl': 'SW corner tower',
    'wall_front': 'North curtain (front, gate side)', 'wall_back': 'South curtain (back)',
    'wall_left': 'West curtain', 'wall_right': 'East curtain',
}

# ---------------------------------------------------------------- outside ward 1 (planned)
# mini-gate/README.md and mini_gate_kit.py (Dec 2026 proposal, form not chosen):
WARD2_PLOTS = (2, 4)            # mini_gate_kit.WARD2_PLOTS (ESTIMATE there): 2 x 4 plots east of ward 1
MINI_GATES = [                  # FILE (mini-gate/README.md "Where it goes"): passage boxes
    ('mini_gate_a', 'Mini gate A (seam-tower conversion)', (2702, 2707, -193, -192),
     'passage 2 wide x 4 high through the east seam tower; paste corner 2701,92,-195'),
    ('mini_gate_b', 'Mini gate B / B2 (gate tower / wall gate)', (2702, 2705, -210, -207),
     'drawn on east seam 1 (stonemason / lava house); seam 3 works the same; '
     'paste corners 2700,92,-214 (B), 2701,92,-212 (B2)'),
]
NO_SITE = [                     # FILE (docs/inventory.md): designed, no world site
    ('Stone arch bridge', 'scenes/greymantle/bridges/stone-arch/', 'concept module; no site chosen'),
    ('Timber covered bridge', 'scenes/greymantle/bridges/timber/', 'concept module; no site chosen'),
    ('Ward stone bridge', 'scenes/greymantle/bridges/ward-stone/',
     'concept module; no site chosen (an open PR removes it in favour of the stone arch bridge)'),
    ('Armory (and smithy)', 'armory_export.py', 'not placed in ward 1 since the stonemason took plot (3, 0); '
     'could take the free plot (2, 1) = X 2672..2687, Z -208..-193'),
]


# ================================================================= loading
def load():
    d = WM.load([WM.BASE], WM.DEFAULT_BRANCHES)
    geo = WM.Geo(d, WM.BASE)
    from castlekit.ward import Ward
    return d, geo, Ward(os.path.splitext(os.path.basename(WM.BASE))[0])


def rng(a, b):
    return str(a) if a == b else f'{a}..{b}'


def status_of(iid):
    if iid in BUILT:
        return 'built', BUILT[iid]
    if iid in TO_CONFIRM:
        return 'to confirm', TO_CONFIRM[iid]
    return 'planned', 'placed in the ward file; not recorded as built (ASSUMPTION)'


# ================================================================= items
def items(d, geo, ward):
    """[dict] every building, free plot, tower, gatehouse and curtain wall of ward 1."""
    out = []
    walk = geo.w['walk_y']
    for iid, kind, wb, b in WM.address_rows(d, geo):
        y, star = WM.pad_y(geo, b)
        st, src = status_of(iid)
        notes = []
        if b and 'plots' in b:
            notes.append('plots ' + ' + '.join('(%d, %d)' % tuple(q) for q in b['plots']))
            notes.append('spec ' + b['spec'] + (f' ({b["variant"]})' if b.get('variant') else ''))
        if star:
            notes.append(f'lowest block Y {y} (dug below the pad)')
        if kind == 'curtain wall':
            notes.append(f'{CURTAIN_T} thick on the plot seam (ward_map ASSUMPTION); walk at g + 6')
        out.append(dict(id=iid, name=NAMES.get(iid, iid), kind=kind, status=st, source=src, box=wb,
                        y=f'pad {walk - 1} / walk {walk}' + (f' / lowest {y}' if star else ''),
                        paste=f'{wb[0]},{y},{wb[2]}', notes='; '.join(notes)))
    return out


def gate_route(d, geo, ward):
    """(passage box, court route box) in world coordinates: the gate passage through the
    gatehouse and the main route painted through the gate court (castlekit court form)."""
    court = next(b for b in d['buildings'] if b.get('spec') == 'gate_court')
    x0, width, za, zb = ward.building(court['id']).m['route']     # plot-local (CODE)
    px0, _, pz0, _ = geo.plot_box(*court['plots'][0])
    route = geo.wbox((px0 + x0, px0 + x0 + width - 1, pz0 + za, pz0 + zb))
    gh = geo.wbox(geo.boxes['gatehouse'])
    passage = (route[0], route[1], gh[2], gh[3])
    return passage, route


# ================================================================= lanes
def lane_cells(geo, ward):
    """World (X, Z) of every lane cell: castlekit Ward.border_cells() (the cells
    paint_lanes gravels) less the curtain band and the tower / gatehouse footprints."""
    rb, t = geo.ring, CURTAIN_T
    blocked = [(rb[0], rb[1], rb[2], rb[2] + t - 1), (rb[0], rb[1], rb[3] - t + 1, rb[3]),
               (rb[0], rb[0] + t - 1, rb[2], rb[3]), (rb[1] - t + 1, rb[1], rb[2], rb[3])]
    blocked += list(geo.boxes.values())
    out = set()
    for x, z in ward.border_cells():
        if not any(a <= x <= b and c <= z <= e for a, b, c, e in blocked):
            out.add(geo.xz(x, z))
    return out


def runs(vals):
    vals = sorted(vals)
    out, s = [], None
    for v in vals:
        if s is None:
            s = p = v
        elif v == p + 1:
            p = v
        else:
            out.append((s, p))
            s = p = v
    if s is not None:
        out.append((s, p))
    return out


def lanes(geo, ward):
    """[dict] lane segments: one per seam band (4 wide), split where a multi-plot module
    has no lane. dir 'N-S' runs along Z (fixed X band), 'E-W' along X (fixed Z band)."""
    cells = lane_cells(geo, ward)
    n, P = geo.border, geo.plot
    ox, oz = geo.origin
    segs = []
    for i in range(1, geo.n[0]):                       # N-S lanes on the column seams
        xb = geo.wbox((ox + P * i - n, ox + P * i + n - 1, oz, oz))[:2]
        allz = {Z for (X, Z) in cells}
        zs = [Z for Z in allz if all((X, Z) in cells for X in range(xb[0], xb[1] + 1))]
        for a, b in runs(zs):
            segs.append(dict(dir='N-S', box=(xb[0], xb[1], a, b), seam_world=xb[0] + n))
    for j in range(1, geo.n[1]):                       # E-W lanes on the row seams
        zb = geo.wbox((ox, ox, oz + P * j - n, oz + P * j + n - 1))[2:]
        allx = {X for (X, Z) in cells}
        xs = [X for X in allx if all((X, Z) in cells for Z in range(zb[0], zb[1] + 1))]
        for a, b in runs(xs):
            segs.append(dict(dir='E-W', box=(a, b, zb[0], zb[1]), seam_world=zb[0] + n))
    covered = {(X, Z) for s in segs for X in range(s['box'][0], s['box'][1] + 1)
               for Z in range(s['box'][2], s['box'][3] + 1)}
    leftover = cells - covered
    assert not leftover, f'lane cells not in any segment: {sorted(leftover)[:8]}'
    assert covered == cells
    segs.sort(key=lambda s: (s['dir'] != 'N-S', s['box'][0] if s['dir'] == 'N-S' else s['box'][2]))
    for k, s in enumerate(segs):
        X0, X1, Z0, Z1 = s['box']
        if s['dir'] == 'N-S':
            s['id'] = f'lane_x{X0}'
            s['name'] = f'N-S lane on chunk line X {s["seam_world"]}'
            s['cross'], s['along'] = (X0, X1), (Z0, Z1)
        else:
            s['id'] = f'lane_z{Z1}'
            s['name'] = f'E-W lane on chunk line Z {s["seam_world"]}'
            s['cross'], s['along'] = (Z0, Z1), (X0, X1)
    return segs


def lane_between(geo, d, s):
    """Which plots a lane runs between, from the ward file."""
    pm = WM.plot_of(d)
    X0, X1, Z0, Z1 = s['box']
    names = []
    for (i, j), b in sorted(pm.items(), key=lambda q: (q[0][1], q[0][0])):
        wb = geo.wbox(geo.plot_box(i, j))
        touch = not (wb[1] < X0 or wb[0] > X1 or wb[3] < Z0 or wb[2] > Z1)
        if touch and b['id'] not in names:
            names.append(b['id'])
    return names


# ================================================================= the 5-block grid
def mults(a, b, m):
    return [v for v in range(a, b + 1) if v % m == 0]


def nearest(a, b, m):
    """Nearest multiples of m outside [a, b] on each side."""
    lo = (a - 1) // m * m
    hi = -(-(b + 1) // m) * m
    return lo, hi


def grid_row(s):
    """5-grid facts for a lane / route across its width (cross) and along its length."""
    c0, c1 = s['cross']
    a0, a1 = s['along']
    mid = sorted({(c0 + c1) // 2, (c0 + c1 + 1) // 2})   # centre block(s): 2 for a 4-wide lane
    f5, f10 = mults(c0, c1, POST_GRID), mults(c0, c1, LIGHT_GRID)
    lo, hi = nearest(c0, c1, POST_GRID)
    cand = f5 or [lo, hi]
    off = min(abs(v - m) for v in cand for m in mid)
    best = sorted(v for v in cand if min(abs(v - m) for m in mid) == off)
    return dict(mid=mid, off=off, best=best, in5=f5, in10=f10, near=(lo, hi), edge=(c0, c1),
                along5=mults(a0, a1, POST_GRID), along10=mults(a0, a1, LIGHT_GRID))


def post_line(s, g):
    """The cross coordinate the PROPOSED posts stand on, and why."""
    c0, c1 = s['cross']
    if g['in10']:
        v = g['in10'][0]
        return v, 'on the 10-line inside the lane' + (' (lane edge)' if v in (c0, c1) else
                                                       ' (inside the lane: leaves 2 + 1 to walk)')
    if g['in5']:
        v = g['in5'][0]
        return v, 'on the 5-line inside the lane' + (' (lane edge)' if v in (c0, c1) else
                                                      ' (inside the lane: leaves 1 + 2 to walk)')
    lo, hi = g['near']
    # no multiple of 5 in the lane: the lane edge next to the nearer (10 first) line outside
    cand = sorted([(abs(hi - c1), hi % LIGHT_GRID != 0, c1, hi), (abs(c0 - lo), lo % LIGHT_GRID != 0, c0, lo)])
    _, _, edge, line = cand[0]
    return edge, f'FLAG: no multiple of 5 in the lane; posts on its edge row, 1 off the {line} line'


def proposal(lns, route):
    """[dict] proposed posts: per lane, posts along it at every multiple of 5 of its long
    coordinate, on the cross line from post_line(); lit where the long coordinate ends in 0."""
    out, placed = {}, {}
    on_grid = [s for s in lns if grid_row(s)['in5']]
    order = on_grid + [s for s in lns if s not in on_grid]     # flagged lanes last: they give way
    for s in order:
        g = grid_row(s)
        line, why = post_line(s, g)
        posts, skipped = [], []
        for v in g['along5']:
            X, Z = (line, v) if s['dir'] == 'N-S' else (v, line)
            near = [q for q in placed if q != (X, Z) and abs(q[0] - X) <= 1 and abs(q[1] - Z) <= 1]
            if near:                       # a crossing lane already has a post right beside it
                skipped.append((X, Z, near[0]))
                continue
            placed[(X, Z)] = True
            posts.append(dict(X=X, Z=Z, lit=v % LIGHT_GRID == 0))
        out[id(s)] = dict(seg=s, grid=g, line=line, why=why, posts=posts, skipped=skipped)
    res = [out[id(s)] for s in lns]
    res.append(dict(seg=route, grid=grid_row(route), line=None, why=route['keep_clear'], posts=[],
                    skipped=[]))
    return res


# ================================================================= Markdown
def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '|'.join('---' for _ in head) + '|']
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return out


def lst(v):
    return ', '.join(str(x) for x in v) if v else 'none'


def markdown():
    d, geo, ward = load()
    its = items(d, geo, ward)
    passage, croute = gate_route(d, geo, ward)
    lns = lanes(geo, ward)
    walk = geo.w['walk_y']
    route = dict(id='main_route', name='Main route through the gate court', dir='N-S',
                 box=croute, cross=(croute[0], croute[1]), along=(croute[2], croute[3]),
                 keep_clear='none: keep the 4-wide gate route clear for riders; X 2680 (on the '
                            '10-line) is one of its two centre blocks, so its lamp is the E-W lane '
                            'post at (2680, -210) where it meets the lane, plus the court\'s own '
                            'lantern posts')
    props = proposal(lns, route)
    a = geo.plot_box(*geo.w['anchor_plot'])
    A, B = geo.xz(a[0], a[2]), geo.xz(a[1], a[3])
    gb, rb = geo.wbox(geo.grid_box), geo.wbox(geo.ring)
    rs, ((ex0, ex1), (ez0, ez1)) = WM.ring_section(d, geo)
    L = []
    L += ['# Ward 1: world coordinates',
          '',
          'Every building, wall, tower, gate, lane and path of greymantle ward 1 in Minecraft '
          '**world coordinates** (Bedrock, overworld), what is built and what is planned, and how '
          'the lanes sit on a 5-block world grid. Generated by `ward_world_coords.py` from '
          '`wards/v10_ward.json` through `ward_map.py`; do not edit by hand, change the ward file '
          'or the constants in the script and run it again. The map is `ward_world_grid.py` '
          '(`out/ward_world_grid.png`, `out/ward_world_grid_front.png`).',
          '',
          'All ranges are inclusive block coordinates: X 2640..2655 is the 16 blocks from 2640 to '
          '2655. North is -Z, east is +X.',
          '',
          '## Origin and orientation', '']
    L += [f'- **Anchor**: plot {tuple(geo.w["anchor_plot"])} (the gate plot) is chunk '
          f'{geo.w["chunk"][0]},{geo.w["chunk"][1]} (USER: "the castle entrance / gate"), world X '
          f'{A[0]}..{B[0]}, Z {A[1]}..{B[1]}.',
          f'- **Facing north (confirmed)**: the gate is in the north curtain; design +x = east, '
          f'design +z (into the ward) = south. World X = design x {geo.xz(0, 0)[0]:+d}, world Z = '
          f'design z {geo.xz(0, 0)[1]:+d}.',
          f'- **Height**: walking level Y {walk} (USER: "y93 is my current ground level"); the '
          f'foundation pad and the gravel lanes are the blocks at Y {walk - 1}.',
          f'- **Plot grid**: 4 x 4 plots of 16 x 16, X {gb[0]}..{gb[1]}, Z {gb[2]}..{gb[3]}; every '
          'plot edge is a chunk line, so each plot is one chunk. Each plot keeps a 2-block border '
          '(lane) round a 12 x 12 usable area.',
          f'- **Curtain ring** (outer faces): X {rb[0]}..{rb[1]}, Z {rb[2]}..{rb[3]}. **Overall '
          f'extent** with the towers and gatehouse: X {ex0}..{ex1}, Z {ez0}..{ez1}.',
          '', "Derek's two anchor blocks both land where the mapping puts them:", '']
    rows = []
    for (X, Y, Z), iid, why in ANCHORS:
        it = next(i for i in its if i['id'] == iid)
        wb = it['box']
        inside = wb[0] <= X <= wb[1] and wb[2] <= Z <= wb[3]
        assert inside, f'anchor {(X, Y, Z)} not inside {iid} {wb}'
        corner = ' (its max X / max Z corner)' if (X, Z) == (wb[1], wb[3]) else ''
        assert Y == walk
        rows.append([f'{X}, {Y}, {Z}', f'chunk {X // CHUNK},{Z // CHUNK}', f'{it["name"]}{corner}',
                     f'X {rng(wb[0], wb[1])}, Z {rng(wb[2], wb[3])}', why])
    L += table(['Block (X, Y, Z)', 'Chunk', 'Matches', 'Item box', 'Why it fits'], rows)
    L += ['', 'The first anchor is what confirms the north facing: with any other facing, '
          'plot (3, 0) would not be one chunk east of the gate in the same Z chunk.',
          '', '## Status', '',
          '- **built**: recorded in this repo as built in the world: ' +
          ', '.join(f'{NAMES[k]} ({v})' for k, v in BUILT.items()) + '.',
          '- **to confirm**: likely standing but with no in-game record here (the repo\'s "as '
          'built" means as the kit builds it): ' + ', '.join(NAMES[k] for k in TO_CONFIRM) + '.',
          '- **planned**: everything else. These statuses are assumptions for Derek to confirm; '
          'change `BUILT` / `TO_CONFIRM` in `ward_world_coords.py` and run it again.',
          '', '## Buildings, gate, walls and towers', '',
          'Paste corner = min X / lowest Y / min Z of the module (the whole 16 x 16 plot for plot '
          'buildings) or footprint: the origin the 3D exports use. Chunks covered = the chunks of '
          'the item\'s box.', '']
    rows = []
    for it in its:
        wb = it['box']
        rows.append([it['name'], it['kind'], f'**{it["status"]}**', rng(wb[0], wb[1]), rng(wb[2], wb[3]),
                     it['y'], WM.chunk_addr(wb)[1], it['paste'], it['notes']])
    L += table(['Item', 'Kind', 'Status', 'World X', 'World Z', 'Y', 'Chunk(s)', 'Paste corner',
                'Notes'], rows)
    L += ['', '## Lanes and paths', '',
          'The lanes are the 2-block borders of the plots (castlekit `Ward.border_cells`, as '
          '`vision.plot_pads` / `paint_lanes`): between two plots the two borders make one '
          '**4-wide lane straddling the chunk line**. The outer borders lie under the curtain, and '
          'a multi-plot module (stable, animal pens, food farm) has no lane inside it, so those '
          'lanes stop at its edge. Lanes are gravel at Y %d, walked on at Y %d. Status: planned '
          '(to confirm beside the built stable and stonemason).' % (walk - 1, walk), '']
    rows = []
    for s in lns:
        X0, X1, Z0, Z1 = s['box']
        rows.append([s['name'], s['dir'], f'{X1 - X0 + 1} x {Z1 - Z0 + 1}', rng(X0, X1), rng(Z0, Z1),
                     f'pad {walk - 1} / walk {walk}', WM.chunk_addr(s['box'])[1],
                     ', '.join(lane_between(geo, d, s))])
    gx = passage
    rows.append(['Gate passage (through the gatehouse)', 'N-S', f'{gx[1] - gx[0] + 1} x {gx[3] - gx[2] + 1}',
                 rng(gx[0], gx[1]), rng(gx[2], gx[3]), f'walk {walk}', WM.chunk_addr(gx)[1],
                 'gatehouse; the 4-wide arch (kit.ARCH_W), centred on the gate plot'])
    rows.append(['Main route through the gate court', 'N-S', f'{croute[1] - croute[0] + 1} x '
                 f'{croute[3] - croute[2] + 1}', rng(croute[0], croute[1]), rng(croute[2], croute[3]),
                 f'path at {walk - 1}', WM.chunk_addr(croute)[1],
                 f'court route (CODE: styles/greymantle.json); the court pad row Z {croute[3] + 1} '
                 f'then the E-W lane'])
    rows.append(['Approach road outside the gate', 'N-S', '4 wide', rng(gx[0], gx[1]), f'north of {gx[2]}',
                 'ground', '-', 'planned; no length or levels recorded (vision.py draws a ramp)'])
    L += table(['Lane / path', 'Runs', 'Size', 'World X', 'World Z', 'Y', 'Chunk(s)',
                'Between'], rows)
    L += ['', '## Outside ward 1 (planned)', '']
    W2 = ward2(geo, d)
    w2, w2r = W2['grid'], W2['ring']
    w2lane = next(b for b in W2['lanes'] if b[1] - b[0] == 3)[:2]
    tw = W2['towers']
    rows = [['Ward 2 (staked)', 'planned (proposal)', rng(w2[0], w2[1]), rng(w2[2], w2[3]),
             WM.chunk_addr(w2)[1], f'{WARD2_PLOTS[0]} x {WARD2_PLOTS[1]} plots east of ward 1 '
             f'(mini_gate_kit); its ring X {w2r[0]}..{w2r[1]}, Z {w2r[2]}..{w2r[3]} shares ward 1\'s '
             f'east curtain; its N-S lane X {w2lane[0]}..{w2lane[1]}; its E-W lanes on the same Z '
             'as ward 1\'s; new towers: NE X %s, Z %s; SE X %s, Z %s; east seam X %s, Z %s'
             % (rng(*tw['corner_fr'][:2]), rng(*tw['corner_fr'][2:]), rng(*tw['corner_br'][:2]),
                rng(*tw['corner_br'][2:]), rng(*tw['seam_right'][:2]), rng(*tw['seam_right'][2:]))]]
    for _, nm, box, note in MINI_GATES:
        rows.append([nm, 'planned (proposal, form not chosen)', rng(box[0], box[1]), rng(box[2], box[3]),
                     WM.chunk_addr(box)[1], note])
    rows.append(['Free plot (2, 1)', 'free', '2672..2687', '-208..-193', 'chunk 167,-13',
                 'open_cr1; the armory may go here'])
    for nm, where, note in NO_SITE:
        rows.append([nm, 'no site chosen', '-', '-', '-', f'{note} (`{where}`)'])
    L += table(['Item', 'Status', 'World X', 'World Z', 'Chunk(s)', 'Notes'], rows)

    # ---------------------------------------------------------- the 5-block grid
    L += ['', '## The 5-block grid', '',
          f'Derek wants paths and posts on world coordinates divisible by {POST_GRID}, and lights '
          f'on the posts whose coordinate ends in 0. The ward is laid out on the **16-block chunk '
          f'grid**: every lane is centred on a chunk line. The chunk grid and a 5-block grid only '
          f'line up every **80 blocks** (16 x 5): X 2640 and 2720, Z -240 and -160 here. In '
          f'between, the chunk lines fall 1 or 2 blocks off the nearest multiple of 5, by a different '
          f'amount at each line, so posts cannot sit on every lane\'s centre and on multiples of 5 '
          f'at once. A 4-wide lane has two centre blocks, one each side of its chunk line:', '']
    rows = []
    for s in lns + [route]:
        g = grid_row(s)
        lo, hi = g['near']
        ax = 'X' if s['dir'] == 'N-S' else 'Z'
        rows.append([s['name'], f'{ax} {rng(*s["cross"])}', f'{ax} ' + lst(g['mid']),
                     lst(g['in5']), lst(g['in10']),
                     f'{lo} / {hi}' if not g['in5'] else '-',
                     ('on a centre block' if g['off'] == 0 else
                      f'{g["off"]} off the centre ({lst(g["best"])})')])
    L += table(['Lane', 'Across (width)', 'Centre blocks', 'Multiples of 5 inside', 'Multiples of 10 '
                'inside', 'Nearest 5-lines outside (none inside)', 'Nearest multiple of 5 to the centre'],
               rows)
    nogrid = [s['name'] for s in lns if not grid_row(s)['in5']]
    L += ['', 'Every lane is longer than 5, so posts **along** a lane can always stand on multiples '
          'of 5 of its long coordinate. **Across** the lane it depends on the lane: ' +
          (', '.join(f'the {n}' for n in nogrid) + ' contain **no** multiple of 5 across their width'
           if nogrid else 'every lane contains a multiple of 5 across its width') + '.',
          '', '### Proposed post and lamp layout (PROPOSAL)', '',
          'A proposal, not a decision: for each lane, posts along it at every world coordinate '
          f'divisible by {POST_GRID}, standing on the cross line below; a post is **lit** (lamp) '
          f'where its long coordinate ends in 0. Where a multiple of 5 falls inside the lane, the '
          'posts stand on it (preferring a 10-line, then a lane edge); where none does, the lane is '
          '**flagged** and the posts stand on the lane\'s edge row next to the nearer 5-line. A '
          'post inside a lane (not on an edge) narrows it; moving those to the edge row instead '
          'gives up the cross-grid.', '']
    rows = []
    for p in props:
        s = p['seg']
        ax, bx = ('X', 'Z') if s['dir'] == 'N-S' else ('Z', 'X')
        along = [q['Z'] if s['dir'] == 'N-S' else q['X'] for q in p['posts']]
        lit = [v for v in along if v % LIGHT_GRID == 0]
        unlit = [v for v in along if v % LIGHT_GRID]
        if p['skipped']:
            p['why'] += '; left out beside a crossing lane\'s post: ' + ', '.join(
                f'({x}, {z}) next to ({q[0]}, {q[1]})' for x, z, q in p['skipped'])
        if p['line'] is None:
            rows.append([s['name'], '-', p['why'], '-', '-', 0])
            continue
        rows.append([s['name'], f'{ax} = {p["line"]}', p['why'], f'{bx} ' + lst(lit),
                     f'{bx} ' + lst(unlit), len(p['posts'])])
    L += table(['Lane', 'Posts on', 'Why', 'Lamps (long coordinate ends in 0)', 'Plain posts (ends in 5)',
                'Posts'], rows)
    allp = all_posts(props)
    L += ['', f'{len(allp)} posts in all ({sum(allp.values())} lit), counting a post shared by two '
          'crossing lanes once (lit if either lane lights it); a flagged lane leaves out a post '
          'that would stand right beside a crossing lane\'s post. A post on a lane\'s inner row (X 2655) narrows the lane; on the '
          'flagged lanes the posts are 1 block off the grid line.']
    crossings = sorted({(q['X'], q['Z']) for p in props for q in p['posts']
                        if q['X'] % LIGHT_GRID == 0 and q['Z'] % LIGHT_GRID == 0})
    L += ['', 'Points where both X and Z end in 0 (best lamp spots, on two grid lines at once): ' +
          (', '.join(f'({x}, {z})' for x, z in crossings) or 'none') + '.',
          '', f'The gate court already has lantern posts at court-local (3, 5), (12, 5), (3, 12), '
          f'(12, 12) (styles/greymantle.json), i.e. world X {geo.wbox(geo.plot_box(2, 0))[0] + 3} and '
          f'{geo.wbox(geo.plot_box(2, 0))[0] + 12}, Z {geo.wbox(geo.plot_box(2, 0))[2] + 5} and '
          f'{geo.wbox(geo.plot_box(2, 0))[2] + 12}: only X 2675 is on the 5-grid.',
          '', '## Sources and assumptions', '',
          '- Layout, plots, transform: `wards/v10_ward.json` (USER decisions recorded there) via '
          '`ward_map.py`; tower and gatehouse footprints from the building forms (CODE).',
          '- Lanes: castlekit `Ward.border_cells()` less the curtain band and tower footprints '
          '(CODE); the gate court route: `styles/greymantle.json` court `route` (DERIVED there).',
          f'- Curtain {CURTAIN_T} thick centred on the plot seam, every Y the pad Y except where '
          'noted: ward_map.py ASSUMPTIONS.',
          '- Ward 2 and the mini gates: `mini-gate/` (PROPOSAL, not applied to the ward file).',
          '- Status other than the two USER-recorded builds: ASSUMPTION, to confirm with Derek.', '']
    return '\n'.join(L), dict(d=d, geo=geo, ward=ward, items=its, lanes=lns, route=route,
                              passage=passage, court_route=croute, props=props, ward2=W2)


def all_posts(props):
    """{(X, Z): lit} of every proposed post, a post shared by two lanes once (lit if
    either lane lights it)."""
    out = {}
    for p in props:
        for q in p['posts']:
            out[(q['X'], q['Z'])] = out.get((q['X'], q['Z']), False) or q['lit']
    return out


def ward2(geo, d):
    """Ward 2 as mini_gate_kit.ward2 stakes it (PROPOSAL): WARD2_PLOTS plots east of ward 1
    on the same grid, sharing ward 1's east curtain; new north, south and east curtain,
    new corner towers on its east corners and a seam tower mid east side (ward 1's NE / SE
    corner and east seam tower footprints moved one ward 2 width east). World boxes."""
    P, n, t = geo.plot, geo.border, CURTAIN_T
    x0 = geo.grid_box[1] + 1
    gb = (x0, x0 + P * WARD2_PLOTS[0] - 1, geo.grid_box[2], geo.grid_box[3])
    out_c = d['curtain']['offset_out']
    rb = (gb[0] - out_c, gb[1] + out_c, gb[2] - out_c, gb[3] + out_c)
    shift = P * WARD2_PLOTS[0]
    towers = {k: geo.wbox((b[0] + shift, b[1] + shift, b[2], b[3]))
              for k, b in geo.boxes.items() if k in ('corner_fr', 'corner_br', 'seam_right')}
    curtain = [geo.wbox(b) for b in ((rb[0], rb[1], rb[2], rb[2] + t - 1),
                                     (rb[0], rb[1], rb[3] - t + 1, rb[3]),
                                     (rb[1] - t + 1, rb[1], rb[2], rb[3]))]
    inner = (rb[0] + t, rb[1] - t, rb[2] + t, rb[3] - t)     # inside its curtain bands
    lanes_ = [geo.wbox((gb[0] + P * i - n, gb[0] + P * i + n - 1, inner[2], inner[3]))
              for i in range(1, WARD2_PLOTS[0])]
    lanes_ += [geo.wbox((inner[0], inner[1], gb[2] + P * j - n, gb[2] + P * j + n - 1))
               for j in range(1, WARD2_PLOTS[1])]
    return dict(grid=geo.wbox(gb), ring=geo.wbox(rb), towers=towers, curtain=curtain, lanes=lanes_)


def data():
    """Everything ward_world_grid.py draws (the same numbers as the Markdown)."""
    return markdown()[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--stdout', action='store_true', help='print instead of writing the file')
    a = ap.parse_args()
    text, _ = markdown()
    if a.stdout:
        print(text)
        return
    with open(OUT_MD, 'w') as f:
        f.write(text)
    print(f'wrote {os.path.relpath(OUT_MD, REPO)}')


if __name__ == '__main__':
    main()
