"""Mini gate between wards (greymantle): keep ward 1's east curtain as an inner wall when
a second ward is built beside it, and pierce it with a small gate on a plot seam.

    python -m blockrender scenes/greymantle/mini-gate/mini_gate.py

A  seam-tower conversion (the east seam tower becomes the gate):
    out/mini_gate_a_iso_ward2.png     from ward 2 (east, the old field side)
    out/mini_gate_a_iso_ward1.png     from inside ward 1 (west)
    out/mini_gate_a_front.png         elevation from ward 2, world X / Y rulers
    out/mini_gate_a_plan.png          plan cut through the passage (y 0..2)
    out/mini_gate_a_section.png       section along the passage
    out/mini_gate_a_cutaway.png       the tower cut open along the passage, in 3D
    out/mini_gate_a_before.png        the seam tower as built (before), from ward 2
    out/mini_gate_a_changes.png       change map from ward 2: new blocks lime, removed red
    out/mini_gate_a_changes_ward1.png change map from ward 1
    out/mini_gate_a_compare.png       before / after / changes sheet from both sides
B  gate tower (a new 8 x 4 two-storey gate in the curtain band):
    out/mini_gate_b_iso_ward2.png, _iso_ward1.png, _front.png, _plan.png, _section.png,
    _cutaway.png
B2 wall gate (a passage through the curtain, nothing built up):
    out/mini_gate_b2_iso_ward2.png, _iso_ward1.png, _front.png, _plan.png, _section.png
Both:
    out/mini_gate_forms.png           A, B and B2 side by side, from ward 2 and ward 1
    out/mini_gate_context_iso.png     ward 1 and a staked ward 2 joined by gate A
    out/mini_gate_context_plan.png    the same from above (gate north at the bottom)

With --current (as the docs site renders it) the before / after pictures of A
(a_before, a_changes, a_changes_ward1, a_compare) and the forms sheet are left
out; every form's own views and the context views are still drawn.

Sheet tiles go to out/_mini_gate/ (scratch). The 3D files come from mini_gate_export.py.

Frames: the module views use a game-true local frame (mini_gate_kit.local_placement): x
along the wall with north on the right seen from ward 2, z 0 the curtain's old field face,
ward 2 at negative z, ward 1 at positive z, y 0 the walking level (world Y 93). The context
views draw the ward frame world-true with castlekit.handed (east on the left from the gate).
Every size lives in mini_gate_kit.py with its source; the constants here are view only.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import mini_gate_kit as K                                # noqa: E402  (sets the paths)
from PIL import Image, ImageDraw                         # noqa: E402
from blockrender import render, iso, ortho, L, Style     # noqa: E402
from blockrender.render import font                      # noqa: E402
from castlekit import handed as H                        # noqa: E402

CURRENT = '--current' in sys.argv[1:]   # the docs site: no before / after pictures, no forms sheet

OUT = 'out'
TILES = 'out/_mini_gate'    # sheet tiles (scratch, not renders)
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
TILE_SCALE = 20             # ESTIMATE (view only): px per block in the sheet tiles
CONTEXT_SCALE = 12          # ESTIMATE (view only): px per block, context iso
PLAN_SCALE = 14             # ESTIMATE (view only): px per block, context plan
ISO_SCALE = 30              # ESTIMATE (view only): px per block, module iso views
FRONT_SCALE = 40            # ESTIMATE (view only): px per block, elevations and sections
MPLAN_SCALE = 48            # ESTIMATE (view only): px per block, module plans
ISO_YAW = 30                # ESTIMATE (view only): module isos turned toward the gate face
CUT_YAW = 65                # ESTIMATE (view only): cutaways turned toward the cut face
CUT_SPAN = 10               # ESTIMATE (view only): cutaways keep this many columns south of the cut
PLAN_SPAN = 10              # ESTIMATE (view only): module plans keep this many columns either side
PLAN_CUT = 2                # ESTIMATE (view only): plans keep y <= 2 (through the passage)
SHEET_W = 3600              # ESTIMATE (view only): sheets are scaled down to this width
BG = (236, 233, 226)


def st():
    return Style(label_size=LABEL_SIZE, label_gap=12)


# ================================================================= module views
def views(name, title, w, wd, seam, info, labs_out, labs_in, labs_plan, labs_sec, note,
          cutaway=True):
    """The standard set for one form: iso from ward 2 and ward 1, elevation from ward 2,
    plan through the passage, section along it, cutaway. w is in the ward frame."""
    pl = K.local_placement(wd, seam)
    lw = pl.apply(w)
    q = K.local_pt(wd, seam)
    zs = wd.ring[2] + K.seam_u(wd, seam)
    s = st()

    def lab(items):
        return [L(t, q(p), side) for t, p, side in items if p is not None]
    render(lw, iso('front-left', yaw=ISO_YAW), f'{OUT}/mini_gate_{name}_iso_ward2.png', labels=lab(labs_out),
           title=f'{title}: from ward 2 (east, the old field side)', note=note, style=s, scale=ISO_SCALE,
           compass=K.ROSE)
    render(lw, iso('back-right', yaw=ISO_YAW), f'{OUT}/mini_gate_{name}_iso_ward1.png', labels=lab(labs_in),
           title=f'{title}: from inside ward 1 (west)', note=note, style=s, compass=K.ROSE,
           scale=ISO_SCALE)
    front = labs_out                   # the same orientation: north on the right
    render(lw, ortho('front'), f'{OUT}/mini_gate_{name}_front.png', labels=lab(front),
           title=f'{title}: elevation from ward 2 (looking west)', note=note, style=s, scale=FRONT_SCALE,
           compass=K.ROSE, ruler=True,
           ruler_hmap=lambda v: wd.xz(0, zs - 1 - v)[1], ruler_vmap=lambda v: v + wd.g + wd.dy(),
           ruler_hfmt=lambda v: (lambda Z: str(Z) if Z % 5 == 0 else '')(wd.xz(0, zs - 1 - v)[1]),
           ruler_htitle='Z (world)',
           ruler_vtitle='Y (world)')
    render(lw, ortho('top'), f'{OUT}/mini_gate_{name}_plan.png', labels=lab(labs_plan),
           clip={'y': (None, PLAN_CUT), 'x': (-PLAN_SPAN, PLAN_SPAN - 1)},
           title=f'{title}: plan cut at the walking level + {PLAN_CUT} (ward 2 at the bottom)',
           note=note + '; north on the right', style=s, compass=K.ROSE, scale=MPLAN_SCALE)
    cut = {'x': (-1, -1)}              # a one-block slice through a passage column: every
                                       # passage is centred on the seam (local x -1 | 0)
    xf = wd.ring[1]
    render(lw, ortho('right'), f'{OUT}/mini_gate_{name}_section.png', labels=lab(labs_sec),
           clip=cut, title=f'{title}: section through the passage, looking south (a one-block slice)',
           note=note + '; ward 2 on the left, ward 1 on the right', style=s, ruler=True, scale=FRONT_SCALE,
           ruler_hmap=lambda v: wd.xz(xf - v, 0)[0], ruler_vmap=lambda v: v + wd.g + wd.dy(),
           ruler_hfmt=lambda v: (lambda X: str(X) if X % 5 == 0 else '')(wd.xz(xf - v, 0)[0]),
           ruler_htitle='X (world)',
           ruler_vtitle='Y (world)', compass=K.ROSE)
    if cutaway:
        render(lw, iso('front-right', yaw=CUT_YAW), f'{OUT}/mini_gate_{name}_cutaway.png',
               labels=lab(labs_sec), clip={'x': (-CUT_SPAN, -1)}, title=f'{title}: cut open along the passage (north half off)',
               note=note, style=s, compass=K.ROSE, scale=ISO_SCALE)
    return lw


def tile(lw, cam, path, title, clip=None):
    os.makedirs(TILES, exist_ok=True)
    render(lw, cam, path, title=title, scale=TILE_SCALE, style=st(), clip=clip, compass=K.ROSE)
    return path


def sheet(rows, out, title, note):
    """rows: [[path, ...], ...] -> one image, every tile scaled to the row height."""
    ims = [[Image.open(p).convert('RGB') for p in r] for r in rows]
    h = max(i.height for r in ims for i in r)
    ims = [[i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in r] for r in ims]
    gap, head = 24, 130
    W = max(sum(i.width for i in r) + gap * (len(r) - 1) for r in ims)
    S = Image.new('RGB', (W, head + len(ims) * (h + gap)), BG)
    d = ImageDraw.Draw(S)
    d.text((30, 20), title, fill=(30, 30, 30), font=font(46))
    d.text((30, 80), note, fill=(70, 70, 70), font=font(28, bold=False))
    y = head
    for r in ims:
        x = 0
        for i in r:
            S.paste(i, (x, y))
            x += i.width + gap
        y += h + gap
    if S.width > SHEET_W:
        S = S.resize((SHEET_W, round(S.height * SHEET_W / S.width)), Image.LANCZOS)
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')


# ================================================================= A
def form_a(wd):
    w, own, _ = K.stretch(wd, K.TOWER_SEAM)
    before = copy.deepcopy(w)
    info = K.convert_seam_tower(w, wd)
    wd.style.weather(w)
    removed, added, changed = K.diff(before, w)
    n_tower = len(own[K.TOWER_ID])
    p, pt = info['pts'], K.side_pt(wd)
    u0, u1, d0, d1 = info['box']
    lo, hi = K.clear_rows(w, wd, info)
    light = min(K.light_levels(w, K.passage_cells(wd, info)).values())
    stats = dict(tower=n_tower, removed=len(removed), added=len(added), changed=len(changed),
                 after=n_tower - len(removed) + len(added), clear=(lo, hi), light=light,
                 lane=K.lane_through(w, wd, info), walk=K.walk_continuous(w, wd, u0 - 4, u1 + 4))
    note = (f'East seam tower as built ({n_tower} blocks): {len(removed)} removed, {len(added)} '
            f'added, {len(changed)} replaced; passage {K.A_PASS_W} wide x {K.PASS_H} high '
            f'({lo} clear under the arch springers), min block light {light} in the passage')
    title = 'Mini gate A: the east seam tower converted'
    out = [
        ('Deck, merlons, banner: unchanged', p['deck'], 'right'),
        ('Old field face opened 2 wide x 4 high: the gatehouse arch (deepslate-brick ring, chiseled keys)', p['arch_out'], 'right'),
        ('Raised portcullis (iron bars, looks only)', p['bars'], 'right'),
        (f'Walk still runs through the upper storey (g + {wd.ring_p().wall_walk})', p['walk_door2'], 'left'),
        ('Ward 1 curtain, as built', pt(u1 + 7, wd.ring_p().wall_walk - 1, 0), 'left'),
        ('Torches beside both arches: no dark spot to spawn in', pt(u1 + 0.5, K.TORCH_Y + 0.5, d0 - 0.5), 'left'),
        ('Ward 2 lane (gravel), 4 wide on the plot seam', p['lane2'], 'right'),
    ]
    inn = [
        ('Walk door, as built', p['walk_door'], 'left'),
        ('Old ground door (2 wide) becomes the same arch', p['arch_in'], 'left'),
        ('Ward 1 lane between the lava house and farmhouse plots', p['lane1'], 'left'),
        ('Railing and walk continue', pt(u1 + 6, wd.ring_p().wall_walk + 0.5, 3.5), 'right'),
        ('Torches beside the arch', pt(u1 + 0.5, K.TORCH_Y + 0.5, d1 + 1.5), 'right'),
    ]
    plan = [
        ('Passage 2 wide, 6 long (the tower\'s old ground storey)', p['floor'], 'left'),
        ('Spruce fence gates on the old field-face line', p['gates'], 'right'),
        ('Ward 2 lane', p['lane2'], 'left'),
        ('Ward 1 lane', p['lane1'], 'right'),
        ('Torch inside, on the south wall', p['torch_in'], 'right'),
    ]
    sec = [
        ('Passage: 3 clear under the springers and bars, 4 under the keys', pt(u1 - 1, 1.5, 0.5), 'left'),
        ('Ladder taken out of the passage; floor hole closed (2 blocks)', p['patch'], 'left'),
        ('Upper storey and walk untouched', pt(u1 - 1, wd.ring_p().wall_walk + 1, 1.5), 'right'),
        ('Fence gates', p['gates'], 'right'),
        ('Raised portcullis', p['bars'], 'left'),
    ]
    lw = views('a', title, w, wd, K.TOWER_SEAM, info, out, inn, plan, sec, note)
    if CURRENT:
        return w, info, stats
    # ---- before / after
    pl = K.local_placement(wd, K.TOWER_SEAM)
    q = K.local_pt(wd, K.TOWER_SEAM)
    lb = pl.apply(before)
    lc = pl.apply(K.change_map(before, w))
    s = st()
    render(lb, iso('front-left'), f'{OUT}/mini_gate_a_before.png',
           labels=[L('East seam tower as built: 4 wide, 2 storeys, deck g + 12', q(p['deck']), 'right'),
                   L('Old field face: solid (the 2-wide ground door is on the far, ward 1 face)', q(pt(u0 + 1.5, 2, d0)), 'left'),
                   L('Walk door', q(p['walk_door']), 'right')],
           title='Before: the east seam tower as built (from ward 2)',
           note=f'{n_tower} blocks (castlekit form tower_seam, ward file placement seam_right)',
           style=s, compass=K.ROSE, scale=ISO_SCALE)
    chg_note = (f'Lime: {len(added)} new + {len(changed)} replaced blocks; red: {len(removed)} '
                'blocks taken out (they are air after); torches drawn as torches')
    render(lc, iso('front-left'), f'{OUT}/mini_gate_a_changes.png',
           labels=[L('Arch ring, keys, springers on the old field face', q(p['arch_out']), 'left'),
                   L('Face blocks cut out (red)', q(pt(u0 + 1.5, 1.5, d0)), 'left'),
                   L('Everything above the arch: unchanged', q(p['deck']), 'right')],
           title='Changes, from ward 2: lime = placed, red = removed', note=chg_note, style=s,
           compass=K.ROSE, scale=ISO_SCALE)
    render(lc, iso('back-right'), f'{OUT}/mini_gate_a_changes_ward1.png',
           labels=[L('Door pair and its head out (red); arch in (lime)', q(p['arch_in']), 'left'),
                   L('Walk and walk doors: unchanged', q(p['walk_door2']), 'right')],
           title='Changes, from ward 1: lime = placed, red = removed', note=chg_note, style=s,
           compass=K.ROSE, scale=ISO_SCALE)
    cut = {'x': (None, -1)}
    tl = [[tile(lb, iso('front-left'), f'{TILES}/a_before_e.png', 'Before (from ward 2)'),
           tile(lw, iso('front-left'), f'{TILES}/a_after_e.png', 'After (from ward 2)'),
           tile(lc, iso('front-left'), f'{TILES}/a_changes_e.png', 'Changes (from ward 2)')],
          [tile(lb, iso('back-right'), f'{TILES}/a_before_w.png', 'Before (from ward 1)'),
           tile(lw, iso('back-right'), f'{TILES}/a_after_w.png', 'After (from ward 1)'),
           tile(lc, iso('back-right'), f'{TILES}/a_changes_w.png', 'Changes (from ward 1)')],
          [tile(lb, iso('front-right'), f'{TILES}/a_before_cut.png', 'Before, cut along the lane', clip=cut),
           tile(lw, iso('front-right'), f'{TILES}/a_after_cut.png', 'After, cut along the lane', clip=cut),
           tile(lc, iso('front-right'), f'{TILES}/a_changes_cut.png', 'Changes, cut along the lane', clip=cut)]]
    sheet(tl, f'{OUT}/mini_gate_a_compare.png',
          'Mini gate A: the east seam tower before and after',
          f'{len(removed)} blocks removed (red), {len(added)} added and {len(changed)} replaced '
          f'(lime), of {n_tower}; nothing torn down, the walk and the upper storey untouched')
    return w, info, stats


# ================================================================= B
def form_b(wd):
    w, _, _ = K.stretch(wd, K.GATE_SEAM, ids=(), skip=[K.gate_box(wd, K.GATE_SEAM)])
    before = len(w.blocks)
    info = K.gate_tower(w, wd, K.GATE_SEAM)
    wd.style.weather(w)
    u0, u1, d0, d1 = info['box']
    blocks = sum(1 for q in w.blocks if _in_box(wd, q, (u0, u1, d0 - 1, d1 + 1)) and q[1] >= wd.g)
    lo, hi = K.clear_rows(w, wd, info)
    light = min(K.light_levels(w, K.passage_cells(wd, info)).values())
    stats = dict(blocks=blocks, clear=(lo, hi), light=light, lane=K.lane_through(w, wd, info),
                 walk=K.walk_continuous(w, wd, u0 - 4, u1 + 4), added=len(w.blocks) - before)
    p, pt = info['pts'], K.side_pt(wd)
    note = (f'Gate tower {K.B_LEN} x 4 in the curtain band, deck g + 12; passage {K.B_PASS_W} wide x '
            f'{K.PASS_H} high ({lo} clear under the springers and bars); {blocks} blocks above the ground; min block '
            f'light {light} in the passage; shown on the east curtain, seam {K.GATE_SEAM}')
    title = 'Mini gate B: a gate tower in the curtain'
    out = [
        ('Deck g + 12 with merlons, as the seam tower', p['deck'], 'right'),
        ('Machicolation over the passage (lane cells only, 10 up)', p['mach'], 'right'),
        ('Slits light the gate room', p['slit'], 'right'),
        ('Raised portcullis', p['bars'], 'right'),
        ('Walk enters the gate room', p['walk_door2'], 'left'),
        ('Banner pair over the arch', p['banner'], 'left'),
        ('Arch 4 wide x 4 high (the gatehouse\'s): diorite ring, chiseled keys, bars as teeth', p['arch_out'], 'left'),
        ('Ward 2 lane, 4 wide = the passage', p['lane2'], 'left'),
    ]
    inn = [
        ('Walk door, accent surround', p['walk_door'], 'left'),
        ('Same arch on the ward 1 face', p['arch_in'], 'left'),
        ('Machicolation', p['mach_in'], 'right'),
        ('Ward 1 lane (stonemason | lava house plots)', p['lane1'], 'right'),
    ]
    plan = [
        ('Passage 4 wide, 4 long (the curtain band)', p['floor'], 'left'),
        ('Spruce fence gates (ward 1 half)', p['gates'], 'right'),
        ('Solid piers, 2 thick', pt(u0 + 1, 0.5, 1.5), 'right'),
        ('Ward 2 lane', p['lane2'], 'left'),
        ('Ward 1 lane', p['lane1'], 'right'),
    ]
    sec = [
        ('Machicolation', p['mach'], 'left'),
        ('Raised portcullis', p['bars'], 'left'),
        ('Passage, 4 high', pt(info['passage'][1] - 0.5, 1.5, 0.5), 'left'),
        ('Gate room = the walk, roofed', p['room'], 'right'),
        ('Fence gates', p['gates'], 'right'),
    ]
    views('b', title, w, wd, K.GATE_SEAM, info, out, inn, plan, sec, note)
    return w, info, stats


def form_b2(wd):
    w, _, _ = K.stretch(wd, K.GATE_SEAM, ids=())
    n0 = dict(w.blocks)
    info = K.wall_gate(w, wd, K.GATE_SEAM)
    wd.style.weather(w)
    removed = sum(1 for q in n0 if q not in w.blocks)
    placed = sum(1 for q in w.blocks if q not in n0 or n0[q] != w.blocks[q])
    lo, hi = K.clear_rows(w, wd, info)
    light = min(K.light_levels(w, K.passage_cells(wd, info)).values())
    pu0, pu1, d0, d1 = info['passage']
    stats = dict(removed=removed, placed=placed, clear=(lo, hi), light=light,
                 lane=K.lane_through(w, wd, info), walk=K.walk_continuous(w, wd, pu0 - 6, pu1 + 6))
    p, pt = info['pts'], K.side_pt(wd)
    note = (f'Passage {K.B_PASS_W} wide x {K.PASS_H} high through the 4-thick curtain ({lo} clear), '
            f'{removed} blocks cut (wall and field face), {placed} placed; the walk crosses on the curtain; '
            f'min block light {light}; shown on the east curtain, seam {K.GATE_SEAM}')
    title = 'Mini gate B2: a wall gate (nothing built up)'
    out = [
        ('Walk crosses on 2 solid rows of curtain', p['walk'], 'right'),
        ('Raised portcullis', p['bars'], 'right'),
        ('Arch 4 wide x 4 high, as the gatehouse', p['arch_out'], 'left'),
        ('Torches beside the arch', pt(pu1 + 1.5, K.TORCH_Y + 0.5, d0 - 0.5), 'left'),
        ('Ward 2 lane', p['lane2'], 'left'),
    ]
    inn = [
        ('Same arch on the ward 1 face', p['arch_in'], 'left'),
        ('Railing unbroken', pt(pu1 + 2.5, wd.ring_p().wall_walk + 0.5, 3.5), 'right'),
        ('Ward 1 lane', p['lane1'], 'right'),
    ]
    plan = [
        ('Passage 4 wide, 4 long', p['floor'], 'left'),
        ('Spruce fence gates', p['gates'], 'right'),
        ('Ward 2 lane', p['lane2'], 'left'),
        ('Ward 1 lane', p['lane1'], 'right'),
    ]
    sec = [
        ('Passage, 4 high', pt(pu1 - 0.5, 1.5, 0.5), 'left'),
        (f'Walk over the passage (g + {wd.ring_p().wall_walk})', p['walk'], 'right'),
        ('Fence gates', p['gates'], 'right'),
        ('Raised portcullis', p['bars'], 'left'),
    ]
    views('b2', title, w, wd, K.GATE_SEAM, info, out, inn, plan, sec, note, cutaway=False)
    return w, info, stats


def _in_box(wd, q, box):
    u0, u1, d0, d1 = box
    return any(K.ward_xz(wd, u, d) == (q[0], q[2]) for u in range(u0, u1 + 1) for d in range(d0, d1 + 1))


# ================================================================= forms sheet
def forms_sheet(wd, wa, wb, wb2):
    rows = [[], []]
    for name, w, seam, t in (('a', wa, K.TOWER_SEAM, 'A: seam tower converted'),
                             ('b', wb, K.GATE_SEAM, 'B: gate tower'),
                             ('b2', wb2, K.GATE_SEAM, 'B2: wall gate')):
        lw = K.local_placement(wd, seam).apply(w)
        rows[0].append(tile(lw, iso('front-left'), f'{TILES}/forms_{name}_e.png', f'{t} (from ward 2)'))
        rows[1].append(tile(lw, iso('back-right'), f'{TILES}/forms_{name}_w.png', f'{t} (from ward 1)'))
    sheet(rows, f'{OUT}/mini_gate_forms.png', 'Mini gate between wards: three forms, same scale',
          'A converts the east seam tower (2-wide passage); B and B2 are new, on a seam with no '
          'tower (4-wide passage, the gatehouse width); every passage is a lane continued')


# ================================================================= context
def context(wd):
    import ward_scene as WS                                # food farm placement, as the ward render
    w, own, infos, _ = wd.build(pads=True, curtain=True)
    WS.set_food_farm(wd, w, own)
    info = K.convert_seam_tower(w, wd)
    wd.style.weather(w)
    w2 = K.ward2(wd)
    ww, own2, inf2, _ = w2.build(pads=True, curtain=True)
    K.merge(w, ww)
    g = wd.g
    pt = K.side_pt(wd)
    p = info['pts']
    gx0, gx1, gz0, gz1 = w2.grid_box
    labs = [
        H.L('Mini gate A: the east seam tower with a passage through it', p['deck'], 'left'),
        H.L('Ward 2 (staked proposal): 2 x 4 plots east of ward 1, pads and lanes',
            (gx0 + 8, g, gz0 + 40), 'left'),
        H.L('Ward 2 lane carries on from ward 1\'s lane through the gate', p['lane2'], 'left'),
        H.L('Ward 1\'s NE corner tower: now where three walls meet', _top(own, 'corner_fr', w), 'right'),
        H.L('Ward 2\'s new NE corner tower', _top(own2, 'corner_fr', ww), 'left'),
        H.L('Ward 2\'s seam tower (east side 68 long > 48)', _top(own2, 'seam_right', ww), 'left'),
        H.L('Ward 1\'s east curtain stays: now an inner wall, walk and towers kept', pt(26, wd.ring_p().wall_walk + 1, 1), 'right'),
        H.L('Gatehouse (ward 1)', infos['gatehouse']['at'], 'right'),
        H.L('B or B2 could also go here (seam 1), or on seam 3', pt(K.seam_u(wd, K.GATE_SEAM), wd.ring_p().wall_walk, 0), 'right'),
    ]
    tw = H.world(w)
    rose = H.rose(wd.rose())
    note = (f'{wd.summary()}; ward 2 = {K.WARD2_PLOTS[0]} x {K.WARD2_PLOTS[1]} plots (proposal); '
            f'cellars and vaults under the plots not shown')
    s = st()
    render(tw, iso('front-left'), f'{OUT}/mini_gate_context_iso.png', labels=labs,
           clip={'y': (g - 2, None)}, title='Ward 1 and a staked ward 2 joined by mini gate A (from the north-east)',
           note=note, scale=CONTEXT_SCALE, style=s, compass=rose)
    plan = [
        H.L('Mini gate A (seam tower)', p['floor'], 'left'),
        H.L('Ward 1 lane -> gate -> ward 2 lane', p['lane1'], 'right'),
        H.L('Ward 2 lane', p['lane2'], 'left'),
        H.L('Ward 2 (staked): 2 x 4 plots', (gx0 + 8, g, gz0 + 24), 'left'),
        H.L('Ward 1: 4 x 4 plots', (wd.grid_box[0] + 40, g, wd.grid_box[2] + 20), 'right'),
        H.L('Seam 1: place for B or B2', pt(K.seam_u(wd, K.GATE_SEAM), 1, 1.5), 'left'),
        H.L('Seam 3: place for B or B2', pt(K.seam_u(wd, 3), 1, 1.5), 'left'),
    ]
    render(tw, ortho('top'), f'{OUT}/mini_gate_context_plan.png', labels=plan,
           clip={'y': (g - 2, None)},
           title='Ward 1 and ward 2 from above (north / gate at the bottom, east on the left)',
           note=note, scale=PLAN_SCALE, style=s, compass=rose)


def _top(own, key, w):
    pts = own[key]
    xs = [q[0] for q in pts]
    zs = [q[2] for q in pts]
    return ((min(xs) + max(xs) + 1) / 2, max(q[1] for q in pts) + 1, (min(zs) + max(zs) + 1) / 2)


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = K.ward()
    wa, ia, sa = form_a(wd)
    wb, ib, sb = form_b(wd)
    wb2, ib2, sb2 = form_b2(wd)
    if not CURRENT:
        forms_sheet(wd, wa, wb, wb2)
    context(wd)
    for n, s in (('A', sa), ('B', sb), ('B2', sb2)):
        print(n, s)


if __name__ == '__main__':
    main()
