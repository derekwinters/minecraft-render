"""The Palespire store, written in Mason (store.mason, theme palespire.theme).

    python -m blockrender scenes/palespire/store/store_mason.py

writes out/palespire_store_iso.png (front-left), _iso_back.png (back-right),
_front.png and _side.png (elevations with rulers) and _section.png (the
front and left walls cut away: the storeys and the stairs), each label
quoting the line of store.mason it shows, as the Mason cottage's renders do
(scenes/greymantle/farmhouse_ranch/cottage_mason.py). It also exports the
build to out/palespire_store_3d/ (.litematic, .nbt, viewer, placement note).
Every dimension of the store is in store.mason; the numbers here only place
the export.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from blockrender import L, Style, iso, ortho, render     # noqa: E402
from blockrender.export import Placement, export          # noqa: E402
from blockrender.mason import compile_file               # noqa: E402
from blockrender.world import World                      # noqa: E402

MASON = os.path.join(HERE, 'store.mason')
TITLE = 'Palespire store in Mason (store.mason)'
GROUND_Y = 64            # ESTIMATE: in-game y of the hall's first wall row (no site given yet)
SITE_BLOCKS = {'grass_block', 'dirt'}   # the plot Mason lays round the house, left out of the export
VIEW_MARGIN = 4          # view only: blocks of the plot drawn round the hall (the whole 16 x 16 plot shrinks it)


def said(b, word):
    """The file's line for `word`, word for word, as a label's text."""
    return f"{b.words.get(word, word)}: {b.said[word]}"


def canvas(labs):
    """The image's long side: room for both label columns and the store between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(2400, 20 * sum(widest))


def view_world(b):
    """The build with only VIEW_MARGIN blocks of its plot round the hall, so the store fills the picture."""
    x, w, m = b.box, World(), VIEW_MARGIN
    for (px, py, pz), blk in b.world.items():
        if blk.name in SITE_BLOCKS and not (x.x0 - m <= px <= x.x1 + m and x.z0 - m <= pz <= x.z1 + m):
            continue
        w.put(px, py, pz, blk.name, **blk.props)
    return w


def window(b, wall, storey=0):
    """The lowest-left pane of a window in `wall` on `storey`: (x, y, z)."""
    x, y0 = b.box, b.box.storey_base(storey)
    pick = {'front': lambda q: q[2] == x.z0, 'back': lambda q: q[2] == x.z1,
            'left': lambda q: q[0] == x.x0, 'right': lambda q: q[0] == x.x1}[wall]
    cells = sorted(q for q in b.windows.cells if pick(q) and y0 <= q[1] < y0 + x.height)
    return cells[0], cells[-1]


def front_labels(b, view):
    x, r, t = b.box, b.roof, b.tower.box
    mid = (x.x0 + x.x1 + 1) / 2
    fx, _, fz = b.door.at['front']
    _, (wx, wy, wz) = window(b, 'front')
    up = x.storey_base(1)
    elev = view != 'iso'
    out = [
        L(said(b, 'theme'), (mid + 2, x.top + 5.5, x.z0), side='right'),
        L(said(b, 'box'), (x.x1 + 0.5, up + 2.5, x.z0 + (0 if elev else 4)), side='right'),
        L(said(b, 'door') + '  (front pair)', (fx + 1, x.base + 1, fz), side='right'),
        L(said(b, 'windows'), (wx + 0.5, wy + b.windows.tall / 2, wz), side='right'),
        L(said(b, 'trim') + '  (stone brick sills and lintels)', (wx + 0.5, wy + b.windows.tall + 0.5, wz), side='right'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (mid, r.ridge_y + 0.5, x.z0 - 1), side='right'),
        L(said(b, 'tower') + f'  (walls to y = {t.top}, top y = {b.tower.roof_y})',
          (t.x0 + 0.5, t.top - 3, t.z0) if elev else (t.x0, t.top - 2, t.z0 + 2.5), side='left'),
        L(said(b, 'storeys') + f'  (walls to y = {x.top})',
          (x.x0 + 0.5, up + 0.5, x.z0) if elev else (x.x0, up + 0.5, x.z0 + 7.5), side='left'),
        L('walls (theme): stone, stone bricks at the foot', (x.x0 + 2.5, x.base + 0.9, x.z0) if elev
          else (x.x0, x.base + 0.5, x.z0 + x.depth - 2.5), side='left'),
        L('corners (theme): stone bricks', (x.x0 + 0.5, x.base + 3.5, x.z0) if elev
          else (x.x0, x.base + 2.5, x.z1), side='left'),
    ]
    if elev:                                          # left leaders cross the y ruler: between its numbers
        out = [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side) if lb.side == 'left' else lb
               for lb in out]
    return out


