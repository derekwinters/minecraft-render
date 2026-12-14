"""Enchanting bell tower renders from the layered tooling: style + building
spec (buildings/enchant_tower.json) + ward file + parts (castlekit), not
enchant_tower_j11.py. Same blocks as the old script
(check_identity.py --building enchant proves it).

    python -m blockrender scenes/modular-castle/enchant_tower_spec.py

    out/enchant_tower_spec_iso.png       tower from the front-left, labelled
    out/enchant_tower_spec_cut.png       cutaway: the four levels, ladder, bell chamber

Every number comes from the data files: styles/<style>.json,
buildings/enchant_tower.json, wards/v10_ward.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, L, Style          # noqa: E402
from castlekit import Ward                             # noqa: E402

OUT = 'out'
WARD = 'v10_ward'           # project file (wards/v10_ward.json)
BUILDING = 'enchant'        # placement id in the ward file
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 26              # ESTIMATE (view only): px per block, iso view
CUT_SCALE = 40              # ESTIMATE (view only): px per block, cutaway
CUT_YAW, CUT_PITCH = 22, 16  # ESTIMATE (view only): cutaway camera, almost straight in
ROOMS = ("Level 1: entrance + worker's room (rug, bed, desk)",
         'Level 2: potion room (brewing stands, cauldron, nether wart)',
         'Level 3: scriptorium (lectern, desk, shelves)')


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    w, own, infos, blds = wd.build(ids=[BUILDING])
    info, b = infos[BUILDING], blds[BUILDING]
    ox, oz = wd.module_box(BUILDING)[0], wd.module_box(BUILDING)[2]
    g = wd.g
    P = lambda x, y, z: (ox + x, g + y, oz + z)         # noqa: E731  plot frame -> ward frame
    local = info['local']
    X0, X1, Z0, Z1 = local['octagon']
    tx, ty, tz = local['table']
    lx, lz = local['ladder']
    lv = local['levels']
    title = b.data.get('title', BUILDING)
    sub = f'{wd.summary()}; {len(own[BUILDING])} blocks'
    iso_labels = [L(b.roles.text(t), pt, side) for t, pt, side in info['accents']]
    render(w, iso('front-left'), f'{OUT}/enchant_tower_spec_iso.png', labels=iso_labels,
           title=f'{title}: form {b.form_name}, style {wd.style.name}', note=sub,
           scale=ISO_SCALE, style=st, compass=wd.rose())
    cut = [
        L(f'Level 4: enchanting room, {local["ceil"] - ty} rows headroom', P(X0 + 1.5, ty + 3.5, tz + 1), 'left'),
        L(f'Enchanting table + {local["shelves"]} bookshelves (5 x 5 ring)', P(tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bell chamber inside the spire, bell on a spruce beam',
          P(tx + 0.5, local['bell'][1] + 0.5, local['bell'][2] + 0.5), 'right'),
        L(f'Ladder x {lx} z {lz}, all floors, outside the shelf ring', P(lx + 0.5, lv[2] + 1.5, lz + 0.9), 'right'),
        L(ROOMS[2], P(X0 + 2.5, lv[2], tz + 1), 'left'),
        L(ROOMS[1], P(X0 + 2.5, lv[1], tz + 1), 'left'),
        L(ROOMS[0], P(X0 + 2.5, lv[0], tz + 1), 'left'),
        L('Floors: 2 thick', P(X0 + 1.5, lv[3] - 1, tz), 'left'),
    ]
    render(w, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/enchant_tower_spec_cut.png',
           labels=cut, scale=CUT_SCALE, style=st, compass=wd.rose(),
           clip={'x': (ox + X0 - 1, ox + X1 + 1), 'z': (oz + tz, oz + Z1 + 1),
                 'y': (g - 3, g + local['spire_base'] + 8)},
           title=f'{title}: cutaway', note=sub)


if __name__ == '__main__':
    main()
