"""The stonemason written in Mason (stonemason.mason), beside the Python one.

    python -m blockrender scenes/greymantle/stonemason/stonemason_mason.py

writes out/stonemason_mason_iso.png, _front.png and _section.png (cut
through the workshop and the vault under the whole plot, seen from the
front), each label quoting the line of stonemason.mason it shows, and
out/stonemason_mason_compare.png: the Python stonemason (castlekit's
vault_workshop form, with its golem vault, furnace bank and fit-out) on
the left and the Mason one on the right, each on its own 16 x 16 plot,
vault and all, same camera. Every dimension is in stonemason.mason; the
Python stonemason is not changed.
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

MASON = os.path.join(HERE, 'stonemason.mason')
WARD, BID = 'v10_ward', 'stonemason'   # the ward file placing the Python stonemason
PLOT = 16                    # the Python stonemason's plot (stated by the style: plots are 16 x 16)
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
    wx, wy, wz = min(q for q in b.windows.cells if q[2] == x.z0)
    out = [
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 2.5, x.base + 2.5, x.z0), side='right'),
        L(said(b, 'theme') + '  (weathered stone walls, foot, door, steep roof)',
          (x.x1 - 3.5, x.base + 2, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 1, x.base + 2.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 1, x.base + 1, fz), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='left'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 4.5, r.ridge_y - 2.5, x.z0 + 2.5), side='left'),
        L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (8, x.cellar_floor + 2.5, 0), side='left'),
        L(said(b, 'yard'), (1, -0.5, 0.5) if view == 'iso' else (0.5, -1, 0), side='left'),
    ]
    return out if view == 'iso' else on_edges(out)


def section_labels(b, zcut):
    """The cut through the workshop and the vault, seen from the front."""
    x = b.box
    lx, ly, lz = b.cellar_ladder[1]
    out = [L(said(b, 'cellar'), (1.5, x.cellar_floor + 2, zcut), side='left'),
           L(f'Vault floor: {x.cellar_floor_block.replace("_", " ")}, y = {x.cellar_floor}, under the whole plot',
             (4.5, x.cellar_floor + 1, zcut), side='left'),
           L(f'Its ceiling: the ground and the workshop floor, y = -1', (14.5, -1, zcut), side='right'),
           L(said(b, 'floor'), (6.5, x.base - 0.5, zcut), side='right'),
           L(f'Ladder down, {len(b.cellar_ladder)} rungs (back right corner)', (lx + 0.5, ly + 0.5, lz + 0.9),
             side='right')]
    return on_edges(out)


def python_stonemason():
    """The Python stonemason on its own plot (its walking level at y 0),
    vault and all, weathered as the ward weathers it."""
    wd = Ward(WARD)
    b = wd.building(BID)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), b.m, wd.style.p)
    wd.style.weather(w)
    return w


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_stonemason().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: vault_workshop (golem vault, furnace bank, door surround, fit-out)',
              (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 5.5), side='left'),
            L('Mason: stonemason.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 5.5), side='right')]
    render(w, iso('front-left'), 'out/stonemason_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Stonemason: the Python stonemason and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Stonemason in Mason (stonemason.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/stonemason_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/stonemason_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    zcut = b.box.z1 - 1                               # through the ladder down
    lab = wrap(section_labels(b, zcut))
    render(b.world, ortho('front'), 'out/stonemason_mason_section.png', ruler=True, grid=True,
           clip={'z': (zcut, None)}, title=f'{title}: cut through the workshop and the vault, seen from the front',
           labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
