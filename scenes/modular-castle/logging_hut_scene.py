"""Logging hut and lumber store renders from the layered tooling (style +
buildings/logging_hut.json + form logging_hut): isometric views, plans of the
ground floor and the basement, front elevation, cutaways and sections.

    python -m blockrender scenes/modular-castle/logging_hut_scene.py

    out/logging_hut_iso_front_left.png   door side (yard, front door, loading door side)
    out/logging_hut_iso_rear.png         the back of the hut, the chimney, the log yard roof
    out/logging_hut_front_elevation.png  front (door side) elevation with world rulers, basement below grade
    out/logging_hut_plan.png             ground floor plan: workshop, hearth, stairwell (roof off)
    out/logging_hut_plan_basement.png    basement plan: sorting wall, pallets, offcuts
    out/logging_hut_cutaway.png          ground floor A: hearth, seating, stairwell (front and east wall off)
    out/logging_hut_cutaway_b.png        ground floor B: sawmill, axe rack, loading door (back and west wall off)
    out/logging_hut_cutaway_basement.png the basement store (everything above it off)
    out/logging_hut_section_stair.png    section down the cellar stair (west wall off)
    out/logging_hut_section_sorting.png  section through the sorting wall (basement, from the west)
    out/logging_hut_section.png          section through the hut and the covered log yard

USER (Dec 2026): storage in the basement, stairs not ladders, main level decorative
and functional. Every number comes from the data files; the constants here only say
what to show. The module frame has +z = the door side = south in the world
(placement in logging_hut_site.py); the renders draw the build in that frame.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
import logging_hut_site as S                           # noqa: E402
from castlekit.forms.logging_hut import NAMES         # noqa: E402

OUT = os.environ.get('OUT', 'out')
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 66              # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 84              # ESTIMATE (view only): px per block, cutaway / plan / section
ELEV_SCALE = 96             # ESTIMATE (view only): px per block, elevation
PLAN_CUT = 1                # ESTIMATE (view only): plan cuts the build at this height above the walking level
YAW = 35                    # ESTIMATE (view only): turn toward the front face
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # module frame, placed with rotate 0


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info, b, own = S.build()
    both = w
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    acc = {t: (t, pt, side) for t, pt, side in info['accents']}
    nm = lambda role: b.roles(role).replace('_', ' ')                                  # noqa: E731
    roof_text = f'{nm("roof_stairs").replace(" stairs", "").capitalize()} gable roof'
    text = {'Deepslate-tile gable roof': roof_text}     # the form's label key -> what the roles draw
    lab = lambda key, side=None: L(*(lambda t, pt, s: (text.get(t, t), pt, side or s))(*acc[key]))   # noqa: E731
    frame = b.roles.map.get('frame_post')
    walls_text = (f'Walls: {nm("wall")} in a {frame.replace("_", " ")} frame on {nm("base")}' if frame
                  else f'Walls: {nm("wall")} on {nm("base")}')
    X0, X1, Z0, Z1 = info['box']
    ix0, ix1, iz0, iz1 = info['interior']
    wt, yr, B = info['wall_top'], info['ridge'], info['basement']
    wy = S.WALK_Y
    m = b.m
    bm = m['basement']
    tr = info['treads']
    sx = m['stairs']['x']
    hx, hz = info['hearth']
    bx = info['bay_x']
    m_stand = m['armor_stands'][0]
    title = 'Logging hut and lumber store'
    note = (f'standalone 16 x 16 plot module (usable 12 x 12), hut {X1 - X0 + 1} x {Z1 - Z0 + 1}, '
            f'walking level Y {wy}, basement floor Y {wy + B}; style {S.STYLE}; {len(own["hut"])} blocks. '
            f'Storage in the basement, stairs not ladders (USER); layout PROPOSAL')
    kw = dict(note=note, style=st, compass=ROSE)
    # ---- front-left iso: from the door side (library "back-right" camera)
    render(both, iso('back-right', yaw=YAW), f'{OUT}/logging_hut_iso_front_left.png',
           labels=[lab('Front door', 'left'), lab('Deepslate-tile gable roof', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left'),
                   L(f'{walls_text}, to Y {wy + wt}',
                     (X0 + 2.5, 4.2, Z1 + 1.0), 'left'),
                   L(f'Chimney (hearth inside), ridge Y {wy + yr}', (hx + 0.5, yr + 1.5, hz + 0.5), 'left'),
                   L(f'Basement under the hut, floor Y {wy + B} (below grade)', (X1 + 0.5, B + 1.0, Z1 - 1.0), 'right')],
           title=f'{title}: door side (front-left)', scale=ISO_SCALE, **kw)
    # ---- rear iso
    render(both, iso('front-left', yaw=YAW), f'{OUT}/logging_hut_iso_rear.png',
           labels=[L('Back wall: the hearth is inside, the stack rises through the roof', (hx + 0.5, 3.0, Z0), 'left'),
                   L('Log yard lean-to roof falls to the east', (info['stacks'] + 1.0, wt - 1.5, 4.5), 'right'),
                   L('Log stacks, one row per wood (ends)', (info['stacks'] + 1.0, 1.0, info['stack_z0']), 'right'),
                   L('Gravel lane in the plot border', (3.0, 0, 0.5), 'left'),
                   L('Basement walls (deepslate bricks), below grade', (X0 + 1.0, B + 1.0, Z0), 'left'),
                   L(f'Walls to Y {wy + wt}, ridge Y {wy + yr}', (X0 + 6.5, yr, 6.5), 'left')],
           title=f'{title}: rear', scale=ISO_SCALE, **kw)
    # ---- front elevation (door side)
    render(both, ortho('back'), f'{OUT}/logging_hut_front_elevation.png',
           labels=[lab('Front door', 'left'), lab('Deepslate-tile gable roof', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left'),
                   L('Chimney stack', (hx + 0.5, yr + 1.0, hz + 0.5), 'left'),
                   L(f'Basement (below grade), floor Y {wy + B}', (X0 + 1.0, B + 1.5, Z1), 'left')],
           title=f'{title}: front elevation (door side)', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=lambda x: x, ruler_vmap=lambda y: y + wy,
           ruler_hfmt=lambda v: str(v) if v % 2 == 0 else '', ruler_htitle='X (from the plot corner; no world site set)',
           ruler_vtitle='Y (world)', **kw)
    # ---- ground floor plan, roof and beams off
    render(both, ortho('top'), f'{OUT}/logging_hut_plan.png', clip={'y': (None, PLAN_CUT)},
           labels=[lab('Hearth: fireplace and chimney', 'left'),
                   L('Rug and two chairs at the fire', (hx + 0.5, 0.5, hz + 2.5), 'right'),
                   L('Cellar stair down (top tread by the front door)', (sx + 0.5, -0.5, tr[-1][2] + 0.5), 'left'),
                   L('Stairwell rail (spruce fence)', (sx + 1.5, 1.0, tr[3][2] + 0.5), 'left'),
                   lab('Grindstone', 'left'),
                   lab('Stonecutters: the saws', 'right'), lab('Crafting table', 'right'),
                   L('Fletching table (handles)', (ix1 + 0.5, 1.0, m['sawmill']['fletching'] + 0.5), 'right'),
                   L('Planing bench', (m['bench'][1] + 0.5, 1.0, m['bench_z'] + 0.5), 'right'),
                   L(f'Axe rack above (frames at Y {wy + 2}..{wy + 3})', (m['axe_rack'][1] + 0.5, 0.5, iz1 + 0.5), 'left'),
                   lab('Loading doors to the log yard', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'), lab('Front door', 'left'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left')],
           title=f'{title}: ground floor plan, workshop and hearth (cut at Y {wy + PLAN_CUT}, roof off)',
           scale=CUT_SCALE, **kw)
    # ---- basement plan
    bay = info['bays']
    render(both, ortho('top'), f'{OUT}/logging_hut_plan_basement.png', clip={'y': (None, B + 1)},
           labels=[L('Sorting wall: chest (planks) under a barrel (logs) per wood', (bx + 0.5, B + 1.0, bay['acacia'] + 0.5), 'right'),
                   L('Oak bay (north end)', (bx + 0.5, B + 1.0, bay['oak'] + 0.5), 'right'),
                   L('Cherry bay (south end)', (bx + 0.5, B + 1.0, bay['cherry'] + 0.5), 'right'),
                   L('Plank pallets: spruce, birch, dark oak', (bm['pallets'][1][0] + 0.5, B + 1.0, iz0 + 0.5), 'left'),
                   L('Offcut barrels (2 stacked)', (bm['offcuts'][0] + 0.5, B + 1.0, bm['offcuts'][1] + 0.5), 'right'),
                   L('Chest of spare axes and saw blades', (bm['tool_chest'][0] + 0.5, B + 1.0, bm['tool_chest'][1] + 0.5), 'left'),
                   L('Cellar stair: up to the front door', (sx + 0.5, tr[1][1] + 1.0, tr[1][2] + 0.5), 'left'),
                   L('Foot of the stair: step off east', (info['landings'][1][0] + 0.5, B, info['landings'][1][1] + 0.5), 'left')],
           title=f'{title}: basement plan, the lumber store (floor Y {wy + B}, walls cut 2 high)',
           scale=CUT_SCALE, **kw)
    # ---- interior cutaway A: roof, tie beams, front wall and east wall off (back wall: hearth, stairwell)
    render(both, iso('back-right', yaw=YAW), f'{OUT}/logging_hut_cutaway.png',
           clip={'y': (-1, wt - 1), 'x': (None, ix1), 'z': (None, iz1)},
           labels=[lab('Hearth: fireplace and chimney', 'left'),
                   L('Rug and two chairs at the fire', (hx + 0.5, 0.6, hz + 2.5), 'right'),
                   lab('Grindstone', 'left'),
                   L('Stairwell with a spruce rail', (sx + 1.0, 1.0, tr[3][2] + 0.5), 'left'),
                   L('Cellar stair: top tread by the front door', (sx + 0.5, -0.5, tr[-1][2] + 0.5), 'left'),
                   L('Planing bench', (m['bench'][1] + 0.5, 1.0, m['bench_z'] + 0.5), 'right'),
                   L('Side window over the stairwell', (X0 + 0.5, 2.5, m['side_windows'][0] + 0.5), 'left')],
           title=f'{title}: interior cutaway A, hearth and stairwell', scale=CUT_SCALE, **kw)
    # ---- interior cutaway B: seen from behind, back wall and west wall off
    render(both, iso('front-left', yaw=YAW), f'{OUT}/logging_hut_cutaway_b.png',
           clip={'y': (-1, wt - 1), 'x': (ix0, None), 'z': (iz0, None)},
           labels=[lab('Axe rack: item frames', 'left'),
                   L('Lumberjack kit on an armour stand', (m_stand[0] + 0.5, 1.2, m_stand[1] + 0.5), 'right'),
                   L('Lectern: tally book', (m['lectern'][0] + 0.5, 1.0, m['lectern'][1] + 0.5), 'right'),
                   lab('Stonecutters: the saws', 'right'), lab('Crafting table', 'right'),
                   L('Fletching table (handles)', (ix1 + 0.5, 1.0, m['sawmill']['fletching'] + 0.5), 'right'),
                   L('Loading double door to the log yard', (ix1 + 0.9, 1.0, 6.0), 'right'),
                   L('Chairs at the hearth', (hx + 1.5, 0.6, hz + 2.5), 'left'),
                   L('Cellar stair (stairwell)', (sx + 0.5, -0.5, tr[4][2] + 0.5), 'left')],
           title=f'{title}: interior cutaway B, sawmill, axe rack and loading door', scale=CUT_SCALE, **kw)
    # ---- basement cutaway: everything from the ground slab up off
    render(both, iso('back-right', yaw=YAW), f'{OUT}/logging_hut_cutaway_basement.png',
           clip={'y': (None, B + 3), 'x': (None, X1), 'z': (None, iz1)},
           labels=[L('Sorting wall: a chest and barrel bay per wood', (bx + 0.5, B + 1.5, bay['jungle'] + 0.5), 'right'),
                   L('Plank and log samples over each bay', (bx + 0.5, B + 3.0, bay['dark_oak'] + 0.5), 'right'),
                   L('Plank pallets', (bm['pallets'][1][0] + 0.5, B + 2.0, iz0 + 0.5), 'left'),
                   L('Offcut barrels', (bm['offcuts'][0] + 0.5, B + 1.5, bm['offcuts'][1] + 0.5), 'right'),
                   L('Spare axes and saw blades', (bm['tool_chest'][0] + 0.5, B + 0.8, bm['tool_chest'][1] + 0.5), 'left'),
                   L('Cellar stair (vault stairs, solid under every step)', (sx + 0.5, tr[2][1] + 1.0, tr[2][2] + 0.5), 'left'),
                   L('Deepslate-brick walls, polished deepslate floor (as the vault)', (X0 + 0.5, B + 1.0, 6.5), 'left')],
           title=f'{title}: basement cutaway, the lumber store (above Y {wy + B + 3} and the front wall off)',
           scale=CUT_SCALE, **kw)
    # ---- section down the stair (west wall off), seen from the west
    render(both, ortho('left'), f'{OUT}/logging_hut_section_stair.png', clip={'x': (sx, sx), 'y': (None, wt)},
           labels=[L(f'Cellar stair: 6 steps, Y {wy + B} to {wy}', (sx + 0.5, tr[2][1] + 0.5, tr[2][2] + 0.5), 'left'),
                   L('3 clear rows over every step', (sx + 0.5, tr[1][1] + 2.5, tr[1][2] + 0.5), 'left'),
                   L('Top tread, flush with the floor; landing by the front door', (sx + 0.5, -0.5, tr[-1][2] + 0.5), 'right'),
                   L('Foot of the stair (step off east)', (sx + 0.5, B + 0.3, tr[0][2] + 0.5), 'right'),
                   L('Solid under every step', (sx + 0.5, B + 1.0, tr[3][2] + 0.5), 'right'),
                   L('Ground floor (spruce planks on a 2-thick slab)', (sx + 0.5, -1.0, 4.5), 'left'),
                   L('Stairwell rail', (sx + 0.5, 0.5, tr[1][2] + 0.5), 'right')],
           title=f'{title}: section down the cellar stair (x {sx}), seen from the west', scale=CUT_SCALE, **kw)
    # ---- section through the sorting wall, seen from the west
    render(both, ortho('left'), f'{OUT}/logging_hut_section_sorting.png', clip={'x': (bx, bx), 'y': (B - 2, -1)},
           labels=[L(f'{NAMES[k]}', (bx + 0.5, B + 3.8 - 0.5 * (i if bay[k] <= 5 else 6 - i), bay[k] + 0.5),
                     'right' if bay[k] <= 5 else 'left')
                   for i, k in enumerate(m['woods'])] +
                  [L('Chest: planks', (bx + 0.5, B + 0.5, bay['oak'] + 0.5), 'right'),
                   L('Barrel: logs and offcuts', (bx + 0.5, B + 1.5, bay['cherry'] + 0.5), 'left')],
           title=f'{title}: the sorting wall in the basement (x {bx}), seen from the west: '
                 f'per wood a chest, a barrel, a plank and a log sample', scale=CUT_SCALE + 12, **kw)
    # ---- section looking along z through the middle of the hut and the log yard
    zc = info['stack_z0'] + 3
    render(both, ortho('back'), f'{OUT}/logging_hut_section.png', clip={'z': (None, zc)},
           labels=[L('Sorting wall bay (basement): chest, barrel, plank and log samples', (bx + 0.5, B + 2.0, zc + 0.5), 'right'),
                   L('Open rafters, tie beams and lanterns', (X0 + 4.5, wt, 6.5), 'left'),
                   L('Stair hall: cellar stair under the rail', (sx + 0.5, -2.0, zc + 0.5), 'left'),
                   L('Aisle along the hut wall', (X1 + 1.5, 0.0, 6.5), 'right'),
                   L('Log stack (7 deep, here row 4 of 7)', (info['stacks'] + 1.0, 1.5, zc + 0.5), 'right'),
                   L('Lean-to roof falls outward (stairs)', (X1 + 2.5, wt - 1.0, zc + 0.5), 'right')],
           title=f'{title}: section through the hut, basement and covered log yard (z {zc})',
           scale=CUT_SCALE, **kw)


if __name__ == '__main__':
    main()
