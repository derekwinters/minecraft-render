"""Greymantle modules on their ward 1 plots: the settled layout (wards/v10_ward.json)
built by the layered tooling. The whole-ward views are Järngård's (the city built in this
style): scenes/jarngard/ward1_scene.py, which reuses set_food_farm() and the label helpers
here, as do the mini gate and Järngård's ward 2.

    python -m blockrender scenes/greymantle/ward_scene.py

    out/ward_kitchen_iso.png   the kitchen house on its plot (no scene of its own)
    out/ward_tall_iso.png      the tall tower house on its plot (no scene of its own)
    out/ward_court_iso.png     the gate court with the fountain (no scene of its own)
    out/ward_farmhouse_iso.png the farmhouse cottage on its ward plot
    out/ward_ring_iso.png      the curtain (with the ward file's field-face variant), the corner
                               and seam towers and the gatehouse

The food farm placement in the ward file is still a staked placeholder (its spec is not
built), so set_food_farm() (for the whole-ward views) drops the placeholder and sets
food_farm.py's own build on its three plots (food farm frame x, y, z -> ward x + 40, y + 8, z + 72, from both frames' world
mappings). Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, Style             # noqa: E402
from castlekit import Ward                             # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored
import food_farm as F                                  # noqa: E402  (set_food_farm)

OUT = 'out'
WARD = 'v10_ward'
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CLOSE_SCALE = 30            # ESTIMATE (view only): px per block, single-plot close-ups
RING_SCALE = 16             # ESTIMATE (view only): px per block, ring view
CLOSE_UPS = (               # (placement id, file stem, title): plot buildings with no scene of their own
    ('kitchen', 'ward_kitchen', 'Kitchen house'),
    ('tall', 'ward_tall', 'Tall tower house'),
    ('court', 'ward_court', 'Gate court with the fountain'),
    ('farmhouse', 'ward_farmhouse', 'Farmhouse cottage'),
)


def set_food_farm(wd, w, own):
    """Replace the food farm placeholder with food_farm.py's build (farm blocks only)."""
    for p in own.get('food_farm', ()):
        w.blocks.pop(p, None)
    fw, info = F.build()
    pl = wd.placement()                                  # ward design -> world
    X0, Y0, Z0 = pl.pos(0, 0, 0)
    dx, dy, dz = F.PASTE[0] - X0, F.PASTE[1] - Y0, F.PASTE[2] - Z0   # farm frame -> ward design
    placed = set()
    for (x, y, z), b in F.farm_only(fw, info['ctx']).blocks.items():
        q = (x + dx, y + dy, z + dz)
        w.blocks[q] = b
        placed.add(q)
    own['food_farm'] = placed


def centre(box, y):
    x0, x1, z0, z1 = box
    return ((x0 + x1 + 1) / 2, y, (z0 + z1 + 1) / 2)


def top(own, bid):
    return max(p[1] for p in own[bid]) + 1


def plots(wd, bid):
    return ' + '.join(str(tuple(q)) for q in wd.placements[bid]['plots'])


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = H.rose(wd.rose())        # every view is drawn world-true: see castlekit/handed.py
    rx0, rx1, rz0, rz1 = wd.ring

    # -------------------------------------------------- plot close-ups
    for bid, stem, name in CLOSE_UPS:
        cw, cown, cinfos, cblds = wd.build(ids=[bid], pads=True)
        x0, x1, z0, z1 = wd.module_box(bid)
        b = cblds[bid]
        swap = {'left': 'right', 'right': 'left'}       # the view is the mirror of the form's
        labs = [L(b.roles.text(t), pt, swap.get(side, side)) for t, pt, side in cinfos[bid]['accents']]
        render(H.world(cw), iso('front-right'), f'{OUT}/{stem}_iso.png', labels=labs,
               clip=H.clip({'x': (x0, x1), 'z': (z0, z1)}),
               title=f'{name}: plot {plots(wd, bid)}, form {b.form_name}',
               note=f'{wd.summary()}; {len(cown[bid])} blocks', scale=CLOSE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the ring
    ring_ids = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
    rw, rown, rinfos, rblds = wd.build(ids=ring_ids, curtain=True)
    ring = [
        L('Gatehouse: twin towers, passage 4 wide', rinfos['gatehouse']['at'], 'left'),
        L('NW corner tower (8 x 8)', centre(_box(rown['corner_fl']), wd.g + rinfos['corner_fl']['top'] + 1), 'right'),
        L('NE corner tower', centre(_box(rown['corner_fr']), wd.g + rinfos['corner_fr']['top'] + 1), 'left'),
        L('Seam tower on the west curtain', centre(_box(rown['seam_left']), wd.g + rinfos['seam_left']['top'] + 1), 'right'),
        L('Seam tower on the south (back) curtain', centre(_box(rown['seam_back']), wd.g + rinfos['seam_back']['top'] + 1), 'right'),
        L('Seam tower on the east curtain', centre(_box(rown['seam_right']), wd.g + rinfos['seam_right']['top'] + 1), 'left'),
        L(f'Curtain: 4 thick, walk at g + {wd.ring_p().wall_walk}, centred on the plot seams',
          (rx0 + 1.5, wd.g + wd.ring_p().wall_walk, (rz0 + rz1) / 2 - 12), 'right'),
    ]
    cv = wd.curtain_spec()
    if cv.variant:                                  # the field-face texture (ward file "variant")
        front = dict((t, pt) for t, pt, _ in rinfos['curtain']['front']['accents'])
        ring += [L(f'Field face: {cv.data["variants"][cv.variant].get("title", cv.variant)}'
                   f' (variant {cv.variant})', front[t], 'left')
                 for t in front if t.startswith('Buttress')]
        ring += [L(cv.roles.text(t), front[t], 'left') for t in front
                 if t.startswith(('Battered plinth', 'Parapet corbelled'))]
    render(H.world(rw), iso('front-right'), f'{OUT}/ward_ring_iso.png', labels=ring,
           title='Ward 1: the curtain, corner and seam towers and the gatehouse',
           note=f'{wd.summary()}; {len(rw.blocks)} blocks', scale=RING_SCALE, style=st, compass=rose)


def _box(pts):
    xs = [p[0] for p in pts]
    zs = [p[2] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


if __name__ == '__main__':
    main()
