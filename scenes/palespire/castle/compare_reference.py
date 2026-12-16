"""Palespire castle next to its reference picture (a helper, not a site scene).

The reference picture is the user's and is not in the repo, so this script is
not listed in style.toml and CI never runs it. Run it by hand from the repo
root when the reference is at REFERENCE:

    PALESPIRE_COMPARE_OUT=DIR python -m blockrender scenes/palespire/castle/compare_reference.py

It renders the castle without labels from a camera close to the reference's
(front-left, turned toward the front, low), trims both pictures, scales them to
one height and writes DIR/palespire_compare_reference.png (DIR defaults to
out/_compare, which the docs site ignores). If the reference is
missing it says so and exits cleanly.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle as C                                    # noqa: E402
from blockrender import render, iso                   # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

REFERENCE = '/mnt/project-files/palespire/reference/reference.png'   # the user's picture (not committed)
CAM_YAW = 40             # ESTIMATE (view only): the reference sees the front a little wider than the side
CAM_PITCH = 8            # ESTIMATE (view only): the reference is taken from near the ground
TILE_SCALE = 30          # px per block of the render before scaling
PANEL_H = 1500           # px: both pictures are scaled to this height
GAP = 40
MARGIN = 48
TITLE_H = 120


def trim(im, bg):
    box = ImageChops.difference(im.convert('RGB'), Image.new('RGB', im.size, bg)).getbbox()
    return im.crop(box) if box else im


def main(out_dir='out/_compare'):
    if not os.path.exists(REFERENCE):
        print(f'reference not found at {REFERENCE}; nothing to compare')
        return 0
    os.makedirs(out_dir, exist_ok=True)
    w, info = C.build_castle('pale', with_ground=False)
    tile = os.path.join(out_dir, '_palespire_compare_tile.png')
    render(w, iso('front-left', yaw=CAM_YAW, pitch=CAM_PITCH), tile, scale=TILE_SCALE)
    ren = trim(Image.open(tile).convert('RGB'), BG)
    os.remove(tile)
    ref = Image.open(REFERENCE).convert('RGB')
    ref = ref.crop((0, 120, ref.width, 760))          # the castle and a little sky and grass
    panels = []
    for im in (ref, ren):
        k = PANEL_H / im.height
        panels.append(im.resize((round(im.width * k), PANEL_H), Image.LANCZOS))
    W = sum(p.width for p in panels) + GAP + 2 * MARGIN
    H = PANEL_H + TITLE_H + MARGIN + 70
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, 30), 'Palespire: the reference picture and the render', fill=INK, font=font(40))
    x = MARGIN
    caps = ['Reference (perspective, low evening sun)',
            f'Render: front-left, yaw {CAM_YAW}, pitch {CAM_PITCH} (axonometric, no perspective)']
    for p, cap in zip(panels, caps):
        sheet.paste(p, (x, TITLE_H))
        d.text((x, TITLE_H + PANEL_H + 18), cap, fill=INK, font=font(26, bold=False))
        x += p.width + GAP
    path = os.path.join(out_dir, 'palespire_compare_reference.png')
    sheet.save(path)
    print(f'wrote {path}  {sheet.width}x{sheet.height}')
    return 0


if __name__ == '__main__':
    main(os.environ.get('PALESPIRE_COMPARE_OUT', 'out/_compare'))
