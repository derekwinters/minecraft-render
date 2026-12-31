"""Lothras: the Arcanum, the city's hall of enchanting and potions.

USER: "Other buildings would have different dedicated roles like an enchantments and potions building, with
mystical style decor and rooms that fit the theme."

The market tier's free ring is only about 5 blocks deep between its houses' walk and the terrace wall of the
cherry garden, too shallow for a hall of several rooms. Under the garden, though, inside that terrace wall, is a
closed hall 51 across and 11 high that nothing used. The Arcanum takes the part of it on the market tier's +x side:
a portal through the terrace wall (pointed, quartz pillar jambs, a chiseled blackstone keystone, a gold-tipped
needle on the garden parapet either side) opens from a plaza kept clear of market houses, into two storeys:

- **Ground floor:** a foyer with the stair up; the **enchanting chamber** (an enchanting table ringed by 26
  bookshelves at the 1-block gap, 2 high, which gives the most powerful enchantments; crying obsidian set in the
  floor at its diagonals, amethyst pillars with end rods, candles on the shelves); the **alchemy lab** (brewing
  stands on a blackstone counter between cauldrons, potion item frames over it, barrels of ingredients each
  labelled by an item frame, a cauldron bubbling over a soul campfire in the middle).
- **Upper floor:** the **arcane library**, rows of bookshelves 3 high with 2-wide aisles, a reading hall with
  desks, lecterns and amethyst, round the railed stairwell.

Light: crying obsidian, end rods, the soul campfire, candles, sea lanterns set into the floor between the
storeys (they light both), lanterns on chains (interiors.light_up places the fewest that light every cell).
Every size is an ESTIMATE.
"""
from __future__ import annotations

import citykit as K
import lothras_interiors as I

PAL = I.PAL
# ------------------------------------------------------------------ the hall (ESTIMATES)
U0 = 8                   # the Arcanum's inner wall stands 8 from the needle's axis (toward +x)
HALF = 13                # its side walls at 13 either side of the axis (the hall is 27 wide)
FOYER = 2                # the foyer runs 2 either side of the axis (5 wide); room walls at 3
UPPER = 6                # the upper floor's top is 6 above the ground floor's (floor blocks 5 up): 5-high rooms
PORTAL = 1               # the portal is 1 either side of the axis (3 doors)
PLAZA = (7, 3)           # a plaza in front of the portal kept clear of market houses: 7 deep, 3 either side
STAIR_FOOT = 20          # the stair up climbs toward the axis from 20 out to 15 out, 2 wide on the foyer's +z side
TABLE = (15, -8)         # the enchanting table (out from the axis, across)
RING = 2                 # its bookshelves at 2 (1-block gap: the game's rule for the most powerful enchantments)
GAP = 1                  # the ring left open 1 either side of the middle on the side toward the door
DESK_U = 24              # the reading desks, 24 out (a 2-wide walk between them and the stairwell's rail)
SHELF_ROWS = (11, 14, 17, 20)   # the library's bookshelf rows (out from the axis), 1 deep, 3 high, aisles 2 wide
WALL_LO, WALL_HI = PAL['wall'], PAL['wall_smooth']   # polished blackstone bricks below, smooth quartz above
FLOOR_UP = PAL['wood']   # the upper floor: warped planks
STAIRS = 'polished_blackstone_brick_stairs'
COUNTER = PAL['wall']


def plaza(cx, cz):
    """Cells kept clear of market houses in front of the portal (on the market tier)."""
    garden_r = 26
    return K.rect(cx + garden_r + 1, cz - PLAZA[1], cx + garden_r + PLAZA[0], cz + PLAZA[1])


