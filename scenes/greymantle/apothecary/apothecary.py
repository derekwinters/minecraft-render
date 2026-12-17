"""Apothecary: renders.

    python -m blockrender scenes/greymantle/apothecary/apothecary.py

    out/apothecary_iso_front.png       iso from the front-left: shop front, display windows, sign, jetty, roof, chimney
    out/apothecary_iso_rear.png        iso from the back-right: the walled herb garden, back door, chimney
    out/apothecary_front.png           front elevation with rulers (in-game Y)
    out/apothecary_plan_ground.png     ground floor plan: shop, counter, workroom, the cleric's corner, stair
    out/apothecary_plan_upper.png      loft plan: drying herbs, stores, ingredient library, desk, stairwell
    out/apothecary_plan_garden.png     garden plan: nether wart, flowers, berries, mushrooms, paths
    out/apothecary_cutaway_ground.png  shop and workroom in 3D, front wall and the loft taken away
    out/apothecary_cutaway_cleric.png  close view of the cleric's corner: bed, brewing stand, canopy
    out/apothecary_cutaway_upper.png   the loft in 3D, front wall and the roof taken away
    out/apothecary_section.png         section at x 1..2 through the cleric's corner and the garden

All dimensions are the named constants in apothecary_kit.py (ESTIMATE / COUNT / USER tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apothecary_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_CUT, SC_SEC = 48, 44, 66, 74, 50   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
G, FU = K.GROUND, K.F_UPPER
X0, X1, Z0, Z1 = K.X0, K.X1, K.Z0, K.Z1
ZF, ZB = K.UP_Z
BX, BZ = K.BREW
CZ = K.COUNTER_Z
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
sub = (f'{info["count"]} blocks incl. ground; stone storey {X1 - X0 + 1} x {Z1 - Z0 + 1}, loft jettied '
       f'{K.JETTY} out front and back; shop and workroom y={G}, loft y={FU}, ridge y={K.RIDGE_Y}; '
       f'walled garden z {Z1 + 1}..{K.GARDEN_Z1}; all sizes ESTIMATE')
up = info['up']
# plan views only: plant sprites vanish seen from straight above, so the garden plan draws
# each plant as a flat carpet of its colour (as food_farm.py's plan_world does)
STAND_IN = {'nether_wart': 'red_carpet', 'sweet_berry_bush': 'green_carpet', 'red_mushroom': 'red_carpet',
            'brown_mushroom': 'yellow_carpet', 'allium': 'purple_carpet', 'azure_bluet': 'white_carpet',
            'cornflower': 'blue_carpet', 'lily_of_the_valley': 'white_carpet', 'oxeye_daisy': 'white_carpet',
            'blue_orchid': 'blue_carpet', 'poppy': 'red_carpet', 'dandelion': 'yellow_carpet'}


def plan_world(world):
    """Copy of the world for the garden plan: plants as flat stand-in carpets."""
    out = World()
    out.blocks = dict(world.blocks)
    for (x, y, z), b in world.blocks.items():
        if b.name in STAND_IN and z > Z1:
            out.put(x, y, z, STAND_IN[b.name])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-4, 18), 'z': (-6, K.GARDEN_Z1 + 2)}
    # --- iso from the front --------------------------------------------------------
    render(w, iso('front-left', yaw=40, pitch=26), f'{OUT}/apothecary_iso_front.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Apothecary: from the front', note=sub,
           labels=[
               L(f'Stone chimney from the simmering hearth, campfire on top (y={K.CHIMNEY_TOP + 1})',
                 (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'right'),
               L(f'Steep deepslate-tile gable roof, ridge y={K.RIDGE_Y}', (3, K.RIDGE_Y - 1, 3), 'left'),
               L('Purple-glass gable window (the odd accent)', (X0, K.PLATE_Y + 3.5, K.RIDGE_Z - 0.5), 'left'),
               L('Plastered gable, dark-oak centre post', (X0, K.PLATE_Y + 1.5, 8.5), 'left'),
               L('Loft: dark-oak frame, calcite plaster', (1.5, FU + 3, ZF), 'left'),
               L(f'Jetty: the loft juts {K.JETTY} out on dark-oak corbels', (0.5, FU - 1.5, ZF), 'left'),
               L('Deepslate-brick band (the dark colourway)', (1, K.BAND_Y + 0.5, Z0), 'left'),
               L('Display windows: potions in item frames on ledges', (3.5, G + 1.5, Z0), 'left'),
               L('Stone ground storey, cobblestone plinth', (0.5, G + 0.5, Z0), 'left'),
               L('Walled herb garden behind', (X0, G + 1.5, 17.5), 'left'),
               L('Soul lantern hung under the jetty over the door', (K.DOOR_X + 0.5, FU - 1.5, ZF + 0.5), 'right'),
               L('Hanging sign on a spruce-fence arm', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 1.5), 'right'),
               L('Shop door, potted plants either side', (K.DOOR_X + 0.5, G + 1, Z0), 'right'),
               L('Loft windows', (11.5, FU + 2, ZF), 'right'),
           ])
    # --- iso from the back ---------------------------------------------------------
    render(w, iso('back-right', yaw=35, pitch=38), f'{OUT}/apothecary_iso_rear.png', scale=SC_ISO, style=style,
           clip=dict(clip_ctx, y=(G - 1, None)), title='Apothecary: from the back, over the herb garden', note=sub,
           labels=[
               L('Chimney on the east wall', (K.CHIMNEY_X + 1, K.CHIMNEY_TOP - 2, K.HEARTH_Z), 'left'),
               L('Back jetty on corbels', (X1 - 2.5, FU - 2, ZB + 1), 'left'),
               L('Mushrooms on podzol, shaded by the jetty and a slab pergola', (11.5, G + 0.5, 12.5), 'left'),
               L('Flower beds: allium, bluets, cornflowers, lilies of the valley', (7.5, G + 0.5, 14.5), 'left'),
               L(f'Garden wall, {K.GARDEN_WALL_ROWS} high', (X1 + 1, G + 1.5, 18.5), 'left'),
               L('Potting bench and rain cauldron', (11.5, G + 1, K.GARDEN_Z1 - 0.5), 'left'),
               L('Back door into the garden', (K.BACK_DOOR_X + 0.5, G + 1, Z1 + 1), 'right'),
               L('Nether wart on soul sand', (2.5, G + 0.5, 13.5), 'right'),
               L('Soul lantern on a post at the cross path', (K.GARDEN_PATH_X + 1.5, G + 2.5, K.GARDEN_CROSS_Z + 1.5), 'right'),
               L('Sweet berry bushes and composters', (2.5, G + 0.5, 17.5), 'right'),
               L('Garden gate', (K.GARDEN_PATH_X + 0.5, G + 0.5, K.GARDEN_Z1 + 1), 'right'),
           ])
    # --- front elevation -------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/apothecary_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (-3, 17), 'z': (-6, Z1 + 3), 'y': (G - 1, None)},
           title='Apothecary: front elevation', note=sub,
           labels=[
               L(f'Ridge y={K.RIDGE_Y}', (7.5, K.RIDGE_Y + 0.5, K.RIDGE_Z), 'left'),
               L(f'Eaves at the plate y={K.PLATE_Y}', (1, K.PLATE_Y + 0.5, K.EAVE_Z0), 'left'),
               L(f'Loft, walking y={FU}', (1.5, FU + 1.5, ZF), 'left'),
               L(f'Jetty / loft floor y={FU - 1}', (0.5, FU - 0.5, ZF), 'left'),
               L(f'Band y={K.BAND_Y}', (1.5, K.BAND_Y + 0.5, Z0), 'left'),
               L(f'Shop, walking y={G} (grass y={G - 1})', (1.5, G + 0.5, Z0), 'left'),
               L(f'Chimney top: campfire y={K.CHIMNEY_TOP + 1}', (K.CHIMNEY_X + 0.5, K.CHIMNEY_TOP + 1.5, K.HEARTH_Z), 'right'),
               L(f'Plate y={K.PLATE_Y}', (13.5, K.PLATE_Y + 0.5, ZF), 'right'),
               L(f'Loft y {FU}..{K.PLATE_Y - 1}', (13.5, FU + 2, ZF), 'right'),
               L(f'Hanging sign y={K.SIGN_Y}', (K.SIGN_X + 0.5, K.SIGN_Y + 0.4, Z0 - 2), 'right'),
               L(f'Stone storey y {G}..{K.BAND_Y}', (13.5, G + 2, Z0), 'right'),
           ])
    # --- plans ----------------------------------------------------------------------
    clip_plan = {'x': (X0 - 2, X1 + 2), 'z': (Z0 - 3, Z1 + 1)}
    render(w, ortho('top'), f'{OUT}/apothecary_plan_ground.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(G - 1, G + 1)), ruler_vfmt=zfmt,
           title=f'Ground floor plan (cut at y={G + 2}): shop, counter, workroom, the cleric\'s corner', note=sub,
           labels=[
               L('Display ledges: potions in item frames', (3.5, G + 1, Z0 + 1.5), 'left'),
               L('Potion shelves: bookshelves, item frames', (X0 + 1.5, G + 1.5, 2), 'left'),
               L('Workroom shelves: redstone, gunpowder', (X0 + 1.5, G + 1.5, 5.5), 'left'),
               L('Shop door', (K.DOOR_X + 0.5, G, Z0 + 0.5), 'left'),
               L('Counter (stripped spruce): pots, candle, potion, amethyst', (4.5, G + 1, CZ + 0.5), 'left'),
               L('Three cauldrons: water, potion, empty', (K.CAULDRONS_X[0] + 0.5, G + 0.5, K.CAULDRON_Z + 0.5), 'left'),
               L(f'Cleric\'s bed (x {K.BED_X}, z {K.BED_Z[0]}..{K.BED_Z[1]})', (K.BED_X + 0.5, G + 0.5, K.BED_Z[0] + 0.5), 'left'),
               L('Brewing stand: the cleric\'s job block, beside the bed\'s head', (BX + 0.5, G + 0.5, BZ + 0.5), 'left'),
               L('Water cauldron for the brews', (K.BREW_WATER_X + 0.5, G + 0.5, BZ + 0.5), 'left'),
               L('Back door to the garden', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'left'),
               L('Customers\' bench', (X1 - 0.5, G + 0.5, 2.5), 'right'),
               L('Shelves facing the shop: ingredient frames', (12, G + 1.5, CZ), 'right'),
               L('Gap behind the counter', (K.GAP_X + 0.5, G, CZ + 0.5), 'right'),
               L('Hearth: cauldron simmering on a campfire', (X1 + 0.5, G + 1, K.HEARTH_Z + 0.5), 'right'),
               L('Work table and recipe lectern', (K.LECTERN_X + 0.5, G + 1, K.CAULDRON_Z + 0.5), 'right'),
               L(f'Stair up: {K.UP_TREADS} spruce treads, ingredient barrels under it',
                 (up[2][0] + 0.5, up[2][1] + 1, K.STAIR_Z + 0.5), 'right'),
               L('Foot of the stair', (K.UP_X + 1.5, G, K.STAIR_Z + 0.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/apothecary_plan_upper.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip={'x': (X0 - 2, X1 + 2), 'z': (ZF - 2, ZB + 1), 'y': (FU - 1, K.PLATE_Y - 1)}, ruler_vfmt=zfmt,
           title=f'Loft plan (cut under the ceiling, y={K.PLATE_Y}): drying loft and store', note=sub,
           labels=[
               L('Barrels, 2 high', (X0 + 1.5, FU + 2, 1.5), 'left'),
               L('Chests', (X0 + 1.5, FU + 1, 5), 'left'),
               L('Barrels', (X0 + 1.5, FU + 1, 9.5), 'left'),
               L(f'Top of the stair, landing x={K.LANDING_X}', (K.LANDING_X + 0.5, FU, K.STAIR_Z + 0.5), 'left'),
               L('Writing desk with chairs under the front windows', (7.5, FU + 0.5, ZF + 1.5), 'right'),
               L('Ingredient library: bookshelves, labelled item frames', (X1 - 1.5, FU + 2, 1.5), 'right'),
               L('Soul lantern', (7.5, FU + 3, 4.5), 'right'),
               L('Stairwell opening, railing', (10.5, FU + 1, K.STAIR_Z - 0.5), 'right'),
           ])
    render(plan_world(w), ortho('top'), f'{OUT}/apothecary_plan_garden.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip={'x': (X0 - 2, X1 + 2), 'z': (Z1 - 1, K.GARDEN_Z1 + 2), 'y': (G - 1, G + 1)}, ruler_vfmt=zfmt,
           title=f'Garden plan (cut at y={G + 2}): the walled herb garden behind the workroom',
           note=sub + '; plants drawn as flat carpets of their colour (sprites vanish from above)',
           labels=[
               L('Back door from the workroom', (K.BACK_DOOR_X + 0.5, G, Z1 + 0.5), 'left'),
               L('Nether wart on soul sand (4 x 4)', (1.5, G + 0.5, 13.5), 'left'),
               L('Cross path', (2.5, G - 0.5, K.GARDEN_CROSS_Z + 0.5), 'left'),
               L('Composters', (1.5, G + 1, 18.5), 'left'),
               L('Sweet berry bushes', (3.5, G + 0.5, 20.5), 'left'),
               L('Gate in the back wall', (K.GARDEN_PATH_X + 0.5, G, K.GARDEN_Z1 + 0.5), 'left'),
               L('Mushrooms on podzol under the jetty and pergola', (12.5, G + 0.5, 12.5), 'right'),
               L('Flower beds', (7.5, G + 0.5, 13.5), 'right'),
               L('Soul lantern on a post', (K.GARDEN_PATH_X + 1.5, G + 2, K.GARDEN_CROSS_Z + 1.5), 'right'),
               L('Herbs: daisies, allium, bluets', (8.5, G + 0.5, 18.5), 'right'),
               L('Potting bench, rain cauldron', (12.5, G + 1, K.GARDEN_Z1 - 0.5), 'right'),
               L(f'Garden wall ({K.GARDEN_WALL_ROWS} high)', (X1 + 0.5, G + 1.5, 17.5), 'right'),
           ])
    # --- cutaways --------------------------------------------------------------------
    render(w, iso('front-left', yaw=35, pitch=45), f'{OUT}/apothecary_cutaway_ground.png', scale=SC_CUT, style=style,
           clip={'x': (X0 + 1, X1), 'z': (Z0 + 1, Z1), 'y': (G - 1, FU - 2)},
           title='Shop and workroom: front and west walls and the loft taken away', note=sub,
           labels=[
               L('Potion shelves with item frames', (X0 + 1.5, G + 2, 1.5), 'left'),
               L('Counter: pots, candle, potion, amethyst', (3.5, G + 1.5, CZ + 0.5), 'left'),
               L('Workroom shelves', (X0 + 1.5, G + 2, 5.5), 'left'),
               L('Cleric\'s bed under a dark-oak canopy', (K.BED_X + 0.5, G + 0.6, K.BED_Z[0] + 0.5), 'left'),
               L('Brewing stand (job block) beside the bed', (BX + 0.5, G + 1, BZ + 0.5), 'left'),
               L('Display ledges in the windows', (11.5, G + 1.2, Z0 + 1.5), 'right'),
               L('Customers\' bench', (X1 - 0.5, G + 0.6, 3), 'right'),
               L('Three cauldrons, soul lantern above', (5.5, G + 1, K.CAULDRON_Z + 0.5), 'right'),
               L('Work table, lectern', (K.LECTERN_X + 0.5, G + 1, K.CAULDRON_Z + 0.5), 'right'),
               L('Hearth: a cauldron simmering on a campfire', (X1 - 0.5, G + 1.5, K.HEARTH_Z + 0.5), 'right'),
               L('Herbs drying from the ceiling', (9.5, FU - 2, K.CAULDRON_Z + 1.5), 'right'),
               L('Stair over the ingredient barrels', (up[3][0] + 0.5, up[3][1] + 0.5, K.STAIR_Z + 0.5), 'right'),
           ])
    render(w, iso('front-left', yaw=30, pitch=35), f'{OUT}/apothecary_cutaway_cleric.png', scale=SC_CUT * 1.6,
           style=style, clip={'x': (X0 + 1, 7), 'z': (K.CAULDRON_Z + 1, Z1), 'y': (G - 1, K.CANOPY_Y)},
           title='The cleric\'s corner: the bed beside the brewing stand (cut at the canopy)', note=sub,
           labels=[
               L('Bed: the cleric sleeps here (head to the back wall)', (K.BED_X + 0.5, G + 0.6, BZ + 0.3), 'left'),
               L('Shelf and candle at the foot', (K.BED_X + 0.5, G + 1.3, K.BED_Z[0] - 0.5), 'left'),
               L('Low dark-oak canopy over the nook (top slabs)', (K.CANOPY_X[1] + 0.5, K.CANOPY_Y + 1, K.BED_Z[0]), 'left'),
               L('Brewing stand: the cleric\'s job block', (BX + 0.5, G + 0.8, BZ + 0.5), 'right'),
               L('Water cauldron', (K.BREW_WATER_X + 0.5, G + 1, BZ + 0.5), 'right'),
               L('Back door to the garden', (K.BACK_DOOR_X + 0.5, G + 1, Z1), 'right'),
           ])
    render(w, iso('front-left', yaw=35, pitch=45), f'{OUT}/apothecary_cutaway_upper.png', scale=SC_CUT, style=style,
           clip={'x': (X0 + 1, X1), 'z': (ZF + 1, ZB), 'y': (FU - 1, K.PLATE_Y - 1)},
           title='Drying loft: front and west walls, ceiling and roof taken away', note=sub,
           labels=[
               L('Barrels and chests: the ingredient store', (X0 + 1.5, FU + 2, 1.5), 'left'),
               L('Herbs hung to dry in two rows', (3.5, K.PLATE_Y - 0.5, 2.5), 'left'),
               L('Cobwebs in the corners', (X0 + 1.5, K.PLATE_Y - 0.5, ZB - 0.5), 'left'),
               L('Top of the stair', (K.LANDING_X + 1.5, FU, K.STAIR_Z + 0.5), 'left'),
               L('Writing desk: candle, paper, lily of the valley', (7.5, FU + 1, ZF + 1.5), 'right'),
               L('Soul lantern', (7.5, K.PLATE_Y - 0.5, 4.5), 'right'),
               L('Ingredient library with labelled item frames', (X1 - 1.5, FU + 2, 4.5), 'right'),
               L('Amethyst cluster', (X1 - 0.5, FU + 2.5, 3.5), 'right'),
               L('Stairwell railing', (10.5, FU + 1, K.STAIR_Z - 0.5), 'right'),
           ])
    # --- section through the cleric's corner and the garden -------------------------------
    render(w, ortho('left'), f'{OUT}/apothecary_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (K.BED_X, X1 + 2), 'z': (-5, K.GARDEN_Z1 + 2), 'y': (G - 2, None)},
           title=f'Section at x={K.BED_X} (looking east): the cleric\'s corner and the garden',
           note=(f'the bed (x {K.BED_X}) with the brewing stand right behind its head (x {BX}); '
                 f'shop and workroom y={G}, loft y={FU}; garden z {Z1 + 1}..{K.GARDEN_Z1}'),
           labels=[
               L('Roof (cut)', (2, K.roof_y(2) + 0.5, 2), 'right'),
               L('Loft: barrels and chests on the west wall', (K.BED_X, FU + 1, 1.5), 'right'),
               L(f'Loft floor, walking y={FU}', (K.BED_X, FU, 6.5), 'right'),
               L('Potion shelves', (K.BED_X, G + 1, 2), 'right'),
               L('Shop door', (K.DOOR_X, G + 1, Z0), 'right'),
               L(f'Shop, walking y={G}', (K.BED_X, G, -2.5), 'right'),
               L('Brewing stand behind the bed\'s head', (BX, G + 0.9, BZ + 0.5), 'left'),
               L('Cleric\'s bed under the dark-oak canopy', (K.BED_X, K.CANOPY_Y + 0.75, K.BED_Z[0] + 0.5), 'left'),
               L('Back jetty', (K.BED_X, FU - 1, ZB + 0.5), 'left'),
               L('Nether wart on soul sand', (K.BED_X, G + 0.05, 13.5), 'left'),
               L('Berries and composters', (K.BED_X, G + 0.35, 19), 'left'),
               L('Garden wall', (K.BED_X, G + 0.5, K.GARDEN_Z1 + 0.5), 'left'),
           ])


if __name__ == "__main__":
    main()
