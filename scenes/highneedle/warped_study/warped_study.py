"""Highneedle warped study: the style's house in six warped-wood material mixes.

The user leaned toward the Warped mix of the palette study and asked for more
combinations around it, including warped with blackstone (USER). This scene
re-skins the style's real house (../house/house.py, unchanged) with each mix
of the warped family (../palettes.py, WARPED_FAMILY): the reference Warped
mapped onto the house roles, and five new ones (Onyx, Nightstone, Tuff, Clay,
Patina). Shape identical in every mix; every mix is a PROPOSAL.

    python -m blockrender scenes/highneedle/warped_study/warped_study.py

Writes out/highneedle_warped_<mix>_iso.png (from the front-left, every
material labelled) for each mix, out/highneedle_warped_compare.png (the
first six side by side, two rows of three) and
out/highneedle_onyx_nightstone_compare.png (Onyx and Nightstone, each with its
three variants, one row per family). The variants (palettes.VARIANT_CHANGES)
followed the user's pick: "Warped onyx or nightstone. Try a few more
variants of those." (USER)
"""
import importlib.util
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import palettes as PAL                                   # noqa: E402
from blockrender import render, iso, L                   # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402

OUT = 'out'
TILE_DIR = f'{OUT}/_highneedle_warped_study'
CAMERA = dict(view='front-left')      # the house module's own headline camera

# comparison sheet layout (picture choices)
COLS = 3
TILE_W = 760            # px per tile
TITLE_H = 104           # tile caption band
GAP = 28
MARGIN = 40
HEADER = 'Highneedle: the warped family on the house'
SUB = ('The style\'s house (house/house.py) in six warped-wood mixes; identical shape in every mix. '
       'Every mix is a proposal.')


def load_house():
    path = os.path.join(ROOT, 'house', 'house.py')
    spec = importlib.util.spec_from_file_location('highneedle_house', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nice(block):
    return block.replace('_', ' ')


def first(w, block, key):
    """A cell holding `block`, the one that sorts first by `key` (a label anchor)."""
    cells = [p for p, b in w.items() if b.name == block]
    return min(cells, key=key) if cells else None


def labels(H, P, w):
    """One label per visible role, naming its block. Anchors come from the
    house's own label points (house.labels_front) where the role sits there."""
    nx, ny, nz = 0.5, H.NEEDLE_Y, 8.5
    out = [
        L(f'Needle: {nice(P["finial"])}', (nx, ny + .5, nz), side='right'),
        L(f'Collar: {nice(P["gold"])}', (nx, ny - 1.5, nz - .5), side='right'),
        L(f'Roofs: {nice(P["roof"])}, {nice(P["roof_stairs"])}', (0.5, 19.5, 7), side='right'),
        L(f'Upper storey: {nice(P["wall_smooth"])}', (0, 8.5, 4.5), side='right'),
        L(f'Band and arches: {nice(P["trim"])}, {nice(P["trim_stairs"])}', (0, 5.5, 4), side='right'),
        L(f'Ground storey: {nice(P["wall"])}', (1.5, 2.5, 0), side='right'),
        L(f'Plinth: {nice(P["base"])}', (0, 0.5, 6), side='right'),
        L(f'Ribs: {nice(P["rib"])}', (7, 8, 0), side='left'),
        L(f'Balcony: {nice(P["wood"])}, {nice(P["fence"])}', (5.5, 6.5, -2), side='left'),
        L(f'Windows: {nice(P["glass"])}', (2.5, 7.5, 0), side='left'),
        L(f'Keystone: {nice(P["keystone"])}', (3.5, 4.5, 0), side='left'),
        L(f'Door: {nice(P["door"])}', (3.5, 1.5, 0), side='left'),
        L(f'Eaves: {nice(P["eave_stairs"])}', (7.5, 10.5, 3), side='left'),
    ]
    lamp = first(w, P['light'], key=lambda p: (p[2], -p[1]))       # the one under the balcony
    if lamp:
        out.append(L(f'Lanterns: {nice(P["light"])}', (lamp[0] + .5, lamp[1] + .4, lamp[2] + .5),
                     side='left'))
    return out


def tile(name, world):
    os.makedirs(TILE_DIR, exist_ok=True)
    path = f'{TILE_DIR}/{name}.png'
    render(world, iso(**CAMERA), path, min_long_side=1400)
    im = Image.open(path).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, BG)).getbbox()
    pad = 24
    return im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0),
                    min(box[2] + pad, im.width), min(box[3] + pad, im.height)))


