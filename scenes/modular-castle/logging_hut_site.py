"""The logging hut and lumber store (buildings/logging_hut.json, form
logging_hut) built on its own 16 x 16 plot module, shared by the renders
(logging_hut_scene.py) and the export (logging_hut_export.py).

The hut is a standalone 16 x 16 plot module; it is not in ward 1
(wards/v10_ward.json, whose layout is final, USER Dec 2026) and has no world
site set. It is built standalone in the module frame (x, z 0..15 from the module's -x / -z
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
import logging_hut_decor                         # noqa: E402

STYLE = 'greymantle'
SPEC = 'logging_hut'
MODULE = 16                 # USER: plots are 16 x 16 (usable 12 x 12)
BORDER = 2                  # USER: 2-block border
WALK_Y = 93                 # USER: "y93 is my current ground level" (pad at Y 92)
# Where the module sits in the world: NOT SET. The hut is a standalone plot module, not
# in ward 1 (USER, Dec 2026). The export uses the MODULE FRAME: X and Z count from the
# plot's north-west corner (X 0, Z 0), Y is world Y with the ground at WALK_Y. To give it
# a world site, set PLOT_CORNER to the plot's world (X, Z).
# +z (the door side) points south.
PLOT_CORNER = (0, 0)        # module frame, NOT a world site


def placement():
    return Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1]), rotate=0)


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
    cellar = {p: b for p, b in w.blocks.items() if p[1] <= -2}
    style.weather(w)                               # weathering is for the hut above grade:
    w.blocks.update(cellar)                        # the storage cellar stays plain stone (as the ward's)
    before = dict(w.blocks)
    logging_hut_decor.logging_hut(w, info, b)      # warm trim: frame, shutters, pots (roles)
    hut |= set(changed(w, before))
    return w, info, b, {'hut': {p for p in hut if p in w.blocks},
                        'pad': {p for p in w.blocks if p not in hut}}


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


if __name__ == '__main__':
    w, info, b, own = build()
    print(len(w.blocks), 'blocks', info['box'], info['ridge'])
