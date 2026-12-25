"""Tavern: renders.

    python -m blockrender scenes/greymantle/tavern/tavern.py

    out/tavern_iso_front.png         iso from the front-left: the plot, front lawn, entrance, sign, jetty, roof, chimney
    out/tavern_iso_rear.png          iso from the back-right: back wall, east gable, the grass strips and the lane
    out/tavern_front.png             front elevation with rulers (in-game Y)
    out/tavern_plan_cellar.png       cellar plan: barrel racks, the foot of the cellar stair
    out/tavern_plan_ground.png       ground floor plan: taproom, hearth, bar, stairs
    out/tavern_plan_upper.png        upper floor plan: corridor, three guest rooms, stairwell
    out/tavern_cutaway_cellar.png    the cellar in 3D, front wall and everything above taken away
    out/tavern_cutaway_ground.png    the taproom and bar in 3D, front wall and the upper storey taken away
    out/tavern_cutaway_upper.png     the guest-room floor in 3D, front wall and the roof taken away
    out/tavern_section.png           section through the stair strip: the up flight over the cellar flight

All dimensions are the named constants in tavern_kit.py (USER / ESTIMATE / COUNT tags there).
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
sub = (f'one {K.PLOT} x {K.PLOT} plot, {info["count"]} blocks incl. the pad; stone storey {X1 - X0 + 1} x {Z1 - Z0 + 1}, '
       f'upper storey jettied {K.JETTY} out at the front; {len(info["lawn"])} of 144 usable cells open lawn; '
       f'cellar y={FC}, taproom y={G}, guest rooms y={FU}, ridge y={K.RIDGE_Y}; sizes ESTIMATE except the plot rules')
up, down = info['up'], info['down']


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (K.SITE_X0, K.SITE_X1), 'z': (K.SITE_Z0, K.SITE_Z1)}
    UX0, UX1 = K.USABLE_X
    UZ0, UZ1 = K.USABLE_Z
    # --- iso from the front --------------------------------------------------------
    render(w, iso('front-left', yaw=25), f'{OUT}/tavern_iso_front.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title=f'Tavern on one {K.PLOT} x {K.PLOT} plot: from the front',
           note=sub,
           labels=[
               L(f'Stone chimney from the hearth, campfire on top (y={K.CHIMNEY_TOP + 1})',
                 (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'left'),
               L(f'Steep deepslate-tile gable roof, ridge y={K.RIDGE_Y}', (5, K.roof_y(6) + 0.5, 6), 'left'),
               L('Upper storey: dark-oak frame, calcite plaster', (X0 + 0.5, FU + 3, ZF), 'left'),
               L(f'Jetty: the upper storey juts {K.JETTY} out on dark-oak corbels', (X0 + 0.5, FU - 1.5, ZF), 'left'),
               L('Polished-diorite band on the stone storey', (X0 + 1, K.BAND_Y + 0.5, Z0), 'left'),
               L('Taproom windows', (4.5, G + 1.5, Z0), 'left'),
               L('Stone ground storey, cobblestone plinth', (X0 + 0.5, G + 0.5, Z0), 'left'),
               L(f'Front lawn (z {UZ0}..{Z0 - 1}) and grass strips round the house', (UX0 + 1.5, G, UZ0 + 1.5), 'left'),
               L(f'Gravel lane: the {K.BORDER}-block plot border, kept clear', (1, G, 0.5), 'left'),
               L('Lantern hung under the jetty over the door', (K.DOOR_X + 0.5, FU - 1.5, ZF + 0.5), 'right'),
               L('Guest-room windows', (10.5, FU + 2, ZF), 'right'),
               L('Hanging sign on a spruce-fence arm', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 1.5), 'right'),
               L('Front door to the taproom', (K.DOOR_X + 0.5, G + 1, Z0), 'right'),
               L('Dirt path across the lawn', (K.PATH_X[1] + 0.5, G, UZ0 + 0.5), 'right'),
               L('Lantern posts at the lane edge', (K.POSTS_LAMP[1][0] + 0.5, G + 2.5, K.POSTS_LAMP[1][1] + 0.5), 'right'),
               L(f'Eaves and verges stop at the usable edge (x {UX0}..{UX1})', (UX1 + 1, K.PLATE_Y, K.EAVE_Z0 + 0.5), 'right'),
           ])
    # --- iso from the back ---------------------------------------------------------
    render(w, iso('back-right', yaw=25), f'{OUT}/tavern_iso_rear.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Tavern: from the back', note=sub,
           labels=[
               L('Chimney above the ridge', (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1, K.HEARTH_Z + 1), 'left'),
               L('Room C windows', (X1 + 1, FU + 2, 6.5), 'left'),
               L('Corridor window', (X1 + 1, FU + 1, 10.5), 'left'),
               L(f'Grass strip down the east side (x {UX1})', (UX1 + 0.5, G, 7.5), 'left'),
               L('Back wall flush under the eaves (no back jetty)', (6.5, FU + 2, ZB + 1), 'right'),
               L('Corridor-end windows', (10.5, FU + 2, ZB + 1), 'right'),
               L('Windows over the low treads of the stair', (9.5, G + 1.5, Z1 + 1), 'right'),
               L(f'Grass strip along the back (z {UZ1})', (5.5, G, UZ1 + 0.5), 'right'),
               L('Gravel lane, clear to the sky', (8.5, G, K.SITE_Z1 + 0.5), 'right'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/tavern_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': clip_ctx['x'], 'z': (UZ0, None), 'y': (G - 1, None)},
           title='Tavern: front elevation', note=sub,
           labels=[
               L(f'Ridge y={K.RIDGE_Y}', (8.5, K.RIDGE_Y + 0.5, K.RIDGE_Z), 'right'),
               L(f'Chimney top: campfire y={K.CHIMNEY_TOP + 1}', (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'left'),
               L(f'Eaves at the plate y={K.PLATE_Y}', (X0, K.PLATE_Y + 0.5, K.EAVE_Z0), 'left'),
               L(f'Guest rooms, walking y={FU}', (X0 + 1.5, FU + 1.5, ZF), 'left'),
               L(f'Jetty / upper floor y={FU - 1}', (X0 + 0.5, FU - 0.5, ZF), 'left'),
               L(f'Band y={K.BAND_Y}', (X0 + 1.5, K.BAND_Y + 0.5, Z0), 'left'),
               L(f'Taproom, walking y={G} (grass y={G - 1})', (X0 + 1.5, G + 0.5, Z0), 'left'),
               L(f'Upper storey y {FU}..{K.PLATE_Y - 1}, plate y={K.PLATE_Y}', (X1 + 0.5, FU + 2, ZF), 'right'),
               L(f'Hanging sign y={K.SIGN_Y}', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 2), 'right'),
               L(f'Stone storey y {G}..{K.BAND_Y}', (X1 + 0.5, G + 2, Z0), 'right'),
               L(f'Plot {K.PLOT} wide: lane x 0..{UX0 - 1} and {UX1 + 1}..{K.PLOT - 1}', (K.PLOT - 0.5, G - 0.5, UZ0), 'right'),
           ])
    # --- plans ----------------------------------------------------------------------
    clip_plan = {'x': clip_ctx['x'], 'z': clip_ctx['z']}
    render(w, ortho('top'), f'{OUT}/tavern_plan_cellar.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(FC - 1, FC + 1)), ruler_vfmt=zfmt,
           title=f'Cellar plan (cut at y={FC + 2}): barrel racks, the foot of the cellar stair', note=sub,
           labels=[
               L(f'Cellar stair down from the taproom (stone-brick treads y {down[-1][1]}..{down[0][1]})',
                 (down[1][0] + 0.5, down[1][1] + 1, SZ + 0.5), 'left'),
               L('Space under the landing', (K.LANDING_X + 0.5, FC, SZ + 0.5), 'left'),
               L('West wall rack (2 barrels high, spruce-slab shelf on top)', (4.5, FC + 2, 7.5), 'left'),
               L('Rack down the middle', (6.5, FC + 2, 8.5), 'left'),
               L('Front wall rack', (8.5, FC + 2, 6.5), 'right'),
               L('East wall rack', (11.5, FC + 2, 7.5), 'right'),
               L('Chests', (11.5, FC + 1, 10.5), 'right'),
               L(f'Foot of the stair: cellar floor y={FC - 1} (smooth stone)', (K.LANDING_X + K.CELLAR_TREADS + 1.5, FC, SZ + 0.5), 'right'),
               L('Aisles', (9.5, FC, 9.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/tavern_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(FC - 1, G + 1)), ruler_vfmt=zfmt,
           title=f'Ground floor plan (cut at y={G + 2}): taproom, hearth, bar, stairs, the lawn', note=sub,
           labels=[
               L('Chimney stack outside the wall', (K.CHIMNEY_X + 0.5, G + 2, K.HEARTH_Z - 0.5), 'left'),
               L('Hearth in the west wall: campfire, deepslate-brick jambs, mantel', (X0 + 0.5, G + 1, K.HEARTH_Z + 0.5), 'left'),
               L('Dark-oak tables and benches', (5.5, G + 1, 6.5), 'left'),
               L(f'Into the cellar stair from here (y={G})', (K.LANDING_X + 0.5, G, SZ + 0.5), 'left'),
               L('Cellar stair down (opening, railing)', (down[1][0] + 0.5, down[1][1] + 1, SZ + 0.5), 'left'),
               L(f'Grass strip (x {UX0})', (UX0 + 0.5, G, 12.5), 'left'),
               L(f'Front lawn z {UZ0}..{Z0 - 1}', (UX0 + 1.5, G, UZ0 + 1.5), 'left'),
               L('Gravel lane (plot border)', (1, G, 0.5), 'left'),
               L('Front door', (K.DOOR_X + 0.5, G, Z0 + 0.5), 'right'),
               L('Path and lantern posts', (K.POSTS_LAMP[1][0] + 0.5, G + 3, K.POSTS_LAMP[1][1] + 0.5), 'right'),
               L('Bar stools', (K.BAR_X - 0.5, G + 1, 6.5), 'right'),
               L('Bar counter (stripped spruce): cake, brewing stand', (K.BAR_X + 0.5, G + 1, 7.5), 'right'),
               L('Back bar: barrels, brewing stand, cauldron, smoker', (K.BACKBAR_X + 0.5, G + 1, 8.5), 'right'),
               L('Gap behind the bar', (K.BAR_X + 0.5, G, K.BAR_Z[1] + 1.5), 'right'),
               L(f'Up flight: {K.UP_TREADS} spruce treads to the guest rooms', (K.UP_X - 0.5, G + 1, SZ + 0.5), 'right'),
               L(f'Grass strips: east (x {UX1}) and back (z {UZ1})', (UX1 + 0.5, G, UZ1 + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/tavern_plan_upper.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(FU - 1, FU + 1)), ruler_vfmt=zfmt,
           title=f'Upper floor plan (cut at y={FU + 2}): corridor, three guest rooms, stairwell', note=sub,
           labels=[
               L('Room A: bed, chest, candle', (4.5, FU + 1, 6), 'left'),
               L(f'Corridor, {K.CORRIDOR_Z[1] - K.CORRIDOR_Z[0] + 1} wide', (4.5, FU, 10.5), 'left'),
               L(f'Top of the up flight, landing y={FU}', (K.LANDING_X + 0.5, FU, SZ + 0.5), 'left'),
               L('Stairwell opening over the flights', (7.5, FU - 2, SZ + 0.5), 'right'),
               L(f'Jettied front wall z {ZF}', (X0 + 1.5, FU + 1, ZF + 0.5), 'left'),
               L('Room B', (7.5, FU + 1, 6.5), 'right'),
               L('Room C', (11.5, FU + 1, 5.5), 'right'),
               L('Room doors off the corridor (spruce)', (10.5, FU + 1, K.FRONT_WALL_Z + 0.5), 'right'),
               L('Corridor end over the low treads', (10.5, FU, SZ + 0.5), 'right'),
               L(f'Back wall z {ZB}, flush with the stone storey', (X1 + 0.5, FU + 1, ZB + 0.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    cam = iso('front-left', yaw=35, pitch=45)
    render(w, cam, f'{OUT}/tavern_cutaway_cellar.png', scale=SC_CUT, style=style,
           clip={'x': (X0, X1), 'z': (Z0 + 1, Z1), 'y': (FC - 1, FC + 2)},
           title=f'Cellar cut at y={FC + 3}: front wall, beams and everything above taken away', note=sub,
           labels=[
               L('Cellar stair down under the up flight', (down[1][0] + 0.5, down[1][1] + 1, SZ), 'left'),
               L('West wall rack, spruce-slab shelves', (4.5, FC + 2.5, 7), 'left'),
               L('Rack down the middle', (6.5, FC + 2.5, 8), 'left'),
               L('Front wall rack', (8.5, FC + 2.5, 6), 'right'),
               L('East wall rack', (11.5, FC + 2.5, 7), 'right'),
               L('Chests', (11.5, FC + 1, 10.5), 'right'),
               L(f'Smooth-stone floor y={FC - 1}, aisles round the racks', (K.LANDING_X + K.CELLAR_TREADS + 1.5, FC, SZ + 0.5), 'left'),
           ])
    render(w, iso('front-right', yaw=35, pitch=40), f'{OUT}/tavern_cutaway_ground.png', scale=SC_CUT, style=style,
           clip={'x': (X0 - 1, X1 - 1), 'z': (Z0 + 1, Z1), 'y': (G - 1, FU - 2)},
           title='Taproom: front and east walls and the upper storey taken away', note=sub,
           labels=[
               L('Hearth: campfire, deepslate-brick jambs, mantel', (X0 + 0.5, G + 1, K.HEARTH_Z + 0.5), 'left'),
               L('Tables, benches, candles', (5.5, G + 1.5, 6.5), 'left'),
               L('Railing round the cellar-stair opening', (6.5, G + 1, SZ - 0.5), 'left'),
               L('Lanterns hung from the ceiling', (5.5, FU - 1.5, 7.5), 'left'),
               L(f'Up flight to the guest rooms ({K.UP_TREADS} treads)', (up[3][0] + 0.5, up[3][1] + 1, SZ + 0.5), 'right'),
               L('Bar counter and stools: cake, brewing stand', (K.BAR_X + 0.5, G + 1.5, 7.5), 'right'),
               L('Back bar: barrels, brewing stand, cauldron, smoker', (K.BACKBAR_X + 0.5, G + 1, 8.5), 'right'),
           ])
    render(w, iso('front-left', yaw=35, pitch=45), f'{OUT}/tavern_cutaway_upper.png', scale=SC_CUT, style=style,
           clip={'x': (X0, X1), 'z': (ZF + 1, ZB), 'y': (FU - 1, FU)},
           title=f'Guest-room floor cut at y={FU + 1}: front wall, upper walls and roof taken away', note=sub,
           labels=[
               L('Room A: bed, chest, candle', (4.5, FU + 0.5, 5.5), 'left'),
               L('Top of the up flight', (K.LANDING_X + 0.5, FU, SZ + 0.5), 'left'),
               L('Corridor', (4.5, FU, 10.5), 'left'),
               L('Stairwell opening', (7.5, FU - 1, SZ + 0.5), 'right'),
               L('Room B', (7.5, FU + 0.5, 5.5), 'right'),
               L('Plastered partitions, spruce doors', (10.5, FU + 1, K.FRONT_WALL_Z + 0.5), 'right'),
               L('Room C', (11.5, FU + 0.5, 5.5), 'right'),
               L('Dark-oak posts and calcite plaster', (X1 + 1, FU + 0.5, ZF + 1.5), 'right'),
           ])
    # --- section through the stair strip -------------------------------------------------
    render(w, ortho('front'), f'{OUT}/tavern_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (SZ, SZ), 'x': clip_ctx['x'], 'y': (FC - 2, None)},
           title=f'Section through the stair strip (z {SZ}): the up flight over the cellar flight',
           note=(f'scissor stair: {K.UP_TREADS} spruce treads up from the taproom (y={G}) to the guest rooms (y={FU}); '
                 f'{K.CELLAR_TREADS} stone-brick treads down from the same landing cell to the cellar (y={FC}); '
                 f'{K.HEADROOM} clear rows over every tread'),
           labels=[
               L('Roof (cut)', (5.5, K.roof_y(SZ) + 0.5, SZ), 'left'),
               L(f'Guest-room floor, walking y={FU}', (10.5, FU, SZ), 'right'),
               L(f'Landing x={K.LANDING_X}: top of the up flight', (K.LANDING_X + 0.5, FU, SZ), 'left'),
               L(f'Landing x={K.LANDING_X}: top of the cellar flight, walking y={G}', (K.LANDING_X + 0.5, G, SZ), 'left'),
               L(f'Cellar, walking y={FC}', (K.LANDING_X + 0.5, FC + 1, SZ), 'left'),
               L(f'Top tread y={up[-1][1]}', (up[-1][0] + 0.5, up[-1][1] + 0.5, SZ), 'right'),
               L('Up flight (spruce stairs)', (up[3][0] + 0.5, up[3][1] + 0.5, SZ), 'right'),
               L('Plank stringer under the low end', (up[2][0] + 0.5, G + 0.5, SZ), 'right'),
               L('Cellar flight (stone-brick stairs) on a cobblestone fill', (down[2][0] + 0.5, down[2][1] + 0.5, SZ), 'right'),
               L('Cellar floor at the foot', (K.LANDING_X + K.CELLAR_TREADS + 1.5, FC - 0.5, SZ), 'right'),
               L('Up flight entered from the taproom here', (K.UP_X + 1.5, G, SZ), 'right'),
           ])


if __name__ == "__main__":
    main()
