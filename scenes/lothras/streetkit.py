"""Lothras: street life along the walks (city code, not library code).

USER: "The city walkways need more on them. Flowers, benches, street lamps, etc. it needs to feel more loved in and
busy." And, standing feedback: "make sure to leave walking paths" and give everything good lighting, creative and
themed. `street_life` furnishes every open floor of every needle (the rings of houses, the market tier, the garden,
the turret ring, the keep terraces and the peak crowns) after the houses, doors, lawns and interiors are built:

- street lamps: a lantern on a post of the parapet's own blackstone brick wall, set in the parapet line every
  RIM_LAMP_EVERY blocks round every floor, so they never stand on the walk (soul lanterns on the upper tiers);
- a lantern hanging under the eave over every house and shop door, lanterns on the bridge rails;
- benches (warped stairs between two flower planters) just inside the promenade, facing out over the view, and
  round the fountains;
- planters of mixed flowers along house walls, cherry street trees on the wide spots, flowers in the lawns;
- market stalls with striped awnings, a hanging lantern and a vendor, in small clusters on the market tier and the
  lowest ring, with barrels and crates beside them;
- moonwell fountains (a quartz basin with soul lanterns on its corners) on the widest open spots;
- banners on the terrace walls, signposts at the foot of the flights;
- and last, where the floor is still darker than block light STREET_MIN_LIGHT, more lamp posts, or a sea lantern
  set flush into the paving where a post would narrow the walk.

Walking lanes are kept by construction and checked (tests/test_lothras_streets.py): nothing goes on the promenade
inside the parapet, the flights, gateways, bridge landings, the Arcanum's plaza, a door's approach or a lawn; and a
prop is placed only if `lane_ok`: on the floor's grid of open cells, every cell a 2 x 2 (a player's 2-wide walk) or a
3 x 3 window of open cells covered before still is, and those windows stay connected. So no prop narrows a walk that
was 3 wide below 3, or a 2-wide one below 2, or cuts any area off.

Every block is a Bedrock block (the user plays Bedrock); the vendors are villagers, entities placed by hand.
Every size below is an ESTIMATE (a design choice) unless noted.
"""
from __future__ import annotations

import math
from collections import deque

import citykit as K
from blockrender.palette import material
from blockrender.walk import PASSABLE

# ------------------------------------------------------------------ spacing and clearances (ESTIMATES)
RIM_LAMP_EVERY = 7       # blocks of parapet between street lamps (with lanterns at 15 the promenade stays at light 8+)
RIM_LAMP_H = 2           # wall blocks in a lamp post (the parapet's own block and one more), the lantern on top
LANES = (2, 3)           # window sizes kept: a 2-wide walk everywhere it was, a 3-wide one everywhere it was
LANE_MARGIN = 3          # lane_ok looks this far round a prop for windows to keep connected
DOOR_APRON = 2           # nothing within this of a door's outside cell (a 5 x 5 apron) ...
DOOR_RUN = 4             # ... nor on the 3-wide run straight out from the door, this long
WAY_PAD = 1              # and this far round the flights, gateways and bridge corridors (they carry their own margins)
LAWN_PAD = 1             # nor on a lawn or within this of its grass (its edge stays a walk)
BENCH_GAP = 8            # benches at least this far apart (Chebyshev, cells)
BENCH_IN = (5, 6)        # a view bench's seats stand this far in from the floor's rim (1 = parapet): a walk 3 wide
                         # or more between it and the parapet (the promenade, 2 wide, and one more row)
PLANTER_GAP = 4          # planters along walls at least this far apart
TREE_GAP = 7             # street trees at least this far apart, and from the city's own trees
TREE_ROOM = 2            # a street tree needs this much open floor round its trunk
BARREL_GAP = 8           # barrel stacks at least this far apart
FOUNTAINS_PER_FLOOR = 1  # at most this many fountains on a floor ...
FOUNTAIN_ROOM = 2        # ... standing where the floor is open this far round its middle (a 5 x 5 square)
FOUNTAIN_MIN_R = 30      # ... and only on floors at least this wide in radius
FOUNTAIN_WALK = 2        # a walk this wide kept round the basin
FOUNTAIN_BENCH = 5       # benches round a fountain stand this far from its middle (a walk 3 wide inside them)
STALL_CLUSTERS = {'market': 3, 'houses': 2}   # stall clusters per floor kind, on the central needle
STALLS_PER_CLUSTER = 3
CLUSTER_GAP = 30         # clusters on a floor at least this far apart
STALL_REACH = 10         # a cluster's stalls stand within this of its first one
STALL_FRONT = 2          # rows kept open in front of a stall counter, for its customers
SIGN_REACH = 6           # a signpost stands within this of the foot of a flight
BANNER_EVERY = 9         # blocks of terrace wall between banners
BRIDGE_LAMP_EVERY = 5    # rail blocks between lanterns on a bridge parapet
LAWN_FLOWERS = 0.10      # share of lawn grass that gets a flower
STREET_MIN_LIGHT = 8     # every open street cell gets block light this or more (no hostile mobs spawn at 8+)
SKY_CLEAR = 24           # props stand where nothing but leaves is over them this high (not under an overhang)
LIGHT_ROUNDS = 6         # rounds of the lighting pass
POST_REACH = 5           # a lamp post's lantern (fy + 2, light 15) gives 8 or more this many steps away on the floor
WALL_LAMP_EVERY = 6      # blocks of terrace wall between the sea lanterns set into it

