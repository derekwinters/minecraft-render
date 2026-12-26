"""The apothecary written in Mason (apothecary.mason), beside the Python one.

    python -m blockrender scenes/greymantle/apothecary/apothecary_mason.py

writes out/apothecary_mason_iso.png, each label quoting the line of
apothecary.mason it shows, and out/apothecary_mason_compare.png: the
Python apothecary (apothecary_kit.py) on the left and the Mason one on
the right, each on its own 16 x 16 plot, same camera. Every dimension is
in apothecary.mason; the Python apothecary is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(STYLE)))

import apothecary_kit as K                               # noqa: E402
from blockrender import L, Style, iso, render           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'apothecary.mason')
PLOT = K.PLOT                # the apothecary's plot, 16 x 16 (USER)
GROUND = K.GROUND            # the Python's walking level, Y 93: Mason's y 0
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word, title=''):
    """The file's line for `word` (of the building called `title`), word for word."""
    o = b.others[title] if title else b
    return f"{o.words.get(word, word)}: {o.said[word]}"


def python_apothecary():
    """The Python apothecary on its plot, its walking level moved to y 0."""
    w = World()
    for (x, y, z), blk in K.build()[0].items():
        w.put(x, y - GROUND, z, blk.name, **blk.props)
    return w


def labels(b):
    x, k = b.box, b.others['kiln']
    kx = k.box
    return [L(said(b, 'roof', 'kiln') + f'  (point at y = {k.roof.ridge_y})', (kx.x0 + 3.5, k.roof.ridge_y - 3, kx.z0 + 3.5),
              side='left'),
            L(said(b, 'box', 'kiln'), (kx.x0, kx.storey_base(1) + 2.5, kx.z0 + 3.5), side='left'),
            L(said(b, 'plan', 'kiln'), (kx.x0 + 1.5, kx.storey_base(1) + 3.5, kx.z0 + 1), side='left'),
            L(said(b, 'walls', 'kiln'), (kx.x0 + 0.5, kx.top + 0.5, kx.z0 + 2), side='left'),
            L(said(b, 'roof') + f'  (ridge at y = {b.roof.ridge_y})', (x.x0 + 3.5, b.roof.ridge_y + 1, x.z0 + 2.5), side='left'),
            L(said(b, 'corners'), (x.x0 + 0.5, x.base + 2.5, x.z0), side='left'),
            L(said(b, 'box'), (x.x0 + 2.5, x.base + 3.5, x.z0), side='right'),
            L(said(b, 'windows'), (x.x0 + 1.5, x.base + 1.5, x.z0), side='right'),
            L(said(b, 'door'), (x.x0 + 3.5, x.base + 1, x.z0), side='right'),
            L(said(b, 'theme') + '  (weathered stone, cobblestone foot, dark oak door)', (x.x0 + 5.5, x.base + 0.5, x.z0),
              side='right'),
            L(said(b, 'yard'), (PLOT - 1, 0, 1), side='right')]


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_apothecary().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: apothecary_kit.py (hood, still, garden, stair, rooms)', (x.x0, x.base + 2.5, x.z0 + 2.5),
                   side='left'),
                 L('Mason: apothecary.mason', (12 + dx + 0.5, 6, 10.5), side='right')])
    render(w, iso('front-left'), 'out/apothecary_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Apothecary: the Python apothecary and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    render(b.world, iso('front-left'), 'out/apothecary_mason_iso.png', style=Style(ao=0.3),
           title='Apothecary in Mason (apothecary.mason)', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
