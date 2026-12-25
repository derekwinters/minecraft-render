"""Contact sheet of the six modular castle concepts (3 x 2 grid).

Each concept's world is re-rendered here at one fixed scale from the
shared camera, so the six tiles compare 1:1; Pillow lays them out with a
title per tile. Run:

    python -m blockrender scenes/jarngard/concepts/compare.py

Writes out/modular_castle_compare.png.
"""
import os
import runpy

from PIL import Image, ImageDraw

from blockrender import render, iso
from blockrender.render import BG, INK, font

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.normpath(os.path.join(HERE, '..', '..', 'greymantle'))   # the greymantle style

CONCEPTS = [
    ('concept1_hilltop_keep', '1. Hilltop keep first'),
    ('concept2_terraced_bailey', '2. Terraced bailey'),
    ('concept3_ridge_chain', '3. Ridge chain'),
    ('concept4_tower_bridge', '4. Tower and bridge'),
    ('concept5_fortified_manor', '5. Fortified manor'),
    ('concept6_tower_house_cluster', '6. Tower-house cluster'),
]
COLS = 3
TILE_W = 1100           # px per tile image
TILE_SCALE = 10         # px per block for the tile renders
TITLE_H = 64
GAP = 28
MARGIN = 40
HEADER = 'Modular medieval castle: six concepts on one hill (16x16 modules)'


def main():
    tiles = []
    os.makedirs('out/_tiles', exist_ok=True)
    for scene, title in CONCEPTS:
        path = os.path.join(HERE, f'{scene}.py')
        if not os.path.isfile(path):          # concept 6 stays in greymantle: its tower-house studies use it
            path = os.path.join(GREY, f'{scene}.py')
        world = runpy.run_path(path, run_name='tile')['world']
        tmp = f'out/_tiles/{scene}.png'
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
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    for i, (im, title) in enumerate(tiles):
        r, c = divmod(i, COLS)
        x = MARGIN + c * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 10), title, font=font(38), fill=INK)
        sheet.paste(im, (x, y + tile_h - im.height))   # bottom-aligned: sites line up
    sheet.save('out/modular_castle_compare.png')
    print(f'wrote out/modular_castle_compare.png  {W}x{H}')


main()
