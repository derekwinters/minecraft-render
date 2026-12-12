"""Interiors of the larger kit modules: cutaways, plans, a section and the
worker-room comparison sheet. Builders: interiors_modules.py. Notes:
INTERIORS.md ("Larger modules", "Worker rooms").

    python -m blockrender scenes/modular-castle/interiors_modules_render.py

Writes into out/:
    interiors_gatehouse_cut.png, interiors_gatehouse_plans.png
    interiors_great_hall_cut.png, interiors_great_hall_plan.png,
    interiors_great_hall_section.png
    interiors_corner_tower_cut.png, interiors_interval_tower_cut.png,
    interiors_towers_plans.png
    interiors_chapel_cut.png, interiors_chapel_plans.png
    interiors_worker_rooms.png (+ the close-ups interiors_worker_<module>.png)
and prints the ladder / slab / walk / worker-room checks.

Sources: USER = 2-block floors, 16 x 16 cells. AGREED = 6-block storeys.
Shells = kit.py (catalogue thread); the armory = rooms.py (function rooms
thread). Every fit-out position is ESTIMATE (a proposal).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
import interiors_modules as M                # noqa: E402
import kit as K                              # noqa: E402
from interiors_tower_house import sheet      # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

G = 1                       # scene placement only: ground walking level
PAD = 3                     # ESTIMATE: grass margin round each module
CUT_PITCH = 22              # cutaway camera pitch (degrees)
HALL_YAW = 25               # great hall cut: look along the hall
CH_SCALE = 60               # px per block, both chapel cuts
GH_YAW = 22                 # gatehouse cut: look nearly square-on so the partitions
                            # beside the passage hide less of the guard rooms
GH_PITCH = 12               # ... and low, to see to the back of the ground rooms
GH_SCALE = 75               # px per block, both gatehouse cuts
GH_ROOF_UP = 5              # gatehouse cut: keep the hipped roof, drop the tower tops
CLOSE_PITCH = 34            # worker-room close-ups look down into the room
PLAN_CUT = 2                # plans cut at floor + 2
PLAN_SCALE = 70             # px per block on the plans
OUT = 'out/interiors'
STYLE = Style(label_size=22)
CLOSE_STYLE = Style(label_size=30)   # close-ups are shrunk onto the comparison sheet
SHEET_COLS = 3              # worker-room sheet: panels per row
PANEL_W = 1250              # worker-room sheet: panel width in px
GAP = 30
NOTE = ('Every floor 2 blocks thick (USER); storey 6 = slab 2 + clear 4 (AGREED). '
        'Shell = kit; fit-out is a proposal (ESTIMATE).')

PALETTE = dict(gatehouse='light', great_hall='light', corner_tower='light',
               interval_tower='light', chapel='dark')
TITLES = dict(gatehouse='Gatehouse (13 x 7 body)', great_hall='Great hall (13 x 8)',
              corner_tower='Corner tower (7 x 7, 2 storeys + deck)',
              interval_tower='Interval tower (5 x 6)',
              chapel='Chapel: nave 7 x 12 + octagonal bell tower 7 x 7')


def build(kind):
    probe = World()                                               # footprint probe
    M.BUILDERS[kind](probe, 0, 0, G, K.PALETTES[PALETTE[kind]])
    (x0, _, z0), (x1, _, z1) = probe.bounds()
    w = World()
    I.pad(w, x0 - PAD, x1 + PAD, z0 - PAD, z1 + PAD, G)
    info = M.BUILDERS[kind](w, 0, 0, G, K.PALETTES[PALETTE[kind]])
    return w, info


def auto(items):
    return [(t, p, 'auto') for t, p, _ in items]


def labels(items):
    return [L(t, p, s) for t, p, s in items]


def plan(w, info, name, F, clip_xz, items, title, cut=PLAN_CUT, ymin=None):
    x0, x1, z0, z1 = clip_xz
    path = f'{OUT}_{name}.png'
    clip = {'x': (x0, x1), 'z': (z0, z1), 'y': (F - 2 if ymin is None else ymin, F + cut)}
    render(w, ortho('top'), path, clip=clip, ruler=True, grid=True, labels=labels(items),
           title=title, style=STYLE, scale=PLAN_SCALE)
    return path


def cut(w, info, name, clip, items, title, cam='front-left', pitch=CUT_PITCH, scale=None,
        yaw=45):
    render(w, iso(cam, yaw=yaw, pitch=pitch), f'{OUT}_{name}.png', clip=clip, title=title,
           labels=labels(items), style=STYLE, min_long_side=2000, note=NOTE, scale=scale)


def closeup(w, info, wr, kind):
    """Close-up of a worker's room (no title: the sheet captions it)."""
    path = f'{OUT}_worker_{kind}.png'
    render(w, iso(wr['cam'], pitch=CLOSE_PITCH), path, clip=wr['clip'],
           labels=labels(auto(wr['labels'])), style=CLOSE_STYLE, min_long_side=1600)
    return path, f"{wr['name']} (floor +{wr['F'] - G})"


