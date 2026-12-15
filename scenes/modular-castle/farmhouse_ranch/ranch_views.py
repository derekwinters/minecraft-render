"""Renders of the three farmhouse concepts (PROPOSALS beside the current farmhouse):

    python -m blockrender scenes/modular-castle/farmhouse_ranch/ranch_views.py [a|b|c]

For each concept (a = birch porch ranch, b = brick courtyard ranch, c = white farmhouse
with a kitchen ell, a story-and-a-half), in out/:

    ranch_<c>_iso_front.png         porch / courtyard side (north) and the west end
    ranch_<c>_iso_rear.png          back (south) and the east end
    ranch_<c>_elevation_front.png   north elevation with world rulers (basement below grade)
    ranch_<c>_plan_main.png         main level plan: three beds, kitchen, hearth, living
    ranch_<c>_plan_basement.png     basement plan: all the storage, the foot of the stair
    ranch_<c>_cutaway_main.png      main level cutaway (walls cut 3 high)
    ranch_<c>_cutaway_basement.png  basement cutaway (front and west walls off)
    ranch_<c>_cutaway_stairs.png    cut down the stair column: basement, stair, main level
    ranch_<c>_section_stairs.png    section along the stair (X of the stair column)

and for c only (it has an upper floor):

    ranch_c_plan_upper.png          upper floor plan: bedrooms, landing
    ranch_c_cutaway_upper.png       upper floor cutaway (roof off)
    ranch_c_cutaway_upstairs.png    3D cut along the inside stair (basement to the bedrooms)
    ranch_c_section_upstairs.png    section along the inside stair (Z of its row)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ranch_kit as K                                    # noqa: E402
import concept_a                                         # noqa: E402
import concept_b                                         # noqa: E402
import concept_c                                         # noqa: E402
from blockrender import render, iso, ortho, L, Style    # noqa: E402

OUT = 'out'
LABEL_SIZE = 28              # ESTIMATE (view only): label font px
ISO_SCALE = 50               # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 64               # ESTIMATE (view only): px per block, cutaways, plans and sections
ELEV_SCALE = 72              # ESTIMATE (view only): px per block, elevation
YAW = 35                     # ESTIMATE (view only): turn toward the front face
CUT_PITCH = 55               # ESTIMATE (view only): steeper look down into the main-level cutaway
CONCEPTS = {'a': concept_a, 'b': concept_b, 'c': concept_c}


def setup(mod):
    w, wd, c, info, mine = K.assemble(mod.build)
    return K.sub(w, mine), wd, info, len(mine)


def basement_labels(P, C, side_cells='right'):
    """Labels of the shared basement program (plan and cutaway)."""
    Bv = K.B
    cr, an = K.CELLS
    pi = K.PARTITION_IZ
    return [
        L('Cellar stair up to the main level (6 steps, no ladders)', C(9, 2.6, Bv + 0.6), 'right'),
        L('Copper input chest, crops cell (glass over it)', C(cr['copper'], pi, Bv + 0.5), 'left'),
        L('Iron door and buttons, crops cell', C(cr['door'], pi - 0.45, Bv + 0.5), 'left'),
        L('Copper golem, crops cell', C(*cr['golem'], Bv + 0.5), 'left'),
        L('Crops: wheat, carrots, potatoes, beets and gourds', C(1.5, 9, Bv + 0.5), 'left'),
        L('Seeds: wheat, beetroot, pumpkin and melon', C(0, 8, Bv + 0.5), 'left'),
        L('Copper input chest, animal cell', C(an['copper'], pi, Bv + 0.5), 'right'),
        L('Iron door and buttons, animal cell', C(an['door'], pi - 0.45, Bv + 0.5), 'right'),
        L('Copper golem, animal cell', C(*an['golem'], Bv + 0.5), 'right'),
        L('Eggs, feathers, leather, wool, meat', C(7.5, 9, Bv + 0.5), 'right'),
        L('2-thick wall between the cells', C(4.5, 5.5, Bv + 0.5), 'right'),
        L('Seed chests and barrels, tool chest (frames label them)', C(2, 0, Bv + 0.5), 'left'),
        L('Compost bay: 2 composters into the bone meal chest', C(7, 0, Bv + 0.5), 'right'),
        L('Feed store: hay, wheat and bone meal barrels', C(0, 2, Bv + 0.5), 'left'),
    ]


def views(key):
    mod = CONCEPTS[key]
    alone, wd, info, n = setup(mod)
    g = wd.g
    gx, _, gz, _ = wd.module_box(K.BID)
    wk = wd.world()
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    stem = f'{OUT}/ranch_{key}'
    title = info['title']
    M = info['M']
    fx0, fx1, fz0, fz1 = info['footprint']
    Y = lambda y: y + g + wd.dy()                         # noqa: E731  plot y -> world Y
    WB = Y(K.B)
    note = (f'Farmhouse plot (standalone), chunk {tuple(wk["chunk"])}, ground Y {wk["walk_y"]}, '
            f'front faces {wk["facing"]}; {n} blocks. Storage in the basement, stairs not '
            f'ladders (USER); layout and materials PROPOSAL')
    kw = dict(note=note, style=st, compass=wd.rose())

    def P(x, y, z):
        return (gx + x, g + y, gz + z)

    def C(ix, iz, y):                                     # basement / interior cell centre
        return P(3 + ix + 0.5, y, 3 + iz + 0.5)

    def Q(x, z, y):                                       # plot cell centre
        return P(x + 0.5, y, z + 0.5)

    F = K.FLOOR
    tr = info['treads']
    lx, lz = info['landing']
    hx, hz = info['hearth']
    stack = info['stack_top']
    if key == 'a':
        front = [
            L(f'Full-length covered porch, 3 deep ({M["deck"]} deck, {M["porch_post"]} posts)',
              Q(3, 4, F + 0.1), 'left'),
            L(f'Porch steps: the main level is one step up (Y {Y(F)})', Q(7.5, 2, 0.5), 'right'),
            L(f'Railings ({M["rail"]}), rocking chairs, potted flowers', Q(11, 3, F + 0.5), 'right'),
            L('Lanterns under the porch roof', Q(10, 4, 4.3), 'right'),
            L('Front door (dark oak) with spruce shutters on the windows', Q(8, 6, F + 1.0), 'right'),
            L(f'Walls: birch planks on a brick base course, dark-oak corner posts',
              P(2, 2.5, 7.5), 'left'),
            L(f'Shallow half-pitch roof ({M["roof_slab"]}), ridge Y {Y(info["ridge"] - 1)}',
              Q(6, 9, info['tops'][(6, 9)]), 'left'),
            L('Red-brick chimney over the hearth', Q(hx, hz, stack - 0.5), 'right'),
            L(f'Basement under the whole plot, floor Y {WB}', P(2, K.B + 1.0, 4.5), 'left'),
            L('Ground layer: 16 x 16 plot, 2-block gravel lane border', P(14.5, -0.5, 1.0), 'right'),
        ]
        rear = [
            L(f'Back eave over the lane (Y {Y(5)}: the lane stays clear below)', Q(9, 14, 5.4), 'right'),
            L('Kitchen windows', Q(8.5, 13, F + 2.5), 'right'),
            L('Guest room window', Q(4, 13, F + 1.4), 'right'),
            L('Stair-well and dining windows (east end)', Q(13, 9, F + 2.5), 'left'),
            L('Stripped-spruce wall plate', Q(13.2, 11, 4.5), 'left'),
            L('Chimney with trapdoor-housed fire (smoke only)', Q(hx, hz, stack + 0.5), 'left'),
            L('Porch roof continues the front slope', Q(13, 4, 5.0), 'left'),
        ]
        plan_main = [
            L('Master bedroom: red bed, lectern (farm ledger), bookshelf', Q(3.5, 8, F + 0.5), 'left'),
            L('Guest room: two blue beds and a loom', Q(3.5, 11.5, F + 0.5), 'left'),
            L('Hearth: brick fireplace in the partition, rug, two chairs', Q(hx, hz, F + 0.5), 'left'),
            L('Kitchen run: crafting table, sink, smoker, furnace', Q(8.5, 12, F + 0.5), 'right'),
            L('Dining corner: table, benches, cake and candle', Q(10, 8.5, F + 0.5), 'right'),
            L('Entry: boot bench, tool peg, farmer\'s kit', Q(8, 7, F + 0.5), 'right'),
            L('Front door', Q(8, 6, F + 0.5), 'right'),
            L('Railed stair well: down to the basement', Q(12, 9, F - 0.5), 'right'),
            L('Top of the cellar stair (landing)', Q(lx, lz, F + 0.2), 'right'),
            L('Covered porch with rocking chairs', Q(4.5, 5, F + 0.5), 'left'),
            L('Porch steps', Q(7.5, 2, 0.5), 'left'),
        ]
        cut_main = [
            L('Master bedroom', Q(4, 8, F + 0.6), 'left'),
            L('Guest room, two beds', Q(4, 11.5, F + 0.6), 'left'),
            L('Hearth and fireside chairs', Q(hx + 0.5, hz, F + 0.8), 'left'),
            L('Kitchen run on the back wall', Q(9, 12, F + 1.0), 'right'),
            L('Dining table with benches', Q(10, 8.5, F + 0.6), 'right'),
            L('Railed well over the cellar stair', Q(12, 8.5, F - 0.5), 'right'),
            L('Covered porch', Q(10.5, 4, F + 0.2), 'right'),
        ]
    elif key == 'b':
        front = [
            L('Front courtyard: flower beds, low brick wall, path', Q(12.5, 2.5, 0.5), 'right'),
            L('Steps up to the covered veranda', Q(10.5, 3, 0.5), 'right'),
            L(f'Veranda: acacia deck and posts, dark-oak slab roof', Q(13, 4, F + 1.5), 'right'),
            L('Bedroom wing gable: master bedroom windows', Q(4.5, 2, F + 2.0), 'left'),
            L('Walls: solid red brick on a mud-brick base, stripped-acacia corners',
              P(2, 2.5, 11.5), 'left'),
            L('Acacia vigas (beam ends) under the eaves', Q(1, 8, 4.5), 'left'),
            L('Mud-brick sills, stripped-acacia lintels', P(2, F + 0.5, 7.5), 'left'),
            L(f'Dark-oak shingle roof (not brick): two gables, ridge Y {Y(info["ridge"] - 1)}',
              Q(10, 9, info['tops'][(10, 9)]), 'right'),
            L('Brick chimney over the hearth', Q(hx, hz, stack - 0.5), 'right'),
            L(f'Basement under the whole plot, floor Y {WB}', P(2, K.B + 1.0, 4.5), 'left'),
        ]
        rear = [
            L('Range: great room across the back', Q(10, 13, F + 1.0), 'right'),
            L('Guest room window', Q(4, 13, F + 1.4), 'right'),
            L(f'Vigas over the lane (Y {Y(4)}: the lane stays clear below)', Q(14, 10, 4.5), 'left'),
            L('East gable of the range', Q(13, 9.5, 6.0), 'left'),
            L('Valley where the wing roof meets the range', Q(5, 7, info['tops'][(5, 7)]), 'left'),
            L('Chimney with trapdoor-housed fire (smoke only)', Q(hx, hz, stack + 0.5), 'right'),
        ]
        plan_main = [
            L('Master bedroom: red bed, lectern, loom', Q(3, 4.5, F + 0.5), 'left'),
            L('Hall to the great room (a bench)', Q(3, 7, F + 0.5), 'left'),
            L('Guest room: two blue beds', Q(3, 11.5, F + 0.5), 'left'),
            L('Kitchen run: sink, crafting table, smoker, furnace', Q(7, 10.5, F + 0.5), 'left'),
            L('Hearth on the back wall, rug and two chairs', Q(hx, hz, F + 0.5), 'left'),
            L('Table with two seats and a cake', Q(10, 8, F + 0.5), 'right'),
            L('Railed stair well: down to the basement', Q(12, 9, F - 0.5), 'right'),
            L('Top of the cellar stair (landing)', Q(lx, lz, F + 0.2), 'right'),
            L('Front door, farmer\'s kit inside', Q(9, 6, F + 0.5), 'right'),
            L('Covered veranda (benches, lanterns)', Q(12.5, 5, F + 0.5), 'right'),
            L('Courtyard: flower beds, path, steps', Q(12.5, 2.5, 0.5), 'right'),
        ]
        cut_main = [
            L('Master bedroom', Q(3.5, 4.5, F + 0.6), 'left'),
            L('Guest room, two beds', Q(3.5, 11.5, F + 0.6), 'left'),
            L('Hall (bench by the west window)', Q(3, 7, F + 0.5), 'left'),
            L('Kitchen run', Q(7, 10, F + 1.0), 'left'),
            L('Hearth on the back wall', Q(hx, hz, F + 0.8), 'right'),
            L('Railed well over the cellar stair', Q(12, 8.5, F - 0.5), 'right'),
            L('Veranda and courtyard', Q(12, 4.5, F + 0.2), 'right'),
        ]
    else:
        U = concept_c.UP
        front = [
            L('Covered front porch, 3 deep: oak deck, stripped-oak posts, oak railings',
              Q(3, 3.5, F + 0.1), 'left'),
            L('Porch steps set into the deck (the lane stays clear)', Q(5, 2, 0.5), 'left'),
            L('Sloping cherry porch roof', Q(2.5, 3, 5.3), 'left'),
            L('Walls: white-washed calcite on a polished-granite plinth', P(2, 2.5, 9.5), 'left'),
            L(f'Stripped-oak girt at the upper floor (Y {Y(U)}), corner posts',
              P(2, concept_c.GIRT_Y + 0.5, 11.5), 'left'),
            L('Bedroom windows in the front gable', Q(8, 5, U + 1.5), 'right'),
            L(f'Steep cherry-shingle roof, ridge Y {Y(info["ridge"] - 1)}',
              Q(3, 9, info['tops'][(3, 9)]), 'left'),
            L('Granite chimney over the hearth', Q(hx, hz, stack - 0.5), 'right'),
            L('One-storey kitchen ell (mudroom, cellar stair)', Q(13, 8, info['tops'][(13, 8)]), 'right'),
            L('Flower garden, path and bench in front of the ell', Q(12.5, 3.5, 0.3), 'right'),
            L(f'Basement under the whole plot, floor Y {WB}', P(2, K.B + 1.0, 4.5), 'left'),
        ]
        rear = [
            L('Guest room window in the back gable', Q(4, 13, U + 1.5), 'right'),
            L('Keeping room windows', Q(8, 13, F + 1.5), 'right'),
            L(f'Back eave over the lane (from Y {Y(concept_c.MAIN_ROOF0)})', Q(4, 14, concept_c.MAIN_ROOF0 + 2.5), 'left'),
            L('Ell: gable roof, ridge across, mudroom windows', Q(13, 11, F + 1.5), 'right'),
            L(f'Ell eave over the lane (Y {Y(4)}: the lane stays clear below)', Q(12, 14, 4.5), 'right'),
            L('Chimney with trapdoor-housed fire (smoke only)', Q(hx, hz, stack + 0.5), 'left'),
            L('Stripped-oak girt and corner posts', Q(10, 13, concept_c.GIRT_Y + 0.5), 'left'),
        ]
        plan_main = [
            L('Parlour: reading chairs, candle table, bookshelf', Q(4, 6.5, F + 0.5), 'left'),
            L('Inside stair up to the bedrooms (6 steps, climbing east)', Q(5, 9, F + 3.0), 'left'),
            L('Dining table with two seats, cake and candle', Q(3.5, 10.5, F + 0.5), 'left'),
            L('Kitchen run: sink and crafting table', Q(3.5, 12, F + 0.5), 'left'),
            L('Hearth on the back wall, rug and two chairs', Q(hx, hz, F + 0.5), 'left'),
            L('Kitchen run: smoker and furnace', Q(8.5, 12, F + 0.5), 'right'),
            L('Passage under the upper landing', Q(9, 9, F + 0.2), 'right'),
            L('Entry: boot bench, tool peg, farmer\'s kit', Q(8.5, 6.5, F + 0.5), 'right'),
            L('Front door', Q(6, 5, F + 0.5), 'right'),
            L('Mudroom door into the ell', Q(10, 11, F + 0.5), 'right'),
            L('Railed well: cellar stair down to the basement', Q(12, 8.5, F - 0.5), 'right'),
            L('Top of the cellar stair (landing)', Q(lx, lz, F + 0.2), 'right'),
            L('Covered porch with rocking chairs', Q(3, 4, F + 0.5), 'left'),
            L('Porch steps', Q(6, 2, 0.5), 'left'),
            L('Flower garden', Q(12.5, 4, 0.3), 'right'),
        ]
        cut_main = [
            L('Parlour', Q(4, 6.5, F + 0.6), 'left'),
            L('Inside stair to the bedrooms', Q(5, 9, F + 2.5), 'left'),
            L('Keeping room: dining table', Q(3.5, 10.5, F + 0.6), 'left'),
            L('Hearth and fireside chairs', Q(hx, hz, F + 0.8), 'right'),
            L('Kitchen run on the back wall', Q(8.5, 12, F + 1.0), 'right'),
            L('Railed well over the cellar stair (ell)', Q(12, 8.5, F - 0.5), 'right'),
            L('Covered porch', Q(9, 3, F + 0.2), 'right'),
        ]

    render(alone, iso('front-left', yaw=YAW), f'{stem}_iso_front.png', labels=front,
           title=f'{title}: front (north) and the west end', scale=ISO_SCALE, **kw)
    render(alone, iso('back-right', yaw=YAW), f'{stem}_iso_rear.png', labels=rear,
           title=f'{title}: back (south) and the east end', scale=ISO_SCALE, **kw)
    mlab = {'a': Q(fx1, 6, F + 0.2), 'b': Q(6, 2, F + 0.1), 'c': Q(10, 5, F + 0.2)}[key]
    rx = {'a': 9, 'b': 9, 'c': 6}[key]
    elev = [L(f'Main level Y {Y(F)} (one step above the yard, Y {Y(0)})', mlab, 'right'),
            L(f'Ridge Y {Y(info["ridge"] - 1)}', Q(rx, 9, info['ridge'] - 0.5), 'right'),
            L(f'Wall head Y {Y(K.WALL_TOP)}', Q(fx0, 6, K.WALL_TOP + 0.5), 'left'),
            L(f'Basement (below grade), floor Y {WB}', Q(fx0, 3, K.B + 0.5), 'left'),
            L('Chimney stack', Q(hx, hz, stack - 0.5), 'right')]
    if key == 'a':
        elev += [L('Porch posts and railing', Q(2, 3, F + 1.5), 'left'),
                 L('Porch steps', Q(7.5, 2, 0.5), 'left')]
    elif key == 'b':
        elev += [L('Bedroom wing gable (front)', Q(4.5, 2, 6.0), 'left'),
                 L('Veranda beyond the courtyard wall', Q(12, 4, 2.0), 'right')]
    else:
        U = concept_c.UP
        elev[2] = L(f'Ell eave Y {Y(4)} (wall head behind it)', Q(13, 5, 4.5), 'right')
        elev += [L(f'Upper floor Y {Y(U)} (bedrooms in the roof storey)', Q(4, 5, U + 0.5), 'left'),
                 L('Porch posts, railing and steps', Q(2, 2, F + 1.5), 'left'),
                 L('Sloping porch roof', Q(3, 3, 5.5), 'left'),
                 L('Kitchen ell (one storey)', Q(12, 6, 3.0), 'right')]
    render(alone, ortho('front'), f'{stem}_elevation_front.png', labels=elev,
           title=f'{title}: north elevation', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)', **kw)
    render(alone, ortho('top'), f'{stem}_plan_main.png', clip={'y': (None, g + F + 1)},
           labels=plan_main, title=f'{title}: main level plan (walls cut 2 high)',
           scale=CUT_SCALE, **kw)
    render(alone, ortho('top'), f'{stem}_plan_basement.png', clip={'y': (None, g + K.B + 1)},
           labels=basement_labels(P, C), scale=CUT_SCALE,
           title=f'{title}: basement plan, all the storage (floor Y {WB}, walls cut 2 high)', **kw)
    render(alone, iso('front-left', yaw=YAW, pitch=CUT_PITCH), f'{stem}_cutaway_main.png',
           clip={'y': (g - 1, g + F + 1)}, labels=cut_main, scale=ISO_SCALE + 10,
           title=f'{title}: main level cutaway (walls cut 2 high, seen from above): living space, '
                 f'no storage', **kw)
    cut_b = [lb for lb in basement_labels(P, C) if not lb.text.startswith(('Seeds', '2-thick'))]
    render(alone, iso('front-left', yaw=YAW, pitch=CUT_PITCH), f'{stem}_cutaway_basement.png',
           clip={'y': (None, g + K.B + 1), 'z': (gz + 3, None), 'x': (gx + 3, None)},
           labels=cut_b, scale=ISO_SCALE + 10,
           title=f'{title}: basement cutaway (walls cut 2 high, front and west walls off)', **kw)
    sx = K.STAIR_X
    stairs = [
        L(f'Cellar stair: 6 steps, Y {WB} to {Y(F)}, 3 clear rows over each', Q(sx, tr[2][2], tr[2][1] + 0.5), 'left'),
        L('Foot of the stair: the basement hall', Q(sx, tr[0][2] - 1, K.B + 0.2), 'left'),
        L('Top landing on the main level', Q(lx, lz, F + 0.2), 'right'),
        L('Rail round the open well', Q(sx - 1, tr[-1][2], F + 0.5), 'right'),
        L('Solid under every step (no gaps)', Q(sx, tr[3][2], K.B + 0.5), 'right'),
        L('Animal cell (sorter) beside the flight', C(9, 9, K.B + 0.5), 'right'),
    ]
    render(alone, iso('front-right', yaw=YAW), f'{stem}_cutaway_stairs.png',
           clip={'x': (gx + sx - 3, gx + sx), 'y': (None, g + F + 1)}, labels=stairs,
           scale=ISO_SCALE + 6,
           title=f'{title}: 3D cut along the stair (the 4 east-most inside columns, walls cut 2 high): basement to main level',
           **kw)
    sec = [
        L(f'Cellar stair: 6 treads, Y {WB} to {Y(F)}', Q(sx, tr[2][2], tr[2][1] + 0.5), 'left'),
        L('Basement landing (foot of the stair)', Q(sx, tr[0][2] - 1, K.B + 0.2), 'left'),
        L('Main-level landing', Q(lx, lz, F + 0.2), 'right'),
        L('3 clear rows over every step', Q(sx, tr[1][2], tr[1][1] + 2.5), 'left'),
        L('Main floor (2 thick: floor and slab)', Q(sx, 12, 0.0), 'right'),
        L('Basement floor (2 thick)', Q(sx, 12, K.B - 1.0), 'right'),
    ]
    render(alone, ortho('right'), f'{stem}_section_stairs.png',
           clip={'x': (gx + sx, gx + sx)}, labels=sec, scale=CUT_SCALE,
           title=f'{title}: section along the cellar stair (X {wd.xz(sx, 0)[0]}), seen from the east',
           **kw)
    if key == 'c':
        upper_views(alone, wd, info, kw, stem, title, P, Q, Y, WB)


def upper_views(alone, wd, info, kw, stem, title, P, Q, Y, WB):
    """Concept C's upper floor and its inside stair."""
    g = wd.g
    gx, _, gz, _ = wd.module_box(K.BID)
    U = concept_c.UP
    F = K.FLOOR
    ut = info['up_treads']
    ulx, ulz = info['up_landing']
    hx, hz = info['hearth']
    w8, w10 = concept_c.BEDROOM_WALLS
    plan = [
        L('Master bedroom: red bed, lectern (farm ledger), loom', Q(5, 6.5, U + 0.5), 'left'),
        L('Guest room: two blue beds, candle table', Q(4, 11.5, U + 0.5), 'left'),
        L('Stair well, boxed in by the two bedroom walls', Q(5, 9, U - 1.0), 'left'),
        L('Chimney stack through the guest room', Q(hx, hz, U + 0.5), 'right'),
        L('Upper landing (top of the inside stair)', Q(ulx, ulz, U + 0.2), 'right'),
        L('Door to the master bedroom', Q(ulx, w8, U + 0.5), 'right'),
        L('Door to the guest room', Q(ulx, w10, U + 0.5), 'right'),
        L('Ell roof (one storey) below', Q(12, 9.5, 8.5), 'right'),
        L('Porch roof below', Q(6, 3, 6.5), 'right'),
        L('Low side (2 clear rows) under the roof slope', Q(3, 6.5, U + 0.3), 'left'),
    ]
    render(alone, ortho('top'), f'{stem}_plan_upper.png', clip={'y': (None, g + U + 1)},
           labels=plan, scale=CUT_SCALE,
           title=f'{title}: upper floor plan, the bedrooms (Y {Y(U)}, walls cut 2 high)', **kw)
    cut = [
        L('Master bedroom over the parlour', Q(5, 6.5, U + 0.6), 'left'),
        L('Guest room over the keeping room, two beds', Q(4, 11.5, U + 0.6), 'left'),
        L('Boxed stair well (the gap between the two bedroom walls)', Q(4.5, 9, U + 1.2), 'left'),
        L('Landing and the two bedroom doors', Q(ulx, ulz, U + 0.3), 'right'),
        L('Chimney stack', Q(hx, hz, U + 1.0), 'right'),
        L('Kitchen ell roof', Q(12, 10, 8.0), 'right'),
    ]
    render(alone, iso('front-left', yaw=YAW, pitch=CUT_PITCH), f'{stem}_cutaway_upper.png',
           clip={'y': (g + U - 1, g + U + 1)}, labels=cut, scale=ISO_SCALE + 10,
           title=f'{title}: upper floor cutaway (roof off, walls cut 2 high, seen from above)', **kw)
    sz = concept_c.UP_STAIR_Z
    st = [
        L(f'Inside stair: 6 steps, Y {Y(F)} to {Y(U)}, 3 clear rows over each', Q(ut[4][0] + 0.5, sz, ut[4][1] + 0.9), 'left'),
        L('Foot of the stair (from the parlour)', Q(ut[0][0], sz, F + 0.3), 'left'),
        L('Upper landing, doors to both bedrooms', Q(ulx, sz, U + 0.3), 'right'),
        L('Solid under every step (no gaps)', Q(ut[4][0], sz, F + 1.0), 'right'),
        L('Guest room: two beds', Q(8, 12, U + 0.6), 'left'),
        L('Keeping room and hearth', Q(hx, hz, F + 0.5), 'right'),
        L('Basement (storage) below', Q(6, 11, K.B + 0.5), 'left'),
    ]
    render(alone, iso('front-left', yaw=YAW), f'{stem}_cutaway_upstairs.png',
           clip={'z': (gz + sz, None), 'y': (None, g + U + 1)}, labels=st,
           scale=ISO_SCALE + 6,
           title=f'{title}: 3D cut along the inside stair (front half off, upstairs walls cut 2 high)',
           **kw)
    sec = [
        L(f'Inside stair: 6 treads, Y {Y(F)} to {Y(U)}', Q(ut[2][0], sz, ut[2][1] + 0.5), 'left'),
        L('Main-level landing (foot)', Q(ut[0][0], sz, F + 0.2), 'left'),
        L('Upper landing', Q(ulx, sz, U + 0.2), 'right'),
        L('3 clear rows over every step', Q(ut[3][0], sz, ut[3][1] + 2.5), 'right'),
        L('Upper floor (2 thick: ceiling and boards)', Q(3, sz, U - 1.0), 'left'),
        L('Steep cherry roof over the bedrooms', Q(4, sz, info['tops'][(4, sz)] - 0.5), 'left'),
        L('Ell and the cellar stair well', Q(12, sz, F + 0.5), 'right'),
        L(f'Basement, floor Y {WB}', Q(6, sz, K.B + 0.5), 'right'),
    ]
    render(alone, ortho('front'), f'{stem}_section_upstairs.png',
           clip={'z': (gz + sz, gz + sz)}, labels=sec, scale=CUT_SCALE,
           title=f'{title}: section along the inside stair (Z {wd.xz(0, sz)[1]}), seen from the north',
           **kw)


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    keys = [a for a in args if a in CONCEPTS] or ['a', 'b', 'c']
    os.makedirs(OUT, exist_ok=True)
    for k in keys:
        views(k)


if __name__ == '__main__':
    main()
