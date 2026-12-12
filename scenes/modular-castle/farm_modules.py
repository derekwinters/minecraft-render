"""Farm plots and animal pens for the modular castle (optional plots).

Six 16 x 16 modules (crop farm, cow pasture, sheep pasture, pig pen,
chicken coop, bees + flowers) and four multi-plot modules (crop field,
tithe barn + stable yard, grange, livestock yard), built by farm_kit.py from the castle's
material list (kit.py). Everything is a PROPOSAL; sizes are ESTIMATE unless
marked USER (16 x 16 plot, and the 16 x 32 / 32 x 32 multi-plot footprints,
are USER).

    python -m blockrender scenes/modular-castle/farm_modules.py

Writes, in out/:
    farm_<key>_iso.png      each module alone, labelled (crop, field, cows,
                            sheep, pigs, coop, bees, barn, grange, yard)
    farm_compare.png        all ten at one scale, with sizes, herds and crops
    farm_site_iso.png       the farm plots outside the v3 ward (vision.py):
                            second ring of cells in front, lanes, farmstead
    farm_site_closeup.png   close-up of the pastures, lane and approach
    farm_materials.md       block counts per module, farmland per crop

Crop check (farm_kit.check_crops, run by every builder with crop rows and
again here): farmland per crop a multiple of 8 (stems: of 4), every farmland
block within 4 of water, a free fruit block beside every stem.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
import vision as V                            # noqa: E402
from blockrender import World, render, iso, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

OUT = 'out'
PAD = 2                     # grass round each standalone module
COLOURWAY = {               # ESTIMATE: alternate colourways so neighbours differ
    'crop': 'light', 'field': 'dark', 'cows': 'dark', 'sheep': 'dark', 'pigs': 'light', 'coop': 'light',
    'bees': 'dark', 'barn': 'light', 'grange': 'dark', 'yard': 'light',
    'trees': 'dark', 'tree_oak': 'dark', 'tree_birch': 'light', 'tree_spruce': 'light',
    'tree_dark_oak': 'dark', 'hut': 'light',   # as tree_farms.py
}
MODULE_RENDER = 2200        # long side of each labelled module render, px
MODULE_PITCH = 42           # a little steeper than true iso, to see over the low walls
COMPARE_SCALE = 18          # px per block on the compare sheet (all tiles 1:1)

# ---------------------------------------------------------------- site (v3 ward)
# The v3 ward (vision.py) covers cells i 1..3, j 1..3 (x 24..71, z 24..71).
# Its towers and the gatehouse project 4 beyond the curtain's field face, into
# every cell of the first ring (i 0 / 4, j 0), and the spec keeps that apron
# free (towers may stick out, nothing is built outside the curtain there);
# (0,1) is also staked for the next ward, whose own towers would reach x 4.
# So the plots stand on whole cells of the SECOND ring and beyond, in front of
# the ward on the foot of the hill (cells x = 8 + 16 i, z = 8 + 16 j):
#   row A, j = -1 (z -8..7), gates onto the farm lane:
#       cows (-2,-1), pigs (-1,-1), sheep (0,-1) | v3 crop farm x 28..43, z 1..16
#       | approach x 46..48 | tithe barn (3..4,-1) | chicken coop (5,-1)
#   farm lane z -11..-10 (band j = -2 stays open grass: row A's gates face it)
#   row B, along the approach below the gate, gates onto the lower lane:
#       bees (0,-4), crop field (1,-4..-3) | road x 46..47 | outer farmstead:
#       grange (3..4,-4..-3) (the livestock yard would sit on the same 32 x 32)
# key -> (cell i, cell j, colourway); g and foundation come from the
# foundation table (pick_foundation). Neighbouring plots differ in colourway.
SITE = {'cows': (-2, -1, 'dark'), 'pigs': (-1, -1, 'light'), 'sheep': (0, -1, 'dark'),
        'barn': (3, -1, 'light'), 'coop': (5, -1, 'dark'),
        'bees': (0, -4, 'light'), 'field': (1, -4, 'dark'),
        'grange': (3, -4, 'light')}           # ESTIMATE
SITE_AREA = (-30, 107, -64, 79)    # extended natural ground: x0, x1, z0, z1 (ESTIMATE)
LANE_A = (-24, 107, -11)           # farm lane x0, x1, z (2 wide: z, z + 1) in front of row A
LANE_B = (15, 72, -60)             # lower lane in front of row B (2 wide)
ROAD_X = 46                        # the approach path (x 46..47) carried on down
LAMP_EVERY = 8                     # lantern posts along lanes and road (ESTIMATE)
OUTER_TREES = [(-22, -30), (-12, -46), (-24, 30), (-20, 60), (96, -30), (100, -52),
               (2, -30), (-6, 44)]    # loose oaks on the extended ground (cosmetic)
SITE_CLIP = {'x': (SITE_AREA[0], SITE_AREA[1]), 'z': (SITE_AREA[2], SITE_AREA[3])}
SITE_SCALE = 9
CLOSE_CLIP = {'x': (-26, 55), 'z': (-14, 44), 'y': (-3, None)}
CLOSE_SCALE = 17


def builders():
    """Farm entries of the kit registry (kit.modules()): key -> (fn, cells)."""
    return {k: (fn, size) for k, (fn, size, _) in K.modules().items() if k in F.MODULES}


def standalone(key):
    fn, (nx, nz) = builders()[key]
    w = World()
    p = K.PALETTES[COLOURWAY[key]]
    info = fn(w, 0, 0, 0, p)
    for x in range(-PAD, 16 * nx + PAD):
        for z in range(-PAD, 16 * nz + PAD):
            if w.get(x, -1, z) is None:
                w.put(x, -1, z, 'grass_block')
            if w.get(x, -2, z) is None:
                w.put(x, -2, z, 'dirt')
    K.weather(w)
    return w, info, p


def module_renders():
    """Render the farm and pen modules (tree farms render in tree_farms.py);
    return every module built standalone, tree farms included, for the counts."""
    results = {}
    for key in builders():
        w, info, p = standalone(key)
        results[key] = (w, info, p)
        if key in F.TREE_KEYS:
            continue
        labels = [L(t, pt, side) for t, pt, side in info['labels']]
        title = f'{info["name"]}  ({info["size"]}, {p["key"]} colourway)'
        render(w, iso('front-left', pitch=MODULE_PITCH), f'{OUT}/farm_{key}_iso.png',
               labels=labels,
               title=title, min_long_side=MODULE_RENDER)
    return results


def compare_sheet(results):
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = {}
    for key, (w, info, p) in results.items():
        if key in F.TREE_KEYS:
            continue
        tmp = f'{OUT}/_tiles/farm_{key}.png'
        render(w, iso('front-left', pitch=MODULE_PITCH), tmp, scale=COMPARE_SCALE)
        tiles[key] = Image.open(tmp).convert('RGB')
    rows = [['crop', 'cows', 'sheep', 'pigs', 'coop', 'bees'], ['field', 'barn', 'grange', 'yard']]
    margin, gap, title_h, head_h = 40, 30, 118, 90
    row_w = [sum(tiles[k].width for k in r) + gap * (len(r) - 1) for r in rows]
    row_h = [max(tiles[k].height for k in r) + title_h for r in rows]
    foot = ['All modules: low stone-brick enclosure in the plot edge rows (2-thick seam with '
            'any neighbour), 2 x 2 corner piers with accent caps,',
            'castle gate with chiseled keystones and lantern piers, reserved seam slots at '
            'local 7-8 (knock-out panels), slate roofs, cobblestone base course.',
            'Animal plots: a double-gate airlock behind the main gate, so only one gate is '
            'ever open; pastures are open grass with a slate-roofed shelter in one corner.',
            'Multi-plot modules have no seam walls inside; a seam pier marks where their '
            'plots meet. Nothing overhangs a plot edge.',
            'Crop rows are 8 or 16 long: 8 or 16 farmland per crop; pumpkins and melons '
            'have a stem on every other block (4 or 8 stems), fruit on the dirt between.']
    foot_h = 30 + 34 * len(foot)
    W = 2 * margin + max(row_w)
    H = 2 * margin + head_h + sum(row_h) + gap + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Castle farm plots: six 16 x 16 modules and four multi-plot '
           'specials (same scale)', font=font(44), fill=INK)
    y = margin + head_h
    for r, h in zip(rows, row_h):
        x = margin
        for k in r:
            im = tiles[k]
            _, info, p = results[k]
            d.rounded_rectangle((x - 6, y - 6, x + im.width + 6, y + h + 6), 14, fill=BG,
                                outline=(200, 196, 188), width=2)
            tf = 32
            while d.textlength(info['name'], font=font(tf)) > im.width - 28 and tf > 18:
                tf -= 1
            d.text((x + 14, y + 10), info['name'], font=font(tf), fill=INK)
            d.text((x + 14, y + 52), f'{info["size"]}, {p["key"]} colourway',
                   font=font(22, bold=False), fill=(90, 88, 84))
            if info.get('herd'):
                d.text((x + 14, y + 80), info['herd'], font=font(22, bold=False),
                       fill=(90, 88, 84))
            sheet.paste(im, (x, y + title_h + (h - title_h - im.height)))
            x += im.width + gap
        y += h + gap
    fy = H - margin - foot_h + 16
    d.line((margin, fy - 12, W - margin, fy - 12), fill=(200, 196, 188), width=2)
    for i, line in enumerate(foot):
        d.text((margin, fy + 34 * i), line, font=font(24, bold=False), fill=INK)
    sheet.save(f'{OUT}/farm_compare.png')
    print(f'wrote {OUT}/farm_compare.png  {W}x{H}')


def extend_site(w, ground, area):
    """Natural hill ground (castle_site formula) over area (x0, x1, z0, z1)
    wherever the site has none yet."""
    x0, x1, z0, z1 = area
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) not in ground:
                g = S.natural_ground(x, z)
                ground[(x, z)] = g
                S._column(w, x, z, g)


def pick_foundation(ground, box):
    """Foundation table (connections spec): returns (g, kind, rise, drop).
    cut pad: rise <= 4, drop <= 2; split pad: rise and drop <= 4;
    plinth: drop 2..8, rise <= 1. g is the level nearest the mean ground
    that the first fitting kind allows."""
    x0, x1, z0, z1 = box
    vals = [ground[(x, z)] for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
    lo, hi, mean = min(vals), max(vals), round(sum(vals) / len(vals))
    for kind, g_lo, g_hi in (('cut pad', hi - 4, lo + 2), ('split pad', hi - 4, lo + 4),
                             ('plinth', max(hi - 1, lo + 2), lo + 8)):
        if g_lo <= g_hi:
            g = min(max(mean, g_lo), g_hi)
            return g, kind, max(0, hi - g), max(0, g - lo)
    raise ValueError(f'plot {box}: ground {lo}..{hi}: step a terrace or two-level plot')


def clear_trees(w, boxes, reach=3):
    """Fell whole trees (castle_site TREES and OUTER_TREES) near any box."""
    for tx, tz in list(S.TREES) + OUTER_TREES:
        if any(a - reach <= tx <= b + reach and c - reach <= tz <= d + reach
               for a, b, c, d in boxes):
            for (x, y, z), b in list(w.items()):
                if abs(x - tx) <= 2 and abs(z - tz) <= 2 and b.name in ('oak_log',
                                                                         'oak_leaves'):
                    w.remove(x, y, z)


def plot_box(key):
    i, j, _ = SITE[key]
    _, (nx, nz) = builders()[key]
    return S.cells(i, i + nx - 1, j, j + nz - 1)


def lamp_line(w, ground, pts):
    for x, z in pts:
        g = ground[(x, z)]
        b = w.get(x, g - 1, z)
        if w.get(x, g, z) is None and b is not None and b.name == 'grass_block':
            K.lantern_post(w, x, g, z)


def site_world():
    """The v3 ward (vision.py) with the farm plots of SITE in front of it on
    the extended hill foot, lanes and lantern posts. Every plot gets its
    foundation from the table and is checked to stay inside its cells.
    Returns (w, ground, info, placed); K.weather is applied."""
    w, ground, info, _ = V.build()
    extend_site(w, ground, SITE_AREA)
    for x, z in OUTER_TREES:
        g = ground[(x, z)]
        S.tree(w, x, g, z, trunk=4 + (x + z) % 2, r=2)
    boxes = [plot_box(k) for k in SITE]
    lanes = [(LANE_A[0], LANE_A[1], LANE_A[2], LANE_A[2] + 1),
             (LANE_B[0], LANE_B[1], LANE_B[2], LANE_B[2] + 1),
             (ROAD_X, ROAD_X + 1, LANE_B[2], 0)]
    clear_trees(w, boxes + lanes)
    placed = {}
    for key, (i, j, cw) in SITE.items():
        fn, (nx, nz) = builders()[key]
        x0, x1, z0, z1 = box = plot_box(key)
        g, kind, rise, drop = pick_foundation(ground, box)
        if kind == 'cut pad':
            S.cut_pad(w, ground, x0, x1, z0, z1, g, apron=0, coping=None)
        else:
            S.plinth(w, ground, x0, x1, z0, z1, g, top='grass_block',
                     buttress=4 if kind == 'plinth' else 0)
        before = dict(w.blocks)
        out = fn(w, x0, z0, g, K.PALETTES[cw])
        bad = [pos for pos, b in w.blocks.items() if before.get(pos) is not b and
               not (x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1)]
        assert not bad, f'{key}: {len(bad)} blocks outside its cells, e.g. {bad[:3]}'
        if out.get('crops'):
            assert F.check_crops(F.Plot(w, x0, z0, g, nx, nz)) == out['crops'], key
        out.update(cells=(i, j, nx, nz), g=g, kind=kind, rise=rise, drop=drop, cw=cw,
                   box=box)
        placed[key] = out
        print(f'site: {key} cells ({i},{j}) {nx}x{nz} x {x0}..{x1} z {z0}..{z1} '
              f'g {g} {kind} (rise {rise}, drop {drop}) {cw}')
    # lanes: approach path on down to the farm lane, farm lane, road, lower lane
    za = LANE_A[2]
    S.path(w, ground, [(ROAD_X, 0), (ROAD_X, za)], width=2)
    S.path(w, ground, [(LANE_A[0], za), (LANE_A[1] - 1, za)], width=2)
    S.path(w, ground, [(ROAD_X, za), (ROAD_X, LANE_B[2])], width=2)
    S.path(w, ground, [(LANE_B[0], LANE_B[2]), (LANE_B[1], LANE_B[2])], width=2)
    for key, out in placed.items():                       # spurs to every gate
        x0, x1, z0, z1 = out['box']
        gx = x0 + (15 if x1 - x0 > 15 else 7)
        zl = za + 2 if z0 > za else LANE_B[2] + 2
        S.path(w, ground, [(gx, zl), (gx, z0 - 1)], width=2)
    # lantern posts (subtle): road down from the ramp, both lanes (outer side)
    lamp_line(w, ground, [(ROAD_X - 1, z) for z in range(-2, LANE_B[2], -LAMP_EVERY)])
    lamp_line(w, ground, [(x, za - 1) for x in range(LANE_A[0] + 2, LANE_A[1], LAMP_EVERY)])
    lamp_line(w, ground, [(x, LANE_B[2] - 1) for x in range(LANE_B[0], LANE_B[1] + 1,
                                                             LAMP_EVERY)])
    K.weather(w)
    return w, ground, info, placed


def site_label(key, out, short=False):
    i, j, nx, nz = out['cells']
    ci = f'{i}' if nx == 1 else f'{i}..{i + nx - 1}'
    cj = f'{j}' if nz == 1 else f'{j}..{j + nz - 1}'
    cells = f'({ci},{cj})'
    if short:
        return f'{out["name"]} {cells}'
    return f'{out["name"]} {cells}, g {out["g"]}, {out["kind"]}'


def site_view():
    w, ground, info, placed = site_world()
    fp = info['farm']['at']
    gt = info['gate']
    labels = [L(site_label(k, placed[k]), placed[k]['at'], 'left')
              for k in ('cows', 'pigs', 'sheep')]
    labels += [L(site_label(k, placed[k]), placed[k]['at'], 'right')
               for k in ('barn', 'coop', 'field', 'bees')]
    labels += [
        L('v3 crop farm (vision.py) x 28..43, z 1..16, g 4, plinth', fp, 'left'),
        L('Next ward staked (0,1): keep its tower apron free', (12, 9, 30), 'left'),
        L('Tower apron: first ring of cells kept free (towers project 4)',
          (14, ground[(14, 14)] + .2, 14), 'left'),
        L('Farm lane z -11..-10, lantern posts', (-6, ground[(-6, -10)] + .2, -10), 'left'),
        L('Gatehouse (v3)', (gt['box'][0] + 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L(site_label('grange', placed['grange']) + ': outer farmstead '
          '(or the livestock yard)', next(pt for t, pt, _ in placed['grange']['labels']
                                          if t.startswith('Paddock')), 'right'),
        L('Approach path carried down to the lower lane: field, bees and farmstead gates',
          (60, ground[(60, LANE_B[2])] + .2, LANE_B[2] + 1), 'right'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/farm_site_iso.png', labels=labels, scale=SITE_SCALE,
           clip=SITE_CLIP,
           title='Farm plots outside the v3 ward: second ring of cells in front, on the foot '
                 'of the hill, joined by lantern-lit lanes to the gate')
    cows, pigs, sheep = placed['cows'], placed['pigs'], placed['sheep']
    close = [
        L(site_label('cows', cows), cows['at'], 'left'),
        L(site_label('pigs', pigs), pigs['at'], 'left'),
        L(site_label('sheep', sheep), sheep['at'], 'left'),
        L('Farm lane: spur to every gate', (sheep['box'][0] + 8, ground[(16, -10)] + .2, -9),
          'left'),
        L('Lantern post', (2, ground[(2, -12)] + 2.6, -12), 'left'),
        L('Next ward staked (0,1)', (12, 9, 26), 'left'),
        L('Gatehouse (v3)', (gt['box'][0] + 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L('Corner tower: its 4-block apron stays free', (info['corner_fl']['box'][0] + 2,
                                                       info['corner_fl']['top'] - 4, 20),
          'right'),
        L('v3 crop farm by the gate road', fp, 'right'),
        L('Approach ramp + path, carried down to the farm lane',
          (ROAD_X + 1, ground[(ROAD_X, -4)] + .2, -4), 'right'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/farm_site_closeup.png', labels=close,
           scale=CLOSE_SCALE, clip=CLOSE_CLIP,
           title='Close-up: pastures and pig pen in front of the ward, farm lane, the v3 crop '
                 'farm and the approach')
    return w, placed


def materials_md(results):
    cols = [n for n, _ in K.GROUPS] + ['Dressing', 'Other', 'Total']
    rows = ['| Module | Size | ' + ' | '.join(cols) + ' |',
            '|---|---|' + '---:|' * len(cols)]
    for key, (w, info, p) in results.items():
        c = K.count(w)
        if key in F.TREE_KEYS:
            c.pop('spruce_log', None)          # spruce trees are grown, not built
        gr = K.grouped(c)
        rows.append(f'| {info["name"]} | {info["size"]} | ' +
                    ' | '.join(f'{gr[c]:,}' for c in cols) + ' |')
    farm = ['farmland', 'water', 'wheat', 'carrots', 'potatoes', 'beetroots', 'pumpkin_stem',
            'melon_stem', 'pumpkin', 'melon', 'mud',
            'composter', 'beehive', 'bee_nest', 'campfire', 'honey_block', 'candle',
            'oak_fence', 'oak_fence_gate', 'oak_slab', 'ladder', 'hopper', 'chest',
            'water_cauldron', 'hay_block', 'barrel', 'white_wool', 'spruce_log', 'spruce_planks',
            'red_tulip', 'orange_tulip', 'pink_tulip', 'white_tulip', 'allium', 'oxeye_daisy',
            'cornflower', 'dandelion', 'poppy', 'lily_of_the_valley', 'azure_bluet',
            'blue_orchid', 'cow', 'sheep', 'black_sheep', 'pig', 'chicken', 'horse', 'bee']
    fk = [k for k in results if k not in F.TREE_KEYS]
    frows = ['| Block | ' + ' | '.join(results[k][1]['name'] for k in fk) + ' |',
             '|---|' + '---:|' * len(fk)]
    raw = {k: {} for k in results}
    for k, (w, _, _) in results.items():
        for _, b in w.items():
            raw[k][b.name] = raw[k].get(b.name, 0) + 1
    for n in farm:
        frows.append(f'| {n} | ' + ' | '.join(str(raw[k].get(n, 0) or '-') for k in fk)
                     + ' |')
    # tree farms: raw counts per module plus the option C groves (tree_farms.py)
    import tree_farms as TF                 # lazy: tree_farms imports this module
    gw = TF.grove_counts()
    tk = [k for k in results if k in F.TREE_KEYS]
    traw = {k: raw[k] for k in tk}
    traw['groves'] = gw
    tnames = [results[k][1]['name'] for k in tk] + ['Option C groves (all six)']
    tree_blocks = sorted({n for k in traw for n in traw[k]
                          if n not in ('grass_block', 'dirt', 'stone')},
                         key=lambda n: (TF.BLOCK_ORDER.get(n, 99), n))
    trows = ['| Block | ' + ' | '.join(tnames) + ' |', '|---|' + '---:|' * len(tnames)]
    for n in tree_blocks:
        trows.append(f'| {n} | ' + ' | '.join(str(traw[k].get(n, 0) or '-') for k in traw)
                     + ' |')
    crop_keys = [k for k in results if results[k][1].get('crops')]
    crops = list(F.CROP_LABEL)
    crows = ['| Module | ' + ' | '.join(F.CROP_LABEL[c] + (' (stems)' if c in F.STEMS else '')
                                       for c in crops) + ' | Farmland |',
             '|---|' + '---:|' * (len(crops) + 1)]
    for k in crop_keys:
        c = results[k][1]['crops']
        crows.append(f'| {results[k][1]["name"]} | ' + ' | '.join(str(c.get(n, '-'))
                     for n in crops) + f' | {sum(c.values())} |')
    md = ['# Farm modules: block counts', '',
          '## Farmland per crop (checked: multiples of 8, stems of 4, all hydrated)', '',
          'One crop or stem per farmland block. Pumpkin and melon stems stand on every '
          'other block of their row with free dirt between for the fruit.', '',
          '\n'.join(crows), '',
          'Counted from farm_modules.py with kit.count / kit.grouped (terrain excluded: '
          'natural stone, dirt, grass, paths, farmland, wheat, water, trees). New crops, '
          'animals and farm blocks fall under "Other". A door counts once. All sizes are '
          'proposals (ESTIMATE).', '', '\n'.join(rows), '',
          '## Farm blocks (raw counts, terrain included)', '', '\n'.join(frows), '',
          '## Tree farms (raw counts, trees and ground included)', '',
          'Trees as drawn: grown trees, cut stumps (one log left) and saplings mixed. '
          'Grass, dirt and natural stone are left out; the groves count only what was '
          'built on the hill (kerbs, posts, lanterns, levelling, trees, podzol).', '',
          '\n'.join(trows), '']
    with open(f'{OUT}/farm_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print('\n'.join(rows))
    print('\n'.join(frows))


def check_crops(results):
    """Re-run the crop check on every module and print farmland per crop."""
    for key, (w, info, p) in results.items():
        if not info.get('crops'):
            continue
        fn, (nx, nz) = builders()[key]
        c = F.check_crops(F.Plot(w, 0, 0, 0, nx, nz))
        assert c == info['crops'], key
        print(f'crops ok: {info["name"]}: ' +
              ', '.join(f'{F.CROP_LABEL[n]} {c[n]}' for n in F.CROP_LABEL if n in c))


def main():
    results = module_renders()
    check_crops(results)
    compare_sheet(results)
    materials_md(results)
    site_view()


if __name__ == '__main__':
    main()