# ================================================================ modules
def gatehouse(report, closeups):
    w, info = build('gatehouse')
    pt, g, F = info['pt'], G, info['F']
    T = info['kit']['T']
    ys = (None, T + GH_ROOF_UP)                       # keep the hipped roof, drop the tower tops
    fr = ('Portcullis winch', 'Guardroom', 'Ladder to the armory')
    left = [lb for lb in info['labels'] if not lb[0].startswith(fr + ('Hatch',))]
    right = [lb for lb in info['labels'] if lb[0].startswith(fr)]
    cut(w, info, 'gatehouse_cut_fl', {'x': (2, None), 'z': (0, None), 'y': ys}, left,
        'From the front-left: gatekeeper (worker) room, gate passage, armory', yaw=GH_YAW,
        pitch=GH_PITCH, scale=GH_SCALE)
    cut(w, info, 'gatehouse_cut_fr', {'x': (None, 12), 'z': (0, None), 'y': ys}, right,
        'From the front-right: guardroom, winch, ladder to the armory', cam='front-right',
        yaw=GH_YAW, pitch=GH_PITCH, scale=GH_SCALE)
    sheet_full([(f'{OUT}_gatehouse_cut_fl.png', 'Left guard room = worker / gatekeeper room'),
                (f'{OUT}_gatehouse_cut_fr.png', 'Right guard room = guardroom + ladder')],
          f"{TITLES['gatehouse']}: cutaways, front wall, one side wall and the flanking "
          'towers removed', f'{OUT}_gatehouse_cut.png')
    box = (0, 16, -3, 6)
    ground = [("Worker's room (gatekeeper): bed", pt(2, g, 3.5), 'left'),
              ('Chest', pt(4, g, 4), 'left'), ('Barrel + candle', pt(3, g + 1, 4), 'left'),
              ('Crafting table', pt(2, g, 0), 'left'), ('Door to the passage', pt(5, g, 2), 'left'),
              ('Gate passage', pt(7, g - 1, 2), 'left'),
              ('Winch drum + chain', pt(10, g + 1, 0), 'right'), ('Lever', pt(10, g + 1, 1), 'right'),
              ('Weapon chests', pt(12, g, 0.5), 'right'), ('Stool', pt(12, g, 2), 'right'),
              ('Armour stand', pt(12, g + 1, 3), 'right'), ('Ladder up (hatch)', pt(11, g, 4), 'right'),
              ('Yard stair (function rooms)', pt(14, g + 2, 4), 'right')]
    upper = [('Armory (function rooms, unchanged)', pt(5, F, 2), 'left'),
             ('Weapon rack (item frames)', pt(2, F + 1, 3.5), 'left'),
             ('Wall-walk door', pt(1, F, 1.5), 'left'),
             ('Hatch: ladder from the guardroom', pt(11, F - 1, 4), 'right'),
             ('Wall-walk door ', pt(13, F, 1.5), 'right'),
             ('Armory door + yard stair landing', pt(13, F, 0), 'right')]
    p1 = plan(w, info, 'gatehouse_plan_ground', g, box, ground,
              'Gatehouse ground floor: guard rooms either side of the gate passage')
    p2 = plan(w, info, 'gatehouse_plan_upper', F, box, upper,
              f'Gatehouse upper floor +{F - G}: armory (rooms.py)')
    sheet([(p1, 'Ground floor (walk g)'), (p2, f'Upper floor (walk g+{F - G})')],
          'Gatehouse plans (front at the bottom; cut at floor +2)', f'{OUT}_gatehouse_plans.png')
    report += M.check(w, info)[0]
    closeups.append(closeup(w, info, info['workers'][0], 'gatehouse'))
    return info


