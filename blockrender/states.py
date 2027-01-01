"""Library blocks -> Minecraft Java block states (for the 3D exporters).

The World must already be in Minecraft's frame (see export.Placement):
+x = east, +y = up, +z = south. Direction properties of library blocks are
translated with their documented meaning in shapes.py / world.py:

    library                         Minecraft
    stairs facing (tall back side)  stairs facing (same: the tall back side)
    stairs corners (auto/corner=)   shape straight / inner_* / outer_*
    slab half                       type bottom / top (/ double)
    door facing (side of the cell   door facing = the OPPOSITE side (a door
      the panel is flush with)        with facing=south sits on the north edge)
    door hinge (geometric side the  hinge left / right, from the side the
      open door swings onto)          hinge is on, seen looking along facing
    trapdoor facing (open: side it  trapdoor facing = opposite side
      stands against)
    wall=<side> (torch, banner,     wall_torch / *_wall_banner / ladder /
      ladder, lever, button)          lever / button facing = away from the wall
    rail axis x / z                 rail shape east_west / north_south
    hanging sign facing (the side   ceiling hanging sign rotation 0 / 4 / 8 / 12
      the board's face looks to)      (south / west / north / east), not attached
    chest / furnace / beehive       facing = the front side (same)
    leaves                          persistent = true (never decay once pasted)
    bed facing (foot -> head)       bed facing (same), part foot / head
    walls, panes, iron bars,        connections computed from neighbours with
      fences                          Minecraft's rules (Litematica pastes the
                                      stored state as is)

Directions are '+x' '-x' '+z' '-z' in the library and east / west / south /
north in Minecraft. Nothing here is drawn from game assets.
"""
from __future__ import annotations

from .palette import PALETTE, STAIRS_FOR
from .world import DIRS

MC_DIR = {'+x': 'east', '-x': 'west', '+z': 'south', '-z': 'north', '+y': 'up', '-y': 'down'}
LIB_DIR = {v: k for k, v in MC_DIR.items()}
OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z', '+y': '-y', '-y': '+y'}
# Minecraft's Direction.getClockWise() about Y seen from above: N -> E -> S -> W
CW = {'-z': '+x', '+x': '+z', '+z': '-x', '-x': '-z'}
CCW = {v: k for k, v in CW.items()}
HORIZ = ('-z', '+x', '+z', '-x')            # north, east, south, west

# library names that are not Minecraft blocks: mobs / entities (placed by hand)
ENTITIES = {'cow', 'sheep', 'pig', 'chicken', 'horse', 'black_sheep', 'bee', 'armor_stand',
            'item_frame', 'copper_golem', 'villager', 'minecart', 'chest_minecart'} | {
    f'{_c}_sheep' for _c in ('light_gray', 'gray', 'brown', 'red', 'orange', 'yellow', 'lime',
                             'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink')}
# minecarts: entities standing on a rail, which they draw and export under them (rail=False: none)
CARTS = {'minecart', 'chest_minecart'}
# library decor that has no vanilla block
NOT_VANILLA = {'log_pile', 'chopping_block', 'potion_bottles', 'sulfur_brick_stairs',
               'lime_concrete_stairs', 'purple_concrete_stairs', 'red_terracotta_stairs'}
# library name -> Minecraft id where they differ
ALIASES = {'bed': 'red_bed',
           # poplar (Java 26.3, Bedrock 26.50): the game names the leaves <colour>_poplar_leaves
           **{f'poplar_leaves_{_c}': f'{_c}_poplar_leaves' for _c in ('red', 'orange', 'yellow')}}

AXIS_SUFFIX = ('_log', '_wood', '_hyphae')
AXIS_NAMES = {'deepslate', 'basalt', 'polished_basalt', 'hay_block', 'bone_block', 'purpur_pillar',
              'quartz_pillar', 'crimson_stem', 'warped_stem', 'stripped_crimson_stem',
              'stripped_warped_stem', 'muddy_mangrove_roots'}
