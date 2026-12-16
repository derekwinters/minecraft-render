"""Farmhouse form 'cottage': the approved kit cottage (farmhouse_ranch/cottage_kit.py, the
dormer cottage with its interior and the stonemason-style storage cellar under the whole
16 x 16 plot) as a ward plot building, so the ward draws the same blocks the cottage's own
scenes and 3D files use.

m['design'] picks the finish: 'base' (spruce) or 'a' (white pale oak), the keys of
cottage_kit.DESIGNS. The cottage kit draws literal block ids, so the form draws through a
Canvas on the same world and origin with an identity role resolver. The yard's grass is laid
over the usable area first, as exterior_kit.assemble does for the standalone plot.

Frame: the plot's own (x, z 0..15 from its -x / -z corner, front = -z), y 0 = the walking
level. Place it standalone with clear_below (the cellar is dug under the plot)."""
import os
import sys

from ..canvas import Canvas

KIND = 'farmhouse'
NAME = 'cottage'

_KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    'farmhouse_ranch')


def _ck():
    """cottage_kit, imported on first use (it imports castlekit itself)."""
    if _KIT not in sys.path:
        sys.path.insert(0, _KIT)
    import cottage_kit
    return cottage_kit


def footprint(m, p):
    ck = _ck()
    x0, x1, _, z1 = ck.BODY
    pz0 = ck.S.D1_PORCH[2]
    u0, u1 = m['usable']
    if not (u0 <= x0 and x1 <= u1 and u0 <= pz0 and z1 <= u1):
        raise ValueError(f'cottage {x0}..{x1} x {pz0}..{z1} does not fit the usable area {u0}..{u1}')
    return (x0, x1, pz0, z1)


def build(c, m, p):
    ck = _ck()
    key = m['design']
    if key not in ck.DESIGNS:
        raise KeyError(f'no cottage design {key!r}; have: {", ".join(ck.DESIGNS)}')
    lc = Canvas(c.world, c.origin, c.rotate, lambda name: name, c.axes)
    u0, u1 = m['usable']
    for x in range(u0, u1 + 1):
        for z in range(u0, u1 + 1):
            lc.put(x, -1, z, 'grass_block')
    info = ck.builder(key)(lc)
    fp = footprint(m, p)
    dx, dz = info['door']
    return dict(info, footprint=fp, top=ck.S.D1_WALL_TOP, door=(dx + 0.5, ck.F, dz),
                at=(dx + 0.5, ck.F + 2.0, dz), cellar_box=ck.CELLAR, basement_y=ck.B,
                accents=[('Front porch and door onto the lane', (dx + 0.5, ck.F + 1.0, fp[2]), 'left'),
                         ('Two dormers in the half storey', (5.5, ck.S.D1_DORMER_WIN_Y + 1.0, ck.BODY[2]),
                          'right'),
                         ('Chimney (kitchen hearth)', (ck.CHIMNEY[0] + 0.5, info['stack_top'] + 0.5,
                                                      ck.CHIMNEY[1] + 0.5), 'right'),
                         ('Storage cellar under the whole plot', (ck.CELLAR[0], ck.B + 1.0, 8.0), 'left')])
