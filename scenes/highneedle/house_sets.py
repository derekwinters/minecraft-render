"""Highneedle house sets: the material sets and roof shapes of the style's small houses.

Style code (CLAUDE.md): the city Lothras imports this to vary its houses, and the house
materials study (house_materials/) renders it; nothing here imports from the city.

A MATERIAL SET is one internally consistent house: one wall field (optionally a dark plinth
course, a darker lower storey and a band), one corner column block, one roof stair and its cap,
one glass and one door. The user asked for "other materials for houses ... similar but other
shades. Still make one house consistent but make it so every single house isn't exactly the
same" and approved the preview: "Highneedle yes" (USER).

A ROOF SHAPE takes its blocks from the house's set, so shape and material vary independently.
Most houses keep the hip family at different heights (USER: "I do still want most to be the
hip/round style maybe just different heights"), with steep gables, a dormer gable and a flat
roof garden as accents. The gables and the needle use the kit's steep_roof and spire.

Every block is in the library and in Bedrock Edition. Sizes are ESTIMATES unless noted.
"""
import os
import sys

from blockrender import World

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import highneedle_kit as K                      # noqa: E402  the style's steep roof and spire builders

# ------------------------------------------------------------------ roof shapes
ROOF_RISE = 2                             # one in, two up: every Highneedle roof (style house, ROOF_RISE)
CROSS_W = 5                               # the cross gable over the door is 5 wide with no overhang, flush
                                          # with the front wall, inside the side gable ends (ESTIMATE)
CROSS_LIFT = 2                            # the dormer's front wall rises 2 above the eave (ESTIMATE)
CROSS_BACK = 4                            # it runs 4 back from the front wall, into the main roof (ESTIMATE)
CROSS_MIN_W = 8                           # cross gables only on lots this wide or wider (ESTIMATE: "bigger lots")
FLAT_MAX_AREA = 6 * 8                     # flat garden roofs only on lots this small or smaller (ESTIMATE)
TURRET_UP = 3                             # the corner turret's 3 x 3 shaft rises 3 above the eave (ESTIMATE)
SPIRE_D, SPIRE_H = 3, 10                  # its needle spire: 3 across at the foot, 10 layers (ESTIMATE)
SPIRE_POWER = 0.9                         # its sides, as the style house's turret spire (house.py, 0.9)
ROOFS = {                                 # key: (label, weight in the mixed block of 15)
    # the hip family, at least 2/3 of the block (USER: "I do still want most to be the hip/round
    # style maybe just different heights")
    'hip': ('Low hip, one up per course (today)', 3),
    'hip_mid': ('Mid hip, one up then two up', 3),
    'hip_steep': ('Steep hip, two up per course', 2),
    'hip_dome': ('Rounded hip, steep eaves easing over the top', 2),
    'hip_spire': ('Mid hip with a corner needle turret', 1),
    # accents
    'front_gable': ('Steep front gable (as the style house)', 1),
    'side_gable': ('Steep side gable, ridge along the street', 1),
    'cross_gable': ('Side gable with a dormer gable over the door', 1),
    'flat_garden': ('Flat roof, parapet and roof garden', 1),
}
HIP_PROFILES = {'hip_mid': 'mid', 'hip_steep': 'steep', 'hip_dome': 'dome'}
HIP_ORDER = ['hip', 'hip_mid', 'hip_steep', 'hip_dome', 'hip_spire']
ROOF_ORDER = HIP_ORDER + ['front_gable', 'side_gable', 'cross_gable', 'flat_garden']
GABLE_ORDER = ['hip', 'front_gable', 'side_gable', 'cross_gable', 'hip_spire', 'flat_garden']   # the first lineup
SLAB = {'warped_planks': 'warped_slab', 'dark_prismarine': 'dark_prismarine_slab',
        'deepslate_tiles': 'deepslate_tile_slab', 'oxidized_cut_copper': 'oxidized_cut_copper_slab'}

