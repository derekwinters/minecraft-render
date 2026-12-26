"""The stable written in Mason (stable.mason), beside the Python one.

    python -m blockrender scenes/greymantle/stable/stable_mason.py

writes out/stable_mason_iso.png, _back.png (from behind: the stall windows)
and _front.png, each label quoting the line
of stable.mason it shows, and out/stable_mason_compare.png: the Python
stable (castlekit's stable_paddock form as the ward builds it, the "corner"
variant, with its stalls, loft hay, trough, rack, trees and horses) on the
left and the Mason one on the right, each on its own 16 x 32 module, same
camera. Every dimension is in stable.mason; the Python stable is not
changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from castlekit import Ward                               # noqa: E402
from castlekit.canvas import Canvas                      # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'stable.mason')
WARD, BID = 'v10_ward', 'stable'   # the ward file placing the Python stable
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two modules
ISO_SCALE = 34               # ESTIMATE (view only): px per block in the isometric views


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, yd = b.box, b.roof, b.yard
    up = x.storey_base(1)
    wx, wy, wz = b.windows.cells[0]
    fx, fz = min(yd.ring, key=lambda c: abs(c[0] - yd.lane) + abs(c[1] - 12))   # the west fence, halfway
    gx, gz = yd.gap[0]
    out = [
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 3.5, r.ridge_y - 0.5, x.z0 + 1.5), side='left'),
        L(said(b, 'storeys') + f'  (the loft floor at y = {up - 1})', (x.x0 + 1.5, up - 0.5, x.z0), side='left'),
        L(said(b, 'walls') + f'  (beam at y = {x.storey_base(0) + x.height - 1})',
          (x.x1 - 3 + 0.5, 1.5, x.z0), side='right'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 + 0.5, x.top - 0.5, x.z0 + 1), side='right'),
        L(said(b, 'theme') + '  (weathered stone on a cobblestone foot, slate roof)',
          (x.x0 + 0.5, 0.5 if view == 'iso' else 2.5, x.z0), side='left'),
        L(said(b, 'yard'), (fx + 0.5, 0.5, fz + 0.5) if view == 'iso' else (gx - 2.5, 0.5, gz), side='left'),
        L(f'Gate: {yd.gate_block.replace("_", " ")}, {len(yd.gap)} wide, x = {gx} to {yd.gap[-1][0]}',
          (gx + 0.5, 0.5, gz),
          side='right' if view == 'iso' else 'left'),
    ]
    if view == 'back':                                # the back wall's windows, from behind
        out = [L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz + 1), side='right'),
               L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 3.5, r.ridge_y - 0.5, x.z1 - 1.5),
                 side='left'),
               L(said(b, 'corners'), (x.x0, 2.5, x.z1 + 1), side='left')]
    if view != 'iso':                                 # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def python_stable(depth):
    """The Python stable on its own module (its walking level at y 0),
    weathered as the ward weathers it, with grass where it has no ground."""
    wd = Ward(WARD)
    b = wd.building(BID)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), b.m, wd.style.p)
    wd.style.weather(w)
    for x in range(16):
        for z in range(depth):
            if not w.get(x, -1, z):
                w.put(x, -1, z, 'grass_block')
    for (x, y, z) in [p for p, blk in w.items() if blk.name in ('horse', 'armor_stand')]:
        w.remove(x, y, z)                             # entities: not in a comparison of blocks
    return w


def compare(b):
    s = b.site
    w, dx = World(), s.width + PAIR_GAP
    for (x, y, z), blk in python_stable(s.depth).items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the modules side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: stable_paddock (stalls, tack, loft hay, trough, rack, trees)',
              (x.x0 + 0.5, b.roof.ridge_y, x.z0 + 2.5), side='left'),
            L('Mason: stable.mason', (x.x1 + dx + 0.5, b.roof.ridge_y, x.z0 + 2.5), side='right')]
    render(w, iso('front-left'), 'out/stable_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Stable: the Python stable and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Stable in Mason (stable.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/stable_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab), scale=ISO_SCALE)
    lab = wrap(labels(b, 'back'))
    render(b.world, iso('back-right'), 'out/stable_mason_back.png', style=Style(ao=0.3),
           title=f'{title}: from behind', labels=lab, min_long_side=canvas(lab), scale=ISO_SCALE)
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/stable_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
