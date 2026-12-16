"""Cliffside dock and boathouse: renders.

    python -m blockrender scenes/greymantle/cliff-dock/cliff_dock.py

    out/cliff_dock_front.png          front elevation from the water, with rulers (in-game Y)
    out/cliff_dock_iso_water.png      iso from the water side (front-left)
    out/cliff_dock_iso_land.png       iso from the clifftop / land side (back-left)
    out/cliff_dock_plan_dock.png      plan at dock level (cut just above the decks)
    out/cliff_dock_plan_top.png       plan of the clifftop (boathouse floor plan, notch, hoist)
    out/cliff_dock_section_stair.png  section along the stairway (cut through the tread row z = 1)
    out/cliff_dock_cutaway_boathouse.png  boathouse cut open at its ridge line

All dimensions are the named constants in dock.py (USER / COUNT / ESTIMATE tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dock as D                                  # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_FRONT, SC_ISO, SC_PLAN, SC_TOP, SC_CUT = 26, 24, 26, 40, 60   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = D.build()
WS, TOP, DT = D.WATER_SURFACE, D.TOP, D.DECK_TOP
lay = info
slips, fingers = lay['slips'], lay['fingers']
st0, st_last = lay['stairs'][0], lay['stairs'][-1]
land1, land2 = lay['landings'][0], lay['landings'][2]
zm = (D.BH_Z0 + D.BH_Z1) // 2
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
sub = (f'{info["count"]} blocks; cliff {D.CLIFF_HEIGHT} high (USER), water surface y={WS}, '
       f'clifftop y={TOP}; {D.SLIP_COUNT} slips')


def common_labels(front=False):
    s = slips[0]
    return [
        L(f'Cliff face, {D.CLIFF_HEIGHT} blocks above the water (USER)', (-6, TOP - 2, 0), 'left'),
        L(f'Water surface y={WS}', (-6, WS, -D.WATER_REACH + 1), 'left'),
        L(f'Boathouse: stone base, timber frame, slate roof', (3, TOP + 6, D.BH_Z0 + 1), 'left'),
        L('Hoist arm over the edge, chain and crate', (D.HOIST_X, TOP + 4, -2), 'left'),
        L(f'Stair head: lantern gateposts, y={TOP}', (D.HEAD_X - 0.5, TOP + 3.5, 0.5), 'right'),
        L(f'Stairway cut into the face, 3 flights, 2 landings', (land1[0] + 1, land1[1] + 1.5, 0), 'right'),
        L('Foot tunnel onto the dock deck', (D.FOOT_X + 1, WS + 2, 0), 'right'),
        L(f'Deck y={DT}, main walkway {D.WALK_W} wide', (14, WS + 1, -2), 'left'),
        L(f'Slip 1: boat', (s[0] + 1, WS + 2, -7), 'right'),
        L(f'Slip 2: empty', (slips[1][0] + 1, WS + 1, -7), 'right'),
        L(f'Slip 4: empty', (slips[3][0] + 1, WS + 1, -7), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    # --- front elevation --------------------------------------------------
    render(w, ortho('front'), f'{OUT}/cliff_dock_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           title='Cliff dock and boathouse: front elevation from the water', note=sub,
           labels=[
               L(f'Cliff {D.CLIFF_HEIGHT} high (USER): water y={WS} to clifftop y={TOP}', (-6, TOP - 3, 0), 'left'),
               L('Boathouse, door on the stair-head side', (3, TOP + 3, D.BH_Z0), 'left'),
               L('Hoist arm and chain', (D.HOIST_X + 0.5, TOP + 2, -2), 'left'),
               L('Stair head, lantern gateposts', (D.HEAD_X - 0.5, TOP + 3.5, 0.5), 'right'),
               L('Stairway flights and landings', (land1[0] + 1, land1[1] + 1.5, 0), 'right'),
               L('Foot tunnel', (D.FOOT_X + 1, WS + 2, 0), 'right'),
               L(f'4 slips, 3 wide, 2-wide finger piers', (slips[2][0] + 1.5, WS + 1, -12), 'right'),
               L('Boat in slip 1', (slips[0][0] + 1.5, WS + 1, -8), 'right'),
               L('Water', (-6, WS - 2, -D.WATER_REACH), 'left'),
           ])
    # --- iso from the water ------------------------------------------------
    render(w, iso('front-left', yaw=35), f'{OUT}/cliff_dock_iso_water.png', scale=SC_ISO, style=style,
           title='Cliff dock and boathouse: from the water', note=sub, labels=common_labels())
    # --- iso from the clifftop / land -------------------------------------
    render(w, iso('back-right', yaw=35, pitch=50), f'{OUT}/cliff_dock_iso_land.png', scale=SC_ISO, clip={'x': (-6, 31), 'z': (None, 9)}, style=style,
           title='Cliff dock and boathouse: from the clifftop', note=sub,
           labels=[
               L('Boathouse roof (deepslate tiles)', (4, TOP + 8, zm), 'left'),
               L('Door faces the stair head', (D.BH_X1, TOP + 1, D.DOOR_Z), 'right'),
               L('Stair head gateposts', (D.HEAD_X - 0.5, TOP + 3, 0.5), 'right'),
               L('Open cut: stair flights and landings', (land1[0] + 1, land1[1] + 1, 1.5), 'right'),
               L('Hoist arm over the cliff edge', (D.HOIST_X, TOP + 5, -1), 'left'),
               L('Foot tunnel (rock roof)', (D.FOOT_X + 1, TOP - 1, 1.5), 'right'),
               L('Finger piers', (fingers[1][0], WS + 1, -6), 'right'),
               L('Boat in slip 1', (slips[0][0] + 1, WS + 1, -7), 'right'),
           ])
    # --- plan, dock level --------------------------------------------------
    render(w, ortho('top'), f'{OUT}/cliff_dock_plan_dock.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip={'y': (None, WS + 3)}, ruler_vfmt=lambda z: f'z{z}',
           title=f'Dock level plan (cut at y={WS + 3})', note=sub,
           labels=[
               L('Main walkway, 3 wide', (2, WS, -3), 'left'),
               L('Hoist landing: crates under the hook', (D.HOIST_X, WS + 1, -2), 'left'),
               L('Stair foot tunnel', (D.FOOT_X + 1, WS, 1), 'right'),
               L('Stairway (cut section)', (land2[0] + 1, TOP - 4, 1.5), 'right'),
               L('Slip 1 with boat', (slips[0][0] + 1, WS, -8), 'right'),
               L('Slip 2', (slips[1][0] + 1, WS, -8), 'right'),
               L('Slip 3 with boat', (slips[2][0] + 1, WS, -8), 'right'),
               L('Slip 4', (slips[3][0] + 1, WS, -8), 'right'),
               L('Finger pier, 2 wide', (fingers[1][0] + 1, WS, -6), 'left'),
               L('Mooring posts and lanterns', (fingers[4][0], WS + 2, -12), 'right'),
           ])
    # --- plan, clifftop ----------------------------------------------------
    render(w, ortho('top'), f'{OUT}/cliff_dock_plan_top.png', scale=SC_TOP, ruler=True, grid=True, style=style,
           clip={'y': (None, TOP + 1), 'z': (-6, 14), 'x': (-8, 30)}, ruler_vfmt=lambda z: f'z{z}',
           title=f'Clifftop plan (cut at y={TOP + 2}): boathouse floor plan, stair head, notch', note=sub,
           labels=[
               L('Boathouse floor: chests and crates', (2, TOP, 7), 'left'),
               L('Loading bay, 3 wide', (4, TOP, D.BH_Z0), 'left'),
               L('Hoist post', (D.HOIST_X, TOP, D.BH_Z0 - 1), 'left'),
               L('Hook crate hangs over the walkway', (D.HOIST_X, TOP, -3), 'left'),
               L('Door, east wall', (D.BH_X1, TOP, D.DOOR_Z), 'right'),
               L('Paved forecourt', (D.BH_X1 + 1, TOP - 1, 3), 'right'),
               L('Stair head, 2 wide', (D.HEAD_X, TOP - 1, 2), 'right'),
               L('Flight 1, landing 1, flight 2', (land1[0], TOP - 3, 1.5), 'right'),
               L('Parapet wall on the cliff edge', (land2[0], land2[1] + 1, 0.5), 'right'),
           ])
    # --- section along the stairway -----------------------------------------
    render(w, ortho('front'), f'{OUT}/cliff_dock_section_stair.png', ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (1, None), 'x': (D.HEAD_X - 5, D.FOOT_X + 6)},
           title=f'Section along the stairway (cut through the tread row, z=1): {D.CLIFF_HEIGHT} block cliff',
           note=f'rise {D.RISE} = {D.RUNS} flights x {D.RUN_STAIRS} stairs; landings {D.LANDING_LEN} long, tops at y={land1[1] + 1} and y={land2[1] + 1}',
           labels=[
               L(f'Clifftop y={TOP}', (D.HEAD_X - 4, TOP, 1), 'left'),
               L(f'Flight 1: stairs at y={st0[1]} and {lay["stairs"][1][1]}', (st0[0] + 0.5, st0[1] + 0.8, 1), 'right'),
               L(f'Landing 1, top y={land1[1] + 1}', (land1[0] + 1, land1[1] + 1, 1), 'right'),
               L(f'Flight 2', (lay['stairs'][2][0] + 1, lay['stairs'][2][1] + 1, 1), 'right'),
               L(f'Landing 2, top y={land2[1] + 1}', (land2[0] + 1, land2[1] + 1, 1), 'right'),
               L(f'Flight 3', (lay['stairs'][4][0] + 1, lay['stairs'][4][1] + 1, 1), 'right'),
               L(f'Foot tunnel: 3 clear rows, rock roof', (D.FOOT_X + 1, WS + 2, 1), 'right'),
               L(f'Deck blocks y={WS}, walking level y={DT}', (D.FOOT_X + 1, WS + 0.5, 1), 'right'),
               L('Boathouse floor', (D.HEAD_X - 4, TOP, D.BH_Z0), 'left'),
               L(f'Rock, {D.CLIFF_HEIGHT} high from the water', (D.FOOT_X + 4, WS - 1, 1), 'right'),
           ])
    # --- boathouse cutaway --------------------------------------------------
    render(w, iso('front-left', yaw=35), f'{OUT}/cliff_dock_cutaway_boathouse.png', scale=SC_CUT, style=style,
           clip={'z': (zm, None), 'x': (-3, 14), 'y': (TOP - 1, None)},
           title='Boathouse cut open at the ridge line', note=sub,
           labels=[
               L('Slate roof, gable along x', (4, TOP + 8, zm), 'left'),
               L('Timber tie beam and hanging lantern', (4, TOP + 3, zm), 'left'),
               L('Chests along the back wall', (2, TOP + 1, D.BH_Z1 - 1), 'left'),
               L('Crates', (D.BH_X0 + 6, TOP + 1, D.BH_Z1 - 1), 'right'),
               L('Door to the stair head', (D.BH_X1, TOP + 1, D.DOOR_Z), 'right'),
               L('Timber-frame row with windows', (2, TOP + 3.5, D.BH_Z1), 'left'),
               L('Stone base: cobblestone course, 2 stone-brick rows', (6, TOP + 1.5, D.BH_Z1), 'right'),
           ])


if __name__ == "__main__":
    main()
