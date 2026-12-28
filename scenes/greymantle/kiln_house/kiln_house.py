"""Kiln house (Färgargården): renders.

    python -m blockrender scenes/greymantle/kiln_house/kiln_house.py

    out/kiln_house_iso_front.png       iso from the front-west: door, chimney stack
    out/kiln_house_iso_rear.png        iso from the back-east: the corner side (curtain and tower beyond)
    out/kiln_house_front.png           front elevation with rulers (in-game Y), the vault below grade
    out/kiln_house_plan_ground.png     kiln room plan: the 2 furnaces and their hoppers, the barrel stacks, the vault stair
    out/kiln_house_plan_cellar.png     vault plan: the standard chunk vault, stained glass and terracotta
    out/kiln_house_plan_hoppers.png    the hopper lines from the deposit barrels to the copper chests
    out/kiln_house_cutaway_kiln.png    the kiln room in 3D, roof, front and east walls taken off
    out/kiln_house_cutaway_cellar.png  the vault in 3D, everything above the ceiling taken off
    out/kiln_house_section.png         section across the building at z 6 through the furnaces, chimney and vault

All dimensions are the named constants in kiln_house_kit.py and the vault kit. The module frame is
drawn as the library draws it: x (east) to the right looking into the building (+z, south), which
is mirrored left-right against the game.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kiln_house_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only)
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC = 52, 44, 56, 44, 50   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.3)

w, info = K.build()
G, C = K.GROUND, K.CELLAR
X1, Z1 = K.W - 1, K.D - 1
OX, OZ = K.CHUNK['origin']
CX1, CZ1 = OX + 15, OZ + 15
S = K.storage_counts(info)
M = info['vault']
FZ = K.FURNACES[0][1]
yfmt = lambda y: f'y{y}'                          # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
foot = (f'{K.W} x {K.D} on plot (2, 3) of Färgargården (ward x {K.WARD_X0}..{K.WARD_X0 + X1}, '
        f'z {K.WARD_Z0}..{K.WARD_Z0 + Z1}): {K.WALL_CLEARANCE} clear of the east and back curtains and of the '
        'back-east corner tower;\nthe cellar: the plot\'s full chunk, a standard vault, its outer hall rows sealed '
        'under the curtains and the tower')
sub = (f'{foot}.\nKiln room y={G} (2 furnaces, {S["room_barrels"]} barrels: {S["room_glazed"]} glazed, '
       f'{S["room_terracotta"]} terracotta, {S["raw"]} raw stock), vault y={C} ({S["double"]} double chests: '
       f'{S["stained"]} stained glass, {S["terracotta"]} terracotta; {S["copper"]} copper chests + golems);\n'
       'module frame, design y = in-game Y; sizes ESTIMATE except the plot, clearance and vault rules')


def col(i):
    return info['columns'][i]


def col_pt(i, y=None):
    (x0, z0), (x1, z1) = col(i)['cells']
    return ((x0 + x1) / 2 + 0.5, (C + 1.5) if y is None else y, (z0 + z1) / 2 + 0.5)


def col_text(i):
    out = []
    for kind in ('stained glass', 'terracotta'):
        rows = [c['label'][:-len(kind) - 1] for c in info['chests'] if c['column'] == i and c['label'].endswith(kind)]
        if rows:
            out.append(', '.join(rows) + ' ' + kind)
    return '; '.join(out)


def cut(y0, y1, drop_front=False, box=None, east=False):
    """drop_front takes away the front wall and the west wall (east=True: the east wall) above y0."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if not (y0 <= y <= y1):
            continue
        if box and not (box[0] <= x <= box[1] and box[2] <= z <= box[3]):
            continue
        if drop_front and ((x >= K.W - 1 if east else x <= 0) or z <= 0) and y > y0:
            continue
        out.blocks[(x, y, z)] = b
    return out


