"""Bank concepts C (tower bank, one plot) and D (courtyard bank, 2 x 2
plots): renders, and the four banks side by side.

    python -m blockrender scenes/greymantle/bank/bank_concepts.py

    out/bank_tower_iso_front.png          the tower bank from the front-right: the tall tower, the hall wing
    out/bank_tower_iso_rear.png           from the back-left: the stair turret, the tower's back
    out/bank_tower_front.png              front elevation with rulers (in-game Y)
    out/bank_tower_plan_ground.png        ground plan: hall, trading desk, cases, counting room, turret
    out/bank_tower_plan_first.png         tower floor 1: storage
    out/bank_tower_plan_second.png        tower floor 2: shulker and block store
    out/bank_tower_plan_third.png         tower floor 3: guard room and archive
    out/bank_tower_plan_vault.png         tower top floor: the vault
    out/bank_tower_cutaway_ground.png     the hall and the counting room in 3D
    out/bank_tower_cutaway_first.png      ... one cutaway per tower floor
    out/bank_tower_cutaway_second.png
    out/bank_tower_cutaway_third.png
    out/bank_tower_cutaway_vault.png
    out/bank_tower_section.png            section at z 11 through the turret stair and the vault stack
    out/bank_courtyard_iso_front.png      the courtyard bank from the front-right: gatehouse, towers, vault tower
    out/bank_courtyard_iso_rear.png       from the back-left
    out/bank_courtyard_front.png          front elevation with rulers
    out/bank_courtyard_plan_ground.png    ground plan of the four plots
    out/bank_courtyard_plan_first.png     first floor: counting room, storage, vault tower floor 1
    out/bank_courtyard_plan_second.png    the wall-walks and the vault tower's armoury (Y 106)
    out/bank_courtyard_plan_third.png     vault tower floor 3: the metal store
    out/bank_courtyard_plan_vault.png     vault tower floor 4: the vault
    out/bank_courtyard_cutaway_ground.png ... one cutaway per level
    out/bank_courtyard_cutaway_first.png
    out/bank_courtyard_cutaway_second.png
    out/bank_courtyard_cutaway_third.png
    out/bank_courtyard_cutaway_vault.png
    out/bank_courtyard_section.png        section at x 15 on the gate axis through the vault stack
    out/bank_compared.png                 all four banks side by side, same scale

All dimensions are the named constants in bank_tower_kit.py,
bank_courtyard_kit.py (and bank_small_kit.py, bank_large_kit.py for the
comparison) with their ESTIMATE / COUNT / USER tags.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_small_kit as S                            # noqa: E402
import bank_large_kit as K                            # noqa: E402
import bank_tower_kit as T                            # noqa: E402
import bank_courtyard_kit as D                        # noqa: E402
from blockrender import World, render, iso, ortho, Style      # noqa: E402
from blockrender import L as _L                                # noqa: E402


def L(text, at, side='auto'):
    """A label; `side` only where the automatic side would cross leaders."""
    return _L(text, at, side)


OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_T_ISO, SC_T_FRONT, SC_T_PLAN, SC_T_CUT, SC_T_SEC = 40, 34, 64, 66, 34   # ESTIMATE (view only): tower bank px/block
SC_D_ISO, SC_D_FRONT, SC_D_PLAN, SC_D_ZOOM, SC_D_CUT, SC_D_SEC = 26, 28, 46, 70, 30, 28   # ESTIMATE: courtyard bank
SC_CMP = 18              # ESTIMATE (view only): the comparison
CMP_GAP = 4              # ESTIMATE (view only): blocks between the sites in the comparison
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


# ================================================================== tower bank (concept C)
wt, ti = T.build()
TU0, TU1 = T.USABLE
T_TOP = T.TURRET_TOP + 3
T_FOOT = (f'ONE {T.PLOT} x {T.PLOT} plot (one chunk): everything above grade on the usable 12 x 12 '
          f'(x, z {TU0}..{TU1}) inside the {T.BORDER}-block gravel lane')
T_NOTE = (f'{T_FOOT}; vault tower 7 x 7, crown y={T.ROOF}..{T.ROOF + 2}, stair turret to y={T_TOP}; hall y={T.F0} '
          f'(lane level), tower floors y={T.F1}, {T.F2}, {T.F3}, vault y={T.F4}; design y = in-game Y; '
          'sizes ESTIMATE except the plot rules')


def tower():
    G, F0, F1, F2, F3, F4, R = T.GROUND, T.F0, T.F1, T.F2, T.F3, T.F4, T.ROOF
    tx0, tx1, tz0, tz1 = T.TOWER
    ground = {'y': (G - 1, None)}
    tr = ti['treads']
    render(wt, iso('front-right', yaw=35, pitch=22), f'{OUT}/bank_tower_iso_front.png', scale=SC_T_ISO, style=style,
           clip=ground, title='Concept C, the tower bank, on one plot: from the front', note=T_NOTE,
           labels=[
               L(f'Stair turret 5 x 5, crenellated, to y={T_TOP}', (3.5, T.TURRET_TOP + 2, 9)),
               L(f'Crown: parapet y={R}, merlons, the lookout', (tx1 + 1, R + 1.5, tz0)),
               L(f'Vault y={F4}..{F4 + T.VAULT_ROWS - 1}: no windows', (tx1 + 1, F4 + 2.5, 10.5)),
               L(f'Vault tower 7 x 7: storage floors y={F1}, {F2}, {F3}', (tx1 + 1, F2 + 2, 10.5)),
               L('Slit windows (barred)', (tx1 + 1, F1 + 1.5, 10.5)),
               L('Deepslate bands at every floor slab', (tx1 + 1, F3 - 1.5, 8)),
               L(f'Hall wing: one storey, crenellated, roof y={T.WING_ROOF}', (9.5, T.WING_ROOF + 1, 2)),
               L(f'Double door straight off the lane (hall y={F0})', (7, F0 + 1, 2)),
               L('Diorite pilasters, chiseled lintel', (T.PILASTERS[0] + 0.5, F0 + 3, 2)),
               L('Barred windows: banking hall', (3.5, F0 + 2, 2)),
               L(f'Gravel lane: the {T.BORDER}-block plot border', (1, G, 1)),
               L(f'Plot edge: {T.PLOT} x {T.PLOT}', (T.PLOT, G - 0.5, 4)),
           ])
    render(wt, iso('back-left', yaw=35, pitch=26), f'{OUT}/bank_tower_iso_rear.png', scale=SC_T_ISO, style=style,
           clip=ground, title='Tower bank: from the back', note=T_NOTE,
           labels=[
               L('Stair turret: slits light the stair', (3, F1 + 1.5, 11.5)),
               L(f'Turret top y={T_TOP}', (3, T.TURRET_TOP + 2.5, 13)),
               L('Crown: merlons on the corners and face middles', (13.5, R + 1.5, 14)),
               L('Tower back: slits on floors 0 to 3, none at the vault', (10.5, F2 + 1.5, 14)),
               L('Hall wing (west end)', (2, F0 + 3, 6)),
               L('The only grass left: x 2, z 10..13', (2.5, G, 12)),
               L('Quoins on the tower corners', (14, F1 + 3, 14)),
           ])
    render(wt, ortho('front'), f'{OUT}/bank_tower_front.png', scale=SC_T_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Tower bank: front elevation (plot frame x 0..15)', note=T_NOTE,
           labels=[
               L(f'Turret merlons y={T.TURRET_TOP + 2}, coping y={T_TOP}', (3.5, T_TOP + 0.5, 9)),
               L(f'Turret masonry to y={T.TURRET_TOP}', (4.5, T.TURRET_TOP, 9)),
               L(f'Floor 3 y={F3}: guard room, archive', (tx0 + 0.5, F3 + 1.5, tz0)),
               L(f'Floor 1 y={F1}: storage', (tx0 + 0.5, F1 + 1.5, tz0)),
               L(f'Wing roof y={T.WING_ROOF}: parapet, merlons', (3.5, T.WING_ROOF + 1, 2)),
               L(f'Hall y={F0} at lane level, door', (T.DOOR_X[0] + 0.5, F0 + 1, 2)),
               L(f'Crown parapet y={R}, merlons y={R + 1}', (12.5, R + 1, tz0)),
               L(f'Vault y={F4} (blind walls)', (12.5, F4 + 2, tz0)),
               L(f'Floor 2 y={F2}: shulker and block store', (12.5, F2 + 1, tz0)),
               L('Pilaster', (T.PILASTERS[1] + 0.5, F0 + 1.5, 2)),
               L('Barred windows over the trading desk', (10.5, F0 + 3, 2)),
               L(f'Plot edge x {T.PLOT}', (T.PLOT, G - 0.5, 0)),
           ])
    plan_clip = {'x': (-1, T.PLOT), 'z': (-1, T.PLOT)}
    gd = guides(T.PLOT, T.PLOT, T.USABLE, T.USABLE, F0 + 2)
    tl = T.TELLERS
    render(wt, ortho('top'), f'{OUT}/bank_tower_plan_ground.png', scale=SC_T_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): banking hall, trading desk, display cases, counting room, turret',
           note=T_NOTE,
           labels=[
               L('Display cases: frames on plinths', (3.5, F0 + 1, 5.5)),
               L('Double door off the lane', (T.DOOR_X[0] + 0.5, F0, 2.5)),
               L('Banking hall', (6.5, F0, 4.5)),
               L('Door into the stair turret', (T.TURRET_DOOR[0] + 0.5, F0, T.TURRET_DOOR[1] + 0.5)),
               L(f'Turret stair round a newel: {len(tr)} treads to the vault', (T.NEWEL[0] + 0.5, F0 + 1,
                                                                                 T.NEWEL[1] + 0.5)),
               L('Grass strip', (2.5, G, 12)),
               L(f'Teller 1: librarian (lectern): books', (11.5, F0 + 1, tl[0][0] + 0.5)),
               L(f'Teller 2: toolsmith (smithing table): tools', (11.5, F0 + 1, tl[1][0] + 0.5)),
               L('Counter, window, lintel rail', (10.5, F0 + 1, 6.5)),
               L('Door to the counting room', (T.COUNT_DOOR[0] + 0.5, F0, T.COUNT_DOOR[1] + 0.5)),
               L('Counting table: coins in frames, chairs', (10.5, F0 + 0.6, 10.5)),
               L('Ledger, shelves', (12.5, F0 + 1, 8.5)),
               L(f'Plot edge {T.PLOT} x {T.PLOT} (red), usable 12 x 12 (blue)', (T.PLOT, F0 + 2, 14)),
           ])
    floors = (
        ('first', F1, f'Tower floor 1 (cut at y={F1 + 2}): lesser valuables, storage',
         [L('Chests under barrels, labels in frames', (10.5, F1 + 2, 8.5)),
          L('Barrels along the east wall', (12.5, F1 + 2, 10.5)),
          L('South wall: chests, barrels, labels', (10.5, F1 + 2, 12.5))]),
        ('second', F2, f'Tower floor 2 (cut at y={F2 + 2}): shulker boxes, iron and copper blocks',
         [L('Shulker boxes and barrels', (10.5, F2 + 2, 8.5)),
          L('Shulker boxes under barrels', (12.5, F2 + 2, 10.5)),
          L('Iron and copper blocks', (9.5, F2 + 1, 12.5))]),
        ('third', F3, f'Tower floor 3 (cut at y={F3 + 2}): guard room and the ledger archive',
         [L('Armour stand, chest (the guard)', (12.5, F3 + 1, 8.5)),
          L('Ledger archive: bookshelves, lectern', (10.5, F3 + 2, 12.5)),
          L('Barrel', (9.5, F3 + 1, 8.5))]),
    )
    for key, fl, title, own in floors:
        render(wt, ortho('top'), f'{OUT}/bank_tower_plan_{key}.png', scale=SC_T_PLAN, ruler=True, grid=True,
               style=style, clip=dict(plan_clip, y=(fl - 1, fl + 1)), ruler_vfmt=zfmt, title=title, note=T_NOTE,
               labels=own + [
                   L('Landing, door into the tower', (T.CYCLE[1][0] + 0.5, fl, T.CYCLE[1][1] + 0.5)),
                   L('Turret stair: newel, treads, landings', (T.NEWEL[0] + 0.5, fl + 1, T.NEWEL[1] + 0.5)),
               ] + ([L(f'Hall wing roof y={T.WING_ROOF}, parapet', (5.5, T.WING_ROOF, 4.5))] if fl == F1 else []))
    vz = T.VAULT_PIER_Z
    render(wt, ortho('top'), f'{OUT}/bank_tower_plan_vault.png', scale=SC_T_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F4 - 1, F4 + 1)), ruler_vfmt=zfmt,
           title=f'Vault plan (tower top floor, cut at y={F4 + 2}): the vault, the redstone-locked door', note=T_NOTE,
           labels=[
               L('Head of the turret stair', (T.CYCLE[1][0] + 0.5, F4, T.CYCLE[1][1] + 0.5)),
               L('Lock: lever on the pier (turret side)', (tx0 - 0.1, F4 + 2, vz + 0.5)),
               L('Iron doors either side of the iron pier', (tx0 + 0.5, F4 + 2, 12.5)),
               L('Shulker boxes, ender chest', (9.5, F4 + 2, 8.5)),
               L('Beacon on an iron block', (10.5, F4 + 2, 8.5)),
               L('Gold, diamond, emerald blocks, 2 high', (12.5, F4 + 2, 9.5)),
               L('Netherite block', (12.5, F4 + 1, 11.5)),
               L('Ancient debris', (11.5, F4 + 1, 12.5)),
               L('Display case: nether star', (10.5, F4 + 1, 10.5)),
               L('Ladder up to the crown (lookout)', (12.5, F4 + 2, 12.5)),
               L('Chests', (9.5, F4 + 1, 12.5)),
           ])
    cut_ground = {'y': (G - 1, F0 + 2)}
    render(wt, iso('front-right', yaw=28, pitch=52), f'{OUT}/bank_tower_cutaway_ground.png', scale=SC_T_CUT,
           style=style, clip=cut_ground,
           title=f'Hall wing and the tower\'s ground floor cut at y={F0 + 2}', note=T_NOTE,
           labels=[
               L('Display cases: diamond, emerald, gold, book', (3.5, F0 + 1.1, 5.5)),
               L('Banking hall: andesite, diorite lines', (6.5, F0, 4.5)),
               L('Door into the stair turret', (T.TURRET_DOOR[0] + 0.5, F0 + 1, T.TURRET_DOOR[1] + 0.5)),
               L('Turret stair', (tr[1][0] + 0.5, tr[1][1] + 1, tr[1][2] + 0.5)),
               L('Librarian behind window 1; a lintel rail keeps it in', (11.5, F0 + 1.8, tl[0][0] + 0.5)),
               L('Toolsmith behind teller window 2', (11.5, F0 + 1.8, tl[1][0] + 0.5)),
               L('What each sells, in a frame on the counter', (10, F0 + 0.5, tl[1][0] + 0.5)),
               L('Counting room: table, coins, chairs', (10.5, F0 + 0.6, 10.5)),
               L('Shelves and the ledger', (12.5, F0 + 1.5, 9.5)),
           ])
    cut = {'x': (None, tx1 - 1), 'z': (tz0 + 1, None)}
    for key, fl, title, own in (
            ('first', F1, 'Tower floor 1 in 3D: chests, barrels, labels', [
                L('Chests under barrels, item-frame labels', (10.5, F1 + 1.5, 12.5)),
                L('Barrels on the east side', (12.5, F1 + 1.5, 10.5)),
                L('Chests along the north wall', (11.5, F1 + 1, 8.5))]),
            ('second', F2, 'Tower floor 2 in 3D: shulker boxes, iron and copper blocks', [
                L('Shulker boxes and barrels', (11.5, F2 + 1, 8.5)),
                L('Iron and copper blocks', (9.5, F2 + 0.5, 12.5)),
                L('Shulker boxes under barrels', (12.5, F2 + 1.5, 10.5))]),
            ('third', F3, 'Tower floor 3 in 3D: the guard room and the ledger archive', [
                L('Bookshelves: the ledger archive', (10.5, F3 + 1.5, 12.5)),
                L('Armour stand (the guard)', (12.5, F3 + 1, 8.5)),
                L('Lectern', (12.5, F3 + 0.8, 11.5))])):
        render(wt, iso('front-right', yaw=30, pitch=42), f'{OUT}/bank_tower_cutaway_{key}.png', scale=SC_T_CUT,
               style=style, clip=dict(cut, y=(fl - 1, fl + 2)), title=f'{title}; north and east walls taken away',
               note=T_NOTE,
               labels=own + [
                   L('Door from the turret landing', (tx0 + 0.5, fl + 1, T.TOWER_DOOR[1] + 0.5)),
                   L('Turret stair (beyond the wall)', (T.NEWEL[0] + 0.5, fl + 2, T.NEWEL[1] + 0.5)),
               ])
    render(wt, iso('front-right', yaw=30, pitch=40), f'{OUT}/bank_tower_cutaway_vault.png', scale=SC_T_CUT,
           style=style, clip=dict(cut, x=(None, tx1 - 1), y=(F4 - 1, F4 + 3)),
           title='The vault (tower top floor) in 3D; north and east walls taken away', note=T_NOTE,
           labels=[
               L('Iron doors: no handle, opened only by redstone', (tx0 + 0.5, F4 + 1, 12.5), 'left'),
               L('Iron pier between the doors, the lever beyond', (tx0 + 0.5, F4 + 1.5, vz + 0.5), 'left'),
               L('Stone button inside: the way out', (tx0 + 1, F4 + 1.5, vz + 0.5), 'left'),
               L('Shulker box, ender chest, beacon', (9.5, F4 + 1.5, 8.5), 'left'),
               L('Display case: nether star', (10.5, F4 + 1.1, 10.5), 'left'),
               L('Ladder up to the crown', (12.5, F4 + 3, 12.5), 'right'),
               L('Chests', (9.5, F4 + 0.8, 12.5), 'right'),
               L('Ancient debris, netherite beside it', (11.5, F4 + 1, 12.5), 'right'),
               L('Bullion: gold, diamond, emerald, 2 high', (12.5, F4 + 1.5, 9.5), 'right'),
           ])
    sz = T.VAULT_PIER_Z
    render(wt, ortho('front'), f'{OUT}/bank_tower_section.png', scale=SC_T_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-1, T.PLOT), 'z': (sz, T.PLOT), 'y': (G - 2, None)},
           title=f'Section at z={sz} through the turret stair and the vault stack (looking south)',
           note=(f'hall y={F0}, tower floors y={F1}, {F2}, {F3}, vault y={F4}, roof y={R}; floors 2 thick; the turret '
                 f'stair rises 6 a floor with landings round to each door; {T_FOOT}'),
           labels=[
               L(f'Turret top y={T_TOP}', (4.5, T_TOP, sz)),
               L('Newel stair: treads and landings', (4.5, F2 + 2, sz)),
               L('The newel', (T.NEWEL[0] + 0.5, F1 + 3, sz)),
               L('Turret door from the hall', (5.5, F0 + 1, sz)),
               L('Vault door: the iron pier, lever on the turret side', (tx0 + 0.5, F4 + 1, sz), 'left'),
               L(f'Crown y={R}: the lookout, up the ladder', (12.5, R + 1, sz)),
               L(f'Vault y={F4}: bullion, beacon, case', (10.5, F4 + 1, sz)),
               L(f'Floor 3 y={F3}: guard room, archive', (10.5, F3 + 1, sz)),
               L(f'Floor 2 y={F2}: shulker and block store', (10.5, F2 + 1, sz)),
               L(f'Floor 1 y={F1}: storage', (10.5, F1 + 1, sz)),
               L(f'Ground y={F0}: counting room', (10.5, F0 + 0.6, sz)),
           ])


# ================================================================== courtyard bank (concept D)
wd, di = D.build()
DX, DZ = D.USABLE_X, D.USABLE_Z
D_TOP = D.TURRET_TOP + 3
D_FOOT = (f'FOUR {D.PLOT} x {D.PLOT} plots, 2 x 2 ({D.SITE_X} x {D.SITE_Z}, four chunks, one datum, no seam): '
          f'everything above grade on the usable 28 x 28 (x, z {DX[0]}..{DX[1]})')
D_NOTE = (f'{D_FOOT}; ranges to y={D.RANGE_ROOF + 1}, corner towers to y={D.CORNER_TOP + 2}, vault tower crown '
          f'y={D.VT_ROOF}, turret to y={D_TOP}; ground y={D.F0}, first floor y={D.F1}, vault y={D.F4}; design y = '
          'in-game Y; sizes ESTIMATE except the plot rules')


def courtyard():
    G, F0, F1, F2, F3, F4, R = D.GROUND, D.F0, D.F1, D.F2, D.F3, D.F4, D.VT_ROOF
    vx0, vx1, vz0, vz1 = D.VT
    ground = {'y': (G - 1, None)}
    tr = di['treads']
    render(wd, iso('front-right', yaw=28, pitch=26), f'{OUT}/bank_courtyard_iso_front.png', scale=SC_D_ISO,
           style=style, clip=ground, title='Concept D, the courtyard bank, on 2 x 2 plots: from the front', note=D_NOTE,
           labels=[
               L(f'Stair turret to y={D_TOP}', (9, D.TURRET_TOP + 2, 22)),
               L(f'Vault tower 8 x 8: the vault at y={F4}, crown y={R}', (vx0 + 3.5, R + 1.5, vz0)),
               L(f'Corner towers 7 x 7 to y={D.CORNER_TOP + 2}', (2, D.CORNER_TOP + 1, 2)),
               L('Gate towers either side of the gate', (12, D.GATE_TOP + 1, 2)),
               L('Portcullis (iron bars, raised) in the gate arch', (15.5, F0 + 3.5, 3)),
               L('Step up from the lane onto the podium', (15.5, G + 0.5, 2)),
               L(f'Gravel lane: the {D.BORDER}-block border', (1, G, 1)),
               L('Crenellated wall-walk on every range', (21.5, D.RANGE_ROOF, 6)),
               L('Counting room windows (over the gate)', (21, F1 + 2, 3)),
               L('East range: storage, two floors', (29, F1 + 1.5, 16)),
               L('Deepslate bands at the floor slabs', (29, F1 - 1.5, 5)),
               L(f'Edge of the four plots ({D.SITE_X} x {D.SITE_Z})', (D.SITE_X, G - 0.5, 20)),
           ])
    render(wd, iso('back-left', yaw=28, pitch=30), f'{OUT}/bank_courtyard_iso_rear.png', scale=SC_D_ISO,
           style=style, clip=ground, title='Courtyard bank: from the back', note=D_NOTE,
           labels=[
               L('Vault tower: its back is the back wall', (15.5, F2 + 2, vz1 + 1)),
               L('Crown of the vault tower', (vx1 + 1, R + 1.5, vz1 + 1)),
               L('Archive slits', (21.5, F0 + 3, 29)),
               L('Stair turret beside the vault tower', (8, D.TURRET_TOP, 25)),
               L('Back-west tower: the coin store', (2, F0 + 3, 26)),
               L('West range: the two-storey banking hall', (3, F1 + 1, 16)),
               L('Gravel lane round all four plots', (1, G, 12)),
           ])
    render(wd, ortho('front'), f'{OUT}/bank_courtyard_front.png', scale=SC_D_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title=f'Courtyard bank: front elevation (x 0..{D.SITE_X - 1})', note=D_NOTE,
           labels=[
               L(f'Turret merlons y={D.TURRET_TOP + 2}', (8.5, D.TURRET_TOP + 2, 22)),
               L(f'Corner tower: parapet y={D.CORNER_TOP}, merlons y={D.CORNER_TOP + 1}', (2.5, D.CORNER_TOP + 1.5, 2)),
               L(f'Range parapet y={D.RANGE_ROOF}, merlons y={D.RANGE_ROOF + 1}', (10.5, D.RANGE_ROOF + 0.5, 3)),
               L(f'Counting room y={F1}', (10.5, F1 + 1.5, 3)),
               L(f'Guard room y={F0} (slit)', (10.5, F0 + 1.5, 3)),
               L(f'Gate tower roof y={D.GATE_TOP}', (13.5, D.GATE_TOP + 1, 2)),
               L(f'Crown parapet y={R}, merlons y={R + 1}', (vx1 + 0.5, R + 2, vz0)),
               L(f'Vault y={F4} (blind)', (vx1 - 0.5, F4 + 2, vz0)),
               L(f'Portcullis in the arch: passage {D.GATE_ROWS} rows', (16.5, F0 + 3.5, 3)),
               L('Gate step', (16.5, G + 0.5, 2)),
               L(f'Edge x {D.SITE_X}', (D.SITE_X, G - 0.5, 0)),
           ])
    plan_clip = {'x': (-1, D.SITE_X), 'z': (-1, D.SITE_Z)}
    gd = guides(D.SITE_X, D.SITE_Z, D.USABLE_X, D.USABLE_Z, F0 + 2)
    tl = D.TELLERS
    render(wd, ortho('top'), f'{OUT}/bank_courtyard_plan_ground.png', scale=SC_D_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): gate, courtyard, banking hall, storage, vault tower',
           note=D_NOTE,
           labels=[
               L('Guard tower', (5.5, F0 + 1, 5.5)),
               L('Guard room: armour stands', (10.5, F0 + 1, 4.5)),
               L('Gate passage, portcullis in the arch', (15.5, F0, 5.5)),
               L(f'Teller 1: librarian (lectern)', (4.5, F0 + 1, tl[0][0] + 0.5)),
               L(f'Teller 2: toolsmith (smithing table)', (4.5, F0 + 1, tl[1][0] + 0.5)),
               L(f'Teller 3: weaponsmith (grindstone)', (4.5, F0 + 1, tl[2][0] + 0.5)),
               L(f'Teller 4: cartographer', (4.5, F0 + 1, tl[3][0] + 0.5)),
               L('Banking hall, two storeys tall', (7.5, F0, 15.5)),
               L('Display cases under the windows', (8.5, F0 + 1, 18.5), 'left'),
               L('Coin store (back-west tower)', (5.5, F0 + 1, 26.5)),
               L('Stair turret: newel stair to the vault', (D.NEWEL[0] + 0.5, F0 + 1, D.NEWEL[1] + 0.5)),
               L('Porter\'s lodge: stair up to the counting room', (21.5, F0 + 1, 7.5)),
               L('Courtyard 12 x 12', (13.5, G + 1, 13.5)),
               L('Storage: chest rows, labels', (25.5, F0 + 2, 14.5)),
               L('Back-east tower store', (26.5, F0 + 1, 26.5)),
               L('Archive: bookshelves', (22.5, F0 + 1, 25.5)),
               L('Vault tower ground floor: chests, labels', (15.5, F0 + 2, 27.5)),
               L('Plot edges (red), usable 28 x 28 (blue)', (D.SITE_X, F0 + 2, 30)),
           ])
    render(wd, ortho('top'), f'{OUT}/bank_courtyard_plan_first.png', scale=SC_D_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 1)), ruler_vfmt=zfmt,
           title=f'First-floor plan (cut at y={F1 + 2}): counting room over the gate, storage, vault tower floor 1',
           note=D_NOTE,
           labels=[
               L('Closet: chests (front-west tower)', (4.5, F1 + 1, 3.5)),
               L('Shelves', (10.5, F1 + 2, 4.5)),
               L('Ledger', (D.LEDGER[0] + 0.5, F1 + 1, D.LEDGER[1] + 0.5)),
               L('Counting table over the gate: coins in frames, chairs', (15.5, F1 + 0.6, 6.5)),
               L('Stair turret', (D.NEWEL[0] + 0.5, F1 + 1, D.NEWEL[1] + 0.5)),
               L('Head of the lodge stair, rail', (D.LODGE_ARRIVE[0] + 0.5, F1, D.LODGE_ARRIVE[1] + 0.5)),
               L('Front-east tower: barrels, on to the east range', (28.5, F1 + 1, 4.5)),
               L('Bulk storage: chest rows, labels', (25.5, F1 + 2, 15.5)),
               L('Back-east tower store', (26.5, F1 + 1, 26.5)),
               L('Vault tower floor 1: shulker boxes, iron, ender chest', (17.5, F1 + 2, 26.5), 'left'),
           ])
    zoom = {'x': (D.TURRET[0] - 1, vx1 + 1), 'z': (vz0 - 1, vz1 + 1)}
    vz = D.VAULT_PIER_Z
    render(wd, ortho('top'), f'{OUT}/bank_courtyard_plan_second.png', scale=SC_D_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'Wall-walk level (cut at y={F2 + 2}): the range roofs and the vault tower\'s armoury',
           note=D_NOTE,
           labels=[
               L('Corner tower (solid above its rooms)', (5.5, F2 + 1, 5.5)),
               L('Wall-walk behind the crenellated parapet', (6, F2 - 1, 15.5)),
               L('Gate towers', (13.5, F2 + 1, 3.5)),
               L('Range roof, coped courtyard parapet', (22.5, F2, 12.5)),
               L('Armoury: armour stands, chests, lectern', (17.5, F2 + 1, 24.5)),
               L('Landing, door into the vault tower', (D.CYCLE[1][0] + 0.5, F2, D.CYCLE[1][1] + 0.5)),
               L('Stair turret', (D.NEWEL[0] + 0.5, F2 + 1, D.NEWEL[1] + 0.5)),
           ])
    render(wd, ortho('top'), f'{OUT}/bank_courtyard_plan_third.png', scale=SC_D_ZOOM, ruler=True, grid=True,
           style=style, clip=dict(zoom, y=(F3 - 1, F3 + 1)), ruler_vfmt=zfmt,
           title=f'Vault tower floor 3 (cut at y={F3 + 2}): the metal store', note=D_NOTE,
           labels=[
               L('Landing, door into the tower', (D.CYCLE[1][0] + 0.5, F3, D.CYCLE[1][1] + 0.5)),
               L('Turret stair round the newel', (D.NEWEL[0] + 0.5, F3 + 1, D.NEWEL[1] + 0.5)),
               L('Iron and copper blocks, shulker boxes on them', (18.5, F3 + 2, 25.5)),
               L('Shulker boxes under barrels', (15.5, F3 + 2, 27.5)),
           ])
    render(wd, ortho('top'), f'{OUT}/bank_courtyard_plan_vault.png', scale=SC_D_ZOOM, ruler=True, grid=True,
           style=style, clip=dict(zoom, y=(F4 - 1, F4 + 1)), ruler_vfmt=zfmt,
           title=f'Vault plan (vault tower floor 4, cut at y={F4 + 2}): the vault, the redstone-locked door',
           note=D_NOTE,
           labels=[
               L('Head of the turret stair', (D.CYCLE[1][0] + 0.5, F4, D.CYCLE[1][1] + 0.5)),
               L('Lock: lever on the pier (turret side)', (vx0 - 0.1, F4 + 2, vz + 0.5)),
               L('Iron doors either side of the iron pier', (vx0 + 0.5, F4 + 2, vz + 1.5)),
               L('Ladder up to the crown', (vx0 + 1.5, F4 + 2, vz1 - 0.5), 'left'),
               L('Shulker boxes, ender chest', (15.5, F4 + 1, vz0 + 1.5)),
               L('Display-case island: frames on top', (16, F4 + 1, 25)),
               L('Bullion: gold, diamond, emerald, 2 high', (18.5, F4 + 2, 23.5)),
               L('Netherite, ancient debris', (18.5, F4 + 1, 26.5)),
               L('Beacon on an iron block, chests', (15.5, F4 + 2, vz1 - 0.5)),
           ])
    render(wd, iso('front-right', yaw=26, pitch=50), f'{OUT}/bank_courtyard_cutaway_ground.png', scale=SC_D_CUT,
           style=style, clip={'y': (G - 1, F0 + 2)},
           title=f'Ground floor cut at y={F0 + 2}: every room round the courtyard', note=D_NOTE,
           labels=[
               L('Tellers along the outer wall, each beside its job block', (4.5, F0 + 1.8, tl[1][0] + 0.5)),
               L('Lintel rail over the teller windows', (5.5, F0 + 2.5, 18.5)),
               L('Display cases under the courtyard windows', (8.5, F0 + 1.1, 12.5)),
               L('Coin store', (5.5, F0 + 0.8, 27.5)),
               L('Guard room: armour stands', (9.5, F0 + 1, 4.5)),
               L('Gate passage', (15.5, F0, 5.5)),
               L('Porter\'s lodge: the stair up', (21.5, F0 + 2, 6.5)),
               L('Courtyard paving, the walk to the vault tower', (15.5, G + 1, 15.5)),
               L('Stair turret', (D.NEWEL[0] + 0.5, F0 + 2, D.NEWEL[1] + 0.5), 'left'),
               L('Vault tower store: chests, labels', (14.5, F0 + 1.5, 27.5)),
               L('Archive: bookshelves', (22.5, F0 + 2, 25.5), 'left'),
               L('Storage: chest rows, island, barrels', (25.5, F0 + 2, 15.5)),
               L('Back-east tower store', (26.5, F0 + 1.5, 27.5)),
           ])
    render(wd, iso('front-right', yaw=26, pitch=48), f'{OUT}/bank_courtyard_cutaway_first.png', scale=SC_D_CUT,
           style=style, clip={'y': (F1 - 1, F1 + 2)},
           title=f'First floor cut at y={F1 + 2}: the counting room, the storage, vault tower floor 1', note=D_NOTE,
           labels=[
               L('Closet in the front-west tower', (4.5, F1 + 1, 3.5)),
               L('Shelves and the ledger', (10.5, F1 + 1.5, 4.5)),
               L('Counting table: coins in frames, chairs', (15.5, F1 + 0.6, 6.5)),
               L('Head of the lodge stair, rail', (21.5, F1 + 1, 7.5)),
               L('Bulk storage: chests, barrels, labels', (25.5, F1 + 2, 15.5)),
               L('Back-east tower store', (26.5, F1 + 1.5, 26.5)),
               L('Vault tower floor 1: shulker boxes, ender chest', (17.5, F1 + 1.5, 26.5)),
               L('Stair turret', (D.NEWEL[0] + 0.5, F1 + 2, D.NEWEL[1] + 0.5)),
           ])
    zc = {'x': (D.TURRET[0] + 1, vx1 - 1), 'z': (vz0 + 1, vz1 - 1)}
    for key, fl, title, own in (
            ('second', F2, 'Vault tower floor 2 in 3D: the guard room and armoury', [
                L('Armour stands', (18.5, F2 + 1, 24.5)),
                L('Chests', (14.5, F2 + 0.8, 27.5)),
                L('Lectern: the watch log', (18.5, F2 + 0.8, 27.5)),
                L('Sword and shield in frames', (18.5, F2 + 2.5, 25))]),
            ('third', F3, 'Vault tower floor 3 in 3D: the metal store', [
                L('Iron and copper blocks, shulker boxes on them', (18.5, F3 + 1.5, 25.5)),
                L('Shulker boxes under barrels', (15.5, F3 + 1.5, 27.5))])):
        render(wd, iso('front-right', yaw=30, pitch=42), f'{OUT}/bank_courtyard_cutaway_{key}.png',
               scale=SC_D_ZOOM, style=style, clip=dict(zc, y=(fl - 1, fl + 2)),
               title=f'{title}; the turret and tower walls cut away', note=D_NOTE,
               labels=own + [
                   L('Door from the turret landing', (vx0 + 0.5, fl + 1, D.TOWER_DOOR[1] + 0.5)),
                   L('Turret stair round the newel', (D.NEWEL[0] + 0.5, fl + 2, D.NEWEL[1] + 0.5)),
               ])
    render(wd, iso('front-right', yaw=30, pitch=40), f'{OUT}/bank_courtyard_cutaway_vault.png', scale=SC_D_ZOOM,
           style=style, clip=dict(zc, y=(F4 - 1, F4 + 3)),
           title='The vault (vault tower floor 4) in 3D; the walls cut away', note=D_NOTE,
           labels=[
               L('Lock: lever on the pier, turret side', (vx0 - 0.1, F4 + 1.5, vz + 0.5)),
               L('Iron doors either side of the iron pier', (vx0 + 0.5, F4 + 1, vz + 1.5)),
               L('Shulker boxes, ender chest', (15.5, F4 + 1, vz0 + 1.5), 'left'),
               L('Display-case island', (15.5, F4 + 1.1, 25)),
               L('Bullion 2 high, frames over it', (18.5, F4 + 1.5, 23.5)),
               L('Netherite, ancient debris', (18.5, F4 + 0.8, 26.5)),
               L('Beacon on an iron block', (15.5, F4 + 1.5, vz1 - 0.5)),
               L('Ladder up to the crown', (vx0 + 1.5, F4 + 3, vz1 - 0.5)),
           ])
    sx = 15
    render(wd, ortho('right'), f'{OUT}/bank_courtyard_section.png', scale=SC_D_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, sx), 'z': (-1, D.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at x={sx} on the gate axis through the vault stack (looking west)',
           note=(f'ground y={F0}, first floor y={F1}, wall-walk y={D.RANGE_ROOF}, vault tower floors y={F2}, {F3}, '
                 f'vault y={F4}, crown y={R}; floors 2 thick; {D_FOOT}'),
           labels=[
               L('Steps, portcullis, gate passage', (sx, F0 + 1, 3.5)),
               L(f'Counting room y={F1} over the gate', (sx, F1 + 1, 6.5)),
               L(f'Wall-walk y={D.RANGE_ROOF}', (sx, D.RANGE_ROOF + 1, 6)),
               L('Inner gate door', (sx, F0 + 1, D.IN[0] + 0.5)),
               L('Courtyard', (sx, G + 1, 15.5)),
               L(f'Turret top y={D_TOP} (beyond)', (sx, D_TOP, 24)),
               L(f'Crown y={R}', (sx, R + 1, vz1 + 0.5)),
               L(f'Vault y={F4}: island, beacon, bullion', (sx, F4 + 1, 24.5)),
               L(f'Floor 3 y={F3}: metal store', (sx, F3 + 1, 25.5)),
               L(f'Floor 2 y={F2}: armoury', (sx, F2 + 1, 24.5)),
               L(f'Floor 1 y={F1}: shulker boxes', (sx, F1 + 1, 26.5)),
               L(f'Ground y={F0}: chests (door from the courtyard)', (sx, F0 + 1, 24.5)),
           ])


# ================================================================== comparison
def comparison():
    """The four banks on one ground, the same scale, left to right: small,
    tower (one plot each), large (two plots), courtyard (2 x 2)."""
    ws, _ = S.build()
    wl, _ = K.build()
    out = World()
    sites = []
    x = 0
    for w, kit, sx in ((ws, S, S.PLOT), (wt, T, T.PLOT), (wl, K, K.SITE_X), (wd, D, D.SITE_X)):
        for (bx, by, bz), b in w.blocks.items():
            out.blocks[(bx + x, by, bz)] = b
        sites.append(x)
        x += sx + CMP_GAP
    xs, xt, xl, xd = sites
    render(out, iso('front-right', yaw=22, pitch=24), f'{OUT}/bank_compared.png', scale=SC_CMP, style=style,
           clip={'y': (S.GROUND - 1, None)},
           title='The four bank concepts side by side, same scale',
           note=(f'left to right: A small bank (one plot, {len(ws)} blocks, to y={S.TOWER_TOP + 2}); C tower bank '
                 f'(one plot, {len(wt)} blocks, to y={T.TURRET_TOP + 3}); B large bank (two plots side by side, '
                 f'{len(wl)} blocks, to y={K.TOWER_TOP + 2}); D courtyard bank (2 x 2 plots, {len(wd)} blocks, to '
                 f'y={D.TURRET_TOP + 3}); blocks include the pad and lane'),
           labels=[
               L(f'A small: one plot, 10 x 10 block, 3 x 3 towers', (xs + 2.5, S.TOWER_TOP + 1, 2)),
               L('A small: two-column portico', (xs + S.COLUMNS[0] + 0.5, S.F0 + 4, S.COL_Z)),
               L(f'C tower: one plot, 7 x 7 vault tower to y={T.TURRET_TOP + 3}, low hall wing', (xt + 4.5, T.TURRET_TOP + 2, 9)),
               L('B large: two plots, six-column colonnade', (xl + K.COLUMNS[2] + 0.5, K.F0 + 6, K.COL_Z)),
               L('B large: attic strongroom, 5 x 5 towers', (xl + 15.5, K.ATTIC_ROOF + 1, K.Z0)),
               L(f'D courtyard: 2 x 2 plots, vault tower to y={D.VT_ROOF + 2}', (xd + 15.5, D.VT_ROOF + 2, D.VT[2])),
               L('D courtyard: gatehouse with a portcullis', (xd + 13, D.GATE_TOP + 1, 2)),
               L('D courtyard: ranges round a courtyard, corner towers', (xd + 29, D.CORNER_TOP + 1, 9)),
               L(f'One plot = {S.PLOT} x {S.PLOT}', (xs, S.GROUND - 0.5, 8)),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('tower', 'courtyard', 'comparison')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... bank_concepts.py tower` while editing
    if 'tower' in which:
        tower()
    if 'courtyard' in which:
        courtyard()
    if 'comparison' in which:
        comparison()


if __name__ == "__main__":
    main()