TRIM_STAIRS = 'smooth_quartz_stairs'       # the corbel under the needle turret (the style's trim stairs)

# ------------------------------------------------------------------ material sets
# key: dict(title, weight (in a mix of houses), parts). Parts: wall, corner, roof (stairs), cap (ridge),
# glass, door; optional plinth (bottom course), lower (+ lower_rows: a darker lower storey)
# and band (one course at band_row). Every block is in the library and in Bedrock Edition.
SETS = {
    'today_smooth': dict(
        title='1 Today: smooth quartz', weight=3,
        wall='smooth_quartz', corner='quartz_bricks', roof='warped_stairs', cap='warped_planks',
        glass='cyan_stained_glass', door='warped_door'),
    'today_brick': dict(
        title='2 Today: quartz bricks', weight=3,
        wall='quartz_bricks', corner='quartz_bricks', roof='warped_stairs', cap='warped_planks',
        glass='cyan_stained_glass', door='warped_door'),
    'calcite_teal': dict(
        title='3 Calcite + dark prismarine roof', weight=2,
        wall='calcite', corner='quartz_pillar', roof='dark_prismarine_stairs', cap='dark_prismarine',
        glass='cyan_stained_glass', door='warped_door'),
    'diorite_slate': dict(
        title='4 Polished diorite + deepslate tile roof', weight=2,
        wall='polished_diorite', corner='quartz_bricks', plinth='polished_blackstone',
        roof='deepslate_tile_stairs', cap='deepslate_tiles',
        glass='light_gray_stained_glass', door='warped_door'),
    'brick_stem': dict(
        title='5 Quartz bricks + warped stem corners', weight=2,
        wall='quartz_bricks', corner='stripped_warped_stem', roof='warped_stairs',
        cap='warped_planks', glass='light_blue_stained_glass', door='warped_door'),
    # dropped: a prismarine brick stair roof read almost the same as set 7's oxidized copper
    'two_tone': dict(
        title='6 Two-tone: blackstone bricks under quartz', weight=1.5,
        wall='smooth_quartz', lower='polished_blackstone_bricks', lower_rows=2,
        band='quartz_bricks', band_row=3, corner='quartz_pillar',
        roof='warped_stairs', cap='warped_planks', glass='cyan_stained_glass', door='warped_door'),
    'calcite_verdigris': dict(
        title='7 Calcite + oxidized copper roof', weight=1,
        wall='calcite', corner='polished_blackstone', plinth='polished_blackstone',
        roof='oxidized_cut_copper_stairs', cap='oxidized_cut_copper',
        glass='cyan_stained_glass', door='warped_door'),
    'dark_accent': dict(
        title='8 Dark accent: blackstone bricks + quartz', weight=1,
        wall='polished_blackstone_bricks', corner='quartz_pillar', roof='warped_stairs',
        cap='warped_planks', glass='cyan_stained_glass', door='warped_door'),
}
ORDER = list(SETS)

def nice(b):
    return b.replace('_stained_glass', ' glass').replace('_', ' ')


def describe(s):
    """One line naming every part of a set."""
    walls = nice(s['wall'])
    if s.get('lower'):
        walls = f"{nice(s['lower'])} below, {walls} above, {nice(s['band'])} band"
    bits = [f'walls {walls}', f"corners {nice(s['corner'])}"]
    if s.get('plinth'):
        bits.append(f"plinth {nice(s['plinth'])}")
    bits += [f"roof {nice(s['roof'])} / {nice(s['cap'])}", nice(s['glass'])]
    return ', '.join(bits)


# ------------------------------------------------------------------ walls
def wall_at(s, r):
    """The wall block of set `s` in the house's wall row r (0 = the bottom row)."""
    if s.get('plinth') and r == 0:
        return s['plinth']
    if s.get('lower') and r < s['lower_rows']:
        return s['lower']
    if s.get('band') and r == s['band_row']:
        return s['band']
    return s['wall']


