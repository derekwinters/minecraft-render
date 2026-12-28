"""Apothecary (oast house): renders.

    python -m blockrender scenes/greymantle/apothecary/apothecary.py

    out/apothecary_iso_front.png          iso from the front-right: the round kiln and its cone beside the low hipped range
    out/apothecary_iso_rear.png           iso from the back-left: the herb garden and the grass behind the kiln
    out/apothecary_front.png              front elevation with rulers (in-game Y)
    out/apothecary_plan_ground.png        ground plan of the whole plot: shop, the cleric's corner, the stillroom, garden, lawns
    out/apothecary_plan_drying.png        kiln drying floor plan: slats, the copper grate, barrels, the stair head
    out/apothecary_plan_garden.png        garden plan: cold frame, berries, wart, the grass round the kiln
    out/apothecary_cutaway_shop.png       the shop range in 3D, roof, front and west walls taken away
    out/apothecary_cutaway_cleric.png     close view of the cleric's alcove: bed beside the brewing stand
    out/apothecary_cutaway_stillroom.png  the kiln stillroom in 3D: fire pit, cauldrons, copper still, stair
    out/apothecary_cutaway_drying.png     the kiln drying floor in 3D: slats, herb beams, cobwebs
    out/apothecary_section.png            section through the kiln at z 10, looking into the build
    out/apothecary_vs_tavern.png          the tavern and the apothecary side by side, same scale
                                          (left out with --no-compare, as the docs site renders it)

All dimensions are the named constants in apothecary_kit.py (ESTIMATE / COUNT / USER tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tavern'))

import apothecary_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC, SC_CMP = 50, 46, 70, 80, 52, 26   # ESTIMATE (view only): px per block
CMP_GAP = 4              # ESTIMATE (view only): blocks between the two sites in the comparison
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable 12 x 12
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
G, FD = K.GROUND, K.F_DRY
X0, X1, Z0, Z1 = K.X0, K.X1, K.Z0, K.Z1
KX, KZ = K.KX, K.KZ
BX, BZ = K.BREW
CZ = K.COUNTER_Z
U0, U1 = K.USABLE
fl = info['flight']
yfmt = lambda y: f'y{y}'                          # design y == in-game Y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
grass = len(K.grass_cells(w))
foot = (f'ONE {K.PLOT} x {K.PLOT} plot (one chunk): everything above grade on the usable '
        f'{U1 - U0 + 1} x {U1 - U0 + 1} (x, z {U0}..{U1}) inside the {K.BORDER}-block gravel lane; '
        f'{grass} of its {(U1 - U0 + 1) ** 2} cells left as open grass')
sub = (f'{foot}. Range {X1 - X0 + 1} x {Z1 - Z0 + 1}, low hipped roof (top y={K.RIDGE_TOP:g}); kiln drum 7 wide, '
       f'stillroom y={G}, drying floor y={FD}, cone to y={K.CONE_TOP}, cowl to y={K.COWL_CAP}; plot frame, '
       'design y = in-game Y; sizes ESTIMATE except the plot rules')
# plan views only: plant sprites vanish seen from straight above, so the plans draw
# each plant as a flat carpet of its colour (as food_farm.py's plan_world does)
STAND_IN = {'nether_wart': 'red_carpet', 'sweet_berry_bush': 'green_carpet', 'red_mushroom': 'red_carpet',
            'brown_mushroom': 'yellow_carpet', 'allium': 'purple_carpet', 'azure_bluet': 'white_carpet',
            'cornflower': 'blue_carpet', 'lily_of_the_valley': 'white_carpet', 'oxeye_daisy': 'white_carpet'}


def plot_guides(y=G):
    """Dashed outlines at the pad's top: the plot edge (16 x 16) and the usable 12 x 12."""
    out = []
    for (a, b), rgb in (((0, K.PLOT), PLOT_RGB), ((U0, U1 + 1), USABLE_RGB)):
        pts = [(a, y, a), (b, y, a), (b, y, b), (a, y, b)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


def plan_world(world, drop=()):
    """Copy of the world for the plans: plants as flat stand-in carpets
    (glass lids in `drop` taken off so the beds show)."""
    out = World()
    out.blocks = dict(world.blocks)
    for (x, y, z), b in world.blocks.items():
        if b.name in STAND_IN and not (X0 <= x <= X1 and Z0 - 1 <= z <= Z1):
            out.put(x, y, z, STAND_IN[b.name])
        if b.name in drop and y == G + 1 and z > Z1:
            out.remove(x, y, z)
    return out


def drum_cut(y0, y1):
    """The kiln alone between y0 and y1, the front-west half of its wall
    and the corbels on it (facing a front-left camera) taken away."""
    wall = K.ring(K.DRUM)
    out = World()
    for (x, y, z), b in w.blocks.items():
        front = (x - KX) + (z - KZ) <= 0
        corbel = b.name.endswith('_stairs') and b.get('half') == 'top'
        if (x, z) in K.DRUM and y0 <= y <= y1 and not (front and y >= G and ((x, z) in wall or corbel)):
            out.blocks[(x, y, z)] = b
    return out


def comparison():
    """The tavern and the apothecary's plot on one ground, the tavern on the
    left (the apothecary lowered to the tavern's ground level)."""
    import tavern_kit as T
    tw, _ = T.build()
    out = World()
    dx = T.SITE_X1 - K.SITE_X0 + 1 + CMP_GAP
    dy = T.GROUND - G
    for p, b in tw.blocks.items():
        out.blocks[p] = b
    for (x, y, z), b in w.blocks.items():
        out.blocks[(x + dx, y + dy, z)] = b
    return out, T, dx, dy


def main():
    os.makedirs(OUT, exist_ok=True)
    t0, t1, t2, t3, t4 = fl
    ground = {'y': (G - 1, None)}
    # --- iso from the front ----------------------------------------------------------
    render(w, iso('front-right', yaw=35, pitch=26), f'{OUT}/apothecary_iso_front.png', scale=SC_ISO, style=style,
           clip=ground, title='Apothecary (oast house) on one plot: from the front',
           note=sub,
           labels=[
               L('Low hipped roof: deepslate-tile slabs, no gable', (5, K.CEIL_Y + 1.2, 4), 'left'),
               L('Rubble-stone range, polished-andesite quoins', (X0, G + 2, Z0), 'left'),
               L('Stone door hood, hanging sign, pots', (K.HOOD_X[0] + 0.5, K.HOOD_Y + 0.5, Z0 - 0.5), 'left'),
               L('Soul lantern under the eaves', (K.LEDGE_X[0] + 0.5, K.CEIL_Y - 0.5, Z0 - 0.5), 'left'),
               L(f'Gravel lane: the {K.BORDER}-block plot border', (1, G, 1.5), 'left'),
               L(f'Grass strip under the eaves (usable edge z {U0})', (3.5, G, U0 + 0.5), 'left'),
               L('Calcite oast cowl, vent to the east, spruce vane', (KX - 0.5, K.COWL_Y + 1, KZ - 1), 'right'),
               L(f'Steep cone of deepslate tiles to y={K.CONE_TOP}', (KX + 1, K.CONE_TOP - 3, KZ - 1.5), 'right'),
               L('Round kiln drum, 7 wide, two storeys', (KX + 3, G + 4, KZ - 1), 'right'),
               L('Purple-glass oculus (drying floor)', (KX + 4, K.OCULUS_Y + 0.5, KZ + 0.5), 'right'),
               L('Copper still pipe out through the wall', (K.DRIP[0] + 0.5, K.PIPE_Y + 0.5, K.DRIP[2] + 0.5),
                 'right'),
               L('Front lawn: soul lantern on a post', (K.LAMP[0] + 0.5, G + 2.5, K.LAMP[1] + 0.5), 'right'),
               L(f'Plot edge: the pad, {K.PLOT} x {K.PLOT}', (K.PLOT, G - 0.5, 4), 'right'),
           ])
    # --- iso from the back -----------------------------------------------------------
    render(w, iso('back-left', yaw=35, pitch=52), f'{OUT}/apothecary_iso_rear.png', scale=SC_ISO, style=style,
           clip=ground, title='Apothecary: from the back, over the herb garden', note=sub,
           labels=[
               L('Kiln: cone and cowl', (KX - 1, K.CONE_TOP - 2, KZ + 1), 'left'),
               L('Slit windows: stillroom and drying floor', (KX + 0.5, FD + 2, KZ + 4), 'left'),
               L('Grass behind the kiln, flowers', (11.5, G, 13.5), 'left'),
               L('Rain cauldron and composter', (K.RAIN[0] + 0.5, G + 1, K.RAIN[1] + 0.5), 'left'),
               L(f'Gravel lane round the plot edge', (8, G, K.PLOT - 0.5), 'left'),
               L('Hipped roof: the range from behind', (5, K.CEIL_Y + 1, Z1), 'right'),
               L('Glass cold frame: mushrooms on podzol under it', (3.5, G + 2, K.FRAME[3] + 0.5), 'right'),
               L('Sweet berry bushes', (3.5, G + 0.6, 10.5), 'right'),
               L('Nether wart on soul sand', (3, G + 0.5, 12.5), 'right'),
               L(f'Garden wall, {K.GARDEN_WALL_ROWS} high, on the usable edge', (4.5, G + 1.5, K.GARDEN_Z1 + 0.5),
                 'right'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/apothecary_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip=ground,
           title='Apothecary: front elevation (plot frame x 0..15)', note=sub,
           labels=[
               L(f'Range roof top y={K.RIDGE_TOP:g}', (6.5, K.RIDGE_TOP, 5), 'left'),
               L(f'Eaves y={K.CEIL_Y} (slab)', (U0 + 0.2, K.CEIL_Y + 0.25, U0), 'left'),
               L(f'Door hood y={K.HOOD_Y}', (K.HOOD_X[0] + 0.5, K.HOOD_Y + 0.25, Z0 - 1), 'left'),
               L(f'Shop, walking y={G} (grass y={G - 1})', (X0 + 1.5, G + 0.5, Z0), 'left'),
               L(f'Plot edge x 0 (lane x 0..{K.BORDER - 1})', (0, G - 0.5, 0), 'left'),
               L(f'Vane y={K.COWL_CAP + 1}..{K.COWL_CAP + K.VANE_ROWS}', (KX + 0.5, K.COWL_CAP + 1.5, KZ), 'right'),
               L(f'Cowl y={K.COWL_Y}..{K.COWL_CAP}', (KX + 1.5, K.COWL_Y + 1, KZ - 1), 'right'),
               L(f'Cone y={K.CONE_Y0}..{K.CONE_TOP}', (KX + 2, K.CONE_Y0 + 2, KZ - 2), 'right'),
               L(f'Drum top y={K.DRUM_TOP}', (KX + 3.5, K.DRUM_TOP + 0.5, KZ), 'right'),
               L(f'Drying floor, walking y={FD}', (KX + 3.5, FD - 0.5, KZ), 'right'),
               L(f'Stillroom, walking y={G}', (KX + 3.5, G + 1, KZ), 'right'),
               L(f'Plot edge x {K.PLOT}', (K.PLOT, G - 0.5, 0), 'right'),
           ])
    # --- plans -----------------------------------------------------------------------
    plan_clip = {'x': (-1, K.PLOT), 'z': (-1, K.PLOT)}
    render(plan_world(w), ortho('top'), f'{OUT}/apothecary_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(plan_clip, y=(G - 1, G + 1)), ruler_vfmt=zfmt, guides=plot_guides(G + 2),
           title=f'Ground plan (cut at y={G + 2}): the whole plot, the shop, the cleric\'s corner, the stillroom',
           note=sub,
           labels=[
               L('Cleric\'s bed', (K.BED_X + 0.5, G + 0.5, K.BED_Z[0] + 0.5), 'left'),
               L('Brewing stand (job block) beside the bed\'s head', (BX + 0.5, G + 0.5, BZ + 0.5), 'left'),
               L('Stone arch over the cleric\'s corner', (K.ALCOVE_X[0] + 1, K.ARCH_Y, K.ARCH_Z + 0.5), 'left'),
               L('Shop door, hood, path from the lane', (K.DOOR_X + 0.5, G, Z0 - 0.5), 'left'),
               L('Herb garden: cold frame, berries, wart', (3.5, G + 1, 10.5), 'left'),
               L('Back door to the garden', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'left'),
               L(f'Gravel lane ({K.BORDER}-block border)', (0.5, G, 8), 'left'),
               L('Display ledge in the window', (K.LEDGE_X[0] + 0.5, G + 0.5, Z0 + 1.5), 'right'),
               L('Counter; potion shelves in the east wall', (K.COUNTER_X[0] + 0.5, G + 1, CZ + 0.5), 'right'),
               L('Doorway into the kiln', (K.KILN_DOOR[0] + 0.5, G, K.KILN_DOOR[1] + 0.5), 'right'),
               L(f'Curved stair: {len(fl)} treads round the wall', (t2[0] + 0.5, t2[1] + 1, t2[2] + 0.5), 'right'),
               L('Sunken campfire ringed by four cauldrons', (KX + 0.5, G, KZ + 0.5), 'right'),
               L('Copper still (under the stair head)', (KX + K.STILL[0] + 0.5, G + 2, KZ + K.STILL[1] + 0.5),
                 'right'),
               L('Drip cauldron under the still pipe', (K.DRIP[0] + 0.5, G + 1, K.DRIP[2] + 0.5), 'right'),
               L('Front lawn, soul lantern post', (K.LAMP[0] + 0.5, G + 2, K.LAMP[1] + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/apothecary_plan_drying.png', scale=SC_PLAN * 1.3, ruler=True, grid=True,
           style=style, clip={'x': (KX - 3, KX + 3), 'z': (KZ - 3, KZ + 3), 'y': (FD - 1, FD + 1)},
           ruler_vfmt=zfmt,
           title=f'Kiln drying floor plan (cut at y={FD + 2}, under the herb beams)', note=sub,
           labels=[
               L('Barrels of dried herbs', (KX - 1.5, FD + 1, KZ + 0.5), 'left'),
               L('Chest', (KX - 0.5, FD + 1, KZ + 2.5), 'left'),
               L('Slats: spruce trapdoors and slabs, alternate rows', (KX - 0.5, FD - 0.1, KZ + 1.5), 'left'),
               L('Railing round the stair opening', (KX + 0.5, FD + 1, KZ - 1.5), 'left'),
               L('Copper grate over the fire pit (heat rises)', (KX + 0.5, FD, KZ + 0.5), 'right'),
               L('Purple-glass oculus in the east wall', (KX + 3.5, K.OCULUS_Y - 1, KZ + 0.5), 'right'),
               L('Head of the curved stair', (t4[0] + 0.5, t4[1] + 1, t4[2] + 0.5), 'right'),
               L('Stair opening', (t2[0] + 0.5, FD - 1, t2[2] + 0.5), 'right'),
           ])
    render(plan_world(w, drop=('glass',)), ortho('top'), f'{OUT}/apothecary_plan_garden.png', scale=SC_PLAN * 1.2,
           ruler=True, grid=True, style=style,
           clip={'x': (-1, K.PLOT), 'z': (Z1 - 1, K.PLOT), 'y': (G - 1, G + 1)}, ruler_vfmt=zfmt,
           title=f'Garden plan (cut at y={G + 2}): the herb garden and the grass round the kiln',
           note=sub + '; plants drawn as flat carpets of their colour; cold-frame lid taken off',
           labels=[
               L('Cold frame: mushrooms on podzol', (3.5, G + 0.5, 8.5), 'left'),
               L('Sweet berry bushes', (3.5, G + 0.5, 10.5), 'left'),
               L('Nether wart on soul sand', (3.5, G + 0.5, 12), 'left'),
               L(f'Garden wall ({K.GARDEN_WALL_ROWS} high) on the usable edge', (U0 + 0.5, G + 1.5, 12.5), 'left'),
               L('Back door', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'left'),
               L('Path', (K.GARDEN_PATH_X + 0.5, G - 0.5, 9.5), 'left'),
               L('Composter', (K.COMPOSTER[0] + 0.5, G + 1, K.COMPOSTER[1] + 0.5), 'left'),
               L('Rain cauldron', (K.RAIN[0] + 0.5, G + 1, K.RAIN[1] + 0.5), 'right'),
               L('Kiln drum', (KX + 0.5, G + 1, KZ + 0.5), 'right'),
               L('Grass and flowers at the kiln\'s foot', (12.5, G, 12.5), 'right'),
               L('Drip cauldron', (K.DRIP[0] + 0.5, G + 1, K.DRIP[2] + 0.5), 'right'),
               L('Grass east of the kiln', (13.5, G, 8.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    shop_w = World()                                  # the arch's header taken away too
    shop_w.blocks = {p: b for p, b in w.blocks.items()
                     if not (K.ALCOVE_X[0] <= p[0] <= K.ALCOVE_X[1] and p[2] == K.ARCH_Z and p[1] > K.ARCH_Y)}
    render(shop_w, iso('front-left', yaw=35, pitch=55), f'{OUT}/apothecary_cutaway_shop.png', scale=SC_CUT,
           style=style, clip={'x': (X0 + 1, X1), 'z': (Z0 + 1, Z1), 'y': (G - 1, K.CEIL_Y - 1)},
           title='The shop range: roof, front and west walls taken away', note=sub,
           labels=[
               L('Cleric\'s bed', (K.BED_X + 0.5, G + 0.6, K.BED_Z[0] + 0.5), 'left'),
               L('Brewing stand beside the bed\'s head', (BX + 0.5, G + 0.5, BZ + 0.5), 'left'),
               L('Stone arch (header taken off), candle over the bed', (K.ALCOVE_X[0] + 0.5, K.ARCH_Y + 0.5,
                                                                         K.ARCH_Z + 0.5), 'left'),
               L('Back door to the garden', (K.BACK_DOOR_X + 0.5, G + 1.5, Z1), 'left'),
               L('Potion shelves set into the back wall', (K.NICHE[0] + 0.5, G + 1.5, K.NICHE[1]), 'left'),
               L('Lantern and herbs from the ceiling', (K.DOOR_X + 0.5, K.CEIL_Y - 0.5, CZ + 0.5), 'left'),
               L('Display ledge, potions in item frames', (K.LEDGE_X[0] + 0.5, G + 1, Z0 + 1.5), 'right'),
               L('Counter (polished andesite), candle', (K.COUNTER_X[0] + 0.5, G + 1, CZ + 0.5), 'right'),
               L('Potion shelves set into the east wall', (X1, G + 1.5, 6), 'right'),
               L('Doorway into the kiln', (K.KILN_DOOR[0] + 0.5, G + 1, K.KILN_DOOR[1]), 'right'),
           ])
    render(w, iso('back-right', yaw=35, pitch=32), f'{OUT}/apothecary_cutaway_cleric.png', scale=SC_CUT * 1.8,
           style=style, clip={'x': (X0, K.ALCOVE_X[1] + 1), 'z': (K.ARCH_Z, Z1 - 1), 'y': (G - 1, K.CEIL_Y - 1)},
           title='The cleric\'s corner seen from the back: one bed beside the one brewing stand, under a stone arch',
           note=sub,
           labels=[
               L('Bed: the cleric sleeps here', (K.BED_X + 0.5, G + 0.6, K.BED_Z[0] + 0.5), 'left'),
               L('Candle on a stone bracket', (K.CANDLE[0] + 0.5, K.CANDLE[1] + 0.3, K.CANDLE[2] + 0.5), 'left'),
               L('Brewing stand: the job block, touching the bed\'s head', (BX + 0.5, G + 0.8, BZ + 0.5), 'right'),
               L('Stone arch (upside-down stairs) across the front', (K.ALCOVE_X[1] + 0.5, K.ARCH_Y + 0.5,
                                                                       K.ARCH_Z + 0.5), 'right'),
           ])
    render(drum_cut(G - 1, FD - 2), iso('front-left', yaw=35, pitch=40), f'{OUT}/apothecary_cutaway_stillroom.png',
           scale=SC_CUT, style=style,
           title='Kiln stillroom: drying floor and the front-west half of the drum taken away', note=sub,
           labels=[
               L('Doorway from the shop', (K.KILN_DOOR[0] + 0.5, G + 0.5, K.KILN_DOOR[1] + 1), 'left'),
               L('Sunken campfire: the fire pit', (KX + 0.5, G, KZ + 0.5), 'left'),
               L('Four cauldrons ringed round the fire', (KX - 0.5, G + 1, KZ + 0.5), 'left'),
               L('Herbs hung from the slats', (KX - 1.5, FD - 1.5, KZ + 0.5), 'left'),
               L('Stone corbels round the wall (the low vault)', (KX + 2.5, FD - 1.5, KZ + 2.5), 'right'),
               L('Copper still, piped out east', (KX + K.STILL[0] + 0.5, G + 1.5, KZ + K.STILL[1] + 0.5), 'right'),
               L('Barrels under the treads', (t3[0] + 0.5, G + 1.5, t3[2] + 0.5), 'right'),
               L('Foot of the curved stair', (t0[0] + 0.5, t0[1] + 0.5, t0[2] + 0.5), 'right'),
               L('Curved stair up round the wall', (t2[0] + 0.5, t2[1] + 1, t2[2] + 0.5), 'right'),
           ])
    render(drum_cut(FD - 1, K.BEAM_Y - 1), iso('front-left', yaw=35, pitch=40), f'{OUT}/apothecary_cutaway_drying.png',
           scale=SC_CUT, style=style,
           title='Kiln drying floor: cone, herb beams and the front-west half of the drum taken away', note=sub,
           labels=[
               L('Barrels of dried herbs', (KX - 1.5, FD + 1.5, KZ + 0.5), 'left'),
               L('Cobwebs over the barrels', (KX - 1.5, K.BEAM_Y - 0.5, KZ + 1.5), 'left'),
               L('Slatted floor: trapdoors and slabs', (KX - 0.5, FD, KZ - 0.5), 'left'),
               L('Chest', (KX - 0.5, FD + 1, KZ + 2.5), 'left'),
               L('Copper grate over the fire', (KX + 0.5, FD, KZ + 0.5), 'right'),
               L('Herb bundles (hung from three beams, taken off)', (KX + 1.5, K.BEAM_Y - 0.5, KZ + 0.5), 'right'),
               L('Soul lantern', (KX + 1.5, K.BEAM_Y - 0.5, KZ - 1.5), 'right'),
               L('Head of the curved stair', (t4[0] + 0.5, t4[1] + 1, t4[2] + 0.5), 'right'),
               L('Railing round the stair opening', (KX + 0.5, FD + 0.5, KZ - 1.5), 'right'),
           ])
    # --- section through the kiln ----------------------------------------------------
    render(w, ortho('front'), f'{OUT}/apothecary_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-1, K.PLOT), 'z': (KZ, K.PLOT), 'y': (G - 2, None)},
           title=f'Section at z={KZ} through the kiln (looking into the plot)',
           note=(f'stillroom y={G}, drying floor y={FD}, drum top y={K.DRUM_TOP}, cone y={K.CONE_Y0}..'
                 f'{K.CONE_TOP}, cowl y={K.COWL_Y}..{K.COWL_CAP}; the cone is hollow, open only at the cowl vent; '
                 f'{foot}'),
           labels=[
               L('Hollow cone, open to the drying floor', (KX - 0.5, K.CONE_Y0 + 2, KZ), 'left'),
               L(f'Herb beams y={K.BEAM_Y}, bundles hung below', (KX - 1.5, K.BEAM_Y - 0.5, KZ), 'left'),
               L('Barrels on the drying floor', (KX - 1.5, FD + 1, KZ), 'left'),
               L(f'Slatted drying floor, walking y={FD}', (KX - 0.5, FD - 0.5, KZ), 'left'),
               L('Herb garden wall and wart bed behind', (U0 + 0.5, G + 1, KZ), 'left'),
               L('Cowl with its vent', (KX + 1.5, K.COWL_Y + 1, KZ), 'right'),
               L('Copper grate: heat from the fire vents up', (KX + 0.5, FD - 0.5, KZ), 'right'),
               L('Cauldrons round the fire pit', (KX + 1.5, G + 0.5, KZ), 'right'),
               L('Sunken campfire', (KX + 0.5, G - 0.5, KZ), 'right'),
               L('Oculus in the east wall', (KX + 3.5, K.OCULUS_Y + 0.5, KZ), 'right'),
               L('Still pipe out through the east wall', (KX + K.STILL[0] + 1.5, K.PIPE_Y + 0.5, KZ + K.STILL[1]), 'right'),
           ])
    # --- the tavern beside the apothecary --------------------------------------------
    if '--no-compare' in sys.argv[1:]:
        return
    cw, T, dx, dy = comparison()
    render(cw, iso('front-right', yaw=35, pitch=26), f'{OUT}/apothecary_vs_tavern.png', scale=SC_CMP,
           style=style, clip={'y': (T.GROUND - 1, None), 'z': (min(T.SITE_Z0, K.SITE_Z0), max(T.SITE_Z1, K.SITE_Z1))},
           title='The apothecary beside the tavern, same scale',
           note=(f'left: the tavern on its one {K.PLOT} x {K.PLOT} plot (jettied timber-and-plaster upper storey, 45-degree gable, side chimney); '
                 f'right: the apothecary on its one {K.PLOT} x {K.PLOT} plot (round kiln with a steep cone and cowl, '
                 'a low hipped stone range, no timber, no plaster, no jetty)'),
           labels=[
               L('Tavern: 45-degree gable roof, ridge along x', ((T.X0 + T.X1) / 2, T.RIDGE_Y, T.RIDGE_Z), 'left'),
               L('Tavern: jettied timber-and-plaster upper storey', (T.X0 + 1, T.F_UPPER + 2, T.Z0 - T.JETTY), 'left'),
               L('Tavern: stone ground storey', (T.X0 + 1, T.GROUND + 2, T.Z0), 'left'),
               L('Apothecary: round kiln, steep cone, calcite cowl', (KX + dx - 0.5, K.CONE_TOP + dy, KZ - 1), 'right'),
               L('Apothecary: round stone drum', (KX + dx + 3, G + dy + 6, KZ - 1), 'right'),
               L('Apothecary: low hipped stone range, no timber', (dx + 6, K.CEIL_Y + dy + 1, 4), 'right'),
               L(f'Apothecary: one {K.PLOT} x {K.PLOT} plot, lane border', (dx + K.PLOT, T.GROUND - 1, 3), 'right'),
           ])


if __name__ == "__main__":
    main()
