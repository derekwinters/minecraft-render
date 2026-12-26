"""The small bank written in Mason (bank_small.mason), beside the Python one.

    python -m blockrender scenes/greymantle/bank/bank_small_mason.py

writes out/bank_small_mason_iso.png and _front.png, each label quoting the
line of bank_small.mason it shows, and out/bank_small_mason_compare.png:
the Python small bank (bank_small_kit.py: its portico, bands, quoins,
vault and rooms) on the left and the Mason one on the right, each on its
own 16 x 16 plot, same camera. Every dimension is in bank_small.mason;
the Python small bank is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)
sys.path.insert(0, HERE)

import bank_small_kit as K                               # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'bank_small.mason')
PLOT = K.PLOT                # the small bank's plot, 16 x 16 (USER)
GROUND = K.GROUND            # the Python's walking level, Y 93: Mason's y 0
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, t = b.box, b.roof, b.tower
    fl, fr = t.boxes[0], t.boxes[1]
    fx, _, fz = b.door.at['front']
    out = [
        L(said(b, 'tower') + f'  (walls to y = {fl.top}, merlons at y = {t.roof_y})',
          (fl.x0 + 0.5, fl.top - 1.5, fl.z0), side='left'),
        L(said(b, 'roof') + f'  (deck at y = {r.ridge_y})', ((x.x0 + x.x1 + 1) / 2, r.ridge_y + 1, x.z0), side='left'),
        L(said(b, 'storeys'), (x.x0 + 3.5, x.storey_base(2) + 1.5, x.z0), side='left'),
        L(said(b, 'theme') + '  (weathered stone, dark oak door)', (x.x0 + 2.5, x.base + 3.5, x.z0), side='left'),
        L(said(b, 'raised'), (x.x0 + 2.5, x.base - 0.5, x.z0), side='left'),
        L(said(b, 'floor'), (x.x1 - 1.5, x.storey_base(1) - 0.5, x.z0), side='right'),
        L(said(b, 'windows'), (x.x0, x.base + 2.5, (x.z0 + x.z1 + 1) / 2) if view == 'iso' else
          ((x.x0 + x.x1 + 1) / 2, x.storey_base(1) + 1.5, x.z0), side='left'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 2.5, x.storey_base(2) + 3.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
        L(said(b, 'yard'), (PLOT - 1, 0, 1), side='right'),
    ]
    if view != 'iso':                                 # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out if 'yard' not in lb.text]
    return out


def python_bank():
    """The Python small bank on its plot, its walking level moved to y 0."""
    pw, w = K.build()[0], World()
    for (x, y, z), blk in pw.items():
        w.put(x, y - GROUND, z, blk.name, **blk.props)
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_bank().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x, bl = b.box, b.tower.boxes[2]                   # the back left tower: the Python one stands there too,
    labs = wrap([L('Python: bank_small_kit.py (portico, bands, quoins, vault, rooms)',   # the leftmost in the view
                   (bl.x0, bl.top - 1.5, (bl.z0 + bl.z1 + 1) / 2), side='left'),   # its left face, near the top
                 L('Mason: bank_small.mason', (x.x1 + dx + 0.5, b.tower.roof_y + 2, x.z0 + 5.5), side='right')])
    render(w, iso('front-left'), 'out/bank_small_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Small bank: the Python small bank and the same massing in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Small bank in Mason (bank_small.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/bank_small_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/bank_small_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
