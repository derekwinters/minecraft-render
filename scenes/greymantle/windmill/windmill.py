"""Windmill: renders.

    python -m blockrender scenes/greymantle/windmill/windmill.py

    out/windmill_iso_front.png        from the front-right: the sails, the cap, the tapering tower, both doors
    out/windmill_iso_rear.png         from the back-right: the farm door, the back of the cap
    out/windmill_front.png            front elevation with rulers (in-game Y): the sails' sweep and clearance
    out/windmill_side.png             side elevation from the east: the sails standing clear in front of the tower
    out/windmill_plan_ground.png      ground floor (the grain store): hay, barrels, chests, ladder A, both doors
    out/windmill_plan_milling.png     milling floor: the millstones and chutes, upright shaft, ladders
    out/windmill_plan_sack.png        sack floor in the cap: grain bins, brake wheel, wallower, hoist head
    out/windmill_cutaway_ground.png   the grain store in 3D
    out/windmill_cutaway_milling.png  the milling floor in 3D
    out/windmill_cutaway_sack.png     the sack floor and the windshaft in 3D
    out/windmill_section.png          section at x 7 through the shafts, the hoist and the door

All dimensions are the named constants in windmill_kit.py and
windmill_common.py (USER / COUNT / ESTIMATE tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import windmill_kit as K                              # noqa: E402
from blockrender import render, iso, ortho, Style     # noqa: E402
from blockrender import L as _L                       # noqa: E402


def L(text, at, side='auto'):
    """A label; `side` only where the automatic side would cross leaders."""
    return _L(text, at, side)


OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_ELEV, SC_PLAN, SC_CUT, SC_SEC = 64, 64, 100, 84, 64   # ESTIMATE (view only): px per block
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable area
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731

w, info = K.build()
G, F0, F1, F2 = K.GROUND, K.F0, K.F1, K.F2
XC, ZC, HY, SZ, CZ = K.XC, K.ZC, K.HUB_Y, K.SAIL_Z, K.CLOTH_Z
TX, TZ = K.USABLE_X, K.USABLE_Z
FOOT = (f'one {K.PLOT} x {K.PLOT} plot: the tower on the usable 12 x 12 (x {TX[0]}..{TX[1]}, z {TZ[0]}..{TZ[1]}); '
        f'the sails sweep x 0..{XC + K.ARM}, y {HY - K.ARM}..{HY + K.ARM}')
NOTE = (f'{FOOT}; {info["count"]} blocks; grain store y={F0}, milling floor y={F1}, sack floor (cap) y={F2}, '
        f'windshaft y={HY}, ridge y={K.RIDGE}; design y = in-game Y; sizes ESTIMATE except the plot rules')
LOW = HY - K.ARM                                  # the lowest sail tip


def guides(y):
    """Dashed outlines at height y: the plot edge and the usable area."""
    out = []
    for (a0, a1, b0, b1), rgb in (((0, K.SITE_X, 0, K.SITE_Z), PLOT_RGB),
                                  ((TX[0], TX[1] + 1, TZ[0], TZ[1] + 1), USABLE_RGB)):
        pts = [(a0, y, b0), (a1, y, b0), (a1, y, b1), (a0, y, b1)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


def views():
    ground = {'y': (G - 1, None)}
    x0, x1, z0, z1 = K.CAP
    fx, fz = K.FARM_DOOR
    dx, dz = K.FRONT_DOOR
    render(w, iso('front-right', yaw=30, pitch=20), f'{OUT}/windmill_iso_front.png', scale=SC_ISO,
           style=style, clip=ground, title='Windmill: a greymantle tower mill, from the front', note=NOTE,
           labels=[
               L('Four sails: spruce stocks, white cloth, fence lattice', (XC + 0.5, HY + K.ARM + 1, SZ + 0.5)),
               L('Hub on the windshaft', (XC + 0.5, HY + 0.5, SZ)),
               L(f'Cap: dark oak under a deepslate-tile roof, ridge y={K.RIDGE}', (x1 + 1, K.RIDGE - 3, 10)),
               L(f'Lowest sail tip y={LOW}: {LOW - G} above the ground', (XC - 0.5, LOW, SZ)),
               L(f'Band y={K.BAND} and the curb the cap turns on, y={K.CURB}', (XC + K.R_TOP + 1, K.BAND + 0.5, ZC + 2.5)),
               L(f'Milling storey: grey stone brick, y={F1 - 2}..{F2 - 3}', (XC + K.R_BODY + 1, F1 + 2, ZC + 1)),
               L('Sloped courses: the tower tapers', (XC + K.R_BASE + 1, K.COURSE_1 + 0.5, ZC - 1)),
               L(f'Cobblestone ground storey, {2 * K.R_BASE + 1} across', (XC + K.R_BASE + 1, F0 + 1, ZC + 2)),
               L('Farm door (east, the farm side)', (fx + 1, F0 + 1, fz + 0.5)),
               L('Front door to the lane', (dx + 0.5, F0 + 1, dz)),
               L(f'Gravel lane: the {K.BORDER}-block border', (1, G, 1)),
           ])
    render(w, iso('back-right', yaw=30, pitch=24), f'{OUT}/windmill_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Windmill: from the back (back-right)', note=NOTE,
           labels=[
               L('Sails beyond the cap', (XC + K.ARM + 0.5, HY + 0.5, SZ + 0.5)),
               L('Roof 1 over at the back; tail bearing of the windshaft', (XC + 0.5, HY + 0.5, z1 + 1)),
               L('Curb and polished-andesite band', (XC + K.R_TOP + 1, K.CURB, ZC + 0.5)),
               L('Milling-floor windows', (XC + 0.5, F1 + 2, ZC + K.R_BODY + 1)),
               L('Farm door: the grain comes in from the farm', (fx + 1, F0 + 1, fz + 0.5)),
               L('Grain-store window', (XC + 0.5, F0 + 1.5, ZC + K.R_BASE + 1)),
               L('Gravel lane', (15, G, 15)),
           ])
    render(w, ortho('front'), f'{OUT}/windmill_front.png', scale=SC_ELEV, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Windmill: front elevation, the sails across the plot', note=NOTE,
           labels=[
               L(f'Sail tip y={HY + K.ARM}', (XC + 0.5, HY + K.ARM + 1, SZ)),
               L(f'Stocks {K.ARM} long from the hub', (XC - K.ARM, HY + 0.5, SZ)),
               L(f'Cloth {K.CLOTH_W} wide on the trailing side, lattice in front', (XC + K.ARM + 1, HY - 1.5, SZ)),
               L(f'Hub y={HY} on the windshaft', (XC + 1, HY + 0.5, SZ)),
               L(f'Cap gable, ridge y={K.RIDGE}', (x0 + 2.5, K.CAP_WALL_TOP + 3.5, z0)),
               L(f'Lowest sail tip y={LOW}: clears the ground by {LOW - G}', (XC - 1, LOW, SZ)),
               L(f'Milling storey {2 * K.R_BODY + 1} wide', (XC + K.R_BODY + 1, F1 + 1, ZC)),
               L(f'Ground storey {2 * K.R_BASE + 1} wide, cobblestone', (XC + K.R_BASE + 1, F0 + 1.5, ZC)),
               L(f'Front door, floor y={F0}', (dx + 0.5, F0 + 1, dz)),
               L('Plot edge x 16 (and x 0): the sails stay inside', (K.SITE_X, G - 0.5, 0), 'right'),
           ])
    render(w, ortho('right'), f'{OUT}/windmill_side.png', scale=SC_ELEV, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Windmill: side elevation from the east, the sails in front of the tower', note=NOTE,
           labels=[
               L(f'Sail plane: lattice z {SZ}, cloth z {CZ}', (XC + K.ARM + 1, HY - 1.5, SZ)),
               L('Windshaft out of the cap\'s front gable', (x1 + 1, HY + 0.5, SZ + 1)),
               L('Deepslate-tile gable roof over the cap', (x1 + 1, K.RIDGE - 3, 10)),
               L('Cap window', (x1 + 1, F2 + 1.5, 9.5)),
               L('Curb, band and sloped course', (XC + K.R_BODY + 1, K.COURSE_2 + 0.5, ZC)),
               L('Farm door, a step down to the farm', (fx + 1, F0 + 1, fz + 0.5)),
               L('Sloped course: the first taper', (XC + K.R_BASE + 1, K.COURSE_1 + 0.5, ZC + 1)),
               L(f'The tower stands on z {TZ[0] + 1}..{TZ[1]}; lane beyond', (K.SITE_X, G, K.SITE_Z - 1)),
           ])


def plans():
    clip_xz = {'x': (-1, K.SITE_X), 'z': (-1, K.SITE_Z)}
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.HOIST
    fx, fz = K.FARM_DOOR
    dx, dz = K.FRONT_DOOR
    render(w, ortho('top'), f'{OUT}/windmill_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=guides(F0 + 2),
           title=f'Ground floor, the grain store (cut at y={F0 + 2})', note=NOTE,
           labels=[
               L('Front door from the lane', (dx + 0.5, F0, dz + 0.5), 'left'),
               L('Hay bales, 2 high', (3.5, F0 + 2, 6.5), 'left'),
               L('Chests', (4.5, F0 + 1, 5.5), 'left'),
               L('Ladder A (on its post) up to the milling floor', (ax + 0.5, F0 + 2, az + 0.95), 'left'),
               L('Grain barrels, 2 high', (5.5, F0 + 2, 12.5), 'left'),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5), 'right'),
               L('Barrels and chests round the walls', (11.5, F0 + 1, 6.5), 'right'),
               L('Farm door (east, the farm side)', (fx + 0.5, F0, fz + 0.5), 'right'),
               L('Cobblestone wall, an octagon 11 across', (XC + 3.5, F0 + 2, ZC + 4.5), 'right'),
               L('Plot edge (red), usable 12 x 12 (blue)', (K.SITE_X, F0 + 2, 14), 'right'),
           ])
    (s1x, s1z), (s2x, s2z) = K.STONES
    gx, gz = K.GRINDSTONE
    render(w, ortho('top'), f'{OUT}/windmill_plan_milling.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F1 - 1, F1 + 2)), ruler_vfmt=zfmt,
           title=f'Milling floor (cut at y={F1 + 3}): two pairs of millstones under their chutes', note=NOTE,
           labels=[
               L('Down sail, in front of the wall', (5.5, F1 + 2, CZ + 0.5), 'left'),
               L('Millstones under a hopper chute', (s1x + 0.5, F1 + 3, s1z + 0.5), 'left'),
               L('Meal barrel', (s1x - 0.5, F1 + 1, s1z + 0.5), 'left'),
               L('Ladder A arrives; the hoist well beside it', (ax + 1, F1 - 1, az + 0.5), 'left'),
               L('Upright shaft', (sx + 0.5, F1 + 3, sz + 0.9), 'right'),
               L('Millstones under a hopper chute', (s2x + 0.5, F1 + 3, s2z + 0.5), 'right'),
               L('Meal barrel', (s2x + 1.5, F1 + 1, s2z + 0.5), 'right'),
               L('Ladder B (on its post) up to the sack floor', (bx + 0.5, F1 + 2, bz + 0.95), 'right'),
               L('Grindstone for dressing the stones', (gx + 0.5, F1 + 1, gz + 0.5), 'right'),
               L('Stone-brick wall, 9 across', (XC + 4.5, F1 + 2, ZC + 1.5), 'right'),
           ])
    rim, _ = K.wheel_cells()
    render(w, ortho('top'), f'{OUT}/windmill_plan_sack.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'Sack floor in the cap (cut at y={F2 + 2}): grain bins, brake wheel, hoist', note=NOTE,
           labels=[
               L('Brake wheel on the windshaft', (XC - 1.5, F2 + 1, K.WHEEL_Z + 0.5), 'left'),
               L('Grain bin over the west chute', (s1x + 0.5, F2 + 1, s1z + 0.5), 'left'),
               L('Hoist chain: the sack hoist\'s well', (hx + 0.5, F2 + 2, hz + 0.5), 'left'),
               L(f'Cap walls {K.CAP[1] - K.CAP[0] + 1} x {K.CAP[3] - K.CAP[2] + 1}, dark oak',
                 (K.CAP[0] + 0.5, F2 + 2, 11.5), 'left'),
               L('Wallower on the upright shaft', (sx + 0.5, F2 + 2, sz + 1.5), 'left'),
               L('Grain bin over the east chute', (s2x + 0.5, F2 + 1, s2z + 0.5), 'right'),
               L('Ladder B arrives', (bx + 0.5, F2, bz + 0.5), 'right'),
               L('Sacks', (8.5, F2 + 1, 11.5), 'right'),
               L('Sails in front of the cap (cut at the plan)', (12.5, F2 + 1, CZ + 0.5), 'right'),
           ])


def cutaways():
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.HOIST
    (s1x, s1z), (s2x, s2z) = K.STONES
    fx, fz = K.FARM_DOOR
    render(w, iso('front-right', yaw=26, pitch=48), f'{OUT}/windmill_cutaway_ground.png', scale=SC_CUT,
           style=style, clip={'y': (G - 1, F0 + 1)},
           title=f'The grain store cut at y={F0 + 1}', note=NOTE,
           labels=[
               L('Hay bales', (3.5, F0 + 2, 9.5)),
               L('Grain barrels along the back', (7.5, F0 + 2, 12.5)),
               L('Ladder A on a dark-oak post', (ax + 0.5, F0 + 2, az + 0.5)),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5)),
               L('Chests and barrels', (10.5, F0 + 1, 11.5)),
               L('Farm door', (fx + 0.5, F0 + 2, fz + 0.5)),
               L('Front door', (K.FRONT_DOOR[0] + 0.5, F0 + 2, K.FRONT_DOOR[1] + 0.5)),
           ])
    render(w, iso('front-right', yaw=26, pitch=50), f'{OUT}/windmill_cutaway_milling.png', scale=SC_CUT,
           style=style, clip={'y': (F1 - 2, F1 + 2), 'z': (ZC - K.R_BODY + 1, None)},
           title=f'The milling floor cut at y={F1 + 2}, its front wall and the sails taken away', note=NOTE,
           labels=[
               L('Millstones: smooth-stone bed, slab runner', (s1x + 0.5, F1 + 1.5, s1z), 'left'),
               L('Meal barrel by each pair of stones', (K.MEAL[0][0] + 0.5, F1 + 1, K.MEAL[0][1] + 0.5), 'left'),
               L('Ladder A arrives; the hoist chain beside it', (ax + 0.5, F1 + 1, az + 0.95), 'left'),
               L('Grindstone for dressing the stones', (K.GRINDSTONE[0] + 0.5, F1 + 1, K.GRINDSTONE[1] + 0.5),
                 'left'),
               L('Hopper chute down from the grain bin', (s2x + 0.5, F1 + 3, s2z + 0.5), 'right'),
               L('Upright shaft (spur wheel above the cut)', (sx + 0.5, F1 + 3, sz + 0.5), 'right'),
               L('Ladder B up to the sack floor', (bx + 0.5, F1 + 2.5, bz + 0.9), 'right'),
           ])
    render(w, iso('back-right', yaw=30, pitch=40), f'{OUT}/windmill_cutaway_sack.png', scale=SC_CUT,
           style=style, clip={'y': (F2 - 2, HY + 1), 'x': (None, K.CAP[1] - 1), 'z': (K.CLOTH_Z + 1, K.CAP[3] - 1)},
           title=f'The sack floor in the cap from the back, cut at y={HY + 1}, its back and east walls taken away',
           note=NOTE,
           labels=[
               L('Windshaft out to the hub and sails', (XC + 0.5, HY + 1, K.CAP[2] + 1.5)),
               L('Brake wheel on the windshaft', (XC - 1.5, HY + 1, K.WHEEL_Z + 0.5)),
               L('Wallower on the upright shaft', (sx + 0.5, F2 + 1.9, sz + 2)),
               L('Grain bins over the chutes', (s2x + 0.5, F2 + 1, s2z + 0.5)),
               L('Hoist chain, down to the ground floor', (hx + 0.5, HY + 1, hz + 0.5)),
               L('Sacks, by the head of ladder B', (8.5, F2 + 1, 11.5)),
           ])


def section():
    sx = K.SECTION_X
    render(w, ortho('right'), f'{OUT}/windmill_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, sx), 'z': (-1, K.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at x={sx} through the shafts, the door and the hub (looking west)',
           note=(f'grain store y={F0}, milling floor y={F1}, sack floor y={F2}, windshaft y={HY}; '
                 f'floors 2 thick; {FOOT}'),
           labels=[
               L('Up sail: stock and cloth', (sx, HY + 5, SZ + 0.5)),
               L(f'Windshaft y={HY}, hub to the tail bearing', (sx, HY + 0.5, 9.5)),
               L('Brake wheel', (sx, HY + 2, K.WHEEL_Z + 0.5)),
               L(f'Roof ridge y={K.RIDGE}', (sx, K.RIDGE + 0.5, 11)),
               L('Sack floor: hoist head, sacks', (sx, F2 + 1, 10.5)),
               L('Upright shaft, wallower and spur wheel', (sx, F1 + 3.5, K.SHAFT[1] + 0.5)),
               L('Hoist chain through every floor', (sx, F1 + 1, K.HOIST[1] + 0.5)),
               L(f'Milling floor y={F1}, 4 clear rows', (sx, F1, 6.5)),
               L('Down sail: lowest tip', (sx, LOW, SZ + 0.5)),
               L(f'Grain store y={F0}: hay, barrels', (sx, F0 + 1, 9)),
               L('Front door and step', (sx, F0 + 1, K.FRONT_DOOR[1])),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('views', 'plans', 'cutaways', 'section')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... windmill.py plans` while editing
    for name in which:
        globals()[name]()


if __name__ == '__main__':
    main()
