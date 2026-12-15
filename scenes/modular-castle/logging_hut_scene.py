"""Logging hut and lumber store renders from the layered tooling (style +
buildings/logging_hut.json + form logging_hut): isometric views, plans of the
ground floor and the basement, front elevation, cutaways and sections.

    python -m blockrender scenes/modular-castle/logging_hut_scene.py

    out/logging_hut_iso_front_left.png   door side (yard, front door, loading door side)
    out/logging_hut_iso_rear.png         the back of the hut, the chimney, the log yard roof
    out/logging_hut_front_elevation.png  front (door side) elevation with world rulers, basement below grade
    out/logging_hut_plan.png             ground floor plan: workshop, hearth, stairwell (roof off)
    out/logging_hut_plan_basement.png    basement plan: the one storage room, vestibule, iron door
    out/logging_hut_cutaway.png          ground floor A: hearth, seating, stairwell (front and east wall off)
    out/logging_hut_cutaway_b.png        ground floor B: sawmill, axe rack, loading door (back and west wall off)
    out/logging_hut_cutaway_basement.png the basement store from the north-west (ceiling, west and back rings off)
    out/logging_hut_cutaway_basement_b.png the basement store from the north-east (the west run's fronts)
    out/logging_hut_section_stair.png    section down the cellar stair (west wall off)
    out/logging_hut_section_chests.png   section through the east chest run (basement, from the west)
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
BASEMENT_PITCH = 55        # ESTIMATE (view only): steeper look into the basement (as the basement comparison)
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
    cel = info['cellar']
    RX0, RX1, RZ0, RZ1 = cel['box']
    dx_, _, dz_ = cel['door']
    fox, foz = cel['foot']
    col = {}                                         # wood -> its double-chest column
    for q in cel['columns']:
        col.setdefault(q['wood'], q)
    ccx = lambda k: sum(c[0] for c in col[k]['cells']) / 2 + 0.5                       # noqa: E731
    ccz = lambda k: sum(c[1] for c in col[k]['cells']) / 2 + 0.5                       # noqa: E731
    run_of = {q['wood']: q['run'] for q in cel['columns']}
    gol = cel['golems']
    tcx, _, tcz = cel['tool_chest']
    n_dc = len(cel['columns'])
    ex = RX1 - 1                                     # the east run's chest row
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
                   L(f'Basement under the plot (12 x 12), floor Y {wy + B} (below grade)', (RX1 + 1.0, B + 1.0, RZ1 - 1.0), 'right')],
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
                   L(f'Basement (below grade), floor Y {wy + B}', (X0 + 1.0, B + 0.5, Z1), 'left')],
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
    wood_labels = lambda y: [L(f'{NAMES[k]}: logs, planks, stripped logs',                # noqa: E731
                               (ccx(k), y, ccz(k)),
                               'right' if run_of[k] == 'east' else 'left')
                             for k in m['woods']]
    render(both, ortho('top'), f'{OUT}/logging_hut_plan_basement.png', clip={'y': (None, B + 1)},
           labels=wood_labels(B + 1.0) + [
                   L('ONE iron door, a polished-blackstone button each side', (dx_ + 0.5, B + 1.0, dz_ + 0.2), 'left'),
                   L('Vestibule: cellar stair up to the front door', (sx + 0.5, tr[1][1] + 1.0, tr[1][2] + 0.5), 'left'),
                   L('Foot of the stair, a lantern over it', (fox + 0.5, B, foz + 0.8), 'left'),
                   L('Copper chest + golem (west and front runs)', (gol['A']['copper'][0] + 0.5, B + 1.0, gol['A']['copper'][2] + 0.2), 'right'),
                   L('Tool chest: spare axes and saw blades', (tcx + 0.5, B + 1.0, tcz + 0.5), 'right'),
                   L('Copper chest + golem (east run)', (gol['B']['copper'][0] + 0.5, B + 1.0, gol['B']['copper'][2] + 0.8), 'right'),
                   L('Sunken strip (one row down), diorite', (ex - 0.5, B - 1.0, 9.5), 'right'),
                   L('Corner pillar (deepslate tiles)', (RX1 - 0.5, B + 1.0, RZ1 - 0.5), 'right')],
           title=f'{title}: basement plan, the lumber store (floor Y {wy + B}, walls cut 2 high): '
                 f'{n_dc // 3} chest columns, {n_dc} double chests',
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
    # ---- basement cutaways: the ceiling off (cut at the cornice row); A from the north-west
    # (west and back rings off: east and front runs, stair, door, copper chests), B from the
    # north-east (east run and back ring off: the west run's fronts, the door from inside)
    spacer = lambda rid: [q for r in cel['runs'] if r['id'] == rid for q in r['spacers']][0]   # noqa: E731
    render(both, iso('front-left', yaw=YAW, pitch=BASEMENT_PITCH), f'{OUT}/logging_hut_cutaway_basement.png',
           clip={'y': (None, B + 3), 'x': (RX0 + 1, None), 'z': (RZ0 + 1, None)},
           labels=[L(f'{NAMES[k]} column (3 double chests)', (ccx(k), B + 2.0, ccz(k)),
                     'left' if run_of[k] == 'front' else 'right')
                   for k in m['woods'] if run_of[k] != 'west'] + [
                   L('Frames on the diorite band: logs, planks', (ex + 0.9, B + 2.5, ccz('dark_oak')), 'right'),
                   L('Spacer pillar (deepslate tiles); cornice above the band', (spacer('east')[0] + 0.5, B + 4.0, spacer('east')[1] + 0.5), 'right'),
                   L('Iron door to the stair vestibule', (dx_ + 0.5, B + 1.0, dz_ + 0.5), 'left'),
                   L('Vestibule wall (the west run is behind it: view B)', (RX0 + 3.5, B + 4.0, 8.5), 'left'),
                   L('Copper chests and golems; tool chest between', (tcx + 0.5, B + 1.0, tcz + 0.5), 'left'),
                   L('Cellar stair (solid under every step)', (sx + 0.5, tr[2][1] + 1.0, tr[2][2] + 0.5), 'left')],
           title=f'{title}: basement cutaway A from the north-west (above Y {wy + B + 3}, the west and back rings off)',
           scale=CUT_SCALE, **kw)
    sx_w = cel['strip']
    render(both, iso('front-right', yaw=YAW, pitch=BASEMENT_PITCH), f'{OUT}/logging_hut_cutaway_basement_b.png',
           clip={'y': (None, B + 3), 'x': (None, ex - 2), 'z': (RZ0 + 1, None)},
           labels=[L(f'{NAMES[k]} column (3 double chests)', (ccx(k), B + 2.0, ccz(k)),
                     'right' if run_of[k] == 'front' else 'left')
                   for k in m['woods'] if run_of[k] != 'east'] + [
                   L('Bottom chest: frame on its front, in the sunken strip', (lambda f: (f[0] + 0.1, f[1] + 0.5, f[2] + 0.5))(
                       [q for q in cel['columns'] if q['wood'] == 'spruce' and q['y'] == cel['low']][0]['frame']), 'right'),
                   L('Iron door from the room, a button over it', (dx_ + 0.9, B + 1.0, dz_ + 0.5), 'right'),
                   L('Step stair out of the strip', (bm['step_stairs'][0][0][0] + 0.5, B - 0.5, bm['step_stairs'][0][0][1] + 0.5), 'right'),
                   L('Copper golem at its copper chest', (gol['B']['golem'][0] + 0.5, B + 0.8, gol['B']['golem'][2] + 0.5), 'right')],
           title=f'{title}: basement cutaway B from the north-east (the east run, its strip and the back ring off)',
           scale=CUT_SCALE, **kw)
    # ---- section down the stair (west wall off), seen from the west
    render(both, ortho('left'), f'{OUT}/logging_hut_section_stair.png', clip={'x': (sx, sx), 'y': (None, wt)},
           labels=[L(f'Cellar stair: 6 steps, Y {wy + B} to {wy}', (sx + 0.5, tr[2][1] + 0.5, tr[2][2] + 0.5), 'left'),
                   L('3 clear rows over every step', (sx + 0.5, tr[1][1] + 2.5, tr[1][2] + 0.5), 'left'),
                   L('Top tread, flush with the floor; landing by the front door', (sx + 0.5, -0.5, tr[-1][2] + 0.5), 'right'),
                   L('Foot: step off east to the iron door', (sx + 0.5, B + 0.3, tr[0][2] + 0.5), 'right'),
                   L('Solid under every step', (sx + 0.5, B + 1.0, tr[3][2] + 0.5), 'right'),
                   L('Ground floor (spruce planks on a 2-thick slab)', (sx + 0.5, -1.0, 4.5), 'left'),
                   L('Stairwell rail', (sx + 0.5, 0.5, tr[1][2] + 0.5), 'right')],
           title=f'{title}: section down the cellar stair (x {sx}), seen from the west', scale=CUT_SCALE, **kw)
    # ---- section through the east chest run, seen from the west
    east = [k for k in m['woods'] if run_of[k] == 'east']
    render(both, ortho('left'), f'{OUT}/logging_hut_section_chests.png',
           clip={'x': (ex - 1, RX1), 'y': (cel['low'] - 2, -1), 'z': (RZ0 + 1, RZ1 - 1)},
           labels=[L(f'{NAMES[k]}', (ex + 0.5, B + 2.5, ccz(k)), 'right' if i == 2 else 'left')
                   for i, k in enumerate(east)] + [
                   L('Logs (floor row; frame on the band, left)', (ex + 0.5, B + 0.5, ccz(east[0]) - 0.5), 'right'),
                   L('Planks (above; frame on the band, right)', (ex + 0.5, B + 1.5, ccz(east[0]) + 0.5), 'right'),
                   L('Stripped logs (bottom row; frame on its front)', (ex + 0.5, B - 0.5, ccz(east[1])), 'right'),
                   L('Spacer pillar between columns', (ex + 0.5, B + 1.0, ccz(east[1]) + 1.5), 'right')],
           title=f'{title}: the east chest run in the basement (x {ex}), seen from the west: '
                 f'a column of 3 double chests per wood', scale=CUT_SCALE + 12, **kw)
    # ---- section looking along z through the middle of the hut and the log yard
    zc = info['stack_z0'] + 3
    render(both, ortho('back'), f'{OUT}/logging_hut_section.png', clip={'z': (None, zc)},
           labels=[L('Basement chest column (dark oak): 3 double chests', (ex + 0.5, B + 1.0, zc + 0.5), 'right'),
                   L('Open rafters, tie beams and lanterns', (X0 + 4.5, wt, 6.5), 'left'),
                   L('Stair hall: cellar stair under the rail', (sx + 0.5, -2.0, zc + 0.5), 'left'),
                   L('Aisle along the hut wall', (X1 + 1.5, 0.0, 6.5), 'right'),
                   L('Log stack (7 deep, here row 4 of 7)', (info['stacks'] + 1.0, 1.5, zc + 0.5), 'right'),
                   L('Lean-to roof falls outward (stairs)', (X1 + 2.5, wt - 1.0, zc + 0.5), 'right')],
           title=f'{title}: section through the hut, basement and covered log yard (z {zc})',
           scale=CUT_SCALE, **kw)


if __name__ == '__main__':
    main()
