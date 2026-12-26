"""The tall tower house written in Mason (tall_tower_house.mason), beside the Python one.

    python -m blockrender scenes/greymantle/tall-tower-house/tall_tower_house_mason.py

writes out/tall_tower_house_mason_iso.png, _rear.png and _front.png, each
label quoting the line of tall_tower_house.mason it shows, and
out/tall_tower_house_mason_compare.png: the Python tall tower house
(castlekit's crow_stepped form with the v10 ward's measurements: its
crown, quoins, banners, stair and rooms) on the left and the Mason one on
the right, each on its own 16 x 16 plot, same camera. Every dimension is
in tall_tower_house.mason; the Python tower house is not changed.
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

MASON = os.path.join(HERE, 'tall_tower_house.mason')
WARD, BID = 'v10_ward', 'tall'   # the ward file placing the Python tall tower house
PLOT = 16                    # the Python tower house's plot (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def labels(b, view):
    x, r, t, c = b.box, b.roof, b.tower, b.chimney
    fl, fr = t.boxes[0], t.boxes[1]
    fx, _, fz = b.door.at['front']
    front = view == 'front'
    out = [
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', ((x.x0 + x.x1 + 1) / 2, r.ridge_y + 1.5, x.z0), side='left'),
        L(said(b, 'tower') + f'  (walls y = {fl.base} to {fl.top}, spires to y = {t.roof_y})',
          (fl.x0 + 0.5, fl.base + 1.5, fl.z0), side='left'),
        L(said(b, 'storeys'), (x.x0 + 0.5, x.storey_base(2) + 1.5, x.z0), side='left'),
        L(said(b, 'theme') + '  (weathered stone, cobblestone foot, steep slate)', (x.x0 + 1.5, x.base + 3.5, x.z0),
          side='left'),
        L(said(b, 'corners'), (x.x0, x.base + 2.5, x.z0), side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 0.5, c.top + 0.5, c.z + (0 if front else 0.5)),
          side='right'),
        L(said(b, 'windows'), (x.x0 + 2.5, x.storey_base(1) + 1.5, x.z0), side='right'),
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.storey_base(2) + 3.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
        L(said(b, 'walls') + f'  (crown y = {x.top - x.crown_high + 1} to {x.top}, corbels at y = {x.top - x.crown_high})',
          (x.x0 + 4.5, x.top + 0.5, x.z0), side='right'),
    ]
    if front:                                         # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def rear_labels(b):
    x, t = b.box, b.tower
    bl = t.boxes[2]
    return [L(f'The back left turret, on corbels at y = {bl.base - 1}', (bl.x0 + 0.5, bl.base + 1, bl.z1 + 1), side='left'),
            L('The back gable, crow-stepped', ((x.x0 + x.x1 + 1) / 2, b.roof.ridge_y, x.z1 + 1), side='left'),
            L(said(b, 'floor'), (x.x1 + 1, x.storey_base(1) - 0.5, x.z1 - 0.5), side='right'),
            L('No turret at the back right', (x.x1 + 1, x.top - 1, x.z1 + 1), side='right')]


def python_tower_house():
    """The Python tall tower house on its own plot (its walking level at y 0),
    stair and rooms and all, weathered as the ward weathers it."""
    wd = Ward(WARD)
    b = wd.building(BID)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), b.m, wd.style.p)
    wd.style.weather(w)
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_tower_house().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: crow_stepped (long and short quoins, banners, stair, rooms)',
                   (x.x0 + 0.5, b.roof.ridge_y + 3, x.z0 + 5.5), side='left'),
                 L('Mason: tall_tower_house.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 3, x.z0 + 5.5), side='right')])
    render(w, iso('front-left'), 'out/tall_tower_house_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Tall tower house: the Python tower house and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Tall tower house in Mason (tall_tower_house.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/tall_tower_house_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(rear_labels(b))
    render(b.world, iso('back-right'), 'out/tall_tower_house_mason_rear.png', style=Style(ao=0.3),
           title=f'{title}: from behind', labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/tall_tower_house_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