CROP_AGE = {'wheat': 7, 'carrots': 7, 'potatoes': 7, 'beetroots': 3, 'pumpkin_stem': 7,
            'melon_stem': 7, 'nether_wart': 3, 'sweet_berry_bush': 3}
TALL_PLANTS = {'pitcher_plant', 'sunflower', 'lilac', 'rose_bush', 'peony', 'tall_grass', 'large_fern'}
# full-cube blocks Minecraft's walls / panes / fences do NOT attach to
NO_ATTACH = ('_leaves', 'pumpkin', 'melon', 'shulker_box', 'barrier')


# shape by name, for blocks the palette does not (yet) have
_NAME_SHAPES = [
    (('_stairs',), 'stairs'), (('_slab',), 'slab'), (('_trapdoor',), 'trapdoor'),
    (('_door',), 'door'), (('_fence_gate',), 'fence_gate'), (('_fence',), 'fence'),
    (('_pane', 'iron_bars'), 'pane'), (('_wall',), 'wall'), (('torch',), 'torch'),
    (('lantern',), 'lantern'), (('_banner',), 'banner'), (('ladder',), 'ladder'),
    (('_carpet',), 'carpet'), (('_bed',), 'bed'), (('candle',), 'candle'),
    (('campfire',), 'campfire'), (('_button',), 'button'), (('chest',), 'chest'),
    (('_hanging_sign',), 'hanging_sign'), (('_wall_sign',), 'wall_sign'),
]


def shape_of(b):
    """Library shape of a block: the `shape` property, the palette's shape, or
    (for names the palette lacks) a guess from the name."""
    if b.get('shape'):
        return b.get('shape')
    m = PALETTE.get(b.name)
    if m:
        return m.shape
    for ends, shape in _NAME_SHAPES:
        if b.name.endswith(ends):
            return shape
    return 'full'


def stair_shape(world, pos, b):
    """('straight', None) / ('outer', side) / ('inner', side): Minecraft's
    StairBlock.getStairsShape, side = the direction the corner turns toward.
    An explicit corner=('outer'|'inner', side) property wins (as in shapes.py)."""
    if b.get('corner'):
        return tuple(b.get('corner'))
    facing = b.get('facing', '+z')
    half = b.get('half', 'bottom')

    def stair(d):
        dx, _, dz = DIRS[d]
        n = world.get(pos[0] + dx, pos[1], pos[2] + dz)
        return n if n is not None and shape_of(n) == 'stairs' else None

    def can_take(d):
        n = stair(d)
        return n is None or n.get('facing', '+z') != facing or n.get('half', 'bottom') != half

    perp = (CW[facing], CCW[facing])
    behind = stair(facing)
    if behind is not None and behind.get('half', 'bottom') == half:
        bf = behind.get('facing', '+z')
        if bf in perp and can_take(OPP[bf]):
            return ('outer', bf)
    front = stair(OPP[facing])
    if front is not None and front.get('half', 'bottom') == half:
        ff = front.get('facing', '+z')
        if ff in perp and can_take(ff):
            return ('inner', ff)
    return ('straight', None)


def drip_thickness(world, pos, b):
    """Minecraft's pointed dripstone segment rule (tip / frustum / middle / base)."""
    if b.get('thickness'):
        return b.get('thickness')
    d = b.get('direction', 'down')
    tip_dy = -1 if d == 'down' else 1

    def same(y):
        n = world.get(pos[0], y, pos[2])
        return n is not None and n.name == b.name and n.get('direction', 'down') == d
    to_tip = 0
    while same(pos[1] + tip_dy * (to_tip + 1)):
        to_tip += 1
    to_root = 0
    while same(pos[1] - tip_dy * (to_root + 1)):
        to_root += 1
    if to_tip == 0:
        return 'tip'
    if to_tip == 1:
        return 'frustum'
    if to_root == 0 and to_tip + 1 >= 3:
        return 'base'
    return 'middle'


def _guess_variant(name, shape):
    """Block id when a block is given a shape override (e.g. shape='stairs'
    on 'polished_deepslate' -> polished_deepslate_stairs)."""
    if shape == 'stairs':
        if name in STAIRS_FOR:
            return STAIRS_FOR[name]
        base = name[:-1] if name.endswith('bricks') or name.endswith('tiles') else name
        return base + '_stairs'
    if shape == 'slab':
        base = name[:-1] if name.endswith('bricks') or name.endswith('tiles') else name
        return base + '_slab'
    return name


