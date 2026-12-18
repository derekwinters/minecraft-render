"""Bank concepts C (rotunda bank, one plot) and D (terrace bank, two plots
side by side): renders, and the four banks side by side.

    python -m blockrender scenes/greymantle/bank/bank_concepts.py

    out/bank_rotunda_iso_front.png        the rotunda from the front-right: plinth, drum, upper drum, stepped dome
    out/bank_rotunda_iso_rear.png         from the back-left
    out/bank_rotunda_front.png            front elevation with rulers (in-game Y)
    out/bank_rotunda_plan_ground.png      ground plan: the round hall, the circular counter round the pier
    out/bank_rotunda_plan_first.png       the ring floor: counting room and storage, the two flights
    out/bank_rotunda_plan_vault.png       the upper drum: antechamber, vault door, vault
    out/bank_rotunda_cutaway_ground.png   the round hall and its four tellers in 3D
    out/bank_rotunda_cutaway_first.png    the ring floor in 3D
    out/bank_rotunda_cutaway_vault.png    the vault in 3D
    out/bank_rotunda_section.png          section at z 8 through the pier, the vault door and the beacon
    out/bank_terrace_iso_front.png        the terrace bank from the front-right: three steps to the strongbox
    out/bank_terrace_iso_rear.png         from the back-left
    out/bank_terrace_front.png            front elevation with rulers
    out/bank_terrace_plan_ground.png      ground plan: the trading hall, the long counter, the cases
    out/bank_terrace_plan_first.png       tier 2 and terrace 1: counting room, storage, external stairs
    out/bank_terrace_plan_vault.png       the summit and terrace 2: antechamber, vault door, vault
    out/bank_terrace_cutaway_ground.png   the trading hall in 3D
    out/bank_terrace_cutaway_first.png    tier 2 in 3D
    out/bank_terrace_cutaway_vault.png    the strongbox in 3D
    out/bank_terrace_section.png          section at x 14 through the vault door and the three tiers
    out/bank_compared.png                 all four banks side by side, same scale

All dimensions are the named constants in bank_rotunda_kit.py,
bank_terrace_kit.py (and bank_small_kit.py, bank_large_kit.py for the
comparison) with their ESTIMATE / COUNT / USER tags.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_small_kit as S                            # noqa: E402
import bank_large_kit as K                            # noqa: E402
import bank_rotunda_kit as R                          # noqa: E402
import bank_terrace_kit as T                          # noqa: E402
from blockrender import World, render, iso, ortho, Style      # noqa: E402
from blockrender import L as _L                                # noqa: E402


def L(text, at, side='auto'):
    """A label; `side` only where the automatic side would cross leaders."""
    return _L(text, at, side)


OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_R_ISO, SC_R_FRONT, SC_R_PLAN, SC_R_CUT, SC_R_SEC = 46, 44, 70, 64, 44   # ESTIMATE (view only): rotunda px/block
SC_T_ISO, SC_T_FRONT, SC_T_PLAN, SC_T_CUT, SC_T_ZOOM, SC_T_SEC = 44, 44, 56, 52, 72, 52   # ESTIMATE: terrace bank
SC_CMP = 20              # ESTIMATE (view only): the comparison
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


# ================================================================== rotunda bank (concept C)
wr, ri = R.build()
RU0, RU1 = R.USABLE
R_FOOT = (f'ONE {R.PLOT} x {R.PLOT} plot (one chunk): everything above grade on the usable 12 x 12 '
          f'(x, z {RU0}..{RU1}) inside the {R.BORDER}-block gravel lane')
R_NOTE = (f'{R_FOOT}; round: plinth storey {R.D_PLINTH} across, drum {R.D_DRUM}, upper drum {R.D_UPPER}, dome to '
          f'y={R.TOP}; hall y={R.F0}, ring floor y={R.F1}, vault y={R.F2}; design y = in-game Y; '
          'sizes ESTIMATE except the plot rules')


def rotunda():
    G, F0, F1, F2 = R.GROUND, R.F0, R.F1, R.F2
    ground = {'y': (G - 1, None)}
    tl = R.TELLERS
    cust = R.teller_customers()
    render(wr, iso('front-right', yaw=35, pitch=22), f'{OUT}/bank_rotunda_iso_front.png', scale=SC_R_ISO,
           style=style, clip=ground, title='Concept C, the rotunda bank, on one plot: from the front', note=R_NOTE,
           labels=[
               L(f'Diorite cap y={R.TOP}', (8, R.TOP + 0.5, 7)),
               L(f'Stepped dome: deepslate tiles, y={R.DOME_Y}..{R.TOP - 1}', (4, R.DOME_Y + 3, 5)),
               L(f'Upper drum {R.D_UPPER} across: the windowless vault y={F2}', (13.9, F2 + 3, 7.5)),
               L('Blind slits (deepslate): no openings to the vault', (8.9, F2 + 2, 2)),
               L(f'Corbel table y={R.CORBEL_Y}: the upper drum steps out', (12.9, R.CORBEL_Y + 0.5, 10.5)),
               L(f'Drum {R.D_DRUM} across: the ring floor y={F1}', (12.9, F1 + 3, 7.5)),
               L('Eight tall slits (barred), y=102..105', (6.5, F1 + 2, 3)),
               L(f'Diorite string course y={R.STRING_Y}', (3.1, R.STRING_Y + 0.5, 6.5)),
               L(f'Sloped weathering y={R.WEATHERING_Y}: the plinth steps in', (12.9, R.WEATHERING_Y + 0.5, 11.5)),
               L(f'Plinth storey {R.D_PLINTH} across: the round hall', (13.9, F0 + 2, 7.5)),
               L('Deep portal: diorite jambs, a step up', (7, F0 + 3.5, 2)),
               L(f'Gravel lane: the {R.BORDER}-block plot border', (1, G, 1)),
               L(f'Plot edge: {R.PLOT} x {R.PLOT}', (R.PLOT, G - 0.5, 4)),
           ])
    render(wr, iso('back-left', yaw=35, pitch=26), f'{OUT}/bank_rotunda_iso_rear.png', scale=SC_R_ISO, style=style,
           clip=ground, title='Rotunda bank: from the back', note=R_NOTE,
           labels=[
               L('Stepped dome (no merlons, no towers)', (9, R.DOME_Y + 3, 11)),
               L('Upper drum: the vault, blind slits', (3, F2 + 2.5, 11)),
               L('Corbel table', (2.5, R.CORBEL_Y + 0.5, 9)),
               L('Drum: the slits light the stair', (3, F1 + 2, 9.5)),
               L('Weathering and string course', (2.5, R.WEATHERING_Y + 0.5, 11)),
               L('Plinth storey: slits into the hall', (7.5, F0 + 2, 14)),
               L('The corners of the 12 x 12 stay grass', (2.6, G, 13.4)),
           ])
    render(wr, ortho('front'), f'{OUT}/bank_rotunda_front.png', scale=SC_R_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Rotunda bank: front elevation (plot frame x 0..15)', note=R_NOTE,
           labels=[
               L(f'Cap y={R.TOP}', (8, R.TOP + 0.5, 7)),
               L(f'Dome: rings of {", ".join(str(d) for d in R.DOME)}, y={R.DOME_Y}..{R.TOP - 1}', (5, R.DOME_Y + 2, 5)),
               L(f'Upper drum y={F2 - 1}..{R.CEILING} (the vault)', (3, F2 + 3, 6)),
               L(f'Corbel table y={R.CORBEL_Y}', (2.5, R.CORBEL_Y + 0.5, 6)),
               L(f'Drum y={R.WEATHERING_Y}..{R.CORBEL_Y}, slits y={F1}..{F1 + 3}', (6.5, F1 + 2, 3)),
               L(f'String course y={R.STRING_Y}', (12.5, R.STRING_Y + 0.5, 6)),
               L(f'Weathering y={R.WEATHERING_Y}', (13.5, R.WEATHERING_Y + 0.5, 6)),
               L(f'Plinth storey y={G}..{R.WEATHERING_Y - 1}', (13.5, F0 + 4, 6)),
               L(f'Portal: step y={G}, hall y={F0}', (8, F0 + 1, 2)),
               L(f'Plot edge x {R.PLOT}', (R.PLOT, G - 0.5, 0)),
           ])
    plan_clip = {'x': (-1, R.PLOT), 'z': (-1, R.PLOT)}
    gd = guides(R.PLOT, R.PLOT, R.USABLE, R.USABLE, F0 + 2)
    render(wr, ortho('top'), f'{OUT}/bank_rotunda_plan_ground.png', scale=SC_R_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): the round hall, the circular counter round the pier',
           note=R_NOTE,
           labels=[
               L('Portal and double door', (7.5, F0, 2.5)),
               L('Teller 1 (north): librarian, lectern', (tl[0][0][0] + 0.5, F0 + 1, tl[0][0][1] + 0.5), 'left'),
               L('Teller 2 (east): toolsmith, smithing table', (tl[1][0][0] + 0.5, F0 + 1, tl[1][0][1] + 0.5)),
               L('Teller 3 (south): cartographer', (tl[2][0][0] + 0.5, F0 + 1, tl[2][0][1] + 0.5)),
               L('Teller 4 (west): weaponsmith, grindstone', (tl[3][0][0] + 0.5, F0 + 1, tl[3][0][1] + 0.5)),
               L('The central pier (2 x 2)', (8, F0 + 1, 8)),
               L('Counter with the teller window, lintel rail over', (cust[0][0] + 0.5, F0 + 1, 5.5), 'left'),
               L('Display cases in the ring', (4.5, F0 + 1, 4.5)),
               L('Display case', (12.5, F0 + 1, 6.5)),
               L(f'Flight A: {len(R.FLIGHT_A)} treads round the back', (11.5, F0 + 1, 10.5)),
               L('Ring walk round the counter', (3.5, F0, 8.5)),
               L(f'Plot edge {R.PLOT} x {R.PLOT} (red), usable 12 x 12 (blue)', (R.PLOT, F0 + 2, 14)),
           ])
    render(wr, ortho('top'), f'{OUT}/bank_rotunda_plan_first.png', scale=SC_R_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 1)), ruler_vfmt=zfmt,
           title=f'Ring floor (cut at y={F1 + 2}): counting room and storage round the pier', note=R_NOTE,
           labels=[
               L('Counting table: coins in frames, chairs', (8.5, F1 + 0.6, 5.1)),
               L('Ledger', (R.LEDGER[0] + 0.5, F1 + 1, R.LEDGER[1] + 0.5)),
               L('Shelves', (6.5, F1 + 1, 4.5)),
               L('Shulker boxes', (10.5, F1 + 1, 5.8)),
               L('Storage: chests under barrels, labels in frames', (11.5, F1 + 2, 7.5)),
               L('Chests along the stairwell (the rail)', (8.5, F1 + 2, 10.5)),
               L('Head of flight A', (6.5, F1, 11.5)),
               L(f'Flight B: {len(R.FLIGHT_B)} treads up the west side', (4.5, F1 + 1, 8.5)),
               L('The pier', (8, F1 + 1, 8)),
               L('Slits in the drum (8)', (3.5, F1 + 1, 6.5)),
           ])
    pz = R.VAULT_PIER_Z
    render(wr, ortho('top'), f'{OUT}/bank_rotunda_plan_vault.png', scale=SC_R_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'Vault plan (upper drum, cut at y={F2 + 2}): antechamber, vault door, vault', note=R_NOTE,
           labels=[
               L('Head of flight B: the antechamber', (R.ARRIVE_F2[0] + 0.5, F2, R.ARRIVE_F2[1] + 0.5)),
               L('Lock: lever on the pier (antechamber side)', (R.VAULT_WALL_X - 0.1, F2 + 1.5, pz + 0.5)),
               L('Iron doors either side of the iron pier', (R.VAULT_WALL_X + 0.5, F2 + 1.5, pz + 1.5)),
               L('Deepslate wall across the drum', (R.VAULT_WALL_X + 0.5, F2 + 1.5, 11.5)),
               L('Beacon on a 3 x 3 base of precious blocks', (R.BEACON[0] + 0.5, F2 + 2, R.BEACON[1] + 0.5)),
               L('Bullion 2 high round the curved wall', (11.5, F2 + 2, 7.5)),
               L('Netherite block', (10.5, F2 + 1, 5.5)),
               L('Ancient debris', (10.5, F2 + 1, 10.5)),
               L('Chests', (8.5, F2 + 1, 4.5)),
               L('Display case: nether star', (7.5, F2 + 1, 4.5), 'left'),
               L('Shulker boxes, ender chest', (8.5, F2 + 1, 11.5)),
               L('Deepslate lining: vault walls two thick', (12.5, F2 + 1, 9.5)),
           ])
    render(wr, iso('front-right', yaw=30, pitch=58), f'{OUT}/bank_rotunda_cutaway_ground.png', scale=SC_R_CUT * 1.4,
           style=style, clip={'y': (G - 1, F0 + 1), 'x': (1, 14), 'z': (1, 14)},
           title=f'The round hall cut at y={F0 + 1}: the circular counter round the pier', note=R_NOTE,
           labels=[
               L('Weaponsmith behind window 4', (tl[3][0][0] + 0.5, F0 + 1.8, tl[3][0][1] + 0.5), 'left'),
               L('Librarian behind window 1, the lectern beside it', (tl[0][0][0] + 0.5, F0 + 1.8, tl[0][0][1] + 0.5),
                 'left'),
               L('What each sells, in a frame on its counter', (cust[0][0] + 0.5, F0 + 0.5, cust[0][1] + 0.9), 'left'),
               L('Display cases', (4.5, F0 + 1.1, 4.5), 'left'),
               L('Portal, double door', (7.5, F0 + 1, 2.5), 'left'),
               L('Ring walk: andesite, diorite lines', (3.5, F0, 9.5), 'left'),
               L('Flight A curls round the back', (11.5, F0 + 2, 10.5), 'right'),
               L('The pier carries every floor', (8, F0 + 2, 8), 'right'),
               L('Toolsmith behind window 2', (tl[1][0][0] + 0.5, F0 + 1.8, tl[1][0][1] + 0.5), 'right'),
               L('Cartographer behind window 3', (tl[2][0][0] + 0.5, F0 + 1.8, tl[2][0][1] + 0.5), 'right'),
           ])
    render(wr, iso('front-right', yaw=30, pitch=50), f'{OUT}/bank_rotunda_cutaway_first.png', scale=SC_R_CUT * 1.5,
           style=style, clip={'y': (F1 - 1, F1 + 2), 'z': (4, None)},
           title=f'The ring floor cut at y={F1 + 2} and z 4 (the front wall taken away): counting room and storage', note=R_NOTE,
           labels=[
               L('Counting table: gold and emeralds in frames', (7.5, F1 + 1, 5.5)),
               L('Ledger lectern', (R.LEDGER[0] + 0.5, F1 + 1, R.LEDGER[1] + 0.5)),
               L('Shelves', (9.5, F1 + 1.5, 4.5), 'left'),
               L('Chests under barrels, labels', (11.5, F1 + 2, 7.5)),
               L('Chests round the stairwell', (8.5, F1 + 2, 10.5)),
               L('Flight B up the west side', (4.5, F1 + 2, 7.5)),
               L('Slits', (12.5, F1 + 1.5, 6.5)),
               L('The pier', (8, F1 + 2, 8)),
           ])
    render(wr, iso('front-left', yaw=32, pitch=44), f'{OUT}/bank_rotunda_cutaway_vault.png', scale=SC_R_CUT * 1.5,
           style=style, clip={'y': (F2 - 1, F2 + 3), 'z': (4, None), 'x': (3, None)},
           title='The vault (upper drum) in 3D from the front-left, cut at y=111, z 4 and x 3', note=R_NOTE,
           labels=[
               L('Lever on the pier: the lock', (R.VAULT_WALL_X - 0.05, F2 + 1.5, pz + 0.5), 'left'),
               L('Iron doors: no handle, opened only by redstone', (R.VAULT_WALL_X, F2 + 1, pz - 0.5), 'left'),
               L('Antechamber: head of flight B', (R.ARRIVE_F2[0] + 0.5, F2, R.ARRIVE_F2[1] + 0.5), 'left'),
               L('Stairwell (flight B)', (4.5, F2, 8.5), 'left'),
               L('Display case: nether star', (7.5, F2 + 1.05, 4.5), 'left'),
               L('Beacon on its 3 x 3 base', (R.BEACON[0] + 0.5, F2 + 2, R.BEACON[1] + 0.5), 'right'),
               L('Bullion 2 high round the curved wall', (11, F2 + 1.5, 7.5), 'right'),
               L('Totem and elytra in frames on the wall', (11.95, F2 + 2.5, 8.5), 'right'),
               L('Chests', (9.5, F2 + 1, 4.5), 'right'),
               L('Shulker boxes, ender chest', (9.3, F2 + 1, 11.5), 'right'),
               L('Deepslate lining: walls two thick', (12, F2 + 3, 9.5), 'right'),
           ])
    render(wr, ortho('front'), f'{OUT}/bank_rotunda_section.png', scale=SC_R_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-1, R.PLOT), 'z': (pz, R.PLOT), 'y': (G - 2, None)},
           title=f'Section at z={pz} through the pier, the vault door and the beacon (looking south)',
           note=(f'hall y={F0}, ring floor y={F1}, vault y={F2}, dome y={R.DOME_Y}..{R.TOP}; floors 2 thick; '
                 f'{R_FOOT}'),
           labels=[
               L(f'Stepped dome over the vault, cap y={R.TOP}', (8, R.DOME_Y + 3, pz)),
               L('The vault door: iron pier, lever on the antechamber side', (R.VAULT_WALL_X + 0.5, F2 + 1, pz)),
               L('Antechamber: the stairwell', (4.5, F2 + 1, pz)),
               L(f'Vault y={F2}: the beacon on its base', (R.BEACON[0] + 0.5, F2 + 1.5, pz)),
               L('Upper drum on the corbel table', (12.5, R.CORBEL_Y + 0.5, pz)),
               L(f'Ring floor y={F1}: storage', (10.5, F1 + 1, pz)),
               L('Flight B (tread y=106)', (4.5, F1 + 4.5, pz)),
               L('The pier, Y 93..107', (8, F1 - 3, pz)),
               L('West teller\'s grindstone, inside the counter', (6.5, F0 + 0.5, pz)),
               L('Teller (east): toolsmith behind its window', (9.5, F0 + 1, pz)),
               L(f'Hall y={F0}, six rows high', (11.5, F0 + 4, pz)),
               L('Plinth storey wall', (13.5, F0 + 2, pz)),
           ])


# ================================================================== terrace bank (concept D)
wt, ti = T.build()
TX, TZ = T.USABLE_X, T.USABLE_Z
T_FOOT = (f'TWO {T.PLOT} x {T.PLOT} plots side by side ({T.SITE_X} x {T.SITE_Z}, two chunks): everything above '
          f'grade on the usable 28 x 12 (x {TX[0]}..{TX[1]}, z {TZ[0]}..{TZ[1]}), no seam inside')
T_NOTE = (f'{T_FOOT}; tier 1 to y={T.F1 + 1}, tier 2 to y={T.F2 + 1}, strongbox to y={T.LID_TOP}; hall y={T.F0}, '
          f'tier 2 and terrace 1 y={T.F1}, vault and terrace 2 y={T.F2}; design y = in-game Y; sizes ESTIMATE '
          'except the plot rules')


def terrace():
    G, F0, F1, F2 = T.GROUND, T.F0, T.F1, T.F2
    vx0, vx1, vz0, vz1 = T.VAULT
    ground = {'y': (G - 1, None)}
    render(wt, iso('front-right', yaw=30, pitch=24), f'{OUT}/bank_terrace_iso_front.png', scale=SC_T_ISO,
           style=style, clip=ground, title='Concept D, the terrace bank, on two plots: from the front', note=T_NOTE,
           labels=[
               L(f'The strongbox: the vault y={F2}, lid to y={T.LID_TOP}', (15.5, T.LID_TOP, 8.5)),
               L('Iron-block bands and corner straps', (vx1 + 1, T.BANDS[1] + 0.5, vz0 + 2)),
               L('Iron lock plate; deepslate walls two thick, no windows', (15.5, F2 + 2.5, vz0)),
               L(f'Terrace 2 (y={F2}) behind a sloped parapet', (23, F2, 9)),
               L('External stair: terrace 1 to terrace 2', (T.EXT_STAIRS[1] + 0.5, F1 + 3, 8.5)),
               L(f'Tier 2: storage and counting room, y={F1}', (21.5, F1 + 2, T.TIER2[2])),
               L(f'Terrace 1 (y={F1}) at each end', (27, F1, 9)),
               L(f'Tier 1: the trading hall, y={F0}', (24.5, F0 + 4, T.TIER1[2])),
               L('Battered base: deepslate bricks, a sloped course', (28, G + 2.5, 2)),
               L('Portal: diorite jambs, a step up', (14, F0 + 4, 2)),
               L(f'Gravel lane: the {T.BORDER}-block border', (1, G, 1)),
               L(f'Edge of the two plots ({T.SITE_X} x {T.SITE_Z})', (T.SITE_X, G - 0.5, 10)),
           ])
    render(wt, iso('back-left', yaw=30, pitch=28), f'{OUT}/bank_terrace_iso_rear.png', scale=SC_T_ISO, style=style,
           clip=ground, title='Terrace bank: from the back', note=T_NOTE,
           labels=[
               L('Strongbox lid: chamfered rim', (15.5, T.LID_TOP + 1, 9)),
               L('The back is sheer from hall to lid', (15.5, F1 + 2, 13)),
               L('External stair (west)', (T.EXT_STAIRS[0] + 0.5, F1 + 3, 8.5)),
               L('Terrace 2 (west)', (8.5, F2, 9)),
               L('Terrace 1 (west)', (4.5, F1, 9)),
               L('Battered base', (2, G + 2.5, 13)),
               L('Gravel lane round both plots', (1, G, 12)),
           ])
    render(wt, ortho('front'), f'{OUT}/bank_terrace_front.png', scale=SC_T_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title=f'Terrace bank: front elevation (x 0..{T.SITE_X - 1}): a stepped pyramid', note=T_NOTE,
           labels=[
               L(f'Strongbox {vx1 - vx0 + 1} wide: lid y={T.LID}..{T.LID_TOP}', (15.5, T.LID_TOP + 0.5, vz0)),
               L('Iron bands, straps, lock plate', (vx0 + 0.5, T.BANDS[1] + 0.5, vz0)),
               L(f'Tier 2 {T.TIER2[1] - T.TIER2[0] + 1} wide, parapet y={F2}..{F2 + 1}', (T.TIER2[0] + 0.5, F2 + 1, 4)),
               L(f'Tier 2 windows y={F1 + 1}..{F1 + 2}', (9.5, F1 + 2.5, 4)),
               L(f'Tier 1 {T.TIER1[1] - T.TIER1[0] + 1} wide, parapet y={F1}..{F1 + 1}', (T.TIER1[1] + 0.5, F1 + 1, 3)),
               L(f'Hall windows y={F0 + 2}..{F0 + 3}', (25.5, F0 + 3, 3)),
               L(f'Battered base y={G}..{G + 2}', (T.BASE[1] + 0.5, G + 1.5, 2)),
               L(f'Portal and door, hall y={F0}', (15.5, F0 + 1, 2)),
               L(f'Edge x {T.SITE_X}', (T.SITE_X, G - 0.5, 0)),
           ])
    plan_clip = {'x': (-1, T.SITE_X), 'z': (-1, T.SITE_Z)}
    gd = guides(T.SITE_X, T.SITE_Z, T.USABLE_X, T.USABLE_Z, F0 + 2)
    render(wt, ortho('top'), f'{OUT}/bank_terrace_plan_ground.png', scale=SC_T_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): the trading hall, the long counter, the cases',
           note=T_NOTE,
           labels=[
               L('Portal and double door', (15.5, F0, 2.5)),
               L('Display cases along the front wall', (7.5, F0 + 1, 4.5)),
               L('Display cases', (24.5, F0 + 1, 4.5)),
               L(f'Flight A: {len(T.FLIGHT_A)} treads up to tier 2', (7.5, F0 + 1, 11.5)),
               L('Teller 1: librarian (lectern)', (15.5, F0 + 1, 10.85), 'left'),
               L('Teller 2: toolsmith (smithing table)', (18.5, F0 + 1, 10.15), 'left'),
               L('Teller 3: armourer (blast furnace)', (21.5, F0 + 1, 10.15), 'right'),
               L('Teller 4: cleric (brewing stand)', (24.5, F0 + 1, 10.85), 'right'),
               L('The long counter: windows, lintel rail', (22.5, F0 + 1, 9.5), 'right'),
               L('Trading hall 24 x 8, six rows high', (11.5, F0, 7.5)),
               L('Battered base round the whole footprint', (29.5, F0, 7.5)),
               L('Plot edges (red), usable 28 x 12 (blue)', (T.SITE_X, F0 + 2, 14)),
           ])
    render(wt, ortho('top'), f'{OUT}/bank_terrace_plan_first.png', scale=SC_T_PLAN * 1.5, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 1)), ruler_vfmt=zfmt,
           title=f'Tier 2 and terrace 1 (cut at y={F1 + 2}): counting room, storage, external stairs', note=T_NOTE,
           labels=[
               L('Head of flight A, rail', (9.5, F1 + 1, 10.2), 'left'),
               L('External stair up to terrace 2', (T.EXT_STAIRS[0] + 0.5, F1 + 1, 10.8), 'left'),
               L('Terrace 1 (west), parapet', (4.5, F1, 8.5), 'left'),
               L('Counting room: table with coins in frames, ledger', (9.5, F1 + 0.6, 7.5), 'left'),
               L('Door onto the terrace', (T.TIER2[0] + 0.5, F1 + 1, T.TERRACE_DOOR_Z + 0.5), 'left'),
               L('Chests under barrels, labels', (18.5, F1 + 2, 11.5), 'right'),
               L('Flight B: solid spine, up to the vault', (12.5, F1 + 1, 9.5), 'left'),
               L('Chest island', (18.5, F1 + 1, 8.5), 'right'),
               L('Shulker boxes under barrels', (23.5, F1 + 2, 8.5), 'right'),
               L('Door to the storage', (T.COUNT_DOOR[0] + 0.5, F1 + 1, T.COUNT_DOOR[1] + 0.5), 'left'),
               L('Iron and copper blocks', (20.5, F1 + 1, 5.5), 'right'),
               L('Terrace 1 (east) and its stair', (26.5, F1, 8.5), 'right'),
           ])
    pz = T.VAULT_PIER_Z
    render(wt, ortho('top'), f'{OUT}/bank_terrace_plan_vault.png', scale=SC_T_PLAN * 1.5, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'The summit (cut at y={F2 + 2}): terrace 2, the strongbox, its vault door', note=T_NOTE,
           labels=[
               L('Terrace 2 (west)', (8.5, F2, 9.5), 'left'),
               L('Head of the external stair, gap in the parapet', (T.TIER2[0] + 0.5, F2, T.EXT_LANDING_Z + 0.5), 'left'),
               L('Antechamber: head of flight B', (T.ARRIVE_F2[0] + 0.5, F2, 10.3), 'left'),
               L('Lock: lever on the pier', (T.VAULT_WALL_X - 0.1, F2 + 1.5, pz + 0.5), 'left'),
               L('Iron doors either side of the iron pier', (T.VAULT_WALL_X + 0.5, F2 + 1.5, pz - 0.5), 'left'),
               L('Beacon on a 3 x 3 base', (T.BEACON[0] + 0.5, F2 + 2, T.BEACON[1] + 0.5), 'right'),
               L('Bullion 2 high, netherite, ancient debris', (19.5, F2 + 2, 8.5), 'right'),
               L('Chest, ender chest, shulker box', (17.5, F2 + 1, 7.5), 'right'),
               L('Deepslate walls two thick, iron band', (20.5, F2 + 1, 6.5), 'right'),
               L('Terrace 2 (east)', (22.5, F2, 9.5), 'right'),
           ])
    render(wt, iso('front-right', yaw=26, pitch=50), f'{OUT}/bank_terrace_cutaway_ground.png', scale=SC_T_CUT,
           style=style, clip={'y': (G - 1, F0 + 1)},
           title=f'The trading hall cut at y={F0 + 1}: the long counter', note=T_NOTE,
           labels=[
               L('Four tellers behind the long counter, each beside its job block', (18.5, F0 + 1.8, 10.5)),
               L('Lintel rail over the windows', (22.5, F0 + 2.5, 9.5)),
               L('What each sells, in a frame on its counter', (24.5, F0 + 0.5, 8.9)),
               L('Display cases', (5.5, F0 + 1.1, 4.5)),
               L('Flight A along the back', (5.5, F0 + 1.5, 11.2)),
               L('Portal and double door', (15.5, F0 + 1, 3)),
               L('Battered base', (29.5, G + 2.5, 6)),
           ])
    render(wt, iso('front-right', yaw=26, pitch=48), f'{OUT}/bank_terrace_cutaway_first.png', scale=SC_T_CUT,
           style=style, clip={'y': (F1 - 1, F1 + 2)},
           title=f'Tier 2 and terrace 1 cut at y={F1 + 2}: counting room and storage', note=T_NOTE,
           labels=[
               L('Counting room: table with coins in frames, chairs, the ledger', (9.5, F1 + 1, 7.5)),
               L('Shelves', (10.5, F1 + 1.5, 5.5)),
               L('Chests under barrels, labels in frames', (18.5, F1 + 2, 11.5)),
               L('Chest island', (18.5, F1 + 1, 8.5)),
               L('Shulker boxes', (23.5, F1 + 1.5, 8.5)),
               L('External stair (east)', (T.EXT_STAIRS[1] + 0.5, F1 + 2, 10.5)),
               L('Terrace 1 (west)', (4.5, F1, 8.5)),
               L('Flight B, its solid spine', (12.5, F1 + 2, 9.5)),
           ])
    zc = {'x': (7, 19), 'z': (vz0 + 2, None)}
    render(wt, iso('front-right', yaw=30, pitch=42), f'{OUT}/bank_terrace_cutaway_vault.png', scale=SC_T_ZOOM,
           style=style, clip=dict(zc, y=(F2 - 1, F2 + 3)),
           title='The strongbox in 3D, its front and east walls cut away (z 7 on, x to 19)', note=T_NOTE,
           labels=[
               L('Terrace 2 (west)', (8.5, F2, 9.5), 'left'),
               L('Iron pier: the lever is on its far (antechamber) side', (T.VAULT_WALL_X + 1, F2 + 1.5, pz + 0.5),
                 'left'),
               L('Iron doors: no handle, opened only by redstone', (T.VAULT_WALL_X + 1, F2 + 1, pz + 1.5), 'left'),
               L('Elytra and totem in frames', (17, F2 + 2.5, 10.95), 'right'),
               L('Beacon on its 3 x 3 base', (T.BEACON[0] + 0.5, F2 + 2, T.BEACON[1] + 0.5), 'right'),
               L('Bullion 2 high: gold, diamond, emerald', (20, F2 + 1.5, 9.5), 'right'),
               L('Netherite block, ancient debris on it', (20, F2 + 1, 7.5), 'right'),
               L('Chest, ender chest, shulker box', (17.5, F2 + 1, 7.5), 'right'),
               L('Back wall two thick, deepslate', (15.5, F2 + 3, 11.5), 'right'),
           ])
    sx = T.VAULT_WALL_X
    render(wt, ortho('right'), f'{OUT}/bank_terrace_section.png', scale=SC_T_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, sx), 'z': (-1, T.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at x={sx} through the vault door and the three tiers (looking west)',
           note=(f'hall y={F0}, tier 2 y={F1}, vault y={F2}, lid y={T.LID}..{T.LID_TOP}; floors 2 thick; {T_FOOT}'),
           labels=[
               L(f'Strongbox lid y={T.LID}..{T.LID_TOP}', (sx, T.LID + 1, 9)),
               L('Vault door: iron doors, iron pier, the lever beyond', (sx, F2 + 1, pz + 0.5)),
               L('Deepslate walls two thick, iron bands', (sx, F2 + 2, vz0 + 0.5)),
               L(f'Tier 2 parapet y={F2}', (sx, F2 + 1, 4.5)),
               L(f'Tier 2 y={F1}: storage', (sx, F1 + 1, 9)),
               L(f'Tier 1 parapet y={F1}', (sx, F1 + 1, 3.5)),
               L('The long counter: screen, teller pockets', (sx, F0 + 1, 10)),
               L(f'Trading hall floor y={F0 - 1} (walking y={F0}), six rows high', (sx, F0 - 0.5, 6.5)),
               L('Battered base, step to the portal', (sx, G + 1, 2.5)),
           ])


# ================================================================== comparison
def comparison():
    """The four banks on one ground, the same scale, left to right: A small,
    C rotunda (one plot each), B large, D terrace (two plots each)."""
    ws, _ = S.build()
    wl, _ = K.build()
    out = World()
    sites = []
    x = 0
    for w, sx in ((ws, S.PLOT), (wr, R.PLOT), (wl, K.SITE_X), (wt, T.SITE_X)):
        for (bx, by, bz), b in w.blocks.items():
            out.blocks[(bx + x, by, bz)] = b
        sites.append(x)
        x += sx + CMP_GAP
    xs, xr, xl, xt = sites
    render(out, iso('front-right', yaw=22, pitch=24), f'{OUT}/bank_compared.png', scale=SC_CMP, style=style,
           clip={'y': (S.GROUND - 1, None)},
           title='The four bank concepts side by side, same scale',
           note=(f'left to right: A small bank (one plot, {len(ws)} blocks, to y={S.TOWER_TOP + 2}); C rotunda bank '
                 f'(one plot, {len(wr)} blocks, to y={R.TOP}); B large bank (two plots side by side, {len(wl)} '
                 f'blocks, to y={K.TOWER_TOP + 2}); D terrace bank (two plots side by side, {len(wt)} blocks, to '
                 f'y={T.LID_TOP}); blocks include the pad and lane'),
           labels=[
               L('A small: one plot, 10 x 10 block, 3 x 3 towers', (xs + 2.5, S.TOWER_TOP + 1, 2)),
               L('A small: two-column portico', (xs + S.COLUMNS[0] + 0.5, S.F0 + 4, S.COL_Z)),
               L(f'C rotunda: one plot, round, stepped dome to y={R.TOP}', (xr + 8, R.TOP + 0.5, 7)),
               L('C rotunda: plinth, drum, corbelled upper drum', (xr + 13, R.CORBEL_Y, 8)),
               L('B large: two plots, colonnade, attic strongroom', (xl + 15.5, K.ATTIC_ROOF + 1, K.Z0)),
               L(f'D terrace: two plots, stepped to a strongbox, y={T.LID_TOP}', (xt + 15.5, T.LID_TOP, 8.5)),
               L('D terrace: terraces and external stairs', (xt + T.EXT_STAIRS[1] + 0.5, T.F1 + 3, 8.5)),
               L(f'One plot = {S.PLOT} x {S.PLOT}', (xs, S.GROUND - 0.5, 8)),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('rotunda', 'terrace', 'comparison')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... bank_concepts.py rotunda` while editing
    if 'rotunda' in which:
        rotunda()
    if 'terrace' in which:
        terrace()
    if 'comparison' in which:
        comparison()


if __name__ == "__main__":
    main()
