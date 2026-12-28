"""Bank, small (one plot) and large (two plots): renders.

    python -m blockrender scenes/greymantle/bank/bank.py

    out/bank_small_iso_front.png        the small bank from the front-right: towers, the two columns, the steps
    out/bank_small_iso_rear.png         the small bank from the back-left
    out/bank_small_front.png            front elevation with rulers (in-game Y)
    out/bank_small_plan_ground.png      ground plan: hall, trading desk, display cases, flight A
    out/bank_small_plan_first.png       first-floor plan: storage, counting room, flight B
    out/bank_small_plan_vault.png       vault-floor plan: the vault, the vault door, the antechamber
    out/bank_small_cutaway_ground.png   the hall in 3D: the teller windows, the villagers, the cases
    out/bank_small_cutaway_first.png    the storage floor and counting room in 3D
    out/bank_small_cutaway_vault.png    the vault in 3D, from behind its door
    out/bank_small_section.png          section at x 8 through the vault stack (looking east)
    out/bank_large_iso_front.png        the large bank from the front-right: colonnade, towers, attic
    out/bank_large_iso_rear.png         the large bank from the back-left: buttresses, the stair tower
    out/bank_large_front.png            front elevation with rulers (in-game Y)
    out/bank_large_plan_ground.png      ground plan: hall, trading desk (six tellers), cases, stair tower
    out/bank_large_plan_first.png       first-floor plan: counting room, storage rows, tower stores
    out/bank_large_plan_vault.png       vault-floor plan: antechamber, vault door, vault, tower rooms
    out/bank_large_plan_strongroom.png  attic plan: the strongroom
    out/bank_large_cutaway_ground.png   the banking hall in 3D
    out/bank_large_cutaway_first.png    counting room and storage in 3D
    out/bank_large_cutaway_vault.png    the vault and its door in 3D
    out/bank_large_cutaway_strongroom.png the strongroom in 3D
    out/bank_large_section.png          section at z 8 through the vault stack (looking into the build)
    out/bank_small_vs_large.png         both banks side by side, same scale
                                        (left out with --no-compare, as the docs site renders it)

All dimensions are the named constants in bank_small_kit.py, bank_large_kit.py
and bank_common.py (ESTIMATE / COUNT / USER tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_small_kit as S                            # noqa: E402
import bank_large_kit as K                            # noqa: E402
from blockrender import World, render, iso, ortho, Style      # noqa: E402
from blockrender import L as _L                                # noqa: E402


def L(text, at, side='auto'):
    """Labels go on the side of the image their point is on (the scenes below
    name a side, kept only as a hint for the reader)."""
    return _L(text, at)

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC, SC_CMP = 44, 40, 64, 62, 40, 22   # ESTIMATE (view only): px per block
SC_L_ISO, SC_L_FRONT, SC_L_PLAN, SC_L_CUT = 30, 30, 46, 44                    # ESTIMATE (view only): the large bank
CMP_GAP = 4              # ESTIMATE (view only): blocks between the two sites in the comparison
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable area
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731


def guides(x1, z1, ux, uz, y):
    """Dashed outlines at height y: the plot edge (0..x1, 0..z1) and the usable area."""
    out = []
    for (a0, a1, b0, b1), rgb in (((0, x1, 0, z1), PLOT_RGB), ((ux[0], ux[1] + 1, uz[0], uz[1] + 1), USABLE_RGB)):
        pts = [(a0, y, b0), (a1, y, b0), (a1, y, b1), (a0, y, b1)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


# ================================================================== small bank
ws, si = S.build()
U0, U1 = S.USABLE
SM_FOOT = (f'ONE {S.PLOT} x {S.PLOT} plot (one chunk): everything above grade on the usable 12 x 12 '
           f'(x, z {U0}..{U1}) inside the {S.BORDER}-block gravel lane')
SM_NOTE = (f'{SM_FOOT}; body 10 x 10, corner towers 3 x 3 to y={S.TOWER_TOP + 2}; hall y={S.F0}, '
           f'storage and counting room y={S.F1}, vault y={S.F2}, roof y={S.ROOF}; design y = in-game Y; '
           'sizes ESTIMATE except the plot rules')


def small():
    os.makedirs(OUT, exist_ok=True)
    G, F0, F1, F2 = S.GROUND, S.F0, S.F1, S.F2
    vx, vz = S.VAULT_PIER_X, S.VAULT_WALL_Z
    ground = {'y': (G - 1, None)}
    fa, fb = S.FLIGHT_A, S.FLIGHT_B
    render(ws, iso('front-right', yaw=35, pitch=24), f'{OUT}/bank_small_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Small bank on one plot: from the front', note=SM_NOTE,
           labels=[
               L(f'Corner towers 3 x 3, crenellated, to y={S.TOWER_TOP + 2}', (2.5, S.TOWER_TOP + 1, 2), 'left'),
               L('Vault floor over the entrance: no windows', (5.5, F2 + 2, S.Z0), 'left'),
               L('Entablature: deepslate band, stone, cornice', (5.5, S.ENTABLATURE_Y + 1, S.COL_Z), 'left'),
               L('Two diorite columns, two storeys tall', (S.COLUMNS[0] + 0.5, F0 + 4, S.COL_Z), 'left'),
               L('Double door', (S.DOOR_X[0] + 0.5, F0 + 1, S.Z0), 'left'),
               L(f'Step up from the lane onto the podium (y={F0})', (5.5, G + 0.5, S.COL_Z), 'left'),
               L(f'Gravel lane: the {S.BORDER}-block plot border', (1, G, 1), 'left'),
               L('Flat roof behind a coped parapet', (5.5, S.ROOF, 6), 'right'),
               L('Deepslate-brick bands at every floor slab', (S.X1 + 1, F2 - 1.5, 7), 'right'),
               L('Barred windows: first floor (storage)', (S.X1 + 1, F1 + 2, 7.5), 'right'),
               L('Barred windows: banking hall', (S.X1 + 1, F0 + 2, 7.5), 'right'),
               L('Deepslate-brick plinth', (S.X1 + 1, G + 0.5, 9), 'right'),
               L(f'Plot edge: {S.PLOT} x {S.PLOT}', (S.PLOT, G - 0.5, 8), 'right'),
           ])
    render(ws, iso('back-left', yaw=35, pitch=30), f'{OUT}/bank_small_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Small bank: from the back', note=SM_NOTE,
           labels=[
               L('Slit windows high in the towers', (S.X1 + 2, S.ROOF + 1.5, 12.5), 'left'),
               L('Back wall: barred windows on two floors', (7.5, F1 + 2, S.Z1 + 1), 'left'),
               L('Deepslate-brick plinth on the podium', (8, G + 0.5, S.Z1 + 1), 'left'),
               L('Crenellated corner towers', (3.5, S.TOWER_TOP + 1.5, 14), 'right'),
               L('Side wall: barred windows (west)', (S.X0, F0 + 2, 7.5), 'right'),
               L('Gravel lane round the plot', (1, G, 10), 'right'),
           ])
    render(ws, ortho('front'), f'{OUT}/bank_small_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Small bank: front elevation (plot frame x 0..15)', note=SM_NOTE,
           labels=[
               L(f'Merlons y={S.TOWER_TOP + 1}, coping y={S.TOWER_TOP + 2}', (2.5, S.TOWER_TOP + 2, 2), 'left'),
               L(f'Parapet y={S.ROOF}, coping', (6, S.ROOF + 1, S.Z0), 'left'),
               L(f'Vault floor y={F2} (blind wall)', (6, F2 + 1, S.Z0), 'left'),
               L(f'Capital y={S.CAPITAL_Y}, entablature y={S.ENTABLATURE_Y}..{S.ENTABLATURE_Y + 1}',
                 (S.COLUMNS[0] + 0.5, S.CAPITAL_Y + 0.5, S.COL_Z), 'left'),
               L(f'First floor y={F1}', (7.5, F1 + 1.5, S.Z0), 'left'),
               L(f'Hall y={F0} on the podium, lane y={G}', (S.COLUMNS[0] - 0.5, F0, S.COL_Z), 'left'),
               L(f'Tower top y={S.TOWER_TOP}', (13, S.TOWER_TOP + 0.5, 2), 'right'),
               L(f'Roof slab y={S.ROOF - 2}..{S.ROOF - 1} (band)', (9.5, S.ROOF - 1.5, S.Z0), 'right'),
               L('Diorite column shaft', (S.COLUMNS[1] + 0.5, F0 + 5, S.COL_Z), 'right'),
               L('Double door', (S.DOOR_X[1] + 0.5, F0 + 1, S.Z0), 'right'),
               L(f'Plot edge x {S.PLOT}', (S.PLOT, G - 0.5, 0), 'right'),
           ])
    plan_clip = {'x': (-1, S.PLOT), 'z': (-1, S.PLOT)}
    gd = lambda y: guides(S.PLOT, S.PLOT, S.USABLE, S.USABLE, y)   # noqa: E731
    render(ws, ortho('top'), f'{OUT}/bank_small_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd(F0 + 2),
           title=f'Ground plan (cut at y={F0 + 2}): banking hall, trading desk, display cases, flight A',
           note=SM_NOTE,
           labels=[
               L('Teller 1: librarian (lectern): enchanted books', (5.5, F0 + 1, S.TELLERS[0][0] + 0.5), 'left'),
               L('Teller 2: toolsmith (smithing table): tools', (5.5, F0 + 1, S.TELLERS[1][0] + 0.5), 'left'),
               L('Trading desk: stone screen, counters', (6.5, F0 + 1, 7.5), 'left'),
               L('Steps up from the lane', (5.5, G + 1, S.COL_Z + 0.5), 'left'),
               L('Corner tower (solid)', (3, F0 + 1, 13), 'left'),
               L(f'Flight A: {len(fa)} treads up east to the first floor', (fa[0][0] + 0.5, fa[0][1] + 0.5,
                                                                            fa[0][2] + 0.5), 'left'),
               L('Diorite columns', (S.COLUMNS[1] + 0.5, F0 + 1, S.COL_Z + 0.5), 'right'),
               L('Double door', (S.DOOR_X[1] + 0.5, F0, S.Z0 + 0.5), 'right'),
               L('Display cases: frames on plinths', (11.5, F0 + 1, 7.5), 'right'),
               L('Barred windows', (S.X1 + 0.5, F0 + 1, 8.5), 'right'),
               L('Banking hall', (8.5, F0, 6.5), 'right'),
               L(f'Plot edge {S.PLOT} x {S.PLOT} (red), usable 12 x 12 (blue)', (S.PLOT, F0 + 2, 11), 'right'),
           ])
    render(ws, ortho('top'), f'{OUT}/bank_small_plan_first.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 1)), ruler_vfmt=zfmt,
           title=f'First-floor plan (cut at y={F1 + 2}): lesser valuables, storage, counting room', note=SM_NOTE,
           labels=[
               L('Ledger (lectern)', (S.LEDGER[0] + 0.5, F1 + 1, S.LEDGER[1] + 0.5), 'left'),
               L('Counting table: gold, emeralds, notes', (S.COUNT_TABLE[0] + 0.5, F1 + 0.5, 6.5), 'left'),
               L('Chairs', (S.COUNT_TABLE[0] + 0.5, F1 + 0.5, S.COUNT_TABLE[3] + 1.5), 'left'),
               L(f'Flight B: {len(fb)} treads up west to the vault floor', (fb[0][0] + 0.5, fb[0][1] + 0.5,
                                                                             fb[0][2] + 0.5), 'left'),
               L('Head of flight A', (S.ARRIVE_F1[0] + 0.5, F1, S.ARRIVE_F1[1] + 0.5), 'right'),
               L('Chests under barrels, item-frame labels', (9.5, F1 + 2, S.Z0 + 1.5), 'right'),
               L('Shulker boxes, barrels, iron', (S.X1 - 0.5, F1 + 2, 7.5), 'right'),
               L('Stair opening over flight A', (8.5, F1 - 1, S.Z1 - 0.5), 'right'),
           ])
    render(ws, ortho('top'), f'{OUT}/bank_small_plan_vault.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'Vault-floor plan (cut at y={F2 + 2}): the vault over the entrance, the vault door', note=SM_NOTE,
           labels=[
               L('Shulker boxes, ender chest', (S.INSIDE[0] + 0.5, F2 + 2, 6.5), 'left'),
               L('Gold, diamond, emerald blocks', (6.5, F2 + 2, S.Z0 + 1.5), 'left'),
               L('Head of flight B', (S.ARRIVE_F2[0] + 0.5, F2, S.ARRIVE_F2[1] + 0.5), 'left'),
               L('Stair opening (flight B below)', (5.5, F2 - 1, S.Z1 - 1.5), 'left'),
               L('Netherite, ancient debris', (8.5, F2 + 1, S.Z0 + 1.5), 'right'),
               L('Beacon on an iron block, chests', (S.INSIDE[1] + 0.5, F2 + 2, 5.5), 'right'),
               L('Vault door: iron doors either side of an iron pier', (vx + 1.5, F2 + 2, vz + 0.5), 'right'),
               L('Lock: lever on the pier (antechamber side)', (vx + 0.5, F2 + 2, vz + 1.5), 'right'),
               L('Antechamber; rail along the opening', (9.5, F2 + 1, vz + 2.5), 'right'),
           ])
    x0, x1, z0, z1 = S.INSIDE
    render(ws, iso('front-right', yaw=30, pitch=55), f'{OUT}/bank_small_cutaway_ground.png', scale=SC_CUT * 1.3,
           style=style, clip={'x': (None, S.X1 - 1), 'z': (S.Z0 + 1, None), 'y': (G - 1, F0 + 2)},
           title=f'The banking hall cut at y={F0 + 2}: front and east walls taken away', note=SM_NOTE,
           labels=[
               L('Librarian behind teller window 1 (lectern beside)', (5.5, F0 + 1.8, S.TELLERS[0][0] + 0.5), 'left'),
               L('Toolsmith behind teller window 2 (smithing table)', (5.5, F0 + 1.8, S.TELLERS[1][0] + 0.5), 'left'),
               L('Lintel rail over the windows: villagers cannot jump out', (6.5, F0 + 2.5, 7.5), 'left'),
               L('Flight A up to the first floor', (fa[3][0] + 0.5, fa[3][1] + 1, fa[3][2] + 0.5), 'left'),
               L('What each sells, in a frame on the counter', (7, F0 + 0.5, S.TELLERS[0][0] + 0.5), 'right'),
               L('Display cases: diamond, emerald, gold, book', (11.5, F0 + 1.1, 7.5), 'right'),
               L('Hall floor: polished andesite, diorite lines', (9.5, F0, 5.5), 'right'),
           ])
    render(ws, iso('back-left', yaw=32, pitch=45), f'{OUT}/bank_small_cutaway_first.png', scale=SC_CUT,
           style=style, clip={'x': (S.X0 + 1, None), 'z': (S.Z0, S.Z1 - 1), 'y': (F1 - 1, F1 + 2)},
           title='First floor: lesser valuables, storage and the counting room; back and west walls taken away',
           note=SM_NOTE,
           labels=[
               L('Chests and barrels along the front wall', (6.5, F1 + 1.5, S.Z0 + 1.5), 'left'),
               L('Item-frame labels: iron, gold, lapis, redstone ...', (8.5, F1 + 2.5, S.Z0 + 1), 'left'),
               L('Ledger lectern', (S.LEDGER[0] + 0.5, F1 + 1, S.LEDGER[1] + 0.5), 'left'),
               L('Counting table: coins in frames', (7.5, F1 + 0.6, 6.5), 'right'),
               L('Shulker boxes and barrels (east wall)', (S.X1 - 0.5, F1 + 1.5, 6.5), 'right'),
               L('Flight B up to the vault floor', (fb[3][0] + 0.5, fb[3][1] + 1, fb[3][2] + 0.5), 'right'),
               L('Chairs round the table', (7.5, F1 + 0.5, 8.5), 'right'),
           ])
    render(ws, iso('back-left', yaw=30, pitch=50), f'{OUT}/bank_small_cutaway_vault.png', scale=SC_CUT * 1.2,
           style=style, clip={'x': (S.X0 + 1, None), 'z': (None, vz + 1), 'y': (F2 - 1, F2 + 2)},
           title='The vault (top floor) cut at y=108, west wall taken away: the stores and the redstone-locked door',
           note=SM_NOTE,
           labels=[
               L('Elytra, totem in frames', (5.5, F2 + 2.5, S.Z0 + 1), 'left'),
               L('Gold, diamond, emerald blocks, 2 high', (6.5, F2 + 1.5, S.Z0 + 1.5), 'left'),
               L('Shulker boxes and the ender chest', (S.INSIDE[0] + 0.5, F2 + 1, 6.5), 'left'),
               L('Iron doors: no handle, opened only by redstone', (vx - 0.5, F2 + 1, vz + 0.5), 'left'),
               L('Iron pier between the doors', (vx + 0.5, F2 + 1.5, vz + 0.5), 'right'),
                              L('Lock: lever on the pier, antechamber side', (vx + 0.5, F2 + 1.5, vz + 1.1), 'right'),
               L('Nether star, enchanted book', (9.5, F2 + 2.5, S.Z0 + 1), 'right'),
               L('Netherite block, ancient debris', (8.5, F2 + 0.5, S.Z0 + 1.5), 'right'),
               L('Beacon on an iron block', (S.INSIDE[1] + 0.5, F2 + 1.5, 5.5), 'right'),
           ])
    render(ws, ortho('right'), f'{OUT}/bank_small_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, vx), 'z': (-1, S.PLOT), 'y': (G - 2, None)},
           title=f'Section at x={vx} through the vault stack (looking west): hall, storage, vault',
           note=(f'hall y={F0}, first floor y={F1}, vault y={F2}, roof y={S.ROOF}; floors 2 thick; the vault over '
                 f'the entrance behind the door wall at z {vz}; {SM_FOOT}'),
           labels=[
               L(f'Vault y={F2}: no windows, blocks stacked 2 high', (vx, F2 + 1.5, S.Z0 + 1.5), 'right'),
               L('Vault door: iron doors, the iron pier, the lever', (vx, F2 + 0.5, vz + 0.5), 'left'),
               L(f'Flight B: first floor to vault floor', (vx, fb[1][1] + 1, fb[1][2] + 0.5), 'left'),
               L(f'Flight A: hall to first floor', (vx, fa[3][1] + 1, fa[3][2] + 0.5), 'left'),
               L(f'First floor y={F1}: storage, counting room', (vx, F1 + 1, 6.5), 'right'),
               L(f'Banking hall y={F0}', (vx, F0 + 1, 6.5), 'right'),
               L('Entablature over the door', (vx, S.ENTABLATURE_Y + 0.5, S.COL_Z + 0.5), 'right'),
               L('Steps, door, podium', (vx, G + 0.5, S.COL_Z + 0.5), 'right'),
               L(f'Roof slab y={S.ROOF - 2}..{S.ROOF - 1}, parapet', (vx, S.ROOF - 1, 8), 'left'),
           ])


# ================================================================== large bank
wl, li = K.build()
LX, LZ = K.USABLE_X, K.USABLE_Z
LG_FOOT = (f'TWO {K.PLOT} x {K.PLOT} plots side by side ({K.SITE_X} x {K.SITE_Z}, one datum, no seam): '
           f'everything above grade on the usable 28 x 12 (x {LX[0]}..{LX[1]}, z {LZ[0]}..{LZ[1]})')
LG_NOTE = (f'{LG_FOOT}; corner towers 5 x 5 to y={K.TOWER_TOP + 2}, attic to y={K.ATTIC_ROOF + 1}; hall '
           f'y={K.F0}, storage y={K.F1}, vault y={K.F2}, strongroom y={K.F3}; design y = in-game Y; sizes ESTIMATE '
           'except the plot rules')


def large():
    G, F0, F1, F2, F3 = K.GROUND, K.F0, K.F1, K.F2, K.F3
    ground = {'y': (G - 1, None)}
    sp, stands = K.spiral()
    xa, xb = K.ATTIC_X
    vx0, vx1 = K.VAULT_WALL_X
    vz = K.VAULT_PIER_Z
    sf = K.STRONG_FLIGHT
    render(wl, iso('front-right', yaw=20, pitch=22), f'{OUT}/bank_large_iso_front.png', scale=SC_L_ISO, style=style,
           clip=ground, title='Large bank on two plots: from the front', note=LG_NOTE,
           labels=[
               L(f'Corner towers 5 x 5, crenellated, to y={K.TOWER_TOP + 2}', (4.5, K.TOWER_TOP + 1, 2), 'left'),
               L('Attic: the strongroom (no windows)', (xa, K.F3 + 3, K.Z0), 'left'),
               L('Vault floor behind the blind front wall', (8.5, F2 + 2.5, K.Z0), 'left'),
               L('Entablature and cornice from tower to tower', (8, K.ENTABLATURE_Y + 1, K.COL_Z), 'left'),
               L('Six diorite columns, two storeys tall', (K.COLUMNS[0] + 0.5, F0 + 6, K.COL_Z), 'left'),
               L('Steps along the whole front', (9.5, G + 0.5, K.COL_Z), 'left'),
               L(f'Gravel lane: the {K.BORDER}-block border', (1, G, 1), 'left'),
               L('Chiseled panel over the middle', (15.5, F3 + 1.5, K.Z0), 'right'),
               L('Coped parapet over the wings', (8.5, K.ROOF + 1, K.Z0), 'right'),
               L('Double door between the middle columns', (K.DOOR_X[1] + 0.5, F0 + 1, K.Z0), 'right'),
               L('Slit windows in the towers', (29, K.F2 + 1.5, 4.5), 'right'),
               L('Deepslate bands at every floor', (29, F1 - 1.5, 8), 'right'),
               L('Deepslate-brick plinth', (29, G + 0.5, 7.5), 'right'),
               L(f'Edge of the two plots ({K.SITE_X} x {K.SITE_Z})', (K.SITE_X, G - 0.5, 8), 'right'),
           ])
    render(wl, iso('back-left', yaw=22, pitch=26), f'{OUT}/bank_large_iso_rear.png', scale=SC_L_ISO, style=style,
           clip=ground, title='Large bank: from the back', note=LG_NOTE,
           labels=[
               L('Attic roof behind its parapet', (15.5, K.ATTIC_ROOF + 1, 8), 'left'),
               L('Buttresses up the back wall', (K.BUTTRESSES[-1] + 0.5, F1 + 2, K.Z1 + 2), 'left'),
               L('Barred windows: first floor', (K.FRONT_WINDOWS[-1][0] + 0.5, F1 + 1.5, K.Z1 + 1), 'left'),
               L('Blind hall wall (the trading desk is inside)', (K.BUTTRESSES[-2] - 0.5, F0 + 1.5, K.Z1 + 1), 'left'),
               L('Stair tower (back-west): spiral inside', (3.5, K.ROOF, 14), 'right'),
               L('Crenellated corner towers', (27.5, K.TOWER_TOP + 1.5, 14), 'right'),
               L('Wing roof, coped parapet', (8.5, K.ROOF + 1, K.Z1), 'right'),
               L('Gravel lane round both plots', (1, G, 10), 'right'),
           ])
    render(wl, ortho('front'), f'{OUT}/bank_large_front.png', scale=SC_L_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title=f'Large bank: front elevation (x 0..{K.SITE_X - 1})', note=LG_NOTE,
           labels=[
               L(f'Merlons y={K.TOWER_TOP + 1}, coping y={K.TOWER_TOP + 2}', (4, K.TOWER_TOP + 2, 2), 'left'),
               L(f'Attic parapet y={K.ATTIC_ROOF}, coping', (xa + 1, K.ATTIC_ROOF + 1, K.Z0), 'left'),
               L(f'Strongroom y={F3} behind the attic wall', (xa + 2.5, F3 + 3, K.Z0), 'left'),
               L(f'Wing parapet y={K.ROOF}', (8, K.ROOF + 1, K.Z0), 'left'),
               L(f'Vault floor y={F2}', (8, F2 + 2, K.Z0), 'left'),
               L(f'Capitals y={K.CAPITAL_Y}, entablature y={K.ENTABLATURE_Y}..{K.ENTABLATURE_Y + 1}',
                 (K.COLUMNS[0] + 0.5, K.CAPITAL_Y + 0.5, K.COL_Z), 'left'),
               L(f'First floor y={F1}', (K.FRONT_WINDOWS[0][0] + 0.5, F1 + 1.5, K.Z0), 'left'),
               L(f'Hall y={F0} (6 rows), lane y={G}', (K.FRONT_WINDOWS[0][0] + 0.5, F0 + 2, K.Z0), 'left'),
               L(f'Tower top y={K.TOWER_TOP}', (28, K.TOWER_TOP + 0.5, 2), 'right'),
               L(f'Slits y={K.ATTIC_ROOF}..{K.ATTIC_ROOF + 1}', (27.5, K.ATTIC_ROOF + 1, 2), 'right'),
               L('Diorite column shaft', (K.COLUMNS[-1] + 0.5, F0 + 5, K.COL_Z), 'right'),
               L('Double door', (K.DOOR_X[1] + 0.5, F0 + 1, K.Z0), 'right'),
               L(f'Edge x {K.SITE_X}', (K.SITE_X, G - 0.5, 0), 'right'),
           ])
    plan_clip = {'x': (-1, K.SITE_X), 'z': (-1, K.SITE_Z)}
    gd = guides(K.SITE_X, K.SITE_Z, K.USABLE_X, K.USABLE_Z, F0 + 2)
    tl = K.TELLERS
    render(wl, ortho('top'), f'{OUT}/bank_large_plan_ground.png', scale=SC_L_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): banking hall, trading desk, display cases, stair tower',
           note=LG_NOTE,
           labels=[
               L('Stair tower: spiral round a newel', (K.NEWEL[0] + 0.5, F0 + 1, K.NEWEL[1] + 0.5), 'left'),
               L('Stair tower door', (K.EXIT_DOORS[F0][0] + 0.5, F0, K.EXIT_DOORS[F0][1] + 0.5), 'left'),
               L('Corner tower (solid base)', (4.5, F0 + 1, 4.5), 'left'),
               L('Steps along the front', (7.5, G + 1, K.COL_Z + 0.5), 'left'),
               L('Display cases under the front windows', (9.5, F0 + 1, K.Z0 + 1.5), 'left'),
               L('Tellers 1-3: librarian, armorer, toolsmith', (tl[1][0] + 0.5, F0 + 1, 10.5), 'left'),
               L('Double door', (K.DOOR_X[1] + 0.5, F0, K.Z0 + 0.5), 'right'),
               L('Banking hall, 18 x 7, 6 rows tall', (19.5, F0, 6.5), 'right'),
               L('Tellers 4-6: weaponsmith, cleric, cartographer', (tl[4][0] + 0.5, F0 + 1, 10.5), 'right'),
               L('Teller windows: counter, window, lintel', (tl[5][0] + 0.5, F0 + 1, 9.5), 'right'),
               L('Plot edges (red), usable 28 x 12 (blue)', (K.SITE_X, F0 + 2, 12), 'right'),
           ])
    render(wl, ortho('top'), f'{OUT}/bank_large_plan_first.png', scale=SC_L_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 2)), ruler_vfmt=zfmt,
           title=f'First-floor plan (cut at y={F1 + 3}): counting room, lesser valuables and storage', note=LG_NOTE,
           labels=[
               L('Spiral: arrive at the first floor', (stands[F1][0] + 0.5, F1, stands[F1][1] + 0.5), 'left'),
               L('Tower store: barrels, shulker boxes', (4.5, F1 + 2, 4.5), 'left'),
               L('Ledger (lectern)', (7.5, F1 + 1, 5.5), 'left'),
               L('Shelves', (10.5, F1 + 2, 5.5), 'left'),
               L('Counting table: coins in frames, chairs', (9.5, F1 + 0.6, 7.5), 'left'),
               L('Door to the storage', (K.COUNTING_WALL_X + 0.5, F1, 8.5), 'left'),
               L('Chests under barrels, labels on the wall', (16.5, F1 + 2, K.Z0 + 1.5), 'right'),
               L('Island: chests back to back, labels on top', (19.5, F1 + 2, 8.5), 'right'),
               L('Back row: chests and barrels', (23.5, F1 + 2, K.Z1 - 0.5), 'right'),
               L('Tower stores (east)', (27.5, F1 + 2, 4.5), 'right'),
               L('Tower store (back-east)', (27.5, F1 + 2, 11.5), 'right'),
           ])
    render(wl, ortho('top'), f'{OUT}/bank_large_plan_vault.png', scale=SC_L_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 2)), ruler_vfmt=zfmt,
           title=f'Vault-floor plan (cut at y={F2 + 3}): antechamber, the vault door, the vault', note=LG_NOTE,
           labels=[
               L('Spiral: arrive at the vault floor', (stands[F2][0] + 0.5, F2, stands[F2][1] + 0.5), 'left'),
               L('Guard room: armour stand, chest', (3.5, F2 + 1, 3.5), 'left'),
               L('Antechamber', (7.5, F2, 6.5), 'left'),
               L('Lock: lever on the pier, in the door recess', (vx0 + 0.5, F2 + 2, vz + 0.5), 'left'),
               L('Vault wall, 2 thick (deepslate bricks)', (vx0 + 1, F2 + 2, 11.5), 'left'),
               L(f'Stair up to the strongroom: {len(sf)} treads', (sf[0][0] + 0.5, sf[0][1] + 0.5, sf[0][2] + 0.5),
                 'left'),
               L('Iron doors either side of the iron pier', (vx1 + 0.5, F2 + 2, vz - 0.5), 'right'),
               L('Bullion: gold, diamond, emerald, iron blocks', (16.5, F2 + 2, K.Z0 + 1.5), 'right'),
               L('Display-case island: frames on top', (19.5, F2 + 1, K.ISLAND[2] + 0.5), 'right'),
               L('Chests along the east end', (24.5, F2 + 2, 10.5), 'right'),
               L('Tower room: shulker boxes', (27.5, F2 + 2, 4.5), 'right'),
               L('Ender chest', (27.5, F2 + 1, 7.5), 'right'),
               L('Tower room: netherite, ancient debris', (27.5, F2 + 1, 11.5), 'right'),
           ])
    render(wl, ortho('top'), f'{OUT}/bank_large_plan_strongroom.png', scale=SC_L_PLAN * 1.3, ruler=True, grid=True,
           style=style, clip={'x': (xa - 1, xb + 1), 'z': (K.Z0 - 1, K.Z1 + 1), 'y': (F3 - 1, F3 + 1)},
           ruler_vfmt=zfmt,
           title=f'Strongroom plan (attic, cut at y={F3 + 2}): the highest-value stores', note=LG_NOTE,
           labels=[
               L('Beacon on a 3 x 3 base of beacon materials', (15.5, F3 + 2, 7.5), 'left'),
               L('Armour stand (elytra)', (xa + 1.5, F3 + 1, 9.5), 'left'),
               L('Chest', (xa + 1.5, F3 + 1, 10.5), 'left'),
               L('Frames on the front wall: elytra, totems, stars (see the cutaway)', (13.5, F3 + 1.5, K.Z0 + 1), 'left'),
               L('Head of the stair from the vault', (K.STRONG_ARRIVE[0] + 0.5, F3, K.STRONG_ARRIVE[1] + 0.5),
                 'right'),
               L('Rail round the stair opening', (17.5, F3 + 1, K.Z1 - 1.5), 'right'),
               L('Chests, ender chest, frames on the east wall', (xb - 0.5, F3 + 1, 7.5), 'right'),
           ])
    render(wl, iso('front-right', yaw=15, pitch=50), f'{OUT}/bank_large_cutaway_ground.png', scale=SC_L_CUT,
           style=style, clip={'z': (K.Z0 + 1, None), 'y': (G - 1, F0 + 2)},
           title=f'The banking hall cut at y={F0 + 2}: the front wall taken away', note=LG_NOTE,
           labels=[
               L('Stair tower door', (K.EXIT_DOORS[F0][0] + 0.5, F0 + 1, K.EXIT_DOORS[F0][1] + 0.5), 'left'),
               L('Teller windows: a villager behind each', (tl[0][0] + 0.5, F0 + 1.5, 9.2), 'left'),
               L('Job block behind each villager', (tl[1][0] + 0.5, F0 + 0.5, 11.5), 'left'),
               L('What each sells, in a frame on the counter', (tl[2][0] + 0.5, F0 + 0.5, 8.9), 'left'),
               L('Emeralds on the screen', (15.5, F0 + 1.5, 8.9), 'left'),
               L('Display cases', (12.5, F0 + 1.1, K.Z0 + 1.5), 'right'),
               L('Hall floor: andesite, diorite lines', (20.5, F0, 6.5), 'right'),
               L('Lintel rail over the teller windows', (21.5, F0 + 2.5, 9), 'right'),
           ])
    render(wl, iso('back-right', yaw=28, pitch=44), f'{OUT}/bank_large_cutaway_first.png', scale=SC_L_CUT,
           style=style, clip={'z': (K.Z0, K.Z1 - 1), 'y': (F1 - 1, F1 + 2)},
           title=f'First floor cut at y={F1 + 2}: counting room and storage; the back wall taken away', note=LG_NOTE,
           labels=[
               L('Tower store (back-east)', (27.5, F1 + 1, 10.5), 'left'),
               L('Back row: chests, barrels, labels', (20.5, F1 + 2, K.Z1 - 0.5), 'left'),
               L('Island: chests, barrels, labels on top', (19.5, F1 + 2, 9.5), 'left'),
               L('Front row: chests under barrels', (16.5, F1 + 1.5, K.Z0 + 1.5), 'left'),
               L('Door between the rooms', (K.COUNTING_WALL_X + 0.5, F1 + 1, 8.5), 'right'),
               L('Counting table, coins in frames', (9.5, F1 + 0.6, 7.5), 'right'),
               L('Shelves and the ledger', (9.5, F1 + 1.5, 5.5), 'right'),
               L('Spiral stair tower', (4.5, F1 + 1, 11.5), 'right'),
           ])
    render(wl, iso('back-right', yaw=28, pitch=40), f'{OUT}/bank_large_cutaway_vault.png', scale=SC_L_CUT,
           style=style, clip={'z': (K.Z0, K.Z1 - 1), 'y': (F2 - 1, F2 + 2)},
           title=f'The vault floor cut at y={F2 + 2}: the back wall taken away', note=LG_NOTE,
           labels=[
               L('Shulker-box room (front-east tower)', (27.5, F2 + 1, 4.5), 'left'),
               L('Netherite and ancient debris (back-east tower)', (27.5, F2 + 0.5, 10.5), 'left'),
               L('Bullion along the front wall, frames over it', (18.5, F2 + 1.5, K.Z0 + 1.5), 'left'),
               L('Display-case island', (17.5, F2 + 1.1, K.ISLAND[2] + 0.5), 'left'),
               L('Stair up to the strongroom', (sf[1][0] + 0.5, sf[1][1] + 0.5, sf[1][2] + 0.5), 'left'),
               L('Iron doors and pier: the vault door', (vx1 + 0.5, F2 + 1.5, vz + 1.5), 'right'),
               L('Vault wall 2 thick, deepslate bricks', (vx1 + 0.5, F2 + 3.5, 6), 'right'),
               L('Head of the spiral', (stands[F2][0] + 0.5, F2, stands[F2][1] + 0.5), 'right'),
           ])
    render(wl, iso('back-right', yaw=30, pitch=40), f'{OUT}/bank_large_cutaway_strongroom.png',
           scale=SC_L_CUT * 1.4, style=style,
           clip={'x': (xa, xb - 1), 'z': (K.Z0, K.Z1 - 1), 'y': (F3 - 1, K.ATTIC_ROOF - 3)},
           title='The strongroom (attic): back and east walls taken away', note=LG_NOTE,
           labels=[
               L('Beacon on its base: iron, gold, diamond, emerald, netherite', (15.5, F3 + 1.5, 7.5), 'left'),
               L('Elytra, totems, nether stars, books in frames', (14.5, F3 + 1.5, K.Z0 + 1), 'left'),
               L('Armour stand (elytra)', (xa + 1.5, F3 + 1.5, 9.5), 'left'),
               L('Head of the stair up from the vault', (sf[-1][0] + 0.5, sf[-1][1] + 0.6, sf[-1][2] + 0.5), 'right'),
               L('Rail round the opening', (16.5, F3 + 0.5, K.Z1 - 1.5), 'right'),
               L('Chests and an ender chest', (xb - 0.5, F3 + 0.5, 7.5), 'right'),
           ])
    render(wl, ortho('front'), f'{OUT}/bank_large_section.png', scale=SC_L_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-1, K.SITE_X), 'z': (vz, K.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at z={vz} through the vault stack (looking into the build)',
           note=(f'hall y={F0} (6 rows), first floor y={F1}, vault y={F2}, strongroom y={F3}, attic roof '
                 f'y={K.ATTIC_ROOF}; floors 2 thick; {LG_FOOT}'),
           labels=[
               L('Stair tower (the spiral is behind its wall)', (K.NEWEL[0] + 0.5, F1 + 2, vz + 1), 'left'),
               L('Vault door in the 2-thick vault wall', (vx1 + 0.5, F2 + 1, vz), 'left'),
               L('Antechamber', (7.5, F2 + 1, vz), 'left'),
               L('Counting room', (9.5, F1 + 1, vz), 'left'),
               L('Trading desk: screen and tellers', (11.5, F0 + 2, vz), 'left'),
               L(f'Strongroom y={F3}: the beacon base, chests', (15.5, F3 + 0.5, vz), 'right'),
               L(f'Vault y={F2}: display island, bullion behind', (18.5, F2 + 1, vz), 'right'),
               L(f'Storage y={F1}: chest island', (19.5, F1 + 1.5, vz), 'right'),
               L(f'Banking hall y={F0}', (23.5, F0 + 2, vz), 'right'),
               L('Corner towers rise past the attic', (27.5, K.TOWER_TOP - 2, vz), 'right'),
           ])


def comparison():
    """The small bank's plot and the large bank's two plots on one ground,
    the small one on the left, the same scale."""
    out = World()
    for p, b in ws.blocks.items():
        out.blocks[p] = b
    dx = S.PLOT + CMP_GAP
    for (x, y, z), b in wl.blocks.items():
        out.blocks[(x + dx, y, z)] = b
    render(out, iso('front-right', yaw=22, pitch=22), f'{OUT}/bank_small_vs_large.png', scale=SC_CMP, style=style,
           clip={'y': (S.GROUND - 1, None)},
           title='The small bank and the large bank side by side, same scale',
           note=(f'left: the small bank on ONE {S.PLOT} x {S.PLOT} plot (usable 12 x 12), top of the towers '
                 f'y={S.TOWER_TOP + 2}, {len(ws)} blocks; right: the large bank on TWO plots side by side '
                 f'({K.SITE_X} x {K.SITE_Z}, usable 28 x 12), towers to y={K.TOWER_TOP + 2}, {len(wl)} blocks'),
           labels=[
               L('Small: 10 x 10 body, 3 x 3 towers', (2.5, S.TOWER_TOP + 1, 2), 'left'),
               L('Small: two columns', (S.COLUMNS[0] + 0.5, S.F0 + 4, S.COL_Z), 'left'),
               L(f'Small: one plot, {S.PLOT} x {S.PLOT}', (1, S.GROUND, 1), 'left'),
               L('Large: attic strongroom over the middle', (dx + 15.5, K.ATTIC_ROOF + 1, K.Z0), 'right'),
               L('Large: 5 x 5 towers, crenellated', (dx + 27.5, K.TOWER_TOP + 1, 2), 'right'),
               L('Large: six-column colonnade', (dx + K.COLUMNS[-1] + 0.5, K.F0 + 6, K.COL_Z), 'right'),
               L(f'Large: two plots, {K.SITE_X} x {K.SITE_Z}', (dx + K.SITE_X, K.GROUND - 0.5, 8), 'right'),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    small()
    large()
    if '--no-compare' not in sys.argv[1:]:
        comparison()


if __name__ == "__main__":
    main()
