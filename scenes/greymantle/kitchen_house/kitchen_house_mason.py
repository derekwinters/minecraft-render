"""The kitchen house written in Mason (kitchen_house.mason), beside the Python one.

    python -m blockrender scenes/greymantle/kitchen_house/kitchen_house_mason.py

writes out/kitchen_house_mason_iso.png, _front.png and _section.png (cut
through the chimney breast: the fire in its foot, the loft floor, the stack
through the roof), each label quoting the line of kitchen_house.mason it
shows, and out/kitchen_house_mason_compare.png: the Python kitchen house
(castlekit's kitchen_house_yard form, with its rooms, loft and kitchen yard)
on the left and the Mason one on the right, each on its own 16 x 16 plot,
same camera. Every dimension is in kitchen_house.mason; the Python kitchen
house is not changed.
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

MASON = os.path.join(HERE, 'kitchen_house.mason')
WARD, BID = 'v10_ward', 'kitchen'   # the ward file placing the Python kitchen house
PLOT = 16                    # the Python kitchen house's plot (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, c = b.box, b.roof, b.chimney
    fx, _, fz = b.door.at['front']
    wx, wy, wz = min(q for q in b.windows.cells if q[2] == x.z0)
    out = [
        L(said(b, 'storeys') + f'  (the loft floor at y = {x.storey_base(1) - 1})',
          (x.x0 + 2.5, x.base + 4.5, x.z0), side='left'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.base + 3.5, x.z0), side='right'),
        L(said(b, 'theme') + '  (weathered stone walls, foot, door, floors, steep roof)',
          (x.x1 - 0.5, x.base + 2, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 1, x.base + 0.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='left'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 4.5, r.ridge_y - 1.5, x.z0 + 2.5), side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 1, c.top + 1, c.z + 1), side='left'),
    ]
    if view != 'iso':                                 # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def section_labels(b, zcut):
    """The cut through the breast, seen from the front."""
    x, c = b.box, b.chimney
    fx, fy, fz = c.fire
    up = x.storey_base(1)
    out = [L(said(b, 'chimney'), (fx + 0.5, c.top + 0.5, zcut), side='right'),
            L(f'Hearth: a fire in the breast\'s foot, y = {fy}, open above', (fx + 0.5, fy + 0.5, zcut), side='right'),
            L(f'The wall behind, carried up with it from y = {x.top + 1}', (x.x1 + 0.5, x.top + 2.5, zcut),
              side='right'),
            L(f'Loft floor: {b.box.upper_floor.replace("_", " ")}, y = {up - 1}', (x.x0 + 3.5, up - 0.5, zcut),
              side='left'),
            L(f'Ladder up to the loft, {len(b.ladder)} rungs', (b.ladder[0][0] + 0.5, 1.5, b.ladder[0][2]),
              side='left')]
    return [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
            for lb in out]                            # left leaders cross the y ruler: between its numbers


def canvas(labs):
    """The image's long side: room for both label columns and the house between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(1800, 18 * sum(widest))


def python_kitchen():
    """The Python kitchen house on its own plot (its walking level at y 0),
    weathered as the ward weathers it, with grass where its plot has no ground."""
    wd = Ward(WARD)
    b = wd.building(BID)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), b.m, wd.style.p)
    wd.style.weather(w)
    for x in range(PLOT):
        for z in range(PLOT):
            if not w.get(x, -1, z):
                w.put(x, -1, z, 'grass_block')
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_kitchen().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= -1:                                   # the plots side by side, above ground
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: kitchen_house_yard (door surrounds, sills, chimney cap, yard)',
              (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 3.5), side='left'),
            L('Mason: kitchen_house.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 3.5), side='right')]
    render(w, iso('front-left'), 'out/kitchen_house_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Kitchen house: the Python kitchen house and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Kitchen house in Mason (kitchen_house.mason)'
    lab = labels(b, 'iso')
    render(b.world, iso('front-left'), 'out/kitchen_house_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = labels(b, 'front')
    render(b.world, ortho('front'), 'out/kitchen_house_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    zcut = b.chimney.z                                # through the fire
    lab = section_labels(b, zcut)
    render(b.world, ortho('front'), 'out/kitchen_house_mason_section.png', ruler=True, grid=True,
           clip={'z': (zcut, None)}, title=f'{title}: cut through the chimney breast, seen from the front',
           labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