def great_hall(report, closeups):
    w, info = build('great_hall')
    pt, g, F, top = info['pt'], G, info['F'], info['top']
    cut(w, info, 'great_hall_cut', {'x': (2, None), 'z': (2, None)}, info['labels'],
        f"{TITLES['great_hall']}: cutaway, front wall and door gable removed",
        yaw=HALL_YAW)
    box = (0, 14, 0, 9)
    ground = [('Door (west gable)', pt(1, g, 4.5), 'left'),
              ('Screens passage', pt(3, g - 1, 4.5), 'left'),
              ('Buttery: cask rack + chest', pt(2.5, g + 1, 2.5), 'left'),
              ('Pantry: barrels + chest', pt(3, g + 1, 6.5), 'left'),
              ('Ladder up to the gallery', pt(2, g, 7), 'left'),
              ('Screen', pt(4, g + 2, 7), 'left'),
              ('Long tables + benches', pt(7.5, g, 3), 'right'),
              ('Fireplace (flue to the x 4 stack)', pt(5, g, 7), 'right'),
              ('Fireplace', pt(10, g, 7), 'right'),
              ('High table on the dais', pt(11, g + 1, 4.5), 'right'),
              ('Dais (1 block)', pt(12, g, 2), 'right')]
    gallery = [("Worker's room: bed", pt(2, F, 3.5), 'left'),
               ('Crafting table', pt(2, F, 2), 'left'), ('Chest', pt(2, F, 5), 'left'),
               ('Barrel + candle', pt(2, F + 1, 6), 'left'),
               ('Ladder hatch', pt(2, F - 1, 7), 'left'),
               ("Minstrels' gallery rail", pt(4, F, 6), 'right'),
               ('Hall below (open to the roof)', pt(8, g, 4.5), 'right'),
               ('Chandeliers', pt(9, top - 3, 3), 'right')]
    p1 = plan(w, info, 'great_hall_plan_ground', g, box, ground,
              'Great hall ground floor (cut at floor +2)')
    p2 = plan(w, info, 'great_hall_plan_gallery', F, box, gallery,
              f'Great hall gallery level +{F - G} (cut at +{F - G + PLAN_CUT}; hall seen below)',
              ymin=g - 2)
    sheet([(p1, 'Ground floor (walk g)'), (p2, f'Gallery (walk g+{F - G}) over the hall')],
          'Great hall plans (front at the bottom)', f'{OUT}_great_hall_plan.png')
    # section across the end bay (cut at x 2, the gable removed), looking east
    sec = [("Worker's room: bed", pt(2, F + .5, 3.5), 'right'),
           ('Chest', pt(2, F + .5, 5), 'left'),
           ('Barrel + candle', pt(2, F + 1.2, 6), 'left'),
           ("Minstrels' gallery rail (x 4)", pt(4, F + .7, 7), 'left'),
           (f'2-block gallery slab (g+{F - 2 - G}, g+{F - 1 - G})', pt(2, F - 1.5, 5.5), 'left'),
           ('Ladder hatch: the only opening in the slab', pt(2, F - 1, 7), 'left'),
           ('Ladder against the gable', pt(2, g + 2.5, 7), 'right'),
           ('Screens passage (door at z 4..5)', pt(2, g + .5, 4.5), 'right'),
           ('Buttery: cask rack', pt(2, g + 1.5, 2), 'right'),
           ('Pantry chest + barrels', pt(3, g + .5, 6), 'right'),
           ('Hall beyond: chandeliers', pt(6, top - 2.6, 3), 'right'),
           ('Crafting table', pt(2, F + .5, 2), 'right')]
    render(w, ortho('left'), f'{OUT}_great_hall_section.png', clip={'x': (2, None)},
           ruler=True, grid=True, labels=labels(sec), style=STYLE, min_long_side=2000,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='height above the hall floor',
           title='Great hall: section across the end bay (cut at x 2, door gable removed), '
                 'looking east; front of the hall on the right')
    report += M.check(w, info)[0]
    closeups.append(closeup(w, info, info['workers'][0], 'great_hall'))
    return info


