"""Tavern: renders.

    python -m blockrender scenes/greymantle/tavern/tavern.py

    out/tavern_iso_front.png         iso from the front-left: entrance, sign, jetty, roof, chimney
    out/tavern_iso_rear.png          iso from the back-right: back door, back jetty, east gable
    out/tavern_front.png             front elevation with rulers (in-game Y)
    out/tavern_plan_cellar.png       cellar plan: barrel racks, the foot of the cellar stair
    out/tavern_plan_ground.png       ground floor plan: taproom, hearth, bar, stairs
    out/tavern_plan_upper.png        upper floor plan: corridor, five guest rooms, stair hall
    out/tavern_cutaway_cellar.png    the cellar in 3D, front wall and everything above taken away
    out/tavern_cutaway_ground.png    the taproom and bar in 3D, front wall and the upper storey taken away
    out/tavern_cutaway_upper.png     the guest-room floor in 3D, front wall and the roof taken away
    out/tavern_section.png           section through the stair strip: the up flight over the cellar flight

All dimensions are the named constants in tavern_kit.py (ESTIMATE / COUNT tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tavern_kit as K                               # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC = 44, 40, 62, 72, 48   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
G, FC, FU = K.GROUND, K.F_CELLAR, K.F_UPPER
X0, X1, Z0, Z1 = K.X0, K.X1, K.Z0, K.Z1
ZF, ZB = K.UP_Z
SZ = K.STAIR_Z[0]
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
sub = (f'{info["count"]} blocks incl. ground; stone storey {X1 - X0 + 1} x {Z1 - Z0 + 1}, upper storey jettied '
       f'{K.JETTY} out front and back; cellar y={FC}, taproom y={G}, guest rooms y={FU}, ridge y={K.RIDGE_Y}; '
       'all sizes ESTIMATE')
up, down = info['up'], info['down']
clip_bld = {'x': (X0 - 2, X1 + 2), 'z': (K.EAVE_Z0, K.EAVE_Z1)}


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-5, 21), 'z': (-8, 15)}
    # --- iso from the front --------------------------------------------------------
    render(w, iso('front-left', yaw=25), f'{OUT}/tavern_iso_front.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Tavern: from the front', note=sub,
           labels=[
               L(f'Stone chimney from the hearth, campfire on top (y={K.CHIMNEY_TOP + 1})',
                 (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'left'),
               L(f'Steep deepslate-tile gable roof, ridge y={K.RIDGE_Y}', (3, K.RIDGE_Y - 1, 3), 'left'),
               L('Plastered gable, dark-oak centre post', (X0, K.PLATE_Y + 1.5, 2.5), 'left'),
               L('Upper storey: dark-oak frame, calcite plaster', (1.5, FU + 3, ZF), 'left'),
               L(f'Jetty: the upper storey juts {K.JETTY} out on dark-oak corbels', (0.5, FU - 1.5, ZF), 'left'),
               L('Polished-diorite band on the stone storey', (1, K.BAND_Y + 0.5, Z0), 'left'),
               L('Taproom windows', (2.5, G + 1.5, Z0), 'left'),
               L('Stone ground storey, cobblestone plinth', (0.5, G + 0.5, Z0), 'left'),
               L('Lantern hung under the jetty over the door', (K.DOOR_X + 0.5, FU - 1.5, ZF + 0.5), 'right'),
               L('Hanging sign on a spruce-fence arm', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 1.5), 'right'),
               L('Front door to the taproom', (K.DOOR_X + 0.5, G + 1, Z0), 'right'),
               L('Guest-room windows', (13.5, FU + 2, ZF), 'right'),
               L('Lantern posts at the path', (K.PATH_X[1] + 1.5, G + 2.5, Z0 - 4.5), 'right'),
           ])
    # --- iso from the back ---------------------------------------------------------
    render(w, iso('back-right', yaw=25), f'{OUT}/tavern_iso_rear.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Tavern: from the back', note=sub,
           labels=[
               L('Chimney above the ridge', (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1, K.HEARTH_Z + 1), 'left'),
               L('East gable window', (X1 + 1, K.PLATE_Y + 3.5, K.RIDGE_Z + 1.5), 'left'),
               L('Corridor window', (X1 + 1, FU + 2, 6), 'left'),
               L('Back jetty on corbels', (X1 - 4.5, FU - 2, ZB + 1), 'right'),
               L('Kitchen door', (K.BACK_DOOR_X + 0.5, G + 1, Z1 + 1), 'right'),
               L('Back guest rooms D and E', (12, FU + 2, ZB + 1), 'left'),
               L('Stair-hall windows', (4.5, FU + 2, ZB + 1), 'right'),
               L('Taproom windows', (9.5, G + 1.5, Z1 + 1), 'left'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/tavern_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'x': (-4, 20), 'z': (-6, None), 'y': (G - 1, None)},
           title='Tavern: front elevation', note=sub,
           labels=[
               L(f'Ridge y={K.RIDGE_Y}', (8.5, K.RIDGE_Y + 0.5, K.RIDGE_Z), 'right'),
               L(f'Chimney top: campfire y={K.CHIMNEY_TOP + 1}', (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'left'),
               L(f'Eaves at the plate y={K.PLATE_Y}', (1, K.PLATE_Y + 0.5, K.EAVE_Z0), 'left'),
               L(f'Guest rooms, walking y={FU}', (1.5, FU + 1.5, ZF), 'left'),
               L(f'Jetty / upper floor y={FU - 1}', (0.5, FU - 0.5, ZF), 'left'),
               L(f'Band y={K.BAND_Y}', (1.5, K.BAND_Y + 0.5, Z0), 'left'),
               L(f'Taproom, walking y={G} (grass y={G - 1})', (1.5, G + 0.5, Z0), 'left'),
               L(f'Plate y={K.PLATE_Y}', (15.5, K.PLATE_Y + 0.5, ZF), 'right'),
               L(f'Upper storey y {FU}..{K.PLATE_Y - 1}', (15.5, FU + 2, ZF), 'right'),
               L(f'Hanging sign y={K.SIGN_Y}', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 2), 'right'),
               L(f'Stone storey y {G}..{K.BAND_Y}', (15.5, G + 2, Z0), 'right'),
           ])
    # --- plans ----------------------------------------------------------------------
    clip_plan = {'x': (X0 - 2, X1 + 2), 'z': (Z0 - 3, Z1 + 2)}
    render(w, ortho('top'), f'{OUT}/tavern_plan_cellar.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(FC - 1, FC + 1)), ruler_vfmt=zfmt,
           title=f'Cellar plan (cut at y={FC + 2}): barrel racks, the foot of the cellar stair', note=sub,
           labels=[
               L(f'Cellar stair down from the taproom (stone-brick treads y {down[-1][1]}..{down[0][1]})',
                 (down[2][0] + 0.5, down[2][1] + 1, SZ + 0.5), 'left'),
               L(f'Foot of the stair: cellar floor y={FC - 1} (smooth stone)', (K.LANDING_X + K.CELLAR_TREADS + 1.5, FC, SZ + 1), 'left'),
               L('Barrel racks round the walls (2 high, spruce-slab shelf on top)', (1.5, FC + 2, 2.5), 'left'),
               L('Double barrel rack down the middle', (4.5, FC + 2, 4.5), 'left'),
               L('Space under the landing', (1.5, FC, 8.5), 'left'),
               L('Front wall rack', (10.5, FC + 2, 1.5), 'right'),
               L('East wall rack', (15.5, FC + 2, 4.5), 'right'),
               L('Chests', (15.5, FC + 1, 8.5), 'right'),
               L('Back wall rack', (12.5, FC + 2, 9.5), 'right'),
               L('Aisles', (9.5, FC, 6.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/tavern_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(FC - 1, G + 1)), ruler_vfmt=zfmt,
           title=f'Ground floor plan (cut at y={G + 2}): taproom, hearth, bar, stairs', note=sub,
           labels=[
               L('Hearth in the west wall: campfire, deepslate-brick jambs, mantel', (X0 + 0.5, G + 1, K.HEARTH_Z + 0.5), 'left'),
               L('Chimney stack outside the wall', (K.CHIMNEY_X + 0.5, G + 2, K.HEARTH_Z - 0.5), 'left'),
               L('Dark-oak tables and benches', (3.5, G + 1, 2.5), 'left'),
               L(f'Cellar stair down (opening, railing)', (down[2][0] + 0.5, down[2][1] + 1, SZ + 0.5), 'left'),
               L(f'Into the cellar stair from here (y={G})', (K.LANDING_X + 0.5, G, SZ + 1), 'left'),
               L('Front door', (K.DOOR_X + 0.5, G, Z0 + 0.5), 'left'),
               L(f'Up flight: {K.UP_TREADS} spruce treads to the guest rooms', (K.UP_X + 0.5, G + 1, SZ + 1), 'right'),
               L('Bar stools', (K.BAR_X - 0.5, G + 1, 3.5), 'right'),
               L('Bar counter (stripped spruce): cake, brewing stand', (K.BAR_X + 0.5, G + 1, 1.5), 'right'),
               L('Back bar: barrels, brewing stands, cauldron', (K.BACKBAR_X + 0.5, G + 1, 4.5), 'right'),
               L('Gap behind the bar', (K.BAR_X + 0.5, G, K.BAR_Z[1] + 1.5), 'right'),
               L('Kitchen: crafting table, furnace, smoker, chest', (14.5, G + 1, 9.5), 'right'),
               L('Kitchen door', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/tavern_plan_upper.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip={'x': (X0 - 2, X1 + 2), 'z': (ZF - 2, ZB + 1), 'y': (FU - 1, FU + 1)}, ruler_vfmt=zfmt,
           title=f'Upper floor plan (cut at y={FU + 2}): corridor, five guest rooms, stair hall', note=sub,
           labels=[
               L('Room A: bed, chest, candle', (2, FU + 1, 1), 'left'),
               L(f'Top of the up flight, landing y={FU}', (K.LANDING_X + 0.5, FU, SZ + 1), 'left'),
               L('Stairwell opening, railing', (K.LANDING_X + 3.5, FU - 2, SZ + 0.5), 'left'),
               L(f'Corridor, {K.CORRIDOR_Z[1] - K.CORRIDOR_Z[0] + 1} wide', (2.5, FU, 5.5), 'left'),
               L('Stair hall', (1.5, FU, 9.5), 'left'),
               L('Room B', (8.5, FU + 1, 2), 'left'),
               L('Room C', (14, FU + 1, 1), 'right'),
               L('Room doors off the corridor (spruce)', (13.5, FU + 1, K.FRONT_WALL_Z + 0.5), 'right'),
               L('Corridor lantern', (12.5, FU + 1, 5.5), 'right'),
               L('Room D', (10.5, FU + 1, 9), 'right'),
               L('Room E', (14.5, FU + 1, 9.5), 'right'),
               L(f'Jettied walls: z {ZF} and z {ZB}', (16.5, FU + 1, ZB + 0.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    cam = iso('front-left', yaw=35, pitch=45)
    render(w, cam, f'{OUT}/tavern_cutaway_cellar.png', scale=SC_CUT, style=style,
           clip={'x': (X0, X1), 'z': (Z0 + 1, Z1), 'y': (FC - 1, FC + 2)},
           title=f'Cellar cut at y={FC + 3}: front wall, beams and everything above taken away', note=sub,
           labels=[
               L('Cellar stair down under the up flight', (down[1][0] + 0.5, down[1][1] + 1, SZ), 'left'),
               L('Barrel racks round the walls, spruce-slab shelves', (1.5, FC + 2.5, 3), 'left'),
               L('Double rack down the middle', (4.5, FC + 2.5, 4), 'left'),
               L('Chests', (15.5, FC + 1, 8.5), 'right'),
               L('East wall rack', (15.5, FC + 2.5, 3.5), 'right'),
               L(f'Smooth-stone floor y={FC - 1}, aisles round the racks', (12.5, FC, 7.5), 'right'),
           ])
    render(w, iso('front-right', yaw=35, pitch=40), f'{OUT}/tavern_cutaway_ground.png', scale=SC_CUT, style=style,
           clip={'x': (X0 - 1, X1 - 1), 'z': (Z0 + 1, Z1), 'y': (G - 1, FU - 2)},
           title='Taproom: front and east walls and the upper storey taken away', note=sub,
           labels=[
               L('Hearth: campfire, deepslate-brick jambs, mantel', (X0 + 0.5, G + 1, K.HEARTH_Z), 'left'),
               L('Tables, benches, candles', (3.5, G + 1.5, 2.5), 'left'),
               L('Cellar stair down, railing', (down[0][0] + 0.5, G, SZ), 'left'),
               L('Lanterns hung from the ceiling', (3.5, FU - 1.5, 3.5), 'left'),
               L(f'Up flight to the guest rooms ({K.UP_TREADS} treads)', (up[4][0] + 0.5, up[4][1] + 1, SZ), 'right'),
               L('Bar counter and stools: cake, brewing stand', (K.BAR_X + 0.5, G + 1.5, 4.5), 'right'),
               L('Back bar: barrels, brewing stands, cauldron', (K.BACKBAR_X + 0.5, G + 2, 3.5), 'right'),
               L('Kitchen: furnace, smoker, chest', (14.5, G + 1, 9), 'right'),
           ])
    render(w, iso('front-left', yaw=35, pitch=45), f'{OUT}/tavern_cutaway_upper.png', scale=SC_CUT, style=style,
           clip={'x': (X0, X1), 'z': (ZF + 1, ZB), 'y': (FU - 1, FU + 1)},
           title=f'Guest-room floor cut at y={FU + 2}: front wall, upper walls and roof taken away', note=sub,
           labels=[
               L('Room A: bed, chest, candle', (1.5, FU + 0.5, 0.5), 'left'),
               L('Top of the up flight', (K.LANDING_X + 1.5, FU, SZ + 0.5), 'left'),
               L('Stairwell railing', (K.LANDING_X + 3.5, FU + 1, K.BACK_WALL_Z + 0.5), 'left'),
               L('Corridor', (9.5, FU, 6.5), 'left'),
               L('Room B', (7.5, FU + 0.5, 1), 'left'),
               L('Plastered partitions, spruce doors', (13.5, FU + 2, K.FRONT_WALL_Z + 0.5), 'right'),
               L('Room C', (15.5, FU + 0.5, 1), 'right'),
               L('Room D', (11.5, FU + 0.5, 9), 'right'),
               L('Room E', (15.5, FU + 0.5, 9), 'right'),
               L('Dark-oak posts and calcite plaster', (X1 + 0.5, FU + 2, 3), 'right'),
           ])
    # --- section through the stair strip -------------------------------------------------
    render(w, ortho('front'), f'{OUT}/tavern_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (SZ, K.STAIR_Z[1]), 'x': (X0 - 2, X1 + 2), 'y': (FC - 2, None)},
           title=f'Section through the stair strip (z {SZ}..{K.STAIR_Z[1]}): the up flight over the cellar flight',
           note=(f'scissor stair: {K.UP_TREADS} spruce treads up from the taproom (y={G}) to the guest rooms (y={FU}); '
                 f'{K.CELLAR_TREADS} stone-brick treads down from the same landing cell to the cellar (y={FC}); '
                 f'{K.HEADROOM} clear rows over every tread'),
           labels=[
               L('Roof (cut)', (8.5, K.roof_y(SZ) + 0.5, SZ), 'left'),
               L(f'Guest-room floor, walking y={FU}', (1, FU, SZ), 'left'),
               L(f'Landing x={K.LANDING_X}: top of the up flight', (K.LANDING_X + 0.5, FU, SZ), 'left'),
               L(f'Landing x={K.LANDING_X}: top of the cellar flight, walking y={G}', (K.LANDING_X + 0.5, G, SZ), 'left'),
               L(f'Cellar, walking y={FC}', (1.5, FC + 1, SZ), 'left'),
               L(f'Top tread y={up[-1][1]}', (up[-1][0] + 0.5, up[-1][1] + 0.5, SZ), 'right'),
               L('Up flight (spruce stairs)', (up[6][0] + 0.5, up[6][1] + 0.5, SZ), 'right'),
               L('Plank stringer under the low end', (up[2][0] + 0.5, G + 0.5, SZ), 'right'),
               L('Cellar flight (stone-brick stairs) on a cobblestone fill', (down[4][0] + 0.5, down[4][1] + 0.5, SZ), 'right'),
               L('Cellar floor at the foot', (K.LANDING_X + K.CELLAR_TREADS + 1.5, FC - 0.5, SZ), 'right'),
               L('Guest rooms D and E', (12, FU + 2, SZ + 1), 'right'),
               L('Kitchen: crafting table, furnace, smoker', (12.5, G + 0.5, SZ + 1), 'right'),
           ])


if __name__ == "__main__":
    main()
