"""Palette study: the same castle front geometry in 4 material palettes.

Only materials change between variants; every block position is identical
(build_castle_front(world, palette) from castle_front.py). Each variant is
rendered from the same camera at the same fixed scale, then the four are
tiled into a 2x2 comparison sheet.

    python -m blockrender scenes/dwarven_castle/palette_study.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import World, render, iso, Style  # noqa: E402
from blockrender.render import font, BG, INK  # noqa: E402
import castle_front as CF  # noqa: E402

OUT = 'out'
SCALE = 24              # px per block for the single-variant images (same for all four)
PANEL_SCALE = 34        # px per block for the 2x2 sheet panels (same for all four)
COMPARE_W = 3000        # width of the 2x2 sheet

# Variants: (file stem, title, palette overrides on top of CF.AS_BUILT).
# A palette only lists roles it changes; everything else is as built.
VARIANTS = [
    ('palette_A_as_built', 'A  As built', {}),
    ('palette_B_recommended', 'B  Recommended', {
        'foundation': 'cobbled_deepslate',
        'wall': 'deepslate_bricks', 'cracked': 0.12,
        'structure': 'polished_deepslate',
        'corner_cap': 'chiseled_deepslate',
        'carved': 'polished_tuff',
        'arch': 'tuff_bricks', 'arch_accent': 'chiseled_tuff',
        'path': 'deepslate_tiles',
        'metal': 'gold_block',
        'cutout_stairs': 'deepslate_brick_stairs',
    }),
    ('palette_C_tuff_heavy', 'C  Tuff-heavy', {
        'foundation': 'deepslate_tiles',
        'wall': 'tuff_bricks', 'cracked': 0.0,
        'structure': 'polished_deepslate',
        'carved': 'chiseled_tuff',
        'arch': 'polished_deepslate', 'arch_accent': 'chiseled_deepslate',
        'path': 'deepslate_tiles',
        'metal': 'gold_block',
        'cutout_stairs': 'tuff_brick_stairs',
    }),
    ('palette_D_blackstone', 'D  Blackstone dark', {
        'foundation': 'cobbled_deepslate',
        'wall': 'polished_blackstone_bricks', 'cracked': 0.05,
        'structure': 'polished_deepslate',
        'carved': 'gilded_blackstone',
        'arch': 'tuff_bricks', 'arch_accent': 'chiseled_tuff',
        'path': 'deepslate_tiles',
        'metal': 'gold_block',
        'cutout_stairs': 'polished_blackstone_brick_stairs',
    }),
]

ROLE_ORDER = ['foundation', 'wall', 'structure', 'carved', 'arch', 'path', 'metal',
              'cutout_stairs']


def nice(name):
    return name.replace('_', ' ') if name else '-'


def caption(pal):
    """Two-line role list for the image caption."""
    P = {**CF.AS_BUILT, **pal}
    parts = []
    for r in ROLE_ORDER:
        if r == 'foundation':
            v = nice(P[r]) if P[r] else 'as built (wall / tiles)'
        elif r == 'wall':
            v = nice(P[r]) + (f' + {round(P["cracked"] * 100)}% cracked' if P['cracked'] else '')
        elif r == 'structure':
            v = nice(P[r]) + (f' (caps: {nice(P["corner_cap"])})' if P['corner_cap'] else '')
        elif r == 'arch':
            v = f'{nice(P["arch"])} + {nice(P["arch_accent"])}'
        else:
            v = nice(P[r])
        parts.append(f'{r.replace("_", " ")}: {v}')
    half = (len(parts) + 1) // 2
    return '   '.join(parts[:half]) + '\n' + '   '.join(parts[half:])


def compare_sheet(paths, titles, subtitles, out_path, width=COMPARE_W):
    """2x2 grid of equal-scale panel renders, each with a title and short subtitle."""
    ims = [Image.open(p).convert('RGB') for p in paths]
    gap, pad, title_h = 28, 36, 96
    panel_w = (width - 2 * pad - gap) // 2
    panel_h = max(im.height for im in ims)
    H = 2 * pad + 2 * (title_h + panel_h) + gap
    sheet = Image.new('RGB', (width, H), BG)
    d = ImageDraw.Draw(sheet)
    ft, fs = font(40), font(24, bold=False)
    for i, (im, t, sub) in enumerate(zip(ims, titles, subtitles)):
        r, c = divmod(i, 2)
        x = pad + c * (panel_w + gap)
        y = pad + r * (title_h + panel_h + gap)
        d.text((x + 8, y + 4), t, font=ft, fill=INK)
        d.text((x + 10, y + 54), sub, font=fs, fill=(80, 80, 88))
        # every panel has the same scale and canvas size, so paste 1:1 (centred)
        sheet.paste(im, (x + (panel_w - im.width) // 2, y + title_h))
        d.rectangle([x, y + title_h, x + panel_w - 1, y + title_h + panel_h - 1],
                    outline=(204, 200, 192), width=2)
    sheet.save(out_path)
    print(f'wrote {out_path}  {sheet.width}x{sheet.height}')


SUBTITLES = {
    'palette_A_as_built': 'current in-game materials',
    'palette_B_recommended': 'cobbled foundation, 12% cracked, polished tuff band, chiseled caps',
    'palette_C_tuff_heavy': 'tuff brick walls, tile foundation, polished deepslate arch',
    'palette_D_blackstone': 'polished blackstone brick walls, gilded band',
}


if __name__ == '__main__':
    cam = iso('front-left')
    panels, titles, subs = [], [], []
    tmp = f'{OUT}/.panels'
    os.makedirs(tmp, exist_ok=True)
    for stem, title, pal in VARIANTS:
        w = CF.build_castle_front(World(), pal)
        render(w, cam, f'{OUT}/{stem}.png', scale=SCALE, title=f'Palette {title}',
               note=caption(pal))
        p = f'{tmp}/{stem}.png'
        render(w, cam, p, scale=PANEL_SCALE, style=Style(margin=16))
        panels.append(p)
        titles.append(title)
        subs.append(SUBTITLES[stem])
    # same canvas for all four single images: pad to the widest, centred
    singles = [f'{OUT}/{stem}.png' for stem, _, _ in VARIANTS]
    ims = [Image.open(p).convert('RGB') for p in singles]
    W = max(im.width for im in ims)
    H = max(im.height for im in ims)
    for p, im in zip(singles, ims):
        if im.size != (W, H):
            c = Image.new('RGB', (W, H), BG)
            c.paste(im, ((W - im.width) // 2, 0))
            c.save(p)
    compare_sheet(panels, titles, subs, f'{OUT}/palette_compare.png')
