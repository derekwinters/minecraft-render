"""Lothras: the interiors of its buildings, and the kit that furnishes, lights and checks them.

USER: "I want to add interiors to all the buildings. Small houses would be dwellings. Other buildings
would have different dedicated roles [...] Make sure everything has good lighting but be creative with
sources to match the theme of the building, and make sure to leave walking paths through the areas.
Sometimes you have put too many things close together with no room to walk."

So every room here is laid out round a clear walk first and furnished second:

- **Furniture stands against the walls, one block deep** (`pack`). Each piece has a use face (the cell a
  player stands on to use it, in front of it), and a piece is only placed when every use face in the room
  can still be reached from the door by a window 2 blocks square (`wide_reach`): a walk 2 wide with
  2 blocks of headroom. A piece that would close a walk is left out, so a small room gets fewer pieces,
  never a crowded floor. At most MAX_FILL of the floor carries furniture.
- **Light is chosen to fit the building** (`light_up`): each kind of room offers its own light sources
  (lanterns on barrels and candles on tables in a dwelling, candles and hidden glowstone in a chapel,
  forge glow and lanterns on chains in the armory, end rods and sea lanterns behind glass in the
  Arcanum...), and the fewest of them are placed, best themed first, until every cell a player stands
  on has block light MIN_LIGHT or more (blockrender.light, Bedrock levels).
- **Every interior is recorded** (b['interior']) so tests/test_lothras_interiors.py walks it with
  blockrender.walk and lights it with blockrender.light: every room reached from the door, every use face
  reached 2 wide, every standing cell lit, the floor not overfilled.

The big halls (the Arcanum, the armory and its lounge) are in lothras_arcanum.py and lothras_armory.py, on this kit.
Every size is an ESTIMATE unless marked USER. Bedrock blocks only (the user plays Bedrock); item frames
and armour stands are entities, which the exports list for placing by hand.
"""
from __future__ import annotations

import math
from collections import defaultdict, deque

import citykit as K
import roles as style_roles             # the Highneedle style's role palettes
from blockrender import World
from blockrender.light import FACES, _opaque, _solid_faces, block_light, feet_cell
from blockrender.walk import Walker

PAL = style_roles.palette()

# ------------------------------------------------------------------ walking and light (ESTIMATES)
MIN_LIGHT = 8            # block light on every cell a player stands on inside (no hostile mobs spawn at 8+);
                         # the same level as the stairwells (lothras.MIN_LIGHT)
MAX_FILL = 0.45          # at most this share of a room's floor carries furniture (USER: "too many things close
                         # together with no room to walk")
WIDE_MIN = 4             # a room this wide or more (inside, both ways) keeps every use face on a 2-wide walk;
                         # narrower rooms (turrets, wayshrines) are checked 1 wide
HEADROOM = 2             # blocks of clear space over every walk (blockrender.walk)

# ------------------------------------------------------------------ dwellings (ESTIMATES)
DWELLING_MIN = (4, 5)    # the least clear inside of a dwelling (the lots in lothras.HOUSE_SIZES are 2 more)
BEDS = ('green_bed', 'cyan_bed', 'white_bed', 'light_blue_bed')           # seeded per house
RUGS = ('green_carpet', 'white_carpet', 'cyan_carpet', 'light_blue_carpet')
FLOWERS = ('red_tulip', 'blue_orchid', 'azure_bluet', 'allium', 'oxeye_daisy', 'cornflower')
LANTERN_DROP = 3         # a hanging lantern hangs this far above the floor (on chains from a higher ceiling)

# ------------------------------------------------------------------ shops by trade (ESTIMATES)
TRADES = ('baker', 'herbalist', 'cartographer', 'fletcher', 'weaver', 'jeweller')

# ------------------------------------------------------------------ chapels and keeps (ESTIMATES)
KEEP_HALL_H = 7          # the central keep's great hall: 7 high under a ceiling (the keep is 17 high; the space
                         # over the ceiling is closed, left for a later upper storey)
PEAK_KEEP_H = 5          # a peak keep's guard room: 5 high under a ceiling
WOOD, WOOD_STAIRS, WOOD_SLAB, FENCE = PAL['wood'], PAL['wood_stairs'], PAL['wood_slab'], PAL['fence']
CEIL = PAL['trim']                       # ceilings put into tall buildings: quartz bricks
ALTAR, GOLD = PAL['keystone'], PAL['gold']

DIR = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
NAME = {v: k for k, v in DIR.items()}
OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}


def name_of(d):
    return NAME[d]


def perp(d):
    return [(d[1], d[0]), (-d[1], -d[0])]


