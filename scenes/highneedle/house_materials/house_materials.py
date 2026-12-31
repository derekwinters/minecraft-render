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

from PIL import Image, ImageChops, ImageDraw

from blockrender import World, L, iso, render
from blockrender.render import BG, INK, font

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


def house(w, x0, z0, wx, wz, y0, h, s):
    """citykit.house's shape in material set `s`: a hollow wx x wz box on floor top y0,
    h rows of wall, windows every other block, a hip roof; plus a door mid-front (z0).
    Returns the roof's top y."""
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
    w.door(x0 + wx // 2, y0, z0, s['door'], facing='-z')
    return hip_roof(w, x0 - 1, z0 - 1, x1 + 1, z1 + 1, y0 + h, s['roof'], s['cap'])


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


def cluster(today=False):
    w = World()
    L_ = lots()
    picks = ['today_brick' if j % 2 else 'today_smooth' for j in range(len(L_))] if today else mix()
    first = {}
    for j, ((x0, z0, wx, wz, h), key) in enumerate(zip(L_, picks)):
        top = house(w, x0, z0, wx, wz, 0, h, SETS[key])
        first.setdefault(key, (x0 + wx / 2, top + 0.5, z0 + wz / 2))
    xs = [x for x, _, wx, _, _ in L_] + [x + wx for x, _, wx, _, _ in L_]
    zs = [z + wz for _, z, _, wz, _ in L_]
    x1 = max(xs) + PAVE_RIM
    paving(w, -PAVE_RIM - 1, -LANE_W - 1, x1, max(zs) + PAVE_RIM)
    labels = [L(SETS[k]['title'], p, side='auto')
              for k, p in sorted(first.items(), key=lambda kp: ORDER.index(kp[0]))]
    return w, labels, picks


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


def compare(tiles):
    tw, margin, gap, head_h, cap_h = 1200, 40, 32, 120, 60
    th = max(round(im.height * tw / im.width) for im, _ in tiles)
    W = 2 * margin + len(tiles) * tw + (len(tiles) - 1) * gap
    H = 2 * margin + head_h + cap_h + th
    s = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(s)
    d.text((margin, margin), 'Lothras houses: today and a varied material mix', font=font(44), fill=INK)
    d.text((margin, margin + 58), 'The same 15 lots, sizes and roofs; only the materials change. '
           'The mix is a proposal.', font=font(22, bold=False), fill=(90, 88, 84))
    for i, (im, cap) in enumerate(tiles):
        x = margin + i * (tw + gap)
        y = margin + head_h
        d.text((x + 8, y + 8), cap, font=font(32), fill=INK)
        im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
        s.paste(im, (x, y + cap_h + th - im.height))
    path = f'{OUT}/highneedle_house_materials_compare.png'
    s.save(path)
    print('wrote', path, s.size)


HIGH = dict(view='front-left', pitch=55.0)     # a high angle to read the roofs together (picture choice)


def main():
    w, labels = lineup()
    render(w, iso('front-left'), f'{OUT}/highneedle_house_materials_lineup.png', labels=labels,
           title='Lothras houses: material sets on one city house (7 x 8, walls 6)',
           note='Sets 1 and 2 are today\'s houses; 3 to 8 are proposals in nearby shades',
           min_long_side=3000)

    wm, lm, picks = cluster()
    render(wm, iso(**HIGH), f'{OUT}/highneedle_house_materials_cluster.png', labels=lm,
           title='Lothras houses: a ward block in the weighted material mix',
           note='15 lots in the city\'s sizes; each house consistent, neighbours differ (proposal)',
           min_long_side=2600)
    render(wm, iso('front-right'), f'{OUT}/highneedle_house_materials_cluster_right.png',
           title='Lothras houses: the mixed ward block from the front-right', min_long_side=2600)

    wt, lt, _ = cluster(today=True)
    render(wt, iso(**HIGH), f'{OUT}/highneedle_house_materials_today.png', labels=lt,
           title='Lothras houses: the same ward block in today\'s materials', min_long_side=2600)

    compare([(tile('today', wt, iso(**HIGH)), 'Today: smooth quartz and quartz bricks, warped roofs'),
             (tile('mix', wm, iso(**HIGH)), 'Mixed: eight material sets, weighted')])

    counts = {k: picks.count(k) for k in ORDER}
    print('mix:', counts)
    for k in ORDER:
        print(f"{SETS[k]['title']}: {describe(SETS[k])}")


if __name__ == '__main__':
    main()
