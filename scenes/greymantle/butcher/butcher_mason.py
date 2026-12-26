"""The butcher written in Mason (butcher.mason), beside the Python one.

    python -m blockrender scenes/greymantle/butcher/butcher_mason.py

writes out/butcher_mason_iso.png, _rear.png and _front.png, each label
quoting the line of butcher.mason it shows, and out/butcher_mason_compare.png:
the Python butcher (butcher_kit.build(), with its shop front, hoist and
walled back yard) on the left and the Mason one on the right, each on its
own 16 x 16 plot, same camera. Every dimension is in butcher.mason; the
Python butcher is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import butcher_kit as K                                  # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'butcher.mason')
PAIR_GAP = 6                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    """The shop's lines on the left, the smokehouse's on the right."""
    x, r, o = b.box, b.roof, b.others['smokehouse']
    s, c = o.box, o.chimney
    fx, _, fz = b.door.at['front']
    up = x.storey_base(1)
    front = view == 'front'
    out = [
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 2.5, r.ridge_y - 1.5, x.z0), side='left'),
        L(said(b, 'walls'), (x.x0 + 0.5, up - 0.5, x.z0), side='left'),
        L(said(b, 'box'), (x.x0 + 1.5, x.base + 2.5, x.z0), side='left'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='left'),
        L(said(b, 'yard'), (fx + 0.5, -0.5 if front else 0, 1.5 if not front else 0), side='left'),
        L(said(o, 'roof') + f'  (ridge at y = {o.roof.ridge_y})', (s.x1 - 0.5, o.roof.ridge_y - 1, s.z0 + 2.5)
          if not front else (s.x1 - 1.5, o.roof.ridge_y - 0.5, s.z0), side='right'),
        L(said(o, 'box'), (s.x1 - 1.5, s.base + 4.5, s.z0), side='right'),
        L(said(o, 'at'), (s.x0 + 0.5, s.base + 5.5, s.z0), side='right'),
        L(said(o, 'walls'), (s.x1 - 0.5, s.base + 1.5, s.z0), side='right'),
        L(said(o, 'chimney') + f'  (top at y = {c.top})', (c.x + 1, c.top - 0.5, c.z + 0.5), side='right'),
    ]
    if front:                                         # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def rear_labels(b):
    """From behind: the cellar's line is not seen; the smokehouse's back door and the stack."""
    x, o = b.box, b.others['smokehouse']
    s = o.box
    bx, by, bz = o.door.at['back']
    return [L(said(o, 'door') + '  (the back one; the left one opens into the shop)', (bx + 0.5, by + 1, bz + 1),
              side='right'),
            L(said(b, 'windows'), (x.x0 + 0.5, x.storey_base(1) + 1.5, x.z1 + 1), side='left'),
            L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (x.x0, -1.5, x.z1 + 1), side='left'),
            L(said(o, 'chimney'), (s.x1 + 1.5, s.top - 1, o.chimney.z + 1.5), side='right')]


def compare(b):
    w, dx = World(), K.PLOT + PAIR_GAP
    for (x, y, z), blk in K.build()[0].items():
        if y >= K.GROUND - 1:                         # above the pad, y 0 the walking level
            w.put(x, y - K.GROUND, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: butcher_kit.py (shop front, hoist, back yard)', (K.RIDGE_X + 0.5, K.RIDGE_Y - K.GROUND + 0.5, K.Z0 + 3), side='left'),
            L('Mason: butcher.mason', (x.x1 + dx + 4.5, b.others['smokehouse'].roof.ridge_y, x.z0 + 3),
              side='right')]
    render(w, iso('front-right'), 'out/butcher_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Butcher: the Python butcher and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Butcher in Mason (butcher.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-right'), 'out/butcher_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(rear_labels(b))
    render(b.world, iso('back-left'), 'out/butcher_mason_rear.png', style=Style(ao=0.3),
           title=f'{title}: from behind', labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/butcher_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