# ------------------------------------------------------------------ blocks (chosen; all exist in Bedrock)
POST = 'polished_blackstone_brick_wall'          # the parapet's block, so a lamp post reads as part of it
LANTERN, SOUL = 'lantern', 'soul_lantern'        # warm on the busy lower floors, the style's soul lanterns higher up
SOUL_FROM_Y = 255        # floors from this y up (garden, turret ring, keeps) light with soul lanterns ...
SOUL_EVERY = 3           # ... every third street lamp (soul lanterns give 10, too little to light a walk alone)
BENCH = 'warped_stairs'  # the roofs' warped wood
PLANTER = 'moss_block'
FLOOR_LAMP = 'sea_lantern'   # set flush into the paving, as in the halls
FENCE = 'warped_fence'
SIGN = 'spruce_hanging_sign'
TREE_LOG, TREE_LEAVES = 'cherry_log', 'cherry_leaves'
BASIN, BASIN_CORNER = 'quartz_bricks', 'chiseled_polished_blackstone'
FLOWERS = ('poppy', 'dandelion', 'cornflower', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'pink_tulip',
           'white_tulip', 'oxeye_daisy', 'lily_of_the_valley', 'blue_orchid')
BANNERS = ('cyan_banner', 'purple_banner', 'light_blue_banner')
COUNTER = 'smooth_quartz_slab'
# stall trades: awning colours, wares on the counter, stock at the back
STALLS = [
    dict(trade='florist', awning=('pink_wool', 'white_wool'),
         counter=[('flower_pot', {'plant': 'poppy'}), ('flower_pot', {'plant': 'cornflower'})],
         back=[('flowering_azalea', {}), ('azalea', {})]),
    dict(trade='grocer', awning=('lime_wool', 'yellow_wool'), counter=[('melon', {}), ('pumpkin', {})],
         back=[('hay_block', {}), ('barrel', {'facing': '+y'})]),
    dict(trade='apothecary', awning=('purple_wool', 'magenta_wool'),
         counter=[('brewing_stand', {}), ('candle', {'count': 3})],
         back=[('amethyst_cluster', {}), ('water_cauldron', {})]),
    dict(trade='baker', awning=('orange_wool', 'white_wool'), counter=[('cake', {}), ('candle', {'count': 2})],
         back=[('barrel', {'facing': '+y'}), ('hay_block', {})]),
    dict(trade='weaver', awning=('cyan_wool', 'white_wool'),
         counter=[('white_carpet', {}), ('light_blue_carpet', {})],
         back=[('cyan_wool', {}), ('light_blue_wool', {})]),
    dict(trade='jeweller', awning=('blue_wool', 'yellow_wool'),
         counter=[('amethyst_cluster', {}), ('candle', {'count': 1})],
         back=[('chest', {}), ('barrel', {'facing': '+y'})]),
]
VENDOR = 'villager'

DIRS = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
N4 = K.N4


def name(d):
    return DIRS[d]


def passable(b):
    return b is None or b.get('shape', material(b.name).shape) in PASSABLE


# ------------------------------------------------------------------ the lane check
def windows(open_, k, x0, z0, x1, z1):
    """Top-left corners (x, z) in [x0, x1] x [z0, z1] of k x k windows of open cells."""
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
            if all((x + i, z + j) in open_ for i in range(k) for j in range(k))}


def lane_ok(open_, cells, ks=LANES, margin=LANE_MARGIN):
    """Can the cells (a prop's footprint) be taken out of the open floor open_ without narrowing a walk? For each
    window size k: every cell outside the footprint that a k x k window of open cells covers must still be covered,
    and the windows left round the footprint must stay connected to each other (checked within margin of it, so the
    test is local and errs on the safe side)."""
    cells = set(cells)
    if not cells <= open_:
        return False
    xs, zs = [x for x, _ in cells], [z for _, z in cells]
    for k in ks:
        x0, z0 = min(xs) - k - margin, min(zs) - k - margin
        x1, z1 = max(xs) + margin, max(zs) + margin
        before = windows(open_, k, x0, z0, x1, z1)
        after = {(x, z) for x, z in before
                 if not any((x + i, z + j) in cells for i in range(k) for j in range(k))}
        gone = before - after
        if not gone:
            continue
        cov = {(x + i, z + j) for x, z in after for i in range(k) for j in range(k)}
        for x, z in gone:
            for i in range(k):
                for j in range(k):
                    c = (x + i, z + j)
                    if c not in cells and c not in cov:
                        return False
        edge = {(x + dx, z + dz) for x, z in gone for dx, dz in N4} & after
        if len(edge) > 1:
            start = next(iter(edge))
            seen, todo = {start}, deque([start])
            while todo:
                x, z = todo.popleft()
                for dx, dz in N4:
                    n = (x + dx, z + dz)
                    if n in after and n not in seen:
                        seen.add(n)
                        todo.append(n)
            if not edge <= seen:
                return False
    return True


def lanes_kept(open_before, open_after, k):
    """The check over a whole floor, for the test: every cell (outside the props) a k-window covered before is still
    covered, and every connected area of k-windows before keeps its surviving windows connected. Returns a list of
    problems (empty when the lanes are kept)."""
    if not open_before:
        return []
    xs, zs = [x for x, _ in open_before], [z for _, z in open_before]
    box = (min(xs), min(zs), max(xs), max(zs))
    wb = windows(open_before, k, *box)
    wa = windows(open_after, k, *box)
    props = open_before - open_after
    problems = []
    cov_b = {(x + i, z + j) for x, z in wb for i in range(k) for j in range(k)}
    cov_a = {(x + i, z + j) for x, z in wa for i in range(k) for j in range(k)}
    lost = (cov_b - props) - cov_a
    if lost:
        problems.append(f'{len(lost)} cells no longer on a {k}-wide walk, e.g. {sorted(lost)[:3]}')
    for part in K.components(wb):
        keep = part & wa
        if len(keep) > 1 and len(K.components(keep)) > 1:
            problems.append(f'a {k}-wide walk split in {len(K.components(keep))}')
    return problems


