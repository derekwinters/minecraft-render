"""Highneedle house materials study: varied but consistent materials for the Lothras houses.

The user asked: "Could we add other materials for houses? Maybe things that are similar but
other shades. Still make one house consistent but make it so every single house isn't exactly
the same. I don't want to change everything yet but I wanna see what it could look like." (USER)

A preview only: nothing in the city (scenes/lothras/) or the role palette (roles.py) changes.
Each house here has the city's house shape exactly (a hollow box, windows every other block,
a stair hip roof with a ridge cap; citykit.house and citykit.hip_roof, replicated below because
a style must not import from its city) plus a door on its front. Each MATERIAL SET is one
internally consistent house: one wall field (optionally a dark plinth course, a darker lower
storey or a band), one corner column block, one roof stair and its ridge, one glass, one door.
Set 1 and 2 are today's city houses (they alternate smooth quartz and quartz bricks); the rest
are PROPOSALS in nearby materials and shades of the Nightstone Moon palette.

    python -m blockrender scenes/highneedle/house_materials/house_materials.py

Writes
  out/highneedle_house_materials_lineup.png         every set on one house, side by side
  out/highneedle_house_materials_cluster.png        a ward block of 15 houses in the weighted mix, high angle
  out/highneedle_house_materials_cluster_right.png  the same block from the front-right
  out/highneedle_house_materials_today.png          the same block in today's materials
  out/highneedle_house_materials_compare.png        today and the mix side by side
Comparison tiles go under out/_highneedle_house_materials/.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

from blockrender import World, L, iso, render
from blockrender.render import BG, INK, font

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import highneedle_kit as K                      # noqa: E402  the style's steep roof and spire builders

OUT = 'out'
TILE_DIR = f'{OUT}/_highneedle_house_materials'

# ------------------------------------------------------------------ sizes
# The city's house sizes (scenes/lothras/lothras.py, HOUSE_SIZES and the wall heights
# 5 + rnd * 3): lots 6 x 7 to 8 x 9, walls 5 to 7 rows (USER-approved city, read from the code).
LINEUP_W, LINEUP_D, LINEUP_H = 7, 8, 6    # one mid-size city house per set (ESTIMATE: middle of the city's range)
LINEUP_GAP = 4                            # blocks between lineup houses (ESTIMATE, a picture choice)
PAVE_RIM = 3                              # paving beyond the outermost houses (ESTIMATE)
PAVE_EDGE_W = 2                           # polished blackstone ring round the paving (as the city, PAVE_EDGE_W = 2)
CLUSTER_ROWS = 3                          # rows of houses in the ward block (ESTIMATE)
CLUSTER_COLS = 5                          # houses per row (ESTIMATE): 15 houses
HOUSE_GAP = 3                             # blocks between neighbours in a row: eaves overhang 1 each (ESTIMATE)
LANE_W = 4                                # lane between rows, doors open onto it (ESTIMATE)
SEED = 7                                  # picks the lot sizes and the material mix (a picture choice)

# ------------------------------------------------------------------ roof shapes (the follow-up study)
# The user asked: "Should we add different roof styles?" (USER). Every city house has the same
# low hip roof today. Shapes from the style's own builders (highneedle_kit.steep_roof and
# spire); every one is a PROPOSAL except 'hip'.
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

# ------------------------------------------------------------------ the city's paving (lothras.py)
PAVE, PAVE_ALT, PAVE_EDGE = 'calcite', 'quartz_bricks', 'polished_blackstone'

# ------------------------------------------------------------------ material sets
# key: (title, label, parts, mix weight). Parts: wall, corner, roof (stairs), cap (ridge),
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


# ------------------------------------------------------------------ the city's house shape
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
                gold='gold_block', moss='moss_block', bush='flowering_azalea', bush_plain='azalea')


def house(w, x0, z0, wx, wz, y0, h, s, roof='hip'):
    """citykit.house's shape in material set `s`: a hollow wx x wz box on floor top y0,
    h rows of wall, windows every other block; plus a door mid-front (z0) and a roof of
    shape `roof` (ROOFS) in the set's roof blocks. Returns the roof's top y."""
    x1, z1 = x0 + wx - 1, z0 + wz - 1

    def wall_at(y):
        r = y - y0
        if s.get('plinth') and r == 0:
            return s['plinth']
        if s.get('lower') and r < s['lower_rows']:
            return s['lower']
        if s.get('band') and r == s['band_row']:
            return s['band']
        return s['wall']

    for y in range(y0, y0 + h):
        b = wall_at(y)
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, b)
            w.put(x, y, z1, b)
        for z in range(z0 + 1, z1):
            w.put(x0, y, z, b)
            w.put(x1, y, z, b)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        w.fill(x, y0, z, x, y0 + h - 1, z, s['corner'])
    if h >= 4:                                 # windows exactly as citykit.house
        for yy in range(y0 + 1, y0 + h - 1, 4):
            wy = yy + 1 if yy + 1 < y0 + h - 1 else yy
            for x in range(x0 + 1, x1, 2):
                w.put(x, wy, z0, s['glass'])
                w.put(x, wy, z1, s['glass'])
            for z in range(z0 + 1, z1, 2):
                w.put(x0, wy, z, s['glass'])
                w.put(x1, wy, z, s['glass'])
    door = x0 + wx // 2
    w.door(door, y0, z0, s['door'], facing='-z')
    return put_roof(w, x0, z0, x1, z1, y0, y0 + h, s, roof, door)


def put_roof(w, x0, z0, x1, z1, y0, ye, s, roof, door):
    """A roof of shape `roof` on walls x0..x1, z0..z1 standing on y0, whose top row is ye - 1."""
    P = roles(s)
    if roof in HIP_PROFILES:
        return hip_profile(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'], HIP_PROFILES[roof])
    if roof in ('hip', 'hip_spire'):
        if roof == 'hip':
            return hip_roof(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'])
        top = hip_profile(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, ye, s['roof'], s['cap'], 'mid')
        if roof == 'hip_spire':          # a 3 x 3 turret on the back-right corner (+x, +z) under a needle spire
            w.fill(x1 - 1, y0, z1 - 1, x1 + 1, ye + TURRET_UP - 1, z1 + 1, s['corner'])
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


def paving(w, x0, z0, x1, z1):
    """The city's floor: calcite checkered with quartz bricks inside a polished blackstone ring."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = min(x - x0, x1 - x, z - z0, z1 - z) < PAVE_EDGE_W
            w.put(x, -1, z, PAVE_EDGE if edge else (PAVE_ALT if (x + z) % 2 else PAVE))