def back_labels(b):
    x, r, t = b.box, b.roof, b.tower.box
    bx, _, bz = b.door.at['back']
    (rx, ry, rz), _ = window(b, 'right', 0)
    return [
        L(said(b, 'door') + '  (back pair: the goods door)', (bx + 1, x.base + 1, bz + 1), side='left'),
        L(said(b, 'windows') + '  (every wall, both storeys)', (rx + 1, ry + 1.5, rz + 1), side='right'),
        L(said(b, 'roof') + f'  (steep, from the theme)', (x.x1 - 3, r.ridge_y - 6, (x.z0 + x.z1) / 2),
          side='right'),
        L(said(b, 'tower') + f'  (hip roof, top y = {b.tower.roof_y})', (t.x0 + 2.5, b.tower.roof_y, t.z0 + 2.5),
          side='left'),
        L(said(b, 'site') + f'  (the {b.site.width} x {b.site.depth} plot)', (x.x1 + 2.5, -0.5, x.z1 + 2.5),
          side='right'),
    ]


def side_labels(b):
    x, r, t = b.box, b.roof, b.tower.box
    (lx, ly, lz), _ = window(b, 'left')
    return [
        L(said(b, 'box') + f'  ({x.depth} deep)', (x.x0, x.base + 0.5, (x.z0 + x.z1) / 2 + 2), side='right'),
        L(said(b, 'windows'), (lx, ly + 1.5, lz + 1), side='right'),
        L(said(b, 'roof') + f'  (ridge at y = {r.ridge_y})', (x.x0, r.ridge_y - 4, (x.z0 + x.z1 + 1) / 2 + 4),
          side='right'),
        L(said(b, 'tower') + f'  (top y = {b.tower.roof_y})', (t.x0, t.top - 1, t.z0 + 2.5), side='left'),
    ]


def section_labels(b, zcut):
    x, st = b.box, b.stairs
    sx, sy, sz = st.cells[len(st.cells) // 2]
    up = x.storey_base(1)
    return [
        L('shop (ground storey): netherite upgrades, netherrack, cobblestone and dirt, copper; room for more',
          (x.x1 - 3.5, x.base + 0.5, zcut), side='right'),
        L(f'stockroom (upper storey, floor at y = {up - 1})', (x.x1 - 3.5, up + 0.5, zcut), side='right'),
        L(said(b, 'stairs') + f'  (stone brick, along the {st.along} wall)', (sx + 0.5, sy + 0.5, sz + 0.5),
          side='left'),
        L('floor (theme): spruce', (x.x0 + 3.5, x.base - 0.5, zcut), side='left'),
        L(said(b, 'storeys') + f'  (floor between at y = {up - 1})', (x.x0 + 1.5, up - 0.5, zcut), side='left'),
    ]


def shot(world, cam, name, title, labs, **kw):
    render(world, cam, f'out/palespire_store_{name}.png', title=title, labels=labs, min_long_side=canvas(labs),
           **kw)


def export_store(b):
    """The build without the plot, the hall's front-left corner at x = z = 0 and its first wall row at
    GROUND_Y; x runs east and z south, so the front faces north."""
    w = World()
    for (px, py, pz), blk in b.world.items():
        if blk.name not in SITE_BLOCKS:
            w.put(px, py, pz, blk.name, **blk.props)
    x, t = b.box, b.tower
    note = (f'Palespire store, written in Mason (store.mason, theme palespire): a {x.width} x {x.depth} hall of '
            f'{x.storeys} storeys (walls to design y {x.top}, ridge y {b.roof.ridge_y}) with a {t.wide} x {t.wide} '
            f'tower at its front-left corner (top y {t.roof_y}). Design y 0 = in-game y {GROUND_Y} (the first wall '
            f'row; the floor is one below). Front faces north. Goods list USER; every size an estimate.')
    export(w, 'out/palespire_store_3d/palespire_store', ('litematic', 'nbt', 'html'),
           placement=Placement(offset=(-x.x0, GROUND_Y, -x.z0)), name='palespire_store',
           author='minecraft-render', title='Palespire store (Mason)', note=note)
    print(f'store: {len(w)} blocks exported')


def main():
    b = compile_file(MASON)
    x, vw = b.box, view_world(b)
    shot(vw, iso('front-left'), 'iso', TITLE, front_labels(b, 'iso'), style=Style(ao=0.3))
    shot(vw, iso('back-right'), 'iso_back', f'{TITLE}: from the back-right', back_labels(b),
         style=Style(ao=0.3))
    shot(vw, ortho('front'), 'front', f'{TITLE}: front elevation', front_labels(b, 'front'),
         ruler=True, grid=True)
    shot(vw, ortho('left'), 'side', f'{TITLE}: left side elevation', side_labels(b), ruler=True, grid=True)
    zcut = x.z0 + 1                                   # the front wall off, so the stairs show
    shot(vw, iso('front-left'), 'section', f'{TITLE}: front and left walls cut away',
         section_labels(b, zcut), style=Style(ao=0.3), clip={'z': (zcut, None), 'x': (x.x0 + 1, None)})
    export_store(b)


if __name__ == '__main__':
    main()
