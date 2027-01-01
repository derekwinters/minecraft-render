"""Färgargården, the dye ward (PROPOSAL): renders. The builders and every design constant are in
ward_dye_kit.py; the constants here only say what to show.

    python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py

    out/ward_dye_plan.png          top view as in game (the ward west of ward 1, USER): north at the
                                   bottom, east on the left (ward 1's plans), world X / Z rulers
    out/ward_dye_plan_design.png   the same view in the design frame: design x / z rulers
    out/ward_dye_iso_front.png     from the north-west: the closed front wall and the gate side
    out/ward_dye_iso_back.png      from the south-east: the pens on the back curtain, the plain shared wall
    out/ward_dye_clearance.png     top view of the middle row: the clearances to the curtain and the gate
    out/ward_dye_gate.png          the gate in the right side, from outside
    out/ward_dye_pens.png          close-up: the sheep pens, the paths and the airlock gates

The ward stands WEST of ward 1, sharing ward 1's west curtain (USER): world X = 2639 - x,
Z = -224 + z, so design +x is west and +z south: the 3D files place the design frame mirrored
(export_ward_dye.py). The library draws a frame as the world's (facing south, +x east on the
left), so every render here draws the design frame mirrored (castlekit/handed.py camera()):
the pictures show the ward as it stands in the world, as its 3D viewer does, with the Kiln
house and the Dyehouse mirrored from their own module pictures, as the ward builds them.
Label sides here are given for that drawing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                               # noqa: E402  (sets the import paths)
from blockrender import render, iso, ortho, Style      # noqa: E402
from blockrender import L as DL                        # noqa: E402  labels in the design frame (not mirrored)
from castlekit import handed as H                      # noqa: E402  (the frame placed mirrored)

OUT = os.environ.get('OUT', 'out')
WORLD_X0, WORLD_Z0 = K.WORLD_X0, K.WORLD_Z0   # the kit's: world X = 2639 - x, Z = -224 + z
_SIDE = {'left': 'right', 'right': 'left'}


def L(text, at, side='auto'):
    """A label in the design frame. The sides below were laid out for the design frame drawn
    straight; these views draw it mirrored (world-true), so the sides swap."""
    return DL(text, at, _SIDE.get(side, side))
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
PLAN_SCALE = 22             # ESTIMATE (view only): px per block
ISO_SCALE = 18
CLEAR_SCALE = 30
GATE_SCALE = 34
PENS_SCALE = 30
GUIDE = (210, 60, 40)       # view only: clearance guide colour
# plan views only: plant sprites vanish seen from straight above, so the plans draw each
# dye plant as a flat carpet of its dye's colour (as the apothecary's plans)
STAND_IN = {'beetroots': 'red_carpet', 'rose_bush': 'red_carpet', 'orange_tulip': 'orange_carpet', 'sunflower': 'yellow_carpet',
            'peony': 'pink_carpet', 'lilac': 'magenta_carpet', 'blue_orchid': 'light_blue_carpet', 'cornflower': 'blue_carpet',
            'lily_of_the_valley': 'white_carpet', 'cocoa': 'brown_carpet'}


def plan_world(w):
    from blockrender import World
    out = World()
    for p, b in w.blocks.items():
        if b.name in STAND_IN:
            if b.get('half') != 'upper':
                out.put(*p, STAND_IN[b.name])
        else:
            out.blocks[p] = b
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    res = K.build()
    w, wd, g = res['world'], res['wd'], res['g']
    cl = K.clearances(res)
    pg = res['info']['pens']
    gate = res['info']['gate']
    st = Style(label_size=LABEL_SIZE, label_gap=12, glow=0.3)
    rose = H.rose(wd.rose())   # the design frame's directions named for the ward west of ward 1 (+x west)
    tw = w
    dye, kiln, pen = cl['Dyehouse'], cl['Kiln house'], cl['Sheep pens']
    under = {'y': (g - 2, None)}
    gz = (gate[0][1], gate[-1][1])
    gx = (min(c[0] for c in gate), max(c[0] for c in gate))
    note = (f'PROPOSAL (layout v5, the pens as built in game). 3 x 4 plots of 16 x 16 (x 0..47, z 0..63), walking level Y 93; '
            f'curtain and corner towers: ward 1\'s railed ring (walk at g + 7, deepslate rail on diorite corbels), from a Mason file.\n'
            f'Gate (USER): a wall gate in the right side (x {gx[0]}..{gx[1]}), z {gz[0]}..{gz[1]}, on the lane. '
            f'Left side: the wall shared with ward 1, plain, to be taken down. '
            f'Rule (USER): buildings keep {K.WALL_CLEARANCE}+ open blocks to the curtain, the gate and the towers: '
            f'Kiln house x {kiln["box"][0]}..{kiln["box"][1]}, z {kiln["box"][2]}..{kiln["box"][3]} (gap {kiln["gap"]}); '
            f'Dyehouse x {dye["box"][0] + 1}..{dye["box"][1]}, z {dye["box"][2] + 1}..{dye["box"][3]} '
            f'(gap {dye["gap"]}, to the gate {dye["gate_gap"]}; banners overhang 1).\n'
            f'Pens (USER, as built): fences x {pen["box"][0]}..{pen["box"][1]} on both side curtains and the back curtain, '
            f'the back corner pens cut round the towers. Cellars: each building\'s full chunk(s), a standard vault; '
            f'the outer hall rows under the curtain are sealed.')
    kpt = (K.KILN_AT[0] + 5, g + 12, K.KILN_AT[1] + 4)
    dpt = (K.DYEHOUSE_AT[0] + 5, g + 14, K.DYEHOUSE_AT[1] + 6)
    ypt = (K.YARD[0] + 3, g, K.YARD[3] - 1.5)   # inside its fence, south of the Kiln house's row: the leader clears it
    gpt = (gx[1] + 1, g + 2, (gz[0] + gz[1] + 1) / 2)
    front, back = pg['rows']
    v0 = pg['vestibules'][0]
    strips = res['info']['strips']
    cut = [p for r in pg['rows'] for p in r['pens'] if p['cut']]

    # -------------------------------------------------- plans: world-true and design frame
    def plan_labels(Lf, flip=False):
        def side(t, at, sd):
            return Lf(t, at, {'left': 'right', 'right': 'left'}[sd] if flip else sd)
        return [
            side('Kiln house (plot 0, 1): glass, terracotta, glazed, green dye; one standard vault', kpt, 'right'),
            side('Apiary (plot 1, 1) over the Dyehouse\'s second vault; the hatch on its walk', ypt, 'right'),
            side('Dyehouse (plot 2, 1): dye room, textile room, loft; two vaults side by side', dpt, 'left'),
            side(f'Gate: wall gate in the right side, z {gz[0]}..{gz[1]}, on the lane', gpt, 'left'),
            side('Lane z 30..33: from the gate across the ward', (30, g, 31.5), 'left'),
            side('Front row: 8 pens, 4 x 9 inside, white .. yellow', (39, g + 1, 41), 'left'),
            side('4-wide path between the rows, wall to wall; locks open onto it', (36, g, 48.5), 'left'),
            side(f'Back row: lime .. pink, back fence on the back curtain; corner pens cut round the towers',
               (39, g + 1, 61), 'left'),
            side('Composters (garden back edge)', (35, g + 1, K.COMPOSTERS[2] + 0.5), 'left'),
            side(f'Dye garden: {len(strips) - len(K.DYE_PLANTS)} spare strips (farmland)', (strips[11]['x'][0] + 1, g, 8.5), 'left'),
            side('Shared wall: ward 1\'s west curtain, plain, to be taken down', (-1, g + 7, 33), 'right'),
            side('2-wide cross path, lane to the back curtain', (23.5, g, 41), 'right'),
            side('Back-left pen leans on the corner tower', (4.5, g + 1, 58.5), 'right'),
            side(f'Dye garden: {len(K.DYE_PLANTS)} strips, one per plant dye (beetroot .. cocoa)', (strips[3]['x'][0] + 1, g + 1, 8.5), 'right'),
            side('Front wall: closed, no gate', (12, g + 7, -1), 'right'),
        ]
    pw = plan_world(w)
    tail = ('\nPens: front row white .. yellow, back row lime .. pink, from x 0 to x 47. Strips 2 x 8, one per plant dye: beetroot, '
            'orange tulip, sunflower, peony, lilac, blue orchid, cornflower, lily of the valley, cactus, cocoa, then 4 spare (plants drawn as '
            'flat carpets of their dye\'s colour; small flowers in a checkerboard, every strip ringed by dirt path).\nBlue from cornflower (or lapis), black from squid; lime, cyan, purple and the grays are crafted.')
    render(pw, H.camera(ortho('top')), f'{OUT}/ward_dye_plan.png', labels=plan_labels(DL, flip=True), clip=under,
           title='Färgargården (proposal): top view as in game, west of ward 1: north at the bottom, east on the left',
           note=note + tail + (f'\nWorld X = {WORLD_X0} - design x, world Z = {WORLD_Z0} + design z (the rulers). '
                               'The shared wall on the left is ward 1\'s west curtain.'),
           ruler=True, ruler_every=4, ruler_major=8, ruler_hmap=lambda h: WORLD_X0 - h,
           ruler_vmap=lambda v: WORLD_Z0 + v, ruler_htitle='world X', ruler_vtitle='world Z',
           ruler_size=18, scale=PLAN_SCALE, style=st, compass=rose)
    render(pw, H.camera(ortho('top')), f'{OUT}/ward_dye_plan_design.png', labels=plan_labels(DL, flip=True), clip=under,
           title='Färgargården (proposal): the design frame (x to the right, z up), as the layout plans and the code count it',
           note=note + tail + ('\nThe design view: the same picture as the in-game top view (the ward west of ward 1), '
                               f'counted in design x and z. World X = {WORLD_X0} - x, world Z = {WORLD_Z0} + z.'),
           ruler=True, ruler_every=4, ruler_major=8, ruler_htitle='design x (blocks)', ruler_vtitle='design z (blocks)',
           ruler_size=22, scale=PLAN_SCALE, style=st)

    # -------------------------------------------------- iso views
    iso_l = [
        L('Gate: a 4 x 4 arched passage, nothing built up', (gx[1] + 1, g + 2, gz[1] + 0.5), 'left'),
        L('Dyehouse: 2 clear of the curtain and the gate', (K.DYEHOUSE_AT[0] + 10, g + 9, K.DYEHOUSE_AT[1] + 3), 'left'),
        L('Sheep pens: two rows the full width', (36, g + 1, 52), 'left'),
        L('Front wall: closed', (24, g + 8, -2), 'right'),
        L('Railed corner tower: diorite corbel ring, lantern posts', (48, g + 14, -5), 'left'),
        L('Dye garden across the front row', (18.5, g + 1, 9), 'right'),
        L('Kiln house: chimney', (K.KILN_AT[0] + 4.5, g + 13, K.KILN_AT[1] + 6.5), 'right'),
    ]
    render(tw, H.camera(iso('front-right')), f'{OUT}/ward_dye_iso_front.png', labels=iso_l, clip=under,
           title='Färgargården (proposal) from the north-west: the gate side (west)',
           note=note, scale=ISO_SCALE, style=st, compass=rose)
    back_l = [
        L('Shared wall: ward 1\'s west curtain, plain (no buttresses, posts or corbels)', (-2, g + 6, 30), 'left'),
        L('Back-left (south-east) corner tower: the corner pen cut round it', (0, g + 13, 64), 'right'),
        L('Back row: fences on the back curtain', (12, g + 1, 61), 'right'),
        L('Kiln house: 2 clear of the shared wall', (K.KILN_AT[0], g + 6, K.KILN_AT[1] + 4), 'left'),
        L('Cross path through both rows', (23.5, g, 56), 'right'),
        L('Back-right (south-west) corner tower', (48, g + 13, 64), 'right'),
    ]
    render(tw, H.camera(iso('back-left')), f'{OUT}/ward_dye_iso_back.png', labels=back_l, clip=under,
           title='Färgargården (proposal) from the south-east: the shared wall with ward 1 (east)',
           note=note, scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- clearance close-up (the middle row)
    y = g + 30
    db, kb = dye['box'], kiln['box']
    guides = [
        ((db[1] + 1, y, 24.5), (46, y, 24.5), GUIDE),                      # dyehouse -> gate-side (west) curtain
        ((db[1] + 1, y, db[3] + 1), (46, y, gz[0]), GUIDE),                # dyehouse corner -> gate
        ((kb[0], y, 21.5), (2, y, 21.5), GUIDE),                           # kiln -> shared (east) curtain
    ]
    cl_l = [
        L(f'Dyehouse west wall x {db[1]}: x 44..45 open, curtain from x 46', (44.5, g, 23.5), 'left'),
        L(f'Dyehouse corner to the gate (x 46, z {gz[0]}): 2 open diagonally', (44.5, g, 30), 'left'),
        L(f'Gate passage x {gx[0]}..{gx[1]}, z {gz[0]}..{gz[1]}', (47.5, g + 4, 31.5), 'left'),
        L('Lane z 30..33 from the gate', (38, g, 31.5), 'left'),
        L('Dyehouse (plot 2, 1)', (39, g + 14, 24), 'left'),
        L(f'Kiln house east wall x {kb[0]}: x 2..3 open, curtain to x 1', (3, g, 21.5), 'right'),
        L(f'Kiln house x {kb[0]}..{kb[1]}, z {kb[2]}..{kb[3]} (10 x 8)', (9, g + 10, 22), 'right'),
        L('Apiary (plot 1, 1): the hatch to the second vault is on its walk', ypt, 'right'),
        L('Shared wall: inner face x 1', (0.5, g + 6, 31), 'right'),
    ]
    render(tw, H.camera(ortho('top')), f'{OUT}/ward_dye_clearance.png', labels=cl_l, guides=guides,
           clip={'x': (-5, 52), 'z': (12, 37), 'y': (g - 2, None)},
           title=f'Färgargården: the middle row, {K.WALL_CLEARANCE}-block clearance to the curtain and the gate '
                 '(north at the bottom, east on the left)',
           note=('Red dashes: the open gap, measured from the building\'s outermost block (wall, roof, chimney) to the '
                 'curtain\'s inner face or the gate.\nRule: buildings keep open space round them and never touch the '
                 f'curtain, the gate or the corner towers. Clearance {K.WALL_CLEARANCE} = ESTIMATE.'),
           scale=CLEAR_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the gate
    gl = [
        L('Arch: polished diorite voussoirs, a chiseled keystone', (gx[1] + 1, g + 4.5, gz[0] + 2), 'left'),
        L('Passage: 4 wide, 4 high, the walk carried over it', (gx[1] + 1, g + 1, gz[0] + 1.5), 'left'),
        L('Fence gates: a row 2 in', (gx[1] - 1.5, g + 0.5, gz[0] + 0.5), 'left'),
        L('Torches either side, on the field face (the right one on the buttress)', (gx[1] + 2.5, g + 2.5, gz[1] + 1.5), 'right'),
        L('Walk at g + 7: deepslate rail and lantern posts on diorite corbels', (gx[1] + 1.5, g + 8.5, 24.5), 'left'),
        L('Face cleared below the corbels: no buttress or plinth in front', (gx[1] + 1, g + 6, gz[1] + 0.5), 'right'),
        L('Lane z 30..33 inside, from the gate across the ward', (44.5, g, 32), 'right'),
    ]
    render(tw, H.camera(iso('front-right', yaw=62, pitch=22)), f'{OUT}/ward_dye_gate.png', labels=gl,
           clip={'x': (44, 54), 'z': (20, 44), 'y': (g - 2, None)},
           title=f'Färgargården: the gate, a wall gate in the right side at z {gz[0]}..{gz[1]} (from outside, north-west)',
           note=(f'The mini gate\'s form B2 (scenes/greymantle/mini-gate): an arched passage straight through the 4-thick '
                 f'curtain, x {gx[0]}..{gx[1]}, z {gz[0]}..{gz[1]}, nothing built up, so the Dyehouse (2 clear) and the pens '
                 f'keep their clearance.\nA raised portcullis in its top row. Only the curtain stretch z 20..44 is drawn.'),
           scale=GATE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- pens close-up
    grass = res['info']['pen_grass']
    p0 = front['pens'][0]
    pl = [
        L(f'White pen: 4 x 9 inside, {grass["white"]} grass, a water cauldron', (p0['inside'][0] + 1.5, g + 1, p0['inside'][2] + 3), 'right'),
        L('Shared lock: outer gate on the path fence', (v0['outer'][0] + 0.5, g + 0.5, v0['outer'][1] + 0.5), 'right'),
        L(f'Lock: {K.VESTIBULE[0]} x {K.VESTIBULE[1]} inside, an inner gate into each pen', (v0['inner'][1][0] + 0.5, g + 0.5, v0['inner'][1][1] + 0.5), 'right'),
        L('End fence on the shared wall\'s inner face', (2.5, g + 0.5, 40), 'right'),
        L(f'{cut[0]["colour"].title()} pen: cut round the corner tower', (4.5, g + 1, 59), 'right'),
        L('4-wide path, wall to wall', (14, g, 48.5), 'left'),
        L('2-wide cross path, lane to the back curtain', (23.5, g, 54), 'left'),
        L('Back fence on the back curtain', (17, g + 0.5, 61.5), 'left'),
        L('Lantern on a plain post of the path fence', (12.5, g + 1.5, 46.5), 'left'),
    ]
    render(tw, H.camera(iso('front-left', pitch=50)), f'{OUT}/ward_dye_pens.png', labels=pl,
           clip={'x': (-5, 27), 'z': (32, 68), 'y': (g - 2, g + 3)},
           title='Färgargården: the east half of the sheep pens (the shared-wall side), as built, with the shared locks (from the north-east)',
           note=('Each pair of pens shares a lock-style entrance on the 4-wide path, so one gate can be closed before the '
                 'next is opened: outer gate, close it, then the inner gate into either pen.\n'
                 f'Pens 4 x 9 inside, fences x {pen["box"][0]}..{pen["box"][1]}, z {pen["box"][2]}..{pen["box"][3]} '
                 '(the front row z 36..46, the back row z 51..61); they touch the side and back curtains (USER, as built).'),
           scale=PENS_SCALE, style=st, compass=rose)


if __name__ == '__main__':
    main()
