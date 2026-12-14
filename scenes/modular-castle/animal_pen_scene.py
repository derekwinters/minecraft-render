"""Animal pens (option A, 3D) renders from the ward tooling: two isometric views (from the gate side and
from the back), front elevation, top plan, a section through the chicken coop and a close-up of an
airlock and the coop.

    python -m blockrender scenes/modular-castle/animal_pen_scene.py

    out/animal_pen_iso_gate.png     from the gate (north) side
    out/animal_pen_iso_back.png     from the back (south) side
    out/animal_pen_front.png        front elevation, looking south from the gate
    out/animal_pen_top.png          top plan
    out/animal_pen_coop_section.png section through the chicken coop (row of the pop hole)
    out/animal_pen_closeup.png      close-up of the first airlock and the coop

If the folder PROJECT_DIR exists the PNGs are copied there too (it is a network mount; not searched).
All dimensions come from the form (castlekit/forms/animal_farm_pens.py) and the plan files; the
constants here only say what to show. Local (lx, y, lz) = module frame; labels use P() to reach the ward.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                                    # noqa: E402
import animal_pen_export as AE                                # noqa: E402
import animal_pen_common as C                                 # noqa: E402

OUT = os.environ.get('OUT', 'out')
PROJECT_DIR = '/mnt/project-files/modular-castle/3d/animal-pen/'   # USER: where the renders go
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
ISO_SCALE = 44              # ESTIMATE (view only): px per block, whole-plot isometric views
CLOSE_SCALE = 90            # ESTIMATE (view only): px per block, close-up and section
ELEV_SCALE = 70             # ESTIMATE (view only): px per block, elevation
PLAN_SCALE = 40             # ESTIMATE (view only): px per block, top plan
YAW = 35                    # ESTIMATE (view only): camera turn
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # design frame = world frame (ward faces north)


def build():
    wd = Ward(AE.WARD)
    w, mine, ctx, info, b = AE.build(wd)
    x0, _, z0, _ = wd.module_box(AE.BID)
    return wd, AE.sub(w, mine, entities=True), AE.sub(w, mine | ctx, entities=True), info, (x0, wd.g, z0)


def main():
    os.makedirs(OUT, exist_ok=True)
    wd, w, wc, info, (ox, g, oz) = build()     # w: the pens + pad layer; wc: the same plus the curtain beside it
    P = lambda lx, y, lz: (ox + lx, g + y, oz + lz)                            # noqa: E731
    X = lambda lx: wd.xz(ox + lx, oz)[0]       # local -> world X
    DX = lambda v_: wd.xz(v_, oz)[0]            # design x -> world X (rulers)
    DZ = lambda v_: wd.xz(ox, v_)[1]            # design z -> world Z (rulers)
    Z = lambda lz: wd.xz(ox, oz + lz)[1]                                       # noqa: E731
    pens = {p['key']: p for p in info['pens']}
    ck, sh, cw = pens['chicken'], pens['sheep'], pens['cow']
    coop = info['coop']
    cx0, cx1, cz0, cz1 = coop['box']
    zm = (cz0 + cz1) // 2
    st = Style(label_size=LABEL_SIZE, label_gap=14, glow=0.25)
    total = sum(p['n'] for p in info['pens'])
    note = (f'1 x 3 plot, chunks 165,-13..-11, X {X(0)}..{X(15)} Z {Z(0)}..{Z(47)}; walking level Y {wd.world()["walk_y"]}; '
            f'{total} animals ({ck["n"]} chickens, {sh["n"]} sheep, {cw["n"]} cows; stand-ins, not in the 3D files)')
    kw = dict(note=note, style=st, compass=ROSE)
    v = info['vest']

    def gate_labels(side='left'):
        return [
            L('Main gate: 2-wide oak gate between stone brick piers', P(8, 1, C.FENCE_N_Z), 'left'),
            L('Second 2-wide gate (main-gate airlock)', P(C.AIRLOCK_X, 1, 3.5), 'right'),
            L('Service spot: trough, barrel, chest, composter, hay', P(11, 1, 3.5), 'left'),
            L('Chicken coop on stilts (12 chickens)', P(6, 5, 11), 'right'),
            L('Double-gate airlock, outer gate on the keeper spur', P(v[1]['outer'][0] + 0.5, 1, v[1]['outer'][1] + 0.5), 'right'),
            L('Sheep pen (29 sheep)', P(8, 1, 19), 'left'),
            L('Pergola: oak log posts and slab roof', P(5.5, 4, 23), 'right'),
            L('Cow pen: one continuous pen, one trough (32 cows)', P(8, 1, 36), 'left'),
            L('Keeper spur, 1 wide', P(2.5, 0, 30), 'right'),
            L('2-block gravel border, kept clear', P(14.5, 0, 20), 'left'),
        ]
    render(w, iso('front-right', yaw=YAW), f'{OUT}/animal_pen_iso_gate.png', labels=gate_labels(),
           title='Animal pens: from the gate side', scale=ISO_SCALE, **kw)
    render(w, iso('back-left', yaw=YAW), f'{OUT}/animal_pen_iso_back.png',
           labels=[L('Corner tower notch (2 x 2) left empty', P(3, 0, 45), 'left'),
                   L('Oak fence (1.5 collision height stops jumping)', P(8, 1, 45), 'right'),
                   L('Lanterns on the fence posts', P(13.5, 2, 45), 'left'),
                   L('Cow pen: one trough, no fence inside', P(11.5, 1, 26.5), 'right'),
                   L('Pergola (shade)', P(5, 4, 43), 'left'),
                   L('Chicken coop, raised spruce hen house', P(6, 5, 11), 'right'),
                   L('Curtain wall (south border)', P(8, 3, 47.5), 'right')],
           title='Animal pens: from the back', scale=ISO_SCALE, **kw)
    render(w, ortho('front'), f'{OUT}/animal_pen_front.png', labels=[
               L('Main gate between stone brick piers', P(8, 1, C.FENCE_N_Z), 'left'),
               L('Coop roof', P(6, 5.5, 11), 'right'),
               L('Pergola roofs', P(5.5, 3.5, 23), 'right'),
               L('Fence: single oak fence (1.5 collision stops jumping)', P(11, 1, 13), 'left')],
           title='Animal pens: front elevation (looking south from the gate)', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=DX, ruler_vmap=lambda y: y + wd.dy(),
           ruler_htitle='X (world)', ruler_vtitle='Y (world)', ruler_every=2, **kw)
    render(wc, ortho('top'), f'{OUT}/animal_pen_top.png', labels=[
               L('Chicken pen 9 x 7, coop (12)', P(8, 1, 9), 'left'),
               L('Sheep pen 9 x 11 (29)', P(8, 1, 19), 'left'),
               L('Cow pen 9 x 19, one trough (32)', P(8, 1, 35), 'left'),
               L('Airlock vestibules 2 x 1, one per pen', P(5, 1, sh['box'][2]), 'right'),
               L('Keeper spur 1 wide', P(2.5, 0, 30), 'right'),
               L('Entry lane 2 wide and service spot', P(9, 1, 3.5), 'right'),
               L('Border kept clear (gravel)', P(14.5, 0, 10), 'left'),
               L('Corner tower notch left empty', P(3, 0, 45), 'right')],
           title='Animal pens: top plan', scale=PLAN_SCALE, ruler=True,
           ruler_hmap=DX, ruler_vmap=DZ, ruler_htitle='world X', ruler_vtitle='world Z',
           ruler_every=2, **kw)
    # section through the coop at the pop-hole row, looking south
    xa, xb = ox + cx0 - 2, ox + 12
    render(w, ortho('front'), f'{OUT}/animal_pen_coop_section.png',
           clip={'z': (oz + zm, oz + zm), 'x': (xa, xb), 'y': (None, g + 7)},
           labels=[L('Spruce roof, stair gable with ridge slab', P(cx0 + 1, coop['roof_y'] + 1, zm), 'left'),
                   L('Hen house: spruce walls, pop hole on the east side', P(cx1, 2, zm), 'right'),
                   L('Raised spruce floor (oak log stilts at the corners, not in this cut)', P(cx0, 1, zm), 'left'),
                   L('Slab ramp: top slab then bottom slab', P(cx1 + 1.5, 0.5, zm), 'right'),
                   L('Perch', P(10.5, 0.5, zm), 'right')],
           title=f'Animal pens: section through the chicken coop (row Z {Z(zm)})', scale=CLOSE_SCALE, **kw)
    # close-up of the chicken pen: airlock and coop
    render(w, iso('front-left', yaw=YAW), f'{OUT}/animal_pen_closeup.png',
           clip={'x': (ox + 2, ox + 13), 'z': (oz + 4, oz + 13)},
           labels=[L('Outer gate onto the keeper spur', P(v[0]['outer'][0] + 0.5, 1, v[0]['outer'][1] + 0.5), 'left'),
                   L('Vestibule 2 x 1: close the outer gate before opening the inner', P(5, 1, v[0]['cells'][0][1] + 0.5), 'left'),
                   L('Inner gate, offset from the outer one', P(v[0]['inner'][0] + 0.5, 1, v[0]['inner'][1] + 0.5), 'left'),
                   L('Hen house on oak log stilts', P(6, 3, 11), 'right'),
                   L('Slab ramp to the pop hole', P(cx1 + 1.5, 1, zm), 'right'),
                   L('Nest-box hoppers feeding the egg chest', P(6, 1, coop['nest'][0][1]), 'left'),
                   L('Seed feeder: composter and barrel', P(11.5, 1, 12.5), 'right'),
                   L('Dust bath: gravel and coarse dirt', P(11.5, 0, 9.5), 'right'),
                   L('Water trough: 2 cauldrons', P(11.5, 1, 6.5), 'right')],
           title='Animal pens: airlock and chicken coop close-up', scale=CLOSE_SCALE, **kw)
    if os.path.isdir(PROJECT_DIR):
        for f in sorted(os.listdir(OUT)):
            if f.startswith('animal_pen_') and f.endswith('.png'):
                shutil.copy(os.path.join(OUT, f), PROJECT_DIR)


if __name__ == '__main__':
    main()
