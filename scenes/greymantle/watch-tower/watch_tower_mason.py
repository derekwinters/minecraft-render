"""The watch tower written in Mason (watch_tower.mason), beside the Python one.

    python -m blockrender scenes/greymantle/watch-tower/watch_tower_mason.py

writes out/watch_tower_mason_iso.png and _front.png, each label quoting the
line of watch_tower.mason it shows, and out/watch_tower_mason_compare.png:
the Python watch tower (watch_tower.build(), with its lookout, roof on posts
and well) on the left and the Mason one on the right, each on its own
16 x 16 plot, same camera. Every dimension is in watch_tower.mason; the
Python watch tower is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import watch_tower as K                                  # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'watch_tower.mason')
PAIR_GAP = 6                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, yd = b.box, b.roof, b.yard
    fx, _, fz = b.door.at['front']
    iso_view = view == 'iso'
    ux, uy, uz = min(q for q in b.windows.cells if q[2] == x.z0 and q[1] > x.base + 1)   # an upper front slit
    lx, ly, lz = (yd.lane, 1, x.z0 + 2)                                               # the yard wall's left side
    out = [
        L(said(b, 'roof') + f'  (deck at y = {r.ridge_y})', (x.x0 + 0.5, r.ridge_y + 0.5, x.z0), side='left'),
        L(said(b, 'storeys') + f'  (floors at y = 0, {x.storey_base(1)}, {x.storey_base(2)})',
          (x.x0 + 0.5, x.storey_base(1) + 2.5, x.z0), side='left'),
        L(said(b, 'windows'), (ux + 0.5, uy + 1.5, uz), side='left'),
        L(said(b, 'yard') + f'  (wall to y = {yd.tall - 1})', (lx + 0.5, ly + 0.5, lz) if iso_view else
          (lx + 0.5, ly + 0.5, 0), side='left'),
        L(said(b, 'box'), (x.x1 + 0.5, x.base + 4.5, x.z0) if iso_view else (x.x1 - 0.5, x.base + 4.5, x.z0),
          side='right'),
        L(said(b, 'theme'), (x.x1 - 0.5, x.storey_base(2) - 1.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L('Gate: where the path comes in', (yd.gap[1][0] + 0.5, 0.5, 0), side='right'),
    ]
    o = b.others['shed']                              # the shed: its posts, then its roof
    s = o.box
    out += [L(said(o, 'walls') + f'  (posts and beams, {o.box.height} tall)', (s.x1 + 0.5, 1.5, s.z0), side='left'),
            L(said(o, 'box'), (s.x0 + 2, s.top + 0.5, s.z0), side='left'),
            L(said(o, 'roof') + f'  (y = {s.top + 1} to {o.roof.ridge_y})', (s.x0 + 2.5, s.top + 1.5, s.z0 + 1),
              side='left')]
    k = b.others['lookout']                           # the lookout on the deck: its posts, then its roof
    t = k.box
    out = [L(said(k, 'roof') + f'  (y = {t.top + 1} to {k.roof.ridge_y})', (t.x0 + 3.5, t.top + 2.5, t.z0 + 1.5),
             side='right'),
           L(said(k, 'box'), (t.x1 + 0.5, t.top - 0.5, t.z0), side='right'),
           L(said(k, 'at') + f'  (on the deck at y = {t.base})', (t.x1 + 0.5, t.base + 1.5, t.z0), side='right'),
           L(said(k, 'walls') + '  (four posts)', (t.x0 + 0.5, t.top - 1.5, t.z0), side='left')] + out
    if not iso_view:                                  # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def compare(b):
    w, dx = World(), K.PLOT + PAIR_GAP
    for (x, y, z), blk in K.build(context=False)[0].items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: watch_tower.py (corbelled lookout, bell, well)',
              (x.x0 + 0.5, 24, x.z0), side='left'),
            L('Mason: watch_tower.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 3, x.z0), side='right')]
    render(w, iso('front-left'), 'out/watch_tower_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Watch tower: the Python watch tower and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Watch tower in Mason (watch_tower.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/watch_tower_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/watch_tower_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