def build(w, n, idx):
    """Build and furnish the Arcanum in the central needle n's hall under the garden. Yields (plan, building)."""
    cx, cz = n['cx'], n['cz']
    fy = n['tiers'][1][0]                     # the market tier's floor top (243)
    gfy, gr, _ = n['tiers'][2]                # the garden: floor top 255, radius 26
    top = gfy - 2                             # the hall's last air row (253) under the garden floor (254)
    hall = K.disc(cx, cz, gr) - K.perimeter(K.disc(cx, cz, gr))

    def at(u, v):
        return (cx + u, cz + v)
    inside = {(x, z) for x, z in hall if x - cx > U0 and abs(z - cz) < HALF}
    shell = {(x, z) for x, z in hall if (x - cx == U0 and abs(z - cz) <= HALF)
             or (abs(z - cz) == HALF and x - cx >= U0)}
    up = fy + UPPER
    for x, z in shell:                        # the Arcanum's own walls inside the hall, both storeys
        for y in range(fy, top + 1):
            w.put(x, y, z, WALL_LO if y < fy + 2 or y == up - 1 else WALL_HI)
    for x, z in inside:
        for y in range(fy, top + 1):
            w.remove(x, y, z)
        w.put(x, fy - 1, z, 'polished_blackstone' if (x + z) % 2 else 'calcite')
    # room walls on the ground floor (foyer to the enchanting chamber and to the lab), each with an opening
    for x, z in inside:
        v = z - cz
        if abs(v) == FOYER + 1:
            for y in range(fy, up - 1):
                w.put(x, y, z, WALL_LO if y < fy + 2 else WALL_HI)
    for u in (10, 11):
        for v in (-(FOYER + 1), FOYER + 1):
            for y in range(fy, fy + 3):
                w.remove(cx + u, y, cz + v)
            w.put(cx + u, fy + 3, cz + v, PAL['keystone'])
    # the floor between the storeys, open over the stair
    stair_cells = {(STAIR_FOOT - k, v) for k in range(6) for v in (1, 2)}
    opening = {(u, v) for u, v in stair_cells if u > STAIR_FOOT - 5}
    for x, z in inside:
        if (x - cx, z - cz) not in opening:
            w.put(x, up - 1, z, FLOOR_UP)
    for k in range(6):                        # the stair: 2 wide, one step per block, straight to the upper floor
        for v in (1, 2):
            x, z = cx + STAIR_FOOT - k, cz + v
            w.put(x, fy + k, z, STAIRS, facing='-x')
            for y in range(fy, fy + k):
                w.put(x, y, z, WALL_LO)
    # the portal through the terrace wall: 3 warped doors under a lintel, quartz pillar jambs, a keystone
    px = cx + gr
    for v in range(-PORTAL - 1, PORTAL + 2):
        for y in range(fy, fy + 4):
            w.remove(px, y, cz + v)
    for v in range(-PORTAL, PORTAL + 1):
        w.door(px, fy, cz + v, PAL['door'], facing='+x', hinge='left' if v < 0 else 'right')
        w.put(px, fy + 2, cz + v, PAL['trim_stairs'], facing='-x', half='top') if v else \
            w.put(px, fy + 2, cz + v, PAL['trim'])
    for v in (-PORTAL - 1, PORTAL + 1):
        for y in range(fy, fy + 4):
            w.put(px, y, cz + v, PAL['rib'])
    w.put(px, fy + 3, cz, PAL['keystone'])
    for v in range(-PORTAL, PORTAL + 1):
        w.put(px, fy + 3, cz + v, PAL['keystone'] if v == 0 else PAL['trim'])
    for v in (-PORTAL - 1, PORTAL + 1):         # a needle either side on the garden parapet
        x, z = px, cz + v
        for y in range(gfy, gfy + 3):
            w.put(x, y, z, PAL['rib'])
        w.put(x, gfy + 3, z, GOLDB)
        w.put(x, gfy + 4, z, PAL['finial'])
    b = dict(kind='arcanum', fy=fy, box=(cx + U0, cz - HALF, px, cz + HALF), round=None, h=top - fy + 1,
             door=(px, fy, cz), inside=(px - 1, fy, cz), outside=(px + 1, fy, cz), facing='+x', needle='central',
             prefer=None)
    n['buildings'].append(b)

    # ---------------------------------------------------------------- the plan
    ground = {c for c in inside if abs(c[1] - cz) != FOYER + 1 or (c[0] - cx) in (10, 11)}
    ground -= {at(u, v) for u, v in stair_cells}
    upper = {c for c in inside if (c[0] - cx, c[1] - cz) not in opening and (c[0] - cx, c[1] - cz) != (15, 1)
             and (c[0] - cx, c[1] - cz) != (15, 2)}
    box = ((cx + U0, fy - 1, cz - HALF), (px + 1, top + 1, cz + HALF))
    plan = I.Plan(w, 'arcanum', fy, ground, b['inside'], box, wide=True, name='the Arcanum')
    plan.index = idx
    plan.add_level(up, upper)
    plan.keep[fy] |= {at(u, v) for u in range(10, 26) for v in range(-FOYER, 1)} & ground
    plan.keep[fy] |= {at(u, v) for u in (10, 11) for v in range(-FOYER - 1, FOYER + 2)} & ground

    def put(u, v, block, y=fy, lvl=None, **props):
        x, z = at(u, v)
        w.put(x, y, z, block, **props)
        if lvl is not None:
            plan.occupy([(x, z)], lvl)

    # ---- the enchanting chamber (v <= -4)
    tu, tv = TABLE
    put(tu, tv, 'enchanting_table', lvl=fy)
    plan.use('enchanting table', at(tu, tv + 1))
    ring = [(tu + du, tv + dv) for du in range(-RING, RING + 1) for dv in range(-RING, RING + 1)
            if max(abs(du), abs(dv)) == RING]
    gap = [(tu + du, tv + RING) for du in range(-GAP, GAP + 1)]
    shelves = [c for c in ring if c not in gap]
    for u, v in shelves:
        put(u, v, PAL['shelf'], lvl=fy)
        put(u, v, PAL['shelf'], y=fy + 1)
    plan.keep[fy] |= {at(tu + du, tv + dv) for du in (-1, 0, 1) for dv in (-1, 0, 1)} - {at(tu, tv)}
    plan.keep[fy] |= {at(u, v) for u, v in gap}
    for du, dv in ((-1, -1), (1, -1), (-1, 1), (1, 1)):     # crying obsidian set in the floor at the diagonals
        put(tu + du, tv + dv, 'crying_obsidian', y=fy - 1)
        plan.lights.append((cx + tu + du, fy - 1, cz + tv + dv, 'crying_obsidian'))
    for u, v in ((tu - RING, tv - RING), (tu + RING, tv - RING), (tu - RING, tv + RING), (tu + RING, tv + RING)):
        put(u, v, PAL['candle'], y=fy + 2, candles=3)          # candles on the ring's corner shelves
        plan.lights.append((cx + u, fy + 2, cz + v, 'candle'))
    for u, v in ((9, -12), (9, -7), (21, -11)):                 # amethyst pillars crowned with end rods
        if at(u, v) in ground:
            put(u, v, 'amethyst_block', lvl=fy)
            put(u, v, 'amethyst_block', y=fy + 1)
            put(u, v, PAL['finial'], y=fy + 2)
            plan.lights.append((cx + u, fy + 2, cz + v, 'end_rod'))
    for u, v in ((22, -8),):
        if at(u, v) in ground:
            put(u, v, PAL['lectern'], lvl=fy, facing='-x')
            plan.use('lectern', at(u - 1, v))
    put(22, -6, PAL['chest'], lvl=fy, facing='-x')
    plan.use('lapis chest', at(21, -6))
    for u in range(12, 19):
        for v in (-4, -5):
            if at(u, v) in ground and w.get(cx + u, fy, cz + v) is None:
                put(u, v, 'purple_carpet')
    plan.rooms['enchanting chamber'] = (cx + tu, fy, cz + tv + RING + 1)
    plan.labels += [('Enchanting table, ringed by 26 bookshelves at the 1-block gap', (cx + tu + 0.5, fy + 1, cz + tv + 0.5)),
                    ('Crying obsidian in the floor at the diagonals', (cx + tu - 0.5, fy, cz + tv - 0.5)),
                    ('Amethyst pillars with end rods', (cx + 9.5, fy + 2.5, cz - 6.5))]

    # ---- the alchemy lab (v >= 4)
    row = 12
    lab = [('barrel', None), ('stand', None), ('cauldron', 'water'), ('stand', None), ('cauldron', 'water'),
           ('stand', None), ('barrel', None)]
    for k, (what, fill) in enumerate(lab):
        u = 11 + k
        if what == 'barrel':
            put(u, row, PAL['barrel'], lvl=fy, facing='+y')
            plan.tops.append((cx + u, fy + 1, cz + row))
        elif what == 'stand':
            put(u, row, COUNTER, lvl=fy)
            put(u, row, 'brewing_stand', y=fy + 1)
        else:
            put(u, row, 'cauldron', lvl=fy, fill=fill, level=3)
        put(u, row, 'item_frame', y=fy + 2, wall='+z', item='potion' if k % 2 else 'bottle')
        plan.use(what, at(u, row - 1))
    icons = ['blaze_powder', 'nether_wart', 'glowstone', 'redstone', 'sugar', 'spider_eye']
    for k, icon in enumerate(icons):                              # barrels of ingredients, each labelled
        v = 5 + k
        put(9, v, PAL['barrel'], lvl=fy, facing='+x')
        put(9, v, PAL['barrel'], y=fy + 1, facing='+x')
        put(10, v, 'item_frame', y=fy + 1, wall='-x', item=icon)
        plan.tops.append((cx + 9, fy + 2, cz + v))
        plan.use('ingredients', at(10, v))
    put(16, 7, 'soul_campfire', lvl=fy)                           # a cauldron bubbling over a soul campfire
    put(16, 7, 'cauldron', y=fy + 1, fill='water', level=3)
    plan.lights.append((cx + 16, fy, cz + 7, 'soul_campfire'))
    plan.use('cauldron', at(15, 7))
    plan.rooms['alchemy lab'] = (cx + 12, fy, cz + 6)
    plan.labels += [('Brewing stands on a blackstone counter, cauldrons between, potions in item frames',
                     (cx + 12.5, fy + 1.5, cz + row + 0.5)),
                    ('Barrels of ingredients, each labelled by an item frame', (cx + 10, fy + 1.5, cz + 7.5)),
                    ('Cauldron over a soul campfire', (cx + 16.5, fy + 1, cz + 7.5))]
    plan.rooms['foyer'] = (cx + 20, fy, cz - 1)
    plan.labels.append(('Stair to the library', (cx + 17.5, fy + 3, cz + 1.5)))

    # ---- the arcane library (upper floor)
    rail = [(u, 0) for u in range(16, STAIR_FOOT + 1)] + [(u, 3) for u in range(16, STAIR_FOOT + 1)] + \
        [(STAIR_FOOT + 1, v) for v in (0, 1, 2, 3)]
    for u, v in rail:
        if at(u, v) in upper:
            put(u, v, PAL['fence'], y=up, lvl=up)
    for u in SHELF_ROWS:
        for v in list(range(-HALF + 1, -5)) + list(range(6, HALF)):
            if at(u, v) in upper:
                for y in range(up, up + 3):
                    put(u, v, PAL['shelf'], y=y)
                plan.occupy([at(u, v)], up)
        for v in (-6, 6):
            if at(u, v) in upper:
                put(u, v, 'amethyst_cluster', y=up + 3)
        plan.use('bookshelves', at(u + 1, -8), up)
        plan.use('bookshelves', at(u + 1, 8), up)
    for v in (-2, 2):                                             # lecterns either side of the stair head
        put(9, v, PAL['lectern'], y=up, lvl=up, facing='+x')
        plan.use('lectern', at(10, v), up)
    for v in (-2, -1, 1, 2):                                      # reading desks by the portal end
        put(DESK_U, v, I.WOOD_SLAB, y=up, lvl=up, half='top')
        plan.tables.append((cx + DESK_U, up + 1, cz + v))
    for v in (-3, 3):
        put(DESK_U, v, I.WOOD_STAIRS, y=up, lvl=up, facing='-z' if v < 0 else '+z')
    plan.use('reading desk', at(DESK_U - 1, -1), up)
    plan.use('reading desk', at(DESK_U - 1, 1), up)
    for u in range(9, 25):
        for v in range(-4, 5):
            x, z = at(u, v)
            if (x, z) in upper and (x, z) not in plan.taken[up] and w.get(x, up, z) is None and abs(v) >= 3 \
                    and u < 22:
                w.put(x, up, z, 'purple_carpet')
    plan.rooms['library'] = (cx + 12, up, cz - 1)
    plan.labels += [('Arcane library: bookshelves 3 high, aisles 2 wide', (cx + 14.5, up + 2.5, cz - 9.5)),
                    ('Reading desks', (cx + DESK_U + 0.5, up + 1, cz + 0.5)),
                    ('Railed stairwell up from the foyer', (cx + 18.5, up + 1, cz + 0.5)),
                    ('Lecterns at the stair head', (cx + 9.5, up + 1, cz + 2.5)),
                    ('Amethyst clusters on the shelf ends', (cx + SHELF_ROWS[1] + 0.5, up + 3.3, cz + 6.5))]

    # ---- light: the fewest of these, themed, until every cell is lit
    cands = []
    for x, y, z in plan.tops:
        cands.append(I.candidate((x, y, z), PAL['finial'], 14, 0, what='end rod on a barrel'))
    for x, y, z in plan.tables:
        cands.append(I.candidate((x, y, z), PAL['candle'], 12, 0, {'candles': 4}, what='candles on the desk'))
    for x, z in sorted(ground - plan.taken[fy] - plan.keep[fy]) + sorted(plan.keep[fy] - _ring(at, tu, tv)):
        if (x, z) in upper and w.get(x, up - 1, z) is not None and w.get(x, up - 1, z).name == FLOOR_UP:
            cands.append(I.candidate((x, up - 1, z), 'sea_lantern', 15, 1, replace=True,
                                     what='sea lantern set in the floor between the storeys'))
    for x, z in sorted(upper - plan.taken[up]):
        cands.append(I.hanging(plan, x, z, top + 1, pref=2, drop=4, fy=up))
    for x, z in sorted(ground - plan.taken[fy]):
        if (x, z) not in upper:
            cands.append(I.hanging(plan, x, z, top + 1, pref=2, drop=4))
    for u in SHELF_ROWS:
        for v in (-12, -11, 11, 12):
            if at(u, v) in upper:
                x, z = at(u, v)
                cands.append(I.candidate((x, up + 3, z), PAL['finial'], 14, 0, what='end rod on a bookshelf'))
    I.light_up(plan, cands)
    plan.labels.append(('Portal from the market tier: 3 warped doors, quartz pillar jambs',
                        (px + 1, fy + 2, cz + 0.5)))
    yield plan, b


GOLDB = PAL['gold']


def _ring(at, tu, tv):
    return {at(tu + du, tv + dv) for du in (-1, 0, 1) for dv in (-1, 0, 1)}

