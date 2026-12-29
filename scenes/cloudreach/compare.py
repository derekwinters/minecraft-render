"""Cloudreach: the four cloud city concepts side by side.

    python -m blockrender scenes/cloudreach/compare.py

Each concept is built on the same, unchanged mountain and rendered from the
same front-left camera at one fixed scale, with the cloud puffs at y 192
and no labels. The tiles are cropped to one shared box, so the mountain
stands in the same place in each and the heights compare directly; Pillow
lays them out in a row with each concept's name, idea and key heights.

Writes out/cloudreach_concepts_compare.png (tiles in out/_cloudreach_compare/).
"""
import importlib.util
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import citykit as K                                  # noqa: E402
from blockrender import render, iso                 # noqa: E402
from blockrender.render import BG, INK, font         # noqa: E402

TILE_SCALE = 3.4         # px per block, the same for all four (ESTIMATE, view only)
CROP_PAD = 30            # px kept round the shared content box (view only)
TITLE_H = 200            # px for each tile's name and notes
GAP = 30
MARGIN = 44
TILES_DIR = 'out/_cloudreach_compare'
OUT = 'out/cloudreach_concepts_compare.png'

# (folder/module, one-line idea); the names and heights come from each module
CONCEPTS = [
    ('driftholm', 'Floating isles with rock undersides, joined by bridges; nothing touches the mountain'),
    ('highstilt', 'One walled deck city on six slender legs from the shoulders and ridges'),
    ('tetherfall', 'A floating citadel beside the peak, chained down; lift and stair from the summit'),
    ('needlecrown', 'The summit grows on as a stone needle into a tiered crown city'),
]


def load(name):
    spec = importlib.util.spec_from_file_location(f'cloudreach_{name}', os.path.join(HERE, name, f'{name}.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)          # guarded: renders nothing on import
    return mod


def wrap(d, text, f, width):
    """Split text into lines no wider than width px."""
    lines, cur = [], ''
    for word in text.split():
        trial = f'{cur} {word}'.strip()
        if cur and d.textlength(trial, font=f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def heights(mod, city):
    """(lowest city floor, top) of a concept, from its own constants."""
    top = max(y for _, y, _ in city.blocks)
    low = {'driftholm': lambda: min(v[3] for v in mod.ISLES.values()),
           'highstilt': lambda: mod.DECK_Y,
           'tetherfall': lambda: mod.RING_Y,
           'needlecrown': lambda: mod.TIERS[0][0]}[mod.SLUG]()
    return low, top


def main():
    os.makedirs(TILES_DIR, exist_ok=True)
    M, t = K.load_mountain()
    sx, sy, sz = K.summit_point(t)
    tiles = []
    for name, idea in CONCEPTS:
        mod = load(name)
        built = mod.build_city() if name == 'driftholm' else mod.build_city(M, t)
        city = built[0]
        w = K.copy(t.world)
        w.blocks.update(city.blocks)
        K.check_limits(w)
        K.clouds(w, K.CLOUD_Y, 3, K.CLOUD_PUFFS, t.y.shape[0], K.cloud_keep(t))
        path = f'{TILES_DIR}/{name}.png'
        anchor = []                 # the canvas pixel of the mountain's front corner: aligns the tiles
        render(w, iso('front-left'), path, scale=TILE_SCALE,
               overlay=lambda canvas, to_canvas: anchor.append(to_canvas((0, 0, 0))))
        low, top = heights(mod, city)
        tiles.append((Image.open(path).convert('RGB'), mod.NAME, idea, low, top, anchor[0]))
        print(f'{mod.NAME}: lowest floor y {low}, top y {top}')
    # one content box for all tiles, relative to each tile's anchor (same camera and scale)
    rel = []
    for im, *_, (ax, ay) in tiles:
        b = ImageChops.difference(im, Image.new('RGB', im.size, BG)).getbbox()
        rel.append((b[0] - ax, b[1] - ay, b[2] - ax, b[3] - ay))
    bx0 = int(min(r[0] for r in rel)) - CROP_PAD
    by0 = int(min(r[1] for r in rel)) - CROP_PAD
    bx1 = int(max(r[2] for r in rel)) + CROP_PAD
    by1 = int(max(r[3] for r in rel)) + CROP_PAD
    crops = []
    for im, *_, (ax, ay) in tiles:
        c = Image.new('RGB', (bx1 - bx0, by1 - by0), BG)
        c.paste(im, (-(bx0 + int(round(ax))), -(by0 + int(round(ay)))))
        crops.append(c)
    tw, th = crops[0].size
    head = 120
    W = 2 * MARGIN + len(crops) * tw + (len(crops) - 1) * GAP
    H = 2 * MARGIN + head + TITLE_H + th + 50
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, MARGIN), 'Cloudreach: four cloud city concepts on the same mountain', font=font(52), fill=INK)
    d.text((MARGIN, MARGIN + 66),
           f'Same camera and scale for all four. Summit y {sy}, cloud layer y {K.CLOUD_Y} (white puffs), '
           f'build limit y {K.WORLD_TOP_Y + 1}.', font=font(30), fill=INK)
    for i, (crop, (_, name, idea, low, top, _a)) in enumerate(zip(crops, tiles)):
        x = MARGIN + i * (tw + GAP)
        y = MARGIN + head
        d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + TITLE_H + th + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 16, y + 12), f'{i + 1}. {name}', font=font(44), fill=INK)
        for k, line in enumerate(wrap(d, idea, font(24), tw - 32)):
            d.text((x + 16, y + 70 + 30 * k), line, font=font(24), fill=INK)
        d.text((x + 16, y + 140), f'Lowest city floor y {low} ({low - sy} above the summit), top y {top}',
               font=font(26), fill=INK)
        sheet.paste(crop, (x, y + TITLE_H))
    d.text((MARGIN, H - MARGIN - 30), 'Concept massing, every size an estimate; the mountain is unchanged '
           '(mountain/mountain.py).', font=font(24), fill=INK)
    sheet.save(OUT)
    print(f'wrote {OUT}  {W}x{H}')


if __name__ == '__main__':
    main()
