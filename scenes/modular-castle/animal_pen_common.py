"""Shared helpers for the animal pen option plans A, B and C (flat top-down plans).

Same frame and look as animal_pen_plan.py: local lx 0 = world X 2640 (grows east), lz 0 = world
Z -208 (grows south); NORTH (gate) at the BOTTOM, EAST on the LEFT. A block at (lx, lz) goes on
library x = X_MAX - lx, z = lz - Z_MIN. Source tags: USER, MAP, MC (Minecraft rule), CHOSEN, ESTIMATE.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, render, L, ortho, Style
from animal_pen_plan import (WALK_Y, USABLE, NOTCH, CURTAIN_W, CURTAIN_S,
                             CORNER_TOWER, SEAM_TOWER, CURTAIN_H, TOWER_H, ARMORY, ENCHANT, KITCHEN,
                             FOODFARM, GATE_X, CHUNK_LZ, PLAN_SCALE, TOP,
                             in_box, rng)

# ---- Relocating to ward 3 ---------------------------------------------------------------------------------
# 1. Here: PLOT_ORIGIN_X / PLOT_ORIGIN_Z / PASTE_Y (ruler, captions and paste corner follow); PLOT_CHUNK_* derive.
# 2. animal_pen_plan.py: USABLE, NOTCH, CURTAIN_W / CURTAIN_S, CORNER_TOWER / SEAM_TOWER, ARMORY / ENCHANT /
#    KITCHEN / FOODFARM (neighbour context drawn by draw_context), GATE_X, CHUNK_LZ, TOP.
# 3. Here: FENCE_N_Z, FENCE_E_X, ENTRY_Z, SERVICE, FIRST_RING, X_MAX, Z_MIN / Z_MAX if the plot box differs;
#    functions border_lanes, plot_labels (neighbour names and positions) and draw_context (context list).
# 4. animal_pen_plan_a.py: PEN_X, PENS rows, SPUR_X, PLOT_BLOCKS. Pen contents and species need no change.
# ---- SITE / RELOCATION CONSTANTS -------------------------------------------------------------------
# Changing PLOT_ORIGIN_* (and PASTE_Y) relocates the plan's world coordinates: the ruler, the captions and the
# paste corner all derive from them. The border lanes, curtain walls, towers and the armory / enchant / kitchen /
# food-farm neighbours are drawn from SEPARATE constants in animal_pen_plan.py (CURTAIN_*, *_TOWER, ARMORY,
# ENCHANT, KITCHEN, FOODFARM, USABLE, NOTCH); for another ward those must be replaced with that ward's context.
PLOT_ORIGIN_X = 2640        # world X of lx 0 = west edge of the 1x3 plot (USER / MAP)
PLOT_ORIGIN_Z = -208        # world Z of lz 0 = north (gate) edge of the plot (USER / MAP)
PASTE_Y = 92                # paste corner Y (USER)
WORLD_X0, WORLD_Z0 = PLOT_ORIGIN_X, PLOT_ORIGIN_Z
PASTE = (PLOT_ORIGIN_X, PASTE_Y, PLOT_ORIGIN_Z)
PLOT_CHUNK_X = PLOT_ORIGIN_X // 16                                  # 165 (derived)
PLOT_CHUNK_Z = f"{PLOT_ORIGIN_Z // 16 + 2}..{PLOT_ORIGIN_Z // 16}"  # '-11..-13' (derived, three chunks in a column)

BORDER = 2                  # clear border around the OUTSIDE of a plot group only, not per chunk (USER)
FENCE_N_Z = 2               # north fence row = first row of the usable box, border lz 0..1 stays clear (USER rule)
FENCE_E_X = 13              # east fence column = last column of the usable box, border lx 14..15 stays clear (USER rule)
ENTRY_Z = (3, 4)            # 2-wide entry lane inside the gate, lz 3..4 (CHOSEN, as the old entry lane)
AIRLOCK_X = 6               # second 2-wide gate column; vestibule lx 7..9 x lz 3..4 between it and the main gate (CHOSEN)
SERVICE = (10, 12, 3, 4)    # small keeper service spot beside the entry lane, 3 x 2 (CHOSEN)
SERVICE_ITEMS = {(12, 3): 'water_cauldron', (12, 4): 'water_cauldron', (11, 3): 'barrel', (11, 4): 'chest',
                 (10, 3): 'composter', (10, 4): 'hay_block'}
FIRST_RING = 5              # first pen fence row, right under the entry lane (CHOSEN)
X_MAX = 21                  # right-most drawn lx (east neighbours) (CHOSEN, as the current plan)
Z_MIN, Z_MAX = -6, 51       # drawn lz range (CHOSEN, as the current plan)
CRAMMING = ('Cramming rule (maxEntityCramming 24): mobs sharing one block-sized volume take damage; every pen is far '
            'below it because each gets at least ~3 blocks (small mobs) or ~5+ blocks (large mobs) of floor.')

# Start species: sheep, cows, chickens only. To add a species later (ward 3 expansion): one SPECIES entry, a feed
# line in pen_text, and a pen() call; the Layout code needs no other change.
# species: name, breeding item, size class, min floor blocks per animal (CHOSEN, from the cramming rule), stand-in block
SPECIES = {
    'cow': dict(name='Cows', item='wheat', min=5, block='cow'),
    'sheep': dict(name='Sheep', item='wheat', min=3, block='sheep'),
    'chicken': dict(name='Chickens', item='seeds', min=3, block='chicken'),
}


def lib(lx, lz):
    return X_MAX - lx, lz - Z_MIN


def pt(lx, y, lz):
    return (X_MAX - lx + 0.5, y, lz - Z_MIN + 0.5)


class Layout:
    """Cells and fences of one top-down panel, drawn with lx shifted by ox."""

    def __init__(self, ox=0):
        self.ox = ox
        self.cells = {}
        self.fence, self.gates, self.tall, self.lanterns = set(), {}, set(), []
        self.pens = []
        self.skip = lambda x, z: False      # cells where no fence/floor may go (walls and towers)

    def put(self, x, z, y, name, **k):
        self.cells[(x, z)] = self.cells.get((x, z), {})
        self.cells[(x, z)][y] = (name, k)

    def floor(self, x, z, name):
        self.put(x, z, 0, name)

    def pt(self, lx, y, lz):
        return pt(lx + self.ox, y, lz)

    def lane(self, box, name='dirt_path'):
        for x in rng(box[0], box[1]):
            for z in rng(box[2], box[3]):
                if not self.skip(x, z):
                    self.floor(x, z, name)

    def fence_line(self, x0, z0, x1, z1, tall=False):
        for x in rng(x0, x1):
            for z in rng(z0, z1):
                if not self.skip(x, z):
                    self.fence.add((x, z))
                    if tall:
                        self.tall.add((x, z))

    def gate(self, x, z, axis, tall=False):
        self.fence.add((x, z))
        self.gates[(x, z)] = axis
        if tall:
            self.tall.add((x, z))

    def pen(self, key, box, n=None, gate=None, tall=False, floor='grass_block', kind='open', num=None,
            blocked=(), trough=True, shade=True, tag='', per=None, vest=False):
        """Add a pen with interior `box` = (x0, x1, z0, z1); fence ring around it. gate = (side, offset)."""
        x0, x1, z0, z1 = box
        sp = SPECIES[key]
        w, h = x1 - x0 + 1, z1 - z0 + 1
        self.fence_line(x0 - 1, z0 - 1, x1 + 1, z0 - 1, tall)
        self.fence_line(x0 - 1, z1 + 1, x1 + 1, z1 + 1, tall)
        self.fence_line(x0 - 1, z0 - 1, x0 - 1, z1 + 1, tall)
        self.fence_line(x1 + 1, z0 - 1, x1 + 1, z1 + 1, tall)
        if gate:
            side, off = gate
            gx, gz = {'w': (x0 - 1, z0 + off), 'e': (x1 + 1, z0 + off),
                      'n': (x0 + off, z0 - 1), 's': (x0 + off, z1 + 1)}[side]
            self.gate(gx, gz, 'z' if side in 'we' else 'x', tall)
        vest_cells = vest_walls = ()
        if vest:    # double-gate airlock in the pen's own north-west corner, outer gate (x0-1, z0) from the spur
            vest_cells = [(x0, z0), (x0 + 1, z0)]
            vest_walls = [(x0 + 2, z0), (x0, z0 + 1), (x0 + 2, z0 + 1)]
            for c in vest_walls:
                self.fence.add(c)
            for c in vest_cells:
                self.floor(c[0], c[1], 'dirt_path')
            for c in vest_walls:
                self.floor(c[0], c[1], floor)
            self.gate(x0 + 1, z0 + 1, 'x', tall)        # inner gate in the south wall, offset from the outer gate
            self.vest = getattr(self, 'vest', []) + [dict(cells=vest_cells, outer=(x0 - 1, z0), inner=(x0 + 1, z0 + 1))]
            blocked = tuple(blocked) + tuple(vest_cells) + tuple(vest_walls) + ((x0 + 1, z0 + 1),)
        used = {}
        cells = [(x, z) for x in rng(x0, x1) for z in rng(z0, z1) if (x, z) not in blocked and not self.skip(x, z)]
        for x, z in cells:
            self.floor(x, z, floor)

        def mark(x, z, name, what, y=1, fl=None):
            assert (x, z) in cells and (x, z) not in used, (key, x, z, what)
            if fl:
                self.floor(x, z, fl)
            self.put(x, z, y, name)
            used[(x, z)] = what
        s = 3 if (w >= 8 and h >= 6) else 2
        shade_cells = []
        if shade and w >= 4 and h >= 4:
            for x in range(x0, x0 + s):
                for z in range(z1 - s + 1, z1 + 1):
                    mark(x, z, 'oak_leaves', 'shade')
                    shade_cells.append((x, z))
        if trough and w >= 4:
            for x in (x1 - 1, x1):
                mark(x, z0, 'water_cauldron', 'trough')
        elif trough and w == 3:     # narrow stall: a single cauldron in the north-east corner
            mark(x1, z0, 'water_cauldron', 'trough')
        fx = x0 + (s + 1 if shade else 1)
        if key in ('cow', 'sheep'):
            for x in (fx, fx + 1):
                mark(x, z1, 'hay_block', 'feed')
        elif key == 'chicken':
            self.coop(x0, x1, z0, z1, cells, used, mark)
        fl_cells = [c for c in cells if used.get(c) in (None, 'shade', 'under', 'dust')]
        if n is None:           # as many animals as the per-animal floor minimum allows
            n = int(len(fl_cells) // (per or sp['min']))
        gate_in = None
        free = sorted((c for c in cells if c not in used and c != gate_in), key=lambda c: (c[1], c[0]))
        step = len(free) / n
        picks = [free[int(step * k + step / 2)] for k in range(n)]
        for x, z in picks:
            self.put(x, z, 1, sp['block'])
        grass_like = floor == 'grass_block'
        free_floor = len(fl_cells)
        p = dict(key=key, n=n, box=box, w=w, h=h, area=len(cells), grass=free_floor, covered=(kind == 'barn'),
                 grass_like=grass_like, tag=tag, num=num or len(self.pens) + 1, shade=s if shade_cells else 0,
                 tall=tall, per=per or sp['min'], picks=picks, used=used, ox=self.ox, kind=kind)
        assert free_floor / n >= p['per'], (key, free_floor, n, p['per'])
        assert len({c for c in picks}) == n
        self.pens.append(p)
        for yx in ((x1 + 1, z0 - 1), (x1 + 1, z1 + 1)):
            if yx in self.fence:
                self.lanterns.append(yx)
        return p


    def coop(self, x0, x1, z0, z1, cells, used, mark):
        """Compact chicken pen furniture (needs interior >= 9 x 5): a raised spruce hen house on stilts in the
        south-west corner, a slab step on its east side, a nest-box row on its north face (hopper, egg chest,
        hopper: both hoppers feed the chest), a perch, a seed feeder, water and a dust bath."""
        cx = range(x0 + 1, x0 + 4)
        cz = range(z1 - 2, z1 + 1)
        for x in cx:
            for z in cz:
                corner = x in (x0 + 1, x0 + 3) and z in (z1 - 2, z1)
                if corner:
                    mark(x, z, 'spruce_fence', 'stilt')
                    self.put(x, z, 2, 'spruce_fence')
                else:
                    used[(x, z)] = 'under'
                self.put(x, z, 3, 'spruce_planks')      # house body (floor + walls in one drawn block)
                self.put(x, z, 4, 'spruce_slab')        # roof
        for z in (z1 - 1, z1):
            mark(x0 + 4, z, 'spruce_slab', 'ramp')       # slab step up to the pop hole
            used[(x0 + 4, z)] = 'dust'                   # still walkable floor for the hens
        mark(x0 + 1, z1 - 3, 'hopper', 'nest')
        mark(x0 + 2, z1 - 3, 'chest', 'egg chest')
        mark(x0 + 3, z1 - 3, 'hopper', 'nest')
        for z in cz:
            mark(x1 - 2, z, 'spruce_fence', 'perch')     # roost rail posts
        mark(x1 - 1, z1, 'composter', 'feed')
        mark(x1, z1, 'barrel', 'feed')
        if z1 - z0 >= 6:            # roomy run (>= 7 rows): second perch rail and a bigger dust bath
            for x in (x0 + 5, x0 + 6):
                mark(x, z1 - 4, 'spruce_fence', 'perch')
        dust_rows = (z1 - 4, z1 - 3, z1 - 2, z1 - 1) if z1 - z0 >= 6 else (z1 - 2, z1 - 1)
        for x in (x1 - 1, x1):
            for z in dust_rows:
                used[(x, z)] = 'dust'
                self.floor(x, z, ['gravel', 'coarse_dirt'][(x + z) % 2])

    def pen_text(self, p, extra=''):
        sp = SPECIES[p['key']]
        sh = f"oak {p['shade']}x{p['shade']}" if p['shade'] else 'barn roof'
        ntr = sum(1 for v in p['used'].values() if v == 'trough')
        water = f"{ntr} water cauldron{'s' if ntr != 1 else ''}"
        if p['key'] == 'chicken':
            sh = 'coop roof + stilts'
        fl = 'grass' if p['grass_like'] else 'floor'
        feed = {'cow': 'hay', 'sheep': 'hay', 'chicken': 'composter + barrel (seeds)'}[p['key']]
        return (f"{p['num']}. {sp['name']} x{p['n']}  |  {p['w']}x{p['h']} = {p['area']}  |  {fl} {p['grass']} "
                f"({p['grass'] / p['n']:.1f} each)  |  water: {water}  |  feed: {feed}  |  shade: {sh}"
                + (f"  |  {extra}" if extra else ''))

    def label_pen(self, p, extra='', side='left', dz=0.0):
        x0, x1, z0, z1 = p['box']
        return L(self.pen_text(p, extra), self.pt((x0 + x1) / 2, 1, (z0 + z1) / 2 + dz), side=side)


def draw_context(w, lay, x_min, x_max, curtain_open=None, towers=True, dirt=True):
    """Base street/lanes, neighbours, curtain walls and towers, shifted by lay.ox."""
    ox = lay.ox

    def put(lx, y, lz, name, **k):
        lx += ox
        if lz >= Z_MIN:
            x, z = lib(lx, lz)
            w.put(x, y, z, name, **k)
    for lx in rng(x_min, x_max):
        for lz in rng(Z_MIN, 49):
            put(lx, 0, lz, 'dirt_path')
    for box, name in ((ARMORY, 'deepslate_bricks'), (ENCHANT, 'polished_andesite'),
                      (KITCHEN, 'bricks'), (FOODFARM, 'farmland')):
        for lx in rng(box[0], box[1]):
            for lz in rng(box[2], box[3]):
                put(lx, 0, lz, name)
    items = [(CURTAIN_W, CURTAIN_H, 'stone'), (CURTAIN_S, CURTAIN_H, 'stone'),
             (CORNER_TOWER, TOWER_H, 'stone_bricks'), (SEAM_TOWER, TOWER_H, 'stone_bricks')]
    for box, h, name in items:
        for lx in rng(max(box[0], x_min), min(box[1], x_max)):
            for lz in rng(box[2], box[3]):
                if curtain_open and name == 'stone' and box == CURTAIN_W and in_box(lx, lz, curtain_open):
                    put(lx, 0, lz, 'dirt_path')
                    continue
                for y in range(h):
                    put(lx, y, lz, name)


def place_layout(w, lay):
    ox = lay.ox

    def put(lx, y, lz, name, **k):
        x, z = lib(lx + ox, lz)
        w.put(x, y, z, name, **k)
    for (x, z), layers in lay.cells.items():
        for y, (name, k) in sorted(layers.items()):
            put(x, y, z, name, **k)
    for x, z in lay.fence:
        t = (x, z) in lay.tall
        if (x, z) in lay.gates:
            put(x, 1, z, 'oak_fence_gate', axis=lay.gates[(x, z)])
            if t:
                put(x, 2, z, 'oak_fence_gate', axis=lay.gates[(x, z)])
        elif t:
            put(x, 1, z, 'cobblestone_wall')
            put(x, 2, z, 'oak_fence')
        else:
            put(x, 1, z, 'oak_fence')
    for x, z in lay.lanterns:
        put(x, 3 if (x, z) in lay.tall else 2, z, 'lantern')


def rect_guide(x0, x1, z0, z1, ox=0, y=5.1):
    """Dashed rectangle around the inclusive lx/lz block range."""
    xa, xb = X_MAX + 1 - (x0 + ox), X_MAX + 1 - (x1 + 1 + ox)
    za, zb = z0 - Z_MIN, z1 + 1 - Z_MIN
    return [((xa, y, za), (xb, y, za)), ((xa, y, zb), (xb, y, zb)),
            ((xa, y, za), (xa, y, zb)), ((xb, y, za), (xb, y, zb))]


def chunk_guides(lxs, ox=0):
    g = [((X_MAX + 1 - (cx + ox), 5.1, 0), (X_MAX + 1 - (cx + ox), 5.1, Z_MAX - Z_MIN + 1)) for cx in lxs]
    return g


def plot_basics(lay):
    """Entry fence, gate, east fence, clear border lanes and service spot of the 1x3 plot (lane = dirt_path)."""
    lay.fence_line(USABLE[0], FENCE_N_Z, FENCE_E_X, FENCE_N_Z)
    for x in GATE_X:
        lay.gate(x, FENCE_N_Z, 'x')
    for z in ENTRY_Z:       # second 2-wide gate at the west end of the entry vestibule (main-gate airlock)
        lay.gate(AIRLOCK_X, z, 'z')
    lay.fence_line(FENCE_E_X, FENCE_N_Z, FENCE_E_X, USABLE[3])
    border_lanes(lay)
    lay.lane(SERVICE, 'gravel')
    for (x, z), b in SERVICE_ITEMS.items():
        lay.put(x, z, 1, b)


def border_lanes(lay, x_west=2):
    """Gravel lanes on the 2-block border (north and east of the plot; west and south are the curtain wall)."""
    lay.lane((x_west, 15, 0, 1), 'gravel')
    lay.lane((14, 15, 2, USABLE[3]), 'gravel')


def plot_labels(lay, side_far='left'):
    return [
        L('Main gate, 2-wide oak fence gate in the north fence (lz 2)', lay.pt(7.5, 2, FENCE_N_Z), side='right'),
        L('2-block border (lz 0..1), kept clear: nothing built on it', lay.pt(11, 0.2, 0.5), side='right'),
        L('2-block border (lx 14..15), kept clear', lay.pt(14.5, 0.2, 24), side='left'),
        L('Service spot 3x2: trough, barrel, chest, composter, hay', lay.pt(11, 1, 3.5), side='left'),
        L('Corner tower; its 2x2 notch stays empty', lay.pt(2.5, 1, 44.5), side='right'),
        L('Armory plot (0,0) across the street', lay.pt(8, 1, -4), side='right'),
        L('Enchant plot (1,1) to the east', lay.pt(20, 1, 8), side='left'),
        L('Kitchen plot (1,2) to the east', lay.pt(20, 1, 24), side='left'),
        L('Food farm plot (1,3) to the east', lay.pt(20, 1, 40), side='left'),
    ]


def notch_guides(ox=0):
    return rect_guide(NOTCH[0], NOTCH[1], NOTCH[2], NOTCH[3], ox)


def do_render(w, labels, name, title, note, guides, scale=PLAN_SCALE, x_min=-4, ruler_every=2):
    os.makedirs('out', exist_ok=True)
    render(w, ortho('top'), f'out/{name}_top.png', title=title, note=note, labels=labels, ruler=True, grid=False,
           ruler_hmap=lambda v: WORLD_X0 + X_MAX - v, ruler_htitle='world X',
           ruler_vmap=lambda v: WORLD_Z0 + Z_MIN + v, ruler_vtitle='world Z',
           ruler_every=ruler_every, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=guides, style=Style(glow=0.25), scale=scale)


def summary(pens, label):
    tot = sum(p['n'] for p in pens)
    area = sum(p['area'] for p in pens)
    print(f"{label}: animals {tot}, pen floor {area}")
    for p in pens:
        print(f"  {p['num']:>2} {p['key']:8s} n={p['n']:3d} {p['w']}x{p['h']}={p['area']:3d} free {p['grass']:3d} "
              f"({p['grass'] / p['n']:.1f}/animal, min {p['per']})")
    return tot
