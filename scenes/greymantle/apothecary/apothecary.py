"""Apothecary (oast house): renders.

    python -m blockrender scenes/greymantle/apothecary/apothecary.py

    out/apothecary_iso_front.png          iso from the front-right: the round kiln and its cone beside the low hipped range
    out/apothecary_iso_rear.png           iso from the back-left: the physic garden in the crook of the L
    out/apothecary_front.png              front elevation with rulers (in-game Y)
    out/apothecary_plan_ground.png        ground plan: shop, counter, the cleric's corner, the stillroom, the stair foot
    out/apothecary_plan_drying.png        kiln drying floor plan: slats, the copper grate, barrels, the stair head
    out/apothecary_plan_garden.png        garden plan: cold frame, beds, wart, berries, paths
    out/apothecary_cutaway_shop.png       the shop range in 3D, roof, front and west walls taken away
    out/apothecary_cutaway_cleric.png     close view of the cleric's alcove: bed beside the brewing stand
    out/apothecary_cutaway_stillroom.png  the kiln stillroom in 3D: fire pit, cauldrons, copper still, stair
    out/apothecary_cutaway_drying.png     the kiln drying floor in 3D: slats, herb beams, cobwebs
    out/apothecary_section.png            section through the kiln at z 6, looking into the build
    out/apothecary_vs_tavern.png          the tavern and the apothecary side by side, same scale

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
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC, SC_CMP = 46, 40, 52, 70, 44, 26   # ESTIMATE (view only): px per block
CMP_GAP = 4              # ESTIMATE (view only): blocks between the two sites in the comparison
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
G, FD = K.GROUND, K.F_DRY
X0, X1, Z0, Z1 = K.X0, K.X1, K.Z0, K.Z1
KX, KZ = K.KX, K.KZ
BX, BZ = K.BREW
CZ = K.COUNTER_Z
COUNTER_X0 = K.COUNTER_X[0]
fl = info['flight']
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
sub = (f'{info["count"]} blocks incl. ground; shop range {X1 - X0 + 1} x {Z1 - Z0 + 1}, low hipped roof '
       f'(top y={K.RIDGE_TOP:g}); kiln drum 9 wide, stillroom y={G}, drying floor y={FD}, cone to '
       f'y={K.CONE_TOP}, cowl to y={K.COWL_CAP}; garden in the crook; all sizes ESTIMATE')
# plan views only: plant sprites vanish seen from straight above, so the garden plan draws
# each plant as a flat carpet of its colour (as food_farm.py's plan_world does)
STAND_IN = {'nether_wart': 'red_carpet', 'sweet_berry_bush': 'green_carpet', 'red_mushroom': 'red_carpet',
            'brown_mushroom': 'yellow_carpet', 'allium': 'purple_carpet', 'azure_bluet': 'white_carpet',
            'cornflower': 'blue_carpet', 'lily_of_the_valley': 'white_carpet', 'oxeye_daisy': 'white_carpet',
            'blue_orchid': 'blue_carpet', 'poppy': 'red_carpet', 'dandelion': 'yellow_carpet'}


def plan_world(world, drop=()):
    """Copy of the world for the plans: plants as flat stand-in carpets
    (glass roofs in `drop` taken off so the beds show)."""
    out = World()
    out.blocks = dict(world.blocks)
    for (x, y, z), b in world.blocks.items():
        if b.name in STAND_IN and z > Z1:
            out.put(x, y, z, STAND_IN[b.name])
        if b.name in drop:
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
    """The tavern and the apothecary on one ground, the tavern on the left."""
    import tavern_kit as T
    tw, _ = T.build()
    out = World()
    dx = T.SITE_X1 - K.SITE_X0 + 1 + CMP_GAP
    for p, b in tw.blocks.items():
        out.blocks[p] = b
    for (x, y, z), b in w.blocks.items():
        out.blocks[(x + dx, y, z)] = b
    return out, T, dx


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-4, 24), 'z': (-7, 18)}
    t0, t1, t2, t3, t4, t5 = fl
    # --- iso from the front ----------------------------------------------------------
    render(w, iso('front-right', yaw=35, pitch=26), f'{OUT}/apothecary_iso_front.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Apothecary (oast house): from the front', note=sub,
           labels=[
               L('Low hipped roof: deepslate-tile slabs, no gable', (4, K.CEIL_Y + 1.5, 2), 'left'),
               L('Rubble-stone range, polished-andesite quoins', (X0, G + 1, Z0), 'left'),
               L('Display window in an andesite surround', (8, G + 1.5, Z0), 'left'),
               L('Deep stone porch: tile canopy, hanging sign, soul lantern',
                 (K.PORCH_X[1] + 0.5, G + 1, K.PORCH_Z + 0.5), 'left'),
               L('Calcite oast cowl, vent to the east, spruce vane', (KX - 1, K.COWL_Y + 1, KZ - 1), 'right'),
               L(f'Steep cone of deepslate tiles to y={K.CONE_TOP}', (KX + 2, K.CONE_TOP - 4, KZ - 2), 'right'),
               L('Round kiln drum, 9 wide, two storeys', (KX + 4, G + 8, KZ - 1), 'right'),
               L('Purple-glass oculus (drying floor)', (KX + 0.5, K.OCULUS_Y + 0.5, KZ - 4), 'right'),
               L('Deepslate-brick bands', (KX + 4, FD - 0.5, KZ + 1), 'right'),
               L('Copper still pipe out through the wall', (KX + 0.5, K.PIPE_Y + 0.5, KZ - 5.5), 'right'),
               L('Drip cauldron', (KX + 0.5, G + 0.8, KZ - 5), 'right'),
           ])
    # --- iso from the back -----------------------------------------------------------
    render(w, iso('back-left', yaw=35, pitch=36), f'{OUT}/apothecary_iso_rear.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Apothecary: from the back, over the physic garden',
           note=sub,
           labels=[
               L('Kiln: cone and cowl', (KX - 2, K.CONE_TOP - 3, KZ + 2), 'left'),
               L('Slit windows: stillroom and drying floor', (KX + 0.5, FD + 2, KZ + 5), 'left'),
               L('Rain cauldron and composter', (K.RAIN[0] + 0.5, G + 1, K.RAIN[1] + 1), 'left'),
               L('Flower beds', (9.5, G + 0.5, 9.5), 'left'),
               L(f'Garden wall, {K.GARDEN_WALL_ROWS} high', (K.GARDEN_X[1] + 1, G + 1.5, 13.5), 'left'),
               L('Sweet berry bushes', (9.5, G + 0.6, 14), 'left'),
               L('Gate', (K.GARDEN_PATH_X + 0.5, G + 0.5, K.GARDEN_Z1 + 1), 'left'),
               L('Hipped roof: the range from behind', (6, K.CEIL_Y + 1.5, Z1), 'right'),
               L('Glass cold frame: mushrooms on podzol under it', (3.5, G + 2.5, K.FRAME_Z[1] + 1), 'right'),
               L('Soul lantern on a post', (K.GARDEN_PATH_X + 1.5, G + 2.5, K.GARDEN_CROSS_Z - 0.5), 'right'),
               L('Nether wart on soul sand', (2.5, G + 0.5, 14.5), 'right'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/apothecary_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-2, 22), 'z': (-6, 12), 'y': (G - 1, None)},
           title='Apothecary: front elevation', note=sub,
           labels=[
               L(f'Range roof top y={K.RIDGE_TOP:g}', (6.5, K.CEIL_Y + 2.5, 3), 'left'),
               L(f'Eaves y={K.CEIL_Y} (slab)', (0, K.CEIL_Y + 0.25, -1), 'left'),
               L(f'Porch lintel y={G + K.PORCH_ROWS}', (K.PORCH_X[0], G + K.PORCH_ROWS + 0.5, K.PORCH_Z), 'left'),
               L(f'Shop, walking y={G} (grass y={G - 1})', (1.5, G + 0.5, Z0), 'left'),
               L(f'Vane y={K.COWL_CAP + 1}..{K.COWL_CAP + K.VANE_ROWS}', (KX + 0.5, K.COWL_CAP + 1.5, KZ), 'right'),
               L(f'Cowl y={K.COWL_Y}..{K.COWL_CAP}', (KX + 1.5, K.COWL_Y + 1, KZ - 1), 'right'),
               L(f'Cone y={K.CONE_Y0}..{K.CONE_TOP}', (KX + 3, K.CONE_Y0 + 3, KZ - 3), 'right'),
               L(f'Drum top y={K.DRUM_TOP}', (KX + 4.5, K.DRUM_TOP + 0.5, KZ), 'right'),
               L(f'Drying floor, walking y={FD}', (KX + 4.5, FD - 0.5, KZ), 'right'),
               L(f'Stillroom, walking y={G}', (KX + 4.5, G + 1, KZ), 'right'),
           ])
    # --- plans -----------------------------------------------------------------------
    clip_plan = {'x': (X0 - 2, KX + 6), 'z': (K.PORCH_Z - 2, KZ + 6)}
    render(plan_world(w), ortho('top'), f'{OUT}/apothecary_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True,
           style=style, clip=dict(clip_plan, y=(G - 1, G + 1)), ruler_vfmt=zfmt,
           title=f'Ground plan (cut at y={G + 2}): shop range, the cleric\'s corner, the kiln stillroom', note=sub,
           labels=[
               L('Cold frame (garden)', (3.5, G + 1, K.FRAME_Z[0] + 1), 'left'),
               L('Back door to the garden', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'left'),
               L('Brewing stand (job block) beside the bed\'s head', (BX + 0.5, G + 0.5, BZ + 0.5), 'left'),
               L('Stone arch into the alcove', (K.ARCH_X + 0.5, K.ARCH_Y + 0.5, 5.2), 'left'),
               L('Cleric\'s bed', (K.BED_X + 0.5, G + 0.5, K.BED_Z[0] + 0.5), 'left'),
               L('Counter: pots, candle, potion frame', (COUNTER_X0 + 0.5, G + 1, CZ + 0.5), 'left'),
               L('Potion shelves with item frames', (X0 + 1.5, G + 1.5, 1.8), 'left'),
               L('Display ledges: potions in item frames', (2.5, G + 1, Z0 + 1.3), 'left'),
               L('Porch piers', (K.PORCH_X[0] + 0.5, G + 1, K.PORCH_Z + 0.5), 'left'),
               L('Foot of the stair', (t0[0] + 0.5, G + 0.5, t0[2] + 0.5), 'right'),
               L(f'Curved stair: {len(fl)} treads round the wall', (t3[0] + 0.5, t3[1] + 1, t3[2] + 0.5), 'right'),
               L('Sunken campfire ringed by four cauldrons', (KX + 0.5, G, KZ + 0.5), 'right'),
               L('Doorway into the kiln', (K.KILN_DOOR[0] + 0.5, G, K.KILN_DOOR[1] + 0.5), 'right'),
               L('Copper still', (KX + 0.5, G + 1, KZ - 2.5), 'right'),
               L('Drip cauldron under the still pipe', (K.DRIP[0] + 0.5, G + 1, K.DRIP[2] + 0.5), 'right'),
               L('Shop door', (K.DOOR_X + 0.5, G, Z0 + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/apothecary_plan_drying.png', scale=SC_PLAN * 1.4, ruler=True, grid=True,
           style=style, clip={'x': (KX - 5, KX + 5), 'z': (KZ - 5, KZ + 5), 'y': (FD - 1, FD + 1)},
           ruler_vfmt=zfmt,
           title=f'Kiln drying floor plan (cut at y={FD + 2}, under the herb beams)', note=sub,
           labels=[
               L('Barrels of dried herbs', (KX - 2.5, FD + 1, KZ + 0.5), 'left'),
               L('Chest', (KX - 1.5, FD + 1, KZ - 1.5), 'left'),
               L('Slats: spruce trapdoors and slabs, alternate rows', (KX - 1.5, FD - 0.1, KZ + 1.5), 'left'),
               L('Railing round the stair opening', (KX - 0.5, FD + 1, KZ + 2.5), 'left'),
               L('Copper grate over the fire pit (heat rises)', (KX + 0.5, FD, KZ + 0.5), 'right'),
               L('Purple-glass oculus', (KX + 0.5, K.OCULUS_Y - 1, KZ - 3.6), 'right'),
               L('Head of the curved stair', (t5[0] + 0.5, t5[1] + 1, t5[2] + 0.5), 'right'),
               L('Stair opening', (t3[0] + 0.5, FD - 1, t3[2] + 0.5), 'right'),
           ])
    render(plan_world(w, drop=('glass',)), ortho('top'), f'{OUT}/apothecary_plan_garden.png', scale=SC_PLAN,
           ruler=True, grid=True, style=style,
           clip={'x': (X0 - 2, KX + 2), 'z': (Z1 - 1, K.GARDEN_Z1 + 2), 'y': (G - 1, G + 1)}, ruler_vfmt=zfmt,
           title=f'Garden plan (cut at y={G + 2}): the physic garden in the crook of the L',
           note=sub + '; plants drawn as flat carpets of their colour; cold-frame roof taken off',
           labels=[
               L('Cold frame: mushrooms on podzol', (3.5, G + 0.5, 7.5), 'left'),
               L('Flower bed', (2.5, G + 0.5, 10.5), 'left'),
               L('Cross path', (1.5, G - 0.5, K.GARDEN_CROSS_Z + 0.5), 'left'),
               L('Nether wart on soul sand', (2.5, G + 0.5, 13.5), 'left'),
               L('Gate', (K.GARDEN_PATH_X + 0.5, G, K.GARDEN_Z1 + 0.5), 'left'),
               L('Herbs', (13.5, G + 0.5, 14.5), 'right'),
               L('Sweet berry bushes', (10.5, G + 0.5, 13.5), 'right'),
               L(f'Garden wall ({K.GARDEN_WALL_ROWS} high)', (K.GARDEN_X[1] + 0.5, G + 1.5, 12.5), 'right'),
               L('Soul lantern on a post', (K.GARDEN_PATH_X + 1.5, G + 2, K.GARDEN_CROSS_Z - 0.5), 'right'),
               L('Flower bed', (9.5, G + 0.5, 10.5), 'right'),
               L('Rain cauldron, composter', (K.RAIN[0] + 0.5, G + 1, K.RAIN[1] + 0.8), 'right'),
               L('Kiln drum', (KX + 0.5, G + 1, KZ + 1.5), 'right'),
               L('Back door', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    shop_w = World()                                  # the alcove's wall to the shop taken away too
    shop_w.blocks = {p: b for p, b in w.blocks.items()
                     if not (K.ALCOVE_X[0] <= p[0] <= K.ALCOVE_X[1] and p[2] == CZ and p[1] >= G)}
    render(shop_w, iso('front-left', yaw=35, pitch=55), f'{OUT}/apothecary_cutaway_shop.png', scale=SC_CUT * 0.9,
           style=style, clip={'x': (X0 + 1, X1 + 1), 'z': (Z0 + 1, Z1), 'y': (G - 1, K.CEIL_Y - 1)},
           title='The shop range: roof, front and west walls and the alcove wall taken away', note=sub,
           labels=[
               L('Potion shelves with item frames', (X0 + 1.5, G + 2, 2.5), 'left'),
               L('Display ledges in the windows', (2.5, G + 1, Z0 + 1.5), 'left'),
               L('Cleric\'s bed', (K.BED_X + 0.5, G + 0.6, K.BED_Z[0] + 0.7), 'left'),
               L('Brewing stand beside the bed\'s head', (BX + 0.5, G + 0.2, BZ + 0.7), 'left'),
               L('Stone alcove arch, candle over the bed', (K.ARCH_X + 0.5, K.ARCH_Y + 1.5, 5), 'left'),
               L('Counter (polished andesite)', (5.5, G + 1, CZ + 0.5), 'right'),
               L('Shelves facing the shop', (10.5, G + 2, CZ), 'right'),
               L('Herbs from the ceiling', (8.5, K.CEIL_Y - 0.5, Z1 - 0.5), 'right'),
               L('Doorway into the kiln', (X1, G + 1, K.KILN_DOOR[1] + 0.5), 'right'),
               L('Back door', (K.BACK_DOOR_X + 0.5, G + 1.5, Z1), 'right'),
           ])
    render(w, iso('front-left', yaw=35, pitch=30), f'{OUT}/apothecary_cutaway_cleric.png', scale=SC_CUT * 1.8,
           style=style, clip={'x': (X0 + 1, K.ARCH_X + 1), 'z': (CZ + 1, Z1), 'y': (G - 1, K.CEIL_Y - 1)},
           title='The cleric\'s corner: one bed beside the one brewing stand, in a stone alcove', note=sub,
           labels=[
               L('Bed: the cleric sleeps here', (K.BED_X + 0.5, G + 0.6, K.BED_Z[0] + 0.5), 'left'),
               L('Candle on a stone bracket', (K.CANDLE[0] + 0.5, K.CANDLE[1] + 0.3, K.CANDLE[2] + 0.5), 'left'),
               L('Brewing stand: the job block, touching the bed\'s head', (BX + 0.5, G + 0.8, BZ + 0.5), 'right'),
               L('Stone arch (upside-down stairs) into the back room', (K.ARCH_X + 0.5, K.ARCH_Y + 0.5, 4.5),
                 'right'),
               L('Back room behind the counter', (X0 + 4.5, G, 4.5), 'right'),
           ])
    render(drum_cut(G - 1, FD - 2), iso('front-left', yaw=35, pitch=40), f'{OUT}/apothecary_cutaway_stillroom.png',
           scale=SC_CUT, style=style,
           title='Kiln stillroom: drying floor and the front-west half of the drum taken away', note=sub,
           labels=[
               L('Shelf of ingredients', (KX - 1.5, G + 1.5, KZ - 1.5), 'left'),
               L('Sunken campfire: the fire pit', (KX + 0.5, G, KZ + 0.5), 'left'),
               L('Four cauldrons ringed round the fire', (KX - 0.5, G + 1, KZ + 0.5), 'left'),
               L('Foot of the curved stair', (t0[0] + 0.5, t0[1] + 0.5, t0[2] + 0.5), 'left'),
               L('Stone corbels round the wall (the low vault)', (KX + 3.5, FD - 1.5, KZ + 0.5), 'right'),
               L('Copper still', (KX + 0.5, G + 1.5, KZ - 2.5), 'right'),
               L('Barrels, chest', (KX + 2.5, G + 2, KZ - 1.5), 'right'),
               L('Herbs hung from the slats', (KX + 1.5, FD - 1.5, KZ - 0.5), 'right'),
               L('Barrels under the treads', (t4[0] + 0.5, G + 1.5, t4[2] + 0.5), 'right'),
               L('Curved stair up round the wall', (t3[0] + 0.5, t3[1] + 1, t3[2] + 0.5), 'right'),
           ])
    render(drum_cut(FD - 1, K.BEAM_Y - 1), iso('front-left', yaw=35, pitch=40), f'{OUT}/apothecary_cutaway_drying.png',
           scale=SC_CUT, style=style,
           title='Kiln drying floor: cone, herb beams and the front-west half of the drum taken away', note=sub,
           labels=[
               L('Barrels of dried herbs', (KX - 2.5, FD + 1.5, KZ + 0.5), 'left'),
               L('Cobwebs in the nook', (KX - 2.5, K.BEAM_Y - 0.5, KZ - 0.5), 'left'),
               L('Slatted floor: trapdoors and slabs', (KX - 1.5, FD, KZ - 1.5), 'left'),
               L('Head of the curved stair', (t5[0] + 0.5, t5[1] + 1, t5[2] + 0.5), 'left'),
               L('Copper grate over the fire', (KX + 0.5, FD, KZ + 0.5), 'right'),
               L('Herb bundles (hung from three beams, taken off)', (KX + 2.5, K.BEAM_Y - 0.5, KZ + 0.5), 'right'),
               L('Soul lantern', (KX + 1.5, K.BEAM_Y - 0.5, KZ - 1.5), 'right'),
               L('Railing round the stair opening', (KX + 0.5, FD + 0.5, KZ + 2.5), 'right'),
           ])
    # --- section through the kiln ----------------------------------------------------
    render(w, ortho('front'), f'{OUT}/apothecary_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (X1 - 4, KX + 6), 'z': (KZ, KZ + 6), 'y': (G - 2, None)},
           title=f'Section at z={KZ} through the kiln (looking into the build)',
           note=(f'stillroom y={G}, drying floor y={FD}, drum top y={K.DRUM_TOP}, cone y={K.CONE_Y0}..'
                 f'{K.CONE_TOP}, cowl y={K.COWL_Y}..{K.COWL_CAP}; the cone is hollow, open only at the cowl vent'),
           labels=[
               L('Hollow cone, open to the drying floor', (KX - 1.5, K.CONE_Y0 + 3, KZ), 'left'),
               L('Herb beams y=75, bundles hung below', (KX - 2.5, K.BEAM_Y - 0.5, KZ), 'left'),
               L('Barrels on the drying floor', (KX - 2.5, FD + 1, KZ), 'left'),
               L(f'Slatted drying floor, walking y={FD}', (KX - 1.5, FD - 0.5, KZ), 'left'),
               L('Range: shop and back room (low hipped roof)', (X1 - 2.5, G + 2.5, KZ), 'left'),
               L('Doorway range -> kiln', (X1 + 0.5, G + 1, KZ), 'left'),
               L('Cowl with its vent', (KX + 1.5, K.COWL_Y + 1, KZ), 'right'),
               L('Copper grate: heat from the fire vents up', (KX + 0.5, FD - 0.5, KZ), 'right'),
               L('Cauldrons round the fire pit', (KX + 1.5, G + 0.5, KZ), 'right'),
               L('Sunken campfire', (KX + 0.5, G - 0.5, KZ), 'right'),
               L('Curved stair (behind the cut)', (t3[0] + 0.5, t3[1] + 0.5, t3[2]), 'right'),
           ])
    # --- the tavern beside the apothecary --------------------------------------------
    cw, T, dx = comparison()
    render(cw, iso('front-right', yaw=35, pitch=26), f'{OUT}/apothecary_vs_tavern.png', scale=SC_CMP,
           style=style, clip={'y': (G - 1, None), 'z': (min(T.SITE_Z0, K.SITE_Z0), max(T.SITE_Z1, K.SITE_Z1))},
           title='The apothecary beside the tavern, same scale',
           note=('left: the tavern (jettied timber-and-plaster upper storey, 45-degree gable, side chimney); '
                 'right: the apothecary (round kiln with a steep cone and cowl, a low hipped stone range, no '
                 'timber, no plaster, no jetty)'),
           labels=[
               L('Tavern: 45-degree gable roof, ridge along x', (8, T.RIDGE_Y, T.RIDGE_Z), 'left'),
               L('Tavern: jettied timber-and-plaster upper storey', (1, T.F_UPPER + 2, T.Z0 - T.JETTY), 'left'),
               L('Tavern: stone ground storey', (1, G + 2, T.Z0), 'left'),
               L('Apothecary: round kiln, steep cone, calcite cowl', (KX + dx - 1, K.CONE_TOP, KZ - 1), 'right'),
               L('Apothecary: round stone drum, purple oculus', (KX + dx + 4, G + 8, KZ - 1), 'right'),
               L('Apothecary: low hipped stone range, no timber', (dx + 6, K.CEIL_Y + 1, 2), 'right'),
               L('Apothecary: deep stone porch', (dx + K.PORCH_X[1] + 0.5, G + 2, K.PORCH_Z + 0.5), 'right'),
           ])


if __name__ == "__main__":
    main()
