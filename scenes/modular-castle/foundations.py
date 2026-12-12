"""Modular castle: hill foundation rules (spec section 6).

The same short tower house (2 storeys, connections_kit.tower_house) on three
identical plots on one slope falling toward the viewer, founded three ways:

    cut pad   - dig to datum - 2, apron 1 wide, retaining wall capped with
                slabs on the uphill sides (rise <= 4, drop <= 1)
    split pad - cut the uphill half, plinth the downhill half (rise, drop <= 4)
    plinth    - battered stone-brick plinth stepping out 1 per 4 rows down,
                deepslate-brick course at datum - 1, buttresses every 4 on
                the downhill face (drop 2..8, rise <= 1)

and a site plan that sorts every plot of the shared hill (castle_site.py)
into the rule it falls under.

All numbers are spec ESTIMATEs unless marked USER; scene-only numbers are
ESTIMATE. Rise / drop are measured over the 16x16 footprint (spec).

    python -m blockrender scenes/modular-castle/foundations.py

Writes out/foundations_compare.png (iso), out/foundations_compare_front.png
(front elevation, ruler), out/foundations_compare_side.png (three side
sections through the plot centres, ruler) and out/foundations_site_plan.png.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                      # noqa: E402
import connections_kit as K                  # noqa: E402
from blockrender import World, render, iso, ortho, L   # noqa: E402
from blockrender.render import BG  # noqa: E402

P = K.PLOT
OUT = 'out'

# ---------------------------------------------------------------- compare scene (ESTIMATE)
SLOPE = 5                   # ESTIMATE: terrain rises 5 from the front edge to the back edge
                            #   of each plot. 5 is the most a cut pad can take (rise 4 + drop 1),
                            #   so all three rules are valid on the same plot.
G_FRONT = 0                 # ESTIMATE: ground at the plot's front edge (y)
PLOT_GAP = 12               # ESTIMATE: open ground between the three plots
MARGIN = 8                  # ESTIMATE: ground beyond the outer plots / in front / behind
BASE_Y = -8                 # bottom of the terrain block (cosmetic)
STOREYS = 2                 # spec catalogue: short tower house
SCHEME = K.SCHEME_DEEPSLATE
# (key, title, datum): datum picked so each plot obeys its rule on the same slope
CASES = [
    ('cut', 'Cut pad', G_FRONT + 1),        # rise 4, drop 1
    ('split', 'Split pad', G_FRONT + 3),    # rise 2, drop 3
    ('plinth', 'Plinth', G_FRONT + SLOPE),  # rise 0, drop 5
]
CAMERA = dict(view='front-left', yaw=22, pitch=30)   # ESTIMATE: low, to see the plinth faces
SCALE = 16
SIDE_SCALE = 20

# ---------------------------------------------------------------- site plan (ESTIMATE)
TERRACE_TOP = 15            # ESTIMATE: crown terrace datum (crest ground 14-15)
TERRACES = [TERRACE_TOP - K.TERRACE_STEP * k for k in range(4)]   # 15, 9, 3, -3
PREFER = ('cut', 'split', 'plinth')   # ESTIMATE: least earthwork first when several fit
CLASS_BLOCK = {'cut': 'yellow_concrete', 'split': 'light_blue_concrete',
               'plinth': 'orange_concrete', 'step': 'red_concrete'}
CLASS_NAME = {'cut': 'Cut pad', 'split': 'Split pad', 'plinth': 'Plinth',
              'step': 'No terrace datum fits'}
PLAN_SCALE = 22
EXAMPLES = {(0, 0): 'left', (0, 2): 'left', (2, 2): 'right', (3, 0): 'right'}  # labelled plots


def plot_x(i):
    return i * (P + PLOT_GAP)


def slope_g(z):
    return G_FRONT + round(SLOPE * z / (P - 1))


def compare_world():
    xs = (plot_x(0) - MARGIN, plot_x(len(CASES) - 1) + P - 1 + MARGIN)
    zs = (-MARGIN, P - 1 + MARGIN)
    ground = {(x, z): slope_g(z) for x in range(xs[0], xs[1] + 1)
              for z in range(zs[0], zs[1] + 1)}
    w = World()
    K.terrain(w, ground, BASE_Y)
    info = {}
    for i, (key, _, d) in enumerate(CASES):
        x0, z0 = plot_x(i), 0
        x1, z1 = x0 + P - 1, z0 + P - 1
        rise, drop = K.rise_drop(ground, x0, x1, z0, z1, d)
        assert K.classify(rise, drop) == key or key == 'split', (key, rise, drop)
        half = z0 + P // 2
        if key == 'cut':
            K.cut_region(w, ground, x0, x1, z0, z1, d)
        elif key == 'split':
            K.cut_region(w, ground, x0, x1, half, z1, d, sides='wen')
            K.plinth_region(w, ground, x0, x1, z0, half - 1, d, faces='wes')
        else:
            K.plinth_region(w, ground, x0, x1, z0, z1, d)
        K.tower_house(w, x0, z0, d, STOREYS, SCHEME, roof_axis='x')
        e0, e1 = K.ENTRANCE
        K.front_steps(w, ground, x0 + e0, x0 + e1, z0, d)
        info[key] = dict(x0=x0, d=d, rise=rise, drop=drop)
    K.weather(w, where=lambda x, y, z: (x, z) not in ground or y >= ground[(x, z)] - 1)
    return w, info


def compare_labels(info, view='iso'):
    c, s, p = info['cut'], info['split'], info['plinth']
    out = []
    for key, title, _ in CASES:
        i = info[key]
        out.append(L(f'{title}: datum y={i["d"]} (rise {i["rise"]}, drop {i["drop"]})',
                     (i['x0'] + 11.5, i['d'] + 1, 0),
                     {'cut': 'left', 'split': 'left', 'plinth': 'right'}[key]
                     if view == 'iso' else 'right'))
    if view == 'iso':
        out += [
            L('Retaining wall, slab cap (uphill sides)', (c['x0'] - 2, slope_g(13) - 0.5, 13.5),
              'left'),
            L('Apron 1 wide at datum', (c['x0'] + 4.5, c['d'], -0.5), 'left'),
            L('Split: cut uphill half, retaining wall', (s['x0'] - 2, slope_g(13) - 0.5, 13.5),
              'left'),
            L('Split: plinth under the downhill half', (s['x0'] - 0.5, s['d'] - 2, 2), 'left'),
            L('Plinth course: deepslate brick at datum-1', (p['x0'] + 3.5, p['d'] - 0.5, 0),
              'right'),
            L('Battered plinth: steps out 1 per 4 rows', (p['x0'] + 3.5, p['d'] - 5.5, -1),
              'right'),
            L('Buttress every 4 on the downhill face', (p['x0'] + 5.5, p['d'] - 3, -0.5),
              'right'),
        ]
    return out


def side_sections(w, info):
    """Three side sections (from -x, cut through each plot's centre), stacked."""
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for key, title, _ in CASES:
        i = info[key]
        xm = i['x0'] + P // 2 - 1          # cut just left of the door slots
        d = i['d']
        clip = {'x': (xm, i['x0'] + P - 3), 'z': (-MARGIN, P - 1 + MARGIN)}   # east wall + its slot panels left out
        labels = [L(f'Datum y={d}: rise {i["rise"]}, drop {i["drop"]}', (xm, d, 4.5), 'right'),
                  L('Floors 2 thick, 6 apart', (xm, d + 5, 10), 'right')]
        if key in ('cut', 'split'):
            labels.append(L('Retaining wall + slab cap', (xm, slope_g(P + 1) - 0.5, P + 1.5),
                            'left'))
            labels.append(L('Apron at datum', (xm, d - 0.5, P + 0.5), 'left'))
        if key in ('split', 'plinth'):
            labels.append(L('Plinth course (datum-1)', (xm, d - 0.5, 0), 'right'))
            labels.append(L('Buttress (stair cap)', (xm, d - 2.5, -1), 'right'))
        if key == 'plinth':
            labels.append(L('Batter: out 1 per 4 rows', (xm, d - 5.5, -1.5), 'right'))
        tmp = f'{OUT}/_tiles/foundations_side_{key}.png'
        render(w, ortho('left'), tmp, clip=clip, labels=labels, scale=SIDE_SCALE, ruler=True,
               title=f'{title}: section through the plot centre (downhill to the right)')
        tiles.append(Image.open(tmp).convert('RGB'))
    W = max(t.width for t in tiles)
    H = sum(t.height for t in tiles)
    sheet = Image.new('RGB', (W, H), BG)
    y = 0
    for t in tiles:
        sheet.paste(t, (0, y))
        y += t.height
    path = f'{OUT}/foundations_compare_side.png'
    sheet.save(path)
    print(f'wrote {path}  {W}x{H}')


def compare():
    w, info = compare_world()
    render(w, iso(**CAMERA), f'{OUT}/foundations_compare.png', labels=compare_labels(info),
           scale=SCALE, title='Hill foundations: one short tower house, one slope, three rules',
           note=f'Each plot rises {SLOPE} from front to back. Rise / drop = highest ground above '
                f'/ lowest ground below the datum, over the 16x16 plot.')
    render(w, ortho('front'), f'{OUT}/foundations_compare_front.png',
           labels=compare_labels(info, 'front'), ruler=True,
           title='Front elevation: same slope, three datums')
    side_sections(w, info)


# ---------------------------------------------------------------- site plan
def plot_rule(ground, i, j):
    """Best (class, datum, rise, drop) for hill cell (i, j) over the terrace
    datums; 'step' if none fits."""
    c = S.cell(i, j)
    best = None
    for d in TERRACES:
        rise, drop = K.rise_drop(ground, *c, d)
        k = K.classify(rise, drop)
        if k == 'step':
            continue
        cand = (PREFER.index(k), max(rise, drop), k, d, rise, drop)
        if best is None or cand < best:
            best = cand
    if best is None:
        lo, hi = S.g_range(ground, *c)
        return 'step', None, hi, lo
    return best[2:]


def site_plan():
    w, ground = S.build_site()
    rules = {}
    for i in range(S.GRID_N):
        for j in range(S.GRID_N):
            rules[(i, j)] = plot_rule(ground, i, j)
            k = rules[(i, j)][0]
            x0, x1, z0, z1 = S.cell(i, j)
            for x in range(x0 + 1, x1):          # edge rows stay grass: the grid reads
                for z in range(z0 + 1, z1):
                    w.put(x, ground[(x, z)] - 1, z, CLASS_BLOCK[k])
    labels = []
    for (i, j), side in EXAMPLES.items():
        k, d, rise, drop = rules[(i, j)]
        x0, x1, z0, z1 = S.cell(i, j)
        xm, zm = (x0 + x1) / 2 + 0.5, (z0 + z1) / 2 + 0.5
        if k == 'step':
            text = f'{CLASS_NAME[k]} ({i},{j}): ground {drop}..{rise}'
        else:
            text = f'{CLASS_NAME[k]} ({i},{j}): datum {d}, rise {rise}, drop {drop}'
        labels.append(L(text, (xm, ground[(int(xm), int(zm))], zm), side))
    rows = []
    for j in range(S.GRID_N - 1, -1, -1):
        cells = []
        for i in range(S.GRID_N):
            k, d, rise, drop = rules[(i, j)]
            cells.append(f'({i},{j}) {CLASS_NAME[k] if d is not None else "no fit"}: ' +
                         (f'datum {d}, rise {rise}, drop {drop}' if d is not None
                          else f'ground {drop}-{rise}'))
        rows.append('    '.join(cells))
    note = ('Yellow = cut pad, blue = split pad, orange = plinth, red = no terrace datum fits. '
            f'Terrace datums {", ".join(map(str, TERRACES))} (step 6); '
            'each plot takes the least-earthwork rule that fits. Grid, back row first:\n' + '\n'.join(rows))
    render(w, ortho('top'), f'{OUT}/foundations_site_plan.png', labels=labels, scale=PLAN_SCALE,
           title='Site plan: which foundation rule each plot of the hill falls under',
           note=note)
    for (i, j), r in sorted(rules.items()):
        print((i, j), r)


if __name__ == '__main__':
    what = os.environ.get('ONLY', 'compare plan').split()
    if 'compare' in what:
        compare()
    if 'plan' in what:
        site_plan()
