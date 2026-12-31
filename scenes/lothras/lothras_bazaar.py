"""Lothras: the covered bazaar in the hall under the market tier of the central needle.

USER: "What could we fill the bottom floor of the large central building with? Like y230 or 229. Feels like a large
market or little shops could be interesting." And, standing feedback on every interior: "make sure to leave walking
paths through the areas. Sometimes you have put too many things close together with no room to walk", and good,
creative, themed lighting.

The bottom floor is the hall round the central stair house: floor top y 230 (floor blocks y 229), inside the market
tier's terrace wall (73 across: the perimeter of a disc of radius 37), 12 high under the market floor (y 242). It
becomes a covered bazaar, laid out round its walks first:

- **Walks:** a clear plaza round the stair house and its door; a loop aisle 4 wide round the hall; straight aisles
  5 wide out to four gateways in the terrace wall (the old one on -z and three new ones on +x, +z and -x, each 3
  wide and 3 high under a chiseled blackstone band like the old one, with three warped doors like the armory's).
  A gateway moves along the wall (GATE_SHIFTS) until the lowest ring's walk in front of it is clear of houses and
  trees; the outside way is kept clear of lawns and street life.
- **Booths:** 16 open-front booths 5 x 5, in two rings: the inner ring faces the plaza, the outer ring faces the
  loop. Each has a counter (with candles and wares on it), a striped wool awning, a lantern, item frames on its back
  wall showing its wares, and the Bedrock villager job block of its trade, so a villager works there (vendors are
  villagers, placed by hand from the export's notes). Nothing stands in front of a counter for 2 blocks. The trades
  are new to the city (not the street stalls' florist, grocer, apothecary, baker, weaver or jeweller).
- **Balcony:** a gallery round the outer wall at y 236 (floor blocks y 235), 5 to 6 wide behind a warped fence
  railing on quartz brick pillars, reached by two straight flights of quartz stairs. On the +x side it widens into
  a **tea house** over the gateway: a kitchen against the wall (smokers, and kettles: cauldrons over campfires)
  behind a quartz counter with two cooks, and tea tables with chairs along the railing, overlooking the stalls.
- **Light:** lanterns on long chains from the ceiling over the aisles and the plaza, lanterns hung under the
  balcony and the tea deck, a lantern and candles in every booth, candles on the tea tables, the kitchen fires.
  The floor sea lanterns the other halls have are left out here (lothras.hall_lamps). The fewest lanterns are
  hung, from lines over the walks first, until every cell a player stands on (both levels and the flights) has
  block light I.MIN_LIGHT or more (blockrender.light, Bedrock levels).

The hall is recorded as an interior (kind 'bazaar'), so tests/test_lothras_interiors.py walks and lights it with the
others; tests/test_lothras_bazaar.py checks the booths, aisles, gateways, balcony and light. Every size is an
ESTIMATE (a design choice) unless marked; the hall's own sizes are counted from the city (lothras.TIERS, WELL_R).
Bedrock blocks only (the user plays Bedrock); item frames and villagers are entities, placed by hand.
"""
from __future__ import annotations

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
AISLE_MARGIN = 0         # booths may stand right at an aisle's edge (it stays 5 wide)
PLAZA_R = 9.5            # a clear plaza round the stair house (its wall at 4.65): 5 blocks of floor all round
LOOP = (17, 21)          # the loop aisle round the hall: 4 wide (cells this far from the axis)
FRONT_CLEAR = 2          # rows kept clear in front of every booth (USER: "no room to walk")
BOOTH_GAP = 1            # booths stand at least this far apart
# ------------------------------------------------------------------ booths (ESTIMATES)
BOOTH = 5                # footprint 5 x 5: posts, counter, the vendor's row, job block and stock, back wall
RINGS = (('inner', 12.5), ('outer', 23.5))   # booth middles this far from the axis; inner faces the plaza, outer the loop
PER_RING = 8             # booths in each ring (16 in all), spread round it between the aisles
AWNINGS = (('cyan_wool', 'white_wool'), ('purple_wool', 'white_wool'), ('blue_wool', 'light_blue_wool'),
           ('black_wool', 'white_wool'), ('magenta_wool', 'purple_wool'), ('light_blue_wool', 'white_wool'),
           ('cyan_wool', 'light_blue_wool'), ('gray_wool', 'white_wool'))   # Nightstone Moon colours, striped
