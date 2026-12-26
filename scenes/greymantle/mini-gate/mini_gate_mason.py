"""The mini gate (form A) written in Mason (mini_gate.mason), beside the Python one.

    python -m blockrender scenes/greymantle/mini-gate/mini_gate_mason.py

writes out/mini_gate_mason_iso.png, each label quoting the line of
mini_gate.mason it shows, and out/mini_gate_mason_compare.png: the Python
form A (mini_gate_kit.py: the stretch of ward 1's east curtain with its
seam tower converted) on the left and the Mason one on the right, same
camera. Every dimension is in mini_gate.mason; the Python mini gate is
not changed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

import mini_gate_kit as K                                # noqa: E402
from blockrender import L, Style, iso, render           # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.world import World                     # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'mini_gate.mason')
SHIFT = (16, 8)              # COUNT: the kit's local x and z plus these is mini_gate.mason's site
PAIR_GAP = 8                 # ESTIMATE (view only): blocks between the two


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def python_gate():
    """Form A in the kit's local frame, moved onto mini_gate.mason's site."""
    wd = K.ward()
    w, _, _ = K.stretch(wd, K.TOWER_SEAM)
    K.convert_seam_tower(w, wd)
    out = World()
    for (x, y, z), blk in K.local_placement(wd, K.TOWER_SEAM).apply(w).items():
        out.put(x + SHIFT[0], y, z + SHIFT[1], blk.name, **blk.props)
    return out


def labels(b):
    x, (t, _), p = b.box, b.towers[0], b.passage
    px = min(c[0] for c in p.cells)
    return [L(said(b, 'wall run'), (x.x0 + 4.5, 3.5, x.z0), side='left'),
            L(said(b, 'walls'), (x.x0 + 10.5, 2.5, x.z0 - 1), side='left'),
            L(said(b, 'walk'), (x.x0 + 6.5, x.height + 0.5, x.z0 - 1), side='left'),
            L(said(b, 'tower'), (t.x0 + 2, t.top - 1.5, t.z0), side='right'),
            L(said(b, 'floor'), (t.x1 + 0.5, x.height + 1.5, x.z0 + 1.5), side='right'),
            L(said(b, 'passage'), (px + 1, p.tall - 0.5, t.z0), side='right'),
            L(said(b, 'at'), (x.x0, 0, x.z0), side='left')]


def compare(b):
    w, dx = World(), b.box.width + PAIR_GAP
    for (x, y, z), blk in python_gate().items():
        if y >= 0:                                      # the walls, not the wards' ground
            w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= 0:
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: mini_gate_kit.py, form A (the seam tower converted)', (x.x0, 9, x.z0 + 2), side='left'),
                 L('Mason: mini_gate.mason', (x.x1 + dx + 0.5, x.height, x.z0 + 2), side='right')])
    render(w, iso('front-left'), 'out/mini_gate_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Mini gate (form A): the Python gate and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    x = b.box
    render(b.world, iso('front-left'), 'out/mini_gate_mason_iso.png', style=Style(ao=0.3),
           clip={'z': (x.z0 - 5, x.z1 + 3)}, title='Mini gate (form A) in Mason (mini_gate.mason)', labels=lab,
           min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
