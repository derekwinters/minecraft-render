"""Färgargården, the dye ward (PROPOSAL): renders. The builders and every design constant are in
ward_dye_kit.py; the constants here only say what to show.

    python -m blockrender scenes/jarngard/ward_dye/ward_dye_scene.py

    out/ward_dye_plan.png        top view, north (the gate) at the bottom, east on the left, every part labelled
    out/ward_dye_iso_front.png   the ward from outside the gate (north-west)
    out/ward_dye_iso_back.png    the ward from the back (south-east): the Kiln house in its corner
    out/ward_dye_clearance.png   top view of the east column with the clearances to the curtain and tower
    out/ward_dye_pens.png        close-up: the sheep pens' front end, walkway, airlock gates

Every view is drawn world-true (castlekit/handed.py: the design frame mirrored in x).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                               # noqa: E402  (sets the import paths)
from blockrender import render, iso, ortho, Style      # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402

OUT = os.environ.get('OUT', 'out')
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
PLAN_SCALE = 22             # ESTIMATE (view only): px per block
ISO_SCALE = 18
CLEAR_SCALE = 30
PENS_SCALE = 40
GUIDE = (210, 60, 40)       # view only: clearance guide colour
# plan views only: plant sprites vanish seen from straight above, so the plans draw each
# dye plant as a flat carpet of its dye's colour (as the apothecary's plans)
STAND_IN = {'rose_bush': 'red_carpet', 'beetroots': 'red_carpet', 'sunflower': 'yellow_carpet',
            'peony': 'pink_carpet', 'lilac': 'magenta_carpet', 'cocoa': 'brown_carpet'}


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
    st = Style(label_size=LABEL_SIZE, label_gap=12, glow=0.3)
    rose = H.rose(wd.rose())
    tw = H.world(w)
    dye, kiln = cl['Dyehouse'], cl['Kiln house']
    under = {'y': (g - 2, None)}
    note = (f'PROPOSAL, not placed in the world yet. 3 x 4 plots of 16 x 16 (x 0..47, z 0..63), walking level Y 93; '
            f'curtain, corner towers and gatehouse: ward 1\'s earlier ring, from Mason files.\n'
            f'Rule (USER): buildings keep {K.WALL_CLEARANCE}+ open blocks to the curtain and towers. '
            f'Dyehouse x {dye["box"][0] + 1}..{dye["box"][1]}, z {dye["box"][2] + 1}..{dye["box"][3]} (gap {dye["gap"]}; banners overhang 1); '
            f'Kiln house x {kiln["box"][0]}..{kiln["box"][1]}, z {kiln["box"][2]}..{kiln["box"][3]} (gap {kiln["gap"]}); '
            f'sheep pen fences {cl["Sheep pens"]["gap"]} from the curtain, {cl["Sheep pens"]["gap_tower"]} from a tower.\n'
            f'Cellars: each building\'s full chunk(s), a standard vault; curtain and tower foundations go one row below the walking level, '
            f'the vault slab lies below them and the outer hall rows under the curtain are sealed.')
    gx0, gx1, gz0, gz1 = K.GARDEN
    walk = pg['walk']
    wrow, erow = pg['rows']
    gate_pt = (24, g, -6)
    dpt = (K.DYEHOUSE_AT[0] + 5, g + 14, K.DYEHOUSE_AT[1] + 6)
    ypt = (K.DYEHOUSE_AT[0] + 5, g, K.DYEHOUSE_AT[1] + 20)    # the yard on plot (2, 2)
    kpt = (K.KILN_AT[0] + 5, g + 10, K.KILN_AT[1] + 4)

    # -------------------------------------------------- plan
    strips = res['info']['strips']
    plan = [
        L('Kiln house: glass, terracotta, glazed, cactus > green dye; standard vault (30 double chests)',
          (K.KILN_AT[0] + 5, g + 12, K.KILN_AT[1] + 4), 'left'),
        L('Dyehouse (plot 2, 1): dye room, textile room, loft; two standard vaults (60 double chests)', dpt, 'left'),
        L('Plot (2, 2): free above ground (a Dyehouse vault below)', ypt, 'left'),
        L(f'Gap to the east curtain: {dye["gap"]} blocks of grass', (45, g, 26), 'left'),
        L('Composters (garden back edge)', (35, g + 1, K.COMPOSTERS[2] + 0.5), 'left'),
        L('Dye garden: spare strips (farmland)', (strips[9]['x'][0] + 1, g, 8.5), 'left'),
        L('Gate (front wall)', gate_pt, 'left'),
        L(f'Sheep pens: 16 colours, {K.PEN_IN_X} x {K.PEN_PITCH - 1} inside', (8, g + 1, pg['z_f'][4] + 2), 'right'),
        L(f'{K.WALK_W}-wide walkway; an airlock vestibule per 2 pens', ((walk[0] + walk[1] + 1) / 2, g, pg['z_f'][6] + 2), 'right'),
        L(f'Yellow pen, full size: {cl["Sheep pens"]["gap_tower"]} open block to the tower corner', (4.5, g + 0.5, pg['z_f'][-1] + 0.5), 'right'),
        L('Grass strip behind the pens', (24, g, pg['back_strip'][0] + 1.5), 'right'),
        L('Dye garden: 7 regrowing strips (rose bush .. cocoa)', (strips[2]['x'][0] + 1, g + 1, 8.5), 'right'),
        L('Gate path through the garden', ((K.GATE_PATH_X[0] + K.GATE_PATH_X[1] + 1) / 2, g, 10), 'right'),
    ]
    render(H.world(plan_world(w)), ortho('top'), f'{OUT}/ward_dye_plan.png', labels=plan, clip=under,
           title='Färgargården, the dye ward (proposal): top view, north (gate) at the bottom, east on the left',
           note=note + ('\nPens: west row (right in this view) white .. yellow, east row lime .. pink, front to back. '
                        'Strips 2 x 8: rose bush, beetroot, sunflower, peony, lilac, cactus, cocoa, then 5 spare\n'
                        '(plants drawn as flat carpets of their dye\'s colour).'),
           scale=PLAN_SCALE, style=st, compass=rose)

    # -------------------------------------------------- iso views
    iso_l = [
        L('Gatehouse (front wall, x 24)', (24, g + 16, -2), 'right'),
        L('Dye garden across the front row (behind the wall)', (18.5, g + 1, 9), 'right'),
        L('Sheep pens (two rows of 8)', (8, g + 1, 40), 'right'),
        L('Dyehouse: the 16 banners over the lane', (K.DYEHOUSE_AT[0] - 1, g + 8, K.DYEHOUSE_AT[1] + 6), 'left'),
        L('Kiln house: chimney', (K.KILN_AT[0] + 4.5, g + 13, K.KILN_AT[1] + 6.5), 'left'),
        L('Back-east corner tower', (48, g + 13, 64), 'left'),
    ]
    render(tw, iso('front-right'), f'{OUT}/ward_dye_iso_front.png', labels=iso_l, clip=under,
           title='Färgargården (proposal) from outside the gate (north-west)', note=note,
           scale=ISO_SCALE, style=st, compass=rose)
    back = [
        L(f'Kiln house: {kiln["gap"]} clear of the back-east tower and both curtains', kpt, 'left'),
        L('Back-east corner tower', (48, g + 14, 64), 'left'),
        L('Dyehouse, east wall: 2 clear of the curtain', (K.DYEHOUSE_AT[0] + 10, g + 6, K.DYEHOUSE_AT[1] + 6), 'right'),
        L('Back-west corner tower', (0, g + 14, 64), 'right'),
    ]
    render(tw, iso('back-left'), f'{OUT}/ward_dye_iso_back.png', labels=back, clip=under,
           title='Färgargården (proposal) from the back (south-east)', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- clearance close-up (east column)
    y = g + 30
    db, kb = dye['box'], kiln['box']
    guides = [
        (H.pt((db[1] + 1, y, 23.5)), H.pt((46, y, 23.5)), GUIDE),          # dyehouse -> east curtain
        (H.pt((kb[1] + 1, y, 53.5)), H.pt((46, y, 53.5)), GUIDE),          # kiln -> east curtain
        (H.pt((38.5, y, kb[3] + 1)), H.pt((38.5, y, 62)), GUIDE),          # kiln -> back curtain
        (H.pt((kb[1] + 1, y, kb[3] + 1)), H.pt((44, y, 60)), GUIDE),       # kiln corner -> tower corner
    ]
    cl_l = [
        L(f'Dyehouse east wall x {db[1]}: x 44..45 open, curtain from x 46', (44.5, g, 23.5), 'left'),
        L(f'Kiln house x {kb[0]}..{kb[1]}, z {kb[2]}..{kb[3]} (10 x 8)', (39, g + 8, 54), 'left'),
        L('Kiln to the back curtain (z 62): z 58..61 open', (38.5, g, 59.5), 'left'),
        L('Kiln corner to the tower corner (44, 60): 2 open diagonally', (44, g, 58.5), 'left'),
        L('East curtain, inner face x 46', (46.5, g + 6, 40), 'left'),
        L('Back-east corner tower x 44..51, z 60..67', (46, g + 10, 61), 'right'),
        L('Plot (2, 2): free above ground; a Dyehouse vault below', (38, g, 38), 'right'),
        L('Under the curtain: vault rings, outer hall rows sealed', (46.5, g + 10, 30), 'right'),
        L('Lane between the Dyehouse and the Kiln house (z 46..49)', (36, g, 47.5), 'right'),
    ]
    render(tw, ortho('top'), f'{OUT}/ward_dye_clearance.png', labels=cl_l, guides=guides,
           clip=H.clip({'x': (28, 53), 'z': (12, 68), 'y': (g - 2, None)}),
           title=f'Färgargården: the east column, {K.WALL_CLEARANCE}-block clearance to the curtain and the corner tower',
           note=('Red dashes: the open gap, measured from the building\'s outermost block (wall, roof, chimney) to the '
                 'curtain\'s inner face or the tower.\nRule: buildings keep open space round them, even in a corner, and never '
                 'touch the curtain or the corner towers. Clearance '
                 f'{K.WALL_CLEARANCE} = ESTIMATE.'),
           scale=CLEAR_SCALE, style=st, compass=rose)

    # -------------------------------------------------- pens close-up
    p0, p1 = wrow['pens'][0], wrow['pens'][1]
    pe = erow['pens'][0]
    v0 = pg['vestibules'][0]
    grass = res['info']['pen_grass']
    pl = [
        L(f'White pen: {K.PEN_IN_X} x {K.PEN_PITCH - 1} inside, {grass["white"]} grass, a water cauldron',
          ((p0['inside'][0] + p0['inside'][1]) / 2 - 2, g + 1, p0['inside'][2] + 1), 'right'),
        L(f'Airlock vestibule, {K.VESTIBULE[0]} x {K.VESTIBULE[1]} inside', (v0['cells'][1][0] + 0.5, g, v0['cells'][1][1] + 0.5), 'right'),
        L('Inner gates: one into each pen (white, light gray)', (v0['inner'][1][0] + 0.5, g + 0.5, v0['inner'][1][1] + 0.5), 'right'),
        L(f'West back fence x {K.PEN_X[0]}: {K.FENCE_CLEARANCE} open blocks to the curtain', (K.PEN_X[0] + 0.5, g + 0.5, K.PEN_Z[0] + 0.5), 'right'),
        L('Outer gate on the walkway fence', (v0['outer'][0] + 0.5, g + 0.5, v0['outer'][1] + 0.5), 'left'),
        L(f'{K.WALK_W}-wide walkway, open to the lane', ((walk[0] + walk[1] + 1) / 2, g, K.PEN_Z[0] + 1), 'left'),
        L('Lime pen (east row starts lime)', ((pe['inside'][0] + pe['inside'][1]) / 2, g + 1, pe['inside'][2] + 1), 'left'),
        L('Lantern on the walkway fence post', (erow['near'] + 0.5, g + 1.5, pg['z_f'][2] + 0.5), 'left'),
    ]
    render(tw, iso('front-right', pitch=50), f'{OUT}/ward_dye_pens.png', labels=pl,
           clip=H.clip({'x': (-3, 31), 'z': (14, 34), 'y': (g - 2, g + 3)}),
           title='Färgargården: the sheep pens\' front end, with the airlock gates (from the north-west)',
           note=('Each pair of pens shares a lock-style entrance, so one gate can be closed before the next is opened.\n'
                 'One vestibule per two neighbouring pens: outer gate from the walkway, close it, '
                 f'then the inner gate into either pen. Pens {K.PEN_IN_X} x {K.PEN_PITCH - 1} inside, '
                 f'fences x {K.PEN_X[0]}..{K.PEN_X[1]}, z {pg["z_f"][0]}..{pg["z_f"][-1]}, '
                 f'{K.FENCE_CLEARANCE} clear of the curtain.'),
           scale=PENS_SCALE, style=st, compass=rose)


if __name__ == '__main__':
    main()
