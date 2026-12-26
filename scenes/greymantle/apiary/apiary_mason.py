"""The apiary written in Mason (apiary.mason), beside the Python one.

    python -m blockrender scenes/greymantle/apiary/apiary_mason.py

writes out/apiary_mason_iso.png and _front.png, each label quoting the line
of apiary.mason it shows, and out/apiary_mason_compare.png: the Python
apiary (apiary.build(), with its hives, campfires, flowers and the
lean-to's fittings, no bees) on the left and the Mason one on the right,
each on its own 16 x 16 plot, same camera. Every dimension is in
apiary.mason; the Python apiary is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import apiary as K                                       # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'apiary.mason')
PAIR_GAP = 6                 # ESTIMATE (view only): blocks between the two plots
ISO_SCALE = 44               # ESTIMATE (view only): px per block in the isometric view


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, yd = b.box, b.roof, b.yard
    o = b.others['lean-to']
    s = o.box
    gx, gz = yd.gap[0]
    out = [
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 2.5, r.ridge_y - 0.5, x.z0 + 1.5), side='right'),
        L(said(b, 'box') + f'  (beam ring at y = {x.top})', (x.x1 + 0.5, x.top + 0.5, x.z0), side='right'),
        L(said(b, 'walls') + '  (four dark oak posts and the beam ring)', (x.x1 + 0.5, 1.5, x.z0), side='right'),
        L(said(b, 'theme'), (x.x0 + 0.5, 1.5, x.z0) if view == 'iso' else (x.x1 + 0.5, 0.5, x.z0), side='right'),
        L(said(b, 'yard'), (gx + 3.5, 0.5, gz) if view == 'iso' else (gx + 2.5, 0.5, gz), side='right'),
        L(said(o, 'box') + f'  (back wall to y = {s.top})', (s.x0 + 0.5, s.top + 0.5, s.z1 + 1)
          if view == 'iso' else (s.x0 + 0.5, s.top, s.z0), side='left'),
        L(said(o, 'walls'), (s.x0 + 2.5, 1.5, s.z0), side='left'),
        L(said(o, 'roof') + f'  (y = {o.roof.ridge_y} at the front)', (s.x0 + 1.5, o.roof.ridge_y + 0.5, s.z0 + 0.5),
          side='left'),
        L(said(o, 'at') + '  (the fence meets its front corners)', (s.x1 + 0.5, 0.5, s.z0), side='left'),
    ]
    if view != 'iso':                                 # the lean-to's corner is behind the fence from the front
        out = [lb for lb in out if not lb.text.startswith('lean-to at')]
    if view != 'iso':                                 # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def compare(b):
    w, dx = World(), K.PLOT + PAIR_GAP
    for (x, y, z), blk in K.build(with_bees=False)[0].items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: apiary.py (hives on campfires, flowers, the lean-to\'s fittings)',
              (x.x0 + 0.5, b.roof.ridge_y, x.z0 + 2.5), side='left'),
            L('Mason: apiary.mason', (x.x1 + dx + 0.5, b.roof.ridge_y, x.z0 + 2.5), side='right')]
    render(w, iso('front-left'), 'out/apiary_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Apiary: the Python apiary and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Apiary in Mason (apiary.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/apiary_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab), scale=ISO_SCALE)
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/apiary_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