def rnd(*a):
    """A deterministic number in [0, 1) from integers (citykit.rnd)."""
    n = 0x9E3779B1
    for v in a:
        n = ((n ^ (int(v) & 0xFFFFFFFF)) * 0x85EBCA6B) & 0xFFFFFFFF
        n ^= n >> 13
        n = (n * 0xC2B2AE35) & 0xFFFFFFFF
        n ^= n >> 16
    return (n & 0xFFFFFF) / 0x1000000


# ------------------------------------------------------------------ lineup
def lineup():
    w = World()
    labels = []
    step = LINEUP_W + LINEUP_GAP
    n = len(ORDER)
    for i, key in enumerate(ORDER):
        x0 = i * step
        house(w, x0, 0, LINEUP_W, LINEUP_D, 0, LINEUP_H, SETS[key])
        # +x runs to the left on screen: the high-x half labels on the left
        side = 'left' if i >= n // 2 else 'right'
        labels.append(L(SETS[key]['title'], (x0 + 1.5, 3.5, 0), side=side))
    paving(w, -PAVE_RIM - 1, -PAVE_RIM - 1, (n - 1) * step + LINEUP_W + PAVE_RIM, LINEUP_D + PAVE_RIM)
    return w, labels


# ------------------------------------------------------------------ cluster
def lots():
    """(x0, z0, wx, wz, h) for a ward block of CLUSTER_ROWS rows, fronts aligned on a lane."""
    out = []
    z = 0
    for r in range(CLUSTER_ROWS):
        x = 0
        depth = 0
        for c in range(CLUSTER_COLS):
            wx = 6 + int(rnd(SEED, r, c, 1) * 3)          # 6..8 (the city's range)
            wz = 7 + int(rnd(SEED, r, c, 2) * 3)          # 7..9
            h = 5 + int(rnd(SEED, r, c, 3) * 3)           # 5..7, as lothras.py
            out.append((x, z, wx, wz, h))
            x += wx + HOUSE_GAP
            depth = max(depth, wz)
        z += depth + LANE_W
    return out