def courses(w, x0, z0, x1, z1, y0, h, s):
    """Give a house built in s['wall'] (citykit.house) its plinth, lower storey and band: every
    s['wall'] block of its shell in a row whose wall_at differs is replaced; corners, windows and
    doors stay."""
    for y in range(y0, y0 + h):
        b = wall_at(s, y - y0)
        if b == s['wall']:
            continue
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    c = w.get(x, y, z)
                    if c is not None and c.name == s['wall']:
                        w.put(x, y, z, b)


# ------------------------------------------------------------------ roofs
def hip_roof(w, x0, z0, x1, z1, y, stair, cap):
    """A hip roof of stairs over the box x0..x1, z0..z1 starting at height y
    (scenes/lothras/citykit.py hip_roof, copied unchanged)."""
    while x0 <= x1 and z0 <= z1:
        if x0 == x1 or z0 == z1:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    w.put(x, y, z, cap)
            return y
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, stair, facing='+z')
            w.put(x, y, z1, stair, facing='-z')
        for z in range(z0 + 1, z1):
            w.put(x0, y, z, stair, facing='+x')
            w.put(x1, y, z, stair, facing='-x')
        x0, z0, x1, z1, y = x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1
    return y - 1


def rises(profile, n):
    """Rise of each roof course k = 1..n-1 above the one below (course 0 is the eave)."""
    out = []
    for k in range(1, max(n, 2)):
        t = (k - 1) / max(1, n - 2)
        out.append({'mid': 1 if k % 2 else 2,                   # one up, two up, ...: between low and steep
                    'steep': ROOF_RISE,                         # one in, two up: the Highneedle pitch
                    'dome': 2 if t < 0.5 else 1,                # convex: steep at the eaves, rounding over the top
                    }[profile])
    return out


def hip_profile(w, x0, z0, x1, z1, y, stair, cap, profile):
    """A hip roof over the box x0..x1, z0..z1 (eaves included) whose courses step one in and
    rises(profile) up: a stair on top of a column of `cap` blocks, as the kit's steep_roof does
    for gables. Returns the top y."""
    n = (min(x1 - x0, z1 - z0) + 2) // 2 + 1
    r = rises(profile, n)
    k, prev, yk = 0, y - 1, y
    while x0 <= x1 and z0 <= z1:
        ridge = x0 == x1 or z0 == z1
        if ridge:
            yk = prev + 1                      # the ridge sits one above the last course, never a tall cap
        cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)] if ridge else \
            [(x, z0) for x in range(x0, x1 + 1)] + [(x, z1) for x in range(x0, x1 + 1)] + \
            [(x0, z) for z in range(z0 + 1, z1)] + [(x1, z) for z in range(z0 + 1, z1)]
        for x, z in cells:
            for yy in range(prev + 1, yk):
                w.put(x, yy, z, cap)
            if ridge:
                w.put(x, yk, z, cap)
            elif z == z0:
                w.put(x, yk, z, stair, facing='+z')
            elif z == z1:
                w.put(x, yk, z, stair, facing='-z')
            elif x == x0:
                w.put(x, yk, z, stair, facing='+x')
            else:
                w.put(x, yk, z, stair, facing='-x')
        if ridge:
            return yk
        x0, z0, x1, z1 = x0 + 1, z0 + 1, x1 - 1, z1 - 1
        prev = yk
        yk += r[min(k, len(r) - 1)]
        k += 1
    return prev


def roles(s):
    """The kit's roles for material set `s`: its roof stair and cap for every roof part,
    its wall for the gable ends, its corner block as trim; the style's needle and planters."""
    return dict(wall=s['wall'], trim=s['corner'], roof=s['cap'], roof_stairs=s['roof'],
                eave_stairs=s['roof'], roof_slab=SLAB[s['cap']], finial='end_rod',
                gold='gold_block', moss='moss_block', bush='flowering_azalea', bush_plain='azalea',
                trim_stairs=TRIM_STAIRS)

