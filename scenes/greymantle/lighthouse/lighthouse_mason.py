"""The lighthouse written in Mason (lighthouse.mason), beside the Python one.

    python -m blockrender scenes/greymantle/lighthouse/lighthouse_mason.py

writes out/lighthouse_mason_iso.png, each label quoting the line of
lighthouse.mason it shows, and out/lighthouse_mason_compare.png: the
Python lighthouse (lighthouse_kit.py, the base design) on the left and
the Mason one on the right, each cut to the same 32 x 16 clifftop, same
camera. Every dimension is in lighthouse.mason; the Python lighthouse is
not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

import lighthouse_kit as K                               # noqa: E402
from blockrender import L, Style, iso, render           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'lighthouse.mason')
SHIFT = (8, -K.TOP, 15)      # COUNT: the Python's (x, y, z) to the Mason site's: TX, TZ to x 8, z 8, TOP to y 0
SITE = (32, 16)              # COUNT: the site's 2 x 1 chunks, as lighthouse.mason's `site`
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two clifftops


def said(b, word, name=None):
    """The file's line for `word` (of building `name`), word for word, as a label's text."""
    src = b.others[name] if name else b
    return f"{src.words.get(word, word)}: {src.said[word]}"


def python_lighthouse():
    """The Python lighthouse's clifftop cut to the Mason site, its walking level y 0."""
    w, _ = K.build()
    sx, sy, sz = SHIFT
    out = World()
    for (x, y, z), blk in w.items():
        mx, my, mz = x + sx, y + sy, z + sz
        if 0 <= mx < SITE[0] and 0 <= mz < SITE[1] and my >= -1:
            out.put(mx, my, mz, blk.name, **blk.props)
    return out


def labels(b):
    x, r = b.box, b.roof
    lan, cot = b.others['lantern'], b.others['cottage']
    mx = x.x0 + x.width // 2
    return [L(said(b, 'roof', 'lantern') + f'  (point at y = {lan.roof.ridge_y})',
              (mx + 0.5, lan.roof.ridge_y - 1, x.z0 + 3), side='left'),
            L(said(b, 'box', 'lantern'), (mx - 1.5, lan.box.base + 2.5, lan.box.z0 + 1), side='left'),
            L(said(b, 'roof') + f'  (y = {r.ridge_y})', (x.x0 + 1.5, r.ridge_y + 0.5, x.z0 + 1.5), side='left'),
            L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x0 + 1, x.storey_base(3) + 7.5, x.z0 + 3.5), side='left'),
            L(said(b, 'storeys'), (x.x0 + 1, x.storey_base(3) + 0.5, x.z0 + 2), side='left'),
            L(said(b, 'plan'), (x.x0, x.storey_base(1) + 2.5, x.z0 + 3.5), side='left'),
            L(said(b, 'windows'), (mx + 0.5, x.storey_base(2) + 2, x.z0), side='right'),
            L(said(b, 'stairs') + f'  ({len(b.stairs.cells)} stairs, shown in the step 89b render)',
              (mx + 0.5, x.storey_base(1) + 1, x.z0), side='right'),
            L(said(b, 'roof', 'cottage'), (cot.box.x1 - 0.5, cot.roof.ridge_y + 0.5, cot.box.z0 + 2.5), side='right'),
            L(said(b, 'box', 'cottage'), (cot.box.x1 + 0.5, cot.box.base + 1.5, cot.box.z0 + 2.5), side='right'),
            L(said(b, 'theme') + '  (weathered stone, cobblestone foot)', (mx + 0.5, x.base + 0.5, x.z0), side='right')]


def compare(b):
    w, dx = World(), SITE[0] + PAIR_GAP
    for (x, y, z), blk in python_lighthouse().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: lighthouse_kit.py (skirt, bands, lamp, rooms)',
                   (x.x0, 20.5, x.z0 + 3.5), side='left'),
                 L('Mason: lighthouse.mason', (x.x1 + dx + 0.5, 20.5, x.z0 + 3.5), side='right')])
    render(w, iso('front-left'), 'out/lighthouse_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Lighthouse: the Python lighthouse and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    render(b.world, iso('front-left'), 'out/lighthouse_mason_iso.png', style=Style(ao=0.3),
           title='Lighthouse in Mason (lighthouse.mason)', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
