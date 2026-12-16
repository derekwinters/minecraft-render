"""Renders of the two approved kit cottages (cottage_kit.py): the spruce original and the
white pale-oak farmhouse, with their interiors and basement.

    python -m blockrender scenes/modular-castle/farmhouse_ranch/cottage_views.py     (both + sheet)
    python scenes/modular-castle/farmhouse_ranch/cottage_views.py [base a] [--no-compare]

For each design (<k> = base or a), in out/:

    cottage_kit_<k>_iso_front.png         front (north) and the west side
    cottage_kit_<k>_iso_rear.png          back (south) and the east side
    cottage_kit_<k>_elevation_front.png   north elevation with world rulers (cellar below grade)
    cottage_kit_<k>_plan_basement.png     basement plan: the vault under the whole plot
    cottage_kit_<k>_plan_main.png         main floor plan: kitchen, hearth, dining, stairs
    cottage_kit_<k>_plan_upper.png        upper floor plan: three beds under the dormers
    cottage_kit_<k>_cutaway_basement.png  basement cutaway (front and west walls off)
    cottage_kit_<k>_cutaway_vault.png     the house cut in half (z 8) over the whole-plot vault
    cottage_kit_<k>_cutaway_main.png      main floor cutaway (walls cut 2 high)
    cottage_kit_<k>_cutaway_upper.png     upper floor cutaway (roof off)
    cottage_kit_<k>_section_stairs.png    section down the cellar stair (east column, x 10)
    cottage_kit_<k>_section_upstairs.png  section along the main stair (back row, z 10)

and out/cottage_kit_compare.png: both designs side by side (iso front, main floor plan), and
out/cottage_basement_vs_reference.png: the castle's golem one-room cellar (the reference) and
the cottage basement, same camera, scale and cut.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cottage_kit as CK                                 # noqa: E402
import exterior_kit as X                                 # noqa: E402
import exterior_studies as S                             # noqa: E402
from blockrender import render, iso, ortho, L, Style    # noqa: E402

OUT = os.environ.get('OUT', 'out')
LABEL_SIZE = 28              # ESTIMATE (view only): label font px
ISO_SCALE = 56               # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 70               # ESTIMATE (view only): px per block, plans and sections
ELEV_SCALE = 70              # ESTIMATE (view only): px per block, elevation
TILE_ISO_SCALE = 34          # ESTIMATE (view only): comparison sheet, iso tiles
TILE_PLAN_SCALE = 44         # ESTIMATE (view only): comparison sheet, plan tiles
YAW = 35                     # ESTIMATE (view only): turn toward the front face
VAULT_CUT_Z = 8                # ESTIMATE (view only): the vault cutaway cuts the plot at this z
CUT_PITCH = 55               # ESTIMATE (view only): steeper look down into cutaways
CAP_LINES_H = 140            # ESTIMATE (layout only, px): three caption lines per tile


def setup(key):
    w, wd, c, info, mine = CK.assemble(key)
    return X.sub(w, mine), wd, info, mine, c


def views(key):
    alone, wd, info, mine, c = setup(key)
    g = wd.g
    gx, _, gz, _ = wd.module_box('farmhouse')
    wk = wd.world()
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    stem = f'{OUT}/cottage_kit_{key}'
    D = info['design']
    I = info['interior']
    pal = info['palette']
    title = D['name']
    F, U, B = CK.F, CK.UP, CK.B
    t = info['tops']
    hx, hz = CK.CHIMNEY
    stack = info['stack_top']

    def Q(x, z, y):
        return (gx + x + 0.5, g + y, gz + z + 0.5)

    def Y(y):
        return y + wk['walk_y']

    def nm(b):
        return b.replace('_', ' ')

    note = (f'Approved kit design, ward 1 farmhouse plot (3, 2) (16 x 16, chunk {tuple(wk["chunk"])}), '
            f'ground Y {wk["walk_y"]}, front faces {wk["facing"]}; house 8 x 6 + porch 8 x 2, '
            f'1.5 storeys over a basement; {len(mine)} blocks. Interior and basement PROPOSAL')
    kw = dict(note=note, style=st, compass=wd.rose())
    ut, ct = info['up_treads'], info['treads']
    ulx, ulz = info['up_landing']
    fx, fz = info['foot']
    walls = CP_caption(key)

    # ---------------------------------------------------------------- exterior
    front = [
        L(walls[0], Q(3.05, 7, 3.0), 'left'),
        L(f'Two dormers light the bedrooms (ridge Y {Y(info["ridge"])})',
          Q(5, 4.6, S.D1_DORMER_WIN_Y + 1), 'left'),
        L(f'Plinth: {nm(pal["plinth"])}', Q(3.05, 11, 0.4), 'left'),
        L(f'Storage vault under the whole plot (floor Y {Y(B)})', Q(1.6, 6, B + 1.0), 'left'),
        L(f'Porch: {nm(pal["porch_deck"])} deck, {nm(pal["posts"])} posts and rails',
          Q(6, 4, 1.6), 'right'),
        L(f'Front door: {nm(pal["door"])}', Q(8, 5.6, 2.0), 'right'),
        L(f'Chimney: {pal["chimney"]} (hearth inside)', Q(hx, hz, stack - 1.5), 'right'),
        L('Grass ring, path, picket and flowers', Q(7.5, 2, 0.3), 'right'),
    ]
    rear = [
        L('Back door: the hall runs straight through', Q(8, 11.4, 2.0), 'left'),
        L(walls[0], Q(11.55, 10, 4.0), 'left'),
        L(f'Roof: {nm(pal["roof"][0].replace("_stairs", ""))}', Q(6, 10, t[(6, 10)] + 0.6), 'right'),
        L(f'Chimney: {pal["chimney"]}', Q(hx, hz, stack - 0.5), 'left'),
        L(f'Cellar walls: {nm(CK.VAULT["wall"])} (the stonemason vault), under the '
          f'whole plot', Q(11.2, 13.4, B + 1.5), 'right'),
    ]
    render(alone, iso('front-left', yaw=YAW), f'{stem}_iso_front.png', labels=front,
           title=f'{title}: front (north) and the west side', scale=ISO_SCALE, **kw)
    render(alone, iso('back-right', yaw=YAW), f'{stem}_iso_rear.png', labels=rear,
           title=f'{title}: back (south) and the east side', scale=ISO_SCALE, **kw)
    elev = [
        L(f'Ridge Y {Y(info["ridge"])}', Q(7, 8, info['ridge'] + 0.5), 'right'),
        L(f'Upper floor Y {Y(U)} (bedrooms)', Q(10, 5, U + 0.5), 'right'),
        L(f'Main floor Y {Y(F)}, one step above the yard (Y {Y(0)})', Q(8, 6, F + 0.1), 'right'),
        L('Porch roof eave', Q(4, 4, S.D1_PORCH_EAVE + 0.5), 'left'),
        L(f'Basement below grade: floor Y {Y(B)}, 4 clear rows', Q(3, 2, B + 1.0), 'left'),
    ]
    render(alone, ortho('front'), f'{stem}_elevation_front.png', labels=elev,
           title=f'{title}: north elevation (basement below grade shown)', scale=ELEV_SCALE,
           ruler=True, ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)', **kw)

    # ---------------------------------------------------------------- basement
    cel = info['cellar']
    dx, dz = CK.IRON_DOOR
    bay = {b['id']: b for b in cel['bays']}
    n_dbl = len(cel['columns'])
    n_gol = len(cel['coppers'])
    lo = CK.LOW
    sx_, sz_, _ = CK.BACK_STORE['barrels']
    cr, an = bay['back'], bay['east']
    n_sp = sum(1 for q in cel['columns'] if q['kind'] == 'spine')

    def n_of(b):
        return len(b['chests'])

    def run_mid(b):
        r = b['run']
        return ((r[0][0] + r[-1][0]) / 2, (r[0][1] + r[-1][1]) / 2)

    def cop(b, text, side):
        return L(f'{text}: copper chest and golem ({n_of(b)} double chests)', Q(*b['copper'], B + 0.5), side)

    base = [
        L('Cellar stair (unchanged) down the vestibule, no ladders',
          Q(CK.CELLAR_X, 9, B + 1.5), 'right'),
        L('ONE iron door off the stair foot, a blackstone button each side', Q(dx, dz, B + 0.4),
          'right'),
        L(f'Animal products: {n_of(an)} double chests on the east ring', Q(*run_mid(an), B + 1.0), 'right'),
        cop(an, 'Animal products', 'right'),
        L('Compost bay: 2 composters into the bone meal chest', Q(CK.COMPOST['chest'], CK.COMPOST['z'], B + 0.5),
          'right'),
        L('Tool and feed barrels, hay, tool racks', Q(sx_, sz_, B + 1.0), 'right'),
        L(f'Crops and seeds: {n_of(cr)} double chests on the back ring', Q(*run_mid(cr), B + 1.0), 'right'),
        L('Crops: copper chest fed by the kitchen drop (deposit barrel, hopper column), and golem',
          Q(*cr['copper'], B + 0.5), 'right'),
        cop(bay['spine_east'], 'Spine, east face', 'right'),
        L(f'Inner chest spine (the stonemason\'s): {n_sp} double chests 2 high', Q(5, 9.5, B + 1.0), 'left'),
        cop(bay['spine_west'], 'Spine, west face', 'left'),
        cop(bay['front'], 'Front ring (spare)', 'left'),
        L(f'Front ring: {n_of(bay["front"])} spare double chests', Q(*run_mid(bay['front']), B + 1.0), 'left'),
        cop(bay['west'], 'West ring (spare)', 'left'),
        L(f'West ring: {n_of(bay["west"])} spare double chests', Q(*run_mid(bay['west']), B + 1.0), 'left'),
        L('Sunken strip: the golem reaches the bottom 2 chests', Q(2, 11, lo + 0.1), 'left'),
        L('Corner pillar', Q(1, 14, B + 2.5), 'left'),
    ]
    render(alone, ortho('top'), f'{stem}_plan_basement.png', clip={'y': (None, g + B + 1)},
           labels=base, scale=CUT_SCALE,
           title=f'{title}: basement plan: the stonemason vault under the whole plot, '
                 f'{n_dbl} double chests, {n_gol} copper golems (floor Y {Y(B)}, walls cut 2 high)',
           **kw)
    cut_b = [lb for lb in base if not lb.text.startswith(('Corner pillar', 'Front ring', 'West ring',
                                                         'Animal products:', 'Tool', 'Compost',
                                                         'Spine, east'))
             or lb.text.endswith('east ring')]
    cut_b.append(L(f'Item frames on the {nm(CK.VAULT["frame"])} band (2 per column), '
                   f'{nm(CK.VAULT["trim"])} cornice and pillars', Q(14, 9.5, B + CK.BAND_UP + 0.5),
                   'right'))
    render(cellar_cut(alone, gx, gz, g), iso('front-left', yaw=YAW, pitch=CUT_PITCH),
           f'{stem}_cutaway_basement.png', labels=cut_b, scale=ISO_SCALE + 10,
           title=f'{title}: basement cutaway (ceiling off, walls cut at the frame band, front '
                 f'and west rings off): the vault under the whole plot', **kw)
    zc = VAULT_CUT_Z
    render(alone, iso('back-right', yaw=YAW), f'{stem}_cutaway_vault.png',
           clip={'z': (None, gz + zc)},
           labels=[L('House above (unchanged)', Q(7, zc, F + 2.5), 'left'),
                   L('Grass ring and lanes over the vault (unchanged)', Q(13, 6, 0.1), 'left'),
                   L('Cellar stair (unchanged) in its vestibule', Q(CK.CELLAR_X, zc, B + 2.0), 'right'),
                   L(f'Inner chest spine (cut)', Q(5, zc, B + 1.0), 'right'),
                   L(f'Vault under the whole 16 x 16 plot: {n_dbl} double chests, {n_gol} golems',
                     Q(15, zc, B + 1.0), 'left'),
                   L('West ring (cut)', Q(1, zc, B + 1.5), 'right')],
           title=f'{title}: the house cut at z {zc}, the stonemason-style vault under the whole plot',
           scale=ISO_SCALE, **kw)

    # ---------------------------------------------------------------- main floor
    k = {n: (x, z) for x, z, n, _ in CK.KITCHEN}
    main = [
        L('Kitchen: sink under the window, smoker, furnace (crafting table under the stair)',
          Q(*k['smoker'], F + 0.5), 'left'),
        L(f'Dining table, three {nm(I["chair"].replace("_stairs", ""))} chairs', Q(6, 8.5, F + 0.5), 'left'),
        L('Main stair up (5 steps, foot here)', Q(*CK.UP_FOOT, F + 0.1), 'left'),
        L('Front door, hall runner to the back door', Q(8, 7, F + 0.1), 'right'),
        L(f'Hearth: campfire in the chimney, {I["hearth"]} breast', Q(hx, hz, F + 0.5), 'right'),
        L('Open well: cellar stair down (railed)', Q(10, 8, F - 0.5), 'right'),
        L('Top of the cellar stair, under the upper landing', Q(10, 10, F - 0.1), 'right'),
        L('Back door (under the stair, 3 clear rows)', Q(8, 10, F + 0.1), 'right'),
    ]
    render(alone, ortho('top'), f'{stem}_plan_main.png', clip={'y': (None, g + F + 1)},
           labels=main, scale=CUT_SCALE,
           title=f'{title}: main floor plan (Y {Y(F)}, walls cut 2 high): living, no storage',
           **kw)
    house = {'x': (gx + 3, gx + 12), 'z': (gz + 3, gz + 12)}
    render(alone, iso('front-left', yaw=YAW, pitch=CUT_PITCH), f'{stem}_cutaway_main.png',
           clip=dict(house, y=(g - 1, g + F + 1)), labels=main, scale=CUT_SCALE * 2,
           title=f'{title}: main floor cutaway (walls cut 2 high, seen from above)', **kw)

    # ---------------------------------------------------------------- upper floor
    b1, b2, b3 = info['beds']
    up = [
        L(f'Bed 1 ({nm(b1[2])}), head under the west dormer', Q(5.5, 7, U + 0.5), 'left'),
        L(f'Dormer alcove: window and flowers', Q(5, 6, U + 0.3), 'left'),
        L('Bedside table and candle', Q(*CK.UP_TABLE, U + 0.6), 'left'),
        L('Bookshelf closes the well', Q(*CK.UP_SHELF, U + 0.5), 'left'),
        L(f'Bed 2 ({nm(b2[2])})', Q(7.5, 7, U + 0.5), 'right'),
        L(f'Bed 3 ({nm(b3[2])}), under the east dormer', Q(9.5, 7, U + 0.5), 'right'),
        L('Chimney stack', Q(hx, hz, U + 0.5), 'right'),
        L('Rail along the stair well', Q(7, 9, U + 0.5), 'right'),
        L(f'Upper landing: top of the main stair (Y {Y(U)})', Q(ulx, ulz, U + 0.1), 'right'),
    ]
    render(alone, ortho('top'), f'{stem}_plan_upper.png', clip={'y': (None, g + U + 1)},
           labels=up, scale=CUT_SCALE,
           title=f'{title}: upper floor plan, three beds (Y {Y(U)}, walls cut 2 high)', **kw)
    render(alone, iso('back-right', yaw=YAW, pitch=CUT_PITCH), f'{stem}_cutaway_upper.png',
           clip=dict(house, y=(g + U - 1, g + U + 1)), labels=flip(up), scale=CUT_SCALE * 2,
           title=f'{title}: upper floor cutaway (roof off, walls cut 2 high, seen from the '
                 f'back)', **kw)

    # ---------------------------------------------------------------- stairs
    sx = CK.CELLAR_X
    sec = [
        L(f'Cellar stair: 7 treads, Y {Y(B)} to {Y(0)}, 3 clear rows over each',
          Q(sx, ct[3][2], ct[3][1] + 0.5), 'left'),
        L('Foot: the vestibule, iron door to the storage room', Q(sx, fz, B + 0.2), 'left'),
        L('Solid under every step', Q(sx, ct[4][2], B + 0.5), 'left'),
        L('Top: flush with the main floor', Q(sx, ct[-1][2], 0.5), 'right'),
        L(f'Upper landing over it (Y {Y(U)})', Q(sx, ulz, U + 0.2), 'right'),
        L('Front wall and porch above the flight', Q(sx, 5, 0.5), 'left'),
        L('Solid behind the flight', Q(sx, 11, B + 1.5), 'right'),
    ]
    render(alone, ortho('right'), f'{stem}_section_stairs.png',
           clip={'x': (gx + sx, gx + sx)}, labels=sec, scale=CUT_SCALE,
           title=f'{title}: section down the cellar stair (X {wd.xz(sx, 0)[0]}), seen from the east',
           **kw)
    sz = CK.STAIR_ROW
    sec2 = [
        L(f'Main stair: 5 treads, Y {Y(F)} to {Y(U)}, 3 clear rows over each',
          Q(ut[2][0], sz, ut[2][1] + 0.5), 'left'),
        L('Foot (from beside the dining table)', Q(ut[0][0], sz, F + 0.3), 'left'),
        L('Crafting table under the 2nd step', Q(6, sz, F + 0.5), 'left'),
        L('Back-door passage under the 4th step', Q(8, sz, F + 1.0), 'left'),
        L(f'Upper landing (Y {Y(U)})', Q(ulx, sz, U + 0.2), 'right'),
        L('Top of the cellar stair under the landing', Q(sx, sz, 0.3), 'right'),
        L('Solid under the cellar stair (it runs down toward the front)', Q(sx, sz, B + 2.5), 'right'),
        L(f'Storage room, floor Y {Y(B)}: chests along the walls', Q(8, sz, B + 0.5), 'right'),
    ]
    render(alone, ortho('front'), f'{stem}_section_upstairs.png',
           clip={'z': (gz + sz, gz + sz)}, labels=sec2, scale=CUT_SCALE,
           title=f'{title}: section along the main stair (Z {wd.xz(0, sz)[1]}), seen from the north',
           **kw)
    return info


def cellar_cut(world, gx, gz, g, x0=CK.CELLAR[0] + 1, z0=CK.CELLAR[2] + 1,
               top=CK.B + CK.BAND_UP, bottom=CK.LOW - 2):
    """The basement cutaway's world: ceiling off, walls cut at the frame band (as the golem
    one-room cutaway, golem_oneroom.ISO_CUT_UP), the front
    and west walls off (x >= x0, z >= z0), nothing below the lowered slab, and no item frame
    left hanging on a wall that was cut away (as golem_oneroom.iso_world). Plot frame."""
    return cut_world(world, gx + x0, gz + z0, g + bottom, g + top)


def cut_world(world, x0, z0, y0, y1):
    """World-frame cut (see cellar_cut); shared by the reference sheet."""
    from blockrender import World
    keep = {p: b for p, b in world.blocks.items()
            if p[0] >= x0 and p[2] >= z0 and y0 <= p[1] <= y1}
    out = World()
    d = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1), '-y': (0, -1, 0)}
    for p, b in keep.items():
        if b.name == 'item_frame':
            v = d[b.props.get('wall', '+z')]
            if (p[0] + v[0], p[1] + v[1], p[2] + v[2]) not in keep:
                continue
        out.blocks[p] = b
    return out


def flip(labels):
    """The same labels with sides swapped (for views from the back, mirrored left-right)."""
    return [L(lb.text, lb.at, {'left': 'right', 'right': 'left'}.get(lb.side, lb.side))
            for lb in labels]


def CP_caption(key):
    import cottage_palettes as CP
    return CP.OPTIONS[key][2]


def compare():
    import ranch_compare as RC
    RC.CAP_H = CAP_LINES_H
    t = f'{OUT}/_cottage_kit_tiles'
    os.makedirs(t, exist_ok=True)
    fronts, plans = [], []
    for key in CK.DESIGNS:
        alone, wd, info, mine, c = setup(key)
        g = wd.g
        I = info['interior']
        cap = CP_caption(key)
        d = dict(world=alone)
        fronts.append((info['design']['name'], cap,
                       RC.tile(d, iso('front-left', yaw=YAW), f'{t}/{key}_front.png',
                               TILE_ISO_SCALE)))
        plans.append((f'{info["design"]["short"]}: main floor',
                      ['Same plan: kitchen, hearth, dining, both stairs',
                       I['summary'].split(';')[0],
                       'Cellar: ' + I['summary'].split(';')[1].strip()],
                      RC.tile(d, ortho('top'), f'{t}/{key}_main.png', TILE_PLAN_SCALE,
                              clip={'y': (None, g + CK.F + 1)})))
    RC.sheet([('Front (north) and west side, same camera and scale', fronts),
              ('Main floor plans, same scale (front = north at the bottom)', plans)],
             'Farmhouse cottage kit: the two approved designs (same plan, own materials)',
             f'{OUT}/cottage_kit_compare.png')


REF_SCALE = 40               # ESTIMATE (view only): px per block, both tiles of the reference sheet
REF_PLAN_SCALE = 40          # ESTIMATE (view only): px per block, both plan tiles


def golem_reference():
    """The reference ward cellar: the golem house's "one room" model (golem_house.house_U,
    house 1, 3 high with spacer pillars, no inner ring), the model the cottage follows.
    Its item frames carry the golem scenes' `facing`; they are turned into the renderer's
    `wall` here (band frames on the wall, bottom frames on the chest front, lid frames flat)."""
    import golem_house as GH
    from blockrender.world import Block
    w, info = GH.house_U(1, cells=1, inner=False, high=3, spacer=True)
    opp = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
    C = GH.CELLAR
    for p, b in list(w.blocks.items()):
        if b.name == 'item_frame' and 'wall' not in b.props:
            f = b.props.get('facing')
            wall = '-y' if f is None else (opp[f] if p[1] == C - 1 else f)
            props = {k: v for k, v in b.props.items() if k != 'facing'}
            w.blocks[p] = Block('item_frame', dict(props, wall=wall))
    return w, info, C


def reference():
    """out/cottage_basement_vs_reference.png: the golem one-room cellar (left) and the
    cottage basement (right), same camera, scale and cut (ceiling off, walls cut at the
    frame band, front and west walls off), and both plans at one scale."""
    import ranch_compare as RC
    RC.CAP_H = CAP_LINES_H
    t = f'{OUT}/_cottage_ref_tiles'
    os.makedirs(t, exist_ok=True)
    gw, ginfo, C = golem_reference()
    cam = iso('front-left', yaw=YAW, pitch=CUT_PITCH)
    g_cut = cut_world(gw, 1, 1, C - 3, C + CK.BAND_UP)
    g_plan = cut_world(gw, 0, 0, C - 3, C + 1)
    n_g = ginfo['slots']
    alone, wd, info, mine, c = setup('base')
    g = wd.g
    gx, _, gz, _ = wd.module_box('farmhouse')
    x0, _, z0, _ = CK.CELLAR
    k_cut = cellar_cut(alone, gx, gz, g)
    k_plan = cut_world(alone, gx + x0, gz + z0, g + CK.LOW - 2, g + CK.B + 1)
    cel = info['cellar']
    n_k = len(cel['columns'])
    shared = 'Deepslate bricks, tile base and pillars, diorite band and strip, polished deepslate'
    ref_t = 'Reference: golem house, one room (castle ward)'
    cot_t = 'Farmhouse cottage basement (both designs)'
    ref_cap = [f'16 x 16 plot cellar: {n_g} double chests 3 high, 4 bays, 4 copper chests '
               f'under hopper columns, 4 golems', shared]
    n_c = len(cel['coppers'])
    cot_cap = [f'16 x 16 plot vault (the stonemason\'s): {n_k} double chests, {n_c} copper chests, '
               f'{n_c} golems, 1 drop from the kitchen', shared]
    isos = [(ref_t, ref_cap, RC.tile(dict(world=g_cut), cam, f'{t}/ref_iso.png', REF_SCALE)),
            (cot_t, cot_cap, RC.tile(dict(world=k_cut), cam, f'{t}/cot_iso.png', REF_SCALE))]
    plans = [(f'{ref_t}: plan', ['One iron door off the stair vestibule, a button each side',
                                 'Spacer pillar between columns, solid corner pillars'],
              RC.tile(dict(world=g_plan), ortho('top'), f'{t}/ref_plan.png', REF_PLAN_SCALE)),
             (f'{cot_t}: plan', ['One iron door off the stair vestibule, a button each side',
                                 'Spacer pillar between columns, solid corner pillars'],
              RC.tile(dict(world=k_plan), ortho('top'), f'{t}/cot_plan.png', REF_PLAN_SCALE))]
    RC.sheet([('Cutaway: ceiling off, walls cut at the frame band, front and west walls off '
               '(same camera and scale)', isos),
              ('Plans, walls cut 2 high (same scale; front = north at the bottom)', plans)],
             'Cottage basement vs the castle\'s storage cellar (golem house, one room)',
             f'{OUT}/cottage_basement_vs_reference.png')


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    keys = [a for a in args if a in CK.DESIGNS] or list(CK.DESIGNS)
    os.makedirs(OUT, exist_ok=True)
    for k in keys:
        views(k)
    if '--no-compare' not in args:
        compare()
        reference()


if __name__ == '__main__':
    main()