def mix():
    """A set per lot: counts in proportion to the weights (largest remainder), then
    placed so that no house shares its set with the neighbour beside it in its row or
    the one straight in front."""
    n = CLUSTER_ROWS * CLUSTER_COLS
    total = sum(SETS[k]['weight'] for k in ORDER)
    share = {k: SETS[k]['weight'] * n / total for k in ORDER}
    count = {k: int(share[k]) for k in ORDER}
    for k in sorted(ORDER, key=lambda k: share[k] - count[k], reverse=True)[:n - sum(count.values())]:
        count[k] += 1
    bag = [k for k in ORDER for _ in range(count[k])]
    for t in range(1000):
        order = sorted(bag, key=lambda k, i=iter(range(n)): rnd(SEED, t, next(i)))
        if all((j % CLUSTER_COLS == 0 or order[j] != order[j - 1]) and
               (j < CLUSTER_COLS or order[j] != order[j - CLUSTER_COLS]) for j in range(n)):
            return order
    raise RuntimeError('no arrangement without matching neighbours')


def quota(weights, n):
    """Whole counts for n items in proportion to `weights` (largest remainder)."""
    total = sum(weights.values())
    share = {k: v * n / total for k, v in weights.items()}
    count = {k: int(v) for k, v in share.items()}
    for k in sorted(share, key=lambda k: share[k] - count[k], reverse=True)[:n - sum(count.values())]:
        count[k] += 1
    return count


def roof_mix(lots_, sets):
    """A roof shape per lot from ROOFS' weights: cross gables only on lots CROSS_MIN_W wide or
    more, flat garden roofs only on lots FLAT_MAX_AREA or smaller, and never two neighbours
    (beside in a row, or straight in front) with the same material set AND the same roof."""
    n = len(lots_)
    count = quota({k: v[1] for k, v in ROOFS.items()}, n)
    ok = {'cross_gable': lambda l: l[2] >= CROSS_MIN_W, 'flat_garden': lambda l: l[2] * l[3] <= FLAT_MAX_AREA}
    for t in range(5000):
        order = sorted(range(n), key=lambda j: rnd(SEED, t, j, 5))
        left = dict(count)
        pick = [None] * n
        for key in ('cross_gable', 'flat_garden'):          # the constrained shapes first
            for j in order:
                if left[key] and pick[j] is None and ok[key](lots_[j]):
                    pick[j] = key
                    left[key] -= 1
        if left['cross_gable'] or left['flat_garden']:
            raise RuntimeError('not enough lots for the cross gables or flat roofs')
        rest = [k for k in ROOF_ORDER for _ in range(left[k])]
        free = [j for j in order if pick[j] is None]
        rest = sorted(rest, key=lambda k, i=iter(range(n)): rnd(SEED, t, next(i), 6))
        for j, k in zip(free, rest):
            pick[j] = k
        same = lambda a, b: pick[a] == pick[b] and sets[a] == sets[b]      # noqa: E731
        if all((j % CLUSTER_COLS == 0 or not same(j, j - 1)) and
               (j < CLUSTER_COLS or not same(j, j - CLUSTER_COLS)) for j in range(n)):
            return pick
    raise RuntimeError('no roof arrangement without matching neighbours')


