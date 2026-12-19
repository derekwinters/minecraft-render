"""Stonemason renders from the layered tooling: style + building spec + ward
file + parts (castlekit). Same blocks as vision.workshop_module with the
'stone' variant (check_identity.py --building stonemason proves it).

    python -m blockrender scenes/greymantle/stonemason_spec.py

    out/stonemason_spec_iso.png        the workshop over its plot, door (north) side
    out/stonemason_spec_iso_back.png   from the back (south): the lane to the lava house
    out/stonemason_spec_vault.png      the golem vault from above, workshop and ceiling off
    out/stonemason_spec_front.png      front elevation

Every number comes from the data files: styles/<style>.json,
buildings/stonemason.json, wards/v10_ward.json. Plot (3, 0), the front-east corner
(USER, Dec 2026; was (2, 1)), set as drawn: the door side faces north, onto the front
curtain's inner face, the back faces the lane to the lava house.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                                    # noqa: E402

OUT = 'out'
WARD = 'v10_ward'           # project file (wards/v10_ward.json)
BUILDING = 'stonemason'     # placement id in the ward file
LABEL_SIZE = 30             # ESTIMATE (view only): label font px
ISO_SCALE = 34              # ESTIMATE (view only): px per block in the iso views
VAULT_SCALE = 44            # ESTIMATE (view only): px per block, vault view
FRONT_SCALE = 44            # ESTIMATE (view only): px per block, elevation
VAULT_TOP_ROWS = 3          # ESTIMATE (view only): rows under the walking level the cut-away
                            # stops at: the ceiling slab (2 rows) goes, the vault stays


def vault_labels(wd, info, b):
    mx0, _, mz0, _ = wd.module_box(BUILDING)
    g = wd.g
    vy = g - 6 * b.m['storey_drop']                  # the vault's walking level (ward frame)
    at = lambda x, y, z: (mx0 + x, y, mz0 + z)       # noqa: E731
    cu = {int(k): v for k, v in b.m['copper_chest'].items()}
    return [
        L('Iron door from the stair vestibule, a stone button each side',
          at(b.m['vest_door_x'] + .5, vy + 1.5, b.m['vest_wall'][0] + 1), 'left'),
        L('Chest columns on a sunken strip, 3 high', at(8, vy + 1, 1.5), 'left'),
        L(f'Copper chest + hopper column from the deposit barrel (bay 2)',
          at(cu[2][0] + .5, vy + 1, cu[2][1] + .5), 'left'),
        L('Inner spine of double chests', at(7.5, vy + 2.5, 7.5), 'right'),
        L('Copper golem by each copper chest', at(12, vy + 1, 6.5), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    w, own, infos, blds = wd.build(ids=[BUILDING])
    info, b = infos[BUILDING], blds[BUILDING]
    title = b.data.get('title', BUILDING)
    plots = ' + '.join(str(tuple(q)) for q in wd.placements[BUILDING]['plots'])
    sub = f'{wd.summary()}; plot {plots}; {len(own[BUILDING])} blocks'
    labs = [L(b.roles.text(t), pt, side) for t, pt, side in info['accents']]
    # the plot above ground only: the vault is under the pad
    above = World()
    above.blocks = {p: x for p, x in w.blocks.items() if p[1] >= wd.g - 1}
    render(above, iso('front-left', yaw=30), f'{OUT}/stonemason_spec_iso.png', labels=labs,
           title=f'{title}: form {b.form_name}, style {wd.style.name} ({b.roles.colourway} colourway)',
           note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(above, iso('back-right'), f'{OUT}/stonemason_spec_iso_back.png',
           title=f'{title}: back (south) side, onto the lane to the lava house', note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(above, ortho('front'), f'{OUT}/stonemason_spec_front.png',
           labels=[L(l.text, l.at, 'right') for l in labs],
           title=f'{title}: front elevation (door side, north: faces the front curtain)', note=sub, scale=FRONT_SCALE, style=st,
           compass=rose)
    vault = World()
    vault.blocks = {p: x for p, x in w.blocks.items()
                    if p[1] < wd.g - VAULT_TOP_ROWS and p in own[BUILDING]}
    render(vault, iso('front-left', yaw=30), f'{OUT}/stonemason_spec_vault.png',
           labels=vault_labels(wd, info, b),
           title=f'{title}: the golem vault from above (workshop and ceiling off)',
           note=sub, scale=VAULT_SCALE, style=st, compass=rose)


if __name__ == '__main__':
    main()
