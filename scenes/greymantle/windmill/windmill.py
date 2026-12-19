"""Windmill: renders.

    python -m blockrender scenes/greymantle/windmill/windmill.py

    out/windmill_iso_front.png        from the front-right: the sails, the slender tower on its low base, the doors
    out/windmill_iso_rear.png         from the back-right: the cap, the tower's step in, the base roof, open grass
    out/windmill_front.png            front elevation with rulers (in-game Y): the sails' sweep and clearance
    out/windmill_side.png             side elevation from the east: the farm door, the sails clear in front
    out/windmill_plan_site.png        top view of the whole plot: the mill in the middle, open grass all round
    out/windmill_plan_ground.png      the base storey: hay, grain barrels, chests, the hoist foot, both doors
    out/windmill_plan_milling.png     milling floor: the millstones and chute, upright shaft, ladders
    out/windmill_plan_bin.png         bin floor: the grain bin, ladders B and C, the hoist chain
    out/windmill_plan_cap.png         cap floor: the windshaft, brake wheel, wallower, hoist head
    out/windmill_cutaway_ground.png   the base storey in 3D (the store), its roof taken away
    out/windmill_cutaway_milling.png  the milling floor in 3D
    out/windmill_cutaway_cap.png      the bin floor and the cap with the windshaft in 3D (from the front-left)
    out/windmill_section.png          section at x 7 through the shafts, the stones, the hoist and the door
    out/windmill_section_farm.png     section at z 7 through the base, the tower and the farm door, looking south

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
W_BASE, W_LOW, W_HIGH = 2 * K.R_BASE + 1, 2 * K.R_LOW + 1, 2 * K.R_HIGH + 1
BX0, BX1, BZ0, BZ1 = XC - K.R_BASE, XC + K.R_BASE, ZC - K.R_BASE, ZC + K.R_BASE
OPEN = sum(1 for x in range(TX[0], TX[1] + 1) for z in range(TZ[0], TZ[1] + 1)
           if not any(w.get(x, y, z) for y in range(G, HY - K.ARM)))   # usable cells with nothing built over them
FOOT = (f'one {K.PLOT} x {K.PLOT} plot: the mill in the middle of the usable 12 x 12 (x {TX[0]}..{TX[1]}, '
        f'z {TZ[0]}..{TZ[1]}), {OPEN} of its 144 cells open grass; the sails sweep x {XC - K.ARM}..{XC + K.ARM}, '
        f'y {HY - K.ARM}..{HY + K.ARM}')
NOTE = (f'{FOOT}; {info["count"]} blocks; base {W_BASE} across (one storey), tower {W_LOW} across tapering to '
        f'{W_HIGH}, ridge y={K.RIDGE}; floors y={F0} / {F1} / {F2} / {F3}; windshaft y={HY}; design y = in-game Y; '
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
           style=style, clip=ground,
           title='Windmill: a slender greymantle tower mill on its low storage base, from the front',
           note=NOTE,
           labels=[
               L(f'Four sails, {K.ARM} long: spruce stocks, white cloth, fence lattice',
                 (XC + 0.5, HY + K.ARM + 1, SZ + 0.5)),
               L('Hub on the windshaft', (XC + 0.5, HY + 0.5, SZ)),
               L(f'Cap: dark oak under deepslate tiles, ridge y={K.RIDGE}', (x1 + 1, K.RIDGE - 2, ZC + 2)),
               L(f'Lowest sail tip y={LOW}: {LOW - G} above the ground', (XC - 1.5, LOW, CZ)),
               L(f'Bin storey {W_HIGH} across, band y={K.BAND}, curb y={K.CURB}',
                 (XC + K.R_HIGH + 1, F2 + 1, ZC + 0.5)),
               L(f'Sloped course y={K.COURSE}: the tower steps in', (XC + K.R_LOW + 1, K.COURSE + 0.5, ZC - 1)),
               L(f'Milling storey: grey stone brick, {W_LOW} across', (XC + K.R_LOW + 1, F1 + 2, ZC + 1.5)),
               L(f'Base roof: deepslate tiles, y={K.SKIRT_LOW}..{K.SKIRT_HIGH}',
                 (XC + K.R_BASE - 0.5, K.SKIRT_LOW + 1, ZC + 2.5)),
               L(f'Cobblestone base {W_BASE} across, one storey: the store', (BX1 + 1, G + 2, ZC + 2.5)),
               L('Farm door (east, the farm side) and step', (fx + 1, F0 + 1, fz + 0.5)),
               L('Front door and step to the lane', (dx + 0.5, F0 + 1, dz)),
               L(f'Open grass round the mill ({OPEN} of 144 cells)', (TX[1] + 0.5, G, TZ[1] - 1)),
               L(f'Gravel lane: the {K.BORDER}-block border', (1, G, 1)),
           ])
    render(w, iso('back-right', yaw=30, pitch=24), f'{OUT}/windmill_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Windmill: from the back (back-right)', note=NOTE,
           labels=[
               L('Sails beyond the cap', (XC + K.ARM + 0.5, HY + 0.5, SZ + 0.5)),
               L('Cap roof 1 over at the back', (XC + 0.5, K.RIDGE + 0.5, z1 + 1.5)),
               L(f'Dark-oak cap {x1 - x0 + 1} x {z1 - z0 + 1} on the curb', (XC + 1.5, F3 + 0.5, z1 + 1)),
               L(f'Bin storey {W_HIGH} across', (XC + 0.5, F2 + 2.5, ZC + K.R_HIGH + 1)),
               L(f'Sloped course: {W_LOW} across steps in to {W_HIGH}', (XC + 0.5, K.COURSE + 0.5, ZC + K.R_LOW + 0.75)),
               L('Milling-floor window', (XC + 0.5, F1 + 2, ZC + K.R_LOW + 1)),
               L('The tower rises out of the base roof', (XC - 1.5, K.SKIRT_HIGH + 0.5, ZC + K.R_LOW)),
               L('Base: back window', (XC + 0.5, F0 + 2, BZ1 + 1)),
               L('Farm door', (fx + 1, F0 + 1, fz + 0.5)),
               L('Open grass behind the mill', (XC + 0.5, G, TZ[1] + 0.5)),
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
               L(f'Base roof y={K.SKIRT_LOW}..{K.SKIRT_HIGH}', (BX1 + 1, K.SKIRT_LOW + 0.5, ZC), 'right'),
               L(f'Base {W_BASE} wide, one storey, cobblestone', (BX0, F0 + 1.5, ZC), 'left'),
               L(f'Front door, floor y={F0}', (dx + 0.5, F0 + 1, dz)),
               L('Plot edge x 16 (and x 0): the sails stay inside', (K.SITE_X, G - 0.5, 0), 'right'),
           ])
    render(w, ortho('right'), f'{OUT}/windmill_side.png', scale=SC_ELEV, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Windmill: side elevation from the east (the farm side)', note=NOTE,
           labels=[
               L(f'Sail plane: lattice z {SZ}, cloth z {CZ}', (XC + K.ARM + 1, HY - 1.5, SZ)),
               L('Windshaft out of the cap\'s front gable', (x1 + 1, HY + 0.5, SZ + 1)),
               L('Deepslate-tile gable roof over the cap', (x1 + 1, K.RIDGE - 2, z1 + 0.5)),
               L('Cap window', (x1 + 1, F3 + 1.5, ZC + 1.5)),
               L('Band and curb', (XC + K.R_HIGH + 1, K.BAND + 1, ZC + 1)),
               L(f'Tower {W_HIGH} across above the sloped course', (XC + K.R_HIGH + 1, F2 + 2, ZC + 1.5)),
               L(f'Tower {W_LOW} across below', (XC + K.R_LOW + 1, F1 + 2, ZC + 1.5), 'right'),
               L(f'Base roof, y={K.SKIRT_LOW}..{K.SKIRT_HIGH}', (BX1 + 1, K.SKIRT_LOW + 0.5, ZC + 2.5)),
               L(f'Farm door and step, floor y={F0}', (fx + 2, F0 + 1, fz + 0.5)),
               L(f'Base z {BZ0}..{BZ1}; open grass, then the lane', (K.SITE_X, G, K.SITE_Z - 2)),
           ])


def plans():
    clip_xz = {'x': (-1, K.SITE_X), 'z': (-1, K.SITE_Z)}
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (cx, cz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.LADDER_C, K.HOIST
    fx, fz = K.FARM_DOOR
    dx, dz = K.FRONT_DOOR
    (s1x, s1z), = K.STONES
    (mx, mz), = K.MEAL
    render(w, ortho('top'), f'{OUT}/windmill_plan_site.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(G - 1, K.TOWER_FOOT)), ruler_vfmt=zfmt, guides=guides(G + 1),
           title=(f'Site plan (cut at y={K.TOWER_FOOT + 1}, under the sails): the mill in the middle, '
                  f'{OPEN} of the 144 usable cells open grass'),
           note=NOTE,
           labels=[
               L('Open grass, back', (XC - 2.5, G, TZ[1] + 0.5), 'left'),
               L('Open grass, west', (TX[0] + 0.5, G, ZC + 2.5), 'left'),
               L(f'Base roof ring, {W_BASE} across, deepslate tiles', (BX0 + 0.5, K.SKIRT_LOW + 1, ZC - 0.5), 'left'),
               L(f'Front door step (z {dz - 1}) to the lane', (dx + 0.5, G + 1, dz - 0.5), 'left'),
               L(f'Tower wall, {W_LOW} across, rising out of the base roof', (XC + 3.5, K.TOWER_FOOT + 1, ZC - 0.5),
                 'right'),
               L('Open grass, east (the farm side)', (TX[1] + 0.5, G, ZC + 3.5), 'right'),
               L(f'Farm door step (x {fx + 1})', (fx + 1.5, G + 1, fz + 0.5), 'right'),
               L(f'Sails overhead: x {XC - K.ARM}..{XC + K.ARM}, y {LOW}+ (not drawn)', (XC + 4.5, G, TZ[0] + 0.5),
                 'right'),
               L('Plot edge (red), usable 12 x 12 (blue)', (K.SITE_X, G + 1, 14), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/windmill_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=guides(F0 + 2),
           title=f'The base storey (cut at y={F0 + 2}): the mill\'s store and hoist floor', note=NOTE,
           labels=[
               L('Front door and step from the lane', (dx + 0.5, F0, dz + 0.5), 'left'),
               L('Store barrels', (5.5, F0 + 1, 4.5), 'left'),
               L('Grain barrels, 2 high', (4.5, F0 + 2, 5.5), 'left'),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5), 'left'),
               L('West window', (BX0 + 0.5, F0 + 2, ZC + 0.5), 'left'),
               L('Hay bales, 2 high', (4.5, F0 + 2, 8.5), 'left'),
               L(f'Cobblestone base wall, {W_BASE} across', (XC - 1.5, F0 + 1.9, BZ1 + 0.5), 'left'),
               L('Chests', (9.5, F0 + 1, 4.5), 'right'),
               L('Chests', (10.5, F0 + 1, 5.5), 'right'),
               L('Farm door and step onto the grass (east)', (fx + 0.5, F0, fz + 0.5), 'right'),
               L('Meal sacks for the cart', (10.5, F0 + 1, 8.5), 'right'),
               L('Ladder A (on its post) up into the tower', (ax + 0.5, F0 + 2, az + 0.95), 'right'),
               L('Grain barrels, 2 high', (9.5, F0 + 2, 10.5), 'right'),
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
           ])
    render(w, ortho('top'), f'{OUT}/windmill_plan_bin.png', scale=SC_PLAN_UP, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F2 - 2, F2 + 2)), ruler_vfmt=zfmt,
           title=f'Bin floor (cut at y={F2 + 3}): the grain bin over the chute', note=NOTE,
           labels=[
               L('Hoist chain: grain comes up from the base', (hx + 0.5, F2 + 2, hz + 0.5), 'left'),
               L('Ladder C up to the cap', (cx + 0.05, F2 + 2, cz + 0.5), 'left'),
               L(f'Stone-brick wall, {W_HIGH} across', (XC - 0.5, F2 + 2, ZC + 2.5), 'left'),
               L('Sloped course round the step in', (XC - 2.5, K.COURSE + 1, ZC + 0.5), 'left'),
               L('Grain bin (barrel) over the chute', (s1x + 0.5, F2 + 1, s1z + 0.5), 'right'),
               L('Upright shaft', (sx + 0.5, F2 + 2, sz + 0.5), 'right'),
               L('Ladder B arrives', (bx + 0.5, F2, bz + 0.5), 'right'),
               L('Down sail in front of the tower', (XC - 1.5, F2 + 2, CZ + 0.5), 'right'),
           ])
    x0, x1, z0, z1 = K.CAP
    render(w, ortho('top'), f'{OUT}/windmill_plan_cap.png', scale=SC_PLAN_UP, ruler=True, grid=True,
           style=style, clip=dict(clip_xz, y=(F3 - 1, HY)), ruler_vfmt=zfmt,
           title=f'Cap floor (cut at y={HY + 1}): the windshaft, brake wheel and hoist head', note=NOTE,
           labels=[
               L('Sails in front of the cap (cut at the plan)', (XC - 1.5, HY - 2, CZ + 0.5), 'left'),
               L('Hoist chain: the hoist head', (hx + 0.5, HY + 1, hz + 0.5), 'left'),
               L('Ladder C arrives', (cx + 0.5, F3, cz + 0.5), 'left'),
               L(f'Cap walls {x1 - x0 + 1} x {z1 - z0 + 1}, dark oak', (x0 + 0.5, F3 + 2, ZC + 2.5), 'left'),
               L(f'Windshaft y={HY}, hub to the back wall', (XC + 0.5, HY + 1, ZC - 0.5), 'right'),
               L('Wallower on the upright shaft', (sx + 1.5, HY, sz + 0.5), 'right'),
               L('Brake wheel on the windshaft', (XC + 1.5, HY + 1, K.WHEEL_Z + 0.5), 'right'),
           ])


def cutaways():
    sx, sz = K.SHAFT
    (ax, az), (bx, bz), (cx, cz), (hx, hz) = K.LADDER_A, K.LADDER_B, K.LADDER_C, K.HOIST
    (s1x, s1z), = K.STONES
    fx, fz = K.FARM_DOOR
    dx, dz = K.FRONT_DOOR
    render(w, iso('front-right', yaw=24, pitch=58), f'{OUT}/windmill_cutaway_ground.png', scale=SC_CUT,
           style=style, clip={'y': (G - 1, F0 + 1), 'z': (BZ0 + 1, None)},
           title=(f'The base storey cut at y={F0 + 1}, its roof, the tower and the front wall (z={BZ0}) taken '
                  'away: the mill\'s store'),
           note=NOTE,
           labels=[
               L('Hay bales, 2 high', (4.5, F0 + 2, 9.5), 'left'),
               L('Grain barrels, 2 high', (4.5, F0 + 2, 5.5), 'left'),
               L('Sack on the hoist chain', (hx + 0.5, F0 + 1, hz + 0.5), 'left'),
               L('Store barrels by the front door', (5.5, F0 + 1, 4.5), 'left'),
               L('Ladder A on its post', (ax + 0.5, F0 + 1.6, az + 0.9), 'left'),
               L('Grain barrels, 2 high', (9.5, F0 + 2, 10.5), 'right'),
               L('Meal sacks for the cart', (10.5, F0 + 1, 9.5), 'right'),
               L('Farm door and step (east)', (fx + 1, F0 + 1, fz + 0.5), 'right'),
               L('Chests', (10.5, F0 + 1, 6.5), 'right'),
               L('Chests', (8.5, F0 + 1, 4.5), 'left'),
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
               L('Ladder A arrives', (ax + 0.3, F1 + 0.6, az + 0.9), 'left'),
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
           note=(f'base floor y={F0}, milling floor y={F1}, bin floor y={F2}, cap floor y={F3}, '
                 f'windshaft y={HY}; floors 2 thick; {FOOT}'),
           labels=[
               L('Up sail: stock and cloth', (sx, HY + 4, SZ + 0.5)),
               L(f'Windshaft y={HY}, hub to the tail bearing', (sx, HY + 0.5, ZC + 0.5)),
               L('Brake wheel', (sx, HY + 1.5, K.WHEEL_Z + 0.5)),
               L(f'Roof ridge y={K.RIDGE}', (sx, K.RIDGE + 0.5, ZC + 3)),
               L(f'Cap floor y={F3}', (sx, F3, ZC + 1.5)),
               L('Grain bin over the chute', (sx, F2 + 1, K.STONES[0][1] + 0.5)),
               L('Upright shaft', (sx, F1 + 2.5, ZC + 0.5), 'right'),
               L('Hopper chute', (sx, F1 + 2.5, K.STONES[0][1] + 0.5)),
               L('Millstones and meal barrel', (sx, F1 + 1, K.STONES[0][1])),
               L('Ladder C, bin floor to cap', (sx, F2 + 3, K.LADDER_C[1] + 0.5)),
               L(f'Ladder A on its post (z {K.LADDER_A[1] + 1}), base to milling floor', (sx, F0 + 2, K.LADDER_A[1] + 1.5),
                 'right'),
               L(f'Base roof y={K.SKIRT_LOW}..{K.SKIRT_HIGH}', (sx, K.SKIRT_HIGH + 0.5, BZ1), 'right'),
               L('Hoist chain through every floor', (sx, F0 + 2.5, K.HOIST[1] + 0.5)),
               L('Down sail: lowest tip', (sx, LOW, SZ + 0.5)),
               L(f'Base floor y={F0}: the store', (sx, F0, ZC + 0.5)),
               L('Front door and step', (sx, F0 + 1, K.FRONT_DOOR[1])),
           ])
    sz = K.ZC
    render(w, ortho('front'), f'{OUT}/windmill_section_farm.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (sz, None), 'y': (G - 2, None), 'x': (-1, K.SITE_X)},
           title=f'Section at z={sz} through the base, the tower and the farm door (looking south)',
           note=(f'the base one storey (floor y={F0}, roof y={K.SKIRT_LOW}..{K.SKIRT_HIGH}), the tower rising out '
                 f'of it to the ridge y={K.RIDGE}; {FOOT}'),
           labels=[
               L(f'Cap: windshaft y={HY}, brake wheel behind', (XC + 0.5, HY + 0.5, sz), 'left'),
               L('Wallower', (XC - 0.5, HY - 0.15, sz), 'left'),
               L(f'Bin floor y={F2}', (XC - 1.5, F2, sz), 'left'),
               L('Upright shaft and spur wheel', (XC + 0.5, F1 + 3.5, sz), 'left'),
               L(f'Milling floor y={F1}', (XC - 1.5, F1, sz), 'left'),
               L('West window', (BX0 + 0.5, F0 + 2, sz), 'left'),
               L(f'Base floor y={F0}: the store', (XC - 1.5, F0, sz), 'left'),
               L(f'Sloped course y={K.COURSE}: {W_LOW} across steps in to {W_HIGH}',
                 (XC + K.R_LOW + 1, K.COURSE + 0.5, sz), 'right'),
               L(f'Base roof: the tower rises out of it (y={K.TOWER_FOOT})',
                 (XC + K.R_LOW + 0.5, K.SKIRT_HIGH + 1, sz), 'right'),
               L('Meal sacks (barrels) behind the cut', (XC + 3.5, F0 + 0.5, sz), 'right'),
               L('Farm door and step onto the grass', (K.FARM_DOOR[0] + 1, F0 + 1, sz), 'right'),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('views', 'plans', 'cutaways', 'section')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... windmill.py plans` while editing
    for name in which:
        globals()[name]()


if __name__ == '__main__':
    main()