# ------------------------------------------------------------------ a spatial index of the city
class Index:
    """The city's block positions bucketed by 16 x 16 column, so a building's neighbourhood can be cut out
    as a small World (for walking and light) without scanning the whole city."""

    def __init__(self, w):
        self.w = w
        self.cols = defaultdict(set)
        for (x, y, z) in w.blocks:
            self.cols[(x >> 4, z >> 4)].add((x, y, z))

    def refresh(self, box):
        """Bring the index up to date inside box (after building in it)."""
        (x0, y0, z0), (x1, y1, z1) = box
        blocks = self.w.blocks
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                col = self.cols[(x >> 4, z >> 4)]
                for y in range(y0, y1 + 1):
                    if (x, y, z) in blocks:
                        col.add((x, y, z))
                    else:
                        col.discard((x, y, z))

    def world(self, box, pad=0):
        """A World holding the city's blocks inside box grown by pad."""
        (x0, y0, z0), (x1, y1, z1) = box
        x0, y0, z0, x1, y1, z1 = x0 - pad, y0 - pad, z0 - pad, x1 + pad, y1 + pad, z1 + pad
        out = World()
        blocks = self.w.blocks
        for cx in range(x0 >> 4, (x1 >> 4) + 1):
            for cz in range(z0 >> 4, (z1 >> 4) + 1):
                for p in self.cols.get((cx, cz), ()):
                    if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1:
                        b = blocks.get(p)
                        if b is not None:
                            out.blocks[p] = b
        return out


# ------------------------------------------------------------------ an interior's plan
class Plan:
    """One building's interior while it is furnished: its floor cells (per floor top y), the door,
    the furniture cells, the use faces, the rooms, labels for the pictures and the lights placed."""

    def __init__(self, w, kind, fy, cells, start, box, wide=True, name=None):
        self.w, self.kind, self.fy = w, kind, fy
        self.levels = {fy: set(cells)}
        self.start = start                       # (x, fy, z): the cell just inside the door
        self.box = box                           # ((x0, y0, z0), (x1, y1, z1)) round the whole building
        self.wide = wide
        self.name = name or kind
        self.taken = {fy: set()}                 # furniture cells (x, z) per floor
        self.keep = {fy: set()}                  # cells kept free (entries, walks, enchanting gaps)
        self.uses = []                           # (what, (x, y, z))
        self.rooms = {}                          # name: (x, y, z), a cell on the room's floor
        self.labels = []                         # (text, (x, y, z)) anchors for the pictures
        self.lights = []                         # (x, y, z, block)
        self.tops = []                           # (x, y, z): free tops of furniture where a lamp may stand
        self.tables = []                         # (x, y, z): table tops where candles may stand
        self.light_labels = []                   # (what, (x, y, z)) of each light light_up placed

    def add_level(self, fy, cells):
        self.levels[fy] = set(cells)
        self.taken.setdefault(fy, set())
        self.keep.setdefault(fy, set())

    def occupy(self, cells, fy=None):
        fy = self.fy if fy is None else fy
        self.taken.setdefault(fy, set()).update(cells)

    def free(self, fy=None):
        fy = self.fy if fy is None else fy
        return self.levels[fy] - self.taken.get(fy, set())

    def use(self, what, cell, fy=None):
        fy = self.fy if fy is None else fy
        self.uses.append((what, (cell[0], fy, cell[1])))

    def record(self):
        """The interior as stored on the building (b['interior']) for the tests and the pictures."""
        return dict(kind=self.kind, name=self.name, levels={k: set(v) for k, v in self.levels.items()},
                    start=self.start, box=self.box, wide=self.wide,
                    furniture={k: set(v) for k, v in self.taken.items()}, uses=list(self.uses),
                    rooms=dict(self.rooms), labels=list(self.labels), lights=list(self.lights),
                    light_labels=list(self.light_labels))


# ------------------------------------------------------------------ the walk inside a plan (fast grid check)
def wide_reach(free, start):
    """Cells covered by a window 2 x 2 cells that moves through `free` cells from a window holding `start`
    (a walk 2 blocks wide on one floor). Returns the set of covered cells."""
    def ok(x, z):
        return (x, z) in free and (x + 1, z) in free and (x, z + 1) in free and (x + 1, z + 1) in free
    sx, sz = start
    q = deque((x, z) for x in (sx - 1, sx) for z in (sz - 1, sz) if ok(x, z))
    seen = set(q)
    while q:
        x, z = q.popleft()
        for dx, dz in DIR.values():
            n = (x + dx, z + dz)
            if n not in seen and ok(*n):
                seen.add(n)
                q.append(n)
    return {(x + i, z + j) for x, z in seen for i in (0, 1) for j in (0, 1)}


def narrow_reach(free, start):
    q = deque([start]) if start in free else deque()
    seen = set(q)
    while q:
        x, z = q.popleft()
        for dx, dz in DIR.values():
            n = (x + dx, z + dz)
            if n in free and n not in seen:
                seen.add(n)
                q.append(n)
    return seen


def walk_ok(plan, fy=None, extra_taken=(), extra_uses=()):
    """Every use face on floor fy (and the room cells kept free) is reached from the door: by a 2-wide window
    in a wide plan, by a single cell otherwise; and every free cell is reached (no closed-off pockets)."""
    fy = plan.fy if fy is None else fy
    free = plan.levels[fy] - plan.taken[fy] - set(extra_taken)
    start = (plan.start[0], plan.start[2])
    reach = (wide_reach if plan.wide else narrow_reach)(free, start)
    near = narrow_reach(free, start)
    uses = [(x, z) for _, (x, y, z) in plan.uses if y == fy] + list(extra_uses)
    if any(u not in reach for u in uses):
        return False
    if any(c not in reach for c in plan.keep[fy]):
        return False
    return free <= near


# ------------------------------------------------------------------ furniture against the walls
def wall_dirs(cells):
    """{cell: [directions toward a wall]} for the cells of a floor next to something not on it."""
    out = {}
    for x, z in cells:
        ds = [d for d in DIR.values() if (x + d[0], z + d[1]) not in cells]
        if ds:
            out[(x, z)] = ds
    return out


