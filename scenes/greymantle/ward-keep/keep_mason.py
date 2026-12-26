"""The ward keep written in Mason (keep.mason), beside the Python one.

    python -m blockrender scenes/greymantle/ward-keep/keep_mason.py

writes out/keep_mason_iso.png and _front.png, each label quoting the line of
keep.mason it shows, and out/keep_mason_compare.png: the Python keep
(keep_concept.py, with its spire, gatehouse, pilasters and Gothic windows) on
the left and the Mason one on the right, each on its own 32 x 32 plot, same
camera. Every dimension is in keep.mason; the Python keep is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keep_concept as K                                 # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'keep.mason')
PAIR_GAP = 16                # ESTIMATE (view only): blocks between the two plots (the towers are tall)


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r = b.box, b.roof
    fx, _, fz = b.door.at['front']
    t1, t2 = x.storey_box(2), x.storey_box(4)
    side = (lambda q: q[0] == x.x0) if view == 'iso' else (lambda q: q[2] == x.z0)   # the left wall's, or the front's
    wx, wy, wz = min(q for q in b.windows.cells if side(q) and q[1] == x.base + 1)
    out = [
        L(said(b, 'roof') + f'  (slabs at y = {r.ridge_y})', (t2.x0, r.ridge_y + 1.5, t2.z0), side='left'),
        L(said(b, 'storeys') + f'  (tiers from y = 0, {x.storey_base(2)}, {x.storey_base(4)})',
          (t1.x0 + 0.5, x.storey_base(2) + 3.5, t1.z0), side='left'),
        L(f'The walk on the deck: parapet y = {x.storey_base(2)}, merlons y = {x.storey_base(2) + 1}',
          (x.x0 + 0.5, x.storey_base(2) + 1.5, x.z0), side='left'),
        L(said(b, 'windows'), (wx, wy + 3.5, wz + 1) if view == 'iso' else (wx + 1, wy + 3.5, wz), side='left'),
        L(said(b, 'box') + f'  (the base, walls to y = {x.storey_base(1) + x.height - 1})',
          (x.x1 - 2.5, x.storey_base(1) + 5.5, x.z0), side='right'),
        L(said(b, 'theme'), (x.x1 - 8.5, x.base + 4.5, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 1, x.base + 6.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
    ]
    if view == 'front':                               # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def canvas(labs):
    """The image's long side: room for both label columns and the keep between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(2000, 18 * sum(widest))


def compare(b):
    w, dx = World(), K.PLOT + PAIR_GAP
    for (x, y, z), blk in K.build(context=False)[0].items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: keep_concept.py (spire, gatehouse, pilasters, Gothic windows)',
              (x.x0 + 1, 40, x.z0 + 2), side='left'),
            L('Mason: keep.mason', (x.x0 + dx + 3, b.roof.ridge_y, x.z0 + 4), side='right')]
    render(w, iso('front-left'), 'out/keep_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Ward keep: the Python keep and the same tiers in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Ward keep in Mason (keep.mason)'
    lab = labels(b, 'iso')
    render(b.world, iso('front-left'), 'out/keep_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = labels(b, 'front')
    render(b.world, ortho('front'), 'out/keep_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
