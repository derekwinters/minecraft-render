"""Palespire store: the renders.

    python -m blockrender scenes/palespire/store/store_renders.py

    out/palespire_store_iso.png             from the front-left, labelled
    out/palespire_store_iso_back.png        from the back-right, labelled
    out/palespire_store_front.png           front elevation with block rulers
    out/palespire_store_side.png            right side elevation with block rulers
    out/palespire_store_plan_shop.png       plan of the shop floor (cut at y 3), every goods bay labelled
    out/palespire_store_plan_stockroom.png  plan of the stockroom (cut at y 10)
    out/palespire_store_cutaway_shop.png    iso cutaway: everything above the shop taken off (y <= 6)
    out/palespire_store_cutaway_stockroom.png  iso cutaway: the roof taken off (y <= 13)
    out/palespire_store_section.png         section across the front (z >= 3): the tower's spiral stair,
                                            the shop, the stockroom and the roof

All dimensions are the named constants in store.py (sources tagged there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import store as S                                      # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402

LABEL_SIZE = 24          # ESTIMATE (view only): label font px
ISO_YAW = 22             # ESTIMATE (view only): turned toward the front face, as the castle's views
ISO_PITCH = 24           # ESTIMATE (view only): a low camera, as the castle's views
CUT_PITCH = 52           # ESTIMATE (view only): cutaways look down into the rooms
BACK_YAW = 60            # ESTIMATE (view only): turned toward the long right side, so its panels read
ISO_SCALE = 34           # px per block in the labelled front view (the labels make it wide)
MIN_LONG = 2200          # px on the long side
PLAN_SHOP_Y = 3          # plan cut through the counters and the displays
PLAN_STOCK_Y = S.UPPER_FLOOR_Y + 3   # plan cut through the stockroom's chests and barrels
CUT_SHOP_Y = S.UPPER_FLOOR_Y - 1     # cutaway: the stockroom floor and everything over it taken off
CUT_SHOP_X = S.INSIDE[1]             # ... and the right wall, which would hide the right-hand bays
CUT_STOCK_Y = S.UPPER_FLOOR_Y + 3    # cutaway: cut over the stockroom's chests and barrels
SECTION_Z = 3            # section plane: through the tower's stair well and the shop door passage
SKY = 0.7                # ESTIMATE (view only): sky-light darkening of faces deep in openings and rooms
SKY_FULL = 14
SKY_SPAN = 4
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=SKY, sky_full=SKY_FULL, sky_span=SKY_SPAN)
cut_style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)   # sections, plans and cutaways: no sky light


def bay_point(b, y):
    """A world point over the middle of a bay's goods."""
    return (b['wall_x'] + 0.5 if b['wall_x'] < S.HALL_W // 2 else b['wall_x'] + 0.5, y, b['rows'][1] + 0.5)


def bay_text(b, i):
    g = b['goods']
    extra = {
        'netherite': 'smithing tables, netherite',
        'netherrack': 'barrels, samples',
        'cobble_dirt': 'barrels, chest, samples',
        'copper': '4 oxidation stages, rods',
        'future': 'empty, for later goods',
    }[g]
    return f"{i}. {S.GOODS_NAMES[g]}: {extra}"


def main():
    w, info = S.build_store()
    hall, tower, bays = info['hall'], info['tower'], info['bays']
    n = info['count']
    (bx0, _, bz0), (bx1, by1, bz1) = info['bounds']
    hx = S.HALL_W // 2
    order = [('left', 0), ('right', 0), ('left', 1), ('right', 1), ('left', 2), ('right', 2)]
    num = {k: i + 1 for i, k in enumerate(order)}
    sub = (f"Hall {S.HALL_W} x {S.HALL_D}, eaves y={S.EAVE_Y}, ridge y={hall['ridge']}; stair tower "
           f"{S.TOWER_W} x {S.TOWER_W}, belfry from y={S.BELFRY_Y0}, spire tips y={tower['corner_tip']} and "
           f"{tower['mid_tip']}. {bx1 - bx0 + 1} x {by1 + 1} x {bz1 - bz0 + 1} overall, {n} blocks. "
           f"Goods list USER; every size an estimate.")
    rx = S.HALL_W - 1
    # ------------------------------------------------------------------ iso front-left
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), 'out/palespire_store_iso.png',
           title='Palespire store', note=sub, scale=ISO_SCALE, style=style,
           labels=[
               L(f"Tallest spire, tip y={tower['mid_tip']}", (tower['x0'] + 3.5, tower['mid_tip'] + 0.5, 3.5), side='left'),
               L(f"Corner turret spire, tip y={tower['corner_tip']}", (tower['x0'] + 0.5, tower['corner_tip'], 0.5), side='left'),
               L('Corbelled corner turret 3 x 3, lit slits', (tower['x0'] - 0.5, S.BELFRY_Y0 - 2, -1), side='left'),
               L('Belfry: a lit slit a face', (tower['x0'] + 3.5, S.BELFRY_WIN_Y[0] + 1, 0), side='left'),
               L('Quatrefoil, stairs in its corners', (tower['x0'] + 3.5, S.TOWER_QUATREFOIL_Y + 2, 1), side='left'),
               L(f'Stair tower {S.TOWER_W} x {S.TOWER_W}: pilasters, arched panel, slits',
                 (tower['x0'] + 3.5, S.TOWER_SLIT_Y[1][0] + 1, 1), side='left'),
               L('Corner pilaster, 2 x 2', (tower['x0'] + 1, 8, 0), side='left'),
               L('Stone brick plinth and slab ledge', (tower['x0'] + 3.5, 1, 0), side='left'),
               L(f"Gable spire, tip y={hall['gable_tip']}", (hx + 0.5, hall['gable_tip'], 0.5), side='right'),
               L(f"Steep deepslate brick roof, ridge y={hall['ridge']}", (hx + 3.5, S.roof_top(5), 6), side='right'),
               L(f"Corner turret on a stepped corbel, spire tip y={hall['bartizan_tip']}",
                 (rx + 1, S.BARTIZAN_Y[1], 0.5), side='right'),
               L('Gable quatrefoil', (hx + 0.5, S.QUATREFOIL_Y + 2, 2), side='right'),
               L('Front arch: panel set back 1, inset wall 1 more', (rx - 3.5, S.END_SPRING - 1, 1), side='right'),
               L('Stockroom lancet', (S.FRONT_HIGH_LANCETS[1] + 0.5, S.HIGH_LANCET_Y[0] + 2, 2), side='right'),
               L('Shop sign', (hx + 0.5, 7.5, 2.5), side='right'),
               L('Stepped pointed portal, open (no door)', (hx + 1.5, 4, 3), side='right'),
               L('Shop lancet', (S.FRONT_LOW_LANCETS[1] + 0.5, 4, 2), side='right'),
               L('Step up to the shop floor (y 1)', (hx + 1.5, 0.5, -0.5), side='right'),
           ])
    # ------------------------------------------------------------------ iso back-right
    zb = S.HALL_D - 1
    render(w, iso('back-right', yaw=BACK_YAW, pitch=ISO_PITCH), 'out/palespire_store_iso_back.png',
           title='Palespire store, from the back-right',
           note=(f'The long sides carry three arched panels each: twin lancets for the shop and a tall one for the '
                 f'stockroom on this side (the left side alternates). At the back, the stockroom\'s loading door with a rail and a hoist beam '
                 f'{S.HOIST_OUT} out. Every window is open; only the turret and belfry slits are lit glass.'),
           min_long_side=MIN_LONG, style=style,
           labels=[
               L(f"Tower belfry and spires, tip y={tower['mid_tip']}", (tower['x0'] + 3.5, tower['mid_tip'] - 6, 3.5), side='left'),
               L('Back gable and its spire', (hx + 0.5, S.QUATREFOIL_Y + 3, zb), side='right'),
               L(f'Hoist beam, {S.HOIST_OUT} out, chain', (hx + 0.5, S.HOIST_Y + 0.5, zb + S.HOIST_OUT), side='right'),
               L('Loading door with a rail, over a landing', (hx - 0.5, S.UPPER_FLOOR_Y + 0.5, zb), side='right'),
               L('Back lancets into the empty bays', (S.BACK_LOW_LANCETS[0] + 0.5, 4, zb - 2), side='right'),
               L('Corner turret', (rx + 1, S.BARTIZAN_WIN_Y[0] + 1, zb), side='right'),
               L('Tall lancet for the stockroom', (rx - 2, 10, S.SIDE_PANELS[1][0] + 2.5), side='left'),
               L('Twin lancets for the shop', (rx - 2, 4, S.SIDE_PANELS[1][0] + 1.5), side='left'),
               L('Arched panel, 5 wide', (rx - 1, S.SIDE_SPRING, S.SIDE_PANELS[0][0] + 2.5), side='left'),
               L('Pier between panels', (rx + 0.5, 7, 7.5), side='left'),
               L('Stone brick plinth', (rx + 0.5, 1, 15.5), side='left'),
           ])
    # ------------------------------------------------------------------ front elevation
    wb, _ = S.build_store(with_ground=False)
    render(wb, ortho('front'), 'out/palespire_store_front.png', title='Palespire store, front elevation',
           note='Block rulers: x across the front (the tower is x -7..-1, the hall x 0..14), y up from the shop floor blocks (grass at y = -1).',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L(f"Tallest spire tip (y={tower['mid_tip']})", (tower['x0'] + 3.5, tower['mid_tip'] + 0.5, 0), side='left'),
               L(f"Corner turret spires (y={tower['corner_tip']})", (tower['x0'] + 0.5, tower['corner_tip'] + 0.5, 0), side='left'),
               L(f'Tower eaves (y={S.TOWER_EAVE_Y})', (tower['x0'] + 3.5, S.TOWER_EAVE_Y + 0.5, 0), side='left'),
               L(f'Belfry floor (y={S.BELFRY_Y0 - 1}), turrets from y={S.BELFRY_Y0}', (tower['x0'] - 0.5, S.BELFRY_Y0 + 0.5, 0), side='left'),
               L(f'Turret corbel, {S.CORBEL_ROWS} rows', (tower['x0'] - 0.5, S.BELFRY_Y0 - 2.5, 0), side='left'),
               L(f'Tower arch apex (y={S.TOWER_SPRING + 1})', (tower['x0'] + 3.5, S.TOWER_SPRING + 1.5, 0), side='right'),
               L(f'Tower: {S.TOWER_W} wide', (tower['x0'] + 1, 12, 0), side='left'),
               L(f'Plinth {S.PLINTH_H} rows, ledge at y={S.LEDGE_Y}', (tower['x0'] + 3, 1, 0), side='left'),
               L(f"Gable spire tip (y={hall['gable_tip']})", (hx + 0.5, hall['gable_tip'] + 0.5, 0), side='right'),
               L(f"Ridge (y={hall['ridge']})", (hx + 1.5, hall['ridge'] + 0.5, 0), side='right'),
               L(f"Corner turret spire (y={hall['bartizan_tip']})", (rx + 0.5, hall['bartizan_tip'] + 0.5, 0), side='right'),
               L(f'Eaves (y={S.EAVE_Y})', (rx - 1.5, S.EAVE_Y + 0.5, 0), side='right'),
               L(f'Front arch apex (y={S.END_SPRING + 5})', (hx + 0.5, S.END_SPRING + 5.5, 0), side='right'),
               L(f'Stockroom floor (surface y={S.UPPER_FLOOR_Y + 1})', (S.FRONT_HIGH_LANCETS[1] + 0.5, S.UPPER_FLOOR_Y + 1, 0), side='right'),
               L(f'Portal: 3 wide, apex y={S.PORTAL[2][2] + 1}; rings to y={S.PORTAL[0][2] + 3}', (hx + 0.5, S.PORTAL[0][2] + 3.5, 0), side='right'),
               L(f'Hall: {S.HALL_W} wide', (rx - 0.5, 9, 0), side='right'),
           ])
    # ------------------------------------------------------------------ side elevation
    render(wb, ortho('right'), 'out/palespire_store_side.png', title='Palespire store, right side elevation',
           note=f'Seen from the right (+x): the front is on the left. The hall is {S.HALL_D} deep: corner pilasters, '
                f'three 5-wide arched panels between 1-wide piers; the tower stands behind, at the front-left corner.',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style,
           labels=[
               L('Front face (z = 0)', (rx, 5, 0), side='left'),
               L(f"Tower behind (tip y={tower['mid_tip']})", (rx, tower['mid_tip'] - 2, 3.5), side='left'),
               L(f"Gable spire (y={hall['gable_tip']})", (rx, hall['gable_tip'], 0.5), side='left'),
               L(f'Corner turret, overhangs 1', (rx + 1, S.BARTIZAN_WIN_Y[0] + 1, 0), side='left'),
               L(f"Stockroom lancet (y {S.SIDE_WINDOWS['+x'][1][1][0]}-{S.SIDE_WINDOWS['+x'][1][1][1]})",
                 (rx, 10, S.SIDE_PANELS[1][0] + 2.5), side='right'),
               L(f"Shop twin lancets (y {S.SIDE_WINDOWS['+x'][0][1][0]}-{S.SIDE_WINDOWS['+x'][0][1][1]})",
                 (rx, 4, S.SIDE_PANELS[2][0] + 1.5), side='right'),
               L(f'Hoist beam (y={S.HOIST_Y})', (rx, S.HOIST_Y + 0.5, zb + S.HOIST_OUT), side='right'),
               L(f"Ridge (y={hall['ridge']}), eaves (y={S.EAVE_Y})", (rx, hall['ridge'] + 0.5, 12), side='right'),
               L('Pier (unrecessed face)', (rx, 7, 13.5), side='right'),
           ])
    # ------------------------------------------------------------------ plans
    lab = []
    for key in order:
        b = bays[key]
        lab.append(L(bay_text(b, num[key]), bay_point(b, PLAN_SHOP_Y), side=key[0]))
    ix0, ix1, iz0, iz1 = S.INSIDE
    td = tower['door_shop']
    lab += [
        L('Shopkeeper: counter, ledger, till', (ix0 + 1.5, PLAN_SHOP_Y, S.FRONT_ZONE[0] + 1.5), side='left'),
        L('Door to the stair tower', (0.5, PLAN_SHOP_Y, td[1] + 0.9), side='left'),
        L('Spiral stair, 8 steps a turn', (tower['x0'] + 3.5, PLAN_SHOP_Y, 2.2), side='left'),
        L(f'Aisle, {S.AISLE[1] - S.AISLE[0] + 1} wide', (hx + 0.5, PLAN_SHOP_Y, 5.5), side='right'),
        L('Low wall between bays', (ix0 + 0.5, PLAN_SHOP_Y, S.BAY_Z0 + 2 * S.BAY_LEN + 0.5), side='left'),
        L('Counter (spruce stairs)', (ix0 + 2.5, PLAN_SHOP_Y, S.BAY_Z0 + 2 * S.BAY_LEN + 3.5), side='left'),
        L('Bench', (ix1 + 0.5, PLAN_SHOP_Y, 4.5), side='right'),
        L('Stepped portal, open', (hx + 0.5, PLAN_SHOP_Y, 1.5), side='right'),
    ]
    render(wb, ortho('top'), 'out/palespire_store_plan_shop.png',
           title=f'Plan of the shop (cut at y = {PLAN_SHOP_Y})',
           note=(f'Front at the bottom. Inside {ix1 - ix0 + 1} x {iz1 - iz0 + 1}: the aisle from the portal to the back '
                 f'wall, three counter bays a side ({S.BAY_LEN} long: a low wall, then three rows of goods behind the '
                 f'counter), the shopkeeper by the door. Bays 5 and 6 are kept empty for goods to come.'),
           clip={'y': (None, PLAN_SHOP_Y)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style,
           labels=lab)
    hz = S.HATCH
    render(wb, ortho('top'), 'out/palespire_store_plan_stockroom.png',
           title=f'Plan of the stockroom (cut at y = {PLAN_STOCK_Y})',
           note=(f'Front at the bottom. Floor surface y={S.UPPER_FLOOR_Y + 1}, open to the roof. Chests down the left, '
                 f'barrels down the right, the goods hatch to the shop and the loading door at the back.'),
           clip={'y': (None, PLAN_STOCK_Y)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style,
           labels=[
               L('Chests, 2 high', (ix0 + 0.5, PLAN_STOCK_Y, 10.5), side='left'),
               L('Door from the stair tower', (0.5, PLAN_STOCK_Y, tower['door_stock'][1] + 0.5), side='left'),
               L('Spiral stair (landing at the stockroom)', (tower['x0'] + 3.5, PLAN_STOCK_Y, 3.5), side='left'),
               L('Crates by the hatch', (ix0 + 1.5, PLAN_STOCK_Y, iz1 - 0.5), side='left'),
               L('Barrels, 2 high, lanterns on top', (ix1 + 0.5, PLAN_STOCK_Y, 10.5), side='right'),
               L('Goods hatch (trapdoor) over the aisle', (hz[0] + 0.5, PLAN_STOCK_Y, hz[1] + 0.5), side='right'),
               L('Loading door, rail and landing', (hx + 0.5, PLAN_STOCK_Y, zb - 0.5), side='right'),
               L('Hoist chain (the beam is above the cut)', (hx + 0.5, PLAN_STOCK_Y, zb + S.HOIST_OUT + 0.5), side='right'),
               L('Stockroom lancets', (S.FRONT_HIGH_LANCETS[1] + 0.5, PLAN_STOCK_Y, 2.5), side='right'),
           ])
    # ------------------------------------------------------------------ cutaways
    cl = []
    for key in order:
        b = bays[key]
        g = S.GOODS_NAMES[b['goods']]
        cl.append(L(f"Bay {num[key]}: {g}", bay_point(b, 2.5), side=key[0]))
    cl += [
        L('Shopkeeper\'s counter and ledger', (ix0 + 2.5, 2, S.FRONT_ZONE[1] + 0.5), side='left'),
        L('Spiral stair to the stockroom and belfry', (tower['x0'] + 3.5, 5, 3.5), side='left'),
        L('Portal', (hx + 0.5, 3, 2), side='right'),
        L('Lanterns over the aisle', (hx + 0.5, CUT_SHOP_Y + 0.3, S.LANTERN_Z[2] + 0.5), side='right'),
    ]
    render(wb, iso('front-right', yaw=40, pitch=CUT_PITCH), 'out/palespire_store_cutaway_shop.png',
           title=f'Cutaway of the shop: everything above y = {CUT_SHOP_Y} and the right wall (x > {CUT_SHOP_X}) taken off',
           note='The six counter bays along the aisle, the shopkeeper by the door, the stair tower behind the counter. Lanterns hang over the aisle.',
           clip={'y': (None, CUT_SHOP_Y), 'x': (None, CUT_SHOP_X)}, min_long_side=MIN_LONG, style=cut_style, labels=cl)
    render(wb, iso('front-right', yaw=40, pitch=CUT_PITCH), 'out/palespire_store_cutaway_stockroom.png',
           title=f'Cutaway of the stockroom: everything above y = {CUT_STOCK_Y} and the right wall taken off',
           note='Chests and barrels along the walls, the goods hatch, the loading door at the back (the hoist beam is above the cut).',
           clip={'y': (None, CUT_STOCK_Y), 'x': (None, CUT_SHOP_X), 'z': (None, S.HALL_D - 1)}, min_long_side=MIN_LONG, style=cut_style,
           labels=[
               L('Chests, 2 high', (ix0 + 0.5, S.UPPER_FLOOR_Y + 2, 13.5), side='left'),
               L('Door from the stair tower', (ix0, S.UPPER_FLOOR_Y + 1.5, tower['door_stock'][1] + 0.5), side='left'),
               L('Stair tower', (tower['x0'] + 3.5, CUT_STOCK_Y, 3.5), side='left'),
               L('Barrels, lanterns on top', (ix1 + 0.5, S.UPPER_FLOOR_Y + 3, 9.5), side='right'),
               L('Goods hatch to the shop', (hz[0] + 0.5, S.UPPER_FLOOR_Y + 1, hz[1] + 0.5), side='right'),
               L('Loading door and rail', (hx + 0.5, S.UPPER_FLOOR_Y + 1.5, zb - 2), side='right'),
           ])
    # ------------------------------------------------------------------ section
    render(wb, ortho('front'), 'out/palespire_store_section.png',
           title=f'Section across the front (cut at z = {SECTION_Z}): stair tower, shop, stockroom, roof',
           note=(f'Shop floor surface y={S.FLOOR_Y + 1}, stockroom y={S.UPPER_FLOOR_Y + 1}, belfry y={S.BELFRY_Y0}. '
                 f'The spiral stair climbs {8} a turn: one turn from the shop door to the stockroom door, on to the belfry.'),
           clip={'z': (SECTION_Z, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style,
           labels=[
               L(f'Belfry floor (surface y={S.BELFRY_Y0})', (tower['x0'] + 1.5, S.BELFRY_Y0, SECTION_Z), side='left'),
               L('Stone post of the spiral stair', (tower['post'][0] + 0.5, 15, SECTION_Z), side='left'),
               L('Spiral stair (stone brick stairs)', (tower['x0'] + 4.5, 17, SECTION_Z), side='left'),
               L(f'Stockroom door (y {S.UPPER_FLOOR_Y + 1}-{S.UPPER_FLOOR_Y + 2}, one row back)',
                 (-1.5, S.UPPER_FLOOR_Y + 1.5, SECTION_Z + 1), side='left'),
               L(f'Shop door to the tower (y {S.FLOOR_Y + 1}-{S.FLOOR_Y + 2})', (-1.5, S.FLOOR_Y + 1.5, SECTION_Z), side='left'),
               L('Roof, 2 thick, steep', (3.5, S.roof_top(4), SECTION_Z), side='right'),
               L('Spruce tie beam', (hx + 0.5, S.TIE_BEAM_Y + 0.5, S.TIE_BEAM_Z[0]), side='right'),
               L(f'Stockroom floor (surface y={S.UPPER_FLOOR_Y + 1})', (ix1 - 0.5, S.UPPER_FLOOR_Y + 1, SECTION_Z), side='right'),
               L('Lantern', (hx + 0.5, S.UPPER_FLOOR_Y - 0.7, S.LANTERN_Z[0] + 0.5), side='right'),
               L('Portal ring and the bays beyond', (hx + 2, 4, SECTION_Z), side='right'),
               L(f'Shop floor (surface y={S.FLOOR_Y + 1})', (ix1 - 0.5, S.FLOOR_Y + 1, SECTION_Z), side='right'),
           ])


if __name__ == '__main__':
    main()
