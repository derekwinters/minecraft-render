"""The Nether portal hall written in Mason (nether_portal.mason), beside the Python one.

    python -m blockrender scenes/greymantle/nether-portal/nether_portal_mason.py

writes out/nether_portal_mason_iso.png, _rear.png and _front.png, each
label quoting the line of nether_portal.mason it shows, and
out/nether_portal_mason_compare.png: the Python hall (nether_portal_kit.build(),
with its portal, buttresses, hood and vault fit-out) on the left and the
Mason one on the right, each on its own 16 x 16 plot, same camera. Every
dimension is in nether_portal.mason; the Python hall is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import nether_portal_kit as K                            # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'nether_portal.mason')
PLOT = 16                    # the Python hall's plot (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, wg = b.box, b.roof, b.wing
    wb = wg.box
    fx, _, fz = b.door.at['front']
    wx, wy, wz = min(q for q in b.windows.cells if q[2] == x.z0)
    front = view == 'front'
    out = [
        L(said(b, 'wing') + f'  (walls to y = {wb.top}, ridge at y = {wg.roof_y})',
          ((wb.x0 + wb.x1 + 1) / 2, wg.roof_y - 1.5, wb.z0 + (0 if front else 1.5)), side='right'),
        L(said(b, 'roof') + f'  (hall ridge at y = {r.ridge_y})', (x.x1 - 1.5, r.ridge_y - 1, x.z0 + 1.5)
          if not front else (x.x1 - 0.5, r.ridge_y - 2, x.z0), side='right'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.base + 4.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L(said(b, 'theme') + '  (weathered stone, cobblestone foot, slate)', (x.x0 + 1.5, x.base + 4.5, x.z0), side='left'),
        L(said(b, 'corners'), (x.x0, x.base + 3.5, x.z0), side='left'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='left'),
        L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (8, x.cellar_floor + 2.5, 0), side='left'),
        L(said(b, 'yard'), (fx + 0.5, -0.5 if front else -1, 1 if not front else 0), side='left'),
    ]
    if front:                                         # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def rear_labels(b):
    x, wg = b.box, b.wing
    wb = wg.box
    return [L(said(b, 'wing') + f'  ({wg.deep} out behind the hall)', ((wb.x0 + wb.x1 + 1) / 2, wb.base + 4, wb.z1 + 1),
              side='right'),
            L(f'Its back gable, ridge at y = {wg.roof_y}', ((wb.x0 + wb.x1 + 1) / 2, wg.roof_y - 1.5, wb.z1 + 1),
              side='right'),
            L(f'Hall roof: ridge at y = {b.roof.ridge_y}, its back eave beside the bay',
              (x.x1 + 0.5, x.top + 0.5, x.z1 + 1.5), side='left'),
            L(said(b, 'corners'), (x.x1 + 1, x.base + 3.5, x.z1 + 1), side='left')]


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in K.build(context=False)[0].items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: nether_portal_kit (portal, buttresses, hood, gable windows, vault fit-out)',
              (x.x0 + 0.5, b.wing.roof_y + 1, x.z0 + 5.5), side='left'),
            L('Mason: nether_portal.mason', (x.x1 + dx + 0.5, b.wing.roof_y + 1, x.z0 + 5.5), side='right')]
    labs = wrap(labs)
    render(w, iso('front-left'), 'out/nether_portal_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Nether portal hall: the Python hall and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Nether portal hall in Mason (nether_portal.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/nether_portal_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(rear_labels(b))
    render(b.world, iso('back-right'), 'out/nether_portal_mason_rear.png', style=Style(ao=0.3),
           title=f'{title}: from behind', labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/nether_portal_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