def towers(report, closeups):
    w, ci = build('corner_tower')
    x0, x1, z0, z1 = ci['box']
    cut(w, ci, 'corner_tower_cut', {'x': (None, x1 - 1), 'z': (None, z1 - 1)}, auto(ci['labels']),
        'Corner tower (7 x 7, 2 storeys + deck): cutaway from the ward, the two inner walls '
        '(with the walk doors) and the curtains removed', cam='back-right')
    pt, F = ci['pt'], ci['F']
    cb = (x0 - 1, x1 + 3, z0 - 1, z1 + 3)
    cg = [('Barrels (store)', pt(-3, G + 1, -2.5), 'left'), ('Chests', pt(-3, G, 0.5), 'left'),
          ('Hay', pt(-1, G, -3), 'right'), ('Ladder foot', pt(1, G, -3), 'right'),
          ('Ground door (lobby in the curtain)', pt(2, G, 1), 'right')]
    cu = [("Worker's bunk: bed", pt(-2.5, F, -3), 'left'), ('Chest', pt(-3, F, -1), 'left'),
          ('Barrel + candle', pt(-3, F + 1, 0), 'left'),
          ('Crafting table', pt(-1, F, -3), 'right'), ('Ladder to the deck', pt(1, F, -3), 'right'),
          ('Walk doors (curtain)', pt(2, F, 1.5), 'right')]
    p1 = plan(w, ci, 'corner_tower_plan_ground', G, cb, cg, 'Corner tower ground: store')
    p2 = plan(w, ci, 'corner_tower_plan_1', F, cb, cu,
              f"Corner tower storey 1 (+{F - G}): worker's bunk")
    report += M.check(w, ci)[0]
    closeups.append(closeup(w, ci, ci['workers'][0], 'corner_tower'))

    w, ii = build('interval_tower')
    x0, x1, z0, z1 = ii['box']
    cut(w, ii, 'interval_tower_cut', {'x': (None, x1 - 1), 'z': (None, z1 - 1)}, auto(ii['labels']),
        'Interval tower (5 x 6, 2 storeys + deck): cutaway from the ward, the inner wall and '
        'the right side wall removed', cam='back-right')
    pt, F = ii['pt'], ii['F']
    ib = (x0 - 2, x1 + 2, z0 - 1, z1 + 2)
    ig = [('Barrels', pt(15, G + 1, -2), 'left'), ('Chest', pt(15, G, -1), 'left'),
          ('Hay', pt(15, G, 0), 'left'), ('Ladder foot', pt(17, G, -2), 'right'),
          ('Ground door (ward side)', pt(16, G, 2), 'right')]
    iu = [("Worker's bunk: bed", pt(15, F, -1.5), 'left'), ('Barrel + candle', pt(15, F + 1, 0), 'left'),
          ('Chest', pt(16, F, -2), 'right'), ('Ladder to the deck', pt(17, F, -2), 'right'),
          ('Walk doors both sides', pt(18, F, 1.5), 'right')]
    p3 = plan(w, ii, 'interval_tower_plan_ground', G, ib, ig, 'Interval tower ground: store')
    p4 = plan(w, ii, 'interval_tower_plan_1', F, ib, iu,
              f"Interval tower storey 1 (+{F - G}): worker's bunk")
    sheet([(p1, 'Corner tower, ground'), (p2, f'Corner tower, +{F - G}'),
           (p3, 'Interval tower, ground'), (p4, f'Interval tower, +{F - G}')],
          'Wall towers: plans (field side at the bottom; cut at floor +2)',
          f'{OUT}_towers_plans.png')
    report += M.check(w, ii)[0]
    closeups.append(closeup(w, ii, ii['workers'][0], 'interval_tower'))


def chapel(report, closeups):
    w, info = build('chapel')
    pt, g, F, fb = info['pt'], G, info['F'], info['bell_floor']
    nave_l = [lb for lb in info['labels'] if lb[2] == 'left']
    tower_l = [lb for lb in info['labels'] if lb[2] == 'right']
    cut(w, info, 'chapel_cut_nave', {'x': (2, 7), 'z': (4, None), 'y': (None, g + 8)}, nave_l,
        'Nave from the front-left (front gable, west wall and roof removed)', scale=CH_SCALE)
    cut(w, info, 'chapel_cut_tower', {'x': (7, 13), 'z': (3, None)}, tower_l,
        'Bell tower from the front-right (front and east faces removed)', cam='front-right',
        scale=CH_SCALE)
    sheet_full([(f'{OUT}_chapel_cut_nave.png', 'Nave: altar, lectern, pews, aisle'),
                (f'{OUT}_chapel_cut_tower.png', "Bell tower: vestry, worker's cell, bell stage")],
               f"{TITLES['chapel']}: cutaways", f'{OUT}_chapel_cut.png')
    nb = (0, 15, 0, 15)
    tb = (7, 15, 0, 8)
    ground = [('Door (front gable)', pt(4, g, 3), 'left'), ('Centre aisle', pt(4, g - 1, 7), 'left'),
              ('Pews (spruce stairs)', pt(2.5, g, 8), 'left'),
              ('Altar step', pt(2, g, 12.5), 'left'), ('Altar + candles', pt(4, g + 1, 13), 'left'),
              ('Lectern', pt(5, g + 1, 12), 'right'),
              ('Door nave -> tower', pt(7.5, g, 4), 'right'),
              ('Vestry: chest', pt(13, g, 3), 'right'), ('Barrel', pt(13, g, 5), 'right'),
              ('Vestment stand + bench', pt(11.5, g + 1, 6), 'right'),
              ('Ladder foot', pt(10, g, 6), 'right')]
    cell = [("Worker's cell: bed", pt(9, F, 3.5), 'left'), ('Chest', pt(9, F, 5), 'left'),
            ('Ladder (on up)', pt(10, F, 6), 'left'),
            ('Crafting table', pt(13, F, 3), 'right'), ('Barrel + candle', pt(12, F + 1, 6), 'right'),
            ('Window', pt(11, F + 1, 1), 'right')]
    bell = [('Bell (hangs from the deck slab)', pt(11, fb + 1, 4), 'left'),
            ('Ladder arrives', pt(10, fb - 1, 6), 'left'),
            ('Bell-stage openings', pt(14, fb + 1, 4), 'right')]
    p1 = plan(w, info, 'chapel_plan_ground', g, nb, ground, 'Chapel ground: nave and vestry')
    p2 = plan(w, info, 'chapel_plan_cell', F, tb, cell, f"Bell tower +{F - G}: priest's / worker's cell")
    p3 = plan(w, info, 'chapel_plan_bell', fb, tb, bell, f'Bell tower +{fb - G}: bell stage',
              cut=3)
    sheet([(p1, 'Ground: nave + vestry'), (p2, f"Tower +{F - G}: worker's cell"),
           (p3, f'Tower +{fb - G}: bell stage')],
          'Chapel plans (front at the bottom)', f'{OUT}_chapel_plans.png')
    report += M.check(w, info)[0]
    closeups.append(closeup(w, info, info['workers'][0], 'chapel'))