def runs(plan, k, fy=None):
    """Every straight run of k free cells along a wall: (cells, use direction)."""
    fy = plan.fy if fy is None else fy
    cells = plan.levels[fy]
    free = cells - plan.taken[fy] - plan.keep[fy]
    wd = wall_dirs(cells)
    out = []
    for c, ds in sorted(wd.items()):
        for d in ds:
            for t in perp(d):
                line = [(c[0] + t[0] * i, c[1] + t[1] * i) for i in range(k)]
                if all(p in free and d in wd.get(p, ()) for p in line):
                    out.append((line, (-d[0], -d[1])))
    return out


def pack(plan, items, seed, fy=None, budget=MAX_FILL):
    """Place furniture `items` along the walls, one block deep, in turn: each item at the first run (in a
    seeded order, items that ask 'far' farthest from the door first) where every use face in the room stays
    reached 2 wide from the door. An item that fits nowhere is left out. Stops at the fill budget."""
    fy = plan.fy if fy is None else fy
    area = len(plan.levels[fy])
    sx, sz = plan.start[0], plan.start[2]
    placed = []
    for n, item in enumerate(items):
        k = item.length
        if len(plan.taken[fy]) + k > budget * area:
            continue
        cands = runs(plan, k, fy)
        if not cands:
            continue

        def key(c, n=n):
            line, d = c
            dist = sum(abs(x - sx) + abs(z - sz) for x, z in line) / len(line)
            r = K.rnd(seed, n, line[0][0] * 131 + line[0][1], d[0] * 3 + d[1])
            if item.where == 'far':
                return -dist + r * 2
            if item.where == 'near':
                return dist + r * 2
            return r
        for line, d in sorted(cands, key=key):
            uses = [(x + d[0], z + d[1]) for x, z in line] if item.use == 'all' else \
                   [(line[len(line) // 2][0] + d[0], line[len(line) // 2][1] + d[1])]
            if any(u not in plan.levels[fy] or u in plan.taken[fy] for u in uses):
                continue
            if not walk_ok(plan, fy, extra_taken=line, extra_uses=uses):
                continue
            plan.occupy(line, fy)
            for u in uses:
                plan.use(item.what, u, fy)
            item.place(plan, line, d, fy)
            mx, mz = line[len(line) // 2]
            plan.labels.append((item.label or item.what.capitalize(), (mx + 0.5, fy + 1, mz + 0.5)))
            placed.append((item, line, d))
            break
    return placed


class Item:
    """A piece of furniture `length` cells along a wall: place(plan, cells, use_dir, fy) puts its blocks.
    where: 'far' (from the door), 'near' or 'any'; use: 'mid' (one use face, in front of its middle) or
    'all' (in front of every cell)."""

    def __init__(self, what, length, place, where='any', use='all', label=None):
        self.what, self.length, self.place, self.where, self.use = what, length, place, where, use
        self.label = label


def _top(plan, x, y, z):
    plan.tops.append((x, y, z))


# ---- dwelling pieces
def bed_item(bed):
    def place(plan, cells, d, fy):
        (ax, az), (bx, bz) = cells
        facing = name_of((bx - ax, bz - az))
        plan.w.bed(ax, fy, az, bed, facing=facing)
    return Item('bed', 2, place, where='far', label='Bed')


def kitchen_item(long=False):
    def place(plan, cells, d, fy):
        f = name_of(d)
        w = plan.w
        w.put(cells[0][0], fy, cells[0][1], PAL['stove'], facing=f, lit=True)        # a lit smoker: warm glow
        w.put(cells[1][0], fy, cells[1][1], PAL['craft'])
        _top(plan, cells[1][0], fy + 1, cells[1][1])
        if long:
            w.put(cells[2][0], fy, cells[2][1], PAL['barrel'], facing='+y')
            _top(plan, cells[2][0], fy + 1, cells[2][1])
    return Item('kitchen', 3 if long else 2, place, where='near', label='Kitchen: smoker, crafting table' + (', barrel' if long else ''))


def dining_item(seats=2):
    """Chairs either side of a table along the wall (stairs facing away from the table)."""
    def place(plan, cells, d, fy):
        w = plan.w
        a, b = cells[0], cells[-1]
        t = cells[1:-1]
        w.put(a[0], fy, a[1], WOOD_STAIRS, facing=name_of((a[0] - t[0][0], a[1] - t[0][1])))
        w.put(b[0], fy, b[1], WOOD_STAIRS, facing=name_of((b[0] - t[-1][0], b[1] - t[-1][1])))
        for x, z in t:
            w.put(x, fy, z, WOOD_SLAB, half='top')
            plan.tables.append((x, fy + 1, z))
    return Item('table and chairs', 2 + seats - 1, place, label='Table and chairs')


def storage_item(kind='chest'):
    def place(plan, cells, d, fy):
        f = name_of(d)
        for i, (x, z) in enumerate(cells):
            if kind == 'chest' and i == 0:
                plan.w.put(x, fy, z, PAL['chest'], facing=f)
            else:
                plan.w.put(x, fy, z, PAL['barrel'], facing='+y')
                _top(plan, x, fy + 1, z)
    return Item('storage', 2, place, label='Chest and barrel' if kind == 'chest' else 'Barrels')


def shelf_item(lectern=True):
    def place(plan, cells, d, fy):
        (x, z), (x2, z2) = cells
        plan.w.put(x, fy, z, PAL['shelf'])
        plan.w.put(x, fy + 1, z, PAL['shelf'])
        if lectern:
            plan.w.put(x2, fy, z2, PAL['lectern'], facing=name_of(d))
        else:
            plan.w.put(x2, fy, z2, PAL['shelf'])
            _top(plan, x2, fy + 1, z2)
    return Item('books', 2, place, label='Bookshelf and lectern' if lectern else 'Bookshelves')


def plant_item(flower):
    def place(plan, cells, d, fy):
        (x, z), = cells
        plan.w.put(x, fy, z, PAL['barrel'], facing='+y')
        plan.w.put(x, fy + 1, z, PAL['pot'], plant=flower)
    return Item('flower pot on a barrel', 1, place, label='Flower pot on a barrel')


DWELLING_TEMPLATES = {   # name: pieces in order of importance (the packer leaves out what does not fit)
    'single': lambda v: [bed_item(v['bed']), kitchen_item(), dining_item(), storage_item(), plant_item(v['flower'])],
    'couple': lambda v: [bed_item(v['bed']), bed_item(v['bed']), kitchen_item(True), dining_item(),
                         storage_item(), plant_item(v['flower'])],
    'scholar': lambda v: [bed_item(v['bed']), shelf_item(), kitchen_item(), dining_item(), storage_item('barrel'),
                          plant_item(v['flower'])],
    'family': lambda v: [bed_item(v['bed']), bed_item(v['bed2']), bed_item(v['bed2']), kitchen_item(True),
                         dining_item(2), storage_item(), shelf_item(False), plant_item(v['flower'])],
}


def interior_box_cells(b):
    x0, z0, x1, z1 = b['box']
    return K.rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1)


def keep_entry(plan, b):
    """Keep the cell inside the door and the cells either side of it free (a 2-wide way in)."""
    ix, _, iz = b['inside']
    ux, uz = DIR[b['facing']]
    cells = {(ix, iz), (ix - ux, iz - uz)}
    for t in perp((ux, uz)):
        cells.add((ix + t[0], iz + t[1]))
    plan.keep[plan.fy] |= cells & plan.levels[plan.fy]


def furnish_dwelling(w, b, seed):
    """A dwelling in a ring house: beds, a kitchen corner, a table and chairs, storage and a flower pot round a
    rug, by one of DWELLING_TEMPLATES (seeded; the family template in the big houses)."""
    cells = interior_box_cells(b)
    x0, z0, x1, z1 = b['box']
    W, D = x1 - x0 - 1, z1 - z0 - 1
    fy = b['fy']
    plan = Plan(w, 'dwelling', fy, cells, b['inside'], ((x0, fy - 1, z0), (x1, fy + b['h'], z1)),
                wide=min(W, D) >= WIDE_MIN)
    keep_entry(plan, b)
    r = K.rnd(seed, x0, z0)
    v = dict(bed=BEDS[int(r * len(BEDS))], bed2=BEDS[int(K.rnd(seed, z0, x0) * len(BEDS))],
             flower=FLOWERS[int(K.rnd(seed, x0 + z0) * len(FLOWERS))])
    if W * D >= 30:
        tmpl = 'family'
    else:
        tmpl = ('single', 'couple', 'scholar')[int(K.rnd(seed, x1, z1) * 3)]
    plan.name = f'dwelling ({tmpl})'
    pack(plan, DWELLING_TEMPLATES[tmpl](v), seed + x0 * 7 + z0)
    rug(plan, RUGS[int(K.rnd(seed, x0, z1) * len(RUGS))])
    plan.rooms['living room'] = plan.start
    ceil = fy + b['h'] - 1
    light_up(plan, dwelling_lights(plan, ceil), ceil)
    return plan


def rug(plan, carpet, fy=None):
    """A rug on the free floor away from the walls (carpets are walked over)."""
    fy = plan.fy if fy is None else fy
    cells = plan.levels[fy]
    wd = wall_dirs(cells)
    for x, z in sorted(cells - plan.taken[fy]):
        if (x, z) not in wd and plan.w.get(x, fy, z) is None:
            plan.w.put(x, fy, z, carpet)


# ------------------------------------------------------------------ light
def candidate(pos, block, level, pref, props=None, extra=(), replace=False, what=None):
    """A light the room may take: block at pos (giving `level`), extra blocks (chains), pref (lower first);
    replace: it is set into a wall or ceiling block instead of an empty cell."""
    return dict(pos=pos, block=block, level=level, pref=pref, props=props or {}, extra=list(extra),
                replace=replace, what=what or block)


def hanging(plan, x, z, ceil, block='lantern', level=15, pref=1, drop=LANTERN_DROP, fy=None):
    """A lantern hung from the ceiling at y ceil over (x, z), on chains down to drop above the floor."""
    fy = plan.fy if fy is None else fy
    y = max(fy + 2, min(ceil - 1, fy + drop))
    extra = [((x, yy, z), PAL['chain'], {}) for yy in range(y + 1, ceil)]
    return candidate((x, y, z), block, level, pref, {'hanging': True}, extra,
                     what=f"{block.replace('_', ' ')} on chains" if extra else f"{block.replace('_', ' ')} hung from the ceiling")


def dwelling_lights(plan, ceil):
    out = []
    for x, y, z in plan.tops:                                     # a lantern standing on a barrel or table
        out.append(candidate((x, y, z), 'lantern', 15, 0, what='lantern standing on the furniture'))
    for x, y, z in plan.tables:                                   # candles on the table
        out.append(candidate((x, y, z), PAL['candle'], 12, 1, {'candles': 4}, what='candles on the table'))
    for x, z in sorted(plan.levels[plan.fy] - plan.taken[plan.fy]):
        out.append(hanging(plan, x, z, ceil, pref=2))
        out.append(candidate((x, ceil, z), 'shroomlight', 15, 3, replace=True, what='shroomlight in the ceiling'))
    return out


def source_field(local, pos, level):
    """{cell: level} lit by one source at pos (as blockrender.light spreads it)."""
    lv = {pos: level}
    q = deque([pos])
    while q:
        p = q.popleft()
        e = lv[p]
        if e <= 1:
            continue
        b = local.blocks.get(p)
        out = _solid_faces(b) if (b is not None and p != pos) else ()
        for d in FACES:
            if d in out:
                continue
            n = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
            if lv.get(n, 0) >= e - 1:
                continue
            nb = local.blocks.get(n)
            if nb is not None and (_opaque(nb) or (-d[0], -d[1], -d[2]) in _solid_faces(nb)):
                continue
            lv[n] = e - 1
            q.append(n)
    return lv


def stand_cells(plan, local=None):
    """The feet cells a player stands on inside the plan (blockrender.walk from the door), on its floors."""
    local = local if local is not None else plan.local()
    wk = Walker(local, box=plan.box, headroom=HEADROOM)
    reach = wk.reach(plan.start)
    out = set()
    for p in reach:
        x, y, z = feet_cell(*p)
        if y in plan.levels and (x, z) in plan.levels[y]:
            out.add((x, y, z))
    return out


def _local(plan):
    (x0, y0, z0), (x1, y1, z1) = plan.box
    out = World()
    for p, b in plan.w.blocks.items():
        if x0 - 15 <= p[0] <= x1 + 15 and y0 - 15 <= p[1] <= y1 + 15 and z0 - 15 <= p[2] <= z1 + 15:
            out.blocks[p] = b
    return out


def _plan_local(self):
    """The city round the plan (its box grown by 15, the reach of light), as a small World, up to date."""
    idx = getattr(self, 'index', None)
    if idx is None:
        return _local(self)
    idx.refresh(self.box)
    return idx.world(self.box, 15)


Plan.local = _plan_local


def light_up(plan, cands, ceil=None, targets=None, min_light=MIN_LIGHT):
    """Place the fewest lights from `cands` (best themed first among equals) until every standing cell has
    block light min_light or more. Returns the cells left dark (none when it worked)."""
    local = plan.local()
    targets = targets if targets is not None else stand_cells(plan, local)
    base = block_light(local, box=plan.box)
    cur = {c: base.get(c, 0) for c in targets}
    dark = {c for c, v in cur.items() if v < min_light}
    used = set()
    fields = {}
    while dark:
        best = None
        for i, c in enumerate(cands):
            if i in used:
                continue
            p = c['pos']
            have = local.blocks.get(p)
            if (have is not None) != c['replace'] or (c['replace'] and have is not None and
                                                      have.name in ('lantern', 'soul_lantern', 'shroomlight')):
                continue
            if any(local.blocks.get(q) is not None for q, _, _ in c['extra']):
                continue
            if i not in fields:
                fields[i] = source_field(local, p, c['level'])
            f = fields[i]
            gain = sum(1 for t in dark if f.get(t, 0) >= min_light)
            if gain and (best is None or (gain, -c['pref']) > (best[0], -best[2]['pref'])):
                best = (gain, i, c)
        if best is None:
            break
        _, i, c = best
        used.add(i)
        x, y, z = c['pos']
        plan.w.put(x, y, z, c['block'], **c['props'])
        local.blocks[(x, y, z)] = plan.w.get(x, y, z)
        for q, name, props in c['extra']:
            plan.w.put(*q, name, **props)
            local.blocks[q] = plan.w.get(*q)
        plan.lights.append((x, y, z, c['block']))
        plan.light_labels.append((c['what'][0].upper() + c['what'][1:], (x + 0.5, y + 0.5, z + 0.5)))
        f = fields[i]
        for t in list(dark):
            cur[t] = max(cur[t], f.get(t, 0))
            if cur[t] >= min_light:
                dark.discard(t)
        # a light set into the ceiling or a wall may have changed what other lights reach: recompute them
        if c['replace']:
            fields = {}
    return dark


# ------------------------------------------------------------------ shops
def counter_item(goods, n):
    """A shop counter: n top-half slabs along the wall with goods on them (flat item frames, pots, a cake)."""
    def place(plan, cells, d, fy):
        for i, (x, z) in enumerate(cells):
            plan.w.put(x, fy, z, WOOD_SLAB, half='top')
            g = goods[i % len(goods)]
            if g[0] == 'frame':
                plan.w.put(x, fy + 1, z, 'item_frame', wall='-y', item=g[1])
            elif g[0] == 'pot':
                plan.w.put(x, fy + 1, z, PAL['pot'], plant=g[1])
            elif g[0] == 'block':
                plan.w.put(x, fy + 1, z, g[1])
            else:
                plan.tables.append((x, fy + 1, z))
    return Item('counter', n, place, where='far', label='Counter with goods')


def station_item(block, what, extra=None):
    def place(plan, cells, d, fy):
        (x, z), = cells
        props = {'facing': name_of(d)} if block in ('loom', 'smoker', 'furnace', 'lectern') else {}
        if block in ('smoker', 'furnace'):
            props['lit'] = True
        plan.w.put(x, fy, z, block, **props)
        if extra:
            plan.w.put(x, fy + 1, z, *extra[:1], **(extra[1] if len(extra) > 1 else {}))
        elif block not in ('lectern',):
            _top(plan, x, fy + 1, z)
    return Item(what, 1, place)


def wares_item(icon, block='barrel', n=1):
    """Barrels of wares with an item frame on the wall above showing what they hold."""
    def place(plan, cells, d, fy):
        f = name_of((-d[0], -d[1]))                       # the wall behind
        for x, z in cells:
            plan.w.put(x, fy, z, block, facing='+y') if block == 'barrel' else plan.w.put(x, fy, z, block,
                                                                                          facing=name_of(d))
            plan.w.put(x, fy + 1, z, 'item_frame', wall=f, item=icon)
    return Item('wares', n, place, label='Barrel of wares, an item frame shows them')


SHOP_WARES = {   # trade: (counter goods, workstation, its label, wares icons, sign of the trade for the label)
    'baker': ([('block', 'cake'), ('frame', 'wheat'), ('frame', 'food')], 'smoker', 'oven (smoker)',
              ['wheat', 'egg']),
    'herbalist': ([('pot', 'azure_bluet'), ('pot', 'red_tulip'), ('pot', 'lily_of_the_valley'), ('pot', 'blue_orchid')],
                  'composter', 'composter', ['wheat_seeds', 'beetroot_seeds']),
    'cartographer': ([('frame', 'map'), ('frame', 'compass'), ('frame', 'paper')], 'cartography_table',
                     'cartography table', ['paper', 'compass']),
    'fletcher': ([('frame', 'arrow'), ('frame', 'bow'), ('frame', 'feather')], 'fletching_table',
                 'fletching table', ['arrow', 'feather']),
    'weaver': ([('frame', 'wool_white'), ('frame', 'wool_blue'), ('frame', 'wool_yellow')], 'loom', 'loom',
               ['wool_red', 'wool_green']),
    'jeweller': ([('frame', 'diamond'), ('frame', 'emerald'), ('frame', 'gold_ingot')], 'smithing_table',
                 'smithing table', ['iron_ingot', 'lapis']),
}


def furnish_shop(w, b, trade, seed):
    """A small shop by trade: a counter with its goods opposite the door, the trade's workstation, barrels of
    wares under item frames that show them, and a clear 2-wide aisle from the door."""
    cells = interior_box_cells(b)
    x0, z0, x1, z1 = b['box']
    W, D = x1 - x0 - 1, z1 - z0 - 1
    fy = b['fy']
    plan = Plan(w, 'shop', fy, cells, b['inside'], ((x0, fy - 1, z0), (x1, fy + b['h'], z1)),
                wide=True, name=f'{trade} shop')
    keep_entry(plan, b)
    goods, station, slabel, wares = SHOP_WARES[trade]
    n = max(2, min(4, max(W, D) - 2))
    items = [counter_item(goods, n), wares_item(wares[0]), station_item(station, slabel), wares_item(wares[1]),
             station_item(PAL['chest'], 'chest')]
    pack(plan, items, seed + x0 * 5 + z1, budget=0.5)
    plan.rooms['shop floor'] = plan.start
    ceil = fy + b['h'] - 1
    light_up(plan, dwelling_lights(plan, ceil), ceil)
    return plan


# ------------------------------------------------------------------ chapels
def furnish_chapel(w, b):
    """A chapel: the door in one short wall, an altar at the far end with candles, pews (stairs) either side of
    a 2-wide centre aisle, blue and yellow glass in its windows, candles and hidden glowstone for light."""
    x0, z0, x1, z1 = b['box']
    fy = b['fy']
    cells = interior_box_cells(b)
    ux, uz = DIR[b['facing']]                       # out through the door
    ax, az = -ux, -uz                               # toward the altar
    ix, _, iz = b['inside']
    plan = Plan(w, 'chapel', fy, cells, b['inside'], ((x0, fy - 1, z0), (x1, fy + b['h'], z1)), wide=True)
    # the nave in (along, across) coordinates
    along = sorted({(x - ix) * ax + (z - iz) * az for x, z in cells})
    t = perp((ax, az))[0]
    across = sorted({(x - ix) * t[0] + (z - iz) * t[1] for x, z in cells})
    L_, A = along[-1], across

    def cell(a, c):
        return (ix + ax * a + t[0] * c, iz + az * a + t[1] * c)
    mid = (A[0] + A[-1]) / 2
    aisle = {c for c in A if abs(c - mid) < 1} if len(A) % 2 == 0 else {c for c in A if abs(c - mid) <= 1}
    # altar at the far end, centre two cells
    for c in aisle:
        x, z = cell(L_, c)
        w.put(x, fy, z, ALTAR)
        w.put(x, fy + 1, z, PAL['candle'], candles=3)
        plan.occupy([(x, z)])
        plan.lights.append((x, fy + 1, z, PAL['candle']))
    for c in set(A) - aisle:
        x, z = cell(L_, c)
        w.put(x, fy, z, PAL['pot'], plant='oxeye_daisy') if c < mid else w.put(x, fy, z, PAL['lectern'],
                                                                                facing=name_of((-ax, -az)))
        plan.occupy([(x, z)])
    plan.use('altar', cell(L_ - 1, min(aisle)))
    # pews: from the second row to three short of the altar, both sides of the aisle
    for a in range(1, L_ - 2):
        for c in set(A) - aisle:
            x, z = cell(a, c)
            w.put(x, fy, z, WOOD_STAIRS, facing=name_of((-ax, -az)))     # the back toward the door
            plan.occupy([(x, z)])
    plan.use('pews', cell(1, min(aisle)))
    # holy glass in the windows
    for y in range(fy, fy + b['h']):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                bl = w.get(x, y, z)
                if bl is not None and bl.name == 'cyan_stained_glass':
                    w.put(x, y, z, 'yellow_stained_glass' if (x + z + y) % 3 == 0 else 'blue_stained_glass')
    plan.rooms['nave'] = plan.start
    plan.labels.append(('Altar with candles', (cell(L_, min(aisle))[0] + 0.5, fy + 1.5, cell(L_, min(aisle))[1] + 0.5)))
    ceil = fy + b['h'] - 1
    cands = []
    for a in range(0, L_ - 1):
        for c in set(A) - aisle:
            x, z = cell(a, c)
            if (x, z) in plan.taken[fy]:
                cands.append(candidate((x, fy + 1, z), PAL['candle'], 9, 0, {'candles': 3}, what='candles on the pew ends'))
    for x, z in sorted(cells):
        cands.append(candidate((x, ceil, z), 'glowstone', 15, 1, replace=True, what='glowstone hidden in the ceiling'))
    light_up(plan, cands, ceil)
    return plan


# ------------------------------------------------------------------ round rooms: keeps, turrets
def round_cells(w, tx, tz, r, fy):
    """The floor cells inside a round building of radius r (inside its shell, on its floor)."""
    shell = K.perimeter(K.disc(tx, tz, r))
    return {c for c in K.disc(tx, tz, r) - shell if w.get(c[0], fy - 1, c[1]) is not None}


def put_ceiling(w, cells, y, block=CEIL):
    for x, z in cells:
        w.put(x, y, z, block)


def furnish_keep(w, b, central):
    """The central keep: a great hall (a long table with chairs, a throne on a dais at the far end under banners,
    lanterns on chains as chandeliers) under a ceiling KEEP_HALL_H up. A peak keep: a guard room (table and
    chairs, bunks, armour stand, chest, barrels)."""
    tx, tz, r = b['round']
    fy = b['fy']
    cells = round_cells(w, tx, tz, r, fy)
    hgt = KEEP_HALL_H if central else PEAK_KEEP_H
    ceil = fy + hgt
    put_ceiling(w, cells, ceil)
    plan = Plan(w, 'keep' if central else 'guard room', fy, cells, b['inside'],
                ((tx - r, fy - 1, tz - r), (tx + r, ceil, tz + r)), wide=True,
                name='great hall' if central else 'guard room')
    keep_entry(plan, b)
    ux, uz = DIR[b['facing']]
    ax, az = -ux, -uz                                 # from the door across the hall
    t = perp((ax, az))[0]
    if central:
        # long table along the hall's axis (door to throne), chairs each side, a 2-wide walk round it
        for a in range(-2, 3):
            x, z = tx + ax * a, tz + az * a
            w.put(x, fy, z, WOOD_SLAB, half='top')
            plan.occupy([(x, z)])
            plan.tables.append((x, fy + 1, z))
            if abs(a) <= 1:
                for s in (1, -1):
                    cx_, cz_ = x + t[0] * s, z + t[1] * s
                    w.put(cx_, fy, cz_, WOOD_STAIRS, facing=name_of((t[0] * s, t[1] * s)))
                    plan.occupy([(cx_, cz_)])
        plan.use('long table', (tx + t[0] * 2 + ax * 2, tz + t[1] * 2 + az * 2))
        # the throne at the far end on a blackstone dais, banners either side on the wall
        far = max(a for a in range(r) if (tx + ax * a, tz + az * a) in cells)
        dx_, dz_ = tx + ax * far, tz + az * far
        w.put(dx_, fy, dz_, PAL['base_stairs'], facing=name_of((ax, az)))
        plan.occupy([(dx_, dz_)])
        plan.use('throne', (dx_ - ax, dz_ - az))
        for s in (1, -1):
            bx, bz = dx_ + t[0] * s * 2, dz_ + t[1] * s * 2
            while (bx + ax, bz + az) in cells:
                bx, bz = bx + ax, bz + az
            w.put(bx, fy + 2, bz, 'cyan_banner', wall=name_of((ax, az)))
            fx, fz = dx_ + t[0] * s, dz_ + t[1] * s
            if (fx, fz) in cells:
                w.put(fx, fy, fz, PAL['pot'], plant='blue_orchid')
                plan.occupy([(fx, fz)])
        plan.labels += [('Throne on a blackstone dais, banners', (dx_ + 0.5, fy + 1, dz_ + 0.5)),
                        ('Long table with chairs', (tx + 0.5, fy + 1, tz + 0.5))]
        rug_cells = [(tx + ax * a + t[0] * s, tz + az * a + t[1] * s) for a in range(-4, far) for s in (2, -2)]
        for x, z in rug_cells:
            if (x, z) in cells and (x, z) not in plan.taken[fy] and w.get(x, fy, z) is None:
                w.put(x, fy, z, 'cyan_carpet')
        plan.rooms['great hall'] = plan.start
        cands = []
        for x, z in sorted(cells):
            cands.append(hanging(plan, x, z, ceil, pref=0, drop=4))
        for x, y, z in plan.tables:
            cands.append(candidate((x, y, z), PAL['candle'], 12, 1, {'candles': 4}, what='candles on the table'))
    else:
        pack(plan, [bed_item('cyan_bed'), dining_item(), storage_item(), Item('armour stand', 1, _armor),
                    bed_item('cyan_bed')], tx * 3 + tz)
        plan.rooms['guard room'] = plan.start
        cands = [candidate(p, 'lantern', 15, 0, what='lantern standing on the furniture') for p in plan.tops]
        for x, z in sorted(cells - plan.taken[fy]):
            cands.append(hanging(plan, x, z, ceil, pref=1))
    light_up(plan, cands, ceil)
    return plan


def _armor(plan, cells, d, fy):
    (x, z), = cells
    plan.w.put(x, fy, z, 'armor_stand', facing=name_of(d))


def furnish_tower(w, b):
    """A turret, keep turret or market turret: a lit lookout (one cell inside) or, in the wider market
    turrets, a store with a barrel and a chest; a lantern on chains overhead."""
    tx, tz, r = b['round']
    fy = b['fy']
    cells = round_cells(w, tx, tz, r, fy)
    top = fy + 1
    while all(w.get(x, top, z) is None for x, z in cells) and top < fy + 30:
        top += 1
    plan = Plan(w, 'turret', fy, cells, b['inside'], ((tx - r, fy - 1, tz - r), (tx + r, top, tz + r)),
                wide=False, name='store' if len(cells) > 1 else 'lookout')
    if len(cells) > 1:
        keep_entry(plan, b)
        pack(plan, [storage_item()], tx + tz, budget=0.34)
        plan.rooms['store'] = plan.start
    else:
        plan.rooms['lookout'] = plan.start
    cands = [candidate(p, 'lantern', 15, 0, what='lantern standing on the furniture') for p in plan.tops]
    for x, z in sorted(cells - plan.taken[fy]):
        cands.append(hanging(plan, x, z, top, pref=1, drop=2))
    light_up(plan, cands, top)
    return plan


def furnish_wayshrine(w, b):
    """A tiny 3 x 3 house (one cell inside): a wayshrine, candles on a bracket on its back wall, a banner."""
    x0, z0, x1, z1 = b['box']
    fy = b['fy']
    cells = interior_box_cells(b)
    plan = Plan(w, 'wayshrine', fy, cells, b['inside'], ((x0, fy - 1, z0), (x1, fy + 4, z1)), wide=False)
    (cx_, cz_), = cells
    ux, uz = DIR[b['facing']]
    back = name_of((-ux, -uz))
    w.put(cx_, fy + 1, cz_, PAL['candle'], candles=4, wall=back)
    w.put(cx_, fy + 2, cz_, 'cyan_banner', wall=name_of(perp((ux, uz))[0]))
    plan.lights.append((cx_, fy + 1, cz_, PAL['candle']))
    plan.rooms['shrine'] = plan.start
    light_up(plan, [hanging(plan, cx_, cz_, fy + 3, pref=0, drop=2)], fy + 3)
    return plan


# ------------------------------------------------------------------ the pass over the city
def furnish_city(w, needles, extra=()):
    """Furnish and light every recorded building of every needle (after lothras.doors()). `extra` are the
    hall builders (arcanum.build_arcanum, armory.build_armory...) called as f(w, needles, index) first."""
    idx = Index(w)
    for f in extra:
        for plan, b in f(w, needles, idx):
            b['interior'] = plan.record()
            idx.refresh(plan.box)
    trades = 0
    for n in needles:
        for j, b in enumerate(n['buildings']):
            if b.get('door') is None or 'interior' in b:
                continue
            kind = b['kind']
            plan = None
            if kind == 'house':
                plan = _with(idx, lambda: furnish_dwelling(w, b, 4000 + j))
            elif kind == 'market house':
                trade = TRADES[trades % len(TRADES)]
                trades += 1
                plan = _with(idx, lambda: furnish_shop(w, b, trade, 5000 + j))
            elif kind == 'chapel':
                plan = _with(idx, lambda: furnish_chapel(w, b))
            elif kind == 'keep':
                plan = _with(idx, lambda: furnish_keep(w, b, n['name'] == 'central'))
            elif kind in ('turret', 'keep turret', 'market turret'):
                plan = _with(idx, lambda: furnish_tower(w, b))
            elif kind == 'small house':
                plan = _with(idx, lambda: furnish_wayshrine(w, b))
            if plan is not None:
                b['interior'] = plan.record()
                idx.refresh(plan.box)
    return idx


_INDEX = []


def _with(idx, f):
    Plan.index = idx
    try:
        return f()
    finally:
        Plan.index = None