def cluster(today=False, roofs=False):
    """The ward block: today's materials (alternating as the city), the material mix, or
    (roofs=True) the material mix with a mix of roof shapes. Labels name the material sets,
    or with roofs=True the roof shapes, each on its first house."""
    w = World()
    L_ = lots()
    picks = ['today_brick' if j % 2 else 'today_smooth' for j in range(len(L_))] if today else mix()
    shapes = roof_mix(L_, picks) if roofs else ['hip'] * len(L_)
    first = {}
    for j, ((x0, z0, wx, wz, h), key, shape) in enumerate(zip(L_, picks, shapes)):
        top = house(w, x0, z0, wx, wz, 0, h, SETS[key], shape)
        tag = shape if roofs else key
        first.setdefault(tag, (x0 + wx / 2, top + 0.5, z0 + wz / 2))
    xs = [x for x, _, wx, _, _ in L_] + [x + wx for x, _, wx, _, _ in L_]
    zs = [z + wz for _, z, _, wz, _ in L_]
    x1 = max(xs) + PAVE_RIM
    paving(w, -PAVE_RIM - 1, -LANE_W - 1, x1, max(zs) + PAVE_RIM)
    if roofs:
        labels = [L(ROOFS[k][0], p, side='auto')
                  for k, p in sorted(first.items(), key=lambda kp: ROOF_ORDER.index(kp[0]))]
    else:
        labels = [L(SETS[k]['title'], p, side='auto')
                  for k, p in sorted(first.items(), key=lambda kp: ORDER.index(kp[0]))]
    return w, labels, picks, shapes


ROOF_LINEUP = (8, 9, 6)          # the roof lineup's house: a big city lot (8 x 9, walls 6) so the cross gable fits


def roof_lineup(order):
    """The roof shapes `order` on one house in today's smooth quartz and warped materials."""
    w = World()
    labels = []
    wx, wz, h = ROOF_LINEUP
    step = wx + LINEUP_GAP
    n = len(order)
    for i, key in enumerate(order):
        x0 = i * step
        top = house(w, x0, 0, wx, wz, 0, h, SETS['today_smooth'], key)
        side = 'left' if i >= n // 2 else 'right'
        labels.append(L(f'{i + 1} {ROOFS[key][0]}', (x0 + wx / 2, min(top, h + 6) + 0.5, wz / 2), side=side))
    paving(w, -PAVE_RIM - 1, -PAVE_RIM - 1, (n - 1) * step + wx + PAVE_RIM, wz + PAVE_RIM)
    return w, labels


# ------------------------------------------------------------------ compare sheet
def tile(name, world, camera):
    os.makedirs(TILE_DIR, exist_ok=True)
    path = f'{TILE_DIR}/{name}.png'
    render(world, camera, path, min_long_side=1600)
    im = Image.open(path).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, BG)).getbbox()
    pad = 24
    return im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0),
                    min(box[2] + pad, im.width), min(box[3] + pad, im.height)))


def compare(tiles, path, title, sub):
    tw, margin, gap, head_h, cap_h = 1200, 40, 32, 120, 60
    th = max(round(im.height * tw / im.width) for im, _ in tiles)
    W = 2 * margin + len(tiles) * tw + (len(tiles) - 1) * gap
    H = 2 * margin + head_h + cap_h + th
    s = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(s)
    d.text((margin, margin), title, font=font(44), fill=INK)
    d.text((margin, margin + 58), sub, font=font(22, bold=False), fill=(90, 88, 84))
    for i, (im, cap) in enumerate(tiles):
        x = margin + i * (tw + gap)
        y = margin + head_h
        d.text((x + 8, y + 8), cap, font=font(32), fill=INK)
        im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
        s.paste(im, (x, y + cap_h + th - im.height))
    s.save(path)
    print('wrote', path, s.size)


HIGH = dict(view='front-left', pitch=55.0)     # a high angle to read the roofs together (picture choice)


