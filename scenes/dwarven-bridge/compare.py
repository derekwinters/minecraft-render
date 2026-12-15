"""Parapet comparison of the long dwarven bridge: merlons vs the wall railing.

The long span (over water, flat deck) is rendered three times at one scale
from the same camera, without labels, and Pillow stacks the tiles with a
title each: the merlon parapet (default), the wall railing (parapet='railing',
the chosen RAIL_CURB = 0) and the railing on a one-row curb (RAIL_CURB = 1,
the alternative that was tried). Run:

    python -m blockrender scenes/dwarven-bridge/compare.py

Writes out/dwarven_bridge_parapet_compare.png.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                   # noqa: E402
from blockrender import render, iso                 # noqa: E402
from blockrender.render import BG, INK, font         # noqa: E402

TILE_SCALE = 26          # ESTIMATE (view only): px per block, a little larger than the long iso renders
ISO_YAW = 32             # ESTIMATE (view only): the long iso renders' camera
CROP_PAD = 24            # ESTIMATE (view only): px kept around the bridge when trimming a tile
TITLE_H = 104
GAP = 28
MARGIN = 40
HEADER = f'Dwarven bridge, long span ({B.LONG_SPAN}): parapet options'

TILES = [
    ('merlon', 0, "Merlon parapet (default)",
     "solid deepslate brick row, merlon every other block"),
    ('railing', 0, "Wall railing (parapet='railing', chosen)",
     "deepslate brick wall straight on the deck ledge, tuff brick wall posts at arch ends and crowns"),
    ('railing', 1, "Alternative: railing on a curb (RAIL_CURB = 1)",
     "the same railing on one row of deepslate bricks"),
]


def trim(im):
    """Crop the tile to its content (the render's background is BG)."""
    bg = Image.new('RGB', im.size, BG)
    box = ImageChops.difference(im, bg).getbbox()
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - CROP_PAD), max(0, y0 - CROP_PAD),
                    min(im.width, x1 + CROP_PAD), min(im.height, y1 + CROP_PAD)))


def main():
    os.makedirs('out/_tiles', exist_ok=True)
    tiles = []
    curb = B.RAIL_CURB
    for i, (parapet, rail_curb, title, detail) in enumerate(TILES):
        B.RAIL_CURB = rail_curb if parapet == 'railing' else curb
        w, _ = B.build_bridge(B.LONG_SPAN, ground='water', parapet=parapet)
        tmp = f'out/_tiles/dwarven_bridge_parapet_{i}.png'
        render(w, iso('front-left', yaw=ISO_YAW), tmp, scale=TILE_SCALE)
        tiles.append((trim(Image.open(tmp).convert('RGB')), title, detail))
    B.RAIL_CURB = curb
    tile_w = max(t.width for t, _, _ in tiles)
    head_h = 80
    W = 2 * MARGIN + tile_w
    H = 2 * MARGIN + head_h + sum(t.height + TITLE_H for t, _, _ in tiles) + (len(tiles) - 1) * GAP
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    y = MARGIN + head_h
    for im, title, detail in tiles:
        th = im.height + TITLE_H
        d.rounded_rectangle((MARGIN - 6, y - 6, MARGIN + tile_w + 6, y + th + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((MARGIN + 14, y + 10), title, font=font(38), fill=INK)
        d.text((MARGIN + 14, y + 58), detail, font=font(28), fill=INK)
        sheet.paste(im, (MARGIN + (tile_w - im.width) // 2, y + TITLE_H))
        y += th + GAP
    sheet.save('out/dwarven_bridge_parapet_compare.png')
    print(f'wrote out/dwarven_bridge_parapet_compare.png  {W}x{H}')


main()
