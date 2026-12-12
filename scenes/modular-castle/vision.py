"""Modular castle: the vision. One assembled castle on the shared hill.

Six 16 x 16 modules (USER: module size) built from one small material list
(kit.py) in two colourways. Each style puts its accents in its own place;
the two tower houses share a style, so they get different colourways.

    cell   module              style        colourway  foundation
    (2,2)  tall tower house    tower house  light      cut pad, crest
    (1,2)  short tower house   tower house  dark       cut pad, crest
    (1,1)  gatehouse + yard    gatehouse    light      plinth, slope
    (2,1)  great hall + yard   hall         dark       plinth, slope
    (3,1)  wall bay + yard     wall bay     dark       plinth, slope
    (3,2)  chapel              chapel       light      plinth, slope

Everything here is a PROPOSAL; every number is ESTIMATE unless marked USER.

    python -m blockrender scenes/modular-castle/vision.py

Writes out/vision_iso.png (main view, labelled), out/vision_rear.png
(opposite side), out/vision_styles.png (style sheet), out/vision_gatehouse.png
and out/vision_towers.png (close-ups), and out/vision_materials.md.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import kit as K                               # noqa: E402
from blockrender import World, render, iso, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- modules (ESTIMATE)
# key: (name, style, cell, foundation, walking level, colourway)
MODULES = {
    'tall': ('Tall tower house', 'tower house', (2, 2), 'cut', 15, 'light'),
    'short': ('Short tower house', 'tower house', (1, 2), 'cut', 14, 'dark'),
    'hall': ('Great hall', 'great hall', (2, 1), 'plinth', 12, 'dark'),
    'gate': ('Gatehouse', 'gatehouse', (1, 1), 'plinth', 12, 'light'),
    'wall': ('Wall bay', 'wall bay', (3, 1), 'plinth', 11, 'dark'),
    'chapel': ('Chapel', 'chapel', (3, 2), 'plinth', 13, 'light'),
}
ACCENT_RULE = {             # where each style puts its accents (for labels)
    'tower house': 'quoins + crown',
    'gatehouse': 'arch + machicolations',
    'great hall': 'bands + window surrounds',
    'wall bay': 'coping + pier caps',
    'chapel': 'base course + bell stage',
}
NEXT_PLOTS = [(0, 1)]       # ESTIMATE: staked-out next module
# Low yard walls on the castle's outer edges: (x0, x1, z0, z1, walking level)
BARMKIN = [
    (24, 24, 24, 39, 12), (38, 40, 24, 24, 12), (54, 55, 24, 24, 12),   # front row
    (71, 71, 28, 39, 11),
    (24, 24, 40, 55, 14), (25, 39, 55, 55, 14),                         # back row
    (40, 55, 55, 55, 15),
    (56, 71, 55, 55, 13), (71, 71, 40, 54, 13),
]
# Stair flights between yards of different level: (s0, s1, first, lo, hi, facing)
FLIGHTS = [
    (47, 48, 37, 12, 15, '+z'),     # hall yard -> tall tower yard
    (31, 32, 38, 12, 14, '+z'),     # gate yard -> short tower yard
    (41, 42, 39, 14, 15, '+x'),     # short tower yard -> tall tower yard
    (59, 61, 38, 11, 13, '+z'),     # wall-bay yard -> chapel door
    (33, 35, 56, 11, 12, '-x'),     # wall-bay yard -> hall yard
]
# Coping / parapet cells to open where a flight arrives: (x, y, z)
OPENINGS = [(47, 15, 40), (48, 15, 40), (31, 14, 40), (32, 14, 40)]
CHAPEL_PARAPET = (56, 71, 40, 13, (59, 61))   # z=40 edge of the chapel pad, gap for steps
RAMP_X, RAMP_W = 30, 3      # approach ramp (lines up with the gate passage)

# ---------------------------------------------------------------- render settings
SCALE = 21                  # px per block, main and rear views
MAIN_CLIP = {'x': (12, 79), 'z': (0, 68)}    # crop the site round the castle
REAR_CLIP = {'x': (16, 79), 'z': (14, 79)}
CLOSE_SCALE = 30            # px per block, close-ups
PAD = 2                     # grass round each style-sheet module
TILE_W = 1500               # style-sheet tile width, px (2 columns)
TILE_RENDER = 2600          # tile render long side before it is scaled to TILE_W
TILE_LABEL = 40             # tile label font size before scaling
OUT = 'out'


def pal(key):
    return K.PALETTES[MODULES[key][5]]


def build():
    w, ground = S.build_site()
    order = sorted(MODULES, key=lambda k: (MODULES[k][3] == 'cut', MODULES[k][4]))
    for k in order:
        _, _, cell, how, g, _ = MODULES[k]
        c = S.cell(*cell)
        if how == 'cut':
            S.cut_pad(w, ground, *c, g, apron=0)
        else:
            S.plinth(w, ground, *c, g, top='grass_block')
    info = {}
    cx = {k: S.cell(*MODULES[k][2])[0] for k in MODULES}
    cz = {k: S.cell(*MODULES[k][2])[2] for k in MODULES}
    G = {k: MODULES[k][4] for k in MODULES}
    info['tall'] = K.tower_house(w, cx['tall'], cz['tall'], G['tall'], pal('tall'), K.TALL)
    info['short'] = K.tower_house(w, cx['short'], cz['short'], G['short'], pal('short'),
                                  K.SHORT)
    info['hall'] = K.great_hall(w, cx['hall'], cz['hall'], G['hall'], pal('hall'))
    info['gate'] = K.gatehouse(w, cx['gate'], cz['gate'], G['gate'], pal('gate'))
    info['wall'] = K.wall_bay(w, cx['wall'], cz['wall'], G['wall'], pal('wall'), ground)
    info['chapel'] = K.chapel(w, cx['chapel'], cz['chapel'], G['chapel'], pal('chapel'))

    # yard walls, parapets, flights between levels
    for x0, x1, z0, z1, g in BARMKIN:
        K.barmkin(w, x0, x1, z0, z1, g)
    px0, px1, pz, pg, gap = CHAPEL_PARAPET
    for x in range(px0, px1 + 1):
        if not gap[0] <= x <= gap[1] and w.get(x, pg, pz) is None:
            w.put(x, pg, pz, K.TRIM_WALL)
    for p in OPENINGS:
        w.remove(*p)
    for f in FLIGHTS:
        K.flight(w, *f)

    # yard life
    K.well(w, 62, 31, 11)
    K.stores(w, 68, 29, 11, ['HHh', 'Hh.', 'h..'])
    K.stores(w, 40, 36, 12, ['Bb', 'b.'])
    K.stores(w, 34, 34, 12, ['hb'])
    K.stores(w, 52, 41, 15, ['.b', 'Bb'])
    K.garden(w, 24 + 1, 24 + 6, 33, 37, 12)
    K.lantern_post(w, 44, 12, 35)
    K.lantern_post(w, 51, 12, 35)
    K.lantern_post(w, 34, 12, 37)
    K.lantern_post(w, 45, 15, 41)
    K.lantern_post(w, 30, 14, 41)
    K.lantern_post(w, 59, 11, 36)
    K.lantern_post(w, 57, 13, 41)
    # paths (painted on yard grass only)
    S.path(w, ground, [(30, 32), (30, 37)], width=3)
    S.path(w, ground, [(33, 33), (47, 33), (47, 36)], width=2)
    S.path(w, ground, [(54, 28), (54, 33), (49, 33)], width=2)
    S.path(w, ground, [(57, 33), (59, 33), (59, 37)], width=2)
    S.path(w, ground, [(46, 40), (46, 42)], width=4)
    S.path(w, ground, [(39, 41), (44, 41)], width=2)
    S.path(w, ground, [(59, 40), (59, 42)], width=3)
    S.path(w, ground, [(30, 40), (30, 42)], width=4)

    # approach: ramp down the slope to the foot of the hill, lantern posts
    zend = S.ramp(w, ground, RAMP_X, S.cell(2, 1)[2] - 1, G['gate'], width=RAMP_W,
                  path_to=0)
    for x in (RAMP_X - 1, RAMP_X + RAMP_W):
        for z in (zend - 2, 20):
            g = ground[(x, z)]
            if w.get(x, g, z) is None:
                K.lantern_post(w, x, g, z)
    for i, j in NEXT_PLOTS:
        S.plot(w, ground, i, j)
    S.trees(w, ground, keep_out=[(24, 71, 24, 55), (26, 36, 0, 23)])
    K.weather(w)
    return w, ground, info


# ---------------------------------------------------------------- labels
def module_label(k, short=False):
    name, style, *_, cw = MODULES[k]
    if short:
        return f'{name} ({cw})'
    p = K.PALETTES[cw]
    return f'{name} - {cw}: {p["a"]["short"]} {ACCENT_RULE[style]}'


def main_labels(info):
    t, s, h, gt, wb, ch = (info[k] for k in ('tall', 'short', 'hall', 'gate', 'wall', 'chapel'))
    return [
        L(module_label('short'), (32, s['top'] - 0.5, 43), 'left'),
        L(module_label('hall'), (h['box'][0] + 6.5, MODULES['hall'][4] + 5.5, 25), 'right'),
        L('Plinth on the slope (cobblestone)', (44, 8, 24), 'right'),
        L(module_label('tall'), (48, t['top'] + 0.5, 43), 'right'),
        L(module_label('chapel'), (ch['at'][0], ch['at'][1] + 1.5, ch['at'][2]), 'right'),
        L('Hill cut flat: pad with retaining wall', (24, 12.5, 47), 'left'),
        L(module_label('gate'), (31.5, gt['T'] + 0.7, 25), 'left'),
        L(module_label('wall'), (63.5, wb['walk'] + 1.5, 24), 'right'),
        L('Approach ramp from the foot of the hill', (31.5, 9, 18), 'left'),
    ]


def rear_labels(info):
    """Points on faces seen from the back right (+x and +z faces)."""
    t, s, h, gt, wb, ch = (info[k] for k in ('tall', 'short', 'hall', 'gate', 'wall', 'chapel'))
    return [
        L(module_label('tall', True), (48, t['top'] - 5, t['box'][3] + 1), 'left'),
        L(module_label('short', True), (s['box'][1] + 1, s['top'] - 4, 47), 'right'),
        L(module_label('hall', True), (44, h['ridge'] - 0.5, 29), 'left'),
        L(module_label('gate', True), (36.5, gt['TT'] + 3, 25.5), 'left'),
        L(module_label('chapel', True), (60, MODULES['chapel'][4] + 4, 55), 'right'),
        L(module_label('wall', True), (64, wb['walk'] + 0.5, 27), 'left'),
    ]


# ---------------------------------------------------------------- counting
def module_of(x, z):
    best, bd = None, 4
    for k, m in MODULES.items():
        x0, x1, z0, z1 = S.cell(*m[2])
        d = max(x0 - x, 0, x - x1) + max(z0 - z, 0, z - z1)
        if d < bd:
            best, bd = k, d
    return best or 'site'


def materials_md(w):
    per = {k: K.count(w, keep=lambda x, y, z, k=k: module_of(x, z) == k)
           for k in list(MODULES) + ['site']}
    tot = K.count(w)
    cols = [n for n, _ in K.GROUPS] + ['Dressing', 'Other', 'Total']
    rows = ['| Module | Colourway | ' + ' | '.join(cols) + ' |',
            '|---|---|' + '---:|' * len(cols)]
    for k in list(MODULES) + ['site']:
        gr = K.grouped(per[k])
        name = MODULES[k][0] if k in MODULES else 'Approach + site (ramp, posts, plot)'
        cw = MODULES[k][5] if k in MODULES else '-'
        rows.append(f'| {name} | {cw} | ' + ' | '.join(f'{gr[c]:,}' for c in cols) + ' |')
    gt = K.grouped(tot)
    rows.append('| **Whole castle** | | ' + ' | '.join(f'**{gt[c]:,}**' for c in cols) + ' |')
    names = sorted(tot, key=lambda n: -tot[n])
    full = ['| Block | ' + ' | '.join(MODULES[k][0] for k in MODULES) + ' | Site | Total |',
            '|---|' + '---:|' * (len(MODULES) + 2)]
    for n in names:
        full.append(f'| {n} | ' + ' | '.join(f'{per[k][n]:,}' if per[k][n] else '-'
                                             for k in list(MODULES) + ['site'])
                    + f' | {tot[n]:,} |')
    md = ['# Modular castle vision: bill of materials', '',
          'Block counts for the assembled vision castle (vision.py), per module and in '
          'total. Terrain is excluded as in earlier rounds (natural stone, dirt, grass, '
          'paths, trees, farmland, crops, well water). Each module includes its own yard: '
          'plinth or cut-pad retaining walls, yard walls, steps and yard dressing. A door '
          'counts once. "Stone bricks (all kinds)" is plain + cracked + mossy (about '
          '70 / 18 / 12). "Dressing" is hay, barrels, fences, lanterns, torches, banners '
          'and the well roof. All sizes are proposals (ESTIMATE).', '',
          '\n'.join(rows), '', '## Every block', '', '\n'.join(full), '']
    with open(f'{OUT}/vision_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/vision_materials.md')
    print('\n'.join(rows))
    return per, tot


# ---------------------------------------------------------------- style sheet
STYLE_TILES = [   # (key, builder, title)
    ('tall', 'Tower house, tall'),
    ('short', 'Tower house, short'),
    ('gate', 'Gatehouse'),
    ('hall', 'Great hall'),
    ('wall', 'Wall bay with capped ends'),
    ('chapel', 'Chapel with bell tower'),
]


def standalone(key):
    """One module alone on a flat grass pad (cell origin 0, 0; walking level 0)."""
    w = World()
    p = pal(key)
    flat = {(x, z): 0 for x in range(-3, 19) for z in range(-5, 19)}
    if key in ('tall', 'short'):
        info = K.tower_house(w, 0, 0, 0, p, K.TALL if key == 'tall' else K.SHORT)
    elif key == 'gate':
        info = K.gatehouse(w, 0, 0, 0, p)
    elif key == 'hall':
        info = K.great_hall(w, 0, 0, 0, p)
    elif key == 'wall':
        info = K.wall_bay(w, 0, 0, 0, p, flat)
    else:
        info = K.chapel(w, 0, 0, 0, p)
    (x0, _, z0), (x1, _, z1) = w.bounds()
    for x in range(x0 - PAD, x1 + PAD + 1):           # small grass pad round it
        for z in range(z0 - PAD, z1 + PAD + 1):
            if w.get(x, -1, z) is None:
                w.put(x, -1, z, 'grass_block')
            w.put(x, -2, z, 'dirt')
    K.weather(w)
    return w, info, p


def style_sheet():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for key, title in STYLE_TILES:
        w, info, p = standalone(key)
        labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in info['accents']]
        tmp = f'{OUT}/_tiles/vision_style_{key}.png'
        render(w, iso('front-left'), tmp, labels=labels, min_long_side=TILE_RENDER,
               style=Style(label_size=TILE_LABEL))
        im = Image.open(tmp).convert('RGB')
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        c = K.grouped(K.count(w))
        cw = p['key']
        sub = (f'{cw} colourway: accent A {p["a"]["name"]}, accent B {p["b"]["name"]}.  '
               f'{c["Polished diorite"]:,} diorite, {c["Deepslate bricks"]:,} deepslate '
               f'brick, {c["Stone bricks (all kinds)"]:,} stone brick')
        style = MODULES[key][1]
        tiles.append((im, f'{title}: accents on {ACCENT_RULE[style]}', sub))
    cols, margin, gap, title_h, head_h = 2, 40, 28, 104, 92
    rows_n = (len(tiles) + cols - 1) // cols
    row_h = [max(t.height for t, *_ in tiles[r * cols:(r + 1) * cols]) + title_h
             for r in range(rows_n)]
    foot = ['One material list for every module:'] + \
        [f'{role}: {what}' for role, what in K.MATERIAL_LIST] + \
        ['Colourways swap only the two accents: light = diorite A / deepslate B, '
         'dark = deepslate A / diorite B. Same style, different colourway; different '
         'style, accents in a different place.']
    foot_h = 40 + 36 * len(foot)
    W = 2 * margin + cols * TILE_W + (cols - 1) * gap
    H = 2 * margin + head_h + sum(row_h) + (rows_n - 1) * gap + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Modular castle kit: five styles, two colourways, one material '
           'list', font=font(46), fill=INK)
    for i, (im, title, sub) in enumerate(tiles):
        r, cc = divmod(i, cols)
        x = margin + cc * (TILE_W + gap)
        y = margin + head_h + sum(row_h[:r]) + r * gap
        tile_h = row_h[r]
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        tf = 34
        while d.textlength(title, font=font(tf)) > TILE_W - 28 and tf > 20:
            tf -= 1
        d.text((x + 14, y + 10), title, font=font(tf), fill=INK)
        sf = 22
        while d.textlength(sub, font=font(sf, bold=False)) > TILE_W - 28 and sf > 14:
            sf -= 1
        d.text((x + 14, y + 58), sub, font=font(sf, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + title_h + (tile_h - title_h - im.height) // 2))
    fy = H - margin - foot_h + 20
    d.line((margin, fy - 14, W - margin, fy - 14), fill=(200, 196, 188), width=2)
    for i, line in enumerate(foot):
        d.text((margin, fy + 36 * i), line, font=font(26, bold=(i == 0)), fill=INK)
    sheet.save(f'{OUT}/vision_styles.png')
    print(f'wrote {OUT}/vision_styles.png  {W}x{H}')


# ---------------------------------------------------------------- close-ups
def closeups(w, info):
    gt = info['gate']
    p = pal('gate')
    labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in gt['accents']]
    render(w, iso('front-left', yaw=35), f'{OUT}/vision_gatehouse.png', labels=labels,
           scale=CLOSE_SCALE, clip={'x': (20, 39), 'z': (12, 39), 'y': (2, None)},
           title='Gatehouse (light): diorite arch and machicolations')
    t, s = info['tall'], info['short']
    lt = [(K.accent_text(a, pal('tall')), pt, 'right') for a, pt, _ in t['accents'][:4]]
    ls = [(K.accent_text(a, pal('short')), pt, 'left') for a, pt, _ in s['accents'][:4]]
    render(w, iso('front-left'), f'{OUT}/vision_towers.png',
           labels=[L(f'Tall, light: {a}', pt, sd) for a, pt, sd in lt] +
                  [L(f'Short, dark: {a}', pt, sd) for a, pt, sd in ls],
           scale=CLOSE_SCALE - 6, clip={'x': (24, 55), 'z': (38, 56), 'y': (9, None)},
           title='Tower houses: same style, opposite colourways')


def main():
    w, ground, info = build()
    render(w, iso(**S.CAMERA), f'{OUT}/vision_iso.png', labels=main_labels(info),
           scale=SCALE, clip=MAIN_CLIP, title='Modular castle: the vision (six modules, one material list)')
    render(w, iso('back-right'), f'{OUT}/vision_rear.png', labels=rear_labels(info),
           scale=SCALE, clip=REAR_CLIP, title='Modular castle: from the back right')
    closeups(w, info)
    style_sheet()
    materials_md(w)


if __name__ == '__main__':
    main()
