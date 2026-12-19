"""Ward stone bridge on the world grid: concept renders.

    python -m blockrender scenes/greymantle/bridges/ward-stone/bridge_grid.py

    out/ward_bridge_grid_short_iso.png    short span placed on the grid, from downstream left
    out/ward_bridge_grid_short_front.png  the same, front elevation with in-game x and y rulers

The approved bridge (bridge.py, flat deck) placed with build(..., grid=True,
origin=grid_origin(arches, west_x)): the bank-end gateposts stand on world x
divisible by POST_GRID, and a surface post (built like a gatepost) stands in the
parapet line on both faces at every multiple of POST_GRID between them; only
posts on a multiple of LIGHT_GRID carry a lantern. With the west gatepost on
x = 100 (GRID_WEST_X) the east one is on 120 and the surface posts on 105, 110
and 115: lanterns on 100, 110 and 120.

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
GUIDE_LIFT = 2.0         # ESTIMATE (view only): guides run this far above the lanterns
GUIDE_GAP = 0.3          # ESTIMATE (view only): gap between a post's lantern top and its guide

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
    5 (grey) or 0 (gold) along the bridge, on face row z, in two pieces that leave
    the posts clear: from y0 up to the paving row under the posts, and from just
    above the lantern row (y1) up GUIDE_LIFT."""
    ox = info['origin'][0]
    xa, xb = info['wing']
    out = []
    for x in range(ox + xa, ox + xb + 1):
        if x % B.POST_GRID:
            continue
        col = GOLD if x % B.LIGHT_GRID == 0 else GREY_LINE
        foot = info['walk'][x - ox] - 1                  # paving row (cornice on the face)
        out.append(((x + 0.5, y0, z), (x + 0.5, foot, z), col))
        out.append(((x + 0.5, y1 + GUIDE_GAP, z), (x + 0.5, y1 + GUIDE_LIFT, z), col))
    return out


def _sub(info, w):
    gates = _posts(info)
    surf = sorted({p[3] for p in info['surface_posts']})
    lit = sorted({p[3] for p in info['posts'] + info['surface_posts'] if p[4]})
    return (f'The approved bridge with gateposts on world x = {gates[0]} and {gates[-1]} and a '
            f'surface post on both faces at every x divisible by {B.POST_GRID} between them '
            f'(x = {", ".join(map(str, surf))}), built like the gateposts and taking that '
            f'column\'s merlon or crenel.\nLanterns only on x ending in 0 '
            f'(x = {", ".join(map(str, lit))}). Every other block as approved. '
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
    top = D + B.END_POST_H + 0.5                         # a gatepost's lantern
    stop = D + B.SURFACE_POST_H + 0.5                    # a surface post's lantern / cap
    surf = sorted({p[0] for p in info['surface_posts']})
    mid = (len(surf) - 1) // 2                           # labels: west half left, rest right

    def side(k):
        return 'left' if k < mid or (k == mid and len(surf) % 2) else 'right'

    def sat(x, z):                                       # a surface post's lantern or cap
        return at(x + 0.5, stop if lamp(x) == 'lantern' else stop - 1, z)

    def stext(x):
        return f'Surface post on x = {ox + x}: {lamp(x)}'
    iso_labels = [
        L(f'West gatepost on x = {wa}: {lamp(xa)}', at(xa + 0.5, top, 0.5), 'left'),
        L('Crenellated parapet between the posts: as approved', at(xa + 4.5, D + 1.5, 0), 'left'),
        L(f'Arch, {info["span"]} clear: as approved', at(s0 + 1.5, S + 2.5, 0), 'left'),
        L(f'East gatepost on x = {wb}: {lamp(xb)}', at(xb + 0.5, top, 0.5), 'right'),
        L(f'Upstream face: the same posts, x = {", ".join(str(ox + x) for x in surf)}',
          sat(surf[-1], W - 0.5), 'right'),
    ] + [L(stext(x), sat(x, 0), side(k))
         for k, x in enumerate(surf)]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_bridge_grid_{name}_iso.png',
           style=style, scale=p['scale'], title=p['title'], note=sub, labels=iso_labels)
    z0 = p['clip_z']
    render(w, ortho('front'), f'{OUT}/ward_bridge_grid_{name}_front.png', style=style,
           scale=p['scale_front'], ruler=True, grid=True, clip={'z': (z0, None)},
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y',
           ruler_hfmt=lambda x: str(x) if x % B.POST_GRID == 0 else '',
           ruler_htitle='in-game X (along the bridge)', ruler_major=B.LIGHT_GRID,
           guides=_guides(info, B.SEABED, D + B.END_POST_H + 1, z0),
           title=p['front_title'],
           note=(f'Dashed: world x ending in 0 (gold, posts with lanterns) and in 5 (grey, '
                 f'posts without), stopped short of the posts.\n{sub}'),
           labels=[
               L(f'Gatepost on x = {wa}: {lamp(xa)}', at(xa + 0.5, top, 0), 'left'),
               L(f'Gatepost on x = {wb}: {lamp(xb)}', at(xb + 0.5, top, 0), 'right'),
               L(f'Water surface y={B.WATER_SURFACE}', at((s0 + s1) / 2 + 0.5, B.WATER_SURFACE, z0), 'right'),
           ] + [L(stext(x), sat(x, 0), side(k))
                for k, x in enumerate(surf)])


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, p in PLACEMENTS.items():
        views(name, p)


if __name__ == '__main__':
    main()
