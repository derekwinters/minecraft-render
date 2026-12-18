"""Palespire twin-tower castle and its single tower: the renders.

    python -m blockrender scenes/palespire/castle/castle_renders.py

    out/palespire_castle_iso.png          the castle from the front-left, labelled
    out/palespire_castle_iso_back.png     from the back-right
    out/palespire_castle_front.png        front elevation with block rulers
    out/palespire_castle_side.png         left side elevation with block rulers
    out/palespire_castle_plan.png         plan cut at the curtain walk (y <= 18)
    out/palespire_castle_plan_belfry.png  plan cut through the belfry slits (y <= 30)
    out/palespire_castle_section.png      section through the left tower's left window bay (x = 3), seen from the left
    out/palespire_castle_cutaway.png      iso cutaway: everything in front of z = 3 taken off
    out/palespire_tower_front.png         one tower, front elevation, dimensioned
    out/palespire_tower_iso.png           one tower from the front-left
    out/palespire_tower_plan.png          one tower, plan cut at y 12: pilasters and the two recess layers
    out/palespire_tower_section.png       one tower cut through its front window bay (z >= 3), front elevation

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
CUT = 3                  # section plane through a window bay beside the solid pier (block 3 of 0..10)
DIM_Y = 4.5              # the 11-wide dimension line, along the plinth ledge
SPAN_Y = 24.5            # the 13-wide turret span line, just under the turret corbels
CUT_Z = 3                # cutaway plane: through the curtain walk, in front of the towers' middle
PLAN_Y = 12              # tower plan cut: through the lancets
SKY = 0.7               # ESTIMATE (view only): sky-light darkening of faces deep in openings and rooms
SKY_FULL = 14           # ESTIMATE (view only): light level from which a face keeps full brightness
SKY_SPAN = 4            # ESTIMATE (view only): levels below SKY_FULL to the full darkening
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=SKY, sky_full=SKY_FULL, sky_span=SKY_SPAN)
cut_style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)   # sections and cutaways: no sky light, read as diagrams
RED = (200, 40, 40)


_GAP = C.EAVE_Y - C.BELFRY_WIN_Y[1] - 1
BELFRY_TXT = (f"Belfry wall: {len(C.BELFRY_WIN_U)} lit slits, {C.BELFRY_WIN_Y[1] - C.BELFRY_WIN_Y[0] + 1} tall, "
              f"{_GAP} below the eaves (USER)")
TURRET_TXT = f"Turret slit, {C.TURRET_WIN_Y[1] - C.TURRET_WIN_Y[0] + 1} tall (USER)"


def castle_labels(info):
    lt, rt, wall = info['left'], info['right'], info['wall']
    bx = wall['piers'][2]
    mx = next(x for x in range(bx + 1, bx + 3) if (x - info['wall_x'][0]) % 2 == 0)   # a merlon right of that pier
    sx = wall['slits'][3]
    px = wall['piers'][3]
    ba, bb = wall['bays'][2]
    zf, zr = wall['zf'], wall['zr']
    rmid = (rt['x0'] + rt['x1'] + 1) / 2
    return [
        L(f"Tallest spire, tip y={lt['mid_tip']}", (5.5, lt['mid_tip'] + 0.5, 5.5), side='left'),
        L(f"Central storey {C.CENTRAL_W} x {C.CENTRAL_W}, turret spires to y={lt['central_tip']}",
          (4.5, C.CENTRAL_WIN_Y + C.CENTRAL_WIN_H / 2, 2), side='left'),
        L(f"Corner turret spire: one round cone, tip y={lt['corner_tip']}", (0.5, lt['corner_tip'], 0.5), side='left'),
        L("Deepslate brick eaves", (5.5, C.EAVE_Y + 0.5, -1), side='left'),
        L(f"Corner turret {C.TURRET_W} x {C.TURRET_W}, overhangs {C.TURRET_OUT}", (0.5, 31, -1), side='left'),
        L(f"Stepped turret corbel, {C.CORBEL_ROWS} rows", (-0.5, C.BELFRY_Y0 - 2.5, -1), side='left'),
        L("Quatrefoil, stairs in its corners", (5.5, C.QUATREFOIL_Y + 2, C.PANEL_SET + 1), side='left'),
        L("Pointed arch: panel set back 1, inner recess 1 more", (7.5, C.ARCH_SPRING + 1.5, 1), side='left'),
        L(f"Corner pilaster, {C.PIER_W} wide", (1, 20, 0), side='left'),
        L(f"Twin lancets, {C.LANCET_Y[1] - C.LANCET_Y[0] + 1} tall", (4.5, 9, C.PANEL_SET + 1), side='left'),
        L("Side face: corner cells solid", (C.PANEL_SET + 1, C.PUTLOG_Y[4] + 1,
          C.TOWER_D - 1 - C.PUTLOG_U[0] + 0.5), side='left'),
        L("Plinth with openings", (4.5, 1.5, 1), side='left'),
        L("Stair-pair slits, half a block in (USER)",
          (rt['x0'] + C.PUTLOG_U[1] + 0.25, C.PUTLOG_Y[2] + 1, C.PANEL_SET + 1), side='right'),
        L(TURRET_TXT, (rt['x0'] + C.TOWER_W - 2 + C.TURRET_OUT + 0.5, C.TURRET_WIN_Y[1], -C.TURRET_OUT), side='right'),
        L(BELFRY_TXT, (rt['x0'] + C.BELFRY_WIN_U[-1] + 0.5, C.BELFRY_WIN_Y[0] + 0.5, 0), side='right'),
        L(f"Tower {C.TOWER_W} wide (USER), {C.TOWER_D} deep", (rmid, 25, 0), side='right'),
        L(f"Deepslate brick crenellation: a 1-row base, merlons {C.MERLON_H} above it",
          (mx + 0.5, C.MERLON_Y + 1, zf - 1), side='right'),
        L(f"Stone brick band, {C.BAND_Y[1] - C.BAND_Y[0] + 1} row", (bx + 6.5, C.BAND_Y[0] + 0.5, zf - 1), side='right'),
        L("Machicolation corbels", (bx - 2.5, C.WALL_CORBEL_Y + 0.75, zf - 1), side='right'),
        L(f"Inset arched bay, recessed {C.BAY_DEPTH}, stepped head", (ba + 1.5, C.BAY_HEAD[0][0] + 0.5, zr), side='right'),
        L("Slit, centred in the bay", (sx + 0.5, C.SLIT_Y[0] + 1.5, zr), side='right'),
        L("Pier: the unrecessed wall face", (px + 0.5, 8, zf), side='right'),
        L("Stepped stone brick sills and pier plinths", (px + 0.5, 3, zf - 2), side='right'),
    ]


def main():
    w, info = C.build_castle()
    lt, rt = info['left'], info['right']
    n = info['count']
    sub = (f"{C.TOWER_W} x {C.TOWER_D} towers, turrets from y={C.BELFRY_Y0}, eaves y={C.EAVE_Y}, spire tips y={lt['mid_tip']}; "
           f"curtain wall {C.WALL_LEN} long, set back {C.WALL_SETBACK}; {n} blocks. Stone walls, deepslate brick roofs (USER); "
           f"tower width USER, the rest measured from the reference.")
    cam = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)
    render(w, cam, 'out/palespire_castle_iso.png', title='Palespire twin-tower castle',
           note=sub, labels=castle_labels(info), min_long_side=MIN_LONG, style=style)
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_castle_iso_back.png',
           title='Palespire twin-tower castle, from the back-right',
           note='The towers are the same on all four faces but for the corner slits, which open to the front and back faces only; the curtain wall has a plain back (its inset bays and slits are on the front only).',
           labels=[
               L('Curtain walk and back parapet', (20.5, C.WALL_TOP + 1.5, C.WALL_SETBACK + C.WALL_T), side='left'),
               L('Back face: same pilasters and arch', (lt['x0'] + 7.5, 12, 11), side='right'),
               L('Corner turret spire', (lt['x1'] + 0.5, lt['corner_tip'], 10.5), side='right'),
           ], min_long_side=MIN_LONG, style=style)
    render(w, ortho('front'), 'out/palespire_castle_front.png', title='Front elevation',
           note='Block rulers: x across the front, y up from the first stone course (grass at y = -1).',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Tallest spire tip', (5.5, lt['mid_tip'] + 0.5, 0), side='left'),
               L('Deepslate brick eaves', (3.5, C.EAVE_Y + 0.5, 0), side='left'),
               L('Corner turret base', (-1, C.BELFRY_Y0 + 0.5, 0), side='left'),
               L('Turret corbel foot', (-1, C.BELFRY_Y0 - C.CORBEL_ROWS + 0.5, 0), side='left'),
               L('Plinth top', (2, C.PLINTH_H, 0), side='left'),
               L(f'Deepslate brick merlons (y={C.MERLON_Y})', (19.5, C.MERLON_Y + 0.5, 0), side='right'),
               L(f'Deepslate brick parapet base (y={C.PARAPET_Y})', (26.5, C.PARAPET_Y + 0.5, 0), side='right'),
               L(f'Stone brick band (y={C.BAND_Y[0]})', (22.5, C.BAND_Y[0] + 0.5, 0), side='right'),
               L(f'Machicolation corbels (y={C.WALL_CORBEL_Y})', (21.5, C.WALL_CORBEL_Y + 0.75, 0), side='right'),
               L(f'Wall walk (surface y={C.WALL_TOP + 1}, behind the parapet)', (24.5, C.WALL_TOP + 1, 0), side='right'),
           ])
    render(w, ortho('left'), 'out/palespire_castle_side.png', title='Left side elevation',
           note=f'Seen from the left (-x): the front is on the right. The tower is {C.TOWER_D} deep (ESTIMATE: assumed square). '
                f'The side faces show no slits: the corner cells open to the front and back.',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Front face (z = 0)', (0, 10, 0.0), side='right'),
               L(f'Corner turret, overhangs {C.TURRET_OUT}', (-1, C.BELFRY_Y0 + 2, -1), side='right'),
               L(f'Deepslate brick eaves (y={C.EAVE_Y})', (-1, C.EAVE_Y + 0.5, 5.5), side='right'),
           ])
    render(w, ortho('top'), 'out/palespire_castle_plan.png',
           title=f'Plan at the curtain walk (cut at y = {C.WALL_TOP + 1})',
           note=f'Front at the bottom. Pilasters {C.PIER_W} wide at the corners, the panel and the inner recess '
                f'each set back 1; walls {C.SHAFT_WALL} thick at the pilasters. A doorway from each tower onto the 2-wide walk.',
           clip={'y': (None, C.WALL_TOP + 1)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L(f'Walk-level floor (surface y={C.WALL_TOP + 1})', (5.5, C.WALL_TOP + 1, 3.5), side='left'),
               L('Corner pilaster', (0.5, C.WALL_TOP + 1, 0.5), side='left'),
               L('Panel and inner recess', (5.5, C.WALL_TOP + 1, 1.5), side='left'),
               L('Ladder on the pier', (C.SHAFT_WALL + 0.5, C.WALL_TOP + 1, 5.5), side='left'),
               L('Doorway onto the walk', (rt['x0'] + 1, C.WALL_TOP + 1, C.WALL_SETBACK + 1.5), side='right'),
               L('Walk, 2 wide', (25.5, C.WALL_TOP + 1, C.WALL_SETBACK + 1), side='right'),
               L('Deepslate brick parapet base (merlons above the cut)', (25.5, C.PARAPET_Y + 1, C.WALL_SETBACK - 0.5), side='right'),
               L('Stepped plinth at a pier foot', (info['wall']['piers'][3] + 0.5, 6, C.WALL_SETBACK - 1.5), side='right'),
           ])
    py = C.BELFRY_WIN_Y[0] + 1
    render(w, ortho('top'), 'out/palespire_castle_plan_belfry.png',
           title=f'Plan at the belfry (cut at y = {py})',
           note=f'A {C.TURRET_W} x {C.TURRET_W} turret on each corner, overhanging the shaft by {C.TURRET_OUT}; '
                f'the belfry walls between them are flush with the pilasters, with three lit slits a face.',
           clip={'y': (None, py)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Belfry floor', (5.5, lt['shaft_top'] + 1, 3.5), side='left'),
               L('Corner turret', (-0.5, py, -0.5), side='left'),
               L('Lit slit', (5.5, py, 0.5), side='left'),
               L('Ladder to the roof deck', (1.5, py, 4.5), side='left'),
               L('Curtain walk', (19.5, C.WALL_TOP + 1, C.WALL_SETBACK + 1.5), side='right'),
               L('Right belfry', (rt['x0'] + 5.5, lt['shaft_top'] + 1, 5.5), side='right'),
           ])
    render(w, ortho('left'), 'out/palespire_castle_section.png',
           title=f'Section through the left tower (x = {CUT}, the left window bay), seen from the left',
           note=f'The panel and the inner recess each 1 deep; floors at walking surfaces y={C.FLOORS[0] + 1} and '
                f'y={C.FLOORS[1] + 1}, the belfry floor at y={C.BELFRY_Y0}. A solid {C.PIER_CORE} x {C.PIER_CORE} pier '
                f'and solid corners leave a window bay behind each face; the ladder climbs the pier in the left bay.',
           clip={'x': (CUT, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style,
           labels=[
               L(f'Ground floor (surface y={C.FLOORS[0] + 1})', (CUT, C.FLOORS[0] + 1, 4.5), side='right'),
               L(f'Walk-level floor (y={C.FLOORS[1] + 1})', (CUT, C.FLOORS[1] + 1, 6.5), side='right'),
               L(f'Belfry floor (y={C.BELFRY_Y0})', (CUT, lt['shaft_top'] + 1, 7.5), side='right'),
               L('Roof deck', (CUT, C.EAVE_Y + 1, 9.5), side='right'),
               L('Front wall behind the two recesses', (CUT, 12, 2.5), side='right'),
               L('Ladder on the pier', (CUT + 0.9, 10, 5.5), side='right'),
               L('Solid corner', (CUT, 12, 7.5), side='left'),
               L('Back wall behind its recesses', (CUT, 9, 8.5), side='left'),
               L('Central storey', (CUT, C.CENTRAL_WIN_Y, 2.5), side='left'),
           ])
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_castle_cutaway.png',
           title=f'Cutaway: everything in front of z = {CUT_Z} removed (through the curtain walk)',
           note='Plank floors at the plinth top, the walk and the belfry; a doorway from each tower onto the curtain walk. '
                'The ladders are in the castle section.',
           clip={'z': (CUT_Z, None)}, min_long_side=MIN_LONG, style=cut_style,
           labels=[
               L('Walk-level floor', (5.5, C.FLOORS[1] + 1, CUT_Z), side='left'),
               L('Belfry', (5.5, lt['shaft_top'] + 1, CUT_Z), side='left'),
               L('Curtain wall, cut through the walk', (19.5, 6, CUT_Z), side='right'),
               L('Doorway onto the walk', (rt['x0'] + 0.5, C.WALL_TOP + 1.5, CUT_Z), side='right'),
               L('Right tower interior', (rt['x0'] + 6.5, 17, CUT_Z + 4), side='right'),
           ])

    # ---------------------------------------------------------- the single tower
    wt, it = C.build_single_tower()
    t = it['tower']
    W = C.TOWER_W
    wb, _ = C.build_single_tower(with_ground=False)
    tb = C.TURRET_W + C.TURRET_OUT
    render(wb, ortho('front'), 'out/palespire_tower_front.png', title='Palespire tower, front elevation',
           note=f"Base {W} wide (USER), outer face of one pilaster to the other; turrets from y={C.BELFRY_Y0}, eaves y={C.EAVE_Y}, "
                f"spire tips y={t['corner_tip']}, {t['central_tip']} and {t['mid_tip']}. Red lines: the 11-block base "
                f"and the 13-block turret span.",
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           guides=[((0, DIM_Y, -2), (W, DIM_Y, -2), RED),
                   ((0, DIM_Y - 1, -2), (0, DIM_Y + 1, -2), RED),
                   ((W, DIM_Y - 1, -2), (W, DIM_Y + 1, -2), RED),
                   ((-1, SPAN_Y, -2), (W + 1, SPAN_Y, -2), RED),
                   ((-1, SPAN_Y - 1, -2), (-1, SPAN_Y + 1, -2), RED),
                   ((W + 1, SPAN_Y - 1, -2), (W + 1, SPAN_Y + 1, -2), RED)],
           labels=[
               L(f"Tallest spire, tip y={t['mid_tip']}", (5.5, t['mid_tip'] + 0.5, 0), side='left'),
               L(f"Central turret spire, tip y={t['central_tip']}", (2.5, t['central_tip'] + 0.5, 0), side='left'),
               L(f'Turrets span {W + 2 * C.TURRET_OUT} (overhang {C.TURRET_OUT} each side)', (W + 0.5, SPAN_Y, -2), side='right'),
               L(f"Corner turret {C.TURRET_W} wide; {TURRET_TXT[0].lower()}{TURRET_TXT[1:]}",
                 (0.5, C.TURRET_WIN_Y[0] + 2, -1), side='left'),
               L(f'Stepped corbel, hangs {C.CORBEL_ROWS} rows', (-0.5, C.BELFRY_Y0 - 2.5, -1), side='left'),
               L(f'Corner pilaster {C.PIER_W} wide, ground to turret', (1, 14, 0), side='left'),
               L('Slit column by the pilaster, mirrored (USER)', (C.PUTLOG_U[0] + 0.75, C.PUTLOG_Y[1] + 1, C.PANEL_SET + 1),
                 side='left'),
               L(f'Tower base: {W} blocks wide (USER)', (W / 2 - 3, DIM_Y, -2), side='left'),
               L(f"Corner turret spire, tip y={t['corner_tip']}", (10.5, t['corner_tip'] + 0.5, 0), side='right'),
               L(f'Central storey: {len(C.CENTRAL_WIN_U)} windows, 1 x {C.CENTRAL_WIN_H} (USER)',
                 (C.CENTRAL_WIN_U[1] + 0.5, C.CENTRAL_WIN_Y + C.CENTRAL_WIN_H / 2, (C.TOWER_D - C.CENTRAL_W) // 2), side='right'),
               L(BELFRY_TXT,
                 (7.5, C.BELFRY_WIN_Y[0] + 2, 0), side='right'),
               L(f'Pointed arch, apex y={C.ARCH_SPRING + 3}', (5.5, C.ARCH_SPRING + 3.5, 1), side='right'),
               L('Quatrefoil 3 x 4, stairs in its corners', (6.5, C.QUATREFOIL_Y + 3.5, 2), side='right'),
               L(f'Panel {C.RECESS_U[1] - C.RECESS_U[0] + 1} wide, set back {C.PANEL_SET}', (2.5, 5.5, 1), side='right'),
               L(f'Stair-pair slits by the pilasters (USER): {len(C.PUTLOG_Y)} a side, half a block in',
                 (C.PUTLOG_U[1] + 0.25, C.PUTLOG_Y[3] + 1, C.PANEL_SET + 1), side='right'),
               L(f'Twin lancets, {C.LANCET_Y[1] - C.LANCET_Y[0] + 1} tall', (6.5, 12, 2), side='right'),
               L(f'Plinth {C.PLINTH_H} tall, 4 openings', (8.5, 1.5, 1), side='right'),
           ])
    render(wt, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_tower_iso.png',
           title='Palespire tower', note='One tower on its own: the same on all four faces, but the corner slits open to the front and back faces only.',
           min_long_side=MIN_LONG, style=style,
           labels=[L(f'Corner turret, overhangs {C.TURRET_OUT} on both axes', (-0.5, 31, -1), side='left'),
                   L('Inverted stepped corbel', (-0.5, C.BELFRY_Y0 - 2.5, -1), side='left'),
                   L('Corner pilaster', (0, 12, 0), side='left'),
                   L('Pointed-arch recess', (7.5, C.ARCH_SPRING, 1), side='right'),
                   L('Corner slits: stair pairs, half a block in (USER)',
                     (C.PUTLOG_U[1] + 0.25, C.PUTLOG_Y[2] + 1, C.PANEL_SET + 1), side='right'),
                   L('Side face: corner cells solid',
                     (C.PANEL_SET + 1, C.PUTLOG_Y[4] + 1, C.TOWER_D - 1 - C.PUTLOG_U[0] + 0.5), side='left'),
                   L('Central storey, turrets and spires', (5.5, C.CENTRAL_WIN_Y, 2), side='right'),
                   L('Round spire: rows of stairs, corners pulled in', (5.5, C.MID_BODY[1] + 2, 3.5), side='right')])
    render(wt, ortho('top'), 'out/palespire_tower_plan.png',
           title=f'Palespire tower, plan cut at y = {PLAN_Y} (through the lancets)',
           note=f'Front at the bottom. Corner pilasters {C.PIER_W} x {C.PIER_W}; on every face the panel is set back '
                f'{C.PANEL_SET} and the inner recess 1 more, with the lancets in its back.',
           clip={'y': (None, PLAN_Y)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[L('Corner pilaster', (0.5, PLAN_Y + 1, 0.5), side='left'),
                   L(f'Panel, set back {C.PANEL_SET}', (2.5, PLAN_Y + 1, 1.5), side='left'),
                   L('Inner recess and lancets', (4.5, PLAN_Y + 1, 2.5), side='right'),
                   L('Ladder on the pier', (C.SHAFT_WALL + 0.5, PLAN_Y + 1, 5.5), side='left'),
                   L(f'Solid pier, {C.PIER_CORE} x {C.PIER_CORE}', (5.5, PLAN_Y + 1, 5.5), side='right')])
    render(wt, ortho('front'), 'out/palespire_tower_section.png',
           title=f'Palespire tower, section (cut at z = {CUT}, through the front window bay)',
           note=f'Floors at walking surfaces y={C.FLOORS[0] + 1}, {C.FLOORS[1] + 1} and {C.BELFRY_Y0} (belfry); '
                f'behind the bay the solid {C.PIER_CORE} x {C.PIER_CORE} pier, solid corners either side. '
                'The ladders climb the pier in the left bay and the belfry wall.',
           clip={'z': (CUT, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style,
           labels=[L('Ground floor', (5.5, C.FLOORS[0] + 1, CUT), side='right'),
                   L('Second floor', (5.5, C.FLOORS[1] + 1, CUT), side='right'),
                   L('Belfry floor', (6.5, t['shaft_top'] + 1, CUT), side='right'),
                   L(f'Solid pier, {C.PIER_CORE} x {C.PIER_CORE}', (5.5, 10, CUT + 1), side='right'),
                   L('Solid corner', (3.5, 12, CUT), side='left')])


if __name__ == '__main__':
    main()
