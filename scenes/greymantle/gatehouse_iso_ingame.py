"""The gatehouse (v2: 12-wide body, 4-wide passage centred between two
blocks) in 3D, seen from OUTSIDE the ward the way the player sees it in game:
standing north of the gate, east on the LEFT.

The design frame is the world's (design +x is world X, east) and blockrender
draws it as the game does (facing south, east is on your left), so the built
world is drawn straight, from its front-right corner (iso 'front-right': at
design +x, -z, the north-east); the picture is not mirrored relative to the
game. The label points below are worked out in the frame mirrored across the
gatehouse's centre line (x' = S - x, east tower on the low side, as the view
reads left to right) and mapped back with P(). Labels print world coordinates.

Blocks come from gatehouse_guide.build() (kit.foundation + kit.gatehouse +
curtain stubs); world mapping from gatehouse_world.py.

    GATEHOUSE_WALK_Y=93 python -m blockrender scenes/greymantle/gatehouse_iso_ingame.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # USER: "y93 is my current ground level"

import gatehouse_guide as GG                     # noqa: E402
import gatehouse_world as GW                     # noqa: E402
import kit as K                                  # noqa: E402
from blockrender import World, render, iso, L, Style   # noqa: E402

# ---------------------------------------------------------------- inputs
OUT = os.environ.get('GATEHOUSE_ISO_OUT', 'out/gatehouse_v2_iso_north.png')
YAW = 15                    # ESTIMATE (view only): camera turn
SCALE = 34                  # ESTIMATE (view only): px per block
LABEL_SIZE = 30             # ESTIMATE (view only): label font px

# ---------------------------------------------------------------- label frame
S = GG.X0 + GG.X1           # design column x <-> mirrored column x' = S - x (the gatehouse maps onto itself)


def P(q):
    """A continuous point in the mirrored label frame -> the design (world) frame: column x'
    spans [x', x' + 1], design column S - x' spans [S - x', S - x' + 1]."""
    return (S + 1 - q[0], q[1], q[2])


def WX(xm):
    """World X of mirrored design column x'."""
    return GW.xz(S - xm, 0)[0]


def main():
    w, gate, cur, info, ground0 = GG.build()
    full = GG.sub(w, lambda q: q in gate or q in cur)
    ter = GG.terrain(w, ground0, set(full.blocks))
    both = World()
    both.blocks = dict(ter.blocks)
    both.blocks.update(full.blocks)
    g, bz0, bz1, tz0 = GG.G, GG.BZ0, GG.BZ1, GG.TZ0
    # mirrored extents: x' runs the other way, the centre edge stays at XC
    ax0, ax1 = S - GG.AX1, S - GG.AX0
    x0, x1 = S - GG.X1, S - GG.X0
    xc = GG.XC
    cl = (xc - 1, xc) if float(xc).is_integer() else (int(xc),)
    clt = (f'between X {WX(int(xc))} | {WX(int(xc) - 1)}' if len(cl) == 2 else
           f'X {WX(int(xc))}')
    wE, wW = WX(x0), WX(x1)                 # east tower is now on the left
    labels = [
        L(f'Passage {K.ARCH_W} wide x {K.ARCH_H} high: X {WX(ax1)}..{WX(ax0)}, '
          f'Y {GW.Y(g)}..{GW.Y(g + K.ARCH_H - 1)}', (xc, g + 1, bz0), 'right'),
        L(f'Gate centre line {clt}', (xc, g, tz0 - 2), 'right'),
        L(f'Keystone pair (chiseled), X {WX(int(xc))} and {WX(int(xc) - 1)}, '
          f'Y {GW.Y(g + K.ARCH_H)}', (xc, g + K.ARCH_H + 0.5, bz0), 'left'),
        L(f'Arch tip pair (diorite), Y {GW.Y(g + K.ARCH_H + 1)}', (xc, g + K.ARCH_H + 1.5, bz0),
          'right'),
        L(f'Jambs X {WX(ax1 + 1)} / {WX(ax0 - 1)} (diorite)', (ax0 - 0.5, g + 2.5, bz0), 'left'),
        L(f'Springers + 2 iron bars, Y {GW.Y(g + K.ARCH_H - 1)}',
          (ax1 + 0.5, g + K.ARCH_H - 0.4, bz0), 'right'),
        L(f'East tower X {WX(x0 + K.GATE_TOWER - 1)}..{wE}, Z {GW.fz(tz0)}..{GW.fz(bz0)}',
          (x0 + 1.5, GG.TT - 3, tz0), 'left'),
        L(f'West tower X {wW}..{WX(x1 - K.GATE_TOWER + 1)}', (x1 - 1.5, GG.TT - 3, tz0), 'right'),
        L(f'Body {K.GATE_W} x {K.GATE_D}: X {wW}..{wE}, Z {GW.fz(bz0)}..{GW.fz(bz1)}',
          (x1 - 3.5, g + 8, bz0), 'right'),
        L(f'Walk door, east wall X {wE}, Y {GW.Y(GG.WALK)}..{GW.Y(GG.WALK + 2)}',
          (x0, GG.WALK + 1.5, GG.WALK_Z[0] + 1), 'left'),
        L('Banner pair over the gate', (xc, g + 9.5, bz0 - 1), 'left'),
        L(f'Foundation top Y {GW.Y(g - 1)}', (x0 + 3.5, g - 0.5, tz0 + 1), 'left'),
    ]
    labels = [L(lb.text, P(lb.at), lb.side) for lb in labels]
    guides = [(P((xc, g + 0.02, tz0 - 4)), P((xc, g + 0.02, bz1 + 2)), (200, 30, 30))]
    render(both, iso('front-right', yaw=YAW), OUT, labels=labels, scale=SCALE, guides=guides,
           compass={'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'},
           style=Style(label_size=LABEL_SIZE, label_gap=14),
           title=f'Gatehouse v2 from outside (north-east), as in game: east on the left. '
                 f'4-wide gate centred {clt}',
           note='Drawn as seen in game. Red dashed line: the centre line on '
                'the ground. Stone-brick mix is random.')
    print(OUT)


if __name__ == '__main__':
    main()
