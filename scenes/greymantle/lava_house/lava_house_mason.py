"""The lava house written in Mason (lava_house.mason), beside the Python one.

    python -m blockrender scenes/greymantle/lava_house/lava_house_mason.py

writes out/lava_house_mason_iso.png, _front.png and _rear.png (from behind:
the heat-vent stack), each label quoting the line of lava_house.mason it
shows, and out/lava_house_mason_compare.png: the Python lava house
(castlekit's cauldron_hall form, with its cauldrons, lava, smelting hall and
vent) on the left and the Mason one on the right, each on its own 16 x 16
plot, same camera. The Python house is drawn in its own frame (turn 0, its
door at the front), as the Mason file is. Every dimension is in
lava_house.mason; the Python lava house is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from castlekit import Ward                               # noqa: E402
from castlekit.canvas import Canvas                      # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'lava_house.mason')
WARD, BID = 'v10_ward', 'lava_house'   # the ward file placing the Python lava house
PLOT = 16                    # the Python lava house's plot (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def on_edges(out):
    """Left leaders cross the y ruler in an elevation: aim them between its numbers."""
    return [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
            for lb in out]


def labels(b, view):
    x, r = b.box, b.roof
    fx, _, fz = b.door.at['front']
    up = x.storey_base(1)
    wx, wy, wz = max(q for q in b.windows.cells if q[0] == x.x0 and q[1] == x.base + 1)
    ux, uy, uz = min(q for q in b.windows.cells if q[2] == x.z0)
    out = [
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 3.5, r.ridge_y - 2.5, x.z0 + 3.5), side='left'),
        L(said(b, 'walls') + f'  (y = {up - 1})', (x.x0 + 2.5, up - 0.5, x.z0), side='left'),
        L(said(b, 'storeys') + f'  (the upper floor at y = {up - 1})', (x.x0 + 1.5, up + 1.5, x.z0), side='left'),
        L(said(b, 'windows'), (wx, wy + 0.5, wz + 0.5) if view == 'iso' else (ux + 0.5, uy + 0.5, uz), side='left'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.top - 1.5, x.z0), side='right'),
        L(said(b, 'theme'), (x.x1 - 1.5, x.base + 3.5, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 1, x.base + 0.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
    ]
    return on_edges(out) if view == 'front' else out


def rear_labels(b):
    x, c = b.box, b.chimney
    return [L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 1, c.top + 0.5, c.z + 1), side='right'),
            L(said(b, 'roof'), (x.x1 - 3.5, b.roof.ridge_y - 2.5, x.z1 - 2.5), side='left')]


def canvas(labs):
    """The image's long side: room for both label columns and the house between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(1800, 18 * sum(widest))


def python_lava():
    """The Python lava house on its own plot in its own frame (turn 0, the door
    at the front), weathered as the ward weathers it, with grass round it."""
    wd = Ward(WARD)
    b = wd.building(BID)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), dict(b.m, turn=0), wd.style.p)
    wd.style.weather(w)
    for x in range(PLOT):
        for z in range(PLOT):
            if not w.get(x, -1, z):
                w.put(x, -1, z, 'grass_block')
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_lava().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: cauldron_hall (cauldrons, lava, smelting hall, vent cap)',
              (x.x0 + 6, b.roof.ridge_y + 1, x.z0 + 6), side='left'),
            L('Mason: lava_house.mason', (x.x0 + dx + 6, b.roof.ridge_y + 1, x.z0 + 6), side='right')]
    render(w, iso('front-left'), 'out/lava_house_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Lava house: the Python lava house and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Lava house in Mason (lava_house.mason)'
    lab = labels(b, 'iso')
    render(b.world, iso('front-left'), 'out/lava_house_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = labels(b, 'front')
    render(b.world, ortho('front'), 'out/lava_house_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    lab = rear_labels(b)
    render(b.world, iso('back-right'), 'out/lava_house_mason_rear.png', style=Style(ao=0.3),
           title=f'{title}: from behind, the heat-vent stack', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