# ------------------------------------------------------------------ one floor
class Floor:
    """The open street cells of every needle floor at one height fy: open (walkable now), keepout (no props),
    reserved (kept clear for a stall's customers), and its parts' needle centres and radii."""

    def __init__(self, fy):
        self.fy = fy
        self.discs = []          # (needle, cx, cz, r, kind, next radius or None)
        self.cells = set()       # street cells: on a disc, off the halls under the next tiers
        self.open = set()
        self.keepout = set()
        self.reserved = set()
        self.lawn = set()        # lawn grass with grass all round: a garden lamp may stand there
        self.edge = {}           # edge distance from the floor's rim (1 = parapet)

    def allowed(self, cells):
        return all(c in self.open and c not in self.keepout and c not in self.reserved for c in cells)


class Street:
    """The street life pass over a World: records every block it changes (so the city before it can be rebuilt),
    every prop (kind, footprint cells, label point) and every light it adds."""

    def __init__(self, w):
        self.w = w
        self.log = {}            # (x, y, z) -> the block there before (None: air)
        self.props = []          # dict(kind, fy, cells, at, light)
        self.lights = []         # (x, y, z) of every light source added
        self.entities = 0

    def put(self, x, y, z, block, **props):
        if (x, y, z) not in self.log:
            self.log[(x, y, z)] = self.w.get(x, y, z)
        self.w.put(x, y, z, block, **props)
        if block in (LANTERN, SOUL, FLOOR_LAMP) or block == 'candle':
            self.lights.append((x, y, z))
        if block == VENDOR:
            self.entities += 1

    def free(self, x, y, z):
        return self.w.get(x, y, z) is None

    def add(self, kind, floor, cells, at, **extra):
        self.props.append(dict(kind=kind, fy=floor.fy, cells=set(cells), at=at, **extra))
        floor.open -= set(cells)

    def before(self):
        """A copy of the World as it was before street life."""
        out = K.copy(self.w)
        for p, b in self.log.items():
            if b is None:
                out.blocks.pop(p, None)
            else:
                out.blocks[p] = b
        return out


def open_cells(w, f):
    """The street cells of floor f a player can stand in: a full block under, nothing in the way at fy and fy + 1."""
    out = set()
    for x, z in f.cells:
        below = w.get(x, f.fy - 1, z)
        if below is None or material(below.name).shape != 'full':
            continue
        if passable(w.get(x, f.fy, z)) and passable(w.get(x, f.fy + 1, z)):
            out.add((x, z))
    return out


def floors_of(w, needles, parapet, promenade):
    """The street floors, one per height: every needle tier's disc less its parapet and the hall under the next tier."""
    by_y = {}
    for n in needles:
        tiers = n['tiers']
        for i, (fy, r, kind) in enumerate(tiers):
            nr = tiers[i + 1][1] if i + 1 < len(tiers) else None
            f = by_y.setdefault(fy, Floor(fy))
            f.discs.append((n, n['cx'], n['cz'], r, kind, nr))
    for fy, f in by_y.items():
        disc_all = set()
        for n, cx, cz, r, kind, nr in f.discs:
            disc_all |= K.disc(cx, cz, r)
        halls = set()
        for m in needles:                     # the halls under every next tier at this height (inside its terrace wall)
            for (a_fy, _, _), (b_fy, b_r, _) in zip(m['tiers'], m['tiers'][1:]):
                if a_fy <= fy < b_fy:
                    halls |= K.disc(m['cx'], m['cz'], b_r)
        f.edge = K.edge_distance(disc_all)
        inside = set()                        # every building's footprint, walls included: indoors is not street
        for m in needles:
            for b in m['buildings']:
                if b['fy'] == fy:
                    inside |= K.rect(*b['box']) if b['box'] else K.disc(*b['round'])
        f.cells = {c for c in disc_all if f.edge[c] > 1} - halls - inside
        f.open = open_cells(w, f)
        f.keepout = {c for c in f.cells if f.edge[c] <= 1 + promenade}
    return [by_y[y] for y in sorted(by_y)]


def keepouts(floors, needles):
    """The cells kept free of props on each floor: flights, gateways, bridge corridors (n['ways']), door approaches,
    lawns."""
    ways = set()
    for n in needles:
        for x, z in n.get('ways', ()):
            ways |= K.rect(x - WAY_PAD, z - WAY_PAD, x + WAY_PAD, z + WAY_PAD)
    for f in floors:
        f.keepout |= ways & f.cells
        for n in needles:
            for b in n['buildings']:
                if b.get('door') is None or b['fy'] != f.fy:
                    continue
                ox, _, oz = b['outside']
                ux, uz = ox - b['door'][0], oz - b['door'][2]
                f.keepout |= K.rect(ox - DOOR_APRON, oz - DOOR_APRON, ox + DOOR_APRON, oz + DOOR_APRON)
                for d in range(DOOR_RUN + 1):
                    cx_, cz_ = ox + ux * d, oz + uz * d
                    f.keepout |= K.rect(cx_ - 1, cz_ - 1, cx_ + 1, cz_ + 1)
            for g in n.get('greens', ()):
                if g['fy'] == f.fy:
                    lawn(f, g['cells'])
            if n.get('garden_cells') and n['tiers'][2][0] == f.fy:
                lawn(f, n['garden_cells'])


def lawn(f, cells):
    for x, z in cells:
        f.keepout |= K.rect(x - LAWN_PAD, z - LAWN_PAD, x + LAWN_PAD, z + LAWN_PAD)
    f.lawn |= {(x, z) for x, z in cells if all((x + i, z + j) in cells for i in (-1, 0, 1) for j in (-1, 0, 1))}


# ------------------------------------------------------------------ the props
def lamp_light(fy, k):
    return SOUL if fy >= SOUL_FROM_Y and k % SOUL_EVERY == 1 else LANTERN


