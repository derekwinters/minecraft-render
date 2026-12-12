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
    farm_site_iso.png       sheep pasture, crop farm, cow pasture, pig pen and
                            tithe barn on the vision hill next to the castle
    farm_site_closeup.png   close-up of the farm column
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

# Site placement on the vision hill: key -> (cell i, cell j, datum g)
# Datums chosen so each plot fits the foundation table (all plinths):
#   (0,0) ground 2..7, datum 7: rise 0, drop 5     -> plinth (sheep pasture)
#   (0,1) ground 3..12, datum 11: rise 1, drop 8   -> plinth (crop farm)
#   (0,2) ground 4..13, datum 12: rise 1, drop 8   -> plinth (cow pasture)
#   (0,3) ground 2..10, datum 9: rise 1, drop 7    -> plinth (pig pen)
#   (2..3,0) ground 1..7, datum 7: rise 0, drop 6  -> plinth (tithe barn)
SITE = {'sheep': (0, 0, 7), 'crop': (0, 1, 11), 'cows': (0, 2, 12), 'pigs': (0, 3, 9),
        'barn': (2, 0, 7)}   # ESTIMATE
SITE_JOIN = (23, 24, 31, 32, 11)   # crop farm -> gate yard: seam slot opened, one step up
SITE_CLIP = {'x': (0, 79), 'z': (0, 79)}
SITE_SCALE = 17
CLOSE_CLIP = {'x': (2, 39), 'z': (24, 55), 'y': (0, None)}
CLOSE_SCALE = 30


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


def site_world():
    """The vision castle with the farm plots of SITE on the hill.
    Returns (w, ground, info); K.weather is applied."""
    w, ground, info = V.build()
    placed = {}
    for key, (i, j, g) in SITE.items():
        fn, (nx, nz) = builders()[key]
        x0, x1, z0, z1 = S.cells(i, i + nx - 1, j, j + nz - 1)
        S.plinth(w, ground, x0, x1, z0, z1, g, top='grass_block')
        placed[key] = fn(w, x0, z0, g, K.PALETTES[COLOURWAY[key]])
    # join the crop farm to the gate yard through the reserved seam slot
    xa, xb, za, zb, g = SITE_JOIN
    w.clear(xa, g, za, xb, g + 2, zb)
    for z in (za, zb):
        w.put(xb, g - 1, z, K.BASE)
        w.put(xa, g, z, K.TRIM_STAIRS, facing='+x')
        w.put(xa, g - 1, z, K.BASE)
    K.weather(w)
    return w, ground, info


def site_view():
    w, ground, info = site_world()
    labels = [
        L('Sheep pasture (0,0), datum 7, plinth', (15, 8.5, 14), 'left'),
        L('Crop farm (0,1), datum 11, plinth', (12, 12, 26), 'left'),
        L('Seam slot opened: step up to the gate yard', (23.5, 11.5, 31.5), 'left'),
        L('Cow pasture (0,2), datum 12, plinth', (13, 13.5, 47), 'left'),
        L('Pig pen (0,3), datum 9, plinth', (14, 10.5, 64), 'left'),
        L('Tithe barn + stable yard (2..3, 0), datum 7', (50, 14, 15), 'right'),
        L('Gatehouse', (31.5, info['gate']['T'] + 0.7, 25), 'right'),
        L('Great hall', (info['hall']['box'][0] + 6.5, info['hall']['ridge'] - 1, 32), 'right'),
        L('Short tower house', (32, info['short']['top'] - 0.5, 43), 'left'),
        L('Tall tower house', (48, info['tall']['top'] + 0.5, 43), 'right'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/farm_site_iso.png', labels=labels, scale=SITE_SCALE,
           clip=SITE_CLIP,
           title='Farm plots on the castle hill: sheep pasture, crop farm, cow pasture, pig pen, '
                 'tithe barn')
    close = [
        L('Crop farm (0,1), light: 4 crops x16, pumpkins + melons x4', (14, 11.5, 30), 'left'),
        L('Tool shed, slate roof', (19.5, 16.5, 37), 'right'),
        L('Cow pasture (0,2), dark: open grass, airlock gate', (13, 13.5, 47), 'left'),
        L('Corner byre on the back edge rows', (19, 17.5, 52), 'right'),
        L('2-thick seam: farm wall + gate-yard wall', (23.5, 14, 36), 'right'),
        L('Seam slot opened: step up to the gate yard', (23.5, 11.5, 31.5), 'right'),
        L('Plinth down the slope (cobblestone)', (8, 6, 30), 'left'),
        L('Gatehouse', (31.5, info['gate']['T'] + 0.7, 25), 'right'),
        L('Short tower house', (32, info['short']['top'] - 0.5, 43), 'right'),
    ]
    render(w, iso(**S.CAMERA), f'{OUT}/farm_site_closeup.png', labels=close,
           scale=CLOSE_SCALE, clip=CLOSE_CLIP,
           title='Close-up: crop farm and cow pasture in column 0, beside the gatehouse')
    return w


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
