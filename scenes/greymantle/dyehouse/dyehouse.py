"""Dyehouse (Färgargården): renders.

    python -m blockrender scenes/greymantle/dyehouse/dyehouse.py

    out/dyehouse_iso_front.png        iso from the front-west: the gable door, the 16 banners over the lane
    out/dyehouse_iso_rear.png         iso from the back-east: the clearance side (toward the curtain)
    out/dyehouse_front.png            front elevation with rulers (in-game Y), cellar drawn below grade
    out/dyehouse_plan_cellar.png      cellar plan: every bay, its copper chest, golem and colour columns
    out/dyehouse_plan_ground.png      ground plan: dye room, textile room, the 7 deposit barrels
    out/dyehouse_plan_loft.png        loft plan: carpets, beds and banners in colour columns
    out/dyehouse_cutaway_cellar.png   the golem cellar in 3D, ground floor taken off
    out/dyehouse_cutaway_ground.png   the dye room and textile room in 3D, loft taken off
    out/dyehouse_cutaway_loft.png     the loft in 3D, roof taken off
    out/dyehouse_section.png          long section at x 4 (building, cellar, the hopper lines under the yard)

All dimensions are the named constants in dyehouse_kit.py (USER / PLAN / MODEL / COUNT / ESTIMATE).
The module frame is drawn as the library draws it: x (east) to the right looking into the
building (+z, south), which is mirrored left-right against the game.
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
X1, Z1 = K.W - 1, K.D - 1
B1 = K.DB - 1
S = K.storage_counts(info)
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
foot = (f'{K.W} x {K.DB} on plot (2, 1) of Färgargården (ward x {K.WARD_X0}..{K.WARD_X0 + X1}, '
        f'z {K.WARD_Z0}..{K.WARD_Z0 + B1}), {K.WALL_CLEARANCE} clear of the east curtain; roof flush;\n'
        f'the cellar {K.W} x {K.D} under the building and the yard behind it (plot (2, 2), free above ground)')
sub = (f'{foot}. Cellar y={C} (golem room, {S["cellar_double"]} double chests, {S["copper"]} copper chests + golems), '
       f'ground y={G} (dye room + textile room),\nloft y={F} ({S["loft_single"]} single chests); '
       'module frame, design y = in-game Y; sizes ESTIMATE except the plot and clearance rules')


def bay_text(bay):
    b = info['bays'][bay]
    cols = [cl for cl in info['columns'] if cl['bay'] == bay]
    names = []
    for cl in cols:
        if cl['kind'] == 'colour':
            names.append(K.nice(cl['key']))
        else:
            names += [cl['rows'][y][0] for y in sorted(cl['rows'], reverse=True)]
    return f'{bay}: ' + ', '.join(names)


def col_pt(bay, k=1, y=None):
    cl = [c for c in info['columns'] if c['bay'] == bay][k]
    (x, z), _ = cl['cells']
    return (x + 0.5, (C + 1.5) if y is None else y, z + 1)


def cut(y0, y1, keep_walls=True, drop_front=False):
    """The building between y0 and y1; drop_front takes away the front (z 0) and west (x 0)
    walls so a front-left camera sees in."""
    out = World()
    for (x, y, z), b in w.blocks.items():
        if not (y0 <= y <= y1):
            continue
        if drop_front and (x <= 0 or z <= 0) and y >= y0 + 1:
            continue
        out.blocks[(x, y, z)] = b
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    ground = {'y': (G - 1, None)}
    bn = info['banners']
    house = {'y': (G - 1, None), 'z': (-1, B1 + 1)}
    # --- iso from the front-west ------------------------------------------------------
    render(w, iso('front-left', yaw=35, pitch=26), f'{OUT}/dyehouse_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Dyehouse (Färgargården): from the front-west, over the lane',
           note=sub,
           labels=[
               L('Gable roof of deepslate tiles, flush with the walls', (1.5, K.ROOF_Y0 + 1, 7), 'left'),
               L('Banners white .. yellow on the west wall (front to back)', (bn[0][0] + 0.5, K.BANNER_Y, bn[0][2] + 0.5), 'left'),
               L('Side door into the textile room', (-0.1, G + 1, K.SIDE_DOOR[1] + 0.5), 'left'),
               L('The yard over the cellar: free above ground', (4.5, G, 20), 'left'),
               L('Banners lime .. pink across the north gable', (bn[8][0] + 0.5, K.BANNER_Y, bn[8][2] + 0.5), 'right'),
               L(f'Polished-andesite band at the loft floor (y={F - 1})', (6, F - 0.5, 0), 'right'),
               L('Front door (north gable), cellar stair inside', (K.DOOR_X[0] + 1, G + 1, 0), 'right'),
               L('Dye room windows', (3, G + 1.5, 0), 'right'),
           ])
    # --- iso from the back-east -------------------------------------------------------
    render(w, iso('back-right', yaw=35, pitch=30), f'{OUT}/dyehouse_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Dyehouse: from the back-east, the side toward the curtain', note=sub,
           labels=[
               L(f'East wall: {K.WALL_CLEARANCE} open blocks to the curtain beyond (not drawn)', (X1 + 1, G + 2, 6), 'right'),
               L('Grass clearance strip (x 10..11 here, ward x 44..45)', (X1 + 1.5, G, 14), 'right'),
               L('Back gable: window in the gable head', (K.GABLE_WIN[0] + 1, K.ROOF_Y0 + 0.5, B1 + 1), 'left'),
               L('Yard over the cellar (plot (2, 2)): free above ground', (4.5, G, 20), 'left'),
               L('Chiseled quoins', (X1 + 1, G + 3, B1 + 1), 'left'),
           ])
    # --- front elevation, cellar below grade -----------------------------------------
    render(w, ortho('front'), f'{OUT}/dyehouse_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (-1, 0)},
           title='Dyehouse: front elevation (north gable), the cellar wall below grade',
           note=sub,
           labels=[
               L(f'Ridge cap y={K.ROOF_Y0 + K.RIDGE_ROWS}', (5, K.ROOF_Y0 + K.RIDGE_ROWS + 0.5, 0), 'left'),
               L(f'Roof from y={K.ROOF_Y0}, flush (no eave)', (0.5, K.ROOF_Y0 + 0.5, 0), 'left'),
               L('Banners lime .. pink on the gable', (1.5, K.BANNER_Y, -1), 'left'),
               L(f'Ground floor, walking y={G}', (3, G + 1, 0), 'left'),
               L(f'Grade (pad y={G - 1})', (0, G - 0.5, 0), 'left'),
               L(f'Cellar ring down to y={C - 3}', (0.5, C - 2, 0), 'left'),
               L('Gable-head window', (K.GABLE_WIN[1] + 0.5, K.ROOF_Y0 + 0.5, 0), 'right'),
               L('Front door, 2 wide', (K.DOOR_X[1] + 0.5, G + 1, 0), 'right'),
               L(f'Cellar walk y={C}', (8.5, C + 0.5, 0), 'right'),
               L(f'Width {K.W} = usable 12 less {K.WALL_CLEARANCE} clear', (X1 + 1, G + 3, 0), 'right'),
           ])
    # --- plans ------------------------------------------------------------------------
    cb = info['bays']
    labs = []
    for bay in ('W1', 'W2', 'W3'):
        labs.append(L(bay_text(bay), col_pt(bay), 'left'))
    for bay in ('E1', 'E2', 'E3'):
        labs.append(L(bay_text(bay), col_pt(bay), 'right'))
    labs += [
        L(bay_text('B') + ' (the inputs)', col_pt('B', 0), 'right'),
        L('Copper chest + golem per bay (W1 shown)', (cb['W1']['copper'][0] + 0.5, C + 1,
                                                    cb['W1']['copper'][2] + 0.5), 'left'),
        L('Sunken strip: the bottom chest row (concrete)', (2.5, C - 1, 13.5), 'left'),
        L('Pillar between bays', (1.5, C + 2, K.spacer_cells()[1][1] + 0.5), 'left'),
        L('Iron door, polished-blackstone buttons', (K.IRON_DOOR[0] + 0.5, C + 1, K.IRON_DOOR[1] + 0.5), 'left'),
        L('Stair down from the dye room (5 treads)', (4.5, C + 2, K.STAIR_V + 0.5), 'right'),
        L(f'Under the building (z 0..{B1}) | under the yard (z {K.DB}..{Z1})', (6.5, C, K.DB), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_cellar.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (C - 3, C + 1)}, ruler_vfmt=zfmt,
           title=f'Cellar plan (cut at y={C + 2}): the golem room, one column per colour',
           note=(f'Each column, top to bottom: dye, wool, concrete (double chests). West wall white..yellow, east wall '
                 f'lime..pink, front to back;\nthe inputs in colour order round W3, B and E3. '
                 f'{S["cellar_double"]} double chests: {S["dyes"]} dyes, {S["wool"]} wool, {S["concrete"]} concrete, '
                 f'{S["inputs"]} inputs, {S["spare"]} spare;\n{S["copper"]} bays, each a copper chest + golem fed '
                 f'from a deposit barrel in the building ({S["hoppers"]} hoppers). Front (door) at the bottom. {foot}'),
           labels=labs)
    lines = {'y': (C + 1, K.LINE_Y)}
    hl = [
        L('W1 / E1: straight down from the deposit (5 hoppers)', (3.5, K.LINE_Y, 8.5), 'left'),
        L('B line: back along the west strip to (4, 24)', (2.5, K.LINE_Y, 18.5), 'left'),
        L('W2 line to its copper chest (3, 15)', (3.5, K.LINE_Y, 12.5), 'left'),
        L('W3 line to (3, 22)', (4.5, K.LINE_Y, 20.5), 'left'),
        L('E3 line to (6, 22)', (5.5, K.LINE_Y, 20.5), 'right'),
        L('E2 line to its copper chest (6, 15)', (6.5, K.LINE_Y, 12.5), 'right'),
        L(f'Deposit row on the back wall of the building (z {K.DEPOSITS["W2"][1]})', (5.5, K.LINE_Y, 10.5), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_hoppers.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=lines, ruler_vfmt=zfmt,
           title=f'Hopper lines (cut at y={K.LINE_Y + 1}): every deposit barrel in the building feeds its own copper chest',
           note=(f'The lines run along the cellar ceiling at y={K.LINE_Y} (the cornice row, over head height), each hopper '
                 'pointing at the next;\nthe copper chests stay in front of their own bays. Nothing of them shows above '
                 f'ground. Front at the bottom. {foot}'),
           labels=hl)
    gl = [
        L('Water cauldrons: dyeing leather', (1.5, G + 1, 4.5), 'left'),
        L('Looms, crafting table (textile room)', (1.5, G + 1, 7.5), 'left'),
        L('Side door from the west lane', (0.5, G, K.SIDE_DOOR[1] + 0.5), 'left'),
        L('Deposit row: B, W2, W3, E3, E2', (4.5, G + 1, 10.5), 'left'),
        L('Cellar stair opening + rail', (4.5, G, 1.5), 'right'),
        L('Front door', (K.DOOR_X[0] + 1, G, 0.5), 'right'),
        L('Crafting table, dye barrels at hand (2 high)', (8.5, G + 2, 4.5), 'right'),
        L('Ladder to the loft', (K.LADDER[0] + 0.5, G + 1, K.LADDER[1] + 0.5), 'right'),
        L('Deposit barrels W1 / E1 (item frame on the lid)', (6.5, G + 1, 8.5), 'right'),
        L('Partition with a 2-wide doorway', (K.ARCH_X[1] + 0.5, G + 1, K.PARTITION_Z + 0.5), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/dyehouse_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip={'y': (G - 1, G + 2), 'z': (-1, B1 + 1)}, ruler_vfmt=zfmt,
           title=f'Ground plan (cut at y={G + 3}): dye room (front) and textile room, the golems\' drop room',
           note=('Barrels only on this floor (no plain chest within the golems\' reach); 7 deposit barrels, '
                 f'one per cellar bay.\nFront at the bottom. {foot}'),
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
    render(cut(C - 3, G - 3, drop_front=True), iso('front-left', yaw=35, pitch=40),
           f'{OUT}/dyehouse_cutaway_cellar.png', scale=SC_CUT, style=style,
           title='The golem cellar: ground floor and yard, front and west walls taken off', note=sub,
           labels=[
               L('W1: white, light gray, gray (dye / wool / concrete)', col_pt('W1', 0, C + 1.5), 'left'),
               L('W2: black, brown, red', col_pt('W2', 1, C + 1.5), 'left'),
               L('W3: orange, yellow + bone meal, ink sac, cocoa', col_pt('W3', 1, C + 1.5), 'left'),
               L('Iron door from the stair vestibule', (K.IRON_DOOR[0] + 0.5, C + 1, K.IRON_DOOR[1] + 0.5), 'left'),
               L('Hopper lines along the ceiling', (4.5, K.LINE_Y + 0.5, 16.5), 'right'),
               L('Copper chest (bay W1) and its golem', (3.5, C + 0.5, 8.5), 'right'),
               L('E1: lime, green, cyan', col_pt('E1', 1, C + 1.5), 'right'),
               L('E2: light blue, blue, purple', col_pt('E2', 1, C + 1.5), 'right'),
               L('B: rose bush .. lapis (the inputs)', col_pt('B', 1, C + 1.5), 'right'),
           ])
    render(cut(G - 2, F - 3, drop_front=True), iso('front-left', yaw=35, pitch=45),
           f'{OUT}/dyehouse_cutaway_ground.png', scale=SC_CUT, style=style,
           title='Dye room and textile room: loft, front and west walls taken off', note=sub,
           labels=[
               L('Water cauldrons (leather)', (1.5, G + 1, 4.5), 'left'),
               L('Looms (textile room)', (1.5, G + 1, 7.5), 'left'),
               L('Deposit row over the hopper lines', (3.5, G + 1, 10.5), 'left'),
               L('Cellar stair opening', (3.5, G - 0.5, 1.5), 'right'),
               L('Dye barrels at hand', (8.5, G + 2, 4.5), 'right'),
               L('Partition, 2-wide doorway', (6.5, G + 2, K.PARTITION_Z + 0.5), 'right'),
               L('Ladder up to the loft', (K.LADDER[0] + 0.5, G + 2, K.LADDER[1] + 0.5), 'right'),
           ])
    render(cut(F - 2, K.WALL_TOP, drop_front=True), iso('front-left', yaw=35, pitch=45),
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
           clip={'x': (-1, xs), 'y': (C - 3, None)},
           title=f'Long section at x={xs}, looking west: the building, the yard, the cellar under both',
           note=(f'cellar y={C} (strip y={C - 1}), ground y={G}, loft y={F}, roof y={K.ROOF_Y0}..'
                 f'{K.ROOF_Y0 + K.RIDGE_ROWS}; slabs 2 thick; hopper lines at y={K.LINE_Y};\n{foot}'),
           labels=[
               L('Deposit W3 in the building', (xs, G + 0.5, 10.5), 'left'),
               L('Loft: island chests', (xs, F + 1.5, 5.5), 'left'),
               L('Cellar stair', (xs, C + 2, 1.5), 'left'),
               L('W3 line along the ceiling', (xs, K.LINE_Y + 0.5, 16.5), 'right'),
               L('Yard over the cellar: free above ground', (xs, G - 0.5, 20.5), 'right'),
               L('West wall runs: dye, wool, concrete', (1, C + 1, 7), 'left'),
               L('Back wall inputs bay (B)', (4, C + 1, 26), 'right'),
           ])


if __name__ == "__main__":
    main()
