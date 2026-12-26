"""The windmill's body written in Mason (windmill.mason), beside the Python one.

    python -m blockrender scenes/greymantle/windmill/windmill_mason.py

writes out/windmill_mason_iso.png, each label quoting the line of
windmill.mason it shows, and out/windmill_mason_compare.png: the Python
windmill (windmill_kit.py) on the left and the Mason body on the right,
each on its own 16 x 16 plot, same camera. Every dimension is in
windmill.mason; the Python windmill is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

import windmill_kit as K                                 # noqa: E402
from blockrender import L, Style, iso, render           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'windmill.mason')
G = K.GROUND                 # COUNT: the Python's walking level Y 93 is Mason's y 0
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word, name=None):
    """The file's line for `word` (of building `name`), word for word, as a label's text."""
    src = b.others[name] if name else b
    return f"{src.words.get(word, word)}: {src.said[word]}"


def python_windmill(sails=True):
    """The Python windmill on its plot, its walking level y 0; without
    `sails`, its sails, hub and windshaft left out (the body Mason writes)."""
    w, _ = K.build()
    out = World()
    for (x, y, z), blk in w.items():
        if y - G < -1:
            continue
        if not sails and z < K.CAP[2] and y >= K.COURSE:   # the sail plane, in front of the cap
            continue
        out.put(x, y - G, z, blk.name, **blk.props)
    return out


def labels(b):
    x, cap = b.box, b.others['cap']
    mx = x.x0 + x.width // 2
    return [L(said(b, 'roof', 'cap') + f'  (ridge at y = {cap.roof.ridge_y})',
              (mx + 0.5, cap.roof.ridge_y, cap.box.z0 + 2.5), side='left'),
            L(said(b, 'box', 'cap'), (cap.box.x0, cap.box.base + 1.5, cap.box.z0 + 1.5), side='left'),
            L(said(b, 'roof') + f'  (deck at y = {x.top})', (x.x0 + 2, x.top + 0.5, x.z0 + 2.5), side='left'),
            L(said(b, 'storeys'), (x.x0 + 1, x.storey_base(2) + 1.5, x.z0 + 3.5), side='left'),
            L(said(b, 'box'), (x.x0, x.base + 2.5, x.z0 + 4.5), side='left'),
            L(said(b, 'plan'), (x.x0 + 0.5, x.base + 1.5, x.z0 + 2.5), side='left'),
            L(said(b, 'walls'), (x.x1, x.storey_base(1) + 1.5, x.z0 + 3.5), side='right'),
            L(said(b, 'floor'), (x.x1 - 1, x.top - 0.5, x.z0 + 4.5), side='right'),
            L(said(b, 'windows'), (mx + 0.5, x.storey_base(1) + 2, x.z0 + 1), side='right'),
            L(said(b, 'door'), (mx + 0.5, x.base + 1, x.z0), side='right'),
            L(said(b, 'raised'), (mx + 2.5, x.base - 0.5, x.z0 + 1), side='right')]


def compare(b):
    w, dx = World(), K.SITE_X + PAIR_GAP
    for (x, y, z), blk in python_windmill().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: windmill_kit.py (sails, skirt, band, curb, machinery)', (x.x0, 10.5, x.z0 + 4.5),
                   side='left'),
                 L('Mason: windmill.mason (the body)', (x.x1 + dx + 0.5, 10.5, x.z0 + 4.5), side='right')])
    render(w, iso('front-left'), 'out/windmill_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Windmill: the Python windmill and its body in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    render(b.world, iso('front-left'), 'out/windmill_mason_iso.png', style=Style(ao=0.3),
           title='Windmill body in Mason (windmill.mason)', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
