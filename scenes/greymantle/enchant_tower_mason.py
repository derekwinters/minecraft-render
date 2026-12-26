"""The enchanting bell tower written in Mason (enchant_tower.mason), beside the Python one.

    python -m blockrender scenes/greymantle/enchant_tower_mason.py

writes out/enchant_tower_mason_iso.png, each label quoting the line of
enchant_tower.mason it shows, and out/enchant_tower_mason_compare.png:
the Python tower (enchant_tower_spec.py's: castlekit, the v10 ward's
`enchant` plot) on the left and the Mason one on the right, each on its
own 16 x 16 plot, same camera. Every dimension is in enchant_tower.mason;
the Python tower is not changed.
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

MASON = os.path.join(HERE, 'enchant_tower.mason')
WARD, BUILDING = 'v10_ward', 'enchant'   # as enchant_tower_spec.py
PLOT = 16                    # the tower's plot, 16 x 16 (USER)
PAIR_GAP = 4                 # ESTIMATE (view only): blocks between the two plots


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def python_tower():
    """The Python tower's own blocks on its plot, its walking level y 0."""
    wd = Ward(WARD)
    w, own, _, _ = wd.build(ids=[BUILDING])
    ox, oz = wd.module_box(BUILDING)[0], wd.module_box(BUILDING)[2]
    out = World()
    for x in range(PLOT):                               # the plot's grass, as Mason's site
        for z in range(PLOT):
            out.put(x, -1, z, 'grass_block')
    for x, y, z in own[BUILDING]:
        blk = w.get(x, y, z)
        if blk and y - wd.g >= -1:
            out.put(x - ox, y - wd.g, z - oz, blk.name, **blk.props)
    return out


def labels(b):
    x, r = b.box, b.roof
    mx = x.x0 + x.width // 2
    return [L(said(b, 'roof') + f'  (point at y = {r.ridge_y})', (mx + 0.5, r.ridge_y - 4, x.z0 + 3), side='left'),
            L(said(b, 'box') + f'  (walls to y = {x.top})', (x.x0 + 3.5, x.storey_base(3) + 2.5, x.z0), side='left'),
            L(said(b, 'plan'), (x.x0 + 1.5, x.storey_base(2) + 2.5, x.z0 + 2), side='left'),
            L(said(b, 'storeys'), (x.x0, x.storey_base(1) + 2.5, x.z0 + 5.5), side='left'),
            L(said(b, 'floor'), (x.x0 + 7.5, x.storey_base(3) - 0.5, x.z0), side='right'),
            L(said(b, 'walls'), (x.x0 + 6.5, x.storey_base(2) - 1.5, x.z0), side='right'),
            L(said(b, 'windows'), (mx + 0.5, x.storey_base(1) + 2, x.z0), side='right'),
            L(said(b, 'door'), (mx + 0.5, x.base + 1, x.z0), side='right'),
            L(said(b, 'theme') + '  (weathered stone, cobblestone foot, dark oak door)',
              (x.x0 + 5.5, x.base + 0.5, x.z0), side='right')]


def compare(b):
    w, dx = World(), PLOT + PAIR_GAP
    for (x, y, z), blk in python_tower().items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    x = b.box
    labs = wrap([L('Python: enchant_tower_spec.py (quoins, purple glass, bell, rooms)', (x.x0, 12.5, x.z0 + 5.5),
                   side='left'),
                 L('Mason: enchant_tower.mason', (x.x1 + dx + 0.5, 12.5, x.z0 + 5.5), side='right')])
    render(w, iso('front-left'), 'out/enchant_tower_mason_compare.png', style=Style(ao=0.3), labels=labs,
           title='Enchanting tower: the Python tower and the same form in Mason', min_long_side=canvas(labs))


def main():
    b = compile_file(MASON)
    lab = wrap(labels(b))
    render(b.world, iso('front-left'), 'out/enchant_tower_mason_iso.png', style=Style(ao=0.3),
           title='Enchanting tower in Mason (enchant_tower.mason)', labels=lab, min_long_side=canvas(lab))
    compare(b)


if __name__ == '__main__':
    main()
