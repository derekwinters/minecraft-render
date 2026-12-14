"""The logging hut and lumber store (buildings/logging_hut.json, form
logging_hut) built on its own 16 x 16 plot module, shared by the renders
(logging_hut_scene.py) and the export (logging_hut_export.py).

Every ward plot is taken, so the hut is not in wards/v10_ward.json: it is
built standalone in the module frame (x, z 0..15 from the module's -x / -z
corner, y 0 = walking level) with the style's pad layer (grass, gravel lanes
in the 2-block border) at y -1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.export import Placement         # noqa: E402
from castlekit import Building, Canvas, Style    # noqa: E402
from castlekit.ward import changed               # noqa: E402

STYLE = 'greymantle'
SPEC = 'logging_hut'
MODULE = 16                 # USER: plots are 16 x 16 (usable 12 x 12)
BORDER = 2                  # USER: 2-block border
WALK_Y = 93                 # USER: "y93 is my current ground level" (pad at Y 92)
# Where the module sits in the world. NOT decided: every ward plot is taken.
# PLACEHOLDER (ESTIMATE): the chunk just east of the ward's walls (ward chunks 164..168),
# in line with the gate row; change it to the real site. +z (the door side) points south.
SITE_CHUNK = (170, -14)


def placement():
    return Placement(offset=(SITE_CHUNK[0] * 16, WALK_Y, SITE_CHUNK[1] * 16), rotate=0)


def build(variant=None):
    """(world, info, building, own): the hut (with its basement) plus the module's
    pad layer. own = {'hut': positions the hut placed or changed, 'pad': pad layer
    positions kept}."""
    style = Style(STYLE)
    b = Building(SPEC, style, variant=variant)
    w = World()
    c = Canvas(w, (0, 0, 0), 0, b.roles)
    for x in range(MODULE):
        for z in range(MODULE):
            edge = not (BORDER <= x < MODULE - BORDER and BORDER <= z < MODULE - BORDER)
            c.put(x, -1, z, 'lane' if edge else 'pad')
    before = dict(w.blocks)
    info = b.form.build(c, b.m, style.p)
    hut = set(changed(w, before))
    style.weather(w)
    return w, info, b, {'hut': {p for p in hut if p in w.blocks},
                        'pad': {p for p in w.blocks if p not in hut}}


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


if __name__ == '__main__':
    w, info, b, own = build()
    print(len(w.blocks), 'blocks', info['box'], info['ridge'])