def main(parts=('materials', 'roofs')):
    wt, lt, _, _ = cluster(today=True)
    wm, lm, picks, _ = cluster()
    if 'materials' in parts:
        w, labels = lineup()
        render(w, iso('front-left'), f'{OUT}/highneedle_house_materials_lineup.png', labels=labels,
               title='Lothras houses: material sets on one city house (7 x 8, walls 6)',
               note='Sets 1 and 2 are today\'s houses; 3 to 8 are proposals in nearby shades',
               min_long_side=3000)
        render(wm, iso(**HIGH), f'{OUT}/highneedle_house_materials_cluster.png', labels=lm,
               title='Lothras houses: a ward block in the weighted material mix',
               note='15 lots in the city\'s sizes; each house consistent, neighbours differ (proposal)',
               min_long_side=2600)
        render(wm, iso('front-right'), f'{OUT}/highneedle_house_materials_cluster_right.png',
               title='Lothras houses: the mixed ward block from the front-right', min_long_side=2600)
        render(wt, iso(**HIGH), f'{OUT}/highneedle_house_materials_today.png', labels=lt,
               title='Lothras houses: the same ward block in today\'s materials', min_long_side=2600)
        compare([(tile('today', wt, iso(**HIGH)), 'Today: smooth quartz and quartz bricks, warped roofs'),
                 (tile('mix', wm, iso(**HIGH)), 'Mixed: eight material sets, weighted')],
                f'{OUT}/highneedle_house_materials_compare.png',
                'Lothras houses: today and a varied material mix',
                'The same 15 lots, sizes and roofs; only the materials change. The mix is a proposal.')

    if 'roofs' in parts:
        w, labels = roof_lineup(GABLE_ORDER)
        render(w, iso('front-left'), f'{OUT}/highneedle_house_roofs_lineup.png', labels=labels,
               title='Lothras houses: roof shapes on one city house (8 x 9, walls 6, today\'s materials)',
               note='1 is today\'s roof; 2 to 6 are proposals from the style\'s own steep roof and spire builders',
               min_long_side=3000)
        w, labels = roof_lineup(HIP_ORDER)
        render(w, iso('front-left'), f'{OUT}/highneedle_house_roofs_hips.png', labels=labels,
               title='Lothras houses: the hip family at different heights (8 x 9, walls 6, today\'s materials)',
               note='1 is today\'s roof; 2 to 5 are proposals: the courses still step one in, only their rise changes',
               min_long_side=3000)
        wr, lr, _, shapes = cluster(roofs=True)
        render(wr, iso(**HIGH), f'{OUT}/highneedle_house_roofs_cluster.png', labels=lr,
               title='Lothras houses: the ward block, mostly hips at varied heights, mixed materials',
               note='11 of 15 hip-family roofs, 4 accents; roof and material chosen independently, '
                    'no two neighbours alike in both (proposal)',
               min_long_side=2600)
        render(wr, iso('front-right'), f'{OUT}/highneedle_house_roofs_cluster_right.png',
               title='Lothras houses: mixed roofs and materials from the front-right', min_long_side=2600)
        compare([(tile('today', wt, iso(**HIGH)), 'Today'),
                 (tile('mix', wm, iso(**HIGH)), 'Materials mixed'),
                 (tile('roofs', wr, iso(**HIGH)), 'Materials and roofs mixed (mostly hips)')],
                f'{OUT}/highneedle_house_roofs_compare.png',
                'Lothras houses: today, mixed materials, mixed materials and roofs',
                'The same 15 lots and wall heights in each. Both mixes are proposals; '
                'the roof mix keeps 11 of 15 houses in the hip family.')
        print('roofs:', {k: shapes.count(k) for k in ROOF_ORDER})

    print('mix:', {k: picks.count(k) for k in ORDER})
    for k in ORDER:
        print(f"{SETS[k]['title']}: {describe(SETS[k])}")


if __name__ == '__main__':
    main(tuple(a for a in sys.argv[1:] if a in ('materials', 'roofs')) or ('materials', 'roofs'))