def wrap(d, text, f, width):
    lines, cur = [], ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > width:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    return lines + [cur]


def sheet(tiles):
    th = max(round(im.height * TILE_W / im.width) for im, *_ in tiles)
    rows = (len(tiles) + COLS - 1) // COLS
    head_h = 120
    W = 2 * MARGIN + COLS * TILE_W + (COLS - 1) * GAP
    cell_h = TITLE_H + th
    H = 2 * MARGIN + head_h + rows * cell_h + (rows - 1) * GAP
    s = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(s)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    d.text((MARGIN, MARGIN + 58), SUB, font=font(22, bold=False), fill=(90, 88, 84))
    f = font(20, bold=False)
    for i, (im, title, cap) in enumerate(tiles):
        r, c = divmod(i, COLS)
        x = MARGIN + c * (TILE_W + GAP)
        y = MARGIN + head_h + r * (cell_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + cell_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), title, font=font(36), fill=INK)
        for j, ln in enumerate(wrap(d, cap, f, TILE_W - 28)[:2]):
            d.text((x + 14, y + 52 + j * 24), ln, font=f, fill=(90, 88, 84))
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        s.paste(im, (x, y + cell_h - im.height))
    path = f'{OUT}/highneedle_warped_compare.png'
    s.save(path)
    print('wrote', path, s.size)


def grouped_sheet(groups, tiles):
    """One row per family: a heading, then the parent and its variants."""
    cols = max(len(keys) for _, keys in groups)
    tw = 600
    th = max(round(im.height * tw / im.width) for im, *_ in tiles.values())
    head_h, group_h = 120, 56
    cell_h = TITLE_H + th
    W = 2 * MARGIN + cols * tw + (cols - 1) * GAP
    H = 2 * MARGIN + head_h + len(groups) * (group_h + cell_h) + (len(groups) - 1) * 2 * GAP
    s = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(s)
    d.text((MARGIN, MARGIN), 'Highneedle: Warped Onyx and Warped Nightstone variants', font=font(44), fill=INK)
    d.text((MARGIN, MARGIN + 58), 'The style\'s house in each family\'s original (first) and three variants; '
           'identical shape. Every variant is a proposal.', font=font(22, bold=False), fill=(90, 88, 84))
    f = font(19, bold=False)
    y = MARGIN + head_h
    for heading, keys in groups:
        d.text((MARGIN, y + 8), heading, font=font(30), fill=INK)
        y += group_h
        for c, key in enumerate(keys):
            im, title, cap = tiles[key]
            x = MARGIN + c * (tw + GAP)
            d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + cell_h + 6), 14,
                                fill=BG, outline=(200, 196, 188), width=2)
            d.text((x + 12, y + 8), title + (' (original)' if c == 0 else ''), font=font(30), fill=INK)
            for j, ln in enumerate(wrap(d, cap, f, tw - 24)[:2]):
                d.text((x + 12, y + 50 + j * 23), ln, font=f, fill=(90, 88, 84))
            im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
            s.paste(im, (x, y + cell_h - im.height))
        y += cell_h + 2 * GAP
    path = f'{OUT}/highneedle_onyx_nightstone_compare.png'
    s.save(path)
    print('wrote', path, s.size)


def main():
    H = load_house()
    tiles = {}
    names = PAL.WARPED_ORDER + [k for k in PAL.VARIANT_CHANGES]
    for name in names:
        P = PAL.warped_palette(name)
        w = H.build(P)
        title = PAL.WARPED_TITLES[name]
        render(w, iso(**CAMERA), f'{OUT}/highneedle_warped_{name}_iso.png',
               labels=labels(H, P, w), title=f'Highneedle house: {title}',
               note='The style\'s house re-skinned; same shape in every mix (proposal)',
               refine='crossings', min_long_side=2600)
        tiles[name] = (tile(name, w), title, PAL.WARPED_CAPTIONS[name])
    sheet([tiles[n] for n in PAL.WARPED_ORDER])
    grouped_sheet(PAL.ONYX_NIGHTSTONE_GROUPS, tiles)


if __name__ == '__main__':
    main()
