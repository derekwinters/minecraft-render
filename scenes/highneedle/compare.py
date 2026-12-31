"""Highneedle comparison sheet: the four small buildings side by side, from one
camera at one scale (the style's headline picture).

    python -m blockrender scenes/highneedle/compare.py

Each building is the module's own build() (house/, chapel/, turret/, shop/),
stamped along x with a gap between them on one grass strip.

Writes out/highneedle_compare.png (front-left), out/highneedle_compare_back.png
(back-right) and out/highneedle_compare_front.png (front elevations).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import highneedle_kit as K                   # noqa: E402
import roles                                 # noqa: E402
from blockrender import World, L, iso, ortho, render  # noqa: E402

GAP = 7               # blocks of grass between two buildings (ESTIMATE, a picture choice)
ORDER = [             # (module folder, label)
    ('house', 'House: 7 x 9, two storeys, a round corner turret'),
    ('shop', 'Shop: 11 x 9, a jettied half-timbered upper storey'),
    ('chapel', 'Chapel: 9 x 15 with a round apse and a belfry'),
    ('turret', 'Lookout turret: 7 across, a spiral stair, 39 tall'),
]


def load(name):
    path = os.path.join(HERE, name, f'{name}.py')
    spec = importlib.util.spec_from_file_location(f'highneedle_{name}', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(P=None):
    P = P or roles.palette()
    w = World()
    tops = []
    x = 0
    for name, label in ORDER:
        b = load(name).build(P)
        b = b[0] if isinstance(b, tuple) else b
        blocks = [(p, blk) for p, blk in b.items()
                  if not (p[1] == -1 and blk.name == P['ground'])]
        xs = [p[0] for p, _ in blocks]
        dx = x - min(xs)
        top = max(blocks, key=lambda pb: pb[0][1])[0]
        for (bx, by, bz), blk in blocks:
            w.put(bx + dx, by, bz, blk.name, **blk.props)
        tops.append((label, (top[0] + dx + 0.5, top[1] + 0.5, top[2] + 0.5)))
        x = max(xs) + dx + 1 + GAP
    zs = [p[2] for p, _ in w.items()]
    K.ground(w, P, -2, x - GAP + 1, min(zs) - 1, max(zs) + 1)
    return w, tops


if __name__ == '__main__':
    world, tops = build()
    labels = [L(t, p, side='right' if i < 2 else 'left') for i, (t, p) in enumerate(tops)]
    render(world, iso('front-left'), 'out/highneedle_compare.png', labels=labels,
           title='Highneedle: four small buildings, one scale (Nightstone Moon palette)',
           min_long_side=2600)
    render(world, iso('back-right'), 'out/highneedle_compare_back.png',
           title='Highneedle: the four from the back-right', min_long_side=2600)
    render(world, ortho('front'), 'out/highneedle_compare_front.png', ruler=True,
           title='Highneedle: front elevations at one scale', min_long_side=2600)
