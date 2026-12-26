"""The gatehouse written in Mason (gatehouse.mason), beside the Python one.

    python -m blockrender scenes/greymantle/gatehouse_mason.py

writes out/gatehouse_mason_iso.png, each label quoting the line of
gatehouse.mason it shows, and out/gatehouse_mason_compare.png: the Python
gatehouse with its curtain stubs (castlekit, as gatehouse_spec.py builds
it) on the left and the Mason one on the right, same camera. Every
dimension is in gatehouse.mason; the Python gatehouse is not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import L, Style, iso, render           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402
from castlekit import Ward                              # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'gatehouse.mason')
WARD = 'v10_ward'            # FILE: ward 1's layout
STUB = 6                     # FILE (gatehouse_spec.py STUB): curtain either side
SHIFT = (40, 8)              # COUNT: the ward's x and z less these is gatehouse.mason's site (body x 58 -> 18)
VIEW_EDGE = 3                # ESTIMATE (view only): blocks of the site shown round the building
PAIR_GAP = 10                # ESTIMATE (view only): blocks between the two


def said(b, word, name=None):
    """The file's line for `word` (of building `name`), word for word, as a label's text."""
    src = b.others[name] if name else b
    return f"{src.words.get(word, word)}: {src.said[word]}"


def python_gatehouse():
    """The Python gatehouse and its stubs, in gatehouse.mason's frame, its walking level y 0."""
    wd = Ward(WARD)
    w, _, _, _ = wd.build(ids=['gatehouse'], stubs=STUB)
    out = World()
    for (x, y, z), blk in w.items():
        if y - wd.g >= -1:
            out.put(x - SHIFT[0], y - wd.g, z - SHIFT[1], blk.name, **blk.props)
    return out


def labels(b):
    x, t, p = b.box, b.tower.boxes[0], b.passage
    px = min(c[0] for c in p.cells)
    left, right = b.others['left curtain'].box, b.others['right curtain'].box
    return [L(said(b, 'box'), (x.x0 + 3.5, 2.5, x.z0), side='left'),
            L(said(b, 'storeys'), (x.x0 + 3.5, x.storey_base(1) + 1.5, x.z0), side='left'),
            L(said(b, 'floor'), (x.x0 + 2.5, x.top + 0.5, x.z0), side='left'),
            L(said(b, 'tower'), (t.x0, t.top - 1.5, t.z0 + 1.5), side='left'),
            L(said(b, 'wall run', 'left curtain'), (left.x0 + 2.5, 3.5, left.z0), side='left'),
            L(said(b, 'walk', 'left curtain'), (left.x0 + 2.5, left.height + 0.5, left.z0), side='left'),
            L(said(b, 'roof'), (x.x0 + 6.5, b.roof.ridge_y + 1.5, x.z0 + 1), side='right'),
            L(said(b, 'passage'), (px + 2, p.tall - 0.5, x.z0), side='right'),
            L(said(b, 'wall run', 'right curtain'), (right.x0 + 3.5, 3.5, right.z0), side='right'),
            L(said(b, 'at'), (x.x1 + 0.5, 0, x.z0), side='right')]


def compare(b):
    left, right = b.others['left curtain'].box, b.others['right curtain'].box
    w, dx = World(), right.x1 - left.x0 + 1 + PAIR_GAP
    for (x, y, z), blk in python_gatehouse().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= 0:                                      # the building, not the site's grass (the Python has none)
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: castlekit, gatehouse_spec.py (with its curtain stubs)', (x.x0, 14, x.z0 + 3), side='left'),
                 L('Mason: gatehouse.mason', (x.x1 + dx + 1, 14, x.z0 + 3), side='right')])
    render(w, iso('front-left'), 'out/gatehouse_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Gatehouse: the Python gatehouse and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    x, left, right = b.box, b.others['left curtain'].box, b.others['right curtain'].box
    render(b.world, iso('front-left'), 'out/gatehouse_mason_iso.png', style=Style(ao=0.3),
           clip={'x': (left.x0 - VIEW_EDGE, right.x1 + VIEW_EDGE), 'z': (x.z0 - VIEW_EDGE, x.z1 + VIEW_EDGE)},
           title='Gatehouse in Mason (gatehouse.mason)', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
