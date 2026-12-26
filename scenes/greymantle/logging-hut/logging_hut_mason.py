"""The logging hut written in Mason (logging_hut.mason), beside the Python one.

    python -m blockrender scenes/greymantle/logging-hut/logging_hut_mason.py

writes out/logging_hut_mason_iso.png, _front.png and _section.png (cut
across the hut and its log yard, seen from the front: the steep lean-to,
the hearth's stack and the storage cellar under the whole plot), each
label quoting the line of logging_hut.mason it shows, and
out/logging_hut_mason_compare.png: the Python logging hut (castlekit's
logging_hut form with its decor, built by logging_hut_site.py) on the
left, turned round as the Mason file is so its door faces the camera,
and the Mason one on the right, each on its own 16 x 16 plot, same
camera. Every dimension is in logging_hut.mason; the Python logging hut
is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

import logging_hut_site                                  # noqa: E402
from blockrender import L, Style, iso, ortho, render    # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402

MASON = os.path.join(HERE, 'logging_hut.mason')
PLOT = 16                    # the Python hut's plot module (stated by the style: plots are 16 x 16)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots
TURN = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}   # a half turn about the plot's middle


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def on_edges(out):
    """Left leaders cross the y ruler in an elevation: aim them between its numbers."""
    return [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
            for lb in out]


def labels(b, view):
    x, r, p, c = b.box, b.roof, b.patio, b.chimney
    fx, _, fz = b.door.at['front']
    wx, wy, wz = min(q for q in b.windows.cells if q[2] == x.z0)
    out = [
        L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x1 - 1.5, x.base + 4.5, x.z0), side='right'),
        L(said(b, 'walls') + '  (theme: cobblestone at the foot)', (x.x1 - 2.5, x.base + 3, x.z0), side='right'),
        L(said(b, 'corners'), (x.x1 + 1, x.base + 2.5, x.z0), side='right'),
        L(said(b, 'door'), (fx + 0.5, x.base + 1, fz), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='right'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0 + 2.5, r.ridge_y - 2.5, x.z0 + 2.5),
          side='left'),
        L(said(b, 'chimney') + f'  (top at y = {c.top})', (c.x + 0.5, c.top + 1, c.z + 0.5), side='left'),
        L(said(b, 'patio') + f'  (its roof at y = {p.roof_y[0]} to {p.roof_y[1]})',
          (x.x0 - 1.5, p.roof_y[1], x.z0), side='left'),
        L(said(b, 'cellar') + f'  (floor at y = {x.cellar_floor})', (5, x.cellar_floor + 2.5, 0), side='left'),
        L(said(b, 'yard'), (fx + 0.5, -0.5, 1.5) if view == 'iso' else (0.5, -1, 0), side='left'),
    ]
    return out if view == 'iso' else on_edges(out)


def section_labels(b, zcut):
    """The cut across the hut and the log yard, seen from the front."""
    x, p, c = b.box, b.patio, b.chimney
    low, high = p.roof_y
    px = p.posts[0][0]
    out = [L(said(b, 'patio'), (px + 1.5, x.base - 0.5, zcut), side='left'),
           L(f'Log yard roof: dark oak stairs, y = {low} at the post to {high} at the wall', (px + 0.5, low + 0.5, zcut),
             side='left'),
           L(said(b, 'cellar'), (1.5, x.cellar_floor + 2, zcut), side='left'),
           L(f'Hearth: a fire in the foot of the stack, the stack up through the roof to y = {c.top}',
             (c.x + 0.5, c.top - 3, zcut), side='right'),
           L(said(b, 'floor'), (x.x1 - 1.5, x.base - 0.5, zcut), side='right')]
    return on_edges(out)


def python_logging_hut():
    """The Python logging hut on its own plot (its walking level at y 0),
    with its decor and weathering, turned round so its door is at the front."""
    w, _, _, _ = logging_hut_site.build()
    out = World()
    for (x, y, z), blk in w.items():
        props = {k: TURN.get(v, v) if k in ('facing', 'wall') else v for k, v in blk.props.items()}
        out.put(PLOT - 1 - x, y, PLOT - 1 - z, blk.name, **props)
    return out


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_logging_hut().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = [L('Python: logging_hut, turned round (storage cellar, sawmill, log stacks, cart, wall plate)',
              (x.x0 + 0.5, b.roof.ridge_y + 1, x.z0 + 4.5), side='left'),
            L('Mason: logging_hut.mason', (x.x1 + dx + 0.5, b.roof.ridge_y + 1, x.z0 + 4.5), side='right')]
    render(w, iso('front-left'), 'out/logging_hut_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Logging hut: the Python logging hut and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    title = 'Logging hut in Mason (logging_hut.mason)'
    lab = wrap(labels(b, 'iso'))
    render(b.world, iso('front-left'), 'out/logging_hut_mason_iso.png', style=Style(ao=0.3), title=title,
           labels=lab, min_long_side=canvas(lab))
    lab = wrap(labels(b, 'front'))
    render(b.world, ortho('front'), 'out/logging_hut_mason_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab, min_long_side=canvas(lab))
    zcut = b.chimney.z                                # through the hearth
    lab = wrap(section_labels(b, zcut))
    render(b.world, ortho('front'), 'out/logging_hut_mason_section.png', ruler=True, grid=True,
           clip={'z': (zcut, None)}, title=f'{title}: cut across the hut and its log yard, seen from the front',
           labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
