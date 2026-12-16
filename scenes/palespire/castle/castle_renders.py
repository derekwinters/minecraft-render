"""Palespire twin-tower castle and its single tower: the renders.

    python -m blockrender scenes/palespire/castle/castle_renders.py

    out/palespire_castle_iso.png          the castle from the front-left, labelled
    out/palespire_castle_iso_back.png     from the back-right
    out/palespire_castle_front.png        front elevation with block rulers
    out/palespire_castle_side.png         left side elevation with block rulers
    out/palespire_castle_plan.png         plan cut at the curtain walk (y <= 13)
    out/palespire_castle_plan_belfry.png  plan cut through the belfry slits (y <= 24)
    out/palespire_castle_section.png      section through the left tower's middle (x = 5), seen from the left
    out/palespire_castle_cutaway.png      iso cutaway: everything in front of z = 3 taken off
    out/palespire_castle_grey_iso.png     variant: the grey stone brick palette, front-left
    out/palespire_tower_front.png         one tower, front elevation, the 11-block base dimensioned
    out/palespire_tower_iso.png           one tower from the front-left
    out/palespire_tower_section.png       one tower cut through its middle (z >= 5), front elevation

All dimensions are the named constants in castle.py (sources tagged there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle as C                                     # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402

LABEL_SIZE = 24          # ESTIMATE (view only): label font px
ISO_YAW = 38             # ESTIMATE (view only): turned toward the front face, as in the reference
ISO_PITCH = 24           # ESTIMATE (view only): a lower camera than true iso, closer to the reference
MIN_LONG = 1900          # px on the long side
CUT = 5                  # section plane through the middle of a tower (block 5 of 0..10)
DIM_Y = C.LEDGE_Y + 0.5    # the 11-wide dimension line, along the plinth ledge
CUT_Z = 3                # cutaway plane: through the curtain walk, in front of the towers' middle
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)


def castle_labels(info):
    lt, rt, wall = info['left'], info['right'], info['wall']
    wx0, wx1 = info['wall_x']
    bx = wall['buttresses'][2]
    sx = wall['slits'][2]
    zf = wall['zf']
    mid = (lt['x0'] + lt['x1'] + 1) / 2
    rmid = (rt['x0'] + rt['x1'] + 1) / 2
    return [
        L(f"Central spire, tip y={lt['mid_tip']}", (mid, lt['mid_tip'] + 0.5, 5.5), side='left'),
        L(f"Central storey ({C.CENTRAL_W} x {C.CENTRAL_W})", (mid - 1.5, lt['central'][0] + 2, 2), side='left'),
        L("Belfry: lit slits, dark cornice", (mid, C.BELFRY_WIN_Y[0] + 1.5, -C.BELFRY_OVERHANG), side='left'),
        L("Corbel under the belfry", (2.5, lt['shaft_top'] + 0.5, -1), side='left'),
        L("Quatrefoil window", (mid, C.QUATREFOIL_Y + 2, C.RECESS_DEPTH), side='left'),
        L("Pointed-arch recess, deepslate frame", (C.FRAME_U[1] + 0.5, 12, 0), side='left'),
        L("Twin lancets", (C.LANCET_U[0] + 0.5, 9, C.RECESS_DEPTH), side='left'),
        L("Corner strip", (0, 8, 0), side='left'),
        L("Plinth with small openings", (C.PLINTH_HOLE_U[1] + 0.5, 1.5, 1), side='left'),
        L("Corner turret spire", (rt['x1'] + 0.5, rt['corner_tip'] + 0.5, 0.5), side='right'),
        L(f"Tower {C.TOWER_W} wide (USER), {C.TOWER_D} deep", (rmid, C.SHAFT_H - 2, 0), side='right'),
        L("Crenellated parapet", (bx + 0.5, C.MERLON_Y + 1, zf - 1), side='right'),
        L("Machicolation corbels", (bx + 2.5, C.WALL_CORBEL_Y + 0.5, zf - 1), side='right'),
        L("Curtain wall slit", (sx + 4.5, C.SLIT_Y[0] + 2, zf), side='right'),
        L("Stepped buttress", (bx + 4.5, 3, zf - 2), side='right'),
        L("Leafy growth", (wx0 + 9.5, 1, zf - 1), side='right'),
    ]


def main():
    w, info = C.build_castle('pale')
    lt = info['left']
    n = info['count']
    sub = (f"{C.TOWER_W} x {C.TOWER_D} towers, belfry to y={lt['eave']}, spire tips y={lt['mid_tip']}; "
           f"curtain wall {C.WALL_LEN} long, set back {C.WALL_SETBACK}; {n} blocks. "
           f"Tower width USER, the rest measured from the reference (ESTIMATE).")
    cam = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    render(w, cam, 'out/palespire_castle_iso.png', title='Palespire twin-tower castle',
           note=sub, labels=castle_labels(info), min_long_side=MIN_LONG, style=style)
    rt = info['right']
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_castle_iso_back.png',
           title='Palespire twin-tower castle, from the back-right',
           note='The towers are the same on all four faces; the curtain wall has a plain back with slits.',
           labels=[
               L('Curtain walk and back parapet', (20.5, C.WALL_TOP + 1.5, C.WALL_SETBACK + C.WALL_T), side='left'),
               L('Belfry roof deck', (rt['x0'] + 1.5, lt['eave'] + 1, 9.5), side='left'),
               L('Back face: same arch recess', (lt['x0'] + 7.5, 12, 11), side='right'),
               L('Corner turret spire', (lt['x1'] + 0.5, lt['corner_tip'], 10.5), side='right'),
           ], min_long_side=MIN_LONG, style=style)
    render(w, ortho('front'), 'out/palespire_castle_front.png', title='Front elevation',
           note='Block rulers: x across the front, y up from the first stone course (grass at y = -1).',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Spire tip', (5.5, lt['mid_tip'] + 0.5, 0), side='left'),
               L('Belfry cornice', (0, lt['cornice'] + 0.5, 0), side='left'),
               L('Belfry corbel', (0, lt['shaft_top'] + 0.5, 0), side='left'),
               L('Plinth ledge', (0, C.LEDGE_Y + 0.5, 0), side='left'),
               L('Merlons', (19.5, C.MERLON_Y + 0.5, 0), side='right'),
               L(f'Wall walk (surface y={C.WALL_TOP + 1})', (27.5, C.WALL_TOP + 0.5, 0), side='right'),
           ])
    render(w, ortho('left'), 'out/palespire_castle_side.png', title='Left side elevation',
           note='Seen from the left (-x): the front is on the right. The tower is 11 deep (ESTIMATE: assumed square).',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Front face (z = 0)', (0, 10, 0.0), side='right'),
               L('Belfry overhang 1', (0, lt['belfry'][0] + 2, -1), side='right'),
               L('Eaves overhang 2', (0, lt['eave'] + 0.5, -2), side='right'),
           ])
    render(w, ortho('top'), 'out/palespire_castle_plan.png',
           title=f'Plan at the curtain walk (cut at y = {C.WALL_TOP + 1})',
           note='Front at the bottom. Tower walls 2 thick with the arch recess in every face; '
                'a doorway from each tower onto the 2-wide walk.',
           clip={'y': (None, C.WALL_TOP + 1)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L(f'Walk-level floor (surface y={C.WALL_TOP + 1})', (5.5, C.WALL_TOP + 1, 5.5), side='left'),
               L('Arch recess, 1 deep', (5.5, C.WALL_TOP + 1, 0.5), side='left'),
               L('Ladder', (C.SHAFT_WALL + 0.5, C.WALL_TOP + 1, 8.5), side='left'),
               L('Doorway onto the walk', (rt['x0'] + 1, C.WALL_TOP + 1, C.WALL_SETBACK + 1.5), side='right'),
               L('Walk, 2 wide', (25.5, C.WALL_TOP + 1, C.WALL_SETBACK + 1), side='right'),
               L('Front parapet (merlons above the cut)', (21.5, C.MERLON_Y, C.WALL_SETBACK - 0.5), side='right'),
               L('Buttress', (info['wall']['buttresses'][1] + 0.5, 7, C.WALL_SETBACK - 1.5), side='right'),
           ])
    render(w, ortho('top'), 'out/palespire_castle_plan_belfry.png',
           title=f'Plan at the belfry (cut at y = {C.BELFRY_WIN_Y[0] + 1})',
           note='The belfry is 13 x 13, corbelled out 1 over the 11 x 11 shaft; lit slits on every face, '
                'dark seams beside the corner turrets.',
           clip={'y': (None, C.BELFRY_WIN_Y[0] + 1)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Belfry floor', (5.5, lt['shaft_top'] + 1, 5.5), side='left'),
               L('Lit slit', (5.5, C.BELFRY_WIN_Y[0] + 2, -1), side='left'),
               L('Dark seam beside a corner turret', (2.5, C.BELFRY_WIN_Y[0] + 2, -0.5), side='left'),
               L('Ladder to the roof deck', (0.1, C.BELFRY_WIN_Y[0] + 2, 4.5), side='left'),
               L('Curtain walk', (19.5, C.WALL_TOP + 1, C.WALL_SETBACK + 1.5), side='right'),
               L('Right belfry', (rt['x0'] + 5.5, lt['shaft_top'] + 1, 5.5), side='right'),
           ])
    render(w, ortho('left'), 'out/palespire_castle_section.png',
           title=f'Section through the left tower (x = {CUT}), seen from the left',
           note=f'Walls 2 thick, the arch recess 1 deep; floors at walking surfaces y={C.FLOORS[0] + 1} and y={C.FLOORS[1] + 1}, the belfry floor at y={C.SHAFT_H}.',
           clip={'x': (CUT, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L(f'Ground floor (surface y={C.FLOORS[0] + 1})', (CUT, C.FLOORS[0] + 1, 5.5), side='right'),
               L(f'Walk-level floor (y={C.FLOORS[1] + 1})', (CUT, C.FLOORS[1] + 1, 6.5), side='right'),
               L(f'Belfry floor (y={C.SHAFT_H})', (CUT, lt['shaft_top'] + 1, 7.5), side='right'),
               L('Belfry roof deck', (CUT, lt['eave'] + 1, 8.5), side='right'),
               L('Front recess, 1 deep', (CUT, 7, 0.5), side='right'),
               L('Back recess', (CUT, 10, 10.5), side='left'),
               L('Central storey', (CUT, lt['central'][0] + 2, 3.0), side='left'),
           ])
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_castle_cutaway.png',
           title=f'Cutaway: everything in front of z = {CUT_Z} removed (through the curtain walk)',
           note='Plank floors at the plinth top, the walk and the belfry; a doorway from each tower onto the curtain walk. '
                'The ladders are in the tower section.',
           clip={'z': (CUT_Z, None)}, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Floors', (5.5, C.FLOORS[1] + 1, CUT_Z), side='left'),
               L('Belfry', (5.5, lt['shaft_top'] + 1, CUT_Z), side='left'),
               L('Curtain wall, cut through the walk', (19.5, 6, CUT_Z), side='right'),
               L('Doorway onto the walk', (rt['x0'] + 0.5, C.WALL_TOP + 1.5, CUT_Z), side='right'),
               L('Right tower interior', (rt['x0'] + 6.5, 17, CUT_Z + 6), side='right'),
           ])
    # variant: grey stone bricks
    wg, ig = C.build_castle('grey')
    render(wg, cam, 'out/palespire_castle_grey_iso.png', title='Palespire castle, grey stone brick variant',
           note='The same build in stone bricks with tuff at the base: the other reading of the reference.',
           labels=[L('Stone bricks, mossy and cracked low down', (8.5, 6, 0), side='left'),
                   L('Cobblestone parapet', (19.5, C.MERLON_Y + 1, C.WALL_SETBACK - 1), side='right')],
           min_long_side=MIN_LONG, style=style)

    # ---------------------------------------------------------- the single tower
    wt, it = C.build_single_tower('pale')
    t = it['tower']
    W = C.TOWER_W
    wb, _ = C.build_single_tower('pale', with_ground=False)
    red = (200, 40, 40)
    render(wb, ortho('front'), 'out/palespire_tower_front.png', title='Palespire tower, front elevation',
           note=f"Base {W} wide (USER), shaft to y={t['shaft_top']}, belfry {W + 2} wide, spire tip y={t['mid_tip']}. "
                "The red dimension line runs along the plinth ledge.",
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           guides=[((0, DIM_Y, -2), (W, DIM_Y, -2), red),
                   ((0, DIM_Y - 1, -2), (0, DIM_Y + 1, -2), red),
                   ((W, DIM_Y - 1, -2), (W, DIM_Y + 1, -2), red)],
           labels=[
               L(f'Tower base: {W} blocks wide (USER), edge to edge', (W / 2 - 2, DIM_Y, -2), side='left'),
               L('Belfry: 13 wide, corbelled out 1', (-1, t['belfry'][0] + 2, -1), side='left'),
               L('Quatrefoil, 3 wide x 4 tall', (5.5, C.QUATREFOIL_Y + 2, 1), side='right'),
               L('Twin lancets, 7 tall', (6.5, 9, 1), side='right'),
               L(f'Recess {C.RECESS_U[1] - C.RECESS_U[0] + 1} wide, frame each side', (C.FRAME_U[1] + 0.5, 5, 0), side='right'),
               L('Plinth openings', (8.5, 1.5, 1), side='right'),
               L('Corner turret spire', (10.5, t['corner_tip'] + 0.5, 0), side='right'),
               L('Central spire', (5.5, t['mid_tip'] + 0.5, 0), side='left'),
           ])
    render(wt, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_tower_iso.png',
           title='Palespire tower', note='One tower on its own: the same on all four faces.',
           min_long_side=MIN_LONG, style=style,
           labels=[L('Corner turret (bartizan) and its slit', (0.5, t['belfry'][0] + 2, -1), side='left'),
                   L('Pointed-arch recess', (8.5, 12, 0), side='right'),
                   L('Central storey and spire', (5.5, t['central'][0] + 2, 2), side='right')])
    render(wt, ortho('front'), 'out/palespire_tower_section.png',
           title=f'Palespire tower, section (front half removed, z >= {CUT})',
           note=f'Floors at walking surfaces y={C.FLOORS[0] + 1}, {C.FLOORS[1] + 1} and {C.SHAFT_H} (belfry); ladders up the back-left corner and the belfry wall.',
           clip={'z': (CUT, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[L('Ground floor', (6.5, C.FLOORS[0] + 1, CUT), side='right'),
                   L('Second floor', (6.5, C.FLOORS[1] + 1, CUT), side='right'),
                   L('Belfry floor', (6.5, t['shaft_top'] + 1, CUT), side='right'),
                   L('Quatrefoil of the side face (inside)', (1.5, C.QUATREFOIL_Y + 2, CUT), side='left'),
                   L('Ladder', (2.5, 8, 8.9), side='left')])


if __name__ == '__main__':
    main()