class Mapper:
    """Computes Minecraft block states for every block of a World.

    `state(pos)` -> (id, {prop: str}) or None (left out). Unmapped library
    names are collected in `self.unmapped` (name -> count) and get
    `fallback` (a Minecraft id, or None to leave them out).
    """

    def __init__(self, world, fallback=None):
        self.w = world
        self.fallback = fallback
        self.unmapped = {}
        self.notes = {}
        self._walls = {}

    # ---------------------------------------------------------- helpers
    def _n(self, pos, d):
        dx, dy, dz = DIRS[d]
        return self.w.get(pos[0] + dx, pos[1] + dy, pos[2] + dz)

    def _note(self, msg):
        self.notes[msg] = self.notes.get(msg, 0) + 1

    def _miss(self, name, why):
        key = f'{name} ({why})'
        self.unmapped[key] = self.unmapped.get(key, 0) + 1
        return (self.fallback, {}) if self.fallback else None

    def full_face(self, pos, d):
        """True if the neighbour at d presents a full, sturdy face back toward pos
        (what walls, panes and fences attach to)."""
        n = self._n(pos, d)
        if n is None or n.name in ENTITIES:
            return False
        s = shape_of(n)
        if s in ('full',):
            return not any(t in n.name for t in NO_ATTACH)
        if s == 'slab':
            return n.get('type') == 'double'
        if s == 'stairs':
            # the stair's back is full: it faces us when its facing points at us
            if n.get('facing', '+z') != OPP[d]:
                return False
            q = (pos[0] + DIRS[d][0], pos[1], pos[2] + DIRS[d][2])
            return stair_shape(self.w, q, n)[0] != 'outer'
        return False

    def _kind(self, pos, d):
        n = self._n(pos, d)
        return (n, shape_of(n)) if n is not None else (None, None)

    def _gate_in_line(self, n, d):
        """A fence gate at side d connects if its run is across d (its facing axis
        is perpendicular to d)."""
        f = n.get('facing')
        ax = n.get('axis', 'z' if f in ('+x', '-x') else 'x')
        return (ax == 'x') == (d in ('+x', '-x'))

    def wall_side(self, pos, d):
        n, s = self._kind(pos, d)
        if n is None:
            return False
        if s in ('wall', 'pane'):
            return True
        if s == 'fence_gate':
            return self._gate_in_line(n, d)
        return self.full_face(pos, d)

    def pane_side(self, pos, d):
        n, s = self._kind(pos, d)
        if n is None:
            return False
        if s in ('pane', 'wall'):
            return True
        return self.full_face(pos, d)

    def fence_side(self, pos, d, name):
        n, s = self._kind(pos, d)
        if n is None:
            return False
        if s == 'fence':
            nether = 'nether' in name
            return nether == ('nether' in n.name)
        if s == 'fence_gate':
            return self._gate_in_line(n, d)
        return self.full_face(pos, d)

    # ---------------------------------------------------------- per shape
    def stairs_shape(self, pos, b):
        kind, side = stair_shape(self.w, pos, b)
        if kind == 'straight':
            return 'straight'
        lr = 'left' if side == CCW[b.get('facing', '+z')] else 'right'
        return f'{kind}_{lr}'

    def wall_state(self, pos, b):
        if pos not in self._walls:
            self._walls[pos] = self._wall_state(pos, b)
        return self._walls[pos]

    def _wall_state(self, pos, b):
        above = self._n(pos, '+y')
        con = {d: self.wall_side(pos, d) for d in HORIZ}
        above_full = above is not None and shape_of(above) == 'full' and \
            not any(t in above.name for t in NO_ATTACH)
        side = {}
        for d in HORIZ:
            if not con[d]:
                side[d] = 'none'
                continue
            tall = above_full
            if above is not None and shape_of(above) == 'wall':
                tall = tall or self.wall_side((pos[0], pos[1] + 1, pos[2]), d)
            side[d] = 'tall' if tall else 'low'
        # Minecraft's WallBlock.shouldRaisePost
        none = {d: side[d] == 'none' for d in HORIZ}
        n_, e_, s_, w_ = (none[d] for d in HORIZ)
        apos = (pos[0], pos[1] + 1, pos[2])
        if above is not None and shape_of(above) == 'wall' and \
                self.wall_state(apos, above)['up'] == 'true':
            up = True
        elif (n_ and s_ and w_ and e_) or (s_ != n_) or (w_ != e_):
            up = True
        elif (side['-z'] == 'tall' and side['+z'] == 'tall') or \
                (side['+x'] == 'tall' and side['-x'] == 'tall'):
            up = False
        else:
            # post-override blocks on top (torches, lanterns, banners, ...)
            up = above is not None and shape_of(above) in ('torch', 'lantern', 'candle',
                                                             'banner', 'full')
        p = {MC_DIR[d]: side[d] for d in HORIZ}
        p['up'] = 'true' if up else 'false'
        return p

    # ---------------------------------------------------------- main
    def state(self, pos):
        b = self.w.get(*pos)
        if b is None:
            return None
        name = b.name
        if name in CARTS and b.get('rail', True):
            self._miss(name, 'an entity, place it by hand on the rail exported under it')
            return 'minecraft:rail', {'shape': 'east_west' if b.get('axis', 'z') == 'x' else 'north_south',
                                      'waterlogged': 'false'}
        if name in ENTITIES:
            return self._miss(name, 'an entity, place it by hand')
        if name in NOT_VANILLA:
            return self._miss(name, 'no vanilla block')
        s = shape_of(b)
        mid = ALIASES.get(name, name)
        if b.get('shape') and name in PALETTE and s != PALETTE[name].shape:
            mid = _guess_variant(mid, s)
        p = {}
        facing = b.get('facing')
        wall = b.get('wall')

        if s in ('full', 'lava'):
            if name in ('water', 'lava'):
                p['level'] = '0'
            elif name == 'farmland':
                p['moisture'] = '7'
            elif name.endswith(AXIS_SUFFIX) or name in AXIS_NAMES:
                p['axis'] = b.get('axis', 'y')
            elif '_leaves' in mid:
                # placed by hand, so they never decay (a player-placed leaf is
                # persistent; a pasted one without this would rot away from logs)
                p['persistent'] = 'true'
        elif s == 'slab':
            t = b.get('type') or b.get('half', 'bottom')
            p['type'] = t if t in ('top', 'bottom', 'double') else 'bottom'
        elif s == 'stairs':
            p['facing'] = MC_DIR[facing or '+z']
            p['half'] = b.get('half', 'bottom')
            p['shape'] = self.stairs_shape(pos, b)
        elif s == 'door':
            f = facing or '-z'
            mf = OPP[f]
            # hinge side in world terms: library doors swing onto this side
            hinge_right_lib = b.get('hinge', 'left') == 'right'
            swing = {('-z', False): '-x', ('-z', True): '+x', ('+z', False): '+x',
                     ('+z', True): '-x', ('-x', False): '+z', ('-x', True): '-z',
                     ('+x', False): '-z', ('+x', True): '+z'}[(f, hinge_right_lib)]
            p['facing'] = MC_DIR[mf]
            p['half'] = b.get('half', 'lower')
            p['hinge'] = 'right' if swing == CW[mf] else 'left'
            p['open'] = 'true' if b.get('open') else 'false'
        elif s == 'trapdoor':
            p['facing'] = MC_DIR[OPP[facing or '-z']]
            p['half'] = b.get('half', 'bottom')
            p['open'] = 'true' if b.get('open') else 'false'
            p['powered'] = 'true' if b.get('powered') else 'false'
            p['waterlogged'] = 'true' if b.get('waterlogged') else 'false'
        elif s == 'torch':
            if wall:
                mid = {'torch': 'wall_torch', 'soul_torch': 'soul_wall_torch',
                       'redstone_torch': 'redstone_wall_torch'}.get(mid, mid)
                p['facing'] = MC_DIR[OPP[wall]]
        elif s == 'candle':
            p['candles'] = str(b.get('count', 1))
            p['lit'] = 'true' if b.get('lit', True) else 'false'
            if wall:
                self._note('wall-mounted candle: no wall candle in Minecraft, placed as a '
                           'standing candle (its bracket is not exported)')
        elif s == 'lantern':
            p['hanging'] = 'true' if b.get('hanging') else 'false'
        elif s == 'campfire':
            p['lit'] = 'true'                   # a campfire always burns (lit=False is ignored)
            p['facing'] = MC_DIR[facing or '-z']
            # Minecraft sets signal_fire over a hay bale (taller smoke column)
            below = self._n(pos, '-y')
            p['signal_fire'] = 'true' if below is not None and below.name == 'hay_block' \
                else 'false'
        elif s == 'wall':
            p.update(self.wall_state(pos, b))
        elif s == 'pane':
            con = {d: self.pane_side(pos, d) for d in HORIZ}
            if not any(con.values()) and b.get('axis'):
                # library fallback for a lone pane; Minecraft shows a post
                # until a neighbour update, Litematica places this as is
                ax = b.get('axis')
                con = {d: (d in ('+x', '-x')) == (ax == 'x') for d in HORIZ}
            for d in HORIZ:
                p[MC_DIR[d]] = 'true' if con[d] else 'false'
        elif s == 'fence':
            for d in HORIZ:
                p[MC_DIR[d]] = 'true' if self.fence_side(pos, d, name) else 'false'
        elif s == 'fence_gate':
            ax = b.get('axis', 'z' if facing in ('+x', '-x') else 'x')
            f = facing or ('-z' if ax == 'x' else '+x')
            p['facing'] = MC_DIR[f]
            p['open'] = 'true' if b.get('open') else 'false'
            p['in_wall'] = 'false'
        elif s == 'bed':
            p['facing'] = MC_DIR[facing or '+z']
            p['part'] = b.get('part', 'foot')
        elif s in ('chest',):
            p['facing'] = MC_DIR[facing or '-z']
            if name != 'ender_chest':
                p['type'] = 'single'
        elif s in ('front', 'oriented'):
            p['facing'] = MC_DIR[facing or '-z']
            if name in ('furnace', 'smoker', 'blast_furnace'):
                p['lit'] = 'true' if b.get('lit') else 'false'
        elif s == 'banner':
            if wall:
                mid = mid.replace('_banner', '_wall_banner')
                p['facing'] = MC_DIR[OPP[wall]]
            else:
                p['rotation'] = '0'
        elif s == 'ladder' and name == 'vine':
            # a vine grows on the faces it touches: true on the side of its wall
            for d in HORIZ:
                p[MC_DIR[d]] = 'true' if d == (wall or '+z') else 'false'
            p['up'] = 'false'
        elif s == 'ladder':
            p['facing'] = MC_DIR[OPP[wall or '+z']]
        elif s == 'rail':
            p['shape'] = 'east_west' if b.get('axis', 'z') == 'x' else 'north_south'
            p['waterlogged'] = 'false'
        elif s == 'rod':
            p['facing'] = 'up'
        elif s == 'lever':
            w_ = wall or '+z'
            if w_ in ('-y', '+y'):
                p['face'] = 'floor' if w_ == '-y' else 'ceiling'
                p['facing'] = 'north'
            else:
                p['face'] = 'wall'
                p['facing'] = MC_DIR[OPP[w_]]
            p['powered'] = 'true' if b.get('on') else 'false'
        elif s == 'button':
            p['face'] = 'wall'
            p['facing'] = MC_DIR[OPP[facing or '-z']]
        elif s == 'hopper':
            f = facing or 'down'
            p['facing'] = 'down' if f == 'down' else MC_DIR[f]
        elif s == 'crop' or (s == 'cross' and name in CROP_AGE):
            if name in CROP_AGE:
                p['age'] = str(b.get('age', CROP_AGE[name]))
        elif s == 'cross':
            if name in TALL_PLANTS:
                p['half'] = b.get('half', 'lower')
                if p['half'] == 'lower' and self._n(pos, '+y') is None:
                    self._note(f'{name}: 2-tall plant, only the lower half is exported')
        elif s == 'cauldron':
            if name == 'cauldron' and b.get('level', 0):
                fill = b.get('fill', 'water')
                mid = {'water': 'water_cauldron', 'potion': 'water_cauldron',
                       'lava': 'lava_cauldron'}.get(fill, 'water_cauldron')
                self._note('cauldron with contents exported as water_cauldron')
            if mid == 'water_cauldron':
                p['level'] = str(max(1, min(3, int(b.get('level', 3)))))
        elif s == 'composter':
            p['level'] = str(max(0, min(8, int(round(float(b.get('level', .8)) * 7)))))
        elif s == 'chain':
            p['axis'] = 'y'
        elif s == 'wall_sign':
            # a wall sign's facing is the way its face looks, away from its wall
            p['facing'] = MC_DIR[OPP[wall or '+z']]
            p['waterlogged'] = 'false'
        elif s == 'hanging_sign':
            # ceiling hanging sign: rotation 0 faces south, 4 west, 8 north, 12 east
            p['rotation'] = {'+z': '0', '-x': '4', '-z': '8', '+x': '12'}[facing or '+z']
            p['attached'] = 'false'
            p['waterlogged'] = 'false'
        elif s == 'cocoa':
            p['facing'] = MC_DIR[facing or '-z']
            p['age'] = str(b.get('age', 2))
        elif s == 'portal':
            p['axis'] = b.get('axis', 'x')
        elif s == 'anvil':
            p['facing'] = 'east' if b.get('axis', 'x') == 'x' else 'north'
        elif s == 'grindstone':
            p['face'] = 'floor'
            p['facing'] = 'north' if b.get('axis', 'x') == 'x' else 'east'
        elif s == 'stonecutter':
            p['facing'] = 'north' if b.get('axis', 'x') == 'x' else 'east'
        elif s == 'bell':
            p['attachment'] = 'ceiling'
            p['facing'] = 'north' if b.get('axis', 'x') == 'x' else 'east'
            self._note('bell: exported hanging from the ceiling (the library draws its own beam)')
        elif s == 'lectern':
            p['facing'] = MC_DIR[facing or '-z']
        elif s == 'pot':
            plant = b.get('plant')
            if plant:
                mid = 'potted_' + plant
        elif s == 'dripstone':
            p['vertical_direction'] = 'down' if b.get('direction', 'down') == 'down' else 'up'
            p['thickness'] = drip_thickness(self.w, pos, b)
        return 'minecraft:' + mid, p


