"""Lothras: the covered bazaar in the hall under the market tier of the central needle.

USER: "What could we fill the bottom floor of the large central building with? Like y230 or 229. Feels like a large
market or little shops could be interesting." Then: "Can you make a bazaar with like inside buildings and shops inside
it, around the outside sections? Like a mall inside around the sides, if there is room. Then the little huts like you
have, on the inside section not in the double buildings." And, standing feedback on every interior: "make sure to
leave walking paths through the areas. Sometimes you have put too many things close together with no room to walk",
with good, creative, themed lighting.

The bottom floor is the hall round the central stair house: floor top y 230 (floor blocks y 229), inside the market
tier's terrace wall (73 across: the perimeter of a disc of radius 37), 12 high under the market floor (y 242). It is
a covered bazaar, laid out round its walks first, from the middle out:

- **Plaza** round the stair house and its door, clear.
- **Huts:** one ring of 8 open-front huts 5 x 5 round the plaza, facing it: a counter with candles and wares, a
  striped wool awning, a lantern, item frames showing the wares, and the trade's Bedrock villager job block with its
  vendor behind the counter (villagers are placed by hand from the export's notes). Nothing stands in front of a
  counter for 2 blocks.
- **Loop and mall walk:** a loop 4 wide round the huts, a row of lamp posts, then the mall walk 4 wide in front of the
  shopfronts: 9 blocks of walk between the huts and the shops in all.
- **The mall:** everything from MALL_FRONT out to the terrace wall is a ring of walk-in shops, cut by party walls,
  each a room of at least 5 x 5 with a shopfront on the mall walk (a warped door, display windows of cyan glass
  panes, an item frame over the door showing the trade), furnished by the interiors kit (the trade's job block and its
  vendor, a counter, barrels of wares under item frames, storage) round a walk 2 wide, and lit to level 8. The ring
  opens for the four gateways (the old one on -z and three new ones, each 3 wide and 3 high under a chiseled blackstone
  band with three warped doors; a new one moves along the wall until the lowest ring's walk in front of it is clear)
  with an aisle 5 wide from each to the plaza, and for the two balcony flights.
- **Balcony:** the shops' roofs are one deck at y 236 (floor blocks y 235), an upper mall walk round the hall behind a
  warped fence railing, reached by two straight flights of quartz stairs that climb through gaps in the shop ring.
  On it, a few upper walk-in shops against the wall, and on the +x side a **tea house**: a kitchen against the wall
  (smokers, and kettles: cauldrons over campfires) behind a quartz counter with two cooks, and tea tables along the
  railing overlooking the huts.
- **Light:** lamp posts between the loop and the mall walk, lanterns on long chains from the ceiling over the walks
  and the gallery, lanterns hung under the deck over the gateway passages, a lantern and candles in every hut, and
  each shop lit by its own lanterns and candles. The floor sea lanterns the other halls have are left out here.
  Every cell a player stands on (both levels, the flights and every shop) has block light I.MIN_LIGHT or more
  (blockrender.light, Bedrock levels).

The hall and every shop are recorded as interiors (kinds 'bazaar', 'mall shop'), so tests/test_lothras_interiors.py
walks and lights them with the others; tests/test_lothras_bazaar.py checks huts, shops, walks, gateways, balcony and
light. Every size is an ESTIMATE (a design choice) unless marked; the hall's own sizes are counted from the city
(lothras.TIERS, WELL_R). Bedrock blocks only (the user plays Bedrock); item frames and villagers are entities.
"""
from __future__ import annotations

import functools
import heapq
import math

import citykit as K
import lothras_interiors as I
from blockrender.light import block_light, feet_cell
from blockrender.walk import Walker

PAL = I.PAL

# ------------------------------------------------------------------ the hall (counted from the city)
WELL = 4.65              # the stair house's outer wall (lothras.WELL_R + 1): its floor is not the bazaar's
# ------------------------------------------------------------------ gateways (ESTIMATES)
GATE_SIDES = ('-z', '+x', '+z', '-x')   # the old gateway (-z, lothras.gateway) and three new ones
GATE_HALF = 1            # 3 wide, as the old one (lothras.GATE_W)
GATE_H = 3               # 3 high under the band (lothras.GATE_H)
GATE_SHIFTS = (0, 3, -3, 4, -4, 5, -5, 6, -6)   # blocks along the wall a new gateway may move to find a clear way out
GATE_CLEAR = 6           # the way out must be clear this many rows beyond the wall (lothras.GATE_CLEAR)
# ------------------------------------------------------------------ walking room (ESTIMATES; USER: "leave walking paths")
AISLE_HALF = 2           # the straight aisles to the gateways: 5 wide (2 either side of the gateway's middle)
AISLE_MARGIN = 0         # huts may stand right at an aisle's edge (it stays 5 wide)
PLAZA_R = 9.5            # a clear plaza round the stair house (its wall at 4.65): 5 blocks of floor all round
LOOP = (17, 21)          # the loop round the huts: 4 wide (cells this far from the axis)
POST_R = 21.5            # a row of lamp posts between the loop and the mall walk ...
POST_EVERY = 15          # ... one every 15 degrees (off the aisles and the flights' feet) ...
POST_DIAG = 20           # ... but none within 20 degrees of a diagonal, where the walks run slantwise across the grid
                         # and a post would pinch the way a player 2 blocks wide takes round it
MALL_WALK = (22, 26)     # the mall walk in front of the shopfronts: 4 wide
MALL_FRONT = 26          # the shop ring starts this far from the axis (to the terrace wall) ...
MALL_GRID = 3            # ... its front drawn on a grid of 3 x 3 blocks, so every shopfront is straight runs of 3 or
MALL_Q = 27.5            # more (a door between two windows); a grid block is in the ring when its middle is this far
                         # out (so no ring cell is nearer than MALL_FRONT: the mall walk keeps its 4)
FRONT_CLEAR = 2          # rows kept clear in front of every hut counter
BOOTH_GAP = 1            # huts stand at least this far apart
# ------------------------------------------------------------------ huts (ESTIMATES)
BOOTH = 5                # footprint 5 x 5: posts, counter, the vendor's row, job block and stock, back wall
RINGS = (('hut', 12.5),)  # one ring of huts, their middles this far from the axis, facing the plaza
PER_RING = 8             # huts in the ring
AWNINGS = (('cyan_wool', 'white_wool'), ('purple_wool', 'white_wool'), ('blue_wool', 'light_blue_wool'),
           ('black_wool', 'white_wool'), ('magenta_wool', 'purple_wool'), ('light_blue_wool', 'white_wool'),
           ('cyan_wool', 'light_blue_wool'), ('gray_wool', 'white_wool'))   # Nightstone Moon colours, striped
