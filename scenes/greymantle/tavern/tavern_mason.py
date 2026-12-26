"""The tavern written in Mason (tavern.mason), beside the Python tavern.

    python -m blockrender scenes/greymantle/tavern/tavern_mason.py

writes out/tavern_mason_iso.png, _front.png and _section.png (the stone storey
and the cellar, cut through the hearth: the stairs, the hearth and the cellar), each label quoting the line of tavern.mason it shows, and
out/tavern_mason_compare.png: the Python tavern (tavern_kit.build(), with its
lane, lawn and rooms) on the left and the Mason tavern on the right, on their own
16 x 16 plots, same camera. Every dimension is in tavern.mason; the Python
tavern is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import tavern_kit as K                                   # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'tavern.mason')
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, c = b.box, b.roof, b.chimney
    up, ub = x.storey_base(1), x.storey_box(1)
    mid = (x.x0 + x.x1 + 1) / 2
    fx, _, fz = b.door.at['front']
    wx, wy, wz = max(q for q in b.windows.cells if q[2] == x.z0 and q[1] == x.base + 1)
    ux, uy, uz = max(q for q in b.windows.cells if q[2] == ub.z0)
    iso_view = view == 'iso'
    out = [
        L(said(b, 'theme') + '  (stone walls, foot, door, windows, roof block)', (x.x1 + 0.5, x.base + 3.5, x.z0),
          side='right'),
        L(said(b, 'box'), (x.x1 - 3.5, x.base + 3.5, x.z0), side='right'),
        L(said(b, 'storeys') + f'  (walls to y = {x.top})', (ub.x1 - 0.5, up + 3.5, ub.z0), side='right'),
        L(said(b, 'walls'), (ub.x0 + 3.5, up + 2.5, ub.z0), side='left'),     # on a post
        L(said(b, 'corners'), (ub.x0 + 0.5, up + 1, ub.z0), side='left'),
        L(said(b, 'jetty') + f'  (beam at y = {up - 1})', (ub.x0 + 1.5, up - 0.5, ub.z0), side='left'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L(said(b, 'yard'), (b.yard.paths[0][0] + 0.5, 0, b.yard.paths[0][1] + (0.5 if iso_view else 0)), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='right'),
        L('Upstairs: 3 pairs at the front', (ux + 0.5, uy + 0.5, uz), side='right'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (mid, r.ridge_y - 1.5, ub.z0 + 1.5), side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 0.5, c.top + 0.5, c.z + (0 if iso_view else 0.5)),
          side='left'),
    ]
    if not iso_view:                                  # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def section_labels(b, zcut):
    """The ground storey cut through the hearth: the stairs, the hearth and the cellar."""
    x = b.box
    lx, ly, lz = b.stairs.cells[2]
    return [L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (x.x1 - 1.5, x.cellar_floor + 1.5, zcut),
              side='right'),
            L(said(b, 'floor') + f'  (ground floor at y = {x.base - 1})', (x.x1 - 2.5, x.base - 0.5, zcut + 1.5),
              side='right'),
            L(said(b, 'stairs') + f'  ({len(b.stairs.cells)} up, along the back wall)', (lx + 0.5, ly + 1, lz + 0.5),
              side='right'),
            L(f'Hearth: a fire in the left wall, y = {b.chimney.fire[1]}',
              (b.chimney.fire[0] + 1, x.base + 0.5, b.chimney.fire[2] + 0.5), side='left'),
            L(f'Stone storey: {x.height} rows, y = {x.base} to {x.base + x.height - 1}',
              (x.x0 + 0.5, x.base + 3.5, zcut), side='left')]




def compare(b):
    pw, _ = K.build()
    w, dx = World(), K.PLOT + PAIR_GAP
    for (x, y, z), blk in pw.items():                 # the Python plot, its walking level at y 0
        w.put(x, y - K.GROUND, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: tavern_kit.py (timber frame, sign, lantern posts)', (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 2.5),
              side='left'),
            L('Mason: tavern.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 2.5), side='right')]
    render(w, iso('front-left'), 'out/tavern_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Tavern: the Python tavern and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Tavern in Mason (tavern.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/tavern_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/tavern_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    zcut = b.chimney.z                              # through the hearth
    lab = wrap(section_labels(b, zcut))
    render(b.world, iso('front-left'), 'out/tavern_mason_section.png', style=Style(ao=0.3),
           clip={'z': (zcut, None), 'y': (None, b.box.storey_base(1) - 2)},
           title=f'{title}: the ground storey and cellar, cut through the hearth', labels=lab,
           min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
