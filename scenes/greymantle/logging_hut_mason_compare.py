"""The logging hut from Python and from Mason, side by side, and a diff overlay.

    python -m blockrender scenes/greymantle/logging_hut_mason_compare.py

    out/logging_hut_mason_compare.png   the castlekit form (left) and logging_hut.mason
                                        (right), the same camera and scale, with the
                                        block-for-block result in the caption
    out/logging_hut_mason_diff.png      the Mason build with every differing cell marked:
                                        red = only in Python, magenta = differs or only
                                        in Mason (no marks when the two are identical)

Also renders the Mason file's own views (out/logging_hut_mason_*.png) and the
from-scratch market stall (out/market_stall_*.png, plus its timber variant),
so one scene makes every Mason picture on the site. Tiles go under
out/_mason_compare/ (scratch, not renders).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from PIL import Image, ImageDraw                        # noqa: E402
from blockrender import World, render, iso, L, Style    # noqa: E402
from blockrender.render import font                     # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.views import render_views        # noqa: E402
import check_mason_identity as C                        # noqa: E402
import logging_hut_site as S                            # noqa: E402

OUT = os.environ.get('OUT', 'out')
TILES = os.path.join(OUT, '_mason_compare')
SCALE = 30                  # ESTIMATE (view only): px per block, so both tiles match
YAW = 35                    # ESTIMATE (view only): as logging_hut_scene.py
GAP = 40                    # ESTIMATE (view only): px between the tiles
BG = (236, 233, 226)        # the house background
MARKET = os.path.join(HERE, 'market_stall.mason')


def compare(w0, r, stem, title_py, title_mason, subject, cam=None, scale=SCALE):
    """Render out/<stem>_compare.png (the Python world and the Mason build side
    by side, the same camera and scale, the block-for-block result in the
    caption) and out/<stem>_diff.png (the Mason build with every differing
    cell marked). Both worlds in the module frame. Returns the total diff."""
    only_py, only_mason = C.diff(w0, r.world)
    total = len(only_py) + len(only_mason)
    cam = cam or iso('back-right', yaw=YAW)
    st = Style(label_size=24)
    tiles = []
    for tag, w in (('python', w0), ('mason', r.world)):
        p = os.path.join(TILES, f'{stem}_{tag}.png')
        render(w, cam, p, scale=scale, style=st,
               title=title_py if tag == 'python' else title_mason,
               note=f'{len(w.blocks)} blocks')
        tiles.append(Image.open(p).convert('RGB'))
    hgt = max(t.height for t in tiles) + 130
    wid = sum(t.width for t in tiles) + GAP
    sheet = Image.new('RGB', (wid, hgt), BG)
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + GAP
    d = ImageDraw.Draw(sheet)
    d.text((40, hgt - 100), f'Block for block (position, block, properties): TOTAL DIFF {total} '
                            f'({len(only_py)} only in Python, {len(only_mason)} only in Mason)',
           fill=(30, 30, 30), font=font(30))
    d.text((40, hgt - 55), f'Mason sha256 {r.hash()}', fill=(70, 70, 70), font=font(22, bold=False))
    sheet.save(os.path.join(OUT, f'{stem}_compare.png'))
    # ---- diff overlay
    dw = World()
    dw.blocks = dict(r.world.blocks)
    for t in only_py:
        dw.put(t[0], t[1], t[2], 'red_concrete')
    for t in only_mason:
        dw.put(t[0], t[1], t[2], 'magenta_concrete')
    labels = []
    if total:
        x, y, z = (only_py or only_mason)[0][:3]
        labels.append(L(f'{total} differing cells (red: only Python, magenta: Mason)',
                        (x + 0.5, y + 0.5, z + 0.5), 'right'))
    render(dw, cam, os.path.join(OUT, f'{stem}_diff.png'), labels=labels, style=st,
           title=f'{subject}, Python vs Mason: {total} differing cells'
                 + (' (identical, nothing to mark)' if not total else ''),
           note=f'Mason build shown; {len(r.world.blocks)} blocks; sha256 {r.hash()[:12]}')
    return total


def main():
    os.makedirs(TILES, exist_ok=True)
    w0, info, b, own = S.build()
    r = compile_file(C.MASON)
    # the door side (front-left in Mason terms)
    compare(w0, r, 'logging_hut_mason', 'Python: castlekit form logging_hut',
            'Mason: logging_hut.mason', 'Logging hut')
    # ---- the Mason files' own views
    render_views(r, out=OUT)
    for variant in (None, 'timber'):
        render_views(compile_file(MARKET, variant=variant), out=OUT)


if __name__ == '__main__':
    main()