# Each trade: name, job block (its props), the villager profession that job block gives in Bedrock, the item frame
# icons (main, two more), a block on the counter (None: a flat item frame), the stock beside the job block.
# The huts hold the market-stall trades (food and small goods, bought over a counter); the mall the crafts.
TRADES = {
    'hut': [
        ('butcher', 'smoker', {'lit': True}, 'butcher', ('raw_meat', 'raw_chicken', 'food'), None,
         ('barrel', 'hay_block')),
        ('poulterer', 'smoker', {'lit': True}, 'butcher', ('egg', 'raw_chicken', 'feather'), None,
         ('hay_block', 'barrel')),
        ('spice and tea merchant', 'composter', {'level': 0.8}, 'farmer', ('sugar', 'wheat_seeds', 'beetroot_seeds'),
         ('flower_pot', {'plant': 'azure_bluet'}), ('barrel', 'barrel')),
        ('chandler and charms', 'brewing_stand', {}, 'cleric', ('redstone', 'lapis', 'glowstone'), None,
         ('barrel', 'chest')),
        ('scribe and bookbinder', 'lectern', {}, 'librarian', ('enchanted_book', 'paper', 'feather'),
         ('bookshelf', {}), ('bookshelf', 'barrel')),
        ('cartographer', 'cartography_table', {}, 'cartographer', ('compass', 'paper', 'banner_pattern'), None,
         ('barrel', 'chest')),
        ('dyer', 'loom', {}, 'shepherd', ('dye_blue', 'dye_red', 'dye_yellow'), ('cyan_wool', {}),
         ('purple_wool', 'light_blue_wool')),
        ('curio dealer', 'brewing_stand', {}, 'cleric', ('ghast_tear', 'totem', 'nether_star'),
         ('amethyst_cluster', {}), ('chest', 'barrel')),
    ],
}
# The mall shops' trades, in order round the ring (job block, its props, profession, icons: over the door, wares).
MALL_TRADES = [
    ('stonemason', 'stonecutter', {}, 'mason', ('saw', 'pickaxe', 'iron_ingot')),
    ('toolsmith', 'smithing_table', {}, 'toolsmith', ('shovel', 'hoe', 'axe')),
    ('armourer', 'blast_furnace', {'lit': True}, 'armorer', ('chestplate', 'shield', 'iron_ingot')),
    ('cutler and bladesmith', 'grindstone', {'axis': 'x'}, 'weaponsmith', ('sword', 'axe', 'iron_ingot')),
    ('fletcher and bowyer', 'fletching_table', {}, 'fletcher', ('bow', 'arrow', 'feather')),
    ('leatherworker', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker', ('leather', 'lead', 'chestplate')),
    ('saddler and farrier', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker', ('saddle', 'horse_armor', 'lead')),
    ('provisioner', 'barrel', {'facing': '+y'}, 'fisherman', ('food', 'potato', 'carrot')),
    ('bellfounder and lampsmith', 'blast_furnace', {'lit': True}, 'armorer', ('gold_ingot', 'iron_ingot', 'netherite_ingot')),
    ('fishmonger', 'barrel', {'facing': '+y'}, 'fisherman', ('food', 'bone_meal', 'egg')),
    ('crossbow and trident maker', 'fletching_table', {}, 'fletcher', ('crossbow', 'trident', 'arrow')),
    ('seed and grain merchant', 'composter', {'level': 0.5}, 'farmer', ('wheat', 'wheat_seeds', 'pumpkin_seeds')),
    ('glassblower and bottler', 'brewing_stand', {}, 'cleric', ('bottle', 'potion', 'glowstone')),
    ('ironmonger', 'smithing_table', {}, 'toolsmith', ('iron_ingot', 'shears', 'pickaxe')),
    ('tailor and hatter', 'loom', {}, 'shepherd', ('wool_blue', 'wool_white', 'dye_yellow')),
    ('quarry and tile merchant', 'stonecutter', {}, 'mason', ('pickaxe', 'shovel', 'saw')),
    ('shieldwright', 'grindstone', {'axis': 'x'}, 'weaponsmith', ('shield', 'sword', 'iron_ingot')),
    ('gunpowder and fireworks', 'cartography_table', {}, 'cartographer', ('gunpowder', 'paper', 'dye_red')),
    ('horse dealer', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker', ('diamond_horse_armor', 'gold_horse_armor', 'saddle')),
    ('gem cutter', 'smithing_table', {}, 'toolsmith', ('diamond', 'emerald', 'gold_ingot')),
]
UPPER_TRADES = [   # the upper shops off the balcony
    ('enchanted books and scrolls', 'lectern', {}, 'librarian', ('enchanted_book', 'paper', 'lapis')),
    ('rare curios and relics', 'brewing_stand', {}, 'cleric', ('elytra', 'ghast_tear', 'totem')),
    ('charts and globes', 'cartography_table', {}, 'cartographer', ('map', 'compass', 'banner_pattern')),
    ('fine tack and harness', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker', ('saddle', 'lead', 'leather')),
    ('weaver of banners', 'loom', {}, 'shepherd', ('banner_pattern', 'wool_blue', 'dye_white')),
]
SHOP_ARC = 21            # degrees of shopfront per shop (about 9 blocks along the front), the ring divided evenly
SHOP_MIN = 5             # every shop's room holds a clear square this big
SHOP_WALL, SHOP_BASE, SHOP_BAND = PAL['wall_smooth'], PAL['wall'], PAL['trim']   # party walls; shopfront base, lintel
SHOP_GLASS = PAL['glass']            # display windows: cyan stained glass panes
# ------------------------------------------------------------------ the balcony, upper shops, tea house (ESTIMATES)
BAL_RISE = 6             # the deck's floor top is 6 over the hall floor (y 236): the shops are 5 high inside
UPPER_R = 30             # upper shops: deck cells this far out or more, against the wall ...
UPPER_AT = (70, 112, 205, 250)   # ... centred at these angles (degrees, 0 = +x, 90 = +z) ...
UPPER_HALF = 11          # ... 11 degrees either side ...
UPPER_CLEAR = 3          # ... and no nearer the railing than this (in x and z): the gallery in front stays 3 wide
TEA_HALF = 15            # the tea house on the +x side: 15 either side of the axis ...
TEA_U0 = 26              # ... its deck reaching out over the mall walk to here (4 of headroom under it)
TEA_COUNTER = 33         # the tea counter's line (from the axis), the cooks behind it, the kitchen against the wall
TEA_KITCHEN = 7          # the kitchen and counter run 7 either side of the axis (counters return at 8 to the wall)
TEA_TABLES = 28          # the tea tables stand just inside the railing, a walk 4 wide between them and the counter
TEA_SETS = (-10, -6, -2, 2, 6)   # each a chair, a table and a chair, from these rows
TEA_COOKS = (-4, 4)      # rows of the two cooks (villagers) behind the counter
KITCHEN = ('smoker', 'barrel', 'kettle')   # along the wall, repeated: a kettle is a cauldron over a campfire
FLIGHTS = (('+x', -15), ('-x', 13))   # straight flights up to the deck through gaps in the shop ring: side, first row
FLIGHT_W = 3             # 3 stairs wide
FLIGHT_APPROACH = 2      # rows kept clear at the foot of a flight
# ------------------------------------------------------------------ light (ESTIMATES; USER: "be creative with sources")
FLOOR_DROP = 2           # lanterns hang 2 over the hall floor (y 232, just over head height), on chains
BAL_DROP = 2             # and 2 over the balcony (y 238)
LIGHT_LINES = (7, 19, 24, 28.5)   # rings over the plaza, the loop, the mall walk and the gallery (and the aisles'
                                  # middles): the lanterns hang on these lines first
STEP = PAL['trim_stairs']            # the flights: smooth quartz stairs, as the city's flights
FLIGHT_FILL = PAL['wall']            # on polished blackstone bricks
DECK = PAL['wood']                   # the deck over the shops: warped planks
RAIL = PAL['fence']                  # its railing: warped fence
POST = PAL['fence']                  # lamp posts: warped fence, a lantern on top
BOOTH_WALL, BOOTH_POST = PAL['wood'], PAL['fence']
COUNTER, TEA_COUNTER_BLOCK = PAL['wood_slab'], PAL['trim_slab']
TEA_TABLE, TEA_CHAIR = 'spruce_slab', 'spruce_stairs'   # brown wood, so the tea tables read on the warped deck (chosen)


def side_axes(side):
    """(out, along) unit steps for a side: out through the wall, along it (the gateway shift's direction)."""
    d = I.DIR[side]
    return d, (-d[1], d[0])


def gate_cell(cx, cz, wall, side, s):
    """The terrace wall's cell on side `side`, `s` along it from the axis."""
    d, t = side_axes(side)
    for r in range(45, 25, -1):
        c = (cx + d[0] * r + t[0] * s, cz + d[1] * r + t[1] * s)
        if c in wall:
            return c, r
    return None, None


# ------------------------------------------------------------------ before the door pass
def prepare(w, n, band):
    """The bazaar's gateways and its building record (before lothras.doors, lawns and street life). The old -z gateway
    stays where it is; each new one takes the first shift in GATE_SHIFTS whose way out onto the lowest ring is clear
    (GATE_CLEAR rows of floor with nothing standing on them). Every gateway gets three warped doors under a quartz
    brick transom; its way out is kept clear of lawns and street life (n['blocked'], n['ways'])."""
    cx, cz, fy = n['cx'], n['cz'], n['fy']
    nr = n['tiers'][1][1]
    wall = K.perimeter(K.disc(cx, cz, nr))
    gates, skipped = {}, []
    for side in GATE_SIDES:
        d, t = side_axes(side)
        pick = None
        for c in ((0,) if side == '-z' else GATE_SHIFTS):
            cells = [gate_cell(cx, cz, wall, side, s) for s in range(c - GATE_HALF, c + GATE_HALF + 1)]
            if any(g is None for g, _ in cells):
                continue
            ok = side == '-z'
            if not ok:
                ok = True
                for (gx, gz), r in cells:
                    for k in range(1, GATE_CLEAR + 1):
                        x, z = gx + d[0] * k, gz + d[1] * k
                        if w.get(x, fy - 1, z) is None or any(w.get(x, y, z) is not None for y in range(fy, fy + GATE_H)):
                            ok = False
                    for y in range(fy, fy + GATE_H):        # the wall itself, not a stair or a lamp already there
                        b = w.get(gx, y, gz)
                        if b is not None and b.name not in ('quartz_bricks', 'polished_blackstone_bricks',
                                                            'cyan_stained_glass'):
                            ok = False
            if ok:
                pick = (c, cells)
                break
        if pick is None:
            skipped.append(side)
            continue
        c, cells = pick
        for k, ((gx, gz), r) in enumerate(cells):
            for y in range(fy, fy + GATE_H):
                w.remove(gx, y, gz)
            w.put(gx, fy + GATE_H, gz, band)
            w.door(gx, fy, gz, PAL['door'], facing=side, hinge='left' if k == 0 else 'right')
            w.put(gx, fy + 2, gz, PAL['trim'])
        (mx, mz), mr = cells[GATE_HALF]
        way = set()
        for s in range(c - AISLE_HALF, c + AISLE_HALF + 1):
            for r in range(mr - 8, mr + GATE_CLEAR + 1):
                way.add((cx + d[0] * r + t[0] * s, cz + d[1] * r + t[1] * s))
        n['blocked'] |= way
        n['ways'] |= way
        gates[side] = dict(shift=c, cells=[g for g, _ in cells], mid=(mx, fy, mz),
                           inside=(mx - d[0], fy, mz - d[1]), outside=(mx + d[0], fy, mz + d[1]))
    g = gates['-z']
    b = dict(kind='bazaar', fy=fy, box=None, round=(cx, cz, nr), h=n['tiers'][1][0] - 1 - fy, door=g['mid'],
             inside=g['inside'], outside=g['outside'], facing='-z', needle=n.get('name', 'central'), prefer=None)
    n['buildings'].append(b)
    n['bazaar'] = dict(gates=gates, skipped=skipped)
    return b


# ------------------------------------------------------------------ booths
def booth_frame(cu, cv, face):
    """cell(a, d) of a booth whose middle is (cu, cv) and whose front looks toward `face`: a across (-2..2), d in
    from the front (0: the posts and the customers' row, 1: counter, 2: vendor, 3: job block, 4: back wall)."""
    fx, fz = face
    return functools.partial(_booth_cell, cu, cv, -fz, fx, fx, fz)   # a partial, not a closure: the city is pickled


def _booth_cell(cu, cv, tx, tz, fx, fz, a, d):
    return (cu + tx * a - fx * (d - 2), cv + tz * a - fz * (d - 2))


def inward(th):
    """The cardinal step from a point at angle th (radians) toward the axis."""
    c, s = math.cos(th), math.sin(th)
    if abs(c) >= abs(s):
        return (-1 if c > 0 else 1, 0)
    return (0, -1 if s > 0 else 1)


def booth_shape(cx, cz, R, th):
    cu, cv = int(round(R * math.cos(th))), int(round(R * math.sin(th)))
    face = inward(th)
    cell = booth_frame(cx + cu, cz + cv, face)
    foot = {cell(a, d) for a in range(-2, 3) for d in range(BOOTH)}
    front = {cell(a, d) for a in range(-2, 3) for d in range(-FRONT_CLEAR, 0)} | {cell(a, 0) for a in (-1, 0, 1)}
    return dict(cell=cell, face=face, foot=foot, front=front, mid=(cx + cu, cz + cv), angle=math.degrees(th) % 360)


def grow(cells, k):
    return {(x + i, z + j) for x, z in cells for i in range(-k, k + 1) for j in range(-k, k + 1)}


def place_booths(cx, cz, hall, forbid_ring, forbid_front):
    """PER_RING booths in each ring where they fit between the walks: every place a booth fits (its footprint on free
    floor, off the walks; its front rows on the hall floor and off the booths already placed) is found, then booths are
    packed round the ring from each start in turn (each the first fit BOOTH_GAP clear of the last); the start that packs
    the most wins, and the booths with the least room either side are dropped until PER_RING are left."""
    booths = []
    taken, fronts = set(), set()

    def clash(a, b):
        return grow(a['foot'], BOOTH_GAP) & b['foot'] or a['front'] & b['foot'] or b['front'] & a['foot']
    for ring, R in RINGS:
        bad = forbid_ring[ring]
        fits = []
        for k in range(0, 3600, 5):
            bo = booth_shape(cx, cz, R, math.radians(k * 0.1))
            if bo['foot'] <= hall and not bo['foot'] & bad and bo['front'] <= hall and not bo['front'] & forbid_front \
                    and not grow(bo['foot'], BOOTH_GAP) & taken and not bo['foot'] & fronts and not bo['front'] & taken:
                fits.append(bo)
        best = []
        for i in range(len(fits)):
            chosen = []
            for bo in fits[i:] + fits[:i]:
                if not any(clash(bo, o) for o in chosen):
                    chosen.append(bo)
            if len(chosen) > len(best):
                best = chosen
        assert len(best) >= PER_RING, f'room for only {len(best)} {ring} booths'

        def room(lst, j):
            ang = sorted(bo['angle'] for bo in lst)
            a = lst[j]['angle']
            k = ang.index(a)
            return min((a - ang[k - 1]) % 360, (ang[(k + 1) % len(ang)] - a) % 360)
        while len(best) > PER_RING:
            best.pop(min(range(len(best)), key=lambda j: room(best, j)))
        for bo in best:
            bo['ring'] = ring
            booths.append(bo)
            taken |= bo['foot']
            fronts |= bo['front']
    return booths


def build_booth(w, bo, fy):
    """A booth: fence posts and plank walls, a counter with candles and wares, the trade's job block between its
    stock, the vendor's place, item frames on the back wall, a lantern under a striped wool awning."""
    cell = bo['cell']
    _, job, props, _, icons, ware, stock = bo['trade']
    front, back = I.name_of(bo['face']), I.name_of((-bo['face'][0], -bo['face'][1]))
    for a in (-2, 2):
        x, z = cell(a, 0)
        for y in range(fy, fy + 3):
            w.put(x, y, z, BOOTH_POST)
        for d in range(1, BOOTH):
            x, z = cell(a, d)
            w.put(x, fy, z, BOOTH_WALL)
            w.put(x, fy + 1, z, BOOTH_WALL)
            w.put(x, fy + 2, z, BOOTH_POST if d < BOOTH - 1 else BOOTH_WALL)
    for a in range(-1, 2):
        x, z = cell(a, BOOTH - 1)
        for y in range(fy, fy + 3):
            w.put(x, y, z, BOOTH_WALL)
    for a in range(-1, 2):                            # the counter
        x, z = cell(a, 1)
        w.put(x, fy, z, COUNTER, half='top')
    x, z = cell(-1, 1)
    w.put(x, fy + 1, z, 'item_frame', wall='-y', item=icons[0])
    x, z = cell(0, 1)
    w.put(x, fy + 1, z, PAL['candle'], candles=3)
    x, z = cell(1, 1)
    if ware:
        w.put(x, fy + 1, z, ware[0], **ware[1])
    else:
        w.put(x, fy + 1, z, 'item_frame', wall='-y', item=icons[2])
    jp = dict(props)
    if job in ('smoker', 'blast_furnace', 'loom', 'lectern'):
        jp['facing'] = front
    x, z = cell(0, 3)
    w.put(x, fy, z, job, **jp)
    bo['job'] = (x, fy, z)
    for a, s in zip((-1, 1), stock):
        x, z = cell(a, 3)
        w.put(x, fy, z, s, **({'facing': '+y'} if s == 'barrel' else {'facing': front} if s == 'chest' else {}))
    x, z = cell(0, 2)
    w.put(x, fy, z, 'villager', facing=front)
    bo['vendor'] = (x, fy, z)
    bo['frames'] = []
    for a, y, icon in ((0, fy + 2, icons[0]), (-1, fy + 1, icons[1]), (1, fy + 1, icons[2])):
        x, z = cell(a, 3)
        w.put(x, y, z, 'item_frame', wall=back, item=icon)
        bo['frames'].append(((x, y, z), icon))
    x, z = cell(1, 2)
    w.put(x, fy + 2, z, 'lantern', hanging=True)
    bo['lantern'] = (x, fy + 2, z)
    bo['candles'] = (cell(0, 1)[0], fy + 1, cell(0, 1)[1])
    for a in range(-2, 3):                            # the awning, striped front to back, over the customers' row too
        for d in range(-1, BOOTH):
            x, z = cell(a, d)
            w.put(x, fy + 3, z, bo['awning'][(a + 2) % 2])
    bo['use'] = cell(0, 0)


# ------------------------------------------------------------------ the balcony's flights
def flight_cells(cx, cz, side, v0, band):
    """A straight flight 3 wide climbing toward `side` (on rows v0..v0+2 across it) through a gap in the shop ring:
    its foot where all three rows have reached the ring (`band`), BAL_RISE stairs up, then the landing on the deck.
    Returns the stairs [((x, z), k)] (k: rise), the landing, the approach rows at its foot, the rows' cells under the
    landing out to the wall (solid), and the gap (every cell of the rows in the ring)."""
    d, t = side_axes(side)
    at = functools.partial(_flight_at, cx, cz, d, t)   # a partial, not a closure: the city is pickled
    rows = [s for s in range(v0, v0 + FLIGHT_W)] if side in ('+x', '-z') else [-s for s in range(v0, v0 + FLIGHT_W)]
    foot = max(next(r for r in range(0, 40) if at(r, s) in band) for s in rows)
    land = foot + BAL_RISE
    stairs = [(at(foot + k, s), k) for k in range(BAL_RISE) for s in rows]
    landing = {at(land + j, s) for j in range(2) for s in rows}
    approach = {at(foot - j, s) for j in range(1, FLIGHT_APPROACH + 1) for s in rows}
    under = {at(r, s) for r in range(land, 45) for s in rows} & band
    gap = {at(r, s) for r in range(0, 45) for s in rows} & band
    top = {c for c, k in stairs if k == BAL_RISE - 1}
    return dict(side=side, stairs=stairs, landing=landing, approach=approach, top=top, under=under, gap=gap,
                cells={c for c, _ in stairs}, rows=rows, at=at, land=land, foot=foot)


def _flight_at(cx, cz, d, t, r, s):
    return (cx + d[0] * r + t[0] * s, cz + d[1] * r + t[1] * s)


# ------------------------------------------------------------------ the mall: cutting the ring into shops
def components(cells):
    """The 4-connected components of a set of (x, z) cells, largest first."""
    left, out = set(cells), []
    while left:
        s = left.pop()
        comp, todo = {s}, [s]
        while todo:
            x, z = todo.pop()
            for dx, dz in I.DIR.values():
                q = (x + dx, z + dz)
                if q in left:
                    left.discard(q)
                    comp.add(q)
                    todo.append(q)
        out.append(comp)
    return sorted(out, key=lambda c: (-len(c), min(c)))


def square_fits(cells, k):
    """Whether a clear square k x k lies in `cells`."""
    for x, z in cells:
        if all((x + i, z + j) in cells for i in range(k) for j in range(k)):
            return True
    return False


def arc_of(cx, cz, cells):
    """(start, length) in degrees of the arc a set of cells spans round the axis (less than a half turn)."""
    angs = sorted(math.degrees(math.atan2(z - cz, x - cx)) % 360 for x, z in cells)
    gaps = [((angs[(i + 1) % len(angs)] - angs[i]) % 360, i) for i in range(len(angs))]
    g, i = max(gaps)
    start = angs[(i + 1) % len(angs)]
    return start, 360 - g


def cut_line(cx, cz, band, th):
    """A party wall at angle th (degrees): the ring's cells along a ray out from the axis, 4-connected (a diagonal step
    gets a corner cell, so no gap is left to squeeze through)."""
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    out, last = set(), None
    for i in range(int((MALL_FRONT - 2) * 20), 40 * 20):
        r = i / 20
        cell = (int(math.floor(cx + 0.5 + r * c)), int(math.floor(cz + 0.5 + r * s)))
        if last is not None and cell != last and cell[0] != last[0] and cell[1] != last[1]:
            out.add((cell[0], last[1]))
        out.add(cell)
        last = cell
    return out & band


def cut_shops(cx, cz, band, hall, min_sq):
    """Cut the ring of cells `band` (already open for the gateways and flights) into shops: its walls are the ring's
    cells beside the rest of the hall (shopfronts and the gaps' sides), then each arc between the gaps is split by
    party walls into about one shop per SHOP_ARC degrees, fewer where a shop would not hold a clear square min_sq.
    Returns (shops [cells], walls, party walls)."""
    walls = {c for c in band if any((c[0] + dx, c[1] + dz) in hall and (c[0] + dx, c[1] + dz) not in band
                                    for dx, dz in I.DIR.values())}
    shops, party = [], set()
    for arc in components(band - walls):
        if not square_fits(arc, min_sq):
            walls |= arc                              # a sliver between a gap and the wall: solid
            continue
        start, length = arc_of(cx, cz, arc)
        for k in range(max(1, int(round(length / SHOP_ARC))), 0, -1):
            cuts = set()
            for i in range(1, k):
                cuts |= cut_line(cx, cz, band, start + length * i / k)
            parts = [p for p in components(arc - cuts)]
            big = [p for p in parts if square_fits(p, min_sq)]
            if len(big) == k:
                for p in parts:
                    if p not in big:
                        cuts |= p
                party |= cuts & arc
                shops += big
                break
    return shops, walls, party


def door_spot(cx, cz, cells, walls, walk):
    """The best door for a shop: a wall cell straight between a cell of the shop and a cell of the walk outside, nearest
    the shop's middle. Either side of the door must be solid (a door is a thin panel: an open cell beside it would
    let a player past it): wall already, or a cell of the shop that becomes wall (a stepped front on a diagonal); the
    fewest such cells win. The cell inside keeps a neighbour of the shop beside it (a 2-wide way in).
    Returns (door, inside, outside, facing, cells made wall) as (x, z), or None."""
    mx = sum(x for x, _ in cells) / len(cells)
    mz = sum(z for _, z in cells) / len(cells)
    best = None
    for x, z in walls:
        for name, (dx, dz) in I.DIR.items():
            ins, out = (x - dx, z - dz), (x + dx, z + dz)
            if ins not in cells or out not in walk:
                continue
            sides = [(x + tx, z + tz) for tx, tz in I.perp((dx, dz))]
            if any(c in walk for c in sides):
                continue
            steal = {c for c in sides if c in cells}
            if not any((ins[0] + tx, ins[1] + tz) in cells - steal for tx, tz in I.perp((dx, dz))):
                continue
            key = (len(steal), math.hypot(ins[0] - mx, ins[1] - mz), x, z)
            if best is None or key < best[0]:
                best = (key, (x, z), ins, out, name, steal)
    return best[1:] if best else None


def front_of(cells, walls, walk):
    """The shop's shopfront: its wall cells that face the walk."""
    near = {(x + dx, z + dz) for x, z in cells for dx, dz in I.DIR.values()} | \
           {(x + dx, z + dz) for x, z in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    return {c for c in walls & near if any((c[0] + dx, c[1] + dz) in walk for dx, dz in I.DIR.values())}


SMITHS = ('armorer', 'toolsmith', 'weaponsmith', 'mason')


def job_item(trade):
    """The trade's job block with its vendor standing beside it against the wall (the use face: in front of the job
    block)."""
    name, job, props, prof, icons = trade

    def place(plan, cells, d, fy):
        (vx, vz), (x, z) = cells
        p = dict(props)
        if job in ('smoker', 'blast_furnace', 'loom', 'lectern'):
            p['facing'] = I.name_of(d)
        if job == 'grindstone':
            p['axis'] = 'x' if d[0] == 0 else 'z'
        plan.w.put(x, fy, z, job, **p)
        plan.w.put(vx, fy, vz, 'villager', facing=I.name_of(d))
        plan.job, plan.vendor = (x, fy, z), (vx, fy, vz)
    return I.Item(f'{job.replace("_", " ")} (job block) and vendor', 2, place, where='far', use='mid',
                  label=f'{job.replace("_", " ").capitalize()} and the vendor')


def shop_lights(plan, prof, ceil):
    """Light that fits the trade, as two lists of candidates: the trade's own first (forge lanterns on chains for the
    smiths, soul lanterns on the stock for the clerics' brewers and curio sellers, candles on the counter and lanterns on
    the stock for the scribes and chart-makers, lanterns standing on the stock for the rest), then plain lanterns on
    chains for whatever the first leave dark."""
    fy = plan.fy
    free = sorted(plan.levels[fy] - plan.taken[fy])
    candles = [I.candidate((x, y, z), PAL['candle'], 12, 0, {'candles': 4}, what='candles on the counter')
               for x, y, z in plan.tables]
    tops = [I.candidate((x, y, z), 'lantern', 15, 1, what='lantern standing on the stock') for x, y, z in plan.tops]
    if prof in SMITHS:
        own = [dict(I.hanging(plan, x, z, ceil, pref=0, fy=fy), what='forge lantern on chains') for x, z in free]
    elif prof == 'cleric':
        own = [I.candidate((x, y, z), 'soul_lantern', 10, 0, what='soul lantern standing on the stock')
               for x, y, z in plan.tops] + candles
    elif prof in ('librarian', 'cartographer'):
        own = candles + tops
    else:
        own = tops + candles
    rest = [I.hanging(plan, x, z, ceil, pref=2, fy=fy) for x, z in free]
    return own, rest


def furnish_mall_shop(w, idx, s, fy, ceil, seed):
    """A walk-in shop: its job block and vendor, a counter of goods, barrels of wares under item frames that show
    them and storage, placed round a clear 2-wide walk from the door, then lit (shop_lights) to I.MIN_LIGHT."""
    name, job, props, prof, icons = s['trade']
    xs = [x for x, _ in s['cells']]
    zs = [z for _, z in s['cells']]
    box = ((min(xs) - 1, fy - 1, min(zs) - 1), (max(xs) + 1, ceil, max(zs) + 1))
    plan = I.Plan(w, 'mall shop', fy, s['cells'], s['inside'], box, wide=True, name=f'{name} (mall shop)')
    plan.index = idx
    I.keep_entry(plan, s)
    goods = [('frame', icons[1]), ('table',), ('frame', icons[2])]
    items = [job_item(s['trade']), I.counter_item(goods, 3), I.wares_item(icons[1]), I.wares_item(icons[2]),
             I.storage_item('barrel' if prof in ('fisherman', 'farmer') else 'chest')]
    if prof in ('librarian', 'cartographer'):
        items.append(I.shelf_item(lectern=False))
    I.pack(plan, items, seed)
    plan.rooms['shop floor'] = s['inside']
    own, rest = shop_lights(plan, prof, ceil)
    dark = I.light_up(plan, own, ceil)
    if dark:
        dark = I.light_up(plan, rest, ceil)
    s['job'] = getattr(plan, 'job', None)
    s['vendor'] = getattr(plan, 'vendor', None)
    s['dark'] = dark
    s['plan'] = plan
    (x0, y0, z0), (x1, y1, z1) = box
    s['plan_box'] = ((x0 - 2, y0, z0 - 2), (x1 + 2, y1, z1 + 2))   # the shop with its step outside (for the tests)
    plan.labels.insert(0, (f'{name[0].upper() + name[1:]}', (s['inside'][0] + 0.5, fy + 2, s['inside'][2] + 0.5)))
    return plan


def build_front(w, s, fy, top):
    """A shopfront: blackstone pilasters, display windows of cyan glass panes over a blackstone sill under a quartz
    brick lintel, the warped door and an item frame over it showing the trade (outside)."""
    dx, dz = I.DIR[s['facing']]
    door = (s['door'][0], s['door'][2])
    for x, z in s['front']:
        if (x, z) == door:
            continue
        line = all((x + tx, z + tz) in s['front'] for tx, tz in I.perp(I.DIR[s['face_of'][(x, z)]])) \
            if (x, z) in s['face_of'] else False
        for y in range(fy, top + 1):
            if line and fy + 1 <= y <= fy + 2:
                w.put(x, y, z, SHOP_GLASS)
            elif y == fy + 3:
                w.put(x, y, z, SHOP_BAND)
            else:
                w.put(x, y, z, SHOP_BASE)
    x, z = door
    w.door(x, fy, z, PAL['door'], facing=s['facing'], hinge='left')
    w.put(x, fy + 2, z, SHOP_BAND)
    for y in range(fy + 3, top + 1):
        w.put(x, y, z, SHOP_BAND if y == fy + 3 else SHOP_BASE)
    ox, oz = x + dx, z + dz
    w.put(ox, fy + 2, oz, 'item_frame', wall=I.name_of((-dx, -dz)), item=s['trade'][4][0])
    s['sign'] = ((ox, fy + 2, oz), s['trade'][4][0])


def make_shop(cx, cz, cells, walls, walk, fy, kind):
    spot = door_spot(cx, cz, cells, walls, walk)
    if spot is None:
        return None
    (x, z), ins, out, facing, steal = spot
    cells = set(cells) - steal
    walls |= steal
    front = front_of(cells, walls, walk)
    face_of = {}
    for c in front:
        for name, (dx, dz) in I.DIR.items():
            if (c[0] + dx, c[1] + dz) in walk and (c[0] - dx, c[1] - dz) in cells:
                face_of[c] = name
    xs = [c[0] for c in cells] + [c[0] for c in front]
    zs = [c[1] for c in cells] + [c[1] for c in front]
    ang = math.degrees(math.atan2(ins[1] - cz, ins[0] - cx)) % 360
    return dict(kind=kind, cells=set(cells), front=front, face_of=face_of, door=(x, fy, z), inside=(ins[0], fy, ins[1]),
                outside=(out[0], fy, out[1]), facing=facing, angle=ang, fy=fy,
                box=(min(xs), min(zs), max(xs), max(zs)), round=None)


# ------------------------------------------------------------------ the whole hall
def build(w, n, idx):
    """Build and furnish the bazaar in the central needle n's hall under the market tier. Yields (plan, building):
    each mall shop and upper shop first, then the hall itself."""
    cx, cz, fy = n['cx'], n['cz'], n['fy']
    nfy, nr, _ = n['tiers'][1]
    ceil = nfy - 1                                    # the market floor's blocks (y 242)
    by = fy + BAL_RISE                                # the balcony's floor top (236); its blocks (y 235) roof the shops
    b = next(b for b in n['buildings'] if b['kind'] == 'bazaar')
    info = n['bazaar']
    gates = info['gates']
    disc = K.disc(cx, cz, nr)
    hall = disc - K.perimeter(disc)
    needle = n.get('name', 'central')

    def dist(c):
        return math.hypot(c[0] - cx, c[1] - cz)

    def at(u, v):
        return (cx + u, cz + v)
    house = {c for c in hall if dist(c) <= WELL}
    plaza = {c for c in hall if WELL < dist(c) <= PLAZA_R}
    loop = {c for c in hall if LOOP[0] <= dist(c) <= LOOP[1]}
    mall_walk = {c for c in hall if MALL_WALK[0] <= dist(c) < MALL_WALK[1]}
    ring = {c for c in hall if math.hypot(MALL_GRID * round((c[0] - cx) / MALL_GRID),
                                          MALL_GRID * round((c[1] - cz) / MALL_GRID)) >= MALL_Q}
    assert all(dist(c) >= MALL_FRONT for c in ring)
    aisles, aisle_mid = {}, {}
    for side, g in gates.items():
        d, t = side_axes(side)
        cells = set()
        for s in range(g['shift'] - AISLE_HALF, g['shift'] + AISLE_HALF + 1):
            for r in range(0, nr):
                c = (cx + d[0] * r + t[0] * s, cz + d[1] * r + t[1] * s)
                if c in hall and c not in house:
                    cells.add(c)
        aisles[side] = cells
        aisle_mid[side] = {(cx + d[0] * r + t[0] * g['shift'], cz + d[1] * r + t[1] * g['shift']) for r in range(0, nr)}
    all_aisles = set().union(*aisles.values())
    passages = all_aisles & ring                      # the gateways' ways through the shop ring, under the deck

    # ---- the flights up through gaps in the ring
    flights = [flight_cells(cx, cz, side, v0, ring) for side, v0 in FLIGHTS]
    fl_cells = set().union(*(f['cells'] for f in flights))
    fl_top = set().union(*(f['top'] for f in flights))
    fl_gap = set().union(*(f['gap'] for f in flights))
    fl_under = set().union(*(f['under'] for f in flights))
    fl_approach = set().union(*(f['approach'] for f in flights))
    fl_open = fl_gap - fl_cells - fl_under           # the rows' floor before the stairs (in the ring)

    # ---- the mall: the ring less the gaps, cut into shops
    band = ring - passages - fl_gap
    walk = hall - ring                                # the doors open onto the mall walk
    cells_list, walls, party = cut_shops(cx, cz, band, hall, SHOP_MIN)
    shops = []
    for cells in cells_list:
        s = make_shop(cx, cz, cells, walls, walk, fy, 'mall shop')
        if s is None:
            walls |= cells
            continue
        shops.append(s)
    shops.sort(key=lambda s: s['angle'])
    for k, s in enumerate(shops):
        s['trade'] = MALL_TRADES[k % len(MALL_TRADES)]
    shop_cells = set().union(*(s['cells'] for s in shops))
    solid = band - shop_cells - walls - party         # leftovers: filled
    for x, z in sorted(walls | party | solid):
        for y in range(fy, by - 1):
            w.put(x, y, z, SHOP_WALL)
    for s in shops:
        build_front(w, s, fy, by - 2)

    # ---- the balcony deck over the whole ring (shops, gateways' passages, the landings), less the flights' stairs
    bal = ring - fl_cells - fl_open
    bal |= {at(u, v) for u in range(TEA_U0, nr + 1) for v in range(-TEA_HALF, TEA_HALF + 1)
            if at(u, v) in hall} - fl_cells - fl_open - fl_approach
    for f in flights:
        bal |= f['landing'] & hall
    rail = set()
    for x, z in bal:
        for dx, dz in I.DIR.values():
            q = (x + dx, z + dz)
            if q in hall and q not in bal and q not in fl_top and q not in house:
                if q in fl_cells:
                    k = next(k for c, k in (s for f in flights for s in f['stairs']) if c == q)
                    if k >= BAL_RISE - 1:
                        continue
                rail.add((x, z))
                break
    for f in flights:                                 # never across a landing
        rail -= f['landing']

    # ---- the huts, one ring round the plaza, off every walk
    near_ways = grow(all_aisles, AISLE_MARGIN) | grow(fl_cells | fl_approach, 1)
    forbid = {'hut': house | plaza | loop | near_ways | {c for c in hall if dist(c) > LOOP[0]}}
    booths = place_booths(cx, cz, hall, forbid, fl_cells | house)
    booths.sort(key=lambda bo: bo['angle'])
    for k, bo in enumerate(booths):
        bo['trade'] = TRADES['hut'][k % len(TRADES['hut'])]
        bo['awning'] = AWNINGS[(k * 3) % len(AWNINGS)]
    for bo in booths:
        build_booth(w, bo, fy)
    booth_cells = set().union(*(bo['foot'] for bo in booths))
    booth_rows = set().union(*({bo['cell'](a, 0) for a in (-1, 0, 1)} for bo in booths))
    fronts = set().union(*(bo['front'] for bo in booths))

    # ---- the flights: smooth quartz stairs on blackstone bricks; solid under the landings
    for f in flights:
        up = f['side']
        for (x, z), k in f['stairs']:
            for y in range(fy, fy + k):
                w.put(x, y, z, FLIGHT_FILL)
            w.put(x, fy + k, z, STEP, facing=up)
        for x, z in f['under']:
            for y in range(fy, by - 1):
                w.put(x, y, z, FLIGHT_FILL)
    for x, z in bal:
        w.put(x, by - 1, z, DECK)
    for x, z in rail:
        w.put(x, by, z, RAIL)

    # ---- lamp posts between the loop and the mall walk
    posts = []
    post_ring = {c for c in hall if LOOP[1] < dist(c) < MALL_WALK[0]}
    keep_clear = grow(all_aisles, 1) | grow(fl_approach | fl_cells, 1) | fronts
    for k in range(0, 360, POST_EVERY):
        if abs((k + POST_EVERY / 2) % 90 - 45) < POST_DIAG:
            continue
        th = math.radians(k + POST_EVERY / 2)
        p = (cx + POST_R * math.cos(th), cz + POST_R * math.sin(th))
        c = min(post_ring, key=lambda c: (math.dist((c[0] + 0.5, c[1] + 0.5), p), c))
        if c in keep_clear or math.dist((c[0] + 0.5, c[1] + 0.5), p) > 1.5:
            continue
        for y in range(fy, fy + 3):
            w.put(c[0], y, c[1], POST)
        w.put(c[0], fy + 3, c[1], 'lantern')
        posts.append(c)

    # ---- upper shops off the gallery, against the wall
    tea_zone = {at(u, v) for u in range(0, nr) for v in range(-TEA_HALF, TEA_HALF + 1)}
    uppers = []
    near_rail = grow(rail, UPPER_CLEAR)
    for k, th in enumerate(UPPER_AT):
        cells = {c for c in bal if dist(c) >= UPPER_R and c not in tea_zone and c not in grow(fl_cells, 2)
                 and c not in near_rail
                 and abs((math.degrees(math.atan2(c[1] - cz, c[0] - cx)) - th + 180) % 360 - 180) <= UPPER_HALF}
        if not cells:
            continue
        uw = {c for c in cells if any((c[0] + dx, c[1] + dz) in hall and (c[0] + dx, c[1] + dz) not in cells
                                      for dx, dz in I.DIR.values())}
        inner = components(cells - uw)
        if not inner or not square_fits(inner[0], SHOP_MIN - 1):
            continue
        for extra in inner[1:]:
            uw |= extra
        s = make_shop(cx, cz, inner[0], uw, bal - rail - cells - tea_zone, by, 'upper shop')
        if s is None:
            continue
        s['trade'] = UPPER_TRADES[k % len(UPPER_TRADES)]
        s['walls'] = set(uw)
        for x, z in uw:
            for y in range(by, ceil):
                w.put(x, y, z, SHOP_WALL)
        build_front(w, s, by, ceil - 1)
        uppers.append(s)
    upper_cells = set().union(*(s['cells'] for s in uppers)) if uppers else set()
    upper_walls = set().union(*(s['walls'] for s in uppers)) if uppers else set()

    # ---- the tea house on the deck (+x)
    def maxu(v):
        return max(u for u in range(0, nr + 1) if at(u, v) in hall)
    kitchen, staff, counter, tea_taken = set(), set(), set(), set()
    tea_uses = []
    for v in range(-TEA_KITCHEN - 1, TEA_KITCHEN + 2):
        mu = maxu(v)
        if abs(v) == TEA_KITCHEN + 1:                 # counter returns to the wall
            for u in range(TEA_COUNTER, mu + 1):
                counter.add(at(u, v))
            continue
        kitchen.add(at(mu, v))
        counter.add(at(TEA_COUNTER, v))
        for u in range(TEA_COUNTER + 1, mu):
            staff.add(at(u, v))
    for k, v in enumerate(range(-TEA_KITCHEN, TEA_KITCHEN + 1)):
        x, z = at(maxu(v), v)
        kind = KITCHEN[k % len(KITCHEN)]
        if kind == 'smoker':
            w.put(x, by, z, 'smoker', facing='-x', lit=True)
        elif kind == 'barrel':
            w.put(x, by, z, PAL['barrel'], facing='+y')
            w.put(x, by + 1, z, 'item_frame', wall='-y', item='sugar' if v % 2 else 'bottle')
        else:
            w.put(x, by, z, 'campfire', facing='-x')
            w.put(x, by + 1, z, 'cauldron', fill='water', level=3)
    goods = [(PAL['candle'], {'candles': 3}), ('item_frame', {'wall': '-y', 'item': 'sugar'}),
             (PAL['pot'], {'plant': 'blue_orchid'}), ('cake', {}), ('item_frame', {'wall': '-y', 'item': 'bottle'})]
    for k, (x, z) in enumerate(sorted(counter)):
        w.put(x, by, z, TEA_COUNTER_BLOCK, half='top')
        if z - cz in range(-TEA_KITCHEN, TEA_KITCHEN + 1) and x - cx == TEA_COUNTER:
            g_, p_ = goods[k % len(goods)]
            w.put(x, by + 1, z, g_, **p_)
            if z - cz in (-6, -2, 2, 6):
                tea_uses.append(('tea counter', (x - 1, by, z)))
    cooks = []
    for v in TEA_COOKS:
        x, z = at(TEA_COUNTER + 1, v)
        w.put(x, by, z, 'villager', facing='-x')
        cooks.append((x, by, z))
    tables = []
    for v0 in TEA_SETS:
        x, z = at(TEA_TABLES, v0 + 1)
        w.put(x, by, z, TEA_TABLE, half='top')
        w.put(x, by + 1, z, PAL['candle'], candles=3)
        tables.append((x, by + 1, z))
        for dv, face in ((0, '-z'), (2, '+z')):
            cxx, czz = at(TEA_TABLES, v0 + dv)
            w.put(cxx, by, czz, TEA_CHAIR, facing=face)
            tea_taken.add((cxx, czz))
        tea_taken.add((x, z))
        tea_uses.append(('tea table', (x + 1, by, z)))
    for v in (-TEA_KITCHEN + 1, TEA_KITCHEN - 1):     # the tea house's banners on the wall over the kitchen
        x, z = at(maxu(v), v)
        w.put(x, by + 3, z, 'cyan_banner', wall='+x')

    # ---- the shops' records (door tests, interiors) and their furniture and light
    idx.refresh(((cx - nr, fy - 1, cz - nr), (cx + nr, ceil, cz + nr)))
    for k, s in enumerate(shops + uppers):
        s.update(needle=needle, h=(by - 1 - s['fy']) if s['kind'] == 'mall shop' else ceil - s['fy'], prefer=None)
        plan = furnish_mall_shop(w, idx, s, s['fy'], by - 1 if s['kind'] == 'mall shop' else ceil, 7000 + k * 13)
        rec = {k_: v for k_, v in s.items() if k_ != 'plan'}
        n['buildings'].append(rec)
        s['record'] = rec
        yield plan, rec

    # ---------------------------------------------------------------- the plan: both floors, reached from the -z gate
    ground = hall - house - booth_cells - ring - fl_cells - set(posts)
    ground |= booth_rows | passages | (fl_open & hall)
    start = gates['-z']['inside']
    ground = I.narrow_reach(ground, (start[0], start[2]))
    upper = bal - rail - kitchen - staff - upper_cells - upper_walls
    box = ((cx - nr, fy - 1, cz - nr), (cx + nr, ceil, cz + nr))
    plan = I.Plan(w, 'bazaar', fy, ground, start, box, wide=True, name='the covered bazaar')
    plan.index = idx
    plan.add_level(by, upper)
    plan.occupy(counter | tea_taken, by)
    plan.keep[fy] |= (all_aisles | plaza | loop | fronts | mall_walk) & ground
    for bo in booths:
        plan.use(f"{bo['trade'][0]} hut", bo['use'])
    for s in shops:
        plan.use(f"{s['trade'][0]} door", (s['outside'][0], s['outside'][2]))
    for s in uppers:
        plan.use(f"{s['trade'][0]} door", (s['outside'][0], s['outside'][2]), by)
    for what, (x, y, z) in tea_uses:
        plan.use(what, (x, z), by)
    plan.rooms['plaza round the stair house'] = (cx, fy, cz - 7)
    lp = min(loop & ground, key=lambda c: (abs(c[0] - cx - 18) + abs(c[1] - cz), c))
    plan.rooms['loop aisle'] = (lp[0], fy, lp[1])
    mp = min(mall_walk & ground, key=lambda c: (abs(c[0] - cx) + abs(c[1] - cz - 24), c))
    plan.rooms['mall walk'] = (mp[0], fy, mp[1])
    land = sorted(flights[0]['landing'])[1]
    plan.rooms['balcony'] = (land[0], by, land[1])
    plan.rooms['tea house'] = (cx + TEA_COUNTER - 2, by, cz)
    for side, g in gates.items():
        plan.rooms[f'{side} gateway'] = g['inside']

    # ---- labels
    for bo in booths:
        name, job = bo['trade'][0], bo['trade'][1]
        x, z = bo['cell'](0, 1)
        plan.labels.append((f"{name[0].upper() + name[1:]} hut ({job.replace('_', ' ')})", (x + 0.5, fy + 3.5, z + 0.5)))
    for s in shops + uppers:
        name, job = s['trade'][0], s['trade'][1]
        x, y, z = s['door']
        plan.labels.append((f"{name[0].upper() + name[1:]} ({job.replace('_', ' ')})",
                            (x + 0.5, y + 2.5, z + 0.5)))
    plan.labels += [('Tea house: kitchen of smokers and kettles behind a quartz counter, two cooks',
                     (cx + TEA_COUNTER + 0.5, by + 1, cz + 0.5)),
                    ('Tea tables with chairs along the railing', (cx + TEA_TABLES + 0.5, by + 1, cz + TEA_SETS[2] + 1.5))]
    for f in flights:
        (x, z), _ = f['stairs'][len(f['stairs']) // 2]
        plan.labels.append((f'Stair up to the gallery ({FLIGHT_W} wide, straight)', (x + 0.5, fy + 3, z + 0.5)))

    # ---- light: the shops are lit already; lanterns on chains over the walks first, then anywhere
    local = plan.local()
    wk = Walker(local, box=box, headroom=I.HEADROOM)
    reach = wk.reach(start)
    inside_shops = {(x, s['fy'], z) for s in shops + uppers for x, z in s['cells']}
    targets = set()
    for p in reach:
        c = feet_cell(*p)
        if (c[0], c[2]) in hall and fy <= c[1] <= by + 1 and c not in inside_shops:
            targets.add(c)

    def cover_of(x, z, level_y):
        return next((y for y in range(level_y + 2, ceil + 1) if local.blocks.get((x, y, z)) is not None), None)
    lines, fallback = [], []
    no_lamp = booth_rows | grow(fl_cells | fl_approach, 1)   # nothing hung where a player climbs
    for (x, z) in sorted(ground):
        if (x, z) in no_lamp:
            continue
        top = cover_of(x, z, fy)
        if top is None or top < fy + 4:
            continue
        r = dist((x, z))
        on_line = any(abs(r - L) < 0.5 for L in LIGHT_LINES[:3]) or any((x, z) in aisle_mid[s] for s in aisle_mid)
        c = I.hanging(plan, x, z, top, pref=0, drop=FLOOR_DROP)
        c['what'] = 'lantern on chains from the ceiling' if top == ceil else 'lantern hung under the deck'
        (lines if on_line else fallback).append(c)
    beside = grow(fl_cells, 1)
    for x, z in sorted(rail & beside):                # lanterns on the railing posts along the flights
        lines.append(I.candidate((x, by + 1, z), 'lantern', 15, -1, what='lantern on a railing post over the stair'))
    for (x, z) in sorted(upper - plan.taken[by]):
        top = cover_of(x, z, by)
        if top is None:
            continue
        c = I.hanging(plan, x, z, top, pref=0, drop=BAL_DROP, fy=by)
        c['what'] = 'lantern on chains over the gallery'
        (lines if abs(dist((x, z)) - LIGHT_LINES[3]) < 0.5 or x - cx == TEA_COUNTER - 2 else fallback).append(c)
    placed = []
    dark = targets
    for cands in (lines, fallback):
        if not dark:
            break
        dark = cover(plan, local, cands, dark, placed)
    info.update(booths=booths, huts=booths, shops=shops, uppers=uppers, flights=flights, balcony=bal, rail=rail,
                kitchen=kitchen, staff=staff, counter=counter, tables=tables, cooks=cooks, loop=loop, plaza=plaza,
                aisles=aisles, passages=passages, mall_walk=mall_walk, ring=ring, walls=walls, party=party,
                posts=posts, hall=hall, house=house, ground=ground, upper=upper, targets=targets, dark=dark,
                lights=placed, fronts=fronts, by=by, ceil=ceil, gallery=upper)
    b['bazaar'] = info
    yield plan, b


def cover(plan, local, cands, targets, placed):
    """Hang the fewest of `cands` (greedy set cover, lower pref first among equals) until every cell of targets has
    block light I.MIN_LIGHT or more; returns the cells left dark. Lanterns and chains do not stop light, so a cell's
    light is the best of its sources and the cover is exact."""
    base = block_light(local, box=plan.box)
    dark = {c for c in targets if base.get(c, 0) < I.MIN_LIGHT}
    if not dark:
        return dark
    sets = []
    for i, c in enumerate(cands):
        if local.blocks.get(c['pos']) is not None and not c['replace']:
            continue
        if c['replace'] and local.blocks.get(c['pos']) is None:
            continue
        if any(local.blocks.get(q) is not None for q, _, _ in c['extra']):
            continue
        f = I.source_field(local, c['pos'], c['level'])
        s = {t for t in dark if f.get(t, 0) >= I.MIN_LIGHT}
        if s:
            sets.append((c, s))
    heap = [(-len(s), c['pref'], i) for i, (c, s) in enumerate(sets)]
    heapq.heapify(heap)
    used = set()
    while dark and heap:
        n_, pref, i = heapq.heappop(heap)
        c, s = sets[i]
        gain = s & dark
        if not gain:
            continue
        if len(gain) != -n_:
            heapq.heappush(heap, (-len(gain), pref, i))
            continue
        if any(local.blocks.get(q) is not None for q, _, _ in c['extra']) or \
                (not c['replace'] and local.blocks.get(c['pos']) is not None):
            continue
        used.add(i)
        x, y, z = c['pos']
        plan.w.put(x, y, z, c['block'], **c['props'])
        local.blocks[(x, y, z)] = plan.w.get(x, y, z)
        for q, name, props in c['extra']:
            plan.w.put(*q, name, **props)
            local.blocks[q] = plan.w.get(*q)
        plan.lights.append((x, y, z, c['block']))
        plan.light_labels.append((c['what'][0].upper() + c['what'][1:], (x + 0.5, y + 0.5, z + 0.5)))
        placed.append(c)
        dark -= gain
    return dark
