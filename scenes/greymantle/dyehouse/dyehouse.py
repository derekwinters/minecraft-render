"""Dyehouse (Färgargården): renders.

    python -m blockrender scenes/greymantle/dyehouse/dyehouse.py

    out/dyehouse_iso_front.png        iso from the front-west: the gable door, the 16 banners, the yard
    out/dyehouse_iso_rear.png         iso from the back-east: the clearance side (toward the curtain)
    out/dyehouse_front.png            front elevation with rulers (in-game Y), the vault below grade
    out/dyehouse_plan_cellar.png      vault plan: the two standard chunk vaults, every colour column
    out/dyehouse_plan_hoppers.png     the hopper lines from the deposit barrels to the copper chests
    out/dyehouse_plan_ground.png      ground plan: dye room, textile room, the 8 deposit barrels
    out/dyehouse_plan_loft.png        loft plan: carpets, beds and banners in colour columns
    out/dyehouse_cutaway_cellar.png   the two vaults in 3D, everything above taken off
    out/dyehouse_cutaway_ground.png   the dye room and textile room in 3D, loft taken off
    out/dyehouse_cutaway_loft.png     the loft in 3D, roof taken off
    out/dyehouse_section.png          long section at x 4 (building, yard, both vaults and the hall)

All dimensions are the named constants in dyehouse_kit.py and the vault kit (USER / PLAN / MODEL /
COUNT / ESTIMATE). The module frame is drawn as the library draws it: x (east) to the right
looking into the building (+z, south), which is mirrored left-right against the game.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dyehouse_kit as K                             # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC = 36, 44, 46, 40, 52   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.3)

w, info = K.build()
G, C, F = K.GROUND, K.CELLAR, K.LOFT
X1, B1 = K.W - 1, K.DB - 1
AX0, AX1, AZ0, AZ1 = K.chunk_area()
S = K.storage_counts(info)
V0, V1 = info['vaults']
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
foot = (f'{K.W} x {K.DB} on plot (2, 1) of Färgargården (ward x {K.WARD_X0}..{K.WARD_X0 + X1}, '
        f'z {K.WARD_Z0}..{K.WARD_Z0 + B1}), {K.WALL_CLEARANCE} clear of the east curtain; roof flush;\n'
        'the cellar: the full chunks of plots (2, 1) and (2, 2), a standard vault in each, joined by their hall; '
        'plot (2, 2) free above ground')
sub = (f'{foot}. Vaults y={C} ({S["cellar_double"]} double chests, {S["copper"]} copper chests + golems), '
       f'ground y={G} (dye room + textile room),\nloft y={F} ({S["loft_single"]} single chests); '
       'module frame, design y = in-game Y; sizes ESTIMATE except the plot, clearance and vault rules')


def col_text(k, bay):
    cols = [c for c in info['columns'] if c['vault'] == k and c['bay'] == bay]
    if cols[0]['key'] == 'inputs':
        rows = [ch['label'] for ch in info['cellar_chests'] if ch['vault'] == k and ch['bay'] == bay]
        return 'inputs: ' + ', '.join(r for r in rows if r != 'Spare') + \
            (' + 2 spare' if 'Spare' in rows else '')
    return ', '.join(K.nice(c['key']) for c in cols)


def col_pt(k, bay, i=0, y=None):
    cl = [c for c in info['columns'] if c['vault'] == k and c['bay'] == bay][i]
    (x0, z0), (x1, z1) = cl['cells']
    return ((x0 + x1) / 2 + 0.5, (C + 1.5) if y is None else y, (z0 + z1) / 2 + 0.5)


def cut(y0, y1, drop_front=False, box=None):
    """The build between y0 and y1; drop_front takes away the front (z <= 0) and west (x <= 0)
    walls above y0 so a front-left camera sees in; box (x0, x1, z0, z1) keeps only that area."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if not (y0 <= y <= y1):
            continue
        if box and not (box[0] <= x <= box[1] and box[2] <= z <= box[3]):
            continue
        if drop_front and (x <= 0 or z <= 0) and y >= y0 + 1 and y >= G - 1:
            continue
        out.blocks[(x, y, z)] = b
    return out