def rim_lamps(S, f, parapet):
    """Street lamps in the parapet line, RIM_LAMP_EVERY apart round each disc of the floor."""
    k = 0
    for n, cx, cz, r, kind, nr in f.discs:
        rim = [(x, z) for x, z in K.perimeter(K.disc(cx, cz, r))
               if (b := S.w.get(x, f.fy, z)) is not None and b.name == parapet
               and S.free(x, f.fy + 1, z) and S.free(x, f.fy + 2, z)]
        if not rim:
            continue
        count = max(4, round(2 * math.pi * r / RIM_LAMP_EVERY))
        used = []
        for j in range(count):
            th = 2 * math.pi * (j + 0.5) / count
            px, pz = cx + r * math.cos(th), cz + r * math.sin(th)
            x, z = min(rim, key=lambda c: math.hypot(c[0] + 0.5 - px, c[1] + 0.5 - pz))
            if math.hypot(x + 0.5 - px, z + 0.5 - pz) > 2.5 or any(max(abs(x - a), abs(z - b)) < 3 for a, b in used):
                continue
            for y in range(f.fy + 1, f.fy + RIM_LAMP_H):
                S.put(x, y, z, POST)
            S.put(x, f.fy + RIM_LAMP_H, z, lamp_light(f.fy, k))
            used.append((x, z))
            S.props.append(dict(kind='street lamp', fy=f.fy, cells=set(),
                                at=(x + 0.5, f.fy + RIM_LAMP_H + 0.5, z + 0.5)))
            k += 1


def door_lanterns(S, needles):
    """A lantern hanging under the eave over every house and shop door (the hip roof overhangs the door's outside),
    and one under each corner of the eaves, lighting the lanes between the houses from above."""
    for n in needles:
        for b in n['buildings']:
            if b['kind'] not in ('house', 'market house') or not b.get('h') or not b.get('box'):
                continue
            fy, y = b['fy'], b['fy'] + b['h'] - 1
            x0, z0, x1, z1 = b['box']
            spots = [((x, z), 'eave lantern') for x in (x0 - 1, x1 + 1) for z in (z0 - 1, z1 + 1)]
            if b.get('door') is not None:
                spots.insert(0, ((b['outside'][0], b['outside'][2]), 'door lantern'))
            for (x, z), kind in spots:
                if S.w.get(x, y + 1, z) is not None and S.free(x, y, z) and S.free(x, y - 1, z):
                    S.put(x, y, z, LANTERN, hanging=True)
                    S.props.append(dict(kind=kind, fy=fy, cells=set(), at=(x + 0.5, y + 0.5, z + 0.5)))