def vault_cut(y1):
    """The vault up to y1, the front hall row and the west ring dropped above the floor."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if y > y1:
            continue
        if (x <= OX + 1 or z <= OZ + 1) and y > C - 1:
            continue
        out.blocks[(x, y, z)] = b
    return out


barrels = {(f['barrel'][0], f['barrel'][2]) for f in info['feeds'].values()}


def feed_world():
    out = World()
    for (x, y, z), b in w.blocks.items():
        if y <= G - 2 or (y == G - 1 and b.name == 'hopper') or (y == G and b.name == 'barrel'
                                                                 and (x, z) in barrels):
            out.blocks[(x, y, z)] = b
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    ground = {'y': (G - 1, None)}
    (cx0, cx1), (cz0, cz1), cy0, cy1 = K.CHIMNEY
    cp = M['coppers']
    fd = info['feeds']
    render(w, iso('front-left', yaw=35, pitch=26), f'{OUT}/kiln_house_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Kiln house (Färgargården): from the front-west', note=sub,
           labels=[
               L(f'Chimney stack in the back wall, to y={cy1 + 1}', (cx0 + 0.5, cy1, cz0 + 0.5), 'left'),
               L('Gable roof, ridge along x, flush with the walls', (3, K.ROOF_Y0 + 2, 2), 'left'),
               L('Iron-bar vent in the gable', (0, K.ROOF_Y0 + 0.5, 3.5), 'left'),
               L('West window', (0, G + 1.5, 6.5), 'left'),
               L('Front door, 2 wide', (K.DOOR_X[0] + 1, G + 1, 0), 'right'),
               L('Front windows', (7.5, G + 1.5, 0), 'right'),
               L('Chiseled quoins, cobblestone base course', (X1 + 1, G + 2, 0), 'right'),
           ])
    render(w, iso('back-right', yaw=35, pitch=30), f'{OUT}/kiln_house_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Kiln house: from the back-east, the side toward the corner', note=sub,
           labels=[
               L('Chimney stack: brick above the roof, stone-brick cap', (cx1 + 0.5, cy1 - 1, cz1 + 1), 'left'),
               L(f'Back wall: {K.WALL_CLEARANCE}+ open blocks to the back curtain and the corner tower (not drawn)',
                 (5, G + 2, Z1 + 1), 'right'),
               L(f'East wall: {K.WALL_CLEARANCE} open blocks to the east curtain (not drawn)', (X1 + 1, G + 2, 4), 'left'),
               L('Gable vent', (X1 + 1, K.ROOF_Y0 + 0.5, 4.5), 'right'),
           ])
    render(w, ortho('front'), f'{OUT}/kiln_house_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'z': (OZ + 1, None)},
           title='Kiln house: front elevation, the vault ring below grade', note=sub,
           labels=[
               L(f'Chimney top y={cy1 + 1}', (cx0 + 1, cy1 + 1.5, cz0), 'left'),
               L(f'Ridge y={K.ROOF_Y0 + K.RIDGE_ROWS}', (1, K.ROOF_Y0 + K.RIDGE_ROWS + 0.5, 0), 'left'),
               L(f'Walls y={G}..{K.WALL_TOP}, roof from y={K.ROOF_Y0}', (0.5, K.WALL_TOP, 0), 'left'),
               L(f'Kiln room, walking y={G}', (2.5, G + 1, 0), 'left'),
               L(f'Grade (y={G - 1})', (OX, G - 0.5, OZ + 1), 'left'),
               L(f'Vault ring down to y={G - 9} (the dig)', (OX + 0.5, G - 8, OZ + 1), 'left'),
               L('Door', (K.DOOR_X[1] + 0.5, G + 1, 0), 'right'),
               L(f'Width {K.W}: usable 12 less {K.WALL_CLEARANCE} clear', (X1 + 1, G + 3, 0), 'right'),
               L(f'Vault walk y={C}', (6.5, C + 0.5, OZ + 1), 'right'),
               L(f'Ring under the east curtain (x {K.CURTAIN})', (K.CURTAIN + 0.5, C + 2, OZ + 1), 'right'),
           ])
    tops = {p for p, _ in K.TOP_HOPPERS}
    room = World()
    for p, b in w.blocks.items():                 # the floor level and the hoppers over the furnaces
        if G - 1 <= p[1] <= G or p in tops:
            room.blocks[p] = b
    render(room, ortho('top'), f'{OUT}/kiln_house_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'x': (-1, K.W), 'z': (-1, K.D)}, ruler_vfmt=zfmt,
           title=f'Kiln room plan (cut at y={G + 1}, the hoppers over the furnaces kept): 2 furnaces and their hoppers, the barrel stacks, the vault stair',
           note=(f'2 furnaces against the back wall, each with a hopper above (the items to smelt) and one on its outer '
                 f'side (the fuel), both loaded by hand; no output hopper, the furnaces emptied by hand.\n'
                 f'Barrel stacks: the {S["room_glazed"]} glazed terracotta 4 high on the west wall, the last '
                 f'{S["room_terracotta"]} terracotta 2 high, {S["raw"]} raw stock 3 high on the east wall. '
                 f'Front at the bottom.\n' + foot),
           labels=[
               L('Glazed terracotta, 4 high: white .. pink, front to back', (1.5, G + 1, 2.5), 'left'),
               L('Deposit barrel in the west wall (slot 5)', (0.5, G + 1, 5.5), 'left'),
               L('Deposit barrel in the back wall (slot 1)', (1.5, G + 1, 7.5), 'left'),
               L('Magenta and pink terracotta, 2 high', (2.5, G + 1, 6.5), 'left'),
               L('Front door', (K.DOOR_X[0] + 1, G, 0.5), 'left'),
               L('Vault stair opening + rail', (5.5, G, 1.5), 'right'),
               L('Deposit barrel at the stair top (slot 13)', (7.5, G + 1, 2.5), 'right'),
               L('Deposit barrel in the east wall (slot 3)', (9.5, G + 1, 1.5), 'right'),
               L('2 furnaces, a hopper above each (items to smelt)', (5, G + 2, FZ + 0.8), 'right'),
               L('Fuel hoppers on the outer sides, pointing in', (6.5, G + 1, FZ + 0.5), 'right'),
               L('Raw stock, 3 high: sand, red sand, clay / glass, terracotta, fuel', (8.5, G + 1, 6), 'right'),
               L('Crafting table', (K.CRAFT[0] + 0.5, G + 1, K.CRAFT[1] + 0.5), 'right'),
           ])
    labs = [
        L('Stair from the kiln room, iron door', (M['door'][0] + 0.5, C + 1, M['door'][1] + 0.5), 'left'),
        L('Copper chest + golem (slot 1); 4 in wall slots', (cp[1]['golem'][0] + 0.5, C, cp[1]['golem'][1] + 0.5), 'left'),
        L('Sealed hall rows under the curtains and the tower', (K.SEAL + 0.5, C + 2, 6), 'right'),
    ]
    labs += [L(f'{i + 1}. ' + col_text(i), col_pt(i), 'left' if col_pt(i)[0] < 6 else 'right')
             for i in range(len(info['columns']))]
    for lb in labs:                       # same-row anchors on the right: the farther east one on top
        if lb.side == 'right' and lb.at[2] == 11.5:
            lb.at = (lb.at[0], lb.at[1], 11.2 + lb.at[0] / 20)
    render(w, ortho('top'), f'{OUT}/kiln_house_plan_cellar.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 9, C + 1)}, ruler_vfmt=zfmt,
           title=f'Vault plan (cut at y={C + 2}): the standard chunk vault, stained glass then terracotta',
           note=(f'{S["double"]} double chests, 3 high, numbered round the room from the door (C, A, B, then the core '
                 f'face D): {S["stained"]} stained glass, then {S["terracotta"]} terracotta.\n'
                 f'The kit has no inner spine: {S["shortfall"]} terracotta colours (magenta, pink) and the glazed '
                 f'terracotta stand in barrels in the kiln room. Front at the bottom.\n{foot}'),
           labels=labs)
    pt = lambda p: (p[0] + 0.5, p[1] + 1, p[2] + 0.5)                      # noqa: E731
    f13, f5, f3, f1 = (fd[f'(2, 3) slot {n}'] for n in (13, 5, 3, 1))
    render(feed_world(), ortho('top'), f'{OUT}/kiln_house_plan_hoppers.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 9, G)}, ruler_vfmt=zfmt,
           title=f'Hopper lines (top of the vault ceiling, y={G - 2}): every deposit barrel in the kiln room',
           note=(f'{S["deposits"]} barrels, {S["hoppers"]} hoppers. Lines run hidden under the walls and over pillars '
                 f'and the ring (the feed rule); {S["seen"]} hoppers show in the vault ceiling (the open feed).\n'
                 f'Front at the bottom. {foot}'),
           labels=[
               L(f'Slot 13: straight down at the stair top ({len(f13["chain"])} hoppers)', pt(f13['chain'][1]), 'left'),
               L(f'Slot 5: under the west wall ({len(f5["chain"])})', pt(f5['line'][1]), 'left'),
               L(f'Slot 1: under the back wall, across the ceiling ({len(f1["chain"])})', pt(f1['line'][-2]), 'left'),
               L(f'Slot 3: under the east wall, into the ring ({len(f3["chain"])})', pt(f3['line'][-1]), 'right'),
           ])
    render(cut(G - 2, K.WALL_TOP, drop_front=True, box=(-1, K.W, -1, K.D), east=True),
           iso('front-right', yaw=35, pitch=40),
           f'{OUT}/kiln_house_cutaway_kiln.png', scale=SC_CUT * 1.3, style=style,
           title='The kiln room: roof, front and east walls taken off', note=sub,
           labels=[
               L('Glazed terracotta barrels, 4 high', (1.5, G + 3.5, 1.5), 'left'),
               L('Magenta and pink terracotta', (2.5, G + 1.5, FZ), 'left'),
               L('Brick chimney breast and smoke hood', (4.5, G + 3.5, FZ - 0.5), 'left'),
               L('Hopper above each furnace: the items to smelt', (4.5, G + 1.5, FZ), 'left'),
               L('Fuel hoppers on the outer sides', (3.5, G + 0.5, FZ), 'left'),
               L('2 furnaces, emptied by hand', (5.5, G + 0.5, FZ), 'right'),
               L('Raw stock barrels, 3 high', (8.5, G + 2.5, 5.5), 'right'),
               L('Crafting table', (K.CRAFT[0] + 0.5, G + 1, K.CRAFT[1] + 0.5), 'right'),
               L('Vault stair opening', (5.5, G - 0.5, 1.5), 'right'),
           ])
    render(vault_cut(G - 3), iso('front-left', yaw=35, pitch=50), f'{OUT}/kiln_house_cutaway_cellar.png',
           scale=SC_CUT, style=style,
           title='The vault: everything above the ceiling, the front hall and the west ring taken off', note=sub,
           labels=[
               L('Stair up into the kiln room', (4.5, C + 2.5, 1.5), 'left'),
               L('Iron door, polished-blackstone buttons', (M['door'][0] + 0.5, C + 1, M['door'][1] + 0.5), 'left'),
               L('Stained glass: C and A bays', col_pt(2, C + 2.5), 'left'),
               L('Terracotta: B bay and the core face', col_pt(6, C + 2.5), 'right'),
               L('Copper chest and golem in a wall slot', (cp[3]['slot'][0] + 0.5, C, cp[3]['slot'][1] + 0.5), 'right'),
               L('Sealed hall rows under the curtains', (K.SEAL + 0.5, G - 2, 10.5), 'right'),
           ])
    zs = FZ
    render(w, ortho('front'), f'{OUT}/kiln_house_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (zs, CZ1), 'y': (G - 9, None)},
           title=f'Section at z={zs} through the furnaces, the chimney and the vault (looking toward the back)',
           note=sub,
           labels=[
               L(f'Chimney to y={cy1 + 1}', (cx0 + 0.5, cy1, zs), 'left'),
               L('Magenta and pink terracotta, 2 high', (2.5, G + 1.5, zs), 'left'),
               L('Brick chimney breast', (4.5, G + 2.5, zs), 'left'),
               L('Hopper above each furnace (items to smelt)', (4.5, G + 1.5, zs), 'left'),
               L('Fuel hoppers, pointing into the furnaces', (3.5, G + 0.5, zs), 'left'),
               L(f'Vault, walking y={C}', (3.5, C + 0.5, zs), 'left'),
               L('2 furnaces, no output hopper', (5.5, G + 0.5, zs), 'right'),
               L('Raw stock barrels (east wall)', (8.5, G + 1.5, zs), 'right'),
               L('Terracotta column (B bay)', (11.5, C + 1.5, zs), 'right'),
               L(f'Sealed hall row under the curtain (x {K.SEAL})', (K.SEAL + 0.5, C + 1.5, zs), 'right'),
           ])


if __name__ == "__main__":
    main()