def _roof(w, x0, z0, x1, z1, y0, ye, s, roof, door):
    """A roof of shape `roof` on walls x0..x1, z0..z1 standing on y0, whose top row is ye - 1,
    its front at z0 (-z) with the door at x = door. Returns the roof's top y."""
    P = roles(s)
    if roof in HIP_PROFILES:
        return hip_profile(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'], HIP_PROFILES[roof])
    if roof in ('hip', 'hip_spire'):
        if roof == 'hip':
            return hip_roof(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'])
        top = hip_profile(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'], 'mid')
        if roof == 'hip_spire':          # a 3 x 3 turret on the back-right corner (+x, +z) under a needle spire,
            # corbelled out over the walls' top (the style's corbelled turrets): it never reaches into the
            # rooms below, and stands on the house's own eave ring
            w.fill(x1 - 1, ye, z1 - 1, x1 + 1, ye + TURRET_UP - 1, z1 + 1, s['corner'])
            K.corbel_ring(w, P, [(x, z) for x in range(x1 - 1, x1 + 1) for z in range(z1 - 1, z1 + 1)],
                          [(x, z) for x in range(x1 - 1, x1 + 2) for z in range(z1 - 1, z1 + 2)], ye - 1)
            w.put(x1 + 1, ye + 1, z1, s['glass'])      # a window on each outer face
            w.put(x1, ye + 1, z1 + 1, s['glass'])
            top = K.spire(w, P, x1 + 0.5, z1 + 0.5, ye + TURRET_UP, SPIRE_D, SPIRE_H, power=SPIRE_POWER)
        return top
    if roof == 'front_gable':
        low = K.steep_roof(w, P, x0, x1, z0, z1, ye, ridge='z', rise=ROOF_RISE)
        return max(low.values()) + 2
    if roof in ('side_gable', 'cross_gable'):
        low = K.steep_roof(w, P, z0, z1, x0, x1, ye, ridge='x', rise=ROOF_RISE)
        if roof == 'cross_gable':
            c0, c1 = door - CROSS_W // 2, door + CROSS_W // 2
            cb = z0 + CROSS_BACK
            ce = ye + CROSS_LIFT                   # a wall dormer: the front wall rises CROSS_LIFT more under it
            main = {(x, y, z): w.get(x, y, z) for x in range(c0, c1 + 1) for z in range(z0, cb + 2)
                    for y in range(ce, ce + 4 * ROOF_RISE + 8) if w.get(x, y, z) is not None}
            for x in range(c0, c1 + 1):            # open the main roof where the dormer stands, its eave too,
                for z in range(z0 - 1, cb + 1):    # so the dormer's wall runs straight up from the front wall
                    for y in range(ye, ce):
                        w.remove(x, y, z)
            cross = K.steep_roof(w, P, c0, c1, z0, cb, ce, ridge='z', rise=ROOF_RISE, over=0, ends=(z0,))
            for x in range(c0 + 1, c1):            # fill it solid under its slopes, so no stair notch
                for z in range(z0 + 1, cb + 1):    # shows daylight through the roof
                    for y in range(ce, cross[x]):
                        w.put(x, y, z, P['roof'])
            for y in range(ye, ce):                # the dormer's front wall and its two cheeks
                for x in range(c0, c1 + 1):
                    w.put(x, y, z0, P['wall'])
                for z in range(z0 + 1, cb + 1):
                    for x in (c0, c1):
                        if w.get(x, y, z) is None:
                            w.put(x, y, z, P['wall'])
            w.put(door, ye, z0, s['glass'])         # a window in the dormer over the door
            top = {}                               # where the main roof stands as high as the dormer's crest,
            for (x, y, z) in main:                 # the main roof wins: put back what the dormer overwrote
                top[z] = max(top.get(z, y), y)
            cr = max(cross.values()) + 1           # the dormer's crest (its ridge slab)
            for (x, y, z), b in main.items():
                if top[z] >= cr:
                    w.put(x, y, z, b.name, **b.props)
        return max(low.values()) + 2
    if roof == 'flat_garden':
        w.fill(x0 + 1, ye - 1, z0 + 1, x1 - 1, ye - 1, z1 - 1, s['cap'])        # the roof deck
        for x in range(x0, x1 + 1):                                                # parapet
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    w.put(x, ye, z, s['corner'])
        K.planter(w, P, [(x, z1 - 1) for x in range(x0 + 1, x1)], ye)            # a planter bed along the back
        K.planter(w, P, [(x0 + 1, z0 + 1), (x1 - 1, z0 + 1)], ye)                # and one in each front corner
        w.put(x0, ye + 1, z0, 'soul_lantern')                                     # a lantern on the parapet
        return ye + 1
    raise ValueError(roof)



# ------------------------------------------------------------------ roofs on any side
FRONTS = ('-z', '+z', '-x', '+x')
_TURN = {                           # canonical (du, dv) -> world (dx, dz), the front turned to each side
    '-z': lambda du, dv: (du, dv),
    '+z': lambda du, dv: (-du, -dv),
    '-x': lambda du, dv: (dv, -du),
    '+x': lambda du, dv: (-dv, du),
}
_DIR = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
_NAME = {v: k for k, v in _DIR.items()}


def front_width(wx, wz, front):
    """The width of a wx x wz house's front wall when its front faces `front`."""
    return wx if front in ('-z', '+z') else wz


def roof_blocks(x0, z0, x1, z1, y0, ye, s, roof, front='-z'):
    """The blocks of a roof of shape `roof` in set `s` on walls x0..x1, z0..z1 (top row ye - 1),
    its front (the gable, the dormer over the door, the needle turret at the back corner) toward
    `front`: {(x, y, z): (name, props)}, built in the -z frame and turned."""
    W = front_width(x1 - x0 + 1, z1 - z0 + 1, front)
    D = (x1 - x0 + 1) + (z1 - z0 + 1) - W
    t = World()
    _roof(t, 0, 0, W - 1, D - 1, y0, ye, s, roof, W // 2)
    turn = _TURN[front]
    ox, oz = {'-z': (x0, z0), '+z': (x1, z1), '-x': (x0, z1), '+x': (x1, z0)}[front]
    out = {}
    for (u, y, v), b in t.items():
        dx, dz = turn(u, v)
        props = dict(b.props)
        if 'facing' in props and props['facing'] in _DIR:
            props['facing'] = _NAME[turn(*_DIR[props['facing']])]
        out[(ox + dx, y, oz + dz)] = (b.name, props)
    return out


def put_roof(w, x0, z0, x1, z1, y0, ye, s, roof, front='-z', only_empty=False):
    """Put a roof (roof_blocks) into w; only_empty=True leaves cells that already hold a block
    (a neighbour's eave) alone. Returns the roof's top y."""
    blocks = roof_blocks(x0, z0, x1, z1, y0, ye, s, roof, front)
    for (x, y, z), (name, props) in blocks.items():
        if only_empty and w.get(x, y, z) is not None:
            continue
        w.put(x, y, z, name, **props)
    return max(y for _, y, _ in blocks)


def pick(weights, u):
    """The key of `weights` ({key: weight}) that u in [0, 1) falls on."""
    total = sum(weights.values())
    u *= total
    for k, v in weights.items():
        u -= v
        if u < 0:
            return k
    return k


def eligible(roof, front_w, area):
    """Whether a house with a front front_w wide and a plan of `area` cells may have `roof`:
    cross gables need a front CROSS_MIN_W wide, flat garden roofs a plan FLAT_MAX_AREA or smaller."""
    if roof == 'cross_gable':
        return front_w >= CROSS_MIN_W
    if roof == 'flat_garden':
        return area <= FLAT_MAX_AREA
    return True


SET_WEIGHTS = {k: v['weight'] for k, v in SETS.items()}
ROOF_WEIGHTS = {k: v[1] for k, v in ROOFS.items()}
