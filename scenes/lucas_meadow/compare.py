"""Contact sheet of the seven Lucas meadow concepts (4 + 3 grid, last slot empty).

Each concept's world is re-rendered here without labels at one fixed scale
and the same camera, so the tiles compare 1:1; Pillow then lays them
out with a title per tile. Run:

    python -m blockrender scenes/lucas_meadow/compare.py

Writes out/lucas_concepts_compare.png.
"""
import os
import runpy

from PIL import Image, ImageDraw

from blockrender import render, iso
from blockrender.render import BG, INK, font

HERE = os.path.dirname(os.path.abspath(__file__))

CONCEPTS = [
    ('concept1_hill_castle', '1. Hill castle'),
    ('concept2_village', '2. Farming village'),
    ('concept3_log_cabin', '3. Log cabin homestead'),
    ('concept4_lakeside_docks', '4. Lakeside fishing hamlet'),
    ('concept5_windmill_farm', '5. Windmill farmstead'),
    ('concept6_pagoda_garden', '6. Pagoda garden'),
    ('concept7_steampunk_factory', '7. Steampunk factory'),
]
COLS = 4
TILE_W = 950            # px per tile image
TILE_SCALE = 14         # px per block for the tile renders
TITLE_H = 64
GAP = 28
MARGIN = 40
HEADER = 'Lucas meadow: seven concepts on the same site (same camera)'


def main():
    tiles = []
    for scene, title in CONCEPTS:
        world = runpy.run_path(os.path.join(HERE, f'{scene}.py'), run_name='tile')['world']
        tmp = f'out/_tiles/{scene}.png'
        os.makedirs('out/_tiles', exist_ok=True)
        render(world, iso('front-left'), tmp, scale=TILE_SCALE)
        im = Image.open(tmp).convert('RGB')
        h = round(im.height * TILE_W / im.width)
        tiles.append((im.resize((TILE_W, h), Image.LANCZOS), title))
    rows = (len(tiles) + COLS - 1) // COLS
    tile_h = max(t.height for t, _ in tiles) + TITLE_H
    head_h = 80
    W = 2 * MARGIN + COLS * TILE_W + (COLS - 1) * GAP
    H = 2 * MARGIN + head_h + rows * tile_h + (rows - 1) * GAP
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, MARGIN), HEADER, font=font(40), fill=INK)
    for i, (im, title) in enumerate(tiles):
        r, c = divmod(i, COLS)
        x = MARGIN + c * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 10), title, font=font(36), fill=INK)
        sheet.paste(im, (x, y + tile_h - im.height))   # bottom-aligned: sites line up
    sheet.save('out/lucas_concepts_compare.png')
    print(f'wrote out/lucas_concepts_compare.png  {W}x{H}')


main()
