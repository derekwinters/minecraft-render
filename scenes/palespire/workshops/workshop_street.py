"""Palespire workshops: the glassmaker, the brewery and the stonemason side by
side along a dirt path, with a castle tower at the left end for scale.

    python -m blockrender scenes/palespire/workshops/workshop_street.py

    out/palespire_workshops_street.png        the street from the front-left, labelled
    out/palespire_workshops_street_back.png   the street from the back-right

Each workshop is stamped from its Mason file (glassmaker.mason.yaml,
brewery.mason.yaml, stonemason.mason.yaml; blockrender/mason/stamp.py),
without its site's grass, the fronts on z 0; the tower is the castle's
(castle/tower.mason.yaml), stamped the same way. The workshops' own sizes are in their Mason files.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from blockrender import World, render, iso, L, Style   # noqa: E402
from blockrender.mason.stamp import stamp, stamped     # noqa: E402

STREET_GAP = 4           # ESTIMATE: blocks of grass between neighbours, outermost block to outermost block
PATH_Z = (-8, -6)        # ESTIMATE: the street, a 3-wide dirt path in front of the buildings (fronts at z 0)
SPURS = (('glassmaker', 5, 1), ('brewery', 7, 3), ('stonemason', 5, 3))   # ESTIMATE: a spur from the street to
#                          each front door: (building, its door's x from the hall's left, the spur's width)
GROUND_MARGIN = 3        # ESTIMATE (view only): grass round the street
PATH = 'dirt_path'
GRASS = 'grass_block'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
ISO_YAW = 38             # ESTIMATE (view only): turned a little toward the front, as the castle's views
ISO_PITCH = 26           # ESTIMATE (view only)
MIN_LONG = 1900          # px on the long side
STREET_SCALE = 22        # ESTIMATE (view only): px per block
SKY, SKY_FULL, SKY_SPAN = 0.7, 14, 4   # ESTIMATE (view only): as the castle's renders
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=SKY, sky_full=SKY_FULL, sky_span=SKY_SPAN)
BUILDINGS = ('glassmaker', 'brewery', 'stonemason')
TOWER = os.path.join(STYLE, 'castle', 'tower.mason.yaml')   # the castle's tower, for scale


def cam(view='front-left'):
    return iso(view, yaw=ISO_YAW, pitch=ISO_PITCH)


def street():
    """The tower and the three workshops left to right, fronts on z 0 ->
    (World, {name: x of its hall's left wall (the tower's own x 0)}, {name: its Mason info})."""
    w = World()
    tw, tb = stamped(TOWER)                         # its grass left out
    hx, hz = tb.box.x0, tb.box.z0                   # the tower's own x 0 and front in its site
    (x0, _, _), (x1, _, _) = tw.bounds()
    stamp(w, TOWER, at=(-x0, 0, -hz))
    placed, infos = {'tower': hx - x0}, {'tower': tb.gothic_tower}   # its pilasters standing out left of its x 0
    cursor = x1 - x0 + 1 + STREET_GAP
    for name in BUILDINGS:
        path = os.path.join(HERE, f'{name}.mason.yaml')
        bw, b = stamped(path)
        hx, hz = b.box.x0, b.box.z0                     # the hall's front-left corner in its site
        lo = min(x for x, _, _ in bw.blocks) - hx       # its leftmost block, from the hall's left wall
        hi = max(x for x, _, _ in bw.blocks) - hx
        dx = cursor - lo
        stamp(w, path, at=(dx - hx, 0, -hz))
        placed[name], infos[name] = dx, b.workshop_hall
        infos[name]['top'] = max(y for _, y, _ in bw.blocks)
        cursor = hi + dx + 1 + STREET_GAP
    (bx0, _, bz0), (bx1, _, bz1) = w.bounds()
    w.fill(bx0 - GROUND_MARGIN, -1, PATH_Z[0], bx1 + GROUND_MARGIN, -1, PATH_Z[1], PATH)
    for name, u, wide in SPURS:
        for z in range(PATH_Z[1] + 1, -1):
            for k in range(-(wide // 2), wide // 2 + 1):
                w.put(placed[name] + u + k, -1, z, PATH)
    (gx0, _, gz0), (gx1, _, gz1) = w.bounds()
    for x in range(gx0 - GROUND_MARGIN, gx1 + GROUND_MARGIN + 1):
        for z in range(gz0 - GROUND_MARGIN, gz1 + GROUND_MARGIN + 1):
            if (x, -1, z) not in w:
                w.put(x, -1, z, GRASS)
    return w, placed, infos


def main():
    w, placed, infos = street()
    t, g, b, s = (placed[k] for k in ('tower',) + BUILDINGS)
    gi, bi, si = (infos[k] for k in BUILDINGS)
    tower = infos['tower']
    tx = t + tower.wide / 2
    note = (f'Left to right: a castle tower ({tower.wide} x {tower.deep}, 54 tall) for scale, the glassmaker (to y '
            f'{gi["top"]}), the brewery (flue to y {bi["flue_top"]}) and the stonemason (to y {si["top"]}), '
            f'{STREET_GAP} blocks apart along a 3-wide path. One or two storeys each, well under the castle.')
    render(w, cam(), 'out/palespire_workshops_street.png', title='Palespire workshops: a little street by the castle',
           note=note, scale=STREET_SCALE, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Castle tower, {tower.wide} wide, 54 tall (tower.mason.yaml)', (tx, 40, 0), side='left'),
               L('Glassmaker: stained glass, two kilns', (g + 5.5, 8.5, 0), side='left'),
               L('Kiln stacks', (g - 1.5, gi['stack_top'], 2.5), side='left'),
               L('Brewery: round tower, smoking spire', (b + 0.5, bi['spire_tip'] - 2, -1.5), side='right'),
               L('Brewhouse hall', (b + 7.5, 3.5, 0), side='right'),
               L('Stonemason: open work bay', (s + 5.5, 3, 0), side='right'),
               L('Stone yard and gantry crane', (s + si['crane_x'] + 0.5, si['crane_top'] + 1, 3.5), side='right'),
               L('The street: a dirt path', (s + 8.5, 0, PATH_Z[0] + 1.5), side='right'),
           ])
    render(w, cam('back-right'), 'out/palespire_workshops_street_back.png',
           title='Palespire workshops, from the back-right', scale=STREET_SCALE, min_long_side=MIN_LONG, style=style,
           note='The backs: a door in each, the stone yard\'s wall, the brewery tower over its hall.',
           labels=[
               L('Stone yard', (s + 16.5, 1, 8), side='left'),
               L('Stonemason', (s + 5.5, 4, 9), side='left'),
               L('Brewery', (b + 5.5, 4, 9), side='right'),
               L('Glassmaker', (g + 5.5, 4, 9), side='right'),
               L('Castle tower', (t + 5.5, 20, 11), side='right'),
           ])


if __name__ == '__main__':
    main()
