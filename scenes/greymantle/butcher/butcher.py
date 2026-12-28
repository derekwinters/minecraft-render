"""Butcher (shop, smokehouse, cold store and yard): renders.

    python -m blockrender scenes/greymantle/butcher/butcher.py

    out/butcher_iso_front.png             iso from the front-right: the gabled shop front, the smokehouse and its chimney
    out/butcher_iso_rear.png              iso from the back-left: the walled yard, its gate, the woodpile, the trough
    out/butcher_front.png                 front elevation with rulers (in-game Y)
    out/butcher_plan_ground.png           ground plan of the whole plot: shop, smokehouse, yard, the stairs
    out/butcher_plan_loft.png             loft plan: the butcher's bed, chests, the stair opening
    out/butcher_plan_cellar.png           cold-store plan: the ice wall, meat over blue ice, barrels, chests
    out/butcher_cutaway_shop.png          the shop in 3D, loft, roof, front and west walls taken away
    out/butcher_cutaway_smokehouse.png    the smokehouse in 3D: the smoker on its hopper feed, the hearth, the racks
    out/butcher_cutaway_loft.png          the loft in 3D: the bed, the stair head, the hoist window
    out/butcher_cutaway_cellar.png        the cold store in 3D
    out/butcher_section.png               section at z 7 through the cellar, shop, loft, smokehouse and the hearth's flue
    out/butcher_section_smoker.png        side section at x 9 through the smoker's hopper feed
    out/butcher_vs_apothecary.png         the apothecary and the butcher side by side, same scale
                                          (left out with --no-compare, as the docs site renders it)

All dimensions are the named constants in butcher_kit.py (ESTIMATE / CHOSEN / COUNT / USER tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'apothecary'))

import butcher_kit as K                              # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC, SC_CMP = 50, 46, 70, 80, 52, 26   # ESTIMATE (view only): px per block
CMP_GAP = 4              # ESTIMATE (view only): blocks between the two plots in the comparison
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable 12 x 12
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
G, FL, FC = K.GROUND, K.F_LOFT, K.F_CELLAR
X0, X1, Z0, Z1 = K.X0, K.X1, K.Z0, K.Z1
HX0, HX1 = K.HX0, K.HX1
U0, U1 = K.USABLE
SX, SY, SZ = K.SMOKER
FX, FY, FZ = K.FIRE
up, down = info['up'], info['down']
(BFX, BFZ), (BHX, BHZ) = K.BED
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
grass = len(K.grass_cells(w))
foot = (f'ONE {K.PLOT} x {K.PLOT} plot (one chunk): everything above grade on the usable '
        f'{U1 - U0 + 1} x {U1 - U0 + 1} (x, z {U0}..{U1}) inside the {K.BORDER}-block gravel lane')
sub = (f'{foot}. Shop {X1 - X0 + 1} x {Z1 - Z0 + 1} (gable ridge y={K.RIDGE_Y}), smokehouse '
       f'{HX1 - HX0 + 1} x {Z1 - Z0 + 1} (hip ridge y={K.HIP_TOP}), chimney to y={K.CHIM_TOP}; shop y={G}, '
       f'loft y={FL}, cold store y={FC}; plot frame, design y = in-game Y; sizes ESTIMATE or CHOSEN except '
       'the plot rules')


def smoky(world):
    """Copy of the world with the render-only smoke puffs leaving the chimney
    top (the hearth's campfire, its puffs lifted to the stack's top)."""
    out = World()
    out.blocks = dict(world.blocks)
    b = world.get(FX, FY, FZ)
    out.put(FX, FY, FZ, b.name, **dict(b.props, smoke=K.SMOKE_PUFFS, smoke_lift=K.CHIM_TOP - FY + 0.1))
    return out


def plot_guides(y=G):
    """Dashed outlines at the pad's top: the plot edge (16 x 16) and the usable 12 x 12."""
    out = []
    for (a, b), rgb in (((0, K.PLOT), PLOT_RGB), ((U0, U1 + 1), USABLE_RGB)):
        pts = [(a, y, a), (b, y, a), (b, y, b), (a, y, b)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


def comparison():
    """The apothecary's plot and the butcher's on one ground, the apothecary
    on the left (both on the plot frame at walking level Y 93)."""
    import apothecary_kit as A
    aw, _ = A.build()
    out = World()
    dx = A.PLOT + CMP_GAP
    for p, b in aw.blocks.items():
        out.blocks[p] = b
    for (x, y, z), b in smoky(w).blocks.items():
        out.blocks[(x + dx, y, z)] = b
    return out, A, dx


def main():
    os.makedirs(OUT, exist_ok=True)
    ws = smoky(w)
    ground = {'y': (G - 1, None)}
    t0, t4 = up[0], up[-1]
    # --- iso from the front ----------------------------------------------------------
    render(ws, iso('front-right', yaw=35, pitch=26), f'{OUT}/butcher_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Butcher on one plot: from the front', note=sub,
           labels=[
               L(f'Front gable, 45-degree deepslate tiles, ridge y={K.RIDGE_Y}', (K.RIDGE_X, K.RIDGE_Y + 1, 4), 'left'),
               L('Hoist beam out of the gable, carcass on its chain', (K.HOIST[0] + 0.5, K.HOIST[1] - 1.5, Z0 - 0.5),
                 'left'),
               L('Loft window (the butcher\'s room)', (K.RIDGE_X + 0.5, FL + 0.5, Z0), 'left'),
               L('Stone-brick shop, diorite band at the loft floor', (X0, G + 3, Z0 + 1), 'left'),
               L('Pentice of tile slabs, hanging sign', (K.SIGN_X + 0.5, K.PENTICE_Y - 0.5, Z0 - 0.5), 'left'),
               L('Shop door', (K.DOOR_X + 0.5, G + 1, Z0), 'left'),
               L(f'Gravel lane: the {K.BORDER}-block plot border', (1, G, 1.5), 'left'),
               L('Chimney stack, smoke from the hearth fire', (FX + 0.5, K.CHIM_TOP + 1, FZ), 'right'),
               L(f'Smokehouse: rubble stone, hipped roof to y={K.HIP_TOP}', (HX1, G + 5, Z0 + 1), 'right'),
               L('Barred louvre slit', (K.SLIT[0] + 0.5, G + 3, Z0), 'right'),
               L('Sides of meat over the stall board', (K.FRONT_MEAT[1] + 0.5, G + 1.5, Z0 - 0.5), 'right'),
               L('Open shop window, dark-oak stall board', (K.WIN_X[0] + 1.5, G + 0.5, Z0 - 0.5), 'right'),
               L('Chimney breast outside the east wall', (K.STACK[1] + 1, G + 3, 7), 'right'),
               L(f'Plot edge: the pad, {K.PLOT} x {K.PLOT}', (K.PLOT, G - 0.5, 4), 'right'),
           ])
    # --- iso from the back -----------------------------------------------------------
    render(ws, iso('back-left', yaw=35, pitch=40), f'{OUT}/butcher_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Butcher: from the back, over the yard', note=sub,
           labels=[
               L('Chimney stack', (K.STACK[0] + 1, K.CHIM_TOP, 7), 'left'),
               L('Smokehouse back door into the yard', (K.BACK_DOOR[0] + 0.5, G + 1.5, Z1 + 1), 'left'),
               L('Hay bales (fodder)', (12.5, G + 1.5, 10.5), 'left'),
               L('Stone water trough', (11.5, G + 0.8, 12.5), 'left'),
               L('Lantern on the gate wall', (K.GATE_LAMP[0] + 0.5, K.GATE_LAMP[1] + 0.4, K.GATE_LAMP[2] + 0.5),
                 'left'),
               L(f'Double gate to the back lane (the way to the pens)', (K.GATE_X[0] + 1, G + 0.8, Z1 + 4.5), 'left'),
               L('Back gable: loft window', (K.RIDGE_X + 0.5, FL + 1, Z1 + 1), 'right'),
               L('Gable roof runs one block past the gable', (3, K.roof_y(3) + 0.5, K.ROOF_Z[1] + 1), 'right'),
               L('Woodpile: spruce logs, the fuel', (3.5, G + 2, 11), 'right'),
               L('Chopping block, cleaver in it', (K.YARD_CHOP[0] + 0.5, G + 1, K.YARD_CHOP[1] + 0.5), 'right'),
               L(f'Yard wall, {K.YARD_WALL_ROWS} high, on the usable edge', (3.5, G + 1.5, 13.5), 'right'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(ws, ortho('front'), f'{OUT}/butcher_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Butcher: front elevation (plot frame x 0..15)', note=sub,
           labels=[
               L(f'Ridge y={K.RIDGE_Y}', (K.RIDGE_X + 0.5, K.RIDGE_Y + 1, Z0 - 1), 'left'),
               L(f'Hoist beam y={K.HOIST[1]}', (K.HOIST[0], K.HOIST[1] + 0.5, Z0 - 1), 'left'),
               L(f'Eaves y={K.PLATE_Y}', (X0, K.PLATE_Y + 0.5, Z0 - 1), 'left'),
               L(f'Loft, walking y={FL}', (X0 + 1.5, FL + 0.5, Z0), 'left'),
               L(f'Pentice y={K.PENTICE_Y}', (X0 + 0.5, K.PENTICE_Y + 0.25, Z0 - 1), 'left'),
               L(f'Shop, walking y={G} (grass y={G - 1})', (K.DOOR_X + 0.5, G + 0.5, Z0 - 1), 'left'),
               L(f'Plot edge x 0 (lane x 0..{K.BORDER - 1})', (0, G - 0.5, 0), 'left'),
               L(f'Chimney top y={K.CHIM_TOP}', (FX + 1, K.CHIM_TOP + 1, Z0), 'right'),
               L(f'Hip ridge y={K.HIP_TOP}', (10.5, K.HIP_TOP + 1, Z0), 'right'),
               L(f'Smokehouse eaves y={K.PLATE_Y}', (HX0 + 1.5, K.PLATE_Y + 0.5, Z0), 'right'),
               L(f'Stall board y={G} (top slab)', (K.WIN_X[1] + 1, G + 1, Z0 - 1), 'right'),
               L(f'Plot edge x {K.PLOT}', (K.PLOT, G - 0.5, 0), 'right'),
           ])
    # --- plans -----------------------------------------------------------------------
    plan_clip = {'x': (-1, K.PLOT), 'z': (-1, K.PLOT)}
    render(w, ortho('top'), f'{OUT}/butcher_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, G + 2)), ruler_vfmt=zfmt, guides=plot_guides(G + 3),
           title=f'Ground plan (cut at y={G + 3}): the whole plot, shop, smokehouse and yard',
           note=sub,
           labels=[
               L('Shop door, path from the lane', (K.DOOR_X + 0.5, G, Z0 - 0.5), 'left'),
               L('Stall board under the open window', (K.WIN_X[0] + 0.5, G + 1, Z0 - 0.5), 'left'),
               L('Stair down to the cold store', (K.DOWN_X + 0.5, G - 1, K.DOWN_Z0 + 1.5), 'left'),
               L('Railing beside the cellar stair', (K.RAILING_X + 0.5, G + 1, 6.5), 'left'),
               L('Cutting bench, meat hung over it', (5.5, G + 1, K.BENCH[1] + 0.5), 'left'),
               L('Chopping blocks, a cleaver in each', (5.5, G + 1, 7.5), 'left'),
               L('Cleavers and a knife on the east wall', (X1 - 0.5, G + 3, 4.5), 'left'),
               L(f'Loft stair: {len(up)} treads up the back wall', (t0[0] - 2 + 0.5, G + 2, K.UP_Z + 0.5), 'left'),
               L('Woodpile', (3.5, G + 2, 11), 'left'),
               L('Chopping block', (K.YARD_CHOP[0] + 0.5, G + 1, K.YARD_CHOP[1] + 0.5), 'left'),
               L(f'Gravel lane ({K.BORDER}-block border)', (0.5, G, 8), 'left'),
               L('Output chest', (K.OUT_CHEST[0] + 0.5, G + 1, K.OUT_CHEST[2] + 0.5), 'right'),
               L('Smoker (job block) on its hopper feed', (SX + 0.5, G + 3, SZ + 0.5), 'right'),
               L('Fuel chest on the fuel hopper', (K.FUEL[0] + 0.5, G + 3, K.FUEL[2] + 0.5), 'right'),
               L('Doorway shop -> smokehouse', (K.SMOKE_DOOR[0] + 0.5, G, K.SMOKE_DOOR[1] + 0.5), 'right'),
               L('Hearth: campfire under the stone hood', (FX + 0.5, G + 1, FZ + 0.5), 'right'),
               L('Chimney breast', (K.STACK[1] + 0.5, G + 3, 6.5), 'right'),
               L('Back door', (K.BACK_DOOR[0] + 0.5, G, K.BACK_DOOR[1] + 0.5), 'right'),
               L('Hay bales', (11.5, G + 1, 10.5), 'right'),
               L('Water trough', (11.5, G + 1, 12.5), 'right'),
               L('Double gate to the back lane', (K.GATE_X[1] + 0.5, G + 1, Z1 + 4.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/butcher_plan_loft.png', scale=SC_PLAN * 1.3, ruler=True, grid=True,
           style=style, clip={'x': (X0, X1), 'z': (Z0, Z1), 'y': (FL - 1, FL + 1)}, ruler_vfmt=zfmt,
           title=f'Loft plan (cut at y={FL + 2}): the butcher\'s room', note=sub,
           labels=[
               L('Chest and barrel', (K.INSIDE_X[0] + 1, FL + 1, K.INSIDE_Z[0] + 0.5), 'left'),
               L('Head of the loft stair', (t4[0] + 0.5, t4[1] + 1, t4[2] + 0.5), 'left'),
               L('Front gable window', (K.RIDGE_X + 0.5, FL + 1, Z0 + 0.5), 'right'),
               L('The butcher\'s bed (the only one)', (BFX + 0.5, FL + 0.6, BFZ), 'right'),
               L('Railing round the stair opening (open below)', (5.5, FL + 1, K.UP_Z - 0.5), 'right'),
               L('Chest beside the opening', (K.UP_X + 0.5, FL + 1, K.UP_Z + 0.5), 'right'),
               L('Back gable window', (K.RIDGE_X + 0.5, FL + 1, Z1 + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/butcher_plan_cellar.png', scale=SC_PLAN * 1.3, ruler=True, grid=True,
           style=style, clip={'x': (X0, X1), 'z': (Z0, Z1), 'y': (FC - 1, G - 2)}, ruler_vfmt=zfmt,
           title=f'Cold store plan (cut at y={G - 1}): the cellar under the shop', note=sub,
           labels=[
               L('Chest in the nook beside the stair', (K.DOWN_X + 0.5, FC + 1, K.INSIDE_Z[0] + 0.5), 'left'),
               L('Cellar stair (down from the shop)', (K.DOWN_X + 0.5, FC + 1, 6.5), 'left'),
               L('Foot of the stair', (K.CELLAR_LANDING[0] + 0.5, FC - 1, K.CELLAR_LANDING[2] + 0.5), 'left'),
               L('Barrels and a chest along the back wall', (6, FC + 1, K.INSIDE_Z[1] + 0.5), 'right'),
               L('Meat on chains over a blue-ice floor', (6.5, FC + 2, 6.5), 'right'),
               L('Wall of packed ice', (K.ICE_X + 0.5, FC + 2, 4.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    shop_w = World()                                  # the meat over the bench (and its chains) taken off
    shop_w.blocks = {p: b for p, b in w.blocks.items()
                     if not (p[2] == K.BENCH[1] and p[1] >= G + 2 and X0 < p[0] < X1)}
    render(shop_w, iso('front-left', yaw=35, pitch=55), f'{OUT}/butcher_cutaway_shop.png', scale=SC_CUT,
           style=style, clip={'x': (X0 + 1, X1), 'z': (Z0 + 1, Z1 + 1), 'y': (G - 1, FL - 2)},
           title='The shop: loft, roof, front and west walls and the meat over the bench taken away', note=sub,
           labels=[
               L('Top of the cellar stair (railing beside it)', (K.DOWN_X + 0.5, G, K.DOWN_Z0 + 0.5), 'left'),
               L('Cutting bench (meat hangs over it), a chicken on it', (5.5, G + 0.5, K.BENCH[1] + 0.5), 'left'),
               L('Chopping blocks, a cleaver in each', (5.5, G + 1, 7.5), 'left'),
               L('Barrels under the loft stair', (4.5, G + 1, K.UP_Z + 0.5), 'left'),
               L('Loft stair along the back wall', (t4[0] + 1.5, t4[1], K.UP_Z + 0.5), 'left'),
               L('Behind the open window', (K.WIN_X[1] + 0.5, G, Z0 + 1.5), 'right'),
               L('Cleavers and a knife in frames', (X1 - 0.5, G + 2.5, 5), 'right'),
               L('Doorway into the smokehouse', (K.SMOKE_DOOR[0], G + 1, K.SMOKE_DOOR[1] + 0.5), 'right'),
               L('First tread', (t0[0] + 0.5, t0[1] + 0.5, t0[2] + 0.5), 'right'),
           ])
    rz = K.RACKS[0][0]
    smoke_w = World()                                 # the front rack's meat and chains taken off
    smoke_w.blocks = {p: b for p, b in w.blocks.items()
                      if not (p[2] == rz and p[1] >= K.RACK_Y - 2 and HX0 < p[0] < HX1)}
    render(smoke_w, iso('front-right', yaw=35, pitch=48), f'{OUT}/butcher_cutaway_smokehouse.png', scale=SC_CUT,
           style=style, clip={'x': (HX0, HX1 - 1), 'z': (Z0 + 1, Z1), 'y': (G - 1, K.RACK_Y - 1)},
           title='The smokehouse: roof, rack beams, front and east walls and the front rack\'s meat taken away',
           note=sub,
           labels=[
               L('Input chest (raw meat)', (SX + 0.5, SY + 2.5, SZ + 0.5), 'left'),
               L('Hopper pointing DOWN into the smoker top', (SX + 0.5, SY + 1.5, SZ + 0.5), 'left'),
               L('Smoker: the butcher\'s job block, lit', (SX + 1, SY + 0.5, SZ + 0.5), 'left'),
               L('Hopper under it into the output chest', (SX + 1, G + 0.5, SZ + 0.5), 'left'),
               L('Output chest', (K.OUT_CHEST[0] + 1, G + 0.5, K.OUT_CHEST[2] + 0.5), 'left'),
               L('Fuel chest on a hopper into the smoker\'s side', (K.FUEL[0] + 1, K.FUEL[1] + 1.5,
                                                                    K.FUEL[2] + 0.5), 'right'),
               L('Meat on chains from the back curing rack', (9.5, K.RACK_Y - 2, 8.5), 'right'),
               L('Stone hood; the firebox behind it in the east wall', (K.STACK[0] + 1, K.HOOD_Y + 0.5, 6.5),
                 'right'),
           ])
    render(w, iso('front-right', yaw=35, pitch=40), f'{OUT}/butcher_cutaway_loft.png', scale=SC_CUT,
           style=style, clip={'x': (X0, X1 - 1), 'z': (Z0 + 1, Z1), 'y': (FL - 1, K.PLATE_Y - 1)},
           title='The loft: roof, front and east walls taken away', note=sub,
           labels=[
               L('Chest', (K.INSIDE_X[0] + 0.5, FL + 0.5, K.INSIDE_Z[0] + 0.5), 'left'),
               L('Barrel', (K.INSIDE_X[0] + 1.5, FL + 0.5, K.INSIDE_Z[0] + 0.5), 'left'),
               L('Head of the loft stair', (t4[0] + 0.5, t4[1] + 0.5, t4[2] + 0.5), 'left'),
               L('Back gable window', (K.RIDGE_X + 0.5, FL + 1, Z1), 'left'),
               L('The butcher\'s bed, head to the front gable', (BFX + 0.5, FL + 0.5, BFZ + 0.5), 'right'),
               L('Railing round the stair opening', (5.5, FL + 0.5, K.UP_Z - 0.5), 'right'),
               L('Chest beside the opening', (K.UP_X + 0.5, FL + 0.5, K.UP_Z + 0.5), 'right'),
           ])
    render(w, iso('front-left', yaw=35, pitch=40), f'{OUT}/butcher_cutaway_cellar.png', scale=SC_CUT,
           style=style, clip={'x': (X0 + 1, X1), 'z': (Z0 + 1, Z1), 'y': (FC - 1, G - 2)},
           title='The cold store: shop floor, front and west walls taken away', note=sub,
           labels=[
               L('Chest in the nook', (K.DOWN_X + 0.5, FC + 0.5, K.INSIDE_Z[0] + 0.5), 'left'),
               L('Cellar stair down from the shop', (K.DOWN_X + 0.5, G - 2, K.DOWN_Z0 + 0.5), 'left'),
               L('Foot of the stair', (K.CELLAR_LANDING[0] + 0.5, FC, K.CELLAR_LANDING[2] + 0.5), 'left'),
               L('Barrels and a chest along the back wall', (5.5, FC + 1.5, K.INSIDE_Z[1] + 0.5), 'left'),
               L('Soul lantern', (4.5, G - 2, 6.5), 'left'),
               L('Meat on chains', (5.5, FC + 1.5, 5.5), 'right'),
               L('Blue ice floor under the meat', (5.3, FC, 5.2), 'right'),
               L('Wall of packed ice', (K.ICE_X + 0.5, FC + 2, 4.5), 'right'),
           ])
    # --- sections --------------------------------------------------------------------
    render(ws, ortho('front'), f'{OUT}/butcher_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-1, K.PLOT), 'z': (FZ, K.PLOT), 'y': (FC - 2, None)},
           title=f'Section at z={FZ} through the cellar stair, the shop, the loft and the hearth (looking into the plot)',
           note=(f'cold store y={FC}, shop y={G}, loft y={FL}, gable ridge y={K.RIDGE_Y}; smokehouse one room y={G}..'
                 f'{K.SMOKE_TOP}, hip ridge y={K.HIP_TOP}; the flue runs from the hearth to the chimney top y='
                 f'{K.CHIM_TOP}; {foot}'),
           labels=[
               L(f'Gable roof, ridge y={K.RIDGE_Y}', (K.RIDGE_X + 0.5, K.RIDGE_Y + 0.5, FZ), 'left'),
               L(f'Loft, walking y={FL}', (3.5, FL + 0.5, FZ), 'left'),
               L(f'Shop, walking y={G}', (4.5, G + 0.5, FZ), 'left'),
               L('Cellar stair', (K.DOWN_X + 0.5, FC + 0.5, FZ), 'left'),
               L(f'Cold store, walking y={FC}', (5.5, FC - 0.3, FZ), 'left'),
               L('Smoke leaving the stack', (FX + 0.5, K.CHIM_TOP + 2, FZ), 'right'),
               L('Flue, open to the sky', (FX + 0.5, K.CHIM_TOP - 3, FZ), 'right'),
               L(f'Curing rack y={K.RACK_Y}, meat under it', (10.5, K.RACK_Y - 0.5, FZ), 'right'),
               L('Stone hood', (K.STACK[0] + 0.5, K.HOOD_Y + 0.5, FZ), 'right'),
               L('Campfire on a hay bale (signal fire)', (FX + 0.5, G, FZ), 'right'),
               L('Chimney breast outside the wall', (K.STACK[1] + 0.5, G + 4, FZ), 'right'),
           ])
    sec_clip = {'x': (SX, SX), 'y': (G - 1, K.RACK_Y), 'z': (Z0, Z1)}
    render(w, ortho('right'), f'{OUT}/butcher_section_smoker.png', scale=SC_SEC * 2, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=sec_clip,
           title=f'Side section at x={SX} through the smoker\'s hopper feed (looking west)',
           note=('Hoppers pull from the container above and push out of their spout: the top hopper feeds the '
                 'smoker\'s input, the side hopper its fuel, the hopper under it takes the cooked food out into '
                 f'the output chest. The smoker is the butcher\'s job block, the only one. {foot}'),
           labels=[
               L('Input chest: raw meat', (SX + 0.5, SY + 2.5, SZ + 0.5), 'left'),
               L('Hopper pointing DOWN = input (top)', (SX + 0.5, SY + 1.5, SZ + 0.5), 'left'),
               L(f'Smoker at y={SY}, raised one', (SX + 0.5, SY + 0.5, SZ + 0.5), 'left'),
               L('Hopper under it pulls the output ...', (SX + 0.5, G + 0.75, SZ + 0.5), 'left'),
               L('... into the output chest', (SX + 0.5, G + 0.25, K.OUT_CHEST[2] + 0.5), 'left'),
               L('Curing rack beam', (SX + 0.5, K.RACK_Y + 0.5, 5.5), 'left'),
               L('Fuel chest', (SX + 0.5, K.FUEL[1] + 1.5, K.FUEL[2] + 0.5), 'right'),
               L('Hopper into the smoker side = fuel', (SX + 0.5, K.FUEL[1] + 0.5, K.FUEL[2] + 0.5), 'right'),
               L('Stone plinth (not a hopper)', (SX + 0.5, G + 0.5, K.FUEL[2] + 0.5), 'right'),
               L('Meat on the second rack', (SX + 0.5, K.RACK_Y - 1.5, 8.5), 'right'),
           ])
    # --- the apothecary beside the butcher -------------------------------------------
    if '--no-compare' in sys.argv[1:]:
        return
    cw, A, dx = comparison()
    render(cw, iso('front-right', yaw=35, pitch=26), f'{OUT}/butcher_vs_apothecary.png', scale=SC_CMP,
           style=style, clip={'y': (G - 1, None)},
           title='The butcher beside the apothecary, same scale, each on one plot',
           note=('left: the apothecary (round kiln with a steep cone and cowl, a low hipped rubble range); '
                 f'right: the butcher (a front-gabled stone shop with a loft, a hipped rubble smokehouse with a '
                 f'chimney to y={K.CHIM_TOP}, a walled yard), both on {K.PLOT} x {K.PLOT} plots with the lane border'),
           labels=[
               L('Apothecary: kiln cone and cowl', (A.KX, A.CONE_TOP, A.KZ - 1), 'left'),
               L('Apothecary: low hipped range', (5, A.CEIL_Y + 1, 3), 'left'),
               L('Apothecary: one plot', (0, G - 1, 4), 'left'),
               L('Butcher: front gable and hoist beam', (K.RIDGE_X + dx, K.RIDGE_Y, Z0), 'right'),
               L('Butcher: smokehouse chimney', (FX + dx + 1, K.CHIM_TOP + 1, FZ - 1), 'right'),
               L('Butcher: walled yard', (dx + 14, G + 1.5, 12), 'right'),
               L(f'Butcher: one plot, lane border', (dx + K.PLOT, G - 1, 3), 'right'),
           ])


if __name__ == "__main__":
    main()