def vault_cut(y1):
    """Both vaults up to y1, the front hall rows and west ring dropped above the floor."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if y > y1:
            continue
        if (x <= AX0 + 1 or z <= AZ0 + 1) and y > C - 1:
            continue
        out.blocks[(x, y, z)] = b
    return out


def feed_world():
    """The vault ceiling slab and everything under it, plus the hoppers at g-1 and the deposit
    barrels: a top view shows every line."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if y <= G - 2 or (y == G - 1 and b.name == 'hopper') or (y == G and b.name == 'barrel'
                                                                 and (x, z) in barrels):
            out.blocks[(x, y, z)] = b
    return out


barrels = {(f['barrel'][0], f['barrel'][2]) for f in info['feeds'].values()}


def main():
    os.makedirs(OUT, exist_ok=True)
    ground = {'y': (G - 1, None)}
    bn = info['banners']
    yard = (4.5, G, 21.5)
    # --- iso from the front-west ------------------------------------------------------
    render(w, iso('front-left', yaw=35, pitch=26), f'{OUT}/dyehouse_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Dyehouse (Färgargården): from the front-west, over the lane',
           note=sub,
           labels=[
               L('Gable roof of deepslate tiles, flush with the walls', (1.5, K.ROOF_Y0 + 1, 7), 'left'),
               L('Banners white .. yellow on the west wall (front to back)', (bn[0][0] + 0.5, K.BANNER_Y, bn[0][2] + 0.5), 'left'),
               L('Side door into the textile room', (-0.1, G + 1, K.SIDE_DOOR[1] + 0.5), 'left'),
               L('Plot (2, 2): free above ground, a vault below', yard, 'left'),
               L('Hatch: the (2, 2) vault\'s own stair, closed flush', (1.5, G, V1['hatch'][0][2] + 1), 'left'),
               L('Banners lime .. pink across the north gable', (bn[8][0] + 0.5, K.BANNER_Y, bn[8][2] + 0.5), 'right'),
               L(f'Polished-andesite band at the loft floor (y={F - 1})', (8, F - 0.5, 0), 'right'),
               L('Front door (north gable)', (K.DOOR_X[0] + 1, G + 1, 0), 'right'),
               L('Deposit barrel in the front wall (vault slot 5)', (7.5, G + 0.5, 0), 'right'),
           ])
    # --- iso from the back-east -------------------------------------------------------
    render(w, iso('back-right', yaw=35, pitch=30), f'{OUT}/dyehouse_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Dyehouse: from the back-east, the side toward the curtain', note=sub,
           labels=[
               L(f'East wall: {K.WALL_CLEARANCE} open blocks to the curtain (not drawn; it stands on x 12..15)',
                 (X1 + 1, G + 2, 6), 'right'),
               L('Grass clearance strip (x 10..11 here, ward x 44..45)', (X1 + 1.5, G, 16), 'left'),
               L('Deposit barrels in the back wall (four feed the (2, 2) vault)', (4.5, G + 0.5, B1 + 1), 'left'),
               L('Back gable: window in the gable head', (K.GABLE_WIN[0] + 1, K.ROOF_Y0 + 0.5, B1 + 1), 'left'),
               L('Plot (2, 2): free above ground', yard, 'right'),
               L('Chiseled quoins', (X1 + 1, G + 3, B1 + 1), 'right'),
           ])
    # --- front elevation, vault below grade -------------------------------------------
    render(w, ortho('front'), f'{OUT}/dyehouse_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (-1, 0)},
           title='Dyehouse: front elevation (north gable), the vault ring below grade',
           note=sub,
           labels=[
               L(f'Ridge cap y={K.ROOF_Y0 + K.RIDGE_ROWS}', (5, K.ROOF_Y0 + K.RIDGE_ROWS + 0.5, 0), 'left'),
               L(f'Roof from y={K.ROOF_Y0}, flush (no eave)', (0.5, K.ROOF_Y0 + 0.5, 0), 'left'),
               L('Banners lime .. pink on the gable', (1.5, K.BANNER_Y, -1), 'left'),
               L(f'Ground floor, walking y={G}', (3, G + 1, 0), 'left'),
               L(f'Grade (y={G - 1})', (-1, G - 0.5, -1), 'left'),
               L(f'Vault ring down to y={G - 9} (the dig)', (-0.5, G - 8, -1), 'left'),
               L('Gable-head window', (K.GABLE_WIN[1] + 0.5, K.ROOF_Y0 + 0.5, 0), 'right'),
               L('Front door, 2 wide', (K.DOOR_X[1] + 0.5, G + 1, 0), 'right'),
               L('Deposit barrel (slot 5)', (7.5, G + 0.5, 0), 'right'),
               L(f'Vault walk y={C}', (6.5, C + 0.5, -1), 'right'),
               L('Ring under the curtain (x 12)', (12.5, C + 2, -1), 'right'),
           ])
    # --- vault plan -------------------------------------------------------------------
    cb = V0['coppers']
    labs = [
        L('(2, 1) C: ' + col_text(0, 'C'), col_pt(0, 'C', 0), 'left'),
        L('(2, 1) D, core face: ' + col_text(0, 'D'), col_pt(0, 'D', 0), 'left'),
        L('(2, 1) B: ' + col_text(0, 'B'), col_pt(0, 'B', 2), 'left'),
        L('Joined hall, 2 wide, under the yard', (1.5, C, K.DB + 2), 'left'),
        L('(2, 2) C: ' + col_text(1, 'C'), col_pt(1, 'C', 0), 'left'),
        L('(2, 2) D: ' + col_text(1, 'D'), col_pt(1, 'D', 1), 'left'),
        L('(2, 2) B: ' + col_text(1, 'B'), col_pt(1, 'B', 2), 'left'),
        L('Stair from the textile room, iron door', (V0['door'][0] + 0.5, C + 1, V0['door'][1] + 0.5), 'left'),
        L('(2, 1) A: ' + col_text(0, 'A'), col_pt(0, 'A', 1), 'right'),
        L('Copper chest + golem (slot 1); 4 per vault', (cb[1]['slot'][0] + 0.5, C, cb[1]['slot'][1] + 0.5), 'right'),
        L('Sealed hall row under the curtain', (K.SEAL_X + 0.5, C + 2, 8), 'right'),
        L('(2, 2) A: ' + col_text(1, 'A'), col_pt(1, 'A', 1), 'right'),
        L('(2, 2) stair: up to the hatch in the yard', (V1['entry'][0] + 0.5, C + 1, V1['entry'][1] - 2), 'left'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_cellar.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 9, C + 1)}, ruler_vfmt=zfmt,
           title=f'Vault plan (cut at y={C + 2}): two standard chunk vaults, one column per colour',
           note=(f'Each colour column, top to bottom: dye, wool, concrete (double chests). (2, 1) white .. yellow, '
                 f'(2, 2) lime .. pink, round each room from the door (C, A, B), the inputs on the core face (D).\n'
                 f'{S["cellar_double"]} double chests: {S["dyes"]} dyes, {S["wool"]} wool, {S["concrete"]} concrete, '
                 f'{S["inputs"]} inputs, {S["spare"]} spare; {S["copper"]} copper chests + golems in wall slots 1, 3, 5, 13. '
                 f'Front at the bottom.\n{foot}'),
           labels=labs)
    fd = info['feeds']
    fl = lambda n: fd[n]                                                   # noqa: E731
    mid = lambda f, k=0.5: f['line'][int(len(f['line']) * k)]              # noqa: E731
    pt = lambda p: (p[0] + 0.5, p[1] + 1, p[2] + 0.5)                      # noqa: E731
    hl = [
        L('(2, 1) slots 13 / 3 / 5: barrels straight over their copper chests', pt(fl('(2, 1) slot 13')['chain'][1]), 'left'),
        L(f'(2, 2) slot 13: under the core wall ({len(fl("(2, 2) slot 13")["chain"])} hoppers)',
          pt(fl('(2, 2) slot 13')['line'][-3]), 'left'),
        L(f'(2, 2) slot 3: across the vault ceiling ({len(fl("(2, 2) slot 3")["chain"])} hoppers)',
          pt(mid(fl('(2, 2) slot 3'), 0.75)), 'left'),
        L('The lines cross the joined hall in its ceiling', pt(fl('(2, 2) slot 5')['line'][3]), 'left'),
        L(f'(2, 1) slot 1: under the east wall, 2 seen ({len(fl("(2, 1) slot 1")["chain"])} hoppers)',
          pt(fl('(2, 1) slot 1')['line'][-1]), 'right'),
        L(f'(2, 2) slot 5 ({len(fl("(2, 2) slot 5")["chain"])} hoppers)', pt(fl('(2, 2) slot 5')['line'][-1]), 'right'),
        L(f'(2, 2) slot 1: in the ring under the curtain ({len(fl("(2, 2) slot 1")["chain"])} hoppers)',
          pt(fl('(2, 2) slot 1')['line'][-3]), 'right'),
        L('Deposit barrels in the back and east walls', (5.5, G + 1, B1 + 0.5), 'right'),
    ]
    render(feed_world(), ortho('top'), f'{OUT}/dyehouse_plan_hoppers.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 9, G)}, ruler_vfmt=zfmt,
           title=f'Hopper lines (top of the vault ceiling, y={G - 2}): every deposit barrel in the building feeds its copper chest',
           note=(f'{S["deposits"]} barrels, {S["hoppers"]} hoppers, the longest {S["longest"]}. Lines run hidden under the '
                 'building walls, over pillars and core walls and inside the rings (the feed rule);\n'
                 f'{S["seen"]} hoppers show in a vault or hall ceiling (the open feed). Nothing shows above ground. '
                 f'Front at the bottom. {foot}'),
           labels=hl)
    gl = [
        L('Water cauldrons: dyeing leather', (1.5, G + 1, 2.5), 'left'),
        L('Vault stair opening + rail', (1.5, G, 5.5), 'left'),
        L('Deposit barrel beside the stair top (slot 13)', (2.5, G + 1, 7.5), 'left'),
        L('Side door from the west lane', (0.5, G, K.SIDE_DOOR[1] + 0.5), 'left'),
        L('Deposit barrels in the back wall (slot 3; (2, 2) 13, 3, 5)', (4.5, G + 1, B1 + 0.5), 'left'),
        L('Front door', (K.DOOR_X[0] + 1, G, 0.5), 'left'),
        L('Deposit barrel in the front wall (slot 5)', (7.5, G + 0.5, 0.5), 'right'),
        L('Crafting table, dye barrels at hand (2 high)', (8.5, G + 2, 2.5), 'right'),
        L('Partition with a 2-wide doorway', (K.ARCH_X[1] + 0.5, G + 1, K.PARTITION_Z + 0.5), 'right'),
        L('East-wall deposit barrels ((2, 1) 1; (2, 2) 1)', (9.5, G + 1, 9.5), 'right'),
        L('Looms and a crafting table', (5.5, G + 1, 7.5), 'right'),
        L('Ladder to the loft', (K.LADDER[0] + 0.5, G + 1, K.LADDER[1] + 0.5), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 1, G), 'z': (-1, B1 + 1), 'x': (-1, X1 + 1)}, ruler_vfmt=zfmt,
           title=f'Ground plan (cut at y={G + 1}, the wall barrels showing): dye room (front) and textile room, the golems\' drop room',
           note=(f'Barrels only on this floor (no plain chest within the golems\' reach); {S["deposits"]} deposit barrels, '
                 'one per copper chest in the two vaults.\n'
                 f'Front at the bottom. {foot}'),
           labels=gl)
    ll = [
        L('West wall: white .. brown (front to back)', (1.5, F + 3, 1.5), 'left'),
        L('Each column: carpet (top), bed, banner (single chests)', (1.5, F + 3, 5.5), 'left'),
        L('Island, west face: red, orange, yellow', (4.5, F + 3, 7.5), 'left'),
        L('Spruce-log pillars: no two singles side by side', (1.5, F + 3, 8), 'left'),
        L('East wall: lime .. light blue', (8.5, F + 3, 1.5), 'right'),
        L('Island, east face: blue .. pink', (5.5, F + 3, 7.5), 'right'),
        L('Ladder head', (K.LADDER[0] + 0.5, F + 1, K.LADDER[1] + 0.5), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_loft.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (F - 1, F + 2), 'z': (-1, B1 + 1)}, ruler_vfmt=zfmt,
           title=f'Loft plan (cut at y={F + 3}): carpets, beds and banners, one column per colour',
           note=(f'{S["loft_single"]} single chests ({S["carpets"]} carpets, {S["beds"]} beds, {S["banners"]} banners), 3 high, '
                 f'hand-sorted;\n12 rows over the cellar floor, out of the golems\' ~8-row search. Front at the bottom. {foot}'),
           labels=ll)
    # --- cutaways ----------------------------------------------------------------------
    render(vault_cut(G - 3), iso('front-left', yaw=35, pitch=50),
           f'{OUT}/dyehouse_cutaway_cellar.png', scale=SC_CUT, style=style,
           title='The two vaults: everything above the ceiling, the front hall and the west ring taken off', note=sub,
           labels=[
               L('(2, 1): white .. yellow, under the building', col_pt(0, 'C', 0, C + 1.5), 'left'),
               L('Stair up into the textile room', (V0['treads'][2][0] + 0.5, V0['treads'][2][1] + 0.5,
                                                    V0['treads'][2][2] + 0.5), 'left'),
               L('Iron door, polished-blackstone buttons', (V0['door'][0] + 0.5, C + 1, V0['door'][1] + 0.5), 'left'),
               L('Joined hall between the vaults', (7.5, C, K.DB + 1.5), 'left'),
               L('(2, 2): lime .. pink, under the yard', col_pt(1, 'C', 0, C + 1.5), 'left'),
               L('Copper chest and golem in a wall slot', (cb[1]['slot'][0] + 0.5, C, cb[1]['slot'][1] + 0.5), 'right'),
               L('Hopper column down a pillar to its copper chest', (7.5, C + 2.5, V1['coppers'][3]['slot'][1] + 0.5), 'right'),
               L('Sealed hall row under the curtain', (K.SEAL_X + 0.5, G - 2, 20.5), 'right'),
           ])
    render(cut(G - 2, F - 3, drop_front=True, box=(-1, X1 + 1, -1, B1 + 1)), iso('front-left', yaw=35, pitch=45),
           f'{OUT}/dyehouse_cutaway_ground.png', scale=SC_CUT, style=style,
           title='Dye room and textile room: loft, front and west walls taken off', note=sub,
           labels=[
               L('Water cauldrons (leather)', (1.5, G + 1, 2.5), 'left'),
               L('Vault stair opening, railed', (1.5, G - 0.5, 5.5), 'left'),
               L('Deposit barrels in the back wall', (3.5, G + 0.5, B1), 'left'),
               L('Dye barrels at hand', (8.5, G + 2, 2.5), 'right'),
               L('Partition, 2-wide doorway', (6.5, G + 2, K.PARTITION_Z + 0.5), 'right'),
               L('Looms', (4.5, G + 1, 7.5), 'right'),
               L('Ladder up to the loft', (K.LADDER[0] + 0.5, G + 2, K.LADDER[1] + 0.5), 'right'),
           ])
    render(cut(F - 2, K.WALL_TOP, drop_front=True, box=(-1, X1 + 1, -1, B1 + 1)), iso('front-left', yaw=35, pitch=45),
           f'{OUT}/dyehouse_cutaway_loft.png', scale=SC_CUT, style=style,
           title='The loft: roof, front and west walls taken off', note=sub,
           labels=[
               L('White: carpet, bed, banner (single chests)', (1.5, F + 2.5, 1.5), 'left'),
               L('Island down the middle, chests on both faces', (4.5, F + 2.5, 5.5), 'left'),
               L('Lime .. light blue down the east wall', (8.5, F + 2.5, 3.5), 'right'),
               L('Ladder head', (K.LADDER[0] + 0.5, F + 1, K.LADDER[1] + 0.5), 'right'),
           ])
    # --- long section at x 4 ----------------------------------------------------------
    xs = 4
    render(w, ortho('right'), f'{OUT}/dyehouse_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (AX0, xs)},
           title=f'Long section at x={xs}, looking west: the building, the yard, both vaults and their hall',
           note=(f'vaults y={C} (strip y={C - 1}, dug to y={G - 9}), ground y={G}, loft y={F}, roof y={K.ROOF_Y0}..'
                 f'{K.ROOF_Y0 + K.RIDGE_ROWS}; slabs 2 thick; the (2, 2) slot 3 line in the ceiling at y={G - 2};\n{foot}'),
           labels=[
               L('Loft: island chests', (xs, F + 1.5, 5.5), 'left'),
               L('Deposit barrel (2, 2) slot 3, back wall', (xs, G + 0.5, B1 + 0.5), 'left'),
               L('(2, 1) vault under the building', (xs, C + 3, 4.5), 'left'),
               L('Front hall (under the lane)', (xs, C + 0.5, AZ0 + 0.5), 'left'),
               L('Hopper line in the (2, 2) ceiling', (xs, G - 1.5, 21.5), 'right'),
               L('Joined hall under the yard', (xs, C + 0.5, K.DB + 1.5), 'right'),
               L('Plot (2, 2): free above ground', (xs, G - 0.5, 24.5), 'right'),
               L('Back hall (under the lane)', (xs, C + 0.5, AZ1 + 0.5), 'right'),
           ])


if __name__ == "__main__":
    main()
