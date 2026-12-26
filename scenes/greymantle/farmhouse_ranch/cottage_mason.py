"""The farmhouse cottage written in Mason (cottage.mason), beside the Python cottage.

    python -m blockrender scenes/greymantle/farmhouse_ranch/cottage_mason.py

writes out/cottage_mason_iso.png, _front.png and _section.png (cut through the
middle and the left wall: storeys, half storey, stairs, hearth and cellar), each label quoting the line of cottage.mason
it shows, and out/cottage_mason_compare.png:
the Python cottage's exterior (exterior_studies.design1 in the spruce finish, the
approved shell, without its interior and vault) on the left and the Mason cottage
on the right, on their own 16 x 16 plots, same camera. Every dimension is in
cottage.mason; the Python cottage is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))   # scenes/greymantle: mason_labels

import cottage_palettes as CP                            # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'cottage.mason')
PLOT = 16                    # the farmhouse plot, 16 x 16 (cottage_kit's frame)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots
FINISH = 'base'              # the spruce finish (cottage_palettes.OPTIONS), the one cottage.mason follows


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, c, p = b.box, b.roof, b.chimney, b.patio
    mid = (x.x0 + x.x1 + 1) / 2
    fx, _, fz = b.door.at['front']
    wx, wy, wz = max(q for q in b.windows.cells if q[2] == x.z0 and q[1] == x.base + 1)
    left = max(q for q in b.windows.cells if q[0] == x.x0 and q[1] == x.base + 1)   # clear of the patio roof
    px, pz = p.posts[0]
    dx, dy, dz = max(b.dormers.cells)                 # the right dormer's window
    iso_view = view == 'iso'
    out = [
        L(said(b, 'theme') + '  (door and window blocks)', (x.x1 + 0.5, x.top + 0.5, x.z0), side='right'),
        L(said(b, 'box'), (x.x1 - 1.5, x.base + 3.5, x.z0), side='right'),
        L(said(b, 'storeys') + f'  (walls to y = {x.top})', (x.x0, x.storey_base(1) + 0.5, x.z0 + 1.5) if iso_view
          else (x.x0 + 1.5, x.storey_base(1) + 0.5, x.z0), side='left'),
        L(said(b, 'walls'), (x.x0, x.base + 0.5, x.z1 - 0.5) if iso_view else (x.x0 + 1.5, x.base + 0.5, x.z0),
          side='left'),
        L(said(b, 'corners'), (x.x0 + 0.5, x.base + 3.5, x.z0), side='left'),
        L(said(b, 'raised'), (x.x0, 0.5, x.z0 + 1.5) if iso_view else (x.x0 + 0.5, 0.5, x.z0), side='left'),
        L(said(b, 'patio'), (px + 0.5, x.base + 0.5, pz + 0.5), side='left'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L(said(b, 'yard'), (b.yard.paths[0][0] + 0.5, 0, b.yard.paths[0][1] + (0.5 if iso_view else 0)), side='right'),
        L(said(b, 'windows'), (left[0], left[1] + 0.5, left[2] + 0.5) if iso_view else (wx + 0.5, wy + 0.5, wz),
          side='left' if iso_view else 'right'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (mid, r.ridge_y - 1.5, x.z0 + 1.5), side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 0.5, c.top + 0.5, c.z), side='right'),
        L(said(b, 'dormers'), (dx + 0.5, dy + 1.5, dz), side='right'),
    ]
    if not iso_view:                                  # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def section_labels(b, zcut):
    """The cut through the middle: the storeys, the half storey, the stairs and the cellar."""
    x = b.box
    lx, ly, lz = next(c for c in b.stairs.cells if c[2] >= zcut)   # the lowest stair the cut shows
    mid = (x.x0 + x.x1 + 1) / 2
    return [L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (mid, x.cellar_floor + 1.5, zcut), side='right'),
            L(said(b, 'storeys') + f'  (floor between at y = {x.storey_base(1) - 1})',
              (x.x0 + 1.5, x.storey_base(1) - 0.5, zcut), side='left'),
            L(f'Knee wall: {x.upper} high, y = {x.storey_base(1)} to {x.top}', (x.x1 + 0.5, x.top - 0.5, zcut),
              side='right'),
            L(said(b, 'stairs') + f'  ({len(b.stairs.cells)} up, {b.stairs.way})', (lx + 0.5, ly + 1, lz + 0.5),
              side='left'),
            L(said(b, 'floor'), (x.x0 + 1.5, x.base - 0.5, zcut), side='left'),
            L(f'Hearth: a fire in the stack\'s foot, y = {b.chimney.fire[1]}', (b.chimney.x + 0.5, x.base + 0.5,
                                                                              b.chimney.z + 0.5), side='right'),
            L(said(b, 'raised'), (x.x1 + 0.5, 0.5, zcut), side='right')]




def python_cottage():
    """The approved exterior of the Python cottage on its plot: grass, then design 1 in the spruce finish."""
    w = World()
    for x in range(PLOT):
        for z in range(PLOT):
            w.put(x, -1, z, 'grass_block')
    CP.builder(FINISH)(w)
    return w


def compare(b):
    w, dx = python_cottage(), PLOT + PAIR_GAP
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: cottage_kit.py (approved exterior, spruce)', (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 2.5),
              side='left'),
            L('Mason: cottage.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 2.5), side='right')]
    render(w, iso('front-left'), 'out/cottage_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Farmhouse cottage: the Python cottage and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Farmhouse cottage in Mason (cottage.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/cottage_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/cottage_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    zcut = (b.box.z0 + b.box.z1) // 2
    lab = wrap(section_labels(b, zcut))
    render(b.world, iso('front-left'), 'out/cottage_mason_section.png', style=Style(ao=0.3),
           clip={'z': (zcut, None), 'x': (b.box.x0 + 1, None)},
           title=f'{title}: cut through the middle and the left wall', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