def bridge_lamps(S, needles, parapet):
    """Lanterns on the bridge parapets, every BRIDGE_LAMP_EVERY rail blocks: rail blocks that stand off every floor."""
    discs = [(m['cx'], m['cz'], r, fy) for m in needles for fy, r, _ in m['tiers']]
    rail = {}
    for (x, y, z), b in S.w.blocks.items():
        if b.name != parapet or y < K.CITY_LOW_Y:
            continue
        if any(fy - 1 <= y <= fy + 8 and math.hypot(x - cx, z - cz) <= r + 0.5 for cx, cz, r, fy in discs):
            continue
        rail[(x, z)] = max(rail.get((x, z), y), y)
    for part in K.components(set(rail)):
        cells = sorted(part)
        xs, zs = [x for x, _ in cells], [z for _, z in cells]
        along = (lambda c: c[0]) if max(xs) - min(xs) >= max(zs) - min(zs) else (lambda c: c[1])
        cells.sort(key=along)
        for c in cells[BRIDGE_LAMP_EVERY // 2::BRIDGE_LAMP_EVERY]:
            y = rail[c] + 1
            if S.free(c[0], y, c[1]):
                S.put(c[0], y, c[1], LANTERN)
                S.props.append(dict(kind='bridge lamp', fy=rail[c], cells=set(), at=(c[0] + 0.5, y + 0.5, c[1] + 0.5)))


def terrace_banners(S, f):
    """Banners on the terrace walls of the next tier, facing out over the floor, BANNER_EVERY apart."""
    k = 0
    for n, cx, cz, r, kind, nr in f.discs:
        if nr is None:
            continue
        wall = K.perimeter(K.disc(cx, cz, nr))
        spots = []
        for x, z in wall:
            for (dx, dz) in N4:
                c = (x + dx, z + dz)
                if c not in f.open or c in f.keepout or (c[0] - dx, c[1] - dz) != (x, z):
                    continue
                if math.hypot(c[0] - cx, c[1] - cz) <= math.hypot(x - cx, z - cz):
                    continue
                y = f.fy + 3
                wb, wb2 = S.w.get(x, y, z), S.w.get(x, y - 1, z)
                if wb is None or wb2 is None or 'glass' in wb.name or 'glass' in wb2.name:
                    continue
                if S.free(c[0], y, c[1]) and S.free(c[0], y - 1, c[1]):
                    spots.append((c, (-dx, -dz)))
        spots.sort(key=lambda s: math.atan2(s[0][1] - cz, s[0][0] - cx))
        used = []
        for (c, d) in spots:
            if any(max(abs(c[0] - a), abs(c[1] - b)) < BANNER_EVERY for a, b in used):
                continue
            S.put(c[0], f.fy + 3, c[1], BANNERS[k % len(BANNERS)], wall=name(d))
            used.append(c)
            S.props.append(dict(kind='banner', fy=f.fy, cells=set(), at=(c[0] + 0.5, f.fy + 3, c[1] + 0.5)))
            k += 1


def flower(seed, *c):
    return FLOWERS[int(K.rnd(seed, *c) * len(FLOWERS))]


def lawn_flowers(S, needles):
    """Flowers scattered in the lawns and the cherry garden (walk-through, so the walks are unchanged)."""
    for n in needles:
        sets = [(g['fy'], g['cells']) for g in n.get('greens', ())]
        if n.get('garden_cells'):
            sets.append((n['tiers'][2][0], n['garden_cells']))
        for fy, cells in sets:
            for x, z in sorted(cells):
                b = S.w.get(x, fy - 1, z)
                if b is None or b.name != 'grass_block' or not S.free(x, fy, z) or not S.free(x, fy + 1, z):
                    continue
                if K.rnd(77, x, z) < LAWN_FLOWERS:
                    S.put(x, fy, z, flower(78, x, z))


def far(c, used, gap):
    return all(max(abs(c[0] - a), abs(c[1] - b)) >= gap for a, b in used)


def open_sky(S, f, cells):
    """Nothing but leaves over the cells from 3 blocks over the floor up to SKY_CLEAR (no stall or bench under a crown's
    overhang or a bridge)."""
    return not any((b := S.w.get(x, y, z)) is not None and 'leaves' not in b.name
                   for x, z in cells for y in range(f.fy + 3, f.fy + SKY_CLEAR))


def place(S, f, kind, cells, build, at, sky=True, **extra):
    """Place a prop if its cells are allowed, open to the sky (sky=True) and lane_ok; build() puts its blocks."""
    cells = list(cells)
    if not f.allowed(cells) or sky and not open_sky(S, f, cells) or not lane_ok(f.open, cells):
        return False
    build()
    S.add(kind, f, cells, at, **extra)
    return True


def fountains(S, f):
    """Moonwell fountains on the widest open spots of a big floor: a 3 x 3 basin of quartz bricks round water, soul
    lanterns on its chiseled blackstone corners."""
    if max(r for _, _, _, r, _, _ in f.discs) < FOUNTAIN_MIN_R:
        return []
    spots = [c for c in f.open if f.allowed(K.rect(c[0] - FOUNTAIN_ROOM, c[1] - FOUNTAIN_ROOM,
                                                   c[0] + FOUNTAIN_ROOM, c[1] + FOUNTAIN_ROOM))]
    placed = []
    for x, z in sorted(spots, key=lambda c: K.rnd(31, *c)):
        if len(placed) >= FOUNTAINS_PER_FLOOR:
            break
        cells = K.rect(x - 1, z - 1, x + 1, z + 1)
        fy = f.fy

        def build(x=x, z=z):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if i == j == 0:
                        S.put(x, fy, z, 'water')
                    elif i and j:
                        S.put(x + i, fy, z + j, BASIN_CORNER)
                        S.put(x + i, fy + 1, z + j, SOUL)
                    else:
                        S.put(x + i, fy, z + j, BASIN)
        if place(S, f, 'fountain', cells, build, (x + 0.5, fy + 1, z + 0.5)):
            placed.append((x, z))
            m = 1 + FOUNTAIN_WALK                      # a walk round the basin
            f.reserved |= K.rect(x - m, z - m, x + m, z + m) - set(cells)
    return placed


def bench(S, f, c, face, along, kind='bench', sky=True):
    """A bench of two warped stairs facing `face`, between two moss planters with flowers, running `along`; c is its
    first seat."""
    (x, z), (ax, az) = c, along
    cells = [(x - ax, z - az), (x, z), (x + ax, z + az), (x + 2 * ax, z + 2 * az)]
    fy = f.fy

    def build():
        for i, (cx_, cz_) in enumerate(cells):
            if i in (0, 3):
                S.put(cx_, fy, cz_, PLANTER)
                S.put(cx_, fy + 1, cz_, flower(5, cx_, cz_))
            else:
                S.put(cx_, fy, cz_, BENCH, facing=name((-face[0], -face[1])))
    return place(S, f, kind, cells, build, (x + ax + 0.5, fy + 0.5, z + az + 0.5), sky=sky)


def view_benches(S, f):
    """Benches just inside the promenade (their seats BENCH_IN from the rim, so a walk 3 wide passes outside them),
    facing out over the parapet to the view, BENCH_GAP apart."""
    used = [next(iter(p['cells'])) for p in S.props if p['kind'].startswith('bench') and p['fy'] == f.fy]
    for n, cx, cz, r, kind, nr in f.discs:
        ring = sorted((c for c in f.open if f.edge.get(c) in BENCH_IN and math.hypot(c[0] - cx, c[1] - cz) <= r + 0.5),
                      key=lambda c: math.atan2(c[1] - cz, c[0] - cx))
        for x, z in ring:
            if not far((x, z), used, BENCH_GAP):
                continue
            ox, oz = x - cx, z - cz
            for along in ((1, 0), (0, 1)) if abs(oz) >= abs(ox) else ((0, 1), (1, 0)):
                face = (0, 1 if oz > 0 else -1) if along == (1, 0) else (1 if ox > 0 else -1, 0)
                done = False
                for shift in (0, -1, 1, -2):
                    first = (x + along[0] * shift, z + along[1] * shift)
                    cells = [(first[0] + along[0] * i, first[1] + along[1] * i) for i in range(-1, 3)]
                    if min(f.edge.get(c, 0) for c in cells) < BENCH_IN[0]:
                        continue
                    if bench(S, f, first, face, along, 'bench facing the view'):
                        used.append((x, z))
                        done = True
                        break
                if done:
                    break


def wall_benches(S, f):
    """Benches with their backs to a house or terrace wall, facing out over the street, BENCH_GAP apart."""
    used = [next(iter(p['cells'])) for p in S.props if p['kind'].startswith('bench') and p['fy'] == f.fy]
    for c in sorted(f.open, key=lambda c: K.rnd(17, *c)):
        if not far(c, used, BENCH_GAP):
            continue
        d = wall_side(S, f, c)
        if d is None:
            continue
        along = (abs(d[1]), abs(d[0]))
        cells = [(c[0] + along[0] * i, c[1] + along[1] * i) for i in range(-1, 3)]
        if not all(wall_side(S, f, q) == d for q in cells):
            continue
        if bench(S, f, c, (-d[0], -d[1]), along, 'bench against a wall', sky=False):
            used.append(c)


def fountain_benches(S, f, spots):
    """Benches round each fountain, facing it across the walk kept round its basin."""
    for x, z in spots:
        d = FOUNTAIN_BENCH
        for face, first, along in (((0, -1), (x - 1, z + d), (1, 0)), ((0, 1), (x - 1, z - d), (1, 0)),
                                   ((-1, 0), (x + d, z - 1), (0, 1)), ((1, 0), (x - d, z - 1), (0, 1))):
            bench(S, f, first, face, along, 'bench by the fountain')


def stall(S, f, anchor, front, kind_i):
    """A market stall 3 wide and 2 deep, its counter facing `front`: a quartz counter of three top slabs with the
    trade's wares on it, the vendor behind between two warped fence posts that carry a striped wool awning over the
    stall and its customers' row, and a lantern hanging under the awning's front."""
    fx, fz = front
    rx, rz = (-fz, fx)
    ax, az = anchor
    t = STALLS[kind_i % len(STALLS)]

    def at(u, v):
        return (ax + u * rx - v * fx, az + u * rz - v * fz)
    cells = [at(u, v) for u in range(3) for v in range(2)]
    custom = [at(u, -v) for u in range(3) for v in range(1, STALL_FRONT + 1)]
    if not f.allowed(custom):
        return False
    fy = f.fy

    def build():
        wares = [t['counter'][0], t['back'][0], t['counter'][1]]
        for u in range(3):
            x, z = at(u, 0)
            S.put(x, fy, z, COUNTER, half='top')
            b, p = wares[u]
            S.put(x, fy + 1, z, b, **p)
        for u in (0, 2):
            x, z = at(u, 1)
            for y in range(fy, fy + 3):
                S.put(x, y, z, FENCE)
        x, z = at(1, 1)
        S.put(x, fy, z, VENDOR, facing=name(front))
        b, p = t['back'][1]                               # more stock beside the stall, against its back post
        sx, sz = at(3, 1)
        if (sx, sz) in f.open and f.allowed([(sx, sz)]) and lane_ok(f.open - set(cells), [(sx, sz)]):
            S.put(sx, fy, sz, b, **p)
            f.open.discard((sx, sz))
        for u in range(3):
            for v in range(-1, 2):
                x, z = at(u, v)
                S.put(x, fy + 3, z, t['awning'][u % 2])
        x, z = at(1, -1)
        S.put(x, fy + 2, z, LANTERN, hanging=True)
    mx, mz = at(1, 0)
    ok = place(S, f, f'{t["trade"]} stall', cells, build, (mx + 0.5, fy + 3.5, mz + 0.5), trade=t['trade'])
    if ok:
        f.reserved |= set(custom)
    return ok


def stall_clusters(S, f, start_kind):
    """Small market clusters: STALLS_PER_CLUSTER stalls near each other on the floor's most open spots, the first
    cluster's anchor where most open cells lie within STALL_REACH."""
    central = [d for d in f.discs if d[0]['name'] == 'central']
    if not central:
        return start_kind
    n_clusters = STALL_CLUSTERS.get(central[0][4], 0)
    if not n_clusters:
        return start_kind
    cx, cz = central[0][1], central[0][2]
    free = [c for c in f.open if c not in f.keepout and math.hypot(c[0] - cx, c[1] - cz) <= central[0][3]]
    freeset = set(free)

    def room(c):
        return sum(1 for i in range(-4, 5) for j in range(-4, 5) if (c[0] + i, c[1] + j) in freeset)
    ranked = sorted(free, key=lambda c: (-room(c), K.rnd(9, *c)))
    anchors = []
    k = start_kind
    for a in ranked[:400]:
        if len(anchors) >= n_clusters:
            break
        if not far(a, anchors, CLUSTER_GAP):
            continue
        made = 0
        near = sorted((c for c in free if max(abs(c[0] - a[0]), abs(c[1] - a[1])) <= STALL_REACH),
                      key=lambda c: (abs(c[0] - a[0]) + abs(c[1] - a[1]), K.rnd(10, *c)))
        for c in near:
            if made >= STALLS_PER_CLUSTER:
                break
            for front in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                if stall(S, f, c, front, k):
                    made += 1
                    k += 1
                    break
        if made:
            anchors.append(a)
            barrels_near(S, f, a, 6)
    return k


def wall_side(S, f, c):
    """The side (dx, dz) of cell c that has a building or terrace wall against it (a full block at fy and fy+1), or
    None."""
    x, z = c
    for d in N4:
        b0, b1 = S.w.get(x + d[0], f.fy, z + d[1]), S.w.get(x + d[0], f.fy + 1, z + d[1])
        if b0 is not None and b1 is not None and material(b0.name).shape == 'full' \
                and (x + d[0], z + d[1]) not in f.open:
            return d
    return None


def barrel_stack(S, f, c, d):
    """Two to three barrels, crates and sacks against a wall: d is the wall's side; the stack runs along it."""
    ax, az = (abs(d[1]), abs(d[0]))
    x, z = c
    cells = [(x, z), (x + ax, z + az)]
    fy = f.fy

    def build():
        S.put(x, fy, z, 'barrel', facing='+y')
        S.put(x, fy + 1, z, 'barrel', facing='+y')
        S.put(x + ax, fy, z + az, 'hay_block' if K.rnd(3, x, z) < 0.5 else 'composter')
    return place(S, f, 'barrels and crates', cells, build, (x + 0.5, fy + 1.5, z + 0.5), sky=False)


def barrels_near(S, f, a, reach):
    used = [next(iter(p['cells'])) for p in S.props if p['kind'] == 'barrels and crates' and p['fy'] == f.fy]
    for c in sorted((c for c in f.open if max(abs(c[0] - a[0]), abs(c[1] - a[1])) <= reach),
                    key=lambda c: K.rnd(4, *c)):
        d = wall_side(S, f, c)
        if d and far(c, used, 3) and barrel_stack(S, f, c, d):
            return


def wall_props(S, f):
    """Planters of mixed flowers along house and terrace walls, and now and then a stack of barrels."""
    planters = []
    barrels = [next(iter(p['cells'])) for p in S.props if p['kind'] == 'barrels and crates' and p['fy'] == f.fy]
    for c in sorted(f.open, key=lambda c: K.rnd(12, *c)):
        d = wall_side(S, f, c)
        if d is None:
            continue
        ax, az = abs(d[1]), abs(d[0])
        if K.rnd(13, *c) < 0.2:
            if far(c, barrels, BARREL_GAP) and barrel_stack(S, f, c, d):
                barrels.append(c)
            continue
        if not far(c, planters, PLANTER_GAP):
            continue
        L_ = 3 if K.rnd(14, *c) < 0.5 else 2
        cells = [(c[0] + ax * i, c[1] + az * i) for i in range(L_)]
        if not all(wall_side(S, f, q) == d for q in cells):
            continue
        fy = f.fy

        def build(cells=cells):
            for x, z in cells:
                S.put(x, fy, z, PLANTER)
                S.put(x, fy + 1, z, flower(15, x, z))
        mx, mz = cells[len(cells) // 2]
        if place(S, f, 'planter', cells, build, (mx + 0.5, fy + 1.5, mz + 0.5), sky=False):
            planters.append(c)


def street_trees(S, f):
    """Cherry street trees on the wide spots: a trunk 4 high, the crown from the fourth block up."""
    used = [(x, z) for (x, y, z), b in S.w.blocks.items() if y == f.fy and b.name == TREE_LOG]
    fy = f.fy
    for x, z in sorted(f.open, key=lambda c: K.rnd(21, *c)):
        if not far((x, z), used, TREE_GAP):
            continue
        if not f.allowed(K.rect(x - TREE_ROOM, z - TREE_ROOM, x + TREE_ROOM, z + TREE_ROOM)):
            continue
        if any(S.w.get(x + i, y, z + j) is not None for i in range(-2, 3) for j in range(-2, 3)
               for y in range(fy + 2, fy + 7)):
            continue

        def build(x=x, z=z):
            for y in range(fy, fy + 4):
                S.put(x, y, z, TREE_LOG)
            for i in range(-2, 3):
                for j in range(-2, 3):
                    for y, rr in ((fy + 3, 2), (fy + 4, 2), (fy + 5, 1)):
                        if (i or j or y > fy + 3) and abs(i) <= rr and abs(j) <= rr and not (abs(i) == abs(j) == 2) \
                                and S.free(x + i, y, z + j):
                            S.put(x + i, y, z + j, TREE_LEAVES)
            S.put(x, fy + 6, z, TREE_LEAVES)
        if place(S, f, 'street tree', [(x, z)], build, (x + 0.5, fy + 4.5, z + 0.5)):
            used.append((x, z))


def signposts(S, f, needles):
    """A signpost at the foot of each flight: a warped fence post with a hanging sign on an arm."""
    fy = f.fy
    for n in needles:
        for lo, hi, width, mid in n.get('flights', ()):
            if lo != fy:
                continue
            mx, mz = int(mid[0]), int(mid[2])
            cands = sorted((c for c in f.open if max(abs(c[0] - mx), abs(c[1] - mz)) <= SIGN_REACH),
                           key=lambda c: (abs(c[0] - mx) + abs(c[1] - mz), c))
            for x, z in cands:
                arm = next(((x + dx, z + dz) for dx, dz in N4 if (x + dx, z + dz) in f.open
                            and S.free(x + dx, fy + 2, z + dz) and S.free(x + dx, fy + 1, z + dz)), None)
                if arm is None or not f.allowed([(x, z)]):
                    continue
                d = (arm[0] - x, arm[1] - z)

                def build(x=x, z=z, arm=arm, d=d):
                    for y in range(fy, fy + 3):
                        S.put(x, y, z, FENCE)
                    S.put(arm[0], fy + 2, arm[1], FENCE)
                    S.put(arm[0], fy + 1, arm[1], SIGN, facing=name((d[1], d[0])))
                if lane_ok(f.open, [(x, z)]):
                    build()
                    S.add('signpost', f, [(x, z)], (x + 0.5, fy + 2.5, z + 0.5))
                    break


# ------------------------------------------------------------------ light
def dark_cells(S, f):
    from blockrender.light import block_light
    if not f.open:
        return []
    xs, zs = [x for x, _ in f.open], [z for _, z in f.open]
    lit = block_light(S.w, box=((min(xs), f.fy, min(zs)), (max(xs), f.fy, max(zs))))
    return [c for c in f.open if lit.get((c[0], f.fy, c[1]), 0) < STREET_MIN_LIGHT]


def wall_lamps(S, f):
    """Sea lanterns set flush into the terrace wall of the next tier at head height, facing out over the floor, every
    WALL_LAMP_EVERY blocks (the stairwells' lamps, outside): light with nothing on the walk."""
    fy = f.fy
    for n, cx, cz, r, kind, nr in f.discs:
        if nr is None:
            continue
        wall = sorted((c for c in K.perimeter(K.disc(cx, cz, nr))
                       if any((c[0] + dx, c[1] + dz) in f.open and math.hypot(c[0] + dx - cx, c[1] + dz - cz) > nr
                              for dx, dz in N4)), key=lambda c: math.atan2(c[1] - cz, c[0] - cx))
        used = []
        for x, z in wall:
            b = S.w.get(x, fy + 1, z)
            if b is None or b.name not in S.terrace or not far((x, z), used, WALL_LAMP_EVERY):
                continue
            S.put(x, fy + 1, z, FLOOR_LAMP)
            used.append((x, z))
            S.props.append(dict(kind='wall lamp', fy=fy, cells=set(), at=(x + 0.5, fy + 1.5, z + 0.5)))


def tree_lantern(S, f, c):
    """A lantern hanging under a cherry tree's leaves near the dark cell c (2 blocks or more over the floor)."""
    fy = f.fy
    for p in diamond(c, 3):
        for y in range(fy + 2, fy + 6):
            above = S.w.get(p[0], y + 1, p[1])
            if above is not None and 'leaves' in above.name and S.free(p[0], y, p[1]) and \
                    all(S.free(p[0], yy, p[1]) or passable(S.w.get(p[0], yy, p[1])) for yy in range(fy, y)):
                S.put(p[0], y, p[1], LANTERN, hanging=True)
                S.stones.setdefault(fy, []).append(c)
                S.props.append(dict(kind='lantern in a tree', fy=fy, cells=set(), at=(p[0] + 0.5, y + 0.5, p[1] + 0.5)))
                return True
    return False


def ground_lantern(S, f, c):
    """A lantern standing on the grass of a lawn near the dark cell c, where it narrows no walk."""
    fy = f.fy
    for p in sorted(diamond(c, 2), key=lambda q: abs(q[0] - c[0]) + abs(q[1] - c[1])):
        b = S.w.get(p[0], fy - 1, p[1])
        if b is not None and b.name == 'grass_block' and p in f.open and p not in f.reserved \
                and lane_ok(f.open, [p]):
            S.put(p[0], fy, p[1], LANTERN)
            S.add('lantern on the grass', f, [p], (p[0] + 0.5, fy + 0.5, p[1] + 0.5))
            S.stones.setdefault(fy, []).append(c)
            return True
    return False


def diamond(c, r):
    return [(c[0] + i, c[1] + j) for i in range(-r, r + 1) for j in range(-r + abs(i), r - abs(i) + 1)]


def light_floor(S, f):
    """Lamp posts where the floor is still darker than STREET_MIN_LIGHT, chosen greedily to cover most dark cells (a
    post's lantern at fy + 2 lights cells within POST_REACH steps to 8 or more); a dark cell no post can reach gets a
    sea lantern flush in the paving under it or beside it."""
    fy = f.fy
    for _ in range(LIGHT_ROUNDS):
        dark = set(dark_cells(S, f))
        if not dark:
            return
        S.stones[fy] = []                        # dark cells already answered this round
        gain = {}
        for d in dark:
            for p in diamond(d, POST_REACH):
                if p in f.open and (f.allowed([p]) or p in f.lawn and p not in f.reserved):
                    gain[p] = gain.get(p, 0) + 1
        while dark and gain:
            p = max(gain, key=lambda q: (gain[q], -K.rnd(41, *q)))
            if gain[p] <= 0:
                break
            if not lane_ok(f.open, [p]) or p not in f.open:
                del gain[p]
                continue
            S.put(p[0], fy, p[1], POST)
            S.put(p[0], fy + 1, p[1], POST)
            S.put(p[0], fy + 2, p[1], LANTERN)
            S.add('lamp post', f, [p], (p[0] + 0.5, fy + 2.5, p[1] + 0.5))
            del gain[p]
            for d in diamond(p, POST_REACH):
                if d in dark:
                    dark.discard(d)
                    for q in diamond(d, POST_REACH):
                        if q in gain:
                            gain[q] -= 1
        for c in sorted(dark):                   # out of every post's reach: a lantern in a tree, or a lamp stone
            if any(abs(c[0] - q[0]) + abs(c[1] - q[1]) <= 4 for q in S.stones.get(fy, ())):
                continue
            if tree_lantern(S, f, c) or ground_lantern(S, f, c):
                continue
            for p in [c] + [(c[0] + dx, c[1] + dz) for dx, dz in N4]:
                b = S.w.get(p[0], fy - 1, p[1])
                if p in f.cells and b is not None and b.name in S.paving and passable(S.w.get(p[0], fy, p[1])):
                    S.put(p[0], fy - 1, p[1], FLOOR_LAMP)
                    S.stones.setdefault(fy, []).append(p)
                    S.props.append(dict(kind='lamp stone', fy=fy, cells=set(), at=(p[0] + 0.5, fy, p[1] + 0.5)))
                    break


# ------------------------------------------------------------------ the pass
def street_life(w, needles, parapet, paving, promenade, terrace):
    """Furnish every floor's walks (see the module notes). Returns dict(props, lights, floors, before, counts,
    entities): before() rebuilds the city as it was."""
    S = Street(w)
    S.paving = set(paving)
    S.stones = {}
    S.terrace = set(terrace)
    floors = floors_of(w, needles, parapet, promenade)
    keepouts(floors, needles)
    open_before = {f.fy: set(f.open) for f in floors}
    door_lanterns(S, needles)
    bridge_lamps(S, needles, parapet)
    lawn_flowers(S, needles)
    k = 0
    for f in floors:
        rim_lamps(S, f, parapet)
        terrace_banners(S, f)
        wall_lamps(S, f)
        spots = fountains(S, f)
        k = stall_clusters(S, f, k)
        fountain_benches(S, f, spots)
        signposts(S, f, needles)
        view_benches(S, f)
        wall_benches(S, f)
        street_trees(S, f)
        wall_props(S, f)
    for f in floors:
        light_floor(S, f)
    counts = {}
    for p in S.props:
        key = 'stall' if p['kind'].endswith(' stall') else p['kind']
        counts[key] = counts.get(key, 0) + 1
    return dict(props=S.props, lights=S.lights, floors=floors, open_before=open_before, counts=counts,
                before=S.before, entities=S.entities, log=S.log)
