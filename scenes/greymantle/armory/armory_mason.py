"""The armory written in Mason (armory.mason), beside the Python armory.

    python -m blockrender scenes/greymantle/armory/armory_mason.py

writes out/armory_mason_iso.png and _front.png, each label quoting the line
of armory.mason it shows, and out/armory_mason_compare.png: the Python armory
(the plain variant of castlekit's armory_smithy form, with its forge, yard and
tie beams) on the left and the Mason armory on the right, each on its own
16 x 16 plot, same camera. The Python armory draws its door on the +z side;
here it is turned round (x 15 - x, z 15 - z) as armory.mason is, so both doors
face the camera. Every dimension is in armory.mason; the Python armory is not
changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

import armory_export as A                                # noqa: E402
from castlekit.canvas import Canvas                      # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'armory.mason')
PLOT = 16                    # the Python armory's plot (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, c = b.box, b.roof, b.chimney
    mid = (x.x0 + x.x1 + 1) / 2
    fx, _, fz = b.door.at['front']
    wx, wy, wz = min(q for q in b.windows.cells if q[2] == x.z0)
    sx, sy, sz = max(q for q in b.windows.cells if q[0] == x.x0)
    out = [
        L(said(b, 'theme') + '  (weathered stone walls, foot, door, floor, roof block)',
          (x.x1 - 1.5, x.base + 0.5, x.z0), side='right'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.base + 3.5, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 0.5, x.base + 2.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='left'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (mid - 2, r.ridge_y - 1.5, x.z0 + 2.5), side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 0.5, c.top + 0.5, c.z + 0.5), side='left'),
    ]
    if view == 'iso':                                 # the side window shows from this side
        out.append(L('A side window (1 on each side)', (sx, sy + 0.5, sz + 0.5), side='left'))
    else:                                             # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def canvas(labs):
    """The image's long side: room for both label columns and the house between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(1800, 18 * sum(widest))


def python_armory():
    """The Python armory, plain variant, on its own plot (its walking level at
    y 0), turned round so its door is at the front, with grass where its plot
    has no ground."""
    wd = A.design_ward()
    b = wd.building(A.BID, variant='plain')
    w = World()
    b.form.build(Canvas(w, (PLOT - 1, 0, PLOT - 1), 0, b.roles, axes=(-1, 0, 0, -1)), b.m, wd.style.p)
    wd.style.weather(w)
    for x in range(PLOT):
        for z in range(PLOT):
            if not w.get(x, -1, z):
                w.put(x, -1, z, 'grass_block')
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_armory().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: armory_smithy (forge hood, lava pots, tie beams, yard)',
              (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 4.5), side='left'),
            L('Mason: armory.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 4.5), side='right')]
    render(w, iso('front-left'), 'out/armory_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Armory: the Python armory and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Armory in Mason (armory.mason)'
    lab = labels(b, 'iso')
    render(b.world, iso('front-left'), 'out/armory_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = labels(b, 'front')
    render(b.world, ortho('front'), 'out/armory_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