# Each trade: name, job block (its props), the villager profession that job block gives in Bedrock, the item frame
# icons (main, two more), a block on the counter (None: a flat item frame), the stock beside the job block.
TRADES = {
    'inner': [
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
    'outer': [
        ('stonemason', 'stonecutter', {}, 'mason', ('saw', 'pickaxe', 'iron_ingot'), ('polished_blackstone_bricks', {}),
         ('quartz_bricks', 'calcite')),
        ('toolsmith', 'smithing_table', {}, 'toolsmith', ('shovel', 'hoe', 'axe'), ('anvil', {'axis': 'x'}),
         ('barrel', 'chest')),
        ('armourer', 'blast_furnace', {'lit': True}, 'armorer', ('chestplate', 'shield', 'iron_ingot'), None,
         ('chest', 'barrel')),
        ('cutler and bladesmith', 'grindstone', {'axis': 'x'}, 'weaponsmith', ('sword', 'axe', 'iron_ingot'), None,
         ('barrel', 'chest')),
        ('fletcher', 'fletching_table', {}, 'fletcher', ('arrow', 'bow', 'feather'), ('target', {}),
         ('hay_block', 'barrel')),
        ('leatherworker', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker', ('leather', 'saddle', 'lead'),
         None, ('barrel', 'chest')),
        ('saddler and farrier', 'cauldron', {'fill': 'water', 'level': 3}, 'leatherworker',
         ('saddle', 'horse_armor', 'lead'), ('hay_block', {}), ('hay_block', 'barrel')),
        ('provisioner', 'barrel', {'facing': '+y'}, 'fisherman', ('food', 'potato', 'carrot'), ('melon', {}),
         ('barrel', 'barrel')),
    ],
}
# ------------------------------------------------------------------ the balcony and the tea house (ESTIMATES)
BAL_RISE = 6             # the balcony's floor top is 6 over the hall floor (y 236): 5 rows of headroom under it
BAL_IN = 31              # it covers the hall's cells at least this far from the axis (5 to 6 wide to the wall)
TEA_U0 = 28              # the tea deck: the balcony widened on +x to 28 from the axis ...
TEA_HALF = 15            # ... for 15 either side of the axis (it meets the ring at 28 there)
TEA_COUNTER = 33         # the tea counter's line (from the axis), the cooks behind it, the kitchen against the wall
TEA_KITCHEN = 7          # the kitchen and counter run 7 either side of the axis (counters return at 8 to the wall)
TEA_TABLES = 29          # the tea tables stand along the railing (at 28), a walk 3 wide between them and the counter
TEA_SETS = (-10, -6, -2, 2, 6, 10)   # each a chair, a table and a chair along the railing, from these rows
TEA_COOKS = (-4, 4)      # rows of the two cooks (villagers) behind the counter
KITCHEN = ('smoker', 'barrel', 'kettle')   # along the wall, repeated: a kettle is a cauldron over a campfire
FLIGHTS = (('+x', -15), ('-x', 13))   # straight flights up to the balcony: the side they climb toward, first row
FLIGHT_W = 3             # 3 stairs wide
FLIGHT_APPROACH = 2      # rows kept clear at the foot of a flight
PILLAR_GAP = 9           # quartz brick pillars under the railing, at least this far apart
# ------------------------------------------------------------------ light (ESTIMATES; USER: "be creative with sources")
FLOOR_DROP = 2           # lanterns hang 2 over the hall floor (y 232, just over head height), on chains from the ceiling
BAL_DROP = 2             # and 2 over the balcony (y 238)
LIGHT_LINES = (7, 18.5, 28.5, 33.5)   # rings over the plaza, the loop, the outer walk and the balcony (and the
                                      # aisles' middles): the lanterns hang on these lines first
STEP = PAL['trim_stairs']            # the flights: smooth quartz stairs, as the city's flights
FLIGHT_FILL = PAL['wall']            # on polished blackstone bricks
DECK = PAL['wood']                   # the balcony floor: warped planks
RAIL = PAL['fence']                  # its railing: warped fence
PILLAR, PILLAR_CAP = PAL['trim'], PAL['keystone']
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
    tx, tz = -fz, fx

    def cell(a, d):
        return (cu + tx * a - fx * (d - 2), cv + tz * a - fz * (d - 2))
    return cell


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
def flight_cells(cx, cz, side, v0, bal):
    """A straight flight 3 wide climbing toward `side` (on rows v0..v0+2 across it) to the balcony: the stairs
    [(x, k, z)] (k: rise), the landing cells, the approach rows at its foot."""
    d, t = side_axes(side)

    def at(r, s):
        return (cx + d[0] * r + t[0] * s, cz + d[1] * r + t[1] * s)
    rows = [s for s in range(v0, v0 + FLIGHT_W)] if side in ('+x', '-z') else [-s for s in range(v0, v0 + FLIGHT_W)]
    land = 0
    for s in rows:
        r = next(r for r in range(10, 40) if at(r, s) in bal)
        land = max(land, r)
    stairs = [(at(land - BAL_RISE + k, s), k) for k in range(BAL_RISE) for s in rows]
    landing = {at(land + j, s) for j in range(2) for s in rows}
    approach = {at(land - BAL_RISE - j, s) for j in range(1, FLIGHT_APPROACH + 1) for s in rows}
    top = {c for c, k in stairs if k == BAL_RISE - 1}
    return dict(side=side, stairs=stairs, landing=landing, approach=approach, top=top,
                cells={c for c, _ in stairs}, rows=rows, at=at, land=land)


# ------------------------------------------------------------------ the whole hall
def build(w, n, idx):
    """Build and furnish the bazaar in the central needle n's hall under the market tier. Yields (plan, building)."""
    cx, cz, fy = n['cx'], n['cz'], n['fy']
    nfy, nr, _ = n['tiers'][1]
    ceil = nfy - 1                                    # the market floor's blocks (y 242)
    by = fy + BAL_RISE                                # the balcony's floor top (236)
    b = next(b for b in n['buildings'] if b['kind'] == 'bazaar')
    info = n['bazaar']
    gates = info['gates']
    disc = K.disc(cx, cz, nr)
    hall = disc - K.perimeter(disc)

    def dist(c):
        return math.hypot(c[0] - cx, c[1] - cz)

    def at(u, v):
        return (cx + u, cz + v)
    house = {c for c in hall if dist(c) <= WELL}
    plaza = {c for c in hall if WELL < dist(c) <= PLAZA_R}
    loop = {c for c in hall if LOOP[0] <= dist(c) <= LOOP[1]}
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

    # ---- the balcony's footprint and its flights
    bal = {c for c in hall if dist(c) >= BAL_IN} | {at(u, v) for u in range(TEA_U0, nr) for v in range(-TEA_HALF, TEA_HALF + 1)
                                                     if at(u, v) in hall}
    flights = [flight_cells(cx, cz, side, v0, bal) for side, v0 in FLIGHTS]
    fl_cells = set().union(*(f['cells'] for f in flights))
    fl_top = set().union(*(f['top'] for f in flights))
    bal -= fl_cells
    for f in flights:
        bal |= f['landing'] & hall
    # the railing: on balcony cells over an open drop (not the wall, not a flight's top stair)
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

    # ---- the booths, off every walk
    near_ways = grow(all_aisles, AISLE_MARGIN) | grow(fl_cells | set().union(*(f['approach'] for f in flights)), 1)
    forbid = {
        'inner': house | plaza | loop | near_ways | bal | {c for c in hall if dist(c) > LOOP[0]},
        'outer': house | plaza | loop | near_ways | grow(bal, 1) | {c for c in hall if dist(c) < LOOP[1]},
    }
    booths = place_booths(cx, cz, hall, forbid, fl_cells | house)
    for ring in ('inner', 'outer'):
        mine = sorted((bo for bo in booths if bo['ring'] == ring), key=lambda bo: bo['angle'])
        for k, bo in enumerate(mine):
            bo['trade'] = TRADES[ring][k % len(TRADES[ring])]
            bo['awning'] = AWNINGS[(k * 3 + (ring == 'outer')) % len(AWNINGS)]
    for bo in booths:
        build_booth(w, bo, fy)
    booth_cells = set().union(*(bo['foot'] for bo in booths))
    booth_rows = set().union(*({bo['cell'](a, 0) for a in (-1, 0, 1)} for bo in booths))
    fronts = set().union(*(bo['front'] for bo in booths))

    # ---- the flights: smooth quartz stairs on blackstone bricks
    for f in flights:
        up = f['side']
        for (x, z), k in f['stairs']:
            for y in range(fy, fy + k):
                w.put(x, y, z, FLIGHT_FILL)
            w.put(x, fy + k, z, STEP, facing=up)
    # ---- the balcony floor, its railing, pillars under the railing
    for x, z in bal:
        w.put(x, by - 1, z, DECK)
    for x, z in rail:
        w.put(x, by, z, RAIL)
    keep_floor = all_aisles | fronts | plaza | loop | set().union(*(f['approach'] for f in flights)) | fl_cells
    for g in gates.values():
        keep_floor |= grow({(g['inside'][0], g['inside'][2])}, 2)
    pillars = []
    for c in sorted(rail, key=lambda c: (math.atan2(c[1] - cz, c[0] - cx), c)):
        if c in keep_floor or c in booth_cells or any(math.dist(c, p) < PILLAR_GAP for p in pillars):
            continue
        if any(q in keep_floor for q in grow({c}, 1)):
            continue
        pillars.append(c)
        for y in range(fy, by - 1):
            w.put(c[0], y, c[1], PILLAR_CAP if y == by - 2 else PILLAR)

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

    # ---------------------------------------------------------------- the plan: both floors, reached from the -z gate
    ground = hall - house - booth_cells - fl_cells - set(pillars)
    ground |= booth_rows
    start = gates['-z']['inside']
    ground = I.narrow_reach(ground, (start[0], start[2]))
    upper = bal - rail - kitchen - staff
    box = ((cx - nr, fy - 1, cz - nr), (cx + nr, ceil, cz + nr))
    plan = I.Plan(w, 'bazaar', fy, ground, start, box, wide=True, name='the covered bazaar')
    plan.index = idx
    plan.add_level(by, upper)
    plan.occupy(counter | tea_taken, by)
    plan.keep[fy] |= (all_aisles | plaza | loop | fronts) & ground
    for bo in booths:
        plan.use(f"{bo['trade'][0]} booth", bo['use'])
    for what, (x, y, z) in tea_uses:
        plan.use(what, (x, z), by)
    plan.rooms['plaza round the stair house'] = (cx, fy, cz - 7)
    lp = min(loop & ground, key=lambda c: (abs(c[0] - cx - 18) + abs(c[1] - cz), c))
    plan.rooms['loop aisle'] = (lp[0], fy, lp[1])
    land = sorted(flights[0]['landing'])[1]
    plan.rooms['balcony'] = (land[0], by, land[1])
    plan.rooms['tea house'] = (cx + TEA_COUNTER - 2, by, cz)
    for side, g in gates.items():
        plan.rooms[f'{side} gateway'] = g['inside']

    # ---- labels
    for bo in booths:
        name, job = bo['trade'][0], bo['trade'][1]
        x, z = bo['cell'](0, 1)
        plan.labels.append((f"{name[0].upper() + name[1:]} ({job.replace('_', ' ')})", (x + 0.5, fy + 3.5, z + 0.5)))
    plan.labels += [('Tea house: kitchen of smokers and kettles behind a quartz counter, two cooks',
                     (cx + TEA_COUNTER + 0.5, by + 1, cz + 0.5)),
                    ('Tea tables with chairs along the railing', (cx + TEA_TABLES + 0.5, by + 1, cz + TEA_SETS[2] + 1.5))]
    for f in flights:
        (x, z), _ = f['stairs'][len(f['stairs']) // 2]
        plan.labels.append((f'Stair up to the balcony ({FLIGHT_W} wide, straight)', (x + 0.5, fy + 3, z + 0.5)))
    if pillars:
        p = max(pillars, key=lambda c: (c[1], c[0]))
        plan.labels.append(('Quartz brick pillars under the balcony', (p[0] + 0.5, fy + 2.5, p[1] + 0.5)))

    # ---- light: lanterns on chains over the walks first, then anywhere, until every standing cell is lit
    local = plan.local()
    wk = Walker(local, box=box, headroom=I.HEADROOM)
    reach = wk.reach(start)
    targets = set()
    for p in reach:
        c = feet_cell(*p)
        if (c[0], c[2]) in hall and fy <= c[1] <= by + 1:
            targets.add(c)

    def cover_of(x, z, level_y):
        top = next((y for y in range(level_y + 2, ceil + 1) if local.blocks.get((x, y, z)) is not None), None)
        return top
    lines = []
    fallback = []
    for (x, z) in sorted(ground):
        if (x, z) in booth_rows:
            continue
        top = cover_of(x, z, fy)
        if top is None or top < fy + 4:
            continue
        r = dist((x, z))
        on_line = any(abs(r - L) < 0.5 for L in LIGHT_LINES[:3] + (33.5,)) or \
            any((x, z) in aisle_mid[s] for s in aisle_mid)
        c = I.hanging(plan, x, z, top, pref=0, drop=FLOOR_DROP)
        c['what'] = 'lantern on chains from the ceiling' if top == ceil else 'lantern hung under the balcony'
        (lines if on_line else fallback).append(c)
    for (x, z) in sorted(upper - plan.taken[by]):
        top = cover_of(x, z, by)
        if top is None:
            continue
        c = I.hanging(plan, x, z, top, pref=0, drop=BAL_DROP, fy=by)
        c['what'] = 'lantern on chains over the balcony'
        (lines if abs(dist((x, z)) - LIGHT_LINES[3]) < 0.5 or x - cx == TEA_COUNTER - 2 else fallback).append(c)
    sea = [I.candidate((x, fy - 1, z), 'sea_lantern', 15, 2, replace=True, what='sea lantern set in the floor')
           for x, z in sorted(ground - plan.keep[fy])]
    placed = []
    dark = targets
    for cands in (lines, fallback, sea):
        if not dark:
            break
        dark = cover(plan, local, cands, dark, placed)
    info.update(booths=booths, flights=flights, balcony=bal, rail=rail, pillars=pillars, kitchen=kitchen, staff=staff,
                counter=counter, tables=tables, cooks=cooks, loop=loop, plaza=plaza, aisles=aisles, hall=hall,
                house=house, ground=ground, upper=upper, targets=targets, dark=dark, lights=placed,
                fronts=fronts, by=by, ceil=ceil)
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
