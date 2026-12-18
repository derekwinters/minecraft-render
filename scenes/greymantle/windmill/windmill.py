"""Windmill: renders.

    python -m blockrender scenes/greymantle/windmill/windmill.py

    out/windmill_iso_front.png        from the front-right: the sails, the slender tower, the granary, the doors
    out/windmill_iso_rear.png         from the back-right: the cap, the tower's step in, the granary's farm side
    out/windmill_front.png            front elevation with rulers (in-game Y): the sails' sweep and clearance
    out/windmill_side.png             side elevation from the east: the granary's farm door, the sails clear in front
    out/windmill_plan_ground.png      ground level: the tower's hoist floor and the granary (hay, barrels, chests)
    out/windmill_plan_milling.png     milling floor: the millstones and chute, upright shaft, ladders
    out/windmill_plan_bin.png         bin floor: the grain bin, ladders B and C, the hoist chain
    out/windmill_plan_cap.png         cap floor: the windshaft, brake wheel, wallower, hoist head
    out/windmill_cutaway_ground.png   the tower's ground floor and the granary in 3D
    out/windmill_cutaway_granary.png  the granary from the front, its roof and front wall taken away
    out/windmill_cutaway_milling.png  the milling floor in 3D
    out/windmill_cutaway_cap.png      the bin floor and the cap with the windshaft in 3D (from the front-left)
    out/windmill_section.png          section at x 6 through the shafts, the stones, the hoist and the door
    out/windmill_section_granary.png  section at z 6 through the tower and the granary, looking south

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
SC_ISO, SC_ELEV, SC_PLAN, SC_CUT, SC_SEC = 64, 64, 100, 84, 64
SC_CUT_UP = 130          # ESTIMATE (view only): px per block on the upper floors' cutaways
SC_PLAN_UP = 150         # ESTIMATE (view only): px per block on the upper floors' plans (the tower alone)   # ESTIMATE (view only): px per block
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable area
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731

w, info = K.build()
G, F0, F1, F2, F3 = K.GROUND, K.F0, K.F1, K.F2, K.F3
XC, ZC, HY, SZ, CZ = K.XC, K.ZC, K.HUB_Y, K.SAIL_Z, K.CLOTH_Z
TX, TZ = K.USABLE_X, K.USABLE_Z
GX0, GX1, GZ0, GZ1 = K.GRANARY
W_LOW, W_HIGH = 2 * K.R_LOW + 1, 2 * K.R_HIGH + 1
FOOT = (f'one {K.PLOT} x {K.PLOT} plot: tower and granary on the usable 12 x 12 (x {TX[0]}..{TX[1]}, '
        f'z {TZ[0]}..{TZ[1]}); the sails sweep x {XC - K.ARM}..{XC + K.ARM}, y {HY - K.ARM}..{HY + K.ARM}')
NOTE = (f'{FOOT}; {info["count"]} blocks; tower {W_LOW} across tapering to {W_HIGH}, ridge y={K.RIDGE}; '
        f'floors y={F0} / {F1} / {F2} / {F3}, granary y={G}; windshaft y={HY}; design y = in-game Y; '
        'sizes ESTIMATE except the plot rules')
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
           style=style, clip=ground, title='Windmill: a slender greymantle tower mill and its granary, from the front',
           note=NOTE,
           labels=[
               L(f'Four sails, {K.ARM} long: spruce stocks, white cloth, fence lattice',
                 (XC + 0.5, HY + K.ARM + 1, SZ + 0.5)),
               L('Hub on the windshaft', (XC + 0.5, HY + 0.5, SZ)),
               L(f'Cap: dark oak under deepslate tiles, ridge y={K.RIDGE}', (x1 + 1, K.RIDGE - 2, 8)),
               L(f'Lowest sail tip y={LOW}: {LOW - G} above the ground', (XC - 1.5, LOW, CZ)),
               L(f'Bin storey {W_HIGH} across, band y={K.BAND}, curb y={K.CURB}',
                 (XC + K.R_HIGH + 1, F2 + 1, ZC + 0.5)),
               L(f'Sloped course y={K.COURSE}: the tower steps in', (XC + K.R_LOW + 1, K.COURSE + 0.5, ZC - 1)),
               L(f'Milling storey: grey stone brick, {W_LOW} across', (XC + K.R_LOW + 1, F1 + 2, ZC + 1.5)),
               L('Cobblestone ground storey', (XC + 1.5, F0 + 2, ZC - K.R_LOW)),
               L(f'Granary: one low storey, deepslate-tile roof y={K.GRANARY_RIDGE}',
                 (GX1 + 1, K.GRANARY_RIDGE - 1, 6.5)),
               L('Farm door (east, the farm side) onto the lane', (fx + 1, G + 1, fz + 0.5)),
               L('Front door to the lane', (dx + 0.5, F0 + 1, dz)),
               L(f'Gravel lane: the {K.BORDER}-block border', (1, G, 1)),
           ])
    render(w, iso('back-right', yaw=30, pitch=24), f'{OUT}/windmill_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Windmill: from the back (back-right)', note=NOTE,
           labels=[
               L('Sails beyond the cap', (XC + K.ARM + 0.5, HY + 0.5, SZ + 0.5)),
               L('Cap roof 1 over at the back', (XC + 0.5, K.RIDGE + 0.5, z1 + 1.5)),
               L(f'Dark-oak cap {x1 - x0 + 1} x {z1 - z0 + 1} on the curb', (XC + 1.5, F3 + 0.5, z1 + 1)),
               L(f'Bin storey {W_HIGH} across', (XC + 0.5, F2 + 2.5, ZC + K.R_HIGH + 1)),
               L('Sloped course: 7 across steps in to 5', (XC + 0.5, K.COURSE + 0.5, ZC + K.R_LOW + 1)),
               L('Milling-floor window', (XC + 0.5, F1 + 2, ZC + K.R_LOW + 1)),
               L('Granary: back gable window', (11.5, G + 1.5, GZ1 + 1)),
               L('Farm door', (fx + 1, G + 1, fz + 0.5)),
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
               L(f'Lowest sail tip y={LOW}: clears the ground by {LOW - G}', (XC - 1, LOW, SZ)),
               L(f'Bin storey {W_HIGH} wide', (XC + K.R_HIGH + 1, F2 + 1.5, ZC), 'right'),
               L(f'Milling storey {W_LOW} wide', (XC + K.R_LOW + 1, F1 + 1.5, ZC), 'right'),
               L(f'Ground storey {W_LOW} wide, cobblestone', (XC - K.R_LOW, F0 + 2.5, ZC), 'left'),
               L(f'Front door, floor y={F0}', (dx + 0.5, F0 + 1, dz)),
               L(f'Granary gable, ridge y={K.GRANARY_RIDGE}', (GX1 - 1.5, K.GRANARY_RIDGE - 1, GZ0 - 1)),
               L('Plot edge x 16 (and x 0): the sails stay inside', (K.SITE_X, G - 0.5, 0), 'right'),
           ])
    render(w, ortho('right'), f'{OUT}/windmill_side.png', scale=SC_ELEV, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Windmill: side elevation from the east (the farm side)', note=NOTE,
           labels=[
               L(f'Sail plane: lattice z {SZ}, cloth z {CZ}', (XC + K.ARM + 1, HY - 1.5, SZ)),
               L('Windshaft out of the cap\'s front gable', (x1 + 1, HY + 0.5, SZ + 1)),
               L('Deepslate-tile gable roof over the cap', (x1 + 1, K.RIDGE - 2, 9.5)),
               L('Cap window', (x1 + 1, F3 + 1.5, 7.5)),
               L('Band and curb', (XC + K.R_HIGH + 1, K.BAND + 1, ZC + 1)),
               L(f'Tower {W_HIGH} across above the sloped course', (XC + K.R_HIGH + 1, F2 + 2, ZC + 1.5)),
               L(f'Tower {W_LOW} across below', (XC + K.R_LOW + 1, F1 + 2, ZC + 1.5), 'right'),
               L('Granary roof, ridge along z', (GX1 + 1, K.GRANARY_RIDGE - 2, 10.5)),
               L('Farm door, at lane level', (fx + 1, G + 1, fz + 0.5)),
               L(f'Granary z {GZ0}..{GZ1}; lane beyond', (K.SITE_X, G, K.SITE_Z - 1)),
           ])


def plans():
    clip_xz = {'x': (-1, K.SITE_X), 'z': (-1, K.SITE_Z)}
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (cx, cz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.LADDER_C, K.HOIST
    fx, fz = K.FARM_DOOR
    dx, dz = K.FRONT_DOOR
    tx, tz = K.TOWER_DOOR
    ex, ez = K.GRANARY_STEP
    (s1x, s1z), = K.STONES
    (mx, mz), = K.MEAL
    render(w, ortho('top'), f'{OUT}/windmill_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=guides(F0 + 2),
           title=f'Ground level (cut at y={F0 + 2}): the tower\'s hoist floor and the granary', note=NOTE,
           labels=[
               L('Front door from the lane', (dx + 0.5, F0, dz + 0.5), 'left'),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5), 'left'),
               L('Meal barrels waiting for the cart', (4.5, F0 + 1, 6.5), 'left'),
               L(f'Cobblestone tower wall, {W_LOW} across', (XC - 1.5, F0 + 1.9, ZC + 2.5), 'left'),
               L('Ladder A up to the milling floor', (ax + 0.5, F0 + 2, az + 0.95), 'left'),
               L('Chest', (K.TOWER_CHEST[0] + 0.5, F0 + 1, K.TOWER_CHEST[1] + 0.5), 'left'),
               L('Chests', (12.5, G + 1, 5.5), 'right'),
               L('Door into the granary, a step down', (tx + 0.5, F0, tz + 0.8), 'right'),
               L('Granary step up to the tower', (ex + 0.5, G + 1, ez + 0.2), 'right'),
               L('Farm door onto the lane (east, the farm side)', (fx + 0.5, G, fz + 0.5), 'right'),
               L('Grain barrels, 2 high', (12.5, G + 2, 9.5), 'right'),
               L('Hay bales, 2 high', (11.5, G + 2, 11.5), 'right'),
               L('Plot edge (red), usable 12 x 12 (blue)', (K.SITE_X, F0 + 2, 14), 'right'),
           ])
    gx, gz = K.GRINDSTONE
    render(w, ortho('top'), f'{OUT}/windmill_plan_milling.png', scale=SC_PLAN_UP, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F1 - 1, F1 + 2)), ruler_vfmt=zfmt,
           title=f'Milling floor (cut at y={F1 + 3}): one pair of millstones under the chute', note=NOTE,
           labels=[
               L('Grindstone for dressing the stones', (gx + 0.5, F1 + 1, gz + 0.2), 'left'),
               L('Hoist chain through the floor', (hx + 0.5, F1 + 2, hz + 0.9), 'left'),
               L(f'Stone-brick wall, {W_LOW} across', (XC - 1.5, F1 + 2, ZC + 2.2), 'left'),
               L('Ladder A arrives', (ax + 0.5, F1 - 1, az + 0.8), 'left'),
               L('Meal barrel', (mx + 0.5, F1 + 1, mz + 0.5), 'right'),
               L('Millstones under the hopper chute', (s1x + 0.5, F1 + 3, s1z + 0.5), 'right'),
               L('Upright shaft', (sx + 0.5, F1 + 3, sz + 0.5), 'right'),
               L('Ladder B (on its post) up to the bin floor', (bx + 0.5, F1 + 2, bz + 0.95), 'right'),
               L('Granary ridge below', (11.5, K.GRANARY_RIDGE, 9.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/windmill_plan_bin.png', scale=SC_PLAN_UP, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F2 - 2, F2 + 2)), ruler_vfmt=zfmt,
           title=f'Bin floor (cut at y={F2 + 3}): the grain bin over the chute', note=NOTE,
           labels=[
               L('Hoist chain: grain comes up from the granary', (hx + 0.5, F2 + 2, hz + 0.5), 'left'),
               L('Ladder C up to the cap', (cx + 0.05, F2 + 2, cz + 0.5), 'left'),
               L(f'Stone-brick wall, {W_HIGH} across', (XC - 0.5, F2 + 2, ZC + 2.5), 'left'),
               L('Sloped course round the step in', (XC - 2.5, K.COURSE + 1, ZC - 0.5), 'left'),
               L('Grain bin (barrel) over the chute', (s1x + 0.5, F2 + 1, s1z + 0.5), 'right'),
               L('Upright shaft', (sx + 0.5, F2 + 2, sz + 0.5), 'right'),
               L('Ladder B arrives', (bx + 0.5, F2, bz + 0.5), 'right'),
               L('Down sail in front of the tower', (4.5, F2 + 2, CZ + 0.5), 'right'),
           ])
    x0, x1, z0, z1 = K.CAP
    render(w, ortho('top'), f'{OUT}/windmill_plan_cap.png', scale=SC_PLAN_UP, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F3 - 1, HY)), ruler_vfmt=zfmt,
           title=f'Cap floor (cut at y={HY + 1}): the windshaft, brake wheel and hoist head', note=NOTE,
           labels=[
               L('Sails in front of the cap (cut at the plan)', (4.5, HY - 2, CZ + 0.5), 'left'),
               L('Hoist chain: the hoist head', (hx + 0.5, HY + 1, hz + 0.5), 'left'),
               L('Ladder C arrives', (cx + 0.5, F3, cz + 0.5), 'left'),
               L(f'Cap walls {x1 - x0 + 1} x {z1 - z0 + 1}, dark oak', (x0 + 0.5, F3 + 2, 8.5), 'left'),
               L(f'Windshaft y={HY}, hub to the back wall', (XC + 0.5, HY + 1, 5.5), 'right'),
               L('Wallower on the upright shaft', (sx + 1.5, HY, sz + 0.5), 'right'),
               L('Brake wheel on the windshaft', (XC + 1.5, HY + 1, K.WHEEL_Z + 0.5), 'right'),
           ])


def cutaways():
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (cx, cz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.LADDER_C, K.HOIST
    (s1x, s1z), = K.STONES
    fx, fz = K.FARM_DOOR
    tx, tz = K.TOWER_DOOR
    ex, ez = K.GRANARY_STEP
    render(w, iso('front-right', yaw=26, pitch=48), f'{OUT}/windmill_cutaway_ground.png', scale=SC_CUT,
           style=style, clip={'y': (G - 1, F0)},
           title=f'Ground level cut at y={F0}: the tower\'s hoist floor and the granary', note=NOTE,
           labels=[
               L('Meal barrels', (4.5, F0 + 1, 6.5)),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5)),
               L('Ladder A against the tower wall', (ax + 0.5, F0 + 0.6, az + 0.9)),
               L('Front door', (K.FRONT_DOOR[0] + 0.5, F0 + 0.5, K.FRONT_DOOR[1])),
               L('Door into the granary and the step', (tx + 0.5, F0 + 1, tz + 0.5)),
               L('Hay bales', (11.5, G + 2, 11.5)),
               L('Grain barrels', (12.5, G + 2, 9.5)),
               L('Chests', (12.5, G + 1, 6.5)),
               L('Farm door', (fx + 1, G + 1, fz + 0.5)),
           ])
    render(w, iso('front-right', yaw=34, pitch=52), f'{OUT}/windmill_cutaway_granary.png', scale=SC_CUT,
           style=style, clip={'y': (G - 1, G + 2), 'x': (GX0 - 4, None), 'z': (GZ0 + 1, None)},
           title=(f'The granary from the front, its roof and front wall taken away (cut at y={G + 2}): '
                  'the store at lane level'),
           note=NOTE,
           labels=[
               L('Tower door, a step up', (tx + 0.5, F0 + 1.5, tz + 0.5), 'left'),
               L('Step up to the tower door', (ex + 0.5, G + 0.5, ez + 0.5), 'left'),
               L('Barrel by the step', (10.5, G + 1, 7.5), 'left'),
               L('Grain barrels, 2 high', (10.5, G + 2, 9.5), 'left'),
               L('Hay bales, 2 high', (10.5, G + 2, 11.5), 'left'),
               L('Hoist sack in the tower', (hx + 0.5, F0 + 1, hz + 0.5), 'left'),
               L('Chests', (12.5, G + 1, 5.5), 'right'),
               L('Spruce floor at lane level', (11.5, G, 8.5), 'right'),
               L('Farm door onto the lane (east)', (fx + 1, G + 1, fz + 0.5), 'right'),
               L('Grain barrels', (12.5, G + 2, 10.5), 'right'),
           ])
    render(w, iso('front-right', yaw=26, pitch=50), f'{OUT}/windmill_cutaway_milling.png', scale=SC_CUT_UP,
           style=style, clip={'y': (F1 - 2, F1 + 2), 'z': (ZC - K.R_LOW + 1, None), 'x': (XC - 4, XC + 3)},
           title=f'The milling floor cut at y={F1 + 2}, its front wall and the sails taken away', note=NOTE,
           labels=[
               L('Millstones: smooth-stone bed, slab runner', (s1x + 0.5, F1 + 1.5, s1z), 'left'),
               L('Meal barrel', (K.MEAL[0][0] + 0.5, F1 + 1, K.MEAL[0][1] + 0.5), 'left'),
               L('Grindstone for dressing the stones', (K.GRINDSTONE[0] + 0.6, F1 + 0.8, K.GRINDSTONE[1] + 0.5),
                 'left'),
               L('Hoist chain', (hx + 0.5, F1 + 2.5, hz + 0.5), 'left'),
               L('Ladder A arrives', (ax + 0.3, F1 + 0.6, az + 0.9), 'right'),
               L('Hopper chute down from the grain bin', (s1x + 0.5, F1 + 3, s1z + 0.5), 'right'),
               L('Upright shaft (spur wheel above the cut)', (sx + 0.5, F1 + 3, sz + 0.5), 'right'),
               L('Ladder B up to the bin floor', (bx + 0.5, F1 + 2.5, bz + 0.9), 'right'),
           ])
    render(w, iso('front-left', yaw=30, pitch=30), f'{OUT}/windmill_cutaway_cap.png', scale=SC_CUT_UP,
           style=style, clip={'y': (F2 - 2, HY + 1), 'x': (XC - K.R_HIGH + 1, None), 'z': (ZC - K.R_HIGH + 1, None)},
           title=(f'The bin floor and the cap from the front-left, cut at y={HY + 1}, x={XC - K.R_HIGH + 1} and '
                  f'z={ZC - K.R_HIGH + 1}: the grain bin, the windshaft and the hoist'),
           note=NOTE,
           labels=[
               L('Hoist chain to the head under the roof', (hx + 0.5, HY + 1, hz + 0.5), 'left'),
               L('Brake wheel on the windshaft', (XC - 0.5, HY + 1, K.WHEEL_Z), 'left'),
               L('Ladder C up to the cap', (cx + 0.1, F2 + 3, cz + 0.5), 'left'),
               L('Grain bin over the chute', (s1x + 0.5, F2 + 1, s1z), 'left'),
               L(f'Windshaft y={HY} out to the hub and sails', (XC + 0.5, HY + 1, ZC - 1)),
               L('Wallower on the upright shaft', (sx + 0.5, HY - 0.5, sz - 0.5)),
               L('Upright shaft', (sx + 0.5, F2 + 2.5, sz)),
               L(f'Cap floor y={F3}', (XC + 1.5, F3, ZC - 0.5)),
               L(f'Bin floor y={F2}', (XC + 1.5, F2, ZC - 0.5)),
           ])


def section():
    sx = K.SECTION_X
    render(w, ortho('right'), f'{OUT}/windmill_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, sx), 'z': (-1, K.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at x={sx} through the shafts, the stones and the front door (looking west)',
           note=(f'ground floor y={F0}, milling floor y={F1}, bin floor y={F2}, cap floor y={F3}, '
                 f'windshaft y={HY}; floors 2 thick; {FOOT}'),
           labels=[
               L('Up sail: stock and cloth', (sx, HY + 4, SZ + 0.5)),
               L(f'Windshaft y={HY}, hub to the tail bearing', (sx, HY + 0.5, 6.5)),
               L('Brake wheel', (sx, HY + 1.5, K.WHEEL_Z + 0.5)),
               L(f'Roof ridge y={K.RIDGE}', (sx, K.RIDGE + 0.5, 9)),
               L(f'Cap floor y={F3}', (sx, F3, ZC + 1.5)),
               L('Grain bin over the chute', (sx, F2 + 1, K.STONES[0][1] + 0.5)),
               L('Upright shaft', (sx, F1 + 2.5, ZC + 0.5), 'right'),
               L('Hopper chute', (sx, F1 + 2.5, K.STONES[0][1] + 0.5)),
               L('Millstones and meal barrel', (sx, F1 + 1, K.STONES[0][1])),
               L('Ladder C, bin floor to cap', (sx, F2 + 3, K.LADDER_C[1] + 0.5)),
               L('Hoist chain through every floor', (sx, F0 + 2.5, K.HOIST[1] + 0.5)),
               L('Down sail: lowest tip', (sx, LOW, SZ + 0.5)),
               L(f'Ground floor y={F0}', (sx, F0, ZC + 0.5)),
               L('Front door and step', (sx, F0 + 1, K.FRONT_DOOR[1])),
           ])
    sz = K.ZC
    render(w, ortho('front'), f'{OUT}/windmill_section_granary.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (sz, None), 'y': (G - 2, None), 'x': (-1, K.SITE_X)},
           title=f'Section at z={sz} through the tower and the granary door (looking south)',
           note=(f'the granary at lane level (y={G}), the tower a step up (y={F0}); granary ridge '
                 f'y={K.GRANARY_RIDGE}, tower ridge y={K.RIDGE}; {FOOT}'),
           labels=[
               L(f'Cap: windshaft y={HY}, brake wheel behind', (XC + 0.5, HY + 0.5, sz), 'left'),
               L('Wallower', (XC - 0.5, HY - 0.15, sz), 'left'),
               L(f'Bin floor y={F2}', (XC - 1.5, F2, sz), 'left'),
               L('Upright shaft and spur wheel', (XC + 0.5, F1 + 3.5, sz), 'left'),
               L(f'Milling floor y={F1}', (XC - 1.5, F1, sz), 'left'),
               L(f'Tower ground floor y={F0}', (XC - 1.5, F0, sz), 'left'),
               L(f'Sloped course y={K.COURSE}: {W_LOW} across steps in to {W_HIGH}',
                 (XC + K.R_LOW + 1, K.COURSE + 0.5, sz), 'right'),
               L(f'Granary roof, ridge y={K.GRANARY_RIDGE}', (11.5, K.GRANARY_RIDGE, sz), 'right'),
               L('Door into the tower, a step up', (K.TOWER_DOOR[0] + 0.5, F0 + 1, sz), 'right'),
               L(f'Granary floor at lane level, y={G}', (12.5, G, sz), 'right'),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('views', 'plans', 'cutaways', 'section')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... windmill.py plans` while editing
    for name in which:
        globals()[name]()


if __name__ == '__main__':
    main()
