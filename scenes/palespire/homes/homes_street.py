"""Palespire homes side by side: the cottage, the family house, the
apartments and the townhouse along a dirt path, with the tower hall at the low-x end for scale
(drawn on the right, world-true, the tallest house furthest from the eye).

    python -m blockrender scenes/palespire/homes/homes_street.py

    out/palespire_homes_street.png         the three homes and the tower hall from the front-left, labelled
    out/palespire_homes_street_front.png   the same row as a front elevation with block rulers: the heights side by side

Each building is stamped from its Mason file (cottage.mason.yaml,
family_house.mason.yaml, apartments.mason.yaml, townhouse.mason.yaml and
../tower_hall/tower_hall.mason.yaml; blockrender/mason/stamp.py), without
its site's grass, the fronts of the houses on z 0 (the apartments' stair
turret stands in front of its front). The homes' own sizes are
in their Mason files.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.mason.stamp import stamp, stamped            # noqa: E402

STREET_GAP = 4           # ESTIMATE: blocks of grass between neighbours, outermost block to outermost block
PATH_Z = (-11, -9)       # ESTIMATE: the street, a 3-wide dirt path in front of the buildings (fronts at z 0), clear
#                          of the apartments' turret (7 deep in front of its front)
GROUND_MARGIN = 3        # ESTIMATE (view only): grass round the street
PATH = 'dirt_path'
GRASS = 'grass_block'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
ISO_YAW = 38             # ESTIMATE (view only): as the workshop street
ISO_PITCH = 26           # ESTIMATE (view only)
MIN_LONG = 1900          # px on the long side
FRONT_SCALE = 18         # ESTIMATE (view only): px per block in the front elevation, the rulers readable
STREET_SCALE = 22        # ESTIMATE (view only): px per block
SKY, SKY_FULL, SKY_SPAN = 0.7, 14, 4   # ESTIMATE (view only): as the castle's renders
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=SKY, sky_full=SKY_FULL, sky_span=SKY_SPAN)
ROW = (                  # low x first, each (key, its Mason file)
    ('hall', os.path.join(STYLE, 'tower_hall', 'tower_hall.mason.yaml')),
    ('cottage', os.path.join(HERE, 'cottage.mason.yaml')),
    ('family', os.path.join(HERE, 'family_house.mason.yaml')),
    ('apartments', os.path.join(HERE, 'apartments.mason.yaml')),
    ('townhouse', os.path.join(HERE, 'townhouse.mason.yaml')),
)


def cam(view='front-left'):
    return iso(view, yaw=ISO_YAW, pitch=ISO_PITCH)


def street():
    """The tower hall and the three homes in a row, fronts on z 0 ->
    (World, {key: (its leftmost x, its rightmost x, its top y, its main box's left and right x,
    the top block's x and z)})."""
    w = World()
    placed = {}
    cursor = 0
    for key, path in ROW:
        bw, b = stamped(path)                           # its grass left out
        hz = b.box.z0                                   # the house's front in its site
        lo = min(x for x, _, _ in bw.blocks)
        hi = max(x for x, _, _ in bw.blocks)
        top = max(y for _, y, _ in bw.blocks)
        dx = cursor - lo
        stamp(w, path, at=(dx, 0, -hz))
        tx, tz = next((x + dx, z - hz) for x, y, z in bw.blocks if y == top)    # the topmost block, as stamped
        placed[key] = (cursor, cursor + hi - lo, top, b.box.x0 + dx, b.box.x0 + dx + b.box.width - 1, tx, tz)
        cursor += hi - lo + 1 + STREET_GAP
    (bx0, _, _), (bx1, _, _) = w.bounds()
    w.fill(bx0 - GROUND_MARGIN, -1, PATH_Z[0], bx1 + GROUND_MARGIN, -1, PATH_Z[1], PATH)
    for key, (_, _, _, h0, h1, _, _) in placed.items():   # a spur from the street to the middle of each front
        mid = (h0 + h1) // 2
        for z in range(PATH_Z[1] + 1, 0):
            for x in (mid, mid + 1) if (h1 - h0) % 2 else (mid,):
                if (x, -1, z) not in w:                 # up to the door (the apartments' turret has its own floor)
                    w.put(x, -1, z, PATH)
    (gx0, _, gz0), (gx1, _, gz1) = w.bounds()
    for x in range(gx0 - GROUND_MARGIN, gx1 + GROUND_MARGIN + 1):
        for z in range(gz0 - GROUND_MARGIN, gz1 + GROUND_MARGIN + 1):
            if (x, -1, z) not in w:
                w.put(x, -1, z, GRASS)
    return w, placed


def main():
    w, p = street()
    mid = {k: (v[3] + v[4] + 1) / 2 for k, v in p.items()}
    top = {k: v[2] for k, v in p.items()}

    def tip(k):
        return (p[k][5] + 0.5, top[k] + 0.5, p[k][6] + 0.5)
    note = (f'From the right (low x, as the game shows it): the tower hall for scale (to y {top["hall"]}), '
            f'the cottage (9 x 9, spire tip y {top["cottage"]}), the family house (12 x 9, twin spires to y '
            f'{top["family"]}), the apartments (13 x 8, three flats, turret spire tip y {top["apartments"]}) '
            f'and, at the far end, the townhouse (8 x 11 with its round stair turret, spire tip y '
            f'{top["townhouse"]}), {STREET_GAP} blocks apart along a 3-wide path. The same stone, stone bricks and '
            f'deepslate brick roofs; told apart by shape and height.')
    labels = [
        L(f'Tower hall, for scale (to y {top["hall"]})', (mid['hall'], 6, 0), side='right'),
        L(f'Cottage: corbelled corner turret, spire y {top["cottage"]}', (mid['cottage'], 5, 0), side='right'),
        L(f'Family house: twin corner towers, spires y {top["family"]}', (mid['family'], 6, 0), side='left'),
        L(f'Apartments: three flats, a stair turret on the front, spire y {top["apartments"]}',
          (mid['apartments'], 12, -7), side='left'),
        L(f'Townhouse: three storeys and a round stair turret, spire y {top["townhouse"]}',
          (mid['townhouse'], 10, 0), side='left'),
        L('The street: a dirt path', (mid['family'], 0, PATH_Z[0] + 1.5), side='left'),
    ]
    render(w, cam(), 'out/palespire_homes_street.png', title='Palespire homes: four houses by the tower hall',
           note=note, scale=STREET_SCALE, min_long_side=MIN_LONG, style=style, labels=labels)
    render(w.clipped(z=(PATH_Z[1] + 1, None)), ortho('front'),
           'out/palespire_homes_street_front.png', scale=FRONT_SCALE,
           title='Palespire homes: the row as a front elevation, the heights side by side',
           note=('From the right: the tower hall, the cottage, the family house, the apartments, the townhouse. '
                 'Block rulers in the row\'s own frame (x along the street, y up from the ground). '
                 'All sizes ESTIMATE.'),
           min_long_side=MIN_LONG, style=style, ruler=True, labels=[
               L(f'Tower hall, to y {top["hall"]}', tip('hall'), side='right'),
               L(f'Cottage, spire tip y {top["cottage"]}', tip('cottage'), side='right'),
               L(f'Family house, spire tips y {top["family"]}', tip('family'), side='right'),
               L(f'Apartments, turret spire tip y {top["apartments"]}', tip('apartments'), side='left'),
               L(f'Townhouse, turret spire tip y {top["townhouse"]}', tip('townhouse'), side='left'),
           ])


if __name__ == '__main__':
    main()
