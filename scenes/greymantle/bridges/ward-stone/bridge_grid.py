"""Ward stone bridge on the world grid: concept renders.

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_grid.py

    out/ward_bridge_grid_short_iso.png    short span placed on the grid, from downstream left
    out/ward_bridge_grid_short_front.png  the same, front elevation with in-game x and y rulers

The approved bridge (bridge.py, flat deck), unchanged, placed with
build(..., grid=True, origin=grid_origin(arches, west_x)): its posts stand on
world x divisible by POST_GRID and only posts on a multiple of LIGHT_GRID keep
their lantern. The short span's gateposts are 20 apart, so the west one on any
x ending in 0 (GRID_WEST_X = 100) puts the east one on 120: both lit.

To add another placement (e.g. the long span once its post spacing fits the
grid), add an entry to PLACEMENTS and an outputs entry in style.toml.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                       # noqa: E402
from bridge_concept import (OUT, ISO_YAW, ISO_PITCH, SC_SHORT, SC_SHORT_FRONT,   # noqa: E402
                            style, yfmt)
from blockrender import render, iso, ortho, L            # noqa: E402

D, S, W = B.DECK_TOP, B.SPRING, B.DECK_W
GOLD = (196, 150, 40)    # ESTIMATE (view only): guide colour, x ending in 0 (lantern lines)
GREY_LINE = (120, 120, 120)   # ESTIMATE (view only): guide colour, x ending in 5
GUIDE_LIFT = 1.0         # ESTIMATE (view only): guides run this far above the gatepost lanterns

# name -> placement; each entry renders out/ward_bridge_grid_<name>_iso.png and _front.png
PLACEMENTS = {
    'short': dict(arches=(B.SHORT_SPAN,),   # COUNT: the approved short span
                  west_x=B.GRID_WEST_X,     # ESTIMATE: west gatepost on x = 100, east on 120
                  title='Ward stone bridge, short span, on the world grid',
                  front_title='Short span on the grid: front elevation, in-game X and Y',
                  scale=SC_SHORT, scale_front=SC_SHORT_FRONT,
                  clip_z=-1),               # ESTIMATE (view only): front cut 1 block in front
    # The long span's posts are 16, 14, 16 apart (LONG_ARCHES), so it cannot sit on the
    # grid yet; build(..., grid=True) raises until its spacing is settled.
}


def _posts(info, z=0, lit=None):
    """World x of the posts on face row z (lit: only lit / unlit ones), west to east."""
    return sorted({p[3] for p in info['posts'] if p[1] == z and (lit is None or p[4] == lit)})


def _guides(info, y0, y1, z):
    """Dashed vertical lines through the middle of every world-x column ending in
    5 (grey) or 0 (gold) along the bridge, from y0 to y1, on face row z."""
    ox = info['origin'][0]
    xa, xb = info['wing']
    return [((x + 0.5, y0, z), (x + 0.5, y1, z), GOLD if x % B.LIGHT_GRID == 0 else GREY_LINE)
            for x in range(ox + xa, ox + xb + 1) if x % B.POST_GRID == 0]


def _sub(info, w):
    xs = _posts(info)
    lit = _posts(info, lit=True)
    gaps = ', '.join(str(b - a) for a, b in zip(xs, xs[1:]))
    return (f'The approved bridge, unchanged, west gatepost on world x={xs[0]}: posts on x = '
            f'{", ".join(map(str, xs))} (gaps {gaps}), every one a multiple of {B.POST_GRID}; '
            f'lanterns on x = {", ".join(map(str, lit))} (ending in 0). '
            f'{len(w.blocks)} blocks with terrain; walking level y={D}')


def views(name, p):
    arches = p['arches']
    origin = B.grid_origin(arches, p['west_x'])
    w, info = B.build(arches, origin=origin, grid=True)
    ox = origin[0]
    xa, xb = info['wing']
    s0, s1 = info['spans'][0]
    wa, wb = ox + xa, ox + xb

    def at(x, y, z):                                     # bridge-local point -> world
        return (ox + x, y, z)

    def lamp(x):
        return 'lantern' if (ox + x) % B.LIGHT_GRID == 0 else 'no lantern'
    sub = _sub(info, w)
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_grid_{name}_iso.png',
           style=style, scale=p['scale'], title=p['title'], note=sub,
           labels=[
               L(f'West gatepost on x = {wa}: {lamp(xa)}', at(xa + 0.5, D + B.END_POST_H + 0.5, 0.5), 'left'),
               L('Crenellated parapet, diorite coping: as approved', at(xa + 4.5, D + 1.5, 0), 'left'),
               L(f'Arch, {info["span"]} clear: as approved', at(s0 + 1.5, S + 2.5, 0), 'left'),
               L(f'East gatepost on x = {wb}: {lamp(xb)}', at(xb + 0.5, D + B.END_POST_H + 0.5, 0.5), 'right'),
               L(f'Upstream gatepost, also on x = {wb}: {lamp(xb)}',
                 at(xb + 0.5, D + B.END_POST_H + 0.5, W - 0.5), 'right'),
           ])
    z0 = p['clip_z']
    render(w, ortho('front'), f'{OUT}/ward_bridge_grid_{name}_front.png', style=style,
           scale=p['scale_front'], ruler=True, grid=True, clip={'z': (z0, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % B.POST_GRID == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=B.LIGHT_GRID,
           guides=_guides(info, B.SEABED, D + B.END_POST_H + 1 + GUIDE_LIFT, z0),
           title=p['front_title'],
           note=(f'Dashed: world x ending in 0 (gold, posts with lanterns) and in 5 (grey, '
                 f'where posts may stand). {sub}'),
           labels=[
               L(f'Gatepost on x = {wa} (ends in 0): {lamp(xa)}', at(xa + 0.5, D + B.END_POST_H + 0.5, 0), 'left'),
               L(f'Gatepost on x = {wb} (ends in 0): {lamp(xb)}', at(xb + 0.5, D + B.END_POST_H + 0.5, 0), 'right'),
               L(f'Water surface y={B.WATER_SURFACE}', at((s0 + s1) / 2 + 0.5, B.WATER_SURFACE, z0), 'right'),
           ])


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, p in PLACEMENTS.items():
        views(name, p)


if __name__ == '__main__':
    main()
