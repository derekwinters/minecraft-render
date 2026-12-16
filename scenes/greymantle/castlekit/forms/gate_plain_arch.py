"""Gate form 'plain_arch': no gate building, just an arched opening through
the curtain. The wall runs straight across at full thickness with its walk
over the top; the passage is as deep as the wall.

Measurements: width (the stretch of wall this form owns, centred on the
opening), opening_width, opening_height (None = the style's clear storey
height). Optional merlon_phase (set by the ward) keeps the merlons in step
with the curtain either side.
"""
from .. import parts as P

KIND = 'gate'
NAME = 'plain_arch'


def _dims(m, p):
    W, aw = m['width'], m['opening_width']
    ah = m['opening_height'] if m.get('opening_height') is not None else p.clear
    if (W - aw) % 2:
        raise ValueError(f'opening ({aw}) and wall stretch ({W}) widths must have the same parity')
    if ah + 2 > p.wall_walk:
        raise ValueError(f'opening height {ah} leaves no room under the walk (g + {p.wall_walk})')
    return W, aw, ah


def footprint(m, p):
    W, _, _ = _dims(m, p)
    return (0, W - 1, 0, p.wall_thick - 1)


def build(c, m, p):
    W, aw, ah = _dims(m, p)
    zb = p.wall_thick - 1
    P.wall_run(c, range(W), p, phase=m.get('merlon_phase', 0))
    ax0 = (W - aw) // 2
    ax1 = ax0 + aw - 1
    P.passage(c, ax0, ax1, 0, zb, 0, ah, lintel='wall')
    for zf, out in ((0, -1), (zb, 1)):
        mid = P.arch(c, ax0, ax1, 0, ah, zf, ring='accent_a', key='feature',
                     springer='accent_b_stairs', teeth='bars')
        if out < 0:
            P.torch(c, ax0 - 1, 2, zf + out, '+z')
            P.torch(c, ax1 + 1, 2, zf + out, '+z')
    xc = (ax0 + ax1 + 1) / 2
    return dict(
        footprint=(0, W - 1, 0, zb), passage=(ax0, ax1, 0, zb), opening=(aw, ah),
        passage_depth=p.wall_thick, wall_ends=(0, W - 1), walk=p.wall_walk, mid=mid, xc=xc,
        at=(xc, ah + 1, 0),
        accents=[('Arch voussoirs ({A})', (ax0 - 0.5, ah + 0.5, 0), 'left'),
                 ('Keystones (chiseled)', (xc, ah + 0.5, 0), 'left'),
                 ('Springers ({B})', (ax1 + 0.5, ah - 0.4, 0), 'right'),
                 ('Walk continues over the arch', (xc, p.wall_walk + 0.5, 1.5), 'right')])