# ---------------------------------------------------------------- items
def item_count(mid, props):
    """(item name, count) needed to place one block with this state, for
    material lists: door upper halves and bed heads cost nothing, a double
    slab costs two slabs, wall torches are torches, and so on."""
    n = mid.split(':', 1)[-1]
    if props.get('half') == 'upper' and (n.endswith('_door') or n in TALL_PLANTS):
        return n, 0
    if n.endswith('_bed') and props.get('part') == 'head':
        return n, 0
    if n.endswith('_slab') and props.get('type') == 'double':
        return n, 2
    if n == 'wall_torch':
        return 'torch', 1
    if n.endswith('_wall_torch'):
        return n.replace('_wall_torch', '_torch'), 1
    if n.endswith('_wall_banner'):
        return n.replace('_wall_banner', '_banner'), 1
    if n.startswith('potted_'):
        return 'flower_pot + ' + n[7:], 1
    if n in ('water', 'lava'):
        return n + ' (bucket)', 1
    if n in CROP_AGE:
        return {'wheat': 'wheat_seeds', 'carrots': 'carrot', 'potatoes': 'potato',
                'beetroots': 'beetroot_seeds', 'pumpkin_stem': 'pumpkin_seeds'}.get(n, n), 1
    if n in ('water_cauldron', 'lava_cauldron'):
        return 'cauldron', 1
    return n, 1
