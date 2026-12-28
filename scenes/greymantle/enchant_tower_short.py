"""Enchanting bell tower, short variant: J (the ward's 11 x 11 tower) one
storey lower.

USER: a shorter version of the enchanting tower. The ward's tower
(J on the 11 x 11 octagon, enchant_tower_spec.py) stands 45 rows from the
walking level to the finial tip, 10 more than the tall tower house (35). The
short variant is the building spec's "short" variant
(buildings/enchant_tower.json), built by the same form with:
  * 3 storeys instead of 4: J's potion room (level 2) and scriptorium
    (level 3) merged into one workroom on level 2, the enchanting room on
    level 3 (-6 rows),
  * the enchanting room 4 clear rows instead of 5 (-1 row),
  * the spire's top stage, the 1 x 1 needle under the finial, left off (-3
    rows); the five stages kept, the bell chamber, eaves and cornice are J's.
Storey height (6), octagon, diorite accents and materials are unchanged, so
the roof and spire keep J's proportions. Every size is a PROPOSAL (ESTIMATE).

    python -m blockrender scenes/greymantle/enchant_tower_short.py [--current]

With --current (as the docs site renders it) it draws the tower as designed,
the short tower with the winding wall stair (variant short_spiral, whose
outside is the short tower's): only the iso and the front elevation, with no
comparison with J and no ladder cutaway (enchant_tower_stairs.py draws the
inside).

    out/enchant_tower_short_iso.png       from the front-left, labelled
    out/enchant_tower_short_cut.png       cutaway: the three levels, ladder, bell chamber
    out/enchant_tower_short_front.png     front elevation with rulers (y from the walking level)
    out/enchant_tower_J_vs_short.png      J and the short variant side by side, one render
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                                     # noqa: E402

OUT = 'out'
WARD = 'v10_ward'           # project file (wards/v10_ward.json)
BUILDING = 'enchant'        # placement id in the ward file
VARIANT = 'short'           # buildings/enchant_tower.json "variants"
CURRENT = 'short_spiral'    # USER (Dec 2026): the design, the short tower with the winding stair
HEIGHT = 35                 # ESTIMATE (target, USER "shorter"): rows from the walking level to
                            # the finial tip = the tall tower house's 35 (J: 45); checked below
TALL_HOUSE_ID = 'tall'      # the tall tower house in the ward, for the height check
PAIR_GAP = 6                # ESTIMATE (view only): blocks between the two towers in the pair view
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 30              # ESTIMATE (view only): px per block, iso view
CUT_SCALE = 40              # ESTIMATE (view only): px per block, cutaway
FRONT_SCALE = 44            # ESTIMATE (view only): px per block, front elevation
PAIR_SCALE = 26             # ESTIMATE (view only): px per block, pair view
CUT_YAW, CUT_PITCH = 22, 16  # ESTIMATE (view only): cutaway camera, as enchant_tower_spec.py


def tower(wd, variant=None):
    """(world, own blocks, info, Building) of the enchanting tower alone."""
    w, own, infos, blds = wd.build(ids=[BUILDING], variants={BUILDING: variant} if variant else None)
    return w, own[BUILDING], infos[BUILDING], blds[BUILDING]


def height(wd, own):
    """Rows from the walking level to the top block."""
    return max(p[1] for p in own) - wd.g + 1


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    current = '--current' in args
    variant = CURRENT if current else VARIANT
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    w, own, info, b = tower(wd, variant)
    wj, ownj, infoj, _ = tower(wd)
    own_tall = wd.build(ids=[TALL_HOUSE_ID])[1][TALL_HOUSE_ID]
    h, hj, ht = height(wd, own), height(wd, ownj), height(wd, own_tall)
    assert h == HEIGHT, f'short tower is {h} rows, expected {HEIGHT}'
    print(f'heights above the walking level: short {h}, J {hj}, tall tower house {ht}')

    ox, oz = wd.module_box(BUILDING)[0], wd.module_box(BUILDING)[2]
    g = wd.g
    P = lambda x, y, z: (ox + x, g + y, oz + z)         # noqa: E731  plot frame -> ward frame
    local = info['local']
    X0, X1, Z0, Z1 = local['octagon']
    tx, ty, tz = local['table']
    lx, lz = local['ladder'] or (None, None)    # no ladder in the winding-stair tower
    lv = local['levels']
    XM = (X0 + X1) // 2
    title = b.variant_data(variant).get('title', b.data.get('title', BUILDING))
    sub = f'{h} rows from the walking level to the finial (J: {hj}, tall tower house: {ht}); ' \
          f'{len(own)} blocks (J: {len(ownj)})'
    if current:
        title = 'Enchanting bell tower'
        sub = f'{h} rows from the walking level to the finial; 3 storeys; {len(own)} blocks'

    # ---- iso, labelled
    iso_labels = [L(b.roles.text(t), pt, side) for t, pt, side in info['accents']]
    iso_labels.append(L('Level 2: workroom (potions and scriptorium)' if current else
                        'Level 2: potion room + scriptorium in one workroom',
                        P(X0 + 0.5, lv[1] + 2, Z0 + 4), 'left'))
    render(w, iso('front-left'), f'{OUT}/enchant_tower_short_iso.png', labels=iso_labels,
           title=f'{title}: from the front-left' if current else f'{title}: one storey less than J',
           note=sub, scale=ISO_SCALE, style=st, compass=wd.rose())

    if current:                 # the ladder cutaway is the built tower's, not the design's
        front_views(w, h, title, sub, st, P, XM, Z0, ty, lv, local, ox, X0, X1, g, current)
        return

    # ---- cutaway
    cut = [
        L(f'Level 3: enchanting room, {local["ceil"] - ty} rows headroom (J: 5)',
          P(X0 + 1.5, ty + 3, tz + 1), 'left'),
        L(f'Enchanting table + {local["shelves"]} bookshelves (5 x 5 ring)',
          P(tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bell chamber inside the spire, bell on a spruce beam',
          P(tx + 0.5, local['bell'][1] + 0.5, local['bell'][2] + 0.5), 'right'),
        L(f'Ladder x {lx} z {lz}, all floors', P(lx + 0.5, lv[1] + 1.5, lz + 0.9), 'right'),
        L('Level 2: workroom (brewing counter, cauldron, nether wart, lectern, shelves)',
          P(X0 + 2.5, lv[1], tz + 1), 'left'),
        L("Level 1: entrance + worker's room (rug, bed, desk)", P(X0 + 2.5, lv[0], tz + 1), 'left'),
        L('Floors: 2 thick, storeys 6 rows (as J)', P(X0 + 1.5, lv[2] - 1, tz), 'left'),
    ]
    render(w, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/enchant_tower_short_cut.png',
           labels=cut, scale=CUT_SCALE, style=st, compass=wd.rose(),
           clip={'x': (ox + X0 - 1, ox + X1 + 1), 'z': (oz + tz, oz + Z1 + 1),
                 'y': (g - 3, g + local['spire_base'] + 8)},
           title=f'{title}: cutaway', note=sub)

    front_views(w, h, title, sub, st, P, XM, Z0, ty, lv, local, ox, X0, X1, g, current)
    pair_view(wj, w, wd, ox, oz, g, X0, X1, Z0, Z1, XM, hj, h, infoj, lv, st)


def front_views(w, h, title, sub, st, P, XM, Z0, ty, lv, local, ox, X0, X1, g, current):
    """Front elevation, rulers from the walking level."""
    front = [
        L(f'Finial tip, {h} rows above the walking level', P(XM + 0.5, h - 0.5, Z0), 'right'),
        L('Spire: five stages under the finial' if current else
          'Spire: J\'s stages, the 1 x 1 needle left off', P(XM + 0.5, local['spire_base'] + 6, Z0 + 3), 'right'),
        L('Level 3: enchanting room, purple glass between diorite posts',
          P(XM + 2.5, ty + 2, Z0), 'right'),
        L('Level 2: workroom', P(XM + 0.5, lv[1] + 1.5, Z0), 'left'),
        L("Level 1: entrance + worker's room", P(XM + 0.5, lv[0] + 1, Z0 - 1), 'left'),
    ]
    render(w, ortho('front'), f'{OUT}/enchant_tower_short_front.png', labels=front,
           title=f'{title}: front elevation', note=sub, scale=FRONT_SCALE, style=st,
           ruler=True, ruler_vmap=lambda y: y - g, ruler_vtitle='rows above the walking level',
           clip={'x': (ox + X0 - 2, ox + X1 + 2)})


def pair_view(wj, w, wd, ox, oz, g, X0, X1, Z0, Z1, XM, hj, h, infoj, lv, st):
    """J and the short variant in one world, same camera and scale."""
    pair = World()
    dx = (X1 - X0 + 1) + PAIR_GAP
    for (x, y, z), blk in wj.blocks.items():
        pair.blocks[(x, y, z)] = blk
    for (x, y, z), blk in w.blocks.items():
        pair.blocks[(x + dx, y, z)] = blk
    Q = lambda x, y, z, s=0: (ox + x + s, g + y, oz + z)  # noqa: E731
    pl = [
        L(f'J (the ward\'s tower): {hj} rows, 4 storeys', Q(XM + 0.5, hj - 0.5, (Z0 + Z1) / 2 + 0.5), 'left'),
        L(f'Short: {h} rows, 3 storeys', Q(XM + 0.5, h - 0.5, (Z0 + Z1) / 2 + 0.5, dx), 'right'),
        L('J: potion room and scriptorium on two floors', Q(X0, infoj['local']['levels'][2], Z0 + 3), 'left'),
        L('Short: one workroom on level 2', Q(XM + 0.5, lv[1] + 2, Z0, dx), 'right'),
    ]
    render(pair, iso('front-left'), f'{OUT}/enchant_tower_J_vs_short.png', labels=pl,
           title=f'Enchanting bell tower: J ({hj} rows) vs short ({h} rows)',
           note='Same camera and scale; J on the left, the short variant on the right',
           scale=PAIR_SCALE, style=st)


if __name__ == '__main__':
    main()
