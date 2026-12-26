"""The curtain wall written in Mason (curtain.mason), beside the Python one.

    python -m blockrender scenes/greymantle/curtain_mason.py

writes out/curtain_mason_iso.png, each label quoting the line of
curtain.mason it shows, and out/curtain_mason_compare.png: the Python
ring (castlekit, ward 1's curtain in its "buttressed" field face, the
corner and seam towers, the gatehouse left out) on the left and the Mason
ring on the right, same camera. Every dimension is in curtain.mason; the
Python curtain is not changed.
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
from check_identity import RING_IDS                     # noqa: E402
from mason_labels import canvas, wrap                    # noqa: E402

MASON = os.path.join(HERE, 'curtain.mason')
WARD = 'v10_ward'            # FILE: ward 1's layout
VARIANT = 'buttressed'       # FILE (buildings/curtain.json): the field face Mason writes (ward 1 now builds
                             # 'buttressed_wallrail', its rail and lantern posts not Mason words yet)
LEFT_OUT = ('gatehouse',)    # a module of its own (gatehouse.mason)
PAIR_GAP = 6                 # ESTIMATE (view only): blocks between the two rings


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def python_curtain():
    """The Python ring, its walking level y 0, the gatehouse left out."""
    wd = Ward(WARD)
    w, own, _, _ = wd.build(ids=[i for i in RING_IDS if i not in LEFT_OUT], curtain=True,
                            variants={'curtain': VARIANT})
    out = World()
    for (x, y, z), blk in w.items():
        if y - wd.g >= -1:
            out.put(x, y - wd.g, z, blk.name, **blk.props)
    return out


def labels(b):
    x, h = b.box, b.box.height
    corner, seam = b.towers[0][0], [t for t, tw in b.towers if t.width == 6][0]   # front left; the left seam
    p = b.passage
    px = min(c[0] for c in p.cells)
    return [L(said(b, 'wall run'), (x.x0 + 20.5, h - 1.5, x.z0), side='right'),
            L(said(b, 'walls'), (x.x0 + 24.5, 2.5, x.z0 - 1), side='right'),
            L(said(b, 'walk'), (x.x0 + 52.5, h + 1.5, x.z0 - 1), side='right'),
            L(said(b, 'tower'), (corner.x0 + 4, corner.top - 1.5, corner.z0), side='left'),
            L(said(b, 'tower 2'), (seam.x0, seam.top - 1.5, seam.z0 + 2), side='left'),
            L(said(b, 'floor'), (corner.x1 + 0.5, h + 1.5, x.z0 + 1.5), side='right'),
            L(said(b, 'passage'), (px + 2, p.tall - 0.5, x.z0), side='right'),
            L(said(b, 'at'), (x.x0, 0, x.z0), side='left')]


def compare(b):
    w, dx = World(), b.site.width + PAIR_GAP
    for (x, y, z), blk in python_curtain().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        if y >= 0:                                      # the walls, not the site's grass (the Python has none)
            w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L(f'Python: castlekit, ward 1 ({VARIANT} field face; gatehouse left out)',
                   (x.x0 - 2, 12, x.z0 + 4), side='left'),
                 L('Mason: curtain.mason', (x.x1 + dx + 2, 12, x.z0 + 4), side='right')])
    render(w, iso('front-left'), 'out/curtain_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Curtain wall: the Python ring and the same in Mason', min_long_side=max(2400, canvas(labs)))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    render(b.world, iso('front-left'), 'out/curtain_mason_iso.png', style=Style(ao=0.3),
           title='Curtain wall in Mason (curtain.mason)', labels=lab, min_long_side=max(2400, canvas(lab)))
    compare(b)


if __name__ == '__main__':
    main()
