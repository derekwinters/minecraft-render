"""Logging hut and lumber store renders from the layered tooling (style +
buildings/logging_hut.json + form logging_hut): isometric from the door side and
from the back, plan, front elevation, interior cutaway and a section through the
log yard.

    python -m blockrender scenes/modular-castle/logging_hut_scene.py

    out/logging_hut_iso_front_left.png   door side (yard, front door, loading door side)
    out/logging_hut_iso_rear.png         the quiet back of the hut and the log yard roof
    out/logging_hut_front_elevation.png  front (door side) elevation with world rulers
    out/logging_hut_plan.png             plan, roof and tie beams off
    out/logging_hut_cutaway.png          interior A: sorting wall, sawmill (roof, front and east wall off)
    out/logging_hut_cutaway_b.png        interior B: axe rack, pallets, loading door (roof, back and west wall off)
    out/logging_hut_section.png          section through the hut and the covered log yard

Every number comes from the data files; the constants here only say what to show.
The module frame has +z = the door side = south in the world (placement in
logging_hut_site.py); the renders draw the build in that frame.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
import logging_hut_site as S                           # noqa: E402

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
    hut = S.sub(w, own['hut'])                      # no pad layer: the hut and its yards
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
    wt, yr = info['wall_top'], info['ridge']
    wy = S.WALK_Y
    m_stand = b.m['armor_stands'][0]
    title = 'Logging hut and lumber store'
    note = (f'standalone 16 x 16 plot module (usable 12 x 12), hut {X1 - X0 + 1} x {Z1 - Z0 + 1}, '
            f'walking level Y {wy}; style {S.STYLE}; {len(own["hut"])} blocks')
    kw = dict(note=note, style=st, compass=ROSE)
    # ---- front-left iso: from the door side (library "back-right" camera)
    render(both, iso('back-right', yaw=YAW), f'{OUT}/logging_hut_iso_front_left.png',
           labels=[lab('Front door', 'left'), lab('Deepslate-tile gable roof', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left'),
                   L(f'{walls_text}, to Y {wy + wt}',
                     (X0 + 2.5, 4.2, Z1 + 1.0), 'left'),
                   L(f'Ridge Y {wy + yr}, walking level Y {wy}', (X0 + 4.5, yr + 0.5, 6.5), 'left')],
           title=f'{title}: door side (front-left)', scale=ISO_SCALE, **kw)
    # ---- rear iso
    render(both, iso('front-left', yaw=YAW), f'{OUT}/logging_hut_iso_rear.png',
           labels=[L('Back wall: the sorting wall is inside, against it', (X0 + 4.5, 3.0, Z0), 'left'),
                   L('Log yard lean-to roof falls to the east', (info['stacks'] + 1.0, wt - 1.5, 4.5), 'right'),
                   L('Log stacks, one row per wood (ends)', (info['stacks'] + 1.0, 1.0, info['stack_z0']), 'right'),
                   L('Gravel lane in the plot border', (3.0, 0, 0.5), 'left'),
                   L(f'Walls to Y {wy + wt}, ridge Y {wy + yr}', (X0 + 6.5, yr, 6.5), 'left')],
           title=f'{title}: rear', scale=ISO_SCALE, **kw)
    # ---- front elevation (door side)
    render(both, ortho('back'), f'{OUT}/logging_hut_front_elevation.png',
           labels=[lab('Front door', 'left'), lab('Deepslate-tile gable roof', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left')],
           title=f'{title}: front elevation (door side)', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=lambda x: S.SITE_CHUNK[0] * 16 + x, ruler_vmap=lambda y: y + wy,
           ruler_hfmt=lambda v: str(S.SITE_CHUNK[0] * 16 + v) if v % 2 == 0 else '', ruler_htitle='X (world, placeholder site)',
           ruler_vtitle='Y (world)', **kw)
    # ---- plan, roof and beams off
    render(both, ortho('top'), f'{OUT}/logging_hut_plan.png', clip={'y': (None, PLAN_CUT)},
           labels=[lab('Sorting wall: a chest and barrel bay per wood', 'right'),
                   lab('Stonecutters: the saws', 'left'), lab('Crafting table', 'left'),
                   lab('Grindstone', 'left'),
                   L(f'Axe rack above (frames at Y {wy + 2}..{wy + 3})', (ix0 + 1.5, 0.5, iz1 + 0.5), 'left'),
                   lab('Plank pallets', 'right'), lab('Loading doors to the log yard', 'right'),
                   lab('Covered log yard: a stack per wood', 'right'),
                   lab('Hand cart in the cart bay', 'right'), lab('Front door', 'left'),
                   lab('Chopping blocks', 'left'), lab('Sawbuck: logs being stripped', 'left')],
           title=f'{title}: plan (cut at Y {wy + PLAN_CUT}, roof and upper walls off)', scale=CUT_SCALE, **kw)
    # ---- interior cutaway A: roof, tie beams, front wall and east wall off (back wall + sawmill)
    render(both, iso('back-right', yaw=YAW), f'{OUT}/logging_hut_cutaway.png',
           clip={'y': (None, wt - 1), 'x': (None, ix1), 'z': (None, iz1)},
           labels=[lab('Sorting wall: a chest and barrel bay per wood', 'left'),
                   lab('Stonecutters: the saws', 'right'), lab('Crafting table', 'right'),
                   lab('Grindstone', 'right'),
                   L('Fletching table (handles)', (ix0 + 0.5, 1.0, 8.5), 'right'),
                   L('Planing bench', (5.5, 1.0, 6.5), 'left'),
                   L('Offcut barrels (sawdust)', (ix0 + 0.5, 2.0, 9.5), 'right')],
           title=f'{title}: interior cutaway A, back wall and sawmill', scale=CUT_SCALE, **kw)
    # ---- interior cutaway B: seen from behind, back wall and west wall off (axe rack, pallets, loading door)
    render(both, iso('front-left', yaw=YAW), f'{OUT}/logging_hut_cutaway_b.png',
           clip={'y': (None, wt - 1), 'x': (ix0, None), 'z': (iz0, None)},
           labels=[lab('Axe rack: item frames', 'left'),
                   L('Lumberjack kit on an armour stand', (m_stand[0] + 0.5, 1.2, m_stand[1] + 0.5), 'left'),
                   L('Lectern: tally book', (b.m['lectern'][0] + 0.5, 1.0, b.m['lectern'][1] + 0.5), 'left'),
                   L('Plank pallets (birch, dark oak)', (ix1 + 0.5, 1.5, 7.5), 'right'),
                   L('Loading double door to the log yard', (ix1 + 0.9, 1.0, 6.0), 'right'),
                   L('Sorting wall bays (from behind)', (ix0 + 3.5, 1.0, iz0 + 0.5), 'right'),
                   L('Front door', (info['front_door'] + 0.5, 1.0, iz1 + 0.5), 'left')],
           title=f'{title}: interior cutaway B, axe rack and loading door', scale=CUT_SCALE, **kw)
    # ---- section looking along z through the middle of the hut and the log yard
    zc = info['stack_z0'] + 3
    render(both, ortho('back'), f'{OUT}/logging_hut_section.png', clip={'z': (None, zc)},
           labels=[L('Sorting wall bay: chest, barrel, plank and log samples', (ix0 + 3.5, 2.0, 3.5), 'left'),
                   L('Open rafters, tie beams and lanterns', (X0 + 4.5, wt, 6.5), 'left'),
                   L('Plank pallet', (ix1 + 0.5, 1.5, 7.5), 'right'),
                   L('Aisle along the hut wall', (X1 + 1.5, 0.0, 6.5), 'right'),
                   L('Log stack (7 deep, here row 4 of 7)', (info['stacks'] + 1.0, 1.5, zc + 0.5), 'right'),
                   L('Lean-to roof falls outward (stairs)', (X1 + 2.5, wt - 1.0, zc + 0.5), 'right')],
           title=f'{title}: section through the hut and covered log yard (z {zc})',
           scale=CUT_SCALE, **kw)


if __name__ == '__main__':
    main()
