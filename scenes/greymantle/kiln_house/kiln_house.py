"""Kiln house (Färgargården): renders.

    python -m blockrender scenes/greymantle/kiln_house/kiln_house.py

    out/kiln_house_iso_front.png       iso from the front-west: door, chimney stack
    out/kiln_house_iso_rear.png        iso from the back-east: the corner side (curtain and tower beyond)
    out/kiln_house_front.png           front elevation with rulers (in-game Y), both cellar levels below grade
    out/kiln_house_plan_ground.png     kiln room plan: the furnace bank, stock barrels, the ladder hatch
    out/kiln_house_plan_cellar_1.png   upper cellar plan: white..yellow columns + raw stock
    out/kiln_house_plan_cellar_2.png   lower cellar plan: lime..pink columns + raw stock
    out/kiln_house_cutaway_kiln.png    the kiln room in 3D, roof, front and west walls taken off
    out/kiln_house_cutaway_cellar.png  the two cellar levels in 3D, front and west walls taken off
    out/kiln_house_section.png         section across the building at z 6 through the bank and chimney

All dimensions are the named constants in kiln_house_kit.py. The module frame is drawn as the
library draws it: x (east) to the right looking into the building (+z, south), which is
mirrored left-right against the game.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kiln_house_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only)
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC = 60, 50, 80, 62, 54   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.3)

w, info = K.build()
G = K.GROUND
C1, C2 = K.LEVELS
X1, Z1 = K.W - 1, K.D - 1
S = K.storage_counts(info)
bank = info['bank']
yfmt = lambda y: f'y{y}'                          # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
foot = (f'{K.W} x {K.D} on plot (2, 3) of Färgargården (ward x {K.WARD_X0}..{K.WARD_X0 + X1}, '
        f'z {K.WARD_Z0}..{K.WARD_Z0 + Z1}):\n{K.WALL_CLEARANCE} clear of the east and back curtains and of the '
        'back-east corner tower; roof and chimney inside, cellar under the building')
sub = (f'{foot}.\nKiln room y={G} (6 furnaces), cellar levels y={C1} and y={C2}: {S["double"]} double chests by hand '
       f'({S["stained"]} stained glass, {S["terracotta"]} terracotta, {S["glazed"]} glazed, {S["raw"]} raw stock);\n'
       'module frame, design y = in-game Y; sizes ESTIMATE except the plot and clearance rules')


def col_pt(level, k, r=1):
    cols = [c for c in K.columns() if c['level'] == level]
    (x, z), (x2, z2) = cols[k]['cells']
    return ((x + x2) / 2 + 0.5, K.LEVELS[level] + r + 0.5, (z + z2) / 2 + 0.5)


def cut(y0, y1, drop_front=True):
    out = World()
    for (x, y, z), b in w.blocks.items():
        if not (y0 <= y <= y1):
            continue
        if drop_front and (x <= 0 or z <= 0) and y > y0:
            continue
        out.blocks[(x, y, z)] = b
    return out


def cellar_labels(level):
    cols = [c for c in K.columns() if c['level'] == level]
    out = []
    for k, cl in enumerate(cols):
        name = K.nice(cl['colour']) if cl['colour'] else 'raw: ' + ', '.join(cl['rows'][r] for r in (2, 1, 0))
        x = (cl['cells'][0][0] + cl['cells'][1][0]) / 2 + 0.5
        side = 'left' if x <= 5 else 'right'
        px, py, pz = col_pt(level, k, 2)
        z0 = cl['cells'][0][1]
        if z0 == 1:
            pz -= 0.35                    # front run: below the ladder's leader
        elif z0 == 6 and side == 'left':
            pz += 0.3 if x < 4 else -0.3  # back run, left side: the nearer column's leader on top
        out.append(L(f'{k + 1}. {name}', (px, py, pz), side))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    ground = {'y': (G - 1, None)}
    (cx0, cx1), (cz0, cz1), cy0, cy1 = K.CHIMNEY
    ga, gb = bank['groups']
    render(w, iso('front-left', yaw=35, pitch=26), f'{OUT}/kiln_house_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Kiln house (Färgargården): from the front-west', note=sub,
           labels=[
               L(f'Chimney stack in the back wall, to y={cy1 + 1}', (cx0 + 0.5, cy1, cz0 + 0.5), 'left'),
               L('Gable roof, ridge along x, flush with the walls', (3, K.ROOF_Y0 + 2, 2), 'left'),
               L('Iron-bar vent in the gable', (0, K.ROOF_Y0 + 0.5, 3.5), 'left'),
               L('West window', (0, G + 1.5, 3.5), 'left'),
               L('Front door, 2 wide', (K.DOOR_X[0] + 1, G + 1, 0), 'right'),
               L('Front windows', (7.5, G + 1.5, 0), 'right'),
               L('Chiseled quoins, cobblestone base course', (X1 + 1, G + 2, 0), 'right'),
           ])
    render(w, iso('back-right', yaw=35, pitch=30), f'{OUT}/kiln_house_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Kiln house: from the back-east, the side toward the corner', note=sub,
           labels=[
               L('Chimney stack: brick above the roof, stone-brick cap', (cx1 + 0.5, cy1 - 1, cz1 + 1), 'left'),
               L(f'Back wall: {K.WALL_CLEARANCE}+ open blocks to the back curtain and the corner tower (not drawn)',
                 (5, G + 2, Z1 + 1), 'left'),
               L(f'East wall: {K.WALL_CLEARANCE} open blocks to the east curtain (not drawn)', (X1 + 1, G + 2, 4), 'right'),
               L('Gable vent', (X1 + 1, K.ROOF_Y0 + 0.5, 4.5), 'right'),
           ])
    render(w, ortho('front'), f'{OUT}/kiln_house_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'z': (0, 0)},
           title='Kiln house: front elevation, both cellar levels below grade', note=sub,
           labels=[
               L(f'Chimney top y={cy1 + 1}', (cx0 + 1, cy1 + 1.5, cz0), 'left'),
               L(f'Ridge y={K.ROOF_Y0 + K.RIDGE_ROWS}', (1, K.ROOF_Y0 + K.RIDGE_ROWS + 0.5, 0), 'left'),
               L(f'Walls y={G}..{K.WALL_TOP}, roof from y={K.ROOF_Y0}', (0.5, K.WALL_TOP, 0), 'left'),
               L(f'Kiln room, walking y={G}', (2.5, G + 1, 0), 'left'),
               L(f'Grade (pad y={G - 1})', (0, G - 0.5, 0), 'left'),
               L(f'Cellar level 1, walking y={C1}', (0.5, C1 + 1, 0), 'left'),
               L(f'Cellar level 2, walking y={C2}', (0.5, C2 + 1, 0), 'left'),
               L('Door', (K.DOOR_X[1] + 0.5, G + 1, 0), 'right'),
               L(f'Width {K.W}: usable 12 less {K.WALL_CLEARANCE} clear', (X1 + 1, G + 3, 0), 'right'),
               L(f'Foundation ring to y={C2 - 2}', (X1 + 0.5, C2 - 1.5, 0), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/kiln_house_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 1, G + 1)}, ruler_vfmt=zfmt,
           title=f'Kiln room plan (cut at y={G + 2}): the furnace bank and stock',
           note=(f'6 furnaces in two groups of 3 ({bank["hoppers"]} hoppers), each group '
                 f'fed from an input barrel over a hopper line,\noutputs into barrels flush in the floor at each end; '
                 f'fuel by hand. Front (door) at the bottom. {foot}'),
           labels=[
               L('Ladder hatch down to both cellar levels', (K.LADDER[0] + 0.5, G - 1, K.LADDER[1] + 0.5), 'left'),
               L('Crafting table', (K.CRAFT[0] + 0.5, G + 1, K.CRAFT[1] + 0.5), 'left'),
               L('Wash cauldron', (1.5, G + 1, 5.5), 'left'),
               L('Output barrel A (glass, green dye), flush', (ga['outlet'][0] + 0.5, G, ga['outlet'][2] + 0.5), 'left'),
               L('Furnaces A: sand > glass, cactus > green dye', (3.5, G + 1, K.BANK_Z + 0.5), 'left'),
               L('Front door', (K.DOOR_X[0] + 1, G, 0.5), 'right'),
               L('Stock barrels: sand, red sand, clay (2 high)', (8.5, G + 2, 3), 'right'),
               L('Furnaces B: clay > terracotta, terracotta > glazed', (6.5, G + 1, K.BANK_Z + 0.5), 'right'),
               L('Output barrel B (terracotta, glazed), flush', (gb['outlet'][0] + 0.5, G, gb['outlet'][2] + 0.5), 'right'),
           ])
    for level, Cy, rng in ((0, C1, 'white .. yellow'), (1, C2, 'lime .. pink')):
        render(w, ortho('top'), f'{OUT}/kiln_house_plan_cellar_{level + 1}.png', scale=SC_PLAN, ruler=True,
               grid=True, style=style, clip={'y': (Cy - 2, Cy + 2)}, ruler_vfmt=zfmt,
               title=f'Cellar level {level + 1} plan (cut at y={Cy + 3}): {rng}, hand-sorted',
               note=('Each colour column, top to bottom: stained glass, terracotta, glazed terracotta (double chests, '
                     '3 high); corners solid;\nnumbered round the room from the ladder. Front at the bottom. ' + foot),
               labels=cellar_labels(level) + [
                   L('Ladder (step off east)', (K.LADDER[0] + 0.5, Cy + 1, K.LADDER[1] + 0.5), 'left')])
    render(cut(G - 2, K.WALL_TOP), iso('front-left', yaw=35, pitch=40), f'{OUT}/kiln_house_cutaway_kiln.png',
           scale=SC_CUT, style=style, title='The kiln room: roof, front and west walls taken off', note=sub,
           labels=[
               L('Input barrel, group A', (ga['input'][0] + 0.5, ga['input'][1] + 0.5, ga['input'][2] + 0.5), 'left'),
               L('Hopper line and down hoppers', (3.5, G + 2.5, K.BANK_Z + 0.5), 'left'),
               L('Furnaces (front to the room)', (2.5, G + 0.5, K.BANK_Z), 'left'),
               L('Ladder hatch', (K.LADDER[0] + 0.5, G - 0.5, K.LADDER[1] + 0.5), 'left'),
               L('Smoke hood over the bank', (6.5, G + 4.5, K.BANK_Z - 0.5), 'right'),
               L('Input barrel, group B', (gb['input'][0] + 0.5, gb['input'][1] + 0.5, gb['input'][2] + 0.5), 'right'),
               L('Stock barrels', (8.5, G + 1.5, 3.5), 'right'),
           ])
    render(cut(C2 - 2, G - 3), iso('front-left', yaw=35, pitch=35), f'{OUT}/kiln_house_cutaway_cellar.png',
           scale=SC_CUT * 0.8, style=style, title='The two cellar levels: front and west walls taken off', note=sub,
           labels=[
               L('Level 1: white .. yellow + sand, red sand, clay', col_pt(0, 4, 2), 'left'),
               L('Level 2: lime .. pink + glass, plain terracotta, fuel', col_pt(1, 4, 2), 'left'),
               L('Ladder shaft', (K.LADDER[0] + 0.5, C1 + 1, K.LADDER[1] + 0.5), 'left'),
               L('Stained glass (top), terracotta, glazed (bottom)', col_pt(0, 2, 2), 'right'),
               L('Solid corner', (8.5, C2 + 2, 6.5), 'right'),
           ])
    zs = K.BANK_Z
    render(w, ortho('front'), f'{OUT}/kiln_house_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (zs, K.D), 'y': (C2 - 2, None), 'x': (-1, K.W)},
           title=f'Section at z={zs} through the furnace bank and the chimney (looking toward the back)',
           note=sub,
           labels=[
               L(f'Chimney to y={cy1 + 1}', (cx0 + 0.5, cy1, zs), 'left'),
               L('Input barrel > hopper line > down hopper', (2.5, G + 2.5, zs), 'left'),
               L('Furnace', (2.5, G + 0.5, zs), 'left'),
               L('Output hoppers into the floor barrel', (1.5, G - 0.5, zs), 'left'),
               L('Back run, level 1 (brown, red, orange)', (3.5, C1 + 1.5, zs), 'left'),
               L('Back run, level 2 (green .. light blue)', (3.5, C2 + 1.5, zs), 'left'),
               L('Smoke hood', (6.5, G + 4.5, zs), 'right'),
               L('Furnace group B', (6.5, G + 0.5, zs), 'right'),
               L('Corner pillar', (8.5, C1 + 2, zs), 'right'),
           ])


if __name__ == "__main__":
    main()