def sheet_full(paths, title, out):
    """Panels side by side at full size (no scaling), captions above."""
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    cap_h, title_h = 64, 90
    W = sum(im.width for im in ims) + GAP * (len(ims) + 1)
    H = title_h + cap_h + max(im.height for im in ims) + 2 * GAP
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((GAP, GAP), title, font=font(44), fill=INK)
    x = GAP
    for im, (_, cap) in zip(ims, paths):
        d.text((x + 10, title_h + 10), cap, font=font(36), fill=INK)
        img.paste(im, (x, title_h + cap_h))
        x += im.width + GAP
    img.save(out)
    print(f'wrote {out}  {W}x{H}')


# ================================================================ comparison sheet
def worker_sheet(closeups):
    ims = [Image.open(p).convert('RGB') for p, _ in closeups]
    ims = [im.resize((PANEL_W, int(im.height * PANEL_W / im.width)), Image.LANCZOS) for im in ims]
    rows = [ims[i:i + SHEET_COLS] for i in range(0, len(ims), SHEET_COLS)]
    caps = [c for _, c in closeups]
    cap_h, title_h = 64, 150
    row_h = [max(im.height for im in r) + cap_h for r in rows]
    W = SHEET_COLS * PANEL_W + (SHEET_COLS + 1) * GAP
    H = title_h + sum(row_h) + GAP * (len(rows) + 1)
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((GAP, GAP), "Worker's rooms: every larger building has one (bed, chest, "
                       "crafting table or barrel, candle or lantern)", font=font(42), fill=INK)
    d.text((GAP, GAP + 60), 'Sleep in any of them to set your spawn. Close-up cutaways, '
                            'ceiling slab removed. Proposal (ESTIMATE).',
           font=font(30, bold=False), fill=INK)
    y, k = title_h, 0
    for r, rh in zip(rows, row_h):
        x = GAP + (W - 2 * GAP - len(r) * PANEL_W - (len(r) - 1) * GAP) // 2
        for im in r:
            d.text((x + 10, y + 12), caps[k], font=font(34), fill=INK)
            img.paste(im, (x, y + cap_h))
            x += PANEL_W + GAP
            k += 1
        y += rh + GAP
    img.save(f'{OUT}_worker_rooms.png')
    print(f'wrote {OUT}_worker_rooms.png  {W}x{H}')


def main():
    report, closeups = ['Ladder / slab / walk / worker-room checks (interiors_modules.check):'], []
    only = os.environ.get('ONLY')          # e.g. ONLY=chapel renders one module, no sheet
    for fn in (gatehouse, great_hall, towers, chapel):
        if not only or only == fn.__name__:
            fn(report, closeups)
    if not only:
        worker_sheet(closeups)
    print('\n'.join(report))
    fails = [l for l in report if 'RESULT: FAIL' in l]
    print('OVERALL: ' + ('PASS' if not fails else f'FAIL ({len(fails)} modules)'))
    if fails:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
