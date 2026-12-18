"""Barracks: renders.

    python -m blockrender scenes/greymantle/barracks/barracks.py

    out/barracks_iso_front.png        from the front-right: the stepped tiers, crenellations, banners, slits
    out/barracks_iso_rear.png         from the back-right: the sheer back, the chimney, the watch ladder
    out/barracks_front.png            front elevation with rulers (in-game Y)
    out/barracks_plan_ground.png      ground plan: guard post, mess hall, hearth, cook's corner, flight A
    out/barracks_plan_bunks.png       tier 2 and terrace 1: sergeant's room, bunk room, external stairs
    out/barracks_plan_kit.png         the summit and terrace 2: antechamber, kit door, kit room, ladder
    out/barracks_plan_watch.png       the watch platform on the kit-room lid
    out/barracks_cutaway_ground.png   the mess hall in 3D
    out/barracks_cutaway_bunks.png    the bunk room and the sergeant's room in 3D
    out/barracks_cutaway_kit.png      the kit room in 3D from the back: rack, stands, the kit door
    out/barracks_section.png          section at x 16 through a table, a bunk and the kit room

All dimensions are the named constants in barracks_kit.py and
barracks_common.py (USER / COUNT / ESTIMATE tags there; most are carried
from the terrace bank concept).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import barracks_kit as K                              # noqa: E402
from blockrender import render, iso, ortho, Style     # noqa: E402
from blockrender import L as _L                       # noqa: E402


def L(text, at, side='auto'):
    """A label; `side` only where the automatic side would cross leaders."""
    return _L(text, at, side)


OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_ZOOM, SC_SEC = 44, 44, 56, 52, 72, 52   # ESTIMATE (view only): px per block
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable area
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731

w, info = K.build()
G, F0, F1, F2, WT = K.GROUND, K.F0, K.F1, K.F2, K.WATCH
TX, TZ = K.USABLE_X, K.USABLE_Z
FOOT = (f'TWO {K.PLOT} x {K.PLOT} plots side by side ({K.SITE_X} x {K.SITE_Z}, two chunks): everything above '
        f'grade on the usable 28 x 12 (x {TX[0]}..{TX[1]}, z {TZ[0]}..{TZ[1]}), no seam inside')
NOTE = (f'{FOOT}; {info["count"]} blocks; mess hall y={F0}, bunks and terrace 1 y={F1}, kit room and terrace 2 '
        f'y={F2}, watch platform y={WT}, merlons to y={K.TOP}; massing from the terrace bank concept; design y = '
        'in-game Y; sizes ESTIMATE except the plot rules')


def guides(x1, z1, ux, uz, y):
    """Dashed outlines at height y: the plot edge (0..x1, 0..z1) and the usable area."""
    out = []
    for (a0, a1, b0, b1), rgb in (((0, x1, 0, z1), PLOT_RGB), ((ux[0], ux[1] + 1, uz[0], uz[1] + 1), USABLE_RGB)):
        pts = [(a0, y, b0), (a1, y, b0), (a1, y, b1), (a0, y, b1)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


def views():
    kx0, kx1, kz0, kz1 = K.KIT
    lx, lz = K.LADDER
    ground = {'y': (G - 1, None)}
    render(w, iso('front-right', yaw=30, pitch=24), f'{OUT}/barracks_iso_front.png', scale=SC_ISO,
           style=style, clip=ground, title='Barracks on two plots: from the front', note=NOTE,
           labels=[
               L(f'Watch platform on the kit-room lid, y={WT}: crenellated', (15.5, K.TOP, kz0 + 0.5)),
               L('Kit room: deepslate walls two thick, iron bands, no windows', (kx1 + 1, K.BANDS[1] + 0.5, kz0 + 2)),
               L('Garrison banners on the kit-room block', (K.KIT_BANNERS[1] + 0.5, F2 + 3, kz0 - 0.1)),
               L(f'Terrace 2 (y={F2}): crenellated parapet', (23, F2 + 1, 4.5)),
               L('External stair: terrace 1 to terrace 2', (K.EXT_STAIRS[1] + 0.5, F1 + 3, 8.5)),
               L(f'Tier 2: the bunk rooms, y={F1}; arrow slits', (K.T2_SLITS[3] + 0.5, F1 + 2, K.TIER2[2])),
               L('Mess-hall chimney on terrace 1', (27.5, F1 + 3, 8.5)),
               L(f'Terrace 1 (y={F1}): the drill ground', (27.5, F1 + 1.5, 4.5)),
               L(f'Tier 1: the mess hall, y={F0}; arrow slits', (K.HALL_SLITS[3] + 0.5, F0 + 2, K.TIER1[2])),
               L('Battered base: deepslate bricks, a sloped course', (28, G + 2.5, 2)),
               L('Portal: diorite jambs, a banner either side', (K.FRONT_BANNERS[0] + 0.5, F0 + 4, 2)),
               L(f'Gravel lane: the {K.BORDER}-block border', (1, G, 1)),
               L(f'Edge of the two plots ({K.SITE_X} x {K.SITE_Z})', (K.SITE_X, G - 0.5, 10)),
           ])
    render(w, iso('back-right', yaw=30, pitch=28), f'{OUT}/barracks_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Barracks: from the back (back-right)', note=NOTE,
           labels=[
               L('Watch platform: merlons, banners', (15.5, K.TOP + 1, kz1)),
               L('Ladder up the kit block to the watch', (lx + 0.5, F2 + 4, lz + 0.5)),
               L('Gap in the parapet at the ladder head', (kx1 + 0.5, K.TOP, lz + 0.5)),
               L('Terrace 2 (east), banner', (23.5, F2, 10.5)),
               L('Mess-hall chimney', (27.5, F1 + 3, 9)),
               L('External stair (east)', (K.EXT_STAIRS[1] + 0.5, F1 + 3, 8.5)),
               L('Terrace 1 (east)', (26.5, F1, 6.5)),
               L('The back is sheer from hall to watch; slits on both tiers', (K.BACK_SLITS[1] + 0.5, F1 + 2, 13)),
               L('Battered base', (29, G + 2.5, 13)),
               L('Gravel lane round both plots', (30, G, 15)),
           ])
    render(w, ortho('front'), f'{OUT}/barracks_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title=f'Barracks: front elevation (x 0..{K.SITE_X - 1}): a stepped, crenellated block', note=NOTE,
           labels=[
               L(f'Watch parapet y={WT}..{K.TOP}', (11.5, K.TOP + 0.5, kz0)),
               L(f'Kit-room block {kx1 - kx0 + 1} wide, lid y={K.LID}..{K.LID + 1}', (kx1 - 1.5, K.LID + 1, kz0)),
               L('Iron bands, corner straps, banners', (K.KIT_BANNERS[0] + 0.5, F2 + 3, kz0)),
               L(f'Tier 2 {K.TIER2[1] - K.TIER2[0] + 1} wide, merlons y={F2}..{F2 + 1}',
                 (K.TIER2[0] + 0.5, F2 + 1.5, 4)),
               L(f'Bunk-room slits y={F1 + 1}..{F1 + 2}', (K.T2_SLITS[0] + 0.5, F1 + 2, 4)),
               L(f'Tier 1 {K.TIER1[1] - K.TIER1[0] + 1} wide, merlons y={F1}..{F1 + 1}',
                 (K.TIER1[1] + 0.5, F1 + 1.5, 3)),
               L(f'Mess-hall slits y={F0 + 1}..{F0 + 3}', (K.HALL_SLITS[3] + 0.5, F0 + 2, 3)),
               L(f'Battered base y={G}..{G + 2}', (K.BASE[1] + 0.5, G + 1.5, 2)),
               L(f'Portal and door, hall y={F0}', (15.5, F0 + 1, 2)),
               L(f'Edge x {K.SITE_X}', (K.SITE_X, G - 0.5, 0)),
           ])


def plans():
    plan_clip = {'x': (-1, K.SITE_X), 'z': (-1, K.SITE_Z)}
    gd = guides(K.SITE_X, K.SITE_Z, K.USABLE_X, K.USABLE_Z, F0 + 2)
    gx0, gx1, gz0, gz1 = K.GUARD_POST
    render(w, ortho('top'), f'{OUT}/barracks_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, F0 + 1)), ruler_vfmt=zfmt, guides=gd,
           title=f'Ground plan (cut at y={F0 + 2}): guard post and mess hall', note=NOTE,
           labels=[
               L('Portal and double door', (15.5, F0, 2.5)),
               L('Guard post: armour stand, duty roster, arrows, screen', (gx0 + 0.5, F0 + 1, gz0 + 0.5), 'left'),
               L('Weapon rack by the door: frames', (K.GUARD_RACK_X[1] + 0.5, F0 + 2, 4.1)),
               L('Cook\'s corner: smokers, cauldron, barrels', (K.COOK_X + 0.5, F0 + 1, 6.5)),
               L(f'Flight A: {len(K.FLIGHT_A)} treads up to the bunks', (7.5, F0 + 1, 11.5)),
               L('Long tables with benches both sides', (19.5, F0 + 0.5, K.TABLES[0][2] + 0.5)),
               L('Candles, bread and drink in frames', (K.CANDLES[1][0] + 0.5, F0 + 1, K.CANDLES[1][1] + 0.5)),
               L('Hearth: two campfires under a hood', (27.5, F0 + 1, 8.5)),
               L('Firewood and stores', (27.5, F0 + 1, 11.5)),
               L('Arrow slits', (K.HALL_SLITS[3] + 0.5, F0 + 1, 3.5)),
               L('Battered base round the whole footprint', (29.5, F0, 7.5)),
               L('Plot edges (red), usable 28 x 12 (blue)', (K.SITE_X, F0 + 2, 14)),
           ])
    bx = K.BUNK_X
    render(w, ortho('top'), f'{OUT}/barracks_plan_bunks.png', scale=SC_PLAN * 1.5, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F1 - 1, F1 + 1)), ruler_vfmt=zfmt,
           title=f'Tier 2 and terrace 1 (cut at y={F1 + 2}): the sergeant\'s room and the bunk room', note=NOTE,
           labels=[
               L('Terrace 1 (west): archery butts', (4.5, F1 + 1, 9.5), 'left'),
               L('External stair up to terrace 2', (K.EXT_STAIRS[0] + 0.5, F1 + 1, 10.8), 'left'),
               L('Head of flight A, rail', (9.5, F1 + 1, 10.2), 'left'),
               L('Sergeant: bed, footlocker', (K.NCO_BED[0] + 0.5, F1 + 0.6, K.NCO_BED[1] + 0.5), 'left'),
               L('Desk: map and orders in frames, chair', (K.DESK[0] + 0.5, F1 + 1, K.DESK[1] + 0.5), 'left'),
               L('Muster book (lectern), bookshelves', (9.5, F1 + 1, 5.5), 'left'),
               L('Door onto the terrace', (K.TIER2[0] + 0.5, F1 + 1, K.TERRACE_DOOR_Z + 0.5), 'left'),
               L('Door to the bunk room', (K.NCO_DOOR[0] + 0.5, F1 + 1, K.NCO_DOOR[1] + 0.5), 'left'),
               L('Flight B: solid spine, up to the kit room', (12.5, F1 + 1, 9.5), 'left'),
               L('Bunks: 2 rows of 5 beds', (bx[2] + 0.5, F1 + 0.6, K.BACK_ROW[1] + 0.5), 'right'),
               L('Footlocker chest at each bed\'s foot', (bx[3] + 0.5, F1 + 1, K.BACK_ROW[2] + 0.5), 'right'),
               L('Aisle', (bx[4] + 0.5, F1, 8.5), 'right'),
               L('Barrels, an armour stand between beds', (21.5, F1 + 1, 11.5), 'right'),
               L('Terrace 1 (east) and its stair', (26.5, F1, 8.5), 'right'),
               L('Chimney from the hearth', (27.5, F1 + 1, 9.5), 'right'),
           ])
    pz = K.KIT_PIER_Z
    render(w, ortho('top'), f'{OUT}/barracks_plan_kit.png', scale=SC_PLAN * 1.5, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(F2 - 1, F2 + 1)), ruler_vfmt=zfmt,
           title=f'The summit (cut at y={F2 + 2}): terrace 2, the antechamber, the kit door, the kit room',
           note=NOTE,
           labels=[
               L('Terrace 2 (west)', (8.5, F2, 9.5), 'left'),
               L('Head of the external stair, gap in the parapet', (K.TIER2[0] + 0.5, F2, K.EXT_LANDING_Z + 0.5),
                 'left'),
               L('Antechamber: head of flight B, kit register', (13.5, F2 + 1, 10.3), 'left'),
               L('Lock: lever on the pier', (K.KIT_WALL_X - 0.1, F2 + 1.5, pz + 0.5), 'left'),
               L('Iron doors either side of the iron pier', (K.KIT_WALL_X + 0.5, F2 + 1.5, pz - 0.5), 'left'),
               L('Armour stands along the back wall', (17.5, F2 + 1, 10.5), 'right'),
               L('Weapon rack over chests of arrows', (17.5, F2 + 1, 7.5), 'right'),
               L('Fletching table, grindstone, anvil', (19.5, F2 + 1, 8.5), 'right'),
               L('Deepslate walls two thick, iron band', (20.5, F2 + 1, 6.5), 'right'),
               L('Ladder up to the watch platform', (K.LADDER[0] + 0.5, F2 + 1, K.LADDER[1] + 0.5), 'right'),
               L('Terrace 2 (east)', (23.5, F2, 10.5), 'right'),
           ])
    kx0, kx1, kz0, kz1 = K.KIT
    render(w, ortho('top'), f'{OUT}/barracks_plan_watch.png', scale=SC_PLAN * 1.5, ruler=True, grid=True,
           style=style, clip={'x': (K.TIER2[0] - 1, K.TIER2[1] + 1), 'z': (K.TIER2[2] - 1, K.TIER2[3] + 1),
                              'y': (F2 - 1, None)},
           ruler_vfmt=zfmt,
           title=f'The watch platform (y={WT}) on the kit-room lid, over terrace 2', note=NOTE,
           labels=[
               L('Standing garrison banners', (kx0 + 1.5, WT + 1, kz0 + 1.5), 'right'),
               L('Iron corner straps', (kx1 + 0.5, K.TOP + 1, kz0 + 0.5), 'right'),
               L(f'Lid y={K.LID}..{K.LID + 1}, polished deepslate', (16.5, WT, 10.5), 'right'),
               L(f'Crenellated parapet y={WT}..{K.TOP}', (kx1 + 0.5, K.TOP + 1, 7.5), 'right'),
               L('Ladder from terrace 2; a gap in the parapet at its head', (kx1 + 0.5, WT, K.LADDER[1] + 0.5),
                 'right'),
               L(f'Terrace 2 (east), y={F2}, standing banner', (K.TIER2_IN[1] + 0.5, F2 + 1, K.TIER2_IN[3] + 0.5),
                 'right'),
           ])


def cutaways():
    pz = K.KIT_PIER_Z
    render(w, iso('front-right', yaw=26, pitch=50), f'{OUT}/barracks_cutaway_ground.png', scale=SC_CUT,
           style=style, clip={'y': (G - 1, F0 + 1)},
           title=f'The mess hall cut at y={F0 + 1}: guard post, long tables, hearth', note=NOTE,
           labels=[
               L('Guard post: armour stand, duty roster', (13.5, F0 + 1, 4.5)),
               L('Weapon rack by the door', (17.5, F0 + 1.5, 4.05), 'left'),
               L('Long tables, benches both sides', (20.5, F0 + 0.5, 6.5)),
               L('Bread, drink and a candle on the tables', (23.5, F0 + 0.6, 9.5)),
               L('Hearth: two campfires, hood, chimney', (27.5, F0 + 0.5, 8.5)),
               L('Firewood and stores', (27.5, F0 + 1, 11.5)),
               L('Cook\'s corner: smokers, cauldron', (4.5, F0 + 1, 6.5)),
               L('Flight A along the back', (6.5, F0 + 2, 11.2)),
               L('Battered base', (29.5, G + 2.5, 6)),
           ])
    render(w, iso('front-right', yaw=26, pitch=48), f'{OUT}/barracks_cutaway_bunks.png', scale=SC_CUT,
           style=style, clip={'y': (F1 - 1, F1 + 2), 'z': (K.TIER2_IN[2], None)},
           title=f'Tier 2 cut at y={F1 + 2}, front walls taken away: the bunk room and the sergeant\'s room',
           note=NOTE,
           labels=[
               L('Sergeant\'s room: bed, desk, muster book', (9.5, F1 + 1, 7.5)),
               L('Bookshelves', (10.5, F1 + 1.5, 5.5)),
               L('Two rows of five beds', (18.5, F1 + 0.6, 10.5)),
               L('Footlocker chest at each bed\'s foot', (20.5, F1 + 1, 7.5)),
               L('Keepsakes in frames over the beds', (16.5, F1 + 2.5, 11.9)),
               L('Banner, barrels and a stand between beds', (17.5, F1 + 2, 11.9)),
               L('External stair (east)', (K.EXT_STAIRS[1] + 0.5, F1 + 2, 10.5)),
               L('Drill ground: archery butts', (4.5, F1 + 1, 9.5)),
               L('Flight B, its solid spine', (12.5, F1 + 2, 9.5)),
           ])
    zc = {'x': (K.KIT_IN[0] - 1, K.KIT_IN[1]), 'z': (None, K.KIT_IN[3])}
    render(w, iso('back-right', yaw=30, pitch=46), f'{OUT}/barracks_cutaway_kit.png', scale=SC_ZOOM,
           style=style, clip=dict(zc, y=(F2 - 1, F2 + 3)),
           title=f'The kit room in 3D from the back, cut at y={F2 + 3}: its back and east walls taken away',
           note=NOTE,
           labels=[
               L('Fletching table, grindstone, anvil', (19.5, F2 + 1, 8.5)),
               L('Weapon rack: swords, bows, crossbow, axe, trident', (17.5, F2 + 2.5, 7.05)),
               L('Chests and a barrel of arrows', (16.5, F2 + 1, 7.5)),
               L('Armour stands; shields hung over them', (17.5, F2 + 1.5, 10.5)),
               L('Iron doors: no handle, opened only by redstone', (K.KIT_WALL_X + 0.5, F2 + 2, pz + 1.5)),
               L('Iron pier: the lock lever on its antechamber side', (K.KIT_WALL_X + 0.5, F2 + 3, pz + 0.5)),
               L('Antechamber: kit register (lectern)', (13.5, F2 + 1, 10.5)),
           ])


def section():
    sx = K.SECTION_X
    render(w, ortho('right'), f'{OUT}/barracks_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (None, sx), 'z': (-1, K.SITE_Z), 'y': (G - 2, None)},
           title=f'Section at x={sx} through a table, two bunks and the kit room (looking west)',
           note=(f'hall y={F0}, bunks y={F1}, kit room y={F2}, watch y={WT}; floors 2 thick; {FOOT}'),
           labels=[
               L(f'Watch platform y={WT}: merlons, banner', (sx, K.TOP, K.KIT[2] + 0.5)),
               L(f'Kit-room lid y={K.LID}..{K.LID + 1}', (sx, K.LID + 1, 9)),
               L('Armour stand, shield over it', (sx, F2 + 1, 10.5)),
               L('Weapon rack over a chest', (sx, F2 + 1.5, 7.5)),
               L('Deepslate walls two thick, iron bands', (sx, F2 + 2, K.KIT[2] + 0.5)),
               L(f'Terrace 2 parapet y={F2}', (sx, F2 + 1, 4.5)),
               L(f'Bunks y={F1}: bed, footlocker, aisle', (sx, F1 + 0.5, 9.5)),
               L(f'Terrace 1 parapet y={F1}', (sx, F1 + 1, 3.5)),
               L('Long tables, benches both sides', (sx, F0 + 0.5, 9)),
               L(f'Mess-hall floor y={F0 - 1} (walking y={F0}), six rows high', (sx, F0 - 0.5, 4.5)),
               L('Battered base, step to the portal', (sx, G + 1, 2.5)),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = ('views', 'plans', 'cutaways', 'section')
    which = [a for a in sys.argv[1:] if a in parts] or parts   # e.g. `... barracks.py plans` while editing
    for name in which:
        globals()[name]()


if __name__ == '__main__':
    main()
